"""v1022.9 (r25): a way of putting a problem, learned from three examples with their answers, as reading code the child
writes itself (evidence_gen4/SELF_GROWTH_R25_2026-12-22.md, section 5).

codegen.py writes readers for two sentence forms a person wrote down. Here the form itself is found in the examples:

  induce(examples) -> form     what stays the same in every example is the wording; what changes is a place: an amount, a
                               name, a thing counted, or a word seen (kept to the words it was seen with). Places that
                               changed together name the same one and must agree again; names or things that always
                               differed must differ again. The meaning is an expression over the amounts that gives the
                               answer of every example; when more than one does, nothing is learned (AMBIGUOUS_MEANING)
  compile_form(form) -> source Python with a function read(text): the whole text must have the form
  learn(data, examples)        the child writes a reader and tries it: a form found without one example must read that
                               example to its answer; altered texts must not be read; then the gates every change of its
                               own code goes through (self_code.propose: static check, trial on a copy, adopted only when
                               it reads problems of its own record it could not and changes no answer, probation)

What it does not claim: the answers come from a teacher, so this is learning, not discovery. A form is the wording it was
taught, with other amounts, names and things; another wording of the same story is not read. The expression fits the
examples; that it is what the sentence means is not proved by three of them.
"""
from __future__ import annotations
import difflib,itertools,json,re
from fractions import Fraction
from functools import lru_cache
from . import numbers as N,self_code as S

SCHEMA='tukuyo.g4.taught_form/1'
MIN_EXAMPLES=3;MAX_EXAMPLES=6;MAX_TEXT=1200;MAX_AMOUNTS=4;MAX_PLACES=16;MAX_FORMS=200
# words that say an amount, a share, a comparison, a denial or a time: never a thing counted
NOT_THINGS=tuple('''some several many much few any half all each every both either neither none no not never more less fewer least most
rest other others another same pairs pair dozen dozens couple times percent hundreds thousands hundred thousand of them these those
it its this that than as if in on at for to from with without except is was has does days weeks months years hours minutes seconds
day week month year hour minute second groups points ones one two three four five six seven eight nine ten twice double'''.split())
# '8 more cookies', '5 fewer hot pencils': what is counted comes after them
BEFORE_A_THING=('more','fewer','less','other','extra')
NOT_NAMES=('He','She','It','They','We','You','The','A','An','There','This','That','Nobody','Someone','Everyone','Each','Every','If','When','How',
           'What','Who','Today','Yesterday','Tomorrow','Then','No','Not','None','Neither','Either','Some','All','Both','His','Her','Their')
NOT_THINGS_JA=('何','残','全部','合','ずつ','半分','いく','毎','約','以上','以下','だけ','しか','ない','なか')
NUMBER_WORDS={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
NUMBER_WORDS.update({w:10*i for i,w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split(),2)})
DIGITS=r'(?<![\d.,])(?:\d{1,3}(?:,\d{3})+|\d{1,7})(?:\.\d{1,3})?(?![.,]?\d)'
_W='(?:'+'|'.join(sorted([*NUMBER_WORDS,'hundred','thousand'],key=lambda w:(-len(w),w)))+')'
IN_WORDS=r'(?<![A-Za-z-])'+_W+'(?:(?:-| and | )'+_W+r')*(?![A-Za-z-])'
JA=re.compile(r'[぀-ヿ㐀-鿿]')
PARTICLES='がをはのとにでもへやか'
TOKEN=re.compile(r"[A-Za-z]+|\d+|[^\sA-Za-z\d]")

class Refused(ValueError):pass

# ---------------------------------------------------------------- the examples as tokens
def tokens(text):
    """[(kind, words, start, end)]: '#' an amount (numbers.find), 'w' a word, 'c' any other character"""
    out=[];i=0;nums={n.start:n for n in N.find(text)}
    while i<len(text):
        if text[i].isspace():i+=1;continue
        n=nums.get(i)
        if n is not None:out.append(('#',text[n.start:n.end],n.start,n.end));i=n.end;continue
        m=TOKEN.match(text,i);end=min([m.end()]+[s for s in nums if i<s<m.end()])
        out.append(('w' if text[i].isascii() and text[i].isalpha() else 'c',text[i:end],i,end));i=end
    return out

def _anchors(ts):
    """the tokens of the first example that stand, in order, in every example: [[index in each example], ...]"""
    base=ts[0];keep={i:[i] for i in range(len(base))};key=lambda t:t[0] if t[0]=='#' else t[1]
    for other in ts[1:]:
        m=difflib.SequenceMatcher(None,[key(t) for t in base],[key(t) for t in other],autojunk=False);at={}
        for a,b,n in m.get_matching_blocks():
            for k in range(n):at[a+k]=b+k
        keep={i:v+[at[i]] for i,v in keep.items() if i in at}
    return [keep[i] for i in sorted(keep)]

