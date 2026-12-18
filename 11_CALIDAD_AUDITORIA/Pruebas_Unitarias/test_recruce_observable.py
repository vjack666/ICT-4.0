import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from recruce_observable import describe, level_id, RECROSS, JUMP, UNKNOWN, EXPECTED


def bar(o,h,l,c):
    return {"open_broker_epoch":10,"closed_by_broker_epoch":20,"open":o,"high":h,"low":l,"close":c}


class ReopenObservationTest(unittest.TestCase):
    def test_up_down_and_touch_not_recross(self):
        self.assertEqual(describe(bar(11,13,9,12),10,"UP",{"known":8,"close":9},8,EXPECTED),RECROSS)
        self.assertEqual(describe(bar(11,13,10,12),10,"UP",{"known":8,"close":9},8,EXPECTED),JUMP)
        self.assertEqual(describe(bar(9,11,7,8),10,"DOWN",{"known":8,"close":11},8,EXPECTED),RECROSS)

    def test_uncertain_or_wrong_order_of_known_evidence(self):
        b=bar(11,13,9,12)
        self.assertEqual(describe(b,10,"UP",{"known":8,"close":9},11,EXPECTED),UNKNOWN)
        self.assertEqual(describe(b,10,"UP",{"known":8,"close":9},8,"UNRESOLVED_GAP"),UNKNOWN)
        self.assertEqual(describe(b,10,"UP",{"known":11,"close":9},8,EXPECTED),UNKNOWN)
        self.assertEqual(describe(b,10,"UP",{"known":8,"close":11},8,EXPECTED),UNKNOWN)

    def test_closed_side_not_intrabar_wick_decides(self):
        self.assertEqual(describe(bar(11,13,9,10),10,"UP",{"known":8,"close":9},8,EXPECTED),UNKNOWN)

    def test_level_fingerprint_distinguishes_two_levels(self):
        self.assertEqual(level_id(1.01),level_id("1.010"))
        self.assertNotEqual(level_id(1.01),level_id(1.02))
