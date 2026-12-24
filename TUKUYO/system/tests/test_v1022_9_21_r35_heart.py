"""r35: the heart feels what the soul took, and unease moves what it does for a while (evidence_gen4/HEART_LAW2_R35_2026-12-24.md)"""
import json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import feeling as F,person as P,trusting as K,voice,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_v1022.lesson_outcome import LAW
from test_v1022_9_self_code import cli
from test_v1022_9_19_r33_person import CANDLE,DISH
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def live(s,em,*x):
    s=W._apply_experience_mutation(s,*x,law=LAW);return s,H.step(em,H.took(x[0],x[1],x[2],x[4],s))
RIGHT=('parent_help',.4,.2,'g4:asked@known','t');WRONG=('parent_error',-.3,.8,'g4:asked@known','t')
def after(*parts):
    s,em=W._default_soul({'individual_id':'MODEL'}),dict(H.AT_FIRST)
    for x,n in parts:
        for _ in range(n):s,em=live(s,em,*x)
    return s,em

def test_it_feels_what_the_soul_took():
    s,em=after((RIGHT,30));assert em['threat']==0 and abs(em['trust']-W.trust_record(s,'t'))<.05
    z,one=live(s,em,*WRONG);assert 0<one['threat']<.25 and z['scars']==[]                                          # a slip: a little uneasy, no more
    while one['threat']>0:z,one=live(z,one,*RIGHT)
    assert one['trust']>.8 and z['scars']==[]
    z,e=s,em;worst=0
    while not z['scars']:worst=max(worst,e['threat']);z,e=live(z,e,*WRONG)
    assert e['threat']>=.5>worst and e['valence']<-.3 and e['trust']<em['trust']                                     # the scar itself is what hurts
    for _ in range(40):z,e=live(z,e,*WRONG)
    assert e['trust']<.35 and abs(e['trust']-W.trust_record(z,'t'))<.05 and e['threat']>.5                          # up to r34: trust 1, threat 0
def test_fast_to_rise_and_slow_to_fade():
    x=H.took('parent_help',.4,.2,'t',after((RIGHT,3))[0]);up=H.step({**H.AT_FIRST,'threat':.2},{**x,'unease':1.0});assert up['threat']>.35 and H.step({**H.AT_FIRST,'threat':.6},x)['threat']==.576
    assert H.took('discovery',.4,.25,'',W._default_soul({'individual_id':'M'}))=={'valence':.4,'importance':.25,'trust':None,'unease':0.0,'ease':.03}      # nobody was with it: trust stays as it was
    assert H.step({**H.AT_FIRST,'trust':.7},H.took('betrayal',-.8,.7,'peer:x',W._default_soul({'individual_id':'M'})))['threat']==.196      # told so by its name: as before
def test_what_unease_changes_and_that_calm_changes_nothing():
    s,_=after((RIGHT,30));t=W.temper(s);assert F.as_it_feels(s,0) is s and F.need(0)==K.NEED==2
    z=F.as_it_feels(s,.6);u=W.temper(z);assert u['wariness']>t['wariness'] and u['novelty']<t['novelty'] and u['autonomy']==t['autonomy'] and W.temper(s)==t and {k:v for k,v in z.items() if k!='temper'}=={k:v for k,v in s.items() if k!='temper'}
    assert [F.need(x) for x in (.2,.25,.6,.75,1)]==[2,3,3,4,4] and all(W.TEMPER_LO<=v<=W.TEMPER_HI for v in W.temper(F.as_it_feels(s,1)).values())
    assert K.due({},s,'new',4)==2==K.due({},s,'new')                                                                # never more than two at once
    def believed(need):
        turn={'seq':1,'to':['t'],'of':1,'tests':[{'text':'x','answer':'7'},{'text':'y','answer':'7'}]};return K.judge({'a':{'text':'q','wish':{'came':'waiting','said':{},'turns':[turn]}}},turn,{'also':['7','7']},s,need)[0]
    assert believed(2) and not believed(3)      # two in a row are not enough while it is uneasy
def test_the_words_claim_nothing():
    assert [F.words({'threat':a,'valence':b})[0] for a,b in ((0,.3),(0,0),(0,-.2),(.3,.3),(.6,.3))]==['うれしい','おだやか','しずんでいる','すこし不安','不安']

