import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from auditar_linaje_sla_d1 import corridor_reason, provenance


class StructuralAuthorityDiagnostic(unittest.TestCase):
    def test_corridor_distinguishes_non_directional_and_missing_levels(self):
        row={"bias":"UNKNOWN","anchor":None,"cap":None,"parent":None}
        self.assertEqual(corridor_reason(row,5),"NO_DIRECTIONAL_STATE")
        self.assertEqual(corridor_reason({**row,"bias":"BEARISH"},5),"MISSING_PARENT_ANCHOR_OR_CAP")

    def test_retained_anchor_remains_unpromoted_and_future_level_rejected(self):
        a={"id":"a","origin":0,"known":2,"level":1.0}
        b={"id":"b","origin":2,"known":3,"level":2.0}
        event={"kind":"BOS","target":b,"protection":a}
        history=[{"cut":3,"mark":None,"anchor":a},{"cut":4,"mark":event,"anchor":a}]
        axis={"cut_to_open":{4:3},"rows":{0:{"close_t":1}}}
        from auditar_linaje_sla_d1 import T
        axis["rows"][0]={T:1}
        result=provenance(history,1,axis)
        self.assertEqual(result["assignment"],"RETAINED")
        self.assertEqual(result["external_authority"],"UNKNOWN")
        with self.assertRaises(ValueError):
            provenance(history,1,{**axis,"cut_to_open":{4:2}})
