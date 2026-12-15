"""Linux: PYTHONPATH=src python -B ../auditfix10_evidence/bench.py"""
import ast, json, statistics, time, sys
from pathlib import Path
from tukuyo_g4 import api

def corpus():
    rows={}
    for p in sorted(Path('tests').glob('test_g4_reader*.py')):
        for a in ast.parse(p.read_text()).body:
            if not isinstance(a,ast.Assign) or not isinstance(a.targets[0],ast.Name):continue
            name=a.targets[0].id
            if not name.startswith(('READ','ABSTAIN')):continue
            try:items=ast.literal_eval(a.value)
            except ValueError:continue
            for item in items:
                if isinstance(item,str) and name.startswith('ABSTAIN'):rows[item]=None
                elif isinstance(item,tuple) and len(item)==2:rows[item[0]]=item[1]
    return list(rows.items())

def extra():
    for name,pron,item,n,k in [('Lia','she','beads',19,7),('Drew','he','coins',31,6),('Tom','he','apples',5,3),('Jin','she','pens',12,12)]:
        p=pron.title()
        other='he' if pron=='she' else 'she'
        now=f'How many {item} does {pron} have now?'
        past=f'How many {item} did {name} have yesterday?'
        old=f'{name} had {n} {item} yesterday.'
        cur=f'{name} has {n} {item}.'
        for text,expected in [
            (f'{old} {past}',n),
            (f'{old} {now}',None),
            (f'{old} {p} bought {k} {item} today. {now}',n+k),
            (f'{old} {p} sold {k} {item} today. {now}',n-k),
            (f'{old} {p} sold {k} {item} today. {past}',n),
            (f'{cur} {p} bought {k} {item} yesterday. {now}',n),
            (f'{cur} {p} sold {k} {item} yesterday. {past}',None),
            (f'{cur} {p} has {k} more {item} than yesterday. {past}',n-k),
            (f'{cur} {p} has {k} fewer {item} than yesterday. {past}',n+k),
            (f'{cur} {p} bought {k} {item}. How many {item} does {other} have now?',None),
            (f'{name} had {n} {item}. {p} sold {k} {item}. How many {item} does {other} have left?',None),
            (f'{name} had {n} {item}. {p} bought {k} {item}. {now}',n+k),
            (f'{name} had {n} {item}. {p} sold {k} {item}. {now}',n-k),
            (f'{cur} {p} has {k} more {item} than yesterday. {now}',n),
            (f'{old} {p} has {k} {item} today. {now}',k),
            (f'{old} {p} has {k} {item} today. {past}',n),
            (f'{cur} {p} has {k} more {item} than yesterday. How many {item} did Zoe have yesterday?',None),
            (f'{name} had {k} {item}. {p} has {n} {item} today. How many {item} does {other} have now?',None),
        ]:yield text,None if expected is None else str(expected)

def run(rows):
    result=[]
    for q,g in rows:
        r=api.solve(q,llm='off',learn=False)
        v=r['value']
        result.append([q,g,v,r['reason']])
    return result

if __name__=='__main__':
    cs=corpus() if sys.argv[1]=='base' else list(extra())
    first=run(cs)
    times=[]
    for _ in range(5):
        start=time.perf_counter();actual=run(cs);times.append(time.perf_counter()-start)
        assert first==actual
    counts=dict(correct=0,wrong=0,withheld=0,appropriate=0)
    for q,g,v,r in first:
        key=('appropriate' if g is None else 'withheld') if v is None else ('correct' if v==g else 'wrong')
        counts[key]+=1
    print(json.dumps(dict(n=len(cs),counts=counts,median=statistics.median(times),seconds=times,rows=first),ensure_ascii=False))
