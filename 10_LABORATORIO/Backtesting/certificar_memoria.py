"""Separate sealed-price integrity from calendar coverage and future-only evidence."""
from __future__ import annotations

from collections import Counter
from datetime import datetime,timezone
from hashlib import sha256
from math import isclose
from pathlib import Path
import argparse
import json

from exportar_pelicula import ROOT,FRAMES,canonical,validate
from construir_memoria import SOURCE,LOCAL,metadata,open_ro
from investigar_escenarios import RECIPE

VERSION="ICT4_CERTIFICATION_PILOT_1"
NAMES=("open","high","low","close")
ENGINE_FILES=(
    "04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py",
    "04_MOTOR_TECNICO/Estructura/CHOCH/choch_observacion.py",
    "04_MOTOR_TECNICO/Estructura/CHOCH/referencia_choch.py",
    "04_MOTOR_TECNICO/Memoria/estado_mercado.py",
    "04_MOTOR_TECNICO/FVG/lectura_fvg.py",
    "03_DATOS_MERCADO/Validacion/contrato_velas.py",
    "10_LABORATORIO/Experimentos/estructura_mitigacion.py",
    "10_LABORATORIO/Backtesting/exportar_pelicula.py",
    "10_LABORATORIO/Backtesting/verificar_secuencia_lab.py",
    "10_LABORATORIO/Backtesting/construir_memoria.py",
    "10_LABORATORIO/Backtesting/investigar_escenarios.py",
    "10_LABORATORIO/Backtesting/certificar_memoria.py",
)


def digest(item):
    return sha256(canonical(item)).hexdigest()


def evidence_gap(start,end,proof,scope):
    # Imported notices only after verifying provider/account/frame and dates outside this script.
    for record in proof:
        if ({k:record.get(k) for k in scope}==scope and
            record.get("start_broker_epoch")==start and record.get("end_broker_epoch")==end and
            record.get("status") in ("CIERRE_DOCUMENTADO","FALTA_DOCUMENTADA") and
            record.get("source_link","").startswith("https://") and
            len(record.get("document_sha256",""))==64 and
            all(c in "0123456789abcdef" for c in record["document_sha256"])):
            return record["status"],record["document_sha256"]
    return "SIN_EVIDENCIA_CALENDARIO",None


def aggregation(row, lower, seconds):
    opened=row["open_broker_epoch"]
    times=range(opened,opened+seconds,900)
    found=[lower.get(t) for t in times]
    if any(x is None for x in found):
        return "INCOMPLETO_M15"
    if any(x["closed_by_broker_epoch"]!=x["open_broker_epoch"]+900 for x in found):
        return "BORDE_M15_NO_ACREDITADO"
    value=(found[0]["open"],max(x["high"] for x in found),min(x["low"] for x in found),found[-1]["close"])
    return "COINCIDE" if all(isclose(a,row[k],rel_tol=0,abs_tol=1e-9) for k,a in zip(NAMES,value)) else "DIFIERE_OHLC"


def audit_frame(c,frame,peer,proof=()):
    seconds=FRAMES[frame]
    rows=c["frames"][frame]["rows"]
    scope={k:c[k] for k in ("symbol","broker","server","provider","account_mode")}
    scope["frame"]=frame
    fine={x["open_broker_epoch"]:x for x in c["frames"]["M15"]["rows"]}
    runs=[];gaps=[];pending=[];agg=Counter();start=None
    for i,row in enumerate(rows):
        t=row["open_broker_epoch"]
        close=row["closed_by_broker_epoch"]
        exact=close-t==seconds
        verdict=("CONTINUO_M15" if exact else "BORDE_NO_ACREDITADO") if frame=="M15" else (
            aggregation(row,fine,seconds) if exact else "BORDE_NO_ACREDITADO")
        acceptable=verdict in ("CONTINUO_M15","COINCIDE")
        agg[verdict]+=1
        if not exact:
            assumed=t+seconds
            status,source=evidence_gap(assumed,close,proof,scope) if close>assumed else ("CADENCIA_IRREGULAR",None)
            gaps.append({"preceding_open_broker_epoch":t,"expected_boundary_broker_epoch":assumed,
                         "next_known_boundary_broker_epoch":close,"seconds_delta":close-assumed,
                         "status":status,"calendar_receipt_sha256":source,
                         "same_boundary_in_other_pairs":sum((t,close) in s for s in peer)})
        elif not acceptable:
            pending.append({"at_broker_epoch":t,"reason":verdict})
        if acceptable:
            if start is None:start=i
        elif start is not None:
            runs.append((start,i));start=None
    if start is not None:
        runs.append((start,len(rows)))
    intervals=[{"first_open":rows[a]["open_broker_epoch"],"last_close":rows[b-1]["closed_by_broker_epoch"],
                "row_count":b-a,"row_sha256":digest(rows[a:b]),"first_row":a,"end_exclusive":b}
                for a,b in runs]
    accepted=sum(x["row_count"] for x in intervals)
    assert accepted+sum(v for k,v in agg.items() if k not in ("CONTINUO_M15","COINCIDE"))==len(rows)
    return {"scope":scope,"input_sha256":c["row_sha256"][frame],"obs":len(rows),
            "accepted_internal_only":accepted,"quarantined":len(rows)-accepted,"runs":intervals,
            "verdicts":dict(agg),"gaps":gaps,"mismatch_or_incomplete":pending}


