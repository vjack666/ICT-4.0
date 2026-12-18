"""Causality and comparability for the isolated four-variant lab."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

LAB=Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"
sys.path.insert(0,str(LAB))
import pivote_por_movimiento
from bos_observacion import structure
from estructura_activa import confirmed_structure
from fractal_estructural import O,T,PO,PT,DAY,boundary,detect,displacement,run_frame
from estructura_reapertura_lab import confirmed_structure_reopen


def fixture(skip=()):
    base=int(datetime(2025,1,6,tzinfo=timezone.utc).timestamp())
    return [{O:base+i*DAY,T:base+(i+1)*DAY,"open":v,"low":v-.001,
             "high":v+.001,"close":v}
            for i,v in enumerate((1.,1.02,1.03,1.02,1.01,1.02,1.04,1.03,1.02,1.05,
                                 1.04,1.025,1.069,1.05,1.03,1.01)) if i not in skip]


class FractalStructuralTests(unittest.TestCase):
    def test_a_uses_existing_detector_exactly(self):
        rows=fixture()
        p,b,*_=detect(rows,DAY,.01,"A")
        self.assertEqual(p,structure(rows,DAY)["pivots"])
        self.assertEqual(b,confirmed_structure(rows,DAY,p))

    def test_weekend_hypothesis_and_weekday_missing_are_separate(self):
        rows=fixture((5,6))
        self.assertEqual(boundary(rows[4],rows[5],DAY),"EXPECTED_WEEKEND_UNVERIFIED")
        new=fixture((2,))
        self.assertEqual(boundary(new[1],new[2],DAY),"UNRESOLVED_GAP")
        _,_,a,_=detect(rows,DAY,.01,"A")
        _,_,b,_=detect(rows,DAY,.01,"B")
        self.assertNotEqual(a[rows[4][O]],a[rows[5][O]])
        self.assertEqual(b[rows[4][O]],b[rows[5][O]])

    def test_c_matches_reused_displacement_when_continuous(self):
        rows=fixture()
        self.assertEqual(displacement(rows,DAY,.01),
                         pivote_por_movimiento.directional_pivots(rows,DAY,.01))
        self.assertTrue(displacement(rows,DAY,.01))

    def test_every_synthetic_prefix_including_edges_and_states(self):
        rows=fixture((5,6,12))
        for m in ("A","B","C","D","C2"):
            nodes=[]
            def emitter(ref,method,frame,kind,t,data,links):
                for rel,parent in links:
                    self.assertIn(parent,{n[0] for n in nodes})
                nodes.append((ref,t,kind,data,links))
            run_frame(rows,DAY,.01,m,"D1",rows[0][T],emitter)
            total=nodes[:]
            for i,row in enumerate(rows):
                nodes.clear()
                run_frame(rows[:i+1],DAY,.01,m,"D1",rows[0][T],emitter)
                self.assertEqual(nodes,[x for x in total if x[1]<=row[T]])
                self.assertTrue(all(not n[3]["entry_authorized"] for n in nodes if n[2]=="BIAS"))

def reopen_fixture(opened, close=None):
    prices = [(1,1),(1,1),(1,1),(1,1),(1.15,1.19),
              (opened,opened if close is None else close),(1.24,1.17),(1.17,1.22)]
    rows = [{O:i, T:i+1, "open":o, "close":c} for i,(o,c) in enumerate(prices)]
    pivots = [{"direction":side,"level":level,PO:i,PT:i+1}
              for i,(side,level) in enumerate((("UP",1.1),("DOWN",0.9),("UP",1.2),("DOWN",1.0)))]
    return rows,pivots


class ReopeningTests(unittest.TestCase):
    def test_opening_beyond_is_gap_but_level_can_break_later(self):
        rows,pivots=reopen_fixture(1.23,1.24)
        old=confirmed_structure(rows,1,pivots)
        self.assertEqual([(e[0],e[1]) for e in old],[(6,"BOS")])
        events=confirmed_structure_reopen(rows,1,pivots,{5})
        self.assertEqual([(e[0],e[1]) for e in events],[(6,"REOPEN_JUMP"),(8,"BOS")])

    def test_cross_after_open_keeps_closed_bos(self):
        for opened in (1.18,1.2):
            rows,pivots=reopen_fixture(opened,1.23)
            self.assertEqual(confirmed_structure_reopen(rows,1,pivots,{5}),
                             confirmed_structure(rows,1,pivots))

    def test_gap_break_of_protected_level_does_not_become_choch(self):
        rows,pivots=reopen_fixture(1.18,1.23)
        rows[6].update(open=0.99,close=0.98)
        self.assertEqual(confirmed_structure(rows,1,pivots)[1][1],"CHoCH")
        events=confirmed_structure_reopen(rows,1,pivots,{6})
        self.assertEqual([(e[0],e[1],e[3]) for e in events],
                         [(6,"BOS","CONTINUACION"),(7,"REOPEN_JUMP","PROTECTED_REOPEN")])

    def test_no_reopen_is_exactly_the_original_state_machine(self):
        rows,pivots=reopen_fixture(1.23,1.24)
        self.assertEqual(confirmed_structure_reopen(rows,1,pivots,set()),
                         confirmed_structure(rows,1,pivots))

    def test_diagnostic_trace_does_not_change_the_detector(self):
        from rastrear_c2 import trace
        rows,pivots=reopen_fixture(1.23,1.24)
        target={"id":"opaque","side":"UP","level":1.2}
        opens={r[O]:r[O]+100 for r in rows}
        closes={r[T]:r[T]+100 for r in rows}
        for reopens in (set(),{5}):
            result, detail=trace(rows,1,pivots,reopens,closes,opens,{106:[target]})
            self.assertEqual(result,confirmed_structure_reopen(rows,1,pivots,reopens))
            self.assertEqual(detail["opaque"]["tested_side"],
                             {"opens_at":102,"side":"UP","matches_reviewed_level":True})

    def test_c3_needs_a_new_real_close_through_after_raw_cross(self):
        from estructura_consumo_lab import confirmed_structure_consumption
        rows=[{O:i,T:i+1,"open":o,"close":c} for i,(o,c) in enumerate(
            [(1.,1.)]*4+[(1.15,1.23),(1.23,1.15),(1.15,1.24)])]
        pivots=[{"direction":side,"level":level,PO:i,PT:i+1} for side,level,i in
            (("UP",1.1,0),("DOWN",.9,1),("UP",1.2,2),("DOWN",.8,3),("DOWN",.95,5))]
        self.assertEqual(confirmed_structure_reopen(rows,1,pivots,set()),[])
        result=confirmed_structure_consumption(rows,1,pivots,set())
        self.assertEqual([(x[0],x[1]) for x in result],[(7,"BOS")])
        self.assertEqual(confirmed_structure_consumption(rows[:6],1,pivots,set()),[])

    def test_c3_does_not_turn_an_opening_jump_into_a_bos(self):
        from estructura_consumo_lab import confirmed_structure_consumption
        rows,pivots=reopen_fixture(1.23,1.24)
        result=confirmed_structure_consumption(rows,1,pivots,{5})
        self.assertEqual([(e[0],e[1]) for e in result],[(6,"REOPEN_JUMP"),(8,"BOS")])
