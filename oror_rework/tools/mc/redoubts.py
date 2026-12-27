"""redoubts.py (r114, the user: "もうちょい配置と種類考えようか お城はガッチガチに防御固めときたいけど"): where a great castle's guns stand.

Till now they stood wherever there were five blocks of level floor: great guns in the courts, with a wall before their barrels, and all of them turned to the front. Now, as the engineers of the age of guns did it, by what each is for:
- great guns on works of their own that come out of the wall between its towers (a bastion, the 馬面 of a Chinese wall, a 台場, a rondel): built by the castle's own tower-maker in its own stone, open on top, a parapet round it, a way in
  from the wall-walk or through the wall from the yard; each looks out from its own side, so that every side is under fire and the foot of each is seen from the next;
- close-in guns, which look up, high on the keep's terraces and round it, each on a stone bed;
- launchers over the gate and on the wall-walks between the bastions, looking down on what comes near;
- mortars in the yards behind the walls: they throw over them.
arm(k) builds the first before the castle is painted and finished; places(k, ...) finds the rest when it can be walked (grandmarks)."""
import copy, math, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from grandkit import AIR, DIRS, OPP, Mat, metric, outward  # noqa: E402

#            shape   r  head  how many; what the ring over the corbels is
KIND = {
    'folk': dict(shape='round', r=5, n=16), 'folk_wa': dict(shape='sq', r=5, n=18, head=0), 'folk_heian': dict(shape='sq', r=5, n=18, head=0), 'folk_kara': dict(shape='sq', r=5, n=18, head=0), 'folk_sand': dict(shape='round', r=5, n=16),
    'folk_terra': dict(shape='sq', r=5, n=16, head=0), 'folk_snow': dict(shape='oct', r=5, n=17, far=0), 'folk_jungle': dict(shape='oct', r=5, n=16), 'dark': dict(shape='oct', r=5, n=16), 'dark_ash': dict(shape='oct', r=5, n=16), 'dark_ice': dict(shape='oct', r=5, n=16)}
PAD = 6                                                                 # (some walls stand at the very edge of the plan: there the works come out over it)


class Land:
    """The castle from above: how high it is, what is outside, how far in or out a place lies."""
    def __init__(self, k, g=None, pad_=0):
        from scipy.ndimage import distance_transform_edt as edt
        lo, hi = k.bounds(); self.lo, self.hi = [lo[0] - pad_, lo[1], lo[2] - pad_], [hi[0] + pad_, hi[1], hi[2] + pad_]; lo, hi = self.lo, self.hi; W, D = hi[0] - lo[0] + 1, hi[2] - lo[2] + 1; H = np.zeros((W, D), int)
        for (x, y, z), s in (g or k.g).c.items():
            if s != AIR and 'light[' not in s and lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2]: H[x - lo[0], z - lo[2]] = max(H[x - lo[0], z - lo[2]], y)
        out = np.zeros((W, D), bool); Q = [(i, j) for i in range(W) for j in range(D) if (i in (0, W - 1) or j in (0, D - 1)) and H[i, j] < 4]
        for c in Q: out[c] = True
        while Q:
            i, j = Q.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + b
                if 0 <= u < W and 0 <= v < D and not out[u, v] and H[u, v] < 4: out[u, v] = True; Q.append((u, v))
        pad = np.pad(out, 1, constant_values=True); self.W, self.D, self.H, self.out = W, D, H, out; self.into = edt(~pad)[1:-1, 1:-1]; self.off = edt(out) if (~out).any() else out * 99.

    def at(self, a, x, z, other=0):
        i, j = x - self.lo[0], z - self.lo[2]; return a[i, j] if 0 <= i < self.W and 0 <= j < self.D else other


def mirrored(L, C):
    """Is it the same to either hand of its gate?"""
    o = L.out; m = o[::-1]; return (o == m).mean() > .985 and abs(2 * (C - L.lo[0]) - (L.W - 1)) <= 1


