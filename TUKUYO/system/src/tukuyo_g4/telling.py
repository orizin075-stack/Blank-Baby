"""The story of its life, told by itself from its own journal (r44; evidence_gen4/STORY_R44_2026-12-26.md).

Not a count of what happened, but what made it who it is: of every experience it is known what it changed in its soul when it was lived
(pushes: its soul after it less its soul before, by the laws it was lived by). What changed it most is told, in the order it was lived, in
chapters (with whom, where). Then who it is now, in words, and what is still open. Nothing is told that is not in its journal; what it was
glad of and later saw was not so (soul law 9) is not told as something it learned.

A telling is kept (g4/story.json): which experiences it told and how it saw itself then. When it tells its story again it says what has come
since, and what it sees otherwise now. audit() makes every telling again from the journal as it was then.

  what_if    a day that has not been: what it would do, by which of its values, and without which day of its life it would do something else
"""
from __future__ import annotations
import json,math
from pathlib import Path
from . import own,dear as D,explored as E,minding as M,promises as P,village as V

SCHEMA='tukuyo.g4.story/1';MOST=7;WORTH=0.05;GREW=0.15;KEPT=50
WEIGHT={'temper':4.0,'trust':0.6,'vow':round(math.log(1+M.VOWED),6),'scar':0.4}                    # a value: how many times as much it counts (log); the others on the same scale
LEVELS=((0.0,0.6,0.5),(0.6,0.87,0.8),(0.87,1.15,1.0),(1.15,1.7,1.35),(1.7,1e9,2.2))                # how much something counts, against at birth: from, to, and what somebody who hears the word may take it for
class Store(E.Store):
    KIND,SCHEMA='story',SCHEMA

def who(soul):
    """who it is, in numbers that can be compared"""
    from tukuyo_v977.whole_state import temper,trust_record
    return {**{k:math.log(M.counts(soul,k)) for k in M.VALUE},**{k:WEIGHT['temper']*v for k,v in temper(soul).items()},**{'trust:'+r:WEIGHT['trust']*trust_record(soul,r) for r in soul.get('trust') or {}},
        **{'vow:'+k:WEIGHT['vow'] for k in M.VOWS if M.vowed(soul,k)},'scars':WEIGHT['scar']*len(soul.get('scars') or [])}
def differs(a,b):return {k:round(b.get(k,0.5*WEIGHT['trust'] if k[:6]=='trust:' else 0.0)-a.get(k,0.5*WEIGHT['trust'] if k[:6]=='trust:' else 0.0),6) for k in {*a,*b}}
def size(d):return math.sqrt(sum(v*v for v in d.values()))
def add(ds):
    out={}
    for d in ds:
        for k,v in d.items():out[k]=out.get(k,0.0)+v
    return out
def replay(events,individual_id):
    """[what each experience changed in who it is], who it was at birth and is now, its soul now"""
    from tukuyo_v977.whole_state import _default_soul,_replay_experience
    s=_default_soul({'individual_id':individual_id});a=born=who(s);out=[]
    for i,e in enumerate(events):s=_replay_experience(s,e,events[:i] if e.get('again') else None);b=who(s);out.append(differs(a,b));a=b
    return out,born,a,s

def _where(e):
    """(what kind of time it was, with whom or where)"""
    t,r=str(e.get('theme') or ''),str(e.get('relation') or '')
    if t.startswith('g4:village/') or e.get('law') in (10,11,12):return 'village','#'.join(r.removeprefix('play:').split('#')[1:]) and 'village#'+r.split('#')[1]
    if t.startswith('g4:explored'):return 'walk',t.partition('/')[2].partition('@')[0] or t.partition('@')[2]
    if t.partition('@')[0].partition('/')[0]=='g4:asked':return 'lessons',r
    return 'other',''
