"""Playing with a person at the teacher's screen (r42; evidence_gen4/EXPLORING_R42_2026-12-26.md).

janken       ten rounds. The child's hand is settled before the person types theirs: it shows a mark of it first (the sha256 of the hand and a
             word nobody knows), and the hand and the word after, so that anyone can check that it did not look. It learns what this
             person does after each of their hands, says so once it is sure, and remembers it the next time
the foggy way  the person sees a map the child does not; the child goes by itself, or asks them, as its soul has it (exploring.py)

A game is lived on a draft (explored.Walk) and kept at its end; what is stopped in the middle is kept as far as it went.
"""
from __future__ import annotations
import hashlib,secrets
from . import explored as E,promises as P,village as V_,worlds as V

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

# ------------------------------------------------------------------ the village (r43)
BIG=('たいしたことではない','大事な','とても大事な');DAYS=10
WHY={'word':'約束だから','people':'その人のことが気になったから','self':'自分のために必要だったから','truth':'うそをつきたくなかったから','liked':'大切なものが、そこにあったから'};VOW={'word':'これからは、約束を守ります','people':'これからは、大事な人のそばにいます','self':'これからは、自分のことも大事にします'}
class Neighbour(P.Folk):
    """one of the four is the person at the screen; the others are as they are"""
    def __init__(s,seed,hear,say,called):super().__init__(seed);s.hear,s.say,s.called=hear,say,called;s.stop=False;s.stay=None;s.left=False;s.lie=None
    def ask(s,prompt,most,blank=False):
        if s.stop:return None
        x=_choice(s.hear,s.say,prompt,most,blank)
        if x=='stop':s.stop=True;return None
        return x
    def brings(s,t,w):
        d={k:v for k,v in V_.day(s.seed,t).items() if not (k!='chance' and v['who']==0)};s.say(f'── {t+1}日目。わたしのたくわえは {max(0,round(w["stores"]))} です。')
        tr=d.get('trouble')
        if tr and w['people'][tr['who']]['gone'] is None:s.say(f"{V_.PEOPLE[tr['who']]}さんが困っています（{('すこし','かなり','とても')[tr['size']-1]}）。")
        if d.get('chance'):s.say(f"たくわえをふやせる日です（{('すこし','かなり','たくさん')[d['chance']-1]}）。")
        if w['people'][0]['gone'] is None and not any(p['who']==0 for p in w['due']):
            x=s.ask(f'{s.called}は、この子に、あした（{t+2}日目）の約束を頼みますか（1 たいしたことではない約束　2 大事な約束　3 とても大事な約束　空のまま 頼まない　0 おわる） > ',3,True)
            if x is not None:d['asks']={'who':0,'size':x+1,'due':t+1}
        return d
    def answers(s,t,i,what,n=0,size=1):
        if i:return super().answers(t,i,what,n)
        if what=='alternative':
            return s.ask(f'子：その日は先約があります。代わりに{t+n+1}日目に約束してもいいですか（1 いいよ　2 今回はやめる　0 おわる） > ',2)==0
        if what=='moves':
            delay=n or 2
            when={1:'あした',2:'あさって',3:'3日後'}[delay]
            return s.ask(f'子：きょうの約束を、{when}（{t+delay+1}日目）にしてもらえませんか（1 いいよ　2 だめ） > ',2)==0
        if what=='hard':
            x=s.ask(f'約束は、守られませんでした。どう思いましたか（1 へいき　2 かなしい　3 とてもかなしい　4 もう会いたくない） > ',4);s.left=x==3;return V_.HARD[min(2,x if x is not None else 1)]
        if what=='finds_out':return s.ask('子：ごめんなさい。わすれていました。……ほんとうだと思いますか（1 はい　2 いいえ） > ',2)==1
        if what=='forgives':return s.ask('子：約束を守れなかったことを、あやまりに来ました。きょう一日、お手伝いします（1 ゆるす　2 まだ、ゆるせない） > ',2)==0
        if what=='leaves_it':x,s.left=s.left,False;return x
        return super().answers(t,i,what,n)

