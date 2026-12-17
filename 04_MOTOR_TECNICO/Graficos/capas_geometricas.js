/* One visual grammar for TradingView in both the local charts and the Site. */
(() => {
  "use strict";
  const svgNS="http://www.w3.org/2000/svg";
  const ink={BOS:"#ffd174",CHoCH:"#c5acff",UP:"#61dab8",DOWN:"#ff9da6",OB:"#92aaff",LIQUIDEZ:"#77c6ed"};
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
      const x1=Math.max(0,item.segment?start:start-2);
      const x2=item.replayReference && item.kind!=="FVG" ? right :
        Math.min(right,item.segment?Math.max(end,start+2):Math.max(end+4,start+12));
      if(x2<=x1)continue;
      if(item.kind==="FVG"){
        const color=item.type==="OB"?ink.OB:ink[item.dir];
        const hi=screenY(item.high),lo=screenY(item.low);
        if(hi===null||lo===null)continue;
        const top=Math.max(0,Math.min(hi,lo)),low=Math.min(bottom,Math.max(hi,lo));
        if(low<=top)continue;
        const mid=screenY((item.high+item.low)/2);
        const boundary=Math.min(low,Math.max(top,mid??(top+low)/2));
        const y1=item.half&&item.dir==="DOWN"?boundary:top;
        const y2=item.half&&item.dir==="UP"?boundary:low;
        if(item.half){
          areas.push(add("rect",{x:x1,y:top,width:x2-x1,height:low-top,fill:"none",stroke:color,
            "stroke-dasharray":"3 3","stroke-opacity":".40","data-tool":"FVG_TRAMO_TOCADO"}));
        }
        if(y2<=y1)continue;
        areas.push(add("rect",{x:x1,y:y1,width:x2-x1,height:y2-y1,
          fill:color,"fill-opacity":item.touched?".10":".19",stroke:color,"stroke-opacity":".70","data-tool":item.type==="OB"?"OB":"FVG","data-state":item.half?"MITAD":item.touched?"TOCADO":"NUEVO"}));
      }else if(item.kind==="BOS"||item.kind==="CHoCH"||item.kind==="LIQUIDEZ"){
        const y=screenY(item.level);
        if(y===null||y<0||y>bottom)continue;
        lines.push(add("line",{x1,x2,y1:y,y2:y,stroke:ink[item.kind],"stroke-width":2,
          "stroke-dasharray":item.segment||item.kind!=="BOS"?"5 3":"none","data-tool":item.kind}));
        if(item.segment){
          const edge=prices.priceToCoordinate(item.close);
          if(item.originVisible&&start>=0&&start<=right)
            lines.push(add("circle",{cx:start,cy:y,r:3,fill:ink[item.kind],"data-role":"extremo"}));
          if(edge!==null&&edge>=0&&edge<=bottom&&end>=0&&end<=right)
            lines.push(add("circle",{cx:end,cy:edge,r:5,fill:"none",stroke:ink[item.kind],"stroke-width":2,"data-role":"cierre"}));
        }
        if(x2-x1>=34&&y>=14){
          const name=add("text",{x:x1+4,y:y-4,fill:ink[item.kind],"font-size":item.replayReference?13:12,
            "font-weight":item.replayReference?700:400,stroke:item.replayReference?"#0d1726":"none",
            "stroke-width":3,"paint-order":"stroke"});
          name.textContent=item.stage==="CONFIRMA_GIRO"?"BOS · confirma":item.stage==="AVISO_GIRO"?"CHoCH · aviso":item.kind;
          lines.push(name);
        }
      }
    }
    layer.replaceChildren(...areas,...lines);
    layer.dataset.zones=String(areas.length);
  }
  window.ICTGeometry={mount,draw};
})();
