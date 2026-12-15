"""Capacity, fallback, attribution and false fast-path checks."""
import pytest
from tukuyo_g4 import growth as G, self_code as S, codegen as C
EN=C.REGRESSION[-1][0]
JA='1クラス28人のクラスが4クラスあります。全部で何人ですか。'

def keep(d,text):
    return G.Unread(d).keep(text,G._key(text),'other','probe',None)

@pytest.mark.parametrize('stage',['static','positive','negative'])
def test_alternative(monkeypatch,tmp_path,stage):
    keep(tmp_path,EN)
    keep(tmp_path,JA)
    first=C.generate(C.hypothesis(EN))
    check=S.static_check
    run=S.run_reader
    def precheck(src):
        if src==first and stage=='static':return ['simulated']
        return check(src)
    def probe(src,ts):
        if src==first and ((stage=='positive' and len(ts)>3) or (stage=='negative' and len(ts)==3)):return [],'simulated'
        return run(src,ts)
    monkeypatch.setattr(S,'static_check',precheck)
    monkeypatch.setattr(S,'run_reader',probe)
    monkeypatch.setattr(S,'propose',lambda *a,**kw:dict(decision='refused'))
    r=C.grow(tmp_path)
    assert r['decision']=='refused' and r['hypothesis']=='first * second'
    assert len(r['preflight_failures'])==1
    assert stage.upper() in r['preflight_failures'][0]['reason']

def test_manual_cannot_skip():
    source=C.generate(C.hypothesis(EN))
    entry=dict(source=source,example=EN)
    assert S._outside_generated_form(entry,JA)
    assert not S._outside_generated_form(entry,' '+EN.replace('45','20')+' ')
    assert not S._outside_generated_form(dict(entry,source=source+'\n'),JA)
    assert not S._outside_generated_form(dict(entry,example=JA),JA)

def test_late_bad_answer_rejected(tmp_path,monkeypatch):
    for i in range(25):keep(tmp_path,'question '+str(i))
    def trial(data,texts,candidate):
        assert len(texts)==26
        rows=[{'answer':None} for t in texts]
        rows[0]['answer']='2' if candidate else None
        rows[24]['answer']='4' if candidate else '5'
        return {'answers':rows}
    monkeypatch.setattr(S,'_solve_in_sandbox',trial)
    r=S.propose(tmp_path,'def read(text):return None','probe',tests=[dict(text='x',gold='1')])
    assert r['decision']=='refused' and r['measure']['own_changed']==1
    assert not S.status(tmp_path)['active']

def test_rollback_refresh(tmp_path,monkeypatch):
    u=G.Unread(tmp_path)
    ids=[keep(tmp_path,s) for s in (JA,EN,'other question')]
    u.grow([[ids[0],'self','112',[]],[ids[1],'self','83',[]],[ids[2],'own','7',[]]])
    monkeypatch.setattr(G,'alone',lambda d,t:('83','own',[]) if t==EN else None)
    assert G.recheck_after_removal(tmp_path)==2
    assert G.report(tmp_path)['grew']=={'own_reader':2}
    assert u.load()['entries'][ids[0]]['lost']['was']=='112'
    assert not G.recheck_after_removal(tmp_path)
