"""r23: English problems of a division with a remainder, as third-party problems write them. No LLM.

Tried after the other English forms have no reading (reader.read). Each form needs exactly two numbers in the text (an
optional 1 aside), a word that says the sharing is equal or what one holds, and a question of the form's own; the thing
the question counts must be the thing of exactly one of the two numbers. Anything else is left unread. The reading is
written so that the checker (check.py) verifies it on its own, with the floor or the ceiling of a quotient:

  share_left   Divide 39 balloons into 7 equal groups. How many balloons are left?  /  74 carrot sticks ... served
               equally to 12 people, how many carrot sticks were left uneaten?        left = total - groups * floor(total / groups)
  last_day     make 519 gift bags at a rate of 42 bags per day: how many on the last day?  (the remainder; not when none)
  not_full     A paper bag can hold 16 cookies. ... buys 292 cookies: how many in the bag that is not full?  (the remainder)
  containers   The capacity of a tank is 32 gallons. ... 728 gallons: how many tanks are needed to hold all?  ceil(total / size)

Measured on the ASDiv development half A (evidence_gen4/READING_ASDIV_R23_2026-12-17.md)."""
from __future__ import annotations
import re
from . import numbers as N
from .forms_en import _Spec
from .reader_en import sentences

FORM='tukuyo.g4.forms_division_en/1'

EQUAL=re.compile(r"\b(?:equally|evenly|equal(?:-sized|-length)?\s+(?:groups?|parts?|piles?|shares?|numbers?|amounts?|pieces?|rows?|bags?|boxes?)|"
                 r"equal-length|equal number|same number|same amount|in equal)\b",re.I)
LEFT_Q=re.compile(r"\b(?:left|left over|leftover|remain|remaining|remains|uneaten|unpainted|unused|unsold|undistributed)\b",re.I)
HOLD=re.compile(r"\b(?:can hold|holds|can carry|carries|can transport|transports|can fit|fits|can seat|seats|capacity of|can take|can contain|contains)\b",re.I)
STOP={'of','in','to','for','from','on','at','by','with','into','and','or','that','which','who','each','per','a','an','the','were','was',
      'are','is','will','would','be','been','have','has','had','do','does','did','can','could','should','they','he','she','it','we','you'}


def sing(w):
    w=(w or '').lower().strip()
    VES={'shelves':'shelf','leaves':'leaf','halves':'half','wolves':'wolf','calves':'calf','knives':'knife','wives':'wife','lives':'life',
         'loaves':'loaf','thieves':'thief','scarves':'scarf','elves':'elf','selves':'self'}
    if w in VES:return VES[w]
    if w in ('people','children','men','women','feet','mice','geese','teeth'):
        return {'people':'person','children':'child','men':'man','women':'woman','feet':'foot','mice':'mouse','geese':'goose','teeth':'tooth'}[w]
    for a,b in (('ies','y'),('ches','ch'),('shes','sh'),('xes','x'),('sses','ss'),('oes','o')):
        if w.endswith(a) and len(w)>len(a)+1:return w[:-len(a)]+b
    return w[:-1] if w.endswith('s') and not w.endswith(('ss','us','is')) and len(w)>2 else w


def _after(text,n,k=4):
    """the words right after a number, up to the first word that is no part of a noun phrase"""
    out=[]
    for m in re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)*|[^\sA-Za-z]",text[n.end:n.end+80]):
        w=m.group().lower()
        if not re.match(r"[a-z]",w):
            if w=='-' and not out:continue
            break
        if w in STOP and out:break
        if w in STOP:continue
        out.append(w)
        if len(out)>=k:break
    return [sing(w) for w in out]


def _question(text):
    """the question (its span) and the thing it counts: 'how many <X> ...', or None"""
    ss=sentences(text)
    if not ss:return None
    a,b=ss[-1];q=text[a:b]
    m=re.search(r"\bhow many\s+(?P<X>[a-z]+(?:[- ][a-z]+){0,3}?)\s+(?:will|would|are|were|is|was|did|do|does|can|could|should|has|have|had|there)\b",q,re.I)
    if not m:return None
    words=[w for w in re.split(r"[\s-]+",m['X'].lower()) if w and w not in ('more','of','the')]
    if not words:return None
    # 'portfolios of paintings': the first noun is the thing; 'carrot sticks', 'colorful matchboxes': the last
    of=re.match(r"([a-z]+) of ",m['X'].lower())
    heads={sing(of.group(1))} if of else {sing(words[-1])}
    return (a+m.start(),b),heads,q


