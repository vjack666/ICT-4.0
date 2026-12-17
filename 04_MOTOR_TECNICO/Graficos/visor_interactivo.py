"""Shared offline TradingView viewer used by all ICT4 charts."""
from hashlib import sha256
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

VENDOR = "04_MOTOR_TECNICO/Graficos/Dependencias/lightweight-charts/5.0.9"
LIB_HASH = "e6bd6516d9ab9cb897c0d6438e3fe1126f2fdce07e68c23836e84d527de81f52"
NOTICE_HASH = "f76c6afab94884448f0426e30d6e9d555ca7247894cd3484e477d2f87513036e"


def embed_interactive(page):
    # Resolve the adapter assets from the checkout, not the private input path.
    library = (ROOT / VENDOR / "lightweight-charts.standalone.production.js").read_bytes()
    notice = (ROOT / VENDOR / "NOTICE").read_bytes()
    if sha256(library).hexdigest() != LIB_HASH or sha256(notice).hexdigest() != NOTICE_HASH:
        raise ValueError("La biblioteca local o su aviso no coincide con la versión aprobada.")
    adapter = Path(__file__).with_name("velas_interactivas.js").read_text(encoding="utf-8")
    geometry = Path(__file__).with_name("capas_geometricas.js").read_text(encoding="utf-8")
    scripts = [library.decode("utf-8"), geometry, adapter]
    if any("</script" in script.lower() for script in scripts):
        raise ValueError("El código no puede incrustarse de forma segura en el HTML.")
    policy = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'"
    csp = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
    attribution = (f'<footer><pre>{escape(notice.decode("utf-8"))}</pre>'
                   '<a href="https://www.tradingview.com/">TradingView</a></footer>')
    html = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + csp, 1).replace(
        "</main></html>",
        "</main>" + attribution + "".join(f"<script>{script}\n</script>" for script in scripts) + "</html>",
        1,
    )
    if "Content-Security-Policy" not in html or html == page:
        raise ValueError("No se pudo aplicar la plantilla del visor compartido.")
    return html
