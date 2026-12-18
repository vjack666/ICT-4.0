import copy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from flujo_forexclub import persist, verify_rendered
from forexclub_lectura import clock_offset, date_range_rows, maximum_rows, snapshot
from contrato_velas import FRAMES, same_rows, seal, validate
from lectura_fvg import analyze, fvg_events
from grafica_local import graph, graph_bos
from ver_bos import render


import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Backtesting"))
from auditar_historico_forexclub import history_before, historical_rows, compare_aggregations, RESERVE_START


class HistoryExpansionTest(unittest.TestCase):
    def test_pages_only_before_reserve_preserving_volume_and_boundary(self):
        rows=[{"time":t,"open":1,"high":2,"low":.5,"close":1,"tick_volume":11,
               "spread":3,"real_volume":0} for t in range(900,5400,900)]
        class Fake:
            def copy_rates_from(self,symbol,tf,upper,count):
                valid=[r for r in rows if r["time"]<=upper]
                return valid[-count:] or rows[:1]
            def copy_rates_range(self,symbol,tf,start,end): return []
            def last_error(self): return (-4,"no data")
        raw,stop,pages=history_before(Fake(),"EURUSD",900,5300,4)
        safe=historical_rows(raw)
        self.assertEqual((len(safe),pages,stop),(5,2,"OLDER_CURSOR_CLAMPED_TO_FIRST_OBSERVED"))
        self.assertEqual(safe[0][-3:],(11,3,0))
        self.assertIsNone(safe[-1][1])
        self.assertEqual(safe[0][1],1800)
        with self.assertRaises(ValueError):
            history_before(Fake(),"EURUSD",900,RESERVE_START,4)
        with self.assertRaises(ValueError):
            historical_rows(raw+[{**raw[-1],"time":RESERVE_START}])
        with self.assertRaises(ValueError):
            historical_rows(raw+raw[-1:])
        coarse=[(900,2700,1,2,.5,1)]
        self.assertEqual(compare_aggregations(coarse,safe,1800,900),
                         {"exactly_covered":1,"ohlc_disagreements":0,"incomplete_intersections":0})


NOW = 1797523380


class FakeMT:
    TIMEFRAME_D1 = 86400
    TIMEFRAME_H4 = 14400
    TIMEFRAME_H1 = 3600
    TIMEFRAME_M15 = 900

    def __init__(self):
        self.rates_calls = []
        self.ended = False
        self.rotate = False

    def initialize(self, *_, **__):
        return True

    def terminal_info(self):
        return object()

    def account_info(self):
        return object()

    def shutdown(self):
        self.ended = True

    def symbol_info(self, name):
        return SimpleNamespace(visible=True, name=name)

    def symbol_info_tick(self, name):
        return SimpleNamespace(time=NOW+7200)

    def copy_rates_from_pos(self, name, tf, position, count):
        self.rates_calls.append((name, tf, position, count))
        head = (NOW+7200)//tf*tf
        if self.rotate and count == 1 and tf == 900:
            head += tf
        return [{"time": head - (count - 1 - i)*tf, "open": 10+i*.2,
                 "high": 10.15+i*.2, "low": 9.95+i*.2, "close": 10.1+i*.2}
                for i in range(count)]


def example(rotate=False, reject=False):
    class Demo:
        EXE = Path(__file__)
        mt5 = FakeMT()

        @staticmethod
        def validar_demo(*_):
            if reject:
                raise RuntimeError("Cuenta no autorizada.")

    Demo.mt5.rotate = rotate
    return Demo


