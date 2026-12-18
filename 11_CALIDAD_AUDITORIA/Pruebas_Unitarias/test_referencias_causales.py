"""Adapted from ICT3 test_no_lookahead.py.ref for ICT4 closed-bar structure."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "04_MOTOR_TECNICO/Estructura/BOS"))

from estructura_activa import confirmed_structure


class ReferenciasCausales(unittest.TestCase):
    def test_known_on_exact_close_but_not_before_or_after_cut(self):
        for step in (86400, 14400, 3600, 900):
            with self.subTest(seconds=step):
                closes = (10, 10, 10, 10, 13, 11, 7, 9, 5)
                rows = [
                    {"open_broker_epoch": i * step, "closed_by_broker_epoch": (i + 1) * step, "close": c}
                    for i, c in enumerate(closes)
                ]
                pivots = [
                    {"direction": side, "level": level,
                     "pivot_open_broker_epoch": i * step,
                     "confirmed_closed_by_broker_epoch": (i + 1) * step}
                    for side, level, i in (
                        ("UP", 11, 0), ("DOWN", 6, 1), ("UP", 12, 2),
                        ("DOWN", 8, 3), ("DOWN", 6, 6), ("UP", 10, 7),
                    )
                ]
                want = [(5 * step, "BOS", "CONTINUACION"), (7 * step, "CHoCH", "AVISO_GIRO"),
                        (9 * step, "BOS", "CONFIRMA_GIRO")]
                for n in range(1, len(rows) + 1):
                    actual = [(t, kind, stage) for t, kind, _, stage, _ in
                              confirmed_structure(rows[:n], step, pivots)]
                    self.assertEqual(actual, [event for event in want if event[0] <= n * step])
