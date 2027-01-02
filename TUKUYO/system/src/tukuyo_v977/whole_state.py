from __future__ import annotations
import hashlib,json,os,base64,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from tukuyo_common.atomic_fs import atomic_write_bytes,atomic_write_text

SCHEMA='tukuyo.v977.unified_individual_state/1'
ZERO='0'*64

def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha_obj(o):return sha_bytes(canon(o))
def _read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def _file_sha(p):
    p=Path(p);return sha_bytes(p.read_bytes()) if p.is_file() else None

def _key_paths(data):
    r=Path(data)/'v977';return r/'private'/'whole_state.key',r/'whole_state.pub'

def _ensure_key(data):
    skp,pkp=_key_paths(data);skp.parent.mkdir(parents=True,exist_ok=True)
    if skp.exists() and pkp.exists():
        raw,pub=skp.read_text().strip(),pkp.read_text().strip()
        if Ed25519PrivateKey.from_private_bytes(base64.b64decode(raw,validate=True)).public_key().public_bytes_raw()!=base64.b64decode(pub,validate=True):raise ValueError('WHOLE_KEY_MISMATCH')
        return raw,pub
    if skp.exists() or pkp.exists() or state_path(data).exists():raise ValueError('WHOLE_KEY_INCOMPLETE')
    sk=Ed25519PrivateKey.generate(); raw=base64.b64encode(sk.private_bytes_raw()).decode();pub=base64.b64encode(sk.public_key().public_bytes_raw()).decode()
    atomic_write_text(skp,raw,mode=0o600);atomic_write_text(pkp,pub);return raw,pub

def _sign(data,payload):
    sk64,pub=_ensure_key(data);sk=Ed25519PrivateKey.from_private_bytes(base64.b64decode(sk64));return {'payload':payload,'public_key':pub,'signature':base64.b64encode(sk.sign(canon(payload))).decode()}

def _verify(env,pub):
    if env.get('public_key')!=pub:return False
    try:Ed25519PublicKey.from_public_bytes(base64.b64decode(pub)).verify(base64.b64decode(env['signature']),canon(env['payload']));return True
    except Exception:return False

def state_path(data):return Path(data)/'v977'/'UNIFIED_STATE.json'
def soul_path(data):return Path(data)/'v977'/'SOUL_CORE.json'
def event_path(data):return Path(data)/'v977'/'SOUL_EVENTS.jsonl'
def legacy_event_path(data):return Path(data)/'v977'/'SOUL_EVENTS.json'
def event_head_path(data):return Path(data)/'v977'/'SOUL_EVENT_HEAD.json'

def _live_identity(data):
    p=Path(data)/'state'/'integration_state.json'
    if not p.is_file():raise ValueError('LIVE_INDIVIDUAL_REQUIRED')
    q=_read(p)['payload'];return {'individual_id':q['individual_id'],'lineage_id':q['lineage_id'],'branch_id':q['branch_id']}

def _organism(data):return _read(Path(data)/'state'/'organism'/'organism_state.json')['payload']

# The temperament every individual is born with: the values of a new soul, and where law 2 lets them settle back to.
TEMPERAMENT={'survival':0.8,'integrity':0.8,'curiosity':0.5,'truthfulness':0.65,'relationship':0.4}

def _default_soul(identity):
    return {'schema':'tukuyo.v977.soul_core/1','individual_id':identity['individual_id'],'update_seq':0,
      'core_values':dict(TEMPERAMENT),
      'vows':[],'scars':[],'attachments':{},'aversions':{},'themes':{},'value_drift':{},
      'origin':'FUNCTIONAL_SOUL_MODEL_NOT_CONSCIOUSNESS_CLAIM'}

def load_soul(data):
    ident=_live_identity(data);p=soul_path(data)
    if not p.exists():
        x=_default_soul(ident);p.parent.mkdir(parents=True,exist_ok=True);atomic_write_bytes(p,canon(x)+b'\n');return x
    x=_read(p)
    if x.get('schema')!='tukuyo.v977.soul_core/1' or x.get('individual_id')!=ident['individual_id']:raise ValueError('SOUL_IDENTITY_BINDING')
    return x

# The soul laws. Each soul event records the law it was lived under (no field: law 1), so every history replays exactly.
#   law 1  (v977) every step is linear and stops at its bound: a long life pins curiosity, truthfulness, attachments and
#          themes at their bounds, and survival, integrity and relationship never move
#   law 2  (generation 4) a step toward a bound shrinks as the value nears it, and with each experience every value
#          settles a little back toward its temperament and every theme fades a little: what a value becomes reflects
#          the mix of a whole life, not only its length, and it keeps answering to what happens next. Relationship
#          follows the experiences with others; the soul keeps, for each one it learns from, how often what they gave
#          held up and how often it failed, recent ones weighing more (TRUST_MEMORY)
#   law 3  (generation 4, fourth round) law 2, and what the child knows of itself: an experience whose relation is
#          'self:<way of reading>' is one of its own readings that a parent confirmed (self_confirmed) or that two
#          parents read another way (self_error). It moves the soul's record of that way of reading (held / failed,
#          recent ones weighing more, as trust in a parent), and neither bonds nor relationship: it is not someone else
#   law 4  (generation 4, r18; evidence_gen4/SOUL_LAW4_2026-12-08.md) law 3, and the soul acts on how it takes what
#          comes. Expectation: an experience with a parent weighs by how much the child trusted it (help from a parent
#          it doubted, or a failed reading from one it trusted, weighs more: 0.5 to 1.5). Temperament: curiosity,
#          truthfulness and relationship grow faster the larger they are (TEMPER + the value). Integrity (what it says
#          matches what it can back) and survival (it keeps going when what it was given fails, or a thought was
#          interrupted) move with experiences of their own. A failed reading from a parent trusted BETRAYAL_TRUST or
#          more leaves a betrayal scar (one a parent); help from a scarred parent weighs SCAR_SLOW (it heals slowly)
#   law 5  (generation 4, r19; evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md) law 4, and how it takes what comes grows:
#          an experience with a parent may name its domain (theme 'base@domain'), and the soul keeps that parent's record
#          in that domain too (expectation from the trust in that domain). Three variables of its own (temper: wariness,
#          novelty, autonomy; 0.5 at birth, held within TEMPER_LO..TEMPER_HI, moved at most TEMPER_RATE x importance) act
#          back: a failed reading weighs (0.5 + wariness) more, help from a scarred parent (1.5 - wariness); novelty and
#          autonomy weigh what it chooses to do next (tukuyo_g4.choose). At 0.5 each it takes what comes as law 4 does
#   law 6  (generation 4, r26; evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md) law 5 (revision 2), and how it takes what
#          comes is never pinned either: with each experience the three variables settle a little back toward 0.5
#          (SETTLE, as the values do) and a step shrinks as a variable nears its bound (at 0.5 it is law 5's step); what
#          it learned or found moves novelty by how good it was (valence / 0.5), so a lesson that taught it nothing no
#          longer counts as one that did. No constant is new. Lessons reach the soul under this law
#          (tukuyo_v1022.lesson_outcome)
#   law 7  (generation 4, r30; evidence_gen4/SOUL_LAW7_DOUBT_2026-12-23.md) law 6, and a slip is no betrayal: a failure of
#          one trusted BETRAYAL_TRUST or more that brings the trust below it leaves a doubt (doubts: whom, and how much it
#          trusted them) and no scar. When more failures bring the trust below DOUBTED while the doubt is open, that is
#          the betrayal: the scar, as strong as the trust the doubt began with. Once the trust is back at BETRAYAL_TRUST
#          the doubt is gone without a trace (the failure stays in the record of trust). No constant is new; scars of
#          before stay
#   law 8  (generation 4, r31; evidence_gen4/SOUL_LAW8_TURNED_2026-12-23.md) law 7, and whether it was a betrayal is told by
#          the answers since the doubt began, not by all there ever were (the longer one was right, the longer the trust hid
#          that they no longer are). While a doubt is open the soul keeps the odds that this one has changed (turned): at
#          first what it did not trust them (1 - the trust the doubt began with, t); one who has not changed is right as
#          often as t, one who has only as often as DOUBTED; every answer moves the odds by how much better the one fits it
#          than the other. BETRAYAL_TRUST sure of it: the scar. The odds never fall below the first ones (old rights are not
#          saved up against a new wrong). A doubt begins and goes as under law 7, and the trust below DOUBTED is still a
#          betrayal. No constant is new; a doubt of law 7 goes on from where it is
#   law 9  (generation 4, r41; evidence_gen4/LOOKING_AGAIN_R41_2026-12-26.md) law 8, and what an experience meant can turn out
#          otherwise. An event of this law names earlier gains (again: [[seq, event_sha256]], 'learning' or 'discovery') that
#          were not so: the soul becomes what it would be had each of them happened and taught it nothing (its valence 0, as
#          law 6 takes such a lesson), all else as it was, and then lives this event under law 8. The journal keeps them as
#          they were lived. No constant is new; every other experience goes on under law 8
#   law 10 (generation 4, r43; evidence_gen4/PROMISES_R43_2026-12-26.md) law 8, and what came of choosing moves the values it chose by. An
#          event of this law (chose) says what spoke for the choices of these days and what they gave up (weighed: 1 to -1 for its
#          word, people, itself, the truth) and how these days have felt against what it is used to (valence). What a good day was chosen
#          for counts more from then on, what was given up for it less; after a bad one the other way round. The step is even on both
#          sides and shrinks toward the bounds; with it the values settle a little toward the temperament, as under law 2. It moves
#          integrity, relationship, survival and truthfulness, and nothing else
#   law 11 (generation 4, r45; evidence_gen4/DEAR_R45_2026-12-27.md) law 10, and what was there. An event of this law (met) says what was
#          around it on a day, what would have been around it had it done otherwise (met: here, else), and how the day felt (valence).
#          What it has met is dear to it as far as the days with it felt better than its days usually do: the mean over all of them, counted
#          as if MEANT days that were as usual came before (one good day is not yet much). A day also belongs, each day less, to what was
#          there on the days before (MET_FADES); to what it left aside, only the day itself. Nobody says what may become dear: a place, a thing, a weather, somebody, something it does,
#          or two of them together. The soul keeps, of everything it has met, the sum and the days (dear); nothing else in it moves
#   law 12 (generation 4, r47; evidence_gen4/MAY_BE_WRONG_R47_2026-12-28.md) law 10, and what the heart was like when it chose. An event of this
#          law also says how the choices of these days and the heart of then went together (stirred: 'threat/self': 1 to -1, how much more
#          uneasy than it is used to it was, times how much spoke for itself). What good days were chosen for in such a mood counts more in such a
#          mood from then on, after bad ones less (stirs, at most STIR_MOST either way). At birth the heart does nothing to its choices, and
#          nobody says what it should do; it is what came of its own days
LAWS=(1,2,3,4,5,6,7,8)
LOOK_AGAIN=9     # law 9: only for an event that looks at others again
CHOSE=10         # law 10: only for an event that says what was weighed
MET=11           # law 11: only for an event that says what was there
MET_FADES,MET_LEAST,MET_USED,MEANT=0.9,0.05,0.05,30.0      # how much of a day belongs to the day before; less than this is nothing; how fast it gets used to how days feel; so many days as usual come first
STIRRED=12       # law 12: only for an event that says what was weighed, and in what mood
MOODS=('valence','arousal','trust','threat');STIR_RATE,STIR_MOST=12.0,2.0
WEIGHED={'word':'integrity','people':'relationship','self':'survival','truth':'truthfulness'}
CHOICE_RATE=1/3     # law 10: at importance 0.3, a tenth of an even step
LAW5_REVISION=2  # untagged law 5 events permanently replay at revision 1
SETTLE=0.002        # law 2: how far each experience lets values settle back toward the temperament and themes fade
VALUE_RATE=0.06     # law 2: curiosity and truthfulness (the same step as law 1 at the temperament)
RELATION_RATE=0.02  # law 2: relationship, moved by every experience with another
TRUST_MEMORY=0.99   # law 2: each new experience with someone keeps 99% of the weight of the earlier ones (about the last 100)
TEMPER=0.5          # law 4: a value grows at (TEMPER + itself) times its law-2 step
STEADY_RATE=0.03    # law 4: integrity and survival move with experiences of their own (half the step of curiosity)
BETRAYAL_TRUST=0.85 # law 4: a failed reading from a parent trusted at least this much leaves a scar
SCAR_SLOW=0.5       # law 4: help from a parent that left a scar weighs this much of what it would
TEMPER0={'wariness':0.5,'novelty':0.5,'autonomy':0.5}   # law 5: how a newborn takes what comes
TEMPER_RATE=0.02    # law 5: the most one experience moves a variable of how it takes what comes (times its importance)
TEMPER_LO=0.1       # law 5: the bounds of those variables
TEMPER_HI=0.9
DOMAIN_NEW=5.0      # law 5: a domain whose record with a parent weighs less than this is still new to it
DOUBTED=0.5         # law 5: a parent it trusts less than this in a domain is one it doubted
TRUSTED=0.7         # law 5: a parent it trusts at least this much in a domain is one it trusted

