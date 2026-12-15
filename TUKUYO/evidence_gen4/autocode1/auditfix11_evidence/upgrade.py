"""Run from new system with the previous system directory as argument."""
import sys,json,subprocess,os,tempfile
from pathlib import Path
old=Path(sys.argv[1]).resolve()
new=Path.cwd()
def call(system,*args):
    env={k:v for k,v in os.environ.items() if not k.startswith('TUKUYO_')}
    env['PYTHONPATH']=str(system/'src')+os.pathsep+os.environ.get('PYTHONPATH','')
    p=subprocess.run([sys.executable,'-B','run_tukuyo.py','--runtime-trust-file',str(system.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',str(d),*args],env=env,cwd=system,text=True,capture_output=True,timeout=240)
    return json.loads(p.stdout)
Q='Anna has 4 picture books and 8 storybooks. How many books does she have in total?'
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'previous'
    assert call(old,'init','--individual-id','UPGRADE')['ok']
    assert call(old,'g4-solve','--llm','off','--auto-code','--',Q)['post_growth_answer']=='12'
    previous=call(old,'self-code-status')
    current=call(new,'self-code-status')
    assert previous['active']==current['active'] and previous['history']==current['history']
    print(json.dumps(dict(old=previous['release_revision'],new=current['release_revision'],same_history=True)),flush=True)
    assert call(new,'g4-solve','--llm','off','--',Q.replace('4 ','16 '))['answer']=='24'
    assert call(new,'self-code-take-back')['ok']
    r=call(new,'g4-solve','--llm','off','--auto-code','--',Q)
    assert r['answer'] is None and r['self_code_growth']['decision']=='skipped'
    audits={k:call(new,k)['ok'] for k in ('g4-audit','whole-audit','soul-identity-audit')}
    assert all(audits.values())
    print(json.dumps(dict(unseen=24,withdrawn='skipped',audits=audits)))
