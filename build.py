"""Rebuild data.js from real Grand Slam point-by-point data (Jeff Sackmann, CC BY-NC-SA 4.0)."""
import glob, json, subprocess, os, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss, brier_score_loss
if not os.path.isdir('raw'):
    subprocess.run(['git','clone','--depth','1','https://github.com/Aneeshers/tennis-sackmann-archive','raw'],check=True)
frames=[]
for f in sorted(glob.glob('raw/slam_pointbypoint/20*-points.csv')):
    yr=int(os.path.basename(f)[:4])
    if yr<2018: continue
    m=pd.read_csv(f.replace('-points','-matches'))
    p=pd.read_csv(f,low_memory=False,usecols=lambda c:c in {'match_id','PointWinner','PointServer','ServeNumber','RallyCount','Speed_KMH','P1BreakPoint','P2BreakPoint','P1Ace','P2Ace','P1DoubleFault','P2DoubleFault','SetNo','GameNo','P1GamesWon','P2GamesWon','ServeWidth'})
    num=pd.to_numeric(m.match_id.str.split('-').str[-1],errors='coerce')
    num_ok=num.between(1000,2999)|m.match_id.str.split('-').str[-1].str.match(r'^(MS|WS)')
    m=m[num_ok][['match_id','player1','player2']].dropna()
    p=p.merge(m,on='match_id'); p['year']=yr; frames.append(p)
d=pd.concat(frames,ignore_index=True)
# French Open files abbreviate first names; merge them into the unique matching full name.
import re
short=re.compile(r'^([A-Z])\.? +(.+)$')
full={}
for n in set(d.player1)|set(d.player2):
    if not short.match(n) and ' ' in n: full.setdefault((n[0],n.split(' ',1)[1].lower()),set()).add(n)
def fix(n):
    m=short.match(n); c=full.get((m[1],m[2].lower())) if m else None
    return next(iter(c)) if c and len(c)==1 else n
for c in ['player1','player2']: d[c]=d[c].map({n:fix(n) for n in d[c].unique()})
for c in ['PointWinner','PointServer','ServeNumber','RallyCount','Speed_KMH','P1BreakPoint','P2BreakPoint','P1Ace','P2Ace','P1DoubleFault','P2DoubleFault','SetNo','GameNo','P1GamesWon','P2GamesWon']:
    d[c]=pd.to_numeric(d.get(c),errors='coerce')
d=d[d.PointWinner.isin([1,2])&d.PointServer.isin([1,2])].reset_index(drop=True)
one=d.PointServer==1
d['server']=np.where(one,d.player1,d.player2); d['returner']=np.where(one,d.player2,d.player1)
d['won']=(d.PointWinner==d.PointServer).astype(int)
d['surf']=d.match_id.str.split('-').str[1].map({'ausopen':'Hard','usopen':'Hard','frenchopen':'Clay','wimbledon':'Grass'})
d['ace']=np.where(one,d.P1Ace,d.P2Ace); d['df']=np.where(one,d.P1DoubleFault,d.P2DoubleFault)
d['bp']=((d.P1BreakPoint==1)|(d.P2BreakPoint==1)).astype(int)
d['side']=np.where(d.groupby(['match_id','SetNo','GameNo']).cumcount()%2==0,'deuce','ad')
d['dir']=d.ServeWidth.map({'W':'Wide','BW':'Body','B':'Body','BC':'Body','C':'T'})
d['rb']=pd.cut(d.RallyCount.where(d.RallyCount>0),[0,3,8,999],labels=['short','mid','long'])
def rate(x): return [round(float(x.mean()),4) if len(x) else None,int(len(x))]
def stats(s,r):
    ret=1-r.won; aw=pd.concat([s.assign(w=s.won),r.assign(w=1-r.won)])
    q=dict(spw=rate(s.won),rpw=rate(ret),first_in=rate((s.ServeNumber[s.ServeNumber.isin([1,2])]==1)),
      first_won=rate(s.won[s.ServeNumber==1]),second_won=rate(s.won[s.ServeNumber==2]),
      bp_saved=rate(s.won[s.bp==1]),bp_conv=rate(ret[r.bp==1]),ace=rate(s.ace.dropna()),df=rate(s['df'].dropna()),
      ret1=rate(ret[r.ServeNumber==1]),ret2=rate(ret[r.ServeNumber==2]))
    for k in ['short','mid','long']: q[k]=rate(aw.w[aw.rb==k])
    for k in ['Wide','Body','T']: q['r_'+k]=rate(ret[r['dir']==k])
    for n,k in [(1,'speed'),(2,'speed2')]:
        v=s.Speed_KMH[(s.Speed_KMH>80)&(s.ServeNumber==n)]; q[k]=[round(float(v.mean()),1) if len(v) else None,len(v)]
    return q
