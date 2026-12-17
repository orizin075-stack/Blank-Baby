"""r23: three more English forms, as third-party problems write them. No LLM.

Tried after the other English forms (reader.read). Each needs a fixed number of numbers in the text (an optional 1
aside), a question of its own, and the roles of the numbers told apart by the words around them; anything else is left
unread. The checker (check.py) verifies each reading on its own.

  difference   two numbers, and 'What's the difference between ...?'        larger - smaller
  ratio        'the ratio of A to B was 2:1. If A was 14, ... combined?'      14 * (2 + 1) / 2  (or the other part: 14 * 1 / 2)
  each_holds   'If each box contains 5 bars, how many boxes will he need to sell (849 bars)?'   ceil(849 / 5)
               'Each house needs 6 sinks. ... 266 sinks, how many houses would that cover?'     floor(266 / 6)
  same_total   'eight cold drinks and three hot drinks. How many drinks did they sell total?'   every number of the text
               is of the thing asked, and nothing is taken away or compared                        8 + 3
  each_times   'three packs of glue sticks with seven glue sticks in each pack ... total?'      3 * 7

Measured on the ASDiv development half A (evidence_gen4/READING_ASDIV_R23_2026-12-17.md)."""
from __future__ import annotations
import re
from fractions import Fraction
from . import numbers as N
from .forms_en import _Spec
from .reader_en import sentences
from .forms_division_en import sing,_after,one_holder,names_told

FORM='tukuyo.g4.forms_relations_en/1'
KINDS=set('red blue green yellow black white pink purple orange brown gray grey gold silver big small large little tall short long '
          'old new young hot cold first second third last left right upper lower boys girls adults children men women'.split())
STOPW={'the','a','an','of','to','was','were','is','are','be','been','that','who','which','his','her','their','its','in','on','at',
       'for','with','by','and','or','if','there','it','he','she','they','we','you','i','had','has','have','did','do','does','what',
       'how','many','much','compared','ratio','than','then','so','still'}
LEMMA={'won':'win','wins':'win','lost':'lose','loses':'lose','losses':'lose','loss':'lose','sold':'sell','sells':'sell','bought':'buy',
       'buys':'buy','ate':'eat','eats':'eat','voted':'vote','votes':'vote','finished':'finish','finishes':'finish'}


def _time_one(text,n):
    """'One day, ...', 'one afternoon': a time, not an amount"""
    return n.value==1 and n.raw.lower()=='one' and re.match(r"\s+(?:day|morning|afternoon|evening|night|weekend|summer|winter)\b",text[n.end:n.end+12],re.I) is not None

def _nums(text,k):
    nums=[n for n in N.find(text) if not N.optional(n,text) and not _time_one(text,n)]
    if len(nums)!=k or any(n.value<0 for n in nums):return None
    return nums

class _S(_Spec):
    """the spec of these forms: the numbers of a time ('One day') are declared, with the reason"""
    def __init__(s,text,nums):
        super().__init__(text,N.find(text))
        s._mine=nums
        for i,n in enumerate(s.nums):
            if _time_one(text,n):s.unused(i,'a time (one day), not an amount')
    def bind(s,name,k,unit='1',about=''):
        n=s._mine[k];k=next(i for i,x in enumerate(s.nums) if x.start==n.start)
        return super().bind(name,k,unit,about)


def _words(s):
    """the words that say what a thing is: single capital letters kept as names ('candidate A'), the rest lower case,
    without the small words; plurals and some verb forms as one word"""
    out=set()
    for m in re.finditer(r"[A-Za-z]+",s):
        w=m.group()
        if len(w)==1 and w.isupper():out.add('name:'+w);continue
        w=w.lower()
        if w in STOPW:continue
        w=LEMMA.get(w,w);out.add(LEMMA.get(sing(w),sing(w)))
    return out


def _done(s,ask,unit,form):
    r=s.done(ask,unit,form)
    if r:r['spec']['reader']=FORM+':'+form
    return r


def read(text):
    try:
        for f in (_difference,_ratio,_each_holds,_same_total,_each_times):
            r=f(text)
            if r and names_told(text) and (f in (_same_total,_difference) or one_holder(text,[n for n in N.find(text) if not N.optional(n,text) and not _time_one(text,n)])):return r
    except (ArithmeticError,ValueError,KeyError,IndexError,TypeError,AttributeError,re.error):
        return None
    return None


