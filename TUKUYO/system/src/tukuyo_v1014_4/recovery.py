from __future__ import annotations
import base64,json,time,hashlib,os
from pathlib import Path
from tukuyo_common.atomic_fs import atomic_write_bytes,atomic_write_json,durable_unlink

SCHEMA='tukuyo.v1014_4.conversation_txn/2'
# Only mutable materializations/heads are copied. Append-only journals are represented
# by their pre-transaction byte length, so transaction cost does not grow with history.
STATE_FILES=(
 'v977/SOUL_CORE.json','v977/SOUL_EVENT_HEAD.json',
 'v978/HEART_STATE.json','v978/HEART_EVENT_HEAD.json',
 'v998/SEMANTIC_EVENT_HEAD.json','v996/CONVERSATION_EVENT_HEAD.json',
 'v994/SEMANTIC_EVENTS.json',
)
JOURNALS=(
 'v977/SOUL_EVENTS.jsonl','v978/HEART_EVENTS.jsonl',
 'v998/SEMANTIC_INFERENCE_EVENTS.jsonl','v996/CONVERSATION_GROUNDING_EVENTS.jsonl',
)
DERIVED_FILES=(
 'v989/TEMPORAL_IDENTITY.json','v989/SOUL_TRANSITIONS.json','v989/SOUL_TRANSITIONS.jsonl',
 'v993/RELATION_BOUND_STATE.json','v995/OTHER_AGENT_MODELS.json','v977/UNIFIED_STATE.json',
)

def marker_path(data):return Path(data)/'v1014_4'/'private'/'CONVERSATION_TXN.json'

def _state_snapshot(data):
    d=Path(data);out={}
    for rel in STATE_FILES:
        p=d/rel
        out[rel]=base64.b64encode(p.read_bytes()).decode() if p.is_file() else None
    return out

def _journal_snapshot(data):
    d=Path(data);out={}
    for rel in JOURNALS:
        p=d/rel;out[rel]={'existed':p.is_file(),'size':p.stat().st_size if p.is_file() else 0}
    return out

def begin_conversation(data,text=''):
    p=marker_path(data);p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():raise ValueError('CONVERSATION_TXN_ALREADY_PENDING')
    atomic_write_json(p,{'schema':SCHEMA,'phase':'PREPARED','created_utc_ns':time.time_ns(),
      'text_sha256':__import__('hashlib').sha256(str(text).encode()).hexdigest(),
      'states':_state_snapshot(data),'journals':_journal_snapshot(data)})
    return p

def commit_conversation(data):
    durable_unlink(marker_path(data))

def _truncate_or_remove(path,meta):
    p=Path(path);existed=bool(meta.get('existed'));size=int(meta.get('size',0))
    if not existed:
        if p.exists():durable_unlink(p)
        return
    if not p.is_file():raise ValueError('CONVERSATION_JOURNAL_MISSING:'+str(p))
    if p.stat().st_size<size:raise ValueError('CONVERSATION_JOURNAL_TRUNCATED:'+str(p))
    with p.open('r+b') as f:f.truncate(size);f.flush();__import__('os').fsync(f.fileno())

