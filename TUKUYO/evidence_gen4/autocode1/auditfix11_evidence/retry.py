"""A manually proposed literal reader makes a pending example stale."""
import json,sys,tempfile
from pathlib import Path
from tukuyo_g4 import codegen as C
sys.path.insert(0,str(Path('tests').resolve()))
from test_v1022_9_self_code import cli
Q='Anna has 4 picture books and 8 storybooks. How many books does she have in total?'
with tempfile.TemporaryDirectory() as td:
    d=Path(td)/'person'
    assert cli(d,'init','--individual-id','RETRY')['ok']
    assert cli(d,'g4-solve','--llm','off','--',Q)['answer'] is None
    h=C.hypothesis(Q)
    source=d.parent/'literal.py'
    source.write_text(C.generate({**h,'pattern':h['literal']}))
    tests=d.parent/'tests.json'
    tests.write_text(json.dumps([dict(text=Q,gold='12'),dict(text=Q.replace('4 ','57 '),gold='65')]))
    literal=cli(d,'self-code-propose',source,'--name','literal','--tests',tests)
    assert literal['decision']=='adopted',literal
    first=cli(d,'self-code-grow')
    print(json.dumps(dict(first=first.get('decision'),reasons=first.get('reasons'),selection=first.get('selection'))),flush=True)
    assert first['reasons']==['NO_GAIN_ON_ITS_OWN_RECORD']
    again=cli(d,'self-code-grow')
    assert again['decision']=='skipped'
    new=Q.replace('Anna','Naomi').replace('4 ','43 ').replace('in total','in all')
    r=cli(d,'g4-solve','--llm','off','--auto-code','--',new)
    second=r['self_code_growth']
    assert second['selection']['retry_of']==first['record']
    assert second['decision']=='adopted' and r['post_growth_answer']=='51'
    history=cli(d,'self-code-status')['history']
    assert len(history)==3 and history[1]['sha256']==history[2]['sha256']
    assert history[2]['synthesis']==second['selection']
    audits={k:cli(d,k)['ok'] for k in ('g4-audit','soul-identity-audit','whole-audit')}
    assert all(audits.values())
    print(json.dumps(dict(unchanged=again['decision'],retry=second['decision'],selection=second['selection'],result=r['post_growth_answer'],measure=second['measure'],audits=audits)))
