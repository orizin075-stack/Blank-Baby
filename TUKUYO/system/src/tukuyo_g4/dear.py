"""What has become dear to it, without anybody having said so (r45; evidence_gen4/DEAR_R45_2026-12-27.md).

The four things it weighs a choice by were given to it at birth (minding.py). What is dear to it here was not: whatever was around it on a
day (a place, a thing, a weather, somebody, something it did, or two of them together) becomes dear as far as the days with it were better
than its days usually are (soul law 11). Here it finds what that is by now, from which of its days it comes, and says it.

It cannot know whether a day was good because of the thing, or whether the thing only happened to be there; it says so.
"""
from __future__ import annotations
from .promises import MET
from .village import PLACES

NOW=57;OURS=(56,NOW)                                              # the policies under which it looked at its days as it does now
LEAST,OFTEN,MOST=0.03,3,3                                         # so dear at least, met on so many days at least, and at most so many of them are told
def days_with(events,what):
    """the seqs of the days on which it was there (both of two)"""
    ks=what.split('×');return [e['seq'] for e in events if e.get('law')==MET and all(k in e['met']['here'] for k in ks)]
def shares(events,what):
    """{seq of a day with it: how much that day, and what came after it, gave to how dear it is}"""
    from tukuyo_v977.whole_state import MET_FADES,MET_USED,together
    usual=0.0;xs=[];n=0
    for e in events:
        if e.get('law')!=MET:continue
        n+=1;x=0.0 if n==1 else max(-1.0,min(1.0,2*(e['valence']-usual)));usual+=max(MET_USED,1/n)*(e['valence']-usual);m=e['met'];w=(what in together(m['here']))-sum(what in together(o) for o in m['else'])/len(m['else']);xs.append((e['seq'],x,w,what in together(m['here'])))
    after=0.0;out={}
    for n,x,w,here in reversed(xs):
        after=after*MET_FADES+x
        if here:out[n]=round(w*after,6)
    return out
def because(events,what,most=2):
    """the days that made it dear, the weightiest first"""
    s=shares(events,what);return [n for n,v in sorted(s.items(),key=lambda kv:(-kv[1],kv[0])) if v>0][:most]
def dearest(events,soul,most=MOST):
    """[[what, how dear, on how many days it was there, [the days that made it so]]], the dearest first; two that share a part are one of them only"""
    from tukuyo_v977.whole_state import dear
    out=[];seen=set()
    for k,v in sorted(dear(soul).items(),key=lambda kv:(-round(kv[1],6),kv[0])):
        if v<LEAST or len(out)==most:break
        if seen&set(k.split('×')):continue
        n=len(days_with(events,k))
        if n>=OFTEN:out.append([k,round(v,4),n,sorted(because(events,k))]);seen|=set(k.split('×'))
    return out
