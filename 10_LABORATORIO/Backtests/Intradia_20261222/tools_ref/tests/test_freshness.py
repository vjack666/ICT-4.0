"""Freshness classifier (pure): FRESH/STALE/PARTIAL/WEEKEND/offset/edge cases.

Adapter: adapters.freshness (curated port of the pure classifier in
03_DATOS_MERCADO/Normalizacion/Fuentes_ICT3/freshness.py.ref; the MT5 adapter
and CLI are intentionally not ported: offline, no terminal, no credentials).
Synthetic bars only; no market data.
"""

import unittest
from datetime import datetime, timezone

CUTOFF = int(datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc).timestamp())  # Monday, aligned

from adapters.freshness import (
    TIMEFRAME_SECONDS,
    Bar,
    closed_frame,
    classify_series,
    parse_cutoff,
    report_from_bars,
)


def bars(specs, period=3600):
    """specs: list of (open_epoch, close_epoch) -> Bar rows in feed order."""
    return [
        Bar(time=open_, open=1.0, high=1.1, low=0.9, close=1.0,
            tick_volume=5, spread=0, real_volume=0)
        for open_, _ in specs
    ]


def hourly_series(last_close, count=10, period=3600):
    """Consecutive bars whose LAST close is ``last_close`` (open = close - period)."""
    return [(last_close - period * (count - i), last_close - period * (count - i - 1))
            for i in range(count)]


class TestFreshnessBasics(unittest.TestCase):
    def test_fresh_series_reaching_cutoff(self):
        cutoff = CUTOFF
        rows = bars(hourly_series(cutoff, 10))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "FRESH")
        self.assertEqual(cell["last_bar_close_epoch"], cutoff)
        self.assertEqual(cell["last_bar_open_epoch"], cutoff - 3600)
        self.assertEqual(cell["lag_periods"], 0)
        self.assertEqual(cell["bars_count"], 10)
        self.assertEqual(cell["missing_bars"], 0)

    def test_stale_feed_reports_lag(self):
        cutoff = CUTOFF
        rows = bars(hourly_series(cutoff - 3 * 3600, 10))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "STALE_FEED")
        self.assertEqual(cell["lag_periods"], 3)
        self.assertTrue(any(r.startswith("STALE_BY_") for r in cell["reasons"]))

    def test_missing_bar_is_partial(self):
        cutoff = CUTOFF
        series = hourly_series(cutoff, 10)
        rows = bars(series[:2] + series[3:])  # drop the 3rd bar -> 1h hole
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "PARTIAL_FEED")
        self.assertEqual(cell["missing_bars"], 1)

    def test_duplicate_times_flagged(self):
        cutoff = CUTOFF
        rows = bars(hourly_series(cutoff, 10))
        rows.append(rows[0])  # duplicate open
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertIn("DUPLICATE_BAR_TIMES", cell["reasons"])
        self.assertEqual(cell["freshness_status"], "PARTIAL_FEED")
        self.assertEqual(cell["bars_count"], 10)

    def test_non_monotonic_feed_is_sorted_and_flagged(self):
        cutoff = CUTOFF
        rows = bars(list(reversed(hourly_series(cutoff, 10))))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        # Actual implementation behaviour: it sorts and records the anomaly.
        self.assertIn("NON_MONOTONIC_ROWS_SORTED", cell["reasons"])
        self.assertEqual(cell["freshness_status"], "PARTIAL_FEED")
        self.assertEqual(cell["last_bar_open_epoch"], cutoff - 3600)

    def test_unformed_bar_excluded(self):
        cutoff = CUTOFF
        rows = bars(hourly_series(cutoff, 10))
        rows.append(Bar(time=cutoff + 3600, open=1.0, high=1.1, low=0.9, close=1.0))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertIn("UNFORMED_BARS_EXCLUDED", cell["reasons"])
        self.assertEqual(cell["bars_count"], 10)
        self.assertEqual(cell["last_bar_close_epoch"], cutoff)

    def test_no_bars_and_symbol_missing(self):
        empty = classify_series([], period_seconds=3600, cutoff_epoch=1000,
                               symbol="EURUSD", timeframe="H1")
        self.assertEqual(empty["freshness_status"], "ERROR")
        self.assertIn("NO_BARS_RETURNED", empty["reasons"])
        missing = classify_series([], period_seconds=3600, cutoff_epoch=1000,
                                 symbol="EURUSD", timeframe="H1", symbol_present=False)
        self.assertEqual(missing["freshness_status"], "SYMBOL_MISSING")

    def test_invalid_period(self):
        cell = classify_series([Bar(0, 1, 1, 1, 1)], period_seconds=7, cutoff_epoch=1000,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "ERROR")
        self.assertIn("INVALID_PERIOD", cell["reasons"])

    def test_weekend_is_market_closed(self):
        # Saturday 2026-11-21 12:00 UTC; last Friday close at Saturday midnight.
        saturday = datetime(2026, 11, 21, 12, 0, tzinfo=timezone.utc)
        cutoff = int(saturday.timestamp())
        weekend_start = int(datetime(2026, 11, 21, 0, 0, tzinfo=timezone.utc).timestamp())
        rows = bars([(weekend_start - 3600, weekend_start)])
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "MARKET_CLOSED")
        self.assertIn("WEEKEND_NO_NEW_CLOSED_BARS", cell["reasons"])


