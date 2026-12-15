import json,sys,subprocess,tempfile
from pathlib import Path
system=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as td:
    def cli(*args):
        p=subprocess.run([sys.executable,'-B',str(system/'run_tukuyo.py'),'--runtime-trust-file',str(system.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',td,*args],capture_output=True,text=True,timeout=80,check=True)
        return json.loads(p.stdout)
    cli('init','--individual-id','INDEX4')
    rows=[]
    for r in map(json.loads,Path(__file__).with_name('final.jsonl').read_text().splitlines()):
        if r['id'] not in {'EN11','JA03','JA04','JA05','JA06','JA10'}:continue
        for cmd in ('think','g4-solve'):
            a=cli(cmd,'--llm','off','--',r['text']).get('answer')
            rows.append(dict(id=r['id'],command=cmd,answer=a,expected=r['expected'],matched=a==r['expected']))
    print(json.dumps(dict(results=rows,whole=cli('whole-audit')['ok'],soul=cli('soul-identity-audit')['ok']),indent=1))
