"""Cases created for this patch. These are regression tests, not blind holdouts."""
import copy
import pytest
from tukuyo_g4 import api, memory, scoped_stock
@pytest.mark.parametrize('text,value',[
 ('梨が7個あります。2個は小さい梨です。全部で何個ですか？','7'),
 ('梨が2個あります。7個は小さい梨です。全部で何個ですか？',None),
 ('梨が7個あります。2個は小さい桃です。全部で何個ですか？',None),
 ('梨が7個あります。明日2個買う予定です。今何個ありますか？','7'),
 ('梨が7個あります。明日2個買う予定です。明日何個ありますか？',None),
 ('梨が7個あります。2個は買いませんでした。今何個ありますか？',None),
 ('梨が7個あります。2個は買いませんでした。買った数はゼロです。今何個ありますか？','7'),
 ('小林は梨を7個持っています。佐藤は2個持っています。佐藤は何個持っていますか？','2'),
 ('小林は梨を7個持っています。佐藤は2個持っています。青木は何個持っていますか？',None),
 ('小林は梨を7個持っています。小林は2個持っています。小林は何個持っていますか？',None),
 ('りんごが7個とリンゴが2個あります。りんごは何個ありますか？',None),
 ('リンゴが7個と桃が2個あります。りんごは何個ありますか？','7'),
 ('リンゴが7個あります。2個は小さいりんごです。全部で何個ですか？','7'),
 ('太郎は梨を7個持っています。本人は2個持っています。本人は何個持っていますか？',None),
 ('梨が7個と桃が2個あります。桃は何個ありますか？','2'),
 ('梨が7個と桃が2個あります。パンは何個ありますか？',None),
 ('1個60円の梨を3個買い、250円払いました。お釣りはいくらですか？','70'),
 ('1個60円の梨を3個買い、180円払いました。お釣りはいくらですか？','0'),
 ('1個60円の梨を3個買い、100円払いました。お釣りはいくらですか？',None),
 ('1個1円の梨を1個買い、1円払いました。お釣りはいくらですか？','0'),
 ('Rita had 12 pens. She did not give away 2 pens. How many pens does she have now?',None),
 ('Rita had 12 pens. She did not give away 2 pens; none were given away. How many pens does she have now?','12'),
 ('Rita had 12 pens. She did not give away 2 pens; none were given away. How many pens does he have now?',None),
])
def test_scope(text,value):assert api.solve(text,llm='off',learn=False)['value']==value

def test_wrong_target_proof():
    text='梨が7個と桃が2個あります。桃は何個ありますか？'
    spec=copy.deepcopy(scoped_stock.read(text)['spec']);spec['ask']='a'
    assert not api.evaluate(spec,'external')['ok']

def pair(a,b):return [dict(parent='p',answer=a),dict(parent='q',answer=b)]
@pytest.mark.parametrize('a,b',[('1.5','15'),('3 mW','3 MW'),('mW','MW'),('New York','NewYork'),('North Sea','North\nSea'),('Paris','Paris？')])
def test_no_false_memory(tmp_path,a,b):
    m=memory.Memory(tmp_path)
    for left,right in [(a,b),(b,a)]:
        assert not m.remember('Question?',pair(left,right))
        assert not m.recall('Question?')
def test_legacy_key_partitions(tmp_path):
    m=memory.Memory(tmp_path);s=m.load();q='Value at 1.5?'
    s['entries'][m.key(q)]={'question':q,'answer':'blue','confirmed':1,'parents':['p','q']};m._save(s)
    assert m.recall(q)['answer']=='blue' and m.recall('Value at 15?') is None
    m.remember('Value at 15?',pair('green','green'))
    assert m.recall(q)['answer']=='blue' and m.recall('Value at 15?')['answer']=='green'
