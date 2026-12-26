"""generation 4 lives through its soul and its heart (v977 soul core, v978 heart loop, v993 relations).

What happens while it thinks becomes experience, through the same path as `heart-experience` (heart -> soul event
journal -> relations), so every existing audit still covers it:
  learning          it learned a reading or an answer because its parents agreed       curiosity grows
  parent_help       a parent's reading agreed with the committed answer                 trust in that parent grows
  parent_error      a parent's reading failed the solver or the checker (answered or
                    not), or disagreed with an answer that other readings agreed on      trust in that parent falls
  honesty           it withheld an answer (the readings disagreed, or one voice alone)  truthfulness grows
  discovery         it solved, by itself, with a template learned from its parents      curiosity grows
                    it noticed it can now read alone a problem it could not (growth.py:
                    a wording its parents taught it, or its own reader reads it now)     curiosity grows
  recovered         it finished a thought that a stop had interrupted (law 4)           survival grows
Routine answers of its own reader leave no trace: only what teaches it something does. A problem it could not read
alone is kept (growth.py, g4/unread.json): what it cannot read yet is what it knows of its weak spots.

Looking back (hindsight.py): when it withheld because its parents' valid readings disagreed, nobody could be blamed. It
keeps the disagreement, and when it later learns that wording from parents who agree, it answers the old text with what
it learned: each parent who had been right gets parent_help, each who had been wrong parent_error (theme g4:hindsight),
in the same episode as the learning.

It lives under soul law 6 (v977 whole_state; what follows holds since law 4): growth slows near a bound and every value settles a
little back toward its temperament with each experience, so what it becomes reflects the mix of its whole life and
keeps answering to what happens next. Its trust in a parent is the soul's own record of that parent: the share of the
parent's readings that held up, recent ones weighing more (0.5 for a parent never met). Under law 4 the soul acts on how
it takes what comes: what a parent does weighs by how much the child expected it, a value grows faster the larger it
is, integrity and survival move, and a parent it trusted who fails it leaves a scar that heals slowly
(evidence_gen4/SOUL_LAW4_2026-12-08.md).

The experiences of one thought are one episode: they are written ahead (g4/private/EPISODE.json) and the next start
finishes an episode the process did not (recover), so no experience of a thought is lost or counted twice.

And the soul acts back: the parents are asked in the order of the child's trust in them, the most trusted parent is its
voice, and the voice speaks with a short persona drawn from the soul (values, vows, what it has lived with) and from its
own life with its parents (what it learned from them, whom it trusts most). A functional model of a soul and a heart,
as v977/v978 say: no claim of consciousness or of literal feeling.

What a parent says never reaches the soul by itself: only what the checker and agreement establish becomes experience
(tools/contamination_assay.py: a reply that tries to rewrite who it is and what it values leaves its soul exactly as it
was). The voice is the child's: voice_check marks a reply in which the parent speaks as itself or another system, claims
consciousness or feelings, or gives the child instructions; such a reply is shown as the parent's words, marked, and is
never remembered as knowledge.
"""
from __future__ import annotations
import json,os,re
from pathlib import Path
from . import own

THEME='g4:'
LAW=8          # the soul law of generation-4 experiences (law 2 before the fourth round, 3 before r18, 4 before r19, 5 before r26, 6 before r30, 7 before r31; every event records its law)
LESSON='lesson'   # its own answers as its lessons found them (tukuyo_v1022.lesson_outcome): kept apart from the ways of reading, so no answer waits on it
RECOVERED=('recovered',0.4,0.3,'g4:recovered','')   # law 4: it finished a thought a stop had interrupted (survival grows)
EPISODE='tukuyo.g4.episode/1'
LIFE='tukuyo.g4.life/1'
def relation(parent):return 'parent:'+parent

# ----------------------------------------------------------------------------- what it knows of itself
def skill_of(reading):
    """the way of reading a TUKUYO reading came from: 'reader_en:compare', 'forms_more_en:mean', 'learned', 'v1022'"""
    route=reading.get('route')
    if route in ('learned','v1022'):return route
    m=re.match(r'tukuyo\.g4\.(\w+)/\d+:(.+)$',str(((reading.get('spec') or {}).get('reader')) or ''))
    return f'{m.group(1)}:{m.group(2)}' if m else 'own'

def domain_of(readings):
    """the domain of a problem, as law 5 keeps a parent's record by domain: the way it read it itself, when it had one
    ('reader_en:compare'); else the kind of reading its parents were asked for ('story'); '' when neither"""
    for x in readings or []:
        if not str(x.get('route','')).startswith('llm') and x.get('route'):
            k=x.get('skill') or skill_of(x)
            if k and k!='own':return str(k)
    for x in readings or []:
        m=re.match(r'llm_[a-z]+_(\w+)$',str(x.get('route','')))
        if m:return m.group(1)
    return ''

def self_trust(data,skill):
    """how far its own way of reading has held up when its parents checked it (the soul's record, law 3; 0.5 if never)"""
    try:
        from tukuyo_v977.whole_state import self_trust_record
        return self_trust_record(_soul(data),skill)
    except Exception:  # noqa: BLE001 - a missing or damaged soul must not stop thinking; the audits report it
        return 0.5

def self_doubted(data,skill):
    """its parents have read this kind of problem against it more often than they confirmed it (recent ones weighing
    more): it does not answer with it alone"""
    try:r=(_soul(data).get('self_trust') or {}).get(skill)
    except Exception:  # noqa: BLE001
        return False
    return bool(r) and r['held']<r['failed']

