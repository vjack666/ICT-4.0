import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from adjudicar_proteccion_recruce import decision,survives_wick,RECROSS


class ProtectionRecrossTest(unittest.TestCase):
    def test_unchanged_vs_reanchored_continuation(self):
        old={"level":11,"direction":"UP","known_at":1}
        newer={**old,"level":10.8,"known_at":3}
        self.assertEqual(decision(RECROSS,"BEARISH","DOWN",old,old,True,True,"CONTINUACION",False),
                          "CONTINUACION_CON_MISMA_PROTECCION_CANDIDATA")
        self.assertEqual(decision(RECROSS,"BEARISH","DOWN",old,newer,True,True,"CONTINUACION",False),
                          "CONTINUACION_REANCLARIA_CANDIDATA")
        self.assertEqual(decision(RECROSS,"BEARISH","DOWN",old,newer,True,False,"CONTINUACION",False),
                          "NUEVO_ANCLAJE_NO_PROBADO_EN_LA_VELA")

    def test_wick_touch_and_future_level_not_certified(self):
        c={"open_broker_epoch":7,"high":11,"low":9}
        p={"level":11,"direction":"UP","known_at":6}
        self.assertFalse(survives_wick(c,"BEARISH",p))
        self.assertTrue(survives_wick(c,"BEARISH",{**p,"level":11.1}))
        self.assertIsNone(survives_wick(c,"BEARISH",{**p,"known_at":8}))
        self.assertTrue(survives_wick(c,"BULLISH",{"level":8.9,"direction":"DOWN","known_at":7}))

    def test_transition_does_not_create_direction_or_protection(self):
        self.assertEqual(decision(RECROSS,"TRANSITION","UP",None,None,None,None,None,True),
                          "GIRO_EN_ESPERA_DE_CONFIRMACION_ESTRUCTURAL")
        self.assertEqual(decision("REOPEN_JUMP_NO_RECROSS","BEARISH","DOWN",None,None,True,True,
                                  "CONTINUACION",False),"NO_RECRUCE_OBSERVADO")
