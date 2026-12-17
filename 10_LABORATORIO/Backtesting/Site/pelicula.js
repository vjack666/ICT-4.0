(() => {
  "use strict";
  const el=id=>document.getElementById(id);
  function tab(name){
    for(const mode of ["film","data"]){
      el("panel-"+mode).hidden=mode!==name;
      el("tab-"+mode).setAttribute("aria-selected",String(mode===name));
    }
    if(name==="data")stop();
    else if(prices)requestAnimationFrame(drawZones);
  }
  el("tab-film").addEventListener("click",()=>tab("film"));
  el("tab-data").addEventListener("click",()=>tab("data"));
  const L=window.LightweightCharts;
  if(!L||!window.ICTGeometry){el("film-state").textContent="No se pudo cargar el visor de TradingView.";return;}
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
  const overlay=window.ICTGeometry.mount(pane);
  let activeZones=[], levels=[];
  chart.timeScale().subscribeVisibleLogicalRangeChange(()=>requestAnimationFrame(drawZones));
  new ResizeObserver(()=>drawZones()).observe(pane);
  function drawZones(){
    if(!series||el("panel-film").hidden)return;
    const to=series.bars[position].time;
    window.ICTGeometry.draw(overlay,chart,prices,activeZones.concat(levels).map(item=>({
      ...item,from:series.bars[item.at].time,to,
    })));
  }
  function num(x){return String(Number(x.toPrecision(7)));}
  function msg(x){return x.kind==="FVG"
    ? "Aparece FVG "+(x.dir==="UP"?"alcista":"bajista")+" entre "+num(x.low)+" y "+num(x.high)+"."
    : (x.carried?"Referencia anterior: ":"")+x.kind+" "+(x.dir==="UP"?"alcista":"bajista")+" en el nivel "+num(x.level)+".";}
  function draw(){
    const seen=series.events.filter(e=>e.at<=position);
    activeZones=seen.filter(e=>e.kind==="FVG"&&(e.until===null||position<e.until));
    const invalid=seen.filter(e=>e.kind==="FVG"&&e.until===position);
    const events=seen.filter(e=>e.at===position);
    prices.setData(series.bars.slice(0,position+1));
    levels=["BOS","CHoCH"].map(kind=>seen.filter(e=>e.kind===kind).at(-1)).filter(Boolean);
    chart.timeScale().setVisibleLogicalRange({from:Math.max(floor-3,position-75),to:Math.max(15,position+4)});
    requestAnimationFrame(drawZones);
    el("film-scrub").value=position;
    el("film-tick").textContent="Vela "+(position+1)+" de "+series.bars.length+" · "+marketTime(series.bars[position].time);
    el("film-state").textContent=activeZones.length+" FVG activos · "+(movie.source==="SYNTHETIC"?"Ejemplo sintético":"Captura de ForexClub demo, solo local");
    const current=events.map(msg).concat(invalid.map(e=>"Sale FVG "+num(e.low)+"–"+num(e.high)+": el cierre cruzó el borde contrario."));
    el("film-events").textContent=current.join(" ")||"Sin cambios de herramienta en este cierre.";
    el("film-prev").disabled=position===0;
    el("film-next").disabled=position===series.bars.length-1;
    if(position===series.bars.length-1)stop();
  }
  function stop(){
    if(timer!==null){clearInterval(timer);timer=null;}
    el("film-play").textContent="Reproducir";
  }
  function setFrame(){
    stop();series=movie.frames[el("film-frame").value];position=0;floor=0;
    el("film-scrub").max=series.bars.length-1;
    prices.applyOptions({priceFormat:{type:"price",precision:movie.symbol.endsWith("JPY")?3:5,
      minMove:movie.symbol.endsWith("JPY")?.001:.00001}});
    draw();
  }
  function load(packet){
    movie=packet;
    el("film-frame").replaceChildren(...["D1","H4","H1","M15"].filter(f=>movie.frames[f]).map(f=>new Option(f,f)));
    el("film-frame").value=movie.frames.M15?"M15":el("film-frame").options[0].value;
    el("film-title").textContent=movie.source==="SYNTHETIC"?"Escena de prueba":"Película · "+movie.symbol;
    setFrame();
  }
  function valid(p){
    if(p?.schema!=="ict4.movie/1"||!["SYNTHETIC","FOREXCLUB_DEMO_LOCAL"].includes(p.source)||
      typeof p.symbol!=="string"||!/^[A-Z]{4,6}$/.test(p.symbol))return false;
    const f=Object.entries(p.frames||{});
    return f.length>0&&f.every(([name,data])=>["D1","H4","H1","M15"].includes(name)&&Array.isArray(data?.bars)&&
      data.bars.length>=3&&data.bars.length<=600&&data.bars.every((b,i)=>Number.isSafeInteger(b?.time)&&
      (!i||b.time>data.bars[i-1].time)&&[b.open,b.high,b.low,b.close].every(v=>Number.isFinite(v)&&v>0)&&
      b.low<=Math.min(b.open,b.close)&&b.high>=Math.max(b.open,b.close))&&Array.isArray(data.events)&&
      data.events.length<=data.bars.length*4&&data.events.every(e=>e&&Number.isInteger(e.at)&&e.at>=0&&e.at<data.bars.length&&
      (e.dir==="UP"||e.dir==="DOWN")&&(e.kind==="FVG" ?
      Number.isFinite(e.low)&&Number.isFinite(e.high)&&e.high>e.low&&(e.until===null||
      Number.isInteger(e.until)&&e.until>e.at&&e.until<data.bars.length) :
      (e.kind==="BOS"||e.kind==="CHoCH")&&Number.isFinite(e.level)&&(e.pivot===null||Number.isInteger(e.pivot)&&e.pivot>=0&&e.pivot<e.at))));
  }
  el("film-frame").addEventListener("change",setFrame);
  el("film-play").addEventListener("click",()=>{
    if(timer!==null){stop();return;}
    if(position>=series.bars.length-1){position=0;draw();}
    el("film-play").textContent="Pausar";
    timer=setInterval(()=>{if(position+1<series.bars.length){position++;draw();}else stop();},
        Number(el("film-speed").value));
  });
  el("film-prev").addEventListener("click",()=>{stop();if(position>0){position--;draw();}});
  el("film-next").addEventListener("click",()=>{stop();if(position<series.bars.length-1){position++;draw();}});
  el("film-scrub").addEventListener("input",e=>{stop();position=Number(e.target.value);draw();});
  el("film-demo").addEventListener("click",()=>{load(window.ict4Demo);el("film-file-status").textContent="Escena sintética; no son precios reales.";});
  el("film-file").addEventListener("change",async e=>{
    const file=e.currentTarget.files?.[0];if(!file)return;
    try{
      if(file.size>1048576)throw new Error();
      const parsed=JSON.parse(await file.text());if(!valid(parsed))throw new Error();
      load(parsed);el("film-file-status").textContent="Película abierta localmente. No se subió el archivo.";
    }catch{el("film-file-status").textContent="No pude leer esta película. Se conserva la vista anterior.";}
  });
  if(valid(movie))load(movie);
})();
