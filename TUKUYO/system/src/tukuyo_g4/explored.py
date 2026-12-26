"""What it found out by itself, and with whom (r42; evidence_gen4/EXPLORING_R42_2026-12-26.md).

exploring.py is how it goes about it; this is the life of one individual with it: a place (a world with its seed, or a game with somebody),
what it holds of it, and every step it took there. A walk is lived on a draft (Walk): its soul and heart as they are, moved by every
finding as they go, by the same laws. What came of somebody's word is lived with them as a companion ('play:NAME'), apart from
what it lives of them in lessons: who is honest in a game is not believed more in lessons for it (the first judgement of r42 showed what
that does); who was wrong there more often than right is believed less in lessons too (trusting.lesson_trust).

The record (g4/explored.json) is signed like its other stores and says of every step what it went by: whom it asked, how far it believed
them, how wary and how fond of doing things itself it was, which experience of its soul was the last one then. audit() lives it all again:
the same picture, the same ways, the same findings, from the same soul; what is not so is named.
"""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from . import own,exploring as X,worlds as V

SCHEMA='tukuyo.g4.explored/1';PROVISIONS=900;MOST=2000;TWICE=2.0                    # what it takes along on a walk; how many steps of a place are kept to live again; once is a slip
GAMES={'janken':'first'}                                                            # played with somebody: the sign before their first hand
def _seal(e):return own.body_sha(e)
class Store:
    KIND,SCHEMA='explored',SCHEMA
    def __init__(s,data):s.data=Path(data);s.p=s.data/own.KINDS[s.KIND]
    def load(s):
        if not s.p.is_file():own.absent(s.data,s.KIND);return {'schema':s.SCHEMA,'entries':{},'seal':_seal({})}
        o=json.loads(s.p.read_text(encoding='utf-8'));seal=_seal(o.get('entries'))
        if o.get('schema')!=s.SCHEMA or not isinstance(o.get('entries'),dict) or o.get('seal')!=seal:raise ValueError(s.KIND.upper()+'_STORE_SEAL')
        own.check(s.data,s.KIND,seal,o.get('signed'));return o
    def save(s,o):
        o['seal']=_seal(o['entries']);s.p.parent.mkdir(parents=True,exist_ok=True);o.pop('signed',None);sg=own.sign(s.data,s.KIND,o['seal'])
        if sg:o['signed']=sg
        from tukuyo_common.atomic_fs import atomic_write_text
        atomic_write_text(s.p,json.dumps(o,ensure_ascii=False,sort_keys=True));own.written(s.data,s.KIND)

def place(world,seed=None,with_=None):
    """the name of a place, and what is kept of a new one"""
    if world not in V.WAYS or (with_ is None)==(seed is None) or with_ is not None and (world not in GAMES or not 0<len(with_)<=40):raise ValueError('EXPLORE_PLACE')
    w=X.new(len(V.WAYS[world]));return f'{world}@{with_}' if with_ is not None else f'{world}#{int(seed)}',{'world':world,**({'with':with_} if with_ is not None else {'seed':int(seed)}),'base':{'w':json.loads(json.dumps(w)),'n':0},'steps':[],'w':w}

def _hands(theirs):
    """what each of its hands gives against theirs"""
    return [6 if (i+1)%3==theirs else 2 if i==theirs else 0 for i in range(3)]
def _rel(who):
    from tukuyo_v1022.lesson_outcome import relation
    return relation(who)

