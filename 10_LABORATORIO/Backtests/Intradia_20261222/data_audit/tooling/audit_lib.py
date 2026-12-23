"""
Data-audit primitives for the EUR/USD M15 intraday pilot.

Pure functions only: no MT5 connection, no network, no orders, no P&L, no
gap filling.  The module adapts the project's .ref references and records the
adaptation in docstring/PROVENANCE.md.

Provenance (source .ref SHA-256):
- 03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref
  9c1aa883afa098f7723e66c8adf27c571460abab5916eb19e4abdcb50e8d04ac
  -> closed_frame(), expected-slot counting, weekend handling, pure classifier shape.
- 03_DATOS_MERCADO/Recoleccion/Fuentes_ICT3/mt5_feed.py.ref
  adf0c422fce24a1eb049298d861fee6eb6c239a2cc381b3b3d5a829831766d9f
  -> bar-open/close semantics and closed_signature idea.
- 03_DATOS_MERCADO/Calendarios/Fuentes_ICT3/session_schedule.py.ref
  828cfb62b536eb2f5008b43f7a5b714712347a5d0b592c63a23f5ec7856f2d69
  -> session windows and IANA timezone conversion.
- 03_DATOS_MERCADO/Proveedores/Fuentes_ICT3/provider_routing.py.ref
  0ba545d0aef13f66c3517462399c225c4f47ccae5fd55508a5fca84126267c05
  -> explicit provider/route identity for provenance checks.
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_dst_conversion.py.ref
  57ec5ebc34d49c5038c3cc2b583add5bf397afa911ed5efb1d82d85c70198b18
  -> winter/summer/DST test invariants.
- 10_LABORATORIO/Experimentos/Intradia/sesiones_civiles.py
  a53229f46cbc7462e64e5ce3aa0ac951d96aa9ac754bc1cba5935b94d3e66ca9
  -> strict civil cutoff and London context grid.

Changes for this audit:
- Snapshot rows use broker epochs and fields open_broker_epoch /
  closed_by_broker_epoch instead of MT5 time / tick_volume / spread.
- All functions are pure and deterministic; no MT5 adapter is imported.
- Gap geometry is computed directly from the open-epoch grid.  No .ref defines
  a historical gap inventory or a bid/ask/commission certificate; those are
  reported as blockers, not invented.
"""
from __future__ import annotations

import datetime as dt
import json
from bisect import bisect_left
from typing import Any, Iterable, Optional, Sequence

UTC = dt.timezone.utc
FRAME_SECONDS = {"D1": 86400, "H4": 14400, "H1": 3600, "M15": 900}
PERIOD = 900
TZDATA_VERSION = "2026.6"


