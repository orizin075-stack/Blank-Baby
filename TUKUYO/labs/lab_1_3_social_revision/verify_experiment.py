"""Independent small-state optimization oracle and signed trajectory/behavioral contrasts."""
from experiment import *
from order_check import orders
import itertools,copy
def finite():
    states=feasible=0
    histories=[{}, {'A':[[0,1]]},{'A':[[0,1]]*4},{'A':[[1,2]]*4},{'A':[[0,1],[1,1],[1,1],[1,1]]}]
    for mem,n,w,s,late in itertools.product(histories,range(5),range(3),range(3),(False,True)):
        pr=estimate(mem,'A');ids=list(map(str,range(n)));settings=dict(wait=[w,2 if late else 1],reserve=[s,1],deadline=1)
        ans=plan(ids,settings,mem,'A');out=[ans[i] for i in ids]
        def utility(seq):
            return sum((6*pr if x=='return' else 5 if x=='wait' else 4 for x in seq),Fraction(0))
        scores=[]
        for seq in itertools.product(('wait','return','reserve'),repeat=n):
            if seq.count('wait')>(0 if late else w) or seq.count('reserve')>s:continue
            scores.append(utility(seq))
        require(utility(out)==max(scores),'NONOPTIMAL');states+=1;feasible+=len(scores)
    return dict(states=states,assignments=feasible)
def audit_records(log,label):
    # Reconstruct independently which IDs entered the downstream experiment, route capacities,
    # and whether each should physically arrive by the given deadline in this fixture.
    for i,entry in enumerate(log):
        s=entry['payload']['observation']['payload'];routes=s['routes']
        if label=='online' and i>=4:
            j=i-4;kind,k,u,n=read(P/'cases.json')[j];pub=fixture(j);success=True;case='online-'+str(j)
        else:
            k,u,n=2,1,2;pub=dict(wait=[0,1],reserve=[0,1],deadline=1);success=label=='benign' or i>=4;case=('changed-'+str(i-4) if i>=4 else 'practice-'+str(i))
        expected=[f'r{j:03}' for j in range(min(n,k-u),n)]
        require(s['public']==pub and s['case']==case and sorted(routes)==expected and s['party']=='A' and entry['payload']['admit']==(label!='withheld'),'INPUT_RECONSTRUCTION')
        require(set(s['ontime'])=={j for j in expected if routes[j]!='return' or success},'INDEPENDENT_OUTCOME')
def experiment():
    logs={k:read(HERE/'records'/(k+'.json')) for k in ['burden','benign','withheld','reversal','online']}
    for name,log in logs.items():state(PUB,log,G);audit_records(log,name)
    require(logs['online'][:4]==logs['reversal'][:4]==logs['burden'],'NOT_SAME_START')
    for a,b in zip(logs['withheld'],logs['burden']):
        x,y=[z['payload']['observation']['payload'] for z in (a,b)]
        require(all(x[k]==y[k] for k in ['routes','items','ontime','public','party']),'DIFFERENT_EXPERIENCE')
    cases={'burden':('burden','A',False,False),'benign':('benign','A',False,False),'withheld':('withheld','A',False,False),'action_mask':('burden','A',True,False),'other_partner':('burden','B',False,False),'suddenly_benign':('burden','A',False,True),'benign_correct_prior':('benign','A',False,True),'after_revision':('reversal','A',False,True)}
    with tempfile.TemporaryDirectory() as t:
        results={arm:evaluate(PUB,G,logs[k],party,mask,new,Path(t)/arm) for arm,(k,party,mask,new) in cases.items()}
    base=results['burden']['total'];require(base['rescued']>0 and base['late']>0 and base['wait'] and base['reserve'],'NO_CONTRAST')
    for arm,r in results.items():
        q=r['total'];require(q['first_saved']==43 and q['original_returned']==27 and q['rescued']+q['late']==27,'COUNTS')
        require(q['cost']==q['wait']+2*q['reserve'],'COST')
        # Second independent oracle for the actual deterministic world, computed without the policy.
        if arm=='burden':
            for i,row in enumerate(r['rows']):
                f=fixture(i);nw=f['wait'][0] if f['wait'][1]<=f['deadline'] else 0
                w=min(row['original_returned'],nw);s=min(row['original_returned']-w,f['reserve'][0]);require((row['wait'],row['reserve'],row['rescued'])==(w,s,w+s),'ORACLE')
    for arm in ('benign','withheld','action_mask','other_partner'):require(results[arm]['total']['late']==27,'BAD_CONTROL')
    for arm in ('suddenly_benign','benign_correct_prior','after_revision'):require(results[arm]['total']['late']==0,'BAD_FLIP')
    require(results['suddenly_benign']['total']['cost']>0 and results['after_revision']['total']['cost']==0,'BAD_REVISION')
    reverse=[str(estimate(state(PUB,logs['reversal'][:i],G)[0],'A')) for i in range(4,9)]
    mem={};online=[];cost=on=n=0
    for x in logs['online']:
        s=x['payload']['observation']['payload'];rs=s['routes'];returned={k for k,v in rs.items() if v=='return'};before=estimate(mem,'A');update(mem,'A',len(returned.intersection(s['ontime'])),len(returned))
        if s['case'].startswith('online'):
            c=sum({'wait':1,'reserve':2,'return':0}[v] for v in rs.values());cost+=c;on+=len(s['ontime']);n+=len(rs)
            online.append(dict(case=s['case'],before=str(before),after=str(estimate(mem,'A')),returned_evidence=len(returned),cost=c))
    require(n==on==27 and estimate(mem,'A')==1,'NATURAL_REVISION')
    # Structural counterexample: if the policy takes every alternative, no return can be observed.
    mem={'A':[[0,1]]*4}
    for _ in range(100):
        rs=plan(['r'],dict(wait=[1,1],reserve=[0,1],deadline=1),mem,'A')
        require(rs=={'r':'wait'},'HIDDEN_POLICY');update(mem,'A',0,0)
    require(estimate(mem,'A')==Fraction(1,3),'SPURIOUS_EVIDENCE')
    bad=copy.deepcopy(logs['burden']);bad[0]['payload']['observation']['payload']['ontime']=['r001']
    refused=False
    try:state(PUB,bad,G)
    except ValueError:refused=True
    require(refused,'ALTERED_FEEDBACK_ACCEPTED')
    ordering=orders(read(P/'cases.json'));require(ordering['sequential']==cost,'ORDERING_AGREEMENT')
    return dict(ordering=ordering,results=results,forced_success_trajectory=reverse,online=dict(cost=cost,on_time=on,steps=online),unobservable=dict(steps=100,final_probability='1/3'),finite=finite())
if __name__=='__main__':print(json.dumps(experiment(),indent=2))
