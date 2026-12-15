"""End-to-end cost of four consecutive questions with automatic growth."""
import sys,tempfile,time,json
from pathlib import Path
sys.path.insert(0,str(Path('tests').resolve()))
from test_v1022_9_self_code import cli
Q='{} has {} comic books and {} textbooks. How many books does {} have {}?'
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'d'
    r=cli(d,'init','--individual-id','PERFORMANCE')
    assert r['ok']
    cases=[('Tara',14,15,'she','in all'),('Omar',27,9,'he','altogether'),('Hana',16,22,'she','in total'),('Haruto',8,17,'he','in all')]
    for case in cases:
        t=time.perf_counter()
        r=cli(d,'g4-solve','--llm','off','--auto-code','--',Q.format(*case))
        dt=time.perf_counter()-t
        answer=r.get('post_growth_answer',r.get('answer'))
        print(json.dumps(dict(text=Q.format(*case),answer=answer,expected=str(case[1]+case[2]),growth=r.get('self_code_growth',{}).get('decision'),seconds=dt)),flush=True)
        assert answer==str(case[1]+case[2])
    a=cli(d,'self-code-status')
    audits={k:cli(d,k)['ok'] for k in ('g4-audit','whole-audit','soul-identity-audit')}
    assert all(audits.values())
    print(json.dumps(dict(active=len(a['active']),trials=len(a['history']),audits=audits)))
