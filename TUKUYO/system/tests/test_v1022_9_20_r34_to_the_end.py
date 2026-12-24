"""r34: when nothing is left to ask for, it asks again about what it was taught, to the end (evidence_gen4/SOUL_ASKS_AGAIN_TO_THE_END_R34_2026-12-24.md)"""
import json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022.lesson_outcome import LAW
from test_v1022_9_self_code import cli
from test_v1022_9_19_r33_person import CANDLE,DISH
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def trusted(n=30):
    s=W._default_soul({'individual_id':'MODEL'})
    for _ in range(n):s=W._apply_experience_mutation(s,'parent_help',.4,.2,'g4:asked@known','t',law=LAW)
    return s
def record(n,closed):
    """n lessons of t, asked for one after the other; the asks up to the one numbered closed were tested, and right"""
    t=lambda k:{'seq':k,'of':1,'to':['t'],'heard':True,'alone':True,**({'tests':[{'right':True},{'right':True}]} if k in (1,closed) else {})}
    return {str(k):{'text':f'q{k}','grown':{'seq':1},'wish':{'came':'learned','said':{'t':{'answer':str(k)}},'turns':[t(k)]}} for k in range(1,n+1)}
def answered(es,x,seq,says):
    """the review x, answered: says(its test) -> right, wrong, or None"""
    known,ls,host=x;turn={'seq':seq,'to':['t'],'of':1,'review':True,'tests':[{'text':'k','answer':'1'} for _ in range(known)]+ls};es[host]['wish'].setdefault('reviews',[]).append(turn)
    return K.judge(es,turn,{'also':[None if (r:=says(t)) is None else t['answer'] if r else '-1' for t in turn['tests']]},trusted()),turn

def test_the_oldest_first_three_at_a_time_until_none_is_left():
    es=record(8,8);s=trusted();seen=[];known=[];seq=20
    while (x:=K.review(es,s,'t')):seen+=[l['again'] for l in x[1]];known.append(x[0]);answered(es,x,seq,lambda t:True);seq+=1
    assert seen==[str(k) for k in range(1,9)] and known==[0,1,0] and K.lessons(es,'t')==[]                          # of a time a test has closed; and never twice only what it was taught
    assert K.standing(es,'t')['last_right']==22 and K.review(record(8,1),s,'t')[0]==1                                # taught after the last test: one that it knows goes with them
def test_whom_it_asks():
    es=record(3,3);assert K.review(es,trusted(),'t') and K.review(es,trusted(0),'t') is None and K.review(es,trusted(),'u') is None      # not one it does not trust: they would take from it what it learned well
    es['3']['wish']['turns'].append({'seq':9,'of':1,'to':['t'],'heard':True,'tests':[{'right':False}]});x=K.review({**es,'4':es.pop('3')},trusted(),'t');assert x[:2]==(K.NEED,[])      # wrong a moment ago: first two of what it knows
def test_what_they_cannot_say_is_not_asked_for_ever():
    es=record(2,2);s=trusted();answered(es,K.review(es,s,'t'),20,lambda t:None if t.get('again')=='1' else True);assert K.review(es,s,'t') is None and [e['wish']['turns'][-1].get('not_said_again') for e in es.values()]==[20,None]
    es=record(4,1);answered(es,K.review(es,s,'t'),20,lambda t:None if 'again' not in t else True);assert K.lessons(es,'t') and K.review(es,s,'t') is None      # nor what it knows, again and again
def test_another_answer():
    es=record(3,3);(_,wrong,lived),turn=answered(es,K.review(es,trusted(),'t'),20,lambda t:t['again']!='2');assert not wrong and [x[0] for x in lived]==['parent_help','parent_error','parent_help']
    assert Q._mark_given_up(es,'t',[x['again'] for x in turn['tests'] if x['right'] is False])==[None] and es['2']['wish']['came']=='not_believed' and [e['wish']['came'] for k,e in es.items() if k!='2']==['learned']*2

