"""Causal lineage helpers.

Adapted from the contract exercised by
11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_d_lineage.py.ref
and 04_MOTOR_TECNICO/FVG/Fuentes_ICT2/relations.py.ref.

The upstream repository does not contain ``engine/lineage.py``; this module
re-exports the self-contained implementation in ``engine.market_object``.
"""
from __future__ import annotations

from engine.market_object import CausalLink, link, validate_links

__all__ = ["CausalLink", "link", "validate_links"]