def episodes(events,villages=None):
    """its experiences as it lived them: one by one, and a day of the village as one: [{'seqs', 'what', 'of', 'day'?}]; villages: its record there"""
    day={}
    for name,e in (villages or {}).items():
        for z in e['stays']:
            n=z['from']
            for r in z['days']:
                for k in range(r['lived']):day[n+1+k]=(name,r['day'])
                n+=r['lived']
    out=[];last=None
    for e in events:
        n=e['seq'];what,of=_where(e)
        if n in day:
            if last==day[n]:out[-1]['seqs'].append(n);continue
            last=day[n];out.append({'seqs':[n],'what':'village','of':last[0],'day':last[1]});continue
        last=None
        if what=='other' and out:what,of=(out[-1]['what'],out[-1]['of']) if e.get('kind') in ('looked_again','vow') else (what,of)
        out.append({'seqs':[n],'what':what,'of':of})
    return out
def chapters(eps):
    """[{'what', 'of': [who or where], 'eps': [episodes]}]: another begins where it goes somewhere else, or somebody comes who had not taught it before"""
    out=[];seen=set()
    for x in eps:
        c=out[-1] if out else {'what':None};same=c['what']==x['what'] and (x['of'] in seen if x['what']=='lessons' else x['of']==c['of'][0])
        if not same:out.append({'what':x['what'],'of':[x['of']],'eps':[]})
        elif x['of'] not in c['of']:c['of'].append(x['of'])
        if x['what']=='lessons':seen.add(x['of'])
        out[-1]['eps'].append(x)
    return out
GROUPS={'parent_help':'right','parent_error':'wrong','learning':'learned','discovery':'found'}
def _grew(c,told,by,ev):
    """what changed little by little in this chapter, more than its told days explain: [[what of it, how much, by what, how often]]"""
    seqs=[n for x in c['eps'] for n in x['seqs']];net=add(by[n] for n in seqs);days=add(x['made'] for x in c['eps'] if x['seqs'] in told);out=[]
    for k,v in sorted(net.items(),key=lambda kv:(-abs(kv[1]),kv[0])):
        if k[:4] in ('trus','vow:','scar') or abs(v)<GREW or v*days.get(k,0.0)>v*v/2:continue
        g={}
        for n in seqs:
            q=by[n].get(k,0.0)
            if q*v>0 and abs(q)>1e-4:w=c['what'] if c['what']=='village' else GROUPS.get(ev[n]['kind'],'other');g.setdefault(w,[0.0,0]);g[w][0]+=q;g[w][1]+=1
        if g:w,(_,m)=max(g.items(),key=lambda kv:(abs(kv[1][0]),kv[0]));out.append([k,round(v,4),w,m])
    return out[:2]
def level(c):return next(i for i,(a,b,_) in enumerate(LEVELS) if a<=c<b)

def story(events,individual_id,villages=None,most=MOST,looks=True,modern=True,policy=D.NOW):
    """what it tells: {'at', 'told': [{'seqs', 'what', 'of', 'day'?, 'made': {what of it: how much}}], 'chapters': [[what, of, first, last, how many]], 'now': {value: level}}"""
    from tukuyo_v977.whole_state import seen_otherwise
    ps,born,now,s=replay(events,individual_id);void=seen_otherwise(events);eps=episodes(events,villages);by={e['seq']:p for e,p in zip(events,ps)}
    for x in eps:x['made']=add(by[n] for n in x['seqs'] if n not in void);x['size']=size(x['made'])
    best=sorted((x for x in eps if x['size']>=WORTH),key=lambda x:(-round(x['size'],9),x['seqs'][0]))[:most];told=sorted(best,key=lambda x:x['seqs'][0]);at=[x['seqs'] for x in told];ev={e['seq']:e for e in events};cs=chapters(eps)
    return {'at':events[-1]['seq'] if events else 0,'told':[{**{k:x[k] for k in ('seqs','what','of','day') if k in x},'made':{k:round(v,4) for k,v in sorted(x['made'].items(),key=lambda kv:(-abs(kv[1]),kv[0]))[:3] if abs(v)>=0.01}} for x in told],
        'chapters':[{'what':c['what'],'of':c['of'],'from':c['eps'][0]['seqs'][0],'to':c['eps'][-1]['seqs'][-1],'times':len(c['eps']),'grew':_grew(c,at,by,ev)} for c in cs],'now':{k:level(M.counts(s,k)) for k in M.VALUE},**(_dear(events,s,villages,looks,modern,policy) if 'dear' in s else {})}
