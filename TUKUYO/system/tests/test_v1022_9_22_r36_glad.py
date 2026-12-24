"""r36: what it was just glad to learn it goes on asking about, and gladness moves nothing else (evidence_gen4/GLADNESS_R36_2026-12-24.md)"""
import json,os,shutil,sys
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import feeling as F,person as P,trusting as K,wish as Q
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_v1022.lesson_outcome import LAW
from test_v1022_9_self_code import cli
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def lived(*xs):
    s,em,mem=W._default_soul({'individual_id':'MODEL'}),dict(H.AT_FIRST),[]
    for x in xs:s=W._apply_experience_mutation(s,*x,law=LAW);t=H.took(x[0],x[1],x[2],x[4],s);em=H.step(em,t);mem.append({'kind':x[0],'theme':x[3],'took':t})
    return s,em,mem
def learned(kind,about=''):return ('learning',.5,1.0,'g4:asked'+about+'@'+kind,'t')
def vain(kind):return ('learning',-.1,.1,'g4:asked@'+kind,'t')
RIGHT=('parent_help',.4,.2,'g4:asked@known','t');AGAIN=('parent_help',.4,.2,'g4:asked@again','t')
def world(**n):
    es={}
    for k,m in n.items():
        for i in range(m):es[f'{k}{i}']={'text':f'{k} {i} zzz','why':k,'met':1,'first':len(es)+1}
    return es

def test_what_it_feels_is_the_sum_of_what_is_left_of_each_experience():
    _,em,mem=lived(RIGHT,learned('story'),vain('who'),AGAIN,learned('who','/money'),RIGHT,('parent_error',-.3,.9,'g4:asked@known','t'),vain('story'))
    assert abs(sum(v for _,_,v in F.sources(mem))-em['valence'])<1e-5
    g=F.glad_of(mem);assert set(g['kind'])=={'story','who'} and g['kind']['who']>g['kind']['story']>0 and set(g['topic'])=={'money'}      # the later, the more; tests are of no kind
    a=F.glad_about(mem);assert set(a)=={'learned','right'} and F.glad_of([])=={'kind':{},'topic':{}} and F.glad_about([])=={}
    old=[{'kind':'learning','theme':'g4:asked@story','valence':.5,'importance':1.0}];assert F.glad_of(old)=={'kind':{'story':.25},'topic':{}}     # remembered from before heart law 2
def test_it_goes_on_with_what_it_was_glad_of_until_that_fades():
    _,_,mem=lived(learned('story'));s=W._default_soul({'individual_id':'MODEL'});ks=lambda:{k:{'open':3,'asked':a,'learned':l,'waited':1} for k,a,l in (('who',0,0),('story',1,1))}
    assert Q.choose(s,ks())[:2]==('who','score') and Q.choose(s,ks(),F.glad_of(mem)['kind'])[:2]==('story','glad') and Q.choose(s,ks(),{})[:2]==('who','score')
    for _ in range(6):mem+=lived(RIGHT)[2]
    assert Q.choose(s,ks(),F.glad_of(mem)['kind'])[:2]==('who','score')                                                    # other things happened since
    late=ks();late['who']['waited']=4;assert Q.choose(s,late,{'story':1.0})[:2]==('who','waited')                  # no kind is left waiting for ever
def test_only_gladness_is_called_glad():
    s=W._default_soul({'individual_id':'MODEL'});ks={k:{'open':3,'asked':1,'learned':0,'waited':1} for k in ('who','story')}
    assert Q.choose(s,ks,{'who':-.02})[:2]==('story','score')                                                      # it leaves what came to nothing: not because it is glad
    assert Q.choose(s,ks,{'who':.2,'story':-.02})[:2]==('who','score')                                             # glad of what it would have asked about anyway
    assert Q.choose(s,ks,{'story':.02})[:2]==('story','glad')
def test_it_says_why_only_when_that_is_why():
    s=W._default_soul({'individual_id':'MODEL'});es=world(who=2,story=2);p=Q.pick(es,s,['t'],glad={'kind':{'story':.2}});w=p['wish']
    assert p['chosen_by']=='glad' and w['kind']=='story' and w['glad']=={'kind':'story','how_much':.2} and 'うれしかったので' in w['words']['ja'] and 'glad' in w['words']['en']
    Q.asked_now(es[w['id']],p,5,['t']);assert es[w['id']]['wish']['turns'][-1]['glad']==w['glad'] and p['scores']['story']>p['scores']['who']
    q=Q.pick(world(who=2,story=2),s,['t']);assert q['chosen_by']=='score' and 'glad' not in q['wish'] and 'うれしかった' not in q['wish']['words']['ja']
    assert Q.because('money')[0].startswith('お金の話が好き') and Q.because()==('','')
