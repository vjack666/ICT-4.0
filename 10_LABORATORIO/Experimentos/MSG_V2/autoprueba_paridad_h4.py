"""Offline J6: compare independent SQLite expectations and actual Chromium SVG/chart."""
import argparse
from contextlib import closing
from hashlib import file_digest
import json
from pathlib import Path
import random
import re
import sqlite3
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from autoprueba_chromium import default_browser, invoke
from proyectar_msg_v2 import persist_frames, reconstruct, render
from replay_fractal_h4 import O,T,packet,STEP

SCRIPT=r"""
(()=>{
const verify=(x,why)=>{if(!x)throw Error(why)};
const fixture=PAYLOAD, expected=EXPECTED;
try{
let checked=0, points=0, parentLinks=0, graphEdges=0, protectionChecks=0, segmentChecks=0, readingChecks=0, readingInspectorChecks=0,zoneCuts=0;
const initial=fixture.frames.C;
window.loadMSG(fixture);
verify(markers&&typeof markers.setMarkers==="function","chart_marker_API");
let observedMarks=[];
const original=markers.setMarkers.bind(markers);
markers.setMarkers=ms=>{observedMarks=ms.map(m=>[m.id,m.time,m.price]);return original(ms)};
const idx=i=>{const s=document.getElementById("cut");s.value=String(i);s.dispatchEvent(new Event("change"));};
const mode=m=>{const s=document.getElementById("mode");s.value=m;s.dispatchEvent(new Event("change"));};
const key=(a,b,r)=>JSON.stringify([a,b,r]);
const sort=a=>Array.from(a).sort();
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(const i of [...initial.keys(),...initial.keys()].map((x,j)=>j<initial.length?x:initial.length-1-x)){
 idx(i);
 const e=expected[i], label=String(e.cut);
 verify(document.body.dataset.cut===label,"cut "+label);
 if(e.reading){
   for(const [title,expected] of Object.entries(e.reading)){
     const values=[...document.querySelectorAll("#dashboard .metric span")];
     const key=values.find(el=>el.textContent===title);
     verify(!!key&&key.nextElementSibling?.textContent===expected,"reading "+title+" at "+label);
     readingChecks++;
   }
   if(e.newReading){
     const audit=document.getElementById("jump-search");audit.value=e.newReading;audit.dispatchEvent(new Event("input"));
     const hit=document.querySelector('#events [data-target-id="'+CSS.escape(e.newReading)+'"]');
     verify(!!hit,"inspectable structural reading");hit.click();
     const inspector=document.getElementById("inspector");
     verify(inspector.textContent.includes(e.newReading)&&inspector.textContent.includes("Cierre de la lectura"),
            "reading inspector cause");
     if(e.edges.some(x=>x[0]===e.newReading&&x[2]==="h4_state_previous"))
       verify(inspector.textContent.includes("Lectura anterior"),"reading predecessor inspector");
     audit.value="";audit.dispatchEvent(new Event("input"));
     readingInspectorChecks++;
   }
 }
 verify(eq(sort(cache.nodes.keys()),sort(e.ids)),"nodes at "+label);
 verify(eq(sort(cache.edges.map(x=>key(x.from,x.to,x.relation))),sort(e.edges.map(x=>key(...x)))),"edges at "+label);
 verify(eq(sort(observedMarks.map(x=>JSON.stringify(x))),sort(e.points.map(x=>JSON.stringify(x)))),"chart marker identity, origin and price at "+label);
 if(e.zones){
   const stage=document.querySelector("#chart [data-ict-geometry]");
   verify(!!stage,"reused SVG geometry");
   const rectangles=[...stage.querySelectorAll("rect[data-tool=FVG]")];
   for(const r of rectangles)verify(Number(r.getAttribute("width"))>0&&Number(r.getAttribute("height"))>0,"bounded rectangle");
   if(!e.zones.length)verify(rectangles.length===0,"no zones before birth");
   if(rectangles.length)zoneCuts++;
 }
 const live=sort([...active.values()].map(n=>key(n.id,n.price,n.lane)));
 verify(eq(live,sort(e.active.map(x=>key(...x)))),"active authority at "+label);
 verify(eq(sort(chartHits.filter(h=>h.start===null).map(h=>key(h.id,h.price))),sort(e.active.map(x=>key(x[0],x[1])))),"active protection lines");
 protectionChecks+=live.length;
 for(const [id,time,end,price] of e.segments){
  verify(chartHits.some(x=>x.id===id&&x.start===time&&x.end===end&&x.price===price),"structural segment bounds");
  segmentChecks++;
 }
 for(const child of e.newParents){
  const audit=document.getElementById("jump-search");audit.value=child;audit.dispatchEvent(new Event("input"));
  const hit=document.querySelector('#events [data-target-id="'+CSS.escape(child)+'"]');
  verify(!!hit,"inspectable child");hit.click();
  const groups=[...document.querySelectorAll('#graph .graphNode[data-node-id]')];
  const coords=Object.fromEntries(groups.map(g=>[g.dataset.nodeId,g.getAttribute('transform').match(/-?\d+(?:\.\d+)?/g).map(Number)]));
  const observed=[...document.querySelectorAll('#graph [data-edge-relation]')];
  for(const [from,to,relation] of e.edges.filter(x=>x[0]===child)){
   verify(coords[from]&&coords[to],"visible related nodes");
   const [x,y]=coords[from],[a,b]=coords[to], right=a>x;
   const sx=x===a?x+284:x+(right?285:0);
   const ex=x===a?a+284:a+(right?0:285);
   verify(observed.some(g=>{
    if(g.dataset.edgeRelation!==relation)return false;
    const p=g.querySelector('path[marker-end]')?.getAttribute('d')?.match(/-?\d+(?:\.\d+)?/g)?.map(Number);
    return !!p&&p[0]===sx&&p[1]===y+19.5&&p.at(-2)===ex&&p.at(-1)===b+19.5;
   }),"SVG arrow "+relation);
   graphEdges++;
   if(relation==="hierarchy_parent")parentLinks++;
  }
  verify(document.getElementById("inspector").textContent.includes(child),"selected inspector child");
  audit.value="";audit.dispatchEvent(new Event("input"));
 }
 points+=e.points.length; checked++;
}
idx(initial.length-1);mode("active");
verify(observedMarks.length===0&&Number(document.getElementById("chart").dataset.protections)===expected.at(-1).active.length,"active hides geometry, retains only current protection");
mode("history");
verify(eq(sort(observedMarks.map(x=>JSON.stringify(x))),sort(expected.at(-1).points.map(x=>JSON.stringify(x)))),"history restores points");
verify(parentLinks>0&&graphEdges>0,"nonvacuous parent parity");
const receipt=document.createElement("pre");receipt.id="j6-result";receipt.hidden=true;
receipt.textContent=JSON.stringify({checked,points,parentLinks,graphEdges,protectionChecks,segmentChecks,...(readingChecks?{readingChecks,readingInspectorChecks}:{}),...(zoneCuts?{zoneCuts}:{})});document.body.append(receipt);
document.body.dataset.j6="pass";
}catch(e){document.body.dataset.j6="fail";const n=document.createElement("pre");n.id="j6-error";n.textContent=e.stack;document.body.append(n);}
})();
"""