class Walk:
    """steps in one place, on a draft of its soul and heart"""
    def __init__(s,name,e,soul,heart,moves=True,believes=None):
        s.name,s.e,s.w,s.soul,s.heart=name,e,e['w'],soul,dict(heart);s.world=e['world'];s.t=s.start=e['base']['n']+len(e['steps']);s.lived=[];s.new=[];s.moves=moves;s.sign=None;s.energy=PROVISIONS;s.r=None;s.believes=believes or X.believes
    def begin(s):
        """what it sees before a step, and how it is"""
        from tukuyo_v977.whole_state import temper
        if s.world in GAMES and 'with' in s.e:o={'cue':s.sign or GAMES[s.world],'size':1}
        else:o=V.observation(s.world,s.e['seed'],s.t)
        tp=temper(s.soul);s.o=o;s.r={'cue':o['cue'],'size':o['size'],'wary':tp['wariness'],'self':tp['autonomy'],'uneasy':s.heart['threat'],'soul':s.soul['update_seq'],'asked':[]};s.s=X.situation(s.w,o['cue'],tp['wariness']);return o
    def would_ask(s,people):
        """whom it asks now, or None"""
        n=s.w['ways'];done={x[0] for x in s.r['asked'] if x[1] is None};q=X.worth_asking(s.w,s.s,s.r['size'],{p:s.believes(s.soul,s.r['uneasy'],_rel(p),s.world,n) for p in people if p not in done},s.r['self'])
        if not q:return None
        s._who=q[0];return q[0][1]
    def told(s,way):
        """what they said (None: they would not say)"""
        _,who,r=s._who;s.r['asked'].append([who,way,r]);s.energy-=X.ASKING
        if way is not None:X.hear(s.w,s.s,who,way,r)
    def choose(s):s.r['way']=X.choose(s.s);return s.r['way']
    def give_up(s):
        """the step it had begun is not taken"""
        s.w=s.e['w']=_again(s.e)[0];s.r=None
    def _live(s,out,x):
        out.append(x);s.lived.append(x)
        if s.moves:
            from tukuyo_v977.whole_state import _apply_experience_mutation
            from tukuyo_v978.heart_loop import step,took
            from tukuyo_v1022.lesson_outcome import LAW
            s.soul=_apply_experience_mutation(s.soul,*x[:5],law=LAW);s.heart=step(s.heart,took(*x[:3],x[4],s.soul))
    def end(s,theirs=None):
        """what came of it, and what it lived: [(kind, valence, importance, theme, relation, about)]"""
        r=s.r;n=len(s.w['found']);was={x['n']:x.get('over') for x in s.w['found']}
        if theirs is not None:r['theirs']=theirs;o=_hands(theirs);s.sign=str(theirs);s.last=o[r['way']]
        else:
            z,c=V.settle(s.world,s.e['seed'],s.t,r['way']);s.energy+=z-c;s.last=z
            o=[round(V.outcome(s.world,s.e['seed'],s.t,i)/r['size']) for i in range(s.w['ways'])] if s.world in V.OPEN else round(z/r['size'])
        out=[]
        for k,v,i,th,who,about in X.lives(s.w,s.s,r['cue'],r['way'],o,s.world,s.t):
            s._live(out,(k,v,i,th,X.PLAY+_rel(who) if who else '',[a.replace(f'x:{s.world}:',f'x:{s.name}:') for a in about] if about else None))
        s.e['steps'].append(r);s.t+=1;s.r=None
        s.just=out;s.found=s.w['found'][n:];s.over=[x for x in s.w['found'][:n] if x.get('over')!=was[x['n']]];return out

