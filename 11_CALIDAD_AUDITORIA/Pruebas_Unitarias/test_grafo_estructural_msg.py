import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from grafo_estructural_msg import METHODS, as_of, lifecycle, persist, validate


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
