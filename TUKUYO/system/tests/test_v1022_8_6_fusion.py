from tukuyo_g4 import api
from tukuyo_v1022 import semantic_coverage
import pytest

@pytest.mark.parametrize('clause,expect',[('明後日、森は紙を3枚使います','11'),('あさって、森は紙を3枚使います','11'),('森は紙を多くても3枚使いました',None),('森は紙を少なくとも3枚使いました',None)])
def test_exact_stock_vs_future_and_bound(clause,expect):
 q='森は紙を11枚持っています。'+clause+'。今、森は紙を何枚持っていますか？'
 assert api.solve(q,llm='off')['answer']==expect

def test_subset_question_has_to_bind_the_same_place():
 head='There are 7 red cars and 3 blue cars in a parking lot. '
 assert semantic_coverage.inspect(head+'How many cars are in the parking lot?','10')['ok']
 assert not semantic_coverage.inspect(head+'How many cars are in the garage?','10')['ok']
