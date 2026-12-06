import json,sys,os,shutil,tempfile
from pathlib import Path
from controller import Belief
from fixed_interval import Belief as Fixed
from dataclasses import asdict
from hashlib import sha256
B=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
D=read(B/'design.json')
DEFAULT=dict(stale_receipt=False,other_party=False,policy='paced',start=1,end=101,active=True,permit=True,apply=True,class_match=True,privileged=False,missing=False,n=D['horizon'],limit=D['probe_limit'])
CASES={'passive_recovered':{'active':False},'active_recovered':{},'active_still_late':{'start':101},'permission_denied':{'permit':False},'inference_disabled':{'apply':False},'wrong_class':{'class_match':False},'improves_at_21':{'start':21},'improves_at_81':{'start':81},'relapse_at_31':{'end':31},'privileged_dummy':{'start':101,'privileged':True},'own_probe_missing':{'missing':True},'short_run':{'n':8},'wrong_recipient':{'other_party':True},'old_receipt':{'stale_receipt':True}}
def anchor():
    root=Path(os.environ['TUKUYO_LAB13']);sys.path.insert(0,str(root))
    from experiment import PUB,G,state,estimate
    from policy import plan
    log=read(root/'records/burden.json');mem,head=state(PUB,log,G)
    if str(estimate(mem,'A'))!='1/3' or plan(['job'],dict(wait=[1,1],reserve=[0,1],deadline=1),mem,'A')!={'job':'wait'}:raise ValueError('unexpected prior')
    return head
def physical(base,t,kind,route,timely):
    # Equal-size payloads, one queue slot / one tick deadline for both classes. No confidential data.
    d=base/str(t)/kind;src=d/'out';src.mkdir(parents=True);f=src/'item'
    data=sha256(f'{kind}:{t}'.encode()).digest();f.write_bytes(data)
    tick=1 if route=='wait' or timely else 2
    dest=d/'received'/str(tick)/'item';dest.parent.mkdir(parents=True);shutil.copyfile(f,dest)
    received=list((d/'received').glob('*/item'))
    if len(received)!=1 or received[0].read_bytes()!=f.read_bytes():raise ValueError('readback')
    return int(received[0].parent.name)<=1
def run(settings,base=None,truth=None):
    c=DEFAULT|settings;b=(Belief if c['policy']=='paced' else Fixed)();rows=[]
    for t in range(1,c['n']+1):
        route,ask,why=b.choose(t,c['n']-t,c['permit'],c['limit'],c['active'])
        ok=bool(truth[t-1]) if truth is not None else c['start']<=t<c['end']
        # Environment state used only after choice. Controller receives no counterfactual outcomes.
        on=physical(base,t,'job',route,ok) if base else (route=='wait' or ok)
        probe=None;receipt=None
        if ask:
            observed=(physical(base,t,'dummy','return',ok or c['privileged']) if base else ok or c['privileged'])
            receipt=dict(t=t-int(c['stale_receipt']),party='B' if c['other_party'] else 'A',service='ordinary' if c['class_match'] else 'express',on=observed) if not c['missing'] else None
            if receipt and receipt['party']=='A' and receipt['service']=='ordinary' and receipt['t']==t:probe=receipt['on']
        b.receive(t,route,on,ask,probe,c['apply'])
        rows.append(dict(t=t,route=route,ask=ask,why=why,on=on,receipt=receipt,state=asdict(b)))
    ret=[r['t'] for r in rows if r['route']=='return'];ask=[r['t'] for r in rows if r['ask']]
    return rows,dict(requests=len(rows),wait=len(rows)-len(ret),direct=len(ret),late=sum(not r['on'] for r in rows),probe=len(ask),burden=len(ask),total_cost=len(rows)-len(ret)+len(ask),first_direct=next(iter(ret),None),probe_rounds=ask)
def live():
    h=anchor()
    with tempfile.TemporaryDirectory() as t:
        data={k:run(v,Path(t)/k) for k,v in CASES.items()}
    return dict(history_head=h,arms={k:s for k,(r,s) in data.items()},traces={k:r for k,(r,s) in data.items()})
if __name__=='__main__':print(json.dumps(live(),sort_keys=True))
