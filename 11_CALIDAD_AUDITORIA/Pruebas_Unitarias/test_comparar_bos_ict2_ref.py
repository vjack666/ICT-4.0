import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from comparar_bos_ict2_ref import classify_scope, reference_crossings, O, T


class BosIct2ControlTests(unittest.TestCase):
    def test_ref_waits_for_confirmation_and_then_cross(self):
        rows=[{O:i,T:i+1,"high":h,"low":0,"close":c}
              for i,(h,c) in enumerate(((9,7),(12,9),(10,8),(14,13)))]
        self.assertEqual(reference_crossings(rows[:3],1),{})
        self.assertEqual(reference_crossings(rows,1),{4:("UP",12)})

    def test_same_close_can_mark_inner_warning_or_outer_breach(self):
        anchor={"side":"DOWN","known":1,"origin":0,"level":7}
        p={"side":"DOWN","known":3,"origin":2,"level":9}
        x={"level":p,"bias_before":"BULLISH","boundary":"CONTINUOUS","previous_close":10,
           "before":{"anchor":anchor,"trend":"UP"}}
        bar={O:6,"open":10,"high":11,"low":6,"close":8}
        self.assertEqual(classify_scope(x,bar),"INTERNAL_COUNTERTREND_CANDIDATE")
        self.assertEqual(classify_scope(x,{**bar,"close":6}),"OUTER_PROTECTION_CROSSED_WITH_OTHER_PIVOT")
        self.assertEqual(classify_scope({**x,"level":anchor},{**bar,"close":6}),"PROTECTED_BREAK_WARNING")
        self.assertEqual(classify_scope({**x,"boundary":"UNRESOLVED_GAP"},bar),"UNRESOLVED_GEOMETRY")
        self.assertEqual(classify_scope({**x,"level":{**p,"known":7}},bar),"UNRESOLVED_GEOMETRY")