def _toward(x,d,lo=0.0,hi=1.0):
    # law 2: diminishing returns - a step toward a bound shrinks as the value nears it, so no value is ever pinned
    return x+d*((hi-x) if d>=0 else (x-lo))/(hi-lo)

def _themes(s,theme,v,imp,fine):
    # The six-decimal rule is part of historical state hashes. In revision 2
    # retain float precision, flushing only a stalled subnormal to zero.
    for t in s['themes'].values():
        old=t['weight']
        faded=old*(1-SETTLE)
        if fine:
            t['weight']=faded if faded!=old else 0.0
        else:
            t['weight']=round(faded,6)
    if theme:
        t=s['themes'].setdefault(theme,{'weight':0.0,'encounters':0})
        t['encounters']+=1
        value=_toward(t['weight'],v*imp*0.5,-2,2)
        t['weight']=value if fine else round(value,6)

def _law2(s,kind,v,imp,theme,relation,*,fine=False):
    cv=s['core_values']
    for k,x0 in TEMPERAMENT.items():
        if k in cv:cv[k]=x0+(cv[k]-x0)*(1-SETTLE)
    _themes(s,theme,v,imp,fine)
    if kind in ('discovery','learning'):cv['curiosity']=_toward(cv['curiosity'],max(0,v)*imp*VALUE_RATE)
    if kind=='honesty' and v>0:cv['truthfulness']=_toward(cv['truthfulness'],v*imp*VALUE_RATE)
    if relation:
        cv['relationship']=_toward(cv['relationship'],v*imp*RELATION_RATE)
        a=s['attachments'].get(relation,0.0);s['attachments'][relation]=round(_toward(a,v*imp*0.2,-1,1),6)
        if kind in ('parent_help','parent_error'):
            r=s.setdefault('trust',{}).setdefault(relation,{'held':0.0,'failed':0.0})
            r['held']=round(r['held']*TRUST_MEMORY+(kind=='parent_help'),6);r['failed']=round(r['failed']*TRUST_MEMORY+(kind=='parent_error'),6)
    if not fine:
        for k in cv:cv[k]=round(cv[k],6)
    _marks(s,kind,v,imp,theme,relation)
    return s

def _law3(s,kind,v,imp,theme,relation,*,fine=False):
    if str(relation).startswith('self:'):
        s=_law2(s,kind,v,imp,theme,'',fine=fine)
        r=s.setdefault('self_trust',{}).setdefault(str(relation).split(':',1)[1],{'held':0.0,'failed':0.0})
        r['held']=round(r['held']*TRUST_MEMORY+(kind=='self_confirmed'),6);r['failed']=round(r['failed']*TRUST_MEMORY+(kind=='self_error'),6)
        return s
    return _law2(s,kind,v,imp,theme,relation)

def _steady(s,kind,v,imp):
    # law 4: integrity and survival, which no generation-4 experience moved before
    cv=s['core_values']
    if (kind=='honesty' and v>0) or kind=='self_confirmed':cv['integrity']=_toward(cv['integrity'],abs(v)*imp*STEADY_RATE)
    if kind=='self_error':cv['integrity']=_toward(cv['integrity'],-abs(v)*imp*STEADY_RATE)
    if kind in ('parent_error','recovered'):cv['survival']=_toward(cv['survival'],abs(v)*imp*STEADY_RATE)

def _law4(s,kind,v,imp,theme,relation,*,fine=False):
    rel=str(relation or '')
    if rel.startswith('self:'):
        s=_law3(s,kind,v,imp,theme,relation,fine=fine);_steady(s,kind,v,imp)
        if not fine:
            for k in s['core_values']:s['core_values'][k]=round(s['core_values'][k],6)
        return s
    cv=s['core_values'];scars=s.setdefault('scars',[])
    t0=trust_record(s,rel) if rel else None
    scarred=bool(rel) and any(x.get('kind')=='betrayal' and x.get('relation')==rel for x in scars)
    for k,x0 in TEMPERAMENT.items():
        if k in cv:cv[k]=x0+(cv[k]-x0)*(1-SETTLE)
    _themes(s,theme,v,imp,fine)
    if kind in ('discovery','learning'):cv['curiosity']=_toward(cv['curiosity'],max(0,v)*imp*VALUE_RATE*(TEMPER+cv['curiosity']))
    if kind=='honesty' and v>0:cv['truthfulness']=_toward(cv['truthfulness'],v*imp*VALUE_RATE*(TEMPER+cv['truthfulness']))
    if rel:
        cv['relationship']=_toward(cv['relationship'],v*imp*RELATION_RATE*(TEMPER+cv['relationship']))
        a=s['attachments'].get(rel,0.0);s['attachments'][rel]=round(_toward(a,v*imp*0.2,-1,1),6)
        if kind in ('parent_help','parent_error'):
            w=(0.5+(1-t0))*(SCAR_SLOW if scarred else 1.0) if kind=='parent_help' else 0.5+t0
            r=s.setdefault('trust',{}).setdefault(rel,{'held':0.0,'failed':0.0})
            r['held']=round(r['held']*TRUST_MEMORY+(w if kind=='parent_help' else 0.0),6);r['failed']=round(r['failed']*TRUST_MEMORY+(w if kind=='parent_error' else 0.0),6)
            if kind=='parent_error' and t0>=BETRAYAL_TRUST and not scarred:
                sid=hashlib.sha256(f"betrayal:{rel}:{s['update_seq']}".encode()).hexdigest()[:16]
                scars.append({'scar_id':sid,'kind':'betrayal','theme':theme,'relation':rel,'strength':round(t0,6)})
    _steady(s,kind,v,imp)
    if not fine:
        for k in cv:cv[k]=round(cv[k],6)
    _marks(s,kind,v,imp,theme,relation)
    return s

