"""Original-clause replay with ordinal source references; independent of the FPL producer."""
import re

def item(s):return {'リンゴ':'りんご','ミカン':'みかん'}.get(s,s)

def reference(text):
    if 'yesterday' in text or 'Yesterday' in text:return _dated_reference(text.strip(),len(text)-len(text.lstrip()))
    words='one two three four five six seven eight nine ten'.split()
    token=re.compile(r'[0-9]+|\b(?:'+'|'.join(words)+r')\b',re.I)
    hits=list(token.finditer(text))
    if len(hits) not in (1,2,4) or any(len(m[0])>8 for m in hits):return None
    ns=[int(m[0]) if m[0].isdigit() else words.index(m[0].lower())+1 for m in hits]
    mask=token.sub('#',text)
    def take(k,unit='個'):
        return ns[k],unit,('source',hits[k].start())
    def choose(pair,q):
        return take(pair.index(q)) if len(pair)==2 and pair[0]!=pair[1] and q in pair else None
    def tender(p,n,c,lot):
        v=ns[c]-ns[p]*ns[n]
        return (v,'円',('change',hits[c].start(),hits[p].start(),hits[n].start())) if ns[lot]==1 and v>=0 else None
    if '。' not in text:
        parts=mask.split('. ')
        if len(parts)!=3:return None
        decl=parts[0].split()
        if len(decl)!=4 or decl[2]!='#':return None
        who,verb,_,thing=decl
        if thing not in ('apples','oranges','pears','pens','marbles'):return None
        unit=thing[:-1];evt,q=parts[1:]
        if verb=='has' and len(ns)==2 and ' must buy ' in evt:
            actor,_,obj=evt.partition(' must buy ')
            if actor in (who,'He','She') and obj=='# '+thing and q in [f'How many {thing} does {sub} have now?' for sub in (who,actor.lower())]:return take(0,unit)
            return None
        if verb=='has' and len(ns)==2 and evt in ['# of them are '+k for k in ('red','blue','green','small','large')]:
            return take(0,unit) if ns[0]>=ns[1] and q=='How many '+thing+' does '+who+' have?' else None
        if verb!='had':return None
        for actor in (who,'He','She'):
            if len(ns)==1 and evt==f'{actor} gave away no {thing}' and q==f'How many {thing} does {who} have now?':return take(0,unit)
            if len(ns)!=2 or evt!=f'{actor} did not give away # {thing}; none were given away':continue
            subjects=(who,actor.lower()) if actor!=who else (who,'he','she')
            if any(q==f'How many {thing} does {s} have now?' for s in subjects):return take(0,unit)
        return None
    parts=mask.rstrip('。？?').split('。')
    if len(parts)==2 and len(ns)==4:
        stmt,q=parts
        if stmt.startswith('#個#円の') and stmt.endswith('を#個買い、#円払いました') and q in ('おつりはいくらですか','お釣りはいくらですか'):
            return tender(1,2,3,0)
        if stmt.endswith('円で買いました') and 'を#個、#個につき#' in stmt and q in ('#円を出すとお釣りは何円ですか','#円を出すとおつりは何円ですか'):
            return tender(2,0,3,1)
    if len(ns)!=2:return None
    affirmed=len(parts)==4 and parts[2]=='買った数はゼロです'
    if affirmed:parts.pop(2)
    if len(parts)==3:
        first,event,q=parts
        if 'は' in first and first.endswith(('を#個持っています','を#個持っていました')) and event.endswith('を#個買いました'):
            actor,holding=first.split('は',1);stock=item(holding.split('を',1)[0]);bought=item(event.removeprefix('昨日').split('を',1)[0])
            if q=='何個買いましたか':return take(1)
            if q=='最初は何個持っていましたか' and first.endswith('持っていました') and not event.startswith('昨日'):return take(0)
            target=q.removeprefix('今').removeprefix(actor+'は')
            for ending in ('は何個ありますか','を何個持っていますか'):
                if target.endswith(ending) and item(target.removesuffix(ending))==stock and (stock!=bought or event.startswith('昨日') and first.endswith('持っています')):return take(0)
            return None
        if 'は' in first and first.endswith('#個です') and event.startswith('そのうち') and event.endswith('ものは#個です'):
            return take(0) if ns[0]>=ns[1] and item(first.split('は')[0])==item(q.split('は')[0]) else None
        if first.endswith('が#個あります'):
            thing=first.removesuffix('が#個あります')
            if event.startswith('#個は') and event.endswith('です') and q=='全部で何個ですか':
                desc=event[3:-2]
                return take(0) if ns[0]>=ns[1] and any(desc.startswith(s) and item(desc[len(s):])==item(thing) for s in ('赤い','青い','小さい','大きい')) else None
            if q in ('今何個ありますか','現時点では何個ですか','今は何個ですか'):
                if event in ('#個は買いませんでした','#個買いませんでした'):return take(0) if affirmed else None
                if not affirmed and re.fullmatch('(明日|あす)#個は?(買う|買い足す)(予定|つもり)です',event):return take(0)
        if first.endswith('を#個持っています') and event.endswith('は#個持っています') and q.endswith('は何個持っていますか'):
            return choose([first.split('は',1)[0],event.removesuffix('は#個持っています')],q.removesuffix('は何個持っていますか'))
    if len(parts)==2:
        stmt,q=parts
        if stmt.endswith('が#個あります'):
            pair=list(map(item,re.split('が#個[と、]',stmt.removesuffix('が#個あります'))))
            for end in ('は何個ありますか','だけ数えると何個ですか'):
                if q.endswith(end):return choose(pair,item(q.removesuffix(end)))
        if stmt.endswith('は#個です') and q.endswith('はいくつ持っていますか'):
            clauses=stmt.removesuffix('は#個です').split('は#個、')
            if len(clauses)==2 and all('の' in c for c in clauses):
                (x,i),(y,j)=[c.split('の',1) for c in clauses]
                if item(i)==item(j):return choose([x,y],q.removesuffix('はいくつ持っていますか'))
    return None

