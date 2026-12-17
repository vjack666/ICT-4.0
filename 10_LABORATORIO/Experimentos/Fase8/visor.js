(() => {
  "use strict";
  const data=JSON.parse(document.getElementById("payload").textContent);
  const E=id=>document.getElementById(id), L=window.LightweightCharts, G=window.ICTGeometry;
  const deterministic=data.replay_kind==="M15_DETERMINISTA";
  const visible=x=>x.observed_at??x.evidence.known_at;
  const labels={CONFIRMADO:"Confirmado",INVALIDADO:"Invalidado",SIN_EVIDENCIA:"Sin evidencia",
    EN_ESPERA:"En espera",TOCADO_H1:"Toque registrado en H1"};
  const explanations={BOS_H4_VINCULADO_A_FVG:"BOS de H4 enlazado a su FVG",
    RANGO_H1_SOLAPA_ZONA_H4:"El rango cerrado de H1 alcanzó la zona",
    BOS_M15_POSTERIOR_AL_TOQUE_H1:"BOS de M15 posterior al toque de H1",
    CIERRE_M15_TRASPASA_BORDE_OPUESTO:"M15 cerró más allá del borde contrario",
    HUECO_SOLAPA_ESCENARIO:"Un hueco impide comprobar el orden"};
  const format=t=>new Date(1000*t).toISOString().slice(0,16).replace("T"," ");
  const frames=["D1","H4","H1","M15"], controls={};
  let chosen=null,ticks=[],i=0,timer=null,cut=null;
  E("title").textContent=data.symbol+(deterministic?" · Replay M15 determinista":" · Un escenario de D1 a M15")+(data.dataset_kind?" · Datos sintéticos":"");
  let caseNumber=0;
  for(const k of Object.keys(data.examples)){
    const opt=document.createElement("option");opt.value=k;opt.textContent="Caso "+(++caseNumber);E("case").append(opt);
  }
  for(const f of frames){
    const section=document.createElement("section"), h=document.createElement("h2"),pane=document.createElement("div"),meta=document.createElement("p");
    h.textContent=f;pane.className="chart";section.append(h,pane,meta);E("maps").append(section);
    const chart=L.createChart(pane,{autoSize:true,layout:{background:{color:"#142334"},textColor:"#e8f2fc"},
      grid:{vertLines:{color:"#23384b"},horzLines:{color:"#23384b"}},localization:{timeFormatter:format},
      timeScale:{timeVisible:true,secondsVisible:false,rightOffset:2}});
    const prices=chart.addSeries(L.CandlestickSeries,{priceFormat:{type:"price",precision:data.symbol==="USDJPY"?3:5,minMove:data.symbol==="USDJPY"?0.001:0.00001}});
    const layer=G.mount(pane,true);
    const c=controls[f]={chart,prices,layer,meta,pane,items:[]};
    const redraw=()=>G.draw(layer,chart,prices,c.items);
    c.redraw=redraw;new ResizeObserver(redraw).observe(pane);
    chart.timeScale().subscribeVisibleLogicalRangeChange(()=>requestAnimationFrame(redraw));
  }
  function stop(){if(timer!==null)clearInterval(timer);timer=null;E("play").textContent="▶ Reproducir";}
  function paint(){
    cut=ticks[i];
    const {scenario,trace,frames:series}=chosen;
    const seen=trace.filter(x=>visible(x)<=cut),last=seen.at(-1);
    E("time").textContent=format(cut)+" · "+(i+1)+"/"+ticks.length+
      (deterministic?" velas de este caso ("+data.closed_m15.toLocaleString("es-EC")+" M15 auditadas)":"");
    E("status").textContent=last ? labels[last.state]+": "+explanations[last.reason] : "Antes de que nazca la expectativa H4.";
    const zone=scenario.zone, context=scenario.daily_at_birth;
    E("context").textContent=last ? "Contexto D1 al nacer: "+context.bias+" · "+(context.status==="SUFICIENTE"?"evidencia suficiente":"contexto insuficiente")
      +(context.range?" · rango "+context.range.low.level+" a "+context.range.high.level:"") : "Todavía no hay contexto vinculado a este caso.";
    E("details").textContent=last ? "Zona "+zone.low+"–"+zone.high+" · "+last.evidence.frame+" · "+format(last.evidence.known_at)+" · ID "+scenario.id : "";
    const gap=chosen.gap;
    const showGap=!!(gap && cut>=gap.next);
    E("gap").hidden=!showGap;
    E("gap").textContent=showGap ? "Hueco entre cierres: "+format(gap.previous)+" → "+format(gap.next)+
      " (hora del bróker). No se añadieron velas ni se supuso el resultado." : "";
    for(const f of frames){
      const c=controls[f], rows=series[f].filter(b=>b.closed<=cut), latest=rows.at(-1);
      c.prices.setData(rows.map(({closed,...rest})=>rest));
      c.pane.dataset.frame=f;c.pane.dataset.rows=String(rows.length);
      c.pane.dataset.lastClosed=latest?String(latest.closed):"";
      c.meta.textContent=latest ? "Último cierre: "+format(latest.closed)+" · huella "+data.hashes[f].slice(0,12) : "Sin vela cerrada al corte.";
      c.items=[];
      if(last && latest && f!=="D1" && !["INVALIDADO","SIN_EVIDENCIA","CONFIRMADO"].includes(last.state)){
        const start=rows.find(r=>r.closed>=scenario.born);
        if(start)c.items.push({kind:"FVG",dir:scenario.direction,from:start.time,to:latest.time,low:zone.low,high:zone.high,
          touched:last.state==="TOCADO_H1",segment:true});
      }
      if(last && f==="H4"){
        const bos=scenario.parent,a=rows.find(r=>r.time===bos.origin),b=rows.find(r=>r.time===bos.source_open);
        if(a&&b)c.items.push({kind:"BOS",from:a.time,to:b.time,level:bos.level,close:b.close,segment:true,originVisible:true});
      }
      c.pane.dataset.overlays=c.items.map(x=>x.kind).join(",");
      if(rows.length)c.chart.timeScale().fitContent();
      requestAnimationFrame(c.redraw);
    }
    document.body.dataset.currentCut=String(cut);
    document.body.dataset.phaseState=last?.state??"PREVIO";
    document.body.dataset.m15Position=String(i);
    E("prev").disabled=i===0;E("next").disabled=i===ticks.length-1;
  }
  function step(n){i=Math.max(0,Math.min(ticks.length-1,i+n));paint();}
  function start(){
    stop();chosen=data.examples[E("case").value];i=0;
    const closes=chosen.frames.M15.filter(r=>r.closed>=chosen.from).map(r=>r.closed);
    ticks=deterministic ? closes : [...new Set([...closes,...chosen.trace.map(visible)])].sort((a,b)=>a-b);
    paint();
  }
  E("case").addEventListener("change",start);
  E("prev").addEventListener("click",()=>{stop();step(-1);});
  E("next").addEventListener("click",()=>{stop();step(1);});
  function schedule(){
    timer=setInterval(()=>{if(i===ticks.length-1){stop();return;}step(1);},350/Number(E("speed").value));
  }
  E("play").addEventListener("click",()=>{if(timer!==null){stop();return;}if(i===ticks.length-1){i=0;paint();}
    E("play").textContent="Pausar";
    schedule();
  });
  E("speed").addEventListener("change",()=>{if(timer!==null){clearInterval(timer);schedule();}});
  if(E("case").options.length)start();
})();
