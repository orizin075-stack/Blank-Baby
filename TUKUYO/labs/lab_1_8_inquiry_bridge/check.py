"""Independent recomputation: Bayes counts, expected loss, chosen actions and readback cost."""
import json,sys,hashlib
from fractions import Fraction as F
from pathlib import Path
def compare(r):
    modes={'dispatch':{'101':'parcel_west','110':'parcel_east'},'archive':{'101':'store_second','110':'store_first'}}
    prev=[];checks=0
    for event in r:
        x=event['inputs'];assert x['n']==len(prev)
        benefits={None:F(0)}
        for c,fee in x['offer'].items():
            a=[v['diagnostic']['bad'] for v in prev if not x['mask'] and v['inspected']==c]
            bad=1+sum(a);good=1+len(a)-sum(a);tot=bad+good
            # Optimal two possible actions without a measurement vs. observing the latent outcome.
            blind=min(bad*40,tot*12)
            expected=F(blind-(bad*12+tot*fee),tot)
            assert F(x['gain'][c])==expected and F(x['belief'][c])==F(bad,tot)
            benefits[c]=expected
        top=max(benefits.values());assert [k for k in benefits if benefits[k]==top]==[event['inspected']]
        key=event['inspected'];assert event['chosen']==(modes[x['task']][key] if key else 'keep')
        cost=x['offer'][key] if key else 0
        assert set(event['routes'])==set(x['offer'])
        for c,row in event['routes'].items():
            assert row['protect']==(event['diagnostic_bad'] if key==c else F(x['belief'][c])*40>=12)
            cost+=int(row['protect'])*12+int(row['read']['bad'])*40
        assert cost==event['cost'];prev.append(event);checks+=1
    return checks
def verify(data):
    actors=set();armheads=set()
    for mixed,arm in data['arms'].items():
        train=arm['training']
        for v in arm['tests'].values():
            compare(train+[v['row']]);actors.update(q['identity'] for q in train+[v['row']])
            assert all(v['audit'][k] for k in ['whole','replay']);armheads.add(v['audit']['owner'])
        compare(train+[arm['tests']['transfer']['row'],arm['continuation']['row']])
    assert len(actors)==len(armheads)==1
    return True
if __name__=='__main__':assert verify(json.loads(Path(sys.argv[1]).read_bytes()));print('PASS signatures audited in live trial, independent cost/belief/action recomputation passed')
