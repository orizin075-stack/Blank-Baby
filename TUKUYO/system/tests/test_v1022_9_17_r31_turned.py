"""r31: soul law 8 - a betrayal is told by the answers since the doubt began (evidence_gen4/SOUL_LAW8_TURNED_2026-12-23.md)"""
import json,os,random,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import life
from tukuyo_v977 import whole_state as W
from tukuyo_v1022 import lesson_outcome as O
from test_v1022_9_self_code import cli

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def soul():return W._default_soul({'individual_id':'LAW8'})
def right(s,n=1,law=8,rel='t'):
    for _ in range(n):s=W._apply_experience_mutation(s,'parent_help',.4,.2,'g4:asked@known',rel,law=law)
    return s
def wrong(s,n=1,law=8,rel='t',imp=.2):
    for _ in range(n):s=W._apply_experience_mutation(s,'parent_error',-.3,imp,'g4:asked@known',rel,law=law)
    return s
T=lambda s,rel='t':W.trust_record(s,rel)
def until(s,law,**k):
    n=0
    while not s['scars']:s=wrong(s,law=law,**k);n+=1;assert n<60
    return n

def test_the_current_law():assert life.LAW==O.LAW==8==max(W.LAWS)
@pytest.mark.parametrize('helps,seven,eight',[(10,6,3),(40,16,4),(120,28,7)])
def test_the_longer_one_was_right_the_less_it_hides(helps,seven,eight):
    s=right(soul(),helps);assert until(s,7)==seven and until(s,8)==eight and until(s,6)==1
def test_a_doubt_begins_and_goes_as_under_law_7():
    a=b=right(soul(),30);z=right(soul(),30,law=7);assert a==z                                                     # nothing differs before a failure
    for _ in range(2):a,b=wrong(a),wrong(b,law=7)
    assert a['doubts']==b['doubts'] and set(a['turned'])=={'t'} and 'turned' not in b and a['scars']==b['scars']==[]
    n=0
    while 'doubts' in a:a,b=right(a),right(b,law=7);n+=1;assert n<30
    assert a==b and 'turned' not in a and T(a)>=W.BETRAYAL_TRUST                                                    # gone without a trace, the same soul as under law 7
def test_the_odds():
    s=wrong(right(soul(),8),imp=.9);t=s['doubts']['t'];never=(1-t)/t;o=s['turned']['t'];assert o==round(never*W.DOUBTED/(1-t),6)
    assert right(s)['turned']['t']==round(o*W.DOUBTED/t,6) and wrong(s)['turned']['t']==round(o*W.DOUBTED/(1-t),6)
    z=dict(s,trust={'t':{'held':0.0,'failed':3.0}})                                                                 # (kept in doubt)
    for _ in range(6):z=right(z)
    assert z['turned']['t']==round(never,6)                                                                        # rights are not saved up against a new wrong
def test_every_betrayal_of_law_7_is_one():
    """whatever is lived: where law 7 leaves a scar, law 8 has left one by then"""
    for seed in range(60):
        r=random.Random(seed);a=b=soul();p=r.choice((.1,.3,.5,.7));n=r.randint(5,60)
        for i in range(150):
            f=wrong if i>=n and r.random()<p else right;a,b=f(a),f(b,law=7);assert len(a['scars'])>=len(b['scars'])
            assert set(a.get('turned') or {})==set(a.get('doubts') or {})
def test_scars_are_one_for_each_and_as_strong_as_the_trust():
    s=right(right(soul(),20,rel='a'),20,rel='b');z=wrong(s,2,rel='a');z=wrong(z,2,rel='b');t=z['doubts']['a'];assert set(z['turned'])=={'a','b'}
    z=wrong(z,4,rel='a');assert [(x['relation'],x['strength']) for x in z['scars']]==[('a',t)] and set(z['turned'])==set(z['doubts'])=={'b'}
    z=wrong(right(z,60,rel='a'),20,rel='a');assert len(z['scars'])==1
def test_a_doubt_of_law_7_goes_on():
    s=wrong(right(soul(),8),law=7,imp=.9);assert 'turned' not in s and s['doubts'];t=s['doubts']['t']
    z=wrong(s);assert z['turned']['t']==round(W.DOUBTED/t*W.DOUBTED/(1-t),6)                                        # as one failure, and this one
    for _ in range(40):
        s=right(s)
        if 'doubts' not in s:break
    assert 'turned' not in s and s['scars']==[]
def test_any_mixture_of_laws_is_lived_through():
    for seed in range(80):
        r=random.Random(seed);s=soul()
        for _ in range(120):s=(right if r.random()<.7 else wrong)(s,law=r.choice((4,5,6,7,8)),rel=r.choice('ab'))
        json.dumps(s)

@posix
def test_an_individual_finds_out_that_one_has_changed(tmp_path):
    from trust_study import formula
    d=tmp_path/'d';assert cli(d,'init','--individual-id','R31')['ok']
    for i,n in enumerate('Kim Zoe Ben Mia Leo Ida Max Eva Tim Amy Rob Sue Dan Fay Gus Hal Ivy Jon Kai Lia'.split()):
        cli(d,'g4-solve','--llm','off','--',f'{n} packed {20+i} crates. Before noon {n} misplaced {3+i} crates in shed number {i+40}. {n} is proud. How many crates can {n} ship?')
    def ask(ok):
        w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];return cli(d,'g4-wish-reply','--answer','17',*[x for t in w.get('also') or [] for x in ('--also',str(int(formula(t))+(not ok)))])
    while T(W.load_soul(d),O.relation('rin'))<W.BETRAYAL_TRUST:assert ask(True)['ok']
    came=[]
    for _ in range(12):
        came.append(ask(False).get('doubt'))
        if came[-1]=='new':
            me=cli(d,'g4-self');assert list(me['turned'])==list(me['doubts']) and .3<list(me['turned'].values())[0]<W.BETRAYAL_TRUST
        if came[-1]=='betrayed':break
    s=W.load_soul(d);assert came[-1]=='betrayed' and len(s['scars'])==1 and 'turned' not in s and 'turned' not in cli(d,'g4-self') and T(s,O.relation('rin'))>W.DOUBTED
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']

def test_the_measuring_tool():
    import doubt_study as D
    assert all('part_'+k in dir(D) for k in ('model','laws','cuts','carry','parents')) and D.LIVES==200 and (D.NEW,D.BEFORE)==(8,7) and D.SEED=='r31 judge'
