"""r22: use the compiled code signed with the release (META/CODE_INDEX.json, META/CODE_BUNDLE.bin) instead of compiling
the source again in every command (tools/build_code_bundle.py makes them when the tree is signed).

What runs is still exactly the signed tree. The bundle is used only when all of these hold, else every module is compiled
from its source as before:

  - this Python is the one the code was made with (magic number, implementation, cache tag) and runs without -O;
  - the release receipt's signature holds over the manifest it names (the startup check verifies the same before any
    command runs), and, when an outside public key is given (--runtime-trust-file or TUKUYO_RUNTIME_TRUST_FILE), the
    receipt is signed with that key;
  - the manifest names the index with the index's sha256, and every module of the index has the source hash the
    manifest has for its file.

and, for each module, when it is imported:

  - the source on disk has the sha256 the index gives (a source changed since signing is compiled from the source);
  - the code read from the bundle has the sha256 the index gives.

TUKUYO_CODE_BUNDLE=off turns it off. Nothing is written anywhere."""
from __future__ import annotations
import base64,hashlib,json,marshal,os,sys
import importlib.machinery as _M
import importlib.util as _U

INDEX='META/CODE_INDEX.json';BUNDLE='META/CODE_BUNDLE.bin';SCHEMA='tukuyo.code_bundle/1'
STATE={'installed':False,'reason':'NOT_TRIED','from_bundle':0,'from_source':0}


