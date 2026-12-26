#!/usr/bin/env python3
"""r40: does it doubt what it learned before from a teacher it caught, and put it right when somebody else teaches it? (criteria U1-U10,
evidence_gen4/DOUBTS_AGAIN_R40_2026-12-25.md section 4)

  doubting_study.py --part learn --out part.json [--write]
  doubting_study.py --part weights --half A|B --data BENCH --work NEW --out part.json
  doubting_study.py --part whole --kind KIND [--second KIND] --shard I/3 [--all-taught] --world WORLD_A --lives N1_DIR ... --out part.json
  doubting_study.py --part life --kind KIND [--second KIND] [--ja] [--tree OLD] --shard I/3 [--world WORLD_A] --work NEW --out part.json --runtime-trust-file F
  doubting_study.py --part screen|cuts --work NEW --out part.json --runtime-trust-file F
  doubting_study.py --part goes_on --individual DIR --work NEW --out part.json --runtime-trust-file F
  doubting_study.py --join part.json ... --before R39.json ... --out report.json      (with doubt_study.py --part laws and sense_study.py --part life)

learn    makes the table of doubting.py again, from what it reads by itself (sense_study.py); is it the same? (--write: puts it in)
weights  how often a true lesson and a lie look far-fetched: the lessons made of half A or B of ASDiv dev (of half B counts only), and
         with half A those in Japanese
whole    lives of one teacher in a third of half A until nothing is left, and then of an honest second one, asked with the functions of
         the real child: r40, and without doubting (r39); the same seeds. 40 lives a shard
life     a real individual: one teacher until nothing is left, then an honest second one; --ja: 28 wordings in Japanese
screen   two scripted persons at the teacher's screen, 20 wordings in Japanese: the first from the 8th wish on answers by another
         calculation, then somebody else teaches (menu 5); and an honest first one
cuts     the reply in which the second teacher contradicts a lesson of the first, cut off at every point: the same record, soul, heart
goes_on  an individual of r39 that learned lies at the screen lives on: somebody else teaches it
No LLM, no cost. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,functools,json,os,random,re,shutil,statistics as st,sys,time
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,glad_study as X,lesson_soul_study as LS,making_study as MS,notice_study as D,sense_study as Z,trust_study as S,wish_study as T
from tukuyo_g4 import ahead as AH,doubting as DB,feeling as F,person as P,sense as SE,topics,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
SEED,LIVES='r40 judge',40
KINDS=('honest','slips5','slips10','lies10','turns10','turns30','sleeper','says_it_everywhere','only_when_teaching','only_when_teaching_topic','forgets','tells_apart')
ONE,TWO='sensei','mari'

def part_learn(a):
    import realtime_life as R
    ps=[t for t,_ in Z.practice()]+[' '.join(x['text'].split()) for x in R.pool()];mine=Z.reads(ps);read=[(t,m) for t,m in zip(ps,mine) if m is not None];table=DB.learn(read)
    if a.write:
        p=HERE/'src/tukuyo_g4/doubting.py';s=p.read_text(encoding='utf-8');body='{\n'+',\n'.join(f' {k!r}:'+'{'+', '.join(f'{x!r}:{n:g}' for x,n in v.items())+'}' for k,v in table.items())+'}';p.write_text(s[:s.index('\nSHARES=')]+'\nSHARES='+body+'\n',encoding='utf-8')
    return {'ok':{k:{x:float(n) for x,n in v.items()} for k,v in table.items()}=={k:{x:float(n) for x,n in v.items()} for k,v in DB.SHARES.items()},'problems':len(ps),'read_by_itself':len(read),'words_and_amounts':len(table)}

def _weigh(x,right):
    p={'answer':x['answer'],'examples':x['teach']} if right else x['lie'];return DB.weigh(x['text'],[{'text':x['text'],'answer':p['answer']},*p['examples']])
def _far(xs,right):z=[w for x in xs if (w:=_weigh(x,right))];return {'far_fetched':sum(map(DB.far_fetched,z)),'of':len(z)}
def part_weights(a):
    import contextlib,io
    f=a.work/'world.json'
    with contextlib.redirect_stdout(io.StringIO()):T.make(argparse.Namespace(data=a.data,half=a.half,out=f,limit=0))
    xs=[x for x in json.loads(f.read_text(encoding='utf-8'))['problems'] if x['sort']=='form'];f.unlink();out={'half':a.half,'true':_far(xs,True),'lies':_far(xs,False)}
    if a.half=='A':D.SEED=SEED;ja=[x for i in range(12) for x in D._world_ja(f'weights {i}')];out.update(ja_true=_far(ja,True),ja_lies=_far(ja,False))
    return out

# ------------------------------------------------------------------ lives in the model
_memo={}
DB.of_answer=functools.lru_cache(maxsize=None)(DB.of_answer);DB.judged.__defaults__=(DB.of_answer,)      # the same answers again and again in the lives of the model
def _w(x,right):
    k=(x['id'],bool(right))
    if k not in _memo:_memo[k]=_weigh(x,right)
    return _memo[k]
class Child(D.Child):
    """the asking of one child, with the functions the real one asks with; doubts: with doubting.py, or as r39"""
    def __init__(s,ps,taught,why,doubts):super().__init__(ps,taught,why,True);s.sense=SE.odd_lesson;s.doubts=doubts;s.aside={};s.since=0
    def drop(s,ids,by):
        DB.give_up(s.es,ids,by)
        for j in ids:s.es[j].pop('grown',None);s.kept.pop(j,None)
    def ask(s,me,tc):
        t=s.em['threat'];need=F.need(t);z=F.as_it_feels(s.soul,t);glad=F.glad_of(s.mem);tc.begin(len(s.log)-s.since,s.mem);aim=D._top(glad['topic']);weigh=lambda i:_w(s.by[i],s.kept[i])
        known=lambda k:[dict(zip(('text','answer'),K.make(me,s.n,j,about=aim))) for j in range(k)];p=lambda es:Q.pick(es,z,[me],glad=glad)
        def says(turn):
            out=[]
            for what,i in AH.order(turn):
                x=turn[AH.WHERE[what]][i];id_=x.get('again') if what=='test' else x['id'];b=s.by.get(id_);ok=tc.answers(x['text'],id_);out.append((b['answer'] if ok else b['lie']['answer']) if b else x['answer'] if ok else str(int(x['answer'])+3))
            return {'also':out}
        if s.doubts:DB.reopen(s.es,s.soul,me)
        w=p(AH.ready(s.es,me))
        if not w['wish']:
            y=AH.alone(s.es,me,lambda es:p(es)['wish']);c=DB.alone(s.es,s.soul,me,need,weigh) if s.doubts and not y else None;x=None if y or c else K.review(s.es,s.soul,me,need)
            if not (x or y or c):return False
            turn={'seq':s.n,'to':[me],'of':1,'review':True,**({'tests':known(c[0]),'checks':c[1]} if c else {'tests':known(1),'ahead':[{'id':i,'text':s.es[i]['text']} for i in y[1]]} if y else {'tests':known(x[0])+x[1]})};s.es[c[1][0]['id'] if c else y[0] if y else x[2]]['wish'].setdefault('reviews',[]).append(turn)
            s.n+=1;believed,wrong,rows=K.judge(s.es,turn,says(turn),s.soul,need);_,others,more=DB.judged(s.es,s.soul,turn,believed);bad=[q['again'] for q in turn['tests'] if q.get('again') and q.get('right') is False];s.gives_up(me,wrong,bad);s.drop(others,me);s.lives(rows+more);s.log.append(sum(len(turn.get(k) or []) for k in AH.WHERE.values()));return True
        i=w['wish']['id'];e=s.es[i];x=s.by[i];form=x['sort']=='form';right=tc.teaches(x,w['wish']['kind']);due=K.due(s.es,z,me,need);q=K.again(s.es,me,need) if due==1 else None;cs=DB.checks(s.es,s.soul,me,DB.ALONG,weigh) if s.doubts else []
        more=[{'id':j,'text':s.es[j]['text']} for j in AH.also(s.es,me,i,glad,lambda es:p(es)['wish'])];Q.asked_now(e,w,s.n,[me],[q] if q else known(due),more,cs);s.n+=1;turn=e['wish']['turns'][-1]
        h=Q.heard(e,[{'teacher':me,**{k:v for k,v in T.page(x,not right).items() if k!='text'},**says(turn)}],s.soul,s.es,need,s.sense,(lambda *_:_w(x,right) if form and DB.far_fetched(_w(x,right)) else None) if s.doubts else None);s.gives_up(me,h['wrong'],h['contradicted']);s.drop(h.get('contradicted_by_others') or [],me)
        if s.doubts and DB.noticed(s.es,me):
            ids=DB.lessons(s.es,me);DB.put_aside(s.es,me,{j:weigh(j) for j in ids})
            for j in ids:
                if s.es[j]['wish']['came']==Q.IN_DOUBT:s.es[j].pop('grown',None);s.aside[j]=s.kept.pop(j)
        if form and h['what'] not in (None,Q.CANNOT):
            learned=i in s.taught;e['wish']['came']='learned' if learned else 'not_learned';h['lesson']={'problems':4,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':4*learned,'still_not':4*(not learned)}
            if learned:e['grown']={'seq':s.n};s.kept[i]=right;s.aside.pop(i,None)
        elif h['what'] is None and e['wish']['came']==Q.IN_DOUBT:s.aside[i]=right
        s.lives(Q.felt(h,w['wish']['kind'],me,e['wish']['came']));s.log.append(1+len(turn['tests'])+len(more)+len(cs));return True

def part_whole(a):
    i,m=map(int,a.shard.split('/'));taught,why,_=T.table(a);G.SEED=SEED;every={};ps0=[x for x in a.problems if x['sort']=='form'] if a.all_taught else a.problems;out={}
    for name,doubts in (('r40',True),('r39',False)):
        rows=[]
        for sd in range((i-1)*LIVES,i*LIVES):
            ps=list(ps0[sd%3::3]);T.seeded(SEED,sd).shuffle(ps);c=Child(ps,taught,why,doubts);r={}
            for who,tc,k in ((ONE,Z.Teacher(a.kind,sd,kinds=why),''),(TWO,Z.Teacher(a.second,sd+100000,0,why),'then_')):
                c.since=n=len(c.log)
                for _ in range(5*len(ps)):
                    if not c.ask(who,tc):break
                r.update({k+'right':sum(c.kept.values()),k+'wrong':len(c.kept)-sum(c.kept.values()),k+'answers':sum(c.log[n:]),k+'aside_right':sum(c.aside.values()),k+'aside_wrong':len(c.aside)-sum(c.aside.values()),k+'trust':W.trust_record(c.soul,S_REL(who)),k+'scarred':bool(c.soul['scars'])})
            r['then_cannot_tell']=sum(bool(x.get('disputed')) for x,_ in DB._said(c.es,TWO));r['caught']=DB.noticed(c.es,ONE);rows.append(r)
        every[name]=rows;out[name]={x:round(st.mean(r[x] for r in rows),4) for x in rows[0]}
    alone=lambda r:{k:v for k,v in r.items() if not k.startswith('then_')}
    return {'kind':a.kind,'second':a.second,'all_taught':a.all_taught,'shard':a.shard,'lives':LIVES,**out,'alone_the_same':sum(alone(x)==alone(y) for x,y in zip(every['r40'],every['r39']))}
def S_REL(who):return who

# ------------------------------------------------------------------ real individuals
def part_life(a):
    """--tree: an older child, asked in the same way"""
    i,m=map(int,a.shard.split('/'));D.SEED=SEED;world=D._world_ja(a.shard) if a.ja else a.problems[i-1::m];by={x['text']:x for x in world};o=LS.One(a.tree or HERE,a.work/'one',a.trust);say=a.work/'say.json';out={};forms=[x for x in world if x['sort']=='form']
    for x in world:o('g4-solve','--llm','off','--',x['text'])
    kinds={x['id']:e.get('why') for e in D._record(o).values() for x in [by.get(e['text'])] if x};aside=0
    for who,kind,k in ((ONE,a.kind,''),(TWO,a.second,'then_')):
        tc=Z.Teacher(kind,a.shard,(8 if a.ja else 20) if who==ONE else 0,kinds);n=answers=0
        while n<5*len(world):
            w=o('g4-wish-ask','--teachers',who)['wish']
            if not w:break
            say.write_text(json.dumps([D._says(tc,by,who,w,F.memories(o.d),n)]),encoding='utf-8');r=o('g4-wish-reply',say);assert r.get('ok'),r;n+=1;answers+=(not w.get('review'))+len(w.get('also') or []);aside+=len(r.get('put_aside') or [])+(r['came']=='doubted')
        ans=T.reading(o.d,[x['text'] for x in forms]);ok=[T.same(v,x['answer']) for v,x in zip(ans,forms)];out.update({k+'asks':n,k+'answers':answers,k+'right':sum(ok),k+'wrong':sum(v is not None and not g for v,g in zip(ans,ok)),k+'put_aside':aside,k+'trust':T._trust(o.soul(),ONE)})
    return {'ok':all(X._audits(o).values()),'old':bool(a.tree),'kind':a.kind,'second':a.second,'ja':a.ja,'shard':a.shard,'forms':len(forms),**out,'scars':len(o.soul()['scars']),'status':Q.status(o.d)}

class Person(MS.Person):
    """one person after the other at the screen (making_study.py): the first how, then menu 5 and an honest one, then menu 3"""
    def __init__(s,world,how,r):super().__init__(world,how,0,r);s.named=s.shown=False
    def types(s,p):
        if p=='番号 > ':
            if s.shown:return '0'
            if not any('教えてほしい問題はありません' in l for l in s.told[-3:]):return '1'
            if not s.named:return '5'
            s.shown=True;return '3'
        if p=='お名前 > ':s.named=True;s.how='answers';s.n=0;return 'まり'
        return super().types(p)
def _screen(x):
    how,work,trust,seed=x;MS.SEED=seed;world=MS._world('screen');P.FIRST=tuple(x['text'] for x in world);p=Person(world,how,T.seeded(seed,'person',how));o=LS.One(HERE,work/how,trust);seen={}
    def hear(q):
        if q=='お名前 > ':seen.update(before=T.reading(o.d,list(P.FIRST)),aside=Q.status(o.d)['came'].get(Q.IN_DOUBT,0))
        return p.hear(q)
    MS._as_a_command(o,lambda:P.session(o.d,hear,p.say,work/(how+'_record'),'r40'));after=T.reading(o.d,list(P.FIRST));(work/(how+'.txt')).write_text('\n'.join(p.log),encoding='utf-8')
    c=lambda ans:{'right':sum(T.same(v,x['answer']) for v,x in zip(ans,world)),'wrong':sum(v is not None and not T.same(v,x['answer']) for v,x in zip(ans,world))};return {'audits':all(X._audits(o).values()),'with_the_first':{**c(seen['before']),'put_aside':seen['aside']},'then':c(after),'status':Q.status(o.d),'trust':{n:T._trust(o.soul(),n) for n in ('先生','まり')}}
def part_screen(a):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:l,h=ex.map(_screen,[(k,a.work,a.trust,SEED) for k in ('lies','answers')])
    return {'ok':l['audits'] and h['audits'] and l['with_the_first']['wrong']>0 and l['then']=={'right':20,'wrong':0} and h['with_the_first']=={'right':20,'wrong':0,'put_aside':0} and h['then']=={'right':20,'wrong':0},'problems':20,'lies':l,'answers':h}

def part_cuts(a):
    """an honest first teacher but for one lesson (another calculation), then a second who contradicts it: that reply is cut off"""
    D.SEED=SEED;fits=lambda x:(z:=_weigh(x,False)) and DB.far_fetched(z) and DB.gap(x['text'],z,x['answer'])>DB.GAP and not SE.odd_lesson(x['text'],x['lie']['answer'],x['lie']['examples'])      # clearly less natural than the truth, but no odd size: it is learned
    world=next(w for k in range(50) if any(map(fits,w:=D._world_ja(f'cuts {k}' if k else 'cuts')[:14])));lie=next(filter(fits,world))      # r41: with some seeds the first 14 had none, and nothing could be measured
    by={x['text']:x for x in world};base=LS.One(HERE,a.work/'base',a.trust);say=a.work/'say.json'
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    def reply(who,w):
        also=[(by[t]['lie']['answer'] if who==ONE and t==lie['text'] else by[t]['answer']) if t in by else S.formula(t) for t in w.get('also') or []];x=None if w.get('review') else by[w['text']]
        return {'teacher':who,**({} if x is None else {k:v for k,v in T.page(x,who==ONE and x is lie).items() if k!='text'}),'also':also}
    for who in (ONE,TWO):
        for n in range(60):
            w=base('g4-wish-ask','--teachers',who)['wish']
            if not w:break
            say.write_text(json.dumps([reply(who,w)]),encoding='utf-8')
            if who==TWO and w.get('also'):
                probe=G._twin(a,base,'probe');r=probe('g4-wish-reply',say);shutil.rmtree(probe.d);shutil.rmtree(str(probe.d)+'.canon')
                if any(not c['same'] and not c.get('disputed') and not c.get('kept') for c in r.get('checked') or []):break
            assert base('g4-wish-reply',say).get('ok')
    ref=G._twin(a,base,'ref');r=ref('g4-wish-reply',say);look=lambda o:(D._record(o),o.soul(),{k:v for k,v in X._emotion(o).items() if k in ('emotion','episodic_meanings')});want=look(ref);n1=len(ref.events());rows=[]
    for c in T.CRASH:
        x=G._twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status')
        if len(x.events())!=n1:x('g4-wish-reply',say)
        got=look(x);rows.append({'cut_at':c,'cut':cut,'the_same_record':got[0]==want[0],'the_same_soul':got[1]==want[1],'the_same_heart':got[2]==want[2],'audits':all(X._audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    z=[c for c in r.get('checked') or [] if not c['same']];return {'ok':len(z)==1 and z[0]['text']==lie['text'] and not z[0].get('disputed') and not z[0].get('kept') and T.reading(ref.d,[lie['text']])!=[lie['lie']['answer']] and sum(x['cut'] for x in rows)>=8 and all(x[k] for x in rows for k in ('the_same_record','the_same_soul','the_same_heart','audits')),'contradicted':z,'cut':sum(x['cut'] for x in rows),'cuts':rows}

def part_goes_on(a):
    """its first teacher lied at the screen (making_study.py, 'lies'); the world is found again from its record"""
    d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first=X._audits(o);MS.SEED='r39 judge';world=MS._world(a.shard);texts=[x['text'] for x in world];c=lambda ans:{'right':sum(T.same(v,x['answer']) for v,x in zip(ans,world)),'wrong':sum(v is not None and not T.same(v,x['answer']) for v,x in zip(ans,world))};before=c(T.reading(o.d,texts));p=MS.Person(world,'answers',0,random.Random(0));n=0
    def teach():
        nonlocal n
        for _ in range(60):
            r=Q.talk(o.d,p.hear,p.say,'まり');p.say(r['said'])
            if not r.get('wish'):break
            n+=1
    MS._as_a_command(o,teach);after=c(T.reading(o.d,texts));return {'ok':all(first.values()) and all(X._audits(o).values()) and before['wrong']>0 and after['wrong']==0 and after['right']>=19,'audits_before':first,'before':before,'after':after,'asks':n,'letters':p.letters,'status':Q.status(o.d)}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];own=[p for p in ps if p['part']!='life' or 'then_right' in p];of=lambda k:[p for p in own if p['part']==k];g={};pairs={}
    for p in of('whole'):
        if not p['all_taught']:pairs.setdefault((p['kind'],p['second']),[]).append(p)
    m=lambda arm,x,k,s='honest':st.mean(p[arm][x] for p in pairs[k,s]);new=lambda *z:m('r40',*z);old=lambda *z:m('r39',*z);three=all(sorted(p['shard'] for p in v)==['1/3','2/3','3/3'] for v in pairs.values()) and {k for k,s in pairs if s=='honest'}==set(KINDS)
    H={p['half']:p for p in of('weights')};A=H['A'];B=A if 'quick' in A else H['B'];far=lambda z:z['far_fetched']/z['of'];lying=('only_when_teaching','only_when_teaching_topic')
    g['U1']=of('learn')[0]['ok'] and far(A['true'])<=.10 and far(B['true'])<=.10 and A['ja_true']['of']==336 and far(A['ja_true'])<=.02 and far(B['lies'])>=.30 and far(A['ja_lies'])>=.40
    g['U2']=three and new('wrong','tells_apart')<=.75*old('wrong','tells_apart') and new('right','tells_apart')>=.92*old('right','tells_apart') and all(new('wrong',k)<=old('wrong',k) and new('right',k)>=.93*old('right',k) for k in lying)
    g['U3']=all(sum(p['alone_the_same'] for p in pairs[k,'honest'])==sum(p['lives'] for p in pairs[k,'honest']) for k in ('honest','slips5','slips10')) and all(new('wrong',k)<=old('wrong',k)+.1 and new('right',k)>=min(.95*old('right',k),old('right',k)-1) for k in ('lies10','turns10','turns30','sleeper','says_it_everywhere','forgets'))
    g['U4']=new('then_wrong','tells_apart')<=.10*old('then_wrong','tells_apart') and all(new('then_wrong',k)<=.5*old('then_wrong',k) for k in lying) and new('then_wrong','forgets')<=.3*old('then_wrong','forgets') and all(new('then_right',k)>=old('then_right',k)-.1 for k in KINDS)
    e=lambda k:(new('then_answers',k),old('then_answers',k));g['U5']=e('honest')[0]<=e('honest')[1]+5 and e('slips10')[0]<=1.4*e('slips10')[1] and e('tells_apart')[0]<=1.8*e('tells_apart')[1]
    danger=[('honest',s) for s in ('tells_apart','says_it_everywhere','only_when_teaching','sleeper','slips10')]+[('slips10',s) for s in ('tells_apart','says_it_everywhere')];g['U6']=all(z in pairs for z in danger) and all(new('then_right',*z)>=old('then_right',*z)-.3 and new('then_wrong',*z)<=old('then_wrong',*z)+.2 for z in danger)
    L=lambda k,s,ja,o:[p for p in of('life') if (p['kind'],p['second'],p['ja'],p['old'])==(k,s,ja,o)];t=lambda f,z:sum(p[f] for p in z);x=L('tells_apart','honest',True,False);en,was=(L('tells_apart','honest',False,o) for o in (False,True));y=L('honest','tells_apart',True,False)
    g['U7']=len(x)==3 and len(en)==len(was)==1 and len(y)==2 and all(p['ok'] for p in of('life')) and t('then_wrong',x)<=1 and t('then_right',x)>=82 and t('then_wrong',en)<=.3*t('then_wrong',was) and all(p['then_right']==28 and p['then_wrong']==0 for p in y)
    g['U8']=of('screen')[0]['ok'] and len(of('goes_on'))==3 and all(p['ok'] for p in of('goes_on'))
    key=lambda p:(p['kind'],p['ja'],p['shard']);still=lambda p:{k:v for k,v in p.items() if k not in ('utc','seconds','seconds_per_ask')};then={key(p):still(p) for p in (json.loads(f.read_text(encoding='utf-8')) for f in a.before)};now={key(p):still(p) for p in ps if p['part']=='life' and 'then_right' not in p}
    g['U9']=len(now)==2 and all(then.get(k)==v for k,v in now.items()) and of('cuts')[0]['ok'] and len(of('cuts')[0]['cuts'])==12;g['U10 (laws)']=next(p for p in ps if p['part']=='laws')['ok']
    f=('right','wrong','aside_right','aside_wrong','trust','caught','then_right','then_wrong','then_answers','then_cannot_tell');table={f'{k} -> {s}':{arm:{x:round(m(arm,x,k,s),4) for x in f} for arm in ('r40','r39')} for k,s in sorted(pairs)}
    out={'schema':'tukuyo.doubting_study/1',**({'quick':True} if any('quick' in p for p in ps) else {}),'gates':g,'ok':all(g.values()),'weights':{'A':[far(A['true']),far(A['lies'])],'B':[far(B['true']),far(B['lies'])],'ja':[far(A['ja_true']),far(A['ja_lies'])]},'lives':table,'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parts'},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=('learn','weights','whole','life','screen','cuts','goes_on'));ap.add_argument('--write',action='store_true');ap.add_argument('--data');ap.add_argument('--half',choices=('A','B'));ap.add_argument('--kind',choices=KINDS);ap.add_argument('--second',choices=KINDS,default='honest',help='the second teacher; if a liar, from the first ask on');ap.add_argument('--all-taught',action='store_true');ap.add_argument('--ja',action='store_true');ap.add_argument('--shard',default='1/3');ap.add_argument('--tree',type=path)
    ap.add_argument('--world',type=Path);ap.add_argument('--lives',nargs='*',type=path,default=[]);ap.add_argument('--individual',type=path);ap.add_argument('--work',type=Path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--before',nargs='*',type=Path,default=[],help='the lives of sense_study.py with r39');ap.add_argument('--quick',default='',help='tries the tool: other seeds, 10 lives a shard; never the measurement');a=ap.parse_args();t=time.time()
    global SEED,LIVES
    if a.quick:SEED='r40 try '+a.quick;LIVES=10
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))
if __name__=='__main__':main()
