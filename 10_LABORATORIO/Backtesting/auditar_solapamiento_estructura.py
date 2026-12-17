"""Compare BOS/CHoCH overlap on sealed candles without changing the motor."""
import argparse
from collections import Counter
import json
from math import isclose
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
for name in ("03_DATOS_MERCADO/Validacion","04_MOTOR_TECNICO/Estructura/BOS"):
    sys.path.insert(0,str(ROOT/name))
from contrato_velas import FRAMES, canonical, validate
from bos_observacion import structure_with_choch
from progreso_local import Progress


def compare(capture, progress=None):
    validate(capture)
    out={}
    for i,(frame,seconds) in enumerate(FRAMES.items()):
        rows=capture["frames"][frame]["rows"]
        if progress:
            progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=i,candles=len(rows))
        events=structure_with_choch(rows,seconds)
        bos={x["break_open_broker_epoch"]:x for x in events["breaks"] if x["kind"]=="BOS_OBSERVED"}
        choch={x["break_open_broker_epoch"]:x for x in events["choch"]}
        cnt=Counter()
        evidence={}
        for stamp in bos.keys() & choch.keys():
            a,b=bos[stamp],choch[stamp]
            same_price=isclose(a["pivot"]["level"],b["pivot"]["level"],rel_tol=0,abs_tol=1e-10)
            same_pivot=a["pivot"]["pivot_open_broker_epoch"]==b["pivot"]["pivot_open_broker_epoch"]
            key="same_pivot" if same_price and same_pivot else "same_level_other_pivot" if same_price else "different_level"
            cnt[key]+=1
            cnt["opposite_direction"]+=int(a["direction"]!=b["direction"])
            evidence.setdefault(key,{"broker_epoch":stamp,"BOS":{"level":a["pivot"]["level"],"prior":a["prior_structure"]},
                                     "CHoCH":{"level":b["pivot"]["level"],"prior":b["prior_structure"]}})
        out[frame]={"bars":len(rows),"BOS":len(bos),"CHoCH":len(choch),"overlap":len(bos.keys() & choch.keys()),
                    "split":dict(cnt),"unique_bars":len(bos.keys() | choch.keys()),"examples":evidence}
    return {"symbol":capture["symbol"],"capture_id":capture["capture_id"],"frames":out}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("captures",type=Path,nargs="+")
    args=p.parse_args()
    base=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    progress=Progress(ROOT,canonical)
    results=[]
    try:
        for path in args.captures:
            path=path.resolve(strict=True)
            if not path.is_relative_to(base) or path.name!="velas.json":
                raise ValueError("Only local sealed candles are supported.")
            data=json.loads(path.read_bytes())
            if data["capture_id"]!=path.parent.name:
                raise ValueError("Capture and folder do not match.")
            results.append(compare(data,progress))
        progress.mark("terminado",done=4,candles=sum(x["bars"] for y in results for x in y["frames"].values()))
    except (OSError,ValueError,KeyError,TypeError):
        progress.mark("bloqueado")
        raise
    print(json.dumps(results,ensure_ascii=True))


if __name__=="__main__":
    main()