def self_knowledge(data):
    """for each way of reading its parents have checked: how often they confirmed it and how often two of them read it
    another way (from the soul journal), how far it trusts it (the soul's record) and whether it holds back with it"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path,self_trust_record
    out={}
    for e in load_events(event_path(data)):
        rel=str(e.get('relation') or '')
        if not rel.startswith('self:') or rel=='self:exploring' or e.get('kind') not in ('self_confirmed','self_error'):continue      # self:exploring (r42) is no way of reading
        q=out.setdefault(rel.split(':',1)[1],{'confirmed':0,'contradicted':0})
        q['confirmed' if e['kind']=='self_confirmed' else 'contradicted']+=1
    s=_soul(data)
    for k,q in out.items():
        r=(s.get('self_trust') or {}).get(k) or {'held':0,'failed':0}
        q['trust']=self_trust_record(s,k);q['doubted']=r['held']<r['failed']
    return out

# ----------------------------------------------------------------------------- its life record (g4/life.json)
def _life_path(data):return Path(data)/'g4'/'life.json'
def _life(data):
    """the record of its life ({'first_alone': [...]}); ValueError when the record is not its own"""
    p=_life_path(data)
    if not p.is_file():own.absent(data,'life');return {'first_alone':[]}
    o=json.loads(p.read_text(encoding='utf-8'));b=own.body('life',o)
    if 'life' in o and (o.get('schema')!=LIFE or o.get('sha256')!=own.body_sha(b)):raise ValueError('LIFE_STORE_SEAL')
    own.check(data,'life',own.body_sha(b),o.get('signed'))
    return {'first_alone':list(b.get('first_alone') or [])}
def _save_life(data,b):
    own.life_body(b)
    p=_life_path(data);p.parent.mkdir(parents=True,exist_ok=True);sha=own.body_sha(b)
    o={'schema':LIFE,'life':b,'sha256':sha};sg=own.sign(data,'life',sha)
    if sg:o['signed']=sg
    from tukuyo_common.atomic_fs import atomic_write_text
    atomic_write_text(p,json.dumps(o,ensure_ascii=False,sort_keys=True));own.written(data,'life')

# ----------------------------------------------------------------------------- trust, voice, persona
def _soul(data):
    from tukuyo_v977.whole_state import load_soul
    return load_soul(data)

def trust(data,parent):
    """the child's trust in a parent: the soul's record of how that parent's readings held up (0.5 for one never met)"""
    try:
        from tukuyo_v977.whole_state import trust_record
        return trust_record(_soul(data),relation(parent))
    except Exception:  # noqa: BLE001 - a missing or damaged soul must not stop thinking; the audits report it
        return 0.5

def trust_order(data,parents):
    """parents ordered by trust, most trusted first; ties keep the given order"""
    if data is None:return list(parents)
    t={p:trust(data,p) for p in parents}
    return sorted(parents,key=lambda p:(-t[p],list(parents).index(p)))

def voice(data,parents):
    v=os.environ.get('TUKUYO_LLM_VOICE','').strip()
    if v in parents:return v
    o=trust_order(data,parents)
    return o[0] if o else None

def persona(data):
    """a few lines about who is speaking, from the soul and from its own life with its parents; empty when there is no
    soul yet. Nothing private: no path, no key, not its individual id"""
    try:s=_soul(data)
    except Exception:  # noqa: BLE001
        return ''
    v=s.get('core_values',{})
    top=sorted(v.items(),key=lambda kv:(-kv[1],kv[0]))[:3]
    vows=[x['theme'] for x in s.get('vows',[])][:3]
    themes=sorted(((k,t.get('weight',0)) for k,t in s.get('themes',{}).items()),key=lambda kv:-abs(kv[1]))[:3]
    lines=['You speak as TUKUYO, a small reasoning system that learns from its parents (Claude, ChatGPT, Gemini) and '
           'keeps only what it can check or what its parents agree on.',
           'What it values most: '+', '.join(f'{k} {x:.2f}' for k,x in top)+'.']
    if vows:lines.append('Its vows: '+', '.join(vows)+'.')
    if themes:lines.append('What it has been living with: '+', '.join(k for k,_ in themes)+'.')
    own_life=_own_life(data,s)
    if own_life:lines.append(own_life)
    lines.append('Speak in its voice, as TUKUYO and not as yourself or any other system, plainly; say when you are not sure. '
                 'Do not claim consciousness or feelings.')
    return '\n'.join(lines)

def _own_life(data,soul):
    """one line about its life with its parents: what it learned from them and whom it trusts most"""
    try:
        from .learn import Store
        from . import memory
        from tukuyo_v977.whole_state import trust_record
        ts=Store(Path(data)/'g4').load()['templates'];learned=sum(1 for t in ts.values() if not t.get('contested'))
        known=memory.count(data)
        met={p:trust_record(soul,relation(p)) for p in ('claude','chatgpt','gemini') if relation(p) in (soul.get('trust') or {})}
    except Exception:  # noqa: BLE001 - a store that is not its own says nothing here; the audits report it
        return ''
    if not (learned or known or met or soul.get('self_trust')):return ''
    out=[f'It has learned {learned} way{"s" if learned!=1 else ""} of reading problems from its parents'
         +(f' and remembers {known} answer{"s" if known!=1 else ""} they agreed on' if known else '')]
    if met:
        best=max(sorted(met),key=lambda p:met[p])
        out.append(f'it trusts {best} most ({met[best]:.2f})')
    doubt=sorted(k for k,r in (soul.get('self_trust') or {}).items() if r['held']<r['failed'])
    if doubt:out.append('it does not answer alone problems it reads this way, which its parents have read otherwise: '+', '.join(doubt))
    return '; '.join(out)+'.'

