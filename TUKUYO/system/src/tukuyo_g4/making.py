"""Problems like the one it could not read, made by the child itself: the teacher only answers (r39; evidence_gen4/OWN_EXAMPLES_R39_2026-12-25.md).

Up to r38 a way of putting a problem was learned from examples a teacher wrote: three sentences with other amounts, names and
things. Almost all of a person's work was writing them. Here it writes them:

  amounts  the answer to the first problem leaves few calculations (meanings: those of taught.py that give it). It takes new
           amounts of about the same size with which each of these comes out whole and above nothing, and each to another answer
           (pick): one or two answers tell which it is. The one of 'for each' (in 1 day), a share or a place in a row stays
  words    a name for a name, a thing counted for another of its own words (words). With the amounts alone changed it would read
           nothing but the very same names and things
  thought  first it tries it in thought: were it this calculation, would it learn from these? (taught.why_not). Words from which
           it would not are changed; when it would from none, it spares the teacher the asking
  lesson   it asks one problem after the other until it can tell the way of reading. An answer that goes with no calculation the
           others leave is asked about once more, there and then: a slip is put right before it is learned

It is not told which calculation is right, and does not say which it thinks of. What it learns is what the answers say: of a
teacher who gives wrong answers by one calculation it learns that one (that is for ahead.py and sense.py to notice).
"""
from __future__ import annotations
import hashlib,itertools,random,re
from fractions import Fraction
from . import numbers as N,taught as T

MOST=5;STYLES=5                                                   # problems of its own in one lesson; choices of words it tries in thought
# one more example may settle these
FINER=('AMBIGUOUS_MEANING','DOES_NOT_CARRY_OVER','ANOTHER_ANSWER_WITHOUT_THE_EXAMPLE','NO_EXPRESSION_GIVES_THE_ANSWERS','ANOTHER_RULE_FITS')
HE='Tom Ben Sam Jack Leo'.split();SHE='Ann Mia Lucy Emma Nina'.split();SURNAMES='Smith Brown Green Hill King Baker'.split()
PEOPLE='students children friends players visitors workers'.split()
THINGS='apples pencils stickers marbles books coins shells cards'.split()
JA_THINGS=[x.split() for x in ('りんご みかん いちご もも なし','クッキー ドーナツ あめ チョコ','ケーキ パン','おかし おもちゃ','ジュース 牛乳','にんじん だいこん きゅうり','犬 ねこ','金魚 めだか','うさぎ にわとり','えんぴつ ペン クレヨン',
 'ノート 絵本','シール カード 色紙 切手','どんぐり 貝 ビー玉','ブロック つみ木','いす つくえ','電車 バス','お母さん お父さん','妹 弟','兄 姉')]
JA_NAMES='あき ゆうき はると さくら けん みお'.split()
_KIN=re.compile('[父母兄姉弟妹子人方客店先生]|おば|おじ|みな')
_JA_NAME=re.compile(r'(?<![ぁ-んァ-ヶー一-龠\d０-９])([ぁ-んァ-ヶ一-龠]{2,5}?)(?=(?:さん|くん|ちゃん)[はがをにのともへ、。])')
_EACH=re.compile(r'\s*(?:[^\s\d]{1,3}?(?:に|の|分|あたり)|[^\s\d]{1,3}\d|れつ)')      # 1まいに、1つの、1人分、1個80円: the one of 'for each'; not 1こあまりました
_PERSON=re.compile(r'(?:students?|child(?:ren)?|kids|friends?|players?|visitors?|workers?|customers?|people|girls|boys|passengers|guests|teachers|members|men|women|fans|riders)$')
_UNITS=frozenset('''dollars cents miles feet inches yards meters centimeters kilometers pounds ounces grams kilograms liters gallons degrees points
times years days weeks months hours minutes seconds dimes nickels pennies quarters is was has does its this'''.split())
_DOES=r"(?:'s)?\s+(?:has|had|have|bought|buys|gave|gives|got|gets|is|was|went|wants|wanted|made|makes|found|needs|collected|picked|baked|sold|put|saw|ate|can|did|\w+ed)\b"
_TITLE=r'\b(?:Mr|Mrs|Ms|Dr|Miss)\.?\s+([A-Z][a-z]+)'

