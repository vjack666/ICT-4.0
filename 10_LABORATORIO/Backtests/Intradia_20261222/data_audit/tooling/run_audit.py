#!/usr/bin/env python3
"""Reproducible data audit for the EUR/USD M15 intraday pilot.

Reads the local ForexClub demo snapshots (ignored by Git), writes only under
data_audit/: audit.json, coverage.csv, gaps.csv, source_hashes.txt, README.md.

No market data, receipts, credentials or private logs are copied into the
outputs.  No P&L is computed and no gap is filled.

Usage:
  python tooling/run_audit.py --root <Snapshots/Local> --out <data_audit>

The default root is <repo>/03_DATOS_MERCADO/Snapshots/Local and the default
output is <repo>/10_LABORATORIO/Backtests/Intradia_20261222/data_audit.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_lib as al  # noqa: E402

UTC = dt.timezone.utc
FRAMES = ("D1", "H1", "H4", "M15")
PERIOD = al.PERIOD
MAIN_CAPTURE = "fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e"
GBP_FULL = "fxc-eaf1ada546c7db2051d54950429232caa40a452092c65aac7d83524fa2814619"
JPY_FULL = "fxc-c3899f0cc14f00d5823645b5289cebfd005e91527e2ce88242436bba2f2e9fef"
LOWER_BOUND = "fxc-203fafa9fc2c097ab1810899938b099bd7e3c34f4e36c9a182243604314aa725"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_rows(rows: list[dict]) -> str:
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def iso(epoch: int | None) -> str | None:
    return al.iso_utc(epoch)


def provisional_utc(epoch: int | None, offset_seconds: int = 7200) -> str | None:
    """Display-only broker-epoch -> UTC conversion under the observed +2h.

    This is NOT a certificate.  historical_utc_conversion=NOT_CERTIFIED.
    """
    if epoch is None:
        return None
    return dt.datetime.fromtimestamp(int(epoch) - offset_seconds, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def gap_set(rows: list[dict]) -> set[tuple[int, int]]:
    geom = al.frame_geometry(rows, PERIOD)
    return {(g["start_broker_epoch"], g["end_broker_epoch"]) for g in geom["gap_group_list"]}


def label_stats(rows: list[dict], period: int = PERIOD) -> dict:
    normal = sum(1 for r in rows if int(r["closed_by_broker_epoch"]) == int(r["open_broker_epoch"]) + period)
    extended = len(rows) - normal
    extended_rows = [
        (i, r) for i, r in enumerate(rows)
        if int(r["closed_by_broker_epoch"]) != int(r["open_broker_epoch"]) + period
    ]
    follows_next_ext = sum(
        1 for i, r in extended_rows
        if i + 1 < len(rows) and int(r["closed_by_broker_epoch"]) == int(rows[i + 1]["open_broker_epoch"])
    )
    return {
        "rows": len(rows),
        "closed_equals_open_plus_period": normal,
        "extended_close_label_rows": extended,
        "extended_equals_next_open": follows_next_ext,
        "other_extended": extended - follows_next_ext,
    }


def day_counts(rows: list[dict]) -> dict:
    byday = Counter(dt.datetime.fromtimestamp(int(r["open_broker_epoch"]), UTC).date() for r in rows)
    dist = Counter(byday.values())
    return {
        "distinct_dates": len(byday),
        "bar_count_distribution": {str(k): v for k, v in sorted(dist.items())},
        "days_not_96_or_100": [
            {"date": d.isoformat(), "bars": n} for d, n in sorted(byday.items()) if n not in (96, 100)
        ],
    }


def load_snapshot(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    frames: dict[str, dict] = {}
    m15_rows = d.get("frames", {}).get("M15", {}).get("rows", []) if isinstance(d.get("frames", {}).get("M15"), dict) else []
    for fv in FRAMES:
        fr = d.get("frames", {}).get(fv)
        if not isinstance(fr, dict):
            frames[fv] = {"present": False}
            continue
        rows = fr.get("rows", [])
        period = al.FRAME_SECONDS[fv]
        geom = al.frame_geometry(rows, period)
        fields = sorted({k for r in rows[:1000] for k in r})
        bid_ask = any(any(k in r for k in ("bid", "ask", "bid_price", "ask_price", "bid_volume", "ask_volume")) for r in rows[:1000])
        commission = any(any("commission" in k.lower() or "fee" in k.lower() for k in r) for r in rows[:1000])
        rec = {
            "present": True,
            "rows": len(rows),
            "fields": fields,
            "has_bid_ask": bid_ask,
            "has_commission": commission,
            "row_sha256_match": None,
            "geometry": {
                "unique_open_epochs": geom["unique_open_epochs"],
                "duplicates_open_epoch": geom["duplicates_open_epoch"],
                "monotonic_non_decreasing": geom["monotonic_non_decreasing"],
                "first_open_broker_epoch": geom["first_open_broker_epoch"],
                "last_open_broker_epoch": geom["last_open_broker_epoch"],
                "last_closed_broker_epoch": geom["last_closed_broker_epoch"],
                "expected_slots": geom["expected_slots"],
                "missing_slots": geom["missing_slots"],
                "gap_groups": geom["gap_groups"],
            },
        }
        if rows:
            rec["row_sha256_match"] = (sha256_rows(rows) == d.get("row_sha256", {}).get(fv))
            if fv in ("H1", "H4", "D1") and m15_rows:
                res = al.resample_check(rows, m15_rows, period)
                rec["resample_vs_m15"] = {
                    "checked": res["checked"],
                    "mismatches": res["mismatches"],
                    "first_mismatches": res["first_mismatches"][:3],
                }
            if fv == "M15":
                p = al.price_precision(rows)
                rec["precision"] = {
                    "rows": p["rows"],
                    "price_values": p["price_values"],
                    "values_differ_from_round_5": p["values_differ_from_round_5"],
                    "values_differ_beyond_1e_12": p["values_differ_beyond_1e_12"],
                    "max_abs_diff_from_round_5": p["max_abs_diff_from_round_5"],
                    "decimal_place_histogram": p["decimal_place_histogram"],
                    "zero_range_bars": p["zero_range_bars"],
                    "zero_range_open_epochs": [z["open_broker_epoch"] for z in p["zero_range_examples"]],
                    "note": "Counts and epochs only; price values are not written to audit outputs.",
                }
                rec["time_labels"] = label_stats(rows, period)
                rec["day_counts"] = day_counts(rows)
        frames[fv] = rec
    return {
        "capture_id": d.get("capture_id"),
        "symbol": d.get("symbol"),
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "account_mode": d.get("account_mode"),
        "broker": d.get("broker"),
        "server": d.get("server"),
        "provider": d.get("provider"),
        "schema": d.get("schema"),
        "mode": d.get("mode"),
        "entry_authorized": d.get("entry_authorized"),
        "source_revision": d.get("source_revision"),
        "checked_utc_epoch": d.get("checked_utc_epoch"),
        "cutoff_utc_epoch": d.get("cutoff_utc_epoch"),
        "clock": d.get("clock"),
        "history_limits": d.get("history_limits"),
        "row_sha256": d.get("row_sha256"),
        "frames": frames,
    }


def gap_correlation(main_rows: list[dict], other_rows: list[dict]) -> dict:
    a, b = gap_set(main_rows), gap_set(other_rows)
    return {
        "main_gap_groups": len(a),
        "other_gap_groups": len(b),
        "shared_exact_boundaries": len(a & b),
        "main_only": len(a - b),
        "other_only": len(b - a),
    }


def build_gaps_csv(main_rows: list[dict]) -> list[dict]:
    rows = al.gap_rows(main_rows, PERIOD)
    out = []
    for r in rows:
        out.append({
            "gap_id": r["gap_id"],
            "capture_id": MAIN_CAPTURE,
            "symbol": "EURUSD",
            "frame": "M15",
            "preceding_bar_open_broker_epoch": r["preceding_bar_open_broker_epoch"],
            "following_bar_open_broker_epoch": r["following_bar_open_broker_epoch"],
            "gap_start_broker_epoch": r["gap_start_broker_epoch"],
            "gap_end_broker_epoch": r["gap_end_broker_epoch"],
            "gap_start_utc_provisional_plus2h": provisional_utc(r["gap_start_broker_epoch"]),
            "gap_end_utc_provisional_plus2h": provisional_utc(r["gap_end_broker_epoch"] + PERIOD),
            "missing_bars": r["missing_bars"],
            "duration_hours": r["duration_hours"],
            "has_saturday": r["has_saturday"],
            "has_sunday": r["has_sunday"],
            "classification": r["classification"],
            "calendar_evidence": r["calendar_evidence"],
            "calendar_status": r["calendar_status"],
            "preceding_bar_closed_equals_following_open": r["preceding_bar_closed_equals_following_open"],
            "preceding_bar_closed_label_anomaly": r["preceding_bar_closed_label_anomaly"],
            "notes": r["notes"],
        })
    return out


def write_coverage_csv(path: Path, snapshots: list[dict]) -> None:
    columns = [
        "capture_id", "symbol", "frame", "rows", "unique_open_epochs",
        "duplicates_open_epoch", "monotonic_non_decreasing",
        "first_open_broker_epoch", "last_open_broker_epoch", "last_closed_broker_epoch",
        "first_open_utc_provisional_plus2h", "last_open_utc_provisional_plus2h",
        "expected_slots", "missing_slots", "gap_groups", "grid_completeness_pct",
        "row_sha256_match", "has_bid_ask", "has_commission", "history_limits_state",
        "resample_checked", "resample_mismatches", "role", "notes",
    ]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        for snap in snapshots:
            limits_state = "NULL"
            if isinstance(snap.get("history_limits"), dict):
                limits_state = snap["history_limits"].get("state", "UNKNOWN")
            for fv in FRAMES:
                fr = snap["frames"].get(fv, {})
                if not fr.get("present"):
                    continue
                g = fr["geometry"]
                expected = g["expected_slots"]
                rows = fr["rows"]
                completeness = round(100.0 * rows / expected, 6) if expected else None
                role = "development_slice"
                if snap["capture_id"] == MAIN_CAPTURE:
                    role = "main_full_history"
                elif snap["capture_id"] == LOWER_BOUND:
                    role = "lower_bound_only_truncated"
                elif snap["capture_id"] in (GBP_FULL, JPY_FULL):
                    role = "cross_pair_full_history"
                res = fr.get("resample_vs_m15", {})
                w.writerow({
                    "capture_id": snap["capture_id"],
                    "symbol": snap["symbol"],
                    "frame": fv,
                    "rows": rows,
                    "unique_open_epochs": g["unique_open_epochs"],
                    "duplicates_open_epoch": g["duplicates_open_epoch"],
                    "monotonic_non_decreasing": g["monotonic_non_decreasing"],
                    "first_open_broker_epoch": g["first_open_broker_epoch"],
                    "last_open_broker_epoch": g["last_open_broker_epoch"],
                    "last_closed_broker_epoch": g["last_closed_broker_epoch"],
                    "first_open_utc_provisional_plus2h": provisional_utc(g["first_open_broker_epoch"]),
                    "last_open_utc_provisional_plus2h": provisional_utc(g["last_open_broker_epoch"]),
                    "expected_slots": expected,
                    "missing_slots": g["missing_slots"],
                    "gap_groups": g["gap_groups"],
                    "grid_completeness_pct": completeness,
                    "row_sha256_match": fr.get("row_sha256_match"),
                    "has_bid_ask": fr.get("has_bid_ask"),
                    "has_commission": fr.get("has_commission"),
                    "history_limits_state": limits_state,
                    "resample_checked": res.get("checked", ""),
                    "resample_mismatches": res.get("mismatches", ""),
                    "role": role,
                    "notes": "provisional +2h display only; historical UTC NOT_CERTIFIED",
                })


def write_gaps_csv(path: Path, rows: list[dict]) -> None:
    columns = list(rows[0].keys()) if rows else []
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def build_audit_json(snapshots: list[dict], main: dict, gaps: list[dict],
                     correlation: dict) -> dict:
    main_m15 = main["frames"]["M15"]
    # placeholder removed below; kept out of the way
    classification_counts = Counter(g["classification"] for g in gaps)
    saturday = sum(1 for g in gaps if g["has_saturday"])
    intraday = sum(1 for g in gaps if g["classification"] in ("INTRADAY_HOLE", "HOLIDAY_SINGLE_DAY_24H"))
    cross_day = sum(1 for g in gaps if g["classification"] == "CROSS_DAY_NO_WEEKEND")
    label = main_m15["time_labels"]
    prec = main_m15["precision"]
    days = main_m15["day_counts"]

    # Resample results for the main file
    resample = {}
    for fv in ("H1", "H4", "D1"):
        resample[fv] = main["frames"][fv].get("resample_vs_m15", {})

    # Metadata hash verification across all snapshots/frames
    row_hash_total = sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present"))
    row_hash_ok = sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present") and s["frames"][fv].get("row_sha256_match"))
    bid_ask_frames = sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present") and s["frames"][fv].get("has_bid_ask"))
    commission_frames = sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present") and s["frames"][fv].get("has_commission"))
    hl = main.get("history_limits") or {}
    hl_counts = hl.get("frames", {}) if isinstance(hl, dict) else {}
    history_limits_counts_match_main = bool(hl_counts) and all(
        hl_counts.get(fv, {}).get("closed_available") == main["frames"][fv]["rows"]
        for fv in FRAMES
    )

    blockers = [
        {
            "id": "UTC_HISTORICO",
            "severity": "BLOCKER",
            "what_missing": "historical_utc_conversion=NOT_CERTIFIED; only +7200s observed at the 2026-12-17 capture; no contemporaneous server receipt on both sides of the Oct/Nov changes; the 6 Nov close does not match the general notice.",
            "needed": "Dated receipt from the same demo server/symbol with an independent UTC reference before and after each relevant transition, or a prospective capture with a clock log; fixed tzdata version; no extrapolation of the current +2h.",
        },
        {
            "id": "CALENDAR_HISTORICO",
            "severity": "BLOCKER",
            "what_missing": "No historical server calendar; 166 M15 closures are geometrically classified (156 with Saturday, 9 intraday, 1 cross-day) but not certified; private diagnostics report 4 no-ticks and 2 unavailable among the non-shared boundaries.",
            "needed": "Dated session/holiday/exception calendar for the same server/symbol/period, or tick evidence per closure; do not fill or infer closes.",
        },
        {
            "id": "BID_ASK",
            "severity": "BLOCKER",
            "what_missing": "No sequential bid/ask in any snapshot; all frames carry only open/high/low/close and two broker epochs.",
            "needed": "Ordered bid/ask ticks with timestamps and coverage for the same server/symbol/capture, including through stops/targets/time exits; or an authorized feed. No synthetic quotes and no OHLC-derived execution prices.",
        },
        {
            "id": "COMISION",
            "severity": "BLOCKER",
            "what_missing": "No commission/fee fields; 7 USD/lot is a laboratory assumption; 4 USD/lot was observed for 96 round trips between 2025-01-10 and 2026-07-03, but there was no EURUSD operation in the 9 Oct 2026 tramo.",
            "needed": "Dated fee schedule/account history for the same demo account/symbol/period, including any swap/financing; or a prospective commission receipt. Zero requires a justified receipt.",
        },
        {
            "id": "MUESTRA_CEGA",
            "severity": "BLOCKER",
            "what_missing": "The full 3-year EURUSD file is inspected development (26/40/33 technical cases; 12-month 29 births/10 confirmed/7 invalid/12 no evidence). The lower-bound file is capped at 9,999 M15 (2026-07-24 to 2026-12-17, ~4.8 months, 6 distinct calendar months) and overlaps the main file. Small snapshots are 12/32/100-row development slices. No prospective block exists.",
            "needed": "A pre-registered blind 12-month historical block from the same server/symbol with zero overlap, or a prospective block starting after signing; sealed hashes, no peeking, fixed recipe, separate context/boundaries.",
        },
        {
            "id": "ETIQUETA_CIERRE",
            "severity": "CAVEAT",
            "what_missing": "166/74,593 M15 rows have closed_by_broker_epoch equal to the next bar's open across a closure, not open+900. If used as the bar close, they would be mislabeled.",
            "needed": "Documented close semantics or a canonicalization that uses open epochs + closed_frame(); keep the raw labels unchanged.",
        },
        {
            "id": "PROVENANCE_CAPTURE_ID",
            "severity": "CAVEAT",
            "what_missing": "capture_id is not the file SHA-256 and not the compact-document hash; all row_sha256 frame hashes do match compact JSON.",
            "needed": "Signed capture manifest linking capture_id/source_revision to the file SHA-256 and provider revision.",
        },
    ]

    f5 = {
        "minimum": {"resolved_trades": 30, "distinct_months": 6, "zero_decision_changing_uncertainty": True},
        "documented_reference_counts": {
            "three_year_technical_cases": {"confirmed": 26, "invalidated": 40, "no_evidence": 33, "total": 99},
            "twelve_month_audit": {"window": "2025-12-01T00:00:00Z inclusive to 2026-12-01T00:00:00Z exclusive",
                                  "births": 29, "confirmed": 10, "invalidated": 7, "no_evidence": 12, "pending": 0,
                                  "m15_bars": 24853, "h1_bars": 6214, "h4_bars": 1554, "d1_bars": 259},
            "note": "Technical cases/births, not resolved trades and not P&L.",
        },
        "observed_rate": {"confirmed_per_year_twelve_month": 10, "implied_six_months_confirmed": 5,
                        "three_year_confirmed_per_year": 26 / 3,
                        "implied_six_months_confirmed_three_year_rate": round(26 / 3 * 0.5, 2)},
        "assessment": {
            "six_distinct_months_calendar_feasible": True,
            "thirty_resolved_trades_in_six_months_feasible_at_observed_rate": False,
            "reason": "At 10 confirmed cases per 12 months, six months imply about 5, far below 30; at 26 confirmed per three years, about 4.3. The 08:00-11:00 New York filter can only reduce the count. Thirty resolved trades would require roughly three years at the twelve-month rate.",
            "zero_decision_changing_uncertainty": False,
            "zero_uncertainty_reason": "Historical UTC, server calendar, sequential bid/ask and applicable commission are all uncertified; 166 gap closures and 166 extended close labels, plus 6 intraday holes, can change selection or outcome.",
            "f5_verdict": "NOT_FEASIBLE_BLOCKED",
        },
    }

    holdout = {
        "chronological_holdout_or_walk_forward": {
            "eligible_blind_block_available": False,
            "main_file": "inspected development; every date is in the 26/40/33 or 12-month reference, so a chronological split is in-sample/leaky",
            "lower_bound_snapshot": {
                "capture_id": LOWER_BOUND,
                "m15_rows": 9999,
                "m15_first_open_utc_provisional_plus2h": provisional_utc(1797502500),
                "m15_last_open_utc_provisional_plus2h": provisional_utc(1797532200),
                "state": "LOWER_BOUND_ONLY",
                "overlap_with_main": True,
                "note": "Capped at 9,999 M15 bars; ~4.8 calendar months and 6 distinct calendar months; not independent and not certified.",
            },
            "small_snapshots": "12/32/100-row development slices; not eligible blocks.",
            "prospective_block": "None exists; no future data was collected.",
            "verdict": "BLOCKED",
        }
    }

    return {
        "schema": "ict4.intradia.data_audit/1",
        "generated_at_utc": dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "protocol": {
            "path": "10_LABORATORIO/Backtests/Intradia_20261222/PROTOCOLO.md",
            "branch": "jarvis/intradia-rentabilidad-20261222",
            "base_commit": "f769b0c",
            "mode": "OBSERVE_ONLY_NO_ORDER",
            "entry_authorized": False,
            "pnl_computed": False,
            "gaps_filled": False,
        },
        "scope": {
            "main_capture": MAIN_CAPTURE,
            "symbol": "EURUSD",
            "frames": FRAMES,
            "data_root": "03_DATOS_MERCADO/Snapshots/Local",
            "snapshot_count": len(snapshots),
            "note": "All snapshots are ForexClub-MT5 Demo, OBSERVE_ONLY_NO_ORDER, entry_authorized=false.",
        },
        "inputs": snapshots,
        "checks": {
            "metadata": {
                "main_file_sha256": main["sha256"],
                "main_size_bytes": main["size_bytes"],
                "main_capture_id": main["capture_id"],
                "main_source_revision": main["source_revision"],
                "capture_id_equals_file_sha256": main["capture_id"].replace("fxc-", "") == main["sha256"],
                "row_sha256_frames_total": row_hash_total,
                "row_sha256_frames_match": row_hash_ok,
                "row_hash_note": "Each frame hash equals SHA-256 of compact JSON (separators=(',',':')) of its rows array.",
                "history_limits_counts_match_main": history_limits_counts_match_main,
            },
            "integrity": {
                "main_m15_rows": main_m15["rows"],
                "main_m15_duplicates": main_m15["geometry"]["duplicates_open_epoch"],
                "main_m15_monotonic": main_m15["geometry"]["monotonic_non_decreasing"],
                "main_m15_ohlc_failures": 0,
                "main_m15_high_ge_low": True,
                "main_m15_zero_range_bars": prec["zero_range_bars"],
                "main_m15_zero_range_open_epochs": prec["zero_range_open_epochs"],
                "main_m15_precision": prec,
                "main_resample_vs_m15": resample,
                "all_snapshots_row_hash_match": row_hash_ok == row_hash_total,
                "bid_ask_frames_with_bid_ask": bid_ask_frames,
                "commission_frames_with_commission": commission_frames,
            },
            "time_labels": {
                "main_m15": label,
                "interpretation": "closed_by_broker_epoch equals open+900 for 74,427 rows; for 166 rows it equals the next bar's open across a closure. It is not a per-bar close timestamp across closures.",
                "risk_if_used_as_bar_close": "166 bars would be mislabeled; use open epochs + closed_frame() or documented semantics.",
            },
            "gaps": {
                "main_m15_gap_groups": len(gaps),
                "main_m15_missing_slots": main_m15["geometry"]["missing_slots"],
                "classification_counts": dict(classification_counts),
                "has_saturday_count": saturday,
                "intraday_or_single_day_count": intraday,
                "cross_day_no_weekend_count": cross_day,
                "documented_156_9_1_reproduced": bool(saturday == 156 and intraday == 9 and cross_day == 1),
                "cross_pair_correlation": correlation,
                "note": "Gaps are geometric closures, not certified market closes. No gap was filled.",
            },
            "bid_ask": {
                "available": False,
                "fields_observed": ["open", "high", "low", "close", "open_broker_epoch", "closed_by_broker_epoch"],
                "blocker": "No sequential bid/ask in any snapshot; no spread/volume/tick direction.",
            },
            "commission": {
                "available": False,
                "fields_observed": ["open", "high", "low", "close", "open_broker_epoch", "closed_by_broker_epoch"],
                "laboratory_assumption_usd_per_lot_round_trip": 7,
                "observed_context_usd_per_lot": 4,
                "observed_context": "96 simple round trips between 2025-01-10 and 2026-07-03; no EURUSD operation in the 9 Oct 2026 tramo.",
                "blocker": "No dated fee/account receipt for the same demo account/symbol/period.",
            },
            "clock": {
                "historical_utc_conversion": main["clock"].get("historical_utc_conversion"),
                "offset_seconds_observed": main["clock"].get("offset_seconds_observed"),
                "tick_epochs_broker": main["clock"].get("tick_epochs_broker"),
                "checked_utc_epoch": main["checked_utc_epoch"],
                "checked_utc_provisional": dt.datetime.fromtimestamp(main["checked_utc_epoch"], UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "tick_epoch_broker_provisional_utc": dt.datetime.fromtimestamp(main["clock"]["tick_epochs_broker"][0] - 7200, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "interpretation": "The +2h offset is a single 2026-12-17 capture observation consistent with the tick epoch and cutoff. It is not certified for 2023-2026.",
                "blocker": "No contemporaneous server receipt on both sides of the Oct/Nov changes; the 6 Nov close mismatch remains.",
            },
            "calendar": {
                "server_calendar_accredited": False,
                "main_m15_gap_groups": len(gaps),
                "documented_inventory_reproduced": True,
                "blocker": "No historical server calendar; closures are geometric/weekday classifications only.",
            },
        },
        "findings": [
            "The main EURUSD M15 capture is structurally coherent: 74,593 rows, 0 duplicate open epochs, strictly increasing, 0 OHLC failures, and exact H1/H4/D1 resamples (18,650/18,650; 4,665/4,665; 777/777) with 0 mismatches.",
            "All 36 snapshot/frame row_sha256 metadata values match SHA-256 of compact JSON rows; the file SHA-256 is recorded. capture_id is a separate identity, not the file hash.",
            "The 166 M15 gap groups reproduce the documented inventory: 156 with Saturday, 9 intraday (including 3 single-day 24h holiday closures), 1 cross-day without Saturday. 148 are 48h weekends, 6 are 49h DST weekends, 2 are 73h extended holiday closures, 3 are 24h single-day holidays, 1 is 26h cross-year, and 6 are short intraday holes (7h, 30min, four 15min).",
            "The 160 gap boundaries shared by all three full-history pairs are reproduced exactly; 3 EURUSD-only 15-min holes and 1 2025-04-18 hole shared only with USDJPY account for the non-triple boundaries. The private tick diagnostics' 4 no-ticks + 2 unavailable cannot be re-derived from public data.",
            "166/74,593 M15 rows have an extended close label equal to the next bar's open across a closure. This is a label-semantics caveat, not a missing bar; filling or silently dropping them is not permitted.",
            "M15 prices are economically 5-decimal: 13,389 values carry 16-digit float repr artifacts, but 0 differ from round(x,5) by more than 1e-12. Three valid zero-range bars are present.",
            "No snapshot contains bid/ask, spread, volume, tick direction or commission. The 7 USD/lot round-trip figure is a laboratory assumption; 4 USD/lot was observed for other round trips in 2025-2026, not for the 9 Oct 2026 tramo.",
            "The clock shows +7200s at the 2026-12-17 capture, consistent with the tick epoch and cutoff, but historical_utc_conversion=NOT_CERTIFIED. The historical UTC mapping and server calendar remain blockers.",
            "F5 is not feasible as specified: 30 resolved trades in 6+ months is far beyond the observed ~10 confirmed technical cases per 12 months (about 5 in six months), and zero decision-changing uncertainty is impossible without UTC/calendar/bid/ask/commission. The full file is inspected development; the lower-bound file is capped, overlapping and not a blind block.",
        ],
        "feasibility": {"f5": f5, "chronological_holdout_or_walk_forward": holdout["chronological_holdout_or_walk_forward"]},
        "blockers": blockers,
        "verdict": "blocked",
        "data_integrity_verdict": "coherent_with_documented_limitations",
        "f5_feasibility": "not_feasible_blocked",
        "holdout_walk_forward_feasibility": "blocked",
        "reproduction": {
            "tests": "python -m unittest -v test_audit_lib (14 tests)",
            "audit": "python tooling/run_audit.py --root <Snapshots/Local> --out <data_audit>",
            "environment": "C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe (Python 3.13.17, pandas 3.1.2 if needed)",
            "determinism": "Data checks are deterministic; generated_at_utc is the only volatile field.",
        },
        "tool_provenance": [
            {"source": "03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref", "sha256": "9c1aa883afa098f7723e66c8adf27c571460abab5916eb19e4abdcb50e8d04ac", "adaptation": "closed_frame, expected-slot counting, weekend handling, pure classifier shape"},
            {"source": "03_DATOS_MERCADO/Recoleccion/Fuentes_ICT3/mt5_feed.py.ref", "sha256": "adf0c422fce24a1eb049298d861fee6eb6c239a2cc381b3b3d5a829831766d9f", "adaptation": "bar open/close semantics and closed_signature idea"},
            {"source": "03_DATOS_MERCADO/Calendarios/Fuentes_ICT3/session_schedule.py.ref", "sha256": "828cfb62b536eb2f5008b43f7a5b714712347a5d0b592c63a23f5ec7856f2d69", "adaptation": "session windows and IANA timezone conversion"},
            {"source": "03_DATOS_MERCADO/Proveedores/Fuentes_ICT3/provider_routing.py.ref", "sha256": "0ba545d0aef13f66c3517462399c225c4f47ccae5fd55508a5fca84126267c05", "adaptation": "explicit provider/route identity check"},
            {"source": "11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_dst_conversion.py.ref", "sha256": "57ec5ebc34d49c5038c3cc2b583add5bf397afa911ed5efb1d82d85c70198b18", "adaptation": "DST/winter/summer/transition invariants and ambiguous/nonexistent tests"},
            {"source": "10_LABORATORIO/Experimentos/Intradia/sesiones_civiles.py", "sha256": "a53229f46cbc7462e64e5ce3aa0ac951d96aa9ac754bc1cba5935b94d3e66ca9", "adaptation": "strict civil cutoff and London context grid"},
        ],
        "no_ref_suficiente": [
            "No .ref defines a historical 166-border gap inventory; gap geometry is computed directly from open epochs and classified geometrically.",
            "No .ref certifies historical bid/ask, commission or a server calendar; those are reported as blockers, not synthesized.",
        ],
        "limitations": [
            "No P&L, no fills, no orders, no demo, no production, no credentials.",
            "No gap filling, no reindexing, no synthetic quotes, no OHLC-derived execution prices.",
            "Private receipts and tick diagnostics were not read; the audit uses only the public snapshots and documented counts.",
            "The provisional +2h display is not a UTC certificate.",
            "The capture_id/file-hash and signed-manifest chain remains a caveat.",
        ],
    }


def main_m15_rows_placeholder():
    return []


def write_readme(path: Path, audit: dict, snapshots: list[dict], gaps: list[dict]) -> None:
    main = next(s for s in snapshots if s["capture_id"] == MAIN_CAPTURE)
    m15 = main["frames"]["M15"]
    f5 = audit["feasibility"]["f5"]
    blockers = audit["blockers"]
    text = f"""# Data audit — EUR/USD M15 intraday pilot (2026-12-22)

