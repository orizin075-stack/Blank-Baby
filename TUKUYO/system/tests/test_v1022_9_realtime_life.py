"""v1022.9 real-time gate: tools/realtime_life.py lives an individual in real time across processes and checks it.

A short run (seconds, not a day) of the same code the 24-hour run uses: two segments, a lesson, checkpoints, an outside
witness, anchors, and the seven gates."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];TOOL=ROOT/'tools'/'realtime_life.py'

def run_tool(*a):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in ('TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_CANON'):env.pop(k,None)
    cmd=[sys.executable,'-B',str(TOOL),*map(str,a)];anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    if anchor:cmd+=['--runtime-trust-file',anchor]
    p=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    assert p.returncode==0,(a,p.stdout[-600:],p.stderr[-600:])
    return [json.loads(x) for x in p.stdout.splitlines() if x.startswith('{')]

def test_realtime_life_two_segments_and_the_gates(tmp_path):
    keys=tmp_path/'witness';work=tmp_path/'work'
    p=subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'realtime_witness.py'),'keygen','--out-dir',str(keys)],capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    common=('--work',work,'--witness-key',keys/'realtime_witness.key','--witness-trust-file',keys/'realtime_witness.pub')
    first=run_tool(*common,'--target-seconds',14,'--beat-seconds',1,'--segment-seconds',5,'--lesson-beat',2,'--inventory-every',2,
                   '--checkpoint-every',3)
    assert first[-1]['finished'] is False
    st=json.loads((work/'life.json').read_text(encoding='utf-8'))
    assert [x['name'] for x in st['anchors']]==['start','segment_01'] and all(x['ok'] for x in st['anchors'])
    out=run_tool(*common,'--segment-seconds',60)
    assert out[-1]['finished'] is True
    rep=json.loads((work/'report.json').read_text(encoding='utf-8'))
    assert rep['ok'],rep['gate']
    assert all(rep['gate'].values()) and len(rep['gate'])==7
    assert rep['realtime_audit']['externally_anchored_complete'] and rep['realtime_audit']['external_witness_elapsed_seconds']>=14
    assert len(rep['segments'])==2 and rep['anchors'][-1]['name']=='end' and all(rep['anchors_in_final_record'])
    assert rep['lesson']['beat']==2 and rep['lesson']['after_all_46'] and all(x!='46' for x in rep['lesson']['before'])
    assert rep['answers']['new_wrong']==[] and rep['answers']['changed_when_it_came_back']==[]
    assert not (work/'witness'/'realtime_witness.key').exists()          # the witness key stays outside the work
    again=run_tool(*common)
    assert again[-1].get('finished') is True                             # a finished run is not lived again

def test_an_unplanned_stop_is_recorded_and_the_run_goes_on(tmp_path):
    keys=tmp_path/'witness';work=tmp_path/'work'
    subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'realtime_witness.py'),'keygen','--out-dir',str(keys)],check=True,capture_output=True)
    common=('--work',work,'--witness-key',keys/'realtime_witness.key','--witness-trust-file',keys/'realtime_witness.pub',
            '--target-seconds',12,'--beat-seconds',1,'--lesson-beat',2,'--inventory-every',2,'--checkpoint-every',3)
    run_tool(*common,'--segment-seconds',4)
    # as if the next segment had been killed from outside while it wrote a beat line
    st=json.loads((work/'life.json').read_text(encoding='utf-8'))
    st['open_segment']={'pid':1,'start_utc':'2026-12-07T00:00:00Z','first_beat':len((work/'beats.jsonl').read_text().splitlines())}
    (work/'life.json').write_text(json.dumps(st),encoding='utf-8')
    with (work/'beats.jsonl').open('ab') as f:f.write(b'{"beat": 99, "tor')
    out=run_tool(*common,'--segment-seconds',60)
    assert out[-1]['finished'] is True
    rep=json.loads((work/'report.json').read_text(encoding='utf-8'))
    assert rep['ok'],rep['gate']
    assert len(rep['unplanned_stops'])==1 and rep['unplanned_stops'][0]['torn_beat_bytes_cut']==len(b'{"beat": 99, "tor')
    names=[x['name'] for x in rep['anchors']]
    assert names[:3]==['start','segment_01','resume_01'] and names[-1]=='end' and all(rep['anchors_in_final_record'])
    assert 'open_segment' not in json.loads((work/'life.json').read_text(encoding='utf-8'))

def test_kills_from_outside_leave_the_individual_whole(tmp_path):
    p=subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'realtime_kill_test.py'),'--work',str(tmp_path/'k'),'--kills','3',
                      '--target-seconds','30','--seed','7',
                      *(['--runtime-trust-file',os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']] if os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR') else [])],
                     cwd=ROOT,capture_output=True,text=True,timeout=900,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    r=json.loads(p.stdout)
    assert r['ok'],r
    assert r['kills_done']==3 and r['unplanned_stops_recorded']==3 and r['resume_anchors']==3

def test_realtime_life_uses_development_problems_only():
    sys.path.insert(0,str(ROOT/'tools'))
    import realtime_life
    from private_eval_sets import HELD_OUT_3
    texts={p['text'] for p in realtime_life.pool()}
    assert len(texts)==480
    assert not texts&{t for lang in HELD_OUT_3.values() for t,_ in lang}