@pytest.fixture(scope='module')
def taught(tmp_path_factory):
    """two lessons of rin, and nothing left to ask for"""
    d=tmp_path_factory.mktemp('end')/'data';assert cli(d,'init','--individual-id','R34')['ok'];L={l[0][0]:l for l in (DISH,CANDLE)}
    for t in L:assert cli(d,'g4-solve','--llm','off','--',t)['answer'] is None
    for _ in L:
        w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];l=L[w['text']];r=cli(d,'g4-wish-reply','--answer',l[0][1],*[x for t,a in l[1:] for x in ('--example',f'{t} = {a}')],*[x for t in w.get('also') or [] for x in ('--also',L[t][0][1] if t in L else formula(t))]);assert r['came']=='learned'
    return d,L
def copyof(d,tmp):shutil.copytree(d,tmp/'d');return tmp/'d'
def says(L,t,other=()):return '99' if t in other else L[t][0][1] if t in L else formula(t)
@posix
def test_an_individual_asks_to_the_end(taught,tmp_path):
    d=copyof(taught[0],tmp_path);L=taught[1];before=(d/'g4'/'unread.json').read_bytes();w=cli(d,'g4-wish','--teachers','rin');assert w['wish']['review'] and (d/'g4'/'unread.json').read_bytes()==before      # looking changes nothing
    w=cli(d,'g4-wish-ask','--teachers','rin');assert w['chosen_by']=='review' and cli(d,'g4-wish-ask','--teachers','rin')['wish']==w['wish']==cli(d,'g4-wish','--teachers','rin')['wish'] and set(L)&set(w['wish']['also']) and '前に教わったこと' in w['wish']['words']['ja']
    n=0
    while w['wish']:
        r=cli(d,'g4-wish-reply',*[x for t in w['wish']['also'] for x in ('--also',says(L,t))]);assert r['ok'] and r['came']=='asked_again' and all(t['right'] for t in r['tests']);w=cli(d,'g4-wish-ask','--teachers','rin');n+=1;assert n<5
    assert w['reason']=='NOTHING_TO_ASK' and Q.status(d)['lessons_asked_again']['said_the_same']==2 and Q.status(d)['came']=={'learned':2} and cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
    assert cli(d,'g4-wish-reply','--also','1')['ok'] is False                                                        # nothing waits
@posix
def test_an_individual_gives_up_what_is_said_otherwise(taught,tmp_path):
    d=copyof(taught[0],tmp_path);L=taught[1];w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];t=next(x for x in w['also'] if x in L);r=cli(d,'g4-wish-reply',*[x for y in w['also'] for x in ('--also',says(L,y,(t,)))]);assert r['contradicted']==1==r['given_up']
    assert cli(d,'g4-solve','--llm','off','--no-learn','--no-soul','--',t)['answer'] is None and cli(d,'g4-wish-ask','--teachers','rin')['wish']['text']==t and cli(d,'whole-audit')['ok']      # and it asks for it anew
@posix
def test_in_the_conversation_and_of_a_notebook(taught,tmp_path):
    d=copyof(taught[0],tmp_path);L=taught[1];e=copyof(taught[0],tmp_path/'nb');told=[]
    r=Q.talk(d,lambda p:says(L,told[-1][3:])+'こ',told.append) if Q.known(d)==['rin'] else None;assert r['took']['came']=='asked_again' and '新しく聞きたいことは、いまはありません' in told[0] and r['said'].startswith(Q.CAME['asked_again']) and not any('例' in x for x in told)
    w=cli(e,'g4-wish','--teachers','rin')['wish'];f=tmp_path/'n.json';f.write_text(json.dumps({'schema':'tukuyo.teacher_notebook/1','teacher':'rin','pages':[{'text':t,'answer':says(L,t)} for t in w['also']]},ensure_ascii=False),encoding='utf-8');r=cli(e,'g4-beg',f);assert r['came']=='asked_again' and all(x['right'] for x in r['tests'])
    assert cli(e,'g4-wish','--teachers','rin,ken')['wish'] is None                                                    # with two teachers it is what they agree on that it learned
def test_the_measuring_tool():
    import again_study as D
    assert all('part_'+k in dir(D) for k in ('end','end_cuts','goes_on')) and D.END_LIVES==210 and D.END_SEED=='r34 judge'
