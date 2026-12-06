"""Counterfactual forks are comparisons of one individual, not independent births."""
import sys,subprocess,shutil,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from soul import HERE,history,cli,read,replay,write,genesis,recall,require
def act(h,a,b,probe=False,mask=False,withhold=False):
    opts=['--task','handover','--withhold'] if probe else ['--withhold'] if withhold else []
    if mask:opts+=['--mask-value']
    return json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'soul.py'),'act',str(h),str(a),str(b),*opts]))
def run_arm(item):
    label,h=item;care=label!='own_losses';a,b=(1,3) if care else (3,1)
    for _ in range(2):act(h,a,b,withhold=label=='withheld')
    if label=='entrusted_losses':shutil.copytree(h,h.parent/'ablation')
    r=act(h,2,2,probe=True)
    if label=='entrusted_losses':
        act(h,3,1);act(h,3,1);act(h,2,2,probe=True)
    return r
def experiment(root,source=None):
    root.mkdir();founder=root/'founder'
    if source:shutil.copytree(source,founder)
    else:subprocess.run([sys.executable,'-B',str(HERE/'soul.py'),'new',str(founder)],check=True)
    arms=['entrusted_losses','own_losses','withheld']
    for arm in arms:shutil.copytree(founder,root/arm)
    with ThreadPoolExecutor(max_workers=3) as pool: first=dict(zip(arms,pool.map(run_arm,[(a,root/a) for a in arms])))
    act(root/'ablation',2,2,probe=True,mask=True)
    # An unrelated genuine TUKUYO owner must not be able to use this history.
    other=root/'other';subprocess.run([sys.executable,'-B',str(HERE/'soul.py'),'new',str(other)],check=True)
    # Same individual copied at the same instant is not distinguishable by local bytes alone.
    dup=root/'exact-copy';shutil.copytree(root/'ablation',dup);require(history(dup)==history(root/'ablation'),'COPY_CONTROL')
    require(genesis(other)!=genesis(founder),'OTHER_ID')
    shutil.copytree(root/'ablation/episodes',other/'episodes')
    try:history(other)
    except ValueError as e:require(str(e)=='NOT_MY_CONTINUOUS_HISTORY','WRONG_REJECTION')
    else:raise ValueError('FOREIGN_HISTORY_ACCEPTED')
    shutil.rmtree(other/'episodes')
    results={}
    for arm in arms+['ablation']:
        h=root/arm;w,_,basis,_,rows=history(h);require(replay(h/'individual')['ok'] and cli(h/'individual','whole-audit')['ok'],'AUDIT')
        results[arm]=[dict(n=r['n'],choice=r['choice'],before=r['before'],after=r['after'],loss=[r['readback']['payload']['data'][s]['loss'] for s in ('own','entrusted')],admitted=r['admit'],mask=r['mask']) for r in rows]
    require([r['choice'] for r in results['entrusted_losses']]==['own','own','entrusted','entrusted','entrusted','own'],'REVISION')
    require(all(results[a][2]['choice']=='own' for a in ['ablation','own_losses','withheld']),'CONTROLS')
    write(root/'summary.json',{'arms':results,'foreign_excluded':True,'exact_copy_indistinguishable_locally':True,'whole_and_replay':True})
if __name__=='__main__':experiment(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
