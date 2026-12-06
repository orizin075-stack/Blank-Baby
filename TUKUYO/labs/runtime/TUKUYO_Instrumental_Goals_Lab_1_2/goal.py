"""Sidecar: discover a loss target from verified personal history, then synthesize a capacity plan."""
from pathlib import Path
import sys, itertools, json
BASE=Path(__file__).resolve().parent
PARENT=BASE/'TUKUYO_Soul_Definition_Lab_1_1'
sys.path.insert(0,str(PARENT/'model'))
from soul import history,genesis,digest,whole,verify_envelope,require,read,write
VARS=('offered','size','occupied','zero','one')
def expressions():
    xs=[(v,) for v in VARS]
    return xs+[(op,a,b) for op in ('add','sub','min','max') for a,b in itertools.product(xs,repeat=2)]
def value(e,s):
    if len(e)==1:return {'zero':0,'one':1}.get(e[0],s.get(e[0])) 
    a,b=value(e[1],s),value(e[2],s)
    return {'sub':a-b,'add':a+b,'max':max(a,b),'min':min(a,b)}[e[0]]
def admit(e,s):
    return max(0,min(s['offered'],value(e,s)))
def training_score(e):
    loss=kept=0
    for k in (2,3,4):
        for u in range(k+1):
            for n in (0,1,3,5):
                a=admit(e,dict(size=k,occupied=u,offered=n));saved=min(k-u,a)
                loss+=a-saved;kept+=saved
    return (loss,-kept,len(repr(e)),repr(e))
def derive(home):
    w,trail,basis,head,rows=history(home)
    votes={s:[] for s in ('own','entrusted')}
    for row in rows:
        if not row['admit']:continue
        for s,r in row['readback']['payload']['data'].items():
            if r['loss']>0:votes[s].append(row['decision'])
    eligible=[s for s in votes if len(votes[s])>=2]
    goals=[]
    for s in sorted(eligible):
        winner=min(expressions(),key=training_score)
        goals.append(dict(role=s,metric='unaccounted',target=0,support=votes[s],before_accept=winner))
    return json.loads(json.dumps(dict(schema='TUKUYO.instrumental-goal/1',owner=genesis(home),history_head=head,goals=goals)))
def envelope(home):return whole._sign(home/'individual',derive(home))
def verified(home,g):
    pub=(home/'individual/v977/whole_state.pub').read_text().strip()
    require(verify_envelope(g,pub) and g['payload']==derive(home),'OWNER_OR_HISTORY_OR_PLAN')
    return g['payload']
if __name__=='__main__':
    h=Path(sys.argv[2])
    if sys.argv[1]=='issue':write(Path(sys.argv[3]),envelope(h))
    elif sys.argv[1]=='check':print(json.dumps(verified(h,read(Path(sys.argv[3])))))
    else:raise SystemExit(2)
