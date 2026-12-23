"""Lineage ICT2: parent before child, duplicate links, future rejection, immutability.

Port of 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_d_lineage.py.ref
plus extra coverage of trace_setup_lineage() (the same module, not covered by
the original test file). Adapters: adapters.market_object (verbatim port of
market_object.py.ref) and adapters.lineage (verbatim port of lineage.py.ref).
Changes: pytest -> unittest; legacy engine.* imports replaced by the adapters.
No market data: objects are synthetic.
"""

import unittest
from dataclasses import FrozenInstanceError

from adapters.lineage import CausalLink, link, trace_setup_lineage, validate_links
from adapters.market_object import MarketObject, ObjectType, Role


def obj(i, bar, typ=ObjectType.BOS, parent=None, t=None):
    return MarketObject(
        id=f"o{i}",
        symbol="EURUSD",
        type=typ,
        origin_tf="H1",
        role=Role.CONTEXT,
        direction=1,
        zone_high=1.2,
        zone_low=1.1,
        bar_index=bar,
        bar_time=t if t is not None else bar,
        parent_object=parent,
    )


class TestLineage(unittest.TestCase):
    def test_parent_before_child_creates_causal_link(self):
        parent = obj(1, 10)
        child = obj(2, 12, typ=ObjectType.FVG, parent=parent.id)
        causal = link(parent, child, "DISPLACEMENT_TO_FVG")
        self.assertEqual(causal.parent_id, parent.id)
        self.assertEqual(causal.child_id, child.id)
        self.assertEqual(causal.parent_bar, 10)
        self.assertEqual(causal.child_bar, 12)

    def test_future_parent_is_rejected(self):
        parent = obj(1, 20)
        child = obj(2, 12, typ=ObjectType.FVG)
        with self.assertRaises(ValueError) as ctx:
            link(parent, child, "FUTURE")
        self.assertIn("después", str(ctx.exception))

    def test_future_parent_time_is_rejected(self):
        parent = obj(1, 10, t=20)
        child = obj(2, 12, typ=ObjectType.FVG, t=12)
        with self.assertRaises(ValueError) as ctx:
            link(parent, child, "FUTURE_TIME")
        self.assertIn("parent_time", str(ctx.exception))

    def test_duplicate_links_are_rejected(self):
        p = obj(1, 10)
        c = obj(2, 12, typ=ObjectType.FVG, parent=p.id)
        a = link(p, c, "PARENT")
        b = link(p, c, "PARENT")
        with self.assertRaises(ValueError) as ctx:
            validate_links([a, b])
        self.assertIn("duplicados", str(ctx.exception))

    def test_missing_bar_index_is_rejected(self):
        p = obj(1, 10)
        c = obj(2, 12, typ=ObjectType.FVG)
        c.bar_index = None
        with self.assertRaises(ValueError) as ctx:
            link(p, c, "PARENT")
        self.assertIn("bar_index", str(ctx.exception))

    def test_market_object_parent_references_existing_id_but_lineage_link_is_explicit(self):
        p = obj(1, 10)
        c = obj(2, 12, typ=ObjectType.FVG, parent=p.id)
        causal = link(p, c, "BOS_TO_FVG")
        self.assertEqual(c.parent_object, p.id)
        self.assertEqual(causal.relation, "BOS_TO_FVG")

    def test_causal_link_is_immutable(self):
        link_obj = CausalLink("p", "c", "REL", 1, 2)
        with self.assertRaises(FrozenInstanceError):
            link_obj.child_bar = 99  # type: ignore[misc]

    def test_signal_lineage_valid_chain_is_linked(self):
        signal = {
            "event_ids": {"LIQUIDITY": "o1", "SWEEP": "o2", "BOS": "o3", "FVG": "o4"},
            "event_objects": {
                "o1": {"parent_object": "", "bar_index": 1},
                "o2": {"parent_object": "o1", "bar_index": 2},
                "o3": {"parent_object": "o2", "bar_index": 3},
                "o4": {"parent_object": "o3", "bar_index": 4},
            },
        }
        result = trace_setup_lineage(signal)
        self.assertTrue(result["linked"])
        self.assertEqual(result["breaks"], [])

    def test_signal_lineage_missing_parent_breaks(self):
        signal = {
            "event_ids": {"BOS": "o3"},
            "event_objects": {"o3": {"parent_object": "ghost", "bar_index": 3}},
        }
        result = trace_setup_lineage(signal)
        self.assertFalse(result["linked"])
        self.assertFalse(result["parent_resolved"])
        self.assertTrue(any("ghost" in e for e in result["breaks"]))

    def test_signal_lineage_future_parent_breaks_temporal(self):
        signal = {
            "event_ids": {"BOS": "o3"},
            "event_objects": {
                "o1": {"parent_object": "", "bar_index": 9},
                "o3": {"parent_object": "o1", "bar_index": 3},
            },
        }
        result = trace_setup_lineage(signal)
        self.assertFalse(result["linked"])
        self.assertFalse(result["temporal_ok"])
        self.assertTrue(any("parent.bar_index" in e for e in result["breaks"]))


if __name__ == "__main__":
    unittest.main()