def arm(k):
    """The bastions and the gun towers in the courts (k.works: great guns; k.sky: those that look up), before the castle is painted: tried on a copy, walked, and those one cannot get up to are given another way in or left out."""
    from grandmarks import walker
    K = KIND[k.dir]; r, shape, want = K['r'], K['shape'], K['n']; kk = copy.deepcopy(k); kk.finish(); R = walker(kk).reach(); L = Land(kk, None, PAD); C = k.gate['x']; cs = [('b',) + c for c in sites(k, L, R, r, shape, want)] + [('m',) + c for c in courts(k, kk, L, R)]; at = {c: 0 for c in cs}
    ways = lambda c: ['m'] if c[0] == 'm' else (['walk'] if c[4] else []) + ['yard0', 'yard1', 'yard2']                      # (walk: from the wall-walk; yard: through the wall, by the nearest way, the next, the third)
    put = lambda k_, c: mast(k_, L, R, c[1:]) if c[0] == 'm' else build(k_, kk, L, R, c[1:], r, shape, ways(c)[at[c]]); bad = []
    for t in range(8):
        cs = [c for c in cs if at[c] < len(ways(c))]; c_ = copy.deepcopy(k); got = [(c, put(c_, c)) for c in cs]; c_.finish(); Q = walker(c_).reach(); bad = [c for c, w in got if not w or w['at'] not in Q]
        if not bad:                                                         # and nothing else is cut off by them: the one nearest to what is gets another way in
            far = [q for q in R - Q if L.at(L.into, q[0], q[2]) > 3.5 and all(math.dist((q[0], q[2]), (w['at'][0], w['at'][2])) > r + 3 for _, w in got)]
            if len(far) < 40: break
            i = min([i for i, (c, _) in enumerate(got) if c[0] == 'm'] or range(len(got)), key=lambda i: np.percentile([math.dist((q[0], q[2]), (got[i][1]['at'][0], got[i][1]['at'][2])) for q in far], 5)); bad = [got[i][0]]
        if os.environ.get('SAY'): print('round', t, len(cs), 'bad', [(c[:3], ways(c)[at[c]]) for c in bad], 'cut off', len([q for q in R - Q if not L.at(L.out, q[0], q[2], True)]), flush=True)
        for c in bad: at[c] += 1
    cs = [c for c in cs if c not in bad]; got = [(c, put(c_, c)) for c in cs]                              # (where they stand; built below)
    # who looks up: the bastions beyond the six for great guns, and as few towers in the courts as will do
    T, S = air(L); w = [q for _, q in got]; M = np.array([sees(L, q['at'], T) for q in w]) if w else np.zeros((0, len(T)), bool); have = np.zeros(len(T), int); mine = []; mast_ = np.array([c[0] == 'm' for c in cs], bool); nb = int((~mast_).sum()); spare = max(0, nb - max(6, round(nb * .55)))
    while w and len(mine) < 10:
        ok = np.array([i not in mine and (mast_[i] and sum(mast_[j] for j in mine) < 4 or not mast_[i] and sum(not mast_[j] for j in mine) < spare) and all(math.dist(w[i]['at'], w[j]['at']) > 14 for j in mine) for i in range(len(w))]); g = (M & (have < NEED)).sum(1) - 2.5 * mast_ + .01 * M.sum(1); g = np.where(ok, g, -99.); i = int(g.argmax())
        if g[i] < (2 if mast_[i] else .0): break
        mine.append(i); have += M[i]
    use = [i for i in range(len(cs)) if not mast_[i] or i in mine]; end = [(i, put(k, cs[i])) for i in use]; k.sky = [q for i, q in end if i in mine]; k.works = [q for i, q in end if i not in mine]; return k.works


def courts(k, kk, L, R, r=4):
    """Where in its courts a slender tower may stand: level, open to the sky, nothing there but a lamp or a bush, off the axis of the gate."""
    C, ZG = k.gate['x'], k.gate['z']; N = r + 3; disc = [(a, b) for a in range(-N, N + 1) for b in range(-N, N + 1) if math.hypot(a, b) <= N + .3]; by = {}; g = kk.g; box = {(c[0], c[2]) for c, s in g.c.items() if any(q in s for q in ('chest[', 'barrel[', 'bed['))}; flights = {(c[0] + a, c[2] + b) for c, s in g.c.items() if 'stairs[' in s and 'half=bottom' in s and c in R for a in (-3, 0, 3) for b in (-3, 0, 3)}; can = []
    for x, y, z in R:
        if y <= 14 and L.at(L.H, x, z) < y + 1: by[(x, z)] = y
    for (x, z), y in by.items():
        if abs(x - C) < 9 + r and z > ZG - 60 or (x + z) % 2: continue
        cells = [(x + a, z + b) for a, b in disc]; n = sum(by.get(q) == y for q in cells)
        if n < .84 * len(disc) or any(L.at(L.out, *q, True) or L.at(L.H, *q) > y + 5 or L.at(L.H, *q) < y - 1 for q in cells) or any(q in box or q in flights for q in cells): continue
        roof = [L.at(L.H, x + a, z + b) for a in range(-30, 31, 3) for b in range(-30, 31, 3)]; can.append((x, z, y, int(max(y + 13, min(y + 30, np.percentile(roof, 80) + 3)))))
    out = []; far = np.full(len(can), 99.); A = np.array([(c[0], c[1]) for c in can], float).reshape(-1, 2); edge = np.array([L.at(L.into, c[0], c[1]) for c in can])
    while len(out) < 8 and len(can):                                        # (eight to choose from, near the walls sooner than in the middle)
        v = np.where(far > 26, np.minimum(far, 60) - .3 * edge, -1e9); i = int(v.argmax())
        if v[i] < -1e8: break
        out.append(can[i]); far = np.minimum(far, np.hypot(*(A - A[i]).T))
    return out


