from tukuyo_g4.memory import Memory,audit
def vote(d,value,parents=('claude','gemini')):
    return Memory(d).remember('Capital?', [dict(parent=p,answer=value) for p in parents])
def test_recheck(tmp_path):
    d=tmp_path
    vote(d,'Paris')
    vote(d,'Lyon')
    assert not vote(d,'Paris')
    assert not vote(d,'Paris',('claude','claude'))
    assert not Memory(d).recall('Capital?')
    assert vote(d,'Paris.')
    assert Memory(d).recall('Capital?')['answer']=='Paris'
    assert audit(d)['contested']==0
    assert not vote(d,'Rome')
    assert not Memory(d).recall('Capital?')
def test_interruption(tmp_path):
    for v in ('Paris','Lyon','Paris','Rome','Paris'):vote(tmp_path,v)
    assert not Memory(tmp_path).recall('Capital?')
    assert vote(tmp_path,'Paris')
