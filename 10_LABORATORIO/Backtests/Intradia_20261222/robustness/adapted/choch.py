"""CHoCH detector adapted from the ICT2 reference.

Adapted from 04_MOTOR_TECNICO/Estructura/CHOCH/Fuentes_ICT2/choch.py.ref
(see PROVENANCE.md for the exact git blob and SHA-256).

The reference uses a 20-bar swing extreme (shifted one bar) and 20/50 simple
moving averages for context; both are causal. The project's active lab
implementation (`choch_observacion.observe`) uses a different protected-BOS
profile; this adapted module is the .ref lineage and is used for independent
replication/tests.
"""
from __future__ import annotations

import pandas as pd

CHOCH_BULLISH = "CHOCH_BULLISH"
CHOCH_BEARISH = "CHOCH_BEARISH"


def detect_choch(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.copy().reset_index(drop=True)
    data["choch_signal"] = "NONE"

    data["last_swing_high"] = data["high"].rolling(20, min_periods=5).max().shift(1)
    data["last_swing_low"] = data["low"].rolling(20, min_periods=5).min().shift(1)

    bearish_context = data["close"].rolling(20).mean() < data["close"].rolling(50).mean()
    bullish_context = data["close"].rolling(20).mean() > data["close"].rolling(50).mean()

    bullish_break = data["close"] > data["last_swing_high"]
    bearish_break = data["close"] < data["last_swing_low"]

    data.loc[bearish_context & bullish_break, "choch_signal"] = CHOCH_BULLISH
    data.loc[bullish_context & bearish_break, "choch_signal"] = CHOCH_BEARISH
    return data


def choch_events(frame: pd.DataFrame) -> list[dict]:
    data = detect_choch(frame)
    events: list[dict] = []
    for idx, row in data.iterrows():
        signal = row["choch_signal"]
        if signal == "NONE":
            continue
        events.append(
            {
                "signal": signal,
                "direction": 1 if signal == CHOCH_BULLISH else -1,
                "bar_index": int(idx) if isinstance(idx, int) else None,
                "timestamp": idx,
            }
        )
    return events
