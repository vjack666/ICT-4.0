"""Render the MSG D1 event journal with the existing offline price-chart dependency."""
import argparse
import json
from pathlib import Path

from grafo_estructural_msg import freeze

ROOT=Path(__file__).resolve().parents[2]
VENDOR=ROOT/"04_MOTOR_TECNICO/Graficos/Dependencias/lightweight-charts/5.0.9/lightweight-charts.standalone.production.js"

PAGE="""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ICT 4.0 | Market Structure Graph</title>
<style>
:root{color-scheme:dark;--bg:#101922;--card:#192533;--ink:#edf4ff;--muted:#aebdd0;--border:#34475e;--accent:#86b7ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px system-ui}
header,main{max-width:1560px;margin:auto;padding:16px 24px}h1{margin:5px 0;font-size:25px}
small,.muted{color:var(--muted)}.tag{display:inline-block;padding:4px 8px;border:1px solid var(--border);border-radius:8px}
.grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(420px,1.55fr) minmax(245px,1fr);gap:12px}
.panel{background:var(--card);padding:12px;border:1px solid var(--border);border-radius:10px;min-width:0}
h2{font-size:17px;margin:0 0 10px}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
button,select,input{font:inherit;padding:7px;border-radius:6px;border:1px solid var(--border);background:#202f41;color:var(--ink)}
button{cursor:pointer}button:hover,button:focus-visible{border-color:var(--accent)}
button[aria-pressed=true]{outline:2px solid var(--accent)}
#chart{height:430px}#nodes,#inspector,#events{max-height:420px;overflow:auto}
#nodes button,#events button{display:block;width:100%;text-align:left;margin:4px 0;overflow-wrap:anywhere}
#nodes .edge{margin:8px 0;padding:0 0 0 12px;border-left:2px solid var(--accent)}
#events{max-height:160px}.timeline{margin-top:12px}#query{width:100%}pre{white-space:pre-wrap;overflow-wrap:anywhere}
.event{border-left:4px solid #99adbd}.bos{border-left-color:#71dcb1}.choch{border-left-color:#ffcb79}
@media(max-width:1000px){.grid{grid-template-columns:1fr 1.5fr}.details{grid-column:1/-1}}
@media(max-width:640px){.grid{display:block}.panel{margin-bottom:10px}#chart{height:340px}}
</style>
<header><small>ICT 4.0 · Laboratorio · Solo observación</small><h1>Market Structure Graph</h1>
<div class="row"><span class="tag">EUR/USD · D1</span><span class="tag">H4 · H1 · M15 aún no evaluados</span><span id="dataset" class="tag"></span></div>
<p class="muted">Hora del bróker. Los niveles son experimentales. La vista muestra solo lo conocido en el corte elegido.</p></header>
<main><div class="row"><label>Método <select id="method"><option value="fixed">Ventanas</option><option value="displacement">Desplazamiento</option></select></label>
<label>Escala <select id="lane"><option value="all">Todas</option><option value="outer">Externa</option><option value="inner">Interna</option></select></label>
<label>Estado <select id="valid"><option value="all">Todos</option><option value="ACTIVE">Activo</option><option value="SUSPENDED">Suspendido</option><option value="REPLACED">Reemplazado</option><option value="INVALIDATED">Invalidado</option><option value="UNKNOWN">Indeterminado</option></select></label>
<span class="muted" id="comparison"></span></div>
<section class="grid"><div class="panel"><h2>Relaciones del grafo</h2><input id="query" placeholder="Buscar ID, precio o fecha" aria-label="Buscar nodos">
<div id="nodes"></div></div>
<div class="panel"><h2>Velas y niveles</h2><div id="chart"></div><small>Verde: BOS · amarillo discontinuo: CHoCH · azul: protección seleccionada.</small></div>
<div class="panel details"><h2>Inspector de evidencia</h2><div id="inspector"></div></div></section>
<section class="panel timeline"><h2>Historia al corte</h2><div class="row"><button id="first">Inicio</button><button id="prev">−1</button>
<button id="play">Reproducir</button><button id="next">+1</button><label>Velocidad <select id="speed"><option>1</option><option>2</option><option>4</option></select>×</label>
<label>Fecha <select id="cut"></select></label><strong id="date"></strong></div><div id="events"></div></section></main>
<script>__VENDOR__</script><script id="packet" type="application/json">__HISTORY__</script>
<script>
"use strict";
const data=JSON.parse(document.querySelector("#packet").textContent);
const $=id=>document.getElementById(id), palette={BOS:"#71dcb1",CHOCH:"#ffcb79",selected:"#86b7ff"};
const tr={ACQUIRED:"Autoridad adquirida",RESUMED:"Reanudado",SUSPENDED:"Suspendido",REPLACED:"Reemplazado",
INVALIDATED:"Invalidado",AUTHORITY_UNKNOWN:"Autoridad indeterminada",FRACTAL_CONFIRMED:"Fractal confirmado",BOS:"BOS",CHOCH:"CHoCH",
MOVEMENT:"Movimiento",CANDLE:"Vela",outer:"Externa",inner:"Interna",data:"Datos"};
const rel={level:"Nivel",evidence:"Evidencia",parent:"Padre",movement:"Movimiento",close:"Vela de cierre",target:"Nivel cruzado",
protection:"Protección",previous_allocation:"Asignación previa",start:"Origen",confirmation_candle:"Confirmación"};
const reason={OWN_CLOSED_CROSS:"Cruce confirmado al cierre",CONTINUITY_UNVERIFIED:"Continuidad sin verificar",
PARENT_NOT_ACTIVE_IN_MSG:"Protección principal no activa",DIFFERENT_PROTECTION_AT_OWN_BOS:"Una ruptura propia asignó otro nivel",
NESTED_BREAK_PARENT_INTACT:"Ruptura interna; protección principal intacta",BOS_SCOPE_EVIDENCE:"Evaluación de la ruptura",
FRESH_CLOSED_EVIDENCE_AFTER_GAP:"Evidencia nueva después de la pausa",INDEPENDENT_OUTER_BREAK:"Ruptura externa candidata",
OWN_INTERNAL_ANCHOR_CROSS:"Cruce de su propia protección interna"};
const fmt=n=>new Date(n*1000).toISOString().slice(0,10);
const cuts=data.history.fixed.filter(e=>e.kind==="CANDLE" && e.at>=data.start).map(e=>e.at);
const chart=LightweightCharts.createChart($("chart"),{autoSize:true,layout:{background:{color:"#111b26"},textColor:"#dbeaff"},
 grid:{vertLines:{color:"#253648"},horzLines:{color:"#253648"}},timeScale:{timeVisible:false}});
const series=chart.addSeries(LightweightCharts.CandlestickSeries,{upColor:"#65cfa2",downColor:"#f695ad",
borderVisible:false,wickUpColor:"#65cfa2",wickDownColor:"#f695ad",priceFormat:{type:"price",precision:5,minMove:.00001}});
let index=0, chosen=null, lineRows=[], timer=null, displayed=[], map=new Map(), lastMethod=null, byObj=new Map();
const less=(rows,cut)=>rows.filter(e=>e.at<=cut);
function line(e,color,thick,title){
 const l=series.createPriceLine({price:e.price,color,lineWidth:thick,lineStyle:e.kind==="CHOCH"?LightweightCharts.LineStyle.Dashed:LightweightCharts.LineStyle.Solid,
 axisLabelVisible:true,title}); lineRows.push({l,e});
}
function label(e){return (tr[e.kind]||e.kind)+" · "+(tr[e.lane]||e.lane)+" · "+Number(e.price).toFixed(5)+" · "+fmt(e.at);}
function choose(id){ if(!map.has(id))return; chosen=id; paint(false); }
function btn(e,cls="event"){
 const b=document.createElement("button"); b.textContent=label(e); b.className=cls+" "+e.kind.toLowerCase();
 b.setAttribute("aria-pressed",String(e.id===chosen)); b.onclick=()=>choose(e.id); return b;
}
function detail(holder,key,value){const p=document.createElement("p");const b=document.createElement("strong");b.textContent=key+": ";p.append(b,String(value));holder.append(p);}
function paint(candles=true){
 const cutoff=cuts[index], method=$("method").value; $("cut").value=String(index); $("date").textContent=fmt(cutoff);
 displayed=less(data.history[method],cutoff);map=new Map(displayed.map(e=>[e.id,e]));
 byObj=new Map();for(const e of displayed)if(e.payload.validity)byObj.set(e.object_id,e);
 if(!map.has(chosen))chosen=null;
 if(candles){
  const candles=displayed.filter(e=>e.kind==="CANDLE").map(e=>({time:e.payload.open_broker_epoch,open:e.payload.open,
    high:e.payload.high,low:e.payload.low,close:e.payload.close}));
  series.setData(candles);
  if(candles.length && lastMethod!==method)chart.timeScale().setVisibleLogicalRange({from:Math.max(0,candles.length-85),to:candles.length});
  else if(candles.length)chart.timeScale().scrollToRealTime();
  lastMethod=method;
 }
 for(const x of lineRows)series.removePriceLine(x.l);lineRows=[];
 const lane=$("lane").value,valid=$("valid").value,q=$("query").value.toLowerCase().trim();
 let options=displayed.filter(e=>e.kind!=="CANDLE"&&(lane==="all"||e.lane===lane)&&
  (valid==="all"||(byObj.get(e.object_id)||e).payload.validity===valid));
 const hits=options.filter(e=>!q||(label(e)+" "+e.id+" "+e.object_id+" "+String(e.price)).toLowerCase().includes(q));
 for(const e of options.filter(e=>["BOS","CHOCH"].includes(e.kind)).slice(-4))line(e,palette[e.kind],1,e.kind);
 const selected=map.get(chosen), nodes=$("nodes"), inspector=$("inspector"), timeline=$("events");
 nodes.replaceChildren();inspector.replaceChildren();timeline.replaceChildren();
 if(selected){
   line(selected,palette.selected,2,"Selección");
   const focal=document.createElement("div");focal.className="edge";focal.append(btn(selected));
   for(const [name,id] of Object.entries(selected.references)){
    const target=map.get(id); if(!target)continue;
    const edge=document.createElement("small");edge.textContent=(rel[name]||name)+" ↳";focal.append(edge,btn(target));
   }
   const inbound=options.filter(e=>Object.values(e.references).includes(selected.id)).slice(-5);
   for(const e of inbound){const edge=document.createElement("small");edge.textContent="Relacionado ↤";focal.append(edge,btn(e));}
   nodes.append(focal);
   detail(inspector,"Evento",tr[selected.kind]||selected.kind);
   detail(inspector,"Precio",Number(selected.price).toFixed(5));
   detail(inspector,"Origen",fmt(selected.origin));detail(inspector,"Conocido desde",fmt(selected.available_at));
   detail(inspector,"Estado al corte",(byObj.get(selected.object_id)||selected).payload.validity||"No aplica");
   if(selected.payload.reason)detail(inspector,"Motivo",reason[selected.payload.reason]||selected.payload.reason);
   const related=displayed.filter(e=>e.object_id===selected.object_id && e.payload.validity);
   for(const e of related)inspector.append(btn(e));
   const pre=document.createElement("pre");pre.textContent=JSON.stringify(selected.payload,null,2);inspector.append(pre);
 }else{inspector.textContent="Selecciona un nodo o un nivel de la gráfica.";}
 if(!hits.length){const x=document.createElement("p");x.textContent="No hay nodos para este corte y filtro.";nodes.append(x);}
 for(const e of hits.slice(-18).reverse())nodes.append(btn(e));
 for(const e of options.slice(-22).reverse())timeline.append(btn(e));
 $("comparison").textContent=["fixed","displacement"].map(m=>(m==="fixed"?"Ventanas: ":"Desplazamiento: ")+
    less(data.history[m],cutoff).filter(e=>e.at>=data.start&&e.kind==="BOS").length+" BOS").join(" · ");
 document.body.dataset.visibleCut=String(cutoff);
 document.body.dataset.renderedEvents=String(displayed.length);
}
function step(delta){index=Math.max(0,Math.min(cuts.length-1,index+delta));paint();}
function stop(){clearInterval(timer);timer=null;$("play").textContent="Reproducir";}
$("play").onclick=()=>{if(timer){stop();return;} if(index===cuts.length-1)index=0;
 $("play").textContent="Pausa";timer=setInterval(()=>{if(index===cuts.length-1){stop();return;}step(1);},1200/Number($("speed").value));};
$("speed").onchange=()=>{if(timer){stop();$("play").click();}};
$("prev").onclick=()=>{stop();step(-1);};$("next").onclick=()=>{stop();step(1);};$("first").onclick=()=>{stop();index=0;paint();};
$("cut").onchange=()=>{stop();index=Number($("cut").value);paint();};
$("method").onchange=()=>{chosen=null;paint();};
for(const id of ["lane","valid","query"])$(id).oninput=()=>paint(false);
chart.subscribeClick(e=>{
 if(!e.point||!lineRows.length)return;const price=series.coordinateToPrice(e.point.y);
 if(price!==null){const nearest=[...lineRows].sort((a,b)=>Math.abs(a.e.price-price)-Math.abs(b.e.price-price))[0].e;
  if(Math.abs(series.priceToCoordinate(nearest.price)-e.point.y)<=9)choose(nearest.id);}
});
for(let i=0;i<cuts.length;i++){const option=document.createElement("option");option.value=i;option.textContent=fmt(cuts[i]);$("cut").append(option);}
$("dataset").textContent=data.synthetic?"Demostración sintética":"Archivo privado · 2025";
if(cuts.length)paint();else throw Error("No hay cierres para visualizar");
if(new URLSearchParams(location.search).has("autoprueba") && cuts.length>1){
 const startN=displayed.length; index=cuts.length-1;paint();
 const testEvent=displayed.find(e=>e.kind==="BOS")||displayed.find(e=>e.kind==="FRACTAL_CONFIRMED");
 if(testEvent)choose(testEvent.id);
 if(testEvent && displayed.length>startN && $("inspector").textContent.includes("Precio") &&
    $("chart").querySelector("canvas")){index=0;chosen=null;paint();if(displayed.length===startN)document.body.dataset.smoke="passed";}
}
</script></html>
"""


