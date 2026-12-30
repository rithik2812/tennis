"""Check the bundled data files. Run: python3 validate.py"""
import json
def load(f): return json.loads(open(f).read().split('=',1)[1])
d,e=load('data.js'),load('data2.js'); bad=[]
for n,p in d['players'].items():
    for s,st in p['s'].items():
        for k,v in st.items():
            if v[1]==0 and v[0] is not None: bad.append(f'{n} {s} {k}: value without data')
for g,t in ((k,e[k]) for k in "MW"):
    for x in t['draws']:
        if len(x['slots'])!=128 or len(set(x['slots']))!=128: bad.append(x['name']+': bad draw')
    for k,v in t['eval']['models'].items():
        if not (0<=v[0]<=1 and v[1]>0 and 0<=v[2]<=1): bad.append(g+' '+k+': bad metric')
print('\n'.join(bad) if bad else f"OK: {len(d['players'])} player profiles, {sum(len(t['draws']) for t in (e[k] for k in "MW"))} draws")
raise SystemExit(bool(bad))
