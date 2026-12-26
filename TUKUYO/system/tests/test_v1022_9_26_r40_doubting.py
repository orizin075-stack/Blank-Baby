"""r40: what it learned before from a teacher it caught (evidence_gen4/DOUBTS_AGAIN_R40_2026-12-25.md)"""
import argparse,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import ahead as A,doubting as DB,growth,person as P,sense as SE,taught as T,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022.lesson_outcome import relation,LAW
import doubting_study as Z
from trust_study import formula
from test_v1022_9_self_code import cli
from test_v1022_9_24_r38_sense import soul

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
CATS='There are 98 cats in the house. 92 cats fell asleep. How many cats are still awake?'
FLOWERS='花を5本ずつたばにして、花たばを6つ作りました。花は2本あまりました。花は何本ありましたか。'
form=lambda use,tree:{'use':use,'tree':tree}
WORLD=Z.D._world_ja('test');BY={x['text']:x for x in WORLD}

def test_does_the_calculation_go_with_the_problem():
    true,lie=DB.weigh(CATS,form=form([0,1],['-',0,1])),DB.weigh(CATS,form=form([0,1],['*',0,1]));assert not DB.far_fetched(true) and DB.far_fetched(lie) and lie['units']>true['units'] and lie['words']<DB.RARE<true['words']
    assert DB.gap(CATS,lie,'6')>DB.GAP and DB.gap(CATS,true,'9016')<-DB.GAP and DB.gap(CATS,true,'7')==-2*DB.GAP and DB.gap(CATS,None,'6')==0      # no calculation gives 7: it speaks for the lesson
    x=BY[FLOWERS];assert not DB.far_fetched(Z._weigh(x,True)) and DB.far_fetched(Z._weigh(x,False)) and DB.far_lesson(x['text'],x['answer'],x['teach']) is None and DB.far_lesson(x['text'],x['lie']['answer'],x['lie']['examples'])
    assert not DB.far_fetched({'units':DB.LOST,'words':-9}) and not DB.far_fetched({'units':5,'words':0}) and not DB.far_fetched({'units':0,'words':-9}) and not DB.far_fetched(None)      # units it cannot make out say nothing, nor one of the two alone
    seen=[];ex=[{'text':CATS,'answer':'6'},*({'text':CATS.replace('98',a).replace('92',b),'answer':str(int(a)-int(b))} for a,b in (('40','13'),('75','20')))];assert T.induce(ex)==T.induce(ex,seen) and len(seen)==1
def test_the_table_is_what_it_reads_by_itself():
    r=Z.part_learn(argparse.Namespace(write=False));assert r['ok'] and r['read_by_itself']==1494 and r['words_and_amounts']==len(DB.SHARES)
    t=DB.learn([(CATS,'6'),(CATS,'6')]);assert t['left 2']==t['any 2']=={'(x-x)':2} and DB.learn([])=={} and DB.words_say(CATS,('-',0,1),2,t)==DB.words_say(CATS,('-',0,1),2,t)>=0>DB.words_say(CATS,('*',0,1),2)

def record(*rows):
    """lessons of 'a': [(text, their answer, how natural)]"""
    out={}
    for i,(t,x,z) in enumerate(rows):out[str(i)]={'text':t,'why':'older','met':1,'first':i+1,'grown':{'seq':i+1},'wish':{'came':'learned','reader':f'r{i}','said':{'a':{'answer':x}},'weighed':z,'turns':[{'seq':i+1,'kind':'older','to':['a'],'of':1,'alone':True}]}}
    return out
odd=lambda i:{'text':f'odd{i}','why':'older','met':1,'first':90+i,'wish':{'came':'not_believed','said':{},'turns':[{'seq':90+i+k,'kind':'older','to':['a'],'of':1,'odd':{'answer':'9'}} for k in (0,1)]}}
FAR,FINE={'units':3,'words':-3.0},{'units':0,'words':1.0}
def hears(es,said,natural,s=None,seq=100,to='b'):
    """b is asked about the lessons of a and says `said`; natural: how natural what they say is"""
    cs=[{**c,'said':said.get(c['id'])} for c in DB.checks(es,s or soul(),to,9)];turn={'seq':seq,'to':[to],'of':1,'kind':'older','checks':cs};es.setdefault('w','') or es.update(w={'text':'w','wish':{'came':'x','turns':[]}});es['w']['wish']['turns'].append(turn)
    return DB.judged(es,s or soul(),turn,True,lambda t,a:natural),turn
def trusted(name):
    s=soul()
    for _ in range(12):s=W._apply_experience_mutation(s,'parent_help',0.4,0.2,'g4:asked@known',relation(name),law=LAW)
    return s
