"""HSI-05 offline parity: engine packet -> graph and candle-step replay."""
import argparse
from bisect import bisect_left,bisect_right
from collections import Counter
from contextlib import closing
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import sqlite3

from ensayar_fractal_estructural import FRAMES,SPLIT,END
from evidencia_cruce_hsi import O, T
from memoria_jerarquica_hsi import as_of
from preparar_revision_c2 import digest,encode,freeze


def sha(x):
    return sha256(encode(x)).hexdigest()


def projection(rows, journal, bands, outer, cut, frame):
    """Only the producer computes visibility, phase, momentum and authority."""
    n=bisect_right(rows,cut,key=lambda x:x[T])
    if not n or rows[n-1][T]!=cut or cut>=END:
        raise ValueError("A session packet requires a true sealed close.")
    tail=rows[max(0,n-80):n]
    view=as_of(journal,cut)
    if not view:
        raise ValueError("Missing causal market state.")
    principal,internal=view["principal"],view["internal"]
    prior=tail[-2] if len(tail)>1 else None
    current=tail[-1]
    delta=current["close"]-prior["close"] if prior and current[O]==prior[T] else None
    momentum="UNKNOWN" if delta is None else "UP" if delta>0 else "DOWN" if delta<0 else "FLAT"
    expected={"BULLISH":"UP","BEARISH":"DOWN"}.get(principal["bias"])
    phase=("TRANSITION" if principal["bias"]=="TRANSITION" else "RANGE" if principal["bias"]=="NEUTRAL" else
           "UNKNOWN" if not expected else "RETRACEMENT_CANDIDATE" if internal["direction"] not in (None,expected)
           else "DIRECTIONAL_CONTEXT")
    prot={"state":"PRESENT" if principal["anchor"] else "UNCONFIRMED",
          "level":principal["anchor"]}
    entries=[]
    # Latest active principal BOS and most recent CHoCH reference, not clones.
    refs=[(principal["parent"] or {}).get("id"),principal["last_choch"]]
    for key in refs:
        if key:
            node=outer[key]
            if node["known"]>cut:
                raise ValueError("Future principal mark.")
            entries.append({**node,"state":"REFERENCE" if node["kind"]=="CHoCH" else "ACTIVE"})
    eligible=[x["marker"] for x in journal if x["known"]<=cut and x["marker"]]
    references={}
    for item in reversed(eligible):
        if item["kind"] in references:
            continue
        if (item["kind"]=="CHOCH" and item["id"]==internal["last_choch"]
            or item["kind"]=="BOS" and internal["direction"] and item["parent_id"]==internal["parent_id"]):
            references[item["kind"]]=item
    for x in references.values():
        p=x["level"]
        entries.append({"id":x["id"],"kind":"CHoCH" if x["kind"]=="CHOCH" else "BOS",
                        "scope":"INTERNAL","known":x["known"],"origin":p["origin"],"price":p["level"],
                        "state":"REFERENCE" if x["kind"]=="CHOCH" else "ACTIVE"})
    for z in bands:
        if z["known"]<=cut and (z["end"] is None or cut<z["end"]) and z["known"]>=tail[0][O]:
            # The consumer must not receive the later invalidation timestamp.
            entries.append({k:v for k,v in z.items() if k!="end"})
    if any(x["known"]>cut or x["origin"]>x["known"] for x in entries):
        raise ValueError("Future mark in consumer packet.")
    return {"schema":"ict4.hsi05/1","frame":frame,"cut":cut,"pair":"EURUSD",
            "entry_authorized":False,"state":{"bias":principal["bias"],"momentum":momentum,
            "phase":phase,"protection":prot},"candles":tail,
            "marks":sorted(entries,key=lambda d:d["id"])}


def svg(pkt):
    rows=pkt["candles"]; marks=pkt["marks"]; at=rows[0][O]
    values=[b[k] for b in rows for k in ("high","low")]
    for m in marks:
        values.extend([m["price"]] if "price" in m else [m["low"],m["high"]])
    lo,hi=min(values),max(values)
    clip=lambda t:max(0,bisect_left(rows,t,key=lambda x:x[T]))
    dx=900/len(rows)
    fx=lambda i:20+(min(i,len(rows)-1)+.5)*dx
    fy=lambda v:220-(v-lo)*195/max(hi-lo,1e-10)
    buf=['<svg viewBox="0 0 940 238" role="img" aria-label="Replay histórico">']
    for m in marks:
        p=escape(encode(m).decode(),quote=True)
        attrs=f'data-record="{p}"'
        x1=fx(clip(max(m["origin"],at)))
        x2=fx(clip(m["known"]))
        if m["kind"]=="FVG":
            y1,y2=fy(m["high"]),fy(m["low"])
            buf.append(f'<rect {attrs} x="{x1:.4f}" width="{max(dx*.3,fx(len(rows)-1)-x1):.4f}" y="{y1:.4f}" height="{y2-y1:.4f}" fill="#6987d5" opacity=".27"/>')
        else:
            y=fy(m["price"]); c="#f6d27a" if m["kind"]=="BOS" else "#cf9bff"
            buf.append(f'<line {attrs} x1="{x1:.4f}" x2="{max(x2,x1+dx*.25):.4f}" y1="{y:.4f}" y2="{y:.4f}" stroke="{c}" stroke-width="2" stroke-dasharray="{"4 3" if m["scope"]=="INTERNAL" else "none"}"/>')
    for i,b in enumerate(rows):
        x=fx(i);o,c=fy(b["open"]),fy(b["close"]); col="#68d6a7" if c<=o else "#f09bad"
        buf.append(f'<path d="M{x:.4f} {fy(b["high"]):.4f}V{fy(b["low"]):.4f}" stroke="{col}"/>')
        buf.append(f'<rect x="{x-dx*.29:.4f}" y="{min(o,c):.4f}" width="{dx*.58:.4f}" height="{max(1,abs(c-o)):.4f}" fill="{col}"/>')
    buf.append("</svg>")
    return "".join(buf)


