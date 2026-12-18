"""Causal audit of protected anchors. No detector calls or runtime modifications."""
from collections import Counter
from contextlib import closing
from decimal import Decimal
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sqlite3

from preparar_revision_c2 import digest,encode,freeze,START
from recruce_observable import RECROSS


def survives_wick(candle, regime, protection):
    if regime not in ("BULLISH","BEARISH") or not protection or protection["known_at"]>candle["open_broker_epoch"]:
        return None
    expected="DOWN" if regime=="BULLISH" else "UP"
    if protection["direction"]!=expected:
        raise ValueError("Protection is on the wrong side of the trend.")
    if regime=="BEARISH":
        return Decimal(str(candle["high"]))<Decimal(str(protection["level"]))
    return Decimal(str(candle["low"]))>Decimal(str(protection["level"]))


def decision(geom, regime, side, prior, prospective, wick_ok, new_wick_ok, stage, warning):
    if geom!=RECROSS:
        return "NO_RECRUCE_OBSERVADO"
    if regime=="TRANSITION":
        return "GIRO_EN_ESPERA_DE_CONFIRMACION_ESTRUCTURAL" if warning else "TRANSICION_SIN_ANCLA_ACTIVA"
    if (regime,side) not in (("BEARISH","DOWN"),("BULLISH","UP")):
        return "SIN_CONTINUACION_DE_REGIMEN_VIGENTE"
    if not prior or not wick_ok:
        return "PROTECCION_NO_ACREDITADA_INTACTA"
    if not prospective or stage!="CONTINUACION":
        return "SIN_REFERENCIA_DE_CONTINUACION"
    if prior==prospective:
        return "CONTINUACION_CON_MISMA_PROTECCION_CANDIDATA"
    return "CONTINUACION_REANCLARIA_CANDIDATA" if new_wick_ok else "NUEVO_ANCLAJE_NO_PROBADO_EN_LA_VELA"


def level_at(db,pid,cut):
    if pid is None:
        return None
    at,raw=db.execute("SELECT t,data FROM nodes WHERE id=? AND kind='EXTREME'",(pid,)).fetchone()
    if at>cut:
        raise ValueError("Protected or broken level not known at opening.")
    p=json.loads(raw)
    return {"known_at":at,"origin":p["pivot_open_broker_epoch"],"direction":p["direction"],"level":p["level"]}


def edge(db,node,name):
    if node is None:
        return None
    rows=db.execute("SELECT dst FROM edges WHERE src=? AND relation=?",(node,name)).fetchall()
    if len(rows)>1:
        raise ValueError("Ambiguous evidence edge.")
    return rows[0][0] if rows else None


def prior_snapshot(db,method,frame,cut):
    row=db.execute("""SELECT id,t,data FROM nodes WHERE method=? AND frame=? AND kind='BIAS' AND t<=?
                      ORDER BY t DESC LIMIT 1""",(method,frame,cut)).fetchone()
    if row is None:
        raise ValueError("Missing prior state.")
    ident,t,raw=row
    return ident,t,json.loads(raw)


