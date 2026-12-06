import sys,zipfile,json,base64,tempfile,subprocess
from pathlib import Path
from hashlib import sha256
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from study import B,P,parent
def need(x,m):
    if not x:raise ValueError(m)
def bind():
    return dict(schema='lab15-comparison',source=parent(),files={n:sha256((B/n).read_bytes()).hexdigest() for n in ('design.json','diagnostic.py','service.py','study.py','results.json')})
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def verify():
    files={p.relative_to(B).as_posix():sha256(p.read_bytes()).hexdigest() for p in B.rglob('*') if p.is_file() and p!=B/'MANIFEST.json' and '__pycache__' not in p.parts}
    need(files==json.loads((B/'MANIFEST.json').read_bytes()),'manifest')
    payload=bind()
    with tempfile.TemporaryDirectory() as t,zipfile.ZipFile(B/(P+'.zip')) as z:
        keys=json.loads(z.read(P+'/evidence/seals.json'));signatures=json.loads((B/'signatures.json').read_bytes())
        for role in ('owner','sensor'):
            Ed25519PublicKey.from_public_bytes(base64.b64decode(keys[role]['public_key'])).verify(base64.b64decode(signatures[role]),canonical(dict(role=role,data=payload)))
        need(z.testzip() is None,'crc');z.extractall(t)
        subprocess.run([sys.executable,'-B',str(Path(t)/P/'verify.py')],check=True)
    result=subprocess.check_output([sys.executable,'-B',str(B/'study.py')]);need(result==(B/'results.json').read_bytes(),'experiment replay')
    print('PASS parent + signers + paired receipts + independent oracle + 256 full and 768 constrained maps + transfer controls')
if __name__=='__main__':verify()