class AuditDom(HTMLParser):
    def __init__(self):
        super().__init__()
        self.signals=[]
    def handle_starttag(self,tag,attrs):
        x=dict(attrs)
        if "data-record" not in x:
            return
        obj=json.loads(x["data-record"])
        if obj["kind"]=="FVG":
            if tag!="rect" or float(x["height"])<=0 or not obj["low"]<obj["high"]:
                raise ValueError("Wrong FVG geometry.")
        elif tag!="line" or x["y1"]!=x["y2"]:
            raise ValueError("BOS/CHoCH must be a horizontal line.")
        self.signals.append(obj)


def prove_packet(pkt):
    graphic=svg(pkt); dom=AuditDom(); dom.feed(graphic)
    if sorted(dom.signals,key=lambda x:x["id"])!=pkt["marks"]:
        raise ValueError("Chart changed motor evidence.")
    replay=json.loads(encode(pkt))
    if pkt!=replay:
        raise ValueError("Replay differs from source packet.")
    if pkt["candles"][-1][T]!=pkt["cut"] or any(b[T]>pkt["cut"] for b in pkt["candles"]):
        raise ValueError("Replay exposed future candle.")
    return {"packet":replay,"graphic":graphic,"sha256":sha(pkt)}


def evidence(db,frame):
    rows=[json.loads(d) for d, in db.execute("""SELECT data FROM nodes WHERE method='C2'
          AND frame=? AND kind='CANDLE' AND t<? ORDER BY t""",(frame,END))]
    outer={}
    for i,t,k,pr in db.execute("""SELECT a.id,a.t,a.kind,p.data FROM nodes a
         JOIN edges e ON e.src=a.id AND e.relation='broken' JOIN nodes p ON p.id=e.dst
         WHERE a.method='C2' AND a.frame=? AND a.kind IN ('BOS','CHoCH') AND a.t<?""",(frame,END)):
        p=json.loads(pr)
        outer[i]={"id":i,"kind":k,"scope":"PRINCIPAL","known":t,"origin":p["pivot_open_broker_epoch"],"price":p["level"]}
    ends={}
    for kind in ("FVG_INVALIDATED","FVG_COVERAGE_LOST"):
        for key,t in db.execute("""SELECT e.dst,z.t FROM nodes z JOIN edges e ON e.src=z.id
              AND e.relation='zone' WHERE z.method='C2' AND z.frame=? AND z.kind=? AND z.t<?""",(frame,kind,END)):
            ends[key]=min(t,ends.get(key,t))
    zones=[]
    for i,t,d in db.execute("""SELECT a.id,a.t,a.data FROM nodes a WHERE a.method='C2'
              AND a.frame=? AND a.kind='FVG' AND a.t<? ORDER BY a.t""",(frame,END)):
        stop=ends.get(i)
        z=json.loads(d)
        zones.append({"id":i,"kind":"FVG","scope":"PRINCIPAL","known":t,"origin":z.get("open_broker_epoch",t),
                      "low":z["low"],"high":z["high"],"end":stop,"state":"ACTIVE"})
    return rows,outer,zones


