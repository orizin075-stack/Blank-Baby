"""Small, explicit semantic checks shared by all routes, including external readings."""
import re
from . import fpl
SUBSET=re.compile(r"(?P<who>[a-z]+) has (?P<n>\d+) (?P<item>[a-z]+),?\s+including (?P<k>\d+) (?:red|green|blue|yellow|small|large) (?P=item)\.\s*how many (?P=item) does (?:he|she|(?P=who)) have\?",re.I)
PLAIN=re.compile(r"(?:there are|[a-z]+ has) (\d+) ([a-z]+)\.\s*how many \2(?: does (?:he|she) have)?\?",re.I)
_HOLDING_QUERY=re.compile(r'\bhow many [a-z ]{1,48} (?:does|did) (he|she) (?:have|own)\b',re.I)
_SWITCH=re.compile(r'(?:^|[.!?]\s*|\b(?:and|then|but)\s+)(?:today,?\s+|yesterday,?\s+)?(he|she)\b',re.I)
def _reference_issue(text):
    # No inference of gender from names. A change in the reference needs a
    # separate actor; do not let another reading silently bind both to one.
    query=_HOLDING_QUERY.search(text)
    if query and any(m[1].lower()!=query[1].lower() for m in _SWITCH.finditer(text,0,query.start())):
        actors={name.lower() for name in re.findall(r'\b[A-Z][a-z]+\b',text[:query.start()])
                if name.lower() not in ('he','she','today','yesterday','now','then','later','initially','finally')}
        if len(actors)<=1:return 'EN:PRONOUN_CONFLICT'
    # One dated observation does not establish a later balance.
    if re.fullmatch(r'(?:yesterday,?\s+)?[a-z]+ (?:had|owned|held) \d+ [a-z]+(?: yesterday)?\.\s*how many [a-z]+ does [a-z]+ (?:have|own)(?: today| now| left)?\?',text.strip(),re.I) and re.search(r'\byesterday\b',text,re.I):
        return 'EN:UNOBSERVED_CURRENT_STOCK'

def issue(text):
    from . import numbers as N
    if 'how many' in text.lower():
        problem=_reference_issue(text)
        if problem:return problem
    notation=N.notation_issue(text)
    if notation:return notation
    for match in re.finditer('['+N.KNUM+']+',text):
        if text[match.end():].startswith(N.COUNTERS) and N.kanji_value(match[0]) is None:return 'MALFORMED_QUANTITY'
    if re.search(r'\d+割\d{2,}分|\d+/\d+/\d+|\d+万\d+万',text):return 'AMBIGUOUS_QUANTITY_NOTATION'
    if re.search(r'(?<!\w)\d+(?:\.\d+)?[eE][+-]?\d+',text):
        for e in re.finditer(r'\d+(?:\.\d+)?[eE]([+-]?\d+)',text):
            if len(e[1])>3 or abs(int(e[1]))>36:return 'NUMBER_OUT_OF_BOUNDS'
    if re.search(r'\d{121}',text):return 'NUMBER_OUT_OF_BOUNDS'
    # 'some' (何個か食べました, いくつか, いくらか払いました) leaves an amount unsaid; the question itself (残りは何個か？,
    # 合計はいくらか。) does not (r20: the question was taken for an unsaid amount, and a correct answer withheld)
    # (r42: nor does a question that goes on with かかる: 何円かかりましたか)
    if re.search(r'(?:何(?:個|人|本|枚|匹|冊|円)か|いくつか|いくらか)(?!\s*(?:[？?]|[。．]?\s*$))(?<!何円か)|何円か(?!\s*(?:[？?]|[。．]?\s*$)|か(?:り|る|っ)[^。．？?]*(?:か|の|でしょう|[？?])\s*[。．？?]*\s*$)',text):return 'UNSPECIFIED_AMOUNT'
    if re.search(r'\b(?:may|might|could possibly)\s+(?:buy|get|receive|lose|sell|give|add|take)\b',text,re.I):return 'POSSIBLE_EVENT'
    if re.search(r'\bincluding\b',text,re.I):
        m=SUBSET.fullmatch(text.strip())
        if not m or int(m['k'])>int(m['n']):return 'UNRESOLVED_SUBSET'
