"""Market objects and causal lineage primitives.

Adapted from:
- 04_MOTOR_TECNICO/FVG/Fuentes_ICT2/fvg.py.ref (imports engine.market_object)
- 04_MOTOR_TECNICO/FVG/Fuentes_ICT2/relations.py.ref (imports engine.market_object/lineage)
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_c_detectors.py.ref
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_d_lineage.py.ref

The upstream repository does not contain the ``engine`` package, so this
self-contained implementation reproduces the object/lineage contract used by
those references. See PROVENANCE.md for hashes, changes and test results.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ObjectType(str, Enum):
    FVG = "FVG"
    ORDER_BLOCK = "ORDER_BLOCK"
    BOS = "BOS"
    CHOCH = "CHOCH"


class Role(str, Enum):
    REFINEMENT = "REFINEMENT"
    CONTEXT = "CONTEXT"


class ObjectState(str, Enum):
    ACTIVE = "ACTIVE"
    MITIGATED = "MITIGATED"
    INVALIDATED = "INVALIDATED"


@dataclass(frozen=True)
class MarketObject:
    id: str
    symbol: str
    type: ObjectType
    origin_tf: str
    role: Role
    direction: int
    zone_low: float
    zone_high: float
    creation_time: Any
    state: ObjectState = ObjectState.ACTIVE
    bar_index: int | None = None
    bar_time: Any = None
    candidate_bar: int | None = None
    candidate_time: Any = None
    confirmation_bar: int | None = None
    confirmation_time: Any = None
    tradable_bar: int | None = None
    tradable_time: Any = None
    mitigation_level: float | None = None
    parent_object: str | None = None
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "symbol": self.symbol,
            "type": self.type.value if isinstance(self.type, ObjectType) else self.type,
            "origin_tf": self.origin_tf,
            "role": self.role.value if isinstance(self.role, Role) else self.role,
            "direction": int(self.direction),
            "zone_low": float(self.zone_low),
            "zone_high": float(self.zone_high),
            "creation_time": self.creation_time,
            "state": self.state.value if isinstance(self.state, ObjectState) else self.state,
            "bar_index": self.bar_index,
            "bar_time": self.bar_time,
            "candidate_bar": self.candidate_bar,
            "candidate_time": self.candidate_time,
            "confirmation_bar": self.confirmation_bar,
            "confirmation_time": self.confirmation_time,
            "tradable_bar": self.tradable_bar,
            "tradable_time": self.tradable_time,
            "mitigation_level": self.mitigation_level,
            "parent_object": self.parent_object,
            "meta": dict(self.meta),
        }


@dataclass(frozen=True)
class CausalLink:
    parent_id: str
    child_id: str
    relation: str
    parent_bar: int
    child_bar: int
    parent_time: Any = None
    child_time: Any = None


def link(parent: MarketObject, child: MarketObject, relation: str) -> CausalLink:
    """Create a parent-before-child causal link or reject a future link."""
    if parent.bar_index is None or child.bar_index is None:
        raise ValueError("bar_index ausente en padre o hijo; no se puede ordenar causalmente")
    if int(parent.bar_index) > int(child.bar_index):
        raise ValueError(
            f"padre {parent.id} (bar {parent.bar_index}) está después del hijo "
            f"{child.id} (bar {child.bar_index}); enlace futuro rechazado"
        )
    parent_time = getattr(parent, "creation_time", None)
    child_time = getattr(child, "creation_time", None)
    if parent_time is not None and child_time is not None:
        try:
            if parent_time > child_time:
                raise ValueError(
                    f"parent_time {parent_time} está después de child_time {child_time}; "
                    "enlace futuro rechazado"
                )
        except TypeError:
            pass
    return CausalLink(
        parent_id=parent.id,
        child_id=child.id,
        relation=relation,
        parent_bar=int(parent.bar_index),
        child_bar=int(child.bar_index),
        parent_time=parent_time,
        child_time=child_time,
    )


def validate_links(links: list[CausalLink]) -> list[CausalLink]:
    """Reject duplicate causal links and return the validated list."""
    seen: set[tuple[str, str, str]] = set()
    for item in links:
        key = (item.parent_id, item.child_id, item.relation)
        if key in seen:
            raise ValueError(f"enlaces duplicados: {key}")
        seen.add(key)
    return list(links)
