"""Describe existing ICT4 detections across an explicit date cohort, without changing the engine."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from statistics import median
import sys

ROOT=Path(__file__).resolve().parents[2]
for folder in ("03_DATOS_MERCADO/Validacion","04_MOTOR_TECNICO/Estructura/BOS","04_MOTOR_TECNICO/FVG"):
    sys.path.insert(0,str(ROOT / folder))

from contrato_velas import FRAMES, MODE, validate
from bos_observacion import structure_with_choch
from lectura_fvg import fvg_events


def diagnostic(capture, split):
    validate(capture)
    pip = .01 if capture["symbol"].endswith("JPY") else .0001
    totals={}
    for frame, seconds in FRAMES.items():
        rows=capture["frames"][frame]["rows"]
        structural=structure_with_choch(rows,seconds)
        bos = [x for x in structural["breaks"] if x["kind"]=="BOS_OBSERVED"]
        turns = structural["choch"]
        fvg = fvg_events(rows,seconds)
        labels={x["break_open_broker_epoch"]:x for x in bos}
        result={}
        for name,in_period in (("development",lambda stamp:stamp<split),("holdout",lambda stamp:stamp>=split)):
            candles=sum(in_period(r["closed_by_broker_epoch"]) for r in rows)
            selected=[x for x in bos if in_period(x["break_closed_by_broker_epoch"])]
            ch=[x for x in turns if in_period(x["break_closed_by_broker_epoch"])]
            fv=[x for x in fvg if in_period(x["confirmed_closed_by_broker_epoch"])]
            widths=[(x["high"]-x["low"])/pip for x in fv]
            depths=[abs(x["close"]-x["pivot"]["level"])/pip for x in selected]
            same=[x for x in ch if x["break_open_broker_epoch"] in labels]
            def small(values):
                return sum(x<=1.0000001 for x in values) # Numerical tolerance only, not an entry rule.
            result[name]={
                "candles":candles,"fvg":len(fv),"bos":len(selected),"choch":len(ch),
                "fvg_width_at_most_1_pip":small(widths),"bos_close_at_most_1_pip":small(depths),
                "median_fvg_width_pips":round(median(widths),3) if widths else None,
                "median_bos_close_pips":round(median(depths),3) if depths else None,
                "same_bar_bos_and_choch":len(same),
                "same_bar_opposite_directions":sum(labels[x["break_open_broker_epoch"]]["direction"]!=x["direction"] for x in same),
            }
        result["first_broker_day"]=datetime.fromtimestamp(rows[0]["open_broker_epoch"],timezone.utc).date().isoformat()
        result["last_broker_day"]=datetime.fromtimestamp(rows[-1]["closed_by_broker_epoch"],timezone.utc).date().isoformat()
        result["unclassified"]=sum(x["kind"]=="STRUCTURE_BREAK_UNCLASSIFIED" for x in structural["breaks"])
        totals[frame]=result
    return {"symbol":capture["symbol"], "capture_id":capture["capture_id"],"mode":MODE,
            "history_limits":capture.get("history_limits"),"frames":totals,"entry_authorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures",nargs="+",type=Path)
    parser.add_argument("--corte",default="2025-12-17")
    args=parser.parse_args()
    split=int(datetime.fromisoformat(args.corte).replace(tzinfo=timezone.utc).timestamp())
    reports=[]
    base = (ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    for path in args.captures:
        path=path.resolve(strict=True)
        if path.name!="velas.json" or not path.is_relative_to(base):
            parser.error("Only local sealed snapshots are accepted.")
        c=json.loads(path.read_bytes())
        if c["capture_id"]!=path.parent.name:
            parser.error("Capture and folder identity differ.")
        reports.append(diagnostic(c,split))
    print(json.dumps({"split_broker_date":args.corte,"results":reports},ensure_ascii=True))


if __name__=="__main__":
    main()
