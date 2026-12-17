from pathlib import Path
from hashlib import sha1, sha256
import ast
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "DOCUMENTACION/10_LABORATORIO/Migracion_ICT3"


class FuentesMigradas(unittest.TestCase):
    def test_inventario_y_huella_de_cada_referencia(self):
        refs = json.loads((DOC / "MANIFIESTO_BASE_ICT4.json").read_bytes())
        inventory = json.loads((DOC / "INVENTARIO_GITHUB_ICT4.json").read_bytes())
        branches = {(repo["repo"], branch["branch"]): branch["sha"]
                    for repo in inventory["repos"] for branch in repo["heads"]}
        self.assertFalse(refs["active"])
        self.assertGreater(len(refs["items"]), 0)
        seen = set()
        for ref in refs["items"]:
            with self.subTest(path=ref["destination"]):
                p = (ROOT / ref["destination"]).resolve(strict=True)
                self.assertTrue(p.is_relative_to(ROOT))
                self.assertEqual(p.suffix, ".ref")
                self.assertTrue(p.parent.name.startswith("Fuentes_"))
                self.assertNotIn(p, seen)
                seen.add(p)
                raw = p.read_bytes()
                self.assertEqual(len(raw), ref["bytes"])
                self.assertFalse({c for c in raw if c < 32 and c not in (9, 10, 13)})
                self.assertEqual(sha256(raw).hexdigest(), ref["sha256"])
                blob_header = b"blob " + str(len(raw)).encode() + b"\x00"
                self.assertEqual(sha1(blob_header + raw).hexdigest(), ref["blob"])
                self.assertEqual(ref["commit"], branches[ref["repo"], ref["ref"]])
                self.assertEqual(ref["state"], "REFERENCE_NOT_ACTIVE")

    def test_python_promotion_register_covers_every_original(self):
        catalog = (DOC / "CATALOGO_FUENTES_MIGRADAS.md").read_text(encoding="utf-8")
        register = catalog.split("| Original | Estado | Destino adaptado | Evidencia o siguiente paso |", 1)[1]
        manifest = json.loads((DOC / "MANIFIESTO_BASE_ICT4.json").read_bytes())
        expected = {
            (ROOT / r["destination"]).resolve()
            for r in manifest["items"] if r["destination"].endswith(".py.ref")
        }
        seen = set()
        for line in register.splitlines():
            match = re.match(r"^\| \[[^]]+\.py\.ref\]\(([^)]+)\) \| .([A-Z_]+). \| (.*?) \| (.+) \|$", line)
            if not match:
                continue
            ref, state, destination, evidence = match.groups()
            original = (DOC / ref).resolve()
            self.assertNotIn(original, seen)
            seen.add(original)
            self.assertIn(state, {"ACTIVO_LOCAL", "PRUEBA_ADAPTADA", "POR_EVALUAR", "REFERENCIA_LAB"})
            self.assertTrue(evidence.strip())
            if state != "POR_EVALUAR":
                target = re.fullmatch(r"\[[^]]+\]\(([^)]+)\)", destination)
                self.assertIsNotNone(target)
                self.assertTrue((DOC / target[1]).resolve().is_file())
            if state == "REFERENCIA_LAB":
                self.assertIn("10_LABORATORIO/Experimentos/", destination)
            if state == "PRUEBA_ADAPTADA":
                self.assertIn("11_CALIDAD_AUDITORIA/", destination)
        self.assertEqual(seen, expected)

    def test_fuentes_python_no_ejecutables_ni_envio_de_ordenes(self):
        refs = json.loads((DOC / "MANIFIESTO_BASE_ICT4.json").read_bytes())
        order_calls = {"order_send", "ordersend", "send_order", "place_order", "execute_trade"}
        for ref in refs["items"]:
            if not ref["path"].endswith(".py"):
                continue
            with self.subTest(path=ref["destination"]):
                p = ROOT / ref["destination"]
                self.assertTrue(p.name.endswith(".py.ref"))
                body = p.read_text(encoding="utf-8-sig")
                tree = ast.parse(body)
                calls = {str(getattr(n.func, "attr", "") or getattr(n.func, "id", "")).lower()
                         for n in ast.walk(tree) if isinstance(n, ast.Call)}
                self.assertFalse(calls & order_calls)
                self.assertEqual(bool(re.search(r"\bM[15]\b", body)), ref["mentions_legacy_timeframes"])


if __name__ == "__main__":
    unittest.main()
