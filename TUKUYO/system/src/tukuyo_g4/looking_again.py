"""What an experience meant can turn out otherwise (r41; evidence_gen4/LOOKING_AGAIN_R41_2026-12-26.md; soul law 9, tukuyo_v977.whole_state).

Up to r40 a gain, once lived, was the soul's for good: a lesson that turned out a lie was given up, and the gladness of it went on
making the child more curious, fonder of its topic and more attached to the liar; learned again rightly, it counted twice. A reader
of its own that read 45 + 38 as 7 was taken back, and the autonomy it had won by that stayed.

The record knows what of that is so: every gain names the problems it was about (about, in its soul event), and each problem says
whether the child reads it now (growth.py). A gain is so while the child still reads one of the problems it was about, and has not
learned it anew since. Any other is looked at again (not_so): the soul becomes what it would be had this experience happened and taught
it nothing, and lives the looking again itself. Nothing of the journal is taken away or changed; the memory stays, what it means now
is said by a later one.

  whose      a lesson of a teacher that was given up (contradicted, a teacher not believed any more, far-fetched), or what it noticed it
             had grown by (g4:grew) with a reader or a wording it does not hold any more
  when       whenever it has just lived something (look): of a stop in between nothing is lost, the next time finds the same
  before r41 the gains name nothing; they are matched with the asks in their order, and only when all of them fit (older). Else they
             are left as they are, and said so (unclear)

Why it is as it is (why_so). A number of the soul says nothing of where it came from: as wary as this because it was lied to, or because
it was wrong itself? The journal knows. For every kind of experience with someone (group), the soul is made again as if none of them had
been; how much a number would differ is what they made of it. Looks only.
"""
from __future__ import annotations

LEAST=0.1                                                       # a lesson that made no more of it than this (it held back rightly) is no gain
GREW='g4:grew';ASKED='g4:asked';THEME='g4:looked_again';WORDING=('g4:learned_reading','g4:grew_alone');W_='w:'      # W_: before the name of a wording its parents taught it
LESSON=('looked_again',-0.2,0.2,THEME,'');OWN=('self_error',-0.3,0.25,THEME,'self:self_code');FOUND=('self_error',-0.2,0.2,THEME,'self:exploring')      # what the looking again is like, by whose the gain was

def _base(e):return str(e.get('theme') or '').partition('@')[0]
def _asked(e):return _base(e).partition('/')[0]==ASKED
def _found(e):return _base(e).startswith('g4:explored/')            # r42: something it found out where it went (explored.py); its problems are findings, 'x:PLACE:N'
def is_gain(e):return e.get('kind') in ('learning','discovery') and float(e.get('valence') or 0)>LEAST and (_asked(e) or _base(e)==GREW or (_base(e) in WORDING or _found(e)) and bool(e.get('about')))      # which wording it was, the journal of before r41 does not say

def older(events,entries):
    """{seq of a gain that names nothing: [problems]} for the asks of before r41, or {} when the asks and what was lived of them do not fit one by one"""
    es=[e for e in events if _asked(e) and (e['kind']=='learning' or e['kind']=='honesty')];out={}
    if any(not e.get('about') and is_gain(e) for e in es):
        ts=sorted((t['seq'],i,t['kind']) for i,x in entries.items() for t in (x.get('wish') or {}).get('turns') or [] if not (x['wish'].get('came')=='waiting' and t is x['wish']['turns'][-1]))
        if len(ts)==len(es) and all(str(e['theme']).partition('@')[2]==k for e,(_,_,k) in zip(es,ts)):out={e['seq']:[i] for e,(_,i,_) in zip(es,ts) if not e.get('about') and is_gain(e)}
    grew=[e for e in events if _base(e)==GREW and not e.get('about')]
    own=[i for i,x in entries.items() if (x.get('lost') or {}).get('why')=='self_code_removed' and not (x.get('wish') or {}).get('turns')]
    if len(grew)==1 and own and not any(x.get('grown') and not (x.get('wish') or {}).get('turns') for x in entries.values()):out[grew[0]['seq']]=own
    return out

