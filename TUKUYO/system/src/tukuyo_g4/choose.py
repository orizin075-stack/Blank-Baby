"""What to practise next, and whom to ask (soul law 5; evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md).

A pure, deterministic function of the soul and of counts the child keeps: the same soul and the same counts give the
same choice, with every score that made it. Nothing here changes the soul.

For each domain d (ties: the order given):
  score(d) = (1 - novelty) * at_ease(d) + novelty * to_grow(d) + curiosity * open(d)
  at_ease(d) = max(its own reading's record in d * autonomy, its most trusted parent's record in d * (1 - autonomy))
  to_grow(d) = (1 - its own reading's record in d) + 1 / sqrt(1 + how often it practised d)
  open(d)    = min(1, the disagreements of its parents in d not settled yet / 3)
and in the domain chosen, the parents to ask, the first two of (ties: the order given)
  trust in d + novelty * 0.3 / sqrt(1 + how often it asked them in d) - wariness * 0.2 * (1 if they left a scar)

novelty, autonomy and wariness are the soul's own (law 5, whole_state.temper); curiosity is a value of the soul. With
temper_fixed the three are taken as 0.5, and with domain_trust False a parent's record in d is its whole record (the
comparison of SOUL_LAW5_TWINS: choosing, without law 5).
"""
from __future__ import annotations
import math

SCHEMA='tukuyo.g4.choose/1'

def _r(x):return round(float(x),9)

def choose(soul,domains,parents,practised=None,asked=None,open_=None,own=None,temper_fixed=False,domain_trust=True):
    from tukuyo_v977.whole_state import temper,trust_record,domain_trust_record,self_trust_record
    from .memory import parent_id
    domains=list(domains);parents=list(dict.fromkeys(parent_id(p) for p in parents if parent_id(p)));practised=practised or {};asked=asked or {};open_=open_ or {};own=own or {}
    tp={'wariness':0.5,'novelty':0.5,'autonomy':0.5} if temper_fixed else temper(soul)
    nov,aut,war=tp['novelty'],tp['autonomy'],tp['wariness'];cur=float((soul.get('core_values') or {}).get('curiosity',0.5))
    def trust(p,d):return domain_trust_record(soul,'parent:'+p,d) if domain_trust else trust_record(soul,'parent:'+p)
    if not domains:return {'schema':SCHEMA,'domain':None,'ask':[],'scores':{},'parent_scores':{},'reason':'NO_DOMAINS','temper':tp,'curiosity':cur}
    rows={}
    for d in domains:
        o=float(own[d]) if d in own else self_trust_record(soul,d)
        best=max(trust(p,d) for p in parents) if parents else 0.5
        at_ease=max(o*aut,best*(1-aut));to_grow=(1-o)+1/math.sqrt(1+practised.get(d,0));opn=min(1.0,open_.get(d,0)/3)
        rows[d]={'own':_r(o),'best_parent':_r(best),'at_ease':_r(at_ease),'to_grow':_r(to_grow),'open':_r(opn),
                 'score':_r((1-nov)*at_ease+nov*to_grow+cur*opn)}
    pick=max(domains,key=lambda d:(rows[d]['score'],-domains.index(d)))
    scarred={x.get('relation') for x in soul.get('scars') or [] if x.get('kind')=='betrayal'}
    ps={p:_r(trust(p,pick)+nov*0.3/math.sqrt(1+asked.get((p,pick),0))-war*0.2*(1 if 'parent:'+p in scarred else 0)) for p in parents}
    ask=sorted(parents,key=lambda p:(-ps[p],parents.index(p)))[:2]
    return {'schema':SCHEMA,'domain':pick,'ask':ask,'scores':rows,'parent_scores':ps,
            'temper':{k:_r(v) for k,v in tp.items()},'curiosity':_r(cur)}

def for_individual(data,parents=('claude','chatgpt','gemini'),*,unread_entries=None):
    """what this individual would practise next and whom it would ask, from its soul and its own records (looks only):
    the domains are the ways of reading its parents have checked and the kinds of problem its parents read for it; how
    often it practised and asked each comes from its soul journal; open questions are its parents' disagreements it
    keeps (g4/unresolved.json) and the problems it could not read (g4/unread.json)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import load_soul,event_path
    soul=load_soul(data);practised={};asked={};domains=[]
    for e in load_events(event_path(data)):
        rel=str(e.get('relation') or '');theme=str(e.get('theme') or '');base,_,dom=theme.partition('@')
        if dom in ('known','again') or dom=='odd':continue                         # it tested a teacher with what it knows (r29), or asked again about a lesson (r32): nothing to practise
        if base.startswith('g4:explored') or rel=='self:exploring':continue            # what it found out in a world of its own (r42): nothing to practise here
        if rel.startswith('self:'):dom=rel.split(':',1)[1]
        if not dom:continue
        if dom not in domains:domains.append(dom)
        practised[dom]=practised.get(dom,0)+1
        if rel.startswith('parent:'):k=(rel.split(':',1)[1],dom);asked[k]=asked.get(k,0)+1
    open_={}
    try:
        from .hindsight import Unresolved
        n=len(Unresolved(data).load().get('entries') or {})
        if n:open_['story']=n
    except Exception:  # noqa: BLE001 - a record that cannot be read is reported by the audits, not here
        pass
    try:
        from .growth import Unread
        if unread_entries is None:unread_entries=Unread(data).load()['entries']
        for x in unread_entries.values():
            if x.get('grown'):continue                                   # it can read that one now
            k=str(x.get('why') or 'story');open_[k]=open_.get(k,0)+1
            if k not in domains:domains.append(k)
    except Exception:  # noqa: BLE001
        pass
    if 'story' not in domains:domains.append('story')
    out=choose(soul,domains,list(parents),practised,asked,open_)
    return {'ok':True,**out,'practised':practised,'asked':{f'{p}@{d}':n for (p,d),n in asked.items()},'open':open_,
            'note':'what it would choose next and why (soul law 5); choosing changes nothing'}
