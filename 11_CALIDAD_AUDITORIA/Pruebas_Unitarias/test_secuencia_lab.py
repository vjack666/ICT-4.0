from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from verificar_secuencia_lab import trace


def candle(i,low,high,close):
    return dict(time=i*900,low=low,high=high,close=close)


def bos(i,side="UP"):
    return dict(at=i,kind="BOS",dir=side)


def fvg(i,side="UP"):
    return dict(at=i,kind="FVG",dir=side,low=10,high=12)


class SetupSequence(unittest.TestCase):
    def test_waits_for_separate_closed_confirmation(self):
        rows=[candle(0,12,14,13),candle(1,12,14,13),candle(2,11,14,13),candle(3,12,15,14)]
        events=[bos(1),fvg(1)]
        out=trace(rows,events,900)
        self.assertEqual([(e["at"],e["state"]) for e in out],[(1,"RUPTURA"),(1,"ZONA"),
                         (2,"RETESTEO"),(3,"CONFIRMADO_OBSERVACION")])
        self.assertFalse(any(e["entry_authorized"] for e in out))
        for k in range(1,len(rows)):
            self.assertEqual(trace(rows[:k],events,900),[e for e in out if e["at"]<k])

    def test_invalidation_takes_priority_and_gap_is_not_a_retest(self):
        seed=[candle(0,12,14,13),candle(1,12,14,13)]
        events=[bos(1),fvg(1)]
        self.assertEqual(trace(seed+[candle(2,9,13,9)],events,900)[-1]["state"],"INVALIDADO")
        self.assertEqual(trace(seed+[candle(4,11,13,12)],events,900)[-1]["state"],"SIN_EVIDENCIA")

    def test_bearish_and_unlinked_zone(self):
        rows=[candle(0,8,10,9),candle(1,8,10,9),candle(2,8,11,9),
              candle(3,8,10,9),candle(4,8,10,9)]
        self.assertEqual(trace(rows,[bos(1,"DOWN"),fvg(1,"DOWN")],900)[-1]["state"],"CONFIRMADO_OBSERVACION")
        self.assertEqual(trace(rows,[bos(1,"DOWN"),fvg(0,"DOWN"),fvg(2,"UP")],900)[-1]["state"],"SIN_CONFIRMACION")
