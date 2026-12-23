"""
Receta Fase 8 congelada, implementada sobre la captura M15/H1/H4/D1 disponibles.

Modo: OBSERVE_ONLY_NO_ORDER. No genera órdenes ni autoriza entradas.

Supuestos explícitos (ver ASSUMPTIONS.md):
  A1  El epoch del bróker se interpreta como UTC+2 fijo (offset observado 7200 s,
      historical_utc_conversion=NOT_CERTIFIED). UTC = broker_epoch - 7200.
  A2  Las OHLC M15/H1/H4 son bid. El ask se modela como bid + SPREAD_PIPS (0.5 pip,
      supuesto de laboratorio; no hay bid/ask secuenciado).
  A3  La ejecución canónica exige cotización <= 60 s después del cierre M15. Con
      datos M15 esa cotización no existe: modo estricto = 0 entradas (BLOQUEO).
  A4  Aproximación no certificada: entrada en el open de la siguiente vela M15
      (primera cotización M15 disponible; puede ser hasta 15 min después del
      cierre), salidas con stop/objetivo usando high/low de la vela y comisión
      7 USD/lot ida y vuelta + 0.1 pip por lado (supuesto, no tarifa acreditada).
  A5  Sin volumen, sin calendario del servidor y sin ticks. No se rellena nada.

La función build_cases(..., cutoff=...) es la misma ejecución con un corte
cronológico: se usa para las pruebas de prefijo y para el walk-forward.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Optional

import numpy as np

PIP = 0.0001
UNIT = 0.00001  # precisión de cotización
SLIPPAGE_UNITS = 1          # 0.1 pip por lado
COMMISSION_UNITS = 7        # 7 USD / 100000 EUR = 0.00007 = 7 unidades
SPREAD_PIPS = 0.5
SPREAD_UNITS = int(round(SPREAD_PIPS * PIP / UNIT))  # 50 unidades
NY_WINDOW_START = (8, 0)
NY_WINDOW_END = (11, 0)
TIME_EXIT_HOUR = 16

CAPTURE_ID = "fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e"
BROKER_OFFSET_SECONDS = 7200
TZ = "America/New_York"


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------

def _frame(rows: list[dict], broker_offset_seconds: int = 0) -> dict:
    """Convierte filas de captura a arrays ordenados por open, en UTC."""
    rows = sorted(rows, key=lambda r: int(r["open_broker_epoch"]))
    off = int(broker_offset_seconds)

    def utc(epoch: int) -> int:
        return int(epoch) - off

    out = {
        "open_epoch": np.array([utc(r["open_broker_epoch"]) for r in rows], dtype=np.int64),
        "close_epoch": np.array([utc(r["closed_by_broker_epoch"]) for r in rows], dtype=np.int64),
        "open": np.array([float(r["open"]) for r in rows], dtype=float),
        "high": np.array([float(r["high"]) for r in rows], dtype=float),
        "low": np.array([float(r["low"]) for r in rows], dtype=float),
        "close": np.array([float(r["close"]) for r in rows], dtype=float),
    }
    out["n"] = len(rows)
    return out


def load_capture(path: str | Path, broker_offset_seconds: int = BROKER_OFFSET_SECONDS) -> dict:
    raw = Path(path).read_bytes()
    payload = json.loads(raw)
    frames = {name: _frame(payload["frames"][name]["rows"], broker_offset_seconds)
              for name in ("D1", "H4", "H1", "M15")}
    return {
        "path": str(path),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "metadata": {k: v for k, v in payload.items() if k != "frames"},
        "frames": frames,
        "broker_offset_seconds": int(broker_offset_seconds),
    }


def to_utc(epoch: int, offset_seconds: int = BROKER_OFFSET_SECONDS) -> int:
    return int(epoch) - int(offset_seconds)


def ny_datetime(epoch_utc: int) -> datetime:
    from zoneinfo import ZoneInfo
    return datetime.fromtimestamp(int(epoch_utc), tz=ZoneInfo(TZ))


def ny_time(epoch_utc: int) -> tuple[int, int]:
    d = ny_datetime(epoch_utc)
    return d.hour, d.minute


def ny_date(epoch_utc: int):
    return ny_datetime(epoch_utc).date()


def in_ny_window(epoch_utc: int,
                 start=NY_WINDOW_START, end=NY_WINDOW_END) -> bool:
    d = ny_datetime(epoch_utc)
    if d.weekday() >= 5:
        return False
    minutes = d.hour * 60 + d.minute
    return start[0] * 60 + start[1] <= minutes < end[0] * 60 + end[1]


def exit_window_epoch(day, hour: int = TIME_EXIT_HOUR) -> int:
    """Epoch UTC de las 16:00 NY de una fecha NY (con DST real)."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(TZ)
    wall = datetime(day.year, day.month, day.day, hour, 0, tzinfo=tz)
    return int(wall.astimezone(timezone.utc).timestamp())


