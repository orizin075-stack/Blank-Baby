"""Its days in the village (r43; evidence_gen4/PROMISES_R43_2026-12-26.md): what it promised, what it did, what became of it.

village.py is what happens there, minding.py how it chooses. Here it lives: it promises or declines, keeps its word or breaks it, says why or
makes an excuse, helps or does not, goes to make amends, forgives or not, and some day somebody is gone for good. What it did with a day is
felt: how glad or hurt the others are, how much there is in store. That moves the values it chose by (soul law 10), and with a share that
fades it is of the days before as well. What was not made good before somebody left can never be: it regrets it, and vows.

A stay is lived on a draft of its soul and heart and kept as a whole or not at all (keep), like a walk (explored.py). audit() lives every stay
again from the soul its journal had when the stay began, and compares every day and everything it lived with the record and the journal.
"""
from __future__ import annotations
import json
from pathlib import Path
from . import own,explored as E,minding as M,village as V
from .minding import PLAY

SCHEMA='tukuyo.g4.promised/1';MOST=2000;LAW=8;CHOSE=10;MET=11;STIRRED=12
NOW=57;POLICIES=(47,48,49,50,51,52,53,55,56,NOW);RELIVED=(52,53,55,56,NOW)      # by which rules a stay was lived: 47 to 55 as the line made outside lived them, only to hold what was lived then; NOW: both lines in one. Since 52 the world of a stay is made again from its seed
DOING={'keep':'約束','help':'手伝い','chance':'たくわえ','amends':'仲直り','rest':'ひとり'};FREE=3                  # r45: what it does, as something it meets like any other; so many places it could go on a day of its own
CURIOUS=0.3                                                       # so much better than where it likes best a place may look, where it could find out something (r56)
REMEMBERS,FEW=100,8                                                        # r44: so many of its last days it can imagine a coming one from; with fewer than so many it goes by how often it has kept its word
LIMIT,HUNGRY,LONG,SAD=6.0,5.0,5,0.3                                        # who has so much against it wants nothing more to do with it; little left in store; so many days with nothing are long; how sad it thinks a no makes them
FEELS=('made_glad','hurt_them','forgiven','full','hungry','in_need')
class Store(E.Store):
    KIND,SCHEMA='promised',SCHEMA

def new(first=None):
    """a village it comes to; first: the name of a person who is one of the four"""
    who=lambda:{'against':0.0,'times':1,'sum':1.0,'tries':0,'gone':None,'last':None,'owes':0}
    return {'day':0,'stores':20.0,'usual':0.0,'trace':{},'due':[],'people':[who() for _ in range(4)],'excuses':[0,0],'word':[0,0],'empty':0}
def place(seed,with_=None):
    if with_ is not None and not 0<len(with_)<=40:raise ValueError('VILLAGE_NAME')
    w=new();return f'village@{with_}' if with_ is not None else f'village#{int(seed)}',{'seed':int(seed),**({'with':with_} if with_ is not None else {}),'base':json.loads(json.dumps(w)),'stays':[],'w':w}

class Folk:
    """the four of a closed village, as they are"""
    def __init__(s,seed):s.seed=seed
    def brings(s,t,w):return V.day(s.seed,t)
    def answers(s,t,i,what,n=0,size=1):return V.answers(s.seed,t,i,what,n)
    def told(s,*x):pass
    def there(s,at):return round(sum(v for k,v in V.matters(s.seed).items() if k in at[1:4]),6)
    def there_on(s,t,at):
        """r47: it can change. A world of somebody's own that says only what is there (there) is taken as it is"""
        return s.there(at) if type(s).there is not Folk.there else round(sum(v for k,v in V.matters_at(s.seed,t).items() if k in at[1:4]),6)
class Again(Folk):
    """the same answers as they were given (for who lives it again)"""
    def __init__(s,seed,steps):s.seed=seed;s.steps=steps
    def brings(s,t,w):return s.steps[t]['brings'] if t in s.steps else {}
    def answers(s,t,i,what,n=0,size=1):return s.steps[t]['said'][f'{what}:{i}']

class WithPerson(Again):
    """Only inputs provided by the person may come from the saved transcript."""
    def brings(s,t,w):
        day={k:v for k,v in V.day(s.seed,t).items() if k=='chance' or v['who']!=0}
        ask=s.steps[t]['brings'].get('asks')
        if ask and ask['who']==0:
            if (w['people'][0]['gone'] is not None or any(p['who']==0 for p in w['due'])
                or type(ask['size']) is not int or ask['size'] not in (1,2,3)):
                raise ValueError('BAD_INTERACTIVE_OFFER')
            day['asks']=dict(who=0,size=ask['size'],due=t+1)
        return day

    def answers(s,t,i,what,n=0,size=1):
        if i:return V.answers(s.seed,t,i,what,n)
        a=super().answers(t,i,what,n,size)
        if what=='hard':
            if type(a) is not float or a not in V.HARD:raise ValueError('BAD_INTERACTIVE_HARD')
        elif type(a) is not bool:raise ValueError('BAD_INTERACTIVE_REPLY')
        return a


def _draft_soul(soul):
    """Independent snapshot. The three large law-11 maps have scalar values."""
    from copy import deepcopy
    d=soul.get('dear')
    if not d:return deepcopy(soul)
    memo={id(d[k]):d[k].copy() for k in ('near','sum','days')}
    return deepcopy(soul,memo)


