"""Closed inventory and tender forms; all matches cover the entire problem."""
import re

ITEM='りんご|リンゴ|みかん|ミカン|パン|梨|桃|レモン|ボール'
PERSON='[一-龥ァ-ヶー]{1,8}'
NUM='[0-9]{1,8}'
def group(name,pat):return '(?P<'+name+'>'+pat+')'
a,b,c=[group(k,NUM) for k in 'abc']
i,j,q=[group(k,ITEM) for k in ('i','j','q')]
x,y,z=[group(k,PERSON) for k in 'xyz']
head=i+'が'+a+'個あります。'
forms={
 'neg_en':r'(?P<x>[A-Z][a-z]{1,19}) had '+a+r' (?P<i>apples|oranges|pears|pens|marbles)\. (?:He|She|(?P=x)) did not give away '+b+r' (?P=i)(?P<zero>; none were given away)?\. How many (?P=i) does (?:he|she|(?P=x)) have now\?',
 'subset':head+b+'個は(?:赤い|青い|小さい|大きい)'+j+'です。全部で何個ですか[？?]',
 'event':head+'(?:'+group('tom','明日')+'|)'+b+'個(?:は)?'+group('verb','買いませんでした|買う予定です')+group('zero','。買った数はゼロです|')+'。'+group('when','今|明日')+'何個ありますか[？?]',
 'owner':x+'は'+i+'を'+a+'個持っています。'+y+'は'+b+'個持っています。'+z+'は何個持っていますか[？?]',
 'item':i+'が'+a+'個と'+j+'が'+b+'個あります。'+q+'は何個ありますか[？?]',
 'tender':group('lot','1')+'個'+a+'円の'+i+'を'+b+'個買い、'+c+'円払いました。お(?:つり|釣り)はいくらですか[？?]'}
enitems='apples|oranges|pears|pens|marbles'
counts='one two three four five six seven eight nine ten'.split()
forms.update({
 'duty':r'(?P<x>[A-Z][a-z]{1,19}) has '+a+' '+group('i',enitems)+r'\. (?:He|She|(?P=x)) must buy '+b+r' (?P=i)\. How many (?P=i) does (?:he|she|(?P=x)) have now\?',
 'timeline':x+'は'+i+'を'+a+'個'+group('tense','持っていました|持っています')+'。'+group('past','昨日|')+j+'を'+b+'個買いました。'+group('question','最初は何個持っていましたか|何個買いましたか|(?:今)?(?:'+PERSON+'は)?(?:'+ITEM+')(?:は何個ありますか|を何個持っていますか)')+'[。？?]',
 'set_ja':i+'は(?:全部で|合計)'+a+'個です。そのうち(?:赤い|青い|小さい|大きい)ものは'+b+'個です。'+q+'は(?:全部で|合計)何個ですか[？?]',
 'future_ja':head+'(?:明日|あす)'+b+'個(?:買う|買い足す)(?:つもり|予定)です。'+group('time','現時点では|今は|明日は')+'何個ですか[？?]',
 'pair_ja':x+'の'+i+'は'+a+'個、'+y+'の'+j+'は'+b+'個です。'+z+'はいくつ持っていますか[？?]',
 'list_ja':i+'が'+a+'個、'+j+'が'+b+'個あります。'+q+'だけ数えると何個ですか[？?]',
 'change_ja':i+'を'+b+'個、'+group('lot','1')+'個につき'+a+'円で買いました。'+c+'円を出すとお(?:釣り|つり)は何円ですか[？?]',
 'none_en':r'(?P<x>[A-Z][a-z]{1,19}) had '+a+' '+group('i',enitems)+r'\. (?:He|She|(?P=x)) gave away no (?P=i)\. How many (?P=i) does (?P=x) have now\?',
 'set_en':r'(?P<x>[A-Z][a-z]{1,19}) has '+a+' '+group('i',enitems)+r'\. '+group('b',NUM+'|'+'|'.join(v.title() for v in counts))+r' of them are (?:red|blue|green|small|large)\. How many (?P=i) does (?P=x) have\?'
})
forms={k:re.compile(v) for k,v in forms.items()}

