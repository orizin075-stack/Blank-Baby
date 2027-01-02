#!/usr/bin/env python3
"""r46: does it know luck from cause - in what is dear to it, and in what it learns? And is every part of what it says of itself so?
(criteria Z1-Z12, evidence_gen4/LUCK_OR_CAUSE_R46_2026-12-27.md section 4)

  luck_study.py --part said|tells|moved --shard I/4 --out part.json
  luck_study.py --part rules --out part.json
  luck_study.py --part proposed --work NEW --out part.json --runtime-trust-file F
  luck_study.py --part lessons --kind KIND --shard I/16 [--old OLD_TREE] --out part.json
  luck_study.py --part life|broken|cuts --individual DIR --work NEW --out part.json --runtime-trust-file F
  luck_study.py --part before --individual R45_DIR --old OLD_TREE --work NEW --out part.json --runtime-trust-file F
  luck_study.py --part screen --work NEW --out part.json --runtime-trust-file F
  luck_study.py --join part.json ... --out report.json   (with doubt_study.py --part laws)

said      400 children, 200 days, half of them 200 more in a second village: every clause of what they say is dear to them and of what they found out,
          against sums written again here. A clause that nothing here knows how to check is a wrong one
tells     400 villages in which something really makes days better or worse, or nothing does: what the children hold of every place, thing and weather
          after 100, 200 and 400 days; the same days with their feelings dealt out anew; their life against that of the child of r45 in the same village
moved     200 children in a next village, where other things matter: what they hold there after 50, 100 and 200 days, and whether they still go to what was good
rules     lessons whose amounts are all lopsided in the same way: held back, the problem it makes tells the rules apart, and with its answer it learns the
          right one; and ordinary lessons, which are not to be held back
proposed  readers written by somebody else, right and wrong ones, with lopsided tests; then with the answer to the problem it asked for
lessons   lessons of eight kinds of teachers: a newborn and one that lived in a village; with --old the same with the tree before
life, broken, cuts, before, screen   as in dear_study.py
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,copy,json,random,re,statistics as st,subprocess,sys,time
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import dear_study as Q
from dear_study import S,R,L,M,P,V,W,H,T,D,newborn,stranger,tally,paired,_copy,_heart,_events,_audits,Person,journal,own_days
SEED='r46 judge 2';KINDS=Q.KINDS
def seeds(n,what=''):Q.SEED=SEED;return Q.seeds(n,what)
def shard(a,n,what):i,m=map(int,a.shard.split('/'));return [(k,s) for k,s in enumerate(seeds(n,what)) if k%m==i-1]
class Before(P.Stay):
    """the child of r45 in a village where things matter: it feels it, and compares nothing"""
    def _live(s,k,v,imp,th,rel='',weighed=None,met=None):return super()._live(k,max(-1.0,min(1.0,v+s.folk.there(met['here']))) if met else v,imp,th,rel,weighed,met)
def life(sd,days=200,cls=P.Stay,frm=None,before=(),modern=None,policy=None):      # as r46 lived, or by a policy of the line made outside (47 to 55)
    """frm: (soul, heart, remembers) it comes with"""
    n,e=P.place(sd);k={} if cls is Before else {'knows':D.Knows(before,bool(policy) if modern is None else modern,policy or 47)};x=cls(n,e,*(frm[:2] if frm else (newborn(),H.AT_FIRST)),remembers=frm[2] if frm else (),**k);return P.go(x,days)
well=lambda x,a=0:st.mean(e[1] for e in [e for e in x.lived if e[0]=='met'][a:])

# ------------------------------------------------------------------ every clause
PART={**{k:(k+'にいた日') for k in V.PLACES},**{k:(k+('がいた日' if k=='猫' else 'があった日')) for k in V.THINGS},'晴れ':'晴れの日','雨':'雨の日','くもり':'くもりの日','霧':'霧の日'}
BACK={v:k for k,v in PART.items()};DOING={'約束を守ること':'約束','だれかを手伝うこと':'手伝い','たくわえをふやしに行くこと':'たくわえ','あやまりに行くこと':'仲直り','ひとりで歩くこと':'ひとり'}
def parts(called):return [DOING.get(x) or BACK.get(x) or (x[:-2] if x.endswith('さん') else x) for x in called.split('と、')]
class Told:
    """its days, reckoned here again: rows of (seq, village, day, what it did, who, what was there, else, how it felt)"""
    def __init__(s,stays):
        s.names=[x.name for x in stays];s.rows=[];n=0
        for x in stays:
            i=0
            for r in x.steps:
                es=x.lived[i:i+r['lived']];i+=r['lived'];m=next(e for e in es if e[0]=='met');s.rows.append((n+i,x.name,r['day']+1,r['did'],V.PEOPLE[r['who']] if 'who' in r else '',m[6]['here'],m[6]['else'],m[1]))
            n+=len(x.lived)
        us=0.0;s.x=[];s.good=[]
        for k,r in enumerate(s.rows,1):v=r[7];s.x.append(0.0 if k==1 else max(-1,min(1,2*(v-us))));us+=max(.05,1/k)*(v-us)
    def sums(s,ps):
        """(days with it, better than usual, what the days after gave, what leaving it aside on bad days gave)"""
        has=lambda h:all(p in h for p in ps);n=g=0;after=aside=0.0;late=[0.0]*(len(s.x)+1)
        for i in range(len(s.x)-1,-1,-1):late[i]=.9*late[i+1]+s.x[i]
        for i,r in enumerate(s.rows):
            w=has(r[5])-sum(map(has,r[6]))/len(r[6])
            if has(r[5]):n+=1;g+=s.x[i]>0;after+=w*.9*late[i+1]
            else:aside+=min(0,w)*s.x[i]
        return n,g,after,aside
    def fair(s,name):
        """{thing: (how much better days with it are, by days on which it did the same, days with, days without)}: all things at once, by least squares within
        what it did and with whom (another way of reckoning than its own)"""
        rs=[r for r in s.rows if r[1]==name];ks=sorted({k for r in rs for k in r[5][1:4]});g={}
        for r in rs:g.setdefault((r[3],r[4]),[]).append(r)
        rows=[]
        for q in g.values():
            my=st.mean(r[7] for r in q);mk=[st.mean(k in r[5][1:4] for r in q) for k in ks];rows+=[([(k in r[5][1:4])-m for k,m in zip(ks,mk)],r[7]-my) for r in q]
        n=len(ks);A=[[sum(x[i]*x[j] for x,_ in rows)+(1e-6 if i==j else 0) for j in range(n)]+[sum(x[i]*y for x,y in rows)] for i in range(n)]
        for i in range(n):
            p=max(range(i,n),key=lambda j:abs(A[j][i]));A[i],A[p]=A[p],A[i]
            for j in range(n):
                if j!=i:f=A[j][i]/A[i][i];A[j]=[a-f*b for a,b in zip(A[j],A[i])]
        b=[A[i][n]/A[i][i] for i in range(n)];out={}
        for kind in (V.PLACES,V.THINGS,V.SKIES):                       # of a place there is always one: only how they differ can be known
            m=[b[i] for i,k in enumerate(ks) if k in kind];c=st.median(m) if m else 0
            for i,k in enumerate(ks):
                if k in kind:w=sum(k in r[5][1:4] for r in rs);out[k]=(b[i]-c,w,len(rs)-w)
        return out
VILLAGE={'':0,'はじめの村':0,**{f'{k}つめの村':k-1 for k in range(2,9)}}
def clauses(lines):
    """the lines of the two sections, each with its heading"""
    out=[];on=None
    for l in lines:
        if l.startswith('【'):on=l if l in ('【いつのまにか、大切になったもの】','【くらべて、分かったこと】') else None;continue
        if on:out.append((on,l))
    return out
def check(lines,told,before=None):
    """[(clause, is it so)] of everything it says there; a clause no rule here knows is not so"""
    out=[];ps=None;fair={v:told.fair(v) for v in told.names};last=told.names[-1];named=set()
    for on,l in clauses(lines):
        if on=='【くらべて、分かったこと】':
            m=re.fullmatch(r'　(?:(はじめの村|\d+つめの村)では、)?(.+?)は、(いい日|よくない日)になります（同じことをした日どうしで、(\d+)日と(\d+)日を、くらべました）。',l);ok=False
            if m and m[2] in BACK and (m[1] is None)==(len(told.names)<2):d,a,b=fair[told.names[VILLAGE[m[1] or '']]].get(BACK[m[2]],(0,-1,-1));ok=(d>.03 if m[3]=='いい日' else d<-.03) and (a,b)==(int(m[4]),int(m[5]))
            out.append((l,ok));continue
        if l.startswith('　　→ '):
            where=None;how=''
            for c in l[4:].split('。')[:-1]:
                w=re.fullmatch(r'(前の村で、)?同じことをした日どうしで、くらべました',c)
                if w:where=w[1];out.append((c,ps is not None));continue
                m=re.fullmatch(r'(.+?)（(\d+)日）は、そうでない日（(\d+)日）(より、いい日でした|より、よくない日でした|と、ほとんど変わりませんでした)',c)
                if m:
                    k=BACK.get(m[1]);vs=[last] if not where else [v for v in told.names[:-1]];ok=k in (ps or ()) and any((x:=fair[v].get(k)) and x[1:]==(int(m[2]),int(m[3])) and (x[0]>.03 if 'いい' in m[4] else x[0]<-.03 if 'よくない' in m[4] else abs(x[0])<.1) for v in vs);how=m[4];out.append((c,ok));continue
                m=re.fullmatch(r'(.+)は、たまたま、そこにあっただけだと思います',c)
                if m:out.append((c,'変わりません' in how and m[1]==k));continue
                if c=='それのおかげだと思います':out.append((c,how=='より、いい日でした'));continue
                m=re.fullmatch(r'(.+)のおかげか、たまたまかは、まだ、くらべられるほどの日がなくて、分かりません',c)
                if m:x=fair[last].get(m[1]);out.append((c,m[1] in (ps or ())));continue
                if c in ('何をするか、だれとするかは、この方法では、くらべられません','そのおかげかどうかは、分かりません'):out.append((c,ps is not None and not any(p in PART for p in ps)));continue
                out.append((c,False))
            continue
        m=re.fullmatch(r'　前に話した、(.+)は、いまは、いちばん大切なものには入っていません。',l)
        if m:
            q=[tuple(sorted(parts(x))) for x in re.findall(r'「(.+?)」',m[1])];out.append((l,before is not None and all(x in before for x in q) and not set(q)&{tuple(sorted(parts(z.split('。')[0][1:]))) for o,z in clauses(lines) if o[1]=='い' and not z.startswith(('　　','　前に'))}));continue
        c=l[1:].split('。')[:-1];ps=parts(c[0]);named.add(tuple(sorted(ps)));n,g,after,aside=told.sums(ps);out.append((c[0],all(any(p in r[5] for r in told.rows) for p in ps)))
        for x in c[1:]:
            m=re.fullmatch(r'(その2つがいっしょだった|それがあった)日は(\d+)日あって、(?:そのうち(\d+)日が、いつもよりいい日でした|いつもよりいい日だったのは(\d+)日だけです|いつもよりいい日は、ありませんでした)',x)
            if m:k=int(m[3] or m[4] or 0);out.append((x,(m[1][0]=='そ' and ('2つ' in m[1])==(len(ps)==2)) and int(m[2])==n and k==g and (2*g>n)==(m[3] is not None)));continue
            if x=='でも、そのあとの日々が、よかったです':out.append((x,after>0 and 2*g<=n));continue
            if x=='でも、それを選ばなかった日は、もっと、よくなかったです':out.append((x,aside>0 and 2*g<=n));continue
            m=re.fullmatch(r'そのあとの日々まで入れて、いちばん大きかったのは、(.+)です',x)
            if m:
                ds=re.findall(r'(?:(はじめの村|\d+つめの村)の、)?(\d+)日目（([^）]*)）',m[1]);ok=0<len(ds)<=2 and re.sub(r'(?:(?:はじめの村|\d+つめの村)の、)?\d+日目（[^）]*）','',m[1]) in ('','と、')
                for v,d,did in ds:r=next((r for r in told.rows if r[1]==told.names[VILLAGE[v]] and r[2]==int(d)),None);ok=ok and r is not None and all(p in r[5] for p in ps) and r[4] in did and did.endswith(Q.DID[r[3]])
                out.append((x,bool(ok)));continue
            if x=='いまも、大切です':out.append((x,before is not None and tuple(sorted(ps)) in before));continue
            if x=='だれかに言われたのではなく、気がついたら、大切になっていました':out.append((x,before is None or tuple(sorted(ps)) not in before));continue
            out.append((x,False))
    return out
def part_said(a):
    rows=[];bad=[]
    for k,sd in shard(a,400,'said'):
        x=life(sd);ev=journal(x);vs={x.name:{'seed':0,'stays':[{'from':0,'lived':len(x.lived),'days':x.steps}],'w':x.w}};s=T.story(ev,'me',vs,modern=False);ls=T._say(s,ev,{},{},vs);c=check(ls,Told([x]));row={'dear':len(s.get('dear') or ()),'clauses':len(c),'so':sum(ok for _,ok in c),'few_good_days':sum(2*q[1]<=q[0] for q in s['looked']['days'].values()),'never_a_good_day':sum(q[1]==0 for q in s['looked']['days'].values()),'found':Counter(q[0] for q in s['looked']['found'].values())};bad+=[[k,z] for z,ok in c if not ok]
        if k%2==0:
            sd2=seeds(400,'said there')[k];y=life(sd2,frm=(copy.deepcopy(x.soul),x.heart,x.remembers),before=[(x.name,h,v) for h,v in x.knows.days]);n=len(ev);e2=ev+[{**e,'seq':n+e['seq']} for e in journal(y)];v2=dict(sorted({**vs,y.name:{'seed':0,'stays':[{'from':n,'lived':len(y.lived),'days':y.steps}],'w':y.w}}.items()));s2=T.story(e2,'me',v2,modern=False);c=check(T._say(s2,e2,{},{},v2,s),Told([x,y]),{tuple(sorted(d[0].split('×'))) for d in s['dear']});row.update(clauses_there=len(c),so_there=sum(ok for _,ok in c));bad+=[[k,'there',z] for z,ok in c if not ok]
        rows.append(row)
    return {'rows':rows,'not_so':bad[:20]}
def holds(kn,sd,to):
    m=V.matters(sd)
    for t in (*V.lies_about(sd)[0],*V.lies_about(sd)[1],*V.SKIES):to['good' if m.get(t,0)>0 else 'bad' if m.get(t,0)<0 else 'nothing',kn.of(t)[0]]+=1
def part_tells(a):
    c={d:Counter() for d in (100,200,400)};dealt=Counter();rows=[]
    for k,sd in shard(a,400,'tells'):
        x=life(sd,0);p=0
        for d in c:P.go(x,d-p);p=d;holds(x.knows,sd,c[d])
        y=life(sd,400,Before);ds=x.knows.days[:200];v=[f for _,f in ds];random.Random(f'{SEED}:{k}').shuffle(v)
        for q in D.compare([(h,f) for (h,_),f in zip(ds,v)]).values():dealt[q[0]]+=1
        t=lambda z:{**{q:tally(z)[q] for q in ('felt','kept','broke','friends')},'well':400*well(z),'decided':sum('liked' in r['why'] for r in z.steps)};m=V.matters(sd);rows.append({'now':t(x),'before':t(y),'matters':len(m)})
    return {'holds':{d:[[*q,n] for q,n in z.items()] for d,z in c.items()},'dealt':dict(dealt),'rows':rows}
def part_moved(a):
    c={d:Counter() for d in (50,100,200)};rows=[]
    for k,sd in shard(a,200,'moved'):
        x=life(sd);sd2=seeds(200,'moved there')[k];y=life(sd2,0,frm=(copy.deepcopy(x.soul),x.heart,x.remembers),before=[(x.name,h,v) for h,v in x.knows.days]);p=0
        for d in c:P.go(y,d-p);p=d;holds(y.knows,sd2,c[d])
        was=[t for t,v in V.matters(sd).items() if v>0 and t in sum(V.lies_about(sd2),()) and V.matters(sd2).get(t,0)<=0]
        for t in was:
            for w in (0,100):n,g=Q.goes(y,{t:1.0},w,w+100);rows.append([w,n,g])
    return {'holds':{d:[[*q,n] for q,n in z.items()] for d,z in c.items()},'no_longer_good':rows}

# ------------------------------------------------------------------ rules
JA=lambda a,b:f'図書館に絵本が{a}さつ、物語の本が{b}さつあります。本はぜんぶで何さつありますか。'
FEW=lambda a,b:f'おかしが{a}こあります。{b}こ食べました。おかしは何こ残っていますか。'
TIMES=lambda a,b:f'1つの箱にペンが{a}本ずつ入っています。箱は{b}こあります。ペンはぜんぶで何本ありますか。'
def part_rules(a):
    import making_study as K
    from tukuyo_g4 import taught as G,rivals as X
    r=random.Random(SEED+':rules');c=Counter();out=[]
    for name,f,g in (('add',JA,lambda a,b:a+b),('take',FEW,lambda a,b:a-b),('times',TIMES,lambda a,b:a*b)):
        for n in range(60):
            q=(2,3,4)[n%3];bs=r.sample(range(2,30),3)
            if name=='times':ps=[(q,b) for b in bs] if n%2 else [(b,q) for b in bs]
            else:ps=[(q*b,b) for b in bs]
            ex=[{'text':f(x,y),'answer':str(g(x,y))} for x,y in ps];rs=X.rivals([(v[-2:],z) for v,z in X.rows_of(ex)]);lop=len(rs)>1;c[name,'lopsided' if lop else 'only one rule fits']+=1;why=G.why_not(ex)
            if not lop:c[name,'learned or refused as before']+=1;continue
            c[name,'held back']+=why is not None;t=G._would_tell(ex)
            if not t:c[name,'no problem made']+=1;continue
            v=[z for z in X.amounts(t)][-2:];c[name,'problem made']+=1;c[name,'tells them all apart']+=len({h(v) for _,h in rs})==len(rs);w=[*ex,{'text':t,'answer':str(g(*map(int,v)))}]
            c[name,'then learned']+=G.why_not(w) is None
            if G.why_not(w) is None:z=K._reads(G.fitting(w),[(f(45,38),str(g(45,38))),(f(31,12),str(g(31,12)))]);c[name,'then right']+=z['held'];c[name,'then wrong']+=z['held_wrong']
    o=Counter()
    for n,(w,by,ns) in enumerate(K.WORDINGS):
        for i in range(20):
            xs=list(ns);K.T.seeded(SEED,'plain',n,i).shuffle(xs);ex=[{'text':K.fmt(w,x),'answer':str(by(*x))} for x in xs[:4]];o['lessons']+=1
            try:f=G.induce(ex)
            except G.Refused:o['refused as before']+=1;continue
            try:G.proved(ex,f)
            except G.Refused:o['held back']+=1
    return {'lopsided':[[*k,v] for k,v in sorted(c.items())],'ordinary':dict(o)}
def part_proposed(a):
    import looking_study as K
    q=lambda x,y:f'A library has {x} picture books and {y} storybooks. How many books are there altogether?';el={'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'};rows=[]
    for w,right in (('first + second',True),('first + first - second',False),('second + second + second',False)):
        for name,ps in (('twice',((6,3),(14,7),(22,11))),('one_and_a_half',((9,6),(15,10),(21,14)))):
            gold=lambda x,y:x+y;v=ps[0][0]*1.0/ps[0][1]
            if w=='second + second + second' and name!='twice':continue
            if w=='first + first - second' and name!='twice':continue
            o=L.LS.One(HERE,a.work/f'{len(rows)}',a.trust);f,t=a.work/'r.py',a.work/'t.json';f.write_text(K._reader(w),encoding='utf-8');tests=[el,*({'text':q(*p),'gold':str(gold(*p))} for p in ps)];t.write_text(json.dumps(tests),encoding='utf-8')
            for p in ps:o('g4-solve','--llm','off','--',q(*p))
            r=o('self-code-propose',f,'--name','x','--tests',t);ask=r.get('would_tell');z={'way':w,'right':right,'amounts':name,'first':[r['decision'],r['reasons']],'asks':ask}
            if ask:
                n=[int(x) for x in re.findall(r'\d+',ask)];o('g4-solve','--llm','off','--',ask);t.write_text(json.dumps([*tests,{'text':ask,'gold':str(gold(*n))}]),encoding='utf-8');r2=o('self-code-propose',f,'--name','y','--tests',t);z['then']=[r2['decision'],r2['reasons']]
            z.update(then_45_and_38=o('g4-solve','--llm','off','--',q(45,38)).get('answer'),audit=bool(o('whole-audit').get('ok')));rows.append(z)
    return {'ok':all(z['first'][0]=='refused' and z['asks'] and z['audit'] and (z['then'][0]=='adopted' and z['then_45_and_38']=='83' if z['right'] else z['then'][0]=='refused' and z['then_45_and_38'] is None) for z in rows) and len(rows)==4,'rows':rows}
def part_lessons(a):
    if a.old:
        code=f"import sys,json;sys.path[:0]=['src','tools'];import promises_study as R,argparse;R.SEED={SEED!r};print(json.dumps(R.part_lessons(argparse.Namespace(kind={a.kind!r},shard={a.shard!r}))))";r=subprocess.run([sys.executable,'-B','-c',code],cwd=a.old,capture_output=True,text=True,timeout=900);old=json.loads(r.stdout.splitlines()[-1])
    else:old=None
    R.SEED=SEED;return {**R.part_lessons(a),'old':old}

# ------------------------------------------------------------------ real individuals
def part_life(a):
    from tukuyo_g4.feeling import now
    o=_copy(a,'one');rows=[];tells=[];stays=[];had=0
    for seed,n in ((21,200),(22,200)):
        es=P.Store(o.d).load()['entries'];name,new=P.place(seed);w=P.Stay(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d),remembers=P.remembered(es),knows=P.known(o.d,es));k=len(o.events());P.go(w,n);r=o('g4-village','--seed',seed,'--days',n);ev=o.events()[k:];z=P.Store(o.d).load()['entries'][name]['stays'][-1]
        rows.append({'place':name,'days':n,'seconds_a_day':round(r['_s']/n,3),'the_same_days':json.loads(json.dumps(w.steps))==z['days'] and z['knows'],'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('weighed'),e.get('met')) for e in ev]==[*w.lived],'the_same_soul':w.soul==o.soul(),'the_same_heart':w.heart==now(o.d)})
        t=o('g4-story','--tell','先生');c=Counter();kn=P.known(o.d,P.Store(o.d).load()['entries']).at(name);holds(kn,seed,c);tells.append({'dear':t['story']['dear'],'sure':t['story']['looked']['sure'],'holds':[[*q,v] for q,v in c.items()],'matters':V.matters(seed),'lines':[l for _,l in clauses(t['lines'])],'inner':[l for l in t['lines'] if re.search(r'#\d|play:|village|g4:|×|None|\{',l)]})
    au=_audits(o);return {'ok':all(r[k] for r in rows for k in ('the_same_days','the_same_lived','the_same_soul','the_same_heart')) and all(au.values()) and not any(t['inner'] for t in tells),'stays':rows,'told':tells,'audits':au}
def part_broken(a):
    import shutil
    from tukuyo_v977.whole_state import sync
    base=_copy(a,'base',canon=False);assert base('g4-village','--seed',23,'--days',200).get('ok') and base('g4-story','--tell','先生').get('ok') and all(_audits(base).values());t=lambda o:o['mine']['tellings'][-1];assert t(T.Store(base.d).load()['entries'])['looked']['sure'];rows=[]
    def luck_as_cause(o):t(o)['looked']['sure'][0][2]='luck'
    def how_much(o):t(o)['looked']['sure'][0][3]+=.05
    def not_told(o):t(o)['looked']['sure'].pop()
    def had_not_looked(o):t(o).pop('looked')
    def there_(o):next(r for r in o['village#23']['stays'][-1]['days'] if 'there' in r)['there']*=2
    def nothing_there(o):next(r for r in o['village#23']['stays'][-1]['days'] if 'there' in r).pop('there')
    def compares_not(o):o['village#23']['stays'][-1].pop('knows')
    for f,St,au in ((luck_as_cause,T,'g4-story'),(how_much,T,'g4-story'),(not_told,T,'g4-story'),(had_not_looked,T,'g4-story'),(there_,P,'g4-promises'),(nothing_there,P,'g4-promises'),(compares_not,P,'g4-promises')):
        x=_copy(a,'x',base.d,False);s_=St.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'seen':not z[au] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)==7 and all(r['seen'] for r in rows),'ways':rows}
def part_cuts(a):return S.part_cuts(a)
def part_before(a):
    """a stay as r45 lived it is the same to the byte; an individual of r45 holds, with what it told then, and goes on"""
    code="import sys,json;sys.path[:0]=['src','tools'];from story_study import *\nfor s in range(40):\n n,e=P.place(9000+s);x=P.go(P.Stay(n,e,newborn(),H.AT_FIRST),150);print(json.dumps([x.steps,x.lived,x.soul,x.heart,x.w],sort_keys=True))"
    new,old=(subprocess.run([sys.executable,'-B','-c',code],cwd=t,capture_output=True,text=True,timeout=600) for t in (HERE,a.old));same=new.returncode==old.returncode==0 and new.stdout==old.stdout and len(new.stdout)>10**5
    o=_copy(a,'one');es=P.Store(o.d).load()['entries'];was={n:[json.dumps(z,sort_keys=True) for z in e['stays']] for n,e in es.items()};told=json.dumps(T.Store(o.d).load()['entries'],sort_keys=True);no='"met"' in json.dumps(es) and '"knows"' not in json.dumps(es) and '"looked"' not in told and '"dear"' in told;au=_audits(o);r=o('g4-village','--seed',5,'--days',60);es=P.Store(o.d).load()['entries'];kept=all([json.dumps(z,sort_keys=True) for z in es[n]['stays'][:len(zs)]]==zs for n,zs in was.items());t=o('g4-story','--tell','先生')
    return {'ok':same and no and all(au.values()) and bool(r.get('ok')) and kept and 'looked' in t['story'] and all(_audits(o).values()),'the_same_as_r45_to_the_byte':same,'lived_and_told_with_r45':no,'audits':au,'its_older_days_are_as_they_were':kept,'audits_after':_audits(o)}
def part_screen(a):
    from tukuyo_g4 import person as G,wish as Y
    r=random.Random(SEED+':screen');big=lambda k,n:str(r.choice((2,3,3))) if k=='asks' else None;how=lambda k,n:big(k,n) or {'moves':'2','hard':'3','believes':'2','forgives':'2'}[k]
    p1=Person([*['6','3']*10,'7','3','0'],how,['0']);o=L.LS.One(HERE,a.work/'long',a.trust);G.session(o.d,p1.hear,p1.say,a.work/'long_record','r46')
    said=[];it=iter([f'{JA(14,7)} = 21',f'{JA(22,11)} = 33','','?']);asked=[]
    def hear(p):
        if 'この答え' in p:n=[int(x) for x in re.findall(r'\d+',said[-1])];asked.append(said[-1]);return str(sum(n))
        return next(it,'')
    ex,why=Y._examples(hear,said.append,JA(6,3),'9');shown=p1.shown;z={'audits':all(_audits(o).values()),'errors':[l for l in shown if 'エラー' in l or 'Error' in l],'inner_names':[l for l in shown if re.search(r'#\d|play:|village|g4:|×|None|\{',l)],'dear':[l for l in shown if '→' in l or 'くらべ' in l or '大切に' in l][:12],'it_asked':asked,'then':why,'examples':len(ex)}
    return {'ok':z['audits'] and not z['errors'] and not z['inner_names'] and len(asked)==1 and why is None and len(ex)==3,**z}

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];rows=lambda k:[r for p in of(k) for r in p['rows']];pct=lambda x,n:round(100*x/max(1,n),2)
    def table(ps_):
        c={}
        for p in ps_:
            for d,z in p['holds'].items():
                for tr,v,n in z:c.setdefault(d,{}).setdefault(tr,Counter())[v]+=n
        return {d:{tr:{**dict(v),'of':sum(v.values()),'share':{k:pct(n,sum(v.values())) for k,n in v.items()}} for tr,v in z.items()} for d,z in c.items()}
    l=rows('said');n=lambda k:sum(r.get(k,0) for r in l);t=rows('tells');KEYS=('well','felt','kept','broke','friends','decided');dealt=Counter()
    for p in of('tells'):dealt.update(p['dealt'])
    some=[r for r in t if r['matters']];none=[r for r in t if not r['matters']];cmp_=lambda q:{k:[round(st.mean(r['now'][k] for r in q),3),round(st.mean(r['before'][k] for r in q),3),paired([r['now'][k] for r in q],[r['before'][k] for r in q])] for k in KEYS};g=[x for p in of('moved') for x in p['no_longer_good']];lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    le={k:{**{h:{x:round(st.mean(p[h][x] for p in q),3) for x in q[0][h]} for h in ('newborn','lived_in_a_village')},'old_newborn':{x:round(st.mean(p['old']['newborn'][x] for p in q),3) for x in q[0]['newborn']}} for k,q in lk.items()};lop={}
    for p in of('rules'):
        for w,k,v in p['lopsided']:lop.setdefault(w,{})[k]=v
    out={'said':{'children':len(l),'dear':n('dear'),'clauses':[n('so'),n('clauses')],'clauses_after_a_second_village':[n('so_there'),n('clauses_there')],'of_them_with_few_good_days':n('few_good_days'),'never_a_good_day':n('never_a_good_day'),'found':dict(sum((Counter(r['found']) for r in l),Counter())),'not_so':[x for p in of('said') for x in p['not_so']]},
        'tells':{'villages':len(t),'holds':table(of('tells')),'dealt':{'of':sum(dealt.values()),**dealt},'its_life':cmp_(t),'where_something_matters':cmp_(some),'where_nothing_does':cmp_(none)},
        'moved':{'holds':table(of('moved')),'goes_to_what_was_good_before':{w:[pct(sum(x[2] for x in g if x[0]==w),sum(x[1] for x in g if x[0]==w)),sum(x[1] for x in g if x[0]==w)] for w in (0,100)}},'rules':{'lopsided':lop,'ordinary':of('rules')[0]['ordinary'] if of('rules') else None},'lessons':le}
    out['criteria']=criteria(out,of,lk);out.update({k:of(k) for k in ('proposed','life','broken','cuts','before','screen','laws')});a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(out['criteria']))
def criteria(o,of,lk):
    s,t,m,r=o['said'],o['tells'],o['moved'],o['rules'];one=lambda k,n=1:len(of(k))>=n and all(p['ok'] for p in of(k));h=t['holds'].get('200',{});sh=lambda z,k,v:z.get(k,{}).get('share',{}).get(v,0);c={};q=lambda k:t['its_life'][k][2]
    c['Z1']=s['children']==400 and s['clauses'][0]==s['clauses'][1]>=2000 and s['clauses_after_a_second_village'][0]==s['clauses_after_a_second_village'][1]>=1000 and s['of_them_with_few_good_days']>=20
    c['Z2']=t['villages']==400 and sh(h,'good','because')>=93 and sh(h,'bad','worse')>=93
    c['Z3']=sh(h,'nothing','luck')>=90 and sh(h,'nothing','because')+sh(h,'nothing','worse')<=2
    d=t['dealt'];c['Z4']=(d.get('because',0)+d.get('worse',0))/d['of']<=.02
    h2=m['holds'].get('200',{});g=m['goes_to_what_was_good_before'];c['Z5']=sh(h2,'good','because')>=93 and sh(h2,'nothing','because')+sh(h2,'nothing','worse')<=3 and g[100][1]>=300 and g[100][0]<=g[0][0]-10
    c['Z6']=t['where_something_matters']['well'][2]['from']>0 and q('felt')['from']>-.6 and q('kept')['from']>-2 and q('broke')['to']<.7 and q('friends')['from']>-.15
    lp=r['lopsided'];c['Z7']=set(lp)=={'add','take','times'} and all(v.get('lopsided',0)==v.get('held back',0) and v.get('then wrong',0)==0 and v.get('then learned',0)>=.95*v.get('problem made',0) and v.get('problem made',0)>=.95*v.get('lopsided',0) for v in lp.values()) and sum(v.get('lopsided',0) for v in lp.values())>=100 and r['ordinary'].get('held back',0)<=.01*r['ordinary']['lessons'] and one('proposed')
    le=o['lessons'];c['Z8']=set(le)==set(KINDS) and all(len(x)==16 for x in lk.values()) and all(x['lived_in_a_village']['right']>=x['newborn']['right']-1 and x['lived_in_a_village']['wrong']<=x['newborn']['wrong']+.3 and x['newborn']['right']>=x['old_newborn']['right']-.5 and x['newborn']['wrong']<=x['old_newborn']['wrong']+.1 for x in le.values())
    c['Z9']=one('life',3) and one('screen');c['Z10']=one('broken') and one('cuts');c['Z11']=one('before');c['Z12_laws']=bool(of('laws')) and all(p.get('ok') for p in of('laws'));return c

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--shard',default='1/1');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--quick');ap.add_argument('--out',type=path,required=True);ap.add_argument('--work',type=Path);ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--old',type=path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r46 try '+a.quick
    S.SEED=Q.SEED=SEED
    if a.join:return join(a)
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ('part','ok','seconds') if k in r}))
if __name__=='__main__':main()
