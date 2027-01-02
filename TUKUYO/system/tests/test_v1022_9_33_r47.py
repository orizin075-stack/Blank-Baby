"""r47: replay, identifiable contrasts, finite exploration and the Heart/choice link."""
from fractions import Fraction

import pytest
from tukuyo_g4 import dear as D, promises as P, rivals as X
from tukuyo_v978 import heart_loop as H
from tukuyo_v977.whole_state import _default_soul

def at(a,b,action='ひとり'):
    return [action,'池' if a else '丘','猫' if b else '風','晴れ']

def test_no_credit_from_unmatched_days():
    # Same action in 4 days only, 16 unmatchable days.
    rows=[(at(True,False,'手伝い'),.2)]*8+[(at(False,False,'約束'),0.)]*8
    rows+=[(at(True,False),.2),(at(False,False),0.)]*2
    assert D.compare(rows,False)['池'][0]=='because'
    assert D.compare(rows)['池']==['unknown',.2,2,2]

def test_pair_requires_separation_and_a_free_day():
    rows=[(at(True,True),.2),(at(False,False),0.)]*30
    assert all(D.compare(rows)[k][0]=='unknown' for k in ('池','猫'))
    menu=[at(True,True),at(False,True),at(True,False)]
    assert D.probe(rows,menu)==2
    rows.append((menu[2],0.))
    assert D.probe(rows,menu)==1
    assert D.compare(rows)['猫'][0]=='unknown'
    rows.extend([(menu[2],0.),(menu[1],.2)]*3)
    assert D.probe(rows,menu) is None
    assert D.probe(rows[:60],menu[:2]) is None

def different_place(i):
    return ['ひとり',('丘','池','橋','池')[i%4],'猫','晴れ']

def test_reversal_reconstructed_from_same_days():
    good=[(different_place(i),.2*(i%2)) for i in range(120)]
    bad=[(different_place(i),-.2*(i%2)) for i in range(60)]
    k=D.Knows().at('A')
    for h,v in good:k.lived(h,v)
    assert k.of('池')[0]=='because'
    for h,v in bad:k.lived(h,v)
    assert k.of('池')[0]=='worse'
    assert D.Knows([('A',h,v) for h,v in good+bad]).at('A').here==k.here

def test_return_and_transfer_use_last_visit():
    b=[(v,different_place(i),sign*.2*(i%2)) for v,sign in [('A',1),('B',-1),('A',1)] for i in range(40)]
    assert D.Knows(b).at('C').of('池')[0]=='because'
    assert D.Knows(b,False).at('C').of('池')[0]=='worse'

@pytest.mark.parametrize('ratio',[5,7,13,41,Fraction(11,4)])
def test_fixed_ratios_beyond_small_coefficients(ratio):
    rows=[([ratio*x,x],(ratio+1)*x) for x in (3,7,11)]
    rules=X.rivals(rows)
    assert len(rules)>1 and all(f(v)==y for v,y in rows for _,f in rules)
    assert len({f([45,10]) for _,f in rules})>1
    assert len(X.rivals(rows+[([45,10],55)]))==1

def test_alarm_matters_when_food_is_scarce_and_old_policy_replays():
    name,e=P.place(3)
    x=P.Stay(name,e,_default_soul({'individual_id':'x'}),H.AT_FIRST,knows=D.Knows())
    x.w['stores']=0
    neutral=x._cares()
    x.heart=dict(threat=1.,trust=0.,valence=-1.,arousal=1.)
    alert=x._cares()
    assert neutral['self']<alert['self'] and 0<alert['p0']<neutral['p0']
    assert neutral['word']==alert['word'] and neutral['truth']==alert['truth']
    x.modern=False
    assert x._cares()==neutral

def test_two_exclusive_places_cannot_be_named_as_the_unique_cause():
    rows=[(at(False,False),0.),(at(True,False),.2)]*25
    for ds in (rows,rows[::-1]):
        assert all(D.compare(ds)[k][0]=='unknown' for k in ('池','丘'))
