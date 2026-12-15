"""Run from the selected release's system/ with PYTHONPATH=src."""
import json, time
from tukuyo_v977 import whole_state as W

def initial():
    return W._default_soul({'individual_id':'FIX9'})

def apply(s, kind, val, importance, theme='', rel=''):
    return W._apply_experience_mutation(s,kind,val,importance,theme,rel,law=5)

def run():
    start=time.monotonic()
    s=apply(initial(),'learning',1,1,'math')
    t=initial()
    results={}
    for i in range(1,100001):
        s=apply(s,'neutral',0,0.1)
        t=apply(t,'discovery',1,0.00001)
        if i in (1,100,1000,10000,100000):
            results[i]=dict(weight=s['themes']['math']['weight'], expected_weight=0.25*0.998**i,
                            expected_temper=0.5+0.0000002*i, **W.temper(t))
    checks={}
    for args in [('parent_help',1,0,'a@b','parent:test'),('neutral',0,0)]:
        old=apply(initial(),'learning',1,1,'math')
        checks[args[0]+'_zero_unchanged']=apply(old,*args)==old
    for v in (-1,0,1):
        checks[str(v)]=W.temper(apply(initial(),'discovery',v,.5))
    print(json.dumps(dict(steps=results,checks=checks,elapsed_seconds=time.monotonic()-start),indent=2))

if __name__=='__main__':run()
