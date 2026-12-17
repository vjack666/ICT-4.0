import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import despacho as d
import puente as p


class Despacho(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(p, "db", Path(tmp)/"prueba.db"))
        self.con = sqlite3.connect(p.db)
        self.addCleanup(self.con.close)

    def test_circuito(self):
        t = "AUTO-P01"
        def enviar(a, b, texto):
            return p.mensaje_ict4(t, a, b, texto)["en_cola"]
        self.assertTrue(enviar("CEO", "CEO", "NUBE prueba"))
        self.assertFalse(enviar("CEO", "CEO", "NUBE prueba"))
        roles = list(d.CANALES)[1:]
        for rol in roles:
            self.assertTrue(enviar("CEO", rol, "revisión"))
        for rol in roles:
            self.assertEqual(enviar(rol, "CEO", "respuesta"), rol == roles[-1])
        self.assertFalse(enviar(roles[-1], "CEO", "otra respuesta"))
        llamadas = []
        def post(url, **kw):
            llamadas.append(url)
            self.assertNotIn("NUBE prueba", kw["json"]["input"])
            return httpx.Response(200, json={"agent_trigger_run_id":"apirun_test"})
        while d.procesar(self.con, "test", post):
            pass
        self.assertEqual(len(llamadas), 6)
        self.assertEqual(len(set(llamadas)), 5)

    def test_incierto_no_reintenta(self):
        p.mensaje_ict4("AUTO-1", "CEO", "Riesgo", "prueba")
        def fallo(*a, **kw):
            raise httpx.ReadTimeout("test")
        self.assertTrue(d.procesar(self.con, "test", fallo))
        self.assertFalse(d.procesar(self.con, "test", fallo))
        self.assertEqual(self.con.execute("SELECT estado FROM entregas").fetchone()[0], "incierto")

    def test_pasivo(self):
        self.assertFalse(p.mensaje_ict4("P001","CEO","Analista","consulta")["en_cola"])
        self.assertFalse(d.procesar(self.con, "test"))
        with self.assertRaises(ValueError):
            p.mensaje_ict4("AUTO-1","CEO","CEO","sin marca")
