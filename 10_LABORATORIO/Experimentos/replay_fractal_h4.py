"""H4 lab lifecycle extension of the existing fractal detector and MSG V2."""
from collections import Counter, deque
from math import isfinite
from hashlib import sha256
from fractal_estructural import O,T,PO,PT,boundary,displacement
from bos_observacion import structure, WINDOW
from estructura_activa import confirmed_structure
from proyectar_msg_v2 import project
from grafo_estructural_msg import MODE

STEP=14400
SIDES={"UP":"high","DOWN":"low"}
CANDIDATE="FRACTAL_CANDIDATE"
CONFIRMED="FRACTAL_CONFIRMED"
DISCARDED="FRACTAL_DISCARDED"
MOVES={CANDIDATE,CONFIRMED,DISCARDED}


def trajectory(bars, method, scale, symbol="EURUSD", *, closed_through):
    """Consume each closed bar once; no unconfirmed point leaves the authority gate."""
    if method not in {"A","B","C","D"} or not isfinite(scale) or not 0<scale<1:
        raise ValueError("Invalid laboratory variant or frozen scale.")
    if type(closed_through) is not int or not symbol.isascii() or not symbol.isalnum():
        raise ValueError("Explicit closed cutoff and neutral symbol required.")
    events=[]; candles={}; pending={}; points=[]; source={}; finished=set()
    previous=None; reset_after_hit=False; recent=deque(maxlen=2*WINDOW+1); last_fixed={}
    fixed=method in {"A","B"}
    def id_for(side,b):
        return f"{symbol}:H4:{method}:{side}:{b[O]}"
    def emit(kind, at, origin, price, obj, refs, data):
        ref=f"{obj}:{kind}"
        events.append(dict(id=ref,kind=kind,lane="data",at=at,available_at=at,origin=origin,
                           price=price,object_id=obj,references=refs,payload=data))
        return ref
    def begin(side,b,row, replaces=None):
        obj=id_for(side,b)
        if obj in pending or obj in finished:
            raise ValueError("Duplicate candidate identity")
        price=b[SIDES[side]]
        refs={"candidate_origin":candles[b[O]],"candidate_evidence":candles[row[O]]}
        if replaces:
            refs["candidate_replaces"]=replaces
        ref=emit(CANDIDATE,row[T],b[O],price,obj,refs,dict(
            side=side,state="CANDIDATE",symbol=symbol,frame="H4",method=method,
            first_observed=row[T],confirmation_at=None,authority=False,entry_authorized=False))
        pending[obj]=(ref,b,side,row[T])
    def end(obj,row,reason,confirmed=False):
        ref,b,side,first=pending.pop(obj)
        finished.add(obj)
        price=b[SIDES[side]]
        kind=CONFIRMED if confirmed else DISCARDED
        node=emit(kind,row[T],b[O],price,obj,
                  {"candidate_prior":ref,"candidate_evidence":candles[row[O]]},
                  dict(side=side,state="CONFIRMED" if confirmed else "DISCARDED",reason=reason,
                  symbol=symbol,frame="H4",method=method,first_observed=first,
                  confirmation_at=row[T] if confirmed else None,authority=False,entry_authorized=False))
        if confirmed:
            point=dict(direction=side,level=price,**{PO:b[O],PT:row[T]})
            points.append(point); source[(side,b[O],row[T])]=node
        return node
    def feed():
        nonlocal previous
        for row in bars:
            if row[T]>closed_through:
                break
            if (type(row[O]) is not int or type(row[T]) is not int or row[O]>=row[T] or
                previous and (row[O]<previous[T] or row[T]<=previous[T]) or
                not all(isfinite(row[k]) and row[k]>0 for k in ("open","high","low","close")) or
                not row["low"]<=min(row["open"],row["close"])<=max(row["open"],row["close"])<=row["high"]):
                raise ValueError("Invalid, duplicated or overlapping closed H4 candle.")
            candles[row[O]]=emit("CANDLE",row[T],row[O],row["close"],f"{symbol}:H4:{method}:bar:{row[O]}",{},row)
            cal=boundary(previous,row,STEP,tolerate_96h=True) if previous else "START"
            normal=cal in {"START","CONTINUOUS"}
            if not normal:
                for obj in list(pending):
                    end(obj,row,cal)
                recent.clear()
            if fixed:
                recent.append(row)
                replaced={}
                for obj,(_,b,side,_) in list(pending.items()):
                    edge=SIDES[side]
                    if (row[edge]>=b[edge] if side=="UP" else row[edge]<=b[edge]):
                        equal=row[edge]==b[edge]
                        previous_ref=end(obj,row,"TIED_EXTREME" if equal else "NEW_EXTREME")
                        if not equal:replaced[side]=previous_ref
                    elif len(recent)==2*WINDOW+1 and recent[WINDOW][O]==b[O]:
                        legacy=structure(list(recent),STEP)["pivots"]
                        eligible=any(v["direction"]==side and v[PO]==b[O] for v in legacy)
                        eligible=eligible and last_fixed.get(side)!=b[edge]
                        end(obj,row,"WINDOW_CONFIRMED" if eligible else "WINDOW_NOT_ELIGIBLE",eligible)
                        if eligible:last_fixed[side]=b[edge]
                if len(recent)>WINDOW:
                    left=list(recent)[-(WINDOW+1):-1]
                    for side,edge in SIDES.items():
                        if all(row[edge]>v[edge] if side=="UP" else row[edge]<v[edge] for v in left):
                            begin(side,row,row,replaced.get(side))
            previous=row
            yield row
    def trace(row, high, low, hit, stage):
        nonlocal reset_after_hit
        if fixed or stage is not None:
            if hit:
                reset_after_hit=True
                side,point=hit; obj=id_for(side,point)
                if obj not in pending:
                    raise ValueError("Detector attempted to confirm unseen candidate")
                end(obj,row,"DISPLACEMENT_CONFIRMED",True)
            return
        for side,point in (("UP",high),("DOWN",low)):
            obj=id_for(side,point); before=None
            for other,(_,_,s,_) in list(pending.items()):
                if s==side and other!=obj:
                    before=end(other,row,"RESET_AFTER_CONFIRMATION" if reset_after_hit else "NEW_EXTREME")
            if obj not in pending and obj not in finished:
                begin(side,point,row,before)
        reset_after_hit=False
    if fixed:
        for _ in feed():
            pass
    else:
        original=displacement(feed(),STEP,scale,adaptive=method=="D",observe=trace)
        if original!=points:
            raise ValueError("H4 lifecycle geometry diverged from the reused detector")
    return events,points,source


def eligible_breaks(rows,points,sources):
    """Only confirmed points previously available can feed the existing observer."""
    for p in points:
        if (p["direction"],p[PO],p[PT]) not in sources:
            raise ValueError("Unconfirmed point blocked before structural observer")
    by_cut={x[T]:x for x in rows}
    result=[]
    for event in confirmed_structure(rows,STEP,points):
        t, _, target, _, protector=event
        if any((v["direction"],v[PO],v[PT]) not in sources or v[PT]>by_cut[t][O] or v[PT]>=t
               for v in (target,protector) if v):
            raise ValueError("Structural reference unavailable at opening")
        result.append(event)
    return result


