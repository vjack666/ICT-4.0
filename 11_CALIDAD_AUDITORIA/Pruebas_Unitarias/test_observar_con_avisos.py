import json
from hashlib import sha256
from pathlib import Path
import sqlite3
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Backtesting"))
from observar_con_avisos import FRAMES, observe


def make(extra=(), omit_last=False):
    c = {"capture_id":"fxc-test","symbol":"EURUSD","frames":{},"row_sha256":{}}
    inventory = {}
    events = []
    for f in FRAMES:
        s = FRAMES[f]
        times = [(0,s),(s,3*s),(3*s,4*s)] if f=="M15" else [(0,s)]
        c["row_sha256"][f] = "test-"+f
        c["frames"][f] = {"rows":[dict(open_broker_epoch=a,closed_by_broker_epoch=b,close=100)
                                   for a,b in times]}
        inventory[f] = {"quarantined":int(f=="M15"),"gaps":[{"status":"SIN_EVIDENCIA_CALENDARIO"}]
                        if f=="M15" else [],"mismatch_or_incomplete":[]}
        for a,b in times:
            if not (omit_last and f=="M15" and a==3*s):
                events.append(dict(source_open=a,available_at=b,frame=f,kind="CANDLE",payload={"close":100}))
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta(id INTEGER, body TEXT)")
    db.execute("CREATE TABLE events(seq INTEGER, body TEXT)")
    raw = [json.dumps(e) for e in [*events,*extra]]
    db.executemany("INSERT INTO events VALUES (?,?)",enumerate(raw))
    m = {k:c[k] for k in ("capture_id","symbol","row_sha256")}
    m["event_sha256"] = sha256("".join(s+"\n" for s in raw).encode()).hexdigest()
    db.execute("INSERT INTO meta VALUES (1,?)",(json.dumps(m),))
    return c,db,inventory


def confirmed(origin):
    return dict(frame="M15",kind="SCENARIO",source_open=2700,origin_time=origin,
                payload={"state":"CONFIRMADO_OBSERVACION"})


class ReplayConAvisos(unittest.TestCase):
    def test_replay_keeps_real_delayed_bar_and_later_cases(self):
        c,db,inventory=make([confirmed(2700)])
        with db:
            out=observe(c,db,inventory)["frames"]["M15"]
        self.assertEqual(out["candles_in_replay"],3)
        self.assertEqual(out["candles_unaccredited_but_visible"],1)
        self.assertEqual(out["scenario_counts"]["confirmados_con_historia_previa_con_huecos"],1)
        self.assertEqual(out["alerts"][0]["status"],"SIN_EVIDENCIA_CALENDARIO")
        self.assertEqual(out["use"],"OBSERVACION_CON_AVISOS")

    def test_no_confirmation_spanning_gap(self):
        c,db,inventory=make([confirmed(0)])
        with db,self.assertRaisesRegex(ValueError,"Caso confirmado"):
            observe(c,db,inventory)

    def test_replay_must_show_all_existing_bars(self):
        c,db,inventory=make(omit_last=True)
        with db,self.assertRaisesRegex(ValueError,"registro sellado"):
            observe(c,db,inventory)

    def test_reject_wrong_capture(self):
        c,db,inventory=make()
        c["capture_id"]="fxc-other"
        with db,self.assertRaisesRegex(ValueError,"misma captura"):
            observe(c,db,inventory)
