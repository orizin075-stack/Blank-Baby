from pathlib import Path
import sys,subprocess,json,hashlib
b=Path(__file__).resolve().parent
def check(c,msg):
    if not c:raise ValueError(msg)
def run(*args):return subprocess.check_output([sys.executable,'-B',*map(str,args)],text=True)
files=json.loads((b/'MANIFEST.json').read_bytes())
actual={p.relative_to(b).as_posix() for p in b.rglob('*') if p.is_file() and p!=b/'MANIFEST.json' and '__pycache__' not in p.parts}
check(set(files)==actual,'manifest membership')
for n,s in files.items():check(hashlib.sha256((b/n).read_bytes()).hexdigest()==s,n)
parent=b/'TUKUYO_Soul_Definition_Lab_1_1'
print(run(parent/'verify_package.py'))
check(json.loads(run(b/'proof.py'))==json.loads((b/'proof_results.json').read_bytes()),'proof result changed')
print(run(b/'deliver.py','audit',parent/'evidence/ablation',b/'issued/ablation.json',b/'example'))
print('PASS: manifest, parent replay, cohort contrasts, grid optimum, race contrast and signed delivery.')
