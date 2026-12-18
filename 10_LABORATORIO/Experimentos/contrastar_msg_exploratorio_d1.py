"""SLA-10/11 shadow comparison: reuse MSG V2, HSI-02 and the exploratory D1 transfer."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict, deque
from contextlib import closing
from datetime import date, datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

from auditar_linaje_sla_d1 import METHODS
from contrastar_fractales_sin_corredor_hsi import END, O, SPLIT, T, digest, encode, extract, freeze, lane, records
from evidencia_cruce_hsi import CONTINUOUS, REOPEN, STEP, UNRESOLVED, classify
from grafo_estructural_msg import MODE, as_of, journal, persist, validate
from proyectar_msg_v2 import LIFECYCLE, project, structural_states
from revision_ciega_hsi04 import CUE, DAILY, FAMILIES, REGIME, private_root

ABSTAIN="INDETERMINADO"
DIRECTION={"BULLISH","BEARISH"}
OHLC=(O,T,"open","high","low","close")


def load(path):
    return json.loads(path.read_bytes())


def geom(origin, side, price):
    return origin,side,Decimal(str(price))


def active(state, lane):
    return state and state["payload"]["validity"]=="ACTIVE" and state["payload"]["scope"]==(
        "EXTERNAL_CANDIDATE" if lane=="outer" else "INTERNAL_CANDIDATE")


def accreditation(state, direction, lane):
    return bool(active(state,lane) and
                state["payload"]["point"]["side"]=={"BULLISH":"DOWN","BEARISH":"UP"}.get(direction))


def decision(states, context, cut, continuous):
    out={}
    for lane in ("outer","inner"):
        direction=states[lane][cut]
        item=context.get(lane)
        valid=item["payload"]["validity"] if item else "UNAVAILABLE"
        credited=(continuous and accreditation(item,direction,lane))
        out[lane]={"claimed":direction,"eligible":direction if credited else ABSTAIN,
                   "validity":valid,
                   "protection":geom(item["origin"],item["payload"]["point"]["side"],item["price"]) if credited else None}
    return out


def read_transfer(root, known_rows, cuts):
    # Read the review transfer and its identity only; never enumerate a private key directory.
    review=load(root/"HSI04_DICTAMEN_EXPLORATORIO.json")
    manifest=load(root.parent/"MANIFIESTO_REVISION.json")
    if review["independent_attestation"] is not False or review["manifest_sha256"]!=digest(root.parent/"MANIFIESTO_REVISION.json"):
        raise ValueError("Expected the known, nonattested exploratory review")
    if list(map(int,manifest["daily_ids"]))!=cuts or set(review["daily"])!={str(x) for x in cuts}:
        raise ValueError("Exploratory daily population differs")
    if len(manifest["case_ids"])!=FAMILIES["cases"] or set(review["cases"])!=set(manifest["case_ids"]):
        raise ValueError("Exploratory case population differs")
    zipmanifest=load(root/"MANIFIESTO_SHA256.json")["sha256"]
    if zipmanifest["INDICE_REVISION.json"]!=digest(root/"INDICE_REVISION.json"):
        raise ValueError("Review index differs from package")
    index=load(root/"INDICE_REVISION.json")["cases"]
    if set(index)!=set(review["cases"]):
        raise ValueError("Unexpected case index")
    cases={}
    for key,meta in sorted(index.items()):
        filename=meta["case_file"]
        if not re.fullmatch(r"CASOS/[a-f0-9]{14}\.json",filename) or filename!=f"CASOS/{key}.json":
            raise ValueError("Invalid blind transfer path")
        path=root/filename
        if zipmanifest[filename]!=digest(path):
            raise ValueError("Case bytes differ from package manifest")
        c=load(path)
        cut=c["cut_broker_epoch"]
        bars=c["ohlc"]
        level=c["level_under_review"]
        if (c["case_id"]!=key or c["frame"]!="D1" or cut not in cuts or cut!=meta["cut_broker_epoch"]
                or len(bars)<2 or bars[-1][T]!=cut
                or [x[T] for x in bars]!=sorted({x[T] for x in bars})
                or any(not x[O]<x[T]<=cut or x[T] not in known_rows
                       or any(x[k]!=known_rows[x[T]][k] for k in OHLC) for x in bars)
                or (level is not None and not level["origin"]<level["known_at"]<=bars[-1][O])):
            raise ValueError("Exploratory case not a causal prefix of the sealed D1 series")
        observed=manifest["case_ids"][key]
        if observed!=("LEVEL" if level else "REGIME"):
            raise ValueError("Case family differs from manifest")
        if review["cases"][key]["label"] not in (CUE if level else REGIME):
            raise ValueError("Invalid exploratory case category")
        cases[key]=c
    if any(x["bias"] not in DAILY for x in review["daily"].values()):
        raise ValueError("Unexpected exploratory bias")
    return cases,review


def case_observation(case, candle_label, before, now, events_at_cut, known):
    level=case["level_under_review"]
    if not level:
        if before["outer"]["eligible"]!=now["outer"]["eligible"] or now["outer"]["eligible"]==ABSTAIN or now["inner"]["eligible"]==ABSTAIN:
            return ABSTAIN,"NO_CONTINUOUS_DUAL_AUTHORITY","REGIME"
        phase="CONTINUACION" if now["outer"]["eligible"]==now["inner"]["eligible"] else "RETROCESO"
        return phase,"STRUCTURAL_PROXY_NOT_CONFIRMATION","REGIME"
    bars=case["ohlc"]
    raw=classify(bars[-2],bars[-1],{"id":"review","side":level["side"],"origin":level["origin"],
                                   "known":level["known_at"],"level":level["price"]},
                 candle_label,STEP["D1"])
    geometry=raw["classification"]
    if geometry in {"WICK_CROSS","TOUCH"}:
        return "RETEST_SIN_RUPTURA","CANDLE_CONTACT_ONLY",geometry
    if geometry!="CLOSE_CROSS":
        return ABSTAIN,raw["reason"],geometry
    query=geom(level["origin"],level["side"],level["price"])
    found=set(); structures=0; matched=0
    for e in events_at_cut:
        if e["kind"] not in {"BOS","CHOCH"}:
            continue
        structures+=1
        target=known.get(e["references"]["target"])
        if not target or target["available_at"]>bars[-1][O]:
            raise ValueError("Structural break target was not available at opening")
        if geom(target["origin"],target["payload"]["side"],target["price"])!=query:
            continue
        matched+=1
        scope=e["payload"]["scope"]
        outer_before=before["outer"]["protection"]
        outer_now=now["outer"]["protection"]
        inner_before=before["inner"]["protection"]
        if e["lane"]=="outer" and scope=="EXTERNAL_CANDIDATE" and outer_before and (
            (e["kind"]=="CHOCH" and outer_before==query) or
            (e["kind"]=="BOS" and before["outer"]["eligible"]==now["outer"]["eligible"] and outer_now)):
            found.add("RUPTURA_EXTERNA")
        if (e["lane"]=="inner" and scope=="INTERNAL_CANDIDATE" and inner_before and
            outer_before and outer_before==outer_now and
            (e["kind"]=="BOS" or inner_before==query)):
            found.add("AVISO_INTERNO")
    if len(found)==1:
        return found.pop(),"MATCHED_CAUSAL_SCOPE",geometry
    reason=("CONFLICTING_SCOPE" if found else "TARGET_MATCH_BUT_NO_ACTIVE_SCOPE" if matched else
            "STRUCTURE_EVENT_DIFFERENT_TARGET" if structures else "NO_STRUCTURAL_EVENT_AT_CLOSE")
    return ABSTAIN,reason,geometry


def table(counts):
    return [{"key":list(k) if isinstance(k,tuple) else k,"count":v} for k,v in sorted(counts.items())]


def evaluate(read_events, rows, states, labels, frames, cases, cuts):
    """Compute interpretations without consulting the exploratory judgments."""
    state={}; known={}; now={}; reports={}; protected={}; counters=defaultdict(Counter)
    opening={"outer":{"eligible":ABSTAIN,"protection":None},"inner":{"eligible":ABSTAIN,"protection":None}}
    ix=0
    grouped=defaultdict(list)
    for key,c in cases.items():
        grouped[c["cut_broker_epoch"]].append((key,c))
    for b in rows:
        cut=b[T]
        before=opening
        events=[]
        while ix<len(read_events) and read_events[ix]["at"]<=cut:
            e=read_events[ix]
            if e["at"]!=cut or e["available_at"]>cut or e["id"] in known:
                raise ValueError("Event outside applicable close")
            events.append(e);known[e["id"]]=e
            if (cut in cuts and e["kind"]=="BOS" and e["lane"]=="inner" and
                e["payload"]["scope"]=="INTERNAL_CANDIDATE"):
                parent=known[e["references"]["parent"]]
                expected=known[parent["references"]["protection"]]["object_id"]
                current_outer=state.get("outer")
                validity=(current_outer["payload"]["validity"] if current_outer else "UNAVAILABLE")
                relationship=("SAME_PIVOT" if current_outer and current_outer["object_id"]==expected
                              else "DIFFERENT_OR_UNAVAILABLE_PIVOT")
                counters["inner_bos_candidate_parent_validity"][(validity,relationship)]+=1
            if e["kind"] in LIFECYCLE:
                state[e["lane"]]=e
            ix+=1
        now=decision(states,state,cut,labels[cut]==CONTINUOUS)
        if cut in cuts:
            protected[cut]=now
            for side,state_at_cut in now.items():
                counters[f"{side}_claimed"][state_at_cut["claimed"]]+=1
                counters[f"{side}_eligible"][state_at_cut["eligible"]]+=1
                counters[f"{side}_protection_validity"][state_at_cut["validity"]]+=1
                if state_at_cut["eligible"]==ABSTAIN:
                    reason=("NON_CONTINUOUS" if labels[cut]!=CONTINUOUS else
                            "NON_DIRECTIONAL" if state_at_cut["claimed"] not in DIRECTION else
                            "NO_ACTIVE_MATCHING_PROTECTION")
                    counters[f"{side}_abstention"][reason]+=1
            dash=frames[cut]["dashboard"]
            counters["msg_market_phase"][dash["Fase de mercado"]]+=1
            for key,case in grouped[cut]:
                reports[key]=case_observation(case,labels[cut],before,now,events,known)
        opening=now
    if ix!=len(read_events) or len(protected)!=len(cuts) or len(reports)!=len(cases):
        raise ValueError("Partial causal projection")
    return protected,reports,counters


def summarized(predictions,cases,review):
    comparison=defaultdict(Counter)
    for key,(label,reason,geometry) in predictions.items():
        family="level" if cases[key]["level_under_review"] else "regime"
        exploratory=review["cases"][key]["label"]
        comparison[f"{family}_exploratory_concordance"][(label,exploratory)]+=1
        comparison[f"{family}_decision_reason"][reason]+=1
        comparison[f"{family}_geometry"][geometry]+=1
    return {k:table(v) for k,v in comparison.items()}


def origin_after_pause(last_pause_open,target,bar):
    """Conservative filter in shadow only; does not confer scope or prove continuity."""
    return last_pause_open is not None and last_pause_open<=target["origin"]<=target["known"]<=bar[O]


def resumption_proof(last_pause_open,event,bar,bars):
    """Require a fully observed post-reopen path on the safe side and a new supporting pivot."""
    if not origin_after_pause(last_pause_open,event["target"],bar):
        return "TARGET_NOT_NEW_AFTER_PAUSE"
    end=bar[T]
    if (not bars or bars[0][O]!=last_pause_open or bars[-1][T]!=end
            or any(b[T]-b[O]!=STEP["D1"] for b in bars)
            or any(a[T]!=b[O] for a,b in zip(bars,bars[1:]))):
        return "PATH_NOT_CONTIGUOUS_AFTER_PAUSE"
    level=Decimal(str(event["protection"]["level"]))
    side=event["protection"]["side"]
    field="high" if side=="UP" else "low"
    breached=any((Decimal(str(b[field]))>level if side=="UP" else Decimal(str(b[field]))<level)
                 for b in bars)
    if breached:
        return "PROTECTION_BREACHED_ON_OBSERVED_PATH"
    if not any(q["side"]==side and event["target"]["origin"]<q["origin"]<q["known"]<=bar[O]
               for q in event["impulse"]["post_obstacle_confirmed_pivots"]):
        return "NO_FRESH_CONFIRMED_SUPPORT"
    return "OBSERVED_PATH_AND_NEW_SUPPORT"


def proof_gate(rows, reasons=None):
    openings=[b[O] for b in rows]
    def gate(reopen,event,bar):
        bars=rows[bisect_left(openings,reopen):bisect_left(openings,bar[O])+1] if reopen is not None else []
        result=resumption_proof(reopen,event,bar,bars)
        if reasons is not None and SPLIT<=bar[T]<END:
            reasons[result]+=1
        return result=="OBSERVED_PATH_AND_NEW_SUPPORT"
    return gate


def audit_protection_transitions(history,rows,labels):
    """Check invalidations against the *preceding* authority, not the re-labelled close."""
    by_cut={b[T]:i for i,b in enumerate(rows)}
    state={}
    evidence={}
    counts=Counter()
    for e in history:
        evidence[e["id"]]=e
        if e["kind"] not in LIFECYCLE:
            continue
        side=e["lane"]
        prev=state.get(side)
        state[side]=e
        if e["kind"]!="INVALIDATED" or not SPLIT<=e["at"]<END:
            continue
        if not prev or prev["object_id"]!=e["object_id"]:
            counts[(side,"MISSING_MATCHING_PRIOR","UNCONFIRMED")]+=1
            continue
        i=by_cut[e["at"]]
        p=prev["payload"]["point"]
        cause=evidence.get(e["references"].get("evidence"))
        fact=classify(rows[i-1],rows[i],p,labels[e["at"]],STEP["D1"])
        trace=bool(cause and cause["kind"]=="CHOCH" and cause["lane"]==side
                   and cause["at"]==e["at"] and evidence[cause["references"]["target"]]["object_id"]==p["id"])
        counts[(side,prev["payload"]["validity"],fact["classification"] if trace else "BROKEN_CAUSAL_TRACE")]+=1
    return table(counts)


def suspended_observations(history,rows,labels):
    """Observe the previously assigned level even if the graph did not emit a CHoCH."""
    counts=Counter()
    groups=defaultdict(list)
    for e in history:
        if e["lane"]=="outer" and e["kind"] in LIFECYCLE:
            groups[e["at"]].append(e)
    state=None
    for i,b in enumerate(rows):
        cut=b[T]
        events=groups[cut]
        if i and SPLIT<=cut<END and state:
            p=state["payload"]["point"]
            if (state["payload"]["validity"]=="SUSPENDED" or
                    any(e["kind"]=="SUSPENDED" and e["object_id"]==state["object_id"] for e in events)):
                fact=classify(rows[i-1],b,p,labels[cut],STEP["D1"])
                invalidated=any(e["kind"]=="INVALIDATED" and e["object_id"]==p["id"] for e in events)
                counts[(labels[cut],fact["classification"],"INVALIDATED" if invalidated else "NOT_INVALIDATED")]+=1
        if events:
            state=events[-1]
    return table(counts)


def calendar_boundary(previous,bar,label,intraday):
    """Observed broker-axis slots only. closed_by may equal the next open over a gap."""
    openings,intraday_cuts=intraday
    a=bisect_left(openings,previous[O]+STEP["D1"])
    b=bisect_left(openings,bar[O])
    # The first quote bar must already be closed at the D1 decision.
    if not a or b==len(openings) or intraday_cuts[b]>bar[T]:
        return {"label":label,"evidence":"EDGE_NOT_YET_OBSERVED"}
    left,right=openings[a-1]+STEP["M15"],openings[b]
    weekly=(label==REOPEN and left==previous[O]+STEP["D1"] and right==bar[O]
            and right-left==2*STEP["D1"] and a==b)
    return {"label":label,"evidence":"WEEKLY_SLOT_PATTERN" if weekly else "OTHER_SLOT_PATTERN",
            "last_nominal_m15_end":left,"first_m15_open":right,
            "m15_slots_without_opens":(right-left)//STEP["M15"],"m15_bars_inside_daily_gap":b-a}


def read_calendar_frames(cx):
    series={}
    for frame in ("D1","H4","H1","M15"):
        values=[json.loads(x) for x, in cx.execute(
            "SELECT data FROM nodes WHERE method='C2' AND frame=? AND kind='CANDLE' AND t<? ORDER BY t",(frame,END))]
        series[frame]=([b[O] for b in values],[b[T] for b in values])
        if any(v!=sorted(set(v)) for v in series[frame]) or any(a>=b or b>=END for a,b in zip(*series[frame])):
            raise ValueError("Unexpected sealed frame calendar sequence")
    return series


def cross_frame_boundary(previous,bar,series):
    check={}
    for frame,(opens,closed) in series.items():
        a=bisect_left(opens,previous[O]+STEP["D1"])
        b=bisect_left(opens,bar[O])
        if not a or b==len(opens) or closed[b]>bar[T]:
            check[frame]={"evidence":"EDGE_NOT_YET_OBSERVED"}
            continue
        left=opens[a-1]+STEP[frame]
        right=opens[b]
        check[frame]={"last_nominal_end":left,"first_open":right,
                      "nominal_gap_seconds":right-left,"internal_opens":b-a}
    return check


def clock_hypotheses_2025(edges):
    """Arithmetic compatibility with dated public notices; no timestamp conversion is adopted."""
    def expected_offset(t,start,end):
        d=datetime.fromtimestamp(t,timezone.utc).date()
        return 3 if start<=d<end else 2
    us=(date(2025,3,9),date(2025,11,2))
    europe=(date(2025,3,30),date(2025,10,26))
    weekly=[(b["last_nominal_m15_end"],b["first_m15_open"]) for b in edges if b["evidence"]=="WEEKLY_SLOT_PATTERN"]
    comparison={}
    for name,period in (("PUBLIC_US_SWITCH",us),("EUROPE_SWITCH_HYPOTHESIS",europe)):
        tally=Counter((end-start)//3600+expected_offset(start,*period)-expected_offset(end,*period)
                      for start,end in weekly)
        comparison[name]={"incompatible_edges_against_us_notices":sum(expected_offset(t,*period)!=expected_offset(t,*us)
                                                                      for pair in weekly for t in pair),
                          "conditional_elapsed_hours":table(tally)}
    return comparison


def calendar_gate(intraday,counts=None):
    def gate(lane,prior,previous,bar,label):
        if lane!="outer" or label!=REOPEN:
            return False
        point=prior["point"]
        fact=calendar_boundary(previous,bar,label,intraday)
        sign=1 if point["side"]=="UP" else -1
        level=Decimal(str(point["level"]))
        edge=bar["high"] if sign==1 else bar["low"]
        safe=all(sign*(Decimal(str(v))-level)<=0 for v in (previous["close"],bar["open"],edge))
        keep=(point["known"]<=bar[O] and fact["evidence"]=="WEEKLY_SLOT_PATTERN" and safe)
        if counts is not None and SPLIT<=bar[T]<END:
            counts["PRESERVED_ASSUMING_WEEKLY_SCHEDULE" if keep else "NOT_PRESERVED"]+=1
        return keep
    return gate


def calendar_state_trace(history,cuts,labels):
    """Private receipt of both lane states immediately before and after each boundary."""
    def summarize(state):
        return {lane:{"level_id":e["object_id"],"validity":e["payload"]["validity"],
                      "effective_at":e["at"],"transition":e["kind"]}
                for lane,e in sorted(state.items())}
    state={}
    i=0
    result=[]
    for cut in cuts:
        while i<len(history) and history[i]["at"]<cut:
            e=history[i]
            if e["kind"] in LIFECYCLE:
                state[e["lane"]]=e
            i+=1
        if labels[cut]==CONTINUOUS:
            continue
        before=summarize(state)
        while i<len(history) and history[i]["at"]==cut:
            e=history[i]
            if e["kind"] in LIFECYCLE:
                state[e["lane"]]=e
            i+=1
        result.append({"daily_cut":cut,"before":before,"after":summarize(state)})
    return result


OPPOSED={"UP":"DOWN","DOWN":"UP","BULLISH":"BEARISH","BEARISH":"BULLISH"}


def outer_geometry_audit(rows,method,scale):
    """Observe both lower/lower and higher/higher geometry, independent of the armed lane."""
    pivots,segments,labels=extract(rows,method,False,scale)
    states=lane(rows,pivots,segments,labels)
    recent={side:deque(maxlen=2) for side in ("UP","DOWN")}
    counts=Counter()
    cursor=0
    for i,b in enumerate(rows):
        if labels[b[T]]==UNRESOLVED:
            for values in recent.values():
                values.clear()
        while cursor<len(pivots) and pivots[cursor]["known"]<=b[O]:
            p=pivots[cursor]; cursor+=1
            if segments[p["origin"]]==segments[b[O]]:
                recent[p["side"]].append(p)
        if not i or not SPLIT<=b[T]<END or min(map(len,recent.values()))<2:
            continue
        lo,hi=recent["DOWN"],recent["UP"]
        lower=lo[0]["level"]>lo[1]["level"] and hi[0]["level"]>hi[1]["level"]
        higher=lo[0]["level"]<lo[1]["level"] and hi[0]["level"]<hi[1]["level"]
        if lower or higher:
            side="DOWN" if lower else "UP"
            evidence=classify(rows[i-1],b,recent[side][-1],labels[b[T]],STEP["D1"])
            mark=states[i]["mark"]
            counts[(side,evidence["classification"],states[i-1]["bias"],
                    bool(mark and mark["kind"]=="BOS" and mark["target"]["side"]==side))]+=1
    return table(counts)


def reciprocal_rows(rows):
    """Positive-price inversion reverses both slope and high/low, preserving log displacement."""
    fields=(("open","open"),("close","close"),("high","low"),("low","high"))
    return [{**b,**{x:1/b[y] for x,y in fields}} for b in rows]


def mirrored_authority(rows,snaps,method,scale,cuts,history,alternative,intraday):
    mirrored=reciprocal_rows(rows)
    states,labels=structural_states(rows,method,scale)
    inv_states,_=structural_states(mirrored,method,scale)
    def normalized(items,inverse):
        key=lambda side: OPPOSED[side] if inverse else side
        registry={e["id"]:e for e in items}
        def side(e):
            if e["kind"] in LIFECYCLE:
                return key(e["payload"]["point"]["side"])
            target=registry[e["references"]["target"]]
            return key(target["payload"]["side"])
        return {(e["at"],e["lane"],e["kind"],e["origin"],side(e),
                 e["payload"].get("scope"),e["payload"].get("validity"))
                for e in items if e["kind"] in LIFECYCLE|{"BOS","CHOCH"} and SPLIT<=e["at"]<END}
    out={}
    for name,old,gate in (("conservative",history,None),("calendar_shadow",alternative,calendar_gate(intraday))):
        inv=journal(mirrored,snaps,method,scale,preserve_on_pause=gate)
        oldset,newset=normalized(old,False),normalized(inv,True)
        out[name]={"events":len(oldset),"mirrored_events":len(newset),
                   "unpaired_original":len(oldset-newset),"unpaired_mirror":len(newset-oldset)}
    out["raw_direction_disagreements"]={lane:sum(states[lane][k]!=OPPOSED.get(inv_states[lane][k],inv_states[lane][k])
                                                for k in cuts) for lane in ("outer","inner")}
    return out


def preserved_geometry(history,cuts):
    """Independent remeasurement of a preserved boundary from the linked OHLC and pivot."""
    cuts=set(cuts)
    registry={e["id"]:e for e in history}
    tally=Counter()
    for e in history:
        if e["kind"]!="CALENDAR_EVIDENCE" or e["at"] not in cuts or e["payload"]["decision"]!="PRESERVED_EXPERIMENTALLY":
            continue
        refs=e["references"]
        point=registry[refs["level"]]
        previous=registry[refs["prior_calendar_candle"]]["payload"]
        bar=registry[refs["close"]]["payload"]
        sign=1 if point["payload"]["side"]=="UP" else -1
        level=Decimal(str(point["price"]))
        extreme=bar["high"] if sign==1 else bar["low"]
        pressure=max(sign*(Decimal(str(v))-level) for v in (previous["close"],bar["open"],extreme))
        tally["OBSERVED_BREACH" if pressure>0 else "EXACT_TOUCH" if pressure==0 else "WITHIN_LEVEL"]+=1
    return table(tally)


def matched_controls(cards):
    """Same elapsed opening pattern as the five cases, synthetic prices, judgments withheld."""
    out=[]
    for i,card in enumerate(cards):
        if len(card["ohlc"])<2:
            raise ValueError("Chronology too short for a matched negative control")
        earlier,reopen=card["ohlc"][:2]
        for side,sign in (("UP",1),("DOWN",-1)):
            level=100.0
            def synth(b,o,c,extra=0):
                p=level+sign*o; q=level+sign*c; far=level+sign*extra
                high=max(p,q,far); low=min(p,q,far)
                return {O:b[O],T:b[T],"open":p,"high":high,"low":low,"close":q}
            # Vary the obstacle: opening beyond, wick only, or prior close already beyond.
            edge=((1,-1,2) if i%3==0 else (-1,-1,2) if i%3==1 else (-1,-1,0))
            prior=synth(earlier,-1,1 if i%3==2 else -1)
            bar=synth(reopen,*edge)
            ident=sha256((card["review_id"]+side+"control").encode()).hexdigest()[:16]
            out.append({"review_id":ident,"cut":bar[T],"source":"SYNTHETIC",
                        "reference_level":{"origin":prior[O]-2*STEP["D1"],"known":prior[O]-STEP["D1"],
                                           "price":level,"side":side},
                        "ohlc":[prior,bar]})
    return out


def calendar_candidates(history,alternative,rows,cuts,blind):
    """Trace each nominated internal break to the actual prior external authorization."""
    cuts=set(cuts)
    base_registry={e["id"]:e for e in history}
    positions={b[T]:i for i,b in enumerate(rows)}
    def lifecycle_latest(items,cut,lane):
        return next((e for e in reversed(items) if e["at"]<=cut and e["lane"]==lane and e["kind"] in LIFECYCLE),None)
    result=[]
    for e in history:
        cut=e["at"]
        if (cut not in cuts or e["lane"]!="inner" or e["kind"]!="BOS"
                or e["payload"]["scope"]!="INTERNAL_CANDIDATE" or not e["references"].get("parent")):
            continue
        parent=base_registry[e["references"]["parent"]]
        point=base_registry[parent["references"]["protection"]]
        current=lifecycle_latest(history,cut,"outer")
        if not current or current["payload"]["validity"]!="SUSPENDED" or current["object_id"]!=point["object_id"]:
            continue
        alt=lifecycle_latest(alternative,cut,"outer")
        inner=lifecycle_latest(alternative,cut,"inner")
        if not alt or inner is None:
            raise ValueError("Candidate lacks shadow lifecycle evidence")
        begin=current["payload"]["suspended_at"]
        i=positions[cut]
        ref=sha256((str(cut)+e["id"]).encode()).hexdigest()[:16]
        result.append({"review_id":ref,"cut":cut,"event_id":e["id"],"parent_pivot":point["object_id"],
                       "suspended_at":begin,"base_parent":current["payload"]["validity"],
                       "shadow_parent":alt["payload"]["validity"],
                       "shadow_same_parent":alt["object_id"]==point["object_id"],
                       "shadow_child":inner["payload"]["validity"]})
        if blind is not None:
            first=positions[begin]
            blind.append({"review_id":ref,"cut":cut,
                          "reference_level":{"origin":point["origin"],"known":point["at"],"price":point["price"],
                                             "side":point["payload"]["side"]},
                          "ohlc":[{k:b[k] for k in OHLC} for b in rows[max(0,first-1):i+1]]})
    return result


def structural_episode_trace(events,cuts,eligible,views):
    """Observe the latest effective grant, not merely its most recent state transition."""
    grants,seen,current,trace={},{},{},{}
    ix=0
    for cut in cuts:
        while ix<len(events) and events[ix]["at"]<=cut:
            e=events[ix]; ix+=1; seen[e["id"]]=e
            if e["kind"]=="ACQUIRED":
                grants[e["lane"],e["object_id"]]=e
            if e["kind"] in LIFECYCLE:
                current[e["lane"]]=e
        if eligible[cut]["outer"]["protection"] is None:
            continue
        pg=current["outer"]
        grant=grants[pg["lane"],pg["object_id"]]
        bos=seen[grant["references"]["evidence"]]
        mov=seen[bos["references"]["movement"]]
        level=seen[bos["references"]["protection"]]
        target=seen[bos["references"]["target"]]
        if (bos["kind"]!="BOS" or bos["payload"]["scope"]!="EXTERNAL_CANDIDATE" or
                not max(level["at"],target["at"])<=bos["at"]==grant["at"]<=cut or
                level["object_id"]!=pg["object_id"]):
            raise ValueError("External protection lacks a causal qualifying grant")
        fields=("origin","at","price","object_id")
        def point(e):
            return {**{k:e[k] for k in fields},"side":e["payload"]["side"]}
        level_side=point(level)
        inner=eligible[cut]["inner"]["protection"]
        ph=views[cut]["dashboard"]
        trace[cut]={"grant_id":grant["id"],"bos_id":bos["id"],"movement_id":mov["id"],
                    "grant_at":grant["at"],"protection":level_side,"broken_target":point(target),
                    "qualification":bos["payload"]["reason"],"movement":mov["payload"],
                    "external_bias":eligible[cut]["outer"]["eligible"],
                    "structural_phase":ph["Fase de mercado"],"internal_momentum":ph["Momento interno (estructura)"],
                    "inner_credited":None if inner is None else {"origin":inner[0],"side":inner[1],"price":str(inner[2])}}
    return trace


def compare_structural_episodes(traces,cuts):
    """Group repeated disagreements by exact pivot pair and contiguous effective grant."""
    tally=defaultdict(Counter)
    details=[]; episodes=[]; spans=Counter(); prev_position=-2
    order=tuple(METHODS)
    for position,cut in enumerate(cuts):
        a,b=(traces[m].get(cut) for m in order)
        if a is None or b is None:
            continue
        def key(p):
            return geom(p["origin"],p["side"],p["price"])
        pair=tuple(key(x["protection"]) for x in (a,b))
        if pair[0]==pair[1]:
            continue
        g=(a["grant_id"],b["grant_id"])
        if not episodes or episodes[-1]["grants"]!=list(g) or position!=prev_position+1:
            episodes.append({"grants":list(g),"first_cut":cut,"last_cut":cut,"closes":0})
        episodes[-1]["last_cut"]=cut
        episodes[-1]["closes"]+=1
        spans[pair]+=1
        prev_position=position
        names=tuple(x["external_bias"] for x in (a,b))
        tally["direction_pair"][names]+=1
        tally["same_broken_target"][str(key(a["broken_target"])==key(b["broken_target"]))]+=1
        for method,other_method,focus,other in zip(order,reversed(order),(a,b),(b,a)):
            # Price containment alone cannot certify internal authority.
            lo,hi=sorted(Decimal(str(focus[k]["price"])) for k in ("protection","broken_target"))
            px=Decimal(str(other["protection"]["price"]))
            inside=lo<px<hi
            other_seen_as_inner=bool(focus["inner_credited"] and key(focus["inner_credited"])==key(other["protection"]))
            tally["other_inside_grant_price_span"][(method,str(inside))]+=1
            tally["price_containment_by_bias"][(method,"SAME" if names[0]==names[1] else "OPPOSITE",str(inside))]+=1
            tally["other_matches_credited_inner"][(method,str(other_seen_as_inner))]+=1
            tally["bos_qualification"][(method,focus["qualification"])]+=1
        details.append({"cut":cut,**dict(zip(order,(a,b)))})
    return {"closes":len(details),"unique_pivot_pairs":len(spans),"contiguous_grant_episodes":len(episodes),
            "unique_grant_pairs":len({tuple(e["grants"]) for e in episodes}),
            "pivot_pair_closes":sorted(spans.values()),
            "counts":{k:table(v) for k,v in tally.items()},"private_cuts":details,"private_episodes":episodes}


def causal_hierarchy_contrast(compared,journals,fixed_stream,rows):
    """Separate an actual same-break scope conflict from price containment alone."""
    by_cut={b[T]:i for i,b in enumerate(rows)}
    registry={m:{e["id"]:e for e in h} for m,h in journals.items()}
    pairs=defaultdict(list)
    for item in compared["private_cuts"]:
        pairs[item["fixed"]["grant_id"],item["displacement"]["grant_id"]].append(item)
    def key(p):
        return geom(p["origin"],p.get("side",(p.get("payload") or {}).get("side")),
                    p.get("price",p.get("level")))
    fixed=registry["fixed"]
    audit=[]
    for cohort in pairs.values():
        a,b=cohort[0]["fixed"],cohort[0]["displacement"]
        cut=b["grant_at"]
        i=by_cut[cut]
        bar=rows[i]; start=bar[O]
        before=fixed_stream[i-1]
        parent=next((e for e in reversed(journals["fixed"]) if e["lane"]=="outer"
                     and e["at"]<=start and e["kind"] in LIFECYCLE),None)
        at_close=next((e for e in reversed(journals["fixed"]) if e["lane"]=="outer"
                       and e["at"]<=cut and e["kind"] in LIFECYCLE),None)
        parent_matches=bool(parent and parent["payload"]["validity"]=="ACTIVE" and
                            parent["object_id"]==a["protection"]["object_id"])
        parent_intact=bool(parent_matches and at_close and at_close["payload"]["validity"]=="ACTIVE" and
                           at_close["object_id"]==parent["object_id"])
        available_cap=bool(before["cap"] and before["anchor"] and
                           max(before["cap"]["known"],before["anchor"]["known"])<=start)
        bounds=sorted((Decimal(str(before["cap"]["level"])),Decimal(str(before["anchor"]["level"])))) if available_cap else ()
        values=[Decimal(str(x)) for x in (b["protection"]["price"],b["broken_target"]["price"],bar["close"])]
        contained=[bool(bounds and bounds[0]<v<bounds[1]) for v in values]
        origins_supported=min(b["protection"]["origin"],b["broken_target"]["origin"])>=a["grant_at"]
        matching=0
        for e in journals["fixed"]:
            if e["at"]!=cut or e["kind"]!="ACQUIRED" or e["lane"]!="inner":
                continue
            bos=fixed[e["references"]["evidence"]]
            if bos["kind"]!="BOS" or bos["payload"]["scope"]!="INTERNAL_CANDIDATE":
                continue
            own=fixed[bos["references"]["protection"]]
            broken=fixed[bos["references"]["target"]]
            linked=fixed[bos["references"]["parent"]]
            if (max(own["at"],broken["at"],linked["at"])<=start and
                    key(own)==key(b["protection"]) and key(broken)==key(b["broken_target"]) and
                    fixed[linked["references"]["protection"]]["object_id"]==a["protection"]["object_id"]):
                matching+=1
        complete_path=parent_intact and all(contained) and origins_supported
        if matching>1 or matching and not complete_path:
            raise ValueError("Matched scope conflict lacks intact causal parent")
        category=("SAME_BOS_DIFFERENT_SCOPE" if matching else "CONTAINMENT_ONLY" if complete_path else
                  "PARENT_NOT_AVAILABLE_AT_CHILD_OPEN" if not parent_matches else "PATH_NOT_STRICTLY_NESTED")
        audit.append({"closes":len(cohort),"grant_pair":[a["grant_id"],b["grant_id"]],
                      "tested_at_displacement_grant":cut,"comparison":category,
                      "fixed_parent_active_at_open":parent_matches,"fixed_parent_intact_at_close":parent_intact,
                      "target_protection_and_close_inside":contained,"candidate_origins_after_parent_grant":origins_supported})
    return {"comparisons_by_pair":table(Counter(a["comparison"] for a in audit)),
            "comparisons_by_close":table(Counter({k:sum(a["closes"] for a in audit if a["comparison"]==k)
                                                 for k in {a["comparison"] for a in audit}})),
            "private_pair_evidence":audit}


def recovery_shadow(history,rows,snaps,method,scale,cuts,states,labels,cases,base,base_cases,base_counts,
                    *,proof=False,intraday=None,calendar_graph=None,blind=None,episode_traces=None):
    # No alternative journal is persisted or offered to the regular viewer.
    reasons=Counter()
    def run(sequence, include_reasons=False):
        if intraday is not None:
            end=bisect_left(intraday[1],sequence[-1][T]+1)
            observed=tuple(values[:end] for values in intraday)
            return journal(sequence,snaps,method,scale,
                           preserve_on_pause=calendar_gate(observed,reasons if include_reasons else None),
                           calendar_fact=(lambda a,b,k:calendar_boundary(a,b,k,observed)) if calendar_graph is not None else None)
        return (journal(sequence,snaps,method,scale,resume_evidence=proof_gate(sequence,reasons if include_reasons else None))
                if proof else journal(sequence,snaps,method,scale,resume_gate=origin_after_pause))
    alternative=run(rows,True)
    validate(alternative)
    projections,_=project(alternative,cuts,states,labels)
    views={f["cut"]:f for f in projections}
    shadow,shadow_cases,shadow_counts=evaluate(alternative,rows,states,labels,views,cases,cuts)
    if episode_traces is not None:
        episode_traces[method]={"trace":structural_episode_trace(alternative,cuts,shadow,views),
                                 "journal":alternative,"scale":scale}
    prefix_checks=0
    for i,b in enumerate(rows):
        cut=b[T]
        if cut in views:
            prefix=run(rows[:i+1])
            if prefix!=[e for e in alternative if e["at"]<=cut]:
                raise ValueError("Recovery shadow diverges from causal prefix")
            prefix_checks+=1
    detail={}
    if calendar_graph is not None:
        archive=calendar_graph.with_name(calendar_graph.stem+"-"+method+".sqlite3")
        persist(archive,{k:alternative if k==method else [] for k in METHODS})
        with closing(sqlite3.connect(archive.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
            for cut in cuts:
                if as_of(cx,method,cut)!=[e for e in alternative if e["at"]<=cut]:
                    raise ValueError("Calendar graph did not survive a SQLite restart")
        candidates=calendar_candidates(history,alternative,rows,cuts,blind)
        benchmark=project(history,cuts,states,labels)[0]
        before={v["cut"]:v["dashboard"] for v in benchmark}
        dashboard_changes={name:sum(before[k][name]!=views[k]["dashboard"][name] for k in cuts)
                           for name in before[cuts[0]]}
        spans=Counter(shadow[k]["outer"]["protection"] for k in cuts
                      if base[k]["outer"]["eligible"]!=shadow[k]["outer"]["eligible"]
                      and shadow[k]["outer"]["protection"] is not None)
        detail={"graph_restart_checks":len(cuts),"graph_sha256":digest(archive),
                "geometric_preservation":preserved_geometry(alternative,cuts),
                "newly_credited_outer_pivot_spans":sorted(spans.values()),
                "boundary_graph_nodes":sum(e["kind"]=="CALENDAR_EVIDENCE" and e["at"] in cuts for e in alternative),
                "dashboard_changes":dashboard_changes,
                "state_changes":{lane:table(Counter((base[k][lane]["validity"],shadow[k][lane]["validity"])
                                                   for k in cuts)) for lane in ("outer","inner")},
                "changed_protected_identity":{lane:sum(base[k][lane]["protection"]!=shadow[k][lane]["protection"] for k in cuts)
                                              for lane in ("outer","inner")},
                "eligibility_transitions":{lane:table(Counter((base[k][lane]["eligible"],shadow[k][lane]["eligible"])
                                               for k in cuts)) for lane in ("outer","inner")},
                "invalidation_base":audit_protection_transitions(history,rows,labels),
                "invalidation_shadow":audit_protection_transitions(alternative,rows,labels),
                "five_case_audit":candidates,
                "outer_geometric_opportunities":outer_geometry_audit(rows,method,scale),
                "directional_symmetry":mirrored_authority(rows,snaps,method,scale,cuts,history,alternative,intraday)}
    def resumes(items):
        return sum(e["kind"]=="RESUMED" and SPLIT<=e["at"]<END for e in items)
    def parents(counts):
        return table(counts["inner_bos_candidate_parent_validity"])
    return {"causal_prefix_checks":prefix_checks,**detail,
            **({"proof_reasons":table(reasons),"invalidation_base":audit_protection_transitions(history,rows,labels),
                "invalidation_shadow":audit_protection_transitions(alternative,rows,labels),
                "suspended_observations_base":suspended_observations(history,rows,labels),
                "suspended_observations_shadow":suspended_observations(alternative,rows,labels)} if proof else {}),
            **({"preservation_decisions":table(reasons),
                "boundary_states_base":calendar_state_trace(history,cuts,labels),
                "boundary_states_shadow":calendar_state_trace(alternative,cuts,labels),
                "suspensions_base":sum(e["kind"]=="SUSPENDED" and e["lane"]=="outer" and SPLIT<=e["at"]<END for e in history),
                "suspensions_shadow":sum(e["kind"]=="SUSPENDED" and e["lane"]=="outer" and SPLIT<=e["at"]<END for e in alternative)}
               if intraday is not None else {}),
            "resumed_base":resumes(history),"resumed_shadow":resumes(alternative),
            "changed_eligible_bias_cuts":{lane:sum(base[k][lane]["eligible"]!=shadow[k][lane]["eligible"]
                                                  for k in cuts) for lane in ("outer","inner")},
            "changed_case_observations":sum(shadow_cases[k]!=base_cases[k] for k in base_cases),
            "inner_candidate_parents_base":parents(base_counts),
            "inner_candidate_parents_shadow":parents(shadow_counts)}


def audit(bundle,archive,review_root,msg_replay,output,*,compare_recovery=False,compare_authority_proof=False,compare_calendar=False,calendar_detail=False,audit_episodes=False):
    output=private_root(output)
    if output.is_dir() or output.suffix!=".json":
        raise ValueError("Write only an aggregate JSON output path")
    seal=load(bundle/"recibo.json")
    receipt=load(msg_replay.parent/"MSG_V2_INTEGRIDAD_AGREGADA.json")
    source=bundle/"estructura.sqlite3"
    if (seal["entry_authorized"] is not False or receipt["entry_authorized"] is not False
        or receipt["holdout_opened"] is not False or receipt["schema"]!="MSG_V2"
        or digest(source)!=seal["sqlite_sha256"] or receipt["source_sha256"]!=seal["sqlite_sha256"]
        or digest(msg_replay)!=receipt["replay_sha256"]):
        raise ValueError("Unexpected evidence source or modified projection")
    with closing(sqlite3.connect(source.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        rows,snaps=records(cx,"D1")
        intraday=None
        if compare_calendar:
            series=read_calendar_frames(cx)
            intraday=series["M15"]
    cuts=[b[T] for b in rows if SPLIT<=b[T]<END]
    if len(cuts)!=FAMILIES["daily"] or cuts!=sorted(set(cuts)) or any(b[T]>=END for b in rows):
        raise ValueError("Not development-only D1")
    cases,review=read_transfer(review_root,{b[T]:b for b in rows},cuts)
    replay=load(msg_replay)
    outcomes={}; by_method={}; contrasts={}; proofs={}; calendar={}; boundaries=[]; blind=[]
    if (calendar_detail and not compare_calendar) or (audit_episodes and not calendar_detail):
        raise ValueError("Episode detail needs the isolated calendar comparison and trace")
    episodes={} if audit_episodes else None
    for method in METHODS:
        scale=seal["scales"]["D1"]
        states,labels=structural_states(rows,method,scale)
        with closing(sqlite3.connect(archive.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
            history=as_of(cx,method,cuts[-1])
            validate(history)
            if history!=journal(rows,snaps,method,scale):
                raise ValueError("SQLite journal not reproducible")
            built,_=project(history,cuts,states,labels)
            if built!=replay["frames"][method]:
                raise ValueError("Saved MSG projection diverges")
            views={f["cut"]:f for f in built}
            eligible,pred,counts=evaluate(history,rows,states,labels,views,cases,cuts)
            grouped_cases=defaultdict(dict)
            for k,v in cases.items():
                grouped_cases[v["cut_broker_epoch"]][k]=v
            prefix_count=0
            # Check each observer interpretation against a fresh event journal on the truncated candle prefix.
            for ix,bar in enumerate(rows):
                cut=bar[T]
                if cut not in views:
                    continue
                prefix=rows[:ix+1]
                newh=journal(prefix,snaps,method,scale)
                if newh!=as_of(cx,method,cut):
                    raise ValueError("Unexpected future or archive divergence")
                st,la=structural_states(prefix,method,scale)
                partial,_=project(newh,[cut],st,la)
                ps,pc,_=evaluate(newh,prefix,st,la,{cut:partial[0]},grouped_cases[cut],[cut])
                if (ps[cut]!=eligible[cut] or partial[0]["dashboard"]!=views[cut]["dashboard"]
                    or any(pc[k]!=pred[k] for k in pc)):
                    raise ValueError("Interpretation differs under prefix")
                prefix_count+=1
        if compare_recovery:
            contrasts[method]=recovery_shadow(history,rows,snaps,method,scale,cuts,states,labels,
                                                cases,eligible,pred,counts)
        if compare_authority_proof:
            proofs[method]=recovery_shadow(history,rows,snaps,method,scale,cuts,states,labels,
                                             cases,eligible,pred,counts,proof=True)
        if compare_calendar:
            calendar[method]=recovery_shadow(history,rows,snaps,method,scale,cuts,states,labels,
                                               cases,eligible,pred,counts,intraday=intraday,
                                               calendar_graph=output if calendar_detail else None,blind=blind,episode_traces=episodes)
            if not boundaries:
                boundaries=[{"daily_cut":b[T],**calendar_boundary(rows[i-1],b,labels[b[T]],intraday),
                             **({"frames":cross_frame_boundary(rows[i-1],b,series)} if calendar_detail else {})}
                            for i,b in enumerate(rows) if i and b[T] in views and labels[b[T]]!=CONTINUOUS]
        by_method[method]=eligible
        by_bias=Counter((s["outer"]["eligible"],review["daily"][str(c)]["bias"]) for c,s in eligible.items())
        outcomes[method]={"diagnostics":{k:table(v) for k,v in counts.items()},
                          "daily_exploratory_concordance":table(by_bias),
                          "causal_prefix_checks":prefix_count,
                          **summarized(pred,cases,review)}
    compare={}
    fixed,moving=(by_method[m] for m in METHODS)
    for side in ("outer","inner"):
        tally=Counter()
        for cut in cuts:
            a,b=fixed[cut][side]["protection"],moving[cut][side]["protection"]
            key=("SAME_PIVOT" if a==b else "DIFFERENT_PIVOT") if a and b else (
                "FIXED_ONLY" if a else "DISPLACEMENT_ONLY" if b else "NEITHER_CREDITED")
            tally[key]+=1
        compare[side]=table(tally)
    result={"mode":MODE,"entry_authorized":False,"holdout_opened":False,"answer_key_opened":False,
            "development_cuts":len(cuts),"exploratory_cases":len(cases),
            "exploratory_attestation":False,"classified_as_ground_truth":False,
            "msg_projection_sha256":receipt["replay_sha256"],"methods":outcomes,"protection_comparison":compare}
    if compare_recovery:
        result["recovery_shadow"]={"rule":"ORIGIN_OF_BOS_TARGET_NOT_BEFORE_LATEST_REOPENING",
                                   "methods":contrasts}
    if compare_authority_proof:
        result["authority_proof_shadow"]={"rule":"POST_REOPEN_OBSERVED_PATH_FRESH_SUPPORT_AND_OWN_BOS",
                                          "methods":proofs}
    if compare_calendar:
        result["calendar_shadow"]={"historical_schedule_verified":False,"clock":"BROKER_AXIS_NOT_UTC",
                                   "boundary_observations":boundaries,"methods":calendar,
                                   **({"clock_hypotheses":clock_hypotheses_2025(boundaries)} if calendar_detail else {})}
    output.parent.mkdir(parents=True,exist_ok=True)
    if audit_episodes:
        compared=compare_structural_episodes({m:o["trace"] for m,o in episodes.items()},cuts)
        points,segments,labels=extract(rows,"fixed",False,episodes["fixed"]["scale"])
        compared["causal_parentage"]=causal_hierarchy_contrast(compared,{m:o["journal"] for m,o in episodes.items()},
                                                               lane(rows,points,segments,labels),rows)
        if compared["closes"]!=95:
            raise ValueError("Cohort differs from the sealed 95-cut benchmark")
        result["structural_episode_audit"]=compared
    if calendar_detail:
        if len(blind)!=5:
            raise ValueError("Expected five cases from the sealed development benchmark")
        freeze(output.with_name(output.stem+"-fichas-sin-dictamen.json"),encode({
            "mode":MODE,"entry_authorized":False,"holdout_opened":False,"clock":"BROKER_AXIS_NOT_UTC",
            "scope":"Five targeted development cases and ten matched synthetic observations; no policy judgments; not a representative sample.",
            "questions":["Is the calendar evidenced for this exact server?",
                         "Does the available window show a jump, wick crossing, touch or closed cross?",
                         "Can existing authority be retained, must it be suspended, or does the evidence remain insufficient?"],
            "cases":sorted([{**c,"source":"HISTORICAL_DEVELOPMENT"} for c in blind]+matched_controls(blind),
                           key=lambda x:x["review_id"])}))
    freeze(output,encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("bundle","archive","review_root","msg_replay","output"):
        p.add_argument(name,type=Path)
    p.add_argument("--compare-recovery",action="store_true")
    p.add_argument("--compare-authority-proof",action="store_true")
    p.add_argument("--compare-calendar",action="store_true")
    p.add_argument("--calendar-detail",action="store_true")
    p.add_argument("--audit-episodes",action="store_true")
    a=p.parse_args()
    result=audit(a.bundle,a.archive,a.review_root,a.msg_replay,a.output,
                 compare_recovery=a.compare_recovery,compare_authority_proof=a.compare_authority_proof,compare_calendar=a.compare_calendar,calendar_detail=a.calendar_detail,audit_episodes=a.audit_episodes)
    print(json.dumps(result,indent=2))
