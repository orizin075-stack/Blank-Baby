#!/usr/bin/env python3
"""r35: does the heart feel what the soul took, and does what it feels change what it does, for a while? (heart law 2; criteria
E1-E8, evidence_gen4/HEART_LAW2_R35_2026-12-24.md section 4)

  heart_study.py --part after --lies 10 --world WORLD_A --lives N1_DIR ... --out part.json
  heart_study.py --part whole --kind honest|slips2|slips5|slips10|lies10|turns10|turns30|sleeper --world WORLD_A --lives N1_DIR ... --out part.json
  heart_study.py --part life [--tree OLD] --shard I/3 --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  heart_study.py --part cuts --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  heart_study.py --part goes_on --individual DIR --shard 1/3 --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  heart_study.py --join part.json ... --out report.json      (with trust_study.py --part life --teacher honest [--tree OLD], doubt_study.py --part laws)

after    200 lives: 20 honest asks of a teacher and then lies, and after them 40 asks of a new, honest one about problems of
         their own; what it feels connected to what it does, and not (the same seeds; the heart feels the same in both)
whole    210 lives of one teacher in a third of half A, until nothing is left (as again_study.py --part end), both ways
life     an individual and a teacher who only lies from the 21st ask on, 30 asks; then a new honest one, until nothing is left
cuts     the ask that leaves a doubt and the one that leaves a scar, cut off at every point: felt once, as if not cut; and
         what was felt, altered by hand, is found by the audit
goes_on  an individual of r34 whose heart did not know of its scar lives on with the same teacher for 10 asks
Half A only; no LLM, no cost. --quick tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,hashlib,json,shutil,statistics as st,time,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,lesson_soul_study as LS,wish_study as T,trust_study as S
from tukuyo_g4 import feeling as F,topics,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
AFTER,WHOLE,SEED=200,210,'r35 judge';HONEST=20;NEW=40
KINDS=('honest','slips2','slips5','slips10','lies10','turns10','turns30','sleeper')

class Child:
    """the asking of one child in the model: its record, soul and heart; connected: what it feels reaches what it does"""
    def __init__(s,ps,taught,why,connected):
        s.by={x['id']:x for x in ps};s.taught=taught;s.why=why;s.es={};s.soul=T.newborn();s.em=dict(H.AT_FIRST);s.n=len(ps)+1;s.kept={};s.on=connected;s.log=[];s.joy=s.keeps=False;s.mem=[]        # r36, glad_study.py: joy: what it is glad of reaches what it asks about; keeps: the teacher says again what it said
    def meets(s,ps):s.es.update({x['id']:{'text':x['text'],'why':s.why[x['id']],'met':1,'first':i+1} for i,x in enumerate(ps) if x['id'] in s.why})
    def lives(s,rows):
        from tukuyo_v1022.lesson_outcome import LAW
        for kind,v,imp,theme,rel in rows:
            s.soul=W._apply_experience_mutation(s.soul,kind,v,imp,theme,rel,law=LAW);x=H.took(kind,v,imp,rel,s.soul);s.em=H.step(s.em,x);s.mem=(s.mem+[{'kind':kind,'theme':theme,'took':x}])[-128:]
    def gives_up(s,me,wrong,other):
        before={j for j,e in s.es.items() if (e.get('wish') or {}).get('came')=='learned'}
        if wrong:Q._mark_given_up(s.es,me)
        if other:Q._mark_given_up(s.es,me,other)
        for j in before:
            if s.es[j]['wish']['came']!='learned':s.es[j].pop('grown',None);s.kept.pop(j,None)
    def ask(s,me,right,test,reviews=True):
        """one ask of this teacher; right: is what they teach right? test(): is their next answer? False: nothing is left"""
        t=s.em['threat'] if s.on else 0.0;need=F.need(t);z=F.as_it_feels(s.soul,t);known=lambda k:[dict(zip(('text','answer'),K.make(me,s.n,j))) for j in range(k)]
        ans=lambda x:x['answer'] if x.get('again') and s.keeps else (s.by[x['again']]['answer'] if test() else s.by[x['again']]['lie']['answer']) if x.get('again') else x['answer'] if test() else str(int(x['answer'])+3)
        p=Q.pick(s.es,z,[me],glad=F.glad_of(s.mem) if s.joy else None);felt=dict(s.em)
        if not p['wish']:
            x=K.review(s.es,s.soul,me,need) if reviews else None
            if not x:return False
            turn={'seq':s.n,'to':[me],'of':1,'review':True,'tests':known(x[0])+x[1]};s.es[x[2]]['wish'].setdefault('reviews',[]).append(turn);s.n+=1
            _,wrong,rows=K.judge(s.es,turn,{'also':[ans(y) for y in turn['tests']]},s.soul,need);s.gives_up(me,wrong,[y['again'] for y in turn['tests'] if y.get('again') and y.get('right') is False]);s.lives(rows)
            s.log.append({'who':me,'id':None,'tests':len(turn['tests']),'threat':felt['threat']});return True
        i=p['wish']['id'];e=s.es[i];right=right(p['wish']['kind']) if callable(right) else right;due=K.due(s.es,z,me,need);x=K.again(s.es,me,need) if due==1 else None;also=[x] if x else known(due);Q.asked_now(e,p,s.n,[me],also);s.n+=1;liked=[k for k,v in topics.likes(s.soul).items() if v>0][:3]
        h=Q.heard(e,[{'teacher':me,**{k:v for k,v in T.page(s.by[i],not right).items() if k!='text'},'also':[ans(y) for y in also]}],s.soul,s.es,need);s.gives_up(me,h['wrong'],h['contradicted']);believed=h['what'] is not None;learned=False
        if s.by[i]['sort']=='form' and h['what'] not in (None,Q.CANNOT):
            learned=i in s.taught;e['wish']['came']='learned' if learned else 'not_learned';h['lesson']={'problems':4,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':4*learned,'still_not':4*(not learned)}
            if learned:e['grown']={'seq':s.n};s.kept[i]=right
        s.lives(Q.felt(h,p['wish']['kind'],me,e['wish']['came']));s.log.append({'who':me,'id':i,'tests':len(also),'threat':felt['threat'],'believed':believed,'learned':learned,'kind':p['wish']['kind'],'about':p['wish'].get('about'),'by':'glad' if p['wish'].get('glad') else p['chosen_by'],'liked':topics.topic(s.by[i]['text']) in liked});return True

def part_after(a):
    taught,why,_=T.table(a);out={}
    for name,on in (('connected',True),('not connected',False)):
        rows=[]
        for s in range(AFTER):
            ps=list(a.problems);T.seeded(SEED,s).shuffle(ps);c=Child(ps,taught,why,on);c.meets(ps[::2])
            for k in range(HONEST+a.lies):c.ask('a',k<HONEST,lambda:k<HONEST,False)
            at=dict(c.em);soul=W.trust_record(c.soul,'a');c.es={i:e for i,e in c.es.items() if e.get('grown')};c.meets(ps[1::2]);m=len(c.log)
            for k in range(NEW):
                if not c.ask('b',True,lambda:True,False):break
            b=c.log[m:];mean=lambda k,i,j:st.mean(float(r[k]) for r in b[i:j])
            rows.append({'threat_at_the_end_of_the_lies':at['threat'],'feels_trust':at['trust'],'soul_trust':soul,'believes_the_new_one_from':next((i for i,r in enumerate(b,1) if r['believed']),NEW),'tests_1_10':mean('tests',0,10),'tests_21_30':mean('tests',20,30),'threat_1_5':mean('threat',0,5),'threat_21_30':mean('threat',20,30),'liked_1_10':mean('liked',0,10),'learned_of_the_new_one':sum(r['learned'] for r in b)})
        out[name]={k:round(st.mean(r[k] for r in rows),4) for k in rows[0]}
    n,o=out['connected'],out['not connected'];g={} if a.lies!=10 else {'E2':n['believes_the_new_one_from']>=o['believes_the_new_one_from']+.5 and n['tests_1_10']>=1.1*o['tests_1_10'],'E3':n['threat_21_30']<=.05 and .95*o['tests_21_30']<=n['tests_21_30']<=1.05*o['tests_21_30'],'E4':n['learned_of_the_new_one']>=.95*o['learned_of_the_new_one']}
    return {'ok':all(g.values()),'gates':g,'lies':a.lies,'lives':AFTER,'judged':a.lies==10,**out}

def part_whole(a):
    taught,why,_=T.table(a);out={};k=a.kind;G.SEED=SEED;orders={}
    for name,on in (('connected',True),('not connected',False)):
        rows=[];orders[name]=[]
        for s in range(WHOLE):
            ps=list(a.problems[s%3::3]);T.seeded(SEED,s).shuffle(ps);c=Child(ps,taught,why,on);c.meets(ps);says=G.says(k,s);peak=0
            for i in range(4*len(ps)):
                right,test=says(i)
                if not c.ask('t',right,test):break
                peak=max(peak,c.em['threat'])
            orders[name].append([(r['id'],r['tests']) for r in c.log]+sorted(c.kept.items()));rows.append({'right':sum(c.kept.values()),'wrong':len(c.kept)-sum(c.kept.values()),'questions':sum(r['tests']+(r['id'] is not None) for r in c.log),'peak_of_threat':peak,'threat_at_the_end':c.em['threat'],'feels_trust':c.em['trust'],'soul_trust':W.trust_record(c.soul,'t'),'apart':abs(c.em['trust']-W.trust_record(c.soul,'t')),'valence':c.em['valence'],'frightened':peak>=.5})
        out[name]={x:round(st.mean(r[x] for r in rows),4) for x in rows[0]}
    n,o=out['connected'],out['not connected'];g={}
    if k in ('honest','slips5','lies10','turns30','sleeper'):g['E1']=n['apart']<=.05 and {'sleeper':n['frightened']==1,'honest':n['peak_of_threat']==0,'slips5':n['peak_of_threat']<=.35 and n['threat_at_the_end']<=.1}.get(k,True)
    if k!='sleeper':g['E4']=n['questions']<=1.05*o['questions'] and (n['right']>=(.97 if k=='lies10' else .98)*o['right'] if k in ('honest','slips2','slips5','slips10','lies10') else True) and (n['wrong']<=o['wrong']+.1 if k in ('lies10','turns10','turns30') else True)
    if k=='honest':g['E5']=orders['connected']==orders['not connected']
    return {'ok':all(g.values()),'gates':g,'kind':k,'lives':WHOLE,**out}

def _heart(o):return json.loads((o.d/'v978'/'HEART_STATE.json').read_text(encoding='utf-8'))['emotion']
def _reply(o,by,say,who,lying):
    w=o('g4-wish-ask','--teachers',who)['wish']
    if not w:return None
    x={'id':'review','text':'','lie':{},'sort':'answer','answer':'0'} if w.get('review') else by[w['text']];v=S.teacher('liar' if lying else 'honest',x,w.get('also') or [],0,[],by)
    say.write_text(json.dumps([{'teacher':who,**({'also':v['also']} if w.get('review') else {k:y for k,y in v.items() if k!='teacher'})}]),encoding='utf-8');return w

def part_life(a):
    i,m=map(int,a.shard.split('/'));world=a.problems[i-1::m];first,then=world[::2],world[1::2];by={x['text']:x for x in world};say=a.work/'say.json';o=LS.One(a.tree or HERE,a.work/'one',a.trust)
    for x in first:o('g4-solve','--llm','off','--',x['text'])
    for k in range(30):
        if _reply(o,by,say,'aki',k>=HONEST) is None:break
        r=o('g4-wish-reply',say);assert r.get('ok'),r
    trust=lambda who:T._trust(o.soul(),who);mid={'asks':k+1,'heart':_heart(o),'soul_trust':trust('aki'),'scars':len(o.soul()['scars'])}
    for x in then:o('g4-solve','--llm','off','--',x['text'])
    asks=0;seen=[]
    while asks<4*len(world):
        w=_reply(o,by,say,'yui',False)
        if w is None:break
        r=o('g4-wish-reply',say);assert r.get('ok'),r;asks+=1;seen.append({'came':r['came'],'tests':len(r.get('tests') or []),'threat':_heart(o)['threat']})
    es=json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];alone=sorted((t for e in es.values() for t in (e.get('wish') or {}).get('turns') or [] if t['to']==['yui']),key=lambda t:t['seq'])
    # the first ask of the new teacher that it believed on their word alone (not one that agreed with what the first had said)
    begins=next((k for k,t in enumerate(alone,1) if t.get('alone')),None);ans=dict(zip([x['text'] for x in world],T.reading(o.d,[x['text'] for x in world])));wrong=sum(ans[x['text']] is not None and not T.same(ans[x['text']],x['answer']) for x in world)
    return {'ok':all({**o.audits(),'heart-audit':bool(o('heart-audit').get('ok'))}.values()),**({'tree':json.loads((a.tree/'STATUS.json').read_text(encoding='utf-8'))['release_version']} if a.tree else {}),'shard':a.shard,'at_the_end_of_the_lies':mid,'asks_of_the_new_one':asks,'believes_the_new_one_from':begins,'tests_1_10':sum(x['tests'] for x in seen[:10]),'heart_at_the_end':_heart(o),'soul_trust_of_the_new_one':trust('yui'),'wrong':wrong,'right':sum(T.same(ans[x['text']],x['answer']) for x in world if x['sort']=='form')}

def part_cuts(a):
    world=G._world(a,2,32);base=LS.One(HERE,a.work/'base',a.trust);by={x['text']:x for x in world};say=a.work/'say.json';rows=[]
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    count=lambda o:len([1 for l in (o.d/'v978'/'HEART_EVENTS.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()])
    while T._trust(base.soul(),S.ME)<W.BETRAYAL_TRUST:_reply(base,by,say,S.ME,False);assert base('g4-wish-reply',say).get('ok')
    for what in ('new','betrayed'):
        for _ in range(20):
            _reply(base,by,say,S.ME,True);seen=G._twin(a,base,'look');r=seen('g4-wish-reply',say);shutil.rmtree(seen.d);shutil.rmtree(str(seen.d)+'.canon')
            if r.get('doubt')==what:break
            base('g4-wish-reply',say)
        ref=G._twin(a,base,'ref_'+what);r=ref('g4-wish-reply',say);want=_heart(ref),count(ref);n1=len(base.events())
        for c in T.CRASH:
            x=G._twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status')
            if len(x.events())==n1:x('g4-wish-reply',say)
            rows.append({'ask':what,'cut_at':c,'cut':cut,'the_same_feeling':_heart(x)==want[0],'felt_once':count(x)==want[1]==len(x.events()),'audits':all({**x.audits(),'heart-audit':bool(x('heart-audit').get('ok'))}.values()),'as_meant':r.get('doubt')==what});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
        base('g4-wish-reply',say)
    num=collections.Counter(r['ask'] for r in rows if r['cut']);found={}
    from tukuyo_common.journal import load_events
    for k in H.AT_FIRST:                                         # each of the four numbers altered, in the state and in the record (its chain made good again)
        x=G._twin(a,base,'altered');p=x.d/'v978'/'HEART_STATE.json';h=json.loads(p.read_text(encoding='utf-8'));h['emotion'][k]=round(h['emotion'][k]*.5+.111,6);p.write_bytes(W.canon(h)+b'\n');r=x('heart-audit');found['state: '+k]='HEART_STATE_FEELING' in (r.get('errors') or []) and not r['ok'];shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
        x=G._twin(a,base,'altered');q=x.d/'v978'/'HEART_EVENTS.jsonl';es=load_events(q);es[-2]['emotion'][k]=round(es[-2]['emotion'][k]*.5+.111,6)
        for i in (len(es)-2,len(es)-1):
            es[i]['prev_sha256']=es[i-1]['event_sha256'];es[i].pop('event_sha256');es[i]['event_sha256']=H.sha_obj(es[i])
        p=x.d/'altered.jsonl';lines=q.read_text(encoding='utf-8').splitlines();raw=json.loads(lines[-1]);boxed='event_sha256' not in raw
        q.write_text('\n'.join(lines[:-2]+[json.dumps(e,ensure_ascii=False,sort_keys=True,separators=(',',':')) for e in es[-2:]])+'\n',encoding='utf-8');r=x('heart-audit');found['record: '+k]=not r.get('ok') and not boxed;shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    return {'ok':min(num['new'],num['betrayed'])>=8 and all(r[k] for r in rows for k in ('the_same_feeling','felt_once','audits','as_meant')) and all(found.values()),'cut':dict(num),'altered_and_found':found,'cuts':rows}

def part_goes_on(a):
    i,m=map(int,a.shard.split('/'));by={x['text']:x for x in a.problems[i-1::m]};say=a.work/'say.json';d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first={**o.audits(),'heart-audit':bool(o('heart-audit').get('ok'))};before=_heart(o);n=0
    more=[x for x in a.problems if x['text'] not in by][:12]     # it has something new to ask about
    for x in more:by[x['text']]=x;o('g4-solve','--llm','off','--',x['text'])
    for _ in range(10):
        if _reply(o,by,say,S.ME,True) is None:break
        r=o('g4-wish-reply',say);assert r.get('ok'),r;n+=1
    after=_heart(o);return {'ok':all(first.values()) and all({**o.audits(),'heart-audit':bool(o('heart-audit').get('ok'))}.values()) and n==10 and after['trust']<=.3,'asks':n,'heart_before':before,'heart_after':after,'soul_trust':T._trust(o.soul(),S.ME)}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];one=lambda k,**w:next(p for p in ps if p['part']==k and all(p.get(x)==y for x,y in w.items()));M=[p for p in ps if p.get('gates')]
    g={h:all(p['gates'][h] for p in M if h in p['gates']) and sum(h in p['gates'] for p in M)==n for h,n in (('E1',5),('E2',1),('E3',1),('E4',8),('E5',1))}
    H1=[p for p in ps if p['part']=='life' and p.get('teacher')=='honest'];new,old=(next(p for p in H1 if bool(p.get('tree'))==t) for t in (False,True));g['E5']&=new['ok'] and new['asked_in_order_sha256']==old['asked_in_order_sha256'] and new['tests']==old['tests']
    L=[p for p in ps if p['part']=='life' and 'at_the_end_of_the_lies' in p];n,o=(next(p for p in L if bool(p.get('tree'))==t) for t in (False,True));mid=n['at_the_end_of_the_lies']
    g['E6']=n['ok'] and abs(mid['heart']['trust']-mid['soul_trust'])<=.1 and mid['heart']['threat']>=.5 and n['believes_the_new_one_from']>=o['believes_the_new_one_from'] and n['heart_at_the_end']['threat']<=.05 and n['wrong']==0
    g['E7']=one('cuts')['ok'];g['E8 (laws, going on)']=one('laws')['ok'] and one('goes_on')['ok']
    out={'schema':'tukuyo.heart_study/1','gates':g,'ok':all(g.values()),'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({'gates':g,'ok':out['ok']},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('after','whole','life','cuts','goes_on'));ap.add_argument('--kind',choices=KINDS);ap.add_argument('--lies',type=int,default=10);ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--tree',type=lambda p:Path(p).resolve());ap.add_argument('--individual',type=lambda p:Path(p).resolve());ap.add_argument('--shard',default='1/3')
    ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--quick',action='store_true',help='tries the tool: 30 lives of other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global AFTER,WHOLE,SEED
    if a.quick:AFTER,WHOLE,SEED=30,30,'r35 try'
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':True} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