def mismatch(text,value):
    m=SUBSET.fullmatch(text.strip()) or PLAIN.fullmatch(text.strip())
    return m and value!=int(m['n'] if 'n' in m.groupdict() else m[1])
def known_ok(s,num,unit,text=''):
    # Bind cross-language units to the stated object, not just a counter.
    if unit=='個/台' and '車輪' in text:
        vehicles={'自転車':('bicycle',2),'三輪車':('tricycle',3),'一輪車':('unicycle',1),
                  '車':('car',4),'自動車':('car',4)}
        for vehicle,(word,count) in vehicles.items():
            if (num==count and s==f"{'an' if word=='unicycle' else 'a'} {word} has {count} wheels" 
                    and re.search(r'(?:^|[。、\s])'+vehicle+r'(?:が|は|を)?\s*[0-9０-９]+台',text)):
                return True
    if num==7 and s=='7 days in a week' and unit in ('night','morning','evening','afternoon'):
        return bool(re.search(r'\b(?:each|every|per) '+unit+r'\b',text,re.I)
                    and re.search(r'\bin (?:a|one) week\b',text,re.I))
    # Accept only enumerated facts/conversions, bound to the declared rate where available.
    if fpl.KNOWN_FACTS.get(s)==num:
        m=re.fullmatch(r'an? (\w+) has \d+ (\w+)',s)
        return bool(m and fpl.parse_unit(unit)==fpl.parse_unit(m[2]+'/'+m[1]))
    from .reader_en import CONVERT,IRREG_PL
    from .reader_ja import CONVERT as JA
    from .reader_ja_more import CONVJ
    compact=lambda x:''.join(x.lower().split())
    for (b,a),v in CONVERT.items():
        plural=IRREG_PL.get(a,a+'s')
        if num==v and re.fullmatch(fr'{v} (?:{plural}|{a}s) in an? {b}',s) and fpl.parse_unit(unit)==fpl.parse_unit(a+'/'+b):return True
    for (b,a),(v,msg) in {**{key:(v,f'1{key[0]} = {v}{key[1]}') for key,v in CONVJ.items()},**JA}.items():
        if num==v and compact(s)==compact(msg) and fpl.parse_unit(unit)==fpl.parse_unit(a+'/'+b):return True
    if (s,num)==('1週間は7日',7):return fpl.parse_unit(unit)=={'日':1}
    # r21: the sides of a square, said in English as in Japanese, and only of a text about a square
    if (s,num) in {('正方形の辺は4本',4),('a square has 4 sides',4)}:
        return not fpl.parse_unit(unit) and bool(re.search(r'正方形|\bsquares?\b',text,re.I))
    return (s,num) in {('行きと帰りで2回',2),('1わりは10分の1',10)} and not fpl.parse_unit(unit)

def answer_unit_ok(text,display,formal):
    aliases={'ドル':'dollar','$':'dollar','日':'day','円':'yen','時間':'hour','分':'minute'}
    def units(u):
        d={}
        for key,n in fpl.parse_unit(u).items():
            key=aliases.get(key,key);d[key]=d.get(key,0)+n
        return {k:n for k,n in d.items() if n}
    a,b=units(display),units(formal)
    if a==b:return True
    # A daily total can be displayed in currency when the QUESTION supplies its denominator.
    q=re.split(r'[。.!！?？]',text.rstrip('。.!！?？')) 
    for last in reversed(q):
        if not last.strip() or last.strip().startswith('（'):continue
        return bool(re.search(r'毎日|１日あたり|1日あたり|per day|each day',last,re.I) and
                    b.get('day')==-1 and a=={k:n for k,n in b.items() if k!='day'})
    return False
