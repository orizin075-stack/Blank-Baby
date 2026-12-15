"""Run from system; all teacher calls disabled."""
import json, os, sys, tempfile, pathlib, subprocess, time
from pathlib import Path
from tukuyo_g4 import codegen as C
os.environ.pop('TUKUYO_AUTO_CODE',None)
sys.path.insert(0,str(Path('tests').resolve()))
from test_v1022_9_self_code import cli
EN=C.REGRESSION[-1][0]
JA='1クラス28人のクラスが4クラスあります。全部で何人ですか。'
Q='Anna has 4 picture books and 8 storybooks. How many books does she have in total?'
def show(**kw):print(json.dumps(kw,ensure_ascii=False),flush=True)
def solve(d,t,auto=False):
    return cli(d,'g4-solve','--llm','off',*(['--auto-code'] if auto else []),'--',t)
def audits(d):
    a={k:cli(d,k)['ok'] for k in ('g4-audit','whole-audit','soul-identity-audit')}
    show(**a)
    assert all(a.values())
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'data'
    init=cli(d,'init','--individual-id','LEARNING-SELECTION')
    assert init['ok']
    show(revision=init['release_revision'])
    p=subprocess.run([sys.executable,'-B','run_tukuyo.py','--runtime-trust-file',os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'],'--data',str(d),'chat'],input='/exit\n',text=True,capture_output=True,check=True)
    show(chat=p.stdout.splitlines()[0])
    for t in [EN,EN,EN,JA,JA.replace('28','19'),JA.replace('28','22')]:
        assert solve(d,t)['answer'] is None
    c=cli(d,'g4-choose')
    show(chosen=c['domain'],scores=c['scores'],open=c['open'])
    g=cli(d,'self-code-grow')
    show(decision=g['decision'],hypothesis=g.get('hypothesis'),selection=g.get('selection'),measure=g.get('measure'))
    show(en=solve(d,EN)['answer'],ja=solve(d,JA)['answer'])
    audits(d)
    d=Path(td)/'generalize'
    assert cli(d,'init','--individual-id','TRANSFER')['ok']
    t=time.perf_counter()
    r=solve(d,Q,True)
    show(initial=r['answer'],voice=r['voice'],post=r.get('post_growth_answer'),post_voice=r.get('post_growth_voice'),elapsed=time.perf_counter()-t)
    for i,name in enumerate(('Mia','Sam','Tom','Julia','Eric','Alice','Bob','Emma','Ken','Lucy','Liam','Noah')):
        x=Q.replace('Anna',name).replace('4 ',str(15+i)+' ').replace('8 story','17 story').replace('in total',('in all','altogether','in total')[i%3])
        r=solve(d,x)
        show(name=name,expected=str(32+i),answer=r['answer'],route=r.get('route'))
    show(active=len(cli(d,'self-code-status')['active']))
    assert cli(d,'self-code-take-back')['ok']
    show(rollback=solve(d,Q,True).get('self_code_growth',{}).get('decision'),active=len(cli(d,'self-code-status')['active']))
    audits(d)