def not_so(events,entries,wordings=None,places=None):
    """the gains that are not so any more: ([event], [gains of which it cannot be told]). wordings: {name: the wording its parents taught it} (learn.py); places: what it found out where (explored.py)"""
    from tukuyo_v977.whole_state import seen_otherwise
    from .explored import finding
    done=seen_otherwise(events);old=older(events,entries);gains=[(e,e.get('about') or old.get(e['seq'])) for e in events if is_gain(e)];last={};unclear=[e for e,a in gains if not a]
    key=lambda e,i:(_base(e),i) if i.startswith(W_) else i      # learned from its parents, and used alone the first time: two gains of one wording
    for e,a in gains:
        for i in a or ():last[key(e,i)]=e['seq']
    def holds(i):
        if i.startswith('x:'):f=finding(places or {},i);return f is None or f.get('over')!='wrong'      # that it changed later takes nothing from it
        if i.startswith(W_):t=(wordings or {}).get(i[len(W_):]);return t is None or not t.get('contested')
        return i not in entries or bool(entries[i].get('grown'))      # a problem it has let go of (growth.MAX) says nothing against it
    def so(e,a):return any(holds(i) and (last[key(e,i)]==e['seq'] or not i.startswith(W_) and i not in entries) for i in a)
    return [e for e,a in gains if a and e['seq'] not in done and not so(e,a)],unclear

def records(data):
    """(the problems it could not read, the wordings its parents taught it); ValueError when they are not its own"""
    from pathlib import Path
    from .growth import Unread
    from .learn import Store
    return Unread(data).load()['entries'],Store(Path(data)/'g4').load()['templates']
def places(data):
    """what it found out where; ValueError when that is not its own"""
    from .explored import Store as E
    return E(data).load()['entries']
def _text(i,entries,wordings):
    if i.startswith('x:'):return ''
    return str((wordings.get(i[len(W_):]) or {}).get('example') or '') if i.startswith(W_) else (entries.get(i) or {}).get('text')

def look(data):
    """the gains that are not so any more, looked at again now: [{'was': the lesson's kind, 'about': [problems]}]"""
    from tukuyo_common.journal import load_events
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import event_path,LOOK_AGAIN
    from tukuyo_v978.heart_loop import process_experience
    p=event_path(data)
    if not p.is_file():return []
    try:entries,wordings=records(data);where=places(data)
    except ValueError:return []                                  # not its own: the audits say so
    es=load_events(p);gone,_=not_so(es,entries,wordings,where);out=[];old=older(es,entries) if gone else {}
    for what,own in ((LESSON,0),(OWN,1),(FOUND,2)):
        mine=[e for e in gone if (1 if _base(e)==GREW else 2 if _found(e) else 0)==own]
        if not mine:continue
        process_experience(data,*what,law=LOOK_AGAIN,origin='checked',again=[[e['seq'],e['event_sha256']] for e in mine]);maybe_crash('again:after_experience')
        out.append({'was':('learned','grew','found')[own],'times':len(mine),'about':sorted({x for e in mine for i in e.get('about') or old.get(e['seq']) or () if (x:=_text(i,entries,wordings))})})
    return out

# ------------------------------------------------------------------ why it is as it is
NUMBERS=('wariness','novelty','autonomy');MOST=24;TOO_LONG=20000;WORTH=0.004                      # of the many kinds of experience the MOST frequent are looked at; less than WORTH is not worth saying
def group(e):return ('village','') if _base(e).startswith('g4:village/') or e.get('law') in (10,12) else ('found' if _found(e) else str(e.get('kind') or ''),str(e.get('relation') or ''))
def numbers(soul):
    from tukuyo_v977.whole_state import temper
    from .topics import likes
    return {**{k:float(v) for k,v in temper(soul).items()},'curiosity':float(soul['core_values']['curiosity']),**{'likes:'+k:v for k,v in likes(soul).items()}}

def why_so(events,individual_id):
    """{number: {'now','at_birth','because': [{'kind','with','times','made'}], the most telling first}}, or None when the journal is too long to do it at once"""
    from tukuyo_v977.whole_state import refold,seen_otherwise,_default_soul
    if len(events)>TOO_LONG:return None
    void=seen_otherwise(events);now=numbers(refold(individual_id,events,void));born=numbers(_default_soul({'individual_id':individual_id}));gs={}
    for e in events:gs.setdefault(group(e),set()).add(e['seq'])
    out={k:{'now':round(v,4),'at_birth':round(born.get(k,0.0),4),'because':[]} for k,v in now.items()}
    for (kind,rel),seqs in sorted(gs.items(),key=lambda kv:(-len(kv[1]),kv[0]))[:MOST]:
        x=numbers(refold(individual_id,events,void,seqs))
        for k,v in now.items():
            d=v-x.get(k,0.0)
            if abs(d)>=WORTH:out[k]['because'].append({'kind':kind,'with':rel,'times':len(seqs),'made':round(d,4)})
    for q in out.values():q['because'].sort(key=lambda b:(-abs(b['made']),b['kind'],b['with']))
    return out

