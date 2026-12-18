"""Bounded private MSG V2 adjudication: two D1 disputed cases, not a classifier."""
import argparse
import csv
import gzip
import json
from contextlib import closing
from math import log
from pathlib import Path
import sqlite3
from statistics import median

from contrastar_msg_exploratorio_d1 import reciprocal_rows
from fractal_estructural import run_frame
from grafo_estructural_msg import journal, validate
from preparar_revision_c2 import digest, encode
from proyectar_msg_v2 import LIFECYCLE, SCHEMA, project, structural_states
from reconstruir_autoridad_sla_d1 import records, O, T

LOWER, SPLIT, STOP = 1293840000, 1325376000, 1546300800
CASES = {"D1-002": ("GBPUSD", 1360281600), "D1-022": ("EURGBP", 1480032000)}
FIELDS = ("open", "high", "low", "close")
METHODS = ("fixed", "displacement")


def context(rows, scale):
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("CREATE TABLE nodes(id TEXT PRIMARY KEY,method TEXT,frame TEXT,kind TEXT,t INTEGER,data TEXT); CREATE TABLE edges(src TEXT,relation TEXT,dst TEXT);")
        def emit(ref, method, frame, kind, t, val, edges):
            db.execute("INSERT INTO nodes VALUES (?,?,?,?,?,?)",
                       (ref, method, frame, kind, t, encode(val).decode()))
            db.executemany("INSERT INTO edges VALUES (?,?,?)", [(ref, rel, dst) for rel, dst in edges])
        run_frame(rows, 86400, scale, "C2", "D1", SPLIT, emit)
        return records(db, "D1")[1]


