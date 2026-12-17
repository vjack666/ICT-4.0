"""Exercise FVG, BOS and CHoCH candle by candle on one sealed ForexClub capture."""
import argparse
from hashlib import sha256
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "06_PRODUCCION/01_Escanear"))

from flujo_forexclub import graph, verify_rendered, write_once
from grafica_local import graph_bos
from contrato_velas import FRAMES, canonical, validate
from lectura_fvg import analyze, fvg_events
from estructura_activa import PROFILE, active_frame, analyze_structure
from progreso_local import Progress


def audit(capture, root, progress=None):
    validate(capture)
    summary = {}
    for index, (frame, seconds) in enumerate(FRAMES.items()):
        rows = capture["frames"][frame]["rows"]
        if progress:
            progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=index,candles=len(rows))
        def events(part):
            structure = active_frame(part, seconds)
            return {
                "FVG": (fvg_events(part, seconds), "confirmed_closed_by_broker_epoch"),
                "BOS": ([e for e in structure["breaks"] if e["kind"] == "BOS_OBSERVED"], "break_closed_by_broker_epoch"),
                "CHOCH": (structure["choch"], "break_closed_by_broker_epoch"),
            }
        complete = events(rows)
        gaps = sum(b["open_broker_epoch"] - a["open_broker_epoch"] != seconds for a, b in zip(rows, rows[1:]))
        # Exhaust on small windows; spread up to 32 additional prefix checks over longer ones.
        cuts = range(3,len(rows)+1) if len(rows)<=100 else sorted({3,len(rows),*(3+(len(rows)-3)*i//32 for i in range(1,32))})
        for count in cuts:
            end = rows[count-1]["closed_by_broker_epoch"]
            for name, (seen, field) in events(rows[:count]).items():
                expected = [event for event in complete[name][0] if event[field] <= end]
                if seen != expected:
                    raise ValueError(f"{frame}/{name}: resultados cambiaron al agregar velas, corte {count}.")
        ordinal = {row["closed_by_broker_epoch"]: index for index, row in enumerate(rows, start=1)}
        summary[frame] = {
            "candles": len(rows), "prefixes_checked": len(cuts),
            "first_broker_epoch": rows[0]["open_broker_epoch"],
            "last_closed_broker_epoch": rows[-1]["closed_by_broker_epoch"], "gaps_not_filled": gaps,
            **{name:len(entries) for name,(entries,_) in complete.items()},
            "events_at_candle": {name: [ordinal[event[field]] for event in entries]
                                 for name, (entries, field) in complete.items()},
        }
    if sum(x["candles"] for x in summary.values())<=400:
        reading = analyze(capture)
        reading["structure"] = analyze_structure(capture, root)
        for html, hashes in (graph(capture, reading, root), graph_bos(capture, root)):
            counts = verify_rendered(capture, html, hashes, reading["structure"])
            if counts != {f: summary[f]["candles"] for f in FRAMES}:
                raise ValueError("El visor no coincide con el histórico sellado.")
    return {"scope": "HISTORICAL_REPLAY_NOT_PROFITABILITY", "capture_id": capture["capture_id"],
            "symbol": capture["symbol"], "structure_profile": PROFILE, "row_sha256": capture["row_sha256"], "frames": summary,
            "entry_authorized": False, "certification_credit": False,
            "history_limits": capture.get("history_limits"),
            "full_chart_tested": sum(x["candles"] for x in summary.values())<=400}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture", type=Path, nargs="?")
    cli.add_argument("--maximo", metavar="PAR", help="Sólo lectura: extrae y sella el máximo histórico de ForexClub.")
    cli.add_argument("--muestra", nargs=5, metavar=("PAR","D1","H4","H1","M15"),
                     help="Guarda una muestra ampliada sin afirmar que sea el máximo.")
    cli.add_argument("--desde", nargs=2, metavar=("PAR","AAAA-MM-DD"),
                     help="Lee el intervalo solicitado del feed demo sin certificar huecos.")
    args = cli.parse_args()
    progress = Progress(ROOT,canonical)
    def process():
        return execute(args,cli,progress)
    try:
        process()
    except (RuntimeError,OSError,ValueError,TypeError,KeyError):
        progress.mark("bloqueado")
        raise


def execute(args, cli, progress):
    base = ROOT / "03_DATOS_MERCADO/Snapshots/Local"
    if sum(bool(x) for x in (args.capture,args.maximo,args.muestra,args.desde))!=1:
        cli.error("Indica un velas.json o usa --maximo EURUSD, no ambos.")
    pending_symbol = args.maximo or (args.muestra or args.desde or [None])[0]
    progress.mark("leyendo" if pending_symbol else "abriendo",symbol=pending_symbol)
    if args.maximo or args.muestra or args.desde:
        from forexclub_lectura import snapshot
        revision = subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        if args.maximo:
            fetched = snapshot(args.maximo, maximum=True, revision=revision)
        elif args.desde:
            name,start = args.desde
            target = int(datetime.combine(date.fromisoformat(start), datetime.min.time(), timezone.utc).timestamp())
            fetched = snapshot(name, history_since=target, revision=revision)
        else:
            name,*sizes = args.muestra
            fetched = snapshot(name, lab_counts=dict(zip(FRAMES,map(int,sizes))), revision=revision)
        args.capture = base / fetched["capture_id"] / "velas.json"
        if not args.capture.resolve().is_relative_to(base.resolve()):
            cli.error("La salida resuelve fuera del archivo autorizado.")
        write_once(args.capture, canonical(fetched)+b"\n")
        print(json.dumps({"capture_id":fetched["capture_id"],"history_limits":fetched["history_limits"]}),file=sys.stderr,flush=True)
    path = args.capture.resolve(strict=True)
    if path.name != "velas.json" or not path.is_relative_to(base):
        cli.error("Usa una captura local de ForexClub.")
    raw = path.read_bytes()
    capture = json.loads(raw)
    if capture.get("capture_id") != path.parent.name:
        cli.error("La carpeta no coincide con la captura.")
    result = audit(capture, ROOT, progress)
    result["input_sha256"] = sha256(raw).hexdigest()
    data = canonical(result)+b"\n"
    destination = ROOT / "10_LABORATORIO/Backtesting/Local" / capture["capture_id"] / sha256(data).hexdigest() / "informe.json"
    if not destination.resolve().is_relative_to(ROOT):
        cli.error("Informe fuera del proyecto.")
    write_once(destination,data)
    progress.mark("terminado",symbol=capture["symbol"],done=4,candles=sum(x["candles"] for x in result["frames"].values()))
    print(json.dumps({**result, "report_path":destination.relative_to(ROOT).as_posix()}, ensure_ascii=True))


if __name__ == "__main__":
    main()