def series(seed, mirror=False):
    rng=random.Random(seed)
    prior=100
    out=[]
    for i in range(22):
        end=prior+rng.choice((-5,-4,-3,-2,-1,1,2,3,4,5))
        change=lambda x: 200-x if mirror else x
        low,high=min(prior,end)-.25,max(prior,end)+.25
        below,above=sorted((change(low),change(high)))
        out.append({O:i*STEP,T:(i+1)*STEP,"open":change(prior),"close":change(end),"low":below,"high":above})
        prior=end
    return out

def collect(frames, *, with_zones=False):
    nodes={}; prices={}; links=[]; candles=set(); live={}; structural=[]; zones={}
    for fr in frames:
        delta=fr["delta"]
        for c in delta["candles"]: candles.add(c["time"])
        for n in delta["nodes"]:
            nodes[n["id"]]=n
            if n["kind"]=="H4_FVG": zones[n["object_id"]]=n
            if n["kind"]=="H4_AUTHORITY":
                if n["payload"]["validity"]=="ACTIVE": live[n["lane"]]=n
                else: live.pop(n["lane"],None)
            if n["kind"] in {"BOS","CHOCH"}: structural.append(n)
            if n["kind"] in {"FRACTAL_CANDIDATE","FRACTAL_CONFIRMED","FRACTAL_DISCARDED"}:
                prices[n["object_id"]]=n
        parents=[x["from"] for x in delta["edges"] if x["relation"]=="hierarchy_parent"
                 and nodes[x["from"]]["kind"]=="HIERARCHY_LEG"]
        links.extend((x["from"],x["to"],x["relation"]) for x in delta["edges"])
        points=[(n["id"],n["start_time"],n["price"]) for n in prices.values()
                if n["kind"]!="FRACTAL_DISCARDED"][-30:]
        reading={k:v for k,v in fr["dashboard"].items() if k in {
                 "Sesgo externo H4","Dirección externa recordada","Dirección interna H4",
                 "Momentum estructural H4","Fase estructural H4","Protector externo H4",
                 "Protector interno H4","Causa estructural H4","D1 provisional al abrir H4",
                 "D1 provisional al cerrar H4","Relación D1/H4"}}
        yield dict(**({"zones":list(zones)} if with_zones else {}),**({"reading":reading,"newReading":next((n["id"] for n in delta["nodes"] if n["kind"]=="H4_READING"),None)}
                      if reading else {}),cut=fr["cut"],ids=list(nodes),edges=list(links),
                   points=[x for x in points if x[1] in candles],newParents=parents,
                   active=[(n["id"],n["price"],n["lane"]) for n in live.values()],
                   segments=[(n["id"],n["start_time"],n["end_time"],n["price"]) for n in structural[-10:]
                             if n["start_time"] in candles and n["end_time"] in candles and n["start_time"]<n["end_time"]])

