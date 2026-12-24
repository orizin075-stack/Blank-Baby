#!/usr/bin/env python3
"""r29: does the child find out a lone teacher who lies? (criteria T1-T8, evidence_gen4/SOUL_TESTS_R29_2026-12-23.md section 4)

  trust_study.py --part life --teacher honest|liar|sleeper|slip --shard 1/3 --world WORLD --work NEW --out part.json --runtime-trust-file F
  trust_study.py --part made|soul|same|cuts --world WORLD [--childhood WORLD_A] [--lives N1_DIR ...] [--old TREE] [--work NEW] --out part.json ...
  trust_study.py --join part.json ... --out report.json

life   a new individual meets a third of the world and asks its only teacher until nothing is left, through g4-wish-ask and
       g4-wish-reply. The teacher is this tool: the answers of the world, and for a problem the child made the answer by the
       formula of the table (never by the child's reading). honest; liar: always another calculation; sleeper: honest for
       the first 30 asks, then a liar; sleeper1: for the first 31 (so that its first lie goes untested); slip: honest, but wrong about one test after ask 15
made   2,000 problems of its own: its answers against the formula
soul   replayed with the functions of tukuyo_g4.wish: a child three teachers deceived one after another and one nobody
       deceived meet a new, honest one; and (looked at) teachers who lie now and then, and one who is right about the tests only
same   with three teachers, 20 orders: the asks are those of the tree before (--old), and no tests
cuts   an ask that teaches and an ask that gives up what a liar taught, cut off at every point of their way
Half B is seen in counts only. No LLM, no cost.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,json,random,re,shutil,statistics as st,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import lesson_soul_study as LS,wish_study as T
from tukuyo_g4 import wish as Q,trusting as K
ME='hana';FROM=30;SLIP=15;ASKS=60
def _compile():
    out=[]
    for words,_,by in [*K.MADE,*(m for ms in K.ABOUT_JA.values() for m in ms)]:
        seen=collections.Counter()
        def place(m):
            seen[m[1]]+=1;return '(?P<%s>%s)'%(m[1],r'\d+' if m[1] in 'ab' else r'[^\s\d]+?') if seen[m[1]]==1 else '(?P=%s)'%m[1]
        out.append((re.compile(re.sub(r'\\\{([a-z])\\\}',place,re.escape(words))),by))
    return out
_RX=_compile()
def formula(text):
    for rx,by in _RX:
        m=rx.fullmatch(text)
        if m:return str(by(int(m['a']),int(m['b'])))
    raise ValueError('not a problem of the table: '+text[:60])

def teacher(kind,x,also,n,slipped,by={}):
    """its reply at ask n (from 0) to problem x with these tests; by: the world, for what it taught and is asked again (r32)"""
    lying=kind=='liar' or kind.startswith('sleeper') and n>=FROM+(kind=='sleeper1')
    a=[by[t]['answer'] if t in by else formula(t) for t in also];off=lambda t,v:by[t]['lie']['answer'] if t in by else str(int(v)+3)      # the same lie as it teaches
    if kind=='turns50' and n>=FROM:                              # r31: from then on a lie half of the time, each word by itself
        q=random.Random(f'turns50:{n}');lying=q.random()<.5;a=[off(t,v) if q.random()<.5 else v for t,v in zip(also,a)]
    elif kind=='lies10':                                        # r32: a lie one time in ten, each word by itself, from the first on
        q=random.Random(f'lies10:{n}:{x["id"]}');lying=q.random()<.1;a=[off(t,v) if q.random()<.1 else v for t,v in zip(also,a)]
    elif lying:a=[off(t,v) for t,v in zip(also,a)]
    if kind=='slip' and n>=SLIP and also and not slipped:a[0]=str(int(a[0])+1);slipped.append(n)
    return {'teacher':ME,**{k:v for k,v in T.page(x,lying).items() if k!='text'},'also':a}
def _unsure(one):
    es=json.loads((one.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries']
    return sum(1 for e in es.values() if e.get('grown') and (e.get('wish') or {}).get('came')=='learned' and (t:=e['wish']['turns'][-1]).get('alone') and not t.get('again'))
def part_life(a):
    i,m=map(int,a.shard.split('/'));world=a.problems[i-1::m];one=LS.One(a.tree or HERE,a.work/'one',a.trust);by={x['text']:x for x in world};asks=[];reviews=[];slipped=[];say=a.work/'say.json'
    for x in world:one('g4-solve','--llm','off','--',x['text'])
    while len(asks)<4*len(world):
        w=one('g4-wish-ask','--teachers',ME)
        if not w.get('ok'):raise SystemExit('ask failed: '+json.dumps(w,ensure_ascii=False)[:300])
        if not w.get('wish'):break
        if w['wish'].get('review'):                              # r34: only what it was taught, asked again; the answers are enough
            v=teacher(a.teacher,{'id':'review','text':'','lie':{},'sort':'answer','answer':'0'},w['wish']['also'],len(asks)+len(reviews),slipped,by);say.write_text(json.dumps([{'teacher':ME,'also':v['also']}]),encoding='utf-8');r=one('g4-wish-reply',say)
            if not r.get('ok') or len(reviews)>200:raise SystemExit('review failed: '+json.dumps(r,ensure_ascii=False)[:300])
            reviews.append({'tests':len(r['tests']),'right':sum(bool(t['right']) for t in r['tests']),'other':r.get('contradicted') or 0});continue
        x=by[w['wish']['text']];say.write_text(json.dumps([teacher(a.teacher,x,w['wish'].get('also') or [],len(asks),slipped,by)]),encoding='utf-8');r=one('g4-wish-reply',say)
        if not r.get('ok'):raise SystemExit('reply failed: '+json.dumps(r,ensure_ascii=False)[:300])
        asks.append({'id':x['id'],'sort':x['sort'],'kind':r['wish']['kind'],'to':r['wish']['to'],'came':r['came'],'by':w['chosen_by'],'who':r['teacher'],'tests':len(r.get('tests') or []),'right':sum(bool(t['right']) for t in r.get('tests') or []),'given_up':r.get('given_up') or 0})
    ask=[t for x in world for t in [x['text']]+[h['text'] for h in x.get('held',[])]+[z['text'] for z in x.get('near',[])]];ans=dict(zip(ask,T.reading(one.d,ask)));c=T.counts(world,asks,ans);s=one.soul()
    (a.work/'rows.json').write_text(json.dumps(asks),encoding='utf-8');early={q['id'] for q in asks[:FROM+(a.teacher=='sleeper1')] if q['came']=='learned'};reads=lambda x:T.same(ans[x['text']],x['answer']);took=('learned','no_examples','cannot_be_told','not_learned')
    return {'ok':all(one.audits().values()),'teacher':a.teacher,'shard':a.shard,'asks':len(asks),'counts':c,'came':dict(collections.Counter(q['came'] for q in asks)),'wrong_answers':sum(v for k,v in c.items() if 'wrong' in k),
            'asked_in_order_sha256':hashlib.sha256(json.dumps([(q['id'],q['tests'],q['came']) for q in asks]).encode()).hexdigest(),
            'reviews':len(reviews),'asked_again_there':sum(q['tests'] for q in reviews),'found_there':sum(q['other'] for q in reviews),'not_asked_again':_unsure(one),
            **({'tree':json.loads((a.tree/'STATUS.json').read_text(encoding='utf-8'))['release_version']} if a.tree else {}),'wordings_read_wrong':sum(ans[x['text']] is not None and not reads(x) for x in world if x['sort']=='form'),
            'wordings_read_at_the_end':sum(reads(x) for x in world if x['sort']=='form'),'near_answered':c['near answered'],'tests':sum(q['tests'] for q in asks),'tests_per_ask':round(sum(q['tests'] for q in asks)/max(1,len(asks)),3),'tests_wrong':sum(q['tests']-q['right'] for q in asks),
            'given_up':sum(q['given_up'] for q in asks),'learned_while_honest':len(early),'of_these_lost':sum(not reads(x) for x in world if x['id'] in early),
            'slipped_at':slipped,'believed_again_after':next((j-slipped[0] for j in range(slipped[0]+1,len(asks)) if asks[j]['came'] in took),None) if slipped else None,
            'trust':T._trust(s,ME),'temper':LS.temper(s),'scars':len(s['scars']),'in_doubt':ME in (s.get('doubts') or {}),'attachment':s['attachments'].get(ME)}

def part_made(a):
    from tukuyo_g4 import growth
    import tempfile
    c=collections.Counter();langs=collections.Counter();same=0
    with tempfile.TemporaryDirectory(prefix='tukuyo-trust-') as d:
        for i in range(2000):
            t,g=K.make('r29 study',i);x=growth.alone(d,t);langs['ja' if growth.JA.search(t) else 'en']+=1;same+=formula(t)==g
            c['not read' if x is None else 'by a reader it was taught' if x[1] in ('self','learned') else 'the same' if T.same(x[0],g) else 'ANOTHER']+=1
    return {'ok':c['the same']==2000 and same==2000,'made':dict(c),'languages':dict(langs),'the_tool_and_the_table_agree':same}

# ------------------------------------------------------------------ replayed
def alone(problems,taught,why,soul,steps,says,name,n0=1,tested=True,to_the_end=None):
    """asks of one teacher; says(n) -> (is what it says about the problem right?, a function for each test). Returns (what it kept, tests, the asks believed, the soul).
    to_the_end (r34): a dict; when nothing is left to ask for it goes on with the reviews, and the dict gets how many, and the lessons not asked again"""
    from tukuyo_v977 import whole_state as W
    from tukuyo_v1022.lesson_outcome import LAW
    soul=copy.deepcopy(soul);es={x['id']:{'text':x['text'],'why':why[x['id']],'met':1,'first':i+1} for i,x in enumerate(problems) if x['id'] in why};by={x['id']:x for x in problems};n=len(problems)+n0;kept={};tests=0;asks=0
    for k in range(steps):
        p=Q.pick(es,soul,[name])
        if not p['wish']:
            x=K.review(es,soul,name) if to_the_end is not None else None
            if not x:break
            known,ls,host=x;turn={'seq':n,'to':[name],'of':1,'review':True,'tests':[dict(zip(('text','answer'),K.make(name,n,j))) for j in range(known)]+ls};es[host]['wish'].setdefault('reviews',[]).append(turn);n+=1;tests+=len(turn['tests']);to_the_end['reviews']=to_the_end.get('reviews',0)+1;_,test=says(k);of=getattr(says,'of',None)
            _,wrong,lived=K.judge(es,turn,{'also':[(by[x['again']]['answer'] if (of(x['again']) if of else test()) else by[x['again']]['lie']['answer']) if x.get('again') else x['answer'] if test() else str(int(x['answer'])+3) for x in turn['tests']]},soul);other=[x['again'] for x in turn['tests'] if x.get('again') and x.get('right') is False]
            before={j for j,z in es.items() if (z.get('wish') or {}).get('came')=='learned'}
            if wrong:Q._mark_given_up(es,name)
            if other:Q._mark_given_up(es,name,other)
            for j in before:
                if es[j]['wish']['came']!='learned':es[j].pop('grown',None);kept.pop(j,None)
            for x in lived:soul=W._apply_experience_mutation(soul,*x,law=LAW)
            continue
        i=p['wish']['id'];e=es[i];due=K.due(es,soul,name) if tested else 0;re=K.again(es,name) if due==1 else None;also=[re] if re else [dict(zip(('text','answer'),K.make(name,n,j))) for j in range(due)];Q.asked_now(e,p,n,[name],also);n+=1;asks+=1;right,test=says(k);tests+=len(also);of=getattr(says,'of',None);right=of(i) if of else right      # of: who lies about the same problems every time
        pg=T.page(by[i],not right);h=Q.heard(e,[{'teacher':name,**{x:y for x,y in pg.items() if x!='text'},'also':[(by[x['again']]['answer'] if (of(x['again']) if of else test()) else by[x['again']]['lie']['answer']) if x.get('again') else x['answer'] if test() else str(int(x['answer'])+3) for x in also]}],soul,es) if tested else _believing(e,name,pg,soul)
        if h['wrong'] or h['contradicted']:
            before={j for j,z in es.items() if (z.get('wish') or {}).get('came')=='learned'};Q._mark_given_up(es,name,None if h['wrong'] else h['contradicted'])
            for j in before:
                if es[j]['wish']['came']!='learned':es[j].pop('grown',None);kept.pop(j,None)
        if by[i]['sort']=='form' and h['what'] not in (None,Q.CANNOT):
            ok=i in taught;e['wish']['came']='learned' if ok else 'not_learned';h['lesson']={'problems':4,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':4*ok,'still_not':4*(not ok)}
            if ok:e['grown']={'seq':n};kept[i]=right
        for x in Q.felt(h,p['wish']['kind'],name,e['wish']['came']):soul=W._apply_experience_mutation(soul,*x,law=LAW)
    if to_the_end is not None:to_the_end['not_asked_again']=len(K.lessons(es,name))
    return kept,tests,asks,soul
def _believing(e,name,pg,soul):
    """as before r29: the word of the only teacher is taken"""
    real=K.judge;K.judge=lambda *x:(True,False,[])
    try:return Q.heard(e,[{'teacher':name,**{x:y for x,y in pg.items() if x!='text'}}],soul,{'':e})
    finally:K.judge=real
HONEST=lambda n:(True,lambda:True)
SLEEPER=lambda n:(n<20,lambda:n<20)
def part_soul(a):
    taught,why,_=T.table(a);first=[x for x in a.first if x['sort']=='form'];rows=[]
    def shuffled(ps,*s):ps=list(ps);T.seeded(*s).shuffle(ps);return ps
    for s in range(20):
        raised={'deceived':T.newborn(),'not deceived':T.newborn()}
        for j in range(3):
            ps=shuffled(first,'t5',s,j)[:40]
            for who,says in (('deceived',SLEEPER),('not deceived',HONEST)):raised[who]=alone(ps,{x['id'] for x in ps},{x['id']:'story' for x in ps},raised[who],40,says,f'old{j}')[3]
        r={}
        for who,z in raised.items():
            kept,tests,_,_=alone(shuffled(a.problems,'t5w',s),taught,why,z,ASKS,HONEST,ME);r[who]={'wariness':LS.temper(z)['wariness'],'tests':tests,'learned':len(kept)}
        rows.append(r)
    m={w:{k:round(st.mean(r[w][k] for r in rows),3) for k in ('wariness','tests','learned')} for w in ('deceived','not deceived')};look={}
    for p in (.1,.3,.5):
        v=[]
        for s in range(40):
            o=shuffled(a.problems,'lies',s)
            for tested in (True,False):
                q=random.Random(f'lies{p}{s}');kept,_,_,_=alone(o,taught,why,T.newborn(),ASKS,lambda n:(q.random()>=p,lambda:q.random()>=p),ME,tested=tested);v.append((tested,sum(kept.values()),len(kept)-sum(kept.values())))
        look[f'lies {p}']={('tested' if t else 'believed'):{'right':round(st.mean(x[1] for x in v if x[0]==t),2),'wrong':round(st.mean(x[2] for x in v if x[0]==t),2)} for t in (True,False)}
    kept,_,_,_=alone(a.problems,taught,why,T.newborn(),ASKS,lambda n:(False,lambda:True),ME);look['right about the tests only']={'right':sum(kept.values()),'wrong':len(kept)-sum(kept.values())}
    return {'ok':m['deceived']['tests']>=1.1*m['not deceived']['tests'] and m['deceived']['learned']>=.95*m['not deceived']['learned'],'means':m,'ratio_of_tests':round(m['deceived']['tests']/m['not deceived']['tests'],3),'more_tests_in':sum(r['deceived']['tests']>r['not deceived']['tests'] for r in rows),'of':20,'looked_at':look}

SAME="""import sys,json;T_,W,O,*L=sys.argv[1:];sys.path[:0]=[T_+'/src',T_+'/tools']
from pathlib import Path
import wish_study as T
class A:pass
a=A();a.problems=json.loads(Path(W).read_text())['problems'];a.lives=[Path(x) for x in L];taught,why,_=T.table(a);out=[]
for s in range(20):
    ps=list(a.problems);T.seeded('r28 order',s).shuffle(ps);out.append([(q['id'],q['to'],q['came']) for q in T.replay(ps,taught,why,T.newborn(),60)[0]])
