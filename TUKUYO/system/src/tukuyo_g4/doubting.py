"""What it learned before from a teacher it caught (r40; evidence_gen4/DOUBTS_AGAIN_R40_2026-12-25.md).

Up to r39 it stopped learning what cannot be from one who insists on it (sense.py), and kept all they had taught it before: a
lesson once learned was never asked of anybody else. Now, once a teacher has insisted on something odd (noticed), it doubts
what it learned on their word alone:

  far-fetched  the calculation it was taught goes neither with the units (strain: how far-fetched the units are under which it makes
               sense; where it cannot make the units out at all, that says nothing) nor with the words (SHARES: how often, in the
               problems it reads by itself with these words, a calculation of this shape was right). Such a lesson it puts aside:
               it does not use it, and does not learn it from them again. From one it has caught it learns no more of these. Of a
               teacher never caught nothing is doubted: one true lesson in twenty-five looks far-fetched, too
  asked        when somebody else teaches it, what the one it caught had taught it nothing about is open again (reopen), and it asks
               about the lessons of one who failed it (failed), the most doubtful first, answers only, among the other questions;
               and about the SPOT most doubtful of one who never did. Only from one it believes in that ask
  weighed      the same answer: the lesson is confirmed. Another: it cannot know who is right. It looks which of the two
               calculations is the more natural to it (gap), adds up what all that these two said differently says (tally), and
               takes the word of the one it speaks for clearly: the lesson is given up and can be learned from the new teacher,
               or it is kept, and it is the new one who was wrong. Nobody is given up before it has asked about all they
               taught, nor easily for the word of one who agrees with less than half of it; but one it caught is, unless
               theirs is clearly the more natural. Until then all stays as it is (disputed), and it says so

SHARES is made by tools/doubting_study.py --part learn from the problems sense.py learned from, each by its own reading: what a
teacher says never enters it, and living adds nothing to it yet.
"""
from __future__ import annotations
import itertools,math,re
from fractions import Fraction

IN_DOUBT='doubted';ALONG,ALONE=2,3                                 # asked of another teacher along with a wish, and when there is none
STRAINED,LOST,RARE=2,9,-1.0                                       # far-fetched: units as strained as this, but not so that it cannot make them out, and words that speak against it as much
GAP=3.0                                                           # so much more natural one of two calculations has to be, or all of them together
SPOT=3                                                            # lessons of one who never failed it that somebody else is asked about, too
_R=lambda s:re.compile(s,re.I)
WORDS={'left':_R(r'\bleft\b|\bremain|\bstill\b|残り|のこり|のこって|あと何'),'all':_R(r'\ball\b|\btotal\b|altogether|全部|ぜんぶ|合わせ|あわせ|みんなで'),
 'each':_R(r'\beach\b|\bevery\b|\bper\b|ずつ|1人分|1つに|1箱に|に\d+[^\d]{1,3}入'),'more':_R(r'\bmore\b|\bfewer\b|\bless\b|多い|少ない|年下|年上|より'),
 'share':_R(r'equal|\bshared?\b|split|divide|同じ数ずつ|分け'),'need':_R(r'\bneeds?\b|たりません|たりない|買うには|あと何円'),
 'gave':_R(r'\bgave\b|\bate\b|\blost\b|\bsold\b|\bused\b|\bspent\b|あげ|食べ|使|おりて|おりました|くば|のみ|かし出|へり|切り取'),
 'got':_R(r'\bbought\b|\bgot\b|\bfound\b|\bgave (?:him|her)|もらい|のってき|かえって|買|ふえ|生まれ'),'times':_R(r'\btimes\b|\btwice\b|倍|ばい'),
 'cost':_R(r'\$|cost|dollars?|円|代金')}

# ------------------------------------------------------------------ does the calculation go with the words, and with the units?
def shape(tree):
    """the calculation without which amount is which: 'a - b*c' -> '(x-(x*x))'"""
    if isinstance(tree,int):return 'x'
    op,a,b=tree;x,y=shape(a),shape(b)
    if op in '+*':x,y=sorted((x,y))
    return f'({x}{op}{y})'

def words_of(text):
    from .sense import one_thing
    return [k for k,rx in WORDS.items() if rx.search(text)]+(['one thing'] if one_thing(text) else [])

def _values(text):
    from .numbers import find
    return [Fraction(n.value) for n in find(text) if n.value is not None]

