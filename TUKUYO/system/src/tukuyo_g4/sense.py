"""Is this answer odd? Common sense, only from what it reads by itself (r38; evidence_gen4/SENSE_R38_2026-12-25.md).

A teacher can say the same wrong thing as often as they are asked, and up to r37 a lie told the same way every time was not
noticed where the child knew nothing of its own. But it does know something: how large the answers of problems it reads by
itself are. Of 98 cats not 9016 are left awake; the younger sister is not 966 years old; 241 sticks and 426 sticks are not
102666 sticks.

For the kind of question (kinds: words of it, and whether everything in the problem is counted in one and the same thing) and
how many amounts there are, TABLE keeps the answers it found by itself: how many problems, the highest place (PLACES) and the
most times the largest amount. The table is made by tools/sense_study.py --part learn from problems people wrote for it to
practise with (practice) and the 480 development problems of the life tool, each read by its own reading and none by one it was
taught: what a teacher says never enters it. It is fixed: living adds nothing to it yet.

Small numbers hide it: 3 apples and 4 apples being 12 is no odd size. So of a lesson with its examples it takes the way they were
worked out (taught._meaning) and thinks it through with amounts LARGER times as large: 30 and 40 apples would be 1200.

An answer is odd when at least ENOUGH problems of its kind were never in so high a place, and it is more than FAR times further
than any of them. Of what it has seen little it finds nothing odd; an answer that is too small is never odd to it; and a lie of
a likely size is not odd. Odd is not wrong: it asks again (wish.heard).
"""
from __future__ import annotations
import re
from fractions import Fraction

ENOUGH,FAR,LARGER=20,2,10
_R=lambda s:re.compile(s,re.I)
_MEASURE=r'(?:square|cubic|\w*meters?|cm|km|inch\w*|feet|foot|yards?|miles?|minutes?|hours?|seconds?|days?|weeks?|months?|years?|cents?|dollars?|grams?|kilo\w*|pounds?|ounces?|liters?|gallons?|percent|degrees?)'
CUES={'left':_R(r'\bleft\b|\bremain\w*|\bstill\b|残り|のこり|のこって'),
 'in_all':_R(r'\bin all\b|\baltogether\b|\bin total\b|\ball together\b|\btotal\b(?!\s+of\s+\$?\d)|全部|ぜんぶ|合わせ|あわせ|みんなで'),
 'more':_R(r'\bhow (?:many|much) (?:more|fewer|less|\w+er)\b|\bdifference\b|何\S{1,3}(?:多い|少ない|長い|短い|高い|安い|重い|軽い)|ちがい'),
 'old':_R(r'\bhow old\b|何才|何歳'),'now':_R(r'\bnow\b|いま|今|になりました'),'cost':_R(r'\bcost\b|\bpay\b|\bspen[dt]\b|代金|いくら'),
 'many':_R(r'how many (?!'+_MEASURE+r'\b)|何(?:こ|個|本|まい|枚|人|ひき|びき|さつ|台|わ|頭|つぶ)'),
 'much':_R(r'how (?:much|long|far)|何(?:円|cm|m|km|kg|g|mL|L|分|時間|ページ|点)')}
PLACES=('not above the largest amount','as far as adding and taking away goes (twice their sum)','as far as multiplying goes','further')
# words of multiplying and of areas: such a problem is not one of only one thing
_TIMES=_R(r'ずつ|\d\s*(?:箱|ふくろ|さら|たば|パック|セット)に|1つ|倍|面積|平方|²|\b(?:each|every|per|times|apiece|square|area|twice|double|half|dozen|rows?|packs?|bags?|box(?:es)?|groups?)\b')
_JA=r'(才|歳|円|cm|mm|km|kg|mL|ml|g|m|L|リットル|メートル|センチ|人|ひき|びき|ぴき|匹|わ|羽|頭|本|まい|枚|さつ|冊|台|点|ページ|日|回|分|時間|だん|つぶ|箱|ふくろ|さら|れつ|こ|個|つ)'
_SAME={'歳':'才','びき':'ひき','ぴき':'ひき','匹':'ひき','羽':'わ','枚':'まい','冊':'さつ','リットル':'L','メートル':'m','センチ':'cm'}
_BESIDE=set('more other new old different of the a an big small red blue green white black yellow large little fresh extra additional whole pieces piece kinds types'.split())
_FIRST=set('hotdog chocolate paper glow baby story tennis video ice candy coloring school toy bus seat'.split())
_ODD={'people':'person','children':'child','feet':'foot','mice':'mouse','men':'man','women':'woman'}