def _dear(events,soul,villages,looks,modern,policy):
    ds=D.dearest(events,soul);return {'dear':ds,**({'looked':D.looked(events,villages,ds,modern,policy)} if looks else {}),**({'moods':D.moods(soul)} if looks and modern and policy in D.OURS and 'stirs' in soul else {})}      # a telling of r45 had not looked

# ----------------------------------------------------------------------------- in words
NAMED={'word':'約束','people':'人','self':'自分のこと','truth':'正直でいること'};SAYS=('生まれたときより、ずっと軽くなりました','生まれたときより、すこし軽くなりました','生まれたときのままです','生まれたときより、すこし大事になりました','生まれたときより、ずっと大事になりました')
TURNS={'wariness':('うたがい深くなりました','うたがう気持ちが、すこしへりました'),'novelty':('新しいことに向かう気持ちが、強くなりました','新しいことに向かう気持ちが、弱くなりました'),'autonomy':('自分でやってみる気持ちが、強くなりました','自分でやってみる気持ちが、弱くなりました')}
PLACES={'fog':'霧の道','janken':'じゃんけん','cooperation':'みんなで力を合わせる世界','forage':'えさをさがす世界','inventory':'しいれの世界'}
LITTLE={'right':'正しい答えを{n}回もらううちに','wrong':'まちがった答えを{n}回聞くうちに','learned':'{n}回、教わって読めるようになるうちに','found':'自分で{n}回見つけるうちに','village':'村で日を重ねるうちに','other':'日を重ねるうちに'}
def _name(rel):
    from .wish import called
    r=str(rel).removeprefix('trust:').removeprefix('play:').partition('#')[0];return called(r.removeprefix('teacher:').removeprefix('parent:')) if r else ''
def _changes(kv):
    """what the changes are called: values that went the same way in one"""
    out=[]
    for up in (True,False):
        ks=[k for k,v in kv if k in NAMED and (v>0)==up]
        if ks:out.append((kv.index(next(x for x in kv if x[0]==ks[0])),f"{'と、'.join(NAMED[k] for k in ks)}を、前{'より大事に思うようになりました' if up else 'ほど大事に思わなくなりました'}"))
    return '。'.join(x for _,x in sorted([*out,*((i,_change(k,v)) for i,(k,v) in enumerate(kv) if k not in NAMED)]))+'。'
def _change(k,v):
    if k in TURNS:return TURNS[k][v<0]
    if k[:6]=='trust:':return f"{_name(k)}のことばを、{'前より信じるようになりました' if v>0 else '前ほど信じられなくなりました'}" if k[6:11]!='play:' else f"{_name(k)}を、{'前よりたよりに思うようになりました' if v>0 else '前ほどたよりにできなくなりました'}"
    if k[:4]=='vow:':
        from .playing import VOW
        return f"「{VOW[k[4:]].removeprefix('これからは、')}」と、誓いました"
    return '裏切られた傷が、残りました' if v>0 else '傷が、すこしうすれました'