def _calculations(v,answer):
    """those over all amounts that are not 1 that give the answer; else over fewer"""
    from .taught import _expressions,_val,MAX_AMOUNTS
    ids=[i for i,x in enumerate(v) if x!=1] or list(range(len(v)))
    for k in range(min(MAX_AMOUNTS,len(ids)),0,-1):
        out=[t for u in itertools.combinations(ids,k) for _,t in _expressions(k) if _val(t,[v[i] for i in u])==answer]
        if out:return out
    return []

def learn(problems):
    """[(text, the answer it found by itself)] -> {'word how-many-amounts': {shape: how often}}; an answer that several calculations give counts for each in part"""
    out={}
    for text,answer in problems:
        v=_values(text);ts=_calculations(v,Fraction(str(answer))) if 2<=len(v)<=5 else [];n=min(4,sum(x!=1 for x in v))
        for t in ts:
            for w in ('any',*words_of(text)):q=out.setdefault(f'{w} {n}',{});k=shape(t);q[k]=q.get(k,0)+Fraction(1,len(ts))
    return {w:{k:round(float(x),2) for k,x in sorted(q.items(),key=lambda kv:(-kv[1],kv[0])) if x>=Fraction(1,20)} for w,q in sorted(out.items())}

def words_say(text,tree,n,table=None):
    """does a calculation of this shape over n amounts come more or less often with these words than it does at all? (twice the mean of what
    each word says, a log ratio; 0: they say nothing). The mean, since the words of one problem say much the same"""
    t=SHARES if table is None else table;s=shape(tree);every=t.get(f'any {n}') or {};base=(every.get(s,0)+.5)/(sum(every.values())+.5*max(20,len(every)));ls=[]
    for w in words_of(text):q=t.get(f'{w} {n}') or {};ls.append(math.log((q.get(s,0)+3*base)/(sum(q.values())+3)/base))
    return round(2*sum(ls)/len(ls),3) if ls else 0.0

def strain(examples):
    """how far-fetched the units are under which the calculation of these examples makes sense: 0 as they stand; 99 none; None when no way of reading is found"""
    from .taught import induce,_dims,Refused
    seen=[]
    try:induce(examples,seen)
    except Refused:
        if not seen:return None
    tree,own,asked=seen[0];things=[x for x in dict.fromkeys([asked,*own]) if x];best=99
    d=lambda u:() if u is None else tuple(sorted(([(u[0],1)] if u[0] else [])+([(u[1],-1)] if u[1] else []),key=repr))
    ways=[([((o,None),0)] if o else [])+[((o,p),1) for p in [*things,'one'] if o and p!=o]+[((x,None),3) for x in things if x!=o]+[((x,p),4) for x in things for p in things if x!=p and x!=o]+[(None,5)] for o in own]
    goals=([((asked,None),0)]+[((asked,p),1) for p in things if p!=asked]) if asked else [((x,None),1) for x in things]+[((x,p),2) for x in things for p in things if x!=p]+[(None,6)]
    for take in itertools.product(*ways):
        c=sum(x for _,x in take)
        if c>=best:continue
        r=_dims(tree,[d(u) for u,_ in take])
        if r is not None:best=min([best]+[c+k for g,k in goals if d(g)==r])
    return best

def _as_examples(text,use,tree):
    """a lesson it only has the calculation of, as three examples of its own making"""
    from . import making as M
    p=M.Problem(text);v0=[x for x in p.values];a=M.sensible(tree,[v0[i] for i in use]);out=[{'text':p.text,'answer':str(a)}] if a is not None else [];taken={tuple(v0)}
    for k in range(3-len(out)):
        v=M.pick(p,[(tuple(use),tree)],M._rng('doubt',p.text,k),taken)
        if v is None or M.sensible(tree,[v[i] for i in use]) is None:return None
        taken.add(tuple(v));out.append({'text':M.write(p,v,M.words(p,0,k)),'answer':str(M.sensible(tree,[v[i] for i in use]))})
    return out


def weigh(text,examples=None,form=None):
    """{'units', 'words'} of a lesson: its examples [{'text','answer'}] with the problem itself first, or the form it was learned as; None when it cannot tell"""
    from .taught import induce,fitting,_tree,Refused
    if form is not None:use,tree=form['use'],_tree(form['tree']);examples=_as_examples(text,use,tree)
    if not examples:return None
    if form is None:
        try:examples=fitting(examples);f=induce(examples)      # r45: without one that is put another way
        except Refused:return None
        use,tree=f['use'],_tree(f['tree'])
    u=strain(examples);return None if u is None else {'units':u,'words':words_say(text,tree,len(use))}