class ForexClubPipeline(unittest.TestCase):
    def test_two_fresh_clocks_and_no_stale_fallback(self):
        self.assertEqual(clock_offset([NOW+7200,NOW+7198],NOW),7200)
        for stamps in ([NOW+7200, NOW+7100], [NOW+7200, NOW], [NOW+7200]):
            with self.subTest(stamps=stamps), self.assertRaises(ValueError):
                clock_offset(stamps,NOW)

    def test_maximum_history_verifies_last_position_and_orders_pages(self):
        class Bound:
            failure = -4
            def copy_rates_from_pos(self, name, tf, position, count):
                if position+count>27:
                    return None
                return [{"time": (90 - n) * 900, "open": 1, "high": 2, "low": 1, "close": 2}
                        for n in reversed(range(position,position+count))]
            def last_error(self):
                return self.failure, "No history"
        terminal=Bound()
        (head, rows), missing=maximum_rows(terminal,"EURUSD",900,100,page_size=7)
        self.assertEqual((head,len(rows),missing),(90*900,26,27))
        self.assertEqual(rows[0]["open_broker_epoch"],64*900)
        self.assertEqual(rows[-1]["closed_by_broker_epoch"],head)
        terminal.failure=-10005
        with self.assertRaisesRegex(RuntimeError,"-10005"):
            maximum_rows(terminal,"EURUSD",900,100)

    def test_date_history_joins_blocks_without_duplicates_or_open_bar(self):
        class DateTerminal:
            def copy_rates_range(self,name,tf,begin,end):
                return [{"time":t,"open":1,"high":2,"low":1,"close":2}
                        for t in (100,110,130,140,150) if begin<=t<=end]
        head, bars = date_range_rows(DateTerminal(),"EURUSD",10,100,150,block_seconds=20)
        self.assertEqual(head,150)
        self.assertEqual([r["open_broker_epoch"] for r in bars],[100,110,130,140])
        self.assertEqual([r["closed_by_broker_epoch"] for r in bars],[110,130,140,150])

    def test_account_rejected_before_prices(self):
        demo = example(reject=True)
        with self.assertRaisesRegex(RuntimeError, "no autorizada"):
            snapshot(demo=demo, clock=lambda: NOW)
        self.assertEqual(demo.mt5.rates_calls,[])
        self.assertTrue(demo.mt5.ended)

    def test_changed_current_head_is_rejected(self):
        demo = example(rotate=True)
        with self.assertRaisesRegex(ValueError, "Cambió una cabeza"):
            snapshot(demo=demo, clock=lambda: NOW)
        self.assertTrue(demo.mt5.ended)

    def test_excludes_index_zero_and_seals_frames(self):
        demo = example()
        captured = snapshot(count=4,demo=demo,clock=lambda:NOW)
        self.assertEqual(set(captured["frames"]), set(FRAMES))
        self.assertTrue(demo.mt5.ended)
        self.assertFalse(captured["entry_authorized"])
        for f in FRAMES:
            p = captured["frames"][f]
            self.assertEqual(len(p["rows"]),4)
            self.assertNotIn(p["excluded_head_broker_epoch"], [i["open_broker_epoch"] for i in p["rows"]])
            self.assertEqual(p["rows"][-1]["closed_by_broker_epoch"],p["excluded_head_broker_epoch"])

    def test_tamper_and_chart_mismatch_rejected(self):
        c = snapshot(count=4,demo=example(),clock=lambda: NOW)
        changed = copy.deepcopy(c)
        changed["frames"]["M15"]["rows"][0]["open"] += 0.001
        with self.assertRaises(ValueError):
            validate(changed)
        reading = analyze(c)
        html, h = graph(c,reading)
        self.assertEqual(set(verify_rendered(c,html,h)),set(FRAMES))
        with self.assertRaisesRegex(ValueError, "realmente dibujadas"):
            verify_rendered(c,html.replace("data-ohlc=\"[","data-ohlc=\"[99,",1),h)

    def test_bos_chart_no_cross_is_not_a_setup(self):
        captured = snapshot(count=8, demo=example(), clock=lambda: NOW)
        html, hashes = graph_bos(captured)
        self.assertEqual(verify_rendered(captured, html, hashes), {f: 8 for f in FRAMES})
        self.assertEqual(html.count("Sin BOS:"), 4)
        self.assertNotIn("data-structure=", html)
        self.assertIn("No es un precio en vivo.", html)

    def test_bos_report_is_offline_deterministic_and_keeps_fvg(self):
        captured = snapshot(count=8, demo=example(), clock=lambda: NOW)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt, _ = persist(captured, root)
            source = root / "03_DATOS_MERCADO/Snapshots/Local" / captured["capture_id"] / "velas.json"
            fvg = root / receipt["outputs"]["chart"]["path"]
            original = fvg.read_bytes()
            result = render(source, root=root)
            self.assertEqual(render(source, root=root), result)
            self.assertEqual(result["row_sha256"], captured["row_sha256"])
            self.assertEqual(fvg.read_bytes(), original)
            self.assertNotIn("data-structure=", original.decode("utf-8"))
            self.assertTrue((root / result["artifact"]).is_file())
            self.assertFalse(result["entry_authorized"])

    def test_interactive_bos_preserves_exact_candles_offline(self):
        c = snapshot(count=8, demo=example(), clock=lambda: NOW)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            persist(c, root)
            source = root / "03_DATOS_MERCADO/Snapshots/Local" / c["capture_id"] / "velas.json"
            r = render(source, root)
            html = (root / r["artifact"]).read_text(encoding="utf-8")
            self.assertEqual(verify_rendered(c, html, r["row_sha256"]), {f: 8 for f in FRAMES})
            self.assertIn("connect-src 'none'", html)
            self.assertIn("TradingView", html)
            self.assertNotIn("<script src=", html)
            self.assertFalse(r["entry_authorized"])
            self.assertEqual(render(source, root), r)

    def test_both_charts_show_the_same_protected_level_and_closed_break(self):
        points = [(9,7,8),(12,8,10),(10,6,9),(13,8,11),(11,7,10),(12,8,11),
                  (14,9,13.5),(14,10,13.7),(14,6.5,7),(11,6,6.9)]
        bars = [points[0]]
        for prior, point in zip(points, points[1:]):
            bars.extend([tuple((a+b)/2 for a,b in zip(prior,point)),point])
        bars[-2] = (*bars[-2][:2], 7)  # An equal close does not trip the protected level.
        c = snapshot(count=len(bars), demo=example(), clock=lambda: NOW)
        c.pop("capture_id")
        for row, (high, low, close) in zip(c["frames"]["M15"]["rows"], bars):
            row.update(high=high, low=low, close=close, open=close)
        c["row_sha256"] = same_rows(c)
        c = seal(c)
        for rendered, hashes in (graph(c, analyze(c)), graph_bos(c)):
            self.assertEqual(rendered.count('data-structure="CHoCH"'),1)
            self.assertIn('data-close="6.9" data-direction="DOWN"',rendered)
            self.assertIn('data-level="7"',rendered)
            self.assertEqual(verify_rendered(c,rendered,hashes)["M15"], len(bars))

    def test_fvg_is_prefix_causal_and_not_a_weekend_gap(self):
        c = snapshot(count=4,demo=example(),clock=lambda: NOW)
        rows = c["frames"]["M15"]["rows"]
        self.assertEqual(fvg_events(rows[:3],900),fvg_events(rows,900)[:1])
        changed = copy.deepcopy(rows[:3]); changed[0]["open_broker_epoch"] -= 3*900
        self.assertEqual(fvg_events(changed,900),[])

    def test_persist_writes_receipt_last_and_replays_identically(self):
        c = snapshot(count=4,demo=example(),clock=lambda: NOW)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            r, p = persist(c,root)
            self.assertEqual(persist(c,root),(r,p))
            self.assertEqual(r["checks"]["rendered_row_count"],{f:4 for f in FRAMES})
            self.assertEqual(r["state"],"SAME_CAPTURE_VERIFIED")
            self.assertFalse(r["certification_credit"])
            self.assertFalse(r["entry_authorized"])
            self.assertTrue((root/p).is_file())
            self.assertEqual(r["schema"], "ict4.pipeline.receipt/2")
            self.assertIn("FVG/", p)
            chart = (root / r["outputs"]["chart"]["path"]).read_text(encoding="utf-8")
            self.assertIn("connect-src 'none'", chart)
            self.assertIn("TradingView", chart)
            self.assertNotIn("<script src=", chart)

    def test_migration_preserves_old_chart_and_receipt(self):
        c = snapshot(count=8, demo=example(), clock=lambda: NOW)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = [(root / part / c["capture_id"] / name) for part, name in (
                ("04_MOTOR_TECNICO/Graficos/Local", "grafica.html"),
                ("06_PRODUCCION/10_Archivar/Local", "recibo.json"),
            )]
            for path in legacy:
                path.parent.mkdir(parents=True)
                path.write_bytes(b"legacy evidence")
            r, index = persist(c, root)
            entry, legacy_receipt = legacy
            archive = entry.parent / "Historico" / sha256(b"legacy evidence").hexdigest() / entry.name
            self.assertEqual(archive.read_bytes(), b"legacy evidence")
            self.assertEqual(legacy_receipt.read_bytes(), b"legacy evidence")
            self.assertEqual(entry.read_bytes(), (root / r["outputs"]["chart"]["path"]).read_bytes())
            self.assertEqual(persist(c, root), (r, index))
            self.assertEqual(list(archive.parent.parent.glob("*/grafica.html")), [archive])
            self.assertTrue((root / index).is_file())
            self.assertIn("FVG/", r["outputs"]["chart"]["path"])



if __name__ == "__main__":
    unittest.main()
