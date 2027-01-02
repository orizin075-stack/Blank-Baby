"""Japanese remaining inventory and explicit equal-group division."""
import pytest
from tukuyo_g4 import api
from tukuyo_v1022 import semantic_coverage as independent


@pytest.mark.parametrize('q,a',[
    ('36人を4つのグループに同じ人数ずつ分けると、1つのグループは何人ですか。','9'),
    ('２４人を３グループに均等に分けました。１グループは何人ですか。','8'),
    ('20人を5つのグループに等しく分けます。1つのグループは何人ですか。','4'),
    (' 11人を11グループに均等に分けました。1グループは何人ですか。','1'),
    ('6人を1つのグループに同じ人数ずつ分けると、1つのグループは何人ですか。','6')])
def test_equal_people_groups(q,a):
    r=api.solve(q,llm='off',learn=False)
    assert r['answer']==a and r['unit']=='人',r
    c=api._input_coverage(q,a,mine=True)
    assert c['ok'] and c['kind']=='EQUAL_PEOPLE' and c['covered_numeric_ids']==[0,1,2]
    assert not api._input_coverage(q,str(int(a)+1),mine=True)['ok']


@pytest.mark.parametrize('q',[
    '37人を4つのグループに同じ人数ずつ分けると、1つのグループは何人ですか。',
    '36人を0つのグループに同じ人数ずつ分けると、1つのグループは何人ですか。',
    '36人を4つのグループに分けると、1つのグループは何人ですか。',
    '36人を4つのグループに同じ人数ずつ分けると、2つのグループは何人ですか。',
    '36人を4つのグループに同じ人数ずつ分けると、1つのグループは何個ですか。',
    '36人を4つのグループに同じ人数ずつ分けました。3人帰りました。1つのグループは何人ですか。'])
def test_no_unearned_exact_division(q):
    assert api.solve(q,llm='off',learn=False)['answer'] is None


@pytest.mark.parametrize('word',['残り','のこり','のこりの数'])
def test_inventory_target_spelling(word):
    q='りんごが12個あります。5個食べました。'+word+'は何個ですか。'
    r=independent.inspect(q,'7')
    assert r['ok'] and r['covered_numeric_ids']==[0,1]
    assert not independent.inspect(q,'8')['ok']
    assert api.solve(q,llm='off',learn=False)['answer']=='7'


@pytest.mark.parametrize('end',['のこりは何箱ですか。','のこりは何個ですか。さらに減りました。','のこりは何個ですか。合計は何個ですか。'])
def test_unknown_or_ambiguous_inventory_goal(end):
    assert not independent.inspect('りんごが12個あります。5個食べました。'+end,'7')['ok']
