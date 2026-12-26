"""Small worlds outside word problems to live in (r42; evidence_gen4/EXPLORING_R42_2026-12-26.md). Closed and simulated.

inventory, cooperation, forage are the three of the sprouting line (Sprout1), as they were: three ways of doing a thing, a sign (cue)
that says which of three situations it is, and in each of them one way that is right and changes twice, unannounced. Two are new, where one
try tells little:

  janken   rock, paper, scissors with somebody who has a habit: after each of their hands (the sign) one hand comes most often. It
           changes about every 120 rounds
  fog      six ways, the right one goes well 7 times in 10, the others 3 in 10; it changes about every 150 steps

One who lives there sees the sign, the size of the task and what came of the way it took; never the seed, the changes or which was right.
"""
from __future__ import annotations
import hashlib
from functools import lru_cache

WAYS={'inventory':('stock_one','stock_two','stock_three'),'cooperation':('pair_a','pair_b','pair_c'),'forage':('shore','grove','hill'),
      'janken':('rock','scissors','paper'),'fog':('path_1','path_2','path_3','path_4','path_5','path_6')}
WORLDS=tuple(WAYS);EVERY={'janken':120,'fog':150}
JA={'inventory':'品物をしいれる','cooperation':'いっしょに働く相手をえらぶ','forage':'食べ物をさがす','janken':'じゃんけん','fog':'霧の道'}

def noise(*xs):return int.from_bytes(hashlib.sha256(str(xs).encode()).digest()[:8],'big')

@lru_cache(4096)
def _map(world,seed,cue):
    h=noise('regime',world,seed,cue);return (h%3,235+(h//3)%116,620+(h//401)%122,1+(h//13)%2)
@lru_cache(65536)
def _turn(world,seed,cue,n):
    """how long the n-th habit of this sign lasts, and which it is: never the one before"""
    k=len(WAYS[world]);e=EVERY[world];h=noise('habit',world,seed,cue,n);w=h%k if n==0 else (_turn(world,seed,cue,n-1)[1]+1+h%(k-1))%k;return e//2+(h//7)%(e+1),w

def right(world,seed,t,cue):
    """which way is right now, in this situation (for the world, and for those who know it; never for who lives there)"""
    if world not in EVERY:first,turn,again,shift=_map(world,seed,cue);return (first+shift*((t>=turn)+(t>=again)))%3
    n=end=0
    while True:
        long,w=_turn(world,seed,cue,n);end+=long
        if t<end:return w
        n+=1

def observation(world,seed,t):
    h=noise('case',world,seed,t);return {'cue':str(h%3),'size':1+(h//3)%3,'case':h//9}

OPEN={'janken'}      # where one sees what every way would have given: the other's hand is on the table, and the rules are known
def outcome(world,seed,t,way):
    """what comes of it, before the cost of living"""
    if type(way) is not int or not 0<=way<len(WAYS[world]):raise ValueError('WAY')
    o=observation(world,seed,t);high=right(world,seed,t,o['cue']);h=noise('weather',world,seed,t,way)
    if world=='inventory':gross=max(0,6-4*max(0,high-way)-3*max(0,way-high))
    elif world=='cooperation':gross=7 if h%100<(88 if way==high else 16 if way==(high+1)%3 else 27) else 0
    elif world=='forage':gross=max(0,(6 if way==high else 1)+(h%5)-2)
    elif world=='janken':
        r=noise('hand',world,seed,t);hand=(high+1)%3 if r%100<70 else (r//100)%3      # high: the hand that beats the habit; rock 0 beats scissors 1 beats paper 2 beats rock
        gross=6 if (way+1)%3==hand else 2 if way==hand else 0
    else:gross=7 if h%100<(70 if way==high else 30) else 0
    return gross*o['size']

def settle(world,seed,t,way):
    """(what came of it, what living and working cost)"""
    return outcome(world,seed,t,way),3*observation(world,seed,t)['size']