def _singular(w):
    return w[:-3]+'y' if len(w)>4 and w.endswith('ies') else w[:-2] if w.endswith(('sses','shes','ches','xes')) else w[:-1] if len(w)>3 and w.endswith('s') and not w.endswith('ss') else w

# ---------------------------------------------------------------- the meaning
@lru_cache(maxsize=None)
def _expressions(n):
    """one expression for each different function of n amounts, each used once, simplest first: (text, tree)"""
    points=[[Fraction(x) for x in p] for p in ((7,3,11,5),(13,29,2,17),(19,4,23,31))]
    def value(t,v):
        if isinstance(t,int):return v[t]
        op,a,b=t;a,b=value(a,v),value(b,v)
        if a is None or b is None or op=='/' and b==0:return None
        return a+b if op=='+' else a-b if op=='-' else a*b if op=='*' else a/b
    def trees(ids):
        if len(ids)==1:yield ids[0];return
        for r in range(1,len(ids)):
            for left in itertools.combinations(ids,r):
                right=tuple(i for i in ids if i not in left)
                for a in trees(left):
                    for b in trees(right):
                        for op in '+-*/':
                            if op in '+*' and left[0]>right[0]:continue
                            yield (op,a,b)
    seen={}
    for t in trees(tuple(range(n))):
        k=tuple(value(t,p) for p in points)
        if None in k:continue
        s=_text(t);old=seen.get(k)
        if old is None or (s.count('('),len(s),s)<(old[0].count('('),len(old[0]),old[0]):seen[k]=(s,t)
    return sorted(seen.values(),key=lambda x:(x[0].count('('),len(x[0]),x[0]))

def _text(t,names=None):
    if isinstance(t,int):return names[t] if names else 'abcd'[t]
    op,a,b=t;x,y=_text(a,names),_text(b,names)
    if not isinstance(a,int) and (op in '*/' and a[0] in '+-'):x='('+x+')'
    if not isinstance(b,int) and (op=='*' and b[0] in '+-' or op=='/' or op=='-' and b[0] in '+-'):y='('+y+')'
    return f'{x} {op} {y}'

def _val(t,v):
    if isinstance(t,int):return v[t]
    op,a,b=t;a,b=_val(a,v),_val(b,v)
    if a is None or b is None or op=='/' and b==0:return None
    return a+b if op=='+' else a-b if op=='-' else a*b if op=='*' else a/b

def _tree(t):
    """a calculation as it is kept in a form (JSON)"""
    return t if isinstance(t,int) else (t[0],_tree(t[1]),_tree(t[2]))
def _meaning(values,answers,fixed):
    """(the amounts used, tree): values[example][amount]. Every amount that changed is used; one that never did (three
    friends) only when the rest alone cannot give the answers. More than one meaning: nothing"""
    changed=[i for i in range(len(values[0])) if i not in fixed]
    for r in range(len(fixed)+1):
        hits=[]
        for extra in itertools.combinations(fixed,r):
            use=sorted(changed+list(extra))
            if not use or len(use)>MAX_AMOUNTS:continue
            for s,t in _expressions(len(use)):
                if all(_val(t,[v[i] for i in use])==a for v,a in zip(values,answers)):hits.append((use,t))
        if len(hits)>1:raise Refused('AMBIGUOUS_MEANING')
        if hits:return hits[0]
    raise Refused('NO_EXPRESSION_GIVES_THE_ANSWERS')

# ---------------------------------------------------------------- the units
def _dims(t,us):
    if isinstance(t,int):return us[t]
    op,a,b=t;x,y=_dims(a,us),_dims(b,us)
    if x is None or y is None:return None
    if op in '+-':return x if x==y else None
    d=dict(x)
    for k,n in y:d[k]=d.get(k,0)+(n if op=='*' else -n)
    return tuple(sorted(((k,n) for k,n in d.items() if n),key=repr))

def _units(tree,own,asked):
    """units of the amounts and of the answer under which the expression makes sense, the one nearest to the words first:
    a unit is (what, per what) with places or words. own: what stands after each amount; asked: what the question counts"""
    things=[x for x in dict.fromkeys([asked,*own]) if x]
    d=lambda u:() if u is None else tuple(sorted(([(u[0],1)] if u[0] else [])+([(u[1],-1)] if u[1] else []),key=repr))
    best=[]
    choices=[]
    for o in own:
        c=[((o,None),0)] if o else []
        c+=[((o,p),1) for p in things+['one'] if o and p!=o]
        c+=[((x,None),3) for x in things if x!=o]+[((x,p),4) for x in things for p in things if x!=p and x!=o]+[(None,5)]
        choices.append(c)
    goals=[((asked,None),0)]+[((asked,p),1) for p in things if p!=asked] if asked else [((x,None),1) for x in things]+[((x,p),2) for x in things for p in things if x!=p]+[(None,6)]
    for pick in itertools.product(*choices):
        cost=sum(c for _,c in pick)
        if best and cost>best[0][0]+3:continue
        r=_dims(tree,[d(u) for u,_ in pick])
        if r is None:continue
        for g,c in goals:
            if d(g)==r:best.append((cost+c,[u for u,_ in pick],g))
    best.sort(key=lambda x:(x[0],json.dumps(x[1:],sort_keys=True)))
    return [(u,g) for _,u,g in best[:12]]

