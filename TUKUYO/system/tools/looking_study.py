#!/usr/bin/env python3
"""r41: does it look again at what it had been glad to have learned, when that was not so? Does what it lived make what it is, and what
of all this is the soul's doing? (criteria V1-V11, evidence_gen4/LOOKING_AGAIN_R41_2026-12-26.md section 4)

  looking_study.py --part gate|words --out part.json [--old TREE]
  looking_study.py --part reported|screen --work NEW --out part.json --runtime-trust-file F
  looking_study.py --part whole --kind KIND --shard I/3 --world WORLD_A --lives N1_DIR ... --out part.json
  looking_study.py --part cause --shard I/4 --world WORLD_A --lives N1_DIR ... --out part.json
  looking_study.py --part without_a_soul --kind KIND --shard I/3 --world WORLD_A --lives N1_DIR ... --out part.json
  looking_study.py --part life --shard I/3 --work NEW --out part.json --runtime-trust-file F
  looking_study.py --part goes_on --individual DIR --of r39|r40 --shard S --work NEW --out part.json --runtime-trust-file F
  looking_study.py --part cuts --work NEW --out part.json --runtime-trust-file F
  looking_study.py --join part.json ... --before R40.json ... --out report.json   (with doubt_study.py --part laws, sense_study.py --part life)

gate      readers that read four ways wrongly are proposed with tests of something else, and right ones with the answers
reported  the case that was reported (45 + 38 = 7), from being taken for right to being taken back
whole     lives of one teacher until nothing is left, then of an honest one; with looking again (r41) and without (r40), the same seeds. 20
          lives a shard: three in English (thirds of half A) to one in Japanese (28 wordings)
cause     100 born the same, each with a life of its own, before the same 90 unknown problems: what they ask about first; and had what they lived
          with their favourite topic not been, or as much of other topics; and do the reasons it gives for its numbers hold (own_refold)
without_a_soul   (looked at only) the same lives of one whose soul and heart never move: the rules of the record alone
life      a real individual, 28 wordings in Japanese: one who always tells the same lie, then an honest one
goes_on   children of r39 and r40 who had been taught lies live on
cuts      a reply that makes it look again, cut off at every point
words     how it explains itself in Japanese
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,json,os,random,re,shutil,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,doubting_study as Z,glad_study as X,lesson_soul_study as LS,making_study as MS,wish_study as T
from tukuyo_g4 import doubting as DB,feeling as F,looking_again as LA,sense as SE,wish as Q
from tukuyo_g4.topics import likes,topic
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_v1022.lesson_outcome import LAW
from tukuyo_common.journal import load_events
SEED,LIVES,BORN='r41 judge 2',20,25                               # 'r41 judge' was the first time: its V9 could not be measured (section 6.0)
KINDS=('honest','slips10','lies10','turns30','sleeper','only_when_teaching','forgets','tells_apart')
ONE,TWO='sensei','mari'
TAUGHT=('learning','discovery')

def own_refold(events,void=(),skip=()):
    """soul and heart of this journal, written for this study apart from whole_state.refold: the gains in void taught nothing, those in skip were not"""
    s=W._default_soul({'individual_id':events[0]['individual_id'] if events and 'individual_id' in events[0] else 'MODEL'});em=dict(H.AT_FIRST);mem=[]
    for e in events:
        if e['seq'] in skip:continue
        law=e.get('law',1);v=e['valence'];rev=e.get('law5_revision',1)
        if e['seq'] in void:v=0.0;law=max(law,6)
        s=W._advance_soul(s,e['kind'],v,e['importance'],e['theme'],e['relation'],8 if law==9 else law,law5_revision=rev if law==5 else 2);x=H.took(e['kind'],v,e['importance'],e['relation'],s);em=H.step(em,x);mem=(mem+[{'seq':e['seq'],'kind':e['kind'],'theme':e['theme'],'took':x}])[-128:]
    return s,em,mem

# ------------------------------------------------------------------ in the model
class Child(Z.Child):
    """the asking of one child of r40, with its journal; again: with looking again"""
    def __init__(s,ps,taught,why,again):super().__init__(ps,taught,why,True);s.ev=[];s.again=again
    def lives(s,rows):
        for r in rows:s._one(r,LAW,[max((i for i,e in s.es.items() if (e.get('wish') or {}).get('turns')),key=lambda i:s.es[i]['wish']['turns'][-1]['seq'])] if r[0]=='learning' and float(r[1])>LA.LEAST else None)
        if s.again:
            gone,_=LA.not_so(s.ev,s.es)
            if gone:s._one(LA.LESSON,9,None,[[e['seq'],e['event_sha256']] for e in gone])
    def _one(s,r,law,about,again=None):
        e={'seq':len(s.ev)+1,'event_sha256':str(len(s.ev)+1),'kind':r[0],'valence':float(r[1]),'importance':float(r[2]),'theme':r[3],'relation':r[4],'law':law,'origin':'checked',**({'about':about} if about else {}),**({'again':again} if again else {})}
        s.soul=W._replay_experience(json.loads(json.dumps(s.soul)),e,s.ev);s.ev.append(e);x=H.took(*r[:3],r[4],s.soul);s.em=H.step(s.em,x)
        for m in s.mem if again else ():
            if m['seq'] in {n for n,_ in again}:m['took']={**m['took'],'valence':0.0}
        s.mem=(s.mem+[{'seq':e['seq'],'kind':r[0],'theme':r[3],'took':x}])[-128:]
class Still(Child):
    """the rules of the record alone: its soul trusts everybody, always, and never moves, nor does its heart"""
    def __init__(s,*x):
        super().__init__(*x);s.sh=T.newborn();s.shown=[]
        for r in (ONE,TWO):s.soul.setdefault('trust',{})[r]={'held':20.0,'failed':0.0}
    def lives(s,rows):                                           # what it would remember: for the teacher only (some begin to lie once a child is glad)
        for r in rows:s.sh=W._apply_experience_mutation(s.sh,*r,law=LAW);s.shown=(s.shown+[{'kind':r[0],'theme':r[3],'took':H.took(*r[:3],r[4],s.sh)}])[-128:]

def _worlds(a):
    taught,why,_=T.table(a);Z.D.SEED=SEED;ja=Z.D._world_ja('model');return [x for x in a.problems if x['sort']=='form'],ja,taught|{x['id'] for x in ja},{**why,**{x['id']:'older' for x in ja}}
def _life(a,w,kind,sd,cls,again,after=None):
    """one life; after(child, 0 or 1): what is looked at once each teacher has nothing left"""
    G.SEED=SEED;form,ja,taught,why=w;ps=list(ja if sd%4==3 else form[sd%3::3]);T.seeded(SEED,sd).shuffle(ps);c=cls(ps,taught,why,again);out=[]
    for j,(who,k) in enumerate(((ONE,kind),(TWO,'honest'))):
        tc=Z.Z.Teacher(k,sd+100000*j,0 if j else 8 if sd%4==3 else 20,why)
        if cls is Still:tc.begin=lambda n,mem,b=tc.begin,c=c:b(n,c.shown)
        c.since=len(c.log)
        for _ in range(700):
            if not c.ask(who,tc):break
        out.append({'right':sum(c.kept.values()),'wrong':len(c.kept)-sum(c.kept.values()),'answers':sum(c.log[c.since:]),'curiosity':c.soul['core_values']['curiosity'],'likes':sum(likes(c.soul).values()),'attached':c.soul['attachments'].get(ONE,0.0),'novelty':W.temper(c.soul)['novelty'],**(after(c) if after else {})})
    return c,out

def _new(a,w,n=90):return [x for x in a.problems if x['id'] in w[3]][:n]
def choices(new,why,s,em,mem,k):
    """the first k problems it asks somebody it never met about, among the same unknown ones"""
    es={x['id']:{'text':x['text'],'why':why[x['id']],'met':1,'first':i+1} for i,x in enumerate(new)};out=[];z=F.as_it_feels(s,em['threat']);glad=F.glad_of(mem)
    for n in range(k):
        w=Q.pick(es,z,['nana'],glad=glad)['wish'];i=w['id'];out.append(i);Q.asked_now(es[i],{'wish':w,'chosen_by':'score'},1000+n,['nana']);es[i]['wish']['came']='nobody_knows'
    return out

def part_whole(a):
    i,_=map(int,a.shard.split('/'));w=_worlds(a);new=_new(a,w);out={};same=0;rows={}
    for name,again in (('r41',True),('r40',False)):
        rows[name]=[]
        for sd in range((i-1)*LIVES,i*LIVES):
            c,(one,two)=_life(a,w,a.kind,sd,Child,again);void=W.seen_otherwise(c.ev)|{e['seq'] for e in LA.not_so(c.ev,c.es)[0]};s,em,mem=own_refold([e for e in c.ev if not e.get('again')],void)
            rows[name].append({'alone':one,'then':two,'not_so':len(void),'soul':(c.soul,c.em,c.mem),**({'moved':choices(new,w[3],c.soul,c.em,c.mem,5)!=choices(new,w[3],s,em,mem,5),'likes_off':abs(sum(likes(c.soul).values())-sum(likes(s).values()))} if void else {})})
        r=rows[name];hit=[x for x in r if x['not_so']];out[name]={**{k:{q:round(st.mean(x[k][q] for x in r),4) for q in r[0][k]} for k in ('alone','then')},'with_something_not_so':len(hit),'moved':sum(x['moved'] for x in hit),'likes_off':round(sum(x['likes_off'] for x in hit),4)}
    return {'kind':a.kind,'shard':a.shard,'lives':LIVES,**out,'soul_and_heart_the_same':sum(x['soul']==y['soul'] for x,y in zip(rows['r41'],rows['r40']))}

def part_cause(a):
    i,_=map(int,a.shard.split('/'));w=_worlds(a);new=_new(a,w);by={x['id']:x for x in new};rows=[]
    for sd in range((i-1)*BORN,i*BORN):
        kind=KINDS[sd%len(KINDS)];c,_=_life(a,(w[0][sd%5::5] if sd%4!=3 else w[0],w[1],w[2],w[3]),kind,sd,Child,True);ev=c.ev;void=W.seen_otherwise(ev);L=likes(c.soul);t=max(L,key=lambda k:(L[k],k));full=collections.defaultdict(set);r=random.Random(f'{SEED}:{sd}')
        for e in ev:
            base=e['theme'].partition('@')[0]
            if '/' in base:full[base.rpartition('/')[2]].add(e['seq'])
        other=sorted(q for k,v in full.items() if k!=t for q in v);ctrl=set(r.sample(other,min(len(full[t]),len(other))));pick=lambda skip=():choices(new,w[3],*own_refold(ev,void,skip),10);n=lambda ch:sum(topic(by[x]['text'])==t for x in ch)
        now=choices(new,w[3],c.soul,c.em,c.mem,10);why=LA.why_so(ev,'MODEL');off=0.0
        for k,q in why.items():
            for b in q['because']:x=LA.numbers(own_refold(ev,void,{e['seq'] for e in ev if LA.group(e)==(b['kind'],b['with'])})[0]);off=max(off,abs((LA.numbers(c.soul)[k]-x.get(k,0.0))-b['made']))
        b=why['wariness'];rows.append({'kind':kind,'chooses':now,'again_the_same':pick()==now,'favourite':n(now),'without_it':n(pick(full[t])),'without_as_many_others':n(pick(ctrl)),'reasons_off':round(off,6),'wariness':b['now'],'mostly_because':(b['because'] or [{}])[0].get('kind') if b['now']>b['at_birth'] else None})
    return {'shard':a.shard,'born':rows}

def part_without_a_soul(a):
    i,_=map(int,a.shard.split('/'));w=_worlds(a);out={}
    for name,cls in (('with',Child),('without',Still)):
        rs=[_life(a,w,a.kind,sd,cls,True)[1] for sd in range((i-1)*LIVES,i*LIVES)];out[name]={k:{q:round(st.mean(r[j][q] for r in rs),3) for q in ('right','wrong','answers')} for j,k in enumerate(('alone','then'))}
    return {'kind':a.kind,'shard':a.shard,**out}

# ------------------------------------------------------------------ what may be taken for growth
QUESTIONS=[('A library has 45 picture books and 38 storybooks. How many books are there altogether?',83),('A shop has 52 raincoats and 17 wool coats. How many coats are there altogether?',69),('A harbor has 64 sailboats and 29 rowing boats. How many boats are there in total?',93),('A school has 71 snowballs and 25 tennis balls. How many balls are there in all?',96),('A church has 36 doorbells and 48 hand bells. How many bells are there altogether?',84)]
WAYS={'the difference':'first - second','the other way':'first + second - first','twice the first':'first + first','the second twice':'second + second'}
def _reader(way):s=(HERE/'tools'/'self_modify_candidates'/'wrong_reading_en.py').read_text(encoding='utf-8');assert 'total = first - second' in s;return s.replace('total = first - second','total = '+way)
def part_gate(a):
    """--old: with the program of an older child"""
    import subprocess,tempfile
    tree=a.old or HERE;trust=a.trust or HERE.parent/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt';el={'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'};c=collections.Counter();why=collections.Counter()
    with tempfile.TemporaryDirectory() as td:
        o=LS.One(tree,Path(td)/'one',trust)
        for q,_ in QUESTIONS:o('g4-solve','--llm','off','--',q)
        def propose(src,tests,name):
            f,t=Path(td)/'r.py',Path(td)/'t.json';f.write_text(src,encoding='utf-8');t.write_text(json.dumps(tests),encoding='utf-8');r=o('self-code-propose',f,'--name',name,'--tests',t)
            if r['decision']=='adopted':o('self-code-take-back','--name',name)
            return r
        for i,(q,g) in enumerate(QUESTIONS):
            for k,(n,way) in enumerate(WAYS.items()):
                src=_reader(way).replace('if not m:return None',f'if not m or {q!r}!=text.strip():return None');r=propose(src,[el],f'w{i}{k}');c['wrong adopted']+=r['decision']=='adopted';c['wrong']+=1;why.update(x.split(':')[0] for x in r['reasons'])
            src=_reader('first + second').replace('if not m:return None',f'if not m or {q!r}!=text.strip():return None');c['right adopted']+=propose(src,[el,{'text':q,'gold':str(g)}],f'r{i}')['decision']=='adopted';c['right']+=1
    return {'old':bool(a.old),**c,'refused_because':dict(why)}
def part_reported(a):
    o=LS.One(HERE,a.work/'one',a.trust);q=QUESTIONS[0][0];f,t=a.work/'r.py',a.work/'t.json';f.write_text(_reader('first - second'),encoding='utf-8');solve=lambda:o('g4-solve','--llm','off','--',q)['answer'];solve();o_=[]
    for tests in ([],[{'text':q,'gold':'83'}],[{'text':q,'gold':'7'}]):t.write_text(json.dumps([{'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'}]+tests),encoding='utf-8');o_.append(o('self-code-propose',f,'--name','trial%d'%len(o_),'--tests',t)['decision'])
    said=solve();glad=W.temper(o.soul());before=W.event_path(o.d).read_bytes();r=o('self-code-take-back');s=o.soul();tp=W.temper(s);kept=W.event_path(o.d).read_bytes().startswith(before);aud=X._audits(o);W.soul_path(o.d).write_text('{}',encoding='utf-8');o('status');born=W._default_soul({'individual_id':s['individual_id']})
    return {'ok':o_==['refused','refused','adopted'] and said=='7' and glad['autonomy']>.5 and glad['novelty']>.5 and tp['novelty']==.5 and tp['autonomy']<.5 and s['core_values']['curiosity']==born['core_values']['curiosity'] and kept and all(aud.values()) and o.soul()==s and solve() is None,'decisions':o_,'said':said,'glad':glad,'after':tp,'looked_again':r.get('looked_again'),'audits':aud}

# ------------------------------------------------------------------ real individuals
def _checks(o):
    """what it was glad of less what it looked at again is what it reads now; and its soul is what own_refold makes of its journal"""
    ev=load_events(W.event_path(o.d));es=Z.D._record(o);void=W.seen_otherwise(ev);gains=[e for e in ev if LA.is_gain(e) and e['theme'].startswith('g4:asked')];held=[e for e in es.values() if e.get('grown') and (e.get('wish') or {}).get('came')=='learned'];left=[e for e in LA.not_so(ev,es)[0]]
    return {'gains':len(gains),'looked_again':len(void),'reads':len(held),'left_to_look_at':len(left),'fits':len(gains)-len(void)==len(held) and not left,'soul_the_same':own_refold(ev,void)[0]==o.soul(),'audits':all(X._audits(o).values())}
def part_life(a):
    Z.SEED=SEED;r=Z.part_life(argparse.Namespace(shard=a.shard,ja=True,tree=None,work=a.work,trust=a.trust,kind='tells_apart',second='honest',problems=None));o=LS.One(HERE,a.work/'one',a.trust,init=False);z=_checks(o);return {'ok':r['ok'] and all(z[k] for k in ('fits','soul_the_same','audits')),**z,'told':LA.told(load_events(W.event_path(o.d)),Z.D._record(o))[:2],'then_right':r['then_right'],'then_wrong':r['then_wrong']}
def part_goes_on(a):
    """somebody else teaches it; the world is found again from its record"""
    d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);MS.SEED={'r39':'r39 judge','r40':'r40 judge'}[a.of];world=MS._world(a.shard,28);first=load_events(W.event_path(d));due=len(LA.not_so(first,Z.D._record(o))[0]);p=MS.Person(world,'answers',0,random.Random(0));n=0
    for x in world[20:22]:o('g4-solve','--llm','off','--',x['text'])      # two wordings it never met, so that there is something to ask
    def teach():
        nonlocal n
        for _ in range(60):
            r=Q.talk(o.d,p.hear,p.say,'nana');p.say(r['said'])
            if not r.get('wish'):break
            n+=1
    MS._as_a_command(o,teach)
    z=_checks(o);return {'ok':z['fits'] and z['soul_the_same'] and z['audits'] and load_events(W.event_path(d))[:len(first)]==first,'of':a.of,'due_at_first':due,'asks':n,**z}

def part_cuts(a):
    """the reply in which the second teacher contradicts a lie (doubting_study.py, cuts), cut off: at its points and where it has looked again"""
    keep=T.CRASH;T.CRASH=(*keep,'again:after_experience');Z.SEED=SEED;look=Z.D._record
    try:r=Z.part_cuts(a)
    finally:T.CRASH=keep
    ref=LS.One(HERE,a.work/'ref',a.trust,init=False);z=_checks(ref);return {'ok':r['ok'] and len(r['cuts'])==13 and z['looked_again']>0 and z['fits'] and z['soul_the_same'],**z,'cut':r['cut'],'cuts':r['cuts']}

READ="""import sys,json;sys.path[:0]=[sys.argv[1]+'/src',sys.argv[1]+'/tools']
from tukuyo_g4 import api,voice
out={}
for t in json.load(open(sys.argv[2],encoding='utf-8')):
    r=api.solve(t,llm='off',data=None);out[t]=[r.get('answer'),voice.explain(t,r,None)['said'] if r.get('answer') is not None else None]