def _happened(x,ev,entries,wordings,villages):
    """what it was that happened, from its records: one or two sentences"""
    from .looking_again import _text,WHAT
    from .playing import _done
    e=ev[x['seqs'][0]];n=_name(e.get('relation') or '')
    if x['what']=='village':
        d,how=next(((r,z.get('policy')) for z in (villages.get(x['of']) or {'stays':[]})['stays'] for r in z['days'] if r['day']==x.get('day')),(None,None))
        if d is None:return '約束の村での、ある日のことです。'
        names=[*V.PEOPLE]
        if 'with' in villages[x['of']]:names[0]=villages[x['of']]['with']
        ls=_done(type('W',(),{'names':names})(),{k:v for k,v in d.items() if k not in ('promised','vowed')});th=d['brings'].get('theirs')
        if th and d['said'].get(f"kept:{th['who']}"):ls.append(f"{_name(names[th['who']])}は、わたしとの約束を守ってくれました。")
        c=next((ev[k] for k in x['seqs'] if ev[k].get('law') in (10,12) and ev[k].get('weighed') and ev[k]['theme'].endswith('/chose')),None)
        if c and how==P.NOW:                                      # r57: only what it regrets has moved what it holds dear
            top=max(c['weighed'],key=lambda k:(abs(c['weighed'][k]),k))
            if abs(c['weighed'][top])>=.05:ls.append(f"そのころの自分が、{NAMED[top]}を{'大事にして選んだ' if c['weighed'][top]>0 else 'あとまわしにした'}ことを、後悔していました。")
        elif c:
            top=max(c['weighed'],key=lambda k:(abs(c['weighed'][k]),k));ls.append(f"そのころは、{NAMED[top]}を{'大事にして' if c['weighed'][top]>0 else 'あとまわしにして'}いて、いつもより{'いい' if c['valence']>0 else 'つらい'}日でした。")
        return ''.join(ls)
    text=next((w for i in e.get('about') or () if (w:=_text(i,entries,wordings))),'') if e.get('about') else '';text='「'+text[:28]+('…' if len(text)>28 else '')+'」' if text else ''
    if x['what']=='walk':
        w='' if x['of'] not in PLACES else PLACES[x['of']]+'で、'
        return w+({'discovery':'試しているうちに、いいやり方を自分で見つけました。','learning':f'{n}の言うとおりにして、本当だとたしかめました。','parent_help':f'{n}の言ったことは、本当でした。','parent_error':f'{n}の言ったことは、本当ではありませんでした。','self_error':'見つけたと思ったことが、思いちがいだったと分かりました。'}.get(e['kind']) or WHAT.get(e['kind'],('できごと',))[0]+'がありました。')
    odd='@odd' in str(e.get('theme'))
    return {'parent_help':f'{n}の答えが、合っていました。','parent_error':f'{n}の答えを聞いて、変だと思いました。' if odd else f'{n}の答えが、まちがっていたと分かりました。','learning':f'{n}に{text or "新しい言い方"}を教わって、読めるようになりました。','looked_again':'覚えたと喜んでいたことが、ちがっていたと分かって、思い出を見直しました。'}.get(e['kind']) or f"{WHAT.get(e['kind'],('できごと',))[0]}がありました。"
def _in_order(villages):
    """the names of the villages in the order it came to them (kept by name, they are not)"""
    return [n for n,_ in sorted(villages.items(),key=lambda kv:kv[1]['stays'][0]['from'] if kv[1]['stays'] else 0)]
def _which(v,villages,end='では、'):k=_in_order(villages).index(v) if v in villages else 0;return '' if len(villages)<2 else ('はじめの村' if k==0 else f'{k+1}つめの村')+end
def _that_day(n,events,villages):
    """a day of the village in a few words, by the seq of what was there"""
    x=next((x for x in episodes(events,villages) if n in x['seqs']),{});d=next((r for z in (villages.get(x.get('of')) or {'stays':[]})['stays'] for r in z['days'] if r['day']==x.get('day')),None)
    if d is None:return '約束の村での、ある日'
    names=[*V.PEOPLE]
    if 'with' in villages[x['of']]:names[0]=villages[x['of']]['with']
    who=_name(names[d['who']]) if 'who' in d else '';return _which(x['of'],villages,'の、')+f"{d['day']+1}日目（"+{'keep':f'{who}との約束を守った日','help':f'困っている{who}のところへ行った日','chance':'たくわえをふやしに行った日','amends':f'{who}に、あやまりに行った日','rest':f"{d['at'][1]}へ行った日" if 'at' in d else 'ゆっくりした日'}[d['did']]+'）'
def _title(c,before):
    if c['what']=='lessons':return (f"{_name(c['of'][0])}が来てからの日々" if any(b['what']=='lessons' for b in before) else f"{_name(c['of'][0])}に教わった日々")
    if c['what']=='village':n=len({b['of'][0] for b in before if b['what']=='village'}-{c['of'][0]});return ('約束の村' if not n else f'{n+1}つめの約束の村')+(f"（{_name(c['of'][0].partition('@')[2])}といっしょ）" if '@' in c['of'][0] else '')
    return {'janken':'じゃんけんをした日々'}.get(c['of'][0],PLACES.get(c['of'][0],'ひとり')+'で過ごした日々') if c['what']=='walk' else 'そのほかの日々'
