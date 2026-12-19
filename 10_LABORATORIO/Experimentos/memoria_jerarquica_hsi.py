"""Read-only HSI-03 shadow: C2 principal plus a separate nested internal memory."""
import argparse
from bisect import bisect_right
from collections import Counter, deque
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sqlite3

from ensayar_fractal_estructural import SPLIT, END, FRAMES
from evidencia_cruce_hsi import classify, CONTINUOUS, UNRESOLVED
from fractal_estructural import O, T, PO, PT, mapping, displacement
from preparar_revision_c2 import digest, encode, freeze

DIRECTION={"BULLISH":"UP","BEARISH":"DOWN"}
OTHER={"UP":"DOWN","DOWN":"UP"}
# Preregistered exploratory ratio, never optimized on the 2025 evaluation.
INTERNAL_RATIO=0.5


def identify(*parts):
    return sha256(encode(parts)).hexdigest()[:24]


def micro_pivots(rows, seconds, scale, frame):
    norm, opens, closes, _, _=mapping(rows,seconds,True)
    return [{"id":identify("micro",frame,opens[p[PO]],p["direction"],p["level"]),
             "origin":opens[p[PO]],"known":closes[p[PT]],"side":p["direction"],"level":p["level"]}
            for p in displacement(norm,seconds,scale*INTERNAL_RATIO)]


def corridor(prev, opened, *, trace=None):
    def reason(code):
        if trace is not None:trace(code)
        return None
    parent, anchor, cap = prev["parent"], prev["anchor"], prev["cap"]
    if prev["bias"] not in DIRECTION:
        return reason("PRINCIPAL_NO_DIRECTION")
    if not parent or not anchor or not cap:
        return reason("MISSING_PARENT_ANCHOR_OR_CAP")
    side=DIRECTION[prev["bias"]]
    if cap["side"]!=side or anchor["side"]!=OTHER[side]:
        return reason("INCONSISTENT_SIDES")
    if cap["origin"]<parent["known"]:
        return reason("CAP_PREDATES_PARENT")
    if not anchor["known"]<=parent["known"]<=cap["known"]<=opened:
        return reason("LEVEL_NOT_AVAILABLE_AT_OPEN")
    low,high=(anchor["level"],cap["level"]) if side=="UP" else (cap["level"],anchor["level"])
    if low>=high:
        return reason("INVALID_BOUNDS")
    if trace is not None:trace("CORRIDOR_AVAILABLE")
    return low,high


def advance(state, candidates, prev, bar, bounds, boundary, seconds, *, trace=None):
    """Apply one closed bar; never write to parent or principal state."""
    def note(reason):
        if trace is not None: trace(reason)
    if not bounds or boundary==UNRESOLVED:
        note("UNRESOLVED_BOUNDARY" if boundary==UNRESOLVED else "NO_CORRIDOR")
        return state, None
    lo, hi=bounds
    if not lo < bar["close"] < hi:
        note("CLOSE_OUTSIDE_CORRIDOR")
        return state, None
    anchor=state["anchor"]
    def eligible(p):
        return p is not None and lo<p["level"]<hi and p["known"]<=bar[O]
    def crossed(p):
        return eligible(p) and classify(prev,bar,p,boundary,seconds)["classification"]=="CLOSE_CROSS"
    if crossed(anchor):
        note("CHOCH_EMITTED")
        return {"direction":None,"anchor":None,"warning":[anchor["side"],bar[T]]}, ("CHOCH",anchor)
    recent={k:[p for p in candidates[k] if eligible(p)] for k in OTHER}
    if not all(recent.values()):
        note("MISSING_OPPOSITE_OR_SAME_SIDE_CONFIRMED_IN_RANGE")
        return state, None
    up,down=recent["UP"][-1],recent["DOWN"][-1]
    side=state["direction"]
    warning=state["warning"]
    if warning:
        side=warning[0]
        if min(up["origin"],down["origin"])<warning[1]:
            note("REVERSAL_PAIR_PREDATES_WARNING")
            return state,None
    elif not side:
        if min(map(len,recent.values()))<2:
            note("NEED_TWO_CONFIRMED_PER_SIDE")
            return state,None
        high_old,low_old=recent["UP"][-2],recent["DOWN"][-2]
        side=("UP" if high_old["level"]<up["level"] and low_old["level"]<down["level"] else
              "DOWN" if high_old["level"]>up["level"] and low_old["level"]>down["level"] else None)
    if not side:
        note("PAIR_DOES_NOT_DEFINE_DIRECTION")
        return state,None
    if side:
        target,new=(up,down) if side=="UP" else (down,up)
        direction_valid=(new["level"]<bar["close"] if side=="UP" else new["level"]>bar["close"])
        target_crossed=crossed(target)
        if target_crossed and direction_valid:
            if anchor and new["origin"]<=anchor["origin"]:
                new=anchor
            note("BOS_EVENT")
            return {"direction":side,"anchor":new,"warning":None},("BOS",target)
        note("PARTNER_NOT_VALID_AT_CLOSE" if target_crossed and not direction_valid else
             "INTERACTION_"+classify(prev,bar,target,boundary,seconds)["classification"])
    return state,None


