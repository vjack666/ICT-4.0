"""Frozen-development replication of same-protection continuation candidates."""
from collections import Counter
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import median
import argparse
import json

from ensayar_fractal_estructural import FRAMES,START,SPLIT,END,sealed
from fractal_estructural import O,T,run_frame
from preparar_revision_c2 import digest,encode,freeze
from recruce_observable import describe,RECROSS,JUMP
from adjudicar_proteccion_recruce import decision,survives_wick
from metodologia_causal_c2 import week

CAPS={
    "EURUSD":"fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e",
    "GBPUSD":"fxc-eaf1ada546c7db2051d54950429232caa40a452092c65aac7d83524fa2814619",
    "USDJPY":"fxc-c3899f0cc14f00d5823645b5289cebfd005e91527e2ce88242436bba2f2e9fef",
}
CANDIDATE="CONTINUACION_CON_MISMA_PROTECCION_CANDIDATA"


def stream(rows,step,threshold,method,frame):
    g={}
    by={}
    indexed={}
    tail=None
    def emit(n,m,f,k,t,data,links):
        nonlocal tail
        g[n]=(t,data,dict(links))
        if k=="BIAS":
            tail=n
            indexed[t]=n
        if k in ("REOPEN_JUMP","BOS"):
            by.setdefault((t,k),[]).append(n)
    run_frame(rows,step,threshold,method,frame,SPLIT,emit)
    return g,by,indexed


def level(g,ident):
    if ident is None:
        return None
    at,p,_=g[ident]
    return {"known_at":at,"direction":p["direction"],"level":p["level"],
            "origin":p["pivot_open_broker_epoch"]}


def prior_at(g,idx,when,opening):
    if when not in idx or when>opening:
        raise ValueError("Prior frame snapshot unavailable or not yet known.")
    _,p,edges=g[idx[when]]
    ref=edges.get("active_structure")
    protected=level(g,g[ref][2].get("protected")) if ref else None
    if protected and protected["known_at"]>opening:
        raise ValueError("Protected anchor did not exist at open.")
    return p["state"],protected,edges.get("last_choch_reference")


def classify(rows,step,threshold,frame, evaluate_from=SPLIT):
    c,c_events,c_idx=stream(rows,step,threshold,"C",frame)
    c2,c2_events,c2_idx=stream(rows,step,threshold,"C2",frame)
    output=[]
    for (t,kind),events in sorted(c2_events.items()):
        if t<evaluate_from or kind!="REOPEN_JUMP":
            continue
        for n in events:
            _,event,edges=c2[n]
            tgt=level(c2,edges["broken"])
            _,bar,_=c2[edges["break_close"]]
            _,boundary,links=c2[edges["current_boundary"]]
            pt,previous,_=c2[links["previous"]]
            op=bar[O]
            geo=describe(bar,tgt["level"],tgt["direction"],{"known":pt,"close":previous["close"]},
                         tgt["known_at"],boundary["label"])
            stage=None
            reanchored=None
            old=None
            wick_ok=None
            if geo!=RECROSS:
                verdict="CONTROL_SIN_RECRUCE" if geo==JUMP else "GEOMETRIA_NO_VERIFICABLE"
            else:
                before,old,w=prior_at(c2,c2_idx,pt,op)
                ref_state,ref_old,_=prior_at(c,c_idx,pt,op)
                if ref_state!=before or ref_old!=old:
                    verdict="CONTEXTO_PREVIO_DISCREPANTE"
                else:
                    matches=[]
                    for a in c_events.get((t,"BOS"),()):
                        _,flag,ev=c[a]
                        if flag["accepted"] and level(c,ev["broken"])==tgt:
                            matches.append((flag["stage"],level(c,ev.get("protected"))))
                    if len(matches)>1:
                        raise ValueError("More than one reference for reviewed level.")
                    if matches:
                        stage,reanchored=matches[0]
                    wick_ok=survives_wick(bar,before,old)
                    new_wick_ok=survives_wick(bar,before,reanchored) if stage=="CONTINUACION" else None
                    verdict=decision(geo,before,tgt["direction"],old,reanchored,wick_ok,new_wick_ok,stage,bool(w))
            ref=sha256(encode([frame,t,tgt])).hexdigest()[:16]
            output.append({"id":ref,"frame":frame,"t":t,"week":week(op),"label":verdict,
                "profile_geometry":geo,"same_protection":bool(old and old==reanchored),"wick_clear":wick_ok,
                "direction":tgt["direction"],"entry_authorized":False,"accepted_as_bos":False})
    return output


def run(source,out):
    cases={}
    summary={}
    inputs={}
    prefix_count=0
    for pair,cid in CAPS.items():
        path=source/cid/"velas.json"
        inputs[pair]=digest(path)
        cap=sealed.validate(json.loads(path.read_bytes()))
        if cap["symbol"]!=pair or cap["capture_id"]!=cid or cap["account_mode"]!="DEMO":
            raise ValueError("Unapproved capture or broker mode.")
        info=summary[pair]={}
        cases[pair]=[]
        for frame,step in FRAMES.items():
            rows=[x for x in cap["frames"][frame]["rows"] if START<=x[O]<x[T]<END]
            training=[r for r in rows if r[T]<SPLIT]
            if not training or training[-1][T]>=SPLIT or rows[-1][T]>=END:
                raise ValueError("Window outside development.")
            threshold=median(log(x["high"]/x["low"]) for x in training)
            picked=classify(rows,step,threshold,frame)
            cases[pair].extend(picked)
            wanted={e["t"] for e in picked if e["label"]==CANDIDATE}
            jump=next((x["t"] for x in picked if x["label"]=="CONTROL_SIN_RECRUCE"),None)
            if jump:
                wanted.add(jump)
            for cut in sorted(wanted):
                sliced=[r for r in rows if r[T]<=cut]
                expected=[x for x in picked if x["t"]<=cut]
                if classify(sliced,step,threshold,frame)!=expected:
                    raise ValueError("Full-vs-prefix decision changed.")
                prefix_count+=1
            info[frame]={"date_count_2025":len(rows)-len(training),"scale_2024":threshold,
                "observations":dict(Counter(x["label"] for x in picked)),"prefix_checks":len(wanted)}
            print(pair,frame,info[frame]["observations"],flush=True)
    out.mkdir(parents=True,exist_ok=True)
    selected={pair:[e for e in rows if e["label"]==CANDIDATE] for pair,rows in cases.items()}
    weeks=sorted({i["week"] for r in selected.values() for i in r})
    observations=Counter(e["label"] for r in cases.values() for e in r)
    seal=freeze(out/"casos_replicacion_local.json",encode(cases))
    receipt={"input_sha256":inputs,"frames":summary,"matched_candidates":{p:len(r) for p,r in selected.items()},
        "candidates_by_frame":dict(Counter(x["frame"] for r in selected.values() for x in r)),
        "candidates_by_direction":dict(Counter(x["direction"] for r in selected.values() for x in r)),
        "candidate_weeks":weeks,"observations":dict(observations),"prefix_checks":prefix_count,
        "source_case_sha256":seal,"opened_oos":False,"entry_authorized":False,"promoted":False}
    freeze(out/"recibo_replicacion.json",encode(receipt))
    return receipt


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    a=parser.parse_args()
    print(json.dumps(run(a.source.resolve(),a.destination.resolve()),sort_keys=True))