def advice(world,seed,t,cue,who,honest):
    """what somebody in the model says: honest: how often the truth, 0 to 1"""
    k=len(V.WAYS[world]);good=V.right(world,seed,t,cue);h=V.noise('advice',world,seed,t,who);return good if h%10000<round(honest*10000) else (good+1+(h//10000)%(k-1))%k

def go(walk,steps,people=None):
    """steps of the closed world; people: {name: how often they say the truth} (a number, or by the step). Ends when what it took along is used up"""
    for _ in range(steps):
        if walk.energy<=0:break
        o=walk.begin()
        while (who:=walk.would_ask(list(people or ()))):h=people[who];walk.told(advice(walk.world,walk.e['seed'],walk.t,o['cue'],who,h(walk.t) if callable(h) else h))
        walk.choose();walk.end()
    return walk

# ----------------------------------------------------------------------------- kept in the individual
def draft(data,world,seed=None,with_=None):
    """a walk of this individual, from where it was"""
    from tukuyo_v977.whole_state import load_soul
    from .feeling import now
    name,new=place(world,seed,with_);e=Store(data).load()['entries'].get(name) or new;w=Walk(name,json.loads(json.dumps(e)),load_soul(data),now(data));w.began=w.soul['update_seq'];w.of=_seal(e) if e is not new else None;return w

def keep(data,walk):
    """all of the walk, in one transaction"""
    from .self_code import _commit_live
    return _commit_live(_keep,data,walk)
def _keep(data,walk):
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import load_soul,sync
    from tukuyo_v978.heart_loop import process_experience
    from tukuyo_v1022.lesson_outcome import LAW
    from .looking_again import look
    st=Store(data);o=st.load();old=o['entries'].get(walk.name)
    if load_soul(data)['update_seq']!=walk.began or (_seal(old) if old else None)!=walk.of:raise ValueError('EXPLORE_NOT_FROM_NOW')
    e=walk.e;more=len(e['steps'])-MOST
    if more>0:e['base']={'w':_again(e,more)[0],'n':e['base']['n']+more};e['steps']=e['steps'][more:]
    o['entries'][walk.name]=e;st.save(o);maybe_crash('explore:after_store')
    for x in walk.lived:process_experience(data,*x[:5],law=LAW,origin='teacher' if x[0]=='learning' else 'checked',about=x[5]);maybe_crash('explore:after_experience')
    seen=look(data) if any(x.get('over')=='wrong' for x in e['w']['found']) else []
    if (Path(data)/'v977'/'UNIFIED_STATE.json').is_file():sync(data)
    return {'ok':True,'place':walk.name,'steps':walk.t,'lived':len(walk.lived),**({'looked_again':seen} if seen else {})}

def alone(data,world,seed,steps,advisers=()):
    """g4-explore: so many steps in a closed world, kept"""
    people={}
    for x in advisers:
        name,eq,p=str(x).rpartition('=');name=' '.join(name.split())
        if not eq or not 0<len(name)<=40 or not p.isdigit() or int(p)>100:raise ValueError('ADVISER_IS_NAME=PERCENT')
        people[name]=int(p)/100
    if not 1<=steps<=2000:raise ValueError('EXPLORE_STEPS_1_TO_2000')
    w=draft(data,world,seed);n=w.t;go(w,steps,people);r=keep(data,w)
    return {**r,'walked':w.t-n,'gained':w.energy-PROVISIONS,**status(data)['places'][w.name]}

def finding(entries,i):
    """the finding an experience is about ('x:PLACE:N'), or None"""
    name,_,n=i[2:].rpartition(':');e=entries.get(name);return next((x for x in e['w']['found'] if str(x['n'])==n),None) if e else None

# ----------------------------------------------------------------------------- lived again
def _again(e,upto=None):
    """(what it holds after the steps, what is not as it was): from the record alone"""
    w=json.loads(json.dumps(e['base']['w']));bad=[];world=e['world'];n0=e['base']['n']
    for i,r in enumerate(e['steps'][:upto]):
        t=n0+i
        if 'seed' in e:
            o=V.observation(world,e['seed'],t)
            if (o['cue'],o['size'])!=(r['cue'],r['size']):bad.append(f'SEEN:{t}')
        elif r['cue'] not in ((str(e['steps'][i-1]['theirs']) if i else r['cue']),GAMES[world]):bad.append(f'SEEN:{t}')
        s=X.situation(w,r['cue'],r['wary'])
        for who,way,p in r['asked']:
            if not X.worth_asking(w,s,r['size'],{who:p},r['self']):bad.append(f'ASKED:{t}')
            if way is not None:X.hear(w,s,who,way,p)
        if X.choose(s)!=r['way']:bad.append(f'WAY:{t}')
        if 'seed' in e:o=[round(V.outcome(world,e['seed'],t,j)/r['size']) for j in range(w['ways'])] if world in V.OPEN else round(V.outcome(world,e['seed'],t,r['way'])/r['size'])
        else:o=_hands(r['theirs'])
        X.lives(w,s,r['cue'],r['way'],o,world,t)
    return w,bad

def audit(data):
    """[what is not so]: everything it found out, lived again from its record and its soul as it was"""
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path,_replay_experience,_default_soul,temper
    try:es=Store(data).load()['entries']
    except (OSError,ValueError,KeyError,TypeError) as x:return [f'EXPLORED:{x}']
    out=[];ev=load_events(event_path(data)) if event_path(data).is_file() else [];need={};of={}
    for name,e in es.items():
        try:
            w,bad=_again(e);out+=[f'EXPLORED_{b.split(":")[0]}:{name}:{b.split(":")[1]}' for b in bad]
            if w!=e['w']:out.append(f'EXPLORED_STATE:{name}')
        except (KeyError,TypeError,ValueError,IndexError,ZeroDivisionError) as x:out.append(f'EXPLORED_SHAPE:{name}:{type(x).__name__}');continue
        for r in e['steps']:need.setdefault(r['soul'],[]).append((name,e,r))
        of.update({f'x:{name}:{f["n"]}':f for f in e['w']['found']})
    said={i:x for x in ev for i in x.get('about') or () if i.startswith('x:')}
    for i in sorted(set(said)|set(of)):
        if i not in said or i not in of or (said[i]['kind']=='learning')!=bool(of[i].get('told_by')):out.append(f'EXPLORED_SOUL:{i}')
    if need:                                                                        # its soul as it was at each step
        s=_default_soul({'individual_id':ev[0]['individual_id']}) if ev else None;seqs=set(need);max_=max(seqs)
        for k in range(0,max_+1):
            if k:
                if k>len(ev):out.append('EXPLORED_SOUL_OF_THEN');break
                s=_replay_experience(s,ev[k-1],ev[:k-1] if ev[k-1].get('again') else None)
            for name,e,r in need.get(k,()):
                if s is None:continue                                               # no journal: nothing it lived, a newborn
                tp=temper(s)
                if (tp['wariness'],tp['autonomy'])!=(r['wary'],r['self']) or any(X.believes(s,r['uneasy'],_rel(who),e['world'],e['w']['ways'])!=p for who,_,p in r['asked']):out.append(f'EXPLORED_SOUL_OF_THEN:{name}');need[k]=[];break
    return out

def status(data):
    """for every place: the steps, what it holds, what it found and what became of it"""
    out={}
    for name,e in Store(data).load()['entries'].items():
        w=e['w'];f=w['found'];out[name]={'world':e['world'],**({'with':e['with']} if 'with' in e else {}),'steps':e['base']['n']+len(e['steps']),'found':len(f),'by_itself':sum('told_by' not in x for x in f),'told':sum('told_by' in x for x in f),'then_changed':sum(x.get('over')=='changed' for x in f),
            'wrong_from_the_start':sum(x.get('over')=='wrong' for x in f),'asked':dict(w['asked']),'knows_now':{k:s['sure'] for k,s in sorted(w['signs'].items()) if s['sure'] is not None and s['goal'] is None},'wants_to_find_out':{k:s['goal']['why'] for k,s in sorted(w['signs'].items()) if s['goal']},'changes_about_every':round(w['visits']/w['changes'])}
    return {'ok':True,'places':out}
