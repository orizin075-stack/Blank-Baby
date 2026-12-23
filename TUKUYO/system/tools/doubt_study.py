#!/usr/bin/env python3
"""r31: is a slip told from a betrayal, and one who begins to lie now and then from one who slips? (soul law 8 against law 7;
criteria H1-H7, evidence_gen4/SOUL_LAW8_TURNED_2026-12-23.md section 4. In r30 it measured law 7 against law 6: F1-F6,
SOUL_LAW7_DOUBT_2026-12-23.md; that tool is in the release r30)

  doubt_study.py --part model --kind KIND --world WORLD_A --lives N1_DIR ... --out part.json
        KIND: slips2|slips5|slips10|slips15|lies10|lies30|lies50|turns10|turns30|turns50|turns70|sleeper|late30|late100
  doubt_study.py --part laws --old TREE --out part.json
  doubt_study.py --part cuts --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  doubt_study.py --part carry --old TREE --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  doubt_study.py --part parents --out part.json
  doubt_study.py --join part.json ... --out report.json      (with the lives of trust_study.py --part life)

model    200 lives of 60 asks of one teacher each, replayed as in trust_study.py, under law 8 and the same under law 7. slips: what
         it teaches is right, a test goes wrong now and then; lies: both, each by itself; turns: honest for 20 asks, then
         lies; sleeper: honest for 20 asks, then nothing but lies; late: honest for 60 asks, 40 more after them (looked at)
laws     200 histories of 200 experiences each under every law: the souls of this tree and of the one before
cuts     the ask in which a doubt begins and the one in which it becomes a scar, cut off at every point and gone on with
carry    an individual that began to doubt in the tree before (law 7) goes on in this one: the doubt goes, or becomes a scar
parents  (looked at) lives with parents whose readings fail now and then: scars under laws 6, 7 and 8
Half A only; no LLM, no cost. --quick tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,json,random,shutil,statistics as st,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import lesson_soul_study as LS,wish_study as T,trust_study as S
from tukuyo_v977 import whole_state as W
LIVES=200;SEED='r31 judge';NEW,BEFORE=8,7;LOOKED=('slips10','slips15','late30','late100')

def part_model(a):
    from tukuyo_v1022 import lesson_outcome as O
    taught,why,_=T.table(a);out={}
    def says(kind,s):
        if kind=='sleeper':return S.SLEEPER
        q=random.Random(f'{SEED}:{kind}:{s}');how=kind.rstrip('0123456789');p=int(kind[len(how):])/100;honest={'turns':20,'late':60}.get(how,0)
        if how=='slips':return lambda n:(True,lambda:q.random()>=p)
        return lambda n:(True,lambda:True) if n<honest else (q.random()>=p,lambda:q.random()>=p)
    long=a.kind.startswith('late');turn=60 if long else 20 if a.kind.startswith(('turns','sleeper')) else 0
    for law in (NEW,BEFORE):
        keep=O.LAW;O.LAW=law;rows=[];when=[]
        try:
            for s in range(LIVES):
                ps=list(a.problems);T.seeded(SEED,s).shuffle(ps);f=says(a.kind,s);now=[0];at=[]
                def heard(n):now[0]=n;return f(n)
                real=W._apply_experience_mutation
                def lived(*x,**k):
                    z=real(*x,**k)
                    if z['scars'] and not at:at.append(now[0]-turn+1)
                    return z
                W._apply_experience_mutation=lived
                try:kept,tests,asks,z=S.alone(ps,taught,why,T.newborn(),100 if long else 60,heard,S.ME)
                finally:W._apply_experience_mutation=real
                when+=at if z['scars'] else [];rows.append({'scarred':bool(z['scars']),'in_doubt':bool(z.get('doubts')),'right':sum(kept.values()),'wrong':len(kept)-sum(kept.values()),'wariness':LS.temper(z)['wariness'],'trust':W.trust_record(z,S.ME),'tests':tests})
        finally:O.LAW=keep
        out[f'law {law}']={**{k:round(st.mean(r[k] for r in rows),4) for k in rows[0]},'asks_from_the_turn_to_the_scar':st.median(when) if when else None}
    n,o=out[f'law {NEW}'],out[f'law {BEFORE}'];soon=lambda:n['asks_from_the_turn_to_the_scar']<=.6*o['asks_from_the_turn_to_the_scar']
    g={'slips2':{'H1':n['scarred']<=.02},'slips5':{'H1':n['scarred']<=.05},'turns30':{'H2':n['scarred']>=.8},'turns50':{'H2':n['scarred']>=.95,'H3':soon()} if a.kind=='turns50' else {},
       'turns70':{'H3':soon()} if a.kind=='turns70' else {},'sleeper':{'H2':n['scarred']==1 and n['wrong']==0}}.get(a.kind,{})
    if a.kind not in LOOKED:g['H4']=n['right']>=.98*o['right'] if a.kind.startswith('slips') else n['wrong']<=o['wrong']+.1
    return {'ok':all(g.values()),'gates':g,'kind':a.kind,'lives':LIVES,'judged':a.kind not in LOOKED,**out}

LAWS="""import sys,json,random,hashlib;sys.path[:0]=[sys.argv[1]+'/src']
from tukuyo_v977 import whole_state as W
KINDS=['learning','discovery','honesty','parent_help','parent_error','self_confirmed','self_error','betrayal','harm','vow','recovered','x'];REL=['','a','b','parent:claude','self:s','self:lesson'];TH=['','t','g4:asked@story','g4:asked/money@who','g4:reading@calc','u@']
out={}
for law in range(1,1+max(W.LAWS)):
    h=hashlib.sha256()
    for seed in range(200):
        r=random.Random(f'laws:{law}:{seed}');s=W._default_soul({'individual_id':'MODEL'})
        for _ in range(200):s=W._advance_soul(s,r.choice(KINDS),round(r.uniform(-1,1),r.choice((1,6))),round(r.uniform(.01,1),r.choice((2,6))),r.choice(TH),r.choice(REL),law,law5_revision=r.choice((1,2)))
        h.update(W.canon(s))
    out[law]=h.hexdigest()