def far_fetched(z):return bool(z) and STRAINED<=z['units']<LOST and z['words']<RARE

def unnatural(z):return (4 if z['units']>=LOST else z['units'])-.7*z['words']

def of_answer(text,answer):
    """the weights of the most natural calculation that gives this answer to this problem; None: none does; {}: it cannot weigh those that do"""
    from . import making as M
    try:p=M.Problem(text);ways=M.meanings(p,[(p.values,Fraction(str(answer)))])
    except (ValueError,ZeroDivisionError):return None
    return min((z for u,t in ways[:12] if (z:=weigh(text,form={'use':list(u),'tree':t}))),key=unnatural,default={}) if ways else None

def gap(text,z,said,of=of_answer):
    """how much more natural what somebody else says is than the lesson with these weights; below 0: less"""
    y=of(text,said) if z else {}
    return round(-2*GAP if y is None else 0.0 if not y else max(-2*GAP,min(2*GAP,unnatural(z)-unnatural(y))),3)

def far_lesson(text,answer,examples):
    """what heard asks of a lesson by one it has caught: the weights when it is far-fetched, else None"""
    z=weigh(text,[{'text':' '.join(text.split()),'answer':str(answer)},*examples]) if len(examples)>1 else None;return z if far_fetched(z) else None

# ------------------------------------------------------------------ whom, and what
def _mine(e,teacher):
    """is this a lesson it has on this teacher's word alone? (the turn, or None)"""
    q=e.get('wish') or {};t=(q.get('turns') or [{}])[-1];return t if t.get('alone') and t.get('to')==[teacher] and q.get('came')=='learned' and e.get('grown') and not q.get('confirmed') else None

def noticed(entries,teacher):
    """have they insisted on something odd (sense.py)?"""
    from .ahead import odd
    return any(odd(e,teacher)>1 for e in entries.values())

def failed(entries,soul,teacher):
    """is there a reason to ask somebody else about what they taught? they insisted on something odd, said two things twice, or it does not trust them (any more)"""
    from tukuyo_v977.whole_state import TRUSTED
    from tukuyo_v1022.lesson_outcome import relation
    from .ahead import differed
    from .trusting import lesson_trust
    r=relation(teacher);return noticed(entries,teacher) or any(differed(e,teacher)>1 for e in entries.values()) or lesson_trust(soul,r)<TRUSTED or r in (soul.get('doubts') or {}) or any(x.get('kind')=='betrayal' and x.get('relation')==r for x in soul.get('scars') or [])

def lessons(entries,teacher):
    """what it has on this teacher's word alone and has not decided about yet (put_aside): [id]. Not what they taught it once more after
    somebody let it go (wish.once_more): that they say is right"""
    return [i for i,e in entries.items() if _mine(e,teacher) and 'held' not in e['wish'] and not any(t.get('let_go') for t in e['wish']['turns'])]

def anew(q):
    """a lesson was learned again: what it thought of the one before says nothing about this one"""
    for k in ('weighed','held','confirmed'):q.pop(k,None)

def put_aside(entries,teacher,weights):
    """what of it is far-fetched is not used any more ({id: weights}); returns the readers to take back"""
    out=[]
    for i,z in weights.items():
        q=entries[i]['wish'];q['weighed']=z
        if not far_fetched(z):q['held']=True;continue
        t=q['turns'][-1];out.append(q.pop('reader',None));t['doubted']=True;q['doubt']={'of':teacher,'answer':(q['said'].get(teacher) or {}).get('answer')};q['came']=IN_DOUBT;q['said']={}
    return out

def _said(entries,new):
    """every lesson of others this teacher was asked about, in their order: [(the check, its turn)]"""
    return sorted(((x,t) for e in entries.values() for t in [*((e.get('wish') or {}).get('turns') or []),*((e.get('wish') or {}).get('reviews') or [])] if t.get('to')==[new] for x in t.get('checks') or []),key=lambda xt:xt[1]['seq'])

def tally(entries,old,new):
    """what all they said differently says, taken together: above GAP for the new one, below -GAP for the old one"""
    return round(sum(x['gap'] for x,_ in _said(entries,new) if x['of']==old and x.get('same') is False),3)

