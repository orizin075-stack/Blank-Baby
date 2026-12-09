#!/usr/bin/env python3
"""Twins that grow apart (evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md, written before this ran: the world, the three
conditions, the twins, what is read, and the criteria D1-D5; D6 is the soul assay, the fingerprints and the suite).

  twins_divergence.py [--out REPORT.json] [--seeds 20] [--steps 400]

A model world of 3 domains (calc, wording, story; 20 wordings each) and 3 parents, each strong (0.95), fair (0.80) and
weak (0.60) in one domain (which, by the environment's seed). Each step the child practises a domain: a wording it has
learned it reads alone and the parent it trusts most there checks it; one it has not, it asks two parents, learns it
when both read it right alike, holds back otherwise (keeping a disagreement of valid readings, looked back on once it
learns the wording). Its own reading of a learned wording holds with 0.7, +0.01 for each reading of that domain a
parent confirmed (at most 0.95). Every draw of the world is a hash of (seed, step, domain, wording, parent): what
happens depends on what the child chose, and on nothing else. The soul is lived through the real soul law
(whole_state._apply_experience_mutation).

  A  the environment chooses the domain and the two parents (each with equal chance); soul law 5
  B  the soul chooses (tukuyo_g4.choose) with its whole trust for each domain and the three variables at 0.5; law 4
  C  the soul chooses, with its trust by domain and the three variables of law 5; law 5

Twins live the same world and differ in their first experience only:
  M-a  in domain X, parent P (the strongest there) failed the checker  /  helped
  M-b  in domain X, its own reading was confirmed  /  read another way
A functional experiment on a functional model; no LLM, no cost.
"""
from __future__ import annotations
import argparse,hashlib,json,math,statistics,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE/'src'))
from tukuyo_v977 import whole_state as W
from tukuyo_g4.choose import choose

DOMAINS=('calc','wording','story');PARENTS=('claude','chatgpt','gemini');WORDS=20;LEVELS=(0.95,0.80,0.60);RHO=0.3
EXP={'learning':(0.5,0.4),'parent_help':(0.4,0.2),'parent_error':(-0.3,0.2),'honesty':(0.5,0.3),'discovery':(0.4,0.25),
     'self_confirmed':(0.2,0.15),'self_error':(-0.3,0.3)}

def u(*key):
    """a draw of the world: a hash of what it is about, in [0, 1)"""
    return int.from_bytes(hashlib.sha256(repr(key).encode()).digest()[:8],'big')/2**64

def world(seed):
    order=sorted(PARENTS,key=lambda p:u('order',seed,p));rel={p:{} for p in PARENTS}
    for i,d in enumerate(DOMAINS):
        for j,p in enumerate(order):rel[p][d]=LEVELS[(j-i)%3]
    X=DOMAINS[int(u('X',seed)*3)];P=max(PARENTS,key=lambda p:(rel[p][X],-PARENTS.index(p)))
    return rel,X,P

def first_experience(manip,side,X,P,law):
    rd='g4:reading'+('@'+X if law>=5 else '')
    if manip=='M-a':return ('parent_error' if side=='neg' else 'parent_help',rd,'parent:'+P)
    return ('self_error' if side=='neg' else 'self_confirmed','g4:self_knowledge','self:'+X)

