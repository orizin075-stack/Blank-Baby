"""r52. Personal scheduling history and a reversible rule for asking again.

The decision uses only dated replies in the same village. A missing reply
is never counted as a refusal. Indices in the saved history start at one.
"""
LIMIT = 10
HORIZON = 90
MAX_WAIT = 40


def _intervals(history):
    # A same-day pair has gap zero. Never use a backwards interval as evidence.
    return [(t-prev, yes, t) for (prev, ok), (t, yes) in zip(history, history[1:])
            if ok == history[-1][1] and 0 <= t-prev <= MAX_WAIT]


def _before(gap):
    return max(0, gap-1)


def proposal(person, day):
    history = [(t, yes) for t, yes in person.get('replies', ()) if 0 < day-t <= HORIZON]
    negatives = 0
    for _, yes in reversed(history):
        if yes:
            break
        negatives += 1
    # Compare like with like: attempts following the same kind of answer.
    # A repeated refusal observed at a particular gap suggests that gap as
    # a waiting period. An agreement suggests stopping one day earlier.
    prior = 10 if negatives else 0
    pairs = _intervals(history)
    options = {0,prior}
    for gap, _, _date in pairs:
        options.update((_before(gap),gap))
    def score(delay):
        return sum(-3 if yes else 1 for gap, yes, _ in pairs if gap <= delay)
    wait = max(options, key=lambda n: (score(n), -abs(n-prior), -n))
    elapsed = day-history[-1][0] if history else None
    return dict(prior=prior,adjusted=wait!=prior,ask=not history or elapsed>wait, wait=wait, since=elapsed,
                refusals=negatives, samples=len(pairs), score=score(wait),
                evidence=[t for t, _ in history])


def record(person, day, accepted):
    answers = person.setdefault('replies', [])
    answers.append([day, accepted])
    answers[:] = [a for a in answers[-LIMIT:] if day-a[0] <= HORIZON]


def summary(w, rows, names, interactive=False):
    # Each day can have at most one charged contact. "strained" is the
    # combined count as of r54. Preserve the former subtotal explicitly.
    rows = list(rows)
    charged = [r for r in rows if 'request_cost' in r]
    offer_costs = sum(r.get('counteroffer', {}).get('accepted') is not None for r in charged)
    recent = [r for r in rows if 'negotiation' in r]
    people = []
    for i,p in enumerate(w['people']):
        if p['gone'] or not p.get('replies'):
            continue
        fn=reviewed if w.get('schedule')=='changing' or (interactive and i==0) else proposal
        people.append(dict(who=names[i], **fn(p,w['day']+1)))
    offers=[r['counteroffer'] for r in rows if 'counteroffer' in r]
    checks=[r.get('negotiation') or r.get('counteroffer',{}).get('decision') for r in rows]
    changes=[n['review']['change'] for n in checks if n and 'review' in n]
    return dict(mode=w.get('schedule','fixed'), considered=len(recent),
                revised=sum(r['negotiation']['adjusted'] for r in recent),
                skipped=sum(not r['negotiation']['ask'] for r in recent),
                asked=sum('asked_to_move' in r for r in recent),
                agreed=sum(bool(r.get('asked_to_move',[0,False])[1]) for r in recent),
                strained=len(charged),
                reschedule_strained=sum('asked_to_move' in r for r in charged),
                counteroffers=dict(considered=len(offers),asked=sum(a['accepted'] is not None for a in offers),
                    agreed=sum(a['accepted'] is True for a in offers),
                    strained=offer_costs,
                    last=offers[-1] if offers else None),
                review=dict(checked=len(changes),reopened=changes.count('reopen'),paused=changes.count('pause')),
                total_contacts=sum('asked_to_move' in r for r in recent)+sum(a['accepted'] is not None for a in offers),
                total_strained=len(charged),
                next_day=people, last=recent[-1]['negotiation'] if recent else None)


def reviewed(person,day):
    """A flexible partner. Keep the last reply fixed and omit one earlier
    observation at a time. Do not invent intervals linking non-adjacent replies.
    A longer embargo needs support after removal of any one interval.
    """
    note=proposal(person,day)
    history=[(t,yes) for t,yes in person.get('replies',()) if 0<day-t<=HORIZON]
    if not history:
        return note
    intervals=_intervals(history)
    baseline=10 if note['refusals'] else 7
    raw=note['wait']
    # A prior quick agreement is evidence against an unnecessary grace period.
    if not note['refusals']:
        baseline=min([baseline]+[_before(gap) for gap,yes,_ in intervals if yes])
    def choose(pairs):
        options={baseline}
        for gap,yes,_ in pairs:
            options.update((max(baseline,_before(gap)),max(baseline,gap)))
        def score(n):
            return sum(-3 if yes else 1 for gap,yes,_ in pairs if gap<=n)
        return max(options,key=lambda n:(score(n),-n))
    full=choose(intervals)
    tests=[[v[2],choose(intervals[:j]+intervals[j+1:])] for j,v in enumerate(intervals)]
    wait=min([full]+[n for _,n in tests])
    ask=note['since']>wait
    note['review']=dict(original=raw,baseline=baseline,full=full,without=tests,
                        change=('reopen' if ask else 'pause') if ask!=note['ask'] else None)
    note.update(ask=ask,wait=wait,adjusted=wait!=note['prior'],
                score=sum(-3 if yes else 1 for gap,yes,_ in intervals if gap<=wait))
    return note
