"""Check reply uncertainty, consent, replay and calendar integrity."""
from copy import deepcopy
import pytest
from test_v1022_9_29_r43_promises import stay,Days
from test_v1022_9_self_code import cli
from tukuyo_g4 import promises as P, negotiation as N, playing as G, dear as D

def test_single_gap_is_not_a_personal_minimum():
    p={'replies':[[5,False],[38,False]]}
    before=deepcopy(p)
    q=N.reviewed(p,59)
    assert N.proposal(p,59)['wait']==33 and q['wait']==10 and q['ask']
    assert q['review']['without']==[[38,10]] and p==before
    assert not N.reviewed(p,48)['ask'] and N.reviewed(p,49)['ask']

def test_repeat_observations_support_a_longer_wait_until_expiry():
    p={'replies':[[5,False],[23,False],[44,False]]}
    q=N.reviewed(p,60)
    assert q['wait']==18 and not q['ask']
    assert N.reviewed(p,96)['wait']==10
    assert not N.reviewed(p,135)['evidence']

def test_grace_after_success_and_evidence_of_faster_return():
    p={'replies':[[1,True]]}
    assert not N.reviewed(p,8)['ask'] and N.reviewed(p,9)['ask']
    p['replies'].append([4,True])
    assert N.reviewed(p,7)['ask'] and N.reviewed(p,7)['wait']==2

def setup_day(yes=True,occupied=(1,),policy=53):
    x=stay(folk=Days({0:{'asks':dict(who=2,size=3,due=1)}},moves=yes),knows=D.Knows(policy=policy))
    x.w['due']=[dict(who=1,size=1,due=t) for t in occupied]
    return x

@pytest.mark.parametrize('yes',[False,True])
def test_only_a_yes_books_the_free_day(yes):
    x=setup_day(yes,(1,2,4))
    before=deepcopy(x.w['due'])
    r=x.live()
    assert r['brings']['asks']['due']==1 and r['counteroffer']['proposed']==4
    assert r['promised'] is yes
    assert x.w['due']==before+([dict(who=2,due=3,size=3,moved=True)] if yes else [])
    assert x.w['people'][2]['replies']==[[1,yes]]
    assert ('4日目に約束しました' if yes else '約束しませんでした') in G._done(x,r)[-1]

def test_no_date_no_contact():
    x=setup_day(occupied=(1,2,3,4))
    r=x.live()
    assert not r['promised'] and r['counteroffer']['reason']=='full'
    assert not r['said'] and 'replies' not in x.w['people'][2]

def test_legacy_collision_is_preserved():
    x=setup_day(policy=52)
    r=x.live()
    assert r['promised'] and 'counteroffer' not in r and [q['due'] for q in x.w['due']]==[1,1]

def test_no_second_contact_even_if_a_prior_request_was_declined():
    x=setup_day()
    x.t=0;x.daily_cost=1;x.r={'negotiation':{'ask':True}}
    assert x._counteroffer(dict(who=2,size=3,due=1)) is None
    assert x.r['counteroffer']['reason']=='already_considered' and 'replies' not in x.w['people'][2]

def test_returning_to_legacy_day_and_replaying_both_policies(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    seed=54932843154930
    x=P.draft(d,seed,policy=55)
    x.review=False;x.knows.policy=52
    x.changing=True;x.e['base']['schedule']=x.w['schedule']='changing'
    P.keep(d,P.go(x,60))
    assert not x.steps[58]['negotiation']['ask'] and not P.audit(d)
    y=P.draft(d,seed,policy=55)
    P.keep(d,P.go(y,20))
    assert y.review and not P.audit(d)

def test_interactive_counteroffer_and_corruption(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init','--individual-id','R53PERSON')['ok']
    x=P.draft(d,1,'先生',policy=55)
    G.village(x,lambda p:'3' if '頼みますか' in p else '1',lambda p:None,'先生',50)
    P.keep(d,x)
    assert not P.audit(d)
    st=P.Store(d)
    saved=st.load()
    for key in ('proposed','accepted','requested'):
        doc=deepcopy(saved)
        day=next(r for r in doc['entries'][x.name]['stays'][0]['days'] if 'alternative:0' in r['said'])
        assert day['counteroffer']['accepted'] and day['promised']
        day['counteroffer'][key]=None
        st.save(doc)
        assert P.audit(d)
    st.save(saved)
    assert not P.audit(d)

def test_stop_at_alternative_rolls_back_day():
    x=setup_day()
    x.e['with']='先生'
    x.names[0]='先生'
    before=deepcopy(x.w)
    seen=[]
    def answer(q):
        seen.append(q)
        return '3' if '頼みますか' in q else '0'
    n,_=G.village(x,answer,lambda l:None,'先生',1)
    assert any('先約' in q for q in seen)
    assert n==0 and not x.steps and x.w==before and not x.lived
