import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from validar_ciego_reaperturas import geometry


def row(side="UP", *, prior=9, opening=11, low=10, high=13, close=12, known=6):
    return {"side":side,"previous_t":7,"previous_close":prior,"known":known,"level":10,
            "t":19,"bar":{"open_broker_epoch":9,"open":opening,"low":low,"high":high,"close":close}}


class BlindOpeningGeometryTest(unittest.TestCase):
    def test_open_beyond_touch_vs_recross(self):
        self.assertEqual(geometry(row()),"APERTURA_MAS_ALLA_SIN_RECRUCE")
        self.assertEqual(geometry(row(low=9)),"APERTURA_MAS_ALLA_CON_RECRUCE_OBSERVABLE")
        self.assertEqual(geometry(row("DOWN",prior=11,opening=9,low=7,high=11,close=8)),
                         "APERTURA_MAS_ALLA_CON_RECRUCE_OBSERVABLE")

    def test_valid_cross_inside_and_wick_without_close(self):
        self.assertEqual(geometry(row(opening=9,low=8)),"CRUCE_DENTRO_DE_VELA")
        self.assertEqual(geometry(row(opening=9,low=8,close=10)),"SIN_CIERRE_MAS_ALLA")

    def test_timing_and_bar_invalid(self):
        self.assertEqual(geometry(row(known=10)),"INSUFICIENTE_TIEMPO")
        with self.assertRaises(ValueError):
            geometry(row(low=12,high=10))
