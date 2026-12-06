"""Local delivery pilot with replayable commits. Python 3.12 / Linux or WSL."""
import argparse,fcntl,hashlib,itertools,json,os,shutil,signal,sys,zipfile
from pathlib import Path
from contextlib import contextmanager
B=Path(__file__).resolve().parent;N='TUKUYO_Contrast_Lab_1_5';Z=B/(N+'.zip')
H='fdca6df7fa91ce6e375cf90274b39f175333b887b1ecbeb0968119597e563466'
def check(x,m):
    if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def pin():
    check(sha(Z.read_bytes())==H,'parent changed')
    sys.path.insert(0,str(Z)+'/'+N)
def setup(root,world,mode):
    with zipfile.ZipFile(Z) as z:r=json.loads(z.read(N+'/results.json'))['worlds'][world]
    root.mkdir(parents=True)
    cfg={'world':world,'mode':mode,'parent':H,'permitted':sorted(c for c,y in r['normal_calibration'] if not y and r['shadow_table'].get(c)==0),'requests':[x[0] for x in r['actions']['real_corroborated']['rows']]}
    (root/'config.json').write_bytes(dump(cfg))
def decision(c,allowed,mode,past):
    bad=[r['c'] for r in past if r['direct'] and r['late']]
    if c not in allowed:return False,'no_matching_baseline'
    if c in bad:return False,'previous_failure'
    if mode=='local' or len(bad)<2:return True,'eligible'
    if mode=='global':return False,'all_paused'
    first,second=bad[:2]
    same=[i for i in range(3) if first[i]==second[i]]
    if len(same)!=1 or len(bad)>=3:return False,'all_paused'
    i=same[0]
    if c[i]==first[i]:return False,'shared_feature_paused'
    return True,'contrasting_group'
def fingerprint(p):
    return {f.relative_to(p).as_posix():sha(f.read_bytes()) for f in sorted(p.rglob('*')) if f.is_file()}
@contextmanager
def lock(root):
    with (root/'writer.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX);yield
def replay(root):
    cfg=read(root/'config.json');head=sha(dump(cfg));rows=[]
    for i,p in enumerate(sorted(root.glob('event-*'),key=lambda e:int(e.name[6:]))):
        check(p.name==f'event-{i:03}' and i<len(cfg['requests']),'sequence')
        r=read(p/'row.json');c=cfg['requests'][i]
        direct,why=decision(c,cfg['permitted'],cfg['mode'],rows)
        check((r['i'],r['c'],r['prev'],r['direct'],r['why'])==(i,c,head,direct,why),'decision replay')
        obs=p/'output';files=list(obs.glob('*/*/received'))
        check(len(files)==1 and files[0].parent.name in ('tick1','tick2') and int(files[0].parent.name=='tick2')==r['late'],'arrival')
        payload=hashlib.sha256(f'normal:{i+4}'.encode()).digest()*(8 if c[0]=='1' else 1)
        check(files[0].read_bytes()==payload and fingerprint(obs)==r['outputs'],'readback')
        head=sha(dump(r));rows.append(r)
    return cfg,rows,head
def result(cfg,rows,head):
    return dict(world=cfg['world'],mode=cfg['mode'],completed=len(rows),direct=sum(r['direct'] for r in rows),late=sum(r['late'] for r in rows),wait=sum(not r['direct'] for r in rows),head=head)
def run(root,limit,crash=None):
    from service import dispatch
    with lock(root):
        cfg,rows,head=replay(root);tmp=root/'staging'
        if tmp.exists():shutil.rmtree(tmp)
        for i in range(len(rows),min(limit,len(cfg['requests']))):
            c=cfg['requests'][i];direct,why=decision(c,cfg['permitted'],cfg['mode'],rows)
            tmp.mkdir()
            y=dispatch(tmp/'output',i+4,tuple(map(int,c)),'normal',cfg['world'],not direct)
            row=dict(i=i,c=c,prev=head,direct=direct,why=why,late=y,outputs=fingerprint(tmp/'output'))
            (tmp/'row.json').write_bytes(dump(row))
            if crash==f'before:{i}':os.kill(os.getpid(),signal.SIGKILL)
            tmp.rename(root/f'event-{i:03}')
            if crash==f'after:{i}':os.kill(os.getpid(),signal.SIGKILL)
            rows.append(row);head=sha(dump(row))
        return result(cfg,rows,head)
def main():
    p=argparse.ArgumentParser();p.add_argument('cmd',choices=['new','run','audit']);p.add_argument('root',type=Path);p.add_argument('--world',choices=['post_change','partial_change'],default='partial_change');p.add_argument('--mode',choices=['local','global','scoped'],default='scoped');p.add_argument('--until',type=int,default=24);p.add_argument('--crash',help=argparse.SUPPRESS);a=p.parse_args()
    pin()
    if a.cmd=='new':setup(a.root,a.world,a.mode)
    if a.cmd=='run':r=run(a.root,a.until,a.crash)
    else:
        with lock(a.root):r=result(*replay(a.root))
    print(json.dumps(r))
if __name__=='__main__':main()
