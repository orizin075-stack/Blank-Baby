"""Local acceptance tests for issues in the external 122-entry audit index."""
import base64, hashlib, json, os, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
import pytest
from test_v1019 import init
from test_g4_contamination import clean, _reading, _text, _replay
from tukuyo_common import atomic_fs as fs, journal
from tukuyo_g4 import api, choose, growth, llm
from tukuyo_v977 import whole_state as w
from tukuyo_v978 import heart_loop as h
from tukuyo_v1018 import succession
from tukuyo_v1019 import transaction as tx
from tukuyo_v1022.goals import Record

@pytest.fixture(scope='module')
def seed(tmp_path_factory):
    d=tmp_path_factory.mktemp('initial')/'r'
    init(d,'AUDITFIX4')
    return d

@pytest.fixture
def d(seed,tmp_path):
    return shutil.copytree(seed,tmp_path/'r')

def test_readonly_conflict(tmp_path,clean):
    _replay(clean,tmp_path/'one',[_reading(p,3,12,30,True) for p in ('claude','gemini')])
    d=tmp_path/'r'; assert api.solve(_text(3,12,30),data=d)['learned']
    _replay(clean,tmp_path/'two',[_reading('claude',4,8,28),_reading('chatgpt',4,8,28),_reading('gemini',4,8,28,True)])
    snap=lambda:{p.relative_to(d):p.read_bytes() for p in d.rglob('*') if p.is_file()}
    before=snap();r=api.solve(_text(4,8,28),data=d,learn=False)
    assert r['reason'].startswith('DISAGREE') and before==snap()

@pytest.mark.parametrize('different',[True,False])
def test_two_teacher_views(tmp_path,clean,monkeypatch,different):
    text=_text(4,8,28);lines=[]
    for p in ('claude','gemini'):
        for view in ('story','goal'):
            line=_reading(p,4,8,28);o=json.loads(line['text'])
            unit='orange' if different and view=='goal' else 'apple'
            for q in o['quantities']:
                if q['name']!='factor':q['unit']=unit
            o['answer_unit']=unit;line.update(text=json.dumps(o),hash=llm.request_hash(llm._kind(p,'read:'+view+':'+llm.PROMPT_VERSION),llm.system_prompt(view),'Text: '+text))
            lines.append(line)
    _replay(clean,tmp_path/'two',lines)
    monkeypatch.setattr(api,'_input_coverage',lambda *a,**k:{'recognized':True,'ok':False,'reason':'EVENT_NOT_ESTABLISHED'})
    r=api.solve(text,data=None,learn=False)
    assert len([x for x in r['readings'] if x.get('parent') and x['ok']])==4,r
    assert (r['reason']=='UNIT_DISAGREEMENT' and r['value'] is None) if different else r['value']=='9',r

def test_units_teachers():
    assert api._different_things('円','個') and api._different_things('kg/hour','km/hour')
    assert not api._different_things('km/h','km/hour')
    row=choose.choose(w._default_soul({'individual_id':'X'}),['story'],['claude','claude','gemini'])['ask']
    assert len(row)==len(set(row))==2

def test_goal_history():
    r=Record();b={}
    def take(i,k,v,imp,t='',rel=''):
        r.take(dict(seq=i,kind=k,valence=v,importance=imp,theme=t,relation=rel))
    for i,k in enumerate(['harm']*2+['support']*8):
        take(i+1,k,-1 if k=='harm' else 1,1,rel='P');b=r.goals(b)
    assert 'rely_on:P' in b
    r=Record()
    for i in (1,2):take(i,'support',1,0,rel='A');take(i+2,'learning',1,0,'math')
    assert not r.goals()
    for i in (5,6):take(i,'learning',1,1,'math')
    prior=r.goals()
    for i in (7,8):take(i,'action_feedback',-1,0,'math')
    assert 'pursue:math' in prior and 'pursue:math' in r.goals(prior)

def test_key_loss(d):
    sk,pk=w._key_paths(d);old=pk.read_bytes();sk.unlink()
    with pytest.raises(ValueError):w.sync(d)
    assert not sk.exists() and pk.read_bytes()==old

def test_storage_preflight(tmp_path):
    f=tmp_path/'state';f.write_text('before')
    row=dict(path='state',bytes=base64.b64encode(b'after').decode(),sha256=hashlib.sha256(b'after').hexdigest(),mode=0o600)
    obj=dict(schema='tukuyo.v1019.1.lineage_transaction/1',operation='test',writes=[row],outputs=[dict(row,path=str(tmp_path/'out'),sha256='bad')])
    obj['sha256']=w.sha_obj(obj)
    with pytest.raises(ValueError):tx._apply(tmp_path,obj)
    assert f.read_text()=='before' and not (tmp_path/'out').exists()

