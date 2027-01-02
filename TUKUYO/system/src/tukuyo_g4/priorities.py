"""r50: reversible, village-local priorities. No hidden world state or future outcomes."""
from . import minding as M

SPAN = 45


def learn(w, row, trouble):
    """One record per consequence. Do not learn food regret without a missed opportunity."""
    day = w['day'] + 1
    log = w.setdefault('lessons', [])
    log[:] = [a for a in log if day-a[0] < SPAN]
    if row['did'] != 'chance' and row['brings'].get('chance'):
        w['missed_food'] = day
    if row['did'] == 'chance':
        w.pop('missed_food', None)
    if w['stores'] <= 0 and day-w.get('missed_food', -10) <= 4:
        log.append([day,'self',1,w.pop('missed_food')])
    for i,size,_ in row.get('broke', []):
        log.append([day,'word',size,i])
    if trouble and row['did'] != 'help':
        log.append([day,'p'+str(trouble['who']),trouble['size'],trouble['who']])
    # Repair closes the current reminder, not the record in the journal.
    if row.get('forgiven'):
        key='p'+str(row['who'])
        log[:] = [a for a in log if a[1]!=key]


def priorities(w):
    """Evidence fades; the relative strength of competing needs is bounded."""
    scores={}
    for day,key,severity,_ in w.get('lessons', ()):
        weight = max(0.,1-(w['day']-day)/SPAN)
        scores[key] = scores.get(key,0.) + weight*severity
    return {k:round(min(.50,v*.19),6) for k,v in sorted(scores.items()) if v>0}


def dry_risk(history, stores, cost):
    """Fraction of recent rolling spans without any offer before stock runs out.
    A short record is inconclusive; do not assume a supply arrives tomorrow."""
    spans=list(history or ())[-60:]
    horizon=max(1,int(stores/max(.01,cost)))
    if horizon>len(spans) or len(spans)-horizon+1<6:
        return None
    gap=0
    dry=0
    for i,day in enumerate(spans):
        gap=0 if day.get('chance') else gap+1
        dry+=gap>=horizon
    return round(dry/(len(spans)-horizon+1),6)


def adjust(stay, options, due, hungry):
    """Compare identical menus with/without reminders; apply emergency rule in both."""
    from .anticipation import decide, food_floor
    c=stay.c
    w=stay.w
    feats=[o[2] for o in options]
    def rank(weights):
        stay.c=weights.copy()
        if stay.r.get('reserve',{}).get('emergency'):
            stay.r['reserve']['floor']=food_floor(stay.c,options)
        result=decide(stay,options,due,hungry)
        return M.ponder(feats,result)[0],result
    old,weights=rank(c)
    active=priorities(w)
    # A disabled strategy is used only in a controlled ablation.
    enabled=active is not None
    active=active or {}
    risk=None
    if any(o[0]=='chance' for o in options):
        risk=dry_risk(stay.remembers,w['stores'],stay.daily_cost)
    if w['stores']>2*hungry and (risk is None or risk<.2):
        active.pop('self',None)
    # A shortfall can outweigh a retrospective social regret. Never give up
    # an already preferred meal in a scarce context for the sake of that regret.
    protected=options[old][0]=='chance' and (w['stores']<=2*hungry or risk is None or risk>=.2)
    if protected:
        active={}
    elif risk is not None and risk>=.2:
        # When dry spells are frequent, do not wait for actual hunger to recur.
        active['self']=max(active.get('self',0.),round(.65*risk,6))
    # Outstanding social tension matters more where another refusal would compound it.
    for i,person in enumerate(w['people']):
        key='p'+str(i)
        if not protected and not person['gone'] and person['against']>=1:
            active[key]=max(active.get(key,0.),round(min(.65,.16*person['against']),6))
    if stay.plan:
        stay.r.pop('provision',None)
    if stay.plan and not protected:
        from .planning import provision
        offer=stay.r['brings'].get('chance')
        case=provision(stay,offer) if offer else None
        if case:
            stay.r['provision']=case
            active['self']=max(active.get('self',0.),case['boost'])
    if not enabled:active={}
    relevant={k:v for k,v in active.items() if any(f.get(k) for f in feats)}
    if relevant:
        new,weights=rank({k:v*(1+relevant.get(k,0.)) for k,v in c.items()})
    else:
        new=old
    if 'reconsider' in stay.r:
        # A single due promise. Its word feature differs by twice its size.
        # Increase only today's word weight enough to clear the alternative.
        j=next(i for i,o in enumerate(options) if o[0]=='keep')
        gap=max(M.worth(f,weights) for f in feats)-M.worth(feats[j],weights)
        bonus=(gap+1e-6)/(2*due[0]['size'])
        stay.r['reconsider']['added_word']=round(bonus,6)
        adjusted={k:v*(1+relevant.get(k,0.)) for k,v in c.items()}
        adjusted['word']+=bonus
        new,weights=rank(adjusted)
    stay.r['priority']=dict(weights=relevant,without=old,choice=new,dry_risk=risk,protected=protected,
        alternative=options[old][0], changed=old!=new,
        sources=sorted({a[0] for a in w.get('lessons',[]) if a[1] in relevant}))
    return weights


def consult(stay, due, choice, limit):
    """Ask about a costly break before acting. Do not move it onto an occupied date."""
    if not stay.plan and any(q['due']==stay.t+2 for q in stay.w['due']):
        return None
    candidates=[]
    for q in due:
        if q is choice[1] or q.get('moved'):
            continue
        i=q['who']
        projected=stay.w['people'][i]['against']+q['size']*stay._hard(i)
        if projected>=limit/3 or q['size']>=2:
            candidates.append((projected,q))
    return max(candidates,key=lambda z:z[0])[1] if candidates else None