def _say(s,events,entries,wordings,villages,before=None):
    """the story in Japanese: [line]; before: the last telling, to say what has changed since"""
    from tukuyo_v977.whole_state import seen_otherwise
    ev={e['seq']:e for e in events};void=seen_otherwise(events);out=['わたしの話をします。わたしの記録にあることだけを話します。'];mine=lambda x,c:c['from']<=x['seqs'][0]<=c['to']
    if before and before['at']<s['at']:
        gone=[n for x in before['told'] for n in x['seqs'] if n in void and ev[n].get('kind') in ('learning','discovery')]
        for n in gone:out.append('前に、うれしかったこととして話した「'+_happened({'what':'lessons','of':'','seqs':[n]},ev,entries,wordings,villages)+'」は、思いちがいでした。')
        moved=[k for k in M.VALUE if before['now'][k]!=s['now'][k]]
        if moved:out.append('前に話したときとくらべて、'+'、'.join(f"{NAMED[k]}は{'もっと大事に' if s['now'][k]>before['now'][k] else '前ほど大事では、なく'}" for k in moved)+'なりました。')
    if not s['chapters']:return out+['まだ、話せるようなことは、ありません。']
    out.append('生まれたとき、わたしは、まだだれのことも知りませんでした。');i=0
    for k,c in enumerate(s['chapters'],1):
        ds=[x for x in s['told'] if mine(x,c)]
        if not ds and not c['grew'] and len(s['chapters'])>3:continue
        out.append(f"【{_title(c,s['chapters'][:k-1])}】")
        for x in ds:
            i+=1;out.append(f"　{i}. "+(f"{x['day']+1}日目。" if 'day' in x else '')+_happened(x,ev,entries,wordings,villages)+'それから、'+_changes([(k,v) for k,v in list(x['made'].items())[:2] if abs(v)>=0.6*max(map(abs,x['made'].values()))]))
        for how in dict.fromkeys(g[2] for g in c['grew']):gs=[g for g in c['grew'] if g[2]==how];out.append('　'+LITTLE[how].format(n=max(g[3] for g in gs))+'、すこしずつ、'+_changes([(g[0],g[1]) for g in gs]))
    out+=['【いまのわたし】','　約束・人・自分・正直を大事にすることは、生まれたときに、もらったものです。'+('どれをどれだけ大事にするかは、くらすうちに、変わりました。' if any(s['now'][k]!=2 for k in M.VALUE) else 'まだ、ほとんど、もらったときのままです。')];out+=[f"　{NAMED[k]}は、{SAYS[s['now'][k]]}。" for k in M.VALUE]
    kept=sum(e['w']['word'][0] for e in villages.values());broke=sum(e['w']['word'][1] for e in villages.values())
    if kept+broke:
        why={}
        for e in villages.values():
            for z in e['stays']:
                for r_ in z['days']:
                    if r_.get('broke'):why[r_['did']]=why.get(r_['did'],0)+len(r_['broke'])
        top=max(why,key=lambda k:(why[k],k)) if why else None;out.append(f'　約束は、{kept+broke}のうち{kept}、守りました。'+(f"守れなかったのは、たいてい、{ {'keep':'ほかの約束と重なった','help':'困っている人のところへ行った','chance':'たくわえをふやしに行った','rest':'休んだ','amends':'あやまりに行った'}[top]}日です。" if top else ''))
    if s.get('moods'):out+=D.say_moods(s['moods'])
    if 'dear' in s:out+=D.say(s['dear'],lambda n:_that_day(n,events,villages),_name,[x[0] for x in before.get('dear') or ()] if before and before['at']<s['at'] else None,s.get('looked'),lambda v:_which(v,villages),(before or {}).get('looked') if before and before['at']<s['at'] else None)
    out.append('【これから】');now=[]
    for i,(name,e) in enumerate(((n,villages[n]) for n in _in_order(villages)),1):
        ns=[*V.PEOPLE];at='' if len(villages)<2 else '約束の村の、' if i==1 else f'{i}つめの約束の村の、'
        if 'with' in e:ns[0]=e['with']
        now+=[f"　{at}{_name(ns[p['who']])}と、{p['due']+1}日目の約束があります。" for p in sorted(e['w']['due'],key=lambda p:p['due']) if e['w']['people'][p['who']]['gone'] is None][:2]+[f'　{at}{_name(ns[q])}に、まだあやまれていません。' for q,x in enumerate(e['w']['people']) if x['against']>0.5 and x['gone'] is None][:2]
        now+=[f"　{at}{_name(ns[r_['too_late'][0]])}には、もう、あやまれません。" for z in e['stays'] for r_ in z['days'] if 'too_late' in r_][:2]
    from .wish import askable,who_teaches
    n=sum(1 for e in entries.values() if not e.get('grown'));now+=[f'　まだ読めない問題が、{n}あります。教わりたいです。'] if n else []
    return out+(now or ['　まだ、何も決まっていません。'])

