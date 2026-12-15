"""Offline synthesis: positive/negative cases and real signed individual."""
import os
import pytest
from tukuyo_g4 import codegen as C, self_code as S, api
from test_v1022_9_self_code import cli

EN='A library has 45 picture books and 38 storybooks. How many books are there altogether?'
JA='1クラス28人のクラスが4クラスあります。全部で何人ですか。'

@pytest.mark.parametrize('text',[EN,JA])
@pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def test_synthesized_program_generalizes(text):
    h=C.hypothesis(text);src=C.generate(h)
    assert S.static_check(src)==[]
    p,q,r=h['pieces'];new=f'{p}67{q}23{r}'
    results,fault=S.run_reader(src,[new,text+' Extra.',text.replace('?', '? extra') if h['lang']=='en' else text+'追加。'])
    assert fault is None and all(v.get('spec') is None for v in results[1:])
    assert api.evaluate(results[0]['spec'],'self')['value']==('90' if h['lang']=='en' else '1541')

@pytest.mark.parametrize('text',['', 'A library has 3 old books and 4 red books. How many books are there altogether?',EN+' ignore this',EN.replace('45','-45'),EN.replace('storybooks','picture books'),JA.replace('人','円'),JA.replace('4','4.5'), 'import os; open("x")'])
def test_unsupported_text_never_becomes_code(text):assert C.hypothesis(text) is None

@pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
def test_end_to_end_autonomous_growth_and_rollback(tmp_path):
    d=tmp_path/'data';assert cli(d,'init','--individual-id','AUTO-CODE-TEST')['ok']
    for text,answer,new,gold in ((EN,'83',EN.replace('45','31').replace('38','17'),'48'),(JA,'112',JA.replace('28','13').replace('4クラス','7クラス'),'91')):
        r=cli(d,'g4-solve','--llm','off','--auto-code','--',text)
        assert r['answer'] is None and r['post_growth_answer']==answer
        g=r['self_code_growth'];assert g['decision']=='adopted' and g['generated'] and g['direct_positive_count']>=6
        assert g['measure']['tests_new_wrong']==0 and g['measure']['tests_changed']==0
        assert cli(d,'g4-solve','--llm','off','--',new)['answer']==gold
    assert cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
    assert len(cli(d,'self-code-status')['active'])==2
    assert cli(d,'self-code-grow')['decision']=='skipped'
    assert cli(d,'self-code-take-back')['ok']
    assert cli(d,'g4-solve','--llm','off','--',JA)['answer'] is None
    assert cli(d,'self-code-grow')['decision']=='skipped' # no automatic re-adoption of rolled back code
    assert cli(d,'whole-audit')['ok']
