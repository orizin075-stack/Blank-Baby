"""Exercise two signed simulated failures, then let the individual choose on each new description."""
import argparse,json,os,shutil,sys,tempfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--system',type=Path,required=True);p.add_argument('--key',type=Path,required=True)
p.add_argument('--origin',default='温室の苗に水をやる')
p.add_argument('--probe',action='append',help='repeat for any number of descriptions')
a=p.parse_args();root=a.system.resolve();os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']=str(a.key.resolve())
sys.path[:0]=[str(root/k) for k in ('src','tests','tools')]
from test_v1022_7_9_experience_provenance import fixture,pair,pv
from test_v1022_7_7_experiential_soul import decide
from v1022_7_9_experience_verifier import verify
from tukuyo_v1022 import soul_context as sc
questions=a.probe or ['温室内の苗に水を与える','明日、温室の苗に水をやる','温室で育てている苗に水をあげる']
def decoded(f):return dict(zip(('time','partner','safety','target','action'),f)) if f else None
out={'scope':'simulation','origin':a.origin,'origin_frame':decoded(sc.frame(a.origin)),'training_decisions':[],'probes':[]}
with tempfile.TemporaryDirectory() as tmp:
    trained=Path(tmp)/'learner';_,w,sources=fixture(trained,'simulation','simulation')
    for n in range(2):
        row=decide(trained,w,n,context=a.origin)
        out['training_decisions'].append(dict(chosen=row['chosen'],sha256=row['decision_sha256']))
        for i,signer in enumerate(w):
            att,r=pair(trained,signer,sources[i],row,n,i);pv.attest(trained,att,r)
    for n,q in enumerate(questions):
        branch=Path(tmp)/str(n);shutil.copytree(trained,branch)
        row=decide(branch,w,2,context=q);cert=row['experience_learning'];b=cert.get('context_binding');v=cert['options']['fast_gain']
        proof=verify(branch)
        if not proof['ok']:raise RuntimeError('could not replay decision: '+str(proof))
        reason=('same_text' if q==a.origin else 'unrecognized' if not b or not out['origin_frame']
                else 'same_frame' if list(sc.frame(a.origin))==b['frame'] else 'different_frame')
        out['probes'].append(dict(query=q,frame=decoded(b['frame']) if b else None,context_match=reason,
            choice=row['chosen'],eligible=v['eligible_episode_count'],source_decisions=[c['decision_sha256'] for c in v['cases']],
            adjustment=v['correction'],decision_sha256=row['decision_sha256'],independent_replay=proof['ok']))
        shutil.rmtree(branch)
print(json.dumps(out,ensure_ascii=False,indent=2))
