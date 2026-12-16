#!/usr/bin/env python3
"""r22: the compiled code of the runtime, made when the tree is signed (claude_patch_sign.py sign runs this first).

A command used to compile about 180 modules from source every time (the startup check refuses any bytecode cache in the
signed tree, and the CLI does not write one): about 0.36 s of a 0.7 s solve. This writes the code of every module of the
runtime into two files that the release manifest covers like every other file:

  META/CODE_INDEX.json   for each module: the sha256 of its source, where its code is in the bundle, the sha256 of that code
  META/CODE_BUNDLE.bin   the code (marshal) of the modules, one after another

The CLI uses a module's code from the bundle only when the release receipt's signature holds over the manifest, the
manifest names the index, and the source on disk and the code read both have the hashes the index gives
(tukuyo_v977/code_bundle.py); otherwise it compiles the source as before. The code is that of this Python (its magic
number is recorded); another Python compiles from source.

Code of a module whose source has not changed is copied from the bundle as it was, so a new bundle differs from the old
one only where modules changed.

The bundle also holds the regular expressions the runtime compiles (about 600), each with what the compiler of this
Python makes of it; the CLI hands that to the engine for exactly the same pattern and flags on the same Python and
engine, and compiles any other as before (see regex_table).

  build_code_bundle.py ROOT [--check]
"""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,marshal,os,sys
from pathlib import Path

INDEX='META/CODE_INDEX.json';BUNDLE='META/CODE_BUNDLE.bin';SCHEMA='tukuyo.code_bundle/1'
SKIP_TOP=('tests','tools','META')


def sources(root):
    """the modules of the runtime: every .py of the tree but the tests, the tools and the entry script"""
    root=Path(root);out=[]
    for dirpath,dirnames,filenames in os.walk(root):
        rel=os.path.relpath(dirpath,root).replace(os.sep,'/');rel='' if rel=='.' else rel+'/'
        dirnames[:]=sorted(d for d in dirnames if not (rel=='' and d in SKIP_TOP) and d not in ('__pycache__','.pytest_cache')
                           and not os.path.islink(os.path.join(dirpath,d)))
        for f in filenames:
            if f.endswith('.py') and not os.path.islink(os.path.join(dirpath,f)) and not (rel=='' and f=='run_tukuyo.py'):out.append(rel+f)
    return sorted(out)


def _sha(b):return hashlib.sha256(b).hexdigest()


def _old(root,magic):
    """code of the bundle there now, by module and the sha256 of its source, when it is of this Python and whole"""
    try:
        idx=json.loads((Path(root)/INDEX).read_text(encoding='utf-8'));data=(Path(root)/BUNDLE).read_bytes()
        if idx.get('schema')!=SCHEMA or idx.get('python_magic')!=magic or _sha(data)!=idx.get('bundle_sha256'):return {}
        out={}
        for rel,e in idx['modules'].items():
            blob=data[e['offset']:e['offset']+e['length']]
            if _sha(blob)==e['code_sha256']:out[(rel,e['source_sha256'])]=blob
        return out
    except (OSError,ValueError,KeyError,TypeError):return {}


# r22: the regular expressions the runtime compiles in a fresh process, compiled once here. Each is recorded with what
# the regular expression compiler of this Python makes of it; the CLI hands that to the engine instead of compiling the
# pattern again, for exactly the same pattern and flags, on the same Python and engine (any other pattern is compiled
# as before). They are recorded from a fresh Python that imports the modules of the runtime and reads these examples
# (none of them from the development or test sets) with no parents and nothing learned or written.
EXAMPLES=('Tom has 3 apples and 4 apples. How many apples does he have altogether?',
          'A ranch has 21 goats and three times as many hens. How many hens does the ranch have?',
          'A square has sides of 7 meters. What is its perimeter in meters?',
          'Lucy has 14 marbles. Tom has 9 marbles. Lucy gives Tom 4 marbles. How many marbles does Tom have now?',
          'Ken had 30 stamps. He gave 8 stamps to Joe and 5 stamps to Amy. How many stamps does Ken have left?',
          'Kate had 25 crayons. She gave 8 crayons to Max. How many crayons does Max have now?',
          'A car travels 60 miles per hour for 3 hours. How many miles does it travel?',
          'Sam buys 4 pens for 2 dollars each. How many dollars does he spend?',
          'There are 24 students in 4 equal groups. How many students are in each group?',
          'えんぴつは1本60円、けしゴムは1こ80円です。えんぴつ3本とけしゴム2こを買うと何円ですか。',
          'りんごが12個あります。5個食べました。のこりは何個ですか。',
          '1箱に8個入りが4箱あります。全部で何個ですか。',
          '時速40kmで3時間走ると何km進みますか。',
          '36人を4つのグループに同じ人数ずつ分けると、1つのグループは何人ですか。',
          '姉はおはじきを50個持っています。妹はおはじきを20個持っています。姉は妹に8個あげました。妹は今何個持っていますか？',
          'りんごが20個あります。何個か食べました。残りは何個？')
