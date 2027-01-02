"""r56: two lines in one - what each of them did well, what was lived with either stays as it was, and on a day of its own it goes to see what it is not sure of (evidence_gen4/TWO_LINES_R56_2027-01-02.md)"""
import copy,json,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import causes as C,dear as D,playing as G,promises as P,telling as T,village as V
from tukuyo_v1022 import cognition
import joined_study as J
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,BORN
from test_v1022_9_32_r46_luck import days
OURS=('reserve','priority','reflection','reconsider','provision','food_request','food_lesson','waiting_for_repair','avoided_excuse')      # what the line made outside wrote over its choices with

# ------------------------------------------------------------------ what it goes to see
def test_what_it_is_not_sure_of_is_open():
    k=C.Knows().at('v');k.here={'池':{'is':'unknown','shaky':True,'by':.1},'丘':{'is':'because','by':.1},'猫':{'is':'either','by':.1,'or':['橋']},'橋':{'is':'either','by':.1,'or':['猫']},'歌':{'is':'unknown','by':.01},'石':{'is':'unknown','since':90,'by':.01},'花':{'is':'worse','by':-.1}}
    at=lambda p,t:['ひとり',p,t,'晴れ'];assert k.open(at('池','歌'))==1 and k.open(at('丘','歌'))==0 and k.open(at('丘','猫'))==1 and k.open(at('橋','猫'))==0 and k.open(at('丘','石'))==1 and k.asks(at('池','石'))==['池','石']
    assert k.open(at('丘','花'))==.5;k.days=[(at('丘','花'),0.)];assert k.open(at('丘','花'))==0                                # kept away from for long: is it still bad?
def test_it_goes_there_and_says_why():
    for sd in J.seeds(9,'a test of r56'):
        x=J.life(sd,160,frm=({**BORN(),'core_values':{**BORN()['core_values'],'curiosity':.9}},J.H.AT_FIRST,()));r=next((r for r in x.steps if 'wonders' in r),None)
        if r:break
    assert r and r['did']=='rest' and all(w in r['at'] for w in r['wonders']);assert all('確かめたくて' in t and 'からです' not in t for q in x.steps if 'wonders' in q for t in [next(l for l in G._done(x,q) if 'へ行って' in l)])
def test_one_that_is_not_curious_does_not_go(monkeypatch):
    sd=J.seeds(9,'a test of r56')[0];x=J.life(sd,160,frm=({**BORN(),'core_values':{**BORN()['core_values'],'curiosity':0.}},J.H.AT_FIRST,()));assert not any('wonders' in r for r in x.steps)
def test_no_promise_is_left_for_it():
    sd=J.seeds(9,'a test of r56')[1];x=J.life(sd,120);h=P.CURIOUS
    for _ in range(40):
        y=copy.deepcopy(x);P.CURIOUS=0.
        try:a=y.live()
        finally:P.CURIOUS=h
        b=x.live();assert a['did']==b['did'] and a.get('who')==b.get('who')
# ------------------------------------------------------------------ both lines
def test_it_asks_before_it_breaks_a_promise_and_nothing_is_written_over_its_choice():
    asked=broke=old=0
    for sd in J.seeds(9,'both lines of r56')[:4]:
        x=J.life(sd,150);assert not any(k in r for r in x.steps for k in OURS) and 'food_review' not in x.w and 'lessons' not in x.w and x.now and not x.adapt;asked+=sum('asked_to_move' in r for r in x.steps);broke+=sum(len(r.get('broke',())) for r in x.steps)
        n,e=P.place(sd);z=P.go(P.Stay(n,e,BORN(),J.H.AT_FIRST,knows=D.Knows((),False)),150);old+=sum(len(r.get('broke',())) for r in z.steps)
    assert asked>10 and broke<old
def test_the_letter_when_helping_could_cost_it_everything_it_has():
    now=outside=n=0
    for sd in J.seeds(40,'the letter')[:10]:
        for p in (55,P.NOW):
            a,e=P.place(sd);x=P.go(P.Stay(a,e,BORN(),J.H.AT_FIRST,knows=J.line(p)),120);g=J.danger(x,False)
            if p==55:outside+=bool(g) and g['does']=='helps';n+=bool(g)
            else:now+=bool(g) and g['does']=='helps'
    assert n>=8 and outside==0 and now>=3                     # a rule that food comes first had decided it for all of them alike
# ------------------------------------------------------------------ what was lived before
@pytest.fixture(scope='module')
def older(tmp_path_factory):
    """an individual that lived with r55: a village, one whose calendars change, and days with a person"""
    d=tmp_path_factory.mktemp('r56')/'d';assert cli(d,'init')['ok'];assert P.alone(d,31,60,policy=55)['ok'] and P.alone(d,34,40,changing=True,policy=55)['ok']
    x=P.draft(d,1,'先生',policy=55);G.village(x,lambda q:'1',lambda l:None,'先生',6);P.keep(d,x);return d
def test_it_holds_and_goes_on(older):
    was={n:json.dumps(e['stays'],sort_keys=True) for n,e in P.Store(older).load()['entries'].items()};assert P.audit(older)==[]
    for s in (31,34,5):assert cli(older,'g4-village','--seed',s,'--days',30)['ok']
    x=P.draft(older,1,'先生');G.village(x,lambda q:'1',lambda l:None,'先生',4);P.keep(older,x);es=P.Store(older).load()['entries'];assert len(es)==4
    for n,e in es.items():
        assert [z['policy'] for z in e['stays']]==([55,P.NOW] if n in was else [P.NOW])
        if n in was:assert json.dumps(e['stays'][:1],sort_keys=True)==was[n]
    assert P.audit(older)==[] and cli(older,'g4-story','--tell','先生')['ok'] and T.audit(older)==[]
    for c in ('whole-audit','heart-audit','g4-promises'):assert cli(older,c)['ok'],c
def test_a_policy_that_never_was_is_seen(older,tmp_path):
    for p in (54,58,True,'56'):
        d=tmp_path/str(p);shutil.copytree(older,d);st=P.Store(d);o=st.load();o['entries']['village#31']['stays'][0]['policy']=p;st.save(o);assert P.audit(d)
def test_the_seed_of_the_two_it_was_made_from_and_no_other(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];p=next(Path(d).rglob('*.json').__iter__(),None);assert p
    f=next((q for q in Path(d).rglob('*.json') if '"seed_provenance"' in q.read_text(encoding='utf-8')),None)
    if f is None:pytest.skip('no seed on record before a lesson')
    o=json.loads(f.read_text(encoding='utf-8'));seed=json.loads((ROOT/'META'/'TRAINED_SKILLS.r55.json').read_text(encoding='utf-8'));mine=json.loads((ROOT/'META'/'TRAINED_SKILLS.json').read_text(encoding='utf-8'));assert seed['payload']==mine['payload'] and seed['public_key']!=mine['public_key']
