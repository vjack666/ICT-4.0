"""Exercise FVG, BOS and CHoCH candle by candle on one sealed ForexClub capture."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "06_PRODUCCION/01_Escanear"))

from flujo_forexclub import graph, verify_rendered
from grafica_local import graph_bos
from contrato_velas import FRAMES, validate
from lectura_fvg import analyze, fvg_events
from bos_observacion import structure_with_choch


def audit(capture, root):
    validate(capture)
    summary = {}
    for frame, seconds in FRAMES.items():
        rows = capture["frames"][frame]["rows"]
        def events(part):
            structure = structure_with_choch(part, seconds)
            return {
                "FVG": (fvg_events(part, seconds), "confirmed_closed_by_broker_epoch"),
                "BOS": ([e for e in structure["breaks"] if e["kind"] == "BOS_OBSERVED"], "break_closed_by_broker_epoch"),
                "CHOCH": (structure["choch"], "break_closed_by_broker_epoch"),
            }
        complete = events(rows)
        gaps = sum(b["open_broker_epoch"] - a["open_broker_epoch"] != seconds for a, b in zip(rows, rows[1:]))
        for count in range(3, len(rows)+1):
            end = rows[count-1]["closed_by_broker_epoch"]
            for name, (seen, field) in events(rows[:count]).items():
                expected = [event for event in complete[name][0] if event[field] <= end]
                if seen != expected:
                    raise ValueError(f"{frame}/{name}: resultados cambiaron al agregar velas, corte {count}.")
        ordinal = {row["closed_by_broker_epoch"]: index for index, row in enumerate(rows, start=1)}
        summary[frame] = {
            "candles": len(rows), "prefixes_checked": len(rows)-2, "gaps_not_filled": gaps,
            **{name:len(entries) for name,(entries,_) in complete.items()},
            "events_at_candle": {name: [ordinal[event[field]] for event in entries]
                                 for name, (entries, field) in complete.items()},
        }
    reading = analyze(capture)
    for html, hashes in (graph(capture, reading, root), graph_bos(capture, root)):
        counts = verify_rendered(capture, html, hashes)
        if counts != {f: summary[f]["candles"] for f in FRAMES}:
            raise ValueError("El visor no coincide con el histórico sellado.")
    return {"scope": "HISTORICAL_REPLAY_NOT_PROFITABILITY", "capture_id": capture["capture_id"],
            "symbol": capture["symbol"], "row_sha256": capture["row_sha256"], "frames": summary,
            "entry_authorized": False, "certification_credit": False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture", type=Path)
    args = cli.parse_args()
    base = ROOT / "03_DATOS_MERCADO/Snapshots/Local"
    path = args.capture.resolve(strict=True)
    if path.name != "velas.json" or not path.is_relative_to(base):
        cli.error("Usa una captura local de ForexClub.")
    raw = path.read_bytes()
    capture = json.loads(raw)
    if capture.get("capture_id") != path.parent.name:
        cli.error("La carpeta no coincide con la captura.")
    result = audit(capture, ROOT)
    print(json.dumps({**result, "input_sha256": sha256(raw).hexdigest()}, ensure_ascii=True))


if __name__ == "__main__":
    main()
