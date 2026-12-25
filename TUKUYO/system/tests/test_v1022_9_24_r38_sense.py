"""r38: answers that cannot be (evidence_gen4/SENSE_R38_2026-12-25.md)"""
import os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import ahead as A,feeling as F,growth,person as P,sense as SE,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v1022.lesson_outcome import relation,LAW
from test_v1022_9_self_code import cli
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
CATS='There are 98 cats in the house. 92 cats fell asleep. How many cats are still awake?'
SISTER='お父さんは42才です。兄はお父さんより28才年下で、妹は兄より5才年下です。妹は何才ですか。'
APPLES=[('りんごが3こ、なしの木の下にもう4こりんごがありました。りんごは何こですか。','12'),('りんごが5こ、なしの木の下にもう2こりんごがありました。りんごは何こですか。','10'),('りんごが6こ、なしの木の下にもう3こりんごがありました。りんごは何こですか。','18'),('りんごが2こ、なしの木の下にもう7こりんごがありました。りんごは何こですか。','14')]
ex=lambda xs:[{'text':t,'answer':a} for t,a in xs]

def test_what_cannot_be_is_odd():
    assert SE.odd(CATS,'6') is None and SE.odd(CATS,'98') is None and SE.odd(CATS,'9016')['kind']=='left 2'
    assert SE.odd(SISTER,'9') is None and SE.odd(SISTER,'966')['seen']>=SE.ENOUGH
    assert SE.odd(CATS,'0') is None and SE.odd(CATS,None) is None and SE.odd(CATS,'決まらない') is None and SE.odd('ねこが何びきいますか。','9016') is None      # too small is never odd, nor what cannot be placed
    assert SE.odd('1箱に24本入っています。48箱では全部で何本ですか。','1152') is None and SE.odd('There are 40 boxes with 60 pencils in each box. How many pencils are there in all?','2400') is None      # large, and true
def test_what_it_has_seen_little_of_is_not_odd():
    k=SE.look(CATS,'9016')[0];assert k and SE.odd(CATS,'9016',{}) is None and SE.odd(CATS,'9016',{x:[SE.ENOUGH-1,0,'1'] for x in k}) is None and SE.odd(CATS,'9016',{x:[SE.ENOUGH,0,'1'] for x in k})
    t={'left 2':[50,2,'10']};assert SE.odd(CATS,'9016',t) is None                                                   # as high a place as it has seen
    assert SE.odd(CATS,'150',{'left 2':[50,0,'1']}) is None                                                         # higher, but not far
def test_small_numbers_are_thought_through_with_larger_ones():
    t,a=APPLES[0];assert SE.one_thing(t) and SE.odd(t,a) is None and SE.odd_lesson(t,a) is None                      # 3 and 4 apples are 12: no odd size
    z=SE.odd_lesson(t,a,ex(APPLES[1:]));assert z['amounts']==['30','40'] and z['answer']=='1200' and 'もっと大きい数（30、40）' in Q.why_odd(z)
    true=[(t,str(sum(int(n) for n in __import__('re').findall(r'\d+',t)))) for t,_ in APPLES];assert SE.odd_lesson(*true[0],ex(true[1:])) is None
    assert not SE.one_thing('りんごを3こずつ4人にくばります。りんごは何こいりますか。') and not SE.one_thing('Tom has 3 apples and 4 pears. How many apples does Tom have?') and SE.one_thing(CATS)
def test_the_table_is_what_it_reads_by_itself():
    import sense_study as Z
    r=Z.part_learn(__import__('argparse').Namespace(write=False));assert r['ok'] and r['practised']==1060 and r['practised_and_read_right']>=1050 and r['development_problems']==480
    t=SE.learn([(CATS,'6'),(CATS,'6')]);assert t['left 2']==[2,0,'3/49'] and SE.learn([])=={}

def world(*ts):return {str(i):{'text':t,'why':'older','met':1,'first':i+1} for i,t in enumerate(ts)}
def soul():
    """one that trusts t"""
    s=W._default_soul({'individual_id':'MODEL'})
    for _ in range(12):s=W._apply_experience_mutation(s,'parent_help',0.4,0.2,'g4:asked@known',relation('t'),law=LAW)
    return s
def says(es,i,answer,n,to=('t',)):
    """they teach entry i, and are right about two things it knows"""
    e=es[i];known=[{'text':x,'answer':'1'} for x in 'xy'] if len(to)==1 else [];Q.asked_now(e,{'wish':{'kind':'older','to':list(to)},'chosen_by':'score'},n,list(to),known);turn=e['wish']['turns'][-1]
    return Q.heard(e,[{'teacher':t,'answer':answer,'examples':[],'also':['1']*len(known)} for t in to],soul(),es,0,SE.odd_lesson),turn