def read_case(manifest_path, symbol, cut):
    assert SPLIT <= cut < STOP
    meta = json.loads(manifest_path.read_bytes())["series"][symbol+"_D1"]
    root = manifest_path.parent.parent.resolve()
    file = (root/meta["file"]).resolve(strict=True)
    if not file.is_relative_to(root) or digest(file) != meta["sha256"]:
        raise ValueError("Source mismatch")
    rows = []
    with gzip.open(file, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            opened = int(r[O])
            if opened >= cut:
                break
            if opened < LOWER or not r[T] or int(r[T]) > cut:
                continue
            rows.append({O: opened, T: int(r[T]), **{k: float(r[k]) for k in FIELDS}})
    assert rows[-1][T] == cut and all(a[T] < b[T] for a,b in zip(rows, rows[1:]))
    return rows, meta["sha256"]


def contacts(rows, point, since):
    price, side = point["level"], point["side"]
    beyond = (lambda x: x < price) if side == "DOWN" else (lambda x: x > price)
    out = []
    for i, b in enumerate(rows[1:], 1):
        if b[O] < since:
            continue
        extreme = b["low" if side == "DOWN" else "high"]
        if not beyond(extreme) and extreme != price:
            continue
        consecutive = b[O] == rows[i-1][O] + 86400
        label = ("TOUCH" if extreme == price else "OPEN_BEYOND" if beyond(b["open"]) else
                 "CLOSE_BEYOND" if beyond(b["close"]) else "WICK_ONLY")
        out.append({"candle": b, "kind": label, "continuous_open": consecutive})
    return out


def lineage(events, rows):
    outer = [e for e in events if e["lane"]=="outer" and e["kind"] in LIFECYCLE]
    inner = [e for e in events if e["lane"]=="inner" and e["kind"] in LIFECYCLE]
    by_id = {e["id"]:e for e in events}
    bullish = next((e for e in reversed(outer) if e["payload"]["point"]["side"]=="DOWN" and
                    e["payload"]["validity"]=="ACTIVE"), None)
    cutoff = bullish["at"] if bullish else SPLIT
    # Same geometric level can appear in separate lanes with distinct IDs.
    geo = lambda p: (p["origin"], p["side"], p["level"])
    prior_inner=None
    promotions=[]
    for e in events:
        if e["at"] >= cutoff and e["lane"]=="outer" and e["kind"]=="ACQUIRED":
            sig=by_id.get(e["references"]["evidence"])
            if (prior_inner and prior_inner["at"] < e["at"] and
                prior_inner["payload"]["validity"]=="ACTIVE" and sig and sig["kind"]=="BOS" and
                geo(prior_inner["payload"]["point"]) == geo(e["payload"]["point"])):
                promotions.append({"external":e, "internal":prior_inner})
        if e["lane"]=="inner" and e["kind"] in LIFECYCLE:
            prior_inner=e
    anchor = bullish["payload"]["point"] if bullish else None
    return {"last_outer":outer[-1] if outer else None,"last_inner":inner[-1] if inner else None,
            "last_active_bullish_outer":bullish,"same_pivot_promotion_candidates":promotions,
            "external_anchor_interactions":contacts(rows,anchor,bullish["at"]) if anchor else [],
            "relevant_events":[e for e in events if e["kind"] in LIFECYCLE|{"BOS","CHOCH","CALENDAR_EVIDENCE"}
                               and e["at"]>=cutoff]}


def run(manifest, out):
    if out.exists():
        raise FileExistsError(out)
    out.mkdir()
    controls = manifest.parent/"Replay_D1_Desarrollo_2012_2018"/"Revision_pareada_ciega"
    review = json.loads((controls/"FASES_LECTURA_INTERNA.json").read_bytes())["cases"]
    route = json.loads((controls/"CONTROL_INTERNO_SEPARADO.json").read_bytes())["routing"]
    (out/"CONTROLES_NO_REETIQUETADOS.json").write_bytes(encode({
        "note":"Conservados sin relectura; se excluyen los dos casos en disputa.",
        "controls":[k for k in route if k not in CASES and k in
            {cid for cid, r in json.loads((controls/"FASES_COTEJO_INTERNO.json").read_bytes())["disagreements"].items() if r["comparison"] in {"ONLY_GRAPH_ACCREDITED","ONLY_REVIEW_DIRECTIONAL"}}]
    }))
    for cid,(symbol,cut) in CASES.items():
        if (route[cid]["symbol"],route[cid]["cut"],route[cid]["method"]) != (symbol,cut,"displacement"):
            raise ValueError("Frozen case routing mismatch")
        rows,sha=read_case(manifest,symbol,cut)
        scale=median(log(r["high"]/r["low"]) for r in rows if r[T]<SPLIT)
        (out/(cid+"_OHLC.json")).write_bytes(encode({"symbol":symbol,"cut":cut,"source_sha256":sha,"ohlc":rows}))
        info={}
        for mirror,sample in ((False,rows),(True,reciprocal_rows(rows))):
            snaps=context(sample,scale)
            for wide in (False,True):
                label=("ESPEJO_" if mirror else "")+("96H" if wide else "CONSERVADOR")
                packet={"schema":SCHEMA,"synthetic":mirror,"frames":{}}
                info[label]={}
                for method in METHODS:
                    events=journal(sample,snaps,method,scale,symbol=symbol,tolerate_96h=wide)
                    validate(events)
                    earlier=sample[:-1]; pivot=earlier[-1][T]
                    assert journal(earlier,context(earlier,scale),method,scale,symbol=symbol,tolerate_96h=wide)==[e for e in events if e["at"]<=pivot]
                    states,labels=structural_states(sample,method,scale,tolerate_96h=wide)
                    frames,_=project(events,[b[T] for b in sample[-32:]],states,labels,split_bias=True)
                    single,_=project(events,[cut],states,labels,split_bias=True)
                    assert single[0]["dashboard"]==frames[-1]["dashboard"]
                    assert all(single[0]["delta"][k]==[v for f in frames for v in f["delta"][k]]
                               for k in single[0]["delta"])
                    packet["frames"][method]=frames
                    info[label][method]={**lineage(events,sample),"dashboard":frames[-1]["dashboard"],
                                         "events":len(events),"cut_prefix_and_projection_match":True}
                (out/(cid+"_"+label+"_REPLAY.json")).write_bytes(encode(packet))
        judgment=next(c for c in review if c["case_id"]==cid) if isinstance(review,list) else review[cid]
        (out/(cid+"_LINAJE_Y_LECTURA.json")).write_bytes(encode({"reviewer_internal":judgment,"variants":info}))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    run(args.manifest,args.output)
