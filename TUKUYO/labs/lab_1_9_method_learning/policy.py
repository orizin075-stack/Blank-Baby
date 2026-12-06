"""Values in virtual cost units, before seeing the current world."""
from fractions import Fraction as F
def describe(training,events,fees,policy='adaptive'):
    counts={k:[1,2] for k in fees};verifiable=[]
    for k,bad in training:
        if k in counts:counts[k][0]+=int(bad);counts[k][1]+=1
    for r in events:
        k=r['target']
        if k in counts and k is not None:
            counts[k][0]+=int(r['signal']);counts[k][1]+=1
        if r['method']=='preview' and r['signal'] is False and not r['protected'][k]:
            verifiable.append(bool(r['bad'][k]))
    past=verifiable[-8:];risk=F(sum(past),2+len(past)) if policy=='adaptive' else F(0)
    contrad=any(verifiable) if policy not in ('masked','legacy') else False
    if policy=='nohistory':
        counts={k:[1,2] for k in fees};contrad=False
    scores={'keep':F(0)};route={};ps={}
    for k,fee in sorted(fees.items()):
        p=F(*counts[k]);ps[k]=p
        blind=min(40*p,12);route[k]=40*p>=12
        scores['preview_'+k]=blind-12*p-(1-p)*min(12,40*risk)-fee
        if policy=='simple' and contrad:scores['preview_'+k]=-100
        if contrad and policy in ('adaptive','simple'):
            scores['pin_'+k]=blind-12*p-(fee+1)
    # Same explicit tie-break across arms; prefer no fee, then cheaper method.
    pref=lambda m:(scores[m],m=='keep',m.startswith('preview'),m)
    return dict(p={k:str(v) for k,v in ps.items()},risk=str(risk),basis=past,route=route,scores={k:str(v) for k,v in scores.items()},best=max(scores,key=pref))