# ---------------------------------------------------------------- the form
def induce(examples,seen=None):
    """the form three or more examples share, or Refused with the reason. seen: a list that gets (the calculation, what stands after each amount, what is asked for) (doubting.strain, r40)"""
    if not isinstance(examples,(list,tuple)) or not 2<=len(examples)<=MAX_EXAMPLES:raise Refused('EXAMPLES')
    texts=[' '.join(str(e['text']).split()) for e in examples]
    if len(set(texts))!=len(texts):raise Refused('THE_SAME_EXAMPLE_TWICE')
    if any(len(t)>MAX_TEXT for t in texts):raise Refused('TEXT_TOO_LONG')
    try:answers=[Fraction(str(e['answer']).replace(',','')) for e in examples]
    except (ValueError,ZeroDivisionError):raise Refused('ANSWER_NOT_A_NUMBER') from None
    ja=[bool(JA.search(t)) for t in texts]
    if len(set(ja))!=1:raise Refused('NOT_ONE_LANGUAGE')
    ja=ja[0];ts=[tokens(t) for t in texts];found=[N.find(t) for t in texts]
    if len({len(f) for f in found})!=1 or not found[0]:raise Refused('NOT_THE_SAME_AMOUNTS')
    an=_anchors(ts)
    if ja:an=_whole_words(ts,an)
    if len([a for a in an if ts[0][a[0]][0]=='#'])!=len(found[0]):raise Refused('NOT_ONE_WORDING')
    # pieces: a token every example has, or a gap
    pieces=[];last=[-1]*len(ts)
    for a in [*an,[len(t) for t in ts]]:
        gap=[ts[k][last[k]+1:a[k]] for k in range(len(ts))]
        if any(gap):
            if not all(gap):raise Refused('A_PLACE_IS_EMPTY_IN_AN_EXAMPLE')
            if any(t[0]=='#' for g in gap for t in g) or max(map(len,gap))>(10 if ja else 3):raise Refused('NOT_ONE_WORDING')
            # words side by side that changed ('the ribbon Emma makes'): one place each, when every example has as many
            if not ja and len({len(g) for g in gap})==1 and all(t[0]=='w' for g in gap for t in g):
                for c in range(len(gap[0])):pieces.append({'t':'place','at':[(g[c][2],g[c][3]) for g in gap]})
            else:pieces.append({'t':'place','at':[(g[0][2],g[-1][3]) for g in gap]})
        if a[0]<len(ts[0]):
            t=ts[0][a[0]];pieces.append({'t':'#' if t[0]=='#' else 'lit','at':[(ts[k][a[k]][2],ts[k][a[k]][3]) for k in range(len(ts))]})
        last=a
    said=lambda p,k:texts[k][p['at'][k][0]:p['at'][k][1]]
    lits=[p for p in pieces if p['t']=='lit' and re.search(r'\w',said(p,0))];places=[p for p in pieces if p['t']=='place']
    # enough of it stays the same: more words of the wording than different things that change
    kinds={tuple(_singular(said(p,k)) for k in range(len(texts))) for p in places}
    if len(places)>MAX_PLACES or len(lits)<4 or not ja and len(lits)<len(kinds)*1.5:raise Refused('NOT_ONE_WORDING')
    form={'schema':SCHEMA,'lang':'ja' if ja else 'en','parts':[],'same':[],'differ':[],'seen':[]}
    # amounts
    values=[];amounts=[];fixed=[]
    for i,p in enumerate([p for p in pieces if p['t']=='#']):
        raws=[said(p,k) for k in range(len(texts))];p['n']=i
        vs=[found[k][i].value for k in range(len(texts))]
        if len(set(vs))==1 and len(set(raws))==1:fixed.append(i);p['raw']=raws[0]
        elif not all(re.fullmatch(DIGITS if ja else DIGITS+'|'+IN_WORDS,r) for r in raws) or any(found[k][i].kind in('ordinal','percent') for k in range(len(texts))):raise Refused('AN_AMOUNT_NOT_IN_DIGITS')
        values.append(vs)
    values=[[values[i][k] for i in range(len(values))] for k in range(len(texts))]
    use,tree=_meaning(values,answers,fixed)
    # places: what may stand there
    qs=max((p['at'][0][0] for p in pieces if p['t']=='lit' and re.fullmatch(r'(?:[Hh]ow|[Ww]hat|[Ff]ind)' if not ja else '何',said(p,0))),default=None)
    for j,p in enumerate(places):
        p['h']=j;w=[said(p,k) for k in range(len(texts))];p['w']=w;i=pieces.index(p);prev=pieces[i-1] if i else None;nxt=pieces[i+1] if i+1<len(pieces) else None
        p['cls']='seen'
        if ja:
            if nxt is not None and re.fullmatch('さ|く|ち|君',said(nxt,0)) and re.match('さん|くん|ちゃん|君',texts[0][nxt['at'][0][0]:]):p['cls']='name'
            elif nxt is not None and said(nxt,0) in PARTICLES and not any(x in a for a in w for x in NOT_THINGS_JA):p['cls']='thing?'
        elif all(re.fullmatch(r'[A-Z][a-z]+(?: [A-Z][a-z]+){0,2}',a) and not set(a.split())&set(NOT_NAMES) for a in w):p['cls']='name'
        elif all(re.fullmatch(r'[a-z]{2,}',a) and a not in NOT_THINGS for a in w):
            # a thing counted: it stands after an amount, with at most two words of the wording between them
            back=0;q=i-1
            while q>=0 and pieces[q]['t']=='lit' and back<2 and re.fullmatch(r'[a-z]+',said(pieces[q],0)) and (said(pieces[q],0) in BEFORE_A_THING or said(pieces[q],0) not in NOT_THINGS):q-=1;back+=1
            p['cls']='thing' if q>=0 and pieces[q]['t']=='#' and all(_singular(a)!=a for a in w) else 'thing?'
    # places that changed together
    key=lambda p:[_singular(a) for a in p['w']] if not ja and p['cls']!='name' else p['w']
    for a,b in itertools.combinations(places,2):
        if 'seen' in (a['cls'],b['cls']) or (a['cls']=='name')!=(b['cls']=='name'):continue
        if key(a)==key(b):form['same'].append([a['h'],b['h']])
        elif all(x!=y for x,y in zip(key(a),key(b))):form['differ'].append([a['h'],b['h']])
    # a thing met only once and not after an amount, or tied to none that is, stays with the words it was seen with
    tied=lambda p:{x for s in form['same'] if p['h'] in s for x in s}
    first=lambda p:ja and any(q['t']=='#' for q in pieces[pieces.index(p)+1:pieces.index(p)+3])
    good={p['h'] for p in places if p['cls']=='thing' or p['cls']=='thing?' and first(p)}
    for p in places:
        if p['cls']=='thing?':p['cls']='thing' if p['h'] in good or tied(p)&good else 'seen'
    closed=[p for p in places if p['cls']=='seen'];still={p['h'] for p in closed}
    form['same']=[s for s in form['same'] if not still&set(s)];form['differ']=[s for s in form['differ'] if not still&set(s)]
    form['closed']=[p['h'] for p in closed];form['seen']=[list(x) for x in dict.fromkeys(tuple(p['w'][k] for p in closed) for k in range(len(texts)))] if closed else []
    # what stands after each amount, and what the question asks for
    def word_after(i):
        for p in pieces[i+1:i+4]:
            if p['t']=='#':return None
            s=said(p,0)
            if p['t']=='place':return ['place',p['h']] if p['cls']=='thing' else None
            if ja:
                m=re.match(r'(?:cm|mm|km|m|kg|mg|g|mL|dL|kL|L)(?![A-Za-z])',texts[0][p['at'][0][0]:])      # r33: a measure in letters ('何cm' had been read as counting what came before)
                if m:return ['word',m.group(0)]
                c=next((c for c in sorted(N.COUNTERS+('こ','さつ','まい','ほん','ひき','だい','ふくろ','はこ'),key=len,reverse=True) if texts[0].startswith(c,p['at'][0][0])),None)
                return ['word',c] if c else None
            if not re.fullmatch(r'[a-z]+',s):return None
            if s in ('dollars','cents') or _singular(s)!=s and s not in('is','was','has','his','this','does','as','less'):return ['word',_singular(s)]
            if s in NOT_THINGS and s not in('more',):return None
        return None
    own=[]
    for i,p in enumerate(pieces):
        if p['t']=='#':
            before=said(pieces[i-1],0) if i else ''
            own.append(['word','dollar'] if before=='$' else word_after(i))
    asked=None
    if qs is not None:
        i=next(i for i,p in enumerate(pieces) if p['at'][0][0]==qs)
        if ja:asked=word_after(i)
        elif said(pieces[i+1],0)=='many':
            for p in pieces[i+2:i+7]:
                s=said(p,0)
                if p['t']=='#' or p['t']=='lit' and s in('do','does','did','are','is','were','was','will','can','could','would','have','has','had','of','?','in','should','must'):break
                if p['t']=='place':
                    if p['cls']=='thing':asked=['place',p['h']]
                    elif p['cls']=='seen':break
                elif s!='more' and re.fullmatch(r'[a-z]+',s):asked=['word',_singular(s)]
        elif said(pieces[i+1],0)=='much' and any(o==['word','dollar'] for o in own):asked=['word','dollar']
    # one name for one thing
    root={}
    for a,b in form['same']:root[b]=root.get(a,a)
    norm=lambda u:None if u is None else ['place',root.get(u[1],u[1])] if u[0]=='place' else u
    own=[norm(u) for u in own];asked=norm(asked);tup=lambda u:tuple(u) if u else None
    # an amount with nothing after it ('... and 18') counts what the one before it does
    for i in range(1,len(own)):
        if own[i] is None and i in use:own[i]=own[i-1]
    form['use']=use;form['tree']=json.loads(json.dumps(tree));form['expression']=_text(tree,['n%d'%i for i in use]);form['unused']=[i for i in range(len(values[0])) if i not in use]
    form['whole']=[all(v[i].denominator==1 for v in values) for i in range(len(values[0]))]
    form['question']=qs is not None
    for i,p in enumerate(pieces):
        gap=[texts[k][pieces[i-1]['at'][k][1]:p['at'][k][0]] for k in range(len(texts))] if i else ['']
        part={'t':p['t'],'sp':bool(gap[0]),**({'q':True} if qs is not None and p['at'][0][0]==qs else {})}
        if p['t']=='lit':part['s']=said(p,0)
        elif p['t']=='#':
            part['n']=p['n']
            if 'raw' in p:part['s']=p['raw'];part['v']=str(values[0][p['n']])
        else:part['h']=p['h'];part['cls']=p['cls'];part['words']=max(len(a.split()) for a in p['w']);part['plural']=not ja and p['cls']=='thing' and all(_singular(a)!=a for a in p['w'])
        if form['parts'] and part['t']=='lit' and 't' in form['parts'][-1] and form['parts'][-1]['t']=='lit' and 'q' not in part:
            form['parts'][-1]['s']+=(' ' if part['sp'] else '')+part['s']
        else:form['parts'].append(part)
    # units: the first under which the reading passes the solver and the checker on every example
    from .api import evaluate
    why='NO_UNITS'
    if seen is not None:seen.append((tree,[tup(own[i]) for i in use],tup(asked)))
    for us,g in _units(tree,[tup(own[i]) for i in use],tup(asked)):
        f={**form,'units':json.loads(json.dumps(us)),'answer_unit':json.loads(json.dumps(g))}
        for t,a in zip(texts,answers):
            r=evaluate(read_form(f,t),'self') if read_form(f,t) else {'ok':False,'reason':'FORM_DOES_NOT_READ_ITS_EXAMPLE'}
            if not r['ok'] or r['answer']!=a:why=r.get('reason') or 'ANSWER';break
        else:return f
    raise Refused('READING_REFUSED:'+str(why)[:120])

