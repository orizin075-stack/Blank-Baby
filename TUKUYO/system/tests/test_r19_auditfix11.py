"""Behaviour at the boundary between choosing, growing and reporting."""
import pytest
from tukuyo_g4 import codegen as C, self_code as S, choose, growth
from test_v1022_9_self_code import cli
Q='Anna has 4 picture books and 8 storybooks. How many books does she have in total?'
JA='1クラス28人のクラスが4クラスあります。全部で何人ですか。'

def keep(d,t,domain='number'):
    growth.Unread(d).keep(t,growth._key(t),domain,'fixture',None)

def test_transfer_and_limits():
    h=C.hypothesis(Q)
    positive=Q.replace('Anna','Ren').replace('she','he').replace('in total','in all').replace('4 ','31 ')
    negative=[Q.replace('Anna',s) for s in ('No one','Nobody','Each','Everyone','Anna and Mary','If Anna')]
    negative+=[Q.replace('has','had'),Q.replace('has','never has'),Q.replace('books does','balls does'),Q+' Extra.']
    src=C.generate(h)
    assert src==C.generate(C.hypothesis(positive))
    assert all(C.hypothesis(t) is None for t in negative)
    rows,fault=S.run_reader(src,[positive,*negative])
    from tukuyo_g4 import api
    assert not fault and api.evaluate(rows[0]['spec'],'self')['value']=='39'
    assert all(r.get('spec') is None and not r.get('error') for r in rows[1:])
    assert C.generate(C.hypothesis(JA))==C.generate(C.hypothesis(JA.replace('全部で','みんなで')))

def test_legacy_reader_stays_literal(tmp_path):
    h=C.hypothesis(Q)
    src=C.generate({**h,'pattern':h['literal']})
    assert S._outside_generated_form(dict(example=Q,source=src),Q.replace('Anna','Zoe'))
    keep(tmp_path,Q)
    store=S.Store(tmp_path)
    state=store.load()
    state['entries']['history']=[dict(seq=i,sha256=S.source_sha(src),name='auto-123',decision=dec)
                                 for i,dec in enumerate(('adopted','rolled_back'),1)]
    store.save(state)
    assert C.grow(tmp_path)['decision']=='skipped'

def test_preferred_then_fallback(tmp_path,monkeypatch):
    for _ in range(3):keep(tmp_path,Q)
    keep(tmp_path,JA,'older')
    (tmp_path/'state').mkdir()
    (tmp_path/'state/integration_state.json').touch()
    for domain in ('older','number','other'):
        monkeypatch.setattr(choose,'for_individual',lambda *a,**kw:dict(domain=domain,scores={'older':{'score':2}}))
        monkeypatch.setattr(C,'_try_candidate',lambda *a:dict(decision='refused'))
        r=C.grow(tmp_path)['selection']
        assert r['preferred']==domain and r['fallback']==(domain=='other')
        assert r['selected']==('number' if domain=='number' else 'older')

def test_no_gain_retries_only_once_after_distinct_evidence(tmp_path):
    # The built-in reader already solves these; a stale backlog must not
    # turn this into a gain, no matter how often the same examples recur.
    easy='Tom has 3 red balls and 4 blue balls. How many balls does he have altogether?'
    keep(tmp_path,easy)
    r=C.grow(tmp_path)
    assert r['reasons']==['NO_GAIN_ON_ITS_OWN_RECORD']
    keep(tmp_path,easy)
    keep(tmp_path,'unrelated')
    assert C.grow(tmp_path)['decision']=='skipped'
    keep(tmp_path,easy.replace('3 red','8 red'))
    r=C.grow(tmp_path)
    assert r['selection']['retry_of']==1 and r['reasons']==['NO_GAIN_ON_ITS_OWN_RECORD']
    keep(tmp_path,easy.replace('3 red','12 red'))
    assert C.grow(tmp_path)['decision']=='skipped'
    assert len(S.status(tmp_path)['history'])==2 and not S.status(tmp_path)['active']

@pytest.mark.parametrize('decision,reason',[('refused','NEW_WRONG_ANSWERS:1'),('rolled_back','TAKEN_BACK'),('refused','TRIAL_TIMEOUT')])
def test_no_revival(tmp_path,decision,reason):
    for text in (Q,Q.replace('Anna','Tom')):keep(tmp_path,text)
    store=S.Store(tmp_path)
    state=store.load()
    state['entries']['history']=[dict(seq=1,decision=decision,step='decide',reasons=[reason],synthesis=dict(support=1),
                                      sha256=S.source_sha(C.generate(C.hypothesis(Q))))]
    store.save(state)
    assert C.grow(tmp_path)['decision']=='skipped'

def test_explanation_and_undo(tmp_path):
    d=tmp_path/'person'
    assert cli(d,'init','--individual-id','AUTOCODE-VOICE')['ok']
    r=cli(d,'g4-solve','--llm','off','--auto-code','--',Q)
    assert r['answer'] is None and r['voice']['held_back']
    assert r['post_growth_answer']=='12' and r['post_growth_route']=='self'
    assert r['post_growth_voice']['answer']=='12 books' and not r['post_growth_voice']['held_back']
    assert '4 + 8 = 12' in r['post_growth_voice']['said']
    assert cli(d,'self-code-status')['history'][0]['synthesis']==r['self_code_growth']['selection']
    assert cli(d,'self-code-take-back')['ok']
    r=cli(d,'g4-solve','--llm','off','--auto-code','--',Q.replace('Anna','Marta'))
    assert r['answer'] is None and r['self_code_growth']['decision']=='skipped'
    assert cli(d,'whole-audit')['ok']
