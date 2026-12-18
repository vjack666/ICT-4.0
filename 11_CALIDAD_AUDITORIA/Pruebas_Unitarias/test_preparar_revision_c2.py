import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from preparar_revision_c2 import freeze, rule
from observador_c2_aislado import observe


class IndependentPriceRuleTest(unittest.TestCase):
    def case(self,side="UP",mode="CONTINUOUS"):
        return {"side":side,"level":10,"level_known":5,"continuity":mode,
                "previous":{"close":9}, "current":{"open_at":10,"open":9,"high":12,"low":8,"close":11}}

    def test_closing_cross_has_both_directions(self):
        up=self.case()
        self.assertEqual(rule(up),"CRUCE_EN_CIERRE")
        down=self.case("DOWN")
        down["previous"]["close"]=11
        down["current"].update(open=11,close=9)
        self.assertEqual(rule(down),"CRUCE_EN_CIERRE")

    def test_equal_close_and_wick_only_do_not_break(self):
        for close in (10,9):
            a=self.case()
            a["current"]["close"]=close
            self.assertEqual(rule(a),"NO_RUPTURA")

    def test_reopen_past_level_is_not_confirmed(self):
        a=self.case(mode="EXPECTED_WEEKEND_UNVERIFIED")
        a["current"].update(open=11,low=10,close=12)
        self.assertEqual(rule(a),"SALTO_SIN_RECRUCE")
        a["current"]["low"]=9
        self.assertEqual(rule(a),"SIN_EVIDENCIA")

    def test_gap_unknown_future_pivot_and_overnight_clock_not_guessed(self):
        a=self.case(mode="UNRESOLVED_GAP")
        self.assertEqual(rule(a),"SIN_EVIDENCIA")
        a=self.case()
        a["level_known"]=11
        self.assertEqual(rule(a),"SIN_EVIDENCIA")
        a=self.case()
        a["current"]["open"]=11
        self.assertEqual(rule(a),"SIN_EVIDENCIA")

    def test_freeze_repeats_identically_and_refuses_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"receipt.json"
            self.assertEqual(freeze(p,b"same"),freeze(p,b"same"))
            with self.assertRaises(ValueError):
                freeze(p,b"changed")

    def test_isolated_observer_off_does_not_open_path(self):
        self.assertEqual(observe(None,0),{"lane":"OFF","entry_authorized":False})

    def test_observer_refuses_non_development_cut_before_opening_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                observe(Path(tmp),0,True,Path(tmp))
