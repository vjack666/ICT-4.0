"""Private phase 8 replay over the sealed market-memory SQLite, without writes to it."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "10_LABORATORIO/Backtesting"))
from construir_memoria import LOCAL, SOURCE, metadata, open_ro, validate
from expectativas import FRAMES, MODE, SCHEMA, TERMINAL, advance, briefing, canonical, digest, initial


def verify_and_walk(db, manifest, capture, cut=None, writer=None, checkpoint=None, projection=None):
    if (manifest.get("schema") != "ict4.memoria/1" or manifest["capture_id"] != capture["capture_id"]
            or manifest["symbol"] != capture["symbol"] or manifest["row_sha256"] != capture["row_sha256"]
            or manifest["engine"] != "ICT4_MEMORY_V1_LAB_D" or manifest["entry_authorized"] is not False):
        raise ValueError("Sealed source and broker capture disagree.")
    index = {f: {r["closed_by_broker_epoch"]: r for r in capture["frames"][f]["rows"]} for f in FRAMES}
    chain = sha256()
    state = initial(capture["symbol"])
    if checkpoint is not None:
        if (checkpoint["schema"] != SCHEMA or checkpoint["capture_id"] != capture["capture_id"]
                or checkpoint["events_sha256"] != manifest["event_sha256"]
                or checkpoint["state_sha256"] != digest(checkpoint["state"])
                or checkpoint["state"]["symbol"] != capture["symbol"]):
            raise ValueError("Checkpoint does not match this sealed source.")
        state = checkpoint["state"]
    resume_at = state["stamp"]
    if cut is not None and resume_at is not None and cut <= resume_at:
        raise ValueError("A resumed run must advance the cut.")
    ticks = Counter()
    outcomes = Counter()
    examples = {}
    traces = {key:[] for key in state["pending"]}
    chapters = {key:dict(case) for key,case in state["pending"].items()}
    short = []
    replay_hash = sha256()

    def records():
        last = 0
        for seq, stamp, raw in db.execute("SELECT seq,available,body FROM events ORDER BY seq"):
            if seq != last + 1:
                raise ValueError("Database event sequence is not complete.")
            last = seq
            chain.update(raw.encode()+b"\n")
            event = json.loads(raw)
            if event["available_at"] != stamp:
                raise ValueError("DB event index mismatch.")
            yield event
        if last != manifest["event_count"]:
            raise ValueError("Event count mismatch.")

    for stamp, group in groupby(records(), lambda e: e["available_at"]):
        events = list(group)
        if (cut is not None and stamp > cut) or (resume_at is not None and stamp <= resume_at):
            continue
        bars = {e["frame"]: index[e["frame"]][stamp] for e in events if e["kind"] == "CANDLE"}
        step = advance(state, events, bars)
        raw = canonical(step)+b"\n"
        replay_hash.update(raw)
        if writer is not None:
            writer.write(raw)
        if step["m15"]:
            ticks["m15"] += 1
            if not step["changes"]:
                ticks["m15_unchanged"] += 1
        projection_offset=len(short)
        for e in step["changes"]:
            key = e["case_id"]
            traces.setdefault(key, []).append(e)
            if e["state"] == "EN_ESPERA":
                chapters[key] = dict(state["pending"][key])
            c = chapters[key]
            short.append({**e, "levels": [c["zone"]["low"],c["zone"]["high"]],
                          "invalidates_beyond":c["invalidates_beyond"], "direction":c["direction"],
                          "expectation":{"EN_ESPERA":"ESPERAR_TOQUE_H1","TOCADO_H1":"ESPERAR_BOS_M15_POSTERIOR"}.get(e["state"])})
            if e["state"] in TERMINAL:
                outcomes[e["state"]] += 1
                completed = {"scenario": chapters.pop(key), "trace": traces.pop(key)}
                if e["state"] not in examples or (
                    completed["scenario"]["daily_at_birth"]["status"] == "SUFICIENTE"
                    and examples[e["state"]]["scenario"]["daily_at_birth"]["status"] != "SUFICIENTE"
                ):
                    examples[e["state"]] = completed
        if projection is not None:
            projection(state,step,short[projection_offset:])
    if chain.hexdigest() != manifest["event_sha256"]:
        raise ValueError("Sealed memory hash mismatch.")
    card = briefing(state)
    checkpoint = {"schema":SCHEMA,"capture_id":capture["capture_id"],"events_sha256":manifest["event_sha256"],
                  "state_sha256":digest(state),"state":state}
    return checkpoint, short, {"schema": SCHEMA, "mode": MODE, "entry_authorized": False,
            "scope": "PRIVATE_LAB_OBSERVATION_ONLY", "capture_id": capture["capture_id"],
            "row_sha256": capture["row_sha256"], "source_events_sha256": manifest["event_sha256"],
            "card": card, "card_sha256": digest(card), "replay_sha256": replay_hash.hexdigest(),
            "summary": dict(outcomes), "ticks": dict(ticks), "examples": examples,
            "state_sha256": digest(state)}


def private_immutable(path, raw):
    """Publish a complete immutable receipt, never a partially written checkpoint."""
    from tempfile import NamedTemporaryFile
    from os import fsync
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(raw)
        f.flush()
        fsync(f.fileno())
    try:
        if path.exists():
            if path.read_bytes() != raw:
                raise ValueError("Existing private evidence differs.")
            return
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("--cut", type=int)
    parser.add_argument("--resume",type=Path)
    args = parser.parse_args()
    store = args.store.resolve(strict=True)
    if not store.is_relative_to(LOCAL):
        raise ValueError("Expected a sealed local laboratory store.")
    output = (LOCAL / "Fase8").resolve()
    if not output.is_relative_to(LOCAL):
        raise ValueError("Output escaped private folder.")
    output.mkdir(exist_ok=True)
    checkpoint = None
    if args.resume is not None:
        resume = args.resume.resolve(strict=True)
        if not resume.is_relative_to(output):
            raise ValueError("Checkpoint outside laboratory.")
        checkpoint = json.loads(resume.read_bytes())
    from tempfile import NamedTemporaryFile
    with open_ro(store) as db, NamedTemporaryFile(dir=output, delete=False) as handle:
        staged = Path(handle.name)
        manifest = metadata(db)
        source = (SOURCE / manifest["capture_id"] / "velas.json").resolve(strict=True)
        if not source.is_relative_to(SOURCE):
            raise ValueError("Source escaped private folder.")
        capture = validate(json.loads(source.read_bytes()))
        try:
            with gzip.GzipFile(fileobj=handle, mode="wb", filename="", mtime=0) as journal:
                saved, short, result = verify_and_walk(db, manifest, capture, args.cut, journal, checkpoint)
        except Exception:
            handle.close()
            staged.unlink(missing_ok=True)
            raise
    token = f"{capture['symbol']}-{digest([manifest['event_sha256'], result['replay_sha256'],result['state_sha256']])[:12]}-v3"
    zpath = output / f"{token}-pasos.jsonl.gz"
    result["journal"] = {"file": zpath.name, "sha256": sha256(staged.read_bytes()).hexdigest()}
    rec = output / f"{token}-informe.json"
    card_path = output / f"{token}-ficha.json"
    checkpoints = output / f"{token}-checkpoint.json"
    packet = {"schema":SCHEMA, "mode":MODE,"entry_authorized":False,
              "ficha":result["card"],"cambios":short}
    for target, body in ((checkpoints, saved), (card_path, packet)):
        private_immutable(target, canonical(body)+bytes([10]))
    result["briefing"]={"name":card_path.name,"bytes":card_path.stat().st_size, "changes":len(short)}
    result["checkpoint"] = checkpoints.name
    raw = canonical(result)+b"\n"
    if zpath.exists():
        if zpath.read_bytes() != staged.read_bytes():
            raise ValueError("Existing journal bytes differ.")
        staged.unlink()
    else:
        staged.rename(zpath)
    private_immutable(rec,raw)
    print(json.dumps({"symbol":capture["symbol"],"summary":result["summary"],"ticks":result["ticks"],
                      "cut":result["card"]["cut"],"card_sha256":result["card_sha256"], "state_sha256":result["state_sha256"],
                      "checkpoint":result["checkpoint"],"briefing":result["briefing"],
                      "replay_sha256":result["replay_sha256"],"report":rec.name,
                      "examples":{k:[i["evidence"]["known_at"] for i in v["trace"]] for k,v in result["examples"].items()}}))


if __name__ == "__main__":
    cli()
