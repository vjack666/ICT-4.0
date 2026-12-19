import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO"/"Experimentos"))
from revision_ciega_hsi04 import validate_acceptance_fields


class BlindAcceptanceTest(unittest.TestCase):
    def test_neutral_uncertainty_is_valid(self):
        validate_acceptance_fields({"cases":{"F-12345678":{
            "phase":"INDETERMINADO","direction":"INDETERMINADA","authority_change":"INDETERMINADO",
            "known_protection":None}}})

    def test_unsupported_category_and_unstamped_price_are_invalid(self):
        case={"phase":"CONTINUACION","direction":"ALCISTA","authority_change":"PROMUEVE","known_protection":1.25}
        with self.assertRaises(ValueError):
            validate_acceptance_fields({"cases":{"F-12345678":case}})
        case["known_protection"]=None
        case["authority_change"]="REEMPLAZA_POR_EDAD"
        with self.assertRaises(ValueError):
            validate_acceptance_fields({"cases":{"F-12345678":case}})
