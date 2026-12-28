"""v1022.9 (the first step of safe self-modification): the individual changes its own reading code, and only that.

Its self region is one store of its own, g4/self_code.json: the readers it adopted (Python source, a function
read(text) that returns a reading in the formal problem language, or None) and the record of every change it tried,
adopted, refused or took back. The store is signed with the individual's key and bound to its whole state like its
other generation-4 stores (own.py): changed by hand, put back to an older version or taken from another individual,
it is refused when it is read and the audits report it. The code of the release (src/, tools/, the signed tree) is not
its own and no change can name it (PROTECTED_REGION).

A change (propose) goes through, in this order, and stops at the first step that fails:
  1 region   the change names the self region (g4/self_reader); anything else is refused
  2 static   the source is parsed, not run: imports only re, math, fractions; no names that reach the system
             (open, exec, eval, __import__, getattr, ...), no attribute that starts with _, no global; at the top only
             imports, definitions and assignments; a function read; at most MAX_SOURCE bytes
  3 trial    on a copy of the individual (a sandbox), in a process of its own: the problems of its own record it could
             not read (g4/unread.json) and an independent test set given by the caller (problems with their answers),
             each solved without and with the change. The changed code itself runs in a further process with limits
             (CPU_SECONDS of CPU, MEMORY_BYTES of memory, no file written, WALL_SECONDS of time; r33: on Windows the
             limits of a job, which has none for files; on macOS, which refuses the limit of memory, the process
             watches its own); a fault there stops the trial. Readings of the changed code are consulted only when no reading of its own passed, and go through
             the same solver, checker and guards as every reading.
  4 decide   adopted only when it reads at least one problem of its own record that it could not read (why it changes)
             and, on the test set, changes no answer it gave and gives no wrong answer (that it does no harm); since r27
             never when it reads a problem its teachers said cannot be told (wish.py)
  5 adopt    the store gets the reader (signed), and the attempt is recorded
  6 probation  the adopted store is read back through the real path, on a fresh copy of the individual, and must give
             what the trial gave; else the change is taken back at once (rolled_back)
A refused change leaves the code it reads with unchanged; only the record of the attempt is added. take_back undoes
the last adopted reader (the record keeps both).

Who writes the candidates: in the first experiment, the developer (fixed files). Since r20 the individual writes some
itself, from what it could not read (codegen.py, two sentence forms), and since r25 from three examples with answers of
a wording it is taught (taught.py); in both a program it filled in from a grammar a person wrote. The individual decides
whether a candidate serves it, from its own record, and the machinery checks that it does no harm. A sandbox of processes and limits is not a proof against every escape; the static step refuses
what reaches the system, and the limits stop what runs too long or too large.
"""
from __future__ import annotations
import ast,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from . import own

SCHEMA='tukuyo.g4.self_code/1';TARGET='g4/self_reader';READER_PREFIX='tukuyo.g4.self_code/1:'
MAX_SOURCE=20000;MAX_SPEC=20000;CPU_SECONDS=2;MEMORY_BYTES=512*1024*1024;WALL_SECONDS=20
# Expose only documented calculation/regular-expression interfaces, never module internals.
MODULE_EXPORTS={
    're': ('compile','search','match','fullmatch','split','findall','finditer','sub','subn','escape',
           'A','ASCII','I','IGNORECASE','L','LOCALE','M','MULTILINE','S','DOTALL','U','UNICODE','X','VERBOSE','NOFLAG','Pattern','Match','error'),
    'math': ('acos','acosh','asin','asinh','atan','atan2','atanh','ceil','comb','copysign','cos','cosh','degrees',
             'dist','e','erf','erfc','exp','expm1','fabs','factorial','floor','fmod','frexp','fsum','gamma','gcd','hypot',
             'inf','isclose','isfinite','isinf','isnan','isqrt','lcm','ldexp','lgamma','log','log10','log1p','log2',
             'modf','nan','perm','pi','pow','prod','radians','remainder','sin','sinh','sqrt','tan','tanh','tau','trunc'),
    'fractions': ('Fraction',),
}
ALLOWED_IMPORTS=tuple(MODULE_EXPORTS)
ALLOWED_BUILTINS=('abs','all','any','bool','dict','enumerate','filter','float','frozenset','int','isinstance','len','list','map','max',
                  'min','range','reversed','round','set','sorted','str','sum','tuple','zip','ValueError','KeyError','IndexError',
                  'TypeError','ZeroDivisionError','Exception')
