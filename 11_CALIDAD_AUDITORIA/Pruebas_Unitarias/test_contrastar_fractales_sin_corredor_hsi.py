import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from contrastar_fractales_sin_corredor_hsi import extract,lane,parent_link,STEP,O,T


def bars(vals):
    t=1736121600
    return [{O:t+i*STEP,T:t+(i+1)*STEP,"open":x,"high":x+1,"low":x-1,"close":x}
            for i,x in enumerate(vals)]


def level(key,side,price,origin,known):
    return {"id":key,"side":side,"level":price,"known":known,"origin":origin}


class IndependentFractals(unittest.TestCase):
    def test_fixed_right_confirmation_and_unknown_gap(self):
        rows=bars([8,9,14,10,9,8])
        a,_,_=extract(rows[:4],"fixed",True,.04)
        b,_,_=extract(rows[:5],"fixed",True,.04)
        self.assertFalse(any(x["origin"]==rows[2][O] for x in a))
        p=next(x for x in b if x["origin"]==rows[2][O] and x["side"]=="UP")
        self.assertEqual(p["known"],rows[4][T])
        late=[dict(b) for b in rows]
        for c in late[3:]:
            c[O]+=8*STEP;c[T]+=8*STEP
        p,_,_=extract(late,"fixed",True,.04)
        self.assertFalse(any(x["origin"]==rows[2][O] for x in p))

    def test_internal_detects_without_outer_and_link_cannot_look_ahead(self):
        rows=bars([100,104,106,108,113])
        rows[-1]["open"]=108;rows[-1]["low"]=107
        _,seg,labels=extract(rows,"fixed",True,.04)
        opened=rows[-1][O]
        a=rows[0][O]
        pivots=[level("u0","UP",105,a,rows[1][T]),level("d0","DOWN",99,a,rows[1][T]),
                level("u1","UP",110,rows[1][O],opened),level("d1","DOWN",103,rows[2][O],opened)]
        result=lane(rows,pivots,seg,labels)
        self.assertEqual(result[-1]["mark"]["kind"],"BOS")
        self.assertEqual(result[-1]["bias"],"BULLISH")
        self.assertIsNone(parent_link({"anchor":None},result[-1]["mark"],rows[-1]))
        parent={"anchor":level("a","DOWN",90,a,opened),
                "cap":level("h","UP",120,a,opened),"birth":opened}
        self.assertEqual(parent_link(parent,result[-1]["mark"],rows[-1])["known"],opened)
        self.assertIsNone(parent_link({**parent,"birth":rows[-1][T]},result[-1]["mark"],rows[-1]))
        self.assertIsNone(parent_link({**parent,"cap":level("h","UP",112,a,opened)},result[-1]["mark"],rows[-1]))
        self.assertEqual(lane(rows,pivots,seg,labels),result)