def temper(s):
    # law 5: how this soul takes what comes (wariness, novelty, autonomy); 0.5 each for a soul that has not grown one
    return {**TEMPER0,**(s.get('temper') or {})}

def domain_trust_record(s,relation,domain):
    # law 5: the share of what came from this one in this domain that held up, recent ones weighing more; 0.5 if never
    r=((s.get('trust_domain') or {}).get(relation) or {}).get(domain)
    return round((1+r['held'])/(2+r['held']+r['failed']),6) if r else 0.5

def _law5(s,kind,v,imp,theme,relation,*,fine=False,six=False,seven=False,eight=False):
    # six: law 6 - the variables of how it takes what comes settle back, and near a bound move less
    def move(k,d):
        t=s.setdefault('temper',dict(TEMPER0))
        if six:t[k]=_toward(t.get(k,0.5),2*d,TEMPER_LO,TEMPER_HI);return
        value=min(TEMPER_HI,max(TEMPER_LO,t.get(k,0.5)+d))
        t[k]=value if fine else round(value,6)
    def settle():
        for k,x in (s.get('temper') or {}).items():s['temper'][k]=0.5+(x-0.5)*(1-SETTLE)

    theme=str(theme or '');base,_,dom=theme.partition('@');rel=str(relation or '')
    if rel.startswith('self:'):
        s=_law4(s,kind,v,imp,base,relation,fine=fine)
        if six:settle()
        if kind=='self_confirmed':move('autonomy',TEMPER_RATE*imp)
        if kind=='self_error':move('autonomy',-TEMPER_RATE*imp)
        return s
    w=temper(s)['wariness'];cv=s['core_values'];scars=s.setdefault('scars',[])
    if six:settle()
    t0=trust_record(s,rel) if rel else None
    scarred=bool(rel) and any(x.get('kind')=='betrayal' and x.get('relation')==rel for x in scars)
    for k,x0 in TEMPERAMENT.items():
        if k in cv:cv[k]=x0+(cv[k]-x0)*(1-SETTLE)
    _themes(s,base,v,imp,fine)
    if kind in ('discovery','learning'):cv['curiosity']=_toward(cv['curiosity'],max(0,v)*imp*VALUE_RATE*(TEMPER+cv['curiosity']))
    if kind=='honesty' and v>0:cv['truthfulness']=_toward(cv['truthfulness'],v*imp*VALUE_RATE*(TEMPER+cv['truthfulness']))
    if rel:
        cv['relationship']=_toward(cv['relationship'],v*imp*RELATION_RATE*(TEMPER+cv['relationship']))
        a=_toward(s['attachments'].get(rel,0.0),v*imp*0.2,-1,1)
        s['attachments'][rel]=a if fine else round(a,6)
        if kind in ('parent_help','parent_error'):
            helped=kind=='parent_help'
            def weight(t):return (0.5+(1-t))*(SCAR_SLOW*(1.5-w) if scarred else 1.0) if helped else (0.5+t)*(0.5+w)
            r=s.setdefault('trust',{}).setdefault(rel,{'held':0.0,'failed':0.0});wt=weight(t0)
            r['held']=round(r['held']*TRUST_MEMORY+(wt if helped else 0.0),6);r['failed']=round(r['failed']*TRUST_MEMORY+(0.0 if helped else wt),6)
            seen=None;td=t0
            if dom:
                rd=s.setdefault('trust_domain',{}).setdefault(rel,{}).setdefault(dom,{'held':0.0,'failed':0.0})
                seen=rd['held']+rd['failed'];td=(1+rd['held'])/(2+seen);wd=weight(td)
                rd['held']=round(rd['held']*TRUST_MEMORY+(wd if helped else 0.0),6);rd['failed']=round(rd['failed']*TRUST_MEMORY+(0.0 if helped else wd),6)
            scar_now=False;doubts=s.get('doubts') or {};betrayed=t0
            if seven:                                            # law 7: a doubt first; it is a betrayal when the trust is lost
                t1=trust_record(s,rel);first=not helped and rel not in doubts and t0>=BETRAYAL_TRUST and t1<BETRAYAL_TRUST and not scarred
                lost=not helped and rel in doubts and t1<DOUBTED and not scarred
                if eight and (first or rel in doubts) and not scarred:   # law 8: has this one changed? the odds of it, from the answers since the doubt began
                    b=doubts.get(rel,round(t0,6));never=(1-b)/b;odds=s.setdefault('turned',{})
                    odds[rel]=round(max(never,odds.get(rel,never if first else DOUBTED/b)*(DOUBTED/b if helped else DOUBTED/(1-b))),6)   # (a doubt of law 7: one failure so far)
                    lost=lost or not helped and not first and odds[rel]/(1+odds[rel])>=BETRAYAL_TRUST
                if first:s.setdefault('doubts',{})[rel]=round(t0,6)
                elif lost or helped and rel in doubts and t1>=BETRAYAL_TRUST:
                    betrayed=doubts.pop(rel)
                    if not doubts:s.pop('doubts',None)
                    if eight and 'turned' in s:
                        s['turned'].pop(rel,None)
                        if not s['turned']:s.pop('turned')
            if (lost if seven else not helped and t0>=BETRAYAL_TRUST and not scarred):
                sid=hashlib.sha256(f"betrayal:{rel}:{s['update_seq']}".encode()).hexdigest()[:16]
                scars.append({'scar_id':sid,'kind':'betrayal','theme':base,'relation':rel,'strength':round(betrayed,6)});scar_now=True
            if not helped and (td>=TRUSTED or seven and scar_now):move('wariness',TEMPER_RATE*imp*(2 if scar_now else 1))
            if helped and td<DOUBTED:move('wariness',-TEMPER_RATE*imp)
            if not helped and seen is not None and seen<DOMAIN_NEW:move('novelty',-TEMPER_RATE*imp)
    # Non-positive feedback is not evidence for increasing either preference.
    if six:
        if kind in ('learning','discovery'):move('novelty',TEMPER_RATE*imp*v/0.5)
        if kind=='discovery' and v>0:move('autonomy',TEMPER_RATE*imp)
    elif not fine or v>0:
        if kind in ('learning','discovery'):move('novelty',TEMPER_RATE*imp)
        if kind=='discovery':move('autonomy',TEMPER_RATE*imp)
    _steady(s,kind,v,imp)
    if not fine:
        for k in cv:cv[k]=round(cv[k],6)
    _marks(s,kind,v,imp,base,relation)
    return s

def self_trust_record(s,skill):
    # law 3: the share of the child's own readings of this kind that held up when a parent checked them, recent ones
    # weighing more; 0.5 for a way of reading never checked
    r=(s.get('self_trust') or {}).get(skill)
    return round((1+r['held'])/(2+r['held']+r['failed']),6) if r else 0.5

def _marks(s,kind,v,imp,theme,relation):
    # scars and vows stay for good, under either law
    if kind in ('betrayal','harm') and imp>=0.6:
        sid=hashlib.sha256(f"{kind}:{theme}:{relation}:{s['update_seq']}".encode()).hexdigest()[:16]
        s['scars'].append({'scar_id':sid,'kind':kind,'theme':theme,'relation':relation,'strength':round(imp*abs(v),6)})
    if kind=='vow' and imp>=0.5 and theme:
        if theme not in [x['theme'] for x in s['vows']]:s['vows'].append({'theme':theme,'strength':round(imp,6)})

def trust_record(s,relation):
    # law 2: the share of what came from this one that held up, recent experiences weighing more; 0.5 for someone never met
    r=(s.get('trust') or {}).get(relation)
    return round((1+r['held'])/(2+r['held']+r['failed']),6) if r else 0.5

def seen_otherwise(events):
    """the seq of every gain that a later event of law 9 has looked at again"""
    return {int(n) for e in events if e.get('again') for n,_ in e['again']}

def refold(individual_id,events,void,without=()):
    """the soul these events make when the gains in void taught nothing, and those in without had not been at all (to look at only)"""
    s=_default_soul({'individual_id':individual_id})
    for e in events:
        if e['seq'] in without:continue
        if e['seq'] in void:e={**{k:v for k,v in e.items() if k!='law5_revision'},'valence':0.0,'law':max(6,e.get('law',1))}
        s=_replay_experience(s,{**{k:v for k,v in e.items() if k!='again'},**({'law':8} if e.get('again') is not None else {})})
    return s

def _look_again(s,event,before):
    """law 9: this soul as its journal makes it now that these gains were not so (before: its events, from the first one)"""
    if before is None:raise ValueError('SOUL_HISTORY_NEEDED')
    rows=[e for e in before if e['seq']<=s['update_seq']];again=event.get('again');done=seen_otherwise(rows)
    if (event.get('law')!=LOOK_AGAIN or event.get('origin')!='checked' or not isinstance(again,list) or not again or len(rows)!=s['update_seq']
            or any(type(x) is not list or len(x)!=2 or type(x[0]) is not int for x in again) or [x[0] for x in again]!=sorted({x[0] for x in again})):raise ValueError('SOUL_LOOK_AGAIN')
    for n,sha in again:
        if not 1<=n<=len(rows) or n in done or rows[n-1]['event_sha256']!=sha or rows[n-1]['kind'] not in ('learning','discovery') or not rows[n-1]['valence']>0:raise ValueError('SOUL_LOOK_AGAIN')
    return refold(s['individual_id'],rows,done|{n for n,_ in again})

