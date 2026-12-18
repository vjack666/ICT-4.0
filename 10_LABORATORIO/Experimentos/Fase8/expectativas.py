"""Phase 8 observational rules, adapted from ICT2 POI lineage/invalidation and ICT3 frame contract.

The legacy rule files stay untouched. This module makes no decisions beyond
observation and never changes the sealed laboratory D.
"""
from hashlib import sha256
from math import isfinite
import json

MODE = "OBSERVE_ONLY_NO_ORDER"
SCHEMA = "ict4.fase8/1"
FRAMES = ("D1", "H4", "H1", "M15")
TERMINAL = {"CONFIRMADO", "INVALIDADO", "SIN_EVIDENCIA"}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def initial(symbol):
    return {
        "symbol": symbol, "stamp": None, "pending": {},
        "daily": {"last_close": None, "last_bos": None, "last_choch": None,
                  "high": None, "low": None, "gap": None, "bias": "UNKNOWN"},
        "h4": {"zones": {}, "breaks": {}},
        "frames": {frame: None for frame in FRAMES},
    }


def evidence(e):
    return {"frame": e["frame"], "known_at": e["available_at"], "source_open": e["source_open"],
            "origin": e["origin_time"], "object_id": e["object_id"]}


def price_ref(e, level):
    return {**evidence(e), "level": level}


def daily_card(daily):
    high, low, bos, gap = (daily[k] for k in ("high", "low", "last_bos", "gap"))
    range_ok = bool(high and low and high["level"] > low["level"] and
                    (gap is None or min(high["origin"], low["origin"]) >= gap["next_open"]))
    adequate = bool(range_ok and bos and daily["bias"] != "UNKNOWN")
    return {**daily, "range": {"high": high, "low": low} if range_ok else None,
            "status": "SUFICIENTE" if adequate else "CONTEXTO_INSUFICIENTE"}


def contexto_diario(daily, structure, cut):
    """Project D1 observation only, keeping stale structural references separate."""
    bos, choch = (structure.get(k) for k in ("last_bos", "last_choch"))
    high, low, gap = (daily.get(k) for k in ("high", "low", "gap"))
    def stamp(event):
        return event.get("known_at", event.get("known"))
    for ev in (daily.get("last_close"), high, low, gap, bos, choch):
        if ev is not None:
            known = stamp(ev)
            if type(known) is not int or known > cut or ev.get("origin", known) > known:
                raise ValueError("Future evidence in D1 context.")
    bounds = None
    if high and low and all(isfinite(x["level"]) for x in (high,low)) and low["level"] < high["level"]:
        bounds = {side: {k: e[k] for k in ("level","origin","known_at","object_id")}
                  for side,e in (("high",high),("low",low))}
    def established(ev):
        return ev is not None and (gap is None or
            (stamp(ev) >= stamp(gap) and ev.get("origin",stamp(ev)) >= gap.get("next_open",stamp(gap))))
    given = daily["bias"]
    range_current = bounds is not None and daily["status"] == "SUFICIENTE" and (
        gap is None or min(high["origin"],low["origin"]) >= gap.get("next_open",stamp(gap)))
    turn = (range_current and given in ("TURN_PENDING_UP","TURN_PENDING_DOWN") and established(choch)
            and choch["direction"]==given.removeprefix("TURN_PENDING_") and
            (bos is None or stamp(choch)>=stamp(bos)))
    verified = (range_current and given in ("UP","DOWN") and established(bos) and bos["direction"]==given
                and (choch is None or stamp(bos)>stamp(choch)))
    status = ("VIGENTE" if verified else "GIRO_PENDIENTE" if turn else
              "REFERENCIA_NO_VERIFICADA" if gap is not None and bos is not None else "INSUFICIENTE")
    def summary(ev):
        return None if ev is None else {k: ev[k] for k in ("id","known","direction")}
    return {"schema":"ict4.contexto_d1/1","cut":cut,"status":status,
            "bias":given if verified else None,"turn_watch":given if turn else None,
            "reference_bias":bos["direction"] if bos is not None else None,
            "range":bounds if verified else None,"reference_range":bounds if not verified else None,
            "last_bos":summary(bos),"last_choch":summary(choch),
            "gap_at":stamp(gap) if gap is not None else None,
            "applies_to":["H4","H1","M15"],"entry_authorized":False}


def briefing(state):
    return {"schema": SCHEMA, "mode": MODE, "entry_authorized": False,
            "symbol": state["symbol"], "cut": state["stamp"], "D1": daily_card(state["daily"]),
            "last_frame_closes": state["frames"].copy(),
            "pending": [dict(case) for _, case in sorted(state["pending"].items())]}