# ---------------------------------------------------------------------------
# Estructura H4: swings, BOS y FVG
# ---------------------------------------------------------------------------

def detect_swings(high: np.ndarray, low: np.ndarray, left: int = 2, right: int = 2):
    """Pivotes confirmados con cola derecha `right` (causal al cerrar la vela)."""
    n = len(high)
    sh = np.zeros(n, dtype=bool)
    sl = np.zeros(n, dtype=bool)
    for i in range(left, n - right):
        window_high = high[i - left:i + right + 1]
        window_low = low[i - left:i + right + 1]
        if high[i] == window_high.max() and np.sum(window_high == high[i]) == 1:
            sh[i] = True
        if low[i] == window_low.min() and np.sum(window_low == low[i]) == 1:
            sl[i] = True
    return sh, sl


def detect_h4_structure(h4: dict, swing_left: int = 2, swing_right: int = 2):
    """Devuelve BOS y FVG de H4 con su linaje y mitigación.

    BOS: cierre rompe el swing máximo/mínimo confirmado más reciente no superado.
    FVG: impulso de 3 velas (low[i] > high[i-2] alcista; high[i] < low[i-2] bajista).
    Mitigación: primer cierre más allá del borde lejano (close < low en alcista,
    close > high en bajista).
    """
    high, low, close = h4["high"], h4["low"], h4["close"]
    n = h4["n"]
    sh, sl = detect_swings(high, low, swing_left, swing_right)

    bos: list[dict] = []
    last_sh = -math.inf
    last_sl = math.inf
    for i in range(n):
        if i - 2 >= 0:
            if sh[i - 2]:
                last_sh = max(last_sh, float(high[i - 2]))
            if sl[i - 2]:
                last_sl = min(last_sl, float(low[i - 2]))
        if i < 2:
            continue
        if close[i] > last_sh:
            bos.append({"bar": i, "direction": 1, "level": float(last_sh),
                        "epoch": int(h4["close_epoch"][i]),
                        "bos_id": f"BOS-H4-{i}"})
            last_sh = float(high[i])
        elif close[i] < last_sl:
            bos.append({"bar": i, "direction": -1, "level": float(last_sl),
                        "epoch": int(h4["close_epoch"][i]),
                        "bos_id": f"BOS-H4-{i}"})
            last_sl = float(low[i])

    fvg: list[dict] = []
    for i in range(2, n):
        if low[i] > high[i - 2]:
            fvg.append({"bar": i, "direction": 1, "low": float(high[i - 2]),
                        "high": float(low[i]), "epoch": int(h4["close_epoch"][i]),
                        "fvg_id": f"FVG-H4-{i}"})
        elif high[i] < low[i - 2]:
            fvg.append({"bar": i, "direction": -1, "low": float(low[i - 2]),
                        "high": float(high[i]), "epoch": int(h4["close_epoch"][i]),
                        "fvg_id": f"FVG-H4-{i}"})

    # Mitigación por FVG (primer cierre más allá del borde lejano).
    for f in fvg:
        mit = None
        for k in range(f["bar"] + 1, n):
            if f["direction"] == 1 and close[k] < f["low"]:
                mit = k
                break
            if f["direction"] == -1 and close[k] > f["high"]:
                mit = k
                break
        f["mitigated_bar"] = mit

    # Último BOS de cada sentido como límite de impulso.
    last_by_dir = {1: -1, -1: -1}

    # Enlace BOS -> FVG activo del mismo impulso (el más reciente eligible).
    pairs: list[dict] = []
    for b in bos:
        limit = last_by_dir[-b["direction"]]
        best = None
        for f in fvg:
            if f["direction"] != b["direction"]:
                continue
            if f["bar"] > b["bar"]:
                continue
            if f["bar"] <= limit:
                continue
            if f["mitigated_bar"] is not None and f["mitigated_bar"] <= b["bar"]:
                continue
            if best is None or f["bar"] > best["bar"]:
                best = f
        if best is not None:
            pairs.append({"bos": b, "fvg": best})
        last_by_dir[b["direction"]] = max(last_by_dir[b["direction"]], b["bar"])

    return {"bos": bos, "fvg": fvg, "pairs": pairs, "swings": {"high": sh, "low": sl}}


