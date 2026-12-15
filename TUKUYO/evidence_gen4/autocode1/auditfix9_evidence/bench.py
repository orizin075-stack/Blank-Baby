"""Compare _replay on the same synthetic, untagged, file-backed history."""
import json, statistics, sys, time
from pathlib import Path
from tukuyo_v977 import whole_state as W
from tukuyo_v989 import temporal_identity as T
d=Path(sys.argv[1])
if not d.exists():
    (d/'state').mkdir(parents=True)
    W.event_path(d).parent.mkdir()
    ident=dict(individual_id='BENCH9',branch_id='b',lineage_id='l')
    (d/'state/integration_state.json').write_bytes(W.canon(dict(payload=ident)))
    soul=W._default_soul(ident)
    prev=W.ZERO
    kw={'law5_revision':1} if hasattr(W,'LAW5_REVISION') else {}
    with W.event_path(d).open('wb') as fp:
        for i in range(1,1201):
            kind,v,imp,theme,rel=('discovery',1,0.00001,'topic'+str(i%80),'') if i%3 else ('parent_help',.4,.2,'reading@en','parent:'+str(i%8))
            soul=W._apply_experience_mutation(soul,kind,v,imp,theme,rel,5,**kw)
            e=dict(individual_id='BENCH9',seq=i,prev_sha256=prev,kind=kind,valence=v,importance=imp,theme=theme,relation=rel,law=5,soul_sha256=W.sha_obj(soul))
            prev=e['event_sha256']=W.sha_obj(e)
            fp.write(W.canon(e)+b'\n')
    from tukuyo_common import journal
    W.legacy_event_path(d).write_bytes(W.canon(dict(events=journal.load_events(W.event_path(d)))))
    journal.migrate_boxed_json(W.legacy_event_path(d),W.event_path(d),W.event_head_path(d),'tukuyo.v1011.soul_event_head/1',W.sha_obj)
    W.soul_path(d).write_bytes(W.canon(soul)+b'\n')
times=[]
for i in range(6):
    start=time.perf_counter()
    _,_,sha,ev,tr,errs=T._replay(d)
    elapsed=time.perf_counter()-start
    assert not errs and len(tr)==len(ev)==1200,errs[:4]
    if i:times.append(elapsed)
print(json.dumps(dict(seconds=times,median=statistics.median(times),soul_sha256=sha,transitions_sha256=W.sha_obj(tr),input_sha256=W.sha_bytes(W.event_path(d).read_bytes()))))