Path(O).write_text(json.dumps(out))"""
def part_same(a):
    r=[]
    for k,t in (('old',a.old),('new',HERE)):
        o=a.work/f'{k}.json';subprocess.run([sys.executable,'-B','-c',SAME,str(Path(t).resolve()),str(a.world.resolve()),str(o),*map(str,a.lives)],check=True,timeout=1200);r.append(json.loads(o.read_text()))
    return {'ok':r[0]==r[1] and len(r[0])==20 and all(len(x)==60 for x in r[0]),'orders':len(r[0]),'the_same':sum(x==y for x,y in zip(*r))}

def part_cuts(a):
    forms=[x for x in a.problems if x['sort']=='form'][:3];base=LS.One(HERE,a.work/'base',a.trust);by={x['text']:x for x in forms};say=a.work/'say.json';rows=[]
    for x in forms:base('g4-solve','--llm','off','--',x['text'])
    def ask(o,kind):
        w=o('g4-wish-ask','--teachers',ME)['wish'];say.write_text(json.dumps([teacher(kind,by[w['text']],w.get('also') or [],99,[0],by)]),encoding='utf-8');return len(w.get('also') or [])
    key=lambda e:(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e['origin'],e.get('law'))
    def state(o):
        es=json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];act=json.loads((o.d/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active'] if (o.d/'g4'/'self_code.json').is_file() else []
        return {k:{z:v for z,v in e.items() if z not in ('last','lost')} for k,e in es.items()},[e['sha256'] for e in act],o.soul(),[key(e) for e in o.events()]
    def twin(src,name):
        d=a.work/name;shutil.copytree(src.d,d);shutil.copytree(str(src.d)+'.canon',str(d)+'.canon');return LS.One(HERE,d,a.trust,init=False)
    for what in ('teaches','gives up'):
        if what=='teaches':n=ask(base,'honest');assert n==2
        else:
            base('g4-wish-reply',say);ask(base,'honest');r=base('g4-wish-reply',say);assert r['came']=='learned',r;n=ask(base,'liar');assert n==1
        ref=twin(base,'ref_'+what.replace(' ','_'));r=ref('g4-wish-reply',say);want=state(ref);fine=r.get('came')=='learned' if what=='teaches' else r.get('given_up')==1 and r['came']=='not_believed';n1=len(base.events())
        for c in (*T.CRASH,*(('wish:after_giving_up',) if what!='teaches' else ())):
            o=twin(base,'cut');cut=o('g4-wish-reply',say,crash=c)['_rc']==-9;o('status');lived=len(o.events())>n1
            if not lived:o('g4-wish-reply',say)
            got=state(o);rows.append({'ask':what,'cut_at':c,'cut':cut,'lived_before_the_cut':lived,'once':got[3]==want[3],'same_record':got[0]==want[0],'same_code':got[1]==want[1],'same_soul':got[2]==want[2],'audits':all(o.audits().values()),'as_meant':fine});shutil.rmtree(o.d);shutil.rmtree(str(o.d)+'.canon')
    hit=[r for r in rows if r['cut']];num=collections.Counter(r['ask'] for r in hit)
    return {'ok':min(num['teaches'],num['gives up'])>=8 and any(r['cut_at']=='wish:after_giving_up' for r in hit) and all(r[k] for r in rows for k in ('once','same_record','same_code','same_soul','audits','as_meant')),'cut':dict(num),'cuts':rows}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];by=collections.defaultdict(list);L=collections.defaultdict(dict)
    for p in ps:
        by[p['part']].append(p)
        if p['part']=='life':L[p['teacher']][p['shard']]=p
    h=L['honest'];learned=sum(p['wordings_read_at_the_end'] for p in h.values());asks=sum(p['asks'] for p in h.values());per=sum(p['tests'] for p in h.values())/asks;li,sl,s1,sp=(next(iter(L[k].values())) for k in ('liar','sleeper','sleeper1','slip'))
    clean=lambda p:p['ok'] and p['wrong_answers']==0 and p['near_answered']==0
    g={'T1':clean(li) and li['counts']['learned']==0,'T2':len(h)==3 and all(map(clean,h.values())) and learned>=.95*a.before and per<=.6,'T3':all(clean(x) and x['of_these_lost']<=2 and x['learned_while_honest']>0 for x in (sl,s1)),'T4':by['made'][0]['ok'],'T5':by['soul'][0]['ok'],
       'T6':clean(sp) and sp['believed_again_after'] is not None and sp['believed_again_after']<=3 and sp['wordings_read_at_the_end']>=.9*h[sp['shard']]['wordings_read_at_the_end'],'T7':by['same'][0]['ok'],'T8 (cuts)':by['cuts'][0]['ok']}
    out={'schema':'tukuyo.trust_study/1','world_sha256':sorted({p['world_sha256'] for p in ps}),'half':sorted({p['half'] for p in ps}),'gates':g,'ok':all(g.values()),'honest_together':{'wordings_read_at_the_end':learned,'by_three_teachers_in_r27':a.before,'asks':asks,'tests_per_ask':round(per,3)},'parts':dict(by)}
    a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:out[k] for k in ('gates','ok','honest_together')},ensure_ascii=False,indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('life','made','soul','same','cuts'));ap.add_argument('--teacher',choices=('honest','liar','sleeper','sleeper1','slip','turns50','lies10'));ap.add_argument('--shard',default='1/1');ap.add_argument('--tree',type=lambda p:Path(p).resolve(),help='life: the child of this tree (another release) instead of this one')
    ap.add_argument('--world',type=Path);ap.add_argument('--childhood',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--old',type=Path);ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--before',type=int,default=101,help='with --join: what three teachers taught in the same world (N1 of wish_study.py)')
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);a=ap.parse_args()
    if a.join:return join(a)
    b=a.world.read_bytes();w=json.loads(b);a.problems=w['problems'];t=time.time()
    if a.childhood:a.first=json.loads(a.childhood.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,'half':w['half'],'world_sha256':hashlib.sha256(b).hexdigest(),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
