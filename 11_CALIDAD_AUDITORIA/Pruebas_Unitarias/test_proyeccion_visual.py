import json
import unittest

from expectativas import digest
from proyeccion_visual import Projection, snapshots
from replay import Replay
from test_replay_determinista import fixture


class VisualCursorTests(unittest.TestCase):
    def replay(self):
        db, manifest, capture = fixture(explicit_gap=False)
        self.addCleanup(db.close)
        return Replay(db, manifest, capture)

    def test_cut_rewind_and_gap_share_the_same_sealed_state(self):
        r = self.replay()
        packets = list(snapshots(r, [(14400, 18900)]))
        self.assertEqual([p["cut"] for p in packets], [14400, 15300, 17100, 18000, 18900])
        self.assertEqual(packets[1]["changes"], [])
        self.assertIsNone(packets[1]["frames"]["M15"]["gap"])
        self.assertEqual(packets[2]["frames"]["M15"]["gap"]["known_at"], 17100)
        self.assertEqual(packets[2]["changes"][0]["stage"], "SIN_EVIDENCIA")
        self.assertEqual(packets[-1]["frames"]["H1"]["closed"], 18000)
        for p in packets:
            self.assertEqual(p["state_sha256"], digest(json.loads(r.at_epoch(p["cut"]))["state"]))
            self.assertFalse(p["entry_authorized"])
        self.assertEqual(list(snapshots(self.replay(), [(17100, 18000)])), packets[2:4])

    def test_fvg_origin_and_geometry_survive_state_changes_until_invalidation(self):
        p = Projection()
        r = self.replay()
        for _ in range(3):
            step = r.step(observe_batch=p.observe)
        k = step["epoch"]
        frame = "M15"
        def evt(kind, data):
            return dict(frame=frame, kind=kind, available_at=k,
                        origin_time=k-1800, source_open=k-900, object_id="probe", payload=data)
        p.observe([evt("OBJECT_CREATED",dict(type="FVG",direction="UP",low=101,high=103,state="ACTIVE")),
                   evt("OBJECT_STATE",dict(type="FVG",state="MITAD"))])
        zone = next(o for o in p.packet(r,step)["frames"][frame]["objects"] if o["id"]=="probe")
        self.assertEqual((zone["origin"],zone["formed"],zone["low"],zone["high"],zone["state"]),
                         (k-1800,k,101,103,"MITAD"))
        p.observe([evt("OBJECT_STATE",dict(type="FVG",state="INVALIDADO"))])
        packet=p.packet(r,step)
        self.assertNotIn("probe",[o["id"] for o in packet["frames"][frame]["objects"]])
        self.assertEqual(packet["object_changes"][-1]["state"],"INVALIDADO")
