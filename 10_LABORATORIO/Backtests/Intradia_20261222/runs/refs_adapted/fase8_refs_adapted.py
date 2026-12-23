"""
Adaptación al worktree de las referencias .ref de Fase 8.

Fuente original (NO modificada):
  04_MOTOR_TECNICO/POI/Fuentes_ICT2/lineage.py.ref
  04_MOTOR_TECNICO/POI/Fuentes_ICT2/poi_anchor.py.ref
  04_MOTOR_TECNICO/POI/Fuentes_ICT2/invalidation.py.ref
  04_MOTOR_TECNICO/Multitemporal/Fuentes_ICT3/ict3_contract.py.ref
  03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref

Commit de trabajo: 270ddcf41cb32dab284e6df93347c75ab3666861
Rama: jarvis/intradia-rentabilidad-20261222

Reglas de esta adaptación:
  * lineage.py.ref, ict3_contract.py.ref y freshness.py.ref se EJECUTAN VERBATIM
    (exec del texto original) tras verificar su sha256. No se edita nada.
  * poi_anchor.py.ref se adapta a epochs enteros sin pandas: misma regla
    (evento padre con time <= tiempo de la vela LTF, misma dirección), pero
    sin depender de engine.bos / engine.bias.narrative. Se documenta el cambio.
  * invalidation.py.ref se adapta a Fase 8: se congela la condición de
    invalidación en el nacimiento (cierre más allá de U/L del sentido contrario),
    SIN timeout heredado, SIN veto heredado y SIN OPPOSITE_SWING_BREAK del .ref.
    check_invalidation solo recibe la vela actual.
  * ict3_contract.py.ref se usa tal cual para el bloque observacional y se
    añade un envoltorio Fase 8 que exige entry_authorized=false, mode
    OBSERVE_ONLY_NO_ORDER y las claves causales del caso.
  * freshness.py.ref se ejecuta verbatim; el informe de Fase 8 añade las banderas
    de certificación (siempre false) sin alterar el clasificador.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import types
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional

REPO = Path(__file__).resolve().parents[5]
REFS = {
    "lineage": REPO / "04_MOTOR_TECNICO/POI/Fuentes_ICT2/lineage.py.ref",
    "poi_anchor": REPO / "04_MOTOR_TECNICO/POI/Fuentes_ICT2/poi_anchor.py.ref",
    "invalidation": REPO / "04_MOTOR_TECNICO/POI/Fuentes_ICT2/invalidation.py.ref",
    "ict3_contract": REPO / "04_MOTOR_TECNICO/Multitemporal/Fuentes_ICT3/ict3_contract.py.ref",
    "freshness": REPO / "03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref",
}

EXPECTED_SHA256 = {
    "lineage": "7cade2ee0923f91ced444c02d1d85680459e7d746d6df60825d5c233f7edb711",
    "poi_anchor": "e452dc3756dd928d144c27e77d7d80a8d6dfd36188701d5301a4998d2c718dd1",
    "invalidation": "b9bdcd115431c4379e6453b8bf6ecd28cd5aad108daee49b0f4311c02337d29c",
    "ict3_contract": "5152e7e6ce1d7218317698105dadc941ce41670516e88ace222614d5178ac21b",
    "freshness": "9c1aa883afa098f7723e66c8adf27c571460abab5916eb19e4abdcb50e8d04ac",
}

COMMIT = "270ddcf41cb32dab284e6df93347c75ab3666861"
MODE = "OBSERVE_ONLY_NO_ORDER"
FORBIDDEN_FASE8 = frozenset({
    "entry", "order", "fill", "lots", "volume", "pnl", "position",
    "cash_value", "balance", "equity", "margin", "ticket", "deal",
})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources() -> dict[str, str]:
    """Falla si un .ref original cambia. Devuelve hashes verificados."""
    out = {}
    for key, path in REFS.items():
        if not path.exists():
            raise FileNotFoundError(f"Referencia ausente: {path}")
        digest = sha256_file(path)
        if digest != EXPECTED_SHA256[key]:
            raise ValueError(f"Hash cambiado en {path}: {digest}")
        out[key] = digest
    return out


def _exec_ref(key: str) -> dict[str, Any]:
    """Ejecuta el .ref original en un módulo aislado, sin modificarlo."""
    path = REFS[key]
    source = path.read_text(encoding="utf-8")
    name = f"ref_{key}_original"
    module = types.ModuleType(name)
    module.__file__ = str(path)
    # dataclasses requiere un módulo real (no un dict) en sys.modules.
    sys.modules[name] = module
    try:
        exec(compile(source, str(path), "exec"), module.__dict__)
    finally:
        sys.modules.pop(name, None)
    return vars(module)


_LINEAGE = _exec_ref("lineage")
_ICT3 = _exec_ref("ict3_contract")
_FRESH = _exec_ref("freshness")

# Re-exports verbatim de lineage.py.ref
trace_setup_lineage = _LINEAGE["trace_setup_lineage"]
CausalLink = _LINEAGE["CausalLink"]
link = _LINEAGE["link"]
validate_links = _LINEAGE["validate_links"]

# Re-exports verbatim de ict3_contract.py.ref
ict3_validate = _ICT3["validate"]
ict3_assert_valid = _ICT3["assert_valid"]
ict3_classify_wait = _ICT3["classify_wait"]
ict3_describe = _ICT3["describe"]

# Re-exports verbatim de freshness.py.ref
closed_frame = _FRESH["closed_frame"]
classify_series = _FRESH["classify_series"]
measure_broker_clock = _FRESH["measure_broker_clock"]


# ---------------------------------------------------------------------------
# Adaptación de poi_anchor.py.ref: epochs, sin pandas, sin engine.*
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ParentEvent:
    time: int          # epoch del cierre del HTF (conocido)
    direction: int     # +1 / -1
    kind: str          # "BOS" / "CHOCH"
    tf: str


def build_htf_structure_index(
    htf_events: Iterable[tuple[int, int, str, str]],
    parents: tuple[str, ...] = ("D1", "H4", "H1"),
) -> list[ParentEvent]:
    """Acepta (time_epoch, direction, kind, tf) y devuelve eventos ordenados.

    Equivale a build_htf_structure_index del .ref, pero con epochs enteros y
    sin detectar estructura (la estructura la entrega el motor Fase 8).
    """
    events = [
        ParentEvent(time=int(t), direction=int(d), kind=k, tf=tf)
        for (t, d, k, tf) in htf_events
        if tf in parents
    ]
    events.sort(key=lambda e: (e.time is not None, e.time if e.time is not None else 2**63))
    return events


def make_htf_poi_fn(
    ltf_times: Iterable[int],
    htf_events: Iterable[tuple[int, int, str, str]],
    parents: tuple[str, ...] = ("D1", "H4", "H1"),
    window_n: int = 20,
):
    """htf_poi_fn(i, direction) -> bool con anti look-ahead cross-TF.

    Regla del .ref: hay un BOS/CHoCH padre en la MISMA dirección con
    time <= time de la vela LTF i. Si no hay eventos en esa dirección, devuelve
    True (comportamiento histórico: no bloquea el historico).
    """
    events = build_htf_structure_index(htf_events, parents)
    by_dir: dict[int, list[ParentEvent]] = {1: [], -1: []}
    for e in events:
        if e.direction in by_dir:
            by_dir[e.direction].append(e)
    times = [int(t) for t in ltf_times]

    def htf_poi_fn(i: int, direction: int) -> bool:
        if direction not in by_dir:
            return False
        if not by_dir[direction]:
            return True
        if i < 0 or i >= len(times):
            return False
        prior = [e for e in by_dir[direction] if e.time <= times[i]]
        prior = prior[-window_n:] if window_n else prior
        return bool(prior)

    return htf_poi_fn


def poi_present(
    ltf_times: Iterable[int],
    htf_events: Iterable[tuple[int, int, str, str]],
    i: int,
    direction: int,
    parents: tuple[str, ...] = ("D1", "H4", "H1"),
) -> bool:
    return bool(make_htf_poi_fn(ltf_times, htf_events, parents)(i, direction))


# ---------------------------------------------------------------------------
# Adaptación de invalidation.py.ref a Fase 8
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Fase8Invalidation:
    """Condición congelada en el nacimiento del caso (Fase 8, regla 4)."""

    kind: str                 # "ZONA_INVALIDADA"
    level: float              # U para alcista, L para bajista
    direction: int            # +1 alcista / -1 bajista
    born_at: int              # epoch de cierre H4 que nace el caso
    descr: str


def freeze_invalidation(direction: int, low: float, high: float, born_at: int) -> Fase8Invalidation:
    """Congela la invalidación en el nacimiento, antes de ver cualquier M15.

    No hay timeout, no hay veto heredado y no hay nivel de swing opuesto:
    la única condición es el cierre M15 más allá del borde opuesto.
    """
    if direction == 1:
        return Fase8Invalidation("ZONA_INVALIDADA", float(low), 1, int(born_at),
                                "cierre M15 por debajo de L invalida el caso alcista")
    if direction == -1:
        return Fase8Invalidation("ZONA_INVALIDADA", float(high), -1, int(born_at),
                                "cierre M15 por encima de U invalida el caso bajista")
    raise ValueError("direction debe ser +1 o -1")


def check_invalidation(rule: Fase8Invalidation, bar_close: float, bar_high: float, bar_low: float) -> bool:
    """Solo mira la vela actual. Nunca barra i+1 ni datos posteriores al nacimiento."""
    if rule.direction == 1:
        return bar_close < rule.level
    return bar_close > rule.level


# ---------------------------------------------------------------------------
# Adaptación de ict3_contract.py.ref: envoltorio Fase 8
# ---------------------------------------------------------------------------

def fase8_observation_record(record: dict, cutoff: Optional[int] = None) -> list[str]:
    """Valida un bloque ict3 o un registro Fase 8 en carril observacional.

    No autoriza entradas: exige entry_authorized=false, mode
    OBSERVE_ONLY_NO_ORDER y las claves causales del caso.
    """
    issues: list[str] = []
    if isinstance(record, dict) and "events" in record:
        issues.extend(ict3_validate(record, cutoff=cutoff))
        events = record.get("events") if isinstance(record.get("events"), list) else []
        if record.get("entry_authorized") is not False:
            issues.append("fase8.entry_authorized: debe ser false")
        if record.get("mode") != MODE:
            issues.append(f"fase8.mode: debe ser {MODE}")
    else:
        events = [record] if isinstance(record, dict) else []

    for ev in events:
        if not isinstance(ev, dict):
            continue
        if ev.get("entry_authorized") is not False:
            issues.append("fase8.entry_authorized: debe ser false")
        if ev.get("mode") != MODE:
            issues.append(f"fase8.mode: debe ser {MODE}")
        for key in ev:
            if key in FORBIDDEN_FASE8:
                issues.append(f"fase8.clave_prohibida: {key}")
        for key in ("case_id", "direction", "born_at", "touch_at", "confirmation_at", "state"):
            if key not in ev:
                issues.append(f"fase8.campo_ausente: {key}")
    return issues


def fase8_assert_valid(record: dict, cutoff: Optional[int] = None) -> bool:
    issues = fase8_observation_record(record, cutoff=cutoff)
    if issues:
        raise AssertionError("; ".join(issues))
    return True


# ---------------------------------------------------------------------------
# Adaptación de freshness.py.ref: informe con banderas de certificación
# ---------------------------------------------------------------------------

def freshness_report(
    bars: Iterable[dict],
    *,
    period_seconds: int,
    cutoff_epoch: int,
    broker_clock_offset_seconds: int = 0,
    interpretation: str = "compensate",
    symbol: str = "EURUSD",
    timeframe: str = "M15",
) -> dict:
    """Clasifica cobertura con el .ref verbatim y añade certificaciones false."""
    cell = classify_series(
        list(bars),
        period_seconds=period_seconds,
        cutoff_epoch=int(cutoff_epoch),
        broker_clock_offset_seconds=int(broker_clock_offset_seconds),
        interpretation=interpretation,
        symbol=symbol,
        timeframe=timeframe,
    )
    return {
        **cell,
        "historical_utc_conversion": "NOT_CERTIFIED",
        "server_calendar": "NOT_CERTIFIED",
        "clock_offset_observed_seconds": int(broker_clock_offset_seconds),
        "certification": {
            "historical_utc": False,
            "server_calendar": False,
            "bid_ask_sequenced": False,
            "commission_tariff": False,
        },
    }


__all__ = [
    "REFS", "EXPECTED_SHA256", "COMMIT", "MODE", "verify_sources", "sha256_file",
    "trace_setup_lineage", "CausalLink", "link", "validate_links",
    "ict3_validate", "ict3_assert_valid", "ict3_classify_wait", "ict3_describe",
    "closed_frame", "classify_series", "measure_broker_clock",
    "ParentEvent", "build_htf_structure_index", "make_htf_poi_fn", "poi_present",
    "Fase8Invalidation", "freeze_invalidation", "check_invalidation",
    "fase8_observation_record", "fase8_assert_valid", "freshness_report",
]