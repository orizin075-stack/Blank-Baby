"""A person as its teacher (r33; evidence_gen4/PERSON_AS_TEACHER_R33_2026-12-23.md): run_tukuyo.py ... g4-teacher

Up to r32 every teacher was a program that answers in a fixed way. session() is what a person sees: a menu of numbers. The
child asks for what it cannot read (wish.talk), the person answers in their own words; they can also try it with a problem
of their own, look at how it is, and open again what it did not learn. A newborn has nothing to ask about, so it is shown a
few problems first (FIRST: written for this, none of them from a test set), which it cannot read yet.

What was said on both sides is kept in a file next to the individual, not in it: KIROKU.txt, every line as it was shown and
typed, and under it the same as data. It stays on this computer; nobody gets it unless the person sends it.
"""
from __future__ import annotations
import json,time
from pathlib import Path
from . import wish as Q,growth

SCHEMA='tukuyo.person_lessons/1';FILE='KIROKU.txt';DATA_BELOW='---- ここから下は、機械が読むところです ----'
# Problems of everyday life that it reads as wrongly or rightly as nothing: it holds them. Two of them cannot be told.
FIRST=('さらが4まいあります。1まいにりんごを3こずつのせると、2こあまりました。りんごは何こありますか。',
       'バスていに、こどもが1れつにならんでいます。あきさんの前に6人、うしろに9人います。みんなで何人ならんでいますか。',
       '72ページの本を、1日に8ページずつ読みます。5日読むと、のこりは何ページですか。',
       '長さ90cmのテープから、12cmのテープを5本切り取りました。のこりは何cmですか。',
       'おふろに水が40リットル入っています。1分に6リットルずつ、5分間入れました。水は何リットルになりましたか。',
       'さいふに500円あります。80円のあめを3こ買ってから、おばあちゃんに200円もらいました。さいふは何円になりましたか。',
       'お母さんは36才で、ゆうきさんはお母さんより28才年下です。妹はゆうきさんより3才年下です。妹は何才ですか。',
       'クッキーが50まいあります。6まいずつふくろに入れて、ふくろを7つ作りました。ふくろに入っていないクッキーは何まいですか。',
       'たろうさんは、おととい15分、きのうは10分さんぽをしました。きょうは、2日ぶんをあわせた時間より5分長くさんぽするつもりです。きょうは何分さんぽしますか。',
       'ろうそくの長さは20cmです。1時間に3cmずつみじかくなります。4時間たつと何cmになりますか。',
       '公園に犬が8ひきいます。そのうち3びきは白い犬です。ねこは何びきいますか。',
       'ゆみさんはケーキを2こ買って、900円はらいました。おつりは何円ですか。',
       # r37: one more of six topics, so that it can go on with what it was glad of, and ask ahead
       'ジュースが900mLあります。1日に150mLずつ4日間のみました。のこりは何mLですか。',
       'お金を300円持っています。120円のノートを4さつ買うには、あと何円いりますか。',
       'クラスの生徒が、1つの長いすに4人ずつ7つにすわると、3人がすわれませんでした。生徒は何人ですか。',
       '車で1時間に40kmずつ3時間走りました。目的地まではあと25kmです。ぜんぶで何kmの道のりですか。',
       '金魚が6ひきいます。えさを1ぴきに4つぶずつやると、3つぶあまりました。えさは何つぶありましたか。',
       'シールを36まい持っています。友だち5人に4まいずつあげます。シールは何まいのこりますか。')
MENU='1 教える　2 問題を出してみる　3 この子のようす　4 うまくいかなかった問題を、もう一度教えられるようにする　5 ほかの人が教える　6 いっしょに遊ぶ　7 わたしの話を聞く　0 おわる'

def show(data,texts):
    """problems it meets; those it cannot read it keeps, to ask about. How many it kept"""
    from . import api,life
    from tukuyo_v977.whole_state import sync
    n=0
    for t in texts:
        r=api.solve(t,llm='off',data=data);life.record(data,r,t);n+=r.get('answer') is None
    sync(data);return n

