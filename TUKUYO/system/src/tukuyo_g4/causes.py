"""What makes its days better or worse, as far as its own days can tell (r47; evidence_gen4/MAY_BE_WRONG_R47_2026-12-28.md).

As in r46 it compares only days on which it did the same, with the same person. What is new is that it takes into account how it could be wrong:

  together  the things found are weighed at once (least squares), not one after another
  either    two things that were nearly always there together explain the days equally well: it does not choose one, it says that it cannot tell
  since     what a thing does can change. When the days with it are no longer as they were, it looks for the day since which, and what holds now is told
            by the days since; what held before is not forgotten, and not mixed with it
  shaky     long before it is sure that a thing has changed it may look so: then it holds neither that it is as it was, nor that it is not
  young     with few days a chance difference looks sure among so many things: the fewer the days, the more it takes

Pure functions over days as they can be written in JSON; the same days give the same answer.
"""
from __future__ import annotations
import math

SURE,YOUNG,WORTH,NOTHING,EACH,EVERY=3.2,18.0,0.05,0.08,8,10      # so many times the doubt is sure, and so much more with few days (divided by them); less is not worth a word; up to so much may be nothing; on so many days with and without; it looks again after so many days
TURNED,KNOWN,SHAKY,STANDS,MUCH,SIDE,TURNS=5.5,4.0,0.7,0.04,0.1,5,3                                         # so many times the doubt the days with it have changed (so many when it is a thing that mattered: one question, not one of many); from so much of it on it is no longer sure; on so many days before and since; so often at most
AWAY=30                                                           # so many days without it, and it does not know whether it is still as it was
def _solve(A,b):
    n=len(b);M=[[*A[i],b[i]] for i in range(n)]
    for i in range(n):
        p=max(range(i,n),key=lambda j:abs(M[j][i]))
        if abs(M[p][i])<1e-9:return None
        M[i],M[p]=M[p],M[i]
        for j in range(n):
            if j!=i:f=M[j][i]/M[i][i];M[j]=[a-f*c for a,c in zip(M[j],M[i])]
    return [M[i][n]/M[i][i] for i in range(n)]
ALL='*'                                                           # not a thing: all its days
class _Fit:
    """days with the same doing are compared with each other: every column less its mean on these days"""
    def __init__(s,days,columns):
        s.n=len(days);g={}
        for i,(h,_) in enumerate(days):g.setdefault((h[0],*h[4:]),[]).append(i)
        s.groups=len(g);s.names=list(columns)
        def less(v):
            out=[0.0]*s.n
            for ix in g.values():
                m=sum(v[i] for i in ix)/len(ix)
                for i in ix:out[i]=v[i]-m
            return out
        s.y=less([float(v) for _,v in days]);s.x={k:less(v) for k,v in columns.items()};s.yy=sum(v*v for v in s.y);s.xy={k:sum(a*b for a,b in zip(x,s.y)) for k,x in s.x.items()};s._xx={}
    def xx(s,a,b):
        k=(a,b) if a<=b else (b,a)
        if k not in s._xx:s._xx[k]=sum(p*q for p,q in zip(s.x[a],s.x[b]))
        return s._xx[k]
    def fit(s,ks):
        """({column: how much}, what is left of the squares, the days that are free), or None when these cannot be told apart"""
        ks=list(ks)
        if not ks:return {},s.yy,max(1,s.n-s.groups)
        b=_solve([[s.xx(p,q) for q in ks] for p in ks],[s.xy[k] for k in ks])
        if b is None:return None
        return dict(zip(ks,b)),max(0.0,s.yy-sum(c*s.xy[k] for k,c in zip(ks,b))),max(1,s.n-s.groups-len(ks))
    def look(s,k,others):
        """(how much k does, the others taken into account; the doubt)"""
        if s.xx(k,k)<1e-9:return 0.0,9.0
        others=[o for o in others if o!=k];w=_solve([[s.xx(p,q) for q in others] for p in others],[s.xx(p,k) for p in others]) if others else [];f=s.fit([*others,k])
        if w is None or f is None:return 0.0,9.0
        own=s.xx(k,k)-sum(c*s.xx(o,k) for o,c in zip(others,w))                      # what of k is not said by the others already
        if own<1e-6*s.xx(k,k) or own<.5:return f[0][k],9.0
        return f[0][k],math.sqrt((f[1]/f[2]+1e-4)/own)
