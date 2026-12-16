"""r22: the whole audit of the canon goes on from the signed mark of the last one (canon/private/AUDIT_MARK.json), and
says the same as an audit of every line; a mark is used only while the canon still begins with exactly the bytes it
names, and only the individual's own mark of this canon. A change in the lines the mark covers is found as before."""
import json,os,shutil,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from tukuyo_v1022 import canon as C


def _cli(canon,d,*a):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_LLM','TUKUYO_CANON','TUKUYO_G4_WITNESS'))}
    env.update(PYTHONDONTWRITEBYTECODE='1',TUKUYO_CANON=str(canon))
    cmd=[sys.executable,'-B',str(ROOT/'run_tukuyo.py')];anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    if anchor:cmd+=['--runtime-trust-file',anchor]
    p=subprocess.run(cmd+['--data',str(d),*a],cwd=ROOT,env=env,capture_output=True,text=True,timeout=300)
    return json.loads(p.stdout)


@pytest.fixture
def life(tmp_path,monkeypatch):
    canon=tmp_path/'canon';d=tmp_path/'a'
    assert _cli(canon,d,'init','--individual-id','MARK-TEST')['ok'];assert _cli(canon,d,'organism2-init')['ok']
    monkeypatch.setenv('TUKUYO_CANON',str(canon))
    grow(d,12)
    return d


def grow(d,n):
    f=C.canon_file(d)
    for _ in range(n):
        with C._Lock(f):
            ls=C._lines(f,(C._pub(d),'last'),C._identity(d));C._append(d,f,ls,'turn',command='g4-solve')


def audit(d):
    C._LINES_SEEN.clear();return C.audit(d)


def same(a,b):
    return {k:a.get(k) for k in ('ok','state','lines','kinds','errors')}=={k:b.get(k) for k in ('ok','state','lines','kinds','errors')}


def test_the_audit_goes_on_from_its_mark_and_says_the_same(life):
    a=audit(life);assert a['ok'] and a['checked']['lines_taken_from_the_last_audit']==0 and a['checked']['mark']['n']==a['lines']
    grow(life,5)
    b=audit(life);assert b['ok'] and b['checked']=={'lines_taken_from_the_last_audit':a['lines'],'lines_checked_now':5,'mark':{'n':a['lines']+5,'bytes':b['checked']['mark']['bytes']}}
    os.remove(C.mark_path(life));c=audit(life)
    assert c['checked']['lines_taken_from_the_last_audit']==0 and same(b,c)


def _edit_line(d,i,fn):
    f=C.canon_file(d);lines=f.read_text(encoding='utf-8').splitlines(keepends=True)
    lines[i]=fn(lines[i]);f.write_text(''.join(lines),encoding='utf-8')


def test_a_changed_line_under_the_mark_is_found(life):
    assert audit(life)['ok']
    _edit_line(life,3,lambda x:x.replace('"g4-solve"','"g4-solvf"'))
    r=audit(life)
    assert not r['ok'] and r['errors']==['CANON_NOT_ITS_OWN']


def test_a_mark_changed_is_not_used(life):
    a=audit(life);p=C.mark_path(life);env=json.loads(p.read_text());env['payload']['n']+=0;env['payload']['bytes']-=1
    p.write_text(json.dumps(env))
    b=audit(life);assert b['checked']['lines_taken_from_the_last_audit']==0 and same(a,b)


def test_the_mark_of_another_individual_is_not_used(life,tmp_path,monkeypatch):
    a=audit(life)
    other_canon=tmp_path/'canon2';o=tmp_path/'o'
    assert _cli(other_canon,o,'init','--individual-id','MARK-OTHER')['ok'];assert _cli(other_canon,o,'organism2-init')['ok']
    monkeypatch.setenv('TUKUYO_CANON',str(other_canon));grow(o,3);assert audit(o)['ok']
    monkeypatch.setenv('TUKUYO_CANON',str(tmp_path/'canon'))
    shutil.copy(C.mark_path(o),C.mark_path(life))
    b=audit(life);assert b['checked']['lines_taken_from_the_last_audit']==0 and same(a,b)


def test_a_canon_cut_short_is_checked_whole(life):
    assert audit(life)['ok']
    f=C.canon_file(life);lines=f.read_text(encoding='utf-8').splitlines(keepends=True);f.write_text(''.join(lines[:-2]),encoding='utf-8')
    r=audit(life);os.remove(C.mark_path(life)) if C.mark_path(life).exists() else None;full=audit(life)
    assert r['checked']['lines_taken_from_the_last_audit']==0 and same(r,full)


def test_a_copy_left_behind_writes_no_mark(life,tmp_path):
    shutil.copytree(life,tmp_path/'copy');grow(life,1)
    if C.mark_path(tmp_path/'copy').exists():os.remove(C.mark_path(tmp_path/'copy'))
    r=audit(tmp_path/'copy')
    assert r['state']=='BEHIND' and not r['ok'] and 'mark' not in r['checked'] and not C.mark_path(tmp_path/'copy').exists()
