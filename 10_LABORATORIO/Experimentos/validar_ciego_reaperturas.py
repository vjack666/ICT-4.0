"""Blind geometric annotation, then separate exact readback of detector marks."""
import argparse
from collections import Counter
from contextlib import closing
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from preparar_revision_c2 import START,END,digest,encode,freeze
from metodologia_causal_c2 import week, EXPECTED

OLD_FOCUS="2025-04-07"


def geometry(o):
    """Not an executable quote or a structure verdict; use only available OHLC."""
    b=o["bar"]
    if not o["previous_t"]<=b["open_broker_epoch"]<o["t"] or not o["known"]<=b["open_broker_epoch"]:
        return "INSUFICIENTE_TIEMPO"
    if o["side"] not in ("UP","DOWN"):
        raise ValueError("Invalid side.")
    parse=lambda x:Decimal(str(x))
    opened,high,low,close=map(parse,(b["open"],b["high"],b["low"],b["close"]))
    level,prev=map(parse,(o["level"],o["previous_close"]))
    if min(opened,close)<low or max(opened,close)>high or low>high:
        raise ValueError("Invalid candle.")
    s=1 if o["side"]=="UP" else -1
    op,cl,pv=(s*(v-level) for v in (opened,close,prev))
    if cl<=0:
        return "SIN_CIERRE_MAS_ALLA"
    if pv>0:
        return "PREVIO_YA_MAS_ALLA"
    if op<=0:
        return "CRUCE_DENTRO_DE_VELA"
    if s*((low if s==1 else high)-level)<0:
        return "APERTURA_MAS_ALLA_CON_RECRUCE_OBSERVABLE"
    return "APERTURA_MAS_ALLA_SIN_RECRUCE"


def extra_panel(db,exclude):
    sql="""SELECT a.frame,a.t,c.data,prev.t,prev.data,p.t,
                  json_extract(p.data,'$.direction'),json_extract(p.data,'$.level')
           FROM nodes a JOIN edges observed ON observed.src=a.id AND observed.relation='observed'
           JOIN nodes c ON c.id=observed.dst
           JOIN edges prior ON prior.src=a.id AND prior.relation='previous'
           JOIN nodes prev ON prev.id=prior.dst
           JOIN nodes prior_bias ON prior_bias.id='C:'||a.frame||':BIAS:'||prev.t||':0'
           JOIN edges ab ON ab.src=prior_bias.id AND ab.relation='active_structure'
           JOIN edges prot ON prot.src=ab.dst AND prot.relation='protected' JOIN nodes p ON p.id=prot.dst
          WHERE a.method='C' AND a.kind='BOUNDARY' AND a.t>=? AND a.t<?
            AND json_extract(a.data,'$.label')=?
            AND NOT EXISTS(SELECT 1 FROM nodes x WHERE x.frame=a.frame AND x.t=a.t AND
                x.method IN ('C','C2') AND (x.kind='REOPEN_JUMP' OR
                (x.kind IN ('BOS','CHoCH') AND json_extract(x.data,'$.accepted')=1)))"""
    options={}
    for f,t,b,pt,pr,known,s,l in db.execute(sql,(START,END,EXPECTED)):
        raw=json.loads(b)
        label=week(raw["open_broker_epoch"])
        if label in exclude or known>raw["open_broker_epoch"]:
            continue
        case={"t":t,"frame":f,"side":s,"known":known,"level":l,"previous_t":pt,
              "previous_close":json.loads(pr)["close"],"bar":{k:raw[k] for k in
              ("open_broker_epoch","open","high","low","close")}}
        ident=sha256(encode(["null-controls-v1",case])).hexdigest()[:16]
        if label not in options or ident<options[label]["id"]:
            options[label]={"id":ident,"week_on_broker_axis":label,"observation":case}
    return sorted(options.values(),key=lambda r:r["id"])[:10]


def reveal(db,o):
    sql="""SELECT n.method,n.kind,json_extract(n.data,'$.accepted'),p.t
           FROM nodes n JOIN edges e ON e.src=n.id AND e.relation='broken'
           JOIN nodes p ON p.id=e.dst
          WHERE n.t=? AND n.frame=? AND n.kind IN ('BOS','CHoCH','REOPEN_JUMP')
           AND n.method IN ('C','C2') AND json_extract(p.data,'$.direction')=?
           AND json_extract(p.data,'$.level')=? ORDER BY n.method,n.kind,p.t"""
    return [{"method":m,"kind":k,"accepted":bool(a),"known":t}
            for m,k,a,t in db.execute(sql,(o["t"],o["frame"],o["side"],o["level"]))]


