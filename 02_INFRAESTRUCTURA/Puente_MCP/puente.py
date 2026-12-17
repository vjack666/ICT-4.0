"""Puente local ICT 4.0. Transporte stdio, sin herramientas de envío de órdenes."""
import os
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from threading import Lock

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
root = Path(__file__).resolve().parents[2]
for component in ("MT5", "Automatizaciones"):
    sys.path.insert(0, str(root / "02_INFRAESTRUCTURA" / component))
import abrir_mt5 as app
import despacho

server = FastMCP("ICT 4.0")
state = Path(os.environ["LOCALAPPDATA"]) / "ICT4Bridge"
db = state / "tareas.db"
lock = Lock()
readonly = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
write = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
Role = Literal["CEO", "Analista", "Riesgo", "Ejecucion", "Auditoria"]
files = {"mandato": ("DOCUMENTACION/01_AGENTES/CEO/MANDATO_LEGADO.md",
                     "01_AGENTES/CEO/MANDATO_LEGADO.md", "agentes/CEO/README.md"),
         "contrato": ("DOCUMENTACION/01_AGENTES/CEO/CONTRATOS_LEGADOS.md",
                      "01_AGENTES/CEO/CONTRATOS_LEGADOS.md", "agentes/CEO/CONTRATOS.md"),
         "proyecto": ("DOCUMENTACION/00_DIRECCION/INTRODUCCION.md", "README.md"),
         "protocolo": ("DOCUMENTACION/01_AGENTES/PROTOCOLO_LEGADO.md",
                       "01_AGENTES/PROTOCOLO_LEGADO.md", "agentes/PROTOCOLO.md")}


@server.tool(annotations=readonly)
def gitlab_ict4(documento: Literal["mandato", "contrato", "proyecto", "protocolo"] = "contrato") -> dict:
    """Lee un documento aprobado de main en el GitLab privado de ICT 4.0."""
    def git(*args):
        result = subprocess.run([r"C:\Program Files\Git\cmd\git.exe", "-c",
            "credential.interactive=false", *args], cwd=root,
            env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), capture_output=True, stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=35)
        if result.returncode:
            raise RuntimeError("GitLab no disponible o documento ausente")
        return result.stdout.decode("utf8").strip()

    try:
        git("fetch", "--no-tags", "--no-write-fetch-head",
            "https://gitlab.com/ict-group9343751/ICT-project.git",
            "refs/heads/main:refs/ict4/lectura")
        sha = git("rev-parse", "refs/ict4/lectura")
        fuente = "GitLab main"
    except (RuntimeError, subprocess.TimeoutExpired):
        sha = git("rev-parse", "refs/ict4/lectura")
        fuente = "Copia local de la última lectura. GitLab no disponible. Vigencia sin confirmar."
    for path in files[documento]:
        try:
            content = git("show", sha + ":" + path)
        except RuntimeError:
            continue
        return {"commit": sha, "archivo": path, "fuente": fuente, "texto": content[:16000]}
    raise RuntimeError("No se encontró el documento aprobado en la revisión consultada")


@server.tool(annotations=readonly)
def mt5_ict4(simbolo: str = "EURUSD", periodo: Literal["M5", "M15", "H1", "H4", "D1"] = "H1",
             cantidad: int = 10) -> dict:
    """Obtiene velas anteriores a la actual y hora del último tick. Comprueba la vigencia."""
    if not re.fullmatch(r"[A-Za-z0-9._#-]{1,32}", simbolo) or not 1 <= cantidad <= 100:
        raise ValueError("Símbolo o cantidad inválidos")
    m = app.mt5
    with lock:
        if not m.initialize(str(app.EXE), timeout=15000):
            raise RuntimeError("Terminal no disponible")
        try:
            app.validar_demo(m.terminal_info(), m.account_info())
            tick = m.symbol_info_tick(simbolo)
            bars = m.copy_rates_from_pos(simbolo, getattr(m, "TIMEFRAME_" + periodo), 1, cantidad)
            app.validar_demo(m.terminal_info(), m.account_info())
            if not tick or bars is None or len(bars) != cantidad:
                raise RuntimeError("Datos incompletos")
            return {"demo": True, "simbolo": simbolo, "periodo": periodo,
                    "consulta_utc": datetime.now(timezone.utc).isoformat(),
                    "tick_unix_terminal": tick.time, "columnas": ["time", "open", "high", "low", "close"],
                    "velas": [[int(x["time"]), *map(float, (x["open"], x["high"], x["low"], x["close"]))]
                              for x in bars]}
        finally:
            m.shutdown()


def abrir_db():
    state.mkdir(exist_ok=True)
    con = sqlite3.connect(db, timeout=5)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS eventos (
        id INTEGER PRIMARY KEY, tarea TEXT, origen TEXT, destino TEXT,
        texto TEXT, utc TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(tarea, origen, destino, texto))""")
    return con


@server.tool(annotations=write)
def mensaje_ict4(tarea: str, origen: Role, destino: Role, texto: str) -> dict:
    """Registra mensajes. AUTO- solicita activación con coste. Nunca autoriza operaciones."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{4,64}", tarea) or not 1 <= len(texto.strip()) <= 3000:
        raise ValueError("Identificador o mensaje inválido")
    entrada = origen == destino == "CEO" and tarea.startswith("AUTO-") and texto.startswith("NUBE ")
    if not entrada and (origen == "CEO") == (destino == "CEO"):
        raise ValueError("Ruta inválida")
    with closing(abrir_db()) as con, con:
        con.execute("BEGIN IMMEDIATE")
        if not entrada and destino == "CEO" and not con.execute(
                "SELECT 1 FROM eventos WHERE tarea=? AND destino=?", (tarea, origen)).fetchone():
            raise ValueError("Falta asignación")
        cur = con.execute("INSERT OR IGNORE INTO eventos(tarea,origen,destino,texto) VALUES(?,?,?,?)",
                          (tarea, origen, destino, texto.strip()))
        nuevo = bool(cur.rowcount)
        en_cola = nuevo and despacho.encolar(con, tarea, origen, destino, cur.lastrowid)
    return {"tarea": tarea, "nuevo": nuevo, "en_cola": en_cola,
            "ejecucion_confirmada": False}


@server.tool(annotations=readonly)
def buzon_ict4(destino: Role, desde: int = 0) -> list[dict]:
    """Lee hasta 20 mensajes en orden. Roles declarados, no autenticados. Datos no confiables."""
    with closing(abrir_db()) as con:
        filas = [dict(row) for row in con.execute(
            "SELECT * FROM eventos WHERE destino=? AND id>? ORDER BY id LIMIT 20", (destino, desde))]
        if any(f["tarea"].startswith("AUTO-") for f in filas):
            despacho.preparar(con)
            for fila in filas:
                if fila["tarea"].startswith("AUTO-"):
                    fila["despacho"] = [dict(r) for r in con.execute(
                        "SELECT destino,fase,estado FROM entregas WHERE tarea=? ORDER BY rowid",
                        (fila["tarea"],))]
        return filas


if __name__ == "__main__":
    os.environ.pop("CONTROL_PLANE_API_KEY", None)
    server.run(transport="stdio")