def _whole_words(ts,an):
    """Japanese has no spaces: a character two different words happen to share ('ん' of りんご and みかん) is not wording.
    A run of one or two shared characters between two places counts only when it is a particle or a mark"""
    runs=[];
    for a in an:
        if runs and all(x==y+1 for x,y in zip(a,runs[-1][-1])):runs[-1].append(a)
        else:runs.append([a])
    out=[]
    for i,r in enumerate(runs):
        s=[ts[0][a[0]] for a in r];edge=i in(0,len(runs)-1)
        if edge or len(r)>2 or any(t[0]=='#' for t in s) or s[0][1] in PARTICLES or not re.match(r'\w',s[0][1]):out+=r
    return out

# ---------------------------------------------------------------- the code
def pattern(form):
    """the regular expression of a form: the whole text, places as groups"""
    out=[];first={}
    ties={}
    for a,b in form['same']:ties[b]=ties.get(a,a)
    for p in form['parts']:
        s=r'\s+' if p['sp'] else ''
        if p.get('q'):s+='(?P<q>)'
        if p['t']=='lit':s+=r'\s+'.join(re.escape(x) for x in p['s'].split(' '))
        elif p['t']=='#':s+='(?P<n%d>%s)'%(p['n'],re.escape(p['s']) if 's' in p else DIGITS if form['lang']=='ja' else DIGITS+'|'+IN_WORDS)
        elif p['cls']=='name':
            s+='(?P<h%d>%s)'%(p['h'],r'[A-Z][a-z]{1,24}'+r'(?:\s+[A-Z][a-z]{1,24}){0,2}'*(p.get('words',1)>1) if form['lang']=='en' else r'[ぁ-んァ-ヶー一-龠]{1,8}')
        elif p['cls']=='thing':s+='(?P<h%d>%s)'%(p['h'],(r'[a-z]{2,24}s' if p['plural'] else r'[a-z]{2,24}') if form['lang']=='en' else r'[ぁ-んァ-ヶー一-龠]{1,10}')
        else:
            k=form['closed'].index(p['h']);s+='(?P<h%d>%s)'%(p['h'],'|'.join(sorted({r'\s+'.join(map(re.escape,x[k].split())) for x in form['seen']},key=lambda x:(-len(x),x))))
        out.append(s)
    return ''.join(out)

