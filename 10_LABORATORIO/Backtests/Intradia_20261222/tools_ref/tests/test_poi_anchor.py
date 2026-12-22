"""POI anchor ICT2: same-direction HTF event closed before the LTF bar.

Adapter: adapters.poi_anchor (minimal alternative to poi_anchor.py.ref; pandas
and engine.* are not available, and DEFINICIONES_FASE8 excludes pandas/ordinal
TFs). The decision contract is preserved: real timestamp <= LTF time, same
direction, window_n, no events -> do not block.
The API takes the LTF BAR INDEX (i), like the source; times are epoch seconds.
Synthetic only; no market data.
"""

import unittest
from types import SimpleNamespace

from adapters.poi_anchor import (
    ParentEvent,
    build_htf_structure_index,
    detect_market_structure_minimal,
    make_htf_poi_fn,
    poi_present,
)

START = 1000


def ev(t, direction=1, kind="BOS", tf="H4"):
    return ParentEvent(time=t, direction=direction, kind=kind, tf=tf)


class TestAnchorDecision(unittest.TestCase):
    def setUp(self):
        self.times = list(range(START, START + 11))  # 11 bars, 1s apart (epochs)
        self.events = [ev(START + 5, 1, "BOS", "H4")]

    def test_event_closed_before_bar_anchors(self):
        fn = make_htf_poi_fn(self.times, self.events)
        self.assertTrue(fn(6, 1))  # bar at 1006, event at 1005
        self.assertTrue(poi_present(self.times, self.events, 6, 1))

    def test_event_after_bar_does_not_anchor(self):
        fn = make_htf_poi_fn(self.times, self.events)
        self.assertFalse(fn(4, 1))  # bar at 1004, event at 1005

    def test_event_at_same_time_is_allowed(self):
        fn = make_htf_poi_fn(self.times, self.events)
        self.assertTrue(fn(5, 1))  # bar at 1005, event at 1005

    def test_opposite_direction_does_not_anchor(self):
        # An opposite event in the past must not anchor a long, and a same-direction
        # event in the future must not anchor either.
        events = [ev(START + 2, -1, "CHOCH", "H1"), ev(START + 12, 1, "BOS", "H4")]
        fn = make_htf_poi_fn(self.times, events)
        self.assertFalse(fn(10, 1))

    def test_no_events_of_that_direction_does_not_block(self):
        # Documented source behaviour: without parent events, do not block history.
        fn = make_htf_poi_fn(self.times, [ev(START + 2, -1)])
        self.assertTrue(fn(10, 1))

    def test_empty_event_index_does_not_block(self):
        fn = make_htf_poi_fn(self.times, [])
        self.assertTrue(fn(0, 1))

    def test_out_of_range_index_does_not_anchor(self):
        fn = make_htf_poi_fn(self.times, self.events)
        self.assertFalse(fn(-1, 1))
        self.assertFalse(fn(len(self.times), 1))

    def test_target_string_direction_is_accepted(self):
        events = [ev(START + 5, 1), ev(START + 7, -1)]
        fn = make_htf_poi_fn(self.times, events)
        self.assertTrue(fn(6, "BULLISH"))
        self.assertFalse(fn(6, "BEARISH"))  # bearish event is after this bar

    def test_window_zero_means_no_limit(self):
        events = [ev(START + 1, 1), ev(START + 2, 1)]
        fn = make_htf_poi_fn(self.times, events, window_n=0)
        self.assertTrue(fn(10, 1))

    def test_window_keeps_only_last_n_events(self):
        # window_n=1 with a single prior event still anchors; a future event does not.
        events = [ev(START + 1, 1)]
        fn = make_htf_poi_fn(self.times, events, window_n=1)
        self.assertTrue(fn(10, 1))
        self.assertFalse(fn(0, 1))

    def test_index_filters_parents_and_sorts_stable(self):
        events = [ev(START + 5, 1, tf="H1"), ev(START + 3, -1, tf="H1"),
                  ev(START + 4, 1, tf="H4")]
        only_h4 = build_htf_structure_index(events, parents=("H4",))
        self.assertEqual([e.time for e in only_h4], [START + 4])
        all_parents = build_htf_structure_index(events)
        self.assertEqual([e.time for e in all_parents], [START + 3, START + 4, START + 5])

    def test_invalid_parent_event_rejected(self):
        with self.assertRaises(ValueError):
            ev(START, 0)
        with self.assertRaises(ValueError):
            ParentEvent(time=START, direction=1, kind="BREAK", tf="H4")
        with self.assertRaises(ValueError):
            ParentEvent(time=START, direction=1, kind="BOS", tf="M15")


class TestMinimalDetector(unittest.TestCase):
    def _bars(self):
        # Pivot high at j=2 confirmed at i=4; close breaks it -> BOS at i=4.
        specs = [
            (0, 1.00, 0.99, 1.00),
            (1, 1.01, 1.00, 1.01),
            (2, 1.10, 1.01, 1.05),   # candidate pivot high
            (3, 1.09, 1.02, 1.08),
            (4, 1.12, 1.09, 1.13),   # confirmation + breakout
            (5, 1.13, 1.10, 1.12),
        ]
        return [SimpleNamespace(time=START + i, high=h, low=l, close=c)
                for i, (_, h, l, c) in enumerate(specs)]

    def test_no_event_before_confirmation_bar(self):
        bars = self._bars()
        events = detect_market_structure_minimal(bars, lookback=2)
        self.assertTrue(events)
        self.assertEqual(events[0].time, START + 4)  # j=2 confirmed at i=4
        self.assertFalse(any(e.time < START + 4 for e in events))

    def test_event_uses_confirmation_time_not_pivot_time(self):
        bars = self._bars()
        events = detect_market_structure_minimal(bars, lookback=2)
        self.assertEqual(events[0].kind, "BOS")
        self.assertEqual(events[0].direction, 1)
        self.assertEqual(events[0].tf, "H4")
        self.assertEqual(events[0].time, bars[4].time)

    def test_detector_never_looks_ahead_of_confirmation(self):
        bars = self._bars()
        for cut in range(4, len(bars)):
            partial = detect_market_structure_minimal(bars[:cut], lookback=2)
            self.assertTrue(all(e.time <= bars[cut - 1].time for e in partial))


if __name__ == "__main__":
    unittest.main()