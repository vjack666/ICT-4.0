(() => {
  "use strict";
  const el=id=>document.getElementById(id), L=window.LightweightCharts;
  if(!el("panel-memory")||!L||!window.ICTGeometry)return;
  const frames=["D1","H4","H1","M15"], speeds=[900,450,225], terminal={UP:"Alcista",DOWN:"Bajista",UNKNOWN:"Sin evidencia",FLAT:"Neutro",TURN_PENDING_UP:"Giro alcista pendiente",TURN_PENDING_DOWN:"Giro bajista pendiente"};
  let packet=null,pos=0,selected=null,timer=null,speed=0,revision=0;
  const views={};
  function html(tag,text){const x=document.createElement(tag);if(text!==undefined)x.textContent=text;return x;}
  const fmt=t=>new Date(t*1000).toISOString().slice(0,16).replace("T"," ");
  const percent=x=>Number.isFinite(x)?x.toFixed(3)+"%":"sin historial continuo";
  const n=x=>Number.isFinite(x)?Number(x.toPrecision(8)).toString():"";
  function about(e){
    const p=e.payload;
    if(e.kind==="STRUCTURE")return p.type+" "+(terminal[p.direction]||"")+" · "+n(p.level)+(p.protected?" · protege "+n(p.protected):"");
    if(e.kind==="SWING")return "Extremo confirmado · "+n(p.level);
    if(e.kind==="SCENARIO")return ({
      RUPTURA:"BOS inicia el caso",ZONA:"FVG vinculado al impulso",RETESTEO:"Retorno al FVG observado",
      CONFIRMADO_OBSERVACION:"Confirmado por otro cierre · no es entrada",
      INVALIDADO:"Caso invalidado",SIN_CONFIRMACION:"Caso sin confirmación",SIN_EVIDENCIA:"Caso no evaluable por hueco",
    })[p.state]+(p.state==="INVALIDADO"?" · "+p.reason.replaceAll("_"," ").toLowerCase():"");
    if(e.kind==="GAP")return "Hay un hueco sin verificar; se pierde contexto estructural.";
    if(e.kind==="OBJECT_CREATED")return p.type+" "+(p.side||"")+" creado · "+(p.geometry==="RECTANGLE"?n(p.low)+" a "+n(p.high):n(p.level));
    if(e.kind==="OBJECT_STATE")return p.type+" · "+p.state.toLowerCase().replaceAll("_"," ");
    return "Cierre observado";
  }
  function mount(f){
    const root=html("section"), meta=html("p"), status=html("p"), assets=html("div"), pane=html("div");
    root.className="card";pane.className="memory-chart";assets.className="memory-links";
    root.append(html("h2",f),meta,status,pane,assets);el("memory-grid").append(root);
    const chart=L.createChart(pane,{autoSize:true,layout:{background:{color:"#0d1726"},textColor:"#cbd7e8",attributionLogo:false},
      grid:{horzLines:{color:"#202c3e"},vertLines:{color:"#202c3e"}},
      timeScale:{timeVisible:f!=="D1",rightOffset:2},localization:{timeFormatter:fmt}});
    const candle=chart.addSeries(L.CandlestickSeries,{upColor:"#67dfb6",downColor:"#ff8793",borderVisible:false,priceLineVisible:false,
      priceFormat:{type:"price",precision:packet.meta.symbol.endsWith("JPY")?3:5,minMove:packet.meta.symbol.endsWith("JPY")?.001:.00001}});
    const layer=window.ICTGeometry.mount(pane,true);
    const v=views[f]={meta,status,assets,chart,candle,layer,items:[]};
    chart.timeScale().subscribeVisibleLogicalRangeChange(()=>requestAnimationFrame(()=>draw(v)));
  }
  function draw(v){if(!el("panel-memory").hidden)window.ICTGeometry.draw(v.layer,v.chart,v.candle,v.items);}
  function inspect(key,label){
    selected={key,label};
    const cut=packet.snapshots[pos].at;
    const list=(packet.histories?.[key]||[]).filter(e=>e.available_at<=cut);
    el("memory-history-title").textContent=label;
    el("memory-history").replaceChildren(...list.map(e=>html("li",fmt(e.available_at)+" · "+about(e))),
      ...(!list.length?[html("li","No hay cambios conocidos para este objeto al corte.")]:[]));
  }
  function tick(resetRange=true){
    if(!packet)return;
    const s=packet.snapshots[pos];
    el("memory-clock").textContent=packet.meta.symbol+" · "+fmt(s.at)+" (hora del bróker) · "+(pos+1)+"/"+packet.snapshots.length;
    el("memory-status").textContent="Revisión "+packet.meta.revision.slice(0,8)+" · archivo local · no es una señal de entrada.";
    for(const f of frames){
      const state=s.frames[f],v=views[f];
      v.meta.textContent="Estructura: "+(terminal[state.structure]||state.structure)+" · impulso: "+percent(state.momentum?.momentum_pct);
      v.status.textContent=(state.last_time?"Último cierre "+fmt(state.last_time):"Sin cierre conocido")+
        " · "+state.objects_total+" objetos activos · "+Object.keys(state.scenarios).length+" escenarios pendientes";
      const bars=packet.frames[f].bars.filter(b=>b.known<=s.at).slice(-68);
      v.candle.setData(bars.map(({known,...b})=>b));
      v.items=[];
      if(bars.length){
        const from=bars[0].time,to=bars.at(-1).time;
        for(const x of state.recent_objects){
          const hist=(packet.histories[x.id]||[]).find(e=>e.kind==="OBJECT_CREATED"&&e.available_at<=s.at);
          const start=bars.find(b=>b.known>=(hist?.available_at??x.known))?.time??from;
          if(x.type==="FVG"||x.type==="OB"){
            // Separate geometry/color for OB; no detector code runs in the page.
            v.items.push({kind:"FVG",type:x.type,dir:x.direction,from:start,to,low:x.low,high:x.high,touched:x.state==="TOCADO",half:x.state==="MITAD"});
          }else if(x.type==="LIQUIDEZ")v.items.push({kind:"LIQUIDEZ",dir:x.direction,from:start,to,level:x.level});
        }
        for(const obj of [state.last_bos,state.last_choch].filter(Boolean)){
          const e=(packet.histories[obj.id]||[]).find(x=>x.kind==="STRUCTURE"&&x.available_at<=s.at);
          if(!e||e.source_open<from||e.source_open>to)continue;
          const x=Math.max(from,e.origin_time);
          v.items.push({kind:obj.type,from:bars.some(b=>b.time===x)?x:from,to:e.source_open,level:obj.level,close:obj.close,segment:true,originVisible:e.origin_time>=from});
        }
        if(resetRange)v.chart.timeScale().setVisibleLogicalRange({from:Math.max(-3,bars.length-38),to:bars.length+2});
      }
      const markers=state.recent_objects.slice(-3).concat([state.last_bos,state.last_choch].filter(Boolean),Object.values(state.scenarios));
      v.assets.replaceChildren(...markers.map(m=>{
        const label=(m.type||"Escenario")+" "+(n(m.level)||n(m.low)||"");
        const b=html("button",label);b.type="button";b.addEventListener("click",()=>inspect(m.id,f+" · "+label));return b;
      }));
      requestAnimationFrame(()=>draw(v));
    }
    const events=s.events.map(e=>{
      const li=html("li",e.frame+" · "+about(e));
      if(e.object_id){
        const b=html("button","Ver historia");b.type="button";b.addEventListener("click",()=>inspect(e.object_id,e.frame+" · "+(e.payload.type||e.kind)));li.append(" ",b);
      }
      return li;
    });
    el("memory-events").replaceChildren(...(events.length?events:[html("li","No cambió ningún objeto en este corte.")]));
    if(selected)inspect(selected.key,selected.label);
    el("memory-prev").disabled=pos===0;
    el("memory-next").disabled=el("memory-play").disabled=pos>=packet.snapshots.length-1;
    el("memory-event").disabled=!packet.snapshots.slice(pos+1).some(x=>x.events.length);
    if(pos>=packet.snapshots.length-1)stop();
  }
  function valid(p){
    if(p?.schema!=="ict4.estacion/1"||p.meta?.entry_authorized!==false||p.meta?.mode!=="OBSERVE_ONLY_NO_ORDER"||
      !/^[A-Z]{6}$/.test(p.meta?.symbol)||!/^[0-9a-f]{40}$/.test(p.meta?.revision)||!p.histories||
      !Array.isArray(p.snapshots)||p.snapshots.length<3||p.snapshots.length>720)return false;
    return frames.every(f=>Array.isArray(p.frames?.[f]?.bars)&&p.frames[f].bars.length<=700&&
      p.frames[f].bars.every((b,i,all)=>Number.isSafeInteger(b.time)&&Number.isSafeInteger(b.known)&&b.known>b.time&&
      (!i||b.time>all[i-1].time)&&[b.open,b.high,b.low,b.close].every(x=>Number.isFinite(x)&&x>0)))&&
      p.snapshots.every((s,i,all)=>Number.isSafeInteger(s.at)&&(!i||s.at>all[i-1].at)&&
        frames.every(f=>s.frames?.[f]&&Array.isArray(s.frames[f].recent_objects)&&s.frames[f].scenarios&&
          (s.frames[f].last_time===null||s.frames[f].last_time<=s.at))&&Array.isArray(s.events)&&
        s.events.every(e=>e.available_at<=s.at&&frames.includes(e.frame)&&e.payload));
  }
  function stop(){
    if(timer!==null)clearInterval(timer);
    timer=null;el("memory-play").textContent="▶ Reproducir";
  }
  function step(n){if(!packet)return;stop();pos=Math.max(0,Math.min(packet.snapshots.length-1,pos+n));tick();}
  function play(){
    if(timer!==null){stop();return;}
    if(!packet||pos>=packet.snapshots.length-1)return;
    el("memory-play").textContent="⏸ Pausar";
    timer=setInterval(()=>{pos++;tick();},speeds[speed]);
  }
  el("memory-prev").addEventListener("click",()=>step(-1));
  el("memory-next").addEventListener("click",()=>step(1));
  el("memory-event").addEventListener("click",()=>{
    const i=packet.snapshots.findIndex((s,j)=>j>pos&&s.events.length);if(i>=0)step(i-pos);
  });
  el("memory-play").addEventListener("click",play);
  el("memory-speed").addEventListener("click",()=>{
    speed=(speed+1)%3;el("memory-speed").textContent="Velocidad: "+[1,2,4][speed]+"×";
    if(timer!==null){stop();play();}
  });
  for(const id of ["tab-film","tab-data"])el(id).addEventListener("click",stop);
  el("tab-memory").addEventListener("click",()=>{if(packet)requestAnimationFrame(()=>tick());});
  el("memory-file").addEventListener("change",async e=>{
    const entry=e.currentTarget.files?.[0];if(!entry)return;
    const attempt=++revision;
    try{
      if(entry.size>33554432)throw new Error();
      const p=JSON.parse(await entry.text());
      if(attempt!==revision)return;
      if(!valid(p))throw new Error();
      stop();for(const v of Object.values(views))v.chart.remove();
      packet=p;pos=0;selected=null;el("memory-grid").replaceChildren();el("memory-history-title").textContent="Historial del objeto";
      el("memory-history").replaceChildren(html("li","Selecciona un objeto o un evento."));
      for(const f of frames)mount(f);
      el("memory-controls").hidden=el("memory-review").hidden=false;
      tick();
    }catch{el("memory-status").textContent="No pude abrir esta estación. Usa un archivo local *-estacion.json válido.";}
  });
})();
