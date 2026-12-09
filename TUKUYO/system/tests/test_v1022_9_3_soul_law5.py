"""v1022.9.3: soul law 5 - how it takes what comes grows, it keeps a parent's record by domain, and it chooses what to
practise next (evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md).

Laws 1-4 replay to the fingerprints recorded before law 5 was written; at 0.5 each, the three variables take what
comes as law 4 does; they move as written and stay within their bounds; the choice is a deterministic function of the
soul and its counts, with its reasons; g4-choose only looks; the twins of the experiment stay the same with no
difference and replay."""
import json,os,random,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tools'))
from tukuyo_v977 import whole_state as W

KINDS=[('learning',0.5,0.4,'g4:learned_reading',''),('parent_help',0.4,0.2,'g4:reading','parent:claude'),('parent_error',-0.3,0.2,'g4:reading','parent:gemini'),
       ('honesty',0.5,0.3,'g4:withheld',''),('discovery',0.4,0.25,'g4:grew_alone',''),('self_error',-0.3,0.3,'g4:self_knowledge','self:reader_en:compare'),
       ('self_confirmed',0.2,0.15,'g4:self_knowledge','self:reader_en:compare'),('parent_help',0.3,0.15,'g4:knowledge','parent:chatgpt'),('betrayal',-0.8,0.7,'old','peer:x'),('vow',0.5,0.6,'keep','')]
# recorded with the code before law 5 (d8c9c00) and written in the pre-registration
BEFORE={1:'86ba7c0af00eaa3a8eeeb86d52ba7df6fae4855ccc7923374fbcbced0c2e7730',2:'1d37e94fd3091e40d57c31eb80697a08d469df6893357feef534eab5a9147d54',
        3:'f4b5397cdc1094afdba336b282970830956f561376e803d98f470e8c06d7b49a',4:'c1c15856d81a40af146158bbbdeb0d886c03e4a0a31a46e71e295ccf665d1bc1'}

@pytest.mark.parametrize('law',[1,2,3,4])
def test_laws_1_to_4_are_what_they_were(law):
    rnd=random.Random(42);s=W._default_soul({'individual_id':'GOLD'})
    for _ in range(400):
        k=rnd.choice(KINDS)
        if law in (1,2) and k[4].startswith('self:'):continue
        s=W._apply_experience_mutation(s,*k,law=law)
    assert W.sha_obj(s)==BEFORE[law]

def _soul():return W._default_soul({'individual_id':'T'})
def _x(s,kind,theme='g4:reading',rel='parent:claude',law=5):
    v,imp={'parent_help':(0.4,0.2),'parent_error':(-0.3,0.2),'learning':(0.5,0.4),'discovery':(0.4,0.25),'self_confirmed':(0.2,0.15),'self_error':(-0.3,0.3)}[kind]
    return W._apply_experience_mutation(s,kind,v,imp,theme,rel,law=law)

def test_at_one_half_it_takes_what_comes_as_law_4():
    a=_soul();b=_soul()
    for k in ('parent_help','parent_help','parent_error'):a=_x(a,k,law=4);b=_x(b,k,law=5)
    assert a['trust']==b['trust'] and a['core_values']['curiosity']==b['core_values']['curiosity']
    assert W.temper(_soul())=={'wariness':0.5,'novelty':0.5,'autonomy':0.5}

def test_it_keeps_a_parents_record_by_domain():
    s=_soul()
    for _ in range(20):s=_x(s,'parent_help','g4:reading@calc')
    for _ in range(20):s=_x(s,'parent_error','g4:reading@wording')
    assert W.domain_trust_record(s,'parent:claude','calc')>0.9>0.5>W.domain_trust_record(s,'parent:claude','wording')
    assert W.domain_trust_record(s,'parent:claude','story')==0.5 and 'g4:reading' in s['themes'] and not any('@' in k for k in s['themes'])

