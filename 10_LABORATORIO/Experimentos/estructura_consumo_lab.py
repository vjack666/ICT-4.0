"""C3 candidate: distinguish structural consumption from a raw close-through."""

def confirmed_structure_consumption(rows, seconds, pivots, reopenings):
    """CHoCH marks a possible turn; a new swing pair and BOS confirm it."""
    recent = {"UP": [], "DOWN": []}
    trend = warning = anchor = None
    prev = None
    spent = set()
    breached = set()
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
        if opened in reopenings:
            # A gap consumes no swing. A later actual recross may still use it.
            for p in (up,down,anchor):
                if p is None or key(p) not in hits:
                    continue
                beyond = bar["open"] > p["level"] if p["direction"]=="UP" else bar["open"] < p["level"]
                if not beyond:
                    continue
                protected_jump = bool(anchor and key(p)==key(anchor))
                stage = "PROTECTED_REOPEN" if protected_jump else "ALREADY_BEYOND_AT_OPEN"
                events.append((closed,"REOPEN_JUMP",p,stage,None))
                hits.remove(key(p))
                if protected_jump:
                    # Suspend the old trend; force a fresh pair before a reversal BOS.
                    warning = (p["direction"],opened)
                    trend = anchor = None
        if opened-prev["open_broker_epoch"]!=seconds:
            # Do not treat a hole as evidence. Drop the operative state, not prior chart labels.
            trend = warning = anchor = None
            spent.update(hits)
        else:
            def chart_event(kind,p,stage,protected=None):
                events.append((closed,kind,p,stage,protected))
                spent.add(key(p))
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
                available = other and key(other) not in breached and key(other) not in hits and (other["level"]<close if direction=="UP" else other["level"]>close)
                fresh_pair = (not warning or (target is not None and available and
                    min(target["pivot_open_broker_epoch"],other["pivot_open_broker_epoch"])>=warning[1]))
                if target and key(target) in hits and fresh_pair and (available or trend):
                    if available and (anchor is None or other["pivot_open_broker_epoch"]>anchor["pivot_open_broker_epoch"]):
                        anchor=other
                    chart_event("BOS",target,"CONFIRMA_GIRO" if warning else "CONTINUACION",anchor)
                    trend,warning=direction,None
        breached.update(hits)
        prev=bar
    return events
