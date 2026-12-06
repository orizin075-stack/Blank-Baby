"""Recalculate owner/sensor evidence bindings. Bundled keys are public only."""
from runner import anchor,B,sha256,Path,read
def payload():
    return dict(schema='TUKUYO.active-inquiry/1',parent_history=anchor(),files={n:sha256((B/n).read_bytes()).hexdigest() for n in ['design.json','evidence/results.json','evidence/traces.json']})
def perform(home=None):
    q=payload()
    from experiment import PUB,keys_pub,reg,sign,verify_envelope,whole,digest
    owner,sensor=keys_pub(PUB);f=B/'evidence/seals.json'
    if home:
        import json
        s=sign(reg(home)[0][2],q);o=whole._sign(home/'individual',dict(schema='inquiry-lab-run',sensor_record=digest(s),parent_history=q['parent_history']))
        f.write_text(json.dumps(dict(sensor=s,owner=o),sort_keys=True))
    d=read(f);s=d['sensor'];o=d['owner']
    if not (verify_envelope(s,sensor) and s['payload']==q and verify_envelope(o,owner) and o['payload']==dict(schema='inquiry-lab-run',sensor_record=digest(s),parent_history=q['parent_history'])):raise ValueError('seal mismatch')
if __name__=='__main__':
    import sys
    perform(Path(sys.argv[1]) if len(sys.argv)>1 else None)