def checks(entries,soul,teacher,n,weigh=lambda i:None):
    """the lessons of others to ask this teacher about, the most doubtful first: [{'id','text','was','of'}]: all of one who failed it, or of
    whom this teacher said something else; of any other SPOT; none any more when it is this teacher who was wrong. weigh(id): the weights of
    a lesson not weighed yet (kept with it)"""
    if noticed(entries,teacher):return []
    said=_said(entries,teacher);done={x['id'] for x,_ in said if 'same' in x or x.get('not_known')};who={}
    for i,e in entries.items():
        t=(e.get('wish') or {}).get('turns') or [];a=t[-1]['to'][0] if t and len(t[-1].get('to') or [])==1 else None
        if a in (None,teacher) or i in done or not _mine(e,a):continue
        q=e['wish']
        if 'weighed' not in q:q['weighed']=weigh(i)
        z=q['weighed'] or {};who.setdefault(a,[]).append((not far_fetched(z),-(unnatural(z) if z else 0),t[-1]['seq'],i,a))
    rows=[]
    for a,x in who.items():
        if tally(entries,a,teacher)<-2*GAP and not noticed(entries,a):continue
        mine=[c for c,_ in said if c['of']==a];every=failed(entries,soul,a) or any(c.get('same') is False for c in mine)
        rows+=sorted(x)[:None if every else max(0,SPOT-len(mine))]
    return [{'id':i,'text':entries[i]['text'],'was':entries[i]['wish']['said'][a]['answer'],'of':a} for *_,i,a in sorted(rows)[:n]]

def reopen(entries,soul,teacher):
    """what it let be on the word of one who failed it - their examples taught it nothing, or it cannot be told, they said - it can ask this teacher about. The ids"""
    out=[];who={}
    for i,e in entries.items():
        q=e.get('wish') or {};t=(q.get('turns') or [{}])[-1];a=t['to'][0] if len(t.get('to') or [])==1 else None
        if a in (None,teacher) or e.get('grown') or q.get('came') not in ('not_learned','cannot_be_told'):continue
        if a not in who:who[a]=failed(entries,soul,a)
        if who[a]:q.update(came=IN_DOUBT,said={},doubt={'of':a,'answer':None});out.append(i)
    return out

def judged(entries,soul,turn,believed,of=of_answer):
    """what this teacher said to the lessons of others, where it believes them in this ask: (confirmed ids, given up ids, what the soul
    lives of it). Kept in the turn and with the lessons. of(text, answer): the weights of an answer"""
    from .self_code import _same
    from .topics import topic,theme
    from tukuyo_v1022.lesson_outcome import relation
    same=[];other=[];lived=[];me=turn['to'][0];th=lambda e:theme('g4:asked',topic(e['text']))+'@'+str(e['wish']['turns'][-1]['kind'])
    for x in turn.get('checks') or []:
        e=entries.get(x['id'])
        if e is None or not believed or not _mine(e,x['of']):continue
        if x.get('said') is None:x['not_known']=True;continue
        x['same']=bool(_same(x['said'],x['was']))
        if x['same']:e['wish']['confirmed']={'by':me,'seq':turn['seq']};same.append(x['id']);lived.append(('parent_help',0.4,0.2,th(e),relation(x['of'])))
        else:x['gap']=gap(e['text'],e['wish'].get('weighed'),x['said'],of);x['disputed']=True
    said=[x for x,_ in _said(entries,me)];said+=[x for x in turn.get('checks') or [] if not any(x is y for y in said)]      # a review is in the record only when it is over
    for old in dict.fromkeys(x['of'] for x in said if x.get('disputed')):
        mine=[x for x in said if x['of']==old];all_=round(sum(x['gap'] for x in mine if x.get('same') is False),3);asked={x['id'] for x in mine if 'same' in x or x.get('not_known')}
        done=not any(i not in asked and _mine(e,old) for i,e in entries.items());agree=sum(x.get('same') is True for x in mine)>=sum(x.get('same') is False for x in mine)
        # it asks first what is most doubtful to it, and some of that is true: so nobody is given up before it has asked about all they
        # taught, nor easily for the word of one who agrees with less than half of it - but for one it caught, whose word has little left to lose
        if noticed(entries,old):new=all_>=-GAP or done and agree;kept=done and not new
        else:new=done and all_>(GAP if agree else 3*GAP);kept=all_<-2*GAP or done and all_<-GAP
        if not new and not kept:continue                           # it cannot tell, or not yet
        for x in mine:
            if not x.get('disputed'):continue
            e=entries[x['id']]
            x.pop('disputed');x['decided']=turn['seq']
            if new:other.append(x['id']);lived.append(('parent_error',-0.3,0.2,th(e),relation(old)))
            else:x['kept']=True;e['wish']['confirmed']={'against':me,'seq':turn['seq']};lived.append(('parent_error',-0.3,0.2,th(e),relation(me)))
    return same,other,lived

