"""D1 shadow ablation: independent fractals first, authority links afterwards."""
import argparse
from collections import Counter, deque
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from ensayar_fractal_estructural import SPLIT,END
from evidencia_cruce_hsi import classify,CONTINUOUS,TOLERATED,UNRESOLVED,O,T
from fractal_estructural import mapping,displacement,PO,PT
from memoria_jerarquica_hsi import records,corridor,identify,as_of
from preparar_revision_c2 import digest,encode,freeze

STEP=86400
SIDES=("UP","DOWN")
OPPOSITE={"UP":"DOWN","DOWN":"UP"}
DIRECTION={"UP":"BULLISH","DOWN":"BEARISH"}


def extract(rows,method,narrow,scale,*,tolerate_96h=False):
    norm,oo,tt,segments,labels=mapping(rows,STEP,True,tolerate_96h=tolerate_96h)
    if method=="displacement":
        raw=displacement(norm,STEP,scale*(.5 if narrow else 1))
    elif method=="fixed":
        width=2 if narrow else 5
        raw=[]
        for i in range(width,len(norm)-width):
            chunk=norm[i-width:i+width+1]
            if len({segments[oo[x[O]]] for x in chunk})!=1:
                continue
            for side,field,ex in (("UP","high",max),("DOWN","low",min)):
                values=[b[field] for b in chunk]
                v=values[width]
                if v==ex(values) and values.count(v)==1:
                    raw.append({"direction":side,"level":v,PO:norm[i][O],PT:norm[i+width][T]})
    else:
        raise ValueError("Unknown geometry.")
    out=[]
    for p in raw:
        origin,known=oo[p[PO]],tt[p[PT]]
        out.append({"id":identify(method,narrow,origin,p["direction"],p["level"]),
                    "origin":origin,"known":known,"side":p["direction"],"level":p["level"]})
    return out,segments,labels


def compromised_at_reopening(bar, point):
    """Open or close beyond protection compromises it; a wick alone is not a break."""
    level=point["level"]
    return (max(bar["open"],bar["close"])>level if point["side"]=="UP"
            else min(bar["open"],bar["close"])<level)


def lane(rows, pivots, segments, labels):
    """A lane receives only its own pivots and candles; it cannot read the other."""
    recent={k:deque(maxlen=2) for k in SIDES}
    seen=set()
    trend=anchor=warning=birth=None
    q=0
    stream=[]
    for i,b in enumerate(rows):
        t=b[T]; bar_open=b[O]; seg=segments[bar_open]
        if labels[t]==UNRESOLVED:
            for m in recent.values():m.clear()
            seen.clear()
            trend=anchor=warning=birth=None
        while q<len(pivots) and pivots[q]["known"]<=bar_open:
            p=pivots[q];q+=1
            if segments[p["origin"]]==seg:
                recent[p["side"]].append(p)
        hit=None
        if i and labels[t]!=UNRESOLVED:
            prev=rows[i-1]
            def cross(p):
                return p is not None and classify(prev,b,p,labels[t],STEP)["classification"]=="CLOSE_CROSS"
            compromised=anchor and labels[t]==TOLERATED and compromised_at_reopening(b,anchor)
            if anchor and (compromised or (b["close"]<anchor["level"] if trend=="UP" else b["close"]>anchor["level"])):
                if cross(anchor):
                    hit={"kind":"CHOCH","target":anchor,"protection":anchor}
                warning=(OPPOSITE[trend],t)
                trend=anchor=birth=None
            elif all(recent.values()):
                h,l=recent["UP"][-1],recent["DOWN"][-1]
                side=trend
                if not side and min(map(len,recent.values()))>=2:
                    oldh,oldl=recent["UP"][0],recent["DOWN"][0]
                    side=("UP" if oldh["level"]<h["level"] and oldl["level"]<l["level"] else
                          "DOWN" if oldh["level"]>h["level"] and oldl["level"]>l["level"] else None)
                    if warning and (side!=warning[0] or min(h["origin"],l["origin"])<warning[1]):
                        side=None
                if side:
                    target,other=(h,l) if side=="UP" else (l,h)
                    if target["id"] not in seen and cross(target) and (
                        other["level"]<b["close"] if side=="UP" else other["level"]>b["close"]):
                        if anchor is None or other["origin"]>anchor["origin"]:
                            anchor=other
                        trend=side;warning=None;birth=t;seen.add(target["id"])
                        hit={"kind":"BOS","target":target,"protection":anchor}
        cap=recent[trend][-1] if trend and recent[trend] else None
        stream.append({"cut":t,"bias":DIRECTION.get(trend,"TRANSITION" if warning else "UNKNOWN"),
             "anchor":anchor,"cap":cap,"birth":birth,"mark":hit})
    return stream


def parent_link(parent,event,b):
    """Optional link after detection, never an input to either lane."""
    if event is None or event["kind"]!="BOS" or not parent["anchor"] or not parent["cap"]:
        return None
    a,cap=parent["anchor"],parent["cap"]
    known=parent["birth"]
    if known is None or max(known,a["known"],cap["known"])>b[O]:
        return None
    lo,hi=sorted((a["level"],cap["level"]))
    if any(not lo<x<hi for x in (event["target"]["level"],event["protection"]["level"],b["close"])):
        return None
    return {"parent":identify("D1-parent",known,a["id"]),"known":known,"anchor":a["id"]}


