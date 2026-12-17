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


    def test_clipped_movie_preserves_prior_reference_and_actual_close(self):
        from exportar_pelicula import visualize, demo
        f=demo()["frames"]["M15"]
        rows=[dict(open_broker_epoch=b["time"],closed_by_broker_epoch=b["time"]+900,
                   **{k:b[k] for k in ("open","high","low","close")}) for b in f["bars"]]
        clip=visualize(rows[20:],900,history=rows)
        refs=[x for x in clip["events"] if x.get("carried")]
        self.assertEqual({e["kind"] for e in refs},{"BOS","CHoCH"})
        self.assertTrue(all(e["geometry"]=="LINE" and e["known_closed_by_broker_epoch"]<rows[20]["closed_by_broker_epoch"] for e in refs))
        self.assertEqual(clip["events"][2]["geometry"],"RECTANGLE")

    def test_full_history_lifecycle_matches_existing_equality_and_invalidation(self):
        from exportar_pelicula import fvg_lifecycle
        from lectura_fvg import invalidation_index
        f=demo()["frames"]["M15"]
        rows=[dict(open_broker_epoch=b["time"],closed_by_broker_epoch=b["time"]+900,
                   **{k:b[k] for k in ("open","high","low","close")}) for b in f["bars"]]
        zones=fvg_lifecycle(rows,900)
        self.assertTrue(zones)
        self.assertEqual([(i,end) for i,z,end in zones],
                         [(i,invalidation_index(rows,i,z)) for i,z,_ in zones])
        for i,z,end in zones:
            self.assertGreater(end if end is not None else len(rows),i)
