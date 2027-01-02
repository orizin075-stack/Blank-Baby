"""Regression, counterfactuals, and independent process boundaries for r48."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/d) for d in ('src','tools')]
import luck_study as Z
from tukuyo_g4 import anticipation as A, dear as D, promises as P
from test_v1022_9_self_code import cli


def test_r48_updated_trajectory():
    old=Z.SEED
    try:
        Z.SEED='r46 judge'
        x=Z.life(Z.seeds(400,'said')[56],policy=48)
        c=D.compare(x.knows.days)
        assert {k:v[0] for k,v in c.items() if v[0]!='luck'}=={'石':'because','笛':'worse'}
        assert abs(c['石'][1]-.2)<.03 and abs(c['笛'][1]+.25)<.05
    finally:
        Z.SEED=old


def test_belief_is_revisable_but_experiences_are_not_rewritten():
    # A small residual in the very long average, despite a recent reversal.
    days=[(['ひとり',['丘','池','橋','池'][i%4],'猫','晴れ'],(i%2)*(.20 if i<120 else -.16)) for i in range(280)]
    import copy
    frozen=copy.deepcopy(days)
    assert D.assessed(days,47)['池'][0]=='luck'
    assert D.assessed(days,48)['池'][0]=='worse'
    assert frozen==days


def test_same_action_and_same_person_only_and_attention_bounds():
    h=['約束','丘','猫','晴れ','アキ']
    k=D.Knows().at('here')
    k.days=[(h,.3)]*4+[(h[:-1]+['ベニ'],-.9),(['手伝い']+h[1:],-.8)]
    f=A.forecast(k,h)
    assert f['recalled']==[4,3,2,1] and f['expected']==.2
    assert A.outcome(f,.21)==.1 and A.outcome(f,-1.)==.3 and f['error']==-1.2
    k.days=k.days[:2]
    assert A.outcome(A.forecast(k,h),-1.)==.1


def test_restart_replay_and_forged_reference(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    for n in (28,23):
        assert P.alone(d,607,n,policy=55)['ok']
    assert not P.audit(d)
    st=P.Store(d);o=st.load()
    zs=o['entries']['village#607']['stays']
    rows=[r for z in zs for r in z['days']]
    ref=[r['reflection'] for r in rows]
    assert [r['ordinal'] for r in ref]==list(range(1,52))
    assert any(i<=28 for r in ref[28:] for i in r['recalled'])
    for j,x in enumerate(ref):
        for i in x['recalled']:
            assert 0<i<=j and rows[i-1]['did']==rows[j]['did'] and rows[i-1].get('who')==rows[j].get('who')
    assert P.status(d)['villages']['village#607']['reflection']['last']==ref[-1]
    ref[-1]['recalled'].append(51)
    st.save(o)
    assert any(reason.startswith('PROMISED_DAYS:') for reason in P.audit(d))


def test_null_contrast_is_different_from_never_seeing_the_target_again():
    paths=[['ひとり',k,'猫','晴れ'] for k in ['丘','池','橋','池']]
    good=[(h,.2 if h[1]=='池' else 0.) for h in paths]*30
    null=[(h,0.) for h in paths]*15
    absent=[(paths[0],0.),(paths[2],0.)]*30
    assert D.assessed(good+null,47)['池'][0]=='because'
    assert D.assessed(good+null)['池'][0]=='luck'
    assert D.assessed(good+absent)['池'][0]=='because'


def test_recall_can_tip_a_close_choice_and_not_a_large_gap():
    from types import SimpleNamespace
    h=['たくわえ','丘','猫','晴れ']
    k=D.Knows().at('here')
    k.days=[(h,.3)]*6
    x=SimpleNamespace(w={'stores':2},c={'self':1,'word':1},knows=k,
        ways=[([['ひとり','丘','猫','晴れ']],0,[]),([h],0,[])],r={})
    for margin,changed in [(.06,True),(.2,False)]:
        options=[('rest',None,{'word':1+margin}),('chance',1,{'self':1})]
        c=A.decide(x,options,[],5)
        assert x.r['reflection']['changed'] is changed
        assert x.c['self']==1 and 1<c['self']<=1.12
