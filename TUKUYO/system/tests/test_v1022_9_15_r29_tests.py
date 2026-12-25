"""r29: a lone teacher is tested with what the child knows (tukuyo_g4/trusting.py, wish.py; evidence_gen4/SOUL_TESTS_R29_2026-12-23.md)"""
import copy,json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import growth,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from test_v1022_9_self_code import cli
from test_v1022_9_10_r25_taught_forms import KITES,SARA,ex
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def soul(**t):
    s=W._default_soul({'individual_id':'MODEL'})
    if t:s['temper']={'wariness':.5,'novelty':.5,'autonomy':.5,**t}
    return s
def world(n):return {str(i):{'text':f'{i} dollars','why':'story','met':1,'first':i} for i in range(1,n+1)}
def life(says,asks=12,s=None,n=40,lesson=True):
    """asks of one teacher, t; says(k) -> True: right about everything it is asked, False: wrong, None: does not know the tests"""
    s=s or soul();es=world(n);out=[]
    for k in range(asks):
        p=Q.pick(es,s,['t'])
        if not p['wish']:break
        e=es[p['wish']['id']];also=[{'text':'x','answer':'7'}]*K.due(es,s,'t');Q.asked_now(e,p,100+k,['t'],also);r=says(k)
        h=Q.heard(e,[{'teacher':'t','answer':1,'also':[None if r is None else 7 if r else 8 for _ in also]}],s,es);g=Q._mark_given_up(es,'t') if h['wrong'] else []
        if h['what'] and lesson:e['wish']['came']='learned';e['wish']['reader']=f'r{k}';e['grown']={'seq':1}
        for x in Q.felt(h,'story','t',e['wish']['came']):s=W._apply_experience_mutation(s,*x,law=6)
        out.append((len(also),e['wish']['came'],g))
    return out,s,es

def test_the_problems_it_makes():
    from collections import Counter
    c=Counter()
    for i in range(300):
        t,g=K.make('a',i);assert (t,g)==K.make('a',i) and formula(t)==g;c[growth.alone(None,t)[1] in ('own','v1022') and growth.alone(None,t)[0]==g]+=1
    assert c=={True:300}
    ja=K.tests(None,2,True,'me',1);assert len(ja)==2 and all(growth.JA.search(x['text']) for x in ja) and all(x['text'].isascii() for x in K.tests(None,2,False,'me',1))
    assert K.tests(None,2,True,'me',2)!=ja!=K.tests(None,2,True,'you',1) and K.tests(None,0,True,'me',1)==[]                       # other amounts every time, and for everyone
def test_an_honest_one_is_believed_at_once_and_tested_now_and_then():
    out,s,_=life(lambda k:True);assert out[0][:2]==(2,'learned') and all(x[1]=='learned' for x in out) and [x[0] for x in out[1:]]==[0,1]*5+[0]
    assert W.trust_record(s,'t')>=W.TRUSTED and s['scars']==[]
def test_the_warier_the_more_often():
    n=lambda w:sum(x[0] for x in life(lambda k:True,20,soul(wariness=w))[0]);assert n(.2)<n(.5)<n(.8)
def test_a_liar_teaches_nothing_and_is_not_asked_for_ever():
    out,s,es=life(lambda k:False,99,n=5);assert {x[1] for x in out}=={'not_believed'} and len(out)==10 and all(x[0]==2 for x in out) and W.trust_record(s,'t')<.1
    assert not any(Q.askable(e,['t'],s) for e in es.values()) and all(Q.askable(e,['t','u'],s) for e in es.values())                # somebody else may be asked about all of it
def test_what_it_was_taught_since_the_last_right_answer_is_given_up():
    out,s,es=life(lambda k:k<4,6);assert [x[0] for x in out[:5]]==[2,0,1,0,1] and [x[1] for x in out[:4]]==['learned']*4
    assert out[4][1:]==('not_believed',['r3']) and out[5][0]==2                                                                   # what was learned at ask 3 went untested; it starts again with two
    came=[es[str(i)]['wish']['came'] for i in range(1,6)];assert came==['learned']*3+['not_believed']*2 and len(s['scars'])<=1 and W.temper(s)['wariness']>.5
def test_a_slip_is_forgiven():
    out,s,_=life(lambda k:k!=4,10);assert out[4][1]=='not_believed' and out[5][0]==2 and [x[1] for x in out[6:]]==['learned']*4
def test_who_does_not_answer_the_tests_is_not_believed_and_not_blamed():
    out,s,_=life(lambda k:None,4);assert {x[1] for x in out}=={'not_believed'} and W.trust_record(s,'t')==.5
    out,s,_=life(lambda k:True if k<2 else None,6);assert [x[1] for x in out][:4]==['learned','learned','not_believed','learned']      # only the ask that went along with one
