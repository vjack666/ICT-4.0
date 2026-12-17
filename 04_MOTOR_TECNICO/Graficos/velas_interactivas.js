(() => {
  const L=window.LightweightCharts, G=window.ICTGeometry;
  const brokerLabel=t=>new Date(t*1000).toISOString().slice(0,16).replace("T"," ");
  for(const section of document.querySelectorAll("section[data-frame]")){
    const svg=section.querySelector("svg");
    const pane=document.createElement("div");
    pane.style.height="290px";
    try{
      const rows=[...svg.querySelectorAll("[data-ohlc]")].map(node=>{
        const [open,high,low,close]=JSON.parse(node.dataset.ohlc);
        return {time:Number(node.dataset.openBroker),open,high,low,close};
      });
      const last=rows.at(-1).time;
      const lines=[...svg.querySelectorAll("[data-structure]")].map(node=>({
        kind:node.dataset.structure,from:Number(node.dataset.pivot),to:Number(node.dataset.break),
         level:Number(node.dataset.level),close:Number(node.dataset.close),segment:true,originVisible:true
      }));
      const zones=[...svg.querySelectorAll("[data-zone]")].map(node=>({
        kind:"FVG",dir:node.dataset.direction,from:Number(node.dataset.zone),to:last,
        low:Number(node.dataset.low),high:Number(node.dataset.high)
      }));
      svg.before(pane);
      const chart=L.createChart(pane,{autoSize:true,
        layout:{background:{color:"#121925"},textColor:"#e7eef7",attributionLogo:true},
        grid:{vertLines:{color:"#273549"},horzLines:{color:"#273549"}},
        localization:{timeFormatter:brokerLabel},timeScale:{timeVisible:true,secondsVisible:false,rightOffset:2}});
      const prices=chart.addSeries(L.CandlestickSeries,{
        priceFormat:{type:"price",precision:8,minMove:.00000001},priceLineVisible:false,lastValueVisible:false});
      prices.setData(rows);
      const layer=G.mount(pane);
      const redraw=()=>G.draw(layer,chart,prices,zones.concat(lines));
      chart.timeScale().subscribeVisibleLogicalRangeChange(()=>requestAnimationFrame(redraw));
      new ResizeObserver(redraw).observe(pane);
      chart.timeScale().fitContent();
      if(!pane.querySelector("canvas"))throw new Error("No canvas");
      svg.style.display="none";
      pane.dataset.ictRows=String(prices.data().length);
      pane.dataset.ictBos=String(lines.filter(x=>x.kind==="BOS").length);
      pane.dataset.ictChoch=String(lines.filter(x=>x.kind==="CHoCH").length);
      requestAnimationFrame(redraw);
    }catch(_){
      pane.remove();svg.style.display="";
      section.dataset.ictFallback="static";
    }
  }
})();