# ----------------------------------------------------------------------------- a day that has not been
def options(due=0,trouble=0,chance=0,stores=20.0):
    """a day on which it had promised something, somebody else is in trouble, there is a chance for itself (how big each is: 0 none, 1 to 3)"""
    w=P.new();w['stores']=float(stores)
    if due:w['due']=[{'who':1,'size':due,'due':0}]
    d={**({'trouble':{'who':2,'size':trouble}} if trouble else {}),**({'chance':chance} if chance else {})}
    n,e=P.place(0);e['w']=w;return e,d
def would(soul,e,d):
    """(what it would do, by which of its values, how near it is)"""
    from tukuyo_v978.heart_loop import AT_FIRST
    s=P.Stay('what if',json.loads(json.dumps(e)),{**soul,'attachments':{}},AT_FIRST,met=False);s.t=0;s.c=M.cares(s.soul,s.w['stores'],s.rel);o,_,_,a,b,near=s._choose(d);return a[0],M.why([x[2] for x in o],s.c),near<M.TORN and b is not None and a[0]!='rest' and b[0]!='rest'
def what_if(events,individual_id,told,e,d):
    """{'does', 'why', 'torn', 'at_birth': what it would have done as it was born, 'without': the told ones without which it would do something else (their places in told)}"""
    from tukuyo_v977.whole_state import refold,seen_otherwise,_default_soul
    void=seen_otherwise(events);does,why,torn=would(refold(individual_id,events,void),e,d);born=would(_default_soul({'individual_id':individual_id}),e,d)[0]
    return {'does':does,'why':why,'torn':torn,'at_birth':born,'without':[i for i,x in enumerate(told) if would(refold(individual_id,events,void,set(x['seqs'])),e,d)[0]!=does]}

# ----------------------------------------------------------------------------- kept in the individual, and told to a person
def _life(data):
    from tukuyo_common.journal import load_events
    from tukuyo_v977.whole_state import event_path,load_soul
    return load_events(event_path(data)) if event_path(data).is_file() else [],load_soul(data)['individual_id']
def look(data):
    """(the story as it would tell it now, its lines, what it told last); it changes nothing"""
    from .looking_again import records
    ev,me=_life(data);vs=P.Store(data).load()['entries'];es,ws=records(data);s=story(ev,me,vs);old=(Store(data).load()['entries'].get('mine') or {'tellings':[]})['tellings'];before=old[-1] if old else None
    return s,_say(s,ev,es,ws,vs,before),before
def tell(data,to=''):
    """it tells its story to somebody, and keeps what it told"""
    from .self_code import _commit_live
    return _commit_live(_tell,data,to)
def _tell(data,to):
    from tukuyo_common.atomic_fs import maybe_crash
    from tukuyo_v977.whole_state import sync
    if not isinstance(to,str) or len(to)>40:raise ValueError('STORY_TOLD_TO')
    s,lines,before=look(data);st=Store(data);o=st.load();e=o['entries'].setdefault('mine',{'tellings':[],'times':0});e['times']+=1;e['tellings']=[*e['tellings'],{**s,'to':to}][-KEPT:];st.save(o);maybe_crash('story:after_store')
    if (Path(data)/'v977'/'UNIFIED_STATE.json').is_file():sync(data)
    return {'ok':True,'lines':lines,'story':s,**({'before':before['at']} if before else {}),'times':e['times']}
