"""INVARIANT 3: M15 semantics -- open 08:00 closes 08:15; position zero unused.

Port of 03_DATOS_MERCADO/Validacion/Fuentes_ICT3/test_bar_semantics.py.ref
(byte-identical to MT5-POI-Compartido/SMC3.0/tools/london/tests/test_bar_semantics.py).
Changes: pytest -> unittest, `helpers` -> helpers_synthetic.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
from datetime import timedelta

from helpers_synthetic import (
    CUTOFF_DATE,
    closed_frame,
    iso_utc,
    latest_closed,
    london_0815_utc,
    make_raw_feed,
    parse_iso_utc,
    to_utc,
    validate_bar,
)

CUTOFF = to_utc(london_0815_utc(CUTOFF_DATE))


class TestBarSemantics(unittest.TestCase):
    def test_m15_open_0800_closes_0815_and_is_last_closed(self):
        raw = make_raw_feed()
        last = latest_closed(raw, CUTOFF)
        self.assertIsNotNone(last)
        self.assertEqual(parse_iso_utc(last["open_utc"]), CUTOFF - timedelta(minutes=15))
        self.assertEqual(parse_iso_utc(last["close_utc"]), CUTOFF)
        self.assertIn("08:00:00", last["open_london"])
        self.assertIn("08:15:00", last["close_london"])
        self.assertEqual(validate_bar(last), [])

    def test_position_zero_is_never_used_as_closed_bar(self):
        raw = make_raw_feed(poison_index0=True)
        anchor = raw[0]
        last = latest_closed(raw, CUTOFF)
        self.assertIsNot(last, raw[0])
        self.assertIs(last, closed_frame(raw)[-2])  # 08:00-08:15, never the anchor
        self.assertNotIn(anchor["close_utc"], {b["close_utc"] for b in closed_frame(raw)})
        self.assertEqual(parse_iso_utc(last["close_utc"]), CUTOFF)
        self.assertTrue(all(b is not anchor for b in closed_frame(raw)))

    def test_malformed_bar_duration_is_rejected(self):
        raw = make_raw_feed()
        bad = dict(raw[1])
        opened = parse_iso_utc(bad["open_utc"])
        bad["close_utc"] = iso_utc(opened + timedelta(minutes=30))
        errors = validate_bar(bad)
        self.assertTrue(errors)
        self.assertTrue(any("wrong bar duration" in e for e in errors))

    def test_bar_after_cutoff_is_not_eligible(self):
        raw = make_raw_feed()
        future = raw[-1]  # 08:15-08:30, closes after the cut
        last = latest_closed(raw, CUTOFF)
        self.assertIsNot(last, future)
        self.assertGreater(parse_iso_utc(future["close_utc"]), CUTOFF)


if __name__ == "__main__":
    unittest.main()