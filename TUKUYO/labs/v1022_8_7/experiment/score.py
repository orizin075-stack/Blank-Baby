"""Verify the acceptance gate; accepts one release's gate.py JSON. Nonzero on mismatch."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('--legacy',action='store_true');a=p.parse_args()
rows=json.loads(a.results.read_text(encoding='utf8'));data=Path(__file__).with_name('panel.txt').read_text(encoding='utf8').splitlines()
keys=[]
for i in range(0,45,9):
    src=data[i];queries=data[i+1:i+9]
    keys.extend([(src,'untrained',queries[0][1:]),(src,'exact',src)])
    keys.extend((src,'positive' if x[0]=='+' else 'negative',x[1:]) for x in queries)
assert sorted((v['origin'],v['mode'],v['query']) for v in rows)==sorted(keys)
def summary(mode):
    group=[v for v in rows if v['mode']==mode]
    return dict(n=len(group),transferred=sum(v['choice']=='patient_gain' and v['eligible']==2 for v in group),
                unchanged=sum(v['choice']=='fast_gain' and v['eligible']==0 for v in group))
r={k:summary(k) for k in ('positive','negative','untrained','exact')}
ok=(r['positive']['transferred']==0 if a.legacy else r['positive']['transferred']>=18)
ok=ok and r['negative']['unchanged']==20 and r['untrained']['unchanged']==5 and r['exact']['transferred']==5 and all(v['whole_audit'] and v['independent_replay'] for v in rows)
print(json.dumps(dict(pass_gate=ok,legacy=a.legacy,counts=r),indent=2))
raise SystemExit(0 if ok else 1)
