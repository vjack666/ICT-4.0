from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from cadena_piloto import assemble, candidate, coverage_handoff, demo_fixture, development_commission, intake, station, synthetic_daybook
from expectativas import digest
from recibos_desarrollo import Identity, Receipt, REQUIRED, triage


class CadenaTests(unittest.TestCase):
    def setUp(self):
        self.delta={"stage":"CONFIRMADO","frame":"M15","scenario_id":"case","zone_id":"zone",
                    "epoch":7200,"detail":{"object_id":"m"}}
        self.case={"id":"case","zone":{"id":"zone","low":1.10,"high":1.12,"known_at":1800},
                   "parent":{"object_id":"h4","known_at":900},"touch":{
                       "frame":"H1","known_at":3600,"source_open":0},"born":1800,"direction":"UP"}
        self.rows={3600:{"open_broker_epoch":0,"closed_by_broker_epoch":3600,"low":1.095,"high":1.13},
                   7200:{"open_broker_epoch":3600,"closed_by_broker_epoch":7200,"low":1.101,"high":1.18}}

    def test_candidate_links_original_touch_and_does_not_assign_utc(self):
        got=candidate(self.delta,self.case,self.rows)
        self.assertEqual((got["id"],got["zone_id"],got["bos_h4_id"],got["h1_low"]),("case","zone","h4",1.095))
        self.assertIsNone(got["confirmed_at_utc"])
        self.assertFalse(got["entry_authorized"])

    def test_future_touch_or_wrong_zone_refused(self):
        with self.assertRaisesRegex(ValueError,"precede"):
            candidate(self.delta,{**self.case,"touch":{"frame":"H1","known_at":7200,"source_open":3600}},self.rows)
        with self.assertRaisesRegex(ValueError,"lineage"):
            candidate({**self.delta,"zone_id":"other"},self.case,self.rows)

    def test_station_fingerprint_covers_upstream_and_payload(self):
        a=station("ANCHOR","READY",{"n":3})
        b=station("NEXT","WAIT",{},a)
        self.assertEqual(b["receipt_sha256"],digest({k:v for k,v in b.items() if k!="receipt_sha256"}))
        self.assertNotEqual(b["receipt_sha256"],station("NEXT","WAIT",{},station("ANCHOR","READY",{"n":4}))["receipt_sha256"])

    def test_dossier_scope_never_exceeds_known_development_range(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            rec=root/"Recepcion"
            rec.mkdir()
            p=rec/"dossier.json"
            d={"schema":"ict4.piloto.recepcion/1","begin_broker_epoch":101,"end_broker_epoch":250,"receipts":[]}
            source={"broker_interval":[100,200],"development_identity":{
                "provider":"MT5","server":"demo","account_mode":"DEMO","symbol":"EURUSD","capture_id":"known"}}
            with patch("cadena_piloto.LAB", root):
                p.write_text(json.dumps(d),encoding="utf8")
                with self.assertRaisesRegex(ValueError,"outside"):
                    intake(p,source)
                d["end_broker_epoch"]=190
                p.write_text(json.dumps(d),encoding="utf8")
                result=intake(p,source)
                self.assertFalse(result["can_simulate_historical"])
                self.assertEqual(set(result["missing_slots"]),REQUIRED)

    def test_f1_cannot_be_joined_to_another_capture_or_to_other_dates(self):
        evidence={"historical_utc_accredited":False, "server_calendar_accredited":False,
                  "intervals":[{"left_broker_epoch":110,"end_broker_epoch":120}],
                  "inventory_count":1,"by_observation":{"SIN_TICKS_EN_HUECO":1}}
        context={"development_identity":{"capture_id":"same"},"broker_interval":[100,200]}
        with patch("cadena_piloto.build_report", return_value=(evidence, "wrong")):
            with self.assertRaisesRegex(ValueError, "captura"):
                coverage_handoff(context)
        with patch("cadena_piloto.build_report", return_value=(evidence, "same")):
            result=coverage_handoff(context)
            self.assertEqual(result["inventory_count"],1)
            self.assertFalse(result["historical_clock_verified"])
            self.assertFalse(result["server_calendar_verified"])
            self.assertNotIn("intervals",result)
            with self.assertRaisesRegex(ValueError, "exceden"):
                coverage_handoff({**context,"broker_interval":[100,115]})

    def test_receipt_does_not_certify_or_auto_open_other_sample(self):
        identity=Identity("MT5","demo","DEMO","EURUSD","capture")
        with TemporaryDirectory() as d:
            path=Path(d)/"proof.txt"
            path.write_bytes(b"example")
            h=sha256(path.read_bytes()).hexdigest()
            items=[Receipt(k,identity,100,200,"proof.txt",h,"dated fixture") for k in sorted(REQUIRED)]
            all_ready=triage(items,root=d,identity=identity,begin=110,end=190)
            self.assertEqual(all_ready["state"],"DOCUMENTARY_REVIEW_REQUIRED")
            self.assertFalse(all_ready["can_simulate_historical"])
            wrong=triage(items,root=d,identity=identity,begin=110,end=201)
            self.assertEqual(set(wrong["missing_slots"]),REQUIRED)
            tampered=Receipt("CLOCK",identity,100,200,"proof.txt","a"*64,"dated fixture")
            self.assertEqual(triage([tampered],root=d,identity=identity,begin=110,end=190)["items"][0]["state"],
                             "MISSING_OR_CHANGED_ATTACHMENT")


class SinteticaEndToEnd(unittest.TestCase):
    def test_synthetic_counts_and_historical_lane_separate(self):
        from importlib.metadata import version, PackageNotFoundError
        from sesiones_civiles import TZDATA_VERSION
        try:
            installed=version("tzdata")
        except PackageNotFoundError:
            installed=None
        if installed!=TZDATA_VERSION:
            self.skipTest("Use isolated requirements-lab.txt")
        observations={"inventory_count":166,"historical_clock_verified":False,"server_calendar_verified":False}
        packet=assemble({"candidates":[{"id":"observado"}]},coverage=observations)
        self.assertEqual(packet["stations"][1]["outputs"]["coverage_observations"],observations)
        self.assertIn("UTC_Y_CALENDARIO_DEL_MISMO_SERVIDOR",packet["stations"][1]["outputs"]["missing"])
        sealed={s["receipt_sha256"] for s in packet["stations"]}
        for s in packet["stations"]:
            self.assertTrue(set(s["parents"]) <= sealed)
            self.assertEqual(s["receipt_sha256"],digest({k:v for k,v in s.items() if k!="receipt_sha256"}))
            self.assertFalse(s["entry_authorized"])
        station0,station1,station2,station3,station4,station5=packet["stations"]
        self.assertEqual(station2["outputs"]["outcomes"],
                         {"RESUELTO":1,"NO_SELECCIONADO":1,"SALIDA_INDETERMINADA":1})
        self.assertEqual(station1["outputs"]["historical_attempts"],0)
        self.assertEqual(station3["status"],"BLOQUEADA")
        self.assertFalse(station4["outputs"]["opened"])
        self.assertEqual(station5["status"],"NO_EMITIDA")
        cfg, units = development_commission()
        self.assertFalse(cfg["provider_tariff_verified"])
        self.assertEqual(units, 7)
        self.assertEqual(station2["outputs"]["commission_in_quote_units"], "7")
        example = next(x for x in station2["outputs"]["ledger"] if x.get("status")=="RESUELTO")
        self.assertEqual(example["net_r"],"193/100")
        metrics = {k:v for k,v in station2["outputs"].items() if k not in
                   {"commission_assumption","commission_in_quote_units"}}
        self.assertEqual(metrics,synthetic_daybook(*demo_fixture()))
