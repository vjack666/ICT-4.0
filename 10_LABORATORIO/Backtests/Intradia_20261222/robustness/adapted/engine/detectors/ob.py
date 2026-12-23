"""Order-block detector with closed follow-through (adapted for the harness).

Adapted from the expectations in
11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_c_detectors.py.ref
and from the ICT2 order-block source pattern used by the project. The upstream
repository does not ship ``engine/detectors/ob.py``, so this is a self-contained
adaptation: a candidate candle needs a body ratio >= min_body_ratio and a
following closed candle that breaks its extreme in the opposite direction.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from engine.market_object import MarketObject, ObjectState, ObjectType, Role


@dataclass(frozen=True)
class _Candle:
    index: int
    time: Any
    open: float
    high: float
    low: float
    close: float


def _as_candles(rows: Iterable[Mapping[str, Any]]) -> list[_Candle]:
    return [
        _Candle(
            i,
            r.get("time", r.get("timestamp")),
            float(r["open"]),
            float(r["high"]),
            float(r["low"]),
            float(r["close"]),
        )
        for i, r in enumerate(rows)
    ]


def _body_ratio(c: _Candle) -> float:
    rng = c.high - c.low
    if rng <= 0:
        return 0.0
    return abs(c.close - c.open) / rng


def detect_order_blocks(
    rows: Iterable[Mapping[str, Any]],
    timeframe: str = "H1",
    symbol: str = "",
    min_body_ratio: float = 0.2,
) -> list[MarketObject]:
    """Detect bullish/bearish order blocks confirmed by the next closed candle.

    Bullish OB: a bearish candidate candle with a meaningful body, followed by
    a bullish close above the candidate high. Bearish OB: the mirror.
    """
    candles = _as_candles(rows)
    out: list[MarketObject] = []
    for i in range(len(candles) - 1):
        cand, nxt = candles[i], candles[i + 1]
        if _body_ratio(cand) < min_body_ratio:
            continue
        if cand.close < cand.open and nxt.close > cand.high:
            direction, side = 1, "bullish"
        elif cand.close > cand.open and nxt.close < cand.low:
            direction, side = -1, "bearish"
        else:
            continue
        out.append(
            MarketObject(
                id=f"OB_{timeframe}_{i}_{'BULL' if direction > 0 else 'BEAR'}",
                symbol=symbol,
                type=ObjectType.ORDER_BLOCK,
                origin_tf=timeframe,
                role=Role.CONTEXT,
                direction=direction,
                zone_high=cand.high,
                zone_low=cand.low,
                creation_time=nxt.time,
                state=ObjectState.ACTIVE,
                bar_index=i + 1,
                bar_time=nxt.time,
                candidate_bar=i,
                candidate_time=cand.time,
                confirmation_bar=i + 1,
                confirmation_time=nxt.time,
                tradable_bar=i + 1,
                tradable_time=nxt.time,
                mitigation_level=cand.open,
                meta={"pattern": "OB_FOLLOWTHROUGH", "side": side, "body_ratio": _body_ratio(cand)},
            )
        )
    return out
