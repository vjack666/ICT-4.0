"""ICT2 narrative principle on ICT4 sealed D1 structure, for observation only."""
from math import isfinite


def contexto_diario(daily, structure, cut):
    """Use confirmed structural events, not an arbitrary number of D1 candles."""
    high, low, gap = (daily.get(k) for k in ("high", "low", "gap"))
    for event in (daily.get("last_close"), high, low, gap,
                  structure.get("last_bos"), structure.get("last_choch")):
        if event is None:
            continue
        known = event.get("known_at", event.get("known"))
        if type(known) is not int or known > cut or event.get("origin", known) > known:
            raise ValueError("Contexto D1 contiene evidencia futura o sin fecha.")
    bos, choch = (structure.get(k) for k in ("last_bos", "last_choch"))
    bounds = None
    if high and low and all(isfinite(x["level"]) for x in (high, low)) and low["level"] < high["level"]:
        bounds = {side: {k: item[k] for k in ("level", "origin", "known_at", "object_id")}
                  for side, item in (("high", high), ("low", low))}
    direction = daily["bias"]
    valid = daily.get("status") == "SUFICIENTE" and bounds is not None
    if valid and direction in ("UP", "DOWN"):
        status, bias = "VIGENTE", direction
    elif valid and direction in ("TURN_PENDING_UP", "TURN_PENDING_DOWN"):
        status, bias = "GIRO_PENDIENTE", None
    elif bounds is not None and bos is not None and gap is not None:
        status, bias = "REFERENCIA_NO_VERIFICADA", None
    else:
        status, bias = "INSUFICIENTE", None
    def brief(ev):
        return None if ev is None else {k: ev[k] for k in ("id", "known", "direction")}
    return {"schema":"ict4.contexto_d1/1","cut":cut,"frame":"D1","status":status,
            "bias":bias,"turn_watch":direction if direction in ("TURN_PENDING_UP","TURN_PENDING_DOWN") else None,
            "reference_bias":bos["direction"] if bos else None,
            "range":bounds if status=="VIGENTE" else None,
            "reference_range":bounds if status!="VIGENTE" else None,
            "last_bos":brief(bos),"last_choch":brief(choch),
            "gap_at":gap["known_at"] if gap else None,
            "applies_to":["H4","H1","M15"],"entry_authorized":False}