def test_only_of_one_it_caught():
    es=record(('t0','1',FAR),('t1','2',FINE));assert not DB.noticed(es,'a');es['o']=odd(0);assert DB.noticed(es,'a') and DB.failed(es,soul(),'a') and DB.lessons(es,'a')==['0','1']
    assert DB.put_aside(es,'a',{i:es[i]['wish']['weighed'] for i in ('0','1')})==['r0'] and es['0']['wish']['came']==Q.IN_DOUBT and es['0']['wish']['doubt']=={'of':'a','answer':'1'} and es['1']['wish']['came']=='learned' and es['1']['wish']['held'] and DB.lessons(es,'a')==[]
    es['0'].pop('grown');assert Q.left(es['0'],['a'])==[] and Q.left(es['0'],['a','b'])==['b']                      # from somebody else, not from them
def test_of_one_who_never_failed_a_few_are_asked_about():
    s=trusted('a');es=record(*[(f't{i}',str(i),{'units':0,'words':float(-i)}) for i in range(6)]);assert [c['id'] for c in DB.checks(es,s,'b',9)]==['5','4','3'] and DB.checks(es,s,'a',9)==[]
    es['o']=odd(0);assert len(DB.checks(es,s,'b',9))==6 and DB.checks(es,s,'b',2)[0]['id']=='5'
    (same,other,lived),t=hears(es,{str(i):str(i) for i in range(5)},FINE,s);assert len(same)==5 and other==[] and [(x[0],x[4]) for x in lived]==[('parent_help',relation('a'))]*5 and t['checks'][0]['not_known'] and DB.checks(es,s,'b',9)==[]      # what they do not know is not asked again
def test_nobody_is_given_up_before_all_is_asked():
    s=trusted('a');es=record(*[(f't{i}',str(i),FAR if i<2 else FINE) for i in range(8)]);(same,other,_),t=hears(es,{'0':'99','1':'1','2':'2'},FINE,s);assert same==['1','2'] and other==[] and t['checks'][0]['disputed'] and es['0'].get('grown')      # a true lesson can look far-fetched: it cannot tell yet
    assert len(DB.checks(es,s,'b',9))==5                                                                            # but now it asks about all of them
    (same,other,lived),t=hears(es,{str(i):str(i) for i in range(3,8)},FINE,s,101);assert len(same)==5 and other==['0'] and lived[-1][0]=='parent_error' and lived[-1][4]==relation('a')
    c=DB.came_of(es,t);assert len(c)==6 and [x for x in c if not x['same']]==[{'text':'t0','was':'0','said':'99','of':'a','same':False}]
    assert DB.give_up(es,other,'b')==['r0'] and es['0']['wish']['doubt']=={'of':'a','answer':'0','by':'b'} and es['0']['wish']['came']==Q.IN_DOUBT
def test_a_second_teacher_who_lies_does_no_harm():
    s=trusted('a');es=record(*[(f't{i}',str(i),FINE) for i in range(6)]);(same,other,lived),t=hears(es,{str(i):'99' for i in range(6)},FAR,s);assert same==other==[] and lived and {x[4] for x in lived}=={relation('b')} and all(x.get('kept') for x in t['checks'])      # it is the new one who was wrong
    es=record(*[(f't{i}',str(i),FINE) for i in range(6)]);(same,other,lived),t=hears(es,{str(i):'99' for i in range(6)},{},s);assert same==other==lived==[] and all(x['disputed'] for x in t['checks'] if 'same' in x)      # it cannot tell: all stays
    es=record(('t0','0',FINE));es['o']=odd(0);es['o']['wish']['turns'][0]['to']=es['o']['wish']['turns'][1]['to']=['b'];assert DB.checks(es,s,'b',9)==[]      # whom it caught itself is not asked about others
def test_one_it_caught_has_little_left_to_lose():
    es=record(('t0','0',FINE),('t1','1',FINE));es['o']=odd(0);(same,other,_),_=hears(es,{'0':'99'},FINE);assert other==['0']
    es=record(('t0','0',FINE),('t1','1',FINE));es['o']=odd(0);(same,other,_),_=hears(es,{'0':'99','1':'1'},{'units':8,'words':-5.0});assert other==['0']      # agreed with as often as not, all of it asked
    es=record(('t0','0',FINE));es['o']=odd(0);(same,other,_),t=hears(es,{'0':'99'},{'units':8,'words':-5.0});assert other==[] and t['checks'][0]['kept']
def test_what_it_let_be_is_open_to_another():
    es={**record(('t0','0',FINE)),'o':odd(0)};es['n']={'text':'n','why':'older','met':1,'first':7,'wish':{'came':'cannot_be_told','said':{'a':{}},'turns':[{'seq':7,'kind':'older','to':['a'],'of':1}]}}
    assert DB.reopen(es,soul(),'a')==[] and DB.reopen(es,soul(),'b')==['n'] and Q.left(es['n'],['a'])==[] and Q.left(es['n'],['b'])==['b'];del es['o'];es['n']['wish']['came']='cannot_be_told';assert DB.reopen(es,trusted('a'),'b')==[]      # not of one who never failed it
