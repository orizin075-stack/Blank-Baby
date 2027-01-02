"""r51 calendar, scarcity, session cancellation, compatibility and replay."""
from copy import deepcopy
from types import SimpleNamespace
import pytest
from test_v1022_9_29_r43_promises import Days,stay
from test_v1022_9_self_code import cli
from tukuyo_g4 import planning as A, dear as D, promises as P, playing as G


def morning(occupied=(),yes=True,stores=0,offer=1):
    x=stay(folk=Days({0:dict(chance=offer)},moves=yes),knows=D.Knows())
    x.w['stores']=stores
    x.w['due']=[dict(who=1,size=3,due=0)]+[dict(who=2,size=1,due=t) for t in occupied]
    return x


@pytest.mark.parametrize('occupied,expected',[((),2),((2,),1),((1,2),3),((1,2,3),None)])
def test_compare_only_available_dates(occupied,expected):
    x=morning(occupied)
    r=x.live()
    assert r['plan']['target']==expected
    assert r['did']=='chance'
    if expected is None:
        assert 'asked_to_move' not in r and r['broke']
    else:
        assert r['asked_to_move']==[1,True]
        assert next(p for p in x.w['due'] if p.get('moved'))['due']==expected
        assert len(x.w['due'])==len({p['due'] for p in x.w['due']})


def test_no_hidden_schedule_and_short_history():
    w={'supply':[0]*20,'stores':4,'due':[]}
    x=SimpleNamespace(w=w,t=0,daily_cost=1)
    assert A.provision(x,1) is None
    A.remember(w,0)
    assert A.provision(x,1)==dict(windows=6,horizon=16,if_taken=9.,if_skipped=13.,saved=4.,boost=2.)
    w['supply']=[1]*60
    assert A.provision(x,1) is None
    A.remember(w,2)
    assert w['supply']==[1]*59+[2]
    assert A.scenarios(w,1.6,3.2,{1,2},days=2)==1


def test_supply_history_changes_date_with_identical_calendar():
    w={'supply':[0]*60,'stores':2.,'due':[]}
    x=SimpleNamespace(w=w,t=10,daily_cost=1,r={'brings':{}})
    assert A.calendar(x,('help',2))['target']==12
    w['supply']=[0,1]+[0]*11
    plan=A.calendar(x,('help',2))
    assert plan['target']==13 and [a['empty'] for a in plan['options']]==[6.333333,6.333333,5.666667]
    x.r['brings']['asks']={'who':2,'due':13}
    x._here=lambda i:True
    assert A.calendar(x,('help',2))['target']==12


def test_protected_date_and_no_second_move():
    x=morning()
    x.live()
    x.folk.days[1]={'asks':dict(who=3,due=2,size=3)}
    r=x.live()
    assert not r['promised'] and r['protected_date']==2
    x.w['stores']=0
    x.folk.days[2]={'chance':3}
    r=x.live()
    assert r['did']=='chance' and 'asked_to_move' not in r and r['broke']


def test_decline_food_emergency_is_respected():
    x=morning(yes=False)
    r=x.live()
    assert r['asked_to_move']==[1,False] and not x.w['due']
    assert r['did']=='chance' and 'reconsider' not in r


def test_reconsider_losing_a_friend_when_food_can_wait():
    x=morning(yes=False,stores=7,offer=3)
    x.w['supply']=[0]*60
    r=x.live()
    assert r['asked_to_move']==[1,False] and r['reconsider']['initial']=='chance'
    assert r['did']=='keep' and not r.get('broke') and r['reconsider']['added_word']>0
    assert any('考え直し' in a for a in G._done(x,r))


def test_do_not_exchange_one_rupture_for_another():
    x=morning(yes=False,stores=10)
    x.daily_cost=1
    x.w['people'][2]['against']=5.5
    assert A.reconsider(x,x.w['due'],('help',2),dict(who=2,size=2),6) is None


@pytest.mark.parametrize('delay',[1,2,3])
def test_person_is_asked_the_actual_date(delay):
    prompts=[]
    f=G.Neighbour(5,lambda q:prompts.append(q) or '1',lambda l:None,'先生')
    assert f.answers(12,0,'moves',delay)
    assert f'（{13+delay}日目）' in prompts[0]


def test_cancel_day_does_not_leak_memories():
    n,e=P.place(5,'先生')
    import luck_study as z
    x=P.Stay(n,e,z.newborn(),z.H.AT_FIRST,knows=D.Knows())
    before=deepcopy((x.w,x.remembers,x.knows.days,x.soul,x.heart))
    calls=[]
    assert G.village(x,lambda prompt:calls.append(prompt) or '0',lambda l:None,'先生',1)==(0,[])
    assert len(calls)==1 and not x.lived and not x.steps
    assert before==(x.w,x.remembers,x.knows.days,x.soul,x.heart)
    assert x.e['w'] is x.w


def test_law_eleven_draft_is_independent():
    x=P.go(stay(knows=D.Knows()),25)
    frozen=deepcopy(x.soul)
    old=x.soul
    y=P._draft_soul(old)
    assert y==old
    for k in ('near','sum','days'):
        y['dear'][k].clear()
    x.live()
    assert old==frozen


def test_replay_detects_an_invented_date_and_forged_supply(tmp_path):
    d=tmp_path/'v'
    assert cli(d,'init')['ok']
    assert P.alone(d,607,12,policy=55)['ok']
    st=P.Store(d)
    assert not P.audit(d)
    v=P.status(d)['villages']['village#607']['planning']
    assert v['history']==12 and v['last']['day']==2 and v['last']['agreed'] is False
    o=st.load()
    e=o['entries']['village#607']
    e['stays'][0]['days'][1]['plan']['target']+=1
    e['w']['supply'][0]+=1
    st.save(o)
    errors=P.audit(d)
    assert any(t.startswith('PROMISED_DAYS:') for t in errors)
    assert any(t.startswith('PROMISED_STATE:') for t in errors)
