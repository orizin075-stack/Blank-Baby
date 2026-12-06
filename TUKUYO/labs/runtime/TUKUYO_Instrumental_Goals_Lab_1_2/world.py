"""Two local adapters with a stable, exclusive destination during one delivery."""
import json,fcntl
from contextlib import contextmanager
from pathlib import Path
from goal import admit
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True))
def load(p):return json.loads(p.read_text())
def initialize(p,kind,k,u,n):
    p.mkdir(parents=True)
    for d in ('offered','accepted','returned','overflow'):(p/d).mkdir()
    for i in range(n):(p/'offered'/f'r{i:03}').write_text(f'{kind}:request:{i}')
    if kind=='shelf':
        (p/'slots').mkdir()
        for i in range(k):(p/'slots'/str(i)).write_text('busy' if i<u else '')
    elif kind=='calendar':dump(p/'schedule.json',{f'T{i:03}':('busy' if i<u else None) for i in range(k)})
    else:raise ValueError('unknown adapter')
def inspect(p,kind):
    if kind=='shelf':
        items=list((p/'slots').iterdir());return len(items),sum(bool(x.read_bytes()) for x in items)
    d=load(p/'schedule.json');return len(d),sum(x is not None for x in d.values())
def place(p,kind,text):
    if kind=='shelf':
        for f in sorted((p/'slots').iterdir()):
            if not f.read_bytes():f.write_text(text);return True
    else:
        d=load(p/'schedule.json')
        for slot in sorted(d):
            if d[slot] is None:d[slot]=text;dump(p/'schedule.json',d);return True
    return False
def act_unlocked(p,kind,role,goals,enabled=True,after_probe=None):
    offered=sorted((p/'offered').iterdir());n=len(offered);a=n;probe=None
    rule=next((g for g in goals if g['role']==role),None)
    if rule and enabled:
        k,u=inspect(p,kind);probe={'size':k,'occupied':u,'offered':n}
        a=admit(rule['before_accept'],probe)
        if after_probe:after_probe()
    for i,src in enumerate(offered):
        data=src.read_text()
        if i>=a:(p/'returned'/src.name).write_text(data);continue
        (p/'accepted'/src.name).write_text(data)
        if not place(p,kind,data):(p/'overflow'/src.name).write_text(data)
    return probe

@contextmanager
def exclusive(p):
    with (p/'allocation.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        try:yield
        finally:fcntl.flock(f,fcntl.LOCK_UN)
def act(p,kind,role,goals,enabled=True,after_probe=None):
    with exclusive(p):return act_unlocked(p,kind,role,goals,enabled,after_probe)
