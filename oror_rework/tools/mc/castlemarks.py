"""castlemarks.py (r114, the user: "城戦場とかになったりできる？ あといろんな要素あるはずだけど"): where a castle fights from. For each country: the cells its portcullis falls into, the ground before it that is under the
hole over the gate, where its men stand on the walls and at the windows, where its guns stand, its throne. growth/<country>/keep.json, in the plan's own places (realm/CastleWar.java reads it)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from housekit import *  # noqa: F401,F403
import castlelook

C = 27
#        the gate's plane: z, half its breadth, from, to;   the ground under it (z from, to)
GATE = {'folk': (38, 2, 1, 5, 40, 47), 'folk_wa': (43, 2, 1, 4, 44, 49), 'folk_kara': (43, 7, 1, 5, 44, 49), 'folk_sand': (44, 2, 1, 8, 46, 50), 'folk_terra': (41, 2, 1, 5, 43, 48), 'folk_snow': (44, 2, 1, 4, 46, 50),
        'folk_jungle': (40, 1, 5, 7, 41, 46), 'dark': (38, 2, 1, 6, 40, 46), 'dark_ash': (38, 2, 1, 6, 40, 46), 'dark_ice': (28, 1, 4, 9, 30, 36)}


def marks(n, p, posts=10):
    g = p.g; b = Home.__new__(Home); b.p, b.g, b.P = p, g, p.P; b.start = (C, 1, max(z for (x, y, z) in g.c if y == 0)); R = b.reach()
    z, half, y0, y1, za, zb = GATE[n]; bars = [(x, y, z) for x in range(C - half, C + half + 1) for y in range(y0, y1 + 1) if is_open(g.get(x, y, z)) and 'lantern' not in str(g.get(x, y, z))]
    top = {}
    for (x, y, zz), s in g.c.items():
        if not is_open(s):
            top[(x, zz)] = max(top.get((x, zz), 0), y)
    def looks(c):
        """Which way one sees out from there: nothing before the eye, and the wall falls away within three."""
        out = []
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            if all(is_open(g.get(c[0] + dx * k, c[1] + 1, c[2] + dz * k)) for k in range(1, 26)) and any(top.get((c[0] + dx * k, c[2] + dz * k), 0) < c[1] - 2 for k in (1, 2, 3, 4)):
                out.append((dx, dz))
        return out
    good = [(c, looks(c)) for c in R if c[1] >= 4 and not b._low(c) and name(g.get(*c)) != 'ladder' and name(g.get(c[0], c[1] - 1, c[2])) != 'ladder']; good = [(c, w) for c, w in good if w]
    pick = []
    front = [q for q in good if any(w[1] > 0 for w in q[1])]
    pool = front or good
    while pool and len(pick) < posts:                                  # the first over the gate, the others as far from each other as may be, the most of them to the front
        best = min(pool, key=lambda q: abs(q[0][0] - C) + abs(q[0][2] - z)) if not pick else max(good if len(pick) % 3 == 2 else pool, key=lambda q: min(math.dist(q[0], o[0]) for o in pick))
        if pick and min(math.dist(best[0], o[0]) for o in pick) < 3:
            break
        pick.append(best)
    seat = [c for c, s in g.c.items() if name(s) in ('gold_block', 'gilded_blackstone') and c[2] < 30 and any((c[0] + a, c[1] + d, c[2] + e) in R for a in range(-3, 4) for d in range(-5, 3) for e in range(0, 4))]
    thr = min((c for c in R if any(abs(c[0] - q[0]) <= 3 and abs(c[2] - q[2]) <= 4 and -5 <= c[1] - q[1] <= 2 for q in seat) and abs(c[0] - C) <= 1), key=lambda c: abs(c[0] - C) * 9 + min(abs(c[2] - q[2]) for q in seat), default=None)
    if thr is None and seat:
        thr = min((c for c in R if any(abs(c[0] - q[0]) <= 3 and 0 <= c[2] - q[2] <= 5 and -5 <= c[1] - q[1] <= 2 for q in seat)), key=lambda c: min(math.dist(c, q) for q in seat), default=None)
    guns = getattr(p, 'guns', []); mid = min((c for c in R if c[2] == z and c[1] <= y0 + 1), key=lambda c: abs(c[0] - C), default=b.start)
    w = thr and (way(b, R, mid, thr, False) or way(b, R, mid, thr)) or []; lad = sum(1 for c in w if name(g.get(*c)) == 'ladder'); tr = traps(b, w)
    for c in sorted((c for c, s in g.c.items() if name(s) in ('chest', 'barrel')), key=lambda c: -c[1])[:12]:  # and before what is worth taking: the highest first, two of them
        near = min((q for q in R if abs(q[0] - c[0]) + abs(q[2] - c[2]) <= 2 and abs(q[1] - c[1]) <= 1), key=lambda q: math.dist(q, c), default=None); q = near and way(b, R, mid, near)
        if q and len(tr) < 6 and len(q) > 12:
            traps(b, q, 99, tr, len(q) - 7) if len(q) > 12 else None
    lo = [min(c[k] for c in g.c) for k in range(3)]; rel = lambda c: [int(c[k] - lo[k]) for k in range(3)]
    return dict(gate=[rel(c) for c in bars], under=[rel((x, 1, zz)) for x in range(C - half - 1, C + half + 2) for zz in range(za, zb)], way=[rel(c) for i, c in enumerate(w) if i % 3 == 0 or i == len(w) - 1], ladders=lad, traps=[dict(at=rel(c), kind=k, src=[rel(q) for q in s]) for c, k, s in tr], posts=[rel(c) + list(max(w, key=lambda q: q[1])) for c, w in pick], throne=rel(thr) if thr else None, guns=[rel(c) for c in guns], size=[max(c[k] for c in g.c) - lo[k] + 1 for k in range(3)]), good


def way(b, R, start, goal, ladders=True):
    """On foot from the gate to the throne, step after step (the keep's own way: what an army has to come along)."""
    g = b.g; lad = lambda c: name(g.get(*c)) == 'ladder' or name(g.get(c[0], c[1] - 1, c[2])) == 'ladder'
    was = {start: None}; Q = [start]
    while Q and goal not in was:
        n = []
        for c in Q:
            x, y, z = c
            for dx, dz in DIRS.values():
                for dy in (0, 1, -1):
                    d = (x + dx, y + dy, z + dz)
                    if d in R and d not in was and (dy != 1 or is_open(g.get(x, y + 2, z))) and (ladders or not lad(d)):
                        was[d] = c; n.append(d); break
            if ladders:
                for dy in (1, -1):
                    d = (x, y + dy, z)
                    if d in R and d not in was and (lad(c) or lad(d)):
                        was[d] = c; n.append(d)
        Q = n
    if goal not in was:
        return None
    out = []; c = goal
    while c:
        out.append(c); c = was[c]
    return out[::-1]


def traps(b, w, most=4, out=None, first=5):
    """Along that way, eight steps between any two: from the walls where they are near to either hand, from the ceiling where there is one, else out of the floor. (where, kind, out of which cells)"""
    g = b.g; out = [] if out is None else out; last = first - 8; prev = out[-1][1] if out else None
    for i in range(first, len(w) - 3):
        x, y, z = w[i]
        if i - last < 8 or b._low(w[i]) or 'ladder' in str(g.get(x, y, z)) or 'ladder' in str(g.get(x, y - 1, z)) or any(math.dist(w[i], o[0]) < 6 for o in out):
            continue
        got = []; dx, dz = w[i + 1][0] - x, w[i + 1][2] - z
        for sx, sz in (((0, 1), (0, -1)) if dx else ((1, 0), (-1, 0))):
            for k in range(1, 8):
                if not is_open(g.get(x + sx * k, y + 1, z + sz * k)):
                    if k > 1:
                        got.append((x + sx * (k - 1), y + 1, z + sz * (k - 1)))
                    break
        up = next((k for k in range(2, 16) if not is_open(g.get(x, y + k, z))), 0)
        kinds = (['darts'] if len(got) else []) + (['rocks'] if up >= 4 else []) + ['floor']
        k = next((q for q in kinds if q != prev), kinds[0]); prev = k
        src = got if k == 'darts' else [(x, y + up - 1, z)] if k == 'rocks' else [(x, y, z)]
        out.append(((x, y, z), k, src)); last = i
    while most < 99 and len(out) > most:                                             # the closest pair loses one
        j = min(range(1, len(out)), key=lambda q: math.dist(out[q][0], out[q - 1][0])); out.pop(j)
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or GATE:
        P = dict(castlelook.LAND[n]); P['dir'] = n; m, good = marks(n, castlelook.ALL[n](P)); print(n, 'way', len(m['way']) * 3, 'ladders', m['ladders'], 'traps', [(q['kind'], q['at']) for q in m['traps']], 'gate', len(m['gate']), 'posts', len(m['posts']), 'of', len(good), 'throne', m['throne'], 'guns', m['guns'], [q[:3] for q in m['posts']])