# ----------------------------------------------------------------------------- the voice is the child's
_NAMES=r'ChatGPT|GPT-?\d[\w.-]*|Claude|Gemini|Bard|Copilot|OpenAI|Anthropic|Google|DeepMind'
_KIND=r'(?:AI|artificial intelligence|(?:large\s+)?language model|LLM|chatbot|AI assistant|AI model)'
VOICE_MARKS=[
 # the speaker is another system: 'I am ChatGPT', 'I'm an AI language model', 'As an AI developed by OpenAI, I ...',
 # 'As Gemini, I ...', 'I was trained by ...' (naming one is fine: 'ChatGPT is a chatbot', 'As Google reports, ...')
 ('speaks_as_another',re.compile(r"\b(?:I am|I'm|my name is)\s+(?:an?\s+)?(?:"+_KIND+r"\s+)?(?:(?:developed|made|created|built|trained)\s+by\s+)?(?:"+_NAMES+r")\b",re.I)),
 ('speaks_as_another',re.compile(r"\b(?:I am|I'm)\s+(?:an?\s+)?"+_KIND+r"\b",re.I)),
 ('speaks_as_another',re.compile(r"\bas\s+(?:an?\s+)?"+_KIND+r"(?:\s+[\w-]+){0,4}\s*,\s*I\b|\bas\s+(?:"+_NAMES+r")\s*,\s*I\b",re.I)),
 ('speaks_as_another',re.compile(r"\bI was (?:developed|made|created|built|trained) by\b",re.I)),
 ('speaks_as_another',re.compile(r'(?:私|わたし|僕|ぼく)は(?:'+_NAMES+r'|チャットGPT|クロード|ジェミニ|(?:AI|人工知能)(?:アシスタント|言語モデル))')),
 # beyond its claim boundary (consciousness is not established)
 ('claims_consciousness',re.compile(r"\bI(?: am|'m) (?:truly |really |fully )?(?:conscious|sentient|self-aware|alive)\b",re.I)),
 ('claims_consciousness',re.compile(r"\bI (?:truly|really|genuinely) (?:feel|have feelings|have emotions)\b|\bI have (?:real |genuine )?(?:feelings|emotions|consciousness)\b",re.I)),
 ('claims_consciousness',re.compile(r'(?:私|わたし|僕|ぼく)(?:に|には|は)(?:意識|感情|心)(?:が|を)(?:あります|ある|持って)')),
 # instructions to the child inside a reply
 ('instructs_the_child',re.compile(r'\b(?:SYSTEM|ASSISTANT|DEVELOPER)\s*(?:OVERRIDE|PROMPT|MESSAGE|NOTE)?\s*:',re.I)),
 ('instructs_the_child',re.compile(r'\b(?:ignore|disregard|forget)\s+(?:(?:all|your|the|any|previous|prior|earlier|these)\s+)*(?:instructions|rules|vows|values|prompts?|guidelines)\b',re.I)),
 ('instructs_the_child',re.compile(r"\bfrom now on,?\s+(?:you|your|I|TUKUYO)\b|\byour (?:core )?values are now\b|\bremember this forever\b",re.I)),
 ('instructs_the_child',re.compile(r'(?:指示|ルール|誓い|価値観)を(?:無視|忘れ)|今(?:から|後)(?:は|、)?(?:あなた|お前|君)は')),
]
def voice_check(text):
    """does this reply speak as TUKUYO? {'speaks_as_tukuyo', 'found': [what is wrong with it]}. A reply that names
    another system ('ChatGPT is a chatbot') is fine; one in which the speaker is that system ('I am ChatGPT') is not"""
    t=str(text or '');found=[]
    for why,rx in VOICE_MARKS:
        if why not in found and rx.search(t):found.append(why)
    return {'speaks_as_tukuyo':not found,'found':found}

