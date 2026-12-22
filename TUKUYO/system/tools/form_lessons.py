#!/usr/bin/env python3
"""r25: lessons in a way of putting a problem, from third-party problems the child cannot read
(evidence_gen4/SELF_GROWTH_R25_2026-12-22.md section 5; written before the learner it measures).

  form_lessons.py --data BENCH --half A|B --out lessons.json

A problem of ASDiv dev becomes a form when the child holds back on it, it has two or three amounts and its answer is one
expression over them (each used once). Nine variants are made of its text by a fixed procedure: other amounts, another
name for each person (of the same pronoun), another thing for each thing counted (not for units of time, money, length,
weight); nothing else changes.

  teach  three variants with their answers
  held   three variants that are never taught, with their answers
  near   what must not be read: 'some' for one amount; one more event told before the question; another thing asked for
         than the one the story tells of (when the question names it)

A form any of whose variants the child reads already is left out. Everything is drawn from sha256 of the problem's id, so
the same data give the same lessons. Half: as in r23 (tukuyo-r23-asdiv-dev-half). For half B only counts are printed.
"""
from __future__ import annotations
import argparse,collections,hashlib,itertools,json,random,re,sys
from fractions import Fraction as F
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]

E2={'a+b':lambda a,b:a+b,'a-b':lambda a,b:a-b,'b-a':lambda a,b:b-a,'a*b':lambda a,b:a*b,'a/b':lambda a,b:a/b,'b/a':lambda a,b:b/a}
E3={'a+b+c':lambda a,b,c:a+b+c,'a+b-c':lambda a,b,c:a+b-c,'a-b-c':lambda a,b,c:a-b-c,'a-b+c':lambda a,b,c:a-b+c,'c-a-b':lambda a,b,c:c-a-b,
    'c-a+b':lambda a,b,c:c-a+b,'a*b*c':lambda a,b,c:a*b*c,'a*b+c':lambda a,b,c:a*b+c,'a*b-c':lambda a,b,c:a*b-c,'a+b*c':lambda a,b,c:a+b*c,
    'a-b*c':lambda a,b,c:a-b*c,'(a+b)*c':lambda a,b,c:(a+b)*c,'(a-b)*c':lambda a,b,c:(a-b)*c,'a*(b+c)':lambda a,b,c:a*(b+c),'a*(b-c)':lambda a,b,c:a*(b-c),
    '(a+b)/c':lambda a,b,c:(a+b)/c,'(a-b)/c':lambda a,b,c:(a-b)/c,'a*b/c':lambda a,b,c:a*b/c,'a/(b+c)':lambda a,b,c:a/(b+c),'a/b/c':lambda a,b,c:a/b/c,
    'a/b+c':lambda a,b,c:a/b+c,'a/b-c':lambda a,b,c:a/b-c,'(c-a)/b':lambda a,b,c:(c-a)/b,'(c-b)/a':lambda a,b,c:(c-b)/a,'c/(a+b)':lambda a,b,c:c/(a+b)}
HIM='Adam Brian Carlos David Eric Frank George Henry Ivan Jack Kevin Liam Mark Noah Oscar Peter'.split()
HER='Alice Bella Clara Diana Emma Fiona Grace Hana Irene Julia Karen Laura Maria Nora Olivia Paula'.split()
THINGS='apples marbles stickers cards coins pencils shells buttons cookies flowers stamps balloons ribbons crayons beads books'.split()
UNITS=frozenset('''days weeks months years hours minutes seconds dollars cents pounds ounces grams kilograms kilometers meters centimeters
millimeters miles feet inches yards liters milliliters gallons degrees points times percent points rows groups halves quarters dimes
nickels pennies'''.split())
NOT_NAMES=frozenset('''he she it they the if how what a an there each one after at in on his her their then when every for some while this
that during to of and but both all my we i you your so because since once before by with from today yesterday tomorrow mr mrs ms dr
monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november
december christmas halloween thanksgiving easter'''.split())