def test_the_three_variables_move_as_written_and_stay_within_bounds():
    s=_soul()
    for _ in range(10):s=_x(s,'parent_help','g4:reading@calc')
    w0=W.temper(s)['wariness'];s=_x(s,'parent_error','g4:reading@calc');assert W.temper(s)['wariness']>w0      # a trusted parent failed
    d=_soul()
    for _ in range(10):d=_x(d,'parent_error','g4:reading@calc')
    w1=W.temper(d)['wariness'];d=_x(d,'parent_help','g4:reading@calc');assert W.temper(d)['wariness']<w1      # a doubted parent was right
    n=_soul();n=_x(n,'parent_error','g4:reading@story');assert W.temper(n)['novelty']<0.5                      # new to it, and it failed
    n=_x(_soul(),'learning','g4:learned_reading','');assert W.temper(n)['novelty']>0.5
    a=_x(_soul(),'self_confirmed','g4:self_knowledge','self:calc');assert W.temper(a)['autonomy']>0.5
    a=_x(_soul(),'self_error','g4:self_knowledge','self:calc');assert W.temper(a)['autonomy']<0.5
    b=_soul()
    for _ in range(3000):b=_x(b,'learning','g4:learned_reading','')
    assert W.temper(b)['novelty']==W.TEMPER_HI
    # a failed reading weighs (0.5 + wariness) as much: a warier soul counts the same failure more
    s1=_soul();s1['temper']={'wariness':0.9,'novelty':0.5,'autonomy':0.5};s2=_soul();s2['temper']={'wariness':0.1,'novelty':0.5,'autonomy':0.5}
    assert _x(s1,'parent_error')['trust']['parent:claude']['failed']>_x(s2,'parent_error')['trust']['parent:claude']['failed']

def test_the_choice_is_deterministic_and_says_why():
    from tukuyo_g4.choose import choose
    s=_soul()
    for _ in range(15):s=_x(s,'parent_help','g4:reading@calc','parent:gemini')
    a=choose(s,['calc','wording','story'],['claude','chatgpt','gemini'],{'calc':15},{('gemini','calc'):15},{'story':3})
    b=choose(s,['calc','wording','story'],['claude','chatgpt','gemini'],{'calc':15},{('gemini','calc'):15},{'story':3})
    assert a==b and a['domain'] in ('wording','story') and len(a['ask'])==2 and set(a['scores'])=={'calc','wording','story'}
    c=choose(s,['calc'],['claude','chatgpt','gemini'])
    assert c['ask'][0]=='gemini'                                                       # in calc it trusts gemini most
    assert choose(s,['calc'],['claude','chatgpt','gemini'],domain_trust=False,temper_fixed=True)['temper']=={'wariness':0.5,'novelty':0.5,'autonomy':0.5}

def _cli(d,*a):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),*map(str,a)],
                     cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    return json.loads(p.stdout)

def test_a_child_names_the_domain_and_g4_choose_only_looks(tmp_path):
    from tukuyo_g4 import life
    d=tmp_path/'d';assert _cli(d,'init','--individual-id','LAW5-T')['ok']
    res={'answer':'14','value':'14','route':'claude+gemini','reason':None,'learned':'t1',
         'readings':[{'route':'llm_claude_story','parent':'claude','ok':True,'value':'14'},{'route':'llm_gemini_story','parent':'gemini','ok':True,'value':'14'},
                     {'route':'llm_chatgpt_story','parent':'chatgpt','ok':False,'reason':'CHECK:NUMBER_NOT_IN_TEXT'}]}
    assert [(x['kind'],x['theme']) for x in life.record(d,res)]==[('learning','g4:learned_reading'),('parent_help','g4:reading@story'),('parent_help','g4:reading@story'),('parent_error','g4:reading@story')]
    s=W.load_soul(d);assert W.domain_trust_record(s,'parent:claude','story')>0.5>W.domain_trust_record(s,'parent:chatgpt','story')
    before=sorted((p.relative_to(d).as_posix(),p.read_bytes()) for p in d.rglob('*') if p.is_file())
    c=_cli(d,'g4-choose');assert c['ok'] and c['domain']=='story' and c['ask'][0] in ('claude','gemini') and 'scores' in c
    after=sorted((p.relative_to(d).as_posix(),p.read_bytes()) for p in d.rglob('*') if p.is_file())
    assert before==after                                                               # looking changed nothing
    for cmd in ('whole-audit','soul-identity-audit','g4-audit'):assert _cli(d,cmd)['ok'],cmd

def test_the_twins_of_the_experiment():
    import twins_divergence as T
    a=T.Life(3,'C').run(30,(30,));b=T.Life(3,'C').run(30,(30,))
    assert a.marks==b.marks and a.log==b.log                                           # no difference: the same
    rel,X,P=T.world(3);n=T.Life(3,'C',T.first_experience('M-a','neg',X,P,5)).run(30,(30,));p=T.Life(3,'C',T.first_experience('M-a','pos',X,P,5)).run(30,(30,))
    assert n.marks!=p.marks
    s=W._default_soul({'individual_id':'TWIN'})
    for kind,v,imp,theme,rel_ in n.exps:s=W._apply_experience_mutation(s,kind,v,imp,theme,rel_,law=5)
    assert W.sha_obj(s)==W.sha_obj(n.soul)                                             # the life replays
    assert sorted({x for p_ in T.PARENTS for x in rel[p_].values()})==[0.6,0.8,0.95] and rel[P][X]==0.95
