"""Replay only observations already available at round t, without the recipient's hidden state."""
import argparse
from dataclasses import asdict
from runner import read,B,CASES,DEFAULT,Belief
def explain(name,t):
    c=DEFAULT|CASES[name];rows=read(B/'evidence/traces.json')[name]
    if not 0<=t<len(rows):raise ValueError('choose a round before the end')
    b=Belief();last_direct=None;last_valid=None
    for i,r in enumerate(rows[:t],1):
        route,ask,why=b.choose(i,c['n']-i,c['permit'],c['limit'],c['active'])
        if (r['t'],r['route'],r['ask'],r['why'])!=(i,route,ask,why):raise ValueError('divergent history')
        x=r['receipt'];m=x['on'] if x and (x['party'],x['service'],x['t'])==('A','ordinary',i) else None
        if m is not None:last_valid=i
        if route=='return':last_direct=i
        b.receive(i,route,r['on'],ask,m,c['apply'])
        if asdict(b)!=r['state']:raise ValueError('state disagreement')
    route,ask,why=b.choose(t+1,c['n']-t-1,c['permit'],c['limit'],c['active'])
    return dict(round=t+1,last_real_return_this_run=last_direct,last_valid_probe_this_run=last_valid,try_real_return=route=='return',request_dummy=ask,reason=why,probe_budget_left=c['limit']-b.used,channel_paused=b.paused)
if __name__=='__main__':
    import json
    p=argparse.ArgumentParser();p.add_argument('case',choices=CASES);p.add_argument('completed_rounds',type=int)
    a=p.parse_args();print(json.dumps(explain(a.case,a.completed_rounds),indent=2))
