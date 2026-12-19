"""Offline browser/SQLite coverage of the read-only temporal evidence inspector."""
from contextlib import closing
from pathlib import Path
import argparse
import hashlib
import json
import sqlite3
import sys
import tempfile
import zipfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
from autoprueba_chromium import default_browser, invoke
from proyectar_msg_v2 import persist_frames, reconstruct, render

START = 1704067200
STEP = 14400

def fixture(variant, mirrored=False):
    frames = []
    tape=((100,104,98,102),(102,105,98,102),(102,107,100,106),(106,109,103,108),
          (108,109,102,104),(104,105,101,104),(104,107,103,106),(106,108,104,106))
    def node(i, name, kind, at, price, payload, lane="data"):
        return dict(id=f"{variant}:{name}", kind=kind, label=name, at=at, origin=START + i*STEP,
                    price=price, payload=payload, lane=lane, object_id=name,
                    start_time=START + i*STEP, end_time=at)
    def edge(a,b,rel):
        return dict(type="event", **{"from":a["id"],"to":b["id"]}, relation=rel)
    for i in range(8):
        op=START+i*STEP; cut=op+STEP
        prices=tape[i]
        if mirrored:
            o,h,l,c=prices
            prices=[1/o,1/l,1/h,1/c]
        b=dict(zip(("open","high","low","close"),prices, strict=True))
        bar=node(i,f"vela-{i}","CANDLE",cut,b["close"],{**b,"open_broker_epoch":op,"closed_by_broker_epoch":cut})
        nodes=[bar]; edges=[]; unresolved=[]; unknown=[]
        if i in (2,3,4,5,7):
            level=tape[i-1][2]; level=1/level if mirrored else level
            n=node(i,f"autoridad-{i}","H4_AUTHORITY",cut,level,dict(scope="EXTERNAL",validity="ACTIVE",authority=True,
                   direction="DOWN" if mirrored else "UP",entry_authorized=False),"outer")
            nodes.append(n);edges.append(edge(n,bar,"h4_crossing_candle"))
            # A synthetic reference later than open exercises legacy/audit-only packets, not a valid engine grant.
            for label,kind,rel,offset in (
                ("objetivo","FRACTAL_CONFIRMED","h4_target",{2:0,3:-1,4:1,5:-1,7:-1}[i]),
                ("tramo","HIERARCHY_LEG","h4_leg",{2:0,3:-1,4:-1,5:-1,7:-1}[i]),
                ("protector","FRACTAL_CONFIRMED","h4_new_protection",-1),
            ):
                if i in (5,7) and label=="protector":
                    reason=dict(relation=rel,**{"from":n["id"]},value=None if i==5 else "referencia-no-resuelta")
                    (unknown if i==5 else unresolved).append(reason)
                    continue
                value=tape[i-1][2 if label=="protector" else 1]
                s=("UP" if mirrored else "DOWN") if label=="protector" else ("DOWN" if mirrored else "UP")
                ref=node(i-1,f"{label}-{i}",kind,op+offset,1/value if mirrored else value,{"side":s})
                nodes.append(ref);edges.append(edge(n,ref,rel))
        if i==6:
            n=node(i,"recruce-6","H4_INTERACTION",cut,b["close"],dict(classification="Recruce posterior observado",
                   entry_authorized=False))
            nodes.append(n);edges.append(edge(n,bar,"h4_crossing_candle"))
        frames.append(dict(cut=cut,dashboard={"Autoridad":"Motor sintético: sin cambios"},delta=dict(
            nodes=nodes,edges=edges,unresolved=unresolved,unknown=unknown,candles=[dict(time=op,**b)])))
    return frames

MODULE = r"""
window.loadMSG(PAYLOAD);
const idx=i=>applyCut(i,true);
const mark=(i)=>choose(currentMethod+":autoridad-"+i);
const badge=()=>document.querySelector("#inspector [data-temporal-status]");
const check=(v,label)=>{if(!v)throw Error(label)};
const seen=[];
try {
 const before=JSON.stringify(packet);
 check($("frame-tag").textContent.startsWith("H4"),"H4 label");
 for(const [i,expected] of [[1,null],[2,"tie"],[3,"prior"],[4,"after"],[5,"missing"],[7,"unresolved"]]){
  idx(i);mark(i);
  check((badge()?.dataset.temporalStatus??null)===expected,expected+" at "+i);
  if(badge())check(badge().textContent.includes("no acredita autoridad"),"read-only disclaimer");
  seen.push(i);
 }
 idx(2);mark(2);
 check(!cache.nodes.has("A:recruce-6"),"no future recross");
 idx(6);choose("A:recruce-6",true);
 check($("inspector").textContent.includes("Recruce posterior observado")&&!badge(),"recross under own close");
 mark(2);
 check(badge()?.dataset.temporalStatus==="tie","later recross cannot promote initial tie");
 idx(1);check(!badge()&&!cache.nodes.has("A:autoridad-2"),"rewind hides later allocation");
 idx(2);
 $("method").value="D";$("method").dispatchEvent(new Event("change"));mark(2);
 check(badge()?.dataset.temporalStatus==="tie","mirror and method switch");
 for(const [i,state] of [[3,"prior"],[4,"after"],[5,"missing"],[7,"unresolved"]]){
  idx(i);mark(i);check(badge()?.dataset.temporalStatus===state,"mirror "+state);
 }
 check(JSON.stringify(packet)===before,"immutable packet after inspection");
 let count=0,ties=0;
 for(const p of INVENTORY){
   const day=1704081600;
   const n={id:"audit",kind:"H4_AUTHORITY",payload:{scope:"EXTERNAL",validity:"ACTIVE"},at:day+14400};
   const ctx={edges:[{from:n.id,to:"c",relation:"h4_crossing_candle"}],nodes:new Map([["c",{kind:"CANDLE",at:n.at,payload:{open_broker_epoch:day}}]]),problems:[],unknown:[]};
   for(let i=0;i<3;i++){
     if(p[i]===null)continue;
     const id="ref"+i,rel=["h4_target","h4_leg","h4_new_protection"][i];
     ctx.edges.push({from:n.id,to:id,relation:rel});
     ctx.nodes.set(id,{kind:i===1?"HIERARCHY_LEG":"FRACTAL_CONFIRMED",at:day+p[i]});
   }
   check(temporalEvidence(n,ctx).result===p[3],"inventory difference "+count);
   if(p[3]==="tie")ties++;
   count++;
 }
 document.body.dataset.timeAudit="passed";
 document.body.dataset.historicalChecked=String(count);
 document.body.dataset.historicalTies=String(ties);
} catch(error) {
 document.body.dataset.timeAudit="failed";
 const fail=document.createElement("pre");fail.id="time-error";fail.textContent=String(error);document.body.append(fail);
}
function view(i) {
 $("method").value="A";$("method").dispatchEvent(new Event("change")); idx(i);
 if(i===6)choose("A:recruce-6",true);else mark(i);
}
view(SCREEN);
"""

