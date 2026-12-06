import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--patched',action='store_true');a=p.parse_args()
    base=a.base.resolve();output=a.output.resolve()
    def call(*args,ok=True):
        r=subprocess.run([sys.executable,'-B',str(base/'pilot.py'),*map(str,args)],capture_output=True,text=True)
        if ok and r.returncode:raise RuntimeError(r.stderr)
        return r
    t=time.monotonic()
    call('new',output)
    cf=output/'config.json';c=json.loads(cf.read_bytes())
    c['requests']*=48
    cf.write_text(json.dumps(c,sort_keys=True,separators=(',',':')))
    records=[]
    for n in (999,1000,1001,1152):
        wrote=json.loads(call('run',output,'--until',n).stdout)
        r=call('audit',output,ok=False)
        records.append(dict(n=n,wrote=wrote['completed'],audit=r.returncode,detail=(r.stderr.splitlines() or [''])[-1],head=wrote['head']))
        if r.returncode:break
    assert [r['audit'] for r in records]==([0]*4 if a.patched else [0,0,1]),records
    print(json.dumps(dict(elapsed=time.monotonic()-t,records=records),indent=2))
if __name__=='__main__':main()
