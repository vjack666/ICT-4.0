from pathlib import Path
from contextlib import closing
import sys
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
import construir_memoria as m
from investigar_escenarios import audit_recipe,RECIPE
from exportar_pelicula import demo
from estado_mercado import empty,frame_timeline,slim
from verificar_secuencia_lab import trace


def sample():
    frames={}
    for f,seconds in m.FRAMES.items():
        source=demo()["frames"]["M15"]["bars"]
        rows=[]
        for i,r in enumerate(source):
            t=1_700_000_000+i*seconds
            rows.append(dict(open_broker_epoch=t,closed_by_broker_epoch=t+seconds,
                             **{k:r[k] for k in ("open","high","low","close")}))
        frames[f]={"rows":rows}
    return {"symbol":"EURUSD","server":"SYNTHETIC","capture_id":"synthetic","frames":frames,
            "row_sha256":{f:m.digest(x["rows"]) for f,x in frames.items()}}


class Mercado(unittest.TestCase):
    def test_log_repeatability_and_exact_restoration(self):
        with TemporaryDirectory() as td,patch.object(m,"LOCAL",Path(td)):
            c=sample()
            path=Path(td)/"mem.sqlite3"
            one=m.build(path,c,"a"*40)
            two=m.build(path,c,"a"*40)
            self.assertEqual(one,two)
            self.assertGreater(one["event_count"],0)
            checks=m.audit(path,c)
            self.assertEqual(checks["restoration_checks"],4)
            with m.open_ro(path) as db:
                self.assertEqual(m.restore(db,1),empty())
                for body, in db.execute("SELECT body FROM events WHERE kind='SCENARIO'"):
                    e=m.json.loads(body)
                    self.assertTrue(all(p["last_close"] is None or p["last_close"]<=e["available_at"]
                        for p in e["payload"].get("parent_context_at_birth",{}).values()))

    def test_zone_records_history_and_unknown_frame_is_not_fabricated(self):
        c=sample()
        d=m.lab_frame(c["frames"]["M15"]["rows"],900)
        out=list(frame_timeline(c,"M15",d,[],trace(d["bars"],d["events"],900)))
        by_zone={}
        for e in out:
            if e["kind"] in ("OBJECT_CREATED","OBJECT_STATE") and e["payload"]["type"]=="FVG":
                by_zone.setdefault(e["object_id"],[]).append(e)
        self.assertTrue(by_zone)
        self.assertTrue(any(len(v)>1 for v in by_zone.values()))
        for history in by_zone.values():
            self.assertEqual(history[0]["kind"],"OBJECT_CREATED")
            self.assertTrue(all(e["available_at"]>=history[0]["available_at"]>e["origin_time"] for e in history))
        self.assertEqual(slim(empty())["D1"]["structure"],"UNKNOWN")

    def test_sealed_events_do_not_accept_sql_mutations(self):
        with TemporaryDirectory() as td,patch.object(m,"LOCAL",Path(td)):
            c=sample()
            path=Path(td)/"mem.sqlite3";m.build(path,c,"a"*40)
            with closing(m.sqlite3.connect(path)) as db:
                for cmd in ("DELETE FROM events","UPDATE events SET body='{}'","DELETE FROM checkpoints"):
                    with self.assertRaises(m.sqlite3.IntegrityError):db.execute(cmd)

    def test_research_recipe_is_reproducible_and_never_executable(self):
        with TemporaryDirectory() as td,patch.object(m,"LOCAL",Path(td)):
            p=Path(td)/"mem.sqlite3"
            m.build(p,sample(),"a"*40)
            with m.open_ro(p) as db:
                a=audit_recipe(db)
                self.assertEqual(a,audit_recipe(db))
                self.assertIn("MUESTRA_EVALUADA_NO_ES_CIEGA",a["certification_blockers"])
                self.assertFalse(RECIPE["execution_available"])
                self.assertFalse(RECIPE["entry_authorized"])
