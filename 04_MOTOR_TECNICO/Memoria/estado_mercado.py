"""Causal, isolated market history. OHLC and detectors remain in their existing layers."""
from __future__ import annotations

from collections import deque
from hashlib import sha256

ENGINE="ICT4_MEMORY_V1_LAB_D"
FRAME_ORDER={"D1":0,"H4":1,"H1":2,"M15":3}


def stable(*parts):
    from contrato_velas import canonical
    return sha256(canonical(parts)).hexdigest()[:32]


def frame_timeline(capture, frame, data, pivots, setup):
    """Emit each change at the close that first made it knowable; never mutate prior events."""
    rows=data["bars"]
    source=capture["frames"][frame]["rows"]
    seconds=source[0]["closed_by_broker_epoch"]-source[0]["open_broker_epoch"]
    by_time={b["time"]:i for i,b in enumerate(rows)}
    by_close={r["closed_by_broker_epoch"]:i for i,r in enumerate(source)}
    book=[[] for _ in rows]
    symbol=capture["symbol"]
    namespace=stable(ENGINE,capture.get("server"),capture.get("provider"),symbol,frame)

    def stamp(i):
        return source[i]["closed_by_broker_epoch"]

    def uid(kind,origin,*geometry):
        return stable(namespace,kind,origin,*geometry)

    def put(i,kind,obj,payload,origin=None,parent=None):
        book[i].append({"symbol":symbol,"frame":frame,"available_at":stamp(i),
                        "origin_time":rows[i]["time"] if origin is None else origin,
                        "kind":kind,"object_id":obj,"parent_id":parent,"payload":payload,
                        "source_open":rows[i]["time"]})

    zone_ids,break_ids={},{}
    direction_by_break={}
    for e in data["events"]:
        i=e["at"]
        origin=rows[i]["time"]
        if e["kind"]=="FVG":
            origin=rows[i-2]["time"]
            obj=uid("FVG",origin,e["dir"],e["low"],e["high"])
            zone_ids[i]=obj
            put(i,"OBJECT_CREATED",obj,{"type":"FVG","geometry":"RECTANGLE","direction":e["dir"],
                "low":e["low"],"high":e["high"],"state":"ACTIVE","poi":True},origin)
            for field,state in (("touched","TOCADO"),("half","MITAD"),("filled","MITIGADO"),("until","INVALIDADO")):
                j=e[field]
                if j is not None:
                    put(j,"OBJECT_STATE",obj,{"type":"FVG","state":state,
                         "minimum_traded_fill_percent":50 if field=="half" else 100 if field=="filled" else None},origin)
        else:
            seed=e["pivot_broker_epoch"]
            obj=uid(e["kind"],seed,origin,e["level"],e["dir"])
            put(i,"STRUCTURE",obj,{"type":e["kind"],"geometry":"LINE","direction":e["dir"],
                "level":e["level"],"protected":e["protected"],"stage":e["stage"],"close":rows[i]["close"]},seed)
            if e["kind"]=="BOS":
                break_ids[i]=obj
                direction_by_break[i]=e["dir"]

    pivot_buckets={}
    for p in pivots:
        j=by_close[p["confirmed_closed_by_broker_epoch"]]
        swing=uid("SWING",p["pivot_open_broker_epoch"],p["direction"],p["level"])
        pivot_buckets.setdefault(j,[]).append((p,swing))
        put(j,"SWING",swing,{"type":"SWING","geometry":"POINT","direction":p["direction"],
              "level":p["level"]},p["pivot_open_broker_epoch"])

    for s in setup:
        i=s["at"]
        j=s["setup"]
        scenario=uid("SCENARIO",rows[j]["time"],break_ids[j])
        z=s.get("zone")
        put(i,"SCENARIO",scenario,{"state":s["state"],"reason":s["reason"],"direction":s["direction"],
            "zone_id":zone_ids[z["at"]] if z else None,"entry_authorized":False},rows[j]["time"],break_ids[j])

    # Liquidity: one unresolved confirmed swing per side, recorded together with its supersession.
    # OB: reuse ICT2 footprint/follow-through using closed HH/LL and the original 0.60 body rule.
    live_liquidity={}
    from heapq import heappop,heappush
    ob_up,ob_down=[],[]
    prior=None
    moves=deque(maxlen=3)
    for i,b in enumerate(rows):
        continuous=prior is not None and b["time"]-prior["time"]==seconds
        if prior is not None and not continuous:
            put(i,"GAP",None,{"previous_close":stamp(i-1),"next_open":b["time"],"classification":"NO_VERIFICADO"})
            for obj,level,origin in live_liquidity.values():
                put(i,"OBJECT_STATE",obj,{"type":"LIQUIDEZ","state":"SIN_EVIDENCIA","level":level},origin)
            live_liquidity.clear()
            moves.clear()
        if continuous:
            moves.append((b["close"]/prior["close"]-1)*100)
        momentum=round(sum(moves)/len(moves),8) if moves else None
        put(i,"CANDLE",None,{"close":b["close"],"momentum_pct":momentum,
             "momentum_direction":"UNKNOWN" if momentum is None else "UP" if momentum>0 else "DOWN" if momentum<0 else "FLAT"})
        # OB invalidation by far edge, not by a wick; no assumed fill at discontinuities.
        for heap,up in ((ob_up,True),(ob_down,False)):
            while heap and ((-heap[0][0]>b["close"]) if up else (heap[0][0]<b["close"])):
                _,obj,origin=heappop(heap)
                put(i,"OBJECT_STATE",obj,{"type":"OB","state":"INVALIDADO","basis":"CIERRE"},origin)
        if continuous:
            for side,(obj,level,origin) in list(live_liquidity.items()):
                crosses=b["high"]>level if side=="UP" else b["low"]<level
                if crosses:
                    swept=b["close"]<level if side=="UP" else b["close"]>level
                    put(i,"OBJECT_STATE",obj,{"type":"LIQUIDEZ","state":"BARRIDA" if swept else "TOMADA",
                        "level":level},origin)
                    del live_liquidity[side]
            span=prior["high"]-prior["low"]
            body=abs(prior["close"]-prior["open"])
            d=("UP" if prior["close"]<prior["open"] and b["close"]>b["open"] and b["close"]>prior["high"]
                else "DOWN" if prior["close"]>prior["open"] and b["close"]<b["open"] and b["close"]<prior["low"] else None)
            if span and body/span>=0.6 and d:
                origin=prior["time"]
                obj=uid("OB",origin,d,prior["low"],prior["high"])
                put(i,"OBJECT_CREATED",obj,{"type":"OB","geometry":"RECTANGLE","direction":d,
                    "low":prior["low"],"high":prior["high"],"state":"ACTIVE","poi":True,
                    "quality":"ICT2_FOOTPRINT_0_60"},origin,break_ids.get(i) if direction_by_break.get(i)==d else None)
                heappush(ob_up if d=="UP" else ob_down,(-prior["low"] if d=="UP" else prior["high"],obj,origin))
        for p,swing in pivot_buckets.get(i,()):
            side,level,origin = p["direction"],p["level"],p["pivot_open_broker_epoch"]
            old=live_liquidity.get(side)
            if old:
                put(i,"OBJECT_STATE",old[0],{"type":"LIQUIDEZ","state":"SUSTITUIDA"},old[2])
            obj=uid("LIQUIDEZ",origin,side,level)
            live_liquidity[side]=(obj,level,origin)
            put(i,"OBJECT_CREATED",obj,{"type":"LIQUIDEZ","geometry":"LINE",
                "side":"BSL" if side=="UP" else "SSL","direction":side,"level":level,"state":"ACTIVE"},origin,swing)
        prior=b

    order={"GAP":0,"CANDLE":1,"SWING":2,"STRUCTURE":3,"OBJECT_CREATED":4,"OBJECT_STATE":5,"SCENARIO":6}
    for group in book:
        yield from sorted(group,key=lambda e:order[e["kind"]])


