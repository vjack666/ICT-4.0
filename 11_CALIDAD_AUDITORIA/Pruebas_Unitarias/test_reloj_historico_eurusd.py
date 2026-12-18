from datetime import datetime
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from contrastar_reloj_historico import comparison


def observed(name, field, raw_label):
    return {"sample":name, "ordered":True, "ticks":10,
            field:int(datetime.fromisoformat(raw_label).timestamp()*1000)}


class HistoricalClock(unittest.TestCase):
    def test_published_reopen_does_not_certify_demo(self):
        row=observed("CAMBIO_REAPERTURA","first_raw_broker_epoch_ms","2026-11-02T00:00:03+00:00")
        r=comparison(row)
        self.assertEqual(r["difference_seconds"],3)
        self.assertEqual(r["status"],"COMPATIBLE_NO_CERTIFICADO")
        self.assertFalse(r["certified"])

    def test_public_close_conflict_is_not_silently_accepted(self):
        row=observed("POST_NOV01_CIERRE","last_raw_broker_epoch_ms","2026-11-06T22:58:59+00:00")
        r=comparison(row)
        self.assertEqual(r["difference_seconds"],-3661)
        self.assertEqual(r["status"],"NO_COINCIDE")
        self.assertFalse(r["certified"])

    def test_missing_or_unordered_tick_is_not_calendar_evidence(self):
        self.assertEqual(comparison({"sample":"PRE_NOV01_CIERRE","ticks":0,"ordered":False})["status"],
                         "SIN_EVIDENCIA")
