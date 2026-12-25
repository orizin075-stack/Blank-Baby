"""r27: the child asks a teacher for what it lacks (tukuyo_g4/wish.py; evidence_gen4/SOUL_ASKS_R27_2026-12-22.md)"""
import copy,json,os,re,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import growth,self_code as S,wish as Q
from tukuyo_v977 import whole_state as W
from test_v1022_9_self_code import cli
from test_v1022_9_10_r25_taught_forms import KITES,SARA,ex
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
P='Kim had 15 kites. Yesterday Kim tore 3 kites at the park. How many kites can Kim fly?'
NEW='Zoe had 31 kites. Yesterday Zoe tore 9 kites at the park. How many kites can Zoe fly?'
VAGUE='Tom has some apples. He gives 3 apples to Ann. How many apples does Tom have now?'
def soul(**t):
    s=W._default_soul({'individual_id':'MODEL'})
    if t:s['temper']={'wariness':.5,'novelty':.5,'autonomy':.5,**t}
    return s
def live(s,*exs):
    for x in exs:s=W._apply_experience_mutation(s,*x,law=6)
    return s
def kinds(**k):return {x:dict(zip(('open','asked','learned','waited'),v)) for x,v in k.items()}

# ---------------------------------------------------------------- the choice
def test_the_kind_is_the_souls_choice():
    k=kinds(paid=(9,8,8,1),fresh=(9,0,0,1))
    assert Q.choose(soul(novelty=.1),k)[0]=='paid' and Q.choose(soul(novelty=.9),k)[0]=='fresh'                       # the same record, another soul
    assert Q.choose(soul(),kinds(paid=(9,8,8,1),vain=(9,8,0,1)))[0]=='paid'
    assert Q.choose(soul(),kinds(few=(1,2,1,1),many=(9,2,1,1)))[0]=='many'                                            # curiosity: where more is open
    assert Q.choose(soul(),{})==(None,'NOTHING_TO_ASK',{})
    assert Q.choose(soul(novelty=.3),k)==Q.choose(soul(novelty=.3),copy.deepcopy(k))
def test_no_kind_is_left_waiting():
    k=kinds(paid=(9,50,50,0),vain=(1,9,0,3),old=(1,9,0,5))
    assert Q.choose(soul(novelty=.1),k)[:2]==('paid','score')
    k['old']['waited']=6;assert Q.choose(soul(novelty=.1),k)[:2]==('old','waited')
    k['vain']['waited']=7;assert Q.choose(soul(novelty=.1),k)[:2]==('vain','waited')
def test_whom_it_asks():
    ts=['a','b','c'];s=soul()
    assert Q.whom(s,'story',ts,{})[0]==['a','b'] and Q.whom(s,'story',ts,{('a','story'):5})[0]==['b','c']              # nobody met yet: the one asked least
    s=live(s,('parent_error',-.3,.2,'g4:asked@story','a'),('parent_help',.4,.2,'g4:asked@story','c'))
    assert Q.whom(s,'story',ts,{})[0]==['c','b']
    s['scars'].append({'kind':'betrayal','relation':'c'});p=Q.whom(s,'story',ts,{})[1]
    t=W.temper(s);assert round(p['c']-W.domain_trust_record(s,'c','story'),6)==round(t['novelty']*.3-t['wariness']*.2,6)
def test_a_teacher_named_like_a_relation_of_the_soul_is_kept_apart():
    s=live(soul(),*[('parent_help',.4,.2,'g4:reading@story','parent:claude')]*9)
    assert Q.whom(s,'story',['parent:claude'],{})[1]['parent:claude']==Q.whom(s,'story',['b'],{})[1]['b']
def test_the_record_tells_what_waited():
    e=lambda why,first,*turns,**w:{'text':'t','why':why,'met':1,'first':first,**({'wish':{'turns':[{'seq':q,'kind':why,'to':['a'],'of':3,**j} for q,j in turns],'said':{'a':{}},**w}} if turns else {})}
    es={'1':e('x',1),'2':e('y',2,(5,{}),(6,{'judge':True}),came='no_examples'),'3':e('y',3,(7,{}),came='learned')|{'grown':{'seq':8}},'4':e('z',9),'5':e('gone',4,(10,{}),came='cannot_be_told')}
    k,asked=Q.kinds_of(es,['a','b','c'])
    assert {x:(q['open'],q['asked'],q['learned'],q['waited']) for x,q in k.items()}=={'x':(1,0,0,3),'y':(1,2,1,1),'z':(1,0,0,1)}  # a judge asked is no choice
    assert asked[('a','y')]==3