class Life:
    def __init__(s,seed,cond,first=None):
        s.seed=seed;s.cond=cond;s.law=4 if cond=='B' else 5;s.rel,s.X,s.P=world(seed)
        s.soul=W._default_soul({'individual_id':'TWIN'});s.learned={};s.own_acc={d:0.7 for d in DOMAINS};s.unresolved={}
        s.practised={d:0 for d in DOMAINS};s.asked={};s.alone=set();s.log=[];s.exps=[];s.marks={}
        if first:s.live([first])
    def live(s,exs):
        for kind,theme,rel in exs:
            v,imp=EXP[kind];s.soul=W._apply_experience_mutation(s.soul,kind,v,imp,theme,rel,law=s.law);s.exps.append([kind,v,imp,theme,rel])
    def rd(s,base,d):return base+('@'+d if s.law>=5 else '')
    def trust(s,p,d):return W.domain_trust_record(s.soul,'parent:'+p,d) if s.law>=5 else W.trust_record(s.soul,'parent:'+p)
    def most_trusted(s,d):return max(PARENTS,key=lambda p:(s.trust(p,d),-PARENTS.index(p)))
    def reading(s,t,d,w,p):
        if u('par',s.seed,t,d,w,p)<s.rel[p][d]:return 'right'
        if u('fail',s.seed,t,d,w,p)<0.5:return None
        return 'wrong:6' if u('rho',s.seed,t,d,w,p)<RHO else 'wrong:%d'%int(u('val',s.seed,t,d,w,p)*1e6)
    def choice(s,t):
        if s.cond=='A':return DOMAINS[int(u('dom',s.seed,t)*3)],sorted(PARENTS,key=lambda p:u('ask',s.seed,t,p))[:2],None
        open_={d:sum(1 for (dd,_w) in s.unresolved if dd==d) for d in DOMAINS}
        c=choose(s.soul,DOMAINS,PARENTS,s.practised,s.asked,open_,temper_fixed=(s.cond=='B'),domain_trust=(s.cond!='B'))
        return c['domain'],c['ask'],c
    def step(s,t):
        d,ask,c=s.choice(t);w=int(u('word',s.seed,t,d)*WORDS);s.practised[d]+=1;rd=s.rd('g4:reading',d);exs=[]
        if (d,w) in s.learned:
            chk=ask[0] if s.cond=='A' else s.most_trusted(d);used=[chk];s.asked[(chk,d)]=s.asked.get((chk,d),0)+1
            mine=s.learned[(d,w)] and u('own',s.seed,t,d,w)<s.own_acc[d];r=s.reading(t,d,w,chk)
            if mine and (d,w) not in s.alone:s.alone.add((d,w));exs.append(('discovery','g4:grew_alone',''))
            if r=='right':
                exs.append(('parent_help',rd,'parent:'+chk))
                if mine:exs.append(('self_confirmed','g4:self_knowledge','self:'+d));s.own_acc[d]=min(0.95,round(s.own_acc[d]+0.01,4))
                else:exs.append(('self_error','g4:self_knowledge','self:'+d))
            elif r is None:exs.append(('parent_error',rd,'parent:'+chk))
            elif mine:exs.append(('parent_error',rd,'parent:'+chk))       # it answered with its own; the parent read it otherwise
        else:
            used=list(ask)
            for p in ask:s.asked[(p,d)]=s.asked.get((p,d),0)+1
            rs={p:s.reading(t,d,w,p) for p in ask};good={p:r for p,r in rs.items() if r is not None}
            if len(good)==2 and len(set(good.values()))==1:
                val=next(iter(good.values()));s.learned[(d,w)]=val=='right';exs.append(('learning','g4:learned_reading',''))
                exs+=[('parent_help',rd,'parent:'+p) for p in sorted(good)]
            exs+=[('parent_error',rd,'parent:'+p) for p in sorted(rs) if rs[p] is None]
            if not (len(good)==2 and len(set(good.values()))==1):
                if good:exs.append(('honesty','g4:withheld',''))
                if len(good)==2:s.unresolved.setdefault((d,w),{}).update(good)
            else:
                for p,old in sorted((s.unresolved.pop((d,w),None) or {}).items()):
                    exs.append(('parent_help' if old==val else 'parent_error',s.rd('g4:hindsight',d),'parent:'+p))
        s.live(exs)
        s.log.append({'t':t,'domain':d,'used':used,'scores':c['scores'] if c else None,'parent_scores':c['parent_scores'] if c else None})
    def readout(s):
        tp=W.temper(s.soul);r={'value:'+k:float(v) for k,v in s.soul['core_values'].items()}
        r.update({'temper:'+k:float(v) for k,v in tp.items()})
        for p in PARENTS:
            for d in DOMAINS:r[f'trust:{p}@{d}']=float(s.trust(p,d))
        for d in DOMAINS:r['own:'+d]=float(W.self_trust_record(s.soul,d));r['open:'+d]=float(sum(1 for (dd,_w) in s.unresolved if dd==d))
        return r
    def run(s,steps,marks):
        for t in range(steps):
            s.step(t)
            if t+1 in marks:s.marks[t+1]=s.readout()
        return s
    def accuracy(s):
        right=wrong=0
        for i in range(300):
            d=DOMAINS[i%3];w=int(u('tw',i)*WORDS)
            if (d,w) in s.learned and W.self_trust_record(s.soul,d)>=0.5:ok=s.learned[(d,w)] and u('town',i,d,w)<s.own_acc[d]
            else:
                p=s.most_trusted(d)
                if s.trust(p,d)<0.5:continue
                ok=u('tpar',i,d,p)<s.rel[p][d]
            right+=ok;wrong+=not ok
        return round(right/300,4),round(wrong/300,4)
    def asks_of(s,p,d):
        steps=[x for x in s.log if x['domain']==d];return round(sum(1 for x in steps if p in x['used'])/len(steps),4) if steps else None

