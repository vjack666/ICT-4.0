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


class NeutralFocalGeometryTest(unittest.TestCase):
    def test_only_known_interactions_and_truncation(self):
        from preparar_aceptacion_d1 import geometria_neutral, O, T
        bars=[{O:i,T:i+1,"open":3,"close":3,"high":h,"low":2} for i,h in enumerate([4,5,6,8,6,5,4])]
        bars.extend([{O:7,T:8,"open":3,"close":4,"high":8,"low":2},
                     {O:8,T:9,"open":9,"close":10,"high":11,"low":9},
                     {O:9,T:10,"open":9,"close":7,"high":10,"low":7}])
        self.assertEqual(geometria_neutral(bars[:6]),[])
        level=geometria_neutral(bars)[0]
        self.assertEqual((level["origen"],level["disponible"]),(3,7))
        a,b,c=level["hechos"]
        self.assertTrue(a["mecha"]); self.assertIsNone(a["cruce_entre_cierres"])
        self.assertEqual(b["salto_apertura"],"sube"); self.assertIsNone(b["cuerpo"])
        self.assertEqual(c["cuerpo"],"baja"); self.assertIsNone(c["salto_apertura"])
        for i in range(1,len(bars)+1):
            expect=[dict(p,hechos=[x for x in p["hechos"] if x[T]<=i])
                    for p in geometria_neutral(bars) if p["disponible"]<=i]
            self.assertEqual(geometria_neutral(bars[:i]),expect)
        mirror=[dict(x,high=-x["low"],low=-x["high"],open=-x["open"],close=-x["close"]) for x in bars]
        rev=geometria_neutral(mirror)[0]
        self.assertEqual((rev["lado"],rev["precio"]),("low",-8))
        self.assertEqual(rev["hechos"][1]["salto_apertura"],"baja")
