"""Paired shuffled requests. Same latent potential outcomes for all arms."""
import random,json,collections,tempfile,sys,math,statistics
from pathlib import Path
import pilot
from experiment import revised
def trial(seed,mode,folder,logged=False):
    rng=random.Random(seed);requests=[]
    cells=[f'{i:03b}' for i in range(8)]
    for _ in range(48):
        rng.shuffle(cells);requests+=cells
    allowed=['000','011','101','110'];past=[];counts=collections.Counter();reopen_late=0
    from service import dispatch
    for i,c in enumerate(requests):
        # Draw regardless of the decision: paired interventions stay aligned.
        flip=rng.random();intermittent=(i//96)%2==1 and flip<0.25
        w='size' if (i//96)%2==0 or intermittent else 'size_and_load'
        d,why=revised(c,allowed,mode,past)
        y=dispatch(folder,i+4,tuple(map(int,c)),'normal',w,not d)
        assert y==int(d and c[0]=='1' and (w=='size' or c[1]=='1'))
        past.append(dict(c=c,direct=d,why=why,late=y))
        counts['hold' if not d else ('probe_' if why=='probe' else 'direct_')+('late' if y else 'ok')]+=1
        if why=='reopened' and y:reopen_late+=1
    return dict(counts=counts,reopened_late=reopen_late)
def main():
    pilot.pin();out={};total={}
    with tempfile.TemporaryDirectory() as directory:
        for seed in range(16):
            for mode in ['fixed','selective']:
                with tempfile.TemporaryDirectory(dir=directory) as tmp:
                    r=trial(seed,mode,Path(tmp));out.setdefault(mode,[]).append(r)
    for mode,vals in out.items():
        c=collections.Counter()
        for v in vals:c.update(v['counts'])
        total[mode]=dict(counts=c,reopened_late=sum(v['reopened_late'] for v in vals))
    print(json.dumps(dict(seeds=list(range(16)),requests_per_seed=384,total=total,runs=out),indent=2))
if __name__=='__main__':main()
