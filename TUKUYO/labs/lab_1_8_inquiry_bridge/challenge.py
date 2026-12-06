from pathlib import Path
import sys,shutil,json,subprocess,signal
B=Path(__file__).resolve().parent
def run(rt,runroot,out):
    out.mkdir(parents=True)
    def cmd(h,*args,code=0):
        p=subprocess.run([sys.executable,'-B',str(B/'lab.py'),str(rt),str(h),*args],text=True,capture_output=True)
        if p.returncode!=code:raise RuntimeError((args,p.returncode,p.stderr))
        return json.loads(p.stdout) if not code else p.stderr
    results={};args=['step','--task','archive','--world','mixed_A','--expected-step','4']
    for key in ('before','after','clean','stale_A','stale_B'):
        h=out/key;mix='110' if key=='stale_B' else '101';shutil.copytree(runroot/('history-'+mix),h)
        if key.startswith('stale'):
            row=cmd(h,'step','--task','archive','--world',key);results[key]={'row':row,'audit':cmd(h,'audit')}
            assert row['routes'][mix]['read']['bad'] and row['cost']>=40
            continue
        if key!='clean':
            cmd(h,*args,'--stop',key,code=-signal.SIGKILL)
            cut=cmd(h,'audit');assert cut['n']==(4 if key=='before' else 5) and cut['whole'] and cut['replay']
        if key!='after':cmd(h,*args)
        assert 'STALE_STEP' in cmd(h,*args,code=1)
        final=cmd(h,'audit');assert final['n']==5 and final['whole'] and final['replay']
        state=json.loads((h/'individual/experience_provenance/STATE.json').read_bytes())['state']
        # Native signatures can include time-dependent records; compare functional outputs.
        raw=state['bindings'][-1]['report']['payload']['raw_evidence'];results[key]=dict(final=final,cut=cut if key!='clean' else None,raw=raw)
    assert results['before']['raw']==results['clean']['raw']==results['after']['raw']
    return results
if __name__=='__main__':
    r=run(*map(Path,sys.argv[1:]));print(json.dumps(r,indent=2))
