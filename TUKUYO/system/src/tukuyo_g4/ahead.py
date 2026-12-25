"""Would this teacher say the same if they did not know what it is for? (r37; evidence_gen4/NOTICES_R37_2026-12-24.md)

A lone teacher is asked, along with what the child wants to know, about problems it can answer itself (r29) and about lessons
they gave it (r32). Up to r36 one who said the truth to every new question and repeated what they had taught could lie about
all the rest and never be found out: whatever went along was either known to the child or known to the teacher. Now it also
asks ahead: the answer of a problem it cannot read yet and means to ask about later, among the others and in their words.
Nobody but the child knows which is which. Later it asks to be taught that problem, and the two answers are compared.

  when      along with a wish, when the next one would be of the kind or the topic it is gladdest of now: what it is glad of
            it goes on asking about (r36), so that is where a lie would be believed most
  the same  said twice the same: such a lesson need not be asked again (r32, r34)
  another   one of the two is wrong and it cannot tell which: it believes neither, and asks that one ahead once more before it
            wishes for it again; anybody may slip once, and nobody is blamed. Once more so while it looks closer, or about the same
            problem: it lives a parent_error as heavy as its trust. Twice about one problem: it does not learn it from them
  closer    and until two in a row were the same, it wishes only for what it has asked ahead; with nothing asked ahead, it asks
            ahead alone, two of them and one it knows, answers only

The tests it can answer itself are about the topic it is gladdest of, too (trusting.tests). One who tells the same lie ahead and
later, and only where the child knows nothing of its own, is not found out.
"""
from __future__ import annotations

AT_ONCE=2         # asked ahead alone, with one it knows

def _bad(t):return (t.get('two_answers') or {}).get('same') is False or bool(t.get('odd'))      # another answer than before, or an odd one (r38, sense.py)
def _let_go(t):return bool(t.get('let_go') or (t.get('two_answers') or {}).get('let_go'))       # the person wanted to try again (wish.once_more)

def compared(entries,teacher):
    """the comparisons of what this teacher said ahead and later, and the odd answers (r38), in their order: [(seq, the same?)]"""
    return sorted((t['seq'],not _bad(t)) for e in entries.values() for t in (e.get('wish') or {}).get('turns') or [] if (t.get('two_answers') or t.get('odd')) and t['to']==[teacher])

def differed(e,teacher):
    """how often this teacher said two things about this problem, or an odd one"""
    return sum(_bad(t) and not _let_go(t) for t in (e.get('wish') or {}).get('turns') or [] if t['to']==[teacher])

def odd(e,teacher):
    """how often this teacher taught it something odd about this problem (r38)"""
    return sum(bool(t.get('odd')) and not _let_go(t) for t in (e.get('wish') or {}).get('turns') or [] if t['to']==[teacher])

def closer(entries,teacher):
    """is it looking closer at this teacher? since they said two things, until NEED comparisons in a row were the same"""
    from .trusting import NEED
    row=NEED
    for _,same in compared(entries,teacher):row=row+1 if same else 0
    return row<NEED

def said(e,teacher):
    """what they said about this problem when it was asked ahead, not compared yet: {'said', 'seq', 'to'}, or None"""
    a=e.get('ahead');return a if a and a['to']==teacher else None

def ready(entries,teacher):
    """the entries it may wish for now: all; but one they said two things about only when asked ahead again; and while it looks closer, only what was asked ahead"""
    look=closer(entries,teacher);return {i:e for i,e in entries.items() if e.get('grown') or said(e,teacher) or not look and not differed(e,teacher)}

def also(entries,teacher,wish,glad,pick):
    """along with this wish (its id): the ids it asks ahead about, one or none. pick: over entries, its next wish or None"""
    rest={i:e for i,e in entries.items() if i!=wish and not said(e,teacher)};look=closer(entries,teacher)
    again=pick({i:e for i,e in rest.items() if differed(e,teacher)})
    if again:return [again['id']]
    n=pick(rest)
    return [n['id']] if n and (look or is_gladdest(n,glad)) else []

def is_gladdest(wish,glad):
    top=lambda q:max(q,key=q.get) if q and max(q.values())>0 else None
    return wish['kind']==top((glad or {}).get('kind')) or wish.get('about') is not None and wish.get('about')==top((glad or {}).get('topic'))

def alone(entries,teacher,pick):
    """nothing it may wish for, but something to ask ahead about first: (the entry that keeps the ask, the ids); or None"""
    rest={i:e for i,e in entries.items() if not said(e,teacher)};out=[]
    if len(ready(entries,teacher))==len(entries):return None
    while len(out)<AT_ONCE:
        n=pick(rest)
        if not n:break
        out.append(n['id']);rest.pop(n['id'])
    keeps=[(t['seq'],i) for i,e in entries.items() for t in (e.get('wish') or {}).get('turns') or [] if _bad(t) and t['to']==[teacher]]
    return (max(keeps)[1],out) if out and keeps else None

def order(turn):
    """what goes along with this ask, in the order it is said: ('test', its place) or ('ahead', its place) or ('check', its place). Who hears it is not told which is which"""
    a=[('test',i) for i in range(len(turn.get('tests') or []))];b=[('ahead',i) for i in range(len(turn.get('ahead') or []))];c=[('check',i) for i in range(len(turn.get('checks') or []))]      # checks: lessons of another teacher (r40, doubting.py)
    return b+c+a if turn['seq']%2 else a+c+b

WHERE={'test':'tests','ahead':'ahead','check':'checks'}
def texts(turn):return [turn[WHERE[k]][i]['text'] for k,i in order(turn)]

def heard(entries,turn,answers):
    """the answers in the order they were asked: those to what was asked ahead are kept with the problems; returns the others, in the order of the tests"""
    out=[None]*len(turn.get('tests') or [])
    for (k,i),a in zip(order(turn),list(answers or [])):
        if k=='test':out[i]=a
        elif k=='check':turn['checks'][i]['said']=a
        else:
            x=turn['ahead'][i];x['said']=a
            if x['id'] in entries:entries[x['id']]['ahead']={'said':a,'seq':turn['seq'],'to':turn['to'][0]}
    return out