def came_of(entries,turn):
    """what this ask showed about the lessons of others: those asked about now, and those it could tell about only now: [{'text','was','said','of','same', 'disputed', 'kept'}]"""
    said=[x for x,_ in _said(entries,turn['to'][0])];now=[x for x in turn.get('checks') or [] if 'same' in x];now+=[x for x in said if x.get('decided')==turn['seq'] and not any(x is y for y in now)]
    return [{k:x[k] for k in ('text','was','said','of','same','disputed','kept') if k in x} for x in now]

def give_up(entries,ids,by):
    """another teacher it believes says otherwise: these are not used, and open to all but the one who taught them; returns the readers to take back"""
    out=[]
    for i in ids:
        q=entries[i]['wish'];t=q['turns'][-1];of=t['to'][0];out.append(q.pop('reader',None));t['doubted']=True;q['doubt']={'of':of,'answer':(q['said'].get(of) or {}).get('answer'),'by':by};q['came']=IN_DOUBT;q['said']={}
    return out

def settled(e,teacher,what):
    """somebody else taught what it had doubted: the experience of the first teacher, once, or []"""
    from .self_code import _same
    from .topics import topic,theme
    from tukuyo_v1022.lesson_outcome import relation
    d=(e.get('wish') or {}).get('doubt')
    if not d or d.get('settled') or d['of']==teacher or d.get('answer') is None or what is None:return []
    d['settled']={'by':teacher,'same':bool(_same(what,d['answer']))}
    if d.get('by'):return []                                      # lived when the other answer was heard
    return [(('parent_help',0.4,0.2) if d['settled']['same'] else ('parent_error',-0.3,0.2))+(theme('g4:asked',topic(e['text']))+'@'+str(e['wish']['turns'][-1]['kind']),relation(d['of']))]

def alone(entries,soul,teacher,need,weigh=lambda i:None):
    """nothing to wish for, but lessons of others to ask this teacher about: (how many it knows go along, the checks), or None"""
    from tukuyo_v977.whole_state import TRUSTED
    from tukuyo_v1022.lesson_outcome import relation
    from .trusting import standing,NEED,lesson_trust
    s=standing(entries,teacher)
    if s['asked'] and lesson_trust(soul,relation(teacher))<TRUSTED:return None      # it does not believe them: nothing would come of it
    now=checks(entries,soul,teacher,ALONE,weigh);return (min(NEED,max(1,need-s['row'])),now) if now else None

