"""Regression checks for the r19 audit; all test data is disposable."""
import json, os, subprocess, sys
from pathlib import Path
import pytest
from tukuyo_g4 import self_code as S
from tukuyo_v977 import startup_guard as G
ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def test_module_internals_are_not_exposed():
    src='import re\ndef read(t):\n    return {"exposed":str(re.enum)}'
    out,fault=S.run_reader(src,['sample'])
    assert fault is None and out==[{'error':'EXCEPTION:AttributeError'}]
    assert 'IMPORT_MEMBER:re.enum' in S.static_check('from re import enum\ndef read(t):return None')
    assert S.run_reader('import os\ndef read(t):return None',['x'])[1]=='STATIC_REFUSED'

@pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def test_safe_public_import_and_generator():
    src='from re import compile as rx\nfrom fractions import Fraction\ndef read(t):return {"v":str(Fraction(1,3)),"match":bool(rx("x").match(t))}'
    assert S.run_reader(src,iter(['x']))==([{'spec':{'v':'1/3','match':True}}],None)

@pytest.mark.parametrize('tests',[[],[{'text':'a'}],[{'text':'','gold':'1'}],{'text':'a','gold':'1'}])
def test_adoption_requires_tests(tmp_path,tests,monkeypatch):
    def no_trial(*a,**kw):pytest.fail('trial started without valid tests')
    monkeypatch.setattr(S,'_solve_in_sandbox',no_trial)
    r=S.propose(tmp_path,'def read(t):return None','new',tests=tests)
    assert r['decision']=='refused' and r['reasons']==['INDEPENDENT_TESTS_REQUIRED']
    assert S.status(tmp_path)['active']==[]

def test_duplicate_reader_name_refused(tmp_path,monkeypatch):
    src='def read(t):return None'
    o=S.Store(tmp_path).empty();o['entries']['active']=[{'source':src,'name':'same','sha256':S.source_sha(src)}];S.Store(tmp_path).save(o)
    r=S.propose(tmp_path,'def read(t):return {}','same',tests=[{'text':'x','gold':'1'}])
    assert r['reasons']==['NAME_ALREADY_ADOPTED']

def test_trial_timeout_and_cleanup(tmp_path,monkeypatch):
    base=tmp_path/'data';base.mkdir();td=tmp_path/'box';td.mkdir()
    monkeypatch.setattr(S,'_sandbox',lambda d:(td,base))
    def timeout(*a,**kw):raise subprocess.TimeoutExpired('trial',1)
    monkeypatch.setattr(S.subprocess,'run',timeout)
    assert S._solve_in_sandbox(base,['x'],None)=={'fault':'TRIAL_TIMEOUT'}
    assert not td.exists()

def test_trial_rejects_symlink(tmp_path):
    if os.name=='nt':pytest.skip('symlinks')
    data=tmp_path/'d';data.mkdir();other=tmp_path/'other';other.write_text('untouched');(data/'link').symlink_to(other)
    assert S._solve_in_sandbox(data,[],None)=={'fault':'TRIAL_COPY:ValueError'}
    assert other.read_text()=='untouched'

def test_verify_invalid_key_is_structured(tmp_path):
    key=tmp_path/'key';key.write_text('invalid key!')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'tools/verify_release.py'),str(ROOT),'--trusted-pubkey-file',str(key)],capture_output=True,text=True)
    assert p.returncode==1 and json.loads(p.stdout)['ok'] is False

def test_startup_refuses_manifest_traversal(tmp_path):
    data=tmp_path/'d';meta=data/'META';meta.mkdir(parents=True)
    (meta/'RELEASE_MANIFEST.json').write_text(json.dumps({'files':{'../outside':'0'}}))
    (meta/'RELEASE_RECEIPT.json').write_text('{}')
    with pytest.raises(ValueError,match='BADPATH'):G.verify_distribution(data)
