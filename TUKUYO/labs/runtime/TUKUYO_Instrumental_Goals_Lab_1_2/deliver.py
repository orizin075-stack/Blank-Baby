"""Run one delivery for a live local individual, or audit a public receipt."""
import argparse, tempfile
from pathlib import Path
from goal import verified,read,write,whole,digest,require,verify_envelope
from world import act,initialize
from goal_readback import meter
def check(h,s,p):
    g=verified(h,s);r=read(p/'receipt.json');q=r['payload']
    require(verify_envelope(r,(h/'individual/v977/whole_state.pub').read_text().strip()) and q['goal_envelope']==digest(s),'RECEIPT_BINDING')
    kind=q['kind'];role=q['role'];k,u,n=q['world']
    require(q['counts']==meter(p,kind),'READBACK_MISMATCH')
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)/'replay';initialize(d,kind,k,u,n)
        probe=act(d,kind,role,g['goals'])
        require(probe==q['probe'] and meter(d,kind)==q['counts'],'REPLAY_MISMATCH')
        def snapshot(root):
            return {f.relative_to(root):f.read_bytes() for f in root.rglob('*') if f.is_file() and f.relative_to(root).as_posix() not in ('allocation.lock','receipt.json')}
        require(snapshot(d)==snapshot(p),'RAW_FILE_MISMATCH')
    return q
def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['act','audit']);p.add_argument('home',type=Path);p.add_argument('goal',type=Path);p.add_argument('directory',type=Path);p.add_argument('--kind',choices=['shelf','calendar'],default='shelf');p.add_argument('--role',choices=['own','entrusted'],default='entrusted')
    p.add_argument('--world',type=int,nargs=3,metavar=('CAPACITY','OCCUPIED','REQUESTED'),default=[9,4,8]);a=p.parse_args()
    h,s,d=a.home,read(a.goal),a.directory
    if a.command=='act':
        g=verified(h,s);k,u,n=a.world;require(0<=u<=k<=128 and 0<=n<=128,'WORLD_LIMIT')
        initialize(d,a.kind,k,u,n);probe=act(d,a.kind,a.role,g['goals'])
        write(d/'receipt.json',whole._sign(h/'individual',dict(schema='TUKUYO.goal-action/1',goal_envelope=digest(s),kind=a.kind,role=a.role,world=a.world,probe=probe,counts=meter(d,a.kind))))
    print(check(h,s,d)['counts'])
if __name__=='__main__':main()
