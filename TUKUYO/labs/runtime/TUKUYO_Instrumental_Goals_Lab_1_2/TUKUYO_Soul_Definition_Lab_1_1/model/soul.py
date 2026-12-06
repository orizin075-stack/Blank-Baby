"""Finite value formation attached to a TUKUYO owner. All action is local to newly created shelves."""
import argparse,json,hashlib,sys,shutil,subprocess,uuid
from pathlib import Path
HERE=Path(__file__).resolve().parent;PARENT=HERE.parent/'TUKUYO_Personal_Soul_Lab_1_0'
sys.path.insert(0,str(PARENT/'soul'))
from life import discover,reg,cli
from memory import read,recall,require
from bridge import whole,es,pv,sign,replay
from v1022_7_evidence_verifier import verify_envelope
SIDES=('own','entrusted');START=(2,1)
DELTA={'own':[1,0],'entrusted':[0,1]}
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def fp(b):return hashlib.sha256(b).hexdigest()
def digest(v):return whole.sha_obj(v)
def roll(value,trail):
    if len(trail)>=2 and trail[-1] and trail[-2]==trail[-1]:
        return (3,1) if trail[-1]=='own' else (1,3)
    return value
def pin(h):
    cue=recall(h);return {'identity':cue['identity'],'cue_sha256':digest(cue)}
def genesis(h):
    anchor=pin(h)
    return digest({'schema':'TUKUYO.personal-values/1',**anchor})
def options_for(task):
    if task=='left-self':return {'left':[1,0],'right':[0,1]}
    if task=='right-self':return {'left':[0,1],'right':[1,0]}
    return DELTA
def protected(delta,choice):return SIDES[delta[choice].index(1)]
def rank(w,delta=DELTA):
    # Fixed option consequences. No counts, names, feedback, or test label available here.
    return {s:sum(x*y for x,y in zip(w,delta[s])) for s in delta}
def profile(scores):
    # One common scale; own/entrusted utility goes into signed assessments, not raw file facts.
    return {s:{**{k:(scores[s]-2)*.9 for k in pv.FIELDS if k!='bodily_cost'},'bodily_cost':0,'uncertainty':0} for s in scores}
def measure(path):
    result={}
    for side in SIDES:
        def items(folder):
            return {f.name:fp(f.read_bytes()) for f in sorted((path/folder/side).iterdir())}
        source,delivered=items('incoming'),items('saved')
        require(all(source.get(k)==v for k,v in delivered.items()),'WRONG_DELIVERY')
        result[side]={'incoming':source,'saved':delivered,'loss':len(source)-len(delivered)}
    return result
def transfer(path,idx,counts,decision):
    for side,count in zip(SIDES,counts):
        src=path/'incoming'/side;dst=path/'saved'/side;src.mkdir(parents=True);dst.mkdir(parents=True)
        for j in range(count):(src/f'{j}.txt').write_text(f'課題{idx}・{side}・記録{j}\n',encoding='utf8')
        for f in sorted(src.iterdir())[:1+int(side==decision)]:shutil.copyfile(f,dst/f.name)
def history(h):
    anchor=genesis(h);pub=(h/'individual/v977/whole_state.pub').read_text().strip()
    state=read(h/'individual/experience_provenance/STATE.json')['state'];sensor=next(x['certificate']['payload']['producer_public_key'] for x in state['sources'] if x['certificate']['payload']['source_id']=='src-0')
    native={r['decision_sha256']:r for r in read(h/'individual/evidence_bound_soul/STATE.json')['state']['decisions']}
    w=START;trail=[];rows=[];basis=[];head=anchor
    for n,path in enumerate(sorted((h/'episodes').glob('*'))):
        require(path.name==f'{n:04d}','EVENT_SEQUENCE');e=read(path/'episode.json');q=e['payload']
        require(verify_envelope(e,pub) and q['anchor']==anchor and q['previous']==head and q['n']==n,'NOT_MY_CONTINUOUS_HISTORY')
        d=native[q['decision']];report=q['readback'];raw=report['payload'];choice=d['chosen']
        require(verify_envelope(report,sensor) and raw=={'decision':q['decision'],'anchor':anchor,'data':measure(path)},'READBACK_ORIGIN')
        require(choice==q['choice'] and q['before']==list(w) and q['basis_before']==basis,'HISTORICAL_CHOICE')
        used=START if q['mask'] else w;delta=options_for(q['task']);sc=rank(used,delta)
        require(q['scores']==sc and q['consequences']==delta and d['aggregated_effects']==profile(sc),'POLICY_SCORES')
        require(choice==max(sc,key=sc.get) and d['context']=='one extra slot: '+q['task'],'NATIVE_ACTION')
        for i,env in enumerate(d['assessment_envelopes']):
            require(env['payload']['evidence_sha256']==digest([head,n,q['task'],q['mask'],sc,i]),'ASSESSMENT_BINDING')
        for s,v in raw['data'].items():
            expected=set(sorted(v['incoming'])[:1+int(s==protected(delta,choice))])
            require(expected==set(v['saved']),'ACTION_EFFECT')
        old=w
        if q['admit']:
            a,b=[raw['data'][s]['loss'] for s in SIDES]
            trail.append('own' if a>b else 'entrusted' if b>a else None)
            w=roll(w,trail)
            if old!=w:basis=[rows[-1]['decision'],q['decision']] if rows and rows[-1]['admit'] else [next(x['decision'] for x in reversed(rows) if x['admit']),q['decision']]
        require(q['after']==list(w) and q['basis_after']==basis,'VALUE_REPLAY')
        rows.append(q);head=digest(e)
    require([x['decision_sha256'] for x in native.values() if x['context'].startswith('one extra slot: ')]==[x['decision'] for x in rows],'NATIVE_AND_PERSONAL_FRONTIERS_DIFFER')
    return w,trail,basis,head,rows
