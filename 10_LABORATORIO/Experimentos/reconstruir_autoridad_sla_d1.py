"""SLA-04/05: replay level lineage and scope as-of; do not promote or build SLA-09."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from auditar_linaje_sla_d1 import METHODS, corridor_reason
from contrastar_fractales_sin_corredor_hsi import (
    END, O, SPLIT, STEP, T, UNRESOLVED, classify, digest, encode, extract, freeze, lane, records,
)


def geometry_key(point):
    return point["origin"], point["side"], point["level"]


def event_side(point, value):
    return value > point["level"] if point["side"]=="UP" else value < point["level"]


def replay(rows, method, scale, c2, *, tolerate_96h=False):
    pools={}
    for role in ("inner","outer"):
        ps, segments, labels=extract(rows,method,role=="inner",scale,tolerate_96h=tolerate_96h)
        pools[role]=(ps,lane(rows,ps,segments,labels))
    indices={b[O]:i for i,b in enumerate(rows)}
    events={}
    output=[]
    for i,b in enumerate(rows):
        if not i:
            continue
        outer=pools["outer"][1]
        for role,(ps,stream) in pools.items():
            hit=stream[i]["mark"]
            if hit is None:
                continue
            target,protection=hit["target"],hit["protection"]
            known=max(target["known"],protection["known"])
            if known>b[O] or classify(rows[i-1],b,target,labels[b[T]],STEP)["classification"]!="CLOSE_CROSS":
                raise ValueError("Unprovable evaluation event")
            at=indices[protection["origin"]]
            aim=indices[target["origin"]]
            if not max(at,aim)<i:
                raise ValueError("Origin was not historical at evaluation")
            # Use the actual previous allocation, not just the latest BOS that reused it.
            before=stream[i-1]["anchor"]
            k=i-1
            while k>=0 and stream[k]["anchor"] is not None and stream[k]["anchor"]["id"]==protection["id"]:
                k-=1
            previous_allocation=events.get((role,rows[k+1][T])) if k+1<i else None
            if bool(previous_allocation)!=bool(before and before["id"]==protection["id"]):
                raise ValueError("Missing allocation lineage")
            pre=rows[at+1:i]
            breaches=[x[T] for x in pre if event_side(protection,x["high"] if protection["side"]=="UP" else x["low"])]
            boundaries=Counter(labels[rows[j][T]] for j in range(at+1,i+1))
            first_extent=rows[at]["low" if protection["side"]=="DOWN" else "high"]
            supporting=[]  # known opposing pivots in the movement out of the broken obstacle
            if hit["kind"]=="BOS":
                supporting=[p for p in ps if p["side"]==protection["side"] and
                            target["origin"]<p["origin"]<b[O] and p["known"]<=b[O] and
                            segments[p["origin"]]==segments[b[O]]]
            old_outer=outer[i-1]
            # Compare scope after the independent lanes have emitted their events.
            # An inner level identical to an observed outer level is overlap, not automatic promotion.
            outer_protection=old_outer["anchor"]
            outer_allocation=None
            if outer_protection:
                j=i-1
                while j>=0 and outer[j]["anchor"] and outer[j]["anchor"]["id"]==outer_protection["id"]:
                    j-=1
                outer_allocation=events.get(("outer",rows[j+1][T]))
                if outer_allocation is None:
                    raise ValueError("Missing outer allocation")
            same_outer=bool(outer_protection and geometry_key(outer_protection)==geometry_key(protection))
            parent,scope,why=parent_context(role,b,hit,old_outer,outer[i],previous_allocation,
                                            bool(breaches),boundaries[UNRESOLVED]>0,
                                            outer_allocation)
            first=previous_allocation["allocation_cut"] if previous_allocation else b[T] if hit["kind"]=="BOS" else None
            row={"frame":"D1","method":method,"lane":role,"cut":b[T],"opened":b[O],
                 "kind":hit["kind"],"target":target,"protection":protection,"allocation_cut":first,
                 "break_confirmed_at":b[T],"last_allocation_event":previous_allocation["id"] if previous_allocation else None,
                 "impulse":{"origin_index":at,"origin_matches_ohlc_extreme":first_extent==protection["level"],
                            "target_origin_index":aim,"closed_steps":i-at,
                            "signed_close_move":(1 if target["side"]=="UP" else -1)*(b["close"]-protection["level"]),
                            "elapsed_seconds":b[T]-protection["origin"],
                            "boundaries":dict(boundaries),"interior_wick_breach_cuts":breaches,
                            "break_bar_touches_beyond_protection":event_side(protection,b["high"] if protection["side"]=="UP" else b["low"]),
                            "post_obstacle_confirmed_pivots":supporting,
                            "protection_after_obstacle":at>aim},
                 "outer_protection_overlap":same_outer,"parent":parent,"scope":scope,"reason":why,
                 "frozen_c2_at_open":corridor_reason(c2[rows[i-1][T]],b[O]),
                 "id":f"D1:{method}:{role}:{b[T]}:{hit['kind']}"}
            events[role,b[T]]=row
            output.append(row)
    by_id={e["id"]:e for e in output}
    if len(by_id)!=len(output):
        raise ValueError("Duplicate event identity")
    for e in output:
        a=by_id.get(e["last_allocation_event"])
        parent=by_id.get(e["parent"]["allocation_event_id"]) if e["parent"] else None
        if a and not (a["cut"]==e["allocation_cut"]<=e["opened"]
                      and a["protection"]["id"]==e["protection"]["id"] and a["kind"]=="BOS"):
            raise ValueError("Allocation does not identify a prior BOS on this level")
        if e["parent"] and not (parent and parent["kind"]=="BOS" and parent["lane"]=="outer"
                                and parent["protection"]["id"]==e["parent"]["protection"]["id"]
                                and parent["cut"]<=e["opened"]):
            raise ValueError("Missing or future parent allocation")
    return output, labels


def hierarchy_liquidity_case(rows, snaps, method, scale):
    """Read one causal prefix; compare authority separately from wick evidence."""
    from grafo_estructural_msg import journal,validate
    from proyectar_msg_v2 import LIFECYCLE
    cut=rows[-1][T]; last_open=rows[-1][O]
    outer,seg,labels=extract(rows,method,False,scale,tolerate_96h=True)
    stream=lane(rows,outer,seg,labels)
    history=journal(rows,snaps,method,scale,tolerate_96h=True)
    validate(history)
    lookup={e["id"]:e for e in history}
    prior={}
    for e in history:
        if e["at"]<=last_open and e["kind"] in LIFECYCLE:
            prior[e["lane"]]=e
    fresh=[e for e in history if e["at"]==cut and e["lane"]=="outer" and e["kind"]=="ACQUIRED"]
    if len(fresh)!=1:
        raise ValueError("Expected one external allocation in selected case")
    grant=fresh[0]
    bos=lookup[grant["references"]["evidence"]]
    inner=prior.get("inner"); parent=prior.get("outer")
    is_active=lambda e: bool(e and e["payload"]["validity"]=="ACTIVE")
    piv=lambda e:{"id":e["object_id"],"known":e["at"],"origin":e["origin"],"side":e["payload"]["side"],"level":e["price"]}
    pt=piv(lookup[bos["references"]["protection"]])
    target=piv(lookup[bos["references"]["target"]])
    if max(pt["known"],target["known"])>last_open:
        raise ValueError("Future pivot")
    key=lambda q:(q["origin"],q["side"],q["level"])
    inner_bos=lookup.get(inner["references"]["evidence"]) if inner else None
    # Recover the actual grant, not a later suspension's evidence pointer.
    if inner and (not inner_bos or inner_bos["kind"]!="BOS"):
        old=[e for e in history if e["at"]<=last_open and e["lane"]=="inner" and
             e["object_id"]==inner["object_id"] and e["kind"] in {"ACQUIRED","AUTHORITY_UNKNOWN","RESUMED"}]
        inner_bos=lookup.get(old[-1]["references"]["evidence"]) if old else None
    inner_target=piv(lookup[inner_bos["references"]["target"]]) if inner_bos and inner_bos["kind"]=="BOS" else None
    actual_parent=lookup.get(inner_bos["references"].get("parent")) if inner_target else None
    parent_ok=bool(is_active(parent) and actual_parent and
                   lookup[actual_parent["references"]["protection"]]["object_id"]==parent["object_id"])
    sign=1 if target["side"]=="UP" else -1
    farther=bool(inner_target and inner_target["side"]==target["side"] and sign*(target["level"]-inner_target["level"])>0)
    over_original=None; target_reaches_original=None; original_cap=None
    if inner_target:
        inner_open=next(r[O] for r in rows if r[T]==inner_bos["at"])
        idx=max((i for i,r in enumerate(rows) if r[T]<=inner_open),default=-1)
        original_cap=stream[idx]["cap"] if idx>=0 else None
        if original_cap and original_cap["side"]==target["side"] and original_cap["known"]<=inner_open:
            over_original=sign*(rows[-1]["close"]-original_cap["level"])>0
            target_reaches_original=sign*(target["level"]-original_cap["level"])>=0
    outcome=classify(rows[-2],rows[-1],target,labels[cut],STEP)
    eligible=bool(is_active(inner) and parent_ok and key(inner["payload"]["point"])==key(pt)
                 and farther and outcome["classification"]=="CLOSE_CROSS")
    since=inner_bos["at"] if inner_bos and inner_bos["kind"]=="BOS" else (parent["at"] if parent else last_open)
    observed={}
    for name,level in (("higher_target",target),("original_parent_cap",original_cap),("inner_target",inner_target),("candidate_protection",pt)):
        if level is None:
            continue
        findings=Counter(); last_day=[]
        for a,b in zip(rows,rows[1:]):
            if b[T]<since or b[O]<level["known"]:
                continue
            info=classify(a,b,level,labels[b[T]],STEP)
            findings[info["classification"]]+=1
            if b[T]==cut:
                last_day=[info["classification"],info["reason"]]
        observed[name]={"known_at":level["known"],"observations":dict(findings),"case_candle":last_day}
    return {"cut":cut,"eligible_live_parent_and_higher_bos":eligible,
            "closes_beyond_original_cap":over_original,
            "higher_target_at_or_beyond_original_cap":target_reaches_original,
            "inner_authority":inner["payload"]["validity"] if inner else "ABSENT",
            "promotion_id":grant["id"],"prior_inner_id":inner["id"] if inner else None,
            "actual_parent_id":actual_parent["id"] if actual_parent else None,
            "observed_level_interactions":observed,
            "entry_authorized":False}


def parent_context(role, bar, event, at_open, at_close, allocation, interior_breach, unresolved, outer_allocation):
    protection,target=event["protection"],event["target"]
    kind=event["kind"]
    if unresolved or (kind=="BOS" and interior_breach):
        return None,"UNKNOWN","UNRESOLVED_PATH" if unresolved else "ORIGIN_WICK_BREACHED_BEFORE_BOS"
    if role=="outer":
        if kind=="CHOCH" and (not allocation or allocation["scope"]!="EXTERNAL_CANDIDATE"):
            return None,"UNKNOWN","NO_EXTERNAL_ALLOCATION_TO_INVALIDATE"
        return None,"EXTERNAL_CANDIDATE","INDEPENDENT_OUTER_BREAK" if kind=="BOS" else "OWN_EXTERNAL_ANCHOR_CROSS"
    anchor,cap=at_open["anchor"],at_open["cap"]
    if not anchor or not cap or not outer_allocation:
        return None,"UNKNOWN","OUTER_CONTEXT_UNAVAILABLE"
    born=outer_allocation["allocation_cut"]
    if max(anchor["known"],cap["known"],born)>bar[O]:
        return None,"UNKNOWN","OUTER_CONTEXT_NOT_KNOWN_AT_OPEN"
    if geometry_key(anchor)==geometry_key(protection):
        return None,"UNKNOWN","SAME_PIVOT_AS_OUTER_ANCHOR"
    lo,hi=sorted((anchor["level"],cap["level"]))
    if not all(lo<p<hi for p in (target["level"],protection["level"],bar["close"])):
        return None,"UNKNOWN","NOT_STRICTLY_INSIDE_PARENT"
    if not at_close["anchor"] or at_close["anchor"]["id"]!=anchor["id"] or event_side(anchor,bar["close"]):
        return None,"UNKNOWN","PARENT_ANCHOR_NOT_PRESERVED"
    if min(target["origin"],protection["origin"])<born:
        return None,"UNKNOWN","LEVEL_ORIGIN_PREDATES_PARENT_CONTEXT"
    parent={"protection":anchor,"cap":cap,"snapshot_at":at_open["cut"],"known_at":born,
            "allocation_event_id":outer_allocation["id"],
            "anchor_at_event_close":at_close["anchor"]["id"]}
    if kind=="CHOCH" and (not allocation or allocation["scope"]!="INTERNAL_CANDIDATE" or
                         allocation["parent"]["protection"]["id"]!=anchor["id"]):
        return parent,"UNKNOWN","NO_INTERNAL_ALLOCATION_ON_SAME_PARENT"
    return parent,"INTERNAL_CANDIDATE","OWN_INTERNAL_ANCHOR_CROSS" if kind=="CHOCH" else "NESTED_BREAK_PARENT_INTACT"


def follow(rows, labels, row):
    # Separate retrospective outcome; never passed back into replay or scope.
    point=row["protection"]
    for i,b in enumerate(rows):
        if b[O]<row["cut"]:
            continue
        obs=classify(rows[i-1],b,point,labels[b[T]],STEP)
        effect=obs["classification"]
        if effect in {"CLOSE_CROSS","OPEN_JUMP","INSUFFICIENT"}:
            return {"at":b[T],"observation":effect,"reason":obs["reason"]}
    return {"at":None,"observation":"RIGHT_CENSORED"}


def audit(bundle, dest):
    db=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    if seal["entry_authorized"] is not False or digest(db)!=seal["sqlite_sha256"]:
        raise ValueError("Frozen evidence mismatch")
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        rows,snaps=records(cx,"D1")
    cuts=[i for i,b in enumerate(rows) if SPLIT<=b[T]<END]
    if len(cuts)!=259 or any(b[T]>=END for b in rows):
        raise ValueError("Unexpected development boundaries")
    report={"mode":"OBSERVE_ONLY_NO_ORDER","entry_authorized":False,"holdout_opened":False,
            "baseline_sha256":seal["sqlite_sha256"],"cuts":len(cuts),"methods":{}}
    evidence={}
    for m in METHODS:
        scale=seal["scales"]["D1"]
        events,labels=replay(rows,m,scale,snaps)
        for i in cuts:
            partial,_=replay(rows[:i+1],m,scale,snaps)
            if partial!=[e for e in events if e["cut"]<=rows[i][T]]:
                raise ValueError("SLA changed when adding later bars")
        observed=[e for e in events if SPLIT<=e["cut"]<END]
        future={e["id"]:follow(rows,labels,e) for e in observed if e["kind"]=="BOS"}
        evidence[m]={"warmup_as_of":[e for e in events if e["cut"]<SPLIT],
                     "as_of":observed,"later_observations_not_inputs":future}
        report["methods"][m]={"prefix_checks":len(cuts),
                             "scope_by_lane_and_kind":dict(Counter(e["lane"]+"/"+e["kind"]+"/"+e["scope"] for e in observed)),
                             "decisions":dict(Counter(e["lane"]+"/"+e["reason"] for e in observed)),
                             "later_geometry_not_validation":dict(Counter(x.get("reason",x["observation"]) for x in future.values())),
                             "raw_later_wick_breaches_before_bos":sum(bool(e["impulse"]["interior_wick_breach_cuts"]) for e in observed if e["kind"]=="BOS")}
    def shared(k):
        return {(e["cut"],e["kind"],e["target"]["level"]):e for e in evidence[k]["as_of"] if e["lane"]=="inner"}
    a,b=map(shared,METHODS)
    pairs=[(a[k],b[k]) for k in sorted(a.keys()&b.keys())]
    report["common_inner"]=[{"label":f"PAIR_{i}","kind":x["kind"],
                             "scope":[z["scope"] for z in (x,y)],"reason":[z["reason"] for z in (x,y)],
                             "leg_types":["AFTER_OBSTACLE" if z["impulse"]["protection_after_obstacle"] else
                                          "BEFORE_OR_SAME_AS_OBSTACLE" for z in (x,y)],
                             "wick_breach":[bool(z["impulse"]["interior_wick_breach_cuts"]) for z in (x,y)]}
                            for i,(x,y) in enumerate(pairs,1)]
    dest.mkdir(parents=True,exist_ok=True)
    private=encode(evidence)
    report["private_packet_sha256"]=sha256(private).hexdigest()
    freeze(dest/"SLA45_RECONSTRUCCION_D1_PRIVADO.json",private)
    freeze(dest/"recibo_sla45_d1.json",encode(report))
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("dest",type=Path)
    args=p.parse_args()
    print(json.dumps(audit(args.bundle,args.dest),indent=2,sort_keys=True))
