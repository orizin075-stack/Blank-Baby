"""Which other rules would have given the same answers, and which problem would tell (r46; evidence_gen4/LUCK_OR_CAUSE_R46_2026-12-27.md).

6 and 3 are 9, 14 and 7 are 21, 22 and 11 are 33: so does A + B, but so do A + A - B and B + B + B, because the first was twice the second every
time. Every answer is right and nothing is proved. Before it believes a rule it looks for others that fit as well (rivals), and makes the problem
to which they would give different answers (telling): the one that could prove it wrong.
"""
from __future__ import annotations
import hashlib,itertools,random
from fractions import Fraction

SMALL={1:range(-3,4),2:range(-3,4),3:range(-2,3),4:range(-1,3)}   # how often an amount may be taken, by how many amounts there are
POINTS=((101,37,17,59),(211,89,43,7),(61,151,29,97))
def rivals(rows):
    """rows [(amounts, answer)] -> [(name, rule)] of the different rules that give every answer; [] for amounts it does not look at"""
    from .taught import _expressions,_val,_text
    n=len(rows[0][0]) if rows else 0
    if n not in SMALL or any(len(v)!=n or None in v for v,_ in rows):return []
    out={};key=lambda f:tuple(f([Fraction(x) for x in p[:n]]) for p in POINTS)
    def fits(f):
        for v,a in rows:
            if f(v)!=a:return False
        return True
    for _,t in _expressions(n):
        f=lambda v,t=t:_val(t,v)
        if fits(f):out.setdefault(key(f),(_text(t),f))
    for c in itertools.product(SMALL[n],repeat=n):
        if not any(c):continue
        f=lambda v,c=c:sum(k*x for k,x in zip(c,v))
        if fits(f):out.setdefault(key(f),(' '.join(f"{'-' if k<0 else '+'} {abs(k)}{'abcd'[i]}" for i,k in enumerate(c) if k).lstrip('+ '),f))
    # A fixed ratio is ambiguous even outside SMALL. Construct a witness
    # by adding a linear form that vanishes on every example.
    if len(out)==1 and len(rows)>=2:
        for i,j in itertools.combinations(range(n),2):
            if any(len({v[k] for v,_ in rows})<2 for k in (i,j)):continue
            a,b=next((v[i],v[j]) for v,_ in rows if v[i])
            if all(b*v[i]==a*v[j] for v,_ in rows):
                name,f=next(iter(out.values()))
                def other(v):return f(v)+b*v[i]-a*v[j]
                return [(name,f),(f"({name}) + {b}*{'abcd'[i]} - {a}*{'abcd'[j]}",other)]
    return list(out.values())
def telling(text,rows,use=None,tries=400):
    """a problem like this one to which the rules that fit give different answers, or None. use: which of its amounts the rows are about (all)"""
    from .making import Problem,write
    rs=rivals(rows);p=Problem(text)
    use=list(range(len(p.values))) if use is None else list(use);free=[i for i in p.free if i in use]
    if len(rs)<2 or len(use)!=len(rows[0][0]) or not free:return None
    r=random.Random(int.from_bytes(hashlib.sha256(('rivals:'+p.text).encode()).digest()[:8],'big'));best=None;had={tuple(v) for v,_ in rows}
    for _ in range(tries):
        v=list(p.values)
        for i in free:v[i]=Fraction(r.randint(2,9 if p.few[i] else max(12,int(2*p.values[i]))))
        a=[f([v[i] for i in use]) for _,f in rs]
        if tuple(v[i] for i in use) in had or len({v[i] for i in free})<len(free):continue
        if len(free)>1 and any((p.values[i]<p.values[j])!=(v[i]<v[j]) for i,j in itertools.combinations(free,2) if p.values[i]!=p.values[j]):continue
        k=len(set(a))
        if best is None or k>best[0]:best=(k,v)
        if k==len(rs):break
    return write(p,best[1],[]) if best and best[0]>1 else None
PROBES=28
def leaves_its_rule(source,texts,rows,use):
    """r47: somebody else's reader gives the right answers to what it was shown; does it do the same with other amounts? It is given problems of the child's
    own making, small and large, the larger one first and last, and must follow the one rule its answers follow. The first problem where it does not, or None"""
    from .api import evaluate
    from .making import Problem,write
    from .self_code import run_reader,_clean
    rs=rivals(rows)
    if len(rs)!=1:return None
    f=rs[0][1];ps=[]
    for n,t in enumerate(dict.fromkeys(texts)):
        p=Problem(t);free=[i for i in p.free if i in use];r=random.Random(int.from_bytes(hashlib.sha256(('leaves:'+p.text).encode()).digest()[:8],'big'))
        if not free:continue
        for k in range(max(6,PROBES//len(texts))):
            v=list(p.values)
            for i in free:v[i]=Fraction(r.randint(2,9 if p.few[i] else (9,30,99,400)[k%4]))
            a=f([v[i] for i in use])
            if a is not None and a>=0:ps.append((write(p,v,[]),a))
    out,fault=run_reader(source,[t for t,_ in ps]) if ps else ([],None)
    if fault:return None
    for (t,a),x in zip(ps,out):
        q=_clean(x.get('spec'),t,'probe');e=evaluate(q,'self') if q else None
        if e and e['ok'] and Fraction(str(e['value']))!=a:return t
    return None
def amounts(text):
    from .numbers import find
    return [None if n.value is None else Fraction(n.value) for n in find(text)]
def varied(rows):
    """(which amounts are not the same in all of them (all, when every one is), the rows of these)"""
    use=[i for i in range(len(rows[0][0])) if len({v[i] for v,_ in rows})>1] or list(range(len(rows[0][0])));return use,[([v[i] for i in use],a) for v,a in rows]
def rows_of(examples):
    """[(amounts, answer)] of examples [{'text','answer'}]"""
    return [(amounts(e['text']),Fraction(str(e['answer']).replace(',',''))) for e in examples]