SHARES={
 'all 2':{'(x+x)':241.5, '(x*x)':91.5, '(x/x)':1},
 'all 3':{'((x+x)+x)':62.5, '((x*x)+x)':42, '(x+x)':2, '((x*x)-x)':1.5},
 'all 4':{'(((x-x)*x)+x)':0.33, '((x+x)*(x-x))':0.17, '((x+x)/(x-x))':0.17, '((x/(x-x))+x)':0.17, '(x-(x/(x-x)))':0.17},
 'any 2':{'(x+x)':396.5, '(x-x)':285, '(x*x)':250.5, '(x/x)':151},
 'any 3':{'((x-x)-x)':105, '((x-x)+x)':91.4, '((x+x)+x)':67.67, '((x*x)+x)':45, '((x*x)-x)':28.7, '((x/x)*x)':7.23, '(x+x)':6, '(x-x)':3, '(x-(x/x))':1.83, '((x*x)/x)':1.67, '((x-x)*x)':1.67, '(x-(x*x))':1.67, '((x+x)/x)':1.5, '((x/x)+x)':1.5, '(x/(x-x))':0.83, '((x*x)*x)':0.5, '((x+x)*x)':0.5, '((x/x)-x)':0.33},
 'any 4':{'(((x/x)+x)*x)':0.75, '((x+x)*(x-x))':0.67, '(((x-x)+x)*x)':0.5, '(((x*x)-x)*x)':0.42, '(((x/x)*x)+x)':0.38, '(((x*x)+x)+x)':0.33, '(((x-x)*x)+x)':0.33, '((x*x)+(x*x))':0.33, '((x*x)+(x-x))':0.33, '(((x+x)*x)+x)':0.25, '((x+x)*(x/x))':0.25, '((x/(x+x))*x)':0.25, '(((x+x)*x)-x)':0.17, '((x+x)/(x-x))':0.17, '((x/(x-x))+x)':0.17, '(x-(x/(x-x)))':0.17, '(((x*x)/x)+x)':0.12, '(((x+x)-x)+x)':0.12, '(((x-x)+x)+x)':0.12, '(((x*x)*x)+x)':0.08, '((x*x)+(x+x))':0.08},
 'cost 2':{'(x*x)':62, '(x/x)':22, '(x-x)':11, '(x+x)':6},
 'cost 3':{'((x-x)-x)':41.5, '((x*x)+x)':3, '(x-(x*x))':1.67, '((x*x)-x)':1.17, '((x+x)/x)':0.5, '((x/x)*x)':0.5, '((x/x)-x)':0.33, '(x-(x/x))':0.33},
 'cost 4':{'(((x*x)-x)*x)':0.42, '(((x/x)+x)*x)':0.42, '((x*x)+(x*x))':0.33, '(((x+x)*x)+x)':0.25, '((x/(x+x))*x)':0.25, '(((x+x)*x)-x)':0.17, '(((x*x)*x)+x)':0.08, '((x*x)+(x+x))':0.08},
 'each 2':{'(x/x)':121, '(x*x)':105},
 'each 3':{'((x*x)+x)':42, '((x*x)-x)':25.33, '((x+x)/x)':1.5, '((x-x)*x)':1, '((x/x)+x)':1, '(x/(x-x))':0.83, '((x*x)*x)':0.5, '((x+x)*x)':0.5, '((x+x)+x)':0.5, '(x-(x*x))':0.5, '((x*x)/x)':0.33},
 'gave 2':{'(x-x)':132, '(x+x)':42, '(x*x)':11, '(x/x)':2},
 'gave 3':{'((x-x)-x)':83, '((x-x)+x)':59.4, '((x*x)-x)':22.03, '((x/x)*x)':4.9, '((x*x)/x)':1.33, '((x/x)+x)':1.17, '((x+x)/x)':1, '((x+x)+x)':0.83, '(x-(x/x))':0.5, '(x/(x-x))':0.5, '((x-x)*x)':0.33},
 'got 2':{'(x+x)':83, '(x*x)':50, '(x-x)':6, '(x/x)':5},
 'got 3':{'((x-x)+x)':41.9, '((x-x)-x)':20, '((x*x)-x)':19.2, '((x/x)*x)':2.9, '(x-(x*x))':1.67, '((x+x)/x)':1.5, '((x/x)+x)':1.17, '((x*x)+x)':1, '((x+x)+x)':0.5, '(x/(x-x))':0.5, '((x/x)-x)':0.33, '(x-(x/x))':0.33},
 'left 2':{'(x-x)':151, '(x*x)':1, '(x+x)':1},
 'left 3':{'((x-x)-x)':103, '((x*x)-x)':24.03, '((x-x)+x)':19.4, '((x/x)*x)':2.9, '((x/x)+x)':1.17, '((x+x)/x)':1, '((x+x)+x)':0.5, '(x-(x/x))':0.5, '(x/(x-x))':0.5},
 'more 2':{'(x+x)':117, '(x-x)':82},
 'more 3':{'((x-x)+x)':20.4, '((x*x)+x)':19, '((x/x)*x)':2.4, '((x*x)-x)':1.2, '((x+x)+x)':1, '(x-(x/x))':1},
 'more 4':{'(((x/x)*x)+x)':0.38, '((x+x)*(x/x))':0.25, '(((x*x)/x)+x)':0.12, '(((x+x)-x)+x)':0.12, '(((x-x)+x)+x)':0.12},
 'need 2':{'(x*x)':2, '(x-x)':2, '(x/x)':1},
 'one thing 2':{'(x+x)':334, '(x-x)':238, '(x*x)':1},
 'one thing 3':{'((x-x)-x)':101, '((x-x)+x)':85.4, '((x+x)+x)':63.5, '((x/x)*x)':5.9, '((x*x)-x)':0.7, '(x-(x/x))':0.5},
 'share 2':{'(x/x)':106, '(x-x)':1},
 'share 3':{'((x*x)/x)':0.33, '((x/x)+x)':0.33, '(x/(x-x))':0.33},
 'times 2':{'(x*x)':12, '(x/x)':4}}