def empty():
    return {f:{"structure":"UNKNOWN","momentum":None,"last_time":None,"last_bos":None,
        "last_choch":None,"last_swings":{},"objects":{},"scenarios":{},"gap":None} for f in FRAME_ORDER}


def apply(state, e):
    current=state[e["frame"]]
    k=e["kind"]
    p=e["payload"]
    obj=e["object_id"]
    ref={"id":obj,"known":e["available_at"],**p}
    if k=="CANDLE":
        current["momentum"]=p
        current["last_time"]=e["available_at"]
    elif k=="GAP":
        current["structure"]="UNKNOWN"
        current["gap"]=e["available_at"]
        current["objects"]={i:v for i,v in current["objects"].items() if v["type"]!="LIQUIDEZ"}
    elif k=="SWING":
        current["last_swings"][p["direction"]]=ref
    elif k=="STRUCTURE":
        current["last_bos" if p["type"]=="BOS" else "last_choch"]=ref
        current["structure"]=p["direction"] if p["type"]=="BOS" else "TURN_PENDING_"+p["direction"]
    elif k=="OBJECT_CREATED":
        current["objects"][obj]=ref
    elif k=="OBJECT_STATE":
        if p["state"] in ("MITIGADO","INVALIDADO","BARRIDA","TOMADA","SUSTITUIDA","SIN_EVIDENCIA"):
            current["objects"].pop(obj,None)
        elif obj in current["objects"]:
            current["objects"][obj]={**current["objects"][obj],**ref}
    elif k=="SCENARIO":
        if p["state"] in ("SIN_EVIDENCIA","INVALIDADO","CONFIRMADO_OBSERVACION","SIN_CONFIRMACION"):
            current["scenarios"].pop(obj,None)
        else:
            current["scenarios"][obj]={**current["scenarios"].get(obj,{}),**ref,"parent_id":e["parent_id"]}
    return state


def slim(state):
    result={}
    for name,m in state.items():
        objects=sorted(m["objects"].values(),key=lambda x:(x["known"],x["id"]))
        result[name]={k:v for k,v in m.items() if k!="objects"}
        result[name]["objects_total"]=len(objects)
        result[name]["recent_objects"]=objects[-6:]
    return result
