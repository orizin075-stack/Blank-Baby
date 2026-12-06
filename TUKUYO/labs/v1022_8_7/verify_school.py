"""Check every packaged file against a manifest signed by the pinned experimental key."""
from pathlib import Path
import base64,hashlib,json,argparse,subprocess,sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def main():
 p=argparse.ArgumentParser();p.add_argument('--key',required=True,type=Path);args=p.parse_args();root=Path(__file__).resolve().parent
 raw=(root/'SCHOOL_MANIFEST.json').read_bytes();key=base64.b64decode(args.key.read_text().strip(),validate=True)
 Ed25519PublicKey.from_public_bytes(key).verify(base64.b64decode((root/'SCHOOL_SIGNATURE.txt').read_bytes().strip(),validate=True),raw)
 m=json.loads(raw)['files']
 for rel,h in m.items():
  if not (root/rel).is_file() or hashlib.sha256((root/rel).read_bytes()).hexdigest()!=h:raise SystemExit('mismatch: '+rel)
 for folder in ['system','school','evidence','experiment']:
  for f in (root/folder).rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts and f.relative_to(root).as_posix() not in m:raise SystemExit('unlisted file: '+str(f))
 cmd=[sys.executable,'-B',str(root/'system/tools/verify_release.py'),str(root/'system'),'--trusted-pubkey-file',str(args.key.resolve())]
 result=json.loads(subprocess.check_output(cmd))
 if not result.get('ok'):raise SystemExit('runtime verification failed')
 print(json.dumps({'manifest_files':len(m),'verified_runtime_files':result['verified_files'],'ok':True}))
if __name__=='__main__':main()
