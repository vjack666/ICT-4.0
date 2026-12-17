"""Read-only verification of a BOS -> FVG -> retest -> outcome sequence on LAB D."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path

from exportar_pelicula import ROOT, FRAMES, canonical, lab_frame, validate


def trace(rows, events, seconds):
    by_bar={}
    for event in events:
        by_bar.setdefault(event["at"],[]).append(event)
    pending=None
    log=[]
    prev=None

    def mark(i,state,reason):
        log.append({"at":i,"setup":pending["break"],"direction":pending["direction"],
                    "zone":pending.get("zone"),"state":state,"reason":reason,"entry_authorized":False})

    for i,bar in enumerate(rows):
        t=bar["time"]
        if pending and prev is not None and t-prev!=seconds:
            mark(i,"SIN_EVIDENCIA","HUECO_ENTRE_VELAS")
            pending=None
        current=by_bar.get(i,())
        breaks=[e for e in current if e["kind"] in ("BOS","CHoCH")]
        if len(breaks)>1:
            raise ValueError("LAB D debe dar como máximo una lectura estructural por cierre.")
        structural=breaks[0] if breaks else None
        if pending and pending.get("zone") is not None:
            z=pending["zone"]
            near,far=(z["high"],z["low"]) if pending["direction"]=="UP" else (z["low"],z["high"])
            crossed=bar["close"]<far if pending["direction"]=="UP" else bar["close"]>far
            if crossed:
                mark(i,"INVALIDADO","CIERRE_CRUZA_BORDE_OPUESTO")
                pending=None
            elif structural and structural["kind"]=="CHoCH" and structural["dir"]!=pending["direction"]:
                mark(i,"INVALIDADO","CHOCH_EN_SENTIDO_CONTRARIO")
                pending=None
            elif i>z["at"]:
                if "retest" not in pending and bar["low"]<=z["high"] and bar["high"]>=z["low"]:
                    pending["retest"]=i
                    mark(i,"RETESTEO","RANGO_TOCÓ_LA_ZONA")
                elif "retest" in pending and (bar["close"]>near if pending["direction"]=="UP" else bar["close"]<near):
                    mark(i,"CONFIRMADO_OBSERVACION","CIERRE_SEPARADO_A_FAVOR_DEL_BOS")
                    pending=None

        if structural and structural["kind"]=="BOS":
            if pending:
                mark(i,"SIN_CONFIRMACION","NUEVO_BOS_REEMPLAZA_CASO")
            pending={"break":i,"direction":structural["dir"]}
            mark(i,"RUPTURA","BOS_CONFIRMADO")
        if pending and "zone" not in pending:
            if i>pending["break"]+2:
                mark(i,"SIN_CONFIRMACION","SIN_FVG_VINCULADO_AL_IMPULSO")
                pending=None
            elif structural and structural["kind"]=="CHoCH" and structural["dir"]!=pending["direction"]:
                mark(i,"INVALIDADO","CHOCH_EN_SENTIDO_CONTRARIO")
                pending=None
            else:
                zone=next((e for e in current if e["kind"]=="FVG" and e["dir"]==pending["direction"]),None)
                if zone is not None:
                    pending["zone"]={k:zone[k] for k in ("at","low","high")}
                    mark(i,"ZONA","FVG_DEL_MISMO_IMPULSO")
        prev=t
    return log


def verify(packet, paths):
    if packet["profile"]!="LAB_D":
        raise ValueError("Use la película del experimento D.")
    cap=validate(json.loads(paths.read_bytes()))
    if cap["capture_id"]!=packet["capture_id"] or cap["symbol"]!=packet["symbol"]:
        raise ValueError("Película y velas no corresponden a la misma captura.")
    reports,all_events={},{}
    for name,seconds in FRAMES.items():
        d=packet["frames"][name]
        rows=cap["frames"][name]["rows"]
        artifact=lab_frame(rows,seconds)
        if any(artifact[k]!=d[k] for k in ("bars","events")) or d["source_row_sha256"]!=cap["row_sha256"][name]:
            raise ValueError("La película no coincide con lo que devuelve el motor D.")
        result=trace(d["bars"],d["events"],seconds)
        for n in (len(rows)//5,len(rows)//2,len(rows)*4//5):
            prefix=lab_frame(rows[:n],seconds)
            assert trace(prefix["bars"],prefix["events"],seconds)==[e for e in result if e["at"]<n]
        states=Counter(e["state"] for e in result)
        reports[name]={"candles":len(rows),"prefixes":3,"states":dict(states),
                       "latest_examples":{s:e for e in result if (s:=e["state"]) in
                        ("CONFIRMADO_OBSERVACION","INVALIDADO","SIN_EVIDENCIA")}}
        for e in reports[name]["latest_examples"].values():
            e["closed_broker_epoch"]=rows[e["at"]]["closed_by_broker_epoch"]
        all_events[name]=result
    return reports,all_events


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movies",nargs="+",type=Path)
    args=parser.parse_args()
    base=(ROOT/"10_LABORATORIO/Backtesting/Local/Peliculas").resolve()
    source=(ROOT/"03_DATOS_MERCADO/Snapshots/Local").resolve()
    sums={}
    for path in args.movies:
        path=path.resolve(strict=True)
        if not path.is_relative_to(base) or not path.name.endswith("-lab-d.json"):
            parser.error("Se requiere una película D local.")
        packet=json.loads(path.read_bytes())
        candle=(source/packet["capture_id"]/"velas.json").resolve(strict=True)
        if not candle.is_relative_to(source):
            parser.error("Origen fuera de capturas locales.")
        report,log=verify(packet,candle)
        sums[packet["symbol"]]=report
        target=base/"Secuencias"
        output=canonical({"schema":"ict4.lab.setup-audit/1","capture":packet["capture_id"],"symbol":packet["symbol"],
                          "mode":"OBSERVE_ONLY_NO_ORDER","entry_authorized":False,"summary":report,"events":log})+b"\n"
        target=target.resolve()
        if not target.is_relative_to(base):
            raise ValueError("Salida fuera del laboratorio.")
        target.mkdir(parents=True,exist_ok=True)
        path=target/f"{packet['symbol']}-{sha256(output).hexdigest()[:12]}-secuencias.json"
        if not path.exists():
            with path.open("xb") as f:f.write(output)
        elif path.read_bytes()!=output:
            raise ValueError("La evidencia guardada difiere.")
        print(path,flush=True)
    print(json.dumps(sums))


if __name__=="__main__":
    main()
