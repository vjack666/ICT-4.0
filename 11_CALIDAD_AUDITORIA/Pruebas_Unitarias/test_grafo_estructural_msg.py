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

    def test_episode_counts_observations_and_episodes_separately(self):
        from proyectar_msg_v2 import compare_bias_authority
        p={"origin":1,"known":2,"side":"DOWN","level":1.2}
        def e(id,kind,at,price=None,refs=None,payload=None):
            return {"id":id,"kind":kind,"at":at,"available_at":at,"origin":1,
                    "lane":"outer","price":price,"references":refs or {},"payload":payload or {}}
        graph=[e("p","FRACTAL_CONFIRMED",2,1.2),e("t","FRACTAL_CONFIRMED",2,1.4),
               e("b","BOS",4,1.4,{"target":"t","protection":"p"}),
               e("g","ACQUIRED",4,1.2,{"evidence":"b"},{"validity":"ACTIVE","point":p})]
        bars=[dict(open_broker_epoch=t-1,closed_by_broker_epoch=t,close=1.3) for t in range(3,8)]
        states={"inner":{t:"UNKNOWN" for t in range(3,8)},"outer":{t:"UNKNOWN" for t in range(3,8)}}
        paired=compare_bias_authority({"conservative":[],"tolerated96":graph},
                   {"conservative":states,"tolerated96":states},bars,[4,5,6,7])
        k="ACTIVE_NO_DIRECTION:tolerated96"
        self.assertEqual(paired["counts"][k],4)
        self.assertEqual(paired["episodes_by_case"][k],1)
        self.assertEqual(paired["episodes"][0]["first_trace"]["candidate"]["bos"],"b")
        self.assertTrue(all(not r["candidate"]["supported"] for r in paired["cuts"]))
        bad=e("same_price","ACQUIRED",6,1.2,{"evidence":"b"},{"validity":"ACTIVE","point":p})
        with self.assertRaisesRegex(ValueError,"new qualifying BOS"):
            compare_bias_authority({"conservative":[],"tolerated96":[*graph,bad]},
                   {"conservative":states,"tolerated96":states},bars,[4,5,6,7])

    def test_accreditation_obeys_direction_authority_and_closed_protection(self):
        from proyectar_msg_v2 import accredited_direction
        for direction,side,intact,breached,opposite in (("BULLISH","DOWN",1.6,1.1,"BEARISH"),
                                                     ("BEARISH","UP",1.2,1.7,"BULLISH")):
            p={"side":side,"level":1.4}
            active={"payload":{"point":p,"validity":"ACTIVE"}}
            self.assertEqual(accredited_direction(direction,active,intact,qualifying_bos=True),
                             (direction,"SUPPORTED_BY_OWN_GRAPH"))
            self.assertEqual(accredited_direction(opposite,active,intact,qualifying_bos=True),
                             ("UNKNOWN","DIRECTION_CONFLICT"))
            self.assertEqual(accredited_direction(direction,active,breached,qualifying_bos=True),
                             ("UNKNOWN","PROTECTION_NOT_RESPECTED"))
            self.assertEqual(accredited_direction(direction,active,intact,qualifying_bos=False),
                             ("UNKNOWN","NO_CAUSAL_BOS"))
            for status in ("UNKNOWN","SUSPENDED","INVALIDATED","REPLACED"):
                node={"payload":{"point":p,"validity":status}}
                self.assertEqual(accredited_direction(direction,node,intact,qualifying_bos=True),
                                 ("UNKNOWN",status))