players={}
both=pd.concat([d[['match_id','server']].rename(columns={'server':'n'}),d[['match_id','returner']].rename(columns={'returner':'n'})])
cnt=both.groupby('n').match_id.nunique()
S=dict(tuple(d.groupby('server'))); R=dict(tuple(d.groupby('returner')))
for n in cnt[cnt>=10].index:
    s,r=S.get(n),R.get(n)
    if s is None or r is None: continue
    sm={k:stats(s[s.surf==k],r[r.surf==k]) for k in ['Hard','Clay','Grass']}; sm['All']=stats(s,r)
    srv={}
    for side in ['deuce','ad']:
        for num in [1,2]:
            z=s[(s.side==side)&(s.ServeNumber==num)&s['dir'].notna()]
            srv[f'{side}{num}']={k:rate(z.won[z['dir']==k]) for k in ['Wide','Body','T']}
    trend={int(y):[rate(s.won[s.year==y]),rate(1-r.won[r.year==y]),rate(s.won[(s.year==y)&(s.ServeNumber==2)]),rate(s.ace[s.year==y].dropna())] for y in sorted(s.year.unique())}
    gn=s.match_id.str.split('-').str[-1]
    players[n]=dict(g='M' if (gn.str.startswith('1')|gn.str.startswith('MS')).mean()>.5 else 'W',m=int(cnt[n]),s=sm,serve=srv,trend=trend)
def avg(sf,k):
    v=[(p['s'][sf][k][0],p['s'][sf][k][1]) for p in players.values() if p['s'][sf][k][0] is not None]
    return round(float(np.average([a for a,_ in v],weights=[w for _,w in v])),4) if v else None
tour={sf:{k:avg(sf,k) for k in players[next(iter(players))]['s']['All']} for sf in ['All','Hard','Clay','Grass']}
# ML: does the server win this point? Train <=2022, test on later seasons (no future leakage).
tr,te=d[d.year<=2022],d[d.year>2022]
base=tr.won.mean()
def strength(col,y):
    g=tr.assign(y=y).groupby(col).y.agg(['sum','count']); return (g['sum']+200*y.mean())/(g['count']+200)
ss=strength('server',tr.won); rr=strength('returner',1-tr.won)
def X(z): return np.c_[z.server.map(ss).fillna(base), z.returner.map(rr).fillna(1-base), (z.ServeNumber==2), (z.ServeNumber==1), z.bp]
model=LogisticRegression(max_iter=1000,C=10).fit(X(tr),tr.won)
pr=model.predict_proba(X(te))[:,1]
bins=pd.qcut(pr,8,duplicates='drop')
cal=pd.DataFrame(dict(p=pr,y=te.won.values,b=bins)).groupby('b',observed=True)[['p','y']].mean()
met=dict(train=len(tr),test=len(te),auc=round(float(roc_auc_score(te.won,pr)),3),
  logloss=round(float(log_loss(te.won,pr)),4),baseline_logloss=round(float(log_loss(te.won,np.full(len(te),base))),4),
  brier=round(float(brier_score_loss(te.won,pr)),4),calibration=cal.round(4).values.tolist(),
  weights=dict(zip(['Server strength','Returner strength','Second serve','First serve','Break point'],model.coef_[0].round(3).tolist())))
# Match-level walk-forward: same formula as the simulator, using only earlier seasons.
from functools import lru_cache
def hold(p):
    q=1-p; return p**4*(1+4*q+10*q*q)+20*p**3*q**3*p*p/(p*p+q*q)
def setp(a,b):
    h,r,t=hold(a),1-hold(b),(a+1-b)/2
    @lru_cache(None)
    def tb(x,y):
        if x>=7 and x-y>=2: return 1
        if y>=7 and y-x>=2: return 0
        if x>=6 and x==y: return t*t/(t*t+(1-t)**2)
        return t*tb(x+1,y)+(1-t)*tb(x,y+1)
    @lru_cache(None)
    def f(x,y):
        if (x>=6 and x-y>=2) or x==7: return 1
        if (y>=6 and y-x>=2) or y==7: return 0
        if x==6 and y==6: return tb(0,0)
        g=r if (x+y)%2 else h
        return g*f(x+1,y)+(1-g)*f(x,y+1)
    return f(0,0)
