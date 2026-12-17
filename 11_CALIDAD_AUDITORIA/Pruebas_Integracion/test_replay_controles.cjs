const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const files="10_LABORATORIO/Backtesting/Site/";
const html=fs.readFileSync(files+"index.html","utf8");
assert.equal((html.match(/id="film-play"/g)||[]).length,1);
assert.equal((html.match(/id="film-speed"/g)||[]).length,1);
assert(!html.includes('id="film-scrub"'));
const nodes={};
function element(id){
 const n={id, handlers:{}, dataset:{},style:{},children:[], value:id==="film-speed"?"900":"",clientHeight:400,
  classList:{toggle(){}}, setAttribute(){}, focus(){}, replaceChildren(...x){this.options=x;},
  checkValidity(){return true;}, addEventListener(e,h){this.handlers[e]=h;} };
 return n;
}
const get=id=>nodes[id]??=element(id);
const overlay={replaceChildren(){}};
let drawn=[], click, hover, playTimer=null;
const prices={setData(x){drawn=x;},applyOptions(){},priceToCoordinate(){return 80;}};
const range={setVisibleLogicalRange(){},getVisibleLogicalRange(){return {from:0,to:79};},
 height(){return 20;},subscribeVisibleLogicalRangeChange(){},timeToCoordinate(){return 120;}};
const chart={timeScale:()=>range,addSeries:()=>prices,subscribeClick(fn){click=fn;},subscribeCrosshairMove(fn){hover=fn;}};
const window={LightweightCharts:{createChart:()=>chart},ICTGeometry:{mount:()=>overlay,draw(){}}};
const sandbox={window,document:{getElementById:get},ResizeObserver:class{observe(){}},Option:class{constructor(t,v){this.value=v;}},
 requestAnimationFrame:f=>f(),setInterval:(f,ms)=>{playTimer={f,ms};return 1;},clearInterval:()=>{playTimer=null;}};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(files+"pelicula-demo.js","utf8"),sandbox);
vm.runInContext(fs.readFileSync(files+"pelicula.js","utf8"),sandbox);
const press=id=>get(id).handlers.click();
const demo=window.ict4Demo.frames.M15.bars;
assert.equal(drawn.length,1);
press("film-pick"); assert.equal(get("film-mode").dataset.mode,"preview");assert.equal(drawn.length,29);
hover({point:{x:120},time:demo[14].time}); assert.equal(get("film-pick-line").hidden,false);
click({time:demo[14].time});assert.equal(drawn.length,15);assert.equal(get("film-pick-line").hidden,true);
press("film-play");playTimer.f();assert.equal(drawn.length,16);
press("film-speed");assert.equal(playTimer.ms,450);
press("film-speed");assert.equal(playTimer.ms,225);
press("film-speed");assert.equal(playTimer.ms,900);
assert.equal(get("film-speed").textContent,"Velocidad: 1×");
assert(!Object.hasOwn(nodes,"film-scrub"));
press("film-restart");assert.equal(drawn.length,15);assert.equal(playTimer,null);
press("film-pick");get("film-chart").handlers.keydown({target:get("film-chart"),key:"Escape",preventDefault(){}});
assert.equal(drawn.length,15);
const b=(s,count)=>Array.from({length:count},(_,i)=>({time:demo[0].time+i*s,open:100,high:101,low:99,close:100}));
const long={schema:"ict4.movie/1",source:"FOREXCLUB_DEMO_LOCAL",history:"FULL",symbol:"EURUSD",
 frames:{D1:{bars:b(86400,3),events:[]},M15:{bars:b(900,300),events:[]}}};
(async()=>{
 await get("film-file").handlers.change({currentTarget:{files:[{size:456,text:async()=>JSON.stringify(long)}]}});
 const start=demo[0].time;
 get("film-frame").value="M15";get("film-frame").handlers.change();
 assert.equal(drawn.at(-1).time+900,start+86400);
 press("film-next");const cutoff=drawn.at(-1).time+900;
 get("film-frame").value="D1";get("film-frame").handlers.change();
 assert.equal(drawn.length,1);
 get("film-frame").value="M15";get("film-frame").handlers.change();
 assert.equal(drawn.at(-1).time+900,cutoff);
 press("film-pick");click({time:long.frames.M15.bars[3].time});
 get("film-frame").value="D1";get("film-frame").handlers.change();
 assert.equal(drawn.length,0);assert.match(get("film-tick").textContent,/No hay una vela cerrada/);
 console.log("Replay: click, hiding future, restart, live speed, anchor and closed-frame cutoff verified.");
})().catch(e=>{console.error(e);process.exitCode=1;});
