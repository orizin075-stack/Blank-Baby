"""Finding out by itself, or asking (r42; evidence_gen4/EXPLORING_R42_2026-12-26.md).

Somewhere where nobody tells it what to do and what is right changes unannounced (worlds.py), the child makes a picture of the world of what
it lives, and does what the picture says is best:

  the world   (world) how often what comes of a right way is this much, and of a wrong one, and how often what is right changes: learned
              from its own outcomes only. At birth it knows no more than that more is better and that things may change
  a situation (sign) how likely each way is the right one: seen, from what it lived itself; held, with what it was told, too
  a goal      nobody gives it one. A situation it does not know yet, or where what it was sure of does not hold any more (missed), is one of
              its own, until it is sure again (found). What it finds by itself is a discovery, what it was told a lesson

Before it takes a way it may ask somebody. What that is worth is what it could do better knowing, for as long as its own tries would take to
tell; what they say is worth as much as it trusts them. That is where the soul comes in:

  whom it asks, and how far it goes by it   trust in them here, and at large before it knows them here; less while it is uneasy (heart)
  whether it asks at all                    asking costs a child that likes to do things itself more (autonomy)
  how soon it thinks that things changed    wariness

and the other way round: once it has seen for itself what was right, who told it so has helped, who told it otherwise was wrong (trust,
doubt and scars, as with lessons). What somebody says never counts as seen, so nobody's word proves itself. How somebody is when they go
along with it (PLAY) is kept apart from how they are in lessons: honesty in a game proves no lesson, lies warn there too (trusting.py).

  changed or wrong   what it was sure of does not hold: had it changed, or had it been wrong from the start? Told by all it has lived there
                     since (looking back over the whole of it); if it had been wrong, the discovery was none and is looked at again (r41)

Pure functions over one state that can be written as JSON; the same life replays exactly.
"""
from __future__ import annotations

SURE,ASKING,LASTS,OUTCOMES,KEPT,DAY=0.9,2,2.0,9,200,50               # sure from; what asking costs; for how many visits knowing sooner pays; outcomes 0..8 of a task of size 1; what it keeps of a situation to look back on; how often it does
MISSED=0.5;WAITS,AGAIN,NOT_SO=20,8,2.0;LUCK=3.5;PRIOR,AT_BIRTH,HELD=1.0,0.3,100.0
RIGHT,WRONG=[(o+1)/OUTCOMES for o in range(OUTCOMES)],[(OUTCOMES-o)/OUTCOMES for o in range(OUTCOMES)];CHANGES,VISITS=1.0,100.0      # at birth: more is better, and things may change
def new(ways):return {'ways':ways,'right':list(RIGHT),'wrong':list(WRONG),'changes':CHANGES,'visits':VISITS,'lived':0,'signs':{},'found':[],'asked':{}}

def _norm(b):t=sum(b);return [x/t for x in b]
def _top(b):return max(range(len(b)),key=lambda i:(b[i],-i))
def _mean(h):return sum(o*x for o,x in enumerate(h))/sum(h)
def _drift(b,h):n=len(b);return [(1-h)*x+h*(1-x)/(n-1) for x in b]
def _told(b,a,r):n=len(b);return _norm([x*(r if i==a else (1-r)/(n-1)) for i,x in enumerate(b)])
def _seen(b,way,o,w):return _norm([x*y for x,y in zip(b,_tells(w,way,o))])

def _tells(w,way,o):
    """how well what came of it fits each way being the right one; o: what came of the way it took, or a list of what every way would have given"""
    r,g=sum(w['right']),sum(w['wrong'])
    if type(o) is list:return [w['right'][x]/r for x in o]      # one event seen from all sides: it is told once
    return [w['right'][o]/r if i==way else w['wrong'][o]/g for i in range(w['ways'])]

def _beyond_luck(w,b,o):
    """how much better than chance (natural log) it had foreseen this, where it sees what every way would have given: the same outcomes come to the ways in turn"""
    import math
    n=len(o);p=sum(b[i]*w['right'][o[i]] for i in range(n))/sum(w['right'][x] for x in o);return math.log(n*p)

def often(w,wariness=0.5):
    """how often what is right changes, as far as it has seen; a wary one thinks of it sooner"""
    return min(0.2,w['changes']/w['visits']*(0.5+wariness))

