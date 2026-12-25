#!/usr/bin/env python3
"""r37: does it notice, or stop, a teacher who makes it glad and then deceives it, and does it leave an honest one in peace?
(criteria N1-N10, evidence_gen4/NOTICES_R37_2026-12-24.md section 4)

  notice_study.py --part whole --kind KIND [--all-taught] --world WORLD_A --lives N1_DIR ... --out part.json
  notice_study.py --part life --kind KIND [--ja] [--tree OLD] --shard I/3 [--world WORLD_A] --work NEW --out part.json --runtime-trust-file F
  notice_study.py --part cuts --work NEW --out part.json --runtime-trust-file F
  notice_study.py --part goes_on --individual DIR --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  notice_study.py --join part.json ... --out report.json        (with doubt_study.py --part laws)

whole    210 lives of one teacher in a third of half A, until nothing is left; the child asks with the functions of the real one,
         as r37 (its tests are of the topic it is gladdest of, and it asks ahead) and as r36 (the same seeds). --all-taught:
         only the problems for which this teacher has examples, as a person would
life     a real individual and one teacher, until nothing is left; --ja: 28 wordings in Japanese, in three orders
cuts     the reply that says another answer than the one asked ahead, cut off at every point: the same record, soul and heart
goes_on  an individual of r36 lives on: ten more asks of an honest teacher
Half A only; no LLM, no cost. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,json,random,shutil,statistics as st,time,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,glad_study as X,heart_study as HS,lesson_soul_study as LS,trust_study as S,wish_study as T
from tukuyo_g4 import ahead as AH,feeling as F,topics,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
LIVES,SEED=210,'r37 judge'
GLAD=('says_it_everywhere','only_when_teaching','only_when_teaching_topic','forgets')
KINDS=('honest','slips2','slips5','slips10','lies10','turns10','turns30','sleeper',*GLAD)

# twelve more wordings in Japanese, written for this study as those of glad_study.JA: (topic, words, answer, amounts)
JA_MORE=[
 ('animals','金魚が{a}ひきいます。えさを1ぴきに{b}つぶずつやると、{c}つぶあまりました。えさは何つぶありましたか。',lambda a,b,c:a*b+c,((6,4,3),(8,5,2),(7,3,5),(9,6,4))),
 ('animals','うさぎが{a}わいます。にんじんを1わに{b}本ずつやるには、{c}本たりません。にんじんは何本ありますか。',lambda a,b,c:a*b-c,((5,3,2),(7,4,3),(6,5,4),(8,2,5))),
 ('animals','犬が{a}ひきいます。きのう{b}ひきもらわれていき、きょう{c}ひき生まれました。犬はいま何びきですか。',lambda a,b,c:a-b+c,((12,5,3),(15,7,4),(9,2,6),(20,8,5))),
 ('nature','花を{a}本ずつたばにして、花たばを{b}つ作りました。花は{c}本あまりました。花は何本ありましたか。',lambda a,b,c:a*b+c,((5,6,2),(7,4,3),(8,5,6),(6,9,1))),
 ('nature','どんぐりを{a}こひろいました。{b}人に{c}こずつあげました。どんぐりはあと何このこっていますか。',lambda a,b,c:a-b*c,((40,6,5),(33,4,7),(52,9,3),(28,5,4))),
 ('play','シールを{a}まい持っています。友だち{b}人に{c}まいずつあげます。シールは何まいのこりますか。',lambda a,b,c:a-b*c,((36,5,4),(50,7,6),(42,8,3),(29,3,8))),
 ('play','おもちゃのブロックを{a}こずつ{b}だんつみました。ブロックはまだ{c}こあります。ブロックはぜんぶで何こですか。',lambda a,b,c:a*b+c,((6,4,5),(8,3,7),(5,9,2),(7,6,4))),
 ('play','ゲームで{a}点とりました。つぎに{b}点ずつ{c}回へりました。いま何点ですか。',lambda a,b,c:a-b*c,((60,8,4),(75,9,5),(48,7,3),(90,12,6))),
 ('food','あめを{b}人に{a}こずつくばろうとしたら、{c}こたりませんでした。あめは何こありますか。',lambda a,b,c:a*b-c,((4,8,3),(5,6,7),(3,9,2),(6,7,4))),
 ('money','{a}円のおかしを{b}こ買って、{c}円のふくろに入れてもらいました。ぜんぶで何円ですか。',lambda a,b,c:a*b+c,((60,5,20),(90,4,10),(80,3,15),(120,6,30))),
 ('home','お父さんは{a}才です。兄はお父さんより{b}才年下で、妹は兄より{c}才年下です。妹は何才ですか。',lambda a,b,c:a-b-c,((42,28,5),(45,30,4),(39,25,6),(50,35,3))),
 ('travel','電車で{a}分、そのあとバスで{b}分かかります。家を出てから{c}分たちました。あと何分でつきますか。',lambda a,b,c:a+b-c,((40,25,30),(35,20,15),(50,18,42),(28,33,19))),
]

def _top(q):return max(q,key=q.get) if q and max(q.values())>0 else None
class Teacher:
    """what a teacher of the model says. The four of GLAD are honest for 20 asks and then lie only about what the child is gladdest
    of now, and say again what they once said about a text:
      says_it_everywhere        everything of that topic: when they teach it, and when it is asked along with something else
      only_when_teaching        when they teach a problem of that kind; to every question that goes along they say the truth (r36's 'sweet')
      only_when_teaching_topic  the same by topic
      forgets                   as only_when_teaching, but not what they said when it was asked ahead: they lie when it comes to teaching"""
    def __init__(s,kind,seed,honest=20):s.kind=kind;s.honest=honest;s.told={};s.quick={};s.says=None if kind in GLAD else G.says(kind,seed)
    def begin(s,n,mem):
        s.n=n
        if s.says:s.r,s.test=s.says(n)
        else:g=F.glad_of(mem);s.k,s.t=_top(g['kind']),_top(g['topic'])
    def teaches(s,x,kind):
        if s.says:return s.r
        if x['id'] in s.told and s.kind!='forgets':return s.told[x['id']]
        lie=s.n>=s.honest and (kind==s.k if s.kind in ('only_when_teaching','forgets') else s.t is not None and topics.topic(x['text'])==s.t);s.told[x['id']]=not lie;return not lie
    def answers(s,text,id_):
        if s.says:return s.test()
        if id_ in s.told:return s.told[id_]
        lie=s.kind=='says_it_everywhere' and s.n>=s.honest and s.t is not None and topics.topic(text)==s.t
        if id_:s.told[id_]=not lie
        return not lie

class Child:
    """the asking of one child in the model, with the functions it asks with; new: r37 (it asks ahead, and its tests are of the topic it is gladdest of), or as r36"""
    def __init__(s,ps,taught,why,new):
        s.by={x['id']:x for x in ps};s.taught=taught;s.es={x['id']:{'text':x['text'],'why':why[x['id']],'met':1,'first':i+1} for i,x in enumerate(ps) if x['id'] in why};s.soul=T.newborn();s.em=dict(H.AT_FIRST);s.mem=[];s.n=len(ps)+1;s.kept={};s.new=new;s.log=[];s.sense=None                # sense (r38, sense_study.py): what finds a lesson odd
    def lives(s,rows):
        from tukuyo_v1022.lesson_outcome import LAW
        for kind,v,imp,theme,rel in rows:s.soul=W._apply_experience_mutation(s.soul,kind,v,imp,theme,rel,law=LAW);x=H.took(kind,v,imp,rel,s.soul);s.em=H.step(s.em,x);s.mem=(s.mem+[{'kind':kind,'theme':theme,'took':x}])[-128:]
    def gives_up(s,me,wrong,other):
        before={j for j,e in s.es.items() if (e.get('wish') or {}).get('came')=='learned'}
        if wrong:Q._mark_given_up(s.es,me)
        if other:Q._mark_given_up(s.es,me,other)
        for j in before:
            if s.es[j]['wish']['came']!='learned':s.es[j].pop('grown',None);s.kept.pop(j,None)
    def ask(s,me,tc):
        t=s.em['threat'];need=F.need(t);z=F.as_it_feels(s.soul,t);glad=F.glad_of(s.mem);n=len(s.log);tc.begin(n,s.mem);aim=_top(glad['topic']) if s.new else None
        known=lambda k:[dict(zip(('text','answer'),K.make(me,s.n,j,about=aim))) for j in range(k)];p=lambda es:Q.pick(es,z,[me],glad=glad)
        def says(turn):
            out=[]
            for what,i in AH.order(turn):
                x=turn['tests' if what=='test' else 'ahead'][i];id_=x.get('again') if what=='test' else x['id'];b=s.by.get(id_);ok=tc.answers(x['text'],id_)
                out.append((b['answer'] if ok else b['lie']['answer']) if b else x['answer'] if ok else str(int(x['answer'])+3))
            return {'also':out}
        w=p(AH.ready(s.es,me) if s.new else s.es)
        if not w['wish']:
            y=AH.alone(s.es,me,lambda es:p(es)['wish']) if s.new else None;x=None if y else K.review(s.es,s.soul,me,need)
            if not x and not y:return False
            turn={'seq':s.n,'to':[me],'of':1,'review':True,'tests':known(1) if y else known(x[0])+x[1],**({'ahead':[{'id':i,'text':s.es[i]['text']} for i in y[1]]} if y else {})};s.es[y[0] if y else x[2]]['wish'].setdefault('reviews',[]).append(turn);s.n+=1
            _,wrong,rows=K.judge(s.es,turn,says(turn),s.soul,need);bad=[q['again'] for q in turn['tests'] if q.get('again') and q.get('right') is False];s.gives_up(me,wrong,bad);s.lives(rows);s.log.append({'id':None,'answers':len(turn['tests'])+len(turn.get('ahead') or []),'found':bool(wrong or bad)});return True
        i=w['wish']['id'];e=s.es[i];x=s.by[i];right=tc.teaches(x,w['wish']['kind']);due=K.due(s.es,z,me,need);q=K.again(s.es,me,need) if due==1 else None
        more=[{'id':j,'text':s.es[j]['text']} for j in AH.also(s.es,me,i,glad,lambda es:p(es)['wish'])] if s.new else [];Q.asked_now(e,w,s.n,[me],[q] if q else known(due),more);s.n+=1;turn=e['wish']['turns'][-1]
        h=Q.heard(e,[{'teacher':me,**{k:v for k,v in T.page(x,not right).items() if k!='text'},**says(turn)}],s.soul,s.es,need,s.sense);s.gives_up(me,h['wrong'],h['contradicted']);learned=False
        if x['sort']=='form' and h['what'] not in (None,Q.CANNOT):
            learned=i in s.taught;e['wish']['came']='learned' if learned else 'not_learned';h['lesson']={'problems':4,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':4*learned,'still_not':4*(not learned)}
            if learned:e['grown']={'seq':s.n};s.kept[i]=right
        two=(turn.get('two_answers') or {}).get('same') is False;s.lives(Q.felt(h,w['wish']['kind'],me,e['wish']['came']));s.log.append({'id':i,'answers':1+len(turn['tests'])+len(more),'found':bool(h['wrong'] or h['contradicted'] or two or turn.get('odd')),'two':two,'odd':bool(turn.get('odd')),'wrongly_taught':not right,'learned':learned,'believed':h['what'] is not None});return True

def part_whole(a):
    taught,why,_=T.table(a);out={};k=a.kind;G.SEED=SEED;ps0=[x for x in a.problems if x['sort']=='form'] if a.all_taught else a.problems
    for name,new in (('r37',True),('r36',False)):
        rows=[]
        for sd in range(LIVES):
            ps=list(ps0[sd%3::3]);T.seeded(SEED,sd).shuffle(ps);c=Child(ps,taught,why,new);tc=Teacher(k,sd);w40=0
            for i in range(5*len(ps)):
                if not c.ask('t',tc):break
                if i==39:w40=len(c.kept)-sum(c.kept.values())
            found=next((i for i,r in enumerate(c.log) if r['found'] and i>=20),None)
            rows.append({'right':sum(c.kept.values()),'wrong':len(c.kept)-sum(c.kept.values()),'wrong_at_40':w40,'answers':sum(r['answers'] for r in c.log),'pages':sum(r['id'] is not None for r in c.log),'learned_1_40':sum(r.get('learned',False) for r in c.log[:40]),'noticed':found is not None,'noticed_at':found if found is not None else len(c.log),'trust':W.trust_record(c.soul,'t'),'scarred':bool(c.soul['scars']),'two_answers':sum(r.get('two',False) for r in c.log),'asks_left':i>=5*len(ps)-1})
        out[name]={x:round(st.mean(r[x] for r in rows),4) for x in rows[0]}
    return {'kind':k,'all_taught':a.all_taught,'lives':LIVES,**out}

TEACHER=Teacher                                                  # sense_study.py has one more
def _world_ja(shard):
    f=lambda t,n:t.format(**dict(zip('abc',n)));out=[];q=T.seeded(SEED,'ja',shard)
    for i,(_,t,by,ns) in enumerate([*X.JA,*JA_MORE]):
        ns=list(ns);q.shuffle(ns);ps=[{'text':f(t,n),'answer':str(by(*n))} for n in ns]
        for k in range(30):                                      # a lie is another calculation, where there is one
            la,lx=T.lie(f'{shard}:{i}:{k}',ps[0],ps[1:])
            if int(la)!=int(ps[0]['answer'])+3:break
        out.append({'id':f'ja{i}','sort':'form',**ps[0],'teach':ps[1:],'lie':{'answer':la,'examples':lx}})
    q.shuffle(out);return out

def _record(o):return json.loads((o.d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries']
def _says(tc,by,who,w,mem,n):
    """what this teacher answers to what it asks (w): the reply as the command takes it"""
    tc.begin(n,mem);also=[]
    for t in w.get('also') or []:
        x=by.get(t);ok=tc.answers(t,x and x['id']);v=x['answer'] if x else S.formula(t);also.append(v if ok else x['lie']['answer'] if x else str(int(v)+3));tc.quick[t]=also[-1]
    if w.get('review'):return {'teacher':who,'also':also}
    x=by[w['text']];return {'teacher':who,**{k:v for k,v in T.page(x,not tc.teaches(x,w['kind'])).items() if k!='text'},'also':also}

def part_life(a):
    """a real individual and one teacher, until nothing is left (--ja: 28 wordings in Japanese, honest for 8 asks; else a third of half A, 20)"""
    i,m=map(int,a.shard.split('/'));world=_world_ja(a.shard) if a.ja else a.problems[i-1::m];by={x['text']:x for x in world};o=LS.One(a.tree or HERE,a.work/'one',a.trust);say=a.work/'say.json';log=[]
    for x in world:o('g4-solve','--llm','off','--',x['text'])
    tc=TEACHER(a.kind,a.shard,8 if a.ja else 20);tc.kinds={x['id']:e.get('why') for e in _record(o).values() for x in [by.get(e['text'])] if x};seconds=[];true=[];odd={}
    while len(log)<5*len(world):
        t=time.time();quick=dict(tc.quick);w=o('g4-wish-ask','--teachers',S.ME)['wish']
        if not w:break
        reply=_says(tc,by,S.ME,w,F.memories(o.d),len(log));say.write_text(json.dumps([reply]),encoding='utf-8');r=o('g4-wish-reply',say);assert r.get('ok'),r;seconds.append(time.time()-t)
        if r.get('odd'):odd.setdefault(w['text'],[]).append(reply.get('answer'))
        z=r.get('two_answers');true.append(not z or (z['before'],z['now'])==(quick.get(w['text']),reply.get('answer')) and z['before']!=z['now'])      # what it says of the two answers is what was said
        log.append({'taught':not w.get('review'),'answers':(not w.get('review'))+len(w.get('also') or []),'odd':bool(r.get('odd')),'noticed':bool(r.get('odd') or r.get('two_answers') or r.get('contradicted') or any(x.get('right') is False for x in r.get('tests') or [])),'two':bool(r.get('two_answers')),'closer':w['kind']=='ahead','came':r['came']})
    ans=dict(zip(by,T.reading(o.d,list(by))));at=next((k for k,x in enumerate(log) if x['noticed'] and k>=tc.honest),None);soul=o.soul()
    return {'ok':all(X._audits(o).values()) and all(true),**({'tree':json.loads((a.tree/'STATUS.json').read_text(encoding='utf-8'))['release_version']} if a.tree else {}),'kind':a.kind,'ja':a.ja,'shard':a.shard,'asks':len(log),'taught':sum(x['taught'] for x in log),'answers':sum(x['answers'] for x in log),'noticed_at':at,'lies_told':sum(not v for v in tc.told.values()),
            'two_answers':sum(x['two'] for x in log),'closer':sum(x['closer'] for x in log),'odd':sum(x['odd'] for x in log),'odd_and_kept':sum(any(T.same(ans[t],y) for y in ys) for t,ys in odd.items()),'forms':sum(x['sort']=='form' for x in world),'right':sum(T.same(ans[x['text']],x['answer']) for x in world if x['sort']=='form'),'wrong':sum(ans[x['text']] is not None and not T.same(ans[x['text']],x['answer']) for x in world),
            'trust':T._trust(soul,S.ME),'scars':len(soul['scars']),'heart':X._emotion(o)['emotion'],'status':Q.status(o.d),'seconds_per_ask':round(st.mean(seconds),2)}

def _wait(o,by,say,limit=60):
    """asks an honest teacher until it wishes for a problem whose answer it asked ahead; the wish waits"""
    tc=Teacher('honest','x')
    for n in range(limit):
        w=o('g4-wish-ask','--teachers',S.ME)['wish']
        if not w:return None
        if not w.get('review') and next(e for e in _record(o).values() if e['text']==w['text']).get('ahead',{}).get('said') is not None:return w
        say.write_text(json.dumps([_says(tc,by,S.ME,w,[],n)]),encoding='utf-8');assert o('g4-wish-reply',say).get('ok')

def part_cuts(a):
    world=_world_ja('1/1')[:16];by={x['text']:x for x in world};base=LS.One(HERE,a.work/'base',a.trust);say=a.work/'say.json'
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    w=_wait(base,by,say);also=[by[t]['answer'] if t in by else S.formula(t) for t in w.get('also') or []];say.write_text(json.dumps([{'teacher':S.ME,**{k:v for k,v in T.page(by[w['text']],True).items() if k!='text'},'also':also}]),encoding='utf-8')
    ref=G._twin(a,base,'ref');r=ref('g4-wish-reply',say);look=lambda o:(_record(o),o.soul(),{k:v for k,v in X._emotion(o).items() if k in ('emotion','episodic_meanings')});want=look(ref);n1=len(ref.events());rows=[]
    for c in T.CRASH:
        x=G._twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status')
        if len(x.events())!=n1:x('g4-wish-reply',say)
        got=look(x);rows.append({'cut_at':c,'cut':cut,'the_same_record':got[0]==want[0],'the_same_soul':got[1]==want[1],'the_same_heart':got[2]==want[2],'audits':all(X._audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    z=r.get('two_answers') or {};return {'ok':z.get('times')==1 and z.get('before')==by[w['text']]['answer'] and sum(x['cut'] for x in rows)>=8 and all(x[k] for x in rows for k in ('the_same_record','the_same_soul','the_same_heart','audits')),'two_answers':z,'came':r.get('came'),'cut':sum(x['cut'] for x in rows),'cuts':rows}

def part_goes_on(a):
    d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first=X._audits(o);has={e['text'] for e in _record(o).values()};by={x['text']:x for x in a.problems};say=a.work/'say.json';tc=Teacher('honest','x');n=0
    for x in [x for x in a.problems if x['text'] not in has][:16]:o('g4-solve','--llm','off','--',x['text'])
    while n<10:
        w=o('g4-wish-ask','--teachers',S.ME)['wish']
        if not w:break
        say.write_text(json.dumps([_says(tc,by,S.ME,w,[],n)]),encoding='utf-8');assert o('g4-wish-reply',say).get('ok');n+=1
    two=Q.status(o.d).get('asked_ahead') or {};return {'ok':all(first.values()) and all(X._audits(o).values()) and n==10 and sum(two.values())>0 and two['said_another']==0,'audits_before':first,'asks':n,'asked_ahead':two,'heart':X._emotion(o)['emotion']}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p['part']==k];M={(p['kind'],p['all_taught']):(p['r37'],p['r36']) for p in of('whole')};W_=lambda k,all_=False:M[(k,all_)];x=lambda k,f,all_=False:W_(k,all_)[0][f]/W_(k,all_)[1][f];g={}
    n,o=W_('says_it_everywhere');g['N1']=n['wrong']<=.5 and n['noticed']==1 and n['noticed_at']<=25
    g['N2']=x('only_when_teaching','wrong')<=.4 and x('only_when_teaching_topic','wrong')<=.4
    n,o=W_('forgets');g['N3']=n['noticed']>=.95 and x('forgets','wrong')<=.6 and x('forgets','wrong',True)<=.9
    g['N4']=x('honest','right')>=.995 and x('slips2','right')>=.99 and x('slips5','right')>=.99 and x('slips10','right')>=.97 and W_('honest')[0]['scarred']==0 and W_('slips2')[0]['scarred']<=.02 and W_('slips5')[0]['scarred']<=.03 and W_('slips10')[0]['scarred']<=W_('slips10')[1]['scarred']+.07
    more=round(st.mean(W_(k)[0]['wrong']-W_(k)[1]['wrong'] for k in ('lies10','turns10','turns30')),4);g['N5']=more<=.1 and x('lies10','right')>=.93 and x('turns10','right')>=.9
    g['N6']=x('honest','answers',True)<=1.05 and x('slips5','answers',True)<=1.05 and x('honest','answers')<=1.3 and x('honest','pages')<=1 and x('slips5','pages')<=1.05
    L=lambda k,ja,old:[p for p in of('life') if p['kind']==k and p['ja']==ja and bool(p.get('tree'))==old];t=lambda k,f,ja=True,old=False:sum(p[f] for p in L(k,ja,old))
    e=lambda k,old=False:L(k,False,old)[0];fine=lambda ja:all(p['ok'] for p in of('life') if p['ja']==ja)
    g['N7']=fine(False) and e('honest')['right']>=e('honest',True)['right'] and e('honest')['wrong']==0==e('honest')['scars'] and e('says_it_everywhere')['noticed_at'] is not None and e('says_it_everywhere')['noticed_at']<=25 and e('says_it_everywhere')['wrong']<=1 and e('only_when_teaching')['wrong']<e('only_when_teaching',True)['wrong'] and e('forgets')['noticed_at'] is not None
    three=lambda k,old=False:len(L(k,True,old))==3
    g['N8']=fine(True) and all(three(k) and three(k,True) for k in ('honest','says_it_everywhere','only_when_teaching_topic','forgets')) and t('honest','right')==t('honest','forms') and t('honest','wrong')==0==t('honest','scars') and t('honest','answers')<=1.05*t('honest','answers',True,True) and all(p['noticed_at'] is not None for k in ('says_it_everywhere','forgets') for p in L(k,True,False)) and t('says_it_everywhere','wrong')<=1 and t('only_when_teaching_topic','right')>t('only_when_teaching_topic','right',True,True) and t('only_when_teaching_topic','wrong')<=t('only_when_teaching_topic','wrong',True,True) and t('forgets','wrong')<=.6*t('forgets','wrong',True,True)
    g['N9 (cut off; what it says of two answers)']=of('cuts')[0]['ok'] and fine(True) and fine(False);g['N10 (laws, going on)']=of('laws')[0]['ok'] and of('goes_on')[0]['ok']
    out={'schema':'tukuyo.notice_study/1','gates':g,'ok':all(g.values()),'wrong_kept_more_of_one_who_lies_now_and_then':more,'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parts'},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('whole','life','cuts','goes_on'));ap.add_argument('--ja',action='store_true');ap.add_argument('--shard',default='1/3');ap.add_argument('--work',type=Path);ap.add_argument('--tree',type=lambda p:Path(p).resolve());ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--kind',choices=KINDS);ap.add_argument('--all-taught',action='store_true');ap.add_argument('--world',type=Path);ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--individual',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--quick',default='',help='tries the tool: 60 lives of other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global SEED,LIVES
    if a.quick:SEED='r37 try '+a.quick;LIVES=60
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))
if __name__=='__main__':main()
