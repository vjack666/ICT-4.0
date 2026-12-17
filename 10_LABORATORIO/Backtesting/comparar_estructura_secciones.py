"""Replay A/B/C over identical sealed candles, frame first, without changing the motor."""
from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import median
import argparse
import json
import sys

from exportar_pelicula import ROOT, FRAMES, canonical, validate, visualize
from bos_observacion import structure_with_choch
from progreso_local import Progress

sys.path.insert(0,str(ROOT/"10_LABORATORIO/Experimentos"))
from pivote_por_movimiento import directional_pivots

KINDS = {"BOS_OBSERVED":"BOS","CHOCH_OBSERVED":"CHoCH"}
SYMBOLS = ("EURUSD","GBPUSD","USDJPY")
SPLIT = int(datetime(2025,12,17,tzinfo=timezone.utc).timestamp())


def unified(rows, seconds, pivots):
    """One regime and protected pivot. Classify only continuous closed crossings."""
    recent = {"UP": [], "DOWN": []}
    side, protected, prev = None, None, None
    spent, result, audit = set(), [], []
    pending = iter(pivots)
    p = next(pending,None)

    def key(x):
        return x["direction"], x["pivot_open_broker_epoch"]

    for row in rows:
        opened, closed, price = (row["open_broker_epoch"],row["closed_by_broker_epoch"],row["close"])
        while p is not None and p["confirmed_closed_by_broker_epoch"] <= opened:
            d = p["direction"]
            recent[d] = (recent[d] + [p])[-2:]
            p = next(pending,None)

        def crossed(x):
            if not x or prev is None or key(x) in spent:
                return False
            level = x["level"]
            return prev["close"] <= level < price if x["direction"] == "UP" else prev["close"] >= level > price

        contiguous = bool(prev and opened-prev["open_broker_epoch"] == seconds)
        high, low = [recent[d][-1] if recent[d] else None for d in ("UP","DOWN")]
        touches = {key(x): x for x in (high,low,protected) if crossed(x)}
        if touches:
            audit.append((closed,not contiguous,tuple(touches)))
        if not contiguous:
            # Preserve known reference levels, not the operational bias across an unclassified gap.
            side, protected = None, None
        elif protected and key(protected) in touches:
            result.append((closed, "CHoCH", protected))
            side = protected["direction"]
            opposing = low if side=="UP" else high
            protected = opposing if opposing and key(opposing) not in spent and key(opposing) not in touches else None
        elif touches:
            trend = side
            if trend is None and all(len(recent[d])==2 for d in recent):
                a,b = [v["level"] for v in recent["UP"]]
                c,d = [v["level"] for v in recent["DOWN"]]
                trend = "UP" if a<b and c<d else "DOWN" if a>b and c>d else None
            same = high if trend=="UP" else low if trend=="DOWN" else None
            if same and key(same) in touches:
                result.append((closed,"BOS",same))
                side = trend
                opposing = low if side=="UP" else high
                if opposing and key(opposing) not in spent and key(opposing) not in touches:
                    protected = opposing
        spent.update(touches)
        prev = row
    return result,audit


def read_a(rows, seconds):
    output=structure_with_choch(rows,seconds)
    result=sorted((x["break_closed_by_broker_epoch"],KINDS[x["kind"]],x["pivot"])
                  for x in output["breaks"]+output["choch"] if x["kind"] in KINDS)
    return result,output["pivots"]


def variants(rows, seconds, threshold):
    a,fixed=read_a(rows,seconds)
    b,ba=unified(rows,seconds,fixed)
    moved=directional_pivots(rows,seconds,threshold)
    c,ca=unified(rows,seconds,moved)
    return {"A":a,"B":b,"C":c},(ba,ca),(fixed,moved)


