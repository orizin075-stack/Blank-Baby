import json,os,subprocess,sys,tempfile,shutil
from pathlib import Path
old,new=(Path(v).resolve() for v in sys.argv[1:3])
with tempfile.TemporaryDirectory() as td:
    t=Path(td);data=t/'individual'
    def py(root,script):
        e={**os.environ,'PYTHONPATH':str(root/'src')}
        p=subprocess.run([sys.executable,'-B','-c',script,str(data)],env=e,capture_output=True,text=True,timeout=45)
        assert p.returncode==0,p.stderr
        return json.loads(p.stdout)
    def cli(root,d,*args,crash=False,expect=True):
        e={**os.environ,'TUKUYO_CANON':str(t/'canon')}
        if crash:e['TUKUYO_CRASH_POINT']='canon:after_line'
        p=subprocess.run([sys.executable,'-B',str(root/'run_tukuyo.py'),'--runtime-trust-file',str(root.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt'),'--data',str(d),*args],env=e,text=True,capture_output=True,timeout=60)
        if crash:assert p.returncode==-9;return
        o=json.loads(p.stdout);assert o.get('ok')==expect,(o,p.stderr)
        return o
    cli(old,data,'init','--individual-id','UPGRADE5')
    cli(old,data,'organism2-init')
    pre="from pathlib import Path;import sys,json;from tukuyo_v977 import whole_state as w;from tukuyo_g4.growth import Unread;from tukuyo_g4.hindsight import Unresolved;from tukuyo_v1022 import canon;d=Path(sys.argv[1]);u=Unread(d);v=Unresolved(d);"
    def write(root,q):
        e=pre+"canon.guard(d,'import-test');u.keep("+repr(q)+",'k','other','U',None);v.keep("+repr(q)+",'k',{'a':'3','b':'5'},'DISAGREE');w.sync(d);canon.note(d,'import-test');print(json.dumps([[x.load().get('counter_format',1),x.load()['next']] for x in (u,v)]))"
        return py(root,e)
    os.environ['TUKUYO_CANON']=str(t/'canon')
    prior=write(old,'old question');assert prior==[[1,2],[1,2]]
    read=py(new,pre+"print(json.dumps([u.load()['next'],v.load()['next']]))")
    after=write(new,'new question');assert read==[2,2] and after==[[2,3],[2,3]]
    past=shutil.copytree(data,t/'snapshot')
    n=cli(new,data,'identity-canon-status')['lines']
    cycles=[]
    for i in range(1,11):
        cli(new,data,'soul-experience','learning','0.6','0.7','--theme','trial'+str(i),crash=True)
        a=cli(new,data,'identity-canon-audit');s=cli(new,data,'whole-audit')
        assert a['state']=='IN_SYNC' and a['lines']==n+i and s['ok'],a
        cycles.append(a['lines'])
    refused=cli(new,past,'soul-experience','learning','0.6','0.7',expect=False)
    assert 'CANON_BEHIND' in refused['error']
    assert cli(new,data,'soul-identity-audit')['ok']
    print(json.dumps(dict(before=prior,read_by_new=read,after=after,first_line=n,lines_after_restart=cycles,old_backup=refused['error'],whole=True,soul=True),indent=1))
