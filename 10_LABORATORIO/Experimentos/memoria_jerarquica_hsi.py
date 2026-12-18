"""Read-only HSI-03 shadow: C2 principal plus a separate nested internal memory."""
import argparse
from bisect import bisect_right
from collections import Counter, deque
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sqlite3

from ensayar_fractal_estructural import SPLIT, END, FRAMES
from evidencia_cruce_hsi import classify, CONTINUOUS, UNRESOLVED
from fractal_estructural import O, T, PO, PT, mapping, displacement
from preparar_revision_c2 import digest, encode, freeze

DIRECTION={"BULLISH":"UP","BEARISH":"DOWN"}
OTHER={"UP":"DOWN","DOWN":"UP"}
# Preregistered exploratory ratio, never optimized on the 2025 evaluation.
INTERNAL_RATIO=0.5


def identify(*parts):
    return sha256(encode(parts)).hexdigest()[:24]


def micro_pivots(rows, seconds, scale, frame):
    norm, opens, closes, _, _=mapping(rows,seconds,True)
    return [{"id":identify("micro",frame,opens[p[PO]],p["direction"],p["level"]),
             "origin":opens[p[PO]],"known":closes[p[PT]],"side":p["direction"],"level":p["level"]}
            for p in displacement(norm,seconds,scale*INTERNAL_RATIO)]


def corridor(prev, opened):
    parent, anchor, cap = prev["parent"], prev["anchor"], prev["cap"]
    if prev["bias"] not in DIRECTION or not all((parent,anchor,cap)):
        return None
    side=DIRECTION[prev["bias"]]
    if (cap["side"]!=side or anchor["side"]!=OTHER[side] or cap["origin"]<parent["known"]
        or not anchor["known"]<=parent["known"]<=cap["known"]<=opened):
        return None
    low,high=(anchor["level"],cap["level"]) if side=="UP" else (cap["level"],anchor["level"])
    return (low,high) if low<high else None


def advance(state, candidates, prev, bar, bounds, boundary, seconds):
    """Apply one closed bar; never write to parent or principal state."""
    if not bounds or boundary==UNRESOLVED:
        return state, None
    lo, hi=bounds
    if not lo < bar["close"] < hi:
        return state, None
    anchor=state["anchor"]
    def eligible(p):
        return p is not None and lo<p["level"]<hi and p["known"]<=bar[O]
    def crossed(p):
        return eligible(p) and classify(prev,bar,p,boundary,seconds)["classification"]=="CLOSE_CROSS"
    if crossed(anchor):
        return {"direction":None,"anchor":None,"warning":[anchor["side"],bar[T]]}, ("CHOCH",anchor)
    recent={k:[p for p in candidates[k] if eligible(p)] for k in OTHER}
    if not all(recent.values()):
        return state, None
    up,down=recent["UP"][-1],recent["DOWN"][-1]
    side=state["direction"]
    warning=state["warning"]
    if warning:
        side=warning[0]
        if min(up["origin"],down["origin"])<warning[1]:
            return state,None
    elif not side:
        if min(map(len,recent.values()))<2:
            return state,None
        high_old,low_old=recent["UP"][-2],recent["DOWN"][-2]
        side=("UP" if high_old["level"]<up["level"] and low_old["level"]<down["level"] else
              "DOWN" if high_old["level"]>up["level"] and low_old["level"]>down["level"] else None)
    if side:
        target,new=(up,down) if side=="UP" else (down,up)
        direction_valid=(new["level"]<bar["close"] if side=="UP" else new["level"]>bar["close"])
        if crossed(target) and direction_valid:
            if anchor and new["origin"]<=anchor["origin"]:
                new=anchor
            return {"direction":side,"anchor":new,"warning":None},("BOS",target)
    return state,None


