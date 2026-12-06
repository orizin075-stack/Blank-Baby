import json,shutil,sys,subprocess,argparse,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent
def run(runtime,root):
    t=time.monotonic();root.mkdir(parents=True);base=root/'founder';entry,=runtime.glob('*/TUKUYO_Soul_Definition_Lab_1_1/model/soul.py')
    subprocess.run([sys.executable,'-B',str(entry),'new',str(base)],check=True)
    def call(h,*args):
        out=subprocess.run([sys.executable,'-B',str(B/'lab.py'),str(runtime),str(h),*args],text=True,capture_output=True)
        if out.returncode:raise RuntimeError(str(args)+' '+out.stderr[-2400:])
        return json.loads(out.stdout)
    def step(h,task,offer,world,mask=False):return call(h,'step','--task',task,'--offer',json.dumps(offer),'--world',world,*(['--mask'] if mask else []))
    def arm(mixed):
        other='110' if mixed=='101' else '101'
        src=root/('history-'+mixed);shutil.copytree(base,src);rows=[]
        for c,w in [('101','size'),('110','size'),('101','size_and_load' if mixed=='101' else 'size'),('110','lane' if mixed=='110' else 'size')]:
            rows.append(step(src,'dispatch',{c:0},w))
        tests={};offer={'101':4,'110':3};world='mixed_A' if mixed=='101' else 'mixed_B'
        for name,mask,fee,env in [('transfer',False,offer,world),('masked',True,offer,world),('costly',False,{'101':11,'110':10},world),('reversal',False,offer,'mixed_B' if mixed=='101' else 'mixed_A')]:
            h=root/(mixed+'-'+name);shutil.copytree(src,h)
            outcome=step(h,'archive',fee,env,mask)
            expected=None if name=='costly' else '110' if mask else mixed
            assert outcome['inspected']==expected,(mixed,name,outcome)
            au=call(h,'audit');assert au['n']==5 and au['whole'] and au['replay']
            tests[name]=dict(row=outcome,audit=au)
        # Continue on the SAME branch, accept new observations, restart independently for every choice.
        h=root/(mixed+'-transfer');continued=step(h,'archive',offer,world);au=call(h,'audit');assert au['n']==6 and au['whole'] and au['replay']
        return mixed,dict(training=rows,tests=tests,continuation=dict(row=continued,audit=au))
    with ThreadPoolExecutor(max_workers=2) as pool:arms=dict(pool.map(arm,['101','110']))
    result=dict(arms=arms,elapsed_s=time.monotonic()-t)
    (root/'results.json').write_text(json.dumps(result,indent=2))
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('runtime',type=Path);a.add_argument('root',type=Path);v=a.parse_args();r=run(v.runtime.resolve(),v.root.resolve());print('OK',r['elapsed_s'])