def item_key(s):
 return s.translate(str.maketrans('リンゴミカン','りんごみかん'))

def read(text):
 if 'yesterday' in text or 'Yesterday' in text:
    dated=_dated_stock(text)
    if dated is not None:return dated
 for tag,p in forms.items():
    m=p.fullmatch(text)
    if not m:continue
    g=m.groupdict();ask='a';unit='個'
    def no():return {'spec':None,'reason':'SCOPED_STOCK_UNRESOLVED'}
    if tag=='duty':
        if re.search(r'He must .* does she|She must .* does he',text):return no()
        unit=g['i'][:-1]
    elif tag=='timeline':
        query=g['question'];first=item_key(g['i']);second=item_key(g['j'])
        if query=='何個買いましたか':ask='b'
        elif query=='最初は何個持っていましたか':
            if g['tense']!='持っていました' or g['past']:return no()
        else:
            query=query.removeprefix('今').removeprefix(g['x']+'は')
            known=next((s for s in ITEM.split('|') if query in (s+'は何個ありますか',s+'を何個持っていますか')),None)
            if known and item_key(known)==first==second and not g['past']:return None
            if not known or item_key(known)!=first or (first==second and not g['past']) or (g['past'] and g['tense']!='持っています'):return no()
    elif tag in ('none_en','set_en'):
        unit=g['i'][:-1]
        if tag=='set_en' and int(g['a'])<(int(g['b']) if g['b'].isdigit() else counts.index(g['b'].lower())+1):return no()
    elif tag=='set_ja':
        if item_key(g['i'])!=item_key(g['q']) or int(g['a'])<int(g['b']):return no()
    elif tag=='future_ja':
        if g['time']=='明日は':return no()
    elif tag=='neg_en':
        if not g['zero'] or re.search(r'He did not .* does she|She did not .* does he',text):return no()
        unit=g['i'][:-1]
    elif tag=='subset':
        if item_key(g['i'])!=item_key(g['j']) or int(g['a'])<int(g['b']):return no()
    elif tag=='event':
        if g['when']!='今' or (bool(g['tom'])!=(g['verb']=='買う予定です')):return no()
        if (g['verb']=='買いませんでした')!=bool(g['zero']):return no()
    elif tag in ('owner','item','pair_ja','list_ja'):
        if tag=='pair_ja' and item_key(g['i'])!=item_key(g['j']):return no()
        tag='owner' if tag in ('owner','pair_ja') else 'item'
        keys=('x','y','z') if tag=='owner' else ('i','j','q')
        left,right,target=map(g.get,keys)
        if tag=='item':left,right,target=map(item_key,(left,right,target))
        if tag=='owner' and {left,right,target}&{'本人','彼','彼女','自分','私','全員','皆','両者','二人'}:return no()
        if left==right or target not in (left,right):return no()
        ask='a' if target==left else 'b'
    else:
        if int(g['c'])<int(g['a'])*int(g['b']):return no()
        ask='change';unit='円'
    if tag=='change_ja':tag='tender'
    amounts=['a'] if tag=='none_en' else ['a','b'] if tag!='tender' else ['a','b','c']
    units=dict.fromkeys(amounts,unit)
    if tag=='tender':units.update(a='円/個',b='個',change='円')
    quantities=[dict(name=n,unit=u,integer=True) for n,u in units.items()]
    literal=lambda raw:raw if raw.isdigit() else str(counts.index(raw.lower())+1)
    facts=[{'eq':n+' = '+literal(g[n]),'span':g[n],'number_start':m.start(n)} for n in amounts]
    unused=[]
    if tag=='tender':
        facts.append({'eq':'change = c - a * b','span':text})
        unused.append({'raw':'1','start':m.start('lot'),'why':'basis of the per-item price'})
    return {'spec':{'schema':'tukuyo.g4.fpl/1','text':text,'lang':'en' if tag in ('duty','neg_en','none_en','set_en') else 'ja',
                    'reader':'tukuyo.g4.scoped_stock/1:'+tag,'quantities':quantities,'facts':facts,
                    'ask':ask,'answer_unit':unit,'unused':unused}}
 return None

