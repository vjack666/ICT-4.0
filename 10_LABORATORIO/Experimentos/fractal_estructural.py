"""Four offline variants. All timestamps use the sealed broker axis, not certified UTC."""
from collections import Counter
from datetime import datetime, timezone
from math import exp, log
from statistics import median
from pathlib import Path
import sys
import pivote_por_movimiento
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"04_MOTOR_TECNICO/FVG"))

from bias_d1_grafo import canonical
from bos_observacion import structure
from estructura_activa import confirmed_structure
from estructura_reapertura_lab import confirmed_structure_reopen
from estructura_consumo_lab import confirmed_structure_consumption
from lectura_fvg import fvg_events

DAY = 86400
O, T = "open_broker_epoch", "closed_by_broker_epoch"
PO, PT = "pivot_open_broker_epoch", "confirmed_closed_by_broker_epoch"
VARIANTS = "ABCD"


TOLERATED = "TOLERATED_INTERRUPTION_UNVERIFIED"
LIMIT_96H = 96*3600


def missing_duration(left, right, step):
    if type(step) is not int or step <= 0 or right[O] <= left[O]:
        raise ValueError("Invalid cadence or order.")
    return max(0, right[O]-left[O]-step)


def boundary(left, right, step, *, tolerate_96h=False):
    a, b = left[O], right[O]
    if b-a == step:
        return "CONTINUOUS"
    if tolerate_96h:
        return TOLERATED if 0 < missing_duration(left,right,step) <= LIMIT_96H else "UNRESOLVED_GAP"
    local_a = datetime.fromtimestamp(a, timezone.utc)
    local_b = datetime.fromtimestamp(b, timezone.utc)
    if (step <= DAY and local_a.weekday() == 4 and local_b.weekday() in (6, 0)
            and 35*3600 <= b-a <= 3*DAY):
        return "EXPECTED_WEEKEND_UNVERIFIED"
    return "UNRESOLVED_GAP"


def mapping(rows, step, alternative, *, tolerate_96h=False):
    """Ordinal clock for analysis only; never recast output timestamps."""
    norm, inv_o, inv_t, segment, labels = [], {}, {}, {}, {}
    ax = seg = 0
    for i, bar in enumerate(rows):
        label = boundary(rows[i-1], bar, step, tolerate_96h=tolerate_96h) if i else "START"
        broken = label not in ("CONTINUOUS", "START") and not (
            (alternative and label == "EXPECTED_WEEKEND_UNVERIFIED") or label == TOLERATED)
        if i:
            ax += step * (2 if broken else 1)
        seg += broken
        inv_o[ax], inv_t[ax+step] = bar[O], bar[T]
        norm.append({**bar, O: ax, T: ax+step})
        segment[bar[O]], labels[bar[T]] = seg, label
    return norm, inv_o, inv_t, segment, labels


def displacement(rows, step, scale, adaptive=False, *, observe=None):
    """Adapt the existing directional change detector; scale used is from prior closes."""
    result = []
    seed = high = low = previous = side = None
    v = scale
    # Effective observed market time, not elapsed weekend or candle-count window.
    alpha = 1-exp(-log(2)*step/(5*DAY))
    for bar in rows:
        factor = exp(min(2*scale, max(.5*scale, v)) if adaptive else scale)
        if previous is None or bar[O]-previous != step:
            seed = high = low = bar
            side = None
            v = scale
            if observe:
                observe(bar, high, low, None, True)
        else:
            close = bar["close"]
            if side is None:
                if close >= seed["close"]*factor:
                    side = "DOWN"
                elif close*factor <= seed["close"]:
                    side = "UP"
            hit = None
            if side == "UP" and bar["high"] <= high["high"] and close*factor <= high["high"]:
                hit = high, "high"
            if side == "DOWN" and bar["low"] >= low["low"] and close >= low["low"]*factor:
                hit = low, "low"
            if observe:
                observe(bar, high, low, (side, hit[0]) if hit else None, False)
            if hit:
                point, field = hit
                result.append({"direction":side, "level":point[field], PO:point[O], PT:bar[T]})
                side = "DOWN" if side == "UP" else "UP"
                high = low = bar
            else:
                if bar["high"] > high["high"]:
                    high = bar
                if bar["low"] < low["low"]:
                    low = bar
        if observe:
            observe(bar, high, low, None, None)
        v += alpha*(log(bar["high"]/bar["low"])-v)
        previous = bar[O]
    return result


