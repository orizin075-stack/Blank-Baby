"""r41: what it was glad to have learned, and was not so (evidence_gen4/LOOKING_AGAIN_R41_2026-12-26.md)"""
import copy,json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import api,growth,looking_again as LA,person as P,voice,wish as Q
from tukuyo_g4.topics import likes
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
import looking_study as Z
from test_v1022_9_self_code import cli,LIBRARY,CAND
from test_v1022_9_26_r40_doubting import WORLD,teaches,DB,SE,Z as D

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
LESSON=lambda n,about,rel='a',topic='food':('learning',0.5,1.0,f'g4:asked/{topic}@older',rel,8,[about] if about else None)
def journal(*rows):
    """a journal as the soul writes it: [(kind, valence, importance, theme, relation, law, about or None, again or None)]"""
    s=W._default_soul({'individual_id':'MODEL'});ev=[];prev=W.ZERO
    for r in rows:
        kind,v,i,th,rel,law,about,again=(*r,None,None)[:8]
        e={'seq':len(ev)+1,'individual_id':'MODEL','kind':kind,'valence':v,'importance':i,'theme':th,'relation':rel,'law':law,'origin':'checked','prev_sha256':prev,**({'about':about} if about else {}),**({'again':[[n,ev[n-1]['event_sha256']] for n in again]} if again else {})}
        s=W._replay_experience(copy.deepcopy(s),e,ev);e['soul_sha256']=W.sha_obj(s);e['event_sha256']=W.sha_obj(e);prev=e['event_sha256'];ev.append(e)
    return ev,s
AGAIN=lambda *ns:(*LA.LESSON,9,None,list(ns))
HELP=('parent_help',0.4,0.2,'g4:asked@known','a',8)

def test_the_soul_is_what_it_would_be():
    rows=[LESSON(1,'p'),HELP,LESSON(2,'q'),HELP];ev,s=journal(*rows,AGAIN(1));nothing=('learning',0.0,1.0,*LESSON(1,'p')[3:6]);_,twin=journal(nothing,*rows[1:],(*LA.LESSON,8));assert s==twin and s['update_seq']==5      # it happened, and taught it nothing
    _,glad=journal(*rows);assert likes(glad)['food']>likes(s)['food']>0 and W.temper(glad)['novelty']>W.temper(s)['novelty']>.5 and glad['attachments']['a']>s['attachments']['a'] and s['trust']==glad['trust']      # the trust is of what they answered, not of this
    ev,s=journal(*rows,AGAIN(1),HELP,AGAIN(3));_,twin=journal(nothing,HELP,('learning',0.0,1.0,*rows[2][3:6]),HELP,(*LA.LESSON,8),HELP,(*LA.LESSON,8));assert s==twin and 'food' not in {k for k,v in likes(s).items() if v>0} and W.seen_otherwise(ev)=={1,3}
def test_a_gain_of_an_older_law():
    old=('learning',0.5,1.0,'g4:asked/food@older','a',4);_,s=journal(old,HELP,AGAIN(1));_,twin=journal(('learning',0.0,1.0,*old[3:5],6),HELP,(*LA.LESSON,8));assert s==twin
def test_what_cannot_be_looked_at_again():
    ev,s=journal(LESSON(1,'p'),HELP);e=lambda again,**k:{'kind':'looked_again','valence':-.2,'importance':.2,'theme':LA.THEME,'relation':'','law':9,'origin':'checked','again':again,**k};ok=[[1,ev[0]['event_sha256']]]
    W._replay_experience(copy.deepcopy(s),e(ok),ev)
    for bad in (e([]),e([[2,ev[1]['event_sha256']]]),e([[1,'0'*64]]),e(ok*2),e([[3,'0'*64]]),e(ok,law=8),e(ok,origin='told'),e([['1',ev[0]['event_sha256']]])):
        with pytest.raises(ValueError):W._replay_experience(copy.deepcopy(s),bad,ev)
    with pytest.raises(ValueError):W._replay_experience(copy.deepcopy(s),e(ok))                                      # without its history nobody can tell
    ev,s=journal(LESSON(1,'p'),AGAIN(1))
    with pytest.raises(ValueError):W._replay_experience(copy.deepcopy(s),e([[1,ev[0]['event_sha256']]]),ev)          # once
    with pytest.raises(ValueError):W._apply_experience_mutation(s,'learning',.5,.5,law=9)                            # no experience is lived under it but this one

def entry(came='learned',grown=True,turns=((1,'a'),)):
    return {'text':'x','why':'older','met':1,'first':1,**({'grown':{'seq':1}} if grown else {}),'wish':{'came':came,'said':{},'turns':[{'seq':n,'kind':'older','to':[t],'of':1} for n,t in turns]}}