def story(*xs):return {str(i):{'text':t,'why':'older','met':1,'first':i+1} for i,t in enumerate(xs)}
def test_it_goes_on_with_a_topic_too():
    s=W._default_soul({'individual_id':'MODEL'});es=lambda:story('りんごが1こ','りんごが2こ','犬が1ぴき','車が1だい')
    calm=Q.pick(es(),s,['t'])['wish'];assert calm['about']=='food' and Q.pick(es(),s,['t'],glad={'kind':{'older':.3},'topic':{}})['wish']==calm          # one kind only: its gladness of the kind decides nothing
    p=Q.pick(es(),s,['t'],glad={'kind':{'older':.3},'topic':{'animals':.25}});w=p['wish'];assert (w['about'],p['chosen_by'],w['glad'])==('animals','glad',{'topic':'animals','how_much':.25}) and w['words']['ja'].count('動物の話')==2 and 'うれしかったので' in w['words']['ja']
    assert 'glad' not in Q.pick(es(),s,['t'],glad={'kind':{},'topic':{'food':.25}})['wish']                         # glad of what it would have asked about anyway
    low=Q.pick(es(),s,['t'],glad={'kind':{},'topic':{'food':-.1}});assert low['wish']['about']!='food' and 'glad' not in low['wish'] and low['chosen_by']=='score'
    x=es();x['2']['wish']={'came':'no_examples','said':{'t':{}},'turns':[{'seq':9,'kind':'older','to':['t'],'of':1}]}
    for n in range(10,17):x[f'n{n}']={'text':'りんごが9こ','why':'older','met':1,'first':1,'wish':{'came':'cannot_be_told','said':{},'turns':[{'seq':n,'kind':'older','to':['t'],'of':1}]}}
    p=Q.pick(x,s,['t'],glad={'kind':{},'topic':{'food':.9}});assert p['chosen_by']=='topic_waited' and p['wish']['about']=='travel' and 'glad' not in p['wish']      # no topic is left waiting for ever
def test_without_gladness_the_order_is_the_one_of_r35():
    import random
    s=W._default_soul({'individual_id':'MODEL'});s['themes']={'g4:asked/money':{'weight':.6,'encounters':3},'g4:asked/animals':{'weight':-.3,'encounters':2}}
    for seed in range(30):
        q=random.Random(seed);es=story(*(q.choice(('りんご','犬','車','本','円','花'))+f'が{i}こ' for i in range(12)))
        for e in es.values():e['met']=q.randint(1,3);e['why']=q.choice(('older','story','who'))
        a,b=Q.pick(es,s,['t']),Q.pick(es,s,['t'],glad={'kind':{'older':0.0},'topic':{'food':0.0}});assert a['wish']==b['wish'] and a['chosen_by']==b['chosen_by']
def test_it_says_so_when_and_only_when_that_changed_what_it_asks():
    """over records of every shape, with some it reads by now: the same choice worked out without what it is glad of (the first judgement of r36 found one ask in 260 where it did not say so)"""
    import random
    changed=0;whys=set()
    for seed in range(400):
        q=random.Random(seed);es=story(*(q.choice(('りんご','犬','車','本','円','花','山田'))+f'が{i}こ' for i in range(q.randint(3,14))));n=20
        for i,e in es.items():
            e['met']=q.randint(1,2);e['why']=q.choice(('older','story','who','question'))
            if q.random()<.35:e['wish']={'came':q.choice(('no_examples','cannot_be_told','learned')),'said':{},'turns':[{'seq':(n:=n+1),'kind':e['why'],'to':['t'],'of':1}]}
            if (e.get('wish') or {}).get('came')=='learned':e['grown']={'seq':n}
        s=W._default_soul({'individual_id':'MODEL'});s['temper']={'wariness':.5,'novelty':q.choice((.1,.5,.9)),'autonomy':.5};known={e['text'] for e in es.values() if q.random()<.15}
        g={'kind':{k:q.uniform(-.1,.4) for k in q.sample(('older','story','who','question'),3)},'topic':{t:q.uniform(-.1,.4) for t in q.sample(('food','animals','travel','school','money','nature'),4)}};low={k:{x:min(0.0,v) for x,v in y.items()} for k,y in g.items()}
        a,b=Q.pick(es,s,['t'],known.__contains__,g),Q.pick(es,s,['t'],known.__contains__,low);whys.add(a.get('chosen_by'))
        if not a['wish']:assert not b['wish'];continue
        w,o=a['wish'],b['wish'];other=(w['kind'],w['about'])!=(o['kind'],o['about']);assert other==('うれしかったので' in w['words']['ja'])==('glad' in w)==(a['chosen_by']=='glad') and 'glad' not in o;changed+=other
        if other:x,=set(w['glad'])-{'how_much'};assert g[x][w['glad'][x]]>0 and w['glad'][x]==w['about' if x=='topic' else 'kind'] and w['glad'][x]!=o['about' if x=='topic' else 'kind']
        else:assert w==o                                                                                             # and else it is the choice of r35
    assert changed>60 and whys>={'glad','score','waited','topic_waited'}