def _question(text):
    s=[x for x in re.split(r'(?<=[.?!。？！])\s*',text) if x.strip()];q=[x for x in s if re.search(r'[?？]|か。$',x)];return (q or s or [''])[-1]
def _one(w):w=w.lower().strip(".,?!'\"");return w[:-3]+'y' if w.endswith('ies') else w[:-1] if w.endswith('s') and not w.endswith('ss') else _ODD.get(w,w)
def _thing(rest,before):
    """what the amount before these words counts, in English"""
    ws=re.findall(r"[A-Za-z']+|[.,;?!]",rest);lead=[w.lower() for w in ws[:2]]
    if ws and ws[0] in ('mL','ml','L','kg','g','cm','mm','km','m'):return ws[0]
    if not ws or ws[0] in '.,;?!' or lead in (['of','them'],['of','these'],['of','those'],['more','than'],['fewer','than'],['less','than']):return before
    for w in ws[:4]:
        if w in '.,;?!':return None
        if w.lower() in _BESIDE or w.lower() in _FIRST:continue
        return _one(w) if w.lower().endswith('s') or _one(w)!=w.lower() else None
    return None

def _things(text):
    """what each amount of the problem counts (None: it cannot tell), in their order"""
    from .numbers import find,_prepare
    t=_prepare(text);out=[];before=None;ja=bool(re.search('[ぁ-ん]',text))
    for n in find(text):
        rest=t[n.end:n.end+60];m=re.match(r'\s*'+_JA,rest) if ja else None
        u=(_SAME.get(m[1],m[1]) if m else None) if ja else 'dollar' if t[max(0,n.start-1):n.start]=='$' else _thing(rest,before)
        out.append(u);before=u or before
    return out

def one_thing(text):
    """is everything in the problem, and what it asks for, counted in one and the same thing, and nothing taken several times?"""
    if _TIMES.search(text):return False
    q=_question(text);out=_things(text)
    if re.search('[ぁ-ん]',text):m=re.search('何'+_JA,q);asked=_SAME.get(m[1],m[1]) if m else None
    else:
        m=re.search(r'how many ((?:[a-z]+ ){0,3}?[a-z]+)',q.lower());asked=next((_one(w) for w in (m[1].split() if m else ()) if w not in _BESIDE and _one(w)!=w),None)
        if asked is None and re.search('how old',q.lower()):asked='year'
        if asked is None and 'dollar' in out and re.search(r'how much (?:money|did|does|do|is|will)',q.lower()):asked='dollar'
    return len(out)>1 and asked is not None and all(u==asked for u in out)

def _amounts(text):
    from .numbers import find
    return [Fraction(abs(n.value)) for n in find(text) if n.value is not None]
# measured amounts of one and the same measure are not multiplied with each other (r42): 900 mL and 150 mL make no mL taken together that way. Lengths are (areas)
_NOT_TWICE={'円','kg','mL','ml','L','g','分','時間','日','才','点','dollar','cent','minute','hour','day','week','month','year','gram','kilogram','pound','ounce','liter','gallon','degree','point'}
def _further(text,v):
    """the amounts that may be multiplied with each other: of those of one measure only the largest"""
    from .numbers import find
    us=[u for u,n in zip(_things(text),find(text)) if n.value is not None];most={}
    for u,x in zip(us,v):
        if u in _NOT_TWICE:most[u]=max(most.get(u,x),x)
    return [x for u,x in zip(us,v) if u not in _NOT_TWICE]+list(most.values())

def _number(x):
    try:return Fraction(str(x).replace(',',''))
    except (ValueError,ZeroDivisionError):return None

def kinds(text,n):
    q=_question(text);return [f'{c} {min(4,n)}' for c in [c for c,rx in CUES.items() if rx.search(q)]+(['one thing'] if one_thing(text) else [])]

def place(v,a,by=None):
    """(the place of an answer among the amounts, how many times the largest); by: those that may be multiplied (all of them when None)"""
    s,p=sum(v),Fraction(1)
    for x in v if by is None else by:p*=max(x,1)
    return 0 if a<=max(v) else 1 if a<=2*s else 2 if a<=p+s else 3,a/max(v)

def look(text,answer):
    """([kind], the place of this answer, how many times the largest amount), or None where that cannot be told"""
    text=' '.join(str(text).split());a=_number(answer);v=_amounts(text)
    return None if a is None or len(v)<2 or max(v)==0 else (kinds(text,len(v)),*place(v,a,_further(text,v)))

