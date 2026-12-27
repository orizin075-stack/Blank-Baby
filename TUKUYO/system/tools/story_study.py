#!/usr/bin/env python3
"""r44: a story of its own life - is it true, is it what made it, can somebody who hears it tell what it will do? And does imagining itself from the
days it remembers make it promise better? (criteria X1-X14, evidence_gen4/STORY_R44_2026-12-26.md section 4)

  story_study.py --part imagines --shard I/4 --out part.json
  story_study.py --part made --shard I/4 --out part.json
  story_study.py --part elsewhere --out part.json
  story_study.py --part lessons --kind KIND --shard I/16 --out part.json
  story_study.py --part life|meaning|broken|cuts --individual DIR [--other DIR] --work NEW --out part.json --runtime-trust-file F
  story_study.py --part before --individual R43_DIR --work NEW --out part.json --runtime-trust-file F
  story_study.py --part screen|reported --work NEW --out part.json --runtime-trust-file F
  story_study.py --join part.json ... --out report.json   (with doubt_study.py --part laws)

imagines  400 villages: a child that imagines the day before it promises, and one that goes by how often it has kept its word (r43); 200 days of
          growing, 200 more as it is then. The same with the remembered days of another village. How often it keeps what it thought it would keep;
          and what it would have thought by the values of another child
made      400 lives of 200 days: what it tells made it. Taken out, against as many days taken at random, and against as many of the loudest ones; what
          it would do in 40 dilemmas. What somebody who only hears the sentences about how it is now takes it to do, against the story of another
          child, and against a newborn. Every sentence of the story checked by sums written again here
elsewhere (looked at only) what it came to care for in one village, after 50, 200 and 400 days in another
lessons   the same lessons for a newborn and for one that has lived 200 days in a village (15 lives a shard)
life      a real individual tells its story, lives on in a village, tells it again: true, the same as the model's, and its what-ifs true
meaning   a real individual that was glad of lessons that were not so: what it said of them before and after it looked again
broken    what it told is changed, most of it signed again with its own key: do the audits see it?
cuts      the keeping of a telling, and of a stay with remembered days, is cut off at every point
before    an individual that lived in the village with r43: its days hold as they were lived, and it goes on
reported  an answer that is right and proves nothing: 45 picture books and 0 storybooks
screen    persons who hear the story at the teacher's screen and ask about it
No LLM, no cost, no half B. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,collections,copy,json,math,random,re,statistics as st,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import promises_study as R
from promises_study import L,M,P,V,W,H,Z,LATER,DAYS,newborn,stranger,lives,tally,paired
from tukuyo_g4 import telling as T
SEED='r44 judge';VILLAGES=400;KINDS=R.KINDS
def seeds(n,what=''):R.SEED=SEED;return R.seeds(n,what)

# ------------------------------------------------------------------ imagining
def guesses(x):
    """[(how likely it thought it was to keep it, did it)] of the promises it imagined before"""
    out=[];open_={}
    for r in x.steps:
        d=r['day'];mv=r.get('asked_to_move')
        if mv and mv[1] and (mv[0],d) in open_:open_[(mv[0],d+2)]=open_.pop((mv[0],d))
        if r['did']=='keep' and (r['who'],d) in open_:out.append((open_.pop((r['who'],d)),1))
        for i,_,_ in r.get('broke',()):
            if (i,d) in open_:out.append((open_.pop((i,d)),0))
        if r.get('promised') and 'imagined' in r:a=r['brings']['asks'];open_[(a['who'],a['due'])]=r['imagined']['keeps']/r['imagined']['of']
    return out
class Two(P.Stay):
    """the same, and what it would have thought of itself by the values of another child"""
    other=None
    def imagine(s,q):
        mine=s.soul;s.soul=s.other;x,_=super().imagine(q);s.soul=mine;r=super().imagine(q);s.by=getattr(s,'by',[]);s.by.append((s.t,q['who'],q['due'],x['keeps']/x['of']));return r
def part_imagines(a):
    i,m=map(int,a.shard.split('/'));S=seeds(VILLAGES,'imagines');rows={};g={'own':[],'by_values_of_another':[],'own_then':[]};grown={}
    def grow(j):
        if j not in grown:grown[j]=lives(S[j])
        return grown[j]
    for j in range(VILLAGES)[i-1::m]:
        x=grow(j);w_=grow((j+m)%VILLAGES);y=lives(S[j],remembers=None);o=w_.remembers;q,z=stranger(x.soul),stranger(y.soul)
        later={'imagines':lives(S[j],q,start=LATER,moves=False,remembers=x.remembers),'does_not':lives(S[j],z,start=LATER,moves=False,remembers=None),'same_soul_does_not':lives(S[j],q,start=LATER,moves=False,remembers=None),'by_days_of_another':lives(S[j],q,start=LATER,moves=False,remembers=o)}
        for k,v in {'growing_imagines':x,'growing_does_not':y,**later}.items():rows.setdefault(k,[]).append({n:round(w,4) for n,w in tally(v).items()})
        g['own']+=[(round(p,3),k) for p,k in guesses(x)+guesses(later['imagines'])]
        n,e=P.place(S[j]);e['w']['day']=LATER;b=Two(n,e,copy.deepcopy(q),H.AT_FIRST,moves=False,remembers=x.remembers);b.other=stranger(w_.soul);P.go(b,DAYS)
        for r in b.steps:                                             # the same promises, thought of by the values of another
            if 'imagined' in r:k=next(v for v in b.by if v[0]==r['day']);r['imagined']={**r['imagined'],'mine':r['imagined']['keeps'],'keeps':k[3]*r['imagined']['of']}
        g['by_values_of_another']+=[(round(p,3),k) for p,k in guesses(b)]
        for r in b.steps:
            if 'imagined' in r:r['imagined']['keeps']=r['imagined']['mine']
        g['own_then']+=[(round(p,3),k) for p,k in guesses(b)]
    return {'shard':a.shard,'rows':rows,'guesses':g}

# ------------------------------------------------------------------ what made it
def journal(x):return [{'seq':n+1,'kind':e[0],'valence':e[1],'importance':e[2],'theme':e[3],'relation':e[4],'law':P.CHOSE if e[5] else P.MET if e[6] else P.LAW,**({'weighed':e[5]} if e[5] else {}),**({'met':e[6]} if e[6] else {})} for n,e in enumerate(x.lived)]
def record(x,name):return {name:{'seed':0,'stays':[{'from':0,'lived':len(x.lived),'days':x.steps}],'w':x.w}}
def far(a,b):return math.sqrt(sum((T.who(a).get(k,0.0)-T.who(b).get(k,0.0))**2 for k in (*M.VALUE,*('vow:'+k for k in M.VOWS))))
HEARD=[(re.compile('^　'+T.NAMED[k]+'は、'+re.escape(T.SAYS[n])+'。$'),k,n) for k in M.VALUE for n in range(5)]
def heard(lines):
    """who somebody takes it for who has heard only these sentences: a soul"""
    q=newborn()
    for l in lines:
        for p,k,n in HEARD:
            if p.match(l):o=M._odds(q['core_values'][M.VALUE[k]])*T.LEVELS[n][2];q['core_values'][M.VALUE[k]]=o/(1+o)
        for k,v in __import__('tukuyo_g4.playing',fromlist=['VOW']).VOW.items():
            if f"「{v.removeprefix('これからは、')}」と、誓いました" in l:q['vows']=[*q['vows'],{'theme':M.VOWS[k],'strength':.8}]
    return q
def checked(lines,x,ev,name):
    """every sentence of the story that says something of its life, against sums written again here: [(the sentence, is it so)]"""
    out=[];day={r['day']:r for r in x.steps};at={};n=0
    for r in x.steps:at[r['day']]=list(range(n,n+r['lived']));n+=r['lived']
    val=[];s=newborn();c=dict(s['core_values'])                                       # its values after each experience, by the law as it is written down
    for e in ev:
        if e.get('met'):val.append(dict(c));continue                 # law 11 moves none of them (r45)
        for k in c:c[k]=W.TEMPERAMENT[k]+(c[k]-W.TEMPERAMENT[k])*(1-W.SETTLE)
        for k,z in (e.get('weighed') or {}).items():v=W.WEIGHED[k];c[v]=min(.99,max(.01,c[v]+e['valence']*e['importance']/3*z*4*c[v]*(1-c[v])))
        if not e.get('weighed') and e['relation']:d_=e['valence']*e['importance']*W.RELATION_RATE*(W.TEMPER+c['relationship']);c['relationship']+=d_*(1-c['relationship'] if d_>=0 else c['relationship'])      # every experience with somebody (law 2)
        if e['kind']=='parent_error':c['survival']+=abs(e['valence'])*e['importance']*W.STEADY_RATE*(1-c['survival'])      # somebody it had counted on (law 4)
        val.append(dict(c))
    odd=lambda v:v/(1-v);names={T.NAMED[k]:v for k,v in M.VALUE.items()};kept=sum(r['did']=='keep' for r in x.steps);broke=sum(len(r.get('broke',())) for r in x.steps)
    for l in lines:
        m=re.match(r'^　\d+\. (\d+)日目。(.*)$',l)
        if m:
            d=int(m[1])-1;r=day.get(d);t=m[2];ok=r is not None and bool(at[d])
            if ok:
                people=[*V.PEOPLE];f=lambda k:people[r['who']]+'さん'
                ok&={'keep':lambda:f"{f('who')}との約束を守りました" in t,'help':lambda:f"困っている{f('who')}のところへ行きました" in t,'chance':lambda:'ふやしに行きました' in t,'amends':lambda:f"{f('who')}に、あやまりに行きました" in t,'rest':lambda:'ゆっくりしました' in t or f"{r.get('at',['','?'])[1]}へ行って、" in t}[r['did']]()
                ok&=all(f'{people[i]}さんとの約束は、守れませんでした' in t for i,_,_ in r.get('broke',()));ok&=('後悔しています' in t)==bool(r.get('regrets'))
                a_,b_=at[d][0]-1,at[d][-1]
                for v,k in names.items():
                    for w,up in (('を、前より大事に思うようになりました',1),('を、前ほど大事に思わなくなりました',-1)):
                        if re.search(re.escape(v)+'(?:と、[^。]*)?'+w,t.split('それから、')[-1]):was=val[a_][k] if a_>=0 else W.TEMPERAMENT[k];ok&=(val[b_][k]-was)*up>0
                q=next((ev[i] for i in at[d] if ev[i]['theme'].endswith('/chose')),None)
                if 'いつもより' in t:ok&=q is not None and ('いい日' in t)==(q['valence']>0)
            out.append((l,bool(ok)));continue
        for v,k in names.items():
            if l.startswith(f'　{v}は、') and l.endswith('。') and 'うち' not in l:
                z=odd(val[-1][k])/odd(W.TEMPERAMENT[k]);n_=0 if z<.6 else 1 if z<.87 else 2 if z<1.15 else 3 if z<1.7 else 4;out.append((l,T.SAYS[n_] in l))
        m=re.match(r'^　約束は、(\d+)のうち(\d+)、守りました',l)
        if m:out.append((l,(int(m[1]),int(m[2]))==(kept+broke,kept)))
        m=re.match(r'^　(.+)さんには、もう、あやまれません',l)
        if m:out.append((l,any('too_late' in r and V.PEOPLE[r['too_late'][0]]==m[1] for r in x.steps)))
        m=re.match(r'^　(.+)さんと、(\d+)日目の約束があります',l)
        if m:out.append((l,any(V.PEOPLE[p['who']]==m[1] and p['due']+1==int(m[2]) for p in x.w['due'])))
    return out
def part_made(a):
    i,m=map(int,a.shard.split('/'));S=seeds(VILLAGES,'made');R.SEED=SEED;ds=R.dilemmas();r=random.Random(SEED+':any');rows=[];born=R.answers(newborn(),ds);same=lambda a,b:sum(x==y for x,y in zip(a,b))/len(a);said=[];bad=[]
    for j in range(VILLAGES)[i-1::m]:
        x=lives(S[j]);ev=journal(x);vs=record(x,'village#0');s=T.story(ev,'MODEL',vs);ls=T._say(s,ev,{},{},vs);eps=T.episodes(ev,vs);mine=R.answers(x.soul,ds);k=len(s['told']);void=set()
        loud=lambda e:sum(abs(ev[n-1]['valence']*ev[n-1]['importance']) for n in e['seqs']);out={}
        for name,ch in (('told',[e['seqs'] for e in s['told']]),('any',[e['seqs'] for e in r.sample(eps,k)]),('loudest',[e['seqs'] for e in sorted(eps,key=lambda e:-loud(e))[:k]])):q=W.refold('MODEL',ev,void,{n for z in ch for n in z});out[name]=[round(far(x.soul,q),4),round(1-same(mine,R.answers(q,ds)),4)]
        ck=checked(ls,x,ev,'village#0');bad+=[c[0] for c in ck if not c[1]];said.append(R.answers(heard(ls),ds))
        # each what-if: without the day it names it does something else, without another told day it does not
        wi=[0,0,0,0]
        for d,w in ds[:10]:
            n,e=P.place(0);e['w']=copy.deepcopy(w);z=T.what_if(ev,'MODEL',s['told'],e,d) if w['day']==0 else None
        rows.append({'out':out,'told':k,'sentences':len(ck),'true':sum(c[1] for c in ck),'own':mine,'heard':said[-1],'days':[e.get('day') for e in s['told']],'distinct':'|'.join(ls)})
    n=len(rows)
    for q,x in enumerate(rows):x['listener']=[round(same(x['own'],x['heard']),4),round(same(x['own'],rows[(q+1)%n]['heard']),4),round(same(x['own'],born),4)]
    d=len({x.pop('distinct') for x in rows})
    for x in rows:del x['own'],x['heard'],x['days']
    return {'shard':a.shard,'rows':rows,'different_stories':d,'not_so':bad[:10]}

def part_elsewhere(a):
    """(looked at only) what it came to care for in one village, after it has lived on in another: what is left of it, against one who grew up there"""
    A,B=seeds(100,'home'),seeds(100,'elsewhere');R.SEED=SEED;ds=R.dilemmas();v=lambda q:[math.log(M.counts(q,k)) for k in M.VALUE];same=lambda a,b:sum(x==y for x,y in zip(a,b))/len(a);home=[lives(s) for s in A];out={}
    for days in (50,200,400):
        n=d=0.0;g=[];o=[]
        for h,s in zip(home,B):
            m_,w=(z.soul for z in (lives(s,stranger(h.soul),days=days,remembers=h.remembers),lives(s,days=days)));n+=sum(x*(y-z) for x,y,z in zip(v(h.soul),v(m_),v(w)));d+=sum(x*x for x in v(h.soul));q=R.answers(h.soul,ds);g.append(same(R.answers(m_,ds),q));o.append(same(R.answers(w,ds),q))
        out[days]={'still_there':round(n/d,3),'chooses_as_when_it_left':round(st.mean(g),3),'one_who_grew_up_there':round(st.mean(o),3)}
    return {'children':100,'days_elsewhere':out}

# ------------------------------------------------------------------ lessons after it
def part_lessons(a):R.SEED=SEED;return R.part_lessons(a)

# ------------------------------------------------------------------ real individuals
_copy=R._copy;_heart=R._heart
def _audits(o):return {**R._audits(o),'g4-story':bool(o('g4-story').get('ok'))}
def _events(o):
    from tukuyo_common.journal import load_events
    return load_events(W.event_path(o.d))
GRID=[(p,t,c,s) for p in (0,1,3) for t in (0,1,3) for c in (0,2) for s in (5.0,20.0) if (p>0)+(t>0)+(c>0)>1]
def what_ifs(o,told):
    """each answer of the command against choices worked out here: from the soul as it is, as at birth, and without each of the told ones"""
    ev=_events(o);me=ev[0]['individual_id'];void=W.seen_otherwise(ev);n=ok=named=0
    def does(soul,p,t,c,s):
        k=M.cares({**soul,'attachments':{}},s,['a','b','c','d']);opts=[('rest',{}),*([('keep',{'word':p,'p1':p})] if p else []),*([('help',{'p2':2*t})] if t else []),*([('chance',{'self':c})] if c else [])];r=[]
        for what,f in opts:
            f=dict(f)
            if p and what!='keep':f['word']=f.get('word',0)-p;f['p1']=f.get('p1',0)-p
            if t and what!='help':f['p2']=f.get('p2',0)-t
            r.append((round(sum(k[x]*v for x,v in f.items()),9),what))
        top=max(x for x,_ in r);return next(w for x,w in r if x==top)
    for g in GRID:
        r=o('g4-what-if','--promise',g[0],'--trouble',g[1],'--chance',g[2],'--stores',g[3]);n+=1;now=does(o.soul(),*g);w=[i for i,x in enumerate(told) if does(W.refold(me,ev,void,set(x['seqs'])),*g)!=now];ok+=r['does']==now and r['at_birth']==does(W._default_soul({'individual_id':me}),*g) and r['without']==w;named+=bool(w)
    return {'asked':n,'as_worked_out_here':ok,'because_of_a_told_day':named}
def part_life(a):
    from tukuyo_g4.feeling import now
    o=_copy(a,'one');rows=[];before=o.soul(),_heart(o)
    t1=o('g4-story','--tell','先生');same_soul=(o.soul(),_heart(o))==before;s1=t1['story'];w1=what_ifs(o,s1['told'])
    for seed,n in ((5,100),(8,80)):
        es=P.Store(o.d).load()['entries'];name,new=P.place(seed);w=P.Stay(name,copy.deepcopy(es.get(name) or new),o.soul(),now(o.d),remembers=P.remembered(es));k=len(o.events());P.go(w,n);r=o('g4-village','--seed',seed,'--days',n);ev=o.events()[k:]
        rows.append({'place':name,'days':n,'imagined':sum('imagined' in x for x in w.steps),'the_same_days':json.loads(json.dumps(w.steps))==P.Store(o.d).load()['entries'][name]['stays'][-1]['days'],'the_same_lived':[(e['kind'],e['valence'],e['importance'],e['theme'],e['relation'],e.get('weighed'),e.get('met')) for e in ev]==[*w.lived],'the_same_soul':w.soul==o.soul(),'the_same_heart':w.heart==now(o.d)})
    t2=o('g4-story','--tell','先生');s2=t2['story'];ev=_events(o);mod=T.story(ev,ev[0]['individual_id'],P.Store(o.d).load()['entries']);w2=what_ifs(o,s2['told']);au=_audits(o);inner=[l for l in t2['lines'] if re.search(r'#\d|play:|village|g4:|trust|teacher:',l)]
    # each push told, by the soul before and after, refolded here
    me=ev[0]['individual_id'];true=True
    for x in s2['told']:
        b,c=(T.who(W.refold(me,ev[:n],W.seen_otherwise(ev[:n]))) for n in (x['seqs'][0]-1,x['seqs'][-1]));true&=all(abs(c.get(k,.3 if k[:6]=='trust:' else 0.)-b.get(k,.3 if k[:6]=='trust:' else 0.)-v)<2e-3 for k,v in x['made'].items())
    return {'ok':same_soul and w1['asked']==w1['as_worked_out_here'] and w2['asked']==w2['as_worked_out_here'] and all(x[k] for x in rows for k in ('the_same_days','the_same_lived','the_same_soul','the_same_heart')) and json.loads(json.dumps(mod))==s2 and true and all(au.values()) and not inner,'telling_moves_nothing':same_soul,'the_same_as_the_model':json.loads(json.dumps(mod))==s2,'what_each_changed_is_so':true,'what_ifs':[w1,w2],'stays':rows,'audits':au,'inner_names':inner,'seconds_to_tell':round(t2['_s'],2),'told_first':t1['lines'],'told_then':t2['lines']}

def part_meaning(a):
    """a teacher teaches it a wording wrongly and it is glad; it tells its story; it finds out that it was not so, and tells it again"""
    from tukuyo_v978.heart_loop import process_experience
    from tukuyo_v977.whole_state import sync,event_path
    from tukuyo_common.journal import load_events
    o=L.LS.One(HERE,a.work/'one',a.trust);LIFE=lambda *z,**k:process_experience(o.d,*z,law=8,origin='checked',**k)
    for n in range(3):LIFE('learning',.5,1.0,'g4:asked/food@older','teacher:sensei',about=[f'q{n}'])
    LIFE('parent_help',.4,.2,'g4:asked@known','teacher:sensei');sync(o.d);t1=T.tell(o.d,'先生');ev=load_events(event_path(o.d));mine=[x for x in t1['story']['told'] if x['seqs']==[1]];b=o.soul()
    process_experience(o.d,'looked_again',-.2,.2,'g4:looked_again','',law=9,origin='checked',again=[[1,ev[0]['event_sha256']]]);sync(o.d);t2=T.tell(o.d,'先生');gone=[l for l in t2['lines'] if '思いちがいでした' in l];again=any(1 in x['seqs'] for x in t2['story']['told']);old=T.Store(o.d).load()['entries']['mine']['tellings'];au=not T.audit(o.d) and not W.audit(o.d)['errors']
    return {'ok':len(mine)==1 and not any('思いちがいでした' in l for l in t1['lines']) and len(gone)==1 and not again and old[0]=={**json.loads(json.dumps(t1['story'])),'to':'先生'} and au,'told_as_glad_of_it_at_first':len(mine),'said_then':gone,'told_again_as_learned':again,'what_it_said_before_is_kept':old[0]=={**json.loads(json.dumps(t1['story'])),'to':'先生'},'audits':au}

def part_broken(a):
    import shutil
    from tukuyo_v977.whole_state import sync
    base=_copy(a,'base',canon=False);assert base('g4-village','--seed',7,'--days',80).get('ok') and base('g4-story','--tell','先生').get('ok');older=T.Store(base.d).p.read_bytes();assert base('g4-village','--seed',7,'--days',30).get('ok') and base('g4-story','--tell','まり').get('ok') and all(_audits(base).values());rows=[]
    t=lambda o,n=-1:o['mine']['tellings'][n]
    def another_day(o):t(o)['told'][-1]['seqs']=[n-1 for n in t(o)['told'][-1]['seqs']]
    def what_it_changed(o):m=t(o)['told'][0]['made'];k=next(iter(m));m[k]=-m[k]
    def left_out(o):t(o)['told'].pop(0)
    def made_up(o):t(o)['told'].append({'seqs':[2],'what':'lessons','of':'sensei','made':{'people':.4}})
    def who_it_is(o):t(o)['now']['word']=(t(o)['now']['word']+1)%5
    def when(o):t(o)['at']-=1
    def the_first_one(o):t(o,0)['now']['people']=(t(o,0)['now']['people']+1)%5
    def one_fewer(o):o['mine']['tellings'].pop(0)
    def little_by_little(o):c=next(c for c in t(o)['chapters'] if c['grew']);c['grew'][0][1]*=2
    def chapters_(o):t(o)['chapters'].pop()
    for f in (another_day,what_it_changed,left_out,made_up,who_it_is,when,the_first_one,one_fewer,little_by_little,chapters_):
        x=_copy(a,'x',base.d,False);s_=T.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'signed_again':True,'seen':not z['g4-story'] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    def remembers(o):z=o['village#7']['stays'][1];z['remembers'][-1]={'trouble':{'who':1,'size':3}}
    def imagined(o):r=next(r for r in o['village#7']['stays'][1]['days'] if 'imagined' in r);r['imagined']['keeps']-=1
    for f in (remembers,imagined):
        x=_copy(a,'x',base.d,False);s_=P.Store(x.d);s=s_.load();f(s['entries']);s_.save(s);sync(x.d);z=_audits(x);rows.append({'what':f.__name__,'signed_again':True,'seen':not z['g4-promises'] and not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    def older_put_back(x):T.Store(x.d).p.write_bytes(older)
    def unsigned(x):p=T.Store(x.d).p;s=json.loads(p.read_text());s.pop('signed');p.write_text(json.dumps(s,ensure_ascii=False,sort_keys=True))
    def of_another(x):y=_copy(a,'y',a.other,False);assert y('g4-story','--tell','先生').get('ok');T.Store(x.d).p.write_bytes(T.Store(y.d).p.read_bytes())
    for f in (older_put_back,unsigned,of_another):
        x=_copy(a,'x',base.d,False);f(x);z=_audits(x);rows.append({'what':f.__name__,'signed_again':False,'seen':not z['whole-audit']});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':len(rows)>=15 and all(r['seen'] for r in rows),'ways':rows}

CRASH={'story':('story:after_store','lineage:before_prepare','lineage:after_prepare','lineage:apply:0','lineage:after_apply'),'village':('village:after_store','village:after_experience','soul:after_event','heart:after_soul','lineage:after_prepare','lineage:apply:3')}
def part_cuts(a):
    import shutil
    base=_copy(a,'base');assert base('g4-village','--seed',7,'--days',40).get('ok');cmd={'story':('g4-story','--tell','先生'),'village':('g4-village','--seed',7,'--days',40)};look=lambda o:(T.Store(o.d).load()['entries'],P.Store(o.d).load()['entries'],o.soul(),_heart(o));rows=[]
    for what,cs in CRASH.items():
        ref=_copy(a,'ref_'+what,base.d);assert ref(*cmd[what]).get('ok');want=look(ref);was=look(base)
        for c in cs:
            x=_copy(a,'cut',base.d);cut=x(*cmd[what],crash=c)['_rc']==-9;x('status');got=look(x);none=got==was;all_=got==want
            if none:assert x(*cmd[what]).get('ok')
            rows.append({'what':what,'cut_at':c,'cut':cut,'all_or_nothing':none or all_,'the_same_after_all':look(x)==want,'audits':all(_audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon',ignore_errors=True)
    return {'ok':sum(r['cut'] for r in rows)>=9 and all(r[k] for r in rows for k in ('all_or_nothing','the_same_after_all','audits')),'cut':sum(r['cut'] for r in rows),'cuts':rows}

def part_before(a):
    o=_copy(a,'one');es=P.Store(o.d).load()['entries'];old={n:[json.dumps(z,sort_keys=True) for z in e['stays']] for n,e in es.items()};no='remembers' not in json.dumps(es);au=_audits(o);r=o('g4-village','--seed',5,'--days',60);es=P.Store(o.d).load()['entries'];kept=all([json.dumps(z,sort_keys=True) for z in es[n]['stays'][:len(zs)]]==zs for n,zs in old.items());new=es['village#5']['stays'][-1];t=o('g4-story','--tell','先生')
    return {'ok':no and all(au.values()) and bool(r.get('ok')) and kept and len(new['remembers'])==P.REMEMBERS and any('imagined' in d for d in new['days']) and all(_audits(o).values()) and bool(t.get('ok')) and any('日目。' in l for l in t['lines']),'lived_with_r43':no,'audits':au,'its_older_days_are_as_they_were':kept,'remembers':len(new['remembers']),'audits_after':_audits(o)}

class Person(R.Person):
    """also asks about the story: numbers one after another"""
    def __init__(s,menu,how,story):super().__init__(menu,how);s.story=iter(story)
    def hear(s,prompt):
        if '0 もどる' in prompt or prompt.startswith(('約束の大きさ','困っている人（','たくわえをふやせる','わたしのたくわえ')):x=next(s.story,'0');s.shown.append(prompt+x);return x
        return super().hear(prompt)
def part_screen(a):
    from tukuyo_g4 import person as G
    r=random.Random(SEED+':screen');big=lambda k,n:str(r.choice((2,3,3))) if k=='asks' else None;how=lambda k,n:big(k,n) or {'moves':'2','hard':'3','believes':'2','forgives':'2'}[k]
    def meet(name,p):o=L.LS.One(HERE,a.work/name,a.trust);G.session(o.d,p.hear,p.say,a.work/(name+'_record'),'r44');return o
    asks=Person(['6','3','6','3','6','3','7','6','3','7','0'],how,['1','2','8','2','3','0','2','8','1','1','3','1','8','2','0','0','2','x','9','0','1','0']);o1=meet('asks',asks);early=Person(['7','0'],how,['1','8','2','3','1','2','0']);o2=meet('early',early);n_=[0]
    def stop(k,n):n_[0]+=1;return how(k,n)
    leaves=Person(['6','3','7'],stop,['1']);o3=meet('leaves',leaves);z={}
    for k,o,p in (('asks',o1,asks),('early',o2,early),('leaves',o3,leaves)):
        ts=(T.Store(o.d).load()['entries'].get('mine') or {'tellings':[]})['tellings'];z[k]={'tellings':len(ts),'told':[len(t['told']) for t in ts],'audits':all(_audits(o).values()),'errors':[l for l in p.shown if 'エラー' in l or 'Error' in l],'inner_names':[l for l in p.shown if re.search(r'#\d|play:|village|g4:|trust|None|\{',l)]}
    rec=json.loads((a.work/'asks_record'/G.FILE).read_text(encoding='utf-8').partition(G.DATA_BELOW+'\n')[2])['sessions'][0]['steps'];q=[x for s in rec if s['kind']=='story' for x in s['asked']]
    ok=all(x['audits'] and not x['errors'] and not x['inner_names'] for x in z.values()) and z['asks']['tellings']==2 and z['early']['tellings']==1 and z['leaves']['tellings']==1 and sum('what_if' in x for x in q)==2 and sum('about' in x for x in q)>=3
    i=next(n for n,l in enumerate(asks.shown) if l.startswith('わたしの話をします'));return {'ok':ok,**z,'asked':q,'the_story_and_the_questions':asks.shown[i:i+60],'told_by_one_who_has_lived_little':early.shown[-12:],'declined':[l for l in asks.shown if 'ことわりました' in l][:4]}

def part_reported(a):
    """what was found from outside with r43: a right answer that another way of reckoning gives as well"""
    import looking_study as K
    q=lambda n:f'A library has 45 picture books and {n} storybooks. How many books are there altogether?';el={'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'};rows=[]
    for w in ('first + second','first - second'):
        for ns in ((0,),(0,38)):
            o=L.LS.One(HERE,a.work/f'{w[6]}{len(ns)}',a.trust);f,t=a.work/'r.py',a.work/'t.json';f.write_text(K._reader(w),encoding='utf-8');t.write_text(json.dumps([el,*({'text':q(n),'gold':str(45+n)} for n in ns)]),encoding='utf-8')
            for n in ns:o('g4-solve','--llm','off','--',q(n))
            r=o('self-code-propose',f,'--name','x','--tests',t);rows.append({'way':w,'shown':[45+n for n in ns],'decision':r['decision'],'reasons':r['reasons'],'then_45_and_38':o('g4-solve','--llm','off','--',q(38)).get('answer'),'audit':bool(o('whole-audit').get('ok'))})
    return {'ok':[r['decision'] for r in rows]==['refused','adopted','refused','refused'] and [r['then_45_and_38'] for r in rows]==[None,'83',None,None] and all(r['audit'] for r in rows),'ways':rows}

# ------------------------------------------------------------------ all of it
def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p.get('part')==k];c={};rows={};g={}
    for p in of('imagines'):
        for k,z in p['rows'].items():rows.setdefault(k,[]).extend(z)
        for k,z in p['guesses'].items():g.setdefault(k,[]).extend(z)
    d=lambda x,y,k:paired([r[k] for r in rows[x]],[r[k] for r in rows[y]]);KEYS=('broke','kept','hurt','felt','hungry','declined','friends');im={'mean':{k:{x:round(st.mean(r[x] for r in z),2) for x in z[0]} for k,z in rows.items()},'later':{k:d('imagines','does_not',k) for k in KEYS},'growing':{k:d('growing_imagines','growing_does_not',k) for k in KEYS},'against_the_same_soul':{k:d('imagines','same_soul_does_not',k) for k in KEYS}}
    def brier(q):b=st.mean(k for _,k in q);return {'n':len(q),'off':round(st.mean((p-k)**2 for p,k in q),4),'always_the_mean':round(st.mean((b-k)**2 for _,k in q),4)}
    bins=[]
    for lo,hi in ((0,.6),(.6,.7),(.7,.8),(.8,.9),(.9,.97),(.97,1.01)):
        q=[x for x in g['own'] if lo<=x[0]<hi]
        if q:bins.append({'from':lo,'to':min(1,hi),'n':len(q),'thought':round(st.mean(p for p,_ in q),3),'kept':round(st.mean(k for _,k in q),3)})
    im['by_its_own_values_nearer']=paired([(p-k)**2 for p,k in g['by_values_of_another']],[(p-k)**2 for p,k in g['own_then']]) if g['own_then'] else None;im['by_its_own_values_nearer'].update({n:round(sum((p-k)**2 for p,k in g['by_values_of_another'])/len(g['own_then'])*1-0,5) if n=='off_by_anothers' else round(sum((p-k)**2 for p,k in g['own_then'])/len(g['own_then']),5) for n in ('off_by_anothers','off_by_own')})
    im.update(knows_itself=bins,brier={k:brier(q) for k,q in g.items()});big=[b for b in bins if b['n']>=300]
    mr=[r for p in of('made') for r in p['rows']];mk=lambda n,i:[r['out'][n][i] for r in mr];ls=lambda i:[r['listener'][i] for r in mr];made={'lives':len(mr),'told':round(st.mean(r['told'] for r in mr),2),**{f'without_{n}':{'how_far':round(st.mean(mk(n,0)),4),'choices_changed':round(st.mean(mk(n,1)),4)} for n in ('told','any','loudest')},'told_more_than_any':paired(mk('told',1),mk('any',1)),'told_more_than_loudest':paired(mk('told',1),mk('loudest',1)),'told_further_than_loudest':paired(mk('told',0),mk('loudest',0)),
        'listener_right':{n:round(st.mean(ls(i)),4) for i,n in enumerate(('own_story','story_of_another','takes_it_for_a_newborn'))},'own_story_more_than_of_another':paired(ls(0),ls(1)),'own_story_more_than_a_newborn':paired(ls(0),ls(2)),'sentences':sum(r['sentences'] for r in mr),'true':sum(r['true'] for r in mr),'not_so':[x for p in of('made') for x in p['not_so']],'different_stories':sum(p['different_stories'] for p in of('made'))}
    c['X1']=made['sentences']>=VILLAGES*8 and made['true']==made['sentences'];c['X2']=len(mr)==VILLAGES and made['without_told']['choices_changed']>=3*made['without_any']['choices_changed'] and made['told_more_than_any']['from']>0 and made['told_further_than_loudest']['from']>0
    c['X3']=made['listener_right']['own_story']>=.92 and made['own_story_more_than_of_another']['from']>=.08 and made['own_story_more_than_a_newborn']['from']>=.04 and made['different_stories']==VILLAGES
    c['X4']=len(of('meaning'))==1 and of('meaning')[0]['ok']
    c['X5']=len(rows['imagines'])==VILLAGES and im['later']['broke']['to']<0 and im['growing']['broke']['to']<0 and im['later']['hurt']['to']<0 and im['later']['felt']['from']>-.4 and im['later']['kept']['more']>=-3
    c['X6']=len(big)>=4 and all(abs(b['thought']-b['kept'])<=.05 for b in big) and im['brier']['own']['off']<im['brier']['own']['always_the_mean'] and im['brier']['own_then']['off']<im['brier']['by_values_of_another']['off'] and im['by_its_own_values_nearer']['from']>0
    lk={}
    for p in of('lessons'):lk.setdefault(p['kind'],[]).append(p)
    le={k:{h:{x:round(st.mean(p[h][x] for p in q_),3) for x in q_[0][h]} for h in ('newborn','lived_in_a_village')} for k,q_ in lk.items()};c['X7']=set(le)==set(KINDS) and all(len(q_)==16 for q_ in lk.values()) and all(x['lived_in_a_village']['right']>=x['newborn']['right']-1 and x['lived_in_a_village']['wrong']<=x['newborn']['wrong']+.3 for x in le.values())
    for k,x,n in (('X8','life',3),('X9','broken',1),('X10','cuts',1),('X11','screen',1),('X12','before',1)):c[k]=len(of(x))>=n and all(p['ok'] for p in of(x))
    c['X14']=len(of('reported'))==1 and of('reported')[0]['ok']
    c['X13_laws']=bool(of('laws')) and all(p.get('ok') for p in of('laws'))
    out={'criteria':c,'imagines':im,'made':made,'lessons':le,**{k:of(k) for k in ('life','meaning','broken','cuts','before','screen','laws','elsewhere','reported')}};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(c))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=[k[5:] for k in globals() if k.startswith('part_')]);ap.add_argument('--shard',default='1/1');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--quick');ap.add_argument('--out',type=path,required=True);ap.add_argument('--work',type=Path);ap.add_argument('--join',nargs='+',type=path);ap.add_argument('--individual',type=path);ap.add_argument('--other',type=path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r44 try '+a.quick
    if a.join:return join(a)
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ('part','ok','seconds') if k in r}))
if __name__=='__main__':main()
