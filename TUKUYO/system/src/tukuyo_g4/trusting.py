"""Is what this teacher says right? Asked with problems the child can answer itself (r29; evidence_gen4/SOUL_TESTS_R29_2026-12-23.md).

With two teachers or more the child learns what two of them agree on (wish.py). With one, nobody contradicts a lie. So
it asks that teacher, along with what it wants to know, the answer to a problem it makes itself: the words of a table a
person wrote, other amounts every time, and the answer from its own reading of the text - never from a reader it was
taught, which would test the teacher with the teacher's own word.

One who is wrong now and then is not found out by that: it cannot be told from one who slips. What it can notice is that
something it was taught was wrong (r32; SOUL_ASKS_AGAIN_R32_2026-12-23.md): every second one of the tests of a teacher it
believes is a problem that teacher has taught it, asked once more (again), the oldest first, each until it is said the
same twice. Another answer than then: one of the two is wrong, and it gives that one lesson up and asks for it anew.
When nothing is left to ask for, it goes on with the lessons not yet asked again, LESSONS at a time, of a teacher it trusts
(r34, review; SOUL_ASKS_AGAIN_TO_THE_END_R34_2026-12-24.md): up to r33 they stayed as they were, and wrong ones among them.

  how often   until it was right about NEED of them in a row, nothing is learned on its word alone; then one goes along with
              as many of the asks as the soul is wary (wariness 0.5: every second one); one wrong answer, and it starts again
              (and with every one while it is not trusted, or in doubt)
  believed    NEED in a row, trusted at least law 5's TRUSTED, and right about everything it was asked this time
  not right   the soul lives a parent_error as heavy as its trust was, and what the child learned on this teacher's word
              alone since the last time it was right is given up (wish.py takes it back)

A teacher who answers these rightly and lies about the rest is not found out by them; nor is one who tells the same lie twice.
That is what asking ahead is for (r37, ahead.py): the answer of a problem it means to ask about later goes along too, and the
problems it can answer itself are about the topic it is gladdest of (about; NOTICES_R37_2026-12-24.md).
"""
from __future__ import annotations
import hashlib,math,random

