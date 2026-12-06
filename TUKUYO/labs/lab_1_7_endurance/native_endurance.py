"""Fresh native individual; change workloads in blocks and audit after each block."""
import argparse,json,time,subprocess,sys
from pathlib import Path
def run(entry,h,seconds):
    t=time.monotonic()
    def cli(*a):
        return subprocess.check_output([sys.executable,'-B',str(entry),'act',str(h),*map(str,a)],text=True)
    subprocess.run([sys.executable,'-B',str(entry),'new',str(h)],check=True)
    sys.path.insert(0,str(entry.resolve().parent))
    from soul import history,genesis,cli as native,replay
    anchor=genesis(h);rows=[];heads=[];n=0
    while True:
        dest='entrusted' if n%2==0 else 'own';cnt=(1,4) if n%2==0 else (4,1)
        for j in range(3):
            r=json.loads(cli(*cnt) if j<2 else cli(2,2,'--task','handover','--withhold'))
            if j==2:assert r['choice']==dest
            rows.append(r)
        w,trail,basis,head,actual=history(h)
        assert genesis(h)==anchor and len(actual)==len(rows) and native(h/'individual','whole-audit')['ok'] and replay(h/'individual')['ok']
        heads.append(dict(n=len(rows),head=head,expected_handover=dest,elapsed_s=round(time.monotonic()-t,3)));n+=1
        if n>=4 and time.monotonic()-t>=seconds:break
    print(json.dumps(dict(elapsed_s=time.monotonic()-t,blocks=n,anchor=anchor,checks=heads,decisions=rows),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('native_soul_py',type=Path);p.add_argument('home',type=Path);p.add_argument('--seconds',type=int,default=120);v=p.parse_args();run(v.native_soul_py,v.home,v.seconds)