def build_report(captures):
    gaps={}
    for c in captures:
        gaps[c["symbol"]]={f:{(r["open_broker_epoch"],r["closed_by_broker_epoch"])
            for r in c["frames"][f]["rows"] if r["closed_by_broker_epoch"]-r["open_broker_epoch"]!=FRAMES[f]} for f in FRAMES}
    reports={}
    for c in captures:
        reports[c["symbol"]]={f:audit_frame(c,f,[g[f] for s,g in gaps.items() if s!=c["symbol"]]) for f in FRAMES}
    return {"schema":VERSION,"status":"VALIDACION_INTERNA_POR_TRAMOS_NO_CALENDARIO",
            "mode":"OBSERVE_ONLY_NO_ORDER","entry_authorized":False,"capture_ids":{c["symbol"]:c["capture_id"] for c in captures},"reports":reports}


def fingerprints():
    return {f:sha256((ROOT/f).read_bytes()).hexdigest() for f in ENGINE_FILES}


def baseline_freeze(captures,report_hash,frozen_utc=None):
    utc=int(datetime.now(timezone.utc).timestamp()) if frozen_utc is None else frozen_utc
    return {"schema":"ict4.holdout.freeze/1","purpose":"OBSERVACION_FUTURA_SIN_ORDENES",
            "created_utc_epoch":utc,"recipe":RECIPE,"report_sha256":report_hash,
            "file_sha256":fingerprints(),
            "instruments":{c["symbol"]:{k:c[k] for k in ("account_mode","provider","server","broker","capture_id")}
                           for c in captures},
            "baseline_rows":{c["symbol"]:{f:{"first_open":c["frames"][f]["rows"][0]["open_broker_epoch"],
                "length":len(c["frames"][f]["rows"]),"hash":c["row_sha256"][f]} for f in FRAMES} for c in captures},
            "last_reviewed_broker_epoch":{c["symbol"]:{f:c["frames"][f]["rows"][-1]["closed_by_broker_epoch"]
                           for f in FRAMES} for c in captures},
            "warmup":"Filas hasta el corte solo inicializan; BOS inicial después del congelado y estado terminal posterior.",
            "threshold":{"minimum_dates_with_confirmed_m15_bars":5,"minimum_m15_bars_per_date":32,"minimum_closed_scenarios_m15_aggregate":30},
            "performance_certified":False,"entry_authorized":False}