def compare_method(rows,snaps,method,scale):
    outer,seg,labels=extract(rows,method,False,scale)
    inner,_,_=extract(rows,method,True,scale)
    p=lane(rows,outer,seg,labels)
    q=lane(rows,inner,seg,labels)
    cuts=[i for i,b in enumerate(rows) if SPLIT<=b[T]<END]
    assert len(cuts)==259
    for i in cuts:
        rr=rows[:i+1]
        po,ss,ll=extract(rr,method,False,scale)
        qi,_,_=extract(rr,method,True,scale)
        assert lane(rr,po,ss,ll)==p[:i+1]
        assert lane(rr,qi,ss,ll)==q[:i+1]
    metrics=Counter({"daily_cuts":len(cuts),"prefix_pairs":len(cuts)})
    disagreements=Counter(); details=[]
    for i in cuts:
        b=rows[i]
        external=p[i];internal=q[i]
        c2=snaps[rows[i-1][T]]
        pe=external["bias"]; ki=internal["bias"]
        metrics["external_directional"]+=pe in DIRECTION.values()
        metrics["internal_directional"]+=ki in DIRECTION.values()
        metrics["directions_opposed"]+={pe,ki}==set(DIRECTION.values())
        metrics["internal_direction_when_external_unset"]+=ki in DIRECTION.values() and pe not in DIRECTION.values()
        disagreements[(snaps[b[T]]["bias"],pe)]+=1
        event=internal["mark"]
        if not event: continue
        kind=event["kind"].lower()
        metrics["internal_"+kind]+=1
        span=corridor(c2,b[O])
        prices=(event["target"]["level"],event["protection"]["level"],b["close"])
        why=("NO_C2_CORRIDOR" if not span else "OUTSIDE_C2_CORRIDOR" if not all(span[0]<x<span[1] for x in prices)
             else "PREDATES_C2_PARENT" if event["target"]["origin"]<c2["parent"]["known"] or
                    event["protection"]["origin"]<c2["parent"]["known"] else "WITHIN_C2_CORRIDOR_AND_PARENT")
        metrics["gate_"+kind+"_"+why]+=1
        link=parent_link(p[i-1],event,b)
        metrics["assigned_experimental_parent"]+=bool(link)
        details.append({"cut":b[T],"internal_event":event,"c2_gate":why,"experimental_parent":link})
    return {"counts":dict(metrics),"external_state_c2_cross_tab":[[a,b,n] for (a,b),n in sorted(disagreements.items())],
            "confirmed_2025_pivots":{"external":sum(x["known"]>=SPLIT for x in outer),
                                     "internal":sum(x["known"]>=SPLIT for x in inner)}},details


def audit(bundle,shadow,dest):
    dbfile=bundle/"estructura.sqlite3"
    seal=json.loads((bundle/"recibo.json").read_bytes())
    stable=json.loads((shadow/"recibo_hsi03.json").read_bytes())
    old=shadow/"grafo_D1_PRIVADO.json"
    if (digest(dbfile)!=seal["sqlite_sha256"] or seal["sqlite_sha256"]!=stable["baseline_sha256"]
        or stable["opened_oos"] or seal["entry_authorized"] is not False
        or digest(old)!=stable["frames"]["D1"]["journal_sha256"]):
        raise ValueError("Frozen lineage mismatch")
    with closing(sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True)) as cx:
        rows,snaps=records(cx,"D1")
    reference=json.loads(old.read_bytes())
    result={"base_c2_sha256":seal["sqlite_sha256"],"cut_count":259,"holdout_opened":False,"entry_authorized":False,
            "no_ground_truth":True,"existing_hsi":stable["frames"]["D1"],"experiments":{}}
    result["existing_hsi"]["external_directional"]=sum(SPLIT<=t<END and s["bias"] in DIRECTION.values()
                                                       for t,s in snaps.items())
    assert all(as_of(reference,b[T])["principal"]["bias"]==snaps[b[T]]["bias"] for b in rows)
    private={}
    for m in ("fixed","displacement"):
        result["experiments"][m],private[m]=compare_method(rows,snaps,m,seal["scales"]["D1"])
    def by_event(method):
        return {(e["cut"],e["internal_event"]["kind"],e["internal_event"]["target"]["level"]):e
                for e in private[method]}
    a,b=by_event("fixed"),by_event("displacement")
    paired=Counter()
    for key in a.keys()&b.keys():
        one,two=a[key],b[key]
        kind=key[1]
        paired[kind]+=1
        paired[kind+"_same_protection_price"]+=(
            one["internal_event"]["protection"]["level"]==two["internal_event"]["protection"]["level"])
        paired[kind+"_no_corridor_in_either"]+=(one["c2_gate"]==two["c2_gate"]=="NO_C2_CORRIDOR")
    result["shared_cut_kind_price"]=dict(paired)
    dest.mkdir(parents=True,exist_ok=True)
    freeze(dest/"CONTRASTE_HSI_D1_PRIVADO.json",encode(private))
    freeze(dest/"recibo_contraste_hsi_d1.json",encode(result))
    return result


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    for k in ("bundle","shadow","dest"):
        a.add_argument(k,type=Path)
    q=a.parse_args()
    print(json.dumps(audit(*(x.resolve() for x in (q.bundle,q.shadow,q.dest))),indent=2,sort_keys=True))
