"""Lab-only event-driven pivots: a closed price move, not a fixed candle count."""
from __future__ import annotations

from datetime import datetime, timezone
from math import exp, isfinite, log
from pathlib import Path
from statistics import median
import argparse
import json
import sys

ROOT=Path(__file__).resolve().parents[2]
for directory in ("03_DATOS_MERCADO/Validacion","04_MOTOR_TECNICO/Estructura/BOS","10_LABORATORIO/Backtesting"):
    sys.path.insert(0,str(ROOT/directory))
from contrato_velas import FRAMES, canonical, validate
from bos_observacion import structure
from progreso_local import Progress


def directional_pivots(rows, seconds, threshold):
    if not isfinite(threshold) or not 0<threshold<1:
        raise ValueError("Set a positive log-price threshold below one.")
    factor=exp(threshold)
    result=[]
    seed=high=low=previous=None
    seeking=None
    for bar in rows:
        opened=bar["open_broker_epoch"]
        if previous is None or opened-previous!=seconds:
            seed=high=low=bar
            seeking=None
            previous=opened
            continue
        previous=opened
        close=bar["close"]
        side=seeking
        if side is None:
            if close>=seed["close"]*factor:
                side="DOWN"
            elif close*factor<=seed["close"]:
                side="UP"

        confirmed=None
        if side=="UP" and bar["high"]<=high["high"] and close*factor<=high["high"]:
            confirmed=("UP",high,"high")
        if side=="DOWN" and bar["low"]>=low["low"] and close>=low["low"]*factor:
            confirmed=("DOWN",low,"low")

        if confirmed:
            direction, point, edge=confirmed
            result.append({"direction":direction,"level":point[edge],
                           "pivot_open_broker_epoch":point["open_broker_epoch"],
                           "confirmed_closed_by_broker_epoch":bar["closed_by_broker_epoch"]})
            seeking="DOWN" if direction=="UP" else "UP"
            high=low=bar
        else:
            # Refresh competing extremes only after testing known levels; no same-bar ambiguity.
            if bar["high"]>high["high"]:
                high=bar
            if bar["low"]<low["low"]:
                low=bar
    return result


def counts(rows, pivots):
    by_open={r["open_broker_epoch"]:i for i,r in enumerate(rows)}
    by_close={r["closed_by_broker_epoch"]:i for i,r in enumerate(rows)}
    delays=[by_close[p["confirmed_closed_by_broker_epoch"]]-by_open[p["pivot_open_broker_epoch"]]
            for p in pivots]
    return {"events":len(pivots),"median_bars_to_confirm":median(delays) if delays else None,
            "min_bars_to_confirm":min(delays) if delays else None,"max_bars_to_confirm":max(delays) if delays else None}


def compare(capture, split, progress):
    validate(capture)
    result={}
    for i,(frame,seconds) in enumerate(FRAMES.items()):
        rows=capture["frames"][frame]["rows"]
        train=[r for r in rows if r["closed_by_broker_epoch"]<split]
        hold=[r for r in rows if r["open_broker_epoch"]>=split]
        if not train or not hold:
            raise ValueError("Missing development or holdout sample.")
        threshold=median(log(r["high"]/r["low"]) for r in train)
        progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=i,candles=len(hold))
        event=directional_pivots(hold,seconds,threshold)
        anchor=structure(hold,seconds)["pivots"]
        closed_ordinal={r["closed_by_broker_epoch"]:index+1 for index,r in enumerate(hold)}
        checks=sorted({3,len(hold),*(3+(len(hold)-3)*i//16 for i in range(1,16))})
        for n in checks:
            if directional_pivots(hold[:n],seconds,threshold)!=[x for x in event if
                    closed_ordinal[x["confirmed_closed_by_broker_epoch"]]<=n]:
                raise RuntimeError("Event-driven pivot changed as later candles arrived.")
        result[frame]={"train_bars":len(train),"holdout_bars":len(hold),"prefix_checks":len(checks),
                       "threshold_percent":round((exp(threshold)-1)*100,5),
                       "fixed":counts(hold,anchor),"event":counts(hold,event)}
    return {"symbol":capture["symbol"],"capture_id":capture["capture_id"],"frames":result}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures",nargs="+",type=Path)
    parser.add_argument("--corte",default="2025-12-17")
    args=parser.parse_args()
    split=int(datetime.fromisoformat(args.corte).replace(tzinfo=timezone.utc).timestamp())
    progress=Progress(ROOT,canonical)
    dataset=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    result=[]
    try:
        for item in args.captures:
            path=item.resolve(strict=True)
            if not path.is_relative_to(dataset) or path.name!="velas.json":
                raise ValueError("Only sealed local candle files are accepted.")
            c=json.loads(path.read_bytes())
            if c["capture_id"]!=path.parent.name:
                raise ValueError("Capture and folder differ.")
            result.append(compare(c,split,progress))
        progress.mark("terminado",done=4,candles=sum(row["holdout_bars"] for case in result for row in case["frames"].values()))
    except (RuntimeError,ValueError,OSError,KeyError,TypeError):
        progress.mark("bloqueado")
        raise
    print(json.dumps({"status":"LAB_ONLY","split_broker_date":args.corte,"results":result},ensure_ascii=True))


if __name__=="__main__":
    main()
