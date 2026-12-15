"""LLM-free public entry points, separate new individual for each version."""
from pathlib import Path
import json,subprocess,sys,tempfile
s=Path(sys.argv[1]).resolve()
cases=[('12,34','There are 12,34 apples. How many apples?',None),
       ('decimal','There are 1.2.3 apples. How many apples?',None),
       ('zero','There are 5/0 apples. How many apples?',None),
       ('jzero','零分の三個のりんごがあります。全部で何個？',None),
       ('jbad','三分の二三個のりんごがあります。全部で何個？',None),
       ('plain','Rita has 19 pears. How many pears does she have?','19'),
       ('math','8 - 3','5')]
with tempfile.TemporaryDirectory() as d:
    def call(*a):
        return json.loads(subprocess.check_output([sys.executable,'-B',str(s/'run_tukuyo.py'),'--runtime-trust-file',str(s.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',d,*a],text=True,timeout=120))
    call('init','--individual-id','DIGITTEST')
    rows=[]
    for name,q,w in cases:
        for c in ('g4-solve','think'):
            r=call(c,'--llm','off','--',q);ans=r.get('answer')
            rows.append(dict(case=name,command=c,text=q,expected=w,answer=ans,reason=r.get('reason'),match=(w is None and ans is None or w is not None and str(ans)==w)))
    print(json.dumps(dict(rows=rows,whole=call('whole-audit')['ok'],soul=call('soul-identity-audit')['ok']),ensure_ascii=False,indent=1))