# ---------------------------------------------------------------- what they say
def test_words_and_numbers():
    assert [Q.value(x) for x in ('1,200','1.50','3/2',' 7 ','many','1/0',None)]==['1200','3/2','3/2','7',None,None,None]
    assert Q.reply({'answer':'many'})=={}==Q.reply({}) and Q.reply({'cannot_be_told':True,'answer':'3'})=={'cannot':True}
    assert 'examples' not in Q.reply({'answer':'3','examples':[{'text':'a b','answer':'some'}]})                      # an example without a number: none are taken
    assert len(Q.reply({'answer':'3','examples':[{'text':f'x {i}','answer':i} for i in range(9)]})['examples'])==Q.MAX_EXAMPLES
    for bad in ([],{'answer':1,'examples':'x'},{'answer':1,'examples':[{'answer':1}]},{'answer':1,'examples':[{'text':'x'*2000,'answer':1}]}):
        with pytest.raises(ValueError):Q.reply(bad)
    with pytest.raises(ValueError):Q.names([])
    assert Q.names([' a  b ','a b','c'])==['a b','c']
def test_one_word_is_not_enough_when_there_are_others():
    r=lambda *a:{f't{i}':({'cannot':True} if x=='?' else {'answer':x} if x else {}) for i,x in enumerate(a)}
    A=lambda s,of=3:Q.agreed(s,of)[0]
    assert A(r('5'),1)=='5' and A(r('5'),2) is None and A(r('5',None)) is None and A(r('5','5'))=='5' and A(r('5','6')) is None
    assert A(r('5','6','5'))=='5' and A(r('5','6','5','6')) is None and A(r('?','?'))==Q.CANNOT and A(r('?','5')) is None and A(r(None,None)) is None
def entry(**k):return {'text':P,'why':'story','met':1,'first':1,**k}
def asks(e,to,of=3,n=5,by='score'):Q.asked_now(e,{'wish':{'kind':'story','to':to},'chosen_by':by},n,['x']*of)
def test_a_liar_loses_its_trust_and_each_word_is_judged_once():
    e=entry();s=soul();asks(e,['liar','a']);h=Q.heard(e,[{'teacher':'liar','answer':13},{'teacher':'a','answer':12}],s)
    assert h['what'] is None and h['lived']==[] and e['wish']['came']=='disagree' and [x[0] for x in Q.felt(h,'story','a','disagree')]==['honesty']
    p=Q.pick({'1':e,'2':entry(text='another',first=2)},s,['liar','a','b']);assert (p['wish']['id'],p['wish']['to'],p['chosen_by'])==('1',['b'],'judge')     # it asks another about the same first
    asks(e,['b'],by='judge',n=6);h=Q.heard(e,[{'teacher':'b','answer':'12'}],s)
    assert h['what']=='12' and [(x[0],x[4]) for x in h['lived']]==[('parent_error','liar'),('parent_help','a'),('parent_help','b')] and e['wish']['came']=='no_examples'
    s=live(s,*h['lived']);assert W.trust_record(s,'liar')<.5<W.trust_record(s,'a')
    e['wish']['turns'].append({**e['wish']['turns'][-1],'to':['c'],'seq':7});h=Q.heard(e,[{'teacher':'c','answer':'12'}],s)
    assert [(x[0],x[4]) for x in h['lived']]==[('parent_help','c')]
def test_examples_are_not_begged_of_one_it_doubts():
    s=live(soul(),('parent_error',-.3,.2,'g4:asked@story','liar'));w=lambda came:entry(wish={'turns':[{'seq':3,'kind':'story','to':['a','b'],'of':3}],'said':{'a':{},'b':{}},'came':came})
    assert Q.left(w('no_examples'),['a','b','liar'],s)==[] and not Q.askable(w('nobody_knows'),['a','b','liar'],s)
    assert Q.left(w('no_examples'),['a','b','c'],s)==['c'] and Q.left(w('disagree'),['a','b','liar'],s)==['liar'] and Q.left(entry(),['a','liar'],s)==['a','liar']
def test_what_is_closed():
    for came in Q.CLOSED[1:]+(Q.WAITING,):assert not Q.askable(entry(wish={'turns':[],'said':{},'came':came}),['a'])
    assert Q.askable(entry(wish={'turns':[],'said':{'a':{}},'came':'learned'}),['a']) and not Q.askable(entry(grown={'seq':1},wish={'came':'learned'}),['a'])   # taken back; reads it