class Stay:
    def __init__(s,name,e,soul,heart,folk=None,moves=True,vows=True,trace=True,remembers=(),met=True,knows=None):
        s.name,s.e,s.w,s.soul,s.heart=name,e,e['w'],soul,dict(heart);s.folk=folk or Folk(e['seed']);s.moves=moves;s.vows=vows;s.met=met;s.now=getattr(knows,'v',0)==2;s.knows=knows.at(name) if knows is not None else None;s.fades=M.FADES if trace else 0.0;s.lived=[];s.steps=[];s.began=soul['update_seq'];s.remembers=None if remembers is None else list(remembers)[-REMEMBERS:]      # None: as it was before r44
        s.modern=knows is not None and knows.modern              # r47-r55 as they were made outside (policies 47 to 55); now: both lines in one (56)
        s.reflect=s.modern and knows.policy in (48,49,50,51,52,53,55) and met
        s.revise=s.reflect and knows.policy>=49
        s.adapt=s.reflect and knows.policy>=50
        s.plan=s.reflect and knows.policy>=51 or s.now and met
        s.negotiate=s.plan and knows.policy in RELIVED
        s.review=s.negotiate and knows.policy in RELIVED[1:];s.looks_back=s.now and knows.policy>=57
        s.changing=s.w.get('schedule')=='changing'
        if s.changing and 'with' in e:raise ValueError('SCHEDULE_INTERACTIVE')
        s.names=[*V.PEOPLE];s.rel=[f'{PLAY}{n}#{e["seed"]}' for n in s.names]
        if 'with' in e:s.names[0]=e['with'];s.rel[0]=PLAY+E._rel(e['with'])
    def _live(s,kind,v,imp,theme,rel='',weighed=None,met=None,stirred=None):
        x=(kind,round(v,6),round(min(1.0,max(.01,imp)),6),theme,rel,weighed,met,*([stirred] if stirred else []));s.lived.append(x);s.today.append(x)
        if kind in FEELS:s.felt+=x[1]*x[2]
        if s.moves:
            from tukuyo_v977.whole_state import _advance_soul,_chose,_was_there,_in_mood,LAW5_REVISION
            from tukuyo_v978.heart_loop import step,took
            draft=_draft_soul(s.soul)
            if weighed:
                s.soul=_chose(draft,x[1],x[2],weighed)
                if stirred:s.soul=_in_mood(s.soul,x[1],x[2],stirred)
            elif met:s.soul=_was_there(draft,x[1],met)
            else:s.soul=_advance_soul(draft,*x[:5],law=LAW,law5_revision=LAW5_REVISION)
            s.heart=step(s.heart,took(*x[:3],x[4],s.soul))
    def _asks(s,i,what,n=0,size=1):
        x=s.r['said'].get(f'{what}:{i}');x=s.folk.answers(s.t,i,what,n,size) if x is None else x;s.r['said'][f'{what}:{i}']=x;return x
    def _proposal(s,i):
        from .negotiation import proposal, reviewed
        # Real people and flexible calendars can change their minds.
        flexible=s.changing or ('with' in s.e and i==0)
        fn=reviewed if s.review and flexible else proposal
        return fn(s.w['people'][i],s.t+1)

    def _permission(s,i,target,alternative=False):
        # At most one actual date request per day. Both kinds count as contacts.
        person=s.w['people'][i]
        if s.changing:
            ok,burden=V.schedule_reply(s.e['seed'],s.t,i,target-s.t,person.get('last_request'))
            person['last_request']=s.t
            s.r['said'][f'moves:{i}']=ok
            if burden:
                s.r['request_cost']=.25
                person['against']+=.25
                person['last']=person['last'] or 'people'
        else:
            what='alternative' if alternative and not i and 'with' in s.e else 'moves'
            ok=bool(s._asks(i,what,target-s.t if s.plan else 0))
        if s.negotiate:
            from .negotiation import record
            record(person,s.t+1,ok)
        return ok

    def _counteroffer(s,q):
        from .planning import alternative
        i=q['who']
        choice=alternative(s,q)
        info=dict(who=i,requested=q['due']+1,options=choice['options'],proposed=None,accepted=None)
        s.r['counteroffer']=info
        if choice['target'] is None:
            info['reason']='full'
        elif 'negotiation' in s.r:
            info['reason']='already_considered'
        else:
            note=s._proposal(i)
            info['decision']=note
            if not note['ask']:
                info['reason']='wait'
            else:
                target=choice['target']
                info['proposed']=target+1
                ok=s._permission(i,target,alternative=True)
                info['accepted']=ok
                info['reason']='agreed' if ok else 'declined'
                if ok:return dict(q,due=target,moved=True)
        return None

    def _vow(s,k):
        if s.vows and not M.vowed(s.soul,k):s._live('vow',1.0,.8,M.VOWS[k]);s.r.setdefault('vowed',[]).append(k)
    def _gone(s,i,how):
        """somebody is gone for good; what was still open cannot be made good any more"""
        q=s.w['people'][i];q['gone']=how;s.r.setdefault('gone',{})[str(i)]=how
        if q['against']>0.5 and q['last']:
            s._live('regret',-.8,min(1.0,.4+.1*q['against']),'g4:village/too_late');s._live('chose',-1.0,.3,'g4:village/too_late','',{q['last']:-1.0});s._vow(q['last']);s.r['too_late']=[i,q['last']]
    def _here(s,i):return s.w['people'][i]['gone'] is None
    def _looks_back(s,b,f,dif,stake):
        """r57: the choices of the days past, as they look to it now. {what matters: how much} of those that it regrets: it would not make them again, as it is
        now, or they have hurt somebody, or itself, more than they were worth. What it stands by, neither good days nor hard ones change"""
        w=s.w;mine=w.setdefault('chosen',[]);had=w['stores'];gain=had-max(-5.0,round(s.opening-s.daily_cost,6))
        for q in mine:                                            # a chance that it gave up: what its stores would be had it taken it, all else the same, and the days without that it would have been spared (counted as the food review of r55 does)
            if q[4]:
                q[4][0]=round(max(-5.0,q[4][0]-s.daily_cost)+gain,6)
                if had<=0<q[4][0]:q[4][1]+=1
        if dif:
            x=b.get('self',0);mine.append([s.t,{k:round(v*stake,6) for k,v in dif.items()},{k:v for k,v in f.items() if k!='liked'},{k:v for k,v in b.items() if k!='liked'},[round(had+4*x,6),int(had<=0<had+4*x)] if x>f.get('self',0) else None])
        mine[:]=[q for q in mine if s.fades**(s.t-q[0])*max(map(abs,q[1].values()))>=.01];c=s._cares();out={};n=0
        for t,d,f_,b_,spared in mine:
            hurt=sum(c[k]*max(0.0,w['people'][int(k[1:])]['against']-1) for k,x in f_.items() if k[0]=='p' and x<0)+(c['self']*max(0.0,spared[1]-1) if spared else 0.0)
            if M.worth(b_,c)-M.worth(f_,c)+hurt>0:
                n+=1
                for k,x in d.items():out[k]=round(out.get(k,0.0)+x*s.fades**(s.t-t),6)
        if n:s.r['looks_back']=[n,len(mine)]
        return out
    def _hard(s,i):q=s.w['people'][i];return q['sum']/q['times']      # how hard it thinks they take being let down
    def _options(s,d):
        w=s.w;due=[p for p in w['due'] if p['due']<=s.t];tr=d.get('trouble');tr=tr if tr and s._here(tr['who']) else None;out=[]
        whats=[('rest',None)]+[('keep',p) for p in due]+([('help',tr['who'])] if tr else [])+([('chance',d['chance'])] if d.get('chance') else [])
        if not due and not tr:whats+=[('amends',i) for i,q in enumerate(w['people']) if q['against']>0.5 and s._here(i)]
        for what,x in whats:
            f={}
            def add(k,v):f[k]=f.get(k,0.0)+v
            for p in due:z=1 if what=='keep' and x is p else 0;add('word',p['size'] if z else -p['size']);add(f"p{p['who']}",p['size'] if z else -p['size']*s._hard(p['who']))
            if tr:add(f"p{tr['who']}",2*tr['size'] if what=='help' else -tr['size'])
            if what=='chance':add('self',x)
            if what=='amends':add(f'p{x}',min(M.AMENDS,w['people'][x]['against']))
            out.append((what,x,f))
        return out,due,tr
    def _cares(s):
        stores=s.w['stores'];c=M.cares(s.soul,stores,s.rel)
        if not s.modern:return c
        # Short-term feelings modulate, but cannot erase, the durable values.
        h=s.heart;short=max(0.,min(1.,1-stores/M.PLENTY))
        alarm=h['threat']*(.5+.5*h['arousal'])
        c['self']*=1+short*(.26*alarm+.09*max(0.,-h['valence']))
        # Temper a general mood with the actual history of each relationship.
        # Distrust of one person should not suppress help to a reliable partner.
        from tukuyo_v977.whole_state import trust_record
        mood=.18*(h['trust']-.5)+.06*h['valence']
        for i,rel in enumerate(s.rel):
            history=trust_record(s.soul,rel)
            c[f'p{i}']*=1+mood*(history if mood>0 else 1-history)
        return c
    def _choose(s,d,base=None):
        o,due,tr=s._options(d)
        if s.met:o=s._where(o)
        if s.reflect:
            from .anticipation import decide
            if base is not None:s.c={**base,'liked':M.LIKED}
            if s.adapt:
                from .priorities import adjust
                s.c=adjust(s,o,due,HUNGRY)
            elif s.r.get('reserve',{}).get('emergency'):
                from .anticipation import food_floor
                s.r['reserve']['floor']=food_floor(s.c,o)
            if not s.adapt:s.c=decide(s,o,due,HUNGRY)
        a,b,near,why=M.ponder([x[2] for x in o],s.c);s.did=a
        if s.now:                                                 # r47: in the mood it is always in, what would it have done, and whom would it have asked for another day first?
            k,j,n,_=M.ponder([x[2] for x in o],{**s.calm,**({'liked':s.c['liked']} if 'liked' in s.c else {})});s.quiet=s._did(o[k]),s._moves(o[k],None if j is None else o[j],n,due)
        return o,due,tr,o[a],None if b is None else o[b],near
    def _did(s,x):return [x[0],*([x[1]['who'] if x[0]=='keep' else x[1]] if x[0] in ('keep','help','amends') else [])]
    def _moves(s,a,b,near,due=()):
        """the promise it would like to have on another day: one that it would not keep (r51), or when it is torn"""
        return next((q for q in due if q is not a[1] and not q.get('moved')),None) or (next((x[1] for x in (b,a) if x[0]=='keep' and not x[1].get('moved')),None) if near<M.TORN and b is not None and a[0]!='rest' and b[0]!='rest' else None)
    def _there(s,what,x,n=0):
        """what would be around it, did it do this"""
        who=[s.names[x['who'] if what=='keep' else x]] if what in ('keep','help','amends') else []
        return list(dict.fromkeys([DOING[what],*V.around(s.e['seed'],s.t,what if not who else f"{what}:{x['who'] if what=='keep' else x}",n),*(w.replace('×','x') for w in who)]))
    def _where(s,o):
        """the same, each with where it would be; on a day of its own it goes where it likes best of what there is (r45, soul law 11)"""
        from tukuyo_v977.whole_state import dear,together
        d=dear(s.soul);like=lambda ts:round(sum(d.get(k,0.0) for k in together(ts)),6);out=[];s.ways=[];s.c['liked']=M.LIKED;kn=s.knows
        def counts(ts):
            """r46: what is only luck does not count against a promise, however dear; what it knows to make a day better or worse does, by how much"""
            luck={k for k in ts[1:4] if kn.of(k)[0]=='luck'}
            if kn.v==2:return round(sum(d.get(k,0.0) for k in together(ts) if not luck&set(k.split('×')))+kn.worth(ts[1:4]),6)
            return round(sum(d.get(k,0.0) for k in together(ts) if not luck&set(k.split('×')))+sum(kn.of(k)[1] for k in ts[1:4] if kn.of(k)[0] in ('because','worse')),6)
        for what,x,f in o:
            ts=[s._there(what,x,n) for n in range(FREE if what=='rest' else 1)];r=[like(t) for t in ts];l=r if kn is None else [counts(t) for t in ts];i=max(range(len(ts)),key=lambda j:(l[j],r[j],-j))
            if s.modern and what=='rest' and len(o)==1:
                from .dear import probe
                j=probe(kn.days,ts)
                if j is not None:
                    i=j
                    if hasattr(s,'r'):s.r['probe']=True
            if s.now and what=='rest':                            # r56: what it is not sure of draws it, as far as it is curious: on a day of its own it goes to see
                j=max(range(len(ts)),key=lambda j:(l[j]+CURIOUS*s.curious*kn.open(ts[j]),l[j],r[j],-j))
                if j!=i:i=j;s.wonders=kn.asks(ts[j])
            s.ways.append((ts,i,l));out.append((what,x,{**f,**({'liked':l[i]} if l[i] else {})}))
        return out
    def imagine(s,q):
        """the day it is asked to promise something for, as each of the days it remembers was: (on how many it would keep it, what having
        promised is worth to it, by what it values now; the days on which it would not, and what it would do instead)"""
        c=s._cares();w,t=s.w,s.t;mine={k:q[k] for k in ('who','size','due')};others=[dict(p) for p in w['due'] if p['due']==q['due']];keeps=0;v=0.0;instead={}
        def best(due,d):s.w={**w,'due':due};o,_,_=s._options(d);k=M.ponder([x[2] for x in o],c)[0];return o[k][0],o[k][1],M.worth(o[k][2],c)
        s.t=q['due']
        # Evaluate a repeated situation once, retaining the original summation order.
        cache={}
        for d in s.remembers:
            tr=d.get('trouble') or {}
            key=(d.get('chance'),tr.get('who'),tr.get('size'))
            if key not in cache:
                what,x,a=best([*others,mine],d)
                cache[key]=(what,what=='keep' and x==mine,a-best(others,d)[2])
            what,kept,delta=cache[key]
            v+=delta;keeps+=kept
            if not kept:instead[what]=instead.get(what,0)+1
        s.w,s.t=w,t;n=len(s.remembers);return {'of':n,'keeps':keeps,'worth':round(v/n,6),'instead':dict(sorted(instead.items()))},c
    def live(s):
        """one day; what it did is in the last of steps"""
        opening=s.w['stores']
        follow_food=s.review and s.knows.policy==55;s.opening=opening
        w=s.w;s.t=t=w['day'];s.today=[];s.felt=0.0;s.r={'day':t,'said':{}};s.steps.append(s.r);s.r['brings']=d=s.folk.brings(t,w);z=V.place(s.e['seed']);w['stores']=max(-5.0,round(w['stores']-z['takes'],6))
        s.daily_cost=z['takes']
        for i in range(4):
            if s._here(i) and not (i==0 and 'with' in s.e) and V.person(s.e['seed'],i)['leaves']==t:s._gone(i,'moved')
        w['due']=[p for p in w['due'] if s._here(p['who'])];s.c=s.calm=s._cares();s.mood=dict(s.heart);s.other=s.quiet=s.wonders=None;s.curious=float(s.soul['core_values'].get('curiosity',.5));th=d.get('theirs')
        if s.now:
            from tukuyo_v978.heart_loop import AT_FIRST
            s.used=dict(w.get('mood') or AT_FIRST);s.c=M.stirred(s.c,s.soul,s.mood,s.used);w['mood']={m:round(x+M.SETTLES*(s.mood[m]-x),6) for m,x in s.used.items()}
        if th and s._here(th['who']):
            i=th['who'];q=w['people'][i];ok=s._asks(i,'kept');s._live('parent_help' if ok else 'parent_error',.4 if ok else -.3,.2,'g4:village/their_word',s.rel[i])
            if ok:w['stores']+=th['size'];q['owes']=max(0,q['owes']-th['size'])
            else:
                from tukuyo_v977.whole_state import trust_record
                q['owes']+=th['size'];s.r['forgave']=fg=s.c[f'p{i}']*(0.5+trust_record(s.soul,s.rel[i]))>.45*q['owes']
                if fg:q['owes']=0;s._live('forgave',.3,.2,'g4:village/forgave',s.rel[i])
            if s.revise:
                from .anticipation import reliability
                s.r['reliability']=reliability(q,i,ok)
        if s.revise and d.get('chance') and w['stores']<HUNGRY:
            from .anticipation import reserve
            s.r['reserve']=reserve(s.c,w,HUNGRY,s.remembers)
        base=dict(s.c)
        o,due,tr,a,b,near=s._choose(d);s.r['torn']=torn=near<M.TORN and b is not None and a[0]!='rest' and b[0]!='rest'
        # When the pantry is empty, ask to reschedule before breaking a promise.
        urgent=s.r.get('reserve',{}).get('emergency') and a[0]=='chance' and b and b[0]=='keep'
        pending=None
        if s.adapt:
            from .priorities import consult
            pending=consult(s,due,a,LIMIT)
        if s.plan and not pending:
            pending=next((q for q in due if q is not a[1] and not q.get('moved')),None)
        early=None;p=None;calm=s.quiet
        if follow_food and not (torn or urgent or pending):
            from .food_review import consider
            early=consider(s,due,tr,a,b)
        if torn or urgent or pending or early:
            p=pending or next((x[1] for x in (b,a) if x[0]=='keep' and not x[1].get('moved')),None)
            target=t+2
            if p and s.plan:
                from .planning import calendar
                s.r['plan']=calendar(s,b if a[1] is p and b else a)
                target=s.r['plan']['target']
            elif s.adapt and any(q['due']==target for q in w['due']):
                target=None
            if p and target is not None and s.negotiate:
                note=s._proposal(p['who'])
                s.r['negotiation']=dict(day=t+1,who=p['who'],**note)
                if not note['ask']:
                    s.r['plan']['considered_target']=target
                    s.r['plan']['target']=None
                    target=None
            if p and target is not None:
                if early:s.r['food_request']=early
                if pending:s.r['prevent_break']=True
                i=p['who']
                ok=s._permission(i,target)
                s.r['asked_to_move']=[i,ok]
                if ok:p['due']=target;p['moved']=True;o,due,tr,a,b,near=s._choose(d,base)
        if s.now:                                                 # had it asked somebody whom it did not ask, it cannot know what that one would have said
            asked='asked_to_move' in s.r;q=(s.quiet if asked and calm[1] is p and not s.changing else calm if 'negotiation' in s.r and calm[1] is p and not asked else (None,)) if calm[1] else calm;s.other=q[0] if q[0]!=s._did(a) else None
        elif s.plan:
            from .planning import reconsider
            caution=reconsider(s,due,a,tr,LIMIT)
            if follow_food and not caution:
                from .food_review import enough
                caution=enough(s,due,a,tr)
            if caution:
                s.r['reconsider']=caution
                o,due,tr,a,b,near=s._choose(d,base)
        s.r.update(near=near,why=M.why([y[2] for y in o],s.c));a,b=(y and (y[0],y[1],{k:v for k,v in y[2].items() if k!='liked'}) for y in (a,b));what,x,f=a;s.r.update(did=what,**({'who':x['who'] if what=='keep' else x} if what in ('keep','help','amends') else {}),**({'over':b[0]} if b else {}));dif,stake=M.gave_up(f,b[2]) if b and b[0]!='rest' and what!='rest' else ({},0.0)
        for p in due:
            i=p['who'];q=w['people'][i]
            if what=='keep' and x is p:w['word'][0]+=1;s._live('made_glad',.5,.15*p['size'],'g4:village/kept_word',s.rel[i]);q['against']=max(0.0,q['against']-.5);continue
            h=p['size']*float(s._asks(i,'hard',size=p['size']));f_=(1+w['excuses'][1])/(4+w['excuses'][0]);lie=s.c[f'p{i}']*p['size']*s._hard(i)*(.5-f_)>s.c['truth'];s.r.setdefault('broke',[]).append([i,p['size'],'excuse' if lie else 'told'])
            if s.adapt and lie and q['against']+1.5*p['size']*max(2.,s._hard(i))>=LIMIT:
                lie=False
                s.r['broke'][-1][-1]='told'
                s.r.setdefault('avoided_excuse',[]).append(i)
            w['word'][1]+=1;q['times']+=1;q['sum']+=h/p['size']
            if lie:
                w['excuses'][0]+=1;out=bool(s._asks(i,'finds_out'));w['excuses'][1]+=out;h*=1.5 if out else .5
            if dif:dif['truth']=-.5 if lie else .5
            q['against']+=h;q['last']='word';s._live('hurt_them',-.4,.12*h,'g4:village/broke_word',s.rel[i])
        w['due']=[p for p in w['due'] if p['due']>t]
        if tr:
            q=w['people'][tr['who']]
            if what=='help':s._live('made_glad',.6,.15*tr['size'],'g4:village/helped',s.rel[tr['who']]);q['against']=max(0.0,q['against']-1)
            else:q['against']+=.3*tr['size'];q['last']=q['last'] if q['against']>1 and q['last'] else 'people'
        if what=='chance':s._live('full',.5,.15*x*(0.5+max(0.0,1-w['stores']/M.PLENTY)),'g4:village/chance');w['stores']+=4*x
        if what=='amends':
            q=w['people'][x];q['tries']+=1;s.r['forgiven']=ok=bool(s._asks(x,'forgives',q['tries']))
            if ok:q['against']=0.0;q['tries']=0;q['last']=None;s._live('forgiven',.5,.3,'g4:village/forgiven',s.rel[x])
        if s.other:s.r['calm']=s.other
        if w['stores']<=HUNGRY:s._live('in_need' if s.now and w['stores']<=0 else 'hungry',-.6,.3 if w['stores']<=0 else .15,'g4:village/hungry')
        w['empty']=w['empty']+1 if w['stores']<=0 else 0
        if w['empty']==LONG:s._live('regret',-.8,.6,'g4:village/hungry_long');s._vow('self')
        for i,q in enumerate(w['people']):
            if s._here(i) and (s._asks(i,'leaves_it') if i==0 and 'with' in s.e else q['against']>=LIMIT):s._gone(i,'broke off')
        tr_=w['trace']
        for k in list(tr_):
            tr_[k]=round(tr_[k]*s.fades,6)
            if abs(tr_[k])<.01:del tr_[k]
        for k,v in dif.items():tr_[k]=round(tr_.get(k,0.0)+v*stake,6)
        if s.now:                                                 # r47: and in what mood (soul law 12)
            st=w.setdefault('stir',{})
            for k in list(st):
                st[k]=round(st[k]*s.fades,6)
                if abs(st[k])<.005:del st[k]
            for k,v in dif.items():
                for m in ('valence','arousal','trust','threat'):
                    y=v*stake*(s.mood[m]-s.used[m])
                    if abs(y)>1e-4:st[f'{m}/{k}']=round(st.get(f'{m}/{k}',0.0)+y,6)
        v=round(max(-1.0,min(1.0,2*(s.felt-w['usual']))),6);w['usual']=round(w['usual']+M.USED*(s.felt-w['usual']),6);s.r['felt']=round(s.felt,6)
        if dif and v<-.05 and M.worth(b[2],s.c)-M.worth(f,s.c)+sum(s.c[f'p{i}']*max(0.0,q['against']-1) for i,q in enumerate(w['people']))>0:s.r['regrets']=True
        rues=s._looks_back(b[2] if dif else None,f,dif,stake) if s.looks_back else None
        if abs(v)>.05 and max(map(abs,tr_.values()),default=0)>.05:s._live('chose',v,.3,'g4:village/chose','',{k:max(-1.0,min(1.0,x if rues is None else rues.get(k,0.0) if v<0 else 0.0)) for k,x in sorted(tr_.items())},stirred={k:max(-1.0,min(1.0,x)) for k,x in sorted(w['stir'].items())} if s.now and w.get('stir') else None)
        if s.met:
            ts,i,l=s.ways[s.did];s.r['at']=ts[i];other=[y for j,(z,_,_) in enumerate(s.ways) for k,y in enumerate(z) if (j,k)!=(s.did,i)]
            if s.now and s.r['did']=='rest' and s.wonders:s.r['wonders']=s.wonders
            elif len(ts)>1 and max(l)>min(l):s.r['liked']=l[i]                                       # it went where it likes it better
            there=0.0 if s.knows is None else s.folk.there(ts[i]) if s.knows.v==1 else s.folk.there_on(t,ts[i])
            if there:s.r['there']=there                                                          # what lies about there made the day better or worse (r46)
            v=round(max(-1.0,min(1.0,s.felt+there)),6)
            importance=.1
            if s.reflect:
                from .anticipation import outcome
                importance=outcome(s.r['reflection'],v)
            s._live('met',v,importance,'g4:village/met','',None,{'here':ts[i],'else':other})
            if s.knows is not None:s.knows.lived(ts[i],v)
        q=d.get('asks')
        if q and s._here(q['who']):
            i=q['who'];n=q['size'];a={f'p{i}':-SAD*n};old=next((p for p in w['due'] if p['due']==q['due']),None);may=(1+w['word'][0])/(1.25+sum(w['word']));hard=s._hard(i)      # may: how often it has kept its word (a newborn thinks: four times in five)
            if old:                                               # there is one already: it could keep only one of them
                k=old['who'];m=old['size'];keep=lambda new:{'word':n-m if new else m-n,**({f'p{i}':(n-m*s._hard(k)) if new else (m-n*hard)} if i==k else {f'p{i}':n if new else -n*hard,f'p{k}':-m*s._hard(k) if new else m})};a['word']=m;a[f'p{k}']=a.get(f'p{k}',0.0)+m;yes=[keep(True),keep(False)]
            else:yes=[{'word':n*(2*may-1),f'p{i}':n*(may-(1-may)*hard)}]
            b_=M.ponder([a,*yes],s._cares())[0]
            if s.remembers is not None and len(s.remembers)>=FEW:im,c=s.imagine(q);s.r['imagined']={**im,**({'already':True} if old else {})};b_=im['worth']>M.worth({f'p{i}':-SAD*n},c)
            if s.plan and old and old.get('moved'):
                b_=False
                s.r['protected_date']=q['due']
            # If the clash alone made a request unattractive, evaluate it
            # once on a free date, before applying trust and consent checks.
            if (s.review and old and not old.get('moved') and not b_>0
                    and 'imagined' in s.r and not w['people'][i]['owes']
                    and 'negotiation' not in s.r):
                from .planning import alternative
                # Only volunteer a new proposal when the last reply was
                # positive or absent and the contact was at least two weeks ago.
                prev=s._proposal(i)
                option=alternative(s,q) if (prev['since'] is None or
                    (prev['ask'] and not prev['refusals'] and prev['since']>=14)) else {'target':None}
                if option['target'] is not None:
                    alt,_=s.imagine(dict(q,due=option['target']))
                    if alt['keeps']==alt['of'] and alt['worth']>0:
                        s.r['free_date_check']=dict(day=option['target']+1,**alt)
                        b_=True
            cautious=False
            if s.revise and b_>0 and not w['people'][i]['owes']:
                from .anticipation import pause
                from tukuyo_v977.whole_state import trust_record
                cautious=pause(w['people'][i],n,trust_record(s.soul,s.rel[i]))
                if cautious:s.r['waiting_for_repair']=i
            ok=b_>0 and w['people'][i]['owes']==0 and not cautious
            booking={k:q[k] for k in ('who','size','due')}
            if s.review and ok and old:
                booking=s._counteroffer(booking)
                ok=booking is not None
            s.r['promised']=ok
            if s.remembers is not None and w['people'][i]['owes']>0:s.r['they_owe']=True
            if ok:w['due'].append(booking)
            else:w['people'][i]['against']+=.1*n
        if s.remembers is not None:s.remembers=[*s.remembers,{k:d[k] for k in ('chance','trouble') if k in d}][-REMEMBERS:]
        if s.plan:
            from .planning import remember
            remember(w,d.get('chance'))
        if s.adapt:
            from .priorities import learn
            learn(w,s.r,tr)
        if follow_food:
            from .food_review import observe
            observe(w,s.r,s.daily_cost,opening)
        s.r['lived']=len(s.today);w['day']+=1;return s.r
