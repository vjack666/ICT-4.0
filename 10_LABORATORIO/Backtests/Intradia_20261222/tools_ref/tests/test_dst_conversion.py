"""INVARIANT 7: 08:15 Europe/London -> UTC with real GMT/BST offsets via zoneinfo.

Port of 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_dst_conversion.py.ref
(byte-identical to MT5-POI-Compartido/SMC3.0/tools/london/tests/test_dst_conversion.py).
Changes: pytest -> unittest, `helpers` -> helpers_synthetic.
No market data; timezone rules come from tzdata 2026.6.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
from datetime import date, datetime, time, timedelta, timezone

from helpers_synthetic import (
    GUAYAQUIL_TZ,
    LONDON_TZ,
    iso_utc,
    london_0815_guayaquil,
    london_0815_utc,
    london_cutoff,
)


class TestDstConversion(unittest.TestCase):
    def test_winter_0815_london_is_0815_utc_and_0315_guayaquil(self):
        d = date(2026, 1, 15)
        cutoff = london_cutoff(d)
        self.assertEqual(london_0815_utc(d), datetime(2026, 1, 15, 8, 15, tzinfo=timezone.utc))
        guayaquil = london_0815_guayaquil(d)
        self.assertEqual((guayaquil.hour, guayaquil.minute), (3, 15))
        self.assertEqual(guayaquil.date(), d)
        self.assertEqual(iso_utc(cutoff), "2026-01-15T08:15:00Z")

    def test_summer_0815_london_is_0715_utc_and_0215_guayaquil(self):
        d = date(2026, 7, 15)
        cutoff = london_cutoff(d)
        self.assertEqual(london_0815_utc(d), datetime(2026, 7, 15, 7, 15, tzinfo=timezone.utc))
        guayaquil = london_0815_guayaquil(d)
        self.assertEqual((guayaquil.hour, guayaquil.minute), (2, 15))
        self.assertEqual(guayaquil.date(), d)
        self.assertEqual(iso_utc(cutoff), "2026-07-15T07:15:00Z")

    def test_offsets_are_read_from_zoneinfo_not_hardcoded(self):
        winter = london_cutoff(date(2026, 1, 15))
        summer = london_cutoff(date(2026, 7, 15))
        self.assertEqual(winter.utcoffset(), timedelta(0))
        self.assertEqual(summer.utcoffset(), timedelta(hours=1))
        self.assertEqual(winter.tzname(), "GMT")
        self.assertEqual(summer.tzname(), "BST")
        self.assertEqual(winter.astimezone(GUAYAQUIL_TZ).utcoffset(), timedelta(hours=-5))
        self.assertEqual(summer.astimezone(GUAYAQUIL_TZ).utcoffset(), timedelta(hours=-5))
        self.assertEqual(
            datetime.combine(date(2026, 7, 15), time(8, 15), tzinfo=LONDON_TZ)
            .astimezone(LONDON_TZ).utcoffset(),
            timedelta(hours=1),
        )

    def test_dst_transition_boundaries_use_correct_offset(self):
        # 2026: BST starts 2026-03-29, ends 2026-10-25 (last Sundays).
        expectations = [
            (date(2026, 3, 28), 8, 3, timedelta(0)),
            (date(2026, 3, 30), 7, 2, timedelta(hours=1)),
            (date(2026, 10, 24), 7, 2, timedelta(hours=1)),
            (date(2026, 10, 26), 8, 3, timedelta(0)),
        ]
        for d, utc_hour, gq_hour, offset in expectations:
            cutoff = london_cutoff(d)
            self.assertEqual(cutoff.utcoffset(), offset)
            converted = london_0815_utc(d)
            self.assertEqual((converted.hour, converted.minute), (utc_hour, 15))
            local = london_0815_guayaquil(d)
            self.assertEqual((local.hour, local.minute), (gq_hour, 15))


if __name__ == "__main__":
    unittest.main()