def advance(state, events, bars):
    """Apply all equal-time events atomically. bars contains only candles closed at this instant."""
    if not events:
        raise ValueError("Empty close batch.")
    t = events[0]["available_at"]
    if state["stamp"] is not None and t <= state["stamp"]:
        raise ValueError("Close already processed or out of order.")
    if any(e["available_at"] != t or e["symbol"] != state["symbol"]
           or e["frame"] not in FRAMES or e["source_open"] >= t or e["origin_time"] >= t for e in events):
        raise ValueError("Mismatched or future event in close batch.")
    candles = {e["frame"]: e for e in events if e["kind"] == "CANDLE"}
    if set(candles) != set(bars) or any(
            b["closed_by_broker_epoch"] != t or b["open_broker_epoch"] != candles[f]["source_open"]
            or b["close"] != candles[f]["payload"]["close"] for f, b in bars.items()):
        raise ValueError("Bar evidence does not match sealed close.")
    state["stamp"] = t
    changes = []
    cases = state["pending"]

    def transition(case, stage, reason, e):
        if t < case["born"] or case["zone"]["known_at"] > t:
            raise ValueError("Unresolved future parent.")
        case["state"] = stage
        changes.append({"case_id": case["id"], "zone_id": case["zone"]["id"], "symbol": state["symbol"],
                        "state": stage, "reason": reason, "evidence": evidence(e),
                        "entry_authorized": False})
        if stage in TERMINAL:
            del cases[case["id"]]

    by_frame = {f: [e for e in events if e["frame"] == f] for f in FRAMES}
    # Resolve already pending gaps before births at this close. Missing history is never simulated.
    for frame in FRAMES[1:]:
        for e in by_frame[frame]:
            if e["kind"] != "GAP":
                continue
            first_available = e["payload"]["next_open"]
            for case in list(cases.values()):
                if case["born"] < first_available:
                    transition(case, "SIN_EVIDENCIA", "HUECO_SOLAPA_ESCENARIO", e)

    for frame in FRAMES:
        if frame in candles:
            state["frames"][frame] = t
        if frame == "D1":
            d = state["daily"]
            if frame in candles:
                d["last_close"] = evidence(candles[frame])
            for e in by_frame[frame]:
                p = e["payload"]
                if e["kind"] == "GAP":
                    d["gap"] = {**evidence(e), "next_open": p["next_open"]}
                    d["bias"] = "UNKNOWN"
                elif e["kind"] == "SWING":
                    d["high" if p["direction"] == "UP" else "low"] = price_ref(e, p["level"])
                elif e["kind"] == "STRUCTURE":
                    if p["type"] == "BOS":
                        d["bias"] = p["direction"]
                        d["last_bos"] = price_ref(e, p["level"])
                    else:
                        d["last_choch"] = price_ref(e, p["level"])
                        d["bias"] = "TURN_PENDING_" + p["direction"]
        elif frame == "H4":
            h = state["h4"]
            for e in by_frame[frame]:
                p, k, eid = e["payload"], e["kind"], e["object_id"]
                if k == "GAP":
                    h["breaks"].clear()
                if k == "STRUCTURE" and p["type"] == "BOS":
                    h["breaks"][eid] = {**price_ref(e, p["level"]), "direction": p["direction"]}
                if k == "OBJECT_CREATED" and p["type"] == "FVG":
                    h["zones"][eid] = {**evidence(e), "id": eid, "low": p["low"], "high": p["high"],
                                       "direction": p["direction"], "stage": "ACTIVE"}
                if k == "OBJECT_STATE" and p["state"] in ("INVALIDADO", "MITIGADO"):
                    h["zones"].pop(eid, None)
                if k != "SCENARIO" or p["state"] != "ZONA":
                    continue
                zone, parent = h["zones"].get(p["zone_id"]), h["breaks"].get(e["parent_id"])
                if not zone or not parent or zone["direction"] != p["direction"] or parent["direction"] != p["direction"]:
                    continue
                if not parent["known_at"] <= zone["known_at"] <= t:
                    raise ValueError("Invalid H4 parent chronology.")
                low, high = zone["low"], zone["high"]
                if not (isfinite(low) and isfinite(high) and low < high):
                    raise ValueError("Invalid H4 zone.")
                cid = digest([SCHEMA,state["symbol"],zone["id"],parent["object_id"]])[:32]
                if cid in cases:
                    raise ValueError("Duplicate birth.")
                case = cases[cid] = {
                    "id": cid, "zone": dict(zone), "parent": dict(parent), "born": t,
                    "direction": p["direction"], "state": "EN_ESPERA", "touch": None,
                    "invalidates_beyond": low if p["direction"] == "UP" else high,
                    "daily_at_birth": daily_card(state["daily"]), "entry_authorized": False,
                }
                transition(case, "EN_ESPERA", "BOS_H4_VINCULADO_A_FVG", e)
        elif frame == "H1" and frame in candles:
            bar = bars[frame]
            for case in list(cases.values()):
                zone = case["zone"]
                if case["born"] < t and case["touch"] is None and bar["low"] <= zone["high"] and bar["high"] >= zone["low"]:
                    case["touch"] = evidence(candles[frame])
                    transition(case, "TOCADO_H1", "RANGO_H1_SOLAPA_ZONA_H4", candles[frame])
        elif frame == "M15" and frame in candles:
            bar = bars[frame]
            events_bos = {e["payload"]["direction"]: e for e in by_frame[frame]
                          if e["kind"] == "STRUCTURE" and e["payload"]["type"] == "BOS"}
            for case in list(cases.values()):
                zone, close = case["zone"], bar["close"]
                up = case["direction"] == "UP"
                if t <= case["born"]:
                    continue
                if (close < zone["low"] if up else close > zone["high"]):
                    transition(case, "INVALIDADO", "CIERRE_M15_TRASPASA_BORDE_OPUESTO", candles[frame])
                    continue
                bos = events_bos.get(case["direction"])
                if (case["touch"] and case["touch"]["known_at"] < t and bos
                        and (close > zone["high"] if up else close < zone["low"])):
                    transition(case, "CONFIRMADO", "BOS_M15_POSTERIOR_AL_TOQUE_H1", bos)
    return {"cut": t, "m15": "M15" in candles, "changes": changes}
