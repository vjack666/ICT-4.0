from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from comparar_estructura_secciones import make_scene, unified
from exportar_pelicula import demo


def point(d, price, pivot, known):
    return dict(direction=d,level=price,pivot_open_broker_epoch=pivot,confirmed_closed_by_broker_epoch=known)


def bars(prices, stamps=None):
    if stamps is None:
        stamps=[i*900 for i in range(len(prices))]
    return [dict(open_broker_epoch=t,closed_by_broker_epoch=t+900,
                 open=c,high=c+1,low=c-1,close=c) for t,c in zip(stamps,prices)]


class StructureSections(unittest.TestCase):
    def test_bos_then_choch_one_event_even_on_two_crossings(self):
        rows=bars([10,10,10,10,13,11,7,7])
        pivots=[point("UP",11,0,900),point("DOWN",6,900,1800),point("UP",12,1800,2700),
                point("DOWN",8,2700,3600),point("DOWN",9,3600,4500)]
        events,audit=unified(rows,900,pivots)
        self.assertEqual([(x[0],x[1],x[2]["level"]) for x in events],[(4500,"BOS",12),(6300,"CHoCH",8)])
        self.assertEqual(len(audit[-1][2]),2)
        for i in range(1,len(rows)+1):
            short,_=unified(rows[:i],900,[p for p in pivots if p["confirmed_closed_by_broker_epoch"]<=i*900])
            self.assertEqual(short,[e for e in events if e[0]<=i*900])

    def test_crossing_across_gap_is_not_promoted_to_signal(self):
        rows=bars([10,10,10,10,13,11,7],[0,900,1800,2700,3600,4500,7200])
        pivots=[point("UP",11,0,900),point("DOWN",6,900,1800),point("UP",12,1800,2700),
                point("DOWN",8,2700,3600)]
        events,audit=unified(rows,900,pivots)
        self.assertEqual([x[1] for x in events],["BOS"])
        self.assertTrue(audit[-1][1])

    def test_common_moment_and_parent_event_do_not_reveal_future(self):
        example=demo()["frames"]["M15"]
        rows=[dict(open_broker_epoch=b["time"],closed_by_broker_epoch=b["time"]+900,
                   **{k:b[k] for k in ("open","high","low","close")}) for b in example["bars"]]
        i=8
        anchor=rows[i]["closed_by_broker_epoch"]+30
        future=(rows[i+1]["closed_by_broker_epoch"],"BOS",point("UP",12,rows[1]["open_broker_epoch"],rows[2]["open_broker_epoch"]))
        variants={"A":[],"B":[],"C":[]}
        scene=make_scene(rows,variants,900,"sha",{"H1":{m:[future] for m in variants}},anchor=anchor)
        self.assertEqual(scene["focus"],i)
        self.assertIsNone(scene["variants"]["A"]["context"]["H1"][i])
        self.assertEqual(scene["variants"]["A"]["context"]["H1"][i+1],"UP")
