"""r55. Bounded, village-local replay of a single missed food offer.

Hold later choices, food received, and daily costs fixed. This is an
inventory comparison, not evidence about how a friend would have reacted.
All public dates are one-based, stored food is tracked in tenths here.
"""
HORIZON = 16
MEMORY = 60


def observe(w, row, cost, opening):
    """Finish yesterday's comparisons before starting a new one."""
    day = w['day']+1
    state = w.setdefault('food_review',dict(open=[],closed=[]))
    actual = round(10*w['stores'])
    spent = round(10*cost)
    gain = actual - max(-50, round(10*opening)-spent)
    active = []
    for trial in state['open']:
        trial['stock'] = max(-50, trial['stock']-spent)+gain
        if actual <= 0 < trial['stock']:
            trial['avoided'].append(day)
        if day-trial['day'] == HORIZON:
            result = dict(day=trial['day'],end=day,offer=trial['offer'],
                          avoided=list(trial['avoided']))
            row['food_lesson'] = result
            state['closed'].append(result)
        else:
            active.append(trial)
    offer = row['brings'].get('chance')
    if offer and row['did'] != 'chance':
        active.append(dict(day=day,offer=offer,stock=actual+40*offer,avoided=[]))
    state['open'] = active
    state['closed'] = [a for a in state['closed'] if day-a['end'] < MEMORY]


def evidence(w):
    # Several missed offers can refer to the same hungry evening. Count it once.
    closed = w.get('food_review',{}).get('closed',[])
    sources = [a['day'] for a in closed if a['avoided']]
    days = sorted({d for a in closed for d in a['avoided']})
    return dict(samples=len(closed), sources=sources, days=days)


def consider(stay, due, trouble, chosen, second):
    """Ask earlier only if the original action would keep today's promise."""
    if (len(due)!=1 or trouble or chosen[0]!='keep' or not second
            or second[0]!='chance' or due[0].get('moved')):
        return None
    case = stay.r.get('provision')
    if not case or case['saved']<=0:
        return None
    w=stay.w
    info=evidence(w)
    threshold=round(max(.25,1.-.25*len(info['days'])),6)
    if case['saved']<threshold:
        return None
    i=due[0]['who']
    contact=stay._proposal(i)
    if not contact['ask'] or (contact['since'] is not None and contact['since']<15):
        return None
    if contact['refusals'] and not stay.changing and not ('with' in stay.e and i==0):
        return None
    return dict(**info,threshold=threshold,saved=case['saved'],who=i,
                learned=case['saved']<1.)


def summary(w,rows):
    asks=[r for r in rows if 'food_request' in r]
    state=w['food_review']
    kept=sum(r.get('reconsider',{}).get('reason')=='plenty' and r['did']=='keep' for r in rows)
    return dict(**evidence(w),plenty_kept=kept,pending=len(state['open']),asked=len(asks),
                agreed=sum(r['asked_to_move'][1] for r in asks),
                replenished=sum(r['did']=='chance' for r in asks),
                learned_requests=sum(r['food_request']['learned'] for r in asks),
                last=next((dict(day=r['day']+1,**r['food_request'],
                                agreed=r['asked_to_move'][1],action=r['did'])
                           for r in reversed(asks)),None),
                latest_result=state['closed'][-1] if state['closed'] else None)


def enough(stay, due, choice, trouble):
    """Only reconsider a food trip when the existing stores cover the whole
    horizon, offers have been plentiful, and nobody needs help today."""
    if len(due)!=1 or choice[0]!='chance' or trouble:
        return None
    w=stay.w
    history=w.get('supply',[])
    if len(history)<21 or w['stores']<=HORIZON*stay.daily_cost:
        return None
    offered=4*sum(history)
    needed=stay.daily_cost*len(history)
    if offered < 1.5*needed:
        return None
    return dict(who=due[0]['who'],stores=w['stores'],initial='chance',reason='plenty',
                horizon=HORIZON,days=len(history),offered=offered,needed=round(needed,6))
