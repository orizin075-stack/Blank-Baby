"""From system, PYTHONPATH=src. Offline timing; includes CLI and full store checks."""
import json,os,sys,time,tempfile,shutil,subprocess
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'tests'))
from test_v1022_9_self_code import cli,LIBRARY
from tukuyo_g4 import growth
from tukuyo_v977 import whole_state as W

def seed(d,n):
    u=growth.Unread(d);o=u.load()
    for i in range(n):
        text=LIBRARY if i==n-1 else f'Unknown puzzle {i}: what is the hidden value?'
        o['entries'][u.entry_id(text)]=dict(text=text,key=growth._key(text),lang='en',first=i+1,last=i+1,met=1,why='other',reason='benchmark',parents=None)
    o['next']=n+1;u._save(o);W.sync(d)

def emit(**x):print(json.dumps(x),flush=True)
with tempfile.TemporaryDirectory() as td:
    base=Path(td)/'base'
    assert cli(base,'init','--individual-id','CAPACITY')['ok']
    for i,arg in enumerate(sys.argv[1:]):
        d=Path(td)/str(i);shutil.copytree(base,d);n=int(arg);seed(d,n)
        start=time.perf_counter()
        r=cli(d,'self-code-grow')
        elapsed=round(time.perf_counter()-start,4)
        emit(n=n,seconds=elapsed,decision=r.get('decision'),reason=r.get('reason') or r.get('error') or r.get('reasons'),measure=r.get('measure'))
        if r.get('decision')!='adopted':continue
        assert r['measure']['own_unread']==n and not r['measure']['tests_changed'] and not r['measure']['tests_new_wrong']
        if i==0 or n==25:
            q=LIBRARY.replace('45','31').replace('38','17')
            assert cli(d,'g4-solve','--llm','off','--',q)['answer']=='48'
            assert cli(d,'g4-solve','--llm','off','--',LIBRARY)['answer']=='83'
            report=growth.report(d)
            assert cli(d,'self-code-take-back')['ok']
            after=growth.report(d)
            assert cli(d,'g4-solve','--llm','off','--',q)['answer'] is None
            audits=[cli(d,cmd)['ok'] for cmd in ['whole-audit','g4-audit','soul-identity-audit']]
            assert all(audits)
            emit(n=n,unseen='48',grew=report['grew'],after_rollback=after['grew'],audits=audits)