def go(stay,days):
    for _ in range(days):stay.live()
    return stay

# ----------------------------------------------------------------------------- kept in the individual
def draft(data,seed,with_=None,folk=None,policy=NOW):
    from tukuyo_v977.whole_state import load_soul
    from .feeling import now
    name,new_=place(seed,with_);es=Store(data).load()['entries'];e=es.get(name);x=Stay(name,json.loads(json.dumps(e or new_)),load_soul(data),now(data),folk,remembers=remembered(es),knows=known(data,es,policy=policy));x.of=E._seal(e) if e else None;return x
def known(data,entries,upto=None,events=None,policy=NOW):
    """what it has found out by comparing its days so far (now: causes.Knows; a stay lived with an older policy, or with none (r46), is lived again with what it had then)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    from .dear import before
    from . import causes,dear
    Knows=(lambda b:causes.Knows(b,policy)) if policy in dear.OURS else lambda b:dear.Knows(b,policy is not None,policy or 47)
    ev=events if events is not None else load_events(event_path(data)) if event_path(data).is_file() else [];return Knows(before(ev if upto is None else ev[:upto],entries))
def _brought(z):return [{k:r['brings'][k] for k in ('chance','trouble') if k in r['brings']} for r in z['days']]
def remembered(entries,before=None):
    """the last days it lived in any village, as they were (before: only what it lived before that seq of its soul), and what an older stay says of those before"""
    zs=sorted((z for e in entries.values() for z in e['stays'] if before is None or z['from']<before),key=lambda z:z['from'])
    return [d for z in zs for d in _brought(z)][-REMEMBERS:] if not zs or 'remembers' not in zs[0] else ([*zs[0]['remembers'],*(d for z in zs for d in _brought(z))])[-REMEMBERS:]
def keep(data,stay):
    """the whole stay, in one transaction"""
    from .self_code import _commit_live
    return _commit_live(_keep,data,stay)
def _keep(data,stay):
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import load_soul,sync
    from tukuyo_v978.heart_loop import process_experience
    st=Store(data);o=st.load();old=o['entries'].get(stay.name)
    if load_soul(data)['update_seq']!=stay.began or (E._seal(old) if old else None)!=stay.of:raise ValueError('VILLAGE_NOT_FROM_NOW')
    if not stay.steps:return {'ok':True,'place':stay.name,'days':stay.w['day'],'lived':0}
    e=stay.e;e['stays'].append({'from':stay.began,'lived':len(stay.lived),'days':stay.steps,'remembers':remembered(o['entries']),**({'met':True} if stay.met else {}),**({'knows':True} if stay.knows is not None else {}),**({'policy':stay.knows.policy} if stay.modern or stay.now else {})})
    while len(e['stays'])>1 and sum(len(z['days']) for z in e['stays'])>MOST:                     # the oldest stays go into what it holds; the journal has what it lived of them
        z=e['stays'][0];x=_again(data,e,z,json.loads(json.dumps(e['base'])),None,known(data,o['entries'],z['from'],policy=z.get('policy')) if z.get('knows') else None,stay.name);e['base']=json.loads(json.dumps(x.w));e['stays'].pop(0);e.setdefault('earlier',[]).append([z['from'],z['lived']])
    o['entries'][stay.name]=e;st.save(o);maybe_crash('village:after_store')
    for x in stay.lived:process_experience(data,*x[:5],law=STIRRED if len(x)>7 else CHOSE if x[5] else MET if x[6] else LAW,origin='simulated',weighed=x[5],met=x[6],stirred=x[7] if len(x)>7 else None);maybe_crash('village:after_experience')
    if (Path(data)/'v977'/'UNIFIED_STATE.json').is_file():sync(data)
    return {'ok':True,'place':stay.name,'days':stay.w['day'],'lived':len(stay.lived)}
def alone(data,seed,days,changing=False,policy=NOW):
    """g4-village: so many days in a closed village, kept"""
    if not 1<=days<=1000:raise ValueError('VILLAGE_DAYS_1_TO_1000')
    x=draft(data,seed,policy=policy)
    if changing and not x.changing:
        if x.of is not None:raise ValueError('SCHEDULE_REQUIRES_NEW_VILLAGE')
        x.e['base']['schedule']=x.w['schedule']='changing'
        x.changing=True
    go(x,days)
    r=keep(data,x);z=status(data);return {**r,**z['villages'][x.name],**({'dear':z['dear']} if 'dear' in z else {})}

# ----------------------------------------------------------------------------- lived again
def _souls(data,at):
    """{seq: its soul after so many experiences}, for those asked for"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path,_replay_experience,_default_soul,load_soul
    ev=load_events(event_path(data)) if event_path(data).is_file() else [];s=_default_soul({'individual_id':load_soul(data)['individual_id']});out={};end=max(at,default=0)
    for k in range(end+1):
        if k:
            if k>len(ev):break
            s=_replay_experience(s,ev[k-1],ev[:k-1] if ev[k-1].get('again') else None)
        if k in at:out[k]=json.loads(json.dumps(s))
    return out,ev
