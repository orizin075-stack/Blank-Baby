"""Four ordinary runtime checks on disposable independent copies, comparing the same inputs."""
import sys,os,json,tempfile,shutil
from pathlib import Path
from unittest.mock import patch
root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root/'src'),str(root/'tests')]
os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']=str(root.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt')
from test_v1019 import init
from tukuyo_v978 import heart_loop as h
from tukuyo_v977 import whole_state as w
from tukuyo_v1018.succession import _fresh_child
from tukuyo_g4.hindsight import Unresolved
with tempfile.TemporaryDirectory() as td:
    t=Path(td);d=t/'seed';init(d,'FIX4');h.load(d)
    def cp(name):return shutil.copytree(d,t/name)
    edges={}
    a,b=cp('ordinary'),cp('interrupted')
    h.process_experience(a,'learning',1,.7,'math',law=5)
    try:
        with patch.object(h,'_append',side_effect=OSError('incomplete event')):h.process_experience(b,'learning',1,.7,'math',law=5)
    except OSError:pass
    h.recover_pending(b)
    edges['recovered_heart_identical']=all(f(a).is_file() and f(b).is_file() and f(a).read_bytes()==f(b).read_bytes() for f in (h.state_path,h.events_path,h.event_head_path))
    c=cp('zero');before=h.load(c)['emotion']
    try:h.process_experience(c,'neutral',1,0,law=5);reason='accepted'
    except ValueError as e:reason=str(e)
    edges['law5_zero']={'reason':reason,'emotion_unchanged':h.load(c)['emotion']==before,'no_pending':not h.pending_path(c).exists()}
    c=cp('prior');Unresolved(c).keep('unsettled example','q',{'a':'3','b':'5'},'DISAGREE')
    edges['prior_disagreement']=list(_fresh_child(c))
    c=cp('loss');sk,pk=w._key_paths(c);sk.unlink();pk.unlink()
    try:w.sync(c);reason='accepted'
    except ValueError as e:reason=str(e)
    edges['signed_state_both_keys_missing']={'reason':reason,'keys_still_absent':not (sk.exists() or pk.exists())}
    print(json.dumps(edges,indent=1))
