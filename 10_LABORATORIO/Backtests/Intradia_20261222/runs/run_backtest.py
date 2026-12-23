#!/usr/bin/env python3
"""
Ejecuta la receta Fase 8 congelada, el skill smc (swing 10/2) y un placebo,
sobre la misma captura M15, con costes y ejecución idénticas.

Salidas en ./ : README.md, metrics.json, trades_*.csv, manifest.json, hashes.sha256
NO genera órdenes. entry_authorized=false siempre. Modo OBSERVE_ONLY_NO_ORDER.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import fase8_recipe as r
import strategies as st

RUNS = Path(__file__).resolve().parent
DEFAULT_CAPTURE = (r"C:\Users\USUARIO\Desktop\ICT 4.0\03_DATOS_MERCADO\Snapshots\Local"
                   r"\fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e\velas.json")
HOLDOUT_START = "2025-07-01T00:00:00Z"


# ---------------------------------------------------------------------------
# Auditoría de datos
# ---------------------------------------------------------------------------

def data_audit(capture: dict, raw: dict) -> dict:
    frames = {}
    periods = {"D1": 86400, "H4": 14400, "H1": 3600, "M15": 900}
    for name, fr in capture["frames"].items():
        op = fr["open_epoch"]
        close = fr["close_epoch"]
        gaps = np.diff(op)
        period = periods[name]
        big = int((gaps > period).sum())
        # días con menos velas de las esperadas (sin calendario certificado)
        by_day = Counter(np.datetime_as_string(op.astype("datetime64[s]"), unit="D"))
        expected_per_day = 86400 // period
        short = {d: c for d, c in by_day.items() if c < expected_per_day}
        frames[name] = {
            "bars": int(fr["n"]),
            "first_open_utc": datetime.fromtimestamp(int(op[0]), timezone.utc).isoformat(),
            "last_close_utc": datetime.fromtimestamp(int(close[-1]), timezone.utc).isoformat(),
            "duplicate_open_epochs": int(fr["n"] - len(set(op.tolist()))),
            "monotonic": bool(np.all(gaps > 0)),
            "gaps_gt_one_period": big,
            "max_gap_seconds": int(gaps.max()) if len(gaps) else 0,
            "days_with_fewer_bars_than_expected": len(short),
            "days_with_fewest_bars": int(min(by_day.values())) if by_day else 0,
            "sample_short_days": dict(list(sorted(short.items()))[:10]),
        }
    meta = capture["metadata"]
    return {
        "capture_id": meta.get("capture_id"),
        "symbol": meta.get("symbol"),
        "broker": meta.get("broker"),
        "server": meta.get("server"),
        "account_mode": meta.get("account_mode"),
        "mode": meta.get("mode"),
        "entry_authorized": meta.get("entry_authorized"),
        "provider": meta.get("provider"),
        "schema": meta.get("schema"),
        "source_revision": meta.get("source_revision"),
        "row_sha256": meta.get("row_sha256"),
        "clock": meta.get("clock"),
        "history_limits": meta.get("history_limits"),
        "frames": frames,
        "fields_present": sorted(raw["frames"]["M15"]["rows"][0].keys()),
        "bid_ask_sequenced": False,
        "volume_present": "volume" in raw["frames"]["M15"]["rows"][0],
        "historical_utc_conversion": "NOT_CERTIFIED",
        "server_calendar": "NOT_CERTIFIED",
        "commission_tariff_verified": False,
        "gaps_filled": False,
        "notes": [
            "Sin bid/ask secuenciado: se asume bid=OHLC y ask=bid+0.5 pip (A2).",
            "Sin calendario del servidor: los días incompletos no se rellenan ni se clasifican como festivo.",
            "Sin volumen: no se usa.",
            "historical_utc_conversion=NOT_CERTIFIED y offset observado de 7200 s.",
        ],
    }


# ---------------------------------------------------------------------------
# Métricas y cortes
# ---------------------------------------------------------------------------

def _days_between(a: datetime, b: datetime) -> int:
    days = 0
    d = a.date()
    end = b.date()
    while d <= end:
        if d.weekday() < 5:
            days += 1
        d = d.fromordinal(d.toordinal() + 1)
    return days


def monthly(trades: list[dict]) -> list[dict]:
    out = []
    for t in trades:
        if t.get("status") != "RESUELTO" or t.get("net_r") is None:
            continue
        d = r.ny_date(int(t["confirmation_epoch"]))
        key = d.strftime("%Y-%m")
        out.append(key)
    c = Counter(out)
    rows = []
    for m in sorted(c):
        rr = np.array([float(t["net_r"]) for t in trades
                       if t.get("status") == "RESUELTO" and t.get("net_r") is not None
                       and r.ny_date(int(t["confirmation_epoch"])).strftime("%Y-%m") == m])
        rows.append({"month": m, "trades": int(len(rr)), "sum_net_r": float(rr.sum()),
                     "mean_net_r": float(rr.mean()), "win_rate": float((rr > 0).mean())})
    return rows


def folds(trades: list[dict]) -> list[dict]:
    bins = [("2024", "2024-01-01", "2024-12-31"), ("2025H1", "2025-01-01", "2025-06-30"),
            ("2025H2", "2025-07-01", "2025-12-31"), ("2026", "2026-01-01", "2026-12-31")]
    out = []
    for label, a, b in bins:
        aa = datetime.fromisoformat(a).replace(tzinfo=timezone.utc).timestamp()
        bb = datetime.fromisoformat(b + "T23:59:59Z").replace(tzinfo=timezone.utc).timestamp()
        rr = [t for t in trades if t.get("status") == "RESUELTO" and t.get("net_r") is not None
              and aa <= int(t["confirmation_epoch"]) <= bb]
        if rr:
            vals = np.array([float(t["net_r"]) for t in rr])
            out.append({"fold": label, "trades": len(rr), "sum_net_r": float(vals.sum()),
                        "mean_net_r": float(vals.mean()), "win_rate": float((vals > 0).mean())})
        else:
            out.append({"fold": label, "trades": 0, "sum_net_r": 0.0,
                        "mean_net_r": 0.0, "win_rate": 0.0})
    return out


def holdout(trades: list[dict]) -> dict:
    cut = datetime.fromisoformat(HOLDOUT_START).timestamp()
    out = {}
    for label, subset in (("development", [t for t in trades
                                          if t.get("confirmation_epoch") is None
                                          or int(t["confirmation_epoch"]) < cut]),
                         ("holdout", [t for t in trades
                                      if t.get("confirmation_epoch") is not None
                                      and int(t["confirmation_epoch"]) >= cut])):
        out[label] = r.metrics_from_trades(subset, [])
    return out


def f5_decision(metrics: dict, boot: dict, uncertainties: int) -> dict:
    n = metrics["trades_resolved"]
    months = len({m["month"] for m in metrics.get("_monthly", [])})
    if n < 30 or months < 6:
        return {"decision": "INCONCLUSO", "reason": "FALTAN_MINIMOS_30_OPERACIONES_O_6_MESES",
                "trades_resolved": n, "months": months}
    if boot.get("valid_reps", 0) == 0:
        return {"decision": "INCONCLUSO", "reason": "PRECISION_INSUFICIENTE"}
    if uncertainties > 0:
        return {"decision": "INCONCLUSO", "reason": "INCERTIDUMBRES_QUE_PUEDEN_CAMBIAR_EL_RESULTADO",
                "uncertainties": uncertainties}
    if boot["mean_ci_upper"] < 0:
        return {"decision": "DESFAVORABLE", "reason": "LIMITE_SUPERIOR_MENOR_CERO"}
    if boot["mean_ci_lower"] > 0:
        return {"decision": "FAVORABLE_PRELIMINAR", "reason": "LIMITE_INFERIOR_MAYOR_CERO_Y_CONTROLES_OK"}
    return {"decision": "INCONCLUSO", "reason": "INTERVALO_INCLUYE_CERO"}


def bundle(trades: list[dict], label: str, uncertainties: int = 0, reps: int = 10000) -> dict:
    days = sorted({r.ny_date(int(t["confirmation_epoch"])) for t in trades
                  if t.get("confirmation_epoch") is not None})
    sample_days = _days_between(datetime(2023, 12, 18, tzinfo=timezone.utc),
                               datetime(2026, 12, 17, tzinfo=timezone.utc))
    m = r.metrics_from_trades(trades, sample_days)
    m["exposure_fraction_of_sample_days"] = (len(trades) / sample_days) if sample_days else 0.0
    m["exposure_definition"] = "intentos / días laborables del rango de la captura (no tiempo de posición abierta)"
    m["_monthly"] = monthly(trades)
    m["monthly_distribution"] = m["_monthly"]
    m["folds"] = folds(trades)
    m["holdout"] = holdout(trades)
    m["bootstrap_weeks"] = r.bootstrap_weeks(trades, reps=reps)
    m["f5"] = f5_decision(m, m["bootstrap_weeks"], uncertainties)
    m["label"] = label
    m["status"] = "NOT_CERTIFIED"
    return m


# ---------------------------------------------------------------------------
# Estrategias
# ---------------------------------------------------------------------------

def fase8_bundle(cases: list[dict], selected: list[dict], trades: list[dict],
                 mode: str, reps: int) -> dict:
    states = Counter(c["state"] for c in cases)
    counts = {
        "cases_born": len(cases),
        "confirmed": states.get("CONFIRMADO", 0),
        "invalidated": states.get("INVALIDADO", 0),
        "sin_evidencia": states.get("SIN_EVIDENCIA", 0),
        "pending": sum(v for k, v in states.items() if k.startswith("PENDIENTE")),
        "selected": len(selected),
        "attempts": len(trades),
        "resolved": sum(1 for t in trades if t.get("status") == "RESUELTO"),
        "ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "no_entry": sum(1 for t in trades if t.get("status") == "SIN_ENTRADA"),
        "uncertain_exit": sum(1 for t in trades if t.get("status") == "SALIDA_INDETERMINADA"),
    }
    uncertainties = counts["ambiguous"] + counts["uncertain_exit"] + counts["no_entry"]
    out = bundle(trades, "fase8_" + mode.lower(), uncertainties=uncertainties, reps=reps)
    out["signal_counts"] = counts
    out["cases"] = [{k: c[k] for k in ("case_id", "direction", "zone_low", "zone_high",
                                      "born_at", "h1_touch_at", "confirmation_at", "state")}
                    for c in cases]
    out["selection_rule"] = "primera confirmación por día NY 08:00-11:00, lunes-viernes, empate case_id"
    return out


def run_fase8(cap: dict, mode: str, reps: int, cases: list[dict] | None = None,
              selected: list[dict] | None = None,
              trades: list[dict] | None = None) -> dict:
    f = cap["frames"]
    assumptions = r.ExecutionAssumptions(mode=mode)
    if cases is None:
        cases = r.build_cases(f["H4"], f["H1"], f["M15"])
    if selected is None:
        selected = r.select_daily(cases)
    if trades is None:
        trades = r.run_strategy(cases, selected, f["M15"], f["H1"], assumptions,
                                strict_60s=(mode == "STRICT_60S"))
    return fase8_bundle(cases, selected, trades, mode, reps)


def run_smc(cap: dict, swing: int, mode: str, reps: int) -> dict:
    f = cap["frames"]
    assumptions = r.ExecutionAssumptions(mode=mode)
    sig = st.smc_signals(f["M15"], swing)
    recs = st.signal_records(f["M15"], sig, swing)
    selected = st.select_daily_signals(recs)
    trades = st.run_signal_strategy(selected, f["M15"], f["H1"], assumptions,
                                   strict_60s=(mode == "STRICT_60S"))
    counts = {
        "signal_bars": len(recs),
        "signal_bars_up": sum(1 for x in recs if x["direction"] == 1),
        "signal_bars_down": sum(1 for x in recs if x["direction"] == -1),
        "selected_days": len(selected),
        "attempts": len(trades),
        "resolved": sum(1 for t in trades if t.get("status") == "RESUELTO"),
        "ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "no_entry": sum(1 for t in trades if t.get("status") == "SIN_ENTRADA"),
        "uncertain_exit": sum(1 for t in trades if t.get("status") == "SALIDA_INDETERMINADA"),
    }
    uncertainties = counts["ambiguous"] + counts["uncertain_exit"] + counts["no_entry"]
    out = bundle(trades, f"smc_swing{swing}_{mode.lower()}", uncertainties=uncertainties, reps=reps)
    out["signal_counts"] = counts
    out["selection_rule"] = "primera señal no nula por día NY 08:00-11:00, lunes-viernes"
    return out


def run_placebo(cap: dict, mode: str, reps: int) -> dict:
    f = cap["frames"]
    assumptions = r.ExecutionAssumptions(mode=mode)
    sig = st.smc_signals(f["M15"], 10)
    recs = st.signal_records(f["M15"], sig, 10)
    base = st.select_daily_signals(recs)
    placebo = st.make_placebo(base, seed=4001)
    trades = st.run_signal_strategy(placebo, f["M15"], f["H1"], assumptions,
                                   strict_60s=(mode == "STRICT_60S"))
    counts = {
        "base_selected_days": len(base),
        "attempts": len(trades),
        "resolved": sum(1 for t in trades if t.get("status") == "RESUELTO"),
        "ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "no_entry": sum(1 for t in trades if t.get("status") == "SIN_ENTRADA"),
        "uncertain_exit": sum(1 for t in trades if t.get("status") == "SALIDA_INDETERMINADA"),
    }
    uncertainties = counts["ambiguous"] + counts["uncertain_exit"] + counts["no_entry"]
    out = bundle(trades, "placebo_random_dir_" + mode.lower(), uncertainties=uncertainties, reps=reps)
    out["signal_counts"] = counts
    out["selection_rule"] = "mismos días/horarios que smc swing 10; dirección aleatoria semilla 4001"
    return out


# ---------------------------------------------------------------------------
# Salidas
# ---------------------------------------------------------------------------

TRADE_FIELDS = [
    "strategy", "mode", "offset_hours", "case_id", "direction_name", "direction",
    "born_at", "h1_touch_at", "confirmation_epoch", "confirmation_ny",
    "entry_epoch", "entry_price", "stop", "target", "risk_price",
    "exit_epoch", "exit_price", "reason", "net_r", "target_first_net_r",
    "ambiguous", "status", "execution_assumption", "spread_units",
    "slippage_units", "commission_units", "bid_ask_sequenced", "utc_certified",
]


def trade_row(strategy: str, mode: str, offset_hours: float, t: dict) -> dict:
    def iso(e):
        return datetime.fromtimestamp(int(e), timezone.utc).isoformat() if e is not None else None

    return {
        "strategy": strategy,
        "mode": mode,
        "offset_hours": offset_hours,
        "case_id": t.get("case_id"),
        "direction_name": t.get("direction_name"),
        "direction": t.get("direction"),
        "born_at": iso(t.get("born_at")),
        "h1_touch_at": iso(t.get("h1_touch_at")),
        "confirmation_epoch": t.get("confirmation_epoch"),
        "confirmation_ny": datetime.fromtimestamp(int(t["confirmation_epoch"]), timezone.utc).isoformat()
        if t.get("confirmation_epoch") is not None else None,
        "entry_epoch": t.get("entry_epoch"),
        "entry_price": t.get("entry_price"),
        "stop": t.get("stop"),
        "target": t.get("target"),
        "risk_price": t.get("risk_price"),
        "exit_epoch": t.get("exit_epoch"),
        "exit_price": t.get("exit_price"),
        "reason": t.get("reason"),
        "net_r": t.get("net_r"),
        "target_first_net_r": t.get("target_first_net_r"),
        "ambiguous": bool(t.get("ambiguous")),
        "status": t.get("status"),
        "execution_assumption": t.get("execution_assumption", mode),
        "spread_units": t.get("spread_units"),
        "slippage_units": t.get("slippage_units"),
        "commission_units": t.get("commission_units"),
        "bid_ask_sequenced": bool(t.get("bid_ask_sequenced", False)),
        "utc_certified": bool(t.get("utc_certified", False)),
    }


def write_trades(path: Path, rows: list[dict]) -> None:
    import csv
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TRADE_FIELDS, extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow(row)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def smc_bundle(selected: list[dict], trades: list[dict], swing: int, mode: str,
               reps: int, signal_bars_total: int) -> dict:
    counts = {
        "signal_bars_total": signal_bars_total,
        "selected_days": len(selected),
        "attempts": len(trades),
        "resolved": sum(1 for t in trades if t.get("status") == "RESUELTO"),
        "ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "no_entry": sum(1 for t in trades if t.get("status") == "SIN_ENTRADA"),
        "uncertain_exit": sum(1 for t in trades if t.get("status") == "SALIDA_INDETERMINADA"),
    }
    uncertainties = counts["ambiguous"] + counts["uncertain_exit"] + counts["no_entry"]
    out = bundle(trades, f"smc_swing{swing}_{mode.lower()}", uncertainties=uncertainties, reps=reps)
    out["signal_counts"] = counts
    out["selection_rule"] = "primera señal no nula por día NY 08:00-11:00, lunes-viernes"
    return out


def placebo_bundle(base: list[dict], trades: list[dict], mode: str, reps: int) -> dict:
    counts = {
        "base_selected_days": len(base),
        "attempts": len(trades),
        "resolved": sum(1 for t in trades if t.get("status") == "RESUELTO"),
        "ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "no_entry": sum(1 for t in trades if t.get("status") == "SIN_ENTRADA"),
        "uncertain_exit": sum(1 for t in trades if t.get("status") == "SALIDA_INDETERMINADA"),
    }
    uncertainties = counts["ambiguous"] + counts["uncertain_exit"] + counts["no_entry"]
    out = bundle(trades, "placebo_random_dir_" + mode.lower(), uncertainties=uncertainties, reps=reps)
    out["signal_counts"] = counts
    out["selection_rule"] = "mismos días/horarios que smc swing 10; dirección aleatoria semilla 4001"
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", default=DEFAULT_CAPTURE)
    ap.add_argument("--offset-hours", type=float, default=2.0)
    ap.add_argument("--reps", type=int, default=10000)
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    reps = 1000 if args.quick else args.reps
    offset_seconds = int(round(args.offset_hours * 3600))

    print("[1/6] carga y auditoría", flush=True)
    raw = json.loads(Path(args.capture).read_bytes())
    cap = r.load_capture(args.capture, broker_offset_seconds=offset_seconds)
    audit = data_audit(cap, raw)
    audit["broker_offset_seconds_assumed"] = offset_seconds
    audit["utc_conversion"] = "UTC = broker_epoch - assumed_offset (NOT_CERTIFIED)"

    print("[2/6] Fase 8: casos, selección y dos modos de ejecución", flush=True)
    cases = r.build_cases(cap["frames"]["H4"], cap["frames"]["H1"], cap["frames"]["M15"])
    selected = r.select_daily(cases)
    strict_trades = r.run_strategy(
        cases, selected, cap["frames"]["M15"], cap["frames"]["H1"],
        r.ExecutionAssumptions(mode="STRICT_60S"), strict_60s=True)
    approx_trades = r.run_strategy(
        cases, selected, cap["frames"]["M15"], cap["frames"]["H1"],
        r.ExecutionAssumptions(mode="APPROX_NEXT_M15_OPEN"), strict_60s=False)
    fase8_strict = fase8_bundle(cases, selected, strict_trades, "STRICT_60S", reps)
    fase8_approx = fase8_bundle(cases, selected, approx_trades, "APPROX_NEXT_M15_OPEN", reps)

    print("[3/6] smc swing 10/2 y placebo (aproximación)", flush=True)
    smc10_recs = st.signal_records(cap["frames"]["M15"], st.smc_signals(cap["frames"]["M15"], 10), 10)
    smc10_selected = st.select_daily_signals(smc10_recs)
    smc10_trades = st.run_signal_strategy(
        smc10_selected, cap["frames"]["M15"], cap["frames"]["H1"],
        r.ExecutionAssumptions(mode="APPROX_NEXT_M15_OPEN"))
    smc10 = smc_bundle(smc10_selected, smc10_trades, 10, "APPROX_NEXT_M15_OPEN", reps, len(smc10_recs))

    smc2_recs = st.signal_records(cap["frames"]["M15"], st.smc_signals(cap["frames"]["M15"], 2), 2)
    smc2_selected = st.select_daily_signals(smc2_recs)
    smc2_trades = st.run_signal_strategy(
        smc2_selected, cap["frames"]["M15"], cap["frames"]["H1"],
        r.ExecutionAssumptions(mode="APPROX_NEXT_M15_OPEN"))
    smc2 = smc_bundle(smc2_selected, smc2_trades, 2, "APPROX_NEXT_M15_OPEN", reps, len(smc2_recs))

    placebo_selected = st.make_placebo(smc10_selected, seed=4001)
    placebo_trades = st.run_signal_strategy(
        placebo_selected, cap["frames"]["M15"], cap["frames"]["H1"],
        r.ExecutionAssumptions(mode="APPROX_NEXT_M15_OPEN"))
    placebo = placebo_bundle(smc10_selected, placebo_trades, "APPROX_NEXT_M15_OPEN", reps)

    strategies = {
        "fase8_strict_60s": fase8_strict,
        "fase8_approx_next_m15_open": fase8_approx,
        "smc_swing10_approx": smc10,
        "smc_swing2_approx": smc2,
        "placebo_random_dir_approx": placebo,
    }

    all_rows = []
    for strategy, mode, offset, trades in (
        ("fase8", "STRICT_60S", args.offset_hours, strict_trades),
        ("fase8", "APPROX_NEXT_M15_OPEN", args.offset_hours, approx_trades),
        ("smc_swing10", "APPROX_NEXT_M15_OPEN", args.offset_hours, smc10_trades),
        ("smc_swing2", "APPROX_NEXT_M15_OPEN", args.offset_hours, smc2_trades),
        ("placebo", "APPROX_NEXT_M15_OPEN", args.offset_hours, placebo_trades),
    ):
        for t in trades:
            all_rows.append(trade_row(strategy, mode, offset, t))

    write_trades(RUNS / "trades_fase8_strict60s.csv",
                [trade_row("fase8", "STRICT_60S", args.offset_hours, t) for t in strict_trades])
    write_trades(RUNS / "trades_fase8_approx.csv",
                [trade_row("fase8", "APPROX_NEXT_M15_OPEN", args.offset_hours, t) for t in approx_trades])
    write_trades(RUNS / "trades_smc_swing10_approx.csv",
                [trade_row("smc_swing10", "APPROX_NEXT_M15_OPEN", args.offset_hours, t) for t in smc10_trades])
    write_trades(RUNS / "trades_smc_swing2_approx.csv",
                [trade_row("smc_swing2", "APPROX_NEXT_M15_OPEN", args.offset_hours, t) for t in smc2_trades])
    write_trades(RUNS / "trades_placebo_approx.csv",
                [trade_row("placebo", "APPROX_NEXT_M15_OPEN", args.offset_hours, t) for t in placebo_trades])
    write_trades(RUNS / "trades_all.csv", all_rows)

    print("[4/6] sensibilidad de reloj (Fase 8)", flush=True)
    sensitivity = []
    for oh in (0.0, 1.0, 2.0, 3.0):
        c2 = r.load_capture(args.capture, broker_offset_seconds=int(oh * 3600))
        cases2 = r.build_cases(c2["frames"]["H4"], c2["frames"]["H1"], c2["frames"]["M15"])
        sel2 = r.select_daily(cases2)
        sensitivity.append({
            "broker_offset_hours": oh,
            "cases_born": len(cases2),
            "confirmed": sum(1 for c in cases2 if c["state"] == "CONFIRMADO"),
            "selected_attempts": len(sel2),
            "selected_in_ny_window": sum(1 for c in sel2 if r.in_ny_window(c["confirmation_at"])),
        })

    print("[5/6] manifiesto y hashes", flush=True)
    metrics = {
        "schema": "ict4.backtest.intradia/1",
        "mode": "OBSERVE_ONLY_NO_ORDER",
        "entry_authorized": False,
        "certification": "NOT_CERTIFIED",
        "reason_not_certified": [
            "Sin bid/ask secuenciado (A2: bid=OHLC, ask=bid+0.5 pip).",
            "Sin conversión UTC histórica certificada (A1: UTC+2 fijo, offset observado 7200 s).",
            "Sin calendario del servidor certificado.",
            "Sin tarifa de comisión acreditada (7 USD/lot es supuesto de laboratorio).",
            "Sin ticks: la ventana de entrada de 60 s no es verificable (modo estricto = 0 entradas).",
        ],
        "capture": {
            "path": str(args.capture),
            "sha256": cap["sha256"],
            "broker_offset_seconds_assumed": offset_seconds,
            "frames": {k: v["n"] for k, v in cap["frames"].items()},
        },
        "data_audit": audit,
        "strategies": strategies,
        "clock_sensitivity_fase8": sensitivity,
        "execution": {
            "mode_strict": "Entrada solo si la primera cotización posterior al cierre M15 llega <= 60 s; con datos M15 no existe => 0 entradas.",
            "mode_approx": "Entrada en el open de la siguiente vela M15 (primera cotización M15 disponible; puede ser hasta 15 min después).",
            "spread_units_assumed": r.SPREAD_UNITS,
            "slippage_units_per_side": r.SLIPPAGE_UNITS,
            "commission_units_round_trip": r.COMMISSION_UNITS,
            "stop_target": "stop = extremo H1 toque ∓ 1 pip; objetivo = E ± 2R; sin parciales ni reentradas.",
            "time_exit": "primera cotización >= 16:00 NY",
            "ambiguity": "si una vela toca stop y objetivo, primario stop-first y escenario objetivo-first registrado; AMBIGUO=true.",
        },
        "f5_protocol": {
            "min_resolved_trades": 30,
            "min_distinct_months": 6,
            "bootstrap_reps": reps,
            "bootstrap_seed": 4001,
            "bootstrap_unit": "semanas completas NY incluidas vacías",
            "confidence": 0.95,
        },
        "environment": {
            "python": platform.python_version(),
            "pandas": __import__("pandas").__version__,
            "platform": platform.platform(),
            "git_commit": "270ddcf41cb32dab284e6df93347c75ab3666861",
        },
        "blockers": [
            "BID_ASK_SECUENCIADO_AUSENTE",
            "UTC_HISTORICO_NO_CERTIFICADO",
            "CALENDARIO_SERVIDOR_NO_CERTIFICADO",
            "COMISION_TARIFA_NO_ACCREDIDA",
            "COTIZACION_A_60S_NO_DISPONIBLE_EN_DATOS_M15",
        ],
    }

    (RUNS / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")

    code_files = [RUNS / "fase8_recipe.py", RUNS / "strategies.py",
                  RUNS / "refs_adapted" / "fase8_refs_adapted.py",
                  RUNS / "tests" / "test_refs_adapted.py"]
    manifest = {
        "schema": "ict4.backtest.manifest/1",
        "mode": "OBSERVE_ONLY_NO_ORDER",
        "entry_authorized": False,
        "certification": "NOT_CERTIFIED",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "capture_sha256": cap["sha256"],
        "capture_path": str(args.capture),
        "broker_offset_seconds_assumed": offset_seconds,
        "code_files_sha256": {str(p.relative_to(RUNS)): sha256_file(p) for p in code_files if p.exists()},
        "outputs": sorted(p.name for p in RUNS.glob("*") if p.is_file()),
        "reproduce": f'python run_backtest.py --capture "{args.capture}" --offset-hours {args.offset_hours}',
        "note": "Sin commits ni pushes; no se modificaron originales .ref.",
    }
    (RUNS / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = []
    for p in sorted(RUNS.glob("*")):
        if p.is_file() and p.name != "hashes.sha256":
            lines.append(f"{sha256_file(p)}  {p.name}")
    (RUNS / "hashes.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "fase8_strict": {"selected": fase8_strict["signal_counts"]["selected"],
                        "resolved": fase8_strict["signal_counts"]["resolved"]},
        "fase8_approx": {"resolved": fase8_approx["signal_counts"]["resolved"],
                        "sum_net_r": fase8_approx["sum_net_r"],
                        "f5": fase8_approx["f5"]["decision"]},
        "smc10": {"resolved": smc10["signal_counts"]["resolved"],
                  "sum_net_r": smc10["sum_net_r"]},
        "smc2": {"resolved": smc2["signal_counts"]["resolved"],
                 "sum_net_r": smc2["sum_net_r"]},
        "placebo": {"resolved": placebo["signal_counts"]["resolved"],
                    "sum_net_r": placebo["sum_net_r"]},
        "outputs": str(RUNS),
    }, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())