def mast(k, L, R, c, r=4):
    x, z, y, h = c; D = metric('oct'); f = max(DIRS, key=lambda f: sum((x + DIRS[f][0] * n, y, z + DIRS[f][1] * n) in R for n in range(r + 2, r + 6)) + (.5 if f == 'south' else 0)); g = k.g; T = Mat('trim')
    for a in range(-r - 2, r + 3):                                          # what stood there of lamps and bushes goes
        for b in range(-r - 2, r + 3):
            if math.hypot(a, b) <= r + 2.3:
                for v in range(y, y + 7):
                    if not g.empty(x + a, v, z + b): g.set(x + a, v, z + b, AIR)
    k.tower(x, z, r, y - 1, h, shape='oct', belts=(9, 18), foot=1.2, footh=4, head=1, headh=4, win=7, n=4, a0=0, wh=3, roof=None, crown=True, floors=tuple(range(y + 6, h - 3, 7)) or (y + 5,), door=f)
    for a in range(-1, 2):
        for b in range(-1, 2): g.set(x + a, h, z + b, T.b)
    return dict(at=(x, h + 1, z), look=[0, 10], how='mast')


def sites(k, L, R, r, shape, want):
    D = metric(shape); C, ZG = k.gate['x'], k.gate['z']; N = r + 3; full = [(a, b) for a in range(-N, N + 1) for b in range(-N, N + 1) if D(a, b) <= r + 1.32]; sky = {}; near_ = {}
    for x, y, z in R:
        if y >= 6 and L.at(L.H, x, z) < y: sky.setdefault((x, z), []).append(y)
    guns = [(c[0], c[2]) for c in k.guns]; can = []
    for i in range(r + 1, L.W - r - 1):
        for j in range(r + 1, L.D - r - 1):
            if not (L.out[i, j] and L.off[i, j] <= r + 1 or not L.out[i, j] and L.into[i, j] <= 2.5): continue
            x, z = i + L.lo[0], j + L.lo[2]
            if z > ZG - 14 and abs(x - C) < 17 + r: continue                                    # the gate and its bridge
            if any(math.dist((x, z), q) < r + 6 for q in guns): continue
            cells = [(i + a, j + b) for a, b in full]; o = sum(L.out[c] for c in cells) / len(cells)
            if o < .5 or max(L.into[c] for c in cells) > 6.5: continue                            # half of it at least comes out of the wall, none of it goes into the houses behind
            hs = sorted(L.H[c] for c in cells if not L.out[c])
            if not hs: continue
            near = [(L.H[i + a, j + b]) for a in range(-N, N + 1) for b in range(-N, N + 1) if 0 <= i + a < L.W and 0 <= j + b < L.D and not L.out[i + a, j + b]]
            wall = int(np.percentile(near, 40)); walk = Counter(y for a in range(-N, N + 1) for b in range(-N, N + 1) for y in sky.get((x + a, z + b), ()) if 7 <= y <= 27).most_common(1)
            tall = not walk and wall > 19
            if tall and sum(v > 19 for v in near) < .9 * len(near) or tall and len(near) < N: continue
            if not tall and hs[-1] > (walk[0][0] if walk else wall) + 5: continue                  # a tower stands there
            top = walk[0][0] if walk else 14 if tall else wall; M_ = r + 5                  # (r115, the user: "なんか一部の建物重なってない？") nor so near a tower that its corbels are in the tower's side: moved along the wall below
            near_[(x, z)] = sum(1 for a in range(-M_, M_ + 1) for b in range(-M_, M_ + 1) if math.hypot(a, b) <= r + 4.2 and 0 <= i + a < L.W and 0 <= j + b < L.D and not L.out[i + a, j + b] and L.H[i + a, j + b] > top + 2)
            can.append((x, z, o - (.9 if tall else 0), walk[0][0] if walk else 0, 14 if tall else wall))      # (the back of a great house is the outer wall itself: a work comes out of its rooms, if nothing better is near)
    if not can: return []
    A = np.array([(c[0], c[1]) for c in can], float); twin = mirrored(L, C); chosen = []; dist = np.full(len(can), 80.); score = np.array([c[2] * 14 + (8 if c[3] else 0) for c in can])
    corner = np.array([abs(c[0] - (L.lo[0] + L.W / 2)) / L.W + abs(c[1] - (L.lo[2] + L.D / 2)) / L.D for c in can]) * 6
    while len(chosen) < want:
        v = np.where(dist > 2 * r + 7, dist * .5 + score + corner, -1.)
        if twin: v = np.where((A[:, 0] <= C - r - 2) | (abs(A[:, 0] - C) < .6), v, -1.)
        i = int(v.argmax())
        if v[i] < 0: break
        for c in sorted({can[i], (2 * C - can[i][0],) + can[i][1:]} if twin else {can[i]}): chosen.append(c); dist = np.minimum(dist, np.hypot(A[:, 0] - c[0], A[:, 1] - c[1]))
    for i, c in enumerate(chosen):                                          # (r115) a few paces along the wall, away from the tower it would stand in
        if not near_.get((c[0], c[1]), 0) or twin and c[0] > C + .6: continue
        others = [q for j, q in enumerate(chosen) if j != i and not (twin and abs(2 * C - c[0] - q[0]) < .6 and q[1] == c[1])]
        alt = [q for q in can if math.dist(q[:2], c[:2]) <= KIND[k.dir].get('far', 15) and near_[(q[0], q[1])] < near_[(c[0], c[1])] and abs(q[3] - c[3]) <= 1 and q[2] >= c[2] - .3 and all(math.dist(q[:2], o[:2]) > 2 * r + 5 for o in others) and (not twin or abs(q[0] - C) > r + 3)]
        if not alt: continue
        q = min(alt, key=lambda q: near_[(q[0], q[1])] * 1.5 + math.dist(q[:2], c[:2])); chosen[i] = q
        if twin: chosen = [((2 * C - q[0],) + q[1:]) if j != i and abs(2 * C - c[0] - o[0]) < .6 and o[1] == c[1] else o for j, o in enumerate(chosen)]
    return chosen


