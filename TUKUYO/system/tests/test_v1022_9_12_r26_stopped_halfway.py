"""v1022.9.12 (r26): a command stopped halfway leaves an individual that can go on (evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md
section 7: found when the long-run tool was stopped by force 40 times; the r25 code failed these)."""
import json,os,re,shutil,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]

def cli(d,*a,**env_):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1',**env_}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),*map(str,a)],
                     cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    try:r=json.loads(p.stdout)
    except ValueError:r={'ok':False}
    return {**r,'rc':p.returncode}

@pytest.fixture(scope='module')
def born(tmp_path_factory):
    d=tmp_path_factory.mktemp('born')/'d'
    assert cli(d,'init','--individual-id','STOP-T')['ok'] and cli(d,'organism2-update','REST','--amount','0.1')['ok'] and cli(d,'realtime-start','--target-seconds','9999')['ok'];return d

def seq(d):return json.loads((d/'v1007'/'ORGANISM2_STATE.json').read_text())['seq']
def ticks(d):return len((d/'v1013'/'REALTIME_EVENTS.jsonl').read_text().splitlines())

@pytest.mark.parametrize('point,done',[('state:ORGANISM2_PENDING.json:mid_tmp',0),('state:ORGANISM2_PENDING.json:after_replace',1),('state:ORGANISM2_STATE.json:mid_tmp',1),
    ('state:ORGANISM2_STATE.json:after_replace',1),('organism2:between',1),('state:ORGANISM2_EVENTS.json:mid_tmp',1),('organism2:after_both',1)])
def test_the_body_stopped_halfway(born,tmp_path,point,done):
    d=tmp_path/'d';shutil.copytree(born,d);n=seq(d)
    assert cli(d,'organism2-update','COGNITIVE_WORK','--amount','0.1',TUKUYO_CRASH_POINT=point)['rc']==-9
    assert cli(d,'realtime-tick')['ok'] and seq(d)==n+done                                   # the very next record goes through
    assert cli(d,'organism2-audit')['ok'] and cli(d,'whole-audit')['ok'] and cli(d,'organism2-update','REST','--amount','0.1')['ok'] and seq(d)==n+done+1
    assert not list((d/'v1014'/'private').glob('*PENDING*'))

@pytest.mark.parametrize('point,done',[('realtime_event:mid_append',1),('realtime:after_event',1),('realtime:after_append',1)])
def test_the_record_stopped_halfway(born,tmp_path,point,done):
    d=tmp_path/'d';shutil.copytree(born,d);n=ticks(d)
    assert cli(d,'realtime-tick',TUKUYO_CRASH_POINT=point)['rc']==-9
    assert cli(d,'realtime-anchor-export','--out',tmp_path/'a.json')['ok']                    # what the long-run tool does first when it comes back
    assert cli(d,'realtime-tick')['ok'] and ticks(d)==n+done+1 and cli(d,'realtime-audit')['ok'] and cli(d,'whole-audit')['ok']

def test_what_the_stopped_command_did_not_name_is_not_signed(born,tmp_path):
    d=tmp_path/'d';shutil.copytree(born,d)
    assert cli(d,'realtime-tick',TUKUYO_CRASH_POINT='realtime:after_append')['rc']==-9
    p=d/'v1007'/'ORGANISM2_STATE.json';s=json.loads(p.read_text());s['energy']=99.0;p.write_text(json.dumps(s))    # changed by hand meanwhile
    r=cli(d,'whole-audit');assert not r['ok'] and any('organism2_state_v1007' in e for e in r['errors'])
    assert not cli(d,'whole-audit')['ok']                                                    # and it stays reported

def test_a_note_that_does_not_fit_is_dropped(born,tmp_path):
    from tukuyo_v1007 import organism2 as O
    d=tmp_path/'d';shutil.copytree(born,d);assert O.recover(d) is None
    s,b=(json.loads(O.state_path(d).read_text()),json.loads(O.events_path(d).read_text()))
    for note in ('{',json.dumps({'schema':O.PENDING}),json.dumps({'schema':O.PENDING,'state':{**s,'energy':100.0},'event':b['events'][-1]}),json.dumps([1])):
        O.pending_path(d).parent.mkdir(parents=True,exist_ok=True);O.pending_path(d).write_text(note);assert O.recover(d)['recovered'] is False and not O.pending_path(d).exists()
    assert (json.loads(O.state_path(d).read_text()),json.loads(O.events_path(d).read_text()))==(s,b)

def test_every_state_writer_replaces_the_file_whole():
    bad=[]
    for f in sorted((ROOT/'src').glob('tukuyo_v*/*.py'))+[ROOT/'src'/'tukuyo_common'/'journal.py']:
        t=f.read_text(encoding='utf-8')
        for m in re.finditer(r'^def _write\(p,\s*o[^)]*\):(.*(?:\n[ \t]+.*)?)',t,re.M):
            if '.write_bytes(' in m[1] or '.write_text(' in m[1]:bad.append(f.name)
    assert not bad and 'hp.write_text' not in (ROOT/'src'/'tukuyo_common'/'journal.py').read_text()

def test_the_lesson_of_the_long_run_is_taught_once(tmp_path):
    import realtime_life as R
    class L:                                                                              # the individual has lived it already: no command is run
        d=tmp_path;work=tmp_path
        def C(s,*a,**k):called.append(a);return {'ok':True,'answer':None,'_ms':0}
    called=[];who=json.loads((ROOT/'examples'/'inventory_course_ja.json').read_text())['teacher'];(tmp_path/'v977').mkdir()
    st={'gates':{'lesson_beat':3,'inventory_every':50,'checkpoint_every':50}};P=[{'id':'x','text':'1+1','gold':None}]
    r=R.one_beat(L(),3,P,{},st);assert r['lesson'] and any(a[0]=='dialogue-learn' for a in called)
    (tmp_path/'v977'/'SOUL_EVENTS.jsonl').write_text(json.dumps({'origin':'teacher','relation':who})+'\n');called.clear()
    r=R.one_beat(L(),3,P,{},st);assert r['lesson'] and r['lesson_lived_before_a_stop'] and not any(a[0]=='dialogue-learn' for a in called)
