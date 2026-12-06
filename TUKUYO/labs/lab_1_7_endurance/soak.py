"""Keep a single growing history under work until a wall-clock budget is reached."""
import argparse,subprocess,json,time,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def call(*args):
    r=subprocess.run([sys.executable,'-B',str(here/'experiment.py'),*map(str,args)],capture_output=True,text=True,check=True);return json.loads(r.stdout)
def main():
    a=argparse.ArgumentParser();a.add_argument('root',type=Path);a.add_argument('--seconds',type=int,default=300);a.add_argument('--mode',default='selective',choices=['fixed','revised','selective']);v=a.parse_args()
    cap=24576;t=time.monotonic();call('init',v.root,cap,'--mode',v.mode);step=192
    for n in range(step,cap+1,step):
        run=call('run',v.root,n);audit=call('audit',v.root,n)
        assert run==audit and run['completed']==n
        print(json.dumps(dict(elapsed_s=round(time.monotonic()-t,3),**run)),flush=True)
        if time.monotonic()-t>=v.seconds:break
    assert time.monotonic()-t>=v.seconds,'capacity exhausted'
if __name__=='__main__':main()
