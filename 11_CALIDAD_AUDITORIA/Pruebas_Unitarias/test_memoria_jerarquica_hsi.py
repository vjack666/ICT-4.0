import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from memoria_jerarquica_hsi import advance, as_of, corridor, run, FRAMES
from evidencia_cruce_hsi import CONTINUOUS, UNRESOLVED, O, T


def level(side, price, origin=100, known=300):
    return {"id":f"{side}:{origin}:{price}","side":side,"level":price,
            "origin":origin,"known":known}


def bar(op, close, start=900):
    return {O:start,T:start+900,"open":op,"close":close,"high":max(op,close)+1,"low":min(op,close)-1}


class HsiNestedState(unittest.TestCase):
    def test_parent_corridor_cannot_use_a_future_cap(self):
        external={"bias":"BULLISH","parent":{"id":"main","known":500},
                  "anchor":level("DOWN",90),"cap":level("UP",115,600,1000)}
        self.assertIsNone(corridor(external,900))
        self.assertEqual(corridor(external,1000),(90,115))

    def test_warning_does_not_flip_principal_or_confirm_reversal(self):
        for direction in ("UP","DOWN"):
            mirror=direction=="DOWN"
            v=lambda x:200-x if mirror else x
            flip=lambda s:({"UP":"DOWN","DOWN":"UP"}[s] if mirror else s)
            anchor=level(flip("DOWN"),v(98))
            initial={"direction":direction,"anchor":anchor,"warning":None}
            before=bar(v(101),v(101),0); now=bar(v(101),v(97))
            points={"UP":[level("UP",109)],"DOWN":[level("DOWN",96)]}
            state,marker=advance(initial,points,before,now,(85,115),CONTINUOUS,900)
            self.assertIsNone(state["direction"])
            self.assertEqual(state["warning"],[flip("DOWN"),1800])
            self.assertEqual(marker,("CHOCH",anchor))
            self.assertEqual(initial["direction"],direction)
            self.assertEqual(initial["anchor"],anchor)

    def test_fresh_pair_required_after_warning(self):
        initial={"direction":None,"anchor":None,"warning":["DOWN",1800]}
        prev=bar(103,101,2700); current=bar(101,96,3600)
        old={"UP":[level("UP",106,900,2700)],"DOWN":[level("DOWN",99,1800,2700)]}
        fresh={**old,"UP":[level("UP",106,1800,2700)]}
        self.assertEqual(advance(initial,old,prev,current,(85,115),CONTINUOUS,900),
                         (initial,None))
        state,marker=advance(initial,fresh,prev,current,(85,115),CONTINUOUS,900)
        self.assertEqual(state["direction"],"DOWN")
        self.assertIsNone(state["warning"])
        self.assertEqual(marker[0],"BOS")

    def test_gap_and_outer_boundary_do_not_activate_internal(self):
        anchor=level("DOWN",98)
        cur={"direction":"UP","anchor":anchor,"warning":None}
        before=bar(101,101,0); now=bar(101,97)
        pts={"UP":[level("UP",109)],"DOWN":[level("DOWN",96)]}
        self.assertEqual(advance(cur,pts,before,now,(90,115),UNRESOLVED,900),(cur,None))
        self.assertEqual(advance(cur,pts,before,now,(97,115),CONTINUOUS,900),(cur,None))

    def test_as_of_ignores_later_events(self):
        first={"known":7,"state":{"bias":"UP"}}
        other={"known":12,"state":{"bias":"TRANSITION"}}
        self.assertEqual(as_of([first,other],10),as_of([first],10))
        self.assertIsNone(as_of([first,other],6))
        self.assertEqual(as_of([first,other],12),other["state"])

    def test_two_directions_in_same_frame_including_daily(self):
        for frame,step in FRAMES.items():
            with self.subTest(frame=frame):
                rows=[]
                for i,c in enumerate((107,107,103,99)):
                    b=bar(107 if i<3 else 103,c,i*step)
                    rows.append({**b,T:(i+1)*step})
                outer={"bias":"BULLISH","parent":{"id":"main","known":step},
                        "anchor":level("DOWN",90,0,step),"cap":level("UP",120,step,2*step),
                        "last_choch":None,"boundary":CONTINUOUS}
                snaps={b[T]:outer for b in rows}
                pivots=[level("UP",112,step,2*step),level("DOWN",105,step,2*step),
                        level("UP",108,2*step,3*step),level("DOWN",101,2*step,3*step)]
                with patch("memoria_jerarquica_hsi.micro_pivots", return_value=pivots):
                    events,_=run(rows,snaps,step,0.005,frame)
                s=as_of(events,4*step)
                self.assertEqual(s["principal"]["bias"],"BULLISH")
                self.assertEqual(s["principal"]["anchor"]["level"],90)
                self.assertEqual(s["internal"]["direction"],"DOWN")
                self.assertEqual(s["internal"]["parent_id"],"main")
                self.assertEqual(events[-1]["marker"]["parent_known"],step)
                self.assertIsNone(as_of(events,3*step)["internal"]["direction"])


