from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fabrica import FRAMES, HASH_BASIS, MODE, OILS, intake


class FactoryIntake(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cut = "2026-12-17T08:15:00Z"
        epoch = int(datetime.fromisoformat(self.cut).timestamp())
        symbols = [f"TEST{i:02}" for i in range(31)] + list(OILS)
        self.manifest = dict(session="london_0815", session_date="2026-12-17",
                             snapshot_id="fixture", profile=sorted(FRAMES), engine_mode=MODE,
                             snapshot_cutoff_utc_iso=self.cut, snapshot_cutoff_utc=epoch,
                             symbols_requested=symbols, validation_status="PASS", hash_basis=HASH_BASIS,
                             provider_by_symbol={}, coverage={"coverage_by_symbol_tf": {}})
        self.opening = dict(session="london_0815", session_date="2026-12-17",
                            cutoff_epoch=epoch, symbols={})
        for sym in symbols:
            p = "Dukascopy" if sym in OILS else "MetaTrader5"
            self.manifest["provider_by_symbol"][sym] = dict(provider=p, status="VERIFIED",
                                                              provider_instrument=OILS.get(sym, sym))
            self.manifest["coverage"]["coverage_by_symbol_tf"][sym] = {
                tf:dict(present=True, last_closed_utc=self.cut, provider=p) for tf in FRAMES}
            self.opening["symbols"][sym] = dict(status="VERIFIED", bars=[
                dict(open_utc_epoch=epoch-900, close_utc_epoch=epoch, finalized=True,
                     low=10, open=11, close=12, high=13)])

    def save(self):
        a = json.dumps(self.opening).encode() + b"\r\n"
        (self.root / "opening_m15.json").write_bytes(a)
        self.manifest["files"] = [dict(path="opening_m15.json", bytes=len(a),
                                      sha256=sha256(a.replace(b"\r\n",b"\n")).hexdigest())]
        self.manifest["file_count"] = 1
        self.write_manifest()

    def write_manifest(self):
        (self.root / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_full_is_not_certification_or_permission(self):
        self.save()
        receipt = intake(self.root)
        self.assertEqual(("FULL", 33), (receipt["state"], receipt["ready"]))
        self.assertFalse(receipt["entry_authorized"])
        self.assertFalse(receipt["certification_credit"])

    def test_missing_and_wrong_source_isolate_only_two(self):
        self.opening["symbols"]["TEST01"]["bars"][0]["finalized"] = False
        self.manifest["provider_by_symbol"]["USOUSD"]["provider"] = "MetaTrader5"
        self.save()
        receipt = intake(self.root)
        self.assertEqual(("PARTIAL", 31), (receipt["state"], receipt["ready"]))
        self.assertEqual({"TEST01": "M15_CUTOFF_NOT_VERIFIED", "USOUSD": "PROVIDER_NOT_VERIFIED"},
                         {r["symbol"]: r["reason"] for r in receipt["instruments"] if r["reason"]})

    def test_wrong_closed_candle_is_not_substituted(self):
        self.opening["symbols"]["TEST01"]["bars"][0]["close_utc_epoch"] -= 900
        self.save()
        self.assertEqual(32, intake(self.root)["ready"])

    def test_wrong_cutoff_blocks_the_snapshot(self):
        self.opening["cutoff_epoch"] -= 900
        self.save()
        with self.assertRaisesRegex(ValueError, "different session or cutoff"):
            intake(self.root)

    def test_tamper_blocks_the_snapshot(self):
        self.save()
        f = self.root / "opening_m15.json"
        f.write_bytes(f.read_bytes().replace(b"VERIFIED", b"VERIFIEZ", 1))
        with self.assertRaisesRegex(ValueError, "artifact integrity"):
            intake(self.root)

    def test_path_traversal_blocks_the_snapshot(self):
        self.save()
        self.manifest["files"][0]["path"] = "../opening_m15.json"
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "unsafe"):
            intake(self.root)

    def test_trading_mode_blocks_the_snapshot(self):
        self.manifest["entry_authorized"] = True
        self.save()
        with self.assertRaisesRegex(ValueError, "contract"):
            intake(self.root)

    def test_future_h1_isolated_even_if_m15_matches(self):
        self.manifest["coverage"]["coverage_by_symbol_tf"]["TEST01"]["H1"]["last_closed_utc"] = "2026-12-17T09:00:00Z"
        self.save()
        result = intake(self.root)
        self.assertEqual("TIMEFRAME_COVERAGE_NOT_VERIFIED", next(
            r["reason"] for r in result["instruments"] if r["symbol"] == "TEST01"))

    def test_signed_technical_reading_does_not_claim_chart_parity(self):
        self.save()
        sym = "TEST01"
        rel = f"instruments/{sym}/analysis.json"
        dst = self.root / rel
        dst.parent.mkdir(parents=True)
        data = dict(symbol=sym, enabled=True, frame="M15", bias="BEARISH", status="WAIT_CONTEXT",
                    snapshot_cutoff_utc_iso=self.cut, latest_closed_real_utc=self.cut,
                    exported_frames={tf: {"enabled": True} for tf in FRAMES})
        for correct_cutoff in (True, False):
            with self.subTest(correct_cutoff=correct_cutoff):
                data["snapshot_cutoff_utc_iso"] = self.cut if correct_cutoff else "2026-12-17T08:00:00Z"
                raw = json.dumps(data).encode()
                dst.write_bytes(raw)
                self.manifest["files"] = self.manifest["files"][:1] + [
                    dict(path=rel, bytes=len(raw), sha256=sha256(raw).hexdigest())]
                self.manifest["file_count"] = 2
                self.write_manifest()
                reading = next(r for r in intake(self.root)["technical_readings"] if r["symbol"] == sym)
                self.assertEqual(reading["state"], "SOURCE_READING" if correct_cutoff else "NOT_VERIFIED")
                if correct_cutoff:
                    self.assertEqual("NOT_VERIFIED", reading["chart_ohlc_parity"])
                    self.assertFalse(reading["entry_authorized"])

    def test_all_missing_visible_without_fabrication(self):
        for row in self.opening["symbols"].values():
            row.update(status="MISSING", bars=[])
        self.save()
        self.assertEqual(("NO_DATA", 0), tuple(intake(self.root)[k] for k in ("state", "ready")))


if __name__ == "__main__":
    unittest.main()
