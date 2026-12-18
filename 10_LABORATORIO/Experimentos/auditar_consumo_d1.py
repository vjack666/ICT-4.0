"""Instrument the frozen C2 reducer without changing its decisions."""
import argparse
from collections import Counter
import inspect
import json
from pathlib import Path
import sqlite3
import sys

from explicar_transiciones_d1 import mapping, displacement, confirmed_structure_reopen, O,T,PO,PT
from ensayar_fractal_estructural import SPLIT,END,digests
from preparar_revision_c2 import digest,encode,freeze


def trace(rows, oo, tt, pivots, reopenings):
    fn=confirmed_structure_reopen
    source,first=inspect.getsourcelines(fn)
    def line(fragment):
        indices=[first+i for i,x in enumerate(source) if x.strip().startswith(fragment)]
        if len(indices)!=1:
            raise ValueError("Frozen trace signature changed.")
        return indices[0]
    start=line("opened, closed, close =")
    end=line("spent.update(hits)")
    step=86400
    before={}
    ledger=[]
    by_key={(x["direction"],x[PO]):x for x in pivots}
    def view(p):
        return None if not p else {"side":p["direction"],"origin":oo[p[PO]],
                                    "known":tt[p[PT]],"level":p["level"]}
    def inner(fr,event,arg):
        if event!="line":
            return inner
        x=fr.f_locals
        if fr.f_lineno==start:
            before.clear()
            before.update(trend=x["trend"],warning=x["warning"],anchor=view(x["anchor"]))
        if fr.f_lineno==end and tt[x["closed"]]>=SPLIT:
            hits=x["hits"]-x["spent"]
            events=[(k,x["key"](p)) for at,k,p,_,_ in x["events"] if at==x["closed"]]
            bos={i for k,i in events if k=="BOS"}
            turn={i for k,i in events if k=="CHoCH"}
            gap=x["opened"]-x["prev"][O]!=step
            def reason(i):
                if i in bos: return "BOS"
                if gap: return "UNRESOLVED_GAP_CONSUMPTION"
                if i in turn: return "CHOCH_WARNING"
                if turn: return "OTHER_LEVEL_ON_CHOCH_CLOSE"
                if x["direction"] is None: return "NO_CLASSIFIABLE_DIRECTION"
                if not x["target"] or x["key"](x["target"])!=i: return "NOT_DIRECTIONAL_TARGET"
                if not x["fresh_pair"]:
                    a,b=x["target"],x["other"]
                    return ("WARNING_PAIR_MISSING" if not b else
                            "WARNING_PAIR_PREDATES_WARNING" if min(a[PO],b[PO])<x["warning"][1] else
                            "WARNING_PAIR_OTHER_ALREADY_SPENT" if x["key"](b) in x["spent"] else
                            "WARNING_PAIR_OTHER_CROSSED" if x["key"](b) in x["hits"] else
                            "WARNING_PAIR_OTHER_WRONG_SIDE")
                if not (x["available"] or before["trend"]):
                    return "NO_USABLE_OPPOSITE_PROTECTION"
                raise ValueError("Unclassified consumed level.")
            for ident in sorted(hits):
                p=view(by_key[ident])
                o=oo[x["opened"]]
                t=tt[x["closed"]]
                if p["known"]>o:
                    raise ValueError("Consumed level not yet knowable.")
                bid=before.copy()
                if bid["warning"]: bid["warning"]=[bid["warning"][0],oo[bid["warning"][1]]]
                open_price=x["bar"]["open"]
                through=open_price>p["level"] if p["side"]=="UP" else open_price<p["level"]
                ledger.append({"level":p,"candle_open_time":o,"cut":t,"previous_close":x["prev"]["close"],
                               "open":open_price,"close":x["close"],
                               "opened_beyond_level":through,"gap":gap,"reason":reason(ident),
                               "before":bid,"after_anchor":view(x["anchor"]),"after_trend":x["trend"]})
        return inner
    def outer(fr,event,arg):
        return inner if event=="call" and fr.f_code is fn.__code__ else None
    old=sys.gettrace()
    try:
        sys.settrace(outer)
        events=fn(rows,step,pivots,reopenings)
    finally:
        sys.settrace(old)
    return ledger,events


def run(bundle,dest):
    p=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    if digest(p)!=seal["sqlite_sha256"] or seal["entry_authorized"]:
        raise ValueError("C2 graph integrity or scope failed.")
    with sqlite3.connect(p.as_uri()+"?mode=ro",uri=True) as db:
        raw=[json.loads(x[0]) for x in db.execute("SELECT data FROM nodes WHERE "
            "method='C2' AND frame='D1' AND kind='CANDLE' AND t<? ORDER BY t",(END,))]
        cuts={t:json.loads(d)["state"] for t,d in db.execute("SELECT t,data FROM nodes WHERE "
            "method='C2' AND frame='D1' AND kind='BIAS' AND t<? ORDER BY t",(END,))}
    scale=seal["scales"]["D1"]
    h,_=digests(raw,86400,scale,"C2","D1",SPLIT)
    if h!=seal["stream_sha256"]["C2"]["D1"]:
        raise ValueError("Frozen C2 output changed.")
    rows,oo,tt,_,labels=mapping(raw,86400,True)
    pivots=displacement(rows,86400,scale)
    reopenings={r[O] for r in rows if labels[tt[r[T]]]=="EXPECTED_WEEKEND_UNVERIFIED"}
    ledger,events=trace(rows,oo,tt,pivots,reopenings)
    for item in ledger:
        cut=item["cut"]
        idx=next(i for i,r in enumerate(rows) if tt[r[T]]==cut)
        prefix,_=trace(rows[:idx+1],oo,tt,[x for x in pivots if x[PT]<=rows[idx][T]],reopenings)
        if prefix!=[r for r in ledger if r["cut"]<=cut]:
            raise ValueError("Future-dependent trace.")
    key=Counter(x["reason"] for x in ledger)
    if len(ledger)!=32 or key["BOS"]!=8 or sum(tt[t]>=SPLIT and k=="BOS" for t,k,*_ in events)!=8:
        raise ValueError("Does not match old counters.")
    prev_cut={}
    for prev,now in zip(sorted(cuts),sorted(cuts)[1:]):
        prev_cut[now]=prev
    for item in ledger:
        cut=item["cut"]
        item["bias_before"]=cuts[prev_cut[cut]]
        item["bias_after"]=cuts[cut]
        item["boundary"]=labels[cut]
    dest.mkdir(parents=True,exist_ok=True)
    proof=freeze(dest/"ledger_f02a_PRIVADO.json",encode(ledger))
    report={"counts":dict(key),"total_consumed":len(ledger),"without_bos":len(ledger)-key["BOS"],
            "prefixes":len({x["cut"] for x in ledger}),"ledger_sha256":proof,
            "source_sha256":seal["sqlite_sha256"],"c2_stream_sha256":h,
            "entry_authorized":False,"opened_oos":False,"independent_adjudication":False}
    freeze(dest/"recibo_f02a.json",encode(report))
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.bundle.resolve(),a.out.resolve()),sort_keys=True))
