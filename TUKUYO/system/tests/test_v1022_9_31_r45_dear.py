"""r45: what has become dear to it that nobody gave it, and a lesson with one example put another way (evidence_gen4/DEAR_R45_2026-12-27.md)"""
import copy,json,re,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import dear as D,doubting,minding as M,own,playing as G,promises as P,taught as TT,telling as T,village as V
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
import dear_study as Z,story_study as S
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,BORN

met=lambda here,*other:{'here':list(here),'else':[list(o) for o in other]}
def days(*xs):
    """a soul that has had these days: [(how it felt, what was there, what else there was)]"""
    s=BORN()
    for v,h,*o in xs:s=W._was_there(s,v,met(h,*o))
    return s
def live(seed=7,n=150,**k):x=P.go(stay(seed,**k),n);return x,Z.journal(x),{x.name:{'seed':seed,'stays':[{'from':0,'lived':len(x.lived),'days':x.steps}],'w':x.w}}
# ------------------------------------------------------------------ soul law 11
def test_what_good_days_had_becomes_dear():
    s=days(*[(.4 if n%4==0 else 0.,['a','x'] if n%4==0 else ['b','x'],['b','x'] if n%4==0 else ['a','x']) for n in range(200)]);d=W.dear(s);assert d['a']>.03>-.03>d['b'] and d.get('x',0)==0 and d['a×x']==d['a']
    assert W.dear(BORN())=={} and all(abs(v)<1 for v in d.values()) and {k:v for k,v in s.items() if k not in ('dear','update_seq')}=={k:v for k,v in BORN().items() if k!='update_seq'}      # nothing else in it moves
def test_one_good_day_is_not_much_and_what_turns_bad_is_dear_no_more():
    one=days(*[(0.,['b'],['a'])]*20,(.5,['a'],['b']));many=days(*[(.5,['a'],['b']) if n%5==0 else (0.,['b'],['a']) for n in range(200)]);assert 0<W.dear(one)['a']<W.dear(many)['a'];s=many
    for n in range(400):s=W._was_there(s,-.5 if n%5==0 else 0.,met(['a'],['b']) if n%5==0 else met(['b'],['a']))
    assert W.dear(s)['a']<-.03 and W.dear(s)['a']<W.dear(s)['b']
def test_the_first_days_do_not_count_more():
    s=days(*[(.3,[f'a{n}'],['b']) for n in range(30)]);d=W.dear(s);assert d['a0']<.02 and s['dear']['met']==30 and .2<s['dear']['usual']<=.3 and abs(d['a20'])<.005
def test_law_11_only_with_what_was_there(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];before=W.load_soul(d);m=met(['a'],['b'])
    for k in ({'law':11},{'law':8,'met':m},{'law':10,'met':m},{'law':11,'met':{'here':['a']}},{'law':11,'met':met([],['b'])},{'law':11,'met':met(['a×b'],['b'])},{'law':11,'met':met(['a','a'],['b'])},{'law':11,'met':m,'weighed':{'word':1.}}):
        with pytest.raises(ValueError):H.process_experience(d,'met',.2,.1,'g4:village/met','',origin='simulated',**k)
    assert W.load_soul(d)==before;H.process_experience(d,'met',.2,.1,'g4:village/met','',origin='simulated',law=11,met=m);from tukuyo_common.journal import load_events
    e=load_events(W.event_path(d))[-1];assert e['law']==11 and e['met']==m and W.refold(e['individual_id'],[e],set())==W.load_soul(d)
# ------------------------------------------------------------------ in the village
def test_what_lies_about():
    for s in range(50):
        a,b=V.lies_about(s);assert len(a)==4 and len(b)==5 and set(a)<=set(V.PLACES) and set(b)<=set(V.THINGS) and all(x in a and y in b and z==V.around(s,t,'rest',1)[2] for t in range(20) for x,y,z in [V.around(s,t,'rest',0)])
    assert len({V.lies_about(s) for s in range(50)})>30
def test_its_day_says_where_it_was():
    x,ev,_=live();ms=[e for e in ev if e.get('met')];assert len(ms)==150 and [e['met']['here'] for e in ms]==[r['at'] for r in x.steps] and all(r['at'][0]==P.DOING[r['did']] for r in x.steps) and all(len(e['met']['else'])>=2 for e in ms)
    assert [e['valence'] for e in ms]==[max(-1,min(1,r['felt'])) for r in x.steps]