# ----------------------------------------------------------------------------- luck, or is it because of it? (r46)
SURE,WORTH,NOTHING,EACH,EVERY=3.0,0.05,0.08,8,10                 # so many times the doubt is sure; less than this is not worth a word, and up to that it may be nothing; on so many days with and without it; it looks again after so many days
def compare(days,modern=True):
    """days [(what was there, how it felt)] of one village -> {thing, place or weather: [what it found, how much better a day with it is, days with, days
    without]}. It compares only days on which it did the same (with the same person): what lay about there was nobody's choice. What it is sure of it
    takes away before it looks at the next. 'because': the days with it are better for it; 'worse'; 'luck': it makes no difference; 'unknown'"""
    import math
    y0=[float(v) for _,v in days];y=list(y0);groups={}
    for i,(h,_) in enumerate(days):groups.setdefault((h[0],*h[4:]),[]).append(i)
    ks=list(dict.fromkeys(k for h,_ in days for k in h[1:4]));out={};has={k:[k in h[1:4] for h,_ in days] for k in ks};how={}
    # Never break an observational tie by the order in which names occurred.
    # Different categories may also be perfectly anti-correlated.
    tied=set();opposites=set()
    if modern:
        for i,k in enumerate(ks):
            for j in ks[:i]:
                if has[k]==has[j]:
                    tied.update((k,j))
                elif category(k)==category(j):
                    if all(a!=b for a,b in zip(has[k],has[j])):opposites.update((k,j))
                else:
                    apart=sum(a!=b for a,b in zip(has[k],has[j]))
                    if min(apart,len(days)-apart)>=6:continue
                    tied.update((k,j))
    def look(k):
        w=d=q=0.0;n=[0,0]
        for g in groups.values():
            s=[[y[i] for i in g if has[k][i]==b] for b in (False,True)];a,b=len(s[0]),len(s[1])
            if not modern or min(a,b)>=2:n[0]+=a;n[1]+=b
            if a<2 or b<2:continue
            m=[sum(x)/len(x) for x in s];v=sum((x-m[j])**2 for j in (0,1) for x in s[j])/(a+b-2)+1e-4;c=a*b/(a+b);w+=c;d+=c*(m[1]-m[0]);q+=c*c*v*(1/a+1/b)
        return (d/w,math.sqrt(q)/w,n[1],n[0]) if w else (0.0,9.0,n[1],n[0])
    def leave(but=None):
        """how its days felt without what the things found so far (all but this one) did to them"""
        for i in range(len(y)):y[i]=y0[i]-sum(d for k,d in how.items() if k!=but and has[k][i])
    def weigh():
        """all that it found, against each other: what one was thought to do too much of was not left to the next"""
        for _ in range(12):
            for k in how:leave(k);how[k]=look(k)[0]
        leave()
    sure=lambda v:abs(v[0])>=WORTH and abs(v[0])/v[1]>=SURE and min(v[2:])>=EACH
    while len(how)<4:
        z={k:v for k in ks if k not in tied and k not in opposites and k not in how and sure(v:=look(k))}
        if not z:break
        k=max(z,key=lambda k:(round(abs(z[k][0])/z[k][1],6),-ks.index(k)));how[k]=z[k][0];weigh()
    while how:                                                    # each once more, now that the others are weighed
        z={}
        for k in how:leave(k);z[k]=look(k)
        bad=[k for k in how if not sure(z[k])]
        if not bad:break
        del how[min(bad,key=lambda k:abs(z[k][0]))];weigh()
    for k in how:d,_,a,b=z[k];out[k]=['because' if d>0 else 'worse',round(d,3),a,b]
    leave()
    for k in ks:
        if k not in out:d,e,a,b=look(k);out[k]=['luck' if k not in tied and min(a,b)>=EACH and abs(d)+2*e<NOTHING else 'unknown',round(d,3),a,b]
    return out
def category(k):
    return 0 if k in PLACES else 1 if k in SAW else 2

def assessed(days,policy=55):
    """Compare recent observations against the long baseline. No privileged access to village effects."""
    n=len(days)//EVERY*EVERY
    base=compare(days[:n])
    middle={}
    if n>60:
        for width in (120,60):
            if n<=width:continue
            window=compare(days[n-width:n])
            if width==120:
                middle=window
            for k,x in window.items():
                if x[0] in ('because','worse') and abs(x[1])>=.10 and (base[k][0]=='unknown' or (policy>=48 and base[k][0]=='luck') or base[k][1]*x[1]<0):
                    base[k]=x
                # A directly observed null contrast can retire an old claim.
                # r49 also accepts a longer matched contrast when recent support is thin.
                elif policy>=48 and width==60 and x[0]=='luck' and base[k][0] in ('because','worse'):
                    base[k]=x
                elif (policy>=49 and width==60 and x[0]=='unknown'
                      and base[k][0] in ('because','worse')
                      and min(x[2:])>=2 and min(x[2:])<EACH and abs(x[1])<NOTHING
                      and k in middle and middle[k][0]=='luck'):
                    base[k]=middle[k]
    return base

