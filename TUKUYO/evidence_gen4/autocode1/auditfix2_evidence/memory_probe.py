"""Run with historical and current src in separate processes and fresh data."""
import sys,tempfile,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from tukuyo_g4.memory import Memory
from tukuyo_g4.api import _same
def pair(a,b):return [dict(parent='p',answer=a),dict(parent='q',answer=b)]
with tempfile.TemporaryDirectory() as folder:
    m=Memory(folder);log={}
    for tag,a,b in [('decimal','1.5','15'),('newline_second','North Sea','North\nSea'),('newline_first','North\nSea','North Sea'),('unit_case','3 mW','3 MW'),('word_boundary','New York','NewYork'),('normal','Paris','Paris.')]:
        entry=m.remember(tag,pair(a,b))
        log[tag]=dict(consensus=_same(a,b),saved=bool(entry),reason=m.why)
    m.remember('value at 1.5?',pair('blue','blue'))
    log['unasked_question_recalled']=bool(m.recall('value at 15?'))
    print(json.dumps(log,ensure_ascii=False,indent=2))
