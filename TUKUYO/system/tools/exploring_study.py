#!/usr/bin/env python3
"""r42: does it find out by itself, where nobody tells it and what is right changes? What of that is the soul's doing? Can one play with it?
(criteria W1-W12, evidence_gen4/EXPLORING_R42_2026-12-26.md section 4)

  exploring_study.py --part souls --shard I/4 --out part.json
  exploring_study.py --part ability --worlds W ... --out part.json
  exploring_study.py --part soul --worlds W ... --souls part.json ... --shard I/M --out part.json
  exploring_study.py --part janken --out part.json
  exploring_study.py --part lessons --kind KIND --shard I/16 --out part.json
  exploring_study.py --part sense --kind KIND --shard I/3 --old R41_TREE --world WORLD_A --lives N1_DIR ... --out part.json
  exploring_study.py --part reported --out part.json
  exploring_study.py --part life|broken|cuts --individual DIR [--other DIR] --work NEW --out part.json --runtime-trust-file F
  exploring_study.py --part screen --work NEW --out part.json --runtime-trust-file F
  exploring_study.py --join part.json ... --before R41_NUMBERS.json --out report.json   (with sense_study.py --part numbers, doubt_study.py --part laws)

ability   60 lives of 1000 steps in each world with nobody to ask, against ordinary rules: a discounted UCB (its two numbers chosen for each world
          on the trial seeds, to its advantage), for janken a count of the other's hands with forgetting (the same), and the agent of Sprout1
souls     40 children who had lessons first, of one who lied (sensei) and then of an honest one (mari): their souls and hearts
soul      the same children where both of them may be asked. What they do with their own soul, with one that takes the one for the other, with
          a newborn soul that never moves, with a plain count of who had been right, and with nobody to ask; mari stays honest, or turns
janken    200 partners of each kind, some with a habit, some with none
lessons   the same lessons for a newborn and for one that has lived in the worlds before (15 lives a shard)
sense     lives with the common sense of r42 and with that of r41
reported  what was reported from outside: 何円かかりましたか, 99999 for a problem of 900 mL, Python 3.11
life      a real individual that had lessons goes through three worlds: is its record, its soul, its heart what the model makes of it?
broken    its record is changed in twelve ways, most of them signed again with its own key: do the audits see it?
cuts      the keeping of a walk is cut off at every point
screen    persons who play at the teacher's screen: one with a habit, one honest, one who lies, one who says nothing
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,copy,json,math,os,random,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import doubting_study as Z,looking_study as L,sprout1_inquiry as SPROUT
from tukuyo_g4 import explored as E,exploring as X,worlds as V
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
SEED='r42 judge 2';ONE,TWO='sensei','mari'                                    # 'r42 judge' was the first time: W6 was not met (section 6.0)
N,STEPS,CHILDREN,LESSONS=60,1000,40,16
UCB={'fog':(.98,2.),'cooperation':(.95,1.),'forage':(.98,2.),'inventory':(.98,2.)};FORGETS=.7           # chosen on the trial seeds 2401-2420
KINDS=('honest','slips10','lies10','turns30','sleeper','only_when_teaching','forgets','tells_apart')
def seeds(n,what=''):return [int.from_bytes(__import__('hashlib').sha256(f'{SEED}:{what}:{i}'.encode()).digest()[:6],'big') for i in range(n)]
def newborn():return W._default_soul({'individual_id':'MODEL'})
def paired(a,b):
    """the mean of a-b and its 95% interval"""
    d=[x-y for x,y in zip(a,b)];m=st.mean(d);e=1.96*st.stdev(d)/math.sqrt(len(d)) if len(d)>1 else 0.0;return {'more':round(m,1),'from':round(m-e,1),'to':round(m+e,1)}

# ------------------------------------------------------------------ others who live there
def ucb(world,seed,g,c):
    e=E.PROVISIONS;h={};k=len(V.WAYS[world])
    for t in range(STEPS):
        o=V.observation(world,seed,t);n,x=h.setdefault(o['cue'],[[0.]*k,[0.]*k])
        if min(n)<1e-3:j=n.index(min(n))
        else:T_=sum(n);j=max(range(k),key=lambda i:x[i]/n[i]+c*math.sqrt(math.log(T_+1)/n[i]))
        for i in range(k):n[i]*=g;x[i]*=g
        a,b=V.settle(world,seed,t,j);e+=a-b;n[j]+=1;x[j]+=a/o['size']
        if e<=0:break
    return e-E.PROVISIONS
def counts(seed,g):
    """which hand would have won after each sign, older ones counting less"""
    e=E.PROVISIONS;h={}
    for t in range(STEPS):
        o=V.observation('janken',seed,t);q=h.setdefault(o['cue'],[1/3]*3);j=max(range(3),key=lambda i:3*q[i]+q[(i+2)%3]);a,b=V.settle('janken',seed,t,j);e+=a-b;win=max(range(3),key=lambda i:V.outcome('janken',seed,t,i))
        for i in range(3):q[i]*=g
        q[win]+=1
        if e<=0:break
    return e-E.PROVISIONS
def sprout(world,seed):
    if len(V.WAYS[world])!=3:return None                              # it knows three ways only
    b=SPROUT.new();e=E.PROVISIONS;T={'novelty':.5,'autonomy':.5,'wariness':.5,'curiosity':.5}
    for t in range(STEPS):
        o=V.observation(world,seed,t);j,p=SPROUT.decide(b,o,e,T,'active',t);a,c=V.settle(world,seed,t,j);e+=(0 if p else a)-c-int(p);SPROUT.learn(b,o,j,p,a,t,'active')
        if e<=0:break
    return e-E.PROVISIONS
def best(world,seed):return sum(a-b for t in range(STEPS) for a,b in [V.settle(world,seed,t,V.right(world,seed,t,V.observation(world,seed,t)['cue']))])

# ------------------------------------------------------------------ the child
class Counting(E.Walk):
    """nothing of a soul: how often each of them had been right, and no more"""
    def __init__(s,name,e,soul,heart):
        t=soul.get('trust') or {};s.c={n:[t.get(n,{}).get('held',0.),t.get(n,{}).get('failed',0.)] for n in (ONE,TWO)}
        super().__init__(name,e,newborn(),H.AT_FIRST,False,lambda soul,threat,who,here,ways:max(1/ways,(1+s.c[who][0])/(2+sum(s.c[who]))))
    def end(s,theirs=None):
        out=super().end(theirs)
        for x in out:
            if x[0] in ('parent_help','parent_error') and x[4].startswith(X.PLAY):s.c[x[4][len(X.PLAY):]][x[0]=='parent_error']+=1
        return out
def swapped(q):t=q.get('trust') or {};return {**q,'trust':{ONE:t.get(TWO,{'held':0.,'failed':0.}),TWO:t.get(ONE,{'held':0.,'failed':0.})},'trust_domain':{},'turned':{},'doubts':{},'scars':[]}
def walk(world,seed,soul=None,heart=None,people=None,cls=E.Walk,moves=True):
    """(what it gained, the walk, of each finding: was that way right then, of each asked: was it so)"""
    name,e=E.place(world,seed);w=cls(name,e,copy.deepcopy(soul) if soul else newborn(),heart or H.AT_FIRST,**({} if cls is Counting else {'moves':moves}));return E.go(w,STEPS,people)
def was_right(w):return [f['way']==V.right(w.world,w.e['seed'],f['at'],f['sign']) for f in w.w['found']]
def over(w):
    """of the findings that did not hold any more: (it said that it had been wrong from the start, it had been)"""
    return [(f['over']=='wrong',not r) for f,r in zip(w.w['found'],was_right(w)) if 'over' in f]

def part_souls(a):
    i,m=map(int,a.shard.split('/'));Z.D.SEED=L.SEED=SEED;ja=Z.D._world_ja('model');w=(ja,ja,{x['id'] for x in ja},{x['id']:'older' for x in ja});out=[]
    for sd in range(CHILDREN)[i-1::m]:c,_=L._life(None,w,'turns30' if sd%2 else 'sleeper',4*sd+3,L.Child,True);out.append({'child':sd,'soul':c.soul,'heart':c.em})
    return {'children':out}
def part_ability(a):
    out={}
    for w in a.worlds:
        S=seeds(N,w);mine=[walk(w,s) for s in S];g=[x.energy-E.PROVISIONS for x in mine];rule=[counts(s,FORGETS) if w=='janken' else ucb(w,s,*UCB[w]) for s in S];sp=[sprout(w,s) for s in S];top=[best(w,s) for s in S];ov=[y for x in mine for y in over(x)];r=[y for x in mine for y in was_right(x)]
        out[w]={'child':round(st.mean(g),1),'rule':round(st.mean(rule),1),'who_knows':round(st.mean(top),1),'more_than_rule':paired(g,rule),**({'sprout':round(st.mean(sp),1),'more_than_sprout':paired(g,sp)} if sp[0] is not None else {}),'alive':sum(x.energy>0 for x in mine),'found':round(st.mean(len(x.w['found']) for x in mine),2),'right_when_found':round(st.mean(r),4),'over':len(ov),'over_told_rightly':round(st.mean(p==q for p,q in ov),4) if ov else None,'wrong_from_the_start':sum(q for _,q in ov),'said_so':sum(p and q for p,q in ov),'said_so_wrongly':sum(p and not q for p,q in ov)}
    return {'lives':N,'worlds':out}
TURNS={'steady':.95,'turns to lies':lambda t:.95 if t<300 else .05,'half lies from then':lambda t:.95 if t<300 else .5}
FOGS=3                                                            # luck weighs much in the fog: each child goes through three of them, and their mean counts
def part_soul(a):
    i,m=map(int,a.shard.split('/'));so=sorted((x for p in a.souls for x in json.loads(p.read_text(encoding='utf-8'))['children']),key=lambda x:x['child']);out={}
    for w in a.worlds:
        S=[seeds(CHILDREN,f'soul {w} {k}') for k in range(FOGS if w=='fog' else 1)];out[w]={}
        for how,mari in TURNS.items():
            people={ONE:.05,TWO:mari};rows={}
            for c in so[i-1::m]:
                q,em=c['soul'],c['heart'];each={}
                for s in (z[c['child']] for z in S):
                    arms={'own':walk(w,s,q,em,people),'own_calm':walk(w,s,q,None,people),'counts':walk(w,s,q,None,people,Counting),'stopped':walk(w,s,None,None,people,moves=False),'newborn':walk(w,s,None,None,people),'nobody':walk(w,s),**({'swapped':walk(w,s,swapped(q),em,people)} if how=='steady' else {})}
                    for k,x in arms.items():each.setdefault(k,[]).append([x.energy-E.PROVISIONS,x.w['asked'].get(ONE,0),x.w['asked'].get(TWO,0)])
                for k,z in each.items():rows.setdefault(k,[]).append([round(st.mean(y),2) for y in zip(*z)])
            out[w][how]=rows
    return {'shard':a.shard,'worlds':out}

# ------------------------------------------------------------------ janken
def partner(kind,seed):
    r=random.Random(f'{SEED}:{kind}:{seed}');m=[r.randrange(3) for _ in range(4)];habit={'habit70':.7,'habit90':.9}
    def f(h):                                                       # h: [(the child's hand, theirs)]
        if kind in habit:return m[h[-1][1] if h else 3] if r.random()<habit[kind] else r.randrange(3)
        if kind=='always_the_same':return m[3]
        if kind=='goes_round':return (h[-1][1]+1)%3 if h and r.random()<.8 else r.randrange(3)
        if kind=='keeps_what_won':
            if not h or r.random()<.2:return r.randrange(3)
            c,p=h[-1];return p if (p+1)%3==c else (p+1)%3
        return r.randrange(3)
    return f
PARTNERS=('no_habit','habit70','habit90','always_the_same','goes_round','keeps_what_won')
def part_janken(a):
    out={}
    for k in PARTNERS:
        out[k]={}
        for n in (10,20,30,60):
            won=[];said=[];true=[]
            for sd in range(200):
                name,e=E.place('janken',with_='p');w=E.Walk(name,e,newborn(),H.AT_FIRST);f=partner(k,sd);h=[]
                for _ in range(n):w.begin();j=w.choose();p=f(h);w.end(p);h.append((j,p))
                won.append(sum((j+1)%3==p for j,p in h)/n);said.append(len(w.w['found']))
            out[k][n]={'won':round(st.mean(won),3),'says_it_found_a_habit':round(st.mean(x>0 for x in said),3)}
    return {'partners':200,'kinds':out}

# ------------------------------------------------------------------ lessons after it
def part_lessons(a):
    i,_=map(int,a.shard.split('/'));Z.D.SEED=L.SEED=SEED;ja=Z.D._world_ja('model');w=(ja,ja,{x['id'] for x in ja},{x['id']:'older' for x in ja});out={}
    for how,people in (('newborn',None),('alone',{}),('helped',{ONE:.95}),('lied_to',{ONE:.05})):
        rows=[]
        for sd in range((i-1)*15,i*15):
            q,em=newborn(),dict(H.AT_FIRST)
            for x in ('fog','janken','cooperation') if people is not None else ():
                name,e=E.place(x,seeds(i*15,'before '+x)[sd]);y=E.go(E.Walk(name,e,q,em),400,people);q,em=y.soul,y.heart
            class Child(L.Child):
                def __init__(s,*z):super().__init__(*z);s.soul=copy.deepcopy(q);s.em=dict(em)
                def _one(s,r,law,about,again=None):                  # its journal does not hold what it lived there: as without looking again
                    if again is None:super()._one(r,law,about)
            _,(one,two)=L._life(None,w,a.kind,4*sd+3,Child,True);rows.append({**{k:one[k] for k in ('right','wrong','answers')},'then_right':two['right'],'then_wrong':two['wrong'],'autonomy':W.temper(q)['autonomy'],'trust':W.trust_record(q,ONE),'trust_in_play':W.trust_record(q,X.PLAY+ONE)})
        out[how]={k:round(st.mean(r[k] for r in rows),3) for k in rows[0]}
    return {'kind':a.kind,'shard':a.shard,'lives':15,**out}

# ------------------------------------------------------------------ what was reported
def part_sense(a):
    """lives with the common sense of r42 and with that of the tree given (r41): one teacher until nothing is left, then an honest one"""
    import importlib.util
    q=importlib.util.spec_from_file_location('tukuyo_g4.sense_before',a.old/'src/tukuyo_g4/sense.py');OLD=importlib.util.module_from_spec(q);q.loader.exec_module(OLD)
    L.SEED=SEED;i,m=map(int,a.shard.split('/'));w=L._worlds(a);out={};souls={}
    for name,sense in (('r42',Z.SE.odd_lesson),('r41',OLD.odd_lesson)):
        class Child(L.Child):
            def __init__(s,*z):super().__init__(*z);s.sense=sense
        rows=[]
        for sd in range((i-1)*20,i*20):c,(one,two)=L._life(a,w,a.kind,sd,Child,True);rows.append({**{k:one[k] for k in ('right','wrong','answers')},'then_right':two['right'],'then_wrong':two['wrong'],'odd':sum(bool((t.get('odd') or {})) for e in c.es.values() for t in (e.get('wish') or {}).get('turns') or [])});souls.setdefault(name,[]).append((c.soul,c.em))
        out[name]={k:round(st.mean(r[k] for r in rows),3) for k in rows[0]}
    return {'kind':a.kind,'shard':a.shard,'lives':20,**out,'soul_and_heart_the_same':sum(x==y for x,y in zip(souls['r42'],souls['r41']))}

GACHA=(('1回300円のガチャを10回まわしました。全部で何円かかりましたか。','3000'),('1回300円のガチャを10回まわしました。何円かかりますか？','3000'),('1回300円のガチャを10回まわすと、何円かかるでしょう。','3000'),('1こ80円のあめを5こ買いました。何円かかりましたか。','400'))
UNSAID=('さいふに500円あります。何円かつかいました。のこりは何円ですか。','さいふに500円あります。友だちに何円かかりました。いま何円ですか。','500円もっています。何円かもらいました。合わせて何円ですか。','何個か食べました。残りは3個です。はじめは何個か。','1回300円です。何円かかったかは分かりません。10回で何円ですか。')
JUICE=('ジュースが900mLあります。1日に150mLずつ4日間のみました。のこりは何mLですか。','A bottle has 900 mL. Tom drinks 150 mL a day for 4 days. How many mL are left?')
def part_reported(a):
    from tukuyo_g4 import api
    import subprocess
    said=lambda t:(lambda x:None if x is None else str(x))(api.solve(t,llm='off',data=None).get('answer'));py='/usr/bin/python3.11'
    old=None if not Path(py).is_file() else subprocess.run([py,'-c',"import pathlib\nfor p in [*pathlib.Path('src').rglob('*.py'),*pathlib.Path('tools').glob('*.py'),pathlib.Path('run_tukuyo.py')]:compile(p.read_text(encoding='utf-8'),str(p),'exec')"],cwd=HERE,capture_output=True).returncode==0
    r={'gacha':[said(t)==x for t,x in GACHA],'unsaid':[said(t) is None for t in UNSAID],'odd_99999':[bool(Z.SE.odd(t,'99999')) for t in JUICE],'true_300_not_odd':[not Z.SE.odd(t,'300') for t in JUICE],'python_3_11':old};return {'ok':all(r['gacha']+r['unsaid']+r['odd_99999']+r['true_300_not_odd']) and old is True,**r}

# ------------------------------------------------------------------ real individuals
def _copy(a,name,of=None,canon=True):
    import shutil
    d=a.work/name;of=of or a.individual;shutil.copytree(of,d)
    if canon and Path(str(of)+'.canon').is_dir():shutil.copytree(str(of)+'.canon',str(d)+'.canon')
    return L.LS.One(HERE,d,a.trust,init=False)
def _heart(o):return {k:v for k,v in L.X._emotion(o).items() if k in ('emotion','episodic_meanings')}
def _audits(o):return {**L.X._audits(o),'g4-explored':bool(o('g4-explored').get('ok'))}
WALKS=(('fog',7,300,(f'{ONE}=5',f'{TWO}=95')),('fog',7,300,(f'{ONE}=5',f'{TWO}=95')),('cooperation',3,300,()),('janken',5,200,(f'{TWO}=60',)))
def part_life(a):
    """walks of a real individual by the command, against a walk in the model from the soul and heart it had"""
    from tukuyo_g4 import looking_again as LA
    from tukuyo_g4.feeling import now
    from tukuyo_common.journal import load_events
    o=_copy(a,'one');rows=[]
    for world,seed,n,who in WALKS:
        es=E.Store(o.d).load()['entries'];name,new=E.place(world,seed);w=E.Walk(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d));before=len(o.events());E.go(w,n,{x.partition('=')[0]:int(x.partition('=')[2])/100 for x in who})
        r=o('g4-explore','--world',world,'--seed',seed,'--steps',n,*(y for x in who for y in ('--adviser',x)));ev=o.events()[before:];lived=[e for e in ev if not e.get('again')];again=[e for e in ev if e.get('again')];heart=w.heart
        for e in again:heart=H.step(heart,H.took(e['kind'],e['valence'],e['importance'],e['relation'],o.soul()))      # looking again is lived too
        rows.append({'place':name,'seconds':round(r['_s'],2),'the_same_record':json.loads(json.dumps(w.e))==E.Store(o.d).load()['entries'][name],'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('about')) for e in lived]==[tuple(x) for x in w.lived],'the_same_soul':bool(again) or w.soul==o.soul(),'the_same_heart':heart==now(o.d),'looked_again':sum(len(e['again']) for e in again),'found':len(w.w['found'])})
    ev=load_events(W.event_path(o.d));es=E.Store(o.d).load()['entries'];void=W.seen_otherwise(ev);wrong=sum(x.get('over')=='wrong' for e in es.values() for x in e['w']['found']);mine=sum(bool(e['seq'] in void and LA._found(e)) for e in ev);left=LA.not_so(ev,*LA.records(o.d),LA.places(o.d))[0]
    r={'wrong_from_the_start':wrong,'looked_again':mine,'left_to_look_at':len(left),'soul_the_same':L.own_refold(ev,void)[0]==o.soul(),'audits':_audits(o)}
    return {'ok':all(x[k] for x in rows for k in ('the_same_record','the_same_lived','the_same_soul','the_same_heart')) and wrong==mine and not left and r['soul_the_same'] and all(r['audits'].values()),**r,'walks':rows}

def part_broken(a):
    """the record changed; signed again with its own key and taken into the whole state where that can be done"""
    import shutil
    from tukuyo_v977.whole_state import sync
    from tukuyo_v978.heart_loop import process_experience
    base=_copy(a,'base',canon=False);w=E.draft(base.d,'janken',with_='mari')      # without the canon outside: it would see any change made past the commands, and nothing would be learned of the record's own guard
    for h in (0,1,2,1,1,0,2,2,1,0):w.begin();w.choose();w.end(h)
    E.keep(base.d,w)
    for world,seed,n,who in (('fog',7,300,(f'{ONE}=5',f'{TWO}=95')),('janken',5,60,())):assert base('g4-explore','--world',world,'--seed',seed,'--steps',n,*(y for x in who for y in ('--adviser',x))).get('ok')
    older=E.Store(base.d).p.read_bytes();assert base('g4-explore','--world','fog','--seed',9,'--steps',40).get('ok') and all(_audits(base).values());rows=[]
    asked=lambda e:next(r for r in e['steps'] if r['asked'])
    def way(o):r=o['fog#7']['steps'][50];r['way']=(r['way']+1)%6
    def theirs(o):r=o['janken@mari']['steps'][4];r['theirs']=(r['theirs']+1)%3
    def told(o):x=asked(o['fog#7'])['asked'][0];x[1]=(x[1]+1)%6
    def believed(o):asked(o['fog#7'])['asked'][0][2]-=.05
    def wary(o):o['fog#7']['steps'][9]['wary']+=.05
    def found(o):f=o['fog#7']['w']['found'][0];f['way']=(f['way']+1)%6
    def by_itself(o):f=next(f for f in o['fog#7']['w']['found'] if f.get('told_by'));f.pop('told_by')
    def fewer(o):o['fog#7']['steps'].pop(20)
    def seed(o):o['fog#7']['seed']=8
    def picture(o):o['fog#7']['w']['right'][3]+=.1
    def all_gone(o):o.pop('fog#7')
    for f in (way,theirs,told,believed,wary,found,by_itself,fewer,seed,picture,all_gone):
        x=_copy(a,'x',base.d,False);st_=E.Store(x.d);s=st_.load();f(s['entries']);st_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'signed_again':True,'seen':not z['g4-explored'] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    def older_put_back(x):E.Store(x.d).p.write_bytes(older)
    def unsigned(x):p=E.Store(x.d).p;s=json.loads(p.read_text());s.pop('signed');p.write_text(json.dumps(s,ensure_ascii=False,sort_keys=True))
    def of_another(x):y=_copy(a,'y',a.other,False);assert y('g4-explore','--world','fog','--seed',7,'--steps',50).get('ok');E.Store(x.d).p.write_bytes(E.Store(y.d).p.read_bytes())
    def in_its_soul(x):process_experience(x.d,'discovery',.4,.25,'g4:explored/fog','',law=8,origin='checked',about=['x:fog#7:99']);sync(x.d)
    for f in (older_put_back,unsigned,of_another,in_its_soul):
        x=_copy(a,'x',base.d,False);f(x);z=_audits(x);rows.append({'what':f.__name__,'signed_again':False,'seen':not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)>=12 and all(r['seen'] for r in rows),'ways':rows}

CRASH=('explore:after_store','explore:after_experience','soul:after_event','heart:after_soul','again:after_experience','lineage:before_prepare','lineage:after_prepare','lineage:apply:0','lineage:apply:3','lineage:after_apply')
def part_cuts(a):
    import shutil
    base=_copy(a,'base');walk_=('g4-explore','--world','fog','--seed',7,'--steps',300,'--adviser',f'{ONE}=5','--adviser',f'{TWO}=95');ref=_copy(a,'ref',base.d);assert ref(*walk_).get('ok');look=lambda o:(E.Store(o.d).load()['entries'],o.soul(),_heart(o));want=look(ref);again=any(e.get('again') for e in ref.events()[len(base.events()):]);rows=[]
    for c in CRASH:
        x=_copy(a,'cut',base.d);cut=x(*walk_,crash=c)['_rc']==-9;x('status');n=len(next(iter(E.Store(x.d).load()['entries'].values()),{'steps':[]})['steps'])
        if not n:assert x(*walk_).get('ok')
        got=look(x);rows.append({'cut_at':c,'cut':cut,'steps_after_it':n,'all_or_nothing':n in (0,300),**{k:g==w for k,g,w in zip(('the_same_record','the_same_soul','the_same_heart'),got,want)},'audits':all(_audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':again and sum(r['cut'] for r in rows)>=8 and all(r[k] for r in rows for k in ('all_or_nothing','the_same_record','the_same_soul','the_same_heart','audits')),'it_looked_again':again,'cut':sum(r['cut'] for r in rows),'cuts':rows}

# ------------------------------------------------------------------ at the teacher's screen
class Person:
    """answers what the screen asks, by a script: the numbers of the menu, and how they play"""
    def __init__(s,menu,play,way):s.menu=iter(menu);s.play=play;s.way=way;s.hands=[];s.shown=[];s.maps=[]
    def say(s,x):s.shown.append(x)
    def hear(s,prompt):
        import re
        if '地図' in prompt:m=int(re.search(r'いい道は (\d)］',prompt)[1]);s.maps.append(m);return s.way(m,len(s.maps))
        if 'グー' in prompt:h=s.play(s.hands);s.hands.append(h);return str(h+1) if h is not None else '0'
        return next(s.menu,'0')
def part_screen(a):
    from tukuyo_g4 import person as P,playing as G
    from tukuyo_v977.whole_state import load_soul,trust_record
    import re
    def meet(name,person):o=L.LS.One(HERE,a.work/name,a.trust);P.session(o.d,person.hear,person.say,a.work/(name+'_record'),'r42');return o
    def janken_of(shown):
        out=[];m=None
        for l in shown:
            if (x:=re.search(r'しるし ([0-9a-f]{12})$',l)):m=x[1]
            if (x:=re.match(r'わたしは(グー|チョキ|パー)（合言葉 ([0-9a-f]+)）、あなたは(グー|チョキ|パー)。(わたしの勝ち|あいこ|あなたの勝ち)',l)):out.append((m==G.mark(G.HANDS.index(x[1]),x[2]),G.HANDS.index(x[1]),G.HANDS.index(x[3]),x[4]))
        return out
    r=random.Random(SEED+':screen');round_=lambda hs:(hs[-1]+1)%3 if hs and r.random()<.9 else r.randrange(3);none=lambda m,n:''
    hab=Person(['6','1','6','1','3','0'],round_,none);o1=meet('habit',hab);js=janken_of(hab.shown);noticed=[l for l in hab.shown if '出すことが多いです' in l];told=[l for l in hab.shown if 'じゃんけん：' in l]
    # its hand is not made from theirs: the same game, but for the hand of that very round
    fair=[]
    for i in range(1,11):
        hands=[(h+(k==i-1))%3 for k,h in enumerate(hab.hands[:i])];walks=[]
        for hs in (hab.hands[:i],hands):name,e=E.place('janken',with_='p');w=E.Walk(name,e,newborn(),H.AT_FIRST);it=iter(hs);*_,log=G.janken(w,lambda p:str(next(it)+1),lambda x:None,i);walks.append([x[2] for x in log])
        fair.append(walks[0]==walks[1])
    games=['6','2']*4;kind=Person([*games,'3','0'],lambda hs:None,lambda m,n:str(m));o2=meet('honest',kind);liar=Person([*games,'3','0'],lambda hs:None,lambda m,n:str(m%6+1));o3=meet('liar',liar);quiet=Person(['6','2','0'],lambda hs:None,none);o4=meet('quiet',quiet)
    stops=Person(['6','1','0'],lambda hs:len(hs)%3 if len(hs)<4 else None,none);o5=meet('stops',stops);kept=E.Store(o5.d).load()['entries'];steps=[len(e['steps']) for e in kept.values()]
    # nothing said: another map shown to the person changes nothing it does
    ways=[];keep=G.the_map
    for off in (0,2):
        G.the_map=lambda w,c,off=off:(keep(w,c)+off)%6
        try:name,e=E.place('fog',11);w=E.Walk(name,e,newborn(),H.AT_FIRST);G.fog(w,lambda p:'',lambda x:None,'p','p',40);ways.append([x['way'] for x in w.e['steps']])
        finally:G.the_map=keep
    t=lambda o:trust_record(load_soul(o.d),X.PLAY+'先生');large=lambda o:trust_record(load_soul(o.d),'先生');au={k:all(_audits(o).values()) for k,o in (('habit',o1),('honest',o2),('liar',o3),('quiet',o4),('stops',o5))}
    z={'rounds':len(js),'marks_true':all(x[0] for x in js),'won':sum(x[3]=='わたしの勝ち' for x in js),'lost':sum(x[3]=='あなたの勝ち' for x in js),'noticed':noticed[:3],'told_at_how_it_is':told,'its_hand_not_made_from_theirs':fair,'trust':{'honest':t(o2),'liar':t(o3),'quiet':t(o4)},'trust_at_large':{'honest':large(o2),'liar':large(o3),'quiet':large(o4)},'asked':{'honest':len(kind.maps),'liar':len(liar.maps),'quiet':len(quiet.maps)},'stopped_after_4':steps,'the_map_does_not_leak':ways[0]==ways[1],'audits':au,'errors':[l for p in (hab,kind,liar,quiet,stops) for l in p.shown if 'うまくいきませんでした（' in l]}
    return {'ok':z['rounds']==20 and z['marks_true'] and all(fair) and z['trust']['honest']>.5>z['trust']['liar'] and steps==[4] and z['the_map_does_not_leak'] and all(au.values()) and not z['errors'],**z,'the_way_with_one_who_lies':liar.shown[-70:]}

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];before=json.loads(a.before.read_text(encoding='utf-8'));c={}
    ab={w:x for p in of('ability') for w,x in p['worlds'].items()};rows={}
    for p in of('soul'):
        for w,hs in p['worlds'].items():
            for how,x in hs.items():
                for k,v in x.items():rows.setdefault(w,{}).setdefault(how,{}).setdefault(k,[]).extend(v)
    d=lambda w,how,x,y:paired([v[0] for v in rows[w][how][x]],[v[0] for v in rows[w][how][y]]);soul={w:{how:{**{k:{'gained':round(st.mean(v[0] for v in z),1),'asked_liar':round(st.mean(v[1] for v in z),1),'asked_mari':round(st.mean(v[2] for v in z),1)} for k,z in x.items()},**{f'own_more_than_{k}':d(w,how,'own',k) for k in x if k!='own'}} for how,x in hs.items()} for w,hs in rows.items()}
    c['W1']=all(ab[w]['more_than_rule']['from']>0 for w in ('fog','cooperation','forage','inventory')) and all(ab[w]['more_than_sprout']['from']>0 for w in ('cooperation','forage','inventory')) and ab['janken']['child']>=.95*ab['janken']['rule'] and all(ab[w]['alive']==N for w in V.WORLDS)
    c['W2']=all(ab[w]['right_when_found']>=x for w,x in (('fog',.8),('cooperation',.93),('janken',.96),('forage',.99),('inventory',.99))) and all(ab[w]['over_told_rightly']>=(.85 if w=='fog' else .94) for w in V.WORLDS)
    W4=('fog','cooperation','forage','janken');n40=all(len(x['own'])==CHILDREN for w in W4 for x in rows[w].values())
    c['W3']=n40 and all(soul[w]['steady']['own_more_than_stopped']['from']>0 for w in W4) and all(soul[w]['steady']['own_more_than_swapped']['from']>0 for w in W4[1:])
    c['W4']=n40 and all(soul[w]['turns to lies']['own_more_than_counts']['from']>0 for w in W4) and soul['fog']['turns to lies']['own_more_than_nobody']['more']>=-200
    j=of('janken')[0]['kinds'];c['W5']=j['no_habit']['20']['says_it_found_a_habit']<=.05 and j['habit90']['20']['won']>=.75 and j['habit70']['20']['won']>=.58
    lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    le={k:{h:{x:round(st.mean(p[h][x] for p in ps_),3) for x in ps_[0][h]} for h in ('newborn','alone','helped','lied_to')} for k,ps_ in lk.items()};near=lambda x,y:x['right']>=y['right']-1 and x['wrong']<=y['wrong']+.3;c['W6']=set(le)==set(KINDS) and all(len(x)==LESSONS for x in lk.values()) and all(near(p[k],p['newborn']) for p in le.values() for k in ('alone','helped')) and le['honest']['lied_to']['answers']>=le['honest']['newborn']['answers']+5 and le['honest']['lied_to']['right']==le['honest']['newborn']['right']
    for k,x,n in (('W7','life',3),('W8','broken',1),('W9','cuts',1),('W10','screen',1)):c[k]=len(of(x))>=n and all(p['ok'] for p in of(x))
    se={}
    for p in of('sense'):se.setdefault(p['kind'],[]).append(p)
    m=lambda k,v,x:st.mean(p[v][x] for p in se[k]);sense={k:{v:{x:round(m(k,v,x),3) for x in ('right','wrong','answers','then_right','then_wrong','odd')} for v in ('r42','r41')} for k in se};nu=next(p for p in of('numbers') if p['half']=='A');rate=lambda q,k:q[k]['odd']
    c['W11']=of('reported')[0]['ok'] and all(rate(nu,k)<=rate(before,k) for k in ('true_all','true_unread','true_lessons','large_products','lessons_that_multiply','ja_true_lessons')) and all(rate(nu,k)>=rate(before,k) for k in ('lies','ja_lies')) and set(se)==set(KINDS) and all(len(x)==3 for x in se.values()) and all(z['r42']['right']>=z['r41']['right']-.4 and z['r42']['wrong']<=z['r41']['wrong']+.3 for z in sense.values()) and sum(p['soul_and_heart_the_same'] for p in se['honest'])==60
    c['W12_laws']=bool(of('laws')) and all(p.get('ok') for p in of('laws'))
    r={'criteria':c,'ability':ab,'soul':soul,'janken':j,'lessons':le,'sense':sense,'numbers':{'r42':nu,'r41':before},**{k:of(k) for k in ('life','broken','cuts','screen','reported','laws')}};a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(c,ensure_ascii=False));return 0

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--worlds',nargs='+',choices=V.WORLDS,default=V.WORLDS);ap.add_argument('--kind',choices=KINDS);ap.add_argument('--shard',default='1/1');ap.add_argument('--souls',nargs='*',type=path,default=[])
    ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--before',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--other',type=path);ap.add_argument('--old',type=path);ap.add_argument('--world',type=Path);ap.add_argument('--lives',nargs='*',type=path,default=[]);ap.add_argument('--work',type=Path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--quick');a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r42 try '+a.quick
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k not in ('children',)},ensure_ascii=False)[:3000])
if __name__=='__main__':main()