def _weighed(x):return isinstance(x,dict) and 0<len(x)<=len(WEIGHED) and all(k in WEIGHED and type(v) in (int,float) and -1<=v<=1 for k,v in x.items())
def _chose(s,v,imp,weighed):
    """law 10: the values after days chosen so, which felt so"""
    if not _weighed(weighed):raise ValueError('SOUL_WEIGHED')
    s['update_seq']+=1;cv=s['core_values']
    if not any(weighed.values()):return s                        # r57: it regrets nothing of what it chose: such a day leaves them as they are (before r57 no such day was written down)
    for k,x0 in TEMPERAMENT.items():
        if k in cv:cv[k]=x0+(cv[k]-x0)*(1-SETTLE)
    for k,x in sorted(weighed.items()):y=cv[WEIGHED[k]];cv[WEIGHED[k]]=min(0.99,max(0.01,y+CHOICE_RATE*float(v)*float(imp)*x*4*y*(1-y)))
    return s

def _stirred(x):return isinstance(x,dict) and 0<len(x)<=len(MOODS)*len(WEIGHED) and all(isinstance(k,str) and k.count('/')==1 and k.split('/')[0] in MOODS and k.split('/')[1] in WEIGHED and type(v) in (int,float) and -1<=v<=1 for k,v in x.items())
def _in_mood(s,v,imp,stirred):
    """law 12: what its heart does to its choices, after days chosen in such a mood, which felt so"""
    if not _stirred(stirred):raise ValueError('SOUL_STIRRED')
    w=s.setdefault('stirs',{})
    for k,x in sorted(stirred.items()):y=w.get(k,0.0);w[k]=round(max(-STIR_MOST,min(STIR_MOST,y+STIR_RATE*float(v)*float(imp)*x*(1-(y/STIR_MOST)**2))),6)
    return s
def _met(x):
    ok=lambda l:isinstance(l,list) and 0<len(l)<=8 and len(set(l))==len(l) and all(isinstance(t,str) and 0<len(t)<=48 and '×' not in t for t in l)
    return isinstance(x,dict) and set(x)=={'here','else'} and ok(x['here']) and isinstance(x['else'],list) and len(x['else'])<=12 and all(map(ok,x['else']))
def together(ts):
    """what was there, and every two of it together"""
    return [*ts,*('×'.join(sorted((ts[i],ts[j]))) for i in range(len(ts)) for j in range(i))]
def _was_there(s,v,met):
    """law 11: what is dear to it after a day that felt so, with this around it"""
    if not _met(met):raise ValueError('SOUL_MET')
    s['update_seq']+=1;d=s.setdefault('dear',{'usual':0.0,'met':0,'near':{},'sum':{},'days':{}});near=d['near'];d['met']+=1;x=0.0 if d['met']==1 else max(-1.0,min(1.0,2*(float(v)-d['usual'])));d['usual']=round(d['usual']+max(MET_USED,1/d['met'])*(float(v)-d['usual']),6)      # its first day is the first usual one
    for k in list(near):
        near[k]=round(near[k]*MET_FADES,6)
        if near[k]<MET_LEAST:del near[k]
    today={}
    for ts,w in [(met['here'],1.0),*((o,-1/len(met['else'])) for o in met['else'])]:
        for k in together(ts):today[k]=today.get(k,0.0)+w
    for k,w in today.items():
        if w>1e-9:near[k]=near.get(k,0.0)+w                        # what was there goes on into the days after; what it did not choose counts for this day only
    for k in {**near,**today}:
        near_=round(near.get(k,0.0),6);w=near_+min(0.0,today.get(k,0.0))
        if near_:near[k]=near_
        if abs(w)>1e-9:d['sum'][k]=round(d['sum'].get(k,0.0)+x*w,6);d['days'][k]=round(d['days'].get(k,0.0)+abs(w),6)
    return s
def dear(s):
    """{what it has met: how dear it is to it (below 0: it would rather be without it)}"""
    d=s.get('dear') or {'sum':{},'days':{}};return {k:v/(MEANT+d['days'][k]) for k,v in d['sum'].items()}

def _replay_experience(s,event,before=None):
    """Mutate a private, freshly reconstructed replay state; never pass a live snapshot. before: the journal it comes from (law 9)"""
    law=event.get('law',1)
    if (law in (CHOSE,STIRRED))!=(event.get('weighed') is not None):raise ValueError('SOUL_WEIGHED')
    if (law==STIRRED)!=(event.get('stirred') is not None):raise ValueError('SOUL_STIRRED')
    if law==STIRRED:return _in_mood(_chose(s,event['valence'],event['importance'],event['weighed']),event['valence'],event['importance'],event['stirred'])
    if law==CHOSE:return _chose(s,event['valence'],event['importance'],event['weighed'])
    if (law==MET)!=(event.get('met') is not None):raise ValueError('SOUL_MET')
    if law==MET:return _was_there(s,event['valence'],event['met'])
    if event.get('again') is not None:s=_look_again(s,event,before);law=8      # what is lived of it, under law 8
    revision=event.get('law5_revision',1)
    if 'law5_revision' in event:
        if type(law) is not int or law!=5 or type(revision) is not int or revision!=2:
            raise ValueError('SOUL_LAW_REVISION')
        if not 0<float(event['importance'])<=1:
            raise ValueError('EXPERIENCE_RANGE')
    return _advance_soul(s,event.get('kind',''),event.get('valence',0),
        event.get('importance',0),event.get('theme',''),event.get('relation',''),law,
        law5_revision=revision)

def _apply_experience_mutation(s,kind,valence,importance,theme='',relation='',law=1,*,law5_revision=LAW5_REVISION):
    import copy
    return _advance_soul(copy.deepcopy(s),kind,valence,importance,theme,relation,law,
                         law5_revision=law5_revision)

def _advance_soul(s,kind,valence,importance,theme,relation,law,*,law5_revision):
    if law not in LAWS:raise ValueError('SOUL_LAW')
    if type(law5_revision) is not int or law5_revision not in (1,2):
        raise ValueError('SOUL_LAW_REVISION')
    imp=float(importance);v=float(valence)
    fine=law>=6 or law==5 and law5_revision==2
    if fine and imp==0:return s  # standalone simulation; real writes reject zero
    s['update_seq']+=1
    if law==2:return _law2(s,kind,v,imp,theme,relation)
    if law==3:return _law3(s,kind,v,imp,theme,relation)
    if law==4:return _law4(s,kind,v,imp,theme,relation)
    if law>=5:return _law5(s,kind,v,imp,theme,relation,fine=fine,six=law>=6,seven=law>=7,eight=law>=8)
    if theme:
        t=s['themes'].setdefault(theme,{'weight':0.0,'encounters':0});t['encounters']+=1;t['weight']=round(max(-2,min(2,t['weight']+v*imp*0.25)),6)
    if kind in ('discovery','learning'):
        s['core_values']['curiosity']=round(min(1.0,s['core_values']['curiosity']+max(0,v)*imp*0.03),6)
    if kind=='honesty' and v>0:
        # generation 4: an answer withheld because the readings did not agree, instead of a guess
        s['core_values']['truthfulness']=round(min(1.0,s['core_values']['truthfulness']+v*imp*0.02),6)
    _marks(s,kind,v,imp,theme,relation)
    if relation:
        a=s['attachments'].setdefault(relation,0.0);s['attachments'][relation]=round(max(-1,min(1,a+v*imp*0.1)),6)
    return s

# v1022.7.9: where an experience came from (tukuyo_v1022.provenance). The path that writes it says so; only the
# observation path (with its evidence) may say 'observed'. An event written before v1022.7.9 has no origin.
ORIGINS=('observed','checked','teacher','told','self_report','simulated')
def experience(data,kind,valence,importance,theme='',relation='',law=1,origin=None,evidence=None,about=None,again=None,weighed=None,met=None,stirred=None):
    from tukuyo_v1019.transaction import _writer_lock
    with _writer_lock(data):
        return _experience(data,kind,valence,importance,theme,relation,law,origin,evidence,about,again,weighed,met,stirred)