def compile_form(form):
    """the form as Python source with a function read(text): only literals of our own making are written into it"""
    amounts=[p for p in form['parts'] if p['t']=='#'];cls={p['h']:p['cls'] for p in form['parts'] if p['t']=='place'}
    return f'''# Written by TUKUYO from examples it was taught.
import re
FORM = re.compile({pattern(form)!r})
SAME = {[tuple(x) for x in form['same']]!r}
DIFFER = {[tuple(x) for x in form['differ']]!r}
CLOSED = {form['closed']!r}
SEEN = {[tuple(x) for x in form['seen']]!r}
NAMES = {sorted(h for h,c in cls.items() if c=='name')!r}
THINGS = {sorted(h for h,c in cls.items() if c=='thing')!r}
NOT_NAMES = {NOT_NAMES!r}
NOT_THINGS = {(NOT_THINGS if form['lang']=='en' else NOT_THINGS_JA)!r}
AMOUNTS = {[p['n'] for p in amounts]!r}
FIXED = {({p['n']:p['v'] for p in amounts if 'v' in p})!r}
USE = {form['use']!r}
UNITS = {form['units']!r}
ANSWER_UNIT = {form['answer_unit']!r}
WHOLE = {form['whole']!r}

NUMBER_WORDS = {NUMBER_WORDS if form['lang']=='en' else {}!r}

def amount(w):
    if w[0].isdigit():
        return w.replace(',', '')
    total = part = 0
    for x in re.split('[- ]', w):
        if x == 'hundred':
            part = (part or 1) * 100
        elif x == 'thousand':
            total, part = total + (part or 1) * 1000, 0
        elif x != 'and':
            part += NUMBER_WORDS[x]
    return str(total + part)

def one(w):
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith(('sses', 'shes', 'ches', 'xes')):
        return w[:-2]
    if len(w) > 3 and w.endswith('s') and not w.endswith('ss'):
        return w[:-1]
    return w

def read(text):
    lead = len(text) - len(text.lstrip())
    m = FORM.fullmatch(text.strip())
    if not m:
        return None
    said = {{h: ' '.join(m.group('h%d' % h).split()) for h in NAMES + THINGS + CLOSED}}
    if any(w in NOT_NAMES for h in NAMES for w in said[h].split()):
        return None
    if any({"said[h] in NOT_THINGS or one(said[h]) in NOT_THINGS" if form['lang']=='en' else "x in said[h] for x in NOT_THINGS"} for h in THINGS):
        return None
    if any(one(said[a]) != one(said[b]) for a, b in SAME):
        return None
    if any(one(said[a]) == one(said[b]) for a, b in DIFFER):
        return None
    if CLOSED and tuple(said[h] for h in CLOSED) not in SEEN:
        return None

    def unit(u):
        if u is None:
            return ''
        names = [x if isinstance(x, str) else x[1] if x[0] == 'word' else one(said[x[1]]) for x in u if x is not None]
        return '/'.join(names)

    quantities = []
    facts = []
    for n, u in zip(USE, UNITS):
        value = FIXED.get(n) or amount(m.group('n%d' % n))
        quantities.append({{'name': 'n%d' % n, 'unit': unit(u), 'integer': WHOLE[n], 'signed': False, 'about': ''}})
        facts.append({{'eq': 'n%d = %s' % (n, value), 'span': m.group('n%d' % n), 'number_start': lead + m.start('n%d' % n)}})
    quantities.append({{'name': 'answer', 'unit': unit(ANSWER_UNIT), 'integer': {form.get('answer_whole',True)!r}, 'signed': False, 'about': ''}})
    asked = text.strip()[{"m.start('q')" if form['question'] else '0'}:]
    facts.append({{'eq': {'answer = '+form['expression']!r}, 'span': asked}})
    unused = [{{'raw': m.group('n%d' % n), 'start': lead + m.start('n%d' % n), 'why': 'the same in every example and not needed for the answer'}} for n in AMOUNTS if n not in USE]
    return {{'schema': 'tukuyo.g4.fpl/1', 'lang': {form['lang']!r}, 'text': text, 'quantities': quantities, 'facts': facts,
             'ask': 'answer', 'answer_unit': unit(ANSWER_UNIT), 'unused': unused}}
'''

