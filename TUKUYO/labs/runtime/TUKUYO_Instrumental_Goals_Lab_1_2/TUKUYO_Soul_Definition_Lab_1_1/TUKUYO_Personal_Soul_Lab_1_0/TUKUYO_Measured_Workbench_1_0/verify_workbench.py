"""Verify new bundle checksums, the unchanged base release and all public experiment histories."""
from pathlib import Path
import hashlib,json,subprocess,sys
root=Path(__file__).resolve().parent
def main():
    files=json.loads((root/'SHA256SUMS.json').read_bytes())
    for name,digest in files.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:raise ValueError('checksum mismatch: '+name)
    base=root/'v8_7'
    subprocess.run([sys.executable,'-B',str(base/'verify_school.py'),'--key',str(base/'EXPERIMENTAL_ANCHOR.txt')],check=True)
    cases=sorted(p.parent for p in (root/'evidence').glob('*/result.json'))
    if len(cases)!=8:raise ValueError('missing conditions')
    for c in cases:subprocess.run([sys.executable,'-B',str(root/'workbench/check.py'),str(c)],check=True)
    print(json.dumps({'checksums':len(files),'replayed_conditions':len(cases),'ok':True}))
if __name__=='__main__':main()
