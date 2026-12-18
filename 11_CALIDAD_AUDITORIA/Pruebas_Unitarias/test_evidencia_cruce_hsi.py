import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from evidencia_cruce_hsi import classify, observe, CONTINUOUS, REOPEN, UNRESOLVED, O, T


def up(hi, close, op=99, lo=98, at=900):
    return {O:at,T:at+900,"open":op,"high":hi,"low":lo,"close":close}


class HsiCandleEvidence(unittest.TestCase):
    old=up(100,99,at=0)
    p={"id":"p","side":"UP","level":100,"origin":-900,"known":900}

    def get(self,bar,boundary=CONTINUOUS,old=None,p=None):
        return classify(old or self.old,bar,p or self.p,boundary,900)

    def test_wick_touch_close_equality_and_no_interaction(self):
        self.assertEqual(self.get(up(103,100))["classification"],"WICK_CROSS")
        self.assertEqual(self.get(up(100,99))["classification"],"TOUCH")
        self.assertEqual(self.get(up(99,99))["classification"],"NO_INTERACTION")
        self.assertEqual(self.get(up(103,101))["classification"],"CLOSE_CROSS")

    def test_gap_does_not_create_close_cross_or_infer_tick_path(self):
        b=up(104,102,op=103,lo=99,at=2700)
        self.assertEqual(self.get(b)["reason"],"UNVERIFIED_GAP")
        self.assertEqual(self.get(b,UNRESOLVED)["classification"],"INSUFFICIENT")
        r=self.get(b,REOPEN)
        self.assertEqual((r["classification"],r["recross"]),("OPEN_JUMP",True))
        self.assertEqual(self.get({**b,"low":101},REOPEN)["recross"],False)
        self.assertEqual(self.get(up(104,102,at=2700),REOPEN)["classification"],"INSUFFICIENT")

    def test_multiple_levels_and_future_extension(self):
        b=up(110,105)
        other={**self.p,"id":"q","level":108}
        future={**self.p,"id":"z","known":1800}
        seen=observe(self.old,b,[other,self.p],CONTINUOUS,900)
        self.assertEqual(seen,observe(self.old,b,[future,self.p,other],CONTINUOUS,900))
        self.assertEqual([(x["level_id"],x["classification"]) for x in seen],
                         [("p","CLOSE_CROSS"),("q","WICK_CROSS")])
        f=self.get(b,p=future)
        self.assertEqual(f["reason"],"LEVEL_UNKNOWN_AT_OPEN")
        self.assertIsNone(f["level_id"])
        self.assertIsNone(f["pivot_known_at"])
        with self.assertRaises(ValueError):
            observe(self.old,b,[self.p,self.p],CONTINUOUS,900)

    def test_bearish_symmetry_and_no_repeated_break(self):
        def mirror(x):
            return {**x,"open":200-x["open"],"close":200-x["close"],
                    "high":200-x["low"],"low":200-x["high"]}
        b=up(104,102)
        self.assertEqual(self.get(mirror(b),old=mirror(self.old),p={**self.p,"side":"DOWN"})["classification"],
                         "CLOSE_CROSS")
        self.assertEqual(self.get(b,old=up(104,102,at=0))["classification"],"NO_NEW_CROSS")

    def test_observation_has_no_structure_or_order_authorization(self):
        f=self.get(up(104,102))
        self.assertFalse(f["entry_authorized"])
        for k in ("BOS","CHoCH","bias","authority"):
            self.assertNotIn(k,f)
        with self.assertRaises(ValueError):
            self.get(up(99,105))

    def test_same_candle_can_break_nearer_target_and_only_sweep_parent_cap(self):
        def invert(c):
            return {**c,"open":200-c["open"],"close":200-c["close"],
                    "high":200-c["low"],"low":200-c["high"]}
        for previous,bar,near,cap in ((self.old,up(104,101),100,103),
                                      (invert(self.old),invert(up(104,101)),100,97)):
            side="UP" if cap>near else "DOWN"
            levels=[{**self.p,"id":"target","side":side,"level":near},
                    {**self.p,"id":"cap","side":side,"level":cap}]
            seen={r["level_id"]:r for r in observe(previous,bar,levels,CONTINUOUS,900)}
            self.assertEqual(seen["target"]["classification"],"CLOSE_CROSS")
            self.assertEqual(seen["cap"]["classification"],"WICK_CROSS")
            self.assertFalse(seen["cap"]["entry_authorized"])
