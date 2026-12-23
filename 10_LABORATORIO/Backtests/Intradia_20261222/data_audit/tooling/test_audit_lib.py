"""Tests for the adapted data-audit primitives.

Adapted from 11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_dst_conversion.py.ref
(SHA-256 57ec5ebc34d49c5038c3cc2b583add5bf397afa911ed5efb1d82d85c70198b18)
and from the project's civil-clock/session helpers.  These are pure tests:
no market data, no MT5, no orders, no network.
"""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_lib as al


class TestDstConversion(unittest.TestCase):
    def test_winter_0815_london_is_0815_utc_and_0315_guayaquil(self):
        cutoff = al.civil_cutoff("LONDRES", dt.date(2026, 1, 15), dt.time(8, 15))
        self.assertEqual(cutoff["utc"], "2026-01-15T08:15:00Z")
        self.assertEqual(cutoff["guayaquil"], "2026-01-15T03:15:00Z")
        self.assertEqual(cutoff["utcoffset_seconds"], 0)
        self.assertEqual(cutoff["tzname"], "GMT")

    def test_summer_0815_london_is_0715_utc_and_0215_guayaquil(self):
        cutoff = al.civil_cutoff("LONDRES", dt.date(2026, 7, 15), dt.time(8, 15))
        self.assertEqual(cutoff["utc"], "2026-07-15T07:15:00Z")
        self.assertEqual(cutoff["guayaquil"], "2026-07-15T02:15:00Z")
        self.assertEqual(cutoff["utcoffset_seconds"], 3600)
        self.assertEqual(cutoff["tzname"], "BST")

    def test_offsets_are_read_from_zoneinfo_not_hardcoded(self):
        winter = al.civil_cutoff("LONDRES", dt.date(2026, 1, 15), dt.time(8, 15))
        summer = al.civil_cutoff("LONDRES", dt.date(2026, 7, 15), dt.time(8, 15))
        self.assertEqual(winter["utcoffset_seconds"], 0)
        self.assertEqual(summer["utcoffset_seconds"], 3600)
        self.assertEqual(winter["tzname"], "GMT")
        self.assertEqual(summer["tzname"], "BST")
        self.assertEqual(winter["guayaquil"][11:16], "03:15")
        self.assertEqual(summer["guayaquil"][11:16], "02:15")

    def test_dst_transition_boundaries_use_correct_offset(self):
        # 2026: BST starts 2026-03-29 and ends 2026-10-25 (last Sundays).
        expectations = [
            (dt.date(2026, 3, 28), 8, 0),
            (dt.date(2026, 3, 30), 7, 3600),
            (dt.date(2026, 10, 24), 7, 3600),
            (dt.date(2026, 10, 26), 8, 0),
        ]
        for day, utc_hour, offset in expectations:
            cutoff = al.civil_cutoff("LONDRES", day, dt.time(8, 15))
            self.assertEqual(cutoff["utc"][11:13], f"{utc_hour:02d}")
            self.assertEqual(cutoff["utc"][14:19], "15:00")
            self.assertEqual(cutoff["utcoffset_seconds"], offset)

    def test_ambiguous_and_nonexistent_local_times_raise(self):
        # 2026-10-25 01:00-02:00 London is repeated (ambiguous).
        with self.assertRaises(ValueError):
            al.civil_cutoff("LONDRES", dt.date(2026, 10, 25), dt.time(1, 30))
        # 2026-03-29 01:00-02:00 London does not exist (spring forward).
        with self.assertRaises(ValueError):
            al.civil_cutoff("LONDRES", dt.date(2026, 3, 29), dt.time(1, 30))


