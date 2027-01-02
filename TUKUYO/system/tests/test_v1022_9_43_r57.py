"""r57: only what it regrets, looked back on as it is now, moves what it holds dear (evidence_gen4/REGRET_R57_2027-01-02.md)"""
import copy,json,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import causes as C,minding as M,promises as P,playing as G,telling as T,village as V
import joined_study as J
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,BORN

def one(days,policy=57,**how):return stay(folk=Days(days,**how),knows=C.Knows((),policy))
chose=lambda x:[q for q in x.lived if q[0]=='chose' and q[3].endswith('/chose')]
def test_what_it_stands_by_neither_good_days_nor_hard_ones_change():
    for sd in J.seeds(6,'a test of r57'):
        n,e=P.place(sd);x=P.Stay(n,e,BORN(),J.H.AT_FIRST,knows=C.Knows());seen=[0,0]
        for _ in range(120):
            m=len(x.lived);x.live()
            for q in x.lived[m:]:
                if q in chose(x):
                    big=any(abs(z)>0 for z in q[5].values());seen[big]+=1
                    if q[1]>0 or 'looks_back' not in x.steps[-1]:assert not big
        assert seen[0]
def test_a_day_without_regret_does_not_pull_it_back_to_how_it_was_born():
    from tukuyo_v977.whole_state import _chose
    s=BORN();s['core_values'].update(relationship=.8,integrity=.5);n=s['update_seq'];a=_chose(copy.deepcopy(s),.9,.3,{'people':0.0,'word':-0.0});assert a['core_values']==s['core_values'] and a['update_seq']==n+1
    b=_chose(copy.deepcopy(s),.9,.3,{'people':.001});assert b['core_values']['integrity']>.5                      # before r57 every such day had something in it, and settled them
def test_what_it_says_for_sure_holds_with_and_without_what_it_thinks_of_its_whole_life():
    was=J.SEED;J.SEED='r57 judge'
    try:x=J.life(J.seeds(400,'said')[318],200)                     # the child of the first judgement (section 5.6)
    finally:J.SEED=was
    assert C.compare(x.knows.days)['灯り']['is']=='unknown'
def test_it_regrets_a_promise_whose_breaking_still_hurts():
    x=one({0:ask(1,2,1),1:{'chance':3}},hard=2.0,moves=False);x.live();x.soul['core_values']['survival']=.87;r=x.live();assert r['did']=='chance' and r.get('broke') and x.w['people'][1]['against']>1
    a=x._looks_back(None,{},{},0.0);assert a.get('word',0)<0 and a.get('people',0)<0 and a.get('self',0)>0      # it gave them up for itself: that it regrets
    x.w['people'][1]['against']=0.0;assert x._looks_back(None,{},{},0.0)=={}                             # made good again: nothing left to regret
def test_it_regrets_not_having_looked_after_itself():
    x=one({0:{'trouble':{'who':0,'size':2},'chance':3}});x.soul['core_values']['relationship']=.62;x.w['stores']=1.0;r=x.live();assert r['did']=='help' and x.w['chosen'][0][4][0]>x.w['stores']
    for _ in range(8):
        x.live()
        if 'looks_back' in x.steps[-1]:break
    spared=x.w['chosen'][0][4][1];assert spared>1 and 'looks_back' in x.steps[-1];x.opening=x.w['stores']+x.daily_cost;a=x._looks_back(None,{},{},0.0);assert a['people']>0>a['self']      # of what it regrets: it gave itself up for them
    y=one({0:{'trouble':{'who':0,'size':2},'chance':3}});y.soul['core_values']['relationship']=.62;y.w['stores']=30.0
    for _ in range(9):y.live()
    assert y.steps[0]['did']=='help' and not any('looks_back' in q for q in y.steps)                    # with plenty there is nothing to regret
def test_it_would_choose_otherwise_now():
    x=one({0:{'trouble':{'who':0,'size':1},'chance':2}});x.live();did=x.steps[0]['did'];assert x._looks_back(None,{},{},0.0)=={}
    x.soul['core_values'].update({'survival':.05,'relationship':.95} if did=='chance' else {'survival':.97,'relationship':.05});assert x._looks_back(None,{},{},0.0)
def test_a_life_of_r56_is_as_it_was():
    x=P.go(one({},56),60);assert 'chosen' not in x.w and not any('looks_back' in r for r in x.steps);n,e=P.place(J.seeds(1,'r56 once more')[0]);y=P.go(P.Stay(n,e,BORN(),J.H.AT_FIRST,knows=C.Knows((),56)),80);assert 'chosen' not in y.w and any(q[1]>0 and any(abs(z)>.05 for z in q[5].values()) for q in chose(y))
def test_when_the_same_hard_day_comes_back_not_all_give_up_and_not_all_go_on():
    rows=[]
    for sd in J.seeds(14,'again and again'):
        n,e=P.place(sd);x=P.go(P.Stay(n,e,BORN(),J.H.AT_FIRST,knows=C.Knows()),120);k=0;late=[]
        for k in range(6):
            at=x.soul['attachments'];here=[q for q in range(4) if x._here(q) and V.person(sd,q)['leaves']!=x.w['day']]
            if len(here)<2:break
            b=max(here,key=lambda q:at.get(x.rel[q],0));x.w['stores']=1.0;x.w['due']=[{'who':next(q for q in here if q!=b),'size':2,'due':x.w['day']}];d={'trouble':{'who':b,'size':3},'chance':3};day=x.w['day'];x.folk=type('One',(P.Folk,),{'brings':lambda s,t,w:d if t==day else V.day(s.seed,t)})(sd);x.live();late.append(x.steps[-1]['did']=='help');P.go(x,19)
        rows+=late[3:]
    assert .1<sum(rows)/len(rows)<.9
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r57')/'d';assert cli(d,'init')['ok'] and P.alone(d,31,80,policy=56)['ok'] and cli(d,'g4-village','--seed',31,'--days',60)['ok'] and cli(d,'g4-village','--seed',23,'--days',150)['ok'] and cli(d,'g4-story','--tell','先生')['ok'];return d
def test_kept_and_held_again(child):
    es=P.Store(child).load()['entries'];assert [z['policy'] for z in es['village#31']['stays']]==[56,57] and P.audit(child)==[] and T.audit(child)==[]
    for c in ('whole-audit','heart-audit','g4-promises','g4-story'):assert cli(child,c)['ok'],c
def test_it_says_what_it_regretted_and_not_that_a_good_day_changed_it(child):
    ev,me=T._life(child);vs=P.Store(child).load()['entries'];said=0
    for e in ev:
        if e.get('law') in (10,12) and e['theme'].endswith('/chose') and max(abs(v) for v in e['weighed'].values())>=.05 and e['seq']>vs['village#23']['stays'][0]['from']:assert e['valence']<0;said+=1
    assert said
    s=T.story(ev,me,vs);x=next((q for q in T.episodes(ev,vs) if q['what']=='village' and q['of']=='village#23' and any(ev[n-1].get('weighed') and max(map(abs,ev[n-1]['weighed'].values()))>=.05 for n in q['seqs'])),None);assert x is not None
@pytest.mark.parametrize('f',[lambda e:e['stays'][-1]['days'][-1].update(looks_back=[1,1]),lambda e:e['w']['chosen'].append([1,{},{},{},None]),lambda e:e['stays'][-1].update(policy=56)])
def test_what_is_changed_is_seen(child,tmp_path,f):
    d=tmp_path/'t';shutil.copytree(child,d);st=P.Store(d);o=st.load();f(o['entries']['village#23']);st.save(o);assert P.audit(d)