@lru_cache(maxsize=512)
def _reader(source):
    """our own compiled source, run here (looking for a form; a reader of the store runs in a process of its own)"""
    if S.static_check(source):raise Refused('STATIC')
    env={'__builtins__':{**{k:__builtins__[k] if isinstance(__builtins__,dict) else getattr(__builtins__,k) for k in S.ALLOWED_BUILTINS},'__import__':__import__},'__name__':'taught'}
    exec(compile(source,'taught','exec'),env)  # noqa: S102 - the output of compile_form only
    return env['read']

def read_form(form,text):return _reader(compile_form(form))(text)

def _hearing(form,text):
    """the form with the closed words of this text taken as taught too: used only to try a form on the example it was
    found without (whose words the whole lesson does teach); its meaning still comes from the other examples"""
    if not form['closed']:return form
    loose=re.sub(r'\(\?P<h(\d+)>[^()]*\)',lambda m:'(?P<h%s>%s)'%(m[1],r'[A-Za-z]+(?:\s+[A-Za-z]+){0,2}' if form['lang']=='en' else r'[^\s\d。、]{1,10}') if int(m[1]) in form['closed'] else m[0],pattern(form))
    m=re.fullmatch(loose,text.strip())
    return {**form,'seen':form['seen']+[[' '.join(m['h%d'%h].split()) for h in form['closed']]]} if m else form