def run(rows, snapshots, seconds, scale, frame):
    pivots=micro_pivots(rows,seconds,scale,frame)
    recent={k:deque(maxlen=2) for k in OTHER}
    cursor=0
    last_choch=None
    active_id=None
    previous_event=None
    last_signature=None
    state={"direction":None,"anchor":None,"warning":None}
    accepted_bos=set()
    events=[]
    count=Counter()
    for i,bar in enumerate(rows):
        t=bar[T]
        snap=snapshots[t]
        prev=snapshots[rows[i-1][T]] if i else None
        pre_parent=prev["parent"] if prev else None
        pid=pre_parent["id"] if pre_parent else None
        post=snap["parent"]
        post_id=post["id"] if post else None
        boundary=snap["boundary"]
        if active_id!=pid or boundary==UNRESOLVED:
            state={"direction":None,"anchor":None,"warning":None}
            for values in recent.values():
                values.clear()
            active_id=pid
            accepted_bos.clear()
        while cursor<len(pivots) and pivots[cursor]["known"]<=bar[O]:
            p=pivots[cursor]
            if pre_parent and p["origin"]>=pre_parent["known"]:
                recent[p["side"]].append(p)
            cursor+=1
        bounds=corridor(prev,bar[O]) if prev else None
        marked=None
        range_ok=bool(bounds and bounds[0]<bar["close"]<bounds[1])
        invalidated_inside=bool(state["anchor"] and (not bounds or
                                  not bounds[0]<state["anchor"]["level"]<bounds[1]))
        if state["direction"] and (not range_ok or invalidated_inside):
            state={"direction":None,"anchor":None,"warning":None}
            if t>=SPLIT:
                count["scope_suspended"]+=1
        elif i and range_ok:
            candidate,marked=advance(state,recent,rows[i-1],bar,bounds,boundary,seconds)
            if marked and marked[0]=="BOS" and marked[1]["id"] in accepted_bos:
                if t>=SPLIT:
                    count["repeated_bos_suppressed"]+=1
                marked=None
            else:
                state=candidate
                if marked and marked[0]=="BOS":
                    accepted_bos.add(marked[1]["id"])
        marker=None
        if marked:
            kind,p=marked
            marker={"id":identify("hsi03",frame,kind,t,p["id"],pid),"kind":kind,
                    "known":t,"level_id":p["id"],"level_known":p["known"],"level":p,
                    "parent_id":pid,"parent_known":pre_parent["known"],
                    "anchor_id":state["anchor"]["id"] if state["anchor"] else None}
            assert pre_parent["known"]<=bar[O] and p["known"]<=bar[O]<t
            if kind=="CHOCH":
                last_choch=marker["id"]
        # Parent updates have authority over child scope, not vice versa.
        if pid!=post_id:
            state={"direction":None,"anchor":None,"warning":None}
        principal={k:snap[k] for k in ("bias","parent","anchor","last_choch")}
        internal={"direction":state["direction"],"anchor":state["anchor"],"warning":state["warning"],
                  "last_choch":last_choch,"parent_id":post_id if post_id==pid else None,
                  "status":"ACTIVE" if state["direction"] else "TRANSITION" if state["warning"] else
                  "WAIT_PARENT_OR_CORRIDOR" if not range_ok or pid!=post_id else "WAIT_STRUCTURE"}
        payload={"principal":principal,"internal":internal,"entry_authorized":False,
                 "scope":"OBSERVE_ONLY_NO_ORDER"}
        signature=sha256(encode(payload)).hexdigest()
        if signature!=last_signature or marker:
            eid=identify("state",frame,t,signature)
            events.append({"id":eid,"known":t,"previous_id":previous_event,"state":payload,"marker":marker})
            previous_event=eid
            last_signature=signature
        if t>=SPLIT:
            count["cuts"]+=1
            count["corridor_prior"]+=bool(bounds)
            count["close_inside_prior_corridor"]+=range_ok
            if range_ok and boundary==CONTINUOUS:
                count["continuous_inside"]+=1
                eligible={k:sum(bounds[0]<p["level"]<bounds[1] for p in q) for k,q in recent.items()}
                count["one_confirmed_each"]+=all(eligible.values())
                count["two_confirmed_each"]+=all(n>=2 for n in eligible.values())
            count["simultaneous_directions"]+=bool(internal["direction"] and principal["bias"] in DIRECTION)
            count["internal_countertrend"]+=bool(internal["direction"] and
                principal["bias"] in DIRECTION and internal["direction"]!=DIRECTION[principal["bias"]])
            count["principal_diff"]+=principal["bias"]!=snap["bias"] or principal["anchor"]!=snap["anchor"]
            if marker:
                count[marker["kind"]]+=1
    return events, dict(count)


