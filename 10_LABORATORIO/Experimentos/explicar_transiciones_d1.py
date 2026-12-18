"""Explain each development D1 transition without modifying C/C2."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import sqlite3
import sys

from ensayar_fractal_estructural import START, END, FROZEN_DEVELOPMENT_CAPTURE, sealed
from preparar_revision_c2 import freeze,encode,digest
from fractal_estructural import mapping,displacement,O,T,PO,PT
from estructura_reapertura_lab import confirmed_structure_reopen


def run(input_path,graph_dir,destination):
    meta=json.loads((graph_dir/"recibo.json").read_bytes())
    if digest(input_path)!=meta["capture_sha256"] or digest(graph_dir/"estructura.sqlite3")!=meta["sqlite_sha256"]:
        raise ValueError("Not the frozen development input.")
    capture=sealed.validate(json.loads(input_path.read_bytes()))
    if capture["symbol"]!="EURUSD" or capture["capture_id"]!=FROZEN_DEVELOPMENT_CAPTURE:
        raise ValueError("Input outside this cycle.")
    raw=[x for x in capture["frames"]["D1"]["rows"] if START<=x[O]<x[T]<END]
    step=86400
    rows,oo,tt,_,labels=mapping(raw,step,True)
    piv=displacement(rows,step,meta["scales"]["D1"])
    reopens={r[O] for r in rows if labels[tt[r[T]]]=="EXPECTED_WEEKEND_UNVERIFIED"}
    R=1735689600
    with closing(sqlite3.connect((graph_dir/"estructura.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        targets={t for (t,) in db.execute("""SELECT t FROM nodes WHERE method='C2' AND frame='D1'
            AND kind='BIAS' AND t>=? AND t<? AND json_extract(data,'$.state')='TRANSITION'""",(R,END))}
    def classify(x):
        if not x["warning"]:
            return "SAFETY_TRANSITION_WITHOUT_INTERNAL_TURN_FLAG"
        direction,warn=x["warning"]
        opposite="DOWN" if direction=="UP" else "UP"
        a,b=(x["recent"][s][-1] if x["recent"][s] else None for s in (direction,opposite))
        if x["opened"]==warn:
            return "TURN_WARNING_THIS_CLOSE"
        if not (a and b) or min(a[PO],b[PO])<warn:
            return "WAIT_FRESH_OPPOSITE_SWING_PAIR"
        levels=x["key"]
        if levels(a) in x["spent"] or levels(b) in x["spent"]:
            return "FRESH_PAIR_REQUIRES_UNSPENT_LEVEL"
        if not (b["level"]<x["close"] if direction=="UP" else b["level"]>x["close"]):
            return "OPPOSITE_LEVEL_NOT_AVAILABLE"
        return "WAIT_CLOSED_BREAK_OF_FRESH_PAIR"

    fn=confirmed_structure_reopen
    lines,start=inspect.getsourcelines(fn)
    steps=[start+i for i,line in enumerate(lines) if line.strip()=="prev=bar"]
    assert len(steps)==1
    diagnoses={}
    def inner(fr,event,arg):
        if event=="line" and fr.f_lineno==steps[0]:
            x=fr.f_locals
            t=tt[x["closed"]]
            if t in targets:
                diagnoses[t]=classify(x)
        return inner
    def tracer(fr,event,arg):
        return inner if event=="call" and fr.f_code is fn.__code__ else None
    def evaluate(rows0,piv0):
        old=sys.gettrace()
        try:
            sys.settrace(tracer)
            fn(rows0,step,piv0,reopens)
        finally:
            sys.settrace(old)
    evaluate(rows,piv)
    assert len(diagnoses)==96 and set(diagnoses)==targets
    fixed=diagnoses.copy()
    for i, row in enumerate(rows):
        stop=tt[row[T]]
        if stop in targets:
            diagnoses.clear()
            evaluate(rows[:i+1],[p for p in piv if p[PT]<=row[T]])
            assert diagnoses[stop]==fixed[stop]
    result={"transitions":len(fixed),"prefix_checks":len(fixed), "causes":dict(Counter(fixed.values())),
            "entry_authorized":False,
            "by_close_broker_axis":{datetime.fromtimestamp(t,timezone.utc).isoformat():d for t,d in sorted(fixed.items())}}
    freeze(destination/"explicacion_transiciones_d1.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("graph",type=Path)
    p.add_argument("destination",type=Path)
    a=p.parse_args()
    r=run(a.input.resolve(),a.graph.resolve(),a.destination.resolve())
    print(json.dumps({k:v for k,v in r.items() if k!="by_close_broker_axis"},sort_keys=True))
