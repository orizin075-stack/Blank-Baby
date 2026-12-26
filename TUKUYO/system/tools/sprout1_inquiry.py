"""The agent of the sprouting line (TUKUYO r19 Sprout1, system/src/tukuyo_g4/inquiry.py), as it was: only to compare with (exploring_study.py).

An agent over opaque actions. No access to the simulator, reference answer or seed."""
from statistics import mean

def new():
    return {'memory':{},'cycles':[],'goals':0,'revisions':0,'abandoned':0,
            'disposition':{'initiative':.5,'openness':.5}}

def decide(m,obs,energy,traits,policy,t):
    cue=obs['cue']
    r=m['memory'].setdefault(cue,dict(history=[[],[],[]],visits=0,errors=0,goal=None,
                                      policy=None,origin=None,successes=0,first=None))
    r['visits']+=1
    if policy=='fixed':return 0,False
    h=r['history']
    if policy=='passive':
        # Learn from receipts too, but no directed inquiry or paid samples.
        if [] in h:return h.index([]),False
        if r['visits']%13==0:return (r['visits']//13)%3,False
        return max(range(3),key=lambda j:mean(h[j])),False
    if policy not in ('active','frozen'):raise ValueError('POLICY')
    d=m['disposition']
    caution=traits['wariness']+(1-d['initiative'])/2
    explore=(traits['novelty']+traits['curiosity']+d['openness'])/3
    deficit=r['policy'] is None
    limit=2 if caution>=.65 or energy<350 else 3
    if not deficit and energy>=350:
        recent=h[r['policy']]
        # Sporadic misses are weak evidence against an otherwise reliable choice.
        if len(recent)==12 and sum(x>=4 for x in recent)>=8:
            limit+=1
    if not r['goal'] and (deficit or (policy!='frozen' and r['errors']>=limit)):
        why='no_estimate' if deficit else 'reserve_at_risk' if energy<350 else 'prediction_failed'
        m['goals']+=1
        r['goal']=dict(id=m['goals'],why=why,start=t,old=r['policy'],samples=[[],[],[]],
                       minimum=2 if explore>=.47 else 1)
        # Paid receipts since the last success already test the incumbent.
        # Keep the evidence (including provenance) instead of buying it twice.
        if not deficit:
            goal=r['goal']
            prior=[]
            for value in reversed(h[r['policy']]):
                if value>=4 or len(prior)>=goal['minimum']:break
                prior.insert(0,value)
            goal['carried']=len(prior)
            goal['samples'][r['policy']]=prior
    g=r['goal']
    if g:
        # Reduce uncertainty on the best two hypotheses when evidence conflicts.
        a=g['samples']
        order=sorted(range(3),key=lambda j:(len(a[j]),-mean(h[j]) if h[j] else 0,j))
        if len(a[order[0]])<g['minimum']:return order[0],True
        leaders=sorted(range(3),key=lambda j:-mean(a[j]))
        best,second=leaders[:2]
        margin=mean(a[best])-mean(a[second])
        if margin<1.5+(traits['autonomy']-.5) and sum(map(len,a))<12:
            return min(leaders[:2],key=lambda j:len(a[j])),True
        g['selected']=best
        g['chosen_at']=t
        g['margin']=round(margin,4)
        if g['old'] is not None and g['old']!=best:m['revisions']+=1
        if r['origin'] is not None:m['abandoned']+=1
        r.update(policy=best,goal=None,origin=g,errors=0,successes=0,first=None)
    return r['policy'],False

def learn(m,obs,action,probe,sample,t,policy):
    if policy=='fixed':return
    r=m['memory'][obs['cue']]
    rate=sample/obs['size']
    h=r['history'][action]
    h.append(rate)
    del h[:-12]
    if policy=='passive':return
    if probe:
        r['goal']['samples'][action].append(rate)
        return
    success=rate>=4
    # Estimate personal efficacy and value of exploring from recent evidence.
    # These are local estimates, not changes to historical Soul laws.
    d=m['disposition']
    key='openness' if r['origin'] else 'initiative'
    d[key]=round(.90*d[key]+.1*(.85 if success else .15),8)
    if not success:
        r['errors']+=1
        r['successes']=0
        r['first']=None
        return
    r['errors']=max(0,r['errors']-1)
    if not r['origin']:return
    if not r['successes']:
        r.update(successes=1,first=(obs['case'],t))
    elif r['first'][0]!=obs['case']:
        g=r['origin']
        m['cycles'].append(dict(g,cue=obs['cue'],first=r['first'][1],reuse=t))
        r.update(origin=None,successes=0,first=None)
