"""r24: the real-time life with lessons over time (tools/realtime_life.py --teach-every): a plan of the offline teacher
curricula fixed at the start, each lesson lived once as one soul experience, the soul and its choice written in the
beats, and gate G8. A short run of the same code the 72-hour run uses."""
import json,os,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];TOOL=ROOT/'tools'/'realtime_life.py';sys.path.insert(0,str(ROOT/'tools'))
import realtime_life as R


def run_tool(*a):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in ('TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_CANON'):env.pop(k,None)
    cmd=[sys.executable,'-B',str(TOOL),*map(str,a)];anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    if anchor:cmd+=['--runtime-trust-file',anchor]
    p=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True,text=True,timeout=900)
    assert p.returncode==0,(a,p.stdout[-600:],p.stderr[-600:])
    return [json.loads(x) for x in p.stdout.splitlines() if x.startswith('{')]


def test_the_plan_is_the_curricula_in_a_fixed_order():
    a,b=R.lesson_plan(),R.lesson_plan()
    assert a==b and len(a)==54
    assert all(1<=len(ex)<=10 for _,_,ex in a)
    assert {t for _,t,_ in a}=={'planning','semantics','social_memory'}
    assert sum(len(ex) for _,_,ex in a)==sum(len(json.loads(p.read_text(encoding='utf-8'))['examples'])
                                             for p in (ROOT/'META'/'TEACHER_CURRICULA').glob('*.json') if 'feedback' not in p.name and 'manifest' not in p.name)


def test_lessons_over_time_and_gate_g8(tmp_path):
    keys=tmp_path/'witness';work=tmp_path/'work'
    p=subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'realtime_witness.py'),'keygen','--out-dir',str(keys)],capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    common=('--work',work,'--witness-key',keys/'realtime_witness.key','--witness-trust-file',keys/'realtime_witness.pub')
    opts=('--target-seconds',24,'--beat-seconds',1,'--lesson-beat',3,'--inventory-every',3,'--checkpoint-every',50,
          '--teach-every',2,'--teach-offset',1,'--teach-limit',4,'--reflect-every',6,'--soul-every',4)
    first=run_tool(*common,*opts,'--segment-seconds',8)
    assert first[-1]['finished'] is False
    st=json.loads((work/'life.json').read_text(encoding='utf-8'))
    assert [x['beat'] for x in st['lessons']]==[1,3,5,7] and 'G8_lessons_lived' in st['gates']['names']
    for x in st['lessons']:                                   # the plan's files, as their fingerprints say
        assert R.hashlib.sha256((work/'lessons'/f"{x['n']:03d}.json").read_text(encoding='utf-8').rstrip('\n').encode()).hexdigest()==x['sha256']
    out=run_tool(*common,'--segment-seconds',120)
    assert out[-1]['finished'] is True
    rep=json.loads((work/'report.json').read_text(encoding='utf-8'))
    assert rep['ok'],rep['gate']
    assert len(rep['gate'])==8 and rep['gate']['G8_lessons_lived']
    l=rep['lessons_over_time']
    assert l['planned']==l['lived']==l['ok']==4 and l['in_order'] and l['teachers_in_order']
    assert l['soul_events']==l['soul_events_from_teachers']==5 and l['soul_events_by_kind']=={'learning':5}
    assert l['soul_at_end']['themes']['teacher-dialogue']>0 and l['soul_by_hour'] and l['soul_by_hour'][0]['choose']['temper']
    assert rep['claim_boundary']['lessons'].startswith('offline teacher curricula')


def test_a_lesson_lived_before_a_stop_is_not_learned_again(tmp_path):
    """a stop from outside after the lesson but before its beat was written: the beat is lived again, the lesson is not"""
    keys=tmp_path/'witness';work=tmp_path/'work'
    subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'realtime_witness.py'),'keygen','--out-dir',str(keys)],capture_output=True,text=True,check=True)
    common=('--work',work,'--witness-key',keys/'realtime_witness.key','--witness-trust-file',keys/'realtime_witness.pub')
    run_tool(*common,'--target-seconds',30,'--beat-seconds',1,'--lesson-beat',100,'--inventory-every',100,'--checkpoint-every',100,
             '--teach-every',2,'--teach-offset',1,'--teach-limit',3,'--segment-seconds',6)
    rows=[json.loads(x) for x in (work/'beats.jsonl').read_text(encoding='utf-8').splitlines()]
    taught=[r for r in rows if 'teach' in r]
    assert taught,rows[-1]
    # as if the process had been killed right after the last lesson: its beat line is not there, the segment is open
    last=taught[-1];keep=[r for r in rows if r['beat']<last['beat']]
    (work/'beats.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in keep),encoding='utf-8')
    st=json.loads((work/'life.json').read_text(encoding='utf-8'));st['open_segment']=st['segments'].pop();st['anchors'].pop()
    (work/'life.json').write_text(json.dumps(st,ensure_ascii=False),encoding='utf-8')
    run_tool(*common,'--segment-seconds',120)
    rep=json.loads((work/'report.json').read_text(encoding='utf-8'))
    l=rep['lessons_over_time']
    assert last['teach']['n'] in l['lived_before_a_stop']
    assert l['soul_events_from_teachers']==l['planned'] and rep['gate']['G8_lessons_lived'],l
    assert rep['unplanned_stops']
