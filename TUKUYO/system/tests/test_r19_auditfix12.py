"""Unusable lessons, damaged legacy stores and interrupted G4 experiences."""
import json
import pytest
from test_v1022_9_self_code import cli
from test_g4_learn import T,READING
from tukuyo_g4 import learn,life,adopt,api,own
from tukuyo_v977 import whole_state as w
from tukuyo_v978 import heart_loop as heart
from tukuyo_v1014_4.recovery import recover_soul_tail


def example(n,plus=False):
    facts=[dict(eq=f['eq'].replace('30',str(n)).replace(' - ',' + ' if plus else ' - '),
                span=f['span'].replace('30',str(n))) for f in READING['facts']]
    return dict(schema='tukuyo.g4.fpl/1',lang='en',text=T.replace('30',str(n)),
                quantities=READING['quantities'],ask='number',unused=[],facts=facts)

def test_relearning_requires_new_numeric_cases_and_two_sources(tmp_path):
    s=learn.Store(tmp_path/'g4')
    prov={'parents':['one','two']}
    tid=s.add(example(30,True),prov)
    assert not s.add(example(33),prov)
    a=s.audit()
    assert a['integrity_ok'] and not a['ok'] and a['conflicts']==[tid] and not a['available']
    for n,plus,p in [(36,False,prov),(39,False,{'parents':['One',' one ']}),
                     (42,False,prov),(45,True,prov),(48,False,prov),(48,False,prov)]:
        assert s.add(example(n,plus),p) is None and s.find(T) is None
    assert s.add(example(51),prov)==tid and s.audit()['ok']
    assert s.find(T)['replaced'][0]['conflicts']==1
    assert api.solve(T.replace('30','60'),llm='off',data=tmp_path)['answer']=='24'
    s.contest(tid,{'reason':'test'})
    assert s.audit()['contested']==[tid] and not s.audit()['ok']


def test_miskeyed_method_not_healthy(tmp_path):
    s=learn.Store(tmp_path/'g4');tid=s.add(example(30),{})
    o=s.load();o['templates']['misplaced']=o['templates'].pop(tid);s.save(o)
    assert not s.audit()['integrity_ok'] and s.audit()['bad']==['misplaced']


@pytest.mark.parametrize('value',[{},[],{'wrong_key':[]},{'first_alone':[1]},{'first_alone':'abc'},
                                  {'life':{},'schema':life.LIFE,'sha256':own.body_sha({})}])
def test_legacy_shape(tmp_path,value):
    p=tmp_path/'g4/life.json';p.parent.mkdir()
    p.write_text(json.dumps(value));raw=p.read_bytes()
    with pytest.raises(ValueError):adopt.look(tmp_path)
    with pytest.raises(ValueError):life._life(tmp_path)
    assert p.read_bytes()==raw


def test_bad_law_does_not_apply_or_erase_prior_quarantine(tmp_path):
    d=tmp_path/'d';assert cli(d,'init','--individual-id','EPISODE')['ok']
    p=life._episode_path(d);p.parent.mkdir(parents=True,exist_ok=True)
    before=w.soul_path(d).read_bytes()
    rows=[]
    for law in (0,True,1,'5',None,5.5,life.LAW+1,[]):
        raw=json.dumps(dict(schema=life.EPISODE,individual_id=own.individual(d),soul_seq_before=0,
                            law=law,life_after={'first_alone':[]},experiences=[['discovery',.5,.1,'g4:test','']])).encode()
        p.write_bytes(raw);rows.append(raw)
        assert life.recover(d)['abandoned']=='EPISODE_INVALID_LAW'
    assert not p.exists() and w.soul_path(d).read_bytes()==before
    assert sorted(f.read_bytes() for f in p.parent.glob('EPISODE.abandoned*.json'))==sorted(rows)
    assert not cli(d,'g4-audit')['ok'] and cli(d,'whole-audit')['ok']


def test_recovery_mismatched_value(tmp_path):
    d=tmp_path/'d';assert cli(d,'init','--individual-id','MISMATCH')['ok']
    seq=life._soul_seq(d)
    heart.process_experience(d,'discovery',.5,.1,'g4:test',law=5,origin='checked')
    p=life._episode_path(d);p.parent.mkdir(parents=True,exist_ok=True)
    for v,imp in ((.4,.1),(.5,.3)):
        p.write_text(json.dumps(dict(schema=life.EPISODE,individual_id=own.individual(d),soul_seq_before=seq,
                           law=5,life_after={'first_alone':[]},experiences=[['discovery',v,imp,'g4:test','']])))
        assert life.recover(d)['abandoned']=='EPISODE_MISMATCH'
        assert life._soul_seq(d)==seq+1


def test_signed_tail_and_refusals(tmp_path):
    d=tmp_path/'d';assert cli(d,'init','--individual-id','TAIL')['ok']
    assert cli(d,'heart-experience','discovery','0.4','0.2','--theme','trial')['ok']
    p=w.event_path(d);prefix=p.read_bytes();fragment=b'{"seq":2,"kind":"\xe3'
    signed=w.state_path(d).read_bytes()
    assert b'trial' in prefix
    for bad in (prefix[:-3],prefix+b'{}',prefix+b'{}\n',prefix.replace(b'trial',b'other')+fragment):
        p.write_bytes(bad)
        with pytest.raises(ValueError):recover_soul_tail(d,apply=True)
        assert p.read_bytes()==bad and w.state_path(d).read_bytes()==signed
    p.write_bytes(prefix+fragment)
    assert not cli(d,'whole-audit')['ok']
    preview=cli(d,'soul-recover-tail')
    assert preview['ok'] and not preview['applied'] and p.read_bytes()==prefix+fragment
    r=cli(d,'soul-recover-tail','--apply')
    assert r['applied'] and p.read_bytes()==prefix and w.state_path(d).read_bytes()==signed
    assert p.with_name(r['quarantine']).read_bytes()==fragment
    assert not recover_soul_tail(d,apply=True)['applied']
    assert all(cli(d,k)['ok'] for k in ('whole-audit','heart-audit','soul-identity-audit'))