def _rng(*k):return random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r39:'+':'.join(map(str,k))).encode()).digest()[:8],'big'))

class Problem:
    """the problem it could not read: its amounts, and which of them it may change"""
    def __init__(s,text):
        s.text=' '.join(str(text).split());s.ns=N.find(s.text);s.ja=bool(T.JA.search(s.text));s.values=[None if n.value is None else Fraction(n.value) for n in s.ns]
        s.free=[i for i,n in enumerate(s.ns) if s.values[i] is not None and s.values[i].denominator==1 and n.kind not in ('ordinal','percent') and (s.values[i]>1 or s.values[i]==1 and s.ja and not _EACH.match(s.text[n.end:]))]
        s.few=[bool(re.match(r'\s*つ(?!ぶ)',s.text[n.end:])) for n in s.ns]      # 9つ, but not 10つ

def meanings(p,rows,cap=400):
    """rows [(values, answer)] -> the calculations that give every answer, [(which amounts, tree)]: with all it may change if that is
    possible (one that stays only when these alone cannot, as taught._meaning), else with fewer of them"""
    still=[i for i in range(len(p.ns)) if i not in p.free and p.values[i] is not None]
    for k in range(len(p.free),0,-1):
        for e in range(len(still)+1):
            if k+e>T.MAX_AMOUNTS:continue
            out=[(use,t) for a in itertools.combinations(p.free,k) for b in itertools.combinations(still,e) for use in (tuple(sorted(a+b)),)
                 for _,t in T._expressions(k+e) if all(T._val(t,[v[i] for i in use])==x for v,x in rows)]
            if out:return out[:cap]
    return []

def sensible(tree,v):
    """its value when everything on the way is whole and above nothing, else None"""
    if isinstance(tree,int):return v[tree]
    op,a,b=tree;x,y=sensible(a,v),sensible(b,v)
    if x is None or y is None:return None
    z=x+y if op=='+' else x-y if op=='-' else x*y if op=='*' else x/y
    return z if z>=1 and z.denominator==1 else None

def _step(x):return next((s for s in (100,50,10) if x>=2*s and x%s==0),1)