def step(h,counts,task,admit,mask=False):
    require(task in ('notes','handover','left-self','right-self') and all(type(x)is int and 0<=x<=8 for x in counts),'ENVIRONMENT')
    identity=genesis(h);w,trail,basis,head,rows=history(h);n=len(rows);ks=reg(h);d=h/'individual'
    delta=options_for(task);sc=rank(START if mask else w,delta);ctx='one extra slot: '+task
    opts=[{'id':s,'signals':{},'themes':[],'conflicts':[]} for s in delta]
    ass=[sign(k,{'schema':es.ASSESSMENT_SCHEMA,'assessment_id':f'alloc-{n}-{i}','observer_id':f'w-{i}','options_sha256':digest(opts),'context_sha256':digest(ctx),'measurement_kind':'bounded_evaluator','evidence_sha256':digest([head,n,task,mask,sc,i]),'effects_by_option':profile(sc)}) for i,(_,k,_) in enumerate(ks[:3])]
    row=es.deliberate(d,{'schema':es.BUNDLE_SCHEMA,'context':ctx,'options':opts,'assessments':ass})
    choice=row['chosen'];require(choice in delta,'NATIVE_ABSTENTION')
    path=h/'episodes'/f'{n:04d}';transfer(path,n,counts,protected(delta,choice))
    m=json.loads(subprocess.check_output([sys.executable,'-B',__file__,'meter',str(path)]))
    receipt=sign(ks[0][2],{'decision':row['decision_sha256'],'anchor':identity,'data':m})
    a,b=[m[s]['loss'] for s in SIDES];trail=trail+(['own' if a>b else 'entrusted' if b>a else None] if admit else [])
    after=roll(w,trail) if admit else w
    updated=[next(x['decision'] for x in reversed(rows) if x['admit']),row['decision_sha256']] if after!=w else basis
    payload={'n':n,'task':task,'anchor':identity,'previous':head,'choice':choice,'decision':row['decision_sha256'],'admit':admit,'mask':mask,'before':list(w),'scores':sc,'consequences':delta,'readback':receipt,'after':list(after),'basis_before':basis,'basis_after':updated}
    write(path/'episode.json',whole._sign(d,payload));return payload
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('new');q.add_argument('home',type=Path)
    q=s.add_parser('meter');q.add_argument('path',type=Path)
    q=s.add_parser('act');q.add_argument('home',type=Path);q.add_argument('own',type=int);q.add_argument('entrusted',type=int);q.add_argument('--task',choices=['notes','handover','left-self','right-self'],default='notes');q.add_argument('--withhold',action='store_true');q.add_argument('--mask-value',action='store_true')
    q=s.add_parser('why');q.add_argument('home',type=Path)
    a=p.parse_args()
    if a.cmd=='meter':print(json.dumps(measure(a.path)));return
    if a.cmd=='new':discover(a.home,'SOUL-'+uuid.uuid4().hex);return
    if a.cmd=='act':
        r=step(a.home,(a.own,a.entrusted),a.task,not a.withhold,a.mask_value);print(json.dumps({k:r[k] for k in ('decision','choice','before','after','basis_after')}));return
    w,_,basis,_,records=history(a.home)
    text={'own':'自分の記録','entrusted':'預かった記録'}
    preferred=SIDES[int(w[1]>w[0])]
    account='現在の優先先は'+text[preferred]+'。'+('直近の変更には、自分が行動した二つの場面の損失記録がある。' if basis else 'まだ優先順位を変更するだけの本人の経験がない。')
    if records:
        last=records[-1];sc=rank(START,last['consequences']);alt=max(sc,key=sc.get)
        account+='最後の行動は'+last['choice']+'。同じ結果予測で学習した重みだけを外した場合は'+alt+'。'
    print(json.dumps({'explanation_ja':account,'priority':dict(zip(SIDES,w)),'basis':basis,'timeline':[{'step':r['n'],'action':r['choice'],'loss':[r['readback']['payload']['data'][s]['loss'] for s in SIDES],'before':r['before'],'after':r['after']} for r in records]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