def detect(rows, step, scale, method):
    alternative = method != "A"
    norm, oo, tt, segments, labels = mapping(rows, step, alternative)
    work = norm if alternative else rows
    pivots = structure(work,step)["pivots"] if method in "AB" else displacement(
        work,step,scale,method=="D")
    if method in ("C2","C3"):
        reopenings = {b[O] for b in norm if labels[tt[b[T]]] == "EXPECTED_WEEKEND_UNVERIFIED"}
        policy = confirmed_structure_reopen if method=="C2" else confirmed_structure_consumption
        breaks = policy(work,step,pivots,reopenings)
    else:
        breaks = confirmed_structure(work,step,pivots)
    def remap(p):
        return {**p, PO:oo[p[PO]], PT:tt[p[PT]]} if alternative and p else p
    events = [(tt[t] if alternative else t, typ, remap(p), stage, remap(prot))
              for t,typ,p,stage,prot in breaks]
    return [remap(p) for p in pivots], events, segments, labels


def run_frame(rows, step, scale, method, frame, start, emit=None):
    pivots, breaks, seg, labels = detect(rows,step,scale,method)
    index_o={r[O]:i for i,r in enumerate(rows)}
    index_t={r[T]:i for i,r in enumerate(rows)}
    pp, bb, ff = {}, {}, {}
    for p in pivots:
        pp.setdefault(p[PT],[]).append(p)
    for b in breaks:
        bb.setdefault(b[0],[]).append(b)
    for f in fvg_events(rows,step):
        ff[f["confirmed_closed_by_broker_epoch"]]=f
    states, metrics, lag, hours, moves = [], Counter(), [], [], []
    latest, index_p = {}, {}
    active = prior_state = prior_candle = last_choch = None
    state, run, longest = "UNKNOWN", 0, 0
    active_fvg = {}
    def add(kind, t, key, data, *links):
        ref = f"{method}:{frame}:{kind}:{t}:{key}"
        if emit is not None:
            emit(ref, method,frame,kind,t,data,[x for x in links if x[1] is not None])
        return ref
    for i,r in enumerate(rows):
        t,o = r[T],r[O]
        evaluate=t>=start
        candle=add("CANDLE",t,0,r)
        label=labels[t]
        reset=i and seg[o]!=seg[rows[i-1][O]]
        if evaluate:
            metrics[label]+=1
        gap=None
        if label not in ("START","CONTINUOUS"):
            gap=add("BOUNDARY",t,0,{"label":label,"reset":bool(reset)},("previous",prior_candle),("observed",candle))
        if reset:
            active=None
            latest={}
            state="UNKNOWN"
            for ref in active_fvg:
                add("FVG_COVERAGE_LOST",t,ref,{},("zone",ref),("gap",gap))
            active_fvg.clear()
        # Liquidity observations require a level known before the current bar.
        for side, q in sorted(latest.items()):
            level=q[0]["level"]
            if q[0][PT]<=o and (r["high"]>level>=r["close"] if side=="UP" else r["low"]<level<=r["close"]):
                add("LIQUIDITY_SWEEP",t,side,{"side":side},("level",q[1]),("wick_and_close",candle))
                if evaluate: metrics["LIQUIDITY_SWEEP"]+=1
        for n,p in enumerate(pp.get(t,())):
            side=p["direction"]
            past=latest.get("DOWN" if side=="UP" else "UP")
            if past and past[0][PO]>=p[PO]:
                past=None
            origin_i=index_o[p[PO]]
            origin=rows[origin_i]
            ref_bar=f"{method}:{frame}:CANDLE:{origin[T]}:0"
            ref=add("EXTREME",t,n,p,("extreme_candle",ref_bar),("confirmation",candle))
            index_p[(side,p[PO])]=ref
            if evaluate:
                metrics["extremes"]+=1
                lag.append(i-origin_i)
                hours.append((t-origin[T])/3600)
            if past:
                m=abs(log(p["level"]/past[0]["level"]))
                sig="EXTERNAL_CANDIDATE" if m>=scale else "INTERNAL"
                add("FRACTAL",t,n,{"origin_price":past[0]["level"],"extreme_price":p["level"],
                    "origin_at":past[0][PO],"extreme_at":p[PO],"confirmation_at":t,
                    "duration_seconds":p[PO]-past[0][PO],"log_magnitude":m,"direction":side,
                    "classification":sig,"invalidation":"close beyond origin or unverified continuity"},
                    ("origin",past[1]),("extreme",ref))
                if evaluate:
                    moves.append(m)
                    metrics["subscale_proxy"]+=m<scale
            latest[side]=(p,ref)
        for n,(_,kind,p,stage,protected) in enumerate(bb.get(t,())):
            pivot=index_p[(p["direction"],p[PO])]
            prot=index_p[(protected["direction"],protected[PO])] if protected else None
            same=seg[p[PO]]==seg[o] and (not protected or seg[protected[PO]]==seg[o])
            accepted=same and (kind=="CHoCH" and active is not None or kind=="BOS" and prot is not None)
            ref=add(kind,t,n,{"stage":stage,"accepted":accepted,"direction":p["direction"],
                    "protected":protected["level"] if prot else None},("broken",pivot),
                    ("protected",prot),("break_close",candle),("current_boundary",gap))
            if evaluate:
                metrics[kind+"_candidate"]+=1
                metrics[kind+("_local" if accepted else "_not_local")]+=1
            if kind=="REOPEN_JUMP":
                if evaluate:
                    metrics["protected_reopen"]+=stage=="PROTECTED_REOPEN"
                if active and stage=="PROTECTED_REOPEN" and active[1]==p["level"]:
                    active,state=None,"TRANSITION"
            if accepted and kind=="CHoCH":
                last_choch,active,state=ref,None,"TRANSITION"
            if accepted and kind=="BOS":
                active=(ref,protected["level"])
                state="BULLISH" if p["direction"]=="UP" else "BEARISH"
        if active and (state=="BULLISH" and r["close"]<active[1] or
                       state=="BEARISH" and r["close"]>active[1]):
            add("INVALIDATION",t,0,{},("former_structure",active[0]),("close",candle))
            state,active="TRANSITION",None
        if state in ("UNKNOWN","NEUTRAL"):
            hi,lo=latest.get("UP"),latest.get("DOWN")
            state="NEUTRAL" if hi and lo and hi[0]["level"]>lo[0]["level"] else "UNKNOWN"
        # Existing FVG never treats a closed session as a three-bar imbalance.
        for ref,z in list(active_fvg.items()):
            if r["close"]<z["low"] if z["direction"]=="BULLISH" else r["close"]>z["high"]:
                add("FVG_INVALIDATED",t,ref,{},("zone",ref),("close",candle))
                del active_fvg[ref]
        if t in ff:
            f=ff[t]
            refs=[("forming_candle",f"{method}:{frame}:CANDLE:{q[T]}:0") for q in rows[i-2:i+1]]
            ref=add("FVG",t,0,f,*refs)
            active_fvg[ref]=f
            if evaluate: metrics["FVG"]+=1
        ref=add("BIAS",t,0,{"state":state,"calendar_hypothesis":method!="A",
            "entry_authorized":False,"evidence":(
                "confirmed_local_structure" if active else "reversal_not_confirmed" if state=="TRANSITION"
                else "measurable_range" if state=="NEUTRAL" else "insufficient_structure")},
            ("cut",candle),("previous_bias",prior_state),("active_structure",active[0] if active else None),
            ("last_choch_reference",last_choch),("boundary",gap),
            *((s,v[1]) for s,v in sorted(latest.items())))
        if evaluate:
            previous=states[-1][1] if states and states[-1][0]>=start else None
            metrics[state]+=1
            metrics["state_changes"]+=previous is not None and previous!=state
            run=run+1 if previous==state else 1
            longest=max(run,longest)
        states.append((t,state,ref))
        prior_state,prior_candle=ref,candle
    if method in "AB":
        _, inv, _, _, _ = mapping(rows,step,method=="B")
        # Count five-bar windows discarded on cadence, not individual events.
        clock=list(inv)
        metrics["five_bar_windows_rejected"]=sum(
            rows[i][T]>=start and clock[i]-clock[i-4]!=4*step for i in range(4,len(clock)))
    return {"counts":dict(metrics),"latency_bars_median":median(lag) if lag else None,
            "latency_hours_median":median(hours) if hours else None,
            "comparable_fractals":len(moves),"longest_same_state":longest},states