def replay_page(packets):
    payload=encode(packets).decode().replace("<","\\u003c")
    # Precomputed SVG is part of the packet; the player only switches exact cuts.
    return ("""<!doctype html><meta charset=utf-8><title>HSI-05 Replay privado</title>
<style>body{font:16px system-ui;background:#101927;color:#eaf1ff;padding:2rem}main{max-width:1070px}svg{width:100%;background:#1a2639}button{margin:.3rem}pre{white-space:pre-wrap}</style>
<main><h1>HSI-05 | Replay de laboratorio</h1><p>Escenas de desarrollo, sin órdenes. No son una señal de entrada.</p>
<select id="frame" aria-label="Temporalidad"></select><button id="prev">Atrás</button><button id="play">Play</button>
<button id="next">Una vela</button><select id="speed" aria-label="Velocidad"><option>1</option><option>2</option><option>3</option></select>
<output id="cut"></output><pre id="state"></pre><div id="chart"></div></main>
<script id="pack" type="application/json">"""+payload+"""</script><script>
const E=id=>document.getElementById(id), data=JSON.parse(E("pack").textContent);
let index=0,timer=null;
for(const key of Object.keys(data)){const opt=document.createElement("option");opt.value=key;opt.textContent=key;E("frame").append(opt)}
function current(){return data[E("frame").value][index]}
function stop(){clearInterval(timer);timer=null;E("play").textContent="Play"}
function render(){const x=current();E("cut").textContent=new Date(x.packet.cut*1000).toISOString().slice(0,16)+" (eje bróker)";
 E("state").textContent=JSON.stringify(x.packet.state,null,2);E("chart").innerHTML=x.graphic;
 E("prev").disabled=index===0; E("next").disabled=index===data[E("frame").value].length-1;
 document.body.dataset.hash=x.sha256;document.body.dataset.cut=String(x.packet.cut)}
function move(n){if(index+n<0||index+n>=data[E("frame").value].length){stop();return}index+=n;render()}
E("frame").onchange=()=>{stop();index=0;render()}; E("prev").onclick=()=>{stop();move(-1)};
E("next").onclick=()=>{stop();move(1)};E("speed").onchange=stop;
E("play").onclick=()=>{if(timer){stop();return}E("play").textContent="Pausa";timer=setInterval(()=>move(1),[650,330,140][Number(E("speed").value)-1]);};
render();</script>""").encode("utf-8")


def audit(bundle, memory, dest):
    dbpath=bundle/"estructura.sqlite3"
    seal=json.loads((memory/"recibo_hsi03.json").read_bytes())
    if digest(dbpath)!=seal["baseline_sha256"] or seal["opened_oos"] or seal["entry_authorized"]:
        raise ValueError("Unverified producer lineage.")
    outputs={}; stats={}
    with closing(sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)) as db:
        for frame in FRAMES:
            trace=memory/f"grafo_{frame}_PRIVADO.json"
            if digest(trace)!=seal["frames"][frame]["journal_sha256"]:
                raise ValueError("Shadow journal altered.")
            full=json.loads(trace.read_bytes())
            rows,outer,zones=evidence(db,frame)
            times=[x[T] for x in rows]; indices={t:i for i,t in enumerate(times)}
            candidates=[z for z in zones if SPLIT<=z["known"]<END and z["end"] in indices
                        and 1<=indices[z["end"]]-indices[z["known"]]<35]
            if not candidates:
                raise ValueError("No exact positive/negative lifecycle case.")
            z=candidates[0]
            chosen={indices[z["known"]], indices[z["end"]]}
            for k in ("BOS","CHoCH"):
                found=next((v["known"] for v in outer.values() if v["kind"]==k and v["known"]>=SPLIT),None)
                if found: chosen.add(indices[found])
            for k in ("BOS","CHOCH"):
                found=next((e["known"] for e in full if e["marker"] and e["marker"]["kind"]==k and e["known"]>=SPLIT),None)
                if found: chosen.add(indices[found])
            # Separate short consecutive clips around changes; each next button moves one true close.
            selected=sorted({i for middle in chosen for i in range(max(1,middle-2),min(len(times),middle+3))})
            receipt=[]; tags=Counter()
            groups=[]
            for i in selected:
                if not groups or i!=groups[-1][-1]+1:
                    groups.append([])
                groups[-1].append(i)
            for j,group in enumerate(groups,1):
                key=f"{frame} | clip {j}"
                outputs[key]=[]
                for i in group:
                    t=times[i]
                    pkt=projection(rows,full,zones,outer,t,frame)
                    short=projection(rows[:i+1],[x for x in full if x["known"]<=t],
                                     [m for m in zones if m["known"]<=t],outer,t,frame)
                    if pkt!=short:
                        raise ValueError("A later input changed the rendered cut.")
                    result=prove_packet(pkt)
                    outputs[key].append(result);receipt.append(result["sha256"])
                    tags.update(m["kind"] for m in pkt["marks"])
                    if t in (times[indices[z["known"]]-1],z["known"],z["end"]):
                        if any(m["id"]==z["id"] for m in pkt["marks"])!=(t==z["known"]):
                            raise ValueError("Zone lifecycle parity changed.")
            stats[frame]={"cuts":len(receipt),"clips":len(groups),"visible_types":dict(tags),"hash":sha(receipt)}
    dest.mkdir(parents=True,exist_ok=True)
    movie=replay_page(outputs)
    result={"frames":stats,"producer_sha256":seal["baseline_sha256"],"replay_html_sha256":
            freeze(dest/"REPLAY_HSI05_PRIVADO.html",movie),"entry_authorized":False,"opened_oos":False}
    freeze(dest/"recibo_hsi05.json",encode(result))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("bundle","memory","dest"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(audit(*(x.resolve() for x in vars(a).values())),indent=2))
