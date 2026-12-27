"""Asking a teacher for what it lacks (r27; evidence_gen4/SOUL_ASKS_R27_2026-12-22.md).

Lessons were given to the child in an order somebody else had fixed; two in three changed no answer it gave. It keeps
the problems it could not read alone (growth.py). Here it asks for what it lacks: which of them, and whom, its soul
chooses; the teacher gives the answer and three problems put the same way with their answers, or says that it cannot be
told; the child writes a reader from them (taught.py) and what that changed reaches its soul (law 6, lesson_outcome).

  look(data, teachers)          what it would ask next, and whom (changes nothing)
  ask(data, teachers)           it asks: one wish at a time; a wish not answered yet is asked again as it is
  take(data, replies)           what the teachers said to the wish that waits
  beg(data, notebooks)          both at once, of teachers whose answers are in files (offline)

What to ask (choose): the kinds of what it could not read (growth.KINDS) are scored by
  (1 - novelty) * paid + novelty / sqrt(1 + asked) + curiosity * share
  paid = (1 + how often asking in this kind taught it to read the problem) / (2 + how often it asked in it)
  share = the part of all it could ask about that is of this kind
(and, since r36, how glad it is now of what came of asking in that kind: feeling.glad_of)
and a kind that has waited for twice as many asks as there are kinds goes first, whatever its score: of n kinds, each is
asked in at the latest at the (3n-1)th choice. In the kind (r28, SOUL_LIKES_R28_2026-12-22.md): the problems asked about
least, of those the topic it longs for most (topics.py), of those the one met most, kept longest.
  longing = exp(like * (1 - novelty) / novelty) * (1 + choices since it last heard of the topic)
and since r36, while it is glad of a topic, by the topic's share of all its longing + how glad it is of it now. What it
would not have asked about but for its gladness, of the kind or of the topic, it asks 'glad', and says so.
What it lived about a topic is what it likes (a theme of its soul), so children who lived other things ask for other
things. A topic that has waited for twice as many choices as there are topics goes first too, the longest waiting of
kinds and topics before the others: with m topics each is heard of at the latest (n + m) choices after that.
When its teachers said different things, or one of them alone knew, it chooses nothing new: next it asks another about
the same problem, while there is one it has not asked.
Whom: trust in this kind + novelty * 0.3 / sqrt(1 + asked in this kind) - wariness * 0.2 (if they left a scar), as
choose.py does for its parents; two teachers at first, one more when that did not settle it, nobody twice. When two
have told it the answer and only examples are missing, or neither knew, it does not go to one it doubts (trust below
law 5's DOUBTED, on the whole or in this kind); a new problem, or a disagreement, may still be put to them.

One teacher's word is not enough when there are others: it learns only when two of them say the same answer to the
problem it asked about, and more than say any other. Those who said it are trusted more, those who said another less.
With one teacher only, it asks them problems it can answer itself along with its own (r29, trusting.py): it learns on
their word alone once they were right about two in a row and it trusts them; the warier it is, the more often it asks. When
such a teacher is wrong about one, what it learned on their word since they were last right is given up. Every second time
it asks once more about something they taught it (r32): when they say another answer now, that lesson is given up; when it
has nothing left to ask for, it asks about the lessons it has not asked again (r34, a review). A problem they
say cannot be told is never asked about again, and a reader that reads it is not adopted (self_code.py).

While it is uneasy (r35, feeling.py: it was just failed by one it trusted) it tests more, wants more right answers before it
believes one teacher, and leans to what it knows and likes; that fades with good experiences. What it was just glad to
be taught it goes on asking about for a few asks (r36); that moves only what it asks about, never whom it believes.

And since r37 it asks its only teacher ahead: the answer of a problem it means to wish for next, among what goes along with this
wish, when that would be of what it is gladdest of (ahead.py). When it wishes for it and they say another answer now, it
believes neither, looks closer, and asks that one ahead once more.

A wish is kept with the problem it is about, in g4/unread.json. Learning, keeping and living it are one transaction: all
of it happened, or none. The answers are a teacher's: this is learning, not discovery, and no 'discovery' is lived for
a problem it was taught.
"""
from __future__ import annotations
import math,re,unicodedata
from fractions import Fraction
from . import growth,self_code as S

THEME='g4:asked';EXAMPLES=3;MAX_EXAMPLES=5;MAX_TEXT=1200;MAX_TEACHERS=20
ASKED_AGAIN='asked_again';WAITING='waiting';LEARNED='learned';CANNOT='cannot_be_told';TAUGHT='taught_as_an_example'
CLOSED=(LEARNED,CANNOT,TAUGHT,'not_learned');TO_BE_JUDGED=('disagree','one_word');NOT_BELIEVED='not_believed'
from .doubting import IN_DOUBT

def names(teachers):
    out=list(dict.fromkeys(' '.join(str(t).split()) for t in teachers or []))
    if not out or len(out)>MAX_TEACHERS or any(not t or len(t)>100 for t in out):raise ValueError('TEACHERS')
    return out

def known(data,given=()):
    """the teachers it can ask: those given, else those it has asked before, else one, 先生"""
    if given:return names(given)
    es=growth.Unread(data).load()['entries'].values();turns=sorted((t for e in es for t in (e.get('wish') or {}).get('turns') or []),key=lambda t:t['seq'])
    return names([p for t in turns for p in t['to']] or ['先生'])

def who_teaches(data):
    """the one it asked last, when it was one alone; else 先生 (the teacher's screen: one person at a time)"""
    ts=[t for e in growth.Unread(data).load()['entries'].values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] if len(t.get('to') or [])==1];return max(ts,key=lambda t:t['seq'])['to'][0] if ts else '先生'

def value(x):
    """an answer as the child compares it: '1,200' -> '1200', '1.50' -> '3/2'; None when it is no number"""
    try:return str(Fraction(' '.join(str(x).split()).replace(',','')))
    except (ValueError,ZeroDivisionError):return None

# ----------------------------------------------------------------------------- the choice
def _turns(entries):
    """the asks so far, oldest first: [(seq, kind, to, entry)]; and those that were a choice (asking another teacher about
    the same problem is none)"""
    ts=sorted(((t['seq'],t['kind'],t['to'],e,bool(t.get('judge'))) for e in entries.values() for t in (e.get('wish') or {}).get('turns') or []),key=lambda t:t[0])
    return [t[:4] for t in ts],[t[:4] for t in ts if not t[4]]

def kinds_of(entries,teachers,soul=None):
    """(what there is to ask, by kind; the asks so far): from its own record, and whom its soul believes"""
    es=sorted(entries.items(),key=lambda kv:kv[1].get('first',0));turns,chosen=_turns(entries);kinds={}
    for eid,e in es:
        k=str(e.get('why') or 'other')
        if not askable(e,teachers,soul):continue
        q=kinds.setdefault(k,{'open':0,'asked':0,'learned':0,'waited':0,'since':e.get('first',0),'ids':[]});q['open']+=1;q['ids'].append(eid)
    for k,q in kinds.items():
        mine=[t for t in chosen if t[1]==k];q['asked']=len(mine)
        q['learned']=len({id(t[3]) for t in mine if (t[3].get('wish') or {}).get('came')==LEARNED and t[3].get('grown')})
        last=max([t[0] for t in mine]+[q.pop('since')]);q['waited']=sum(1 for t in chosen if t[0]>last)
    asked={}
    for _,k,to,_ in turns:
        for p in to:asked[(p,k)]=asked.get((p,k),0)+1
    return kinds,asked

def topics_of(entries,kinds,soul):
    """what the problems it can ask about are about: {topic (or 'other'): how long it waited, how much it is liked and
    longed for}. Longing: how much it likes to hear of it, times how many choices ago it last did"""
    from tukuyo_v977.whole_state import temper
    from .topics import topic,likes
    nov=temper(soul)['novelty'];liked=likes(soul);chosen=[(t[0],topic(t[3]['text']) or 'other') for t in _turns(entries)[1]];out={}
    for eid in sorted((i for q in kinds.values() for i in q['ids']),key=lambda i:entries[i].get('first',0)):
        out.setdefault(topic(entries[eid]['text']) or 'other',{'since':entries[eid].get('first',0)})
    for t,q in out.items():
        last=max([s for s,x in chosen if x==t]+[q.pop('since')]);q['waited']=sum(1 for s,_ in chosen if s>last);q['liked']=round(liked.get(t,0.0),6)
        q['longing']=round(math.exp(liked.get(t,0.0)*(1-nov)/nov)*(1+q['waited']),9)
    return out

