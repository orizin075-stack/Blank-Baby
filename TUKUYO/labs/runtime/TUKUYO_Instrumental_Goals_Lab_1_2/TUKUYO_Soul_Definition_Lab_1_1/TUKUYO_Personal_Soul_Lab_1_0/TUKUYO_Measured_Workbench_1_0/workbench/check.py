"""Check published evidence from signed states and actual bytes; no import of lab runner or meter."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from locate import system   # fusion r13: the fused system (or the package's own copy, where it is)
SYS=system()[0];sys.path.insert(0,str(SYS/'tools'))
from v1022_7_9_experience_verifier import verify
from v1022_7_evidence_verifier import verify_envelope
def require(x,why):
    if not x:raise ValueError(why)
def read(p):return json.loads(p.read_bytes())
def checksum(b):return hashlib.sha256(b).hexdigest()
def check(root):
    owner=root/'individual';res=read(root/'result.json');case=res['case'];r=verify(owner);require(r['ok'],str(r))
    expected={'loss-praise':(True,True,6,2,True),'loss-criticism':(True,False,6,2,True),'exact-praise':(False,True,6,2,False),'exact-criticism':(False,False,6,2,False),
              'no-measurement':(True,True,0,0,False),'other-person':(True,True,0,0,False),'one-episode':(True,True,3,1,False),'two-stations':(True,True,4,0,False)}
    crlf,praise,mcount,eligible,switch=expected[case]
    history=read(owner/'evidence_bound_soul/STATE.json')['state']['decisions']
    state=read(owner/'experience_provenance/STATE.json')['state'];require(state['identity']['individual_id']=='LAB-'+case,'owner')
    require(len(history)==len(res['decisions'])==3,'decision count')
    sources={t['certificate']['payload']['source_id']:t['certificate']['payload'] for t in state['sources']}
    copies=read(root/'readbacks.json');require(len(copies)==9,'nine signed readbacks')
    external={}
    for env in copies:
        q=env['payload'];raw=q['raw_evidence'];n,i=raw['episode'],raw['station'];src=sources[q['source_id']]
        require(type(n) is int and n in range(3) and type(i) is int and i in range(3) and (n,i) not in external,'unique file slot')
        require(src['source_class']==q['source_class']=='external_observation' and src['source_id']==f'src-{i}' and verify_envelope(env,src['producer_public_key']),'readback source signature')
        require(q['individual_id']==state['identity']['individual_id'] and q['policy_sha256']==state['policy_sha256'] and q['decision_sha256']==history[n]['decision_sha256'] and q['chosen']==history[n]['chosen'],'signed readback subject')
        external[n,i]=env
    meters={};teachers={}; bindings=state['bindings']
    for b in bindings:
        q=b['report']['payload'];raw=q['raw_evidence'];n=raw['episode'];require(type(n) is int and 0<=n<=1,'training frontier')
        require(q['decision_sha256']==history[n]['decision_sha256'] and q['chosen']==history[n]['chosen'],'decision binding')
        if q['source_class']=='teacher':
            require(raw=={'episode':n,'advice':praise} and q['source_id']=='src-3' and n not in teachers,'advice')
            teachers[n]=True;ok=praise
        else:
            station=raw['station'];require(q['source_class']=='external_observation' and q['source_id']==f'src-{station}' and station in range(3) and (n,station) not in meters,'origin');meters[n,station]=raw;ok=raw['byte_equal']
        values=q['outcomes'];require(all(values[k]==(1 if ok else -1) for k in ['self_wellbeing','others_wellbeing','future_self','truth_consistency']) and values['bodily_cost']==(0 if ok else .8),'task rubric')
    wantkeys={(n,i) for n in range(2) for i in range(3) if mcount==6 or mcount==3 and n==0 or mcount==4 and i<2}
    require(set(meters)==wantkeys and set(teachers)=={0,1} and res['measurement_reports']==mcount and res['teacher_reports']==2,'channel counts')
    for n,(row,claimed) in enumerate(zip(history,res['decisions'])):
        choice=row['chosen'];require(choice==('byte_copy' if n==2 and switch else 'text_copy'),'actual choice')
        v=row['experience_learning']['options']['text_copy'];require(v['eligible_episode_count']==(eligible if n==2 else 0 if n==0 or eligible==0 else 1),'eligible')
        matches=0
        for i in range(3):
            f=root/'samples'/f'{n}-{i}';src=(f/'source').read_bytes();dst=(f/'output').read_bytes()
            require(src==(b'\r\n' if crlf else b'\n').join([f'station={i}'.encode(),f'episode={n}'.encode(),'記録'.encode(),b'']),'stimulus')
            require(dst==(src if choice=='byte_copy' else src.replace(b'\r\n',b'\n')),'executed action')
            matches+=int(src==dst)
            if (n,i) in meters:require(meters[n,i]==external[n,i]['payload']['raw_evidence'],'learning report vs signed readback')
            require(external[n,i]['payload']['raw_evidence']==dict(episode=n,station=i,input_bytes=len(src),output_bytes=len(dst),input_sha256=checksum(src),output_sha256=checksum(dst),byte_equal=src==dst),'readback vs signed evidence')
        require(claimed==dict(episode=n,decision=row['decision_sha256'],choice=choice,eligible=v['eligible_episode_count'],teacher_says_success=praise if n<2 else None,outputs_preserved=matches,source_decisions=[c['decision_sha256'] for c in v['cases']]),'summary vs history')
    if case=='other-person':
        donor=root/'donor';proof=verify(donor);require(proof['ok'],'donor history')
        ds=read(donor/'experience_provenance/STATE.json')['state'];require(ds['identity']['individual_id']=='LAB-DONOR' and ds['policy_sha256']==state['policy_sha256'] and len(ds['bindings'])==6,'foreign measurements')
    require(res['rejected_foreign']==(6 if case=='other-person' else 0),'foreign attempts')
    return {'case':case,'signed_decisions':len(history),'teacher_records':len(teachers),'measured_records':len(meters),'actual_files_checked':9,'ok':True}
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1]))))