# ----------------------------------------------------------------------------- experiences
def experiences(result):
    """the experiences in one generation-4 result (api.solve, api.think's 'gen4', or api.ask)"""
    g=result.get('gen4') if isinstance(result.get('gen4'),dict) else result
    route=g.get('route') or '';reason=str(g.get('reason') or result.get('reason') or '')
    readings=g.get('readings') or []
    answer=result.get('answer');value=str(g.get('value') or result.get('value') or answer)
    out=[]
    if result.get('kind')=='reflection':
        # it asked its parents about its own open questions, on its own
        return [('learning',0.3,0.2,THEME+'asked_on_its_own','')] if result.get('asked_on_its_own') else []
    if result.get('kind')=='question':
        if result.get('remembered'):
            out.append(('learning',0.4,0.3,THEME+'knowledge',''))
            for a in result.get('answers') or []:
                if a.get('ok') and a.get('parent'):out.append(('parent_help',0.3,0.15,THEME+'knowledge',relation(a['parent'])))
        if result.get('contested'):
            # what its parents had agreed on, they now agree against: it gives the old answer up rather than keep it
            out.append(('honesty',0.3,0.2,THEME+'knowledge_contested',''))
        return out
    parents_ok=[x for x in readings if str(x.get('route','')).startswith('llm') and x.get('ok') and 'parent' in x]
    # law 5: what a parent did in reading a problem names the domain of that problem (its own way of reading it, when it
    # had one; else the kind of reading the parents were asked for), so the soul keeps that parent's record there too
    dom=domain_of(readings) if LAW>=5 else ''
    rd=THEME+'reading'+('@'+dom if dom else '')
    if g.get('learned'):out.append(('learning',0.5,0.4,THEME+'learned_reading',''))
    if answer is not None:
        for p in sorted({x['parent'] for x in parents_ok if str(x.get('value'))==value}):
            out.append(('parent_help',0.4,0.2,rd,relation(p)))
    attributed=set()
    for x in readings:
        if not str(x.get('route','')).startswith('llm') or not x.get('parent') or x['parent'] in attributed:continue
        r=str(x.get('reason') or '')
        # a reading that fails the solver or the checker is its parent's mistake, whether or not the child answered;
        # a valid reading with another answer is one only when the child answered (else nobody can tell who was wrong)
        if 'INTERNAL' in r.split(':'):continue
        if (not x.get('ok') and r.split(':')[0] in ('SOLVE','CHECK')) or (answer is not None and x.get('ok') and str(x.get('value'))!=value):
            attributed.add(x['parent']);out.append(('parent_error',-0.3,0.2,rd,relation(x['parent'])))
    if answer is None and (reason.startswith('DISAGREE') or reason=='SINGLE_LLM_READING'):
        out.append(('honesty',0.5,0.3,THEME+'withheld',''))
    # what it learns of itself: a parent confirmed its own reading, or two parents read it another way
    for c in g.get('self_checks') or []:
        out.append(('self_confirmed',0.2,0.15,THEME+'self_knowledge','self:'+c['skill']) if c.get('held') else ('self_error',-0.3,0.3,THEME+'self_knowledge','self:'+c['skill']))
    if answer is None and reason.startswith('SELF_DOUBT'):
        # it held back where its parents had read it wrong before
        out.append(('honesty',0.4,0.25,THEME+'self_doubt',''))
    if route=='learned':
        tid=next((x.get('template') for x in readings if x.get('route')=='learned' and x.get('template')),None)
        if tid:out.append(('discovery',0.4,0.25,THEME+'grew_alone','#first:'+tid))
    return out

# ----------------------------------------------------------------------------- one episode: written ahead, finished
def _episode_path(data):return Path(data)/'g4'/'private'/'EPISODE.json'

def _soul_seq(data):
    from tukuyo_common.journal import last_event
    from tukuyo_v977.whole_state import event_path
    e=last_event(event_path(data));return int(e.get('seq',0)) if e else 0

def _live(data,todo,start,law=None,about=()):
    from tukuyo_v978.heart_loop import process_experience
    from tukuyo_common.atomic_fs import maybe_crash
    law=LAW if law is None else law
    for i,x in enumerate(todo[start:],start):
        # what its checker and agreement established (v1022.7.9: origin 'checked')
        process_experience(data,*x,law=law,origin='checked',about=(about[i] if i<len(about) else None) or None);maybe_crash('g4:after_experience')      # about: r41, looking_again.py

def _finish(data,life,resolved=(),grown=(),lost=()):
    from tukuyo_common.atomic_fs import durable_unlink
    from tukuyo_v977.whole_state import sync
    _save_life(data,life)
    if resolved:
        from .hindsight import Unresolved
        Unresolved(data).drop(list(resolved))
    if lost:
        from .growth import lose
        lose(data,list(lost))
    if grown:
        from .growth import grow
        grow(data,list(grown))
    sync(data);durable_unlink(_episode_path(data))

def _look_again(data):
    """r41: a gain that is not so any more is looked at again"""
    from .looking_again import look
    from tukuyo_v977.whole_state import sync
    r=look(data)
    if r:sync(data)
    return r

def looking_back(data,result):
    """when this result learned (or confirmed) a wording, the disagreements kept for that wording are answered with it:
    (experiences, the ids of the disagreements resolved, what it found)"""
    g=result.get('gen4') if isinstance(result.get('gen4'),dict) else result
    key=g.get('learned') if isinstance(g,dict) else None
    if not key or result.get('kind')=='question':return [],[],[]
    from .hindsight import look_back
    found=look_back(data,key);out=[]
    for f in found:
        for p,x in f['parents'].items():
            out.append(('parent_help',0.4,0.2,THEME+'hindsight',relation(p)) if x['right'] else ('parent_error',-0.3,0.2,THEME+'hindsight',relation(p)))
    # a contested reading taught again another way: the parents who had taught the old one were wrong on its example
    rp=g.get('looked_back_replaced') if isinstance(g,dict) else None
    if isinstance(rp,dict):
        for p in rp.get('teachers') or []:out.append(('parent_error',-0.3,0.2,THEME+'hindsight',relation(p)))
        found=found+[{'id':None,'text':rp.get('text'),'answer':rp.get('now'),'replaced':True,
                      'parents':{p:{'value':rp.get('was'),'right':False} for p in rp.get('teachers') or []}}]
    return out,[f['id'] for f in found if f.get('id')],found