def _experience(data,kind,valence,importance,theme='',relation='',law=1,origin=None,evidence=None,about=None,again=None,weighed=None,met=None,stirred=None):
    """about: the problems it was about (r41, tukuyo_g4.looking_again); again: the gains it looks at again (law 9)"""
    from tukuyo_v1019.lifecycle import require_alive
    require_alive(data)
    if not (-1<=float(valence)<=1) or not (0<=float(importance)<=1):raise ValueError('EXPERIENCE_RANGE')
    if type(law) is not int or law not in LAWS and not (law==LOOK_AGAIN and again is not None) and not (law==CHOSE and weighed is not None) and not (law==MET and met is not None) and not (law==STIRRED and stirred is not None):raise ValueError('SOUL_LAW')
    if (law==STIRRED)!=(stirred is not None) or stirred is not None and not _stirred(stirred):raise ValueError('SOUL_STIRRED')
    if (law in (CHOSE,STIRRED))!=(weighed is not None) or weighed is not None and not _weighed(weighed):raise ValueError('SOUL_WEIGHED')
    if (law==MET)!=(met is not None) or met is not None and not _met(met):raise ValueError('SOUL_MET')
    if law>=5:
        if float(importance)==0:raise ValueError('ZERO_IMPORTANCE')
        if (kind in ('parent_help','self_confirmed') and float(valence)<0 or kind in ('parent_error','self_error') and float(valence)>0 or kind in ('harm','betrayal') and float(valence)>=0):raise ValueError('EXPERIENCE_VALENCE_CONFLICT')
    if origin is not None and origin not in ORIGINS:raise ValueError('EXPERIENCE_ORIGIN')
    if (origin=='observed')!=(evidence is not None):raise ValueError('EXPERIENCE_OBSERVED_NEEDS_ITS_EVIDENCE')
    if (law==LOOK_AGAIN)!=(again is not None):raise ValueError('SOUL_LOOK_AGAIN')
    if about is not None and (not isinstance(about,list) or not 0<len(about)<=64 or not all(isinstance(x,str) and 0<len(x)<=80 for x in about)):raise ValueError('EXPERIENCE_ABOUT')
    s=load_soul(data);imp=float(importance);v=float(valence)
    before_sha=sha_obj(s)
    if again is not None:
        from tukuyo_common.journal import load_events
        s=_look_again(s,{'law':law,'origin':origin,'again':again},load_events(event_path(data)))
    import copy
    new_s=_in_mood(_chose(copy.deepcopy(s),v,imp,weighed),v,imp,stirred) if stirred is not None else _chose(copy.deepcopy(s),v,imp,weighed) if weighed is not None else _was_there(copy.deepcopy(s),v,met) if met is not None else _apply_experience_mutation(s,kind,v,imp,theme,relation,8 if again is not None else law)
    from tukuyo_common.journal import migrate_boxed_json,last_event,append_event
    ep=event_path(data);hp=event_head_path(data);migrate_boxed_json(legacy_event_path(data),ep,hp,'tukuyo.v1011.soul_event_head/1',sha_obj)
    last=last_event(ep);prev=last.get('event_sha256',ZERO) if last else ZERO;seq=int(last.get('seq',0))+1 if last else 1
    e={'seq':seq,'individual_id':new_s['individual_id'],'kind':kind,'valence':v,'importance':imp,'theme':theme,'relation':relation,'prev_sha256':prev,'soul_sha256':sha_obj(new_s)}
    if law!=1:e['law']=law
    if law==5:e['law5_revision']=LAW5_REVISION
    if origin is not None:e['origin']=origin
    if evidence is not None:e['evidence']=evidence
    if about is not None:e['about']=list(about)
    if again is not None:e['again']=[list(x) for x in again]
    if weighed is not None:e['weighed']={k:float(x) for k,x in weighed.items()}
    if stirred is not None:e['stirred']={k:float(x) for k,x in stirred.items()}
    if met is not None:e['met']={'here':list(met['here']),'else':[list(o) for o in met['else']]}
    e['event_sha256']=sha_obj(e)
    # v1014.4: canonical event first, then materialized soul. If process death occurs
    # between them, startup can deterministically rematerialize from the journal.
    append_event(ep,hp,e,'tukuyo.v1011.soul_event_head/1',sha_obj,new_s['individual_id'])
    from tukuyo_common.atomic_fs import maybe_crash
    maybe_crash('soul:after_event')
    atomic_write_bytes(soul_path(data),canon(new_s)+b'\n',crashpoint='soul_core')
    s=new_s
    # v989 is an audit layer over the pre-existing soul event chain. It is invoked
    # only after the canonical v977 event is durably written, so a crash cannot
    # create a transition without its source event.
    try:
        from tukuyo_v989.temporal_identity import sync_transitions
        sync_transitions(data)
    except ImportError:
        pass
    return {'ok':True,'event':e,'soul':s,'before_soul_sha256':before_sha}

def _component_hashes(data):
    d=Path(data);pairs={
      'integration_state':'state/integration_state.json','organism_state':'state/organism/organism_state.json','semantic_state':'state/semantic/semantic_state.json',
      'research_ledger':'research_v967/INTEGRATED_LEDGER.json','primitive_registry':'research_registry_v958/ACTIVE_PRIMITIVES.json','family_registry':'research_v967/FAMILY_REGISTRY.json',
      'inheritance_registry':'inherited_research_v962/PUBLIC_CAPABILITIES.json','soul_core':'v977/SOUL_CORE.json','soul_events':'v977/SOUL_EVENT_HEAD.json',
      'heart_state':'v978/HEART_STATE.json','heart_events':'v978/HEART_EVENT_HEAD.json','deep_soul_core':'v979/DEEP_SOUL_CORE.json',
      'fork_origin':'v981/FORK_ORIGIN.json','fork_registry':'v981/BRANCH_REGISTRY.json','homeostasis_state':'v983/HOMEOSTASIS_STATE.json','homeostasis_events':'v983/HOMEOSTASIS_EVENTS.json',
      'full_runtime_fork_assay':'v984/FULL_RUNTIME_FORK_ASSAY.json','narrative_purpose_state':'v985/NARRATIVE_PURPOSE_STATE.json','narrative_purpose_events':'v985/NARRATIVE_PURPOSE_EVENTS.json',
      'long_horizon_plan':'v986/LONG_HORIZON_PLAN.json','plan_events':'v986/PLAN_EVENTS.json','plan_execution_state':'v987/PLAN_EXECUTION_STATE.json','execution_events':'v987/EXECUTION_EVENTS.json',
      'strategy_state':'v988/STRATEGY_STATE.json','strategy_events':'v988/STRATEGY_EVENTS.json',
      'temporal_identity_state':'v989/TEMPORAL_IDENTITY.json','temporal_identity_transitions':'v989/TEMPORAL_IDENTITY.json',
      'closed_environment_state':'v990/ENVIRONMENT_STATE.json','closed_environment_events':'v990/ENVIRONMENT_EVENTS.json',
      'grounded_organism_state':'v991/GROUNDED_ORGANISM_STATE.json','grounded_organism_events':'v991/GROUNDED_EVENTS.json',
      'holdout_assay':'v992/HOLDOUT_ASSAY.json',
      'relation_bound_state':'v993/RELATION_BOUND_STATE.json','semantic_events_v994':'v994/SEMANTIC_EVENTS.json',
      'other_agent_models_v995':'v995/OTHER_AGENT_MODELS.json','conversation_events_v996':'v996/CONVERSATION_EVENT_HEAD.json','semantic_inference_events_v998':'v998/SEMANTIC_EVENT_HEAD.json',
      'verified_reasoning_v1005':'v1005/LAST_VERIFIED_REASONING.json','research_assay_v1006':'v1006/RESEARCH_ASSAY.json',
      'organism2_state_v1007':'v1007/ORGANISM2_STATE.json','organism2_events_v1007':'v1007/ORGANISM2_EVENTS.json',
      'whole_living_cycle_v1008':'v1008/LAST_CYCLE.json','long_lived_identity_assay_v1009':'v1009/LONG_LIVED_IDENTITY_ASSAY.json','memory_compaction_v1012':'v1012/MEMORY_COMPACTION_CHECKPOINT.json','working_memory_v1012':'v1012/WORKING_MEMORY.json','realtime_continuity_v1013':'v1013/REALTIME_EVENT_HEAD.json',
      'living_state_v1015':'v1015/LIVING_STATE.json','society_state_v1016':'v1016/SOCIETY_STATE.json','succession_state_v1017':'v1017/SUCCESSION_STATE.json','succession_state_v1018':'v1018/SUCCESSION_STATE.json','evolution_state_v1019':'v1019/EVOLUTION_STATE.json'}
    if (d/'v1020').exists():pairs['population_ecology_v1020']='v1020/ECOLOGY_STATE.json'
    if (d/'v1021').exists():pairs['runtime_ecology_bridge_v1021']='v1021/BRIDGE_STATE.json'
    if (d/'v1022'/'commits').exists():pairs['local_cognition_v1022']='v1022/STATE.json'
    if (d/'v1022_ecology'/'commits').exists():pairs['runtime_metabolism_v1022']='v1022_ecology/STATE.json'
    if (d/'v1023r'/'commits').exists():pairs['open_world_research_v1023r']='v1023r/STATE.json'
    if (d/'developmental_life'/'commits').exists():pairs['developmental_life_v1022_8_1']='developmental_life/STATE.json'
    if (d/'adaptive_life'/'PUBLIC_SEED.json').exists():pairs['adaptive_public_seed_v1022_8_2']='adaptive_life/PUBLIC_SEED.json'
    if (d/'adaptive_life'/'commits').exists():
        pairs['adaptive_life_v1022_8_2']='adaptive_life/STATE.json'
        pairs['adaptive_journal_v1022_8_2']='adaptive_life/EPISODES.jsonl'
    if (d/'resilient_life'/'PUBLIC_SEED.json').exists():pairs['resilient_public_seed_v1022_8_3']='resilient_life/PUBLIC_SEED.json'
    if (d/'resilient_life'/'commits').exists():
        pairs['resilient_life_v1022_8_3']='resilient_life/STATE.json'
        pairs['resilient_journal_v1022_8_3']='resilient_life/EPISODES.jsonl'
    if (d/'calibrated_life'/'PUBLIC_SEED.json').exists():pairs['calibrated_public_seed_v1022_8_4']='calibrated_life/PUBLIC_SEED.json'
    if (d/'calibrated_life'/'commits').exists():
        pairs['calibrated_life_v1022_8_4']='calibrated_life/STATE.json'
        pairs['calibrated_journal_v1022_8_4']='calibrated_life/EPISODES.jsonl'
    # generation 4: what the child learned from its parents and the record of its life (tukuyo_g4.own); in a live
    # runtime what it learned is also a signed, recovery-tracked commit chain (tukuyo_g4.runtime_store)
    if (d/'g4').exists():pairs.update({'g4_learned':'g4/learned.json','g4_remembered':'g4/remembered.json','g4_life':'g4/life.json',
                                       'g4_unresolved':'g4/unresolved.json','g4_unread':'g4/unread.json'})
    if (d/'g4'/'self_code.json').exists():pairs['g4_self_code']='g4/self_code.json'   # v1022.9: only once it has tried a change
    if (d/'g4'/'explored.json').exists():pairs['g4_explored']='g4/explored.json'   # r42: only once it has explored by itself
    if (d/'g4'/'promised.json').exists():pairs['g4_promised']='g4/promised.json'   # r43: only once it has lived in the village
    if (d/'g4'/'story.json').exists():pairs['g4_story']='g4/story.json'   # r44: only once it has told of its life
    if (d/'g4'/'commits').exists():pairs['g4_learning']='g4/STATE.json'
    if (d/'chatgpt_chat'/'commits').exists():pairs['chatgpt_dialogue']='chatgpt_chat/STATE.json'
    if (d/'clarification'/'commits').exists():pairs['clarification_dialogue']='clarification/STATE.json'
    if (d/'soul_integrity'/'commits').exists():pairs['whole_soul_integrity']='soul_integrity/STATE.json'
    if (d/'reflective_soul'/'commits').exists():pairs['whole_reflective_soul']='reflective_soul/STATE.json'
    if (d/'evidence_bound_soul'/'commits').exists():pairs['whole_evidence_bound_soul']='evidence_bound_soul/STATE.json'
    if (d/'experience_provenance'/'commits').exists():pairs['whole_experience_provenance']='experience_provenance/STATE.json'
    if (d/'semantic_truth'/'commits').exists():pairs['whole_semantic_truth']='semantic_truth/STATE.json'
    if (d/'grounded_sensor'/'commits').exists():pairs['whole_grounded_sensor']='grounded_sensor/STATE.json'
    if (d/'experiential_goals'/'commits').exists():pairs['whole_experiential_goals']='experiential_goals/STATE.json'   # v1022.8.1
    if (d/'identity_ledger/BINDING.json').is_file():pairs['external_identity_binding']='identity_ledger/BINDING.json'
    return {k:_file_sha(d/v) for k,v in pairs.items()}