def run(rows, snapshots, seconds, scale, frame, *, diagnostics=None):
    pivots=micro_pivots(rows,seconds,scale,frame)
    recent={k:deque(maxlen=2) for k in OTHER}
    cursor=0
    last_choch=None
    active_id=None
    previous_event=None
    last_signature=None
    state={"direction":None,"anchor":None,"warning":None}
    accepted_bos=set()
    events=[]
    count=Counter()
    def tally(group,key):
        if diagnostics is not None:
            k=diagnostics.setdefault(group,Counter());k[key]+=1
    for i,bar in enumerate(rows):
        t=bar[T]
        snap=snapshots[t]
        prev=snapshots[rows[i-1][T]] if i else None
        pre_parent=prev["parent"] if prev else None
        pid=pre_parent["id"] if pre_parent else None
        post=snap["parent"]
        post_id=post["id"] if post else None
        boundary=snap["boundary"]
        if active_id!=pid or boundary==UNRESOLVED:
            state={"direction":None,"anchor":None,"warning":None}
            for values in recent.values():
                values.clear()
            active_id=pid
            accepted_bos.clear()
        while cursor<len(pivots) and pivots[cursor]["known"]<=bar[O]:
            p=pivots[cursor]
            if t>=SPLIT:tally("pivot_admission",("NO_PRIOR_PARENT" if not pre_parent else
                       "ORIGIN_OLDER_THAN_PARENT" if p["origin"]<pre_parent["known"] else "ADMITTED"))
            if pre_parent and p["origin"]>=pre_parent["known"]:
                if t>=SPLIT and len(recent[p["side"]])==2:tally("additional","QUEUE_EVICTION")
                recent[p["side"]].append(p)
            cursor+=1
        bounds=corridor(prev,bar[O],trace=(lambda k:tally("corridor_by_close",k)) if diagnostics is not None and t>=SPLIT else None) if prev else None
        if t>=SPLIT:tally("boundary_by_close",boundary)
        marked=None
        range_ok=bool(bounds and bounds[0]<bar["close"]<bounds[1])
        invalidated_inside=bool(state["anchor"] and (not bounds or
                                  not bounds[0]<state["anchor"]["level"]<bounds[1]))
        why=[]
        if state["direction"] and (not range_ok or invalidated_inside):
            why.append("ACTIVE_SCOPE_SUSPENDED_OUTSIDE_OR_NO_CORRIDOR" if not range_ok else "ACTIVE_ANCHOR_OUTSIDE")
            state={"direction":None,"anchor":None,"warning":None}
            if t>=SPLIT:
                count["scope_suspended"]+=1
        elif i and range_ok:
            candidate,marked=advance(state,recent,rows[i-1],bar,bounds,boundary,seconds,
                                     trace=why.append if diagnostics is not None else None)
            if marked and marked[0]=="BOS" and marked[1]["id"] in accepted_bos:
                if t>=SPLIT:
                    count["repeated_bos_suppressed"]+=1
                marked=None
                why[:]=["REPEATED_BOS_SUPPRESSED"]
            else:
                state=candidate
                if marked and marked[0]=="BOS":
                    accepted_bos.add(marked[1]["id"])
        if t>=SPLIT:
            tally("close_terminal",why[-1] if why else "NO_CORRIDOR" if not bounds else
                  "CLOSE_OUTSIDE_CORRIDOR" if not range_ok else "NO_PREVIOUS_BAR")
            if active_id!=post_id:tally("additional","PARENT_CHANGED_AT_CLOSE")
        marker=None
        if marked:
            kind,p=marked
            marker={"id":identify("hsi03",frame,kind,t,p["id"],pid),"kind":kind,
                    "known":t,"level_id":p["id"],"level_known":p["known"],"level":p,
                    "parent_id":pid,"parent_known":pre_parent["known"],
                    "anchor_id":state["anchor"]["id"] if state["anchor"] else None}
            assert pre_parent["known"]<=bar[O] and p["known"]<=bar[O]<t
            if kind=="CHOCH":
                last_choch=marker["id"]
        # Parent updates have authority over child scope, not vice versa.
        if pid!=post_id:
            state={"direction":None,"anchor":None,"warning":None}
        principal={k:snap[k] for k in ("bias","parent","anchor","last_choch")}
        internal={"direction":state["direction"],"anchor":state["anchor"],"warning":state["warning"],
                  "last_choch":last_choch,"parent_id":post_id if post_id==pid else None,
                  "status":"ACTIVE" if state["direction"] else "TRANSITION" if state["warning"] else
                  "WAIT_PARENT_OR_CORRIDOR" if not range_ok or pid!=post_id else "WAIT_STRUCTURE"}
        payload={"principal":principal,"internal":internal,"entry_authorized":False,
                 "scope":"OBSERVE_ONLY_NO_ORDER"}
        signature=sha256(encode(payload)).hexdigest()
        if signature!=last_signature or marker:
            eid=identify("state",frame,t,signature)
            events.append({"id":eid,"known":t,"previous_id":previous_event,"state":payload,"marker":marker})
            previous_event=eid
            last_signature=signature
        if t>=SPLIT:
            count["cuts"]+=1
            count["corridor_prior"]+=bool(bounds)
            count["close_inside_prior_corridor"]+=range_ok
            if range_ok and boundary==CONTINUOUS:
                count["continuous_inside"]+=1
                eligible={k:sum(bounds[0]<p["level"]<bounds[1] for p in q) for k,q in recent.items()}
                count["one_confirmed_each"]+=all(eligible.values())
                count["two_confirmed_each"]+=all(n>=2 for n in eligible.values())
            count["simultaneous_directions"]+=bool(internal["direction"] and principal["bias"] in DIRECTION)
            count["internal_countertrend"]+=bool(internal["direction"] and
                principal["bias"] in DIRECTION and internal["direction"]!=DIRECTION[principal["bias"]])
            count["principal_diff"]+=principal["bias"]!=snap["bias"] or principal["anchor"]!=snap["anchor"]
            if marker:
                count[marker["kind"]]+=1
    if diagnostics is not None:
        for p in pivots[cursor:]:
            if p["known"]>=SPLIT:tally("pivot_unconsumed","NO_LATER_OBSERVED_OPEN")
    return events, dict(count)