def recross_context(db, o):
    out={}
    for method in ("C","C2"):
        row=db.execute("""SELECT n.t,json_extract(n.data,'$.state'),json_extract(p.data,'$.level'),
                json_extract(p.data,'$.direction') FROM nodes n
                LEFT JOIN edges e ON e.src=n.id AND e.relation='active_structure'
                LEFT JOIN edges q ON q.src=e.dst AND q.relation='protected' LEFT JOIN nodes p ON p.id=q.dst
              WHERE n.method=? AND n.frame=? AND n.kind='BIAS' AND n.t<=?
              ORDER BY n.t DESC LIMIT 1""",(method,o["frame"],o["bar"]["open_broker_epoch"])).fetchone()
        if not row:
            raise ValueError("No prior context known at reopening.")
        t,state,level,side=row
        close=o["bar"]["close"]
        crossed=None if level is None else (close<level if side=="DOWN" else close>level)
        out[method]={"prior_state":state,"prior_protection_breached":crossed,"prior_t":t}
    return out


def review(panel,run,dst):
    given=json.loads(panel.read_bytes())["cases"]
    exclude={x["week_on_broker_axis"] for x in given}|{OLD_FOCUS}
    if len(given)!=17 or len(exclude)!=18:
        raise ValueError("Expected the existing grouped panel of 17 plus the excluded episode.")
    receipt=json.loads((run/"recibo.json").read_bytes())
    graph=run/"estructura.sqlite3"
    if digest(graph)!=receipt["sqlite_sha256"] or receipt["entry_authorized"]:
        raise ValueError("Unexpected frozen graph.")
    dst.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(graph.as_uri()+"?mode=ro",uri=True)) as db:
        extra=extra_panel(db,exclude)
    assert extra and not (exclude & {x["week_on_broker_axis"] for x in extra})
    pool=sorted(given+extra,key=lambda c:c["id"])
    if len(pool)!=len({x["id"] for x in pool}):
        raise ValueError("Duplicate blinded case.")
    blinded=freeze(dst/"panel_sin_marcas.json",encode({"cases":pool}))
    classifications={x["id"]:geometry(x["observation"]) for x in pool}
    locked=freeze(dst/"etiquetas_geometria_selladas.json",encode(classifications))
    # Do not join detector decisions until both packet and price reading are sealed.
    contrasts=[]
    contexts=[]
    with closing(sqlite3.connect(graph.as_uri()+"?mode=ro",uri=True)) as db:
        for x in pool:
            obs=x["observation"]
            marks=reveal(db,obs)
            if any(m["known"]>obs["bar"]["open_broker_epoch"] for m in marks):
                raise ValueError("Future pivot in detector output.")
            if classifications[x["id"]]=="APERTURA_MAS_ALLA_CON_RECRUCE_OBSERVABLE":
                contexts.append({"id":x["id"],"frame":obs["frame"],"week":x["week_on_broker_axis"],
                                 "prior":recross_context(db,obs)})
            contrasts.append({"id":x["id"],"geometry":classifications[x["id"]],"marks":marks,
                              "cohort":"original" if x in given else "control_sin_marca"})
    metrics={}
    for cohort in ("original","control_sin_marca"):
        r=[a for a in contrasts if a["cohort"]==cohort]
        summary={"cases":len(r),"geometry":dict(Counter(q["geometry"] for q in r))}
        for m in ("C","C2"):
            summary[m]={label:sum(any(x["method"]==m and x["accepted"] and x["kind"] in ("BOS","CHoCH")
                       for x in q["marks"]) for q in r if q["geometry"]==label)
                        for label in summary["geometry"]}
        metrics[cohort]=summary
    result={"metrics":metrics,"panel_sha256":blinded,"labels_sha256":locked,
            "source_sha256":receipt["sqlite_sha256"],"external_structural_adjudication":False,
            "calendar_certified":False,"opened_oos":False,"entry_authorized":False}
    freeze(dst/"contrastes_privados.json",encode(contrasts))
    freeze(dst/"contexto_recruces.json",encode(contexts))
    freeze(dst/"recibo_geometria_ciega.json",encode(result))
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel",type=Path)
    parser.add_argument("run",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    print(json.dumps(review(args.panel.resolve(),args.run.resolve(),args.output.resolve()),sort_keys=True))
