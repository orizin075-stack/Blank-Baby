#!/usr/bin/env python3
"""r45: can something become dear to it that nobody gave it, for reasons out of its own life, and does it stay so when its place changes?
(criteria Y1-Y13, evidence_gen4/DEAR_R45_2026-12-27.md section 4)

  dear_study.py --part lives|elsewhere|real --shard I/4 --out part.json
  dear_study.py --part odd --out part.json
  dear_study.py --part lessons --kind KIND --shard I/16 --out part.json
  dear_study.py --part life|broken|cuts --individual DIR --work NEW --out part.json --runtime-trust-file F
  dear_study.py --part before --individual R44_DIR --old OLD_TREE --work NEW --out part.json --runtime-trust-file F
  dear_study.py --part screen --work NEW --out part.json --runtime-trust-file F
  dear_study.py --join part.json ... --out report.json   (with doubt_study.py --part laws)

lives     400 villages, 200 days: what became dear, how different it is from child to child, whether the days it names are so and made it so, whether
          names matter (every place, thing and person called something else: the same life), how dear chance alone would make things (the same
          days, how they felt dealt out anew), and its life against that of the same child to which nothing becomes dear
elsewhere 200 children live on for 400 days in another village: on days of its own, does it go to what it had come to like at home, against one that
          grew up there? Who goes on, and who does not (looked at only)
real      200 villages in which one thing really makes a day better: does it find it? In the next village the same thing makes days worse: does it leave it?
odd       lessons in which one example is put another way than the others: learned from the others, and never from answers that do not fit
lessons   the same lessons for a newborn and for one that has lived 200 days in a village
life      a real individual lives in a village, tells what became dear to it, lives on in another one, tells it again
broken    what it lived or told is changed and signed again with its own key: do the audits see it?
cuts      the keeping of a stay and of a telling is cut off at every point
before    an individual that lived in villages with r44: its days hold as they were lived, and it goes on; and a stay as r44 lived it is the same to the byte
screen    a person at the teacher's screen
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,copy,json,random,re,statistics as st,sys,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import story_study as S
from story_study import R,L,M,P,V,W,H,T,Z,newborn,stranger,tally,paired,_copy,_heart,_events,Person
from tukuyo_g4 import dear as D
SEED='r45 judge 2';VILLAGES=400;KINDS=S.KINDS
def seeds(n,what=''):S.SEED=SEED;return S.seeds(n,what)
def shard(a,n,what):i,m=map(int,a.shard.split('/'));return [(k,s) for k,s in enumerate(seeds(n,what)) if k%m==i-1]
def life(sd,days=200,start=0,frm=None,cls=P.Stay,**k):
    n,e=P.place(sd);e['w']['day']=start;return P.go(cls(n,e,stranger(copy.deepcopy(frm.soul)) if frm else newborn(),H.AT_FIRST,**k),days)
journal=S.journal
ALONE=P.DOING['rest']
def own_days(x,a=0,b=10**9):
    """its days of its own: [(what was there where it went, [what was where it did not go])]"""
    ds=[r['day'] for r in x.steps];return [(e[6]['here'],[o for o in e[6]['else'] if o[0]==ALONE]) for e,d in zip((e for e in x.lived if e[0]=='met'),ds) if a<=d<b and e[6]['here'][0]==ALONE]
def goes(x,likes,a=0,b=10**9):
    """(days of its own on which the places differed by these likings, on how many it went to the one liked best by them)"""
    n=k=0
    for w,o in own_days(x,a,b):
        l,*m=(sum(likes.get(t,0.0) for t in W.together(ts)) for ts in (w,*o))
        if max(l,*m)-min(l,*m)>1e-9:n+=1;k+=l>=max(m)-1e-12
    return n,k
def kind(what):return '+'.join(sorted({'doing' if k in P.DOING.values() else 'place' if k in V.PLACES else 'thing' if k in V.THINGS else 'sky' if k in V.SKIES else 'somebody' for k in what.split('×')}))

# ------------------------------------------------------------------ in the model
def reckon(ev,what):
    """how dear, reckoned here again and otherwise: day by day, what each day gave to every day before it"""
    ds=[e for e in ev if e.get('met')];us=0.0;x=[]
    for n,e in enumerate(ds,1):x.append(0 if n==1 else max(-1,min(1,2*(e['valence']-us))));us+=max(.05,1/n)*(e['valence']-us)
    has=lambda ts:all(k in ts for k in what.split('×'));near=s=w=0.0
    for e,v in zip(ds,x):
        near*=.9
        if abs(near)<.05:near=0.0
        c=has(e['met']['here'])-sum(map(has,e['met']['else']))/len(e['met']['else']);near+=max(0,c);t=near+min(0,c);s+=v*t;w+=abs(t)
    return s/(30+w)
def dealt(ev,r):
    """how dear the dearest would be, had the same days felt as good as they did in another order"""
    m=[e for e in ev if e.get('met')];v=[e['valence'] for e in m];r.shuffle(v);s={'update_seq':0}
    for e,x in zip(m,v):W._was_there(s,x,e['met'])
    return max(W.dear(s).values())
def part_lives(a):
    rows=[];bad=[]
    names={k:f'も{n}の' for n,k in enumerate((*V.PLACES,*V.THINGS,*V.SKIES))}
    class Renamed(P.Stay):
        def _there(s,what,x,n=0):return [names.get(k,k) for k in super()._there(what,x,n)]
    for k,sd in shard(a,VILLAGES,'lives'):
        x=life(sd);z=life(sd,met=False);ev=journal(x);d=W.dear(x.soul);told=D.dearest(ev,x.soul);r=random.Random(f'{SEED}:{k}');row={'dear':told,'dearest':max(d,key=lambda q:(round(d[q],6),q)),'how':max(d.values()),'by_chance':dealt(ev,r),'otherwise':sum(p['did']!=q['did'] for p,q in zip(x.steps,z.steps)),'decided_by_it':sum('liked' in p['why'] for p in x.steps),'chose_where':sum(p.get('liked') is not None for p in x.steps),'tally':tally(x),'without':tally(z)}
        if k%4==0 or k%4==1:
            y=life(sd,cls=Renamed);same=lambda q:[{f:v for f,v in p.items() if f!='at'} for p in q.steps];row['names_do_not_matter']=same(x)==same(y) and [[names.get(t,t) for t in p['at']] for p in x.steps]==[p['at'] for p in y.steps] and {f:v for f,v in x.soul.items() if f!='dear'}=={f:v for f,v in y.soul.items() if f!='dear'}
        vs={x.name:{'seed':0,'stays':[{'from':0,'lived':len(x.lived),'days':x.steps}],'w':x.w}};lines=T._say(T.story(ev,'me',vs),ev,{},{},vs);row['because']=[]
        for what,v,n,why in told:
            days=D.days_with(ev,what);less=D.without(ev,'me',what,why);r.shuffle(days);any_=D.without(ev,'me',what,[q for q in days if q not in why][:len(why)]);row['because'].append([v,round(less,5),round(any_,5),round(D.without(ev,'me',what,D.days_with(ev,what)),5)])
            here=lambda q:all(t in next(e for e in ev if e['seq']==q)['met']['here'] for t in what.split('×'));eps=T.episodes(ev,vs);day=lambda q:next(p['day'] for p in eps if q in p['seqs']);l=[p for p in lines if p.startswith('　'+D.called(what,T._name)+'。')]
            ok=len(l)==1 and f"日は{sum(e.get('met') is not None and all(t in e['met']['here'] for t in what.split('×')) for e in ev)}日あって" in l[0] and [int(q)-1 for q in re.findall(r'(\d+)日目（',l[0])]==[day(q) for q in why] and all(map(here,why)) and abs(reckon(ev,what)-v)<2e-3
            row.setdefault('true',[]).append(ok)
            if not ok:bad.append([k,what,v,reckon(ev,what),l])
        # it lives on in a second village: the days it names then, by village, day and what it did
        if k%2==0:
            n=len(ev);sd2=seeds(VILLAGES,'second')[k];n2,e2=P.place(sd2);y=P.go(P.Stay(n2,e2,copy.deepcopy(x.soul),x.heart,remembers=x.remembers),200);ev2=ev+[{**e,'seq':n+e['seq']} for e in journal(y)];vs2=dict(sorted({**vs,n2:{'seed':0,'stays':[{'from':n,'lived':len(y.lived),'days':y.steps}],'w':y.w}}.items()));st2=T.story(ev2,'me',vs2);ls=T._say(st2,ev2,{},{},vs2);row['two']=[named(ls,d,ev2,(x,y),n) for d in st2['dear']];row['kept_by_name_in_another_order']=list(vs2)[0]==n2
            if not all(row['two']):bad.append([k,'two villages',ls[-12:]])
        rows.append(row)
    return {'rows':rows,'not_so':bad[:5]}
DID={'keep':'との約束を守った日','help':'のところへ行った日','chance':'たくわえをふやしに行った日','amends':'に、あやまりに行った日','rest':'へ行った日'}
def named(lines,d,ev,lives_,n):
    """is what it says of the days that made this dear so: in which village, which day, what it did, with whom"""
    what,v,m,why=d;l=[p for p in lines if p.startswith('　'+D.called(what,T._name)+'。')];said=re.findall(r'(はじめ|2つめ)の村の、(\d+)日目（([^）]*)）',l[0]) if len(l)==1 else [];real=[]
    for q in why:
        w,q_=(lives_[0],q) if q<=n else (lives_[1],q-n);a=0
        for r in w.steps:
            a+=r['lived']
            if q_<=a:break
        real.append(('はじめ' if q<=n else '2つめ',str(r['day']+1),DID[r['did']],V.PEOPLE[r['who']] if 'who' in r else ''))
    return len(l)==1 and f"日は{sum(bool(e.get('met')) and all(t in e['met']['here'] for t in what.split('×')) for e in ev)}日あって" in l[0] and len(said)==len(real) and all(a==c and b==d_ and w.endswith(x) and p in w for (a,b,w),(c,d_,x,p) in zip(said,real)) and abs(reckon(ev,what)-v)<2e-3
def part_elsewhere(a):
    rows=[];B=seeds(200,'elsewhere')
    for k,sd in shard(a,200,'home'):
        x=life(sd);likes=W.dear(x.soul);x2=life(B[k],400,1000,x);y=life(B[k],400,1000);q=W.dear(x2.soul);top=max(likes,key=lambda t:(round(likes[t],6),t));there=sum(all(t in e[6]['here'] for t in top.split('×')) for e in x2.lived if e[6])
        rows.append({'moved':[goes(x2,likes,1000+n,1100+n) for n in (0,100,200,300)],'native':[goes(y,likes,1000+n,1100+n) for n in (0,100,200,300)],'top':top,'how':likes[top],'days_with':sum(all(t in e[6]['here'] for t in top.split('×')) for e in x.lived if e[6]),'met_there':there,'then':q.get(top,0.0),'exists_there':all(t in V.lies_about(B[k])[0]+V.lies_about(B[k])[1] for t in top.split('×') if t in V.PLACES+V.THINGS)})
    return {'rows':rows}
def part_real(a):
    """what really is good, and then bad"""
    rows=[];B=seeds(200,'real there')
    def world(what,g):
        class Good(P.Stay):
            def _live(s,kind_,v,imp,theme,rel='',weighed=None,met=None):return super()._live(kind_,max(-1.0,min(1.0,v+g)) if met and what in met['here'] else v,imp,theme,rel,weighed,met)
        return Good
    for k,sd in shard(a,200,'real'):
        both=[t for t in V.lies_about(sd)[1] if t in V.lies_about(B[k])[1]] or [V.lies_about(sd)[1][0]];what=both[k%len(both)];x=life(sd,cls=world(what,.3));y=life(sd);best=lambda q:max((t for t in W.dear(q.soul) if t in V.THINGS),key=W.dear(q.soul).get);one={what:1.0};z=life(B[k],400,1000,x,world(what,-.3))
        rows.append({'found':best(x)==what,'by_luck':best(y)==what,'goes_when_good':goes(x,one,100,200),'turned':[goes(z,one,1000+n,1100+n) for n in (0,100,200,300)],'dear_then':W.dear(z.soul).get(what,0.0)})
    return {'rows':rows}

# ------------------------------------------------------------------ lessons
def part_lessons(a):R.SEED=SEED;return R.part_lessons(a)
def part_odd(a):
    """28 wordings, ten lessons each: a problem and three examples, one of them put another way"""
    import making_study as K
    from tukuyo_g4 import taught as G
    cut=lambda t:re.sub(r'(\d+)(?:つ|こ|人|円|本|まい|さつ|ひき|だい|羽|匹|台|冊|個|枚)',r'\1',t,count=1);more=lambda t:re.sub(r'(ます|ました)。',r'\1ね。',t,count=1);ways={'a_counter_left_out':cut,'a_word_more':more};out={}
    for name,f in ways.items():
        c=Counter()
        for n,(w,by,ns) in enumerate(K.WORDINGS):
            for i in range(10):
                xs=list(ns);K.T.seeded(SEED,name,n,i).shuffle(xs);r=K.T.seeded(SEED,name,'r',n,i);fmt=K.fmt;ex=[{'text':fmt(w,x),'answer':str(by(*x))} for x in xs[:4]];held=[(fmt(w,x),str(by(*x))) for x in xs[4:]] or [(e['text'],e['answer']) for e in ex[1:]]
                if len(ex)<4:c['too_few']+=1;continue
                j=1+r.randrange(3);t=f(ex[j]['text'])
                if t==ex[j]['text']:c['cannot_be_put_so']+=1;continue
                odd=[*ex[:j],{'text':t,'answer':ex[j]['answer']},*ex[j+1:]];refused=None
                try:G.induce(odd)
                except G.Refused as e:refused=str(e)
                whole=G.why_not(ex) is None;c['lessons']+=1;c['learned_when_all_alike']+=whole;c['refused_before']+=refused is not None;ok=G.why_not(odd) is None;c['learned']+=ok;c['not_left_out_when_all_fit']+=G.fitting(ex) is ex
                if ok:q=K._reads(G.fitting(odd),held);c['held']+=len(held);c['held_right']+=q['held'];c['held_wrong']+=q['held_wrong']
                # a wrong answer: in the odd one, or in one that is like the others
                for where in ('odd','alike'):
                    bad=[dict(e) for e in odd];h=j if where=='odd' else next(q for q in (3,2,1) if q!=j);bad[h]['answer']=str(int(bad[h]['answer'])+1+r.randrange(4));c['wrong_answer_in_'+where]+=1
                    if G.why_not(bad) is None:q=K._reads(G.fitting(bad),held);c['learned_with_a_wrong_answer_in_'+where]+=1;c['then_read_wrong']+=q['held_wrong']
        out[name]=dict(c)
    ask=[{'text':f'部屋が{a}あります。1つの部屋に{b}を{c}こずつおくには、{d}こたりません。{b}は何こありますか。','answer':str(n*c-d)} for a,b,c,d,n in (('9つ','いす',3,2,9),('7つ','つくえ',4,3,7),('6つ','いす',8,5,6),('12','時計',2,7,12))]
    return {'ways':out,'the_lesson_of_the_LLM':G.why_not(ask) is None}

# ------------------------------------------------------------------ real individuals
def _audits(o):return S._audits(o)
def part_life(a):
    from tukuyo_g4.feeling import now
    o=_copy(a,'one');rows=[];tells=[]
    for seed,n in ((11,150),(12,150)):
        es=P.Store(o.d).load()['entries'];name,new=P.place(seed);w=P.Stay(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d),remembers=P.remembered(es));k=len(o.events());P.go(w,n);r=o('g4-village','--seed',seed,'--days',n);ev=o.events()[k:]
        rows.append({'place':name,'days':n,'seconds_a_day':round(r['_s']/n,3),'the_same_days':json.loads(json.dumps(w.steps))==P.Store(o.d).load()['entries'][name]['stays'][-1]['days'],'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('weighed'),e.get('met')) for e in ev]==[*w.lived],'the_same_soul':w.soul==o.soul(),'the_same_heart':w.heart==now(o.d)})
        t=o('g4-story','--tell','先生');ev=_events(o);tells.append({'dear':t['story'].get('dear'),'as_reckoned_here':all(abs(reckon(ev,d[0])-d[1])<2e-3 for d in t['story']['dear']),'lines':t['lines'],'inner':[l for l in t['lines'] if re.search(r'#\d|play:|village|g4:|×|None',l)]})
    v=o('g4-village','--seed',12,'--days',5);au=_audits(o)
    return {'ok':all(r[k] for r in rows for k in ('the_same_days','the_same_lived','the_same_soul','the_same_heart')) and all(au.values()) and all(t['as_reckoned_here'] and not t['inner'] for t in tells) and 'dear' in v,'stays':rows,'told':tells,'audits':au,'soul_bytes':W.soul_path(o.d).stat().st_size}
def part_broken(a):
    import shutil
    from tukuyo_v977.whole_state import sync
    base=_copy(a,'base',canon=False);assert base('g4-village','--seed',7,'--days',150).get('ok') and base('g4-story','--tell','先生').get('ok') and all(_audits(base).values()) and T.Store(base.d).load()['entries']['mine']['tellings'][-1].get('dear');rows=[]
    def dear_what(o):o['mine']['tellings'][-1]['dear'][0][0]='池×約束'
    def dear_how(o):o['mine']['tellings'][-1]['dear'][0][1]+=.01
    def dear_why(o):o['mine']['tellings'][-1]['dear'][0][3][0]+=1
    def dear_no_more(o):o['mine']['tellings'][-1]['dear'].pop()
    def another_place(o):o['village#7']['stays'][-1]['days'][20]['at'][1]='海'
    def liked_it(o):next(r for r in o['village#7']['stays'][-1]['days'] if 'liked' in r)['liked']=.5
    def as_before_r45(o):o['village#7']['stays'][-1].pop('met')
    for f,St,au in ((dear_what,T,'g4-story'),(dear_how,T,'g4-story'),(dear_why,T,'g4-story'),(dear_no_more,T,'g4-story'),(another_place,P,'g4-promises'),(liked_it,P,'g4-promises'),(as_before_r45,P,'g4-promises')):
        x=_copy(a,'x',base.d,False);s_=St.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'signed_again':True,'seen':not z[au] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    def soul_dear(x):p=W.soul_path(x.d);s=json.loads(p.read_text(encoding='utf-8'));k=next(iter(s['dear']['sum']));s['dear']['sum'][k]+=5;p.write_bytes(W.canon(s)+b'\n')
    def journal_met(x):p=W.event_path(x.d);ls=p.read_text(encoding='utf-8').splitlines();i=max(n for n,l in enumerate(ls) if '"met"' in l);e=json.loads(ls[i]);(e.get('payload') or e).get('met',{}).setdefault('here',['x'])[0]='海';ls[i]=json.dumps(e,sort_keys=True,separators=(',',':'),ensure_ascii=False);p.write_text('\n'.join(ls)+'\n',encoding='utf-8')
    for f in (soul_dear,journal_met):
        x=_copy(a,'x',base.d,False);p=W.soul_path(x.d);was=p.read_bytes();f(x);changed=p.read_bytes()!=was;seen=not o_ok(x);back=changed and p.read_bytes()==was      # its soul is made again from its journal when it starts
        rows.append({'what':f.__name__,'signed_again':False,'seen':seen or back,'put_back':back});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)==9 and all(r['seen'] for r in rows),'ways':rows}
def o_ok(x):return bool(x('whole-audit').get('ok'))
def part_cuts(a):
    r=S.part_cuts(a);return r
def part_before(a):
    """a stay as r44 lived it: the same days, soul and heart to the byte; an individual of r44 goes on"""
    import subprocess
    code="import sys,json;sys.path[:0]=['src','tools'];import story_study as S;from story_study import *\nimport inspect\nk={'met':False} if 'met' in inspect.signature(P.Stay.__init__).parameters else {}\nfor s in range(40):\n n,e=P.place(9000+s);x=P.go(P.Stay(n,e,newborn(),H.AT_FIRST,**k),150);print(json.dumps([x.steps,[list(q[:6]) for q in x.lived],x.soul,x.heart,x.w],sort_keys=True))"
    new,old=(subprocess.run([sys.executable,'-B','-c',code],cwd=t,capture_output=True,text=True,timeout=600) for t in (HERE,a.old));same=new.returncode==old.returncode==0 and new.stdout==old.stdout and len(new.stdout)>10**5
    o=_copy(a,'one');es=P.Store(o.d).load()['entries'];was={n:[json.dumps(z,sort_keys=True) for z in e['stays']] for n,e in es.items()};no='"met"' not in json.dumps(es);au=_audits(o);r=o('g4-village','--seed',5,'--days',60);es=P.Store(o.d).load()['entries'];kept=all([json.dumps(z,sort_keys=True) for z in es[n]['stays'][:len(zs)]]==zs for n,zs in was.items());t=o('g4-story','--tell','先生')
    return {'ok':same and no and bool(was) and all(au.values()) and bool(r.get('ok')) and kept and 'dear' in o.soul() and bool(t.get('ok')) and all(_audits(o).values()),'the_same_as_r44_to_the_byte':same,'lived_with_r44':no and bool(was),'audits':au,'its_older_days_are_as_they_were':kept,'audits_after':_audits(o),'dear_now':t['story'].get('dear')}
def part_screen(a):
    from tukuyo_g4 import person as G
    r=random.Random(SEED+':screen');big=lambda k,n:str(r.choice((2,3,3))) if k=='asks' else None;how=lambda k,n:big(k,n) or {'moves':'2','hard':'3','believes':'2','forgives':'2'}[k]
    def meet(name,p):o=L.LS.One(HERE,a.work/name,a.trust);G.session(o.d,p.hear,p.say,a.work/(name+'_record'),'r45');return o
    p1=Person([*['6','3']*8,'7','0'],how,['0']);o1=meet('long',p1);p2=Person(['7','0'],how,['0']);o2=meet('early',p2);z={}
    for k,o,p in (('long',o1,p1),('early',o2,p2)):z[k]={'audits':all(_audits(o).values()),'errors':[l for l in p.shown if 'エラー' in l or 'Error' in l],'inner_names':[l for l in p.shown if re.search(r'#\d|play:|village|g4:|×|None|\{',l)],'dear':D.dearest(_events(o),o.soul()) if _events(o) else [],'says':[l for l in p.shown if '大切' in l]}
    walks=[l for l in p1.shown if 'へ行って、' in l];ok=all(x['audits'] and not x['errors'] and not x['inner_names'] for x in z.values()) and len(walks)>=5 and (bool(z['long']['dear'])==any('いつのまにか、大切になったもの' in l for l in z['long']['says'])) and not z['early']['says']
    return {'ok':ok,**z,'walks':walks[:8]}

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];rows=lambda k:[r for p in of(k) for r in p['rows']];c={}
    l=rows('lives');some=[r for r in l if r['dear']];b=[x for r in l for x in r['because']];KEYS=('felt','kept','broke','hungry','friends');tops=Counter(r['dearest'] for r in l);told=Counter(kind(d[0]) for r in l for d in r['dear']);pct=lambda x,n:round(100*x/max(1,n),1)
    out={'lives':{'children':len(l),'with_something_dear':len(some),'told':sum(len(r['dear']) for r in l),'different_dearest':len(tops),'most_often_the_dearest':tops.most_common(5),'what_kind_is_told':told.most_common(),'how_dear_the_dearest':round(st.mean(r['how'] for r in l),4),'by_chance_alone':round(st.mean(r['by_chance'] for r in l),4),'more_than_by_chance':paired([r['how'] for r in l],[r['by_chance'] for r in l]),
        'sentences_true':[sum(map(sum,(r.get('true',[]) for r in l))),len(b)],'after_a_second_village_true':[sum(map(sum,(r.get('two',[]) for r in l))),sum(len(r.get('two',[])) for r in l)],'of_them_kept_by_name_in_another_order':sum(bool(r.get('kept_by_name_in_another_order')) for r in l),'less_without_the_named_days':pct(sum(x[1]<x[0] for x in b),len(b)),'dear':round(st.mean(x[0] for x in b),4),'without_the_named':round(st.mean(x[1] for x in b),4),'without_as_many_others':round(st.mean(x[2] for x in b),4),'named_took_more_than_others':paired([x[2] for x in b],[x[1] for x in b]),'without_any_day_with_it':round(st.mean(x[3] for x in b),4),'names_do_not_matter':[sum(r['names_do_not_matter'] for r in l if 'names_do_not_matter' in r),sum('names_do_not_matter' in r for r in l)],
        'days_otherwise':round(st.mean(r['otherwise'] for r in l),2),'days_decided_by_it':round(st.mean(r['decided_by_it'] for r in l),2),'days_it_chose_where':round(st.mean(r['chose_where'] for r in l),2),'children_for_whom_it_decided':sum(r['decided_by_it']>0 for r in l),'its_life':{k:[round(st.mean(r['tally'][k] for r in l),2),round(st.mean(r['without'][k] for r in l),2),paired([r['tally'][k] for r in l],[r['without'][k] for r in l])] for k in KEYS}}}
    e=rows('elsewhere');ago=['1-100','101-200','201-300','301-400'];rate=lambda who,i:pct(sum(r[who][i][1] for r in e),sum(r[who][i][0] for r in e));each=lambda who,i:[100*r[who][i][1]/r[who][i][0] if r[who][i][0] else None for r in e]
    def diff(i):q=[(x,y) for x,y in zip(each('moved',i),each('native',i)) if x is not None and y is not None];return paired([x for x,_ in q],[y for _,y in q])
    on=[r for r in e if r['then']>=.6*r['how']];off=[r for r in e if r['then']<.6*r['how']];m=lambda q,k:round(st.mean(r[k] for r in q),3) if q else None
    out['elsewhere']={'children':len(e),'goes_to_what_it_liked_at_home':{d:[rate('moved',i),rate('native',i),diff(i)] for i,d in enumerate(ago)},'the_dearest_of_home_after_400_days':{'how_dear_it_was':m(e,'how'),'is_then':m(e,'then'),'goes_on':len(on),'does_not':len(off),**{k:[m(on,k),m(off,k)] for k in ('how','days_with','met_there','exists_there')}}}
    q=rows('real');rr=lambda f:pct(sum(f(r)[1] for r in q),sum(f(r)[0] for r in q));out['real']={'villages':len(q),'found':pct(sum(r['found'] for r in q),len(q)),'by_luck':pct(sum(r['by_luck'] for r in q),len(q)),'goes_when_good':rr(lambda r:r['goes_when_good']),'after_it_turned':{d:rr(lambda r:r['turned'][i]) for i,d in enumerate(ago)},'dear_then':round(st.mean(r['dear_then'] for r in q),4)}
    out['odd']=of('odd');lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    out['lessons']={k:{h:{x:round(st.mean(p[h][x] for p in q_),3) for x in q_[0][h]} for h in ('newborn','lived_in_a_village')} for k,q_ in lk.items()}
    out['criteria']=criteria(out,of,lk);out.update({k:of(k) for k in ('life','broken','cuts','before','screen','laws')});a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(out['criteria']))
def criteria(o,of,lk):
    l,e,r=o['lives'],o['elsewhere'],o['real'];c={};q=[v for p in o['odd'] for v in p['ways'].values()];one=lambda k,n=1:len(of(k))>=n and all(p['ok'] for p in of(k));f=lambda k:l['its_life'][k][2]
    c['Y1']=l['names_do_not_matter']==[VILLAGES//2]*2
    c['Y2']=l['children']==VILLAGES and l['different_dearest']>=100 and l['most_often_the_dearest'][0][1]<=.05*VILLAGES
    t2=l['after_a_second_village_true'];c['Y3']=l['sentences_true'][0]==l['sentences_true'][1]>=300 and t2[0]==t2[1]>=150 and l['of_them_kept_by_name_in_another_order']>=50
    c['Y4']=l['less_without_the_named_days']>=95 and l['named_took_more_than_others']['from']>0 and l['without_any_day_with_it']<=l['dear']/2
    c['Y5']=l['more_than_by_chance']['from']>0
    w=[v[2] for v in e['goes_to_what_it_liked_at_home'].values()];c['Y6']=e['children']==200 and all(x['from']>0 for x in w) and w[-1]['more']>=5
    c['Y7']=r['villages']==200 and r['found']>=80 and r['found']>=2*r['by_luck'] and r['after_it_turned']['301-400']<=25
    c['Y8']=f('felt')['from']>-.6 and f('kept')['from']>-2 and f('broke')['to']<.7 and f('friends')['from']>-.15
    c['Y9']=len(q)==2 and all(v['lessons']>=150 and v['learned']>=.95*v['learned_when_all_alike'] and not v.get('held_wrong') and not v.get('learned_with_a_wrong_answer_in_odd') and not v.get('learned_with_a_wrong_answer_in_alike') and v['not_left_out_when_all_fit']==v['lessons'] for v in q) and all(p['the_lesson_of_the_LLM'] for p in o['odd'])
    le=o['lessons'];c['Y10']=set(le)==set(KINDS) and all(len(x)==16 for x in lk.values()) and all(x['lived_in_a_village']['right']>=x['newborn']['right']-1 and x['lived_in_a_village']['wrong']<=x['newborn']['wrong']+.3 for x in le.values())
    c['Y11']=one('life',3) and one('screen');c['Y12']=one('broken') and one('cuts') and one('before');c['Y13_laws']=bool(of('laws')) and all(p.get('ok') for p in of('laws'));return c

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--shard',default='1/1');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--quick');ap.add_argument('--out',type=path,required=True);ap.add_argument('--work',type=Path);ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--old',type=path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);a=ap.parse_args();t=time.time()
    global SEED,VILLAGES
    if a.quick:SEED='r45 try '+a.quick
    S.SEED=SEED
    if a.join:return join(a)
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ('part','ok','seconds') if k in r}))
if __name__=='__main__':main()
