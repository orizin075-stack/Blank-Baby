import json,signal,subprocess,sys,argparse,time,gzip
from pathlib import Path
from independent import inspect
HERE=Path(__file__).resolve().parent
def cli(*args,kill=False):
    r=subprocess.run([sys.executable,'-B',str(HERE/'experiment.py'),*map(str,args)],text=True,capture_output=True)
    if kill:
        assert r.returncode==-signal.SIGKILL,(args,r);return
    assert r.returncode==0,r.stderr
    return json.loads(r.stdout)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);a=parser.parse_args();a.output.mkdir(parents=True)
    out={};n=1152;t=time.monotonic()
    for mode in ['fixed','revised','selective']:
        p=a.output/mode;cli('init',p,n,'--mode',mode);normal=cli('run',p,n);assert normal==cli('audit',p,n)
        with gzip.open(a.output/(mode+'.jsonl.gz'),'wt') as f:rep=inspect(p,trace=f)
        assert normal['head']==rep['head'];out[mode]=rep
    # Same history, successive process kills (7 committed boundaries, 2 timing directions).
    p=a.output/'interrupted';cli('init',p,n,'--mode','selective');stops=[]
    for i in [2,287,288,575,999,1000,1149]:
        for timing in ['before','after']:
            cli('run',p,n,'--crash',f'{timing}:{i}',kill=True);v=cli('audit',p,n);assert v['completed']==i+int(timing=='after')
            stops.append([i,timing,v['completed']])
    full=cli('run',p,n)
    assert full==cli('audit',p,n) and inspect(p)==out['selective'] and not (p/'staging').exists()
    out['restarts']=dict(stops=stops,final_head=full['head']);out['elapsed_s']=time.monotonic()-t
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
