"""v1022.9.1: the checks every command runs are faster and say the same.

The startup check walks the tree with plain strings instead of a Path per entry; the canon hashes a line only when a hash
is asked for; the command line is built once a process. Each gives the same answers as before: the earlier startup scan
is kept here and both are run on the same trees, good and bad."""
import base64,hashlib,json,os,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from tukuyo_v977 import startup_guard as G

def _old_verify(root,trusted_pubkey_file=None):
    """the startup check as it was before v1022.9.1 (Path.rglob), kept to compare"""
    root=Path(root);mp=root/'META'/'RELEASE_MANIFEST.json';rp=root/'META'/'RELEASE_RECEIPT.json'
    m=json.loads(mp.read_text(encoding='utf-8'));receipt=json.loads(rp.read_text(encoding='utf-8'));files=m.get('files',{})
    bad=[]
    expected=set(files)|{'META/RELEASE_MANIFEST.json','META/RELEASE_RECEIPT.json'};actual=set()
    for p in root.rglob('*'):
        rel=p.relative_to(root).as_posix()
        if p.is_symlink():bad.append('SYMLINK:'+rel)
        if '__pycache__' in p.parts or '.pytest_cache' in p.parts or p.suffix in ('.pyc','.pyo'):bad.append('CACHE:'+rel)
        if p.is_file() or p.is_symlink():actual.add(rel)
    for rel in sorted(actual-expected):bad.append('UNMANIFESTED:'+rel)
    for rel in sorted(expected-actual):bad.append('MISSING:'+rel)
    for rel,exp in files.items():
        p=root/rel
        if p.is_file() and not p.is_symlink():
            if hashlib.sha256(p.read_bytes()).hexdigest()!=exp:bad.append('HASH:'+rel)
    try:
        payload=receipt['payload'];pub=receipt['public_key'];sig=base64.b64decode(receipt['signature'],validate=True)
        kb=base64.b64decode(pub,validate=True)
        if payload.get('manifest_sha256')!=hashlib.sha256(mp.read_bytes()).hexdigest():bad.append('RECEIPT_BINDING')
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(kb).verify(sig,G._canon(payload))
    except Exception:
        bad.append('RELEASE_SIGNATURE')
    if bad:raise ValueError('STARTUP_INTEGRITY:'+','.join(sorted(set(bad))[:12]))
    return {'ok':True}

def _tree(root):
    """a small signed tree: files in folders, a manifest and a receipt signed with a key made here"""
    for rel,b in (('a.py',b'x=1\n'),('pkg/b.py',b'y=2\n'),('pkg/deep/c.json',b'{}'),('docs/readme.md',b'hi')):
        p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    files={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
    (root/'META').mkdir();mp=root/'META'/'RELEASE_MANIFEST.json';mp.write_text(json.dumps({'files':files}),encoding='utf-8')
    k=Ed25519PrivateKey.generate();payload={'manifest_sha256':hashlib.sha256(mp.read_bytes()).hexdigest()}
    from cryptography.hazmat.primitives import serialization as S
    pub=base64.b64encode(k.public_key().public_bytes(S.Encoding.Raw,S.PublicFormat.Raw)).decode()
    (root/'META'/'RELEASE_RECEIPT.json').write_text(json.dumps({'payload':payload,'public_key':pub,'signature':base64.b64encode(k.sign(G._canon(payload))).decode()}),encoding='utf-8')
    return root

def _both(root):
    out=[]
    for f in (_old_verify,G.verify_distribution):
        try:out.append(('ok',bool(f(root)['ok'])))
        except ValueError as e:out.append(('error',str(e)))
    return out

CASES={
    'clean':lambda r:None,
    'extra_file':lambda r:(r/'pkg'/'extra.py').write_text('z'),
    'missing_file':lambda r:(r/'pkg'/'b.py').unlink(),
    'changed_file':lambda r:(r/'pkg'/'deep'/'c.json').write_text('{"x":1}'),
    'pycache':lambda r:((r/'pkg'/'__pycache__').mkdir(),(r/'pkg'/'__pycache__'/'b.cpython-312.pyc').write_bytes(b'\0')),
    'pytest_cache':lambda r:((r/'.pytest_cache').mkdir(),(r/'.pytest_cache'/'v').write_text('1')),
    'pyc_and_pyo':lambda r:((r/'a.pyc').write_bytes(b'\0'),(r/'docs'/'x.pyo').write_bytes(b'\0')),
    'empty_cache_dir':lambda r:(r/'docs'/'__pycache__').mkdir(),
    'symlink_file':lambda r:(r/'pkg'/'link.py').symlink_to(r/'a.py'),
    'symlink_dir':lambda r:(r/'pkg'/'linkdir').symlink_to(r/'docs',target_is_directory=True),
    'broken_symlink':lambda r:(r/'gone').symlink_to(r/'nowhere'),
    'manifest_changed':lambda r:(r/'META'/'RELEASE_MANIFEST.json').write_text(json.dumps({'files':{}})),
}

@pytest.mark.parametrize('case',sorted(CASES))
def test_the_startup_check_says_the_same_as_before(tmp_path,case):
    if case.startswith(('symlink','broken')) and os.name=='nt':pytest.skip('symlinks')
    r=_tree(tmp_path/'t');CASES[case](r)
    old,new=_both(r)
    assert old==new,(case,old,new)
    assert (old[0]=='ok')==(case=='clean')

def test_the_startup_check_passes_this_tree():
    assert G.verify_distribution(ROOT,ROOT.parent/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt')['ok']

def test_canon_lines_hash_only_when_asked(tmp_path,monkeypatch):
    from tukuyo_v1022 import canon as C
    from tukuyo_v977.whole_state import sha_obj
    f=tmp_path/'c.canon.jsonl';prev='0'*64;lines=[]
    for n in range(1,6):
        env={'payload':{'schema':C.SCHEMA,'individual_id':'X','n':n,'kind':'genesis' if n==1 else 'turn','previous_line_sha256':prev},'signature':'s'}
        lines.append(json.dumps(env,sort_keys=True));prev=sha_obj(env)
    f.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    C._LINES_SEEN.clear();ls=C._lines(f,None,'X')
    assert len(ls)==5 and all(h is None for h in ls._h)                       # nothing hashed yet
    assert ls[-1][1]==prev and sum(h is not None for h in ls._h)==1           # only the last one, when asked
    assert [h for _,h in ls]==[sha_obj(json.loads(x)) for x in lines]          # the same hashes as hashing every line
    assert ls.kinds()==['genesis']+['turn']*4 and [e for e,_ in ls[1:3]]==[json.loads(x) for x in lines[1:3]]
    with pytest.raises(IndexError):ls[5]
    f.write_text(lines[0]+'\n["not an envelope"]\n',encoding='utf-8');C._LINES_SEEN.clear()
    with pytest.raises(ValueError,match='CANON_MALFORMED'):C._lines(f,None,'X')

def test_the_command_line_is_built_once(monkeypatch):
    sys.path.insert(0,str(ROOT));import run_tukuyo as R
    a=R.parser();assert R.parser() is a
    monkeypatch.setenv('TUKUYO_DATA_DIR','/elsewhere/data')
    b=R.parser();assert b is not a and b.parse_args(['status']).data==Path('/elsewhere/data')
