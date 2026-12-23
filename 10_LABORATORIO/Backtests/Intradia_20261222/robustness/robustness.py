#!/usr/bin/env python3
"""Robustness/audit harness for the Intradia 2026-12-22 study.

Research only: OBSERVE_ONLY_NO_ORDER, entry_authorized=false. No orders, demo,
credentials, production or execution. Offline.

The harness consumes a trade CSV with one row per resolved operation and, when
available, the M15 snapshot used to generate it. It implements:

  * weekly bootstrap (default 10,000 replicas, seed 4001, 95% percentile CI);
  * cost sensitivity (commission 0/7/14 USD per lot, slippage/spread variants);
  * parameter folds (swing 2/5/10, ATR multiplier, RR) with frozen configs marked;
  * placebo/random-signal baselines and a max-statistic swing placebo;
  * leakage/lookahead checks (signal prefixes, trade reconstruction, ATR causality);
  * one-position/one-attempt and session-window checks;
  * multiple-testing warnings (Bonferroni/Holm, selection warnings).

It is reusable: point --trades at any artifact using the documented CSV schema
and --snapshot at the source data (or omit --snapshot to skip folds/placebo).
The new 2026-12-22 study must be rerun with its own run artifacts; this harness
does not wait for or invent them.

Typical use:
  python robustness.py all \
    --trades ../../Externos/Skills/reports/trades_variants.csv \
    --snapshot "C:/.../velas.json" --bars 15000 \
    --out results/existing_15k

See README.md for the schema, methods and limitations.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Constants / paths
# ---------------------------------------------------------------------------

PIP = 0.0001
DEFAULT_LOT = 100_000.0
DEFAULT_COMMITMENT = 7.0  # USD per lot round trip (laboratory assumption)
DEFAULT_SLIPPAGE_PER_SIDE = 0.1  # pip, per side
BASELINE_COST_PIPS = DEFAULT_COMMITMENT / (DEFAULT_LOT * PIP) + 2 * DEFAULT_SLIPPAGE_PER_SIDE
FROZEN_ATR = 1.5
FROZEN_RR = 2.0
FROZEN_MAX_BARS = 100
FROZEN_COST_PIPS = 0.7
FROZEN_SLIPPAGE_PER_SIDE = 0.1

REQUIRED_TRADE_COLUMNS = {
    "variant",
    "signal_time",
    "entry_time",
    "exit_time",
    "direction",
    "entry_price",
    "exit_price",
    "stop",
    "target",
    "risk_price",
    "reason",
    "bars_held",
    "gross_price",
    "cost_price",
    "pnl_price",
    "pnl_R",
}


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_default(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if math.isnan(float(value)) else float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, Path):
        return str(value)
    return str(value)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=json_default), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def two_sided_p(z: float) -> float:
    return 2.0 * (1.0 - norm_cdf(abs(z)))


def fmt(x: Any, nd: int = 6) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        if math.isnan(x):
            return "—"
        return f"{x:.{nd}f}"
    return str(x)


# ---------------------------------------------------------------------------
# Trades / coverage / metrics
# ---------------------------------------------------------------------------

def load_trades(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED_TRADE_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV faltan columnas requeridas: {sorted(missing)}")
    for col in ("signal_time", "entry_time", "exit_time"):
        df[col] = pd.to_datetime(df[col], utc=True, errors="coerce")
    if df[["signal_time", "entry_time", "exit_time"]].isna().any().any():
        raise ValueError("Hay timestamps no parseables en el CSV de operaciones.")
    for col in ("direction", "bars_held", "risk_price", "entry_price", "exit_price",
                "stop", "target", "gross_price", "cost_price", "pnl_price", "pnl_R"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df[["direction", "risk_price", "pnl_R"]].isna().any().any():
        raise ValueError("Hay valores no numéricos en direction/risk_price/pnl_R.")
    df["direction"] = df["direction"].astype(int)
    ny = df["entry_time"].dt.tz_convert("America/New_York")
    df["entry_ny"] = ny
    df["date_ny"] = ny.dt.date
    ny_naive = ny.dt.tz_localize(None)
    df["week_ny"] = ny_naive.dt.to_period("W-SUN")
    df["hour_ny"] = ny.dt.hour
    df["month_ny"] = ny_naive.dt.to_period("M")
    return df


def snapshot_m15(source: Path, bars: int) -> tuple[pd.DataFrame, list[dict], dict]:
    raw = json.loads(Path(source).read_text(encoding="utf-8"))
    rows = raw["frames"]["M15"]["rows"]
    if bars and len(rows) > bars:
        rows = rows[-bars:]
    df = pd.DataFrame(rows)
    df["volume"] = 1
    df.index = pd.to_datetime(df["open_broker_epoch"], unit="s", utc=True)
    df = df.sort_index()
    return df, rows, raw


def metrics_from_r(r: Sequence[float]) -> dict:
    arr = np.asarray([x for x in r if x is not None and np.isfinite(x)], dtype=float)
    if len(arr) == 0:
        return {
            "trades": 0, "win_rate": None, "avg_R": None, "total_R": 0.0,
            "profit_factor": None, "max_drawdown_R": 0.0, "exposure": 0.0,
            "by_reason": {},
        }
    wins = arr > 0
    losses = arr < 0
    gross_win = float(arr[wins].sum())
    gross_loss = float(abs(arr[losses].sum()))
    eq = np.cumsum(arr)
    dd = float(np.abs(eq - np.maximum.accumulate(eq)).max()) if len(eq) else 0.0
    return {
        "trades": int(len(arr)),
        "win_rate": round(float(wins.mean()), 6),
        "avg_R": round(float(arr.mean()), 6),
        "total_R": round(float(arr.sum()), 6),
        "profit_factor": round(gross_win / gross_loss, 6) if gross_loss > 0 else None,
        "max_drawdown_R": round(dd, 6),
        "exposure": None,
        "by_reason": {},
    }


def metrics_from_trades(t: pd.DataFrame) -> dict:
    if t.empty:
        return metrics_from_r([])
    r = t["pnl_R"].to_numpy(dtype=float)
    m = metrics_from_r(r)
    m["by_reason"] = {str(k): int(v) for k, v in t["reason"].value_counts().items()}
    m["exposure"] = round(float(t["bars_held"].sum() / max(1, len(t))), 6)
    return m


def coverage_weeks(df: pd.DataFrame, policy: str = "complete") -> tuple[list[pd.Period], list[dict]]:
    """Complete New York weeks (Mon-Sun) covered by the M15 slice.

    policy='complete': weeks with bars on all five weekdays and at least 400 M15
    bars (allows data gaps but excludes partial edge weeks).
    policy='all': every week intersecting the slice, including partial edges.
    """
    if df.empty:
        return [], []
    ny = pd.Series(df.index, index=df.index).tz_convert("America/New_York")
    periods = ny.dt.to_period("W-SUN")
    counts = periods.value_counts().sort_index()
    if policy == "all":
        weeks = list(counts.index)
    else:
        weeks = []
        for p, cnt in counts.items():
            mask = (periods == p).to_numpy()
            part = df[mask]
            if len(part) < 400:
                continue
            days = set(ny.dt.dayofweek[mask])
            if days != {0, 1, 2, 3, 4}:
                continue
            weeks.append(p)
    info = []
    for p in weeks:
        mask = (periods == p).to_numpy()
        part = df[mask]
        info.append(
            {
                "week": str(p),
                "bars": int(len(part)),
                "first_utc": str(part.index.min()),
                "last_utc": str(part.index.max()),
                "first_ny": str(part.index.min().tz_convert("America/New_York")),
                "last_ny": str(part.index.max().tz_convert("America/New_York")),
            }
        )
    return weeks, info


def bootstrap_mean(
    r_by_week: dict[pd.Period, np.ndarray],
    week_list: Sequence[pd.Period],
    replicas: int,
    seed: int,
) -> dict:
    """Weekly bootstrap: resample complete weeks with replacement.

    Each replica uses exactly len(week_list) weeks. The statistic is
    sum(net R) / number of operations in the replica. A replica with zero
    operations is counted and flags insufficient precision per protocol.
    """
    rng = np.random.default_rng(seed)
    n_weeks = len(week_list)
    if n_weeks == 0:
        return {"error": "no hay semanas de cobertura", "replicas": 0, "zero_trade_replicas": 0}
    means = np.empty(replicas, dtype=float)
    counts = np.empty(replicas, dtype=int)
    zero = 0
    # Pre-convert to arrays for speed.
    arrays = [np.asarray(r_by_week.get(w, np.array([], dtype=float)), dtype=float) for w in week_list]
    for b in range(replicas):
        idx = rng.integers(0, n_weeks, size=n_weeks)
        parts = [arrays[i] for i in idx]
        vals = np.concatenate(parts) if parts else np.array([], dtype=float)
        counts[b] = len(vals)
        if len(vals) == 0:
            zero += 1
            means[b] = np.nan
        else:
            means[b] = float(vals.sum() / len(vals))
    valid = means[np.isfinite(means)]
    if len(valid) == 0:
        return {"error": "todas las réplicas sin operaciones", "replicas": replicas,
                "zero_trade_replicas": zero, "precision_insufficient": True}
    lo, hi = np.percentile(valid, [2.5, 97.5])
    return {
        "replicas": replicas,
        "valid_replicas": int(len(valid)),
        "zero_trade_replicas": int(zero),
        "precision_insufficient": bool(zero > 0),
        "mean_R_valid": round(float(valid.mean()), 6),
        "ci95_low": round(float(lo), 6),
        "ci95_high": round(float(hi), 6),
        "null_sd": round(float(valid.std(ddof=1)), 6) if len(valid) > 1 else None,
    }


# ---------------------------------------------------------------------------
# Existing-test audit
# ---------------------------------------------------------------------------

def audit_existing(
    report_path: Path,
    trades_path: Path,
    snapshot_path: Path | None,
    bars: int,
) -> dict:
    checks: list[dict] = []

    def check(name: str, status: str, detail: Any) -> None:
        checks.append({"check": name, "status": status, "detail": detail})

    report = read_json(report_path)
    trades = load_trades(trades_path)
    variants = sorted(trades["variant"].dropna().unique().tolist())

    # 1. CSV row count vs report variant trade counts.
    counts = trades.groupby("variant").size().to_dict()
    report_counts = {k: int(v["backtest"]["trades"]) for k, v in report.get("variants", {}).items()}
    check("csv_rows_vs_report_counts", "PASS" if counts == report_counts else "FAIL",
          {"csv": counts, "report": report_counts, "sum_csv": int(len(trades)),
           "sum_report": int(sum(report_counts.values()))})

    # 2. Recompute metrics and compare to the report.
    metric_rows = []
    metric_mismatch = []
    for v in variants:
        t = trades[trades["variant"] == v]
        m = metrics_from_trades(t)
        rm = report.get("variants", {}).get(v, {}).get("backtest", {})
        keys = ["trades", "win_rate", "avg_R", "total_R", "profit_factor", "max_drawdown_R"]
        diffs = {}
        for k in keys:
            a, b = m.get(k), rm.get(k)
            if a is None or b is None:
                if a != b:
                    diffs[k] = {"csv": a, "report": b}
            elif isinstance(a, float) or isinstance(b, float):
                if abs(float(a) - float(b)) > 2e-6:
                    diffs[k] = {"csv": a, "report": b}
            elif a != b:
                diffs[k] = {"csv": a, "report": b}
        metric_rows.append({"variant": v, "recomputed": m, "report": rm})
        if diffs:
            metric_mismatch.append({"variant": v, "diffs": diffs})
    check("recompute_metrics_vs_report", "PASS" if not metric_mismatch else "FAIL",
          {"mismatches": metric_mismatch, "variants": metric_rows})

    # 3. Reason reconciliation.
    reason_bad = []
    for v in variants:
        t = trades[trades["variant"] == v]
        rc = {str(k): int(x) for k, x in t["reason"].value_counts().items()}
        rr = report.get("variants", {}).get(v, {}).get("backtest", {}).get("by_reason", {})
        if rc != rr:
            reason_bad.append({"variant": v, "csv": rc, "report": rr})
    check("reason_counts_reconcile", "PASS" if not reason_bad else "FAIL", {"mismatches": reason_bad})

    # 4. Duplicate keys / nulls.
    dup = trades.duplicated(subset=["variant", "signal_time", "entry_time"]).sum()
    null_counts = {c: int(trades[c].isna().sum()) for c in REQUIRED_TRADE_COLUMNS if trades[c].isna().any()}
    check("no_duplicate_variant_signal_entry", "PASS" if dup == 0 else "FAIL", {"duplicates": int(dup)})
    check("no_nulls_required_columns", "PASS" if not null_counts else "FAIL", {"nulls": null_counts})

    # 5. PnL internal consistency.
    bad_pnl = []
    for _, row in trades.iterrows():
        gross = (row["exit_price"] - row["entry_price"]) * row["direction"]
        pnl = gross - row["cost_price"]
        r = pnl / row["risk_price"]
        if abs(gross - row["gross_price"]) > 1e-7 or abs(pnl - row["pnl_price"]) > 1e-7 or abs(r - row["pnl_R"]) > 1e-4:
            bad_pnl.append({"variant": row["variant"], "signal_time": str(row["signal_time"]),
                            "gross": gross, "pnl": pnl, "r": r})
    check("pnl_internal_consistency", "PASS" if not bad_pnl else "FAIL",
          {"bad": len(bad_pnl), "examples": bad_pnl[:5]})

    # 6. Report data metadata vs snapshot.
    data_meta = report.get("data", {})
    snapshot_info = {}
    if snapshot_path and Path(snapshot_path).exists():
        df, rows, raw = snapshot_m15(Path(snapshot_path), bars)
        snapshot_info = {
            "path": str(snapshot_path),
            "sha256": sha256_file(Path(snapshot_path)),
            "m15_rows_in_snapshot": len(raw["frames"]["M15"]["rows"]),
            "m15_rows_used": len(df),
            "first_used_utc": str(df.index.min()),
            "last_used_utc": str(df.index.max()),
            "mode": raw.get("mode"),
            "account_mode": raw.get("account_mode"),
            "entry_authorized": raw.get("entry_authorized"),
            "historical_utc_conversion": raw.get("clock", {}).get("historical_utc_conversion"),
            "offset_seconds_observed": raw.get("clock", {}).get("offset_seconds_observed"),
            "symbol": raw.get("symbol"),
        }
        expected = {
            "source_sha256": snapshot_info["sha256"],
            "m15_rows_used": len(df),
            "first_used_utc": str(df.index.min()),
            "last_used_utc": str(df.index.max()),
        }
        diffs = {k: {"report": data_meta.get(k), "snapshot": v} for k, v in expected.items()
                 if str(data_meta.get(k)) != str(v)}
        check("report_data_metadata_vs_snapshot", "PASS" if not diffs else "FAIL", {"diffs": diffs})
    else:
        check("report_data_metadata_vs_snapshot", "WARN", "snapshot no provisto; no se verificó")

    # 7. Execution assumptions vs the frozen protocol.
    ea = report.get("execution_assumptions", {})
    expected_exec = {
        "stop": "1.5 x ATR(14)",
        "target": "2R",
        "time_exit": "100 bars",
        "cost": "0.7 pip round trip + 0.1 pip slippage per side",
    }
    exec_diffs = {k: {"report": ea.get(k), "expected": v} for k, v in expected_exec.items()
                  if str(ea.get(k)) != v}
    check("execution_assumptions_match_documented_harness", "PASS" if not exec_diffs else "FAIL",
          {"diffs": exec_diffs, "report": ea})

    # 8. Protocol compliance / deviations (the 15k is a development harness).
    deviations = []
    deviations.append({
        "item": "development_not_OOS",
        "status": "DEVIATION",
        "detail": "The 15k test uses the last 15,000 bars of a development snapshot; the protocol forbids using it as future/OOS evidence.",
    })
    deviations.append({
        "item": "no_session_filter",
        "status": "DEVIATION",
        "detail": "Signals/trades are generated across all hours; the protocol restricts selection to 08:00-11:00 New York, Monday-Friday.",
    })
    deviations.append({
        "item": "no_one_attempt_per_day",
        "status": "DEVIATION",
        "detail": "The harness takes every signal while flat; the protocol allows at most one attempt per day, first confirmation, no substitution.",
    })
    deviations.append({
        "item": "reduced_reference_not_fase8",
        "status": "DEVIATION",
        "detail": "ict4_reference_window_2_fvg is a reduced M15 pivot/FVG read, not the full D1/H4/H1/M15 Fase 8 recipe.",
    })
    deviations.append({
        "item": "skill_engine_not_strategy",
        "status": "DEVIATION",
        "detail": "The copied smc engine emits signals only; its weak FVG filter and swing parameter are not the frozen recipe.",
    })
    deviations.append({
        "item": "no_bid_ask_calendar_commission_certification",
        "status": "BLOCKER",
        "detail": "The snapshot has OHLC only, no sequenced bid/ask, no historical calendar and no certified commission; execution is a laboratory model.",
    })
    deviations.append({
        "item": "historical_utc_not_certified",
        "status": "BLOCKER",
        "detail": "historical_utc_conversion=NOT_CERTIFIED; broker timestamps and the observed +7200 offset cannot be certified as UTC.",
    })
    check("protocol_compliance", "FAIL" if any(d["status"] == "BLOCKER" for d in deviations) else "WARN",
          {"deviations": deviations})

    # 9. Data gaps / duplicates in the 15k slice.
    if snapshot_path and Path(snapshot_path).exists():
        df, _, _ = snapshot_m15(Path(snapshot_path), bars)
        diffs = df.index.to_series().diff()
        gap_mask = diffs > pd.Timedelta("15min")
        gaps = []
        if gap_mask.any():
            idx = np.flatnonzero(gap_mask.to_numpy())
            for i in idx:
                gaps.append({
                    "after_utc": str(df.index[i - 1]),
                    "before_utc": str(df.index[i]),
                    "missing_bars": int((df.index[i] - df.index[i - 1]) / pd.Timedelta("15min") - 1),
                })
        check("m15_continuity", "PASS" if not gaps else "WARN",
              {"gaps_gt_15min": len(gaps), "examples": gaps[:5],
               "note": "Gaps do not by invalidate a development trade, but they block F5 certainty for any case whose life overlaps them."})

    # 10. Verdict.
    blockers = [d for d in deviations if d["status"] == "BLOCKER"]
    internal_fail = any(c["status"] == "FAIL" and c["check"] != "protocol_compliance" for c in checks)
    verdict = "FAIL_INTERNAL_CONSISTENCY" if internal_fail else ("BLOCKED_FOR_F5" if blockers else "DEVELOPMENT_ONLY")
    return {
        "schema": "jarvis.intradia.audit_existing/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "report": str(report_path),
        "trades": str(trades_path),
        "snapshot": str(snapshot_path) if snapshot_path else None,
        "checks": checks,
        "protocol_deviations": deviations,
        "verdict": verdict,
        "f5_ready": False,
        "notes": [
            "The 15k test is a development smoke test of the harness/variants, not OOS and not the frozen Fase 8 recipe.",
            "Internal CSV/JSON reconciliation can pass while the protocol is blocked by data/execution limitations.",
            "The new study must be rerun with its own preregistered artifacts; this audit does not validate it.",
        ],
    }


# ---------------------------------------------------------------------------
# Weekly bootstrap
# ---------------------------------------------------------------------------

def _bootstrap_variant(
    trades: pd.DataFrame,
    coverage: list[pd.Period],
    replicas: int,
    seed: int,
    out: Path,
    variant: str | None,
) -> dict:
    t = trades if variant is None else trades[trades["variant"] == variant]
    r_by_week = {w: t.loc[t["week_ny"] == w, "pnl_R"].to_numpy(dtype=float) for w in coverage}
    # Trades outside the coverage grid (partial edge weeks) are reported, not silently dropped.
    in_cov = t["week_ny"].isin(coverage)
    excluded = t.loc[~in_cov]
    covered = t.loc[in_cov]
    boot = bootstrap_mean(r_by_week, coverage, replicas, seed)
    all_r = t["pnl_R"].to_numpy(dtype=float)
    cov_r = covered["pnl_R"].to_numpy(dtype=float)
    observed = {
        "trades": int(len(t)),
        "trades_covered": int(len(covered)),
        "weeks_with_trades": int(t["week_ny"].nunique()),
        "coverage_weeks": int(len(coverage)),
        "empty_coverage_weeks": int(sum(1 for w in coverage if len(r_by_week.get(w, [])) == 0)),
        "observed_avg_R_all": round(float(all_r.mean()), 6) if len(all_r) else None,
        "observed_total_R_all": round(float(all_r.sum()), 6) if len(all_r) else 0.0,
        "observed_avg_R_covered": round(float(cov_r.mean()), 6) if len(cov_r) else None,
        "observed_total_R_covered": round(float(cov_r.sum()), 6) if len(cov_r) else 0.0,
        "trades_in_excluded_partial_weeks": int(len(excluded)),
        "excluded_week_examples": [str(w) for w in sorted(excluded["week_ny"].dropna().unique())[:10]],
        "distinct_months_ny": int(t["month_ny"].nunique()),
        "f5_minimums": {
            "min_trades": 30,
            "min_months": 6,
            "trades_ok": bool(len(covered) >= 30),
            "months_ok": bool(covered["month_ny"].nunique() >= 6),
            "all_met": bool(len(covered) >= 30 and covered["month_ny"].nunique() >= 6),
        },
    }
    out.mkdir(parents=True, exist_ok=True)
    slug = "all_variants" if variant is None else str(variant)
    rep_rows = []
    # Re-run with per-replica output for auditability (same seed/algorithm).
    rng = np.random.default_rng(seed)
    n_weeks = len(coverage)
    arrays = [np.asarray(r_by_week.get(w, np.array([], dtype=float)), dtype=float) for w in coverage]
    for b in range(replicas):
        idx = rng.integers(0, n_weeks, size=n_weeks)
        vals = np.concatenate([arrays[i] for i in idx]) if idx.size else np.array([], dtype=float)
        rep_rows.append({
            "variant": slug,
            "replica": b + 1,
            "mean_R": float(vals.mean()) if len(vals) else None,
            "n_trades": int(len(vals)),
            "n_weeks_sampled": int(n_weeks),
            "zero_trade": bool(len(vals) == 0),
        })
    pd.DataFrame(rep_rows).to_csv(out / f"bootstrap_replicas_{slug}.csv", index=False)
    result = {
        "schema": "jarvis.intradia.bootstrap_weekly/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "variant": slug,
        "protocol": {
            "unit": "complete New York weeks (Mon-Sun), including empty weeks",
            "replicas": replicas,
            "seed": seed,
            "alpha": 0.05,
            "percentile": [2.5, 97.5],
            "statistic": "sum(net R)/operations in replica",
            "week_policy": "complete" if len(coverage) > 0 else "none",
        },
        "observed": observed,
        "bootstrap": boot,
        "f5_decision_inputs": {
            "ci_includes_zero": bool(boot.get("ci95_low") is not None and boot.get("ci95_high") is not None
                                     and boot["ci95_low"] <= 0 <= boot["ci95_high"]),
            "precision_insufficient": bool(boot.get("precision_insufficient", False)),
            "minimums_met": bool(observed["f5_minimums"]["all_met"]),
            "note": "F5 also requires zero uncertainties and a complete preregistered block; this harness only checks the bootstrap/mechanics.",
        },
    }
    write_json(out / f"bootstrap_{slug}.json", result)
    return result


def run_bootstrap(trades: pd.DataFrame, coverage: list[pd.Period], replicas: int, seed: int, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    variants = sorted(trades["variant"].dropna().unique().tolist())
    by_variant = {v: _bootstrap_variant(trades, coverage, replicas, seed, out, v) for v in variants}
    pooled = _bootstrap_variant(trades, coverage, replicas, seed, out, None)
    result = {
        "schema": "jarvis.intradia.bootstrap_weekly/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "note": "Per-variant weekly bootstraps. The pooled block is informational only; F5 decisions are per strategy/variant.",
        "by_variant": by_variant,
        "pooled_all_variants": pooled,
    }
    write_json(out / "bootstrap.json", result)
    return result


# ---------------------------------------------------------------------------
# Cost sensitivity
# ---------------------------------------------------------------------------

def net_r_for_scenario(
    t: pd.DataFrame,
    commission_usd: float,
    slippage_per_side: float,
    spread_per_side: float,
    baseline_commission_usd: float = DEFAULT_COMMITMENT,
    baseline_slippage_per_side: float = DEFAULT_SLIPPAGE_PER_SIDE,
    baseline_spread_per_side: float = 0.0,
    lot_size: float = DEFAULT_LOT,
) -> np.ndarray:
    """Adjust the CSV's already-costed net R by the incremental scenario costs.

    The 15k CSV's ``pnl_R`` is already net of its documented 7 USD/lot commission
    and 0.1 pip slippage per side. The sensitivity must therefore start from
    that net series and add/remove only the difference from the baseline; adding
    the CSV cost again would double-count it.
    """
    delta_commission_pips = (commission_usd - baseline_commission_usd) / (lot_size * PIP)
    delta_slippage_pips = 2 * ((slippage_per_side - baseline_slippage_per_side)
                              + (spread_per_side - baseline_spread_per_side))
    delta_pips = delta_commission_pips + delta_slippage_pips
    return t["pnl_R"].to_numpy(dtype=float) - (delta_pips * PIP) / t["risk_price"].to_numpy(dtype=float)


def run_cost_sensitivity(
    trades: pd.DataFrame,
    out: Path,
    commissions: Sequence[float],
    slippage_levels: Sequence[float],
    spread_levels: Sequence[float],
    replicas: int,
    seed: int,
    coverage: Sequence[pd.Period] | None = None,
) -> dict:
    if coverage is None:
        coverage, _ = coverage_weeks_from_trades(trades)
    n_weeks = len(coverage)
    rows = []
    scenario_rs: dict[str, np.ndarray] = {}
    for c in commissions:
        for s in slippage_levels:
            for sp in spread_levels:
                name = f"comm_{c:g}_slip_{s:g}_spread_{sp:g}"
                r = net_r_for_scenario(trades, c, s, sp)
                scenario_rs[name] = r
                m = metrics_from_r(r)
                # Bootstrap with the same week grid and seed.
                boot = bootstrap_mean({w: r[trades["week_ny"].to_numpy() == w] for w in coverage},
                                      coverage, replicas, seed) if n_weeks else {"error": "no coverage"}
                rows.append({
                    "scenario": name,
                    "commission_usd_per_lot_round_trip": float(c),
                    "slippage_pips_per_side": float(s),
                    "spread_pips_per_side": float(sp),
                    "trades": m["trades"],
                    "avg_R": m["avg_R"],
                    "total_R": m["total_R"],
                    "profit_factor": m["profit_factor"],
                    "win_rate": m["win_rate"],
                    "max_drawdown_R": m["max_drawdown_R"],
                    "ci95_low": boot.get("ci95_low"),
                    "ci95_high": boot.get("ci95_high"),
                    "zero_trade_replicas": boot.get("zero_trade_replicas"),
                    "precision_insufficient": boot.get("precision_insufficient"),
                })
    cols = ["scenario", "commission_usd_per_lot_round_trip", "slippage_pips_per_side",
            "spread_pips_per_side", "trades", "avg_R", "total_R", "profit_factor", "win_rate",
            "max_drawdown_R", "ci95_low", "ci95_high", "zero_trade_replicas", "precision_insufficient"]
    df = pd.DataFrame(rows)[cols]
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "cost_sensitivity.csv", index=False)
    # Breakeven commission per variant at baseline slippage/spread.
    be = []
    for v, t in trades.groupby("variant"):
        base_r = {c: net_r_for_scenario(t, c, DEFAULT_SLIPPAGE_PER_SIDE, 0.0) for c in commissions}
        # Linear interpolation/extrapolation across the commission grid.
        xs = np.array(commissions, dtype=float)
        ys = np.array([float(x.mean()) for x in base_r.values()], dtype=float)
        if len(xs) >= 2 and np.any(np.diff(ys) != 0):
            slope, intercept = np.polyfit(xs, ys, 1)
            be_c = float(-intercept / slope) if slope > 0 else None
        else:
            be_c = None
        be.append({"variant": v, "breakeven_commission_usd": be_c,
                   "note": "Linear fit across the commission grid; if >14 USD the result remains positive at the tested maximum."})
    result = {
        "schema": "jarvis.intradia.cost_sensitivity/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "model": {
            "lot_size_units": DEFAULT_LOT,
            "pip": PIP,
            "commission_usd_per_lot_round_trip": list(commissions),
            "slippage_pips_per_side": list(slippage_levels),
            "spread_pips_per_side": list(spread_levels),
            "baseline": {"commission_usd": DEFAULT_COMMITMENT, "slippage_per_side": DEFAULT_SLIPPAGE_PER_SIDE,
                         "spread_per_side": 0.0},
            "note": "The existing CSV's gross_price already includes 0.1 pip slippage per side; scenarios are incremental relative to that baseline.",
        },
        "results": rows,
        "breakeven_commission": be,
        "warning": "Cost sensitivity is a stress model, not a certified commission/quote. The snapshot has no bid/ask or certified fee.",
    }
    write_json(out / "cost_sensitivity.json", result)
    return result


def coverage_weeks_from_trades(trades: pd.DataFrame) -> tuple[list[pd.Period], list[dict]]:
    if trades.empty:
        return [], []
    weeks = list(trades["week_ny"].dropna().unique())
    # Include only weeks with trades; the bootstrap is then conditional on observed weeks.
    return weeks, [{"week": str(w), "trades": int((trades["week_ny"] == w).sum())} for w in weeks]


# ---------------------------------------------------------------------------
# Parameter folds
# ---------------------------------------------------------------------------

def _load_tool(tool_path: Path):
    spec = importlib.util.spec_from_file_location("run_skill_backtest_tool", tool_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar {tool_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_folds(
    snapshot_path: Path,
    bars: int,
    tool_path: Path,
    out: Path,
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    try:
        tool = _load_tool(tool_path)
        df, rows, raw = tool.load_snapshot(snapshot_path, bars)
    except Exception as exc:
        return {
            "schema": "jarvis.intradia.folds/1",
            "status": "BLOCKED",
            "created_utc": now_utc(),
            "error": f"{type(exc).__name__}: {exc}",
            "note": "Folds require the M15 snapshot and the project signal/backtest modules. They are skipped, not fabricated.",
        }

    signals = {
        "skill_tuned_swing_2": tool.run_skill(df, 2),
        "skill_swing_5": tool.run_skill(df, 5),
        "skill_default_swing_10": tool.run_skill(df, 10),
        "ict4_reference_window_2_fvg": tool.run_reference(rows, df),
    }
    atrs = [1.0, 1.5, 2.0]
    rrs = [1.0, 1.5, 2.0, 3.0]
    rows_out = []
    for variant, sig in signals.items():
        for atr in atrs:
            for rr in rrs:
                trades, m = tool.backtest(df, sig, stop_atr=atr, rr=rr,
                                          max_bars=FROZEN_MAX_BARS,
                                          cost_pips=FROZEN_COST_PIPS,
                                          slippage_pips=FROZEN_SLIPPAGE_PER_SIDE)
                rows_out.append({
                    "variant": variant,
                    "swing": (2 if variant == "skill_tuned_swing_2" else 5 if variant == "skill_swing_5"
                     else 10 if variant == "skill_default_swing_10" else None),
                    "atr_multiplier": atr,
                    "rr": rr,
                    "frozen_config": bool(atr == FROZEN_ATR and rr == FROZEN_RR
                                          and ((variant == "skill_tuned_swing_2" and True)
                                               or (variant == "skill_default_swing_10" and True)
                                               or (variant == "ict4_reference_window_2_fvg" and True))),
                    "trades": m["trades"],
                    "win_rate": m["win_rate"],
                    "avg_R": m["avg_R"],
                    "total_R": m["total_R"],
                    "profit_factor": m["profit_factor"],
                    "max_drawdown_R": m["max_drawdown_R"],
                    "by_reason": m.get("by_reason", {}),
                })
    # Mark only the three documented frozen configurations explicitly.
    for row in rows_out:
        row["frozen_config"] = bool(
            row["atr_multiplier"] == FROZEN_ATR
            and row["rr"] == FROZEN_RR
            and row["variant"] in {"skill_tuned_swing_2", "skill_default_swing_10", "ict4_reference_window_2_fvg"}
        )
    cols = ["variant", "swing", "atr_multiplier", "rr", "frozen_config", "trades", "win_rate",
            "avg_R", "total_R", "profit_factor", "max_drawdown_R", "by_reason"]
    fd = pd.DataFrame(rows_out)[cols]
    fd.to_csv(out / "folds.csv", index=False)
    positive = fd[fd["avg_R"] > 0]
    best = fd.loc[fd["avg_R"].idxmax()] if len(fd) else None
    result = {
        "schema": "jarvis.intradia.folds/1",
        "created_utc": now_utc(),
        "status": "OK",
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "data": {
            "snapshot": str(snapshot_path),
            "sha256": sha256_file(snapshot_path),
            "bars": int(len(df)),
            "first_utc": str(df.index.min()),
            "last_utc": str(df.index.max()),
        },
        "grid": {
            "variants": sorted(signals.keys()),
            "swing": [2, 5, 10],
            "atr_multiplier": atrs,
            "rr": rrs,
            "max_bars": FROZEN_MAX_BARS,
            "cost_pips": FROZEN_COST_PIPS,
            "slippage_pips_per_side": FROZEN_SLIPPAGE_PER_SIDE,
        },
        "n_configs": int(len(fd)),
        "n_positive_avg_R": int(len(positive)),
        "best_avg_R": None if best is None else {
            "variant": best["variant"], "swing": None if pd.isna(best["swing"]) else int(best["swing"]),
            "atr_multiplier": float(best["atr_multiplier"]), "rr": float(best["rr"]),
            "avg_R": float(best["avg_R"]), "total_R": float(best["total_R"]),
        },
        "frozen_configs": fd[fd["frozen_config"]].to_dict("records"),
        "warning": "Exploratory fold grid, not parameter tuning or selection. The best fold is not evidence of robustness; the frozen config is the only decision input. Multiple testing applies.",
    }
    write_json(out / "folds.json", result)
    return result


# ---------------------------------------------------------------------------
# Placebo / random baselines
# ---------------------------------------------------------------------------

def random_signal_like(base: pd.Series, rng: np.random.Generator) -> pd.Series:
    n = len(base)
    long_idx = np.flatnonzero(base.to_numpy() == 1)
    short_idx = np.flatnonzero(base.to_numpy() == -1)
    n_long, n_short = len(long_idx), len(short_idx)
    # Sample the same counts without replacement from the full bar index.
    long_pick = rng.choice(n, size=n_long, replace=False) if n_long else np.array([], dtype=int)
    short_pool = np.setdiff1d(np.arange(n), long_pick)
    short_pick = rng.choice(short_pool, size=min(n_short, len(short_pool)), replace=False) if n_short else np.array([], dtype=int)
    sig = np.zeros(n, dtype=int)
    sig[long_pick] = 1
    sig[short_pick] = -1
    return pd.Series(sig, index=base.index, name=base.name)


def run_placebo(
    snapshot_path: Path,
    bars: int,
    tool_path: Path,
    trades: pd.DataFrame,
    out: Path,
    reps: int,
    seed: int,
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    try:
        tool = _load_tool(tool_path)
        df, rows, raw = tool.load_snapshot(snapshot_path, bars)
    except Exception as exc:
        return {
            "schema": "jarvis.intradia.placebo/1",
            "status": "BLOCKED",
            "created_utc": now_utc(),
            "error": f"{type(exc).__name__}: {exc}",
            "note": "Placebo/random-signal baselines require the M15 snapshot and the project signal/backtest modules. Skipped, not fabricated.",
        }
    base_signals = {
        "skill_tuned_swing_2": tool.run_skill(df, 2),
        "skill_default_swing_10": tool.run_skill(df, 10),
        "ict4_reference_window_2_fvg": tool.run_reference(rows, df),
    }
    observed_avg = trades.groupby("variant")["pnl_R"].mean().to_dict()
    rng = np.random.default_rng(seed)
    replica_rows = []
    null_by_variant: dict[str, list[float]] = {v: [] for v in base_signals}
    for variant, base in base_signals.items():
        if variant not in observed_avg:
            continue
        for b in range(reps):
            sig = random_signal_like(base, rng)
            _, m = tool.backtest(df, sig, stop_atr=FROZEN_ATR, rr=FROZEN_RR,
                                max_bars=FROZEN_MAX_BARS, cost_pips=FROZEN_COST_PIPS,
                                slippage_pips=FROZEN_SLIPPAGE_PER_SIDE)
            avg = m["avg_R"]
            null_by_variant[variant].append(float(avg) if avg is not None else np.nan)
            replica_rows.append({"variant": variant, "replica": b + 1, "avg_R": avg,
                                "trades": m["trades"], "total_R": m["total_R"]})
    pd.DataFrame(replica_rows).to_csv(out / "placebo_replicas.csv", index=False)
    results = []
    for variant, vals in null_by_variant.items():
        arr = np.asarray([x for x in vals if x is not None and np.isfinite(x)], dtype=float)
        if len(arr) == 0:
            continue
        obs = float(observed_avg.get(variant))
        p_pos = (1 + int(np.sum(arr >= obs))) / (len(arr) + 1)
        p_two = (1 + int(np.sum(np.abs(arr) >= abs(obs)))) / (len(arr) + 1)
        results.append({
            "variant": variant,
            "observed_avg_R": round(obs, 6),
            "null_replicas": int(len(arr)),
            "null_mean": round(float(arr.mean()), 6),
            "null_sd": round(float(arr.std(ddof=1)), 6) if len(arr) > 1 else None,
            "null_ci95_low": round(float(np.percentile(arr, 2.5)), 6),
            "null_ci95_high": round(float(np.percentile(arr, 97.5)), 6),
            "p_one_sided_positive": round(float(p_pos), 6),
            "p_two_sided": round(float(p_two), 6),
            "observed_beyond_null_95": bool(obs > float(np.percentile(arr, 97.5))),
            "note": "Random signals preserve the number of long/short signals but break the price-structure relationship. This is a placebo, not a proof of no edge.",
        })
    # Trade-order shuffle: mean is invariant, but drawdown/PF dependence is tested.
    shuffle_rows = []
    for variant, t in trades.groupby("variant"):
        if t.empty:
            continue
        r = t["pnl_R"].to_numpy(dtype=float)
        obs_dd = metrics_from_r(r)["max_drawdown_R"]
        obs_pf = metrics_from_r(r)["profit_factor"]
        dd_vals, pf_vals = [], []
        for _ in range(500):
            perm = rng.permutation(r)
            mm = metrics_from_r(perm)
            dd_vals.append(mm["max_drawdown_R"])
            pf_vals.append(mm["profit_factor"] if mm["profit_factor"] is not None else np.nan)
        shuffle_rows.append({
            "variant": variant,
            "observed_max_drawdown_R": obs_dd,
            "shuffle_max_drawdown_p95": round(float(np.percentile(dd_vals, 95)), 6) if dd_vals else None,
            "observed_profit_factor": obs_pf,
            "shuffle_profit_factor_p95": round(float(np.nanpercentile(pf_vals, 95)), 6) if pf_vals else None,
            "note": "Shuffling trade order breaks temporal clustering while preserving the marginal R distribution.",
        })
    result = {
        "schema": "jarvis.intradia.placebo/1",
        "created_utc": now_utc(),
        "status": "OK",
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "replicas_per_variant": reps,
        "seed": seed,
        "frozen_execution": {"stop_atr": FROZEN_ATR, "rr": FROZEN_RR, "max_bars": FROZEN_MAX_BARS,
                            "cost_pips": FROZEN_COST_PIPS, "slippage_pips_per_side": FROZEN_SLIPPAGE_PER_SIDE},
        "random_signal_baselines": results,
        "trade_order_shuffle": shuffle_rows,
        "warning": "Placebos test whether the observed mean is unusual relative to random signal timing/order. They do not cure data limitations, selection or multiple testing.",
    }
    write_json(out / "placebo.json", result)
    return result


# ---------------------------------------------------------------------------
# Leakage / lookahead
# ---------------------------------------------------------------------------

def run_leakage(
    snapshot_path: Path,
    bars: int,
    tool_path: Path,
    trades: pd.DataFrame,
    out: Path,
    checkpoint_step: int = 1000,
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    try:
        tool = _load_tool(tool_path)
        df, rows, raw = tool.load_snapshot(snapshot_path, bars)
    except Exception as exc:
        return {"schema": "jarvis.intradia.leakage/1", "status": "BLOCKED",
                "created_utc": now_utc(), "error": f"{type(exc).__name__}: {exc}"}

    full_signals = {
        "skill_tuned_swing_2": tool.run_skill(df, 2),
        "skill_default_swing_10": tool.run_skill(df, 10),
        "ict4_reference_window_2_fvg": tool.run_reference(rows, df),
    }
    checkpoints = sorted(set(list(range(0, len(df) + 1, max(1, checkpoint_step))) + [len(df)]))
    prefix_mismatches = []
    for variant, full in full_signals.items():
        for n in checkpoints:
            if n <= 0:
                continue
            part_df = df.iloc[:n]
            part_rows = rows[:n]
            if variant == "skill_tuned_swing_2":
                part = tool.run_skill(part_df, 2)
            elif variant == "skill_default_swing_10":
                part = tool.run_skill(part_df, 10)
            else:
                part = tool.run_reference(part_rows, part_df)
            a = full.iloc[:n].to_numpy()
            b = part.to_numpy()
            if not np.array_equal(a, b):
                diff = np.flatnonzero(a != b)
                prefix_mismatches.append({
                    "variant": variant, "checkpoint_bars": int(n), "n_differences": int(len(diff)),
                    "first_difference_bar": int(diff[0]) if len(diff) else None,
                })
    # Trade reconstruction / causality against the OHLC bars.
    index_by_epoch = {int(ts.timestamp()): i for i, ts in enumerate(df.index)}
    slip = FROZEN_SLIPPAGE_PER_SIDE * PIP
    trade_errors = []
    for _, t in trades.iterrows():
        v = t["variant"]
        if v not in full_signals:
            continue
        sig_ep = int(t["signal_time"].timestamp())
        ent_ep = int(t["entry_time"].timestamp())
        ext_ep = int(t["exit_time"].timestamp())
        if ent_ep not in index_by_epoch or ext_ep not in index_by_epoch or sig_ep not in index_by_epoch:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "timestamp not in snapshot"})
            continue
        si, ei, xi = index_by_epoch[sig_ep], index_by_epoch[ent_ep], index_by_epoch[ext_ep]
        if not (si < ei <= xi):
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "non-causal ordering"})
            continue
        if ent_ep - sig_ep != 900:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "entry is not the next M15 bar"})
        entry_expected = float(df["open"].iloc[ei]) + (slip if t["direction"] > 0 else -slip)
        if abs(entry_expected - float(t["entry_price"])) > 1e-8:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "entry price/open mismatch",
                                "expected": entry_expected, "actual": float(t["entry_price"])})
        risk = float(t["risk_price"])
        if t["direction"] > 0:
            stop_exp = float(t["entry_price"]) - risk
            target_exp = float(t["entry_price"]) + 2 * risk
        else:
            stop_exp = float(t["entry_price"]) + risk
            target_exp = float(t["entry_price"]) - 2 * risk
        if abs(stop_exp - float(t["stop"])) > 1e-8 or abs(target_exp - float(t["target"])) > 1e-8:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "stop/target mismatch"})
        # Exit price by reason.
        reason = str(t["reason"])
        if reason == "STOP":
            if t["direction"] > 0:
                exit_exp = min(float(df["open"].iloc[xi]), float(t["stop"])) - slip
            else:
                exit_exp = max(float(df["open"].iloc[xi]), float(t["stop"])) + slip
        elif reason == "TARGET":
            if t["direction"] > 0:
                exit_exp = max(float(df["open"].iloc[xi]), float(t["target"])) + slip
            else:
                exit_exp = min(float(df["open"].iloc[xi]), float(t["target"])) - slip
        elif reason in {"TIME", "EOD"}:
            exit_exp = float(df["close"].iloc[xi]) + (slip if t["direction"] < 0 else -slip)
        else:
            exit_exp = None
        if exit_exp is not None and abs(exit_exp - float(t["exit_price"])) > 1e-8:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": f"exit price mismatch ({reason})",
                                "expected": exit_exp, "actual": float(t["exit_price"])})
        # PnL consistency.
        gross = (float(t["exit_price"]) - float(t["entry_price"])) * int(t["direction"])
        r_calc = (gross - float(t["cost_price"])) / risk
        if abs(r_calc - float(t["pnl_R"])) > 2e-6:
            trade_errors.append({"variant": v, "signal_time": str(t["signal_time"]), "error": "PnL/R mismatch"})
    # Overlap per variant.
    overlap_rows = []
    for v, t in trades.groupby("variant"):
        t2 = t.sort_values("entry_time")
        overlaps = 0
        prev_exit = None
        for _, row in t2.iterrows():
            if prev_exit is not None and row["entry_time"] <= prev_exit:
                overlaps += 1
            prev_exit = row["exit_time"] if prev_exit is None else max(prev_exit, row["exit_time"])
        overlap_rows.append({"variant": v, "overlaps": int(overlaps)})
    # ATR causality at entry bars.
    def atr_series(data: pd.DataFrame) -> pd.Series:
        h, l, c = data["high"], data["low"], data["close"]
        pc = c.shift(1)
        tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
        return tr.ewm(alpha=1 / 14, adjust=False).mean()

    full_atr = atr_series(df)
    atr_errors = []
    for _, t in trades.iterrows():
        ent_ep = int(t["entry_time"].timestamp())
        if ent_ep not in index_by_epoch:
            continue
        i = index_by_epoch[ent_ep]
        prefix_atr = float(atr_series(df.iloc[: i + 1]).iloc[-1])
        full_val = float(full_atr.iloc[i])
        if abs(prefix_atr - full_val) > 1e-12:
            atr_errors.append({"variant": t["variant"], "entry_time": str(t["entry_time"]),
                              "prefix": prefix_atr, "full": full_val, "diff": prefix_atr - full_val})
    # Gaps and trades spanning them.
    diffs = df.index.to_series().diff()
    gap_mask = diffs > pd.Timedelta("15min")
    gaps = []
    if gap_mask.any():
        for i in np.flatnonzero(gap_mask.to_numpy()):
            gaps.append({"after_utc": str(df.index[i - 1]), "before_utc": str(df.index[i]),
                         "missing_bars": int((df.index[i] - df.index[i - 1]) / pd.Timedelta("15min") - 1)})
    gap_spanning = []
    for _, t in trades.iterrows():
        ent_ep, ext_ep = int(t["entry_time"].timestamp()), int(t["exit_time"].timestamp())
        for g in gaps:
            g0 = int(pd.Timestamp(g["after_utc"]).timestamp())
            g1 = int(pd.Timestamp(g["before_utc"]).timestamp())
            if g0 < ext_ep and g1 > ent_ep:
                gap_spanning.append({"variant": t["variant"], "signal_time": str(t["signal_time"]),
                                    "entry_time": str(t["entry_time"]), "exit_time": str(t["exit_time"]),
                                    "gap_after": g["after_utc"], "gap_before": g["before_utc"]})
    verdict = "PASS" if (not prefix_mismatches and not trade_errors and not atr_errors) else "FAIL"
    if gap_spanning:
        verdict = "FAIL_WITH_GAPS"
    return {
        "schema": "jarvis.intradia.leakage/1",
        "created_utc": now_utc(),
        "status": "OK",
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "data": {
            "snapshot": str(snapshot_path),
            "sha256": sha256_file(snapshot_path),
            "bars": int(len(df)),
            "historical_utc_conversion": raw.get("clock", {}).get("historical_utc_conversion"),
            "offset_seconds_observed": raw.get("clock", {}).get("offset_seconds_observed"),
        },
        "signal_prefix_check": {
            "checkpoints_bars": checkpoints,
            "mismatches": prefix_mismatches,
            "verdict": "PASS" if not prefix_mismatches else "FAIL",
        },
        "trade_reconstruction": {
            "errors": trade_errors,
            "overlaps": overlap_rows,
            "verdict": "PASS" if not trade_errors and all(x["overlaps"] == 0 for x in overlap_rows) else "FAIL",
        },
        "atr_causality": {"errors": atr_errors, "verdict": "PASS" if not atr_errors else "FAIL"},
        "gaps": {"count": len(gaps), "examples": gaps[:10], "trades_spanning_gaps": gap_spanning[:50],
                 "n_trades_spanning_gaps": len(gap_spanning)},
        "verdict": verdict,
        "f5_ready": False,
        "notes": [
            "Signal prefix checks compare truncated regenerations with the full run; any difference is a leakage/lookahead signal.",
            "Trade reconstruction verifies next-bar entry, stop/target geometry, exit prices by reason and PnL/R against the OHLC bars.",
            "ATR is recomputed on each entry-bar prefix and compared with the full-series ATR; ewm is causal but this checks the actual artifact.",
            "Gaps are reported and any trade spanning a gap is flagged for SIN_EVIDENCE review under the protocol.",
            "UTC labels are broker epochs; historical_utc_conversion is NOT_CERTIFIED. These checks do not certify UTC.",
        ],
    }
    write_json(out / "leakage.json", result)
    return result


# ---------------------------------------------------------------------------
# One position / one attempt / session
# ---------------------------------------------------------------------------

def run_one_position_one_attempt(trades: pd.DataFrame, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    daily = []
    for v, t in trades.groupby("variant"):
        t2 = t.sort_values("entry_time")
        overlaps = 0
        prev_exit = None
        for _, row in t2.iterrows():
            if prev_exit is not None and row["entry_time"] <= prev_exit:
                overlaps += 1
            prev_exit = row["exit_time"] if prev_exit is None else max(prev_exit, row["exit_time"])
        counts = t2.groupby("date_ny").size()
        outside = t2[(t2["hour_ny"] < 8) | (t2["hour_ny"] >= 11)]
        weekend = t2[t2["date_ny"].apply(lambda d: d.weekday() >= 5)]
        rows.append({
            "variant": v,
            "trades": int(len(t2)),
            "overlaps": int(overlaps),
            "max_trades_per_day": int(counts.max()) if len(counts) else 0,
            "days_with_more_than_one": int((counts > 1).sum()),
            "trades_outside_0800_1100_ny": int(len(outside)),
            "share_outside_0800_1100_ny": round(float(len(outside) / len(t2)), 6) if len(t2) else None,
            "weekend_trades": int(len(weekend)),
            "one_position_ok": bool(overlaps == 0),
            "one_attempt_per_day_ok": bool((counts <= 1).all()) if len(counts) else True,
            "session_window_ok": bool(len(outside) == 0),
        })
        for d, g in t2.groupby("date_ny"):
            daily.append({
                "variant": v, "date_ny": str(d), "trades": int(len(g)),
                "first_entry": str(g["entry_time"].min()), "last_exit": str(g["exit_time"].max()),
                "outside_window": bool(((g["hour_ny"] < 8) | (g["hour_ny"] >= 11)).any()),
                "weekend": bool(d.weekday() >= 5),
            })
    pd.DataFrame(daily).to_csv(out / "daily_counts.csv", index=False)
    result = {
        "schema": "jarvis.intradia.one_position_one_attempt/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "by_variant": rows,
        "protocol_rules": {
            "one_position": "one position at a time; no overlapping trades",
            "one_attempt_per_day": "maximum one daily attempt; first valid confirmation; no substitution",
            "selection_window": "08:00-11:00 America/New_York, Monday-Friday",
        },
        "verdict": "FAIL_PROTOCOL_DEVIATION" if any(
            (not x["one_position_ok"]) or (not x["one_attempt_per_day_ok"]) or (not x["session_window_ok"])
            for x in rows
        ) else "PASS",
        "note": "The 15k development harness does not implement the frozen one-attempt/session rules. This is a protocol deviation/blocker for F5, not a profitability result.",
    }
    write_json(out / "one_position_one_attempt.json", result)
    return result


# ---------------------------------------------------------------------------
# Multiple testing
# ---------------------------------------------------------------------------

def run_multiple_testing(
    folds_path: Path,
    out: Path,
    trades: pd.DataFrame | None = None,
) -> dict:
    folds = read_json(folds_path) if folds_path.exists() else {"n_configs": 0, "best_avg_R": None}
    n_folds = int(folds.get("n_configs", 0))
    n_variants = 3
    n_tests = max(1, n_variants + 1 + n_folds)
    alpha = 0.05
    bonferroni = alpha / n_tests
    variant_p = {}
    if trades is not None and not trades.empty:
        for v, t in trades.groupby("variant"):
            r = t["pnl_R"].to_numpy(dtype=float)
            if len(r) < 2:
                continue
            sd = float(np.std(r, ddof=1))
            if sd <= 0:
                continue
            z = float(np.mean(r)) / (sd / math.sqrt(len(r)))
            variant_p[v] = two_sided_p(z)
    best = folds.get("best_avg_R")
    result = {
        "schema": "jarvis.intradia.multiple_testing/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "alpha": alpha,
        "n_variants": n_variants,
        "n_folds": n_folds,
        "n_tests_used": n_tests,
        "bonferroni_alpha": bonferroni,
        "best_fold": best,
        "variant_p_values_normal_approx": variant_p,
        "warnings": [
            "The tuned swing-2 variant was selected/hand-tuned on the same development data; its nominal p-value is not confirmatory.",
            f"The fold grid contains {n_folds} configurations; the best fold is the maximum of many noisy estimates and is subject to selection bias.",
            "Bonferroni/Holm control family-wise error only for the explicitly listed tests; they do not fix data, execution or UTC limitations.",
            "A positive result in any fold is not evidence of robustness; only a preregistered independent block can support a favorable preliminary decision.",
        ],
        "holm": None,
    }
    # Holm adjustment for the main variants if p-values exist.
    if variant_p:
        items = sorted(variant_p.items(), key=lambda kv: kv[1])
        m = len(items)
        holm = {}
        running = 0.0
        for i, (v, p) in enumerate(items):
            adj = min(1.0, max(running, (m - i) * p))
            running = adj
            holm[v] = round(float(adj), 6)
        result["holm"] = holm
    write_json(out / "multiple_testing.json", result)
    return result


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def run_all(args: argparse.Namespace) -> int:
    repo = Path(__file__).resolve().parents[3]
    trades_path = Path(args.trades).resolve()
    snapshot_path = Path(args.snapshot).resolve() if args.snapshot else None
    tool_path = Path(args.tool).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "schema": "jarvis.intradia.robustness_summary/1",
        "created_utc": now_utc(),
        "mode": "RESEARCH_ONLY_NO_ORDER",
        "entry_authorized": False,
        "study": "Intradia_20261222 robustness harness",
        "status": "RUNNING",
        "inputs": {
            "trades": str(trades_path),
            "snapshot": str(snapshot_path) if snapshot_path else None,
            "tool": str(tool_path),
            "bars": args.bars,
        },
        "results": {},
        "blockers": [],
    }
    try:
        trades = load_trades(trades_path)
    except Exception as exc:
        summary["status"] = "BLOCKED"
        summary["blockers"].append(f"load_trades: {type(exc).__name__}: {exc}")
        write_json(out / "summary.json", summary)
        print(json.dumps(summary, ensure_ascii=False, indent=2, default=json_default))
        return 2

    # Audit the existing test / report.
    if args.report and Path(args.report).exists():
        audit = audit_existing(Path(args.report), trades_path, snapshot_path, args.bars)
        summary["results"]["audit_existing"] = {"verdict": audit["verdict"], "path": str(out / "audit_existing.json")}
        write_json(out / "audit_existing.json", audit)
        if audit["verdict"] == "FAIL_INTERNAL_CONSISTENCY":
            summary["status"] = "FAIL"
            summary["blockers"].append("Existing 15k artifacts fail internal consistency checks.")

    # Coverage for bootstrap: prefer the snapshot; otherwise trade weeks.
    coverage: list[pd.Period] = []
    if snapshot_path and snapshot_path.exists():
        df, _, _ = snapshot_m15(snapshot_path, args.bars)
        coverage, _ = coverage_weeks(df, policy=args.week_policy)
    if not coverage:
        coverage, _ = coverage_weeks_from_trades(trades)
        summary["blockers"].append("No complete coverage weeks from snapshot; bootstrap uses observed trade weeks (conditional).")
    boot = run_bootstrap(trades, coverage, args.replicas, args.seed, out / "bootstrap")
    summary["results"]["bootstrap"] = {
        "path": str(out / "bootstrap" / "bootstrap.json"),
        "by_variant": {
            v: {
                "observed_avg_R_covered": d["observed"]["observed_avg_R_covered"],
                "observed_total_R_covered": d["observed"]["observed_total_R_covered"],
                "ci95": [d["bootstrap"].get("ci95_low"), d["bootstrap"].get("ci95_high")],
                "zero_trade_replicas": d["bootstrap"].get("zero_trade_replicas"),
                "precision_insufficient": d["bootstrap"].get("precision_insufficient"),
            }
            for v, d in boot["by_variant"].items()
        },
    }

    # Cost sensitivity.
    commissions = [float(x) for x in args.commissions.split(",") if x.strip() != ""]
    slips = [float(x) for x in args.slippage.split(",") if x.strip() != ""]
    spreads = [float(x) for x in args.spread.split(",") if x.strip() != ""]
    cost = run_cost_sensitivity(trades, out / "cost", commissions, slips, spreads,
                               args.replicas, args.seed, coverage=coverage)
    summary["results"]["cost_sensitivity"] = {"path": str(out / "cost" / "cost_sensitivity.csv"),
                                             "n_scenarios": len(cost["results"])}

    # Folds and placebo need the snapshot/tool; otherwise BLOCKED.
    if snapshot_path and snapshot_path.exists() and tool_path.exists():
        folds = run_folds(snapshot_path, args.bars, tool_path, out / "folds")
        summary["results"]["folds"] = {"path": str(out / "folds" / "folds.csv"),
                                      "status": folds.get("status"), "n_configs": folds.get("n_configs")}
        placebo = run_placebo(snapshot_path, args.bars, tool_path, trades, out / "placebo",
                             args.placebo_replicas, args.seed)
        summary["results"]["placebo"] = {"path": str(out / "placebo" / "placebo.json"),
                                        "status": placebo.get("status")}
        leakage = run_leakage(snapshot_path, args.bars, tool_path, trades, out / "leakage",
                             checkpoint_step=args.checkpoint_step)
        summary["results"]["leakage"] = {"path": str(out / "leakage" / "leakage.json"),
                                        "verdict": leakage.get("verdict")}
    else:
        summary["blockers"].append("Snapshot/tool missing: folds, placebo and leakage are BLOCKED (not fabricated).")
        summary["results"]["folds"] = {"status": "BLOCKED"}
        summary["results"]["placebo"] = {"status": "BLOCKED"}
        summary["results"]["leakage"] = {"status": "BLOCKED"}

    one = run_one_position_one_attempt(trades, out / "one_position_one_attempt")
    summary["results"]["one_position_one_attempt"] = {"path": str(out / "one_position_one_attempt" / "one_position_one_attempt.json"),
                                                     "verdict": one["verdict"]}

    # Multiple testing uses folds if available.
    folds_path = out / "folds" / "folds.json"
    placebo_path = out / "placebo" / "placebo.json"
    mt = run_multiple_testing(folds_path, out / "multiple_testing", trades)
    summary["results"]["multiple_testing"] = {"path": str(out / "multiple_testing" / "multiple_testing.json"),
                                             "n_tests_used": mt.get("n_tests_used")}

    # Overall status.
    if summary["status"] != "FAIL":
        summary["status"] = "COMPLETE_DEVELOPER_ONLY"
    summary["f5_ready"] = False
    summary["decision"] = {
        "rule": "Protocolo F5: mínimos 30 operaciones/6 meses, cero incertidumbres, bootstrap de semanas; si el CI incluye cero → inconcluso.",
        "this_run": "Development 15k artifact only; not a preregistered OOS block. F5 is not applicable until the new study is rerun with its own artifacts.",
    }
    write_json(out / "summary.json", summary)

    # Markdown report.
    lines = [
        "# Robustez / auditoría — Intradia 2026-12-22 (artefactual 15k)",
        "",
        "**Modo:** `RESEARCH_ONLY_NO_ORDER` · `entry_authorized=false` · sin órdenes/demo/producción.",
        "",
        f"Generado: {now_utc()}",
        "",
        "## Estado",
        "",
        f"- Resumen: `{out / 'summary.json'}`",
        "- Este resultado es de **desarrollo** sobre las últimas 15.000 velas del snapshot existente.",
        "- **No es OOS**, no es un bloque preregistrado y **no habilita F5**. El nuevo estudio debe reejecutarse con sus propios artefactos.",
        "",
        "## Auditoría del test de 15k",
        "",
    ]
    audit_path = out / "audit_existing.json"
    if audit_path.exists():
        a = read_json(audit_path)
        lines += [f"Veredicto: `{a.get('verdict')}`", ""]
        lines += ["| Chequeo | Estado | Detalle |", "|---|---|---|"]
        for c in a.get("checks", []):
            detail = json.dumps(c.get("detail"), ensure_ascii=False)[:300]
            lines.append(f"| {c.get('check')} | {c.get('status')} | `{detail}` |")
        lines += ["", "Desviaciones al protocolo:", ""]
        for d in a.get("protocol_deviations", []):
            lines.append(f"- **{d['item']}** ({d['status']}): {d['detail']}")
    lines += ["", "## Bootstrap semanal", ""]
    bp = out / "bootstrap" / "bootstrap.json"
    if bp.exists():
        b = read_json(bp)
        lines += ["| Variante | Operaciones (cubiertas) | Media cubierta | Total cubierto | IC 95% | Réplicas sin operaciones | Precisión insuficiente |", "|---|---:|---:|---:|---|---:|---|"]
        for v, d in b.get("by_variant", {}).items():
            ob = d.get("observed", {}); bb = d.get("bootstrap", {})
            ci = f"[{fmt(bb.get('ci95_low'))}, {fmt(bb.get('ci95_high'))}]"
            lines.append(f"| `{v}` | {ob.get('trades_covered')} | {fmt(ob.get('observed_avg_R_covered'))} | "
                         f"{fmt(ob.get('observed_total_R_covered'))} | {ci} | {bb.get('zero_trade_replicas')} | "
                         f"{bb.get('precision_insufficient')} |")
        lines += ["", f"Semanas de cobertura: {next(iter(b.get('by_variant', {}).values()), {}).get('observed', {}).get('coverage_weeks', '—')}; "
                 f"semanas vacías: {next(iter(b.get('by_variant', {}).values()), {}).get('observed', {}).get('empty_coverage_weeks', '—')}. "
                 "El bloque pooled de todas las variantes es informativo y no se usa para F5."]
    lines += ["", "## Sensibilidad a costes", ""]
    cp = out / "cost" / "cost_sensitivity.csv"
    if cp.exists():
        df = pd.read_csv(cp)
        lines += ["| Escenario | Comisión | Slippage/lado | Spread/lado | Avg R | Total R | PF | CI 95% |", "|---|---:|---:|---:|---:|---:|---:|---|"]
        for _, r in df.iterrows():
            ci = f"[{fmt(r.ci95_low)}, {fmt(r.ci95_high)}]" if pd.notna(r.ci95_low) else "—"
            lines.append(f"| `{r.scenario}` | {r.commission_usd_per_lot_round_trip:g} | {r.slippage_pips_per_side:g} | "
                         f"{r.spread_pips_per_side:g} | {fmt(r.avg_R)} | {fmt(r.total_R)} | {fmt(r.profit_factor)} | {ci} |")
        lines += ["", "Breakeven de comisión (ajuste lineal):", ""]
        be = read_json(out / "cost" / "cost_sensitivity.json").get("breakeven_commission", [])
        for x in be:
            lines.append(f"- `{x['variant']}`: {fmt(x['breakeven_commission_usd'])} USD/lot (si >14, sigue positivo en el máximo probado).")
    lines += ["", "## Folds", ""]
    fp = out / "folds" / "folds.json"
    if fp.exists():
        f = read_json(fp)
        lines += [f"Estado: `{f.get('status')}`; configuraciones: {f.get('n_configs')}; "
                 f"positivas: {f.get('n_positive_avg_R')}; mejor media: {fmt(f.get('best_avg_R', {}).get('avg_R') if f.get('best_avg_R') else None)} R.",
                 "", "La rejilla es exploratoria; no hay selección ni tuning. La mejor fold no es evidencia de robustez.",
                 "", f"Ver `{fp}` y `folds.csv`."]
    lines += ["", "## Placebo / baselines aleatorias", ""]
    pp = out / "placebo" / "placebo.json"
    if pp.exists():
        p = read_json(pp)
        for x in p.get("random_signal_baselines", []):
            lines.append(f"- `{x['variant']}`: observada {fmt(x['observed_avg_R'])} R; nulo "
                         f"[{fmt(x['null_ci95_low'])}, {fmt(x['null_ci95_high'])}]; "
                         f"p unilateral {fmt(x['p_one_sided_positive'], 4)}; "
                         f"más allá del 95% del nulo: {x['observed_beyond_null_95']}.")
    lines += ["", "## Leakage / lookahead", ""]
    lp = out / "leakage" / "leakage.json"
    if lp.exists():
        l = read_json(lp)
        lines += [f"Veredicto: `{l.get('verdict')}`.", "",
                 f"- Señales/prefijos: {len(l.get('signal_prefix_check', {}).get('mismatches', []))} discrepancias.",
                 f"- Reconstrucción de operaciones: {len(l.get('trade_reconstruction', {}).get('errors', []))} errores.",
                 f"- ATR: {len(l.get('atr_causality', {}).get('errors', []))} errores.",
                 f"- Huecos >15 min: {l.get('gaps', {}).get('count')}; operaciones que los cruzan: "
                 f"{l.get('gaps', {}).get('n_trades_spanning_gaps')}."]
    lines += ["", "## Una posición / un intento", ""]
    op = out / "one_position_one_attempt" / "one_position_one_attempt.json"
    if op.exists():
        o = read_json(op)
        lines.append(f"Veredicto: `{o.get('verdict')}`. El harness de 15k no implementa el intento diario ni la ventana 08:00-11:00 NY; "
                     "es una desviación de protocolo/bloqueo para F5.")
    lines += ["", "## Múltiples pruebas", ""]
    mp = out / "multiple_testing" / "multiple_testing.json"
    if mp.exists():
        m = read_json(mp)
        lines += [f"Tests usados: {m.get('n_tests_used')}; Bonferroni α: {fmt(m.get('bonferroni_alpha'), 8)}.",
                 "Avisos: variante tunada en la misma muestra; rejilla de folds con selección; Bonferroni/Holm no corrigen datos/ejecución/UTC."]
    lines += ["", "## Bloqueros y limitaciones", ""]
    lines += [
        "- `historical_utc_conversion=NOT_CERTIFIED`; offset observado +7200 s no acredita UTC histórico.",
        "- Sin bid/ask secuenciado, calendario histórico ni tarifa de comisión certificada; el coste es un modelo de laboratorio.",
        "- El test de 15k es desarrollo, no OOS; la referencia es reducida M15, no la receta congelada Fase 8.",
        "- El skill es un motor de señales externo, no una estrategia validada; el filtro FVG es débil y el parámetro swing es crítico.",
        "- Para el nuevo estudio: reejecutar `python robustness.py all ...` con sus artefactos y su propio bloque preregistrado; no reutilizar este resultado.",
        "",
        "## Reproducir",
        "",
        "```bash",
        f"cd 10_LABORATORIO/Backtests/Intradia_20261222",
        f"../..//.venv/Scripts/python.exe robustness.py all "
        f"--trades ../../Externos/Skills/reports/trades_variants.csv "
        f"--snapshot \"C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local/"
        f"fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json\" "
        f"--bars 15000 --out results/existing_15k",
        "```",
        "",
    ]
    (out / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"ok": True, "status": summary["status"], "out": str(out),
                     "results": {k: v.get("verdict", v.get("status", v.get("path"))) for k, v in summary["results"].items()}},
                    ensure_ascii=False, indent=2, default=json_default))
    return 0 if summary["status"] != "FAIL" else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["all", "audit", "bootstrap", "cost", "folds", "placebo", "leakage", "one-attempt", "multiple-testing"])
    p.add_argument("--trades", type=Path, default=None, help="CSV de operaciones (esquema en README.md)")
    p.add_argument("--report", type=Path, default=None, help="JSON del test de 15k para audit")
    p.add_argument("--snapshot", type=Path, default=None, help="velas.json del snapshot")
    p.add_argument("--tool", type=Path, default=None, help="run_skill_backtest.py")
    p.add_argument("--bars", type=int, default=15000)
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--replicas", type=int, default=10000)
    p.add_argument("--seed", type=int, default=4001)
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--commissions", default="0,7,14")
    p.add_argument("--slippage", default="0.1,0.2,0.5")
    p.add_argument("--spread", default="0,0.5,1.0")
    p.add_argument("--placebo-replicas", type=int, default=500)
    p.add_argument("--checkpoint-step", type=int, default=1000)
    p.add_argument("--week-policy", choices=["complete", "all"], default="complete")
    p.add_argument("--report-only", action="store_true", help="No usar en producción; solo documental")
    return p


def main() -> int:
    args = build_parser().parse_args()
    # Defaults for the existing 15k artifact when no paths are supplied.
    default_trades = Path(__file__).resolve().parents[3] / "Externos/Skills/reports/trades_variants.csv"
    default_snapshot = Path("C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local/"
                          "fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json")
    default_tool = Path(__file__).resolve().parents[3] / "Externos/Skills/tools/run_skill_backtest.py"
    default_report = Path(__file__).resolve().parents[3] / "Externos/Skills/reports/skill_vs_ict4_20261221.json"
    default_out = Path(__file__).resolve().parent / "results/existing_15k"
    args.trades = args.trades or default_trades
    args.snapshot = args.snapshot or default_snapshot
    args.tool = args.tool or default_tool
    args.report = args.report or default_report
    args.out = args.out or default_out

    if args.command == "all":
        return run_all(args)
    if args.command == "audit":
        trades = load_trades(args.trades)
        out = args.out / "audit"
        out.mkdir(parents=True, exist_ok=True)
        result = audit_existing(args.report, args.trades, args.snapshot, args.bars)
        write_json(out / "audit_existing.json", result)
        print(json.dumps({"verdict": result["verdict"], "path": str(out / "audit_existing.json")}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "bootstrap":
        trades = load_trades(args.trades)
        out = args.out / "bootstrap"
        coverage = []
        if args.snapshot and args.snapshot.exists():
            df, _, _ = snapshot_m15(args.snapshot, args.bars)
            coverage, _ = coverage_weeks(df, policy=args.week_policy)
        if not coverage:
            coverage, _ = coverage_weeks_from_trades(trades)
        result = run_bootstrap(trades, coverage, args.replicas, args.seed, out)
        print(json.dumps({"by_variant": {v: {"observed": d["observed"], "bootstrap": d["bootstrap"]}
                                        for v, d in result["by_variant"].items()}},
                        ensure_ascii=False, indent=2, default=json_default))
        return 0
    if args.command == "cost":
        trades = load_trades(args.trades)
        out = args.out / "cost"
        coverage = []
        if args.snapshot and args.snapshot.exists():
            df, _, _ = snapshot_m15(args.snapshot, args.bars)
            coverage, _ = coverage_weeks(df, policy=args.week_policy)
        if not coverage:
            coverage, _ = coverage_weeks_from_trades(trades)
        result = run_cost_sensitivity(
            trades, out,
            [float(x) for x in args.commissions.split(",")],
            [float(x) for x in args.slippage.split(",")],
            [float(x) for x in args.spread.split(",")],
            args.replicas, args.seed, coverage=coverage,
        )
        print(json.dumps({"n_scenarios": len(result["results"]), "path": str(out / "cost_sensitivity.csv")},
                        ensure_ascii=False, indent=2))
        return 0
    if args.command == "folds":
        result = run_folds(args.snapshot, args.bars, args.tool, args.out / "folds")
        print(json.dumps({"status": result.get("status"), "n_configs": result.get("n_configs"),
                         "path": str(args.out / "folds" / "folds.csv")}, ensure_ascii=False, indent=2))
        return 0 if result.get("status") == "OK" else 2
    if args.command == "placebo":
        trades = load_trades(args.trades)
        result = run_placebo(args.snapshot, args.bars, args.tool, trades, args.out / "placebo",
                            args.placebo_replicas, args.seed)
        print(json.dumps({"status": result.get("status"), "path": str(args.out / "placebo" / "placebo.json")},
                        ensure_ascii=False, indent=2))
        return 0 if result.get("status") == "OK" else 2
    if args.command == "leakage":
        trades = load_trades(args.trades)
        result = run_leakage(args.snapshot, args.bars, args.tool, trades, args.out / "leakage",
                           checkpoint_step=args.checkpoint_step)
        write_json(args.out / "leakage" / "leakage.json", result)
        print(json.dumps({"verdict": result.get("verdict"), "path": str(args.out / "leakage" / "leakage.json")},
                        ensure_ascii=False, indent=2))
        return 0 if result.get("verdict") in {"PASS", "FAIL_WITH_GAPS"} else 2
    if args.command == "one-attempt":
        trades = load_trades(args.trades)
        result = run_one_position_one_attempt(trades, args.out / "one_position_one_attempt")
        print(json.dumps({"verdict": result["verdict"], "path": str(args.out / "one_position_one_attempt" / "one_position_one_attempt.json")},
                        ensure_ascii=False, indent=2))
        return 0
    if args.command == "multiple-testing":
        out = args.out / "multiple_testing"
        trades = load_trades(args.trades)
        result = run_multiple_testing(args.out / "folds" / "folds.json", out, trades)
        print(json.dumps({"n_tests_used": result.get("n_tests_used"), "bonferroni_alpha": result.get("bonferroni_alpha")},
                        ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
