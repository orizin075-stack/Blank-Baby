"""r54 boundary and replay regressions. Simulation policy remains r53."""
from copy import deepcopy
from itertools import product
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from tukuyo_g4 import negotiation as N, planning as A, promises as P, village as V
from test_v1022_9_self_code import cli


def test_same_day_agreements_never_produce_minus_one():
    p = {'replies': [[10, True], [10, True]]}
    raw, guarded = N.proposal(p, 11), N.reviewed(p, 11)
    assert raw['wait'] == guarded['wait'] == guarded['review']['baseline'] == 0
    assert not raw['adjusted'] and not guarded['adjusted']


def test_invalid_order_does_not_become_a_negative_interval():
    p = {'replies': [[20, True], [17, True]]}
    assert N.proposal(p, 21)['samples'] == 0
    assert N.reviewed(p, 21)['wait'] == 7


def test_generated_short_histories_and_all_intermediate_waits():
    for days in product((1, 10, 11, 51, 100), repeat=3):
        for values in product((False, True), repeat=3):
            p = dict(replies=[list(v) for v in zip(days,values)])
            before = deepcopy(p)
            raw, checked = N.proposal(p,100), N.reviewed(p,100)
            review = checked.get('review',{})
            waits = [raw['wait'],checked['wait'],review.get('full',0),review.get('baseline',0)]
            waits.extend(n for _,n in review.get('without',()))
            assert min(waits) >= 0 and max(waits) <= N.MAX_WAIT
            assert p == before


def test_outlier_still_loses_support():
    p = {'replies': [[10,False],[35,False],[40,False]]}
    assert N.proposal(p,55)['wait'] == 25
    assert N.reviewed(p,55)['wait'] == 10


def test_costs_count_actual_contacts_including_rejected_counteroffers():
    rows = [
        dict(negotiation=dict(adjusted=False,ask=True), asked_to_move=[0,False], request_cost=.25,
             counteroffer=dict(accepted=None)),
        dict(counteroffer=dict(accepted=False), request_cost=.25),
        dict(counteroffer=dict(accepted=True)),
        dict(counteroffer=dict(accepted=None)),
    ]
    s=N.summary(P.new(),iter(rows),V.PEOPLE)
    assert s['strained'] == s['total_strained'] == 2
    assert s['reschedule_strained'] == s['counteroffers']['strained'] == 1
    assert s['asked']==1 and s['counteroffers']['asked']==2 and s['total_contacts']==3
    assert s['counteroffers']['agreed']==1


def test_real_offer_cost_in_persisted_village(tmp_path):
    d=tmp_path/'d'
    assert cli(d,'init')['ok']
    assert P.alone(d,34,50,changing=True,policy=55)['ok']
    s=cli(d,'g4-promises')['villages']['village#34']['negotiation']
    assert s['counteroffers']['strained']==1
    assert s['strained']==s['total_strained']==s['reschedule_strained']+1
    assert P.audit(d)==[]


@pytest.mark.parametrize('risks,alt,cal',[
    ([None,0.,1.],3,1),([None,2.,1.],4,3),([None,None,None],2,2),
    ([0.,0.,0.],2,2),([1.,None,0.],4,3)])
def test_missing_and_measured_values(risks,alt,cal):
    s=SimpleNamespace(w=dict(stores=9,due=[]),t=0,daily_cost=1,r=dict(brings={}))
    with patch.object(A,'scenarios',side_effect=risks):
        result=A.alternative(s,dict(due=1))
        assert [o['empty'] for o in result['options']]==risks
        assert result['target']==alt
    with patch.object(A,'scenarios',side_effect=risks):
        assert A.calendar(s,('rest',0))['target']==cal


def test_keep_requested_day_clear_even_if_other_estimates_unknown():
    s=SimpleNamespace(w=dict(stores=9,due=[]),t=0,daily_cost=1,
        r=dict(brings=dict(asks=dict(who=1,due=2))),_here=lambda i:True)
    with patch.object(A,'scenarios',side_effect=[0.,None,None]):
        assert A.calendar(s,('rest',0))['target']==1


def test_release_labels_match_the_signed_receipt():
    import json
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    status=json.loads((root/'STATUS.json').read_text(encoding='utf-8'))
    receipt=json.loads((root/'META/RELEASE_RECEIPT.json').read_text(encoding='utf-8'))
    assert status['release_version']==status['release_revision']==receipt['payload']['release_revision']
