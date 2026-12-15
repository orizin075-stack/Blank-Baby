from __future__ import annotations
import base64,hashlib,json,os
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def _canon(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()


def verify_distribution(root,trusted_pubkey_file=None):
    """Verify the exact signed runtime tree before command dispatch.

    The release receipt signature is always checked. If trusted_pubkey_file is
    supplied, the receipt key must also match that external pin. Without an
    external pin this establishes corruption/tamper evidence only, not publisher
    authenticity; the returned result makes that boundary explicit.
    """
    root=Path(root);mp=root/'META'/'RELEASE_MANIFEST.json';rp=root/'META'/'RELEASE_RECEIPT.json'
    if not mp.is_file():raise ValueError('RELEASE_MANIFEST_MISSING')
    if not rp.is_file():raise ValueError('RELEASE_RECEIPT_MISSING')
    m=json.loads(mp.read_text(encoding='utf-8'));receipt=json.loads(rp.read_text(encoding='utf-8'));files=m.get('files',{})
    if not isinstance(files,dict):raise ValueError('STARTUP_INTEGRITY:MANIFEST_FILES')
    bad=[]
    # Exact-tree check: caches, unmanifested files and symlinks are startup failures.
    expected=set(files)|{'META/RELEASE_MANIFEST.json','META/RELEASE_RECEIPT.json'};actual=set()
    # Every entry under the root, symlinked directories not entered (as Path.rglob('*') walks it), with plain strings:
    # the same entries and the same checks as before, without a Path object per entry (v1022.9.1: 85 ms -> about 30 ms
    # a command for 1,600 files). r21: one directory listing, whose entries already say whether each is a link, a file
    # or a directory, instead of asking the file system again for each entry (twice while listing, twice while hashing);
    # the entries and the checks are the same
    top=os.fspath(root);root_cache=any(x in ('__pycache__','.pytest_cache') for x in root.parts);regular=set()
    stack=[('',root_cache)]
    while stack:
        base,inside_cache=stack.pop()
        try:it=list(os.scandir(os.path.join(top,*base.split('/')[:-1]) if base else top))
        except OSError:continue
        for e in it:
            name=e.name;rel=base+name
            try:link=e.is_symlink()
            except OSError:link=False
            if link:bad.append('SYMLINK:'+rel)
            if inside_cache or name in ('__pycache__','.pytest_cache') or os.path.splitext(name)[1] in ('.pyc','.pyo'):bad.append('CACHE:'+rel)
            try:isfile=e.is_file()
            except OSError:isfile=False
            if link or isfile:actual.add(rel)
            if isfile and not link:regular.add(rel)
            try:isdir=not link and e.is_dir(follow_symlinks=False)
            except OSError:isdir=False
            if isdir:stack.append((rel+'/',inside_cache or name in ('__pycache__','.pytest_cache')))
    for rel in sorted(actual-expected):bad.append('UNMANIFESTED:'+rel)
    for rel in sorted(expected-actual):bad.append('MISSING:'+rel)
    for rel,exp in files.items():
        if not isinstance(rel,str) or not rel or rel.startswith('/') or '\\' in rel or ':' in rel or any(part in ('','.','..') for part in rel.split('/')):
            bad.append('BADPATH:'+str(rel));continue
        if rel in regular:
            with open(os.path.join(top,*rel.split('/')),'rb') as h:got=hashlib.sha256(h.read()).hexdigest()
            if got!=exp:bad.append('HASH:'+rel)
    # Authenticate manifest bytes with release receipt.
    try:
        payload=receipt['payload'];pub=receipt['public_key'];sig=base64.b64decode(receipt['signature'],validate=True)
        kb=base64.b64decode(pub,validate=True)
        if len(kb)!=32:raise ValueError('PUBKEY_LENGTH')
        if payload.get('manifest_sha256')!=hashlib.sha256(mp.read_bytes()).hexdigest():bad.append('RECEIPT_BINDING')
        Ed25519PublicKey.from_public_bytes(kb).verify(sig,_canon(payload))
    except Exception:
        bad.append('RELEASE_SIGNATURE')
        pub=receipt.get('public_key')
    externally_pinned=False
    if trusted_pubkey_file is not None:
        external=Path(trusted_pubkey_file).read_text(encoding='utf-8').strip()
        externally_pinned=True
        if external!=pub:bad.append('EXTERNAL_RUNTIME_TRUST_MISMATCH')
    if bad:raise ValueError('STARTUP_INTEGRITY:'+','.join(sorted(set(bad))[:12]))
    return {'ok':True,'verified_files':len(files),'exact_file_set':True,'receipt_signature':True,'externally_pinned':externally_pinned}