# ---- what's the difference between ... -----------------------------------------------------------
def _difference(text):
    ss=sentences(text);nums=_nums(text,2)
    if not ss or not nums:return None
    a,b=ss[-1];q=text[a:b]
    m=re.match(r"\s*(?:if\s[^?]*?,\s*)?(?P<q>what(?:'s| is) the difference between\b)",q,re.I)
    if not m:return None
    a=a+m.start('q')
    if any(n.start>=a for n in nums):return None            # the numbers are told before the question
    # a kind the story does not tell ('3 red pens and 8 blue pens ... red pens and green pens')
    told={w.lower() for w in re.findall(r"[A-Za-z]+",text[:a])}
    if any(w.lower() in KINDS and w.lower() not in told for w in re.findall(r"[A-Za-z]+",text[a:b])):return None
    # each number is of a thing the question asks about, or of a measure, or of nothing said ('nine of them'):
    # '129 stickers ... 140 stamps ... Lena's stickers and Omar's stickers' is held back
    from .forms_everyday_en import unit as munit
    asked={sing(w.lower()) for w in re.findall(r"[A-Za-z]+",text[a:b])}
    for n in nums:
        w=re.match(r"\s*([A-Za-z]+)",text[n.end:n.end+20])
        w=sing(w.group(1).lower()) if w else ''
        if w and w not in asked and not munit(w) and not munit(w+'s') and w not in ('but','and','of','left','more','them','it','each','in','on','at',
                                                                                       'for','to','from','with','was','were','is','are','now'):return None
    if nums[0].value==nums[1].value:return None
    big,small=(nums[0],nums[1]) if nums[0].value>nums[1].value else (nums[1],nums[0])
    from .forms_everyday_en import unit as munit
    ub=[munit(w) for w in re.findall(r"[a-z]+",text[big.end:big.end+14].lower())[:1]]
    us=[munit(w) for w in re.findall(r"[a-z]+",text[small.end:small.end+14].lower())[:1]]
    u=ub[0] if ub and us and ub[0] and ub[0]==us[0] else '1'
    if (ub and ub[0] or us and us[0]) and u=='1':return None   # a measure on one side only, or two measures
    s=_S(text,nums);x=s.bind('larger',nums.index(big),u);y=s.bind('smaller',nums.index(small),u)
    s.qty('difference',u,u=='1');s.rel(f'difference = {x} - {y}',a,b)
    return _done(s,'difference',u,'difference')


# ---- a ratio and one of its parts ---------------------------------------------------------------
def _ratio(text):
    nums=_nums(text,3);ss=sentences(text)
    if not nums or not ss:return None
    m=re.search(r"\bratio of (?P<t>[^.?!:]*?)\s+(?:was|is|were|are|of)\s+(?P<p>\d+)\s*:\s*(?P<q>\d+)\b",text,re.I) or \
      re.search(r"\bratio of (?P<t>[^.?!:]*?)\s+(?:was|is|were|are)\s+(?P<p>\d+)\s+to\s+(?P<q>\d+)\b",text,re.I)
    if not m:return None
    pi=[i for i,n in enumerate(nums) if n.start==m.start('p')];qi=[i for i,n in enumerate(nums) if n.start==m.start('q')]
    if len(pi)!=1 or len(qi)!=1:return None
    gi=next(i for i in range(3) if i not in (pi[0],qi[0]));given=nums[gi]
    P,Q=nums[pi[0]].value,nums[qi[0]].value
    if P<=0 or Q<=0:return None
    terms=re.split(r"\s+(?:compared to|compared with|to|versus|vs\.?)\s+",m['t'],maxsplit=1)
    t1=_words(terms[0]);t2=_words(terms[1]) if len(terms)>1 else set()
    only1,only2=t1-t2,t2-t1
    # the clause of the given number
    ca=max(text.rfind(c,0,given.start) for c in '.?!,');cb=min([x for x in (text.find(c,given.end) for c in '.?!,') if x>=0] or [len(text)])
    g=_words(text[ca+1:cb])
    first=bool(g&only1) and not g&only2;second=bool(g&only2) and not g&only1
    if first==second:return None
    if second:P,Q=Q,P
    a,b=ss[-1];q=text[a:b]
    if not re.search(r"\bhow many\b|\bwhat is the (?:combined|total)\b",q,re.I):return None
    total=bool(re.search(r"\b(?:total|combined|altogether|in all|in total|together)\b",q,re.I))
    # what the question asks is a part of the ratio: the other part ('how many lions'), or, with no other part named,
    # the thing of the ratio; for the total, a thing of the ratio or of the given number. Never a thing the ratio does not
    # name ('the ratio of zebras to lions ... how many tigers')
    qw=_words(q)-{'total','combined','altogether','all','together','amount','number'}
    if total:
        if not qw&(t1|t2|g):return None
    elif terms[1:] :
        if not qw&(only1 if second else only2) or qw&(only2 if second else only1):return None
    elif not qw&t1:return None
    other=given.value*Q/P
    if other.denominator!=1:return None
    s=_S(text,nums);n=s.bind('given',gi,'1')
    p=s.bind('part_given',pi[0] if not second else qi[0],'1');k=s.bind('part_other',qi[0] if not second else pi[0],'1')
    s.qty('other','1',True);s.rel(f'other = {n} * {k} / {p}',a,b)
    if total:
        s.qty('total','1',True);s.rel(f'total = {n} + other',a,b);return _done(s,'total','1','ratio')
    return _done(s,'other','1','ratio')


