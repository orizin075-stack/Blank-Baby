"""Run against a disposable copy of the output of upgrade.py."""
import json, os, shutil, signal, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_v1019 import run
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
root=Path(sys.argv[1]).resolve()/'test-runtime'
assert len(load_events(W.event_path(root)))==28
src="""import sys
from tukuyo_v978.heart_loop import process_experience
process_experience(sys.argv[1],'discovery',1,.00001,'small',law=5)
"""
results=[]
for point in ('soul:after_event','soul_core:mid_tmp','heart:after_soul'):
    with tempfile.TemporaryDirectory() as td:
        d=shutil.copytree(root,Path(td)/'r')
        wanted=W._apply_experience_mutation(W.load_soul(d),'discovery',1,.00001,'small',law=5)
        p=subprocess.run([sys.executable,'-B','-c',src,str(d)],env={**os.environ,'TUKUYO_CRASH_POINT':point})
        assert p.returncode==-signal.SIGKILL
        checks={cmd:run(d,cmd)[0]['ok'] for cmd in ('whole-audit','soul-identity-audit','g4-audit','whole-audit')}
        checks['heart']=H.audit(d)['ok']
        checks['exact']=W.load_soul(d)==wanted and not H.pending_path(d).exists()
        ev=load_events(W.event_path(d))
        checks['once']=len(ev)==29 and sum(h.get('soul_event_sha256')==ev[-1]['event_sha256'] for h in load_events(H.events_path(d)))==1
        assert all(checks.values()),checks
        results.append(dict(point=point,returncode=p.returncode,checks=checks))
print(json.dumps(results,indent=2))
