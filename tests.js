// node tests.js : checks the scoring maths, Python/JS parity, draws and explanations
const fs=require('fs'),el={};global.window=global;global.document={querySelector:s=>el[s]??={value:'',style:{},checked:false},addEventListener(){}};
const src=['data.js','data2.js','app.js','engine.js'].map(f=>fs.readFileSync(__dirname+'/'+f,'utf8')).join('\n;');
eval(src+`;let fail=0;const ok=(c,m)=>{if(!c){fail++;console.log('FAIL',m)}};
for(const [a,b,bo,to,v] of E.checks)ok(Math.abs(mk(a,b,bo,to)-v)<1e-9,'python parity '+[a,b,bo]);
for(const bo of [3,5]){ok(Math.abs(mk(.62,.62,bo)-.5)<1e-9,'equal players');for(const [a,b] of [[.68,.6],[.57,.66]]){const p=mk(a,b,bo);ok(Math.abs(p+mk(b,a,bo)-1)<1e-9,'symmetry');const m=monte({pa:a,pb:b,p},bo,100000);ok(Math.abs(m.win-p)<.006,'simulation '+p+' '+m.win)}}
for(g of ['M','W']){for(di=0;di<E[g].draws.length;di++){const D=E[g].draws[di],t=reach(D).rounds[6];ok(new Set(D.slots).size==128,'draw '+D.name);ok(Math.abs(t.reduce((s,x)=>s+x,0)-1)<1e-6,'title sum');const rank=[...t].sort((a,b)=>b-a).indexOf(t[D.slots.indexOf(D.champ)])+1;console.log(g,D.name,D.champ,'#'+rank,pct(t[D.slots.indexOf(D.champ)]))}
di=0;A=B=null;tabs.Forecast();const r=predict(E[g].players[A],E[g].players[B],sf,bo,g);ok(Math.abs(Object.values(r.why).reduce((s,x)=>s+x,0)-r.z)<1e-9,'explanation adds up');for(const n in tabs){const h=tabs[n]($('#a').value,$('#b').value);ok(!/NaN|undefined/.test(h),n)}}
console.log(fail?fail+' failed':'all checks passed');process.exitCode=fail?1:0`)
