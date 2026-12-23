"""Pruebas de las referencias adaptadas: prefijo, sin look-ahead, frescura y contrato."""
from __future__ import annotations

from datetime import datetime, timezone
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "refs_adapted"))

import fase8_refs_adapted as ref


def _event(time, direction=1, kind="BOS", tf="H4"):
    return (int(time), int(direction), kind, tf)


class TestLineageVerbatim(unittest.TestCase):
    def test_hashes_originals(self):
        got = ref.verify_sources()
        self.assertEqual(len(got), 5)
        for key, digest in got.items():
            self.assertEqual(digest, ref.EXPECTED_SHA256[key])

    def test_parent_before_child_and_future_rejected(self):
        parent = ref.CausalLink("p", "c", "BOS_TO_FVG", 10, 12)
        self.assertEqual((parent.parent_id, parent.child_id), ("p", "c"))
        with self.assertRaises(ValueError):
            ref.CausalLink("p", "c", "X", 20, 12)
        with self.assertRaises(ValueError):
            ref.CausalLink("p", "p", "X", 1, 2)

    def test_duplicate_links_rejected(self):
        a = ref.link(type("O", (), {"id": "p", "bar_index": 1, "bar_time": 1, "creation_time": 1})(),
                     type("O", (), {"id": "c", "bar_index": 2, "bar_time": 2, "creation_time": 2})(),
                     "REL")
        b = ref.link(type("O", (), {"id": "p", "bar_index": 1, "bar_time": 1, "creation_time": 1})(),
                     type("O", (), {"id": "c", "bar_index": 2, "bar_time": 2, "creation_time": 2})(),
                     "REL")
        with self.assertRaises(ValueError):
            ref.validate_links([a, b])


class TestNoLookaheadCrossTF(unittest.TestCase):
    def test_event_after_ltf_is_not_visible(self):
        ltf_times = [100, 200, 300]
        events = [_event(400, 1)]
        fn = ref.make_htf_poi_fn(ltf_times, events)
        self.assertFalse(fn(0, 1))
        self.assertFalse(fn(2, 1))

    def test_event_at_or_before_ltf_is_visible(self):
        ltf_times = [100, 200, 300]
        events = [_event(200, 1), _event(500, -1)]
        fn = ref.make_htf_poi_fn(ltf_times, events)
        self.assertTrue(fn(1, 1))
        self.assertTrue(fn(2, 1))
        self.assertFalse(fn(2, -1))

    def test_no_parent_direction_does_not_block(self):
        fn = ref.make_htf_poi_fn([100], [_event(50, -1)])
        self.assertTrue(fn(0, 1))


class TestInvalidationFrozenAtBirth(unittest.TestCase):
    def test_level_is_opposite_edge_and_uses_only_current_bar(self):
        rule = ref.freeze_invalidation(1, 1.09900, 1.10000, 1700000000)
        self.assertEqual(rule.kind, "ZONA_INVALIDADA")
        self.assertEqual(rule.level, 1.09900)  # L, borde opuesto para alcista
        self.assertTrue(ref.check_invalidation(rule, 1.09899, 1.09950, 1.09850))
        self.assertFalse(ref.check_invalidation(rule, 1.09950, 1.09980, 1.09920))

        short = ref.freeze_invalidation(-1, 1.09900, 1.10000, 1700000000)
        self.assertEqual(short.level, 1.10000)  # U, borde opuesto para bajista
        self.assertTrue(ref.check_invalidation(short, 1.10001, 1.10050, 1.10001))
        self.assertFalse(ref.check_invalidation(short, 1.09950, 1.10000, 1.09901))

    def test_no_timeout_and_no_inherited_veto(self):
        rule = ref.freeze_invalidation(1, 1.0, 1.1, 1)
        self.assertEqual(rule.kind, "ZONA_INVALIDADA")
        self.assertNotIn("TIMEOUT", rule.kind)
        self.assertFalse(hasattr(rule, "deadline_idx"))


