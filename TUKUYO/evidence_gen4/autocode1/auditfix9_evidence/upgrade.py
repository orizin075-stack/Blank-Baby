"""Run from old system/ (seed), then new system/ (upgrade & restore). Only use a fresh test directory."""
import hashlib, json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_v1019 import init, run
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
from tukuyo_v989 import temporal_identity as T
from tukuyo_v1014_4.recovery import repair_soul_materialization
phase,folder=sys.argv[1:]
base=Path(folder).resolve()
d=base/'test-runtime'
if phase=='seed':
    base.mkdir()
    init(d,'F9-MIGRATE')
    for _ in range(5):
        for args in [('learning',1,1,'math',''),('discovery',-1,.25,'x',''),('discovery',1,1e-5,'y',''),
                     ('self_error',-0.3,.4,'self','self:reading'),('parent_help',.5,.2,'read@en','parent:local')]:
            H.process_experience(d,*args,law=5)
    W.sync(d)
    assert 'law5_revision' not in load_events(W.event_path(d))[-1]
    (base/'prefix').write_bytes(W.event_path(d).read_bytes())
elif phase=='upgrade':
    assert T.audit(d)['ok'] and W.audit(d)['ok']
    for args in [('discovery',1,1e-5,'math',''),('learning',-.5,.1,'test',''),('self_confirmed',1,.00001,'','self:reading')]:
        H.process_experience(d,*args,law=5)
    W.sync(d)
    assert all(e['law5_revision']==2 for e in load_events(W.event_path(d))[-3:])
    (base/'expected').write_bytes(W.soul_path(d).read_bytes())
elif phase=='restore':
    assert d.name=='test-runtime' and (base/'expected').read_bytes()==W.soul_path(d).read_bytes()
    W.soul_path(d).unlink()
    assert repair_soul_materialization(d)['repaired']
    assert W.soul_path(d).read_bytes()==(base/'expected').read_bytes()
else: raise ValueError(phase)
assert W.event_path(d).read_bytes().startswith((base/'prefix').read_bytes())
checks={cmd:run(d,cmd)[0]['ok'] for cmd in ('soul-identity-audit','whole-audit','g4-audit')}
checks['heart']=H.audit(d)['ok']
assert all(checks.values())
print(json.dumps(dict(phase=phase,events=len(load_events(W.event_path(d))),prefix_preserved=True,
                      checks=checks,sha256=hashlib.sha256(W.soul_path(d).read_bytes()).hexdigest())))
