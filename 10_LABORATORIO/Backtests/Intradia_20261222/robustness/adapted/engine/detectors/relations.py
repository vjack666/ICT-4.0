"""Causal FVG/order-block relations.

Adapted from 04_MOTOR_TECNICO/FVG/Fuentes_ICT2/relations.py.ref
(see PROVENANCE.md for the exact git blob and SHA-256). The upstream module
imports ``engine.lineage``/``engine.market_object``; this folder provides a
self-contained implementation with the same strict/symmetric semantics:
strict requires the order-block footprint before FVG confirmation and a bounded
lag; symmetric mode is an ablation that allows either order within the window.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from engine.lineage import CausalLink, validate_links
from engine.market_object import MarketObject, ObjectType


@dataclass(frozen=True)
class FVGOBRelation:
    fvg_id: str
    ob_id: str
    relation: str
    direction: int
    overlap_low: float
    overlap_high: float
    temporal_ok: bool
    bars_apart: int
    ob_anchor_bar: int | None = None
    fvg_confirm_bar: int | None = None
    causal_order: str | None = None


def _overlap(a: MarketObject, b: MarketObject) -> tuple[float, float] | None:
    low = max(float(a.zone_low), float(b.zone_low))
    high = min(float(a.zone_high), float(b.zone_high))
    if high <= low:
        return None
    return low, high


def _anchor_bar(obj: MarketObject) -> int:
    if obj.candidate_bar is not None:
        return int(obj.candidate_bar)
    if obj.bar_index is None:
        raise ValueError(f"{obj.id} sin bar_index/candidate_bar")
    return int(obj.bar_index)


def _confirm_bar(obj: MarketObject) -> int:
    if obj.confirmation_bar is not None:
        return int(obj.confirmation_bar)
    if obj.tradable_bar is not None:
        return int(obj.tradable_bar)
    if obj.bar_index is None:
        raise ValueError(f"{obj.id} sin confirmation/tradable/bar_index")
    return int(obj.bar_index)


def relate_fvg_ob(
    fvgs: Sequence[MarketObject],
    obs: Sequence[MarketObject],
    *,
    max_bars_apart: int = 20,
    same_direction: bool = True,
    causal_mode: str = "strict",
) -> list[FVGOBRelation]:
    """Find FVG/OB relations under strict or symmetric causal rules."""
    if max_bars_apart < 0:
        raise ValueError("max_bars_apart debe ser >= 0")
    if causal_mode not in {"strict", "symmetric"}:
        raise ValueError("causal_mode debe ser 'strict' o 'symmetric'")

    result: list[FVGOBRelation] = []
    for fvg in fvgs:
        if fvg.type is not ObjectType.FVG or fvg.bar_index is None:
            continue
        fvg_confirm = _confirm_bar(fvg)
        fvg_anchor = _anchor_bar(fvg)

        for ob in obs:
            if ob.type is not ObjectType.ORDER_BLOCK or ob.bar_index is None:
                continue
            if same_direction and int(fvg.direction) != int(ob.direction):
                continue

            ob_anchor = _anchor_bar(ob)
            ob_confirm = _confirm_bar(ob)
            overlap = _overlap(fvg, ob)
            if overlap is None:
                continue

            if causal_mode == "strict":
                if ob_anchor > fvg_confirm:
                    continue
                if ob_confirm > fvg_confirm:
                    continue
                lag = fvg_confirm - ob_anchor
                if lag < 0 or lag > max_bars_apart:
                    continue
                if ob_anchor >= fvg_confirm:
                    continue
                result.append(
                    FVGOBRelation(
                        fvg_id=fvg.id,
                        ob_id=ob.id,
                        relation="FVG_OB_CAUSAL",
                        direction=int(fvg.direction),
                        overlap_low=overlap[0],
                        overlap_high=overlap[1],
                        temporal_ok=True,
                        bars_apart=int(lag),
                        ob_anchor_bar=ob_anchor,
                        fvg_confirm_bar=fvg_confirm,
                        causal_order="OB_BEFORE_FVG",
                    )
                )
            else:
                delta = abs(fvg_confirm - ob_confirm)
                if delta > max_bars_apart:
                    continue
                if max(fvg_confirm, ob_confirm) < 0:
                    continue
                result.append(
                    FVGOBRelation(
                        fvg_id=fvg.id,
                        ob_id=ob.id,
                        relation="FVG_OB_OVERLAP",
                        direction=int(fvg.direction),
                        overlap_low=overlap[0],
                        overlap_high=overlap[1],
                        temporal_ok=True,
                        bars_apart=int(delta),
                        ob_anchor_bar=ob_anchor,
                        fvg_confirm_bar=fvg_confirm,
                        causal_order="SYMMETRIC",
                    )
                )

    return sorted(result, key=lambda x: (x.fvg_id, x.ob_id, x.bars_apart))


def relation_links(
    relations: Iterable[FVGOBRelation],
    fvgs_by_id: dict[str, MarketObject],
    obs_by_id: dict[str, MarketObject],
) -> list[CausalLink]:
    """Convert accepted relations into auditable causal links."""
    links: list[CausalLink] = []
    for relation in relations:
        fvg = fvgs_by_id.get(relation.fvg_id)
        ob = obs_by_id.get(relation.ob_id)
        if fvg is None or ob is None:
            raise ValueError("Relation references unknown FVG/OB")

        if relation.causal_order == "OB_BEFORE_FVG" or relation.relation == "FVG_OB_CAUSAL":
            parent, child = ob, fvg
        else:
            if _confirm_bar(fvg) <= _confirm_bar(ob):
                parent, child = fvg, ob
            else:
                parent, child = ob, fvg

        links.append(
            CausalLink(
                parent_id=parent.id,
                child_id=child.id,
                relation=relation.relation,
                parent_bar=_confirm_bar(parent),
                child_bar=_confirm_bar(child),
                parent_time=parent.bar_time or parent.creation_time,
                child_time=child.bar_time or child.creation_time,
            )
        )
    return validate_links(links)
