"""Run a single ForexClub demo capture through ICT4 intake, FVG and local HTML."""
from __future__ import annotations

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[2]
for stage in ("02_INFRAESTRUCTURA/MT5", "03_DATOS_MERCADO/Validacion",
              "03_DATOS_MERCADO/Recoleccion", "04_MOTOR_TECNICO/FVG", "04_MOTOR_TECNICO/Graficos",
              "04_MOTOR_TECNICO/Estructura/BOS"):
    sys.path.insert(0, str(ROOT / stage))

from contrato_velas import FRAMES, MODE, canonical, validate
from forexclub_lectura import snapshot
from grafica_local import graph
from estructura_activa import PROFILE, analyze_structure, event_signature, visible_events
from lectura_fvg import analyze

LOCATIONS = {
    "capture": ("03_DATOS_MERCADO/Snapshots/Local", "velas.json"),
    "analysis": ("06_PRODUCCION/02_Filtrar/Local", "analisis.json"),
    "chart": ("04_MOTOR_TECNICO/Graficos/Local", "grafica.html"),
    "receipt": ("06_PRODUCCION/10_Archivar/Local", "recibo.json"),
}


class RenderedRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.captures = []
        self.parts = {}
        self.frame = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.captures.append(a.get("data-capture-id"))
        elif tag == "section":
            f = a.get("data-frame")
            if f not in FRAMES or f in self.parts:
                raise ValueError("Marco repetido o inválido en el gráfico.")
            self.parts[f] = {"hash": a.get("data-row-sha256"), "bars": [], "structure": [], "reference": (a.get("data-last-choch-level"), a.get("data-last-choch-origin"), a.get("data-last-choch-close-broker"))}
            self.frame = f
        elif tag == "g" and "data-open-broker" in a:
            if self.frame is None:
                raise ValueError("Vela sin marco en el gráfico.")
            self.parts[self.frame]["bars"].append([int(a["data-open-broker"]), *json.loads(a["data-ohlc"])])

        elif tag == "g" and "data-structure" in a:
            if self.frame is None:
                raise ValueError("Estructura sin marco.")
            self.parts[self.frame]["structure"].append((
                a["data-structure"], int(a["data-pivot"]), int(a["data-break"]),
                float(a["data-level"]), float(a["data-close"]), a["data-direction"], a["data-stage"],
            ))

    def handle_endtag(self, tag):
        if tag == "section":
            self.frame = None


def verify_rendered(capture, html, graph_hash, structure=None):
    parsed = RenderedRows()
    parsed.feed(html)
    parsed.close()
    if parsed.captures != [capture["capture_id"]] or set(parsed.parts) != FRAMES.keys():
        raise ValueError("El HTML no conserva la identidad y los cuatro marcos.")
    for frame, part in parsed.parts.items():
        source = capture["frames"][frame]["rows"]
        if (part["bars"] != [[r[k] for k in ("open_broker_epoch", "open", "high", "low", "close")] for r in source]
                or part["hash"] != graph_hash[frame]):
            raise ValueError(f"{frame}: las velas realmente dibujadas no concilian.")
        if structure is not None:
            expected = [event_signature(e) for e in visible_events(structure["frames"][frame])]
            ref = structure["last_choch"][frame]
            ref_fields = (None, None, None) if ref is None else (
                str(ref["event"]["pivot"]["level"]), ref["capture_id"],
                str(ref["event"]["break_closed_by_broker_epoch"]),
            )
            if part["structure"] != expected or part["reference"] != ref_fields:
                raise ValueError(f"{frame}: BOS/CHoCH del motor y grafica no concilian.")
    return {f: len(x["bars"]) for f, x in parsed.parts.items()}


def write_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as out:
            out.write(data)
    except FileExistsError:
        if path.read_bytes() != data:
            raise ValueError(f"Ya existe un archivo distinto: {path.name}. No se reemplazó.")
    if path.read_bytes() != data:
        raise ValueError(f"{path.name}: la verificación de escritura falló.")


def publish_chart_entry(root, entry, artifact):
    """Keep the familiar path current; immutable receipts still reference versioned files."""
    if not entry.resolve().is_relative_to(root):
        raise ValueError("Acceso al gráfico fuera del repositorio.")
    data = artifact.read_bytes()
    old = entry.read_bytes() if entry.exists() else None
    if old == data:
        return
    if old is not None:
        archived = entry.parent / "Historico" / sha256(old).hexdigest() / entry.name
        if not archived.resolve().is_relative_to(root):
            raise ValueError("Ruta de archivo histórico no permitida.")
        write_once(archived, old)
    with NamedTemporaryFile(dir=entry.parent, delete=False) as handle:
        stage = Path(handle.name)
        handle.write(data)
    try:
        observed = entry.read_bytes() if entry.exists() else None
        if observed != old:
            raise ValueError("El acceso cambió durante la actualización; conserva ambas versiones.")
        stage.replace(entry)
    finally:
        stage.unlink(missing_ok=True)
    if entry.read_bytes() != data:
        raise ValueError("El acceso no coincide con el gráfico verificado.")