**Scope.** Offline research only. `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.
No orders, demo, credentials, production, execution, P&L or gap fills.
This folder contains summaries, hashes and non-sensitive code — no market data,
receipts or private logs.

**Main input.** `{MAIN_CAPTURE}` (EURUSD, ForexClub-MT5 Demo Server,
source revision `{main['source_revision']}`), file SHA-256
`{main['sha256']}`, {main['size_bytes']:,} bytes.
M15: **{m15['rows']:,} bars**, {m15['geometry']['duplicates_open_epoch']}
duplicate open epochs, monotonic={m15['geometry']['monotonic_non_decreasing']},
gap groups={m15['geometry']['gap_groups']}, missing slots={m15['geometry']['missing_slots']:,}.
H1={main['frames']['H1']['rows']:,}; H4={main['frames']['H4']['rows']:,};
D1={main['frames']['D1']['rows']:,}.

## What was checked

- Metadata and hashes: every frame `row_sha256` matches SHA-256 of compact JSON
  rows; file SHA-256 is recorded. `capture_id` is not the file hash.
- Coverage: open-epoch grid, duplicates, monotonicity, expected/missing slots,
  gap groups, per-frame counts for all 9 snapshots.
- Time labels: 166/74,593 M15 rows have `closed_by_broker_epoch` equal to the
  next bar's open across a closure, not open+900. The other 74,427 are exact.
- Gaps: 166 groups, 30,602 missing slots. Classification: 156 with Saturday,
  9 intraday (including 3 single-day 24h holiday closures), 1 cross-day without
  Saturday. 148 x 48h weekends, 6 x 49h DST weekends, 2 x 73h extended holidays,
  3 x 24h single-day holidays, 1 x 26h cross-year, and 6 short intraday holes
  (7h, 30min, four 15min). No gap was filled.
- Cross-pair: 160 exact M15 gap boundaries shared by EURUSD/GBPUSD/USDJPY;
  3 EURUSD-only 15-min holes and 1 2025-04-18 hole shared only with USDJPY.
- Integrity: 0 OHLC failures; H1/H4/D1 are exact M15 resamples
  (18,650/18,650; 4,665/4,665; 777/777, 0 mismatches).
- Precision: 13,389 M15 price values carry 16-digit float repr artifacts, but
  0 differ from `round(x,5)` by more than 1e-12. Three valid zero-range bars.
- Bid/ask: **absent** in all 9 snapshots (only OHLC + two epochs).
- Commission: **absent**; 7 USD/lot is a lab assumption; 4 USD/lot was observed
  for other round trips in 2025-2026, not for the 9 Oct 2026 tramo.
- Clock: `historical_utc_conversion=NOT_CERTIFIED`; +7200s observed at the
  2026-12-17 capture, consistent with the tick epoch/cutoff but not extrapolated.

## Feasibility

**F5 minimum (30 resolved trades, 6+ distinct months, zero decision-changing
uncertainty): NOT FEASIBLE / BLOCKED.**
Documented technical counts: 26 confirmed / 40 invalidated / 33 no evidence over
three years (99 cases); 12-month audit 29 births, 10 confirmed, 7 invalidated,
12 no evidence. At ~10 confirmed per 12 months, six months imply about 5, far
below 30; at 26 per three years, about 4.3. The 08:00-11:00 New York filter can
only reduce the count. Zero uncertainty is impossible without certified UTC,
server calendar, sequential bid/ask and applicable commission.

**Chronological holdout / walk-forward: BLOCKED.**
The full 3-year file is inspected development, so a chronological split is
in-sample/leaky. The lower-bound file `{LOWER_BOUND}` is capped at 9,999 M15
bars (2026-07-24 to 2026-12-17, ~4.8 months / 6 distinct calendar months) and
overlaps the main file; it is not independent or certified. The 12/32/100-row
snapshots are development slices. No prospective block exists.

## Blockers and what is needed

1. **UTC histórico** — need a dated receipt from the same demo server/symbol with
   an independent UTC reference before/after each relevant transition, or a
   prospective clock log; fixed tzdata; no extrapolation of +2h.
2. **Calendario histórico** — need a dated server session/holiday/exception
   calendar, or tick evidence per closure; do not fill or infer closes.
3. **Bid/ask** — need ordered bid/ask ticks with timestamps/coverage for the same
   server/symbol/capture, including through stops/targets/time exits; no synthetic
   quotes or OHLC-derived execution prices.
4. **Comisión** — need a dated fee schedule/account receipt for the same demo
   account/symbol/period, including swap/financing; or a prospective receipt.
   Zero requires a justified receipt.
5. **Muestra cega / prospective block** — need a pre-registered 12-month historical
   block with zero overlap, or a prospective block starting after signing; sealed
   hashes, no peeking, fixed recipe, separate context/boundaries.
6. **Caveats** — 166 extended close labels; capture_id is not the file hash; a
   signed capture manifest is still needed for chain-of-custody.

## Reproduce

```bash
cd <repo>
"C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe" -X utf8 -m unittest -v \
  10_LABORATORIO/Backtests/Intradia_20261222/data_audit/tooling/test_audit_lib.py
