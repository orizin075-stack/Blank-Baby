import ast,copy,json
from pathlib import Path
import pytest
from tukuyo_v1023r import resilient_development as p
from tukuyo_v1023r.agent import ResearchAgent
from tukuyo_v1023r.niche import ECON
from tukuyo_v1022 import resilient_life as life,metabolism
from tukuyo_v977 import whole_state as whole
from test_v1019 import run
from test_v1019_1 import fingerprint,crash

def choose(opts):
    w={'curiosity':.4,'truthfulness':.75,'survival':.8,'integrity':.8}
    return max(opts,key=lambda o:(round(sum(w.get(k,0)*v for k,v in o['signals'].items())-.3*o['signals'].get('threat',0),6),o['id']))['id']

def observation(m,seq,x,y,kind='work',model=.99,goal='secure_energy',credit=0,reset=False):
    o={'kind':kind,'n':seq,'x':x,'y':y}
    return p.advance(m,{'seq':seq,'goal':goal,'observation':o,'credit':credit,'reset_model':reset,
        'model_prediction':model,'model_surprise':abs(y-model)>=.8,'progress':False})

def test_model_mismatch_preserves_evidence_without_temporal_anchor():
    a=ResearchAgent()
    for i in range(10):a.observe({'kind':'work','n':i,'x':0,'y':0})
    m=observation(p.memory(),1,7,0,model=.99)
    assert m['representation']=='LOCAL' and m['pending_shift'] is None
    b,act,x,reset=p.enact(a,m,'repair_prediction',5000,64,50000,{},ECON,2)
    assert not reset and b.to_compact()['n_obs']==10 and b.claim is None

def test_only_opposite_personal_hard_outcomes_request_new_epoch():
    m=observation(p.memory(),1,3,1,model=.5,credit=1400)
    m=observation(m,2,3,0,model=.99)
    assert m['pending_shift']==2
    a=ResearchAgent()
    for r in m['recent']:a.observe(r['observation'])
    b,act,x,reset=p.enact(a,m,'repair_prediction',3000,64,50000,{},ECON,3)
    assert reset and b.to_compact()['n_obs']==1
    assert b.obs[0]['y']==0
    updated=observation(m,3,1,1,'probe',model=.5,goal='repair_prediction',reset=True)
    assert updated['epoch_start']==2 and updated['revisions']==1
    assert len(updated['recent'])==3

def test_noisy_counterexamples_change_representation_without_erasing_model():
    m=observation(p.memory(),1,4,0,'probe',model=.99)
    assert m['representation']=='LAW' and m['pending_shift'] is None
    m=observation(m,2,4,0,'probe',model=.99)
    assert m['representation']=='LOCAL' and m['pending_shift'] is None

def test_inherited_work_is_provisional_not_a_personal_change_anchor():
    o={'kind':'work','n':0,'x':3,'y':1};m=p.seed_memory([o])
    assert not m['anchors'] and m['representation']=='LOCAL'
    m=observation(m,1,3,0,model=.99)
    assert m['pending_shift'] is None and m['recent'][0]['provisional']

def test_failed_input_requires_retests_and_keeps_temporal_evidence():
    m=observation(p.memory(),1,4,0,model=.5)
    m=observation(m,2,4,1,'probe',model=.5)
    assert '4' in m['blocked'] and p.local_probability(m,4)[0]<.01
    m=observation(m,3,4,1,'probe',model=.5)
    assert '4' not in m['blocked'] and p.local_probability(m,4)[0]>.8
    assert m['anchors']['4']['y']==0
    m=observation(m,4,4,1,model=.9,credit=1400)
    assert m['pending_shift']==4

def test_probe_knowledge_can_fund_work_before_global_law_is_known():
    a=ResearchAgent();o={'kind':'probe','n':0,'x':0,'y':1};a.observe(o)
    m=observation(p.memory(),1,0,1,'probe',model=.5)
    opts=p.propose(a,m,3500,64,50000,{0:0,1:0},ECON)
    assert choose(opts)=='secure_energy'
    _,act,x,reset=p.enact(a,m,'secure_energy',3500,64,50000,{0:0,1:0},ECON,2)
    assert act=='work' and x==0 and not reset

def test_last_affordable_uncertain_work_is_never_verified_knowledge():
    a=ResearchAgent();m=p.memory();opts=p.propose(a,m,900,64,50000,{},ECON)
    work=next(o for o in opts if o['id']=='secure_energy')
    assert work['reason']=='last_affordable_survival_chance'
    assert work['criterion']['expected_net_energy']<0 and work['criterion']['uncertain_action_is_not_verified_knowledge']
    assert choose(opts)=='secure_energy'
    assert p.enact(a,m,'secure_energy',900,64,50000,{},ECON,1)[1]=='work'
    assert p.enact(a,m,'secure_energy',600,64,50000,{},ECON,1)[1]=='rest'
    assert p.enact(a,m,'secure_energy',900,64,0,{},ECON,1)[1]=='rest'

def test_budget_limits_unpaid_research_when_income_is_available():
    a=ResearchAgent();o={'kind':'probe','n':0,'x':0,'y':1};a.observe(o)
    m=observation(p.memory(),1,0,1,'probe',model=.5);m['unpaid_steps']=6
    assert 'learn_rule' not in {o['id'] for o in p.propose(a,m,4000,64,50000,{},ECON)}
    assert 'learn_rule' in {o['id'] for o in p.propose(a,m,4000,64,50000,{},ECON,budget=False)}

