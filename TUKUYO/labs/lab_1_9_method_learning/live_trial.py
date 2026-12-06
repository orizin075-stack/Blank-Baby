from pathlib import Path
import sys,subprocess,json,shutil,time
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent
def run(base,work):
    base=base.resolve();work=work.resolve();t=time.monotonic()
    def cli(*args):
        p=subprocess.run([sys.executable,'-B',*map(str,args)],text=True,capture_output=True)
        if p.returncode:raise RuntimeError(p.stderr[-3000:])
        return json.loads(p.stdout)
    def arm(k):
        j='110' if k=='101' else '101';fees={'101':4,'110':3};pv={k:False,j:True};bad={k:True,j:False}
        h=work/('init'+k);shutil.copytree(work/('seed'+k),h)
        def act(h,n,policy,actual,preview=pv,f=fees):
            return cli(B/'native.py',base,h,'step','--case',json.dumps(dict(n=n,policy=policy,actual=actual,preview=preview,fees=f)))
        first=act(h,0,'adaptive',bad);assert first['target']==k and first['bad'][k]
        old=work/('v18-'+k);shutil.copytree(work/('seed'+k),old);oldrows=[]
        for _ in range(2):oldrows.append(cli(base/'TUKUYO_Inquiry_Bridge_1_8/lab.py',base/'runtime',old,'step','--task','archive','--world','stale_'+('A' if k=='101' else 'B')))
        out={'old_actual':[r['cost'] for r in oldrows]}
        for name,policy,truth,fee in [('repeat','adaptive',bad,fees),('masked','masked',bad,fees),('recovered','adaptive',pv,fees),('expensive','adaptive',bad,{c:22 for c in fees})]:
            q=work/(k+'-'+name);shutil.copytree(h,q);r=act(q,1,policy,truth,f=fee);a=cli(B/'native.py',base,q,'audit')
            assert a['whole'] and a['replay']
            assert r['method']=={'repeat':'pin','recovered':'pin','expensive':'keep','masked':'preview'}[name],(name,r)
            out[name]=dict(rows=[first,r],audit=a)
        return k,out
    with ThreadPoolExecutor(max_workers=2) as pool:arms=dict(pool.map(arm,['101','110']))
    return dict(arms=arms,elapsed_s=time.monotonic()-t)
if __name__=='__main__':print(json.dumps(run(*map(Path,sys.argv[1:])),indent=2))