def audit(db,event):
    if event["accepted_as_bos"] or event["entry_authorized"]:
        raise ValueError("Diagnostic event is not a read-only observation.")
    t,f=event["at"],event["frame"]
    parents=event["parents"]
    candle=json.loads(db.execute("SELECT data FROM nodes WHERE id=?",(parents["closed_candle"],)).fetchone()[0])
    op=candle["open_broker_epoch"]
    if candle["closed_by_broker_epoch"]!=t or op>=t:
        raise ValueError("Wrong candle or decision cut.")
    left=prior_snapshot(db,"C",f,op)
    right=prior_snapshot(db,"C2",f,op)
    if left[1]!=right[1] or edge(db,left[0],"cut").replace("C:","C2:",1)!=edge(db,right[0],"cut"):
        raise ValueError("Prior views do not share a candle.")
    if right[0]!=parents.get("prior_structure"):
        raise ValueError("Overlay cites a different previous structure.")
    la=edge(db,left[0],"active_structure")
    ra=edge(db,right[0],"active_structure")
    lh,rh=edge(db,la,"protected"),edge(db,ra,"protected")
    old=level_at(db,rh,op)
    oldc=level_at(db,lh,op)
    if left[2]["state"]!=right[2]["state"] or oldc!=old:
        return {"id":event["id"],"kind":"PRIOR_CONTEXT_DIFFERS","at":t}
    regime=right[2]["state"]
    candidate=None
    stage=None
    newprotect=None
    offers=db.execute("""SELECT id,data FROM nodes WHERE method='C' AND frame=? AND t=?
                        AND kind='BOS' AND json_extract(data,'$.accepted')=1""",(f,t)).fetchall()
    pivot=level_at(db,parents["known_level"],op)
    for eid,raw in offers:
        if level_at(db,edge(db,eid,"broken"),op)==pivot:
            if candidate is not None:
                raise ValueError("Ambiguous legacy continuation.")
            candidate=eid
            stage=json.loads(raw)["stage"]
            newprotect=level_at(db,edge(db,eid,"protected"),op)
    w=edge(db,right[0],"last_choch_reference") if regime=="TRANSITION" else None
    if w and db.execute("SELECT t FROM nodes WHERE id=?",(w,)).fetchone()[0]>op:
        raise ValueError("Transition reference from the future.")
    intact=survives_wick(candle,regime,old)
    next_intact=survives_wick(candle,regime,newprotect) if newprotect and stage=="CONTINUACION" else None
    kind=decision(event["kind"],regime,event["side"],old,newprotect,intact,next_intact,stage,bool(w))
    return {"id":event["id"],"at":t,"frame":f,"kind":kind,"prior_regime":regime,"same_prior_anchor":True,
            "prior_protection":rh,"legacy_after_anchor":edge(db,candidate,"protected"),
            "protection_known_before_open":old is not None,"wick_clear_of_prior_protection":intact,
            "wick_clear_of_proposed_protection":next_intact,"transition_warning":w,
            "legacy_stage":stage,"calendar_certified":False,"entry_authorized":False,
            "accepted_as_bos":False}


def run(graph_dir,overlay_dir,output):
    graph=graph_dir/"estructura.sqlite3"
    rec=json.loads((graph_dir/"recibo.json").read_bytes())
    overlay=overlay_dir/"overlay_grafo_c4.json"
    c4=json.loads((overlay_dir/"recibo_c4.json").read_bytes())
    if digest(graph)!=rec["sqlite_sha256"] or (digest(overlay)!=c4["overlay_sha256"] or
       c4["source_sha256"]!=rec["sqlite_sha256"] or c4["entry_authorized"]):
        raise ValueError("Sources or receipts do not match.")
    events=[e for e in json.loads(overlay.read_bytes())["events"] if e["at"]>=START]
    r=[]
    with closing(sqlite3.connect(graph.as_uri()+"?mode=ro",uri=True)) as db:
        for event in events:
            if event["kind"]==RECROSS:
                r.append(audit(db,event))
    if len(r)!=3 or len(events)!=23:
        raise ValueError("Unexpected frozen research cohort.")
    output.mkdir(parents=True,exist_ok=True)
    details=freeze(output/"linaje_de_niveles.json",encode(r))
    result={"recrosses":len(r),"negative_jumps":len(events)-len(r),
            "category_counts":dict(Counter(x["kind"] for x in r)),
            "cases":[{k:x.get(k) for k in ("at","frame","kind","prior_regime",
                          "wick_clear_of_prior_protection","wick_clear_of_proposed_protection")} for x in r],
            "details_sha256":details,"graph_sha256":rec["sqlite_sha256"],"overlay_sha256":c4["overlay_sha256"],
            "oos_opened":False,"entry_authorized":False,"changed_bias":0}
    freeze(output/"recibo_proteccion.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("graph_dir",type=Path)
    p.add_argument("overlay_dir",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.graph_dir.resolve(),a.overlay_dir.resolve(),a.output.resolve()),sort_keys=True))
