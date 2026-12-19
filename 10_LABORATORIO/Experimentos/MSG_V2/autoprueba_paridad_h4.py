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
const fixture=PAYLOAD, expected=EXPECTED, switchExpected=SWITCH_EXPECTED;
try{
let checked=0, points=0, parentLinks=0, graphEdges=0, protectionChecks=0, segmentChecks=0, readingChecks=0, readingInspectorChecks=0,zoneCuts=0,switchCuts=0;
const initial=fixture.frames.C;
window.loadMSG(fixture);
const selectMethod=m=>{const e=document.getElementById("method");e.value=m;e.dispatchEvent(new Event("change"));};
if(switchExpected)selectMethod("C");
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
if(switchExpected){
  for(const [m,all] of Object.entries(switchExpected)){
    for(const i of [...all.keys(),...all.keys()].map((x,j)=>j<all.length?x:all.length-1-x)){
      selectMethod("C");idx(i);selectMethod(m);
      const e=all[i], f=fixture.frames[m][i];
      verify(document.body.dataset.cut===String(e.cut),"method switch causal cut");
      verify(eq(sort(cache.nodes.keys()),sort(e.ids)),"no nodes mixed across variants");
      verify(eq(sort(cache.edges.map(x=>key(x.from,x.to,x.relation))),sort(e.edges.map(x=>key(...x)))),"no edges mixed across variants");
      verify(eq(sort(observedMarks.map(x=>JSON.stringify(x))),sort(e.points.map(x=>JSON.stringify(x)))),"variant marker parity");
      verify(eq(sort([...active.values()].map(n=>key(n.id,n.price,n.lane))),sort(e.active.map(x=>key(...x)))),"variant protection parity");
      for(const [title,value] of Object.entries(f.dashboard)){
        const key=[...document.querySelectorAll("#dashboard .metric span")].find(el=>el.textContent===title);
        verify(key?.nextElementSibling?.textContent===value,"variant dashboard");
      }
      switchCuts++;
    }
  }
  const unaligned=JSON.parse(JSON.stringify(fixture));
  unaligned.frames.B=unaligned.frames.B.slice(1);
  // Retain the first original frame's delt as well, making the delayed first B frame self-contained.
  const joint=unaligned.frames.B[0].delta,originalB=fixture.frames.B[0].delta;
  for(const k of Object.keys(joint))joint[k]=[...originalB[k],...joint[k]];
  window.loadMSG(unaligned);selectMethod("B");
  verify(document.getElementById("method").value==="A"&&document.body.dataset.cut===String(fixture.frames.A[0].cut),
         "never advance to a future variant cut");
  const future=JSON.parse(JSON.stringify(fixture));
  future.frames.A[0].delta.nodes[0].at=future.frames.A[0].cut+1;
  let rejected=false;
  try{window.loadMSG(future);}catch(e){rejected=true;}
  verify(rejected,"future nodes rejected");
  window.loadMSG(fixture);selectMethod("C");idx(0);
  verify(eq(sort(cache.nodes.keys()),sort(expected[0].ids)),"restart first cut parity");
}
const receipt=document.createElement("pre");receipt.id="j6-result";receipt.hidden=true;
receipt.textContent=JSON.stringify({checked,points,parentLinks,graphEdges,protectionChecks,segmentChecks,...(readingChecks?{readingChecks,readingInspectorChecks}:{}),...(zoneCuts?{zoneCuts}:{}),...(switchCuts?{switchCuts}:{})});document.body.append(receipt);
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

def run(dest, chrome, *, authority=False, reading=False, zones=False, d1=False, complete=False):
    d1=d1 or complete
    zones=zones or d1
    reading=reading or zones
    authority=authority or reading
    dest.mkdir(parents=True,exist_ok=True)
    def test(rows,method="C"):
        context=None
        if d1:
            snapshots={rows[i][T]:(f"C2:D1:BIAS:{rows[i][T]}:0",{"bias":side})
                       for i,side in ((4,"BULLISH"),(11,"BEARISH"))}
            context=(snapshots,{"method":"C2","symbol":"SYN","source_sha256":"f"*64})
        return packet(rows,method,.015,"SYN",closed_through=rows[-1][T],include_hierarchy=True,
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
            if complete:
                for method in "ABD": replay["frames"][method]=test(series(seed,mirror),method)["frames"][method]
            persist_frames(db,replay["frames"])
            with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as cx:
                rebuilt={method:reconstruct(cx,method,original[-1]["cut"]) for method,original in replay["frames"].items()}
            assert rebuilt==replay["frames"]
            replay["frames"]=rebuilt; restored=rebuilt["C"]
            comparisons={method:list(collect(frames,with_zones=True)) for method,frames in rebuilt.items()} if complete else None
            dump=lambda x:json.dumps(x,ensure_ascii=True).replace("<",r"\u003c")
            html=work/f"{direction}.html"
            src=SCRIPT.replace("PAYLOAD",dump(replay),1).replace("EXPECTED",dump(list(collect(restored,with_zones=zones))),1).replace("SWITCH_EXPECTED",dump(comparisons),1)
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
            if complete: assert out[direction]["switchCuts"]==176
            out[direction]["viewer_sha256"]=file_digest(__import__("io").BytesIO(viewer.encode("utf8")),"sha256").hexdigest()
        result={"browser":chrome.name,"synthetic":True,"seed":seed,"results":out}
        (dest/("recibo_paridad_replay_h4_completo.json" if complete else "recibo_paridad_contexto_d1_h4.json" if d1 else "recibo_paridad_fvg_h4.json" if zones else "recibo_paridad_lectura_h4.json" if reading else "recibo_paridad_j6.json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
        return result

def private_smoke(artifact, dest, chrome):
    """Exercise existing file picker with a sealed private artifact in local-only Chromium."""
    from revision_ciega_hsi04 import private_root
    artifact=private_root(artifact); dest=private_root(dest)
    source=artifact/"H4_LECTURA_REPLAY_PRIVADO.json"
    with source.open("rb") as f: signature=file_digest(f,"sha256").hexdigest()
    size=source.stat().st_size
    if not 0<size<=128_000_000: raise ValueError("Which local artifact should be reproduced?")
    replay=json.loads(source.read_bytes())
    if replay.get("entry_authorized") is not False or replay.get("synthetic") is not False or set(replay["frames"])!=set("ABCD"):
        raise ValueError("Unexpected private replay contract")
    from ensayar_fractal_estructural import START,END
    assert all(START<=f["cut"]<END for rows in replay["frames"].values() for f in rows)
    samples={}
    for m,rows in replay["frames"].items():
        wanted={0,1,len(rows)//2,len(rows)-1}; samples[m]={}; nodes=0; links=0
        for i,frame in enumerate(rows):
            nodes+=len(frame["delta"]["nodes"]);links+=len(frame["delta"]["edges"])
            if i in wanted:
                samples[m][i]={"nodes":nodes,"links":links,"cut":frame["cut"],
                               "bias":frame["dashboard"]["Sesgo externo H4"]}
    script=r"""
(async()=>{
try{
 const expected=EXPECTED;
 const data=await (await fetch("/local-replay.json")).arrayBuffer();
 const file=new File([data],"local-replay.json",{type:"application/json"});
 await loadReplayFile(file);
 if(!packet||document.getElementById("data-status").dataset.error==="true")
    throw Error("Could not ingest file: "+document.getElementById("data-status").textContent);
 let checked=0;
 const select=(id,v)=>{const e=document.getElementById(id);e.value=String(v);e.dispatchEvent(new Event("change"));};
 for(const method of Object.keys(expected)){
   for(const index of Object.keys(expected[method]).map(Number).reverse()){
    select("method",method); select("cut",index);
    const e=expected[method][index];
    const bias=[...document.querySelectorAll("#dashboard .metric span")].find(n=>n.textContent==="Sesgo externo H4");
    if(Number(document.body.dataset.cut)!==e.cut||cache.nodes.size!==e.nodes||cache.edges.length!==e.links||
       bias?.nextElementSibling?.textContent!==e.bias)
         throw Error("Panel/chart mismatch "+method+" index "+index);
    checked++;
   }
 }
 await fetch("/receipt",{method:"POST",body:JSON.stringify({bytes:file.size,checked})});
}catch(error){await fetch("/receipt",{method:"POST",body:JSON.stringify({error:String(error)})});}
})()
""".replace("EXPECTED",json.dumps(samples,ensure_ascii=True))
    with tempfile.TemporaryDirectory(prefix="ict4-h4-local-",ignore_cleanup_errors=True) as name:
        work=Path(name).resolve()
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        from threading import Event,Thread
        import os,subprocess
        from shutil import copyfileobj
        # Test transport is loopback only; do not change the delivered viewer CSP.
        page=render().decode("utf8").replace("default-src 'none';","default-src 'none'; connect-src 'self';",1)
        viewer=page.replace("</body>","<script>"+script+"</script></body>").encode("utf8")
        complete=Event(); counters={}
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*_): pass
            def do_POST(self):
                count=int(self.headers.get("Content-Length","-1"))
                if self.path!="/receipt" or not 0<=count<4096:
                    self.send_error(400);return
                counters.update(json.loads(self.rfile.read(count)))
                self.send_response(204);self.end_headers();complete.set()
            def do_GET(self):
                if self.path not in ("/","/local-replay.json"):
                    self.send_error(404);return
                is_replay=self.path=="/local-replay.json"
                self.send_response(200)
                self.send_header("Content-Type","application/json" if is_replay else "text/html; charset=utf-8")
                self.send_header("Content-Length",str(size if is_replay else len(viewer)))
                self.end_headers()
                if is_replay:
                    with source.open("rb") as handle: copyfileobj(handle,self.wfile)
                else:self.wfile.write(viewer)
        with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
            worker=Thread(target=server.serve_forever,daemon=True);worker.start()
            command=[str(chrome),"--headless=new","--disable-background-networking","--disable-sync",
                     "--disable-extensions","--no-first-run","--window-size=1480,1050",
                     f"--user-data-dir={work/'profile'}",f"http://127.0.0.1:{server.server_port}/"]
            if os.name!="nt" and os.geteuid()==0: command.insert(1,"--no-sandbox")
            opts={"creationflags":subprocess.CREATE_NO_WINDOW} if os.name=="nt" else {}
            proc=subprocess.Popen(command,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**opts)
            try:
                if not complete.wait(90):raise AssertionError("Chromium returned no local receipt")
                if "error" in counters: raise AssertionError(counters["error"])
            finally:
                if proc.poll() is None: proc.terminate()
                proc.wait(timeout=10);server.shutdown();worker.join()
    assert counters=={"bytes":size,"checked":16}
    result={**counters,"replay_sha256":signature,"viewer_sha256":file_digest(__import__("io").BytesIO(render()),"sha256").hexdigest()}
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"RECIBO_REPLAY_H4_PRIVADO_CHROME.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--chrome",type=Path,default=default_browser())
    p.add_argument("--authority",action="store_true")
    p.add_argument('--reading',action='store_true')
    p.add_argument('--zones',action='store_true')
    p.add_argument('--context-d1',action='store_true')
    p.add_argument('--complete',action='store_true')
    p.add_argument('--private-smoke',type=Path,metavar='PRIVATE_ARTIFACT_DIR')
    a=p.parse_args()
    if a.chrome is None: p.error("Use --chrome")
    if a.private_smoke:
        print(json.dumps(private_smoke(a.private_smoke,a.output,a.chrome),indent=2));raise SystemExit(0)
    print(json.dumps(run(a.output,a.chrome,authority=a.authority,reading=a.reading,zones=a.zones,d1=a.context_d1,complete=a.complete),indent=2))
