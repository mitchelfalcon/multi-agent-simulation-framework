// Pruebas de lógica con un DOM mínimo y reloj controlado.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../docs/index.html','utf8');
const nodes={}, timers=new Map();
let counter=0,ready;
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)){
 const flags=new Set();
 nodes[id]={value:'42',classList:{toggle:(k,v)=>v?flags.add(k):flags.delete(k),add:k=>flags.add(k),remove:k=>flags.delete(k),contains:k=>flags.has(k)},
 parentNode:{querySelectorAll:()=>[]},checkValidity:()=>true,setAttribute(){},scrollIntoView(){}};
}
const ctx=vm.createContext({document:{getElementById:id=>nodes[id],addEventListener(){}},
 window:{addEventListener:(name,fn)=>{ready=fn}},
 setInterval(fn,ms){timers.set(++counter,{fn,ms});return counter},clearInterval(id){timers.delete(id)}});
const run=s=>vm.runInContext(s,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
ready();
for(const [,name] of html.matchAll(/on(?:click|input|change)="(\w+)\(/g))assert.equal(run('typeof '+name),'function',name);
for(let n=1;n<=3;n++){
 run('switchTab('+n+')');
 assert(!nodes['panel-'+n].classList.contains('hidden'));
}
run('selectEngineeringLevel(2)');
nodes['calc-tasks-slider'].value='600';nodes['calc-local-slider'].value='85';
run('recalculateCostsAndResources()');
assert.match(nodes['calc-cost-output'].textContent,/17.*36/);
run("selectMcPath('vps'); runMonteCarloSimulation(2000)");
const result=run('lastRun');
assert.equal(result.success+result.adjust+result.extra,2000);
console.log(result);
run("switchTab(1); toggleDeadlockDemo(); toggleDeadlockDemo(); cyclePhilosopherSpeed()");
for(let i=0;i<12;i++) for(const timer of timers.values())timer.fn();
for(const [key,status] of [['safe','COMPLETED'],['blocked','REJECTED'],['approval','REJECTED'],['approval','COMPLETED']]){
 run("launch('"+key+"')");
 for(let i=0;i<5;i++)for(const timer of timers.values())if(timer.ms===950)timer.fn();
 if(key==='approval'){
   assert.equal(JSON.parse(nodes['step-json'].textContent).status,'AWAITING_APPROVAL');
   run('resolveGatekeeperPause('+(status==='COMPLETED')+')');
 }
 assert.equal(JSON.parse(nodes['step-json'].textContent).status,status);
}
console.log('OK · pestañas, reloj, calculadora, Monte Carlo y decisiones');
for (const row of JSON.parse(fs.readFileSync(__dirname+'/../ejemplos/base.json')).montecarlo){
 const actual=run("sample('"+row.key+"',2000,42)");
 assert.deepEqual(JSON.parse(JSON.stringify(actual)),row);
}
run('toggleGlobalSimulation(); restartGlobalSimulation(); stepGlobalScene(); selectPhilosopherTurn(2); stepPhilosopherManual(); togglePhilosopherMotion(); selectEngineeringLevel("all"); resetJourneyStep()');
run("switchTab(0)");
for(const n of [500,2000,10000,100000,1000000]){
 for(let i=0;i<3;i++){
  run('dashboard('+i+','+n+')');
  assert(!/NaN|undefined/.test(nodes.charts.innerHTML));
  assert.match(nodes.charts.innerHTML,/Convergencia/);
 }
}
assert.match(nodes.kpis.innerHTML,/91.0230%/);
assert.match(nodes.costChart.innerHTML,/17–36 USD/);
run("openCalc()");
assert.match(nodes['calc-cost-output'].textContent,/17.*36/);
ctx.file={files:[{size:1000,text:async()=>fs.readFileSync(__dirname+'/../ejemplos/informe_demo.json','utf8')}]};
run("readEvidence(file)").then(()=>{
 assert.match(nodes.evidence.textContent,/JSON_INVALIDO/);
 assert.match(nodes.evidence.textContent,/4\/4/);
 console.log('OK · ALRO, 15 combinaciones y visor JSON');
});