def test_one_who_makes_it_glad_is_not_believed_sooner():
    import inspect
    for f in (K.due,K.again,K.review,K.judge,K.standing,Q.whom,Q.left,Q.heard,F.as_it_feels,F.need):assert 'glad' not in inspect.getsource(f) and 'valence' not in inspect.getsource(f)
    for f in (W._advance_soul,W._law5,W._law4,W.trust_record,W.temper):assert 'heart' not in inspect.getsource(f)     # the soul reads nothing of it
    es=world(who=2,story=2);s=W._default_soul({'individual_id':'MODEL'});a,b=Q.pick(es,s,['x','y','z']),Q.pick(es,s,['x','y','z'],glad={'kind':{'who':.3},'topic':{'food':.3}});assert a['wish']['to']==b['wish']['to']

@pytest.fixture(scope='module')
def glad(tmp_path_factory):
    """an individual that has just been taught to read one, by a teacher it believes"""
    d=tmp_path_factory.mktemp('glad')/'data';assert cli(d,'init','--individual-id','R36')['ok']
    for i,n in enumerate('Kim Zoe Ben Mia Leo Ida Max Eva Tim Amy'.split()):cli(d,'g4-solve','--llm','off','--',f'{n} packed {20+i} crates. Before noon {n} misplaced {3+i} crates in shed number {i+40}. {n} is proud. How many crates can {n} ship?')
    def ask():
        w=cli(d,'g4-wish-ask','--teachers','rin')['wish'];return w,cli(d,'g4-wish-reply','--answer','17',*[x for t in w.get('also') or [] for x in ('--also',formula(t))])
    for _ in range(4):ask()
    return d,ask
def memory(d):return json.loads((d/'v978'/'HEART_STATE.json').read_text(encoding='utf-8'))

@posix
def test_the_audit_knows_what_it_lived(glad,tmp_path):
    d,_=glad;h=memory(d);assert abs(sum(v for _,_,v in F.sources(h['episodic_meanings']))-h['emotion']['valence'])<1e-4 and cli(d,'heart-audit')['ok']
    def altered(name,how):
        x=tmp_path/name;shutil.copytree(d,x);h=memory(x);how(h['episodic_meanings']);(x/'v978'/'HEART_STATE.json').write_bytes(W.canon(h)+b'\n');return cli(x,'heart-audit')
    for name,how in (('theme',lambda m:m[-1].update(theme='g4:asked@pattern')),('heavy',lambda m:m[-1].update(importance=1.0)),('good',lambda m:m[-1].update(valence=.99)),('gone',lambda m:m.pop(-2)),('oldest',lambda m:m.pop(0)),('order',lambda m:m.insert(0,m.pop()))):
        r=altered(name,how);assert not r['ok'] and 'HEART_MEMORY' in r['errors'],name
@posix
def test_what_it_lost_by_itself_is_no_forgery(glad,tmp_path):
    from tukuyo_v979.deep_core import forget_surface_memory
    x=tmp_path/'x';shutil.copytree(glad[0],x);forget_surface_memory(x);assert memory(x)['episodic_meanings']==[] and cli(x,'heart-audit')['ok'] and F.glad_of(F.memories(x))=={'kind':{},'topic':{}}
@posix
def test_the_screen_says_where_it_comes_from(glad):
    d,_=glad;lines,data=P.how_it_is(d);assert any(l.startswith('うれしさの出どころ：') and '先生の答えが合っていたこと +' in l for l in lines) and data['glad_about']['right']>0
    assert 'glad_of' not in cli(d,'g4-self')['heart'] or all(v>0 for q in cli(d,'g4-self')['heart']['glad_of'].values() for v in q.values())
def test_the_measuring_tool():
    import glad_study as D
    assert all('part_'+k in dir(D) for k in ('whole','after','life','ja','goes_on','memory')) and (D.WHOLE,D.AFTER,D.SEED)==(210,200,'r36 judge 2') and D.KINDS[-1]=='sweet'