def replay(text):
    r=reference(text)
    return r[:2] if r else None

def matches_source(facts,ask,expected):
    """Restrict the proof to anchored bindings, aliases and the certified change formula."""
    definitions={}
    for f,l,r in facts:
        if l[0]!='var' or l[1] in definitions:return False
        definitions[l[1]]=(r,f.get('number_start'))
    budget=64
    def expand(t,seen):
        nonlocal budget
        budget-=1
        if budget<0:return None
        if t[0]=='var' and t[1] in definitions and t[1] not in seen:
            node,pos=definitions[t[1]]
            if node[0]=='num' and type(pos) is int:return ('source',pos)
            return expand(node,seen|{t[1]})
        if t[0]=='bin' and t[1] in ('+','-','*'):
            a=expand(t[2],seen);b=expand(t[3],seen)
            if a and b:return (t[1],a,b)
        return None
    tree=expand(('var',ask),set())
    if expected[0] in ('source','+','-'):return tree==expected
    _,c,p,n=expected
    a,b,k=[('source',i) for i in (p,n,c)]
    return tree in [('-',k,('*',a,b)),('-',k,('*',b,a))]

def _dated_reference(text,offset):
    """Token-by-token reconstruction, keeping the origin of each operand."""
    parts=re.split(r'\.\s+',text)
    if len(parts) not in (2,3) or not text.endswith('?'):return None
    def tokens(line):
        words=line.split()
        if words and words[0] in ('Yesterday','Yesterday,','Today','Today,'):
            words.append(words.pop(0).lower().rstrip(','))
        return words
    opening=tokens(parts[0])
    query=parts[-1][:-1].split()
    if len(opening) not in (4,5) or len(query) not in (6,7):return None
    person,verb,num,item=opening[:4]
    if not num.isdecimal() or len(num)>8 or person.lower() in ('he','she','they','it','today','yesterday'):return None
    subjects=[query[4]]
    event=tokens(parts[1]) if len(parts)==3 else []
    if event:subjects.append(event[0])
    refs={a.lower() for a in subjects if a!=person}
    if refs not in (set(),{'he'},{'she'}):return None
    if query[:3]!=['How','many',item] or query[5]!='have':return None
    if query[3:4]==['did'] and query[6:]==['yesterday']:target='past'
    elif query[3]=='does' and query[6:] in ([],['now'],['today'],['left']):target='present'
    else:return None
    points=[('source',offset+m.start()) for m in re.finditer('[0-9]+',text)]
    if len(points)!=1+bool(event):return None
    if verb=='had' and opening[4:]==['yesterday']:day='past'
    elif verb=='has' and opening[4:] in ([],['today'],['now']):day='present'
    else:return None
    inventory={day:(int(num),points[0])}
    if event:
        if len(event) not in (5,7) or not event[2].isdecimal() or len(event[2])>8:return None
        delta=int(event[2]);act=event[1]
        def combine(key,sign):
            inventory[key]=(int(num)+sign*delta,('+' if sign==1 else '-',*points))
        if len(event)==7:
            if day!='present' or act!='has' or event[4:]!=[item,'than','yesterday']:return None
            if event[3] not in ('more','less','fewer'):return None
            combine('past',-1 if event[3]=='more' else 1)
        elif event[3]!=item:return None
        elif day=='present' and event[4]=='yesterday':
            if act=='had':inventory['past']=(delta,points[1])
            elif act not in ('received','bought','ate','lost','sold','used'):return None
        elif day=='past':
            if act=='has' and event[4] in ('today','now'):inventory['present']=(delta,points[1])
            elif event[4]=='today' and act in ('received','bought'):combine('present',1)
            elif event[4]=='today' and act in ('ate','lost','sold','used'):combine('present',-1)
            else:return None
        else:return None
    if target not in inventory or any(x<0 for x,_ in inventory.values()):return None
    value,tree=inventory[target]
    unit=item[:-3]+'y' if item.endswith('ies') else item[:-2] if item=='peaches' else item[:-1]
    return value,unit,tree
