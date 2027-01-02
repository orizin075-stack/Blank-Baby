"""r46: luck or cause, in what is dear to it and in what it learns; every part of what it says is so (evidence_gen4/LUCK_OR_CAUSE_R46_2026-12-27.md)"""
import copy,json,random,re,shutil,sys
from fractions import Fraction as F
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import dear as D,making,minding as M,playing as G,promises as P,rivals as X,taught as TT,telling as T,village as V,wish
from tukuyo_v978 import heart_loop as H
import dear_study as Q,luck_study as Z
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,BORN

def days(n,good=(),bad=(),seed=1,by=.2):
    """days in which what lies about is dealt by chance, some of it better or worse; helping is better by itself"""
    r=random.Random(seed);out=[]
    for _ in range(n):h=[r.choice(('手伝い','ひとり')),r.choice(V.PLACES[:4]),r.choice(V.THINGS[:5]),r.choice(V.SKIES)];out.append((h,.3*(h[0]=='手伝い')+r.gauss(0,.05)+by*sum(k in h for k in good)-by*sum(k in h for k in bad)))
    return out
lived=lambda sd,n=200,**k:Z.life(sd,n,**k)
# ------------------------------------------------------------------ luck, or because of it
def test_it_finds_what_makes_the_difference_and_calls_the_rest_luck():
    c=D.compare(days(200,['歌'],['池']));assert c['歌'][0]=='because' and abs(c['歌'][1]-.2)<.05 and c['池'][0]=='worse' and all(v[0]=='luck' for k,v in c.items() if k not in ('歌','池')) and c['歌'][2]+c['歌'][3]==200
    assert all(v[0]=='luck' for v in D.compare(days(200)).values()) and all(v[0]=='unknown' for v in D.compare(days(12)).values()) and D.compare([])=={}
def test_it_compares_only_days_on_which_it_did_the_same():
    ds=[(['手伝い','池','猫','雨'],.5)]*30+[(['ひとり','丘','歌','霧'],0.)]*30;assert all(v[0]!='because' for v in D.compare(ds).values())      # the cat was always there when it helped: nothing to compare
    ds=[(['手伝い','池',k,'雨'],.5) for k in ('猫','歌')*20]+[(['ひとり','池','歌','雨'],0.)]*40;assert D.compare(ds)['猫'][0]=='luck'            # most of the days with the cat were good ones, for the helping
def test_a_difference_too_small_is_not_worth_a_word():
    ds=[(['ひとり','池',k,'雨'],.03*(k=='猫')) for k in ('猫','歌')*60];assert D.compare(ds)['猫'][0]=='luck'
def test_what_it_takes_too_much_of_one_is_not_given_to_the_next():
    Z.SEED='r46 judge'
    try:
        # Run the original assertion below on the original trajectory.
        sd=Z.seeds(400,'said')[56]
        x=lived(sd,modern=False)
        newer=D.compare(lived(sd,policy=47).knows.days)  # retain the exact r47 trajectory as well as r46
        assert {k:v[0] for k,v in newer.items() if v[0]!='luck'}=={'石':'because','笛':'worse','灯り':'unknown'}
        assert abs(newer['石'][1]-.2)<.03 and abs(newer['笛'][1]+.25)<.05
    finally:Z.SEED='r46 judge 2'
    c=D.compare(x.knows.days);assert {k:v[0] for k,v in c.items() if v[0]!='luck'}=={'石':'because','笛':'worse'} and abs(c['石'][1]-.2)<.03 and abs(c['笛'][1]+.25)<.05
def test_in_another_village_it_looks_again():
    b=[('a',h,v) for h,v in days(200,['歌'])];k=D.Knows(b).at('b');assert k.of('歌')[0]=='because' and k.of('橋')[0]=='unknown'
    for h,v in days(200,['花'],seed=2):k.lived(h,v)
    assert k.of('歌')[0]=='luck' and k.of('花')[0]=='because' and D.Knows(b).at('a').of('歌')[0]=='because'
def test_what_matters_in_a_village():
    ms=[V.matters(s) for s in range(400)];assert {len(m) for m in ms}=={0,1,2} and all(.1<=abs(v)<=.25 and k in sum(V.lies_about(s),()) for s,m in enumerate(ms) for k,v in m.items()) and 60<sum(not m for m in ms)<140
