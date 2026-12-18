import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from auditar_embudo_estructura import strip_daily, initial, advance


class SetupInputAblationTests(unittest.TestCase):
    def test_strip_preserves_other_events_and_does_not_mutate_inputs(self):
        events=[{"frame":"D1","kind":"STRUCTURE"},{"frame":"H4","kind":"GAP"},
                {"frame":"H1","kind":"CANDLE"},{"frame":"M15","kind":"CANDLE"}]
        bars={f:{"close":1} for f in ("D1","H1","M15")}
        ev,rows=strip_daily(events,bars)
        self.assertEqual(ev,events[1:])
        self.assertEqual(list(rows),["H1","M15"])
        self.assertEqual(len(events),4)
        self.assertIn("D1",bars)
        self.assertEqual(initial("EURUSD")["daily"]["bias"],"UNKNOWN")