def case_id(zone_low: float, zone_high: float, direction: int, bos_epoch: int) -> str:
    key = f"{zone_low:.5f}|{zone_high:.5f}|{direction}|{int(bos_epoch)}"
    return "F8-" + hashlib.sha256(key.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Ciclo de vida del caso: H1 touch, M15 confirm/invalidar
# ---------------------------------------------------------------------------

def _first_h1_touch(h1: dict, birth_epoch: int, low: float, high: float) -> Optional[int]:
    """Primer H1 cerrado estrictamente después del nacimiento con solape [L,U]."""
    close_epoch = h1["close_epoch"]
    low_a, high_a = h1["low"], h1["high"]
    for j in range(h1["n"]):
        if int(close_epoch[j]) <= int(birth_epoch):
            continue
        if low_a[j] <= high and high_a[j] >= low:
            return j
    return None


def build_cases(h4: dict, h1: dict, m15: dict, cutoff: Optional[int] = None) -> list[dict]:
    """Construye casos y sus estados finales sin mirar el futuro del corte.

    cutoff=None -> muestra completa. cutoff=T -> solo velas con cierre <= T;
    los casos sin resolver quedan PENDIENTE_CUTOFF.
    """
    structure = detect_h4_structure(h4)
    cases: list[dict] = []

    for pair in structure["pairs"]:
        bos = pair["bos"]
        fvg = pair["fvg"]
        direction = int(bos["direction"])
        low, high = float(fvg["low"]), float(fvg["high"])
        born = int(bos["epoch"])
        if cutoff is not None and born > cutoff:
            continue
        cid = case_id(low, high, direction, born)

        touch_j = _first_h1_touch(h1, born, low, high)
        rule = {
            "kind": "ZONA_INVALIDADA",
            "level": low if direction == 1 else high,
            "direction": direction,
            "born_at": born,
        }

        touch_epoch = int(h1["close_epoch"][touch_j]) if touch_j is not None else None
        state = "PENDIENTE"
        confirmation_bar = None
        invalidated_at = None
        m15_start = 0
        # Primera vela M15 con cierre posterior al nacimiento.
        closes = m15["close_epoch"]
        # búsqueda binaria del primer cierre > born
        lo, hi = 0, m15["n"]
        while lo < hi:
            mid = (lo + hi) // 2
            if int(closes[mid]) <= born:
                lo = mid + 1
            else:
                hi = mid
        m15_start = lo

        for k in range(m15_start, m15["n"]):
            t = int(closes[k])
            if cutoff is not None and t > cutoff:
                break
            c = float(m15["close"][k])
            if direction == 1:
                invalidated = c < rule["level"]
                confirmed = c > high
            else:
                invalidated = c > rule["level"]
                confirmed = c < low
            if invalidated:
                state = "INVALIDADO"
                invalidated_at = t
                break
            if confirmed and touch_epoch is not None and t > touch_epoch:
                state = "CONFIRMADO"
                confirmation_bar = k
                break

        if touch_j is None and state == "PENDIENTE":
            state = "SIN_EVIDENCIA" if cutoff is None else "PENDIENTE_CUTOFF"

        cases.append({
            "case_id": cid,
            "direction": direction,
            "zone_low": low,
            "zone_high": high,
            "born_at": born,
            "bos_h4_id": bos["bos_id"],
            "fvg_id": fvg["fvg_id"],
            "h1_touch_index": touch_j,
            "h1_touch_at": touch_epoch,
            "h1_low": float(h1["low"][touch_j]) if touch_j is not None else None,
            "h1_high": float(h1["high"][touch_j]) if touch_j is not None else None,
            "state": state,
            "confirmation_at": int(m15["close_epoch"][confirmation_bar]) if confirmation_bar is not None else None,
            "confirmation_bar": confirmation_bar,
            "invalidated_at": invalidated_at,
            "in_ny_window": bool(touch_epoch is not None and in_ny_window(touch_epoch)),
        })

    cases.sort(key=lambda c: (c["born_at"], c["case_id"]))
    return cases


def select_daily(cases: list[dict], cutoff: Optional[int] = None) -> list[dict]:
    """Primera confirmación por día NY en [08:00,11:00), lunes-viernes.

    Empate: menor case_id lexicográfico. Un intento por día, sin sustitución.
    """
    chosen: dict[str, tuple[tuple, dict]] = {}
    for c in cases:
        if c["state"] != "CONFIRMADO":
            continue
        t = c["confirmation_at"]
        if cutoff is not None and t > cutoff:
            continue
        if not in_ny_window(t):
            continue
        day = str(ny_date(t))
        key = (t, c["case_id"])
        if day not in chosen or key < chosen[day][0]:
            chosen[day] = (key, c)
    return [chosen[d][1] for d in sorted(chosen)]


# ---------------------------------------------------------------------------
# Ejecución
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ExecutionAssumptions:
    mode: str                 # "STRICT_60S" o "APPROX_NEXT_M15_OPEN"
    spread_units: int = SPREAD_UNITS
    slippage_units: int = SLIPPAGE_UNITS
    commission_units: int = COMMISSION_UNITS
    bid_ask_sequenced: bool = False
    utc_certified: bool = False


def _ref_h1_bar(h1: dict, entry_epoch: int, fallback_index: int) -> tuple[float, float]:
    """Rango H1 de referencia: última vela cerrada antes de la entrada."""
    best = (float(h1["low"][0]), float(h1["high"][0]))
    for j in range(h1["n"]):
        if int(h1["close_epoch"][j]) <= int(entry_epoch):
            best = (float(h1["low"][j]), float(h1["high"][j]))
        else:
            break
    return best


def execute_trade(
    *,
    direction: int,
    confirmation_epoch: int,
    h1_low: Optional[float],
    h1_high: Optional[float],
    m15: dict,
    assumptions: ExecutionAssumptions,
    strict_60s: bool = False,
) -> dict:
    """Simula una entrada/salida con las reglas congeladas.

    Devuelve un registro plano. No decide entre escenarios favorables: si una
    vela toca stop y objetivo, conserva stop-first como primario y objetivo-first
    como escenario alternativo, y marca AMBIGUO.
    """
    if assumptions.mode == "STRICT_60S":
        # Sin ticks, la primera cotización M15 posterior está >= 900 s después.
        return {"status": "SIN_ENTRADA", "reason": "SIN_COTIZACION_EJECUTABLE_EN_60S",
                "entry_epoch": None, "exit_epoch": None, "net_r": None,
                "ambiguous": False, "execution_assumption": assumptions.mode}

    # Entrada: siguiente open M15 posterior al cierre de confirmación.
    closes = m15["close_epoch"]
    opens = m15["open_epoch"]
    lo, hi = 0, m15["n"]
    while lo < hi:
        mid = (lo + hi) // 2
        if int(closes[mid]) <= int(confirmation_epoch):
            lo = mid + 1
        else:
            hi = mid
    entry_j = lo
    if entry_j >= m15["n"]:
        return {"status": "SIN_ENTRADA", "reason": "SIN_VELA_POSTERIOR",
                "entry_epoch": None, "exit_epoch": None, "net_r": None,
                "ambiguous": False, "execution_assumption": assumptions.mode}
    entry_epoch = int(opens[entry_j])
    if entry_epoch - int(confirmation_epoch) > 60:
        # En la aproximación se acepta, pero se declara la desviación.
        pass

    if h1_low is None or h1_high is None:
        h1_low, h1_high = _ref_h1_bar(m15, entry_epoch, 0)

    spread = assumptions.spread_units * UNIT
    slip = assumptions.slippage_units * UNIT
    commission = assumptions.commission_units * UNIT

    if direction == 1:
        entry = float(m15["open"][entry_j]) + spread + slip
        stop = float(h1_low) - PIP
        risk = entry - stop
        if risk <= 0:
            return {"status": "SIN_ENTRADA", "reason": "RIESGO_NO_POSITIVO",
                    "entry_epoch": entry_epoch, "exit_epoch": None, "net_r": None,
                    "ambiguous": False, "execution_assumption": assumptions.mode}
        target = entry + 2 * risk
    else:
        entry = float(m15["open"][entry_j]) - slip
        stop = float(h1_high) + PIP
        risk = stop - entry
        if risk <= 0:
            return {"status": "SIN_ENTRADA", "reason": "RIESGO_NO_POSITIVO",
                    "entry_epoch": entry_epoch, "exit_epoch": None, "net_r": None,
                    "ambiguous": False, "execution_assumption": assumptions.mode}
        target = entry - 2 * risk

    exit_epoch = exit_window_epoch(ny_date(confirmation_epoch), TIME_EXIT_HOUR)
    exit_epoch = max(exit_epoch, entry_epoch)

    primary = None
    target_first = None
    ambiguous = False
    last_close_epoch = int(m15["close_epoch"][-1])

    for k in range(entry_j, m15["n"]):
        t_open = int(opens[k])
        t_close = int(closes[k])
        if t_open >= exit_epoch:
            # Primer open >= 16:00 NY (o la vela que contiene el corte).
            px = float(m15["open"][k])
            if direction == 1:
                exit_px = px - slip
            else:
                exit_px = px + spread + slip
            primary = {"status": "RESUELTO", "reason": "CIERRE_HORARIO",
                       "exit_epoch": t_open, "exit_price": exit_px,
                       "net_r": (direction * (exit_px - entry) - commission) / risk}
            break
        if t_close > last_close_epoch:
            continue
        high = float(m15["high"][k])
        low = float(m15["low"][k])
        if direction == 1:
            stop_hit = low <= stop
            target_hit = high >= target
            if stop_hit:
                px = stop - slip
                res = {"status": "RESUELTO", "reason": "STOP", "exit_epoch": t_close,
                       "exit_price": px, "net_r": (direction * (px - entry) - commission) / risk}
                if target_hit:
                    ambiguous = True
                    target_first = {"status": "RESUELTO", "reason": "OBJETIVO",
                                    "exit_epoch": t_close, "exit_price": target,
                                    "net_r": (direction * (target - entry) - commission) / risk}
                primary = res
                break
            if target_hit:
                primary = {"status": "RESUELTO", "reason": "OBJETIVO", "exit_epoch": t_close,
                           "exit_price": target,
                           "net_r": (direction * (target - entry) - commission) / risk}
                break
        else:
            stop_hit = high >= stop
            target_hit = low <= target
            if stop_hit:
                px = stop + slip
                res = {"status": "RESUELTO", "reason": "STOP", "exit_epoch": t_close,
                       "exit_price": px, "net_r": (direction * (px - entry) - commission) / risk}
                if target_hit:
                    ambiguous = True
                    target_first = {"status": "RESUELTO", "reason": "OBJETIVO",
                                    "exit_epoch": t_close, "exit_price": target,
                                    "net_r": (direction * (target - entry) - commission) / risk}
                primary = res
                break
            if target_hit:
                primary = {"status": "RESUELTO", "reason": "OBJETIVO", "exit_epoch": t_close,
                           "exit_price": target,
                           "net_r": (direction * (target - entry) - commission) / risk}
                break

    if primary is None:
        if exit_epoch <= last_close_epoch:
            # Cierre horario dentro de la muestra: usar el cierre de la vela que
            # contiene la hora de salida (supuesto de primera cotización).
            for k in range(entry_j, m15["n"]):
                if int(closes[k]) >= exit_epoch:
                    px = float(m15["close"][k])
                    if direction == 1:
                        exit_px = px - slip
                    else:
                        exit_px = px + spread + slip
                    primary = {"status": "RESUELTO", "reason": "CIERRE_HORARIO",
                               "exit_epoch": int(closes[k]), "exit_price": exit_px,
                               "net_r": (direction * (exit_px - entry) - commission) / risk}
                    break
        if primary is None:
            return {"status": "SALIDA_INDETERMINADA",
                    "reason": "SIN_COTIZACION_PARA_CIERRE_HORARIO",
                    "entry_epoch": entry_epoch, "exit_epoch": None, "net_r": None,
                    "ambiguous": ambiguous, "execution_assumption": assumptions.mode}

    out = dict(primary)
    out.update({
        "case_id": None,
        "direction": direction,
        "entry_epoch": entry_epoch,
        "entry_price": entry,
        "stop": stop,
        "target": target,
        "risk_price": risk,
        "ambiguous": ambiguous,
        "target_first_net_r": None if target_first is None else target_first["net_r"],
        "execution_assumption": assumptions.mode,
        "spread_units": assumptions.spread_units,
        "slippage_units": assumptions.slippage_units,
        "commission_units": assumptions.commission_units,
        "bid_ask_sequenced": assumptions.bid_ask_sequenced,
        "utc_certified": assumptions.utc_certified,
    })
    return out


def run_strategy(cases: list[dict], selected: list[dict], m15: dict, h1: dict,
                 assumptions: ExecutionAssumptions, strict_60s: bool = False) -> list[dict]:
    trades = []
    for c in selected:
        if strict_60s:
            res = execute_trade(direction=c["direction"], confirmation_epoch=c["confirmation_at"],
                               h1_low=c["h1_low"], h1_high=c["h1_high"], m15=m15,
                               assumptions=assumptions, strict_60s=True)
        else:
            res = execute_trade(direction=c["direction"], confirmation_epoch=c["confirmation_at"],
                               h1_low=c["h1_low"], h1_high=c["h1_high"], m15=m15,
                               assumptions=assumptions, strict_60s=False)
        res["case_id"] = c["case_id"]
        res["direction_name"] = "BUY" if c["direction"] == 1 else "SELL"
        res["born_at"] = c["born_at"]
        res["h1_touch_at"] = c["h1_touch_at"]
        res["confirmation_epoch"] = c["confirmation_at"]
        res["zone_low"] = c["zone_low"]
        res["zone_high"] = c["zone_high"]
        trades.append(res)
    return trades


# ---------------------------------------------------------------------------
# Utilidades de métricas
# ---------------------------------------------------------------------------

def metrics_from_trades(trades: list[dict], days) -> dict:
    resolved = [t for t in trades if t.get("status") == "RESUELTO" and t.get("net_r") is not None]
    r = np.array([float(t["net_r"]) for t in resolved], dtype=float)
    n = len(r)
    wins = r[r > 0]
    losses = r[r < 0]
    gross_win = float(wins.sum()) if len(wins) else 0.0
    gross_loss = float(-losses.sum()) if len(losses) else 0.0
    pf = gross_win / gross_loss if gross_loss > 0 else (math.inf if gross_win > 0 else 0.0)
    cumulative = np.cumsum(r) if n else np.array([])
    max_dd = 0.0
    if n:
        peak = -math.inf
        for x in cumulative:
            peak = max(peak, float(x))
            max_dd = min(max_dd, float(x) - peak)
    if isinstance(days, int):
        exposure = (len(trades) / days) if days > 0 else 0.0
    else:
        exposure = (len(trades) / len(set(days))) if days and len(set(days)) else 0.0
    return {
        "trades_selected": len(trades),
        "trades_resolved": n,
        "trades_ambiguous": sum(1 for t in trades if t.get("ambiguous")),
        "sum_net_r": float(r.sum()) if n else 0.0,
        "mean_net_r": float(r.mean()) if n else 0.0,
        "median_net_r": float(np.median(r)) if n else 0.0,
        "win_rate": float((r > 0).mean()) if n else 0.0,
        "profit_factor": pf,
        "max_drawdown_r": float(-max_dd),
        "best_net_r": float(r.max()) if n else 0.0,
        "worst_net_r": float(r.min()) if n else 0.0,
        "exposure_trades_per_day": exposure,
    }


def bootstrap_weeks(trades: list[dict], seed: int = 4001, reps: int = 10000,
                   alpha: float = 0.05) -> dict:
    """Bootstrap de semanas completas NY (incluidas vacías), igual n por réplica."""
    import random
    from datetime import timedelta

    by_week: dict[tuple[int, int], list[float]] = {}
    days = set()
    for t in trades:
        if t.get("status") != "RESUELTO" or t.get("net_r") is None:
            continue
        d = ny_date(int(t["confirmation_epoch"]))
        days.add(d)
        iso = d.isocalendar()
        by_week.setdefault((iso.year, iso.week), []).append(float(t["net_r"]))

    if not days:
        return {"reps_requested": reps, "valid_reps": 0, "empty_reps": reps,
                "note": "SIN_OPERACIONES_RESUELTAS"}

    # todas las semanas calendario del rango, incluidas vacías
    start, end = min(days), max(days)
    week_set = set()
    d = start
    while d <= end:
        iso = d.isocalendar()
        week_set.add((iso.year, iso.week))
        d += timedelta(days=1)
    weeks = sorted(week_set)
    rng = random.Random(seed)
    means = []
    empty = 0
    for _ in range(reps):
        sample = [rng.choice(weeks) for _ in weeks]
        vals: list[float] = []
        for w in sample:
            vals.extend(by_week.get(w, []))
        if not vals:
            empty += 1
            continue
        means.append(sum(vals) / len(vals))
    if not means:
        return {"reps_requested": reps, "valid_reps": 0, "empty_reps": empty,
                "note": "PRECISION_INSUFICIENTE"}
    means_sorted = sorted(means)
    lo = means_sorted[int((alpha / 2) * len(means_sorted))]
    hi = means_sorted[int((1 - alpha / 2) * len(means_sorted)) - 1]
    return {
        "reps_requested": reps, "valid_reps": len(means), "empty_reps": empty,
        "seed": seed, "alpha": alpha, "weeks_in_sample": len(weeks),
        "mean_ci_lower": lo, "mean_ci_upper": hi,
        "includes_zero": lo <= 0 <= hi,
        "method": "weeks_complete_resampled_with_replacement_equal_number",
    }