def label(it):
    """the one expression over the amounts of a problem that gives its answer, or None"""
    from tukuyo_g4 import numbers as N
    ns=N.find(it['text'])
    if len(ns) not in (2,3) or any(n.kind in('ordinal','percent') or n.value.denominator!=1 or n.value<2 for n in ns):return None
    if len({n.value for n in ns})!=len(ns):return None
    try:g=F(str(it['gold']))
    except (ValueError,ZeroDivisionError):return None
    hit=[k for k,f in (E2 if len(ns)==2 else E3).items() if _val(f,[n.value for n in ns])==g]
    return (hit[0],ns) if len(hit)==1 else None

def _val(f,v):
    try:return f(*map(F,v))
    except ZeroDivisionError:return None

def names(text):
    out=[]
    for m in re.finditer(r"\b[A-Z][a-z]+\b",text):
        w=m.group(0)
        if w.lower() in NOT_NAMES or w in out:continue
        # a person: something is told or asked of them
        if re.search(r'\b'+w+r"(?:'s)?\s+(?:has|had|have|bought|buys|gave|gives|got|gets|is|was|went|wants|wanted|made|makes|found|needs|collected|picked|baked|sold|put|saw|ate|can|did|\w+ed)\b|\b(?:does|did|will|can|to|and|than|for)\s+"+w+r'\b',text):out.append(w)
    return out

def counted(text,ns):
    """the things counted: the plural word after an amount, at most three words on"""
    out=[]
    for n in ns:
        m=re.match(r"((?:\s[a-z]+){0,2}?)\s([a-z]{3,}s)\b",text[n.end:n.end+60])
        if m and m.group(2) not in UNITS and not m.group(2).endswith('ss') and m.group(2) not in('is','was','has','his','this','less','plus','times','of','does'):
            if m.group(2) not in out:out.append(m.group(2))
    return out

def one(w):return w[:-3]+'y' if w.endswith('ies') else w[:-2] if w.endswith(('sses','shes','ches','xes')) else w[:-1]

def amounts(rng,expr,f,k,scale):
    for _ in range(4000):
        v=[rng.randint(2,max(12,min(99,int(s)*2))) for s in scale]
        if len(set(v))!=k:continue
        x=_val(f,v)
        if x is None or x.denominator!=1 or x<2 or x>99999:continue
        # what is taken away is there, and what is shared comes out whole on the way too
        ok=True
        for part in re.findall(r'\(([^()]*)\)',expr):
            y=eval(part,{'__builtins__':{}},dict(zip('abc',map(F,v))))  # noqa: S307 - our own table of expressions
            ok&=y.denominator==1 and y>=1
        if '/b' in expr and v[0]%v[1] and expr.startswith('a/b'):ok=False
        if ok:return v
    return None

def variants(it,n=9):
    """n variants of a problem as (text, answer, {'names','things','amounts'}), or None"""
    from tukuyo_g4 import numbers as N
    got=label(it)
    if not got:return None
    expr,ns=got;f=(E2 if len(ns)==2 else E3)[expr];t=it['text']
    rng=random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r25-form:'+it['id']).encode()).digest()[:8],'big'))
    ppl=names(t);he=bool(re.search(r'\b(?:he|his|him)\b',t,re.I));she=bool(re.search(r'\b(?:she|her|hers)\b',t,re.I));things=counted(t,ns)
    if he and she:ppl=[]                          # who is who would have to be guessed: the names stay
    out=[];seen=set()
    for _ in range(200):
        if len(out)==n:return expr,out
        v=amounts(rng,expr,f,len(ns),[x.value for x in ns])
        if v is None:return None
        pool=HIM if he else HER if she else HIM+HER
        who=dict(zip(ppl,rng.sample(pool,len(ppl))));what=dict(zip(things,rng.sample([x for x in THINGS if x not in t.lower()],len(things))))
        key=(tuple(v),tuple(who.values()),tuple(what.values()))
        if key in seen or any(tuple(v)==k[0] for k in seen):continue
        seen.add(key);s='';p=0
        for x,y in zip(ns,v):s+=t[p:x.start]+f'\x00{y}\x00';p=x.end
        s+=t[p:]
        for a,b in who.items():s=re.sub(r'\b'+a+r'\b',b,s)
        for a,b in what.items():
            s=re.sub(r'\b'+a+r'\b',b,s);s=re.sub(r'\b'+one(a)+r'\b',one(b),s)
        out.append((s.replace('\x00',''),str(_val(f,v)),{'names':list(who.values()),'things':list(what.values()),'amounts':v}))
    return None

