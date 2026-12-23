"""
Señales del skill `smc` (swing 10 y swing 2) y placebo, sobre las mismas velas M15.

El motor es el ejemplo incluido en 10_LABORATORIO/Externos/Skills/smc/
example_signal_engine.py (smartmoneyconcepts: BOS/ChoCH + FVG), sin modificarlo.
El placebo reutiliza los días y horarios de selección de swing 10 y cambia solo
la dirección con una semilla fija (4001), para aislar la selección de dirección.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
SMC_ENGINE = REPO / "10_LABORATORIO/Externos/Skills/smc/example_signal_engine.py"
if str(SMC_ENGINE.parent) not in sys.path:
    sys.path.insert(0, str(SMC_ENGINE.parent))

from example_signal_engine import SignalEngine  # noqa: E402

import fase8_recipe as r  # noqa: E402


def m15_frame(m15: dict) -> pd.DataFrame:
    idx = pd.to_datetime(m15["open_epoch"], unit="s", utc=True)
    return pd.DataFrame(
        {"open": m15["open"], "high": m15["high"], "low": m15["low"],
         "close": m15["close"], "volume": 0},
        index=idx,
    )


def smc_signals(m15: dict, swing: int) -> pd.Series:
    df = m15_frame(m15)
    engine = SignalEngine(swing_length=swing, close_break=True)
    return engine.generate({"EURUSD": df})["EURUSD"]


def signal_records(m15: dict, signals: pd.Series, swing: int) -> list[dict]:
    """Señales no nulas con epoch de cierre M15 y dirección."""
    out = []
    values = signals.to_numpy()
    for i in range(len(m15["close_epoch"])):
        v = int(values[i])
        if v == 0:
            continue
        out.append({
            "bar": i,
            "direction": 1 if v > 0 else -1,
            "confirmation_at": int(m15["close_epoch"][i]),
            "case_id": f"SMC{swing}-{i}",
        })
    return out


def select_daily_signals(records: list[dict], cutoff: Optional[int] = None) -> list[dict]:
    """Primera señal por día NY en [08:00,11:00), lunes-viernes; empate por bar."""
    chosen: dict[str, tuple[tuple, dict]] = {}
    for s in records:
        t = s["confirmation_at"]
        if cutoff is not None and t > cutoff:
            continue
        if not r.in_ny_window(t):
            continue
        day = str(r.ny_date(t))
        key = (t, s["case_id"])
        if day not in chosen or key < chosen[day][0]:
            chosen[day] = (key, s)
    return [chosen[d][1] for d in sorted(chosen)]


def h1_reference_at(h1: dict, epoch: int) -> tuple[float, float]:
    """Rango de la última vela H1 cerrada antes de la entrada."""
    best_low = float(h1["low"][0])
    best_high = float(h1["high"][0])
    for j in range(h1["n"]):
        if int(h1["close_epoch"][j]) <= int(epoch):
            best_low = float(h1["low"][j])
            best_high = float(h1["high"][j])
        else:
            break
    return best_low, best_high


def run_signal_strategy(selected: list[dict], m15: dict, h1: dict,
                       assumptions: r.ExecutionAssumptions,
                       strict_60s: bool = False) -> list[dict]:
    trades = []
    for s in selected:
        entry_epoch = _next_open_epoch(m15, s["confirmation_at"])
        if entry_epoch is None:
            trades.append({"case_id": s["case_id"], "status": "SIN_ENTRADA",
                           "reason": "SIN_VELA_POSTERIOR", "direction": s["direction"],
                           "confirmation_epoch": s["confirmation_at"], "ambiguous": False,
                           "execution_assumption": assumptions.mode})
            continue
        low, high = h1_reference_at(h1, entry_epoch)
        res = r.execute_trade(
            direction=s["direction"], confirmation_epoch=s["confirmation_at"],
            h1_low=low, h1_high=high, m15=m15, assumptions=assumptions,
            strict_60s=strict_60s,
        )
        res["case_id"] = s["case_id"]
        res["direction_name"] = "BUY" if s["direction"] == 1 else "SELL"
        res["confirmation_epoch"] = s["confirmation_at"]
        res["born_at"] = None
        res["h1_touch_at"] = None
        res["zone_low"] = None
        res["zone_high"] = None
        trades.append(res)
    return trades


def _next_open_epoch(m15: dict, confirmation_epoch: int) -> Optional[int]:
    lo, hi = 0, m15["n"]
    while lo < hi:
        mid = (lo + hi) // 2
        if int(m15["close_epoch"][mid]) <= int(confirmation_epoch):
            lo = mid + 1
        else:
            hi = mid
    if lo >= m15["n"]:
        return None
    return int(m15["open_epoch"][lo])


def make_placebo(base: list[dict], seed: int = 4001) -> list[dict]:
    """Misma selección y horarios que `base`, dirección aleatoria 50/50."""
    rng = random.Random(seed)
    out = []
    for s in base:
        s2 = dict(s)
        s2["case_id"] = f"PLACEBO-{s['case_id']}"
        s2["direction"] = 1 if rng.random() < 0.5 else -1
        out.append(s2)
    return out