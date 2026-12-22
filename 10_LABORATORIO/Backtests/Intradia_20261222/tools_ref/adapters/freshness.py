"""Deterministic bar freshness / coverage classifier (pure part), ported for Fase 8.

PROVENANCE
  source : 03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref
  commit : 5808c02 (rama jarvis/intradia-rentabilidad-20261222)
  blob   : (ver PROVENANCE.md — se calcula al empaquetar)
  mode   : curated port of the PURE CLASSIFIER (no MT5, no CLI, no clock reading)
  deps   : stdlib only

What is ported: Bar, closed_frame, iso_utc, parse_cutoff, _weekday,
_weekend_block_start, _count_market_slots, _empty_cell and classify_series,
including the documented close rule ``closed = min(opened + period,
successor_open)`` and the FRESH / STALE_FEED / MARKET_CLOSED / PARTIAL_FEED /
ERROR / SYMBOL_MISSING statuses.

What is intentionally NOT ported: connect_mt5(), measure_broker_clock() and
main(). They need an MT5 terminal, credentials and a live clock; this package
is offline research (OBSERVE_ONLY_NO_ORDER) and must not open a connection.
build_report() is replaced by report_from_bars(), which applies the same
classification to an explicit rate list and records the cutoff/offset in the
same schema, so tests never touch a broker.

The contract that matters for the pilot: bars are MT5-timestamp-space opens,
the engine cutoff is cutoff + offset in "compensate" mode, every *_utc output
is mt5_epoch - offset, and a bar is usable only when it is closed at or before
the cutoff. Position zero is not special: it is only an ordering artefact and
is normalised without inventing a reason.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any, Mapping, Optional, Sequence

UTC = dt.timezone.utc

SCHEMA_VERSION = "1.0"

# MT5 bar durations in seconds (MT5 timestamp space).
TIMEFRAME_SECONDS = {
    "D1": 86400,
    "H4": 14400,
    "H1": 3600,
    "M15": 900,
    "M5": 300,
    "M1": 60,
}
TIMEFRAME_ORDER = ("D1", "H4", "H1", "M15", "M5", "M1")

STATUSES = (
    "FRESH",
    "STALE_FEED",
    "MARKET_CLOSED",
    "PARTIAL_FEED",
    "ERROR",
    "SYMBOL_MISSING",
)

INTERPRETATIONS = ("compensate", "raw")
WEEKEND_DAYS = (5, 6)  # Monday=0 .. Sunday=6


def iso_utc(epoch: Optional[int]) -> Optional[str]:
    """Render an epoch as a deterministic ISO-8601 UTC string."""
    if epoch is None:
        return None
    return dt.datetime.fromtimestamp(int(epoch), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_cutoff(value: str) -> int:
    """Accept an integer/float epoch or an ISO-8601 timestamp (real UTC)."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        pass
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return int(parsed.timestamp())


@dataclass(frozen=True)
class Bar:
    """One MT5 bar. ``time`` is the bar OPEN in MT5 timestamp space."""

    time: int
    open: float
    high: float
    low: float
    close: float
    tick_volume: int = 0
    spread: int = 0
    real_volume: int = 0


def _as_bar(row: Any) -> Bar:
    """Convert a mapping / Bar / structured row into a plain Bar."""
    if isinstance(row, Bar):
        return row
    if isinstance(row, Mapping):
        get = row.__getitem__
    else:
        get = row.__getitem__
    return Bar(
        time=int(get("time")),
        open=float(get("open")),
        high=float(get("high")),
        low=float(get("low")),
        close=float(get("close")),
        tick_volume=int(get("tick_volume")),
        spread=int(get("spread")),
        real_volume=int(get("real_volume")),
    )


def closed_frame(opened: int, period_seconds: int,
                 successor_open: Optional[int] = None) -> int:
    """Documented close rule (same as ict.closed_frame).

    ``closed = min(opened + period, successor_open)``.  With no successor the
    bar is assumed to have run its full period.
    """
    nominal = opened + period_seconds
    if successor_open is None:
        return nominal
    return min(nominal, int(successor_open))


def _weekday(epoch: int, weekend_days: Sequence[int]) -> bool:
    return dt.datetime.fromtimestamp(int(epoch), UTC).weekday() in set(weekend_days)


def _weekend_block_start(epoch: int, weekend_days: Sequence[int]) -> Optional[int]:
    """First 00:00 epoch of the contiguous weekend block containing ``epoch``."""
    days = set(weekend_days)
    day = dt.datetime.fromtimestamp(int(epoch), UTC).date()
    for back in range(7):
        candidate = day - dt.timedelta(days=back)
        if candidate.weekday() not in days:
            continue
        prev = candidate - dt.timedelta(days=1)
        if prev.weekday() in days:
            continue  # not the first day of the block
        midnight = dt.datetime(candidate.year, candidate.month, candidate.day,
                               tzinfo=UTC)
        return int(midnight.timestamp())
    return None


