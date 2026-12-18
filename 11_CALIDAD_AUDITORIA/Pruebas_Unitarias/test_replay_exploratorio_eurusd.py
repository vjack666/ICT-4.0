import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos/Intradia"))
from replay_exploratorio import as_hypothesis, validated_tape, sealed_bytes
from hashlib import sha256


class ReplayExploratorioTests(unittest.TestCase):
    def test_both_offsets_keep_ticks_in_order_but_change_the_clock(self):
        first, second = 1791564300000, 1791564300123
        self.assertEqual((as_hypothesis(second,2)-as_hypothesis(first,2)).microseconds,123000)
        self.assertEqual((as_hypothesis(first,2)-as_hypothesis(first,3)).total_seconds(),3600)
        with self.assertRaises(ValueError):
            as_hypothesis(first,0)

    def test_no_gap_or_backward_tick_can_be_simulated(self):
        rows=[[0,1000,1000000,1.00001,1.00002,0],[1,1900,1900000,1.00002,1.00003,0]]
        self.assertEqual(len(validated_tape(rows,1000,2800,2)),2)
        with self.assertRaisesRegex(ValueError,"cobertura"):
            validated_tape(rows[:1],1000,2800,2)
        with self.assertRaisesRegex(ValueError,"fuera"):
            validated_tape([[0,*rows[1][1:]],[1,*rows[0][1:]]],1000,2800,2)

    def test_ambiguous_quotes_and_modified_receipt_are_rejected(self):
        rows=[[0,1000,1000000,1.00001,1.00002,0],[1,1000,1000000,1.00002,1.00003,0]]
        with self.assertRaisesRegex(ValueError,"ambigua"):
            validated_tape(rows,1000,1900,1)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"input"
            digest=sha256(b"original").hexdigest()
            p.write_bytes(b"original")
            self.assertEqual(sealed_bytes(p,digest),b"original")
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                sealed_bytes(p,digest)