STARTERS={'If','The','A','An','Each','Every','How','What','There','One','He','She','They','It','His','Her','Their','Its','We','I','You',
          'Then','After','Before','When','While','At','In','On','For','During','Divide','Find','Some','All','Both','Now','Yesterday','Today'}
def _names(s):
    return {w for w in re.findall(r"\b[A-Z][a-z]+\b",s) if w not in STARTERS}

def one_holder(text,nums):
    """the people the sentences of the numbers and the question name are one: a number of one person's and a number
    of another's are never put together ('Tom reads 20 pages per day. Ann reads for 4 days. How many pages does Tom
    read?')"""
    ss=sentences(text)
    def sent(pos):
        for a,b in ss:
            if a<=pos<b:return text[a:b]
        return ''
    sets=[_names(sent(n.start)) for n in nums]+[_names(text[ss[-1][0]:ss[-1][1]])] if ss else []
    named=[x for x in sets if x]
    return all(x&named[0] for x in named[1:]) if named else True


def names_told(text):
    """every name the question says is a name the story said ('... Lena's stickers and Kim's stickers?' with no Kim)"""
    ss=sentences(text)
    if not ss:return True
    a,b=ss[-1]
    return _names(text[a:b])<=_names(text[:a])|_names(re.split(r",\s*(?=(?:how|what|find)\b)",text[a:b],flags=re.I)[0] if re.match(r"\s*if\b",text[a:b],re.I) else '')


def _two(text):
    nums=[n for n in N.find(text) if not N.optional(n,text)]
    if len(nums)!=2:return None
    if any(n.value<=0 or n.value.denominator!=1 for n in nums):return None
    return nums


def _roles(text,nums,heads):
    """(the total, the other) when exactly one of the two numbers is of the thing the question counts"""
    of_thing=[n for n in nums if heads & set(_after(text,n))]
    if len(of_thing)!=1:return None
    total=of_thing[0];other=next(n for n in nums if n is not total)
    return total,other


def _spec(text,nums,total,other,X,Y,how,qspan,form):
    s=_Spec(text,nums);ki=nums.index(total);ko=nums.index(other)
    per=how in ('per','hold','ceil')
    t=s.bind('total',ki,X);o=s.bind('size' if per else 'groups',ko,f'{X}/{Y}' if per else Y)
    a,b=qspan
    if how=='ceil':
        s.qty('needed',Y,True);s.rel(f'needed = ceil({t} / {o})',a,b);ask='needed';unit_=Y
    elif how in ('per','hold'):
        s.qty('full',Y,True);s.rel(f'full = floor({t} / {o})',a,b)
        s.qty('rest',X,True);s.rel(f'rest = {t} - {o} * full',a,b);ask='rest';unit_=X
    else:
        s.qty('each',f'{X}/{Y}',True);s.rel(f'each = floor({t} / {o})',a,b)
        s.qty('rest',X,True);s.rel(f'rest = {t} - {o} * each',a,b);ask='rest';unit_=X
    r=s.done(ask,unit_,form)
    if r:r['spec']['reader']=FORM+':'+form
    return r


def read(text):
    try:
        for f in (_share_left,_last_day,_not_full,_containers):
            r=f(text)
            if r and names_told(text) and one_holder(text,[n for n in N.find(text) if not N.optional(n,text)]):return r
    except (ArithmeticError,ValueError,KeyError,IndexError,TypeError,AttributeError,re.error):
        return None
    return None


def _share_left(text):
    nums=_two(text);qq=_question(text)
    if not nums or not qq:return None
    qspan,heads,q=qq
    if not LEFT_Q.search(q) or re.search(r"\b(?:each|every|per)\b",q,re.I) or not EQUAL.search(text):return None
    roles=_roles(text,nums,heads)
    if not roles:return None
    total,other=roles
    if total.value<other.value or other.value<2:return None
    # '39 marbles and 7 beads': two things told side by side; neither is what the other is shared among
    x,y=sorted((total,other),key=lambda n:n.start)
    if re.fullmatch(r"\s*[a-z]+(?:[- ][a-z]+){0,3}\s*(?:,|,?\s*and|,?\s*or|&)\s*",text[x.end:y.start],re.I):return None
    # '5 to each of his friends', '5 in every bag': so many for each one, and how many ones is not told
    if re.match(r"\s*(?:[a-z]+\s+){0,3}?(?:to|in|for|per|into)?\s*(?:each|every|per)\b",text[other.end:other.end+40],re.I):
        if not re.search(r"\bgroups? of\s*$",text[max(0,other.start-12):other.start],re.I):return None
    ow=_after(text,other);Y=ow[-1] if ow else 'group'
    if Y in heads:return None
    return _spec(text,nums,total,other,next(iter(heads)),Y,'share',qspan,'share_left')


