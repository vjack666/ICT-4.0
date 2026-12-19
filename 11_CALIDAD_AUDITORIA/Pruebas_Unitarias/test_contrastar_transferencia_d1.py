import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO"/"Experimentos"))
from contrastar_transferencia_d1 import severity
from adjudicar_episodios_d1 import O,T
from contrastar_msg_exploratorio_d1 import reciprocal_rows


class TransferEvidenceTests(unittest.TestCase):
    def test_inverted_prices_preserve_protection_interaction_times(self):
        rows=[{O:i,T:i+1,"open":o,"high":max(o,c)+1,"low":lo,"close":c}
              for i,(o,lo,c) in enumerate([(11,6,7),(11,10,11),(11,9,11),(11,8,9),(9,8,9)])]
        expected={"opening_beyond":[5],"closing_beyond":[4,5],"wick_only":[3]}
        self.assertEqual(severity(rows,{"side":"DOWN","level":10},1),expected)
        self.assertEqual(severity(reciprocal_rows(rows),{"side":"UP","level":.1},1),expected)

    def test_untouched_historical_level_is_not_current_authority_evidence(self):
        rows=[{O:8,T:9,"open":13,"high":14,"low":12,"close":13}]
        out=severity(rows,{"side":"DOWN","level":10},7)
        self.assertEqual(out,{"opening_beyond":[],"closing_beyond":[],"wick_only":[]})