def learn(problems):
    """the table of [(text, the answer it found by itself)]: {kind: [problems, the highest place, the most times the largest amount]}"""
    t={}
    for text,answer in problems:
        z=look(text,answer)
        for k in z[0] if z else ():x=t.setdefault(k,[0,0,Fraction(0)]);x[0]+=1;x[1]=max(x[1],z[1]);x[2]=max(x[2],z[2])
    return {k:[n,p,str(r)] for k,(n,p,r) in sorted(t.items())}

def _known(table,k):
    """what it has seen of this kind; of one it has hardly seen, what it has seen of the same question with any number of amounts (r42)"""
    x=table.get(k)
    if x and x[0]>=ENOUGH:return x
    c=k.rpartition(' ')[0];xs=[v for q,v in table.items() if c and q.rpartition(' ')[0]==c]
    return [sum(v[0] for v in xs),max(v[1] for v in xs),str(max(Fraction(v[2]) for v in xs))] if xs else None

def _odd(ks,p,times,table):
    for k in ks:
        x=_known(table,k)
        if x and x[0]>=ENOUGH and p>x[1] and times>FAR*Fraction(x[2]):return {'kind':k,'seen':x[0],'times':round(float(times),2),'most':round(float(Fraction(x[2])),2)}
    return None

def odd(text,answer,table=None):
    """None, or why this answer is odd: {'kind', 'seen': how many problems of the kind it has read, 'times': the largest amount, 'most': it has seen}"""
    z=look(text,answer);return _odd(*z,TABLE if table is None else table) if z else None

def way(lesson):
    """how the answers of a lesson [(text, answer)] come from its amounts: (the amounts of the first, which are used, the tree), or None"""
    from .taught import _meaning,Refused
    vs=[_amounts(t) for t,_ in lesson];as_=[_number(a) for _,a in lesson]
    if len(lesson)<3 or None in as_ or len({len(v) for v in vs})!=1 or not 2<=len(vs[0])<=5:return None
    try:use,tree=_meaning(vs,as_,[i for i in range(len(vs[0])) if len({v[i] for v in vs})==1])
    except Refused:return None
    return vs[0],use,tree

def odd_lesson(text,answer,examples=(),table=None):
    """what is odd about a lesson: the first odd one of its answers, or the way it is worked out, thought through with larger amounts:
    {**odd, 'text', 'answer'} and, for the way, 'amounts': [...]; or None"""
    t=TABLE if table is None else table;ls=[(' '.join(str(x).split()),str(a)) for x,a in [(text,answer),*((x['text'],x['answer']) for x in examples)]]
    for x,a in ls:
        z=odd(x,a,t)
        if z:return {**z,'text':x,'answer':a}
    w=way(ls)
    if not w:return None
    from .taught import _val
    v=[x*LARGER if i in w[1] else x for i,x in enumerate(w[0])];a=_val(w[2],[v[i] for i in w[1]])
    z=_odd(kinds(ls[0][0],len(v)),*place(v,a,_further(ls[0][0],v)),t) if a is not None and max(v)>0 else None
    return {**z,'text':ls[0][0],'answer':str(a),'amounts':[str(x) for x in v]} if z else None

TABLE={
 'cost 2':[12, 2, '7'], 'cost 3':[47, 2, '9'], 'cost 4':[5, 2, '4'], 'in_all 2':[306, 2, '18'],
 'in_all 3':[113, 2, '18'], 'in_all 4':[25, 2, '113/23'], 'left 2':[147, 0, '49/51'], 'left 3':[152, 2, '81/10'],
 'left 4':[1, 2, '68/11'], 'many 2':[723, 2, '18'], 'many 3':[292, 2, '18'], 'many 4':[26, 2, '68/11'],
 'more 2':[50, 0, '37/40'], 'more 4':[2, 0, '1/4'], 'much 2':[70, 3, '14'], 'much 3':[128, 2, '14'],
 'much 4':[12, 2, '4'], 'now 2':[58, 2, '8'], 'now 3':[60, 2, '6'], 'now 4':[4, 2, '68/11'],
 'old 2':[91, 2, '3'], 'old 3':[22, 1, '2'], 'old 4':[1, 1, '25/12'], 'one thing 2':[575, 1, '41/16'],
 'one thing 3':[258, 1, '3']}
