"""generation 4: every number a problem states, with its position in the text (Japanese and English).

find(text) -> [Num(value, start, end, raw, kind)], in text order, never overlapping
  digits   16  1,000  2.5  3/4  (fullwidth digits too)
  jbig     8万  1万5千  2億3000万 (the multipliers applied)
  kanji    三十五人  二つ (only right before a counter, so 一緒 三角形 一部 are not numbers)
  jfrac    4分の3 -> 3/4   三分の一 -> 1/3
  percent  40%  40パーセント -> 40 ; 6割 -> 60 ; 2割5分 -> 25
  half     半分 -> 1/2 ; the 半 of 2時間半 -> 1/2
  word     English number words: twenty-five, a hundred, a dozen, half, twice, double, triple, a quarter,
           two-thirds, one and a half
  ordinal  2つ目 2番目 第2 2nd, the second (a position, not an amount)
Positions refer to the original text: normalising fullwidth digits keeps every length, so a fact's span can be
checked against them. optional(n) tells the grounding check which numbers a reading may leave unused without
saying why: ordinals and the value 1 (1個あたり2ドル, one day).
"""
from __future__ import annotations
import re
from collections import namedtuple
from contextvars import ContextVar
from functools import wraps
from fractions import Fraction

Num=namedtuple('Num','value start end raw kind')
_FW=str.maketrans({**{chr(0xFF10+i):str(i) for i in range(10)},'，':',','．':'.','％':'%','／':'/','－':'-'})
KD={'〇':0,'零':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'两':2}
KU={'十':10,'百':100,'千':1000}
KB={'万':10**4,'億':10**8,'兆':10**12}
KNUM='〇零一二三四五六七八九十百千万億兆两'
COUNTERS=('つ','人','個','本','枚','匹','頭','羽','冊','台','回','日','週間','週','か月','ヶ月','カ月','ケ月','年','時間','時','分','秒','歳','才',
          '円','倍','杯','箱','袋','組','足','着','軒','階','度','皿','粒','切れ','束','缶','ページ','キロ','メートル','センチ','ミリ','リットル','グラム',
          '点','周','問','品','種類','色','曲','通','件','名','チーム','席','部屋','か所','ヶ所','カ所','箇所','パック','ダース','セット','歩','行','列')
NOT_NUMBER_AFTER_JUBUN=('な','に','だ','で','です','すぎ','過ぎ')

def kanji_value(s):
    total=0;section=0;digit=None;small=10000;large=10**16
    for ch in s:
        if ch in KD:
            if digit is not None:return None          # 二三 is not a number
            digit=KD[ch]
        elif ch in KU:
            if KU[ch]>=small:return None
            small=KU[ch]
            section+=(1 if digit is None else digit)*KU[ch];digit=None
        elif ch in KB:
            if KB[ch]>=large:return None
            small=10000;large=KB[ch]
            section+=digit or 0;digit=None
            if section==0:return None
            total+=section*KB[ch];section=0
        else:return None
    return total+section+(digit or 0)

def _big(m):
    """8万 / 1万5千 / 2億3000万 / 1万5000 -> value, or None when the multipliers are not in falling order"""
    parts=re.findall(r'(\d+(?:\.\d+)?)([兆億万千]?)',m)
    total=Fraction(0);last=None
    for num,mult in parts:
        k={'兆':10**12,'億':10**8,'万':10**4,'千':1000,'':1}[mult]
        if last is not None and k>=last:return None
        total+=Fraction(num)*k;last=k
    return total