def _count_market_slots(lo: int, hi: int, period: int,
                        weekend_days: Sequence[int]) -> int:
    """Count period slot starts in [lo, hi] that fall on open-market days.

    Weekend days are excluded (a documented, configurable simplification: no
    public-holiday calendar is modelled).  ``period`` must divide 86400, which
    holds for every timeframe this module supports.
    """
    if hi < lo:
        return 0
    days = set(weekend_days)
    day_lo = lo // 86400
    day_hi = hi // 86400
    total = 0
    for day in range(day_lo, day_hi + 1):
        if dt.datetime.fromtimestamp(day * 86400, UTC).weekday() in days:
            continue
        day_start = day * 86400
        if period >= 86400:
            a, b = max(lo, day_start), min(hi, day_start + 86399)
            if a <= b:
                total += 1
            continue
        slots_per_day = 86400 // period
        first = max(0, -(-(max(lo, day_start) - day_start) // period))  # ceil
        last = min(slots_per_day - 1,
                   (min(hi, day_start + 86399) - day_start) // period)
        if last >= first:
            total += last - first + 1
    return total


def _empty_cell(symbol: str, timeframe: str, status: str, reason: str,
                *, period_seconds: Optional[int] = None,
                cutoff_epoch: Optional[int] = None,
                engine_cutoff_epoch: Optional[int] = None,
                offset_seconds: int = 0,
                interpretation: str = "compensate") -> dict:
    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "period_seconds": period_seconds,
        "bars_count": 0,
        "expected_bars_count": None,
        "missing_bars": None,
        "oldest_bar_open_utc": None,
        "oldest_bar_open_epoch": None,
        "last_bar_open_utc": None,
        "last_bar_open_epoch": None,
        "last_bar_close_utc": None,
        "last_bar_close_epoch": None,
        "expected_close_utc": None,
        "expected_close_epoch": None,
        "lag_periods": None,
        "freshness_status": status,
        "cutoff_epoch": cutoff_epoch,
        "engine_cutoff_epoch": engine_cutoff_epoch,
        "broker_clock_offset_seconds": offset_seconds,
        "clock_interpretation": interpretation,
        "reasons": [reason],
    }


def classify_series(
    bars: Sequence[Any],
    *,
    period_seconds: int,
    cutoff_epoch: int,
    broker_clock_offset_seconds: int = 0,
    interpretation: str = "compensate",
    weekend_days: Sequence[int] = WEEKEND_DAYS,
    symbol: str = "",
    timeframe: str = "",
    symbol_present: bool = True,
) -> dict:
    """Classify one (symbol, timeframe) bar series.

    ``cutoff_epoch`` is a REAL-UTC instant supplied by the caller.  Bars are
    MT5-timestamp-space opens.  In the default ``compensate`` interpretation
    the engine cutoff is ``cutoff_epoch + offset`` (MT5 space) and every
    ``*_utc`` output is ``mt5_epoch - offset`` (real UTC).  The ``raw``
    interpretation applies no offset; its ``*_utc`` values are MT5 clock
    values and are *not* real UTC (diagnostic mode only).
    """
    offset = int(broker_clock_offset_seconds)
    if interpretation not in INTERPRETATIONS:
        return _empty_cell(symbol, timeframe, "ERROR", "INVALID_INTERPRETATION",
                           period_seconds=period_seconds,
                           cutoff_epoch=cutoff_epoch,
                           engine_cutoff_epoch=None, offset_seconds=offset,
                           interpretation=interpretation)
    if not symbol_present:
        return _empty_cell(symbol, timeframe, "SYMBOL_MISSING", "SYMBOL_NOT_FOUND",
                           period_seconds=period_seconds,
                           cutoff_epoch=cutoff_epoch, offset_seconds=offset,
                           interpretation=interpretation)

    effective_offset = offset if interpretation == "compensate" else 0
    engine_cutoff = int(cutoff_epoch) + effective_offset

    def to_utc(mt5_epoch: int) -> int:
        return int(mt5_epoch) - effective_offset

    if period_seconds <= 0 or period_seconds > 86400 or 86400 % period_seconds != 0:
        return _empty_cell(symbol, timeframe, "ERROR", "INVALID_PERIOD",
                           period_seconds=period_seconds, cutoff_epoch=cutoff_epoch,
                           engine_cutoff_epoch=engine_cutoff,
                           offset_seconds=offset, interpretation=interpretation)

    reasons: list[str] = []
    try:
        parsed = [_as_bar(row) for row in bars]
    except Exception:
        return _empty_cell(symbol, timeframe, "ERROR", "INVALID_BAR_ROW",
                           period_seconds=period_seconds, cutoff_epoch=cutoff_epoch,
                           engine_cutoff_epoch=engine_cutoff,
                           offset_seconds=offset, interpretation=interpretation)

    if not parsed:
        return _empty_cell(symbol, timeframe, "ERROR", "NO_BARS_RETURNED",
                           period_seconds=period_seconds, cutoff_epoch=cutoff_epoch,
                           engine_cutoff_epoch=engine_cutoff,
                           offset_seconds=offset, interpretation=interpretation)

    # Detect ordering anomalies on the ORIGINAL feed order before sorting.
    if any(parsed[i].time > parsed[i + 1].time for i in range(len(parsed) - 1)):
        reasons.append("NON_MONOTONIC_ROWS_SORTED")
    ordered = sorted(parsed, key=lambda bar: bar.time)
    deduped: list[Bar] = []
    duplicate_found = False
    for bar in ordered:
        if deduped and deduped[-1].time == bar.time:
            duplicate_found = True
            continue
        deduped.append(bar)
    if duplicate_found:
        reasons.append("DUPLICATE_BAR_TIMES")
    opens = [bar.time for bar in deduped]

    frames: list[tuple[int, int]] = []
    for idx, bar in enumerate(deduped):
        successor = opens[idx + 1] if idx + 1 < len(opens) else None
        frames.append((bar.time, closed_frame(bar.time, period_seconds, successor)))

    selected = [(op, cl) for op, cl in frames if cl <= engine_cutoff]
    if len(selected) != len(frames):
        reasons.append("UNFORMED_BARS_EXCLUDED")
    if not selected:
        cell = _empty_cell(symbol, timeframe, "ERROR",
                           "NO_CLOSED_BARS_AT_OR_BEFORE_CUTOFF",
                           period_seconds=period_seconds, cutoff_epoch=cutoff_epoch,
                           engine_cutoff_epoch=engine_cutoff,
                           offset_seconds=offset, interpretation=interpretation)
        cell["reasons"] = reasons + cell["reasons"]
        cell["bars_count"] = len(selected)
        return cell

    oldest_open_mt5 = selected[0][0]
    last_open_mt5, last_close_mt5 = selected[-1]
    expected_close_mt5 = (engine_cutoff // period_seconds) * period_seconds

    expected_count = _count_market_slots(oldest_open_mt5, last_open_mt5,
                                         period_seconds, weekend_days)
    missing = max(0, expected_count - len(selected))
    if missing:
        reasons.append("MISSING_BARS:%d" % missing)

    if expected_close_mt5 > last_close_mt5:
        lag = _count_market_slots(last_close_mt5,
                                  expected_close_mt5 - period_seconds,
                                  period_seconds, weekend_days)
    else:
        lag = 0

    weekend_closed = False
    if _weekday(engine_cutoff, weekend_days):
        weekend_start = _weekend_block_start(engine_cutoff, weekend_days)
        if weekend_start is not None and last_close_mt5 == weekend_start:
            weekend_closed = True
            reasons.append("WEEKEND_NO_NEW_CLOSED_BARS")
        elif weekend_start is not None and last_close_mt5 < weekend_start:
            reasons.append("WEEKEND_BUT_FEED_STALE_BEFORE_WEEKEND")
        else:
            reasons.append("WEEKEND_BARS_PRESENT")

    if missing or "NON_MONOTONIC_ROWS_SORTED" in reasons or "DUPLICATE_BAR_TIMES" in reasons:
        status = "PARTIAL_FEED"
    elif weekend_closed:
        status = "MARKET_CLOSED"
    elif lag > 0:
        reasons.append("STALE_BY_%d_PERIODS" % lag)
        status = "STALE_FEED"
    else:
        status = "FRESH"

    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "period_seconds": int(period_seconds),
        "bars_count": len(selected),
        "expected_bars_count": expected_count,
        "missing_bars": missing,
        "oldest_bar_open_utc": iso_utc(to_utc(oldest_open_mt5)),
        "oldest_bar_open_epoch": to_utc(oldest_open_mt5),
        "last_bar_open_utc": iso_utc(to_utc(last_open_mt5)),
        "last_bar_open_epoch": to_utc(last_open_mt5),
        "last_bar_close_utc": iso_utc(to_utc(last_close_mt5)),
        "last_bar_close_epoch": to_utc(last_close_mt5),
        "expected_close_utc": iso_utc(to_utc(expected_close_mt5)),
        "expected_close_epoch": to_utc(expected_close_mt5),
        "lag_periods": lag,
        "freshness_status": status,
        "cutoff_epoch": int(cutoff_epoch),
        "engine_cutoff_epoch": engine_cutoff,
        "broker_clock_offset_seconds": offset,
        "clock_interpretation": interpretation,
        "reasons": reasons,
    }


def report_from_bars(
    symbol: str,
    timeframe: str,
    bars: Sequence[Any],
    *,
    cutoff_epoch: int,
    broker_clock_offset_seconds: int = 0,
    interpretation: str = "compensate",
    weekend_days: Sequence[int] = WEEKEND_DAYS,
    period_seconds: Optional[int] = None,
) -> dict:
    """Build one freshness cell from an explicit rate list (no MT5 involved).

    Equivalent to the per-timeframe cell that freshness.py.ref's build_report
    produces for a single (symbol, timeframe), including cutoff/echo fields.
    """
    period = int(period_seconds or TIMEFRAME_SECONDS[timeframe])
    return classify_series(
        bars,
        period_seconds=period,
        cutoff_epoch=cutoff_epoch,
        broker_clock_offset_seconds=broker_clock_offset_seconds,
        interpretation=interpretation,
        weekend_days=weekend_days,
        symbol=symbol,
        timeframe=timeframe,
        symbol_present=True,
    )