def left(e,teachers,soul=None):
    """the teachers it could still ask about this problem"""
    d=(e.get('wish') or {}).get('doubt')
    if d:teachers=[t for t in teachers if t!=d['of']]            # what they taught of it is in doubt: not from them (r40)
    if d and (not teachers or e['wish'].get('came')==IN_DOUBT):return list(teachers)
    from tukuyo_v977.whole_state import domain_trust_record,DOUBTED,TRUSTED
    from .trusting import lesson_trust
    from tukuyo_v1022.lesson_outcome import relation
    from .ahead import differed
    w=e.get('wish') or {};came=w.get('came')
    if len(teachers)==1 and differed(e,teachers[0])>1:return []       # they said two things about it, twice (r37)
    if came==NOT_BELIEVED and len(teachers)==1:                  # the only one, whom it did not believe: once more; as often as it needs once it trusts them
        alone=sum(1 for t in w.get('turns') or [] if t.get('of')==1 and t['to']==list(teachers))
        return list(teachers) if alone<2 or soul is not None and lesson_trust(soul,relation(teachers[0]))>=TRUSTED else []
    if came==LEARNED:return list(teachers)                       # what it had learned for it was taken back: from the start
    out=[t for t in teachers if t not in (w.get('said') or {})]
    if soul is None or came not in ('no_examples','nobody_knows'):return out
    return [t for t in out if min(lesson_trust(soul,relation(t)),domain_trust_record(soul,relation(t),str(e.get('why') or 'other')))>=DOUBTED]

def askable(e,teachers,soul=None):
    if e.get('grown'):return False                              # it reads it now
    came=(e.get('wish') or {}).get('came')
    return came==LEARNED or came!=WAITING and came not in CLOSED and bool(left(e,teachers,soul))

def choose(soul,kinds,glad=None):
    """which kind to ask in: (kind, 'score', 'glad' (its gladness decided it) or 'waited', every score). kinds: {kind: open, asked, learned, waited}"""
    from tukuyo_v977.whole_state import temper
    nov=temper(soul)['novelty'];cur=float((soul.get('core_values') or {}).get('curiosity',0.5));order=list(kinds);rows={};every=sum(q['open'] for q in kinds.values())
    if not order:return None,'NOTHING_TO_ASK',rows
    for k,q in kinds.items():
        rows[k]=round((1-nov)*(1+q['learned'])/(2+q['asked'])+nov/math.sqrt(1+q['asked'])+cur*q['open']/every,9)
    late=max(order,key=lambda k:(kinds[k]['waited'],-order.index(k)))
    if kinds[late]['waited']>=2*len(order):return late,'waited',rows
    best=lambda r:max(order,key=lambda k:(r[k],-order.index(k)))
    if not glad:return best(rows),'score',rows
    now={k:round(r+glad.get(k,0.0),9) for k,r in rows.items()};k=best(now)
    return k,'glad' if k!=best({x:round(r+min(0.0,glad.get(x,0.0)),9) for x,r in rows.items()}) else 'score',now     # would it have chosen another, but for its gladness?

def whom(soul,kind,teachers,asked,n=2):
    """the n teachers to ask, and every score (ties: the order given)"""
    from tukuyo_v977.whole_state import temper,domain_trust_record
    from tukuyo_v1022.lesson_outcome import relation
    tp=temper(soul);scarred={x.get('relation') for x in soul.get('scars') or [] if x.get('kind')=='betrayal'};order=list(teachers)
    ps={t:round(domain_trust_record(soul,relation(t),kind)+tp['novelty']*0.3/math.sqrt(1+asked.get((t,kind),0))-tp['wariness']*0.2*(relation(t) in scarred),9) for t in order}
    return sorted(order,key=lambda t:(-ps[t],order.index(t)))[:n],ps

def called(t):return t if t.endswith(('先生','さん','くん','ちゃん')) else t+'さん'

def because(fond=None,glad=None):
    """why it asks about this one, in its own words (Japanese, English): it is glad of the topic or the kind and goes on with
    it (glad: what pick decided it by), or it likes the topic"""
    from .topics import NAMES
    if glad and glad.get('topic') in NAMES:ja,en=NAMES[glad['topic']];return f'このあいだ{ja}の話を教えてもらって、うれしかったので、もう1つ{ja}の話を聞きたいです。',f'I was glad of what I was taught about {en}, so I ask about {en} once more. '
    if glad:return 'このあいだ教えてもらったのがうれしかったので、同じところでつまずいた問題を、もう1つ聞きたいです。','I was glad of what I was just taught, so I ask about another that I stumbled over in the same way. '
    ja,en=NAMES.get(fond) or ('','');return (ja+'の話が好きなので、読めるようになりたいです。','I like problems about '+en+', and want to read it. ') if ja else ('','')

def words(e,to,fond=None,also=(),glad=None):
    """what it says to them; fond: the topic of the problem, when it is one it likes; glad: what its gladness decided"""
    k=growth.WORDS.get(str(e.get('why')),growth.WORDS['other']);ja,en=because(fond,glad)
    return {'ja':f"{'、'.join(map(called,to))}、「{e['text']}」がひとりでは読めませんでした（{k[1]}）。{ja}答えと、同じ言い方の問題を{EXAMPLES}つ、答えつきで教えてください。答えが決まらない問題なら、そう教えてください。{'あわせて、つぎの問題の答えも教えてください：'+' '.join(f'（{i}）{t}' for i,t in enumerate(also,1)) if also else ''}",
            'en':f"{' and '.join(to)}: I could not read \"{e['text']}\" alone ({k[0]}). {en}Please tell me its answer and {EXAMPLES} problems put the same way with their answers; or tell me that it cannot be told.{' Please also tell me the answers of these: '+' '.join(f'({i}) {t}' for i,t in enumerate(also,1)) if also else ''}"}

def fond_of(soul,about):
    """is this the topic it likes best (and likes)? then it says so"""
    from .topics import likes
    l=likes(soul);return about if about and l.get(about,0)>0 and about==next(iter(l)) else None

def _select(es,soul,teachers,reads,of_kind,of_topic):
    """the kind, and in it the problem: {'id', 'kind', 'about', 'why', 'scores', 'topics', 'kinds', 'asked', 'reads_now'}; 'id' None: nothing to ask"""
    from .topics import topic
    es=dict(es);skipped=0;about=lambda i:topic(es[i]['text']) or 'other'
    while True:
        kinds,asked=kinds_of(es,teachers,soul);k,why,rows=choose(soul,kinds,of_kind)
        if k is None:return {'id':None,'why':why,'reads_now':skipped}
        ts=topics_of(es,kinds,soul);late=max(ts,key=lambda t:ts[t]['waited']);only=None
        if ts[late]['waited']>=2*len(ts) and not (why=='waited' and kinds[k]['waited']>=ts[late]['waited']):      # a topic that waited longer than any kind: in the kind it would ask in whatever it feels
            calm=choose(soul,kinds)[2];k=max((x for x,q in kinds.items() if any(about(i)==late for i in q['ids'])),key=lambda x:calm[x]);only,why=late,'topic_waited'
        every=sum(q['longing'] for q in ts.values()) or 1.0;want=(lambda t:ts[t]['longing']/every+of_topic.get(t,0.0)) if of_topic else lambda t:ts[t]['longing']
        eid=min((i for i in kinds[k]['ids'] if only in (None,about(i))),key=lambda i:(len((es[i].get('wish') or {}).get('turns') or []),-want(about(i)),-int(es[i].get('met',0)),es[i].get('first',0)))
        if reads(es[eid]['text']):skipped+=1;del es[eid];continue     # it reads it by now: g4-reflect notices that, nobody need be asked
        return {'id':eid,'kind':k,'about':topic(es[eid]['text']),'why':why,'scores':rows,'topics':ts,'kinds':kinds,'asked':asked,'reads_now':skipped}

def pick(es,soul,teachers,reads=lambda text:False,glad=None):
    """the next wish over the entries of its record, and why (pure but for reads: does it read this problem by now?).
    glad: how glad it is now of what came of asking, {'kind': {...}, 'topic': {...}} (feeling.glad_of). It is chosen twice, with
    what it is glad of (above 0) and without: when the first is of another topic or kind, and one it is glad of, it asks that,
    'glad'; else the second, as if it had not been glad. So it says that it was glad when, and only when, that changed what it asks"""
    judge=sorted((e['wish']['turns'][-1]['seq'],eid) for eid,e in es.items() if (e.get('wish') or {}).get('came') in TO_BE_JUDGED and askable(e,teachers,soul));known={}
    def seen(text):
        if text not in known:known[text]=bool(reads(text))
        return known[text]
    for _,eid in judge:
        e=es[eid]
        if seen(e['text']):continue
        k=e['wish']['turns'][-1]['kind'];to,ps=whom(soul,k,left(e,teachers,soul),kinds_of(es,teachers,soul)[1],1)
        return {'ok':True,'wish':{'id':eid,'text':e['text'],'kind':k,'to':to,'words':words(e,to)},'chosen_by':'judge','teacher_scores':ps}
    of_kind,of_topic=(dict((glad or {}).get(x) or {}) for x in ('kind','topic'))
    c=_select(es,soul,teachers,seen,*({x:min(0.0,v) for x,v in q.items()} for q in (of_kind,of_topic)));decided=None
    if c['id'] is not None and any(v>0 for q in (of_kind,of_topic) for v in q.values()):
        g=_select(es,soul,teachers,seen,of_kind,of_topic)
        if g['about']!=c['about'] and of_topic.get(g['about'],0.0)>0:decided={'topic':g['about'],'how_much':of_topic[g['about']]}
        elif g['kind']!=c['kind'] and of_kind.get(g['kind'],0.0)>0:decided={'kind':g['kind'],'how_much':of_kind[g['kind']]}
        if decided:c=g
    if c['id'] is None:return {'ok':True,'wish':None,'reason':c['why'],'reads_now':c['reads_now']}
    e=es[c['id']];k,t=c['kind'],c['about'];to,ps=whom(soul,k,left(e,teachers,soul),c['asked'],2 if not (e.get('wish') or {}).get('said') or (e.get('wish') or {}).get('came')==LEARNED else 1)
    return {'ok':True,'wish':{'id':c['id'],'text':e['text'],'kind':k,'about':t,'to':to,'words':words(e,to,fond_of(soul,t),(),decided),**({'glad':decided} if decided else {})},'chosen_by':'glad' if decided else 'score' if c['why']=='glad' else c['why'],'scores':c['scores'],'teacher_scores':ps,'topics':c['topics'],
            'kinds':{x:{y:q[y] for y in ('open','asked','learned','waited')} for x,q in c['kinds'].items()},'reads_now':c['reads_now']}

