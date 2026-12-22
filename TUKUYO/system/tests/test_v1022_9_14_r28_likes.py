"""r28: what a soul has lived shows in what it wants to learn (tukuyo_g4/topics.py, wish.py; evidence_gen4/SOUL_LIKES_R28_2026-12-22.md)"""
import copy,json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import topics as P,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022 import lesson_outcome as O
from test_v1022_9_self_code import cli
from test_v1022_9_10_r25_taught_forms import KITES,SARA,ex

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox');TS=['mari','ken','sora']
def soul(likes=(),**t):
    s=W._default_soul({'individual_id':'MODEL'})
    for k,w in dict(likes).items():s['themes'][f'g4:asked/{k}']={'weight':w,'encounters':1}
    if t:s['temper']={'wariness':.5,'novelty':.5,'autonomy':.5,**t}
    return s
def world(**k):
    es={};n=0
    for t,word in (('money','dollars'),('animals','dogs'),('home','rooms')):
        for _ in range(k.get(t,0)):n+=1;es[f'{t}{n}']={'text':f'{n} {word}','why':'story','met':1,'first':n}
    return es
def life(s,es,steps):
    """what it asks about when every ask teaches it nothing and leaves its soul as it is"""
    out=[];n=1000
    for _ in range(steps):
        p=Q.pick(es,s,TS);e=es[p['wish']['id']];Q.asked_now(e,p,n,TS);n+=1;e['wish']['came']='not_learned';out.append(p['wish']['about'])
    return out

@pytest.mark.parametrize('text,about',[
    ('Tom had 9 dollars and spent 4 dollars.','money'),('It costs $3.','money'),('There are 3 cats and 2 dogs in a box.','animals'),('さらが4まいあります。りんごを3こずつのせます。','food'),
    ('1さつ120円のノートを3さつ買いました。','money'),('Ann read 12 pages of her book.','school'),('The train went 30 miles.','travel'),('Seven and three are added.',None),('',None)])
def test_what_a_problem_is_about(text,about):assert P.topic(text)==about

def test_what_a_lesson_is_about():
    assert P.of_lesson(['3 cats','2 dogs','x','y'])=='animals' and P.of_lesson(['3 cats','x','y']) is None and P.of_lesson([]) is None
    assert P.theme('a','money')=='a/money' and P.theme('a',None)=='a'==P.theme('a','other')
    c=O.outcome([{'expected_answer':'1'}],[None],['1']);assert O.experiences(c,'t','home')[0][3]=='teacher-dialogue/home' and O.experiences(c,'t')[0][3]=='teacher-dialogue'

def test_a_like_is_what_was_lived_about_a_topic():
    s=soul();assert P.likes(s)=={}
    s['themes'].update({'g4:asked/money':{'weight':.5},'teacher-dialogue/money':{'weight':.25},'g4:asked/home':{'weight':-.1},'g4:asked':{'weight':2.},'x/unknown':{'weight':1.},'/money':{'weight':1.}})
    assert P.likes(s)=={'money':.75,'home':-.1}
    a=soul();ex_=lambda t:('learning',.5,1.,f'g4:asked/{t}@story','mari')
    for _ in range(8):a=W._apply_experience_mutation(a,*ex_('money'),law=6)
    up=P.likes(a)['money'];assert .5<up<2
    for _ in range(200):a=W._apply_experience_mutation(a,*ex_('home'),law=6)
    assert P.likes(a)['money']<.7*up and list(P.likes(a))==['home','money']                                             # it fades when it lives other things

def test_it_asks_about_what_it_likes_and_goes_on_hearing_of_the_rest():
    fond=life(soul({'money':1.}),world(money=20,animals=20,home=20),30);same=life(soul(),world(money=20,animals=20,home=20),30)
    assert fond.count('money')>1.5*same.count('money') and min(fond.count(t) for t in ('animals','home'))>=3
    keen=life(soul({'money':1.},novelty=.9),world(money=20,animals=20,home=20),30);keeps=life(soul({'money':1.},novelty=.2),world(money=20,animals=20,home=20),30)
    assert keen.count('money')<fond.count('money')<keeps.count('money')                                                    # the same like, another temper
    assert life(soul({'money':-1.5}),world(money=20,animals=20,home=20),30).count('money')>=3                              # what it dislikes is not left out
    gaps=[i for i,t in enumerate(keeps) if t!='money'];assert keeps.count('animals')>=2 and keeps.count('home')>=2 and gaps[0]<=2*3
