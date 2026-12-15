"""Synthetic sensitivity check. No model calls; no claim about utility."""
import itertools,json
from tukuyo_v977 import whole_state as W
from tukuyo_g4.choose import choose
s=W._default_soul({'individual_id':'CHOICE9'})
for _ in range(100000):
    s=W._apply_experience_mutation(s,'discovery',1,.00001,law=5)
domains=['calc','story']
parents=['claude','gemini']
levels=list(itertools.product([i/10 for i in range(1,10)],[0,1,2,4,8,16,32,64,128]))
changed=ties=total=0
example=None
for a,b in itertools.combinations(levels,2):
    opts=dict(own=dict(calc=a[0],story=b[0]),practised=dict(calc=a[1],story=b[1]))
    fixed=choose(s,domains,parents,**opts,temper_fixed=True)
    actual=choose(s,domains,parents,**opts)
    def margin(c):return c['scores']['calc']['score']-c['scores']['story']['score']
    if margin(fixed)==0 or margin(actual)==0:
        ties+=1
        continue
    total+=1
    if fixed['domain']!=actual['domain']:
        changed+=1
        diff=min(abs(margin(fixed)),abs(margin(actual)))
        if example is None or diff>example['min_gap']:
            example=dict(min_gap=diff,inputs=opts,fixed=fixed,actual=actual)
print(json.dumps(dict(pairs=total+ties,non_tied=total,ties=ties,changed=changed,example=example),indent=2))