def run(dest, chrome, *, authority=False, reading=False, zones=False, d1=False):
    zones=zones or d1
    reading=reading or zones
    authority=authority or reading
    dest.mkdir(parents=True,exist_ok=True)
    def test(rows):
        context=None
        if d1:
            snapshots={rows[i][T]:(f"C2:D1:BIAS:{rows[i][T]}:0",{"bias":side})
                       for i,side in ((4,"BULLISH"),(11,"BEARISH"))}
            context=(snapshots,{"method":"C2","symbol":"SYN","source_sha256":"f"*64})
        return packet(rows,"C",.015,"SYN",closed_through=rows[-1][T],include_hierarchy=True,
                      include_authority=authority,include_reading=reading,include_zones=zones,d1_context=context)[0]
    def has_parent(result):
        frames=list(collect(result["frames"]["C"],with_zones=zones))
        return (not zones or any(c["zones"] for c in frames)) and any(c["newParents"] for c in frames) and (not authority or any(c["active"] and c["segments"] for c in frames))
    seed=next(i for i in range(256) if has_parent(test(series(i))) and has_parent(test(series(i,True))))
    viewer=render().decode("utf8")
    out={}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        work=Path(temporary).resolve()
        for direction, mirror in (("UP",False),("DOWN",True)):
            replay=test(series(seed,mirror))
            replay["synthetic"]=True
            db=work/f"{direction}.sqlite3"
            original=replay["frames"]["C"]
            persist_frames(db,replay["frames"])
            with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as cx:
                restored=reconstruct(cx,"C",original[-1]["cut"])
            assert restored==original
            replay["frames"]["C"]=restored
            dump=lambda x:json.dumps(x,ensure_ascii=True).replace("<",r"\u003c")
            html=work/f"{direction}.html"
            src=SCRIPT.replace("PAYLOAD",dump(replay),1).replace("EXPECTED",dump(list(collect(restored,with_zones=zones))),1)
            html.write_text(viewer.replace("</body>","<script>"+src+"</script></body>"),encoding="utf8")
            dom=invoke(chrome,work/f"profile-{direction}",html,"--dump-dom")
            match=re.search(r'<pre id="j6-result"[^>]*>(.*?)</pre>',dom,re.S)
            if not match:
                err=re.search(r'<pre id="j6-error"[^>]*>(.*?)</pre>',dom,re.S)
                raise AssertionError(err.group(1) if err else "No browser receipt")
            out[direction]=json.loads(match.group(1))
            out[direction]["sqlite_cuts"]=len(restored)
            if authority:
                assert out[direction]["protectionChecks"]>0 and out[direction]["segmentChecks"]>0
            if zones: assert out[direction].get("zoneCuts",0)>0
            out[direction]["viewer_sha256"]=file_digest(__import__("io").BytesIO(viewer.encode("utf8")),"sha256").hexdigest()
        result={"browser":chrome.name,"synthetic":True,"seed":seed,"results":out}
        (dest/("recibo_paridad_contexto_d1_h4.json" if d1 else "recibo_paridad_fvg_h4.json" if zones else "recibo_paridad_lectura_h4.json" if reading else "recibo_paridad_j6.json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--chrome",type=Path,default=default_browser())
    p.add_argument("--authority",action="store_true")
    p.add_argument('--reading',action='store_true')
    p.add_argument('--zones',action='store_true')
    p.add_argument('--context-d1',action='store_true')
    a=p.parse_args()
    if a.chrome is None: p.error("Use --chrome")
    print(json.dumps(run(a.output,a.chrome,authority=a.authority,reading=a.reading,zones=a.zones,d1=a.context_d1),indent=2))