def test_finite_memory_and_no_environment_secret_access():
    m=p.memory()
    for i in range(1,201):m=observation(m,i,i%32,i%2,'probe',model=.5)
    assert len(m['recent'])==64 and len(m['fit'])<=12 and len(m['anchors'])<=32
    tree=ast.parse((Path(__file__).resolve().parents[1]/'src/tukuyo_v1023r/resilient_development.py').read_text());imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(a.name for a in node.names)
        elif isinstance(node,ast.ImportFrom):imports.append(node.module)
    assert set(imports)=={'__future__','copy','math','agent','development'}
    for fn in (p.propose,p.enact,p.prediction):
        assert not {'seed','phase','interval','global_tick'}&set(fn.__code__.co_varnames)

def start(d,age=8,actions=True,culture=True,legacy=False):
    run(d,'init','--individual-id','RESILIENT-TEST','--blank-learning')
    args=['metabolism-init','--families','2','--seed','development-38','--reservoir','90000','--regeneration','2200',
        '--max-age',str(age),'--adaptive-goals' if legacy else '--resilient-goals','--world-change-interval','8']
    if not actions:args.append('--no-actions')
    if not culture:args.append('--no-research-culture')
    return run(d,*args)[0]

def test_real_successor_gets_only_provisional_observations_and_fresh_history(tmp_path):
    d=tmp_path/'d';start(d);run(d,'metabolism-step','--ticks','9');s=metabolism.preflight(d)
    assert s['config']['resilient_goals'] and s['successions']
    event=s['successions'][0];parent=metabolism.child(d,event['parent']);c=metabolism.child(d,event['child'])
    st=life.load(c);seed=life._seed(c)
    assert st['episode_count']==1 and not st['initial_memory']['anchors']
    assert seed['payload']['confirmed_truth'] is False and st['initial_agent']['status']!='CONFIRMED'
    assert whole._key_paths(parent)[1].read_bytes()!=whole._key_paths(c)[1].read_bytes()
    assert life.audit(c,use_memo=False)['ok'] and run(d,'whole-audit')[0]['ok']
    assert not (c/'adaptive_life').exists()

def test_previous_adaptive_policy_is_still_separate(tmp_path):
    d=tmp_path/'d';start(d,legacy=True);run(d,'metabolism-step','--ticks','2')
    s=metabolism.preflight(d);assert not s['config'].get('resilient_goals')
    c=metabolism.child(d,'R000000');assert (c/'adaptive_life/STATE.json').exists() and not (c/life.NS).exists()
    assert run(c,'adaptive-audit')[0]['ok'] and run(d,'whole-audit')[0]['ok']

@pytest.mark.parametrize('field',['prediction','model_prediction','goal'])
def test_changed_prediction_or_goal_refused_by_memo_and_full_replay(field,tmp_path):
    d=tmp_path/'d';start(d);run(d,'metabolism-step','--ticks','2');c=metabolism.child(d,'R000000')
    assert life.audit(c)['ok'];rows=life.journal(c).read_bytes().splitlines();r=json.loads(rows[0])
    r[field]='FORGED' if field=='goal' else .123456
    life.journal(c).write_bytes(whole.canon(r)+b'\n'+b'\n'.join(rows[1:])+b'\n')
    assert not life.audit(c)['ok'] and not life.audit(c,use_memo=False)['ok']
    assert not run(d,'metabolism-audit',ok=False)[0]['ok']

def test_journal_crash_rolls_back_and_prepared_commit_redoes(tmp_path):
    d=tmp_path/'d';start(d);before=fingerprint(d)
    crash(d,'resilient:after_journal','metabolism-step','--ticks','1')
    assert run(d,'metabolism-audit')[0]['tick']==0 and fingerprint(d)==before
    crash(d,'lineage:after_prepare','metabolism-step','--ticks','1')
    assert run(d,'metabolism-audit')[0]['tick']==1 and run(d,'whole-audit')[0]['ok']

def test_nested_restore_includes_new_journal_seed_and_keys(tmp_path):
    d=tmp_path/'d';start(d);run(d,'metabolism-step','--ticks','8');run(d,'realtime-start');cp=run(d,'recovery-checkpoint')[0]
    s=metabolism.preflight(d);saved={rid:(life.load(metabolism.child(d,rid)),whole._key_paths(metabolism.child(d,rid))[0].read_bytes()) for rid in s['runtimes']}
    for _ in range(3):
        run(d,'metabolism-step','--ticks','2');run(d,'recovery-restore',cp['path'],'--trust-file',d/'v1014/recovery.pub')
        assert run(d,'metabolism-audit')[0]['tick']==8 and run(d,'whole-audit')[0]['ok']
        for rid,(st,key) in saved.items():
            c=metabolism.child(d,rid);assert life.load(c)==st and whole._key_paths(c)[0].read_bytes()==key

def test_no_actions_and_no_culture_controls(tmp_path):
    d=tmp_path/'passive';start(d,age=128,actions=False);s=run(d,'metabolism-step','--ticks','24')[0]
    assert s['active_runtime_count']==0 and {e['cause'] for e in s['deaths']}=={'ENERGY'}
    assert run(d,'whole-audit')[0]['ok']
    d=tmp_path/'no-culture';start(d,culture=False);run(d,'metabolism-step','--ticks','8');s=metabolism.preflight(d)
    assert s['successions']
    for e in s['successions']:
        c=metabolism.child(d,e['child']);assert not life.seed_path(c).exists() and life.load(c)['initial_agent']['n_obs']==0

def test_mutually_exclusive_policies_fail_without_changes(tmp_path):
    d=tmp_path/'d';run(d,'init','--individual-id','POLICY-CHOICE','--blank-learning');before=fingerprint(d)
    result,_=run(d,'metabolism-init','--resilient-goals','--adaptive-goals',ok=False)
    assert 'SELECT_ONE_POLICY' in result['error'] and fingerprint(d)==before
