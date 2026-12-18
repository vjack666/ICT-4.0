"""Causal BOS/CHoCH promoted from lab D; frozen experiment stays unchanged."""

from bos_observacion import FRAMES, MODE, WINDOW, latest_choch, prior_captures, same_rows, structure, validate

PROFILE = "ICT4_STRUCTURE_D_OBSERVE_V1"
KINDS = {"BOS": "BOS_OBSERVED", "CHoCH": "CHOCH_OBSERVED"}


def confirmed_structure(rows, seconds, pivots):
    """CHoCH marks a possible turn; a new swing pair and BOS confirm it."""
    recent = {"UP": [], "DOWN": []}
    trend = warning = anchor = None
    prev = None
    spent = set()
    events = []
    pending = iter(pivots)
    point = next(pending, None)

    def key(p):
        return p["direction"], p["pivot_open_broker_epoch"]

    for bar in rows:
        opened, closed, close = (bar["open_broker_epoch"],bar["closed_by_broker_epoch"],bar["close"])
        while point is not None and point["confirmed_closed_by_broker_epoch"] <= opened:
            side = point["direction"]
            recent[side] = (recent[side] + [point])[-2:]
            point = next(pending, None)
        if prev is None:
            prev = bar
            continue
        up, down = (recent[s][-1] if recent[s] else None for s in ("UP","DOWN"))

        def cross(p):
            if p is None or key(p) in spent:
                return False
            level = p["level"]
            return prev["close"] <= level < close if p["direction"]=="UP" else prev["close"] >= level > close

        hits = {key(p) for p in (up,down,anchor) if cross(p)}
        if opened-prev["open_broker_epoch"]!=seconds:
            # Do not treat a hole as evidence. Drop the operative state, not prior chart labels.
            trend = warning = anchor = None
        else:
            def chart_event(kind,p,stage,protected=None):
                events.append((closed,kind,p,stage,protected))
            if anchor and key(anchor) in hits:
                chart_event("CHoCH",anchor,"AVISO_GIRO")
                warning = (anchor["direction"],opened)
                trend = anchor = None
            else:
                direction = warning[0] if warning else trend
                if direction is None and all(len(recent[s])==2 for s in recent):
                    h1,h2=(p["level"] for p in recent["UP"])
                    l1,l2=(p["level"] for p in recent["DOWN"])
                    direction="UP" if h1<h2 and l1<l2 else "DOWN" if h1>h2 and l1>l2 else None
                target,other=(up,down) if direction=="UP" else (down,up) if direction=="DOWN" else (None,None)
                available = other and key(other) not in spent and key(other) not in hits and (other["level"]<close if direction=="UP" else other["level"]>close)
                fresh_pair = (not warning or (target is not None and available and
                    min(target["pivot_open_broker_epoch"],other["pivot_open_broker_epoch"])>=warning[1]))
                if target and key(target) in hits and fresh_pair and (available or trend):
                    if available and (anchor is None or other["pivot_open_broker_epoch"]>anchor["pivot_open_broker_epoch"]):
                        anchor=other
                    chart_event("BOS",target,"CONFIRMA_GIRO" if warning else "CONTINUACION",anchor)
                    trend,warning=direction,None
        spent.update(hits)
        prev=bar
    return events


def active_frame(rows, seconds):
    pivots = structure(rows, seconds)["pivots"]
    by_close = {row["closed_by_broker_epoch"]: row for row in rows}
    part = {"pivots": pivots, "breaks": [], "choch": []}
    for closed, kind, pivot, stage, protected in confirmed_structure(rows, seconds, pivots):
        bar = by_close[closed]
        event = {
            "kind": KINDS[kind], "stage": stage, "direction": pivot["direction"],
            "pivot": pivot, "protected": protected,
            "break_open_broker_epoch": bar["open_broker_epoch"],
            "break_closed_by_broker_epoch": closed, "close": bar["close"],
            "entry_authorized": False,
        }
        part["choch" if kind == "CHoCH" else "breaks"].append(event)
    return part


def analyze_structure(capture, root=None):
    capture = validate(capture)
    frames = {frame: active_frame(capture["frames"][frame]["rows"], seconds)
              for frame, seconds in FRAMES.items()}
    result = {
        "schema": "ict4.active_structure/1", "profile": PROFILE,
        "capture_id": capture["capture_id"], "cutoff_utc_epoch": capture["cutoff_utc_epoch"],
        "row_sha256": same_rows(capture), "mode": MODE, "entry_authorized": False,
        "parameters": {"pivot_left": WINDOW, "pivot_right": WINDOW, "filter_atr": False},
        "frames": frames,
    }
    result["last_choch"] = latest_choch(
        capture, result, () if root is None else prior_captures(root), analyze_structure,
    )
    return result


def visible_events(frame):
    """Last eight observed events in the plotted candles; CHoCH reference is separate."""
    return sorted(frame["breaks"] + frame["choch"], key=lambda event: event["break_open_broker_epoch"])[-8:]


def event_signature(event):
    return (
        "CHoCH" if event["kind"] == "CHOCH_OBSERVED" else "BOS",
        event["pivot"]["pivot_open_broker_epoch"], event["break_open_broker_epoch"],
        float(event["pivot"]["level"]), float(event["close"]), event["direction"], event["stage"],
    )
