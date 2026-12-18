"""Prepare private blind M15/H4 development cards. No detector or orders."""
from bisect import bisect_right
from contextlib import closing
from hashlib import sha256
from html import escape
from pathlib import Path
import argparse
import json
import sqlite3

from preparar_revision_c2 import START, END, digest, encode, freeze

FRAMES = ("D1", "H4", "H1", "M15")
KEY = ('bias', 'external_structure', 'internal_structure', 'market_phase',
       'protected_level', 'protected_frame', 'protected_known_at_broker',
       'bias_origin', 'invalidation_level', 'previous_bias', 'bias_changed', 'reason')


def choose(db):
    def nodes(frame, kind):
        return [(i,t,json.loads(d)) for i,t,d in db.execute(
            "SELECT id,t,data FROM nodes WHERE method='C2' AND frame=? AND kind=? AND t<? ORDER BY t,id",
            (frame,kind,END))]
    def refs(i, rel):
        return db.execute("SELECT n.t,n.data FROM edges e JOIN nodes n ON n.id=e.dst "
                          "WHERE e.src=? AND e.relation=?", (i,rel)).fetchall()
    h4 = nodes("H4","BIAS")
    times = [t for _,t,_ in h4]
    bars = {f:nodes(f,"CANDLE") for f in FRAMES}
    cuts = {f:[t for _,t,_ in bars[f]] for f in FRAMES}
    m15 = {t:d for _,t,d in bars["M15"]}
    breaks = {t:d for _,t,d in nodes("M15","BOS") if d["accepted"]}
    turn_m15 = {t for _,t,d in nodes("M15","CHoCH") if d["accepted"]}
    boundary = {t:d["label"] for _,t,d in nodes("M15","BOUNDARY")}
    def parent(t):
        p = bisect_right(times,t)-1
        if p<0:
            return None
        i,_,d = h4[p]
        a = refs(i,"active_structure")
        if len(a)!=1 or d["state"] not in ("BULLISH","BEARISH"):
            return None
        known, payload = a[0]
        assert known<=t
        return d["state"],known,json.loads(payload)["protected"]
    targets = {}
    for t,bar in m15.items():
        if not START<=t<END:
            continue
        o=bar["open_broker_epoch"]
        a=parent(o)
        if t in boundary and boundary[t]!="EXPECTED_WEEKEND_UNVERIFIED":
            targets.setdefault("HUECO_M15",[]).append(t)
        if not a or a!=parent(t) or t in boundary:
            continue
        state,_,level=a
        up=state=="BULLISH"
        cross=(bar["close"]<level if up else bar["close"]>level)
        wick=(bar["low"]<level if up else bar["high"]>level)
        if t not in breaks:
            if t not in turn_m15 and not wick:
                targets.setdefault("CONTROL_SIN_BOS_CHOCH",[]).append(t)
            continue
        opposite=breaks[t]["direction"]==("DOWN" if up else "UP")
        group=("CIERRE_M15_NO_CONFIRMA_H4" if cross else "MECHA_M15" if wick else
               "CONTRARIO_H4_INTACTO" if opposite else None)
        if group:
            targets.setdefault(group,[]).append(t)
    for i,t,d in nodes("H4","CHoCH"):
        if not (START<=t<END and d["accepted"]):
            continue
        evidence=refs(i,"break_close")
        if len(evidence)!=1:
            raise ValueError("Missing H4 close.")
        bar=json.loads(evidence[0][1])
        a=parent(bar["open_broker_epoch"])
        if not a:
            continue
        state,_,level=a
        if (bar["close"]<level if state=="BULLISH" else bar["close"]>level) and parent(t) is None:
            p=bisect_right(times,t)-1
            if h4[p][2]["state"]=="TRANSITION":
                targets.setdefault("H4_CIERRE_PROPIO_AVISO",[]).append(t)
    expected={"HUECO_M15","CONTROL_SIN_BOS_CHOCH","CIERRE_M15_NO_CONFIRMA_H4",
              "MECHA_M15","CONTRARIO_H4_INTACTO","H4_CIERRE_PROPIO_AVISO"}
    if targets.keys()!=expected or any(len(v)<2 for v in targets.values()):
        raise ValueError({k:len(v) for k,v in targets.items()})
    def cid(t):
        return sha256(f"E07-M15-H4-v1:{t}".encode()).hexdigest()[:12]
    key={}
    cards=[]
    chosen=set()
    for group in sorted(targets):
        picks=[t for t in sorted(set(targets[group]),key=cid) if t not in chosen][:2]
        if len(picks)!=2:
            raise ValueError("Not enough unique controls.")
        for t in picks:
            chosen.add(t)
            tokens={}
            for f in FRAMES:
                end=bisect_right(cuts[f],t)
                tokens[f]=[d for _,at,d in bars[f][max(0,end-36):end] if at<=t]
                assert tokens[f] and all(d["closed_by_broker_epoch"]<=t for d in tokens[f])
            cards.append({"id":cid(t),"cut_broker":t,"closed_candles":tokens})
            key[cid(t)]={"sample_group":group,"cut_broker":t}
    return sorted(cards,key=lambda a:a["id"]),key


