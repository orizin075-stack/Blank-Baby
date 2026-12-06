from pathlib import Path
import hashlib,json,subprocess,sys
root=Path(__file__).resolve().parent
for k,h in json.loads((root/'SHA256SUMS.json').read_bytes()).items():
    if hashlib.sha256((root/k).read_bytes()).hexdigest()!=h:raise ValueError('checksum: '+k)
subprocess.run([sys.executable,'-B',str(root/'TUKUYO_Measured_Workbench_1_0/verify_workbench.py')],check=True)
subprocess.run([sys.executable,'-B',str(root/'soul/verify.py'),str(root/'evidence')],check=True)
