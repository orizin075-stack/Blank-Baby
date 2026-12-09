"""v1022.9.2: soul law 4 - the soul acts on how it takes what comes (evidence_gen4/SOUL_LAW4_2026-12-08.md).

Laws 1-3 replay exactly as before (fingerprints recorded before law 4 was written); under law 4 what a parent does
weighs by how much the child expected it, a value grows faster the larger it is, integrity and survival move, a parent
it trusted who fails it leaves one scar that heals slowly, and finishing an interrupted thought is an experience."""
import json,os,random,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from tukuyo_v977 import whole_state as W

KINDS=[('learning',0.5,0.4,'g4:learned_reading',''),('parent_help',0.4,0.2,'g4:reading','parent:claude'),('parent_error',-0.3,0.2,'g4:reading','parent:gemini'),
       ('honesty',0.5,0.3,'g4:withheld',''),('discovery',0.4,0.25,'g4:grew_alone',''),('self_error',-0.3,0.3,'g4:self_knowledge','self:reader_en:compare'),
       ('self_confirmed',0.2,0.15,'g4:self_knowledge','self:reader_en:compare'),('parent_help',0.3,0.15,'g4:knowledge','parent:chatgpt'),('betrayal',-0.8,0.7,'old','peer:x'),('vow',0.5,0.6,'keep','')]
# recorded with the code before law 4 (b36d4d2) and written in the pre-registration
BEFORE={1:'86ba7c0af00eaa3a8eeeb86d52ba7df6fae4855ccc7923374fbcbced0c2e7730',2:'1d37e94fd3091e40d57c31eb80697a08d469df6893357feef534eab5a9147d54',
        3:'f4b5397cdc1094afdba336b282970830956f561376e803d98f470e8c06d7b49a'}

def _life(law):
    rnd=random.Random(42);s=W._default_soul({'individual_id':'GOLD'})
    for _ in range(400):
        k=rnd.choice(KINDS)
        if law in (1,2) and k[4].startswith('self:'):continue
        s=W._apply_experience_mutation(s,*k,law=law)
    return s

@pytest.mark.parametrize('law',[1,2,3])
def test_laws_1_to_3_are_what_they_were(law):
    assert W.sha_obj(_life(law))==BEFORE[law]

def _soul():return W._default_soul({'individual_id':'T'})
def _do(s,n,kind,rel='parent:claude',law=4):
    for _ in range(n):s=W._apply_experience_mutation(s,kind,0.4 if kind=='parent_help' else -0.3,0.2,'g4:reading',rel,law=law)
    return s

def test_what_a_parent_does_weighs_by_what_the_child_expected():
    trusted=_do(_soul(),30,'parent_help');t=W.trust_record(trusted,'parent:claude')
    help_trusted=_do(trusted,1,'parent_help')['trust']['parent:claude']['held']-round(trusted['trust']['parent:claude']['held']*W.TRUST_MEMORY,6)
    help_new=_do(_soul(),1,'parent_help')['trust']['parent:claude']['held']
    assert t>0.9 and abs(help_trusted-(1.5-t))<1e-5 and help_new==1.0                # help from a trusted parent weighs less
    s=_do(_soul(),1,'parent_error');assert s['trust']['parent:claude']['failed']==1.0   # a failed reading from a new parent: 0.5+0.5
    # law 3 counts each the same
    assert _do(_soul(),1,'parent_help',law=3)['trust']['parent:claude']['held']==1.0

def test_a_trusted_parent_who_fails_leaves_one_scar_that_heals_slowly():
    s=_do(_soul(),40,'parent_help');t=W.trust_record(s,'parent:claude');assert t>=W.BETRAYAL_TRUST
    s=_do(s,1,'parent_error');scars=[x for x in s['scars'] if x['kind']=='betrayal']
    assert len(scars)==1 and scars[0]['relation']=='parent:claude' and scars[0]['strength']==round(t,6)
    assert len([x for x in _do(_do(s,30,'parent_help'),1,'parent_error')['scars'] if x['kind']=='betrayal'])==1   # one a parent
    healed=dict(s,scars=[]);after=W.trust_record(s,'parent:claude')
    assert W.trust_record(_do(s,20,'parent_help'),'parent:claude')-after<W.trust_record(_do(healed,20,'parent_help'),'parent:claude')-after
    # a parent never trusted that much leaves no scar; under law 3 none does
    assert not _do(_soul(),1,'parent_error')['scars'] and not _do(_do(_soul(),40,'parent_help',law=3),1,'parent_error',law=3)['scars']