def test_on_a_day_of_its_own_it_goes_where_it_likes_best():
    a=V.around(5,0,'rest',2);s=stay(folk=Days({}));s.soul=days(*[(.5,[a[0]],['x']) if n%3==0 else (0.,['x'],[a[0]]) for n in range(200)]);s.began=s.soul['update_seq'];r=s.live();assert r['at'][1]==a[0] and r['did']=='rest' and (r['liked']>0 or len({V.around(5,0,'rest',n)[0] for n in range(3)})==1)
    b=stay(folk=Days({}));assert b.live()['at'][1:]==[*V.around(5,0,'rest',0)] and 'liked' not in b.steps[0]                 # to a newborn all are the same
def test_what_is_dear_to_it_counts_against_a_promise():
    f=Days({0:ask(1,1,1)});b=P.go(stay(folk=f),2);assert b.steps[1]['did']=='keep'
    s=stay(folk=f);s.live();s.soul['dear']={'usual':0.,'met':9,'near':{},'sum':{'ひとり':60.},'days':{'ひとり':10.}};r=s.live();assert r['did']=='rest' and 'liked' in r['why'] and r['broke'] and '大切なものが、そこにあったから' in ''.join(G._done(s,r))
    assert 'liked' not in json.dumps([e for e in s.lived if e[5]],ensure_ascii=False)                                         # the four values are weighed without it
def test_without_it_a_life_is_as_it_was():
    x=P.go(stay(7,met=False),80);assert 'dear' not in x.soul and not any(e[6] for e in x.lived) and not any('at' in r for r in x.steps)
def test_names_do_not_matter():
    names={k:f'n{n}' for n,k in enumerate((*V.PLACES,*V.THINGS,*V.SKIES))}
    class R(P.Stay):
        def _there(s,*z):return [names.get(k,k) for k in super()._there(*z)]
    a,_,_=live(9);n,e=P.place(9);b=P.go(R(n,e,BORN(),H.AT_FIRST),150);assert [r['did'] for r in a.steps]==[r['did'] for r in b.steps] and a.soul['core_values']==b.soul['core_values'] and [[names.get(t,t) for t in r['at']] for r in a.steps]==[r['at'] for r in b.steps]
# ------------------------------------------------------------------ what it says of it
def some():
    """a life in which something became dear"""
    for s in range(7,40):
        x,ev,vs=live(s);d=D.dearest(ev,x.soul)
        if d:return x,ev,vs,d
def test_the_days_it_names_made_it_so():
    x,ev,vs,d=some()
    for what,v,n,why in d:
        assert v>=D.LEAST and n==len(D.days_with(ev,what))>=D.OFTEN and set(why)<=set(D.days_with(ev,what)) and abs(Z.reckon(ev,what)-v)<2e-3 and D.without(ev,'MODEL',what,why)<v and D.without(ev,'MODEL',what,D.days_with(ev,what))<v
    ks=[k for w,*_ in d for k in w.split('×')];assert len(ks)==len(set(ks)) and D.dearest(ev[:3],BORN())==[]
def test_it_tells_it_and_that_it_cannot_know_why():
    x,ev,vs,d=some();s=T.story(ev,'MODEL',vs);assert s['dear']==d;ls=T._say(s,ev,{},{},vs);i=ls.index('【いつのまにか、大切になったもの】');assert ls[i+1].startswith('　'+D.called(d[0][0],T._name)) and '日目（' in ls[i+1] and any(l.startswith('　　→ ') for l in ls) and not re.search('×|None|g4:',''.join(ls))
    before={**s,'at':s['at']-1,'dear':[['池×猫',.1,3,[]],d[0]]};l2=T._say(s,ev,{},{},vs,before);assert any('「池と、猫」は、いまは' in l for l in l2) and any('いまも、大切です' in l for l in l2)
    assert 'dear' not in T.story([e for e in ev if not e.get('met')],'MODEL')                                                 # one that has met nothing has nothing to say of it
