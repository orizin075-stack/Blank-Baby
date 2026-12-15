import json,sys,subprocess,tempfile,os
from pathlib import Path
def run(system):
    with tempfile.TemporaryDirectory() as td:
        def call(*args):
            p=subprocess.run([sys.executable,'-B',str(system/'run_tukuyo.py'),'--runtime-trust-file',str(system.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',td,*args],capture_output=True,text=True,timeout=180)
            if p.returncode!=0:raise RuntimeError(p.stdout[-600:]+p.stderr[-350:])
            return json.loads(p.stdout)
        assert call('init','--individual-id','R19-AUDIT-FRESH')['ok']
        qs=[('Tom has 5 apples, including 3 red apples. How many apples does he have?','5'),('Tom has 5 apples. He may buy 3 apples tomorrow. How many apples will he have tomorrow?',None)]
        out=[]
        for q,expected in qs:
            r=call('g4-solve','--llm','off','--',q);assert r.get('answer')==expected,r
            out.append(dict(answer=r.get('answer'),reason=r.get('reason')))
        return dict(queries=out,whole=call('whole-audit')['ok'],soul=call('soul-identity-audit')['ok'])
if __name__=='__main__':
    r=run(Path(sys.argv[1]).resolve());assert r['whole'] and r['soul'];print(json.dumps(r))
