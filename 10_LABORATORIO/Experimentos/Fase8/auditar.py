"""Independently rebuild historical prefixes and compare an exact H1-touch restart."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import groupby
import argparse
import json
from pathlib import Path

from reproducir import FRAMES, LOCAL, SOURCE, canonical, digest, metadata, open_ro, validate, verify_and_walk, private_immutable
from construir_memoria import empty as sealed_empty, integrate, streams
from expectativas import advance, initial


def independent_prefix(capture, end, close_policy=None):
    """Rebuild the sealed engine from physically truncated OHLC, not its event DB."""
    parent = sealed_empty()
    state = initial(capture["symbol"])
    h = sha256()
    by_close = {f: {b["closed_by_broker_epoch"]:b for b in capture["frames"][f]["rows"]
                    if b["closed_by_broker_epoch"]<=end} for f in FRAMES}
    for t,batch in groupby(streams(capture,end),lambda e:e["available_at"]):
        events = [integrate(parent,e) for e in batch]
        bars = {e["frame"]:by_close[e["frame"]][t] for e in events if e["kind"]=="CANDLE"}
        if close_policy is not None:
            events = close_policy(events, state["frames"]["M15"])
        step = advance(state,events,bars)
        h.update(canonical(step)+bytes([10]))
    return digest(state),h.hexdigest()


def audit(store, *, synthetic=False):
    if not store.is_relative_to(LOCAL):
        raise ValueError("Expected laboratory memory only.")
    with open_ro(store) as db:
        manifest=metadata(db)
        source=(SOURCE/manifest["capture_id"]/"velas.json").resolve(strict=True)
        if not source.is_relative_to(SOURCE):
            raise ValueError("Expected sealed local prices.")
        capture=validate(json.loads(source.read_bytes()))
        checkpoint, full_events, full = verify_and_walk(db,manifest,capture)
        sig=lambda e:(e["case_id"],e["zone_id"],e["state"],e["evidence"]["known_at"])
        if len(set(map(sig,full_events)))!=len(full_events):
            raise AssertionError("A published short change was duplicated.")
        if synthetic != (capture.get("dataset_kind")=="SYNTHETIC_ICT4_F8_V1"):
            raise ValueError("Wrong benchmark lane for this capture.")
        examples=full["examples"]
        if not synthetic:
            assert set(examples)=={"CONFIRMADO","INVALIDADO","SIN_EVIDENCIA"}
        if not examples:
            raise AssertionError("No examples to audit.")
        # The real cohort requires the three outcomes. Synthetic OHLC can legitimately omit one;
        # its control test covers confirmation explicitly without labelling fabricated quotes as market.
        hits=[(i,e) for i,e in enumerate(full_events) if e["state"]=="TOCADO_H1" and
              any(j["case_id"]==e["case_id"] for j in full_events[i+1:])]
        if not hits:
            raise AssertionError("No H1 handoff to verify.")
        first_touch=(next(e for e in examples["CONFIRMADO"]["trace"] if e["state"]=="TOCADO_H1")
                     if "CONFIRMADO" in examples else hits[0][1])
        cut=first_touch["evidence"]["known_at"]
        saved, before, prefix = verify_and_walk(db,manifest,capture,cut=cut)
        assert (prefix["state_sha256"],prefix["replay_sha256"])==independent_prefix(capture,cut)
        anchors={cut,*(case["trace"][-1]["evidence"]["known_at"] for case in examples.values())}
        anchors.discard(cut)
        rows=capture["frames"]["M15"]["rows"]
        anchors.update(rows[len(rows)*i//5]["closed_by_broker_epoch"] for i in (1,2,3))
        chosen = list(dict.fromkeys([
            *(case["trace"][-1]["evidence"]["known_at"] for key,case in examples.items() if key!="CONFIRMADO"),
            *sorted(anchors),
        ]))
        for anchor in [t for t in chosen if t!=cut][:2]:
            _,_,other=verify_and_walk(db,manifest,capture,cut=anchor)
            assert (other["state_sha256"],other["replay_sha256"])==independent_prefix(capture,anchor)
        restored, after, resumed = verify_and_walk(db,manifest,capture,checkpoint=deepcopy(saved))
        assert resumed["state_sha256"]==full["state_sha256"] and resumed["card_sha256"]==full["card_sha256"]
        assert before+after==full_events
        subsequent=next(e for e in after if e["case_id"]==first_touch["case_id"])
        assert subsequent["zone_id"]==first_touch["zone_id"]
        if not synthetic:
            assert subsequent["state"]=="CONFIRMADO"
        grams=full["ticks"]
        total_bytes=len(canonical(full_events))
        # One brief per initial handoff/cut; at runtime only relevant deltas leave the engine.
        average=round(total_bytes/len(full_events),1)
        return {"symbol":capture["symbol"],"scenario_counts":full["summary"],"m15_closed":grams["m15"],
                "m15_without_change":grams["m15_unchanged"],"events":len(full_events),
                "restart_at":cut,"same_next_m15":subsequent["evidence"]["known_at"],"prefix_rebuilds":3,
                "same_ids_and_next_transition":True,"summary_bytes_per_event":average,
                "full_state_sha256":full["state_sha256"],"replay_sha256":full["replay_sha256"]}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stores", nargs="+",type=Path)
    ns=ap.parse_args()
    results=[audit(p.resolve(strict=True)) for p in ns.stores]
    target=LOCAL/"Fase8"
    target.mkdir(exist_ok=True)
    path=target/f"auditoria-{digest(results)[:12]}.json"
    private_immutable(path,canonical(results)+bytes([10]))
    print(json.dumps({"file":path.name,"results":results}))
