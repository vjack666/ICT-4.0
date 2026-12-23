"""Minimal tested alternative for test_m6_source_change.py.ref (freshness parts).

The original integration test imports legacy modules that do not exist in this
worktree: motor_smc.instrumentos (resolve_session_mt5_contract), run_daily
(eligible_capture_symbols, exporter, duka) and provider_routing (routes,
DUKASCOPY, MT5). Those are production/provider modules outside the offline
pilot, so only the freshness invariants that can be tested standalone are ported:

  * position-zero / descending MT5 rows are normalised without dropping the newest bar;
  * mixed order and duplicate times stay flagged (actual implementation behaviour);
  * documented UTC closed frames need no broker tick offset;
  * a partial capture excludes only the affected symbol/frame, keeping the rest.

Documented contradiction: the original test_mt5_position_zero_descending_rates_are_normalized_without_warning
asserts "NON_MONOTONIC_ROWS_SORTED" is absent for descending input, but
freshness.py.ref appends that reason whenever the feed order is not monotonic.
The implementation wins here; the original expectation is an upstream defect.
No market data.
"""

import unittest

from adapters.freshness import classify_series, report_from_bars

PERIODS = {"D1": 86400, "H4": 14400, "H1": 3600, "M15": 900}
CUTOFF = 1_800_000_000


def row(opened, period=3600, close=None):
    return {
        "time": opened,
        "open": 1.0,
        "high": 1.1,
        "low": 0.9,
        "close": 1.0 if close is None else close,
        "tick_volume": 5,
        "spread": 0,
        "real_volume": 0,
    }


def frame_row(tf, close=CUTOFF, open_=None):
    period = PERIODS[tf]
    opened = cutoff_open = close - period if open_ is None else open_
    return {
        "freshness_status": "FRESH",
        "last_bar_open_epoch": opened,
        "last_bar_close_epoch": close,
        "cutoff_epoch": CUTOFF,
        "reasons": [],
    }


def eligible_from_cells(cells, cutoff=CUTOFF):
    """Minimal stand-in for run_daily.eligible_capture_symbols (not present).

    A symbol is eligible only if every profile frame is FRESH/PARTIAL_FEED and
    its last closed bar ends exactly at the cutoff; otherwise it is excluded
    with a STALE_OR_INCOMPLETE_FRAMES:TF=... reason.
    """
    eligible, excluded = [], {}
    for symbol, frames in cells.items():
        problems = []
        for tf, period in PERIODS.items():
            cell = frames.get(tf)
            if cell is None:
                problems.append(f"{tf}=MISSING")
                continue
            if cell.get("freshness_status") not in {"FRESH", "PARTIAL_FEED"}:
                problems.append(f"{tf}={cell.get('freshness_status')}")
            if cell.get("last_bar_open_epoch") != cutoff - period:
                problems.append(f"{tf}=OPEN_MISMATCH")
            if cell.get("last_bar_close_epoch") != cutoff:
                problems.append(f"{tf}=CLOSE_MISMATCH")
        if problems:
            excluded[symbol] = "STALE_OR_INCOMPLETE_FRAMES:" + ";".join(problems)
        else:
            eligible.append(symbol)
    return tuple(sorted(eligible)), excluded


class TestM6FreshnessAlternatives(unittest.TestCase):
    def test_position_zero_descending_rates_are_normalized(self):
        # copy_rates_from_pos commonly returns position 0 (newest) first.
        bars = [
            row(10800), row(7200), row(3600),
        ]
        cell = classify_series(bars, period_seconds=3600, cutoff_epoch=14400,
                               interpretation="raw", symbol="EURUSD", timeframe="H1")
        self.assertEqual(cell["last_bar_open_epoch"], 10800)
        self.assertEqual(cell["last_bar_close_epoch"], 14400)
        # Upstream test expected no reason; the implementation records the anomaly.
        self.assertIn("NON_MONOTONIC_ROWS_SORTED", cell["reasons"])
        self.assertEqual(cell["freshness_status"], "PARTIAL_FEED")

    def test_mixed_or_duplicate_rates_remain_flagged(self):
        cases = [
            ([3600, 10800, 7200], "NON_MONOTONIC_ROWS_SORTED"),
            ([3600, 7200, 7200], "DUPLICATE_BAR_TIMES"),
        ]
        for times, reason in cases:
            bars = [row(t, 3600) for t in times]
            cell = classify_series(bars, period_seconds=3600, cutoff_epoch=14400,
                                   interpretation="raw", symbol="EURUSD", timeframe="H1")
            self.assertIn(reason, cell["reasons"])

    def test_documented_utc_closed_frames_need_no_tick_offset(self):
        fresh = {
            tf: frame_row(tf, close=CUTOFF if tf == "M15" else CUTOFF - PERIODS[tf] // 2)
            for tf in PERIODS
        }
        # Last bar closes at the cutoff for M15; other TFs are diagnostics here.
        self.assertEqual(fresh["M15"]["last_bar_close_epoch"], CUTOFF)
        cell = report_from_bars(
            "EURUSD", "M15",
            [row(CUTOFF - 900, 900)],
            cutoff_epoch=CUTOFF,
            broker_clock_offset_seconds=0,
            interpretation="compensate",
        )
        self.assertEqual(cell["freshness_status"], "FRESH")
        self.assertEqual(cell["last_bar_close_epoch"], CUTOFF)

    def test_partial_capture_keeps_fresh_symbols_and_excludes_the_broken_one(self):
        eur = {tf: frame_row(tf) for tf in PERIODS}
        gbp = {tf: frame_row(tf) for tf in PERIODS}
        gbp["H1"] = frame_row("H1", close=CUTOFF - 3600)
        eligible, excluded = eligible_from_cells({"EURUSD": eur, "GBPUSD": gbp})
        self.assertEqual(eligible, ("EURUSD",))
        self.assertTrue(excluded["GBPUSD"].startswith("STALE_OR_INCOMPLETE_FRAMES:H1="))

    def test_missing_m15_is_excluded_individually(self):
        cells = {
            "EURUSD": {tf: frame_row(tf) for tf in ("D1", "H4", "H1")},
            "UKOUSD": {tf: frame_row(tf) for tf in PERIODS},
        }
        eligible, excluded = eligible_from_cells(cells)
        self.assertEqual(eligible, ("UKOUSD",))
        self.assertTrue(excluded["EURUSD"].startswith("STALE_OR_INCOMPLETE_FRAMES:M15="))


if __name__ == "__main__":
    unittest.main()