"""Tests adapted from the archived session clock and causal lineage references."""
from datetime import date, datetime, time, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import sys
import unittest

from test_fase8_expectativas import advance, birth, candle, evt, initial, canonical

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "10_LABORATORIO/Experimentos/Intradia"))
from sesiones_civiles import TZDATA_VERSION, corte_m15


class RelojCivil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            installed = version("tzdata")
        except PackageNotFoundError:
            installed = None
        if installed != TZDATA_VERSION:
            raise unittest.SkipTest("Optional isolated requirements-lab.txt not installed.")

    def test_spring_and_autumn_mismatch(self):
        expected = {
            (3, 6): (8, 13), (3, 9): (8, 12), (3, 30): (7, 12),
            (10, 23): (7, 12), (10, 26): (8, 12), (11, 2): (8, 13),
        }
        for (month, day), (london, ny) in expected.items():
            for zone, hour in (("LONDRES", london), ("NUEVA_YORK", ny)):
                with self.subTest(date=(month, day), session=zone):
                    cut = corte_m15(zone, date(2026, month, day), time(8, 15))
                    self.assertEqual((cut.utc.hour, cut.utc.minute), (hour, 15))
                    self.assertEqual((cut.guayaquil.hour, cut.guayaquil.minute), (hour - 5, 15))
                    self.assertEqual(cut.utc.tzinfo, timezone.utc)
                    self.assertTrue(cut.weekday)

    def test_london_0815_original_reference_winter_and_summer(self):
        for month, hour, tzname in ((1, 8, "GMT"), (7, 7, "BST")):
            d = date(2026, month, 15)
            cut = corte_m15("LONDRES", d, time(8, 15))
            self.assertEqual(cut.utc, datetime(d.year, d.month, d.day, hour, 15, tzinfo=timezone.utc))
            self.assertEqual((cut.guayaquil.date(), cut.guayaquil.hour), (d, hour - 5))
            self.assertEqual(cut.market.tzname(), tzname)

    def test_weekend_flag_is_not_exchange_certification(self):
        cut = corte_m15("LONDRES", date(2026, 12, 19), time(8, 15))
        self.assertFalse(cut.weekday)
        self.assertEqual(cut.source, "RELOJ_CIVIL_NO_CALENDARIO_DEL_BROKER")

    def test_dst_fold_and_gap_are_rejected(self):
        for d in (date(2026, 3, 29), date(2026, 10, 25)):
            with self.assertRaisesRegex(ValueError, "ambiguous or nonexistent"):
                corte_m15("LONDRES", d, time(1, 30))


class SemanticaCausalAdaptada(unittest.TestCase):
    def test_broker_epoch_is_never_treated_as_civil_time(self):
        for d, local in ((1700000000, time(8, 15)), (date(2026, 3, 9), time(8, 16)),
                         (date(2026, 3, 9), time(8, 15, tzinfo=timezone.utc))):
            with self.assertRaises(ValueError):
                corte_m15("LONDRES", d, local)

    def test_unavailable_parent_cannot_be_recovered_retroactively(self):
        s = initial("EURUSD")
        bos, zone, claim = birth(14400)
        self.assertEqual(advance(s, [zone, claim], {})["changes"], [])
        later_bos = {**bos, "available_at": 28800}
        later_claim = {**claim, "available_at": 28800}
        with self.assertRaisesRegex(ValueError, "parent chronology"):
            advance(s, [later_bos, later_claim], {})

    def test_same_h4_evidence_cannot_duplicate_active_scenario(self):
        s = initial("EURUSD")
        events = birth(14400)
        advance(s, events, {})
        with self.assertRaisesRegex(ValueError, "Duplicate birth"):
            advance(s, [{**events[-1], "available_at": 28800}], {})

    def test_two_future_branches_keep_the_original_zone_identity(self):
        def prefix():
            s = initial("EURUSD")
            t = 14400
            advance(s, birth(t) + birth(t, "rival", 103, 105), {})
            t = 18000
            h1, row = candle("H1", t, 104, 101, 105)
            advance(s, [h1], {"H1":row})
            return s
        a, b = prefix(), prefix()
        before = canonical(a)
        self.assertEqual(canonical(b), before)
        prior = {case["zone"]["id"]: key for key, case in a["pending"].items()}
        self.assertEqual(len(set(prior.values())), 2)
        m, row = candle("M15", 18900, 106, 104, 107)
        bos = evt("M15", 18900, "STRUCTURE", "post", type="BOS", direction="UP", level=105)
        up = advance(a, [m, bos], {"M15":row})["changes"]
        m, row = candle("M15", 18900, 99, 98, 104)
        down = advance(b, [m], {"M15":row})["changes"]
        self.assertEqual({d["state"] for d in up}, {"CONFIRMADO"})
        self.assertEqual({d["state"] for d in down}, {"INVALIDADO"})
        self.assertEqual({d["zone_id"]:d["case_id"] for d in up}, prior)
        self.assertEqual({d["zone_id"]:d["case_id"] for d in down}, prior)
        self.assertEqual(canonical(prefix()), before)
