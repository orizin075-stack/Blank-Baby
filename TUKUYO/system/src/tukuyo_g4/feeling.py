"""What the child feels, and what that does to what it does (r35; evidence_gen4/HEART_LAW2_R35_2026-12-24.md).

The soul is what it has become: trust, scars, likes, how it takes what comes (temper). The heart (tukuyo_v978.heart_loop) is
how it is now: four numbers that move with every experience and fade. Since heart law 2 it feels what the soul took. While it
is uneasy (threat t, 0 to 1), and only while it is, it goes about asking as if its temper were another:

  wariness   w + (1 - w) t     it tests a lone teacher more often
  novelty    n (1 - t)         it leans to the kinds it learned from and the topics it likes
  need(t)    2 + 2t, rounded   how many right answers in a row it wants before it learns on one teacher's word: a child just
                               deceived does not believe a new teacher at once

The temper of the soul is not touched, and the soul reads nothing of the heart. At t = 0 nothing differs.

What it is glad of (r36; evidence_gen4/GLADNESS_R36_2026-12-24.md). Its valence is an average in which every experience
takes the place of 0.15 + 0.35 * importance of what was there before, so how much of it is left of each experience can be
told exactly (sources), and by the kind of problem it asked about and its topic (glad_of). That much is added to the score
of the kind, and to the topic's share of its longing, when it chooses what to ask next (wish.pick): what it was just glad
of it goes on with, what came to nothing it leaves, and either fades as other things happen. Gladness moves what it wants to know and nothing else: not whom it
asks, not how often it tests them, not when it believes them. One who makes it glad is not believed sooner for that.

Functional: four numbers and what they change. That something is felt is not claimed.
"""
from __future__ import annotations

A_LITTLE,UNEASY=0.25,0.5            # only for the words

def now(data):
    """its four numbers (looks only; those of a newborn when it has no heart yet)"""
    from tukuyo_v978.heart_loop import AT_FIRST,load,state_path
    return dict(load(data)['emotion']) if state_path(data).is_file() else dict(AT_FIRST)

def unease(data):return float(now(data)['threat'])

def as_it_feels(soul,t):
    """the soul as it goes about asking while it is uneasy: only to choose with, never to keep"""
    if t<=0:return soul
    from tukuyo_v977.whole_state import temper,TEMPER_LO,TEMPER_HI
    x=dict(temper(soul));x['wariness']=min(TEMPER_HI,x['wariness']+(1-x['wariness'])*t);x['novelty']=max(TEMPER_LO,x['novelty']*(1-t))
    return {**soul,'temper':x}

def need(t):
    from .trusting import NEED
    return NEED+int(t*NEED+0.5)

def memories(data):
    from tukuyo_v978.heart_loop import load,state_path
    return list(load(data).get('episodic_meanings') or []) if state_path(data).is_file() else []

def sources(memories):
    """what its valence now is made of: [(kind of experience, theme, what is left of it)], the newest first"""
    out=[];left=1.0
    for m in reversed(memories):
        x=m.get('took') or m;a=0.15+0.35*float(x['importance']);out.append((str(m.get('kind') or ''),str(m.get('theme') or ''),left*a*float(x['valence'])));left*=1-a
    return out

def glad_of(memories):
    """how glad (below 0: how low) it is now of what came of asking: {'kind': {kind of problem: how much}, 'topic': {topic: how much}}"""
    from .topics import NAMES
    from .trusting import AGAIN,KNOWN
    out={'kind':{},'topic':{}}
    for _,theme,v in sources(memories):
        base,_,kind=theme.partition('@');asked,_,about=base.partition('/')
        if asked!='g4:asked' or not kind or '@'+kind in (KNOWN,AGAIN,'@odd'):continue
        out['kind'][kind]=out['kind'].get(kind,0.0)+v
        if about in NAMES:out['topic'][about]=out['topic'].get(about,0.0)+v
    return {k:{x:round(v,6) for x,v in q.items()} for k,q in out.items()}

def glad_about(memories):
    """the same for a person to read: {'learned': of what it learned to read, 'right': of a teacher's right answers, 'found': of what it found out where it went, 'village': of its days with others there}; what is above 0"""
    out={'learned':0.0,'right':0.0}
    for what,theme,v in sources(memories):
        if v>0 and theme.startswith('g4:explored/'):out['found']=out.get('found',0.0)+v                     # r42: what it found out by itself, or was told and saw was so
        elif v>0 and theme.startswith('g4:village/'):out['village']=out.get('village',0.0)+v                 # r43: of its days in the village (promises.py)
        elif v>0 and what in ('learning','parent_help'):out['learned' if what=='learning' else 'right']+=v
    return {k:round(v,6) for k,v in out.items() if v>0}

def words(em):
    """(Japanese, English) for how it is now"""
    if em['threat']>=UNEASY:return '不安','uneasy'
    if em['threat']>=A_LITTLE:return 'すこし不安','a little uneasy'
    if em['valence']>=0.25:return 'うれしい','glad'
    if em['valence']<=-0.1:return 'しずんでいる','low'
    return 'おだやか','calm'