def test_a_topic_that_waited_goes_first():
    es=world(money=20,animals=3);s=soul({'money':2.},novelty=.1);seen=[]
    for n in range(6):p=Q.pick(es,s,TS);seen.append((p['wish']['about'],p['chosen_by']));Q.asked_now(es[p['wish']['id']],p,1000+n,TS);es[p['wish']['id']]['wish']['came']='not_learned'
    assert ('animals','topic_waited') in seen[:5] and seen[0]==('money','score')
def test_problems_nobody_was_asked_about_go_before_the_ones_it_likes():
    es=world(money=1,animals=1);es['money1']['wish']={'turns':[{'seq':5,'kind':'story','to':['mari','ken'],'of':3}],'said':{'mari':{'answer':'1'},'ken':{'answer':'1'}},'came':'no_examples'}
    assert Q.pick(es,soul({'money':2.}),TS)['wish']['about']=='animals'
def test_it_says_that_it_likes_it():
    es=world(money=2,animals=2);w=Q.pick(es,soul({'money':1.}),TS)['wish'];assert w['about']=='money' and 'お金の話が好きなので' in w['words']['ja'] and 'I like problems about money' in w['words']['en']
    assert '好きなので' not in Q.pick(es,soul(),TS)['wish']['words']['ja'] and '好きなので' not in Q.pick(es,soul({'money':-.5}),TS)['wish']['words']['ja']
def test_a_disagreement_is_no_reason_to_like_a_topic():
    e={'text':'5 dollars','why':'story','met':1,'first':1};Q.asked_now(e,{'wish':{'kind':'story','to':['mari','ken']},'chosen_by':'score'},2,TS)
    h=Q.heard(e,[{'teacher':'mari','answer':1},{'teacher':'ken','answer':2}],soul());assert [x[3] for x in Q.felt(h,'story','mari',e['wish']['came'])]==['g4:asked@story']

@posix
def test_an_individual_grows_a_liking(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];nb=[]
    # play: kites (also in 'play'); a lesson about food in Japanese
    for t in ('mari','ken'):
        f=tmp_path/f'{t}.json';f.write_text(json.dumps({'schema':Q.NOTEBOOK,'teacher':t,'pages':[{'text':KITES[0][0],'answer':KITES[0][1],'examples':ex(KITES[1:])+[{'text':'Zoe had 31 kites. Yesterday Zoe tore 9 kites at the park. How many kites can Zoe fly?','answer':'22'}]}]}));nb.append(str(f))
    cli(d,'g4-solve','--llm','off','--',KITES[0][0]);r=cli(d,'g4-beg',*nb);assert r['came']=='learned' and r['wish']['about']=='play'
    ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines()];assert {e['theme'] for e in ev}=={'g4:asked/play@'+r['wish']['kind']}
    likes=cli(d,'g4-self')['likes'];assert [(x['topic'],x['ja']) for x in likes]==[('play','遊び')] and likes[0]['how_much']>0
    assert any('asked its teachers' in x for x in cli(d,'g4-self')['life_story']['told'])
    les=tmp_path/'l.json';les.write_text(json.dumps({'teacher':'t','examples':[{'question':q,'expected_answer':a} for q,a in SARA]},ensure_ascii=False),encoding='utf-8')
    assert cli(d,'dialogue-learn',str(les))['ok'];ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines()];assert ev[-1]['theme']=='teacher-dialogue/food'
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']

def test_the_measuring_tool():
    import likes_study as L
    s=soul({'money':1.});s['themes']['g4:asked']={'weight':.3};assert P.likes(L.without_likes(s))=={} and 'g4:asked' in L.without_likes(s)['themes'] and P.likes(s)=={'money':1.}
    with L.RuleOfR27():a=life(soul({'money':2.}),world(money=5,animals=5),6)
    assert a==['money']*5+['animals'] and set(L.CHILDREN)<=set(P.NAMES)                                                    # the rule of r27: the oldest first, whatever it is about
