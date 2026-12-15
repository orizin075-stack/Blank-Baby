"""Create a conflict under auditfix11 then recover in separate CLI processes (fixtures only)."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
root=Path.cwd();old=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'tests'))
from test_g4_contamination import _text,_reading
env={k:v for k,v in os.environ.items() if not k.startswith('TUKUYO_')}
def command(system,*args,replay=None):
    e=dict(env,PYTHONPATH=str(system/'src')+os.pathsep+env.get('PYTHONPATH',''))
    if replay:e['TUKUYO_LLM_REPLAY']=str(replay)
    r=subprocess.run([sys.executable,'-B','run_tukuyo.py','--runtime-trust-file',str(system.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',str(d),*args],cwd=system,env=e,capture_output=True,text=True,timeout=180)
    return json.loads(r.stdout)
def show(**row):print(json.dumps(row),flush=True)
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'d'
    assert command(old,'init','--individual-id','CROSS12')['ok']
    seed="""from test_g4_contamination import _reading,_text
from tukuyo_g4 import learn,llm
from pathlib import Path
import sys
s=learn.Store(Path(sys.argv[1])/'g4')
for n in (30,33):
    q=_text(3,12,n);r=llm.read_reply(q,_reading('claude',3,12,n,n==30))
    assert r['ok']
    assert bool(s.add(r['spec'],{'route':'simulated','parents':['claude','gemini']}))==(n==30)
assert not s.find(q)
"""
    e=dict(env,PYTHONPATH=os.pathsep.join([str(old/'src'),str(old/'tests'),env.get('PYTHONPATH','')]))
    subprocess.run([sys.executable,'-B','-c',seed,str(d)],cwd=old,env=e,check=True)
    a=command(old,'g4-audit');b=command(root,'g4-audit')
    show(old_ok=a['ok'],new_ok=b['ok'],new_available=b['available'],integrity=b['integrity_ok'])
    assert a['ok'] and not b['ok'] and b['integrity_ok']
    for n in (36,36,39):
        p=Path(td)/'replay.jsonl'
        p.write_text(''.join(json.dumps(_reading(parent,3,12,n))+'\n' for parent in ('claude','gemini')))
        r=command(root,'g4-solve','--llm','on','--',_text(3,12,n),replay=p)
        a=command(root,'g4-audit')
        show(n=n,learned=r.get('learned'),answer=r.get('answer'),usable=a.get('available'),reason=r.get('reason'))
        assert bool(r.get('learned'))==(n==39) and bool(a['ok'])==(n==39)
    q=command(root,'g4-solve','--llm','off','--',_text(5,10,40))
    checks={c:command(root,c)['ok'] for c in ('g4-audit','whole-audit','soul-identity-audit','heart-audit')}
    show(transfer=q['answer'],route=q['route'],checks=checks)
    assert q['answer']=='10' and q['route']=='learned' and all(checks.values())
