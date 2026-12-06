"""Use an empty directory. Each condition gets its own real runtime and original file artifacts."""
import argparse,json,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bridge import keys,init,choose,action,packet,pv,replay,cli,HERE
# line ending, teacher says success, measurement mode
CASES={'loss-praise':(True,True,'all'),'loss-criticism':(True,False,'all'),'exact-praise':(False,True,'all'),
       'exact-criticism':(False,False,'all'),'no-measurement':(True,True,'none'),'other-person':(True,True,'foreign'),
       'one-episode':(True,True,'once'),'two-stations':(True,True,'partial')}
def collect(root,case):
    crlf,praise,mode=CASES[case];root.mkdir();keys4=keys();owner=root/'individual';init(owner,'LAB-'+case,keys4)
    if mode=='foreign':donor=root/'donor';init(donor,'LAB-DONOR',keys4)
    decisions=[];rejects=[];readbacks=[]
    for n in range(3):
        d=choose(owner,keys4,n);dd=choose(donor,keys4,n) if mode=='foreign' and n<2 else None
        receipts=[action(root/'samples',n,i,d,crlf) for i in range(3)]
        v=d['experience_learning']['options']['text_copy']
        decisions.append({'episode':n,'decision':d['decision_sha256'],'choice':d['chosen'],'eligible':v['eligible_episode_count'],
                          'teacher_says_success':praise if n<2 else None,'outputs_preserved':sum(q['byte_equal'] for q in receipts),
                          'source_decisions':[c['decision_sha256'] for c in v['cases']]})
        observed=[packet(owner,keys4,n,i,d,raw) for i,raw in enumerate(receipts)]
        readbacks.extend(report for _,report in observed)  # evaluator archive, including results withheld from learning
        if n==2:break
        # Teacher gets a separate registered source and observer; record rather than silently discard advice.
        a,r=packet(owner,keys4,n,3,d,{'episode':n,'advice':praise});pv.attest(owner,a,r)
        for i,raw in enumerate(receipts):
            if mode=='none' or mode=='once' and n==1 or mode=='partial' and i==2:continue
            if mode=='foreign':
                foreign_raw=action(root/'donor-samples',n,i,dd,crlf)
                a,r=packet(donor,keys4,n,i,dd,foreign_raw);pv.attest(donor,a,r)
                try:pv.attest(owner,a,r)
                except ValueError as e:
                    if str(e)!='PROVENANCE_INDIVIDUAL_OR_POLICY':raise
                    rejects.append(str(e));continue
                raise ValueError('foreign result accepted')
            a,r=observed[i];pv.attest(owner,a,r)
    state=pv.load(owner);audit=replay(owner);whole=cli(owner,'whole-audit')
    if not audit['ok'] or not whole['ok']:raise RuntimeError('audit failed')
    result=dict(case=case,decisions=decisions,teacher_reports=sum(b['report']['payload']['source_class']=='teacher' for b in state['bindings']),
                measurement_reports=sum(b['report']['payload']['source_class']=='external_observation' for b in state['bindings']),
                rejected_foreign=len(rejects),decision_replay=audit['ok'],whole_audit=whole['ok'])
    (root/'readbacks.json').write_text(json.dumps(readbacks,indent=1))
    (root/'result.json').write_text(json.dumps(result,indent=2))
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--case',choices=CASES);a=p.parse_args()
    if a.case:collect(a.work,a.case);return
    a.work.mkdir(exist_ok=False)
    def one(c):
        subprocess.run([sys.executable,'-B',__file__,'--work',str(a.work/c),'--case',c],check=True)
        subprocess.run([sys.executable,'-B',str(HERE/'check.py'),str(a.work/c)],check=True)
        return json.loads((a.work/c/'result.json').read_text())
    with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(one,CASES))
    (a.work/'summary.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
