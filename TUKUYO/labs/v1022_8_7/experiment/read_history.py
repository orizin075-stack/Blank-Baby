"""Read-only replay for existing origin-bound individuals."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('system',type=Path);p.add_argument('anchor',type=Path);p.add_argument('roots',nargs='+',type=Path);a=p.parse_args()
def fingerprint(d):
    h=hashlib.sha256()
    for f in sorted(d.rglob('*')):
        if f.is_file():
            h.update(f.relative_to(d).as_posix().encode());h.update(b'\0');h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()
rows=[]
for root in a.roots:
    old=fingerprint(root)
    v=json.loads(subprocess.check_output([sys.executable,'-B',str(a.system/'tools/v1022_7_9_experience_verifier.py'),'--data',str(root)]))
    whole=json.loads(subprocess.check_output([sys.executable,'-B',str(a.system/'run_tukuyo.py'),'--runtime-trust-file',str(a.anchor),'--data',str(root),'whole-audit']))
    new=fingerprint(root)
    row=dict(sample=root.name,before=old,after=new,unchanged=old==new,strict_decisions=v['strict_decisions_replayed'],replayed=v['ok'],whole=whole['ok'])
    rows.append(row)
print(json.dumps(rows,indent=2))
raise SystemExit(0 if all(r['unchanged'] and r['replayed'] and r['whole'] for r in rows) else 1)
