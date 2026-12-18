from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from exportar_pelicula import demo,lab_frame
from estructura_mitigacion import RangeTouches,confirmed_structure,mitigation
from estructura_activa import confirmed_structure as active_rules


def bars(values):
    return [dict(open_broker_epoch=i*900,closed_by_broker_epoch=(i+1)*900,
                 open=c,high=h,low=l,close=c) for i,(l,h,c) in enumerate(values)]


def pivot(side,value,at):
    return dict(direction=side,level=value,pivot_open_broker_epoch=at*900,confirmed_closed_by_broker_epoch=(at+1)*900)


class NewStructure(unittest.TestCase):
    def test_bos_warning_and_fresh_bos_confirmation_are_distinct(self):
        rows=bars([(c-1,c+1,c) for c in (10,10,10,10,13,11,7,9,5)])
        points=[pivot("UP",11,0),pivot("DOWN",6,1),pivot("UP",12,2),pivot("DOWN",8,3),
                pivot("DOWN",6,6),pivot("UP",10,7)]
        got=confirmed_structure(rows,900,points)
        self.assertEqual([(t//900,k,stage) for t,k,_,stage,_ in got],
                         [(5,"BOS","CONTINUACION"),(7,"CHoCH","AVISO_GIRO"),(9,"BOS","CONFIRMA_GIRO")])
        self.assertEqual([p["level"] for _,_,_,_,p in got if p],[8,10])
        for i in range(1,len(rows)):
            self.assertEqual(confirmed_structure(rows[:i],900,points),
                             [e for e in got if e[0]<=rows[i-1]["closed_by_broker_epoch"]])

    def test_promoted_rules_match_frozen_lab_before_and_after_gap(self):
        rows=bars([(c-1,c+1,c) for c in (10,10,10,10,13,11,7,9,5)])
        points=[pivot("UP",11,0),pivot("DOWN",6,1),pivot("UP",12,2),pivot("DOWN",8,3),
                pivot("DOWN",6,6),pivot("UP",10,7)]
        for sample in (rows, rows[:6]+rows[7:]):
            for n in range(1,len(sample)+1):
                self.assertEqual(active_rules(sample[:n],900,points),confirmed_structure(sample[:n],900,points))

    def test_stale_opposite_level_does_not_confirm_turn(self):
        rows=bars([(c-1,c+1,c) for c in (10,10,10,10,13,11,7,5,4)])
        points=[pivot("UP",11,0),pivot("DOWN",6,1),pivot("UP",12,2),pivot("DOWN",8,3),
                pivot("DOWN",6,6)]
        self.assertEqual([e[3] for e in confirmed_structure(rows,900,points)],["CONTINUACION","AVISO_GIRO"])

    def test_partial_mitigation_is_not_invalidation(self):
        r=bars([(11,13,12),(10.7,12,11.5),(10,12,11),(9,12,11),(8,11,8.5)])
        z=dict(direction="BULLISH",low=9,high=11)
        tree=RangeTouches(r)
        self.assertEqual(mitigation(tree,0,z,4),dict(touched=1,half=2,filled=3))
        gap=RangeTouches(bars([(12,13,12),(5,7,6)]))
        self.assertEqual(mitigation(gap,0,z,1),dict(touched=None,half=None,filled=None))

    def test_visual_trace_prefix_preserves_only_observed_states(self):
        rows=[dict(open_broker_epoch=b["time"],closed_by_broker_epoch=b["time"]+900,
                  **{k:b[k] for k in ("open","low","high","close")}) for b in demo()["frames"]["M15"]["bars"]]
        full=lab_frame(rows,900)["events"]
        for n in range(3,len(rows)):
            expected=[{k:(None if k in {"until","filled","touched","half"} and v is not None and v>=n else v)
                       for k,v in e.items()} for e in full if e["at"]<n]
            self.assertEqual(lab_frame(rows[:n],900)["events"],expected)