def _picks(data,teachers):
    """what it would wish for next among some entries, as it is now: a function of the entries"""
    from tukuyo_v977.whole_state import load_soul
    from . import feeling
    soul=feeling.as_it_feels(load_soul(data),feeling.unease(data));glad=feeling.glad_of(feeling.memories(data));seen={}
    def reads(t):
        if t not in seen:seen[t]=bool(growth.alone(data,t))
        return seen[t]
    return lambda es:pick(es,soul,teachers,reads,glad)

def _pick(data,o,teachers,p=None):
    from . import ahead
    return (p or _picks(data,teachers))(ahead.ready(o['entries'],teachers[0]) if len(teachers)==1 else o['entries'])

def asked_now(e,r,n,teachers,tests=(),ahead=(),checks=()):
    """the problem it asks about, marked: the wish waits. tests: what goes along with it, asked of a teacher who is the only one; ahead: what it asks ahead (r37); checks: lessons of another teacher (r40)"""
    q=e.setdefault('wish',{'turns':[],'said':{}})
    if q.get('came')==LEARNED:q['said']={}                       # taken back: it asks as if for the first time
    q['turns'].append({'seq':n,'kind':r['wish']['kind'],'to':r['wish']['to'],'of':len(teachers),**({'judge':True} if r['chosen_by']=='judge' else {}),**({'glad':r['wish']['glad']} if r['wish'].get('glad') else {}),**({'tests':[dict(x) for x in tests]} if len(teachers)==1 else {}),**({'ahead':[dict(x) for x in ahead]} if ahead else {}),**({'checks':[dict(x) for x in checks]} if checks else {})});q['came']=WAITING

def _fond(data,about):
    from tukuyo_v977.whole_state import load_soul
    return fond_of(load_soul(data),about)

def _waiting(es):return next(((k,e) for k,e in es.items() if (e.get('wish') or {}).get('came')==WAITING),None)

def _reviewing(es):return next(((k,e) for k,e in es.items() if (e.get('wish') or {}).get('review')),None)

def look(data,teachers):
    """what it would ask next, and whom; or the wish that waits for an answer (nothing changes)"""
    o=growth.Unread(data).load();v=_reviewing(o['entries']);w=_waiting(o['entries'])
    if v:return _review_said(*v)
    if w:return _again(data,*w)
    ts=names(teachers);_reopen(data,o,ts);p=_picks(data,ts);r=_pick(data,o,ts,p);return r if r['wish'] else _ahead_alone(data,o,ts,p) or _check(data,o,ts) or _review(data,o,ts) or r

def only_asks_again(data):
    """is what waits for an answer a review? then the answers of its problems are all there is to say"""
    return _reviewing(growth.Unread(data).load()['entries']) is not None

def _aim(data):
    """the topic it is gladdest of now: what it knows is asked about that (r37)"""
    from . import feeling
    q=feeling.glad_of(feeling.memories(data))['topic'];return max(q,key=q.get) if q and max(q.values())>0 else None

def _ahead_alone(data,o,teachers,p):
    """it looks closer at its only teacher, who said two things about one problem: before it wishes for more it asks ahead, answers only (ahead.py)"""
    if len(teachers)!=1:return None
    from . import trusting,own,ahead
    x=ahead.alone(o['entries'],teachers[0],lambda es:p(es)['wish'])
    if not x:return None
    eid,ids=x;n=int(o['next']);o['next']=n+1;e=o['entries'][eid];ja=growth.JA.search(o['entries'][ids[0]]['text'])
    e['wish']['review']={'seq':n,'kind':'ahead','to':list(teachers),'of':1,'review':True,'tests':trusting.tests(data,1,ja,own.individual(data) or '',n,about=_aim(data)),'ahead':[{'id':i,'text':o['entries'][i]['text']} for i in ids]};return _review_said(eid,e)

def _reopen(data,o,teachers):
    from . import doubting
    from tukuyo_v977.whole_state import load_soul
    return doubting.reopen(o['entries'],load_soul(data),teachers[0]) if len(teachers)==1 else []

def _weigher(data,o):
    """how far-fetched the calculation of a lesson is, from the reader it wrote for it (doubting.py)"""
    from . import doubting
    kept={}
    def f(i):
        if not kept:kept.update({x['name']:x.get('form') for x in S.Store(data).load()['entries']['active']})
        form=kept.get(o['entries'][i]['wish'].get('reader'));return doubting.weigh(o['entries'][i]['text'],form=form) if form else None
    return f

def _check(data,o,teachers):
    """nothing is left to ask for: the lessons of others who failed it, asked of this one (doubting.py); answers only"""
    if len(teachers)!=1:return None
    from . import trusting,own,feeling,doubting
    from tukuyo_v977.whole_state import load_soul
    x=doubting.alone(o['entries'],load_soul(data),teachers[0],feeling.need(feeling.unease(data)),_weigher(data,o))
    if not x:return None
    known,cs=x;eid=cs[0]['id'];n=int(o['next']);o['next']=n+1;e=o['entries'][eid]
    e['wish']['review']={'seq':n,'kind':'check','to':list(teachers),'of':1,'review':True,'tests':trusting.tests(data,known,growth.JA.search(e['text']),own.individual(data) or '',n,about=_aim(data)),'checks':cs};return _review_said(eid,e)

def _review(data,o,teachers):
    """nothing is left to ask for: the lessons of the only teacher it has not asked again (trusting.review); the ask waits in o"""
    if len(teachers)!=1:return None
    from . import trusting,own,feeling
    from tukuyo_v977.whole_state import load_soul
    x=trusting.review(o['entries'],load_soul(data),teachers[0],feeling.need(feeling.unease(data)))
    if not x:return None
    known,ls,eid=x;n=int(o['next']);o['next']=n+1;e=o['entries'][eid]
    e['wish']['review']={'seq':n,'kind':'review','to':list(teachers),'of':1,'review':True,'tests':trusting.tests(data,known,growth.JA.search(e['text']),own.individual(data) or '',n,about=_aim(data))+ls};return _review_said(eid,e)

LOOK='前に聞いた答えと、ちがう答えになった問題がありました。もうすこし、たしかめさせてください。';REVIEW='新しく聞きたいことは、いまはありません。前に教わったことを、もう一度たしかめさせてください。';CHECK='ほかの先生に教わったことを、たしかめさせてください。'
def _why_again(kind):return LOOK if kind=='ahead' else CHECK if kind=='check' else REVIEW
def _review_said(eid,e):
    from . import ahead
    t=e['wish']['review'];also=ahead.texts(t);to=t['to'];each=' '.join(f'（{i}）{x}' for i,x in enumerate(also,1))
    return {'ok':True,'waiting':True,'chosen_by':t['kind'],'wish':{'id':eid,'text':'','review':True,'kind':t['kind'],'to':to,'also':also,
            'words':{'ja':called(to[0])+'、'+_why_again(t['kind'])+f'答えだけでだいじょうぶです：{each}','en':f"{to[0]}: "+{'ahead':'I was told two different answers to one problem. May I ask a few more things first? ','check':'May I check what I was taught by somebody else? '}.get(t['kind'],'I have nothing new to ask for now. May I check again what I was taught? ')+"The answers are enough: "+' '.join(f'({i}) {x}' for i,x in enumerate(also,1))}}}

def _again(data,eid,e):
    t=e['wish']['turns'][-1]
    from tukuyo_v977.whole_state import load_soul
    from .topics import topic
    from .ahead import texts
    also=texts(t)
    return {'ok':True,'waiting':True,'wish':{'id':eid,'text':e['text'],'kind':t['kind'],'about':topic(e['text']),'to':t['to'],**({'also':also} if also else {}),**({'glad':t['glad']} if t.get('glad') else {}),'words':words(e,t['to'],fond_of(load_soul(data),topic(e['text'])),also,t.get('glad'))}}

