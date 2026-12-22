#!/usr/bin/env python3
"""Twins in a world that is never used up (evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md section 5: looked at, not judged;
the expectations were written before it ran).

  twins_growing_world.py [--out REPORT.json] [--seeds 20] [--steps 400] [--first-seed 1]

The twins of twins_divergence.py (the same parents, first experiences, readings and formulas D1-D5) with three changes:
  the 20 wordings of each domain move on (every 10 steps the oldest goes and a new one comes), so there is always
  something to learn; how sure a parent is moves slowly (a sine of 400 steps, +-0.10); and every 20 steps there is a
  lesson of ten wordings in the domain of that step. In one domain what a lesson teaches sticks often (0.8), in one
  sometimes (0.4) and in one never, as the teachers of the long run turned out (by the environment's seed)
The conditions: A the environment chooses, soul law 6; B the soul chooses with its whole trust, law 4; C the soul chooses,
law 6. A functional experiment on a functional model; no LLM, no cost.
"""
from __future__ import annotations
import argparse,json,math,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import twins_divergence as T
from tukuyo_v977 import whole_state as W
from tukuyo_v1022 import lesson_outcome as O
u=T.u;NEW=10;LESSON=20

class Life(T.Life):
    shift=0                                                      # --first-seed: other worlds, and other draws in them
    def __init__(s,seed,cond,first=None):
        o=sorted(T.DOMAINS,key=lambda d:u('teach',seed+s.shift,d));s.stick=dict(zip(o,(0.8,0.4,0.0)));super().__init__(seed,cond,first);s.seed=seed+s.shift
    def live(s,exs):
        law=4 if s.cond=='B' else 6
        for x in exs:
            if len(x)==3:x=(x[0],*T.EXP[x[0]],x[1],x[2])
            s.soul=W._apply_experience_mutation(s.soul,*x,law=law);s.exps.append(list(x))
    def reading(s,t,d,w,p):
        sure=min(.98,max(.4,s.rel[p][d]+.1*math.sin(2*math.pi*(t/400+u('drift',s.seed,p,d)))))
        if u('par',s.seed,t,d,w,p)<sure:return 'right'
        if u('fail',s.seed,t,d,w,p)<.5:return None
        return 'wrong:6' if u('rho',s.seed,t,d,w,p)<T.RHO else 'wrong:%d'%int(u('val',s.seed,t,d,w,p)*1e6)
    def step(s,t):
        # the window: a wording is learned, alone or open by its place in it, so it is moved on by one every NEW steps
        if t and t%NEW==0:
            move=lambda m:{(d,w-1):v for (d,w),v in m.items() if w>0}
            s.learned=move(s.learned);s.unresolved=move(s.unresolved);s.alone={(d,w-1) for d,w in s.alone if w>0}
        super().step(t)
        if t%LESSON==LESSON//2:s.lesson(t,s.log[-1]['domain'])
    def lesson(s,t,d):
        c={'problems':10,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':0,'still_not':0}
        for w in sorted(range(T.WORDS),key=lambda w:u('lesson',s.seed,t,d,w))[:10]:
            if (d,w) in s.learned:
                if s.learned[(d,w)] and u('lown',s.seed,t,d,w)<s.own_acc[d]:c['right_before']+=1
                else:c['wrong_before']+=1;s.learned[(d,w)]=True;c['newly_right']+=1
            elif u('stick',s.seed,t,d,w)<s.stick[d]:s.learned[(d,w)]=True;c['newly_right']+=1
            else:c['still_not']+=1
        s.live(O.experiences(c,'teacher:'+d))

def experiment(seeds=20,steps=400,first_seed=1,log=print):
    """twins_divergence.experiment as it is, with this world in the place of its own (and its replay under law 6)"""
    keep=(T.Life,T.world,W._apply_experience_mutation);real=W._apply_experience_mutation;world=T.world
    Life.shift=first_seed-1;T.Life=Life;T.world=lambda seed:world(seed+first_seed-1)
    # the replay in D1 names the law of twins_divergence (5); the lives here were lived under law 6
    def lived(s,*x,law=1,**k):return real(s,*x,law=6 if law==5 else law,**k)
    W._apply_experience_mutation=lived
    try:return T.experiment(seeds,steps,log)
    finally:T.Life,T.world,W._apply_experience_mutation=keep;Life.shift=0

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--out');ap.add_argument('--seeds',type=int,default=20);ap.add_argument('--steps',type=int,default=400);ap.add_argument('--first-seed',type=int,default=1)
    a=ap.parse_args();rep={'schema':'tukuyo.twins_growing_world/1','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'law':6,'judged':False,
        **experiment(a.seeds,a.steps,a.first_seed,log=lambda m:print(m,file=sys.stderr,flush=True)),
        'claim_boundary':{'model_world':True,'parents':'model parents','cost':0,'consciousness_established':False}}
    s=json.dumps(rep,ensure_ascii=False,indent=1);Path(a.out).write_text(s+'\n',encoding='utf-8') if a.out else print(s);return 0

if __name__=='__main__':sys.exit(main())
