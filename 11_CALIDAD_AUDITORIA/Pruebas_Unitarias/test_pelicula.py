import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Backtesting"))
from exportar_pelicula import demo


class Pelicula(unittest.TestCase):
    def test_hosted_demo_is_synthetic_and_matches_engine(self):
        hosted=(ROOT/"10_LABORATORIO/Backtesting/Site/pelicula-demo.js").read_text(encoding="utf-8")
        parsed=json.loads(hosted.split("=",1)[1].strip().rstrip(";"))
        self.assertEqual(parsed,demo())
        self.assertEqual(parsed["source"],"SYNTHETIC")
        self.assertEqual(set(parsed["frames"]),{"M15"})

    def test_markers_cannot_appear_before_confirmation_and_invalid_zones_drop(self):
        f=demo()["frames"]["M15"]
        self.assertEqual([(e["kind"],e["at"],e.get("pivot")) for e in f["events"][:2]],
                         [("BOS",12,6),("CHoCH",18,8)])
        zones=[x for x in f["events"] if x["kind"]=="FVG"]
        first=zones[0]
        self.assertEqual((first["at"],first["until"]),(21,26))
        for k in range(first["at"]+1,first["until"]):
            self.assertGreaterEqual(f["bars"][k]["close"],first["low"])
        self.assertLess(f["bars"][first["until"]]["close"],first["low"])
