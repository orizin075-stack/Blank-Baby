"""Verify hashes, enrollment/export signatures, outcomes, costs and controls; optionally rerun arena."""
import sys,hashlib,base64,json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from policy import describe
B=Path(__file__).resolve().parent
def read(f):return json.loads((B/f).read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def check(e,k):
    assert e['public_key']==k
    Ed25519PublicKey.from_public_bytes(base64.b64decode(k)).verify(base64.b64decode(e['signature']),canon(e['payload']))
def verify():
    if not __debug__:raise RuntimeError('run without -O')
    manifest=read('MANIFEST.json')
    assert set(manifest)=={p.name for p in B.iterdir() if p.is_file() and p.name!='MANIFEST.json'}
    for f,h in manifest.items():assert hashlib.sha256((B/f).read_bytes()).hexdigest()==h,f
    results=read('native_result.json')['arms'];proof=read('public19.json')
    ownerkeys=set()
    assert set(proof)=={k+'-'+m for k in ('101','110') for m in ('repeat','recovered','expensive','masked')}
    for name,e in proof.items():
        k,m=name.split('-');arm=results[k][m];audit=arm['audit'];body=e['body'];identity=body['identity'];key=identity['whole_public_key'];ownerkeys.add(key)
        assert body['label']==name and audit['whole'] and audit['replay'] and audit['identity']==identity and body['sensor']==audit['source']
        check(e['owner'],key);assert e['owner']['payload']==dict(schema='method19-export',digest=sha(body))
        assert len(body['training'])==4 and sha(audit['reports'])==body['reports_digest']
        prior=[]
        for r in body['training']:
            check(r,body['sensor']);p=r['payload'];assert p['individual_id']==identity['individual_id'];v=p['raw_evidence'];assert v['inputs']['task']=='dispatch'
            prior.append((v['inspected'],v['diagnostic_bad']))
        rows=arm['rows'];assert len(rows)==2
        for i,(r,v,c) in enumerate(zip(audit['reports'],rows,body['choices'],strict=True)):
            check(r,body['sensor']);p=r['payload'];assert p['individual_id']==identity['individual_id'] and p['raw_evidence']==v and p['decision_sha256']==c['decision'] and p['chosen']==c['choice']
            x=v['inputs'];est=describe(prior,rows[:i],x['fees'],x['policy'])
            assert x['estimate']==est and x['n']==i and est['best']==p['chosen']
            assert len(c['assess'])==3 and len({a['public_key'] for a in c['assess']})==3
            for j,a in enumerate(c['assess']):
                check(a,a['public_key']);assert a['payload']['evidence_sha256']==sha([x,j])
            t=v['target'];cost=(x['fees'][t]+int(v['method']=='pin') if t else 0)+12*sum(v['protected'].values())+40*sum(v['bad'].values())
            assert cost==v['cost']
        base=56 if k=='101' else 55
        assert results[k]['old_actual']==[base,base] and rows[0]['cost']==base and rows[0]['bad'][k]
        assert rows[1]['cost']=={'repeat':base-27,'masked':base,'recovered':base-39,'expensive':24}[m]
    assert len(ownerkeys)==1
    assert read('continuity.json')==dict(before=2,after=3,further=4,duplicate_rejected=True)
    ar=read('arena_result.json')
    assert ar['physical_steps']==2160 and ar['simulated_steps']==69120
    for w,rs in ar['rows'].items():
        for mode,mean in ar['means'][w].items():
            assert all(0<=r[mode]['spent']<=180 for r in rs)
            assert len(rs)==32 and sum(r[mode]['cost'] for r in rs)/32==mean['cost']
    if '--arena' in sys.argv:
        from arena import run
        assert run()==ar
    print('PASS: package hashes, 8 public branches, owner/sensor/assessments, native choices and costs, continuity record, paired arena results')
if __name__=='__main__':verify()