def zones_h4(events, hierarchy, authority):
    """Reuse ICT4 three-candle FVG geometry; append evidence without inferring fills."""
    from collections import defaultdict
    from lectura_fvg import fvg_events
    from evidencia_cruce_hsi import CONTINUOUS,UNRESOLVED
    candles=[e for e in events if e["kind"]=="CANDLE"]
    zones={z["confirmed_closed_by_broker_epoch"]:z for z in fvg_events([e["payload"] for e in candles],STEP)}
    bos=defaultdict(list)
    for e in authority:
        if e["kind"]=="BOS": bos[e["at"]].append(e)
    by_id={e["id"]:e for e in events+hierarchy+authority}
    live={}; result=[]; previous=None

    def emit(candle,record,state,reason,old=None,**refs):
        z=record["zone"]; birth=record["birth"]
        links={"h4_zone_candle":candle["id"],**refs}
        if old: links["h4_zone_previous"]=old["id"]
        node=dict(id=f'{record["id"]}:{candle["at"]}',kind="H4_FVG",lane=record["lane"],
                  at=candle["at"],available_at=candle["at"],origin=birth["origin"],
                  object_id=record["id"],price=z["low"],references=links,
                  payload=dict(classification=state,reason=reason,direction=z["direction"],
                               low=z["low"],high=z["high"],birth_at=birth["at"],
                               birth_open=birth["origin"],scope=record["scope"],entry_authorized=False,
                               geometry="RECTANGLE",poi_candidate=(record["scope"]!="UNKNOWN" and state in {"ACTIVE","TOUCHED","HALF"})))
        result.append(node); record["latest"]=node
        return node

    ranks={"ACTIVE":0,"TOUCHED":1,"HALF":2,"MITIGATED":3}
    for i,c in enumerate(candles):
        bar=c["payload"]
        continuity=boundary(previous,bar,STEP,tolerate_96h=True) if previous else None
        for code,r in list(live.items()):
            z=r["zone"]; low,high=z["low"],z["high"]
            up=z["direction"]=="BULLISH"; old=r["latest"]; state=old["payload"]["classification"]
            beyond=lambda x: x<low if up else x>high
            jump=beyond(bar["open"]) and not beyond(previous["close"])
            if continuity==UNRESOLVED or jump or (continuity!=CONTINUOUS and beyond(bar["close"])):
                if state!="SUSPENDED": emit(c,r,"SUSPENDED","GAP_WITHOUT_CONTINUOUS_EVIDENCE",old)
                continue
            if continuity==CONTINUOUS and beyond(bar["close"]):
                emit(c,r,"INVALIDATED","CONTINUOUS_CLOSE_BEYOND_FAR_EDGE",old)
                del live[code]; continue
            overlaps=bar["low"]<=high and bar["high"]>=low
            if not overlaps: continue
            if continuity!=CONTINUOUS or (state=="SUSPENDED" and beyond(bar["open"])): continue
            mid=(low+high)/2
            covered=bar["low"] if up else bar["high"]
            depth=("MITIGATED" if covered<=low else "HALF" if covered<=mid else "TOUCHED") if up else (
                    "MITIGATED" if covered>=high else "HALF" if covered>=mid else "TOUCHED")
            if state=="SUSPENDED" or ranks[depth]>r["depth"]:
                next_state=depth if ranks[depth]>=r["depth"] else next(k for k,v in ranks.items() if v==r["depth"])
                r["depth"]=max(r["depth"],ranks[depth])
                emit(c,r,next_state,"NEW_CONTINUOUS_CONTACT_AFTER_SUSPENSION" if state=="SUSPENDED"
                     else "OBSERVED_RANGE_CONTACT_NOT_TRADE_FILL",old)
        if c["at"] in zones:
            z=zones[c["at"]]
            side="UP" if z["direction"]=="BULLISH" else "DOWN"
            a,b,_=(x["payload"] for x in candles[i-2:i+1])
            def skipped(left,right):
                return (left["close"]<=z["low"] and right["open"]>=z["high"] if side=="UP" else
                        left["close"]>=z["high"] and right["open"]<=z["low"])
            if skipped(a,b) or skipped(b,bar):
                previous=bar
                continue
            # Same-close BOS and matching side establish a graph association, not a universal FVG definition.
            matches=[(e,by_id[e["references"]["h4_leg"]]) for e in bos[c["at"]]
                     if by_id[e["references"]["h4_target"]]["payload"]["side"]==side]
            link={"h4_zone_first":candles[i-2]["id"],"h4_zone_middle":candles[i-1]["id"]}
            if len(matches)==1:
                event,leg=matches[0]; lane=event["lane"];scope=event["payload"]["scope"]
                link.update(h4_zone_bos=event["id"],h4_zone_leg=leg["id"],
                            h4_zone_start=leg["references"]["hierarchy_start"],h4_zone_end=leg["references"]["hierarchy_end"])
            else:
                lane="data";scope="UNKNOWN"
                link.update(h4_zone_bos=None,h4_zone_leg=None,h4_zone_start=None,h4_zone_end=None)
            key=c["id"]+":fvg"
            record=dict(id=key,zone=z,birth=c,lane=lane,scope=scope,depth=0)
            emit(c,record,"ACTIVE","THREE_CONTINUOUS_CLOSED_CANDLES",**link)
            live[key]=record
        previous=bar
    return result


def attach_d1_context(events, readings, snapshots, symbol, provenance):
    """Observation-only cross-timeframe link to sealed D1 C2 snapshots."""
    from bisect import bisect_right
    from proyectar_msg_v2 import valid_d1_source,valid_d1_snapshot,d1_h4_relation
    if not valid_d1_source(provenance,symbol):
        raise ValueError("D1 provenance does not match H4 context request")
    if any(type(x) is not int for x in snapshots): raise ValueError("Invalid D1 cutoff")
    keys=sorted(snapshots); nodes=[]; j=0; reading=None
    def at(cut):
        i=bisect_right(keys,cut)-1
        if i<0:return None
        t=keys[i]; ref,s=snapshots[t]
        state=dict(id=ref,known_at=t,bias=s["bias"],last_choch=s.get("last_choch"),
                    established_structure=s.get("parent"),protection=s.get("anchor"),
                    external_target=s.get("cap"),boundary=s.get("boundary"),momentum=None)
        if not valid_d1_snapshot(state,cut):
            raise ValueError("Future, malformed, or wrong-frame D1 context")
        return state

    for c in events:
        if c["kind"]!="CANDLE":continue
        while j<len(readings) and readings[j]["at"]<=c["at"]:
            reading=readings[j];j+=1
        closing=at(c["at"]); opening=at(c["origin"])
        external=reading["payload"]["bias"]
        b=closing["bias"] if closing else None
        comparison=d1_h4_relation(b,external)
        node=c["id"]+":d1_context"
        nodes.append(dict(id=node,kind="H4_D1_CONTEXT",lane="data",at=c["at"],available_at=c["at"],
                          origin=c["origin"],price=c["price"],object_id=node,
                          references=dict(h4_d1_candle=c["id"],h4_d1_reading=reading["id"]),
                          payload=dict(classification=comparison,at_open=opening,at_close=closing,
                                       source=dict(provenance),validation="PROVISIONAL",entry_authorized=False)))
    return nodes