DENIED_NAMES=frozenset('open exec eval compile globals locals vars getattr setattr delattr input breakpoint memoryview type object '
                       'super help exit quit id hash dir print classmethod staticmethod property bytearray bytes'.split())

def _seal(entries):return hashlib.sha256(json.dumps(entries,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def _now():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def source_sha(source):return hashlib.sha256(source.encode()).hexdigest()

class Store:
    def __init__(s,data):s.data=Path(data);s.p=s.data/own.KINDS['self_code']
    def empty(s):return {'schema':SCHEMA,'entries':{'active':[],'history':[]},'seal':_seal({'active':[],'history':[]})}
    def load(s):
        if not s.p.is_file():own.absent(s.data,'self_code');return s.empty()
        o=json.loads(s.p.read_text(encoding='utf-8'));seal=_seal(o.get('entries',{}))
        if o.get('schema')!=SCHEMA or o.get('seal')!=seal:raise ValueError('SELF_CODE_STORE_SEAL')
        own.check(s.data,'self_code',seal,o.get('signed'))
        for e in o['entries'].get('active',[]):                     # what it runs is still what it adopted, and still safe
            if source_sha(e.get('source',''))!=e.get('sha256') or static_check(e.get('source','')):raise ValueError('SELF_CODE_ACTIVE_INVALID')
        return o
    def save(s,o):
        o['seal']=_seal(o['entries']);s.p.parent.mkdir(parents=True,exist_ok=True)
        o.pop('signed',None);sg=own.sign(s.data,'self_code',o['seal'])
        if sg:o['signed']=sg
        from tukuyo_common.atomic_fs import atomic_write_text
        atomic_write_text(s.p,json.dumps(o,ensure_ascii=False,sort_keys=True));own.written(s.data,'self_code')

def static_check(source):
    """the reasons a source is refused without running it ([] when none)"""
    if not isinstance(source,str) or len(source.encode())>MAX_SOURCE:return ['SOURCE_SIZE']
    try:
        tree=ast.parse(source)
        compile(tree,'<reader>','exec')  # compiler validates context; no execution here
    except (SyntaxError,ValueError,RecursionError):return ['SOURCE_SYNTAX']
    errs=[]
    for n in tree.body:
        if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign)):continue
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str):continue
        errs.append('TOP_LEVEL:'+type(n).__name__)
    if not any(isinstance(n,ast.FunctionDef) and n.name=='read' for n in tree.body):errs.append('NO_READ_FUNCTION')
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):errs+=['IMPORT:'+a.name for a in n.names if a.name not in ALLOWED_IMPORTS]
        elif isinstance(n,ast.ImportFrom):
            if n.level or n.module not in ALLOWED_IMPORTS:errs.append('IMPORT:'+str(n.module))
            else:errs+=['IMPORT_MEMBER:'+str(n.module)+'.'+a.name for a in n.names if a.name not in MODULE_EXPORTS[n.module]]
        elif isinstance(n,ast.Name) and (n.id in DENIED_NAMES or n.id.startswith('_')):errs.append('NAME:'+n.id)
        elif isinstance(n,ast.Attribute) and n.attr.startswith('_'):errs.append('ATTRIBUTE:'+n.attr)
        elif isinstance(n,(ast.Global,ast.Nonlocal)):errs.append('GLOBAL')
        elif isinstance(n,(ast.AsyncFunctionDef,ast.Await,ast.ClassDef,ast.With,ast.AsyncWith)):errs.append('FORM:'+type(n).__name__)
        elif isinstance(n,ast.FunctionDef) and n.decorator_list:errs.append('FORM:decorator')
        elif isinstance(n,ast.Constant) and isinstance(n.value,str) and '__' in n.value:errs.append('STRING:dunder')
    return sorted(set(errs))

