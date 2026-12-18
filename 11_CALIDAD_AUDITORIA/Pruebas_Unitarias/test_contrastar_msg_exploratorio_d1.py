import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from contrastar_msg_exploratorio_d1 import ABSTAIN, case_observation, decision, geom, origin_after_pause
from grafo_estructural_msg import lifecycle
from evidencia_cruce_hsi import CONTINUOUS, O, T


def state(lane,validity,side,price=100,origin=432000):
    return {"origin":origin,"price":price,"payload":{"validity":validity,"point":{"side":side},
            "scope":"EXTERNAL_CANDIDATE" if lane=="outer" else "INTERNAL_CANDIDATE"}}


class CompareD1DevelopmentTests(unittest.TestCase):
    def test_reopening_origin_is_not_confirmation(self):
        for side in ("UP","DOWN"):
            with self.subTest(side=side):
                bar={O:40,T:50}
                self.assertFalse(origin_after_pause(20,{"origin":10,"known":30,"side":side},bar))
                self.assertTrue(origin_after_pause(20,{"origin":20,"known":30,"side":side},bar))
                self.assertFalse(origin_after_pause(20,{"origin":30,"known":45,"side":side},bar))
                self.assertFalse(origin_after_pause(None,{"origin":20,"known":30,"side":side},bar))

    def test_lifecycle_without_bos_and_after_invalidation(self):
        for side in ("UP","DOWN"):
            with self.subTest(side=side):
                point={"id":side}
                active,_=lifecycle(None,"BOS",point,10,"EXTERNAL_CANDIDATE")
                suspended,_=lifecycle(active,"GAP",None,20,"UNKNOWN")
                self.assertEqual(lifecycle(suspended,"BOS",point,30,"EXTERNAL_CANDIDATE"),(suspended,[]))
                restored,acts=lifecycle(suspended,"BOS",point,40,"EXTERNAL_CANDIDATE",evidence_fresh=True)
                self.assertEqual([a[0] for a in acts],["RESUMED"])
                invalid,_=lifecycle(restored,"CHOCH",point,50,"EXTERNAL_CANDIDATE")
                _,acts=lifecycle(invalid,"BOS",point,60,"EXTERNAL_CANDIDATE",evidence_fresh=True)
                self.assertEqual([a[0] for a in acts],["ACQUIRED"])

    def test_observer_abstains_on_suspended_wrong_side_and_gap(self):
        st={"outer":{1:"BULLISH"},"inner":{1:"BEARISH"}}
        ctx={"outer":state("outer","SUSPENDED","DOWN"),"inner":state("inner","ACTIVE","DOWN")}
        result=decision(st,ctx,1,True)
        self.assertEqual(result["outer"]["claimed"],"BULLISH")
        self.assertEqual(result["outer"]["eligible"],ABSTAIN)
        self.assertEqual(result["inner"]["eligible"],ABSTAIN)
        ctx={"outer":state("outer","ACTIVE","DOWN"),"inner":state("inner","ACTIVE","UP")}
        self.assertEqual(decision(st,ctx,1,True)["inner"]["eligible"],"BEARISH")
        self.assertIsNone(decision(st,ctx,1,False)["outer"]["protection"])

    def test_same_price_different_origin_is_not_a_level_match(self):
        day=86400
        bars=[{O:8*day,T:9*day,"open":99,"close":99,"low":98,"high":99.5},
              {O:9*day,T:10*day,"open":99,"close":101,"low":98.5,"high":101.5}]
        lvl={"side":"UP","price":100,"origin":4*day,"known_at":6*day}
        cross={"kind":"BOS","lane":"outer","references":{"target":"t"},
               "payload":{"scope":"EXTERNAL_CANDIDATE"}}
        old={"outer":{"eligible":"BULLISH","protection":geom(3*day,"DOWN",98)},
             "inner":{"eligible":ABSTAIN,"protection":None}}
        new={"outer":{"eligible":"BULLISH","protection":geom(5*day,"DOWN",98)},
             "inner":{"eligible":ABSTAIN,"protection":None}}
        target={"origin":5*day,"price":100,"payload":{"side":"UP"},"available_at":6*day}
        c={"ohlc":bars,"level_under_review":lvl}
        self.assertEqual(case_observation(c,CONTINUOUS,old,new,[cross],{"t":target})[:2],
                         (ABSTAIN,"STRUCTURE_EVENT_DIFFERENT_TARGET"))
        self.assertEqual(case_observation(c,CONTINUOUS,old,new,[],{})[:2],
                         (ABSTAIN,"NO_STRUCTURAL_EVENT_AT_CLOSE"))
        target["origin"]=4*day
        self.assertEqual(case_observation(c,CONTINUOUS,old,new,[cross],{"t":target})[0],"RUPTURA_EXTERNA")
        target["price"]=100.000000001
        self.assertEqual(case_observation(c,CONTINUOUS,old,new,[cross],{"t":target})[:2],
                         (ABSTAIN,"STRUCTURE_EVENT_DIFFERENT_TARGET"))
        target["price"]=100
        missing={**old,"outer":{"eligible":ABSTAIN,"protection":None}}
        self.assertEqual(case_observation(c,CONTINUOUS,missing,new,[cross],{"t":target})[:2],
                         (ABSTAIN,"TARGET_MATCH_BUT_NO_ACTIVE_SCOPE"))
        target["available_at"]=10*day
        with self.assertRaises(ValueError):
            case_observation(c,CONTINUOUS,old,new,[cross],{"t":target})
