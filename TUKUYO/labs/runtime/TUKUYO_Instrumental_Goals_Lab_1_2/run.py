from goal import BASE,PARENT,verified,read,write,require
from world import act,initialize
from goal_readback import meter
import sys
from pathlib import Path
ARMS={'enabled':('ablation',True,'entrusted'),'disable_action':('ablation',False,'entrusted'),'withhold_experience':('withheld',True,'entrusted'),'different_role':('own_losses',True,'entrusted'),'retarget_own':('own_losses',True,'own')}
def campaign(out):
    out.mkdir(parents=True,exist_ok=False);cases=read(BASE/'cases.json');results={}
    for arm,(home,on,role) in ARMS.items():
        g=verified(PARENT/'evidence'/home,read(BASE/'issued'/(home+'.json')))
        rows=[]
        for i,(adapter,k,u,n) in enumerate(cases):
            p=out/arm/str(i);initialize(p,adapter,k,u,n)
            sensors=act(p,adapter,role,g['goals'],on)
            rows.append({'probe':sensors,'counts':meter(p,adapter)})
        results[arm]=rows
    write(out/'results.json',results);return results
if __name__=='__main__':campaign(Path(sys.argv[1]))
