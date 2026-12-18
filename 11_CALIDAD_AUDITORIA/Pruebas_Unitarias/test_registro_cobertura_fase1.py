import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "10_LABORATORIO/Experimentos/Intradia"))
from registro_cobertura_fase1 import FILES, SCOPE, reconcile


def gap(start, peers):
    return {"preceding_open_broker_epoch": start, "expected_boundary_broker_epoch": start + 900,
            "next_known_boundary_broker_epoch": start + 1800, "seconds_delta": 900,
            "same_boundary_in_other_pairs": peers, "calendar_receipt_sha256": None,
            "status": "SIN_EVIDENCIA_CALENDARIO"}


class TestRegistroCoberturaFase1(unittest.TestCase):
    def setUp(self):
        self.inventory = {"entry_authorized": False, "reports": {"EURUSD": {"M15": {
            "scope": SCOPE.copy(), "gaps": [gap(0, 2), gap(1800, 0)]}}}}
        self.reread = {"account_mode": "DEMO", "read_only": True, "entry_authorized": False,
                       "requested_receipt": FILES[0], "checks": [
                           {"symbol": "EURUSD", "before": 1800, "after": 3600, "endpoint_match": True,
                            "recovered_slots": 0, "state": "HUECO_PERSISTE_CAUSA_NO_ACREDITADA"}]}
        self.ticks = {"account_mode": "DEMO", "entry_authorized": False, "candles_modified": False,
                      "source": FILES[1], "checks": [
                          {"symbol": "EURUSD", "left_broker_epoch": 1800, "right_broker_epoch": 3600,
                           "state": "SIN_TICKS_EN_HUECO", "private_value": 12345}]}

    def run_receipts(self):
        return reconcile(self.inventory, self.reread, self.ticks)

    def test_observation_never_proves_calendar_or_clock(self):
        result = self.run_receipts()
        self.assertEqual(result["by_observation"], {"BORDE_COMPARTIDO_NO_PRUEBA_CIERRE": 1,
                                                    "SIN_TICKS_EN_HUECO": 1})
        self.assertFalse(result["historical_utc_accredited"])
        self.assertFalse(result["server_calendar_accredited"])
        for row in result["intervals"]:
            self.assertIsNone(row["start_utc"])
            self.assertIsNone(row["end_utc"])
            self.assertEqual(row["cause"], "SIN_EVIDENCIA_CALENDARIO")
            self.assertNotIn("private_value", row)

    def test_read_failure_is_not_no_ticks(self):
        self.ticks["checks"][0]["state"] = "TICKS_NO_DISPONIBLES"
        self.assertEqual(self.run_receipts()["intervals"][1]["observation"], "TICKS_NO_DISPONIBLES")

    def test_rejects_duplicates_and_wrong_parent(self):
        orig = copy.deepcopy(self.ticks)
        self.ticks["checks"] *= 2
        with self.assertRaises(ValueError):
            self.run_receipts()
        self.ticks = orig
        self.ticks["source"] = "otro.json"
        with self.assertRaises(ValueError):
            self.run_receipts()

    def test_no_relabel_of_new_calendar_or_newly_recovered_data(self):
        self.reread["checks"][0]["recovered_slots"] = 1
        with self.assertRaises(ValueError):
            self.run_receipts()
        self.reread["checks"][0]["recovered_slots"] = 0
        self.inventory["reports"]["EURUSD"]["M15"]["gaps"][0]["calendar_receipt_sha256"] = "a" * 64
        with self.assertRaises(ValueError):
            self.run_receipts()

    def test_rejects_more_or_fewer_boundaries_and_different_server(self):
        observed = self.ticks["checks"].pop()
        with self.assertRaises(ValueError):
            self.run_receipts()
        self.ticks["checks"].extend((observed, {**observed, "left_broker_epoch": 9}))
        with self.assertRaises(ValueError):
            self.run_receipts()
        self.ticks["checks"].pop()
        self.inventory["reports"]["EURUSD"]["M15"]["scope"]["server"] = "otro"
        with self.assertRaises(ValueError):
            self.run_receipts()
