"""r32: it asks again about what one teacher taught (evidence_gen4/SOUL_ASKS_AGAIN_R32_2026-12-23.md)"""
import json,os,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022.lesson_outcome import LAW
from test_v1022_9_self_code import cli
from test_v1022_9_10_r25_taught_forms import KITES,SARA
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def world(n):return {str(i):{'text':f'{i} dollars','why':'story','met':1,'first':i} for i in range(1,n+1)}
def life(says,asks,s=None,n=60):
    """asks of one teacher, t, who teaches at each; says(k, was it a lesson asked again) -> is it right? Returns (what went along with each ask, its record, its soul)"""
    s=s or W._default_soul({'individual_id':'MODEL'});es=world(n);out=[]
    for k in range(asks):
        p=Q.pick(es,s,['t'])
        if not p['wish']:break
        i=p['wish']['id'];e=es[i];due=K.due(es,s,'t');x=K.again(es,'t') if due==1 else None;also=[x] if x else [{'text':'x','answer':'7'}]*due
        Q.asked_now(e,p,100+k,['t'],also);h=Q.heard(e,[{'teacher':'t','answer':i,'also':[y['answer'] if says(k,'again' in y) else '-1' for y in also]}],s,es)
        gone=(Q._mark_given_up(es,'t') if h['wrong'] else [])+(Q._mark_given_up(es,'t',h['contradicted']) if h['contradicted'] else [])
        for y in es.values():
            if (y.get('wish') or {}).get('came')=='not_believed':y.pop('grown',None)
        if h['what']:e['wish']['came']='learned';e['wish']['reader']='r'+i;e['grown']={'seq':1}
        for y in Q.felt(h,'story','t',e['wish']['came']):s=W._apply_experience_mutation(s,*y,law=LAW)
        out.append({'ask':i,'also':[y.get('again','known') for y in also],'came':e['wish']['came'],'gone':gone,'standing':K.standing(es,'t')})
    return out,es,s

def test_every_second_test_is_a_lesson_the_oldest_first():
    out,es,_=life(lambda k,again:True,40);assert out[0]['also']==['known']*2                                      # first what it knows
    one=[x['also'][0] for x in out[1:] if x['also']];assert all(len(x['also'])<2 for x in out[1:]) and len(one)>=15
    assert all((a=='known')!=(b=='known') for a,b in zip(one,one[1:]))                                             # by turns
    lessons=[x for x in one if x!='known'];assert lessons==[x['ask'] for x in out][:len(lessons)] and len(set(lessons))==len(lessons)      # the oldest first, each once
    assert sum(len(x['also']) for x in out)==sum(len(x['also']) for x in life_without(40))                         # and no more questions than before
def life_without(n):
    real=K.again;K.again=lambda *x:None
    try:return life(lambda k,again:True,n)[0]
    finally:K.again=real
def test_another_answer_gives_that_lesson_up_and_no_other():
    bad=[]
    def says(k,again):
        if again and not bad and k>10:bad.append(k)
        return not (again and bad==[k])
    out,es,s=life(says,40,n=24);k=bad[0];i=out[k]['also'][0];assert out[k]['gone']==['r'+i] and out[k]['came']=='not_believed'
    assert out[k]['standing']['row']==out[k-1]['standing']['row'] and out[k]['standing']['wrong']==1             # what it knows was not wrong
    later=[x for x in out[k+1:] if x['ask']==i];assert later and later[0]['came']=='learned'                       # asked for anew when nothing new is left, and learned again