def build(k, kk, L, R, c, r, shape, how):
    x, z, _, walk, wall = c; g = k.g; D = metric(shape); T = Mat('trim'); look = np.zeros(2); head = KIND[k.dir].get('head', 1)
    for a in range(-r - 6, r + 7):
        for b in range(-r - 6, r + 7):
            if L.at(L.out, x + a, z + b, True): look += np.array((a, b)) / max(1, math.hypot(a, b))
    if not look.any(): return None
    look /= np.hypot(*look); inn = max(DIRS, key=lambda f: -DIRS[f][0] * look[0] - DIRS[f][1] * look[1]); yard = None; path = None
    if how == 'walk':
        # the shortest way over level ground to where one walks already, not over a gun's stand
        no = {(q[0] + i, q[2] + j) for q in k.guns for i in range(-2, 3) for j in range(-2, 3)}; was = {(x, z): None}; Q = [(x, z)]
        while Q and path is None:
            n = []
            for p in Q:
                if (p[0], walk, p[1]) in R and D(p[0] - x, p[1] - z) > r + 1.4 and p not in no: path = [p]; break
                for dx, dz in DIRS.values():
                    q = (p[0] + dx, p[1] + dz)
                    if q in was or q in no or max(abs(q[0] - x), abs(q[1] - z)) > r + 12: continue
                    if D(q[0] - x, q[1] - z) > r + 1.4 and (q[0], walk, q[1]) not in R and not (L.at(L.into, *q) <= 6.5 and L.at(L.H, *q) <= walk + 4 and (L.at(L.H, *q) >= walk - 4 or D(q[0] - x, q[1] - z) <= r + 4)): continue      # (a gap of a block or two is bridged)
                    was[q] = p; n.append(q)
            Q = n
        if path is None: return None
        while was[path[-1]]: path.append(was[path[-1]])
        h = walk - 1
    else:
        best = []                                                           # through the wall from the yard behind it, on whichever side that is soonest
        for f, (dx, dz) in DIRS.items():
            if dx * look[0] + dz * look[1] > .4: continue
            for n in range(r + 4, r + 24):                                   # (past its own foot, and inside: not out on the bank of the moat)
                y = None if L.at(L.into, x + dx * n, z + dz * n) < 5 else next((y for y in list(range(1, 9)) + list(range(9, min(28, wall + 6))) if (x + dx * n, y, z + dz * n) in R), None)
                if y is not None: best.append((n, f, y)); break
        if len(best) <= int(how[-1]): return None
        n, inn, y = sorted(best)[int(how[-1])]; yard = (n, y); h = y - 1 if y >= 8 else (walk - 1) if walk else max(9, min(16, wall + 1))      # (a terrace behind the wall: straight out from it)
        if y < 8 and h - y < 5: h = y + 6
    dx, dz = DIRS[inn]
    fl = {q for q in ({yard[1] - 1} if yard else set()) | set(range(6, h, 6)) if 0 < q < h - 2}
    k.tower(x, z, r, 0, h, shape=shape, belts=(max(6, h - 6),) if h > 11 else (), foot=1.4 if head else 2.2, footh=5 if head else 9, head=head, headh=3, win=0, roof=None, crown=True,
            floors=tuple(sorted(fl)), n=8)
    if yard and yard[1] < h:                                                # its ladder on the side across from the way in (where they fell together the way cut off its lowest rungs)
        q = next((q for q in range(r, 1, -1) if 'ladder' in (g.get(x + dx * q, h - 1, z + dz * q) or '')), None)
        if q:
            W = Mat('wall')
            for v in range(1, h + 1):
                g.set(x + dx * q, v, z + dz * q, '#floor' if v in fl or v == h else AIR); a, b = x - dx * q, z - dz * q
                if g.empty(a - dx, v, b - dz) or 'glass' in (g.get(a - dx, v, b - dz) or ''): g.set(a - dx, v, b - dz, W.b)
                g.set(a, v, b, 'ladder[facing=%s,waterlogged=false]' % inn)
    if path:
        for p in path:                                                      # three broad where it goes through the parapets
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    a, b = p[0] + i, p[1] + j
                    if (i or j) and (L.at(L.into, a, b) > 4 or (a, b) in no or (a, walk, b) in R): continue
                    if (i, j) == (0, 0) and (g.empty(a, h, b) or not (a, walk, b) in R): g.set(a, h, b, '#floor')
                    for v in range(1, 4):
                        if not g.empty(a, h + v, b) and (v == 1 or 'light' not in g.get(a, h + v, b)): g.set(a, h + v, b, AIR)
    else:
        n, y = yard
        for m in range(max(1, r - 2), n):
            a, b = x + dx * m, z + dz * m
            if m > r + 2 and (a, y, b) in R and L.at(L.into, a, b) >= 5: break                          # (in the open already: what was built on there stood across the yard)
            for q in (-1, 0, 1):
                u, w = a + (q if dz else 0), b + (q if dx else 0)
                if m >= r - 1 and (g.empty(u, y - 1, w) or q == 0): g.set(u, y - 1, w, '#floor' if q == 0 else T.b)
                if q == 0:
                    for v in range(3): g.set(u, y + v, w, AIR)
                elif m >= r - 1:
                    for v in range(3):
                        if g.empty(u, y + v, w) and L.at(L.into, u, w) < 7 and L.at(L.H, u, w) >= y + 3 and (u, y, w) not in R: g.set(u, y + v, w, T.b)
            if m >= r - 1 and g.empty(a, y + 3, b) and L.at(L.into, a, b) < 5 and L.at(L.H, a, b) >= y + 3: g.set(a, y + 3, b, T.b)
    for a in range(-2, 3):                                                  # the gun's bed
        for b in range(-2, 3):
            if abs(a) + abs(b) < 4: g.set(x + a, h, z + b, T.b)
    return dict(at=(x, h + 1, z), look=[int(round(v * 10)) for v in look], how=how)