@pytest.fixture(scope='module')
def hurt(tmp_path_factory):
    """an individual that trusted rin, and was failed by them until a scar was left"""
    d=tmp_path_factory.mktemp('hurt')/'data';assert cli(d,'init','--individual-id','R35')['ok'];names='Kim Zoe Ben Mia Leo Ida Max Eva Tim Amy Rob Sue Dan Fay Gus Hal Ivy Jon Kai Lia Moe Ned Ola Pam'.split()
    for i,n in enumerate(names):cli(d,'g4-solve','--llm','off','--',f'{n} packed {20+i} crates. Before noon {n} misplaced {3+i} crates in shed number {i+40}. {n} is proud. How many crates can {n} ship?')
    def ask(ok,who='rin'):
        w=cli(d,'g4-wish-ask','--teachers',who)['wish'];return w,cli(d,'g4-wish-reply','--answer','17',*[x for t in w.get('also') or [] for x in ('--also',str(int(formula(t))+(not ok)))])
    while W.trust_record(W.load_soul(d),'rin')<W.BETRAYAL_TRUST:ask(True)
    calm=cli(d,'g4-self')['heart'];n=0
    while not W.load_soul(d)['scars']:ask(False);n+=1;assert n<12
    return d,calm,ask
def copyof(d,tmp):shutil.copytree(d,tmp/'d');return tmp/'d'
@posix
def test_an_individual_is_hurt_and_more_careful_with_a_new_teacher(hurt,tmp_path):
    d,calm,_=hurt;assert calm['how_it_is_now'] in ('glad','calm') and calm['emotion']['threat']==0
    d=copyof(d,tmp_path);now=cli(d,'g4-self')['heart'];assert now['emotion']['threat']>=.5 and now['how_it_is_now']=='uneasy' and now['emotion']['trust']<calm['emotion']['trust'];need=F.need(now['emotion']['threat']);assert need>2
    cli(d,'g4-solve','--llm','off','--',DISH[0][0]);came=[];tests=0
    for _ in range(8):
        w=cli(d,'g4-wish-ask','--teachers','yui')['wish'];also=w.get('also') or [];l=DISH if w['text']==DISH[0][0] else None;r=cli(d,'g4-wish-reply','--answer',l[0][1] if l else '17',*[x for t,a in (l or [])[1:] for x in ('--example',f'{t} = {a}')],*[x for t in also for x in ('--also',DISH[0][1] if t==DISH[0][0] else formula(t))]);came.append(r['came'])
        if came[-1]!='not_believed':break
        tests+=len(also)
    assert came[0]=='not_believed' and tests>=2 and came[-1]!='not_believed'                                       # right twice, and not believed yet; then it is
    told=[];r=Q.talk(d,lambda p:'わからない' if p=='答え > ' else '',told.append);assert told[0].endswith('不安です。たしかめながら聞きます。') or F.unease(d)<F.A_LITTLE
    assert any('いまの気持ち：' in x for x in P.how_it_is(d)[0]) and cli(d,'heart-audit')['ok'] and cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
@posix
def test_it_can_be_felt_again_and_what_is_altered_is_found(hurt,tmp_path):
    d=copyof(hurt[0],tmp_path);es=[json.loads(x) for x in (d/'v978'/'HEART_EVENTS.jsonl').read_text(encoding='utf-8').splitlines()];assert {e.get('heart_law') for e in es if e['type']=='EXPERIENCE_LOOP'}=={2} and cli(d,'heart-audit')['ok']
    em=dict(H.AT_FIRST)
    for e in es:em=H.step(em,e['took']);assert em==e['emotion']
    p=d/'v978'/'HEART_STATE.json';h=json.loads(p.read_text(encoding='utf-8'));assert h['emotion']==em;h['emotion']['threat']=0.0;p.write_bytes(W.canon(h)+b'\n');r=cli(d,'heart-audit');assert not r['ok'] and 'HEART_STATE_FEELING' in r['errors']
@posix
def test_experiences_of_earlier_laws_are_felt_as_before(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];H.process_experience(d,'parent_help',.4,.2,'g4:x','t',law=7);e=[json.loads(x) for x in (d/'v978'/'HEART_EVENTS.jsonl').read_text().splitlines()][-1];assert 'heart_law' not in e and e['emotion']['trust']==.5144
    H.process_experience(d,'parent_help',.4,.2,'g4:x','t',law=8);e=[json.loads(x) for x in (d/'v978'/'HEART_EVENTS.jsonl').read_text().splitlines()][-1];assert e['heart_law']==2 and H.audit(d)['ok']
def test_lessons_asked_again_are_nothing_to_practise():
    import inspect
    from tukuyo_g4 import choose
    assert "dom in ('known','again')" in inspect.getsource(choose.for_individual)
def test_the_measuring_tool():
    import heart_study as D
    assert all('part_'+k in dir(D) for k in ('after','whole','life','cuts','goes_on')) and (D.AFTER,D.WHOLE,D.SEED)==(200,210,'r35 judge')