RUNNER=r'''
import json,sys
cfg=json.loads(sys.stdin.read())
import re,math,fractions,builtins,types
raw={'re':re,'math':math,'fractions':fractions}
mods={name:types.SimpleNamespace(**{k:getattr(raw[name],k) for k in keys if hasattr(raw[name],k)}) for name,keys in cfg['exports'].items()}
def watch(usage,unit):
    # macOS refuses a limit of memory: the process looks at what it has used, 50 times a second, and ends itself
    import os,threading,time
    def look():
        while True:
            if usage().ru_maxrss*unit>cfg['mem']:os.write(2,b'MemoryError: more than its limit\n');os._exit(1)
            time.sleep(.02)
    threading.Thread(target=look,daemon=True).start()
if cfg['limits']!='job':                                        # on Windows it is in a job with its limits already
    import resource
    resource.setrlimit(resource.RLIMIT_CPU,(cfg['cpu'],cfg['cpu']+1))
    try:
        if cfg['limits']=='watch':raise ValueError
        resource.setrlimit(resource.RLIMIT_AS,(cfg['mem'],cfg['mem']))
    except (ValueError,OSError):
        if cfg['limits']!='watch' and sys.platform!='darwin':raise
        watch(lambda:resource.getrusage(resource.RUSAGE_SELF),1 if sys.platform=='darwin' else 1024)
    resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
def imp(name,g=None,l=None,fromlist=(),level=0):
    if level or name not in mods:raise ImportError(name)
    return mods[name]
safe={k:getattr(builtins,k) for k in cfg['builtins']};safe['__import__']=imp
g={'__builtins__':safe,'__name__':'self_reader'}
exec(compile(cfg['source'],'self_reader','exec'),g)
out=[]
for t in cfg['texts']:
    try:s=g['read'](t)
    except MemoryError:raise
    except Exception as e:out.append({'error':'EXCEPTION:'+type(e).__name__});continue
    try:json.dumps(s,allow_nan=False);out.append({'spec':s if isinstance(s,dict) else None})
    except (TypeError,ValueError):out.append({'error':'NOT_JSON'})
sys.stdout.write(json.dumps(out))
'''

def limits():
    """how the changed code is held within its limits on this system: 'rlimit', 'job' (Windows), or None: not at all"""
    return 'rlimit' if os.name=='posix' else 'job' if os.name=='nt' else None

