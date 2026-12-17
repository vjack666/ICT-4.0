import asyncio
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import puente as p


class Buzon(unittest.TestCase):
    def test_circuito(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(p, "db", Path(tmp)/"prueba.db"):
            for rol in ("Analista", "Riesgo", "Ejecucion", "Auditoria"):
                tarea = "test-" + rol
                with self.assertRaises(ValueError):
                    p.mensaje_ict4(tarea, rol, "CEO", "Sin asignar")
                self.assertTrue(p.mensaje_ict4(tarea, "CEO", rol, "Prueba")["nuevo"])
                self.assertFalse(p.mensaje_ict4(tarea, "CEO", rol, "Prueba")["nuevo"])
                self.assertEqual(p.buzon_ict4(rol)[0]["tarea"], tarea)
                p.mensaje_ict4(tarea, rol, "CEO", "Respuesta simulada")
            self.assertEqual(len(p.buzon_ict4("CEO")), 4)
            self.assertFalse(p.buzon_ict4("CEO", 8))

    def test_limites(self):
        with self.assertRaises(ValueError):
            p.mt5_ict4(cantidad=101)
        with self.assertRaises(ValueError):
            p.mensaje_ict4("test", "Riesgo", "Analista", "ruta incorrecta")


async def diagnostico():
    env = {k:v for k,v in p.os.environ.items() if k in {"WINDIR", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "SYSTEMROOT", "PROGRAMFILES", "PROGRAMDATA", "TEMP", "TMP", "COMSPEC", "PATH", "PATHEXT", "USERNAME", "USERDOMAIN", "PROGRAMFILES(X86)", "PROGRAMW6432"}}
    params = StdioServerParameters(env=env, command=sys.executable, args=[str(Path(p.__file__).resolve())])
    async with stdio_client(params) as (read, write), ClientSession(read, write) as client:
        await client.initialize()
        print([tool.name for tool in (await client.list_tools()).tools])
        for name, args in [("gitlab_ict4", {}), ("mt5_ict4", {"cantidad": 1}),
                           ("buzon_ict4", {"destino": "CEO"})]:
            result = await client.call_tool(name, args)
            print(name, "ERROR" if result.isError else "OK")
            if result.isError:
                raise RuntimeError(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(diagnostico())
