"""generation 4: the formal problem language (FPL), the form every reader writes a problem in.

  {'schema':'tukuyo.g4.fpl/1','lang':'ja','text':<the problem>,
   'quantities':[{'name':'laid','unit':'egg/day','integer':True,'about':'eggs laid per day'}, ...],
   'facts':[{'eq':'laid = 16','span':'1日に16個の卵を生みます'},          binding: a quantity = a number the span states
            {'eq':'min_per_hour = 60','known':'60 minutes in an hour'},   known constant (KNOWN values only)
            {'eq':'left = laid - eaten - baked','span':'残りを'}],        relation: names and the numbers 0 1 100 only
   'ask':'income',
   'unused':[{'raw':'2020','why':'the year is not an amount'}]}           numbers of the text a reading leaves out

The discipline makes a reading checkable: every number of the text is bound by a fact whose span contains it (or
is declared unused), every relation is written over named quantities, every quantity has a unit, and the units of
every equation agree. check.py verifies all of it independently of how the reading was made.

Expressions: numbers, names, + - * / ( ), floor ceil abs min max gcd lcm mod.
"""
from __future__ import annotations
import re
from fractions import Fraction

SCHEMA='tukuyo.g4.fpl/1'
FUNCS={'floor':1,'ceil':1,'abs':1,'min':2,'max':2,'gcd':2,'lcm':2,'mod':2}
KNOWN={Fraction(v) for v in (2,3,4,7,10,12,16,24,36,52,60,100,365,366,1000,1760,5280)}
# common facts a known constant may also be, said exactly this way (any other value must be in KNOWN): how many legs,
# eyes, ears or feet a living thing has, and how many wheels a vehicle has
def _facts():
    out={}
    for n,things in ((4,'dog cat cow horse pig sheep goat frog lion tiger bear elephant mouse rabbit deer fox wolf zebra giraffe camel puppy kitten donkey'),
                     (2,'chicken duck bird goose hen rooster turkey owl parrot penguin ostrich person boy girl man woman child kid'),
                     (8,'spider'),(6,'insect ant bee bug beetle butterfly fly ladybug grasshopper cricket')):
        for t in things.split():out[f"{'an' if t[0] in 'aeiou' else 'a'} {t} has {n} legs"]=n
    for t in 'dog cat cow horse pig sheep goat lion tiger bear elephant mouse rabbit deer fox wolf zebra giraffe camel puppy kitten donkey person boy girl man woman child kid'.split():
        a='an' if t[0] in 'aeiou' else 'a'
        out[f'{a} {t} has 2 eyes']=2;out[f'{a} {t} has 2 ears']=2
    for t in 'chicken duck bird goose hen rooster turkey owl parrot penguin ostrich person boy girl man woman child kid'.split():
        out[f"{'an' if t[0] in 'aeiou' else 'a'} {t} has 2 feet"]=2
    for t,n in (('bicycle',2),('bike',2),('tricycle',3),('car',4),('unicycle',1),('motorcycle',2)):
        out[f"{'an' if t[0] in 'aeiou' else 'a'} {t} has {n} wheels"]=n
    return {k:Fraction(v) for k,v in out.items()}
KNOWN_FACTS=_facts()
RELATION_LITERALS={Fraction(0),Fraction(1),Fraction(100)}
NAME=re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')
_TOK=re.compile(r'\s*(?:(\d+(?:\.\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(.))')

class FPLError(ValueError):pass

# a reading comes from outside (a parent may return anything): equations are short, or they are not read
MAX_EQ_CHARS=600;MAX_TOKENS=200;MAX_DEPTH=30

# ----------------------------------------------------------------------------- expressions
def tokens(s):
    out=[];pos=0;s=s.strip()
    if len(s)>MAX_EQ_CHARS:raise FPLError('TOO_LONG')
    while pos<len(s):
        m=_TOK.match(s,pos)
        if not m or m.end()==pos:break
        pos=m.end()
        if m.group(1):out.append(('n',Fraction(m.group(1))))
        elif m.group(2):out.append(('v',m.group(2)))
        elif m.group(3) in '+-*/(),=':out.append(('o',m.group(3)))
        elif m.group(3).strip():raise FPLError('BAD_CHARACTER:'+m.group(3))
        if len(out)>MAX_TOKENS:raise FPLError('TOO_MANY_TOKENS')
    return out