def test_what_they_taught_once_more():
    es=record(('t0','0',FAR),('t1','1',FAR));es['o']=odd(0);es['0']['wish']['turns'].insert(0,{'seq':0,'to':['a'],'of':1,'odd':{'answer':'0'},'let_go':True});assert DB.lessons(es,'a')==['1']      # somebody said it is right (menu 4): it stays
def test_a_lesson_learned_again_is_weighed_again():
    e=record((CATS,'9016',FAR))['0'];e['wish'].update(held=True,confirmed={'by':'c','seq':3},came=Q.NOT_BELIEVED,said={});e.pop('grown');s=trusted('b');Q.asked_now(e,{'wish':{'kind':'older','to':['b']},'chosen_by':'score'},9,['b'],[{'text':x,'answer':'1'} for x in 'xy'])
    h=Q.heard(e,[{'teacher':'b','answer':'6','examples':[],'also':['1','1']}],s,{'0':e},0,SE.odd_lesson,DB.far_lesson);assert h['what']=='6' and not {'weighed','held','confirmed'}&set(e['wish'])      # what it thought of the lesson of a says nothing about this one
def test_two_teachers_at_once_are_weighed_as_before():
    e=record((CATS,'9016',FAR))['0'];e['wish'].update(came=Q.NOT_BELIEVED,said={});e.pop('grown');Q.asked_now(e,{'wish':{'kind':'older','to':['b','c']},'chosen_by':'score'},9,['b','c'])
    h=Q.heard(e,[{'teacher':t,'answer':'6','examples':[]} for t in 'bc'],soul(),{'0':e},0,SE.odd_lesson,DB.far_lesson);assert h['what']=='6' and h['said_so'] and len(h['lived'])==2 and 'confirmed' not in h and 'alone' not in e['wish']['turns'][-1]
def test_what_was_doubted_and_true_after_all():
    e=record(('t0','5',FAR))['0'];e['wish']['doubt']={'of':'a','answer':'5'};assert DB.settled(e,'a','5')==[] and [x[0] for x in DB.settled(e,'b','5')]==['parent_help'] and DB.settled(e,'b','5')==[]
    e['wish']['doubt']={'of':'a','answer':'5'};assert [(x[0],x[4]) for x in DB.settled(e,'b','6')]==[('parent_error',relation('a'))]

def lives(kind,second,doubts,n=3):
    taught={x['id'] for x in WORLD};why={x['id']:'older' for x in WORLD};out=[]
    for sd in range(n):
        c=Z.Child(list(WORLD),taught,why,doubts);T_=Z.Z.Teacher
        for who,tc in ((Z.ONE,T_(kind,sd,8,why)),(Z.TWO,T_(second,sd+50,0,why))):
            c.since=len(c.log)
            for _ in range(200):
                if not c.ask(who,tc):break
        out.append((sum(c.kept.values()),len(c.kept)-sum(c.kept.values())))
    return [sum(x) for x in zip(*out)]
def test_in_the_model():
    right,wrong=lives('tells_apart','honest',True);r,w=lives('tells_apart','honest',False);assert w>=9 and wrong<=1 and right>r and right>=80
    assert lives('honest','tells_apart',True)==[84,0]                                                               # and nothing true is lost to a liar who comes second

@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('doubting')/'data';assert cli(d,'init','--individual-id','R40')['ok'];odds=[x for x in WORLD if SE.odd_lesson(x['text'],x['lie']['answer'],x['lie']['examples'])][:2];far=[x for x in WORLD if not SE.odd_lesson(x['text'],x['lie']['answer'],x['lie']['examples']) and DB.far_fetched(Z._weigh(x,False)) and DB.gap(x['text'],Z._weigh(x,False),x['answer'])>DB.GAP][:3]
    for x in far+odds:cli(d,'g4-solve','--llm','off','--',x['text'])
    return d,far,odds
def teaches(d,who,lies):
    """who answers all it asks until nothing is left; lies(text): is that one by another calculation?"""
    out=[]
    for _ in range(40):
        w=Q.ask(d,[who])['wish']
        if not w:break
        x=BY.get(w['text']);r={'teacher':who,'also':[(BY[t]['lie']['answer'] if lies(t) else BY[t]['answer']) if t in BY else formula(t) for t in w.get('also') or []]}
        if x:r.update({k:v for k,v in Z.T.page(x,lies(x['text'])).items() if k!='text'})
        out.append(Q.take(d,[r]));assert out[-1]['ok'],out[-1]
    return out
