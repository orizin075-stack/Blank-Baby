"""Laboratory service. No planner imports. Fixed binary service profiles, logical clock."""
import hashlib
from pathlib import Path
def late_for(world,large,busy,ordinary,kind,i):
    if world=='size':return large
    if world=='load':return busy
    if world=='lane':return ordinary
    if world=='size_and_load':return large and busy
    if world=='size_or_load':return large or busy
    if world=='lane_or_congestion':return ordinary or (large and busy)
    if world=='xor':return large!=busy
    if world=='hidden_kind':return kind=='normal'
    if world=='post_change':return kind=='normal' and i>=4
    if world=='partial_change':return kind=='normal' and i>=4 and large
    if world=='alternating':return i%2
    raise ValueError(world)
def dispatch(root,i,c,kind,world,wait=False):
    large,busy,ordinary=c
    d=root/str(i);d.mkdir(parents=True);q=d/'queue';q.mkdir()
    for j in range(3 if busy else 0):(q/str(j)).touch()
    payload=hashlib.sha256(f'{kind}:{i}'.encode()).digest()*(8 if large else 1)
    src=d/('ordinary' if ordinary else 'test');src.write_bytes(payload)
    is_late=not wait and late_for(world,int(src.stat().st_size>32),int(any(q.iterdir())),int(src.name=='ordinary'),kind,i)
    dest=d/('tick2' if is_late else 'tick1')/'received';dest.parent.mkdir();dest.write_bytes(src.read_bytes())
    out=list(d.glob('tick*/received'))
    if len(out)!=1 or out[0].read_bytes()!=payload:raise ValueError('readback')
    return int(out[0].parent.name=='tick2')
