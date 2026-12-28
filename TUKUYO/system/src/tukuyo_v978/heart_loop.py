from __future__ import annotations
import hashlib,json,time,math
from functools import wraps
from pathlib import Path
from tukuyo_v977.whole_state import load_soul,experience as soul_experience,sha_obj,canon,_live_identity

ZERO='0'*64
SCHEMA='tukuyo.v978.heart_state/1'
EVENT_SCHEMA='tukuyo.v978.heart_events/1'
# heart law 2 (r35; evidence_gen4/HEART_LAW2_R35_2026-12-24.md), for experiences of soul law HEART_LAW2_FROM and later: the
# heart feels what the soul took. Before, it knew only the names of experiences: a child whose soul had lost its trust in a
# teacher and kept a scar still felt trust 1 and threat 0. The events of before stay as they were felt.
HEART_LAW2_FROM=8
AT_FIRST={'valence':0.0,'arousal':0.15,'trust':0.5,'threat':0.0}

def _read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def _write(p,o):
    from tukuyo_common.atomic_fs import atomic_write_bytes
    atomic_write_bytes(p,canon(o)+b'\n')   # a process killed while writing must not leave half a heart
def root(data): return Path(data)/'v978'
def state_path(data): return root(data)/'HEART_STATE.json'
def events_path(data): return root(data)/'HEART_EVENTS.jsonl'
def legacy_events_path(data): return root(data)/'HEART_EVENTS.json'
def event_head_path(data): return root(data)/'HEART_EVENT_HEAD.json'

def _default(data):
    ident=_live_identity(data);s=load_soul(data)
    return {'schema':SCHEMA,'individual_id':ident['individual_id'],'seq':0,
      'emotion':dict(AT_FIRST),
      'meaning_weights':{},'episodic_meanings':[],
      'self_model':{'traits':{'curious':s['core_values']['curiosity'],'truth_oriented':s['core_values']['truthfulness'],'integrity_oriented':s['core_values']['integrity']},'last_update_reason':'INIT'},
      'value_bias':{},'active_goal':None,'last_action':None,'last_feedback':None,
      'soul_sha256':sha_obj(s),'claim_boundary':{'functional_heart_loop':True,'consciousness_established':False,'literal_emotion_established':False}}

def load(data):
    p=state_path(data);ident=_live_identity(data)
    if not p.exists():
        x=_default(data);_write(p,x);return x
    x=_read(p)
    if x.get('schema')!=SCHEMA or x.get('individual_id')!=ident['individual_id']: raise ValueError('HEART_IDENTITY_BINDING')
    return x

def _append(data,event):
    from tukuyo_common.journal import migrate_boxed_json,last_event,append_event
    p=events_path(data);hp=event_head_path(data);ident=_live_identity(data)['individual_id'];migrate_boxed_json(legacy_events_path(data),p,hp,'tukuyo.v1011.heart_event_head/1',sha_obj,'individual_id')
    last=last_event(p);prev=last.get('event_sha256',ZERO) if last else ZERO;seq=int(last.get('seq',0))+1 if last else 1
    e=dict(event);e['seq']=seq;e['prev_sha256']=prev;e['event_sha256']=sha_obj(e);append_event(p,hp,e,'tukuyo.v1011.heart_event_head/1',sha_obj,ident);return e

def _meaning(kind,valence,importance,theme,relation):
    if kind in ('betrayal','harm') and valence<0:return 'THREAT_TO_TRUST_OR_INTEGRITY'
    if kind in ('discovery','learning') and valence>=0:return 'KNOWLEDGE_GAIN'
    if kind=='vow':return 'SELF_COMMITMENT'
    if relation and valence>0:return 'RELATIONSHIP_SUPPORT'
    if relation and valence<0:return 'RELATIONSHIP_RISK'
    return 'SALIENT_EXPERIENCE' if importance>=0.5 else 'LOW_SALIENCE_EXPERIENCE'


def _decision_core_values(data,soul):
    """Merge bounded inherited v1017+ succession values into live decisions.

    Import lazily so older standalone roots keep working. The succession layer
    already combines inherited bias with this individual's own soul delta.
    """
    try:
        from tukuyo_v1018.succession import effective_values
        return effective_values(data,native=soul['core_values'])
    except Exception:
        return dict(soul['core_values'])

