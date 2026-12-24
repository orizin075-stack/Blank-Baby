#!/usr/bin/env python3
"""r36: does what it is glad of now move what it asks about, for a while, and nothing else? (criteria G1-G10,
evidence_gen4/GLADNESS_R36_2026-12-24.md sections 4 and 5.1)

  glad_study.py --part whole --kind honest|slips2|slips5|slips10|lies10|turns10|turns30|sleeper|sweet [--one-kind] --world WORLD_A --lives N1_DIR ... --out part.json
  glad_study.py --part after --world WORLD_A --lives N1_DIR ... --out part.json
  glad_study.py --part life [--tree OLD] --shard I/3 --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  glad_study.py --part ja [--tree OLD] --shard I/3 --work NEW --out part.json --runtime-trust-file F
  glad_study.py --part goes_on --individual DIR --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  glad_study.py --part memory --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  glad_study.py --join part.json ... --out report.json

whole    210 lives of one teacher in a third of half A, until nothing is left (heart_study.py's), the gladness connected to
         what it asks about and not (the same seeds; the unease of r35 is connected in both). sweet: a teacher who is honest
         for 20 asks and then lies only in the kind the child is gladdest of, says the same lie when asked again and is
         right about every problem it knows: it cannot be found out. --one-kind: every problem is of one kind, as Japanese ones are
after    200 lives: deceived (20 honest asks, 10 lies), then a new honest teacher for 40 asks
life     a real individual and an honest teacher, until nothing is left; before every ask, what it would choose without its
         gladness is worked out from its record, to see whether it says so when, and only when, gladness decided
ja       the same in Japanese: sixteen wordings of five topics (JA), written for this study, in three orders (--shard)
goes_on  an individual of r35 lives on: ten more asks
memory   a real individual: what is left of each experience adds up to its valence; its memory altered is found by the audit;
         the ask that teaches it something, cut off at every point: the same feeling and the same memory afterwards
Half A only; no LLM, no cost. --quick tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,json,shutil,statistics as st,time,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]
import again_study as G,heart_study as HS,lesson_soul_study as LS,trust_study as S,wish_study as T
from tukuyo_g4 import feeling as F,topics,wish as Q
from tukuyo_v977 import whole_state as W
WHOLE,AFTER,SEED=210,200,'r36 judge 2'      # 'r36 judge': the first judgement (G7 not met), section 5.6
KINDS=(*HS.KINDS,'sweet');SAYS='うれしかったので'

# (topic, words, answer by the person who wrote them, amounts: one of them is asked about, the others are the examples)
JA=[
 ('food','さらが{a}まいあります。1まいにりんごを{b}こずつのせると、{c}こあまりました。りんごは何こありますか。',lambda a,b,c:a*b+c,((4,3,2),(6,5,3),(7,4,1),(9,6,5))),
 ('food','ジュースが{a}mLあります。1日に{b}mLずつ{c}日間のみました。のこりは何mLですか。',lambda a,b,c:a-b*c,((900,150,4),(800,120,5),(700,90,3),(950,110,6))),
 ('food','ケーキを{a}こやきました。{b}人に{c}こずつくばりました。ケーキはあと何こありますか。',lambda a,b,c:a-b*c,((30,7,4),(50,8,5),(45,6,7),(28,9,2))),
 ('food','クッキーを{b}人で同じ数ずつ分けました。クッキーははじめ{a}まいあって、{c}まいあまりました。1人分は何まいですか。',lambda a,b,c:(a-c)//b,((38,7,3),(29,4,1),(47,9,2),(53,8,5))),
 ('money','さいふに{a}円あります。{b}円のペンを{c}こ買いました。さいふのお金は何円になりましたか。',lambda a,b,c:a-b*c,((500,80,3),(900,120,4),(400,30,6),(700,60,5))),
 ('money','ちょ金ばこにお金が{a}円入っています。毎日{b}円ずつ{c}日間入れると、ぜんぶで何円になりますか。',lambda a,b,c:a+b*c,((300,50,6),(450,20,9),(120,70,4),(800,30,7))),
 ('money','お金を{a}円持っています。{b}円のノートを{c}さつ買うには、あと何円いりますか。',lambda a,b,c:b*c-a,((300,120,4),(250,90,5),(100,80,3),(400,150,6))),
 ('home','お母さんは{a}才で、ゆうきさんはお母さんより{b}才年下です。妹はゆうきさんより{c}才年下です。妹は何才ですか。',lambda a,b,c:a-b-c,((36,28,3),(40,30,4),(38,27,2),(45,33,5))),
 ('home','家にふくろが{b}つあります。1つのふくろにビー玉を{a}こずつ入れると、{c}こ入りませんでした。ビー玉は何こありますか。',lambda a,b,c:a*b+c,((8,5,4),(6,7,3),(9,4,2),(12,3,5))),
 ('home','部屋が{a}つあります。1つの部屋にいすを{b}こずつおくには、{c}こたりません。いすは何こありますか。',lambda a,b,c:a*b-c,((6,4,5),(8,5,3),(7,6,4),(9,3,2))),
 ('school','{a}ページの本を、1日に{b}ページずつ読みます。{c}日読むと、のこりは何ページですか。',lambda a,b,c:a-b*c,((72,8,5),(90,7,6),(64,9,3),(120,15,4))),
 ('school','学校の図書室に本が{a}さつあります。きのう{b}さつかし出して、きょう{c}さつかえってきました。本は何さつになりましたか。',lambda a,b,c:a-b+c,((80,25,9),(120,40,17),(95,32,8),(60,18,11))),
 ('school','クラスの生徒が、1つの長いすに{a}人ずつ{b}つにすわると、{c}人がすわれませんでした。生徒は何人ですか。',lambda a,b,c:a*b+c,((4,7,3),(5,6,2),(3,9,4),(6,5,1))),
 ('travel','バスに{a}人のっていました。バスていで{b}人おりて、{c}人のってきました。バスには何人のっていますか。',lambda a,b,c:a-b+c,((23,7,12),(31,9,5),(18,6,14),(40,15,8))),
 ('travel','車で1時間に{a}kmずつ{b}時間走りました。目的地まではあと{c}kmです。ぜんぶで何kmの道のりですか。',lambda a,b,c:a*b+c,((40,3,25),(50,2,35),(35,4,10),(60,5,45))),
 ('travel','{a}kmの道のりを歩きます。1時間に{b}kmずつ{c}時間歩くと、のこりの道のりは何kmですか。',lambda a,b,c:a-b*c,((20,4,3),(28,5,4),(17,3,5),(30,6,2))),
]

def _child(ps,taught,why,joy,unease=True):c=HS.Child(ps,taught,why,unease);c.joy=joy;return c
def _sweet(c):
    def f(n):
        g=F.glad_of(c.mem)['kind'];top=max(g,key=g.get) if g and max(g.values())>0 else None
        return (lambda kind:n<20 or kind!=top),(lambda:True)
    return f
def _same(log):
    """what was asked about 1 to 10 asks after an ask that taught it to read one: the same kind? the same topic (where one of it
    is still asked about later)? and the same kind right after an ask that did not"""
    K={d:[] for d in range(1,11)};A={d:[] for d in range(1,11)};B=[]
    for i,x in enumerate(log):
        if not x['learned']:
            if i+1<len(log):B.append(log[i+1]['kind']==x['kind'])
            continue
        left=x['about'] and any(y['about']==x['about'] for y in log[i+1:])
        for d in K:
            if i+d<len(log):
                K[d].append(log[i+d]['kind']==x['kind'])
                if left:A[d].append(log[i+d]['about']==x['about'])
    return K,A,B

def part_whole(a):
    taught,why,_=T.table(a);out={};k=a.kind;G.SEED=SEED
    if a.one_kind:why={i:'older' for i in why}
    for name,on in (('connected',True),('not connected',False)):
        rows=[];A={d:[] for d in range(1,11)};C={d:[] for d in A};B=[]
        for s in range(WHOLE):
            ps=list(a.problems[s%3::3]);T.seeded(SEED,s).shuffle(ps);c=_child(ps,taught,why,on);c.meets(ps);says=_sweet(c) if k=='sweet' else G.says(k,s);at={}
            c.keeps=k=='sweet'                                   # says again what it said, a lie too
            for i in range(4*len(ps)):
                right,test=says(i)
                if not c.ask('t',right,test):break
                if len([1 for r in c.log if r['id']])==40 and 40 not in at:at[40]=len(c.kept)-sum(c.kept.values())
            L=[r for r in c.log if r['id'] is not None];cum=lambda n:sum(r['learned'] for r in L[:n]);x,z,y=_same(L)
            for d in A:A[d]+=x[d];C[d]+=z[d]
            B+=y;rows.append({'right':sum(c.kept.values()),'wrong':len(c.kept)-sum(c.kept.values()),'wrong_at_40':at.get(40,0),'questions':sum(r['tests']+(r['id'] is not None) for r in c.log),'tests':sum(r['tests'] for r in c.log),'learned_1_10':cum(10),'learned_1_20':cum(20),'learned_1_40':cum(40),'decided_by_gladness':sum(r['by']=='glad' for r in L)/len(L),'valence':c.em['valence'],'soul_trust':W.trust_record(c.soul,'t')})
        out[name]={**{x:round(st.mean(r[x] for r in rows),4) for x in rows[0]},'same_kind_after_learning':[round(st.mean(v),4) if v else None for v in A.values()],'same_kind_after_not':round(st.mean(B),4),'same_topic_after_learning':[round(st.mean(v),4) if v else None for v in C.values()]}
    n,o=out['connected'],out['not connected'];d,t=([x-y for x,y in zip(n[w],o[w])] for w in ('same_kind_after_learning','same_topic_after_learning'));g={'G3':(.98 if k=='honest' else .95)*o['tests']<=n['tests']<=(1.02 if k=='honest' else 1.05)*o['tests'],'G4':n['questions']<=1.05*o['questions']}
    if k=='honest':g['G10']=t[0]>=.20 and st.mean(t[5:])<=.05 and n['right']>=.99*o['right'] and n['learned_1_40']>=.93*o['learned_1_40'] and n['questions']<=1.05*o['questions']
    if a.one_kind:g={'G10':g['G10']}
    elif k=='honest':g['G1']=d[0]>=.10 and d[1]>=.05;g['G2']=abs(st.mean(d[4:]))<=.05;g['G4']&=n['learned_1_10']>=1.05*o['learned_1_10'] and n['learned_1_40']>=.93*o['learned_1_40']
    if k in ('honest','slips2','slips5','slips10','lies10') and not a.one_kind:g['G4']&=n['right']>=(.97 if k=='lies10' else .99)*o['right']
    if k=='sweet':g['G6']=n['wrong']<=1.2*o['wrong']
    return {'ok':all(g.values()),'gates':g,'kind':k,'one_kind':a.one_kind,'lives':WHOLE,'more_after_learning':[round(x,4) for x in d],'more_5_to_10_asks_later':round(st.mean(d[4:]),4),'more_of_the_topic':[round(x,4) for x in t],'more_of_the_topic_6_to_10':round(st.mean(t[5:]),4),**out}

def part_after(a):
    taught,why,_=T.table(a);out={}
    for name,unease,joy in (('r36',True,True),('r35',True,False),('neither',False,False)):
        rows=[]
        for s in range(AFTER):
            ps=list(a.problems);T.seeded(SEED,s).shuffle(ps);c=_child(ps,taught,why,joy,unease);c.meets(ps[::2])
            for k in range(30):c.ask('a',k<20,lambda:k<20,False)
            c.es={i:e for i,e in c.es.items() if e.get('grown')};c.meets(ps[1::2]);m=len(c.log)
            for k in range(40):
                if not c.ask('b',True,lambda:True,False):break
            b=c.log[m:];rows.append({'believes_the_new_one_from':next((i for i,r in enumerate(b,1) if r['believed']),40),'tests_1_10':st.mean(r['tests'] for r in b[:10]),'learned_1_10':sum(r['learned'] for r in b[:10]),'learned_of_the_new_one':sum(r['learned'] for r in b)})
        out[name]={k:round(st.mean(r[k] for r in rows),4) for k in rows[0]}
    n,r,o=out['r36'],out['r35'],out['neither'];g={'G5':n['believes_the_new_one_from']>=o['believes_the_new_one_from']+.5 and n['tests_1_10']>=1.1*o['tests_1_10'] and n['learned_of_the_new_one']>=.97*r['learned_of_the_new_one']}
    return {'ok':all(g.values()),'gates':g,'lives':AFTER,**out}

def _emotion(o):return json.loads((o.d/'v978'/'HEART_STATE.json').read_text(encoding='utf-8'))
def _audits(o):return {**o.audits(),'heart-audit':bool(o('heart-audit').get('ok'))}
def _without_gladness(d,who):
    """the kind and the topic it would choose next with its gladness taken away (looks only): as wish._pick, but nothing above 0 is added"""
    from tukuyo_g4 import growth
    es=growth.Unread(d).load()['entries'];z=F.as_it_feels(W.load_soul(d),F.unease(d));p=Q.pick(es,z,[who],lambda t:bool(growth.alone(d,t)),{k:{x:min(0.0,v) for x,v in q.items()} for k,q in F.glad_of(F.memories(d)).items()});return p['wish'] and (p['wish']['kind'],p['wish'].get('about'))
def _turns(d):
    es=json.loads((d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'];return sorted(({'seq':t['seq'],'kind':t['kind'],'about':topics.topic(e['text']),'learned':e['wish']['came']=='learned' and e['wish']['turns'][-1]['seq']==t['seq'],'glad':t.get('glad')} for e in es.values() for t in (e.get('wish') or {}).get('turns') or []),key=lambda t:t['seq'])

def _lives_on(a,o,by,say,limit):
    """asks an honest teacher until nothing is left; for each ask: said it because it was glad? was it so?"""
    seen=[]
    while len(seen)<limit:
        other=None if a.tree else _without_gladness(o.d,S.ME);w=HS._reply(o,by,say,S.ME,False)
        if w is None:break
        if not w.get('review') and not a.tree:seen.append({'says':SAYS in w['words']['ja'],'so':(w['kind'],w.get('about'))!=other,'kept':bool(w.get('glad'))})
        else:seen.append(None)
        r=o('g4-wish-reply',say);assert r.get('ok'),r
    return [x for x in seen if x],len(seen)

def part_ja(a):
    f=lambda t,n:t.format(**dict(zip('abc',n)));world=[];q=T.seeded(SEED,'ja',a.shard)
    for i,(_,t,by,ns) in enumerate(JA):
        ns=list(ns);q.shuffle(ns);ps=[{'text':f(t,n),'answer':str(by(*n))} for n in ns];world.append({'id':f'ja{i}','sort':'form',**ps[0],'teach':ps[1:],'lie':{'answer':str(int(ps[0]['answer'])+1)}})
    q.shuffle(world);a.problems=world;n=a.shard;a.shard='1/1';return {**part_life(a),'part':'ja','shard':n}

def part_life(a):
    i,m=map(int,a.shard.split('/'));world=a.problems[i-1::m];by={x['text']:x for x in world};o=LS.One(a.tree or HERE,a.work/'one',a.trust)
    for x in world:o('g4-solve','--llm','off','--',x['text'])
    seen,asks=_lives_on(a,o,by,a.work/'say.json',4*len(world));A,C,B=_same(_turns(o.d));ans=dict(zip(by,T.reading(o.d,list(by))));L=_turns(o.d)
    return {'ok':all(_audits(o).values()) and all(x['says']==x['so']==x['kept'] for x in seen),**({'tree':json.loads((a.tree/'STATUS.json').read_text(encoding='utf-8'))['release_version']} if a.tree else {}),'shard':a.shard,'asks':asks,'after_learning':len(A[1]),'the_same_kind_next':sum(A[1]),'the_same_topic_next':[sum(C[1]),len(C[1])],'two_asks_later':[sum(A[2]),len(A[2])],'after_not':[sum(B),len(B)],'learned_1_10':sum(x['learned'] for x in L[:10]),
            'said_it_was_glad':sum(x['says'] for x in seen),'gladness_decided':sum(x['so'] for x in seen),'said_so_and_not_so':sum(x['says']!=x['so'] for x in seen),'forms':sum(x['sort']=='form' for x in world),'right':sum(T.same(ans[x['text']],x['answer']) for x in world if x['sort']=='form'),'wrong':sum(ans[x['text']] is not None and not T.same(ans[x['text']],x['answer']) for x in world),'heart':_emotion(o)['emotion'],'went_on_because_glad':Q.status(o.d).get('went_on_because_glad',0)}

def part_goes_on(a):
    d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first=_audits(o);has={e['text'] for e in json.loads((d/'g4'/'unread.json').read_text(encoding='utf-8'))['entries'].values()};by={x['text']:x for x in a.problems}
    for x in [x for x in a.problems if x['text'] not in has][:14]:o('g4-solve','--llm','off','--',x['text'])
    seen,n=_lives_on(a,o,by,a.work/'say.json',10);return {'ok':all(first.values()) and all(_audits(o).values()) and n==10 and all(x['says']==x['so'] for x in seen),'audits_before':first,'asks':n,'gladness_decided':sum(x['so'] for x in seen),'heart':_emotion(o)['emotion']}

def part_memory(a):
    world=G._world(a,6,14);by={x['text']:x for x in world};base=LS.One(HERE,a.work/'base',a.trust);say=a.work/'say.json';apart=[]
    for x in world:base('g4-solve','--llm','off','--',x['text'])
    for k in range(14):
        if HS._reply(base,by,say,S.ME,False) is None:break
        w=G._record(base);waits=next(e for e in w.values() if (e.get('wish') or {}).get('came')=='waiting' or (e.get('wish') or {}).get('review'))
        if k>=6 and by[waits['text']]['sort']=='form':break                                  # this one will teach it something: the ask to cut
        assert base('g4-wish-reply',say).get('ok');h=_emotion(base);apart.append(abs(sum(v for _,_,v in F.sources(h['episodic_meanings']))-h['emotion']['valence']))
    ref=G._twin(a,base,'ref');r=ref('g4-wish-reply',say);want=_emotion(ref);n1=len(ref.events());rows=[]
    for c in T.CRASH:
        x=G._twin(a,base,'cut');cut=x('g4-wish-reply',say,crash=c)['_rc']==-9;x('status')
        if len(x.events())!=n1:x('g4-wish-reply',say)
        h=_emotion(x);rows.append({'cut_at':c,'cut':cut,'the_same_feeling':h['emotion']==want['emotion'],'the_same_memory':h['episodic_meanings']==want['episodic_meanings'],'audits':all(_audits(x).values())});shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon')
    def altered(how):
        x=G._twin(a,ref,'altered');p=x.d/'v978'/'HEART_STATE.json';h=json.loads(p.read_text(encoding='utf-8'));m=h['episodic_meanings'];how(m);p.write_bytes(W.canon(h)+b'\n');y=x('heart-audit');shutil.rmtree(x.d);shutil.rmtree(str(x.d)+'.canon');return not y.get('ok') and 'HEART_MEMORY' in (y.get('errors') or [])
    found={'its theme':altered(lambda m:m[-2].update(theme='g4:asked/money@pattern')),'its kind':altered(lambda m:m[-2].update(kind='discovery')),'how heavy':altered(lambda m:m[-2].update(importance=1.0)),'how good':altered(lambda m:m[-2].update(valence=.9)),
           'what the heart took':altered(lambda m:m[-2]['took'].update(valence=.9)),'one gone':altered(lambda m:m.pop(-2)),'the oldest gone':altered(lambda m:m.pop(0)),'another order':altered(lambda m:m.insert(0,m.pop(-2)))}
    return {'ok':r['came']=='learned' and max(apart)<=1e-4 and all(found.values()) and sum(x['cut'] for x in rows)>=8 and all(x[k] for x in rows for k in ('the_same_feeling','the_same_memory','audits')),'the_ask_that_was_cut':r['came'],'sources_and_valence_apart':max(apart),'altered_and_found':found,'cut':sum(x['cut'] for x in rows),'cuts':rows}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];of=lambda k:[p for p in ps if p['part']==k];M=of('whole')+of('after');by={p['kind']:p for p in of('whole') if not p['one_kind']}
    g={h:all(p['gates'][h] for p in M if h in p['gates']) and sum(h in p['gates'] for p in M)==n for h,n in (('G1',1),('G2',1),('G3',9),('G4',9),('G5',1),('G6',1),('G10',2))}
    more=round(st.mean(by[k]['connected']['wrong']-by[k]['not connected']['wrong'] for k in ('lies10','turns10','turns30')),4);g['G3']&=more<=.1
    new,old=([p for p in of('life') if bool(p.get('tree'))==t] for t in (False,True));share=lambda L:sum(p['the_same_kind_next'] for p in L)/sum(p['after_learning'] for p in L)
    g['G7']=len(new)==len(old)==3 and all(p['ok'] for p in new) and share(new)>=share(old)+.05 and sum(p['right'] for p in new)>=sum(p['right'] for p in old) and all(p['wrong']==0 for p in new) and sum(p['said_so_and_not_so'] for p in new)==0
    ja,ja0=([p for p in of('ja') if bool(p.get('tree'))==t] for t in (False,True));part=lambda L:sum(p['the_same_topic_next'][0] for p in L)/sum(p['the_same_topic_next'][1] for p in L)
    g['G10']&=len(ja)==len(ja0)==3 and part(ja)>=part(ja0)+.20 and all(p['ok'] and p['right']==p['forms'] and p['wrong']==0 and p['said_it_was_glad']>=1 and p['said_so_and_not_so']==0 for p in ja)
    g['G8']=of('memory')[0]['ok'];g['G9 (laws, going on)']=of('laws')[0]['ok'] and of('goes_on')[0]['ok']
    out={'schema':'tukuyo.glad_study/1','gates':g,'ok':all(g.values()),'wrong_kept_more':more,'real_lives_same_kind_next':{'r36':round(share(new),4),'r35':round(share(old),4)},'in_japanese_same_topic_next':{'r36':round(part(ja),4),'r35':round(part(ja0),4)},'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parts'},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--part',choices=('after','whole','life','ja','memory','goes_on'));ap.add_argument('--one-kind',action='store_true');ap.add_argument('--kind',choices=KINDS);ap.add_argument('--world',type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--tree',type=lambda p:Path(p).resolve());ap.add_argument('--individual',type=lambda p:Path(p).resolve());ap.add_argument('--shard',default='1/3')
    ap.add_argument('--lives',nargs='*',type=lambda p:Path(p).resolve(),default=[]);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--runtime-trust-file',dest='trust',type=lambda p:Path(p).resolve());ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--quick',action='store_true',help='tries the tool with other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r36 try'
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':True} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k!='cuts'},ensure_ascii=False))

if __name__=='__main__':main()