def hierarchy_h4(events, *, atomic=False):
    """Phase-2 append-only H4 geometry. References are never authority grants."""
    from fractal_estructural import boundary
    prev_bar=None
    latest={}
    legs={}
    root=None
    expansion=None
    reset_at=None
    prior_close=None
    candle=None
    serial=0
    history=[]
    def emit(kind, tag, refs, *, point=None, parent=None, **data):
        nonlocal serial
        serial+=1
        node=dict(id=f'{candle["id"]}:hierarchy:{serial}',kind=kind,lane="data",
            at=candle["at"],available_at=candle["at"],origin=point["origin"] if point else candle["origin"],
            price=point["price"] if point else candle["payload"]["close"],
            object_id=point["object_id"] if point else candle["object_id"],
            references={"hierarchy_candle":candle["id"],**refs},
            payload={"classification":tag,"authority":False,"entry_authorized":False,**data})
        if parent: node["references"]["hierarchy_parent"]=parent["node"]["id"]
        history.append(node)
        return node
    def broken(leg, value):
        return value<leg["lo"] if leg["side"]=="UP" else value>leg["hi"]
    def bounds_relation(leg, low, high):
        if leg["lo"]<low<high<leg["hi"]:return "CONTAINED"
        if leg["lo"]<=low<high<=leg["hi"]:return "BOUNDARY_TOUCH"
        return "OUTSIDE"
    def descends(key, ancestor):
        while key in legs:
            if key==ancestor:return True
            key=legs[key]["parent"]
        return False
    def consume(nodes):
        nonlocal root,expansion,reset_at,prev_bar,prior_close
        if candle is None:return
        row=candle["payload"]; t=row[T]; op=row[O]; close=row["close"]
        cal=boundary(prev_bar,row,14400,tolerate_96h=True) if prev_bar else "START"
        # Never decide against geometry introduced at the same close.
        if prev_bar:
            obsolete=[]
            if cal==UNRESOLVED:
                emit("HIERARCHY_PHASE","DISCONTINUITY",{},continuity=cal,reason="CONTEXT_RESET")
                latest.clear(); legs.clear(); root=expansion=None; reset_at=t
            else:
                for key,leg in tuple(legs.items()):
                    if leg["node"]["at"]>op:continue
                    if broken(leg,close) or (cal!=CONTINUOUS and broken(leg,row["open"])):
                        emit("HIERARCHY_PHASE","INVALIDATED" if cal==CONTINUOUS else "REOPEN_COMPROMISED",{},
                             parent=leg,continuity=cal,reason="ORIGIN_BOUNDARY_BREACHED")
                        obsolete.append(key)
                lost=[k for k in legs if any(descends(k,x) for x in obsolete)]
                for k in lost: legs.pop(k)
                if root in lost:
                    root=expansion=None; latest.clear(); reset_at=t
                if root in legs and expansion is None and cal==CONTINUOUS:
                    leg=legs[root]; target=leg["hi"] if leg["side"]=="UP" else leg["lo"]
                    crossed=(prior_close<=target<close if leg["side"]=="UP" else prior_close>=target>close)
                    if crossed and leg["node"]["at"]<=op:
                        expansion=emit("HIERARCHY_PHASE","EXPANSION",{},parent=leg,continuity=cal,
                                       eligibility="REVIEW_CANDIDATE",observed_open=op,reason="KNOWN_TARGET_CROSSED_BY_CLOSE")
                elif root in legs and cal!=CONTINUOUS:
                    leg=legs[root]; target=leg["hi"] if leg["side"]=="UP" else leg["lo"]
                    beyond=any(x>target if leg["side"]=="UP" else x<target for x in (row["open"],close))
                    if beyond:
                        emit("HIERARCHY_PHASE","GAP_NOT_EXPANSION",{},parent=leg,
                             continuity=cal,reason="NO_CONTINUOUS_CLOSE_CROSS")
        # Legacy is kept for the frozen reference. Experimental groups read the
        # same snapshot: no leg or pivot from this close can qualify its peer.
        snapshot=latest.copy() if atomic else latest
        drafts=[]
        def record(draft):
            tag, refs, point, parent, data=draft
            current=legs.get(root)
            node=emit("HIERARCHY_LEG",tag,refs,point=point,parent=parent,**data)
            return node,current

        def commit(draft):
            nonlocal root,expansion
            tag,_,point,parent,data=draft
            node,current=record(draft)
            if tag=="EXTERNAL_REPLACEMENT_CANDIDATE":
                emit("HIERARCHY_PHASE","REFERENCE_REPLACED",{"hierarchy_transition":node["id"]},
                     parent=current,reason="PROVISIONAL_REPLACEMENT_NO_AUTHORITY")
                legs.clear(); root=expansion=None
            if tag!="UNCLASSIFIED":
                legs[node["id"]]={"node":node,"lo":data["lower"],"hi":data["upper"],
                                  "side":point["payload"]["side"],"depth":data["depth"],
                                  "parent":parent["node"]["id"] if parent and root is not None else None}
                if root is None:root=node["id"]

        def propose(tag,refs,point,parent=None,**data):
            draft=(tag,refs,point,parent,data)
            if atomic:drafts.append(draft)
            else:commit(draft)

        sequence=sorted(nodes,key=lambda p:(p["origin"],p["id"])) if atomic else nodes
        if atomic and len({p["payload"]["side"] for p in nodes})!=len(nodes):
            raise ValueError("Atomic H4 requires at most one confirmed pivot per side and close")
        for point in sequence:
            side=point["payload"]["side"]
            opposite=snapshot.get(OTHER[side])
            if not atomic: latest[side]=point
            refs={"hierarchy_end":point["id"]}
            if opposite is None or opposite["origin"]>=point["origin"] or (
                reset_at is not None and min(opposite["origin"],point["origin"])<reset_at):
                propose("UNCLASSIFIED",refs,point,side=side,
                     reason="NO_EARLIER_OPPOSITE_CONFIRMED_AFTER_RESET")
                continue
            refs["hierarchy_start"]=opposite["id"]
            low,high=sorted((opposite["price"],point["price"]))
            if low>=high or (side=="UP" and opposite["price"]>=point["price"]) or (
                side=="DOWN" and opposite["price"]<=point["price"]):
                propose("UNCLASSIFIED",refs,point,side=side,reason="DEGENERATE_LEG")
                continue
            current=legs.get(root)
            parent=None; classification="UNCLASSIFIED"; why="OVERLAP_OR_UNPROVEN_EXTENSION"; depth=0
            eligible="NOT_ELIGIBLE"
            if current is None:
                classification,why="EXTERNAL_REFERENCE","INITIAL_GEOMETRIC_REFERENCE_ONLY"
            else:
                # Parent must predate the child leg's origin, not just its confirmation.
                candidates=[l for l in legs.values() if l["node"]["at"]<=opposite["origin"]
                            and bounds_relation(l,low,high)=="CONTAINED"]
                # Deeper established lineage takes precedence; no size grants authority.
                candidates.sort(key=lambda l:(-l["depth"],l["hi"]-l["lo"],-l["node"]["at"],l["node"]["id"]))
                if candidates:
                    parent=candidates[0]; depth=parent["depth"]+1
                    classification="RETRACEMENT" if parent["side"]!=side else "NESTED_INTERNAL"
                    why="STRICT_PRICE_CONTAINMENT_UNDER_PREKNOWN_PARENT"
                elif expansion and expansion["at"]<=op and side==current["side"] and (
                    high>current["hi"] if side=="UP" else low<current["lo"]
                ) and current["node"]["at"]<=opposite["origin"] and point["origin"]>=expansion["payload"]["observed_open"]:
                    parent=current;refs["hierarchy_witness"]=expansion["id"]
                    classification,why,eligible="EXTERNAL_REPLACEMENT_CANDIDATE","CONFIRMED_LEG_AFTER_PRIOR_CLOSE_CROSS","REVIEW_CANDIDATE"
                elif bounds_relation(current,low,high)=="BOUNDARY_TOUCH":
                    why="BOUNDARY_TOUCH_NOT_STRICT_CONTAINMENT"
                elif bounds_relation(current,low,high)=="CONTAINED":
                    why="PARENT_NOT_KNOWN_AT_CHILD_ORIGIN"
            propose(classification,refs,point,parent=parent,
                    lower=low,upper=high,side=side,depth=depth,reason=why,eligibility=eligible)
        if atomic:
            eligible_drafts=[d for d in drafts if d[0]!="UNCLASSIFIED"]
            # One geometric root and one internal proposal slot exist today.
            # Competing updates must not overwrite one another. The old snapshot
            # survives; both alternatives remain inspectable with their own IDs.
            conflict=len(eligible_drafts)>1
            for tag,refs,point,parent,data in drafts:
                decision="REJECTED" if tag=="UNCLASSIFIED" else "UNRESOLVED" if conflict else "ACCEPTED"
                detail={"batch_decision":decision,"batch_proposed_classification":tag,
                        "batch_proposed_reason":data["reason"],"batch_size":len(nodes)} if len(nodes)>1 else {}
                if conflict and tag!="UNCLASSIFIED":
                    # Keep proposed lineage in metadata; a typed parent edge would
                    # represent admitted containment and be read as such.
                    refs=dict(refs)
                    if parent: refs["hierarchy_proposed_parent"]=parent["node"]["id"]
                    tag,parent="UNCLASSIFIED",None
                    data={**data,"reason":"SIMULTANEOUS_INCOMPARABLE_PROPOSALS","eligibility":"NOT_ELIGIBLE"}
                commit((tag,refs,point,parent,{**data,**detail}))
            latest.update((p["payload"]["side"],p) for p in sequence)
        prev_bar=row;prior_close=close
    group=[]
    for e in events:
        if e["kind"]=="CANDLE":
            consume(group);candle=e;group=[]
        elif e["kind"]=="FRACTAL_CONFIRMED":
            group.append(e)
    consume(group)
    return history