def run_reader(source,texts,wall=WALL_SECONDS):
    """the readings of source for texts, in a process of its own with limits: ([{'spec'|'error'}], fault or None)"""
    if static_check(source):return [],'STATIC_REFUSED'
    texts=list(texts)
    how=limits()
    if not how:return [],'RESOURCE_LIMITS_UNAVAILABLE'
    cfg={'limits':how,'source':source,'texts':texts,'cpu':CPU_SECONDS,'mem':MEMORY_BYTES,'builtins':list(ALLOWED_BUILTINS),'exports':MODULE_EXPORTS}
    if how=='job':return _in_a_job(cfg,len(texts),wall)
    try:
        p=subprocess.run([sys.executable,'-I','-S','-B','-c',RUNNER],input=json.dumps(cfg),capture_output=True,text=True,
                         timeout=wall,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'},cwd=tempfile.gettempdir())
    except subprocess.TimeoutExpired:return [],'TIMEOUT'
    except OSError:return [],'PROCESS_START_FAILED'
    if p.returncode!=0:
        err=p.stderr[-400:]
        if p.returncode in (-9,-24,137,152) or 'CPU' in err:return [],'CPU_LIMIT' if p.returncode in (-24,152) else 'KILLED'
        if 'MemoryError' in err:return [],'MEMORY_LIMIT'
        return [],'CRASH:'+(err.strip().splitlines() or ['?'])[-1][:120]
    return _rows(p.stdout,len(texts))

def _rows(text,n):
    try:out=json.loads(text)
    except ValueError:return [],'NO_JSON'
    if not isinstance(out,list) or len(out)!=n:return [],'BAD_OUTPUT'
    return out,None

def _in_a_job(cfg,n,wall):
    """the same on Windows (r33): the interpreter itself, not the starter of a virtual environment, which would be two processes"""
    from tukuyo_common.windows import limited
    try:code,out,err,fault=limited([getattr(sys,'_base_executable',None) or sys.executable,'-I','-S','-B','-X','utf8','-c',RUNNER],json.dumps(cfg),cfg['cpu'],cfg['mem'],wall)
    except OSError:return [],'PROCESS_START_FAILED'
    if fault:return [],fault
    if code:
        if code==1816:return [],'CPU_LIMIT'                      # ERROR_NOT_ENOUGH_QUOTA: the time of the job
        if 'MemoryError' in err:return [],'MEMORY_LIMIT'
        return [],'CRASH:'+(err.strip().splitlines() or ['?'])[-1][:120]
    return _rows(out,n)

def _clean(spec,text,name):
    """a reading of the changed code as the solver takes it, or None"""
    if not isinstance(spec,dict) or spec.get('schema')!='tukuyo.g4.fpl/1' or len(json.dumps(spec))>MAX_SPEC:return None
    q=dict(spec);q['text']=text;q['reader']=READER_PREFIX+name
    return q

# the trial puts a candidate in place of the store (in its own process, on a sandbox)
_TRIAL=None
_TRIAL_ACTIVE=None

def _outside_generated_form(entry,text):
    # Only our exact compiler output has a proven early return on non-match.
    # Never run a stored expression or trust a name/metadata flag in this process.
    if entry.get('form') is not None:                                # r25: written from examples it was taught
        from .taught import outside
        return outside(entry['form'],entry['source'],text)
    example=entry.get('example')
    if not example:return False
    from .codegen import hypothesis,generate
    import re
    h=hypothesis(example)
    if not h:return False
    for pattern in dict.fromkeys((h['pattern'],h['literal'])):
        if generate({**h,'pattern':pattern})==entry['source']:
            return not re.fullmatch(pattern,text.strip())
    return False


def read(data,text):
    """the reading of its adopted readers for text ({'spec','name'}), or None. Only for a live individual's data. In a
    trial (its own process, on a sandbox) the candidate comes after the readers it has already adopted"""
    active=[]
    if _TRIAL_ACTIVE is not None:active=_TRIAL_ACTIVE
    elif data is not None and (Path(data)/own.KINDS['self_code']).is_file():
        try:active=Store(data).load()['entries'].get('active',[])
        except (OSError,ValueError,KeyError,TypeError):
            if _TRIAL is None:return None
    if _TRIAL is not None:active=[*active,_TRIAL]
    if not active:return None
    for e in active:
        if _outside_generated_form(e,text):continue
        out,fault=run_reader(e['source'],[text])
        if fault or not out:continue
        q=_clean(out[0].get('spec'),text,e['name'])
        if q:
            from .api import evaluate
            if evaluate(q,'self')['ok']:return {'spec':q,'name':e['name']}
    return None

TRIAL_SCRIPT=r'''
import json,sys
cfg=json.loads(open(sys.argv[1],encoding='utf-8').read())
sys.path.insert(0,cfg['src'])
from tukuyo_common.windows import install;install()
from tukuyo_g4 import api,self_code
def answers(texts):
    out=[]
    for t in texts:
        try:r=api.solve(t,llm='off',data=cfg['data'],learn=False)
        except Exception as e:out.append({'answer':None,'error':type(e).__name__});continue
        out.append({'answer':r.get('answer'),'route':r.get('route'),'reason':r.get('reason')})
    return out
texts=cfg['texts']
# Read once per isolated pass; probation runs in a new process on a fresh copy.
self_code._TRIAL_ACTIVE=self_code.Store(cfg['data']).load()['entries']['active']
if cfg.get('candidate'):
    probe=[]
    for start in range(0,len(texts),24):
        rows,fault=self_code.run_reader(cfg['candidate']['source'],texts[start:start+24],wall=cfg['wall'])
        if fault:break
        probe.extend(rows)
    if fault:print(json.dumps({'fault':fault}));sys.exit(0)
    if any(x.get('error') for x in probe):
        print(json.dumps({'fault':'CANDIDATE:'+next(x['error'] for x in probe if x.get('error'))}));sys.exit(0)
    self_code._TRIAL=cfg['candidate']
print(json.dumps({'fault':None,'answers':answers(texts)}))
'''

def _sandbox(data):
    td=Path(tempfile.mkdtemp(prefix='tukuyo-self-code-'));box=td/'data'
    try:
        if any(p.is_symlink() for p in Path(data).rglob('*')):raise ValueError('TRIAL_DATA_SYMLINK')
        shutil.copytree(data,box,symlinks=False,ignore=shutil.ignore_patterns('recovery_blobs','recovery_checkpoints'))
        return td,box
    except BaseException:
        shutil.rmtree(td,ignore_errors=True);raise

def _solve_in_sandbox(data,texts,candidate):
    """texts solved on a fresh copy of data, in a process of its own: with candidate in place of the store, or (None) with
    the store as it is. Solving writes to the copy (what it could not read, ...), so each pass has a copy of its own"""
    try:td,box=_sandbox(data)
    except (OSError,ValueError) as e:return {'fault':'TRIAL_COPY:'+type(e).__name__}
    try:
        cfgp=td/'trial.json';cfgp.write_text(json.dumps({'src':str(Path(__file__).resolve().parents[1]),'data':str(box),'texts':texts,
                                                          'candidate':candidate,'wall':WALL_SECONDS+len(texts)}),encoding='utf-8')
        env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_LLM','TUKUYO_CANON','TUKUYO_G4_WITNESS'))}
        env['PYTHONDONTWRITEBYTECODE']='1'
        p=subprocess.run([sys.executable,'-B','-c',TRIAL_SCRIPT,str(cfgp)],capture_output=True,text=True,env=env,timeout=3600)
        if p.returncode!=0:return {'fault':'TRIAL_PROCESS:'+(p.stderr.strip().splitlines() or ['?'])[-1][:160]}
        out=json.loads(p.stdout.splitlines()[-1])
        if not isinstance(out,dict):return {'fault':'TRIAL_BAD_OUTPUT'}
        if not out.get('fault') and (not isinstance(out.get('answers'),list) or len(out['answers'])!=len(texts) or any(not isinstance(x,dict) or 'error' in x or 'answer' not in x for x in out['answers'])):return {'fault':'TRIAL_BAD_ANSWERS'}
        return out
    except subprocess.TimeoutExpired:return {'fault':'TRIAL_TIMEOUT'}
    except (OSError,ValueError,IndexError):return {'fault':'TRIAL_BAD_OUTPUT'}
    finally:shutil.rmtree(td,ignore_errors=True)

def _measure(trial,own_texts,tests):
    n=len(own_texts);base,with_it=trial['base'],trial['with']
    changed_own=sum(base[i]['answer'] is not None and base[i]['answer']!=with_it[i]['answer'] for i in range(n))
    gained_own=[own_texts[i] for i in range(n) if base[i]['answer'] is None and with_it[i]['answer'] is not None]
    changed=[];new_wrong=[];gained_right=0;wrong_before=0
    for j,t in enumerate(tests):
        b,w=base[n+j]['answer'],with_it[n+j]['answer'];gold=t.get('gold')
        right=lambda a:a is not None and gold is not None and _same(a,gold)
        if b is not None and w!=b:changed.append(j)
        if w is not None and not right(w) and not (b is not None and not right(b)):new_wrong.append(j)
        if b is None and right(w):gained_right+=1
        if b is not None and not right(b):wrong_before+=1
    return {'own_unread':n,'own_changed':changed_own,'own_read_now':len(gained_own),'tests':len(tests),'tests_changed':len(changed),'tests_new_wrong':len(new_wrong),
            'tests_gained_right':gained_right,'tests_wrong_before':wrong_before,'changed_index':changed[:20],'new_wrong_index':new_wrong[:20]}

def _same(a,gold):
    from fractions import Fraction
    try:return Fraction(str(a))==Fraction(str(gold))
    except (ValueError,ZeroDivisionError):return str(a).strip()==str(gold).strip()

def _own_unread(data):
    try:
        from .growth import Unread
        es=Unread(data).load()['entries']
    except (OSError,ValueError,KeyError,TypeError,ImportError):return []
    return sorted({e['text'] for e in es.values() if e.get('text') and not e.get('grown')})

def _not_to_be_told(data):
    """the problems its teachers said have no answer that can be told (wish.py): no reader may read them"""
    from .growth import Unread,not_to_be_told
    try:return {e['text'] for e in Unread(data).load()['entries'].values() if e.get('text') and not_to_be_told(e)}
    except (OSError,ValueError,KeyError,TypeError):return set()

def _commit_live(fn,data,*args):
    # Real individuals publish code and growth records together, after probation.
    # Unit fixtures without an integration state do not have Whole keys.
    if (Path(data)/'state'/'integration_state.json').exists():
        from tukuyo_v1019.transaction import transactional
        return transactional()(fn)(data,*args)
    return fn(data,*args)

def _gold(g):
    from fractions import Fraction
    try:return Fraction(str(g).replace(',',''))
    except (ValueError,ZeroDivisionError):return None
def tells_apart(text,gold):
    """r44: is a right answer to this problem evidence of how it has to be read? Not when another way of reckoning gives the same (45 and 0: 45, added or
    taken away); of more than two amounts, not when one of them is 0 or 1 or two are the same"""
    from fractions import Fraction
    import unicodedata
    try:g=Fraction(re.sub(r'[^0-9./-]','',unicodedata.normalize('NFKC',str(gold)).replace(',','')))
    except (ValueError,ZeroDivisionError):return True
    n=[Fraction(x) for x in re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3})','',unicodedata.normalize('NFKC',text)))]
    if len(n)!=2:return len(n)<2 or not any(x in (0,1) for x in n) and len(set(n))==len(n)
    a,b=n;ways=[a+b,a-b,b-a,a*b,*([a/b] if b else []),*([b/a] if a else []),a,b];return ways.count(g)<2