def persist(capture, root=ROOT):
    root = root.resolve()
    cid = validate(capture)["capture_id"]
    paths = {k: root / folder / cid / name for k, (folder, name) in LOCATIONS.items()}
    if any(not p.resolve().is_relative_to(root) for p in paths.values()):
        raise ValueError("Salida fuera del repositorio.")
    source = paths["capture"]
    write_once(source, canonical(capture) + b"\n")
    reading = analyze(json.loads(source.read_bytes()))
    reading["structure"] = analyze_structure(capture, root)
    analysis_raw = canonical(reading) + b"\n"
    p = paths["analysis"]
    paths["analysis"] = p.parent / PROFILE / sha256(analysis_raw).hexdigest() / p.name
    if not paths["analysis"].resolve().is_relative_to(root):
        raise ValueError("Ruta de analisis no permitida.")
    write_once(paths["analysis"], analysis_raw)
    captured = validate(json.loads(source.read_bytes()))
    loaded_reading = json.loads(paths["analysis"].read_bytes())
    html, graph_hash = graph(captured, loaded_reading, root)
    entry = paths["chart"]
    data = html.encode("utf-8") + b"\n"
    edition = sha256(data).hexdigest()
    for kind in ("chart", "receipt"):
        p = paths[kind]
        paths[kind] = p.parent / "FVG" / edition / p.name
        if not paths[kind].resolve().is_relative_to(root):
            raise ValueError("Salida fuera del repositorio.")
    write_once(paths["chart"], data)
    rendered_count = verify_rendered(captured, paths["chart"].read_text(encoding="utf-8"), graph_hash, loaded_reading["structure"])
    if captured["row_sha256"] != loaded_reading["row_sha256"] or captured["row_sha256"] != graph_hash:
        raise ValueError("No coinciden las filas de fuente, motor y gráfica.")
    receipt = {
        "schema": "ict4.pipeline.receipt/2", "viewer": "Lightweight Charts 5.0.9", "capture_id": cid, "symbol": captured["symbol"],
        "mode": MODE, "entry_authorized": False, "source_server": captured["server"],
        "cutoff_utc_epoch": captured["cutoff_utc_epoch"], "clock": captured["clock"],
        "source_revision": captured["source_revision"],
        "state": "SAME_CAPTURE_VERIFIED", "certification_credit": False,
        "checks": {"canonical_rows_identical": True, "rendered_row_count": rendered_count, "structure_and_reference_identical": True},
        "row_sha256": captured["row_sha256"],
        "structure_profile": PROFILE,
        "structure_counts": {f: {k: len(part[k]) for k in ("breaks", "choch")}
                             for f, part in loaded_reading["structure"]["frames"].items()},
        "events_count": {f: len(loaded_reading["events"][f]) for f in FRAMES},
        "outputs": {k: {"path": p.relative_to(root).as_posix(),
                        "sha256": sha256(p.read_bytes()).hexdigest()}
                    for k, p in paths.items() if k != "receipt"},
    }
    write_once(paths["receipt"], canonical(receipt) + b"\n")
    publish_chart_entry(root, entry, paths["chart"])
    return receipt, paths["receipt"].relative_to(root).as_posix()


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--symbol", default="EURUSD")
    cli.add_argument("--bars", default=32, type=int)
    cli.add_argument("--replay", type=Path, help="Releer velas.json ya guardado, sin abrir MT5.")
    ns = cli.parse_args(argv)
    try:
        head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
        if ns.replay is not None:
            source = ns.replay.resolve(strict=True)
            trusted = (ROOT / LOCATIONS["capture"][0]).resolve()
            if source.name != "velas.json" or not source.is_relative_to(trusted):
                raise ValueError("Selecciona una captura local de ICT4 en Snapshots/Local.")
            received = validate(json.loads(source.read_bytes()))
            if source.parent.name != received["capture_id"]:
                raise ValueError("La carpeta no coincide con la identidad de captura.")
        else:
            received = snapshot(ns.symbol, ns.bars, revision=head)
        receipt, path = persist(received)
        print(json.dumps({**receipt, "receipt_path": path, "chart_entry": f"{LOCATIONS['chart'][0]}/{receipt['capture_id']}/grafica.html"}, ensure_ascii=True))
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
        print(json.dumps({"state": "BLOCKED", "message": str(e), "entry_authorized": False},
                         ensure_ascii=True), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
