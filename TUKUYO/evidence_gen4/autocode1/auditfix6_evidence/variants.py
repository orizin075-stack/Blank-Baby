"""Deterministic generated boundary checks; this is a tokenizer test, not a language benchmark."""
import sys,json
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'src'))
from tukuyo_g4 import numbers as n
cases=[]
for i in range(1,21):
    for literal,value,why in [
        (f'－{i}万',-i*10000,None),(f'−{i}割5分',-(10*i+5),None),
        (f'−{i}/8',Fraction(-i,8),None),(f'{i}分の零',0,None),
        (f'{i},012',1000*i+12,None),(f'{i},01',None,'MALFORMED_GROUPING'),
        (f'{i}.4.5',None,'MALFORMED_DECIMAL'),(f'{i} / 0.0',None,'ZERO_DENOMINATOR')]:
        text=f'値：{literal}。';tokens=n.find(text);issue=n.notation_issue(text)
        ok=([x.value for x in tokens]==([] if value is None else [value]) and issue==why and
            all(text[x.start:x.end]==literal==x.raw for x in tokens))
        cases.append((literal,ok))
print(json.dumps({'tested':len(cases),'passed':sum(ok for _,ok in cases),'failures':[s for s,ok in cases if not ok]},ensure_ascii=False))