def _canon(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()


def _pin_from_argv(argv):
    """the outside public key file of the command line or the environment, if any"""
    argv=list(argv or [])
    for i,t in enumerate(argv):
        if t=='--':break
        if t=='--runtime-trust-file' and i+1<len(argv):return argv[i+1]
        if t.startswith('--runtime-trust-file='):return t.split('=',1)[1]
    return os.environ.get('TUKUYO_RUNTIME_TRUST_FILE') or None


class _Loader(_M.SourceFileLoader):
    def __init__(self,fullname,path,entry,bundle):
        super().__init__(fullname,path);self._entry=entry;self._bundle=bundle

    def get_code(self,fullname):
        src=self.get_data(self.path)
        e=self._entry
        if hashlib.sha256(src).hexdigest()==e['source_sha256']:
            try:
                with open(self._bundle,'rb') as h:
                    h.seek(e['offset']);blob=h.read(e['length'])
                if len(blob)==e['length'] and hashlib.sha256(blob).hexdigest()==e['code_sha256']:
                    code=marshal.loads(blob)
                    import _imp
                    _imp._fix_co_filename(code,self.path)
                    STATE['from_bundle']+=1
                    return code
            except (OSError,ValueError,EOFError,TypeError):pass
        STATE['from_source']+=1
        return self.source_to_code(src,self.path)


class _Finder:
    """finds a module as the path finder does, and loads it from the bundle when the index has its file"""
    def __init__(self,root,modules,bundle):
        self._root=root;self._modules=modules;self._bundle=bundle;self._prefix=root.rstrip(os.sep)+os.sep

    def find_spec(self,fullname,path=None,target=None):
        spec=_M.PathFinder.find_spec(fullname,path,target)
        if spec is None or not spec.origin or type(spec.loader) is not _M.SourceFileLoader:return spec
        o=spec.origin
        if o.startswith(self._prefix) and os.path.islink(o) is False:rel=o[len(self._prefix):].replace(os.sep,'/')
        else:
            try:rel=os.path.relpath(os.path.realpath(o),self._root).replace(os.sep,'/')
            except ValueError:return spec
        e=self._modules.get(rel)
        if e is not None:spec.loader=_Loader(fullname,spec.origin,e,self._bundle)
        return spec

    def invalidate_caches(self):_M.PathFinder.invalidate_caches()


def install(root,argv=None):
    """put the finder in place when the bundle may be used; returns why not otherwise (and changes nothing)"""
    root=os.path.realpath(os.fspath(root))
    def no(why):
        STATE.update(installed=False,reason=why);return dict(STATE)
    if STATE['installed']:return dict(STATE)
    if (os.environ.get('TUKUYO_CODE_BUNDLE') or '').lower() in ('off','0','no','false'):return no('TURNED_OFF')
    if sys.flags.optimize:return no('PYTHON_OPTIMIZE_FLAG')
    try:
        idx_b=open(os.path.join(root,*INDEX.split('/')),'rb').read();idx=json.loads(idx_b)
        if idx.get('schema')!=SCHEMA:return no('INDEX_SCHEMA')
        if idx.get('python_magic')!=_U.MAGIC_NUMBER.hex() or idx.get('implementation')!=sys.implementation.name or \
                idx.get('cache_tag')!=sys.implementation.cache_tag or idx.get('optimize')!=0:return no('OTHER_PYTHON')
        mb=open(os.path.join(root,'META','RELEASE_MANIFEST.json'),'rb').read()
        receipt=json.loads(open(os.path.join(root,'META','RELEASE_RECEIPT.json'),'rb').read())
        payload=receipt['payload'];pub=receipt['public_key']
        if payload.get('manifest_sha256')!=hashlib.sha256(mb).hexdigest():return no('RECEIPT_BINDING')
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        kb=base64.b64decode(pub,validate=True)
        if len(kb)!=32:return no('PUBKEY_LENGTH')
        Ed25519PublicKey.from_public_bytes(kb).verify(base64.b64decode(receipt['signature'],validate=True),_canon(payload))
        pin=_pin_from_argv(sys.argv[1:] if argv is None else argv)
        if pin is not None and open(pin,encoding='utf-8').read().strip()!=pub:return no('EXTERNAL_PIN_MISMATCH')
        files=json.loads(mb)['files']
        if files.get(INDEX)!=hashlib.sha256(idx_b).hexdigest():return no('INDEX_NOT_IN_MANIFEST')
        if files.get(BUNDLE)!=idx.get('bundle_sha256'):return no('BUNDLE_NOT_IN_MANIFEST')
        modules=idx['modules']
        if any(files.get(rel)!=e['source_sha256'] for rel,e in modules.items()):return no('INDEX_SOURCE_NOT_IN_MANIFEST')
    except Exception as e:  # noqa: BLE001 - any doubt: compile from source as before
        return no('UNREADABLE:'+type(e).__name__)
    finder=_Finder(root,modules,os.path.join(root,*BUNDLE.split('/')))
    at=next((i for i,f in enumerate(sys.meta_path) if f is _M.PathFinder),len(sys.meta_path))
    sys.meta_path.insert(at,finder)
    STATE.update(installed=True,reason='OK',modules=len(modules))
    STATE['regular_expressions']=_regexes(idx.get('regex_table'),os.path.join(root,*BUNDLE.split('/')))
    return dict(STATE)


def _regexes(rx,bundle):
    """the regular expressions recorded when the tree was signed: what the compiler of this Python made of each pattern
    and flags, handed to the engine for exactly that pattern and flags (any other is compiled as before). Only on the
    Python version and engine they were made with; read when the first pattern is compiled"""
    try:
        import re,_sre
        from re import _compiler
        if not rx or list(sys.version_info[:2])!=rx.get('python_version') or _sre.MAGIC!=rx.get('sre_magic') or \
                re._constants.MAGIC!=rx.get('re_magic') or not callable(getattr(_compiler,'compile',None)):return 'NOT_USED'
    except Exception:  # noqa: BLE001
        return 'NOT_USED'
    orig=_compiler.compile;table={}
    def load():
        try:
            with open(bundle,'rb') as h:
                h.seek(rx['offset']);blob=h.read(rx['length'])
            if hashlib.sha256(blob).hexdigest()==rx['sha256']:table.update(marshal.loads(blob))
        except (OSError,ValueError,EOFError,TypeError,KeyError):pass
        table['__loaded__']=True
    def compile_(p,flags=0):
        if type(p) is str:
            if '__loaded__' not in table:load()
            e=table.get((p,flags if type(flags) is int else int(flags)))
            if e is not None:
                try:
                    r=_sre.compile(p,e[0],e[1],e[2],e[3],e[4]);STATE['regex_from_bundle']=STATE.get('regex_from_bundle',0)+1;return r
                except Exception:pass  # noqa: BLE001 - compiled as before
        return orig(p,flags)
    _compiler.compile=compile_
    return 'USED'
