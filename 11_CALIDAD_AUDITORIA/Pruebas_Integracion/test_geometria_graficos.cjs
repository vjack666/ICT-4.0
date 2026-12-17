const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const window={};
function item(tag){return {tag, attrs:{}, dataset:{}, style:{}, children:[],
setAttribute(k,v){this.attrs[k]=v;},replaceChildren(...x){this.children=x;},
getBoundingClientRect(){return {width:340,height:200};}}}
const source=fs.readFileSync("04_MOTOR_TECNICO/Graficos/capas_geometricas.js","utf8");
vm.runInNewContext(source,{window,document:{createElementNS:(_,name)=>item(name)}});
const layer=item("svg");
const timeScale={height:()=>22,timeToCoordinate:t=>t};
const chart={timeScale:()=>timeScale,priceScale:()=>({width:()=>40})};
const prices={priceToCoordinate:p=>160-p*10};
const zone={kind:"FVG",dir:"UP",from:40,to:140,low:7,high:9};
const bos={kind:"BOS",from:65,to:140,level:10};
const choch={kind:"CHoCH",from:105,to:140,level:8};
window.ICTGeometry.draw(layer,chart,prices,[zone,bos,choch]);
assert.equal(layer.children.filter(x=>x.tag==="rect").length,1);
assert.deepEqual(layer.children.filter(x=>x.tag==="line").map(x=>x.attrs["data-tool"]),["BOS","CHoCH"]);
assert.equal(layer.children.find(x=>x.tag==="rect").attrs.height,"20");
assert.equal(layer.children.find(x=>x.attrs["data-tool"]==="BOS").attrs.x1,"63");
assert.equal(layer.children.find(x=>x.attrs["data-tool"]==="CHoCH").attrs["stroke-dasharray"],"5 3");
window.ICTGeometry.draw(layer,chart,prices,[bos,choch]);
assert.equal(layer.children.filter(x=>x.tag==="rect").length,0);
assert.equal(layer.children.filter(x=>x.tag==="line").length,2);
assert(!layer.children.some(x=>["circle","polygon","path"].includes(x.tag)));
window.ICTGeometry.draw(layer,chart,prices,[{...bos,from:138,to:138,replayReference:true},choch]);
const first=layer.children.find(x=>x.attrs["data-tool"]==="BOS");
assert.equal(first.attrs.x1,"136");
assert.equal(first.attrs.x2,"300");
assert(layer.children.some(x=>x.tag==="text"&&x.textContent==="BOS"));
window.ICTGeometry.draw(layer,chart,prices,[{...bos,level:100,replayReference:true}]);
assert.equal(layer.children.length,0);
console.log("FVG one price-area rectangle; BOS and CHoCH horizontal lines; no arrows.");
