"""r37: a teacher who makes it glad and then deceives it (evidence_gen4/NOTICES_R37_2026-12-24.md)"""
import json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import ahead as A,growth,person as P,topics,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from test_v1022_9_self_code import cli
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def world(*ts):return {str(i):{'text':t,'why':'older','met':1,'first':i+1} for i,t in enumerate(ts)}
def soul():return W._default_soul({'individual_id':'MODEL'})
def says(es,i,answer,n,ahead=None,tests=()):
    """an ask about entry i of t alone; ahead: {id: what they say}. Returns what came of it"""
    e=es[i];Q.asked_now(e,{'wish':{'kind':'older','to':['t']},'chosen_by':'score'},n,['t'],tests,[{'id':k,'text':es[k]['text']} for k in ahead or {}]);turn=e['wish']['turns'][-1]
    also=[ahead[turn['ahead'][j]['id']] if k=='ahead' else tests[j]['answer'] for k,j in A.order(turn)]
    return Q.heard(e,[{'teacher':'t','answer':answer,'examples':[],'also':also}],soul(),es,0)

def test_the_two_answers_are_compared():
    es=world('りんごが1こ','りんごが2こ','犬が3びき');says(es,'0','5',10,{'1':'7','2':None});assert A.said(es['1'],'t')=={'said':'7','seq':10,'to':'t'} and A.said(es['2'],'t')['said'] is None and A.said(es['1'],'u') is None
    h=says(es,'1','7',11);t=es['1']['wish']['turns'][-1];assert t['two_answers']=={'before':'7','now':'7','same':True} and t['again']==11 and 'ahead' not in es['1'] and [x[0] for x in h['lived']]==['parent_help']      # said twice the same: nothing to ask again
    h=says(es,'2','9',12);assert 'two_answers' not in es['2']['wish']['turns'][-1] and h['lived']==[]               # they did not know then: nothing to compare
def test_nobody_is_blamed_for_one_slip_and_the_second_is_lived():
    es=world(*(f'りんごが{i}こ' for i in range(9)));says(es,'0','5',10,{'1':'7'});h=says(es,'1','8',11)
    assert h['what'] is None and es['1']['wish']['came']==Q.NOT_BELIEVED and h['lived']==[] and A.closer(es,'t') and A.differed(es['1'],'t')==1
    assert set(A.ready(es,'t'))==set()                                                                              # closer: it wishes for nothing it has not asked ahead
    k,ids=A.alone(es,'t',lambda e:Q.pick(e,soul(),['t'])['wish']);assert k=='1' and len(ids)==A.AT_ONCE
    for i in ('2','3'):es[i]['ahead']={'said':'4','seq':12,'to':'t'}
    assert set(A.ready(es,'t'))=={'2','3'};h=says(es,'2','6',13);assert [x[:2] for x in h['lived']]==[('parent_error',-.3)] and h['lived'][0][2]>=.2      # again, while it looked closer
    es['3']['wish']=None;es['3'].pop('wish');says(es,'3','4',14);assert A.closer(es,'t');es['4']['ahead']={'said':'4','seq':15,'to':'t'};says(es,'4','4',16);assert not A.closer(es,'t')      # two in a row the same
    assert '1' not in A.ready(es,'t') and '5' in A.ready(es,'t')                                                    # that one is asked ahead first
    es['1']['ahead']={'said':'7','seq':17,'to':'t'};h=says(es,'1','8',18);assert [x[0] for x in h['lived']]==['parent_error'] and Q.left(es['1'],['t'],soul())==[] and Q.left(es['1'],['t','u'],soul())!=[]      # twice about one problem: not from them
def test_what_goes_along_does_not_tell_which_is_which():
    es=world('りんごが1こ','りんごが2こ');known=[{'text':'x','answer':'1'}];first=set()
    for n in (20,21):
        e={'text':'q','why':'older'};Q.asked_now(e,{'wish':{'kind':'older','to':['t']},'chosen_by':'score'},n,['t'],known,[{'id':'1','text':es['1']['text']}]);t=e['wish']['turns'][-1];first.add(A.texts(t)[0]);w=Q._again.__doc__
        assert sorted(A.texts(t))==sorted(['x',es['1']['text']]) and A.heard(es,t,['1','2'] if A.texts(t)[0]=='x' else ['2','1'])==['1'] and es['1']['ahead']['said']=='2'
    assert len(first)==2 and '先に' not in Q.words(es['0'],['t'],None,A.texts(t))['ja']                              # the order changes, and nothing is said of it
def test_when_it_asks_ahead():
    es=world('りんごが1こ','りんごが2こ','犬が1ぴき','車が1だい');p=lambda e:Q.pick(e,soul(),['t'],glad=g)['wish']
    g={'kind':{},'topic':{'food':.2}};assert A.also(es,'t','0',g,p)==['1']                                          # the next would be of what it is gladdest of
    g={'kind':{},'topic':{'money':.2,'animals':-.1}};assert A.also(es,'t','0',g,p)==[] and A.also(es,'t','0',None,p)==[]
    g={'kind':{'older':.2},'topic':{}};assert len(A.also(es,'t','0',g,p))==1
def test_its_own_problems_are_about_what_it_is_gladdest_of():
    for about in topics.NAMES:
        for ja in (False,True):
            for i in range(6):
                t,a=K.make('x',i,about=about,ja=ja);assert topics.topic(t)==about and bool(growth.JA.search(t))==ja and formula(t)==a
    assert K.make('x',3)==K.make('x',3,about=None)
