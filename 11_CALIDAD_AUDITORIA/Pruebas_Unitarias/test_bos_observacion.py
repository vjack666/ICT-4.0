from copy import deepcopy
import unittest

from bos_observacion import structure
from choch_observacion import observe


SERIES = [(9,7,8),(12,8,10),(10,6,9),(13,8,11),(11,7,10),(12,8,11),
          (14,9,13.5),(14,10,13.7),(13.9,8.5,11.8),(14.2,9,13.8)]


def rows(values=SERIES, gap=False):
    def ts(i):
        return 900*(i+1+(2 if gap and i>=6 else 0))
    return [dict(open_broker_epoch=ts(i),closed_by_broker_epoch=ts(i+1),
                 high=h,low=l,close=c,open=c) for i,(h,l,c) in enumerate(values)]


class BOSObservacion(unittest.TestCase):
    def test_bos_requires_structure_and_closed_cross(self):
        data=rows()
        result=structure(data,900,window=1)
        actual=[b for b in result["breaks"] if b["kind"]=="BOS_OBSERVED"]
        self.assertTrue(actual)
        first=actual[0]
        self.assertEqual(first["direction"],"UP")
        self.assertEqual(first["pivot"]["level"],13)
        self.assertEqual(first["break_open_broker_epoch"],data[6]["open_broker_epoch"])
        self.assertLessEqual(first["pivot"]["confirmed_closed_by_broker_epoch"],first["break_open_broker_epoch"])
        self.assertFalse(first["entry_authorized"])

    def test_no_pivot_or_break_from_future_bars(self):
        data=rows()
        previous=structure(data[:6],900,window=1)
        self.assertFalse(any(b["kind"]=="BOS_OBSERVED" for b in previous["breaks"]))
        complete=structure(data,900,window=1)
        for n in range(3,len(data)+1):
            current=structure(data[:n],900,window=1)
            end=data[n-1]["closed_by_broker_epoch"]
            self.assertEqual(current["pivots"],[p for p in complete["pivots"] if p["confirmed_closed_by_broker_epoch"]<=end])
            self.assertEqual(current["breaks"],[b for b in complete["breaks"] if b["break_closed_by_broker_epoch"]<=end])

    def test_wick_or_equal_close_does_not_break(self):
        for cl in (12.9,13.0):
            data=deepcopy(rows()[:7])
            data[-1]["close"]=cl
            self.assertFalse(any(b["kind"]=="BOS_OBSERVED" for b in structure(data,900,window=1)["breaks"]))

    def test_same_confirmed_pivot_is_not_counted_again(self):
        actual=structure(rows(),900,window=1)["breaks"]
        ids=[(b["direction"],b["pivot"]["pivot_open_broker_epoch"]) for b in actual]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(sum(b["pivot"]["level"]==13 and b["direction"]=="UP" for b in actual),1)

    def test_gap_is_not_a_bos(self):
        data=rows(gap=True)
        at_gap=[b for b in structure(data,900,window=1)["breaks"] if b["break_open_broker_epoch"]==data[6]["open_broker_epoch"]]
        self.assertTrue(at_gap)
        self.assertTrue(all(b["kind"]=="GAP_CROSS_NOT_BOS" for b in at_gap))

    def test_unestablished_structure_is_not_bos(self):
        vals=[(9,7,8),(12,8,10),(10,6,9),(14,8,13)]
        hits=structure(rows(vals),900,window=1)["breaks"]
        self.assertTrue(hits)
        self.assertEqual(hits[-1]["kind"],"STRUCTURE_BREAK_UNCLASSIFIED")

    def test_choch_stays_anchored_and_requires_close(self):
        # BOS above 13; the confirmed low it protects is 7.
        data = rows(SERIES[:8] + [(14,6.5,7), (11,6,6.9), (9,6,7.5), (9,5,6)])
        result = observe(data,900,structure(data,900,window=1))
        self.assertEqual(len(result),1)
        turn = result[0]
        self.assertEqual((turn["direction"],turn["pivot"]["level"],turn["close"]),("DOWN",7,6.9))
        self.assertEqual(turn["break_open_broker_epoch"],data[9]["open_broker_epoch"])
        self.assertEqual(turn["prior_bos_open_broker_epoch"],data[6]["open_broker_epoch"])
        self.assertFalse(turn["entry_authorized"])
        for n in range(3,len(data)+1):
            part = data[:n]
            actual = observe(part,900,structure(part,900,window=1))
            self.assertEqual(actual,[v for v in result if v["break_open_broker_epoch"]<=part[-1]["open_broker_epoch"]])

    def test_choch_gap_is_not_a_turn(self):
        data = rows(SERIES[:8] + [(14,6.5,7), (11,6,6.9)])
        for bar in data[9:]:
            bar["open_broker_epoch"] += 1800
            bar["closed_by_broker_epoch"] += 1800
        self.assertEqual(observe(data,900,structure(data,900,window=1)),[])

    def test_choch_up_is_symmetric(self):
        values = SERIES[:8] + [(14,6.5,7), (11,6,6.9)]
        folded = [(30-l,30-h,30-c) for h,l,c in values]
        data = rows(folded)
        first, = observe(data,900,structure(data,900,window=1))
        self.assertEqual((first["direction"],first["pivot"]["level"]),("UP",23))

    def test_bearish_is_symmetric(self):
        folded=[(30-l,30-h,30-c) for h,l,c in SERIES]
        result=structure(rows(folded),900,window=1)
        self.assertTrue(any(b["direction"]=="DOWN" and b["kind"]=="BOS_OBSERVED" for b in result["breaks"]))
