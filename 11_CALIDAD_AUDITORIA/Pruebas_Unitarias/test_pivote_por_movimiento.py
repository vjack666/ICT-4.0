import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from pivote_por_movimiento import directional_pivots


def bars(values):
    return [dict(high=h,low=l,close=c,open_broker_epoch=60*i,closed_by_broker_epoch=60*(i+1))
            for i,(h,l,c) in enumerate(values,start=1)]


class EventPivot(unittest.TestCase):
    def test_one_or_many_bars_and_closed_reversal_only(self):
        rows=bars([(101,99,100),(104,101,103),(104,100,103.8),(104,101,102),
                   (100,98,99),(101,99,100)])
        threshold=math.log(1.01)
        events=directional_pivots(rows,60,threshold)
        self.assertEqual([(x["direction"],x["level"]) for x in events],[("DOWN",99),("UP",104),("DOWN",98)])
        self.assertEqual([x["confirmed_closed_by_broker_epoch"]-x["pivot_open_broker_epoch"]-60 for x in events],
                         [60,120,60])
        for n in range(1,len(rows)+1):
            self.assertEqual(directional_pivots(rows[:n],60,threshold),
                             [x for x in events if x["confirmed_closed_by_broker_epoch"]<=rows[n-1]["closed_by_broker_epoch"]])

    def test_new_high_and_reversal_in_same_bar_are_not_guessed(self):
        rows=bars([(101,99,100),(104,101,103),(106,99,100)])
        events=directional_pivots(rows,60,math.log(1.01))
        self.assertEqual([x["direction"] for x in events],["DOWN"])