def compare(days,policy=57):
    """days [(what was there, how it felt)] of one village -> {thing, place or weather: {'is': because, worse, luck, unknown or either, 'by': how much, 'with',
    'without': on how many of the days it is told by, 'or': [the others it may be as well], 'since': the day since which, 'was': how much it did before}}"""
    ks=list(dict.fromkeys(k for h,_ in days for k in h[1:4]));there={k:[float(k in h[1:4]) for h,_ in days] for k in ks};turn={};life=[]      # life: the days since which all its days are otherwise, whatever is there
    if not days:return {}
    while True:
        columns={}
        for k in ks:
            if k in turn:
                for n,(a,b) in enumerate(zip((0,*turn[k]),(*turn[k],len(days)))):columns[(k,n)]=[v if a<=i<b else 0.0 for i,v in enumerate(there[k])]
            else:columns[(k,0)]=there[k]
        for n,a in enumerate(life):columns[(ALL,n)]=[float(i>=a) for i in range(len(days))]
        f=_Fit(days,columns);base=[(ALL,n) for n in range(len(life))];last=lambda k:(k,len(turn.get(k,())));count=lambda c:(int(sum(columns[c])),len(days)-(turn[c[0]][c[1]-1] if c[1] else 0)-int(sum(columns[c])))
        def sure(c,others,most=None):
            d,e=f.look(c,others);return abs(d)>=WORTH and abs(d)/e>=(SURE if most is None else most)+YOUNG/max(4,f.n-f.groups) and min(count(c))>=(EACH if c==last(c[0]) and not c[1] else SIDE)      # that it changed is known already: what it is now needs fewer days
        found=list(base)
        while len(found)<8+len(base):
            z={c:abs(v[0])/v[1] for c in columns if c not in found and c[0]!=ALL and sure(c,found) for v in [f.look(c,found)]}
            if not z:break
            found.append(max(z,key=lambda c:(round(z[c],6),f.look(c,found)[0]>0,-f.names.index(c))))
            for c in list(found):                                # each once more, now that the others are there
                if c[0]!=ALL and not sure(c,found):found.remove(c)
        # one place there is every day: that the pond is bad and that all places but the pond are good explain the days alike. It takes what says less
        for ps in ({h[i] for h,_ in days} for i in (1,2,3)):
            b=f.fit(found)[0];v={c:b.get(c,0.0) for c in columns if c[0] in ps and (c in found or sum(columns[c])>=SIDE)};size=lambda m:sum(abs(x-m) for x in v.values());m=min(v.values(),key=lambda m:(round(size(m),9),abs(m)),default=0.0)
            if size(0.0)-size(m)>=WORTH:
                less=[*[c for c in found if c not in v],*[c for c in columns if c in v and abs(v[c]-m)>=WORTH]];less=[c for c in less if c[0]==ALL or sure(c,less)];g=f.fit(less)
                if len(less)<=len(found) and g is not None and g[1]<=1.02*f.fit(found)[1]:found=less
        # has what one of them does changed? the days with it, in their order, against what they should be. What stopped being bad looks, from the
        # other places, as if all of those had turned bad: of what may have turned that one is taken after which the least is left to explain
        if sum(map(len,turn.values()))+len(life)<TURNS:
            b,left,free=f.fit(found);v=left/free+1e-4;r=[y-sum(d*f.x[c][i] for c,d in b.items()) for i,y in enumerate(f.y)];young=YOUNG/max(4,f.n-f.groups);may=[]
            for k in (*ks,ALL):
                a=life[-1] if k==ALL and life else turn[k][-1] if k in turn else 0;own=0.0 if k==ALL else b.get(last(k),0.0);ix=[i for i in range(a,len(days)) if k==ALL or there[k][i]];m=len(ix);s=0.0;t=sum(r[i] for i in ix);best=None
                for j in range(1,m):
                    s+=r[ix[j-1]]
                    if j>=SIDE and m-j>=SIDE:
                        by=abs(s/j-(t-s)/(m-j));z=by/math.sqrt(v*(1/j+1/(m-j)))
                        was=abs(own+s/j);mattered=k!=ALL and (last(k) in found or was>=WORTH and was/math.sqrt(v/j)>=KNOWN+young);z/=(KNOWN if mattered else TURNED)+young      # of one thing that mattered, or did until then, it is asked whether it still does; of all the others, whether any of them does now: that takes more
                        if by>=MUCH and (best is None or z>best[0]+1e-9):best=(z,k,ix[j])
                if best and best[0]>=.6:may.append(best)
            if may and max(may)[0]>=1:
                def rest(z):
                    """what is left when this one turned on that day"""
                    k,at=z[1:]
                    if k==ALL:g=_Fit(days,{**{x:columns[x] for x in found},(k,9):[float(i>=at) for i in range(len(days))]});w=g.fit(g.names);return w[1] if w else left
                    c=last(k);g=_Fit(days,{**{x:columns[x] for x in found if x!=c},(k,8):[q if i<at else 0.0 for i,q in enumerate(columns[c])],(k,9):[q if i>=at else 0.0 for i,q in enumerate(columns[c])]});w=g.fit(g.names);return w[1] if w else left
                z=min(may,key=lambda z:(round(rest(z),9),z[1]!=ALL,z[1]))
                (life if z[1]==ALL else turn.setdefault(z[1],[])).append(z[2]);continue
            def differs(k,at):
                """how much it did since that day and before it, weighed once more together with all that was found"""
                c=last(k);g=_Fit(days,{**{x:columns[x] for x in found if x!=c},(k,8):[q if i<at else 0.0 for i,q in enumerate(columns[c])],(k,9):[q if i>=at else 0.0 for i,q in enumerate(columns[c])]});w=g.fit(g.names);return abs(w[0][(k,9)]-w[0][(k,8)]) if w else 0.0
            shaky={z[1] for z in may if z[0]>=SHAKY and z[1]!=ALL and differs(*z[1:3])>=MUCH}
        else:shaky=()
        break
    out={};whole={}
    some=[[c for c in columns if c[0] in ps] for ps in ({h[i] for h,_ in days} for i in (1,2,3))]
    def weigh(fit,groups,into):
        """all things at once: how much each does against the middle one of its kind (of a place there is one every day)"""
        b=fit.fit([c for q in groups for c in q[1:] if sum(fit.raw[c])>0]+[c for c in fit.names if c[0]==ALL])
        for q in groups if b else ():
            v={c:b[0].get(c,0.0) for c in q};z=sorted(v.values());m=(z[(len(z)-1)//2]+z[len(z)//2])/2
            for c,x in v.items():into.setdefault(c,[]).append(x-m)
    f.raw=columns;weigh(f,some,whole)
    def alone(k):
        """r57: were nothing else otherwise than before, would it hold? {(k, 0): how much until it changed last, (k, 1): since; or only (k, 1)}"""
        at=turn[k][-1] if k in turn else 0;cs={**{(x,0):there[x] for x in ks if x!=k},**({(k,0):[q if i<at else 0.0 for i,q in enumerate(there[k])]} if at else {}),(k,1):[q if i>=at else 0.0 for i,q in enumerate(there[k])]};g=_Fit(days,cs);g.raw=cs;out={};weigh(g,[[c for c in cs if c[0] in ps] for ps in ({h[i] for h,_ in days} for i in (1,2,3))],out);return {c:x[0] for c,x in out.items() if c[0]==k}
    for k in ks:
        c=last(k);d,e=f.look(c,found);a,b=count(c);x={'is':'unknown','by':round(d,3),'with':a,'without':b}
        if c in found:
            x['is']='because' if d>0 else 'worse';alike=[]
            for o in columns:                                     # would another do as well in its place?
                if o in found or o[0]==ALL or o!=last(o[0]):continue
                if not sure(c,[*[q for q in found if q!=c],o],2.0) and sure(o,[q for q in found if q!=c]) and (f.look(o,[q for q in found if q!=c])[0]>0)==(d>0):alike.append(o[0])      # as good, or as bad: not that the hill is bad where the pond is good
            if alike:x.update({'is':'either','or':sorted(alike)})
            elif any(y*(1 if d>0 else -1)<STANDS for y in whole.get(c,())):x['is']='unknown'      # weighed once more, all things at once: it is not this one
            elif k in shaky:x.update({'is':'unknown','shaky':True})      # it looks as if this had changed, and is not sure yet: then it does not say that it still holds
        elif min(a,b)>=EACH and abs(d)+2*e<NOTHING:x['is']='luck'
        if k in turn:
            w=(k,c[1]-1);x['since']=turn[k][-1];x['was']=round(f.look(w,found)[0],3)
        if policy>56 and ('since' in x or x['is'] in ('because','worse')):      # what it says for sure it weighs once more, by itself
            q=alone(k);n_,o_=q.get((k,1),0.0),q.get((k,0));good=x['is']=='because';bad=x['is']=='worse'
            if 'since' in x and o_ is not None:x['was']=round(o_,3)
            if good and n_<STANDS or bad and n_>-STANDS or 'since' in x and (o_ is None or abs(n_-o_)<NOTHING or x['is']=='luck' and abs(n_)>=NOTHING):
                x.pop('since',None);x.pop('was',None);x.update({'is':'unknown','with':int(sum(there[k])),'without':len(days)-int(sum(there[k]))});x.pop('shaky',None);x.pop('or',None)
        out[k]=x
    for k,x in list(out.items()):
        for o in x.get('or',()):
            if out[o]['is']!='either':out[o].update({'is':'either','by':x['by'],'or':[k]})
            elif k not in out[o]['or']:out[o]['or']=sorted([*out[o]['or'],k])
    return out

class Knows:
    """what it holds of what lies about: in the village where it is, by its days there; for what it does not know there yet, as it was in the last one"""
    v=2;modern=False;policy=57                                    # modern: as the line made outside compared (policies 47 to 55)
    def __init__(s,before=(),policy=None):
        if policy:s.policy=policy
        s.old={};s.days=[];s.here={};s.vs={};s.last={}
        for i,(v,h,x) in enumerate(before):s.vs.setdefault(v,[]).append((h,x));s.last[v]=i
    def at(s,name):
        s.days=list(s.vs.get(name,()))
        for v in sorted(s.vs,key=s.last.get):                         # of two villages the one it was in last is what it goes by
            ds=s.vs[v]
            if v!=name:s.old.update({k:x for k,x in compare(ds,s.policy).items() if x['is'] in ('because','worse','luck')})
        s._look();return s
    def _look(s):n=len(s.days)//EVERY*EVERY;s.here=compare(s.days[:n],s.policy) if n else {}
    def lived(s,here,felt):
        s.days.append((here,felt))
        if len(s.days)%EVERY==0:s._look()
    def about(s,k):x=s.here.get(k);return x if x and (x['is']!='unknown' or 'shaky' in x) else s.old.get(k) or x or {'is':'unknown','by':0.0,'with':0,'without':0}
    def of(s,k):x=s.about(k);return [x['is'],x['by'],x['with'],x['without']]
    def _open(s,k,ts):
        """how much a day there would tell it of this one: 1 what it is not sure of any more, which of two it is (when the other is not there), what it may be
        now that it changed; less, whether there is anything to it, and whether what it has kept away from is still bad"""
        x=s.here.get(k)
        if x is None:return 0.0
        if 'shaky' in x:return 1.0
        if x['is']=='either':return 0.0 if any(o in ts for o in x['or']) else 1.0
        if x['is']=='unknown':return 1.0 if 'since' in x else .5 if abs(x['by'])>=WORTH else 0.0
        return .5 if x['is']=='worse' and not any(k in h for h,_ in s.days[-AWAY:]) else 0.0
    def open(s,ts):return max((s._open(k,ts) for k in ts[1:3]),default=0.0)
    def asks(s,ts):return [k for k in ts[1:3] if s._open(k,ts)>0]
    def worth(s,ts):
        """how much better or worse a day is where these are, as far as it knows (of two of which it cannot tell which it is, each a share)"""
        out=0.0
        for k in ts:
            x=s.about(k)
            if x['is'] in ('because','worse'):out+=x['by']
            elif x['is']=='either':out+=x['by']/(1+len(x['or']))
        return round(out,6)
