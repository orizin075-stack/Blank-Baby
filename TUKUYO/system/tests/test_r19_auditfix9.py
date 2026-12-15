"""Soul revision, numeric stability, old journal replay and rebuilding."""
import json
import pytest
from test_v1019 import init
from tukuyo_common.journal import load_events
from tukuyo_v977 import whole_state as w
from tukuyo_v978 import heart_loop as heart
from tukuyo_v989 import temporal_identity as temporal
from tukuyo_v1014_4.recovery import repair_soul_materialization

def fresh():
    return w._default_soul({'individual_id':'T'})

def evolve(s,*args):
    return w._apply_experience_mutation(s,*args,law=5)

@pytest.mark.parametrize('val',[-1,1])
@pytest.mark.parametrize('self_event',[False,True])
def test_fade(val,self_event):
    s=evolve(fresh(),'learning',val,1,'old')
    args=('self_confirmed',1,.01,'','self:test') if self_event else ('neutral',0,.1)
    for _ in range(8500):
        s=evolve(s,*args)
    assert s['themes']['old']['weight']==pytest.approx(val*.25*.998**8500,rel=1e-10,abs=0)
    assert s['themes']['old']['encounters']==1

def test_small_experiences_and_immutable_source():
    start=s=fresh()
    for _ in range(10000):
        s=evolve(s,'discovery',1,.00001)
    assert start==fresh()
    assert w.temper(s)['autonomy']==pytest.approx(.502,abs=1e-11)
    assert w.temper(s)['novelty']==pytest.approx(.502,abs=1e-11)
    assert s['core_values']['curiosity']>.5

@pytest.mark.parametrize('kind',['learning','discovery'])
@pytest.mark.parametrize('v',[0,-.2,-1])
def test_no_unearned_reinforcement(kind,v):
    s=evolve(fresh(),kind,v,.5,'x')
    assert w.temper(s)==w.TEMPER0 and s['themes']['x']['weight']<=0

@pytest.mark.parametrize('args',[('neutral',0,0),('parent_help',1,0,'t@math','parent:x'),('parent_error',-1,0,'t@math','parent:x')])
def test_zero_noop(args):
    s=evolve(fresh(),'learning',1,1,'old')
    assert evolve(s,*args)==s

def test_pre_revision_history():
    old=dict(law=5,kind='discovery',valence=-1,importance=.5)
    assert w.temper(w._replay_experience(fresh(),old))['novelty']==.51
    assert w.temper(w._replay_experience(fresh(),dict(old,law5_revision=2)))['novelty']==.5

@pytest.mark.parametrize('law,rev',[(4,2),(5,True),(5,2.0),(5,None),(5,3),(5,1)])
def test_bad_revision(law,rev):
    with pytest.raises(ValueError,match='SOUL_LAW_REVISION'):
        w._replay_experience(fresh(),dict(law=law,law5_revision=rev,importance=.1))

def test_rebuild_and_reject_bad_revision(tmp_path):
    d=tmp_path/'seed'
    init(d,'REPLAY9')
    for writer in [heart.process_experience,w.experience]:
        with pytest.raises(ValueError,match='ZERO_IMPORTANCE'):
            writer(d,'parent_help',1,0,'math','parent:local',law=5)
    assert not heart.pending_path(d).exists()
    for law in [4,5,5]:
        heart.process_experience(d,'discovery',1,.00001,'math',law=law)
    p=w.soul_path(d)
    expected=p.read_bytes()
    p.unlink()
    assert repair_soul_materialization(d)['repaired'] and p.read_bytes()==expected
    assert temporal.audit(d)['ok'] and heart.audit(d)['ok']
    events=load_events(w.event_path(d))
    assert [e.get('law5_revision') for e in events]==[None,2,2]
    events[1]['law5_revision']=9
    w.event_path(d).write_bytes(b''.join(w.canon(e)+b'\n' for e in events))
    assert not temporal.audit(d)['ok']
    p.unlink()
    with pytest.raises(ValueError,match='SOUL_LAW_REVISION'):
        repair_soul_materialization(d)
    assert not p.exists()
