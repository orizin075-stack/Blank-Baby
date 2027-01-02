"""r51. Rehearse possible supply gaps using only observations in this village.

Re-use contiguous stretches of past offers. Assume we take every available
offer outside committed days. No aid, hidden rates, seed, or future draws.
These are comparison scenarios, not a calibrated probability forecast.
"""
WINDOW = 60
HORIZON = 16
MIN_SAMPLES = 6


def remember(w, offer):
    history = w.setdefault('supply', [])
    history.append(offer or 0)
    del history[:-WINDOW]


def scenarios(w, cost, stores, blocked, days=HORIZON):
    """Expected empty evenings over equal-length historical windows."""
    history = w.get('supply', [])
    samples = len(history) - days + 1
    if samples < MIN_SAMPLES:
        return None
    if stores > days*cost + 1e-8:
        return 0.
    # Tenths avoid false near-zero results after consecutive costs of 1.6.
    start = round(stores*10)
    spend = round(cost*10)
    empty = 0
    for i in range(samples):
        stock = start
        for lag in range(1, days+1):
            stock = max(-50, stock-spend)
            if lag not in blocked:
                stock += 40*history[i+lag-1]
            empty += stock <= 0
    return round(empty/samples, 6)


def provision(stay, offer):
    w = stay.w
    blocked = {p['due']-stay.t for p in w['due'] if p['due']>stay.t}
    skip = scenarios(w, stay.daily_cost, w['stores'], blocked)
    if skip is None or skip == 0:
        return None
    take = scenarios(w, stay.daily_cost, w['stores']+4*offer, blocked)
    gain = round(skip-take, 6)
    return dict(windows=len(w['supply'])-HORIZON+1, horizon=HORIZON,
                if_taken=take, if_skipped=skip, saved=gain,
                boost=round(min(2., 1.2*gain), 6))


def _risk_key(option):
    """A measured zero is evidence. Missing estimates sort last, stably."""
    risk = option['empty']
    return (risk is None, risk)


def calendar(stay, choice):
    """Select one free date. Leave space for today's outstanding request when possible."""
    w, t = stay.w, stay.t
    dates = {p['due']-t for p in w['due'] if p['due']>t}
    request = stay.r['brings'].get('asks')
    asked = request['due']-t if request and stay._here(request['who']) else None
    after = w['stores'] + (4*choice[1] if choice[0]=='chance' else 0)
    candidates = []
    for lag in (2,1,3):
        if lag in dates:
            continue
        risk = scenarios(w, stay.daily_cost, after, dates | {lag}, days=8)
        candidates.append(dict(delay=lag, requested=lag==asked, empty=risk))
    best = min(candidates, key=lambda q:(q['requested'],_risk_key(q)), default=None)
    return dict(target=t+best['delay'] if best else None, options=candidates,
                occupied=sorted(dates), projected_stores=round(after,6))


def reconsider(stay, due, choice, trouble, limit):
    """A worst-case loss check once the chance to negotiate has passed.

    Keep two days of runway. Do not transfer an immediate rupture to another
    person, or treat simultaneous commitments as having an obvious resolution.
    """
    if len(due)!=1 or choice[0] not in ('chance','help'):
        return None
    w=stay.w
    if w['stores'] <= 2*stay.daily_cost:
        return None
    p=due[0]
    i=p['who']
    risk=w['people'][i]['against'] + 2*p['size']
    if risk < limit:
        return None
    if trouble:
        other=trouble['who']
        if other==i or w['people'][other]['against']+.3*trouble['size']>=limit:
            return None
    return dict(who=i, worst=round(risk,6), stores=w['stores'], initial=choice[0])


def alternative(stay, request):
    """First free date with the least historical food risk, after the requested day."""
    w=stay.w
    blocked={p['due']-stay.t for p in w['due'] if p['due']>stay.t}
    dates=range(request['due']+1,request['due']+4)
    options=[]
    for t in dates:
        lag=t-stay.t
        if lag in blocked:
            continue
        risk=scenarios(w,stay.daily_cost,w['stores'],blocked | {lag},days=8)
        options.append(dict(day=t+1,empty=risk))
    best=min(options,key=_risk_key,default=None)
    return dict(target=best['day']-1 if best else None,options=options)