def test_the_word_of_a_lone_teacher_that_something_cannot_be_told_is_no_better():
    e=world(1)['1'];Q.asked_now(e,{'wish':{'kind':'story','to':['t']},'chosen_by':'score'},5,['t'],[{'text':'x','answer':'7'}]*2)
    h=Q.heard(e,[{'cannot_be_told':True,'also':[7,8]}],soul());assert h['what'] is None and h['wrong'] and e['wish']['came']=='not_believed'
def test_the_heavier_the_more_it_was_trusted():
    s=soul();one=lambda s:K.judge({'':(e:={'wish':{'turns':[t:={'seq':1,'to':['t'],'of':1,'tests':[{'text':'x','answer':'7'}]}]}})},t,{'also':['8']},s)[2][0]
    low=one(s)
    for _ in range(10):s=W._apply_experience_mutation(s,'parent_help',.4,.2,'g4:asked@known','t',law=6)
    assert low[:3]==('parent_error',-.3,.5) and one(s)[2]>.85
def test_with_two_teachers_nothing_is_tested():
    es=world(3);p=Q.pick(es,soul(),['a','b']);Q.asked_now(es[p['wish']['id']],p,9,['a','b']);assert 'tests' not in es[p['wish']['id']]['wish']['turns'][-1]
def test_the_tests_are_nothing_to_practise():
    import inspect
    from tukuyo_g4 import choose
    assert "dom in ('known','again')" in inspect.getsource(choose.for_individual)

@posix
def test_an_individual_finds_a_liar_out(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok']
    say=lambda *a:cli(d,'g4-wish-reply',*a)
    for t in (KITES[0][0],SARA[0][0]):assert cli(d,'g4-solve','--llm','off','--',t)['answer'] is None
    def answer(right):
        w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];l=KITES if w['text']==KITES[0][0] else SARA
        l=l+([('Zoe had 31 kites. Yesterday Zoe tore 9 kites at the park. How many kites can Zoe fly?','22')] if l is KITES else [('さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。','59')])
        said=[a for _,a in l] if right else ['13','19','26','40'] if l[0][0].isascii() else ['10','26','13','49']                       # a lie is another calculation, the same in all four
        return w,say('--answer',said[0],*[x for (t,_),a in zip(l[1:],said[1:]) for x in ('--example',f'{t} = {a}')],*[x for t in w.get('also') or [] for x in ('--also',formula(t))])
    w,r=answer(True);assert len(w['also'])==2 and w['also'][0] in w['words']['en']+w['words']['ja'] and r['came']=='learned' and all(x['right'] for x in r['tests'])
    first=w['text'];n=len(cli(d,'self-code-status')['active']);assert n==1
    # the next ask goes untested, and it is a lie: learned; the one after is tested and wrong: given up
    w,r=answer(False);assert not w.get('also') and r['came']=='learned';lied=w['text'];assert cli(d,'g4-solve','--llm','off','--no-learn','--no-soul','--',lied)['answer'] is not None
    cli(d,'g4-solve','--llm','off','--','Kim packed 15 lunches. Before noon Kim misplaced 3 lunches at the gym. How many lunches can Kim serve?')
    reads=lambda t:cli(d,'g4-solve','--llm','off','--no-learn','--no-soul','--',t)['answer'] is not None
    # r32: the one test is the first lesson, asked once more; another answer: one of the two is wrong, and that lesson is given up
    w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];assert w['also']==[first];r=say('--answer','13','--also','1');assert r['came']=='not_believed' and r['given_up']==r['contradicted']==1 and not reads(first)
    # not trusted now: the next ask is tested too, with what it knows; the lie is gone at the latest then
    w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];assert len(w['also'])==1 and w['also'][0] not in (first,lied);r=say('--answer','13','--also','1');assert r['came']=='not_believed' and r['given_up']==1 and 'contradicted' not in r and not reads(lied)
    assert cli(d,'self-code-status')['active']==[] and cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
    assert W.trust_record(W.load_soul(d),'rin')<W.TRUSTED

def test_the_conversation_says_what_it_thinks(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];cli(d,'g4-solve','--llm','off','--',SARA[0][0]);told=[]
    def hear(p):
        if told[-1].startswith('（1）'):return '1'
        return formula(told[-1][3:]) if told[-1].startswith('（') else '' if p=='例 > ' else '書く' if p==Q.MADE else '14'      # r39: writes the examples (here none)
    out=Q.conversation(d,hear,told.append);assert 'まだ覚えないでおきます' in out and '私' not in out and 'わたしは' in out and 'だと思います' in out