def outside(form,source,text):
    """is it sure, without running the source, that it does not read text? Only for our own compiled source"""
    try:return compile_form(form)==source and re.fullmatch(pattern(form),text.strip()) is None
    except (KeyError,TypeError,ValueError,IndexError,re.error):return False

# ---------------------------------------------------------------- the lesson
def altered(form,examples):
    """texts that look like the form and must not be read"""
    out=[]
    for e in examples[:2]:
        t=' '.join(str(e['text']).split());m=re.fullmatch(pattern(form),t)
        if not m:continue
        ja=form['lang']=='ja'
        for p in form['parts']:
            g=p['t']=='#' and 's' not in p and 'n%d'%p['n'] or p['t']=='place' and p['cls']!='seen' and 'h%d'%p['h']
            if not g:continue
            a,b=m.span(g);put=lambda w:out.append(t[:a]+w+t[b:])
            if p['t']=='#':put('何' if ja else 'some')
            elif p['cls']=='name':
                if not ja:put('Nobody')
                if any(p['h'] in s for s in form['same']):put('ほかのひと' if ja else 'Zed')
            else:
                if not ja:put('dozens')
                if any(p['h'] in s for s in form['same']):put('ほかのもの' if ja else 'umbrellas' if p['plural'] else 'umbrella')
        out+=[t+(' そのあと2つなくしました。' if ja else ' Then 2 more were lost.'),('きのうのことです。' if ja else 'It was not so. ')+t]
    return list(dict.fromkeys(out))

def proved(examples,form):
    """the form, when no other rule gives all their answers as well (r46, rivals.py: 6 and 3 are 9, 14 and 7 are 21, 22 and 11 are 33)"""
    from .rivals import rivals,rows_of
    use=form['use'];rows=[([v[i] for i in use],a) for v,a in rows_of(examples)]
    if len(rivals(rows))>1:raise Refused('ANOTHER_RULE_FITS')
    return form
def _would_tell(examples):
    """the problem whose answer would tell which of the rules that fit it is"""
    from .rivals import telling,rows_of
    use=induce(examples)['use'];return telling(examples[0]['text'],[([v[i] for i in use],a) for v,a in rows_of(examples)],use)
PUT_ANOTHER_WAY=('A_PLACE_IS_EMPTY_IN_AN_EXAMPLE','NOT_ONE_WORDING')
def fitting(examples):
    """the examples without the one that is put another way than all the others (r45: 'there are 12 rooms' said without its counter among 'there are
    7つ rooms'), when it is only one, at least MIN_EXAMPLES are left, and the calculation of the others gives its answer as well. The first is
    the problem itself: it is never left out. Else all of them. When answers do not fit together nothing is ever left out"""
    try:induce(examples);return examples
    except Refused as e:
        if str(e) not in PUT_ANOTHER_WAY or len(examples)<=MIN_EXAMPLES:return examples
    out=[]
    for i in range(1,len(examples)):
        rest=examples[:i]+examples[i+1:]
        try:f=induce(rest)
        except Refused:continue
        v=[x.value for x in N.find(examples[i]['text'])]
        if len(v)==len(f['whole']) and _val(_tree(f['tree']),[v[j] for j in f['use']])==Fraction(examples[i]['answer'].replace(',','')):out.append(rest)
    return out[0] if len(out)==1 else examples
def why_not(examples):
    """why no way of reading can be found in these examples ([{'text','answer'}]), or None when one can (nothing is written or tried)"""
    from . import api
    examples=[{'text':' '.join(str(e['text']).split()),'answer':str(e['answer'])} for e in examples[:MAX_EXAMPLES]]
    if len(examples)<MIN_EXAMPLES:return 'THREE_EXAMPLES_NEEDED'
    try:examples=fitting(examples);proved(examples,induce(examples))
    except Refused as e:return str(e)
    for i,e in enumerate(examples):
        try:f=_hearing(induce(examples[:i]+examples[i+1:]),e['text']);r=read_form(f,e['text']);ev=api.evaluate(r,'self') if r else None
        except Refused:continue
        if ev and ev['ok']:return None if S._same(ev['value'],e['answer']) else 'ANOTHER_ANSWER_WITHOUT_THE_EXAMPLE'
    return 'DOES_NOT_CARRY_OVER'