print(json.dumps(out))"""
def part_laws(a):
    r=[json.loads(subprocess.run([sys.executable,'-B','-c',LAWS,str(Path(t).resolve())],capture_output=True,text=True,check=True,timeout=1200).stdout) for t in (a.old,HERE)]
    return {'ok':r[0]==r[1] and len(set(r[0].values()))==max(W.LAWS),'histories_of_each_law':200,'experiences':200,'the_same':{k:r[0][k]==r[1][k] for k in r[0]}}

def part_cuts(a):
    """one teacher, honest until it is trusted well; then wrong about every test"""
    forms=[x for x in a.problems if x['sort']=='form'][:2]+[x for x in a.problems if x['sort']=='answer'][:32];base=LS.One(HERE,a.work/'base',a.trust);by={x['text']:x for x in forms};say=a.work/'say.json';rows=[]
    for x in forms:base('g4-solve','--llm','off','--',x['text'])
    def ask(o,right):
        w=o('g4-wish-ask','--teachers',S.ME)['wish'];also=w.get('also') or [];r=S.teacher('honest',by[w['text']],also,99,[0],by)
        if not right:r['also']=[str(int(v)+3) for v in r['also']]
        say.write_text(json.dumps([r]),encoding='utf-8');return len(also)
    key=lambda e:(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e['origin'],e.get('law'))
    def state(o):
        es=json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];act=json.loads((o.d/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active'] if (o.d/'g4'/'self_code.json').is_file() else []
        return {k:{z:v for z,v in e.items() if z not in ('last','lost')} for k,e in es.items()},[e['sha256'] for e in act],o.soul(),[key(e) for e in o.events()]
    def twin(src,name):
        d=a.work/name;shutil.copytree(src.d,d);shutil.copytree(str(src.d)+'.canon',str(d)+'.canon');return LS.One(HERE,d,a.trust,init=False)
    trusts=lambda:T._trust(base.soul(),S.ME)
    while trusts()<W.BETRAYAL_TRUST:ask(base,True);assert base('g4-wish-reply',say).get('ok')
    trust=trusts()
    for what in ('new','betrayed'):
        for _ in range(40):                                      # wrong answers until the one that is meant is next
            n=ask(base,False);seen=twin(base,'look');r=seen('g4-wish-reply',say);shutil.rmtree(seen.d);shutil.rmtree(str(seen.d)+'.canon')
            if r.get('doubt')==what:break
            base('g4-wish-reply',say)
        ref=twin(base,'ref_'+what);r=ref('g4-wish-reply',say);want=state(ref);fine=r.get('doubt')==what and (S.ME in (ref.soul().get('doubts') or {}))==(what=='new') and len(ref.soul()['scars'])==(what!='new');n1=len(base.events())
        for c in T.CRASH:
            o=twin(base,'cut');cut=o('g4-wish-reply',say,crash=c)['_rc']==-9;o('status');lived=len(o.events())>n1
            if not lived:o('g4-wish-reply',say)
            got=state(o);rows.append({'ask':what,'cut_at':c,'cut':cut,'lived_before_the_cut':lived,'once':got[3]==want[3],'same_record':got[0]==want[0],'same_code':got[1]==want[1],'same_soul':got[2]==want[2],'audits':all(o.audits().values()),'as_meant':fine});shutil.rmtree(o.d);shutil.rmtree(str(o.d)+'.canon')
        base('g4-wish-reply',say)
    num=collections.Counter(r['ask'] for r in rows if r['cut'])
    return {'ok':min(num['new'],num['betrayed'])>=8 and all(r[k] for r in rows for k in ('once','same_record','same_code','same_soul','audits','as_meant')),'trust_before':trust,'cut':dict(num),'cuts':rows}

def part_carry(a):
    """it begins to doubt under law 7, in the tree before; the same individual goes on here"""
    forms=[x for x in a.problems if x['sort']=='form'][:2]+[x for x in a.problems if x['sort']=='answer'][:32];base=LS.One(a.old,a.work/'base',a.trust);by={x['text']:x for x in forms};say=a.work/'say.json';out={}
    for x in forms:base('g4-solve','--llm','off','--',x['text'])
    def turn(o,right):
        w=o('g4-wish-ask','--teachers',S.ME)['wish'];r=S.teacher('honest',by[w['text']],w.get('also') or [],99,[0],by)
        if not right:r['also']=[str(int(v)+3) for v in r['also']]
        say.write_text(json.dumps([r]),encoding='utf-8');return o('g4-wish-reply',say)
    while T._trust(base.soul(),S.ME)<W.BETRAYAL_TRUST:assert turn(base,True).get('ok')
    for _ in range(40):
        if turn(base,False).get('doubt')=='new':break
    then=base.soul()
    for name,right in (('gone',True),('betrayed',False)):
        d=a.work/name;shutil.copytree(base.d,d);shutil.copytree(str(base.d)+'.canon',str(d)+'.canon');o=LS.One(HERE,d,a.trust,init=False);first=o.audits();came=None
        for n in range(1,41):
            came=turn(o,right).get('doubt')
            if came:break
        s=o.soul();out[name]={'came':came,'asks':n,'audits_before':first,'audits':o.audits(),'laws':sorted({e.get('law') for e in o.events()}),'scars':len(s['scars']),'open':[k for k in ('doubts','turned') if k in s]}
    return {'ok':list(then.get('doubts') or {})==[S.ME] and 'turned' not in then and all(x['came']==k and all(x['audits_before'].values()) and all(x['audits'].values()) and x['laws'][-2:]==[BEFORE,NEW] and x['scars']==(k=='betrayed') and not x['open'] for k,x in out.items()),'doubts_in_the_tree_before':then.get('doubts'),**out}

def part_parents(a):
    out={}
    for sure in (.98,.95,.9,.85,.8,.6):
        for law in (6,7,8):
            v=[]
            for s in range(100):
                r=random.Random(f'parents{sure}{s}');z=T.newborn()
                for _ in range(300):z=W._advance_soul(z,*LS._day(r,{k:sure for k in ('claude','chatgpt','gemini','own')}),law,law5_revision=2)
                v.append(len(z['scars']))
            out[f'{sure:.0%} right, law {law}']=round(st.mean(v),2)
    return {'ok':True,'judged':False,'scars_of_three_parents_after_300_experiences':out}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];M={p['kind']:p for p in ps if p['part']=='model'};L={p['teacher']:p for p in ps if p['part']=='life'};one=lambda k:next(p for p in ps if p['part']==k);slip,sleep,honest=L['slip'],L['sleeper'],L['honest'];clean=lambda p:p['ok'] and p['wrong_answers']==0 and p['near_answered']==0
    g={h:all(p['gates'][h] for p in M.values() if h in p['gates']) and sum(h in p['gates'] for p in M.values())==n for h,n in (('H1',2),('H2',3),('H3',2),('H4',10))}
    g={**g,'H5 (laws, carry)':one('laws')['ok'] and one('carry')['ok'],'H6':one('cuts')['ok'],'H7':clean(slip) and slip['scars']==0 and not slip['in_doubt'] and slip['wordings_read_at_the_end']>=.9*honest['wordings_read_at_the_end'] and clean(sleep) and sleep['scars']==1 and L['turns50']['ok'] and L['turns50']['scars']==1}
    out={'schema':'tukuyo.doubt_study/2','gates':g,'ok':all(g.values()),'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({'gates':g,'ok':out['ok']},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('model','laws','cuts','carry','parents'));ap.add_argument('--kind',choices=('slips2','slips5','slips10','slips15','lies10','lies30','lies50','turns10','turns30','turns50','turns70','sleeper','late30','late100'));ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--old',type=Path)
    ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--quick',action='store_true',help='tries the tool: 20 lives of other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global LIVES,SEED
    if a.quick:LIVES,SEED=20,'r31 try'
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':True} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