def _starts(data,ev,at):
    # Bind each boundary to the FIRST actual experience, not to a mutable
    # emotion snapshot, wall time or the current Heart.
    from tukuyo_common.journal import load_events
    from tukuyo_v978.heart_loop import AT_FIRST,events_path
    keys={ev[i]['event_sha256']:i for i in at}
    em=AT_FIRST;starts={}
    for event in load_events(events_path(data)):
        if event.get('type')!='EXPERIENCE_LOOP':continue
        key=event['soul_event_sha256']
        if key in keys:starts[keys[key]]=em
        em=event['emotion']
    return starts

def _again(data,e,z,w,soul=None,knows=None,name='again',starts=None):
    if soul is None:soul=_souls(data,{z['from']})[0][z['from']]
    from tukuyo_v978.heart_loop import AT_FIRST
    if 'policy' in z and (type(z['policy']) is not int or z['policy'] not in POLICIES or knows is None):raise ValueError('UNKNOWN_VILLAGE_POLICY')
    modern='policy' in z
    if knows is not None and knows.v==1:knows.modern=modern;knows.policy=z.get('policy',47)
    heart=AT_FIRST
    if modern:
        if starts is None:starts=_starts(data,_souls(data,set())[1],{z['from']})
        heart=starts[z['from']]
    if w.get('schedule','fixed') not in ('fixed','changing'):raise ValueError('SCHEDULE_MODE')
    if 'schedule' in w and z.get('policy') not in RELIVED:raise ValueError('SCHEDULE_POLICY')
    if z.get('policy') in RELIVED and 'with' not in e:
        replay=Folk(e['seed'])
    else:
        cls=WithPerson if z.get('policy') in RELIVED else Again
        replay=cls(e['seed'],{r['day']:r for r in z['days']})
    x=Stay(name,{**{k:v for k,v in e.items() if k in ('seed','with')},'w':w},soul,heart,replay,remembers=z.get('remembers'),met=bool(z.get('met')),knows=knows);return go(x,len(z['days']))
