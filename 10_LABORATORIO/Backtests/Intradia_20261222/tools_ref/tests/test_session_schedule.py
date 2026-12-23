"""Session/UTC helpers: London and New York civil clocks, DST, phases.

Adapter: adapters.session_schedule (verbatim port of
03_DATOS_MERCADO/Calendarios/Fuentes_ICT3/session_schedule.py.ref; stdlib +
tzdata 2026.6). The helper asserts historical broker labels are NOT UTC; only
dated receipts can prove that.
"""

import unittest
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from adapters.session_schedule import (
    GUAYAQUIL_TZ,
    LONDON_TZ,
    NEW_YORK_TZ,
    SESSIONS,
    describe_phase,
    windows_task_plan,
)


class TestSessionSchedule(unittest.TestCase):
    def test_london_cutoff_uses_iana_offsets(self):
        winter = SESSIONS["london_0815"].cutoff(date(2026, 1, 15))
        summer = SESSIONS["london_0815"].cutoff(date(2026, 7, 15))
        self.assertEqual(winter.utcoffset(), timedelta(0))
        self.assertEqual(summer.utcoffset().total_seconds(), 3600)
        self.assertEqual(winter.astimezone(timezone.utc).hour, 8)
        self.assertEqual(summer.astimezone(timezone.utc).hour, 7)

    def test_new_york_cutoff_uses_iana_offsets(self):
        winter = SESSIONS["newyork_0815"].cutoff(date(2026, 1, 15))
        summer = SESSIONS["newyork_0815"].cutoff(date(2026, 7, 15))
        self.assertEqual(winter.astimezone(timezone.utc).hour, 13)
        self.assertEqual(summer.astimezone(timezone.utc).hour, 12)

    def test_guayaquil_is_display_only_and_fixed_offset(self):
        winter = SESSIONS["london_0815"].cutoff(date(2026, 1, 15))
        summer = SESSIONS["london_0815"].cutoff(date(2026, 7, 15))
        self.assertEqual(winter.astimezone(ZoneInfo(GUAYAQUIL_TZ)).utcoffset().total_seconds(), -18000)
        self.assertEqual(summer.astimezone(ZoneInfo(GUAYAQUIL_TZ)).utcoffset().total_seconds(), -18000)
        self.assertEqual(winter.astimezone(ZoneInfo(GUAYAQUIL_TZ)).hour, 3)
        self.assertEqual(summer.astimezone(ZoneInfo(GUAYAQUIL_TZ)).hour, 2)

    def test_dst_boundaries(self):
        before = SESSIONS["london_0815"].cutoff(date(2026, 3, 28))
        after = SESSIONS["london_0815"].cutoff(date(2026, 3, 30))
        self.assertEqual(before.utcoffset().total_seconds(), 0)
        self.assertEqual(after.utcoffset().total_seconds(), 3600)
        before_end = SESSIONS["london_0815"].cutoff(date(2026, 10, 24))
        after_end = SESSIONS["london_0815"].cutoff(date(2026, 10, 26))
        self.assertEqual(before_end.utcoffset().total_seconds(), 3600)
        self.assertEqual(after_end.utcoffset().total_seconds(), 0)

    def test_market_date_uses_local_zone(self):
        # 2026-11-23T02:00Z is still 2026-11-22 in London (DST is over, UTC+0).
        now = datetime(2026, 11, 23, 2, 0, tzinfo=timezone.utc)
        self.assertEqual(SESSIONS["london_0815"].market_date(now), date(2026, 11, 23))
        # New York is UTC-5 in winter: 2026-11-23T02:00Z is 2026-11-22 21:00.
        self.assertEqual(SESSIONS["newyork_0815"].market_date(now), date(2026, 11, 22))

    def test_phase_bounds_and_due(self):
        window = SESSIONS["london_0815"]
        day = date(2026, 11, 23)
        start, end = window.phase_bounds("capture", day)
        self.assertEqual(start, window.capture_at(day))
        self.assertEqual(end, window.read_at(day))
        self.assertTrue(window.is_due("capture", start))
        self.assertTrue(window.is_due("capture", end - timedelta(seconds=1)))
        self.assertFalse(window.is_due("capture", end))
        read_start, read_end = window.phase_bounds("read", day)
        self.assertEqual(read_end - read_start, timedelta(minutes=1))
        self.assertTrue(window.is_due("read", read_start))
        self.assertFalse(window.is_due("read", read_end))
        with self.assertRaises(ValueError):
            window.phase_bounds("nope", day)

    def test_weekend_is_not_due(self):
        saturday = datetime(2026, 11, 21, 9, 0, tzinfo=timezone.utc)
        self.assertFalse(SESSIONS["london_0815"].is_due("capture", saturday))

    def test_describe_phase_has_market_utc_and_guayaquil(self):
        out = describe_phase(SESSIONS["london_0815"], "capture", date(2026, 11, 23))
        self.assertEqual(set(out), {"market", "utc", "guayaquil"})
        self.assertTrue(out["utc"].endswith("+00:00"))
        self.assertEqual(out["guayaquil"][-6:], "-05:00")

    def test_task_plan_covers_both_phases_and_seasons(self):
        plan = windows_task_plan(2026)
        self.assertEqual(len(plan), 6)  # 3 windows x 2 phases
        for row in plan:
            self.assertEqual(len(row["utc_times"]), 2)  # Jan and Jul examples
            self.assertEqual(len(row["examples"]), 2)


if __name__ == "__main__":
    unittest.main()