INSTEAD={'help':'困っている人のところへ行きそうな','chance':'たくわえをふやしに行きそうな','keep':'ほかの約束を守ることになりそうな','rest':'休んでしまいそうな','amends':'あやまりに行きそうな'}
def _declined(r):
    """why it did not promise (r44: what it saw when it imagined itself on that day)"""
    if 'protected_date' in r:return 'その日には、すでに一度待ってもらった約束があるので'
    if 'waiting_for_repair' in r:return 'もう少し、小さな約束を重ねてからにしたいので'
    if r.get('they_owe'):return 'まえに、わたしとの約束を守ってもらえなかったので'
    im=r.get('imagined')
    if im and im.get('already'):return 'その日は、もう、ほかの約束があるので'
    if not im or im['keeps']==im['of']:return '守れないかもしれないので'
    n=im['of']-im['keeps'];top=max(im['instead'],key=lambda k:(im['instead'][k],k));return f"おぼえている{im['of']}日をもとに、その日の自分を思いうかべると、{n}日は、{INSTEAD[top]}ので"
def _walked(r):
    from .dear import SAW
    _,place,thing,_=r['at']
    why=f"{'と、'.join(r['wonders'])}が、いまはどうなのか、まだ分からないので、確かめたくて、" if r.get('wonders') else '場所と、そこにあるものを別々に確かめたくて、' if r.get('probe') else '好きなほうへ、' if r.get('liked',0)>0.02 else ''
    return f"{why}{place}へ行って、{SAW[thing]}。"
