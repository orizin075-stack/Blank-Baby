"""r47: it can be wrong and finds out; its heart has a part in what it does, as its own days taught it (evidence_gen4/MAY_BE_WRONG_R47_2026-12-28.md)"""
import copy,json,os,random,re,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import causes as C,dear as D,minding as M,playing as G,promises as P,rivals as X,telling as T,village as V
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_v978.heart_loop import AT_FIRST
import bonds_study as Z,dear_study as Q
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,BORN
from test_v1022_9_32_r46_luck import days

is_=lambda c:{k:v['is'] for k,v in c.items()}
# ------------------------------------------------------------------ what makes the difference
def test_it_finds_what_makes_the_difference_and_calls_the_rest_luck():
    c=C.compare(days(200,['歌'],['池']));assert c['歌']['is']=='because' and abs(c['歌']['by']-.2)<.05 and c['池']['is']=='worse' and all(v=='luck' for k,v in is_(c).items() if k not in ('歌','池')) and not any('since' in x for x in c.values())
    assert set(is_(C.compare(days(200))).values())=={'luck'} and set(is_(C.compare(days(12))).values())=={'unknown'} and C.compare([])=={} and C.compare(days(90,['歌']))==C.compare(days(90,['歌']))
def test_two_that_were_always_together_are_not_told_apart():
    def ds(apart):
        r=random.Random(5);out=[]
        for _ in range(80):t=r.random()<.4;u=t if r.random()>=apart else not t;out.append((['ひとり','池' if t else r.choice(('丘','広場')),'猫' if u else r.choice(('歌','石')),r.choice(V.SKIES)],.2*t+r.gauss(0,.03)))
        return out
    c=C.compare(ds(0));assert c['池']['is']==c['猫']['is']=='either' and c['池']['or']==['猫'] and c['猫']['or']==['池'];c=C.compare(ds(.2));assert c['池']['is']=='because' and c['猫']['is']=='luck'
    k=C.Knows([('v',h,v) for h,v in ds(0)]).at('v');assert k.worth(['池'])==pytest.approx(k.worth(['猫']),abs=.02) and k.worth(['池','猫'])==pytest.approx(.2,abs=.04)
@pytest.mark.parametrize('then,now',[(-.2,'worse'),(0,'luck')])
def test_what_it_does_can_change(then,now):
    a=days(120,['歌']);b=[(h,v+(then-.2)*('歌' in h)) for h,v in days(120,['歌'],seed=2)];c=C.compare(a+b);x=c['歌'];assert x['is']==now and abs(x['since']-120)<=20 and abs(x['was']-.2)<.05 and all(v['is']=='luck' for k,v in c.items() if k!='歌') and 'since' not in C.compare(a)['歌']
def test_a_life_that_is_otherwise_is_not_put_on_one_thing():
    a=days(100,['歌']);b=[(h,v-.4) for h,v in days(100,['歌'],seed=2)];c=C.compare(a+b);assert c['歌']['is']=='because' and all(v['is'] in ('luck','unknown') for k,v in c.items() if k!='歌')
def test_in_another_village_it_looks_again():
    k=C.Knows([('a',h,v) for h,v in days(200,['歌'])]).at('b');assert k.of('歌')[0]=='because' and k.of('橋')[0]=='unknown'
    for h,v in days(200,['花'],seed=2):k.lived(h,v)
    assert k.of('歌')[0]=='luck' and k.of('花')[0]=='because'
def test_a_village_can_turn():
    ms=[V.matters_on(s) for s in range(600)];t=[m for m in ms if len(m)>1];assert 90<len(t)<220 and all(m[0]==(0,V.matters(s)) for s,m in enumerate(ms)) and all(90<=m[1][0]<170 and m[1][1]!=m[0][1] for m in t)
    s=next(s for s,m in enumerate(ms) if len(m)>1);d=ms[s][1][0];assert V.matters_at(s,d-1)==ms[s][0][1] and V.matters_at(s,d)==ms[s][1][1]
