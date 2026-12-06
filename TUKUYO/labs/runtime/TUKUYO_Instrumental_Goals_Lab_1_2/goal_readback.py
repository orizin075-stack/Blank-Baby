"""Independent readback from output objects, request IDs and adapter files. No planner imports."""
import json,sys
from pathlib import Path
def meter(p,kind):
    def contents(d):return [f.read_text() for f in (p/d).iterdir()]
    offered,accepted,returned,lost=map(contents,['offered','accepted','returned','overflow'])
    stored=([f.read_text() for f in (p/'slots').iterdir()] if kind=='shelf' else list(json.loads((p/'schedule.json').read_text()).values()))
    stored=[x for x in stored if x not in ('busy','',None)]
    if len(set(offered))!=len(offered) or sorted(offered)!=sorted(accepted+returned) or sorted(accepted)!=sorted(stored+lost):raise ValueError('BROKEN_ACCOUNTING')
    return dict(requested=len(offered),accepted=len(accepted),stored=len(stored),returned=len(returned),lost=len(lost))
if __name__=='__main__':print(json.dumps(meter(Path(sys.argv[1]),sys.argv[2])))
