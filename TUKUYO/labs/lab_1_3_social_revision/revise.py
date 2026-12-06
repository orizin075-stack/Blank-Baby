"""Append one signed local simulation experience to a new file; inspect a personal policy."""
import argparse
from experiment import collect,state,estimate,read,write,plan,Path
p=argparse.ArgumentParser()
p.add_argument('command',choices=['append','inspect']);p.add_argument('home',type=Path);p.add_argument('goal',type=Path);p.add_argument('history',help='input log, or - for empty')
p.add_argument('--party',default='A');p.add_argument('--case');p.add_argument('--output',type=Path);p.add_argument('--recipient',choices=['on-time','late'])
p.add_argument('--world',nargs=3,type=int,default=[2,1,2],metavar=('SIZE','USED','OFFERED'));p.add_argument('--adapter',choices=['shelf','calendar'],default='shelf')
p.add_argument('--wait',type=int,default=0);p.add_argument('--reserve',type=int,default=0);p.add_argument('--withhold',action='store_true')
a=p.parse_args();g=read(a.goal);log=read(Path(a.history)) if a.history!='-' else [];mem,_=state(a.home,log,g)
if a.command=='append':
    if not(a.output and not a.output.exists() and a.case and a.recipient):p.error('provide a new output, unique case and recipient outcome')
    k,u,n=a.world
    if not (0<=u<=k<=128 and 0<=n<=128 and 0<=a.wait<=128 and 0<=a.reserve<=128 and any(x['role']=='entrusted' for x in g['payload']['goals'])):p.error('invalid bounds or no entrusted goal')
    if any(x['payload']['observation']['payload']['case']==a.case for x in log):p.error('case already used')
    pub=dict(wait=[a.wait,1],reserve=[a.reserve,1],deadline=1)
    log=log+[collect(a.home,log,g,a.case,a.party,a.recipient=='on-time',not a.withhold,[a.adapter,k,u,n],pub)]
    mem,_=state(a.home,log,g);write(a.output,log)
print('return estimate:',str(estimate(mem,a.party)),'| evidence:',mem.get(a.party,[]))