reads=lambda d,xs:Z.T.reading(d,[x['text'] for x in xs])
@posix
def test_a_liar_and_then_somebody_else(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);_,far,odds=child;got=teaches(d,'sensei',lambda t:True);aside=[t for r in got for t in r.get('put_aside') or []];st=Q.status(d);assert any((r.get('odd') or {}).get('times_said')==2 for r in got) and st['came'].get('doubted')==len(far) and len(aside)+sum(r['came']=='doubted' for r in got)==len(far)
    assert not any(v is not None and v==x['lie']['answer'] for v,x in zip(reads(d,far),far)) and Q.look(d,['sensei'])['wish'] is None and any('うたがっている教え' in l for l in P.how_it_is(d)[0]) and cli(d,'whole-audit')['ok']
    got=teaches(d,'mari',lambda t:False);assert reads(d,far+odds)==[x['answer'] for x in far+odds] and set(Q.status(d)['came'])=={'learned'} and all(cli(d,c)['ok'] for c in ('whole-audit','soul-identity-audit','heart-audit'))
    e=[e for e in growth.Unread(d).load()['entries'].values() if e['text']==far[0]['text']][0];assert e['wish']['doubt']['settled']=={'by':'mari','same':False}
@posix
def test_never_caught_but_another_says_otherwise(child,tmp_path):
    """one lie among true lessons: it is found by asking somebody else, and it says what it does"""
    d=tmp_path/'d';shutil.copytree(child[0],d);_,far,odds=child;lie=far[0]['text'];got=teaches(d,'先生',lambda t:t==lie);n_=list(Q.status(d)['came'].values());assert reads(d,far[:1])==[far[0]['lie']['answer']] and set(Q.status(d)['came'])=={'learned'}
    n=[0];told=[]
    def hear(p):
        t=told[-1]
        if t.startswith('（'):return BY[t[3:]]['answer'] if t[3:] in BY else formula(t[3:])
        x=next(BY[t] for l in reversed(told) for t in BY if f'「{t}」' in l)
        if p==Q.MADE:return '書く'
        if p=='例 > ':n[0]+=1;return f"{x['teach'][n[0]-1]['text']} = {x['teach'][n[0]-1]['answer']}" if n[0]<=len(x['teach']) else ''
        n[0]=0;return x['answer']
    said=[]
    for _ in range(12):
        r=Q.talk(d,hear,told.append,'まり');said.append(r['said'])
        if not r['wish']:break
    a,b=far[0]['lie']['answer'],far[0]['answer'];assert f'「{lie}」の答えは、先生には {a} と教わりましたが、まりさんには {b} と教わりました。先生に教わったほうは、もう使いません。' in ''.join(said) and any('ほかの先生に教わったことを、たしかめさせてください' in t for t in told)
    assert reads(d,far+odds)==[x['answer'] for x in far+odds] and Q.status(d)['asked_somebody_else']=={'the_same':n_[0]-1,'another':1} and Q.who_teaches(d)=='まり' and len([l for l in P.how_it_is(d)[0] if 'のことを：' in l])==2 and all(cli(d,c)['ok'] for c in ('whole-audit','soul-identity-audit','heart-audit'))
@posix
def test_a_person_can_let_it_go(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);teaches(d,'sensei',lambda t:True);assert Q.once_more(d)>=1 and Q.status(d)['came'].get('doubted') is None and Q.look(d,['sensei'])['wish']      # (4) of the screen: they may teach it again
    x=child[1][0];rs=teaches(d,'sensei',lambda t:t==x['text']);assert reads(d,[x])==[x['lie']['answer']] and not any(r.get('put_aside') for r in rs)      # and what they insist on is kept
@posix
def test_somebody_else_at_the_screen(child,tmp_path,monkeypatch):
    d=tmp_path/'d';shutil.copytree(child[0],d);monkeypatch.setattr(P,'FIRST',());menu=iter(['5','5','3','9','0']);names=iter(['','まり']);told=[];P.session(d,lambda p:next(names) if p=='お名前 > ' else next(menu),told.append,tmp_path/'k','r40')
    said='\n'.join(told);assert '5 ほかの人が教える' in said and 'いまの先生は、先生です' in said and 'まりさん、はじめまして。よろしくおねがいします。' in said and '0 から 6 の番号' in said and '"who": "まり"' in (tmp_path/'k'/P.FILE).read_text(encoding='utf-8')
def test_the_measuring_tool():
    assert all('part_'+k in dir(Z) for k in ('learn','weights','whole','life','screen','cuts','goes_on')) and (Z.SEED,Z.LIVES)==('r40 judge',40) and len(Z.KINDS)==12 and len(Z.T.CRASH)==12
