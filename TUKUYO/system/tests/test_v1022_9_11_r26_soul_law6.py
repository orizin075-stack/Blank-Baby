"""v1022.9.11 (r26): soul law 6 - what a lesson changed reaches the soul (evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md)."""
import json,os,random,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from tukuyo_v977 import whole_state as W
from tukuyo_v1022 import lesson_outcome as O

def _soul():return W._default_soul({'individual_id':'LAW6'})
def _x(s,*k,law=6):return W._apply_experience_mutation(s,*k,law=law)
KINDS=[('learning',0.5,0.4,'g4:learned_reading',''),('learning',-.08,.1,'teacher-dialogue','planning'),('parent_help',0.4,0.2,'g4:reading@calc','parent:claude'),
       ('parent_error',-0.3,0.2,'g4:reading@calc','parent:gemini'),('parent_error',-0.3,0.2,'g4:reading@story','parent:claude'),('honesty',0.5,0.3,'g4:withheld',''),
       ('discovery',0.4,0.25,'g4:grew_alone',''),('self_error',-0.3,0.3,'g4:self_knowledge','self:lesson'),('self_confirmed',0.2,0.15,'g4:self_knowledge','self:lesson'),
       ('betrayal',-0.8,0.7,'old','peer:x'),('recovered',0.4,0.3,'g4:recovered','')]

def test_only_how_it_takes_what_comes_differs_from_law_5():
    r=random.Random(5);a=b=_soul();seen=0
    for _ in range(300):
        k=r.choice(KINDS)
        # from the same soul, one experience under each law: the same but for the three variables
        x,y=_x(a,*k,law=5),_x(a,*k);x.pop('temper',None);y.pop('temper',None);assert x==y,k
        a=_x(a,*k);seen+=1
    assert seen==300 and b==_soul()

def test_a_newborns_first_step_is_law_5s_step_and_everything_settles_back():
    for k in (('discovery',.5,.4,'x',''),('self_error',-.3,.3,'x','self:lesson'),('learning',.5,.4,'x','')):
        assert W.temper(_x(_soul(),*k))==pytest.approx(W.temper(_x(_soul(),*k,law=5)))
    s=_soul()
    for _ in range(40):s=_x(s,'learning',.5,.4,'x','')
    n=W.temper(s)['novelty'];t=_x(s,'honesty',.5,.3,'g4:withheld','');assert .5<W.temper(t)['novelty']==pytest.approx(.5+(n-.5)*(1-W.SETTLE))

def test_nothing_is_pinned_and_it_can_come_back():
    for k,name,up in ((('learning',.5,1.0,'x','t'),'novelty',True),(('self_confirmed',.2,.15,'x','self:lesson'),'autonomy',True),(('self_error',-.3,.3,'x','self:lesson'),'autonomy',False)):
        five=six=_soul()
        for _ in range(1500):five=_x(five,*k,law=5);six=_x(six,*k)
        assert W.temper(five)[name] in (W.TEMPER_LO,W.TEMPER_HI)                         # law 5 stops at the bound
        assert W.TEMPER_LO+.01<W.temper(six)[name]<W.TEMPER_HI-.01
        away=abs(W.temper(six)[name]-.5)
        for _ in range(300):six=_x(six,'honesty',.5,.3,'g4:withheld','')
        assert abs(W.temper(six)[name]-.5)<.6*away and (W.temper(six)[name]>.5)==up

def test_a_lesson_that_taught_nothing_does_not_make_it_keener_on_what_is_new():
    s=_soul();up=_x(s,'learning',.4,.8,'teacher-dialogue','t');flat=_x(s,'learning',0.,.1,'teacher-dialogue','t');down=_x(s,'learning',-.1,.1,'teacher-dialogue','t')
    assert W.temper(up)['novelty']>.5==W.temper(flat)['novelty']>W.temper(down)['novelty']

def test_law_6_is_written_replayed_and_refused_like_the_others(tmp_path):
    e={'law':6,'kind':'learning','valence':.4,'importance':.5,'theme':'x','relation':''}
    assert W._replay_experience(_soul(),e)==_x(_soul(),'learning',.4,.5,'x','')
    with pytest.raises(ValueError,match='SOUL_LAW_REVISION'):W._replay_experience(_soul(),{**e,'law5_revision':2})
    s=_soul();r=random.Random(26)
    for _ in range(400):s=_x(s,*r.choice(KINDS))
    assert W.sha_obj(s)[:16]=='ad17d1aed85f3d6c'                                          # what r26 lived must replay for good