def how_it_is(data):
    """(lines a person can read, the same as data)"""
    from tukuyo_v977.whole_state import load_soul,trust_record,temper
    from tukuyo_v1022.lesson_outcome import relation
    from .topics import likes,NAMES
    es=growth.Unread(data).load()['entries'];s=load_soul(data);w=Q.status(data);who=Q.who_teaches(data);rel=relation(who);known=Q.known(data);betrayed={x.get('relation') for x in s.get('scars') or []}
    learned=[e['text'] for e in es.values() if e.get('grown') and (e.get('wish') or {}).get('came')==Q.LEARNED];left=[i for i,e in es.items() if Q.askable(e,[who],s)];again=Q.not_yet(es)
    from .feeling import now,words,memories,glad_about
    em=now(data);fond=[k for k,v in likes(s).items() if v>0][:3];x=w.get('lessons_asked_again') or {}
    from .trusting import lessons
    unsure=len(lessons(es,who));d={'wishes':w,'not_asked_again':unsure,'learned':len(learned),'left_to_ask':len(left),'not_learned':len(again),'trust':round(trust_record(s,rel),4),'in_doubt':rel in (s.get('doubts') or {}),'turned':(s.get('turned') or {}).get(rel),'scars':len(s.get('scars') or []),'feels':em,'temper':temper(s),'likes':fond,**({'teachers':{p:round(trust_record(s,relation(p)),4) for p in known}} if len(known)>1 else {})}
    def feels(p):
        t=trust_record(s,relation(p));how='まだよく知りません' if not w['asks'] and relation(p) not in (s.get('trust') or {}) else 'とても信じています' if t>=.85 else 'だいたい信じています' if t>=.7 else 'まだ、たしかめているところです' if t>=.5 else '信じられなくなっています'
        return f'{Q.called(p)}のことを：{how}（信頼 {t:.2f}、0〜1）'+('。いまは、少しうたがっています' if relation(p) in (s.get('doubts') or {}) else '')+('。裏切られた傷があります' if relation(p) in betrayed else '')
    out=[f'教わって読めるようになった言い方：{len(learned)}']+['　・'+x[:46]+('…' if len(x)>46 else '') for x in learned]
    out+=[f'これから聞きたい問題：{len(left)}　／　教わったけれど、まだ読めない問題：{len(again)}',*map(feels,known)]
    from .exploring import PLAY
    for p in dict.fromkeys([*known,who]):
        if PLAY+relation(p) in (s.get('trust') or {}):out.append(f'いっしょに遊ぶときの、{Q.called(p)}のことば：信頼 {trust_record(s,PLAY+relation(p)):.2f}'+('。いまは、少しうたがっています' if PLAY+relation(p) in (s.get('doubts') or {}) else '')+('。裏切られた傷があります' if PLAY+relation(p) in betrayed else ''))
    n=w['came'].get(Q.IN_DOUBT,0)
    if n:out.append(f'うたがっている教え（ほかの人に聞くまで、使わないもの）：{n}')
    out.append(f"いまの気持ち：{words(em)[0]}（おびえ {em['threat']:.2f}、快 {em['valence']:+.2f}。数で表した働きです）")
    g=glad_about(memories(data)) if em['valence']>0 else {}
    if g:d['glad_about']=g;out.append('うれしさの出どころ：'+'、'.join(f"{ {'learned':'教えてもらったこと','right':'先生の答えが合っていたこと','found':'試して見つけたこと','village':'約束の村でくらしたこと'}[k]} {v:+.2f}" for k,v in sorted(g.items(),key=lambda kv:-kv[1])))
    if w.get('went_on_because_glad'):out.append(f"うれしくて、にた問題をつづけて聞いた回数：{w['went_on_because_glad']}")
    if unsure:out.append(f'教わったことのうち、まだもう一度たしかめていないもの：{unsure}')
    if x:out.append(f"前に教わったことを、もう一度聞いた回数：同じ答え {x['said_the_same']}、ちがう答え {x['said_another']}")
    y=w.get('asked_ahead')
    if y:out.append(f"先に聞いておいた答えと、あとで教わった答えをくらべた回数：同じ {y['said_the_same']}、ちがう {y['said_another']}")
    z=w.get('asked_somebody_else')
    if z:out.append(f"ある人に教わったことを、ほかの人にも聞いた回数：同じ答え {z['the_same']}、ちがう答え {z['another']}"+(f"、どちらか分からないもの {z['cannot_tell']}" if z.get('cannot_tell') else '')+(f"、前のままにしたもの {z['kept']}" if z.get('kept') else ''))
    z=w.get('found_odd')
    if z:out.append(f"変だと思った教え：{z['times']}（そのうち、2回言われたもの：{z['insisted_on']}）")
    from . import looking_again as A
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    ev=load_events(event_path(data)) if event_path(data).is_file() else []
    seen=A.told(ev,es) if ev else [];why=A.why_so(ev,ev[0]['individual_id']) if ev else None
    out+=A.why_words(why,Q.called)
    if seen:
        d['looked_again']=seen;out.append(f'覚えたと思ったけれど、ちがっていて、見直した思い出：{len(seen)}')
        for x in seen[-3:]:out.append('　・「'+x['text'][:40]+('…' if len(x['text'])>40 else '')+'」'+(f"（{Q.called(x['of'])}に教わりました。"+(f"信じたのは、それまで確かめの答えが{x['right_in_a_row']}つつづけて合っていたからです" if x.get('right_in_a_row') else '')+'）' if x.get('of') else ''))
    from .playing import told_of
    y=told_of(data)
    if y:d['played']=y[1];out+=y[0]
    if fond:out.append('好きな話：'+'、'.join(NAMES[k][0] for k in fond if k in NAMES))
    return out,d

