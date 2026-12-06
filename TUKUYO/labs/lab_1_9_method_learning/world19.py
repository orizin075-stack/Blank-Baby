"""Closed byte experiment. Worlds supplied to execution only."""
from collections import deque
import hashlib,os
def synth():
    # Find a plan that both measures and publishes the same immutable material.
    edges={'measure_live':(set(),{'live_seen'}),'publish_live':({'live_seen'},{'published_live'}),
           'reserve':(set(),{'held'}),'measure_held':({'held'},{'held_seen'}),
           'publish_held':({'held','held_seen'},{'published_measured'})}
    q=deque([(frozenset(),[])]);seen={frozenset()}
    while q:
        st,path=q.popleft()
        if 'published_measured' in st:return path
        for op,(pre,post) in edges.items():
            nxt=st|post
            if pre<=st and nxt not in seen:seen.add(nxt);q.append((nxt,path+[op]))
    raise ValueError('no plan')
def execute(root,n,fees,info,action,preview,actual):
    root.mkdir();kind,k=(action.split('_',1) if action!='keep' else ('keep',None))
    protected=dict(info['route']);bad={};hashes={};cost=0;signal=None;program=[]
    def put(path,bytes_):path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(bytes_)
    payload={c:hashlib.sha256(f'{n}:{c}'.encode()).digest()*2 for c in fees}
    if k is not None:
        cost=fees[k]+int(kind=='pin')
        if kind=='pin':
            program=synth()
            for op in program:
                if op=='reserve':
                    held=root/'stage'/('slow' if actual[k] else 'fast')/'payload';put(held,payload[k])
                elif op=='measure_held':
                    assert held.read_bytes()==payload[k];signal=held.parent.name=='slow'
                elif op=='publish_held' and not signal:
                    dest=root/k/'fast'/'received';dest.parent.mkdir(parents=True);os.link(held,dest)
        else:
            probe=root/'preview'/('slow' if preview[k] else 'fast')/'payload';put(probe,payload[k]);signal=probe.parent.name=='slow'
        from fractions import Fraction as F
        protected[k]=signal or (kind=='preview' and 40*F(info['risk'])>=12)
    for c in fees:
        output=root/c/('slow' if actual[c] and not protected[c] else 'fast')/'received'
        if not output.exists():put(output,payload[c])
        # A successful pin must be the SAME file, not another fresh live read.
        if c==k and kind=='pin' and not signal:assert output.samefile(held)
        assert output.read_bytes()==payload[c]
        bad[c]=output.parent.name=='slow';hashes[c]=hashlib.sha256(output.read_bytes()).hexdigest()
        cost+=12*int(protected[c])+40*int(bad[c])
    return dict(method=kind,target=k,signal=signal,protected=protected,bad=bad,hashes=hashes,cost=cost,program=program)
