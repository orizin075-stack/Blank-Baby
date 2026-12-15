"""Abrupt exit at start of probation. Same injection in both versions, then public CLI restart."""
from pathlib import Path
import tempfile,sys,json,os,subprocess,signal
root=Path.cwd()
sys.path.insert(0,str(root/'tests'))
from test_v1022_9_self_code import cli,LIBRARY
from tukuyo_g4 import self_code as S,codegen
if len(sys.argv)>1:
    original=S._solve_in_sandbox
    calls=[]
    def intercept(*args,**kw):
        calls.append(True)
        if len(calls)==3:os.kill(os.getpid(),signal.SIGKILL)
        return original(*args,**kw)
    S._solve_in_sandbox=intercept
    codegen.grow(Path(sys.argv[1]))
    sys.exit(5)
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'person'
    assert cli(d,'init','--individual-id','INTERRUPT')['ok']
    assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'] is None
    assert cli(d,'whole-audit')['ok']
    p=subprocess.run([sys.executable,'-B',__file__,str(d)],timeout=240)
    assert p.returncode==-9
    live=(d/'g4/self_code.json').exists()
    status=cli(d,'self-code-status')
    res=dict(exit=p.returncode,store_before_restart=live,active=status.get('active'),error=status.get('error'),whole=cli(d,'whole-audit')['ok'],soul=cli(d,'soul-identity-audit')['ok'])
    print(json.dumps(res),flush=True)
    if not live:
        assert res['whole'] and res['soul'] and res['active']==[]
        assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer'] is None
        p=subprocess.run([sys.executable,'-B','run_tukuyo.py','--runtime-trust-file',os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'],'--data',str(d),'self-code-grow'],env={**os.environ,'TUKUYO_CRASH_POINT':'lineage:after_prepare'},timeout=240)
        assert p.returncode==-9
        status=cli(d,'self-code-status')
        assert len(status['active'])==len(status['history'])==1
        assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer']=='83'
        assert all(cli(d,cmd)['ok'] for cmd in ('whole-audit','g4-audit','soul-identity-audit'))
        print(json.dumps(dict(after_prepare_exit=-9,active=1,history=1,answer='83',audits=True)))
