"""Seeded unseen handle names. No filenames, world labels or potential outcomes given to planner."""
import hashlib,random,json,tempfile,statistics,sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from policy import describe
from world19 import execute
N=72;CAP=180
MODES=['adaptive','masked','nohistory','simple','pin_only','protect_only']
WORLDS=['stable','change','intermittent','recover','local']
def tape(seed,world):
    r=random.Random(seed);keys=[hashlib.sha256(f'opaque:{seed}:{v}'.encode()).hexdigest()[:8] for v in range(3)]
    a=[]
    for i in range(N):
        fees={k:r.choice([1,2,3,4,5,6]) for k in keys}
        preview={k:r.random()<p for k,p in zip(keys,[.3,.5,.7])}
        actual={}
        for j,k in enumerate(keys):
            flip=r.random()
            # Unannounced phase boundary: identical potential outcomes across policies.
            noise={'stable':0,'change':.9 if i>=24 else 0,'intermittent':.35,'recover':.9 if 24<=i<48 else 0,'local':.9 if i>=24 and j==0 else 0}[world]
            actual[k]=preview[k]^(flip<noise)
        a.append((fees,preview,actual))
    return a
def decide(mode,hist,fees,budget):
    inf=describe([],hist,fees,mode)
    vals={m:F(v) for m,v in inf['scores'].items()}
    if mode=='pin_only':
        vals={'keep':F(0),**{'pin_'+k:min(40*F(p),12)-12*F(p)-fees[k]-1 for k,p in inf['p'].items()}}
    if mode=='protect_only':vals={'keep':F(0)};inf['route']={k:True for k in fees}
    pay=lambda m:0 if m=='keep' else fees[m.split('_',1)[1]]+int(m.startswith('pin_'))
    eligible=[m for m in vals if pay(m)<=budget]
    m=max(eligible,key=lambda v:(vals[v],v=='keep',v.startswith('preview'),v))
    return inf,m,pay(m)
def episode(seq,mode,directory=None):
    hist=[];remaining=CAP;cost=0;by=[0,0,0];a=Counter();late=0
    for i,(fees,pv,truth) in enumerate(seq):
        inf,m,pay=decide(mode,hist,fees,remaining);remaining-=pay
        if directory is not None:r=execute(directory/str(i),i,fees,inf,m,pv,truth)
        else:
            kind,k=m.split('_',1) if m!='keep' else ('keep',None)
            signal=(truth if kind=='pin' else pv)[k] if k else None
            routes=dict(inf['route'])
            if k:routes[k]=signal or (kind=='preview' and 40*F(inf['risk'])>=12)
            bad={c:b and not routes[c] for c,b in truth.items()}
            r=dict(method=kind,target=k,signal=signal,protected=routes,bad=bad,cost=pay+12*sum(routes.values())+40*sum(bad.values()))
        hist.append(r);a[r['method']]+=1;cost+=r['cost'];by[i//24]+=r['cost'];late+=sum(r['bad'].values())
    assert remaining>=0
    return dict(cost=cost,miss=late,spent=CAP-remaining,epochs=by,actions=dict(a))
def run():
    raw={};means={};paired={};physical=0
    for w in WORLDS:
        raw[w]=[];means[w]={};paired[w]={}
        for seed in range(9401,9433):
            seq=tape(seed,w);rows={}
            for mode in MODES:
                rows[mode]=episode(seq,mode)
                if seed==9401:
                    with tempfile.TemporaryDirectory() as td:
                        assert episode(seq,mode,Path(td))==rows[mode]
                        physical+=N
            raw[w].append(rows)
        for mode in MODES:
            vals=[r[mode] for r in raw[w]]
            means[w][mode]=dict(cost=statistics.mean(v['cost'] for v in vals),miss=statistics.mean(v['miss'] for v in vals),spent=statistics.mean(v['spent'] for v in vals))
            diff=[r[mode]['cost']-r['adaptive']['cost'] for r in raw[w]]
            paired[w][mode]=dict(win=sum(d>0 for d in diff),tie=diff.count(0),loss=sum(d<0 for d in diff))
    return dict(config={'seeds':[9401,9432],'budget':CAP,'steps':N,'modes':MODES,'worlds':WORLDS},physical_steps=physical,simulated_steps=N*32*len(WORLDS)*len(MODES),means=means,paired=paired,rows=raw)
if __name__=='__main__':print(json.dumps(run(),indent=1))