def test_it_feels_what_is_there_and_the_four_values_do_not():
    sd=next(s for s in range(99) if len(V.matters(s))==2);n,e=P.place(sd);x=P.go(P.Stay(n,e,BORN(),H.AT_FIRST,knows=D.Knows()),120);m=[q for q in x.lived if q[0]=='met'];assert any('there' in r for r in x.steps)
    for r,q in zip(x.steps,m):assert q[1]==pytest.approx(max(-1,min(1,r['felt']+r.get('there',0))),abs=1e-6) and r.get('there',0)==round(sum(v for k,v in V.matters(sd).items() if k in r['at'][1:4]),6)
def test_luck_does_not_count_against_a_promise():
    f=Days({0:ask(1,1,1)});a=[*V.around(5,1,'rest',0)]
    def one(verdict):
        s=stay(folk=f,knows=D.Knows());s.folk.there=lambda at:0.;s.live();s.soul['dear']={'usual':0.,'met':9,'near':{},'sum':{k:60. for k in a},'days':{k:10. for k in a}};s.knows.here={k:[verdict,.0,20,20] for k in a};return s.live()
    r=one('luck');assert r['did']=='keep' and 'liked' not in r['why'] and one('unknown')['did']=='rest'
def test_without_it_a_life_is_as_with_r45():
    x=P.go(stay(7),80);assert not any('there' in r for r in x.steps) and x.knows is None
# ------------------------------------------------------------------ every part of what it says
def told(sd,n=200):x=lived(sd,n,modern=False);ev=Q.journal(x);vs={x.name:{'seed':0,'stays':[{'from':0,'lived':len(x.lived),'days':x.steps}],'w':x.w}};s=T.story(ev,'MODEL',vs,modern=False);return x,ev,vs,s,T._say(s,ev,{},{},vs)
def test_every_clause_is_so_and_changed_ones_are_seen():
    n=k=0
    for sd in range(100,112):
        x,ev,vs,s,ls=told(sd);c=Z.check(ls,Z.Told([x]));assert all(ok for _,ok in c),[z for z,ok in c if not ok];n+=len(c)
        for a,b in ((r'そのうち(\d+)日が',lambda m:f'そのうち{int(m[1])+1}日が'),('たまたま、そこにあっただけだと思います','それのおかげだと思います'),('、いい日になります','、よくない日になります'),('いつもよりいい日でした','いつもより、いい日が多かったです')):
            w=[re.sub(a,b,l) for l in ls]
            if Z.clauses(w)!=Z.clauses(ls):k+=1;assert not all(ok for _,ok in Z.check(w,Z.Told([x]))),a
    assert n>60 and k>8
def test_few_good_days_are_said_to_be_few():
    m=lambda v,here,other,seq:{'seq':seq,'law':11,'valence':v,'met':{'here':here,'else':[other]}};ev=[m(0.,['ひとり','池'],['ひとり','丘'],1)]
    for n in range(8):ev+=[m(-.4,['仲直り','猫'],['ひとり','丘'],3*n+2),m(.6,['ひとり','池'],['ひとり','丘'],3*n+3),m(.6,['ひとり','池'],['ひとり','丘'],3*n+4)]
    there,good,after,aside=D.facts(ev,'猫');assert (there,good)==(8,0) and after
    l=D.say([['猫',.1,8,[]]],lambda n:'',seen={'days':{'猫':[8,0,True,False]},'found':{'猫':['unknown',0,8,17,True]},'sure':[]});assert 'いつもよりいい日は、ありませんでした。でも、そのあとの日々が、よかったです。' in l[1] and '多かった' not in ''.join(l)
# ------------------------------------------------------------------ the problem that would prove it wrong
rows=lambda *z:[([F(a),F(b)],F(c)) for a,b,c in z]
THREE=rows((6,3,9),(14,7,21),(22,11,33))
def test_the_other_rules_that_fit():
    assert {n for n,_ in X.rivals(THREE)}=={'a + b','2a - 1b','3b','3a - 3b'} and [n for n,_ in X.rivals(THREE+rows((12,5,17)))]==['a + b'] and X.rivals(rows((6,3,1000)))==[] and X.rivals([])==[]
def test_the_problem_it_makes_tells_them_apart():
    q='A box has 6 red pens and 3 blue pens. How many pens are there?';t=X.telling(q,THREE);v=X.amounts(t);assert len({f(v) for _,f in X.rivals(THREE)})==4 and re.sub(r'\d+','#',t)==re.sub(r'\d+','#',q) and X.telling(q,THREE+rows((12,5,17))) is None and X.telling(q,THREE)==t