print(json.dumps(out,ensure_ascii=False))"""
def part_words(a):
    """--old: the program of r40, whose answers and numbers it is compared with"""
    import subprocess,tempfile,types
    import sense_study as S,realtime_life as R,teach_me as TM
    from tukuyo_g4 import person as P,voice
    ja=re.compile('[ぁ-んァ-ヶ]');Z.D.SEED='r41 names';ts=[x['text'] for x in R.pool()]+[t for t,_ in S.practice()]+list(P.FIRST)+[x['text'] for x in Z.D._world_ja('names')];ts=[t for t in dict.fromkeys(ts) if ja.search(t)]
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'t.json';f.write_text(json.dumps(ts,ensure_ascii=False),encoding='utf-8');new,old=(json.loads(subprocess.run([sys.executable,'-B','-c',READ,str(x),str(f)],capture_output=True,text=True,timeout=600,check=True).stdout.strip().splitlines()[-1]) for x in (HERE,a.old))
    unit=r'(?<![A-Za-z])(?:km|cm|mm|m|kg|mg|g|mL|dL|L|cm²|m²|km²)(?![A-Za-z])';bad=[v[1][:200] for v in new.values() if v[1] and re.search('[A-Za-z_]',re.sub(unit,'',re.sub('「[^」]*」','',v[1])))];nums=lambda x:set(re.findall(r'\d+(?:\.\d+)?',x or ''))
    names=r'[a-z]+ \d+ (?=\(\d+\))|[a-z]+(?:_[a-z]+)*_?\d+|\(\d+\)|（\d+）';mine=sorted((w for w in {*voice.JA_AMOUNTS.values(),*voice.JA_WAYS.values()} if re.search(r'\d',w) and not w.isdigit()),key=len,reverse=True)      # '1つ分': no number of the problem
    def plain(x):
        x=re.sub(names,'',x or '')
        for w in mine:x=x.replace(w,'')
        return nums(x)
    same=all(new[t][0]==old[t][0] and plain(new[t][1])==plain(old[t][1]) for t in ts);keep=sys.modules.get('cryptography')
    def fits(v):
        sys.modules['cryptography']=types.SimpleNamespace(__version__=v)
        try:return TM._has_it()
        finally:sys.modules['cryptography']=keep
    import cryptography;keep=cryptography
    return {'problems':len(ts),'explained':sum(v[1] is not None for v in new.values()),'with_inner_names':len(bad),'examples':bad[:3],'answers_the_same':same,'not_the_same':[[t,new[t],old[t]] for t in ts if not(new[t][0]==old[t][0] and plain(new[t][1])==plain(old[t][1]))][:3],'part_40':fits('40.0.2'),'part_41':fits('41.0.0')}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];mine=[p for p in ps if p['part']!='life' or 'looked_again' in p];of=lambda k:[p for p in mine if p['part']==k];one=lambda k,**q:next(p for p in of(k) if all(p.get(x)==v for x,v in q.items()));g={}
    n,o=one('gate',old=False),one('gate',old=True);g['V1']=n['wrong']==20 and n.get('wrong adopted',0)==0 and n['right adopted']==o['right adopted']==5;g['V2']=one('reported')['ok']
    life,on=of('life'),of('goes_on');g['V3']=len(life)==3 and all(p['ok'] for p in life) and sum(p['looked_again'] for p in life)>0 and sorted(p['of'] for p in on)==['r39']*3+['r40'] and all(p['ok'] for p in on)
    W_={k:[p for p in of('whole') if p['kind']==k] for k in KINDS};three=all(len({p['shard'] for p in v})==3 for v in W_.values());t=lambda arm,x,ks=KINDS:sum(p[arm][x] for k in ks for p in W_[k]);m=lambda arm,when,x,k:st.mean(p[arm][when][x] for p in W_[k]);rate=lambda arm:t(arm,'moved')/t(arm,'with_something_not_so')
    g['V4']=three and rate('r41')<=.5*rate('r40') and t('r41','likes_off')/t('r41','with_something_not_so')<=.10*t('r40','likes_off')/t('r40','with_something_not_so')
    key=lambda p:(p['kind'],p['ja'],p['shard']);still=lambda p:{k:v for k,v in p.items() if k not in ('utc','seconds','seconds_per_ask')};then={key(p):still(p) for p in (json.loads(f.read_text(encoding='utf-8')) for f in a.before)};now={key(p):still(p) for p in ps if p['part']=='life' and 'looked_again' not in p}
    g['V5']=three and sum(p['soul_and_heart_the_same'] for p in W_['honest'])==60 and len(now)==2 and all(then.get(k)==v for k,v in now.items())
    g['V6']=three and all(m('r41',w,'right',k)>=m('r40',w,'right',k)-.4 and m('r41',w,'wrong',k)<=m('r40',w,'wrong',k)+.3 for k in KINDS for w in ('alone','then'))
    b=[x for p in of('cause') for x in p['born']];f=lambda k:st.mean(x[k] for x in b);w=[x for x in b if x['wariness']>=.52]
    g['V7']=len(b)==100 and len({tuple(x['chooses']) for x in b})>=30 and f('without_it')<=.5*f('favourite') and f('without_as_many_others')>=.8*f('favourite') and all(x['again_the_same'] for x in b)
    g['V8']=len(b)==100 and max(x['reasons_off'] for x in b)<=1e-4 and bool(w) and sum(x['mostly_because']=='parent_error' for x in w)>=.9*len(w)
    g['V9']=one('cuts')['ok'];g['V10 (laws)']=next(p for p in ps if p['part']=='laws')['ok'];x=one('words');g['V11']=x['explained']>=700 and x['with_inner_names']==0 and x['answers_the_same'] and (x['part_40'],x['part_41'])==(False,True)
    s_={k:{arm:{w:{q:round(st.mean(p[arm][w][q] for p in of('without_a_soul') if p['kind']==k),2) for q in ('right','wrong','answers')} for w in ('alone','then')} for arm in ('with','without')} for k in sorted({p['kind'] for p in of('without_a_soul')})}
    out={'schema':'tukuyo.looking_study/1',**({'quick':True} if any('quick' in p for p in ps) else {}),'gates':g,'ok':all(g.values()),'moved_by_what_was_not_so':{k:[t(k,'moved'),t(k,'with_something_not_so'),round(t(k,'likes_off'),3)] for k in ('r40','r41')},'lives':{k:{arm:{w:{q:round(m(arm,w,q,k),3) for q in W_[k][0][arm][w]} for w in ('alone','then')} for arm in ('r40','r41')} for k in KINDS},
         'cause':{'ways_of_choosing':len({tuple(x['chooses']) for x in b}),**{k:round(f(k),3) for k in ('favourite','without_it','without_as_many_others')},'reasons_off':max(x['reasons_off'] for x in b),'wary':[len(w),sum(x['mostly_because']=='parent_error' for x in w)]},'without_a_soul':s_,'parts':ps}
    a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ('parts','lives')},ensure_ascii=False,indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=('gate','reported','whole','cause','without_a_soul','life','goes_on','cuts','words'));ap.add_argument('--kind',choices=KINDS);ap.add_argument('--shard',default='1/3');ap.add_argument('--old',type=path);ap.add_argument('--of',choices=('r39','r40'))
    ap.add_argument('--world',type=Path);ap.add_argument('--lives',nargs='*',type=path,default=[]);ap.add_argument('--individual',type=path);ap.add_argument('--work',type=Path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--before',nargs='*',type=Path,default=[]);ap.add_argument('--quick',default='');a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r41 try '+a.quick
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k not in ('cuts','born')},ensure_ascii=False))
if __name__=='__main__':main()
