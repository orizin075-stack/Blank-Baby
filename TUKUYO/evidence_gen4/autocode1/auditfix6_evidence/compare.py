"""Run in a fresh Python process with the path to either version's system."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'src'))
from tukuyo_g4 import numbers as N, api
from tukuyo_g4.audit_semantics import issue
rows=[]
for s,exp in [('－５',['-5']),('−5万',['-50000']),('−三十円',['-30']),('−2割5分',['-25']),('−三分の一',['-1/3']),('12,34',[]),('１，２３',[]),('1,234,56',[]),('1.2.3',[]),('１．２．３',[]),('4/0',[]),('－４／０',[]),('零分の三',[]),('十十分の一',[]),('三分の二三',[]),('1,234.5',['2469/2']),('3/4',['3/4']),('二分の一',['1/2']),('5-3',['5','3']),('20%, 7',['20','7']),('4, 8, 12',['4','8','12'])]:
    actual=[str(n.value) for n in N.find(s)]
    rows.append(dict(input=s,expected=exp,actual=actual,match=actual==exp,diagnostic=issue(s)))
print(json.dumps(rows,indent=1,ensure_ascii=False))
