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
DOING={'keep':'約束','help':'手伝い','chance':'たくわえ','amends':'仲直り','rest':'ひとり'};FREE=3                  # r45: what it does, as something it meets like any other; so many places it could go on a day of its own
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

class Stay:
    def __init__(s,name,e,soul,heart,folk=None,moves=True,vows=True,trace=True,remembers=(),met=True,knows=None):
        s.name,s.e,s.w,s.soul,s.heart=name,e,e['w'],soul,dict(heart);s.folk=folk or Folk(e['seed']);s.moves=moves;s.vows=vows;s.met=met;s.now=getattr(knows,'v',0)==2;s.knows=knows.at(name) if knows is not None else None;s.fades=M.FADES if trace else 0.0;s.lived=[];s.steps=[];s.first=dict(heart);s.began=soul['update_seq'];s.remembers=None if remembers is None else list(remembers)[-REMEMBERS:]      # None: as it was before r44
        s.names=[*V.PEOPLE];s.rel=[f'{PLAY}{n}#{e["seed"]}' for n in s.names]
        if 'with' in e:s.names[0]=e['with'];s.rel[0]=PLAY+E._rel(e['with'])
    def _live(s,kind,v,imp,theme,rel='',weighed=None,met=None,stirred=None):
        x=(kind,round(v,6),round(min(1.0,max(.01,imp)),6),theme,rel,weighed,met,*([stirred] if stirred else []));s.lived.append(x);s.today.append(x)
        if kind in FEELS:s.felt+=x[1]*x[2]
        if s.moves:
            import copy
            from tukuyo_v977.whole_state import _apply_experience_mutation,_chose,_was_there,_in_mood
            from tukuyo_v978.heart_loop import step,took
            s.soul=_in_mood(_chose(copy.deepcopy(s.soul),x[1],x[2],weighed),x[1],x[2],stirred) if stirred else _chose(copy.deepcopy(s.soul),x[1],x[2],weighed) if weighed else _was_there(copy.deepcopy(s.soul),x[1],met) if met else _apply_experience_mutation(s.soul,*x[:5],law=LAW);s.heart=step(s.heart,took(*x[:3],x[4],s.soul))
    def _asks(s,i,what,n=0,size=1):
        x=s.r['said'].get(f'{what}:{i}');x=s.folk.answers(s.t,i,what,n,size) if x is None else x;s.r['said'][f'{what}:{i}']=x;return x
    def _vow(s,k):
        if s.vows and not M.vowed(s.soul,k):s._live('vow',1.0,.8,M.VOWS[k]);s.r.setdefault('vowed',[]).append(k)
    def _gone(s,i,how):
        """somebody is gone for good; what was still open cannot be made good any more"""
        q=s.w['people'][i];q['gone']=how;s.r.setdefault('gone',{})[str(i)]=how
        if q['against']>0.5 and q['last']:
            s._live('regret',-.8,min(1.0,.4+.1*q['against']),'g4:village/too_late');s._live('chose',-1.0,.3,'g4:village/too_late','',{q['last']:-1.0});s._vow(q['last']);s.r['too_late']=[i,q['last']]
    def _here(s,i):return s.w['people'][i]['gone'] is None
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
    def _choose(s,d):
        o,due,tr=s._options(d)
        if s.met:o=s._where(o)
        a,b,near,why=M.ponder([x[2] for x in o],s.c);s.did=a
        if s.now:                                                 # r47: in the mood it is always in, what would it have done, and whom would it have asked for another day first?
            k,j,n,_=M.ponder([x[2] for x in o],{**s.calm,**({'liked':s.c['liked']} if 'liked' in s.c else {})});s.quiet=s._did(o[k]),s._moves(o[k],None if j is None else o[j],n)
        return o,due,tr,o[a],None if b is None else o[b],near
    def _did(s,x):return [x[0],*([x[1]['who'] if x[0]=='keep' else x[1]] if x[0] in ('keep','help','amends') else [])]
    def _moves(s,a,b,near):
        """the promise it would like to have on another day, when it is torn"""
        return next((x[1] for x in (b,a) if x[0]=='keep' and not x[1].get('moved')),None) if near<M.TORN and b is not None and a[0]!='rest' and b[0]!='rest' else None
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
            s.ways.append((ts,i,l));out.append((what,x,{**f,**({'liked':l[i]} if l[i] else {})}))
        return out
    def imagine(s,q):
        """the day it is asked to promise something for, as each of the days it remembers was: (on how many it would keep it, what having
        promised is worth to it, by what it values now; the days on which it would not, and what it would do instead)"""
        c=M.cares(s.soul,s.w['stores'],s.rel);w,t=s.w,s.t;mine={k:q[k] for k in ('who','size','due')};others=[dict(p) for p in w['due'] if p['due']==q['due']];keeps=0;v=0.0;instead={}
        def best(due,d):s.w={**w,'due':due};o,_,_=s._options(d);k=M.ponder([x[2] for x in o],c)[0];return o[k][0],o[k][1],M.worth(o[k][2],c)
        s.t=q['due']
        for d in s.remembers:
            what,x,a=best([*others,mine],d);b=best(others,d)[2];v+=a-b;kept=what=='keep' and x==mine;keeps+=kept
            if not kept:instead[what]=instead.get(what,0)+1
        s.w,s.t=w,t;n=len(s.remembers);return {'of':n,'keeps':keeps,'worth':round(v/n,6),'instead':dict(sorted(instead.items()))},c
    def live(s):
        """one day; what it did is in the last of steps"""
        w=s.w;s.t=t=w['day'];s.today=[];s.felt=0.0;s.r={'day':t,'said':{}};s.steps.append(s.r);s.r['brings']=d=s.folk.brings(t,w);z=V.place(s.e['seed']);w['stores']=max(-5.0,round(w['stores']-z['takes'],6))
        for i in range(4):
            if s._here(i) and not (i==0 and 'with' in s.e) and V.person(s.e['seed'],i)['leaves']==t:s._gone(i,'moved')
        w['due']=[p for p in w['due'] if s._here(p['who'])];s.c=s.calm=M.cares(s.soul,w['stores'],s.rel);s.mood=dict(s.heart);s.other=s.quiet=None;th=d.get('theirs')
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
        o,due,tr,a,b,near=s._choose(d);s.r['torn']=torn=near<M.TORN and b is not None and a[0]!='rest' and b[0]!='rest'
        p=s._moves(a,b,near);calm=s.quiet
        if p:
            s.r['asked_to_move']=[p['who'],ok:=bool(s._asks(p['who'],'moves'))]
            if ok:p['due']=t+2;p['moved']=True;o,due,tr,a,b,near=s._choose(d)
        if s.now:                                                 # had it asked somebody whom it did not ask, it cannot know what that one would have said
            q=(s.quiet if calm[1] is p else (None,)) if calm[1] else calm;s.other=q[0] if q[0]!=s._did(a) else None
        s.r.update(near=near,why=M.why([y[2] for y in o],s.c));a,b=(y and (y[0],y[1],{k:v for k,v in y[2].items() if k!='liked'}) for y in (a,b));what,x,f=a;s.r.update(did=what,**({'who':x['who'] if what=='keep' else x} if what in ('keep','help','amends') else {}),**({'over':b[0]} if b else {}));dif,stake=M.gave_up(f,b[2]) if b and b[0]!='rest' and what!='rest' else ({},0.0)
        for p in due:
            i=p['who'];q=w['people'][i]
            if what=='keep' and x is p:w['word'][0]+=1;s._live('made_glad',.5,.15*p['size'],'g4:village/kept_word',s.rel[i]);q['against']=max(0.0,q['against']-.5);continue
            h=p['size']*float(s._asks(i,'hard',size=p['size']));f_=(1+w['excuses'][1])/(4+w['excuses'][0]);lie=s.c[f'p{i}']*p['size']*s._hard(i)*(.5-f_)>s.c['truth'];s.r.setdefault('broke',[]).append([i,p['size'],'excuse' if lie else 'told'])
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
        if abs(v)>.05 and max(map(abs,tr_.values()),default=0)>.05:s._live('chose',v,.3,'g4:village/chose','',{k:max(-1.0,min(1.0,x)) for k,x in sorted(tr_.items())},stirred={k:max(-1.0,min(1.0,x)) for k,x in sorted(w['stir'].items())} if s.now and w.get('stir') else None)
        if s.met:
            ts,i,l=s.ways[s.did];s.r['at']=ts[i];other=[y for j,(z,_,_) in enumerate(s.ways) for k,y in enumerate(z) if (j,k)!=(s.did,i)]
            if len(ts)>1 and max(l)>min(l):s.r['liked']=l[i]                                       # it went where it likes it better
            there=0.0 if s.knows is None else s.folk.there(ts[i]) if s.knows.v==1 else s.folk.there_on(t,ts[i])
            if there:s.r['there']=there                                                          # what lies about there made the day better or worse (r46)
            v=round(max(-1.0,min(1.0,s.felt+there)),6);s._live('met',v,.1,'g4:village/met','',None,{'here':ts[i],'else':other})
            if s.knows is not None:s.knows.lived(ts[i],v)
        q=d.get('asks')
        if q and s._here(q['who']):
            i=q['who'];n=q['size'];a={f'p{i}':-SAD*n};old=next((p for p in w['due'] if p['due']==q['due']),None);may=(1+w['word'][0])/(1.25+sum(w['word']));hard=s._hard(i)      # may: how often it has kept its word (a newborn thinks: four times in five)
            if old:                                               # there is one already: it could keep only one of them
                k=old['who'];m=old['size'];keep=lambda new:{'word':n-m if new else m-n,**({f'p{i}':(n-m*s._hard(k)) if new else (m-n*hard)} if i==k else {f'p{i}':n if new else -n*hard,f'p{k}':-m*s._hard(k) if new else m})};a['word']=m;a[f'p{k}']=a.get(f'p{k}',0.0)+m;yes=[keep(True),keep(False)]
            else:yes=[{'word':n*(2*may-1),f'p{i}':n*(may-(1-may)*hard)}]
            b_=M.ponder([a,*yes],M.cares(s.soul,w['stores'],s.rel))[0]
            if s.remembers is not None and len(s.remembers)>=FEW:im,c=s.imagine(q);s.r['imagined']={**im,**({'already':True} if old else {})};b_=im['worth']>M.worth({f'p{i}':-SAD*n},c)
            s.r['promised']=ok=b_>0 and w['people'][i]['owes']==0
            if s.remembers is not None and w['people'][i]['owes']>0:s.r['they_owe']=True
            if ok:w['due'].append({k:q[k] for k in ('who','size','due')})
            else:w['people'][i]['against']+=.1*n
        if s.remembers is not None:s.remembers=[*s.remembers,{k:d[k] for k in ('chance','trouble') if k in d}][-REMEMBERS:]
        s.r['lived']=len(s.today);w['day']+=1;return s.r
