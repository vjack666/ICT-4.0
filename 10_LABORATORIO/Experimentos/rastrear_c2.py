"""Causal development-only audit of three omitted close-throughs; no detector mutation."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import sqlite3
import sys

from ensayar_fractal_estructural import FRAMES, ROOT, START, END, sealed, FROZEN_DEVELOPMENT_CAPTURE
from fractal_estructural import mapping, displacement, O, T, PO, PT
from estructura_reapertura_lab import confirmed_structure_reopen
from preparar_revision_c2 import digest, encode, freeze

LABEL = "EXPECTED_WEEKEND_UNVERIFIED"
TARGET_OPEN_DATES = {"2025-04-06","2025-04-07"}


def snapshot(loc,expected,to_real):
    key=loc["key"]
    proj=lambda p:None if p is None else {"opens_at":to_real[p[PO]],"side":p["direction"],
                                    "matches_reviewed_level":p["level"]==expected}
    return {"trend":loc["trend"],"anchor":proj(loc["anchor"]),
            "warning":None if not loc["warning"] else [loc["warning"][0],to_real[loc["warning"][1]]],
            "tested_side":proj(loc["up"] if loc["review_side"]=="UP" else loc["down"]),
            "reviewed_spent":any(key(p) in loc["spent"] for p in (loc["up"],loc["down"],loc["anchor"])
                                 if p and p["direction"]==loc["review_side"] and p["level"]==expected)}


def trace(rows,step,pivots,reopens,real_close,real_open,targets):
    """Trace frozen code at its pre-cross decision line without copying its logic."""
    f=confirmed_structure_reopen
    lines, origin=inspect.getsourcelines(f)
    required=[origin+i for i,line in enumerate(lines) if line.lstrip().startswith("hits = ")]
    assert len(required)==1
    lineage={}
    def local(fr,event,arg):
        if event=="line" and fr.f_lineno==required[0]:
            ctx=fr.f_locals
            t=real_close[ctx["closed"]]
            for case in targets.get(t,()):
                lineage[case["id"]]=snapshot({**ctx,"review_side":case["side"]},case["level"],real_open)
        return local
    def enter(fr,event,arg):
        return local if event=="call" and fr.f_code is f.__code__ else None
    old=sys.gettrace()
    try:
        sys.settrace(enter)
        events=f(rows,step,pivots,reopens)
    finally:
        sys.settrace(old)
    return events,lineage


def target_hit(events,tt,c):
    return any(tt[t]==c["cut"] and kind=="BOS" and p["direction"]==c["side"] and p["level"]==c["level"]
               for t,kind,p,_,_ in events)


def date(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime("%Y-%m-%d")


def investigate(run):
    source=ROOT/"03_DATOS_MERCADO/Snapshots/Local"/FROZEN_DEVELOPMENT_CAPTURE/"velas.json"
    receipt=json.loads((run/"recibo.json").read_bytes())
    dbfile=run/"estructura.sqlite3"
    if digest(dbfile)!=receipt["sqlite_sha256"] or digest(source)!=receipt["capture_sha256"]:
        raise ValueError("Input differs from the frozen replay.")
    packet=run/"Revision_Ciega"
    cases=json.loads((packet/"evidencia_ciega.json").read_bytes())["cases"]
    labels=json.loads((packet/"control_mecanico_sellado.json").read_bytes())
    answers={x["case"]:x for x in json.loads((run/"clave_revision_LOCAL.json").read_bytes())}
    grouped=defaultdict(lambda: defaultdict(list))
    for x in cases:
        a=answers[x["id"]]
        if labels[x["id"]]=="CRUCE_EN_CIERRE" and a["C"]=="BOS" and a["C2"]!="BOS":
            grouped[x["frame"]][x["cut"]].append(x)
    assert CounterFrames(grouped)=={"H1":2,"M15":1}
    cap=sealed.validate(json.loads(source.read_bytes()))
    result=[]
    with closing(sqlite3.connect(dbfile.as_uri()+"?mode=ro",uri=True)) as db:
        for f,targets in sorted(grouped.items()):
            step=FRAMES[f]
            for t,cases_at in sorted(targets.items()):
                # Recompute through each case's own cut only. No later bar may influence it.
                rows=[r for r in cap["frames"][f]["rows"] if START<=r[O]<r[T]<=t<END]
                normal,opens,closes,_,lab=mapping(rows,step,True)
                pivots=displacement(normal,step,receipt["scales"][f])
                all_gaps={r[O] for r in normal if lab[closes[r[T]]]==LABEL}
                recent_gap={k for k in all_gaps if date(opens[k]) in TARGET_OPEN_DATES}
                assert len(recent_gap)==1
                configurations={"C":set(),"C2":all_gaps,"C2_except_reopening":all_gaps-recent_gap,
                                "C_at_reopening_only":recent_gap}
                runs={k:trace(normal,step,pivots,rs,closes,opens,{t:cases_at}) for k,rs in configurations.items()}
                for c in cases_at:
                    hit={k:target_hit(events,closes,c) for k,(events,_) in runs.items()}
                    assert hit["C"] and not hit["C2"]
                    verdict={}
                    for m in ("C","C2"):
                        rec=db.execute("SELECT data FROM nodes WHERE id=?",(f"{m}:{f}:BIAS:{t}:0",)).fetchone()
                        verdict[m]=json.loads(rec[0])["state"]
                    reopen=next(iter(recent_gap))
                    result.append({"case":c["id"],"frame":f,"case_date_broker":date(t),
                        "reopening_date_broker":date(opens[reopen]),"causal_bos":hit,
                        "pre_close":{k:lineage[c["id"]] for k,(_,lineage) in runs.items()},
                        "bias_at_cut":verdict})
    return result


def CounterFrames(group):
    return {f:sum(map(len,x.values())) for f,x in group.items()}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    args=p.parse_args()
    run=args.run.resolve()
    audit=investigate(run)
    receipt={"cases":audit,"reserved_data_opened":False,"entry_authorized":False}
    freeze(run/"Revision_Ciega"/"rastreo_contrafactual.json",encode(receipt))
    print(json.dumps(receipt,sort_keys=True))