NEED=2            # right in a row before it learns on their word alone; more while it is uneasy (r35, feeling.need)
KNOWN='@known';AGAIN='@again';LESSONS=3
_N='Tom Ann Ben Mia Sam Lucy Jack Emma Leo Nina'.split();_T='apples pencils stickers marbles books coins shells cards'.split()
_J='りんご みかん クッキー あめ ビー玉 シール カード えんぴつ'.split()
# (the words, the amounts, the answer by the person who wrote them: only the measuring tools use the last)
MADE=[
 ('There are {a} {t} in a box and {b} {t} in a bag. How many {t} are there in all?',lambda r:(r(3,89),r(3,89)),lambda a,b:a+b),
 ('{n} bought {a} {t} on Monday and {b} {t} on Tuesday. How many {t} did {n} buy in all?',lambda r:(r(3,89),r(3,89)),lambda a,b:a+b),
 ('{t} for a class: {a} {t} are shared equally among {b} children. How many {t} does each child get?',lambda r:(lambda b:(b*r(3,12),b))(r(3,12)),lambda a,b:a//b),
 ('{n} had {a} {t}. {n} gave {b} {t} to {m}. How many {t} does {n} have left?',lambda r:(lambda b:(b+r(2,60),b))(r(2,40)),lambda a,b:a-b),
 ('{n} had {a} {t}. {m} gave {n} {b} more {t}. How many {t} does {n} have now?',lambda r:(r(3,89),r(3,89)),lambda a,b:a+b),
 ('There are {a} boxes with {b} {t} in each box. How many {t} are there in all?',lambda r:(r(3,19),r(3,29)),lambda a,b:a*b),
 ('{n} has {a} {t}. {m} has {b} more {t} than {n}. How many {t} does {m} have?',lambda r:(r(3,89),r(3,40)),lambda a,b:a+b),
 ('{t}が{a}個あります。{b}個食べました。残りは何個ですか。',lambda r:(lambda b:(b+r(2,60),b))(r(2,40)),lambda a,b:a-b),
 ('1箱に{t}が{a}個入っています。{b}箱では全部で何個ですか。',lambda r:(r(3,24),r(3,19)),lambda a,b:a*b),
 ('1個{a}円の{t}を{b}個買いました。代金は何円ですか。',lambda r:(10*r(2,30),r(3,9)),lambda a,b:a*b),
 ('{t}が{a}個、{u}が{b}個あります。あわせて何個ですか。',lambda r:(r(3,89),r(3,89)),lambda a,b:a+b)]

# r37: the same about one topic (topics.py): in English other things in the same words, in Japanese words of their own
ABOUT={'animals':'dogs cats birds ducks fish frogs'.split(),'travel':'cars trucks boats bikes tickets trains'.split(),'nature':'flowers leaves rocks shells seeds roses'.split(),'home':'chairs hats socks shirts baskets bags'.split(),
       'food':'apples cookies oranges eggs carrots muffins'.split(),'play':'marbles stickers toys balls cards balloons'.split(),'school':'pencils books crayons pages notebooks erasers'.split(),'money':'coins quarters dimes pennies nickels dollars'.split()}
_more=lambda r:(lambda b:(b+r(2,60),b))(r(2,40));_two=lambda r:(r(3,89),r(3,89));_few=lambda r:(r(3,24),r(3,19))
_add,_less,_times=(lambda a,b:a+b),(lambda a,b:a-b),(lambda a,b:a*b)
ABOUT_JA={
 'animals':[('犬が{a}ひき、ねこが{b}ひきいます。あわせて何びきですか。',_two,_add),('鳥が{a}わいます。{b}わとんでいきました。残りは何わですか。',_more,_less),('金魚が{a}ひきいます。{b}ひきもらいました。全部で何びきですか。',_two,_add)],
 'travel':[('電車に{a}人のっています。{b}人おりました。残りは何人ですか。',_more,_less),('バスに{a}人のっています。{b}人のってきました。全部で何人ですか。',_two,_add),('1台の車に{a}人のれます。{b}台では全部で何人のれますか。',_few,_times)],
 'nature':[('どんぐりが{a}個あります。{b}個あげました。残りは何個ですか。',_more,_less),('貝が{a}個、石が{b}個あります。あわせて何個ですか。',_two,_add),('花が{a}本、木が{b}本あります。あわせて何本ですか。',_two,_add)],
 'school':[('本が{a}さつあります。{b}さつかりました。全部で何さつですか。',_two,_add),('えんぴつが{a}本あります。{b}本あげました。残りは何本ですか。',_more,_less),('1箱にえんぴつが{a}本入っています。{b}箱では全部で何本ですか。',_few,_times)],
 'home':[('家にいすが{a}こあります。{b}こふえました。全部で何こですか。',_two,_add),('服が{a}まい、くつ下が{b}まいあります。あわせて何まいですか。',_two,_add)],
 'play':[('カードが{a}まいあります。{b}まいあげました。残りは何まいですか。',_more,_less),('ビー玉が{a}個、シールが{b}個あります。あわせて何個ですか。',_two,_add)],
 'food':[('りんごが{a}個あります。{b}個食べました。残りは何個ですか。',_more,_less),('みかんが{a}個、いちごが{b}個あります。あわせて何個ですか。',_two,_add)],
 'money':[('1個{a}円のけしゴムを{b}個買いました。代金は何円ですか。',lambda r:(10*r(2,30),r(3,9)),_times)]}

def make(*seed,about=None,ja=False):
    """a problem of its own: (text, the answer by the formula of the table). The same seed, the same problem. about: a topic (r37)"""
    if about in ABOUT:return _make_about(about,ja,*seed)
    r=random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r29:'+':'.join(map(str,seed))).encode()).digest()[:8],'big'))
    words,amounts,by=r.choice(MADE);ja=not words.isascii();n,m=r.sample(_N,2);t,u=r.sample(_J if ja else _T,2)
    if ja and '食べ' in words:t=r.choice(_J[:4])
    a,b=amounts(r.randint)
    if a==b:a+=1
    return words.format(n=n,m=m,t=t,u=u,a=a,b=b),str(by(a,b))

def _make_about(about,ja,*seed):
    from .topics import topic
    for k in range(40):
        r=random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r37:'+':'.join(map(str,(about,*seed,k)))).encode()).digest()[:8],'big'))
        words,amounts,by=r.choice(ABOUT_JA[about] if ja else [m for m in MADE if m[0].isascii()]);n,m=r.sample(_N,2);a,b=amounts(r.randint);a+=a==b
        x=words.format(n=n,m=m,t=r.choice(ABOUT[about]),a=a,b=b)
        if topic(x)==about:break
    return x,str(by(a,b))

def tests(data,n,ja,*seed,about=None):
    """n problems it can answer by a reading that is its own, in Japanese or in English: [{'text', 'answer'}]. about: of this topic (r37), as far as it can"""
    from . import growth
    out=[]
    for i in range(60*n):
        if len(out)==n:break
        t,_=make(*seed,i,about=about if i<20*n else None,ja=bool(ja))
        if bool(growth.JA.search(t))!=bool(ja):continue
        a=growth.alone(data,t)
        if a and a[1] in ('own','v1022') and t not in [x['text'] for x in out]:out.append({'text':t,'answer':a[0]})
    return out

def _asked(entries,teacher):
    """the asks of this teacher alone that were answered, in their order: the wishes, and those that only ask again (r34)"""
    return sorted((t for e in entries.values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] if t.get('of')==1 and t['to']==[teacher] and 'heard' in t),key=lambda t:t['seq'])