def places(k, R, way, posts, top, looks, bad, mortars=4):
    """The rest of them, in the castle as it can be walked: ([close-in guns], [launchers], [mortars]), each (x, y, z, whither x, whither z). way: where the army comes along."""
    from housekit import is_open
    g = k.g; L = Land(k); C, ZG = k.gate['x'], k.gate['z']; w = {(x + i, z + j) for x, y, z in way for i in range(-3, 4) for j in range(-3, 4)}; w |= {(C + i, z) for i in range(-9, 10) for z in range(ZG - 5, ZG + 30)}
    works = [q['at'] for q in k.works + k.sky]; taken = [tuple(c) for c in works] + [tuple(c) for c in k.guns]
    def ok(x, y, z): return is_open(g.get(x, y, z)) and is_open(g.get(x, y + 1, z)) and top.get((x, z), 0) <= y and not is_open(g.get(x, y - 1, z)) and 'water' not in str(g.get(x, y - 1, z)) and not any(q in str(g.get(x, y, z)) for q in ('door', 'ladder', 'lantern', 'torch', 'carpet'))
    flat = lambda c, n: all(ok(c[0] + i, c[1], c[2] + j) for i in range(-n, n + 1) for j in range(-n, n + 1))
    free = [c for c in sorted(R) if (c[0], c[2]) not in w and not L.at(L.out, c[0], c[2], True) and flat(c, 1) and all(math.dist(c, q) >= 3.5 for q in posts) and all(math.dist(c, q) > 7 for q in works)]
    mid = (L.lo[0] + L.W / 2, L.lo[2] + L.D / 2)
    def spread(cs, n, gain, gap, same):
        out = []; cs = list(cs)
        if not cs: return out
        A = np.array(cs, float); v0 = np.array([gain(c) for c in cs]); d = np.full(len(cs), 60.)
        for q in same: d = np.minimum(d, np.linalg.norm(A - np.array(q[:3], float), axis=1))
        hard = np.full(len(cs), 99.)
        for q in taken: hard = np.minimum(hard, np.linalg.norm(A - np.array(q[:3], float), axis=1))
        while len(out) < n:
            v = np.where((hard > 6) & (d > gap), np.minimum(d, 60) + v0, -1e9); i = int(v.argmax())
            if v[i] < -1e8: break
            c = cs[i]; out.append(c); taken.append(c); q = np.array(c, float); e = np.linalg.norm(A - q, axis=1); d = np.minimum(d, e); hard = np.minimum(hard, e)
        return out
    def away(c):
        q = np.array((c[0] - mid[0], c[2] - mid[1])); q = q / max(1., np.hypot(*q)); return [int(round(v * 10)) for v in q]
    given = [q['at'] for q in k.sky]; taken += given; aa = watch(L, [c for c in free if all(math.dist(c, q) > 7 for q in given)], taken, bad, given); bed(k, [c for c in aa if c not in given])
    # the launchers: on the walls, where one looks down and out over the edge
    edge = [c for c in free if 6 <= c[1] <= 30 and L.at(L.into, c[0], c[2]) <= 9 and looks(c)]; tow = spread(edge, 6, lambda c: 0, 14, [q for q in k.guns])
    def out(c):
        s = looks(c); q = np.array(away(c), float); return max(s, key=lambda f: f[0] * q[0] + f[1] * q[1]) if s else (0, 1)
    # mortars: in the open, down in the yards, behind the walls and not under them
    yard = [c for c in free if c[1] <= 12 and flat(c, 1) and L.at(L.into, c[0], c[2]) >= 9]; mo = spread(yard, mortars, lambda c: -.8 * c[1] - .1 * abs(c[2] - mid[1]), 20, [])
    # never fewer than the release before had (r115; "お城はガッチガチに防御固めときたい"): what the bastions moved apart cost is made up on the walls
    import json; want = json.load(open(os.path.join(HERE, 'stores114.json'))).get(k.dir, {}).get('arms', 0) - len(aa) - len(k.works) - len(tow) - len(k.guns) - len(mo)
    if want > 0:
        more = spread([c for c in free if c[1] >= 6 and not L.at(L.out, c[0], c[2], True)], min(want, 16 - len(aa)), lambda c: .3 * c[1], 11, aa); bed(k, more); aa = list(aa) + more; want -= len(more)
    if want > 0: tow = tow + spread(edge, want, lambda c: 0, 9, [q for q in k.guns])
    k.watched = L.watched; return [list(c) + away(c) for c in aa], [list(c) + [10 * v for v in out(c)] for c in tow], [list(c) + away(c) for c in mo]


