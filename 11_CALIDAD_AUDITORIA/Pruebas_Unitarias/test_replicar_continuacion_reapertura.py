import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from replicar_continuacion_reapertura import CAPS, prior_at, level


class ReplicationGuardTests(unittest.TestCase):
    def graph(self,known=6):
        return {"e":(known,{"direction":"UP","level":1.2,"pivot_open_broker_epoch":3},{}),
            "b":(7,{},{"protected":"e"}),
            "x":(8,{"state":"BEARISH"},{"active_structure":"b"})}

    def test_frozen_three_pairs_only(self):
        self.assertEqual(set(CAPS),{"EURUSD","GBPUSD","USDJPY"})
        self.assertEqual(len(set(CAPS.values())),3)

    def test_same_protection_is_reconstructed_before_open(self):
        g=self.graph()
        self.assertEqual(prior_at(g,{8:"x"},8,9),("BEARISH",level(g,"e"),None))

    def test_later_anchor_and_future_snapshot_are_invalid(self):
        with self.assertRaises(ValueError):
            prior_at(self.graph(known=10),{8:"x"},8,9)
        with self.assertRaises(ValueError):
            prior_at(self.graph(),{8:"x"},8,7)
