import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from grafo_estructural_msg import METHODS, as_of, journal, lifecycle, persist, validate


class MarketGraphTests(unittest.TestCase):
    def test_level_lifecycle_does_not_backdate_or_assume_resume(self):
        a,b={"id":"a"},{"id":"b"}
        p,changes=lifecycle(None,"BOS",a,10,"INTERNAL_CANDIDATE","parent")
        self.assertEqual(changes[0][0],"ACQUIRED")
        q,changes=lifecycle(p,"GAP",None,20,"UNKNOWN")
        self.assertEqual(changes[0][0],"SUSPENDED")
        self.assertEqual(p["validity"],"ACTIVE")
        self.assertEqual(lifecycle(q,"BOS",a,30,"INTERNAL_CANDIDATE","parent"),(q,[]))
        r,changes=lifecycle(q,"BOS",a,40,"INTERNAL_CANDIDATE","parent",True)
        self.assertEqual(changes[0][0],"RESUMED")
        s,changes=lifecycle(r,"BOS",b,50,"UNKNOWN")
        self.assertEqual([x[0] for x in changes],["REPLACED","AUTHORITY_UNKNOWN"])
        self.assertEqual(lifecycle(s,"CHOCH",a,55,"UNKNOWN"),(s,[]))
        t,changes=lifecycle(s,"CHOCH",b,60,"UNKNOWN")
        self.assertEqual((changes[0][0],t["validity"]),("INVALIDATED","INVALIDATED"))

    def test_lost_parent_suspends_even_without_new_inner_break(self):
        a={"id":"a"}
        p,_=lifecycle(None,"BOS",a,10,"INTERNAL_CANDIDATE","parent")
        q,steps=lifecycle(p,"PARENT_LOST",None,20,"UNKNOWN")
        self.assertEqual(q["validity"],"SUSPENDED")
        self.assertEqual(steps[0][2],"PARENT_NOT_ACTIVE_IN_MSG")

    def test_sqlite_restart_prefix_and_append_only_protection(self):
        ev=[{"id":"one","at":10,"method":"fixed","available_at":10,"origin":9,"references":{}},
            {"id":"two","at":20,"method":"fixed","available_at":20,"origin":9,"references":{"level":"one"}}]
        validate(ev)
        with self.assertRaises(ValueError):
            validate([ev[1],ev[0]])
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"db"
            data={m:ev if m=="fixed" else [] for m in METHODS}
            persist(path,data)
            persist(path,data)
            cx=sqlite3.connect(path)
            try:
                self.assertEqual(as_of(cx,"fixed",19),ev[:1])
                self.assertEqual(as_of(cx,"fixed",20),ev)
                with self.assertRaises(sqlite3.IntegrityError):
                    cx.execute("DELETE FROM events")
                with self.assertRaises(sqlite3.IntegrityError):
                    cx.execute("UPDATE events SET at=2")
            finally:
                cx.close()

    def test_namespaced_symbol_keeps_frozen_default_and_no_collisions(self):
        stamp=1451606400
        def series(offset):
            return [{"open_broker_epoch":stamp+i*86400,
                     "closed_by_broker_epoch":stamp+(i+1)*86400,
                     "open":1+offset,"high":1.08+offset,"low":.99+offset,"close":1.01+offset}
                    for i in range(12)]
        a,b=series(0),series(.4)
        labels={row["closed_by_broker_epoch"]:"CONTINUOUS" for row in a}
        source=([],labels)
        frozen=journal(a,{},"fixed",.02,source)
        other=journal(b,{},"fixed",.02,source,symbol="GBPUSD")
        named=journal(a,{},"fixed",.02,source,symbol="EURUSD")
        self.assertEqual(frozen,journal(a,{},"fixed",.02,source,symbol=None))
        self.assertTrue(all(e["symbol"]=="GBPUSD" for e in other))
        self.assertTrue(all(e["symbol"]=="EURUSD" for e in named))
        self.assertTrue({e["id"] for e in named}.isdisjoint(e["id"] for e in other))
        validate(named)
        validate(other)

    def test_96h_policy_uses_missing_interval_and_never_confirms_at_reopen(self):
        from fractal_estructural import boundary, mapping, missing_duration, O, T
        from evidencia_cruce_hsi import classify, TOLERATED, UNRESOLVED
        from contrastar_fractales_sin_corredor_hsi import compromised_at_reopening
        step=86400; limit=96*3600; stamp=1451606400
        for gap,label in ((limit-1,TOLERATED),(limit,TOLERATED),(limit+1,UNRESOLVED)):
            opened=stamp+step+gap
            prev={O:stamp,T:opened,"open":2,"high":2.1,"low":1.9,"close":2}
            for side,other in (("UP",3),("DOWN",1)):
                point={"origin":stamp-step*2,"known":stamp-step,"side":side,"level":2.5 if side=="UP" else 1.5,"id":side}
                bar={O:opened,T:opened+step,"open":other,"close":other,"high":max(other,other+.1),"low":other-.1}
                self.assertEqual(missing_duration(prev,bar,step),gap)
                self.assertEqual(boundary(prev,bar,step,tolerate_96h=True),label)
                self.assertTrue(compromised_at_reopening(bar,point))
                outcome=classify(prev,bar,point,label,step)["classification"]
                self.assertEqual(outcome,"OPEN_JUMP" if label==TOLERATED else "INSUFFICIENT")
                self.assertEqual(mapping([prev,bar],step,True,tolerate_96h=True)[3][opened],int(gap>limit))
                wick={**bar,"open":2,"close":2,"high":3.1,"low":.9}
                self.assertFalse(compromised_at_reopening(wick,point))
                self.assertNotEqual(classify(prev,wick,point,label,step)["classification"],"CLOSE_CROSS")
