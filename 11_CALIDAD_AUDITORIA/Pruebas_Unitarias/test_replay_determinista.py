import json
import sqlite3
import unittest
from hashlib import sha256

from test_fase8_expectativas import birth, candle, evt
from expectativas import canonical
from replay import Replay


def fixture(explicit_gap=True):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE events(seq INTEGER, available INTEGER, body TEXT)")
    frames = {f: {"rows": []} for f in ("D1", "H4", "H1", "M15")}
    records = []
    for t in (14400, 15300, 17100, 18000, 18900):
        events = []
        for f in ("D1", "H4", "H1", "M15"):
            if f == "M15" or (f == "H4" and t == 14400) or (f == "H1" and t == 18000):
                e, row = candle(f, t, 104, 101, 105)
                events.append(e)
                frames[f]["rows"].append(row)
        if t == 14400:
            events += birth(t)
        if t == 17100 and explicit_gap:
            events.insert(0, evt("M15", t, "GAP", previous_close=15300, next_open=16200))
        if t == 18900:
            events += [evt("M15", t, "STRUCTURE", "late", type="BOS", direction="UP", level=103)]
        records += [(t, canonical(e).decode()) for e in events]
    # A higher close after the last M15 is not visible.
    e, row = candle("H1", 21600, 104, 101, 105)
    records.append((21600, canonical(e).decode()))
    frames["H1"]["rows"].append(row)
    db.executemany("INSERT INTO events VALUES(?,?,?)",
                   [(i, *record) for i, record in enumerate(records, 1)])
    identity = {"capture_id": "synthetic-fixture", "symbol": "EURUSD", "row_sha256": {}}
    manifest = {**identity, "schema": "ict4.memoria/1", "engine": "ICT4_MEMORY_V1_LAB_D",
                "entry_authorized": False, "event_count": len(records),
                "event_sha256": sha256("".join(s + "\n" for _, s in records).encode()).hexdigest()}
    return db, manifest, {**identity, "frames": frames}


class TestReplayDeterminista(unittest.TestCase):
    def setUp(self):
        self.db, self.manifest, self.capture = fixture()
        self.addCleanup(self.db.close)
        self.replay = Replay(self.db, self.manifest, self.capture)

    def test_gap_and_no_unseen_close(self):
        r = self.replay
        self.assertEqual(r.step()["changes"][0]["state"], "EN_ESPERA")
        self.assertEqual(r.step()["changes"], [])
        gap = r.step()
        self.assertEqual([e["state"] for e in gap["changes"]], ["SIN_EVIDENCIA"])
        self.assertEqual(gap["changes"][0]["epoch"], 17100)
        r.seek(4)
        self.assertIsNone(r.step())
        self.assertEqual(r.state["frames"]["H1"], 18000)
        self.assertNotIn("CONFIRMADO", [e["state"] for e in r.history])
        with self.assertRaises(ValueError):
            r.at_epoch(16200)

    def test_observed_jump_without_original_gap_marker(self):
        db, manifest, capture = fixture(explicit_gap=False)
        self.addCleanup(db.close)
        r = Replay(db, manifest, capture)
        r.step()
        r.step()
        result = r.step()
        self.assertEqual(result["epoch"], 17100)
        self.assertEqual([e["state"] for e in result["changes"]], ["SIN_EVIDENCIA"])
        self.assertEqual(r.ticks, (14400, 15300, 17100, 18000, 18900))

    def test_resume_and_rewind_with_new_cursor(self):
        r = self.replay
        mid = r.seek(1)
        next_step = r.step()
        end = r.seek(4)
        new = Replay(self.db, self.manifest, self.capture)
        new.load(mid)
        self.assertEqual(new.step(), next_step)
        self.assertEqual(new.seek(4), end)
        self.assertEqual(new.seek(1), mid)
        self.assertEqual(new.seek(4), end)

    def test_visual_observer_uses_native_case_and_preserves_checkpoint(self):
        seen = []
        def observe(event, case):
            seen.append((event["scenario_id"], case["id"], event["stage"], case["zone"]["id"]))
        while self.replay.step(observe) is not None:
            pass
        self.assertEqual([row[2] for row in seen], ["EN_ESPERA", "SIN_EVIDENCIA"])
        self.assertEqual([row[0] for row in seen], [row[1] for row in seen])
        self.assertEqual(len({row[3] for row in seen}), 1)
        reference = Replay(self.db, self.manifest, self.capture)
        self.assertEqual(self.replay.pause(), reference.seek(4))

    def test_changed_snapshot_and_store_refused(self):
        r = self.replay
        checkpoint = json.loads(r.seek(1))
        checkpoint["history"].clear()
        with self.assertRaises(ValueError):
            r.load(canonical(checkpoint))
        self.db.execute("UPDATE events SET body=body||' ' WHERE seq=1")
        with self.assertRaises(ValueError):
            Replay(self.db, self.manifest, self.capture)