def test_once_nobody_is_blamed_and_twice_they_insist():
    es=world(CATS,'犬が3びき','犬が4ひき');h,t=says(es,'0','9016',10);assert h['what'] is None and es['0']['wish']['came']==Q.NOT_BELIEVED and [x[0] for x in h['lived']]==['parent_help']*2 and t['odd']['answer']=='9016'
    assert A.closer(es,'t') and A.odd(es['0'],'t')==1 and '0' not in A.ready(es,'t')                                 # it looks closer, as at two answers
    es['0']['ahead']={'said':'9016','seq':11,'to':'t'};h,t=says(es,'0','9016',12)                                    # the same when it was asked ahead: no merit
    assert h['what'] is None and [x[0] for x in h['lived']]==['parent_help']*2+['parent_error']*2 and all(x[3].endswith('@odd') and x[2]>=.2 for x in h['lived'][2:]) and Q.left(es['0'],['t'],soul())==[] and Q.left(es['0'],['t','u'],soul())!=[]
    assert not any('odd' in k for k in F.glad_of([{'theme':x[3],'took':{'valence':x[1],'importance':x[2]}} for x in h['lived'][2:]])['kind'])
def test_a_true_answer_is_believed_and_a_person_can_insist():
    es=world(CATS);says(es,'0','9016',10);h,t=says(es,'0','6',11);assert h['what']=='6' and 'odd' not in t
    es=world(CATS);says(es,'0','9016',10)
    for x in es['0']['wish']['turns']:x['let_go']=True                                                              # wish.once_more: the person says it is right
    h,t=says(es,'0','9016',11);assert h['what']=='9016' and 'odd' not in t and A.odd(es['0'],'t')==0
    es=world(CATS);h,t=says(es,'0','9016',10,to=('t','u'));assert 'odd' not in t                                     # with more than one teacher they are weighed against each other, as before

@pytest.fixture(scope='module')
def child(tmp_path_factory):
    import notice_study as D
    d=tmp_path_factory.mktemp('sense')/'data';assert cli(d,'init','--individual-id','R38')['ok'];w={x['text']:x for x in D._world_ja('test') if SE.odd(x['text'],str(int(x['answer'])+9000))};w=dict(list(w.items())[:4])
    for t in w:cli(d,'g4-solve','--llm','off','--',t)
    return d,w
def talk(d,world,more,again):
    """one ask in the conversation: every answer to a wish is `more` too much; asked back, they say `again` (and then the truth)"""
    told=[];s={'more':more,'ex':[]}
    def hear(p):
        x=told[-1]
        if p==Q.MADE:return '書く'
        if p=='例 > ':return s['ex'].pop(0) if s['ex'] else ''
        if p=='> ':
            if again=='なおす':s['more']=0
            return again
        if x.startswith('（'):return str(int(world[x[3:]]['answer'])+s['more']) if x[3:] in world else formula(x[3:])
        w=next(world[t] for l in reversed(told) for t in world if f'「{t}」' in l);s['ex']=[f"{e['text']} = {int(e['answer'])+s['more']}" for e in w['teach']];return str(int(w['answer'])+s['more'])
    r=Q.talk(d,hear,told.append);return r['said'],told,r
@posix
def test_a_slip_is_put_right_at_once(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);out,told,r=talk(d,child[1],9000,'なおす');back=[t for t in told if 'このままでいいですか' in t]
    assert len(back)==1 and '変な気がします' in back[0] and '自分で読めた、にた問題' in back[0] and r['took']['came']=='learned' and 'odd' not in r['took'] and Q.status(d).get('found_odd') is None
@posix
def test_who_insists_is_not_believed(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child[0],d);out,told,r=talk(d,child[1],9000,'はい');assert r['took']['came']=='not_believed' and r['took']['odd']['times_said']==1 and 'もう一度聞くまで、覚えないでおきます' in out and not [k for k in r['took']['reached_the_soul'] if k['kind']=='parent_error']
    for _ in range(12):
        out,told,r=talk(d,child[1],9000,'はい')
        if (r['took'].get('odd') or {}).get('times_said')==2:break
    assert '2回聞いても変だと思うので' in out and [k['kind'] for k in r['took']['reached_the_soul']].count('parent_error')==2 and Q.status(d)['found_odd']['insisted_on']==1 and any('変だと思った教え' in l for l in P.how_it_is(d)[0])
    assert Q.once_more(d)>=1 and all(A.odd(e,'先生')<2 for e in growth.Unread(d).load()['entries'].values()) and all(cli(d,c)['ok'] for c in ('whole-audit','soul-identity-audit','heart-audit'))
def test_the_measuring_tool():
    import sense_study as Z
    assert all('part_'+k in dir(Z) for k in ('learn','numbers','whole','life','screen','cuts','goes_on')) and (Z.LIVES,Z.SEED)==(210,'r38 judge') and 'tells_apart' in Z.KINDS
    t=Z.Teacher('tells_apart',0,honest=0,kinds={'a':'older','b':'rate'});t.n=1;t.k='older';assert not t.answers('x','a') and t.answers('y','b') and t.answers('z',None) and not t.teaches({'id':'a','text':'x'},'older')