def packet(rows, method, scale, symbol, *, closed_through, include_hierarchy=False, include_authority=False, include_reading=False, include_zones=False, d1_context=None, atomic_hierarchy=False):
    events,points,source=trajectory(rows,method,scale,symbol,closed_through=closed_through)
    include_reading=include_reading or include_zones or d1_context is not None
    include_authority=include_authority or include_reading
    if include_authority or include_hierarchy:
        from memoria_jerarquica_hsi import hierarchy_h4, authority_h4, reading_h4
        hierarchy=hierarchy_h4(events,atomic=atomic_hierarchy)
        overlay=authority_h4(events,hierarchy,atomic=atomic_hierarchy) if include_authority else []
        reading=reading_h4(events,hierarchy,overlay) if include_reading else []
        zones=zones_h4(events,hierarchy,overlay) if include_zones else []
        context=attach_d1_context(events,reading,d1_context[0],symbol,d1_context[1]) if d1_context is not None else []
        events=sorted(events+hierarchy+overlay+reading+zones+context,key=lambda e:e["at"])
    closed=[r for r in rows if r[T]<=closed_through]
    breaks=eligible_breaks(closed,points,source)
    cuts=[b[T] for b in closed]; state={s:{c:"UNKNOWN" for c in cuts} for s in ("outer","inner")}
    labels={c:"CONTINUOUS" for c in cuts}
    frames,summary=project(events,cuts,state,labels)
    if any(f["delta"]["unresolved"] for f in frames):
        raise ValueError("Unresolved lifecycle reference in MSG V2")
    from proyectar_msg_v2 import fold_h4_readings
    folded=dict(fold_h4_readings(frames)) if include_reading else {}
    last=None; authority_state={}
    for f in frames:
        f["dashboard"]={"Marco":"H4","Modo":MODE,"Autoridad":"No evaluada; solo ciclo geométrico"}
        if include_authority:
            for n in f["delta"]["nodes"]:
                if n["kind"]=="H4_AUTHORITY": authority_state[n["lane"]]=n
            names={"ACTIVE":"Activa","SUSPENDED":"Suspendida","INVALIDATED":"Invalidada"}
            for lane,label in (("outer","Autoridad externa"),("inner","Autoridad interna")):
                node=authority_state.get(lane)
                f["dashboard"][label]=names[node["payload"]["validity"]] if node else "Indeterminada"
            f["dashboard"]["Autoridad"]="Experimental; no es sesgo ni señal de entrada"
        if include_hierarchy or include_authority:
            last=next((n for n in reversed(f["delta"]["nodes"]) if n["kind"] in
                       {"HIERARCHY_PHASE","HIERARCHY_LEG"}),last)
            if last:
                f["dashboard"].update({"Último hecho H4":last["label"]+": "+last["payload"]["classification"],
                                       "Evidencia H4":last["payload"]["reason"]})

        if include_reading:
            f["dashboard"].update(reading_dashboard(folded[f["cut"]]["payload"]))
        if d1_context is not None:
            link=next(n["payload"] for n in f["delta"]["nodes"] if n["kind"]=="H4_D1_CONTEXT")
            words={"BULLISH":"Alcista","BEARISH":"Bajista","NEUTRAL":"Neutral","UNKNOWN":"Indeterminado","TRANSITION":"En transición",
                   "ALIGNED":"Alineado","OPPOSED":"Opuesto","MISSING_D1":"Falta D1",
                   "INDETERMINATE_D1":"D1 sin dirección","INDETERMINATE_H4":"H4 sin dirección"}
            f["dashboard"]["D1 provisional al abrir H4"]=words[link["at_open"]["bias"]] if link["at_open"] else "Sin contexto"
            f["dashboard"]["D1 provisional al cerrar H4"]=words[link["at_close"]["bias"]] if link["at_close"] else "Sin contexto"
            f["dashboard"]["Relación D1/H4"]=words[link["classification"]]
    return {"schema":"MSG_V2","synthetic":False,"frame":"H4","symbol":symbol,
            "mode":MODE,"entry_authorized":False,"frames":{method:frames}},breaks




def handoff_h4(frames, queries, *, symbol, method, source_sha256):
    """Pass observed H4 facts into a neutral H1 envelope, not an H1 interpretation.

    Queries are ascending (H1 timestamp, OPEN or CLOSE). The timestamp is the
    actual cut available to the consumer, never a candle's future scheduled close.
    """
    from copy import deepcopy
    from proyectar_msg_v2 import fold_h4_readings
    if (not isinstance(symbol,str) or not symbol.isascii() or not symbol.isalnum() or
        method not in ("A","B","C","D") or not isinstance(source_sha256,str) or
        len(source_sha256)!=64 or any(c not in "0123456789abcdef" for c in source_sha256)):
        raise ValueError("Invalid H4 provenance for H1 handoff")
    if not isinstance(frames,(list,tuple)):
        raise ValueError("Materialized causal H4 frames required")
    cuts=[f["cut"] for f in frames]
    if any(type(t) is not int for t in cuts) or any(a>=b for a,b in zip(cuts,cuts[1:])):
        raise ValueError("H4 frames must be unique and chronological")
    zipped=iter(zip(frames,fold_h4_readings(frames),strict=True))
    pending=next(zipped,None); cut=None; current=None; d1=None; poi={}; previous=None
    for time,edge in queries:
        if type(time) is not int or edge not in ("OPEN","CLOSE") or (previous is not None and time<previous):
            raise ValueError("Explicit ordered H1 observation cut required")
        previous=time
        while pending and pending[0]["cut"]<=time:
            frame,(cut,current)=pending
            if current is None: raise ValueError("No causal H4 reading")
            for n in frame["delta"]["nodes"]:
                if n["at"]>cut or not n["id"].startswith(f"{symbol}:H4:{method}:"):
                    raise ValueError("H4 identity or availability disagrees with handoff")
                if n["kind"]=="H4_FVG":
                    if n["payload"]["poi_candidate"]:
                        poi[n["object_id"]]=n
                    else:
                        poi.pop(n["object_id"],None)
                if n["kind"]=="H4_D1_CONTEXT": d1=n
            pending=next(zipped,None)
        upper=None
        if current is not None:
            p=current["payload"]
            upper=dict(frame="H4",cut=cut,status="EXPERIMENTAL",evidence_id=current["id"],phase=p["classification"],
                       external_bias=p["bias"],internal_direction=p["inner"]["direction"],momentum=p["momentum"],
                       remembered_external=p["outer"]["remembered"],reason=p["reason"],
                       protectors={k:p[k]["protection"] for k in ("outer","inner")},
                       targets={k:p[k]["target"] for k in ("outer","inner")},
                       authority_refs={k:p[k]["authority"] for k in ("outer","inner")},
                       zones=[dict(id=z["id"],object_id=z["object_id"],frame="H4",known_at=z["at"],
                                   low=z["payload"]["low"],high=z["payload"]["high"],scope=z["payload"]["scope"],
                                   state=z["payload"]["classification"]) for z in poi.values()],
                       d1_context=(dict(evidence_id=d1["id"],validation="PROVISIONAL",
                                        **{"context":d1["payload"]["at_close"]}) if d1 else None))
        yield deepcopy(dict(schema="ict4.h4_to_h1/1",symbol=symbol,method=method,source_sha256=source_sha256,
                            consumer_frame="H1",query_mode=edge,evaluated_at=time,upper_context=upper,
                            mode=MODE,entry_authorized=False))


