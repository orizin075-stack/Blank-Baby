"""r48. Episodic predictions from earlier local met events, never from the simulator."""
from . import minding as M


def forecast(knows, here):
    """Last eight matches in 90 observations. Day numbers are 1-based met ordinals."""
    def scene(h):
        return sum(v[1] for k in h[1:4] if (v := knows.of(k))[0] in ('because', 'worse'))

    refs, residual = [], 0.
    n = len(knows.days)
    for i in range(n-1, max(-1,n-91), -1):
        h, v = knows.days[i]
        if h[0] != here[0] or h[4:] != here[4:]:
            continue
        refs.append(i+1)
        residual += v - scene(h)
        if len(refs) == 8:
            break
    # Shrink toward a neutral baseline. Avoid treating scenery as an action's value.
    baseline = round(residual / (len(refs)+2), 6)
    expected = round(max(-1., min(1., baseline+scene(here))), 6)
    return dict(ordinal=n+1, recalled=refs, baseline=baseline, expected=expected)


def decide(stay, options, due, hungry):
    """One reversible, local priority boost; leave the values in Soul untouched."""
    feats = [o[2] for o in options]
    plain = M.ponder(feats, stay.c)[0]
    c = dict(stay.c)
    if stay.w['stores'] <= hungry:
        goal, action, key = 'replenish', 'chance', 'self'
    elif due:
        goal, action, key = 'keep_word', 'keep', 'word'
    else:
        goal, action, key = 'repair', 'amends', None
    candidates = [i for i,o in enumerate(options) if o[0] == action]
    if not candidates:
        if goal == 'repair':
            goal = 'observe'
        focus, weight = None, 0.
    else:
        # Highest-ranked feasible action within the current priority, not an oracle.
        j = candidates[M.ponder([feats[i] for i in candidates], c)[0]]
        paths, pos, _ = stay.ways[j]
        focus = forecast(stay.knows, paths[pos])
        if key is None:
            key = 'p'+str(options[j][1])
        weight = round(min(.12, max(0., focus['baseline'])*.8), 6) if len(focus['recalled']) >= 3 else 0.
        focus.update(option=j, key=key)
        c[key] *= 1+weight
    chosen = M.ponder(feats,c)[0]
    paths, pos, _ = stay.ways[chosen]
    stay.r['reflection'] = dict(forecast(stay.knows, paths[pos]), goal=goal, focus=focus,
        boost=weight, without=plain, choice=chosen, changed=chosen!=plain)
    return c


def outcome(note, actual):
    """A surprising day can draw attention, never reverse the sign of the experience."""
    error = round(actual-note['expected'],6)
    extra = min(.20, .5*max(0., abs(error)-.05)) if len(note['recalled'])>=3 else 0.
    note.update(actual=actual, error=error, importance=round(.1+extra,6))
    return note['importance']


def reserve(c, world, hungry, remembers):
    """Cap scarcity pressure. Estimate availability from reported offers, not hidden rates."""
    recent = (remembers or [])[-30:]
    offers = sum(bool(d.get('chance')) for d in recent)
    scarcity = 1-(offers+2)/(len(recent)+4)
    need = min(1., max(0., 1-world['stores']/hungry))
    boost = round(need*(.4+.8*scarcity),6)
    c['self'] *= 1+boost
    return dict(emergency=world['stores']<=0, stores=world['stores'], offers=offers, days=len(recent), boost=boost)


def reliability(person, who, kept):
    """Do not conflate cancelling a debt with evidence that a partner is reliable."""
    prior = person.get('caution',0)
    after = max(0,prior-1) if kept else 2
    person['caution'] = after
    return dict(who=who, kept=kept, before=prior, after=after,
                restored=bool(prior and not after), debt=person['owes'])


def food_floor(c, options):
    """Only for an empty pantry and an actual replenishment offer.
    Increase its marginal value just enough to clear the best alternative."""
    food=next(f for action,_,f in options if action=='chance')
    best=max(M.worth(f,c) for _,_,f in options)
    extra=max(0.,best-M.worth(food,c)+1e-6)/food['self']
    c['self']+=extra
    return round(extra,6)


def pause(person, size, trust):
    """After a failure leave small commitments open. A new fulfilled promise
    removes the pause unless trust is still low. Debt is handled separately."""
    level=person.get('caution',0)
    return size>=3 and (level==2 or (level==1 and trust<.5))
