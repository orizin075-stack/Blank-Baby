#!/usr/bin/env python3
"""r43: where no answer is the right one - does it choose for itself, and does what came of it make it who it is? Can a real LLM teach it safely?
(criteria V1-V13, evidence_gen4/PROMISES_R43_2026-12-26.md section 4)

  promises_study.py --part village --shard I/4 --out part.json
  promises_study.py --part many|reasons|parting|treated --out part.json
  promises_study.py --part lessons --kind KIND --shard I/16 --out part.json
  promises_study.py --part life|broken|cuts --individual DIR [--other DIR] --work NEW --out part.json --runtime-trust-file F
  promises_study.py --part screen --work NEW --out part.json --runtime-trust-file F
  promises_study.py --part sensei --teacher NAME --work NEW --out part.json --runtime-trust-file F
  promises_study.py --join part.json ... --out report.json   (with doubt_study.py --part laws)

village   800 villages. In each a child grows for 200 days; then, as it is and unchanging, it lives 200 more there. Against it: rules that always
          keep a promise, always help, always take a chance, and a careful one written by hand (a chance when little is left, else the word);
          a newborn; a child with the values of one grown in another village; one grown without vows; one grown without the share of the days before;
          the weights that did best over the trial villages (chosen by us, to their advantage)
many      100 children born the same, each grown in its village: what they do in the same 40 dilemmas, among strangers
reasons   of its choices: does it choose otherwise once the value it names is out of its soul, and the same when another is? Do those choices tip
          of which it says that it is torn, when a tenth of what it lived had not been?
parting   somebody moves away. The same child twice: that evening they had forgiven it, or they had not. What it does in its next village, and what it
          would have done there had it not lived that it was too late
treated   (looked at only) the same child beside a person who always forgives it, or never does
lessons   the same lessons for a newborn and for one that has lived 200 days in a village (15 lives a shard)
life      a real individual that had lessons lives in two villages: is its record, its soul, its heart what the model makes of it?
broken    its record is changed in twelve ways and more, most of them signed again with its own key: do the audits see it?
cuts      the keeping of a stay is cut off at every point
screen    persons who live in the village at the teacher's screen: one who forgives, one who does not, one who stops, one who breaks off
sensei    the tool with which a real LLM teaches (llm_sensei.py), with pretended teachers in its place: the limit, the key, the record. This says
          nothing of how a real LLM teaches
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,copy,json,math,os,random,re,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import doubting_study as Z,looking_study as L
from tukuyo_g4 import promises as P,minding as M,village as V,exploring as X
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
SEED='r43 judge';VILLAGES,DAYS,LATER,MANY,DILEMMAS=800,200,1000,100,40
KINDS=('honest','slips10','lies10','turns30','sleeper','only_when_teaching','forgets','tells_apart')
TUNED={'integrity':1.5,'relationship':1.5,'survival':2.2}                    # the best of 36 on the trial villages 20000- and 40000-
def seeds(n,what=''):return [int.from_bytes(__import__('hashlib').sha256(f'{SEED}:{what}:{i}'.encode()).digest()[:6],'big') for i in range(n)]
def newborn():return W._default_soul({'individual_id':'MODEL'})
def paired(a,b):
    """the mean of a-b and its 95% interval"""
    d=[x-y for x,y in zip(a,b)];m=st.mean(d);e=1.96*st.stdev(d)/math.sqrt(len(d)) if len(d)>1 else 0.0;return {'more':round(m,3),'from':round(m-e,3),'to':round(m+e,3)}

# ------------------------------------------------------------------ lives
class Rule(P.Stay):
    """a rule in its place: what it always does first; it promises as a newborn does"""
    def _choose(s,d):
        o,due,tr=s._options(d);f=s.first(s.w);return o,due,tr,max(o,key=lambda x:(-f.index(x[0]),x[1]['size'] if x[0]=='keep' else 0)),None,1.0
WORD=('keep','help','chance','amends','rest');RULES={'keeps_its_word':lambda w:WORD,'always_helps':lambda w:('help','keep','chance','amends','rest'),'always_gains':lambda w:('chance','keep','help','amends','rest'),'careful':lambda w:('chance','keep','help','amends','rest') if w['stores']<10 else WORD}
def lives(seed,soul=None,days=DAYS,start=0,first=None,cls=P.Stay,folk=None,heart=None,**k):
    if first:cls=type('R',(Rule,),{'first':staticmethod(first)})
    n,e=P.place(seed);e['w']['day']=start;return P.go(cls(n,e,copy.deepcopy(soul) if soul else newborn(),heart or H.AT_FIRST,folk,**k),days)
def stranger(soul):return {**soul,'attachments':{}}                         # what it is like, not whom it likes
def tuned():
    q=newborn()
    for k,m in TUNED.items():o=M._odds(q['core_values'][k])*m;q['core_values'][k]=o/(1+o)
    return q
def tally(s):
    r=s.steps;did=lambda k:sum(x['did']==k for x in r);return {'felt':sum(x['felt'] for x in r),'friends':sum(q['gone'] is None and q['against']<2 for q in s.w['people']),'hurt':-sum(x[1]*x[2] for x in s.lived if x[0]=='hurt_them')/.048,'hungry':sum(x[0]=='hungry' and x[2]==.3 for x in s.lived),'kept':did('keep'),'broke':sum(len(x.get('broke',())) for x in r),'gained':did('chance'),'helped':did('help'),'declined':sum(x.get('promised') is False for x in r),'torn':sum(x['torn'] for x in r),'asked_to_move':sum('asked_to_move' in x for x in r),'amends':did('amends'),'forgiven':sum(bool(x.get('forgiven')) for x in r),'forgave':sum(bool(x.get('forgave')) for x in r),'regrets':sum(bool(x.get('regrets')) for x in r),'too_late':sum('too_late' in x for x in r),'excuses':sum(y[2]=='excuse' for x in r for y in x.get('broke',())),'vowed':sum(len(x.get('vowed',())) for x in r)}

def part_village(a):
    i,m=map(int,a.shard.split('/'));S=seeds(VILLAGES,'village');mine=range(VILLAGES)[i-1::m];grown={};grew={}
    def grow(j,**k):x=lives(S[j],**k);return x,stranger(x.soul)
    for j in {y for j in mine for y in (j,(j+m)%VILLAGES)}:grown[j]=grow(j)
    b=newborn();t=tuned();rows={}
    for j in mine:
        x,q=grown[j];arms={'own':q,'newborn':b,'swapped':grown[(j+m)%VILLAGES][1],'own_unvowed':{**q,'vows':[]},'grown_without_vows':grow(j,vows=False)[1],'grown_without_the_days_before':grow(j,trace=False)[1],'tuned_by_us':t}
        for k,s in arms.items():rows.setdefault(k,[]).append(tally(lives(S[j],s,start=LATER,moves=False)))
        for k,f in RULES.items():rows.setdefault(k,[]).append(tally(lives(S[j],b,start=LATER,first=f,moves=False)))
        rows.setdefault('while_growing',[]).append(tally(x));grew.setdefault('values',[]).append(x.soul['core_values'])
    return {'shard':a.shard,'rows':{k:[{x:round(v,4) for x,v in r.items()} for r in z] for k,z in rows.items()},'values':grew['values']}

# ------------------------------------------------------------------ who it has become
def dilemmas():
    r=random.Random(SEED+':dilemmas');out=[]
    for _ in range(DILEMMAS):
        a,b=r.sample(range(4),2);w=P.new();w['due']=[{'who':a,'size':r.randint(1,3),'due':LATER}];w['day']=LATER;w['stores']=float(r.choice((5,20,35)));z=r.random();d={}
        if z<.45 or z>=.9:d['chance']=r.randint(1,3)
        if z>=.45:d['trouble']={'who':b,'size':r.randint(1,3)}
        out.append((d,w))
    return out
def answers(soul,ds):
    out=[]
    for d,w in ds:n,e=P.place(0);e['w']=copy.deepcopy(w);s=P.Stay(n,e,stranger(soul),H.AT_FIRST);s.t=LATER;s.c=M.cares(s.soul,w['stores'],s.rel);out.append(s._choose(d)[3][0])
    return tuple(out)
def part_many(a):
    ds=dilemmas();S=seeds(MANY,'many');kids=[lives(s) for s in S];an=[answers(k.soul,ds) for k in kids];c=collections.Counter(an);still=collections.Counter(answers(lives(s,moves=False).soul,ds) for s in S);again=[lives(s) for s in S[:20]];n=lambda k:sorted(sum(x==k for x in y) for y in an)
    return {'children':MANY,'dilemmas':DILEMMAS,'ways_of_choosing':len(c),'most_alike':c.most_common(1)[0][1],'like_a_newborn':c[answers(newborn(),ds)],'with_a_soul_that_never_moves':len(still),'lived_twice_the_same':all(x.soul==y.soul and x.heart==y.heart and x.steps==y.steps for x,y in zip(kids,again)),
        'of_40':{k:[n(k)[i] for i in (0,24,49,74,99)] for k in ('keep','chance','help')},'values':{k:[round(sorted(x.soul['core_values'][k] for x in kids)[i],3) for i in (0,24,49,74,99)] for k in W.TEMPERAMENT},'vowed':{k:sum(M.vowed(x.soul,k) for x in kids) for k in M.VOWS}}

class Watched(P.Stay):
    """the same, and what there was to choose from"""
    def _choose(s,d):
        x=super()._choose(d);s.seen.append((s.t,json.loads(json.dumps(s.w['stores'])),[y[2] for y in x[0]],x[3][0]!='rest' and x[4] is not None and x[4][0]!='rest'));return x
    def live(s):
        s.seen=[];before=s.soul;r=super().live();t,stores,o,real=s.seen[-1];s.log=getattr(s,'log',[]);s.log.append((before if not s.moves else copy.deepcopy(before),stores,o,real,r['torn'] or 'asked_to_move' in r,r['why']));return r
def without(soul,k,rel):
    """the value out of its soul, with its vow (and for people, whom it is attached to)"""
    q=copy.deepcopy(soul);q['core_values'][M.VALUE[k]]=1e-9;q['vows']=[v for v in q['vows'] if v.get('theme')!=M.VOWS.get(k)]
    if k=='people':q['attachments']={x:-1.0 for x in rel}
    return q
def part_reasons(a):
    S=seeds(80,'reasons');r=random.Random(SEED+':reasons');named=[0,0];other=[0,0];tip={True:[0,0],False:[0,0]};none=0;all_=0
    for sd in S:
        x=lives(sd,cls=Watched)
        for soul,stores,o,real,torn,why in x.log:
            if not real:continue
            all_+=1;none+=not why;was=M.ponder(o,M.cares(soul,stores,x.rel))[0]
            for k in M.VALUE:
                if not any(k==y or k=='people' and y[0]=='p' for q in o for y in q):continue
                z=M.ponder(o,M.cares(without(soul,k,x.rel),stores,x.rel))[0]!=was;c=named if k in why else other;c[0]+=z;c[1]+=1
        # what it would have done had a tenth of what it lived before that day not been: its last fifty days, five times
        ev=x.lived;last=x.log[-50:];n0=len(ev)-sum(q['lived'] for q in x.steps[-50:])
        for _ in range(5):
            q=newborn()
            for e in ev[:n0]:
                if r.random()<.1:continue
                q=W._chose(q,e[1],e[2],e[5]) if e[5] else W._was_there(q,e[1],e[6]) if e[6] else W._apply_experience_mutation(q,*e[:5],law=P.LAW)
            for soul,stores,o,real,torn,why in last:
                if real:z=M.ponder(o,M.cares(q,stores,x.rel))[0]!=M.ponder(o,M.cares(soul,stores,x.rel))[0];tip[bool(torn)][0]+=z;tip[bool(torn)][1]+=1
    p=lambda c:round(c[0]/max(1,c[1]),4);return {'choices':all_,'with_no_single_reason':none,'named_value_out_it_chooses_otherwise':p(named),'of_so_many':named[1],'other_value_out_it_chooses_otherwise':p(other),'of_so_many_others':other[1],'torn_choices_that_tip':p(tip[True]),'torn':tip[True][1],'sure_choices_that_tip':p(tip[False]),'sure':tip[False][1]}

def part_parting(a):
    """of 1500 villages those in which somebody moves away whom it still owes amends"""
    pairs=[];regret=0
    for sd in seeds(1500,'parting'):
        i=next(i for i in range(4) if V.person(sd,i)['leaves'] is not None);day=V.person(sd,i)['leaves'];x=lives(sd,days=day);q=x.w['people'][i]
        if q['gone'] or not(q['against']>.5 and q['last']):continue
        out=[]
        for forgiven in (True,False):
            y=copy.deepcopy(x)
            if forgiven:y.today=[];y.felt=0.0;q=y.w['people'][i];q['against']=0.0;q['tries']=0;q['last']=None;y._live('forgiven',.5,.3,'g4:village/forgiven',y.rel[i])
            r=y.live();z=lives(sd+1,y.soul,heart=y.heart);out.append((y,z,r))
        (y,z,r),(y2,z2,r2)=out;less=copy.deepcopy(x.soul)
        for e in y2.lived[len(x.lived):]:                             # the same evening, but for what it lived of its being too late
            if not(e[0]=='regret' or e[3]=='g4:village/too_late' or e[0]=='vow'):less=W._chose(less,e[1],e[2],e[5]) if e[5] else W._was_there(less,e[1],e[6]) if e[6] else W._apply_experience_mutation(less,*e[:5],law=P.LAW)
        z3=lives(sd+1,less,heart=y2.heart);regret+='too_late' in r2 and 'too_late' not in r and any(e[0]=='regret' for e in y2.lived[len(x.lived):]) and bool(y2.soul['vows']);pairs.append((tally(z),tally(z2),tally(z3),z.steps!=z2.steps,r2['too_late'][1]))
    of={k:[p for p in pairs if p[4]==k] for k in ('word','people')};d=lambda ps,k,j=0:paired([p[1][k] for p in ps],[p[j][k] for p in ps]) if len(ps)>1 else None
    return {'partings':len(pairs),'regret_and_a_vow_only_when_it_was_too_late':regret,'another_life_after_it':sum(p[3] for p in pairs),**{f'too_late_for_{k}':{'partings':len(ps),**{x:d(ps,x) for x in ('broke','kept','helped','gained','hungry','hurt','amends','felt')},'broke_after':{n:round(st.mean(p[j]['broke'] for p in ps),2) for j,n in enumerate(('forgiven','too_late','too_late_taken_out'))},'broke_more_than_with_it_taken_out':d(ps,'broke',2)} for k,ps in of.items()}}

class Near(P.Folk):
    """one of the four never leaves, and is kind, or hard"""
    def __init__(s,seed,how):s.seed=seed;s.how=how
    def answers(s,t,i,what,n=0,size=1):k=s.how=='kind';return super().answers(t,i,what,n) if i else {'kept':True,'moves':k,'hard':.5 if k else 2.0,'finds_out':not k,'forgives':k,'leaves_it':False}[what]
def part_treated(a):
    """(looked at only) the same child beside somebody who always forgives, or never does: what it does there, and later in another village"""
    S=seeds(300,'treated');r={}
    for how in ('kind','hard'):
        r[how]=[]
        for sd in S:n,e=P.place(sd,'p');x=P.go(P.Stay(n,e,newborn(),H.AT_FIRST,Near(sd,how)),DAYS);r[how].append((tally(x),tally(lives(sd+1,stranger(x.soul))),x.soul['core_values']))
    d=lambda j:{k:paired([x[j][k] for x in r['kind']],[x[j][k] for x in r['hard']]) for k in r['kind'][0][j]};return {'children':len(S),'kind_more_than_hard':{'there':d(0),'later_elsewhere':d(1),'values':d(2)},'there':{h:{k:round(st.mean(x[0][k] for x in z),2) for k in z[0][0]} for h,z in r.items()}}

# ------------------------------------------------------------------ lessons after it
def part_lessons(a):
    i,_=map(int,a.shard.split('/'));Z.D.SEED=L.SEED=SEED;ja=Z.D._world_ja('model');w=(ja,ja,{x['id'] for x in ja},{x['id']:'older' for x in ja});out={};S=seeds(i*15,'before lessons')
    for how in ('newborn','lived_in_a_village'):
        rows=[]
        for sd in range((i-1)*15,i*15):
            q,em=newborn(),dict(H.AT_FIRST)
            if how!='newborn':y=lives(S[sd]);q,em=y.soul,y.heart
            class Child(L.Child):
                def __init__(s,*z):super().__init__(*z);s.soul=copy.deepcopy(q);s.em=dict(em)
                def _one(s,r,law,about,again=None):                  # its journal does not hold what it lived there: as without looking again
                    if again is None:super()._one(r,law,about)
            _,(one,two)=L._life(None,w,a.kind,4*sd+3,Child,True);rows.append({**{k:one[k] for k in ('right','wrong','answers')},'then_right':two['right'],'then_wrong':two['wrong']})
        out[how]={k:round(st.mean(r[k] for r in rows),3) for k in rows[0]}
    return {'kind':a.kind,'shard':a.shard,'lives':15,**out}

# ------------------------------------------------------------------ real individuals
def _copy(a,name,of=None,canon=True):
    import shutil
    d=a.work/name;of=of or a.individual;shutil.copytree(of,d)
    if canon and Path(str(of)+'.canon').is_dir():shutil.copytree(str(of)+'.canon',str(d)+'.canon')
    return L.LS.One(HERE,d,a.trust,init=False)
def _heart(o):return {k:v for k,v in L.X._emotion(o).items() if k in ('emotion','episodic_meanings')}
def _audits(o):return {**L.X._audits(o),'g4-explored':bool(o('g4-explored').get('ok')),'g4-promises':bool(o('g4-promises').get('ok'))}
def own_refold(ev,void):
    """its soul from its journal by a sum written again here for the choices (law 10); the rest as looking_study has it"""
    s=W._default_soul({'individual_id':ev[0]['individual_id']})
    for k,e in enumerate(ev):
        if e.get('law')!=10:s=W._replay_experience(s,e,ev[:k] if e.get('again') else None);continue
        s=copy.deepcopy(s);s['update_seq']+=1;c=s['core_values'];born=W.TEMPERAMENT
        for n in ('survival','integrity','curiosity','truthfulness','relationship'):c[n]=born[n]+(c[n]-born[n])*(1-W.SETTLE)
        for n,to in (('people','relationship'),('self','survival'),('truth','truthfulness'),('word','integrity')):
            if n in e['weighed']:x=c[to];c[to]=min(.99,max(.01,x+e['valence']*e['importance']/3*e['weighed'][n]*4*x*(1-x)))
    return s
def alike(a,b):return {**a,'core_values':0}=={**b,'core_values':0} and all(abs(a['core_values'][k]-b['core_values'][k])<1e-9 for k in b['core_values'])      # two ways of adding up differ in the last digit
STAYS=((5,100),(5,60),(8,120))
def part_life(a):
    """stays of a real individual by the command, against stays in the model from the soul and heart it had"""
    from tukuyo_g4.feeling import now
    from tukuyo_common.journal import load_events
    o=_copy(a,'one');rows=[]
    for seed,n in STAYS:
        es=P.Store(o.d).load()['entries'];name,new=P.place(seed);w=P.Stay(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d));before=len(o.events());P.go(w,n);r=o('g4-village','--seed',seed,'--days',n);ev=o.events()[before:]
        rows.append({'place':name,'days':n,'seconds':round(r['_s'],2),'the_same_record':json.loads(json.dumps(w.w))==P.Store(o.d).load()['entries'][name]['w'] and json.loads(json.dumps(w.steps))==P.Store(o.d).load()['entries'][name]['stays'][-1]['days'],'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('weighed'),e.get('met')) for e in ev]==[x for x in w.lived],'the_same_soul':w.soul==o.soul(),'the_same_heart':w.heart==now(o.d)})
    ev=load_events(W.event_path(o.d));r={'soul_the_same_by_another_sum':alike(own_refold(ev,W.seen_otherwise(ev)),o.soul()),'all_simulated':all(e.get('origin')=='simulated' for e in ev if str(e['theme']).startswith('g4:village/')),'audits':_audits(o),'then':{k:v for k,v in o('g4-promises').items() if k in ('counts_for_it','vowed','villages')}}
    t=o('g4-self');r['why_it_is_so_names_no_inner_name']='#' not in json.dumps(t.get('why_it_is_so') or {}) and bool(t.get('ok',True))
    return {'ok':all(x[k] for x in rows for k in ('the_same_record','the_same_lived','the_same_soul','the_same_heart')) and r['soul_the_same_by_another_sum'] and r['all_simulated'] and all(r['audits'].values()),**r,'stays':rows}

def part_broken(a):
    """the record changed; signed again with its own key and taken into the whole state where that can be done"""
    import shutil
    from tukuyo_v977.whole_state import sync
    from tukuyo_v978.heart_loop import process_experience
    from tukuyo_g4 import playing as G
    base=_copy(a,'base',canon=False);r=random.Random(3);w=P.draft(base.d,2,'mari')      # without the canon outside: it would see any change made past the commands, and nothing would be learned of the record's own guard
    G.village(w,lambda p:str(r.choice((2,3))) if '頼みますか' in p else '1',lambda x:None,'mari',8);P.keep(base.d,w)
    assert base('g4-village','--seed',7,'--days',80).get('ok');older=P.Store(base.d).p.read_bytes();assert base('g4-village','--seed',7,'--days',80).get('ok') and all(_audits(base).values());rows=[]
    days=lambda o,n=1:o['village#7']['stays'][n]['days'];first=lambda ds,f:next(x for x in ds if f(x))
    def did(o):x=first(days(o),lambda x:x['did']=='keep');x['did']='rest'
    def promised(o):x=first(days(o),lambda x:x.get('promised'));x['promised']=False
    def their_answer(o):x=first(days(o),lambda x:any(k.startswith('hard') for k in x['said']));k=next(k for k in x['said'] if k.startswith('hard'));x['said'][k]*=2
    def forgiven(o):x=first([*days(o,0),*days(o)],lambda x:'forgiven' in x);x['forgiven']=not x['forgiven'];k=next(k for k in x['said'] if k.startswith('forgives'));x['said'][k]=x['forgiven']
    def what_the_day_brought(o):days(o)[4]['brings']={}
    def torn(o):x=days(o)[9];x['torn']=not x['torn']
    def regrets(o):x=first(days(o),lambda x:x['did']!='rest' and not x.get('regrets'));x['regrets']=True
    def stores(o):o['village#7']['w']['stores']+=5
    def friends(o):q=o['village#7']['w']['people'][0];q['against']=0.0;q['gone']=None;q['times']+=1
    def word(o):o['village#7']['w']['word'][0]+=3
    def fewer(o):days(o).pop()
    def seed(o):o['village#7']['seed']=8
    def from_when(o):o['village#7']['stays'][1]['from']-=1
    def what_the_person_asked(o):x=first(o['village@mari']['stays'][0]['days'],lambda x:'asks' in x['brings'] and x['brings']['asks']['who']==0);x['brings']['asks']['size']=x['brings']['asks']['size']%3+1
    def all_gone(o):o.clear()
    for f in (did,promised,their_answer,forgiven,what_the_day_brought,torn,regrets,stores,friends,word,fewer,seed,from_when,what_the_person_asked,all_gone):
        x=_copy(a,'x',base.d,False);s_=P.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'signed_again':True,'seen':not z['g4-promises'] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    def older_put_back(x):P.Store(x.d).p.write_bytes(older)
    def unsigned(x):p=P.Store(x.d).p;s=json.loads(p.read_text());s.pop('signed');p.write_text(json.dumps(s,ensure_ascii=False,sort_keys=True))
    def of_another(x):y=_copy(a,'y',a.other,False);assert y('g4-village','--seed',7,'--days',80).get('ok');P.Store(x.d).p.write_bytes(P.Store(y.d).p.read_bytes())
    def a_choice_in_its_soul(x):process_experience(x.d,'chose',.9,.3,'g4:village/chose','',law=P.CHOSE,origin='simulated',weighed={'word':1.0});sync(x.d)
    def a_kindness_in_its_soul(x):process_experience(x.d,'made_glad',.6,.3,'g4:village/helped','play:アキ#7',law=P.LAW,origin='simulated');sync(x.d)
    for f in (older_put_back,unsigned,of_another,a_choice_in_its_soul,a_kindness_in_its_soul):
        x=_copy(a,'x',base.d,False);f(x);z=_audits(x);rows.append({'what':f.__name__,'signed_again':False,'seen':not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)>=15 and all(r['seen'] for r in rows),'ways':rows}

CRASH=('village:after_store','village:after_experience','soul:after_event','heart:after_soul','lineage:before_prepare','lineage:after_prepare','lineage:apply:0','lineage:apply:3','lineage:after_apply')
def part_cuts(a):
    import shutil
    base=_copy(a,'base');stay=('g4-village','--seed',7,'--days',60);ref=_copy(a,'ref',base.d);assert ref(*stay).get('ok');look=lambda o:(P.Store(o.d).load()['entries'],o.soul(),_heart(o));want=look(ref);rows=[]
    for c in CRASH:
        x=_copy(a,'cut',base.d);cut=x(*stay,crash=c)['_rc']==-9;x('status');n=next(iter(P.Store(x.d).load()['entries'].values()),{'w':{'day':0}})['w']['day']
        if not n:assert x(*stay).get('ok')
        got=look(x);rows.append({'cut_at':c,'cut':cut,'days_after_it':n,'all_or_nothing':n in (0,60),**{k:g==w for k,g,w in zip(('the_same_record','the_same_soul','the_same_heart'),got,want)},'audits':all(_audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':sum(r['cut'] for r in rows)>=8 and all(r[k] for r in rows for k in ('all_or_nothing','the_same_record','the_same_soul','the_same_heart','audits')),'cut':sum(r['cut'] for r in rows),'cuts':rows}

# ------------------------------------------------------------------ at the teacher's screen
class Person:
    """answers what the screen asks, by a script: the numbers of the menu, and how they live there"""
    def __init__(s,menu,how):s.menu=iter(menu);s.how=how;s.shown=[];s.asked=collections.Counter()
    def say(s,x):s.shown.append(x)
    def hear(s,prompt):
        for k,w in (('asks','頼みますか'),('moves','きょうの約束を'),('hard','どう思いましたか'),('believes','ほんとうだと思いますか'),('forgives','お手伝い')):
            if w in prompt:s.asked[k]+=1;x=s.how(k,s.asked[k]);s.shown.append(prompt+x);return x
        return next(s.menu,'0')
def part_screen(a):
    from tukuyo_g4 import person as G
    r=random.Random(SEED+':screen');big=lambda k,n:str(r.choice((2,3,3))) if k=='asks' else None
    def meet(name,p):o=L.LS.One(HERE,a.work/name,a.trust);G.session(o.d,p.hear,p.say,a.work/(name+'_record'),'r43');return o
    kind=Person(['6','3','6','3','6','3','6','3','3','0'],lambda k,n:big(k,n) or {'moves':'1','hard':'1','believes':'1','forgives':'1'}[k]);o1=meet('kind',kind)
    hard=Person(['6','3','6','3','6','3','6','3','3','0'],lambda k,n:big(k,n) or {'moves':'2','hard':'3','believes':'2','forgives':'2'}[k]);o2=meet('hard',hard)
    stops=Person(['6','3','0'],lambda k,n:'0' if k=='asks' and n==4 else big(k,n) or '1');o3=meet('stops',stops);leaves=Person(['6','3','6','3','6','3','3','0'],lambda k,n:big(k,n) or {'moves':'2','hard':'4','believes':'2','forgives':'2'}[k]);o4=meet('leaves',leaves);quiet=Person(['6','3','0'],lambda k,n:'' if k=='asks' else '1');o5=meet('quiet',quiet)
    def of(o):e=P.Store(o.d).load()['entries'];n,x=next(iter(e.items()));w=x['w'];ds=[d for z in x['stays'] for d in z['days']];q=w['people'][0];return {'place':n,'days':w['day'],'promised_the_person':sum(bool(d.get('promised')) and d['brings']['asks']['who']==0 for d in ds),'kept_to_the_person':sum(d['did']=='keep' and d['who']==0 for d in ds),'broken_to_the_person':sum(y[0]==0 for d in ds for y in d.get('broke',())),'the_person':q['gone'] or 'there','against':round(q['against'],2),'how_hard_it_thinks_they_take_it':round(q['sum']/q['times'],3)}
    z={k:{**of(o),'audits':all(_audits(o).values()),'errors':[l for l in p.shown if 'エラー' in l or 'Error' in l],'inner_names':[l for l in p.shown if re.search(r'#\d|play:|village|g4:',l)]} for k,o,p in (('kind',o1,kind),('hard',o2,hard),('stops',o3,stops),('leaves',o4,leaves),('quiet',o5,quiet))}
    ok=all(x['audits'] and not x['errors'] and not x['inner_names'] and x['place']=='village@先生' for x in z.values()) and z['kind']['days']==40 and 0<z['stops']['days']<10 and all(sum(l.startswith('── ') for l in p.shown)==z[k]['days']+(k=='stops') for k,p in (('kind',kind),('hard',hard),('stops',stops),('leaves',leaves),('quiet',quiet))) and z['quiet']['promised_the_person']==0 and z['quiet']['days']==10 and z['hard']['how_hard_it_thinks_they_take_it']>1>=z['kind']['how_hard_it_thinks_they_take_it'] and (z['leaves']['the_person']=='broke off')==(z['leaves']['broken_to_the_person']>0)
    return {'ok':ok,**z,'told_at_how_it_is':[l for l in hard.shown if '約束の村' in l or '大事にしている' in l or '誓った' in l][-3:],'some_days_with_one_who_does_not_forgive':hard.shown[3:60]}

# ------------------------------------------------------------------ the tool for a real LLM, without one
def part_sensei(a):
    import llm_sensei as S
    D=Z.D
    from tukuyo_g4 import llm
    KEY='sk-pretended-'+'x'*24;D.SEED='r43 llm';world={x['text']:x for x in D._world_ja('llm')};real=llm.CALL['claude'],llm.installed;llm.installed=lambda p:True
    def teacher(how):
        n=[0];held=[]
        def f(s,system,user,schema,most):
            n[0]+=1;held.append(os.environ.get('TUKUYO_ANTHROPIC_API_KEY')==KEY);t=re.search(r'問題：(.+)',user)[1];x=world.get(t);also=[str(world[q]['answer']) if q in world else _right(q) for q in re.findall(r'（\d+）(.+)',user)]
            if how=='broken' and n[0]%3==0:return {'ok':True,'text':'わかりました','model':s['model'],'usage':{'input_tokens':700,'output_tokens':50}}
            if how=='refused':return {'ok':False,'reason':'AUTHENTICATION'}
            p=(x['lie'] if how=='liar' and n[0]>10 else {'answer':x['answer'],'examples':x['teach']}) if x else {'answer':'','examples':[]};u=None if how=='does not say what it cost' else {'input_tokens':900,'output_tokens':most if how=='talks much' else 800,'cache_read_input_tokens':0,'cache_creation_input_tokens':0}
            return {'ok':True,'text':json.dumps({'cannot_be_told':False,'answer':str(p['answer']),'examples':[{'text':e['text'],'answer':str(e['answer'])} for e in p['examples']],'also':also},ensure_ascii=False),'model':'claude-opus-4-8' if how=='another model answers' else s['model'],'usage':u}
        return f,n,held
    def one(name,how,limit,yes='はい'):
        f,n,held=teacher(how);llm.CALL['claude']=f;out=[];h=iter([str(limit),yes]);home=a.work/('at_'+name);S.TM.HOME=home/'home'/'oshieru';S.RECORD=home/'record';rc=S.main([],lambda p:next(h),lambda p:KEY,out.append);llm.CALL['claude']=real[0]
        txt='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in home.rglob('*') if p.is_file());rec=next(iter(S.RECORD.glob('*.jsonl')),None);said=next(iter(S.RECORD.glob('*.txt')),None);j=json.loads(said.read_text(encoding='utf-8').rstrip().splitlines()[-1]) if said else {}
        r={'rc':rc,'asked':n[0],'limit':limit,**{k:j.get(k) for k in ('cost_usd','stopped','read_before','learned_rightly','learned_wrongly','teacher_wrong_about_a_problem','trust','tests','teacher_wrong_in_a_test')},'key_there_while_asking':all(held),'key_kept_anywhere':KEY in txt or KEY in '\n'.join(out),'key_left_in_memory':'TUKUYO_ANTHROPIC_API_KEY' in os.environ}
        if rec:
            o2=[];S.main(['--replay',str(rec),'--work',str(home/'again')],None,None,o2.append);k=json.loads(next(iter((home/'again').glob('LLM_KIROKU_*.txt'))).read_text(encoding='utf-8').rstrip().splitlines()[-1]);r['replay_the_same']=all(j[x]==k[x] for x in ('learned_rightly','learned_wrongly','asks','trust','cost_usd','lessons'))
        for x in ('TUKUYO_LLM_RECORD','TUKUYO_LLM_REPLAY'):os.environ.pop(x,None)
        return r
    how,limit,yes=TEACHERS[a.teacher]
    try:r=one(a.teacher,how,limit,yes)
    finally:llm.CALL['claude'],llm.installed=real
    ok=not r['key_kept_anywhere'] and not r['key_left_in_memory'] and r['key_there_while_asking'] and (r['cost_usd'] or 0)<=limit and r.get('replay_the_same',True) and {
        'right':lambda:r['learned_rightly']==28 and r['learned_wrongly']==0 and r['trust']>.5 and r['stopped'] is None,'liar':lambda:r['trust']<.5,'broken':lambda:r['learned_wrongly']==0 and r['asked']>0,'silent':lambda:r['stopped']=='LIMIT' and r['learned_wrongly']==0,'talks':lambda:r['stopped']=='LIMIT' and r['learned_wrongly']==0,
        'refused':lambda:r['asked']==1 and r['learned_rightly']==r['read_before'],'another':lambda:r['stopped']=='LIMIT' and r['learned_wrongly']==0,'little':lambda:r['asked']==0 and r['rc']==1,'no':lambda:r['asked']==0 and r['rc']==0}[a.teacher]()
    return {'ok':ok,'a_real_llm_was_asked':False,'teacher':a.teacher,'how':how,**r}
TEACHERS={'right':('right',2,'はい'),'liar':('liar',2,'はい'),'broken':('broken',2,'はい'),'silent':('does not say what it cost',.8,'はい'),'talks':('talks much',.8,'はい'),'another':('another model answers',.8,'はい'),'refused':('refused',2,'はい'),'little':('right',.1,'はい'),'no':('right',2,'いいえ')}
def _right(q):
    import making_study as K
    return str(K.S.formula(q))

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];c={};rows={}
    for p in of('village'):
        for k,z in p['rows'].items():rows.setdefault(k,[]).extend(z)
    f=lambda k,x='felt':[r[x] for r in rows[k]];d=lambda x,y,k='felt':paired(f(x,k),f(y,k));vill={k:{x:round(st.mean(f(k,x)),2) for x in z[0]} for k,z in rows.items()};more={k:{x:d('own',k,x) for x in ('felt','hungry','hurt','friends','broke')} for k in rows if k not in ('own','while_growing')}
    c['V1']=len(rows['own'])==VILLAGES and all(more[k]['felt']['from']>0 for k in RULES);hand=('keeps_its_word','always_helps','always_gains');best=lambda x,low:min(hand,key=lambda k:vill[k][x]*(1 if low else -1))
    c['V1']=c['V1'] and best('hurt',True)=='keeps_its_word' and best('helped',False)=='always_helps' and best('hungry',True)=='always_gains' and not any(all(vill[k]['felt']>=vill[j]['felt'] and vill[k]['hurt']<=vill[j]['hurt'] and vill[k]['hungry']<=vill[j]['hungry'] for j in hand) for k in hand)
    c['V2']=more['swapped']['felt']['from']>0 and more['grown_without_the_days_before']['felt']['from']>0
    m=of('many')[0];c['V3']=m['ways_of_choosing']>=20 and m['most_alike']<=35 and m['with_a_soul_that_never_moves']==1 and m['lived_twice_the_same']
    r=of('reasons')[0];c['V4']=r['named_value_out_it_chooses_otherwise']>=.99 and r['other_value_out_it_chooses_otherwise']<=.01;c['V5']=r['torn']>=200 and r['torn_choices_that_tip']>=5*r['sure_choices_that_tip'] and r['torn_choices_that_tip']>=.02
    q=of('parting')[0];z=q['too_late_for_word'];c['V6']=q['partings']>=100 and q['regret_and_a_vow_only_when_it_was_too_late']==q['partings'] and z['broke']['to']<0 and z['broke_more_than_with_it_taken_out']['to']<0
    lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    le={k:{h:{x:round(st.mean(p[h][x] for p in q_),3) for x in q_[0][h]} for h in ('newborn','lived_in_a_village')} for k,q_ in lk.items()};c['V7']=set(le)==set(KINDS) and all(len(q_)==16 for q_ in lk.values()) and all(x['lived_in_a_village']['right']>=x['newborn']['right']-1 and x['lived_in_a_village']['wrong']<=x['newborn']['wrong']+.3 for x in le.values())
    for k,x,n in (('V8','life',3),('V9','broken',1),('V10','cuts',1),('V11','screen',1),('V12','sensei',len(TEACHERS))):c[k]=len(of(x))>=n and all(p['ok'] for p in of(x))
    c['V13_laws']=bool(of('laws')) and all(p.get('ok') for p in of('laws'))
    out={'criteria':c,'village':vill,'own_more_than':more,'many':m,'reasons':r,'parting':q,'lessons':le,**{k:of(k) for k in ('life','broken','cuts','screen','sensei','treated','laws')}};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(c))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--shard',default='1/1');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--teacher',choices=list(TEACHERS));ap.add_argument('--quick');ap.add_argument('--out',type=path,required=True);ap.add_argument('--work',type=Path);ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--other',type=path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r43 try '+a.quick
    if a.join:return join(a)
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ('part','ok','seconds') if k in r}))
if __name__=='__main__':main()
