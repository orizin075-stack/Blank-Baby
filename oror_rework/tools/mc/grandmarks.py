"""grandmarks.py (r114): a great castle walked on foot, and where it fights from: the portcullis, the ground under the hole over the gate, the posts of its men (the last four are the guard of the throne), its guns, its traps, the way an army has
to come. growth/<country>/keep.json, read by realm/CastleWar.java. By hand: what one cannot reach."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from housekit import *  # noqa: F401,F403
import grandlook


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


def stores(k, R, w, posts, want=26):
    """(The user: "宝箱は無くさないで"; the great castles had from four to twenty.) Chests in the rooms, each against a wall with room to pass before it, as far from one another as there are rooms for: none on the army's way or at a man's post."""
    g = k.g; have = [c for c, s in g.c.items() if name(s) in ('chest', 'barrel')]; full = lambda c: (lambda s: s is not None and s != 'minecraft:air' and not is_open(s) and not any(q in s for q in ('_slab', '_stairs', 'fence', '_wall', 'glass', 'bars', 'pane', 'leaves', 'lantern', 'chest', 'barrel', 'bed', 'candle', 'cauldron', 'campfire', 'anvil')))(g.get(*c))
    near = {(x + i, y + v, z + j) for x, y, z in w for i in (-1, 0, 1) for j in (-1, 0, 1) for v in (-1, 0, 1)}; can = []
    for c in sorted(R):
        x, y, z = c
        if c in near or not g.empty(*c) or not g.empty(x, y + 1, z) or not full((x, y - 1, z)) or any(math.dist(c, q) < 2.5 for q in posts) or not any(full((x, y + h, z)) for h in range(2, 13)): continue
        if any(q in str(g.get(x + i, y + v, z + j)) for i in (-1, 0, 1) for j in (-1, 0, 1) for v in (0, 1) for q in ('door', 'ladder', 'torch', 'gate')): continue
        for f, (dx, dz) in DIRS.items():
            fr = [(x + dx + dz * q, y, z + dz + dx * q) for q in (-1, 0, 1)] + [(x + dx * 2, y, z + dz * 2)]
            if full((x - dx, y, z - dz)) and all(q in R and g.empty(*q) for q in fr): can.append((c, f)); break
    import numpy as np
    got = list(have); A = np.array([c for c, _ in can], dtype=float).reshape(-1, 3); near_ = np.full(len(can), 99.)
    for q in got: near_ = np.minimum(near_, np.linalg.norm(A - np.array(q, dtype=float), axis=1)) if len(can) else near_
    while len(can) and len(got) < want:
        i = int(near_.argmax())
        if near_[i] < 3: break
        c, f = can[i]; k.chest(*c, f); R.discard(c); got.append(c); near_ = np.minimum(near_, np.linalg.norm(A - np.array(c, dtype=float), axis=1))



def arms(k, R, w, posts, top, looks=4, big=3):
    """(The user: "対空対地両方ね".) Where the castle has open, level places under the sky - terraces, the tops of its walls and keeps, the corners of its courts - stand guns that look up and great guns, apart from one another and off the army's way."""
    g = k.g; near = {(x + i, z + j) for x, y, z in w for i in range(-3, 4) for j in range(-3, 4)}; can = []; at = [tuple(c) for c in k.guns]
    near |= {(k.gate['x'] + i, z) for i in range(-9, 10) for z in range(k.gate['z'] - 5, k.gate['z'] + 30)}                         # nor before the gate, on the bridge
    ok = lambda x, y, z: is_open(g.get(x, y, z)) and is_open(g.get(x, y + 1, z)) and top.get((x, z), 0) <= y and not is_open(g.get(x, y - 1, z)) and 'water' not in str(g.get(x, y - 1, z)) and not any(q in str(g.get(x, y, z)) for q in ('door', 'ladder', 'lantern', 'torch'))
    for x, y, z in sorted(R):
        if (x, z) in near or any(math.dist((x, y, z), q) < 4.5 for q in posts): continue
        if all(ok(x + i, y, z + j) for i in range(-2, 3) for j in range(-2, 3)): can.append((x, y, z))
    less = [(x, y, z) for x, y, z in sorted(R) if (x, z) not in near and all(math.dist((x, y, z), q) >= 3.5 for q in posts) and all(ok(x + i, y, z + j) for i in range(-1, 2) for j in range(-1, 2))]      # (the close-in gun wants three across)
    import numpy as np
    out = ([], []); far = lambda cs: np.array(cs, dtype=float).reshape(-1, 3); K = [far(can + less), far(can)]; L_ = [can + less, can]; M_ = [np.full(len(v), 60.) for v in L_]
    for q in at: M_ = [np.minimum(m, np.linalg.norm(v - np.array(q, dtype=float), axis=1)) if len(v) else m for m, v in zip(M_, K)]
    for n in range(looks + big):
        a = n % 2 if len(out[1]) < big and len(out[0]) < looks else int(len(out[0]) >= looks)
        if not len(L_[a]): continue
        v = np.where(M_[a] >= (11 if a else 9), M_[a] + K[a][:, 1] * (.8 if not a else .3), -1.); i = int(v.argmax())
        if v[i] < 0: continue
        c = L_[a][i]; out[a].append(c); at.append(c); M_ = [np.minimum(m, np.linalg.norm(w_ - np.array(c, dtype=float), axis=1)) if len(w_) else m for m, w_ in zip(M_, K)]
    return out


