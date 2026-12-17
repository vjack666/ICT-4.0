"""Laboratory D: one causal structure and a separate FVG mitigation trace."""
from __future__ import annotations

KINDS = {"BOS":"BOS_OBSERVED","CHoCH":"CHOCH_OBSERVED"}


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


class RangeTouches:
    """First later OHLC range containing a level; never counts an over-gap as a touch."""
    def __init__(self, rows):
        self.size=1 << (len(rows)-1).bit_length()
        n=self.size
        self.lo=[float("inf")]*(2*n)
        self.hi=[float("-inf")]*(2*n)
        for i,bar in enumerate(rows,n):
            self.lo[i]=bar["low"]
            self.hi[i]=bar["high"]
        for i in range(n-1,0,-1):
            self.lo[i]=min(self.lo[2*i],self.lo[2*i+1])
            self.hi[i]=max(self.hi[2*i],self.hi[2*i+1])

    def first(self, start, price):
        stack=[(1,0,self.size)]
        while stack:
            node,left,right=stack.pop()
            if right<=start or not self.lo[node]<=price<=self.hi[node]:
                continue
            if right-left==1:
                return left
            mid=(left+right)//2
            stack.extend(((node*2+1,mid,right),(node*2,left,mid)))
        return None


def mitigation(touches, born, zone, invalid):
    near,far=(zone["high"],zone["low"]) if zone["direction"]=="BULLISH" else (zone["low"],zone["high"])
    mid=(near+far)/2
    values=[touches.first(born+1,price) for price in (near,mid,far)]
    # Touching a deeper part is itself evidence of contact, even when the near edge was skipped.
    values=[min((v for v in values[i:] if v is not None and (invalid is None or v<=invalid)),default=None)
            for i in range(3)]
    return dict(zip(("touched","half","filled"),values))