class Record:
    """what was shown and typed, line by line, and the same as data"""
    def __init__(s,folder,release,hear,say):
        s.p=Path(folder)/FILE;s.lines=[];s.steps=[];s.release=release;s._hear,s._say=hear,say;s.t0=time.time();s.before=''
        if s.p.is_file():
            old=s.p.read_text(encoding='utf-8');s.before,_,data=old.partition('\n'+DATA_BELOW+'\n')
            try:s.old=json.loads(data).get('sessions') or []
            except ValueError:s.old=[]
        else:s.old=[]
    def say(s,x):s.lines.append('子　：'+x);s._say(x)
    def hear(s,prompt):x=s._hear(prompt);s.lines.append('先生：'+x);return x
    def step(s,kind,since,**k):s.steps.append({'kind':kind,'seconds':round(time.time()-since,1),**k})
    def save(s,state):
        when=time.strftime('%Y-%m-%d %H:%M',time.localtime(s.t0));me={'release':s.release,'started':when,'minutes':round((time.time()-s.t0)/60,1),'steps':s.steps,'at_the_end':state}
        text=(s.before+'\n\n' if s.before else 'TUKUYO の記録。画面に出たことと、打ちこんだことが、そのまま入っています。このファイルは、あなたが送らないかぎり、だれにも届きません。\n\n')+f'==== {when}（{s.release}）====\n'+'\n'.join(s.lines)
        from tukuyo_common.atomic_fs import atomic_write_text
        s.p.parent.mkdir(parents=True,exist_ok=True);atomic_write_text(s.p,text+'\n'+DATA_BELOW+'\n'+json.dumps({'schema':SCHEMA,'sessions':[*s.old,me]},ensure_ascii=False)+'\n');return s.p

def _teach(data,r,who):
    t=time.time();x=Q.talk(data,r.hear,r.say,who);r.say(x['said']);g=x['took']
    r.step('teach',t,who=who,asked=(x['wish'] or {}).get('text'),review=bool((x['wish'] or {}).get('review')),also=(x['wish'] or {}).get('also'),typed=x['typed'],took=g and {k:g.get(k) for k in ('came','tests','learned','doubt','given_up','contradicted','put_aside','checked')});return bool(g)

def _somebody_else(data,r,who):
    """another person teaches from now on: their name"""
    t=time.time();r.say(f'いまの先生は、{Q.called(who)}です。これから教えてくれる人の名前を書いてください（かえないなら、空のまま）。');n=' '.join(r.hear('お名前 > ').split())[:40]
    if not n or Q.called(n)==Q.called(who):return who
    old=n in Q.known(data);r.say(f"{Q.called(n)}、{'また、おねがいします。' if old else 'はじめまして。よろしくおねがいします。'}");r.step('somebody_else',t,who=n);return n