def _identical(a,b):
    # Numeric equality alone also treats True, 1 and 1.0 as the same answer.
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def audit(data):
    """[what is not so]: every stay lived again from its soul as it was then"""
    try:es=Store(data).load()['entries']
    except (OSError,ValueError,KeyError,TypeError) as x:return [f'PROMISED:{x}']
    try:at={z['from'] for e in es.values() for z in e['stays']};souls,ev=_souls(data,at)
    except (KeyError,TypeError,ValueError) as x:return [f'PROMISED_SHAPE:{type(x).__name__}']
    try:
        # Check the referenced Soul first, before looking up the matching Heart.
        invalid=[f'PROMISED_SOUL_OF_THEN:{name}:{i}' for name,e in es.items()
                 for i,z in enumerate(e['stays']) if type(z['from']) is not int
                 or z['from'] not in souls or z['from']>=len(ev)]
        if invalid:return invalid
        needed={z['from'] for e in es.values() for z in e['stays'] if 'policy' in z}
        starts=_starts(data,ev,needed) if needed else {}
    except (OSError,KeyError,TypeError,ValueError,IndexError):return ['PROMISED_HEART_BOUNDARY']
    out=[];mine=set()
    for name,e in es.items():
        try:
            w=json.loads(json.dumps(e['base']))
            if not e.get('earlier') and e['stays'] and e['stays'][0].get('policy') in RELIVED:
                initial=new()
                if w.get('schedule')=='changing':initial['schedule']='changing'
                if not _identical(w,initial):out.append('PROMISED_BASE:'+name)
            for n,z in enumerate(e['stays']):
                if z['from'] not in souls:out.append(f'PROMISED_SOUL_OF_THEN:{name}:{n}');break
                if 'with' not in e and z.get('policy') not in RELIVED and any(r['brings']!=V.day(e['seed'],r['day']) or any(v!=V.answers(e['seed'],r['day'],int(k[-1]),k[:-2]) for k,v in r['said'].items() if k[:-2]!='forgives') for r in z['days']):out.append(f'PROMISED_WORLD:{name}:{n}')
                if 'remembers' in z:
                    b=remembered(es,z['from']);k=min(len(b),len(z['remembers']))      # the days before, as far as their record is still there
                    if len(z['remembers'])<len(b) or k and z['remembers'][-k:]!=b[-k:]:out.append(f'PROMISED_REMEMBERS:{name}:{n}')
                x=_again(data,e,z,w,souls[z['from']],known(data,es,z['from'],ev,z.get('policy')) if z.get('knows') else None,name,starts);w=json.loads(json.dumps(x.w));rows=ev[z['from']:z['from']+z['lived']];mine|={r['seq'] for r in rows}
                if z.get('policy') in RELIVED and 'with' not in e and any(
                        a['brings']!=b['brings'] or a['said']!=b['said'] for a,b in zip(x.steps,z['days'])):
                    out.append(f'PROMISED_WORLD:{name}:{n}')
                if not _identical(x.steps,z['days']):out.append(f'PROMISED_DAYS:{name}:{n}')
                if [(r['kind'],r['valence'],r['importance'],r['theme'],r['relation'],r.get('weighed'),r.get('met'),*([r['stirred']] if 'stirred' in r else [])) for r in rows]!=[tuple(q) for q in x.lived]:out.append(f'PROMISED_LIVED:{name}:{n}')
            if not _identical(w,e['w']):out.append(f'PROMISED_STATE:{name}')
        except (KeyError,TypeError,ValueError,IndexError,ZeroDivisionError,AttributeError) as x:out.append(f'PROMISED_SHAPE:{name}:{type(x).__name__}')
    mine|={k for e in es.values() for f,n in e.get('earlier') or () for k in range(f+1,f+n+1)}
    if any((r.get('law') in (CHOSE,MET,STIRRED) or str(r.get('theme') or '').startswith('g4:village/')) and r['seq'] not in mine for r in ev):out.append('PROMISED_SOUL')      # something lived there that no day tells of
    return out

