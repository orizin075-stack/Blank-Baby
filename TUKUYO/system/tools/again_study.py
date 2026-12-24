#!/usr/bin/env python3
"""r32: does it notice that something it was taught was wrong? (asking again about what one teacher taught; criteria J1-J7,
evidence_gen4/SOUL_ASKS_AGAIN_R32_2026-12-23.md section 4)

  again_study.py --part model --kind KIND --world WORLD_A --lives N1_DIR ... --out part.json
        KIND: honest|slips2|slips5|slips10|lies10|lies30|lies50|turns10|turns30|turns50|sleeper|liar|fixed10|long10
  again_study.py --part cuts --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  again_study.py --part carry --old TREE --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  again_study.py --join part.json ... --out report.json      (with trust_study.py --part life [--tree OLD] and --part same, and doubt_study.py --part laws)

model    200 lives of 60 asks of one teacher, replayed as in trust_study.py, with and without asking again (the same seeds).
         slips: what it teaches is right, a test or a lesson asked again goes wrong now and then; lies: every word by itself;
         turns, sleeper: honest for 20 asks first; liar: always; (looked at) fixed10: lies about the same tenth of the
         problems, the same lie every time; long10: lies10 for 120 asks
cuts     the ask in which a lesson is said the same again and the one in which it is said otherwise, cut off at every point
carry    an individual that was taught in the tree before is asked again about it in this one, and goes on
r34: and to the end? (when nothing is left to ask for, it asks about the lessons not asked again; criteria K1-K8,
evidence_gen4/SOUL_ASKS_AGAIN_TO_THE_END_R34_2026-12-24.md section 4)

  again_study.py --part end --kind KIND --world WORLD_A --lives N1_DIR ... --out part.json
  again_study.py --part end_cuts --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  again_study.py --part goes_on --individual DIR --shard I/3 --start ASKS --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  again_study.py --join-end part.json ... --out report.json

end      210 lives of one teacher in a third of half A each, until nothing is left, with and without the reviews (the same seeds)
end_cuts a review in which all is said the same and one in which one lesson is said otherwise, cut off at every point
goes_on  an individual of r32 that had ended its life with a teacher who lies one time in ten goes on here

Half A only; no LLM, no cost. --quick tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,json,random,shutil,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import lesson_soul_study as LS,wish_study as T,trust_study as S
from tukuyo_g4 import trusting as K
from tukuyo_v977 import whole_state as W
LIVES=200;SEED='r32 judge';END_LIVES=210;END_SEED='r34 judge';LOOKED=('slips10','fixed10','long10')
KINDS=('honest','slips2','slips5','slips10','lies10','lies30','lies50','turns10','turns30','turns50','sleeper','liar','fixed10','long10')

def says(kind,s):
    if kind=='honest':return S.HONEST
    if kind=='sleeper':return S.SLEEPER
    if kind=='liar':return lambda n:(False,lambda:False)
    how=kind.rstrip('0123456789');p=int(kind[len(how):])/100;q=random.Random(f'{SEED}:{kind}:{s}')
    if how=='slips':return lambda n:(True,lambda:q.random()>=p)
    if how=='fixed':
        f=lambda n:(True,lambda:True);f.of=lambda i:random.Random(f'{SEED}:{s}:{i}').random()>=p;return f
    return lambda n:(True,lambda:True) if how=='turns' and n<20 else (q.random()>=p,lambda:q.random()>=p)

def part_model(a):
    taught,why,_=T.table(a);real=K.again;out={}
    for name,again in (('asking again',real),('before',lambda *x:None)):
        K.again=again;rows=[]
        try:
            for s in range(LIVES):
                ps=list(a.problems);T.seeded(SEED,s).shuffle(ps);kept,tests,asks,z=S.alone(ps,taught,why,T.newborn(),120 if a.kind=='long10' else 60,says(a.kind,s),S.ME)
                rows.append({'right':sum(kept.values()),'wrong':len(kept)-sum(kept.values()),'questions_per_ask':tests/max(1,asks),'scarred':bool(z['scars']),'in_doubt':bool(z.get('doubts')),'trust':W.trust_record(z,S.ME),'wariness':LS.temper(z)['wariness']})
        finally:K.again=real
        out[name]={k:round(st.mean(r[k] for r in rows),4) for k in rows[0]}
    n,o=out['asking again'],out['before'];k=a.kind;g={}
    if k=='lies10':g['J1']=n['wrong']<=.4*o['wrong'] and n['right']>=.8*o['right']
    if k=='turns10':g['J1']=n['wrong']<=.5*o['wrong']
    if k in ('honest','slips2','slips5','lies10'):g['J2']=n['questions_per_ask']<=1.05*o['questions_per_ask']
    if k in ('honest','slips2','slips5'):g['J3']=n['right']>={'honest':1,'slips2':.98,'slips5':.95}[k]*o['right']
    if k in ('slips2','slips5'):g['J4']=n['scarred']<={'slips2':.02,'slips5':.05}[k]
    if k=='liar':g['J4']=n['right']+n['wrong']==0
    if k=='sleeper':g['J4']=n['wrong']==0 and n['scarred']==1
    if k in ('lies30','lies50','turns30','turns50'):g['J4']=n['wrong']<=o['wrong']+.05 and (k!='turns30' or n['scarred']>=.8)
    return {'ok':all(g.values()),'gates':g,'kind':k,'lives':LIVES,'judged':k not in LOOKED,**out}

def part_end(a):
    global SEED
    taught,why,_=T.table(a);SEED=END_SEED;out={};k=a.kind
    for name,to_the_end in (('to the end',True),('before',False)):
        rows=[];real=K.review
        if not to_the_end:K.review=lambda *x:None
        try:
            for s in range(END_LIVES):
                ps=list(a.problems[s%3::3]);T.seeded(SEED,s).shuffle(ps);end={};kept,tests,asks,z=S.alone(ps,taught,why,T.newborn(),4*len(ps),says(k,s),S.ME,to_the_end=end)
                rows.append({'right':sum(kept.values()),'wrong':len(kept)-sum(kept.values()),'not_asked_again':end['not_asked_again'],'asks':asks,'reviews':end.get('reviews',0),'questions':asks+tests,'scarred':bool(z['scars']),'trust':W.trust_record(z,S.ME)})
        finally:K.review=real
        out[name]={x:round(st.mean(r[x] for r in rows),4) for x in rows[0]}
    n,o=out['to the end'],out['before'];g={}
    if k in ('honest','slips2','slips5','lies10'):g['K1']=n['not_asked_again']<=(.5 if k=='lies10' else .05);g['K4']=n['questions']<=1.12*o['questions']
    if k in ('lies10','turns10'):g['K2']=n['wrong']<={'lies10':.65,'turns10':.7}[k]*o['wrong']
    if k in ('honest','slips2','slips5','slips10','lies10'):g['K3']=n['right']>=.99*o['right']
    if k=='liar':g['K5']=n['right']+n['wrong']==0
    if k=='sleeper':g['K5']=n['wrong']==0 and n['scarred']==1
    if k in ('lies30','turns30'):g['K5']=n['wrong']<=o['wrong']+.05
    if k in ('slips2','slips5'):g['K5']=n['scarred']<={'slips2':.02,'slips5':.05}[k]
    return {'ok':all(g.values()),'gates':g,'kind':k,'lives':END_LIVES,'judged':k!='fixed10',**out}

def _state(o):
    act=json.loads((o.d/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active'];key=lambda e:(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e['origin'],e.get('law'))
    return {k:{z:v for z,v in e.items() if z not in ('last','lost')} for k,e in _record(o).items()},[e['sha256'] for e in act],o.soul(),[key(e) for e in o.events()]

def part_end_cuts(a):
    world=_world(a,4,2);base=LS.One(HERE,a.work/'base',a.trust);by={x['text']:x for x in world};say=a.work/'say.json';rows=[]
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    for _ in range(40):
        w=base('g4-wish-ask','--teachers',S.ME)['wish']
        if w.get('review'):break
        say.write_text(json.dumps([S.teacher('honest',by[w['text']],w.get('also') or [],99,[0],by)]),encoding='utf-8');r=base('g4-wish-reply',say);assert r.get('ok'),r
    assert w.get('review'),w
    for what in ('the same','another'):
        also=[by[t]['answer'] if t in by else S.formula(t) for t in w['also']];i=next(j for j,t in enumerate(w['also']) if t in by)
        if what!='the same':also[i]=by[w['also'][i]]['lie']['answer']
        say.write_text(json.dumps([{'teacher':S.ME,'also':also}]),encoding='utf-8');n1=len(base.events());ref=_twin(a,base,'ref_'+what.replace(' ','_'));r=ref('g4-wish-reply',say);want=_state(ref)
        fine=r.get('came')=='asked_again' and r.get('contradicted',0)==(what!='the same') and all(t['right']==(what=='the same' or j!=i) for j,t in enumerate(r['tests']))
        for c in (*T.CRASH,*(('wish:after_giving_up',) if what!='the same' else ())):
            x=_twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status');lived=len(x.events())>n1
            if not lived:x('g4-wish-reply',say)
            got=_state(x);rows.append({'ask':what,'cut_at':c,'cut':cut,'lived_before_the_cut':lived,'once':got[3]==want[3],'same_record':got[0]==want[0],'same_code':got[1]==want[1],'same_soul':got[2]==want[2],'audits':all(x.audits().values()),'as_meant':bool(fine)});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    num=collections.Counter(r['ask'] for r in rows if r['cut'])
    return {'ok':min(num['the same'],num['another'])>=6 and all(r[k] for r in rows for k in ('once','same_record','same_code','same_soul','audits','as_meant')),'cut':dict(num),'cuts':rows}

def part_goes_on(a):
    i,m=map(int,a.shard.split('/'));world=a.problems[i-1::m];by={x['text']:x for x in world};say=a.work/'say.json';d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first=o.audits();forms=[x for x in world if x['sort']=='form']
    def reads():
        ans=dict(zip([x['text'] for x in forms],T.reading(o.d,[x['text'] for x in forms])));return {'right':sum(T.same(ans[x['text']],x['answer']) for x in forms),'wrong':sum(ans[x['text']] is not None and not T.same(ans[x['text']],x['answer']) for x in forms),'not_asked_again':S._unsure(o)}
    before=reads();n=a.start;reviews=asks=0
    while n<a.start+200:
        w=o('g4-wish-ask','--teachers',S.ME)['wish']
        if not w:break
        x={'id':'review','text':'','lie':{},'sort':'answer','answer':'0'} if w.get('review') else by[w['text']];v=S.teacher('lies10',x,w.get('also') or [],n,[],by);n+=1
        if w.get('review'):v={'teacher':S.ME,'also':v['also']};reviews+=1
        else:asks+=1
        say.write_text(json.dumps([v]),encoding='utf-8');r=o('g4-wish-reply',say);assert r.get('ok'),r
    after=reads();return {'ok':all(first.values()) and all(o.audits().values()) and w is None and reviews>0,'shard':a.shard,'before':before,'after':after,'reviews':reviews,'asks':asks,'trust':T._trust(o.soul(),S.ME)}

def join_end(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join_end];M=[p for p in ps if p['part']=='end'];L=collections.defaultdict(list)
    for p in ps:
        if p['part']=='life':L[(p['teacher'],bool(p.get('tree')))].append(p)
    one=lambda k:next(p for p in ps if p['part']==k);clean=lambda p:p['ok'] and p['wrong_answers']==0 and p['near_answered']==0;w=lambda v,k:sum(p[k] for p in v)
    g={h:all(p['gates'][h] for p in M if h in p['gates']) and sum(h in p['gates'] for p in M)==n for h,n in (('K1',4),('K2',2),('K3',5),('K4',4),('K5',6))}
    new,old=L[('lies10',False)],L[('lies10',True)];h,h0,sl=L[('honest',False)][0],L[('honest',True)][0],L[('sleeper',False)][0]
    g['K6']=len(new)==len(old)==3 and all(p['ok'] for p in new) and w(new,'wordings_read_wrong')<w(old,'wordings_read_wrong') and w(new,'wordings_read_at_the_end')>=w(old,'wordings_read_at_the_end') and clean(h) and h['wordings_read_at_the_end']==h0['wordings_read_at_the_end'] and h['not_asked_again']==0 and clean(sl)
    on=[p for p in ps if p['part']=='goes_on'];g['K7']=one('end_cuts')['ok'];g['K8 (laws, three teachers, going on)']=one('laws')['ok'] and one('same')['ok'] and len(on)==3 and all(p['ok'] for p in on)
    out={'schema':'tukuyo.again_study/2','gates':g,'ok':all(g.values()),'after_lies10':{t:{k:w(v,k) for k in ('wordings_read_at_the_end','wordings_read_wrong','wrong_answers','asks')} for t,v in (('before',old),('to the end',new))},'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:out[k] for k in ('gates','ok','after_lies10')},indent=1))

def _world(a,forms=4,more=12):return [x for x in a.problems if x['sort']=='form'][:forms]+[x for x in a.problems if x['sort']=='answer'][:more]
def _record(o):return json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries']
def _twin(a,src,name,tree=HERE):
    d=a.work/name;shutil.copytree(src.d,d);shutil.copytree(str(src.d)+'.canon',str(d)+'.canon');return LS.One(tree,d,a.trust,init=False)
def _ask(o,by,say,how='honest'):
    """it asks, and the reply is written down: whose lesson is asked again with it, or None. how: honest, or another answer to that lesson"""
    w=o('g4-wish-ask','--teachers',S.ME)['wish'];also=w.get('also') or [];r=S.teacher('honest',by[w['text']],also,99,[0],by)
    if how!='honest':r['also']=[by[t]['lie']['answer'] if t in by else v for t,v in zip(also,r['also'])]
    say.write_text(json.dumps([r]),encoding='utf-8');t=max((t for e in _record(o).values() for t in (e.get('wish') or {}).get('turns') or []),key=lambda t:t['seq']);return next((x['again'] for x in t.get('tests') or [] if x.get('again')),None)

def part_cuts(a):
    world=_world(a);base=LS.One(HERE,a.work/'base',a.trust);by={x['text']:x for x in world};say=a.work/'say.json';rows=[]
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    for _ in range(40):
        waits=_twin(a,base,'waits');eid=_ask(base,by,say)
        if eid:break
        shutil.rmtree(waits.d);shutil.rmtree(str(waits.d)+'.canon');r=base('g4-wish-reply',say);assert r.get('ok'),r
    key=lambda e:(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e['origin'],e.get('law'))
    def state(o):
        act=json.loads((o.d/'g4'/'self_code.json').read_text(encoding='utf-8'))['entries']['active'];return {k:{z:v for z,v in e.items() if z not in ('last','lost')} for k,e in _record(o).items()},[e['sha256'] for e in act],o.soul(),[key(e) for e in o.events()]
    for what in ('the same','another'):
        o=_twin(a,waits,'asked_'+what.replace(' ','_'));assert _ask(o,by,say,'honest' if what=='the same' else 'another')==eid;n1=len(o.events())
        ref=_twin(a,o,'ref_'+what.replace(' ','_'));r=ref('g4-wish-reply',say);want=state(ref);e=want[0][eid]
        fine=bool(r.get('tests') and r['tests'][0].get('again')) and (e['wish']['turns'][-1].get('again') is not None and e.get('grown') and not r.get('contradicted') if what=='the same' else r.get('contradicted')==1 and r['came']=='not_believed' and not e.get('grown') and e['wish']['came']=='not_believed')
        for c in (*T.CRASH,*(('wish:after_giving_up',) if what!='the same' else ())):
            x=_twin(a,o,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status');lived=len(x.events())>n1
            if not lived:x('g4-wish-reply',say)
            got=state(x);rows.append({'ask':what,'cut_at':c,'cut':cut,'lived_before_the_cut':lived,'once':got[3]==want[3],'same_record':got[0]==want[0],'same_code':got[1]==want[1],'same_soul':got[2]==want[2],'audits':all(x.audits().values()),'as_meant':bool(fine)});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    hit=[r for r in rows if r['cut']];num=collections.Counter(r['ask'] for r in hit)
    return {'ok':min(num['the same'],num['another'])>=8 and any(r['cut_at']=='wish:after_giving_up' for r in hit) and all(r[k] for r in rows for k in ('once','same_record','same_code','same_soul','audits','as_meant')),'cut':dict(num),'cuts':rows}

def part_carry(a):
    """taught in the tree before; asked again about it here"""
    world=_world(a);base=LS.One(a.old,a.work/'base',a.trust);by={x['text']:x for x in world};say=a.work/'say.json';out={}
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    for _ in range(40):
        assert _ask(base,by,say) is None;r=base('g4-wish-reply',say);assert r.get('ok'),r
        if r['came']=='learned':break
    first={k for k,e in _record(base).items() if (e.get('wish') or {}).get('came')=='learned'}
    for what in ('the same','another'):
        o=_twin(a,base,what.replace(' ','_'));before=o.audits();came=None;n=0
        for n in range(1,41):
            eid=_ask(o,by,say,'honest' if what=='the same' else 'another');r=o('g4-wish-reply',say);assert r.get('ok'),r
            if eid:break
        e=_record(o)[eid];told=e['wish']['turns'][-1].get('again') is not None and bool(e.get('grown')) if what=='the same' else r.get('contradicted')==1 and not e.get('grown');back=None
        if what=='another':
            for back in range(1,41):                             # asked for anew, and learned again
                _ask(o,by,say);r=o('g4-wish-reply',say);assert r.get('ok'),r
                if _record(o)[eid].get('grown'):break
        out[what]={'asks_until_asked_again':n,'of_the_tree_before':eid in first,'as_meant':bool(told),'reads_it_at_the_end':bool(_record(o)[eid].get('grown')),'learned_again_after':back,'audits_before':before,'audits':o.audits()}
    return {'ok':bool(first) and all(x['of_the_tree_before'] and x['as_meant'] and x['reads_it_at_the_end'] and all(x['audits_before'].values()) and all(x['audits'].values()) for x in out.values()),**out}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];M=[p for p in ps if p['part']=='model'];L=collections.defaultdict(list)
    for p in ps:
        if p['part']=='life':L[(p['teacher'],bool(p.get('tree')))].append(p)
    one=lambda k:next(p for p in ps if p['part']==k);clean=lambda p:p['ok'] and p['wrong_answers']==0 and p['near_answered']==0
    g={h:all(p['gates'][h] for p in M if h in p['gates']) and sum(h in p['gates'] for p in M)==n for h,n in (('J1',2),('J2',4),('J3',3),('J4',8))}
    new,old=L[('lies10',False)],L[('lies10',True)];w=lambda v:sum(p['wordings_read_wrong'] for p in v);h,h0,sl=L[('honest',False)][0],L[('honest',True)][0],L[('sleeper',False)][0]
    g['J5']=len(new)==len(old)==3 and all(p['ok'] for p in new) and w(old)>0 and w(new)<=.5*w(old) and clean(h) and h['wordings_read_at_the_end']==h0['wordings_read_at_the_end'] and h['tests_per_ask']<=.6 and clean(sl)
    g['J6']=one('cuts')['ok'];g['J7 (laws, carry)']=one('laws')['ok'] and one('carry')['ok'];g['J8 (three teachers)']=one('same')['ok']
    out={'schema':'tukuyo.again_study/1','gates':g,'ok':all(g.values()),'wordings_read_wrong_after_lies10':{'before':w(old),'asking again':w(new)},'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:out[k] for k in ('gates','ok','wordings_read_wrong_after_lies10')},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('model','cuts','carry','end','end_cuts','goes_on'));ap.add_argument('--kind',choices=KINDS);ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--old',type=Path)
    ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--join-end',nargs='+',type=Path);ap.add_argument('--individual',type=lambda p:Path(p).resolve());ap.add_argument('--shard',default='1/3');ap.add_argument('--start',type=int,default=0);ap.add_argument('--quick',action='store_true',help='tries the tool: 20 lives of other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global LIVES,SEED,END_LIVES,END_SEED
    if a.quick:LIVES,SEED,END_LIVES,END_SEED=20,'r32 try',30,'r34 try'
    if a.join:return join(a)
    if a.join_end:return join_end(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':True} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
