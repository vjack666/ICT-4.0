const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const refs={};
function item(){return {children:[],value:"all",handlers:{},textContent:"",
 replaceChildren(...x){this.children=x;},append(...x){this.children.push(...x);},
 addEventListener(key,fn){this.handlers[key]=fn;}};}
const file=fs.readFileSync('10_LABORATORIO/Backtesting/Site/index.html','utf8');
const js=file.match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInNewContext(js,{document:{getElementById:id=>refs[id]??=item(),createElement:item}});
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
assert.equal(refs.results.children[0].children[1].textContent,1);
console.log("Backtest Site: default, filters, real JSON import and invalid-file fallback passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
