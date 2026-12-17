"""Build a local chart movie from sealed data, without uploading broker OHLC."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
for f in ("03_DATOS_MERCADO/Validacion","04_MOTOR_TECNICO/FVG","04_MOTOR_TECNICO/Estructura/BOS"):
    sys.path.insert(0,str(ROOT/f))

from contrato_velas import FRAMES, canonical, validate
from lectura_fvg import fvg_events
from bos_observacion import structure_with_choch
from progreso_local import Progress


def visualize(rows, seconds):
    index={r["open_broker_epoch"]:i for i,r in enumerate(rows)}
    events=[]
    for z in fvg_events(rows,seconds):
        i=index[z["confirmed_bar_broker_epoch"]]
        up=z["direction"]=="BULLISH"
        low,high=z["low"],z["high"]
        first=next((n for n in range(i+1,len(rows))
                    if (rows[n]["close"]<low if up else rows[n]["close"]>high)),None)
        events.append({"kind":"FVG","dir":"UP" if up else "DOWN","at":i,
                       "low":low,"high":high,"until":first})
    reading=structure_with_choch(rows,seconds)
    for event in reading["breaks"]+reading["choch"]:
        if event["kind"] not in ("BOS_OBSERVED","CHOCH_OBSERVED"):
            continue
        i=index[event["break_open_broker_epoch"]]
        events.append({"kind":"BOS" if event["kind"]=="BOS_OBSERVED" else "CHoCH",
                       "dir":event["direction"],"at":i,"level":event["pivot"]["level"],
                       "pivot":index[event["pivot"]["pivot_open_broker_epoch"]]})
    return {"bars":[{"time":r["open_broker_epoch"],**{k:r[k] for k in ("open","high","low","close")}}
                    for r in rows],"events":sorted(events,key=lambda e:(e["at"],e["kind"]))}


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


def for_capture(capture, size, progress=None):
    validate(capture)
    frames={}
    for i,(frame,seconds) in enumerate(FRAMES.items()):
        rows=capture["frames"][frame]["rows"][-size:]
        if progress:
            progress.mark("verificando",symbol=capture["symbol"],frame=frame,done=i,candles=len(rows))
        frames[frame]=visualize(rows,seconds)
    return {"schema":"ict4.movie/1","source":"FOREXCLUB_DEMO_LOCAL",
            "symbol":capture["symbol"],"capture_id":capture["capture_id"],"frames":frames}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture",type=Path,nargs="?")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--velas",type=int,default=180)
    ns=p.parse_args()
    if ns.demo and ns.capture is None:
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
    movie=for_capture(c,ns.velas,progress)
    payload=canonical(movie)+b"\n"
    out=(ROOT/"10_LABORATORIO/Backtesting/Local/Peliculas"
         / f'{c["symbol"]}-{sha256(payload).hexdigest()[:12]}-pelicula.json')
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