def test_only_those_asked_may_answer():
    e=entry();asks(e,['a','b'])
    for bad in ([{'teacher':'c','answer':1}],[{'answer':1}],[{'teacher':'a','answer':1},{'teacher':'a','answer':2}]):
        with pytest.raises(ValueError):Q.heard(copy.deepcopy(e),bad,soul())
    one=entry();asks(one,['a'],of=1);h=Q.heard(one,{'answer':12},soul());assert h['what'] is None and one['wish']['came']=='not_believed'                            # one teacher only: its name may be left out; its word alone is not enough before it was tested (r29)
def test_what_a_person_types():
    assert Q.said('a','12',['x 3 = 4','y 4＝5'])==[{'teacher':'a','answer':'12','examples':[{'text':'x 3','answer':'4'},{'text':'y 4','answer':'5'}]}]
    assert Q.said('a',cannot=True)==[{'teacher':'a','cannot_be_told':True}] and Q.said('a',unknown=True)==[{'teacher':'a'}]
    for bad in (('a',None,[]),('a','x',[]),('a','1',['no answer']),('a','1',['x = many'])):
        with pytest.raises(ValueError):Q.said(*bad)

# ---------------------------------------------------------------- an individual
@pytest.fixture(scope='module')
def born(tmp_path_factory):
    d=tmp_path_factory.mktemp('wish')/'data';assert cli(d,'init')['ok']
    for t in (P,VAGUE):assert cli(d,'g4-solve','--llm','off','--',t)['answer'] is None
    return d
def book(p,t,**over):
    pages=[{'text':P,'answer':'12','examples':ex(KITES),**over},{'text':VAGUE,'cannot_be_told':True}]
    f=p/f'{t}.json';f.write_text(json.dumps({'schema':Q.NOTEBOOK,'teacher':t,'pages':pages}));return str(f)
def copyof(born,tmp_path):d=tmp_path/'data';shutil.copytree(born,d);return d
def events(d):return [json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines()]
def record(d):return {e['text']:e for e in json.loads((d/'g4'/'unread.json').read_text())['entries'].values()}
def read(d,t):return cli(d,'g4-solve','--llm','off','--no-learn','--no-soul','--',t)['answer']

@posix
def test_it_asks_learns_and_lives_it(born,tmp_path):
    d=copyof(born,tmp_path);nb=[book(tmp_path,'mari'),book(tmp_path,'ken')];n0=len(events(d));seen=cli(d,'g4-wish','--teachers','mari,ken');before=(d/'g4'/'unread.json').read_bytes()
    assert seen['wish'] and cli(d,'g4-wish','--teachers','mari,ken')['wish']==seen['wish'] and (d/'g4'/'unread.json').read_bytes()==before and len(events(d))==n0      # looking changes nothing
    assert seen['wish']['text'] in seen['wish']['words']['ja'] and '例' not in seen['wish']['words']['en']
    got={(r:=cli(d,'g4-beg',*nb))['wish']['text']:r for _ in range(2)}
    assert got[P]['came']=='learned' and got[VAGUE]['came']=='cannot_be_told' and cli(d,'g4-beg',*nb)['reason']=='NOTHING_TO_ASK'
    assert read(d,NEW)=='22' and read(d,P)=='12' and read(d,VAGUE) is None and read(d,NEW.replace('31','some')) is None
    r=record(d);assert r[P]['grown']['teachers']==['mari'] and r[P]['wish']['came']=='learned' and all(r[t]['grown'] for t,_ in KITES) and r[VAGUE]['wish']['came']=='cannot_be_told'
    from tukuyo_v1022.lesson_outcome import LAW
    lived=[(e['kind'],e['relation'],e['origin'],e['law']) for e in events(d)[n0:]];learn=[e for e in events(d)[n0:] if e['kind']=='learning']
    assert lived.count(('parent_help','mari','checked',LAW))==2==lived.count(('parent_help','ken','checked',LAW)) and len(lived)==6 and sorted((e['valence'],e['importance']) for e in learn)==[(.1,.1),(.5,1.)]
    # what it was taught is no discovery of its own
    cli(d,'g4-reflect','--act');assert len(events(d))==n0+6
    g=cli(d,'g4-self');assert g['growth']['cannot_be_told']==1 and g['growth']['cannot_read_yet']==0 and not g['growth']['wants_to_learn'] and any('asked its teachers' in x for x in g['life_story']['told'])
    assert not any('its life with its parents' in x and '6 experiences' in x for x in g['life_story']['told'])
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
    # taken back: it may ask again, as if for the first time
    cli(d,'self-code-take-back');assert read(d,P) is None and cli(d,'g4-wish','--teachers','mari,ken')['wish']['text']==P
    assert cli(d,'g4-beg',*nb)['came']=='learned' and read(d,NEW)=='22'

