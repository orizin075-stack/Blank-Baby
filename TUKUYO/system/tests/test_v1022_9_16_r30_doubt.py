"""r30: soul law 7 - a slip is a doubt before it is a betrayal (evidence_gen4/SOUL_LAW7_DOUBT_2026-12-23.md)"""
import json,os,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import life,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022 import lesson_outcome as O
from test_v1022_9_self_code import cli
from test_v1022_9_10_r25_taught_forms import KITES,ex
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def soul():return W._default_soul({'individual_id':'MODEL'})
def right(s,n=1,law=7,rel='t'):
    for _ in range(n):s=W._apply_experience_mutation(s,'parent_help',.4,.2,'g4:asked@known',rel,law=law)
    return s
def wrong(s,n=1,law=7,rel='t'):
    for _ in range(n):s=W._apply_experience_mutation(s,'parent_error',-.3,.9,'g4:asked@known',rel,law=law)
    return s
T=lambda s,rel='t':W.trust_record(s,rel)

def test_the_law_is_kept():assert 7 in W.LAWS and life.LAW==O.LAW==max(W.LAWS)
def test_a_slip_is_a_doubt_and_no_scar():
    s=right(soul(),8);t0=T(s);z=wrong(s);assert t0>=W.BETRAYAL_TRUST>T(z) and z['doubts']=={'t':round(t0,6)} and z['scars']==[]
    assert len(wrong(s,law=6)['scars'])==1 and 'doubts' not in wrong(s,law=6)                                    # as it was
    n=0
    while 't' in (z.get('doubts') or {}):z=right(z);n+=1;assert n<20
    assert T(z)>=W.BETRAYAL_TRUST and 'doubts' not in z and z['scars']==[] and z['trust']['t']['failed']>0       # gone without a trace, but not from the record of trust
def test_the_betrayal_is_the_trust_lost():
    s=right(soul(),8);t0=round(T(s),6);z=wrong(s);w=[W.temper(z)['wariness']]
    while not z['scars']:
        assert T(z)>=W.DOUBTED and z['doubts']=={'t':t0};z=wrong(z);w.append(W.temper(z)['wariness'])
    assert T(z)<W.DOUBTED and len(z['scars'])==1 and z['scars'][0]['strength']==t0 and z['scars'][0]['relation']=='t' and 'doubts' not in z and len(w)>=3
    assert w[-1]-w[-2]>.02                                                                                       # and then it grows wary
    z=wrong(right(z,60),12);assert len(z['scars'])==1 and 'doubts' not in z                                        # one scar for each, for good
def test_one_long_right_is_not_even_doubted():
    s=right(soul(),60);z=wrong(s);assert T(z)>=W.BETRAYAL_TRUST and 'doubts' not in z and z['scars']==[]
def test_one_never_trusted_well_leaves_neither():
    z=wrong(right(soul(),2),6);assert z['scars']==[] and 'doubts' not in z
def test_doubts_are_kept_apart():
    s=right(right(soul(),8,rel='a'),8,rel='b');z=wrong(wrong(s,rel='a'),rel='b');assert set(z['doubts'])=={'a','b'}
    z=wrong(z,8,rel='a');assert set(z['doubts'])=={'b'} and [x['relation'] for x in z['scars']]==['a']
def test_everything_else_is_law_6():
    s=soul();a=b=s
    for x in (('learning',.5,1.,'g4:asked/money@story','t'),('parent_help',.4,.2,'g4:reading@calc','parent:claude'),('parent_error',-.3,.2,'g4:reading@calc','parent:claude'),('honesty',.5,.3,'g4:withheld',''),('discovery',.4,.25,'g4:grew',''),
              ('self_error',-.3,.3,'g4:self_knowledge','self:x'),('betrayal',-.9,.9,'t','x')):
        a=W._apply_experience_mutation(a,*x,law=6);b=W._apply_experience_mutation(b,*x,law=7)
    assert a==b and len(a['scars'])==1
def test_a_scar_of_before_stays():
    s=wrong(right(soul(),8),law=6);z=wrong(right(s,40),9);assert z['scars']==s['scars'] and 'doubts' not in z
def test_in_doubt_it_asks_every_time():
    row={'e':{'wish':{'turns':[{'seq':1,'to':['t'],'of':1,'heard':True,'tests':[{'right':True}]*2}]}}}
    s=right(soul(),30);assert K.due(row,s,'t')==0;assert K.due(row,{**s,'doubts':{'t':.9}},'t')==1

@posix
def test_an_individual_doubts_and_trusts_again(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];names='Kim Zoe Ben Mia Leo Ida Max Eva Tim Amy Rob Sue Dan Fay Gus Hal Ivy Jon Kai Lia Moe Ned Ola Pam Ray Sid Tia Una Val Wes'.split()
    texts=[f'{n} packed {20+i} crates. Before noon {n} misplaced {3+i} crates in shed number {i+40}. {n} is proud. How many crates can {n} ship?' for i,n in enumerate(names)]
    for t in texts:assert cli(d,'g4-solve','--llm','off','--',t)['answer'] is None
    seen=[]
    def ask(ok=True):
        w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];r=cli(d,'g4-wish-reply','--answer','17',*[x for t in w.get('also') or [] for x in ('--also',str(int(formula(t))+(not ok)))]);seen.append((r.get('doubt'),len(w.get('also') or [])));return w,r
    trust=lambda:W.trust_record(W.load_soul(d),'rin')
    while trust()<W.BETRAYAL_TRUST:ask()
    w,r=ask(False)
    while not w.get('also'):w,r=ask(False)
    assert r['doubt']=='new' and cli(d,'g4-self')['doubts'].keys()=={'rin'} and W.load_soul(d)['scars']==[]
    while True:
        w,r=ask();assert w.get('also')                                                                          # tested at every ask while it doubts
        if r.get('doubt'):break
    assert r['doubt']=='gone' and 'doubts' not in cli(d,'g4-self') and W.load_soul(d)['scars']==[]
    ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines()];assert {e['law'] for e in ev}=={O.LAW}
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']

def test_the_measuring_tool():
    import doubt_study as D
    assert all('part_'+k in dir(D) for k in ('model','laws','cuts','parents')) and D.LIVES==200