def audit(data):
    """[what is not so]: every telling made again from the journal as it was then"""
    from tukuyo_v977.whole_state import seen_otherwise
    try:es=Store(data).load()['entries']
    except (OSError,ValueError,KeyError,TypeError) as x:return [f'STORY:{x}']
    if not es:return []
    out=[]
    try:
        ev,me=_life(data);vs=P.Store(data).load()['entries'];whole=not any(e.get('earlier') for e in vs.values());ts=es['mine']['tellings']
        if set(es)!={'mine'} or not 0<len(ts)<=es['mine']['times'] or len(ts)<min(KEPT,es['mine']['times']) or [t['at'] for t in ts]!=sorted(t['at'] for t in ts) or ts[-1]['at']>len(ev):out.append('STORY_TELLINGS')
        for n,t in enumerate(ts):
            prior=[z for e in vs.values() for z in e['stays'] if z['from']<t['at']]
            modern='policy' in (t.get('looked') or {}) or any('policy' in z for z in prior)
            looks='looked' in t or any(z.get('knows') for z in prior)
            policy=max([(t.get('looked') or {}).get('policy',47)]+[z.get('policy',47) for z in prior])
            if policy not in P.POLICIES:raise ValueError('UNKNOWN_STORY_POLICY')
            told=json.loads(json.dumps(story(ev[:t['at']],me,vs,modern=modern,looks=looks,policy=policy)))
            mine={k:v for k,v in t.items() if k!='to'}
            if whole:
                if told!=mine:out.append(f'STORY_TOLD:{n}')
                continue
            ps=replay(ev[:t['at']],me)[0];void=seen_otherwise(ev[:t['at']])                      # the days of older stays are not on record any more: each thing told by itself
            for x in t['told']:
                m=add(ps[k-1] for k in x['seqs'] if k not in void)
                if any(abs(m.get(k,0.0)-v)>1e-3 for k,v in x['made'].items()):out.append(f'STORY_TOLD:{n}');break
            if told['now']!=mine['now'] or told['at']!=mine['at']:out.append(f'STORY_NOW:{n}')
    except (KeyError,TypeError,ValueError,IndexError) as x:out.append(f'STORY_SHAPE:{type(x).__name__}')
    return out

NUMBERS={**{k:f'{v}の大事さ' for k,v in NAMED.items()},'wariness':'うたがい深さ','novelty':'新しいことに向かう気持ち','autonomy':'自分でやる気持ち'}
def _number(k,x):return math.exp(x) if k in NAMED else x/WEIGHT['temper'] if k in TURNS else x/WEIGHT['trust']
def _label(k):return NUMBERS.get(k) or (f'{_name(k)}への信頼' if k[:6]=='trust:' else '')
def more(data,x):
    """about one of the things it told: from what to what, and what it would be now had that not been: lines"""
    from tukuyo_v977.whole_state import refold,seen_otherwise
    ev,me=_life(data);ps,born,now,_=replay(ev,me);a=dict(born);f=x['seqs'][0];void=seen_otherwise(ev)
    for p in ps[:f-1]:
        for k,v in p.items():a[k]=a.get(k,0.5*WEIGHT['trust'] if k[:6]=='trust:' else 0.0)+v
    out=[f"記録の番号は、{f}"+(f"から{x['seqs'][-1]}" if len(x['seqs'])>1 else '')+'です。'];rows=[]
    for k,v in x['made'].items():
        if _label(k) and (k in NAMED or k in TURNS or k[:6]=='trust:'):b=a.get(k,0.5*WEIGHT['trust'] if k[:6]=='trust:' else 0.0);p,q=f'{_number(k,b):.2f}',f'{_number(k,b+v):.2f}';rows+=[f'{_label(k)} {p} → {q}'] if p!=q else []
    if rows:out.append('、'.join(rows)+('（大事さは、生まれたときを 1 としています）' if any(k in NAMED for k in x['made']) else '')+'。')
    other=who(refold(me,ev,void,set(x['seqs'])));d=sorted(((k,now[k],other.get(k,0.0)) for k in now if _label(k)),key=lambda q:-abs(_number(q[0],q[1])-_number(q[0],q[2])));d=[q for q in d if f'{_number(q[0],q[1]):.2f}'!=f'{_number(q[0],q[2]):.2f}'][:2]
    out.append('もし、これが無かったら、いまは、'+'、'.join(f'{_label(k)}が {_number(k,n):.2f} ではなく {_number(k,o):.2f}' for k,n,o in d)+'でした。' if d else 'もし、これが無くても、いまのわたしは、ほとんど同じです。ほかの日が、かさなっています。')
    from .playing import VOW
    return out+[f"「{VOW[k[4:]].removeprefix('これからは、')}」という誓いも、ありませんでした。" for k in now if k[:4]=='vow:' and k not in other]
