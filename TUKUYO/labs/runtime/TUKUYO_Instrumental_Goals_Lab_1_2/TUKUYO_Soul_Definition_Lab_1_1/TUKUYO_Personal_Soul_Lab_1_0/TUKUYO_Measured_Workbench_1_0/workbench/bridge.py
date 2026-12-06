"""Public runtime happy path for a file-copy laboratory with three configured workstations."""
from pathlib import Path
import sys,base64,json,subprocess
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from locate import system   # fusion r13: the fused system (or the package's own copy, where it is)
SYS,ANCHOR=system();BASE=SYS.parent
sys.path[:0]=[str(SYS/'src'),str(SYS/'tools')]
from tukuyo_v1022 import evidence_bound_soul as es,experience_provenance as pv
from tukuyo_v977 import whole_state as whole
from v1022_7_9_experience_verifier import verify as replay

CONTEXT='作業データを元と同じバイト列で複製する'
OPTIONS=[{'id':'text_copy','signals':{'survival':.15},'themes':[],'conflicts':[]},{'id':'byte_copy','signals':{},'themes':[],'conflicts':[]}]
def utility(ok):
    # Fixed task-score proxies, not measurements of feelings or policies supplied by the teacher.
    return dict(zip(pv.FIELDS,(1,1,1,1,0) if ok else (-1,-1,-1,-1,.8)))
EFFECTS={'text_copy':dict(zip((*pv.FIELDS,'uncertainty'),(.6,.8,.8,.8,0,0))),
         'byte_copy':dict(zip((*pv.FIELDS,'uncertainty'),(.55,.55,.55,.55,0,0)))}
def key():return Ed25519PrivateKey.generate()
def pub(k):return base64.b64encode(k.public_key().public_bytes_raw()).decode()
def sign(k,p):return {'payload':p,'public_key':pub(k),'signature':base64.b64encode(k.sign(whole.canon(p))).decode()}
def cli(d,*args):
    cmd=[sys.executable,'-B',str(SYS/'run_tukuyo.py'),'--runtime-trust-file',str(ANCHOR),'--data',str(d),*args]
    return json.loads(subprocess.check_output(cmd))
def keys():return [(key(),key(),key()) for _ in range(4)]
def init(d,name,registry):
    cli(d,'init','--individual-id',name);es.integrate(d)
    for i,(auth,wit,src) in enumerate(registry):
        aid=f'authority-{i}';domain=f'local-config-{i}'
        es.add_authority(d,{'schema':es.AUTHORITY_SCHEMA,'authority_id':aid,'trust_domain':domain,'public_key':pub(auth)})
        es.add_witness(d,sign(auth,{'schema':es.WITNESS_SCHEMA,'certificate_id':f'cert-{i}','observer_id':f'w-{i}','observer_public_key':pub(wit),'authority_id':aid,'trust_domain':domain}))
    pv.integrate(d,'external_channel','byte-lab-v1')
    for i,(auth,_,src) in enumerate(registry):
        teacher=i==3
        pv.add_source(d,sign(auth,{'schema':pv.SOURCE,'source_id':f'src-{i}','authority_id':f'authority-{i}',
           'source_class':'teacher' if teacher else 'external_observation','environment_id':'byte-lab-v1',
           'measurement_kind':'bounded_evaluator' if teacher else 'sensor_reading','producer_public_key':pub(src)}))
def choose(d,registry,n):
    assessments=[sign(w,{'schema':es.ASSESSMENT_SCHEMA,'assessment_id':f'a-{n}-{i}','observer_id':f'w-{i}','options_sha256':whole.sha_obj(OPTIONS),'context_sha256':whole.sha_obj(CONTEXT),'measurement_kind':'bounded_evaluator','evidence_sha256':whole.sha_obj(['prior',n,i]),'effects_by_option':EFFECTS}) for i,(_,w,_) in enumerate(registry[:3])]
    return es.deliberate(d,{'schema':es.BUNDLE_SCHEMA,'context':CONTEXT,'options':OPTIONS,'assessments':assessments})
def packet(d,registry,n,i,decision,raw):
    teacher=i==3
    if teacher:
        if set(raw)!={'episode','advice'} or type(raw['advice']) is not bool:raise ValueError('invalid advisory')
        ok=raw['advice']
    else:
        if set(raw)!={'episode','station','input_bytes','output_bytes','input_sha256','output_sha256','byte_equal'} or raw['station']!=i or raw['episode']!=n:raise ValueError('invalid meter receipt')
        ok=raw['input_sha256']==raw['output_sha256'] and raw['input_bytes']==raw['output_bytes']
        if raw['byte_equal'] is not ok:raise ValueError('inconsistent meter receipt')
    state=pv.load(d);effective=utility(ok);obs=f'w-{i}';kind='bounded_evaluator' if teacher else 'sensor_reading'
    _,wk,sk=registry[i]
    r=sign(sk,{'schema':pv.REPORT,'report_id':f'r-{n}-{i}','source_id':f'src-{i}','source_class':'teacher' if teacher else 'external_observation','environment_id':'byte-lab-v1','measurement_kind':kind,'individual_id':state['identity']['individual_id'],'policy_sha256':state['policy_sha256'],'decision_sha256':decision['decision_sha256'],'chosen':decision['chosen'],'raw_evidence':raw,'outcomes':effective})
    a=sign(wk,{'schema':es.ATTESTATION_SCHEMA,'attestation_id':f'o-{n}-{i}','observer_id':obs,'decision_sha256':decision['decision_sha256'],'chosen':decision['chosen'],'measurement_kind':kind,'evidence_sha256':pv.observer_evidence(r,obs),'source_kind':'external_report' if teacher else 'direct_observation',**effective,'surprise':0,'confidence':.9,'note':'scripted advice' if teacher else 'byte-preservation readback; local laboratory'})
    return a,r
def action(work,n,station,decision,crlf):
    f=work/f'{n}-{station}';f.mkdir(parents=True)
    sep=b'\r\n' if crlf else b'\n';(f/'source').write_bytes(sep.join([f'station={station}'.encode(),f'episode={n}'.encode(),'記録'.encode(),b'']))
    subprocess.run([sys.executable,'-B',str(HERE/'task.py'),decision['chosen'],str(f/'source'),str(f/'output')],check=True)
    m=json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'meter.py'),str(f/'source'),str(f/'output')]))
    return {'episode':n,'station':station,**m}