def as_of(events, cut):
    i=bisect_right(events,cut,key=lambda e:e["known"])-1
    return events[i]["state"] if i>=0 else None


def records(db, frame):
    rows=[json.loads(d) for d, in db.execute("""SELECT data FROM nodes WHERE method='C2'
        AND frame=? AND kind='CANDLE' AND t<? ORDER BY t""",(frame,END))]
    sql="""SELECT b.t,json_extract(b.data,'$.state'),a.id,a.t,p.id,p.t,p.data,h.id,h.t,h.data,
             l.id,l.t,l.data,z.id,json_extract(g.data,'$.label')
        FROM nodes b
        LEFT JOIN edges ea ON ea.src=b.id AND ea.relation='active_structure' LEFT JOIN nodes a ON a.id=ea.dst
        LEFT JOIN edges ep ON ep.src=a.id AND ep.relation='protected' LEFT JOIN nodes p ON p.id=ep.dst
        LEFT JOIN edges eh ON eh.src=b.id AND eh.relation='UP' LEFT JOIN nodes h ON h.id=eh.dst
        LEFT JOIN edges el ON el.src=b.id AND el.relation='DOWN' LEFT JOIN nodes l ON l.id=el.dst
        LEFT JOIN edges ez ON ez.src=b.id AND ez.relation='last_choch_reference' LEFT JOIN nodes z ON z.id=ez.dst
        LEFT JOIN edges eg ON eg.src=b.id AND eg.relation='boundary' LEFT JOIN nodes g ON g.id=eg.dst
        WHERE b.method='C2' AND b.frame=? AND b.kind='BIAS' AND b.t<? ORDER BY b.t"""
    def point(key,known,data):
        if key is None:
            return None
        p=json.loads(data)
        return {"id":key,"known":known,"origin":p[PO],"side":p["direction"],"level":p["level"]}
    out={}
    for t,side,a,at,p,pt,pd,h,ht,hd,l,lt,ld,z,label in db.execute(sql,(frame,END)):
        assert t not in out
        out[t]={"bias":side,"parent":{"id":a,"known":at} if a else None,
                "anchor":point(p,pt,pd),"cap":point(h,ht,hd) if side=="BULLISH" else point(l,lt,ld),
                "last_choch":z,"boundary":label or CONTINUOUS}
    assert set(out)=={r[T] for r in rows}
    return rows,out