def test_integrity_and_survival_move_and_temperament_shapes_growth():
    s=_soul();cv0=dict(s['core_values'])
    s=W._apply_experience_mutation(s,'honesty',0.5,0.3,'g4:withheld','',law=4);assert s['core_values']['integrity']>cv0['integrity']
    s2=W._apply_experience_mutation(_soul(),'self_error',-0.3,0.3,'g4:self_knowledge','self:reader_en:compare',law=4);assert s2['core_values']['integrity']<cv0['integrity']
    s3=W._apply_experience_mutation(_soul(),'parent_error',-0.3,0.2,'g4:reading','parent:gemini',law=4);assert s3['core_values']['survival']>cv0['survival']
    s4=W._apply_experience_mutation(_soul(),'recovered',0.4,0.3,'g4:recovered','',law=4);assert s4['core_values']['survival']>cv0['survival']
    # the same lesson moves a curious soul's curiosity by (0.5 + curiosity) times the law-2 step toward the bound
    for c in (0.3,0.6):
        a=_soul();a['core_values']['curiosity']=c
        step=W._apply_experience_mutation(a,'learning',0.5,0.4,'','',law=4)['core_values']['curiosity']-(0.5+(c-0.5)*(1-W.SETTLE))
        base=0.5+(c-0.5)*(1-W.SETTLE)
        assert abs(step-0.5*0.4*W.VALUE_RATE*(W.TEMPER+base)*(1-base))<1e-6

def _cli(d,*a):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in ('TUKUYO_CANON','TUKUYO_LLM_PROVIDER','TUKUYO_LLM_COMMAND','TUKUYO_LLM_TEACHERS','TUKUYO_G4_WITNESS'):env.pop(k,None)
    anchor=os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR')
    p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),*(['--runtime-trust-file',anchor] if anchor else []),'--data',str(d),*map(str,a)],
                     cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    return json.loads(p.stdout)

def test_a_child_lives_under_law_4_and_finishing_an_interrupted_thought_is_an_experience(tmp_path):
    from tukuyo_g4 import life,own
    d=tmp_path/'d';assert _cli(d,'init','--individual-id','LAW4-T')['ok']
    res={'answer':'14','value':'14','route':'claude+gemini','reason':None,'learned':'t1',
         'readings':[{'route':'llm_claude_story','parent':'claude','ok':True,'value':'14'},{'route':'llm_gemini_story','parent':'gemini','ok':True,'value':'14'},
                     {'route':'llm_chatgpt_story','parent':'chatgpt','ok':False,'reason':'CHECK:NUMBER_NOT_IN_TEXT'}]}
    assert [x['kind'] for x in life.record(d,res)]==['learning','parent_help','parent_help','parent_error']
    ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines() if x.strip()]
    assert {e.get('law') for e in ev if str(e.get('theme','')).startswith('g4:')}=={life.LAW}          # the current law (5 since r19)
    surv=W.load_soul(d)['core_values']['survival']
    # an episode written ahead and not lived (as if the process had stopped): the next start finishes it, then lives 'recovered'
    from tukuyo_common.atomic_fs import atomic_write_json
    seq=int(ev[-1]['seq'])
    atomic_write_json(d/'g4'/'private'/'EPISODE.json',{'schema':life.EPISODE,'individual_id':own.individual(d),'soul_seq_before':seq,
                      'experiences':[['honesty',0.5,0.3,'g4:withheld','']],'life_after':life._life(d),'resolved':[],'grown':[],'lost':[],'law':4})
    r=life.recover(d);assert r['recovered'] and r['lived_now']==1 and r['recovered_experience']
    ev=[json.loads(x) for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text().splitlines() if x.strip()]
    # the episode is finished under the law it was written with (4), and 'recovered' is lived under the current one
    assert [e['kind'] for e in ev[-2:]]==['honesty','recovered'] and ev[-2]['law']==4 and ev[-1]['law']==life.LAW and W.load_soul(d)['core_values']['survival']>surv
    assert life.recover(d) is None                                                   # nothing left to finish: nothing more
    for c in ('whole-audit','soul-identity-audit','heart-audit','g4-audit'):assert _cli(d,c)['ok'],c
