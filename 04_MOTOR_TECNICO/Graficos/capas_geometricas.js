/* One visual grammar for TradingView in both the local charts and the Site. */
(() => {
  "use strict";
  const svgNS="http://www.w3.org/2000/svg";
  const ink={BOS:"#ffd174",CHoCH:"#c5acff",UP:"#61dab8",DOWN:"#ff9da6"};
  function mount(pane, replay=false){
    pane.style.position="relative";
    const layer=document.createElementNS(svgNS,"svg");
    layer.setAttribute("aria-hidden","true");
    layer.style.cssText="position:absolute;inset:0;width:100%;height:100%;background:transparent;pointer-events:none;overflow:hidden";
    if(replay)layer.style.zIndex="2";
    layer.dataset.ictGeometry="true";
    pane.append(layer);
    return layer;
  }
  function add(tag,attrs){
    const element=document.createElementNS(svgNS,tag);
    for(const [name,value] of Object.entries(attrs))element.setAttribute(name,String(value));
    return element;
  }
  function draw(layer,chart,prices,items){
    const box=layer.getBoundingClientRect();
    const bottom=Math.max(0,box.height-chart.timeScale().height());
    const right=Math.max(0,box.width-chart.priceScale("right").width());
    const screenX=t=>chart.timeScale().timeToCoordinate(t);
    const screenY=y=>prices.priceToCoordinate(y);
    const areas=[],lines=[];
    for(const item of items){
      const start=screenX(item.from),end=screenX(item.to);
      if(start===null||end===null||start>right||end<0)continue;
      const x1=Math.max(0,start-2);
      const x2=item.replayReference && item.kind!=="FVG" ? right :
        Math.min(right,Math.max(end+4,start+12));
      if(x2<=x1)continue;
      if(item.kind==="FVG"){
        const hi=screenY(item.high),lo=screenY(item.low);
        if(hi===null||lo===null)continue;
        const top=Math.max(0,Math.min(hi,lo)),low=Math.min(bottom,Math.max(hi,lo));
        if(low<=top)continue;
        areas.push(add("rect",{x:x1,y:top,width:x2-x1,height:low-top,
          fill:ink[item.dir],"fill-opacity":".16",stroke:ink[item.dir],"stroke-opacity":".68","data-tool":"FVG"}));
      }else if(item.kind==="BOS"||item.kind==="CHoCH"){
        const y=screenY(item.level);
        if(y===null||y<0||y>bottom)continue;
        lines.push(add("line",{x1,x2,y1:y,y2:y,stroke:ink[item.kind],"stroke-width":2,
          "stroke-dasharray":item.kind==="CHoCH"?"5 3":"none","data-tool":item.kind}));
        if(x2-x1>=34&&y>=14){
          const name=add("text",{x:x1+4,y:y-4,fill:ink[item.kind],"font-size":item.replayReference?13:12,
            "font-weight":item.replayReference?700:400,stroke:item.replayReference?"#0d1726":"none",
            "stroke-width":3,"paint-order":"stroke"});
          name.textContent=item.kind;lines.push(name);
        }
      }
    }
    layer.replaceChildren(...areas,...lines);
    layer.dataset.zones=String(areas.length);
  }
  window.ICTGeometry={mount,draw};
})();