def render_panel(cards):
    colors={"UP":"#67e0a3","DOWN":"#f291aa","BULLISH":"#67e0a3","BEARISH":"#f291aa",
            "TRANSITION":"#ffcf70","NEUTRAL":"#829df5"}
    title="ICT4 HSI-03 | Dos memorias, desarrollo 2025"
    html=["<!doctype html><meta charset=utf-8><title>"+title+"</title>",
          "<style>body{font:16px system-ui;background:#101829;color:#eef4ff;margin:3vw}svg{width:100%;max-width:1100px}small,summary{color:#b6c6e2}li{margin:.2em}</style>",
          "<h1>"+title+"</h1><p>Verde: alcista. Rosa: bajista. Amarillo: transicion. Azul: rango. Gris: sin direccion.</p>",
          "<p>Panel de laboratorio, no grafico de precios ni senal. Escala horizontal: cierres observados, no dias calendario. Eje del broker, UTC no certificado.</p>"]
    for frame,(times,events) in cards.items():
        html.append(f"<h2>{frame}</h2><svg viewBox='0 0 1100 55' role='img' aria-label='Estados por cierre {frame}'>")
        # A block covers only contiguous index runs with the same displayed state.
        for layer,y in (("principal",6),("internal",30)):
            html.append(f"<text x='0' y='{y+13}' font-size='14' fill='#eff7ff'>{layer}</text>")
            buf=[]
            for t in times:
                v=as_of(events,t)[layer]
                buf.append(v.get("bias",v.get("direction") or v.get("status","UNKNOWN")))
            from itertools import groupby
            i=0
            for state, group in groupby(buf):
                n=sum(1 for _ in group)
                pos=102+980*i/len(buf); width=980*n/len(buf)
                a=datetime.fromtimestamp(times[i],timezone.utc).date().isoformat()
                b=datetime.fromtimestamp(times[i+n-1],timezone.utc).date().isoformat()
                html.append(f"<rect x='{pos:.4f}' y='{y}' width='{width:.4f}' height='16' fill='{colors.get(state,'#34415d')}'><title>{a} a {b}: {escape(str(state))}</title></rect>")
                i+=n
        html.append("</svg>")
        marks=[e for e in events if e["marker"] and e["known"]>=SPLIT]
        html.append(f"<details><summary>{len(marks)} cambios internos, con padre y fecha</summary><ul>")
        for e in marks:
            m=e["marker"]
            t=datetime.fromtimestamp(e["known"],timezone.utc).isoformat()
            html.append(f"<li>{t} {m['kind']} interno; padre {escape(m['parent_id'])}</li>")
        html.append("</ul></details>")
    return "".join(html).encode("utf-8")


