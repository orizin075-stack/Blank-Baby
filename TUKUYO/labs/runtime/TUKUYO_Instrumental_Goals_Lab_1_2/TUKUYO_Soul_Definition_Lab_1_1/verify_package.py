from pathlib import Path
import subprocess,sys,hashlib,json
root=Path(__file__).resolve().parent
for k,h in json.loads((root/'CHECKSUMS.json').read_bytes()).items():
    if hashlib.sha256((root/k).read_bytes()).hexdigest()!=h:raise ValueError('mismatched file: '+k)
for cmd in [[root/'TUKUYO_Personal_Soul_Lab_1_0/verify_package.py'],[root/'model/verify.py',root/'evidence']]:subprocess.run([sys.executable,'-B',*map(str,cmd)],check=True)
