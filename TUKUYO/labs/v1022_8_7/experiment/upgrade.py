"""Recreate an upgrade of an existing individual. Only temporary synthetic witness keys are used."""
import argparse,base64,json,os,sys,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser()
for name in ('old','new','anchor','output'):p.add_argument(name,type=Path)
p.add_argument('--worker',choices=['before','after']);p.add_argument('--temp',type=Path)
a=p.parse_args()
if not a.worker:
    with tempfile.TemporaryDirectory() as t:
        for mode in ('before','after'):
            subprocess.run([sys.executable,'-B',__file__,*sys.argv[1:],'--worker',mode,'--temp',t],check=True)
    raise SystemExit()
s=(a.old if a.worker=='before' else a.new).resolve()
sys.path[:0]=[str(s/k) for k in ('src','tests','tools')]
os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']=str(a.anchor.resolve())
from test_v1022_7_9_experience_provenance import fixture,pair,pv
from test_v1022_7_7_experiential_soul import decide,es
from test_v1022_5_fusion import run
from v1022_7_9_experience_verifier import verify
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
d=a.temp/'individual';kw=a.temp/'witness';orig='温室的な未知表現'
src='温室の苗に水をやる';probe='温室内の苗に水を与える'
if a.worker=='before':
    _,w,ss=fixture(d,'simulation','simulation')
    for n in range(2):
        row=decide(d,w,n,context=src);assert row['chosen']=='fast_gain'
        for i,signer in enumerate(w):
            att,r=pair(d,signer,ss[i],row,n,i);pv.attest(d,att,r)
    pre=decide(d,w,2,context=probe)
    assert pre['chosen']=='fast_gain' and 'context_binding' not in pre['experience_learning']
    kw.write_text(json.dumps([[k,base64.b64encode(sk.private_bytes_raw()).decode()] for k,sk in w]))
    (a.temp/'history').write_text(json.dumps(es.load(d)['decisions'],sort_keys=True))
else:
    w=[(k,Ed25519PrivateKey.from_private_bytes(base64.b64decode(sk))) for k,sk in json.loads(kw.read_text())];kw.unlink()
    old=json.loads((a.temp/'history').read_text());assert old==es.load(d)['decisions']
    pre=verify(d);assert pre['ok'] and run(d,'whole-audit')['ok']
    row=decide(d,w,3,context=probe)
    post=verify(d);hist=es.load(d)['decisions']
    result=dict(old_record_count=len(old),historical_records_unchanged=hist[:3]==old,
      old_choice=old[-1]['chosen'],new_choice=row['chosen'],eligible=row['experience_learning']['options']['fast_gain']['eligible_episode_count'],
      policy=row['experience_learning']['context_binding']['policy'],historical_replay=pre['ok'],mixed_history_replay=post['ok'],whole_audit=run(d,'whole-audit')['ok'])
    assert result['historical_records_unchanged'] and result['mixed_history_replay'] and result['whole_audit'] and result['new_choice']=='patient_gain' and result['eligible']==2
    a.output.write_text(json.dumps(result,indent=2))