def pick(p,ways,r,taken,tries=600):
    """new amounts, or None: every calculation still possible comes out sensible, and each to another answer, as far as that can be"""
    use=sorted({i for u,_ in ways for i in u}&set(p.free)) or p.free;best=None
    for k in range(tries):
        wide=k>=tries//2;v=list(p.values)                         # not found near the old ones: further away
        for i in use:
            o=p.values[i];s=1 if wide else _step(o);lo,hi=(2,9) if p.few[i] or o<10 and not wide else (2,max(19,2*o)) if wide or o<20 else (o*2/3,o*3/2)
            v[i]=Fraction(r.randint(max(1,-(-lo//s)),max(2,int(hi//s)))*s)
        if tuple(v) in taken or any(v[i]==p.values[i] or v[i]<2 for i in use) or len({v[i] for i in use})<len(use):continue
        if not wide and any((p.values[i]<p.values[j])!=(v[i]<v[j]) for i,j in itertools.combinations(use,2) if p.values[i]!=p.values[j]):continue
        got=[sensible(t,[v[i] for i in u]) for u,t in ways];ok=[g for g in got if g is not None];score=(len(got)-len(ok),len(ok)-len(set(ok)))
        if best is None or score<best[0]:best=(score,v)
        if score==(0,0):return v
    return best[1] if best and (not ways or best[0][0]<len(ways)) else None

def words(p,style,k):
    """[(old, new)] of the names and things its k-th problem changes; style: which of its words"""
    r=_rng('words',p.text,style);t=p.text;nth=lambda xs:xs[k%len(xs)]
    if style==STYLES-1:return []                                  # the amounts alone
    if p.ja:
        out=[]
        for g in JA_THINGS:
            c=[x for x in g if x not in t];r.shuffle(c)
            for w in g:
                at=[m.span() for m in re.finditer(re.escape(w),t)]
                if c and at and all((a==0 or not re.match('[ァ-ヶー一-龠]',t[a-1])) and re.match(r'[がはをのとにもへやで、。]|\d|[０-９]|$',t[b:b+1]) for a,b in at):out.append((w,nth(c)));break
        c=[x for x in JA_NAMES if x not in t];r.shuffle(c);who=[w for w in dict.fromkeys(_JA_NAME.findall(t)) if not _KIN.search(w) and not re.search('[はがを]',w[1:])]
        return out+[(w,c[(k*len(who)+i)%len(c)]) for i,w in enumerate(who) if c and len(who)<=len(c)]
    from .topics import topic
    from .trusting import ABOUT
    fresh=lambda xs:[x for x in dict.fromkeys(xs) if x not in t.lower() and T._singular(x)!=x];about=topic(t);near=fresh([*(ABOUT.get(about,[]) if about!='money' else []),*THINGS])[:6];folk=fresh(PEOPLE)
    things=[]
    for n in p.ns:
        m=re.match(r"((?:\s[a-z]+){0,2}?)\s([a-z]{3,}s|children|people|men|women)\b",t[n.end:n.end+60])
        if m and m[2] not in things and m[2] not in T.NOT_THINGS and m[2] not in _UNITS and (_PERSON.match(m[2]) or T._singular(m[2])!=m[2]):things.append(m[2])
    out=[];r.shuffle(near);r.shuffle(folk);n=[0,0]
    for w in things:
        j=bool(_PERSON.match(w));c=(near,folk)[j]
        if len(c)>=2*n[j]+2:out.append((w,c[2*n[j]+k%2]));n[j]+=1
    last=list(dict.fromkeys(re.findall(_TITLE,t)));he,she=(bool(re.search(r'\b(?:'+x+r')\b',t,re.I)) for x in ('he|his|him','she|her|hers'))
    c=[x for x in SURNAMES if x not in t];r.shuffle(c);out+=[(w,c[(k*len(last)+i)%len(c)]) for i,w in enumerate(last)]
    if he and she:return out                                      # who is who would have to be guessed: the names stay
    who=[w for w in dict.fromkeys(re.findall(r'\b[A-Z][a-z]+\b',t)) if w not in T.NOT_NAMES and w not in last and w not in ('Mr','Mrs','Ms','Dr','Miss') and re.search(r'\b'+w+_DOES+r'|\b(?:does|did|will|can|to|and|than|for)\s+'+w+r'\b',t)]
    c=[x for x in (HE if he else SHE if she else HE+SHE) if x not in t];r.shuffle(c);return out+[(w,c[(k*len(who)+i)%len(c)]) for i,w in enumerate(who) if len(who)<=len(c)]

def write(p,v,changes):
    """the problem with these amounts and these words"""
    s='';at=0
    for n,x,o in zip(p.ns,v,p.values):s+=p.text[at:n.start]+(p.text[n.start:n.end] if x==o else f'\x00{x}\x00');at=n.end
    s+=p.text[at:]
    for i,(a,_) in enumerate(changes):
        if p.ja:s=s.replace(a,f'\x01{i}\x01');continue
        s=re.sub(r'\b'+a+r'\b',f'\x01{i}\x01',s)
        if a[0].islower():s=re.sub(r'\b'+T._singular(a)+r'\b',f'\x02{i}\x02',s)
    for i,(_,b) in enumerate(changes):s=s.replace(f'\x01{i}\x01',b).replace(f'\x02{i}\x02',T._singular(b))
    return s.replace('\x00','')

def one_more(p,rows,style,k,*seed):
    """the k-th problem it makes, from what it was told so far, rows [(values, answer)]: (text, values), or None"""
    v=pick(p,meanings(p,rows),_rng(*seed,p.text,k),{tuple(v) for v,_ in rows}) if p.free and len(p.free)<=T.MAX_AMOUNTS+2 else None
    return None if v is None else (write(p,v,words(p,style,k)),v)

def in_thought(p,answer,*seed):
    """(the words to take, None), or (None, why it would learn from none it can make), were the calculation one of those that give this answer"""
    ways=meanings(p,[(p.values,answer)]);why=None
    if len(ways)>8:return 0,None                                  # too many to think of: it asks
    for style in range(STYLES):
        no=[]
        for u,t in ways:
            rows=[(p.values,answer)];ex=[{'text':p.text,'answer':str(answer)}]
            for k in range(T.MIN_EXAMPLES-1):
                z=one_more(p,rows,style,k,*seed,'thought');a=sensible(t,[z[1][i] for i in u]) if z else None
                if a is None:break
                rows.append((z[1],a));ex.append({'text':z[0],'answer':str(a)})
            no.append(T.why_not(ex) if len(ex)>=T.MIN_EXAMPLES else 'NOTHING_MORE_TO_ASK')
        if not all(no) or any(x in FINER for x in no):return style,None
        why=why or no[0]
    return None,why

def lesson(text,answer,ask,look,*seed):
    """it makes the examples and asks for the answers. ask(text) -> the answer, or None (it cannot be told, or is not known);
    look(text, answer) -> the answer, looked at once more, because no calculation it knows gives it, or none that goes with the others.
    {'answer', 'examples': [{'text','answer'}], 'why': None or why it finds no way of reading, 'asked', 'looked'}"""
    p=Problem(text);rows=[[p.values,Fraction(str(answer)),p.text]];c={'asked':0,'looked':0}
    told=lambda rs:[{'text':t,'answer':str(a)} for _,a,t in rs];out=lambda why,rs=None:{'answer':str(rows[0][1]),'examples':told((rs or rows)[1:]),'why':why,**c}
    fit=lambda rs:meanings(p,[(v,a) for v,a,_ in rs])
    def again(j):
        for _ in range(2):                                        # once more, when what they put it right to does not go either
            c['looked']+=1;a=look(rows[j][2],str(rows[j][1]))
            if a is None or Fraction(str(a))==rows[j][1]:return
            rows[j][1]=Fraction(str(a))
            if fit(rows):return
    if not p.free or len(p.free)>T.MAX_AMOUNTS+2:return out('NO_AMOUNT_TO_CHANGE')
    if not fit(rows):
        again(0)
        if not fit(rows):return out('NO_EXPRESSION_GIVES_THE_ANSWERS')
    style,why=in_thought(p,rows[0][1],*seed);missed=0
    if why:return out(why)
    while c['asked']<MOST:
        z=one_more(p,[(v,a) for v,a,_ in rows],style,c['asked'],*seed)
        if not z:return out('NOTHING_MORE_TO_ASK')
        a=ask(z[0]);c['asked']+=1
        if a is None:
            missed+=1
            if missed>1:return out('NOT_ANSWERED')
            continue
        rows.append([z[1],Fraction(str(a)),z[0]])
        for j in [len(rows)-1,*range(len(rows)-1)]:               # the newest first; then those without which the others go together
            if fit(rows):break
            if len(rows)<3 or fit(rows[:j]+rows[j+1:]):again(j)
        ways=fit(rows)
        if not ways:return out('NO_EXPRESSION_GIVES_THE_ANSWERS')
        used={i for u,_ in ways for i in u};good=[r for r in rows if all(r[0][i]==p.values[i] for i in p.free if i not in used)]      # an amount that says nothing must stay
        if len(good)>=T.MIN_EXAMPLES:
            why=T.why_not(told(good))
            if why is None or why not in FINER:return out(why,good)
    return out(T.why_not(told(rows)) or 'DOES_NOT_CARRY_OVER')
