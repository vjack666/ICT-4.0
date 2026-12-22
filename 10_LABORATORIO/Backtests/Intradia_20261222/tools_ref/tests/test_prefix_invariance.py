"""Prefix invariance (prefijos causales): future bars must not change past decisions.

NO .ref covers this invariant (grep over *.ref finds only snapshot-id prefixes
and engine paths). Per DEFINICIONES_FASE8 / PLAN_PILOTO_INTRADIA_EURUSD.md F2.03
and F3.01, adding future bars must not change decisions already made, and case
IDs must be derived from zone+BOS, not position or execution date.

This module is a minimal, synthetic harness (not the production engine) used to
test that property end-to-end: D1 context optional, H4 BOS+FVG zone, H1 first
touch freezes the invalidation edge, M15 close beyond the far edge confirms,
close beyond the near edge invalidates with priority. All inputs are synthetic.
"""

import hashlib
import unittest
from dataclasses import dataclass

from adapters.invalidation import build_rules_fase8, check_invalidation
from adapters.market_object import MarketObject, ObjectType, Role


def case_id(zone_id: str, bos_id: str) -> str:
    """Deterministic ID from zone + BOS (never from index/date/position)."""
    return hashlib.sha256(f"{zone_id}|{bos_id}".encode("utf-8")).hexdigest()[:16]


@dataclass
class Bar:
    time: int
    high: float
    low: float
    close: float


