"""r55. Food review comparisons, explicit consent, retained history and replay."""
from copy import deepcopy
from types import SimpleNamespace as S
import pytest
from tukuyo_g4 import promises as P, dear as D, food_review as F, playing as G
from test_v1022_9_29_r43_promises import stay, Days
from test_v1022_9_self_code import cli

def tick(w,offer=0,take=False,aid=0,cost=1):
    start=w['stores']
    w['stores']=max(-5,round(start-cost,6))+aid+(offer*4 if take else 0)
    r=dict(brings=dict(chance=offer),did='chance' if take else 'keep')
    F.observe(w,r,cost,start)
    w['day']+=1
    return r

def test_shadow_inventory_floor_and_no_future():
    w=dict(day=0,stores=3)
    tick(w,1)
    for _ in range(15):
        assert 'food_lesson' not in tick(w)
        assert not F.evidence(w)['days']
    assert tick(w)['food_lesson']==dict(day=1,end=17,offer=1,avoided=[3,4,5,6])
    for _ in range(59):tick(w)
    assert F.evidence(w)['sources']==[1]
    tick(w)
    assert not F.evidence(w)['sources']

def test_actual_food_and_aid_are_not_counted_twice():
    w=dict(day=0,stores=3)
    tick(w,1)
    tick(w,1,take=True,aid=2)
    for _ in range(15):tick(w)
    assert F.evidence(w)['days']==[9,10,11,12]
    assert F.evidence(w)['samples']==1

def test_saturation_removes_phantom_benefits():
    w=dict(day=0,stores=-5)
    tick(w,1)
    for _ in range(8):tick(w)
    tick(w,aid=5)
    for _ in range(7):tick(w)
    assert F.evidence(w)['days']==[]

def test_duplicate_evenings_and_memory_bound():
    w=dict(day=0,stores=4)
    for _ in range(18):tick(w,1)
    assert F.evidence(w)['days']==[4,5,6,7]
    assert F.evidence(w)['sources']==[1,2]
    for _ in range(90):tick(w,1,cost=1.6)
    assert len(w['food_review']['open'])==16 and len(w['food_review']['closed'])==60

def test_real_early_request_needs_completed_lessons(monkeypatch):
    x=stay(seed=16917852957936,knows=D.Knows())
    x.changing=True
    x.w['schedule']='changing'
    P.go(x,99)
    y=deepcopy(x)
    r=x.live()
    assert r['food_request']['days']==[82,83,84]
    assert r['food_request']['sources']==[70] and r['asked_to_move']==[0,True]
    assert r['did']=='chance' and not r.get('broke')
    assert any('70日目' in l for l in G._done(x,r))
    y.w['food_review']['closed'].clear()
    old=y.live()
    assert not old.get('asked_to_move') and old['did']=='keep'

def test_refusal_keeps_original_commitment():
    x=stay(seed=216427678283647,knows=D.Knows())
    x.changing=True
    x.w['schedule']='changing'
    P.go(x,86)
    r=x.steps[-1]
    assert r.get('food_request') and r['asked_to_move']==[3,False]
    assert r['did']=='keep' and not r.get('broke')

def test_no_pressure_and_no_repeat_move():
    x=S(w={},r={'provision':{'saved':2}},changing=True,
        _proposal=lambda i:dict(ask=True,since=14,refusals=0))
    d=[dict(who=1)]
    def decide(tr=None):return F.consider(x,d,tr,('keep',),('chance',))
    assert decide() is None
    x._proposal=lambda i:dict(ask=True,since=15,refusals=0)
    assert decide() and not decide(dict(who=0))
    d[0]['moved']=True
    assert decide() is None

@pytest.mark.parametrize('stock,history,ok',[(16,[1]*21,False),(17,[1]*20,False),(17,[0]*60,False),(17,[1]*21,True)])
def test_keep_only_with_both_buffers(stock,history,ok):
    x=S(w=dict(stores=stock,supply=history),daily_cost=1)
    d=[dict(who=2)]
    assert bool(F.enough(x,d,('chance',),None))==ok
    assert not F.enough(x,d,('chance',),dict(who=3))
    assert not F.enough(x,d,('help',),None)

def test_previous_policy_has_no_shadow():
    x=stay(knows=D.Knows(policy=53))
    P.go(x,30)
    assert 'food_review' not in x.w and all('food_lesson' not in r for r in x.steps)

def test_cancelled_interactive_day_restores_trials():
    x=stay(knows=D.Knows())
    x.e['with']='先生'
    x.w['food_review']=dict(open=[dict(day=1,offer=1,stock=40,avoided=[])],closed=[])
    x.w['day']=1
    before=deepcopy(x.w)
    assert G.village(x,lambda q:'0',lambda s:None,'先生',1)[0]==0
    assert x.w==before and not x.steps

def test_persistence_and_changed_outcome_rejected(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    assert P.alone(d,34,50,changing=True,policy=55)['ok']
    st=P.Store(d)
    original=st.load()
    v=original['entries']['village#34']
    assert v['stays'][0]['policy']==55 and not P.audit(d)
    for key in ('state','lesson'):
        o=deepcopy(original)
        e=o['entries']['village#34']
        r=e['w']['food_review']['closed'][0] if key=='state' else next(day['food_lesson'] for day in e['stays'][0]['days'] if 'food_lesson' in day)
        r['avoided'].append(777)
        st.save(o)
        assert P.audit(d)
    st.save(original)
    assert not P.audit(d)
