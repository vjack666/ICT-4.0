(() => {
  "use strict";
  const el=id=>document.getElementById(id);
  function tab(name){
    for(const mode of ["film","data","memory"]){
      el("panel-"+mode).hidden=mode!==name;
      el("tab-"+mode).setAttribute("aria-selected",String(mode===name));
    }
    if(name!=="film")stop();
    else if(prices)requestAnimationFrame(drawZones);
  }
  el("tab-film").addEventListener("click",()=>tab("film"));
  el("tab-data").addEventListener("click",()=>tab("data"));
  el("tab-memory").addEventListener("click",()=>tab("memory"));
  const L=window.LightweightCharts;
  if(!L||!window.ICTGeometry){el("film-state").textContent="No se pudo cargar el visor de TradingView.";return;}
  const FRAMES={D1:86400,H4:14400,H1:3600,M15:900};
  const PAIRS=["EURUSD","GBPUSD","USDJPY"];
  const speeds=[{label:"1×",ms:900},{label:"2×",ms:450},{label:"4×",ms:225}];
  let speed=0;
  const METHODS=["A","B","C"];
  let comparison=null, preview=false, chosen=null, cursor=null, selection=0, zoom=79;
  const seconds=()=>FRAMES[el("film-frame").value];
  function timeIndex(bars, time, strict=false){
    let lo=0,hi=bars.length;
    while(lo<hi){const mid=(lo+hi)>>1;if(strict?bars[mid].time<=time:bars[mid].time<time)lo=mid+1;else hi=mid;}
    return lo;
  }
  const asOf=when=>timeIndex(series.bars,when-seconds(),true)-1;
  function mode(){
    const label=el("film-mode");
    label.dataset.mode=preview?"preview":"replay";
    label.textContent=preview?"Eligiendo inicio · las velas visibles son una vista previa":
      (timer===null?"Replay pausado":"Reproduciendo")+(cursor===null?"":" · corte "+marketTime(cursor));
    el("film-pick").textContent=preview?"Cancelar selección":"Elegir vela inicial";
    el("film-pick").setAttribute("aria-pressed",String(preview));
    pane.classList.toggle("selecting",preview);
    if(!preview)el("film-pick-line").hidden=true;
  }
  function move(index, newOrigin=false){
    if(index<0||index>=series.bars.length)return;
    position=index;cursor=series.bars[index].time+seconds();
    if(newOrigin)chosen=cursor;
    draw();
  }
  let movie=window.ict4Demo, series, chart,prices, floor=0, timer=null, position=0;
  const pane=el("film-chart");
  const marketTime=t=>new Date(t*1000).toISOString().slice(0,16).replace("T"," ");
  chart=L.createChart(pane,{autoSize:true,
    layout:{background:{color:"#0d1726"},textColor:"#cfdaee",attributionLogo:true},
    grid:{vertLines:{color:"#202c3e"},horzLines:{color:"#202c3e"}},
    localization:{timeFormatter:marketTime},
    timeScale:{timeVisible:true,secondsVisible:false,rightOffset:3}});
  prices=chart.addSeries(L.CandlestickSeries,{upColor:"#67dfb6",downColor:"#ff8793",
    wickUpColor:"#67dfb6",wickDownColor:"#ff8793",borderVisible:false,priceLineVisible:false});
  const overlay=window.ICTGeometry.mount(pane,true);
  let activeZones=[], levels=[], visibleBreaks=[], fitLevels=false;
  const kinds=["BOS","CHoCH"];
  function autoscale(original){
    const base=original();
    if(!base||!fitLevels||!levels.length)return base;
    const {minValue,maxValue}=base.priceRange;
    return {...base,priceRange:{minValue:Math.min(minValue,...levels.map(e=>e.level)),
      maxValue:Math.max(maxValue,...levels.map(e=>e.level))}};
  }
  prices.applyOptions({autoscaleInfoProvider:autoscale});
  function nextBreak(backward){
    const marks=series.events.filter(e=>kinds.includes(e.kind)&&!e.carried&&(backward?e.at<position:e.at>position));
    return backward?marks.at(-1):marks[0];
  }
  function showLevels(){
    for(const kind of kinds){
      const level=levels.find(e=>e.kind===kind), key=kind.toLowerCase();
      el("film-"+key).textContent=level?kind+" · "+num(level.level):kind;
      if(!level){el("film-"+key+"-status").textContent="Aún no confirmado en este corte";continue;}
      const y=prices.priceToCoordinate(level.level);
      const h=pane.clientHeight-chart.timeScale().height();
      const outside=y!==null&&(y<0||y>h);
      el("film-"+key+"-status").textContent=(level.stage==="AVISO_GIRO"?"Aviso: aún no confirma tendencia":level.stage==="CONFIRMA_GIRO"?"Confirma el giro":level.carried?"Referencia anterior":"Confirmado en la película")+
        (Number.isFinite(level.protected)?" · protege "+num(level.protected):"")+
        (outside?" · fuera de escala":"");
    }
  }
  chart.timeScale().subscribeVisibleLogicalRangeChange(()=>requestAnimationFrame(drawZones));
  new ResizeObserver(()=>drawZones()).observe(pane);
  function drawZones(){
    if(!series||el("panel-film").hidden)return;
    if(preview||position<0){overlay.replaceChildren();return;}
    const to=series.bars[position].time;
    const areas=activeZones.map(item=>({
      ...item,from:series.bars[Math.max(floor,item.at)].time,to,
      ...(movie.profile==="LAB_D"?{touched:item.touched!==null&&item.touched<=position,half:item.half!==null&&item.half<=position}:{}),
    }));
    const lines=visibleBreaks.filter(e=>e.at>=floor).map(item=>{
      const origin=Number.isInteger(item.pivot)?item.pivot:null;
      return {...item,from:series.bars[origin===null?item.at:Math.max(floor,origin)].time,
        to:series.bars[item.at].time,close:series.bars[item.at].close,
        segment:true,originVisible:origin!==null&&origin>=floor};
    });
    window.ICTGeometry.draw(overlay,chart,prices,areas.concat(lines));
    showLevels();
  }
  function num(x){return String(Number(x.toPrecision(7)));}
  function msg(x){return x.kind==="FVG"
    ? "Aparece FVG "+(x.dir==="UP"?"alcista":"bajista")+" entre "+num(x.low)+" y "+num(x.high)+"."
    : (x.carried?"Referencia anterior: ":"")+x.kind+" "+(x.dir==="UP"?"alcista":"bajista")+" en el nivel "+num(x.level)+"."+
      (x.stage==="AVISO_GIRO"?" Rompió el nivel protegido: giro pendiente.":x.stage==="CONFIRMA_GIRO"?" Confirma el giro en la nueva dirección.":"");}
  function buttons(){
    el("film-play").disabled=preview||position===series.bars.length-1;
    el("film-restart").disabled=preview||chosen===null;
    el("film-prev").disabled=preview||position<=0;
    el("film-next").disabled=preview||position===series.bars.length-1;
    el("film-prev-break").disabled=preview||!nextBreak(true);
    el("film-next-break").disabled=preview||!nextBreak(false);
    el("film-fit-levels").disabled=preview||!levels.length;
    el("film-focus").disabled=preview;
  }
  function renderPreview(){
    const start=Math.max(0,selection-300), end=Math.min(series.bars.length,selection+301);
    levels=[];activeZones=[];visibleBreaks=[];showLevels();overlay.replaceChildren();
    prices.setData(series.bars.slice(start,end));
    const endAt=Math.min(end-start+3,selection-start+Math.min(24,zoom/3));
    chart.timeScale().setVisibleLogicalRange({from:Math.max(-3,endAt-zoom),to:Math.max(10,endAt)});
    el("film-tick").textContent="Vista previa · "+marketTime(series.bars[selection].time);
    el("film-state").textContent="Solo selección de fecha. Los niveles están ocultos.";
    el("film-events").textContent="Haz clic en una vela para empezar desde su cierre.";
    mode();buttons();
  }
  function draw(){
    if(preview){renderPreview();return;}
    if(position<0){
      levels=[];activeZones=[];visibleBreaks=[];prices.setData([]);overlay.replaceChildren();showLevels();buttons();mode();
      el("film-tick").textContent="No hay una vela cerrada en este marco al corte elegido.";
      el("film-events").textContent="Avanza una vela o vuelve al marco anterior.";
      el("film-state").textContent="No se muestran velas futuras.";return;
    }
    const seen=series.events.filter(e=>e.at<=position);
    activeZones=seen.filter(e=>e.kind==="FVG"&&(e.until===null||position<e.until)&&
      (movie.profile!=="LAB_D"||e.filled===null||position<e.filled));
    const invalid=seen.filter(e=>e.kind==="FVG"&&e.until===position);
    const events=seen.filter(e=>e.at===position);
    const observed=seen.filter(e=>kinds.includes(e.kind));
    levels=kinds.map(kind=>observed.filter(e=>e.kind===kind).at(-1)).filter(Boolean);
    visibleBreaks=observed.filter(e=>!e.carried).slice(-8);
    floor=movie.history==="FULL"?Math.max(0,position-649):0;
    prices.setData(series.bars.slice(floor,position+1));
    showLevels();
    buttons();
    const end=Math.max(15,position-floor+4);
    chart.timeScale().setVisibleLogicalRange({from:Math.max(-3,end-zoom),to:end});
    requestAnimationFrame(drawZones);
    el("film-tick").textContent="Vela "+(position+1)+" de "+series.bars.length+" · "+marketTime(series.bars[position].time);
    if(movie.history==="FULL"){
      const frame=el("film-frame").value;
      el("film-tick").textContent="Vela "+(position+1).toLocaleString("es-EC")+" de "+series.bars.length.toLocaleString("es-EC")+" · Cierra "+marketTime(series.bars[position].time+FRAMES[frame])+" (hora del bróker)";
    }
    if(comparison){
      const method=el("film-method").value;
      const context=series.variants[method].context;
      const detail=Object.keys(FRAMES).filter(f=>context[f]).map(f=>{
        const x=context[f][position];
        return f+" "+(x==="UP"?"alcista":x==="DOWN"?"bajista":"sin ruptura registrada");
      });
      el("film-context").textContent=detail.length?"Última ruptura visible en los marcos superiores al cierre: "+detail.join(" · ")+". No es una entrada.":"D1 es la primera sección; no usa un marco superior.";
      el("film-tick").textContent="Vela "+(position+1)+" de "+series.bars.length+" · Cierra "+marketTime(series.bars[position].time+FRAMES[el("film-frame").value])+" (hora del bróker)";
    }
    el("film-state").textContent=activeZones.length+" FVG activos · "+(movie.source==="SYNTHETIC"?"Ejemplo sintético":"Captura de ForexClub demo, solo local");
    const mitigated=movie.profile==="LAB_D"?seen.filter(e=>e.kind==="FVG"&&(e.filled===position||e.half===position||e.touched===position)):[];
    const current=events.map(msg).concat(mitigated.map(e=>(e.filled===position?"FVG mitigado: se tocó el borde opuesto":e.half===position?"Mitad del FVG tocada":"Primer contacto con FVG")+" ("+num(e.low)+"–"+num(e.high)+").")).concat(invalid.map(e=>"Sale FVG "+num(e.low)+"–"+num(e.high)+": el cierre cruzó el borde contrario."));
    el("film-events").textContent=current.join(" ")||"Sin cambios de herramienta en este cierre.";
    if(position===series.bars.length-1)stop();
    mode();
  }
  function stop(){
    if(timer!==null){clearInterval(timer);timer=null;}
    el("film-play").textContent="▶ Reproducir";
    mode();
  }
  function setFrame(keepCut=false){
    stop();preview=false;floor=0;position=0;
    if(comparison){
      const pair=el("film-pair").value;
      movie={symbol:pair,source:comparison.source,frames:comparison.pairs[pair][el("film-section").value]};
      el("film-title").textContent="Comparación histórica · "+pair;
      el("film-anchor").textContent=el("film-section").value==="linked"?"Momento común: "+marketTime(comparison.pairs[pair].anchor)+" (hora del bróker). Cada marco muestra el último cierre disponible a ese corte. Puedes seguir avanzando para ver qué pasó después.":"Ejemplo elegido por marco; puede ser de otra fecha. No es una operación.";
      el("film-focus").textContent=el("film-section").value==="linked"?"Ir al último cierre del corte":"Ir al cierre del caso";
    }
    const view=movie.frames[el("film-frame").value];
    series=comparison?{...view,events:view.variants[el("film-method").value].events}:view;
    if(keepCut&&cursor!==null){position=asOf(cursor);}
    else {cursor=series.bars[0].time+seconds();chosen=cursor;zoom=79;}
    const full=movie.history==="FULL";
    el("film-history").hidden=!full;
    if(full){
      const start=marketTime(series.bars[0].time).slice(0,10);
      const end=marketTime(series.bars.at(-1).time).slice(0,10);
      el("film-date").min=start;el("film-date").max=end;el("film-date").value=position<0?start:marketTime(series.bars[position].time).slice(0,10);
      el("film-history-range").textContent=start+" a "+end+" · "+series.bars.length.toLocaleString("es-EC")+" velas guardadas · "+(movie.profile==="LAB_D"?"Experimento D · no activado":"Motor actual (A)");
    }
    prices.applyOptions({priceFormat:{type:"price",precision:movie.symbol.endsWith("JPY")?3:5,
      minMove:movie.symbol.endsWith("JPY")?.001:.00001}});
    draw();
  }
  function controls(active){
    for(const x of ["film-pair-label","film-method-label","film-section-label","film-focus","film-context","film-anchor"])el(x).hidden=!active;
  }
  function load(packet){
    comparison=null;controls(false);movie=packet;
    el("film-frame").replaceChildren(...["D1","H4","H1","M15"].filter(f=>movie.frames[f]).map(f=>new Option(f,f)));
    el("film-frame").value=movie.history==="FULL"&&movie.frames.D1?"D1":movie.frames.M15?"M15":el("film-frame").options[0].value;
    el("film-title").textContent=movie.profile==="LAB_D"?"Experimento D · "+movie.symbol:movie.source==="SYNTHETIC"?"Escena de prueba":(movie.history==="FULL"?"Histórico completo · ":"Película · ")+movie.symbol;
    setFrame();
  }
  function validComparison(p){
    if(p?.schema!=="ict4.comparison/1"||p.source!=="FOREXCLUB_DEMO_LOCAL"||Object.keys(p.pairs||{}).length!==3)return false;
    return PAIRS.every(symbol=>{
      const pair=p.pairs[symbol];
      if(!pair||!Number.isSafeInteger(pair.anchor))return false;
      return ["frames","linked"].every(section=>Object.keys(pair[section]||{}).length===4&&Object.entries(FRAMES).every(([f,seconds],i)=>{
        const scene=pair[section][f];
        if(!scene||!Number.isInteger(scene.focus)||!Array.isArray(scene.bars)||scene.focus<0||scene.focus>=scene.bars.length)return false;
        if(section==="linked" && (scene.bars[scene.focus]?.time+seconds>pair.anchor||
          (scene.bars[scene.focus+1]&&scene.bars[scene.focus+1].time+seconds<=pair.anchor)))return false;
        return METHODS.every(m=>{
          const track=scene.variants?.[m];
          if(!valid({schema:"ict4.movie/1",source:p.source,symbol,frames:{[f]:{bars:scene.bars,events:track?.events}}}))return false;
          const keys=Object.keys(FRAMES).slice(0,i);
          return Object.keys(track.context||{}).length===keys.length&&keys.every(k=>Array.isArray(track.context[k])&&
            track.context[k].length===scene.bars.length&&track.context[k].every(x=>x===null||x==="UP"||x==="DOWN"));
        });
      }));
    });
  }
  function compare(packet){
    comparison=packet;controls(true);
    el("film-pair").replaceChildren(...PAIRS.map(p=>new Option(p,p)));el("film-pair").value=PAIRS[0];
    el("film-frame").replaceChildren(...Object.keys(FRAMES).map(f=>new Option(f,f)));el("film-frame").value="D1";
    el("film-method").value="A";el("film-section").value="linked";setFrame();
  }
  function valid(p){
    if(p?.schema!=="ict4.movie/1"||!["SYNTHETIC","FOREXCLUB_DEMO_LOCAL"].includes(p.source)||
      typeof p.symbol!=="string"||!/^[A-Z]{4,6}$/.test(p.symbol))return false;
    const f=Object.entries(p.frames||{});
    const limit=p.history==="FULL"&&p.source==="FOREXCLUB_DEMO_LOCAL"?120000:600;
    return f.length>0&&f.every(([name,data])=>["D1","H4","H1","M15"].includes(name)&&Array.isArray(data?.bars)&&
      data.bars.length>=3&&data.bars.length<=limit&&data.bars.every((b,i)=>Number.isSafeInteger(b?.time)&&
      (!i||b.time>data.bars[i-1].time)&&[b.open,b.high,b.low,b.close].every(v=>Number.isFinite(v)&&v>0)&&
      b.low<=Math.min(b.open,b.close)&&b.high>=Math.max(b.open,b.close))&&Array.isArray(data.events)&&
      data.events.length<=data.bars.length*4&&data.events.every(e=>e&&
      (p.profile!=="LAB_D" || (e.kind==="FVG"?
        [e.touched,e.half,e.filled].every(i=>i===null||Number.isInteger(i)&&i>e.at&&i<data.bars.length&&(e.until===null||i<=e.until))&&
        (e.half===null||e.touched!==null&&e.touched<=e.half)&&(e.filled===null||e.half!==null&&e.half<=e.filled):
        (e.kind==="CHoCH"?e.stage==="AVISO_GIRO":["CONFIRMA_GIRO","CONTINUACION"].includes(e.stage))&&
        (e.protected===null||Number.isFinite(e.protected))))&&Number.isInteger(e.at)&&e.at>=0&&e.at<data.bars.length&&
      (e.dir==="UP"||e.dir==="DOWN")&&(e.kind==="FVG" ?
      Number.isFinite(e.low)&&Number.isFinite(e.high)&&e.high>e.low&&(e.until===null||
      Number.isInteger(e.until)&&e.until>e.at&&e.until<data.bars.length) :
      (e.kind==="BOS"||e.kind==="CHoCH")&&Number.isFinite(e.level)&&(e.pivot===null||Number.isInteger(e.pivot)&&e.pivot>=0&&e.pivot<e.at))));
  }
  for(const [id,backward] of [["film-prev-break",true],["film-next-break",false]]){
    el(id).addEventListener("click",()=>{
      stop();const e=nextBreak(backward);if(e)move(e.at);
    });
  }
  el("film-fit-levels").addEventListener("click",()=>{
    stop();fitLevels=!fitLevels;el("film-fit-levels").setAttribute("aria-pressed",String(fitLevels));
    prices.applyOptions({autoscaleInfoProvider:autoscale});draw();
  });
  el("film-date-go").addEventListener("click",()=>{
    if(movie.history!=="FULL")return;
    const field=el("film-date");
    if(!field.value||!field.checkValidity())return;
    const time=Date.parse(field.value+"T00:00:00Z")/1000;
    stop();const index=Math.min(timeIndex(series.bars,time),series.bars.length-1);
    if(preview){selection=index;renderPreview();}
    else move(index,true);
  });
  el("film-frame").addEventListener("change",()=>setFrame(true));
  el("film-pair").addEventListener("change",()=>setFrame(false));
  el("film-section").addEventListener("change",()=>setFrame(false));
  el("film-method").addEventListener("change",()=>setFrame(true));
  el("film-focus").addEventListener("click",()=>{stop();move(series.focus,true);});
  function togglePick(){
    stop();
    if(preview){preview=false;draw();return;}
    preview=true;selection=position<=0?series.bars.length-1:position;
    renderPreview();pane.focus({preventScroll:true});
  }
  function play(){
    if(preview||timer!==null){stop();return;}
    if(position>=series.bars.length-1)return;
    el("film-play").textContent="⏸ Pausar";
    timer=setInterval(()=>{if(position+1<series.bars.length)move(position+1);else stop();},
        speeds[speed].ms);
    mode();
  }
  function step(n){if(preview)return;stop();move(position+n);}
  el("film-pick").addEventListener("click",togglePick);
  el("film-play").addEventListener("click",play);
  el("film-speed").addEventListener("click",()=>{
    speed=(speed+1)%speeds.length;
    el("film-speed").textContent="Velocidad: "+speeds[speed].label;
    if(timer!==null){stop();play();}
  });
  el("film-prev").addEventListener("click",()=>step(-1));
  el("film-next").addEventListener("click",()=>step(1));
  el("film-restart").addEventListener("click",()=>{
    if(chosen===null||preview)return;
    stop();cursor=chosen;position=asOf(cursor);draw();
  });
  chart.subscribeCrosshairMove(e=>{
    const line=el("film-pick-line");
    line.hidden=!preview||!e.point||typeof e.time!=="number";
    if(!line.hidden){
      const x=chart.timeScale().timeToCoordinate(e.time);
      if(x===null)line.hidden=true;
      else line.style.left=x+"px";
    }
  });
  chart.subscribeClick(e=>{
    if(!preview||typeof e.time!=="number")return;
    const index=timeIndex(series.bars,e.time);
    if(series.bars[index]?.time!==e.time)return;
    preview=false;move(index,true);pane.focus({preventScroll:true});
  });
  pane.addEventListener("wheel",()=>requestAnimationFrame(()=>{
    const r=chart.timeScale().getVisibleLogicalRange();
    if(r&&Number.isFinite(r.to-r.from))zoom=Math.min(350,Math.max(8,r.to-r.from));
  }),{passive:true});
  pane.addEventListener("keydown",e=>{
    if(e.target!==pane)return;
    if(e.key==="Escape"&&preview){e.preventDefault();togglePick();}
    if(preview||e.ctrlKey||e.metaKey||e.altKey)return;
    if(e.code==="Space"){e.preventDefault();play();}
    else if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();step(e.key==="ArrowLeft"?-1:1);}
  });
  el("film-demo").addEventListener("click",()=>{load(window.ict4Demo);el("film-file-status").textContent="Escena sintética; no son precios reales.";});
  el("film-file").addEventListener("change",async e=>{
    const file=e.currentTarget.files?.[0];if(!file)return;
    try{
      if(file.size>33554432)throw new Error();
      const parsed=JSON.parse(await file.text());
      if(validComparison(parsed))compare(parsed);
      else if(valid(parsed))load(parsed);
      else throw new Error();el("film-file-status").textContent="Película abierta localmente. No se subió el archivo.";
    }catch{el("film-file-status").textContent="No pude leer esta película. Se conserva la vista anterior.";}
  });
  if(valid(movie))load(movie);
})();
