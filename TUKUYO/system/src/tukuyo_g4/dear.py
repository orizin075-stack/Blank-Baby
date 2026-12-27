"""What has become dear to it, without anybody having said so (r45; evidence_gen4/DEAR_R45_2026-12-27.md).

The four things it weighs a choice by were given to it at birth (minding.py). What is dear to it here was not: whatever was around it on a
day (a place, a thing, a weather, somebody, something it did, or two of them together) becomes dear as far as the days with it were better
than its days usually are (soul law 11). Here it finds what that is by now, from which of its days it comes, and says it.

It cannot know whether a day was good because of the thing, or whether the thing only happened to be there; it says so.
"""
from __future__ import annotations
from .promises import MET
from .village import PLACES

LEAST,OFTEN,MOST=0.03,3,3                                         # so dear at least, met on so many days at least, and at most so many of them are told
def days_with(events,what):
    """the seqs of the days on which it was there (both of two)"""
    ks=what.split('×');return [e['seq'] for e in events if e.get('law')==MET and all(k in e['met']['here'] for k in ks)]
def shares(events,what):
    """{seq of a day with it: how much that day, and what came after it, gave to how dear it is}"""
    from tukuyo_v977.whole_state import MET_FADES,MET_USED,together
    usual=0.0;xs=[];n=0
    for e in events:
        if e.get('law')!=MET:continue
        n+=1;x=0.0 if n==1 else max(-1.0,min(1.0,2*(e['valence']-usual)));usual+=max(MET_USED,1/n)*(e['valence']-usual);m=e['met'];w=(what in together(m['here']))-sum(what in together(o) for o in m['else'])/len(m['else']);xs.append((e['seq'],x,w,what in together(m['here'])))
    after=0.0;out={}
    for n,x,w,here in reversed(xs):
        after=after*MET_FADES+x
        if here:out[n]=round(w*after,6)
    return out
def because(events,what,most=2):
    """the days that made it dear, the weightiest first"""
    s=shares(events,what);return [n for n,v in sorted(s.items(),key=lambda kv:(-kv[1],kv[0])) if v>0][:most]
def dearest(events,soul,most=MOST):
    """[[what, how dear, on how many days it was there, [the days that made it so]]], the dearest first; two that share a part are one of them only"""
    from tukuyo_v977.whole_state import dear
    out=[];seen=set()
    for k,v in sorted(dear(soul).items(),key=lambda kv:(-round(kv[1],6),kv[0])):
        if v<LEAST or len(out)==most:break
        if seen&set(k.split('×')):continue
        n=len(days_with(events,k))
        if n>=OFTEN:out.append([k,round(v,4),n,sorted(because(events,k))]);seen|=set(k.split('×'))
    return out
def without(events,individual_id,what,seqs):
    """how dear it would be, had those days not been"""
    from tukuyo_v977.whole_state import refold,dear,seen_otherwise
    return dear(refold(individual_id,events,seen_otherwise(events),set(seqs))).get(what,0.0)

# ----------------------------------------------------------------------------- in words
DOINGS={'約束':'約束を守ること','手伝い':'だれかを手伝うこと','たくわえ':'たくわえをふやしに行くこと','仲直り':'あやまりに行くこと','ひとり':'ひとりで歩くこと'};SKIES={'晴れ':'晴れの日','雨':'雨の日','くもり':'くもりの日','霧':'霧の日'}
SAW={'歌':'歌を聞きました','石':'きれいな石をひろいました','花':'花を見ました','灯り':'灯りを見ていました','風':'風にふかれていました','猫':'猫に会いました','笛':'笛の音を聞きました','古い木':'古い木の下にいました'}
def called(what,name=lambda x:x):return 'と、'.join(DOINGS.get(k) or SKIES.get(k) or (k if k in SAW or k in PLACES else name(k)) for k in what.split('×'))
def say(ds,day,name=lambda x:x,before=None):
    """lines about what is dear to it; day: {seq: its words for that day}; before: what was dear to it when it told last"""
    out=['【いつのまにか、大切になったもの】']
    if not ds and not before:return []
    now={d[0] for d in ds}
    for what,v,n,why in ds:
        two='×' in what;out.append(f"　{called(what,name)}。"+('いまも、大切です。' if before and what in before else 'だれかに言われたのではなく、気がついたら、大切になっていました。')+(f"{'その2つがいっしょだった' if two else 'それがあった'}日は{n}日あって、いつもより、いい日が多かったです。"+(f"いちばん大きかったのは、{'と、'.join(day(k) for k in why)}です。" if why else '')))
    gone=[k for k in before or () if k not in now]
    if gone:out.append(f"　前に話した、{'、'.join('「'+called(k,name)+'」' for k in gone)}は、いまは、いちばん大切なものには入っていません。")
    if ds:out.append('　それのおかげで、いい日になったのか、たまたま、そこにあっただけなのかは、わたしには分かりません。')
    return out
