
"""Add mirrored educational pivot-order and opening-jump fixtures to MSG V2."""
import argparse
import json
from pathlib import Path
from hashlib import sha256
from collections import defaultdict

from capturar_autoridad_h4_didactica import candles, replay, screenshots, cases
from auditar_saltos_autoridad_h4 import geometry
from proyectar_msg_v2 import render
from replay_fractal_h4 import O,T


def geometry_fixture(seed, mirror=False):
    rows=candles(seed,mirror)
    for i,r in enumerate(rows):
        d=(i+1)/4096
        r['high']+=d
        r['low']-=d
    return rows


def sequence(rows, method):
    rep=replay(rows,method)
    frames=rep["frames"][method]
    return rep,frames


def search_orders(rows,frames):
    known=[]
    for i,f in enumerate(frames):
        if i>4 and i<len(rows)-1:
            b=rows[i];prev=rows[i-1]
            for target in known:
                s=1 if target["payload"]["side"]=="UP" else -1
                p=target["price"]
                if target["at"]>b[O] or not (s*(prev["close"]-p)<=0 and s*(b["open"]-p)<=0<s*(b["close"]-p)):
                    continue
                for protect in known:
                    q=protect["price"]
                    if (protect["at"]>b[O] or protect["payload"]["side"]==target["payload"]["side"]
                       or protect["origin"]==target["origin"] or s*(p-q)<=0 or s*(b["open"]-q)<=0):
                        continue
                    j=next(k for k,r in enumerate(rows[:i]) if r[O]==protect["origin"])
                    k=next(k for k,r in enumerate(rows[:i]) if r[O]==target["origin"])
                    if any(s*(r["close"]-q)<0 for r in rows[j+1:i+1]):continue
                    if any(s*(r["close"]-p)>0 for r in rows[k+1:i]):continue
                    tag="protector_antes" if protect["origin"]<target["origin"] else "objetivo_antes"
                    yield (tag,i,target["origin"],protect["origin"]), (target,protect)
        known.extend(n for n in f["delta"]["nodes"] if n["kind"]=="FRACTAL_CONFIRMED" and n["price"] is not None)


def install(out,mapping,tag,side,rows,rep,method,i,target,protect):
    stem=f"{tag}_{side}"
    frames=rep["frames"][method][:i+2]
    for j in (i-1,i,i+1):
        assert replay(rows[:j+1],method)["frames"][method]==frames[:j+1]
    (out/(stem+".json")).write_text(json.dumps({**rep,"frames":{method:frames}},ensure_ascii=True,separators=(",",":")),encoding="ascii")
    mapping.setdefault(tag,{})[side]=dict(cut_indices=[i-1,i,i+1],cut_seconds=[frames[j]["cut"] for j in (i-1,i,i+1)],
        node=target, geometric_other=protect,replay=stem+".json",observed_candle=rows[i])


def mirrored_jumps(rows,start,pr,mode):
    result=[dict(r) for r in rows]
    price=pr["price"]
    side=pr["payload"]["direction"]
    s=1 if side=="UP" else -1
    if s*(rows[start-1]["close"]-price)<=0:return None
    def make(i,o,c):
        result[i].update(open=o,close=c,high=max(o,c)+.125,low=min(o,c)-.125)
    make(start,price-s,price-s*.75)
    make(start+1,price-s*.75,price+s*.5 if mode=="recupera" else price-s*1.25)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("out",type=Path);a=p.parse_args()
    out=a.out.resolve();out.mkdir(exist_ok=False,parents=True)
    (out/"visor_msg_v2.html").write_bytes(render())
    mapping={}
    for seed in range(30):
        selected=[]
        for mirror in (False,True):
            rows=geometry_fixture(seed,mirror)
            rep,f=sequence(rows,"A")
            selected.append((rows,rep,dict(search_orders(rows,f))))
        for tag,i,t,pr in sorted(selected[0][2].keys()&selected[1][2].keys()):
            if tag in mapping:continue
            for side,(rows,rep,opts) in zip(("original","espejo"),selected):
                target,guard=opts[(tag,i,t,pr)]
                install(out,mapping,tag,side,rows,rep,"A",i,target,guard)
        if {"protector_antes","objetivo_antes"}<=mapping.keys():break
    for mode in ("recupera","sigue_comprometido"):
        tag="salto_"+mode
        for seed in range(30):
            pairs=[]
            for is_mirror in (False,True):
                rows=candles(seed,is_mirror)
                rep,f=sequence(rows,"C")
                starts={}
                for tx,i,n in cases(rows,f):
                    if tx!="persiste" or not 0<i<len(rows)-1: continue
                    changed=mirrored_jumps(rows,i,n,mode)
                    if changed is None:continue
                    r2,f2=sequence(changed,"C")
                    q=next((x for row in f2[:i] for x in row["delta"]["nodes"] if x["id"]==n["id"]),None)
                    if q is None:continue
                    s="DOWN" if n["payload"]["direction"]=="UP" else "UP"
                    if geometry(s,q["price"],changed[i-1]["close"],changed[i]["open"],changed[i]["close"])!="JUMP_COMPROMISED":continue
                    starts[i]=changed,r2,q
                pairs.append(starts)
            both=pairs[0].keys()&pairs[1].keys()
            if both:
                i=min(both)
                for direction,side in enumerate(("original","espejo")):
                    rows,rep,node=pairs[direction][i]
                    install(out,mapping,tag,side,rows,rep,"C",i,node,None)
                break
    assert set(mapping)=={"protector_antes","objetivo_antes","salto_recupera","salto_sigue_comprometido"},list(mapping)
    screenshots(out,mapping)
    manifest={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    (out/"recibo_orden_saltos.json").write_text(json.dumps(dict(scope="SYNTHETIC_DIDACTIC_NOT_METHOD_ACCEPTANCE",
                                       examples=mapping,sha256=manifest),ensure_ascii=True,indent=2)+"\n",encoding="ascii")
    print("Four mirrored examples, 24 real-browser captures")


if __name__=="__main__":
    main()