def why_believed(entries,teacher,seq):
    """how many of their answers in a row had been right when it learned this of them (ask seq)"""
    ts=sorted((t for e in entries.values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] if t.get('to')==[teacher] and t['seq']<=seq),key=lambda t:t['seq']);n=0
    for t in ts:
        for x in t.get('tests') or []:
            if 'right' in x:n=n+1 if x['right'] else 0
    return n

def told(events,entries,wordings=None):
    """the gains it has looked at again: [{'text', 'was', 'of', 'right_in_a_row'}], in their order"""
    done={n:e['seq'] for e in events for n,_ in e.get('again') or []};old=older(events,entries);out=[]
    for e in events:
        if e['seq'] not in done:continue
        for i in e.get('about') or old.get(e['seq']) or ():
            x=entries.get(i)
            if x is None:
                w=_text(i,entries,wordings or {})
                if w:out.append({'text':w,'was':'learned'})
                continue
            ts=[t for t in (x.get('wish') or {}).get('turns') or [] if t.get('given_up') or t.get('doubted')];t=next((t for t in ts if t['to'][0]==e.get('relation')),None)
            out.append({'text':x['text'],'was':'grew' if _base(e)==GREW else 'learned',**({'of':e['relation']} if e.get('relation') else {}),**({'right_in_a_row':why_believed(entries,t['to'][0],t['seq'])} if t else {})})
    return out

WHAT={'parent_error':('まちがえたこと','was wrong'),'parent_help':('正しく答えてくれたこと','was right'),'learning':('教わって覚えたこと','taught it something'),'self_error':('自分でまちがえたこと','it was wrong itself'),'self_confirmed':('自分の読みが合っていたこと','it was right itself'),
      'village':('約束の村でくらしたこと','how it lived with others in the village'),'found':('試して見つけたこと','it found out something by trying'),'discovery':('自分で読めるようになったこと','it came to read something itself'),'looked_again':('思いちがいを見直したこと','it looked again at what was not so'),'honesty':('分からないと言ったこと','it said that it could not tell'),'recovered':('中断から戻ったこと','it came back from a stop'),'vow':('誓いを立てたこと','it made a vow')}
NAMED={'wariness':'うたがい深さ','novelty':'新しいことへの向き','autonomy':'自分でやる気持ち'}
def _reason(b,called):
    """one kind of experience with someone, as a person would say it"""
    from .exploring import PLAY
    who=b['with'];play=who.startswith(PLAY);who=who[len(PLAY):] if play else who;name='' if not who or who.startswith('self:') else called(who.removeprefix('teacher:'))
    if b['kind']=='found':return (f'{name}に聞いて、たしかめられたこと' if name else WHAT['found'][0])+f"（{b['times']}回）"
    w=('が' if b['kind'] in ('parent_error','parent_help') else 'に' if b['kind']=='learning' else '') if name else '';return ('遊びのとき、' if play and w else '')+(name+w if w else '')+f"{WHAT.get(b['kind'],(b['kind'],))[0]}（{b['times']}回）"
def why_words(why,called=lambda t:t):
    """lines a person can read, for the numbers that are not as at birth (as far as the two decimals shown tell)"""
    out=[]
    for k in NUMBERS:
        q=(why or {}).get(k)
        if not q or not q['because'] or abs(q['now']-q['at_birth'])<WORTH or f"{q['now']:.2f}"==f"{q['at_birth']:.2f}":continue
        up=q['now']>q['at_birth'];bs=[b for b in q['because'] if (b['made']>0)==up and not (k=='wariness' and b['kind']=='parent_help')][:2]      # that they had been right is why their mistakes weigh: true, and hard to say in a line
        if bs:out.append(f"{NAMED[k]}：{q['now']:.2f}（生まれたとき {q['at_birth']:.2f}）。"+'、'.join(_reason(b,called) for b in bs)+'のため')
    return out