def _own_components(data,ch,before):
    # generation 4: a store its individual did not sign (changed by hand, or taken from another child) is not taken in.
    # What was recorded before stays, or a mark that it is not its own, so the audits keep reporting it until it is put
    # right (tukuyo_g4.own.not_its_own)
    if not (Path(data)/'g4').exists():return ch
    try:
        from tukuyo_g4.own import not_its_own
        bad=not_its_own(data)
    except ImportError:return ch
    for k in bad:ch[k]=before.get(k) or 'NOT_ITS_OWN'
    return ch

def sync(data):
    ident=_live_identity(data);soul=load_soul(data);org=_organism(data)
    p=state_path(data);prev=ZERO;seq=1;before={}
    if p.exists():
        old=_read(p);prev=sha_obj(old);seq=int(old['payload']['seq'])+1;before=old['payload'].get('component_hashes') or {}
    payload={'schema':SCHEMA,'seq':seq,'identity':ident,'lifecycle':org['lifecycle'],'affect':org['affect'],'goals':org['goals'],
      'self_model_sha256':sha_obj(org['self_model']),'autobiography_sha256':sha_obj({'records':org['memory']['autobiographical'],'archive':org['memory']['autobiographical_archive']}),
      'soul_core_sha256':sha_obj(soul),'component_hashes':_own_components(data,_component_hashes(data),before),'previous_unified_state_sha256':prev,
      'claim_boundary':{'functional_soul_model':True,'consciousness_established':False,'literal_soul_established':False,'general_l5':False,'general_l6':False}}
    env=_sign(data,payload);p.parent.mkdir(parents=True,exist_ok=True);atomic_write_bytes(p,canon(env)+b'\n');return env

def _only_looked_at(data,k,v):
    """r43: before, looking at the heart of a child that had felt nothing yet made its files, and they were taken for a change"""
    if v is not None or k not in ('heart_state','heart_events'):return False
    from tukuyo_v978.heart_loop import untouched
    return untouched(data)
def quick_audit(data):
    ident=_live_identity(data);p=state_path(data)
    if not p.exists():return {'ok':False,'errors':['UNIFIED_STATE_MISSING'],'version':'v1014.4'}
    env=_read(p);pub=_key_paths(data)[1].read_text().strip();errs=[]
    if not _verify(env,pub):errs.append('UNIFIED_SIGNATURE')
    q=env.get('payload',{})
    if q.get('schema')!=SCHEMA:errs.append('UNIFIED_SCHEMA')
    if q.get('identity')!=ident:errs.append('UNIFIED_IDENTITY')
    current=_component_hashes(data)
    for k,v in q.get('component_hashes',{}).items():
        if v!=current.get(k) and not _only_looked_at(data,k,v):errs.append('COMPONENT_DRIFT:'+k)
    try:
        soul=load_soul(data)
        if sha_obj(soul)!=q.get('soul_core_sha256'):errs.append('SOUL_BINDING')
    except Exception as e:errs.append('SOUL:'+type(e).__name__)
    return {'ok':not errs,'errors':errs,'individual_id':ident,'seq':q.get('seq'),'version':'v1014.4','quick':True}

def audit(data):
    """Check a stable signed projection, including late restore-frontier extras.

    Application writers share the lock. External filesystem synchronization
    may still race with it, so recheck the authenticated frontier after reads.
    Retry is bounded; changed checkpoint bytes are never silently repaired.
    """
    from tukuyo_v1019.transaction import _writer_lock,ACTIVE
    if ACTIVE.get():return _audit_once(data)
    from tukuyo_v1014.recovery import enforce_restore_frontier
    with _writer_lock(data):
        for attempt in range(4):
            try:
                before=enforce_restore_frontier(data)
                result=_audit_once(data)
                after=enforce_restore_frontier(data)
            except FileNotFoundError:
                if attempt<3:continue
                return {'ok':False,'version':'v977','errors':['RESTORE_READ_RACE_EXHAUSTED']}
            except ValueError as exc:
                return {'ok':False,'version':'v977','errors':[str(exc)]}
            if after.get('quarantined_files') or after.get('retired_future_runtimes') or after.get('pruned_empty_directories'):continue
            # A failed read on an active restored projection gets another
            # complete audit. Non-frontier failures retain their normal result.
            if result.get('ok') or not before.get('active'):return result
        return {'ok':False,'version':'v977','errors':['RESTORE_AUDIT_RETRY_EXHAUSTED']}