def iso_utc(epoch: Optional[int]) -> Optional[str]:
    if epoch is None:
        return None
    return dt.datetime.fromtimestamp(int(epoch), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def closed_frame(opened: int, period_seconds: int,
                 successor_open: Optional[int] = None) -> int:
    """Documented close rule: min(opened + period, successor_open).

    Adapted from freshness.py.ref / mt5_feed.py.ref.  With no successor the
    bar is assumed to run its full period.  This function only labels a bar;
    it does not infer missing bars.
    """
    nominal = int(opened) + int(period_seconds)
    if successor_open is None:
        return nominal
    return min(nominal, int(successor_open))


def _contiguous_groups(missing: Sequence[int], period: int) -> list[tuple[int, int]]:
    groups: list[tuple[int, int]] = []
    if not missing:
        return groups
    start = prev = int(missing[0])
    for value in missing[1:]:
        value = int(value)
        if value == prev + period:
            prev = value
        else:
            groups.append((start, prev))
            start = prev = value
    groups.append((start, prev))
    return groups


def frame_geometry(rows: Sequence[dict], period_seconds: int) -> dict:
    """Counts, grid, duplicates and contiguous gap groups for one frame.

    ``rows`` are expected in ascending open-epoch order.  The function never
    inserts bars.  Missing slots are the difference between the observed open
    grid and the full nominal grid; they include market closures/holidays and
    any intraday holes.  Classification is separate and geometric.
    """
    if not rows:
        return {
            "rows": 0, "unique_open_epochs": 0, "duplicates_open_epoch": 0,
            "monotonic_non_decreasing": True, "first_open_broker_epoch": None,
            "last_open_broker_epoch": None, "last_closed_broker_epoch": None,
            "expected_slots": 0, "missing_slots": 0, "gap_groups": [],
        }
    opens = [int(r["open_broker_epoch"]) for r in rows]
    unique = sorted(set(opens))
    duplicates = len(opens) - len(unique)
    monotonic = all(opens[i] <= opens[i + 1] for i in range(len(opens) - 1))
    first, last = min(opens), max(opens)
    expected = (last - first) // period_seconds + 1
    opset = set(unique)
    missing = [x for x in range(first, last + 1, period_seconds) if x not in opset]
    groups = _contiguous_groups(missing, period_seconds)
    gap_groups = []
    for start, end in groups:
        gap_groups.append({
            "start_broker_epoch": start,
            "end_broker_epoch": end,
            "missing_bars": (end - start) // period_seconds + 1,
            "duration_hours": round(((end - start) // period_seconds + 1) * period_seconds / 3600, 6),
            "start_utc": iso_utc(start),
            "end_utc": iso_utc(end + period_seconds),
        })
    return {
        "rows": len(rows),
        "unique_open_epochs": len(unique),
        "duplicates_open_epoch": duplicates,
        "monotonic_non_decreasing": monotonic,
        "first_open_broker_epoch": first,
        "last_open_broker_epoch": last,
        "last_closed_broker_epoch": int(rows[-1]["closed_by_broker_epoch"]),
        "expected_slots": expected,
        "missing_slots": len(missing),
        "gap_groups": len(gap_groups),
        "gap_group_list": gap_groups,
    }


def classify_gap(start_broker: int, end_broker: int, period_seconds: int = PERIOD) -> dict:
    """Geometric gap classification from broker epochs.

    Labels:
    - WEEKEND_48H / WEEKEND_DST_49H / WEEKEND_OTHER_73H: a Saturday/Sunday is
      inside the closure.
    - HOLIDAY_SINGLE_DAY_24H: a 24h closure on one calendar day (no Saturday).
    - INTRADAY_HOLE: same-calendar-day closure of 15min to 7h.
    - CROSS_DAY_NO_WEEKEND: a multi-day closure without Saturday/Sunday
      (the 26h New Year boundary in this capture).

    This is geometry plus weekday, not an accredited market calendar.  The
    caller must keep calendar_evidence=NONE / NOT_CERTIFIED.
    """
    start_utc = dt.datetime.fromtimestamp(int(start_broker), UTC)
    end_utc = dt.datetime.fromtimestamp(int(end_broker) + period_seconds, UTC)
    bars = (int(end_broker) - int(start_broker)) // period_seconds + 1
    hours = round(bars * period_seconds / 3600, 6)
    days = []
    day = start_utc.date()
    end_day = end_utc.date()
    while day <= end_day:
        days.append(day.weekday())
        day += dt.timedelta(days=1)
    has_sat = 5 in days
    has_sun = 6 in days
    if has_sat or has_sun:
        if bars == 192:
            label = "WEEKEND_48H"
        elif bars == 196:
            label = "WEEKEND_DST_49H"
        else:
            label = "WEEKEND_OTHER_73H"
    elif start_utc.date() == end_utc.date():
        label = "INTRADAY_HOLE"
    elif bars == 96:
        label = "HOLIDAY_SINGLE_DAY_24H"
    else:
        label = "CROSS_DAY_NO_WEEKEND"
    return {
        "start_broker_epoch": int(start_broker),
        "end_broker_epoch": int(end_broker),
        "missing_bars": bars,
        "duration_hours": hours,
        "start_utc": iso_utc(start_broker),
        "end_utc": iso_utc(end_broker + period_seconds),
        "has_saturday": has_sat,
        "has_sunday": has_sun,
        "classification": label,
        "calendar_evidence": "NONE",
        "calendar_status": "NOT_CERTIFIED",
    }


def gap_rows(rows: Sequence[dict], period_seconds: int = PERIOD) -> list[dict]:
    """Build the 166-row gap inventory for the main EURUSD M15 frame.

    Each row is the closure between the preceding bar and the following bar.
    The preceding bar's closed_by_broker_epoch normally equals the following
    bar's open; across a closure it is the only label that spans the gap.
    """
    geom = frame_geometry(rows, period_seconds)
    opens = {int(r["open_broker_epoch"]): r for r in rows}
    ordered = sorted(opens)
    out = []
    for i, group in enumerate(geom["gap_group_list"], start=1):
        start = group["start_broker_epoch"]
        end = group["end_broker_epoch"]
        following = opens.get(end + period_seconds)
        preceding = opens.get(start - period_seconds)
        cls = classify_gap(start, end, period_seconds)
        label_anomaly = bool(
            preceding is not None
            and int(preceding["closed_by_broker_epoch"]) != int(preceding["open_broker_epoch"]) + period_seconds
        )
        follows_label = bool(
            preceding is not None and following is not None
            and int(preceding["closed_by_broker_epoch"]) == int(following["open_broker_epoch"])
        )
        out.append({
            "gap_id": f"G{i:03d}",
            "frame": "M15",
            "preceding_bar_open_broker_epoch": int(preceding["open_broker_epoch"]) if preceding else None,
            "following_bar_open_broker_epoch": int(following["open_broker_epoch"]) if following else None,
            "gap_start_broker_epoch": start,
            "gap_end_broker_epoch": end,
            "gap_start_utc": cls["start_utc"],
            "gap_end_utc": cls["end_utc"],
            "missing_bars": cls["missing_bars"],
            "duration_hours": cls["duration_hours"],
            "has_saturday": cls["has_saturday"],
            "has_sunday": cls["has_sunday"],
            "classification": cls["classification"],
            "calendar_evidence": cls["calendar_evidence"],
            "calendar_status": cls["calendar_status"],
            "preceding_bar_closed_equals_following_open": follows_label,
            "preceding_bar_closed_label_anomaly": label_anomaly,
            "notes": "Geometric closure; not filled; not a certified market close.",
        })
    return out


def resample_check(higher_rows: Sequence[dict], m15_rows: Sequence[dict],
                   period_seconds: int) -> dict:
    """Verify a higher timeframe is an exact OHLC resample of M15.

    For every higher row, the M15 members with open in [open, open+period)
    must reproduce open/high/low/close exactly.  Returns counts and the first
    mismatches.  This is a pure integrity check, not a performance check.
    """
    index = {int(r["open_broker_epoch"]): r for r in m15_rows}
    sorted_opens = sorted(index)
    mismatches = []
    checked = 0
    for row in higher_rows:
        start = int(row["open_broker_epoch"])
        end = start + int(period_seconds)
        lo = bisect_left(sorted_opens, start)
        hi = bisect_left(sorted_opens, end)
        members = [index[o] for o in sorted_opens[lo:hi]]
        if not members:
            mismatches.append({"open_broker_epoch": start, "reason": "NO_M15_MEMBERS"})
            continue
        checked += 1
        expected = (
            members[0]["open"],
            max(m["high"] for m in members),
            min(m["low"] for m in members),
            members[-1]["close"],
        )
        actual = (row["open"], row["high"], row["low"], row["close"])
        if actual != expected:
            mismatches.append({
                "open_broker_epoch": start,
                "actual": actual,
                "expected": expected,
                "members": len(members),
            })
    return {
        "timeframe_rows": len(higher_rows),
        "checked": checked,
        "mismatches": len(mismatches),
        "first_mismatches": mismatches[:10],
    }


def price_precision(rows: Sequence[dict]) -> dict:
    """Count 5-decimal economic values and float-repr artifacts.

    JSON floats such as 1.1040000000000001 are binary artifacts; the audit
    reports them separately from values that truly exceed 0.00001 precision.
    Zero-range bars are reported separately as valid flat quotes, not errors.
    """
    decimal_histogram: dict[int, int] = {}
    changed = 0
    beyond_tolerance = 0
    max_diff = 0.0
    examples: list[dict] = []
    zero_range: list[dict] = []
    for row in rows:
        if row["high"] == row["low"]:
            zero_range.append({
                "open_broker_epoch": int(row["open_broker_epoch"]),
                "open": row["open"], "high": row["high"], "low": row["low"], "close": row["close"],
            })
        for field in ("open", "high", "low", "close"):
            value = row[field]
            text = repr(value)
            decimals = len(text.split(".")[1]) if "." in text else 0
            decimal_histogram[decimals] = decimal_histogram.get(decimals, 0) + 1
            if round(value, 5) != value:
                changed += 1
                diff = abs(value - round(value, 5))
                max_diff = max(max_diff, diff)
                if diff > 1e-12:
                    beyond_tolerance += 1
                if len(examples) < 10:
                    examples.append({
                        "open_broker_epoch": int(row["open_broker_epoch"]),
                        "field": field, "value": value, "repr": text,
                        "rounded_5": round(value, 5),
                    })
    return {
        "rows": len(rows),
        "price_values": len(rows) * 4,
        "values_differ_from_round_5": changed,
        "values_differ_beyond_1e_12": beyond_tolerance,
        "max_abs_diff_from_round_5": max_diff,
        "decimal_place_histogram": dict(sorted(decimal_histogram.items())),
        "zero_range_bars": len(zero_range),
        "zero_range_examples": zero_range[:10],
        "examples_differ_from_round_5": examples,
    }


def civil_cutoff(session: str, market_date: dt.date, local_cut: dt.time,
                 tzdata_version: str = TZDATA_VERSION) -> dict:
    """Strict civil-to-UTC conversion for Europe/London or America/New_York.

    Adapted from sesiones_civiles.py and session_schedule.py.ref.  Ambiguous
    (fall-back) or nonexistent (spring-forward) wall times raise ValueError;
    the caller must not guess a fold.
    """
    zones = {"LONDRES": "Europe/London", "NUEVA_YORK": "America/New_York"}
    if session not in zones:
        raise ValueError("session must be LONDRES or NUEVA_YORK")
    if local_cut.tzinfo is not None:
        raise ValueError("local_cut must be a naive wall time")
    zone = dt.timezone.utc  # placeholder to keep linters quiet; replaced below
    from zoneinfo import ZoneInfo
    zone = ZoneInfo(zones[session])
    wall = dt.datetime.combine(market_date, local_cut)
    candidates: dict[dt.datetime, dt.datetime] = {}
    for fold in (0, 1):
        moment = wall.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if moment.astimezone(zone).replace(tzinfo=None) == wall:
            candidates[moment] = moment.astimezone(zone)
    if len(candidates) != 1:
        raise ValueError("ambiguous or nonexistent local time at a DST transition")
    utc, market = next(iter(candidates.items()))
    return {
        "session": session,
        "market_date": market_date.isoformat(),
        "local_cut": local_cut.isoformat(),
        "utc": utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "guayaquil": utc.astimezone(dt.timezone(dt.timedelta(hours=-5))).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "utcoffset_seconds": int(market.utcoffset().total_seconds()),
        "tzname": utc.astimezone(zone).tzname(),
        "tzdata_version": tzdata_version,
        "source": "CIVIL_CLOCK_NO_BROKER_CALENDAR",
    }


def london_context_grid(day: dt.date) -> list[str]:
    """London 08:00 to New York 08:00 close grid, adapted from sesiones_civiles.py.

    Returns UTC ISO timestamps of the M15 closes.  This is a civil-session
    grid only; it is not evidence that a broker candle exists.
    """
    start = dt.datetime.fromisoformat(civil_cutoff("LONDRES", day, dt.time(8, 0))["utc"].replace("Z", "+00:00"))
    end = dt.datetime.fromisoformat(civil_cutoff("NUEVA_YORK", day, dt.time(8, 0))["utc"].replace("Z", "+00:00"))
    count, remainder = divmod(int((end - start).total_seconds()), PERIOD)
    if remainder or count <= 0:
        raise ValueError("civil boundaries do not define an exact M15 grid")
    return [(start + dt.timedelta(minutes=15 * n)).strftime("%Y-%m-%dT%H:%M:%SZ") for n in range(1, count + 1)]


def provider_identity(record: dict) -> bool:
    """Explicit provider/route identity check, adapted from provider_routing.py.ref."""
    return (
        record.get("provider") == "MetaTrader5"
        and record.get("broker") == "ForexClub"
        and record.get("server") == "ForexClub-MT5 Demo Server"
        and record.get("account_mode") == "DEMO"
        and record.get("mode") == "OBSERVE_ONLY_NO_ORDER"
        and record.get("entry_authorized") is False
    )