RECORDER=r"""
import importlib,marshal,os,sys,re,_sre
from re import _compiler,_parser
root,out,examples=sys.argv[1],sys.argv[2],sys.argv[3:]
orig=_compiler.compile;rec={}
def comp(p,flags=0):
    if type(p) is str and not int(flags)&re.DEBUG:
        try:
            pp=_parser.parse(p,flags);code=_compiler._code(pp,flags);gi=pp.state.groupdict;ig=[None]*pp.state.groups
            for k,i in gi.items():ig[i]=k
            rec[(p,int(flags))]=(int(flags|pp.state.flags),[int(x) for x in code],int(pp.state.groups-1),{str(k):int(v) for k,v in gi.items()},tuple(ig))
        except Exception:pass
    return orig(p,flags)
_compiler.compile=comp
sys.path.insert(0,os.path.join(root,'src'));sys.path.insert(0,root)
try:
    import run_tukuyo;run_tukuyo._build_parser()
except BaseException:pass
for dirpath,dirnames,filenames in os.walk(os.path.join(root,'src')):
    dirnames.sort()
    rel=os.path.relpath(dirpath,os.path.join(root,'src')).replace(os.sep,'/')
    if rel!='.' and not rel.split('/')[0].startswith('tukuyo_'):dirnames[:]=[];continue
    for f in sorted(filenames):
        if not f.endswith('.py') or rel=='.':continue
        name=(rel.replace('/','.')+'.'+f[:-3]).replace('.__init__','')
        try:importlib.import_module(name)
        except BaseException:pass
try:
    from tukuyo_g4 import api
    for t in examples:
        try:api.solve(t,llm='off',learn=False)
        except BaseException:pass
except BaseException:pass
open(out,'wb').write(marshal.dumps(sorted(rec.items())))
"""


def regex_table(root):
    """the recorded regular expressions of the runtime (marshal), or None"""
    import re as _re,subprocess,tempfile
    root=Path(root)
    if not (root/'src'/'tukuyo_g4').is_dir():return None
    with tempfile.TemporaryDirectory() as tmp:
        out=os.path.join(tmp,'re.bin')
        env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_','ANTHROPIC','OPENAI','GEMINI','GOOGLE'))}
        env.update(HOME=tmp,TUKUYO_DATA_DIR=os.path.join(tmp,'data'),PYTHONDONTWRITEBYTECODE='1')
        p=subprocess.run([sys.executable,'-B','-c',RECORDER,str(root.resolve()),out,*EXAMPLES],cwd=tmp,env=env,capture_output=True,timeout=900)
        if p.returncode!=0 or not os.path.isfile(out):return None
        data=open(out,'rb').read()
    return data if data else None


def build(root,regexes=True):
    root=Path(root);magic=importlib.util.MAGIC_NUMBER.hex();old=_old(root,magic)
    mods={};parts=[];off=0;compiled=reused=0;not_compiled={}
    for rel in sources(root):
        src=(root/rel).read_bytes();s=_sha(src)
        blob=old.get((rel,s))
        if blob is None:
            try:code=compile(src,rel,'exec',dont_inherit=True,optimize=0)
            except SyntaxError:not_compiled[rel]=s;continue   # not a module of this Python (left to compile, and fail, as before)
            blob=marshal.dumps(code);compiled+=1
        else:reused+=1
        mods[rel]={'source_sha256':s,'offset':off,'length':len(blob),'code_sha256':_sha(blob)}
        parts.append(blob);off+=len(blob)
    table=regex_table(root) if regexes else None
    rx=None
    if table:
        import re as _re,_sre
        rx={'offset':off,'length':len(table),'sha256':_sha(table),'python_version':list(sys.version_info[:2]),
            'sre_magic':_sre.MAGIC,'re_magic':_re._constants.MAGIC,'count':len(marshal.loads(table))}
        parts.append(table);off+=len(table)
    data=b''.join(parts)
    idx={'schema':SCHEMA,'regex_table':rx,'python_magic':magic,'cache_tag':sys.implementation.cache_tag,'implementation':sys.implementation.name,
         'optimize':0,'bundle_sha256':_sha(data),'bundle_bytes':len(data),'modules':mods,'not_compiled':not_compiled}
    (root/BUNDLE).write_bytes(data)
    (root/INDEX).write_text(json.dumps(idx,ensure_ascii=False,sort_keys=True,indent=0)+'\n',encoding='utf-8')
    return {'ok':True,'modules':len(mods),'compiled':compiled,'reused':reused,'not_compiled':len(not_compiled),'bytes':len(data),'python_magic':magic,
            'regular_expressions':rx['count'] if rx else 0}


def check(root):
    """is the bundle there current: every module of the runtime has its code, made from the source there now"""
    root=Path(root)
    try:idx=json.loads((root/INDEX).read_text(encoding='utf-8'))
    except (OSError,ValueError):return {'ok':False,'reason':'NO_INDEX'}
    nc=idx.get('not_compiled') or {}
    stale=[rel for rel in sources(root) if (idx['modules'].get(rel,{}).get('source_sha256') or nc.get(rel))!=_sha((root/rel).read_bytes())]
    extra=sorted((set(idx['modules'])|set(nc))-set(sources(root)))
    data=(root/BUNDLE).read_bytes() if (root/BUNDLE).is_file() else b''
    return {'ok':not stale and not extra and _sha(data)==idx.get('bundle_sha256'),'stale':stale[:20],'stale_count':len(stale),'extra':extra[:20],
            'python_magic':idx.get('python_magic')}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    r=check(a.root) if a.check else build(a.root)
    print(json.dumps(r,ensure_ascii=False));return 0 if r['ok'] else 1


if __name__=='__main__':sys.exit(main())