@posix
def test_a_person_answers(born,tmp_path):
    d=copyof(born,tmp_path);w=cli(d,'g4-wish-ask');assert w['waiting'] and w['wish']['to']==['先生'];again=cli(d,'g4-wish-ask');assert again['wish']==w['wish']                     # one wish at a time
    also=lambda w:[x for t in w['wish'].get('also') or [] for x in ('--also',formula(t))]                              # r29: what it knows, asked along with it
    if w['wish']['text']==VAGUE:assert cli(d,'g4-wish-reply','--cannot-be-told',*also(w))['came']=='cannot_be_told';w=cli(d,'g4-wish-ask')
    assert w['wish']['text']==P
    r=cli(d,'g4-wish-reply','--answer','12',*[x for t,a in KITES for x in ('--example',f'{t} = {a}')],*also(w));assert r['came']=='learned' and read(d,NEW)=='22'
    assert {e['theme'] for e in events(d) if e['kind']=='parent_help'}=={'g4:asked@known'}                              # nobody else could confirm it, but it was right about what it knows
    assert not cli(d,'g4-wish-reply','--answer','12').get('ok')                                                        # nothing was asked

def test_the_conversation(born,tmp_path,monkeypatch):
    d=copyof(born,tmp_path);told=[];heard=iter([]);hear=lambda p:next(heard)
    first=Q.look(d,['先生'])['wish']['text'];later=iter(['']);assert '待って' in Q.conversation(d,lambda p:next(later),told.append) and Q.look(d,['先生'])['waiting']
    says={VAGUE:['決まらない'],P:['わからない']}
    for _ in range(2):
        t=Q.look(d,['先生'])['wish']['text'];it=iter(says[t]);hear_=lambda p:formula(told[-1][3:]) if re.match('（\\d）',told[-1]) else next(it);out=Q.conversation(d,hear_,told.append);assert out==Q.CAME['cannot_be_told' if t==VAGUE else 'nobody_knows']
    assert first in told[1] and Q.conversation(d,hear,told.append)=='いま、教えてほしい問題はありません。'

def test_what_is_a_problem_in_the_conversation():
    for t in (P,SARA[0][0],'りんごが5個、みかんが3個あります。あわせていくつ？'):assert Q.a_problem(t),t
    for t in ('2018年のワールドカップの得点王は何点取った？','こんにちは','5+3','りんごが5個、みかんが3個あります。','I have 2 cats and 3 dogs.'):assert not Q.a_problem(t),t
    assert Q.words({'text':'x','why':'story'},['先生','ken'])['ja'].startswith('先生、kenさん、「x」')