class H4HierarchyControls(unittest.TestCase):
    @staticmethod
    def stream(mirror=False, gap=0):
        step=14400
        change=lambda p: 220-p if mirror else p
        closes=[110]*13+[121,119,99,104]
        pivots={1:("DOWN",100,0),3:("UP",120,2),5:("DOWN",105,4),
                7:("UP",115,6),9:("DOWN",106,8),11:("UP",111,10)}
        events=[]
        for i,last in enumerate(closes):
            op=i*step+(gap if i>=13 else 0); t=op+step
            p=change(last)
            events.append(dict(id=f"bar{i}",kind="CANDLE",origin=op,available_at=t,at=t,price=p,
                               object_id=f"bar{i}",lane="data",references={},
                               payload={O:op,T:t,"open":p,"close":p,"high":p+1,"low":p-1}))
            if i in pivots:
                side,price,j=pivots[i]
                if mirror:side={"UP":"DOWN","DOWN":"UP"}[side]
                events.append(dict(id=f"p{i}",kind="FRACTAL_CONFIRMED",origin=j*step,available_at=t,at=t,
                                   price=change(price),object_id=f"o{i}",lane="data",references={},payload={"side":side}))
        return events

    def test_history_nested_scope_expansion_invalidation_and_symmetry(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        bycase=[]
        for mirror in (False,True):
            events=self.stream(mirror)
            out=hierarchy_h4(events)
            tags=[e["payload"]["classification"] for e in out]
            self.assertIn("EXTERNAL_REFERENCE",tags)
            self.assertIn("NESTED_INTERNAL",tags)
            self.assertIn("RETRACEMENT",tags)
            self.assertIn("EXPANSION",tags)
            self.assertIn("INVALIDATED",tags)
            self.assertGreaterEqual(max(e["payload"].get("depth",0) for e in out),2)
            self.assertTrue(all(e["payload"]["authority"] is False for e in out))
            for cut in [x["at"] for x in events if x["kind"]=="CANDLE"]:
                self.assertEqual(hierarchy_h4([e for e in events if e["at"]<=cut]),
                                 [e for e in out if e["at"]<=cut])
            resolve=Resolver()
            self.assertFalse(any(resolve.project(e)[2] for e in sorted(events+out,key=lambda x:x["at"])))
            bycase.append(tags)
        self.assertEqual(*bycase)

    def test_reopening_does_not_promote_and_exact_large_gap_resets(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        for gap,expected in ((96*3600,"GAP_NOT_EXPANSION"),(96*3600+1,"DISCONTINUITY")):
            out=hierarchy_h4(self.stream(gap=gap))
            kinds=[x["payload"]["classification"] for x in out]
            self.assertIn(expected,kinds)
            self.assertNotIn("EXPANSION",kinds)
            self.assertFalse(any(x["payload"]["authority"] for x in out))

    def test_projector_rejects_manipulated_origin_and_late_parent(self):
        from copy import deepcopy
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events=self.stream(mirror)
            hierarchy=hierarchy_h4(events)
            child=next(e for e in hierarchy if e["payload"]["classification"]=="NESTED_INTERNAL")
            start_id=child["references"]["hierarchy_start"]
            parent=next(e for e in hierarchy if e["id"]==child["references"]["hierarchy_parent"])
            for alteration,expected in (
                ("nominal",None),
                ("child_origin","HIERARCHY_LEG_MISMATCHED_PIVOTS"),
                ("late_parent","HIERARCHY_PARENT_NOT_KNOWN_AT_LEG_ORIGIN"),
            ):
                with self.subTest(mirror=mirror,alteration=alteration):
                    stream=deepcopy(sorted(events+hierarchy,key=lambda e:e["at"]))
                    resolve=Resolver()
                    for event in stream:
                        if alteration=="child_origin" and event["id"]==child["id"]:
                            event["origin"]=parent["at"]-1
                        elif alteration=="late_parent" and event["id"]==start_id:
                            event["origin"]=parent["at"]-1
                        _,edges,unresolved,_,_=resolve.project(event)
                        if event["id"]==child["id"]:
                            self.assertEqual(
                                [u["reason"] for u in unresolved if u["relation"]=="hierarchy_parent"],
                                [expected] if expected else [],
                            )
                            self.assertEqual(any(e["relation"]=="hierarchy_parent" for e in edges),expected is None)
                            break
