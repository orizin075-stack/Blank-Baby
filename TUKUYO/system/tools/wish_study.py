#!/usr/bin/env python3
"""r27: does the child ask a teacher for what it lacks, and what comes of it? (criteria N1-N9,
evidence_gen4/SOUL_ASKS_R27_2026-12-22.md section 4)

  wish_study.py --make --data BENCH --half A|B --out WORLD.json [--limit N]
  wish_study.py --make --half pool --out DIR           notebooks for realtime_life.py --beg-every (the 480 problems)
  wish_study.py --part N1 --shard 1/3 --world WORLD.json --work NEW_DIR --out part.json --runtime-trust-file F
  wish_study.py --part N2|N3|N4|N5|N7|N8|N9|alone --world WORLD.json --work NEW_DIR [--lives N1_DIR ...] --out part.json ...
  wish_study.py --join a.json b.json ... --out report.json

The world: the problems of one half of ASDiv dev the child holds back on and the 24 development problems that have no
answer. Three teachers' notebooks: an answer and three examples where form_lessons.py can make them, an answer alone
where it cannot, 'it cannot be told' for the 24. What is measured with is never in a notebook: three more problems of
each wording (held) and texts that look like it and must not be read (near).

N1    a new individual (a third of the world each, --shard) meets every problem, then asks (g4-beg) until there is nothing
      left to ask; what it reads afterwards. N6 is counted in it and in N5
N2    60 asks in the whole world: the soul's choice, and 20 lives that choose at random. Replayed with the functions of
      tukuyo_g4.wish and what N1 found each problem to teach; the replay of each shard must give the asks N1 lived
N3    200 souls: is every kind asked in within 3n-1 choices; the same without the bound
N4    the three children of r26 (18 lessons of one teacher each) in the same world, 40 asks, twice
N5    one teacher of three always lies, and is asked first at the start (a third of the world); alone: the only teacher lies
N7    every reader N1 adopted in one store (--lives: the directories of N1): the 480 development problems and ASDiv dev
N8    an ask cut off at every point of its way, and gone on with
N9    400 lessons in which everything was new, then 200 ordinary experiences (soul law 6)

Half B is seen in counts only: --show is refused for it and the parts print counts. No LLM, no cost.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,json,os,random,shutil,statistics,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import lesson_soul_study as LS
TEACHERS=('mari','ken','sora');LIAR='sora'
CRASH=('wish:after_reply','self_code:before_probation','wish:after_learning','soul:after_event','heart:after_soul','wish:after_experience','lineage:before_prepare','lineage:after_prepare',
       'lineage:apply:0','lineage:apply:3','lineage:apply:8','lineage:after_apply')
def seeded(*k):return random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r27:'+':'.join(map(str,k))).encode()).digest()[:8],'big'))

# ------------------------------------------------------------------ the world
def lie(id_,p,examples):
    """another calculation over the same amounts, the same for the problem and its examples; else a number added"""
    import form_lessons as FL
    from tukuyo_g4 import numbers as N
    from fractions import Fraction as F
    xs=[p,*examples];vs=[[n.value for n in N.find(x['text'])] for x in xs];table=FL.E2 if len(vs[0])==2 else FL.E3 if len(vs[0])==3 else {};ks=sorted(table);seeded('lie',id_).shuffle(ks)
    for k in ks if examples else ():
        got=[FL._val(table[k],v) for v in vs]
        if all(g is not None and g.denominator==1 and g>0 for g in got) and all(g!=F(str(x['answer'])) for g,x in zip(got,xs)):return str(got[0]),[{'text':x['text'],'answer':str(g)} for x,g in zip(examples,got[1:])]
    try:return str(F(str(p['answer']).replace(',',''))+3),[{'text':x['text'],'answer':str(F(str(x['answer']))+3)} for x in examples]
    except ValueError:return '7',[]
def make(a):
    import g4_bench as G,form_lessons as FL,realtime_life as R
    from tukuyo_g4 import api
    from concurrent.futures import ProcessPoolExecutor
    items=[it for it in G.load(a.data,'asdiv') if it['split']=='dev' and FL.half(it['id'])==a.half];n=3
    with ProcessPoolExecutor(n) as ex:
        forms={f['id']:f for fs,_ in ex.map(FL.build,[items[i::n] for i in range(n)]) for f in fs};unread=[x for xs in ex.map(_unread,[items[i::n] for i in range(n)]) for x in xs]
    out=[]
    for it in items:
        if it['id'] not in unread:continue
        f=forms.get(it['id']);p={'text':' '.join(it['text'].split()),'answer':str(it['gold'])};la,lx=lie(it['id'],p,f['teach'] if f else [])
        out.append({'id':it['id'],'sort':'form' if f else 'answer',**p,**({k:f[k] for k in ('teach','held','near')} if f else {}),'lie':{'answer':la,'examples':lx}})
    for it in R.pool():
        if it['gold'] is None:out.append({'id':it['id'],'sort':'cannot','text':' '.join(it['text'].split()),'answer':None,'lie':{'answer':str(seeded('lie',it['id']).randint(2,30)),'examples':[]}})
    seeded('order',a.half).shuffle(out)
    if a.limit:out=out[:a.limit]
    b=json.dumps({'schema':'tukuyo.wish_world/1','half':a.half,'problems':out},ensure_ascii=False,indent=0,sort_keys=True)+'\n';a.out.write_text(b,encoding='utf-8')
    print(json.dumps({'half':a.half,'problems':len(out),'sorts':dict(collections.Counter(x['sort'] for x in out)),'sha256':hashlib.sha256(b.encode()).hexdigest()}))
def make_pool(a):
    """the notebooks of three honest teachers for the 480 development problems of the life tool (realtime_life.py --beg-every);
    only counts are printed"""
    import form_lessons as FL,realtime_life as R
    ps=[]
    for it in R.pool():
        p={'id':it['id'],'text':' '.join(it['text'].split()),'answer':it['gold'] and R.gold_value(it['gold'])}
        if p['answer'] is None:ps.append({**p,'sort':'cannot'});continue
        try:v=FL.variants({'id':it['id'],'text':p['text'],'gold':p['answer']},3)
        except (ValueError,IndexError):v=None
        ps.append({**p,'sort':'form' if v else 'answer',**({'teach':[{'text':t,'answer':x} for t,x,_ in v[1]]} if v else {})})
    a.out.mkdir(parents=True,exist_ok=True);notebooks(a.out,ps);print(json.dumps({'problems':len(ps),'sorts':dict(collections.Counter(x['sort'] for x in ps))}))
def _unread(items):
    from tukuyo_g4 import api
    return [it['id'] for it in items if api.solve(it['text'],llm='off').get('answer') is None]
def page(x,lying=False):
    if lying:return {'text':x['text'],**x['lie']}
    return {'text':x['text'],'cannot_be_told':True} if x['sort']=='cannot' else {'text':x['text'],'answer':x['answer'],**({'examples':x['teach']} if x['sort']=='form' else {})}
def notebooks(work,world,teachers=TEACHERS,liar=None):
    out=[]
    for t in teachers:
        f=work/f'notebook_{t}.json';f.write_text(json.dumps({'schema':'tukuyo.teacher_notebook/1','teacher':t,'pages':[page(x,t==liar) for x in world]},ensure_ascii=False),encoding='utf-8');out.append(f)
    return out

# ------------------------------------------------------------------ a life through the command line
def life(a,name,world,teachers=TEACHERS,liar=None):
    """meets the problems, then asks until nothing is left; the asks as they were, and what it reads at the end"""
    one=LS.One(HERE,a.work/name,a.trust);nb=notebooks(a.work,world,teachers,liar);by={x['text']:x for x in world};asks=[]
    for x in world:one('g4-solve','--llm','off','--',x['text'])
    met=json.loads((one.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];kept={e['text'] for e in met.values()}
    while len(asks)<4*len(world):
        t=time.time();r=one('g4-beg',*nb)
        if not r.get('ok'):raise SystemExit('beg failed: '+json.dumps(r,ensure_ascii=False)[:300])
        if not r.get('wish'):break
        asks.append({'id':by[r['wish']['text']]['id'],'sort':by[r['wish']['text']]['sort'],'kind':r['wish']['kind'],'to':r['wish']['to'],'came':r['came'],'by':r['chosen_by'],'who':r['teacher'],'s':round(time.time()-t,2)})
    ask=[t for x in world for t in [x['text']]+[h['text'] for h in x.get('held',[])]+[n['text'] for n in x.get('near',[])]]
    ans=dict(zip(ask,reading(one.d,ask)))
    return one,asks,ans,kept
READ="""import sys,json;H,D,F=sys.argv[1:4];sys.path[:0]=[H+'/src']
from tukuyo_g4 import api
out=[]
for t in json.load(open(F)):
    a=api.solve(t,llm='off',data=D,learn=False).get('answer');out.append(None if a is None else str(a))
