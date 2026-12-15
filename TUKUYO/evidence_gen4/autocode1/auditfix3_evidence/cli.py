import json,sys,tempfile,subprocess
from pathlib import Path
def run(system):
 with tempfile.TemporaryDirectory() as td:
    def cli(*args):
        p=subprocess.run([sys.executable,'-B',str(system/'run_tukuyo.py'),'--runtime-trust-file',str(system.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',td,*args],capture_output=True,text=True,timeout=120,check=True)
        return json.loads(p.stdout)
    assert cli('init','--individual-id','R19-FIX2-FRESH')['ok']
    result=[]
    legacy=[('小林は梨を7個持っています。佐藤は2個持っています。佐藤は何個持っていますか？','2'),('梨が7個あります。明日2個買う予定です。今何個ありますか？','7'),('1個60円の梨を3個買い、250円払いました。お釣りはいくらですか？','70'),('梨が7個あります。2個は買いませんでした。今何個ありますか？',None)]
    fixtures=json.loads((Path(__file__).resolve().parent.parent/'auditfix2_evidence/wording_before.json').read_text())
    for text,want in [(c['text'],c['expected']) for c in fixtures]+legacy:
        for cmd in ['g4-solve','think']:
            r=cli(cmd,'--llm','off','--',text)
            result.append(dict(command=cmd,question=text,expected=want,actual=r.get('answer'),reason=r.get('reason'),matched=str(r.get('answer'))==str(want)))
    return dict(results=result,whole=cli('whole-audit')['ok'],soul=cli('soul-identity-audit')['ok'])
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=1))
