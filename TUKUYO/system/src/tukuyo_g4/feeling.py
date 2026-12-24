"""What the child feels, and what that does to what it does (r35; evidence_gen4/HEART_LAW2_R35_2026-12-24.md).

The soul is what it has become: trust, scars, likes, how it takes what comes (temper). The heart (tukuyo_v978.heart_loop) is
how it is now: four numbers that move with every experience and fade. Since heart law 2 it feels what the soul took. While it
is uneasy (threat t, 0 to 1), and only while it is, it goes about asking as if its temper were another:

  wariness   w + (1 - w) t     it tests a lone teacher more often
  novelty    n (1 - t)         it leans to the kinds it learned from and the topics it likes
  need(t)    2 + 2t, rounded   how many right answers in a row it wants before it learns on one teacher's word: a child just
                               deceived does not believe a new teacher at once

The temper of the soul is not touched, and the soul reads nothing of the heart. At t = 0 nothing differs.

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

def words(em):
    """(Japanese, English) for how it is now"""
    if em['threat']>=UNEASY:return '不安','uneasy'
    if em['threat']>=A_LITTLE:return 'すこし不安','a little uneasy'
    if em['valence']>=0.25:return 'うれしい','glad'
    if em['valence']<=-0.1:return 'しずんでいる','low'
    return 'おだやか','calm'
