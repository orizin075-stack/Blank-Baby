"""Black-box inquiry planner: no fixture names, service code, future observations, or outcomes."""
from itertools import product,combinations
C=tuple(product((0,1),repeat=3))
def key(c):return ''.join(map(str,c))
def edges():return [(a,b) for a in C for b in C if a<b and sum(x!=y for x,y in zip(a,b))==1]
def monotone(bits):
    return all(bits[C.index(a)]<=bits[C.index(b)] for a,b in edges())
# 1 = late. Monotonicity is only a proposal heuristic, never a proof rule.
PRIOR=tuple(row for row in product((0,1),repeat=8) if monotone(row))
def choose(obs,permitted):
    unknown=[(a,b) for a,b in edges() if a in permitted and b in permitted and (a not in obs or b not in obs)]
    if not unknown:return None
    possible=[row for row in PRIOR if all(row[C.index(c)]==y for c,y in obs.items())]
    def score(pair):
        bins={}
        for row in possible:
            ans=tuple(row[C.index(c)] for c in pair)
            bins[ans]=bins.get(ans,0)+1
        # Minimize expected posterior candidate count; prefer covering both endpoints on ties.
        return (sum(v*v for v in bins.values()),-sum(c not in obs for c in pair),pair)
    return min(unknown,key=score)
def analyze(obs,unstable):
    if unstable:return dict(status='unstable',completions=None,contrasts=[],minimal_late=None)
    effects=[]
    for a,b in edges():
        if a in obs and b in obs and obs[a]!=obs[b]:
            effects.append([key(a),key(b),int(obs[b])-int(obs[a])])
    # A causal contrast is supported only when both sides were actually measured.
    complete=len(obs)==len(C)
    minimal=[key(c) for c in C if obs[c] and not any(d!=c and all(x<=y for x,y in zip(d,c)) and obs[d] for d in C)] if complete else None
    return dict(status='complete_shadow_map' if complete else 'partial',completions=2**(8-len(obs)),contrasts=effects,minimal_late=minimal)
def investigate(measure,allowed=C,budget=6):
    obs={};trace=[];unstable=False
    while len(trace)<budget:
        edge=choose(obs,allowed)
        if edge is None:break
        a,b=edge;seq=(a,b,b,a);ys=[measure(c) for c in seq]
        trace.append(dict(edge=[key(a),key(b)],outcomes=ys))
        if ys[0]!=ys[3] or ys[1]!=ys[2] or any(c in obs and obs[c]!=v for c,v in zip(seq,ys)):
            unstable=True;break
        obs.update(zip(seq,ys))
    return obs,trace,analyze(obs,unstable)
def run_actions(shadow,status,history,requests,deliver,mode):
    matched={c for c,late in history if not late and shadow.get(c)==0}
    invalid={c for c,late in history if late}
    current=matched-invalid
    rows=[];broken=set()
    for c in requests:
        if mode=='always_wait':direct=False
        elif mode=='copy_light_probe':direct=shadow.get((0,0,0))==0
        elif mode=='exact_shadow_only':direct=shadow.get(c)==0 and status!='unstable'
        elif mode in ('real_corroborated','two_strikes'):direct=c in current and status!='unstable' and (mode!='two_strikes' or len(broken)<2)
        else:raise ValueError(mode)
        late=deliver(c,direct)
        if direct and late:current.discard(c);broken.add(c)
        rows.append([key(c),direct,late])
    return rows

def select_crosscheck(shadow,status,available,lookup,budget=2):
    """Ask for existing real receipts at informative matched cells. Labels are not visible to selection."""
    models={'same':lambda v:v,'normal_always_late':lambda v:1,'normal_always_on_time':lambda v:0,'opposite':lambda v:1-v}
    active=list(models);reads=[];unused=set(available)&set(shadow)
    if status=='unstable':return {'queries':[],'compatible':active,'status':'repeat_at_changed_times'}
    while unused and len(reads)<budget:
        def split(c):
            ys=[models[m](shadow[c]) for m in active]
            return min(ys.count(0),ys.count(1))
        c=min(unused,key=lambda c:(-split(c),c))
        if not split(c):break
        y=lookup(c);reads.append([key(c),y]);unused.remove(c)
        active=[m for m in active if models[m](shadow[c])==y]
        if len(active)<=1:break
    return dict(queries=reads,compatible=active,status='outside_models' if not active else 'one_of_four' if len(active)==1 else 'indistinguishable')
