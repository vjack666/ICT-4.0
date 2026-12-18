import sys
import unittest
from pathlib import Path
from datetime import datetime,timezone

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from metodologia_causal_c2 import layer, week


def card(i,state,**more):
    d={"t":i,"state":state,"close":1.1,"anchor_id":None,"protected":None,
       "stage":None,"protected_id":None,"extreme_up":None,"extreme_down":None,
       "boundary":None,"boundary_id":None,"warning_now":False,"bias_id":str(i)}
    d.update(more)
    return d


class CausalMovementOverlay(unittest.TestCase):
    def test_uncertainty_and_consolidation_remain_distinct(self):
        rows=[card(1,"UNKNOWN",boundary="UNRESOLVED_GAP"),
              card(2,"UNKNOWN",extreme_up=1.2),
              card(3,"NEUTRAL",extreme_up=1.2,extreme_down=1.0)]
        got=layer(rows,.005)
        self.assertEqual([x["reason"] for x in got],
                         ["unverified_gap","one_side_unconfirmed","known_valid_high_and_low"])
        self.assertEqual(got[-1]["activity"],"CONSOLIDATION_RANGE")

    def test_pullback_preserves_bias_and_close_only_peak(self):
        rows=[card(1,"BULLISH",anchor_id="a",protected=1.0,close=1.2),
              card(2,"BULLISH",anchor_id="a",protected=1.0,close=1.18)]
        self.assertEqual(layer(rows,.005)[1]["activity"],"RETRACEMENT_INTACT")
        self.assertEqual(layer(rows,.005)[1]["bias"],"BULLISH")

    def test_choch_is_not_reversal_and_next_bos_can_confirm(self):
        rows=[card(1,"BULLISH",anchor_id="a",protected=1.0),
              card(2,"TRANSITION",warning_now=True),
              card(3,"BEARISH",anchor_id="b",protected=1.3,stage="CONFIRMA_GIRO")]
        got=layer(rows,.005)
        self.assertEqual(got[1]["activity"],"POSSIBLE_REVERSAL")
        self.assertEqual(got[2]["activity"],"REVERSAL_CONFIRMED")
        self.assertTrue(all(layer(rows[:i],.005)==got[:i] for i in range(1,4)))
        self.assertEqual(got[2]["previous_diagnostic"],got[1]["id"])

    def test_active_protection_rejects_invalid_close(self):
        with self.assertRaises(ValueError):
            layer([card(1,"BULLISH",anchor_id="a",protected=1.2,close=1.1)],.005)

    def test_sunday_and_monday_quote_epochs_share_one_reopen(self):
        epoch=lambda d:int(datetime(2025,4,d,tzinfo=timezone.utc).timestamp())
        self.assertEqual(week(epoch(6)),week(epoch(7)))
        self.assertNotEqual(week(epoch(7)),week(epoch(14)))