def walker(k):
    b = Home.__new__(Home); b.p, b.g, b.P = k, k.g, k.P; b.start = k.start; b.lim = (-90, 330); return b


def marks(k, posts=12):
    great = k.n == 'castle'; posts = 28 if great else posts                 # (r114) the great castles: more men, more guns, more chests
    if great: import redoubts; redoubts.arm(k)                               # (its bastions, before the masons finish)
    works = [q['at'] for q in getattr(k, 'works', []) + getattr(k, 'sky', [])]
    k.finish(); g = k.g; b = walker(k); R = b.reach(); G = k.gate; C = G['x']; z, half, (y0, y1) = G['z'], G['half'], G['y']; bad = []
    solid = [q for q, s in g.c.items() if s != 'minecraft:air']; lo, hi = k.bounds(); rel = lambda c: [int(c[i] - lo[i]) for i in range(3)]
    bars = [(x, y, z) for x in range(C - half, C + half + 1) for y in range(y0, y1 + 1) if is_open(g.get(x, y, z)) and 'lantern' not in str(g.get(x, y, z))]
    mid = min((c for c in R if c[2] == z and abs(c[0] - C) <= half and c[1] <= y0 + 1), key=lambda c: abs(c[0] - C), default=None)
    if not mid: bad.append('the gate cannot be walked through'); mid = b.start
    top = {}
    for (x, y, zz) in solid: top[(x, zz)] = max(top.get((x, zz), 0), y)
    def looks(c):
        out = []
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            if all(is_open(g.get(c[0] + dx * q, c[1] + 1, c[2] + dz * q)) for q in range(1, 24)) and any(top.get((c[0] + dx * q, c[2] + dz * q), 0) < c[1] - 2 for q in (1, 2, 3, 4, 5)): out.append((dx, dz))
        return out
    seat = k.seat; thr = min((c for c in R if math.dist(c, seat) <= 7 and c[1] <= seat[1] + 1), key=lambda c: abs(math.dist(c, seat) - 4), default=None)
    if not thr: bad.append('no way to the throne %s' % (seat,))
    high = [c for c in R if c[1] >= y0 + 4 and not b._low(c) and name(g.get(*c)) != 'ladder' and 24 < c[2] and all(math.dist(c, q) >= 3.6 for q in works)]; good = [(c, w) for c in high for w in [looks(c)] if w]; fr = [q for q in good if any(w[1] > 0 for w in q[1])]; pick = []
    pool = [q for q in fr if q[0][2] > z - (110 if great else 46)] or fr or good
    while pool and len(pick) < posts - 4:
        q = min(pool, key=lambda q: abs(q[0][0] - C) + abs(q[0][2] - z)) if not pick else max(good if len(pick) % 4 == 3 else pool, key=lambda q: min(math.dist(q[0], o[0]) for o in pick) - max(0, math.dist(q[0], mid) - 48))
        if pick and min(math.dist(q[0], o[0]) for o in pick) < 3: break
        pick.append(q)
    guard = []
    if thr:
        near = [c for c in R if 2.5 <= math.dist(c, thr) <= 7 and abs(c[1] - thr[1]) <= 1 and not b._low(c)]
        while near and len(guard) < 4:
            q = max(near, key=lambda c: min([math.dist(c, o) for o in guard] + [math.dist(c, thr) + 1])); guard.append(q); near.remove(q)
    w = thr and (way(b, R, mid, thr, False) or way(b, R, mid, thr)) or []; tr = traps(b, w) if w else []
    bed_ = {c for c in R if any(abs(c[0] - q[0]) <= 7 and abs(c[2] - q[2]) <= 7 and -1 <= c[1] - q[1] <= 3 for q in works)}                  # (no chest on a bastion's top)
    keep = R - bed_; stores(k, keep, set(w), [c for c, _ in pick] + guard + ([thr] if thr else []), 64 if great else 26); R -= {c for c in R - bed_ if c not in keep}
    if great:
        aa, tow, lob = redoubts.places(k, R, w, [c for c, _ in pick] + guard, top, looks, bad); big_ = [list(q['at']) + q['look'] for q in k.works]; mid_ = ((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2); tow = [list(c) + (lambda v: [10 * v[0], 10 * v[1]])(max(looks(c) or [(0, 1)], key=lambda q: q[1] * 2 + (c[0] - mid_[0]) * q[0] * .02)) for c in k.guns] + tow
        if len(big_) < 6 or len(aa) < 6: bad.append('only %d bastions, %d close-in guns' % (len(big_), len(aa)))
        for q in works:
            if q not in R: bad.append('the bastion at %s cannot be walked to' % (q,))
    else: (aa, big_), tow, lob = arms(k, R, w, [c for c, _ in pick], top, 4, 3), [list(c) for c in k.guns], []; aa, big_ = [list(c) for c in aa], [list(c) for c in big_]
    if len(aa) + len(big_) < (12 if great else 4): bad.append('only %d guns against what flies and %d great ones' % (len(aa), len(big_)))
    chests = [c for c, s in g.c.items() if name(s) in ('chest', 'barrel')]; miss = []
    for c in sorted(chests, key=lambda c: -c[1]):
        q = min((q for q in R if abs(q[0] - c[0]) + abs(q[2] - c[2]) <= 2 and abs(q[1] - c[1]) <= 1), key=lambda q: math.dist(q, c), default=None)
        if not q: miss.append(c); continue
        p = way(b, R, mid, q)
        if p and len(tr) < 8 and len(p) > 12: traps(b, p, 99, tr, len(p) - 7)
    if miss: bad.append('chests out of reach %s of %d: %s' % (len(miss), len(chests), miss[:9]))
    if len(pick) < 6: bad.append('only %d posts of %d' % (len(pick), len(good)))
    for c in k.guns:
        if not all(is_open(g.get(c[0] + a, c[1] + v, c[2] + d)) for a in (-1, 0, 1) for d in (-1, 0, 1) for v in (0, 1, 2)): bad.append('gun %s has no room' % (c,))
    za, zb = G['under']; lad = sum(1 for c in w if name(g.get(*c)) == 'ladder')
    if not any(g.get(C, 0, hi[2] - q) for q in (0, 1)): bad.append('nothing before its gate at the edge')
    if not bars: bad.append('nothing for the portcullis to fall into')
    m = dict(gate=[rel(c) for c in bars], under=[rel((x, y0, zz)) for x in range(C - half - 1, C + half + 2) for zz in range(za, zb)], way=[rel(c) for i, c in enumerate(w) if i % 3 == 0 or i == len(w) - 1], ladders=lad,
             traps=[dict(at=rel(c), kind=q, src=[rel(e) for e in s]) for c, q, s in tr], posts=[rel(c) + list(max(v, key=lambda q: q[1])) for c, v in pick] + [rel(c) + [0, 1] for c in guard], guard=len(guard), throne=rel(thr) if thr else None, aa=[rel(c) + c[3:] for c in aa], great=[rel(c) + c[3:] for c in big_], guns=[rel(c) + c[3:] for c in tow], mortars=[rel(c) + c[3:] for c in lob], size=[hi[i] - lo[i] + 1 for i in range(3)])
    return m, bad, R


if __name__ == '__main__':
    for n in sys.argv[1:] or grandlook.ALL:
        m, bad, R = marks(grandlook.make(n)); print(n, 'cells', len(R), 'gate', len(m['gate']), 'way', len(m['way']) * 3, 'traps', len(m['traps']), 'posts', len(m['posts']), 'guns', len(m['guns'])); [print('    ', q) for q in bad]
