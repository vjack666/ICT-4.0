import json
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
import mcp_backtest as m


class TestBacktestMCP(unittest.TestCase):
    def test_sealed_scope_and_hash_fail_closed(self):
        with TemporaryDirectory() as d:
            root=Path(d).resolve()
            sub=root/"inside"
            sub.mkdir()
            (sub/"ok").write_bytes(b"expected")
            (root/"outside").write_bytes(b"expected")
            digest=sha256(b"expected").hexdigest()
            with patch.object(m,"LOCAL",root):
                self.assertEqual(m._sealed(sub,"ok",digest),b"expected")
                with self.assertRaises(ValueError):
                    m._sealed(sub,"../outside",digest)
                (sub/"ok").write_bytes(b"modified")
                with self.assertRaises(ValueError):
                    m._sealed(sub,"ok",digest)

    def test_summaries_hide_raw_prices_paths_and_case_ids(self):
        fake={"scope":"EXPLORATORIO_NO_CERTIFICADO","entry_authorized":False,"allow_release":False,
              "opened_holdout":False,"case_count":1,"scenarios":[{"offset_hypothesis":o,"status":"RESUELTO",
              "net_r":"-1/3","raw_quote":12345678,"case":"sensitive-raw-id"} for o in (2,3) for _ in range(12)]}
        with patch.object(m,"_sealed",return_value=json.dumps(fake).encode()):
            got=m.sensibilidad_existente()
            self.assertEqual(got["scenario_count"],24)
            self.assertNotIn("sensitive-raw-id",json.dumps(got))
            self.assertNotIn("12345678",json.dumps(got))
        with patch.object(m,"_sealed",return_value=json.dumps({**fake,"opened_holdout":True}).encode()):
            with self.assertRaises(ValueError):
                m.sensibilidad_existente()

    def test_zero_close_denominator_is_distinct(self):
        from importlib.metadata import PackageNotFoundError, version
        try:
            version("numpy")
        except PackageNotFoundError:
            self.skipTest("The external metric requires the installed lab dependency.")
        raw=b"def win_rate(array): return .5\ndef profit_factor(array): return 1.0\n"
        with patch.object(m,"_sealed",return_value=raw):
            r=m.comparar_metricas_sinteticas()
        self.assertEqual(r["ict4_win_rate_all_resolved"],.4)
        self.assertEqual(r["external"]["win_rate_excluding_zero"],.5)
        self.assertFalse(r["engine_replaced"])