def test_modes(d):
    f=d/'extra';f.write_text('1');f.chmod(0o640);fs.atomic_write_text(f,'2')
    assert f.stat().st_mode&0o777==0o640
    @tx.transactional()
    def change(data):(data/'extra').chmod(0o600)
    change(d);assert f.stat().st_mode&0o777==0o600 and w.audit(d)['ok']

def test_unread(d):
    assert succession._fresh_child(d)==(True,[])
    growth.Unread(d).keep('test prior problem','key','other','UNKNOWN',None)
    ok,reasons=succession._fresh_child(d);assert not ok and 'UNREAD_HISTORY' in reasons

def test_feedback_and_signals(d):
    opts=[{'id':'A','signals':{'curiosity':1}},{'id':'B'}]
    for _ in range(2):
        chosen=h.choose(d,opts)['chosen'];h.feedback(d,chosen,1,1)
        with pytest.raises(ValueError,match='ALREADY_RECORDED'):h.feedback(d,chosen,1,1)
    seq=h.load(d)['seq']
    with pytest.raises(ValueError,match='NOT_FINITE'):h.choose(d,[opts[1],{'id':'C','signals':{'curiosity':float('nan')}}])
    assert h.load(d)['seq']==seq and w.load_soul(d)['update_seq']==2

def test_pending(d):
    h.load(d)
    with patch.object(h,'_append',side_effect=OSError('interrupted')),pytest.raises(OSError):h.process_experience(d,'learning',1,.7,'math',law=5)
    assert not h.audit(d)['ok']
    em=h.load(d)['emotion'];r=h.recover_pending(d)
    assert r['recovered'] and h.audit(d)['ok'] and h.load(d)['emotion']==em
    assert h.recover_pending(d) is None and len(journal.load_events(h.events_path(d)))==1

def test_pending_mismatch(d):
    h.load(d)
    with patch.object(h,'feel',side_effect=OSError('interrupted')),pytest.raises(OSError):h.process_experience(d,'learning',1,.7,'math',law=5)
    p=h.pending_path(d);note=json.loads(p.read_text());note['experience'][1:3]=[-1,.2];fs.atomic_write_json(p,note)
    assert h.recover_pending(d)['reason']=='HEART_PENDING_MISMATCH' and p.exists()
    assert not journal.load_events(h.events_path(d))

def test_cursors_and_cleanup(tmp_path):
    p=tmp_path/'j';head=tmp_path/'h';journal.append_event(p,head,{'seq':1},'test',w.sha_obj)
    opened=Path.open;flag=[]
    def hooked(self,*a,**kw):
        if self==p and a and a[0]=='rb' and not flag:flag.append(1);journal.append_event(p,head,{'seq':2},'test',w.sha_obj)
        return opened(self,*a,**kw)
    with patch.object(Path,'open',hooked):first,off=journal.read_from_offset(p,0)
    again,end=journal.read_from_offset(p,off);assert [e['seq'] for e in first+again]==[1,2] and end==p.stat().st_size
    keep=tmp_path/'legitimate.tukuyo-atomic-history.json';keep.touch()
    orphan=tmp_path/('.snapshot.tukuyo-atomic-123-'+'a'*32);orphan.touch()
    fs.cleanup_orphan_temps(tmp_path);assert keep.exists() and not orphan.exists()

def test_parallel_experiences(d):
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda i:w.experience(d,'learning',1,.7,'topic'+str(i),law=5),range(8)))
    rows=journal.load_events(w.event_path(d));assert [e['seq'] for e in rows]==list(range(1,9))
    assert len({e['theme'] for e in rows})==8 and w.load_soul(d)['update_seq']==8
    assert all(e['prev_sha256']==prev['event_sha256'] for e,prev in zip(rows[1:],rows))

def test_reader_fallback(tmp_path,monkeypatch):
    from tukuyo_g4 import reader_en,self_code as sc
    text='Rita has 19 pears, including 6 green pears. How many pears does she have?'
    good=reader_en.read(text)['spec'];bad=dict(good,ask='missing')
    store=tmp_path/sc.own.KINDS['self_code'];store.parent.mkdir(parents=True,exist_ok=True);store.touch()
    monkeypatch.setattr(sc.Store,'load',lambda self:{'entries':{'active':[dict(source=k,name=k) for k in ('invalid','valid')]}})
    monkeypatch.setattr(sc,'run_reader',lambda source,texts:([{'spec':(good if source=='valid' else bad)}],None))
    r=sc.read(tmp_path,text)
    assert r['name']=='valid' and api.evaluate(r['spec'],'self')['value']=='19'
    assert sc.static_check('def read(a,a):\n    return None') and not sc.static_check('def read(a):\n    return None')