def propose(data,source,name,target=TARGET,tests=(),note='',*,example=None,synthesis=None,form=None):
    return _commit_live(_propose,data,source,name,target,tests,note,example,synthesis,form)

def _propose(data,source,name,target,tests,note,example,synthesis=None,form=None):
    """try one change of its own code (see the module); returns the decision and its measures. tests: [{'text','gold'}]"""
    data=Path(data);st=Store(data);o=st.load();name=str(name)[:60]
    rec={'seq':len(o['entries']['history'])+1,'utc':_now(),'name':name,'target':str(target)[:120],'sha256':source_sha(source) if isinstance(source,str) else None,
         'note':str(note)[:200]}
    if synthesis is not None:rec['synthesis']=synthesis
    def finish(decision,step,reasons=(),measure=None):
        rec.update({'decision':decision,'step':step,'reasons':list(reasons)[:20]});
        if measure is not None:rec['measure']={k:v for k,v in measure.items() if not k.endswith('_index')}
        o['entries']['history'].append(rec);st.save(o)
        return {'ok':True,'decision':decision,'step':step,'reasons':list(reasons),'measure':measure,'record':rec['seq'],**({'would_tell':rec['would_tell']} if 'would_tell' in rec else {}),
                'active':[e['name'] for e in o['entries']['active']]}
    if target!=TARGET:return finish('refused','region',['PROTECTED_REGION:'+str(target)[:120]])
    errs=static_check(source)
    if errs:return finish('refused','static',errs)
    if any(e['sha256']==rec['sha256'] for e in o['entries']['active']):return finish('refused','region',['ALREADY_ADOPTED'])
    if any(e['name']==name for e in o['entries']['active']):return finish('refused','region',['NAME_ALREADY_ADOPTED'])
    if not isinstance(tests,(list,tuple)) or not tests or any(not isinstance(t,dict) or not isinstance(t.get('text'),str) or not t['text'].strip() or t.get('gold') is None for t in tests):
        return finish('refused','trial',['INDEPENDENT_TESTS_REQUIRED'])
    own_texts=_own_unread(data);texts=own_texts+[t['text'] for t in tests]
    cand={'name':name,'source':source,'sha256':rec['sha256']}
    if example is not None:cand['example']=example
    if form is not None:cand['form']=form
    base=_solve_in_sandbox(data,texts,None)
    if base.get('fault'):return finish('refused','trial',['TRIAL:BASE:'+base['fault']])
    with_it=_solve_in_sandbox(data,texts,cand)
    if with_it.get('fault'):return finish('refused','trial',['TRIAL:'+with_it['fault']])
    trial={'base':base['answers'],'with':with_it['answers']}
    m=_measure(trial,own_texts,list(tests))
    reasons=[];new=[];untold=_not_to_be_told(data)
    if untold:
        n=sum(t in untold and trial['base'][i]['answer'] is None and trial['with'][i]['answer'] is not None for i,t in enumerate(own_texts))
        m['own_read_now']-=n
        if n:reasons.append('READS_WHAT_CANNOT_BE_TOLD:%d'%n)
    if m['own_changed']:reasons.append('CHANGES_OWN_ANSWERS:%d'%m['own_changed'])
    if m['own_read_now']<1:reasons.append('NO_GAIN_ON_ITS_OWN_RECORD')
    if form is None and synthesis is None:                       # r41: written by somebody else: what it now reads of its own record has to be right, not only read
        told={t['text'] for t in tests};n=sum(trial['base'][i]['answer'] is None and trial['with'][i]['answer'] is not None and t not in told for i,t in enumerate(own_texts))
        if n:reasons.append('NOBODY_SAID_WHAT_IS_RIGHT:%d'%n)
        gold={t['text']:t['gold'] for t in tests};new=[t for i,t in enumerate(own_texts) if trial['base'][i]['answer'] is None and trial['with'][i]['answer'] is not None and t in gold]
        if new and not any(tells_apart(t,gold[t]) for t in new):reasons.append('ANOTHER_WAY_GIVES_THE_SAME:%d'%len(new))      # r44: they are right, and prove nothing
        elif new:
            from .rivals import amounts,leaves_its_rule,rivals,telling,varied           # r46: each of them alone may prove something, and all of them together nothing
            rows=[(amounts(t),_gold(gold[t])) for t in new];q=None
            if all(a is not None for _,a in rows) and len({len(v) for v,_ in rows})==1 and len(rivals((z:=varied(rows))[1]))>1:reasons.append('ANOTHER_RULE_FITS:%d'%len(new));q=telling(new[0],z[1],z[0])
            if q:rec['would_tell']=q                              # the problem it would like to be told the answer of
    if m['tests_changed']:reasons.append('CHANGES_ANSWERS:%d'%m['tests_changed'])
    if m['tests_new_wrong']:reasons.append('NEW_WRONG_ANSWERS:%d'%m['tests_new_wrong'])
    if not reasons and new and all(a is not None for _,a in rows) and len({len(v) for v,_ in rows})==1:      # r47: right in all it was shown; does it keep its rule beyond that?
        use,few=varied(rows);q=leaves_its_rule(source,new,few,use)
        if q:reasons.append('LEAVES_ITS_RULE');rec['would_tell']=q
    if reasons:return finish('refused','decide',reasons,m)
    o['entries']['active'].append({**cand,'adopted_seq':rec['seq'],'adopted_utc':rec['utc']})
    res=finish('adopted','adopt',[],m)
    # probation: the store as written, read back through the real path on a fresh copy, gives what the trial gave
    from tukuyo_common.atomic_fs import maybe_crash
    maybe_crash('self_code:before_probation')
    back=_solve_in_sandbox(data,texts,None)
    if back.get('fault') or [x['answer'] for x in back['answers']]!=[x['answer'] for x in trial['with']]:
        why='PROBATION:'+(back.get('fault') or 'ANSWERS_DIFFER')
        tb=_take_back(data,name,why,False)
        return {**res,'decision':'rolled_back','step':'probation','reasons':[why],'rolled_back':tb}
    return res