def sees(L, c, T):
    """Which of these points in the air a gun there has a clear line to: over the roofs, by the height of everything."""
    a = np.array((c[0] + .5, c[1] + 2.5, c[2] + .5)); d = T - a; n = np.maximum(2, np.ceil(np.hypot(d[:, 0], d[:, 2])).astype(int)); out = np.ones(len(T), bool)
    for i in range(len(T)):
        t = np.arange(2, n[i]) / n[i]; x = np.floor(a[0] + d[i, 0] * t).astype(int) - L.lo[0]; z = np.floor(a[2] + d[i, 2] * t).astype(int) - L.lo[2]; ok = (x >= 0) & (x < L.W) & (z >= 0) & (z < L.D); y = a[1] + d[i, 1] * t
        out[i] = not (L.H[x[ok], z[ok]] >= y[ok]).any()
    return out


NEED, LEAST, MOST = 3, 8, 14


def air(L):
    """Sixteen sides, low and high, and over the roofs themselves: (the points, of which side each)."""
    cx, cz = L.lo[0] + L.W / 2, L.lo[2] + L.D / 2; T = []; S = []
    for i in range(16):
        q = 2 * math.pi * i / 16; dx, dz = math.sin(q), math.cos(q); e = min((L.W / 2) / max(1e-6, abs(dx)), (L.D / 2) / max(1e-6, abs(dz)))
        for far, y in ((26, 24), (40, 44), (8, 60)): T.append((cx + dx * (e + far), y, cz + dz * (e + far))); S.append(i)
    m = float(np.percentile(L.H[~L.out], 90))
    for a in (-.3, 0, .3):
        for b in (-.3, 0, .3): T.append((cx + a * L.W, max(L.H.max() + 8., m + 30), cz + b * L.D)); S.append(-1)
    return np.array(T, float), np.array(S)


