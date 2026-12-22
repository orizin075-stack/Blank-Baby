#!/usr/bin/env python3
"""r28: does what a soul has lived show in what it wants to learn? (criteria M1-M6, evidence_gen4/SOUL_LIKES_R28_2026-12-22.md
section 4; M7 and M8 are measured with wish_study.py, realtime_kill_test.py, the suite and the assays)

  likes_study.py --part child --about money|play|school|food|nature|none --childhood WORLD_A --world WORLD --work NEW --out part.json --runtime-trust-file F
  likes_study.py --part replay|bounds|twins --childhood WORLD_A --world WORLD --children DIR ... --lives N1_DIR ... --out part.json
  likes_study.py --join part.json ... --out report.json

child   a new individual learns eight wordings of one topic from its teachers (its childhood, half A), then meets the whole
        world of half B and asks 60 times, all through the command line; none: a newborn without a childhood
replay  the children as they were at the end of childhood (soul and record), in the same world met in 20 orders, 60 asks,
        with the functions of tukuyo_g4.wish: as they are, with the likes taken out of the soul, and by the rule of r27
        (no topics); what each problem teaches is what N1 of wish_study.py found
bounds  200 souls of any temper and any likes: is every kind and every topic asked about in time; and a like after 400
        good lessons and 200 of other things
twins   20 pairs of newborns who differ in the topic of the first thing they learned only
Half B is seen in counts only. No LLM, no cost.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,json,random,shutil,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import lesson_soul_study as LS,wish_study as T
from tukuyo_g4 import wish as Q,topics as P
CHILDREN=('money','play','school','food','nature');CHILDHOOD=8;ASKS=60;ORDERS=20
about=lambda x:P.topic(x['text']) or 'other'

def childhood(world,t):return [x for x in world if x['sort']=='form' and about(x)==t][:CHILDHOOD]
def part_child(a):
    first=childhood(a.first,a.about) if a.about!='none' else [];one=LS.One(HERE,a.work/'one',a.trust);nb=T.notebooks(a.work,first+a.problems);by={x['text']:x for x in first+a.problems};asks=[]
    def beg(k):
        for _ in range(k):
            r=one('g4-beg',*nb)
            if not r.get('ok'):raise SystemExit('beg failed: '+json.dumps(r,ensure_ascii=False)[:300])
            if not r.get('wish'):return
            asks.append({'id':by[r['wish']['text']]['id'],'about':r['wish']['about'] or 'other','kind':r['wish']['kind'],'came':r['came'],'by':r['chosen_by']})
    for x in first:one('g4-solve','--llm','off','--',x['text'])
    beg(len(first));child=len(asks);learned=sum(q['came']=='learned' for q in asks)
    snap=a.work/'childhood';snap.mkdir();shutil.copy(one.d/'v977'/'SOUL_CORE.json',snap/'soul.json')
    if (one.d/'g4'/'unread.json').is_file():shutil.copy(one.d/'g4'/'unread.json',snap/'unread.json')
    for x in a.problems:one('g4-solve','--llm','off','--',x['text'])
    beg(ASKS);later=asks[child:];(a.work/'rows.json').write_text(json.dumps(asks),encoding='utf-8');s=one.soul();c=collections.Counter(q['about'] for q in later)
    return {'ok':len(later)==ASKS,'about':a.about,'childhood':{'asks':child,'learned':learned},'likes_after_childhood':P.likes(json.loads((snap/'soul.json').read_text())) if first else {},'asks_by_topic':dict(c),'asks_by_kind':dict(collections.Counter(q['kind'] for q in later)),
            'learned':sum(q['came']=='learned' for q in later),'learned_by_topic':dict(collections.Counter(q['about'] for q in later if q['came']=='learned')),'chosen_by':dict(collections.Counter(q['by'] for q in later)),
            'likes_at_the_end':P.likes(s),'temper':LS.temper(s),'says':[w['ja'] for w in one('g4-self').get('likes') or []],'audits':one.audits()}

# ------------------------------------------------------------------ replayed
def order(problems,s):
    ps=list(problems);T.seeded('r28 order',s).shuffle(ps);return ps
def without_likes(soul):
    """the same soul, its likes taken out: what it lived about topics is there, but not what it was about"""
    s=copy.deepcopy(soul)
    for k in [k for k in s['themes'] if '/' in k and k.rpartition('/')[2] in P.NAMES]:s['themes'].pop(k)
    return s
class RuleOfR27:
    """the choice without topics"""
    def __enter__(s):s.f=Q.topics_of;Q.topics_of=lambda es,kinds,soul:{t:{'waited':0,'liked':0,'longing':0} for t in s.f(es,kinds,soul)};return s
    def __exit__(s,*x):Q.topics_of=s.f
def kids(a):
    out={}
    for d in a.children:
        r=json.loads((d/'childhood'/'soul.json').read_text());t=json.loads((d.parent/(d.name+'.json')).read_text())['about']
        if t!='none':out[t]=(r,json.loads((d/'childhood'/'unread.json').read_text()))
    assert set(out)==set(CHILDREN),out.keys();return out
def n(q,t=None,learned=False):return sum((t is None or x['about']==t) and (not learned or x['came']=='learned') for x in q)
def tv(q,r):
    c,d=(collections.Counter(x['about'] for x in y) for y in (q,r));return sum(abs(c[t]/len(q)-d[t]/len(r)) for t in set(c)|set(d))/2
def part_replay(a):
    a.problems_=a.problems;taught,why,_=T.table(a);K=kids(a);topic={x['id']:about(x) for x in a.problems}
    def run(o,soul,past,steps=ASKS):
        q=T.replay(o,taught,why,soul,steps,past=past)[0]
        for x in q:x['about']=topic[x['id']]
        return q
    rows=[]
    for s in range(ORDERS):
        o=order(a.problems,s);base=run(o,T.newborn(),None);q={t:run(o,*K[t]) for t in K};z={t:run(o,without_likes(K[t][0]),K[t][1]) for t in K}
        with RuleOfR27():old={t:run(o,*K[t]) for t in K}
        ratio=lambda q:st.mean(n(q[t],t)/max(1,n(base,t)) for t in K);sets={t:{x['id'] for x in q[t] if x['came']=='learned'} for t in K};pairs=[(x,y) for i,x in enumerate(CHILDREN) for y in CHILDREN[i+1:]]
        rows.append({'own':ratio(q),'own_more':sum(n(q[t],t)>n(base,t) for t in K),'without_likes':ratio(z),'r27':ratio(old),'again':all(run(o,*K[t])==q[t] for t in K) if s<3 else True,
                     'learned':st.mean(n(q[t],learned=True) for t in K),'learned_r27':st.mean(n(old[t],learned=True) for t in K),'own_learned':sum(n(q[t],t,True) for t in K),'others_learned':sum(st.mean(n(q[u],t,True) for u in K if u!=t) for t in K),
                     'tv':st.mean(tv(q[x],q[y]) for x,y in pairs),'tv_without_likes':st.mean(tv(z[x],z[y]) for x,y in pairs),'in_common':st.mean(len(sets[x]&sets[y])/max(1,len(sets[x]|sets[y])) for x,y in pairs)})
    m={k:round(st.mean(r[k] for r in rows),4) for k in rows[0] if k!='again'};own=sum(r['own_learned'] for r in rows);oth=sum(r['others_learned'] for r in rows)
    look={}
    for nov in (.3,.9):
        v=[]
        for s in range(5):
            o=order(a.problems,s);base=run(o,T.newborn(),None)
            for t in K:
                z=copy.deepcopy(K[t][0]);z['temper']['novelty']=nov;v.append(n(run(o,z,K[t][1]),t)/max(1,n(base,t)))
        look[f'novelty {nov}']=round(st.mean(v),3)
    return {'ok':m['own']>=1.25 and .95<=m['without_likes']<=1.05 and all(r['again'] for r in rows) and own>=1.15*oth and m['learned']>=.95*m['learned_r27'],'orders':ORDERS,'means':m,'least_own':round(min(r['own'] for r in rows),3),
            'the_same_soul_asks_the_same':all(r['again'] for r in rows),'learned_of_its_own_topic':own,'learned_of_it_by_the_others_mean':round(oth,1),'ratio':round(own/max(1e-9,oth),3),
            'checks':{'M1':m['own']>=1.25,'M2':.95<=m['without_likes']<=1.05 and all(r['again'] for r in rows),'M3':own>=1.15*oth,'M4':m['learned']>=.95*m['learned_r27']},'looked_at':{'own_topic_by_temper':look}}
WORD={'money':'dollars','food':'cookies','animals':'dogs','play':'toys','school':'pencils','travel':'miles','nature':'trees','home':'rooms','other':'things'}
def part_bounds(a):
    i,k=map(int,(a.shard or '1/1').split('/'));late=0;worst=0;free=0
    for seed in range(200)[i-1::k]:
        r=random.Random(f'm5:{seed}');s=T.newborn();s['temper']={x:r.uniform(.1,.9) for x in ('wariness','novelty','autonomy')};ts=r.sample(sorted(WORD),r.randint(2,9));ks=[f'k{j}' for j in range(r.randint(2,8))]
        for t in ts:
            if t!='other':s['themes'][f'g4:asked/{t}']={'weight':r.uniform(-2,2),'encounters':1}
        w={x:r.random()+.05 for x in [*ts,*ks]};ps=[];why={}
        for j in range(240):
            t=r.choices(ts,[w[x] for x in ts])[0];ps.append({'id':str(j),'text':f'{j} {WORD[t]}','sort':'form' if r.random()<.5 else 'answer','answer':'2','teach':[{'text':'x','answer':'1'}],'t':t});why[str(j)]=r.choices(ks,[w[x] for x in ks])[0]
        assert all(about(x)==x['t'] for x in ps);T_={x['id']:x['t'] for x in ps};q,_=T.replay(ps,{x['id'] for x in ps if x['sort']=='form'},why,s,80)
        # a kind or a topic waits while there is something of it nobody was asked about
        left=collections.Counter(why.values());left.update(T_.values());nk,nt=len(set(why.values())),len(set(T_.values()));wait=collections.Counter();seen=set()
        for x in q:
            for z in left:
                if left[z]>0 and z not in (x['kind'],T_[x['id']]):wait[z]+=1
                else:wait[z]=0
                lim=2*(nk if z in ks else nt)+nk+nt;late+=wait[z]>=lim;worst=max(worst,round(wait[z]/lim,3))
            if x['id'] not in seen:seen.add(x['id']);left[x['kind']]-=1;left[T_[x['id']]]-=1
    from tukuyo_v977 import whole_state as W
    s=T.newborn();one=lambda t:(('parent_help',.4,.2,f'g4:asked/{t}@story','mari'),('parent_help',.4,.2,f'g4:asked/{t}@story','ken'),('learning',.5,1.,f'g4:asked/{t}@story','mari'));top=0
    for _ in range(400):
        for x in one('money'):s=W._apply_experience_mutation(s,*x,law=6)
        top=max(top,P.likes(s)['money'])
    before=P.likes(s)['money']
    for j in range(200):s=W._apply_experience_mutation(s,*one(('play','school','food','nature')[j%4])[j%3],law=6)
    after=P.likes(s)['money']
    return {'ok':late==0 and top<2 and after<=.8*before,'souls':len(range(200)[i-1::k]),'left_waiting_too_long':late,'longest_wait_in_parts_of_the_bound':worst,'like_after_400':round(before,4),'after_200_of_other_things':round(after,4)}
def part_twins(a):
    from tukuyo_v977 import whole_state as W
    taught,why,_=T.table(a);topic={x['id']:about(x) for x in a.problems};ts=[t for t in P.NAMES];diff=[];later=[]
    def one(t):
        s=T.newborn();e={'text':f'9 {WORD[t]}','why':'story','met':1,'first':1,'last':1};Q.asked_now(e,{'wish':{'kind':'story','to':['mari','ken']},'chosen_by':'score'},2,list(T.TEACHERS))
        h=Q.heard(e,[{'teacher':x,'answer':'1'} for x in ('mari','ken')],s);h['lesson']={'problems':4,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':4,'still_not':0};e['wish']['came']='learned';e['grown']={'seq':3}
        for x in Q.felt(h,'story','mari','learned'):s=W._apply_experience_mutation(s,*x,law=6)
        return s,{'entries':{'first':e},'next':4}
    for i in range(20):
        r=T.seeded('twins',i);x,y=r.sample(ts,2);o=order(a.problems,100+i);q={}
        for t in (x,y):
            z=T.replay(o,taught,why,one(t)[0],2*ASKS,past=one(t)[1])[0]
            for v in z:v['about']=topic[v['id']]
            q[t]=z
        d=lambda lo,hi:n(q[x][lo:hi],x)-n(q[y][lo:hi],x)+n(q[y][lo:hi],y)-n(q[x][lo:hi],y);diff.append(d(0,ASKS));later.append(d(ASKS,2*ASKS))
    return {'ok':sum(d>0 for d in diff)>=16,'pairs':20,'each_asks_more_about_its_own_first_topic':sum(d>0 for d in diff),'differences':diff,'looked_at':{'asks_61_to_120':sum(d>0 for d in later),'differences':later}}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];by=collections.defaultdict(list)
    for p in ps:by[p['part']].append(p)
    c={p['about']:p for p in by['child']};base=c['none']['asks_by_topic'];own={t:[c[t]['asks_by_topic'].get(t,0),base.get(t,0)] for t in CHILDREN};ratio=st.mean(x/max(1,y) for x,y in own.values());r=by['replay'][0]
    g={'M1':all(p['ok'] for p in by['child']) and all(all(p['audits'].values()) for p in by['child']) and all(x>y for x,y in own.values()) and ratio>=1.25 and r['checks']['M1'],'M2':r['checks']['M2'],'M3':r['checks']['M3'],'M4':r['checks']['M4'],'M5':all(p['ok'] for p in by['bounds']),'M6':by['twins'][0]['ok']}
    out={'schema':'tukuyo.likes_study/1','world_sha256':sorted({p['world_sha256'] for p in ps}),'half':sorted({p['half'] for p in ps}),'gates':g,'ok':all(g.values()),'real_children':{'own_topic_child_and_newborn':own,'ratio':round(ratio,3)},'parts':dict(by)}
    a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:out[k] for k in ('gates','ok','real_children')},ensure_ascii=False,indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('child','replay','bounds','twins'));ap.add_argument('--about',choices=(*CHILDREN,'none'));ap.add_argument('--shard')
    ap.add_argument('--childhood',type=Path);ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--children',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[])
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);a=ap.parse_args()
    if a.join:return join(a)
    b=a.world.read_bytes();w=json.loads(b);a.problems=w['problems'];t=time.time()
    if a.childhood:a.first=json.loads(a.childhood.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,'half':w['half'],'world_sha256':hashlib.sha256(b).hexdigest(),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(r,ensure_ascii=False))

if __name__=='__main__':main()