def recover_conversation(data):
    d=Path(data);p=marker_path(d)
    if not p.is_file():return {'ok':True,'recovered':False}
    x=json.loads(p.read_text(encoding='utf-8'))
    if x.get('schema') not in (SCHEMA,'tukuyo.v1014_4.conversation_txn/1'):raise ValueError('CONVERSATION_TXN_SCHEMA')
    # Backward compatibility for any v1 marker stranded by a crash during upgrade.
    if 'files' in x:
        snap=x.get('files',{})
        for rel,b64 in snap.items():
            q=d/rel;q.parent.mkdir(parents=True,exist_ok=True);atomic_write_bytes(q,base64.b64decode(b64))
    else:
        for rel,meta in x.get('journals',{}).items():_truncate_or_remove(d/rel,meta)
        for rel,b64 in x.get('states',{}).items():
            q=d/rel
            if b64 is None:
                if q.exists():durable_unlink(q)
            else:
                q.parent.mkdir(parents=True,exist_ok=True);atomic_write_bytes(q,base64.b64decode(b64))
    # Derived caches/materializations are regenerated from the rolled-back canonical journals.
    for rel in DERIVED_FILES:
        q=d/rel
        if q.exists():durable_unlink(q)
    from tukuyo_v989.temporal_identity import sync_transitions
    sync_transitions(d)
    try:
        from tukuyo_v993.relation_bound import sync as relation_sync
        from tukuyo_v995.other_agent_trust import sync as peer_sync
        relation_sync(d);peer_sync(d)
    except Exception:
        pass
    try:
        from tukuyo_v977.whole_state import sync as whole_sync
        whole_sync(d)
    except Exception:
        pass
    durable_unlink(p)
    return {'ok':True,'recovered':True,'action':'CONVERSATION_TXN_ROLLED_BACK'}

def repair_soul_materialization(data):
    from tukuyo_v977.whole_state import _live_identity,_default_soul,_replay_experience,event_path,legacy_event_path,event_head_path,sha_obj,soul_path,canon
    from tukuyo_common.journal import migrate_boxed_json,load_events
    d=Path(data)
    if not (d/'state'/'integration_state.json').is_file():return {'ok':True,'repaired':False}
    ident=_live_identity(d);ep=event_path(d);migrate_boxed_json(legacy_event_path(d),ep,event_head_path(d),'tukuyo.v1011.soul_event_head/1',sha_obj)
    from tukuyo_common.journal import last_event
    sp=soul_path(d);last=last_event(ep);expected=(last or {}).get('soul_sha256') or sha_obj(_default_soul(ident))
    current_sha=None
    if sp.is_file():
        try:current_sha=sha_obj(json.loads(sp.read_text(encoding='utf-8')))
        except Exception:pass
    # Normal startup is O(1): only replay the entire soul journal when the materialized core actually lags/diverges.
    if current_sha==expected:return _catch_up_derived(d,last)
    evs=load_events(ep);s=_default_soul(ident)
    for i,e in enumerate(evs,1):
        s=_replay_experience(s,e,evs)
        if sha_obj(s)!=e.get('soul_sha256'):raise ValueError('SOUL_REPLAY_MISMATCH:'+str(i))
    expected=sha_obj(s)
    atomic_write_bytes(sp,canon(s)+b'\n')
    try:
        from tukuyo_v989.temporal_identity import sync_transitions
        sync_transitions(d)
    except Exception:
        # A stale temporal checkpoint may itself reject the repaired materialization;
        # full audit will rebuild/flag if the canonical event chain is invalid.
        pass
    _sync_relations(d)
    return {'ok':True,'repaired':True,'action':'SOUL_MATERIALIZED_FROM_EVENT_CHAIN'}

def _sync_relations(d):
    # the relation and peer models are derived from the soul journal: bring them up to it as well
    try:
        from tukuyo_v993.relation_bound import sync as relation_sync
        from tukuyo_v995.other_agent_trust import sync as peer_sync
        relation_sync(d);peer_sync(d)
    except Exception:
        pass

def _catch_up_derived(d,last):
    """The soul is what its journal says, but the process stopped before the layers derived from the journal followed
    (v989 temporal identity, v993/v995 relation models) - the soul file had been written, the rest had not. Bring them up
    to the journal; the caller then syncs the whole state. Nothing is derived from anything but the canonical journal."""
    if not last:return {'ok':True,'repaired':False}
    tp=d/'v989'/'TEMPORAL_IDENTITY.json'
    try:behind=tp.is_file() and int(json.loads(tp.read_text(encoding='utf-8')).get('source_soul_event_count',0))<int(last.get('seq',0))
    except Exception:behind=False
    if not behind:return {'ok':True,'repaired':False}
    try:
        from tukuyo_v989.temporal_identity import sync_transitions
        sync_transitions(d)
    except Exception:
        return {'ok':True,'repaired':False}
    _sync_relations(d)
    return {'ok':True,'repaired':True,'action':'SOUL_DERIVED_STATE_CAUGHT_UP'}