def _together(data,fn,*a):
    return S._commit_live(fn,data,*a)

# ----------------------------------------------------------------------------- it asks
def ask(data,teachers):return _together(data,_ask,names(teachers))

def _ask(data,teachers):
    u=growth.Unread(data);o=u.load();w=_waiting(o['entries']);v=_reviewing(o['entries'])
    if v:return _review_said(*v)
    if w:return _again(data,*w)
    _reopen(data,o,teachers);p=_picks(data,teachers);r=_pick(data,o,teachers,p)
    if not r['wish']:
        v=_ahead_alone(data,o,teachers,p) or _check(data,o,teachers) or _review(data,o,teachers)
        if v:u._save(o)
        return v or r
    n=int(o['next']);o['next']=n+1;e=o['entries'][r['wish']['id']];also=[];more=[];old=[]
    if len(teachers)==1:
        from . import trusting,own,feeling,ahead,doubting
        from tukuyo_v977.whole_state import load_soul
        more=[{'id':i,'text':o['entries'][i]['text']} for i in ahead.also(o['entries'],teachers[0],r['wish']['id'],feeling.glad_of(feeling.memories(data)),lambda es:p(es)['wish'])]
        soul=load_soul(data);t=feeling.unease(data);need=feeling.need(t);due=trusting.due(o['entries'],feeling.as_it_feels(soul,t),teachers[0],need);x=trusting.again(o['entries'],teachers[0],need) if due==1 else None
        also=[x] if x else trusting.tests(data,due,growth.JA.search(e['text']),own.individual(data) or '',n,about=_aim(data))
        old=doubting.checks(o['entries'],soul,teachers[0],doubting.ALONG,_weigher(data,o))
    asked_now(e,r,n,teachers,also,more,old)
    if also or more or old:ts=ahead.texts(e['wish']['turns'][-1]);r['wish'].update(also=ts,words=words(e,r['wish']['to'],fond_of(soul,r['wish'].get('about')),ts,r['wish'].get('glad')))
    u._save(o)
    return {**r,'waiting':True}

# ----------------------------------------------------------------------------- what they say
def reply(x):
    """one teacher's reply as it is kept: {'answer', 'examples'}, {'cannot': True} or {} (they do not know)"""
    if not isinstance(x,dict):raise ValueError('REPLY')
    also={'also':[None if a is None else value(a) for a in x['also']][:MAX_EXAMPLES]} if isinstance(x.get('also'),list) else {}
    if x.get('cannot_be_told') is True:return {'cannot':True,**also}
    v=value(x['answer']) if x.get('answer') is not None else None
    if v is None:return also
    ex=x.get('examples') or []
    if not isinstance(ex,list) or any(not isinstance(i,dict) or not isinstance(i.get('text'),str) or not i['text'].strip() or len(i['text'])>MAX_TEXT for i in ex):raise ValueError('REPLY_EXAMPLES')
    ex=[{'text':' '.join(i['text'].split()),'answer':value(i.get('answer'))} for i in ex[:MAX_EXAMPLES]]
    return {'answer':v,**also,**({'examples':ex} if ex and all(i['answer'] is not None for i in ex) else {})}

def agreed(said,of):
    """what they agree on: an answer, CANNOT, or None. of: how many teachers it knew when it asked"""
    votes={}
    for t,r in said.items():
        v=CANNOT if r.get('cannot') else r.get('answer')
        if v is not None:votes.setdefault(v,[]).append(t)
    if not votes:return None,votes
    top=sorted(votes,key=lambda v:-len(votes[v]));n=len(votes[top[0]])
    if len(top)>1 and len(votes[top[1]])==n or n<2 and max(of,len(said))>1:return None,votes
    return top[0],votes

def heard(e,replies,soul,entries=None,need=None,sense=None,far=None):
    """what they said to the wish that waits, kept in the entry; what of it can be told already. Pure: returns
    {'what': the answer they agree on, CANNOT or None, 'votes', 'said_so': who said it, the most trusted first,
    'lived': what of it is lived whatever it learns, 'lesson': the counts if it learns nothing, 'theme', 'wrong': the
    only teacher was wrong about something it knows, 'contradicted': the lessons of which they say something else now}. entries: its whole record, for how that teacher did before; need: how many right answers in a row it wants now (feeling.need); sense: what finds a lesson odd (r38, sense.odd_lesson); far: what finds a lesson of one it has caught far-fetched (r40, doubting.far_lesson).
    'confirmed', 'contradicted_by_others': the lessons of other teachers it asked this one about"""
    from tukuyo_v977.whole_state import trust_record
    from tukuyo_v1022.lesson_outcome import relation
    if isinstance(replies,dict):replies=[replies]
    from . import trusting,doubting
    from .topics import topic,theme
    q=e['wish'];turn=q['turns'][-1];kind=turn['kind'];got={};th=theme(THEME,topic(e['text']))+'@'+kind       # what it lived, and what it was about
    for x in replies or []:
        t=' '.join(str(x.get('teacher') or '').split()) if isinstance(x,dict) else ''
        t=t or (turn['to'][0] if len(turn['to'])==1 else '')
        if t not in turn['to']:raise ValueError('NOT_ASKED:'+t[:60])
        if t in got:raise ValueError('REPLIED_TWICE:'+t[:60])
        got[t]=reply(x)
    for t in turn['to']:q['said'][t]=got.get(t) or {}            # who says nothing does not know
    what,votes=agreed(q['said'],turn['of']);lived=[];said_so=[];wrong=False;confirmed=others=();more=[];alone=turn['of']==1 and len(q['said'])==1
    c={'problems':1,'right_before':0,'held_before':0,'wrong_before':0,'newly_right':0,'still_not':1}
    if turn['of']==1:                                            # one was asked: how they did with what went along, even when somebody else had said something of this problem before (r40: until r39 that was not looked at)
        es=entries if entries is not None else {'':e};believed,wrong,lived=trusting.judge(es,turn,q['said'][turn['to'][0]],soul,need or trusting.NEED);confirmed,others,more=doubting.judged(es,soul,turn,believed)
    if alone:
        k=len(lived);two=_two_answers(e,turn,what,soul,lived,entries if entries is not None else {'':e});odd=not two and _odd(e,turn,what,soul,lived,k,sense)
        if what is not None and (not believed or two or odd):what=None;q['came']=NOT_BELIEVED;q['said']={}
        elif what not in (None,CANNOT) and far is not None and not any(t.get('let_go') for t in q['turns']) and doubting.noticed(es,turn['to'][0]) and (z:=far(e['text'],what,q['said'][turn['to'][0]].get('examples') or [])):
            turn['doubted']=True;q['weighed']=z;q['doubt']={'of':turn['to'][0],'answer':what};what=None;q['came']=IN_DOUBT;q['said']={}
        elif what is None:q['came']='nobody_knows'
    lived+=more
    if what is None:
        if not alone:q['came']='disagree' if len(votes)>1 else 'one_word' if votes else 'nobody_knows'
    else:
        doubting.anew(q)
        if alone:turn['alone']=True;lived+=doubting.settled(e,turn['to'][0],what)      # learned, or closed, on one teacher's word
        said_so=sorted(votes[what],key=lambda t:(-trusting.lesson_trust(soul,relation(t)),list(q['said']).index(t)))
        if len(said_so)>1:                                       # two of them: who was right can be told
            for t,r in q['said'].items():
                if r.get('judged') or not any(t in v for v in votes.values()):continue      # each word is judged once
                r['judged']=True
                lived.append(('parent_help',0.4,0.2,th,relation(t)) if t in votes[what] else ('parent_error',-0.3,0.2,th,relation(t)))
        if what==CANNOT:q['came']=CANNOT;c.update({'held_before':1,'still_not':0})
        else:q['came']='no_examples'
    return {'what':what,'votes':votes,'said_so':said_so,'lived':lived,'lesson':c,'theme':th,'wrong':wrong,**({'confirmed':confirmed,'contradicted_by_others':others} if turn.get('checks') else {}),'contradicted':[x['again'] for x in turn.get('tests') or [] if x.get('again') and x.get('right') is False]}

def _odd(e,turn,what,soul,lived,k,sense):
    """is what they teach odd, by what it reads by itself (r38, sense.py)? Kept in the turn; when it is, True. Once: it asks again, and
    nobody is blamed. The same problem once more: they insist on it; it does not learn it from them alone, and lives both times
    they said it. k: what was lived before the two answers were compared"""
    from .ahead import odd
    if sense is None or what in (None,CANNOT) or any(t.get('odd') and t.get('let_go') for t in e['wish']['turns']):return False
    t=turn['to'][0];z=sense(e['text'],what,(e['wish']['said'].get(t) or {}).get('examples') or [])
    if not z:return False
    turn['odd']=z;lived[k:]=[]                                   # the same as before is no merit here
    if odd(e,t)<2:return True
    from tukuyo_v977.whole_state import trust_record,_apply_experience_mutation
    from tukuyo_v1022.lesson_outcome import relation,LAW
    z=soul;rel=relation(t)
    for x in lived:z=_apply_experience_mutation(z,*x,law=LAW)
    for _ in range(2):lived.append(('parent_error',-0.3,round(max(0.2,trust_record(z,rel)),6),THEME+'@odd',rel));z=_apply_experience_mutation(z,*lived[-1],law=LAW)
    return True