def go(stay,days):
    for _ in range(days):stay.live()
    return stay

# ----------------------------------------------------------------------------- kept in the individual
def draft(data,seed,with_=None,folk=None):
    from tukuyo_v977.whole_state import load_soul
    from .feeling import now
    name,new_=place(seed,with_);es=Store(data).load()['entries'];e=es.get(name);x=Stay(name,json.loads(json.dumps(e or new_)),load_soul(data),now(data),folk,remembers=remembered(es),knows=known(data,es));x.of=E._seal(e) if e else None;return x
def known(data,entries,upto=None,events=None,v=2):
    """what it has found out by comparing its days so far (r46, dear.Knows)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    from .dear import before
    from . import causes,dear
    Knows=causes.Knows if v==2 else dear.Knows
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
    e=stay.e;e['stays'].append({'from':stay.began,'lived':len(stay.lived),'days':stay.steps,'remembers':remembered(o['entries']),**({'met':True} if stay.met else {}),**({'knows':True if stay.knows.v==1 else stay.knows.v} if stay.knows is not None else {}),**({'heart':stay.first} if stay.now else {})})
    while len(e['stays'])>1 and sum(len(z['days']) for z in e['stays'])>MOST:                     # the oldest stays go into what it holds; the journal has what it lived of them
        z=e['stays'][0];x=_again(data,e,z,json.loads(json.dumps(e['base'])),None,known(data,o['entries'],z['from'],v=int(z['knows'])) if z.get('knows') else None,stay.name);e['base']=json.loads(json.dumps(x.w));e['stays'].pop(0);e.setdefault('earlier',[]).append([z['from'],z['lived']])
    o['entries'][stay.name]=e;st.save(o);maybe_crash('village:after_store')
    for x in stay.lived:process_experience(data,*x[:5],law=STIRRED if len(x)>7 else CHOSE if x[5] else MET if x[6] else LAW,origin='simulated',weighed=x[5],met=x[6],stirred=x[7] if len(x)>7 else None);maybe_crash('village:after_experience')
    if (Path(data)/'v977'/'UNIFIED_STATE.json').is_file():sync(data)
    return {'ok':True,'place':stay.name,'days':stay.w['day'],'lived':len(stay.lived)}
def alone(data,seed,days):
    """g4-village: so many days in a closed village, kept"""
    if not 1<=days<=1000:raise ValueError('VILLAGE_DAYS_1_TO_1000')
    x=go(draft(data,seed),days);r=keep(data,x);z=status(data);return {**r,**z['villages'][x.name],**({'dear':z['dear']} if 'dear' in z else {})}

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
def _again(data,e,z,w,soul=None,knows=None,name='again'):
    if soul is None:soul=_souls(data,{z['from']})[0][z['from']]
    from tukuyo_v978.heart_loop import AT_FIRST
    x=Stay(name,{**{k:v for k,v in e.items() if k in ('seed','with')},'w':w},soul,z.get('heart') or AT_FIRST,Again(e['seed'],{r['day']:r for r in z['days']}),remembers=z.get('remembers'),met=bool(z.get('met')),knows=knows);return go(x,len(z['days']))
def _heart_then(data,ev,seq):
    from tukuyo_common.journal import load_events
    from tukuyo_v978.heart_loop import AT_FIRST,events_path
    n={e['event_sha256']:e['seq'] for e in ev[:seq]};em=dict(AT_FIRST)
    for e in load_events(events_path(data)) if events_path(data).is_file() else []:
        if e.get('type')=='EXPERIENCE_LOOP' and e.get('soul_event_sha256') in n:em=e['emotion']
    return em
def audit(data):
    """[what is not so]: every stay lived again from its soul as it was then"""
    try:es=Store(data).load()['entries']
    except (OSError,ValueError,KeyError,TypeError) as x:return [f'PROMISED:{x}']
    try:at={z['from'] for e in es.values() for z in e['stays']};souls,ev=_souls(data,at)
    except (KeyError,TypeError,ValueError) as x:return [f'PROMISED_SHAPE:{type(x).__name__}']
    out=[];mine=set()
    for name,e in es.items():
        try:
            w=json.loads(json.dumps(e['base']))
            for n,z in enumerate(e['stays']):
                if z['from'] not in souls:out.append(f'PROMISED_SOUL_OF_THEN:{name}:{n}');break
                if 'with' not in e and any(r['brings']!=V.day(e['seed'],r['day']) or any(v!=V.answers(e['seed'],r['day'],int(k[-1]),k[:-2]) for k,v in r['said'].items() if k[:-2]!='forgives') for r in z['days']):out.append(f'PROMISED_WORLD:{name}:{n}')
                if 'heart' in z and z['heart']!=_heart_then(data,ev,z['from']):out.append(f'PROMISED_HEART:{name}:{n}')      # what its heart was like when it came, by the heart's own record
                if 'remembers' in z:
                    b=remembered(es,z['from']);k=min(len(b),len(z['remembers']))      # the days before, as far as their record is still there
                    if len(z['remembers'])<len(b) or k and z['remembers'][-k:]!=b[-k:]:out.append(f'PROMISED_REMEMBERS:{name}:{n}')
                x=_again(data,e,z,w,souls[z['from']],known(data,es,z['from'],ev,int(z['knows'])) if z.get('knows') else None,name);w=json.loads(json.dumps(x.w));rows=ev[z['from']:z['from']+z['lived']];mine|={r['seq'] for r in rows}
                if json.loads(json.dumps(x.steps))!=z['days']:out.append(f'PROMISED_DAYS:{name}:{n}')
                if [(r['kind'],r['valence'],r['importance'],r['theme'],r['relation'],r.get('weighed'),r.get('met'),*([r['stirred']] if 'stirred' in r else [])) for r in rows]!=[tuple(q) for q in x.lived]:out.append(f'PROMISED_LIVED:{name}:{n}')
            if w!=e['w']:out.append(f'PROMISED_STATE:{name}')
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
    return {'ok':True,'villages':out,'counts_for_it':{k:round(M.counts(s,k),3) for k in M.VALUE},'vowed':[k for k in M.VOWS if M.vowed(s,k)],**({'dear':_dear(data,s)} if 'dear' in s else {})}
def _dear(data,soul):
    """what has become dear to it (dear.dearest)"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path
    from .dear import dearest,looked
    ev=load_events(event_path(data));ds=dearest(ev,soul);l=looked(ev,Store(data).load()['entries'],ds);return [{'what':k,'how_dear':v,'days':n,'good_days':l['days'][k][1],'because_of':why,'found':{p:x['is'] for p,x in l['found'].items() if p in k.split('×')}} for k,v,n,why in ds]