def audit(bundle,dest):
    path=bundle/"estructura.sqlite3"
    receipt=json.loads((bundle/"recibo.json").read_bytes())
    if digest(path)!=receipt["sqlite_sha256"] or receipt["entry_authorized"] is not False:
        raise ValueError("Unexpected or executable input.")
    result={"baseline_sha256":receipt["sqlite_sha256"],"development_year":2025,
            "internal_ratio_frozen_for_experiment":INTERNAL_RATIO,"frames":{},
            "entry_authorized":False,"opened_oos":False,"independent_labels":False}
    dest.mkdir(parents=True,exist_ok=True)
    panel={}
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        for frame,seconds in FRAMES.items():
            rows, snaps=records(db,frame)
            scale=receipt["scales"][frame]
            events,count=run(rows,snaps,seconds,scale,frame)
            available=[e["known"] for e in events]
            assert available==sorted(set(available))
            by_time={r[T]:i for i,r in enumerate(rows)}
            eval_times=[r[T] for r in rows if SPLIT<=r[T]<END]
            selected=set(eval_times[::max(1,len(eval_times)//12)])|{eval_times[-1]}
            marked=[e["known"] for e in events if e["marker"] and e["known"]>=SPLIT]
            selected.update(marked[::max(1,len(marked)//8)])
            snapshots_from_journal=0
            for t in eval_times:
                state=as_of(events,t)
                if any(state["principal"][k]!=snaps[t][k] for k in ("bias","parent","anchor","last_choch")):
                    raise ValueError("Shadow changed the frozen principal state.")
                snapshots_from_journal+=1
            for t in selected:
                i=by_time[t]
                prefix,_=run(rows[:i+1],snaps,seconds,scale,frame)
                assert prefix==events[:bisect_right(available,t)]
            assert all(e["previous_id"]==(events[i-1]["id"] if i else None) for i,e in enumerate(events))
            body=encode(events)
            key=freeze(dest/f"grafo_{frame}_PRIVADO.json",body)
            panel[frame]=(eval_times,events)
            result["frames"][frame]={**count,"journal_nodes":len(events),
                 "journal_sha256":key,"prefixes_rebuilt":len(selected),
                 "snapshots_from_journal":snapshots_from_journal}
    result["panel_sha256"]=freeze(dest/"estado_doble_PRIVADO.html",render_panel(panel))
    freeze(dest/"recibo_hsi03.json",encode(result))
    return result


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle",type=Path)
    ap.add_argument("dest",type=Path)
    a=ap.parse_args()
    print(json.dumps(audit(a.bundle.resolve(),a.dest.resolve()),indent=2,sort_keys=True))


def authority_h4(events, hierarchy, *, atomic=False):
    """Laboratory H4 overlay; consumes only the information available at each open."""
    from decimal import Decimal
    from evidencia_cruce_hsi import classify
    from fractal_estructural import boundary
    from collections import defaultdict

    confirm=defaultdict(list); facts=defaultdict(list)
    for e in events:
        if e["kind"]=="FRACTAL_CONFIRMED": confirm[e["at"]].append(e)
    for e in hierarchy: facts[e["at"]].append(e)
    pivots={}; latest={}; parents={}; closed_legs=set()
    allocated={}; proposed={}; retired=set(); crossed=set()
    recovery={"outer":None,"inner":None}
    result=[]; prior=None
    candles=(e for e in events if e["kind"]=="CANDLE")

    def ancestry_ok(leg):
        while leg:
            if leg in closed_legs: return False
            leg=parents.get(leg)
        return True

    for candle in candles:
        bar=candle["payload"]; cut=candle["at"]; op=bar[O]
        def emit(kind, lane, classification, point=None, refs=None, **data):
            eid=f'{candle["id"]}:authority:{len(result)+1}'
            node=dict(id=eid,kind=kind,lane=lane,at=cut,available_at=cut,
                      origin=point["origin"] if point else candle["origin"],
                      price=point["price"] if point else bar["close"],
                      object_id=point["object_id"] if point else candle["object_id"],
                      references={"h4_crossing_candle":candle["id"],**(refs or {})},
                      payload=dict(classification=classification,scope={"outer":"EXTERNAL","inner":"INTERNAL","data":"LOCAL"}[lane],
                                   entry_authorized=False,**data))
            result.append(node)
            return node

        def refs_for(slot, *, actor=None):
            refs={"h4_leg":slot["leg"],"h4_reference_protection":slot["protect"]["id"]}
            if actor:
                refs.update(h4_previous_authority=actor["allocation"]["id"],h4_previous_protection=actor["protect"]["id"])
            return refs

        def transition(lane, validity, slot, rule, *, previous=None, cause=None):
            refs={"h4_leg":slot["leg"],"h4_target":slot["cap"]["id"]}
            if previous:
                refs.update(h4_previous_authority=previous["allocation"]["id"],
                            h4_previous_protection=previous["protect"]["id"])
            if cause: refs["h4_structural_cause"]=cause["id"]
            if validity=="ACTIVE": refs["h4_new_protection"]=slot["protect"]["id"]
            else: refs["h4_previous_protection"]=slot["protect"]["id"]
            status=emit("H4_AUTHORITY",lane,validity,slot["protect"],refs,validity=validity,
                        reason=rule,direction=slot["side"],authority=validity=="ACTIVE")
            return status

        def lose(lane,slot,kind,reason,cause=None):
            transition(lane,kind,slot,reason,previous=slot,cause=cause)
            allocated.pop(lane,None); proposed.pop(lane,None); recovery[lane]=cut
            if kind=="INVALIDATED": retired.add((lane,slot["protect"]["object_id"]))

        if prior is not None:
            cal=boundary(prior,bar,14400,tolerate_96h=True)
            read={}
            def evidence(point):
                if point["id"] not in read:
                    if point["at"]>op: raise ValueError("H4 level unavailable at opening")
                    ev=classify(prior,bar,dict(id=point["id"],side=point["payload"]["side"],
                                         origin=point["origin"],known=point["at"],level=point["price"]),cal,14400)
                    read[point["id"]]=ev
                return read[point["id"]]
            def compromised(point):
                sign=1 if point["payload"]["side"]=="UP" else -1
                return any(sign*(Decimal(str(bar[k]))-Decimal(str(point["price"])))>0 for k in ("open","close"))
            def log(point,lane,slot,role,actor=None):
                ev=evidence(point); tag=ev["classification"]
                if tag in {"NO_INTERACTION","NO_NEW_CROSS"}: return tag
                previous=(lane,point["object_id"]) in crossed
                label="REPEATED_CROSS" if tag=="CLOSE_CROSS" and previous else (
                      "LOCAL_BREAK" if tag=="CLOSE_CROSS" and not slot else tag)
                jump=tag=="OPEN_JUMP" or (cal!=CONTINUOUS and compromised(point)
                                         and ((prior["close"]<=point["price"]<bar["open"]) if point["payload"]["side"]=="UP"
                                              else (prior["close"]>=point["price"]>bar["open"])))
                refs={"h4_target":point["id"],**(refs_for(slot,actor=actor) if slot else {})}
                emit("H4_INTERACTION",lane,label,point,refs,evidence=tag,role=role,reason=ev["reason"],
                     boundary=cal,known_at=point["at"],opening_gap=jump,
                     body_cross=(bar["open"]<point["price"]<bar["close"] if point["payload"]["side"]=="UP"
                                 else bar["open"]>point["price"]>bar["close"]),authority=False)
                return label

            evaluated=set(); old=dict(allocated); starts=dict(proposed); will_lose=set()
            lost_here={h["references"].get("hierarchy_parent") for h in facts[cut]
                       if h["payload"]["classification"] in {"INVALIDATED","REOPEN_COMPROMISED"}}
            external_transfer=False
            # Evaluate prior authority only. New confirmations and allocations never qualify on this candle.
            for lane,actor in old.items():
                protector=actor["protect"]
                tag=log(protector,lane,actor,"PROTECTION",actor); evaluated.add(protector["id"])
                if cal==UNRESOLVED or (cal!=CONTINUOUS and compromised(protector)):
                    will_lose.add(lane)
                    lose(lane,actor,"SUSPENDED","UNVERIFIED_CONTINUITY_OR_REOPENED_BEYOND_PROTECTION")
                elif tag in {"CLOSE_CROSS","REPEATED_CROSS"}:
                    crossed.add((lane,protector["object_id"])); will_lose.add(lane)
                    choch=emit("CHOCH",lane,"EXTERNAL_CHOCH" if lane=="outer" else "INTERNAL_CHOCH",protector,
                               {"h4_target":protector["id"],**refs_for(actor,actor=actor)},
                               reason="CONTINUOUS_CLOSE_BEYOND_PREKNOWN_PROTECTION",transition="WARNING_NOT_REVERSAL",authority=False)
                    lose(lane,actor,"INVALIDATED","PROTECTION_BROKEN_ON_CONTINUOUS_CLOSE",choch)
            if "outer" in will_lose and "inner" in allocated:
                will_lose.add("inner")
                lose("inner",allocated["inner"],"SUSPENDED","EXTERNAL_AUTHORITY_CONTEXT_LOST")
            for lane in ("outer","inner"):
                if lane not in starts: continue
                target_slot=starts[lane]; target=target_slot["cap"]; actor=old.get(lane)
                tag=log(target,lane,target_slot,"TARGET",actor); evaluated.add(target["id"])
                if tag!="CLOSE_CROSS": continue
                crossed.add((lane,target["object_id"]))
                if (lane in will_lose or (lane=="inner" and ("outer" in will_lose or external_transfer))
                    or target_slot["leg"] in lost_here or target_slot.get("parent") in lost_here
                    or not ancestry_ok(target_slot["leg"])
                    or not ancestry_ok(target_slot.get("parent"))
                    or (lane,target_slot["protect"]["object_id"]) in (retired | crossed)
                    or compromised(target_slot["protect"])
                    or (actor and (actor["side"]!=target_slot["side"] or
                        (actor["cap"]["price"]>=target["price"] if actor["side"]=="UP" else actor["cap"]["price"]<=target["price"])))):
                    emit("H4_INTERACTION",lane,"INSUFFICIENT_STRUCTURAL_EVIDENCE",target,
                         {"h4_target":target["id"],**refs_for(target_slot,actor=actor)},
                         evidence="CLOSE_CROSS",reason="CONFLICTING_OR_UNAVAILABLE_AUTHORITY",authority=False)
                    continue
                event=emit("BOS",lane,"EXTERNAL_BOS" if lane=="outer" else "INTERNAL_BOS",target,
                           {"h4_target":target["id"],**({"h4_leg":target_slot["leg"],
                            "h4_previous_authority":actor["allocation"]["id"],"h4_previous_protection":actor["protect"]["id"]}
                            if actor else {"h4_leg":target_slot["leg"]}),
                            "h4_new_protection":target_slot["protect"]["id"]},
                           reason="CONTINUOUS_CLOSE_BEYOND_PREKNOWN_TARGET",transition="REPLACE" if actor else "ACQUIRE",
                           authority=False)
                state=transition(lane,"ACTIVE",target_slot,"FRESH_SAME_DIRECTION_EXTENSION" if actor else "ACQUISITION_BY_CLOSED_BREAK",
                                 previous=actor,cause=event)
                if lane=="outer" and actor:
                    external_transfer=True
                    if "inner" in allocated: lose("inner",allocated["inner"],"SUSPENDED","EXTERNAL_REFERENCE_TRANSFERRED")
                allocated[lane]={**target_slot,"allocation":state}
                # Keep this target for repeated-cross diagnostics, never to create another BOS.
            for point in latest.values():
                if point["id"] in evaluated: continue
                tag=log(point,"data",None,"UNSCOPED")
                if tag=="LOCAL_BREAK": crossed.add(("data",point["object_id"]))
        # The transition at this close is not part of the opening snapshot above.
        for h in facts[cut]:
            label=h["payload"]["classification"]; r=h["references"]
            if label in {"INVALIDATED","REOPEN_COMPROMISED","DISCONTINUITY"}:
                if label=="DISCONTINUITY":
                    closed_legs.update(parents); proposed.clear()
                    for scope in recovery: recovery[scope]=cut
                if "hierarchy_parent" in r: closed_legs.add(r["hierarchy_parent"])
                for lane,slot in tuple(proposed.items()):
                    if not ancestry_ok(slot["leg"]): proposed.pop(lane)
        confirmations=sorted(confirm[cut],key=lambda p:(p["origin"],p["id"])) if atomic else confirm[cut]
        for point in confirmations:
            pivots[point["id"]]=point; latest[point["payload"]["side"]]=point
        for h in facts[cut]:
            label=h["payload"]["classification"]; r=h["references"]
            if label not in {"EXTERNAL_REFERENCE","EXTERNAL_REPLACEMENT_CANDIDATE","NESTED_INTERNAL","RETRACEMENT"}: continue
            lane="outer" if label.startswith("EXTERNAL") else "inner"
            parent=r.get("hierarchy_parent"); parents[h["id"]]=parent
            cap=pivots[r["hierarchy_end"]]; protector=pivots[r["hierarchy_start"]]
            if not ancestry_ok(h["id"]) or (recovery[lane] is not None and protector["origin"]<recovery[lane]): continue
            if ((lane,protector["object_id"]) in retired or (lane,protector["object_id"]) in crossed
                or (lane,cap["object_id"]) in crossed): continue
            actor=allocated.get(lane); side=cap["payload"]["side"]
            if actor and (side!=actor["side"] or
                          not (cap["price"]>actor["cap"]["price"] if side=="UP" else cap["price"]<actor["cap"]["price"])): continue
            proposed[lane]=dict(leg=h["id"],parent=parent,side=side,cap=cap,protect=protector)
        prior=bar
    return result



def reading_h4(events, hierarchy, authority):
    """Append only structural readings at closed candles; no authority is inferred here."""
    from itertools import groupby

    history=[]; legs={}; closed=set(); lanes={}; remembered={}
    grants={}; lookup={}; latest_ref=None; geometrical_break=None
    last=None; expansion_ended=set()
    directional={"UP":"BULLISH","DOWN":"BEARISH"}
    stream=sorted(events+hierarchy+authority,key=lambda e:e["at"])

    def ancestry(leg, root=None, *, live=True):
        seen=set()
        while leg is not None and leg in legs:
            if (live and leg in closed) or leg in seen: return False
            if leg==root: return True
            seen.add(leg)
            point=legs[leg]
            # A replacement's parent link records lineage, not current containment.
            if point["payload"]["classification"].startswith("EXTERNAL"): break
            leg=point["references"].get("hierarchy_parent")
        return root is None

    def lane_value(lane):
        event=lanes.get(lane)
        if not event:
            return dict(direction="UNKNOWN",remembered="UNKNOWN",status="UNKNOWN",protection=None,
                        previous_protection=None,authority=None,target=None)
        p=event["payload"]; r=event["references"]
        protection=lookup.get(r.get("h4_new_protection"))
        previous=lookup.get(r.get("h4_previous_protection"))
        target=lookup.get(r.get("h4_target")) if protection else None
        def level(x):
            return None if x is None else dict(id=x["id"],object_id=x["object_id"],price=x["price"],
                                               side=x["payload"]["side"],known_at=x["available_at"])
        return dict(direction=directional[p["direction"]] if p["validity"]=="ACTIVE" else
                    "TRANSITION" if p["validity"]=="INVALIDATED" else "UNKNOWN",
                    remembered=remembered[lane],status=p["validity"],protection=level(protection),
                    previous_protection=level(previous),authority=event["id"],target=level(target))

    for cut, group in groupby(stream,key=lambda e:e["at"]):
        candle=None; consequences=[]
        for e in group:
            lookup[e["id"]]=e
            kind=e["kind"]; p=e["payload"]; r=e["references"]; tag=p.get("classification")
            if kind=="CANDLE": candle=e
            elif kind=="HIERARCHY_LEG" and tag!="UNCLASSIFIED":
                legs[e["id"]]=e
                if tag.startswith("EXTERNAL"):
                    latest_ref=e["id"]; geometrical_break=None
            elif kind=="HIERARCHY_PHASE":
                if tag=="DISCONTINUITY":
                    closed.update(legs); latest_ref=None; geometrical_break=None
                    consequences.append(e)
                elif tag in {"INVALIDATED","REOPEN_COMPROMISED","REFERENCE_REPLACED"}:
                    closed.add(r["hierarchy_parent"])
                    consequences.append(e)
                elif tag in {"EXPANSION","GAP_NOT_EXPANSION"}:
                    if r.get("hierarchy_parent")==latest_ref:
                        geometrical_break=e["id"]
                        consequences.append(e)
            elif kind=="H4_AUTHORITY":
                lane=e["lane"]
                if p["validity"]=="ACTIVE":
                    remembered[lane]=directional[p["direction"]]
                    grants[lane]=e
                lanes[lane]=e
                consequences.append(e)
        if candle is None: raise ValueError("H4 reading requires closed candle for every event")
        outer=lane_value("outer"); inner=lane_value("inner")
        outer_live=outer["protection"] is not None
        inner_live=inner["protection"] is not None
        bias=outer["direction"]; momentum="UNKNOWN"
        phase="UNRESOLVED"; why="NO_ACCREDITED_EXTERNAL_DIRECTION"
        evidence=None
        conflict=outer_live and inner_live and bias!=inner["direction"]
        if outer_live:
            grant=grants["outer"]; root=grant["references"]["h4_leg"]
            nested=next((n for key,n in reversed(legs.items()) if key!=root and
                         n["at"]>grant["at"] and ancestry(key,root,live=False)),None)
            if nested and not ancestry(nested["id"],root): nested=None
            cap=outer["target"]["price"]; close=candle["payload"]["close"]
            reentered=close<=cap if grant["payload"]["direction"]=="UP" else close>=cap
            contrary_warning=any(e["kind"]=="H4_AUTHORITY" and e["lane"]=="inner" and
                                 e["payload"]["validity"]=="INVALIDATED" and
                                 e["payload"]["direction"]==grant["payload"]["direction"] for e in consequences)
            if reentered or contrary_warning: expansion_ended.add(grant["id"])
            if nested and nested["payload"]["side"]!=grant["payload"]["direction"]:
                phase="RETRACEMENT"; why="CONFIRMED_NESTED_OPPOSITE_MOVEMENT"
                momentum=directional[nested["payload"]["side"]]; evidence=nested
            elif conflict:
                phase="CONFLICT"; why="ACCREDITED_INTERNAL_DIRECTION_OPPOSES_EXTERNAL"
                evidence=lanes["inner"]; momentum=inner["direction"]
            elif nested:
                phase="ALIGNED_INTERNAL"; why="CONFIRMED_NESTED_ALIGNED_MOVEMENT"
                momentum=directional[nested["payload"]["side"]]; evidence=nested
            elif ancestry(root) and grant["id"] not in expansion_ended:
                phase="EXPANSION"; why="EXTERNAL_BOS_WITH_ACTIVE_PROTECTION"
                momentum=bias; evidence=lookup[grant["references"]["h4_structural_cause"]]
            else:
                phase="PROTECTED_UNRESOLVED"
                why=("AUTHORITY_INTACT_EXPANSION_ENDED" if ancestry(root)
                     else "AUTHORITY_INTACT_GEOMETRY_NOT_CURRENT")
                evidence=grant
        elif outer["status"] in {"INVALIDATED","SUSPENDED"}:
            phase="TRANSITION" if outer["status"]=="INVALIDATED" else "UNRESOLVED"
            why="PROTECTION_INVALIDATED_NOT_REVERSAL" if phase=="TRANSITION" else "AUTHORITY_SUSPENDED"
            evidence=lanes["outer"]
        elif latest_ref and ancestry(latest_ref) and geometrical_break is None and not inner_live:
            ref=legs[latest_ref]; bounds=ref["payload"]
            if bounds["lower"]<=candle["payload"]["close"]<=bounds["upper"]:
                phase="NEUTRAL"; why="INSIDE_CONFIRMED_BRACKET_NO_ACCREDITED_DIRECTION"
                momentum="NEUTRAL"; evidence=ref
        if not outer_live and inner_live:
            momentum=inner["direction"]
            evidence=lanes["inner"]
            if outer["status"]=="UNKNOWN": phase="INTERNAL_ONLY";why="INTERNAL_DIRECTION_NOT_EXTERNAL_AUTHORITY"
        state=dict(classification=phase,reason=why,outer=outer,inner=inner,bias=bias,
                   momentum=momentum,conflict=conflict,entry_authorized=False)
        if last and state==last["payload"] and not consequences: continue
        refs=dict(h4_state_candle=candle["id"],h4_state_outer=outer["authority"],
                  h4_state_inner=inner["authority"],h4_state_motion=evidence["id"] if evidence else None,
                  h4_state_previous=last["id"] if last else None)
        # Also link the event(s) that ended old context if no new impulse replaced it.
        for i,e in enumerate(consequences):
            refs[f"h4_state_cause.{i}"]=e["id"]
        eid=candle["id"]+":reading"
        last=dict(id=eid,kind="H4_READING",lane="data",at=cut,available_at=cut,origin=candle["origin"],
                  price=candle["price"],object_id=eid,references=refs,payload=state)
        history.append(last)
    return history
