"""Exploratory paired sensitivity test; read actual dispatcher outputs. No parameter promotion."""
import json, tempfile, random, collections
from pathlib import Path
import pilot
def main():
    pilot.pin()
    from service import dispatch
    total={}
    for spacing in (4,8,16):
        cnt=collections.Counter()
        for seed in range(16,32):
            rng=random.Random(seed);req=[];cells=[f'{i:03b}' for i in range(8)]
            for _ in range(48):rng.shuffle(cells);req+=cells
            denied={};distinct=[];eligible={'000','011','101','110'}
            with tempfile.TemporaryDirectory() as d:
                for i,c in enumerate(req):
                    # Identical mixing and variable recovery environment in all arms; new seeds.
                    noise=rng.random();w='size' if (i//96)%2==0 or noise<.25 else 'size_and_load'
                    if c not in eligible:action='hold'
                    elif c in denied:
                        attempts,successes=denied[c]
                        action='direct' if successes>=2 else ('probe' if (attempts+1)%spacing==0 else 'hold')
                    else:
                        action='direct'
                        if len(distinct)>=2:
                            shared=[j for j in range(3) if distinct[0][j]==distinct[1][j]]
                            if len(distinct)>=3 or len(shared)!=1 or c[shared[0]]==distinct[0][shared[0]]:action='hold'
                    y=dispatch(Path(d),i+4,tuple(map(int,c)),'normal',w,action=='hold')
                    cnt['hold' if action=='hold' else action+('_late' if y else '_ok')]+=1
                    if y:
                        denied[c]=(0,0)
                        if c not in distinct:distinct.append(c)
                    elif c in denied:
                        a,s=denied[c];denied[c]=(a+1,s+(action=='probe'))
        total[spacing]=dict(cnt)
    print(json.dumps(dict(seeds=[16,31],per_arm=6144,totals=total),indent=2))
if __name__=='__main__':main()
