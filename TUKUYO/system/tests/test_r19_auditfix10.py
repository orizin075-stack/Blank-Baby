"""English date binding, referents, source offsets and local scan isolation."""
import re
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import pytest
from tukuyo_g4 import api, check, reader, numbers as N, scoped_stock, stock_replay

@pytest.mark.parametrize('q,expected',[
 ('Yesterday, Ana had 14 stamps. Today she received 9 stamps. How many stamps does Ana have today?','23'),
 ('Lina has 24 badges. She has 8 more badges than yesterday. How many badges did she have yesterday?','16'),
 ('Lina has 24 badges. She has 8 fewer badges than yesterday. How many badges did she have yesterday?','32'),
 ('Lina has 24 badges. She had 8 badges yesterday. How many badges does she have now?','24'),
 ('Cal had 8 tokens yesterday. He used 8 tokens today. How many tokens does he have left?','0'),
 ('Cal had 8 tokens yesterday. He used 9 tokens today. How many tokens did he have yesterday?',None),
 ('Cal has 8 tokens. He has 9 more tokens than yesterday. How many tokens does he have today?',None),
 ('Yesterday, Rae had 14 postcards. How many postcards does Rae have now?',None),
 ('Miro had 10 beads. He gained 5 beads. How many beads does she have now?',None),
 ('Miro has 5 pens. She buys 2 pens and loses 1 pen. How many pens does he have now?',None),
 ('Miro had 4 pens. He bought 3 pens. How many pens does she have now?',None),
 ('Miro had 4 pens. He bought 3 pens. How many pens does Dana have now?',None),
 ('Miro had 4 pens. She bought 3 pens. How many pens does she have now?','7'),
 ('Miro has 4 pens. Dana has 3 pens. How many pens does she have now?',None),
 ('Ana had 5 keys yesterday. She sold 3 keys today. How many keys did Bea have yesterday?',None)])
def test_ownership(q,expected):
    assert api.solve(q,llm='off',learn=False)['value']==expected

def test_equal_values_do_not_license_swapped_sources():
    q='  Yesterday, Mona had 8 tokens. Today she has 8 tokens. How many tokens did she have yesterday?'
    spec=reader.read(q)['spec']
    assert api.evaluate(spec,'own')['ok']
    changed=deepcopy(spec)
    changed['ask']='delta'
    assert 'SOURCE_MISMATCH' in api.evaluate(changed,'learned')['reason']

def test_zero_delta_does_not_license_wrong_sign():
    q='Mona had 8 tokens yesterday. She received 0 tokens today. How many tokens does she have now?'
    spec=reader.read(q)['spec']
    assert api.evaluate(spec,'own')['ok']
    spec['facts'][-1]['eq']='derived = start - delta'
    assert 'SOURCE_MISMATCH' in api.evaluate(spec,'llm_story')['reason']

def test_mismatching_replay_blocks_all_routes(monkeypatch):
    q='Jay had 12 pens yesterday. He used 5 pens today. How many pens does he have now?'
    monkeypatch.setattr(stock_replay,'reference',lambda _:None)
    assert api.solve(q,llm='off',v1022={'ok':True,'value':'7'})['answer'] is None

def test_quote_index_equivalence():
    for text in ['A  a a A. 5 tokens, ５ TOKENS.', '３ 個、３ 個と a B','İıſKK','a a\na A', 'a\t2.4  2.4', 'ＡA  AbaB']:
        for span in ('a a', '5 tokens.', '２.４','3個','AB','ı','sK', '...'):
            core=re.sub(r'\s+','',span.translate(N._FW)).strip(check.SPAN_EDGES)
            pat=r'\s*'.join(re.escape(c) for c in core)
            expected=[m.span() for m in re.finditer(pat,text.translate(N._FW),re.I)] if core else []
            assert check._locate(text,span)==expected

def test_token_lists_are_private():
    @N.reuse_input_scan
    def read(q):
        original=N.find(q)
        N.find(q).clear()
        assert original==N.find(q)
        return int(original[0].value)
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(read,[str(i)+' apples' for i in range(60)]))==list(range(60))
    assert N._scan.get() is None

def test_result_is_checked_again_after_mutation():
    q='What is the greatest common divisor of 36 and 48?'
    r=api.solve(q,llm='off')
    r['readings'][0]['spec']['ask']='missing'
    assert api.solve(q,llm='off')['value']=='12'

def test_unknown_projection_is_not_a_blanket_exception():
    text='玲は鉛筆を何本か持っていました。蓮は鉛筆を9本持っていました。玲は蓮に鉛筆を6本渡しました。今、蓮は鉛筆を何本持っていますか？'
    assert api.solve(text,llm='off')['answer']=='15'
    assert api.solve(text.replace('今、蓮','今、玲'),llm='off')['answer'] is None
    spec=deepcopy(reader.read(text)['spec'])
    del spec['episodic_program']
    assert not api.evaluate(spec,'learned')['ok']

def test_quantity_roles_and_conversions():
    assert api.solve('2つの数をたすと2になります。1つは1です。もう1つの数はいくつですか。',llm='off')['value']=='1'
    assert api.solve('自転車が9台あります。車輪は全部で何個ですか。',llm='off')['value']=='18'
    from tukuyo_g4.audit_semantics import known_ok
    assert not known_ok('a bicycle has 2 wheels',2,'個/台','三輪車が9台あります。車輪は全部で何個ですか。')
    assert not known_ok('7 days in a week',7,'night','Mina reads 9 pages every hour.')
    q='A pack of 5 muffins costs 15 dollars. How much does one muffin cost?'
    r=api.solve(q,llm='off')
    assert (r['value'],r['unit'])==('3','dollar/muffin')