def probe(days,menu):
    """Free walks only. Separate a promising place/object pair, on at most 20 singleton observations."""
    if len(days)<16 or len(menu)<3:return None
    pairs=dict.fromkeys((h[1],h[2]) for h in menu)
    for a,b in pairs:
        flags=[(h[1]==a,h[2]==b) for h in menu]
        if (True,False) not in flags or (False,True) not in flags:continue
        vals=[[],[],[],[]]
        for h,v in days:
            if h[0]=='ひとり':vals[2*(h[1]==a)+(h[2]==b)].append(v)
        none,y,x,both=vals
        if min(len(none),len(both))<EACH or len(x)+len(y)>=min(20,len(both)):continue
        mean=lambda z:sum(z)/len(z)
        if mean(both)-mean(none)<.10:continue
        if min(len(x),len(y))>=3 and abs(mean(x)-mean(y))>=.12:continue
        return flags.index((True,False) if len(x)<=len(y) else (False,True))
    return None

class Knows:
    v=1                                                           # as r46 compared; days it lived so are lived again so
    """what it has found out by comparing: in the village where it is, and, for what it does not know there yet, in the last one where it did"""
    def __init__(s,before=(),modern=True,policy=55):
        s.policy=policy
        s.modern=modern;s.old={};s.days=[];s.here={};s.vs={};s.latest={}
        for i,(v,h,x) in enumerate(before):
            s.vs.setdefault(v,[]).append((h,x));s.latest[v]=i
    def at(s,name):
        s.old={};s.days=list(s.vs.get(name,()))
        for v in (sorted(s.vs,key=s.latest.get) if s.modern else s.vs):
            if v!=name:
                ds=s.vs[v];facts=assessed(ds,s.policy) if s.modern else compare(ds,False)
                s.old.update({k:x for k,x in facts.items() if x[0]!='unknown'})
        s._look();return s
    def _look(s):
        if s.modern:s.here=assessed(s.days,s.policy)
        else:s.here=compare(s.days[:len(s.days)//EVERY*EVERY],False)
    def lived(s,here,felt):
        s.days.append((here,felt))
        if len(s.days)%EVERY==0:s._look()
    def of(s,k):x=s.here.get(k);return x if x and x[0]!='unknown' else s.old.get(k) or x or ['unknown',0.0,0,0]
def without(events,individual_id,what,seqs):
    """how dear it would be, had those days not been"""
    from tukuyo_v977.whole_state import refold,dear,seen_otherwise
    return dear(refold(individual_id,events,seen_otherwise(events),set(seqs))).get(what,0.0)

# ----------------------------------------------------------------------------- in words
DOINGS={'約束':'約束を守ること','手伝い':'だれかを手伝うこと','たくわえ':'たくわえをふやしに行くこと','仲直り':'あやまりに行くこと','ひとり':'ひとりで歩くこと'};SKIES={'晴れ':'晴れの日','雨':'雨の日','くもり':'くもりの日','霧':'霧の日'}
SAW={'歌':'歌を聞きました','石':'きれいな石をひろいました','花':'花を見ました','灯り':'灯りを見ていました','風':'風にふかれていました','猫':'猫に会いました','笛':'笛の音を聞きました','古い木':'古い木の下にいました'}
def called(what,name=lambda x:x):return 'と、'.join(DOINGS.get(k) or SKIES.get(k) or (k if k in SAW or k in PLACES else name(k)) for k in what.split('×'))
def facts(events,what):
    """what is so of the days with it: [on how many days it was there, how many of them were better than its days usually were by then, whether the days
    after them were good for it, whether the days on which it left it aside were bad ones]"""
    from tukuyo_v977.whole_state import MET_FADES,MET_USED,together
    usual=0.0;xs=[];n=0;has=lambda ts:what in together(ts)
    for e in events:
        if e.get('law')!=MET:continue
        n+=1;v=e['valence'];x=0.0 if n==1 else max(-1.0,min(1.0,2*(v-usual)));usual+=max(MET_USED,1/n)*(v-usual);m=e['met'];xs.append((x,has(m['here'])-sum(map(has,m['else']))/len(m['else']),has(m['here'])))
    later=0.0;good=there=0;after=aside=0.0
    for x,w,here in reversed(xs):
        if here:there+=1;good+=x>0;after+=w*later*MET_FADES
        else:aside+=min(0.0,w)*x
        later=later*MET_FADES+x
    return [there,good,after>1e-9,aside>1e-9]
def before(events,villages):
    """[(village, what was there, how it felt)] of every day it lived, in the order it lived them"""
    at={}
    for name,e in (villages or {}).items():
        for f,n in [*(e.get('earlier') or ()),*((z['from'],z['lived']) for z in e['stays'])]:
            for k in range(f+1,f+n+1):at[k]=name
    return [(at.get(e['seq'],''),e['met']['here'],e['valence']) for e in events if e.get('law')==MET]
def world(what):
    """the parts of it that lay about: not what it did, nor with whom"""
    return [k for k in what.split('×') if k in SAW or k in PLACES or k in SKIES]
def _looked_before(events,villages,ds,modern,policy):
    """what it knows of them by looking at its own days: {'days': facts of each, 'found': {part: [what it found, how much, days with, days without, was it here]},
    'sure': [[village, thing, what it found, how much, days with, days without]]}"""
    b=before(events,villages);names=list(dict.fromkeys(v for v,_,_ in b))
    k=Knows(b,modern,policy).at((b[-1][0] if modern else names[-1]) if b else '')
    if not modern:k.here=compare(k.days,False)
    sure=[[v,t,*x] for v in names for t,x in (assessed(k.vs[v],policy) if modern else compare(k.vs[v],False)).items() if x[0] in ('because','worse')]
    return {**({'policy':policy,'current':b[-1][0] if b else ''} if modern else {}),'days':{d[0]:facts(events,d[0]) for d in ds},'found':{p:[*k.of(p),k.here.get(p,['unknown'])[0]!='unknown' or p not in k.old] for d in ds for p in world(d[0])},'sure':sure}
def looked(events,villages,ds,modern=True,policy=NOW):
    """what it knows of them by looking at its own days. Now (causes.compare): {'v', 'policy', 'days': facts of each, 'found': {part: what it holds of it, and
    whether it is of the village where it is ('here')}, 'sure': [[village, thing, what it holds of it]]}; before r56 as it looked then"""
    if not modern or policy not in OURS:return _looked_before(events,villages,ds,modern,policy)
    from . import causes
    b=before(events,villages);names=list(dict.fromkeys(x for x,_,_ in b));k=causes.Knows(b,policy);k.at(b[-1][0] if b else '');k.here=causes.compare(k.days,policy)      # when it is asked it looks at all of them
    sure=[[n,t,x] for n in names for t,x in causes.compare(k.vs[n],policy).items() if x['is'] in ('because','worse')]
    return {'v':2,'policy':policy,'current':b[-1][0] if b else '','days':{d[0]:facts(events,d[0]) for d in ds},'found':{p:{**k.about(p),'here':(q:=k.here.get(p,{'is':'unknown'}))['is']!='unknown' or 'shaky' in q or p not in k.old} for d in ds for p in world(d[0])},'sure':sure}
MOOD={('threat',1):'不安なとき',('valence',1):'うれしいとき',('valence',-1):'つらいとき',('arousal',1):'気持ちがたかぶっているとき',('trust',1):'人を信じているとき',('trust',-1):'人を信じられないとき'}
WHAT={'word':'約束','people':'人','self':'自分のこと','truth':'正直でいること'};HALF,MARK=0.5,0.2      # so far from at rest; so much more or less (log) is worth a word
def moods(soul):
    """what its heart does to what matters to it, so far from its usual mood as HALF: [[mood, which way, what, how much (log)]], the strongest first, four at most"""
    out=[]
    for q,x in (soul.get('stirs') or {}).items():
        m,k=q.split('/')
        for way in (1,-1):
            if (m,way) in MOOD and abs(x*HALF)>=MARK and (way==1 or m in ('valence','trust')):out.append([m,way,k,round(x*HALF*way,4)])
    return sorted(out,key=lambda r:(-abs(r[3]),r[0],-r[1],r[2]))[:4]
def say_moods(ms):
    return ['【気持ちと、わたし】',*(f"　{MOOD[m,way]}は、{WHAT[k]}を、いつもより{'大事にします' if x>0 else 'あとまわしにします'}。" for m,way,k,x in ms),'　これは、だれかに教わったのではなく、そういう日々のあとが、どうだったかで、そうなりました。たまたま、そうなっただけかもしれません。'] if ms else []
def _day_with(k):return SKIES[k] if k in SKIES else f'{k}にいた日' if k in PLACES else f'{k}がいた日' if k=='猫' else f'{k}があった日'
def _held(k,x):
    """what it holds of a thing now, how it was before, and that it may be another: in words"""
    w='' if x['here'] else '前の村で、';how=x['is'];turned=f"{w}{x['since']+1}日目ごろから、変わりました。それまでは、{_day_with(k)}は、{'いい日でした' if x['was']>=.05 else 'よくない日でした' if x['was']<=-.05 else 'ふつうの日でした'}。そのあとの日々で、" if 'since' in x else ''
    if turned:w=''
    if 'shaky' in x:return turned+f"{w}{_day_with(k)}は、{'いい日' if x['by']>0 else 'よくない日'}でしたが、このごろは、変わってきたかもしれません。まだ、分かりません。"
    if how=='unknown':return turned.removesuffix('そのあとの日々で、')+f"{k}のおかげか、たまたまかは、まだ、{'はっきりした差が見えなくて' if min(x['with'],x['without'])>=EACH else 'くらべられるほどの日がなくて'}、分かりません。"
    if how=='either':return turned+f"{w}{k}か、{'か、'.join(x['or'])}か、どちらかの{'おかげで、いい日になりました' if x['by']>0 else 'せいで、よくない日になりました'}。いつも、いっしょだったので、どちらなのかは、分かりません。"
    return turned+f"{w}同じことをした日どうしで、くらべました。{_day_with(k)}（{x['with']}日）は、そうでない日（{x['without']}日）"+('より、いい日でした。それのおかげだと思います。' if how=='because' else 'より、よくない日でした。' if how=='worse' else f'と、ほとんど変わりませんでした。{k}は、たまたま、そこにあっただけだと思います。')
def _say_now(ds,day,name,before,seen,village,then):
    out=[];now={d[0] for d in ds}
    for what,v,n,why in ds:
        n,good,after,aside=seen['days'][what];l=f"　{called(what,name)}。"+('いまも、大切です。' if before and what in before else 'だれかに言われたのではなく、気がついたら、大切になっていました。')
        l+=f"{'その2つがいっしょだった' if '×' in what else 'それがあった'}日は{n}日あって、"+(f'そのうち{good}日が、いつもよりいい日でした。' if 2*good>n else (f'いつもよりいい日だったのは{good}日だけです。' if good else 'いつもよりいい日は、ありませんでした。')+('でも、そのあとの日々が、よかったです。' if after else 'でも、それを選ばなかった日は、もっと、よくなかったです。' if aside else ''))
        if why:l+=f"そのあとの日々まで入れて、いちばん大きかったのは、{'と、'.join(day(k) for k in why)}です。"
        out.append(l);ps=world(what)
        out+=['　　→ '+_held(k,seen['found'][k]) for k in ps] or ['　　→ 何をするか、だれとするかは、この方法では、くらべられません。そのおかげかどうかは、分かりません。']
    gone=[k for k in before or () if k not in now]
    if gone:out.append(f"　前に話した、{'、'.join('「'+called(k,name)+'」' for k in gone)}は、いまは、いちばん大切なものには入っていません。")
    if out:out.insert(0,'【いつのまにか、大切になったもの】')
    if seen['sure']:out.append('【くらべて、分かったこと】')
    for v,k,x in seen['sure']:out.append(f"　{village(v)}{_day_with(k)}は、{'いい日' if x['is']=='because' else 'よくない日'}になります（同じことをした日どうしで、{x['with']}日と{x['without']}日を、くらべました"+(f"。{x['since']+1}日目ごろから、そうなりました" if 'since' in x else '')+'）。')
    if (then or {}).get('v')==2:                                  # what it told before of a village, and holds otherwise now
        for v,k,x in then['sure']:
            y=next((q for w,j,q in seen['sure'] if (w,j)==(v,k)),None)
            if y is None or y['is']!=x['is'] and 'since' not in y:out.append(f"　前に、{village(v)}{_day_with(k)}は、{'いい日' if x['is']=='because' else 'よくない日'}になると言いました。いまは、そうは言えません。")
    return out
def say(ds,day,name=lambda x:x,before=None,seen=None,village=lambda v:'',then=None):
    """lines about what is dear to it; day: {seq: its words for that day}; before: what was dear to it when it told last; seen: what it knows of them (looked)"""
    if seen and seen.get('v')==2:return _say_now(ds,day,name,before,seen,village,then)
    seen=seen or {'days':{},'found':{},'sure':[]};now={d[0] for d in ds};out=[]
    for what,v,n,why in ds:
        n,good,after,aside=seen['days'][what];l=f"　{called(what,name)}。"+('いまも、大切です。' if before and what in before else 'だれかに言われたのではなく、気がついたら、大切になっていました。')
        l+=f"{'その2つがいっしょだった' if '×' in what else 'それがあった'}日は{n}日あって、"+(f'そのうち{good}日が、いつもよりいい日でした。' if 2*good>n else (f'いつもよりいい日だったのは{good}日だけです。' if good else 'いつもよりいい日は、ありませんでした。')+('でも、そのあとの日々が、よかったです。' if after else 'でも、それを選ばなかった日は、もっと、よくなかったです。' if aside else ''))
        if why:l+=f"そのあとの日々まで入れて、いちばん大きかったのは、{'と、'.join(day(k) for k in why)}です。"
        out.append(l);ps=world(what)
        for k in ps:
            how,_,a,b,here=seen['found'][k];w='' if here else '前の村で、'
            out.append('　　→ '+(f'{w}同じことをした日どうしで、くらべました。{_day_with(k)}（{a}日）は、そうでない日（{b}日）'+('より、いい日でした。それのおかげだと思います。' if how=='because' else 'より、よくない日でした。' if how=='worse' else 'と、ほとんど変わりませんでした。'+f'{k}は、たまたま、そこにあっただけだと思います。') if how!='unknown' else f'{k}のおかげか、たまたまかは、まだ、くらべられるほどの日がなくて、分かりません。'))
        if not ps:out.append('　　→ 何をするか、だれとするかは、この方法では、くらべられません。そのおかげかどうかは、分かりません。')
    gone=[k for k in before or () if k not in now]
    if gone:out.append(f"　前に話した、{'、'.join('「'+called(k,name)+'」' for k in gone)}は、いまは、いちばん大切なものには入っていません。")
    if out:out.insert(0,'【いつのまにか、大切になったもの】')
    if seen['sure']:out.append('【くらべて、分かったこと】')
    for v,k,how,_,a,b in seen['sure']:out.append(f"　{village(v)}{_day_with(k)}は、{'いい日' if how=='because' else 'よくない日'}になります（同じことをした日どうしで、{a}日と{b}日を、くらべました）。")
    return out
