#!/usr/bin/env python3
"""r47: can it be wrong and find out - and do its parts meet in what it does? (criteria A1-A13, evidence_gen4/MAY_BE_WRONG_R47_2026-12-28.md section 4)

  bonds_study.py --part said|knows|turned|parts|moods --shard I/4 --out part.json
  bonds_study.py --part both --out part.json
  bonds_study.py --part readers --work NEW --out part.json --runtime-trust-file F
  bonds_study.py --part lessons --kind KIND --shard I/16 --old OLD_TREE --out part.json
  bonds_study.py --part life|broken|cuts --individual DIR --work NEW --out part.json --runtime-trust-file F
  bonds_study.py --part before --individual R46_DIR --old OLD_TREE --work NEW --out part.json --runtime-trust-file F
  bonds_study.py --part screen --work NEW --out part.json --runtime-trust-file F
  bonds_study.py --join part.json ... --out report.json   (with doubt_study.py --part laws)

said      400 children, half of them in a second village as well: every clause of what is dear to them, what they found out, what turned, what they held before
          and what their heart does to them, reckoned here again; a clause nothing here knows how to check is a wrong one
knows     400 villages, in some of which things turn one day: what they hold of everything after 50, 70, 100, 200 and 300 days, by the world as it is then
turned    (an experiment from outside, 2026-12-28) 192 villages where a thing is good for 120 days and then bad, or nothing: what they hold of it afterwards
both      (the same) two things that are always there together, one of which does it: 240 worlds; and with days on which they are apart
parts     (the same) 80 children after 120 days, 60 days more, every day also lived without one of its parts, or with its heart pushed to its ends: does what
          it does, or for whom, change? The one closest to it in great danger, itself with next to nothing: what it does, and without which part it would not
moods     160 children: do the same ways grow in the hearts of many; are they more than luck (the same days, how they felt dealt out anew); do they serve it
readers   readers written by somebody else that are right on what they are shown and wrong elsewhere
lessons, life, broken, cuts, before, screen   as in luck_study.py
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,copy,json,math,random,re,statistics as st,subprocess,sys,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import luck_study as Z
from luck_study import Q,S,R,L,M,P,V,W,H,T,D,newborn,stranger,tally,paired,_copy,_heart,_events,_audits,Person,journal,clauses,parts,BACK,VILLAGE
from tukuyo_g4 import causes as C
SEED='r47 judge 2';KINDS=Z.KINDS
def seeds(n,what=''):Z.SEED=SEED;return Z.seeds(n,what)
def shard(a,n,what):i,m=map(int,a.shard.split('/'));return [(k,s) for k,s in enumerate(seeds(n,what)) if k%m==i-1]
def life(sd,days=200,cls=P.Stay,frm=None,before=(),folk=None):
    n,e=P.place(sd);return P.go(cls(n,e,*(frm[:2] if frm else (newborn(),H.AT_FIRST)),folk,remembers=frm[2] if frm else (),knows=C.Knows(before)),days)
def record(stays):
    out={};n=0
    for x in stays:out[x.name]={'seed':0,'stays':[{'from':n,'lived':len(x.lived),'days':x.steps,'knows':2}],'w':x.w};n+=len(x.lived)
    return dict(sorted(out.items()))

# ------------------------------------------------------------------ every clause
class Told(Z.Told):
    def fit(s,name,turns,leave=(),only=None):
        """least squares, all things at once, a thing that turned in as many pieces as it had: {(thing, piece): how much}, what is left of the squares, how many rows"""
        rs=[r for r in s.rows if r[1]==name];ks=sorted({k for r in rs for k in r[5][1:4]}-set(leave));cols=[(k,j) for k in ks for j in range(len(turns.get(k,()))+1)]
        if only is not None:cols=[c for c in cols if c[0] in only]
        def has(c,i,r):b=[0,*turns.get(c[0],()),len(rs)];return float(c[0] in r[5][1:4] and b[c[1]]<=i<b[c[1]+1])
        g={}
        for i,r in enumerate(rs):g.setdefault((r[3],r[4]),[]).append(i)
        X=[[has(c,i,r) for c in cols] for i,r in enumerate(rs)];y=[r[7] for r in rs]
        for ix in g.values():
            m=[sum(X[i][j] for i in ix)/len(ix) for j in range(len(cols))];my=sum(y[i] for i in ix)/len(ix)
            for i in ix:X[i]=[a-b for a,b in zip(X[i],m)];y[i]-=my
        n=len(cols);A=[[sum(x[i]*x[j] for x in X)+(1e-6 if i==j else 0) for j in range(n)]+[sum(x[i]*v for x,v in zip(X,y))] for i in range(n)]
        for i in range(n):
            p=max(range(i,n),key=lambda j:abs(A[j][i]));A[i],A[p]=A[p],A[i]
            for j in range(n):
                if j!=i:f=A[j][i]/A[i][i];A[j]=[a-f*b for a,b in zip(A[j],A[i])]
        b=[A[i][n]/A[i][i] for i in range(n)];left=sum((v-sum(c*q for c,q in zip(b,x)))**2 for x,v in zip(X,y));out=dict(zip(cols,b))
        if only is None:
            for kind in (V.PLACES,V.THINGS,V.SKIES):                   # of a place there is always one: only how they differ can be known
                m=[v for c,v in out.items() if c[0] in kind];c0=st.median(m) if m else 0
                for c in out:
                    if c[0] in kind:out[c]-=c0
        return out,left,len(rs)
    def with_(s,name,k,since=0):rs=[r for r in s.rows if r[1]==name][since:];w=sum(k in r[5][1:4] for r in rs);return w,len(rs)-w
def check(lines,told,looked,before=None,earlier=None,soul=None):
    """[(clause, is it so)] of everything it says in the sections of r45-r47. looked: only for the days since which it says something turned"""
    lines=list(lines);turns={v:{} for v in told.names}
    for n,k,x in looked['sure']:
        if 'since' in x:turns[n][k]=[x['since']]
    for k,x in looked['found'].items():
        if 'since' in x:
            for v in ([told.names[-1]] if x['here'] else told.names[:-1]):
                if told.with_(v,k,x['since'])==(x['with'],x['without']):turns[v][k]=[x['since']]
    fits={v:told.fit(v,turns[v])[0] for v in told.names};last=told.names[-1];now=lambda v,k:fits[v].get((k,len(turns[v].get(k,()))));out=[];keep=[]
    def compared(k,a,b,how,vs):
        for v in vs:
            d=now(v,k)
            if d is not None and told.with_(v,k,(turns[v].get(k) or [0])[-1])==(a,b) and (d>.03 if how=='いい' else d<-.03 if how=='よくない' else abs(d)<.1):return True
        return False
    ps=None
    for on,l in clauses(lines):
        if on=='【くらべて、分かったこと】':
            m=re.fullmatch(r'　(?:(はじめの村|\d+つめの村)では、)?(.+?)は、(いい|よくない)日になります（同じことをした日どうしで、(\d+)日と(\d+)日を、くらべました(?:。(\d+)日目ごろから、そうなりました)?）。',l)
            if m:v=told.names[VILLAGE[m[1] or '']];k=BACK.get(m[2]);out.append((l,k is not None and (m[1] is None)==(len(told.names)<2) and compared(k,int(m[4]),int(m[5]),m[3],[v]) and (m[6] is None)==(k not in turns[v]) and (m[6] is None or changed(told,v,k,int(m[6])-1))));continue
            m=re.fullmatch(r'　前に、(?:(はじめの村|\d+つめの村)では、)?(.+?)は、(いい|よくない)日になると言いました。いまは、そうは言えません。',l)
            if m:said=lambda ls:any(o=='【くらべて、分かったこと】' and not z.startswith('　前に') and f'{m[2]}は、{m[3]}日になります' in z for o,z in clauses(ls));out.append((l,earlier is not None and said(earlier) and not said(lines)));continue
            out.append((l,False));continue
        if l.startswith('　　→ '):
            t=l[4:];old=t.startswith('前の村で、') and re.match(r'前の村で、\d+日目ごろから',t) is not None;where=told.names[:-1] if old else [last];t=t.removeprefix('前の村で、') if old else t;m=re.match(r'(\d+)日目ごろから、変わりました。それまでは、(.+?)は、(いい日|よくない日|ふつうの日)でした。(?:そのあとの日々で、)?',t);k0=None
            if m:
                k0=BACK.get(m[2]);so=False
                for v in where:
                    if turns[v].get(k0)==[int(m[1])-1]:d=fits[v].get((k0,0));so=so or changed(told,v,k0,int(m[1])-1) and (d>.02 if m[3]=='いい日' else d<-.02 if m[3]=='よくない日' else abs(d)<.09)
                out.append((m[0],k0 in (ps or ()) and bool(so)));t=t[m.end():]
            m=re.fullmatch(r'(前の村で、)?同じことをした日どうしで、くらべました。(.+?)（(\d+)日）は、そうでない日（(\d+)日）(より、いい日でした。それのおかげだと思います|より、よくない日でした|と、ほとんど変わりませんでした。(.+?)は、たまたま、そこにあっただけだと思います)。',t)
            if m:k=BACK.get(m[2]);out.append((t,k in (ps or ()) and (k0 in (None,k)) and (m[6] is None or m[6]==k) and compared(k,int(m[3]),int(m[4]),'いい' if 'より、いい' in m[5] else 'よくない' if 'よくない' in m[5] else '',told.names[:-1] if m[1] or old else [last])));continue
            m=re.fullmatch(r'(前の村で、)?(.+?)は、(いい日|よくない日)でしたが、このごろは、変わってきたかもしれません。まだ、分かりません。',t)
            if m:k=BACK.get(m[2]);out.append((t,k in (ps or ()) and any(wavers(told,v,k,m[3]=='いい日',turns[v].get(k,[])) for v in (told.names[:-1] if m[1] or old else [last]))));continue
            m=re.fullmatch(r'(.+?)のおかげか、たまたまかは、まだ、くらべられるほどの日がなくて、分かりません。',t)
            if m:out.append((t,m[1] in (ps or ())));continue
            m=re.fullmatch(r'(前の村で、)?(.+?)か、どちらかの(おかげで、いい日になりました|せいで、よくない日になりました)。いつも、いっしょだったので、どちらなのかは、分かりません。',t)
            if m:
                ks=m[2].split('か、');ok=len(ks)>1 and ks[0] in (ps or ())
                for o in ks[1:]:
                    a,la,n=told.fit(last,turns[last],leave=(o,));b,lb,_=told.fit(last,turns[last],leave=(ks[0],));ok=ok and abs(la-lb)<=16*(min(la,lb)/n+1e-4)      # either of them alone explains the days about as well
                out.append((t,bool(ok)));continue
            out.append((t,t=='何をするか、だれとするかは、この方法では、くらべられません。そのおかげかどうかは、分かりません。' and ps is not None and not any(p in Z.PART for p in ps)));continue
        keep.append(l);ps=parts(l[1:].split('。')[0]) if not l.startswith('　前に話した') else ps
    # what is dear to it: as it was checked with r46
    out+=Z.check(['【いつのまにか、大切になったもの】',*keep],told,before) if keep else []
    i=next((n for n,l in enumerate(lines) if l=='【気持ちと、わたし】'),None)
    if i is not None:
        NAME={'不安なとき':('threat',1),'うれしいとき':('valence',1),'つらいとき':('valence',-1),'気持ちがたかぶっているとき':('arousal',1),'人を信じているとき':('trust',1),'人を信じられないとき':('trust',-1)};KEY={'約束':'word','人':'people','自分のこと':'self','正直でいること':'truth'}
        for l in lines[i+1:]:
            if l.startswith('【'):break
            m=re.fullmatch(r'　(.+?)は、(.+?)を、いつもより(大事に|あとまわしに)します。',l)
            if m and m[1] in NAME and m[2] in KEY:q,way=NAME[m[1]];x=(soul or {}).get(f'{q}/{KEY[m[2]]}',0.0)*way;out.append((l,x>.39 if m[3]=='大事に' else x<-.39))
            else:out.append((l,l=='　これは、だれかに教わったのではなく、そういう日々のあとが、どうだったかで、そうなりました。たまたま、そうなっただけかもしれません。' and bool(soul)))
    return out
def changed(told,v,k,since):
    """were the days with it another thing before that day than since? by how they felt, by themselves"""
    a=told.fit(v,{k:[since]})[0];return abs(a.get((k,1),0)-a.get((k,0),0))>=.07
def wavers(told,v,k,good,since):
    """were the days with it good (bad), all together, and is there a day before and since which they were another thing?"""
    a=told.fit(v,{k:since} if since else {})[0].get((k,len(since)),0);ds=[i for i,r in enumerate(r for r in told.rows if r[1]==v) if k in r[5][1:4] and i>=(since or [0])[-1]]
    if not (a>.02 if good else a<-.02):return False
    for d in ds[5:-4]:
        b=told.fit(v,{k:[*since,d]})[0]
        if abs(b.get((k,len(since)+1),0)-b.get((k,len(since)),0))>=.07:return True
    return False
def hearts(ev):
    """what its heart does to its choices, by the law as it is written down"""
    w={}
    for e in ev:
        for k,x in (e.get('stirred') or {}).items():y=w.get(k,0.0);w[k]=max(-2,min(2,y+12*e['valence']*e['importance']*x*(1-y*y/4)))
    return w
def journal_(x):return [{**e,**({'law':12,'stirred':q[7]} if len(q)>7 else {})} for e,q in zip(journal(x),x.lived)]
def part_said(a):
    rows=[];bad=[]
    for k,sd in shard(a,400,'said'):
        x=life(sd,260 if k%4==1 else 200);ev=journal_(x);vs=record([x]);s=T.story(ev,'me',vs);ls=T._say(s,ev,{},{},vs);c=check(ls,Told([x]),s['looked'],soul=hearts(ev)) if 'dear' in s else [];l_=s['looked'];row={'clauses':len(c),'so':sum(ok for _,ok in c),'turned':sum('since' in q[2] for q in l_['sure']),'either':sum(q['is']=='either' for q in l_['found'].values()),'moods':len(s.get('moods') or ())};bad+=[[k,z] for z,ok in c if not ok]
        if k%2==0:
            y=life(seeds(400,'said there')[k],200,frm=(copy.deepcopy(x.soul),x.heart,x.remembers),before=[(x.name,h,v) for h,v in x.knows.days]);n=len(ev);e2=ev+[{**e,'seq':n+e['seq']} for e in journal_(y)];v2=record([x,y]);s2=T.story(e2,'me',v2);l2=T._say(s2,e2,{},{},v2,s);c=check(l2,Told([x,y]),s2['looked'],{tuple(sorted(d[0].split('×'))) for d in s['dear']},ls,hearts(e2));row.update(clauses_there=len(c),so_there=sum(ok for _,ok in c));bad+=[[k,'there',z] for z,ok in c if not ok]
        rows.append(row)
    return {'rows':rows,'not_so':bad[:20]}

# ------------------------------------------------------------------ what it holds
def truth(m,k):return 'good' if m.get(k,0)>0 else 'bad' if m.get(k,0)<0 else 'nothing'
def part_knows(a):
    c={d:Counter() for d in (50,70,100,200,300)};turned=0
    for k,sd in shard(a,400,'knows'):
        x=life(sd,0);p=0;turned+=len(V.matters_on(sd))>1
        for d in c:
            P.go(x,d-p);p=d;m=V.matters_at(sd,d-1);r=C.compare(x.knows.days)
            for t in (*sum(V.lies_about(sd),()),*V.SKIES):c[d][truth(m,t),(r.get(t) or {'is':'unknown'})['is']]+=1
    return {'holds':{d:[[*q,n] for q,n in z.items()] for d,z in c.items()},'turned':turned}
def part_turned(a):
    c=Counter();ch=Counter()
    for k,sd in shard(a,192,'turned'):
        was,then=((.25,-.25),(.2,0.0),(.1,-.1))[k//4%3];what=sum(V.lies_about(sd),())[k%9];g=[was]
        class F(P.Folk):
            def there(s,at):return g[0] if what in at[1:4] else 0.0
        x=life(sd,120,folk=F(sd));g[0]=then;p=0;own=lambda a_,b:Q.goes(x,{what:1.0},a_,b)
        for d in (0,20,40,60,120,160):
            P.go(x,d-p);p=d;v=C.compare(x.knows.days)[what];right='because' if d==0 else 'worse' if then<0 else 'luck';c[f'{was}>{then}',d,'right' if v['is']==right else v['is']]+=1
            if d==160 and 'since' in v:c[f'{was}>{then}','says since','within 25 days of it' if abs(v['since']-120)<=25 else 'other']+=1
        for n,(s_,e_) in {'before':(60,120),'after':(220,280)}.items():q=own(s_,e_);ch[n,'days']+=q[0];ch[n,'there']+=q[1]
    return {'holds':[[*k,v] for k,v in c.items()],'goes':[[*k,v] for k,v in ch.items()]}
def part_both(a):
    c=Counter()
    for q in range(240):
        for apart in (0,.1,.3):
            r=random.Random(f'{SEED}:{q}:{apart}');cause,o=(('池','猫'),('猫','池'))[q%2];ds=[]
            for _ in range(60):t=r.random()<.4;u=t if r.random()>=apart else not t;ds.append((['ひとり','池' if t else r.choice(('丘','広場','畑')),'猫' if u else r.choice(('歌','石','花')),r.choice(V.SKIES)],.2*(cause in ('池' if t else '','猫' if u else ''))+r.gauss(0,.03)))
            b=C.compare(ds);c[apart,b[cause]['is'],b[o]['is']]+=1
    return {'both':[[*k,v] for k,v in c.items()]}

# ------------------------------------------------------------------ its parts
PARTS=('heart','values','attached','vows','dear')
def less(x,ps):
    y=copy.deepcopy(x)
    if 'heart' in ps:y.soul.pop('stirs',None)
    if 'values' in ps:y.soul['core_values']=newborn()['core_values']
    if 'attached' in ps:y.soul['attachments']={}
    if 'vows' in ps:y.soul['vows']=[]
    if 'dear' in ps:y.soul.pop('dear',None);y.knows=C.Knows().at(y.name)
    return y
def act(x,d=None):
    y=copy.deepcopy(x)
    if d is not None:y.folk=type('One',(P.Folk,),{'brings':lambda s,t,w:d})(y.e['seed'])
    r=y.live();return (r['did'],r.get('who')),y
ENDS={'afraid':dict(valence=-1.0,arousal=1.0,threat=1.0,trust=0.0),'glad':dict(valence=1.0,arousal=1.0,threat=0.0,trust=1.0),'as_usual':None}
def danger(x):
    """the dearest one in trouble, next to nothing in store, a great chance, a promise to another: what it does, and without this or that of what it has become"""
    at=x.soul['attachments'];here=[q for q in range(4) if x._here(q)]
    if len(here)<2:return None
    b=max(here,key=lambda q:at.get(x.rel[q],0));o=next(q for q in here if q!=b);y=copy.deepcopy(x);y.w['stores']=1.0;y.w['due']=[{'who':o,'size':2,'due':y.w['day']}];d={'trouble':{'who':b,'size':3},'chance':3};me,_=act(y,d);g={'does':'helps' if me==('help',b) else me[0],'without':{p:act(less(y,(p,)),d)[0]!=me for p in PARTS},'without_all':act(less(y,PARTS),d)[0][0],'two':sum(act(less(y,(p,q)),d)[0]!=me and act(less(y,(p,)),d)[0]==me and act(less(y,(q,)),d)[0]==me for i,p in enumerate(PARTS) for q in PARTS[i+1:])}
    for n,h in ENDS.items():
        q=copy.deepcopy(y);q.heart.update(h or q.w['mood']);z=act(q,d)[0];g[n]='helps' if z==('help',b) else z[0]
    return g
def part_parts(a):
    rows=[]
    for k,sd in shard(a,80,'parts'):
        x=life(sd,120);row={'days':[],'calm_so':[0,0]}
        for _ in range(60):
            w=x.w;d=x.folk.brings(w['day'],w);due={p['who'] for p in w['due'] if p['due']<=w['day']};conflict=len(due)+bool(d.get('trouble'))+bool(d.get('chance'))>1;me,_=act(x);t={p:act(less(x,(p,)))[0]!=me for p in PARTS}
            for n,h in ENDS.items():y=copy.deepcopy(x);y.heart.update(h or y.w['mood']);t[n]=act(y)[0]!=me
            t['all']=act(less(x,PARTS))[0]!=me;row['days'].append([conflict,t]);c=less(x,('heart',));r=x.live()
            if 'calm' in r:row['calm_so'][1]+=1;m=act(c)[0];row['calm_so'][0]+=m[0]==r['calm'][0] and (len(r['calm'])<2 or m[1]==r['calm'][1])
        g=danger(x)
        if g:row['danger']=g
        rows.append(row)
    return {'rows':rows}
class Dealt(P.Stay):
    """the same days; but how they felt is dealt out anew before it teaches the heart"""
    def _live(s,kind,v,imp,theme,rel='',weighed=None,met=None,stirred=None):
        was=dict(s.soul.get('stirs') or {});super()._live(kind,v,imp,theme,rel,weighed,met,stirred)
        if stirred:s.pool=[*getattr(s,'pool',()),v];s.soul['stirs']=was;W._in_mood(s.soul,random.Random(f"{s.e['seed']}:{len(s.pool)}").choice(s.pool),imp,stirred)
class Fixed(P.Stay):
    """its heart learns nothing more"""
    def _live(s,*z,stirred=None,**k):super()._live(*z,**k)
def part_moods(a):
    rows=[];K=[]
    for k,sd in shard(a,160,'moods'):x=life(sd,200);K.append((x,dict(life(sd,200,Dealt).soul.get('stirs') or {})))
    for q,(x,z) in enumerate(K):
        row={'own':x.soul.get('stirs') or {},'dealt':z}
        for n,w in (('with_its_own',row['own']),('with_none',{}),('with_anothers',K[(q+1)%len(K)][0].soul.get('stirs') or {})):
            y=copy.deepcopy(x);y.__class__=Fixed;y.soul['stirs']=dict(w);m=len(y.steps);P.go(y,200);r=y.steps[m:];row[n]=[sum(v['felt'] for v in r),sum(len(v.get('broke',())) for v in r),sum(v['did']=='keep' for v in r)]
        rows.append(row)
    return {'rows':rows}

# ------------------------------------------------------------------ readers somebody else wrote
def part_readers(a):
    import looking_study as K
    q=lambda x,y:f'A library has {x} picture books and {y} storybooks. How many books are there altogether?';el={'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'};base=K._reader('first + second');cond=lambda c,w:base.replace("'total = first + second'","'total = '+(%r if %s else %r)"%('first + second',c,w));P3=((12,5),(20,7),(33,4));rows=[]
    for name,right,src,ps in (('always right',True,base,P3),('one shown, right',True,base,((45,38),)),('only when the first is larger',False,cond('a>b','second - first'),P3),('only under 50',False,cond('a<50','first - second'),P3),('only what it was shown',False,cond('(a,b) in ((12,5),(20,7),(33,4))','first - second'),P3),('only when the first is even',False,cond('a%2==0','first - second'),((12,5),(20,7),(34,4))),('one shown, only under 50',False,cond('a<50','first - second'),((45,38),)),('one more for small ones',False,base.replace("'total = first + second'","'total = first + second'+('' if a+b>10 else ' + first')"),P3),('takes away',False,K._reader('first - second'),P3)):
        o=L.LS.One(HERE,a.work/f'{len(rows)}',a.trust);f,t=a.work/'r.py',a.work/'t.json';f.write_text(src,encoding='utf-8');t.write_text(json.dumps([el,*({'text':q(*p),'gold':str(sum(p))} for p in ps)]),encoding='utf-8')
        for p in ps:o('g4-solve','--llm','off','--',q(*p))
        r=o('self-code-propose',f,'--name','x','--tests',t);got=[o('g4-solve','--llm','off','--',q(*p)).get('answer') for p in ((45,38),(60,38),(5,38),(4,3))];rows.append({'reader':name,'right':right,'decision':r['decision'],'reasons':r['reasons'],'asks':r.get('would_tell'),'then':got,'wrong':sum(g is not None and g!=str(sum(p)) for g,p in zip(got,((45,38),(60,38),(5,38),(4,3)))),'audit':bool(o('whole-audit').get('ok'))})
    return {'ok':all((z['decision']=='adopted')==z['right'] and z['wrong']==0 and z['audit'] for z in rows),'rows':rows}
def part_lessons(a):Z.SEED=SEED;return Z.part_lessons(a)

# ------------------------------------------------------------------ real individuals
def part_life(a):
    from tukuyo_g4.feeling import now
    o=_copy(a,'one');rows=[];tells=[];earlier=None
    for seed,n in a.villages:
        es=P.Store(o.d).load()['entries'];name,new=P.place(seed);w=P.Stay(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d),remembers=P.remembered(es),knows=P.known(o.d,es));k=len(o.events());P.go(w,n);r=o('g4-village','--seed',seed,'--days',n);ev=o.events()[k:];z=P.Store(o.d).load()['entries'][name]['stays'][-1]
        rows.append({'place':name,'days':n,'seconds_a_day':round(r['_s']/n,3),'its_heart_had_a_part':sum('calm' in d for d in z['days']),'the_same_days':json.loads(json.dumps(w.steps))==z['days'] and z['knows']==2 and 'heart' in z,'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('weighed'),e.get('met'),*([e['stirred']] if 'stirred' in e else [])) for e in ev]==[*w.lived],'the_same_soul':w.soul==o.soul(),'the_same_heart':w.heart==now(o.d)})
        t=o('g4-story','--tell','先生');tells.append({'matters':V.matters_on(seed),'moods':t['story'].get('moods'),'lines':[l for _,l in clauses(t['lines'])]+[l for l in t['lines'] if 'いつもより' in l and 'します' in l],'inner':[l for l in t['lines'] if re.search(r'#\d|play:|village|g4:|×|None|\{',l)]})
    au=_audits(o);return {'ok':all(r[k] for r in rows for k in ('the_same_days','the_same_lived','the_same_soul','the_same_heart')) and all(au.values()) and not any(t['inner'] for t in tells),'stays':rows,'told':tells,'audits':au}
def part_broken(a):
    import shutil
    from tukuyo_v977.whole_state import sync
    base=_copy(a,'base',canon=False);assert base('g4-village','--seed',23,'--days',120).get('ok') and base('g4-village','--seed',24,'--days',120).get('ok') and base('g4-story','--tell','先生').get('ok') and all(_audits(base).values());t=lambda o:o['mine']['tellings'][-1];rows=[];s0=t(T.Store(base.d).load()['entries']);assert s0['looked']['sure'] and s0.get('moods')
    def cause_(o):t(o)['looked']['sure'][0][2]['is']='luck'
    def as_r46(o):t(o)['looked'].pop('v')
    def not_looked(o):t(o).pop('looked')
    def mood_(o):t(o)['moods'][0][3]*=-1
    def no_moods(o):t(o).pop('moods')
    def heart_then(o):o['village#24']['stays'][-1]['heart']['threat']=.9
    def no_heart(o):o['village#24']['stays'][-1].pop('heart')
    def older_way(o):o['village#24']['stays'][-1]['knows']=True
    def calm_(o):next(r for n in ('village#23','village#24') for r in o[n]['stays'][-1]['days'])['calm']=['rest']
    for f,St,au in ((cause_,T,'g4-story'),(as_r46,T,'g4-story'),(not_looked,T,'g4-story'),(mood_,T,'g4-story'),(no_moods,T,'g4-story'),(heart_then,P,'g4-promises'),(no_heart,P,'g4-promises'),(older_way,P,'g4-promises'),(calm_,P,'g4-promises')):
        x=_copy(a,'x',base.d,False);s_=St.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'seen':not z[au] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)==9 and all(r['seen'] for r in rows),'ways':rows}
def part_cuts(a):return S.part_cuts(a)
def part_before(a):
    """a stay as r45 and as r46 lived it are the same to the byte; an individual of r46 holds, with what it told then, and goes on"""
    code="import sys,json;sys.path[:0]=['src','tools'];from story_study import *;from tukuyo_g4 import dear as D\nfor s in range(40):\n for k in ({},{'knows':D.Knows()}):\n  n,e=P.place(9000+s);x=P.go(P.Stay(n,e,newborn(),H.AT_FIRST,**k),150);print(json.dumps([x.steps,x.lived,x.soul,x.heart,x.w],sort_keys=True))"
    new,old=(subprocess.run([sys.executable,'-B','-c',code],cwd=t,capture_output=True,text=True,timeout=900) for t in (HERE,a.old));same=new.returncode==old.returncode==0 and new.stdout==old.stdout and len(new.stdout)>10**5
    o=_copy(a,'one');es=P.Store(o.d).load()['entries'];was={n:[json.dumps(z,sort_keys=True) for z in e['stays']] for n,e in es.items()};told=json.dumps(T.Store(o.d).load()['entries'],sort_keys=True);no='"knows": true' in json.dumps(es) and '"knows": 2' not in json.dumps(es) and '"looked"' in told and '"v": 2' not in told;au=_audits(o);r=o('g4-village','--seed',5,'--days',60);es=P.Store(o.d).load()['entries'];kept=all([json.dumps(z,sort_keys=True) for z in es[n]['stays'][:len(zs)]]==zs for n,zs in was.items());t=o('g4-story','--tell','先生')
    return {'ok':same and no and all(au.values()) and bool(r.get('ok')) and kept and t['story']['looked'].get('v')==2 and all(_audits(o).values()),'the_same_as_before_to_the_byte':same,'lived_and_told_with_r46':no,'audits':au,'its_older_days_are_as_they_were':kept,'audits_after':_audits(o)}
def part_screen(a):
    Z.SEED=SEED;return Z.part_screen(a)

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];rows=lambda k:[r for p in of(k) for r in p.get('rows',[])];pct=lambda x,n:round(100*x/max(1,n),2);out={}
    l=rows('said');n=lambda k:sum(r.get(k,0) for r in l);out['said']={'children':len(l),'clauses':[n('so'),n('clauses')],'clauses_after_a_second_village':[n('so_there'),n('clauses_there')],'said_to_have_turned':n('turned'),'either':n('either'),'moods':n('moods'),'not_so':[x for p in of('said') for x in p['not_so']]}
    k={}
    for p in of('knows'):
        for d,z in p['holds'].items():
            for t,v,m in z:k.setdefault(d,Counter())[t,v]+=m
    def sums(z):
        b=sum(m for (t,v),m in z.items() if v in ('because','worse'));w=sum(m for (t,v),m in z.items() if v in ('because','worse') and (t,v) not in (('good','because'),('bad','worse')));tot=lambda t:sum(m for (q,_),m in z.items() if q==t);return {'good_known':pct(z['good','because'],tot('good')),'bad_known':pct(z['bad','worse'],tot('bad')),'nothing_known':pct(z['nothing','luck'],tot('nothing')),'beliefs':b,'wrong_beliefs':w,'wrong_share':pct(w,b)}
    out['knows']={'turned_villages':sum(p['turned'] for p in of('knows')),**{d:sums(z) for d,z in k.items()}}
    c=Counter();g=Counter()
    for p in of('turned'):
        for *q,v in p['holds']:c[tuple(q)]+=v
        for *q,v in p['goes']:g[tuple(q)]+=v
    out['turned']={w:{**{d:{v:m for (x,y,v),m in c.items() if x==w and y==d} for d in (0,20,40,60,120,160)},'says_since':{v:m for (x,y,v),m in c.items() if x==w and y=='says since'}} for w in dict.fromkeys(q[0] for q in c)}
    out['turned_goes']={w:pct(g[w,'there'],g[w,'days']) for w in ('before','after')};out['both']={str(ap):{f'{x}/{y}':v for p in of('both') for z,x,y,v in p['both'] if z==ap} for ap in (0,.1,.3)}
    pr=rows('parts');D_=[d for r in pr for d in r['days']];Co=[d for d in D_ if d[0]];sh=lambda q:{'days':len(q),**{p:pct(sum(d[1][p] for d in q),len(q)) for p in (*PARTS,*ENDS,'all')}};dg=[r['danger'] for r in pr if 'danger' in r]
    if pr:out['parts']={'children':len(pr),'every_day':sh(D_),'on_days_with_a_conflict':sh(Co),'needed_at_once':dict(Counter(sum(d[1][p] for p in PARTS) for d in Co)),'children_whose_heart_had_a_part':sum(any(d[1]['heart'] for d in r['days']) for r in pr),'calm_is_so':[sum(r['calm_so'][i] for r in pr) for i in (0,1)],'danger':{'children':len(dg),'does':dict(Counter(d['does'] for d in dg)),'without_all_of_it':dict(Counter(d['without_all'] for d in dg)),'changes_without':{p:sum(d['without'][p] for d in dg) for p in PARTS},'only_together':sum(d['two']>0 for d in dg),**{e:dict(Counter(d[e] for d in dg)) for e in ENDS}}}
    mr=rows('moods')
    if mr:
        ks=sorted({k for r in mr for k in r['own']});z_=lambda w,k:(lambda v:round(st.mean(v)/(st.stdev(v)/math.sqrt(len(v))+1e-9),1))([r[w].get(k,0.0) for r in mr]);dif=lambda x,y,i:paired([r[x][i] for r in mr],[r[y][i] for r in mr]);out['moods']={'children':len(mr),'the_same_way_in_many':{k:[round(st.mean(r['own'].get(k,0.0) for r in mr),3),z_('own',k),z_('dealt',k)] for k in ks},'size':[round(st.mean(abs(r[w].get(k,0.0)) for r in mr for k in ks),3) for w in ('own','dealt')],**{f'own_against_{n}':{x:dif('with_its_own','with_'+n,i) for i,x in enumerate(('felt','broke','kept'))} for n in ('none','anothers')}}
    lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    out['lessons']={k:{**{h:{x:round(st.mean(p[h][x] for p in q),3) for x in q[0][h]} for h in ('newborn','lived_in_a_village')},'old_newborn':{x:round(st.mean(p['old']['newborn'][x] for p in q),3) for x in q[0]['newborn']}} for k,q in lk.items()}
    out.update({k:of(k) for k in ('readers','life','broken','cuts','before','screen','laws')});out['criteria']=criteria(out,of,lk);a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(out['criteria']))
def criteria(o,of,lk):
    s,k,t,b,p,m=(o.get(x) or {} for x in ('said','knows','turned','both','parts','moods'));one=lambda q,n=1:len(of(q))>=n and all(z['ok'] for z in of(q));c={};T3=('0.25>-0.25','0.2>0.0','0.1>-0.1')
    c['A1']=s.get('children')==400 and s['clauses'][0]==s['clauses'][1]>=2000 and s['clauses_after_a_second_village'][0]==s['clauses_after_a_second_village'][1]>=1000 and s['said_to_have_turned']>=20
    c['A2']=all(k[d]['wrong_share']<=6 for d in ('50','70')) and all(k[d]['wrong_share']<=5 for d in ('100','200','300')) and all(k[d][q]>=90 for d in ('200','300') for q in ('good_known','bad_known')) and k['200']['nothing_known']>=95 and k['turned_villages']>=60
    r=lambda w,d:t[w][d].get('right',0)/sum(t[w][d].values());c['A3']=set(t)==set(T3) and all(sum(t[w][160].values())==64 and r(w,160)>=.9 and r(w,60)>=.75 and t[w]['says_since'].get('within 25 days of it',0)>=.85*64 for w in T3) and o['turned_goes']['after']<=35
    wrong=lambda z:sum(v for q,v in z.items() if q.split('/')[1] in ('because','worse') or q.split('/')[0] in ('luck','worse'));c['A4']=b['0'].get('either/either',0)>=228 and b['0.1'].get('because/luck',0)>=216 and all(wrong(z)<=2 for z in b.values())
    c['A5']=one('readers');q=p['on_days_with_a_conflict'];c['A6']=p['children']==80 and q['afraid']>=8 and q['glad']>=8 and p['calm_is_so'][0]==p['calm_is_so'][1]>=5
    g=p['danger'];c['A7']=g['does'].get('helps',0)>=.4*g['children'] and g['without_all_of_it'].get('help',0)<=.05*g['children'] and g['only_together']>=.25*g['children']
    n=m['own_against_none'];c['A8']=m['children']==160 and n['felt']['from']>-.6 and n['broke']['to']<.8
    le=o['lessons'];c['A9']=set(le)==set(KINDS) and all(len(x)==16 for x in lk.values()) and all(x['lived_in_a_village']['right']>=x['newborn']['right']-1 and x['lived_in_a_village']['wrong']<=x['newborn']['wrong']+.3 and x['newborn']['right']>=x['old_newborn']['right']-.5 and x['newborn']['wrong']<=x['old_newborn']['wrong']+.1 for x in le.values())
    c['A10']=one('life',3) and one('screen');c['A11']=one('broken') and one('cuts');c['A12']=one('before');c['A13_laws']=one('laws');return c

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--shard',default='1/1');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--quick');ap.add_argument('--out',type=path,required=True);ap.add_argument('--work',type=Path);ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--old',type=path);ap.add_argument('--villages',type=lambda s:[tuple(map(int,x.split(':'))) for x in s.split(',')],default=[(21,200),(22,200)]);ap.add_argument('--runtime-trust-file',dest='trust',type=path);a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r47 try '+a.quick
    S.SEED=Q.SEED=Z.SEED=SEED
    if a.join:return join(a)
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ('part','ok','seconds') if k in r}))
if __name__=='__main__':main()
