import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO"/"Experimentos"))
from adjudicar_episodios_d1 import LOWER, O, STOP, T, contacts, read_case


class AdjudicationContacts(unittest.TestCase):
    def test_touch_wick_close_gap_are_distinct_and_mirrored(self):
        rows=[]
        for day,values in enumerate(((12,13,11,12),(11,13,10,11),(11,13,9,11),
                                     (11,12,8,9),(9,10,8,9))):
            opened=LOWER+(day+(day==4))*86400
            rows.append({O:opened,T:opened+86400,**dict(zip(("open","high","low","close"),values))})
        flip=lambda b:{**b,"open":20-b["open"],"high":20-b["low"],"low":20-b["high"],"close":20-b["close"]}
        for sample,side in ((rows,"DOWN"),([flip(b) for b in rows],"UP")):
            result=contacts(sample,{"level":10,"side":side},LOWER)
            self.assertEqual([x["kind"] for x in result],["TOUCH","WICK_ONLY","CLOSE_BEYOND","OPEN_BEYOND"])
            self.assertFalse(result[-1]["continuous_open"])

    def test_validation_is_rejected_before_source_read(self):
        with self.assertRaises(AssertionError):
            read_case(Path("does_not_exist"),"GBPUSD",STOP)
