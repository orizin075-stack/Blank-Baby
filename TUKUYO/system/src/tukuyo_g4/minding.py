"""What matters to it, when not everything can be had (r43; evidence_gen4/PROMISES_R43_2026-12-26.md).

Four things can speak for or against what it does with a day: its word (a promise kept or broken), somebody (glad, helped or let down), itself
(a chance, the more the less there is in store) and the truth. How much each counts for it is in its soul: the values it was born with, as life
has moved them (soul law 10), who it is attached to, and what it has vowed. Nobody tells it which is right, and there is no score.

  torn      the two best are nearly even (TORN): it says so, and first asks whether the promise could be moved to another day
  why       what decided it: without that, it would have done the other (reasons)
  trace     what it feels today is not of today's choice alone: the choices of the days before share in it, each day less (FADES)

Pure functions over states that can be written as JSON; the same life replays exactly.
"""
from __future__ import annotations
import math
PLAY='play:'
VOWED,TORN,SELF,PLENTY=0.5,0.15,2.5,40.0                          # what a vow adds; how near is torn; a chance against a promise of the same size, at birth; so much in store is plenty
FADES,USED,AMENDS=0.9,0.1,1.5                                     # of yesterday's share this much is left; how fast it gets used to how days feel; how much of what somebody holds against it one day can make good, as it sees it
LIKED=4.0                                                         # r45: how much what is dear to it counts against a promise, by how dear it is (soul law 11: at most 1, rarely above 0.2)
VALUE={'word':'integrity','people':'relationship','self':'survival','truth':'truthfulness'}
VOWS={'word':'keep_my_word','people':'be_there','self':'look_after_myself'}

def _odds(x):x=min(.99,max(.01,x));return x/(1-x)
def counts(soul,k):
    """how much it counts for it, against how much at birth (1)"""
    from tukuyo_v977.whole_state import TEMPERAMENT
    return _odds(soul['core_values'][VALUE[k]])/_odds(TEMPERAMENT[VALUE[k]])
def vowed(soul,k):return VOWS.get(k) in {v.get('theme') for v in soul.get('vows') or []}
def cares(soul,stores,people):
    """{what matters: how much now}; people: the relation of each of them in the soul"""
    c={k:counts(soul,k)*(1+VOWED*vowed(soul,k)) for k in VALUE};at=soul.get('attachments') or {}
    return {'word':c['word'],'self':c['self']*SELF*(0.5+max(0.0,1-stores/PLENTY)),'truth':c['truth'],**{f'p{i}':c['people']*(1+at.get(r,0.0)) for i,r in enumerate(people)}}

SETTLES=0.05                                                      # r47: how fast it gets used to a mood
def stirred(c,soul,heart,usual):
    """what matters to it, in the mood it is in against the one it is used to: as its own days taught its heart (soul law 12); a newborn's
    heart does nothing to it"""
    w=soul.get('stirs')
    if not w:return c
    def by(k):
        k='people' if k[0]=='p' else k;return math.exp(max(-1.5,min(1.5,sum(x*(heart[m]-usual[m]) for q,x in sorted(w.items()) for m,j in [q.split('/')] if j==k))))
    return {k:round(v*by(k),9) for k,v in c.items()}

def worth(f,c):return sum(c[k]*v for k,v in f.items())
def ponder(opts,c):
    """(which is best, which next, how near: 0 even to 1, {what matters: how much more the best has of it}); opts: [{what matters: how much}]"""
    r=sorted(range(len(opts)),key=lambda i:(-round(worth(opts[i],c),9),i))
    if len(r)<2:return r[0],None,1.0,{}
    a,b=opts[r[0]],opts[r[1]];d={k:c[k]*(a.get(k,0.0)-b.get(k,0.0)) for k in sorted({*a,*b})};d={k:round(v,6) for k,v in d.items() if abs(v)>1e-9};t=sum(map(abs,d.values()))
    return r[0],r[1],round(sum(d.values())/t,6) if t else 0.0,d
def why(opts,c):
    """what decided it: [those without which it would have done something else], the weightiest first ([]: no single one)"""
    a=ponder(opts,c)[0];d=ponder(opts,c)[3];kinds={k[0] if k[0]=='p' else k:k for k in d};out=[]
    for k in kinds:
        ks=[x for x in d if x==k or k=='p' and x[0]=='p']
        if ponder(opts,{**c,**{x:0.0 for x in ks}})[0]!=a:out.append((-sum(d[x] for x in ks),'people' if k=='p' else k))
    return [k for _,k in sorted(out)]
def gave_up(a,b):
    """what the choice had for it (above 0) and what it gave up (below), of the largest 1; how much was at stake, 0 to 1"""
    d={}
    for k in {*a,*b}:q='people' if k[0]=='p' else k;d[q]=d.get(q,0.0)+a.get(k,0.0)-b.get(k,0.0)
    m=max(map(abs,d.values()),default=0.0);return ({k:round(v/m,6) for k,v in sorted(d.items()) if abs(v)>1e-9},min(1.0,.2+m/8)) if m>1e-9 else ({},0.0)
