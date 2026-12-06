"""Research adapter. Controller sees condition and previous outcomes only."""
import sys, argparse
from pathlib import Path
import pilot as p
def revised(c,allowed,mode,past):
    if mode=='fixed':return p_original(c,allowed,'scoped',past)
    if c not in allowed:return False,'outside'
    rv=[r for r in past if r['c']==c]
    last=next((j for j in range(len(rv)-1,-1,-1) if rv[j]['direct'] and rv[j]['late']),None)
    if last is None:
        if mode=='selective':
            # Count different failed conditions, not repeat measurements of one condition.
            unique={}
            for r in past:
                if r['direct'] and r['late']:unique.setdefault(r['c'],r)
            return p_original(c,allowed,'scoped',unique.values())
        return p_original(c,allowed,'scoped',past)
    since=rv[last+1:]
    if sum(r['why']=='probe' and not r['late'] for r in since)>=2:return True,'reopened'
    return (True,'probe') if (len(since)+1)%4==0 else (False,'paused')
p_original=p.decision
def main():
    import json
    a=argparse.ArgumentParser();a.add_argument('cmd',choices=['init','run','audit']);a.add_argument('root',type=Path);a.add_argument('n',type=int);a.add_argument('--mode',choices=['fixed','revised','selective'],default='revised');a.add_argument('--crash');v=a.parse_args()
    p.pin()
    import service
    fn=service.dispatch
    def world(d,i,c,k,w,wait=False):
        w='size' if ((i-4)//288)%2==0 else 'size_and_load'
        return fn(d,i,c,k,w,wait)
    service.dispatch=world;p.decision=revised
    if v.cmd=='init':
        p.setup(v.root,'partial_change','scoped');f=v.root/'config.json';cfg=p.read(f);seq=cfg['requests'];cfg.update(mode=v.mode,requests=(seq*((v.n+23)//24))[:v.n],world='size_to_size_and_load_every_288');f.write_bytes(p.dump(cfg))
    if v.cmd=='run':res=p.run(v.root,v.n,v.crash)
    else:
        with p.lock(v.root):res=p.result(*p.replay(v.root))
    print(json.dumps(res))
if __name__=='__main__':main()