def _two_answers(e,turn,what,soul,lived,entries):
    """what they say now against what they said when it was asked ahead (r37): kept in the turn; when it is another answer, True, and it is lived"""
    from . import ahead
    a=ahead.said(e,turn['to'][0])
    if a is None or what is None:return False
    looked=ahead.closer(entries,turn['to'][0]);e.pop('ahead')
    if a['said'] is None:return False                            # they did not know then
    same=what!=CANNOT and S._same(a['said'],what);turn['two_answers']={'before':a['said'],'now':None if what==CANNOT else what,'same':bool(same)}
    from tukuyo_v977.whole_state import trust_record,_apply_experience_mutation
    from tukuyo_v1022.lesson_outcome import relation,LAW
    from .trusting import AGAIN
    z=soul;rel=relation(turn['to'][0])
    if same:turn['again']=turn['seq'];lived.append(('parent_help',0.4,0.2,THEME+AGAIN,rel));return False      # said the same twice, as a lesson asked again (trusting.judge)
    if not looked and ahead.differed(e,turn['to'][0])<2:return True      # once: anybody may slip; it looks closer, and nobody is blamed
    for x in lived:z=_apply_experience_mutation(z,*x,law=LAW)
    lived.append(('parent_error',-0.3,round(max(0.2,trust_record(z,rel)),6),THEME+AGAIN,rel));return True

def felt(h,kind,who,came):
    """the experiences of one ask: whom it can trust, and what the lesson changed; or that it held back"""
    from tukuyo_v1022.lesson_outcome import experiences
    if came=='disagree':return h['lived']+[('honesty',0.5,0.3,THEME+'@'+kind,'')]        # as when its parents disagree
    return h['lived']+[(k,v,i,h['theme'] if k=='learning' else th,r) for k,v,i,th,r in experiences(h['lesson'],who)]

def take(data,replies):return _together(data,_take,replies)

def _take(data,replies):
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import load_soul
    from .topics import topic
    from . import feeling,ahead,sense,doubting
    u=growth.Unread(data);o=u.load();w=_waiting(o['entries']);v=_reviewing(o['entries'])
    if v:return _take_review(data,u,o,*v,replies)
    if not w:raise ValueError('NOTHING_WAS_ASKED')
    eid,e=w;q=e['wish'];turn=q['turns'][-1];kind=turn['kind'];h=heard(e,replies,load_soul(data),o['entries'],feeling.need(feeling.unease(data)),sense.odd_lesson,doubting.far_lesson);what=h['what'];learned=None;who=(h['said_so'] or turn['to'])[0]
    given_up=_give_up(data,u,o,turn['to'][0],h['wrong'],h['contradicted'],h.get('contradicted_by_others') or ());aside=_put_aside(data,u,o,turn['to'])
    if what not in (None,CANNOT):
        for t in [t for t in h['said_so'] if q['said'][t].get('examples')]:
            who=t;lesson=[{'text':e['text'],'answer':what}]+[x for x in q['said'][t]['examples'] if x['text']!=e['text']]
            learned,h['lesson']=_learn(data,lesson,t);maybe_crash('wish:after_learning')
            if learned.get('decision')=='adopted':break
    if what is not None:_settle(data,eid,learned,what,who)
    came=growth.Unread(data).load()['entries'][eid]['wish']['came'];lived=felt(h,kind,who,came)
    doubt=_live(data,lived,turn['to'][0],eid if came==LEARNED else None)
    return {'ok':True,**({'doubt':doubt} if doubt else {}),'wish':{'id':eid,'text':e['text'],'kind':kind,'about':topic(e['text']),'to':turn['to']},'came':came,'agreed':what,'teacher':who,'votes':h['votes'],
            **({'learned':{k:learned[k] for k in ('decision','reason','reasons','expression') if learned.get(k)}} if learned else {}),
            **({'tests':_tests_said(turn)} if turn.get('tests') else {}),**({'odd':{**turn['odd'],'times_said':ahead.odd(o['entries'][eid],turn['to'][0])}} if turn.get('odd') else {}),**({'two_answers':{**turn['two_answers'],'times':ahead.differed(o['entries'][eid],turn['to'][0])}} if (turn.get('two_answers') or {}).get('same') is False else {}),**_what_came_of_checks(o['entries'],turn),**({'put_aside':aside} if aside else {}),**({'given_up':len(given_up)} if given_up else {}),**({'contradicted':len(h['contradicted'])} if h['contradicted'] else {}),
            'lesson':h['lesson'],'reached_the_soul':[{'kind':k,'valence':v,'importance':i,'relation':r} for k,v,i,_,r in lived]}

def _tests_said(turn):return [{k:x.get(k) for k in ('text','answer','said','right')}|({'again':True} if x.get('again') else {}) for x in turn['tests']]

def _what_came_of_checks(entries,turn):
    from .doubting import came_of
    c=came_of(entries,turn);return {'checked':c} if c else {}

def _put_aside(data,u,o,to):
    """a lone teacher it has caught: what it learned from them that is far-fetched is not used any more (doubting.py). The problems"""
    from . import doubting
    if len(to)!=1 or not doubting.noticed(o['entries'],to[0]):return []
    es=o['entries'];ids=doubting.lessons(es,to[0]);w=_weigher(data,o);out=doubting.put_aside(es,to[0],{i:es[i]['wish']['weighed'] if 'weighed' in es[i]['wish'] else w(i) for i in ids})
    if ids:u._save(o)
    for name in out:
        if name:S.take_back(data,name,'IN_DOUBT')
    return [es[i]['text'] for i in ids if es[i]['wish'].get('came')==IN_DOUBT]

def _give_up(data,u,o,teacher,wrong,contradicted,by_others=()):
    """what this teacher taught and it gives up, kept with the record of what they said: [(reader, why)]"""
    from tukuyo_common.atomic_fs import maybe_crash
    out=[(x,'THE_TEACHER_WAS_WRONG_ABOUT_WHAT_IT_KNOWS') for x in (_mark_given_up(o['entries'],teacher) if wrong else [])]
    out+=[(x,'THE_TEACHER_SAID_ANOTHER_ANSWER_LATER') for x in (_mark_given_up(o['entries'],teacher,contradicted) if contradicted else [])]
    from . import doubting
    out+=[(x,'ANOTHER_TEACHER_SAID_ANOTHER_ANSWER') for x in doubting.give_up(o['entries'],by_others,teacher)]
    u._save(o);maybe_crash('wish:after_reply')
    for name,because in out:
        if name:S.take_back(data,name,because)
        maybe_crash('wish:after_giving_up')
    return out

def _live(data,lived,teacher,about=None):
    """the experiences of an ask, lived; what became of its doubt about this teacher (soul laws 7 and 8), or None"""
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import load_soul
    from tukuyo_v978.heart_loop import process_experience
    # a lesson is what a teacher said; that two of them agree, or do not, is what comparing them established
    from tukuyo_v1022.lesson_outcome import relation,LAW
    rel=relation(teacher);open_=rel in (load_soul(data).get('doubts') or {})
    for x in lived:process_experience(data,*x,law=LAW,origin='teacher' if x[0]=='learning' or x[4].startswith('self:') else 'checked',about=[about] if about and x[0]=='learning' else None);maybe_crash('wish:after_experience')
    from .looking_again import look
    look(data)                                                   # r41: a lesson given up now is no gain any more
    z=load_soul(data);now=rel in (z.get('doubts') or {});return None if open_==now else 'new' if now else 'betrayed' if any(x.get('kind')=='betrayal' and x.get('relation')==rel for x in z['scars']) else 'gone'

def _take_review(data,u,o,eid,e,replies):
    """what the only teacher says now to the lessons it asks about again, and to what it knows"""
    from . import trusting
    from tukuyo_v977.whole_state import load_soul
    q=e['wish'];turn=q.pop('review');t=turn['to'][0]
    if isinstance(replies,dict):replies=[replies]
    if any(' '.join(str(x.get('teacher') or t).split())!=t for x in replies or []) or len(replies or [])>1:raise ValueError('NOT_ASKED')
    q.setdefault('reviews',[]).append(turn)
    from . import doubting
    z=load_soul(data);believed,wrong,lived=trusting.judge(o['entries'],turn,reply(replies[0]) if replies else {},z);_,others,more=doubting.judged(o['entries'],z,turn,believed);lived+=more;other=[x['again'] for x in turn['tests'] if x.get('again') and x.get('right') is False]
    given_up=_give_up(data,u,o,t,wrong,other,others);doubt=_live(data,lived,t)
    return {'ok':True,**({'doubt':doubt} if doubt else {}),'wish':{'id':eid,'text':'','review':True,'kind':turn['kind'],'to':turn['to']},'came':ASKED_AGAIN,'agreed':None,'teacher':t,'votes':{},'tests':_tests_said(turn),
            **_what_came_of_checks(o['entries'],turn),**({'given_up':len(given_up)} if given_up else {}),**({'contradicted':len(other)} if other else {}),'reached_the_soul':[{'kind':k,'valence':v,'importance':i,'relation':r} for k,v,i,_,r in lived]}