class TestGapClassification(unittest.TestCase):
    def test_weekend_48h(self):
        gap = al.classify_gap(
            int(dt.datetime(2024, 1, 6, 0, 0, tzinfo=dt.timezone.utc).timestamp()),
            int(dt.datetime(2024, 1, 7, 23, 45, tzinfo=dt.timezone.utc).timestamp()),
        )
        self.assertEqual(gap["classification"], "WEEKEND_48H")
        self.assertEqual(gap["missing_bars"], 192)
        self.assertTrue(gap["has_saturday"])

    def test_dst_weekend_49h(self):
        gap = al.classify_gap(
            int(dt.datetime(2024, 3, 29, 0, 0, tzinfo=dt.timezone.utc).timestamp()),
            int(dt.datetime(2024, 3, 31, 0, 45, tzinfo=dt.timezone.utc).timestamp()),
        )
        self.assertEqual(gap["classification"], "WEEKEND_DST_49H")
        self.assertEqual(gap["missing_bars"], 196)

    def test_single_day_holiday_24h(self):
        gap = al.classify_gap(
            int(dt.datetime(2024, 12, 25, 0, 0, tzinfo=dt.timezone.utc).timestamp()),
            int(dt.datetime(2024, 12, 25, 23, 45, tzinfo=dt.timezone.utc).timestamp()),
        )
        self.assertEqual(gap["classification"], "HOLIDAY_SINGLE_DAY_24H")
        self.assertEqual(gap["missing_bars"], 96)
        self.assertFalse(gap["has_saturday"])

    def test_intraday_7h_hole(self):
        gap = al.classify_gap(
            int(dt.datetime(2024, 8, 2, 2, 15, tzinfo=dt.timezone.utc).timestamp()),
            int(dt.datetime(2024, 8, 2, 9, 0, tzinfo=dt.timezone.utc).timestamp()),
        )
        self.assertEqual(gap["classification"], "INTRADAY_HOLE")
        self.assertEqual(gap["missing_bars"], 28)

    def test_cross_day_no_weekend_26h(self):
        gap = al.classify_gap(
            int(dt.datetime(2025, 1, 1, 0, 0, tzinfo=dt.timezone.utc).timestamp()),
            int(dt.datetime(2025, 1, 2, 1, 45, tzinfo=dt.timezone.utc).timestamp()),
        )
        self.assertEqual(gap["classification"], "CROSS_DAY_NO_WEEKEND")
        self.assertEqual(gap["missing_bars"], 104)
        self.assertFalse(gap["has_saturday"])
        self.assertEqual(gap["calendar_evidence"], "NONE")


class TestResampleAndPrecision(unittest.TestCase):
    def test_resample_exact_and_mismatch(self):
        m15 = []
        base = 1_700_000_000
        for i in range(4):
            m15.append({
                "open_broker_epoch": base + i * 900,
                "open": 1.0 + 0.00001 * i,
                "high": 1.0001 + 0.00001 * i,
                "low": 0.9999 + 0.00001 * i,
                "close": 1.00005 + 0.00001 * i,
                "closed_by_broker_epoch": base + (i + 1) * 900,
            })
        h1 = [{
            "open_broker_epoch": base,
            "open": m15[0]["open"],
            "high": max(r["high"] for r in m15),
            "low": min(r["low"] for r in m15),
            "close": m15[-1]["close"],
            "closed_by_broker_epoch": base + 14400,
        }]
        exact = al.resample_check(h1, m15, 14400)
        self.assertEqual(exact["checked"], 1)
        self.assertEqual(exact["mismatches"], 0)
        bad = [dict(h1[0], high=9.9)]
        mismatch = al.resample_check(bad, m15, 14400)
        self.assertEqual(mismatch["mismatches"], 1)

    def test_price_precision_separates_float_artifact_from_true_extra_precision(self):
        rows = [{
            "open_broker_epoch": 1,
            "open": 1.0895299999999999,  # float artifact; equals round(...,5)
            "high": 1.104012,             # truly > 5 decimals
            "low": 1.10400,
            "close": 1.0895299999999999,
        }]
        result = al.price_precision(rows)
        self.assertEqual(result["values_differ_from_round_5"], 3)
        self.assertEqual(result["values_differ_beyond_1e_12"], 1)
        self.assertGreater(result["max_abs_diff_from_round_5"], 1e-6)
        self.assertEqual(result["zero_range_bars"], 0)
        self.assertIn(16, result["decimal_place_histogram"])


class TestCivilGridAndProvider(unittest.TestCase):
    def test_london_context_grid_has_twenty_closes(self):
        grid = al.london_context_grid(dt.date(2026, 1, 15))
        self.assertEqual(len(grid), 20)
        self.assertEqual(grid[0], "2026-01-15T08:15:00Z")
        self.assertEqual(grid[-1], "2026-01-15T13:00:00Z")

    def test_provider_identity_requires_observe_only_false_authorization(self):
        good = {
            "provider": "MetaTrader5", "broker": "ForexClub",
            "server": "ForexClub-MT5 Demo Server", "account_mode": "DEMO",
            "mode": "OBSERVE_ONLY_NO_ORDER", "entry_authorized": False,
        }
        self.assertTrue(al.provider_identity(good))
        self.assertFalse(al.provider_identity({**good, "entry_authorized": True}))


if __name__ == "__main__":
    unittest.main()
