import json,sys,argparse
from pathlib import Path
from fractions import Fraction as F
from policy import describe
from world19 import execute
def load(base):
    sys.path.insert(0,str((base/'TUKUYO_Inquiry_Bridge_1_8').resolve()))
    global lab,s
    import lab
    lab.load(base/'runtime');s=lab.soul
def get(d):
    return [x['report']['payload']['raw_evidence'] for x in s.pv.preflight(d)['bindings'] if x['report']['payload']['raw_evidence'].get('schema')=='method19']
def prior(d):
    return [(r['inspected'],r['diagnostic_bad']) for r in lab.history(d) if r['inspected'] and r['inputs']['task']=='dispatch']
def step(h,fees,policy,preview,actual):
    from bridge import sign,es,pv
    d=h/'individual';events=get(d);n=len(events);ks=s.reg(h)
    if not fees or set(fees)!=set(preview) or set(fees)!=set(actual) or any(type(f) is not int or not 0<=f<=100 for f in fees.values()):raise ValueError('offer')
    import re
    if policy not in ('adaptive','masked','simple','legacy','nohistory') or not 1<=len(fees)<=4 or any(not re.fullmatch('[A-Za-z0-9]{1,16}',k) or k in ('stage','preview') for k in fees) or any(type(v) is not bool for v in [*preview.values(),*actual.values()]):raise ValueError('INVALID_CASE')
    info=describe(prior(d),events,fees,policy)
    opts=[dict(id=k,signals={},themes=[],conflicts=[]) for k in sorted(info['scores'])]
    # Encode ordering monotonically; native threshold may abstain. Resolve ties by declared policy.
    vals={k:F(v) for k,v in info['scores'].items()};order=sorted(vals,key=lambda m:(vals[m],m=='keep',m.startswith('preview'),m));scale=max(1,len(order)-1)
    effects={k:{**{f:round(-1+2*j/scale,6) for f in pv.FIELDS if f!='bodily_cost'},'bodily_cost':0,'uncertainty':0} for j,k in enumerate(order)}
    ctx=f'method19:{n}';inputs=dict(n=n,fees=fees,policy=policy,estimate=info)
    aa=[sign(w,dict(schema=es.ASSESSMENT_SCHEMA,assessment_id=f'm19-{n}-{i}',observer_id=f'w-{i}',options_sha256=s.digest(opts),context_sha256=s.digest(ctx),measurement_kind='bounded_evaluator',evidence_sha256=s.digest([inputs,i]),effects_by_option=effects)) for i,(_,w,_) in enumerate(ks[:3])]
    row=es.deliberate(d,dict(schema=es.BUNDLE_SCHEMA,context=ctx,options=opts,assessments=aa))
    if row['chosen']!=info['best']:raise ValueError('native declined or diverged')
    path=h/'method19'/str(n);path.parent.mkdir(exist_ok=True);out=execute(path,n,fees,info,row['chosen'],preview,actual)
    raw=dict(schema='method19',inputs=inputs,**out)
    st=pv.load(d);ident=st['identity']['individual_id'];eff=lab.utility(not any(out['bad'].values()))
    report=sign(ks[0][2],dict(schema=pv.REPORT,report_id=f'm19-{n}',source_id='src-0',source_class='external_observation',environment_id='byte-lab-v1',measurement_kind='sensor_reading',individual_id=ident,policy_sha256=st['policy_sha256'],decision_sha256=row['decision_sha256'],chosen=row['chosen'],raw_evidence=raw,outcomes=eff))
    att=sign(ks[0][1],dict(schema=es.ATTESTATION_SCHEMA,attestation_id=f'm19-{n}',observer_id='w-0',decision_sha256=row['decision_sha256'],chosen=row['chosen'],measurement_kind='sensor_reading',evidence_sha256=pv.observer_evidence(report,'w-0'),source_kind='direct_observation',**eff,surprise=0,confidence=.9,note='local measurement and consumed file'))
    pv.attest(d,att,report);return raw
def audit(h):
    d=h/'individual';state=s.pv.preflight(d);rows=get(d)
    choices=[v for v in s.es.load(d)['decisions'] if v['context'].startswith('method19:')]
    bindings=[v['report'] for v in state['bindings'] if v['report']['payload']['raw_evidence'].get('schema')=='method19']
    import hashlib
    for n,(raw,choice,env) in enumerate(zip(rows,choices,bindings,strict=True)):
        x=raw['inputs'];info=describe(prior(d),rows[:n],x['fees'],x['policy'])
        assert x['n']==n and info==x['estimate'] and choice['chosen']==info['best'] and choice['decision_sha256']==env['payload']['decision_sha256']
        for j,a in enumerate(choice['assessment_envelopes']):assert a['payload']['evidence_sha256']==s.digest([x,j])
        path=h/'method19'/str(n);k=raw['target']
        for c,late in raw['bad'].items():
            f,=(path/c).glob('*/received')
            assert late==(f.parent.name=='slow') and hashlib.sha256(f.read_bytes()).hexdigest()==raw['hashes'][c]
        if k:
            pf,=(path/('stage' if raw['method']=='pin' else 'preview')).glob('*/payload')
            assert raw['signal']==(pf.parent.name=='slow')
            if raw['method']=='pin' and not raw['signal']:assert pf.samefile(next((path/k).glob('*/received')))
    return dict(identity=state['identity'],source=state['sources'][0]['certificate']['payload']['producer_public_key'],reports=bindings,whole=s.cli(d,'whole-audit')['ok'],replay=s.replay(d)['ok'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('home',type=Path);p.add_argument('cmd');p.add_argument('--case');a=p.parse_args();load(a.base)
    from commit19 import commit,owner_lock
    if a.cmd=='step':
        x=json.loads(a.case);out=commit(a.home,lambda h:step(h,x['fees'],x['policy'],x['preview'],x['actual']),x['n'],lambda h:len(get(h/'individual')))
    elif a.cmd=='audit':
        with owner_lock(a.home,False):out=audit(a.home)
    else:raise ValueError('cmd')
    print(json.dumps(out))