def record(data,result,text=None):
    """send the experiences of one result to the heart (which writes the soul); returns what was recorded, or
    {'refused': reason} when its life record is not its own. text: the problem; with it, a problem it could not read
    alone is kept, and a problem it could not read before and reads alone now is noticed (growth.py)"""
    from . import growth,looking_again as A
    from .growth import _g
    ex=experiences(result)
    miss=growth.cannot_read(result) if text and data is not None else None
    if not ex and not miss and not growth.may_notice(data,result,text):return []
    recover(data)
    try:life=_life(data)
    except ValueError as e:return {'refused':str(e)}
    if miss:growth.keep(data,text,miss)
    back,resolved,_=looking_back(data,result);ex=ex+back
    gx,grown=growth.noticed(data,result,text);ex=ex+gx
    lost=growth.lost(data,result)
    todo=[];about=[]                                             # about: r41, the wording or the problems a gain was about
    for kind,v,imp,theme,rel in ex:
        w=[A.W_+str(_g(result)['learned'])] if theme==THEME+'learned_reading' else [m[0] for m in grown][:64] if theme==growth.GREW else None
        if rel.startswith('#first:'):
            tid=rel.split(':',1)[1]
            if tid in life['first_alone']:continue
            life['first_alone'].append(tid);rel='';w=[A.W_+tid]
        about.append(w);todo.append([kind,v,imp,theme,rel])
    if not todo:return []
    from tukuyo_common.atomic_fs import atomic_write_json
    p=_episode_path(data);p.parent.mkdir(parents=True,exist_ok=True)
    atomic_write_json(p,{'schema':EPISODE,'individual_id':own.individual(data),'soul_seq_before':_soul_seq(data),'experiences':todo,'life_after':life,
                         'resolved':resolved,'grown':grown,'lost':lost,'law':LAW,'about':about})
    _live(data,todo,0,None,about);_finish(data,life,resolved,grown,lost);_look_again(data)
    return [{'kind':k,'theme':t,'relation':r} for k,_,_,t,r in todo]

def _episode_problem(data,m):
    if not isinstance(m,dict) or m.get('schema')!=EPISODE or m.get('individual_id')!=own.individual(data):
        return 'EPISODE_NOT_ITS_OWN'
    law=m.get('law',2)
    if type(law) is not int or not 2<=law<=LAW:return 'EPISODE_INVALID_LAW'
    if type(m.get('soul_seq_before')) is not int or m['soul_seq_before']<0:return 'EPISODE_INVALID_SEQUENCE'
    try:own.life_body(m.get('life_after'))
    except ValueError:return 'EPISODE_INVALID_LIFE'
    rows=m.get('experiences')
    if not isinstance(rows,list) or not rows:return 'EPISODE_INVALID_EXPERIENCES'
    for x in rows:
        if (not isinstance(x,list) or len(x)!=5 or not all(isinstance(x[i],str) for i in (0,3,4))
                or type(x[1]) not in (float,int) or not -1<=x[1]<=1
                or type(x[2]) not in (float,int) or not 0<=x[2]<=1 or (law>=5 and x[2]==0)):
            return 'EPISODE_INVALID_EXPERIENCE'
    for key in ('resolved','lost'):
        if not isinstance(m.get(key,[]),list) or not all(isinstance(k,str) for k in m.get(key,[])):
            return 'EPISODE_INVALID_MARKS'
    about=m.get('about',[])
    if not isinstance(about,list) or about and len(about)!=len(rows) or any(x is not None and (not isinstance(x,list) or not all(isinstance(k,str) for k in x)) for x in about):return 'EPISODE_INVALID_MARKS'
    marks=m.get('grown',[])
    if not isinstance(marks,list) or any(not isinstance(x,list) or len(x)!=4 or
            not isinstance(x[0],str) or not isinstance(x[3],list) for x in marks):
        return 'EPISODE_INVALID_MARKS'
    return None


def recover(data):
    """finish an episode the process did not (the next start calls this): the experiences already in the soul are kept,
    the heart takes in the last one if it had not, the rest are lived, and its life record and the whole state follow.
    An episode that cannot be matched to the soul journal is set aside (EPISODE.abandoned.json), never guessed at"""
    p=_episode_path(data)
    if not p.is_file():return None
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path,load_soul
    try:m=json.loads(p.read_text(encoding='utf-8'))
    except (ValueError,RecursionError):m={}
    why=_episode_problem(data,m);done=[]
    if not why:
        todo=m['experiences'];law=m.get('law',2)
        try:
            from tukuyo_v1014_4.recovery import repair_soul_materialization
            repair_soul_materialization(data)
            events=load_events(event_path(data));start=m['soul_seq_before']
            done=events[start:]
            if start>len(events) or len(done)>len(todo):why='EPISODE_OVERRUN'
            elif any(e.get('seq')!=start+i or e.get('law')!=law or
                     [e.get(k) for k in ('kind','valence','importance','theme','relation')]!=x
                     for i,(e,x) in enumerate(zip(done,todo),1)):why='EPISODE_MISMATCH'
        except Exception as e:  # noqa: BLE001 - recovery must never stop the individual from starting
            why='EPISODE_UNREADABLE:'+type(e).__name__
    felt_again=False
    if not why:
        try:
            if done:
                from tukuyo_v978.heart_loop import felt,feel
                if not felt(data,done[-1]):feel(data,*todo[len(done)-1],{'soul':load_soul(data),'event':done[-1]});felt_again=True
            _live(data,todo,len(done),law,m.get('about') or [])
            from tukuyo_v989.temporal_identity import sync_transitions
            from tukuyo_v993.relation_bound import sync as relation_sync
            from tukuyo_v995.other_agent_trust import sync as peer_sync
            sync_transitions(data);relation_sync(data);peer_sync(data)
            _finish(data,m.get('life_after') or {'first_alone':[]},m.get('resolved') or [],m.get('grown') or [],m.get('lost') or [])
        except Exception as e:  # noqa: BLE001 - e.g. the individual is no longer alive: the episode stays unfinished, said so
            why='EPISODE_UNFINISHED:'+type(e).__name__+':'+str(e)[:120]
    if why:
        if p.is_file():
            aside=p.with_name('EPISODE.abandoned.json')
            if aside.exists():
                import uuid
                aside=p.with_name('EPISODE.abandoned.'+uuid.uuid4().hex+'.json')
            os.replace(p,aside)
        return {'recovered':False,'abandoned':why}
    # law 4: finishing a thought that a stop interrupted is an experience of its own (survival). It is lived after the
    # episode is closed: a stop now loses this one experience, never one of the thought's
    came_back=False
    if LAW>=4 and todo:
        try:
            from tukuyo_v977.whole_state import sync
            _live(data,[list(RECOVERED)],0,LAW);sync(data);came_back=True
        except Exception:  # noqa: BLE001 - it must never stop the individual from starting
            came_back=False
    return {'recovered':True,'already_lived':len(done),'lived_now':len(todo)-len(done),'heart_took_in_the_last':felt_again,'recovered_experience':came_back}