PLAY='play:'
def believes(soul,threat,who,here,ways):
    """how likely what they say is right (chance: 1/ways): how it trusts them, and more and more how they were when they went along with it (PLAY),
    in other places and in this one"""
    from tukuyo_v977.whole_state import trust_record,domain_trust_record
    t=trust_record(soul,who);p=PLAY+who;n=lambda r:r['held']+r['failed'] if r else 0.0
    for m,x in ((n((soul.get('trust') or {}).get(p)),trust_record(soul,p)),(n(((soul.get('trust_domain') or {}).get(p) or {}).get(here)),domain_trust_record(soul,p,here))):t=(2*t+m*x)/(2+m)
    odds=max((o for r in (who,p) if (o:=(soul.get('turned') or {}).get(r)) is not None),default=None);t*=1/(1+odds) if odds is not None else 1.0          # in doubt (soul law 8): as sure as it is that they have not changed
    return max(1/ways,t*(1-threat/2))

def situation(w,sign,wariness=0.5):
    """what it holds of this situation now, one visit later"""
    n=w['ways'];s=w['signs'].setdefault(sign,{'seen':[1/n]*n,'held':[1/n]*n,'open':[],'sure':None,'goal':{'why':'unknown','since':0},'log':[],'visits':0});h=often(w,wariness)
    s['seen'],s['held']=_drift(s['seen'],h),_drift(s['held'],h);s['visits']+=1;return s

def worth_asking(w,s,size,people,autonomy=0.5):
    """[(what asking them is worth, name, how likely they are right)], the most worth first; people: {name: how likely}. Not somebody who
    has just said something of it, nor one whose last word on it looks wrong by what it has seen since: the less it believes them, the sooner"""
    better=max(0.0,_mean(w['right'])-_mean(w['wrong']))*size*LASTS;b=s['held'];n=w['ways'];out=[]
    for who,r in people.items():
        if r<=1/n+1e-9 or any(x[0]==who and (s['visits']-x[2]<AGAIN or s['seen'][x[1]]<NOT_SO*(1-r)/n) for x in s['open']):continue
        after=sum(max(b[i]*(r if i==a else (1-r)/(n-1)) for i in range(n)) for a in range(n));v=better*(after-max(b))-ASKING*(0.5+autonomy)
        if v>0:out.append((round(v,6),who,r))
    return sorted(out,key=lambda x:(-x[0],x[1]))

def hear(w,s,who,way,r):
    """they say this way is right"""
    s['held']=_told(s['held'],way,r);s['open'].append([who,way,s['visits']]);w['asked'][who]=w['asked'].get(who,0)+1

def choose(s):return _top(s['held'])

def _back(w,log):
    """looking back over all it has lived in a situation: [how likely each way was the right one then], how many changes there were, how it stands now"""
    n=w['ways'];h=often(w);L=[_tells(w,way,o) for _,way,o in log];f=[];b=[1/n]*n
    for l in L:b=_norm([x*y for x,y in zip(_drift(b,h),l)]);f.append(b)
    out=[f[-1]];c=0.0;b=[1.0]*n
    for t in range(len(L)-2,-1,-1):
        z=[x*y for x,y in zip(L[t+1],b)];k=sum(z);b=[(1-h)*x+h*(k-x)/(n-1) for x in z];m=sum(b);b=[x/m for x in b]
        stay=sum(f[t][i]*(1-h)*z[i] for i in range(n));move=sum(f[t][i]*h/(n-1)*(k-z[i]) for i in range(n));c+=move/(stay+move);out.append(_norm([x*y for x,y in zip(f[t],b)]))
    return out[::-1],c,f[-1]

TELLS=[x/20 for x in range(2,15)]                                 # how much what came of it tells of the way: tried ones
def _picture(w,all_,tell):
    """what comes of anything here (all_), and that more of it is better by so much (tell): the two sides of one picture, so that who has only seen the right ways has an idea of the wrong ones"""
    import math
    R=[x*math.exp(tell*o) for o,x in enumerate(all_)];G=[x*math.exp(-tell*o) for o,x in enumerate(all_)];r,g=sum(R),sum(G);w['right'],w['wrong']=[round(10*x/r,6) for x in R],[round(10*x/g,6) for x in G]