@pytest.mark.parametrize('example,answer,says',[
    ({'expected_answer':'19個'},'19','right'),({'expected_answer':'19個'},'19人','wrong'),({'expected_answer':'1,200円'},'1200','right'),({'expected_answer':'1.5'},'15','wrong'),
    ({'expected_answer':'2.50'},'2.5','right'),({'expected_answer':'12個'},'残りは12個です','unclear'),({'expected_answer':'12個'},None,'none'),
    ({'expected_answer':None},None,'held'),({'expected_answer':None},'3','wrong'),({},'3','unclear'),({},None,'unclear'),
    ({'expected_answer':'はい','question':'xはCですか？'},'xはCです。','right'),({'expected_answer':'はい','question':'xはCですか？'},'xはCではありません。','wrong'),
    ({'expected_answer':'いいえ','question':'xはCですか？'},'xはCではありません。','right'),({'expected_answer':'はい','question':'雨は降りませんか？'},'雨は降りません。','unclear'),
    ({'expected_answer':'彩は福岡に住んでいます。','facts':[{'entity':'彩','relation':'住所','value':'福岡'}]},'福岡','right'),
    ({'expected_answer':'彩は福岡に住んでいます。','facts':[{'entity':'彩','relation':'住所','value':'仙台'}]},'仙台','unclear'),
    ({'expected_answer':'高いまま','accepted_answers':['変わらない']},'変わらない。','right'),({'expected_answer':'5','accepted_answers':7,'facts':'x'},'5','right')])
def test_an_answer_against_the_teachers(example,answer,says):assert O.compare(example,answer)==says

def test_what_a_lesson_sends_to_the_soul():
    ex=[{'expected_answer':str(i)} for i in range(10)]
    c=O.outcome(ex,['0','1','9',*[None]*7],['0','1','2','3','4','5',None,None,None,None])
    assert (c['right_before'],c['wrong_before'],c['none_before'],c['newly_right'],c['still_not'],c['lost'])==(2,1,7,4,4,0)
    assert O.experiences(c,'t')==[('self_confirmed',.2,.015,'g4:self_knowledge','self:lesson'),('learning',.18,.46,'teacher-dialogue','t')]
    c=O.outcome(ex,['x9']*0+['99']*10,['99']*10);assert [x[0] for x in O.experiences(c,'t')]==['self_error','learning'] and O.experiences(c,'t')[1][1]<0
    c=O.outcome([{}]*3,[None]*3,['1']*3);assert O.experiences(c,'t')==[('learning',0.,.1,'teacher-dialogue','t')]            # nothing to compare: nothing claimed
    assert O.relation('self:v1022')=='teacher:self:v1022' and O.relation('parent:claude')=='teacher:parent:claude' and O.relation('planning')=='planning'

def _cli(d,*a,**env_):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1',**env_}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),*map(str,a)],
                     cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    try:return json.loads(p.stdout)
    except ValueError:return {'ok':False,'rc':p.returncode,'err':p.stderr[-300:]}
def _events(d):
    p=d/'v977'/'SOUL_EVENTS.jsonl';return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()] if p.is_file() else []

def test_lessons_through_the_command_line(tmp_path):
    from realtime_life import lesson_plan
    d=tmp_path/'d';assert _cli(d,'init','--individual-id','LAW6-T')['ok'];plan=[(t,ex) for _,t,ex in lesson_plan()]
    def teach(n,**env):
        f=tmp_path/f'{n}.json';f.write_text(json.dumps({'teacher':plan[n][0],'examples':plan[n][1]},ensure_ascii=False),encoding='utf-8');return _cli(d,'dialogue-learn',f,'--teacher',plan[n][0],**env)
    a=teach(0);b=teach(45);assert a['lesson']['newly_right']==0 and b['lesson']['newly_right']==8
    # the second lesson is cut between its two experiences: nothing of it stays, and taught again it is lived once
    n=len(_events(d));assert teach(0,TUKUYO_CRASH_POINT='lesson:after_experience')['ok'] is False and _cli(d,'status')['ok'] and len(_events(d))==n
    assert teach(0)['ok'];ev=_events(d);assert [e['kind'] for e in ev[n:]]==['self_confirmed','learning']
    assert all(e['law']==O.LAW and e['origin']=='teacher' for e in ev) and [e['relation'] for e in ev if e['kind']=='learning']==['planning','social_memory','planning']
    s=W.load_soul(d);assert W.temper(s)['novelty']>.5<W.temper(s)['autonomy'] and s['attachments']['social_memory']>5*abs(s['attachments']['planning'])
    assert set(s['self_trust'])=={'lesson'}
    for c in ('whole-audit','soul-identity-audit','learning-audit'):assert _cli(d,c)['ok'],c

def test_the_measuring_tools_run():
    import twins_growing_world as G
    r=G.experiment(1,60,2001,log=lambda m:None);assert r['gate']['D1_determinism'] and W._apply_experience_mutation.__name__=='_apply_experience_mutation'
