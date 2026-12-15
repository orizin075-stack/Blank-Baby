"""generation 4: the checker. Written apart from fpl.py and solve.py: it parses every fact again with its own
shunting-yard parser and decides on its own whether a reading and its answer may be committed.

check(spec, values) -> {'ok', 'failures', 'answer', 'unit', 'covered', 'unused'}
  equations  every fact holds exactly at the given values
  unique     exact affine constraints force variables globally; nonlinear functions are evaluated only after
             their inputs are forced; a nonlinear Jacobian rank alone is never a uniqueness certificate
  sanity     integer quantities are whole; nothing is negative unless the quantity is declared signed
  units      both sides of every fact, both operands of every + and -, and the arguments of min max mod gcd lcm
             have the same unit (a bare number takes the unit it is combined with)
  grounding  every span occurs in the text; a binding's number is a number of the text inside its span; known
             constants are from KNOWN and say what they are, or are one of the common facts of KNOWN_FACTS said exactly
             that way ('a spider has 8 legs'); relations use no numbers but 0 1 100; every number
             of the text is bound, optional (ordinals; the number 1 as the base of a rate: numbers.optional) or declared
             unused with a reason
"""
from __future__ import annotations
import re
from fractions import Fraction
from . import numbers as N
from .fpl import KNOWN,KNOWN_FACTS,RELATION_LITERALS,parse_unit,unit_str,fmt,SCHEMA

ARITY={'floor':1,'ceil':1,'abs':1,'min':2,'max':2,'gcd':2,'lcm':2,'mod':2}
PREC={'+':1,'-':1,'*':2,'/':2,'u-':3}

def _rpn(s):
    """shunting-yard: infix string -> list of RPN items"""
    out=[];ops=[];prev='op';argc=[]
    for m in re.finditer(r'\d+(?:\.\d+)?|[A-Za-z_]\w*|[-+*/(),]|\S',s):
        t=m.group()
        if t[0].isdigit():out.append(('num',Fraction(t)));prev='val'
        elif t[0].isalpha() or t[0]=='_':
            nxt=s[m.end():].lstrip()[:1]
            if nxt=='(':
                if t not in ARITY:raise ValueError('FUNCTION:'+t)
                ops.append(('fn',t))
            else:out.append(('var',t));prev='val'
        elif t=='(':
            ops.append(('(',None))
            if len(ops)>1 and ops[-2][0]=='fn':argc.append(1)
            prev='op'
        elif t==',':
            while ops and ops[-1][0]!='(':out.append(ops.pop())
            if not argc:raise ValueError('COMMA')
            argc[-1]+=1;prev='op'
        elif t==')':
            while ops and ops[-1][0]!='(':out.append(ops.pop())
            if not ops:raise ValueError('PAREN')
            ops.pop()
            if ops and ops[-1][0]=='fn':
                f=ops.pop()[1];n=argc.pop()
                if n!=ARITY[f]:raise ValueError('ARITY:'+f)
                out.append(('call',f,n))
            prev='val'
        elif t in '+-*/':
            op='u-' if t=='-' and prev=='op' else ('u+' if t=='+' and prev=='op' else t)
            if op=='u+':continue
            while ops and ops[-1][0]=='op' and (PREC[ops[-1][1]]>PREC[op] or PREC[ops[-1][1]]==PREC[op] and op!='u-'):out.append(ops.pop())
            ops.append(('op',op));prev='op'
        else:raise ValueError('CHARACTER:'+t)
    while ops:
        o=ops.pop()
        if o[0]=='(':raise ValueError('PAREN')
        out.append(o)
    return out

def _tree(s):
    st=[]
    for it in _rpn(s):
        if it[0] in ('num','var'):st.append(it)
        elif it[0]=='call':
            n=it[2];args=st[-n:];del st[-n:];st.append(('call',it[1],args))
        elif it[1]=='u-':st.append(('neg',st.pop()))
        else:b=st.pop();a=st.pop();st.append(('bin',it[1],a,b))
    if len(st)!=1:raise ValueError('EXPRESSION')
    return st[0]