class _P:
    def __init__(s,toks):s.t=toks;s.i=0;s.depth=0
    def deeper(s):
        s.depth+=1
        if s.depth>MAX_DEPTH:raise FPLError('TOO_DEEP')
    def peek(s):return s.t[s.i] if s.i<len(s.t) else ('end',None)
    def take(s,kind=None,val=None):
        k,v=s.peek()
        if (kind and k!=kind) or (val is not None and v!=val):raise FPLError(f'EXPECTED_{val or kind}')
        s.i+=1;return v
    def expr(s):
        a=s.term()
        while s.peek() in (('o','+'),('o','-')):op=s.take();a=(op,a,s.term())
        return a
    def term(s):
        a=s.factor()
        while s.peek() in (('o','*'),('o','/')):op=s.take();a=(op,a,s.factor())
        return a
    def factor(s):
        k,v=s.peek()
        if (k,v)==('o','-'):s.take();s.deeper();a=('neg',s.factor());s.depth-=1;return a
        if (k,v)==('o','+'):s.take();s.deeper();a=s.factor();s.depth-=1;return a
        if (k,v)==('o','('):s.take();s.deeper();a=s.expr();s.take('o',')');s.depth-=1;return a
        if k=='n':s.take();return ('n',v)
        if k=='v':
            s.take()
            if s.peek()==('o','('):
                if v not in FUNCS:raise FPLError('UNKNOWN_FUNCTION:'+v)
                s.take();s.deeper();args=[s.expr()]
                while s.peek()==('o',','):s.take();args.append(s.expr())
                s.take('o',')');s.depth-=1
                if len(args)!=FUNCS[v]:raise FPLError('ARITY:'+v)
                return ('f',v,args)
            return ('v',v)
        raise FPLError('UNEXPECTED_TOKEN')

def parse_expr(s):
    p=_P(tokens(s));a=p.expr()
    if p.i!=len(p.t):raise FPLError('TRAILING_TOKENS')
    return a

def parse_eq(s):
    if s.count('=')!=1:raise FPLError('ONE_EQUALS_SIGN_REQUIRED')
    l,r=s.split('=');return parse_expr(l),parse_expr(r)

def names(a,out=None):
    out=set() if out is None else out
    if a[0]=='v':out.add(a[1])
    elif a[0]=='f':[names(x,out) for x in a[2]]
    elif a[0]!='n':[names(x,out) for x in a[1:]]
    return out

def literals(a,out=None):
    out=[] if out is None else out
    if a[0]=='n':out.append(a[1])
    elif a[0]=='f':[literals(x,out) for x in a[2]]
    elif a[0]!='v':[literals(x,out) for x in a[1:]]
    return out

def show(a):
    k=a[0]
    if k=='n':return fmt(a[1])
    if k=='v':return a[1]
    if k=='neg':return '-'+show(a[1])
    if k=='f':return a[1]+'('+', '.join(show(x) for x in a[2])+')'
    return '('+show(a[1])+f' {k} '+show(a[2])+')'

def fmt(v):
    v=Fraction(v)
    if v.denominator==1:return str(v.numerator)
    d=v.denominator;twos=fives=0
    while d%2==0:d//=2;twos+=1
    while d%5==0:d//=5;fives+=1
    if d!=1:return f'{v.numerator}/{v.denominator}'
    places=max(twos,fives);scaled=abs(v.numerator)*(2**(places-twos))*(5**(places-fives))
    digits=str(scaled).zfill(places+1)
    return ('-' if v<0 else '')+digits[:-places]+'.'+digits[-places:]

# ----------------------------------------------------------------------------- units
def parse_unit(u):
    """'dollar/egg', 'km/hour', 'm^2', '個', '%' -> {base: exponent}; '%' and '1' and '' are dimensionless"""
    u=(u or '').strip()
    out={}
    if u in ('','1','%','percent','パーセント','割'):return out
    parts=re.split(r'\s*([*/])\s*',u);sign=1
    for i,p in enumerate(parts):
        if p=='*':sign=1;continue
        if p=='/':sign=-1;continue
        m=re.fullmatch(r'([\w%$¥€£°]+(?:[ -][\w%$¥€£°]+)*)(?:\^(-?\d{1,2}))?',p.strip())
        if not m or not m.group(1).strip():raise FPLError('BAD_UNIT:'+u)
        base=unit_base(m.group(1));exp=int(m.group(2) or 1)*sign
        if not 1<=abs(exp)<=12:raise FPLError('BAD_UNIT_EXPONENT')
        if base in ('1','%'):continue
        out[base]=out.get(base,0)+exp
        if out[base]==0:del out[base]
    return out