def watch(L, free, taken, bad, given):
    """(The user: "今だったら城の裏手からドラゴン何体かやってきたら結構ヤバいでしょ") The close-in guns: from sixteen sides, low and high, and over the roofs themselves, three of them at the least have whatever comes in their sights; then as far from one another as may be.
    given: those that stand on bastions and gun towers already (arm); the rest find a level place on a terrace or in a court."""
    T, S = air(L); net = {}
    for c in free:                                                          # the free places thinned to a net of seven blocks, the highest of each
        q = (c[0] // 7, c[2] // 7)
        if all(math.dist(c, o) > 6 for o in taken) and (q not in net or c[1] > net[q][1]): net[q] = c
    cs = list(net.values()); M = np.array([sees(L, c, T) for c in cs]) if cs else np.zeros((0, len(T)), bool); have = sum((sees(L, c, T).astype(int) for c in given), np.zeros(len(T), int)); out = list(given)
    while cs and len(out) < MOST:
        if len(out) >= LEAST and (have >= NEED).all(): break
        gain = (M & (have < NEED)).sum(1) + .02 * M.sum(1) + np.array([.12 * min(60, min([math.dist(c, o) for o in out] or [60])) for c in cs]) + np.array([.03 * min(40, c[1]) for c in cs]); gain = np.where([all(math.dist(c, o) > 11 for o in out) and all(math.dist(c, o) > 6 for o in taken) for c in cs], gain, -1.); i = int(gain.argmax())
        if gain[i] < 0: break
        out.append(cs[i]); taken.append(cs[i]); have += M[i]
    low = sorted({int(s) for s, h in zip(S, have) if h < NEED}); L.watched = (int(have.min()), len(out), low)
    if have.min() < 2: bad.append('whatever comes from %s is seen by %d close-in guns only' % (sorted({int(s) for s, h in zip(S, have) if h < 2}), have.min()))
    return out


def bed(k, cs):
    """The close-in gun's stone bed, let into the floor."""
    b = Mat('trim'); P = k.roles.get('trim'); n = P[0][0] if P else 'stone_bricks'; s = n if ':' in n else 'minecraft:' + n
    for x, y, z in cs:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): k.g.set(x + i, y - 1, z + j, s)