def test_the_village_it_names_is_the_one_it_was():
    x,ev,vs,_=some();n=len(ev);m,e=P.place(1);y=P.go(P.Stay(m,e,copy.deepcopy(x.soul),x.heart,remembers=x.remembers),150);ev2=ev+[{**q,'seq':n+q['seq']} for q in Z.journal(y)]
    two=dict(sorted({**vs,m:{'seed':1,'stays':[{'from':n,'lived':len(y.lived),'days':y.steps}],'w':y.w}}.items()));assert next(iter(two))==m and T._in_order(two)==[x.name,m]      # kept by name, the second comes first
    assert T._that_day(next(e['seq'] for e in ev2 if e.get('met')),ev2,two).startswith('はじめの村の、1日目') and T._that_day([e['seq'] for e in ev2 if e.get('met')][-1],ev2,two).startswith('2つめの村の、150日目')
    s=T.story(ev2,'MODEL',two);ls=T._say(s,ev2,{},{},two);assert all(Z.named(ls,d,ev2,(x,y),n) for d in s['dear'])
def test_words():
    n=lambda k:k+'さん';assert D.called('アキ×猫',n)=='アキさんと、猫' and D.called('手伝い×雨',n)=='だれかを手伝うことと、雨の日' and D.called('池')=='池' and set(D.SAW)==set(V.THINGS) and set(D.SKIES)==set(V.SKIES) and set(D.DOINGS)==set(P.DOING.values())
# ------------------------------------------------------------------ kept in the individual
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r45')/'d';assert cli(d,'init')['ok'];r=cli(d,'g4-village','--seed',7,'--days',150);assert r['ok'] and 'dear' in r;assert cli(d,'g4-story','--tell','先生')['ok'];return d
def twin(child,tmp_path):d=tmp_path/'t';shutil.copytree(child,d);return d
def test_it_is_kept_and_lived_again(child):
    n,e=P.place(7);x=P.go(P.Stay(n,e,BORN(),H.AT_FIRST,knows=__import__('tukuyo_g4.causes',fromlist=['Knows']).Knows()),150);z=P.Store(child).load()['entries']['village#7']['stays'][0];assert z['met'] is True and z['days']==json.loads(json.dumps(x.steps)) and W.load_soul(child)['dear']==x.soul['dear']
    for c in ('whole-audit','heart-audit','g4-promises','g4-story'):assert cli(child,c)['ok'],c
    assert own.not_its_own(child)==[] and P.audit(child)==[]
def test_what_is_changed_is_seen(child,tmp_path):
    d=twin(child,tmp_path);st=P.Store(d);o=st.load();o['entries']['village#7']['stays'][0]['days'][5]['at'][1]='海';st.save(o);assert P.audit(d)
def test_the_screen_says_what_is_dear(child):
    ls,_=G.told_of(child);p=P.status(child);assert any('いつのまにか、大切になったもの' in l for l in ls)==bool(p['dear']) and all(set(x)=={'what','how_dear','days','good_days','because_of','found'} for x in p['dear'])
# ------------------------------------------------------------------ a lesson with one example put another way
R=lambda a,b,c,d,n:{'text':f'部屋が{a}あります。1つの部屋に{b}を{c}こずつおくには、{d}こたりません。{b}は何こありますか。','answer':str(n*c-d)}
ROOMS=[R('9つ','いす',3,2,9),R('7つ','つくえ',4,3,7),R('6つ','いす',8,5,6),R('12','時計',2,7,12)]
def test_it_learns_from_the_others():
    with pytest.raises(TT.Refused):TT.induce(ROOMS)
    assert TT.fitting(ROOMS)==ROOMS[:3] and TT.why_not(ROOMS) is None and doubting.weigh(ROOMS[0]['text'],ROOMS)==doubting.weigh(ROOMS[0]['text'],ROOMS[:3])
def test_never_from_answers_that_do_not_fit_and_never_without_enough():
    bad=lambda i:[{**e,'answer':str(int(e['answer'])+1)} if k==i else e for k,e in enumerate(ROOMS)]
    for i in range(4):assert TT.fitting(bad(i))==bad(i) and TT.why_not(bad(i)) is not None
    assert TT.fitting(ROOMS[1:])==ROOMS[1:] and TT.fitting([ROOMS[3],*ROOMS[:3]])==[ROOMS[3],*ROOMS[:3]] and TT.fitting(ROOMS[:3]) is not None      # three are too few to leave one out; the problem itself is never left out
    fine=ROOMS[:3];assert TT.fitting(fine) is fine
def test_a_lesson_kept(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];r=TT.learn(d,ROOMS);assert r['decision']=='adopted' and cli(d,'g4-solve','--llm','off','--',R('8つ','いす',5,3,8)['text'])['answer']=='37' and cli(d,'whole-audit')['ok']