def reading_dashboard(state):
    words={"BULLISH":"Alcista","BEARISH":"Bajista","NEUTRAL":"Neutral","UNKNOWN":"Indeterminado",
           "TRANSITION":"Transición","EXPANSION":"Expansión acreditada","RETRACEMENT":"Retroceso confirmado",
           "CONFLICT":"Direcciones en conflicto","ALIGNED_INTERNAL":"Movimiento interno alineado",
           "UNRESOLVED":"Sin evidencia suficiente","INTERNAL_ONLY":"Solo estructura interna acreditada",
           "PROTECTED_UNRESOLVED":"Protector vigente, fase incierta"}
    def name(value): return words.get(value,value)
    def protection(lane):
        level=state[lane]["protection"]
        return ("Alto " if level["side"]=="UP" else "Bajo ")+str(level["price"]) if level else "Sin nivel acreditado"
    return {"Sesgo externo H4":name(state["bias"]),"Dirección externa recordada":name(state["outer"]["remembered"]),
            "Dirección interna H4":name(state["inner"]["direction"]),"Momentum estructural H4":name(state["momentum"]),
            "Fase estructural H4":name(state["classification"]),"Protector externo H4":protection("outer"),
            "Protector interno H4":protection("inner"),"Causa estructural H4":state["reason"]}