def _last_day(text):
    nums=_two(text);qq=_question(text)
    if not nums or not qq:return None
    qspan,heads,q=qq
    ask=q[qspan[0]-sentences(text)[-1][0]:]
    if not re.search(r"\bon the last day\b",ask,re.I) or re.search(r"\b(?:more|need|needs|left)\b",ask,re.I):return None
    # the rate: the number said per day ('42 bags per day', '16 vases of flowers in a day'); the total is the other,
    # and it is of the thing the question counts
    rate=[n for n in nums if re.match(r"\s*(?:[a-z]+(?:\s+of\s+[a-z]+)?\s+){0,3}(?:per|a|each|every|in a|in one)\s+day\b",text[n.end:n.end+60],re.I)]
    if len(rate)!=1:return None
    other=rate[0];total=next(n for n in nums if n is not other)
    if not heads & set(_after(text,total)):return None
    if total.value<=other.value or total.value%other.value==0:return None
    return _spec(text,nums,total,other,next(iter(heads)),'day','per',qspan,'last_day')


def _not_full(text):
    nums=_two(text);qq=_question(text)
    if not nums or not qq:return None
    qspan,heads,q=qq
    m=re.search(r"\bthe\s+(?P<G>[a-z]+(?:\s+[a-z]+)?)\s+(?:that|which)\s+(?:is|was|isn't|wasn't)\s+(?:not\s+)?(?:full|fully\s+(?:occupied|filled|loaded|packed))\b",q,re.I)
    if m and not re.search(r"\b(?:not|isn't|wasn't)\s+(?:full|fully)\b",m.group(),re.I):return None
    if not m:return None
    G=sing(m['G'].split()[-1])
    # what one holds: 'A paper bag can hold 16 cookies', 'A bus can transport 48 passengers'
    h=[n for n in nums if HOLD.search(text[max(0,n.start-30):n.start]) and re.search(rf"\b{re.escape(G)}e?s?\b",text[:n.start],re.I)]
    # or what goes on each one: 'a binder with 3 on each page'
    h+=[n for n in nums if n not in h and re.match(rf"\s*(?:[a-z]+\s+){{0,2}}?(?:on|in|into|per)\s+(?:each|every|a|one)\s+{re.escape(G)}e?s?\b",text[n.end:n.end+50],re.I)]
    if len(h)!=1:return None
    other=h[0];total=next(n for n in nums if n is not other)
    if not heads & set(_after(text,total)) and not heads & set(_after(text,other)):return None
    if total.value<=other.value or total.value%other.value==0:return None
    return _spec(text,nums,total,other,next(iter(heads)),G,'hold',qspan,'not_full')


def _containers(text):
    nums=_two(text);ss=sentences(text)
    if not nums or not ss:return None
    a,b=ss[-1];q=text[a:b]
    m=re.search(r"\bhow many\s+(?P<G>[a-z]+)\s+(?:are|is|will be|would be)?\s*(?:needed|required|necessary)\s+to\s+(?:hold|carry|store|transport|fit|pack|contain)\b",q,re.I)
    if not m:return None
    G=sing(m['G'])
    # the size: 'The capacity of a tank is 32 gallons', 'A box can hold 12 cans'
    size=[n for n in nums if re.search(rf"\b(?:capacity of (?:a|an|one|each) {re.escape(G)}e?s? is|(?:a|an|one|each) {re.escape(G)}e?s? (?:can hold|holds|can carry|carries|can fit|fits))\s*$",text[max(0,n.start-50):n.start],re.I)]
    if len(size)!=1:return None
    other=size[0];total=next(n for n in nums if n is not other)
    X=(_after(text,other) or [None])[0]
    if not X or X not in _after(text,total):return None
    if total.value<=other.value:return None
    return _spec(text,nums,total,other,X,G,'ceil',(a+m.start(),b),'containers')