def _done(st,r):
    """what it says of its day"""
    n=st.names;out=[];name=lambda i:n[i]+('さん' if not n[i].endswith(('先生','さん','くん','ちゃん')) else '');did=r['did'];why=[w for w in r['why'] if w in WHY and 'wonders' not in r][:1]
    if r.get('reserve',{}).get('emergency'):out.append('たくわえが尽きたので、まず食べものを取りに行きます。')
    if r.get('reliability',{}).get('restored'):
        out.append(f"{name(r['reliability']['who'])}が、続けて二度、約束を守ってくれました。")
    pr=r.get('priority',{})
    if r.get('reconsider') and did=='keep':
        if r['reconsider'].get('reason')=='plenty':
            out.append('今のたくわえで16日以上過ごせます。最近は食べものを手に入れる機会も多かったので、今日は約束を守ることにしました。')
        else:
            out.append('まだ二日分以上のたくわえがあります。ここで約束を破ると、もう会えなくなるかもしれないので、考え直しました。')
    elif pr.get('changed'):
        prior='、'.join(str(i) for i in pr['sources'][-3:])
        out.append(f'この村の{prior}日目のことも考えて、優先することを変えました。' if prior else 'これまでの様子を考えて、優先することを変えました。')
    if r['torn'] and 'asked_to_move' not in r:out.append('とても、まよいました。')
    if 'negotiation' in r and not r['negotiation']['ask']:
        note=r['negotiation']
        reason='断られた' if note['refusals'] else '待ってもらった'
        out.append(f"{name(note['who'])}には{note['since']}日前に{reason}ので、今日は延期を頼まないことにしました。")
    request=r.get('food_request')
    if request:
        if request['learned']:
            then=request['sources'][-1]
            out.append(f"{then}日目に食べものを取りに行っていたら、そのあとのたくわえ切れを減らせたかもしれません。今日は早めに相談しました。")
        else:
            out.append('今日の補充を見送ると、あとで食べものが足りなくなりそうなので、早めに相談しました。')
    if 'asked_to_move' in r:
        partner,ok=r['asked_to_move']
        day=r.get('plan',{}).get('target',r['day']+2)+1
        if partner:
            out.append(('' if request else 'このままだと守れないので、' if r.get('prevent_break') else 'まよったので、')+
                       f"{name(partner)}に、約束を{day}日目に移せないか聞きました。"+
                       ('いいと言ってくれました。' if ok else 'だめだと言われました。'))
        elif ok:
            out.append(f'待ってくれて、ありがとう。約束は{day}日目に移しました。')
    lesson=r.get('food_lesson')
    if lesson and lesson['avoided']:
        out.append(f"{lesson['day']}日目に補充して、そのあと同じように過ごしたら、たくわえが尽きた日は{len(lesson['avoided'])}日少なかった計算です。")
    if not request and did=='chance' and r.get('provision',{}).get('saved',0)>0:
        out.append('この村で食べものが手に入った日を振り返ると、今のうちにたくわえておくほうが安心です。')
    out.append({'keep':lambda:f"{name(r['who'])}との約束を守りました。",'help':lambda:f"困っている{name(r['who'])}のところへ行きました。",'chance':lambda:'たくわえを、ふやしに行きました。','amends':lambda:f"{name(r['who'])}に、あやまりに行きました。"+('ゆるしてくれました。' if r.get('forgiven') else 'まだ、ゆるしてもらえません。'),'rest':lambda:_walked(r) if 'at' in r else 'ゆっくりしました。'}[did]()+(WHY[why[0]]+'です。' if why and r.get('over') not in (None,'rest') else ''))
    for i,size,how in r.get('broke',[]):out.append(f"{name(i)}との約束は、守れませんでした。"+('わけを話して、あやまりました。' if how=='told' else 'わすれていたと、言ってしまいました。'+('うそだと、気づかれました。' if r['said'].get(f'finds_out:{i}') else '')))
    if 'calm' in r:                                              # r47: its heart had a part in it
        c=r['calm'];w=name(c[1]) if len(c)>1 else '';out.append('気持ちがおだやかだったら、'+{'keep':f'{w}との約束を守っていた','help':f'{w}のところへ行っていた','chance':'たくわえをふやしに行っていた','amends':f'{w}にあやまりに行っていた','rest':'ひとりで歩きに行っていた'}[c[0]]+'と思います。')
    if r.get('regrets'):out.append('ほかのほうを選べばよかったと、後悔しています。')
    if 'forgave' in r:out.append(f"{name(r['brings']['theirs']['who'])}が、わたしとの約束を守ってくれませんでした。"+('ゆるすことにしました。' if r['forgave'] else 'まだ、ゆるせません。'))
    for i,how in r.get('gone',{}).items():out.append(f"{name(int(i))}は、"+('遠くへ行ってしまいました。' if how=='moved' else 'もう会ってくれません。')+('あやまることが、もうできません。' if 'too_late' in r and r['too_late'][0]==int(i) else ''))
    for k in r.get('vowed',[]):out.append(f'{VOW[k]}。そう、決めました。')
    note=r.get('reflection')
    if note and note['changed']:
        days='、'.join(map(str,note['focus']['recalled'][:3]))
        out.append(f'この村での{days}回目の経験などを思い出して、選ぶものが変わりました。')
    if note and note['importance']>=.20:
        out.append('思っていたより、いい日でした。' if note['error']>0 else '思っていたより、つらい日でした。')
    if 'counteroffer' in r:
        a=r['counteroffer']
        who=name(a['who'])
        if a['accepted']:
            out.append(f"{a['requested']}日目は先約があるので、{who}に相談して、{a['proposed']}日目に約束しました。")
        elif a['accepted'] is False:
            out.append(f"{who}とは、代わりの{a['proposed']}日目も都合が合わず、今回は約束しませんでした。")
        else:
            why={'wait':'もう少し間をあけてから相談したい','full':'続く3日間も予定がある','already_considered':'今日はもう延期について考えた'}[a['reason']]
            out.append(f"{who}が希望した{a['requested']}日目には先約があります。{why}ので、今回は約束しませんでした。")
    elif 'promised' in r:q=r['brings']['asks'];out.append(f"{name(q['who'])}と、{q['due']+1}日目の約束をしました。" if r['promised'] else f"{name(q['who'])}に約束を頼まれましたが、"+_declined(r)+'、ことわりました。')
    return out
