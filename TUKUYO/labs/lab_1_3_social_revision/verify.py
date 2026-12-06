"""Verify all release members, unpack the pinned parent in isolation, rerun both public experiments."""
from pathlib import Path
import hashlib,subprocess,sys,zipfile,tempfile,json,os
b=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok:raise ValueError(msg)
m=json.loads((b/'MANIFEST.json').read_bytes())
files={f.relative_to(b).as_posix() for f in b.rglob('*') if f.is_file() and f!=b/'MANIFEST.json' and '__pycache__' not in f.parts and f.relative_to(b).parts[0]!='TUKUYO_Instrumental_Goals_Lab_1_2'}
check(set(m)==files,'membership')
for n,h in m.items():check(hashlib.sha256((b/n).read_bytes()).hexdigest()==h,n)
name='TUKUYO_Instrumental_Goals_Lab_1_2';z=b/(name+'.zip')
check(hashlib.sha256(z.read_bytes()).hexdigest()=='de61a750560bd00a291c99523a63dfadf8fc22d0be81efaefb0f8fd5e81d0957','parent hash')
with tempfile.TemporaryDirectory() as t:
    with zipfile.ZipFile(z) as f:check(f.testzip() is None,'parent crc');f.extractall(t)
    parent=Path(t)/name
    subprocess.run([sys.executable,'-B',str(parent/'verify.py')],check=True)
    env=dict(os.environ,TUKUYO_LAB12=str(parent))
    out=subprocess.check_output([sys.executable,'-B',str(b/'verify_experiment.py')],env=env)
    check(json.loads(out)==json.loads((b/'results.json').read_bytes()),'result mismatch')
print('PASS: parent, signatures, outcomes, controls, adaptation, counterexample, finite utility and order audit.')
