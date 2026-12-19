import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO"/"Experimentos"))
from auditar_veredicto_d1 import O,T,check_case,closing_breaks,day,pivot_refs,unique


class PreviouslyBlindD1ReviewTest(unittest.TestCase):
    def setUp(self):
        start=1325376000
        self.bars=[{O:start+i*86400,T:start+(i+1)*86400,"open":x+.2,"close":x+.1,"high":x+1,"low":x}
                   for i,x in enumerate([10,9,8,6,8,9,10,9])]

    def test_right_three_bars_are_not_available_on_origin(self):
        b=self.bars[3]
        refs=pivot_refs(self.bars,"L",day(b[O]),6.)
        self.assertEqual(refs[0]["confirmation"],self.bars[6][T])
        point={"confirmed_by_broker_epoch":b[O],"date_broker_axis":day(b[O]),"price":6}
        case={"decision_cut":self.bars[-1][T],"direction":"ALCISTA","phase":"CONTINUACION",
              "authority_change":"PROMUEVE","known_protection":point,
              "evidence":f"Swings H {day(self.bars[1][O])}@10 → {day(self.bars[4][O])}@9; L {day(b[O])}@6 → {day(b[O])}@6."}
        audit=check_case(case,{"candles":self.bars,"cut":self.bars[-1][T]})
        self.assertIn("PROTECTION_STAMP_BEFORE_SWING_CONFIRMATION",audit["flags"])

    def test_same_close_as_confirmation_does_not_backdate_a_break(self):
        a,b=self.bars[5:7]
        self.assertEqual(closing_breaks([a,b],"H",10,b[T]),[])
        self.assertEqual(closing_breaks([a,b],"H",10,a[T])[0]["cut"],b[T])

    def test_duplicate_case_alias_is_rejected(self):
        with self.assertRaises(ValueError):
            unique([("F-00000001",{}),("F-00000001",{})])
