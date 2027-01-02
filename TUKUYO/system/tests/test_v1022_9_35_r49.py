"""r49: the world can improve, but absence alone isn't exoneration."""
import copy
from test_v1022_9_29_r43_promises import Days,ask,stay
from test_v1022_9_self_code import cli
from tukuyo_g4 import promises as P, dear as D, playing as G


def test_sparse_recent_recovery_and_counterexamples():
    def block(hits, penalty):
        places=['池']*hits+['橋','丘']*((60-hits)//2)
        return [(['ひとり',k,'猫','晴れ'],penalty if k=='池' else 0.) for k in places]
    past=block(20,-.2)*3
    thin=block(6,0.)+block(4,0.)
    assert D.assessed(past+thin,48)['池'][0]=='worse'
    assert D.assessed(past+thin,49)['池'][0]=='luck'
    assert D.assessed(past+block(10,0.)+block(0,0.),49)['池'][0]=='worse'
    assert D.assessed(past+block(6,-.2)+block(4,-.2),49)['池'][0]=='worse'


def test_emergency_can_move_a_promise_not_fabricate_food():
    f=Days({0:{'chance':1}},moves=True)
    x=stay(folk=f,knows=D.Knows())
    x.w['stores']=0
    x.w['due']=[dict(who=1,size=3,due=0)]
    day=x.live()
    assert day['did']=='chance' and day['reserve']['emergency']
    assert day['asked_to_move']==[1,True] and 'broke' not in day
    assert x.w['due'][0]['due']==2 and x.w['stores']==4-P.V.place(5)['takes']
    y=stay(folk=Days({}),knows=D.Knows())
    y.w['stores']=0
    assert 'reserve' not in y.live() and y.w['stores']<0


def test_forgiveness_and_restored_reliability_are_distinct():
    f=Days({0:{'theirs':{'who':1,'size':1}}},kept=False)
    x=stay(folk=f,knows=D.Knows())
    a=x.live()
    assert a['forgave'] and a['reliability']['after']==2
    for who,size,accept in [(1,3,False),(1,1,True),(2,3,True)]:
        y=copy.deepcopy(x)
        y.folk.days[1]=ask(who,size,3)
        d=y.live()
        assert d['promised']==accept
        assert ('waiting_for_repair' in d)==(not accept)
    for t,i,ok,left in [(1,2,True,2),(2,1,True,1),(3,1,False,2),(4,1,True,1),(5,1,True,0)]:
        f.days[t]={'theirs':dict(who=i,size=1)}
        f.how['kept']=ok
        r=x.live()
        assert x.w['people'][1]['caution']==left
    assert any('続けて二度' in line for line in G._done(x,r))
    f.days[6]=ask(1,3,8)
    assert x.live()['promised']


def test_tampered_social_state_is_not_accepted(tmp_path):
    d=tmp_path/'v'
    assert cli(d,'init')['ok']
    assert P.alone(d,607,65,policy=55)['ok']
    assert not P.audit(d)
    store=P.Store(d)
    o=store.load()
    z=o['entries']['village#607']['stays'][0]
    assert z['policy']==55  # this fixture creates a fresh village under the current policy
    a=next(row['reliability'] for row in z['days'] if 'reliability' in row)
    a['after']+=1
    store.save(o)
    assert any(e.startswith('PROMISED_DAYS:') for e in P.audit(d))