def verify_development(source, output):
    """Reproduce the decision record using only the previously sealed 2024–25 graph."""
    import datetime as dt
    from contextlib import closing
    from math import log,isclose
    from pathlib import Path
    from statistics import median
    import json,sqlite3,subprocess
    from fractal_estructural import detect
    from proyectar_msg_v2 import render,persist_frames,reconstruct
    from revision_ciega_hsi04 import private_root
    source,output=private_root(source),private_root(output)
    if not source.name.startswith("fractal-C-reapertura-"):
        raise ValueError("Only the frozen 2024–2025 development archive is permitted")
    db_file=source/"estructura.sqlite3"
    seal=json.loads((source/"recibo.json").read_bytes())
    with db_file.open("rb") as raw:
        from hashlib import file_digest
        if file_digest(raw,"sha256").hexdigest()!=seal["sqlite_sha256"] or seal["entry_authorized"] is not False:
            raise ValueError("Development archive does not match its observation-only receipt")
    start,split,end=(int(dt.datetime(y,1,1,tzinfo=dt.timezone.utc).timestamp()) for y in (2024,2025,2026))
    with closing(sqlite3.connect(db_file.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        def read(frame):
            return [json.loads(x[0]) for x in db.execute(
                "SELECT data FROM nodes WHERE method='C' AND frame=? AND kind='CANDLE' AND t>? AND t<? ORDER BY t",
                (frame,start,end))]
        rows,d1=read("H4"),read("D1")
    if not rows or not d1 or any(not start<=r[O]<r[T]<end for r in rows+d1):
        raise ValueError("Development boundaries failed")
    scale=median(log(r["high"]/r["low"]) for r in rows if r[T]<split)
    if not isclose(scale,seal["scales"]["H4"],rel_tol=1e-13):
        raise ValueError("H4 scale differs from frozen 2024 context")
    exp=Path(__file__).with_name("fractal_estructural.py")
    baseline=subprocess.check_output(["git","show","ed5f242:10_LABORATORIO/Experimentos/fractal_estructural.py"],
                                     cwd=exp.parents[2])
    scope={"__file__":str(exp),"__name__":"d1_frozen_baseline"}
    exec(compile(baseline,str(exp),"exec"),scope)
    hashes={}
    merged={"schema":"MSG_V2","synthetic":False,"frame":"H4","symbol":"EURUSD",
            "mode":MODE,"entry_authorized":False,"frames":{}}
    results={}
    for m in ("C2","C3"):
        old=scope["detect"](d1,86400,seal["scales"]["D1"],m)
        if old!=detect(d1,86400,seal["scales"]["D1"],m):
            raise ValueError("D1 frozen control output changed")
        hashes[m]=sha256(json.dumps(old,sort_keys=True).encode()).hexdigest()
    for m in ("A","B","C","D"):
        old=scope["detect"](d1,86400,seal["scales"]["D1"],m)
        if old!=detect(d1,86400,seal["scales"]["D1"],m):
            raise ValueError("D1 frozen output changed")
        hashes[m]=sha256(json.dumps(old,sort_keys=True).encode()).hexdigest()
        trace,points,refs=trajectory(rows,m,scale,closed_through=rows[-1][T])
        chart,breaks=packet(rows,m,scale,"EURUSD",closed_through=rows[-1][T])
        merged["frames"].update(chart["frames"])
        counts=Counter((x["kind"],x["payload"].get("reason","OBSERVED")) for x in trace
                       if x["kind"] in MOVES and x["at"]>=split)
        events_at=Counter(x["at"] for x in trace); stop=0; n=0
        for i,row in enumerate(rows):
            cutoff=row[T]; stop+=events_at[cutoff]
            if cutoff<split:continue
            history,now,auth=trajectory(rows[:i+1],m,scale,closed_through=cutoff)
            if history!=trace[:stop] or now!=[p for p in points if p[PT]<=cutoff] or (
                eligible_breaks(rows[:i+1],now,auth)!=[b for b in breaks if b[0]<=cutoff]
            ):
                raise ValueError((m,cutoff,"History, pivots or structure changed at prefix"))
            n+=1
        last={e["object_id"]:e["kind"] for e in trace if e["kind"] in MOVES}
        results[m]={"prefijos":n,"bos_choch_elegibles":sum(b[0]>=split for b in breaks),
                    "pendientes":sum(v==CANDIDATE for v in last.values()),
                    "transiciones_2025":{":".join(k):v for k,v in sorted(counts.items())}}
        print(m,json.dumps(results[m],sort_keys=True),flush=True)
    receipt={"variantes":results,"sha_d1_salidas":hashes,"escala_h4":scale,"origen_sha256":seal["sqlite_sha256"],
             "contexto":sum(x[T]<split for x in rows),"desarrollo":sum(x[T]>=split for x in rows),
             "reservas_abiertas":False,"entry_authorized":False,"mode":MODE,"revisor_independiente":None}
    output.mkdir(exist_ok=False)
    (output/"H4_CICLO_VIDA_REPLAY_PRIVADO.json").write_text(json.dumps(merged,separators=(",",":"))+"\n",encoding="utf8")
    db=output/"MSG_V2_H4_Fractales.sqlite3"
    persist_frames(db,merged["frames"])
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as cx:
        for method,frames in merged["frames"].items():
            if reconstruct(cx,method,frames[-1]["cut"])!=frames:
                raise ValueError("MSG V2 historical storage differs after restart")
    (output/"H4_CICLO_VIDA_VISOR_PRIVADO.html").write_bytes(render())
    (output/"RECIBO_H4_CICLO_VIDA_PRIVADO.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    return receipt


def verify_hierarchy(source, output):
    """Replay the existing H4 lifecycle plus provisional hierarchy; no OOS access."""
    from bisect import bisect_right
    from contextlib import closing
    from hashlib import file_digest
    import json,sqlite3
    from revision_ciega_hsi04 import private_root
    from memoria_jerarquica_hsi import records,run,micro_pivots,hierarchy_h4
    from proyectar_msg_v2 import render,persist_frames,reconstruct
    from ensayar_fractal_estructural import START,SPLIT,END
    source,output=private_root(source),private_root(output)
    if not source.name.startswith("fractal-C-reapertura-"):
        raise ValueError("Unexpected development source")
    dbfile=source/"estructura.sqlite3"
    seal=json.loads((source/"recibo.json").read_bytes())
    with dbfile.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=seal["sqlite_sha256"] or seal["entry_authorized"] is not False:
            raise ValueError("Source hash or observe-only mismatch")
    with closing(sqlite3.connect(dbfile.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        # This existing, sealed experiment contains only 2024 and 2025.
        lo,hi=db.execute("SELECT min(t),max(t) FROM nodes WHERE frame='H4'").fetchone()
        if not START<=lo<=hi<END: raise ValueError("Unexpected data partition")
        rows,snapshots=records(db,"H4")
    assert all(START<=r[O]<r[T]<END for r in rows)
    scale=seal["scales"]["H4"]; development=[b[T] for b in rows if b[T]>=SPLIT]
    assert len(development)==1554
    legacy={}; actual,counts=run(rows,snapshots,STEP,scale,"H4",diagnostics=legacy)
    assert (actual,counts)==run(rows,snapshots,STEP,scale,"H4")
    assert counts["BOS"]==2 and not counts.get("CHOCH") and sum(legacy["close_terminal"].values())==len(development)
    legacy_confirmed=sum(p["known"]>=SPLIT for p in micro_pivots(rows,STEP,scale,"H4"))
    from unittest.mock import patch
    sensitivity={}
    for ratio in (.375,.625):
        with patch("memoria_jerarquica_hsi.INTERNAL_RATIO",ratio):
            _,shadow=run(rows,snapshots,STEP,scale,"H4")
            sensitivity[str(ratio)]={"confirmed_geometry":sum(p["known"]>=SPLIT for p in micro_pivots(rows,STEP,scale,"H4")),
                       "BOS":shadow.get("BOS",0),"CHOCH":shadow.get("CHOCH",0),"corridors":shadow["corridor_prior"]}

    merged={"schema":"MSG_V2","synthetic":False,"frame":"H4","symbol":"EURUSD","mode":MODE,
            "entry_authorized":False,"frames":{}}
    metrics={}; series={}
    for method in "ABCD":
        trace,_,_=trajectory(rows,method,scale,closed_through=rows[-1][T])
        h=hierarchy_h4(trace)
        at_trace=[e["at"] for e in trace]; at_h=[e["at"] for e in h]
        for cut in development:
            subset=trace[:bisect_right(at_trace,cut)]
            assert hierarchy_h4(subset)==h[:bisect_right(at_h,cut)],(method,cut)
        graph,_=packet(rows,method,scale,"EURUSD",closed_through=rows[-1][T],include_hierarchy=True)
        frames=graph["frames"][method]
        exported=[n for f in frames for n in f["delta"]["nodes"] if n["kind"].startswith("HIERARCHY_")]
        expected=[(e["id"],e["at"],e["payload"]) for e in h]
        assert [(n["id"],n["at"],n["payload"]) for n in exported]==expected
        assert not any(x["payload"]["authority"] or x["payload"]["entry_authorized"] for x in exported)
        merged["frames"][method]=frames
        focus=[e for e in h if e["at"]>=SPLIT]
        classes=Counter(e["payload"]["classification"] for e in focus)
        reasons=Counter(e["payload"]["reason"] for e in focus if e["payload"]["classification"]=="UNCLASSIFIED")
        latest=Counter()
        depths=[e["payload"].get("depth",0) for e in focus]
        for cut in development:
            latest[cut]=tuple(e["payload"]["classification"] for e in h[
                bisect_right(at_h,cut-1):bisect_right(at_h,cut)])
        series[method]=latest
        metrics[method]={"confirmados":sum(e["kind"]==CONFIRMED and e["at"]>=SPLIT for e in trace),
            "candidatos":sum(e["kind"]==CANDIDATE and e["at"]>=SPLIT for e in trace),
            "clasificaciones":classes,"sin_clasificar_motivo":reasons,
            "relaciones_padre_activas_emitidas":sum("hierarchy_parent" in e["references"] for e in focus),
            "contencion_padre_hijo":classes["NESTED_INTERNAL"]+classes["RETRACEMENT"],
            "max_profundidad":max(depths,default=0),"sin_resolver_tecnicas":0,"prefijos":len(development),
            "autoridad_otorgada":0}
        print(method,json.dumps(metrics[method],sort_keys=True),flush=True)
    disagreements={f"{a}/{b}":sum(series[a][t]!=series[b][t] for t in development)
                   for i,a in enumerate("ABCD") for b in "ABCD"[i+1:]}
    output.mkdir(exist_ok=False)
    frame_db=output/"MSG_V2_H4_JERARQUIA.sqlite3"
    persist_frames(frame_db,merged["frames"])
    with closing(sqlite3.connect(frame_db.as_uri()+"?mode=ro",uri=True)) as cx:
        assert all(reconstruct(cx,m,v[-1]["cut"])==v for m,v in merged["frames"].items())
    (output/"H4_JERARQUIA_REPLAY_PRIVADO.json").write_text(json.dumps(merged,separators=(",",":"))+"\n",encoding="utf8")
    (output/"H4_JERARQUIA_VISOR_PRIVADO.html").write_bytes(render())
    receipt={"modo":MODE,"entry_authorized":False,"holdouts_opened":False,
             "source_sha256":seal["sqlite_sha256"],"funnel_legacy":legacy,"legacy":counts,
             "legacy_confirmados_2025_por_fecha_de_confirmacion":legacy_confirmed,
             "legacy_admision_denominador_por_apertura_de_ingesta":sum(legacy["pivot_admission"].values()),
             "variantes":metrics,"desacuerdos_por_corte":disagreements,"sensibilidad_legacy_no_calibrada":sensitivity,"reconstruccion_sqlite":True}
    (output/"RECIBO_H4_JERARQUIA.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps(receipt,sort_keys=True))
    return receipt


def verify_authority(source, output):
    """Phase 3 aggregate receipt. Only the previously sealed development database is accepted."""
    from collections import Counter
    from contextlib import closing
    from hashlib import file_digest
    from itertools import combinations
    import json
    import sqlite3
    import subprocess
    from types import ModuleType
    from ensayar_fractal_estructural import START,SPLIT,END
    from memoria_jerarquica_hsi import hierarchy_h4,authority_h4,records,run
    from proyectar_msg_v2 import render,persist_frames,reconstruct,structural_states
    from revision_ciega_hsi04 import private_root
    source,output=private_root(source),private_root(output)
    if not source.name.startswith("fractal-C-reapertura-"): raise ValueError("Unexpected development source")
    seal=json.loads((source/"recibo.json").read_bytes())
    dbfile=source/"estructura.sqlite3"
    with dbfile.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=seal["sqlite_sha256"] or seal["entry_authorized"] is not False:
            raise ValueError("Development source seal differs")
    with closing(sqlite3.connect(dbfile.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
        for frame in ("H4","D1"):
            lo,hi=cx.execute("SELECT min(t),max(t) FROM nodes WHERE frame=?",(frame,)).fetchone()
            if not START<=lo<=hi<END: raise ValueError("Unexpected development partition")
        rows,snapshots=records(cx,"H4")
        daily,daily_snapshots=records(cx,"D1")
    assert all(START<=r[O]<r[T]<END for r in rows+daily)
    baseline="2fdb548184a15fe30c499320b496560021be65a4"
    def old_module(fn):
        mod=ModuleType("baseline_"+fn)
        here=__import__("pathlib").Path(__file__).resolve()
        mod.__file__=str(here.with_name(fn+".py"))
        raw=subprocess.check_output(["git","show",baseline+":10_LABORATORIO/Experimentos/"+fn+".py"],cwd=here.parents[2])
        exec(compile(raw,mod.__file__,"exec"),mod.__dict__)
        return mod
    old_h=old_module("memoria_jerarquica_hsi")
    old_r=old_module("replay_fractal_h4")
    old_p=old_module("proyectar_msg_v2")
    assert run(daily,daily_snapshots,86400,seal["scales"]["D1"],"D1")==old_h.run(
               daily,daily_snapshots,86400,seal["scales"]["D1"],"D1")
    d1checks=0
    for method in ("fixed","displacement"):
        new,labels=structural_states(daily,method,seal["scales"]["D1"])
        then,labels0=old_p.structural_states(daily,method,seal["scales"]["D1"])
        assert (new,labels)==(then,labels0)
        d1checks+=sum(r[T]>=SPLIT for r in daily)
    scale=seal["scales"]["H4"]; dev=[r[T] for r in rows if r[T]>=SPLIT]; last=rows[-1][T]
    assert len(dev)==1554 and d1checks==518
    funnel={}; _,legacy=run(rows,snapshots,STEP,scale,"H4",diagnostics=funnel)
    assert legacy["BOS"]==2 and not legacy.get("CHOCH")
    merged={"schema":"MSG_V2","synthetic":False,"frame":"H4","symbol":"EURUSD","mode":MODE,"entry_authorized":False,"frames":{}}
    by_method={}; by_cut={}
    for method in "ABCD":
        events,_,_=trajectory(rows,method,scale,closed_through=last)
        h=hierarchy_h4(events); overlay=authority_h4(events,h)
        target={e["id"]:e for e in events+h+overlay}
        opens={b[T]:b[O] for b in rows}
        structural=[e for e in overlay if e["kind"] in {"BOS","CHOCH"}]
        assert all(e["payload"]["entry_authorized"] is False for e in overlay)
        for e in structural:
            level=target[e["references"]["h4_target"]]
            assert level["kind"]=="FRACTAL_CONFIRMED" and level["available_at"]<=opens[e["at"]]
            assert (e["payload"]["scope"],e["lane"]) in {("INTERNAL","inner"),("EXTERNAL","outer")}
            if e["kind"]=="CHOCH": assert e["payload"]["transition"]=="WARNING_NOT_REVERSAL"
        # Each live reference is checked by Resolver; independently rebuild well-spaced raw OHLC prefixes.
        sample=sorted(set(dev[::57]+dev[-1:]))
        for cut in sample:
            fresh,_,_=trajectory(rows,method,scale,closed_through=cut)
            assert fresh==[e for e in events if e["at"]<=cut]
            hh=hierarchy_h4(fresh)
            assert hh==[e for e in h if e["at"]<=cut]
            assert authority_h4(fresh,hh)==[e for e in overlay if e["at"]<=cut],(method,cut)
        assert packet(rows,method,scale,"EURUSD",closed_through=last,include_hierarchy=True)==old_r.packet(
                      rows,method,scale,"EURUSD",closed_through=last,include_hierarchy=True)
        frames=packet(rows,method,scale,"EURUSD",closed_through=last,include_authority=True)[0]["frames"][method]
        merged["frames"][method]=frames
        obs=[e for e in overlay if e["at"]>=SPLIT]
        counts=Counter(e["payload"]["classification"] for e in obs)
        scopes=Counter(e["lane"]+":"+e["payload"]["classification"] for e in obs if e["kind"]=="H4_AUTHORITY")
        sig={t:set() for t in dev}
        for e in obs:
            if e["kind"] in {"BOS","CHOCH"}: sig[e["at"]].add((e["payload"]["classification"],target[e["references"]["h4_target"]]["payload"]["side"],e["price"]))
        by_cut[method]=sig
        generated={n["id"]:n for f in frames for n in f["delta"]["nodes"]}
        assert all(generated[e["id"]]["payload"]==e["payload"] for e in overlay)
        interactions={}
        for n in obs:
            if n["kind"]=="H4_INTERACTION": interactions.setdefault(n["at"],[]).append(n)
        by_method[method]=dict(clasificaciones=dict(counts),autoridad=dict(scopes),prefijos_frescos=len(sample),
                               cortes_totales=len(frames),referencias_no_resueltas=sum(len(f["delta"]["unresolved"]) for f in frames),
                               rupturas_por_direccion=dict(Counter(target[e["references"]["h4_target"]]["payload"]["side"] for e in structural if e["at"]>=SPLIT)),
                               cortes_sin_BOS_CHOCH=sum(not x for x in sig.values()),
                               transferencias=Counter(e["lane"] for e in obs if e["kind"]=="BOS" and e["payload"]["transition"]=="REPLACE"),
                               expansiones_geometricas_con_salto=sum(e["at"]>=SPLIT and
                                    e["payload"]["classification"]=="EXPANSION" and
                                    any(o["payload"].get("opening_gap") for o in interactions.get(e["at"], ()))
                                    for e in h))
    output.mkdir(parents=True,exist_ok=False)
    db=output/"MSG_V2_H4_AUTORIDAD.sqlite3"
    persist_frames(db,merged["frames"])
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as cx:
        assert all(reconstruct(cx,m,f[-1]["cut"])==f for m,f in merged["frames"].items())
    (output/"H4_AUTORIDAD_REPLAY_PRIVADO.json").write_text(json.dumps(merged,separators=(",",":"))+"\n",encoding="utf8")
    (output/"H4_AUTORIDAD_VISOR_PRIVADO.html").write_bytes(render())
    differences={}
    for a,b in combinations("ABCD",2):
        c=Counter()
        for t in dev:
            x,y=by_cut[a][t],by_cut[b][t]
            if x==y: continue
            if not x or not y: c["solo_"+(a if x else b)]+=1
            elif {e[0] for e in x}!={e[0] for e in y}: c["clase_o_alcance"]+=1
            elif {(e[0],e[1]) for e in x}!={(e[0],e[1]) for e in y}: c["direccion"]+=1
            else: c["nivel"]+=1
        differences[a+"/"+b]=dict(c)
    report=dict(modo=MODE,entry_authorized=False,reservas_abiertas=False,base=baseline,fuente_sha256=seal["sqlite_sha256"],
                d1_cortes_idénticos=d1checks,h4_desarrollo=len(dev),variantes=by_method,
                legado=dict(legacy),embudo_legado=funnel,
                desacuerdos_por_corte={a+"/"+b:sum(by_cut[a][t]!=by_cut[b][t] for t in dev) for a,b in combinations("ABCD",2)},
                tipos_de_desacuerdo=differences,sqlite_reabierto=True)
    (output/"RECIBO_H4_AUTORIDAD.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps(report,sort_keys=True))
    return report


def verify_reading(source, output, phase3, *, zones=False, use_d1=False):
    """Reproduce Phase 4 on the exact Phase 3 development source; compare its frozen output."""
    from collections import Counter
    from contextlib import closing
    from hashlib import file_digest
    from pathlib import Path
    import json
    import sqlite3
    from ensayar_fractal_estructural import START,SPLIT,END
    from memoria_jerarquica_hsi import records
    from proyectar_msg_v2 import render,persist_frames,reconstruct,fold_h4_readings
    from revision_ciega_hsi04 import private_root
    source,output,phase3=map(private_root,(source,output,phase3))
    seal=json.loads((source/"recibo.json").read_bytes())
    file=source/"estructura.sqlite3"
    def checksum(path):
        with path.open("rb") as f: return file_digest(f,"sha256").hexdigest()
    sha=checksum(file)
    if (not source.name.startswith("fractal-C-reapertura-") or seal["entry_authorized"] is not False or
        sha!=seal["sqlite_sha256"] or sha!="2b92626724726812481fcf2effcc33eae93e6fe266586bc5671321d7178c3425"):
        raise ValueError("Unexpected sealed development source")
    with closing(sqlite3.connect(file.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
        lo,hi=cx.execute("SELECT min(t),max(t) FROM nodes WHERE frame='H4'").fetchone()
        if not START<=lo<=hi<END: raise ValueError("Unexpected development partition")
        rows,_=records(cx,"H4")
        context=None
        if use_d1:
            lo_d1,hi_d1=cx.execute("SELECT min(t),max(t) FROM nodes WHERE frame='D1' AND method='C2'").fetchone()
            if not START<=lo_d1<=hi_d1<END: raise ValueError("Unexpected D1 partition")
            _, snapshots=records(cx,"D1")
            ids=dict(cx.execute("SELECT t,id FROM nodes WHERE frame='D1' AND method='C2' AND kind='BIAS' AND t>=? AND t<?",(START,END)))
            assert set(ids)==set(snapshots)
            context=({t:(ids[t],value) for t,value in snapshots.items()},
                     dict(method="C2",symbol="EURUSD",source_sha256=sha))
    if not all(START<=r[O]<r[T]<END for r in rows): raise ValueError("Out-of-partition candle")
    dev=[r[T] for r in rows if r[T]>=SPLIT]; last=rows[-1][T]
    assert len(dev)==1554
    scale=seal["scales"]["H4"]
    receipt=phase3/"RECIBO_H4_AUTORIDAD.json"
    if checksum(receipt)!="21f681274e01aa0834cb2ce4e782b7216dbf4acfed8fc69795d91f45456a4cad":
        raise ValueError("Unexpected Phase 3 receipt")
    baseline_db=phase3/"MSG_V2_H4_AUTORIDAD.sqlite3"
    methods={}; all_frames={}
    by_method={}; zone_counts={}; d1_counts={}
    with closing(sqlite3.connect(baseline_db.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
        for method in "ABCD":
            frames=packet(rows,method,scale,"EURUSD",closed_through=last,include_reading=True,include_zones=zones,d1_context=context)[0]["frames"][method]
            old=reconstruct(cx,method,last)
            assert len(frames)==len(old)==len(rows)
            sample=sorted(set(dev[::57]+dev[-1:]))
            for cut in sample:
                fresh=packet(rows,method,scale,"EURUSD",closed_through=cut,include_reading=True,include_zones=zones,d1_context=context)[0]["frames"][method]
                assert fresh==[f for f in frames if f["cut"]<=cut],(method,cut)
            totals={k:Counter() for k in ("bias","momentum","classification")}
            readings=0; state=None; bias_by_cut={}; states_z=Counter(); scope_z=Counter(); align=Counter(); simultaneous=0
            for new, prev in zip(frames,old,strict=True):
                d=new["delta"]; assert new["cut"]==prev["cut"]
                nodes=[n for n in d["nodes"] if n["kind"]=="H4_READING"]
                assert len(nodes)<=1
                if nodes:
                    readings+=1; state=nodes[0]["payload"]
                assert state is not None
                assert {k:new["dashboard"][k] for k in prev["dashboard"]}==prev["dashboard"]
                assert [n for n in d["nodes"] if n["kind"] not in {"H4_READING","H4_FVG","H4_D1_CONTEXT"}]==prev["delta"]["nodes"]
                for k in ("edges","unknown"):
                    assert [x for x in d[k] if not x["relation"].startswith(("h4_state_","h4_zone_","h4_d1_"))]==prev["delta"][k]
                for n in d["nodes"]:
                    if n["kind"]=="H4_D1_CONTEXT":
                        x=n["payload"]; left=x["at_open"]; right=x["at_close"]
                        assert left is None or left["known_at"]<=n["origin"]
                        assert right is None or right["known_at"]<=n["at"]
                        if right and right["known_at"]==n["at"]:
                            assert not left or left["id"]!=right["id"]
                            simultaneous+=1
                        if n["at"]>=SPLIT:align[x["classification"]]+=1
                    if n["kind"]!="H4_FVG":continue
                    zone=n["payload"]
                    assert zone["low"]<zone["high"] and zone["birth_at"]<=n["at"]==new["cut"]
                    if n["at"]>=SPLIT:
                        states_z[zone["classification"]]+=1
                        if zone["birth_at"]==n["at"]: scope_z[zone["scope"]]+=1
                assert d["candles"]==prev["delta"]["candles"] and not d["unresolved"]
                assert (state["bias"] in {"BULLISH","BEARISH"})==(state["outer"]["protection"] is not None)
                assert state["entry_authorized"] is False
                if new["cut"]>=SPLIT:
                    for k in totals: totals[k][state[k]]+=1
                    bias_by_cut[new["cut"]]=state["bias"]
            by_method[method]=bias_by_cut
            methods[method]=dict(cortes=len(frames),prefijos=len(sample),cambios=readings,**totals)
            if use_d1:
                baseline=packet(rows,method,scale,"EURUSD",closed_through=last,include_zones=True)[0]["frames"][method]
                for d1_frame,without in zip(frames,baseline,strict=True):
                    assert d1_frame["cut"]==without["cut"]
                    assert [n for n in d1_frame["delta"]["nodes"] if n["kind"]!="H4_D1_CONTEXT"]==without["delta"]["nodes"]
                    for k in ("edges","unknown","unresolved"):
                        assert [x for x in d1_frame["delta"][k] if not x["relation"].startswith("h4_d1_")]==without["delta"][k]
                    assert d1_frame["delta"]["candles"]==without["delta"]["candles"]
                    assert all(d1_frame["dashboard"][k]==v for k,v in without["dashboard"].items())
            d1_counts[method]={"relacion":align,"cierres_simultaneos":simultaneous}
            zone_counts[method]={"estados":states_z,"nacimientos_por_alcance":scope_z}
            all_frames[method]=frames
    assert all_frames["A"]!=[] and by_method["A"]==by_method["B"]
    output.mkdir(parents=True,exist_ok=False)
    db=output/"MSG_V2_H4_LECTURA.sqlite3"
    persist_frames(db,all_frames)
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as cx:
        for method,frames in all_frames.items():
            restored=reconstruct(cx,method,last)
            assert restored==frames
            for (cut,state),frame in zip(fold_h4_readings(restored),frames,strict=True):
                assert cut==frame["cut"] and state is not None
                assert all(frame["dashboard"][k]==v for k,v in reading_dashboard(state["payload"]).items())
    merged={"schema":"MSG_V2","synthetic":False,"frame":"H4","symbol":"EURUSD","mode":MODE,
            "entry_authorized":False,"frames":all_frames}
    (output/"H4_LECTURA_REPLAY_PRIVADO.json").write_text(json.dumps(merged,separators=(",",":"))+"\n",encoding="utf8")
    (output/"H4_LECTURA_VISOR_PRIVADO.html").write_bytes(render())
    report=dict(modo=MODE,entry_authorized=False,reservas_abiertas=False,fuente_sha256=sha,
                fase3_recibo_sha256=checksum(receipt),fase3_preservada=True,desarrollo_por_variante=len(dev),
                variantes=methods,sqlite_sha256=checksum(db),sqlite_reabierto=True,
                cortes_sesgo_distinto={a+"/"+b:sum(by_method[a][t]!=by_method[b][t] for t in dev)
                                          for a,b in (("A","C"),("A","D"),("C","D"))})
    if zones:
        report["fvg"]=zone_counts
        assert all(v["nacimientos_por_alcance"] for v in zone_counts.values())
    if use_d1:
        report["d1_contexto"]=d1_counts
        assert all(v["cierres_simultaneos"]==518 for v in d1_counts.values())
    (output/("RECIBO_H4_D1_CONTEXT.json" if use_d1 else "RECIBO_H4_FVG.json" if zones else "RECIBO_H4_LECTURA.json")).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps(report,sort_keys=True))
    return report


def verify_handoff(source, output, replay_folder):
    """Check H1 query cut availability against stored H4 evidence; no H1 detector."""
    import json,sqlite3
    from contextlib import closing
    from hashlib import file_digest
    from bisect import bisect_right
    from ensayar_fractal_estructural import START,SPLIT,END
    from proyectar_msg_v2 import reconstruct
    from revision_ciega_hsi04 import private_root
    source,output,replay_folder=map(private_root,(source,output,replay_folder))
    file=source/"estructura.sqlite3"
    with file.open("rb") as f: digest=file_digest(f,"sha256").hexdigest()
    if digest!="2b92626724726812481fcf2effcc33eae93e6fe266586bc5671321d7178c3425":
        raise ValueError("Unexpected private development source")
    with closing(sqlite3.connect(file.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
        bounds=cx.execute("SELECT min(t),max(t) FROM nodes WHERE method='C2' AND frame='H1' AND kind='CANDLE'").fetchone()
        if not START<=bounds[0]<=bounds[1]<END: raise ValueError("Unexpected H1 period")
        requests=sorted((t,k) for op,cl in cx.execute("""SELECT json_extract(data,'$.open_broker_epoch'),t FROM nodes
                        WHERE method='C2' AND frame='H1' AND kind='CANDLE' AND t>=? AND t<? ORDER BY t""",(SPLIT,END))
                        for t,k in ((op,"OPEN"),(cl,"CLOSE")))
    db=replay_folder/"MSG_V2_H4_LECTURA.sqlite3"
    with db.open("rb") as f: replay_digest=file_digest(f,"sha256").hexdigest()
    technical=json.loads((replay_folder/"RECIBO_H4_D1_CONTEXT.json").read_bytes())
    if technical["sqlite_sha256"]!=replay_digest or technical["fuente_sha256"]!=digest:
        raise ValueError("H4 handoff requires sealed authoritative replay")
    counts={}
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)) as cx:
        for method in "ABCD":
            frames=reconstruct(cx,method,END-1)
            cuts=[f["cut"] for f in frames]; delivered=0; exact=0
            for q, val in zip(requests,handoff_h4(frames,requests,symbol="EURUSD",method=method,source_sha256=replay_digest),strict=True):
                expected=bisect_right(cuts,q[0])-1
                upper=val["upper_context"]
                assert val["entry_authorized"] is False and val["consumer_frame"]=="H1"
                if expected<0: assert upper is None;continue
                assert upper["cut"]==cuts[expected]
                assert all(z["known_at"]<=upper["cut"] for z in upper["zones"])
                if upper["d1_context"] and upper["d1_context"]["context"]:
                    assert upper["d1_context"]["context"]["known_at"]<=upper["cut"]
                delivered+=1;exact+=upper["cut"]==q[0]
            sample=requests[::601]
            for q in sample:
                idx=bisect_right(cuts,q[0])
                assert list(handoff_h4(frames,[q],symbol="EURUSD",method=method,source_sha256=replay_digest))==list(
                       handoff_h4(frames[:idx],[q],symbol="EURUSD",method=method,source_sha256=replay_digest))
            counts[method]=dict(delivered=delivered,same_close=exact,prefix_checks=len(sample))
    report=dict(entry_authorized=False,mode=MODE,replay_sha256=replay_digest,
                h1_queries=len(requests),counts=counts,holdout_opened=False)
    output.mkdir(parents=True,exist_ok=False)
    (output/"RECIBO_ENTREGA_H4_H1.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps(report,sort_keys=True))
    return report


if __name__=="__main__":
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--hierarchy",action="store_true")
    group.add_argument("--authority",action="store_true")
    group.add_argument("--reading",type=Path,metavar="PHASE3_DIR")
    group.add_argument("--zones",type=Path,metavar="PHASE3_DIR")
    group.add_argument("--context-d1",type=Path,metavar="PHASE3_DIR")
    group.add_argument("--handoff",type=Path,metavar="VERIFIED_REPLAY_DIR")
    args=parser.parse_args()
    if args.handoff:
        verify_handoff(args.source,args.output,args.handoff)
        raise SystemExit(0)
    if args.context_d1:
        verify_reading(args.source,args.output,args.context_d1,zones=True,use_d1=True)
        raise SystemExit(0)
    if args.zones:
        verify_reading(args.source,args.output,args.zones,zones=True)
        raise SystemExit(0)
    if args.reading:
        verify_reading(args.source,args.output,args.reading)
        raise SystemExit(0)
    (verify_authority if args.authority else verify_hierarchy if args.hierarchy else verify_development)(args.source,args.output)