WANT=0.6            # how uneasy it makes to have nothing left
def took(kind,valence,importance,relation,soul):
    """what of this experience the heart feels under heart law 2, from the soul that has taken it in (soul: after it): how
    good and how heavy it was; the soul's trust in the one it was with; how uneasy it makes; how much unease a calm one takes away"""
    from tukuyo_v977.whole_state import trust_record
    v,imp=float(valence),float(importance);other=bool(relation) and not str(relation).startswith('self:')
    if kind in ('betrayal','harm'):return {'valence':v,'importance':imp,'hurt':True}                      # told so by name: as before
    born=[x for x in soul.get('scars') or [] if x.get('relation')==relation and x.get('scar_id') in {hashlib.sha256(f"betrayal:{relation}:{n}".encode()).hexdigest()[:16] for n in (soul.get('update_seq',0),soul.get('update_seq',0)-1)}]
    if born:v,imp=-float(born[0].get('strength',0)),1.0                                                     # the scar this experience left is what it feels
    t=trust_record(soul,relation) if other else None;odds=(soul.get('turned') or {}).get(relation)
    uneasy=1.0 if born else odds/(1+odds) if odds is not None else 1-t if kind=='parent_error' and other else WANT if kind=='in_need' else 0.0      # r47: what the body lacks makes the heart uneasy
    return {'valence':round(v,6),'importance':round(imp,6),'trust':None if t is None else round(t,6),'unease':round(uneasy,6),'ease':round(imp*0.12,6) if other and v>0 else 0.0 if kind=='parent_error' else 0.03}

def step(emotion,x):
    """heart law 2: the feeling after it, from the feeling before and what it took. Fast to rise, slow to fade"""
    a=0.15+0.35*x['importance'];e=dict(emotion)
    e['valence']=round(max(-1,min(1,e['valence']*(1-a)+x['valence']*a)),6);e['arousal']=round(max(0,min(1,e['arousal']*0.75+x['importance']*0.35)),6)
    if x.get('hurt'):
        e['trust']=round(max(0,e['trust']-x['importance']*abs(x['valence'])*0.25),6);e['threat']=round(min(1,e['threat']+x['importance']*abs(x['valence'])*0.35),6);return e
    if x['trust'] is not None:e['trust']=round(e['trust']+a*(x['trust']-e['trust']),6)
    e['threat']=round(e['threat']+a*(x['unease']-e['threat']) if x['unease']>e['threat'] else max(x['unease'],e['threat']-x['ease']),6)
    return e

def _derive_goal(soul,h,data=None):
    e=h['emotion'];v=_decision_core_values(data,soul) if data is not None else soul['core_values'];candidates={
      'PRESERVE_INTEGRITY':v['integrity']+e['threat']*0.65,
      'SEEK_KNOWLEDGE':v['curiosity']+max(0,e['valence'])*0.2,
      'MAINTAIN_RELATIONSHIPS':v['relationship']+e['trust']*0.35,
      'SELF_MAINTENANCE':v['survival']+e['threat']*0.35,
      'PRESERVE_TRUTH':v['truthfulness']+abs(e['valence'])*0.05,
    }
    goal=max(candidates,key=lambda k:(candidates[k],k))
    return {'goal':goal,'score':round(candidates[goal],6),'candidate_scores':{k:round(x,6) for k,x in candidates.items()}}

PENDING_SCHEMA='tukuyo.v978.pending_feeling/1'
def pending_path(data): return root(data)/'private'/'PENDING_FEELING.json'

def _serialized(fn):
    @wraps(fn)
    def wrapped(data,*args,**kwargs):
        from tukuyo_v1019.transaction import _writer_lock
        with _writer_lock(data):return fn(data,*args,**kwargs)
    return wrapped