def _mark_given_up(entries,teacher,only=None):
    """the only teacher was wrong about something it knows: what it learned, or let be, on their word alone since they were
    last right is open again; only: these lessons are, whenever they were. Returns the readers to take back"""
    from . import trusting
    last=trusting.standing(entries,teacher)['last_right'];out=[]
    for i,e in entries.items():
        q=e.get('wish') or {};t=(q.get('turns') or [{}])[-1]
        if t.get('alone') and t['to']==[teacher] and (t['seq']>last if only is None else i in only) and q.get('came') in (LEARNED,CANNOT):
            if q['came']==LEARNED:out.append(q.get('reader'))
            q['came']=NOT_BELIEVED;q['said']={};q.pop('reader',None);t['given_up']=True
    return out

def _learn(data,lesson,teacher):
    """it writes a reader from the lesson; what became of it, and how many of its problems it reads now"""
    from . import taught
    read=lambda:[(growth.alone(data,x['text']) or (None,))[0] for x in lesson]
    before=read();r=taught.learn(data,lesson,note='asked '+teacher[:80]);after=read() if r.get('decision')=='adopted' else before
    c={'problems':len(lesson),'right_before':0,'held_before':0,'wrong_before':0,'newly_right':0,'still_not':0}
    for x,b,a in zip(lesson,before,after):
        ok=lambda y:y is not None and S._same(y,x['answer'])
        if ok(b):c['right_before']+=1
        else:c['wrong_before']+=b is not None;c['newly_right']+=ok(a);c['still_not']+=not ok(a)
    return r,c

def _settle(data,eid,learned,what,teacher):
    """the problem and the examples it was taught, marked: read now (taught by), or not to be asked about"""
    u=growth.Unread(data);o=u.load();es=o['entries'];q=es[eid]['wish'];ex=[x for r in q['said'].values() for x in r.get('examples') or []];marks=[]
    ok=bool(learned) and learned.get('decision')=='adopted'
    if ok:marks=[[eid,'self',what,[teacher]]]
    for x in ex:
        k=u.entry_id(x['text']);y=es.get(k)
        if y is None or y.get('grown') or k==eid:continue
        if ok:marks.append([k,'self',x['answer'],[teacher]])
        if 'wish' not in y and y.get('first',0)>q['turns'][-1]['seq']:y['wish']={'turns':[],'said':{},'came':TAUGHT}     # met in this lesson only
    # what it reads now, read through the whole of its reading and not only by the new reader
    marks=[m for m in marks if (a:=growth.alone(data,es[m[0]]['text'])) and S._same(a[0],m[2])]
    if ok and any(m[0]==eid for m in marks):q['came']=LEARNED;q['reader']='taught-'+str(learned.get('source_sha256'))[:16]
    elif learned:q['came']='not_learned';q['why_not']=str(learned.get('reason') or ','.join(learned.get('reasons') or []) or 'DOES_NOT_READ_IT')[:160]
    if q['came'] in CLOSED:                                      # settled: how many examples there were is enough
        for r in q['said'].values():
            if 'examples' in r:r['examples']=len(r['examples'])
    u._save(o);growth.grow(data,marks)

# ----------------------------------------------------------------------------- a person as the teacher
def said(teacher='',answer=None,examples=(),cannot=False,unknown=False,also=()):
    """one teacher's reply from the words of a person; an example is 'problem = answer'"""
    x={'teacher':teacher,**({'also':[None if a in (None,'','わからない') else a for a in also]} if also else {})}
    if unknown:return [x]
    if cannot:return [{**x,'cannot_be_told':True}]
    ex=[]
    for t in examples or []:
        a,eq,b=str(t).replace('＝','=').rpartition('=')
        if not eq or not a.strip() or value(b) is None:raise ValueError('EXAMPLE:'+str(t)[:80])
        ex.append({'text':a.strip(),'answer':b.strip()})
    if value(answer) is None:raise ValueError('ANSWER')
    return [{**x,'answer':answer,'examples':ex}]

def a_problem(text):
    """is this, said in the conversation, a problem? two amounts or more, and it asks for one"""
    from .numbers import find
    return len(find(text))>1 and bool(re.search(r'\bhow (?:many|much|far|long|old|tall)\b|\bwhat (?:is|was|are|were)\b|何|なん|いくつ|いくら|どれだけ|どのくらい|どれくらい',text,re.I)) and bool(re.search(r'[?？]|[かの][。]?\s*$',text))

def met(data,text):
    """a problem met in the conversation that nothing answered: it tries it with all its readings and, when it cannot
    read it, keeps it as one to ask about; what it says, or None when this is no problem"""
    if not a_problem(text):return None
    from . import api,life
    from tukuyo_v977.whole_state import sync
    r=api.solve(text,llm='off',data=data);life.record(data,r,text);sync(data)
    if r.get('answer') is not None:return str(r['answer'])+(str(r.get('unit') or '') if growth.JA.search(text) else ' '+str(r.get('unit') or '')).rstrip()
    kept=growth.Unread(data).load()['entries'].get(growth.Unread.entry_id(text))
    return 'この問題は、まだひとりでは答えられません。'+('「/ねだる」と入れてもらえれば、教えてもらって覚えます。' if kept and not growth.not_to_be_told(kept) else '')

CAME={'asked_again':'ありがとう。前に教わったことを、たしかめました。','learned':'ありがとう。この言い方を読めるようになりました。','cannot_be_told':'答えが決まらない問題だったのですね。控えておいてよかったです。もう聞きません。',
      'no_examples':'ありがとう。答えはわかりました。読み方は、例がないとまだわかりません。','nobody_knows':'わかりました。また別のときに考えます。',
      'not_believed':'ありがとう。でも、この答えはまだ覚えないでおきます。',IN_DOUBT:'ありがとう。でも、教わった計算が、問題の言葉と合わない気がします。ほかの人に聞くまで、覚えないでおきます。それでも合っているなら、「4」で、もう一度教えられるようにしてください。',
      'one_word':'ありがとう。ほかの先生にも聞いてから、覚えます。','disagree':'先生どうしで答えが違いました。まだ覚えないでおきます。','not_learned':'ありがとう。でも、この例からは読み方をひとつに決められませんでした。'}
# what a person writes for an answer that is not told, or not known
NOT_TOLD=('決まらない','決まりません','決められない','きまらない','答えが決まらない');NOT_KNOWN=('わからない','わかりません','分からない','分かりません','知らない','しらない','?','？')
def written(x):
    """the number in an answer as a person writes it ('14こ', '１４個です', '1,400円', '答えは14'); None when there is none, or more than one"""
    from .numbers import find
    t=' '.join(unicodedata.normalize('NFKC',str(x)).split()).strip('。.、,!！ ')
    v=value(t)
    if v is not None:return v
    if re.search('マイナス|あまり|余り',t):return None           # a sign or a rest in words: it asks again
    ns=find(t);return str(ns[0].value) if len(ns)==1 else None

# why three examples do not make a way of reading, said to a person (taught.why_not)
WHY_NOT={'THREE_EXAMPLES_NEEDED':'例がもう少しいります。答えを教えてもらった問題のほかに、2つ以上おねがいします。','THE_SAME_EXAMPLE_TWICE':'同じ文が2回あります。数をかえてください。',
         'NOT_ONE_LANGUAGE':'問題と例で、言葉（日本語・英語）がちがいます。','NOT_THE_SAME_AMOUNTS':'出てくる数の個数が、問題とちがう例があります。文はそのままで、数や名前だけをかえてください。',
         'NOT_ONE_WORDING':'言い方がちがう例があります。文はそのままで、数や名前だけをかえてください。','A_PLACE_IS_EMPTY_IN_AN_EXAMPLE':'言葉がぬけている例があります。文はそのままで、数や名前だけをかえてください。',
         'NO_EXPRESSION_GIVES_THE_ANSWERS':'どの例にも合う計算が、わたしには見つかりません。答えをたしかめてください。合っているなら、わたしにはまだむずかしい計算です。','AMBIGUOUS_MEANING':'合う計算がいくつもあって、ひとつに決められません。もっとちがう数の例を足してください。',
         'ANOTHER_RULE_FITS':'数のくみ合わせがかたよっていて、ちがう計算でも、ぜんぶの答えに合ってしまいます。','DOES_NOT_CARRY_OVER':'もうひとつ例があると、たしかめられます。','ANOTHER_ANSWER_WITHOUT_THE_EXAMPLE':'ほかの例と計算が合わない例があります。答えをたしかめてください。'}