def _ev(t,v):
    k=t[0]
    if k=='num':return t[1]
    if k=='var':return v[t[1]]
    if k=='neg':return -_ev(t[1],v)
    if k=='bin':
        a,b=_ev(t[2],v),_ev(t[3],v);op=t[1]
        if op=='+':return a+b
        if op=='-':return a-b
        if op=='*':return a*b
        if b==0:raise ZeroDivisionError()
        return a/b
    a=[_ev(x,v) for x in t[2]];f=t[1]
    if f=='floor':return Fraction(a[0].numerator//a[0].denominator)
    if f=='ceil':return Fraction(-((-a[0].numerator)//a[0].denominator))
    if f=='abs':return abs(a[0])
    if f=='min':return min(a)
    if f=='max':return max(a)
    if any(x.denominator!=1 for x in a):raise ValueError('INTEGER_FUNCTION')
    x,y=int(a[0]),int(a[1])
    if f=='mod':return Fraction(x%y)
    g=x
    while y:g,y=y,g%y
    if f=='gcd':return Fraction(abs(g))
    return Fraction(abs(int(a[0])*int(a[1]))//abs(g)) if g else Fraction(0)

def _d(t,x,v):
    k=t[0]
    if k=='num':return Fraction(0)
    if k=='var':return Fraction(1 if t[1]==x else 0)
    if k=='neg':return -_d(t[1],x,v)
    if k=='bin':
        op=t[1];da,db=_d(t[2],x,v),_d(t[3],x,v)
        if op=='+':return da+db
        if op=='-':return da-db
        a,b=_ev(t[2],v),_ev(t[3],v)
        if op=='*':return da*b+a*db
        return (da*b-a*db)/(b*b)
    f=t[1]
    if f in ('floor','ceil','gcd','lcm'):return Fraction(0)
    if f=='abs':
        a=_ev(t[2][0],v);return _d(t[2][0],x,v)*(1 if a>0 else -1 if a<0 else 0)
    if f in ('min','max'):
        a,b=(_ev(y,v) for y in t[2]);pick=(a<=b)==(f=='min');return _d(t[2][0 if pick else 1],x,v)
    if f=='mod':                                   # a - b*floor(a/b)
        a,b=(_ev(y,v) for y in t[2]);return _d(t[2][0],x,v)-_d(t[2][1],x,v)*Fraction((a/b).numerator//(a/b).denominator)
    raise ValueError('DERIVATIVE')

def _rank(m):
    m=[r[:] for r in m];rank=0;cols=len(m[0]) if m else 0
    for c in range(cols):
        p=next((i for i in range(rank,len(m)) if m[i][c]!=0),None)
        if p is None:continue
        m[rank],m[p]=m[p],m[rank]
        for i in range(rank+1,len(m)):
            if m[i][c]!=0:
                f=m[i][c]/m[rank][c];m[i]=[a-f*b for a,b in zip(m[i],m[rank])]
        rank+=1
    return rank

def _poly(t,known):
    """Independent bounded polynomial expansion; a denominator/function must be constant."""
    k=t[0]
    if k=='num':return {():t[1]} if t[1] else {}
    if k=='var':return {():known[t[1]]} if t[1] in known else {(t[1],):Fraction(1)}
    if k=='neg':return {m:-c for m,c in _poly(t[1],known).items()}
    if k=='call':return {():_ev(t,known)}
    a,b=_poly(t[2],known),_poly(t[3],known);op=t[1]
    if op in '+-':
        out=dict(a)
        for m,c in b.items():out[m]=out.get(m,Fraction(0))+(c if op=='+' else -c)
    elif op=='/':
        if set(b)-{()} or not b.get(()):raise ValueError('NON_CONSTANT_DENOMINATOR')
        out={m:c/b[()] for m,c in a.items()}
    else:
        if len(a)*len(b)>4096:raise ValueError('POLYNOMIAL_BOUND')
        out={}
        for m,c in a.items():
            for n,d in b.items():
                term=tuple(sorted(m+n))
                if len(term)>8:raise ValueError('POLYNOMIAL_DEGREE_BOUND')
                out[term]=out.get(term,Fraction(0))+c*d
    return {m:c for m,c in out.items() if c}

def _globally_forced(facts,names,values):
    """Force quantities by exact affine constraints, then constant nonlinear evaluation.

    Candidate values are substituted only after the variable is proven forced.
    A full-rank Jacobian alone cannot certify a unique nonlinear root.
    """
    known={}
    while len(known)<len(names):
        remaining=[x for x in names if x not in known];rows=[]
        for _,left,right in facts:
            try:
                a,b=_poly(left,known),_poly(right,known)
                for m,c in b.items():a[m]=a.get(m,Fraction(0))-c
                a={m:c for m,c in a.items() if c}
                if any(len(m)>1 for m in a):continue
                rows.append([a.get((x,),Fraction(0)) for x in remaining])
            except (ValueError,KeyError,ZeroDivisionError):continue
        rank=_rank(rows);forced=[]
        for col,x in enumerate(remaining):
            if rank>_rank([row[:col]+row[col+1:] for row in rows]):forced.append(x)
        if not forced:return False
        known.update({x:values[x] for x in forced})
    return True

def _unit(t,qs):
    """unit of an expression: a dict, or None for a bare number that takes the unit it is combined with"""
    k=t[0]
    if k=='num':return None
    if k=='var':return qs[t[1]]
    if k=='neg':return _unit(t[1],qs)
    if k=='bin':
        a,b=_unit(t[2],qs),_unit(t[3],qs);op=t[1]
        if op in '+-':return _same(a,b)
        a=a or {};b=b or {};out=dict(a)
        for u,e in b.items():
            out[u]=out.get(u,0)+(e if op=='*' else -e)
            if out[u]==0:del out[u]
        return out
    us=[_unit(x,qs) for x in t[2]]
    return us[0] if len(us)==1 else _same(*us)

class _UnitClash(Exception):pass
def _same(a,b):
    if a is None:return b
    if b is None:return a
    if a!=b:raise _UnitClash(unit_str(a)+' vs '+unit_str(b))
    return a

SPAN_EDGES='.,;:!?"\'“”‘’「」『』。、'
def _quote_index(text):
    """Prepare once per check. Keep original offsets even across whitespace."""
    raw=text.translate(N._FW)
    offsets=[i for i,c in enumerate(raw) if not c.isspace()]
    compact=''.join(raw[i] for i in offsets)
    # Use the regex engine for non-ASCII case equivalences (e.g. dotted I).
    folded=compact.lower() if compact.isascii() else None
    def locate(span):
        core=''.join((span or '').translate(N._FW).split()).strip(SPAN_EDGES)
        if not core:return []
        if folded is None or not core.isascii():
            pat=r'\s*'.join(re.escape(ch) for ch in core)
            return [m.span() for m in re.finditer(pat,raw,re.I)]
        key=core.lower()
        matches=[]
        start=0
        while (pos:=folded.find(key,start))>=0:
            start=pos+len(key)
            matches.append((offsets[pos],offsets[start-1]+1))
        return matches
    return locate

def _locate(text,span):
    return _quote_index(text)(span)

def check(spec,values):
    try:return _check(spec,values)
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError,RecursionError) as e:
        return {'ok':False,'failures':['MALFORMED:'+type(e).__name__]}
def _check(spec,values):
    fails=[];out={'ok':False,'failures':fails}
    if not isinstance(spec,dict) or spec.get('schema')!=SCHEMA:fails.append('SCHEMA');return out
    text=spec.get('text') or ''
    # written apart from fpl.py: an equation that is too long or too deeply nested is refused here too
    for f in spec.get('facts') or []:
        eq=str(f.get('eq','')) if isinstance(f,dict) else ''
        if len(eq)>600 or len(re.findall(r'\d+(?:\.\d+)?|[A-Za-z_]\w*|\S',eq))>200:fails.append('EQUATION_TOO_LONG');return out
        d=m=0
        for c in eq:
            d+=(c=='(')-(c==')');m=max(m,d)
        if m>30:fails.append('EQUATION_TOO_DEEP');return out
    try:
        qmeta={q['name']:q for q in spec['quantities']}
        qs={n:parse_unit(q.get('unit')) for n,q in qmeta.items()}
        facts=[(f,_tree(f['eq'].split('=')[0]),_tree(f['eq'].split('=')[1])) for f in spec['facts'] if f['eq'].count('=')==1]
        if len(facts)!=len(spec['facts']):fails.append('EQUATION_FORM')
        v={n:Fraction(values[n]) for n in qmeta}
    except Exception as e:  # noqa: BLE001 - any malformed reading is a failure, never an exception
        fails.append('MALFORMED:'+type(e).__name__);return out
    names=list(qmeta)
    # equations, sanity
    for f,l,r in facts:
        try:
            if _ev(l,v)!=_ev(r,v):fails.append('EQUATION_FALSE:'+f['eq'])
        except Exception as e:fails.append('EQUATION_ERROR:'+f['eq']+':'+type(e).__name__)  # noqa: BLE001
    for n,q in qmeta.items():
        if q.get('integer') and v[n].denominator!=1:fails.append('NOT_WHOLE:'+n)
        if v[n]<0 and not q.get('signed'):fails.append('NEGATIVE:'+n)
    # uniqueness
    try:
        if not _globally_forced(facts,names,v):fails.append('NOT_UNIQUE:GLOBAL_FORCING_NOT_ESTABLISHED')
    except Exception as e:fails.append('JACOBIAN:'+type(e).__name__)  # noqa: BLE001
    # units
    for f,l,r in facts:
        try:_same(_unit(l,qs),_unit(r,qs))
        except KeyError as e:fails.append('UNDECLARED:'+str(e))
        except _UnitClash as e:fails.append('UNITS:'+f['eq']+':'+str(e))
    # grounding
    locate=_quote_index(text)
    nums=N.find(text);covered=set();unused=[];bound_facts=[]
    def lits(t,acc):
        if t[0]=='num':acc.append(t[1])
        elif t[0]=='neg':lits(t[1],acc)
        elif t[0]=='bin':lits(t[2],acc);lits(t[3],acc)
        elif t[0]=='call':[lits(a,acc) for a in t[2]]
        return acc
    for f,l,r in facts:
        bind=None
        for a,b in ((l,r),(r,l)):
            if a[0]=='var' and b[0]=='num':bind=(a[1],b[1])
            elif a[0]=='var' and b[0]=='neg' and b[1][0]=='num':bind=(a[1],-b[1][1])
            elif a[0]=='var' and b[0]=='bin' and b[1]=='/' and b[2][0]=='num' and b[3][0]=='num' and b[3][1]!=0:bind=(a[1],b[2][1]/b[3][1])
        if bind and f.get('known') is not None:
            said=str(f.get('known')).strip()
            from .audit_semantics import known_ok
            if not known_ok(said.lower(),bind[1],qmeta[bind[0]].get('unit'),text):fails.append('KNOWN_CONSTANT:'+f['eq'])
            continue
        if bind:
            spots=locate(f.get('span'))
            if not spots:fails.append('SPAN_NOT_IN_TEXT:'+f['eq']);continue
            hit=[i for i,n in enumerate(nums) if any(s<=n.start and n.end<=e for s,e in spots) and
                 (n.value==bind[1] or n.kind=='percent' and n.value/100==bind[1])]
            if 'number_start' in f:hit=[i for i in hit if type(f['number_start']) is int and nums[i].start==f['number_start']]
            if not hit:fails.append('NUMBER_NOT_IN_SPAN:'+f['eq']);continue
            if len(hit)!=1:fails.append('AMBIGUOUS_NUMBER_OCCURRENCE:'+f['eq']);continue
            if hit[0] in covered:fails.append('REUSED_NUMBER:'+f['eq']);continue
            covered.add(hit[0]);bound_facts.append((f,l,r))
        else:
            bad=[x for x in lits(l,[])+lits(r,[]) if x not in RELATION_LITERALS]
            if bad:fails.append('NUMBER_IN_RELATION:'+f['eq'])
            # A bare +1/-1 is a change in quantity, not a consequence of arithmetic.
            # Require an explicit cue in the quoted clause (inclusive counting,
            # adjacent quantities, increment, or a complement).
            count_formula=re.fullmatch(r'\s*[A-Za-z_]\w*\s*=\s*1(?:\s*\+\s*1)+\s*',f['eq'])
            count_grounded=count_formula and any(n.value==f['eq'].count('+')+1 for n in N.find(str(f.get('span') or '')))
            if not count_grounded and re.search(r'(?:[+-]\s*1\b|\b1\s*-)',f['eq']) and not re.search(
                r'\b(?:one|1|consecutive|next|previous|inclusive|including|remaining|other|rest|percent|discount|increase|decrease|probability|opposite|complement|both ends)\b|[%％]|連続|次|前|含|残|割|増|減|両端|ひとつ|一つ|1',
                str(f.get('span') or ''),re.I):fails.append('UNSUPPORTED_UNIT_OFFSET')
            if not locate(f.get('span')):fails.append('SPAN_NOT_IN_TEXT:'+f['eq'])
    declared=spec.get('unused') or []
    for u in declared:
        raw=str((u or {}).get('raw','')).strip()
        if not str((u or {}).get('why','')).strip():fails.append('UNUSED_WITHOUT_REASON:'+raw);continue
        m=[i for i,n in enumerate(nums) if n.raw==raw or (N.find(raw) and N.find(raw)[0].value==n.value and len(N.find(raw))==1)]
        literal=[i for i in m if nums[i].raw==raw]
        if literal:m=literal
        elif len(N.find(raw))==1:
            spots=locate(raw)
            if spots:m=[i for i in m if any(a<=nums[i].start and nums[i].end<=b for a,b in spots)]
        if 'start' in u:m=[i for i in m if nums[i].start==u['start']]
        if len(m)!=1 or m[0] in covered or m[0] in unused:fails.append('AMBIGUOUS_OR_USED_UNUSED:'+raw);continue
        unused.extend(m)
    for i,n in enumerate(nums):
        if i in covered or i in unused or N.optional(n,text):continue
        fails.append('NUMBER_NOT_ACCOUNTED:'+n.raw)
    ask=spec.get('ask')
    # r21: a number of the text is not worked on and then left out of the answer. A group of facts that shares no
    # quantity with the asked one, directly or through others, does not change it; when that group works something out
    # (a relation, not only a number noted) from numbers of the text, the reading did the work and threw it away
    # ('ペン2本とノート1さつを買うと何円': the cost of the pens, 120 x 2, was worked out and the answer was the notebook alone,
    # 150 for 390). A number noted and not needed ('梨が6個と桃が6個あります。桃は何個': the 6 of the pears) is not refused
    # here: readings of stock note every amount and check the source of the answer apart. A reading of a whole episode
    # (episodic_program) is built again and checked on its own below
    if ask in qmeta and 'episodic_program' not in spec:
        up={n:n for n in names}
        def root(x):
            while up[x]!=x:up[x]=up[up[x]];x=up[x]
            return x
        def names_in(t,acc):
            if t[0]=='var':acc.append(t[1])
            elif t[0]=='neg':names_in(t[1],acc)
            elif t[0]=='bin':names_in(t[2],acc);names_in(t[3],acc)
            elif t[0]=='call':[names_in(a,acc) for a in t[2]]
            return acc
        vars_of=[(f,[x for x in names_in(l,[])+names_in(r,[]) if x in up]) for f,l,r in facts]
        for f,xs in vars_of:
            for x in xs[1:]:up[root(x)]=root(xs[0])
        noted={id(f) for f,l,r in bound_facts}
        worked={root(xs[0]) for f,xs in vars_of if xs and id(f) not in noted and f.get('known') is None and len(xs)>1}
        for f,l,r in bound_facts:
            xs=[x for x in names_in(l,[])+names_in(r,[]) if x in up]
            if xs and root(xs[0])!=root(ask) and root(xs[0]) in worked:fails.append('NUMBER_DOES_NOT_REACH_ASK:'+f['eq'])
    from .audit_semantics import issue,mismatch
    if ask not in qs:fails.append('ASK_NOT_DECLARED')
    elif spec.get('answer_unit') is not None:
        from .audit_semantics import answer_unit_ok
        if not answer_unit_ok(text,spec['answer_unit'],qmeta[ask].get('unit')):fails.append('ANSWER_UNIT_MISMATCH')
    why=issue(text)
    # A Japanese indefinite quantity is allowed only if the full episode
    # is independently reconstructed and its requested answer is forced.
    if why and not (why=='UNSPECIFIED_AMOUNT' and isinstance(spec.get('episodic_program'),dict)):
        fails.append(why)
    if ask in v and mismatch(text,v[ask]):fails.append('STATED_TOTAL_MISMATCH')
    from .scoped_stock import read as scoped
    from .stock_replay import reference,matches_source
    if scoped(text) is not None:
        ref=reference(text)
        if not ref or ref[0] is None or v.get(ask)!=ref[0] or qmeta.get(ask,{}).get('unit')!=ref[1]:
            fails.append('SCOPED_STOCK_DECLARATION_MISMATCH')
        elif not matches_source(facts,ask,ref[2]):fails.append('SCOPED_STOCK_SOURCE_MISMATCH')
    if 'episodic_program' in spec:
        from .episodic_verify import inspect as verify_episode
        uc=verify_episode(text,fmt(v[ask]) if ask in v else None,spec['episodic_program'])
        if not uc.get('recognized') or not uc['ok']:fails.append(uc.get('reason','EPISODIC_INPUT_OUTSIDE_GRAMMAR'))
        if spec.get('answer_unit')!=spec['episodic_program'].get('query',{}).get('unit'):fails.append('EPISODIC_ANSWER_UNIT')
    else:
        from .quantity_scope import inspect
        uc=inspect(text,spec['quantities'],spec['facts'],ask)
    if not uc['ok']:fails.append('UNKNOWN_QUANTITY_NOT_ACCOUNTED')
    out['unknown_quantity_coverage']=uc
    out.update({'ok':not fails,'answer':fmt(v[ask]) if ask in v else None,'unit':qmeta.get(ask,{}).get('unit',''),
                'covered':sorted(nums[i].raw for i in covered),'unused':sorted({nums[i].raw for i in unused})})
    return out
