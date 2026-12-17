"""Explicit offline replay of selected synthetic ICT2 assertions; not production."""
import ast
from hashlib import sha256
import json
import runpy
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "DOCUMENTACION/10_LABORATORIO/Migracion_ICT3/MANIFIESTO_BASE_ICT4.json"
FILES = {
    "engine/market_object.py", "engine/lineage.py", "engine/relations.py",
    "engine/detectors/fvg.py", "engine/detectors/ob.py",
    "tests/test_phase_c_detectors.py", "tests/test_fvg_ob_relations.py", "tests/test_phase_d_lineage.py",
}
IMPORTS = {"__future__", "dataclasses", "enum", "uuid", "typing", "engine"}
BLOCKED = {
    "open", "exec", "eval", "compile", "__import__", "system", "popen", "order_send",
    "ordersend", "getenv", "connect", "write_text", "write_bytes",
}


def replay() -> int:
    sys.dont_write_bytecode = True
    manifest = json.loads(MANIFEST.read_bytes())
    records = {r["path"]: r for r in manifest["items"]
               if r["repo"] == "vjack666/ict2.0" and r["ref"] == "main" and r["path"] in FILES}
    if records.keys() != FILES:
        raise ValueError("El conjunto de módulos ICT2 no está completo.")
    with tempfile.TemporaryDirectory(prefix="ict4-ict2-synthetic-") as directory:
        tmp = Path(directory)
        for relative, r in records.items():
            source = (ROOT / r["destination"]).resolve(strict=True)
            if not source.is_relative_to(ROOT) or source.suffix != ".ref":
                raise ValueError(f"Ruta de referencia inválida: {relative}")
            raw = source.read_bytes()
            if sha256(raw).hexdigest() != r["sha256"]:
                raise ValueError(f"Hash distinto: {relative}")
            for n in ast.walk(ast.parse(raw)):
                if isinstance(n, ast.Import):
                    if any(x.name.split(".")[0] not in IMPORTS for x in n.names):
                        raise ValueError(f"Import fuera del conjunto de laboratorio: {relative}")
                elif isinstance(n, ast.ImportFrom):
                    if (n.module or "").split(".")[0] not in IMPORTS:
                        raise ValueError(f"Import fuera del conjunto de laboratorio: {relative}")
                elif isinstance(n, ast.Call):
                    func = getattr(n.func, "id", "") or getattr(n.func, "attr", "")
                    if func.lower() in BLOCKED:
                        raise ValueError(f"Llamada fuera del conjunto de laboratorio: {relative}")
            dest = tmp / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        sys.path.insert(0, str(tmp))
        try:
            total = 0
            for relative in sorted(p for p in FILES if p.startswith("tests/")):
                module = runpy.run_path(str(tmp / relative))
                for name, test in sorted(module.items()):
                    if name.startswith("test_") and callable(test):
                        test()
                        total += 1
                        print(f"PASS {name}")
        finally:
            sys.path.remove(str(tmp))
    if total != 19:
        raise RuntimeError(f"Se esperaban 19 casos; se ejecutaron {total}.")
    print(f"ICT 2.0: {total} casos sintéticos offline aprobados.")
    return 0


if __name__ == "__main__":
    sys.exit(replay())
