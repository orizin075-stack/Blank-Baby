from pathlib import Path
import tempfile,os,subprocess,sys,zipfile,json,hashlib
b=Path(__file__).resolve().parent
def demand(ok,s):
    if not ok:raise ValueError(s)
def fp(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((b/'MANIFEST.json').read_bytes())
actual={p.relative_to(b).as_posix() for p in b.rglob('*') if p.is_file() and p!=b/'MANIFEST.json' and '__pycache__' not in p.parts}
demand(set(m)==actual and all(fp(b/n)==h for n,h in m.items()),'manifest')
with tempfile.TemporaryDirectory() as t:
    root=Path(t);name='TUKUYO_Social_Revision_Lab_1_3';z=b/(name+'.zip')
    demand(fp(z)=='3f450847da16e27a61d1453947c02815bca6c97c3175beb4e8793008defdd754','parent')
    with zipfile.ZipFile(z) as f:f.extractall(root)
    parent=root/name;subprocess.run([sys.executable,'-B',str(parent/'verify.py')],check=True)
    name12='TUKUYO_Instrumental_Goals_Lab_1_2'
    with zipfile.ZipFile(parent/(name12+'.zip')) as f:f.extractall(root)
    env=dict(os.environ,TUKUYO_LAB12=str(root/name12),TUKUYO_LAB13=str(parent))
    for args in [[b/'seal.py'],[b/'study.py',root/'rerun']]:subprocess.run([sys.executable,'-B',*map(str,args)],check=True,env=env)
    for n in ('results.json','traces.json'):demand(fp(root/'rerun'/n)==fp(b/'evidence'/n),'replay '+n)
    def fresh(c,t):return json.loads(subprocess.check_output([sys.executable,'-B',str(b/'reflect.py'),c,str(t)]))
    demand(fresh('active_recovered',5)['request_dummy'] and fresh('active_recovered',7)['try_real_return'] and fresh('privileged_dummy',8)['channel_paused'],'restart')
print('PASS: parent, personal anchor, signatures, physical readbacks, information gates, 1010 switch cases, 8192 short paths, fresh replay.')