rows=[]
for Y in range(2019,int(d.year.max())+1):
    past,now=d[d.year<Y],d[d.year==Y]
    seen=past.groupby('server').match_id.nunique()
    def table(col,y):
        base=y.mean(); a=y.groupby(past[col]).agg(['sum','count']); s=y.groupby([past[col],past.surf]).agg(['sum','count'])
        tsf=y.groupby(past.surf).mean()
        def get(n,sf):
            overall=(a.at[n,'sum']+60*base)/(a.at[n,'count']+60)
            prior=overall+tsf.get(sf,base)-base
            return (s.at[(n,sf),'sum']+60*prior)/(s.at[(n,sf),'count']+60) if (n,sf) in s.index else prior
        return get,tsf,base
    sv,tsf,base=table('server',past.won); rt,_,rbase=table('returner',1-past.won)
    for mid,g in now.groupby('match_id'):
        a,c,sf=g.player1.iloc[0],g.player2.iloc[0],g.surf.iloc[0]
        if seen.get(a,0)<3 or seen.get(c,0)<3: continue
        pts=g.PointWinner.value_counts(); g1=g[['P1GamesWon','P2GamesWon','SetNo']].groupby('SetNo').max()
        w1,w2=(g1.P1GamesWon>g1.P2GamesWon).sum(),(g1.P2GamesWon>g1.P1GamesWon).sum()
        if w1==w2: continue
        st=tsf.get(sf,base); ret_t=1-st
        clip=lambda x:min(.9,max(.35,x))
        pa=clip(sv(a,sf)-(rt(c,sf)-ret_t)); pc=clip(sv(c,sf)-(rt(a,sf)-ret_t))
        s=(setp(pa,pc)+1-setp(pc,pa))/2
        num=mid.split('-')[-1]; five=num.startswith('1') or num.startswith('MS')
        p=s**3*(10-15*s+6*s*s) if five else s*s*(3-2*s)
        rows.append((Y,sf,float(p),int(w1>w2)))
v=pd.DataFrame(rows,columns=['year','surf','p','y'])
lg=lambda p:np.log(np.clip(p,.001,.999)/(1-np.clip(p,.001,.999))).reshape(-1,1)
def fit(g): return float(LogisticRegression(fit_intercept=False,C=100).fit(lg(g.p.values),g.y).coef_[0,0])
v['raw']=v.p
for Y in sorted(v.year.unique()):
    old=v[v.year<Y]
    if Y>=2021: v.loc[v.year==Y,'p']=1/(1+np.exp(-fit(old.assign(p=old.raw))*lg(v.raw[v.year==Y].values).ravel()))
met['scale']=round(fit(v.assign(p=v.raw)),3)
v=v[v.year>=2021]
met['rawll']=round(float(log_loss(v.y,v.raw.clip(.01,.99))),3)
def score(g): 
    q=g.p.clip(.01,.99)
    return [len(g),round(float(((g.p>.5)==g.y).mean()),3),round(float(log_loss(g.y,q,labels=[0,1])),3),round(float(brier_score_loss(g.y,q)),3)]
met['walk']={str(k):score(g) for k,g in v.groupby('year')}
met['bysurf']={k:score(g) for k,g in v.groupby('surf')}
met['overall']=score(v)
met['mcal']=v.groupby(pd.qcut(v.p,8),observed=True)[['p','y']].mean().round(4).values.tolist()
# Model comparison and explanations
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
gb=HistGradientBoostingClassifier(max_depth=3,random_state=0).fit(X(tr),tr.won)
def ev(q): return [round(float(roc_auc_score(te.won,q)),3),round(float(log_loss(te.won,q)),4),round(float(brier_score_loss(te.won,q)),4)]
met['compare']={'Baseline (tour average)':ev(np.full(len(te),base)),'Logistic regression':ev(pr),'Gradient boosting':ev(gb.predict_proba(X(te))[:,1])}
idx=np.random.RandomState(0).choice(len(te),30000,replace=False)
imp=permutation_importance(model,X(te)[idx],te.won.values[idx],scoring='roc_auc',n_repeats=5,random_state=0)
met['importance']=dict(zip(met['weights'],imp.importances_mean.round(4).tolist()))
json.dump(dict(players=players,tour=tour,model=met,points=len(d),matches=int(d.match_id.nunique()),years=[int(d.year.min()),int(d.year.max())]),open('data.json','w'),separators=(',',':'))
open('data.js','w').write('window.DATA='+open('data.json').read())
os.remove('data.json')
print(len(d),d.match_id.nunique(),len(players),met['overall'],met['walk'],met['bysurf'],met['compare'],met['importance'])
