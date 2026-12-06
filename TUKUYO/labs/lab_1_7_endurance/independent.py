"""Streaming checker. No imports from pilot, controller, or dispatch modules."""
import argparse,json,hashlib,collections
from pathlib import Path
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def inspect(root,limit=None,trace=None):
    cfg=json.loads((root/'config.json').read_bytes());head=sha(enc(cfg));obs={c:[False,0,0] for c in cfg['permitted']};failures=[]
    files=sorted(root.glob('event-*'),key=lambda x:int(x.name.split('-')[1]))
    if limit is not None:
        assert len(files)>=limit
        files=files[:limit]
    counts=collections.Counter();phases={};samples=[]
    for i,d in enumerate(files):
        r=json.loads((d/'row.json').read_bytes());c=cfg['requests'][i];mode=cfg['mode'];epoch=i//288
        assert r['prev']==head and r['i']==i and r['c']==c and d.name==f'event-{i:03}'
        if c not in obs:act='hold'
        else:
            blocked,visits,good=obs[c]
            if blocked:
                if mode=='fixed':act='hold'
                elif good==2:act='direct'
                else:act='probe' if visits%4==3 else 'hold'
            else:
                blacklist=list(dict.fromkeys(failures)) if mode=='selective' else failures
                if len(blacklist)<2:act='direct'
                elif len(blacklist)>=3:act='hold'
                else:
                    shared=[j for j in range(3) if blacklist[0][j]==blacklist[1][j]]
                    act='direct' if len(shared)==1 and c[shared[0]]!=blacklist[0][shared[0]] else 'hold'
        observed='hold' if not r['direct'] else ('probe' if r['why']=='probe' else 'direct')
        assert act==observed,(i,c,act,observed)
        would_late=c[0]=='1' and (epoch%2==0 or c[1]=='1')
        late=act!='hold' and would_late
        assert late==r['late']
        payload=hashlib.sha256(f'normal:{i+4}'.encode()).digest()*(1+7*int(c[0]))
        output=d/'output';received=list(output.glob('*/*/received'))
        assert len(received)==1 and received[0].read_bytes()==payload and received[0].parent.name==('tick2' if late else 'tick1')
        assert {str(f.relative_to(output)):sha(f.read_bytes()) for f in output.rglob('*') if f.is_file()}==r['outputs']
        if c in obs:
            if late:failures.append(c);obs[c]=[True,0,0]
            elif obs[c][0]:
                obs[c][1]+=1
                if act=='probe':obs[c][2]+=1
        metric=act+('_late' if late else '_ok') if act!='hold' else act
        counts[metric]+=1
        per=phases.setdefault(str(epoch),{}).setdefault(c,{})
        per[metric]=per.get(metric,0)+1
        if trace:trace.write(json.dumps(r,separators=(',',':'))+'\n')
        head=sha(enc(r))
    return dict(n=len(files),head=head,counts=counts,phases=phases)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path);a.add_argument('--n',type=int);v=a.parse_args();print(json.dumps(inspect(v.root,v.n)))
