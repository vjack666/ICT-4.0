import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from proyectar_msg_v2 import Resolver, O, demo, persist_frames, reconstruct


class MSGTypedReferences(unittest.TestCase):
    def e(self,i,k,lane,t,refs,payload,origin=1):
        return dict(id=i,kind=k,lane=lane,at=t,available_at=t,origin=origin,price=1.1,
                    object_id=(i+"-object"),references=refs,payload=payload)

    def test_candle_timestamps_resolve_and_future_and_null_separate(self):
        r=Resolver()
        r.project(self.e("c","CANDLE","data",10,{}, {O:1,"open":1,"high":2,"low":1,"close":2}))
        n,edges,bad,null,_=r.project(self.e("f","FRACTAL_CONFIRMED","inner",10,
             {"confirmation_candle":"c","origin_candle_cut":10},{"side":"UP"}))
        self.assertEqual([(x["type"],x["to"]) for x in edges],[("candle_event","c"),("candle_timestamp","c")])
        self.assertEqual(n["end_time"],1)
        n,edges,bad,null,_=r.project(self.e("b","BOS","inner",10,
            {"target":"future","parent":None,"previous_allocation":"f","unknown_field":"c"},
            {"hypotheses":{"swing_origin":"f-object"}}))
        self.assertEqual(edges[0]["type"],"structural_object")
        self.assertEqual({x["reason"] for x in bad},{"ABSENT_AT_CUTOFF","WRONG_TARGET_KIND_OR_SCOPE","RELATION_TYPE_NOT_REGISTERED"})
        self.assertEqual(null[0]["type"],"parent_structure")

    def test_simulated_restart_keeps_confirmed_break_out_of_earlier_cut(self):
        packet=demo()
        f=packet["frames"]["fixed"]
        early=[n for x in f[:3] for n in x["delta"]["nodes"]]
        self.assertFalse(any(n["kind"] in ("BOS","CHOCH","INVALIDATED") for n in early))
        late=[n for x in f for n in x["delta"]["nodes"]]
        bos=next(n for n in late if n["kind"]=="BOS")
        self.assertLess(bos["start_time"],bos["end_time"])
        self.assertFalse(any(x["delta"]["unresolved"] for x in f))
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"projection.sqlite3"
            persist_frames(path,packet["frames"])
            persist_frames(path,packet["frames"])
            cx=sqlite3.connect(path)
            try:
                self.assertEqual(reconstruct(cx,"fixed",f[2]["cut"]),f[:3])
                self.assertEqual(reconstruct(cx,"displacement",f[4]["cut"]),packet["frames"]["displacement"])
                with self.assertRaises(sqlite3.IntegrityError):
                    cx.execute("DELETE FROM frames")
            finally:
                cx.close()