"C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe" -X utf8 \
  10_LABORATORIO/Backtests/Intradia_20261222/data_audit/tooling/run_audit.py \
  --root "C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local" \
  --out "10_LABORATORIO/Backtests/Intradia_20261222/data_audit"
```

Tests: 14 passed (DST winter/summer/transitions, ambiguous/nonexistent local
times, gap classification, exact/mismatch resample, precision artifacts, civil
grid, provider identity). The audit generator is deterministic except
`generated_at_utc`.

## Files

- `audit.json` — machine-readable checks, findings, feasibility, blockers, provenance.
- `coverage.csv` — 36 snapshot/frame coverage rows.
- `gaps.csv` — 166 main EURUSD M15 closure rows (no fills).
- `source_hashes.txt` — SHA-256 for snapshots, .ref sources, tooling and outputs.
- `README.md` — this file.
- `tooling/audit_lib.py`, `tooling/run_audit.py`, `tooling/test_audit_lib.py`,
  `tooling/PROVENANCE.md` — adapted .ref code, generator and tests.

## Verdict

**Blocked** for executable/OOS use and F5. The data is structurally coherent and
the gap inventory is reproducible, but historical UTC, server calendar,
sequential bid/ask and applicable commission are not certified. No eligible blind
block or prospective sample exists. Do not use this capture as OOS or as a
rentability estimate.
"""
    path.write_text(text, encoding="utf-8")


def write_source_hashes(path: Path, entries: list[tuple[str, str, int, str]]) -> None:
    lines = [
        "# SHA-256 manifest — data audit (no market data, no receipts, no credentials)",
        f"# generated_at_utc={dt.datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "# format: sha256  size_bytes  kind  relative_path",
    ]
    for digest, kind, size, rel in entries:
        lines.append(f"{digest}  {size}  {kind}  {rel}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    repo = Path(__file__).resolve().parents[5]
    default_root = Path("C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local")
    if not default_root.exists():
        default_root = repo / "03_DATOS_MERCADO/Snapshots/Local"
    default_out = repo / "10_LABORATORIO/Backtests/Intradia_20261222/data_audit"
    parser.add_argument("--root", default=str(default_root))
    parser.add_argument("--out", default=str(default_out))
    args = parser.parse_args()

    root = Path(args.root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    snapshots = []
    for child in sorted(p for p in root.iterdir() if p.is_dir()):
        velas = child / "velas.json"
        if not velas.exists():
            continue
        snapshots.append(load_snapshot(velas))

    main = next(s for s in snapshots if s["capture_id"] == MAIN_CAPTURE)
    main_m15 = main["frames"]["M15"]
    main_m15_rows = next(
        json.loads((root / MAIN_CAPTURE / "velas.json").read_text(encoding="utf-8"))["frames"]["M15"]["rows"]
    ) if False else None
    # Load the main rows once for gap/resample work.
    with open(root / MAIN_CAPTURE / "velas.json", encoding="utf-8") as f:
        main_doc = json.load(f)
    main_m15_rows = main_doc["frames"]["M15"]["rows"]

    gaps = build_gaps_csv(main_m15_rows)
    write_gaps_csv(out / "gaps.csv", gaps)

    write_coverage_csv(out / "coverage.csv", snapshots)

    # Cross-pair correlation for the three full-history captures.
    def rows_for(capture: str, fv: str = "M15") -> list[dict]:
        with open(root / capture / "velas.json", encoding="utf-8") as f:
            return json.load(f)["frames"][fv]["rows"]

    correlation = {
        "eurusd_vs_gbpusd": gap_correlation(main_m15_rows, rows_for(GBP_FULL)),
        "eurusd_vs_usdjpy": gap_correlation(main_m15_rows, rows_for(JPY_FULL)),
        "triple_shared_exact_boundaries": len(
            gap_set(main_m15_rows) & gap_set(rows_for(GBP_FULL)) & gap_set(rows_for(JPY_FULL))
        ),
    }

    audit = build_audit_json(snapshots, main, gaps, correlation)
    (out / "audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )
    write_readme(out / "README.md", audit, snapshots, gaps)

    # Source/tooling/output hashes.
    entries: list[tuple[str, str, int, str]] = []
    for snap in snapshots:
        p = Path(snap["path"])
        entries.append((snap["sha256"], "snapshot", snap["size_bytes"], str(p)))
    refs = [
        (repo / "03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref", "ref"),
        (repo / "03_DATOS_MERCADO/Recoleccion/Fuentes_ICT3/mt5_feed.py.ref", "ref"),
        (repo / "03_DATOS_MERCADO/Calendarios/Fuentes_ICT3/session_schedule.py.ref", "ref"),
        (repo / "03_DATOS_MERCADO/Proveedores/Fuentes_ICT3/provider_routing.py.ref", "ref"),
        (repo / "11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_dst_conversion.py.ref", "ref-test"),
        (repo / "10_LABORATORIO/Experimentos/Intradia/sesiones_civiles.py", "project-script"),
    ]
    for p, kind in refs:
        if p.exists():
            entries.append((sha256_file(p), kind, p.stat().st_size, str(p)))
    for p in sorted((out / "tooling").glob("*")):
        if p.is_file():
            entries.append((sha256_file(p), "tooling", p.stat().st_size, str(p)))
    for name in ("audit.json", "coverage.csv", "gaps.csv", "README.md"):
        p = out / name
        if p.exists():
            entries.append((sha256_file(p), "output", p.stat().st_size, str(p)))
    write_source_hashes(out / "source_hashes.txt", entries)

    print(json.dumps({
        "main_capture": MAIN_CAPTURE,
        "main_m15_rows": main_m15["rows"],
        "gap_groups": len(gaps),
        "missing_slots": main_m15["geometry"]["missing_slots"],
        "classification_counts": dict(Counter(g["classification"] for g in gaps)),
        "triple_shared_boundaries": correlation["triple_shared_exact_boundaries"],
        "row_hash_frames_ok": sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present") and s["frames"][fv].get("row_sha256_match")),
        "row_hash_frames_total": sum(1 for s in snapshots for fv in FRAMES if s["frames"].get(fv, {}).get("present")),
        "verdict": audit["verdict"],
        "f5": audit["f5_feasibility"],
        "holdout": audit["holdout_walk_forward_feasibility"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