def render(events, synthetic=False):
    if set(events)!={"fixed","displacement"}:
        raise ValueError("Missing parallel series")
    packet=json.dumps({"history":events,"start":1735689600,"synthetic":synthetic},
                      ensure_ascii=True,separators=(",",":")).replace("<","\\u003c")
    # Keep the existing vendor bundle local and bundled; no CDN or network calls.
    vendor=VENDOR.read_text(encoding="utf-8").replace("</script","<\\/script")
    return PAGE.replace("__VENDOR__",vendor).replace("__HISTORY__",packet).encode("utf-8")


def demo():
    rows={m:[] for m in ("fixed","displacement")}
    start=1735689600
    for m in rows:
        for i,(op,high,low,close) in enumerate(((1.10,1.12,1.09,1.11),(1.11,1.15,1.10,1.14),
             (1.14,1.142,1.10,1.12),(1.12,1.16,1.11,1.155),(1.155,1.157,1.10,1.11))):
            end=start+(i+1)*86400
            rows[m].append({"kind":"CANDLE","id":f"{m}-c{i}","object_id":str(i),"at":end,"available_at":end,
                "origin":end-86400,"lane":"data","price":close,"references":{},
                "payload":{"open_broker_epoch":end-86400,"open":op,"high":high,"low":low,"close":close}})
            if i==3:
                rows[m].append({"kind":"BOS","id":f"{m}-bos","object_id":"test","at":end,"available_at":end,
                 "origin":end-86400*3,"lane":"inner","price":1.15,"references":{"close":f"{m}-c{i}"},
                 "payload":{"scope":"INTERNAL_CANDIDATE","reason":"NESTED_BREAK_PARENT_INTACT"}})
    return rows


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--events",type=Path,help="Private MSG journal JSON; omit for synthetic data")
    a=cli.parse_args()
    freeze(a.output,render(json.loads(a.events.read_bytes()) if a.events else demo(),synthetic=not a.events))