def forward(memory,freeze,same_source):
    if freeze.get("schema")!="ict4.holdout.freeze/1" or freeze["file_sha256"]!=fingerprints() or freeze["recipe"]!=RECIPE:
        raise ValueError("Cambió la receta o el motor: el congelado no sirve para esta corrida.")
    m=metadata(memory)
    sym=m["symbol"]
    scope=freeze["instruments"][sym]
    if any(same_source[k]!=scope[k] for k in ("account_mode","provider","server","broker")):
        raise ValueError("No mezclar orígenes en la prueba futura.")
    if m["row_sha256"]!=same_source["row_sha256"] or m["capture_id"]!=same_source["capture_id"] or m["symbol"]!=same_source["symbol"]:
        raise ValueError("El almacén no corresponde a la captura futura.")
    baseline=freeze["baseline_rows"][sym]
    for f,entry in baseline.items():
        rows=same_source["frames"][f]["rows"]
        offset=next((i for i,r in enumerate(rows) if r["open_broker_epoch"]==entry["first_open"]),None)
        if offset is None or digest(rows[offset:offset+entry["length"]])!=entry["hash"]:
            raise ValueError("Cambió u omitió el tramo original de "+f+"; no mezclar dos historias.")
    last=freeze["last_reviewed_broker_epoch"][sym]
    # A broker label cannot establish honest UTC over DST. The most conservative allowed offset is +3h.
    utc_guard=freeze["created_utc_epoch"]+10800
    start={f:max(utc_guard,last[f]) for f in FRAMES}
    book={}; dates=Counter(); counts=Counter()
    trace_hash=sha256()
    for body, in memory.execute("SELECT body FROM events ORDER BY seq"):
        trace_hash.update(body.encode()+b"\n")
        e=json.loads(body)
        if e["frame"]!="M15" or e["available_at"]<=start["M15"]:
            continue
        # The candle itself must open after preregistration, not just become available later.
        if e["kind"]=="CANDLE" and e["source_open"]>=start["M15"] and e["available_at"]-e["source_open"]==900:
            dates[datetime.fromtimestamp(e["source_open"],timezone.utc).date().isoformat()]+=1
        if e["kind"]=="SCENARIO":
            state=e["payload"]["state"]
            oid=e["object_id"]
            if state=="RUPTURA" and e["origin_time"]>=start["M15"]:
                book[oid]=True
            elif oid in book and book[oid] and state in ("CONFIRMADO_OBSERVACION","INVALIDADO","SIN_CONFIRMACION","SIN_EVIDENCIA"):
                counts[state]+=1
                book[oid]=False
    if trace_hash.hexdigest()!=m["event_sha256"]:
        raise ValueError("La bitácora futura no conserva su sello.")
    return {"symbol":sym,"new_broker_dates":dict(dates),
            "qualified_dates":sorted(d for d,v in dates.items() if v>=freeze["threshold"]["minimum_m15_bars_per_date"]),
            "outcomes":dict(counts),
            "earliest_allowed_broker_epoch":start["M15"],"performance_certified":False,"entry_authorized":False}


def read(path):
    path=Path(path).resolve(strict=True)
    if not path.is_relative_to(SOURCE) or path.name!="velas.json":
        raise ValueError("Solo capturas locales selladas.")
    c=validate(json.loads(path.read_bytes()))
    if c["capture_id"]!=path.parent.name:
        raise ValueError("Identidad de carpeta incorrecta.")
    return c


def save(doc,name):
    dest=(LOCAL/"Certificacion").resolve()
    if not dest.is_relative_to(LOCAL):
        raise ValueError("Destino fuera de certificación local.")
    dest.mkdir(parents=True,exist_ok=True)
    raw=canonical(doc)+b"\n"
    file=dest/(name+"-"+sha256(raw).hexdigest()[:12]+".json")
    if not file.exists():
        with file.open("xb") as f:f.write(raw)
    elif file.read_bytes()!=raw:
        raise ValueError("Artefacto de certificación distinto.")
    return file


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("captures",nargs="+",type=Path)
    cli.add_argument("--congelar",action="store_true")
    cli.add_argument("--evaluar",type=Path)
    cli.add_argument("--almacen",type=Path)
    args=cli.parse_args()
    c=[read(p) for p in args.captures]
    if args.evaluar:
        if len(c)!=1 or not args.almacen or not args.almacen.resolve().is_relative_to(LOCAL):
            cli.error("Para prueba futura: una captura, un almacén y el congelado.")
        if not args.evaluar.resolve().is_relative_to((LOCAL/"Certificacion").resolve()):
            cli.error("El congelado debe provenir del directorio de certificación local.")
        raw=args.evaluar.read_bytes()
        if not args.evaluar.name.endswith("-"+sha256(raw).hexdigest()[:12]+".json"):
            cli.error("El archivo de congelación no coincide con su sello.")
        with open_ro(args.almacen) as conn:
            result=forward(conn,json.loads(raw),c[0])
        print(json.dumps(result,ensure_ascii=True))
        return
    report=build_report(c)
    receipt=save(report,"tramos")
    summary={s:{f:{k:x[k] for k in ("obs","accepted_internal_only","quarantined","verdicts")}|
                      {"gaps":len(x["gaps"]),"runs":len(x["runs"]),
                       "shared_all":sum(y["same_boundary_in_other_pairs"]==len(c)-1 for y in x["gaps"])}
                      for f,x in by_frame.items()} for s,by_frame in report["reports"].items()}
    print(json.dumps({"receipt":str(receipt),"summary":summary},ensure_ascii=True))
    if args.congelar:
        if len(c)!=3 or {x["symbol"] for x in c}!={"EURUSD","GBPUSD","USDJPY"}:
            cli.error("Congela exactamente la cohorte de tres pares.")
        obj=baseline_freeze(c,digest(report))
        print(save(obj,"congelado-observacion"))


if __name__=="__main__":
    main()
