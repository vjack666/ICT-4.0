"""SLA D1 diagnostic. Never promote a level from this read-only experiment."""
import argparse
from collections import Counter, deque
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from contrastar_fractales_sin_corredor_hsi import (
    END, O, SPLIT, STEP, T, UNRESOLVED, classify, corridor, digest, encode, extract, freeze, lane, records,
)

METHODS = ("fixed", "displacement")


def corridor_reason(state, opened):
    if corridor(state, opened):
        return "AVAILABLE"
    if state["bias"] not in {"BULLISH", "BEARISH"}:
        return "NO_DIRECTIONAL_STATE"
    if not all(state[k] for k in ("parent", "anchor", "cap")):
        return "MISSING_PARENT_ANCHOR_OR_CAP"
    if state["cap"]["origin"] < state["parent"]["known"]:
        return "CAP_PREDATES_PARENT"
    return "INVALID_SIDE_TIME_OR_GEOMETRY"


def provenance(stream, index, by_open):
    event = stream[index]["mark"]
    level, target = event["protection"], event["target"]
    previous = stream[index-1]["anchor"]
    cut = stream[index]["cut"]
    if max(level["known"], target["known"]) > by_open["cut_to_open"][cut]:
        raise ValueError("Level not known when the evaluation bar opened")
    last_break = next((s["cut"] for s in reversed(stream[:index])
                      if s["mark"] and s["mark"]["kind"] == "BOS"
                      and s["mark"]["protection"]["id"] == level["id"]), None)
    retained = bool(previous and previous["id"] == level["id"])
    role = ("ANCHOR_CROSSED" if event["kind"] == "CHOCH" else
            "RETAINED" if retained else "ASSIGNED_AT_BOS")
    return {"candidate": level, "crossed": target, "observation_at": cut,
            "assignment": role, "last_bos_using_protection": last_break,
            "candidate_extreme_close": by_open["rows"][level["origin"]][T],
            "candidate_predates_crossed_pivot": level["origin"] < target["origin"],
            "distance_to_target": abs(level["level"]-target["level"]),
            "external_authority": "UNKNOWN"}


def paired_events(rows, snaps, streams):
    by_open = {"cut_to_open": {b[T]: b[O] for b in rows}, "rows": {b[O]: b for b in rows}}
    out=[]
    for i,b in enumerate(rows):
        if not SPLIT <= b[T] < END:
            continue
        hits = [streams[m][i]["mark"] for m in METHODS]
        if not all(hits):
            continue
        if (hits[0]["kind"], hits[0]["target"]["level"]) != (hits[1]["kind"], hits[1]["target"]["level"]):
            continue
        a,d = (provenance(streams[m], i, by_open) for m in METHODS)
        out.append({"cut": b[T], "kind": hits[0]["kind"], "fixed": a, "displacement": d,
                    "same_origin": a["candidate"]["origin"] == d["candidate"]["origin"],
                    "same_price": a["candidate"]["level"] == d["candidate"]["level"],
                    "same_confirmation": a["candidate"]["known"] == d["candidate"]["known"],
                    "c2_open_reason": corridor_reason(snaps[rows[i-1][T]], b[O])})
    return out