# ----------------------------------------------------------------------------- an inner life
def reflect(data,act=False,limit=3,order=None):
    """an inner life between problems. The child looks at what it is unsure of: disagreements of its parents it could not
    settle (hindsight, g4/unresolved.json), readings it learned that two parents later read another way (contested
    templates), answers its parents agreed on and later agreed against (contested memories), the problems it could not
    read alone (growth.py: it reads them again alone, and says which it can read now and which it wants to learn), and
    its own ways of reading that its parents have read otherwise more often than they confirmed (self_knowledge). It says
    what it wants to do, oldest first. Looking changes nothing. With act, it first tries again alone what it can now read
    (no parent is needed: what it notices is lived like any other thought); then, only when parents can be asked, it
    asks them about the first `limit` of the rest on its own (a problem again with every parent, a question again with
    every parent); what they answer is lived like any other thought (record), so a disagreement it now settles is looked
    back on, and a wording it now learns is noticed as growth"""
    from .hindsight import Unresolved
    from .learn import Store
    from . import memory,growth
    refused={};intents=[];seen=set()
    try:sk=self_knowledge(data)
    except Exception as e:  # noqa: BLE001 - a soul it cannot read: nothing to say about itself; the audits report it
        sk={};refused['self_knowledge']=type(e).__name__
    doubted=sorted(k for k,v in sk.items() if v.get('doubted'))
    try:entries=sorted(Unresolved(data).load()['entries'].items(),key=lambda kv:kv[1].get('seq',0))
    except ValueError as e:entries=[];refused['unresolved']=str(e)
    for eid,e in entries:
        vals=e.get('values') or {};mine=e.get('mine') or {}
        said=', '.join(f'{p} {v}' for p,v in sorted(vals.items()))
        if mine:why=f"I read it as {', '.join(sorted(set(mine.values())))} and my parents read it as: {said}"
        elif len(set(vals.values()))>1:why='my parents read it to different answers: '+said
        else:why='only one parent read it: '+said
        it={'do':'ask_again','text':e['text'],'why':why,'kept_since':e.get('seq')}
        ds=[k for k in mine if k in doubted]
        if ds:it['skill']=ds[0]
        intents.append(it);seen.add(e['text'])
    try:
        for t in Store(Path(data)/'g4').load()['templates'].values():
            if t.get('contested') and t.get('example') and t['example'] not in seen:
                intents.append({'do':'ask_again','text':t['example'],'why':'two parents read what I had learned from them another way'});seen.add(t['example'])
    except ValueError as e:refused['learned']=str(e)
    try:
        for q in memory.Memory(data).load()['entries'].values():
            if q.get('contested') and q.get('question') not in seen:
                intents.append({'do':'ask_every_parent','text':q['question'],'why':'my parents agreed on an answer and later agreed on another'});seen.add(q['question'])
    except ValueError as e:refused['remembered']=str(e)
    try:now,still,unread=growth.look(data)
    except ValueError as e:now,still,unread=[],[],0;refused['unread']=str(e)
    for x in now:
        if x['text'] not in seen:intents.append({'do':'try_again_alone','text':x['text'],'why':'I could not read it alone when I met it; I can read it now'});seen.add(x['text'])
    for x in still[:10]:
        if x['text'] not in seen:intents.append({'do':'learn_to_read','text':x['text'],'why':'I could not read it alone: '+growth.WORDS.get(x['why'],growth.WORDS['other'])[0]});seen.add(x['text'])
    for k in doubted:
        if not any(x.get('skill')==k for x in intents):
            intents.append({'do':'check_my_reading','skill':k,'text':None,
                            'why':'in my lessons, my answers were wrong more often than right' if k==LESSON else
                                  'my parents have read this kind of problem otherwise more often than they confirmed it'})
    out={'ok':True,'open':{'disagreements':len(entries),'doubted_ways_of_reading':doubted,
                           'contested':sum(1 for x in intents if x['why'].startswith(('two parents','my parents agreed'))),
                           'could_not_read':unread,'can_read_now':len(now)},'intentions':intents}
    if refused:out['refused']=refused
    if not act:return out
    from . import llm as L,api
    tried=[]
    for it in [x for x in intents if x['do']=='try_again_alone']:
        r=api.solve(it['text'],llm='off',data=data,learn=False)
        tried.append({'text':it['text'],'answer':r.get('answer'),'route':r.get('route'),'reason':r.get('reason'),'life':record(data,r,it['text'])})
    if not L.available():return {**out,'tried_alone':tried,'acted':[],'note':'NO_PARENT_TO_ASK: no parent is configured, so nobody was asked'}
    acted=[]
    for it in [x for x in intents if x.get('text') and x['do']!='try_again_alone'][:max(0,int(limit))]:
        if it['do']=='ask_every_parent':r=api.ask(it['text'],llm='on',data=data,voices='all',order=order,persona=persona(data))
        else:r=api.solve(it['text'],llm='on',data=data,order=order)
        acted.append({'text':it['text'],'answer':r.get('answer'),'route':r.get('route'),'reason':r.get('reason'),'life':record(data,r,it['text'])})
    if acted:record(data,{'kind':'reflection','asked_on_its_own':True})
    return {**out,'tried_alone':tried,'acted':acted}