# words that end in -ie, so their plural is not -y + ies ('cookies' is not 'cooky': a reading in 'cookie' and one in
# 'cookies' are the same unit; before the fusion limits round they clashed). Another word in -ie is taken as its -y
# form, so it and its plural are one unit ('barbie', 'barbies')
IE_WORDS=frozenset('cookie movie brownie pie tie zombie smoothie goalie selfie hoodie rookie calorie genie prairie birdie veggie lie die'.split())
# plurals the rules below get wrong, and their singulars: a parent may name a unit in either number ('people' and
# 'dollar/person', 'loaves' and 'loaf'); before the fusion limits round these were two units and the reading failed
# the unit check. Written here, apart from the reader's own table (reader_en.IRREG): the checker does not use the reader
UNIT_PLURALS={'people':'person','children':'child','men':'man','women':'woman','feet':'foot','teeth':'tooth','mice':'mouse','geese':'goose',
              'oxen':'ox','dice':'die','leaves':'leaf','knives':'knife','wolves':'wolf','loaves':'loaf','shelves':'shelf','halves':'half',
              'lives':'life','wives':'wife','calves':'calf','thieves':'thief','scarves':'scarf','hooves':'hoof','elves':'elf',
              'potatoes':'potato','tomatoes':'tomato','heroes':'hero','mangoes':'mango','volcanoes':'volcano','echoes':'echo',
              'dominoes':'domino','mosquitoes':'mosquito','torpedoes':'torpedo','buffaloes':'buffalo','tornadoes':'tornado',
              'buses':'bus','gases':'gas','lenses':'lens','bonuses':'bonus','campuses':'campus','viruses':'virus','circuses':'circus',
              'walruses':'walrus','octopuses':'octopus','cactuses':'cactus','cacti':'cactus','quizzes':'quiz','canvases':'canvas',
              'atlases':'atlas','irises':'iris'}
UNIT_SINGULARS=frozenset(UNIT_PLURALS.values())
def unit_word(w):
    """one word of a unit in its singular: 'people' -> person, 'loaves' -> loaf, 'cookies' -> cookie, 'barbies' -> barby"""
    if w in ('news','species','series','physics','mathematics','economics','gas','status'):return w
    if w=='gases':return 'gas'
    if w in UNIT_PLURALS:return UNIT_PLURALS[w]
    if w in UNIT_SINGULARS or len(w)<=3:return w
    if re.search(r'(sses|xes|ches|shes|zzes)$',w):return w[:-2]
    if w.endswith('ies') and len(w)>4:return w[:-1] if w[:-1] in IE_WORDS else w[:-3]+'y'
    if w.endswith('ie') and w not in IE_WORDS:return w[:-2]+'y'
    if w.endswith('s') and not w.endswith('ss'):return w[:-1]
    return w
def unit_base(w):
    """one name for a unit however it is written: number ('apples', 'people'), case, and each word of a unit of more than
    one word ('pieces of candy' and 'piece of candy', 't-shirts' and 't-shirt')"""
    w=w.strip().lower()
    if re.fullmatch(r'[a-z]+',w):return unit_word(w)
    if re.fullmatch(r'[a-z]+(?:[ -][a-z]+)+',w):return re.sub(r'[a-z]+',lambda m:unit_word(m.group(0)),w)
    return w

def unit_str(d):
    num=[k if v==1 else f'{k}^{v}' for k,v in sorted(d.items()) if v>0]
    den=[k if v==-1 else f'{k}^{-v}' for k,v in sorted(d.items()) if v<0]
    return ('*'.join(num) or '1')+('/'+'/'.join(den) if den else '')

# ----------------------------------------------------------------------------- the reading
def load(spec):
    """validates a reading; returns (quantities, facts) with parsed equations and each fact's role, or raises FPLError"""
    if not isinstance(spec,dict) or spec.get('schema')!=SCHEMA:raise FPLError('SCHEMA')
    if not isinstance(spec.get('text'),str) or not spec['text'].strip():raise FPLError('TEXT')
    qs={}
    for q in spec.get('quantities') or []:
        n=q.get('name') if isinstance(q,dict) else None
        if not isinstance(n,str) or not NAME.match(n) or n in FUNCS:raise FPLError('BAD_NAME:'+str(n))
        if n in qs:raise FPLError('DUPLICATE_NAME:'+n)
        qs[n]={'name':n,'unit':parse_unit(q.get('unit')),'unit_text':q.get('unit') or '','integer':bool(q.get('integer')),
               'signed':bool(q.get('signed')),'about':str(q.get('about') or '')}
    if not qs:raise FPLError('NO_QUANTITIES')
    if spec.get('ask') not in qs:raise FPLError('ASK_NOT_A_QUANTITY')
    facts=[]
    for i,f in enumerate(spec.get('facts') or []):
        if not isinstance(f,dict) or not isinstance(f.get('eq'),str):raise FPLError(f'FACT_{i}')
        l,r=parse_eq(f['eq'])
        unknown=(names(l)|names(r))-set(qs)
        if unknown:raise FPLError('UNDECLARED:'+','.join(sorted(unknown)))
        role='relation';value=None;qname=None
        for a,b in ((l,r),(r,l)):
            if a[0]=='v' and b[0]=='n':role='binding';qname=a[1];value=b[1]
            elif a[0]=='v' and b[0]=='/' and b[1][0]=='n' and b[2][0]=='n' and b[2][1]!=0:role='binding';qname=a[1];value=b[1][1]/b[2][1]
        if role=='binding' and f.get('known') is not None:role='known'
        facts.append({'i':i,'eq':f['eq'],'lhs':l,'rhs':r,'role':role,'name':qname,'value':value,'span':f.get('span'),'known':f.get('known')})
    if not facts:raise FPLError('NO_FACTS')
    return qs,facts
