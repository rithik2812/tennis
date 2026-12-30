"""Leakage-free match engine: every feature uses only matches played earlier. Writes data2.js."""
import heapq, json, math, random, collections as C, datetime as dt, numpy as np, pandas as pd
from functools import lru_cache
from sklearn.linear_model import LogisticRegression as LR
from sklearn.ensemble import HistGradientBoostingClassifier as GB
ORDER={'R128':1,'R64':2,'R32':3,'R16':4,'QF':5,'SF':6,'F':7}; SF=['Hard','Clay','Grass']
L=math.log; logit=lambda p:L(min(.999,max(.001,p))/(1-min(.999,max(.001,p))))
def hold(p):
    q=1-p; return p**4*(1+4*q+10*q*q)+20*p**3*q**3*p*p/(p*p+q*q)
@lru_cache(None)
def tbp(a,b,to):
    @lru_cache(None)
    def f(x,y):
        if x>=to and x-y>=2: return 1
        if y>=to and y-x>=2: return 0
        if x==y and x>=to-1: return a*(1-b)/(a*(1-b)+(1-a)*b)
        p=a if ((x+y+1)//2)%2==0 else 1-b
        return p*f(x+1,y)+(1-p)*f(x,y+1)
    return f(0,0)
@lru_cache(None)
def setp(a,b,to=7):
    h,r=hold(a),1-hold(b)
    @lru_cache(None)
    def f(x,y):
        if (x>=6 and x-y>=2) or x==7: return 1
        if (y>=6 and y-x>=2) or y==7: return 0
        if x==6 and y==6: return tbp(a,b,to)
        g=r if (x+y)%2 else h
        return g*f(x+1,y)+(1-g)*f(x,y+1)
    return f(0,0)
def markov(a,b,bo,to=7):
    s,d=setp(a,b),setp(a,b,to); n=(bo+1)//2
    return sum(math.comb(n-1+l,l)*s**n*(1-s)**l for l in range(n-1))+math.comb(2*n-2,n-1)*(s*(1-s))**(n-1)*d
out={}
for tour,key,avg in [('atp','M',.63),('wta','W',.565)]:
    d=pd.concat([pd.read_csv(f'raw/{tour}/{tour}_matches_{y}.csv',low_memory=False) for y in range(2000,2027)])
    d['ro']=d['round'].map(ORDER).fillna(0); d=d.sort_values(['tourney_date','tourney_id','ro','match_num'])
    elo=C.defaultdict(lambda:1500.); se=C.defaultdict(lambda:1500.); n=C.Counter(); pts={}; last={}
    sr=C.defaultdict(C.deque); form=C.defaultdict(lambda:C.deque(maxlen=10))
    def state(p,day):
        q=sr[p]
        while q and day-q[0][0]>365: q.popleft()
        a,b,c,e=(sum(x[i] for x in q) for i in (1,2,3,4))
        f=form[p]
        return [elo[p]]+[se[p,s] if (p,s) in se else elo[p] for s in SF]+[L(pts.get(p,0)+50),(a+300*avg)/(b+300),(c+300*(1-avg))/(e+300),(sum(f)+2)/(len(f)+4)]
    def feats(x,y,s,bo,to):
        i=1+SF.index(s) if s in SF else 0
        de,ds=x[0]-y[0],x[i]-y[i]
        f=[de/400,ds/400,x[4]-y[4],(x[5]-y[5])*10,(x[6]-y[6])*10,x[7]-y[7]]
        pa=min(.85,max(.4,avg+(x[5]-avg)-(y[6]-(1-avg)))); pb=min(.85,max(.4,avg+(y[5]-avg)-(x[6]-(1-avg))))
        return f,L(10)/400*(de+ds)/2,L(10)/400*de,logit(markov(round(pa,3),round(pb,3),bo,to))
    rows=[]; draws={}; pending=[]; seq=0
    for r in d.itertuples():
        w,l=r.winner_name,r.loser_name; s=r.surface; bo=5 if r.best_of==5 else 3
        day=dt.datetime.strptime(str(r.tourney_date),'%Y%m%d').toordinal()
        while pending and pending[0][0]<=day: heapq.heappop(pending)[2]()
        for p,v in ((w,r.winner_rank_points),(l,r.loser_rank_points)):
            if v==v: pts[p]=v
        if r.tourney_level=='G' and r.ro>0 and r.tourney_date>=20230101:
            t=r.tourney_id
            if t not in draws: draws[t]=dict(name=f'{r.tourney_name} {str(r.tourney_date)[:4]}',date=int(r.tourney_date),surf=s,bo=bo,m={},st={})
            D=draws[t]; D['m'][(int(r.ro),w)]=D['m'][(int(r.ro),l)]=(w,l)
            for p in (w,l):
                if p not in D['st']: D['st'][p]=state(p,day)
        if str(r.score).startswith('W/O'): continue
        a,b=state(w,day),state(l,day)
        if r.tourney_date>=20060101 and n[w]>=10 and n[l]>=10:
            f,eb,eo,mk=feats(a,b,s,bo,10 if r.tourney_level=='G' and r.tourney_date>=20220101 else 7); g=1 if random.Random(len(rows)).random()<.5 else -1
            rows.append([int(str(r.tourney_date)[:4]),s,int(g>0),eb*g,eo*g,mk*g]+[v*g for v in f])
        def apply(w=w,l=l,s=s,day=day,r=r):
            for k,dct,cnt in [(None,elo,n),(s,se,None)]:
                if k is not None and k not in SF: continue
                x,y=(w,l) if k is None else ((w,k),(l,k))
                e=1/(1+10**((dct[y]-dct[x])/400))
                dct[x]+=250/(n[w]+5)**.4*(1-e); dct[y]-=250/(n[l]+5)**.4*(1-e)
            n[w]+=1; n[l]+=1; form[w].append(1); form[l].append(0); last[w]=last[l]=day
            if r.w_svpt==r.w_svpt and r.l_svpt==r.l_svpt and r.w_svpt>0 and r.l_svpt>0:
                ws,ls=r.w_1stWon+r.w_2ndWon,r.l_1stWon+r.l_2ndWon
                sr[w].append((day,ws,r.w_svpt,r.l_svpt-ls,r.l_svpt)); sr[l].append((day,ls,r.l_svpt,r.w_svpt-ws,r.w_svpt))
        seq+=1; heapq.heappush(pending,(day+(14 if r.tourney_level in ('G','M') else 7),seq,apply))
    while pending: heapq.heappop(pending)[2]()
    R=pd.DataFrame(rows,columns=['year','surf','y','eb','eo','mk']+list('abcdef')).dropna()
    F=list('abcdef'); tr,va,te=R[R.year<=2021],R[R.year==2022],R[R.year>=2023].copy()
    lr=LR(fit_intercept=False).fit(tr[F],tr.y); gb=GB(max_depth=3,random_state=0).fit(tr[F],tr.y)
    for x in (va:=va.copy(),te): x['lr']=lr.decision_function(x[F])
    st=LR(fit_intercept=False,C=100).fit(va[['eb','lr','mk']],va.y)
    def cal(c): m=LR(fit_intercept=False,C=100).fit(va[[c]],va.y); return m.predict_proba(te[[c]])[:,1]
    va['pts']=va.c; te['pts']=te.c
    P={'Ranking points':cal('pts'),'Elo':cal('eo'),'Surface-blended Elo':cal('eb'),'Point simulator':cal('mk'),'Logistic regression':lr.predict_proba(te[F])[:,1],'Gradient boosting':gb.predict_proba(te[F])[:,1],'Hybrid':st.predict_proba(te[['eb','lr','mk']])[:,1]}
    def sc(p,y): p=np.clip(p,.001,.999); return [round(float(((p>.5)==y).mean()),3),round(float(-(y*np.log(p)+(1-y)*np.log(1-p)).mean()),3),round(float(((p-y)**2).mean()),3)]
    hp=P['Hybrid']; te['p']=hp
    y=te.y.values; ll=lambda p:-(y*np.log(p)+(1-y)*np.log(1-p)); diff=ll(np.clip(hp,.001,.999))-ll(np.clip(P['Surface-blended Elo'],.001,.999))
    rng=np.random.RandomState(0); boot=[diff[rng.randint(0,len(y),len(y))].mean() for _ in range(1000)]
    ev=dict(ci=[round(float(v),4) for v in (diff.mean(),*np.percentile(boot,[2.5,97.5]))],n=len(te),models={k:sc(v,te.y.values) for k,v in P.items()},
      surf={s:[len(g)]+sc(g.p.values,g.y.values) for s,g in te.groupby('surf') if s in SF},
      cal=te.groupby(pd.qcut(te.p,8),observed=True)[['p','y']].mean().round(3).values.tolist())
    end=max(last.values())
    rnd=lambda v:[round(float(x),3) for x in v]
    active=sorted([p for p in last if end-last[p]<200 and n[p]>=20],key=lambda p:-elo[p])[:120]
    ds=[]
    for D in sorted(draws.values(),key=lambda D:-D['date'])[:6]:
        m=D.pop('m'); top=max(k[0] for k in m)
        if top!=7: continue
        champ=next(v[0] for k,v in m.items() if k[0]==7)
        def leaves(ro,p):
            x=m.get((ro,p))
            if ro==0: return [p]
            if not x: return leaves(ro-1,p)
            return leaves(ro-1,x[0])+leaves(ro-1,x[1])
        slots=leaves(7,champ)
        if len(slots)!=128: continue
        D.update(slots=slots,champ=champ,st={p:rnd(D['st'][p]) for p in slots}); ds.append(D)
    out[key]=dict(avg=avg,asof=dt.date.fromordinal(end).isoformat(),players={p:rnd(state(p,end)) for p in active},draws=ds[:4],
      lr=lr.coef_[0].round(4).tolist(),stack=st.coef_[0].round(4).tolist(),eval=ev)
    print(key,out[key]['asof'],len(ds),[x['name'] for x in ds[:4]],ev['models'])
out['checks']=[[a,b,bo,to,markov(a,b,bo,to)] for a,b in [(.65,.62),(.7,.55),(.58,.61)] for bo,to in [(3,7),(5,10)]]
open('data2.js','w').write('window.ENGINE='+json.dumps(out,separators=(',',':')))
