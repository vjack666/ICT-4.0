"""ICT2 three-closed-candle FVG rule adapted to the canonical ICT4 snapshot."""
from contrato_velas import FRAMES, MODE, same_rows, validate


def fvg_events(rows, seconds):
    result = []
    for i in range(2, len(rows)):
        a, b, c = rows[i-2:i+1]
        # Do not interpret a broker session gap as an intrabar FVG.
        times = [row["open_broker_epoch"] for row in (a, b, c)]
        if times[1] - times[0] != seconds or times[2] - times[1] != seconds:
            continue
        if c["low"] > a["high"]:
            zone = ("BULLISH", a["high"], c["low"])
        elif c["high"] < a["low"]:
            zone = ("BEARISH", c["high"], a["low"])
        else:
            continue
        result.append({"direction": zone[0], "low": zone[1], "high": zone[2],
                       "confirmed_bar_broker_epoch": times[2],
                       "confirmed_closed_by_broker_epoch": c["closed_by_broker_epoch"],
                       "state": "OBSERVED_NOT_AN_ENTRY"})
    return result


def invalidation_index(rows, birth_index, event):
    """Visual-replay lifecycle: a later closed candle passes the far edge."""
    if event["direction"] == "BULLISH":
        return next((i for i in range(birth_index+1,len(rows)) if rows[i]["close"]<event["low"]),None)
    return next((i for i in range(birth_index+1,len(rows)) if rows[i]["close"]>event["high"]),None)


def analyze(capture):
    validate(capture)
    return {"schema": "ict4.fvg/1", "capture_id": capture["capture_id"],
            "symbol": capture["symbol"], "mode": MODE, "entry_authorized": False,
            "row_sha256": same_rows(capture),
            "events": {f: fvg_events(capture["frames"][f]["rows"], FRAMES[f]) for f in FRAMES}}