class TestContractObservationOnly(unittest.TestCase):
    def _event(self, **over):
        event = {
            "event_id": "e1", "symbol": "EURUSD", "session_open": 0,
            "observed_at": 500, "state_time": 500, "accept_time": None,
            "level_name": "PDH", "level": 1.1, "direction": 1, "force": {},
            "link_state": "OK", "current_state": "X",
            "retest_at": None, "poi_candidates": [], "primary_poi": None,
            "transition_history": [], "window_results": {},
            "observation_windows": [], "pending_evidence": [],
            "wait_reason": "OBSERVATION_ONLY",
            "entry_authorized": False, "mode": "OBSERVE_ONLY_NO_ORDER",
            # claves causales Fase 8 (extra, no generan conflicto con el contrato)
            "case_id": "F8-test", "born_at": 100, "touch_at": 200,
            "confirmation_at": 300, "state": "CONFIRMADO",
        }
        event.update(over)
        return event

    def _block(self, event=None):
        return {
            "schema_version": "0.2-research",
            "mode": "OBSERVE_ONLY_NO_ORDER",
            "entry_authorized": False,
            "events": [event or self._event()],
            "load": {
                "m5_loaded": False, "m1_loaded": False,
                "last_closed_m5": None, "last_closed_m1": None,
                "coverage": {"m5_bars_closed": 0, "m1_bars_closed": 0,
                             "m5_first_closed": None, "m1_first_closed": None,
                             "events_requested": 0},
                "load_reason": "NOT_USED_M15_AUTHORITY",
            },
        }

    def test_valid_observation_record(self):
        self.assertEqual(ref.fase8_observation_record(self._block()), [])

    def test_entry_authorized_true_is_rejected(self):
        issues = ref.fase8_observation_record(self._block(self._event(entry_authorized=True)))
        self.assertTrue(any("entry_authorized" in i for i in issues))

    def test_forbidden_execution_key_is_rejected(self):
        issues = ref.fase8_observation_record(self._block(self._event(order={"x": 1})))
        self.assertTrue(any("clave_prohibida" in i for i in issues))

    def test_cutoff_rejects_future_event(self):
        block = self._block(self._event(observed_at=500, state_time=500))
        issues = ref.ict3_validate(block, cutoff=400)
        self.assertTrue(any("posterior al corte" in i for i in issues))
        self.assertEqual(ref.ict3_validate(block, cutoff=600), [])


class TestFreshnessVerbatim(unittest.TestCase):
    def _bars(self, n=96, start=0, step=900, drop=()):
        rows = []
        for i in range(n):
            if i in drop:
                continue
            t = start + i * step
            rows.append({"time": t, "open": 1.0, "high": 1.001, "low": 0.999,
                         "close": 1.0005, "tick_volume": 1, "spread": 0,
                         "real_volume": 0})
        return rows

    def _report(self, bars, cutoff):
        return ref.freshness_report(
            bars, period_seconds=900, cutoff_epoch=cutoff,
            broker_clock_offset_seconds=0, symbol="EURUSD", timeframe="M15")

    def test_complete_series_is_fresh(self):
        # 2024-01-29 es lunes; 96 velas M15 cubren el día completo.
        start = int(datetime(2024, 1, 29, tzinfo=timezone.utc).timestamp())
        cutoff = start + 96 * 900
        cell = self._report(self._bars(start=start), cutoff)
        self.assertEqual(cell["freshness_status"], "FRESH")
        self.assertEqual(cell["missing_bars"], 0)
        self.assertFalse(cell["certification"]["historical_utc"])

    def test_duplicate_times_is_partial_feed(self):
        start = int(datetime(2024, 1, 29, tzinfo=timezone.utc).timestamp())
        cutoff = start + 96 * 900
        rows = self._bars(start=start)
        rows.append(dict(rows[0]))  # mismo open, duplicado
        cell = self._report(rows, cutoff)
        self.assertEqual(cell["freshness_status"], "PARTIAL_FEED")
        self.assertIn("DUPLICATE_BAR_TIMES", cell["reasons"])

    def test_truncated_final_bar_is_stale_feed(self):
        # El clasificador verbatim cuenta slots hasta el último open, así que una
        # vela final ausente con corte posterior aparece como STALE_FEED (lag), no
        # como PARTIAL_FEED. La auditoría de datos complementa con huecos por id.
        start = int(datetime(2024, 1, 29, tzinfo=timezone.utc).timestamp())
        cutoff = start + 96 * 900
        cell = self._report(self._bars(start=start, drop={95}), cutoff)
        self.assertEqual(cell["freshness_status"], "STALE_FEED")
        self.assertEqual(cell["lag_periods"], 1)

    def test_stale_cutoff_is_stale_feed(self):
        start = int(datetime(2024, 1, 29, tzinfo=timezone.utc).timestamp())
        cutoff = start + 97 * 900  # después del último cierre (24:00)
        cell = self._report(self._bars(start=start), cutoff)
        self.assertEqual(cell["freshness_status"], "STALE_FEED")

    def test_clock_not_certified_does_not_change_classifier(self):
        start = int(datetime(2024, 1, 29, tzinfo=timezone.utc).timestamp())
        cutoff = start + 96 * 900
        cell = self._report(self._bars(start=start), cutoff)
        self.assertEqual(cell["freshness_status"], "FRESH")
        self.assertEqual(cell["historical_utc_conversion"], "NOT_CERTIFIED")
        self.assertFalse(cell["certification"]["bid_ask_sequenced"])


if __name__ == "__main__":
    unittest.main()