def as_of(events, cut):
    i=bisect_right(events,cut,key=lambda e:e["known"])-1
    return events[i]["state"] if i>=0 else None


def records(db, frame):
    rows=[json.loads(d) for d, in db.execute("""SELECT data FROM nodes WHERE method='C2'
        AND frame=? AND kind='CANDLE' AND t<? ORDER BY t""",(frame,END))]
    sql="""SELECT b.t,json_extract(b.data,'$.state'),a.id,a.t,p.id,p.t,p.data,h.id,h.t,h.data,
             l.id,l.t,l.data,z.id,json_extract(g.data,'$.label')
        FROM nodes b
        LEFT JOIN edges ea ON ea.src=b.id AND ea.relation='active_structure' LEFT JOIN nodes a ON a.id=ea.dst
        LEFT JOIN edges ep ON ep.src=a.id AND ep.relation='protected' LEFT JOIN nodes p ON p.id=ep.dst
        LEFT JOIN edges eh ON eh.src=b.id AND eh.relation='UP' LEFT JOIN nodes h ON h.id=eh.dst
        LEFT JOIN edges el ON el.src=b.id AND el.relation='DOWN' LEFT JOIN nodes l ON l.id=el.dst
        LEFT JOIN edges ez ON ez.src=b.id AND ez.relation='last_choch_reference' LEFT JOIN nodes z ON z.id=ez.dst
        LEFT JOIN edges eg ON eg.src=b.id AND eg.relation='boundary' LEFT JOIN nodes g ON g.id=eg.dst
        WHERE b.method='C2' AND b.frame=? AND b.kind='BIAS' AND b.t<? ORDER BY b.t"""
    def point(key,known,data):
        if key is None:
            return None
        p=json.loads(data)
        return {"id":key,"known":known,"origin":p[PO],"side":p["direction"],"level":p["level"]}
    out={}
    for t,side,a,at,p,pt,pd,h,ht,hd,l,lt,ld,z,label in db.execute(sql,(frame,END)):
        assert t not in out
        out[t]={"bias":side,"parent":{"id":a,"known":at} if a else None,
                "anchor":point(p,pt,pd),"cap":point(h,ht,hd) if side=="BULLISH" else point(l,lt,ld),
                "last_choch":z,"boundary":label or CONTINUOUS}
    assert set(out)=={r[T] for r in rows}
    return rows,out