def _number(hear,say,prompt,blank=None):
    """a number a person writes at this prompt: asked again until it can be read. NOT_TOLD, NOT_KNOWN: their first word; nothing: blank"""
    while True:
        x=hear(prompt).strip();t=x.strip('。.、 ')
        if not t:return blank
        if t in NOT_TOLD:return NOT_TOLD[0]
        if t in NOT_KNOWN:return NOT_KNOWN[0]
        v=written(x)
        if v is not None:
            if v!=value(x):say(f'{v} と受けとりました。')
            return v
        say('数が読みとれませんでした。数だけで書いてください（れい：14）。')

def why_odd(z):
    """what is odd about it, said to a person"""
    most='いちばん大きい数より大きくなったことがありません' if z['most']<=1 else f"いちばん大きい数の {-int(-z['most']//1)} 倍より大きくなったことがありません";seen=f"自分で読めた、にた問題（{z['seen']}問）では、答えが{most}。"
    if z.get('amounts'):return f"教わった計算を、もっと大きい数（{'、'.join(z['amounts'])}）で考えてみると、{z['answer']} になってしまいます。{seen}"
    return f"「{z['text']}」の答えが {z['answer']} なのは、変な気がします。{seen}"

def _lesson_no(data,text):
    """how often this problem was asked about: another time it makes other problems, and the same ones when the screen was closed in between"""
    e=growth.Unread(data).load()['entries'].get(growth.Unread.entry_id(' '.join(text.split()))) or {};return len((e.get('wish') or {}).get('turns') or [])
MADE='この答え > ';WRITES=('書く','かく','自分で書く','じぶんで書く')      # the prompt under a problem it made; the person would write the examples
class _Writes(Exception):pass                                     # with the answer to the problem itself, as it is now
def _made(hear,say,text,answer,seed=0):
    """r39: it makes problems like this one, and the person only answers. (the answer, the examples, why no way of reading was found); _Writes: they would write them"""
    from .making import lesson
    text=' '.join(text.split());now=answer;asked=0
    def number(prompt):
        def typed(p):
            x=hear(p)
            if x.strip(' 　。') in WRITES:raise _Writes(now)
            return x
        v=_number(typed,say,prompt);return None if v in (None,NOT_TOLD[0],NOT_KNOWN[0]) else v
    def ask(t):
        nonlocal asked
        say('もうひとつ、おねがいします。' if asked else 'わたしが、にた問題を作ってみます。答えだけ教えてください（おかしな問題なら「決まらない」、自分で例を書くなら「書く」）。');asked+=1;say('「'+t+'」');return number(MADE)
    def look(t,a):
        nonlocal now
        say(f'「{t}」の答えは {a} と聞きました。'+('ほかの答えと、計算が合いません。' if asked else 'その答えになる計算が、わたしには見つかりません。')+'合っていますか（はい／なおす）。');x=hear('> ').strip()
        if x.startswith(('なお','直','いいえ','no','n')):say('では、答えをもう一度おねがいします。');a=number('答え > ')
        else:a=written(x) if x[:1].isdigit() else None           # they may write it at once
        if a is not None and t==text:now=a
        return a
    z=lesson(text,answer,ask,look,seed);return z['answer'],[f"{e['text']} = {e['answer']}" for e in z['examples']],z['why']

def _taught_by_hand(hear,say,text,answer,seed=0):
    """a lesson at the screen: it makes the examples and they answer (r39), or they write them; what it finds odd is put to the person
    at once: a slip of the pen is put right before it is said (r38). (answer, examples, why no way of reading was found)"""
    from .sense import odd_lesson
    sure=False;writes=False
    def back(z):
        """it stays as it is: True; else they would put it right"""
        say(why_odd(z)+'このままでいいですか（はい／なおす）。')
        if not hear('> ').strip().startswith(('なお','直','いいえ','no','n')):return True
        say('では、答えから、もう一度書いてください。');return False
    while True:
        z=not sure and odd_lesson(text,answer)
        if z:
            sure=back(z)
            if not sure:
                a=_number(hear,say,'答え > ')
                if a in (None,NOT_TOLD[0],NOT_KNOWN[0]):return answer,[],None
                answer=a;continue
        if not writes:
            try:answer,ex,why=_made(hear,say,text,answer,seed);writes=why in ('NO_AMOUNT_TO_CHANGE','NOT_ANSWERED','NOTHING_MORE_TO_ASK')
            except _Writes as e:answer,=e.args;writes=True
        if writes:ex,why=_examples(hear,say,text,answer)
        z=odd_lesson(text,answer,[{'text':t.strip(),'answer':b.strip()} for t,_,b in (x.rpartition('=') for x in ex)])
        if not z or sure or back(z):return answer,ex,why
        a=_number(hear,say,'答え > ')
        if a in (None,NOT_TOLD[0],NOT_KNOWN[0]):return answer,ex,why
        answer=a

def _examples(hear,say,text,answer):
    """the examples a person gives, line by line; when no way of reading can be found in them it says why, and they can add to them"""
    from .taught import why_not
    say('同じ言い方の例を、1行に1つ「問題 = 答え」で書いてください（文はそのままで、数や名前だけをかえます。空の行で終わり）。');ex=[];told=None
    while True:
        while len(ex)<MAX_EXAMPLES:
            x=hear('例 > ').strip()
            if not x:break
            if x in ('やりなおす','やり直す'):ex=[];say('例を、はじめから書いてください。');continue
            t,eq,b=x.replace('＝','=').rpartition('=')
            v=written(b) if eq and t.strip() else None
            if v is None:
                v=_number(hear,say,'その答え > ')
                if v in (None,NOT_TOLD[0],NOT_KNOWN[0]):say('この例は使わないでおきます。');continue
                t=x if not eq or not t.strip() else t
            ex.append((t.strip(),v))
        why=why_not([{'text':text,'answer':answer}]+[{'text':t,'answer':v} for t,v in ex]) if ex else None
        if why is None or why==told and len(ex)==n or len(ex)>=MAX_EXAMPLES:return [f'{t} = {v}' for t,v in ex],why
        if why=='ANOTHER_RULE_FITS':                               # r46: it makes the problem that would tell, and asks
            from .taught import _would_tell
            q=_would_tell([{'text':text,'answer':answer}]+[{'text':t,'answer':v} for t,v in ex])
            if q:
                say(WHY_NOT[why]+'わたしの考えがまちがっていたら、答えが変わる問題を作りました。これの答えを教えてください。');say('「'+q+'」');v=_number(hear,say,'この答え > ')
                if v not in (None,NOT_TOLD[0],NOT_KNOWN[0]):ex.append((q,v));n=len(ex);told=None;why=why_not([{'text':text,'answer':answer}]+[{'text':t,'answer':v} for t,v in ex])
                if why is None:return [f'{t} = {v}' for t,v in ex],None
        told=why;n=len(ex)
        say('この例からは、まだ読み方を決められません。'+WHY_NOT.get(why,'文はそのままで、数や名前だけをかえた例にしてください。')+'例を足すか、「やりなおす」と書いてください（空の行で、このまま終わり）。')

def talk(data,hear,say,who=None):
    """/ねだる in the conversation: it asks, the person answers line by line: {'said': its last word, 'took': what take gave or
    None, 'typed': what it understood of what the person wrote, 'wish'}. who: the person who teaches now; else those it has asked"""
    r=ask(data,known(data,[who] if who else ()))
    if not r.get('wish'):return {'said':'いま、教えてほしい問題はありません。','took':None,'typed':None,'wish':None}
    to=r['wish']['to'];tests=r['wish'].get('also') or [];replies=[];typed=[];why=None
    from . import feeling
    em=feeling.now(data)
    if em['threat']>=feeling.A_LITTLE:say(feeling.words(em)[0]+'です。たしかめながら聞きます。')      # r35: how it is changes how it asks, so it says so
    def answers():
        also=[]
        for i,x in enumerate(tests,1):
            say(f'（{i}）{x}');v=_number(hear,say,'答え > ');also.append('' if v in (NOT_TOLD[0],NOT_KNOWN[0],None) else v)
        return also
    if r['wish'].get('review'):
        say(f"{called(to[0])}、{_why_again(r['wish']['kind'])}答えだけでだいじょうぶです（わからないなら、空のまま）。")
        also=answers();typed=[{'teacher':to[0],'also':also}];return _talked(data,r,[{'teacher':to[0],'also':[a or None for a in also]}],typed,None)
    say(f"{'、'.join(map(called,to))}、この問題がひとりでは読めませんでした。{because(_fond(data,r['wish'].get('about')),r['wish'].get('glad'))[0]}")
    say('「'+r['wish']['text']+'」');say('答えを教えてください。つぎに、わたしがにた問題をいくつか作るので、その答えも教えてください。'+(f'そのあとで、ほかの問題の答えも{len(tests)}つ聞きます。' if tests else ''))
    for t in to:
        say((f'{called(t)}の' if len(to)>1 else '')+'答えを書いてください（決まらないなら「決まらない」、わからないなら「わからない」、あとにするなら空のまま）。')
        a=_number(hear,say,'答え > ');ex=[]
        if a is None:return {'said':'わかりました。教えてもらえるまで待っています。','took':None,'typed':None,'wish':r['wish']}
        cannot,unknown=a==NOT_TOLD[0],a==NOT_KNOWN[0]
        if not cannot and not unknown:a,ex,why=_taught_by_hand(hear,say,r['wish']['text'],a,_lesson_no(data,r['wish']['text']))
        also=answers()
        replies+=said(t,None if cannot or unknown else a,ex,cannot,unknown,also);typed.append({'teacher':t,'answer':a,'examples':ex,'also':also})
    return _talked(data,r,replies,typed,why)

