import copy
import pytest
from tukuyo_g4 import scoped_stock,api,memory,growth
@pytest.mark.parametrize('q',[
 '小林は梨を6個持っています。佐藤は6個持っています。佐藤は何個持っていますか？',
 '梨が6個と桃が6個あります。桃は何個ありますか？',
 '梨が6個あります。6個は小さい梨です。全部で何個ですか？',
 'Mira has 3 pens. Three of them are green. How many pens does Mira have?'])
def test_equal_roles(q):
    s=scoped_stock.read(q)['spec'];assert api.evaluate(s,'external')['ok']
    s['ask']='a' if s['ask']=='b' else 'b'
    assert 'SCOPED_STOCK_SOURCE_MISMATCH' in api.evaluate(s,'external')['reason']
def test_tender_counterfactual():
    s=scoped_stock.read('パンを3個、1個につき60円で買いました。360円を出すとお釣りは何円ですか？')['spec']
    assert api.evaluate(s,'own')['value']=='180'
    s['facts'][-1]['eq']='change = a * b'
    r=api.evaluate(s,'external')
    assert not r['ok'] and 'SOURCE_MISMATCH' in r['reason']
@pytest.mark.parametrize('names', [('Claude',' claude '),(' ', 'p'),('P','p')])
def test_names(tmp_path,names):
    m=memory.Memory(tmp_path)
    assert m.remember('Q',[{'parent':p,'answer':'A'} for p in names]) is None
    assert growth._parents({'readings':[dict(route='llm_a',ok=True,value='1',parent=p) for p in names]})!='agreed'
