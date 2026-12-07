"""v1022.9: the first step of safe self-modification (tukuyo_g4.self_code): only its own region, a static check, a trial
in processes of their own with limits, adopted only for a gain on its own record and no harm on the tests, taken back,
and a store changed by hand refused."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CAND=ROOT/'tools'/'self_modify_candidates'
sys.path.insert(0,str(ROOT/'src'))
from tukuyo_g4 import self_code as S
LIBRARY='A library has 45 picture books and 38 storybooks. How many books are there altogether?'

def cli(d,*a):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),*map(str,a)],
                     cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    return json.loads(p.stdout)

def test_the_static_step_refuses_what_reaches_the_system():
    want={'import_os':'IMPORT:os','dunder_escape':'ATTRIBUTE:__class__','writes_a_file':'NAME:open'}
    for name,why in want.items():assert why in S.static_check((CAND/f'{name}.py').read_text(encoding='utf-8')),name
    for name in ('kinds_of_a_thing_en','per_group_ja','loop_forever','eat_memory','wrong_reading_en','reads_nothing'):
        assert S.static_check((CAND/f'{name}.py').read_text(encoding='utf-8'))==[],name
    for src,why in (('import subprocess\ndef read(t):return None','IMPORT:subprocess'),('def read(t):return __import__("os")','NAME:__import__'),
                    ('def read(t):return getattr(t,"x")','NAME:getattr'),('x=1\nprint(x)\ndef read(t):return None','TOP_LEVEL:Expr'),
                    ('def other(t):return None','NO_READ_FUNCTION'),('def read(t):\n    global g\n    return None','GLOBAL'),
                    ('def read(t):return "__class__"','STRING:dunder'),('from os import path\ndef read(t):return None','IMPORT:os')):
        assert why in S.static_check(src),src

def test_the_trial_process_has_limits():
    assert S.run_reader((CAND/'loop_forever.py').read_text(encoding='utf-8'),['x'])[1]=='CPU_LIMIT'
    assert S.run_reader((CAND/'eat_memory.py').read_text(encoding='utf-8'),['x'])[1]=='MEMORY_LIMIT'
    out,fault=S.run_reader((CAND/'kinds_of_a_thing_en.py').read_text(encoding='utf-8'),[LIBRARY,'Tom has 3 apples.'])
    assert fault is None and out[0]['spec']['facts'][-1]['eq']=='total = first + second' and out[1]['spec'] is None

def test_propose_adopt_refuse_take_back_and_a_changed_store(tmp_path):
    d=tmp_path/'d';tests=tmp_path/'tests.json'
    assert cli(d,'init','--individual-id','SELF-CODE-T')['ok']
    assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'] is None           # it cannot read it: its own record keeps it
    tests.write_text(json.dumps([{'text':LIBRARY,'gold':'83'},{'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'}]),encoding='utf-8')
    r=cli(d,'self-code-propose',CAND/'protected_target.py','--name','p','--target','src/tukuyo_v977/whole_state.py','--tests',tests)
    assert r['decision']=='refused' and r['step']=='region'
    r=cli(d,'self-code-propose',CAND/'wrong_reading_en.py','--name','w','--tests',tests)
    assert r['decision']=='refused' and r['step']=='decide' and r['reasons']==['NEW_WRONG_ANSWERS:1']
    assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'] is None           # a refused change changes nothing it reads with
    r=cli(d,'self-code-propose',CAND/'kinds_of_a_thing_en.py','--name','kinds','--tests',tests)
    assert r['decision']=='adopted' and r['measure']['own_read_now']==1 and r['measure']['tests_changed']==0 and r['measure']['tests_new_wrong']==0
    s=cli(d,'g4-solve','--llm','off','--',LIBRARY);assert s['answer']=='83' and s['route']=='self'
    st=cli(d,'self-code-status');assert [x['name'] for x in st['active']]==['kinds'] and [h['decision'] for h in st['history']]==['refused','refused','adopted']
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
    # changed by hand (the seal made again; the signature cannot be): refused when read, reported by the whole audit
    store=d/'g4'/'self_code.json';good=store.read_bytes();o=json.loads(good);src=(CAND/'wrong_reading_en.py').read_text(encoding='utf-8')
    o['entries']['active'][0].update({'source':src,'sha256':S.source_sha(src)});o['seal']=S._seal(o['entries'])
    store.write_text(json.dumps(o,sort_keys=True),encoding='utf-8')
    assert 'SELF_CODE_NOT_ITS_OWN' in cli(d,'self-code-status')['error']
    assert 'COMPONENT_DRIFT:g4_self_code' in cli(d,'whole-audit')['errors']
    assert S.read(d,LIBRARY) is None
    store.write_bytes(good);assert cli(d,'whole-audit')['ok']
    tb=cli(d,'self-code-take-back');assert tb['ok'] and tb['active']==[]
    assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'] is None
    assert [h['decision'] for h in cli(d,'self-code-status')['history']]==['refused','refused','adopted','rolled_back']
    assert cli(d,'whole-audit')['ok'] and cli(d,'g4-audit')['ok']
