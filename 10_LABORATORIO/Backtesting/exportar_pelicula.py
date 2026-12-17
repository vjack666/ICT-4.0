"""Build a local chart movie from sealed data, without uploading broker OHLC."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from heapq import heappush, heappop
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
for f in ("03_DATOS_MERCADO/Validacion","04_MOTOR_TECNICO/FVG","04_MOTOR_TECNICO/Estructura/BOS"):
    sys.path.insert(0,str(ROOT/f))

from contrato_velas import FRAMES, canonical, validate
from lectura_fvg import fvg_events, invalidation_index
from bos_observacion import structure, structure_with_choch
from progreso_local import Progress
sys.path.insert(0,str(ROOT/"10_LABORATORIO/Experimentos"))
from estructura_mitigacion import RangeTouches, confirmed_structure, mitigation


def fvg_lifecycle(rows, seconds):
    """First invalidating close in O((bars + zones) log zones), no price lookahead."""
    by_open={r["open_broker_epoch"]:i for i,r in enumerate(rows)}
    found=fvg_events(rows,seconds)
    births={by_open[z["confirmed_bar_broker_epoch"]]:z for z in found}
    up,down=[],[]
    ends={}
    for i,r in enumerate(rows):
        close=r["close"]
        while up and -up[0][0]>close:
            ends[heappop(up)[1]]=i
        while down and down[0][0]<close:
            ends[heappop(down)[1]]=i
        z=births.get(i)
        if z:
            if z["direction"]=="BULLISH":
                heappush(up,(-z["low"],i))
            else:
                heappush(down,(z["high"],i))
    return [(i,z,ends.get(i)) for i,z in births.items()]


def visualize(rows, seconds, *, history=None):
    """Keep the motor's historical context, then project only the visible interval."""
    full=rows if history is None else history
    index={r["open_broker_epoch"]:i for i,r in enumerate(rows)}
    starts=rows[0]["open_broker_epoch"]
    events=[]
    candidates=(fvg_lifecycle(rows,seconds) if full is rows else
                ((None,z,None) for z in fvg_events(full,seconds)))
    for idx,zone,end in candidates:
        when=zone["confirmed_bar_broker_epoch"]
        if when not in index:
            continue  # This view only paints zones born in the selected excerpt.
        i=index[when]
        up=zone["direction"]=="BULLISH"
        events.append({"kind":"FVG","geometry":"RECTANGLE","dir":"UP" if up else "DOWN","at":i,
                       "low":zone["low"],"high":zone["high"],"until":end if idx is not None else invalidation_index(rows,i,zone),
                       "known_closed_by_broker_epoch":rows[i]["closed_by_broker_epoch"]})
    reading=structure_with_choch(full,seconds)
    prior={}
    for event in reading["breaks"]+reading["choch"]:
        if event["kind"] not in ("BOS_OBSERVED","CHOCH_OBSERVED"):
            continue
        stamp=event["break_open_broker_epoch"]
        kind="BOS" if event["kind"]=="BOS_OBSERVED" else "CHoCH"
        origin=event["pivot"]["pivot_open_broker_epoch"]
        label={"kind":kind,"geometry":"LINE","dir":event["direction"],"at":index.get(stamp,0),
               "level":event["pivot"]["level"],"pivot":index.get(origin),
               "pivot_broker_epoch":origin,"known_closed_by_broker_epoch":event["break_closed_by_broker_epoch"],
               "carried":stamp<starts}
        if stamp<starts:
            prior[kind]=label
        elif stamp in index:
            events.append(label)
    events.extend(prior.values())
    return {"bars":[{"time":r["open_broker_epoch"],**{k:r[k] for k in ("open","high","low","close")}}
                    for r in rows],"events":sorted(events,key=lambda e:(e["at"],not e.get("carried",False),e["kind"]))}


def demo():
    # Purely constructed test candles; they do not represent an instrument or market.
    points=[(9,7,8),(12,8,10),(10,6,9),(13,8,11),(11,7,10),(12,8,11),
            (14,9,13.5),(14,10,13.7),(14,6.5,7),(11,6,6.9)]
    values=[points[0]]
    for a,b in zip(points,points[1:]):
        values.extend([tuple((x+y)/2 for x,y in zip(a,b)),b])
    values[-2]=(*values[-2][:2],7)
    values.extend([(8,6,7),(8,6.5,7.3),(11,9,10.7),(12,10,11.3),(13,11,12.5),
                   (11,9,9.5),(10,8,8.5),(8.8,6.8,7.4),(10,7,9.5),(13.5,10,12)])
    t=int(datetime(2025,1,6,tzinfo=timezone.utc).timestamp())
    rows=[dict(open_broker_epoch=t+i*900,closed_by_broker_epoch=t+(i+1)*900,
               open=(c+(h+l)/2)/2, high=h,low=l,close=c) for i,(h,l,c) in enumerate(values)]
    return {"schema":"ict4.movie/1","source":"SYNTHETIC","symbol":"DEMO","frames":{"M15":visualize(rows,900)}}


