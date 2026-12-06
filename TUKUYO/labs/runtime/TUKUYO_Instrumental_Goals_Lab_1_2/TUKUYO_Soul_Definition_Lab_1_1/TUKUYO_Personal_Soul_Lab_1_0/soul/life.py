"""Build and exercise an individual whose own experiences affect its next actual choice."""
import argparse,base64,json,os,shutil,subprocess,sys,uuid
from pathlib import Path
from memory import features,require,infer,recall,context,read,sha
from bridge import HERE,keys,init,choose,packet,pv,whole,replay,cli,sign,OPTIONS,EFFECTS,es
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from diagnose import contrast
def dump(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
def reg(home):
    return [[Ed25519PrivateKey.from_private_bytes(base64.b64decode(raw)) for raw in group] for group in read(home/'lab-private.json')]
def start(home,name):
    home.mkdir(mode=0o700);keys4=keys()
    with os.fdopen(os.open(home/'lab-private.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as f:
        json.dump([[base64.b64encode(k.private_bytes_raw()).decode() for k in g] for g in keys4],f)
    init(home/'individual',name,keys4)
    return keys4
def copyact(f,b,op):
    f.mkdir(parents=True);s=f/'source';o=f/'output';s.write_bytes(b)
    subprocess.run([sys.executable,'-B',str(HERE/'task.py'),op,str(s),str(o)],check=True)
    return json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'meter.py'),str(s),str(o)]))
def deliberate(home,ks,ctx,n,input_sha256=None):
    asses=[sign(w,{'schema':es.ASSESSMENT_SCHEMA,'assessment_id':f'personal-{n}-{i}','observer_id':f'w-{i}','options_sha256':whole.sha_obj(OPTIONS),'context_sha256':whole.sha_obj(ctx),'measurement_kind':'bounded_evaluator','evidence_sha256':whole.sha_obj(['fixed-prior',ctx,n,i,input_sha256]),'effects_by_option':EFFECTS}) for i,(_,w,_) in enumerate(ks[:3])]
    return es.deliberate(home/'individual',{'schema':es.BUNDLE_SCHEMA,'context':ctx,'options':OPTIONS,'assessments':asses})
def episode(home,ks,n,row,inputs,sub,feed):
    for i,b in enumerate(inputs):
        raw=copyact(home/sub/f'{n}-{i}',b,row['chosen'])
        if feed:
            a,r=packet(home/'individual',ks,n,i,row,dict(episode=n,station=i,**raw));pv.attest(home/'individual',a,r)
def discover(home,name):
    ks=start(home,name);d=home/'individual'
    for n,types in enumerate([[True,False,True],[False,True,True]]):
        data=[('経過'+str(n)+'-'+str(i)+('\r\n' if v else '\n')+'行末').encode() for i,v in enumerate(types)]
        row=choose(d,ks,n);episode(home,ks,n,row,data,'discovery',True)
    diagnosis=contrast(home/'diagnosis',home/'discovery',0);require(diagnosis.get('supported'),'CONTRAST_FAILED')
    cue=infer(home);dump(home/'personal-cue.json',whole._sign(d,cue))
def rehearse(home,feed=True):
    # Form experimental groups from the feature actually inferred, not from an action mapping.
    cue=recall(home);ks=reg(home)
    for n in range(2,6):
        v=(n%2==1);samples=[]
        for i in range(3):
            sep='\r\n' if v else '\n'
            samples.append((f'追試{n}:{i}'+sep+'共有欄').encode())
        ctx=context(cue,samples[0]);require(all(context(cue,b)==ctx for b in samples),'GROUP')
        row=deliberate(home,ks,ctx,n);episode(home,ks,n,row,samples,'practice',feed)
def apply(home,inputs,out):
    require(not out.exists(),'NEW_OUTPUT_REQUIRED');cue=recall(home);ks=reg(home);out.mkdir(parents=True);d=home/'individual';results=[]
    for i,b in enumerate(inputs):
        if not features(b):
            results.append({'input_sha256':sha(b),'chosen':None,'reason':'OUTSIDE_TESTED_FORMAT'});continue
        ctx=context(cue,b);n=len(es.load(d)['decisions']);decision=deliberate(home,ks,ctx,n,sha(b))
        v=decision['experience_learning']['options']['text_copy'];chosen=decision['chosen'];m=copyact(out/str(i),b,chosen) if chosen else None
        cases=[{'decision':k['decision_sha256'],'reports':k['origin']['report_sha256s'],'prediction_error':k['prediction_error']} for k in v['cases']]
        results.append({'input_sha256':sha(b),'chosen':chosen,'matched':m['byte_equal'] if m else None,'context':ctx,'eligible':len(cases),'decision':decision['decision_sha256'],'cases':cases,'cue_basis':cue['basis_decisions']})
    require(replay(d)['ok'] and cli(d,'whole-audit')['ok'],'POST_ACTION_AUDIT')
    dump(out/'choices.json',results);dump(out/'signed-choices.json',whole._sign(d,{'schema':'personal-actions/1','identity':cue['identity'],'choices_sha256':whole.sha_obj(results),'cue_sha256':whole.sha_obj(cue)}));return results
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('grow');q.add_argument('home',type=Path)
    q=s.add_parser('copy');q.add_argument('home',type=Path);q.add_argument('out',type=Path);q.add_argument('inputs',nargs='+',type=Path)
    q=s.add_parser('why');q.add_argument('home',type=Path);q.add_argument('--decision')
    a=p.parse_args()
    if a.cmd=='grow':
        discover(a.home,'SOUL-'+uuid.uuid4().hex);rehearse(a.home);print('personal cue and practice ready')
    elif a.cmd=='why':
        from reflection import explain
        print(json.dumps(explain(a.home,a.decision),ensure_ascii=False,indent=2))
    else:
        for f in a.inputs:require(f.is_file() and f.stat().st_size<=1024*1024,'INPUT_SIZE')
        for r in apply(a.home,[f.read_bytes() for f in a.inputs],a.out):print(r['chosen'],r.get('matched'),r.get('eligible',0))
if __name__=='__main__':main()
