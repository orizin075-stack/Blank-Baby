"""Policy 50: traceable priorities, explicit limits, durable replay."""
from copy import deepcopy
from test_v1022_9_29_r43_promises import Days,stay
from test_v1022_9_self_code import cli
from tukuyo_g4 import priorities as R, dear as D, promises as P


def test_food_lessons_require_actual_missed_opportunity():
    w={'day':0,'stores':1}
    r={'did':'keep','brings':{'chance':1}}
    R.learn(w,r,None)
    assert not R.priorities(w)
    w.update(day=3,stores=0)
    R.learn(w,{'did':'rest','brings':{}},None)
    assert w['lessons']==[[4,'self',1,1]]
    w['day']=4
    assert R.priorities(w)['self']>0
    R.learn(w,{'did':'rest','brings':{}},None)
    assert len(w['lessons'])==1
    w['day']=49
    R.learn(w,{'did':'rest','brings':{}},None)
    assert not R.priorities(w)


def test_social_pressure_is_specific_and_repair_is_local():
    w={'day':0,'stores':12}
    for i in [1,2]:
        R.learn(w,dict(did='rest',brings={}),dict(who=i,size=2))
        w['day']+=1
    assert set(R.priorities(w))=={'p1','p2'}
    R.learn(w,dict(did='amends',who=1,forgiven=True,brings={}),None)
    assert set(R.priorities(w))=={'p2'}


def test_no_extrapolation_from_one_meal_and_no_collision():
    assert R.dry_risk([{'chance':1}],2,1) is None
    assert R.dry_risk([{},{}]*6,2,1)==1
    assert R.dry_risk([{},dict(chance=1)]*6,2,1)==0
    f=Days({0:dict(chance=1)},moves=True)
    x=stay(folk=f,knows=D.Knows(policy=50))
    x.w['stores']=0
    x.w['due']=[dict(who=1,size=3,due=0),dict(who=2,size=1,due=2)]
    day=x.live()
    assert day['did']=='chance' and 'asked_to_move' not in day
    assert [p['who'] for p in x.w['due']]==[2]


def test_identical_day_different_recalled_experience():
    import luck_study as z
    name,e=P.place(176960360339243)
    x=P.go(P.Stay(name,e,z.newborn(),z.H.AT_FIRST,knows=D.Knows(policy=50)),158)
    y=deepcopy(x)
    assert x.w['lessons']==y.w['lessons']
    y.w['lessons']=[a for a in y.w['lessons'] if a[1]!='word']
    a,b=x.live(),y.live()
    assert a['brings']==b['brings'] and a['priority']['changed']
    assert a['did']=='keep' and b['did']=='help'
    assert a['priority']['sources']==[114,149,156]


def test_falsified_priorities_do_not_replay(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    assert P.alone(d,607,40,policy=55)['ok']
    assert not P.audit(d)
    st=P.Store(d)
    o=st.load()
    village=o['entries']['village#607']
    assert village['stays'][0]['policy']==55
    village['stays'][0]['days'][-1]['priority']['sources'].append(41)
    st.save(o)
    assert any(s.startswith('PROMISED_DAYS:') for s in P.audit(d))