def standing(entries,teacher):
    """how this teacher did when it was the only one, from the record of the asks: right in a row, asks since then, the
    last time it was right, how many it was asked, was the last test a lesson asked again. One who only says again what it
    said is not shown to be right by that, but where the lesson is of a time that a test has closed (verified)"""
    ts=_asked(entries,teacher);row=since=asked=wrong=0;last=0;again=only=False
    for t in ts:
        since+=row>=NEED;ok=True
        for x in t.get('tests') or []:
            if x.get('right') is None:ok=False;continue
            asked+=1
            if x.get('again'):ok&=bool(x['right'] and x.get('verified'));wrong+=not x['right'];continue
            if x['right']:row+=1
            else:row=since=0;ok=False;wrong+=1
        if t.get('tests') and ok:last=t['seq']
        if t.get('tests'):again=any(x.get('again') for x in t['tests']);only=all(x.get('again') for x in t['tests'])
    return {'row':row,'since':since,'last_right':last,'asked':asked,'wrong':wrong,'again':again,'only_again':only}

def lesson_trust(soul,rel):
    """how far it believes them in lessons: its trust in them, and where they were wrong more often than right when they went along with it
    somewhere (exploring.py), that much more has been against them. That they were honest there says little of what they teach: it adds nothing (r42)"""
    from tukuyo_v977.whole_state import trust_record
    from .exploring import PLAY
    p=(soul.get('trust') or {}).get(PLAY+rel);less=p['failed']-p['held'] if p else 0.0
    if less<=0:return trust_record(soul,rel)
    r=(soul.get('trust') or {}).get(rel) or {'held':0.0,'failed':0.0};return round((1+r['held'])/(2+r['held']+r['failed']+less),6)

def due(entries,soul,teacher,need=NEED):
    """how many go along with the next ask (never more than NEED at once)"""
    from tukuyo_v977.whole_state import temper,TRUSTED
    from tukuyo_v1022.lesson_outcome import relation
    s=standing(entries,teacher)
    if s['row']<need:return min(NEED,need-s['row'])
    # right again, but not trusted yet, or in doubt (soul laws 7 and 8: it trusted them well, and they failed it): each ask is a chance
    if lesson_trust(soul,relation(teacher))<TRUSTED or relation(teacher) in (soul.get('doubts') or {}):return 1
    w=temper(soul)['wariness'];k=s['since']+1;return int(math.floor(w*k)>math.floor(w*(k-1)))