def test_which_gains_are_not_so():
    ev,_=journal(LESSON(1,'p'),LESSON(2,'q'),HELP);n=lambda es:[e['seq'] for e in LA.not_so(ev,es)[0]]
    assert n({'p':entry(),'q':entry()})==[] and n({'p':entry(grown=False,came='doubted'),'q':entry()})==[1] and n({'q':entry()})==[]      # a problem it has let go of says nothing
    ev,_=journal(LESSON(1,'p'),LESSON(2,'q'),LESSON(3,'p','b'));assert [e['seq'] for e in LA.not_so(ev,{'p':entry(),'q':entry()})[0]]==[1]      # learned anew from somebody else: once, not twice
    ev,_=journal(('discovery',.4,.25,LA.GREW,'',8,['p','q']));assert LA.not_so(ev,{'p':entry(grown=False),'q':entry()})[0]==[] and len(LA.not_so(ev,{'p':entry(grown=False),'q':entry(grown=False)})[0])==1
    w=('learning',.5,.4,'g4:learned_reading','',8,['w:t']),('discovery',.4,.25,'g4:grew_alone','',8,['w:t']);ev,_=journal(*w);assert LA.not_so(ev,{},{'t':{}})==([],[]) and len(LA.not_so(ev,{},{'t':{'contested':True}})[0])==2 and LA.not_so(ev,{},{})[0]==[]
    ev,_=journal(*w,w[0]);assert [e['seq'] for e in LA.not_so(ev,{},{'t':{}})[0]]==[1]                                # taught again by its parents
def test_the_gains_of_before_r41():
    ev,_=journal(LESSON(1,None),HELP,LESSON(2,None),('learning',-.1,.1,'g4:asked/play@older','a',8));es={'p':entry(grown=False,came='doubted',turns=((3,'a'),)),'q':entry(turns=((5,'a'),)),'r':entry(grown=False,came='not_learned',turns=((7,'a'),))}
    assert LA.older(ev,es)=={1:['p'],3:['q']} and [e['seq'] for e in LA.not_so(ev,es)[0]]==[1] and LA.not_so(ev,es)[1]==[];del es['r'];gone,unclear=LA.not_so(ev,es);assert gone==[] and len(unclear)==2      # they do not fit one by one: left as they are

def test_why_it_is_as_it_is():
    rows=[HELP]*12+[('parent_error',-.3,.9,'g4:asked@odd','a',8)]*3+[LESSON(1,'p','b')]*5;ev,s=journal(*rows);why=LA.why_so(ev,'MODEL');w=why['wariness'];assert w['now']>w['at_birth']==.5 and w['because'][0]['kind']=='parent_error' and w['because'][0]['with']=='a' and w['because'][0]['times']==3
    without=LA.numbers(Z.own_refold(ev,(),{13,14,15})[0]);assert w['because'][0]['made']==pytest.approx(w['now']-without['wariness'],abs=2e-4) and why['likes:food']['because'][0]=={'kind':'learning','with':'b','times':5,'made':why['likes:food']['now']}
    l=LA.why_words(why,Q.called);assert any(x.startswith('うたがい深さ：') and 'aさんがまちがえたこと（3回）' in x for x in l) and any('bさんに教わって覚えたこと（5回）' in x for x in l) and LA.why_words(LA.why_so(ev[:1],'MODEL'))==[]
def test_why_it_believed_them():
    es={'p':entry(turns=((1,'a'),(4,'a')))};ts=es['p']['wish']['turns'];ts[0]['tests']=[{'right':False},{'right':True}];ts[1]['tests']=[{'right':True}];assert LA.why_believed(es,'a',4)==2 and LA.why_believed(es,'a',1)==1 and LA.why_believed(es,'b',4)==0