# ---- what each one holds, and how many of them ------------------------------------------------------
HOLDV=r"(?:contains|contain|has|had|have|holds|hold|can hold|could hold|needs|need|takes|take|fits|can fit|comes with|come with|can seat|seats)"

def _each_holds(text):
    nums=_nums(text,2);ss=sentences(text)
    if not nums or not ss:return None
    a,b=ss[-1];q=text[a:b]
    mq=re.search(r"\bhow many (?P<G>[a-z]+)\s+(?P<rest>(?:will|would|do|does|did|should|could|can|must|are|is)\b[^?]*)",q,re.I)
    if not mq:return None
    G=sing(mq['G'].lower());rest=mq['rest'].lower()
    size=None
    for n in nums:
        before=text[max(0,n.start-90):n.start]
        if re.search(rf"\b(?:each|every|one|a|an)\s+(?:[a-z]+\s+)?{re.escape(G)}e?s?\s+(?:[a-z]+\s+){{0,3}}?{HOLDV}\s*$",before,re.I) or \
           re.search(rf"\b{re.escape(G)}e?s?\s+(?:with|of)\s*$",before,re.I):
            size=n if size is None else 'many'
    if size is None or size=='many':return None
    total=next(n for n in nums if n is not size)
    X=_after(text,size)
    if not X or not set(X)&set(_after(text,total)) and not re.search(r"\b(?:them|it)\b",text[total.end:total.end+30],re.I):return None
    if total.value<=size.value or size.value<2:return None
    whole=total.value%size.value==0
    if re.search(r"\b(?:cover|fill|complete|could (?:he|she|they|we|you|i) make|can (?:he|she|they|we|you|i) make)\b",rest):how='floor'
    elif re.search(r"\b(?:need|needed|have to|has to|must|required)\b",rest):how='ceil'
    elif whole and re.search(r"\b(?:did|does|do|were|are|was|is)\b",rest):how='exact'
    else:return None
    if how=='floor' and re.search(r"\b(?:approximately|about|around|roughly)\b",q,re.I):return None
    unit_x=X[-1]
    s=_S(text,nums);t=s.bind('total',nums.index(total),unit_x);k=s.bind('size',nums.index(size),f'{unit_x}/{G}')
    s.qty('count',G,True)
    s.rel(f'count = {"ceil" if how=="ceil" else "floor"}({t} / {k})' if how!='exact' else f'count = {t} / {k}',a,b)
    return _done(s,'count',G,'each_holds')


# ---- every amount of the thing asked, put together ---------------------------------------------------
TAKEN=re.compile(r"\b(?:gave|give|gives|given|lost|lose|loses|ate|eat|eats|eaten|sold|sell|sells|spent|spend|left|used|use|uses|broke|broken|"
                 r"quit|quits|took|take|takes|away|fewer|less|than|each|every|per|times|twice|double|half|remain|remaining|rest|"
                 r"minus|difference|instead|except|without|returned|borrowed|died|popped|flew|missing)\b",re.I)
