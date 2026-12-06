import json
import pytest
from tukuyo_g4 import api,episodic_reader as er,episodic_verify as ev
from tukuyo_v1022.calibrated_reflection import summarize
from test_v1019 import run

@pytest.mark.parametrize('name,event,want',[
 ('明日香','明日香は絵本を4冊買いました','12'),
 ('葵','葵は明日絵本を4冊買いました',None),
 ('葵','葵は明日、絵本を4冊買います','8'),
 ('葵','明日、葵は絵本を4冊買うかもしれません','8'),
 ('葵','葵は絵本を4冊買ったかもしれません',None)])
def test_modal_inventory(name,event,want):
 q=f'{name}は絵本を8冊持っています。{event}。今、{name}は絵本を何冊持っていますか？'
 assert api.solve(q,llm='off')['answer']==want

def test_past_event_correct_object():
 q='凛は鉛筆を7本持っています。凛は昨日鉛筆を3本買いました。今、凛は鉛筆を何本持っていますか？'
 for p in (er.parse(q),ev.interpret(q)):
  assert p['rows'][1]['item']=='鉛筆' and p['rows'][1]['status']=='before_stock'
 assert api.solve(q.replace('持っています。','持っていました。'),llm='off')['answer'] is None

@pytest.mark.parametrize('v',['wants to sell 5 stamps','had planned to sell 5 stamps but never did'])
def test_intention(v):
 assert api.solve(f'Bea owns 11 stamps. She {v}. How many stamps does Bea have now?',llm='off')['answer']=='11'

def test_reflection_support():
 assert summarize([])['work_brier'] is None
 def row(n,y,p):return dict(seq=n,sha256=str(n),action='work',input=1,assurance={'high_assurance':p>.9},observation={'y':y},prediction=p)
 d=summarize([row(1,0,.95),row(2,0,.4),row(3,1,.95)])
 assert d['proposed_check']=='recheck_overconfident_input' and d['high_confidence_failures']==1 and [s['seq'] for s in d['support']]==[1]
 assert d['work_brier']==pytest.approx((.95**2+.4**2+.05**2)/3)

def test_signed_reflection_refuses_corrupt_record(tmp_path):
 d=tmp_path/'organism';run(d,'init','--blank-learning')
 run(d,'metabolism-init','--families',2,'--calibrated-goals','--max-age',8)
 run(d,'metabolism-step','--ticks',2)
 child=d/'v1022_ecology/runtimes/R000000'
 out=run(child,'calibrated-reflect')[0];assert out['episodes']==2 and not out['proposal_executed']
 path=child/'calibrated_life/EPISODES.jsonl';path.write_bytes(path.read_bytes()+b'{}\n')
 assert not run(child,'calibrated-reflect',ok=False)[0]['ok']

def test_day_word_inside_item_and_spoken_future():
 q='陸は明日葉を8個持っています。陸は明日葉を3個買いました。今、陸は明日葉を何個持っていますか？'
 assert api.solve(q,llm='off')['answer']=='11'
 assert api.solve(q.replace('陸は明日葉を3個買いました','あした、陸は明日葉を3個買います'),llm='off')['answer']=='8'

def test_memory_chain_and_title_precision():
 from tukuyo_v1022 import kqa
 records=[dict(id=str(i),text=t) for i,t in enumerate(['舟見館の最寄り駅は青砂駅。','青砂駅の所在地は砂原町。','舟見館の副館長は月野ケイである。'])]
 assert kqa._solve_records('舟見館の最寄り駅の所在地は？',records)['answer']=='砂原町'
 assert 'answer' not in (kqa._solve_records('舟見館の代表は？',records) or {})
 assert kqa._solve_records('舟見館の副館長は？',records)['answer']=='月野ケイ'
 assert not kqa._triples(dict(text='舟見館の所在地は未定。'))
