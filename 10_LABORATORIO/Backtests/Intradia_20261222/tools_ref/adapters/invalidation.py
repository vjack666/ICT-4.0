"""Invalidacion predefinida y explicita (B3) — port para Fase 8.

PROVENANCE
  source : 04_MOTOR_TECNICO/POI/Fuentes_ICT2/invalidation.py.ref
  commit : 5808c02 (rama jarvis/intradia-rentabilidad-20261222)
  blob   : (ver PROVENANCE.md — se calcula al empaquetar)
  swing  : 04_MOTOR_TECNICO/Estructura/BOS/Fuentes_ICT2/bos.py.ref::_swing_points
  deps   : stdlib only (dataclasses, typing) — sin pandas, numpy ni engine.*

Cambios vs el original (documentados, no silenciosos):
  1. El frame pandas (ltf_df.iloc[...], columnas high/low) se reemplaza por
     SeriesFrame (listas de high/low/close y opcionales bar_time). Mismo
     recorte "solo cerrado hasta el sweep".
  2. _swing_points se reimplementa sin pandas conservando la regla causal del
     .ref de bos.py: la vela j se confirma en j+lookback y se publica ahí
     (sin center=True, sin barras futuras), con ffill hasta la confirmación.
  3. Política Fase 8 (por defecto): NO TIMEOUT, NO DIRECTION_FLIP,
     NO TOPDOWN_VETO y NO OPPOSITE_SWING_BREAK. La condición se fija al nacer:
     el borde opuesto del toque H1 (L para longs, U para shorts). Esto sigue
     DEFINICIONES_FASE8: "fijar la condición al nacer; no adoptar su timeout
     fijo, veto heredado ni componentes de ejecución".
  4. build_rules_source() reproduce el comportamiento del .ref (TIMEOUT +
     OPPOSITE_SWING_BREAK opcional) solo para comparación de regresión; no se
     usa en la ruta Fase 8.

Anti look-ahead: build_rules_fase8() recibe los extremos del toque H1 ya
cerrados; check_invalidation() sólo mira la vela i (close/high/low), nunca i+1.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Optional, Sequence


# --------------------------------------------------------------------------- #
# Frame mínimo (sustituto del DataFrame pandas del .ref)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class SeriesFrame:
    """Barras cerradas con high/low/close y opcional bar_time (epoch s)."""

    high: Sequence[float]
    low: Sequence[float]
    close: Sequence[float]
    bar_time: Optional[Sequence[object]] = None

    def __len__(self) -> int:
        return len(self.high)

    def closed_upto(self, idx: int) -> "SeriesFrame":
        """Solo la porción cerrada hasta e idx (inclusive)."""
        if idx < 0:
            raise ValueError("idx negativo")
        if idx >= len(self):
            idx = len(self) - 1
        times = None if self.bar_time is None else list(self.bar_time[: idx + 1])
        return SeriesFrame(
            high=list(self.high[: idx + 1]),
            low=list(self.low[: idx + 1]),
            close=list(self.close[: idx + 1]),
            bar_time=times,
        )


# --------------------------------------------------------------------------- #
# Swings (misma regla causal que bos.py.ref::_swing_points, sin pandas)
# --------------------------------------------------------------------------- #
def _ffill(values: Sequence[Optional[float]]) -> list[Optional[float]]:
    out: list[Optional[float]] = []
    last: Optional[float] = None
    for value in values:
        if value is not None:
            last = value
        out.append(last)
    return out


def _swing_points(highs: Sequence[float], lows: Sequence[float],
                  lookback: int = 2) -> tuple[list[Optional[float]], list[Optional[float]]]:
    """Pivots causales: j es swing cuando las lookback barras a cada lado están cerradas.

    Se publica en la barra de confirmación j+lookback (nunca antes). Equivale a
    bos.py.ref::_swing_points sin center=True ni indicadores futuros.
    """
    n = len(highs)
    raw_high: list[Optional[float]] = [None] * n
    raw_low: list[Optional[float]] = [None] * n
    for conf in range(lookback * 2, n):
        j = conf - lookback
        if j < lookback:
            continue
        window_high = highs[j - lookback: j + lookback + 1]
        window_low = lows[j - lookback: j + lookback + 1]
        if highs[j] >= max(window_high):
            raw_high[conf] = highs[j]
        if lows[j] <= min(window_low):
            raw_low[conf] = lows[j]
    return _ffill(raw_high), _ffill(raw_low)


def _opposite_swing_level(ltf: SeriesFrame, sweep_idx: int,
                          direction: int, lookback: int = 2) -> Optional[float]:
    """Nivel del swing opuesto confirmado cerrado hasta el sweep (o None)."""
    upto = ltf.closed_upto(sweep_idx)
    if len(upto) < 3:
        return None
    swing_high, swing_low = _swing_points(upto.high, upto.low, lookback)
    if direction == 1:
        vals = [v for v in swing_low if v is not None]
        return float(vals[-1]) if vals else None
    if direction == -1:
        vals = [v for v in swing_high if v is not None]
        return float(vals[-1]) if vals else None
    return None


# --------------------------------------------------------------------------- #
# Reglas
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class InvalidationRule:
    """Condicion de muerte predefinida para el expediente de la senal."""

    kind: str  # OPPOSITE_BOUNDARY | TIMEOUT | OPPOSITE_SWING_BREAK
    level: Optional[float] = None       # nivel de ruptura
    deadline_idx: Optional[int] = None  # i maximo antes de timeout
    descr: str = ""
    direction: int = 0                  # direccion del setup


def build_rules_fase8(*, direction: int, touch_idx: int, touch_high: float,
                     touch_low: float, touch_time: Optional[object] = None,
                     lookback: int = 2, ltf: Optional[SeriesFrame] = None) -> list[InvalidationRule]:
    """Congela la invalidacion en el nacimiento del caso (Fase 8).

    La condicion es el borde opuesto del toque H1, tomado de la vela que toca:
    long -> se invalida si cierra por debajo del minimo del toque; short ->
    por encima del maximo del toque. No hay timeout, no hay veto heredado y no
    se recalcula con barras posteriores. Si se pasa ``ltf`` y ``touch_idx`` no
    coincide con el último bar, se ignora ltf a proposito: el nivel viene del
    toque, no de un swing derivado del futuro.
    """
    if direction not in (-1, 1):
        raise ValueError("direction debe ser +1 (long) o -1 (short)")
    if touch_high < touch_low:
        raise ValueError("touch_high debe ser >= touch_low")
    level = float(touch_low if direction == 1 else touch_high)
    return [InvalidationRule(
        kind="OPPOSITE_BOUNDARY",
        level=level,
        deadline_idx=None,
        descr=(
            f"Fase 8: cierre por debajo del minimo del toque H1 {level}"
            if direction == 1 else
            f"Fase 8: cierre por encima del maximo del toque H1 {level}"
        ),
        direction=int(direction),
    )]


def build_rules_source(*, direction: int, sweep_idx: int, sweep_time: Any,
                      ltf: SeriesFrame, htf: Any = None, htf_name: Optional[str] = None,
                      cfg: Any = None, lookback: int = 2) -> list[InvalidationRule]:
    """Comportamiento del .ref (solo comparación): TIMEOUT + OPPOSITE_SWING_BREAK opcional.

    Se mantiene para regresión y para auditar que la politica Fase 8 no hereda
    el timeout fijo ni el veto. No se usa por defecto.
    """
    cfg = cfg or _SourceConfig()
    rules: list[InvalidationRule] = []

    bos_gap = getattr(cfg, "bos_gap", None)
    eff_bos_gap = bos_gap if bos_gap is not None else 40
    deadline = sweep_idx + max(getattr(cfg, "displace_gap", 6), eff_bos_gap)
    rules.append(InvalidationRule(
        kind="TIMEOUT",
        deadline_idx=deadline,
        descr=f"timeout si i-sweep_idx supera {deadline}",
    ))

    if getattr(cfg, "invalidate_on_opposite_swing", False):
        level = _opposite_swing_level(ltf, sweep_idx, direction, lookback)
        if level is not None:
            rules.append(InvalidationRule(
                kind="OPPOSITE_SWING_BREAK",
                level=float(level),
                direction=int(direction),
                descr=(
                    f"precio cierra mas alla del swing opuesto "
                    f"{'low' if direction == 1 else 'high'} {level}"
                ),
            ))
    return rules


@dataclass
class _SourceConfig:
    """Espejo mínimo de SequenceConfig para build_rules_source()."""

    displace_gap: int = 6
    bos_gap: Optional[int] = 40
    invalidate_on_opposite_swing: bool = False


def check_invalidation(rules: Iterable[InvalidationRule], bar: Any, i: int) -> Optional[InvalidationRule]:
    """Evalua las reglas contra la vela i. Devuelve la regla que mata, o None.

    Solo mira cierre/extremos de la barra i (nunca i+1). Para OPPOSITE_BOUNDARY
    y OPPOSITE_SWING_BREAK compara el cierre de la vela contra el nivel
    congelado. Para TIMEOUT, i > deadline_idx.
    """
    if not rules:
        return None
    meta = getattr(bar, "meta", None) or {}
    close = float(meta.get("close", "nan"))
    for rule in rules:
        if rule.kind == "TIMEOUT":
            if rule.deadline_idx is not None and i > rule.deadline_idx:
                return rule
        elif rule.kind in ("OPPOSITE_BOUNDARY", "OPPOSITE_SWING_BREAK"):
            if rule.level is None:
                continue
            if rule.direction == 1 and close < rule.level:
                return rule
            if rule.direction == -1 and close > rule.level:
                return rule
        # DIRECTION_FLIP / TOPDOWN_VETO (solo documentados en el .ref) se
        # evaluan en el contexto HTF, no contra la vela aislada.
        continue
    return None


def check_bar_only(rule: InvalidationRule, bar: Any) -> Optional[InvalidationRule]:
    """Atajo para una vela concreta sin índice (equivale a check_invalidation con i)."""
    return check_invalidation([rule], bar, 0)