# ------------------------------------------------------------------ real individuals
@posix
def test_a_wrong_answer_is_no_growth(tmp_path):
    r=Z.part_reported(__import__('argparse').Namespace(work=tmp_path,trust=Path(os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'])));assert r['ok'],r
    assert r['looked_again']==[{'was':'grew','times':1,'about':[LIBRARY]}]
@posix
def test_no_answer_told_no_reader(tmp_path):
    d=tmp_path/'d';t=tmp_path/'t.json';assert cli(d,'init')['ok'];cli(d,'g4-solve','--llm','off','--',LIBRARY);t.write_text(json.dumps([{'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'}]))
    for f in ('wrong_reading_en.py','kinds_of_a_thing_en.py'):r=cli(d,'self-code-propose',CAND/f,'--name',f[:5],'--tests',t);assert r['decision']=='refused' and any(x.startswith('NOBODY_SAID_WHAT_IS_RIGHT') for x in r['reasons'])
    t.write_text(json.dumps([{'text':LIBRARY,'gold':'83'}]));assert cli(d,'self-code-propose',CAND/'kinds_of_a_thing_en.py','--name','right','--tests',t)['decision']=='adopted' and cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'].startswith('83')
    e=load_events(W.event_path(d))[-1];assert e['theme']==LA.GREW and e['about']==[growth.Unread.entry_id(LIBRARY)] and cli(d,'g4-self').get('looked_again') is None

@pytest.fixture(scope='module')
def lied_to(tmp_path_factory):
    d=tmp_path_factory.mktemp('looking')/'d';assert cli(d,'init','--individual-id','R41')['ok'];odds=[x for x in WORLD if SE.odd_lesson(x['text'],x['lie']['answer'],x['lie']['examples'])][:2];far=[x for x in WORLD if x not in odds and DB.far_fetched(D._weigh(x,False))][:4]
    for x in far+odds:cli(d,'g4-solve','--llm','off','--',x['text'])
    teaches(d,'sensei',lambda t:True);return d,far,odds
@posix
def test_the_gladness_of_lies_goes(lied_to,tmp_path):
    d,far,odds=lied_to;ev=load_events(W.event_path(d));z=Z._checks(Z.LS.One(Z.HERE,d,os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'],init=False));assert z['looked_again']>=2 and z['fits'] and z['soul_the_same'] and z['audits'],z
    s=W.load_soul(d);assert not any(v>.02 for v in likes(s).values()) and s['core_values']['curiosity']<.51 and not any(v>0 for q in __import__('tukuyo_g4.feeling',fromlist=['x']).glad_of(H.load(d)['episodic_meanings']).values() for v in q.values())
    out,about=P.how_it_is(d);assert any('見直した思い出' in l for l in out) and any('信じたのは、それまで確かめの答えが' in l for l in out) and about['looked_again'] and cli(d,'g4-self')['looked_again'][0]['of']=='sensei'
    e=tmp_path/'e';shutil.copytree(d,e);teaches(e,'mari',lambda t:False);z=Z._checks(Z.LS.One(Z.HERE,e,os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'],init=False));assert z['fits'] and z['soul_the_same'] and z['reads']>=5 and Z.T.reading(e,[x['text'] for x in far+odds])==[x['answer'] for x in far+odds] and load_events(W.event_path(e))[:len(ev)]==ev and any('mariさんに教わって覚えたこと' in l for l in P.how_it_is(e)[0])
@posix
def test_who_touches_the_memory_is_found_out(lied_to,tmp_path):
    p=tmp_path/'e'
    for i,f in enumerate((lambda h:h['episodic_meanings'][k(h)].pop('again'),lambda h:h['episodic_meanings'][k(h)]['took'].update(valence=.5),lambda h:next(m for m in h['episodic_meanings'] if 'again' not in m).update(again=3))):
        d=tmp_path/str(i);shutil.copytree(lied_to[0],d);k=lambda h:next(j for j,m in enumerate(h['episodic_meanings']) if 'again' in m);h=H.load(d);f(h);H.state_path(d).write_bytes(W.canon(h)+b'\n');assert 'HEART_MEMORY' in H.audit(d)['errors']
@posix
def test_the_soul_comes_back_from_its_journal(lied_to,tmp_path):
    d=tmp_path/'d';shutil.copytree(lied_to[0],d);s=W.load_soul(d);W.soul_path(d).write_text('{}');cli(d,'status');assert W.load_soul(d)==s and cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
def test_an_honest_life_is_as_before():
    a=type('A',(),{})();ps=WORLD[:10];w=(ps,ps,{x['id'] for x in ps},{x['id']:'older' for x in ps});x,y=(Z._life(a,w,'honest',3,Z.Child,k)[0] for k in (True,False));assert (x.soul,x.em,x.mem)==(y.soul,y.em,y.mem) and not W.seen_otherwise(x.ev) and x.ev

def test_it_speaks_japanese():
    said=lambda t:voice.explain(t,api.solve(t,llm='off',data=None),None)['said']
    x=said('1個80円のあめを3個買いました。代金は何円ですか。');assert '代金 = 80 × 3 = 240' in x and 'cost' not in x and '80 = 80' not in x and '= 80 × 3 = 80 × 3' not in x
    x=said('りんごが5こあります。3こもらいました。りんごは何こになりましたか。');assert 'いまの数 = はじめの数 + 3 = 5 + 3 = 8' in x and 'remaining' not in x and voice._ja_words('no_such_name_7')=='途中の数（7）' and voice._ja_words('start')=='はじめの数'
    x=said('Tom has 3 apples and 4 apples. How many apples does he have altogether?');assert 'total = first + second = 3 + 4 = 7 apples' in x
def test_an_old_part_is_not_enough(monkeypatch):
    import teach_me as T,types
    for v,ok in (('40.0.2',False),('41.0.0',True),('100.1',True),('x',False)):monkeypatch.setitem(sys.modules,'cryptography',types.SimpleNamespace(__version__=v));assert T._has_it()==ok
    assert f'cryptography>={T.NEEDS}' in (Path(__file__).resolve().parents[1]/'requirements.txt').read_text()
def test_the_measuring_tool():
    assert all('part_'+k in dir(Z) for k in ('gate','reported','whole','cause','without_a_soul','life','goes_on','cuts','words')) and (Z.SEED,Z.LIVES,Z.BORN)==('r41 judge 2',20,25) and len(Z.KINDS)==8 and len(Z.QUESTIONS)*len(Z.WAYS)==20
