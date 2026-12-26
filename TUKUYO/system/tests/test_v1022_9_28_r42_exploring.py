"""r42: finding out by itself, tied to its soul, and playing with a person (evidence_gen4/EXPLORING_R42_2026-12-26.md)"""
import copy,io,json,os,re,shutil,sys,tokenize
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import api,choose,explored as E,exploring as X,looking_again as LA,own,person as P,playing as G,sense as SE,trusting as K,wish as Q,worlds as V
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
import exploring_study as Z
from test_v1022_9_self_code import cli

posix=pytest.mark.skipif(os.name!='posix',reason='as the other tests of the screen')

BORN=lambda:W._default_soul({'individual_id':'MODEL'})
def walk(world='fog',seed=7,soul=None,heart=None,**k):name,e=E.place(world,seed);return E.Walk(name,e,soul or BORN(),heart or H.AT_FIRST,**k)
def game(hands,soul=None):
    name,e=E.place('janken',with_='p');w=E.Walk(name,e,soul or BORN(),H.AT_FIRST)
    for h in hands:w.begin();w.choose();w.end(h)
    return w
def trusting(who,held,failed=0.):s=BORN();s.setdefault('trust',{})[who]={'held':float(held),'failed':float(failed)};return s

# ------------------------------------------------------------------ the worlds
def test_the_worlds():
    for w in V.WORLDS:
        n=len(V.WAYS[w]);rs=[V.right(w,5,t,'0') for t in range(1000)];assert set(rs)<=set(range(n)) and 1<=sum(a!=b for a,b in zip(rs,rs[1:]))<=16
        for t in range(0,1000,97):o=V.observation(w,5,t);assert set(o)=={'cue','size','case'} and 0<=V.outcome(w,5,t,0)<=8*o['size'] and V.settle(w,5,t,1)==V.settle(w,5,t,1)
        with pytest.raises(ValueError):V.outcome(w,5,0,n)
    for t in range(60):got=sorted(V.outcome('janken',5,t,i)//V.observation('janken',5,t)['size'] for i in range(3));assert got==[0,2,6]      # rock, scissors, paper: one wins, one draws, one loses
    better=[V.outcome('fog',5,t,V.right('fog',5,t,V.observation('fog',5,t)['cue']))>0 for t in range(2000)];assert .66<sum(better)/2000<.74

# ------------------------------------------------------------------ how it finds out
def test_what_it_was_told_is_not_what_it_saw():
    w=X.new(6);s=X.situation(w,'0');X.hear(w,s,'a',3,.95);assert s['seen']==[1/6]*6 and s['held'][3]==pytest.approx(.95) and X.choose(s)==3
    out=[]
    for _ in range(3):out+=X.lives(w,s,'0',3,0,'fog',0)
    assert not out and s['seen'][3]<1/6 and s['sure'] is None                          # nobody's word proves itself
    w=X.new(3);s=X.situation(w,'0');X.hear(w,s,'a',1,.9);X.hear(w,s,'b',2,.4);out=[]
    while not out:out=X.lives(w,s,'0',1,7,'cooperation',0)
    assert [x[0] for x in out]==['learning','parent_help','parent_error'] and out[0][4]=='a' and out[0][5]==['x:cooperation:1'] and [x[4] for x in out[1:]]==['a','b'] and out[1][3]=='g4:explored@cooperation' and s['open']==[] and s['goal'] is None and w['found'][0]['told_by']==['a']
def test_a_goal_of_its_own():
    w=X.new(3);s=X.situation(w,'0');assert s['goal']['why']=='unknown'
    while s['goal']:out=X.lives(w,s,'0',2,6,'forage',0)
    assert out[0][0]=='discovery' and s['sure']==2
    n=0
    while not s['goal'] and n<30:s=X.situation(w,'0');X.lives(w,s,'0',2,0,'forage',n);n+=1
    assert s['goal']['why']=='missed' and 1<=n<10
def test_changed_or_wrong_from_the_start():
    def life(first,then):
        w=X.new(3);n=0
        for good,k in ((first,40),(then,60)):
            for _ in range(k):s=X.situation(w,'0');j=X.choose(s);X.lives(w,s,'0',j,7 if j==good else 0,'cooperation',n);n+=1
        return w
    w=life(1,2);assert [f['way'] for f in w['found']]==[1,2] and w['found'][0]['over']=='changed' and w['found'][0]['was_right']>.9
    w=X.new(3);n=0                                                                       # luck at first: three times it went well, and never again
    for o in [7]*3+[0]*3:s=X.situation(w,'0');X.lives(w,s,'0',0,o,'cooperation',n);n+=1
    while len(w['found'])<2 and n<60:s=X.situation(w,'0');j=X.choose(s);X.lives(w,s,'0',j,7 if j==2 else 0,'cooperation',n);n+=1
    assert len(w['found'])==2 and w['found'][0]['was_right']<.9
def test_it_claims_no_habit_where_there_is_none():
    import random
    r=random.Random(5);claims=sum(bool(game([r.randrange(3) for _ in range(20)]).w['found']) for _ in range(60));assert claims<=4
    w=game([0]*15);assert w.w['found'][0]['way']==2 and [s['way'] for s in w.e['steps']][-8:]==[2]*8      # paper against one who always shows rock
def test_the_picture_is_made_from_what_it_lived():
    w=E.go(walk('janken',3),600).w;assert w['right'][6]/sum(w['right'])>.55 and w['wrong'][6]/sum(w['wrong'])<.3 and 15<w['visits']/w['changes']<90
    a,b=(json.dumps(E.go(walk(),300).e) for _ in 'ab');assert a==b

# ------------------------------------------------------------------ its soul in it
def test_whom_it_believes():
    b=lambda s,t=0.:X.believes(s,t,'a','fog',6);far=trusting('a',14);near={**far,'trust_domain':{'play:a':{'fog':{'held':0.,'failed':6.}}}};there={**far,'trust':{**far['trust'],'play:a':{'held':0.,'failed':6.}}}
    assert b(far)>b(BORN())>b(trusting('a',2,9))>=1/6 and b(near)<b(far) and b(there)<b(far) and b(far,.6)<b(far) and all(b({**far,'turned':{r:3.}})<b(far)/2 for r in ('a','play:a'))
def test_whether_it_asks():
    def asks(autonomy):
        s=trusting('a',14);s['temper']={**W.temper(s),'autonomy':autonomy};w=E.go(walk('fog',4,s,moves=False),200,{'a':1.});return w.w['asked'].get('a',0)
    assert asks(.1)>asks(.9)>0
    w=walk('fog',4,trusting('a',0,20));w.begin();assert w.would_ask(['a']) is None and w.would_ask([]) is None      # one it does not believe is not asked
def test_whom_it_asks_again():
    w=X.new(6);s=X.situation(w,'0');X.hear(w,s,'a',3,.6);asks=lambda r:bool(X.worth_asking(w,s,3,{'a':r},.2));assert not asks(.6)      # they have just said it
    s['visits']+=X.AGAIN;s['seen']=[.05]*6;s['seen'][3]=.02;s['held']=[1/6]*6;assert asks(.96) and not asks(.6) and not asks(.3)          # their word looks wrong: one it trusts may be asked again, one it is not sure of not
    s['seen'][3]=.3;assert asks(.6)
def test_a_liar_loses_its_trust():
    t={}
    for p in (1.,0.):w=E.go(walk('cooperation',2,trusting('a',3)),400,{'a':p});t[p]=W.trust_record(w.soul,'play:a'),W.trust_record(w.soul,'a'),K.lesson_trust(w.soul,'a')
    assert t[1.][0]>.7 and t[0.][0]<.5 and t[1.][1]==t[0.][1]==t[1.][2]==.8 and t[0.][2]<.7      # what they are in play is kept apart; honesty there proves no lesson, lies warn there too
def test_how_play_counts_in_lessons():
    s=lambda **t:{**BORN(),'trust':{k.replace('_',':'):{'held':float(h),'failed':float(f)} for k,(h,f) in t.items()}};L=lambda **t:K.lesson_trust(s(**t),'a')
    assert L()==.5 and L(a=(6,0))==W.trust_record(s(a=(6,0)),'a')==L(a=(6,0),play_a=(9,2))==L(a=(6,0),play_b=(0,9)) and L(a=(6,0),play_a=(0,3))==pytest.approx(7/11) and L(play_a=(0,3))==.2 and L(a=(12,0),play_a=(0,3))>W.TRUSTED
def test_who_does_not_say():
    w=walk('fog',4,trusting('a',14));w.begin();assert w.would_ask(['a'])=='a';w.told(None);assert w.would_ask(['a']) is None and w.r['asked'][0][1] is None;w.choose();w.end();assert E._again(w.e)[1]==[]

# ------------------------------------------------------------------ kept in the individual
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r42')/'d';assert cli(d,'init')['ok'];r=cli(d,'g4-explore','--world','fog','--seed',7,'--steps',400,'--adviser','mari=95','--adviser','sensei=5');assert r['ok'] and r['walked']==400 and r['found']>=3 and r['asked'];return d
def twin(child,tmp_path,name='t'):d=tmp_path/name;shutil.copytree(child,d);return d
def test_the_same_as_in_the_model(child):
    w=E.go(walk(),400,{'mari':.95,'sensei':.05});e=E.Store(child).load()['entries']['fog#7'];assert json.loads(json.dumps(w.e))==e
    ev=[x for x in load_events(W.event_path(child)) if str(x['theme']).startswith('g4:explored')];assert [(x['kind'],x['theme'],x['relation'],x.get('about')) for x in ev]==[(x[0],*x[3:]) for x in w.lived] and all(x['law']==8 for x in ev)
    wrong=sum(f.get('over')=='wrong' for f in e['w']['found']);assert sum(len(x.get('again') or []) for x in load_events(W.event_path(child)))==wrong
def test_the_audits(child):
    for c in ('whole-audit','soul-identity-audit','heart-audit','g4-explored'):assert cli(child,c)['ok'],c
    assert 'g4_explored' in W._component_hashes(child) and own.not_its_own(child)==[] and E.audit(child)==[]
def change(d,f):
    st=E.Store(d);o=st.load();f(o['entries']);st.save(o);W.sync(d);return E.audit(d)
@pytest.mark.parametrize('what,f',[('WAY',lambda o:o['fog#7']['steps'][50].update(way=(o['fog#7']['steps'][50]['way']+1)%6)),('SOUL_OF_THEN',lambda o:o['fog#7']['steps'][9].update(wary=.77)),('STATE',lambda o:o['fog#7']['w']['found'][0].update(at=1)),
    ('SEEN',lambda o:o['fog#7'].update(seed=8)),('SEEN',lambda o:o['fog#7']['steps'].pop(20)),('SOUL:x:fog#7:1',lambda o:o.pop('fog#7')),('SHAPE',lambda o:o['fog#7'].pop('w'))])
def test_what_was_changed_is_seen(child,tmp_path,what,f):
    d=twin(child,tmp_path);assert any('EXPLORED_'+what in x for x in change(d,f)) and any('EXPLORED' in x for x in W.audit(d)['errors'])
def test_a_store_that_is_not_its_own(child,tmp_path):
    d=twin(child,tmp_path);p=E.Store(d).p;old=p.read_bytes();cli(d,'g4-explore','--world','janken','--steps',30);p.write_bytes(old);assert not cli(d,'whole-audit')['ok']
    p.write_text(p.read_text().replace('"fog"','"FOG"',1))
    with pytest.raises(ValueError):E.Store(d).load()
def test_a_walk_starts_from_now(child,tmp_path):
    d=twin(child,tmp_path);a=E.go(E.draft(d,'janken',3),20);b=E.go(E.draft(d,'janken',3),20);assert E.keep(d,a)['ok']
    with pytest.raises(ValueError,match='NOT_FROM_NOW'):E.keep(d,b)
    assert len(E.Store(d).load()['entries']['janken#3']['steps'])==20 and W.audit(d)['ok']
def test_a_long_life_keeps_its_last_steps(child,tmp_path,monkeypatch):
    d=twin(child,tmp_path);monkeypatch.setattr(E,'MOST',50);w=E.go(E.draft(d,'fog',7),30);before=copy.deepcopy(w.e['w']);E.keep(d,w);e=E.Store(d).load()['entries']['fog#7'];assert len(e['steps'])==50 and e['base']['n']==380 and e['w']==json.loads(json.dumps(before)) and E.audit(d)==[] and E.draft(d,'fog',7).t==430
def test_the_command_refuses(child):
    for a in (('--steps',0),('--steps',5000),('--adviser','mari'),('--adviser','mari=101'),('--adviser','=5')):assert not cli(child,'g4-explore',*a).get('ok')
    for k in (('fog',None,'p'),('fog',None,None),('janken',1,'p'),('nowhere',1,None),('janken',None,'x'*41)):
        with pytest.raises(ValueError):E.place(*k)
def test_a_finding_that_was_none_is_looked_at_again():
    ev=[{'seq':1,'kind':'discovery','valence':.4,'theme':'g4:explored/fog','relation':'','about':['x:fog#7:1']},{'seq':2,'kind':'learning','valence':.3,'theme':'g4:explored/fog','relation':'a','about':['x:fog#7:2']}];at=lambda *o:{'fog#7':{'w':{'found':[{'n':i+1,**({'over':x} if x else {})} for i,x in enumerate(o)]}}}
    n=lambda p:[e['seq'] for e in LA.not_so(ev,{},{},p)[0]];assert n(at(None,None))==[]==n(at('changed','changed'))==n({}) and n(at('wrong','changed'))==[1] and n(at(None,'wrong'))==[2]
def test_it_is_told_apart_from_lessons(child):
    x=cli(child,'g4-self');assert x['life_story']['found_out']['by_itself']+x['life_story']['found_out']['told_and_so']>=3 and not x['life_story']['own_readings'] and 'exploring' not in x['self_knowledge'] and any('small worlds' in l for l in x['life_story']['told'])
    assert not {'fog','exploring'}&set(json.dumps(choose.for_individual(child)).replace('"',' ').split())

# ------------------------------------------------------------------ with a person
def test_janken_is_fair():
    said=[];hands=iter('1231231201');w=walk('janken',1);name,e=E.place('janken',with_='p');w=E.Walk(name,e,BORN(),H.AT_FIRST);won,drawn,lost,_,log=G.janken(w,lambda p:next(hands),said.append,10);assert won+drawn+lost==8==len(log)==len(w.e['steps'])      # 0: they stop
    for m,word,h,_ in log:assert m==G.mark(h,word) and any(l.endswith('しるし '+m) for l in said) and any(f'わたしは{G.HANDS[h]}（合言葉 {word}）' in l for l in said)
    order=[l for l in said if 'しるし ' in l and '回目' in l or '合言葉 ' in l and 'わたしは' in l and '回目' not in l][1:];assert all(('回目' in a)!=('回目' in b) for a,b in zip(order,order[1:]))      # the mark first, the word after
    assert E._again(w.e)==(w.w,[]) or E._again(w.e)[0]==json.loads(json.dumps(w.w))
def test_what_it_may_not_see():
    ways=[]
    for off in (0,3):
        keep=G.the_map;G.the_map=lambda w,c:(keep(w,c)+off)%6
        try:w=walk('fog',11);G.fog(w,lambda p:'',lambda l:None,'p','pさん',25);ways.append([s['way'] for s in w.e['steps']])
        finally:G.the_map=keep
    assert ways[0]==ways[1] and len(ways[0])==25
@pytest.fixture(scope='module')
def played(tmp_path_factory):
    d=tmp_path_factory.mktemp('r42p')/'d';assert cli(d,'init')['ok'];said=[];menu=iter(['6','1','6','2','6','9','3','0']);n=[0]
    def hear(p):
        if '地図' in p:return re.search(r'いい道は (\d)］',p)[1]
        if 'グー' in p:n[0]+=1;return '1'
        return next(menu)
    P.session(d,hear,said.append,d.parent/'rec','r42');return d,said
def test_at_the_teachers_screen(played):
    d,said=played;st=E.status(d)['places'];assert '6 いっしょに遊ぶ' in P.MENU and st['janken@先生']['steps']==10 and any(k.startswith('fog#') and x['steps']==15 and x['asked'] for k,x in st.items()) and E.audit(d)==[] and W.audit(d)['ok']
    assert any('あなたは、' in l and 'グーを出すことが多いです' in l for l in said) and any('先生のじゃんけん：' in l and 'グーが多い' in l for l in said) and any(l.startswith('試して見つけたこと：') for l in said) and any('1 から 3 の番号' in l for l in said) and not any('（ValueError）' in l for l in said)
    rec=json.loads((d.parent/'rec'/P.FILE).read_text(encoding='utf-8').partition(P.DATA_BELOW+'\n')[2])['sessions'][0];assert [s['game'] for s in rec['steps'] if s['kind']=='play']==['janken','fog'] and not re.search(r'(?<![A-Za-z])[a-z_]{4,}(?![A-Za-z0-9])',''.join(l for l in said if 'しるし' not in l and '合言葉' not in l and '記録はここ' not in l))
def test_it_says_why_without_inner_names():
    b=lambda k,w,m=.02,n=3:{'kind':k,'with':w,'times':n,'made':m};q=lambda now,*bs:{'now':now,'at_birth':.5,'because':list(bs)}
    l=LA.why_words({'wariness':q(.53,b('parent_error','play:先生'),b('parent_error','まり')),'novelty':q(.54,b('found','play:先生'),b('found','')),'autonomy':q(.504,b('found',''))},Q.called)
    assert l==['うたがい深さ：0.53（生まれたとき 0.50）。遊びのとき、先生がまちがえたこと（3回）、まりさんがまちがえたこと（3回）のため','新しいことへの向き：0.54（生まれたとき 0.50）。先生に聞いて、たしかめられたこと（3回）、試して見つけたこと（3回）のため']
    assert LA.why_words({'autonomy':q(.47,b('self_error','self:exploring',-.03))},Q.called)==['自分でやる気持ち：0.47（生まれたとき 0.50）。自分でまちがえたこと（3回）のため']
@posix
def test_one_who_lies_at_the_screen(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];said=[];menu=iter(['6','2','6','2','6','2','3','0'])
    P.session(d,lambda p:str(int(re.search(r'いい道は (\d)］',p)[1])%6+1) if '地図' in p else next(menu),said.append,tmp_path/'rec','r42')
    assert any('が言った道は、ちがっていたようです' in l for l in said) and any('いっしょに遊ぶときの、先生のことば：信頼 0.' in l for l in said) and W.trust_record(W.load_soul(d),'play:先生')<.5==W.trust_record(W.load_soul(d),'先生') and cli(d,'whole-audit')['ok']
    assert not re.search(r'[a-z_]{4,}|play:|self:',''.join(l for l in said if '記録はここ' not in l))
def test_it_knows_them_the_next_time(played):
    d,_=played;w=E.draft(d,'janken',with_='先生');w.begin();first=w.choose();assert first==2 and G.which_way(d)==int(next(k for k in E.Store(d).load()['entries'] if k.startswith('fog#'))[4:])+(len(E.status(d)['places'][next(k for k in E.Store(d).load()['entries'] if k.startswith('fog#'))]['knows_now'])==3)

# ------------------------------------------------------------------ what was reported
def test_the_reported_faults():
    said=lambda t:api.solve(t,llm='off',data=None)
    for t,x in Z.GACHA:assert str(said(t)['answer'])==x,t
    for t in Z.UNSAID:assert said(t)['answer'] is None and said(t).get('reason')=='UNSPECIFIED_AMOUNT',t
    for t in Z.JUICE:assert SE.odd(t,'99999') and not SE.odd(t,'300') and not SE.odd(t,'3000')
    assert SE._things(Z.JUICE[0])==['mL','日','mL','日'] and SE._further('x 3 boxes and 4 pens',[3,4])==[3,4] and not SE.odd('たて80cm、よこ90cmの長方形の面積は何cm²ですか。','7200')
def test_no_quote_inside_an_f_string_that_older_python_cannot_read():
    if not hasattr(tokenize,'FSTRING_START'):return                                     # an older Python has read it all already
    bad=[]
    for p in [*(ROOT/'src').rglob('*.py'),*(ROOT/'tools').glob('*.py'),ROOT/'run_tukuyo.py']:
        open_=[]
        for t in tokenize.generate_tokens(io.StringIO(p.read_text(encoding='utf-8')).readline):
            if t.type in (tokenize.STRING,tokenize.FSTRING_START) and open_:
                q=re.search('[\'"]+$',t.string)[0] if t.type==tokenize.FSTRING_START else t.string[-1]
                if len(open_[-1])==1 and q[-1]==open_[-1]:bad.append((p.name,t.start[0]))
            if t.type==tokenize.FSTRING_START:open_.append(re.search('[\'"]+$',t.string)[0])
            elif t.type==tokenize.FSTRING_END:open_.pop()
    assert not bad
def test_the_measuring_tool():
    assert all('part_'+k in dir(Z) for k in ('souls','ability','soul','janken','lessons','sense','reported','life','broken','cuts','screen')) and (Z.SEED,Z.N,Z.STEPS,Z.CHILDREN,Z.FOGS,Z.LESSONS)==('r42 judge 2',60,1000,40,3,16) and len(Z.KINDS)==8 and Z.sprout('fog',1) is None
