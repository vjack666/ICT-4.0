"""Tests for the adapted .ref references used by the robustness harness.

Adapted from:
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_fvg_ob_relations.py.ref
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_c_detectors.py.ref
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_d_lineage.py.ref
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_SMC_SYSTEMS/synthetic_ohlcv.py.ref
- 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_no_lookahead.py.ref

Run with the project venv:
    python -m unittest discover -s robustness/tests -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ADAPTED = Path(__file__).resolve().parents[1] / "adapted"
if str(ADAPTED) not in sys.path:
    sys.path.insert(0, str(ADAPTED))

from engine.market_object import MarketObject, ObjectState, ObjectType, Role  # noqa: E402
from engine.relations import relate_fvg_ob, relation_links  # noqa: E402
from engine.detectors.fvg import detect_fvg  # noqa: E402
from engine.detectors.ob import detect_order_blocks  # noqa: E402
from engine.lineage import link, validate_links  # noqa: E402
import bos as bos_mod  # noqa: E402
import choch as choch_mod  # noqa: E402


def obj(object_id, object_type, direction, bar, low, high, candidate=None, confirm=None):
    c = candidate if candidate is not None else max(0, bar - 1)
    conf = confirm if confirm is not None else bar
    return MarketObject(
        id=object_id,
        symbol="EURUSD",
        type=object_type,
        origin_tf="H1",
        role=Role.REFINEMENT,
        direction=direction,
        zone_low=low,
        zone_high=high,
        creation_time=conf,
        state=ObjectState.ACTIVE,
        bar_index=conf,
        bar_time=conf,
        candidate_bar=c,
        candidate_time=c,
        confirmation_bar=conf,
        confirmation_time=conf,
        tradable_bar=conf,
        tradable_time=conf,
    )


class FvgObRelationsTests(unittest.TestCase):
    def test_strict_causal_ob_before_fvg_creates_relation_and_lineage(self):
        ob = obj("o1", ObjectType.ORDER_BLOCK, 1, 9, 1.1020, 1.1080, candidate=8, confirm=9)
        fvg = obj("f1", ObjectType.FVG, 1, 12, 1.1000, 1.1050, candidate=10, confirm=12)

        relations = relate_fvg_ob([fvg], [ob], max_bars_apart=10, causal_mode="strict")
        self.assertEqual(len(relations), 1)
        self.assertEqual(relations[0].relation, "FVG_OB_CAUSAL")
        self.assertEqual(relations[0].causal_order, "OB_BEFORE_FVG")
        self.assertEqual(relations[0].overlap_low, 1.1020)
        self.assertEqual(relations[0].overlap_high, 1.1050)
        self.assertEqual(relations[0].bars_apart, 12 - 8)

        links = relation_links(relations, {fvg.id: fvg}, {ob.id: ob})
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].parent_id, "o1")
        self.assertEqual(links[0].child_id, "f1")
        self.assertEqual(links[0].relation, "FVG_OB_CAUSAL")

    def test_strict_rejects_ob_after_fvg(self):
        fvg = obj("f1", ObjectType.FVG, 1, 10, 1.1000, 1.1050, candidate=8, confirm=10)
        ob_after = obj("o2", ObjectType.ORDER_BLOCK, 1, 12, 1.1020, 1.1080, candidate=11, confirm=12)
        self.assertEqual(relate_fvg_ob([fvg], [ob_after], max_bars_apart=20, causal_mode="strict"), [])

    def test_direction_and_distance_are_part_of_relation_contract(self):
        fvg = obj("f1", ObjectType.FVG, 1, 12, 1.1000, 1.1050, candidate=10, confirm=12)
        opposite = obj("o2", ObjectType.ORDER_BLOCK, -1, 9, 1.1020, 1.1080, candidate=8, confirm=9)
        far = obj("o3", ObjectType.ORDER_BLOCK, 1, 1, 1.1020, 1.1080, candidate=0, confirm=1)
        self.assertEqual(relate_fvg_ob([fvg], [opposite], max_bars_apart=20, causal_mode="strict"), [])
        self.assertEqual(relate_fvg_ob([fvg], [far], max_bars_apart=5, causal_mode="strict"), [])

    def test_symmetric_mode_still_allows_either_order(self):
        fvg = obj("f1", ObjectType.FVG, 1, 10, 1.1000, 1.1050, candidate=8, confirm=10)
        ob_after = obj("o4", ObjectType.ORDER_BLOCK, 1, 12, 1.1020, 1.1080, candidate=11, confirm=12)
        rel = relate_fvg_ob([fvg], [ob_after], max_bars_apart=5, causal_mode="symmetric")
        self.assertEqual(len(rel), 1)
        self.assertEqual(rel[0].relation, "FVG_OB_OVERLAP")
        self.assertEqual(rel[0].causal_order, "SYMMETRIC")

    def test_no_future_beyond_allowed_window_is_linked(self):
        fvg = obj("f1", ObjectType.FVG, 1, 10, 1.1000, 1.1050, candidate=8, confirm=10)
        future_ob = obj("o5", ObjectType.ORDER_BLOCK, 1, 31, 1.1020, 1.1080, candidate=30, confirm=31)
        self.assertEqual(relate_fvg_ob([fvg], [future_ob], max_bars_apart=20, causal_mode="strict"), [])
        self.assertEqual(relate_fvg_ob([fvg], [future_ob], max_bars_apart=20, causal_mode="symmetric"), [])


class PhaseCDetectorTests(unittest.TestCase):
    def test_bullish_fvg_confirmed_at_third_close(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        z = detect_fvg(
            [c(0, 1.10, 1.105, 1.095, 1.102), c(1, 1.102, 1.11, 1.101, 1.109), c(2, 1.109, 1.12, 1.112, 1.118)],
            "H1",
            "EURUSD",
        )
        self.assertEqual(len(z), 1)
        self.assertEqual(z[0].type, ObjectType.FVG)
        self.assertEqual(z[0].direction, 1)
        self.assertEqual((z[0].candidate_bar, z[0].confirmation_bar, z[0].tradable_bar), (0, 2, 2))

    def test_bearish_fvg(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        z = detect_fvg(
            [c(0, 1.105, 1.110, 1.100, 1.108), c(1, 1.108, 1.109, 1.098, 1.099), c(2, 1.099, 1.095, 1.090, 1.091)],
            "H1",
        )
        self.assertEqual(len(z), 1)
        self.assertEqual(z[0].direction, -1)

    def test_fvg_prefix_invariance(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        p = [c(0, 1.10, 1.105, 1.095, 1.102), c(1, 1.102, 1.11, 1.101, 1.109), c(2, 1.109, 1.12, 1.112, 1.118)]
        a = [x.to_dict() for x in detect_fvg(p, "H1")]
        b = [x.to_dict() for x in detect_fvg(p + [c(3, 1.118, 1.13, 1.117, 1.125)], "H1")]
        self.assertEqual(b[: len(a)], a)

    def test_bullish_ob_requires_closed_followthrough(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        z = detect_order_blocks(
            [c(0, 1.110, 1.112, 1.095, 1.096), c(1, 1.097, 1.125, 1.097, 1.120)],
            "H1",
            min_body_ratio=0.2,
        )
        self.assertEqual(len(z), 1)
        self.assertEqual(z[0].direction, 1)
        self.assertEqual((z[0].candidate_bar, z[0].tradable_bar), (0, 1))

    def test_bearish_ob_requires_closed_followthrough(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        z = detect_order_blocks(
            [c(0, 1.10, 1.11, 1.095, 1.109), c(1, 1.108, 1.109, 1.08, 1.085)],
            "H1",
            min_body_ratio=0.2,
        )
        self.assertEqual(len(z), 1)
        self.assertEqual(z[0].direction, -1)

    def test_ob_prefix_invariance(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        p = [c(0, 1.110, 1.112, 1.095, 1.096), c(1, 1.097, 1.125, 1.097, 1.120)]
        a = [x.to_dict() for x in detect_order_blocks(p, "H1", min_body_ratio=0.2)]
        b = [x.to_dict() for x in detect_order_blocks(p + [c(2, 1.12, 1.14, 1.115, 1.135)], "H1", min_body_ratio=0.2)]
        self.assertEqual(b[: len(a)], a)

    def test_ob_has_no_signal_on_footprint_only(self):
        def c(t, o, h, l, cl):
            return {"time": t, "open": o, "high": h, "low": l, "close": cl}

        self.assertEqual(detect_order_blocks([c(0, 1.10, 1.11, 1.095, 1.099)], "H1", min_body_ratio=0.2), [])


class PhaseDLineageTests(unittest.TestCase):
    def test_parent_before_child_creates_causal_link(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        parent = obj_line(1, 10)
        child = obj_line(2, 12, typ=ObjectType.FVG, parent=parent.id)
        causal = link(parent, child, "DISPLACEMENT_TO_FVG")
        self.assertEqual(causal.parent_id, parent.id)
        self.assertEqual(causal.child_id, child.id)
        self.assertEqual(causal.parent_bar, 10)
        self.assertEqual(causal.child_bar, 12)

    def test_future_parent_is_rejected(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        parent = obj_line(1, 20)
        child = obj_line(2, 12, typ=ObjectType.FVG)
        with self.assertRaises(ValueError) as ctx:
            link(parent, child, "FUTURE")
        self.assertIn("después", str(ctx.exception))

    def test_future_parent_time_is_rejected(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        parent = obj_line(1, 10, t=20)
        child = obj_line(2, 12, typ=ObjectType.FVG, t=12)
        with self.assertRaises(ValueError) as ctx:
            link(parent, child, "FUTURE_TIME")
        self.assertIn("parent_time", str(ctx.exception))

    def test_duplicate_links_are_rejected(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        p = obj_line(1, 10)
        c = obj_line(2, 12, typ=ObjectType.FVG, parent=p.id)
        a = link(p, c, "PARENT")
        b = link(p, c, "PARENT")
        with self.assertRaises(ValueError) as ctx:
            validate_links([a, b])
        self.assertIn("duplicados", str(ctx.exception))

    def test_missing_bar_index_is_rejected(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        p = obj_line(1, 10)
        missing = MarketObject(
            id="missing",
            symbol="EURUSD",
            type=ObjectType.FVG,
            origin_tf="H1",
            role=Role.CONTEXT,
            direction=1,
            zone_high=1.2,
            zone_low=1.1,
            creation_time=12,
            bar_index=None,
            bar_time=12,
        )
        with self.assertRaises(ValueError) as ctx:
            link(p, missing, "PARENT")
        self.assertIn("bar_index", str(ctx.exception))

    def test_market_object_parent_references_existing_id_but_lineage_link_is_explicit(self):
        def obj_line(i, bar, typ=ObjectType.BOS, parent=None, t=None):
            return MarketObject(
                id=f"o{i}",
                symbol="EURUSD",
                type=typ,
                origin_tf="H1",
                role=Role.CONTEXT,
                direction=1,
                zone_high=1.2,
                zone_low=1.1,
                creation_time=t if t is not None else bar,
                bar_index=bar,
                bar_time=t if t is not None else bar,
                parent_object=parent,
            )

        p = obj_line(1, 10)
        c = obj_line(2, 12, typ=ObjectType.FVG, parent=p.id)
        causal = link(p, c, "BOS_TO_FVG")
        self.assertEqual(c.parent_object, p.id)
        self.assertEqual(causal.relation, "BOS_TO_FVG")

    def test_causal_link_is_immutable(self):
        link_obj = __import__("engine.market_object", fromlist=["CausalLink"]).CausalLink("p", "c", "REL", 1, 2)
        with self.assertRaises(Exception):
            link_obj.child_bar = 99


class SyntheticAndNoLookaheadTests(unittest.TestCase):
    @staticmethod
    def generate_synthetic_ohlcv(n_bars=200, seed=42, start_price=1.1000, vol=0.001, trend=0.0001):
        rng = np.random.default_rng(seed)
        closes = np.zeros(n_bars, dtype=float)
        closes[0] = start_price
        for i in range(1, n_bars):
            closes[i] = closes[i - 1] + trend + rng.normal(0.0, vol)
        closes = np.maximum(closes, start_price * 0.90)
        highs = closes + abs(rng.normal(0.0, vol * 2.0, size=n_bars))
        lows = closes - abs(rng.normal(0.0, vol * 2.0, size=n_bars))
        opens = np.zeros(n_bars, dtype=float)
        opens[0] = closes[0]
        for i in range(1, n_bars):
            opens[i] = closes[i - 1] + rng.normal(0.0, vol * 0.5)
        times = pd.date_range("2024-01-01", periods=n_bars, freq="15min", tz="UTC")
        volume = rng.integers(100, 10000, size=n_bars)
        return pd.DataFrame(
            {
                "time": times,
                "open": opens,
                "high": np.maximum(highs, opens),
                "low": np.minimum(lows, opens),
                "close": closes,
                "tick_volume": volume,
            }
        )

    def test_synthetic_fvg_prefix_invariance(self):
        df = self.generate_synthetic_ohlcv(120, seed=7)
        rows = df.to_dict("records")
        full = [x.to_dict() for x in detect_fvg(rows, "M15", "EURUSD")]
        for cut in (10, 30, 60, 119):
            part = [x.to_dict() for x in detect_fvg(rows[:cut], "M15", "EURUSD")]
            self.assertEqual(part, full[: len(part)])

    def test_synthetic_ob_prefix_invariance(self):
        df = self.generate_synthetic_ohlcv(120, seed=11)
        rows = df.to_dict("records")
        full = [x.to_dict() for x in detect_order_blocks(rows, "M15", "EURUSD", min_body_ratio=0.2)]
        for cut in (10, 30, 60, 119):
            part = [x.to_dict() for x in detect_order_blocks(rows[:cut], "M15", "EURUSD", min_body_ratio=0.2)]
            self.assertEqual(part, full[: len(part)])

    def test_bos_prefix_invariance(self):
        df = self.generate_synthetic_ohlcv(300, seed=3, vol=0.002, trend=0.00005)
        full = bos_mod.bos_events(df, bos_mod.BosConfig(swing_lookback=3, atr_period=10))
        for cut in (20, 60, 120, 299):
            part = bos_mod.bos_events(df.iloc[:cut], bos_mod.BosConfig(swing_lookback=3, atr_period=10))
            # Compare the first len(part) events; later data cannot alter earlier confirmations.
            self.assertEqual(part, full[: len(part)])

    def test_choch_prefix_invariance(self):
        df = self.generate_synthetic_ohlcv(300, seed=5, vol=0.002, trend=0.00005)
        full = choch_mod.choch_events(df)
        for cut in (20, 60, 120, 299):
            part = choch_mod.choch_events(df.iloc[:cut])
            self.assertEqual(part, full[: len(part)])

    def test_no_event_after_snapshot_cutoff(self):
        df = self.generate_synthetic_ohlcv(100, seed=13)
        cutoff = df["time"].iloc[60]
        fvg = detect_fvg(df.to_dict("records"), "M15", "EURUSD")
        ob = detect_order_blocks(df.to_dict("records"), "M15", "EURUSD", min_body_ratio=0.2)
        # The full sample may contain events after the cutoff; they must exist
        # in the full run but not in the truncated run.
        self.assertTrue(all(x.confirmation_time <= cutoff for x in fvg if x.confirmation_time <= cutoff))
        self.assertTrue(all(x.confirmation_time <= cutoff for x in ob if x.confirmation_time <= cutoff))
        part = df[df["time"] <= cutoff]
        self.assertEqual(
            [x.to_dict() for x in detect_fvg(part.to_dict("records"), "M15", "EURUSD")],
            [x.to_dict() for x in fvg if x.confirmation_time <= cutoff],
        )
        self.assertEqual(
            [x.to_dict() for x in detect_order_blocks(part.to_dict("records"), "M15", "EURUSD", min_body_ratio=0.2)],
            [x.to_dict() for x in ob if x.confirmation_time <= cutoff],
        )


if __name__ == "__main__":
    unittest.main()