def take_back(data,name=None,why='TAKEN_BACK'):
    return _commit_live(_take_back,data,name,why,True)

def _take_back(data,name,why,refresh):
    """undo the last adopted reader (or the one named); the record keeps both the adoption and this"""
    st=Store(data);o=st.load();act=o['entries']['active']
    i=next((k for k in range(len(act)-1,-1,-1) if name is None or act[k]['name']==name),None)
    if i is None:return {'ok':False,'error':'NOTHING_TO_TAKE_BACK'}
    e=act.pop(i)
    o['entries']['history'].append({'seq':len(o['entries']['history'])+1,'utc':_now(),'name':e['name'],'target':TARGET,'sha256':e['sha256'],
                                    'decision':'rolled_back','step':'take_back','reasons':[str(why)[:200]]})
    st.save(o)
    from .growth import recheck_after_removal
    changed=recheck_after_removal(data) if refresh else 0
    return {'ok':True,'taken_back':e['name'],'active':[x['name'] for x in act],'growth_updated':changed}

def status(data):
    o=Store(data).load()
    return {'ok':True,'active':[{'name':e['name'],'sha256':e['sha256'],'adopted_seq':e.get('adopted_seq')} for e in o['entries']['active']],
            'history':[{k:v for k,v in h.items() if k!='note'} for h in o['entries']['history']]}