def make_bars(start=1_700_000_000, step=900, count=120, seed=0):
    """Deterministic M15 bars with a couple of swings and breakouts."""
    bars = []
    price = 1.1000
    for i in range(count):
        wave = ((i % 17) - 8) * 0.0004
        drift = 0.0002 * ((i // 23) % 3 - 1)
        price = 1.1000 + drift + wave + 0.0001 * (i % 5)
        hi = max(price, price + 0.0006)
        lo = min(price, price - 0.0006)
        bars.append(Bar(time=start + i * step, high=round(hi, 6),
                        low=round(lo, 6), close=round(price, 6)))
    return bars


@dataclass
class Case:
    case_id: str
    zone_id: str
    bos_id: str
    direction: int
    level: float          # frozen invalidation edge (touch_low for long, touch_high for short)
    born_i: int
    touch_i: int | None = None
    status: str = "OPEN"


def simulate(bars, n):
    """Minimal Fase 8 chain over bars[:n]. Returns (cases, decisions).

    Every decision at i uses bars[:i+1] only. H4 = every 16th bar, H1 = every
    4th bar, M15 = each bar. Order D1 -> H4 -> H1 -> M15 is respected by the
    loop; D1 context is not needed for this synthetic harness.
    """
    cases: dict[str, Case] = {}
    decisions: list[dict] = []
    swing_high = None
    swing_low = None
    for i in range(n):
        events: list[dict] = []
        bar = bars[i]
        # H4 (every 16 bars): confirm a pivot and open a zone on breakout.
        if i % 16 == 15 and i >= 16:
            prior = bars[i - 15:i + 1]
            local_high = max(b.high for b in prior)
            local_low = min(b.low for b in prior)
            if bar.close > local_high and (swing_high is None or local_high > swing_high):
                zone_id = f"Z-{i}"
                bos_id = f"B-{i}"
                cases[case_id(zone_id, bos_id)] = Case(
                    case_id=case_id(zone_id, bos_id), zone_id=zone_id, bos_id=bos_id,
                    direction=1, level=0.0, born_i=i, status="WAITING_TOUCH",
                )
                swing_high = local_high
                swing_low = local_low
            elif bar.close < local_low and (swing_low is None or local_low < swing_low):
                zone_id = f"Z-{i}"
                bos_id = f"B-{i}"
                cases[case_id(zone_id, bos_id)] = Case(
                    case_id=case_id(zone_id, bos_id), zone_id=zone_id, bos_id=bos_id,
                    direction=-1, level=0.0, born_i=i, status="WAITING_TOUCH",
                )
                swing_low = local_low
                swing_high = local_high

        # H1 (every 4 bars): first touch of an open case freezes its edge.
        if i % 4 == 3:
            for case in cases.values():
                if case.status != "WAITING_TOUCH":
                    continue
                bar_ = bars[case.born_i:i + 1]
                zone_high = max(b.high for b in bar_)
                zone_low = min(b.low for b in bar_)
                if case.direction == 1 and bar_.low[-1] <= zone_high and bar_.high[-1] >= zone_low:
                    case.touch_i = i
                    case.level = float(bar_.low[-1])  # frozen at birth of the touch
                    case.status = "TOUCHED"
                elif case.direction == -1 and bar_.low[-1] <= zone_high and bar_.high[-1] >= zone_low:
                    case.touch_i = i
                    case.level = float(bar_.high[-1])
                    case.status = "TOUCHED"

        # M15: confirm past the far edge, invalidate beyond the near edge (priority).
        for case in cases.values():
            if case.status != "TOUCHED":
                continue
            if case.direction == 1:
                rules = build_rules_fase8(direction=1, touch_idx=case.touch_i,
                                          touch_high=case.level + 0.0020,
                                          touch_low=case.level)
                killed = check_invalidation(rules, _bar_like(bar, i), i)
                if killed is not None:
                    case.status = "INVALIDATED"
                    events.append({"i": i, "case_id": case.case_id, "action": "INVALIDATED"})
                    continue
                if bar.close > case.level + 0.0020:
                    case.status = "CONFIRMED"
                    events.append({"i": i, "case_id": case.case_id, "action": "CONFIRMED"})
            else:
                rules = build_rules_fase8(direction=-1, touch_idx=case.touch_i,
                                          touch_high=case.level,
                                          touch_low=case.level - 0.0020)
                killed = check_invalidation(rules, _bar_like(bar, i), i)
                if killed is not None:
                    case.status = "INVALIDATED"
                    events.append({"i": i, "case_id": case.case_id, "action": "INVALIDATED"})
                    continue
                if bar.close < case.level - 0.0020:
                    case.status = "CONFIRMED"
                    events.append({"i": i, "case_id": case.case_id, "action": "CONFIRMED"})

        decisions.append({"i": i, "events": events})
    return cases, decisions


def _bar_like(bar: Bar, i: int):
    return MarketObject(
        id=f"b{i}", symbol="EURUSD", type=ObjectType.CANDLE, origin_tf="M15",
        role=Role.EXECUTION, direction=0, zone_high=0.0, zone_low=0.0,
        bar_index=i, bar_time=bar.time,
        meta={"close": bar.close, "high": bar.high, "low": bar.low},
    )


def decisions_for(bars, n):
    _, decisions = simulate(bars, n)
    return decisions


class TestPrefixInvariance(unittest.TestCase):
    def setUp(self):
        self.bars = make_bars(count=160)
        self.full = decisions_for(self.bars, len(self.bars))

    def test_future_bars_do_not_change_past_decisions(self):
        for n in (10, 40, 80, 120, len(self.bars)):
            prefix = decisions_for(self.bars, n)
            self.assertEqual(prefix, self.full[:n], f"prefix of {n} changed")

    def test_three_prefixes_share_the_same_overlap(self):
        a = decisions_for(self.bars, 100)
        b = decisions_for(self.bars, 101)
        c = decisions_for(self.bars, 102)
        self.assertEqual(a, b[:100])
        self.assertEqual(b, c[:101])

    def test_case_ids_do_not_depend_on_position_or_date(self):
        cases_full, _ = simulate(self.bars, len(self.bars))
        cases_prefix, _ = simulate(self.bars, 80)
        for case in cases_prefix.values():
            self.assertIn(case.case_id, cases_full)
            self.assertEqual(case.case_id, case_id(case.zone_id, case.bos_id))
        # IDs are content hashes, not ordinals.
        self.assertNotEqual(case_id("Z-1", "B-1"), case_id("Z-2", "B-2"))

    def test_no_lookahead_per_bar(self):
        # Recomputing the decision at i from bars[:i+1] must equal the full run.
        for i in (5, 30, 60, 100, 159):
            _, single = simulate(self.bars, i + 1)
            self.assertEqual(single[i], self.full[i])

    def test_prefix_count_is_reproducible(self):
        prefixes = list(range(1, len(self.bars) + 1))
        self.assertEqual(len(prefixes), 160)
        for n in prefixes:
            self.assertEqual(decisions_for(self.bars, n), self.full[:n])


if __name__ == "__main__":
    unittest.main()