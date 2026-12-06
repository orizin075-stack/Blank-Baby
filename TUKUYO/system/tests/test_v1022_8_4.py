import json,copy
import pytest
from tukuyo_g4 import api,episodic_reader as er,episodic_verify as ev
from tukuyo_v1023r import calibrated_development as p
from tukuyo_v1023r.agent import ResearchAgent
from tukuyo_v1022 import calibrated_life as life,metabolism
from tukuyo_v977 import whole_state as whole
from test_v1019 import run
from test_v1019_1 import fingerprint,crash

@pytest.mark.parametrize('event,want',[('明日、凛は鉛筆を3本買います','7'),('明日、凛は鉛筆を3本買いました',None),('凛は鉛筆を3本買いました','10'),('凛は鉛筆を3買いました',None),('明日、凛は鉛筆を3本持っています',None)])
def test_time_and_unit(event,want):
 q='凛は鉛筆を7本持っています。'+event+'。今、凛は鉛筆を何本持っていますか？'
 assert api.solve(q,llm='off')['answer']==want
 if want is None:assert not ev.inspect(q).get('ok') or not ev.inspect(q).get('recognized')

def test_missing_state_counter():
 q='凛は鉛筆を7持っています。今、凛は鉛筆を何本持っていますか？'
 assert er.read(q)['reason']=='EPISODIC_MISSING_COUNTER'
 assert api.solve(q,llm='off')['answer'] is None

def event(m,act,y=None):
 seq=m['clock']+1;o=None if act=='rest' else {'kind':act,'x':2,'y':y,'n':seq}
 return p.advance(m,dict(goal='rest',seq=seq,observation=o,credit=0,reset_model=False,model_prediction=.5,model_surprise=False,progress=False))
def test_rest_counts_for_age_and_no_inherited_personal_anchor():
 a=ResearchAgent()
 m=p.seed_memory([dict(kind='work',x=2,y=1,n=0)])
 assert p.assurance(a,m,2,'work',False)['personal_success_seq'] is None
 m=event(m,'work',1)
 for _ in range(7):m=event(m,'rest')
 assert p.assurance(a,m,2,'work',False)['personal_success_seq']==1
 m=event(m,'rest')
 assert p.assurance(a,m,2,'work',False)['personal_success_seq'] is None
 assert p.assurance(a,m,2,'probe',False) is None

def start(d,mode='--calibrated-goals'):
 run(d,'init','--blank-learning')
 run(d,'metabolism-init','--families','2','--seed','development-38','--reservoir','90000','--regeneration','2200','--max-age','8',mode,'--world-change-interval','8')

def test_successors_checkpoint_and_replay(tmp_path):
 d=tmp_path/'data';start(d);run(d,'metabolism-step','--ticks',10);s=metabolism.preflight(d)
 assert len(s['successions'])==2
 proofs=[]
 for rid in s['runtimes']:
  c=metabolism.child(d,rid);st=life.load(c)
  assert run(c,'calibrated-audit')[0]['ok'] and st['episode_count']==st['memory']['clock']
  if rid in ('R000002','R000003'):assert life._seed(c)['payload']['confirmed_truth'] is False and not st['initial_memory']['anchors']
  proofs.extend(r['assurance'] for r in life.episodes(c,st) if r['action']=='work')
 assert proofs and all(r['origin']=='pre_action_forecast' for r in proofs)
 run(d,'realtime-start');cp=run(d,'recovery-checkpoint')[0]
 def snapshot():
  return {rid:(whole.sha_obj(life.load(metabolism.child(d,rid))),whole._key_paths(metabolism.child(d,rid))[1].read_bytes()) for rid in s['runtimes']}
 before=snapshot()
 for _ in range(2):
  run(d,'metabolism-step','--ticks',1);run(d,'recovery-restore',cp['path'],'--trust-file',d/'v1014/recovery.pub')
  assert run(d,'whole-audit')[0]['ok'] and run(d,'metabolism-audit')[0]['tick']==10 and before==snapshot()

def test_new_namespace_isolation(tmp_path):
 d=tmp_path/'old';start(d,'--resilient-goals');run(d,'metabolism-step','--ticks',2);c=metabolism.child(d,'R000000')
 assert not (c/life.NS).exists() and not run(c,'calibrated-audit',ok=False)[0]['ok']
 assert run(c,'resilient-audit')[0]['ok'] and run(d,'whole-audit')[0]['ok']

def test_crash_and_changed_explanation(tmp_path):
 d=tmp_path/'d';start(d);b=fingerprint(d);crash(d,'calibrated:after_journal','metabolism-step','--ticks',1)
 assert run(d,'metabolism-audit')[0]['tick']==0 and b==fingerprint(d)
 crash(d,'lineage:after_prepare','metabolism-step','--ticks',1)
 assert run(d,'metabolism-audit')[0]['tick']==1
 run(d,'metabolism-step','--ticks',5);c=metabolism.child(d,'R000000');path=life.journal(c)
 rows=[json.loads(l) for l in path.read_bytes().splitlines()];row=next(r for r in rows if r['action']=='work')
 row['assurance']['high_assurance']=not row['assurance']['high_assurance']
 path.write_bytes(b''.join(whole.canon(v)+b'\n' for v in rows))
 assert not run(d,'metabolism-audit',ok=False)[0]['ok']

@pytest.mark.parametrize('qualifier',['at least','at most','over','no more than'])
def test_bounds_do_not_become_exact_start(qualifier):
 q=f'Iris owns {qualifier} 4 books. She buys 3 books. How many books does Iris have now?'
 assert er.read(q)['reason']=='EPISODIC_BOUNDED_INITIAL_STOCK'
 assert ev.inspect(q)['reason']=='EPISODIC_BOUNDED_INITIAL_STOCK'
 assert api.solve(q,llm='off')['answer'] is None