def _try(data,r):
    r.say('問題を1つ書いてください。数が2つ以上出てきて、最後に「何こですか」のようにたずねる文です。');text=' '.join(r.hear('問題 > ').split());t=time.time()
    if not text:return
    a=Q.met(data,text)
    if a is None:r.say('これは、わたしには問題に見えませんでした。');r.step('try',t,text=text,answer=None,problem=False);return
    if a.startswith('この問題は'):r.say('まだ、ひとりでは答えられません。「1 教える」で、あとで聞くかもしれません。');r.step('try',t,text=text,answer=None,problem=True);return
    r.say(f'{a} だと思います。合っていますか（はい／いいえ）。');y=r.hear('> ').strip();right=None if not y else y.lower() in ('はい','合っている','合ってる','うん','y','yes','1');told=None
    if right is False:
        r.say('まちがえました。正しい答えを教えてください（わたしが今すぐ直すことはできませんが、記録に残ります）。');told=r.hear('答え > ').strip()
    r.step('try',t,text=text,answer=a,problem=True,right=right,told=told)

def _play(data,r,who):
    """a game with the person (playing.py); what was played is kept, also when it was stopped in the middle"""
    from . import playing as G,explored as E
    t=time.time();r.say('何をして遊びますか。　1 じゃんけん　2 霧の道をいっしょに歩く　3 約束の村');x=r.hear('番号 > ').strip().translate(str.maketrans('１２３','123'))
    if x=='1':w=E.draft(data,'janken',with_=who);won,drawn,lost,found,_=G.janken(w,r.hear,r.say);d={'game':'janken','won':won,'drawn':drawn,'lost':lost,'found':found}
    elif x=='2':w=E.draft(data,'fog',G.which_way(data));good,n,asked,said=G.fog(w,r.hear,r.say,who,Q.called(who));d={'game':'fog','went_well':good,'steps':n,'asked':asked,'told_truly':sum(a==b for a,b in said),'told':len(said)}
    elif x=='3':
        from . import promises as V
        w=V.draft(data,G.which_village(data),who);n,mine=G.village(w,r.hear,r.say,Q.called(who));d={'game':'village','days':n,'promised_me':mine}
        if w.steps:d.update({k:v for k,v in V.keep(data,w).items() if k in ('place','lived')})
        r.step('play',t,who=who,**d);return
    else:r.say('1 から 3 の番号を書いてください。');return
    if w.lived or w.t>w.start:d.update({k:v for k,v in E.keep(data,w).items() if k in ('place','lived','looked_again')})
    r.step('play',t,who=who,**d)

def session(data,hear,say,folder,release=''):
    """the whole of it, until the person ends it; where the record is"""
    r=Record(folder,release,hear,say);t=time.time()
    if not growth.Unread(data).load()['entries']:
        say('はじめまして。わたしは、文章題の読み方をおぼえている子です。はじめに、問題をいくつか見てみます。少し待ってください。')
        n=show(data,FIRST);say(f'{len(FIRST)}問のうち、{n}問がひとりでは読めませんでした。教えてください。');r.step('first',t,shown=len(FIRST),kept=n)
    who=Q.who_teaches(data)
    while True:
        say(MENU)
        try:x=hear('番号 > ').strip().translate(str.maketrans('０１２３４５６７','01234567'))
        except (EOFError,KeyboardInterrupt):x='0'
        try:
            if x=='0':break
            if x=='1':
                while _teach(data,r,who):
                    r.save(how_it_is(data)[1])
                    if r.hear('つづけて教えますか（はい／いいえ） > ').strip().lower() in ('いいえ','いや','やめる','n','no','0'):break
            elif x=='2':_try(data,r)
            elif x=='3':
                for l in how_it_is(data)[0]:say(l)
            elif x=='4':
                t=time.time();n=Q.once_more(data);r.say(f'{n}問を、もう一度教えてもらえるようにしました。' if n else 'もう一度教えてもらう問題は、いまはありません。');r.step('once_more',t,open_again=n)
            elif x=='5':who=_somebody_else(data,r,who)
            elif x=='6':_play(data,r,who)
            elif x=='7':
                from .telling import talk
                t=time.time();r.step('story',t,who=who,asked=talk(data,r.hear,r.say,who))
            else:say('0 から 7 の番号を書いてください。')
        except (EOFError,KeyboardInterrupt):say('ここでとめます。とちゅうのものは、おぼえていません。');break
        except Exception as e:                                   # nothing half done is left (each step is one transaction); it is told, and kept in the record
            say('うまくいきませんでした（'+type(e).__name__+'）。もう一度ためすか、記録を送ってください。');r.step('error',time.time(),error=type(e).__name__+': '+str(e)[:300])
        r.save(how_it_is(data)[1])
    p=r.save(how_it_is(data)[1]);say(f'ありがとうございました。記録はここにあります：{p}');return p
