"""Invalidation Fase 8: condition frozen at birth, no inherited timeout/veto.

Adapter: adapters.invalidation (port of
04_MOTOR_TECNICO/POI/Fuentes_ICT2/invalidation.py.ref with the Fase 8 policy
layer; swing semantics from 04_MOTOR_TECNICO/Estructura/BOS/Fuentes_ICT2/bos.py.ref).
build_rules_source() reproduces the .ref behaviour only for regression.
No market data: synthetic bars.
"""

import unittest

from adapters.invalidation import (
    SeriesFrame,
    _opposite_swing_level,
    _swing_points,
    build_rules_fase8,
    build_rules_source,
    check_invalidation,
)
from adapters.market_object import MarketObject, ObjectType, Role


def bar(close, high=None, low=None, i=0):
    return MarketObject(
        id=f"b{i}", symbol="EURUSD", type=ObjectType.CANDLE, origin_tf="M15",
        role=Role.EXECUTION, direction=0, zone_high=0.0, zone_low=0.0,
        bar_index=i, bar_time=i,
        meta={"close": float(close), "high": float(high if high is not None else close),
              "low": float(low if low is not None else close)},
    )


def frame(highs, lows, closes=None):
    n = len(highs)
    closes = closes or highs
    return SeriesFrame(high=highs, low=lows, close=closes)


class TestFase8Rules(unittest.TestCase):
    def test_long_rule_freezes_touch_low_at_birth(self):
        rules = build_rules_fase8(direction=1, touch_idx=10, touch_high=1.1010, touch_low=1.1000)
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0].kind, "OPPOSITE_BOUNDARY")
        self.assertAlmostEqual(rules[0].level, 1.1000)
        self.assertIsNone(rules[0].deadline_idx)
        # Rebuilding after appending future bars must not move the level.
        longer = frame([1.1010] * 40, [0.9000] * 40)
        again = build_rules_fase8(direction=1, touch_idx=10, touch_high=1.1010,
                                  touch_low=1.1000, ltf=longer)
        self.assertAlmostEqual(again[0].level, rules[0].level)

    def test_short_rule_uses_touch_high(self):
        rules = build_rules_fase8(direction=-1, touch_idx=10, touch_high=1.1050, touch_low=1.1040)
        self.assertAlmostEqual(rules[0].level, 1.1050)
        self.assertEqual(rules[0].direction, -1)

    def test_no_timeout_inherited_by_default(self):
        rules = build_rules_fase8(direction=1, touch_idx=10, touch_high=1.1010, touch_low=1.1000)
        self.assertNotIn("TIMEOUT", [r.kind for r in rules])
        # A very late bar above the level must not invalidate through any deadline.
        self.assertIsNone(check_invalidation(rules, bar(1.1010, i=10_000), 10_000))

    def test_long_closes_below_touch_low_invalidates(self):
        rules = build_rules_fase8(direction=1, touch_idx=10, touch_high=1.1010, touch_low=1.1000)
        self.assertIsNotNone(check_invalidation(rules, bar(1.0999, i=11), 11))
        self.assertIsNone(check_invalidation(rules, bar(1.1000, i=11), 11))

    def test_short_closes_above_touch_high_invalidates(self):
        rules = build_rules_fase8(direction=-1, touch_idx=10, touch_high=1.1050, touch_low=1.1040)
        self.assertIsNotNone(check_invalidation(rules, bar(1.1051, i=11), 11))
        self.assertIsNone(check_invalidation(rules, bar(1.1050, i=11), 11))

    def test_uses_close_not_intrabar_extreme(self):
        rules = build_rules_fase8(direction=1, touch_idx=10, touch_high=1.1010, touch_low=1.1000)
        # Intrabar low far below, but close back above the level: not invalidated.
        self.assertIsNone(check_invalidation(rules, bar(1.1005, low=1.0500, i=11), 11))

    def test_rejects_bad_direction_or_zone(self):
        with self.assertRaises(ValueError):
            build_rules_fase8(direction=0, touch_idx=0, touch_high=1.0, touch_low=1.0)
        with self.assertRaises(ValueError):
            build_rules_fase8(direction=1, touch_idx=0, touch_high=1.0, touch_low=1.1)

    def test_future_frame_does_not_relax_the_level(self):
        # A much lower low far in the future must not create a new level.
        ltf = frame([1.1010, 1.1010, 1.1010, 1.1010],
                    [1.0500, 1.0500, 1.0500, 1.0500])
        rules = build_rules_fase8(direction=1, touch_idx=1, touch_high=1.1010,
                                  touch_low=1.1000, ltf=ltf)
        self.assertAlmostEqual(rules[0].level, 1.1000)


class TestSourceCompatibility(unittest.TestCase):
    def test_source_timeout_deadline_formula(self):
        ltf = frame([1.0] * 60, [0.9] * 60)
        cfg = type("C", (), {"displace_gap": 6, "bos_gap": 40,
                             "invalidate_on_opposite_swing": False})()
        rules = build_rules_source(direction=1, sweep_idx=10, sweep_time=10, ltf=ltf, cfg=cfg)
        self.assertEqual([r.kind for r in rules], ["TIMEOUT"])
        self.assertEqual(rules[0].deadline_idx, 10 + 40)
        self.assertIsNone(check_invalidation(rules, bar(0.95, i=49), 49))
        self.assertIsNotNone(check_invalidation(rules, bar(0.95, i=51), 51))

    def test_source_opposite_swing_off_by_default(self):
        ltf = frame([1.0] * 30, [0.5] * 30)
        cfg = type("C", (), {"displace_gap": 6, "bos_gap": None,
                             "invalidate_on_opposite_swing": False})()
        rules = build_rules_source(direction=1, sweep_idx=20, sweep_time=20, ltf=ltf, cfg=cfg)
        self.assertEqual([r.kind for r in rules], ["TIMEOUT"])

    def test_source_opposite_swing_level_matches_swing_rule(self):
        lows = [1.20, 1.19, 1.18, 1.21, 1.22, 1.23, 1.24]
        highs = [1.30, 1.31, 1.32, 1.31, 1.30, 1.29, 1.28]
        ltf = frame(highs, lows, closes=lows)
        expected = _opposite_swing_level(ltf, 6, 1)
        self.assertIsNotNone(expected)
        self.assertAlmostEqual(expected, 1.18)
        cfg = type("C", (), {"displace_gap": 6, "bos_gap": 10,
                             "invalidate_on_opposite_swing": True})()
        rules = build_rules_source(direction=1, sweep_idx=6, sweep_time=6, ltf=ltf, cfg=cfg)
        swing = [r for r in rules if r.kind == "OPPOSITE_SWING_BREAK"]
        self.assertEqual(len(swing), 1)
        self.assertAlmostEqual(swing[0].level, expected)
        self.assertIsNotNone(check_invalidation(rules, bar(1.1799, i=7), 7))

    def test_no_opposite_swing_invented_without_history(self):
        ltf = frame([1.0, 1.0], [1.0, 1.0])
        self.assertIsNone(_opposite_swing_level(ltf, 1, 1))
        cfg = type("C", (), {"displace_gap": 6, "bos_gap": 10,
                             "invalidate_on_opposite_swing": True})()
        rules = build_rules_source(direction=1, sweep_idx=1, sweep_time=1, ltf=ltf, cfg=cfg)
        self.assertEqual([r.kind for r in rules], ["TIMEOUT"])


if __name__ == "__main__":
    unittest.main()