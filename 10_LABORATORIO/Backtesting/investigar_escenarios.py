"""Versioned offline research receipts; a recipe never grants trading permission."""
from __future__ import annotations

from collections import Counter
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess

from construir_memoria import LOCAL,ROOT,metadata,open_ro
from contrato_velas import canonical

RECIPE={
    "id":"setup-estructural-observacion",
    "version":"1.0.0",
    "engine":"ICT4_MEMORY_V1_LAB_D",
    "sample_cut_broker_date":"2025-12-17",
    "hypothesis":"BOS, FVG causal, retesteo y confirmación en vela posterior",
    "mode":"OBSERVE_ONLY_NO_ORDER",
    "entry_authorized":False,
    "execution_available":False,
}
OUT=LOCAL/"Investigacion"
TERMINAL={"CONFIRMADO_OBSERVACION","INVALIDADO","SIN_CONFIRMACION","SIN_EVIDENCIA"}


def audit_recipe(db):
    manifest=metadata(db)
    if manifest["engine"]!=RECIPE["engine"] or manifest["entry_authorized"] is not False:
        raise ValueError("Origen incompatible o permiso de entrada inesperado.")
    split=int(datetime.fromisoformat(RECIPE["sample_cut_broker_date"]).replace(tzinfo=timezone.utc).timestamp())
    cohorts={}
    active={}
    total=sha256()
    for body, in db.execute("SELECT body FROM events ORDER BY seq"):
        total.update(body.encode()+b"\n")
        e=json.loads(body)
        if e["kind"]!="SCENARIO":
            continue
        state=e["payload"]["state"]
        key=e["object_id"]
        if state=="RUPTURA":
            if key in active:
                raise ValueError("Caso duplicado.")
            group="calibracion" if e["available_at"]<split else "evaluacion_reutilizada"
            active[key]=e["frame"],group,e["available_at"]
            cohorts.setdefault((e["frame"],group),Counter())["iniciados"]+=1
        else:
            frame,group,started=active[key]
            stats=cohorts[frame,group]
            if state in TERMINAL:
                # Never attribute a decision in the evaluation period to a training case before split.
                if group=="calibracion" and e["available_at"]>=split:
                    stats["cruzan_corte_excluidos"]+=1
                else:
                    stats[state]+=1
                del active[key]
            elif state in ("ZONA","RETESTEO") and not(group=="calibracion" and e["available_at"]>=split):
                stats[state]+=1
    if total.hexdigest()!=manifest["event_sha256"]:
        raise ValueError("El registro no coincide con su sello.")
    for frame,group,_ in active.values():cohorts[frame,group]["abiertos_al_final"]+=1
    blockers=["HISTORICO_NO_CERTIFICADO_INTEGRALMENTE","MUESTRA_EVALUADA_NO_ES_CIEGA",
              "SIN_REGLAS_DE_EJECUCION_COSTES_Y_RIESGO_APROBADAS"]
    return {"symbol":manifest["symbol"],"capture":manifest["capture_id"],
            "input_event_sha256":manifest["event_sha256"],"input_revision":manifest["revision"],
            "cohorts":{f+"/"+g:dict(rows) for (f,g),rows in sorted(cohorts.items())},
            "status":"DIAGNOSTICO_REPRODUCIBLE_NO_CERTIFICA_RENTABILIDAD","certification_blockers":blockers}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("database",nargs="+",type=Path)
    args=p.parse_args()
    studies=[]
    for q in args.database:
        q=q.resolve(strict=True)
        if q.suffix!=".sqlite3" or not q.is_relative_to(LOCAL):
            p.error("Utiliza almacenes sellados del laboratorio.")
        with open_ro(q) as db:
            study=audit_recipe(db)
        with open_ro(q) as db:
            if canonical(study)!=canonical(audit_recipe(db)):
                raise ValueError("El informe no se repite.")
        studies.append(study)
    revision=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
    result={"schema":"ict4.investigacion/1","recipe":RECIPE,"code_revision":revision,"studies":studies}
    raw=canonical(result)+b"\n"
    target=OUT.resolve()
    if not target.is_relative_to(LOCAL):
        p.error("Salida fuera del laboratorio.")
    target.mkdir(exist_ok=True,parents=True)
    dst=target/f"receta-observacion-{sha256(raw).hexdigest()[:12]}.json"
    if not dst.exists():
        with dst.open("xb") as f:
            f.write(raw)
    elif dst.read_bytes()!=raw:
        raise ValueError("El recibo de investigación difiere.")
    print(json.dumps({"receipt":str(dst),"symbols":[s["symbol"] for s in studies],
                      "verified_repeat_runs":len(studies),"position_orders":False}))


if __name__=="__main__":
    main()
