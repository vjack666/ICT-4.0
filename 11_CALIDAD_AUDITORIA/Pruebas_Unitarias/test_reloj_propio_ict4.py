from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from reloj_propio import check_refs, offset, samples


class TestRelojPropio(unittest.TestCase):
    def test_native_samples_allow_localized_decimal_but_not_error(self):
        self.assertEqual(samples("18:30:00, -00.0444781s\n18:30:01, +00,0500000s\n18:30:02, error: 0x1"),[-.0444781,.05])
    def test_requires_a_coherent_public_witness(self):
        self.assertEqual(check_refs({"a":[-.05,-.04,-.06],"b":[]}),{"a":-50})
        with self.assertRaises(ValueError):
            check_refs({"a":[.6]*3,"b":[-.6]*3})
        with self.assertRaises(ValueError):
            check_refs({"a":[0.,0.]})
    def test_fresh_ticks_identify_observed_offset(self):
        for h in (0,2,3):
            x=1700000000000
            self.assertEqual(offset([(x+h*3600000,x+1,x+21),
                                     (x+1000+h*3600000,x+1002,x+1022)]),h)
    def test_stale_out_of_order_or_clock_change_invalidate(self):
        x=1700000000000
        for rows in ([(x+7200000,x,x+10)]*2,
                     [(x+7190000,x,x+10),(x+7190001,x+2,x+12)],
                     [(x+7200000,x,x+501),(x+7201000,x+1000,x+1002)],
                     [(x+7200000,x,x+10),(x+10801000,x+1000,x+1010)]):
            with self.assertRaises(ValueError):
                offset(rows)