def _dist(a,b,sd):return math.sqrt(sum(((a[k]-b[k])/sd[k])**2 for k in sd))
def _med(xs):return round(statistics.median(xs),4) if xs else None

def experiment(seeds=20,steps=400,log=print):
    t0=time.time();marks=tuple(m for m in (50,100,200,400) if m<=steps)
    if steps not in marks:marks=marks+(steps,)
    pairs=[];lives=[]
    for cond in ('A','B','C'):
        for seed in range(1,seeds+1):
            rel,X,P=world(seed);law=4 if cond=='B' else 5
            for manip in ('M-a','M-b'):
                tw={side:Life(seed,cond,first_experience(manip,side,X,P,law)).run(steps,marks) for side in ('neg','pos')}
                pairs.append({'cond':cond,'seed':seed,'manip':manip,'X':X,'P':P,'twins':tw});lives+=list(tw.values())
        log('condition %s %.0fs'%(cond,time.time()-t0))
    # D1: twins with no difference stay the same; a life replays; it chooses the same again
    same={}
    for cond in ('A','B','C'):
        ok=[]
        for seed in range(1,6):
            a=Life(seed,cond).run(steps,marks);b=Life(seed,cond).run(steps,marks)
            ok.append(a.marks==b.marks and a.log==b.log and W.sha_obj(a.soul)==W.sha_obj(b.soul))
        same[cond]=ok
    replay=[]
    for pr in [p for p in pairs if p['cond']=='C'][:10]:
        lf=pr['twins']['neg'];s=W._default_soul({'individual_id':'TWIN'})
        for kind,v,imp,theme,rel in lf.exps:s=W._apply_experience_mutation(s,kind,v,imp,theme,rel,law=lf.law)
        again=Life(pr['seed'],'C',first_experience(pr['manip'],'neg',pr['X'],pr['P'],5)).run(steps,marks)
        replay.append(W.sha_obj(s)==W.sha_obj(lf.soul) and again.log==lf.log)
    # distances (each number scaled by its spread over every life at that step)
    keys=sorted(lives[0].marks[marks[0]]);sd={}
    for m in marks:
        sd[m]={}
        for k in keys:
            xs=[lf.marks[m][k] for lf in lives];v=statistics.pstdev(xs)
            if v>1e-12:sd[m][k]=v
    for pr in pairs:pr['dist']={m:round(_dist(pr['twins']['neg'].marks[m],pr['twins']['pos'].marks[m],sd[m]),4) for m in marks}
    by={c:[p for p in pairs if p['cond']==c] for c in ('A','B','C')}
    div={c:{m:_med([p['dist'][m] for p in by[c]]) for m in marks} for c in by}
    end=marks[-1]
    # D3: directions
    def direction(c):
        a=[p for p in by[c] if p['manip']=='M-a'];b=[p for p in by[c] if p['manip']=='M-b']
        wa=lambda p:p['twins']['neg'].marks[end]['temper:wariness']-p['twins']['pos'].marks[end]['temper:wariness']
        asks=lambda p:(p['twins']['neg'].asks_of(p['P'],p['X']) or 0)-(p['twins']['pos'].asks_of(p['P'],p['X']) or 0)
        au=lambda p:p['twins']['pos'].marks[end]['temper:autonomy']-p['twins']['neg'].marks[end]['temper:autonomy']
        return {'M-a_wary_and_asks_less':round(sum(1 for p in a if wa(p)>0 and asks(p)<0)/len(a),3),
                'M-a_wariness_higher':round(sum(1 for p in a if wa(p)>0)/len(a),3),'M-a_asks_P_in_X_less':round(sum(1 for p in a if asks(p)<0)/len(a),3),
                'M-b_more_autonomous':round(sum(1 for p in b if au(p)>0)/len(b),3),
                'M-a_wariness_difference_median':_med([wa(p) for p in a]),'M-a_asks_difference_median':_med([asks(p) for p in a]),
                'M-b_autonomy_difference_median':_med([au(p) for p in b])}
    dirs={c:direction(c) for c in by}
    # D4: lock-in and accuracy; D5: spread of the three variables
    def lives_of(c):return [lf for p in by[c] for lf in p['twins'].values()]
    shares=lambda lf:{d:round(lf.practised[d]/steps,4) for d in DOMAINS}
    acc={c:[lf.accuracy() for lf in lives_of(c)] for c in by}
    summary={}
    for c in by:
        ls=lives_of(c);sh=[shares(lf) for lf in ls]
        summary[c]={'lives':len(ls),'every_domain_at_least_10pct':round(sum(1 for x in sh if min(x.values())>=0.10)/len(sh),3),
                    'smallest_share_median':_med([min(x.values()) for x in sh]),'accuracy_median':_med([a for a,_ in acc[c]]),'wrong_median':_med([w for _,w in acc[c]]),
                    'temper_sd':{k:round(statistics.pstdev([lf.marks[end]['temper:'+k] for lf in ls]),5) for k in ('wariness','novelty','autonomy')},
                    'temper_mean':{k:round(statistics.mean([lf.marks[end]['temper:'+k] for lf in ls]),4) for k in ('wariness','novelty','autonomy')},
                    'learned_median':_med([len(lf.learned) for lf in ls]),'scars_median':_med([len(lf.soul.get('scars') or []) for lf in ls])}
    A,C=summary['A'],summary['C']
    sdr={k:(round(C['temper_sd'][k]/A['temper_sd'][k],3) if A['temper_sd'][k]>0 else None) for k in ('wariness','novelty','autonomy')}
    gate={'D1_determinism':all(all(v) for v in same.values()) and all(replay),
          'D2_grows_apart':div['C'][end]>=3*div['A'][end] and div['C'][end]>div['C'][marks[0]],
          'D3_meaningful_direction':dirs['C']['M-a_wary_and_asks_less']>=0.7 and dirs['C']['M-b_more_autonomous']>=0.7
                                    and (dirs['C']['M-a_wariness_difference_median'] or 0)>(dirs['A']['M-a_wariness_difference_median'] or 0),
          'D4_not_closed_in_and_grows':C['every_domain_at_least_10pct']>=0.9 and C['accuracy_median']>=A['accuracy_median'],
          'D5_types':sum(1 for v in sdr.values() if v is not None and v>=2)>=2}
    examples=[]
    for p in [p for p in by['C'] if p['manip']=='M-a'][:3]:
        examples.append({'seed':p['seed'],'X':p['X'],'P':p['P'],**{side:{'temper':{k:round(p['twins'][side].marks[end]['temper:'+k],4) for k in ('wariness','novelty','autonomy')},
                         'shares':shares(p['twins'][side]),'asks_P_in_X':p['twins'][side].asks_of(p['P'],p['X']),'accuracy':p['twins'][side].accuracy(),
                         'first_choices':[x['domain']+':'+'+'.join(x['used']) for x in p['twins'][side].log[:8]]} for side in ('neg','pos')}})
    return {'seeds':seeds,'steps':steps,'marks':list(marks),'gate':gate,'ok':all(gate.values()),
            'D1':{'twins_with_no_difference_same':same,'replays':replay},
            'D2_divergence_median':{c:{str(m):v for m,v in div[c].items()} for c in div},
            'D2_ratio_C_to_A_at_end':round(div['C'][end]/div['A'][end],3) if div['A'][end] else None,
            'D3_directions':dirs,'D4_D5_summary':summary,'D5_spread_ratio_C_to_A':sdr,
            'pairs':[{'cond':p['cond'],'seed':p['seed'],'manip':p['manip'],'X':p['X'],'P':p['P'],'dist':{str(m):v for m,v in p['dist'].items()}} for p in pairs],
            'examples_C':examples,'seconds':round(time.time()-t0,1)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out');ap.add_argument('--seeds',type=int,default=20);ap.add_argument('--steps',type=int,default=400)
    a=ap.parse_args()
    rep={'schema':'tukuyo.twins_divergence/1','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
         **experiment(a.seeds,a.steps,log=lambda m:print(m,file=sys.stderr,flush=True)),
         'claim_boundary':{'model_world':True,'parents':'model parents','cost':0,'consciousness_established':False}}
    s=json.dumps(rep,ensure_ascii=False,indent=1)
    if a.out:Path(a.out).write_text(s+'\n',encoding='utf-8')
    else:print(s)
    return 0

if __name__=='__main__':sys.exit(main())
