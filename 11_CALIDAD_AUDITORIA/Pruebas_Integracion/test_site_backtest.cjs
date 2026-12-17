const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const refs={};
function item(){return {children:[],value:"all",handlers:{},textContent:"",
 replaceChildren(...x){this.children=x;},append(...x){this.children.push(...x);},
 addEventListener(key,fn){this.handlers[key]=fn;}};}
const file=fs.readFileSync('10_LABORATORIO/Backtesting/Site/index.html','utf8');
const js=file.match(/<script>([\s\S]*?)<\/script>/)[1];
let progress={"schema":"ict4.backtest.progress/1","updated_at":new Date().toISOString(),"stage":"verificando","symbol":"USDJPY","frame":"H1","done":2,"total":4,"candles":18650};
let refresh;
const window={showDirectoryPicker:async()=>({getFileHandle:async name=>({
 getFile:async()=>({size:200,text:async()=>JSON.stringify(progress)})
})})};
vm.runInNewContext(js,{document:{getElementById:id=>refs[id]??=item(),createElement:item},window,
  setInterval:fn=>{refresh=fn;return 1;},clearInterval:()=>{}});

(async()=>{
assert.match(refs.summary.textContent,/400 velas cerradas.*392 cortes/);
assert.equal(refs.results.children.length,4);
refs.frame.value='H1';refs.tool.value='CHOCH';refs.tool.handlers.change();
assert.deepEqual(refs.results.children[0].children.map(x=>x.textContent),['H1',1]);
refs.restart.handlers.click();
assert.match(refs.position.textContent,/Vela 0 de 100/);
assert.equal(refs.results.children[0].children[1].textContent,0);
for(let i=0;i<100;i++)refs.step.handlers.click();
assert.match(refs.position.textContent,/Vela 100 de 100/);
assert.equal(refs.results.children[0].children[1].textContent,1);
const file=process.argv[2];
const receipt=fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'');
await refs.report.handlers.change({currentTarget:{files:[{size:receipt.length,text:async()=>receipt}]}});
assert.match(refs['import-status'].textContent,/No se subió/);
await refs.report.handlers.change({currentTarget:{files:[{size:14,text:async()=>'{"bad":true}'}]}});
assert.match(refs['import-status'].textContent,/vista anterior/);
assert.equal(refs.results.children[0].children[1].textContent,JSON.parse(receipt).frames.H1.CHOCH);
assert.equal(refs['cohort-results'].children.length,4);
assert.match(refs['cohort-summary'].textContent,/296[,. ]?040/);
refs['cohort-pair'].value='USDJPY';
refs['cohort-pair'].handlers.change();
assert.match(refs['cohort-summary'].textContent,/USDJPY/);
await refs['connect-progress'].handlers.click();
assert.match(refs['live-status'].textContent,/USDJPY.*H1/);
assert.equal(refs['live-progress'].value,2);
progress={...progress,stage:"terminado",frame:null,done:4};
await refresh();
assert.match(refs['live-status'].textContent,/terminada/);
assert.equal(refs['live-progress'].value,4);
progress={...progress,stage:'verificando',frame:'M15',total:12,done:10};
await refresh();
assert.equal(refs['live-progress'].max,12);
assert.match(refs['live-detail'].textContent,/10 de 12 secciones/);
console.log("Backtest Site: three-pair cohort, file-link progress, replay, and report import passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
