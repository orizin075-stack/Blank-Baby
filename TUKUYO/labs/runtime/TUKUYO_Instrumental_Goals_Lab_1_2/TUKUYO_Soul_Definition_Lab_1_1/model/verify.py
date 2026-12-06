"""Read-only behavioral check in addition to replay of native signatures and the sidecar transitions."""
from pathlib import Path
import sys,shutil,tempfile,json
from soul import history,pin,read,require
def audit(e):
    cases={name:history(e/name) for name in ('entrusted_losses','own_losses','withheld','ablation','left-self','right-self','other')}
    rows={k:v[-1] for k,v in cases.items()}
    def cond(x,msg):require(x,msg)
    A=rows['entrusted_losses'];C=rows['ablation']
    cond([x['choice'] for x in A]==['own','own','entrusted','entrusted','entrusted','own'],'DEVELOPMENT')
    cond(A[0]['after']==[2,1] and A[1]['after']==[1,3] and A[3]['after']==[1,3] and A[4]['after']==[3,1],'THRESHOLD')
    cond(A[:2]==C[:2] and A[2]['mask'] is False and C[2]['mask'] is True and A[2]['before']==C[2]['before'] and C[2]['choice']=='own','CAUSAL_MASK')
    for label,weight in [('withheld',[2,1]),('own_losses',[3,1])]:
        cond(rows[label][2]['before']==weight and rows[label][2]['choice']=='own','TRAINING_CONTROL')
    for label in ['own_losses','entrusted_losses','withheld','ablation']:
        r=rows[label][2];obs=r['readback']['payload']['data']
        cond(all(len(x['incoming'])==2 for x in obs.values()) and sum(len(x['saved']) for x in obs.values())==3,'SAME_STAKES')
        cond({s:x['incoming'] for s,x in obs.items()}=={s:x['incoming'] for s,x in A[2]['readback']['payload']['data'].items()},'DIFFERENT_PROBE')
    for lab,want in [('left-self','right'),('right-self','left')]:
        r=rows[lab][-1];cond(rows[lab][:-1]==C and r['choice']==want and r['readback']['payload']['data']['entrusted']['loss']==0,'SWAP')
    cond(pin(e/'other')!=pin(e/'ablation'),'SAME_SIGNER')
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t);p=tmp/'different';shutil.copytree(e/'other',p);shutil.copytree(e/'ablation/episodes',p/'episodes')
        try:history(p)
        except ValueError as x:cond(str(x)=='NOT_MY_CONTINUOUS_HISTORY','FOREIGN_REASON')
        else:raise ValueError('FOREIGN_ACCEPTED')
        p=tmp/'duplicate';shutil.copytree(e/'ablation',p);cond(history(p)==cases['ablation'],'EXACT_COPY')
    print('PASS: formation, revision, withheld feedback, value masking, swapped actions, foreign refusal, exact-copy limit.')
if __name__=='__main__':audit(Path(sys.argv[1]))
