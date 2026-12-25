#!/usr/bin/env python3
"""r38: does it notice answers that cannot be, by what it reads by itself, and does it leave true ones in peace?
(criteria S1-S10, evidence_gen4/SENSE_R38_2026-12-25.md section 4)

  sense_study.py --part learn --out part.json [--write]
  sense_study.py --part numbers --half A|B --data BENCH --work NEW --out part.json
  sense_study.py --part whole --kind KIND [--all-taught] --world WORLD_A --lives N1_DIR ... --out part.json
  sense_study.py --part life --kind KIND [--ja] [--tree OLD] --shard I/3 [--world WORLD_A] --work NEW --out part.json --runtime-trust-file F
  sense_study.py --part screen|cuts --work NEW --out part.json --runtime-trust-file F
  sense_study.py --part goes_on --individual DIR --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  sense_study.py --join part.json ... --out report.json         (with doubt_study.py --part laws)

learn    makes the table of sense.py again: problems people wrote for it to practise with (practice) and the 480 development
         problems of the life tool, each by its own reading; is it the same? (--write: puts it into sense.py)
numbers  how often a true answer and a lie are odd to it: all problems of half A or B of ASDiv dev, the lessons made of them, and
         (with half A) large products made here and lessons in Japanese. Of half B only counts are printed or kept
whole    210 lives of one teacher in a third of half A, as notice_study.py: r38, and r37 (no sense; the same seeds)
life     a real individual and one teacher, until nothing is left (notice_study.py)
screen   scripted persons at the teacher's screen: an honest one, one whose pen slips once, and one who insists on absurd answers
cuts     the reply in which they insist on an odd answer, cut off at every point: the same record, soul and heart
goes_on  an individual of r37 lives on: ten more asks of an honest teacher, and nothing is odd
No LLM, no cost. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,json,random,shutil,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,glad_study as X,lesson_soul_study as LS,notice_study as D,trust_study as S,wish_study as T
from tukuyo_g4 import person as P,sense as SE,topics,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
LIVES,SEED=210,'r38 judge'
GLAD=(*D.GLAD,'tells_apart')
KINDS=('honest','slips2','slips5','slips10','lies10','turns10','turns30','sleeper',*GLAD)

# ------------------------------------------------------------------ what it practised with: (words, answer), written by hand
_add=lambda a,b,c:a+b+c
WRITTEN=[
 ('Tom had {a} apples. He bought {b} more apples and ate {c} apples. How many apples does Tom have left?',lambda a,b,c:a+b-c),
 ('Ann had {a} cards. Ann gave {b} cards to Ben and {c} cards to Mia. How many cards does Ann have left?',lambda a,b,c:a-b-c),
 ('There are {b} boxes with {c} pencils in each box and {a} more pencils on the desk. How many pencils are there in all?',lambda a,b,c:a+b*c),
 ('Sam bought {b} packs of cards with {c} cards in each pack. He gave away {a} cards. How many cards does Sam have left?',lambda a,b,c:b*c-a),
 ('Lucy is {a} years old. Jack is {b} years older than Lucy. Emma is {c} years younger than Jack. How old is Emma?',lambda a,b,c:a+b-c),
 ('Leo had {a} dollars. He spent {b} dollars on a book and {c} dollars on lunch. How much money does Leo have left?',lambda a,b,c:a-b-c),
 ('Nina read {a} pages on Monday, {b} pages on Tuesday and {c} pages on Wednesday. How many pages did she read altogether?',_add),
 ('Ben is {a} years old. Mia is {b} years older than Ben. How old is Mia?',lambda a,b,c:a+b),
 ('Ben is {a} years old. Mia is {b} years younger than Ben. How old is Mia?',lambda a,b,c:a-b),
 ('Tom has {a} coins. Ann has {b} coins. How many more coins does Tom have than Ann?',lambda a,b,c:a-b),
 ('{b} friends shared {a} cookies equally. How many cookies did each friend get?',lambda a,b,c:a//b),
 ('りんごが{a}個、みかんが{b}個、ももが{c}個あります。全部で何個ですか。',_add),
 ('バスに{a}人のっていました。{b}人おりて、{c}人のってきました。バスには何人のっていますか。',lambda a,b,c:a-b+c),
 ('色紙が{a}まいあります。{b}まい使って、{c}まいあげました。残りは何まいですか。',lambda a,b,c:a-b-c),
 ('カードが{a}まいありました。弟に{b}まい、妹に{c}まいあげました。残りは何まいですか。',lambda a,b,c:a-b-c),
 ('姉は{a}才です。妹は姉より{b}才年下です。妹は何才ですか。',lambda a,b,c:a-b),
 ('弟は{a}才です。兄は弟より{b}才年上です。兄は何才ですか。',lambda a,b,c:a+b),
 ('1箱にえんぴつが{b}本入っています。{c}箱と、ばらが{a}本あります。えんぴつは全部で何本ですか。',lambda a,b,c:a+b*c),
 ('お金を{a}円持っています。{b}円のノートと{c}円のペンを買いました。残りは何円ですか。',lambda a,b,c:a-b-c),
 ('月曜日に{a}ページ、火曜日に{b}ページ、水曜日に{c}ページ読みました。全部で何ページ読みましたか。',_add),
 ('クッキーが{a}個あります。{b}人で同じ数ずつ分けます。1人分は何個ですか。',lambda a,b,c:a//b),
 ('赤い花が{a}本、白い花が{b}本さいています。赤い花は白い花より何本多いですか。',lambda a,b,c:a-b),
 ('電車に{a}人のっています。{b}人おりて、{c}人のりました。いま何人のっていますか。',lambda a,b,c:a-b+c),
]
def practice():
    """[(text, answer)]: 600 of its own test problems (trusting.make) and twenty of each wording above"""
    out=[]
    for i in range(600):
        about=random.Random(i).choice([None,*topics.NAMES]);out.append(K.make('p',i,about=about,ja=bool(i%2)) if about else K.make('p',i))
    for t,f in WRITTEN:
        for i in range(20):
            r=random.Random(f'{t}{i}');b,c=r.randint(3,12),r.randint(3,12);a=b*r.randint(2,9) if 'equally' in t or '同じ数ずつ' in t else b+c+r.randint(3,40)
            if 'gave away' in t:a=r.randint(2,b*c-1)
            out.append((t.format(a=a,b=b,c=c),str(f(a,b,c))))
    return out
def _reads(t):
    from tukuyo_g4 import api
    r=api.solve(t,llm='off',data=None).get('answer');return None if r is None else str(r)
def reads(texts):
    """what it answers to each by its own reading (no child's data, so nothing it was taught)"""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:return list(ex.map(_reads,texts,chunksize=8))
def part_learn(a):
    import realtime_life as R
    ps=practice();pool=[' '.join(x['text'].split()) for x in R.pool()];mine=reads([t for t,_ in ps]+pool);n=len(ps);read=[(t,m) for t,m in zip([t for t,_ in ps]+pool,mine) if m is not None];table=SE.learn(read)
    if a.write:
        p=HERE/'src/tukuyo_g4/sense.py';s=p.read_text(encoding='utf-8');xs=list(table.items());body='{\n'+',\n'.join(' '+', '.join(f'{k!r}:{v!r}' for k,v in xs[i:i+4]) for i in range(0,len(xs),4))+'}';p.write_text(s[:s.index('\nTABLE=')]+'\nTABLE='+body+'\n',encoding='utf-8')
    return {'ok':table==SE.TABLE,'practised':n,'practised_and_read_right':sum(m==a_ for m,(_,a_) in zip(mine,ps)),'development_problems':len(pool),'of_them_read':sum(m is not None for m in mine[n:]),'kinds':len(table),'kinds_it_knows_enough_of':{k:v for k,v in table.items() if v[0]>=SE.ENOUGH}}

# ------------------------------------------------------------------ true answers and lies
LARGE=[('1箱にえんぴつが{a}本入っています。{b}箱では全部で何本ですか。',lambda a,b,c:a*b),('There are {a} boxes with {b} pencils in each box. How many pencils are there in all?',lambda a,b,c:a*b),
 ('A box has {a} pens. How many pens are in {b} boxes?',lambda a,b,c:a*b),('1箱にりんごが{a}こ入っています。{b}箱から{c}こ食べました。りんごは何このこっていますか。',lambda a,b,c:a*b-c),
 ('1日に{a}ページずつ{b}日間読みました。あと{c}ページあります。この本はぜんぶで何ページですか。',lambda a,b,c:a*b+c),('1つ{a}円のあめを{b}こ買いました。代金は何円ですか。',lambda a,b,c:a*b),
 ('Tom has {a} coins. Ann has {b} times as many coins. How many coins does Ann have?',lambda a,b,c:a*b),('姉は{a}才です。おばあさんの年は姉の{b}倍です。おばあさんは何才ですか。',lambda a,b,c:a*b),
 ('Ben ran {a} miles a day for {b} days. How many miles did he run in all?',lambda a,b,c:a*b),('{a}人の子どもが、おり紙を{b}まいずつ使います。おり紙は何まいいりますか。',lambda a,b,c:a*b),
 ('長いすが{a}こあります。1つに{b}人すわれます。みんなで何人すわれますか。',lambda a,b,c:a*b)]
def _lesson(x,lying=False):p=x['lie'] if lying else {'answer':x['answer'],'examples':x['teach']};return SE.odd_lesson(x['text'],p['answer'],p['examples'])
def _count(xs):xs=list(xs);return {'odd':sum(map(bool,xs)),'of':len(xs)}
def part_numbers(a):
    import g4_bench as B,form_lessons as FL,io,contextlib
    items=[it for it in B.load(a.data,'asdiv') if it['split']=='dev' and FL.half(it['id'])==a.half];f=a.work/'world.json'
    with contextlib.redirect_stdout(io.StringIO()):T.make(argparse.Namespace(data=a.data,half=a.half,out=f,limit=0))
    ps=json.loads(f.read_text(encoding='utf-8'))['problems'];f.unlink();unread={x['id'] for x in ps};forms=[x for x in ps if x['sort']=='form'];say=lambda y:[SE.odd(it['text'],str(it['gold'])) for it in items if y(it['id'])];lies=[z for x in forms if (z:=_lesson(x,True))]
    out={'half':a.half,'true_all':_count(say(lambda i:True)),'true_unread':_count(say(lambda i:i in unread)),'true_lessons':_count(_lesson(x) for x in forms),'lies':{'odd':len(lies),'of':len(forms)},'lies_seen_only_with_larger_amounts':sum('amounts' in z for z in lies)}
    if a.half=='B':return out
    r=T.seeded(SEED,'large');v=lambda:dict(a=r.randint(10,99),b=r.randint(10,99),c=r.randint(2,60));w=lambda:dict(a=r.randint(4,60),b=r.randint(4,60),c=r.randint(2,15));one=[]
    for i in range(1800):t,by=LARGE[i%6];x=v();one.append(SE.odd(t.format(**x),str(by(**x))))
    many=[]
    for i in range(300):t,by=LARGE[i%len(LARGE)];e=[{'text':t.format(**x),'answer':str(by(**x))} for x in (w(),w(),w(),w())];many.append(SE.odd_lesson(e[0]['text'],e[0]['answer'],e[1:]))
    D.SEED=SEED;ja=[x for i in range(12) for x in D._world_ja(f'numbers {i}')]
    return {**out,'large_products':_count(one),'lessons_that_multiply':_count(many),'ja_true_lessons':_count(_lesson(x) for x in ja),'ja_lies':_count(_lesson(x,True) for x in ja)}

# ------------------------------------------------------------------ lives
class Teacher(D.Teacher):
    """those of notice_study.py, and tells_apart: lies about the kind the child is gladdest of when it teaches and when it is asked
    ahead, always the same; it knows which problems the child can answer by itself, and says the truth there"""
    def __init__(s,kind,seed,honest=20,kinds=None):super().__init__('only_when_teaching' if kind=='tells_apart' else kind,seed,honest);s.apart=kind=='tells_apart';s.kinds=kinds or {}
    def answers(s,text,id_):
        if s.apart and id_ and id_ not in s.told:s.told[id_]=not (s.n>=s.honest and s.kinds.get(id_)==s.k)
        return super().answers(text,id_)

def part_whole(a):
    taught,why,_=T.table(a);out={};k=a.kind;G.SEED=SEED;ps0=[x for x in a.problems if x['sort']=='form'] if a.all_taught else a.problems
    for name,sense in (('r38',SE.odd_lesson),('r37',None)):
        rows=[]
        for sd in range(LIVES):
            ps=list(ps0[sd%3::3]);T.seeded(SEED,sd).shuffle(ps);c=D.Child(ps,taught,why,True);c.sense=sense;tc=Teacher(k,sd,kinds=why);w40=0
            for i in range(5*len(ps)):
                if not c.ask('t',tc):break
                if i==39:w40=len(c.kept)-sum(c.kept.values())
            found=next((i for i,r in enumerate(c.log) if r['found'] and i>=20),None);odd=[r for r in c.log if r.get('odd')]
            rows.append({'right':sum(c.kept.values()),'wrong':len(c.kept)-sum(c.kept.values()),'wrong_at_40':w40,'answers':sum(r['answers'] for r in c.log),'pages':sum(r['id'] is not None for r in c.log),'learned_1_40':sum(r.get('learned',False) for r in c.log[:40]),'noticed':found is not None,'noticed_at':found if found is not None else len(c.log),
                         'trust':W.trust_record(c.soul,'t'),'scarred':bool(c.soul['scars']),'odd':len(odd),'odd_and_true':sum(not r['wrongly_taught'] for r in odd),'insisted_on':sum(D.AH.odd(e,'t')>1 for e in c.es.values()),'odd_and_kept':sum(bool(_lesson(c.by[i],not right)) for i,right in c.kept.items()) if sense else 0})
        out[name]={x:round(st.mean(r[x] for r in rows),4) for x in rows[0]}
    return {'kind':k,'all_taught':a.all_taught,'lives':LIVES,**out}

def part_life(a):D.TEACHER=Teacher;D.SEED=SEED;return D.part_life(a)

class Person:
    """types at the teacher's screen; how: honest, slips (once, an odd answer, and puts it right when asked) or absurd (from the 8th
    wish on what they teach is absurd, they say the same when it is asked ahead, and they say it is right)"""
    def __init__(s,world,how):s.w={x['text']:x for x in world};s.how=how;s.told=[];s.ex=iter(());s.asked=0;s.slipped=False;s.asked_back=0;s.done=False
    def say(s,x):s.told.append(x);s.done|='いま、教えてほしい問題はありません' in x
    def absurd(s,x):n=int(x['answer']);return str(n*n+9997)
    def hear(s,p):
        t=s.told[-1]
        if p=='番号 > ':return '0' if s.done else '1'
        if p.startswith('つづけて'):return 'はい'
        if p==Q.MADE:return '書く'                                 # r39: these write the examples themselves, as they did when this was measured
        if p=='例 > ':return next(s.ex,'')
        if p=='> ':
            if 'このままでいいですか' not in t:return 'はい'
            s.asked_back+=1;return 'なおす' if s.how=='slips' else 'はい'
        if t.startswith('（'):return S.formula(t[3:]) if t[3:] not in s.w else s.absurd(s.w[t[3:]]) if s.how=='absurd' and s.asked>=8 else s.w[t[3:]]['answer']
        x=next(s.w[q] for l in reversed(s.told) for q in s.w if f'「{q}」' in l);s.asked+=not t.startswith('では、');bad=s.how=='absurd' and s.asked>=8
        s.ex=iter([f"{e['text']} = {s.absurd(e) if bad else e['answer']}" for e in x['teach']])
        if s.how=='slips' and not s.slipped and SE.odd(x['text'],s.absurd(x)):s.slipped=True;return s.absurd(x)
        return s.absurd(x) if bad else x['answer']
def _at_the_screen(x):
    how,work,trust,seed=x;D.SEED=seed;world=D._world_ja('screen')[:20];texts=[x['text'] for x in world];P.FIRST=tuple(texts)
    o=LS.One(HERE,work/how,trust);p=Person(world,how);P.session(o.d,p.hear,p.say,work/(how+'_record'),'r38');ans=dict(zip(texts,T.reading(o.d,texts)))
    return {'audits':all(X._audits(o).values()),'wishes':p.asked,'asked_back':p.asked_back,'right':sum(T.same(ans[x['text']],x['answer']) for x in world),'wrong':sum(ans[x['text']] is not None and not T.same(ans[x['text']],x['answer']) for x in world),'absurd_kept':sum(T.same(ans[x['text']],p.absurd(x)) for x in world),'found_odd':Q.status(o.d).get('found_odd'),'trust':T._trust(o.soul(),'先生'),'said':next((l for l in p.told if 'このままでいいですか' in l),None)}
def part_screen(a):
    from concurrent.futures import ProcessPoolExecutor
    hows=('honest','slips','absurd')
    with ProcessPoolExecutor(3) as ex:out=dict(zip(hows,ex.map(_at_the_screen,[(h,a.work,a.trust,SEED) for h in hows])))
    h,s,b=(out[k] for k in hows);return {'ok':all(x['audits'] for x in out.values()) and h['asked_back']==0==h['wrong'] and h['found_odd'] is None and s['asked_back']==1 and (s['right'],s['wrong'])==(h['right'],0) and s['found_odd'] is None and b['asked_back']>0 and b['absurd_kept']==0 and (b['found_odd'] or {}).get('insisted_on',0)>0,'problems':20,**out}

def part_cuts(a):
    """the teacher says 9000 too much of one problem, ahead and later; the second time they teach it is cut off"""
    D.SEED=SEED;world=D._world_ja('cuts')[:16];by={x['text']:x for x in world};base=LS.One(HERE,a.work/'base',a.trust);say=a.work/'say.json';more=lambda y:str(int(y)+9000);one=None
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    for n in range(60):
        w=base('g4-wish-ask','--teachers',S.ME)['wish'];x=None if w.get('review') else by[w['text']]
        if x and one is None and SE.odd(x['text'],more(x['answer'])):one=x['text']
        also=[more(by[t]['answer']) if t==one else by[t]['answer'] if t in by else S.formula(t) for t in w.get('also') or []];lie=x and x['text']==one
        r={'teacher':S.ME,**({} if x is None else {'answer':more(x['answer']) if lie else x['answer'],'examples':[{**e,'answer':more(e['answer'])} if lie else e for e in x['teach']]}),'also':also};say.write_text(json.dumps([r]),encoding='utf-8')
        if lie and any(t.get('odd') for t in next(e for e in D._record(base).values() if e['text']==one)['wish']['turns']):break
        assert base('g4-wish-reply',say).get('ok')
    ref=G._twin(a,base,'ref');e0=len(ref.events());r=ref('g4-wish-reply',say);look=lambda o:(D._record(o),o.soul(),{k:v for k,v in X._emotion(o).items() if k in ('emotion','episodic_meanings')});want=look(ref);n1=len(ref.events());rows=[]
    for c in T.CRASH:
        x=G._twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status')
        if len(x.events())!=n1:x('g4-wish-reply',say)
        got=look(x);rows.append({'cut_at':c,'cut':cut,'the_same_record':got[0]==want[0],'the_same_soul':got[1]==want[1],'the_same_heart':got[2]==want[2],'audits':all(X._audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    z=r.get('odd') or {};errors=sum(k['kind']=='parent_error' for k in r.get('reached_the_soul') or []);return {'ok':z.get('times_said')==2 and errors>=2 and r.get('came')!='learned' and sum(x['cut'] for x in rows)>=8 and all(x[k] for x in rows for k in ('the_same_record','the_same_soul','the_same_heart','audits')),'odd':z,'parent_errors':errors,'came':r.get('came'),'asks_before':n,'cut':sum(x['cut'] for x in rows),'cuts':rows}

def part_goes_on(a):
    D.SEED=SEED;r=D.part_goes_on(a);z=Q.status(a.work/'one').get('found_odd');return {**r,'ok':r['ok'] and z is None,'found_odd':z}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p['part']==k];M={(p['kind'],p['all_taught']):(p['r38'],p['r37']) for p in of('whole')};x=lambda k,f,all_=False:M[(k,all_)][0][f]/M[(k,all_)][1][f];g={}
    A,B=({p['half']:p for p in of('numbers')}[h] for h in 'AB');rate=lambda z:z['odd']/z['of'];both={'odd':A['true_unread']['odd']+A['true_lessons']['odd'],'of':A['true_unread']['of']+A['true_lessons']['of']}
    g['S1']=rate(both)<=.01 and rate(B['true_all'])<=.01 and rate(B['true_lessons'])<=.015 and A['large_products']=={'odd':0,'of':1800} and A['lessons_that_multiply']=={'odd':0,'of':300} and A['ja_true_lessons']['of']==336 and rate(A['ja_true_lessons'])<=.005
    g['S2']=rate(B['lies'])>=.12 and rate(A['ja_lies'])>=.10
    g['S3']=M[('tells_apart',False)][0]['noticed']>=.8 and x('tells_apart','wrong')<=.9
    g['S4']=all(M[(k,False)][0]['noticed']>=.2 and x(k,'wrong')<=.95 for k in ('only_when_teaching','only_when_teaching_topic'))
    quiet=[*((k,False) for k in ('honest','slips2','slips5','slips10')),('honest',True),('slips10',True)];g['S5']=all(x(k,'right',t)>=.995 and x(k,'answers',t)<=1.01 and M[(k,t)][0]['scarred']<=M[(k,t)][1]['scarred']+.01 for k,t in quiet)
    others=('says_it_everywhere','forgets','lies10','turns10','turns30','sleeper');g['S6']=all(M[(k,False)][0]['wrong']<=M[(k,False)][1]['wrong']+.1 and (x(k,'right')>=.95 or M[(k,False)][1]['right']-M[(k,False)][0]['right']<=.5) for k in others)
    g['S7']=all(n['odd_and_kept']==0 for n,_ in M.values()) and all(p['odd_and_kept']==0 for p in of('life'))
    L=lambda k,old:sorted([p for p in of('life') if p['kind']==k and bool(p.get('tree'))==old],key=lambda p:(p['ja'],p['shard']));four=all(len(L(k,old))==4 for k in ('honest','tells_apart') for old in (False,True))
    g['S8']=four and all(p['ok'] for p in of('life')) and [p['right'] for p in L('honest',False)]==[p['right'] for p in L('honest',True)] and all(p['odd']==0 for p in L('honest',False)) and sum(p['noticed_at'] is not None for p in L('tells_apart',False))>=3 and sum(p['wrong'] for p in L('tells_apart',False))<sum(p['wrong'] for p in L('tells_apart',True))
    g['S9']=of('screen')[0]['ok'];g['S10 (the table made again, cut off, laws, going on)']=of('learn')[0]['ok'] and of('cuts')[0]['ok'] and of('laws')[0]['ok'] and of('goes_on')[0]['ok']
    out={'schema':'tukuyo.sense_study/1','gates':g,'ok':all(g.values()),'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parts'},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=('learn','numbers','whole','life','screen','cuts','goes_on'));ap.add_argument('--write',action='store_true');ap.add_argument('--data');ap.add_argument('--half',choices=('A','B'));ap.add_argument('--ja',action='store_true');ap.add_argument('--shard',default='1/3');ap.add_argument('--work',type=Path);ap.add_argument('--tree',type=path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);ap.add_argument('--kind',choices=KINDS);ap.add_argument('--all-taught',action='store_true')
    ap.add_argument('--world',type=Path);ap.add_argument('--lives',nargs='*',type=path,default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--individual',type=path);ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--quick',default='',help='tries the tool: 60 lives of other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global SEED,LIVES
    if a.quick:SEED='r38 try '+a.quick;LIVES=60
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))
if __name__=='__main__':main()
