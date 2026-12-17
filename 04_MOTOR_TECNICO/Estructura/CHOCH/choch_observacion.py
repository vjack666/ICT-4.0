"""Find the first closed break of the pivot protected by a prior BOS."""
from __future__ import annotations


def observe(rows, seconds, structure):
    pivots = iter(structure["pivots"])
    candidate = next(pivots, None)
    events_by_bar = {x["break_open_broker_epoch"]: x for x in structure["breaks"]
                     if x["kind"] == "BOS_OBSERVED"}
    latest = {}
    protected = None
    result = []
    prev = None
    for row in rows:
        stamp = row["open_broker_epoch"]
        continuous = prev is not None and stamp - prev["open_broker_epoch"] == seconds
        if not continuous:
            protected = None
            latest.clear()
        while candidate is not None and candidate["confirmed_closed_by_broker_epoch"] <= stamp:
            if continuous and candidate["confirmed_closed_by_broker_epoch"] == stamp:
                latest[candidate["direction"]] = candidate
            candidate = next(pivots, None)

        if protected is not None:
            pivot, bos = protected
            direction = pivot["direction"]
            level = pivot["level"]
            close = row["close"]
            crossed = prev["close"] <= level < close if direction == "UP" else prev["close"] >= level > close
            if crossed:
                result.append({
                    "kind": "CHOCH_OBSERVED", "direction": direction, "prior_structure": bos["direction"],
                    "pivot": pivot, "prior_bos_open_broker_epoch": bos["break_open_broker_epoch"],
                    "break_open_broker_epoch": stamp,
                    "break_closed_by_broker_epoch": row["closed_by_broker_epoch"],
                    "close": close, "entry_authorized": False,
                })
                protected = None

        bos = events_by_bar.get(stamp)
        if bos is not None:
            opposite = "DOWN" if bos["direction"] == "UP" else "UP"
            pivot = latest.get(opposite)
            protected = (pivot, bos) if pivot is not None else None
        prev = row
    return result