# An observation is not a flow. A dated comparison is a relation between two
# observations. Only these closed stories may bridge yesterday and today.
_DATE_NOUN=r'apples|oranges|pears|pens|marbles|beads|coins|cards|pencils|books|shells|tickets|stamps|stickers|toys|balls|grapes|bananas|lemons|flowers|eggs|buttons|tokens|stones|candies|notebooks|postcards|keys|blocks|gems|socks|cherries|plums|peaches|badges|seeds|dolls|bottles|cakes|crayons'
_DATED=re.compile(
    r'(?P<who>[A-Z][a-z]{1,24}) (?P<tense>has|had) (?P<start>[0-9]{1,8}) (?P<item>'+_DATE_NOUN+r')(?P<date> yesterday| today| now)?\.\s+'
    r'(?:(?P<actor>[A-Z][a-z]{1,24}|he|she) (?P<verb>has|had|bought|received|lost|used|sold|ate) (?P<delta>[0-9]{1,8}) '
    r'(?:(?P<cmp>more|fewer|less) )?(?P=item)(?P<end> than yesterday| today| yesterday| now)\.\s+)?'
    r'How many (?P=item) (?P<aux>does|did) (?P<owner>[A-Z][a-z]{1,24}|he|she) have(?P<time> yesterday| today| now| left)?\?')
def _dated_stock(text):
    # Move a day prefix only for parsing. Ground quantities in the original
    # sentence, not in the reordered string.
    normalized=re.sub(r'(?<!\S)(Yesterday|Today),?\s+([^.!?]+)\.',
                      lambda x:x[2]+' '+x[1].lower()+'.',text.strip())
    m=_DATED.fullmatch(normalized)
    if not m:return None
    no={'spec':None,'reason':'DATED_STOCK_UNRESOLVED'}
    names=[x for x in (m['actor'],m['owner']) if x]
    if any(x!=m['who'] and x.lower() not in ('he','she') for x in names):return no
    if len({x.lower() for x in names if x.lower() in ('he','she')})>1:return no
    if m['who'] in ('He','She','They','It','Today','Yesterday'):return no
    past=m['time']==' yesterday'
    if past!=(m['aux']=='did'):return no
    earlier=m['date']==' yesterday'
    if earlier!=(m['tense']=='had'):return no
    unit={'candies':'candy','cherries':'cherry','peaches':'peach'}.get(m['item'],m['item'][:-1])
    fields=['start']
    selected='start' if past==earlier else None
    formula=None
    if m['actor']:
        fields.append('delta')
        verb,end=m['verb'],m['end']
        if m['cmp']:
            if earlier or verb!='has' or end!=' than yesterday':return no
            op='-' if m['cmp']=='more' else '+'
            formula='start '+op+' delta'
        elif verb=='has' and earlier and end in (' today',' now'):
            if not past:selected='delta'
        elif verb=='had' and not earlier and end==' yesterday':
            if past:selected='delta'
        elif verb not in ('has','had') and earlier and end==' today':
            formula='start '+('+' if verb in ('bought','received') else '-')+' delta'
        elif not (verb not in ('has','had') and not earlier and end==' yesterday'):
            return no
    sources=list(re.finditer('[0-9]+',text))
    if len(sources)!=len(fields):return no
    facts=[dict(eq=k+' = '+m[k],span=m[k],number_start=hit.start()) for k,hit in zip(fields,sources)]
    if formula:
        fields.append('derived')
        facts.append(dict(eq='derived = '+formula,span=text))
        if selected is None:selected='derived'
    if not selected:return no
    return {'spec':dict(schema='tukuyo.g4.fpl/1',text=text,lang='en',reader='tukuyo.g4.scoped_stock/1:dated',
        quantities=[dict(name=k,unit=unit,integer=True) for k in fields],facts=facts,
        ask=selected,answer_unit=unit,unused=[])}
