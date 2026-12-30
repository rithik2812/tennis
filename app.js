const D=window.DATA,P=D.players,M=D.model,$=s=>document.querySelector(s);
const L={spw:'Serve points won',rpw:'Return points won',first_in:'1st serve in',first_won:'1st serve won',second_won:'2nd serve won',bp_saved:'Break pts saved',bp_conv:'Break pts converted',short:'Rallies 1–3',mid:'Rallies 4–8',long:'Rallies 9+',ret1:'Return v 1st',ret2:'Return v 2nd',ace:'Aces',df:'Double faults',r_Wide:'Return v wide',r_Body:'Return v body',r_T:'Return v T'};
const names=Object.keys(P).sort(),pct=v=>v==null?'–':(v*100).toFixed(1)+'%';
// shrink small samples toward the tour average
const RAW=JSON.parse(JSON.stringify(D.tour)),na=k=>RAW[surf][k]==null;
for(const s in D.tour)for(const k in D.tour[s])D.tour[s][k]??=D.tour.All[k];
let surf='All',T=D.tour.All,metric=0;
const adj=(r,t,k=60)=>r[0]==null?t:(r[0]*r[1]+t*k)/(r[1]+k);
const val=(n,k)=>{const base=adj(P[n].s.All[k],D.tour.All[k]);return surf=='All'?base:adj(P[n].s[surf][k],base+T[k]-D.tour.All[k])};
const card=(h,body,w='')=>`<section class="${w}"><h2>${h}</h2>${body}</section>`;
const bar=(label,v,ref,max=1)=>`<div class="bar"><span>${label}</span><span class="tr"><i style="width:${Math.min(100,v/max*100)}%"></i>${ref!=null?`<b style="left:${ref/max*100}%" title="tour ${pct(ref)}"></b>`:''}</span><span>${pct(v)}</span></div>`;
const rank=(n,k)=>Math.round(100*names.filter(x=>val(x,k)<val(n,k)).length/names.length);
function radar(a,b){const K=['first_in','first_won','second_won','bp_saved','rpw','bp_conv','long','short'].filter(k=>!na(k)),pt=(i,r)=>{const t=i/K.length*2*Math.PI-Math.PI/2;return[200+r*Math.cos(t),160+r*Math.sin(t)]};
const poly=(n,c)=>`<polygon points="${K.map((k,i)=>pt(i,20+rank(n,k)*1.05)).join(' ')}" fill="${c}" fill-opacity=".25" stroke="${c}" stroke-width="2"/>`;
return `<svg viewBox="0 0 400 320" role="img" aria-label="Percentile comparison">${[50,87,125].map(r=>`<circle cx="200" cy="160" r="${r}" fill="none" stroke="var(--line)"/>`).join('')}${poly(b,'var(--bad)')}${poly(a,'var(--court)')}${K.map((k,i)=>{const[x,y]=pt(i,142);return `<text x="${x}" y="${y}" font-size="11" text-anchor="middle" fill="var(--ink)">${L[k]}</text>`}).join('')}</svg><small>Percentile among ${names.length} players. <span style="color:var(--court)">■ ${a}</span> <span class="bad">■ ${b}</span></small>`}
// exact tennis scoring from point-win probabilities
const hold=p=>{const q=1-p;return p**4*(1+4*q+10*q*q)+20*p**3*q**3*p*p/(p*p+q*q)};
function tbP(a,b,to){const m={},f=(x,y)=>{if(x>=to&&x-y>=2)return 1;if(y>=to&&y-x>=2)return 0;if(x==y&&x>=to-1){const w=a*(1-b);return w/(w+(1-a)*b)}const p=((x+y+1)>>1)%2==0?a:1-b;return m[x+','+y]??=p*f(x+1,y)+(1-p)*f(x,y+1)};return f(0,0)}
function setP(a,b,to=7){const h=hold(a),r=1-hold(b),m={},f=(x,y)=>{if(x>=6&&x-y>=2||x==7)return 1;if(y>=6&&y-x>=2||y==7)return 0;if(x==6&&y==6)return tbP(a,b,to);const g=(x+y)%2?r:h;return m[x+','+y]??=g*f(x+1,y)+(1-g)*f(x,y+1)};return f(0,0)}
// exact match probability; deciding set uses a tiebreak to `to` points
function mk(a,b,bo,to=10){const s=setP(a,b),d=setP(a,b,to);return bo==3?s*s+2*s*(1-s)*d:s**3*(1+3*(1-s))+6*s*s*(1-s)**2*d}
function sim(a,b,d=0,e=0,best=3){const c=x=>Math.min(.9,Math.max(.35,x));const pa=c(T.spw+(val(a,'spw')-T.spw)-(val(b,'rpw')-T.rpw)+d),pb=c(T.spw+(val(b,'spw')-T.spw)-(val(a,'rpw')-T.rpw)-e);const p=Math.min(.999,Math.max(.001,mk(pa,pb,best))),k=M.scale;return{pa,pb,win:p**k/(p**k+(1-p)**k)}}
function bestServe(n,side,num){const o=P[n].serve[side+num],base=val(n,num==1?'first_won':'second_won');return Object.entries(o).filter(([,r])=>r[1]>=20).map(([k,r])=>({k,v:adj(r,base),n:r[1]})).sort((x,y)=>y.v-x.v)}
function plan(a,b){const out=[];
['deuce','ad'].forEach(s=>{const x=bestServe(a,s,1)[0];if(x)out.push(`On the ${s} side, lean on your <b>${x.k}</b> first serve: ${pct(x.v)} of points won.`)});
const edge=['short','mid','long'].map(k=>[k,val(a,k)-val(b,k)]).sort((x,y)=>y[1]-x[1]);
out.push(`Steer toward <b>${L[edge[0][0]].toLowerCase()}</b>, your best length against this opponent; be wary of <b>${L[edge[2][0]].toLowerCase()}</b>.`);
out.push(val(b,'second_won')<T.second_won?`Step in on their second serve. They win only ${pct(val(b,'second_won'))} behind it (tour ${pct(T.second_won)}).`:`Their second serve is strong (${pct(val(b,'second_won'))}). Get the return deep before attacking.`);
if(!na('bp_saved'))out.push(val(b,'bp_saved')<T.bp_saved?'They are below average saving break points, so go after those chances.':'They save break points well. Don’t over-hit on them.');return `<ul>${out.map(x=>`<li>${x}</li>`).join('')}</ul>`}
let side='deuce',num=1,who='a';
function court(n){const o=P[n].serve[side+num],X={Wide:side=='deuce'?70:330,Body:side=='deuce'?130:270,T:200},tot=Object.values(o).reduce((s,r)=>s+r[1],0)||1,x0=side=='deuce'?40:200;
return `<svg viewBox="0 0 400 270" role="img" aria-label="Serve placement"><rect width="400" height="270" rx="6" fill="#17628f"/><g stroke="#fff" stroke-width="2" fill="none"><path d="M40 30H360V250H40zM40 190H360M200 30V190"/><path d="M10 30H390" stroke-width="5"/></g><rect x="${x0}" y="30" width="160" height="160" fill="#d7f23a" opacity=".12"/>${Object.entries(o).map(([k,r])=>`<circle cx="${X[k]}" cy="110" r="${12+32*r[1]/tot}" fill="#d7f23a"/><g text-anchor="middle" fill="#10283a" font-weight="700"><text x="${X[k]}" y="115">${r[1]?Math.round(r[0]*100)+'%':'–'}</text></g><text x="${X[k]}" y="215" text-anchor="middle" fill="#fff">${k} · used ${Math.round(100*r[1]/tot)}%</text>`).join('')}</svg>`}
const tog=(attr,v,label,on)=>`<button data-${attr}="${v}" aria-pressed="${on}">${label}</button>`;
function h2h(a,b){return Object.keys(L).filter(k=>!na(k)).map(k=>{const x=val(a,k),y=val(b,k),max=Math.max(x,y)*1.08;return `<div class="h2h"><b class="${x>=y?'good':''}">${Math.round(x*100)}%</b><span class="tr"><i style="width:${x/max*100}%"></i></span><span>${L[k]}</span><span class="tr b"><i style="width:${y/max*100}%"></i></span><b class="${y>x?'good':''}">${Math.round(y*100)}%</b></div>`}).join('')}
const MET=['Serve points won','Return points won','2nd serve won','Ace rate'];
function trend(a,b){const ys=[...new Set([a,b].flatMap(n=>Object.keys(P[n].trend)))].sort();const get=(n,y)=>{const r=P[n].trend[y]?.[metric];return r&&r[1]>=30?r:null};
const all=[a,b].flatMap(n=>ys.map(y=>get(n,y)?.[0])).filter(v=>v!=null);if(!all.length)return '<p>Not enough points for a yearly view.</p>';
const lo=Math.min(...all)*.95,hi=Math.max(...all)*1.05,X=i=>50+i*(520/Math.max(1,ys.length-1)),Y=v=>200-(v-lo)/(hi-lo)*180;
const line=(n,c)=>{const pts=ys.map((y,i)=>[X(i),get(n,y),y]).filter(p=>p[1]);return `<polyline fill="none" stroke="${c}" stroke-width="3" points="${pts.map(p=>p[0]+','+Y(p[1][0])).join(' ')}"/>`+pts.map(p=>`<circle cx="${p[0]}" cy="${Y(p[1][0])}" r="6" fill="${c}" tabindex="0" data-tip="${n}, ${p[2]}: ${pct(p[1][0])} (${p[1][1]} points)"/>`).join('')};
return `<svg viewBox="0 0 600 230">${[lo,(lo+hi)/2,hi].map(v=>`<line x1="45" x2="580" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="0" y="${Y(v)+4}" font-size="11" fill="var(--mute)">${pct(v)}</text>`).join('')}${ys.map((y,i)=>`<text x="${X(i)}" y="222" text-anchor="middle" font-size="12" fill="var(--mute)">${y}</text>`).join('')}${line(b,'var(--bad)')}${line(a,'var(--court)')}</svg><p id="tip" class="mute">Hover or tap a dot for details. All surfaces.</p>`}
function detail(a,b){const K=['ace','df','ret1','ret2','r_Wide','r_Body','r_T'];return `<table><tr><th></th><th>${a}</th><th>${b}</th><th>Tour</th></tr>${K.map(k=>`<tr><td>${L[k]}</td><td>${pct(val(a,k))}</td><td>${pct(val(b,k))}</td><td>${pct(T[k])}</td></tr>`).join('')}${[['speed','1st serve km/h'],['speed2','2nd serve km/h']].map(([k,l])=>`<tr><td>${l}</td><td>${P[a].s[surf][k][0]??'–'}</td><td>${P[b].s[surf][k][0]??'–'}</td><td>${Math.round(T[k]??0)||'–'}</td></tr>`).join('')}</table>`}
function explain(a,b){const w=Object.values(M.weights),row=(s,r)=>{const x=val(s,'spw')-D.tour.All.spw,y=val(r,'rpw')-D.tour.All.rpw;return [w[0]*x,w[1]*y]};const [s,r]=row(a,b);return `<p>Effect on ${a}'s serve points against ${b}, in log-odds:</p>`+[[`${a}'s serve`,s],[`${b}'s return`,r]].map(([l,v])=>`<div class="bar"><span>${l}</span><span class="tr"><i style="width:${Math.min(100,Math.abs(v)*250)}%;background:var(--${v<0?'bad':'good'})"></i></span><b>${v>=0?'+':''}${v.toFixed(2)}</b></div>`).join('')+'<small>Green helps the server, red hurts. 0.04 is about one point in 100.</small>'}
const table=(head,rows)=>`<table><tr>${head.map(h=>`<th>${h}</th>`).join('')}</tr>${rows.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</table>`;
let tour='M',draw8=null;
const power=n=>val(n,'spw')+val(n,'rpw');
const pool=()=>names.filter(n=>P[n].g==tour).sort((a,b)=>power(b)-power(a));
function seeds(){const top=pool().filter(n=>P[n].m>=25&&(P[n].trend[D.years[1]]||P[n].trend[D.years[1]-1])).slice(0,8);return [0,7,3,4,1,6,2,5].map(i=>top[i])}
// exact probability of each player surviving every round
function title(d){let p=d.map(()=>1);for(let size=2;size<=d.length;size*=2)p=d.map((a,i)=>{const s=Math.floor(i/size)*size,h=size/2,o=i<s+h?s+h:s;let w=0;for(let k=o;k<o+h;k++)w+=p[k]*sim(a,d[k],0,0,tour=='M'?5:3).win;return p[i]*w});return d.map((n,i)=>[n,p[i]]).sort((a,b)=>b[1]-a[1])}
function predictor(){draw8??=seeds();const r=title(draw8),list=pool();
const step=(i,h)=>`<div class="step" style="--h:${h}px"><div class="pl">${r[i][0]}</div><div class="n">${pct(r[i][1])}</div><div class="block">${i+1}</div></div>`;
return card(`Who wins the title? ${surf=='All'?'All surfaces':surf}`,`<div class="tools">${tog('g','M','Men',tour=='M')}${tog('g','W','Women',tour=='W')}</div><div class="podium">${step(1,90)}${step(0,130)}${step(2,60)}</div>`,'podwrap')
+card('Full field',r.map(([n,p])=>`<div class="bar"><span>${n}</span><span class="tr"><i style="width:${p/r[0][1]*100}%"></i></span><b>${pct(p)}</b></div>`).join(''),'c7')
+card('Edit the draw',draw8.map((n,i)=>`${i%2?'':'<p class="mute">Quarter-final '+(i/2+1)+'</p>'}<select data-i="${i}" aria-label="Draw slot ${i+1}">${list.map(x=>`<option${x==n?' selected':''}>${x}</option>`).join('')}</select> `).join('')+'<p class="mute">Simulated from career Grand Slam point data, not a live draw.</p>','c5')}
const tabs={'Predict':()=>predictor(),
'Match prep':(a,b)=>{const n=who=='a'?a:b,o=P[n].serve[side+num];
return ['spw','rpw','bp_saved','bp_conv'].map(k=>{if(na(k))return `<section class="c3"><small>${L[k]}</small><div class="n">n/a</div><small>not recorded on ${surf}</small></section>`;const d=(val(a,k)-T[k])*100;return `<section class="c3"><small>${L[k]}</small><div class="n">${pct(val(a,k))}</div><small class="${d>=0?'good':'bad'}">${d>=0?'+':''}${d.toFixed(1)} vs tour</small></section>`}).join('')
+card('Your game plan',plan(a,b).replace(/ul>/g,'ol>'),'c7')
+card('Serve map',`<div class="tools">${tog('w','a','You',who=='a')}${tog('w','b','Opponent',who=='b')}${tog('s','deuce','Deuce',side=='deuce')}${tog('s','ad','Ad',side=='ad')}${tog('n',1,'1st',num==1)}${tog('n',2,'2nd',num==2)}</div>${court(n)}<small>${n}: points won by target. Bigger circle, used more. ${Object.values(o).reduce((s,r)=>s+r[1],0)} tagged serves.</small>`,'c5')
+card('Season by season',`<div class="tools">${MET.map((m,i)=>tog('m',i,m,i==metric)).join('')}</div>${trend(a,b)}`,'c7')+card('Why the model says so',explain(a,b),'c5')+card('Serve and return detail',detail(a,b))+card('Head to head',h2h(a,b),'c7')+card('Player shape',radar(a,b),'c5')
+card('What should you practise?',`<p>Change in point-model win chance: <b class="n" id="wp"></b></p><p id="det" class="mute"></p><label>Serve points won: <output id="o1">0</output> per 100<input type="range" id="d" min="-6" max="6" value="0"></label><label>Return points won: <output id="o2">0</output> per 100<input type="range" id="e" min="-6" max="6" value="0"></label><label><input type="checkbox" id="five"> Best of five</label>`,'c7')
+card('How to read this','<p>These are career Grand Slam rates, not date-aware. For win odds, use Forecast.</p><p class="mute">Points are treated as independent. Use it to prepare, not to bet.</p>','c5')},
'Model':()=>card('What drives the point model',Object.entries(M.importance).sort((a,b)=>b[1]-a[1]).map(([k,v])=>bar(k,Math.max(0,v),null,.15).replace(/[\d.]+%<\/span><\/div>$/,v.toFixed(3)+'</span></div>')).join('')+'<small>Drop in AUC when that input is shuffled.</small>','c5')
+card('Point models compared',table(['Model','AUC','Log loss','Brier'],Object.entries(M.compare).map(([n,r])=>[n,...r]))+`<small>Trained on ${M.train.toLocaleString()} points to 2022, tested on ${M.test.toLocaleString()} later ones. Inputs include whether it is a first or second serve.</small>`)};
let tab='Predict';
function draw(){T=D.tour[surf];const a=$('#a').value,b=$('#b').value;
$('nav').innerHTML=Object.keys(tabs).map(t=>`<button role="tab" aria-selected="${t==tab}" data-t="${t}">${t}</button>`).join('');$('#surf').innerHTML=['All','Hard','Clay','Grass'].map(s=>tog('f',s,s,s==surf)).join('');$('#match').hidden=tab!='Match prep';$('main').innerHTML=tabs[tab](a,b);if(tab=='Match prep')run()}
function run(){const a=$('#a').value,b=$('#b').value,d=+$('#d').value,e=+$('#e').value,r=sim(a,b,d/100,e/100,$('#five').checked?5:3);$('#o1').value=d;$('#o2').value=e;const delta=(r.win-sim(a,b,0,0,$('#five').checked?5:3).win)*100;$('#wp').textContent=(delta>=0?'+':'')+delta.toFixed(1)+' pts';$('#det').textContent=`${a} wins ${pct(r.pa)} of serve points, ${b} ${pct(r.pb)}.`}
document.addEventListener('click',e=>{const t=e.target.closest('button');if(!t)return;const x=t.dataset;if(t.id=='swap'){const a=$('#a'),b=$('#b');[a.value,b.value]=[b.value,a.value]}if(x.t)tab=x.t;if(x.w)who=x.w;if(x.s)side=x.s;if(x.n)num=+x.n;if(x.f){surf=x.f;draw8=null}if(x.g){tour=x.g;draw8=null}if(x.m)metric=+x.m;draw()});
document.addEventListener('input',e=>{if(['d','e','five'].includes(e.target.id))run()});
['a','b'].forEach((id,i)=>{const s=$('#'+id);s.innerHTML=['M','W'].map(g=>`<optgroup label="${g=='M'?'Men':'Women'}">${names.filter(n=>P[n].g==g).map(n=>`<option>${n}</option>`).join('')}</optgroup>`).join('');const want=['Carlos Alcaraz','Jannik Sinner'][i];s.value=P[want]?want:names[i];s.onchange=draw});
$('#sub').textContent=`Career statistics from ${D.points.toLocaleString()} Grand Slam points, ${D.years[0]}–${D.years[1]}.`;
draw();
['mouseover','focusin','click'].forEach(t=>document.addEventListener(t,e=>{const v=e.target.dataset?.tip;if(v&&$('#tip'))$('#tip').textContent=v}));
document.addEventListener('change',e=>{const i=e.target.dataset?.i;if(i==null)return;const v=e.target.value,k=draw8.indexOf(v);if(k>=0)draw8[k]=draw8[i];draw8[i]=v;draw()});
