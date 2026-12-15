"""Independent checks for the 2026-12-10 audit fix."""
import json
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import pytest
from tukuyo_g4 import api,fpl,numbers,memory,life,choose,growth,check
from tukuyo_v977 import whole_state as w
from tukuyo_common.journal import migrate_boxed_json
@pytest.mark.parametrize('q,v', [('Rita has 19 pears, including 6 green pears. How many pears does she have?','19'),
 ('Rita has 19 pears. She might receive 6 pears. How many pears will she have?',None),
 ('Rita has 7 pens, including 8 blue pens. How many pens does she have?',None)])
def test_read(q,v):assert api.solve(q,llm='off',learn=False)['value']==v
@pytest.mark.parametrize('s,v',[('.75',Fraction(3,4)),('2½',Fraction(5,2)),('1.2e-3',Fraction(12,10000)),('−8,051.5%',Fraction('-8051.5')),('三兆円',3*10**12)])
def test_number(s,v):assert [x.value for x in numbers.find(s)]==[v]
@pytest.mark.parametrize('s',['m^','m^x','m^0','m^999999999999999','m//s'])
def test_unit(s):
    with pytest.raises(ValueError):fpl.parse_unit(s)
def test_train():
    assert growth._parents({'readings':[dict(route='llm_a',ok=True,value='1',parent='p')]*2})=='one'
    r=dict(answer=None,readings=[dict(route='llm_a',ok=False,parent='p',reason='CHECK:INTERNAL:ValueError')]*2)
    assert not life.experiences(r)
    for row in r['readings']:row['reason']='CHECK:NUMBER_NOT_ACCOUNTED'
    assert len([x for x in life.experiences(r) if x[0]=='parent_error'])==1
def test_store(tmp_path):
    def add(i):
        m=memory.Memory(tmp_path);m.remember('key'+str(i),[dict(parent=p,answer='Paris') for p in ('a','b')])
    with ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(add,range(10)))
    assert len(memory.Memory(tmp_path).load()['entries'])==10
def test_migration(tmp_path):
    j,h,o=[tmp_path/i for i in 'jho'];box={'events':[{'event_sha256':'old'}]};o.write_text(json.dumps(box));j.write_text('{"event_sha256":"other"}\n')
    with pytest.raises(ValueError,match='MISMATCH'):migrate_boxed_json(o,j,h,'x',w.sha_obj)
    assert not h.exists() and 'other' in j.read_text()
    j.write_text('{"event_sha256":"old"}\n');migrate_boxed_json(o,j,h,'x',w.sha_obj)
    assert json.loads(h.read_text())['count']==1
@pytest.mark.parametrize('kind,v,importance',[('self_confirmed',0,0),('parent_error',0,0),('parent_help',-1,1),('harm',0,1)])
def test_new_soul_event_boundary(tmp_path,monkeypatch,kind,v,importance):
    from tukuyo_v1019 import lifecycle
    monkeypatch.setattr(lifecycle,'require_alive',lambda d:None)
    with pytest.raises(ValueError,match='ZERO_IMPORTANCE|VALENCE_CONFLICT'):w.experience(tmp_path,kind,v,importance,law=5)
    assert not list(tmp_path.iterdir())
