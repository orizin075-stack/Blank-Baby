"""Owner-bound, reproducible cue from personal measured history. No action label is stored in the cue."""
from pathlib import Path
import sys,json,hashlib
LAB=Path(__file__).resolve().parents[1]/'TUKUYO_Measured_Workbench_1_0'/'workbench'
sys.path.insert(0,str(LAB))
from bridge import whole,pv,replay
from v1022_7_evidence_verifier import verify_envelope

def require(x,why):
    if not x:raise ValueError(why)
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def features(b):
    if not b or len(b)>1024*1024 or b'\0' in b:return None
    try:b.decode('utf-8')
    except UnicodeDecodeError:return None
    leftover=b.replace(b'\r\n',b'')
    if b'\r' in leftover or b'\n' not in b or (b'\r\n' in b and b'\n' in leftover):return None
    return {'crlf':b'\r\n' in b,'long':len(b)>=32,'non_ascii':not b.isascii(),'trailing_linebreak':b.endswith(b'\n')}
def infer(home, audit=True):
    d=home/'individual'
    if audit:require(replay(d)['ok'],'PERSONAL_HISTORY_REPLAY_FAILED')
    state=read(d/'experience_provenance/STATE.json')['state'];hist=read(d/'evidence_bound_soul/STATE.json')['state']['decisions']
    require(len(hist)>=2 and all(x['chosen']=='text_copy' and x['context']=='作業データを元と同じバイト列で複製する' for x in hist[:2]),'NO_DISCOVERY_EPISODES')
    heads=[x['decision_sha256'] for x in hist[:2]]; observations=[];slots=set();reports=[]
    for link in state['bindings']:
        q=link['report']['payload']
        if q['decision_sha256'] not in heads or q['source_class']!='external_observation':continue
        raw=q['raw_evidence'];n=heads.index(q['decision_sha256']);i=raw['station']
        require(type(i) is int and i in range(3) and raw['episode']==n and q['source_id']==f'src-{i}' and (n,i) not in slots,'SOURCE_EPISODE')
        f=home/'discovery'/f'{n}-{i}';b=(f/'source').read_bytes();o=(f/'output').read_bytes()
        require(raw['input_sha256']==sha(b) and raw['output_sha256']==sha(o) and raw['byte_equal']==(b==o) and features(b) is not None,'MEASUREMENT_BYTES')
        slots.add((n,i));observations.append((n,features(b),b==o));reports.append(whole.sha_obj(link['report']))
    require(len(slots)==6,'INCOMPLETE_DISCOVERY')
    candidates=[]
    for k in observations[0][1]:
        groups=[[x for x in observations if x[1][k]==v] for v in [False,True]]
        if all({x[0] for x in g}=={0,1} and len({x[2] for x in g})==1 for g in groups) and groups[0][0][2]!=groups[1][0][2]:candidates.append(k)
    require(len(candidates)==1,'NO_UNIQUE_EXPLANATION')
    k=candidates[0]
    # Read the controlled follow-up back from disk. Each pair holds content fixed.
    first=[(home/'discovery'/f'0-{i}'/'source').read_bytes() for i in range(3)]
    first_out=[(home/'discovery'/f'0-{i}'/'output').read_bytes() for i in range(3)]
    templates=[next(b for b,o in zip(first,first_out) if b==o),next(b for b,o in zip(first,first_out) if b!=o),'別の品目\n12 units\n終'.encode()]
    trials=[]
    for idx in range(3):
        same=set();cells={}
        for e in ['LF','CRLF']:
            for op in ['text_copy','byte_copy']:
                f=home/'diagnosis'/f'{idx}-{e}-{op}';b=(f/'source').read_bytes();o=(f/'output').read_bytes();x=features(b)
                require(b==('\n' if e=='LF' else '\r\n').join(templates[idx].decode().splitlines()).encode(),'CONTRAST_SOURCE')
                require(x is not None,'CONTRAST_FORMAT');same.add(b.replace(b'\r\n',b'\n'));cells[e,op]=(x[k],b==o)
                trials.append([idx,e,op,sha(b),sha(o)])
        require(len(same)==1 and cells['LF','text_copy'][0]!=cells['CRLF','text_copy'][0],'CONTRAST_NOT_ISOLATED')
        require(all(ok==next(y for _,xs,y in observations if xs[k]==v) if op=='text_copy' else ok for (_,op),(v,ok) in cells.items()),'CONTRAST_REFUTES_HYPOTHESIS')
    return {'schema':'personal-cue/1','identity':state['identity'],'policy_sha256':state['policy_sha256'],'cue':k,
            'basis_decisions':heads,'basis_reports':sorted(reports),'contrast_sha256':whole.sha_obj(trials)}
def recall(home, foreign=None):
    env=read(foreign if foreign else home/'personal-cue.json');pub=(home/'individual/v977/whole_state.pub').read_text().strip()
    require(verify_envelope(env,pub),'NOT_MY_SIGNED_CUE')
    require(env['payload']==infer(home),'CUE_NOT_SUPPORTED_BY_MY_HISTORY')
    return env['payload']
def context(cue,b):
    x=features(b)
    require(x is not None,'OUTSIDE_TESTED_FORMAT')
    return 'file-copy/personal-cue-v1/'+whole.sha_obj(cue)+'/'+str(int(x[cue['cue']]))
