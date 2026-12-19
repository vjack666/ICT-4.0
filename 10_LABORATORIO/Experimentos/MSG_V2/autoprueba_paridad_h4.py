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
let checked=0, points=0, parentLinks=0, graphEdges=0;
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
 verify(eq(sort(cache.nodes.keys()),sort(e.ids)),"nodes at "+label);
 verify(eq(sort(cache.edges.map(x=>key(x.from,x.to,x.relation))),sort(e.edges.map(x=>key(...x)))),"edges at "+label);
 verify(eq(sort(observedMarks.map(x=>JSON.stringify(x))),sort(e.points.map(x=>JSON.stringify(x)))),"chart marker identity, origin and price at "+label);
 verify([...active.values()].length===0,"no active protection");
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
verify(observedMarks.length===0&&document.getElementById("chart").dataset.protections==="0","active hides geometric-only points");
mode("history");
verify(eq(sort(observedMarks.map(x=>JSON.stringify(x))),sort(expected.at(-1).points.map(x=>JSON.stringify(x)))),"history restores points");
verify(parentLinks>0&&graphEdges>0,"nonvacuous parent parity");
const receipt=document.createElement("pre");receipt.id="j6-result";receipt.hidden=true;
receipt.textContent=JSON.stringify({checked,points,parentLinks,graphEdges});document.body.append(receipt);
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

def collect(frames):
    nodes={}; prices={}; links=[]; candles=set()
    for fr in frames:
        delta=fr["delta"]
        for c in delta["candles"]: candles.add(c["time"])
        for n in delta["nodes"]:
            nodes[n["id"]]=n
            if n["kind"] in {"FRACTAL_CANDIDATE","FRACTAL_CONFIRMED","FRACTAL_DISCARDED"}:
                prices[n["object_id"]]=n
        parents=[x["from"] for x in delta["edges"] if x["relation"]=="hierarchy_parent"
                 and nodes[x["from"]]["kind"]=="HIERARCHY_LEG"]
        links.extend((x["from"],x["to"],x["relation"]) for x in delta["edges"])
        points=[(n["id"],n["start_time"],n["price"]) for n in prices.values()
                if n["kind"]!="FRACTAL_DISCARDED"][-30:]
        yield dict(cut=fr["cut"],ids=list(nodes),edges=list(links),
                   points=[x for x in points if x[1] in candles],newParents=parents)

def run(dest, chrome):
    dest.mkdir(parents=True,exist_ok=True)
    test=lambda rows: packet(rows,"C",.015,"SYN",closed_through=rows[-1][T],include_hierarchy=True)[0]
    def has_parent(result):
        return any(c["newParents"] for c in collect(result["frames"]["C"]))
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
            src=SCRIPT.replace("PAYLOAD",dump(replay),1).replace("EXPECTED",dump(list(collect(restored))),1)
            html.write_text(viewer.replace("</body>","<script>"+src+"</script></body>"),encoding="utf8")
            dom=invoke(chrome,work/f"profile-{direction}",html,"--dump-dom")
            match=re.search(r'<pre id="j6-result"[^>]*>(.*?)</pre>',dom,re.S)
            if not match:
                err=re.search(r'<pre id="j6-error"[^>]*>(.*?)</pre>',dom,re.S)
                raise AssertionError(err.group(1) if err else "No browser receipt")
            out[direction]=json.loads(match.group(1))
            out[direction]["sqlite_cuts"]=len(restored)
            out[direction]["viewer_sha256"]=file_digest(__import__("io").BytesIO(viewer.encode("utf8")),"sha256").hexdigest()
        result={"browser":chrome.name,"synthetic":True,"seed":seed,"results":out}
        (dest/"recibo_paridad_j6.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--chrome",type=Path,default=default_browser())
    a=p.parse_args()
    if a.chrome is None: p.error("Use --chrome")
    print(json.dumps(run(a.output,a.chrome),indent=2))