def render_panel(cards):
    colors={"UP":"#67e0a3","DOWN":"#f291aa","BULLISH":"#67e0a3","BEARISH":"#f291aa",
            "TRANSITION":"#ffcf70","NEUTRAL":"#829df5"}
    title="ICT4 HSI-03 | Dos memorias, desarrollo 2025"
    html=["<!doctype html><meta charset=utf-8><title>"+title+"</title>",
          "<style>body{font:16px system-ui;background:#101829;color:#eef4ff;margin:3vw}svg{width:100%;max-width:1100px}small,summary{color:#b6c6e2}li{margin:.2em}</style>",
          "<h1>"+title+"</h1><p>Verde: alcista. Rosa: bajista. Amarillo: transicion. Azul: rango. Gris: sin direccion.</p>",
          "<p>Panel de laboratorio, no grafico de precios ni senal. Escala horizontal: cierres observados, no dias calendario. Eje del broker, UTC no certificado.</p>"]
    for frame,(times,events) in cards.items():
        html.append(f"<h2>{frame}</h2><svg viewBox='0 0 1100 55' role='img' aria-label='Estados por cierre {frame}'>")
        # A block covers only contiguous index runs with the same displayed state.
        for layer,y in (("principal",6),("internal",30)):
            html.append(f"<text x='0' y='{y+13}' font-size='14' fill='#eff7ff'>{layer}</text>")
            buf=[]
            for t in times:
                v=as_of(events,t)[layer]
                buf.append(v.get("bias",v.get("direction") or v.get("status","UNKNOWN")))
            from itertools import groupby
            i=0
            for state, group in groupby(buf):
                n=sum(1 for _ in group)
                pos=102+980*i/len(buf); width=980*n/len(buf)
                a=datetime.fromtimestamp(times[i],timezone.utc).date().isoformat()
                b=datetime.fromtimestamp(times[i+n-1],timezone.utc).date().isoformat()
                html.append(f"<rect x='{pos:.4f}' y='{y}' width='{width:.4f}' height='16' fill='{colors.get(state,'#34415d')}'><title>{a} a {b}: {escape(str(state))}</title></rect>")
                i+=n
        html.append("</svg>")
        marks=[e for e in events if e["marker"] and e["known"]>=SPLIT]
        html.append(f"<details><summary>{len(marks)} cambios internos, con padre y fecha</summary><ul>")
        for e in marks:
            m=e["marker"]
            t=datetime.fromtimestamp(e["known"],timezone.utc).isoformat()
            html.append(f"<li>{t} {m['kind']} interno; padre {escape(m['parent_id'])}</li>")
        html.append("</ul></details>")
    return "".join(html).encode("utf-8")


def audit(bundle,dest):
    path=bundle/"estructura.sqlite3"
    receipt=json.loads((bundle/"recibo.json").read_bytes())
    if digest(path)!=receipt["sqlite_sha256"] or receipt["entry_authorized"] is not False:
        raise ValueError("Unexpected or executable input.")
    result={"baseline_sha256":receipt["sqlite_sha256"],"development_year":2025,
            "internal_ratio_frozen_for_experiment":INTERNAL_RATIO,"frames":{},
            "entry_authorized":False,"opened_oos":False,"independent_labels":False}
    dest.mkdir(parents=True,exist_ok=True)
    panel={}
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        for frame,seconds in FRAMES.items():
            rows, snaps=records(db,frame)
            scale=receipt["scales"][frame]
            events,count=run(rows,snaps,seconds,scale,frame)
            available=[e["known"] for e in events]
            assert available==sorted(set(available))
            by_time={r[T]:i for i,r in enumerate(rows)}
            eval_times=[r[T] for r in rows if SPLIT<=r[T]<END]
            selected=set(eval_times[::max(1,len(eval_times)//12)])|{eval_times[-1]}
            marked=[e["known"] for e in events if e["marker"] and e["known"]>=SPLIT]
            selected.update(marked[::max(1,len(marked)//8)])
            snapshots_from_journal=0
            for t in eval_times:
                state=as_of(events,t)
                if any(state["principal"][k]!=snaps[t][k] for k in ("bias","parent","anchor","last_choch")):
                    raise ValueError("Shadow changed the frozen principal state.")
                snapshots_from_journal+=1
            for t in selected:
                i=by_time[t]
                prefix,_=run(rows[:i+1],snaps,seconds,scale,frame)
                assert prefix==events[:bisect_right(available,t)]
            assert all(e["previous_id"]==(events[i-1]["id"] if i else None) for i,e in enumerate(events))
            body=encode(events)
            key=freeze(dest/f"grafo_{frame}_PRIVADO.json",body)
            panel[frame]=(eval_times,events)
            result["frames"][frame]={**count,"journal_nodes":len(events),
                 "journal_sha256":key,"prefixes_rebuilt":len(selected),
                 "snapshots_from_journal":snapshots_from_journal}
    result["panel_sha256"]=freeze(dest/"estado_doble_PRIVADO.html",render_panel(panel))
    freeze(dest/"recibo_hsi03.json",encode(result))
    return result


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle",type=Path)
    ap.add_argument("dest",type=Path)
    a=ap.parse_args()
    print(json.dumps(audit(a.bundle.resolve(),a.dest.resolve()),indent=2,sort_keys=True))