def test_every_clause_is_so_and_changed_ones_are_seen():
    n=k=0
    for q in range(8):
        sd=Z.seeds(400,'a test')[q];x=Z.life(sd,200);ev=Z.journal_(x);vs=Z.record([x]);s=T.story(ev,'me',vs);ls=T._say(s,ev,{},{},vs);h=Z.hearts(ev);c=Z.check(ls,Z.Told([x]),s['looked'],soul=h);assert all(ok for _,ok in c),[z for z,ok in c if not ok];n+=len(c)
        for a,b in (('たまたま、そこにあっただけだと思います','それのおかげだと思います'),('、いい日になります','、よくない日になります'),('いつもより大事にします','いつもよりあとまわしにします')):
            w=[l.replace(a,b) for l in ls]
            if w!=ls:k+=1;assert not all(ok for _,ok in Z.check(w,Z.Told([x]),s['looked'],soul=h)),a
    assert n>40 and k>5
# ------------------------------------------------------------------ its heart
def test_soul_law_12():
    s=BORN();w={'word':1.};up=W._in_mood(copy.deepcopy(s),.5,.3,{'threat/word':.5});down=W._in_mood(copy.deepcopy(s),-.5,.3,{'threat/word':.5});assert up['stirs']['threat/word']==-down['stirs']['threat/word']>0 and {k:v for k,v in up.items() if k!='stirs'}==s
    for _ in range(200):up=W._in_mood(up,1,1,{'threat/word':1.})
    assert up['stirs']['threat/word']<=W.STIR_MOST
    for bad in ({},{'threat':1.},{'fear/word':1.},{'threat/word':2.},{'threat/word':'1'}):
        with pytest.raises(ValueError):W._in_mood(copy.deepcopy(s),.5,.3,bad)
def test_a_newborns_heart_does_nothing_and_a_mood_it_is_used_to_neither():
    c=M.cares(BORN(),10,['a','b']);hot={'valence':-1.,'arousal':1.,'threat':1.,'trust':0.};u=dict(AT_FIRST);assert M.stirred(c,BORN(),hot,u)==c
    s={**BORN(),'stirs':{'threat/word':1.}};a=M.stirred(c,s,hot,u);assert a['word']>c['word'] and all(a[k]==c[k] for k in c if k!='word') and M.stirred(c,s,hot,hot)=={k:round(v,9) for k,v in c.items()}
    s={**BORN(),'stirs':{'threat/people':-1.}};a=M.stirred(c,s,hot,u);assert a['p0']<c['p0'] and a['p1']<c['p1'] and a['word']==round(c['word'],9)
def test_it_does_otherwise_in_another_mood_and_says_so():
    f=lambda:Days({0:{**ask(1,2,1)},1:{'trouble':{'who':0,'size':2}}});x=stay(folk=f(),knows=C.Knows());x.live();y=copy.deepcopy(x)
    for q in (x,y):q.soul['stirs']={'threat/word':2.,'threat/people':0.}
    x.heart['threat']=1.;x.w['mood']['threat']=0.;y.heart['threat']=0.;y.w['mood']['threat']=1.;a,b=x.live(),y.live();assert {a['did'],b['did']}=={'keep','help'} and a['did']=='keep' and ('calm' in a)!=('calm' in b)
    r=a if 'calm' in a else b;assert '気持ちがおだやかだったら' in ''.join(G._done(x,r))
def test_nothing_in_store_comes_to_its_heart():
    a,b=dict(AT_FIRST),dict(AT_FIRST);s=BORN();x=H.step(a,H.took('in_need',-.6,.3,'',s));y=H.step(b,H.took('hungry',-.6,.3,'',s));assert x['threat']>y['threat']
def test_what_it_is_comes_of_all_of_it():
    """the danger of the letter: the dearest one in trouble, next to nothing in store, a great chance, a promise to another"""
    r=[z for z in (Z.danger(Z.life(sd,120)) for sd in Z.seeds(400,'a test')[:14]) if z];assert len(r)>=5 and sum(z['does']=='helps' for z in r)>=2 and not any(z['without_all']=='help' for z in r)
def test_a_life_of_r46_is_as_it_was():
    x=P.go(stay(7,knows=D.Knows()),80);assert not any('calm' in r for r in x.steps) and 'stirs' not in x.soul and 'mood' not in x.w and all(len(q)==7 for q in x.lived)
# ------------------------------------------------------------------ a reader of somebody else
def test_readers_that_are_right_only_for_what_they_were_shown(tmp_path):
    a=type('A',(),{'work':tmp_path/'w','trust':Path(os.environ['TUKUYO_TEST_RUNTIME_ANCHOR'])});a.work.mkdir();r=Z.part_readers(a);assert r['ok'],r['rows']