JA=Z.JA
NEW=lambda a,b:f'ひみつの箱へ姉が貝を{a}こ、弟が貝を{b}こしまいました。箱の貝は何こになったでしょう。'
LESSON=[{'text':NEW(a,b),'answer':str(a+b)} for a,b in ((6,3),(14,7),(22,11))]
def test_a_lopsided_lesson_is_held_back_until_it_is_told_more(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'] and TT.why_not(LESSON)=='ANOTHER_RULE_FITS';r=TT.learn(d,LESSON);assert r['decision']=='skipped' and r['reason']=='ANOTHER_RULE_FITS';t=r['would_tell'];a,b=map(int,X.amounts(t))
    r=TT.learn(d,[*LESSON,{'text':t,'answer':str(a+b)}]);assert r['decision']=='adopted' and cli(d,'g4-solve','--llm','off','--',NEW(45,38))['answer']=='83'
    assert TT.why_not([*LESSON,{'text':t,'answer':str(2*a-b)}])=='NO_EXPRESSION_GIVES_THE_ANSWERS'                       # were it the other rule, it would not learn a wrong one
def test_one_that_must_stay_is_not_changed():
    ex=[{'text':Z.TIMES(3,b),'answer':str(3*b)} for b in (4,9,12)];assert TT.why_not(ex) in ('ANOTHER_RULE_FITS',None,'AMBIGUOUS_MEANING')
    ex=[{'text':Z.TIMES(2*b,b),'answer':str(2*b*b)} for b in (4,9,12)];t=TT._would_tell(ex);assert t is None or t.startswith('1つの箱に')
def test_ordinary_lessons_go_on():
    import making_study as K
    for w,by,ns in K.WORDINGS[:12]:ex=[{'text':K.fmt(w,x),'answer':str(by(*x))} for x in list(ns)[:4]];assert TT.proved(ex,TT.induce(ex))
def test_it_asks_the_person_who_writes_the_examples():
    said=[];it=iter([f'{JA(14,7)} = 21',f'{JA(22,11)} = 33',''])
    def hear(p):
        if 'この答え' in p:return str(sum(int(x) for x in X.amounts(said[-1])))
        return next(it)
    ex,why=wish._examples(hear,said.append,JA(6,3),'9');assert why is None and len(ex)==3 and any('わたしの考えがまちがっていたら、答えが変わる問題' in l for l in said)
def test_a_reader_somebody_proposes(tmp_path):
    a=type('A',(),{'work':tmp_path/'w','trust':Path(__import__('os').environ['TUKUYO_TEST_RUNTIME_ANCHOR'])});a.work.mkdir();r=Z.part_proposed(a);assert r['ok'],r['rows']
# ------------------------------------------------------------------ kept
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r46')/'d';assert cli(d,'init')['ok'];assert cli(d,'g4-village','--seed',23,'--days',150)['ok'];assert cli(d,'g4-story','--tell','先生')['ok'];return d
def test_kept_and_held_again(child):
    z=P.Store(child).load()['entries']['village#23']['stays'][0];assert z['policy']==P.NOW and P.audit(child)==[] and T.audit(child)==[]
    for c in ('whole-audit','heart-audit','g4-promises','g4-story'):assert cli(child,c)['ok'],c
    ls,_=G.told_of(child);assert not re.search('×|None',''.join(ls))
@pytest.mark.parametrize('f',[lambda t:t.pop('looked'),lambda t:t['looked']['sure'].append(['village#23','池','because',.2,30,30]),lambda t:t['looked'].update(days={k:[9,9,True,True] for k in t['looked']['days']} or {'x':[1,1,True,True]})])
def test_what_is_changed_is_seen(child,tmp_path,f):d=tmp_path/'t';shutil.copytree(child,d);st=T.Store(d);o=st.load();f(o['entries']['mine']['tellings'][-1]);st.save(o);assert T.audit(d)
def test_nothing_that_matters_can_be_taken_out_of_a_day(child,tmp_path):
    d=tmp_path/'t';shutil.copytree(child,d);st=P.Store(d);o=st.load();r=next(r for r in o['entries']['village#23']['stays'][0]['days'] if 'there' in r);r.pop('there');st.save(o);assert P.audit(d)
