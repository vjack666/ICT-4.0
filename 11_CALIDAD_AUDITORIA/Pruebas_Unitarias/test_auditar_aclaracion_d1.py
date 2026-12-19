import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO"/"Experimentos"))
from auditar_aclaracion_d1 import O, hit_geometry, quoted_equal


class ClarificationEvidenceTest(unittest.TestCase):
    def test_narrative_rounding_does_not_set_the_threshold(self):
        self.assertTrue(quoted_equal(1.17167,"1.1717"))
        self.assertTrue(quoted_equal(1.20338,"1.2034"))
        self.assertFalse(quoted_equal(1.17158,"1.1717"))

    def test_low_and_high_opening_jump_are_not_body_cross(self):
        cases=[("L", {"close":1.3}, {O:2,"open":1.1,"close":1.0}),
               ("H", {"close":1.1}, {O:2,"open":1.3,"close":1.4})]
        for side,previous,bar in cases:
            self.assertEqual(hit_geometry(previous,bar,side,1.2,1),"OPENING_JUMP_BEYOND")
            bar["open"]=previous["close"]
            self.assertEqual(hit_geometry(previous,bar,side,1.2,1),"BODY_CROSS")
            self.assertEqual(hit_geometry(previous,bar,side,1.2,3),"TARGET_NOT_KNOWN_AT_OPEN")
