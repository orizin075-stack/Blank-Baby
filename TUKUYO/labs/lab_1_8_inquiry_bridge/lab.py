"""Functional experience bridge; local experiments only."""
import argparse,json,sys,hashlib
from pathlib import Path
from fractions import Fraction as F
from choice import plan
def sha(b):return hashlib.sha256(b).hexdigest()
def load(root):
    model,=root.glob('*/TUKUYO_Soul_Definition_Lab_1_1/model')
    sys.path[:0]=[str(model.resolve()),str(root.resolve())]
    global soul,service,utility
    import soul,service
    from bridge import utility
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,ensure_ascii=False))
def mapped(task):return {'dispatch':{'101':'parcel_west','110':'parcel_east'},'archive':{'110':'store_first','101':'store_second'}}[task]
def measure(d):
    src,=list(d.glob('*/ordinary'))+list(d.glob('*/test'))+list(d.glob('*/source'))
    dst,=list(d.glob('*/tick*/received'))+list(d.glob('*/slot*/received'))
    a,b=src.read_bytes(),dst.read_bytes()
    if a!=b:raise ValueError('readback')
    return dict(bad=dst.parent.name in ('tick2','slot2'),payload=sha(b),size=len(b))
def deliver(path,task,feature,n,world,bypass):
    if task=='dispatch':service.dispatch(path,n,tuple(map(int,feature)),'normal',world,bypass)
    else:
        # Different physical task: persist bytes to a primary slot (or journal if overflow).
        g=path/str(n);g.mkdir(parents=True);a=bytes.fromhex(sha(f'store:{n}'.encode()))*(2 if feature[0]=='1' else 1)
        (g/'source').write_bytes(a)
        caps={'mixed_A':{'101':64,'110':32},'mixed_B':{'101':32,'110':64},'overflow':{'101':32,'110':32}}
        if world in ('stale_A','stale_B'):
            lead=world[-1]
            if path.name!='probe':lead={'A':'B','B':'A'}[lead]
            world='mixed_'+lead
        directory=g/('slot1' if bypass or len(a)<=caps[world][feature] else 'slot2')
        directory.mkdir();(directory/'received').write_bytes((g/'source').read_bytes())
    return measure(path)
def history(d):
    st=soul.pv.preflight(d)
    return [v['report']['payload']['raw_evidence'] for v in st['bindings'] if v['report']['payload']['raw_evidence'].get('schema')=='TUKUYO.inquiry/1.8']