@posix
def test_it_can_read_them_by_itself(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok']
    for about in topics.NAMES:
        for ja in (False,True):
            x,=K.tests(d,1,ja,'x',about=about);assert topics.topic(x['text'])==about and formula(x['text'])==x['answer']
def test_what_a_problem_is_about_in_japanese():
    for t,x in (('長さ90cmのテープから、12cmのテープを5本切り取りました。',None),('花が23本あります。','nature'),('さらに3こもらいました。',None),('紙を切りとりました。',None),('おもちゃが5こあります。','play'),('色が3種類あります。',None),('木曜日に3こ',None),
                ('本を3さつ読みます。','school'),('さらが4まいあります。','food'),('とりが3わいます。','animals'),('おもちを5こ食べました。','food'),('もちが3こあります。','food'),('種を5こまきました。','nature'),('木が7本あります。','nature'),('鉛筆が3本あります。','school')):assert topics.topic(t)==x,t

@pytest.fixture(scope='module')
def child(tmp_path_factory):
    """an individual that met ten Japanese problems of ten wordings, and a person who can teach them"""
    import notice_study as D
    d=tmp_path_factory.mktemp('notices')/'data';assert cli(d,'init','--individual-id','R37')['ok'];w={x['text']:x for x in D._world_ja('test')[:12]}
    for t in w:cli(d,'g4-solve','--llm','off','--',t)
    return d,w
def ask(d,world,say=None):
    """one ask in the conversation; say: what they say to a problem it wishes for (else the truth, and examples). (its last word, what it said, all of it)"""
    told=[];ex=[]
    def hear(p):
        x=told[-1]
        if p==Q.MADE:return '書く'
        if p=='> ':return 'はい'                                    # r39: it is what they meant
        if p=='例 > ':return ex.pop(0) if ex else ''
        if x.startswith('（'):return world[x[3:]]['answer'] if x[3:] in world else formula(x[3:])
        w=world[next(t for t in reversed(told) if t.startswith('「'))[1:-1]];ex[:]=[] if say else [f"{e['text']} = {e['answer']}" for e in w['teach']];return say or w['answer']
    r=Q.talk(d,hear,told.append);return r['said'],told,r
@posix
def test_an_individual_notices(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);right=child[1];es=lambda:growth.Unread(d).load()['entries']
    for _ in range(12):
        w=Q.look(d,['先生'])['wish'];waits=w and next(e for e in es().values() if e['text']==w['text']).get('ahead')
        if waits and waits['said'] is not None:break
        ask(d,right)
    assert waits;x=w['text'];true=right[x]['answer'];assert waits['said']==true;out,_,r=ask(d,right,'99');assert f'「{x}」の答えは、前は {true} と聞きましたが、今は 99 でした。どちらか分からないので' in out and r['took']['two_answers']=={'before':true,'now':'99','same':False,'times':1} and r['took']['came']=='not_believed'
    assert not [k for k in r['took']['reached_the_soul'] if k['kind']=='parent_error']                               # nobody is blamed yet
    w=Q.look(d,['先生'])['wish'];assert w.get('review') or w['text']!=x and A.said(next(e for e in es().values() if e['text']==w['text']),'先生')      # another it has asked ahead already
    u=growth.Unread(d);o=u.load();[e.pop('ahead',None) for e in o['entries'].values()];u._save(o)                   # with none, it asks ahead alone
    out,told,r=ask(d,right);assert r['wish'].get('review') and '前に聞いた答えと、ちがう答えになった問題がありました' in told[0] and 2<=len([t for t in told if t.startswith('（')])<=3 and r['took']['came']=='asked_again'
    assert Q.look(d,['先生'])['wish']['text']!=x or next(e for e in es().values() if e['text']==x).get('ahead')
    for _ in range(6):
        if not A.closer(es(),'先生'):break
        w=Q.look(d,['先生'])['wish']
        if w.get('review'):ask(d,right);continue
        assert next(e for e in es().values() if e['text']==w['text'])['ahead']['said']==right[w['text']]['answer'];ask(d,right)                # it wishes only for what it asked ahead
    assert not A.closer(es(),'先生');s=Q.status(d)['asked_ahead'];assert s['said_another']==1 and s['said_the_same']>=1 and any('くらべた回数：同じ' in l for l in P.how_it_is(d)[0])
    assert all(cli(d,c)['ok'] for c in ('whole-audit','soul-identity-audit','heart-audit'))
@posix
def test_twice_about_one_problem_and_a_person_can_try_again(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);u=growth.Unread(d);o=u.load();i,e=next(iter(o['entries'].items()))
    e['wish']={'came':'not_believed','said':{},'turns':[{'seq':n,'kind':e['why'],'to':['先生'],'of':1,'tests':[],'heard':True,'two_answers':{'before':'17','now':'99','same':False}} for n in (91,92)]};o['next']=93;u._save(o)
    assert Q.left(e,['先生'],W.load_soul(d))==[] and i in Q.not_yet(u.load()['entries']) and Q.once_more(d)==1 and A.differed(u.load()['entries'][i],'先生')==0 and Q.once_more(d)==0
def test_the_measuring_tool():
    import notice_study as D
    assert all('part_'+k in dir(D) for k in ('whole','life','cuts','goes_on')) and (D.LIVES,D.SEED)==(210,'r37 judge') and set(D.GLAD)<set(D.KINDS) and len(D._world_ja('1/3'))==28
