"""Tests of learning from replies and replay of the optional changing world."""
from copy import deepcopy
import pytest
from test_v1022_9_29_r43_promises import stay,Days
from test_v1022_9_self_code import cli
from tukuyo_g4 import negotiation as N, promises as P, village as V, dear as D, playing as G

SEED=54932843154930

def test_only_real_replies_count_and_the_oldest_expire():
    p={}
    N.record(p,1,False)
    assert not N.proposal(p,11)['ask']
    assert N.proposal(p,12)['ask']
    assert N.proposal(p,92)['evidence']==[]
    assert N.proposal(p,1)['evidence']==[]
    for t in range(2,14):
        N.record(p,t,True)
    assert len(p['replies'])==10 and N.proposal(p,14)['wait']==0


def test_rule_from_gaps_and_a_counterexample():
    a=dict(replies=[[2,False],[19,False]])
    r=N.proposal(a,32)
    assert r['adjusted'] and not r['ask'] and r['wait']==17
    b=dict(replies=[[2,False],[19,False],[32,True],[41,False]])
    q=N.proposal(b,54)
    assert q['ask'] and q['wait']<13 and q['samples']==2
    assert N.proposal(b,133)['ask']


def test_pausing_does_not_imply_consent_or_refusal():
    x=stay(folk=Days({12:{'chance':2}},moves=True),day=12,knows=D.Knows())
    x.w['people'][1]['replies']=[[6,False]]
    x.w['due']=[dict(who=1,size=3,due=12)]
    x.w['stores']=0
    row=x.live()
    assert row['did']=='chance' and 'broke' in row
    assert 'moves:1' not in row['said'] and 'asked_to_move' not in row
    assert row['plan']['target'] is None and row['negotiation']['evidence']==[6]
    assert x.w['people'][1]['replies']==[[6,False]]
    assert any('7日前' in line for line in G._done(x,row))


def test_same_morning_different_partner_memory():
    x=stay(folk=Days({30:dict(chance=3)},moves=True),day=30,knows=D.Knows())
    x.w['people'][1]['replies']=[[7,False],[22,False]]
    x.w['due']=[dict(who=1,size=3,due=30)]
    x.w['stores']=0
    y=deepcopy(x)
    y.w['people'][2]['replies']=y.w['people'][1].pop('replies')
    assert 'asked_to_move' not in x.live()
    assert y.live()['asked_to_move']==[1,True]


def test_world_can_change_and_recovers_after_a_break():
    days=[d for d in range(160) if V.schedule_reply(7,d,1,1,None)[0]]
    assert 0<len(days)<160
    d=next(t for t in days if t>=16)
    assert V.schedule_reply(7,d,1,1,d-1)==(False,True)
    assert V.schedule_reply(7,d,1,1,d-16)==(True,False)


def test_old_policy_asks_without_recording():
    x=stay(folk=Days({2:dict(chance=3)},moves=False),day=2,knows=D.Knows(policy=51))
    x.w['due']=[dict(who=2,size=3,due=2)]
    x.w['stores']=0
    r=x.live()
    assert r['asked_to_move']==[2,False] and 'negotiation' not in r
    assert 'replies' not in x.w['people'][2]


def test_only_the_actual_person_supplies_replies():
    w=P.new()
    f=P.WithPerson(7,{0:{'brings':{'asks':{'who':0,'due':8,'size':2}},'said':{'moves:0':True,'moves:1':not V.answers(7,0,1,'moves')}}})
    assert f.brings(0,w)['asks']=={'who':0,'due':1,'size':2}
    assert f.answers(0,0,'moves')
    assert f.answers(0,1,'moves')==V.answers(7,0,1,'moves')
    f.steps[0]['said']['moves:0']=1
    with pytest.raises(ValueError):f.answers(0,0,'moves')


def test_no_silent_change_of_an_existing_village(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    assert P.alone(d,11,3,policy=55)['ok']
    before=P.Store(d).load()
    assert not cli(d,'g4-village','--seed',11,'--days',1,'--changing')['ok']
    assert P.Store(d).load()==before and P.audit(d)==[]


def test_cli_replay_with_rotation_and_corruption(tmp_path,monkeypatch):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    assert P.alone(d,SEED,40,changing=True,policy=55)['ok']
    assert P.alone(d,SEED,20,policy=55)['ok']
    name='village#'+str(SEED)
    assert cli(d,'g4-promises')['villages'][name]['negotiation']['mode']=='changing'
    assert not P.audit(d)
    st=P.Store(d)
    original=st.load()
    z=original['entries'][name]['stays'][1]
    assert z['policy']==55 and z['days'][18]['negotiation']['ask']
    assert z['days'][18]['negotiation']['review']['change']=='reopen' and z['days'][18]['asked_to_move']==[1,True]
    for field in ['answer','wait','evidence','state','base']:
        o=deepcopy(original)
        v=o['entries'][name]
        if field=='answer':
            r=next(r for r in v['stays'][0]['days'] if 'asked_to_move' in r)
            k='moves:'+str(r['asked_to_move'][0])
            r['said'][k]=int(r['said'][k])
        elif field=='state':v['w']['people'][1]['replies'].clear()
        elif field=='base':v['base']['people'][3]['replies']=[[1,False]]
        else:v['stays'][1]['days'][18]['negotiation'][field]=None
        st.save(o)
        assert P.audit(d),field
    st.save(original)
    monkeypatch.setattr(P,'MOST',30)
    P.keep(d,P.go(P.draft(d,SEED,policy=55),10))
    assert P.Store(d).load()['entries'][name]['earlier'] and not P.audit(d)
