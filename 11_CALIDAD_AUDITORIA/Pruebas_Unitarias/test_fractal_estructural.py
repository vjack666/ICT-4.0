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
from fractal_estructural import O,T,DAY,boundary,detect,displacement,run_frame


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
        for m in "ABCD":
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
