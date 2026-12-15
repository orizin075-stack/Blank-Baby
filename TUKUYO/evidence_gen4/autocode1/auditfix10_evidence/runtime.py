import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_v1019 import init,run
for key in ('TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_LLM_REPLAY'):
    os.environ.pop(key,None)
cases=[
('Yesterday, Ani had 14 stamps. Today she received 9 stamps. How many stamps does Ani have today?','23'),
('Tom has 5 apples. He has 3 more apples than yesterday. How many apples did he have yesterday?','2'),
('Tom had 8 coins. He bought 4 coins. How many coins does she have now?',None),
('Yesterday, June had 4 cards. How many cards does June have today?',None)]
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)/'r'
    init(d,'READER10')
    for q,g in cases:
        for args in [('g4-solve',q,'--llm','off'),('think','--',q)]:
            r=run(d,*args)[0]
            print(json.dumps(dict(cmd=args[0],question=q,expected=g,value=r.get('answer'),reason=r.get('reason'),uncertain=r.get('uncertain'))),flush=True)
    for cmd in ('g4-audit','soul-identity-audit','whole-audit'):
        print(json.dumps(dict(cmd=cmd,ok=run(d,cmd)[0]['ok'])))
