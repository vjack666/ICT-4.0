"""One opt-in ICT4 structure read (BOS and CHoCH) from saved, verified closed candles."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "03_DATOS_MERCADO/Validacion"))

sys.path.insert(0, str(ROOT / "04_MOTOR_TECNICO/Estructura/CHOCH"))

from contrato_velas import FRAMES, MODE, canonical, same_rows, validate
from choch_observacion import observe
from referencia_choch import latest_choch, prior_captures

WINDOW = 2
INPUT = "03_DATOS_MERCADO/Snapshots/Local"
OUTPUT = "04_MOTOR_TECNICO/Estructura/BOS/Local"


def structure(rows, seconds, window=WINDOW):
    """Confirm a pivot after its right-hand bars, then test later closed crosses."""
    if type(window) is not int or window < 1:
        raise ValueError("El radio de pivote debe ser un entero positivo.")
    latest = {"UP": [], "DOWN": []}
    taken = set()
    swings, breaks = [], []
    for i, row in enumerate(rows):
        if len(latest["UP"]) == len(latest["DOWN"]) == 2:
            a,b = (v["level"] for v in latest["UP"])
            c,d = (v["level"] for v in latest["DOWN"])
            context = "UP" if a < b and c < d else "DOWN" if a > b and c > d else "UNCLASSIFIED"
        else:
            context = "UNCLASSIFIED"
        if i:
            before = rows[i-1]
            prev, close = before["close"], row["close"]
            continuous = row["open_broker_epoch"] - before["open_broker_epoch"] == seconds
            for side in ("UP", "DOWN"):
                if not latest[side]:
                    continue
                pivot = latest[side][-1]
                price = pivot["level"]
                key = side, pivot["pivot_open_broker_epoch"]
                crosses = prev <= price < close if side == "UP" else prev >= price > close
                if not crosses or key in taken:
                    continue
                taken.add(key)
                kind = ("GAP_CROSS_NOT_BOS" if not continuous else
                        "BOS_OBSERVED" if side == context else "STRUCTURE_BREAK_UNCLASSIFIED")
                breaks.append({"kind": kind, "direction": side, "prior_structure": context,
                               "pivot": pivot, "break_open_broker_epoch": row["open_broker_epoch"],
                               "break_closed_by_broker_epoch": row["closed_by_broker_epoch"],
                               "close": close, "entry_authorized": False})
        if i < 2*window:
            continue
        part = rows[i-2*window:i+1]
        if any(y["open_broker_epoch"]-x["open_broker_epoch"] != seconds for x,y in zip(part,part[1:])):
            continue
        center = part[window]
        neighbors = part[:window] + part[window+1:]
        for side, edge in (("UP","high"),("DOWN","low")):
            value = center[edge]
            strict = (all(value > n[edge] for n in neighbors) if side=="UP"
                      else all(value < n[edge] for n in neighbors))
            if not strict or (latest[side] and latest[side][-1]["level"] == value):
                continue
            point = {"direction": side, "level": value,
                     "pivot_open_broker_epoch": center["open_broker_epoch"],
                     "confirmed_closed_by_broker_epoch": row["closed_by_broker_epoch"]}
            swings.append(point)
            latest[side] = (latest[side] + [point])[-2:]
    return {"pivots": swings, "breaks": breaks}


def structure_with_choch(rows, seconds):
    result = structure(rows, seconds)
    result["choch"] = observe(rows, seconds, result)
    return result


def analyze_bos(capture, revision="unrecorded"):
    capture=validate(capture)
    return {"schema":"ict4.bos/2", "capture_id":capture["capture_id"], "symbol":capture["symbol"],
            "cutoff_utc_epoch":capture["cutoff_utc_epoch"], "capture_revision":capture["source_revision"],
            "analysis_revision":revision, "mode":MODE, "entry_authorized":False,
            "parameters":{"pivot_left":WINDOW, "pivot_right":WINDOW, "filter_atr":False},
            "row_sha256":same_rows(capture),
            "frames":{f:structure_with_choch(capture["frames"][f]["rows"], seconds) for f,seconds in FRAMES.items()}}


def analyze_saved(capture, root, revision="unrecorded"):
    current = analyze_bos(capture, revision)
    current["last_choch"] = latest_choch(capture, current, prior_captures(root), analyze_bos)
    return current


def run(source, *, root=ROOT, revision="unrecorded"):
    root=root.resolve()
    source=Path(source).resolve(strict=True)
    if source.name!="velas.json" or not source.is_relative_to((root/INPUT).resolve()):
        raise ValueError("Indica un velas.json guardado en Snapshots/Local.")
    output=analyze_saved(json.loads(source.read_bytes()),root,revision)
    cid=output["capture_id"]
    if source.parent.name!=cid:
        raise ValueError("La carpeta de entrada no coincide con la identidad de captura.")
    raw=canonical(output)+b"\n"
    from hashlib import sha256
    p=root/OUTPUT/cid/revision/sha256(raw).hexdigest()/"estructura.json"
    if not p.resolve().is_relative_to(root):
        raise ValueError("Salida no permitida.")
    p.parent.mkdir(parents=True,exist_ok=True)
    try:
        with p.open("xb") as dst:
            dst.write(raw)
    except FileExistsError:
        if p.read_bytes()!=raw:
            raise ValueError("La evidencia previa es distinta; no se sobrescribe.")
    if p.read_bytes()!=raw:
        raise ValueError("No se pudo verificar la escritura.")
    return output,p.relative_to(root).as_posix()


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture",type=Path)
    args=cli.parse_args()
    try:
        head=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        status=subprocess.check_output(["git","-C",str(ROOT),"status","--porcelain","--",
                                        str(Path(__file__).resolve()),
                                        str(ROOT / "04_MOTOR_TECNICO/Estructura/CHOCH/choch_observacion.py"),
                                        str(ROOT / "04_MOTOR_TECNICO/Estructura/CHOCH/referencia_choch.py")],text=True).strip()
        if status:
            raise ValueError("El detector tiene cambios sin commit; no se declara una revisión incorrecta.")
        out,p=run(args.capture,revision=head)
        count={f:{kind:sum(x["kind"]==kind for x in part["breaks"])
                  for kind in ("BOS_OBSERVED","STRUCTURE_BREAK_UNCLASSIFIED","GAP_CROSS_NOT_BOS")}
               for f,part in out["frames"].items()}
        for f, part in out["frames"].items():
            count[f]["CHOCH_OBSERVED"] = len(part["choch"])
        print(json.dumps({"capture_id":out["capture_id"],"entry_authorized":False,
                          "row_sha256":out["row_sha256"],"counts":count,"last_choch":out["last_choch"],"artifact":p,
                          "analysis_revision":head},ensure_ascii=True))
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print(json.dumps({"state":"BLOCKED","message":str(exc),"entry_authorized":False}),file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