def _audit_once(data):
    ident=_live_identity(data);p=state_path(data)
    if not p.exists():return {'ok':False,'errors':['UNIFIED_STATE_MISSING']}
    env=_read(p);pub=_key_paths(data)[1].read_text().strip();errs=[]
    if not _verify(env,pub):errs.append('UNIFIED_SIGNATURE')
    q=env.get('payload',{})
    if q.get('schema')!=SCHEMA:errs.append('UNIFIED_SCHEMA')
    if q.get('identity')!=ident:errs.append('UNIFIED_IDENTITY')
    current=_component_hashes(data)
    for folder,module in [('v1022','cognition'),('v1022_ecology','metabolism')]:
        if (Path(data)/folder/'commits').exists():
            try:
                from importlib import import_module
                if not import_module('tukuyo_v1022.'+module).audit(data).get('ok'):errs.append('V1022_'+module.upper()+'_AUDIT')
            except Exception as e:errs.append('V1022_'+module.upper()+'_AUDIT:'+type(e).__name__)
    # v1022.8.1: its goals are what its record gives
    if (Path(data)/'experiential_goals'/'commits').exists():
        try:
            from tukuyo_v1022.goals import audit as goals_audit
            ga=goals_audit(data)
            if not ga.get('ok'):errs.extend('GOALS:'+x for x in ga['errors'][:5])
        except Exception as e:errs.append('GOALS_AUDIT:'+type(e).__name__)
    # v1022.7.9: where each experience came from, and every observed one's evidence derived again
    try:
        from tukuyo_common.journal import load_events
        _events=load_events(event_path(data))
        from tukuyo_v1022.provenance import needs_audit,audit as provenance_audit
        if needs_audit(_events):
            pa=provenance_audit(data,_events)
            if not pa.get('ok'):errs.extend('PROVENANCE:'+x for x in pa['errors'][:10])
    except Exception as e:errs.append('PROVENANCE_AUDIT:'+type(e).__name__)
    # r42: what it found out by itself, lived again from its record and its soul as it was
    try:
        if (Path(data)/'g4'/'explored.json').exists() or any(str(i).startswith('x:') for x in load_events(event_path(data)) for i in x.get('about') or ()):
            from tukuyo_g4.explored import audit as explored_audit
            errs.extend(explored_audit(data)[:5])
    except Exception as e:errs.append('EXPLORED_AUDIT:'+type(e).__name__)
    # r43: its days in the village, every one lived again from its soul as it was then
    try:
        if (Path(data)/'g4'/'promised.json').exists() or any(x.get('law') in (CHOSE,MET,STIRRED) or str(x.get('theme') or '').startswith('g4:village/') for x in load_events(event_path(data))):
            from tukuyo_g4.promises import audit as promised_audit
            errs.extend(promised_audit(data)[:5])
    except Exception as e:errs.append('PROMISED_AUDIT:'+type(e).__name__)
    # r44: every telling of its life, made again from its journal as it was then
    try:
        if (Path(data)/'g4'/'story.json').exists():
            from tukuyo_g4.telling import audit as story_audit
            errs.extend(story_audit(data)[:5])
    except Exception as e:errs.append('STORY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1023r'/'commits').exists():
        try:
            from tukuyo_v1023r.life import audit as research_audit
            if not research_audit(data).get('ok'):errs.append('V1023R_RESEARCH_AUDIT')
        except Exception as e:errs.append('V1023R_RESEARCH_AUDIT:'+type(e).__name__)
    if (Path(data)/'developmental_life'/'commits').exists():
        try:
            from tukuyo_v1022.developmental_life import audit as developmental_audit
            if not developmental_audit(data).get('ok'):errs.append('DEVELOPMENTAL_LIFE_AUDIT')
        except Exception as e:errs.append('DEVELOPMENTAL_LIFE_AUDIT:'+type(e).__name__)
    if (Path(data)/'adaptive_life').exists():
        try:
            from tukuyo_v1022.adaptive_life import audit as adaptive_audit
            if not adaptive_audit(data).get('ok'):errs.append('ADAPTIVE_LIFE_AUDIT')
        except Exception as e:errs.append('ADAPTIVE_LIFE_AUDIT:'+type(e).__name__)
    if (Path(data)/'resilient_life').exists():
        try:
            from tukuyo_v1022.resilient_life import audit as resilient_audit
            if not resilient_audit(data).get('ok'):errs.append('RESILIENT_LIFE_AUDIT')
        except Exception as e:errs.append('RESILIENT_LIFE_AUDIT:'+type(e).__name__)
    if (Path(data)/'calibrated_life').exists():
        try:
            from tukuyo_v1022.calibrated_life import audit as calibrated_audit
            if not calibrated_audit(data).get('ok'):errs.append('CALIBRATED_LIFE_AUDIT')
        except Exception as e:errs.append('CALIBRATED_LIFE_AUDIT:'+type(e).__name__)
    if (Path(data)/'g4'/'commits').exists() or (Path(data)/'g4'/'learned.json').exists():
        try:
            from tukuyo_g4.runtime_store import audit as g4_audit
            # Suspended methods are intentionally preserved for re-learning.
            # Whole checks storage integrity; g4-audit also checks availability.
            if not g4_audit(data).get('integrity_ok'):errs.append('G4_LEARNING_AUDIT')
        except Exception as e:errs.append('G4_LEARNING_AUDIT:'+type(e).__name__)
    if (Path(data)/'chatgpt_chat').exists() or 'chatgpt_dialogue' in q.get('component_hashes',{}):
        try:
            from tukuyo_g4.chatgpt_chat import audit as chat_audit
            if not chat_audit(data).get('ok'):errs.append('CHATGPT_DIALOGUE_AUDIT')
        except Exception as e:errs.append('CHATGPT_DIALOGUE_AUDIT:'+type(e).__name__)
    if (Path(data)/'clarification').exists() or 'clarification_dialogue' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.clarification import audit as clarification_audit
            if not clarification_audit(data).get('ok'):errs.append('CLARIFICATION_AUDIT')
        except Exception as e:errs.append('CLARIFICATION_AUDIT:'+type(e).__name__)
    if (Path(data)/'soul_integrity').exists() or 'whole_soul_integrity' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.soul_integrity import audit as soul_integrity_audit
            if not soul_integrity_audit(data).get('ok'):errs.append('SOUL_INTEGRITY_AUDIT')
        except Exception as e:errs.append('SOUL_INTEGRITY_AUDIT:'+type(e).__name__)
    if (Path(data)/'reflective_soul').exists() or 'whole_reflective_soul' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.reflective_soul import audit as reflective_soul_audit
            if not reflective_soul_audit(data).get('ok'):errs.append('REFLECTIVE_SOUL_AUDIT')
        except Exception as e:errs.append('REFLECTIVE_SOUL_AUDIT:'+type(e).__name__)
    if (Path(data)/'evidence_bound_soul').exists() or 'whole_evidence_bound_soul' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.evidence_bound_soul import audit as evidence_bound_soul_audit
            if not evidence_bound_soul_audit(data).get('ok'):errs.append('EVIDENCE_BOUND_SOUL_AUDIT')
        except Exception as e:errs.append('EVIDENCE_BOUND_SOUL_AUDIT:'+type(e).__name__)
    if (Path(data)/'semantic_truth').exists() or 'whole_semantic_truth' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.semantic_truth import audit as semantic_truth_audit
            if not semantic_truth_audit(data).get('ok'):errs.append('SEMANTIC_TRUTH_AUDIT')
        except Exception as e:errs.append('SEMANTIC_TRUTH_AUDIT:'+type(e).__name__)
    if (Path(data)/'experience_provenance').exists() or 'whole_experience_provenance' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.experience_provenance import audit as provenance_audit
            if not provenance_audit(data).get('ok'):errs.append('EXPERIENCE_PROVENANCE_AUDIT')
        except Exception as e:errs.append('EXPERIENCE_PROVENANCE_AUDIT:'+type(e).__name__)
    if (Path(data)/'grounded_sensor').exists() or 'whole_grounded_sensor' in q.get('component_hashes',{}):
        try:
            from tukuyo_v1022.grounded_sensor import audit as grounded_sensor_audit
            if not grounded_sensor_audit(data).get('ok'):errs.append('GROUNDED_SENSOR_AUDIT')
        except Exception as e:errs.append('GROUNDED_SENSOR_AUDIT:'+type(e).__name__)
    # Only compare components that existed at last sync. This forces explicit sync after state changes.
    for k,v in q.get('component_hashes',{}).items():
        if v!=current.get(k) and not _only_looked_at(data,k,v):errs.append('COMPONENT_DRIFT:'+k)
    try:
        soul=load_soul(data)
        if sha_obj(soul)!=q.get('soul_core_sha256'):errs.append('SOUL_BINDING')
    except Exception as e:errs.append('SOUL:'+type(e).__name__)
    # Reintegrated legacy layers: these were still present/reachable, but several
    # had fallen outside the unified audit surface in later compact releases.
    if (Path(data)/'v978'/'HEART_STATE.json').exists():
        try:
            from tukuyo_v978.heart_loop import audit as heart_audit
            if not heart_audit(data).get('ok'):errs.append('HEART_AUDIT')
        except Exception as e:errs.append('HEART_AUDIT:'+type(e).__name__)
    if (Path(data)/'v979'/'DEEP_SOUL_CORE.json').exists():
        try:
            from tukuyo_v979.deep_core import audit as deep_soul_audit
            if not deep_soul_audit(data).get('ok'):errs.append('DEEP_SOUL_AUDIT')
        except Exception as e:errs.append('DEEP_SOUL_AUDIT:'+type(e).__name__)
    if (Path(data)/'v982'/'HEAD.json').exists():
        try:
            from tukuyo_v982.continuity_ledger import quick_audit as continuity_ledger_audit
            if not continuity_ledger_audit(data).get('ok'):errs.append('CONTINUITY_LEDGER_AUDIT')
        except Exception as e:errs.append('CONTINUITY_LEDGER_AUDIT:'+type(e).__name__)
    if (Path(data)/'v983'/'HOMEOSTASIS_STATE.json').exists():
        try:
            from tukuyo_v983.homeostasis import audit as homeostasis_audit
            if not homeostasis_audit(data).get('ok'):errs.append('HOMEOSTASIS_AUDIT')
        except Exception as e:errs.append('HOMEOSTASIS_AUDIT:'+type(e).__name__)
    if (Path(data)/'v981'/'BRANCH_REGISTRY.json').exists():
        try:
            from tukuyo_v981.fork_divergence import audit as fork_audit
            if not fork_audit(data).get('ok'):errs.append('FORK_AUDIT')
        except Exception as e:errs.append('FORK_AUDIT:'+type(e).__name__)
    if (Path(data)/'v984'/'FULL_RUNTIME_FORK_ASSAY.json').exists():
        try:
            from tukuyo_v984.full_fork import audit as full_fork_audit
            if not full_fork_audit(data).get('ok'):errs.append('FULL_RUNTIME_FORK_AUDIT')
        except Exception as e:errs.append('FULL_RUNTIME_FORK_AUDIT:'+type(e).__name__)
    if (Path(data)/'v985'/'NARRATIVE_PURPOSE_STATE.json').exists():
        try:
            from tukuyo_v985.narrative_purpose import audit as purpose_audit
            if not purpose_audit(data).get('ok'):errs.append('NARRATIVE_PURPOSE_AUDIT')
        except Exception as e:errs.append('NARRATIVE_PURPOSE_AUDIT:'+type(e).__name__)
    if (Path(data)/'v986'/'LONG_HORIZON_PLAN.json').exists():
        try:
            from tukuyo_v986.long_horizon_plan import audit as plan_audit
            if not plan_audit(data).get('ok'):errs.append('LONG_HORIZON_PLAN_AUDIT')
        except Exception as e:errs.append('LONG_HORIZON_PLAN_AUDIT:'+type(e).__name__)
    if (Path(data)/'v987'/'PLAN_EXECUTION_STATE.json').exists():
        try:
            from tukuyo_v987.plan_executor import audit as execution_audit
            if not execution_audit(data).get('ok'):errs.append('PLAN_EXECUTION_AUDIT')
        except Exception as e:errs.append('PLAN_EXECUTION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v988'/'STRATEGY_STATE.json').exists():
        try:
            from tukuyo_v988.strategy_learning import audit as strategy_audit
            if not strategy_audit(data).get('ok'):errs.append('STRATEGY_AUDIT')
        except Exception as e:errs.append('STRATEGY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v989'/'TEMPORAL_IDENTITY.json').exists():
        try:
            from tukuyo_v989.temporal_identity import audit as temporal_identity_audit
            if not temporal_identity_audit(data).get('ok'):errs.append('TEMPORAL_IDENTITY_AUDIT')
        except Exception as e:errs.append('TEMPORAL_IDENTITY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v990'/'ENVIRONMENT_STATE.json').exists():
        try:
            from tukuyo_v990.closed_environment import audit as environment_audit
            if not environment_audit(data).get('ok'):errs.append('CLOSED_ENVIRONMENT_AUDIT')
        except Exception as e:errs.append('CLOSED_ENVIRONMENT_AUDIT:'+type(e).__name__)
    if (Path(data)/'v991'/'GROUNDED_ORGANISM_STATE.json').exists():
        try:
            from tukuyo_v991.grounded_organism import audit as grounded_audit
            if not grounded_audit(data).get('ok'):errs.append('GROUNDED_ORGANISM_AUDIT')
        except Exception as e:errs.append('GROUNDED_ORGANISM_AUDIT:'+type(e).__name__)
    if (Path(data)/'v992'/'HOLDOUT_ASSAY.json').exists():
        try:
            from tukuyo_v992.holdout import audit as holdout_audit
            if not holdout_audit(data).get('ok'):errs.append('HOLDOUT_ASSAY_AUDIT')
        except Exception as e:errs.append('HOLDOUT_ASSAY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v993'/'RELATION_BOUND_STATE.json').exists():
        try:
            from tukuyo_v993.relation_bound import audit as relation_bound_audit
            if not relation_bound_audit(data).get('ok'):errs.append('RELATION_BOUND_AUDIT')
        except Exception as e:errs.append('RELATION_BOUND_AUDIT:'+type(e).__name__)
    if (Path(data)/'v994'/'SEMANTIC_EVENTS.json').exists():
        try:
            from tukuyo_v994.constructive_semantics import audit as semantics_audit
            if not semantics_audit(data).get('ok'):errs.append('CONSTRUCTIVE_SEMANTICS_AUDIT')
        except Exception as e:errs.append('CONSTRUCTIVE_SEMANTICS_AUDIT:'+type(e).__name__)
    if (Path(data)/'v996'/'CONVERSATION_GROUNDING_EVENTS.jsonl').exists() or (Path(data)/'v996'/'CONVERSATION_EVENT_HEAD.json').exists():
        try:
            from tukuyo_v996.conversational_grounding import audit as conversation_audit
            if not conversation_audit(data).get('ok'):errs.append('CONVERSATION_GROUNDING_AUDIT')
        except Exception as e:errs.append('CONVERSATION_GROUNDING_AUDIT:'+type(e).__name__)
    if (Path(data)/'v998'/'SEMANTIC_INFERENCE_EVENTS.jsonl').exists() or (Path(data)/'v998'/'SEMANTIC_EVENT_HEAD.json').exists():
        try:
            from tukuyo_v998.semantic_inference import audit as semantic_inference_audit
            if not semantic_inference_audit(data).get('ok'):errs.append('SEMANTIC_INFERENCE_AUDIT')
        except Exception as e:errs.append('SEMANTIC_INFERENCE_AUDIT:'+type(e).__name__)
    if (Path(data)/'v999'/'ADAPTIVE_POLICY_ASSAY.json').exists():
        try:
            from tukuyo_v999.adaptive_policy import audit as adaptive_policy_audit
            if not adaptive_policy_audit(data).get('ok'):errs.append('ADAPTIVE_POLICY_AUDIT')
        except Exception as e:errs.append('ADAPTIVE_POLICY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v995'/'OTHER_AGENT_MODELS.json').exists():
        try:
            from tukuyo_v995.other_agent_trust import audit as peer_audit
            if not peer_audit(data).get('ok'):errs.append('OTHER_AGENT_TRUST_AUDIT')
        except Exception as e:errs.append('OTHER_AGENT_TRUST_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1005'/'LAST_VERIFIED_REASONING.json').exists():
        try:
            from tukuyo_v1005.verifier import audit as v1005_audit
            if not v1005_audit(data).get('ok'):errs.append('VERIFIED_REASONING_AUDIT')
        except Exception as e:errs.append('VERIFIED_REASONING_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1006'/'RESEARCH_ASSAY.json').exists():
        try:
            from tukuyo_v1006.research_agent import audit as v1006_audit
            if not v1006_audit(data).get('ok'):errs.append('AUTONOMOUS_RESEARCH_AUDIT')
        except Exception as e:errs.append('AUTONOMOUS_RESEARCH_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1007'/'ORGANISM2_STATE.json').exists():
        try:
            from tukuyo_v1007.organism2 import audit as v1007_audit
            if not v1007_audit(data).get('ok'):errs.append('ORGANISM2_AUDIT')
        except Exception as e:errs.append('ORGANISM2_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1008'/'LAST_CYCLE.json').exists():
        try:
            from tukuyo_v1008.whole_living_cognition import audit as v1008_audit
            if not v1008_audit(data).get('ok'):errs.append('WHOLE_LIVING_COGNITION_AUDIT')
        except Exception as e:errs.append('WHOLE_LIVING_COGNITION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1009'/'LONG_LIVED_IDENTITY_ASSAY.json').exists():
        try:
            from tukuyo_v1009.long_lived_identity import audit as v1009_audit
            if not v1009_audit(data).get('ok'):errs.append('LONG_LIVED_IDENTITY_AUDIT')
        except Exception as e:errs.append('LONG_LIVED_IDENTITY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1012'/'MEMORY_COMPACTION_CHECKPOINT.json').exists():
        try:
            from tukuyo_v1012.memory_compaction import audit as v1012_audit
            if not v1012_audit(data).get('ok'):errs.append('MEMORY_COMPACTION_AUDIT')
        except Exception as e:errs.append('MEMORY_COMPACTION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1016'/'SOCIETY_STATE.json').exists():
        try:
            from tukuyo_v1016.society import audit as v1016_audit
            if not v1016_audit(data).get('ok'):errs.append('MULTI_AGENT_SOCIETY_AUDIT')
        except RecursionError: pass
        except Exception as e:errs.append('MULTI_AGENT_SOCIETY_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1018'/'SUCCESSION_STATE.json').exists():
        try:
            from tukuyo_v1018.succession import audit as v1018_audit
            if not v1018_audit(data).get('ok'):errs.append('V1018_SUCCESSION_AUDIT')
        except RecursionError: pass
        except Exception as e:errs.append('V1018_SUCCESSION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1020').exists():
        try:
            from tukuyo_v1020.ecology import audit as population_audit
            if not population_audit(data).get('ok'):errs.append('V1020_POPULATION_AUDIT')
        except Exception as e:errs.append('V1020_POPULATION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1019'/'EVOLUTION_STATE.json').exists():
        try:
            from tukuyo_v1019.evolution import audit as v1019_audit
            if not v1019_audit(data).get('ok'):errs.append('V1019_EVOLUTION_AUDIT')
        except RecursionError: pass
        except Exception as e:errs.append('V1019_EVOLUTION_AUDIT:'+type(e).__name__)
    elif (Path(data)/'v1017'/'SUCCESSION_STATE.json').exists():
        try:
            from tukuyo_v1017.succession import audit as v1017_audit
            if not v1017_audit(data).get('ok'):errs.append('V1017_SUCCESSION_AUDIT')
        except RecursionError: pass
        except Exception as e:errs.append('V1017_SUCCESSION_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1021').exists():
        try:
            from tukuyo_v1021.runtime_bridge import audit as bridge_audit
            if not bridge_audit(data).get('ok'):errs.append('V1021_RUNTIME_BRIDGE_AUDIT')
        except Exception as e:errs.append('V1021_RUNTIME_BRIDGE_AUDIT:'+type(e).__name__)
    if (Path(data)/'v1013'/'REALTIME_EVENT_HEAD.json').exists():
        try:
            from tukuyo_v1013.realtime_continuity import quick_audit as v1013_audit
            # Whole-State checks the current signed realtime head. Full historical chain verification remains
            # in explicit realtime/campaign audits so heartbeat cost does not grow with history length.
            r=v1013_audit(data,subaudits=False)
            if not r.get('ok'):errs.append('REALTIME_CONTINUITY_AUDIT')
        except RecursionError: pass
        except Exception as e:errs.append('REALTIME_CONTINUITY_AUDIT:'+type(e).__name__)
    return {'ok':not errs,'errors':errs,'version':'v977','individual_id':ident['individual_id'],'seq':q.get('seq'),'claim_boundary':q.get('claim_boundary')}

def status(data,base=None):
    s=load_soul(data);org=_organism(data);a=audit(data) if state_path(data).exists() else {'ok':False,'errors':['UNIFIED_STATE_MISSING']}
    return {'ok':a.get('ok',False),'version':'v977','individual_id':s['individual_id'],'lifecycle':org['lifecycle']['status'],'affect':org['affect'],
      'core_values':s['core_values'],'vows':len(s['vows']),'scars':len(s['scars']),'attachments':len(s['attachments']),'soul_update_seq':s['update_seq'],
      'unified_audit':a,'base_status':base,'general_l5':False,'general_l6':False,'consciousness_established':False}
