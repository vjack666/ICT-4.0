import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"04_MOTOR_TECNICO/Multitemporal/D1"))
from contexto_diario import contexto_diario


class ContextoDiarioTest(unittest.TestCase):
    def setUp(self):
        self.daily={"high":{"level":12,"object_id":"h","origin":10,"known_at":20},
                    "low":{"level":8,"object_id":"l","origin":25,"known_at":35},
                    "last_close":{"known_at":40},"gap":None,"status":"SUFICIENTE","bias":"UP"}
        self.structure={"last_bos":{"direction":"UP","id":"b","known":40}, "last_choch":None}

    def test_reads_two_confirmed_daily_extremes_and_one_shared_cut(self):
        result=contexto_diario(self.daily,self.structure,50)
        self.assertEqual((result["status"],result["bias"]),("VIGENTE","UP"))
        self.assertEqual(result["applies_to"],["H4","H1","M15"])
        self.assertEqual(result["range"]["low"]["known_at"],35)
        self.assertEqual(result["cut"],50)
        self.assertFalse(result["entry_authorized"])

    def test_gap_keeps_reference_but_not_verified_direction_or_range(self):
        self.daily.update(gap={"known_at":45},status="CONTEXTO_INSUFICIENTE",bias="UNKNOWN")
        result=contexto_diario(self.daily,self.structure,50)
        self.assertEqual(result["status"],"REFERENCIA_NO_VERIFICADA")
        self.assertIsNone(result["bias"])
        self.assertIsNone(result["range"])
        self.assertEqual((result["reference_bias"],result["reference_range"]["high"]["level"]),("UP",12))

    def test_choch_is_not_a_confirmed_regime_and_no_future_is_allowed(self):
        self.structure["last_choch"]={"direction":"DOWN","id":"c","known":50}
        self.daily["bias"]="TURN_PENDING_DOWN"
        result=contexto_diario(self.daily,self.structure,50)
        self.assertEqual(result["status"],"GIRO_PENDIENTE")
        self.assertIsNone(result["bias"])
        self.assertEqual(result["last_choch"]["id"],"c")
        with self.assertRaises(ValueError):
            contexto_diario(self.daily,self.structure,49)