def render(cards):
    page=['<!doctype html><meta charset="utf-8"><title>ICT4 E07</title>',
          '<style>body{font:16px system-ui;max-width:1100px;margin:auto}article{border-top:2px solid #334155;margin-top:2em}.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}svg{width:100%;background:#f1f5f9}h3{margin:0}small{color:#475569}</style>',
          '<h1>ICT4 | Revisi&oacute;n ciega E07</h1><p>Solo velas cerradas al corte. Eje del br&oacute;ker, no UTC certificado. Identifica tu nivel y desde cu&aacute;ndo lo conoces; separa retroceso, quiebre, mecha y falta de evidencia. No estimes rentabilidad.</p>']
    for case in cards:
        page.append(f'<article><h2>{escape(case["id"])} | corte {case["cut_broker"]}</h2><div class="charts">')
        for f,rs in case["closed_candles"].items():
            lo=min(r["low"] for r in rs); hi=max(r["high"] for r in rs)
            def y(v):
                return 142-124*(v-lo)/(hi-lo or 1)
            dx=440/max(len(rs),1)
            page.append(f'<section><h3>{f}</h3><small>Rango {lo:.5f} a {hi:.5f}</small><svg viewBox="0 0 450 154" role="img" aria-label="{f}">')
            for j,r in enumerate(rs):
                x=5+dx*(j+.5); a,b=y(r["open"]),y(r["close"])
                c="#087f5b" if r["close"]>=r["open"] else "#c92a2a"
                title=f'{r["closed_by_broker_epoch"]}: O {r["open"]}, H {r["high"]}, L {r["low"]}, C {r["close"]}'
                page.append(f'<g><title>{title}</title><line x1="{x:.2f}" x2="{x:.2f}" y1="{y(r["high"]):.2f}" y2="{y(r["low"]):.2f}" stroke="{c}"/><rect x="{x-dx*.27:.2f}" y="{min(a,b):.2f}" width="{dx*.54:.2f}" height="{max(1,abs(a-b)):.2f}" fill="{c}"/></g>')
            page.append('</svg></section>')
        page.append('</div></article>')
    return "\n".join(page).encode()


def run(source,out):
    p=source/"estructura.sqlite3"
    seal=json.loads((source/"recibo.json").read_bytes())
    if seal["entry_authorized"] or digest(p)!=seal["sqlite_sha256"]:
        raise ValueError("Not the sealed observation-only lab graph.")
    with closing(sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)) as db:
        cards,key=choose(db)
    out.mkdir(parents=True,exist_ok=True)
    coded={"axis":"BROKER","opened_oos":False,"cases":cards}
    hashes={
        "blind_json":freeze(out/"laminas_ciegas.json",encode(coded)),
        "blind_html":freeze(out/"laminas_ciegas.html",render(cards)),
        "template":freeze(out/"plantilla_revision.json",encode({c["id"]:{k:None for k in KEY} for c in cards})),
        "key_local":freeze(out/"CLAVE_LOCAL_NO_COMPARTIR.json",encode(key)),
    }
    result={"case_count":len(cards),"sha256":hashes,"source_sha256":seal["sqlite_sha256"],
            "independent_review_received":False,"opened_oos":False,"entry_authorized":False}
    freeze(out/"recibo.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.source.resolve(),a.out.resolve()),sort_keys=True))