def cuts(rows, seconds):
    # Calibrate C on an earlier period only. A/B need no fitted parameters.
    dev=[r for r in rows if r["closed_by_broker_epoch"]<SPLIT]
    sample=[r for r in rows if r["open_broker_epoch"]>=SPLIT]
    if len(dev)<5 or len(sample)<30:
        raise ValueError("No hay suficientes velas para calibrar y evaluar.")
    threshold=median(log(r["high"]/r["low"]) for r in dev)
    series,audit,pivots=variants(sample,seconds,threshold)
    idxs={3,len(sample),*(3+(len(sample)-3)*i//12 for i in range(1,12))}
    for i in sorted(idxs-{len(sample)}):
        stop=sample[i-1]["closed_by_broker_epoch"]
        short,_,_=variants(sample[:i],seconds,threshold)
        for v in series:
            if short[v]!=[e for e in series[v] if e[0]<=stop]:
                raise RuntimeError("Causal replay divergence: "+v)
    by_open={r["open_broker_epoch"]:i for i,r in enumerate(sample)}
    by_close={r["closed_by_broker_epoch"]:i for i,r in enumerate(sample)}
    f,m=pivots
    moves={(p["direction"],p["pivot_open_broker_epoch"],p["level"]):p for p in m}
    matched=[(by_close[moves[k]["confirmed_closed_by_broker_epoch"]]-by_close[p["confirmed_closed_by_broker_epoch"]])
             for p in f if (k:=(p["direction"],p["pivot_open_broker_epoch"],p["level"])) in moves]
    duplicates={v:sum(n>1 for n in Counter(e[0] for e in events).values()) for v,events in series.items()}
    assert not duplicates["B"] and not duplicates["C"]
    if any(p["confirmed_closed_by_broker_epoch"]>sample[by_close[t]]["open_broker_epoch"]
           for events in series.values() for t,_,p in events):
        raise RuntimeError("A break used a pivot not known at its candle opening.")
    stats={"dev":len(dev),"bars":len(sample),"prefix_checks":len(idxs),
           "gaps":sum(y["open_broker_epoch"]-x["open_broker_epoch"]!=seconds for x,y in zip(sample,sample[1:])),
           "threshold_log":threshold,"duplicates":duplicates,
           "events":{v:{k:sum(e[1]==k for e in events) for k in ("BOS","CHoCH")} for v,events in series.items()},
           "matched_pivots":len(matched),"median_matched_delta_bars":median(matched) if matched else None,
           "gap_crossings_excluded":{"B":sum(g for _,g,_ in audit[0]),"C":sum(g for _,g,_ in audit[1])}}
    return sample,series,stats,audit


def make_scene(rows, series, seconds, digest, higher, *, anchor=None):
    time_index={row["closed_by_broker_epoch"]:i for i,row in enumerate(rows)}
    # Prefer a recent observed reversal; otherwise a real continuation or an uneventful close.
    stamps=[t for v in ("B","C","A") for t,k,_ in series[v] if k=="CHoCH"]
    if not stamps:
        stamps=[t for events in series.values() for t,_,_ in events]
    focus=(bisect_right(list(time_index),anchor)-1 if anchor is not None else
           time_index[max(stamps)] if stamps else len(rows)-1)
    start,end=max(0,focus-35),min(len(rows),focus+20)
    visible=rows[start:end]
    movie=visualize(visible,seconds)
    frame={"bars":movie["bars"],"focus":focus-start,"source_row_sha256":digest,"variants":{}}
    fvg=[e for e in movie["events"] if e["kind"]=="FVG"]
    for v,events in series.items():
        items, prior=[],{}
        for stamp,kind,pivot in events:
            index=time_index[stamp]
            if index>=end:
                break
            i=index-start
            origin=time_index.get(pivot["pivot_open_broker_epoch"]+seconds,-1)-start
            e={"at":max(i,0),"kind":kind,"geometry":"LINE","dir":pivot["direction"],
               "level":pivot["level"],"pivot":origin if 0<=origin<i else None,"carried":i<0,
               "known_closed_by_broker_epoch":stamp,"pivot_broker_epoch":pivot["pivot_open_broker_epoch"]}
            if i<0:
                prior[kind]=e
            else:
                items.append(e)
        context={}
        for name, readings in higher.items():
            parent=readings[v]
            stamps=[e[0] for e in parent]
            indices=[bisect_right(stamps,r["closed_by_broker_epoch"])-1 for r in visible]
            context[name]=[parent[j][2]["direction"] if j>=0 else None for j in indices]
        frame["variants"][v]={"events":sorted(fvg+items+list(prior.values()),key=lambda e:(e["at"],not e.get("carried",False),e["kind"])),
                              "context":context}
    return frame


def save(path,data):
    raw=canonical(data)+b"\n"
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError("Salida fuera del laboratorio.")
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_bytes()!=raw:
            raise ValueError("La evidencia ya existe y es distinta.")
    else:
        with path.open("xb") as f:
            f.write(raw)
    return path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("captures",type=Path,nargs=3)
    args=p.parse_args()
    source=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    captures={}
    for item in args.captures:
        path=item.resolve(strict=True)
        if not path.is_relative_to(source) or path.name!="velas.json":
            p.error("Se requieren capturas locales selladas.")
        c=validate(json.loads(path.read_bytes()))
        if c["capture_id"]!=path.parent.name:
            p.error("Identidad de origen incorrecta.")
        captures[c["symbol"]]=c
    if set(captures)!=set(SYMBOLS):
        p.error("Se requieren exactamente EURUSD, GBPUSD y USDJPY.")
    progress=Progress(ROOT,canonical)
    order=[(f,s) for f in FRAMES for s in SYMBOLS]
    report={"schema":"ict4.structure-comparison/1","split_broker_date":"2025-12-17","results":{},"sections":[]}
    film={"schema":"ict4.comparison/1","source":"FOREXCLUB_DEMO_LOCAL","pairs":{}}
    audit_log={}
    known={s:{} for s in SYMBOLS}
    samples={s:{} for s in SYMBOLS}
    out=ROOT/"10_LABORATORIO/Backtesting/Local/Peliculas/Comparaciones"
    try:
        for i,(f,s) in enumerate(order):
            c=captures[s]
            seconds=FRAMES[f]
            rows=c["frames"][f]["rows"]
            progress.mark("verificando",symbol=s,frame=f,done=i,total=12,candles=len(rows))
            sample,series,stats,audit=cuts(rows,seconds)
            digest=c["row_sha256"][f]
            frame=make_scene(sample,series,seconds,digest,known[s])
            known[s][f]=series
            samples[s][f]=sample
            film["pairs"].setdefault(s,{"capture_id":c["capture_id"],"frames":{}})["frames"][f]=frame
            stats.update({"source_row_sha256":digest,"display_start_broker_epoch":frame["bars"][0]["time"],
                          "display_focus_broker_epoch":frame["bars"][frame["focus"]]["time"]})
            key=f+"/"+s
            report["sections"].append(key)
            report["results"][key]=stats
            audit_log[key]={"series":series,"crossings":{"B":audit[0],"C":audit[1]}}
            print(key,json.dumps(stats,ensure_ascii=True),flush=True)
        for s in SYMBOLS:
            pair=film["pairs"][s]
            m15=pair["frames"]["M15"]
            anchor=m15["bars"][m15["focus"]]["time"]+FRAMES["M15"]
            pair["anchor"]=anchor
            pair["linked"]={}
            for i,(f,seconds) in enumerate(FRAMES.items()):
                parent={v:known[s][v] for v in list(FRAMES)[:i]}
                pair["linked"][f]=make_scene(samples[s][f],known[s][f],seconds,captures[s]["row_sha256"][f],
                                             parent,anchor=anchor)
        identity=sha256(canonical(film)).hexdigest()[:12]
        for label,data in (("pelicula",film),("resumen",report),("eventos",audit_log)):
            print(save(out/f"estructura-{identity}-{label}.json",data))
        progress.mark("terminado",done=12,total=12,candles=sum(x["bars"] for x in report["results"].values()))
    except Exception:
        progress.mark("bloqueado",total=12)
        raise


if __name__=="__main__":
    main()
