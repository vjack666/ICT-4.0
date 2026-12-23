"""Public relation API (re-export of the adapted FVG/OB relation module)."""
from __future__ import annotations

from engine.detectors.relations import FVGOBRelation, relate_fvg_ob, relation_links

__all__ = ["FVGOBRelation", "relate_fvg_ob", "relation_links"]
