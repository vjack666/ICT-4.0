import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from contrastar_msg_exploratorio_d1 import ABSTAIN, case_observation, decision, geom, origin_after_pause, resumption_proof, suspended_observations, SPLIT
from contrastar_msg_exploratorio_d1 import calendar_boundary, calendar_gate, matched_controls, reciprocal_rows, compare_structural_episodes, causal_hierarchy_contrast
from grafo_estructural_msg import lifecycle
from evidencia_cruce_hsi import CONTINUOUS, REOPEN, UNRESOLVED, O, T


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

    def test_affirmative_resumption_controls_are_symmetric(self):
        d=86400
        for side in ("UP","DOWN"):
            with self.subTest(side=side):
                field="high" if side=="UP" else "low"
                safe={"high":99,"low":97} if side=="UP" else {"high":103,"low":101}
                bars=[{O:i*d,T:(i+1)*d,**safe} for i in range(3,8)]
                support={"side":side,"origin":4*d,"known":6*d}
                event={"target":{"origin":3*d,"known":5*d},
                       "protection":{"side":side,"level":100},
                       "impulse":{"post_obstacle_confirmed_pivots":[support]}}
                def reason(path):
                    return resumption_proof(3*d,event,path[-1],path)
                self.assertEqual(reason(bars),"OBSERVED_PATH_AND_NEW_SUPPORT")
                self.assertEqual(reason([bars[0],*bars[2:]]),"PATH_NOT_CONTIGUOUS_AFTER_PAUSE")
                crossed=101 if side=="UP" else 99
                self.assertEqual(reason([{**bars[0],field:crossed},*bars[1:]]),
                                 "PROTECTION_BREACHED_ON_OBSERVED_PATH")
                support["known"]=8*d
                self.assertEqual(reason(bars),"NO_FRESH_CONFIRMED_SUPPORT")
                event["target"]["origin"]=2*d
                self.assertEqual(reason(bars),"TARGET_NOT_NEW_AFTER_PAUSE")

    def test_opening_jump_cannot_invalidate_but_later_own_cross_can(self):
        d=86400
        for side,sign in (("UP",1),("DOWN",-1)):
            with self.subTest(side=side):
                def bar(i,a,c):
                    a,c=100+sign*a,100+sign*c
                    return {O:SPLIT+i*d,T:SPLIT+(i+1)*d,"open":a,"close":c,
                            "high":max(a,c)+.1,"low":min(a,c)-.1}
                bars=[bar(0,-1,-1),bar(3,1,1),bar(4,1,-1),bar(5,-1,1)]
                labels={b[T]:(REOPEN if i==1 else CONTINUOUS) for i,b in enumerate(bars)}
                p={"origin":SPLIT-3*d,"known":SPLIT-d,"level":100,"side":side,"id":"p"}
                history=[{"kind":kind,"lane":"outer","at":bars[i][T],"object_id":"p",
                          "payload":{"point":p,"validity":validity}} for i,kind,validity in
                         ((0,"ACQUIRED","ACTIVE"),(1,"SUSPENDED","SUSPENDED"),(3,"INVALIDATED","INVALIDATED"))]
                result={tuple(x["key"]):x["count"] for x in suspended_observations(history,bars,labels)}
                self.assertEqual(result[(REOPEN,"OPEN_JUMP","NOT_INVALIDATED")],1)
                self.assertEqual(result[(CONTINUOUS,"CLOSE_CROSS","INVALIDATED")],1)
                self.assertNotIn((REOPEN,"OPEN_JUMP","INVALIDATED"),result)

    def test_calendar_sensitivity_needs_causal_edges_and_intact_level(self):
        d=86400
        a={O:0,T:3*d,"close":98}
        b={O:3*d,T:4*d,"open":97,"high":99,"low":96}
        m=([d-900,3*d],[3*d,3*d+900])
        fact=calendar_boundary(a,b,REOPEN,m)
        self.assertEqual(fact["m15_slots_without_opens"],192)
        self.assertEqual(fact["evidence"],"WEEKLY_SLOT_PATTERN")
        self.assertEqual(calendar_boundary(a,b,REOPEN,(m[0],[3*d,5*d]))["evidence"],
                         "EDGE_NOT_YET_OBSERVED")
        bull={"point":{"side":"DOWN","level":95,"known":0}}
        bear={"point":{"side":"UP","level":100,"known":0}}
        gate=calendar_gate(m)
        self.assertTrue(gate("outer",bull,a,b,REOPEN))
        self.assertTrue(gate("outer",bear,a,b,REOPEN))
        self.assertTrue(gate("outer",bear,a,{**b,"high":100},REOPEN))
        self.assertTrue(gate("outer",bull,a,{**b,"low":95},REOPEN))
        self.assertFalse(gate("outer",bear,a,{**b,"high":100.001},REOPEN))
        self.assertFalse(gate("outer",bull,a,{**b,"low":94.999},REOPEN))
        self.assertFalse(gate("outer",bull,a,{**b,"open":94,"low":94},REOPEN))
        self.assertFalse(gate("outer",bear,a,{**b,"open":101,"high":101},REOPEN))
        self.assertFalse(gate("outer",bear,a,b,UNRESOLVED))
        self.assertFalse(gate("inner",bear,a,b,REOPEN))
        self.assertFalse(calendar_gate(([d-900,3*d+900],[3*d,3*d+1800]))("outer",bear,a,b,REOPEN))

    def test_matched_negative_controls_reject_both_sides_with_no_verdict(self):
        d=86400
        cards=[{"review_id":str(i),"ohlc":[{O:0,T:3*d},{O:3*d,T:4*d}]} for i in range(5)]
        controls=matched_controls(cards)
        self.assertEqual({s:sum(x["reference_level"]["side"]==s for x in controls) for s in ("UP","DOWN")},
                         {"UP":5,"DOWN":5})
        gate=calendar_gate(([d-900,3*d],[3*d,3*d+900]))
        for c in controls:
            a,b=c["ohlc"]; point=c["reference_level"]
            self.assertEqual(set(c),{"review_id","cut","source","reference_level","ohlc"})
            self.assertFalse(gate("outer",{"point":{**point,"level":point["price"]}},a,b,REOPEN))
            self.assertEqual(c["cut"],b[T])

    def test_reciprocal_price_mirror_swaps_high_and_low(self):
        b={O:1,T:2,"open":4.0,"high":8.0,"low":2.0,"close":4.0}
        inv=reciprocal_rows([b])[0]
        self.assertEqual((inv["high"],inv["low"]),(0.5,0.125))
        self.assertEqual(reciprocal_rows([inv]),[b])

    def test_episode_audit_does_not_count_repeated_cuts_as_unique_pivots(self):
        def row(grant,origin,protection,target,inner=None):
            return {"grant_id":grant,"protection":{"origin":origin,"side":"DOWN","price":protection},
                    "broken_target":{"origin":origin+1,"side":"UP","price":target},
                    "qualification":"TEST_OUTER_BOS","external_bias":"BULLISH","inner_credited":inner}
        a=row("f",11,100,120,{"origin":22,"side":"DOWN","price":"105"})
        b=row("d",22,105,130)
        c=row("d2",23,105,130)
        report=compare_structural_episodes({"fixed":{1:a,2:a,3:a,4:a,5:a},
                                            "displacement":{1:b,2:b,4:b,5:c}},[1,2,3,4,5])
        self.assertEqual(report["closes"],4)
        self.assertEqual(report["unique_pivot_pairs"],2)
        self.assertEqual(report["contiguous_grant_episodes"],3)
        self.assertEqual(report["pivot_pair_closes"],[1,3])
        self.assertIn({"key":["fixed","True"],"count":3},report["counts"]["other_matches_credited_inner"])
        self.assertIn({"key":["fixed","True"],"count":4},report["counts"]["other_inside_grant_price_span"])

    def test_only_same_break_same_level_and_time_mark_scope_conflict(self):
        bars=[{O:90,T:100,"close":110},{O:100,T:110,"close":120}]
        a={"grant_id":"a","grant_at":80,"protection":{"object_id":"p"}}
        b={"grant_id":"b","grant_at":110,"protection":{"origin":94,"side":"DOWN","price":100},
           "broken_target":{"origin":96,"side":"UP","price":115}}
        compared={"private_cuts":[{"cut":110,"fixed":a,"displacement":b}]}
        stream=[{"cap":{"known":100,"level":130},"anchor":{"known":79,"level":90}},{}]
        parent={"id":"parent","at":80,"lane":"outer","kind":"BOS","references":{"protection":"p_id"}}
        acquire={"id":"a","at":80,"lane":"outer","kind":"ACQUIRED","object_id":"p","payload":{"validity":"ACTIVE"}}
        p={"id":"p_id","object_id":"p","lane":"outer","kind":"FRACTAL_CONFIRMED","at":79}
        child_level={"id":"cl","lane":"inner","origin":94,"at":99,"price":100,"payload":{"side":"DOWN"}}
        child_target={"id":"ct","lane":"inner","origin":96,"at":100,"price":115,"payload":{"side":"UP"}}
        child={"id":"cb","at":110,"lane":"inner","kind":"BOS","payload":{"scope":"INTERNAL_CANDIDATE"},
               "references":{"protection":"cl","target":"ct","parent":"parent"}}
        grant={"id":"ci","at":110,"lane":"inner","kind":"ACQUIRED","references":{"evidence":"cb"}}
        h={"fixed":[p,parent,acquire,child_level,child_target,child,grant]}
        def categorize():
            return causal_hierarchy_contrast(compared,h,stream,bars)["private_pair_evidence"][0]["comparison"]
        self.assertEqual(categorize(),"SAME_BOS_DIFFERENT_SCOPE")
        child_target["origin"]=95  # Same price is not the same break.
        self.assertEqual(categorize(),"CONTAINMENT_ONLY")
        stream[0]["cap"]["known"]=101  # Ignore a cap not known by the opening.
        self.assertEqual(categorize(),"PATH_NOT_STRICTLY_NESTED")
        acquire["at"]=101
        self.assertEqual(categorize(),"PARENT_NOT_AVAILABLE_AT_CHILD_OPEN")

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
