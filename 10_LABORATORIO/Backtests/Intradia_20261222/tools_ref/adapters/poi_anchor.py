"""Ancla narrativa de POI al TF padre (Brecha B, tesis 18) — adapter mínimo.

PROVENANCE
  source : 04_MOTOR_TECNICO/POI/Fuentes_ICT2/poi_anchor.py.ref
  commit : 5808c02 (rama jarvis/intradia-rentabilidad-20261222)
  blob   : (ver PROVENANCE.md — se calcula al empaquetar)
  deps   : stdlib only

Por qué no es un port literal: el .ref importa pandas y de engine.bos /
engine.bias.narrative, paquetes que no existen en este worktree (solo quedan
los .ref). DEFINICIONES_FASE8 exige "no adoptar dependencias pandas ni
ordinales de un solo marco". Este adapter conserva el contrato de decisión y
sustituye el detector por un índice de eventos inyectado (o un detección causal
mínima documentada como sustituta):

  True si en los TF padre hay un BOS/CHoCH en la MISMA dirección que `target`
  y cuyo instante real es <= al instante de la vela LTF i (anti look-ahead
  cross-TF: un H4 no comparte bar_index con un M15). Sin eventos padre -> True
  (no bloquea el historico, comportamiento historicofuente). window_n limita
  la ventana de eventos consultados.

Tiempos: epoch seconds (int), comparables entre marcos. No se usan ordinals
de índice ni pandas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Sequence

_HTF_PARENTS = ("D1", "H4", "H1")
_DIR_NUM = {1: 1, -1: -1, "BULLISH": 1, "BEARISH": -1, 1.0: 1, -1.0: -1}


@dataclass(frozen=True)
class ParentEvent:
    time: int                 # epoch s (instante de cierre/confirmación real)
    direction: int            # 1 alcista, -1 bajista
    kind: str                 # "BOS" / "CHOCH"
    tf: str

    def __post_init__(self) -> None:
        if self.direction not in (-1, 1):
            raise ValueError("direction debe ser 1 o -1")
        if self.kind not in ("BOS", "CHOCH"):
            raise ValueError("kind debe ser BOS o CHOCH")
        if self.tf not in _HTF_PARENTS:
            raise ValueError(f"tf padre no permitido: {self.tf!r}")


def _direction_to_num(direction) -> int:
    if isinstance(direction, bool):
        return 0
    if isinstance(direction, int):
        return 1 if direction > 0 else (-1 if direction < 0 else 0)
    if isinstance(direction, float):
        return _direction_to_num(int(direction)) if direction == int(direction) else 0
    return _DIR_NUM.get(str(direction).upper(), 0)


def build_htf_structure_index(events: Iterable[ParentEvent],
                             parents: Sequence[str] = _HTF_PARENTS) -> list[ParentEvent]:
    """Índice plano de eventos padre, ordenado por instante (estable).

    Los eventos sin instante van al final y no anclan (no se inventa tiempo).
    """
    kept = [e for e in events if e.tf in set(parents)]
    kept.sort(key=lambda e: (e.time is None, e.time if e.time is not None else 0))
    return kept


def make_htf_poi_fn(ltf_times: Sequence[int], htf_events: Iterable[ParentEvent],
                    parents: Sequence[str] = _HTF_PARENTS,
                    window_n: Optional[int] = 20):
    """Devuelve htf_poi_fn(i, target) -> bool.

    True si existe un evento padre de la misma dirección con time <= ltf_times[i]
    (y dentro de las últimas window_n, si window_n es entero > 0). Sin eventos
    de esa dirección -> True (no bloquea). Índice fuera de rango -> False.
    """
    events = build_htf_structure_index(htf_events, parents)
    by_dir: dict[int, list[ParentEvent]] = {1: [], -1: []}
    for event in events:
        if event.direction in by_dir:
            by_dir[event.direction].append(event)

    def htf_poi_fn(i: int, target) -> bool:
        tnum = _direction_to_num(target)
        if tnum == 0:
            return False
        if not by_dir[tnum]:
            return True  # sin eventos padre -> no bloquea (comportamiento fuente)
        if i < 0 or i >= len(ltf_times):
            return False
        ltf_t = int(ltf_times[i])
        prior = [e for e in by_dir[tnum] if e.time is not None and e.time <= ltf_t]
        if window_n:
            prior = prior[-window_n:]
        return bool(prior)

    return htf_poi_fn


def poi_present(ltf_times: Sequence[int], htf_events: Iterable[ParentEvent], i: int,
                target, parents: Sequence[str] = _HTF_PARENTS) -> bool:
    """Wrapper de anotación (poi_present) sin lógica propia de POI."""
    return bool(make_htf_poi_fn(ltf_times, htf_events, parents=parents)(i, target))


def detect_market_structure_minimal(bars: Sequence[object], lookback: int = 2) -> list[ParentEvent]:
    """Detección causal mínima de BOS (sustituta documentada de detect_market_structure).

    Cada barra i confirma el pivote j=i-lookback y emite como mucho un evento:
    BOS alcista si cierra por encima del máximo del pivote, BOS bajista si cierra
    por debajo del mínimo. Nada se emite antes de la barra de confirmación.
    Es un sustituto de laboratorio, no el detector legacy (que no está aquí).
    """
    events: list[ParentEvent] = []
    n = len(bars)
    for i in range(lookback * 2, n):
        j = i - lookback
        if j < lookback:
            continue
        window_high = [float(bars[k].high) for k in range(j - lookback, j + lookback + 1)]
        window_low = [float(bars[k].low) for k in range(j - lookback, j + lookback + 1)]
        close = float(bars[i].close)
        t = int(bars[i].time)
        if close > max(window_high):
            events.append(ParentEvent(time=t, direction=1, kind="BOS", tf="H4"))
        elif close < min(window_low):
            events.append(ParentEvent(time=t, direction=-1, kind="BOS", tf="H4"))
    return events