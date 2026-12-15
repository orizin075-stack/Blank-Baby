"""Crash/restart across processes, ordinary legacy migration, and signed counters."""
import os,shutil,json,sys,subprocess,hashlib
from pathlib import Path
from unittest.mock import patch
import pytest
from test_v1019 import init
from tukuyo_g4 import own,growth,hindsight,runtime_store
from tukuyo_v1022 import canon
from tukuyo_v1019 import transaction as tx
from tukuyo_v977 import whole_state as whole

@pytest.fixture
def d(tmp_path):
    r=tmp_path/'live';init(r,'r19-continuity');return r

def process(d,body,crash=None):
    env={**os.environ,'PYTHONPATH':str(Path(__file__).resolve().parents[1]/'src')}
    if crash:env['TUKUYO_CRASH_POINT']=crash
    return subprocess.run([sys.executable,'-B','-c','from pathlib import Path;import sys,json,hashlib;from tukuyo_v1022 import canon;from tukuyo_g4 import runtime_store,own;from tukuyo_v1019 import transaction as tx;d=Path(sys.argv[1]);'+body,str(d)],env=env,text=True,capture_output=True,timeout=30)

@pytest.mark.parametrize('genesis',[True,False])
def test_canon_restart(d,monkeypatch,tmp_path,genesis):
    monkeypatch.setenv(canon.ENV,str(tmp_path/'canon'))
    if not genesis:canon.guard(d,'turn');canon.note(d,'turn')
    old=shutil.copytree(d,tmp_path/'old')
    r=process(d,"canon.guard(d,'turn');canon.note(d,'turn')",'canon:after_line');assert r.returncode==-9,r.stderr
    assert canon.audit(d)['ok']
    assert canon.status(old)['state'] in ('UNTRACKED','BEHIND')
    with pytest.raises(ValueError):canon.guard(old,'turn')
    f=canon.canon_file(d);before=f.read_bytes()
    r=process(d,"canon.guard(d,'identity-canon-status');canon.note(d,'identity-canon-status')")
    assert r.returncode==0,r.stderr
    assert canon.audit(d)['ok'] and f.read_bytes()==before and not canon._receipt_path(d).exists()
    canon.guard(d,'turn');canon.note(d,'turn')
    assert canon.audit(d)['lines']==(2 if genesis else 3)

@pytest.mark.parametrize('point',['lineage:after_prepare','witness:before_update','witness:after_update'])
def test_witness_restart(d,monkeypatch,tmp_path,point):
    witness=tmp_path/'separate';monkeypatch.setenv(own.WITNESS_ENV,str(witness))
    body={'schema':'tukuyo.g4.learned/1','templates':{},'sha256':hashlib.sha256(b'{}').hexdigest()}
    r=process(d,'runtime_store.save(d,'+repr(body)+')',point);assert r.returncode==-9,r.stderr
    assert (d/tx.TAG/'PREPARED.json').is_file()
    for setting in (None,str(tmp_path/'different')):
        if setting is None:monkeypatch.delenv(own.WITNESS_ENV)
        else:monkeypatch.setenv(own.WITNESS_ENV,setting)
        with pytest.raises(ValueError,match='DESTINATION'):tx.recover(d)
        assert (d/tx.TAG/'PREPARED.json').is_file()
    monkeypatch.setenv(own.WITNESS_ENV,str(witness))
    r=process(d,'print(tx.recover(d))');assert r.returncode==0,r.stderr
    assert own.witnessed(d)=={'learned':1} and runtime_store.load(d)==body and whole.audit(d)['ok']
    file=own._witness_file(d);before=file.read_bytes();assert not tx.recover(d)['recovered'] and file.read_bytes()==before
    runtime_store.save(d,body);assert own.witnessed(d)=={'learned':2}

def keep(d,k,q='q'):
    s=growth.Unread(d) if k=='unread' else hindsight.Unresolved(d)
    if k=='unread':s.keep(q,'key','other','UNKNOWN',None)
    else:s.keep(q,'key',{'one':'4','two':'5'},'DISAGREE')
    return s

@pytest.mark.parametrize('kind',['unread','unresolved'])
def test_legacy_and_counter(d,kind):
    obj=keep(d,kind);o=obj.load()
    # Produce a genuine v1-format record; anchor its exact bytes before upgrading.
    o.pop('counter_format',None);o['sha256']=own.body_sha(o['entries']);o['signed']=own.sign(d,kind,o['sha256'])
    obj.p.write_text(json.dumps(o))
    from tukuyo_v977 import whole_state as w
    # Seed the old-format fixture through v4's own sync in its separate test, or explicitly set its signed Whole binding.
    env=json.loads(w.state_path(d).read_text());payload=env['payload'];payload['component_hashes']['g4_'+kind]=own._file_sha(obj.p)
    w.state_path(d).write_bytes(w.canon(w._sign(d,payload)))
    assert obj.load()['next']==2
    keep(d,kind,'next question');w.sync(d);assert obj.load()['next']==3
    valid=obj.p.read_bytes();changed=json.loads(valid);changed['next']+=1;obj.p.write_text(json.dumps(changed))
    with pytest.raises(ValueError):obj.load()
    obj.p.write_bytes(valid);assert obj.load()['next']==3

@pytest.mark.parametrize('kind',['unread','unresolved'])
def test_counter_range(tmp_path,kind):
    obj=keep(tmp_path,kind);o=obj.load()
    for value in (0,True,1,'2',2**63):
        invalid=dict(o,next=value);obj.p.write_text(json.dumps(invalid));before=obj.p.read_bytes()
        with pytest.raises(ValueError):keep(tmp_path,kind,'later')
        assert obj.p.read_bytes()==before

def test_multi_store_partial_witness(d,monkeypatch,tmp_path):
    monkeypatch.setenv(own.WITNESS_ENV,str(tmp_path/'external'))
    @tx.transactional()
    def save_pair(data):
        keep(data,'unread');keep(data,'unresolved')
    merge=own._merge_witness;seen=[]
    def interrupted(*args):
        if seen:raise OSError('witness unavailable after its first store')
        seen.append(args[2]);return merge(*args)
    with patch.object(own,'_merge_witness',interrupted),pytest.raises(OSError):save_pair(d)
    assert len(own.witnessed(d))==1
    r=process(d,'tx.recover(d)');assert r.returncode==0,r.stderr
    assert own.witnessed(d)=={'unread':1,'unresolved':1}
    assert growth.Unread(d).load()['next']==hindsight.Unresolved(d).load()['next']==2 and whole.audit(d)['ok']

def test_direct_note_retry(d,monkeypatch,tmp_path):
    monkeypatch.setenv(canon.ENV,str(tmp_path/'canon'))
    r=process(d,"canon.guard(d,'direct');canon.note(d,'direct')",'canon:after_line');assert r.returncode==-9
    f=canon.canon_file(d);original=f.read_bytes()
    assert canon.note(d,'direct')['n']==1 and f.read_bytes()==original
    assert not canon._receipt_path(d).exists() and canon.audit(d)['ok']