def again(entries,teacher,need=NEED):
    """a lesson to ask about once more, where one test is due: {'text', 'answer' (as it was told), 'again': whose, 'verified'},
    or None: ask what it knows. Every second time, and never before NEED of what it knows were right in a row"""
    s=standing(entries,teacher)
    if s['row']<need or s['again']:return None
    return next(iter(lessons(entries,teacher,s)),None)

def lessons(entries,teacher,s=None):
    """what it learned on this teacher's word alone and has not asked again, the oldest first (not what they could not say when asked again)"""
    last=(s or standing(entries,teacher))['last_right'];t=lambda e:e['wish']['turns'][-1]
    ls=sorted((t(e)['seq'],i) for i,e in entries.items() if e.get('grown') and (e.get('wish') or {}).get('came')=='learned' and t(e).get('alone') and t(e)['to']==[teacher] and not t(e).get('again') and not t(e).get('not_said_again'))
    return [{'text':entries[i]['text'],'answer':entries[i]['wish']['said'][teacher]['answer'],'again':i,'verified':seq<=last} for seq,i in ls]

def review(entries,soul,teacher,need=NEED):
    """nothing is left to ask for: (how many problems it knows, which lessons) it asks this teacher about now; None when there
    is no need, when it does not trust them (they would take from it what it learned well), or when they just could not say
    what it knows"""
    from tukuyo_v977.whole_state import TRUSTED
    from tukuyo_v1022.lesson_outcome import relation
    s=standing(entries,teacher);ls=lessons(entries,teacher,s)
    if not ls or lesson_trust(soul,relation(teacher))<TRUSTED:return None
    before=_asked(entries,teacher)[-1]
    if before.get('review') and any(x.get('right') is None and not x.get('again') for x in before['tests']):return None
    if s['row']<need:return min(NEED,need-s['row']),[],ls[0]['again']
    now=ls[:LESSONS];return int(s['only_again'] or not all(x['verified'] for x in now)),now,ls[0]['again']

def judge(entries,turn,said,soul,need=NEED):
    """what it said to the tests of this ask, written into the turn. Returns (believed?, was it wrong about one?, what the
    soul lives of it)"""
    from tukuyo_v977.whole_state import trust_record,TRUSTED,_apply_experience_mutation
    from tukuyo_v1022.lesson_outcome import relation,LAW
    from .self_code import _same
    import copy
    from . import ahead
    t=turn['to'][0];rel=relation(t);also=ahead.heard(entries,turn,said.get('also'));lived=[];z=copy.deepcopy(soul);all_right=True
    for i,x in enumerate(turn.get('tests') or []):
        a=also[i] if i<len(also) else None
        if a is None:
            x['right']=None;all_right=False
            if x.get('again') in entries:entries[x['again']]['wish']['turns'][-1]['not_said_again']=turn['seq']      # not asked about it for ever
            continue
        x['said']=a;x['right']=bool(_same(a,x['answer']));th='g4:asked'+(AGAIN if x.get('again') else KNOWN)
        if x.get('again') in entries and x['right']:entries[x['again']]['wish']['turns'][-1]['again']=turn['seq']      # said the same twice
        lived.append(('parent_help',0.4,0.2,th,rel) if x['right'] else ('parent_error',-0.3,round(max(0.2,trust_record(z,rel)),6),th,rel))
        z=_apply_experience_mutation(z,*lived[-1],law=LAW);all_right&=x['right']
    turn['heard']=True
    row=standing(entries,t)['row'];return all_right and row>=need and lesson_trust(z,rel)>=TRUSTED,any(x.get('right') is False and not x.get('again') for x in turn.get('tests') or []),lived