def _said_of_checks(got):
    """what came of asking this teacher about the lessons of another, and what it does not use any more (doubting.py)"""
    out='';now=called(got['teacher'])
    for x in got.get('checked') or []:
        if x.get('disputed'):out+=f"「{x['text']}」の答えは、{called(x['of'])}には {x['was']}、{now}には {x['said']} と教わりました。どちらが正しいか、わたしには分からないので、いまは前のままにしておきます。"
        elif x.get('kept'):out+=f"「{x['text']}」の答えは、{called(x['of'])}には {x['was']}、{now}には {x['said']} と教わりました。わたしには、{called(x['of'])}のほうが合っていると思えるので、前のままにしておきます。"
        elif not x['same']:out+=f"「{x['text']}」の答えは、{called(x['of'])}には {x['was']} と教わりましたが、{now}には {x['said']} と教わりました。{called(x['of'])}に教わったほうは、もう使いません。"
    n=sum(x['same'] for x in got.get('checked') or [])
    if n:out+=f'ほかの先生に教わったこと{n}つは、答えが同じでした。'
    if got.get('put_aside'):out+=f"前に教わったことのうち{len(got['put_aside'])}つは、計算が問題の言葉と合わない気がするので、ほかの人に聞くまで、使わないでおきます。"
    return out

def _talked(data,r,replies,typed,why):
    """what the person said, taken; and what it says to it"""
    got=take(data,replies)
    from tukuyo_v977.whole_state import sync
    sync(data);out=CAME.get(got['came'],got['came'])
    if got['came']=='no_examples' and why:out='ありがとう。答えはわかりました。'
    if got['came'] in ('not_learned','no_examples') and why:out+=WHY_NOT.get(why,'でも、この言い方の読み方は、わたしにはまだ書けません。')
    if got['came']==NOT_BELIEVED and any(x.get('right') is None for x in got.get('tests') or []):out+='いっしょに聞いた問題の答えも教えてもらえたら、覚えます。'
    if got.get('odd'):out+=why_odd(got['odd'])+('2回聞いても変だと思うので、この問題は、ここでは覚えないでおきます。それでも合っているなら、「4」で、もう一度教えられるようにしてください。' if got['odd']['times_said']>1 else 'もう一度聞くまで、覚えないでおきます。')
    if got.get('two_answers'):
        z=got['two_answers'];now='「決まらない」' if z['now'] is None else z['now'];out+=f"「{got['wish']['text']}」の答えは、前は {z['before']} と聞きましたが、今は {now} でした。"+('2回ちがったので、この問題は、もう聞かないでおきます。' if z['times']>1 else 'どちらか分からないので、もう一度聞いてから覚えます。')
    for x in got.get('tests') or []:
        if x['right'] is False:out+=f"「{x['text']}」の答えは、前は {x['answer']} と教わりましたが、今は {x['said']} でした。どちらか分からないので、もう一度教わるまで使わないでおきます。" if x.get('again') else f"「{x['text']}」の答えは、わたしは {x['answer']} だと思います。"
    out+={'new':'いつもは合っているので、めずらしいですね。もう少し確かめさせてください。','gone':'この前は違っていましたが、そのあとは合っていたので、また信じます。'}.get(got.get('doubt'),'')
    out+=_said_of_checks(got);more=got.get('given_up',0)-got.get('contradicted',0)-sum(not x['same'] and not x.get('disputed') and not x.get('kept') for x in got.get('checked') or [])
    if more>0:out+=f"この前から教わったこと{more}つは、もう一度たしかめるまで使わないでおきます。"
    return {'said':out,'took':got,'typed':typed,'wish':r['wish']}

def conversation(data,hear,say):
    """/ねだる in the conversation; returns its last word"""
    return talk(data,hear,say)['said']

def not_yet(entries):
    """what a teacher tried to teach it, and it did not learn: problems it would not ask about again"""
    return [i for i,e in entries.items() if not e.get('grown') and (e.get('wish') or {}).get('came') in ('not_learned','no_examples','nobody_knows') and (e['wish'].get('turns') or [{}])[-1].get('of')==1 or (e.get('wish') or {}).get('came')==IN_DOUBT or _twice(e)]

def _twice(e):
    from .ahead import differed
    t=((e.get('wish') or {}).get('turns') or [{}])[-1];return not e.get('grown') and t.get('of')==1 and differed(e,t['to'][0])>1

def once_more(data):
    """the only teacher would like to try again: these are open again, as if not believed. How many"""
    def _open(data):
        u=growth.Unread(data);o=u.load();ids=not_yet(o['entries'])
        for i in ids:
            o['entries'][i]['wish'].update(came=NOT_BELIEVED,said={});o['entries'][i]['wish'].pop('doubt',None)
            for t in o['entries'][i]['wish']['turns']:
                if t.get('two_answers') or t.get('odd') or t.get('doubted'):t['let_go']=True
        if ids:u._save(o)
        return {'ok':True,'open_again':len(ids)}
    r=_together(data,_open)
    from tukuyo_v977.whole_state import sync
    sync(data);return r['open_again']

# ----------------------------------------------------------------------------- teachers whose answers are in files
NOTEBOOK='tukuyo.teacher_notebook/1'
def notebook(o):
    """a teacher whose answers are in a file: {'schema', 'teacher', 'pages': [{'text', 'answer', 'examples'} or {'text', 'cannot_be_told': true}]}"""
    if not isinstance(o,dict) or o.get('schema')!=NOTEBOOK or not isinstance(o.get('pages'),list):raise ValueError('NOTEBOOK')
    t=names([o.get('teacher') or ''])[0]
    return t,{' '.join(str(p['text']).split()):p for p in o['pages'] if isinstance(p,dict) and p.get('text')}

def beg(data,notebooks):
    """one wish, asked and answered from the notebooks: the whole of it, or nothing"""
    nb=dict(notebook(o) for o in notebooks)
    if len(nb)!=len(notebooks):raise ValueError('TWO_NOTEBOOKS_OF_ONE_TEACHER')
    return _together(data,_beg,nb)

def _beg(data,nb):
    r=_ask(data,names(list(nb)))
    if not r.get('wish'):return r
    if r['wish'].get('review'):
        t=r['wish']['to'][0];return {**_take(data,[{'teacher':t,'also':[(nb[t].get(z) or {}).get('answer') for z in r['wish']['also']]}]),'words':r['wish']['words'],'chosen_by':r['chosen_by']}
    text=r['wish']['text'];said=[{**nb[t][text],'teacher':t} for t in r['wish']['to'] if text in nb.get(t,{})]
    for x in said:x['also']=[(nb[x['teacher']].get(z) or {}).get('answer') for z in r['wish'].get('also') or []]
    return {**_take(data,said),'words':r['wish']['words'],'chosen_by':r.get('chosen_by')}

def status(data):
    """what it asked for and what came of it, from its own record"""
    es=growth.Unread(data).load()['entries'];two=[t['two_answers']['same'] for e in es.values() for t in (e.get('wish') or {}).get('turns') or [] if t.get('two_answers')];c={};turns=0;glad=sum(bool(t.get('glad')) for e in es.values() for t in (e.get('wish') or {}).get('turns') or []);again=[x['right'] for e in es.values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] for x in t.get('tests') or [] if x.get('again') and x.get('right') is not None]
    for e in es.values():
        w=e.get('wish')
        if not w or w.get('came')==TAUGHT:continue
        c[w['came']]=c.get(w['came'],0)+1;turns+=len(w['turns'])
    return {'asked_about':sum(c.values()),'asks':turns,'came':c,**({'went_on_because_glad':glad} if glad else {}),**({'asked_somebody_else':{'the_same':checked.count('same'),'another':checked.count('another'),**({'cannot_tell':n} if (n:=checked.count('disputed')) else {}),**({'kept':n} if (n:=checked.count('kept')) else {})}} if (checked:=['same' if x['same'] else 'disputed' if x.get('disputed') else 'kept' if x.get('kept') else 'another' for e in es.values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] for x in t.get('checks') or [] if 'same' in x]) else {}),**({'found_odd':{'times':len(odds),'insisted_on':sum(n>1 for n in odds)}} if (odds:=[n for e in es.values() if (n:=sum(bool(t.get('odd')) for t in (e.get('wish') or {}).get('turns') or []))]) else {}),**({'asked_ahead':{'said_the_same':sum(two),'said_another':len(two)-sum(two)}} if two else {}),**({'lessons_asked_again':{'said_the_same':sum(again),'said_another':len(again)-sum(again)}} if again else {})}