@_serialized
def process_experience(data,kind,valence,importance,theme='',relation='',law=1,origin=None,evidence=None,about=None,again=None,weighed=None,met=None,stirred=None):
    from tukuyo_v1019.lifecycle import require_alive
    require_alive(data)
    valence=float(valence);importance=float(importance)
    if not -1<=valence<=1 or not 0<=importance<=1: raise ValueError('HEART_EXPERIENCE_RANGE')
    from tukuyo_common.atomic_fs import maybe_crash,atomic_write_json,durable_unlink
    from tukuyo_common.journal import last_event
    from tukuyo_v977.whole_state import event_path
    # Written ahead: if the process dies after the soul took the experience in and before the heart did, the next start
    # lets the heart take it in (recover_pending), so heart and soul do not drift apart until some later experience.
    if pending_path(data).exists():
        recover_pending(data)
        if pending_path(data).exists():raise ValueError('HEART_PENDING_UNRESOLVED')
    if law>=5 and importance==0:raise ValueError('ZERO_IMPORTANCE')
    last=last_event(event_path(data))
    atomic_write_json(pending_path(data),{'schema':PENDING_SCHEMA,'individual_id':_live_identity(data)['individual_id'],
        'soul_seq_before':int(last.get('seq',0)) if last else 0,'experience':[kind,valence,importance,theme,relation,law]})
    sr=soul_experience(data,kind,valence,importance,theme,relation,law,origin,evidence,about,again,weighed,met,stirred)
    maybe_crash('heart:after_soul')
    out=feel(data,kind,valence,importance,theme,relation,sr)
    durable_unlink(pending_path(data))
    return out

@_serialized
def recover_pending(data):
    """the next start after a process died inside process_experience: if the soul took the experience in and the heart
    did not, the heart takes it in now; if the soul never did, nothing happened and the note is dropped"""
    from tukuyo_common.atomic_fs import durable_unlink
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    p=pending_path(data)
    if not p.is_file():return None
    try:
        m=_read(p);kind,valence,importance,theme,relation,law=m['experience']
        if m.get('schema')!=PENDING_SCHEMA or m.get('individual_id')!=_live_identity(data)['individual_id']:raise ValueError('HEART_PENDING_NOT_ITS_OWN')
        after=[e for e in load_events(event_path(data)) if int(e.get('seq',0))>int(m.get('soul_seq_before',0))]
    except Exception as e:  # noqa: BLE001 - an unreadable note must never stop the individual from starting
        durable_unlink(p);return {'recovered':False,'reason':'HEART_PENDING_UNREADABLE:'+type(e).__name__}
    if not after:durable_unlink(p);return {'recovered':False,'reason':'SOUL_NEVER_TOOK_IT_IN'}
    e=after[0]
    if len(after)!=1 or e.get('kind')!=kind or e.get('theme')!=theme or e.get('relation')!=relation or e.get('law',1)!=law or e.get('valence')!=valence or e.get('importance')!=importance:
        return {'recovered':False,'reason':'HEART_PENDING_MISMATCH'}
    try:
        if state_path(data).is_file():
            h=load(data);events=load_events(events_path(data))
            if h['seq']!=len(events):
                mem=(h.get('episodic_meanings') or [{}])[-1]
                if not (h['seq']==len(events)+1 and mem.get('seq')==h['seq']
                        and h['soul_sha256']==e['soul_sha256']==sha_obj(load_soul(data))
                        and all(mem.get(k)==e.get(k) for k in ('kind','theme','relation','valence','importance'))
                        and not any(row.get('soul_event_sha256')==e['event_sha256'] for row in events)):
                    return {'recovered':False,'reason':'HEART_EVENT_COUNT'}
                _append(data,{'individual_id':h['individual_id'],'type':'EXPERIENCE_LOOP','kind':kind,'theme':theme,
                    'relation':relation,'meaning':mem['meaning'],'emotion':dict(h['emotion']),'active_goal':h['active_goal'],
                    'heart_sha256':sha_obj(h),'soul_event_sha256':e['event_sha256'],**({'heart_law':2,'took':mem['took']} if 'took' in mem else {}),**({'looked_again':_again(data,e)} if e.get('again') else {})})
                durable_unlink(p);return {'recovered':True,'action':'RESTORED_MISSING_HEART_EVENT'}
        if felt(data,e):durable_unlink(p);return {'recovered':False,'reason':'ALREADY_FELT'}
        feel(data,kind,valence,importance,theme,relation,{'soul':load_soul(data),'event':e})
    except Exception as x:  # noqa: BLE001 - a damaged heart is the audits' to report; it must not stop every start
        return {'recovered':False,'reason':'HEART_COULD_NOT_TAKE_IT_IN:'+type(x).__name__}
    durable_unlink(p);return {'recovered':True,'action':'HEART_TOOK_IN_THE_LAST_EXPERIENCE'}