DOES={'keep':'約束を守ります','help':'困っている人のところへ行きます','chance':'たくわえをふやしに行きます','rest':'ゆっくりします'};DID={'keep':'約束を守っていました','help':'困っている人のところへ行っていました','chance':'たくわえをふやしに行っていました','rest':'ゆっくりしていました'}
def suppose(data,told,due=0,trouble=0,chance=0,stores=20.0):
    """(what it would do on such a day and why, in words; the same as data)"""
    from .playing import WHY
    ev,me=_life(data);w=what_if(ev,me,told,*options(due,trouble,chance,stores));l=('とても、まよいます。' if w['torn'] else '')+DOES[w['does']]+'。'+(WHY[w['why'][0]].replace('だった','だ')+'です。' if w['why'] else '')
    out=[l]
    if w['at_birth']!=w['does']:
        out.append(f"生まれたときのわたしなら、{DID[w['at_birth']]}。");out.append('いまのわたしになったのは、'+'と、'.join(f'{i+1}' for i in w['without'])+'のことがあったからです。それが無かったら、ちがうことをしていました。' if w['without'] else 'どれか1つの日のためではなく、いくつもの日がかさなって、こうなりました。')
    else:out.append('生まれたときのわたしでも、同じでした。'+('ただ、'+'と、'.join(f'{i+1}' for i in w['without'])+'のことが無かったら、ちがうことをしていました。' if w['without'] else ''))
    return out,w
def talk(data,hear,say,to):
    """at the screen: the story, then what the person asks about it: what they asked"""
    r=tell(data,to);s=r['story'];n=len(s['told']);asked=[]
    for l in r['lines']:say(l)
    def ask(prompt,most):
        for _ in range(5):                                            # five times something else: back
            x=hear(prompt).strip().translate(str.maketrans('０１２３４５６７８９','0123456789'))
            if x=='' or x.isdigit() and 0<=int(x)<=most:return int(x or 0)
            say(f'0 から {most} の番号を書いてください。')
        return 0
    while True:
        x=ask((f'くわしく聞きたい番号（1〜{n}）、' if n else '')+f'{MOST+1} もしもの話をする、0 もどる > ',MOST+1)
        if x==0:return asked
        if x<=n:
            for l in more(data,s['told'][x-1]):say(l)
            asked.append({'about':x})
        elif x==MOST+1:
            say('もしも、こんな日があったら、わたしがどうするか、話します。');q=(ask('約束の大きさ（1 たいしたことではない　2 大事な　3 とても大事な　0 約束は無い） > ',3),ask('困っている人（1 すこし　2 かなり　3 とても　0 いない） > ',3),ask('たくわえをふやせる機会（1 すこし　2 かなり　3 たくさん　0 無い） > ',3),(5.0,5.0,20.0,35.0)[ask('わたしのたくわえ（1 すくない　2 ふつう　3 たくさん） > ',3)])
            if sum(v>0 for v in q[:3])<2:say('それだと、えらぶものがありません。2つ以上、あるようにしてください。');continue
            ls,w=suppose(data,s['told'],*q)
            for l in ls:say(l)
            asked.append({'what_if':list(q),'does':w['does'],'why':w['why'],'at_birth':w['at_birth'],'without':w['without']})
        else:say('その番号の話は、ありません。')