def step(h,task,offer,world,mask):
    from bridge import sign,es,pv
    m=mapped(task)
    if not isinstance(offer,dict) or not offer or any(k not in m or type(v) is not int or not 0<=v<=100 for k,v in offer.items()):raise ValueError('INVALID_OFFER')
    worlds={'dispatch':{'size','size_and_load','lane','load'},'archive':{'mixed_A','mixed_B','overflow','stale_A','stale_B'}}
    if world not in worlds[task]:raise ValueError('INVALID_WORLD')
    d=h/'individual';ks=soul.reg(h);old=history(d);n=len(old)
    native=[r for r in es.load(d)['decisions'] if r['context'].startswith('query18:')]
    if len(native)!=n:raise ValueError('UNFINISHED_ACTION')
    m=mapped(task);off={k:(m[k],v) for k,v in offer.items()};p,g=plan(old,off,mask)
    opts={m[k]:s for k,s in g.items()};opts['keep']=F(0)
    options=[dict(id=k,signals={},themes=[],conflicts=[]) for k in sorted(opts)]
    # Relative effects preserve expected utility order. Native Soul may still abstain.
    lo=min(opts.values());span=max(opts.values())-lo
    effects={k:{**{f:(round(float(2*(v-lo)/span-1),6) if span else 0) for f in pv.FIELDS if f!='bodily_cost'},'bodily_cost':0,'uncertainty':0} for k,v in opts.items()}
    ctx=f'query18:{n}:{task}';digest=soul.digest
    inputs=dict(n=n,task=task,offer=offer,mask=mask,belief={k:str(v) for k,v in p.items()},gain={k:str(v) for k,v in g.items()})
    aa=[sign(w,dict(schema=es.ASSESSMENT_SCHEMA,assessment_id=f'query18-{n}-{i}',observer_id=f'w-{i}',options_sha256=digest(options),context_sha256=digest(ctx),measurement_kind='bounded_evaluator',evidence_sha256=digest([inputs,i]),effects_by_option=effects)) for i,(_,w,_) in enumerate(ks[:3])]
    row=es.deliberate(d,dict(schema=es.BUNDLE_SCHEMA,context=ctx,options=options,assessments=aa))
    chosen=row['chosen']
    if chosen is None:raise ValueError('NATIVE_ABSTAIN_NO_EXTERNAL_ACTION')
    k=next((k for k in off if m[k]==chosen),None)
    path=h/'inquiry'/str(n);path.mkdir(parents=True)
    diag=deliver(path/'probe',task,k,n+4,world,False) if k else None
    cost=offer[k] if k else 0;routes={}
    for cond in sorted(off):
        protect=diag['bad'] if cond==k else (40*p[cond]>=12)
        fact=deliver(path/cond,task,cond,n+4,world,protect)
        cost+=12*int(protect)+40*int(fact['bad'])
        routes[cond]=dict(protect=protect,read=fact)
    raw=dict(schema='TUKUYO.inquiry/1.8',inputs=inputs,inspected=k,diagnostic_bad=diag['bad'] if diag else None,diagnostic=diag,routes=routes,cost=cost)
    state=pv.load(d);ident=state['identity']['individual_id'];eff=utility(not any(f['read']['bad'] for f in routes.values()))
    if chosen is None:raise ValueError('NATIVE_ABSTAIN')
    report=sign(ks[0][2],dict(schema=pv.REPORT,report_id=f'query18-{n}',source_id='src-0',source_class='external_observation',environment_id='byte-lab-v1',measurement_kind='sensor_reading',individual_id=ident,policy_sha256=state['policy_sha256'],decision_sha256=row['decision_sha256'],chosen=chosen,raw_evidence=raw,outcomes=eff))
    att=sign(ks[0][1],dict(schema=es.ATTESTATION_SCHEMA,attestation_id=f'query18-{n}',observer_id='w-0',decision_sha256=row['decision_sha256'],chosen=chosen,measurement_kind='sensor_reading',evidence_sha256=pv.observer_evidence(report,'w-0'),source_kind='direct_observation',**eff,surprise=0,confidence=.9,note='local bounded delivery or archive readback'))
    pv.attest(d,att,report)
    return dict(chosen=chosen,identity=ident,**raw)
def audit(h):
    d=h/'individual';records=history(d);nat=[r for r in soul.es.load(d)['decisions'] if r['context'].startswith('query18:')]
    if len(records)!=len(nat):raise ValueError('UNFINISHED_ACTION')
    for n,(r,nr) in enumerate(zip(records,nat)):
        dat=r['inputs'];assert dat['n']==n and nr['context']==f"query18:{n}:{dat['task']}"
        for i,a in enumerate(nr['assessment_envelopes']):assert a['payload']['evidence_sha256']==soul.digest([dat,i])
        k=r['inspected'];assert nr['chosen']==(mapped(dat['task'])[k] if k is not None else 'keep')
        path=h/'inquiry'/str(n);cost=0
        if k:
            assert measure(path/'probe')==r['diagnostic'] and r['diagnostic_bad']==r['diagnostic']['bad']
            cost+=dat['offer'][k]
        else:assert not (path/'probe').exists() and r['diagnostic_bad'] is None
        for c,v in r['routes'].items():
            assert measure(path/c)==v['read']
            cost+=12*int(v['protect'])+40*int(v['read']['bad'])
        assert cost==r['cost']
    return dict(n=len(records),whole=soul.cli(d,'whole-audit')['ok'],replay=soul.replay(d)['ok'],owner=soul.genesis(h))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('runtime',type=Path);a.add_argument('home',type=Path);a.add_argument('cmd',choices=['step','audit']);a.add_argument('--task',choices=['archive','dispatch'],default='dispatch');a.add_argument('--offer',default='{"101":4,"110":3}');a.add_argument('--world',default='size');a.add_argument('--mask',action='store_true');a.add_argument('--expected-step',type=int);a.add_argument('--stop',choices=['before','after']);v=a.parse_args();load(v.runtime)
    from commit import owner_lock,commit
    if v.cmd=='audit':
        with owner_lock(v.home,False):out=audit(v.home)
    else:out=commit(v.home,lambda h:step(h,v.task,json.loads(v.offer),v.world,v.mask),v.expected_step,lambda h:len(history(h/'individual')),v.stop)
    print(json.dumps(out))