def test_the_same_again_proves_nothing_of_a_time_no_test_has_closed():
    t=lambda seq,**k:{'seq':seq,'of':1,'to':['t'],'heard':True,'alone':True,**k};known=[{'right':True},{'right':True}];e=lambda *ts,**k:{'text':'q','grown':{'seq':1},'wish':{'came':'learned','said':{'t':{'answer':'5'}},'turns':list(ts)},**k}
    es={'a':e(t(1,tests=known)),'b':e(t(2))};x=K.again(es,'t');assert x=={'text':'q','answer':'5','again':'a','verified':True}
    es['c']=e(t(3,tests=[{**x,'right':True}]));z=K.standing(es,'t');assert z['last_right']==3 and z['again'] and K.again(es,'t') is None      # of a verified time: right now, too
    es['a']['wish']['turns'][-1]['again']=3;es['d']=e(t(4,tests=[{'right':True}]));es['e']=e(t(5));x=K.again(es,'t');assert x['again']=='b' and x['verified']
    es['b']['wish']['turns'][-1]['again']=es['c']['wish']['turns'][-1]['again']=es['d']['wish']['turns'][-1]['again']=6;x=K.again(es,'t');assert x['again']=='e' and not x['verified']
    es['f']=e(t(7,tests=[{**x,'right':True}]));assert K.standing(es,'t')['last_right']==4                          # a lie said twice closes nothing
    es['g']=e(t(8,tests=[{'right':False}]));z=K.standing(es,'t');assert z['row']==0 and K.again(es,'t') is None and sorted(Q._mark_given_up(es,'t'),key=str)==[None]*3 and es['e']['wish']['came']=='not_believed'      # nor protects it
def test_one_who_tells_every_lie_twice_is_still_found_out():
    out,es,s=life(lambda k,again:k<20 or again,40);assert not [e for e in es.values() if (e.get('wish') or {}).get('came')=='learned' and e['wish']['turns'][-1]['seq']>=120] and any(x['gone'] for x in out)
def test_not_with_two_teachers():
    es={'a':{'text':'q','grown':{'seq':1},'wish':{'came':'learned','said':{'t':{'answer':'5'},'u':{'answer':'5'}},'turns':[{'seq':1,'of':2,'to':['t','u']}]}}};assert K.again(es,'t') is None

@posix
def test_an_individual_asks_again(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];told=[];now={}
    lessons={KITES[0][0]:KITES+[('Zoe had 31 kites. Yesterday Zoe tore 9 kites at the park. How many kites can Zoe fly?','22')],SARA[0][0]:SARA+[('さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。','59')]}
    for t in lessons:assert cli(d,'g4-solve','--llm','off','--',t)['answer'] is None
    for i,n in enumerate(('Kim','Zoe','Ben','Mia')):cli(d,'g4-solve','--llm','off','--',f'{n} packed {20+i} crates. Before noon {n} misplaced {3+i} crates in shed number {i+40}. {n} is proud. How many crates can {n} ship?')
    reads=lambda t:cli(d,'g4-solve','--llm','off','--no-learn','--no-soul','--',t)['answer']
    def hear(p):
        q=told[-1]
        if q.startswith('（'):t=q[3:];return now.get(t) or (lessons[t][0][1] if t in lessons else '17' if ' packed ' in t else formula(t))
        if p==Q.MADE:return '書く'                                 # r39: this one writes the examples
        if p=='> ':return 'はい'
        text=now['asked'];l=lessons.get(text)
        if p=='答え > ':now['n']=1;return l[0][1] if l else '17'
        if not l or now['n']>=len(l):return ''
        now['n']+=1;return ' = '.join(l[now['n']-1])
    def talk():
        now['asked']=Q.look(d,['先生'])['wish']['text'];told.clear();out=Q.conversation(d,hear,told.append);return out,[x[3:] for x in told if x.startswith('（')]
    first=None
    for _ in range(12):
        if first is None and any(reads(t) for t in lessons):first=next(t for t in lessons if reads(t));now[first]='99'
        out,also=talk()
        if first and first in also:break
    assert first in also and f'「{first}」の答えは、前は {lessons[first][0][1]} と教わりましたが、今は 99 でした。' in out and 'この前から' not in out and reads(first) is None
    assert Q.status(d)['lessons_asked_again']=={'said_the_same':0,'said_another':1}
    now.pop(first)
    for _ in range(12):
        talk()
        if reads(first):break
    assert reads(first)==lessons[first][0][1]
    seen=[]
    for _ in range(8):
        if not Q.look(d,['先生'])['wish']:break
        seen+=talk()[1]
    ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines()];assert [e['kind'] for e in ev if e['theme']=='g4:asked@again'][0]=='parent_error'
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']

def test_the_measuring_tool():
    import again_study as D
    assert all('part_'+k in dir(D) for k in ('model','cuts','carry')) and D.LIVES==200 and D.SEED=='r32 judge' and set(D.LOOKED)<set(D.KINDS)