@posix
def talk(d,say,answer,example):
    """a talk through the command line: say, answer and example are what the person types at each prompt; what is asked
    along with a wish (（1）...) is answered by the formula (r29)"""
    import subprocess
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8'}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR');root=Path(__file__).resolve().parents[1];say,answer,example=iter(say),iter(answer),iter(example);out='';raw=b''
    p=subprocess.Popen([sys.executable,'-B',str(root/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),'chat'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    while chunk:=os.read(p.stdout.fileno(),65536):
        raw+=chunk;out=raw.decode('utf-8','ignore')
        for prompt,lines in ((Q.MADE,iter(['書く'])),('あなた > ',say),('答え > ',answer),('例 > ',example)):
            if out.endswith(prompt) and raw.endswith(prompt.encode()):
                last=out.splitlines()[-2] if '\n' in out else '';m=re.search(r'TUKUYO > （\d）(.+)$',last)
                line=formula(m[1]) if prompt=='答え > ' and m else next(lines);p.stdin.write((line+'\n').encode());p.stdin.flush();raw+=b'\n';break
    p.wait(timeout=60);return out
def test_a_talk_in_which_it_begs(born,tmp_path):
    d=copyof(born,tmp_path);assert cli(d,'g4-wish-ask')['wish']                                                      # an older wish waits: it is asked again first
    w=Q.look(d,['先生'])['wish']['text'];first=['決まらない','わからない'] if w==VAGUE else ['わからない','決まらない']
    out=talk(d,[SARA[0][0],'/ねだる','/ねだる','/ねだる','さらが8まいあります。1まいにくりを4こずつのせると、3こあまりました。くりは何こありますか。','/exit'],[*first,'14'],
             [f'{t} = {a}' for t,a in SARA[1:]]+['さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。 = 59',''])
    assert 'まだひとりでは答えられません' in out and '読めるようになりました' in out and 'TUKUYO > 35' in out and 'ERROR' not in out,out[-1500:]
    assert SARA[0][0] in record(d) and record(d)[SARA[0][0]]['grown'] and cli(d,'whole-audit')['ok']

@posix
def test_teachers_who_disagree_teach_nothing(born,tmp_path):
    d=copyof(born,tmp_path);lie=[{'text':t,'answer':str(int(a)+1)} for t,a in KITES];nb=[book(tmp_path,'liar',answer='13',examples=lie),book(tmp_path,'mari')]
    came=[cli(d,'g4-beg',*nb).get('came') for _ in range(3)]
    assert sorted(map(str,came))==['None','cannot_be_told','disagree'] and read(d,P) is None and not (d/'g4'/'self_code.json').exists()
    r=cli(d,'g4-beg',*nb,book(tmp_path,'ken'));assert r['came']=='learned' and r['chosen_by']=='judge' and r['wish']['to']==['ken'] and read(d,NEW)=='22'     # a third settles it
    assert W.trust_record(W.load_soul(d),'liar')<.5<W.trust_record(W.load_soul(d),'ken')                                   # though it was right about what cannot be told

@posix
def test_a_reader_of_what_cannot_be_told_is_not_adopted(tmp_path):
    u=growth.Unread(tmp_path);u.keep(VAGUE,'k','missing','X',None);u.keep(P,'k2','story','X',None)
    src='def read(text):\n    if "apples" not in text and "kites" not in text:\n        return None\n    return {"schema":"tukuyo.g4.fpl/1","lang":"en","text":text,"quantities":[{"name":"n0","unit":"","integer":True,"signed":False,"about":""},{"name":"answer","unit":"","integer":True,"signed":False,"about":""}],"facts":[{"eq":"n0 = 3","span":"3"},{"eq":"answer = n0","span":text}],"ask":"answer","answer_unit":"","unused":[]}\n'
    o=u.load();e=next(x for x in o['entries'].values() if x['text']==VAGUE);e['wish']={'turns':[],'said':{},'came':'cannot_be_told'};u._save(o)
    assert S._not_to_be_told(tmp_path)=={VAGUE}
    trial={'base':[{'answer':None}]*3,'with':[{'answer':'3'}]*2+[{'answer':'2'}]}
    got=iter([{'answers':trial['base']},{'answers':trial['with']}])
    real=S._solve_in_sandbox;S._solve_in_sandbox=lambda *a:next(got)
    try:r=S.propose(tmp_path,src,'x',tests=[{'text':'1+1','gold':'2'}])
    finally:S._solve_in_sandbox=real
    assert r['decision']=='refused' and 'READS_WHAT_CANNOT_BE_TOLD:1' in r['reasons'] and r['measure']['own_read_now']==1

@posix
@pytest.mark.parametrize('point,done',[('wish:after_reply',False),('wish:after_learning',False),('wish:after_experience',False),('lineage:before_prepare',False),('lineage:after_prepare',True)])
def test_an_ask_cut_off_happened_or_did_not(born,tmp_path,point,done):
    from test_v1022_9_12_r26_stopped_halfway import cli as cut
    d=copyof(born,tmp_path);nb=[book(tmp_path,'mari'),book(tmp_path,'ken')]
    while cli(d,'g4-wish','--teachers','mari,ken')['wish']['text']!=P:cli(d,'g4-beg',*nb)
    n0=len(events(d));assert cut(d,'g4-beg',*nb,TUKUYO_CRASH_POINT=point)['rc']==-9;cli(d,'status');assert (len(events(d))-n0==3)==done and (len(events(d))==n0)!=done and (read(d,NEW)=='22')==done
    if not done:cli(d,'g4-beg',*nb)
    assert len(events(d))==n0+3 and read(d,NEW)=='22' and record(d)[P]['wish']['came']=='learned' and len(record(d)[P]['wish']['turns'])==1 and cli(d,'whole-audit')['ok']

def test_the_measuring_tool_and_the_life_tool_know_it():
    import wish_study as T,realtime_life
    assert all(f'part_{k}' in dir(T) for k in ('N1','N2','N3','N4','N5','N7','N8','N9','alone')) and T.part_N9(None)['ok']
    a,x=T.lie('q',{'text':P,'answer':'12'},ex(KITES));assert a!='12' and all(i['answer']!=j['answer'] for i,j in zip(x,ex(KITES)))
    assert '--beg-every' in Path(realtime_life.__file__).read_text(encoding='utf-8')