def recover_soul_tail(data,*,apply=False):
    """Recover only an incomplete extra line after the last signed Soul head."""
    from tukuyo_v977 import whole_state as w
    from tukuyo_v989.temporal_identity import _verify_event_chain
    from tukuyo_v1019.transaction import _writer_lock
    from tukuyo_v1022.canon import canon_file
    d=Path(data)
    with _writer_lock(d):
        if canon_file(d) is not None:raise ValueError('TAIL_CANON_UNSUPPORTED')
        p=w.event_path(d);hp=w.event_head_path(d)
        if p.parent.is_symlink() or any(f.is_symlink() or not f.is_file()
                for f in (p,hp,w.soul_path(d),w.state_path(d),w._key_paths(d)[1])):
            raise ValueError('TAIL_FILES')
        if not w.quick_audit(d)['ok']:raise ValueError('TAIL_WHOLE')
        env=w._read(w.state_path(d));q=env['payload']
        if not w._verify(env,w._key_paths(d)[1].read_text().strip()):raise ValueError('TAIL_SIGNATURE')
        head_bytes=hp.read_bytes()
        if w.sha_bytes(head_bytes)!=q['component_hashes'].get('soul_events'):raise ValueError('TAIL_UNBOUND')
        head=json.loads(head_bytes)
        if (head.pop('head_record_sha256',None)!=w.sha_obj(head)
                or head.get('schema')!='tukuyo.v1011.soul_event_head/1'):raise ValueError('TAIL_HEAD')
        n=head['journal_size'];raw=p.read_bytes()
        if type(n) is not int or not 0<=n<=len(raw) or (n and raw[n-1]!=10):
            raise ValueError('TAIL_COMMITTED_BYTES_MISSING')
        prefix,tail=raw[:n],raw[n:]
        rows=[json.loads(line) for line in prefix.splitlines()]
        if (len(rows)!=head['count'] or _verify_event_chain(rows,q['identity'])
                or (rows[-1]['event_sha256'] if rows else w.ZERO)!=head['head_sha256']):
            raise ValueError('TAIL_CHAIN')
        soul=w._default_soul(q['identity'])
        for e in rows:
            soul=w._replay_experience(soul,e,rows)
            if w.sha_obj(soul)!=e['soul_sha256']:raise ValueError('TAIL_REPLAY')
        if w.sha_obj(soul)!=q['soul_core_sha256']:raise ValueError('TAIL_CORE')
        result={'ok':True,'committed':len(rows),'extra_bytes':len(tail),'applied':False}
        if not tail:return result
        if not tail.startswith(b'{') or b'\n' in tail or b'\r' in tail:
            raise ValueError('TAIL_NOT_FRAGMENT')
        try:json.loads(tail)
        except (json.JSONDecodeError,UnicodeDecodeError):pass
        else:raise ValueError('TAIL_COMPLETE_EVENT')
        result['fragment_sha256']=w.sha_bytes(tail)
        if not apply:return result
        backup=p.with_name('SOUL_TAIL.'+result['fragment_sha256']+'.partial')
        if backup.is_symlink() or (backup.exists() and backup.read_bytes()!=tail):
            raise ValueError('TAIL_BACKUP_MISMATCH')
        if not backup.exists():atomic_write_bytes(backup,tail,mode=0o600)
        if (backup.read_bytes()!=tail or p.read_bytes()!=raw or hp.read_bytes()!=head_bytes
                or w._read(w.state_path(d))!=env or not w.quick_audit(d)['ok']):
            raise ValueError('TAIL_CHANGED')
        atomic_write_bytes(p,prefix)
        return {**result,'applied':True,'quarantine':backup.name}