def run(dest, inventory=None):
    dest.mkdir(parents=True, exist_ok=True)
    packet=dict(schema="MSG_V2",frame="H4",symbol="SINTETICO",synthetic=True,
                mode="OBSERVE_ONLY_NO_ORDER",entry_authorized=False,
                frames={"A":fixture("A"),"D":fixture("D",True)})
    b=json.dumps(packet,sort_keys=True,separators=(",",":")).encode()
    fixture_sha=hashlib.sha256(b).hexdigest()
    external=[]
    signatures=set()
    if inventory:
        for r in json.loads(inventory.read_bytes()):
            if r["kind"]!="H4_AUTHORITY" or r["scope"]!="EXTERNAL":continue
            delta=[None if r["refs"][k]["at"] is None else r["refs"][k]["at"]-r["open"]
                   for k in ("OBJETIVO","PIERNA","PROTECTOR")]
            expected={"TODO_PREVIO":"prior","EMPATE_SIN_POSTERIOR":"tie"}[r["state"]]
            external.append([*delta,expected])
            if expected=="tie":
                signatures.add((r["pair"],r["open"],*(r["refs"][k]["id"].split(":")[4] for k in ("OBJETIVO","PROTECTOR"))))
        assert len(external)==1084 and sum(row[-1]=="tie" for row in external)==143 and len(signatures)==79
    chrome=default_browser()
    if chrome is None:
        raise RuntimeError("Chromium local no disponible")
    template=render().decode("utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        base=Path(temp)
        db=base/"msg.sqlite3"; persist_frames(db,packet["frames"])
        with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as connection:
            for variant,frames in packet["frames"].items():
                for j,frame in enumerate(frames):
                    assert reconstruct(connection,variant,frame["cut"])==frames[:j+1]
        assert hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":")).encode()).hexdigest()==fixture_sha
        for index,label in ((1,"antes"),(2,"empate"),(3,"previo"),(6,"recruce")):
            script=MODULE.replace("PAYLOAD",b.decode()).replace("INVENTORY",json.dumps(external if index==2 else [])).replace("SCREEN",str(index))
            html=base/f"temp-{label}.html"
            html.write_text(template.replace("</body>","<script>"+script+"</script></body>"),encoding="utf-8")
            if index==2:
                dom=invoke(chrome,base/"dom",html,"--dump-dom")
                assert 'data-time-audit="passed"' in dom,dom[dom.find('id="time-error"')-12:dom.find('id="time-error"')+350]
                assert f'data-historical-checked="{len(external)}"' in dom
            screenshot=(dest/f"reloj-h4-{label}.png").resolve()
            invoke(chrome,base/f"screen-{label}",html,"--window-size=1480,1380",f"--screenshot={screenshot}")
            assert screenshot.read_bytes()[:8]==b"\x89PNG\r\n\x1a\n"
    ui=('<p style="padding:12px">MSG V2, ejemplo sintético. Abre el inspector seleccionando la asignación del corte.</p>'
        '<div style="padding:12px" id="guia-tiempo"></div><script>window.loadMSG(PAYLOAD);'
        '[[1,"Antes"],[2,"Empate"],[3,"Previo"],[6,"Recruce posterior"]].forEach(([i,label])=>{'
        'const b=textEl("button",label);b.onclick=()=>{applyCut(i,true);choose(i===6?"A:recruce-6":"A:autoridad-"+i,true)};'
        '$("guia-tiempo").append(b)});applyCut(2,true);choose("A:autoridad-2",true);</script>').replace("PAYLOAD",b.decode())
    html=dest/"Visor_MSG_V2_Reloj_H4_Sintetico.html";html.write_text(template.replace("</body>",ui+"</body>"),encoding="utf-8")
    with zipfile.ZipFile(dest/"ICT4_Visor_Reloj_H4.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in [html,*sorted(dest.glob("reloj-h4-*.png"))]:z.write(p,p.name)
    return dict(sqlite_prefixes=16,browser_historical_projection=len(external),
                historical_ties=sum(x[-1]=="tie" for x in external),fixture_sha256=fixture_sha,
                historical_unique_signatures=len(signatures),screenshots=4,entry_authorized=False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--inventory",type=Path)
    args=p.parse_args()
    print(json.dumps(run(args.output,args.inventory),sort_keys=True))