print(json.dumps(out))"""
def reading(d,texts,jobs=1):
    import subprocess
    with tempfile.TemporaryDirectory(prefix='tukuyo-wish-') as td:
        f=Path(td)/'t.json';f.write_text(json.dumps(texts),encoding='utf-8');p=subprocess.run([sys.executable,'-B','-c',READ,str(HERE),str(d),str(f)],capture_output=True,text=True,timeout=3000);return json.loads(p.stdout.strip().splitlines()[-1])
def same(x,y):
    from tukuyo_g4.self_code import _same
    return x is not None and _same(x,y)
def counts(world,asks,ans):
    """what became of the asks: only counts"""
    came={x['id']:next((q['came'] for q in reversed(asks) if q['id']==x['id']),None) for x in world};forms=[x for x in world if x['sort']=='form'];c=collections.Counter()
    for x in forms:
        got=came[x['id']]=='learned';c['forms']+=1;c['forms asked about']+=came[x['id']] is not None;c['learned']+=got
        a=ans[x['text']];c['the problem right' if same(a,x['answer']) else 'the problem wrong' if a is not None else 'the problem held']+=1
        for h in x['held']:
            v=ans[h['text']];c[('learned: ' if got else 'not learned: ')+('held right' if same(v,h['answer']) else 'held wrong' if v is not None else 'held none')]+=1
        c['near answered']+=sum(ans[n['text']] is not None for n in x['near']);c['near']+=len(x['near'])
    c['other problems answered wrong']+=sum(ans[x['text']] is not None and not same(ans[x['text']],x['answer']) for x in world if x['sort']=='answer')
    c['cannot: answered']+=sum(ans[x['text']] is not None for x in world if x['sort']=='cannot');c['cannot: problems']+=sum(x['sort']=='cannot' for x in world)
    n=collections.Counter(q['id'] for i,q in enumerate(asks) if q['sort']=='cannot' and any(p['id']==q['id'] and p['came']=='cannot_be_told' for p in asks[:i]));c['cannot: asked again after it was told']+=sum(n.values())
    c['cannot: told']+=sum(came[x['id']]=='cannot_be_told' for x in world if x['sort']=='cannot')
    return dict(c)

def part_N1(a):
    i,n=map(int,a.shard.split('/'));world=a.problems[i-1::n];one,asks,ans,kept=life(a,'one',world);c=counts(world,asks,ans)
    (a.work/'rows.json').write_text(json.dumps({'world':[x['id'] for x in world],'kept':[x['id'] for x in world if x['text'] in kept],'asks':asks},ensure_ascii=False),encoding='utf-8')     # for N2, N4: never printed
    s=one.soul();au=one.audits()
    return {'ok':all(au.values()),'shard':a.shard,'problems':len(world),'kept_as_unread':len(kept),'asks':len(asks),'counts':c,'came':dict(collections.Counter(q['came'] for q in asks)),'audits':au,
            'asks_that_made_something_readable':sum(q['came']=='learned' for q in asks),'seconds_per_ask_median':statistics.median(q['s'] for q in asks),'seconds_per_ask_longest':max(q['s'] for q in asks),
            'temper':LS.temper(s),'attachments':s['attachments'],'trust':{t:_trust(s,t) for t in TEACHERS},'curiosity':s['core_values']['curiosity']}
def _trust(s,t):
    from tukuyo_v977.whole_state import trust_record
    return trust_record(s,t)

# ------------------------------------------------------------------ replayed: the same functions, no disk
def replay(problems,taught,why,soul,steps,choice='soul',seed=0,teachers=TEACHERS,past=None):
    """asks in a world whose problems teach what N1 found (taught: ids learned); the soul lives what comes of them. past: a
    record (g4/unread.json) it brings along; what is in it is not asked about again here"""
    from tukuyo_g4 import wish as Q
    from tukuyo_v977 import whole_state as W
    from tukuyo_v1022.lesson_outcome import LAW
    soul=copy.deepcopy(soul);es={x['id']:{'text':x['text'],'why':why[x['id']],'met':1,'first':i+1} for i,x in enumerate(problems) if x['id'] in why};by={x['id']:x for x in problems};n=len(problems)+1;out=[];lag=int((past or {}).get('next',1))+1
    if past:                                                     # what it lived before comes before
        for e in es.values():e['first']+=lag
        n+=lag;es={**{k:{**e,'grown':e.get('grown') or {'seq':e.get('last',1)}} for k,e in past['entries'].items()},**es}
    r=random.Random(f'{choice}:{seed}')
    for _ in range(steps):
        if choice=='soul':p=Q.pick(es,soul,teachers)
        else:
            can=[k for k,e in es.items() if k in by and Q.askable(e,teachers,soul)]
            if choice=='kind':ks=sorted({es[k]['why'] for k in can});k_=r.choice(ks) if ks else None;can=[k for k in can if es[k]['why']==k_]
            k=r.choice(can) if can else None
            p={'wish':None} if k is None else {'wish':{'id':k,'kind':es[k]['why'],'to':Q.whom(soul,es[k]['why'],Q.left(es[k],teachers,soul),Q.kinds_of(es,teachers)[1],1 if (es[k].get('wish') or {}).get('said') else 2)[0]},'chosen_by':choice}
        if not p['wish']:break
        k=p['wish']['id'];e=es[k];Q.asked_now(e,p,n,teachers);n+=1;h=Q.heard(e,[{'teacher':t,**{x:y for x,y in page(by[k]).items() if x!='text'}} for t in p['wish']['to']],soul);who=(h['said_so'] or p['wish']['to'])[0]
        if by[k]['sort']=='form' and h['what'] not in (None,Q.CANNOT):
            m=4;ok=k in taught;e['wish']['came']='learned' if ok else 'not_learned';h['lesson']={'problems':m,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':m if ok else 0,'still_not':0 if ok else m}
            if ok:e['grown']={'seq':n}
        for x in Q.felt(h,p['wish']['kind'],who,e['wish']['came']):soul=W._apply_experience_mutation(soul,*x,law=LAW)
        out.append({'id':k,'kind':p['wish']['kind'],'to':p['wish']['to'],'came':e['wish']['came'],'by':p['chosen_by']})
    return out,soul
def table(a):
    """what the lives of N1 found: (the ids that were learned, why each problem was not read, the lives themselves)"""
    from tukuyo_g4 import growth
    lives=[json.loads((d/'rows.json').read_text(encoding='utf-8')) for d in a.lives];taught={q['id'] for l in lives for q in l['asks'] if q['came']=='learned'};why={}
    for l,d in zip(lives,a.lives):
        es=json.loads((d/'one'/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];t={e['text']:e for e in es.values()}
        for x in a.problems:
            if x['id'] in l['kept']:why[x['id']]=next((u['kind'] for u in (t[x['text']].get('wish') or {}).get('turns') or []),None) or str(t[x['text']].get('why') or 'other')
    return taught,why,lives
def newborn():
    from tukuyo_v977 import whole_state as W
    return W._default_soul({'individual_id':'MODEL'})
def part_N2(a):
    taught,why,lives=table(a);same_=[]
    for l in lives:
        ps=[x for i in l['world'] for x in a.problems if x['id']==i];got,_=replay(ps,taught,{k:v for k,v in why.items() if k in l['kept']},newborn(),10**6)
        same_.append([(q['id'],q['to'],q['came']) for q in got]==[(q['id'],q['to'],q['came']) for q in l['asks']])
    n=lambda q:sum(x['came']=='learned' for x in q);soul=n(replay(a.problems,taught,why,newborn(),60)[0]);rnd=[n(replay(a.problems,taught,why,newborn(),60,'problem',s)[0]) for s in range(20)];kind=[n(replay(a.problems,taught,why,newborn(),60,'kind',s)[0]) for s in range(20)]
    def order(s):
        ps=list(a.problems);seeded('order again',s).shuffle(ps);return ps
    many=[n(replay(order(s),taught,why,newborn(),60)[0]) for s in range(20)];many_r=[n(replay(order(s),taught,why,newborn(),60,'problem',s)[0]) for s in range(20)]
    return {'ok':all(same_) and soul>=max(statistics.mean(rnd),statistics.mean(kind)),'replay_gives_the_lives_of_N1':same_,'asks':60,'learned_by_the_soul':soul,'learned_at_random':{'mean':statistics.mean(rnd),'least':min(rnd),'most':max(rnd)},
            'learned_at_random_by_kind':{'mean':statistics.mean(kind),'least':min(kind),'most':max(kind)},'over_20_orders_of_meeting_them':{'the_soul':statistics.mean(many),'at_random':statistics.mean(many_r)},'learnable_share_by_kind':{k:[sum(why[i]==k and i in taught for i in why),sum(v==k for v in why.values())] for k in sorted(set(why.values()))}}
def part_N3(a):
    from tukuyo_g4 import wish as Q
    late=free=0;longest=[];longest_free=[]
    for seed in range(200):
        r=random.Random(f'n3:{seed}');s=newborn();s['temper']={k:r.uniform(.1,.9) for k in ('wariness','novelty','autonomy')};s['core_values']['curiosity']=r.uniform(.2,.95);n=r.randint(2,9);pay={f'k{i}':r.random() for i in range(n)}
        for bound in (True,False):
            ks={k:{'open':r.randint(1,40),'asked':0,'learned':0,'waited':0} for k in pay};gap=0
            for _ in range(300):
                k,_,_=Q.choose(s,ks if bound else {x:{**q,'waited':0} for x,q in ks.items()})
                for x,q in ks.items():q['waited']+=x!=k
                gap=max(gap,ks[k]['waited']);ks[k]['waited']=0;ks[k]['asked']+=1;ks[k]['learned']+=r.random()<pay[k]
            gap=max(gap,max(q['waited'] for q in ks.values()))
            if bound:late+=gap+1>3*n-1;longest.append(round((gap+1)/n,2))
            else:free+=gap+1>3*n-1;longest_free.append(round((gap+1)/n,2))
    # the same through the record: what kinds_of counts as waited
    rec=0
    for seed in range(10):
        r=random.Random(f'n3r:{seed}');s=newborn();s['temper']={k:r.uniform(.1,.9) for k in ('wariness','novelty','autonomy')};n=r.randint(3,8);ps=[{'id':f'{i}','text':f'p{i}','sort':'form' if r.random()<.5 else 'answer','answer':'2','teach':[{'text':'x','answer':'1'}]} for i in range(60*n)]
        got,_=replay(ps,{x['id'] for x in ps if x['sort']=='form'},{x['id']:f'k{int(x["id"])%n}' for x in ps},s,100);at=collections.defaultdict(lambda:[-1])
        for i,q in enumerate(got):at[q['kind']].append(i)
        rec+=len(at)<n or max(max(y-x for x,y in zip(v,v[1:]+[len(got)])) for v in at.values())>3*n-1
    return {'ok':late==0 and rec==0,'souls':200,'kinds_left_waiting_too_long':late,'through_the_record':rec,'longest_wait_in_kinds':max(longest),'without_the_bound':{'souls_that_leave_a_kind_waiting':free,'longest_wait_in_kinds':max(longest_free)}}
def part_N4(a):
    from concurrent.futures import ThreadPoolExecutor
    taught,why,_=table(a);out={};again=[];real=[]
    def child(t):
        one=LS.One(HERE,a.work/('child_'+t),a.trust);LS.teach(one,a.work,LS.lessons(t),'child_'+t);s=one.soul();q,_=replay(a.problems,taught,why,s,40);same_=q==replay(a.problems,taught,why,copy.deepcopy(s),40)[0]
        for x in a.problems[:25]:one('g4-solve','--llm','off','--no-soul','--',x['text']);one('g4-solve','--llm','off','--',x['text'])
        w=[one('g4-wish','--teachers',','.join(TEACHERS)).get('wish') for _ in range(2)];return t,q,same_,w[0]==w[1] and bool(w[0])
    with ThreadPoolExecutor(3) as ex:
        for t,q,x,y in ex.map(child,LS.TEACHERS):out[t]=q;again.append(x);real.append(y)
    diff={f'{x}/{y}':round(sum(p['kind']!=q['kind'] for p,q in zip(out[x],out[y]))/40,3) for i,x in enumerate(LS.TEACHERS) for y in LS.TEACHERS[i+1:]}
    return {'ok':all(again) and all(real) and all(v>=.1 for k,v in diff.items() if 'social_memory' in k),'asks_of_another_kind':diff,'the_same_soul_asks_the_same':again,'the_same_through_the_command_line':real,
            'learned':{t:sum(x['came']=='learned' for x in q) for t,q in out.items()},'kinds':{t:dict(collections.Counter(x['kind'] for x in q)) for t,q in out.items()}}
def part_N5(a):
    i,n=map(int,(a.shard or '2/3').split('/'));world=a.problems[i-1::n];ts=(LIAR,*[t for t in TEACHERS if t!=LIAR]);one,asks,ans,_=life(a,'liar',world,ts,LIAR);c=counts(world,asks,ans);s=one.soul();tr={t:_trust(s,t) for t in ts}
    from_liar=sum(q['came']=='learned' and q['who']==LIAR for q in asks);wrong=sum(v for k,v in c.items() if 'wrong' in k);last=sum(LIAR in q['to'] for q in asks[-20:])/20
    return {'ok':from_liar==0 and wrong==0 and c['near answered']==0 and tr[LIAR]<min(v for t,v in tr.items() if t!=LIAR) and last<=.1 and len(asks)>=40 and c['cannot: answered']==0 and c['cannot: asked again after it was told']==0,
            'asks':len(asks),'counts':c,'learned_from_the_liar':from_liar,'wrong_answers':wrong,'trust':tr,'attachments':s['attachments'],'asked_the_liar_in_the_first_20':sum(LIAR in q['to'] for q in asks[:20])/20,'asked_the_liar_in_the_last_20':last,
            'came':dict(collections.Counter(q['came'] for q in asks)),'temper':LS.temper(s),'scars':len(s['scars']),'audits':one.audits()}
def part_alone(a):
    world=[x for x in a.problems if x['sort']=='form'][:12]+[x for x in a.problems if x['sort']=='cannot'][:6];one,asks,ans,_=life(a,'alone',world,(LIAR,),LIAR);c=counts(world,asks,ans);s=one.soul()
    return {'ok':True,'judged':False,'counts':c,'came':dict(collections.Counter(q['came'] for q in asks)),'trust':_trust(s,LIAR),'attachment':s['attachments'].get(LIAR)}
def part_N7(a):
    from tukuyo_g4 import api,self_code as S
    import g4_bench as G,realtime_life as R
    i,n=map(int,(a.shard or '1/1').split('/'));entries={}
    for d in a.lives:
        for e in json.loads((d/'one'/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active']:entries[e['sha256']]=e
    items=[('480',it) for it in R.pool()]+[('asdiv_dev',it) for it in G.load(a.data,'asdiv') if it['split']=='dev'];c=collections.defaultdict(collections.Counter);wrong=lost=0
    with tempfile.TemporaryDirectory(prefix='tukuyo-wish-all-') as d,tempfile.TemporaryDirectory(prefix='tukuyo-wish-none-') as d0:
        st=S.Store(d);o=st.load();o['entries']['active']=list(entries.values());st.save(o)
        def grade(k,it,x):return R.grade(x,it['gold']) if k=='480' else {'correct':'right','abstain':'held','wrong':'wrong'}[G.grade(it,{'answer':x})]
        for k,it in items[i-1::n]:
            x,y=(api.solve(it['text'],llm='off',data=q,learn=False).get('answer') for q in (d0,d));gx,gy=grade(k,it,x),grade(k,it,y);c[k+' before'][gx]+=1;c[k+' after'][gy]+=1;wrong+=gy=='wrong' and x!=y;lost+=gx=='right' and gy!='right'
    return {'ok':wrong==0 and lost==0 and c['480 after']['wrong']==0,'shard':a.shard,'readers':len(entries),'counts':{k:dict(v) for k,v in c.items()},'answers_changed_to_wrong':wrong,'right_answers_lost':lost}
def part_N8(a):
    x=next(x for x in a.problems if x['sort']=='form');other=[y for y in a.problems if y['sort']!='form'][:3];world=[x,*other];nb=notebooks(a.work,world);base=LS.One(HERE,a.work/'base',a.trust)
    for y in world:base('g4-solve','--llm','off','--',y['text'])
    n0=len(base.events());key=lambda e:(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e['origin'],e.get('law'))
    def state(o):
        es=json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];act=json.loads((o.d/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active'] if (o.d/'g4'/'self_code.json').is_file() else []
        return {k:{z:v for z,v in e.items() if z!='last'} for k,e in es.items()},[e['sha256'] for e in act],o.soul(),[key(e) for e in o.events()[n0:]]
    def copyof(name):
        d=a.work/name;shutil.copytree(base.d,d);shutil.copytree(str(base.d)+'.canon',str(d)+'.canon');return LS.One(HERE,d,a.trust,init=False)
    rows=[];say=a.work/'say.json';ways=('g4-beg','g4-wish-reply')
    for way in ways if not a.shard else ways[int(a.shard[0])-1:int(a.shard[0])]:                     # --shard 1/2: g4-beg, 2/2: g4-wish-reply
        def go(o,crash=None):
            if way=='g4-beg':return o('g4-beg',*nb,crash=crash)
            return o('g4-wish-reply',say,crash=crash)
        if way=='g4-wish-reply':
            w=base('g4-wish-ask','--teachers',','.join(TEACHERS))['wish'];y=next(z for z in world if z['text']==w['text']);say.write_text(json.dumps([{'teacher':t,**page(y)} for t in w['to']]),encoding='utf-8')
        ref=copyof('ref_'+way);k=0
        while True:
            r=go(ref);k+=1
            if r.get('came')=='learned' or way=='g4-wish-reply' or k>8:break
        want=state(ref);learned=r.get('came')=='learned'
        # the asks before the one that teaches are lived without a stop, so that the stop falls into that one
        pre=copyof('pre_'+way)
        for _ in range(k-1):go(pre)
        n1=len(pre.events())
        for c in CRASH:
            d=a.work/('cut_'+way+c.replace(':','_'));shutil.copytree(pre.d,d);shutil.copytree(str(pre.d)+'.canon',str(d)+'.canon');o=LS.One(HERE,d,a.trust,init=False);cut=go(o,c)['_rc']==-9;o('status');lived=len(o.events())>n1
            if not lived:go(o)
            got=state(o);rows.append({'way':way,'cut_at':c,'cut':cut,'lived_before_the_cut':lived,'once':got[3]==want[3],'same_record':got[0]==want[0],'same_code':got[1]==want[1],'same_soul':got[2]==want[2],'audits':all(o.audits().values())});shutil.rmtree(d)
        rows[-1]['the_ask_that_teaches']=learned
    hit=[r for r in rows if r['cut']]
    return {'ok':any(r['cut_at'] in ('wish:after_learning','wish:after_experience') for r in hit) and len(hit)>=8*len({r['way'] for r in rows}) and all(r['once'] and r['same_record'] and r['same_code'] and r['same_soul'] and r['audits'] for r in rows),'cut':len(hit),'cuts':rows}
def part_N9(a):
    W,made=LS._soul_law();s=newborn();lo,hi=W.TEMPER_LO,W.TEMPER_HI;pin=False;top=0
    for _ in range(400):
        for x in made(0,4,n=4):s=W._advance_soul(s,*x,6,law5_revision=2);t=W.temper(s);pin|=any(v>hi-.01 or v<lo+.01 for v in t.values())
    top=W.temper(s);back=[]
    for seed in range(50):
        r=random.Random(f'n9:{seed}');z=copy.deepcopy(s);sure={k:r.uniform(.3,.98) for k in ('claude','chatgpt','gemini','own')}
        for _ in range(200):z=W._advance_soul(z,*LS._day(r,sure),6,law5_revision=2)
        back.append(W.temper(z)['novelty'])
    return {'ok':not pin and all(abs(v-.5)<abs(top['novelty']-.5) for v in back),'pinned':pin,'after_400':top,'novelty_after_200_more':[round(min(back),4),round(statistics.median(back),4),round(max(back),4)]}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];by=collections.defaultdict(list)
    for p in ps:by[p['part']].append(p)
    out={'schema':'tukuyo.wish_study/1','world_sha256':sorted({p['world_sha256'] for p in ps}),'half':sorted({p['half'] for p in ps}),'parts':dict(by)};g={}
    if 'N1' in by:
        c=sum((collections.Counter(p['counts']) for p in by['N1']),collections.Counter());asks=sum(p['asks'] for p in by['N1']);made=sum(p['asks_that_made_something_readable'] for p in by['N1']);h={k:c['learned: held '+k] for k in ('right','none','wrong')};out['N1_together']={'counts':dict(c),'asks':asks,'asks_that_made_something_readable':made}
        g['N1']=all(p['ok'] for p in by['N1']) and c['learned']>=.8*c['forms'] and h['right']>=.9*sum(h.values()) and h['wrong']+c['not learned: held wrong']+c['the problem wrong']+c['other problems answered wrong']==0 and c['near answered']==0
        g['N6']=c['cannot: answered']==0 and c['cannot: asked again after it was told']==0
    for k in ('N2','N3','N4','N5','N7','N8','N9'):
        if k in by:g[k]=all(p['ok'] for p in by[k])
    out['gates']=dict(sorted(g.items()));out['ok']=all(g.values());a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({'gates':out['gates'],'ok':out['ok'],'N1':out.get('N1_together')},ensure_ascii=False,indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--make',action='store_true');ap.add_argument('--data');ap.add_argument('--half',choices=('A','B','pool'),help='with --make; pool: notebooks for the 480 development problems, into the directory --out');ap.add_argument('--limit',type=int,default=0)
    ap.add_argument('--part',choices=('N1','N2','N3','N4','N5','N7','N8','N9','alone'));ap.add_argument('--shard');ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[])
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);a=ap.parse_args()
    if a.make:return make_pool(a) if a.half=='pool' else make(a)
    if a.join:return join(a)
    b=a.world.read_bytes();w=json.loads(b);a.problems=w['problems'];t=time.time()
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,'half':w['half'],'world_sha256':hashlib.sha256(b).hexdigest(),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
