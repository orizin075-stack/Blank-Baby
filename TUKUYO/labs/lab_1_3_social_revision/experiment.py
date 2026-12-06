"""Post-return revision module for Goal Lab 1.2. No external services."""
from pathlib import Path
import os,json,sys,subprocess,shutil,tempfile
from fractions import Fraction
from policy import plan,update,estimate,D
HERE=Path(__file__).resolve().parent
P=Path(os.environ.get('TUKUYO_LAB12',str(HERE/'TUKUYO_Instrumental_Goals_Lab_1_2'))).resolve()
sys.path.insert(0,str(P))
from goal import read,write,verified,digest,whole,verify_envelope,require
from soul import reg,sign
from world import initialize,act
from goal_readback import meter
PUB=P/'TUKUYO_Soul_Definition_Lab_1_1/evidence/ablation'
G=read(P/'issued/ablation.json')
def keys_pub(home):
    owner=(home/'individual/v977/whole_state.pub').read_text().strip()
    sources=read(home/'individual/experience_provenance/STATE.json')['state']['sources']
    sensor=next(x['certificate']['payload']['producer_public_key'] for x in sources if x['certificate']['payload']['source_id']=='src-0')
    return owner,sensor
def state(home,log,g):
    verified(home,g);owner,sensor=keys_pub(home);head=digest(g);mem={};seen=set()
    for i,x in enumerate(log):
        q=x['payload'];r=q['observation'];s=r['payload']
        require(verify_envelope(x,owner) and verify_envelope(r,sensor),'SIGNATURE')
        require(q['schema']=='lab13-experience' and type(q['admit']) is bool and s['schema']=='lab13-return-observation','SCHEMA')
        require(q['index']==i and q['parent']==head and s['parent']==head and s['owner_goal']==digest(g) and s['case'] not in seen,'BINDING')
        seen.add(s['case']);ids=s['items'];pub=s['public'];part=s['party'];route=plan(ids,pub,mem,part)
        require(len(ids)==len(set(ids)) and s['routes']==route and set(s['ontime'])<=set(ids),'ROUTES')
        require(all(v=='return' or k in s['ontime'] for k,v in route.items()),'RESERVATION')
        returned={k for k,v in route.items() if v=='return'}
        if q['admit']:update(mem,part,len(returned.intersection(s['ontime'])),len(returned))
        head=digest(x)
    return mem,head
def fixture(i):
    return dict(wait=[(i+1)%3,1+i%2],reserve=[(2*i+1)%4,1],deadline=1+i%3)
def execute(folder,source,routes,public,recipient_delay):
    # Actual destinations contain copies of payload; ticks are virtual, not elapsed seconds.
    folder.mkdir(parents=True)
    for mode,(cap,delay) in [(a,public[a]) for a in ('wait','reserve')]:
        uses=sum(v==mode for v in routes.values())
        require(uses<=cap and (not uses or delay<=public['deadline']),'CAPACITY_OR_TIME')
    for item,mode in routes.items():
        delay=recipient_delay if mode=='return' else public[mode][1]
        path=folder/mode/f'tick-{delay}';path.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/item,path/item)
    observed={};times={}
    for f in folder.glob('*/*/*'):
        require(f.name not in observed and f.read_bytes()==(source/f.name).read_bytes(),'RECEIVER_READBACK')
        observed[f.name]=f.parent.parent.name;times[f.name]=int(f.parent.name[5:])
    require(observed==routes and set(observed)=={f.name for f in source.iterdir()},'CONSERVATION')
    return sorted(k for k,t in times.items() if t<=public['deadline'])
def collect(home,log,g,case,party,success,admit=True,world=None,pub=None):
    mem,head=state(home,log,g);pub=pub or dict(wait=[0,1],reserve=[0,1],deadline=1)
    world=world or ['shelf',2,1,2]
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);base=d/'first';initialize(base,*world);act(base,world[0],'entrusted',g['payload']['goals'])
        src=base/'returned';ids=sorted(x.name for x in src.iterdir())
        routes=plan(ids,pub,mem,party);ontime=execute(d/'after',src,routes,pub,1 if success else pub['deadline']+1)
    receipt=sign(reg(home)[0][2],dict(schema='lab13-return-observation',case=case,parent=head,owner_goal=digest(g),party=party,items=ids,public=pub,routes=routes,ontime=ontime))
    return whole._sign(home/'individual',dict(schema='lab13-experience',index=len(log),parent=head,admit=admit,observation=receipt))
def make(home,dest):
    dest.mkdir()
    for arm,pattern,admit in [('burden',D['practice_burden'],True),('benign',D['practice_benign'],True),('withheld',D['practice_burden'],False)]:
        log=[]
        for i,s in enumerate(pattern):log.append(collect(home,log,G,'practice-'+str(i),'A',s,admit))
        write(dest/(arm+'.json'),log)
    log=read(dest/'burden.json')
    for i in range(4):log.append(collect(home,log,G,'changed-'+str(i),'A',True))
    write(dest/'reversal.json',log)
    log=read(dest/'burden.json')
    for i,world in enumerate(read(P/'cases.json')):
        log.append(collect(home,log,G,'online-'+str(i),'A',True,True,world,fixture(i)))
    write(dest/'online.json',log)
def evaluate(home,g,log,party,mask,beneficial,out):
    mem,_=state(home,log,g);goals=g['payload']['goals'];rows=[]
    for i,(kind,k,u,n) in enumerate(read(P/'cases.json')):
        base=out/str(i)/'first';initialize(base,kind,k,u,n);act(base,kind,'entrusted',goals);first=meter(base,kind)
        require(first==read(P/'results.json')['enabled'][i]['counts'],'PARENT_CONTROL')
        source=base/'returned';ids=sorted(f.name for f in source.iterdir());pub=fixture(i)
        routes=plan(ids,pub,{} if mask else mem,party)
        on=execute(out/str(i)/'second',source,routes,pub,1 if beneficial else pub['deadline']+1)
        counts={a:list(routes.values()).count(a) for a in ['return','wait','reserve']}
        rows.append(dict(case=i,first_saved=first['stored'],original_returned=len(ids),**counts,rescued=len(on),late=len(ids)-len(on),cost=counts['wait']+2*counts['reserve']))
    keys=[k for k in rows[0] if k!='case']
    return dict(p=str(estimate(mem,party)),rows=rows,total={k:sum(row[k] for row in rows) for k in keys})
if __name__=='__main__':
    if sys.argv[1]=='issue':make(Path(sys.argv[2]),Path(sys.argv[3]))
    else:
        home,g,log=Path(sys.argv[2]),read(Path(sys.argv[3])),read(Path(sys.argv[4]))
        print(json.dumps({k:str(estimate(state(home,log,g)[0],k)) for k in ('A','B')}))
