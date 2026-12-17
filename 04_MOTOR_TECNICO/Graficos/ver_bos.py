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


VENDOR = "04_MOTOR_TECNICO/Graficos/Dependencias/lightweight-charts/5.0.9"
LIB_HASH = "e6bd6516d9ab9cb897c0d6438e3fe1126f2fdce07e68c23836e84d527de81f52"
NOTICE_HASH = "f76c6afab94884448f0426e30d6e9d555ca7247894cd3484e477d2f87513036e"


def embed_interactive(page):
    # Resolve the adapter assets from the checkout, not the private input path.
    library = (ROOT / VENDOR / "lightweight-charts.standalone.production.js").read_bytes()
    notice = (ROOT / VENDOR / "NOTICE").read_bytes()
    if sha256(library).hexdigest() != LIB_HASH or sha256(notice).hexdigest() != NOTICE_HASH:
        raise ValueError("La biblioteca local o su aviso no coincide con la versión aprobada.")
    adapter = Path(__file__).with_name("bos_interactivo.js").read_text(encoding="utf-8")
    scripts = [library.decode("utf-8"), adapter]
    if any("</script" in script.lower() for script in scripts):
        raise ValueError("El código no puede incrustarse de forma segura en el HTML.")
    from html import escape
    policy = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'"
    csp = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
    attribution = (f'<footer><pre>{escape(notice.decode("utf-8"))}</pre>'
                   '<a href="https://www.tradingview.com/">TradingView</a></footer>')
    return page.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + csp, 1).replace(
        "</main></html>",
        "</main>" + attribution + "".join(f"<script>{script}\n</script>" for script in scripts) + "</html>",
        1,
    )


def render(source, root=ROOT, *, interactive=False):
    root = root.resolve()
    source = source.resolve(strict=True)
    expected = root / "03_DATOS_MERCADO/Snapshots/Local"
    if source.name != "velas.json" or not source.is_relative_to(expected):
        raise ValueError("Usa una captura local guardada en Snapshots/Local.")
    captured = json.loads(source.read_bytes())
    page, hashes = graph_bos(captured)
    if source.parent.name != captured["capture_id"]:
        raise ValueError("La carpeta no coincide con la identidad de captura.")
    if interactive:
        page = embed_interactive(page)
    data = page.encode("utf-8") + b"\n"
    digest = sha256(data).hexdigest()
    path = root / "04_MOTOR_TECNICO/Graficos/Local" / captured["capture_id"] / "BOS" / digest / ("estructura_interactiva.html" if interactive else "estructura.html")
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
    cli.add_argument("--interactivo", action="store_true", help="Añade zoom local, sin cargar datos de Internet.")
    ns = cli.parse_args()
    try:
        print(json.dumps(render(ns.capture, interactive=ns.interactivo), ensure_ascii=True))
    except (OSError, ValueError) as exc:
        print(json.dumps({"state": "BLOCKED", "message": str(exc), "entry_authorized": False}),
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
