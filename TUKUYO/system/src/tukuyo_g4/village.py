"""A small village where no answer is the right one (r43; evidence_gen4/PROMISES_R43_2026-12-26.md). Closed and simulated.

A day holds one thing. Somebody asks the child to promise something for a coming day; on the day it is due there may be a second promise, a
friend in trouble, or a chance for itself, and only one of them can be done. The four who live there differ, and do not say how: how hard they
take being let down, how soon they forgive, whether they let a promise be moved, whether they keep their own. One of them moves away one day,
and what was not made good until then cannot be. Villages differ too: in one there is little to eat, in another somebody is always in trouble.
The child sees what a day brings and how they take it, never the seed or what they are like.
"""
from __future__ import annotations
from functools import lru_cache
from .worlds import noise

PEOPLE=('アキ','ベニ','チカ','ダイ');HARD=(0.5,1.0,2.0);NEVER=9
PLACES=('池','丘','広場','畑','橋','小屋');THINGS=('歌','石','花','灯り','風','猫','笛','古い木');SKIES=('晴れ','雨','くもり','霧')      # r45: what lies about, where it goes; it brings nothing and takes nothing, and nobody says what it is good for
HAS=(4,5)                                                         # so many of the places and of the things a village has
@lru_cache(4096)
def person(seed,i):
    """what they are like (for the world, and for who measures; never for the child)"""
    h=noise('person',seed,i);return {'hard':HARD[h%3],'forgives':(1,2,NEVER)[(h//3)%3],'moves':(h//9)%2==0,'keeps':(.95,.6)[(h//18)%2],'leaves':60+(h//36)%100 if noise('leaves',seed)%4==i else None}
@lru_cache(4096)
def place(seed):
    """what the village is like: of a hundred days, how many bring a chance, on how many somebody is in trouble; what a day takes"""
    h=noise('place',seed);return {'chance':(15,30,45)[h%3],'trouble':(12,25,40)[(h//3)%3],'takes':(1.0,1.6)[(h//9)%2]}
def day(seed,t):
    """what this day brings, before what was promised for it"""
    h=noise('day',seed,t);z=place(seed);out={}
    if h%100<45:out['asks']={'who':(h//7)%4,'size':1+(h//29)%3,'due':t+1+(h//101)%3}
    if (h//311)%100<z['chance']:out['chance']=1+(h//31013)%3
    if (h//1009)%100<z['trouble']:out['trouble']={'who':(h//7919)%4,'size':1+(h//15013)%3}
    if (h//104729)%100<12:out['theirs']={'who':(h//224737)%4,'size':1+(h//350377)%3}      # something they had promised the child
    return out
@lru_cache(4096)
def lies_about(seed):
    """the places and the things there are in this village"""
    return tuple(tuple(sorted(x,key=lambda y:noise('has',seed,y))[:n]) for x,n in zip((PLACES,THINGS),HAS))
def around(seed,t,what,n=0):
    """(place, thing, sky) where it would be on this day, did it do this (n: the n-th way of doing it)"""
    a,b=lies_about(seed);h=noise('around',seed,t,what,n);return a[h%len(a)],b[(h//97)%len(b)],SKIES[noise('sky',seed,t)%len(SKIES)]
@lru_cache(4096)
def matters(seed):
    """what in this village really makes a day better or worse, and how much: nothing, one good thing, one bad one, or both (for the world, and for who
    measures; never for the child). All else that lies about does nothing"""
    a,b=lies_about(seed);x=sorted((*a,*b),key=lambda y:noise('matters',seed,y));h=noise('how much',seed);k=h%4
    return {**({x[0]:(.1,.15,.2,.25)[(h//4)%4]} if k in (1,3) else {}),**({x[1]:-(.1,.15,.2,.25)[(h//16)%4]} if k in (2,3) else {})}
@lru_cache(4096)
def matters_on(seed):
    """r47: [(from this day on, what matters and how much)]. In one village of three it is
    another way round from some day on: what was good is bad, or nothing (for the world, and for who measures; never for the child)"""
    m=dict(matters(seed));h=noise('turns',seed)
    if (h//2)%3 or not m:return ((0,m),)
    k=sorted(m,key=lambda q:-m[q])[0];return ((0,m),(90+(h//6)%80,{**{q:v for q,v in m.items() if q!=k},**({k:-m[k]} if (h//500)%2 else {})}))
def matters_at(seed,t):return [m for d,m in matters_on(seed) if d<=t][-1]
def answers(seed,t,i,what,n=0):
    """how the four take it: 'kept' (their own promise), 'moves', 'hard', 'finds_out', 'forgives' (after the n-th time it made amends)"""
    p=person(seed,i);h=noise(what,seed,t,i)%100
    return h<100*p['keeps'] if what=='kept' else p['moves'] if what=='moves' else p['hard'] if what=='hard' else h<40 if what=='finds_out' else n>=p['forgives']


def schedule_reply(seed, t, who, delay, last):
    """Optional r52 world. The calendar and patience belong to the neighbour."""
    span=6+noise('patience',seed,who)%10
    recent=last is not None and t-last < span
    period=35+noise('period',seed,who)%31
    phase=(t+noise('phase',seed,who)%period)//period
    available=bool(phase%2) == person(seed,who)['moves']
    occupied=noise('busy',seed,who,t+delay)%5==0
    return available and not occupied and not recent, recent
