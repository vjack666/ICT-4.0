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