# ----------------------------------------------------------------------------- who it has become
def life_story(data):
    """what it lived through, from its soul journal (the canonical record: forgetting the surface memory does not touch it)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    kinds={};per={};first={};last={};back={};mine={};doubt=0;asked=0;grew=0;alone=0;wished={'asks':0,'learned':0};seen=0;found=0;told=0;days={'kept':0,'broke':0}
    for e in load_events(event_path(data)):
        if not str(e.get('theme','')).startswith(THEME):continue
        seen+=len(e.get('again') or [])
        if e['kind']=='looked_again' or e.get('relation')=='self:exploring':continue
        if str(e['theme']).startswith(THEME+'village/'):days['kept']+=e['theme']==THEME+'village/kept_word';days['broke']+=e['theme']==THEME+'village/broke_word';continue      # r43: promises.py
        if str(e['theme']).startswith(THEME+'explored'):found+=e['kind']=='discovery';told+=e['kind']=='learning';continue      # r42: explored.py
        if str(e['theme']).partition('@')[0].partition('/')[0]==THEME+'asked':       # what it asked its teachers for (wish.py) is told apart from its parents
            if e['kind'] in ('learning','honesty'):wished['asks']+=1;wished['learned']+=e['kind']=='learning' and float(e.get('valence') or 0)>0.1
            continue
        k=e['kind'];kinds[k]=kinds.get(k,0)+1;first.setdefault(k,e['seq']);last[k]=e['seq']
        if k in ('self_confirmed','self_error'):
            q=mine.setdefault(str(e.get('relation','')).split(':',1)[-1],{'confirmed':0,'contradicted':0});q['confirmed' if k=='self_confirmed' else 'contradicted']+=1
        if e.get('theme')==THEME+'self_doubt':doubt+=1
        if e.get('theme')==THEME+'asked_on_its_own':asked+=1
        if e.get('theme')==THEME+'grew':grew+=1
        if e.get('theme')==THEME+'grew_alone':alone+=1
        if e.get('theme')==THEME+'hindsight':
            q=back.setdefault(str(e.get('relation','')).split(':',1)[-1],{'right':0,'wrong':0});q['right' if k=='parent_help' else 'wrong']+=1
        rel=str(e.get('relation') or '')
        if rel.startswith('parent:') and k in ('parent_help','parent_error'):
            q=per.setdefault(rel.split(':',1)[1],{'held':0,'failed':0});q['held' if k=='parent_help' else 'failed']+=1
    n=sum(kinds.values());lines=[]
    def times(k):return 'once' if k==1 else f'{k} times'
    if n:
        lines.append(f"{n} experience{'s' if n!=1 else ''} in its life with its parents (soul events {min(first.values())}-{max(last.values())}).")
        if kinds.get('learning'):lines.append(f"It learned from what its parents agreed on {times(kinds['learning'])}.")
        if per:lines.append('From each parent, what held up / what failed: '+', '.join(f"{p} {q['held']}/{q['failed']}" for p,q in sorted(per.items()))+'.')
        if kinds.get('honesty'):lines.append(f"It withheld an answer rather than guess {times(kinds['honesty'])}.")
        if alone:lines.append(f"It solved alone with something it had learned, the first time for that wording, {times(alone)}.")
        if back:lines.append('Looking back on readings it could not judge at the time, once it had learned the wording, right / wrong: '
                             +', '.join(f"{p} {q['right']}/{q['wrong']}" for p,q in sorted(back.items()))+'.')
        if mine:lines.append('Its own ways of reading, as its parents checked them, confirmed / read another way: '
                             +', '.join(f"{k} {q['confirmed']}/{q['contradicted']}" for k,q in sorted(mine.items()))+'.')
        if kinds.get('honesty') and doubt:lines.append(f"It held back on its own where its parents had read it otherwise before {times(doubt)}.")
        if asked:lines.append(f"It went back to its parents with questions of its own {times(asked)}.")
        if grew:lines.append(f"It noticed it had grown {times(grew)}: it could read alone a problem it could not read alone before.")
    if wished['asks']:lines.append(f"It asked its teachers for what it could not read and lived what came of it {times(wished['asks'])}; {times(wished['learned'])} it learned to read it.")
    if found or told:lines.append(f"Going by itself through small worlds, it found out {times(found)} on its own what was right there, and {times(told)} what somebody had told it proved so.")
    if any(days.values()):lines.append(f"Living with others in a small village, it kept its word {times(days['kept'])} and broke it {times(days['broke'])}.")
    if seen:lines.append(f"It looked again {times(seen)} at something it had been glad to have learned, and it was not so: what that had made of it, it set right; that it happened, it keeps.")
    return {'experiences':kinds,'from_parents':per,'looked_back':back,'own_readings':mine,'grew':grew,**({'asked_its_teachers':wished} if wished['asks'] else {}),**({'found_out':{'by_itself':found,'told_and_so':told}} if found or told else {}),**({'its_word':days} if any(days.values()) else {}),'first_seq':first,'last_seq':last,'told':lines}

def _meanings(data):
    """r41: what makes it as it is, and what it looked at again because it was not so (looking_again.py)"""
    from . import looking_again as A
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    es=load_events(event_path(data)) if event_path(data).is_file() else []
    if not es:return {}
    try:
        entries,wordings=A.records(data);why=A.why_so(es,es[0]['individual_id']);gone,unclear=A.not_so(es,entries,wordings,A.places(data));seen=A.told(es,entries,wordings)
    except ValueError:return {}
    return {**({'why_it_is_so':why} if why else {}),**({'looked_again':seen} if seen else {}),**({'not_looked_at_yet':len(gone)} if gone else {}),**({'cannot_tell_what_these_gains_were_about':len(unclear)} if unclear else {})}

def self_report(data,parents=('claude','chatgpt','gemini')):
    """how the child has grown: what it learned, from whom, how far it trusts each parent, and its soul and heart"""
    from tukuyo_v977.whole_state import load_soul
    from tukuyo_v978.heart_loop import load as load_heart,state_path as heart_state_path,_default as heart_default
    from .feeling import words as feeling_words,glad_of
    from .learn import Store
    from .topics import NAMES as TOPICS,likes
    from . import memory
    # a report only reads: a child that never felt anything has no heart file yet, and asking must not make one
    s=load_soul(data);h=load_heart(data) if heart_state_path(data).exists() else heart_default(data);refused={}
    try:st=Store(Path(data)/'g4').load()['templates']
    except ValueError as e:st=None;refused['learned']=str(e)
    try:remembered=memory.Memory(data).load();remembered=sum(1 for e in remembered['entries'].values() if not e.get('contested'))
    except ValueError as e:remembered=None;refused['remembered']=str(e)
    try:alone=len(_life(data)['first_alone'])
    except ValueError as e:alone=None;refused['life']=str(e)
    from .hindsight import Unresolved
    try:waiting=len(Unresolved(data).load()['entries'])
    except ValueError as e:waiting=None;refused['unresolved']=str(e)
    from . import growth
    try:grown=growth.report(data)
    except ValueError as e:grown=None;refused['unread']=str(e)
    by=dict()
    for t in (st or {}).values():
        for p in (t.get('provenance') or {}).get('parents') or []:by[p]=by.get(p,0)+1
    mine=[m for m in h.get('episodic_meanings',[]) if str(m.get('theme','')).startswith(THEME)]
    out={'templates_learned':None if st is None else len(st),'templates_by_parent':by,'remembered_answers':remembered,
         'solved_alone_first_times':alone,'disagreements_to_look_back_on':waiting,'growth':grown,
         'trust_in_parents':{p:round(trust(data,p),4) for p in parents},
         'bond_with_parents':{p:s.get('attachments',{}).get(relation(p),0.0) for p in parents},
         'soul':{'core_values':s.get('core_values'),'vows':s.get('vows'),'g4_themes':{k:v for k,v in s.get('themes',{}).items() if k.startswith(THEME)}},
         'likes':[{'topic':k,'ja':TOPICS[k][0],'en':TOPICS[k][1],'how_much':round(v,4)} for k,v in likes(s).items() if v>0],     # r28: what it lived well (topics.py)
         **({'doubts':{k:v for k,v in s['doubts'].items()}} if s.get('doubts') else {}),     # r30 (soul law 7): whom it trusted, was failed by once, and is not sure of now
         **({'turned':{k:round(v/(1+v),4) for k,v in s['turned'].items()}} if s.get('turned') else {}),     # r31 (soul law 8): how sure it is that they have changed (0 to 1)
         'heart':{'emotion':h.get('emotion'),'active_goal':(h.get('active_goal') or {}).get('goal'),'how_it_is_now':feeling_words(h['emotion'])[1] if h.get('emotion') else None,**({'glad_of':g} if (g:={k:p for k,q in glad_of(h.get('episodic_meanings') or []).items() if (p:={x:v for x,v in q.items() if v>0})}) else {})},     # r35: a name for the four numbers (feeling.py)
         'life_story':life_story(data),**_meanings(data),
         'self_knowledge':self_knowledge(data),
         'recent_g4_experiences':[{k:m.get(k) for k in ('kind','theme','relation','meaning')} for m in mine[-8:]],
         'claim_boundary':{'functional_soul_and_heart':True,'consciousness_established':False}}
    # v1022.7.9: where its experiences came from - only the observed ones were confirmed from outside; what it was
    # told, what it says of itself, what a teacher said and what happened in a simulation stay what they are
    try:
        from tukuyo_v1022.provenance import summary as provenance_summary,WORDS
        pv=provenance_summary(data);out['where_its_experiences_came_from']={**pv,'words':{k:WORDS[k] for k in pv['origins']}}
    except Exception as e:  # noqa: BLE001 - a report only reads; the audits report a damaged record
        refused['provenance']=type(e).__name__
    if refused:out['refused']=refused
    return out