# ------------------------------------------------------------------ kept
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r47')/'d';assert cli(d,'init')['ok']
    for s in (23,24):assert cli(d,'g4-village','--seed',s,'--days',120)['ok']
    assert cli(d,'g4-story','--tell','先生')['ok'];return d
def test_kept_and_held_again(child):
    es=P.Store(child).load()['entries'];z=es['village#24']['stays'][0];assert z['knows']==2 and z['heart']!=AT_FIRST and es['village#23']['stays'][0]['heart']==AT_FIRST and P.audit(child)==[] and T.audit(child)==[]
    for c in ('whole-audit','heart-audit','g4-promises','g4-story'):assert cli(child,c)['ok'],c
    ls,_=G.told_of(child);assert not re.search('×|None',''.join(ls))
def _broken(child,tmp_path,St,f):d=tmp_path/'t';shutil.copytree(child,d);st=St.Store(d);o=st.load();f(o['entries']);st.save(o);return St.audit(d)
@pytest.mark.parametrize('f',[lambda t:t['looked'].pop('v'),lambda t:t.pop('looked'),lambda t:t.pop('moods'),lambda t:t['looked']['sure'].pop()])
def test_a_changed_telling_is_seen(child,tmp_path,f):assert _broken(child,tmp_path,T,lambda e:f(e['mine']['tellings'][-1]))
@pytest.mark.parametrize('f',[lambda z:z['heart'].update(threat=.9),lambda z:z.pop('heart'),lambda z:z.update(knows=True),lambda z:z['days'][5].update(calm=['rest'])])
def test_a_changed_stay_is_seen(child,tmp_path,f):assert _broken(child,tmp_path,P,lambda e:f(e['village#24']['stays'][-1]))
# ------------------------------------------------------------------ found by the first judgement (section 5.6)
def _life(what,n,k):
    was=Z.SEED;Z.SEED='r47 judge'                                 # the seeds of the first judgement
    try:return Z.life(Z.seeds(n,what)[k],200)
    finally:Z.SEED=was
def test_of_what_there_is_one_every_day_it_takes_what_says_less():
    r=random.Random(3);ds=[]
    for _ in range(160):p=r.choice(V.PLACES[:4]);ds.append((['ひとり',p,r.choice(V.THINGS[:4]),r.choice(V.SKIES)],-.2*(p==V.PLACES[0])+r.gauss(0,.04)))
    c=C.compare(ds);assert c[V.PLACES[0]]['is']=='worse' and all(c[p]['is']=='luck' for p in V.PLACES[1:4])
    x=_life('said',400,180);m=V.matters_at(x.folk.seed,199);assert m=={'池':-.2,'丘':-.2};assert {k:v['is'] for k,v in C.compare(x.knows.days).items() if v['is'] in ('because','worse')}=={k:'worse' if v<0 else 'because' for k,v in m.items()}      # it had said that all the places but the pond were good
def test_what_a_calm_one_would_have_done_is_said_only_if_it_can_know():
    f=lambda:Days({0:{**ask(1,2,1)},1:{'trouble':{'who':0,'size':2}}},moves=True);x=stay(folk=f(),knows=C.Knows());x.live();x.soul['stirs']={'threat/people':2.};x.heart['threat']=1.;x.w['mood']['threat']=0.;y=copy.deepcopy(x);y.soul.pop('stirs');r,q=x.live(),y.live()
    assert r['did']=='help' and ('calm' in r)==('asked_to_move' not in q) and (not 'calm' in r or r['calm'][0]==q['did'])
def test_it_is_not_sure_any_more_before_it_is_sure_that_it_changed():
    a=days(150,['歌']);b=[(h,v-.1*('歌' in h)) for h,v in days(60,['歌'],seed=2)];seen=[(lambda x:'changed' if 'since' in x else 'shaky' if 'shaky' in x else x['is'])(C.compare(a+b[:n])['歌']) for n in range(15,40)]
    assert seen[0]=='because' and seen[-1]=='changed' and seen.index('shaky')<seen.index('changed')
    k=C.Knows([('v',h,v) for h,v in a+b[:15+seen.index('shaky')]]).at('v');k.here=C.compare(k.days);assert k.about('歌').get('shaky') and k.worth(['歌'])==0 and '変わってきたかもしれません' in D._held('歌',{**k.about('歌'),'here':True})