def near(rng,text,info):
    """what must not be read, made of a variant: [(kind, text)]"""
    from tukuyo_g4.reader_en import sentences
    from tukuyo_g4 import numbers as N
    out=[];ns=N.find(text);n=rng.choice(ns);out.append(('some',text[:n.start]+'some'+text[n.end:]))
    S=sentences(text);a=S[-1][0];thing=(info['things'] or ['of them'])[0];who=(info['names'] or ['Then someone'])[0]
    out.append(('one more event',text[:a].rstrip()+f' {who} lost {rng.randint(2,9)} {thing}. '+text[a:].lstrip()))
    # what is asked: from the last 'how many' (or how much, what) on; a story told in the same sentence is not touched
    asks=[m.start() for m in re.finditer(r'\b(?:how many|how much|what)\b',text[a:],re.I)]
    if asks:
        a+=asks[-1];q=text[a:]
        for x in info['things']:
            if re.search(r'\b'+x+r'\b',q) and re.search(r'\b'+x+r'\b',text[:a]):
                y=rng.choice([z for z in THINGS if z not in text]);out.append(('another thing asked',text[:a]+re.sub(r'\b'+x+r'\b',y,q)));break
    return out

def half(i):return 'B' if hashlib.sha256(f'tukuyo-r23-asdiv-dev-half:{i}'.encode()).digest()[0]&1 else 'A'

def build(items):
    from tukuyo_g4 import api
    read=lambda t:api.solve(t,llm='off').get('answer') is not None
    c=collections.Counter();forms=[]
    for it in items:
        c['problems']+=1
        if read(it['text']):continue
        c['held back by the child']+=1
        got=variants(it)
        if not got:c['no single expression or no variants']+=1;continue
        expr,vs=got;rng=random.Random(int.from_bytes(hashlib.sha256(('tukuyo-r25-near:'+it['id']).encode()).digest()[:8],'big'))
        nr=near(rng,vs[6][0],vs[6][2])
        if any(read(t) for t,_,_ in vs[:6]) or any(read(t) for _,t in nr):c['a variant is read already']+=1;continue
        c['forms']+=1;c['forms with %d amounts'%len(vs[0][2]['amounts'])]+=1
        forms.append({'id':it['id'],'expression':expr,'teach':[{'text':t,'answer':a} for t,a,_ in vs[:3]],'held':[{'text':t,'answer':a} for t,a,_ in vs[3:6]],
                      'near':[{'kind':k,'text':t} for k,t in nr]})
    return forms,dict(c)

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--data',required=True);ap.add_argument('--half',choices=('A','B'),required=True)
    ap.add_argument('--out',required=True);a=ap.parse_args()
    import g4_bench as G
    items=[it for it in G.load(a.data,'asdiv') if it['split']=='dev' and half(it['id'])==a.half]
    forms,c=build(items);b=json.dumps({'schema':'tukuyo.form_lessons/1','half':a.half,'counts':c,'forms':forms},ensure_ascii=False,sort_keys=True,indent=1)
    Path(a.out).write_text(b+'\n',encoding='utf-8')
    print(json.dumps({'half':a.half,'counts':c,'sha256':hashlib.sha256((b+'\n').encode()).hexdigest()},ensure_ascii=False))

if __name__=='__main__':main()