TOTALQ=r"(?:total|altogether|in all|in total|together|combined)"

def _same_total(text):
    ss=sentences(text);nums=[n for n in N.find(text) if not N.optional(n,text)]
    if not ss or not 2<=len(nums)<=4:return None
    a,b=ss[-1];q=text[a:b]
    m=re.search(rf"\bhow many (?P<X>[a-z]+(?: [a-z]+){{0,2}}?) (?:did|do|does|were|are|was|is|will|would|could|can|has|have|had)\b[^?]*\b{TOTALQ}\b",q,re.I)
    if not m or any(n.start>=a+m.start() for n in nums):return None
    asked={LEMMA.get(w,w) for w in re.findall(r"[a-z]+",q[m.start():].lower())}
    if any(LEMMA.get(w.lower(),w.lower()) not in asked for w in TAKEN.findall(text[:a+m.start()])) or re.search(r"\bmore than\b",text,re.I):return None
    X=sing(m['X'].split()[-1].lower())
    if any(X not in _after(text,n,3) for n in nums):return None
    # a whole told beside its parts ('a basket of 10 apples', 'a total of 30') is not one more part
    if re.search(r"\btotal\b",text[:a+m.start()],re.I) or any(re.search(r"\bof\s*$",text[max(0,n.start-6):n.start],re.I) for n in nums):return None
    s=_S(text,nums);names=[s.bind(f'part_{i+1}',i,X) for i in range(len(nums))]
    s.qty('total',X,True);s.rel('total = '+' + '.join(names),a,b)
    return _done(s,'total',X,'same_total')


# ---- so many groups of so many ------------------------------------------------------------------------
def _each_times(text):
    ss=sentences(text);nums=_nums(text,2)
    if not ss or not nums:return None
    a,b=ss[-1];hm=re.search(r"\bhow many\b",text[a:b],re.I)
    if not hm:return None
    a=a+hm.start();q=text[a:b]                              # the question itself (an 'If ...,' before it is told)
    if re.search(r"\b(?:left|more|fewer|less|each|per|remain|need|needs)\b",q,re.I):return None
    if TAKEN.search(re.sub(r"\b(?:in|on|per)\s+(?:each|every|a|one)\b|\beach\s+[a-z]+\s+(?:has|had|have|contains|contained|holds|held)\b|\bper\b",' ',text[:a])):return None
    size=group=None
    for n in nums:
        aft=text[n.end:n.end+70];bef=text[max(0,n.start-60):n.start]
        m1=re.match(r"\s*((?:[a-z]+[- ]){0,3}?)(?:in|on|per)\s+(?:each|every|a|one)?\s*(?P<G>[a-z]+)\b",aft,re.I)
        m2=re.search(r"\beach\s+(?P<G>[a-z]+)\s+(?:has|had|have|contains|contained|holds|held)\s*$",bef,re.I)
        mm=m1 or m2
        if mm:
            if size is not None:return None
            size=(n,sing(mm['G'].lower()))
    if size is None:return None
    sz,G=size;other=next(n for n in nums if n is not sz)
    if G not in _after(text,other,3):return None
    X=_after(text,sz,3)
    if not X:return None
    X=X[-1] if X[-1]!=G else (X[0] if X[0]!=G else None)
    if not X or X==G:return None
    QX=re.search(r"\bhow many (?P<X>[a-z]+(?: [a-z]+){0,2}?) (?:did|do|does|were|are|was|is|will|would|could|can|has|have|had)\b",q,re.I)
    if QX:
        qw=[w for w in QX['X'].lower().split() if w not in ('total','altogether','combined','in','all')]
        if not qw or sing(qw[-1])!=X:return None
    if not QX and not re.search(rf"\bhow many (?:did|do|does)\b[^?]*\b{TOTALQ}\b",q,re.I):return None
    s=_S(text,nums);g=s.bind('groups',nums.index(other),G);k=s.bind('each',nums.index(sz),f'{X}/{G}')
    s.qty('total',X,True);s.rel(f'total = {g} * {k}',a,b)
    return _done(s,'total',X,'each_times')