def reflect(w):
    """at the end of a day: its picture of the world made anew from all it has lived, each situation told by what came before and after"""
    import math
    all_=[PRIOR]*OUTCOMES
    for s in w['signs'].values():
        for _,_,o in s['log']:
            for x in o if type(o) is list else (o,):all_[x]+=1
    for _ in range(3):
        c,v=CHANGES,VISITS;R=[0.0]*OUTCOMES;G=[0.0]*OUTCOMES
        for s in w['signs'].values():
            if len(s['log'])<2:continue
            z,k,_=_back(w,s['log']);c+=k;v+=len(z)
            for (_,way,o),q in zip(s['log'],z):
                for i,x in enumerate(o) if type(o) is list else ((way,o),):R[x]+=q[i];G[x]+=1-q[i]
        def fits(t):
            a=[x*math.exp(t*o) for o,x in enumerate(all_)];b=[x*math.exp(-t*o) for o,x in enumerate(all_)];la,lb=math.log(sum(a)),math.log(sum(b))
            return sum(r*(math.log(x)-la)+g*(math.log(y)-lb) for r,g,x,y in zip(R,G,a,b))-HELD*(t-AT_BIRTH)**2
        w['tells']=max(TELLS,key=fits);_picture(w,all_,w['tells']);w.update(changes=round(c,6),visits=round(v,6))
    for s in w['signs'].values():
        if s['log']:now=_back(w,s['log'])[2];s['held']=_norm([h*x/max(o,1e-9)+1e-9 for h,x,o in zip(s['held'],now,s['seen'])]);s['seen']=now

def look_back(w,s):
    """had what it was sure of been right when it became sure? how likely, by all it has lived there since: 0 to 1"""
    z=_back(w,s['log'])[0];k=next((i for i,x in enumerate(s['log']) if x[0]>=s['sure_at']),None);return 1.0 if k is None else z[k][s['sure']]

def lives(w,s,sign,way,o,here,seq):
    """what came of it (o: 0..8 for a task of size 1); returns what the soul lives of it: [(kind, valence, importance, theme, relation, about)]"""
    o=[max(0,min(OUTCOMES-1,int(x))) for x in o] if type(o) is list else max(0,min(OUTCOMES-1,int(o)));open_=type(o) is list
    if open_:w['luck']=max(0.0,w.get('luck',0.0)+_beyond_luck(w,s['seen'],o))
    s['held']=_seen(s['held'],way,o,w);s['seen']=_seen(s['seen'],way,o,w);b=s['seen'];out=[]
    s['log']=(s['log']+[[s['visits'],way,o]])[-KEPT:];w['lived']+=1
    if s['sure'] is not None and b[s['sure']]<MISSED and s['goal'] is None:s['goal']={'why':'missed','since':s['visits']}
    top=_top(b)
    if b[top]>=SURE and (not open_ or w['luck']>=LUCK):
        if s['sure']!=top:
            was=None
            if s['sure'] is not None:
                was=round(look_back(w,s),4);f=next(x for x in reversed(w['found']) if x['sign']==sign and not x.get('over'));f['over']='changed' if was>=0.5 else 'wrong';f['was_right']=was
            by=[x[0] for x in s['open'] if x[1]==top];w['found'].append({'n':len(w['found'])+1,'sign':sign,'way':top,'at':seq,'why':(s['goal'] or {'why':'missed'})['why'],**({'told_by':by} if by else {})});about=[f"x:{here}:{len(w['found'])}"]
            out.append(('learning',0.3,0.2,f'g4:explored/{here}',by[0],about) if by else ('discovery',0.4,0.25,f'g4:explored/{here}','',about));s['sure_at']=s['visits']
        s['sure']=top;s['goal']=None
        for who,a,_ in s['open']:out.append(('parent_help',0.4,0.2,'g4:explored@'+here,who,None) if a==top else ('parent_error',-0.3,0.2,'g4:explored@'+here,who,None))
        s['open']=[]
    else:s['open']=[x for x in s['open'] if s['visits']-x[2]<WAITS]                                       # it never got to know: nobody is judged for it
    if w['lived']%DAY==0:reflect(w)
    return out