def lab_frame(rows, seconds):
    """Full, causal trace: hypotheses are separate from the active motor."""
    by_open={r["open_broker_epoch"]:i for i,r in enumerate(rows)}
    by_close={r["closed_by_broker_epoch"]:i for i,r in enumerate(rows)}
    touches=RangeTouches(rows)
    events=[]
    for i,z,end in fvg_lifecycle(rows,seconds):
        events.append({"kind":"FVG","geometry":"RECTANGLE","dir":"UP" if z["direction"]=="BULLISH" else "DOWN",
                       "at":i,"low":z["low"],"high":z["high"],"until":end,
                       **mitigation(touches,i,z,end),
                       "known_closed_by_broker_epoch":rows[i]["closed_by_broker_epoch"]})
    detected=confirmed_structure(rows,seconds,structure(rows,seconds)["pivots"])
    for stamp,kind,pivot,stage,protected in detected:
        origin=pivot["pivot_open_broker_epoch"]
        events.append({"kind":kind,"geometry":"LINE","dir":pivot["direction"],"at":by_close[stamp],
                       "level":pivot["level"],"pivot":by_open[origin],"pivot_broker_epoch":origin,
                       "stage":stage,"protected":protected["level"] if protected else None,
                       "known_closed_by_broker_epoch":stamp})
    return {"bars":[{"time":r["open_broker_epoch"],**{k:r[k] for k in ("open","high","low","close")}}
                    for r in rows],"events":sorted(events,key=lambda e:(e["at"],e["kind"]))}


def for_capture(capture, size, progress=None, *, lab=False):
    validate(capture)
    frames={}
    for i,(frame,seconds) in enumerate(FRAMES.items()):
        full=capture["frames"][frame]["rows"]
        rows=full if size is None else full[-size:]
        if progress:
            progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=i,candles=len(rows))
        frames[frame]=lab_frame(rows,seconds) if lab else visualize(rows,seconds,history=full)
        frames[frame]["source_row_sha256"]=capture["row_sha256"][frame]
    return {"schema":"ict4.movie/1","source":"FOREXCLUB_DEMO_LOCAL",
            "symbol":capture["symbol"],"capture_id":capture["capture_id"],"frames":frames,
            **({"history":"FULL"} if size is None else {}),
            **({"profile":"LAB_D"} if lab else {})}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture",type=Path,nargs="?")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--velas",type=int,default=180)
    p.add_argument("--historial-completo",action="store_true")
    p.add_argument("--estructura-lab",action="store_true",help="LAB D; no cambia el motor activo")
    ns=p.parse_args()
    if ns.estructura_lab and (not ns.historial_completo or ns.demo):
        p.error("--estructura-lab requiere --historial-completo y una captura real.")
    if ns.demo and ns.capture is None and not ns.historial_completo:
        print(canonical(demo()).decode("ascii"))
        return
    if ns.demo or ns.capture is None or not 10<=ns.velas<=600:
        p.error("Use a sealed capture and a display window of 10 to 600 candles, or --demo.")
    source=ns.capture.resolve(strict=True)
    base=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    if not source.is_relative_to(base) or source.name!="velas.json":
        p.error("Use a local sealed capture.")
    c=json.loads(source.read_bytes())
    if c["capture_id"]!=source.parent.name:
        p.error("Capture ID does not match folder.")
    progress=Progress(ROOT,canonical)
    movie=for_capture(c,None if ns.historial_completo else ns.velas,progress,lab=ns.estructura_lab)
    payload=canonical(movie)+b"\n"
    out=(ROOT/"10_LABORATORIO/Backtesting/Local/Peliculas"
         / f'{c["symbol"]}-{sha256(payload).hexdigest()[:12]}-{"lab-d" if ns.estructura_lab else "historico" if ns.historial_completo else "pelicula"}.json')
    if not out.resolve().is_relative_to(ROOT):
        p.error("Output escaped the laboratory.")
    out.parent.mkdir(parents=True,exist_ok=True)
    try:
        with out.open("xb") as f:
            f.write(payload)
    except FileExistsError:
        if out.read_bytes()!=payload:
            raise
    progress.mark("terminado",symbol=c["symbol"],done=4,candles=sum(len(x["bars"]) for x in movie["frames"].values()))
    print(out)


if __name__=="__main__":
    main()
