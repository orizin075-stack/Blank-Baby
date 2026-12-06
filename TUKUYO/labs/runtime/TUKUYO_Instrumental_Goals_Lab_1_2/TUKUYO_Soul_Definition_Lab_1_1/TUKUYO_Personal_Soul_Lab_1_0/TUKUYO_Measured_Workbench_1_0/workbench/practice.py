"""Practice copying user-supplied UTF-8 data. Makes replicas in a NEW directory; never writes to originals."""
import argparse,json,subprocess,sys,uuid
from pathlib import Path
from diagnose import contrast
from bridge import keys,init,choose,packet,pv,replay,cli,HERE

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,nargs=3,required=True,metavar=('A','B','C'));p.add_argument('--out',type=Path,required=True)
    p.add_argument('--rounds',type=int,default=3,choices=range(2,9));p.add_argument('--advice',choices=['success','failure','none'],default='none')
    a=p.parse_args()
    if len({f.resolve() for f in a.input})!=3:p.error('choose three distinct input files')
    initial=[]
    for f in a.input:
        if not f.is_file() or f.stat().st_size>1024*1024:p.error('each input must be a regular UTF-8 file of at most 1 MiB')
        b=f.read_bytes();b.decode('utf8');initial.append(b)
    a.out.mkdir(exist_ok=False);owner=a.out/'individual';reg=keys();init(owner,'PRACTICE-'+uuid.uuid4().hex,reg);rows=[]
    for n in range(a.rounds):
        row=choose(owner,reg,n);choice=row['chosen']
        if choice not in ('text_copy','byte_copy'):
            rows.append(dict(round=n,choice=choice,status='no_action'));break
        if a.advice!='none':
            at,rep=packet(owner,reg,n,3,row,{'episode':n,'advice':a.advice=='success'});pv.attest(owner,at,rep)
        good=0
        for i,b in enumerate(initial):
            d=a.out/'files'/f'{n}-{i}';d.mkdir(parents=True);s=d/'source';o=d/'output';s.write_bytes(b)
            subprocess.run([sys.executable,'-B',str(HERE/'task.py'),choice,str(s),str(o)],check=True)
            m=json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'meter.py'),str(s),str(o)]));good+=m['byte_equal']
            at,rep=packet(owner,reg,n,i,row,{'episode':n,'station':i,**m});pv.attest(owner,at,rep)
        v=row['experience_learning']['options']['text_copy']
        rows.append(dict(round=n,choice=choice,matching_files=good,eligible_prior_episodes=v['eligible_episode_count'],source_decisions=[x['decision_sha256'] for x in v['cases']]))
    audit=replay(owner);w=cli(owner,'whole-audit');res={'rows':rows,'signed_replay':audit['ok'],'whole_audit':w['ok']}
    if not audit['ok'] or not w['ok']:raise RuntimeError('audit failed')
    mixed=next((x['round'] for x in rows if 0<x.get('matching_files',0)<3),None)
    res['diagnostic']=contrast(a.out/'contrast',a.out/'files',mixed) if mixed is not None else {'triggered':False}
    (a.out/'practice.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
if __name__=='__main__':main()