class TestClockOffsetAndSchema(unittest.TestCase):
    def test_compensate_offset_converts_to_real_utc(self):
        cutoff_utc = 1_800_000_000
        offset = 7200
        engine_cutoff = cutoff_utc + offset
        rows = bars(hourly_series(engine_cutoff, 10))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff_utc,
                              broker_clock_offset_seconds=offset,
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["freshness_status"], "FRESH")
        self.assertEqual(cell["engine_cutoff_epoch"], engine_cutoff)
        self.assertEqual(cell["last_bar_close_epoch"], cutoff_utc)
        self.assertIsNotNone(cell["last_bar_close_utc"])
        self.assertTrue(cell["last_bar_close_utc"].endswith("Z"))

    def test_raw_interpretation_keeps_mt5_clock(self):
        cutoff_utc = 1_800_000_000
        offset = 7200
        rows = bars(hourly_series(cutoff_utc, 10))
        cell = classify_series(rows, period_seconds=3600, cutoff_epoch=cutoff_utc,
                              broker_clock_offset_seconds=offset,
                              interpretation="raw",
                              symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["clock_interpretation"], "raw")
        # Not shifted: the *_epoch values are MT5 clock values, not real UTC.
        self.assertEqual(cell["last_bar_close_epoch"], cutoff_utc)
        self.assertNotEqual(cell["last_bar_close_epoch"], cutoff_utc + offset)

    def test_report_from_bars_matches_classify_series(self):
        cutoff = 1_700_000_000
        rows = bars(hourly_series(cutoff - 900, 20), period=900)
        a = classify_series(rows, period_seconds=900, cutoff_epoch=cutoff,
                            symbol="EURUSD", timeframe="M15")
        b = report_from_bars("EURUSD", "M15", rows, cutoff_epoch=cutoff)
        self.assertEqual(a, b)
        self.assertEqual(TIMEFRAME_SECONDS["M15"], 900)

    def test_parse_cutoff_accepts_epoch_and_iso(self):
        self.assertEqual(parse_cutoff("1700000000"), 1_700_000_000)
        self.assertEqual(parse_cutoff("2023-11-14T22:13:20Z"), 1_700_000_000)
        self.assertEqual(parse_cutoff("2023-11-14T23:13:20+01:00"), 1_700_000_000)
        self.assertEqual(parse_cutoff("2023-11-14T22:13:20"), 1_700_000_000)

    def test_closed_frame_uses_successor_when_shorter(self):
        self.assertEqual(closed_frame(1000, 60, successor_open=1030), 1030)
        self.assertEqual(closed_frame(1000, 60, successor_open=1100), 1060)
        self.assertEqual(closed_frame(1000, 60), 1060)


if __name__ == "__main__":
    unittest.main()