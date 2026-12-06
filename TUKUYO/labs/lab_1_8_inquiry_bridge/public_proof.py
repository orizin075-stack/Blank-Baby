"""Export only public receipts, with an owner-signed binding to the full local decision hashes."""
from pathlib import Path
import json,sys,hashlib,base64
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(v):return hashlib.sha256(canon(v)).hexdigest()
def verify_envelope(e,key):
    assert e['public_key']==key
    Ed25519PublicKey.from_public_bytes(base64.b64decode(key)).verify(base64.b64decode(e['signature']),canon(e['payload']))
def export(rt,root):
    import lab
    lab.load(rt);s=lab.soul;out={}
    for folder in sorted([*root.glob('101-*'),*root.glob('110-*')]):
        d=folder/'individual';pv=s.pv.preflight(d);es=s.es.load(d)
        ds=[r for r in es['decisions'] if r['context'].startswith('query18:')]
        bs=[r for r in pv['bindings'] if r['report']['payload']['raw_evidence'].get('schema')=='TUKUYO.inquiry/1.8']
        sensor=pv['sources'][0]['certificate']['payload']['producer_public_key']
        rec=[dict(digest=r['decision_sha256'],choice=r['chosen'],assessments=r['assessment_envelopes'],report=b['report']) for r,b in zip(ds,bs,strict=True)]
        body=dict(records=rec,sensor=sensor,identity=pv['identity']['individual_id'])
        att=s.whole._sign(d,dict(identity=body['identity'],sensor=sensor,records_sha256=sha(rec),count=len(rec)))
        out[folder.name]=dict(body=body,owner=att)
    return out
def verify(out,data):
    keys=set()
    for label,e in out.items():
        m,arm=label.split('-',1);a=data['arms'][m];expected=a['training']+[a['tests'][arm]['row']]
        if arm=='transfer':expected+=[a['continuation']['row']]
        b=e['body'];own=e['owner'];key=own['public_key'];keys.add(key)
        verify_envelope(own,key)
        assert own['payload']==dict(identity=b['identity'],sensor=b['sensor'],records_sha256=sha(b['records']),count=len(expected))
        for i,(r,v) in enumerate(zip(b['records'],expected,strict=True)):
            report=r['report'];verify_envelope(report,b['sensor'])
            raw=report['payload'];assert raw['individual_id']==v['identity']==b['identity']
            assert raw['decision_sha256']==r['digest'] and raw['chosen']==v['chosen']==r['choice']
            assert raw['raw_evidence']=={k:x for k,x in v.items() if k not in ('identity','chosen')}
            assert len(set(x['public_key'] for x in r['assessments']))==3
            for j,x in enumerate(r['assessments']):
                verify_envelope(x,x['public_key']);assert x['payload']['evidence_sha256']==sha([v['inputs'],j])
    assert len(keys)==1 and len(out)==8
if __name__=='__main__':
    if sys.argv[1]=='export':
        print(json.dumps(export(Path(sys.argv[2]),Path(sys.argv[3]))))
    else:
        b=Path(__file__).resolve().parent;verify(json.loads((b/'public.json').read_text()),json.loads((b/'results.json').read_text()));print('PASS owner/sensor/assessment signatures and report/decision/result bindings')