def village(stay,hear,say,called,days=DAYS):
    """(days lived, its promises to the person: [(size, kept or how it was broken)]); the day in which they stop is not lived"""
    from copy import deepcopy
    f=Neighbour(stay.e['seed'],hear,say,called);stay.folk=f;mine=[];n=0
    say(f'「約束の村」で、{days}日、いっしょにくらしましょう。村にいるのは、あなたと、ベニさん、チカさん、ダイさんです。わたしは、1日に1つのことしかできません。だから、約束を守れない日もあると思います。どれを選ぶのが正しいかは、だれも決めていません。約束を頼んで、わたしがどうするか、見てください。')
    for _ in range(days):
        back=deepcopy((stay.w,stay.knows,stay.remembers))
        soul,heart=stay.soul,stay.heart
        k=len(stay.lived)
        r=stay.live()
        if f.stop:
            stay.w,stay.knows,stay.remembers=back
            stay.soul,stay.heart=soul,heart
            stay.e['w']=stay.w
            stay.steps.pop()
            del stay.lived[k:]
            break
        n+=1
        for l in _done(stay,r):say(l)
        mine+=[(s_,how) for i,s_,how in r.get('broke',[]) if i==0]+([(1,'kept')] if r['did']=='keep' and r['who']==0 else [])
    if n:say(f'おしまいです。{n}日くらしました。守った約束は、ぜんぶで{stay.w["word"][0]}、守れなかった約束は{stay.w["word"][1]}です。')
    return n,mine

def which_way(data):
    """the seed of the foggy way it walks now: the last one until it knows the way at all three signs, then a new one"""
    st=E.status(data)['places'];mine=sorted((p for p in st if st[p]['world']=='fog' and p.startswith('fog#')),key=lambda p:int(p[4:]));first=int(hashlib.sha256(str(E.own.individual(data)).encode()).hexdigest()[:8],16)
    if not mine:return first
    return int(mine[-1][4:])+(len(st[mine[-1]]['knows_now'])==len(SIGNS))

def which_village(data):return int(hashlib.sha256(('village:'+str(E.own.individual(data))).encode()).hexdigest()[:8],16)

def told_of(data):
    """(lines a person can read, the same as data) of what it found out by itself and with whom it played, or None"""
    try:o=E.Store(data).load()['entries']
    except ValueError:return None
    kept=_promised(data)
    if not o:return kept
    st=E.status(data)['places'];out=[];from_=sum(x['by_itself'] for x in st.values());told=sum(x['told'] for x in st.values())
    out.append(f'試して見つけたこと：ひとりで {from_}、教わって確かめたもの {told}'+(f"（そのうち、あとで思いちがいだと分かったもの {n}）" if (n:=sum(x['wrong_from_the_start'] for x in st.values())) else ''))
    from .wish import called
    for p,x in st.items():
        if x['world']=='janken' and x.get('with') and x['knows_now']:out.append(f"　・{called(x['with'])}のじゃんけん："+'、'.join(f"{_after(c)}{HANDS[(w+1)%3]}が多い" for c,w in x['knows_now'].items()))
    return (out+kept[0],{**st,'village':kept[1]}) if kept else (out,st)
COUNTS={'word':'約束','people':'人','self':'自分','truth':'正直'}
def _promised(data):
    try:x=P.status(data)
    except ValueError:return None
    if not x['villages']:return None
    v=x['villages'].values();t=lambda k:sum(y[k] for y in v);c=x['counts_for_it'];out=[f"約束の村：守った約束 {t('kept')}、守れなかった約束 {t('broken')}、まよった日 {t('torn')}、後悔した日 {t('regrets')}、ゆるしてもらえた回数 {t('was_forgiven')}",
        'いま大事にしているもの（生まれたときを 1 として）：'+'、'.join(f'{COUNTS[k]} {c[k]:.2f}' for k in sorted(c,key=lambda k:-c[k]))]
    reviews=[y['food_review'] for y in v if 'food_review' in y]
    if reviews:
        n=sum(q['asked'] for q in reviews)
        agreed=sum(q['agreed'] for q in reviews)
        learned=sum(q['learned_requests'] for q in reviews)
        out.append(f'食料のための早めの相談（記録が残っている分）：{n}回、うち了承{agreed}回。以前のたくわえ切れを思い出して相談することにしたのは{learned}回です。')
    if x['vowed']:out.append('誓ったこと：'+'、'.join(VOW[k].removeprefix('これからは、') for k in x['vowed']))
    if x.get('dear'):
        from .dear import called as what_
        from .wish import called
        out.append('いつのまにか、大切になったもの：'+'、'.join('「'+what_(d['what'],called)+'」'+(f"（{'、'.join(k+'は'+{'because':'、それのおかげ','worse':'、よくない','luck':'、たまたま','unknown':'、まだ分からない','either':'、ほかのものかもしれない'}[v] for k,v in d['found'].items())}）" if d['found'] else '') for d in x['dear']))
    return out,x