def felt(data,soul_event):
    """has the heart taken in this soul event? (its state follows the soul it made, or a heart event names it)"""
    from tukuyo_common.journal import load_events
    if not state_path(data).exists():return False   # no heart yet: a new one would only seem to follow the soul
    h=load(data)
    # A matching materialized soul alone is not evidence of a durable heart event.
    return any(e.get('soul_event_sha256')==soul_event.get('event_sha256') for e in load_events(events_path(data))[-256:])

def _again(data,soul_event):
    """the seq of the heart's own events of the gains this soul event (law 9) looks at again"""
    from tukuyo_common.journal import load_events
    shas={x for _,x in soul_event.get('again') or []}
    return sorted(e['seq'] for e in load_events(events_path(data)) if e.get('type')=='EXPERIENCE_LOOP' and e.get('soul_event_sha256') in shas) if shas else []

def _look_again(data,h,soul_event):
    """r41: what it was glad of was not so: of the memory the gladness goes, and what it weighed; that it was glad then stays in the record"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    seqs=_again(data,soul_event);ns={n for n,_ in soul_event['again']}
    for e in load_events(event_path(data)):
        if e['seq'] not in ns:continue
        good=float(e['valence'])*float(e['importance']);meaning=_meaning(e['kind'],float(e['valence']),float(e['importance']),e['theme'],e['relation']);key=e['theme'] or meaning
        if key in h['meaning_weights']:h['meaning_weights'][key]=round(max(-3,min(3,h['meaning_weights'][key]-good)),6)
        if meaning=='KNOWLEDGE_GAIN' and 'curiosity' in h['value_bias']:h['value_bias']['curiosity']=round(max(0.0,h['value_bias']['curiosity']-good*0.04),6)
    for m in h['episodic_meanings']:
        if m['seq'] in seqs:m['took']={**(m.get('took') or {'importance':m['importance']}),'valence':0.0};m['again']=h['seq']
    return seqs

def _law1(em,alpha,kind,valence,importance,relation):
    """the feeling of an experience of a soul law before HEART_LAW2_FROM: from its name, how good and how heavy it was"""
    em['valence']=round(max(-1,min(1,em['valence']*(1-alpha)+valence*alpha)),6)
    em['arousal']=round(max(0,min(1,em['arousal']*0.75+importance*0.35)),6)
    if kind in ('betrayal','harm'): em['trust']=round(max(0,em['trust']-importance*abs(valence)*0.25),6);em['threat']=round(min(1,em['threat']+importance*abs(valence)*0.35),6)
    elif relation and valence>0: em['trust']=round(min(1,em['trust']+importance*valence*0.18),6);em['threat']=round(max(0,em['threat']-importance*0.12),6)
    else: em['threat']=round(max(0,em['threat']-0.03),6)

def feel(data,kind,valence,importance,theme,relation,sr):
    """the heart's part of an experience whose soul event is written (sr: the soul's result, {'soul','event'})"""
    valence=float(valence);importance=float(importance)
    soul=sr['soul'];h=load(data);h['seq']+=1
    meaning=_meaning(kind,valence,importance,theme,relation)
    em=h['emotion'];alpha=0.15+0.35*importance;x=took(kind,valence,importance,relation,soul) if int(sr['event'].get('law',1))>=HEART_LAW2_FROM else None
    if x:em=h['emotion']=step(em,x)
    else:_law1(em,alpha,kind,valence,importance,relation)
    key=theme or meaning;h['meaning_weights'][key]=round(max(-3,min(3,h['meaning_weights'].get(key,0.0)+valence*importance)),6)
    mem={'seq':h['seq'],'kind':kind,'theme':theme,'relation':relation,'meaning':meaning,'valence':valence,'importance':importance,**({'took':x} if x else {})}
    h['episodic_meanings']=(h['episodic_meanings']+[mem])[-128:];looked=_look_again(data,h,sr['event']) if sr['event'].get('again') else None
    # Slow value bias from meaning rather than direct event labels.
    if meaning=='KNOWLEDGE_GAIN':h['value_bias']['curiosity']=round(min(0.35,h['value_bias'].get('curiosity',0)+max(0,valence)*importance*0.04),6)
    if meaning=='THREAT_TO_TRUST_OR_INTEGRITY':h['value_bias']['integrity']=round(min(0.35,h['value_bias'].get('integrity',0)+importance*abs(valence)*0.05),6)
    h['self_model']={'traits':{'curious':round(min(1,soul['core_values']['curiosity']+h['value_bias'].get('curiosity',0)),6),'truth_oriented':soul['core_values']['truthfulness'],'integrity_oriented':round(min(1,soul['core_values']['integrity']+h['value_bias'].get('integrity',0)),6),'social_trust':em['trust']},'last_update_reason':meaning}
    h['active_goal']=_derive_goal(soul,h,data);h['soul_sha256']=sha_obj(soul)
    _write(state_path(data),h)
    ev=_append(data,{'individual_id':h['individual_id'],'type':'EXPERIENCE_LOOP','kind':kind,'theme':theme,'relation':relation,'meaning':meaning,'emotion':dict(em),'active_goal':h['active_goal'],'heart_sha256':sha_obj(h),'soul_event_sha256':sr['event']['event_sha256'],**({'heart_law':2,'took':x} if x else {}),**({'looked_again':looked} if looked is not None else {})})
    # Every canonical soul event advances the source journal observed by the
    # relation/peer caches, including non-social grounded experiences. Keep the
    # incremental heads current even when relation is empty.
    try:
        from tukuyo_v993.relation_bound import sync as relation_sync
        from tukuyo_v995.other_agent_trust import sync as peer_sync
        relation_sync(data);peer_sync(data)
    except ImportError:
        pass
    return {'ok':True,'version':'v978','meaning':meaning,'emotion':em,'self_model':h['self_model'],'active_goal':h['active_goal'],'event':ev}

def sync_soul_reference(data, source_event):
    """Link an explicit Soul-only event without reinterpreting its emotion.

    Soul CLI and Heart CLI have distinct meanings. Keep the existing emotion,
    value bias, goal and episodes while recording the new canonical reference.
    This is called only after a normal authorized Soul event, never to conceal
    an arbitrary edit or to rewrite earlier Heart events.
    """
    from tukuyo_v1019.lifecycle import require_alive
    from tukuyo_common.journal import last_event
    from tukuyo_v977.whole_state import event_path
    require_alive(data)
    soul=load_soul(data);latest=last_event(event_path(data))
    if (source_event!=latest or latest.get('individual_id')!=soul['individual_id']
            or latest.get('soul_sha256')!=sha_obj(soul)):
        raise ValueError('HEART_SOUL_REFERENCE_SOURCE')
    h=load(data)
    if h['soul_sha256']==sha_obj(soul):return {'ok':True,'updated':False}
    h['soul_sha256']=sha_obj(soul);h['seq']+=1
    traits=h['self_model']['traits']
    traits['curious']=round(min(1,soul['core_values']['curiosity']+h['value_bias'].get('curiosity',0)),6)
    traits['truth_oriented']=soul['core_values']['truthfulness']
    traits['integrity_oriented']=round(min(1,soul['core_values']['integrity']+h['value_bias'].get('integrity',0)),6)
    h['self_model']['last_update_reason']='CANONICAL_SOUL_REFERENCE_SYNC'
    _write(state_path(data),h)
    ev=_append(data,{'individual_id':h['individual_id'],'type':'SOUL_REFERENCE_SYNC',
        'soul_event_sha256':source_event['event_sha256'],'heart_sha256':sha_obj(h),
        'emotion_reinterpreted':False})
    return {'ok':True,'updated':True,'event':ev,'emotion_reinterpreted':False}

def _score_option(data,soul,h,opt):
    sig=opt.get('signals',{});score=0.0;parts={}
    merged=dict(_decision_core_values(data,soul))
    for k,v in h.get('value_bias',{}).items(): merged[k]=max(0,min(1,merged.get(k,0)+float(v)))
    for k,w in merged.items():
        c=float(sig.get(k,0));parts[k]=round(w*c,6);score+=w*c
    score+=float(sig.get('trust',0))*h['emotion']['trust']*0.35
    score-=float(sig.get('threat',0))*(0.3+h['emotion']['threat']*0.7)
    # persistent themes/scars influence unknown choices, but bounded.
    for scar in soul.get('scars',[]):
        if scar.get('theme') and scar['theme'] in opt.get('themes',[]): score-=min(0.5,float(scar.get('strength',0))*0.25)
    for vow in soul.get('vows',[]):
        if vow.get('theme') and vow['theme'] in opt.get('themes',[]): score+=min(0.5,float(vow.get('strength',0))*0.25)
    return round(score,6),parts

@_serialized
def choose(data,options,context='',adjustments=None,adjustment_label='external_bounded_adjustment'):
    from tukuyo_v1019.lifecycle import require_alive
    require_alive(data)
    if not isinstance(options,list) or len(options)<2: raise ValueError('HEART_OPTIONS_REQUIRED')
    for o in options:
        if not isinstance(o,dict) or not isinstance(o.get('signals',{}),dict):raise ValueError('HEART_OPTION_SIGNALS')
        if any(isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) for v in o.get('signals',{}).values()):raise ValueError('HEART_OPTION_SIGNAL_NOT_FINITE')
    ids=[o.get('id') for o in options]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids):raise ValueError('HEART_OPTION_IDS')
    if adjustments is not None:
        if not isinstance(adjustments,dict) or set(adjustments)!=set(ids):raise ValueError('HEART_ADJUSTMENT_IDS')
        for v in adjustments.values():
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not -1.5<=float(v)<=1.5:raise ValueError('HEART_ADJUSTMENT_RANGE')
    soul=load_soul(data);h=load(data);scored=[]
    for o in options:
        score,parts=_score_option(data,soul,h,o)
        if adjustments is not None:
            delta=round(float(adjustments[o['id']]),6);parts[adjustment_label]=delta;score=round(score+delta,6)
        scored.append({'id':o['id'],'score':score,'parts':parts})
    ranked=sorted(scored,key=lambda x:(x['score'],x['id']),reverse=True);chosen=ranked[0]
    h['seq']+=1;h['last_action']={'context':context,'chosen':chosen['id'],'scores':ranked};_write(state_path(data),h)
    ev=_append(data,{'individual_id':h['individual_id'],'type':'ACTION_SELECTION','context':context,'chosen':chosen['id'],'scores':ranked,'heart_sha256':sha_obj(h)})
    return {'ok':True,'version':'v978','chosen':chosen['id'],'scores':ranked,'active_goal':h.get('active_goal'),'event':ev}

@_serialized
def feedback(data,action_id,outcome_valence,importance,theme='',origin=None):
    from tukuyo_v1019.lifecycle import require_alive
    require_alive(data)
    h=load(data)
    if not h.get('last_action') or h['last_action'].get('chosen')!=action_id: raise ValueError('HEART_FEEDBACK_ACTION_BINDING')
    from tukuyo_common.journal import load_events
    if pending_path(data).exists():
        recover_pending(data)
        if pending_path(data).exists():raise ValueError('HEART_PENDING_UNRESOLVED')
    for row in reversed(load_events(events_path(data))):
        if row.get('type')=='ACTION_SELECTION':break
        if row.get('kind')=='action_feedback':raise ValueError('HEART_FEEDBACK_ALREADY_RECORDED')
    res=process_experience(data,'action_feedback',float(outcome_valence),float(importance),theme or action_id,'',origin=origin)
    h=load(data);h['last_feedback']={'action_id':action_id,'outcome_valence':float(outcome_valence),'importance':float(importance),'theme':theme};_write(state_path(data),h)
    return {'ok':True,'feedback':h['last_feedback'],'loop_result':res}

def untouched(data):
    """has it felt nothing yet? (no files of its heart, or, from before r43, those that looking at it made: as at first, with an empty record)"""
    if any(p.exists() and p.stat().st_size for p in (events_path(data),legacy_events_path(data))):return False
    return not state_path(data).exists() or _read(state_path(data))==_default(data)
def _seen(data):
    """its heart, for those who only look: a child that has felt nothing yet gets no files of a heart by it (r43)"""
    return load(data) if state_path(data).exists() or not untouched(data) else _default(data)
def audit(data):
    h=_seen(data);s=load_soul(data);errs=[]
    if not state_path(data).exists():return {'ok':True,'version':'v978','errors':[],'individual_id':h['individual_id'],'seq':0,'active_goal':None,'claim_boundary':h['claim_boundary']}
    if h.get('soul_sha256')!=sha_obj(s):errs.append('HEART_SOUL_DRIFT')
    from tukuyo_common.journal import migrate_boxed_json,load_events
    p=events_path(data);hp=event_head_path(data);migrate_boxed_json(legacy_events_path(data),p,hp,'tukuyo.v1011.heart_event_head/1',sha_obj,'individual_id')
    if len(load_events(p))!=h.get('seq'):errs.append('HEART_EVENT_COUNT')
    if p.exists():
        prev=ZERO
        for i,e in enumerate(load_events(p),1):
            if e.get('seq')!=i or e.get('prev_sha256')!=prev:errs.append('HEART_EVENT_CHAIN');break
            q=dict(e);got=q.pop('event_sha256',None)
            if got!=sha_obj(q):errs.append('HEART_EVENT_HASH');break
            prev=got
        # r35: every feeling of heart law 2 is felt again from the one before it and what it took; the heart feels the last one
        em=dict(AT_FIRST);last=None
        for e in load_events(p):
            if e.get('type')!='EXPERIENCE_LOOP':continue
            if e.get('heart_law')==2:
                try:same=step(em,e['took'])==e.get('emotion')
                except (KeyError,TypeError,ValueError):same=False
                if not same:errs.append('HEART_FEELING_REPLAY');break
            em=e.get('emotion') or em;last=e
        if last and last.get('heart_law')==2 and h.get('emotion')!=last.get('emotion'):errs.append('HEART_STATE_FEELING')
        # r36: what it remembers of its experiences moves what it asks about (g4 feeling.glad_of): it is what the record says
        # (the last 128, or those since it lost them: v979 forget_surface_memory), and how good and heavy each was the soul's record
        from tukuyo_v977.whole_state import event_path as soul_events_path
        lived={e['seq']:e for e in load_events(p) if e.get('type')=='EXPERIENCE_LOOP' and e['seq']>int(h.get('memory_from') or 0)};mine=h.get('episodic_meanings') or []
        soul={e.get('event_sha256'):e for e in load_events(soul_events_path(data))} if mine else {}
        again={n:e['seq'] for e in load_events(p) for n in e.get('looked_again') or []}      # r41: of these the gladness is gone
        def remembered(m):
            e=lived.get(m.get('seq'))
            if not e or any(m.get(k)!=e.get(k) for k in ('kind','theme','relation','meaning')) or m.get('again')!=again.get(m['seq']):return False
            if m.get('took')!=({**(e.get('took') or {'importance':m.get('importance')}),'valence':0.0} if m['seq'] in again else e.get('took')):return False
            x=soul.get(e.get('soul_event_sha256'));return x is None or all(m.get(k)==x.get(k) for k in ('valence','importance'))
        if [m.get('seq') for m in mine]!=sorted(lived)[-128:] or not all(map(remembered,mine)):errs.append('HEART_MEMORY')
    return {'ok':not errs,'version':'v978','errors':errs,'individual_id':h['individual_id'],'seq':h['seq'],'active_goal':h.get('active_goal'),'claim_boundary':h['claim_boundary']}

def status(data):
    h=_seen(data);a=audit(data)
    return {'ok':a['ok'],'version':'v978','individual_id':h['individual_id'],'emotion':h['emotion'],'active_goal':h.get('active_goal'),'self_model':h['self_model'],'meaning_count':len(h['episodic_meanings']),'last_action':h.get('last_action'),'audit':a,'general_l5':False,'general_l6':False,'consciousness_established':False}
