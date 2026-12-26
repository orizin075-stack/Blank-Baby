"""Playing with a person at the teacher's screen (r42; evidence_gen4/EXPLORING_R42_2026-12-26.md).

janken       ten rounds. The child's hand is settled before the person types theirs: it shows a mark of it first (the sha256 of the hand and a
             word nobody knows), and the hand and the word after, so that anyone can check that it did not look. It learns what this
             person does after each of their hands, says so once it is sure, and remembers it the next time
the foggy way  the person sees a map the child does not; the child goes by itself, or asks them, as its soul has it (exploring.py)

A game is lived on a draft (explored.Walk) and kept at its end; what is stopped in the middle is kept as far as it went.
"""
from __future__ import annotations
import hashlib,secrets
from . import explored as E,worlds as V

HANDS=('グー','チョキ','パー');ROUNDS,STEPS=10,15;SIGNS={'0':'○','1':'△','2':'□'}
_Z=str.maketrans('０１２３４５６','0123456')
def mark(hand,word):return hashlib.sha256(f'{HANDS[hand]}{word}'.encode()).hexdigest()[:12]
def _after(cue):return 'はじめに' if cue==E.GAMES['janken'] else f'{HANDS[int(cue)]}のあとに'

def _choice(hear,say,prompt,most,blank=False):
    """a number from 1 to most as it counts (from 0), 'stop' for 0, None when left empty (where that may be)"""
    for _ in range(4):
        try:x=hear(prompt).strip().translate(_Z)
        except (EOFError,KeyboardInterrupt):return 'stop'
        if x=='0':return 'stop'
        if not x and blank:return None
        if x.isdigit() and 1<=int(x)<=most:return int(x)-1
        say(f'1 から {most} の番号を書いてください（やめるときは 0）。')
    return 'stop'

def janken(walk,hear,say,rounds=ROUNDS,word=lambda:secrets.token_hex(4)):
    """(wins, draws, losses of the child, what it found, [(mark, word, hand, theirs)])"""
    n=[0,0,0];found=[];log=[];say(f'じゃんけんをしましょう。{rounds}回です。わたしは先に手を決めて、そのしるしを見せます。あとで、もとの手と合言葉を言うので、後出しでないことを、たしかめられます。')
    for i in range(rounds):
        walk.begin();h=walk.choose();w=word();say(f'{i+1}回目。わたしの手は決めました。しるし {mark(h,w)}')
        x=_choice(hear,say,'あなたの手（1 グー　2 チョキ　3 パー　0 やめる） > ',3)
        if x=='stop':walk.give_up();break
        walk.end(x);log.append((mark(h,w),w,h,x));k=0 if walk.last==6 else 1 if walk.last==2 else 2;n[k]+=1
        say(f'わたしは{HANDS[h]}（合言葉 {w}）、あなたは{HANDS[x]}。'+('わたしの勝ちです。','あいこです。','あなたの勝ちです。')[k])
        for f in walk.found:
            t=(f['way']+1)%3;found.append((f['sign'],t));again=any(y['sign']==f['sign'] and y['n']<f['n'] for y in walk.w['found'])
            say(('やり方を変えましたね。いまは、' if again else '気づいたことがあります。')+f"あなたは、{_after(f['sign'])}、{HANDS[t]}を出すことが多いです。")
    if log:say(f'おしまいです。わたしの{n[0]}勝{n[2]}敗、あいこ{n[1]}回でした。'+('' if found or walk.w['found'] else 'あなたのくせは、まだ分かりません。'))
    return (*n,found,log)

def the_map(walk,cue):
    """what only the person sees"""
    return V.right('fog',walk.e['seed'],walk.t,cue)
def fog(walk,hear,say,who,called,steps=STEPS):
    """(times it went well, steps, times it asked, what they said: [(way, the right one)])"""
    k=len(V.WAYS['fog']);good=asked=0;said=[];n=0
    say(f'霧の道を、いっしょに歩いてください。道は{k}本あって、どれがいい道かは、しるし（○・△・□）ごとにちがいます。いい道でも、10回に3回はうまくいきません。わたしには、どれがいい道か見えません。わたしが聞いたら、あなたにだけ見える地図を見て、答えてください。本当のことを言っても、うそを言っても、だまっていても、かまいません。')
    for i in range(steps):
        o=walk.begin();sign=SIGNS[o['cue']]
        if walk.would_ask([who]):
            there=the_map(walk,o['cue']);say(f'{i+1}歩目、しるしは {sign} です。{called}、どの道がいいですか。');x=_choice(hear,say,f"［あなたにだけ見える地図：しるし {sign} のいい道は {there+1}］　道の番号（1〜{k}、言わないなら空のまま、0 やめる） > ",k,True)
            if x=='stop':walk.give_up();break
            asked+=1;walk.told(x)
            if x is not None:said.append((x,there))
        else:say(f'{i+1}歩目、しるしは {sign} です。ひとりで決めます。')
        way=walk.choose();walk.end();n+=1;good+=walk.last>0;say(f'{way+1}の道へ行きました。'+('うまくいきました。' if walk.last>0 else 'うまくいきませんでした。'))
        for f in walk.over:say(f"しるし {SIGNS[f['sign']]} の道は、いつのまにか変わったようです。" if f['over']=='changed' else f"しるし {SIGNS[f['sign']]} は{f['way']+1}の道だと思ったのは、わたしの思いちがいでした。")
        for f in walk.found:say(f"しるし {SIGNS[f['sign']]} のいい道は、{f['way']+1} だと分かりました。"+(f'{called}が教えてくれたとおりでした。ありがとうございます。' if f.get('told_by') else '自分で見つけました。'))
        if any(x[0]=='parent_error' for x in walk.just):say(f'{called}が言った道は、ちがっていたようです。')
    if n:say(f'おしまいです。{n}歩のうち、{good}回うまくいきました。{asked}回、聞きました。')
    return good,n,asked,said

def which_way(data):
    """the seed of the foggy way it walks now: the last one until it knows the way at all three signs, then a new one"""
    st=E.status(data)['places'];mine=sorted((p for p in st if st[p]['world']=='fog' and p.startswith('fog#')),key=lambda p:int(p[4:]));first=int(hashlib.sha256(str(E.own.individual(data)).encode()).hexdigest()[:8],16)
    if not mine:return first
    return int(mine[-1][4:])+(len(st[mine[-1]]['knows_now'])==len(SIGNS))

def told_of(data):
    """(lines a person can read, the same as data) of what it found out by itself and with whom it played, or None"""
    try:o=E.Store(data).load()['entries']
    except ValueError:return None
    if not o:return None
    st=E.status(data)['places'];out=[];from_=sum(x['by_itself'] for x in st.values());told=sum(x['told'] for x in st.values())
    out.append(f'試して見つけたこと：ひとりで {from_}、教わって確かめたもの {told}'+(f"（そのうち、あとで思いちがいだと分かったもの {n}）" if (n:=sum(x['wrong_from_the_start'] for x in st.values())) else ''))
    from .wish import called
    for p,x in st.items():
        if x['world']=='janken' and x.get('with') and x['knows_now']:out.append(f"　・{called(x['with'])}のじゃんけん："+'、'.join(f"{_after(c)}{HANDS[(w+1)%3]}が多い" for c,w in x['knows_now'].items()))
    return out,st