def learn(data,examples,note=''):
    """a lesson: examples [{'text','answer'}] of one way of putting a problem. The caller holds the individual's lock"""
    from . import api,growth
    if not isinstance(examples,(list,tuple)) or len(examples)<MIN_EXAMPLES:return {'ok':True,'decision':'skipped','reason':'THREE_EXAMPLES_NEEDED'}
    if any(not isinstance(e,dict) or not isinstance(e.get('text'),str) or e.get('answer') is None for e in examples):return {'ok':False,'decision':'skipped','reason':'EXAMPLES'}
    examples=[{'text':' '.join(e['text'].split()),'answer':str(e['answer'])} for e in examples[:MAX_EXAMPLES]]
    # what it makes of them alone; what it cannot read is kept, as when it meets a problem
    met=[api.solve(e['text'],llm='off',data=data,learn=False) for e in examples]
    if all(r.get('answer') is not None for r in met):
        right=all(S._same(r['answer'],e['answer']) for r,e in zip(met,examples))
        return {'ok':True,'decision':'skipped','reason':'ALREADY_READS_IT' if right else 'READS_IT_TO_ANOTHER_ANSWER'}
    active=S.Store(data).load()['entries']['active']
    if sum(1 for e in active if e['name'].startswith('taught-'))>=MAX_FORMS:return {'ok':True,'decision':'skipped','reason':'ACTIVE_LIMIT'}
    try:whole=examples;examples=fitting(examples);met=[r for e,r in zip(whole,met) if e in examples];form=proved(examples,induce(examples))
    except Refused as e:return {'ok':True,'decision':'skipped','reason':str(e),**({'would_tell':q} if str(e)=='ANOTHER_RULE_FITS' and (q:=_would_tell(examples)) else {})}
    # a form found without one of them reads that one to its answer
    shown=0
    for i,e in enumerate(examples):
        try:f=_hearing(induce(examples[:i]+examples[i+1:]),e['text']);r=read_form(f,e['text']);ev=api.evaluate(r,'self') if r else None
        except Refused:continue
        if ev and ev['ok']:
            if not S._same(ev['value'],e['answer']):return {'ok':True,'decision':'skipped','reason':'ANOTHER_ANSWER_WITHOUT_THE_EXAMPLE'}
            shown+=1
    if not shown:return {'ok':True,'decision':'skipped','reason':'DOES_NOT_CARRY_OVER'}
    source=compile_form(form);sha=S.source_sha(source)
    out,fault=S.run_reader(source,[e['text'] for e in examples]+altered(form,examples))
    if fault:return {'ok':False,'decision':'skipped','reason':'READER_FAULT','fault':fault}
    if any(not x.get('spec') for x in out[:len(examples)]) or any(x.get('spec') is not None or x.get('error') for x in out[len(examples):]):
        return {'ok':True,'decision':'skipped','reason':'READS_WHAT_IT_MUST_NOT'}
    for e,r in zip(examples,met):
        if r.get('answer') is None:growth.keep(data,e['text'],growth.cannot_read(r) or {'why':'story','reason':str(r.get('reason')),'parents':None})
    from .codegen import REGRESSION
    tests=[{'text':e['text'],'gold':e['answer']} for e in examples]+[{'text':t,'gold':g} for t,g in REGRESSION]
    res=S.propose(data,source,'taught-'+sha[:16],tests=tests,example=examples[0]['text'],form=form,
                  synthesis={'taught':len(examples),'carried_over':shown,'expression':form['expression']},note=str(note)[:120] or 'written from examples it was taught')
    return {**res,'generated':True,'source_sha256':sha,'expression':form['expression'],'carried_over':shown,'altered_refused':len(out)-len(examples)}

def study(data,lessons,limit=60):
    """lessons, one way of putting a problem each; what became of each of them"""
    ls=lessons.get('lessons') if isinstance(lessons,dict) else [{'examples':lessons}]
    if not isinstance(ls,list) or not ls or len(ls)>limit:raise ValueError('LESSONS')
    out=[]
    for l in ls:
        r=learn(data,(l or {}).get('examples') if isinstance(l,dict) else None,note=str((l or {}).get('note') or '') if isinstance(l,dict) else '')
        out.append({k:r[k] for k in ('decision','reason','reasons','expression','carried_over','altered_refused','measure','fault') if r.get(k) not in (None,[])}|({'name':'taught-'+r['source_sha256'][:16]} if r.get('source_sha256') else {}))
    c={}
    for r in out:c[r['decision']]=c.get(r['decision'],0)+1
    return {'ok':True,'lessons':len(ls),'decisions':c,'results':out}