def bearish_diagnostic(rows, pivots, segments, labels, stream):
    """Audit gates for establishing a bearish regime; count cuts, not opportunities."""
    queue={x:deque(maxlen=2) for x in ("UP","DOWN")}
    j=0
    warning_since=warning_side=None
    tally=Counter()
    for i,b in enumerate(rows):
        cut,opened=b[T],b[O]
        seg=segments[opened]
        prior=stream[i-1]["bias"] if i else "UNKNOWN"
        now=stream[i]["bias"]
        if labels[cut]==UNRESOLVED:
            for q in queue.values():
                q.clear()
            warning_since=warning_side=None
        while j<len(pivots) and pivots[j]["known"]<=opened:
            p=pivots[j];j+=1
            if segments[p["origin"]]==seg:
                queue[p["side"]].append(p)
        if SPLIT<=cut<END:
            if labels[cut]==UNRESOLVED:
                key="UNRESOLVED_BOUNDARY"
            elif prior=="BEARISH":
                key="BEARISH_ALREADY_ACTIVE"
            elif prior=="BULLISH":
                key="BULLISH_ALREADY_ACTIVE"
            elif not all(len(q)==2 for q in queue.values()):
                key="MISSING_TWO_PIVOTS_PER_SIDE"
            elif not all(q[0]["level"]>q[1]["level"] for q in queue.values()):
                key="NO_DESCENDING_PAIR_ON_BOTH_SIDES"
            elif warning_side=="UP":
                key="WARNING_REQUIRES_BULLISH_REBUILD"
            elif warning_since is not None and min(q[1]["origin"] for q in queue.values())<warning_since:
                key="PAIR_PREDATES_WARNING"
            else:
                hit=classify(rows[i-1],b,queue["DOWN"][-1],labels[cut],STEP)
                key="BEARISH_BOS" if now=="BEARISH" else "NO_ACCEPTED_CLOSE_CROSS"
                if hit["classification"]=="CLOSE_CROSS" and now!="BEARISH":
                    key="CLOSE_CROSS_WITHOUT_BEARISH_ACTIVATION"
            tally[key]+=1
        if now=="TRANSITION" and prior in {"BULLISH","BEARISH"}:
            warning_since=cut
            warning_side="DOWN" if prior=="BULLISH" else "UP"
        elif now!="TRANSITION":
            warning_since=warning_side=None
    return dict(tally)


def run(bundle, dest):
    db=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    if (seal["entry_authorized"] is not False or
        digest(db) != seal["sqlite_sha256"]):
        raise ValueError("Frozen evidence mismatch")
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        rows,snaps=records(cx,"D1")
    assert all(b[T]<END for b in rows)
    cuts=[i for i,b in enumerate(rows) if SPLIT<=b[T]<END]
    assert len(cuts)==259
    result={"cut_count":len(cuts),"holdout_opened":False,"entry_authorized":False,
            "mode":"OBSERVE_ONLY_NO_ORDER","baseline_sha256":seal["sqlite_sha256"]}
    streams={}; pairs={}
    for m in METHODS:
        variants={}; diagnostics={}
        for role,narrow in (("outer",False),("inner",True)):
            pivots,seg,labels=extract(rows,m,narrow,seal["scales"]["D1"])
            variants[role]=lane(rows,pivots,seg,labels)
            diagnostics[role]=bearish_diagnostic(rows,pivots,seg,labels,variants[role])
        streams[m]=variants["inner"]
        p,q=variants.values()
        pairs[m]={"bearish_funnel":diagnostics,"joint_bias":dict(Counter(p[i]["bias"]+"/"+q[i]["bias"] for i in cuts)),
                  "outer_bias_at_start":p[cuts[0]-1]["bias"],
                  "outer_2025_bos":dict(Counter(p[i]["bias"] for i in cuts
                                                if p[i]["mark"] and p[i]["mark"]["kind"]=="BOS")),
                  "outer_2025_choch":sum(bool(p[i]["mark"] and p[i]["mark"]["kind"]=="CHOCH") for i in cuts),
                  "outer_2025_state_changes":dict(Counter(p[i-1]["bias"]+"/"+p[i]["bias"]
                                                         for i in cuts if p[i-1]["bias"]!=p[i]["bias"]))}
    detail=paired_events(rows,snaps,streams)
    result["joint_states"]=pairs
    result["paired_counts"]={k:{"count":len(group),"same_price":sum(x["same_price"] for x in group),
                               "same_origin":sum(x["same_origin"] for x in group),
                               "same_confirmation":sum(x["same_confirmation"] for x in group),
                               "corridor_status":dict(Counter(x["c2_open_reason"] for x in group)),
                               "fixed_assignments":dict(Counter(x["fixed"]["assignment"] for x in group)),
                               "displacement_assignments":dict(Counter(x["displacement"]["assignment"] for x in group))}
                             for k in ("BOS","CHOCH") if (group:=[ev for ev in detail if ev["kind"]==k])}
    dest.mkdir(parents=True,exist_ok=True)
    freeze(dest/"SLA_LINAJE_D1_PRIVADO.json",encode(detail))
    freeze(dest/"recibo_sla_linaje_d1.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("dest",type=Path)
    args=p.parse_args()
    print(json.dumps(run(args.bundle,args.dest),indent=2,sort_keys=True))