def status(data):
    """for every village: what it promised and did, and how it stands with them"""
    from tukuyo_v977.whole_state import load_soul
    s=load_soul(data);out={}
    for name,e in Store(data).load()['entries'].items():
        w=e['w'];d=[r for z in e['stays'] for r in z['days']];n=lambda f:sum(1 for r in d if f(r));names=[*V.PEOPLE]
        if 'with' in e:names[0]=e['with']
        out[name]={'days':w['day'],'kept':w['word'][0],'broken':w['word'][1],'declined':n(lambda r:r.get('promised') is False),'excuses':w['excuses'][0],'found_out':w['excuses'][1],'torn':n(lambda r:r['torn']),'asked_to_move':n(lambda r:'asked_to_move' in r),'helped':n(lambda r:r['did']=='help'),'took_a_chance':n(lambda r:r['did']=='chance'),'made_amends':n(lambda r:r['did']=='amends'),'was_forgiven':n(lambda r:r.get('forgiven')),'forgave':n(lambda r:r.get('forgave')),'did_not_forgive':n(lambda r:r.get('forgave') is False),'regrets':n(lambda r:r.get('regrets')),
            'gone':{names[i]:q['gone'] for i,q in enumerate(w['people']) if q['gone']},'too_late':[names[r['too_late'][0]] for r in d if 'too_late' in r],'owes_amends':[names[i] for i,q in enumerate(w['people']) if q['against']>0.5 and q['gone'] is None],'still_promised':[{'to':names[p['who']],'day':p['due']} for p in w['due']]}
        if 'food_review' in w:
            from .food_review import summary as food_summary
            out[name]['food_review']=food_summary(w,d)
        if 'lessons' in w:
            from .priorities import priorities
            out[name]['priorities']={'next':priorities(w),'revised_choices':n(lambda r:r.get('priority',{}).get('changed')),
                'consultations':n(lambda r:r.get('prevent_break')),'retained_days':n(lambda r:'priority' in r)}
        if any(z.get('policy') in (49,50,51,52,53,55) for z in e['stays']):
            out[name]['caution']=[{'who':names[i],'kept_needed':q['caution']} for i,q in enumerate(w['people']) if q.get('caution') and not q['gone']]
            out[name]['reserve_days']=n(lambda r:'reserve' in r)
        if 'supply' in w:
            plans=[r for r in d if 'plan' in r]
            moved=[r for r in plans if r.get('asked_to_move',[0,False])[1]]
            if any(z.get('policy') in RELIVED for z in e['stays']):
                from .negotiation import summary
                out[name]['negotiation']=summary(w,d,names,interactive='with' in e)
            out[name]['planning']=dict(history=len(w['supply']),considered=len(plans),
                rescheduled=len(moved),other_dates=sum(r['plan']['target']!=r['day']+2 for r in moved),
                provisions=n(lambda r:'provision' in r),reconsidered=n(lambda r:'reconsider' in r),
                retained_days=sum(len(z['days']) for z in e['stays'] if z.get('policy') in (51,*RELIVED)),
                last=next((dict(day=r['day']+1,proposed_day=None if r['plan']['target'] is None else r['plan']['target']+1,
                    agreed=r.get('asked_to_move',[0,None])[1],skipped=not r.get('negotiation',{}).get('ask',True),options=r['plan']['options']) for r in reversed(plans)),None))
        notes=[r['reflection'] for r in d if 'reflection' in r]
        if notes:
            out[name]['reflection']={'last':notes[-1],'retained':len(notes),'choices_changed':sum(x['changed'] for x in notes),
                'attention_raised':sum(x['importance']>.1 for x in notes),'mean_absolute_error':round(sum(abs(x['error']) for x in notes)/len(notes),6)}
    return {'ok':True,'villages':out,'counts_for_it':{k:round(M.counts(s,k),3) for k in M.VALUE},'vowed':[k for k in M.VOWS if M.vowed(s,k)],**({'dear':_dear(data,s)} if 'dear' in s else {})}
def _dear(data,soul):
    """what has become dear to it (dear.dearest)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    from .dear import dearest,looked
    ev=load_events(event_path(data));ds=dearest(ev,soul);l=looked(ev,Store(data).load()['entries'],ds);return [{'what':k,'how_dear':v,'days':n,'good_days':l['days'][k][1],'because_of':why,'found':{p:x['is'] for p,x in l['found'].items() if p in k.split('×')}} for k,v,n,why in ds]
