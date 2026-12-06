import sys,json,hashlib
from pathlib import Path
import native
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def export(base,work):
    native.load(base);s=native.s;out={}
    for h in sorted([*work.glob('101-*'),*work.glob('110-*')]):
        d=h/'individual';st=s.pv.preflight(d)
        choices=[dict(choice=c['chosen'],decision=c['decision_sha256'],assess=c['assessment_envelopes']) for c in s.es.load(d)['decisions'] if c['context'].startswith('method19:')]
        training=[r['report'] for r in st['bindings'] if r['report']['payload']['raw_evidence'].get('schema')=='TUKUYO.inquiry/1.8']
        reports=[r['report'] for r in st['bindings'] if r['report']['payload']['raw_evidence'].get('schema')=='method19']
        body=dict(label=h.name,identity=st['identity'],sensor=st['sources'][0]['certificate']['payload']['producer_public_key'],choices=choices,training=training,reports_digest=digest(reports))
        out[h.name]=dict(body=body,owner=s.whole._sign(d,dict(schema='method19-export',digest=digest(body))))
    return out
if __name__=='__main__':print(json.dumps(export(*map(Path,sys.argv[1:]))))
