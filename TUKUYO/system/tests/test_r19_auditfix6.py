from fractions import Fraction
import pytest
from tukuyo_g4 import api,check,numbers as n

@pytest.mark.parametrize('s,w',[
    ('－５０',-50),('−1万5千',-15000),('−十五円',-15),('－２割５分',-25),
    ('−四分の三',Fraction(-3,4)),('−2½',Fraction(-5,2)),('−.75',Fraction(-3,4)),
    ('-12,345.67%',Fraction('-12345.67')),('−2e-3',Fraction('-0.002')),
    ('4 / 0.5',8),('6 / -3',-2),('−6 / −3',2),('3/0,500',Fraction(3,500)),('四分の零',0),('３／４',Fraction(3,4))])
def test_values_and_source(s,w):
    text='値：'+s+'。';r=n.find(text);assert len(r)==1
    assert (r[0].value,r[0].raw,text[r[0].start:r[0].end])==(w,s.removesuffix('円'),s.removesuffix('円'))
    assert n.notation_issue(text) is None

@pytest.mark.parametrize('s,why',[
    ('3,41','MALFORMED_GROUPING'),('1,000,05','MALFORMED_GROUPING'),('１，，２','MALFORMED_GROUPING'),
    ('3.1.9','MALFORMED_DECIMAL'),('７．．３','MALFORMED_DECIMAL'),
    ('5 / 0.00','ZERO_DENOMINATOR'),('５／００','ZERO_DENOMINATOR'),('零分の七','ZERO_DENOMINATOR'),
    ('三分の七七','MALFORMED_JAPANESE_FRACTION'),('百百分の八','MALFORMED_JAPANESE_FRACTION')])
def test_no_fragment_and_routes(s,why):
    text=f'Rita has {s} pears. She buys 7 pears. How many pears now?'
    assert [x.raw for x in n.find(text)]==['7']
    assert api.solve(text,llm='off',learn=False)['reason']==why
    r=api.think(None,text,{'answer':'7','proof':{'kind':'expr'}},llm='off',learn=False)
    assert r['answer'] is None and r['reason']==why and r['uncertain'] and r['proof'] is None
    spec=dict(schema='tukuyo.g4.fpl/1',quantities=[dict(name='q',unit='pear')],ask='q',text=text,
              facts=[dict(eq='q = 7',span='7 pears')])
    assert why in check.check(spec,{'q':7})['failures']

@pytest.mark.parametrize('s,w',[('5-3/4',['5','3/4']),('5−3',['5','3']),('[1,2,3]',['1','2','3']),
    ('(3,4)',['3','4']),('[1,234]',['1','234']),('4, 8, 12',['4','8','12']),('5,000.00',['5000']),('1.5. Then 3.',['3/2','3'])])
def test_separators(s,w):
    assert n.notation_issue(s) is None and [str(v.value) for v in n.find(s)]==w
