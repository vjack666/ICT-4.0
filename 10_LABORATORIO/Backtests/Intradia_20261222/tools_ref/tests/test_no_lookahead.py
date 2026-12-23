"""INVARIANT 1: no look-ahead. Event and POI timestamps <= snapshot cutoff.

Port of 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_no_lookahead.py.ref
(byte-identical test logic to MT5-POI-Compartido/SMC3.0/tools/london/tests/test_no_lookahead.py).
Changes: pytest -> unittest, `helpers` -> helpers_synthetic (provenance: the
companion helpers.py of that suite, vendored in tests/helpers_synthetic.py).
No market data: the bundle is synthetic.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
from datetime import timedelta

from helpers_synthetic import (
    CUTOFF_DATE,
    check_no_lookahead,
    iso_utc,
    london_0815_utc,
    make_bundle,
    to_utc,
)

CUTOFF = to_utc(london_0815_utc(CUTOFF_DATE))


class TestNoLookahead(unittest.TestCase):
    def test_good_bundle_has_no_post_cutoff_events_or_pois(self):
        self.assertEqual(check_no_lookahead(make_bundle(), CUTOFF), [])

    def test_timestamps_equal_to_cutoff_are_allowed(self):
        bundle = make_bundle()
        for inst in bundle["instruments"].values():
            inst["events"][0]["observed_at"] = iso_utc(CUTOFF)
            inst["pois"][0]["created_at"] = iso_utc(CUTOFF)
        self.assertEqual(check_no_lookahead(bundle, CUTOFF), [])

    def test_event_after_cutoff_is_rejected(self):
        bundle = make_bundle()
        late = iso_utc(CUTOFF + timedelta(minutes=1))
        bundle["instruments"]["EURUSD"]["events"][0]["observed_at"] = late
        errors = check_no_lookahead(bundle, CUTOFF)
        self.assertTrue(errors, "a post-cutoff event must be detected")
        self.assertTrue(all("EURUSD.events[0].observed_at after cutoff" in e for e in errors))

    def test_poi_created_after_cutoff_is_rejected(self):
        bundle = make_bundle()
        late = iso_utc(CUTOFF + timedelta(seconds=1))
        bundle["instruments"]["GBPUSD"]["pois"][0]["created_at"] = late
        errors = check_no_lookahead(bundle, CUTOFF)
        self.assertTrue(errors, "a POI born after the cut must be detected")
        self.assertTrue(any("GBPUSD.pois[0].created_at after cutoff" in e for e in errors))


if __name__ == "__main__":
    unittest.main()