"""Draw BOS on a saved ForexClub capture, without connecting to MT5."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
for path in ("03_DATOS_MERCADO/Validacion", "04_MOTOR_TECNICO/Estructura/BOS"):
    sys.path.insert(0, str(ROOT / path))

from grafica_local import graph_bos


def render(source, root=ROOT):
    root = root.resolve()
    source = source.resolve(strict=True)
    expected = root / "03_DATOS_MERCADO/Snapshots/Local"
    if source.name != "velas.json" or not source.is_relative_to(expected):
        raise ValueError("Usa una captura local guardada en Snapshots/Local.")
    captured = json.loads(source.read_bytes())
    page, hashes = graph_bos(captured, root)
    if source.parent.name != captured["capture_id"]:
        raise ValueError("La carpeta no coincide con la identidad de captura.")
    data = page.encode("utf-8") + b"\n"
    digest = sha256(data).hexdigest()
    path = root / "04_MOTOR_TECNICO/Graficos/Local" / captured["capture_id"] / "BOS" / digest / "estructura_interactiva.html"
    if not path.resolve().is_relative_to(root):
        raise ValueError("Ruta de salida no permitida.")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as handle:
            handle.write(data)
    except FileExistsError:
        pass
    if path.read_bytes() != data:
        raise ValueError("El gráfico existente es distinto; no se reemplazó.")
    return {"artifact": path.relative_to(root).as_posix(), "sha256": digest, "row_sha256": hashes,
            "capture_id": captured["capture_id"], "entry_authorized": False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture", type=Path)
    cli.add_argument("--interactivo", action="store_true", help=argparse.SUPPRESS)
    ns = cli.parse_args()
    try:
        print(json.dumps(render(ns.capture), ensure_ascii=True))
    except (OSError, ValueError) as exc:
        print(json.dumps({"state": "BLOCKED", "message": str(exc), "entry_authorized": False}),
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