EN_UNITS={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12,
          'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19}
EN_TENS={'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
EN_SCALE={'hundred':100,'thousand':1000,'million':10**6,'billion':10**9,'trillion':10**12}
EN_DEN={'half':2,'halves':2,'third':3,'thirds':3,'fourth':4,'fourths':4,'quarter':4,'quarters':4,'fifth':5,'fifths':5,'sixth':6,'sixths':6,
        'seventh':7,'sevenths':7,'eighth':8,'eighths':8,'ninth':9,'ninths':9,'tenth':10,'tenths':10}
EN_ORD={'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,'eleventh':11,'twelfth':12}
EN_MULT={'twice':2,'double':2,'doubled':2,'triple':3,'tripled':3,'thrice':3,'quadruple':4}
ORD_DET={'the','his','her','its','their','my','your','our','every','each'}

_ONE_BEFORE=re.compile(r'\b(?:per|every|each|into|onto|in|on)\s*$',re.I)
_ONE_AFTER_EN=[re.compile(r'^\s+of\b',re.I),
               re.compile(r'^\s+[A-Za-z]+(?:\s+[A-Za-z]+)?(?:\s+of\s+[A-Za-z]+(?:\s+[A-Za-z]+)?)?\s+(?:costs?|weighs?|holds?|contains?|has|have|takes?|can\s+\w+)\s+[^.?!]*?\d',re.I)]
_ONE_AFTER_JA=[re.compile(r'^[^\s\d。、，,．.!?？！]{0,3}(?:あたり|当たり|につき|ごとに|ごと|毎)'),
               re.compile(r'^[^\s\d。、，,．.!?？！]{1,3}(?:に|で)[^。！？!?]*?[0-9０-９一二三四五六七八九十百千万]')]
def optional(n,text=None):
    """may a reading leave this number out? Ordinals ('the first half' too), and the number 1 as the base of a rate or a pronoun: '1個あたり',
    '1日に8ページ', 'per 1 kg', 'one pack costs 11 dollars', 'one bag of rice costs $3', 'into one album', 'in one year', 'one of them'. Any other 1 ('1 banana popsicle', 'one more
    cat') is an amount and must be bound or declared unused. Without the text, every 1 is taken as optional (the rule
    of earlier callers)"""
    if n.kind=='ordinal':return True
    # 'In the first half of the game', 'the second half': a part of the time, not an amount
    if text is not None and n.raw.lower()=='half' and re.search(r'\b(?:first|second|other|last|latter)\s*$',text[max(0,n.start-12):n.start],re.I):return True
    if n.value!=1:return False
    if text is None:return True
    before,after=text[max(0,n.start-12):n.start],text[n.end:n.end+60]
    if _ONE_BEFORE.search(before):return True
    if n.kind=='word' and re.match(r'^\s+the\b',after,re.I):return True     # 'one the pickers' (one of the pickers)
    return any(r.search(after) for r in _ONE_AFTER_EN+_ONE_AFTER_JA)

def _en(text,taken):
    toks=[(m.group().lower(),m.start(),m.end()) for m in re.finditer(r'[A-Za-z]+',text)]
    n=len(toks);out=[]
    def gap(a,b):return text[toks[a][2]:toks[b][1]]
    def adj(a,b):return gap(a,b) in (' ','-')
    def phrase(i):
        """a cardinal from toks[i]: (value, next index) or None"""
        value=0;cur=None;j=i;scaled=False
        if toks[i][0]=='a':
            if i+1<n and adj(i,i+1) and toks[i+1][0] in EN_SCALE:cur=1;j=i+1
            else:return None
        while j<n:
            if j>i and not adj(j-1,j):break
            t=toks[j][0]
            if t=='and':
                if j+1<n and adj(j,j+1) and (toks[j+1][0] in EN_UNITS or toks[j+1][0] in EN_TENS) and (scaled or cur is not None and cur%100==0 and cur>0):
                    j+=1;continue
                break
            if t in EN_UNITS:
                if cur is not None and not (cur%100==0 and cur>0 or cur%10==0 and cur%100!=0 and EN_UNITS[t]<10):break
                cur=(cur or 0)+EN_UNITS[t]
            elif t in EN_TENS:
                if cur is not None and not (cur%100==0 and cur>0):break
                cur=(cur or 0)+EN_TENS[t]
            elif t=='hundred':
                if cur is None or cur>=100:break
                cur*=100
            elif t in ('thousand','million','billion','trillion'):
                if cur is None and j>i and toks[j-1][0]=='thousand' and t=='million' and value==1000:
                    value*=10**6;j+=1;continue
                if cur is None:break
                value+=cur*EN_SCALE[t];cur=None;scaled=True
            else:break
            j+=1
        if j==i or (cur is None and not scaled):return None
        return Fraction(value+(cur or 0)),j
    i=0
    while i<n:
        w,s,e=toks[i]
        if any(a<e and s<b for a,b in taken):i+=1;continue
        prev=toks[i-1][0] if i and adj(i-1,i) else ''
        if w in EN_MULT:out.append(Num(Fraction(EN_MULT[w]),s,e,text[s:e],'word'));i+=1;continue
        if w=='a' and i+1<n and adj(i,i+1) and toks[i+1][0] in ('dozen','half','third','quarter','fifth','sixth','seventh','eighth','ninth','tenth'):
            nxt,_,e2=toks[i+1];out.append(Num(Fraction(12) if nxt=='dozen' else Fraction(1,EN_DEN[nxt]),s,e2,text[s:e2],'word'));i+=2;continue
        if w=='half':out.append(Num(Fraction(1,2),s,e,text[s:e],'word'));i+=1;continue
        if w=='dozen':out.append(Num(Fraction(12),s,e,text[s:e],'word'));i+=1;continue
        if w in EN_ORD and prev in ORD_DET:out.append(Num(Fraction(EN_ORD[w]),s,e,text[s:e],'ordinal'));i+=1;continue
        r=phrase(i)
        if not r:i+=1;continue
        v,j=r;end=toks[j-1][2]
        if j<n and adj(j-1,j) and toks[j][0]=='point':
            k=j+1;digits=''
            while k<n and adj(k-1,k) and toks[k][0] in EN_UNITS and 0<=EN_UNITS[toks[k][0]]<=9:
                digits+=str(EN_UNITS[toks[k][0]]);k+=1
            if digits and len(digits)<=36:
                out.append(Num(v+Fraction(int(digits),10**len(digits)),s,toks[k-1][2],text[s:toks[k-1][2]],'word'));i=k;continue
        if j<n and adj(j-1,j) and toks[j][0] in EN_DEN and 0<v<=20:          # two thirds, three-quarters
            out.append(Num(v/EN_DEN[toks[j][0]],s,toks[j][2],text[s:toks[j][2]],'word'));i=j+1;continue
        if j+2<n and toks[j][0]=='and' and toks[j+1][0]=='a' and adj(j-1,j) and adj(j,j+1) and adj(j+1,j+2) and toks[j+2][0] in ('half','quarter','third'):
            out.append(Num(v+Fraction(1,EN_DEN[toks[j+2][0]]),s,toks[j+2][2],text[s:toks[j+2][2]],'word'));i=j+3;continue
        if j<n and adj(j-1,j) and toks[j][0]=='dozen':
            out.append(Num(v*12,s,toks[j][2],text[s:toks[j][2]],'word'));i=j+1;continue
        out.append(Num(v,s,end,text[s:end],'word'));i=j
    return out

# Lex each connected quantity before trying specialised readers. Preserve offsets:
# a rejected literal must never contribute a shorter, apparently valid number.
_DIGRUN=re.compile(r'(?<![0-9])(?:\.[0-9]+|[0-9]+)(?:[.,]+[0-9]+)*')
_DEC=re.compile(r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?|\.[0-9]+')
_JPART=rf'(?:[0-9]+(?:\.[0-9]+)?|[{KNUM}]+)'
_JFRAC=re.compile(rf'(?<![0-9.{KNUM}])({_JPART})分の({_JPART})')
_OPERAND=r'(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?|\.[0-9]+'
_SLASH=re.compile(rf'(?<![0-9.])({_OPERAND})\s*/\s*([+−-]?)({_OPERAND})(?![0-9])')
_LIST=re.compile(r'[(\[]\s*([+-]?[0-9]+(?:\s*,\s*[+-]?[0-9]+)+)\s*[)\]]')
def _prepare(text):
    t=text.translate(_FW)
    # Explicit integer tuples/lists: retain established thousands notation in
    # (1,234), but do not treat (2,3) or [1,2,3] as broken money amounts.
    chars=list(t)
    for m in _LIST.finditer(t):
        if (m[0][0],m[0][-1]) not in (('(',')'),('[',']')) or (m[0][0]=='(' and _DEC.fullmatch(m[1])):continue
        for i in range(m.start(1),m.end(1)):
            if chars[i]==',':chars[i]=' '
    return ''.join(chars)
def _invalid(t):
    hits=[]
    for m in _DIGRUN.finditer(t):
        if len(m[0].replace(',','').replace('.',''))>120:
            hits.append((m.start(),m.end(),'NUMBER_OUT_OF_BOUNDS'))
        elif not _DEC.fullmatch(m[0]):
            hits.append((m.start(),m.end(),'MALFORMED_DECIMAL' if '.' in m[0] else 'MALFORMED_GROUPING'))
    for m in _SLASH.finditer(t):
        if not m[3].strip(',.0'):hits.append((m.start(),m.end(),'ZERO_DENOMINATOR'))
    for m in _JFRAC.finditer(t):
        if max(map(len,m.groups()))>120:
            hits.append((m.start(),m.end(),'NUMBER_OUT_OF_BOUNDS'));continue
        a,b=(Fraction(x) if x[0].isdigit() else kanji_value(x) for x in m.groups())
        if a is None or b is None:hits.append((m.start(),m.end(),'MALFORMED_JAPANESE_FRACTION'))
        elif not a:hits.append((m.start(),m.end(),'ZERO_DENOMINATOR'))
    return hits
def notation_issue(text):
    return next((why for _,_,why in _invalid(_prepare(text))),None)

# The readers, solver and grounding checker rescan the same problem. Keep
# only immutable tokens for this invocation; never retain a question globally.
_scan=ContextVar('tukuyo_number_scan',default=None)

def reuse_input_scan(fn):
    @wraps(fn)
    def wrapped(text,*args,**kwargs):
        token=_scan.set((text,None))
        try:return fn(text,*args,**kwargs)
        finally:_scan.reset(token)
    return wrapped

def find(text):
    state=_scan.get()
    if state is None or state[0]!=text:return _find(text)
    if state[1] is None:
        state=(text,tuple(_find(text)))
        _scan.set(state)
    return list(state[1])

def _find(text):
    t=_prepare(text);taken=[];out=[]
    masked=list(t)
    for start,end,_ in _invalid(t):masked[start:end]=' '*(end-start)
    # Match magnitude first (including 万, 割 and 分の). Bind the unary
    # sign once to its complete span. Do not absorb binary subtraction.
    t=''.join(masked)
    signs={m.start() for m in re.finditer(rf'(?<![0-9A-Za-z./])[-−](?=[0-9.{KNUM}])',t)}
    for i in signs:masked[i]=' '
    t=''.join(masked)
    def add(v,s,e,kind):
        if v is None:return
        if s-1 in signs:s-=1;v=-v
        if any(a<e and s<b for a,b in taken):return
        taken.append((s,e));out.append(Num(Fraction(v),s,e,text[s:e],kind))
    K=f'[{KNUM}]+'
    for m in _JFRAC.finditer(t):
        a=Fraction(m.group(1)) if m.group(1)[0].isdigit() else kanji_value(m.group(1))
        b=Fraction(m.group(2)) if m.group(2)[0].isdigit() else kanji_value(m.group(2))
        if a and b is not None:add(Fraction(b)/a,m.start(),m.end(),'jfrac')
    decimal=r'(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)'
    for m in _SLASH.finditer(t):
        a,b=m[1].replace(',',''),m[3].replace(',','')
        if max(len(a),len(b))<=120 and Fraction(b):
            add(Fraction(a)/Fraction(b)*(-1 if m[2] in ('-','−') or m.start(3)-1 in signs else 1),m.start(),m.end(),'digits')
    for m in re.finditer(r'(?<![\w.,])(\d{1,3}(?:[ \u202f\u00a0]\d{3})+)(?=\s*(?:kg|km|m|g|円|個)\b)',t):
        v=''.join(m[1].split()).replace('−','-')
        if len(v)<=120:add(int(v),m.start(),m.end(),'digits')
    for m in re.finditer(r'(?<![\d.])(\d+(?:\.\d+)?)(‰|[²³])(?![²³\d])',t):
        if len(m[1])<=120:
            v=Fraction(m[1].replace('−','-'))
            if m[2]=='‰':add(v/1000,m.start(),m.end(),'digits')
            elif v>=0:add(v**(2 if m[2]=='²' else 3),m.start(),m.end(),'digits')
    for m in re.finditer(rf'(?<![\d.])({decimal})([eE][+-]?\d+)?(?:\s*(%|パーセント)|([½¼¾⅓⅔⅛⅜⅝⅞]))?',t):
        raw=m[1].replace(',','').replace('−','-')
        if not (m[2] or m[3] or m[4] or raw.startswith(('-','.'))):continue
        if len(raw)>120 or m[2] and (len(m[2])>5 or abs(int(m[2][1:]))>36):
            raise ValueError('NUMBER_OUT_OF_BOUNDS')
        v=Fraction(raw+(m[2] or ''))
        if m[4]:
            fr=dict(zip('½¼¾⅓⅔⅛⅜⅝⅞',map(Fraction,['1/2','1/4','3/4','1/3','2/3','1/8','3/8','5/8','7/8'])))[m[4]]
            v+=-fr if raw.startswith('-') else fr
        add(v,m.start(),m.end(),'percent' if m[3] else 'digits')
    for m in re.finditer(r'(\d+(?:\.\d+)?|[一二三四五六七八九十])割(?:(\d|[一二三四五六七八九])分)?',t):
        a=Fraction(m[1]) if m[1][0].isdigit() else kanji_value(m[1]);b=m[2]
        b=0 if not b else int(b) if b.isdigit() else kanji_value(b)
        add(10*a+b,m.start(),m.end(),'percent')
    for m in re.finditer(r'(?:\d+(?:\.\d+)?[兆億万千])+(?:\d+(?:\.\d+)?)?',t):
        if m.end()<len(t) and t[m.end()-1]=='千' and t[m.end():m.end()+1]=='葉':continue
        add(_big(m.group()),m.start(),m.end(),'jbig')
    for m in re.finditer(r'第\s*(\d+)|(\d+)\s*(?:つ目|番目|日目|回目|個目|人目|週目|年目|か月目|ヶ月目|位|st\b|nd\b|rd\b|th\b)',t):
        g=m.group(1) or m.group(2);s=m.start(1) if m.group(1) else m.start(2);add(int(g),s,s+len(g),'ordinal')
    for m in re.finditer(r'(?<![\d.,/])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])|(?<![\d.])\d+(?:\.\d+)?(?:/\d+(?![\d.]))?',t):
        g=m.group().replace(',','')
        try:v=Fraction(g)
        except (ValueError,ZeroDivisionError):continue
        add(v,m.start(),m.end(),'digits')
    for m in re.finditer(rf'{K}',t):
        s,e=m.start(),m.end();rest=t[e:e+4]
        if not rest.startswith(COUNTERS):continue
        if m.group()=='十' and rest.startswith('分') and t[e+1:e+3].startswith(NOT_NUMBER_AFTER_JUBUN):continue
        if t[s-1:s] in ('唯','統','同','万'):continue
        add(kanji_value(m.group()),s,e,'kanji')
    for m in re.finditer(r'半分|(?:(?<=時間)|(?<=か月)|(?<=ヶ月)|(?<=カ月)|(?<=年)|(?<=日))半',t):add(Fraction(1,2),m.start(),m.end(),'half')
    for n in _en(t,taken):add(n.value,n.start,n.end,n.kind)
    return sorted(out,key=lambda n:n.start)
