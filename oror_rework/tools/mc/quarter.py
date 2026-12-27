"""quarter.py (r114, the user: "ちょっと余白が多いし サイズが統一されすぎてるかな もっと多様でいいよ"): the wards of a great castle built up. A castle of a king was a town: the country's own houses, shops, halls and sheds (town_*.py, shops.py) stand in it, wall to wall, large beside small, their fronts to lanes and squares.
pack() looks at what ground is open and level, keeps free what leads to a door, a stair or a gate, and sets houses where they fit closest to what stands, as long as every lane still leads everywhere."""
import random
import numpy as np
from scipy import ndimage
import dyes, shops, townlook

FACE = {'south': 'west', 'west': 'north', 'north': 'east', 'east': 'south', 'up': 'up', 'down': 'down'}
AX = {'x': 'z', 'z': 'x', 'y': 'y'}
_seen, _lib = {}, {}


def turned(s, t):
    """A block's state after t quarter turns (what looked south looks west)."""
    if not t or '[' not in s: return s
    if (s, t) in _seen: return _seen[(s, t)]
    n, ps = s[:-1].split('[', 1); P = dict(q.split('=') for q in ps.split(','))
    for _ in range(t):
        Q = dict(P)
        if P.get('facing') in FACE: Q['facing'] = FACE[P['facing']]
        if P.get('axis') in AX: Q['axis'] = AX[P['axis']]
        if 'rotation' in P: Q['rotation'] = str((int(P['rotation']) + 4) % 16)
        if 'north' in P and 'south' in P:
            for a in ('south', 'west', 'north', 'east'): Q[FACE[a]] = P[a]
        P = Q
    r = n + '[' + ','.join('%s=%s' % q for q in P.items()) + ']'; _seen[(s, t)] = r; return r


class Piece:
    def __init__(self, nm, cells, be, door):
        lo = [min(p[i] for p in cells) for i in (0, 2)]; hi = [max(p[i] for p in cells) for i in (0, 2)]
        self.nm, self.w, self.d = nm, hi[0] - lo[0] + 1, hi[1] - lo[1] + 1; self.c = {(x - lo[0], y, z - lo[1]): s for (x, y, z), s in cells.items()}; self.be = {(x - lo[0], y, z - lo[1]): v for (x, y, z), v in be.items()}; self.door = door - lo[0]

    def size(self, t): return (self.w, self.d) if t % 2 == 0 else (self.d, self.w)

    def at(self, t):
        w, d = self.w, self.d; f = (lambda x, z: (x, z), lambda x, z: (d - 1 - z, x), lambda x, z: (w - 1 - x, d - 1 - z), lambda x, z: (z, w - 1 - x))[t]
        for (x, y, z), s in self.c.items(): a, b = f(x, z); yield (a, y, b), turned(s, t), self.be.get((x, y, z))


def library(P):
    """The country's plans, as they are when finished."""
    n = P['dir']
    if n not in _lib:
        L = {}
        for b, _left in list(townlook.TOWNS[n](P)) + shops.shops(P):
            if b.nm in ('gate', 'bastion', 'corner'): continue
            L[b.nm] = Piece(b.nm, dict(b.g.c), dict(b.g.be), b.start[0])
        _lib[n] = L
    return _lib[n]


def tint(country, rng):
    """One of the street's colours for a house (dyes.py)."""
    m = {}
    for g in dyes.DYES.get(country, []): m |= rng.choice(g) or {}
    return m


def dyed(s, m):
    if not m: return s
    p = s.startswith('minecraft:'); q = s[10:] if p else s; n, b, r = q.partition('['); n = m.get(n, n); return ('minecraft:' if p else '') + n + b + r


GROUND = ('#pave', '#sand', '#flag', 'white_terracotta', 'light_blue_terracotta', 'minecraft:white_terracotta', 'minecraft:light_blue_terracotta')
ORDER = ('tavern', 'shop_1', 'home_3', 'cot_1', 'forge', 'store', 'barracks', 'hall_2', 'home_2', 'hall_4', 'shop_4', 'home_1', 'cot_3', 'hall_1', 'shop_5', 'hall_3', 'hall_5', 'shop_2', 'shop_3', 'cot_2')


def area(M, w, d):
    """How many of M's cells lie in the rectangle w by d from each place."""
    Wd, Dp = M.shape; A = np.full((Wd, Dp), -1)
    if w > Wd or d > Dp: return A
    S_ = np.zeros((Wd + 1, Dp + 1), int); S_[1:, 1:] = M.cumsum(0).cumsum(1); A[:Wd - w + 1, :Dp - d + 1] = S_[w:, d:] - S_[:-w, d:] - S_[w:, :-d] + S_[:-w, :-d]; return A


OUT = ((0, 1), (-1, 0), (0, -1), (1, 0))


class Yard:
    """What ground of a castle is open: F open and walked, L how high, hold: to be left open."""
    def __init__(self, k, fields, keep=(), seed=1, ground=GROUND, walk=None):
        import grandmarks
        g = self.g = k.g; self.k = k; self.rng = random.Random(seed * 7919 + 13); lo, hi = k.bounds(); ox, oz = self.ox, self.oz = lo[0] - 2, lo[2] - 2; Wd, Dp = self.shape = hi[0] - lo[0] + 5, hi[2] - lo[2] + 5
        T = np.full((Wd, Dp), -999); G = np.zeros((Wd, Dp), bool)
        for (x, y, z), s in g.c.items():
            if s in ('air', 'minecraft:air'): continue
            if y > T[x - ox, z - oz]: T[x - ox, z - oz] = y; G[x - ox, z - oz] = s.split('|')[0].split('[')[0] in ground
        self.L = L = np.where(G, T, -999); F = G.copy(); R = grandmarks.walker(k).reach() if walk is None else walk; way = np.zeros_like(F); lv = {}
        for x, y, z in R:
            a, b = x - ox, z - oz
            if 0 <= a < Wd and 0 <= b < Dp:
                lv.setdefault((a, b), []).append(y)
                if F[a, b] and L[a, b] == y - 1: way[a, b] = True
        hold = np.zeros_like(F)                                         # beside where one goes in, up or down it stays open, two paces deep
        for (a, b), ys in lv.items():
            if F[a, b] and L[a, b] == ys[0] - 1: continue
            for da, db in OUT:
                p, q = a + da, b + db
                if 0 <= p < Wd and 0 <= q < Dp and F[p, q] and any(abs(y - 1 - L[p, q]) <= 1 for y in ys): hold[max(0, p - 1):p + 2, max(0, q - 1):q + 2] = True; hold[max(0, min(p, p + 2 * da)):max(p, p + 2 * da) + 1, max(0, min(q, q + 2 * db)):max(q, q + 2 * db) + 1] = True
        may = np.zeros_like(F)
        for x0, z0, x1, z1 in fields: may[max(0, x0 - ox):max(0, x1 - ox + 1), max(0, z0 - oz):max(0, z1 - oz + 1)] = True
        for x0, z0, x1, z1 in keep: hold[max(0, x0 - ox):max(0, x1 - ox + 1), max(0, z0 - oz):max(0, z1 - oz + 1)] = True
        if k.gate: hold[max(0, k.gate['x'] - 4 - ox):k.gate['x'] + 5 - ox, max(0, k.gate['z'] - 9 - oz):] = True                     # the way in, and what leads to it
        self.F = F & way; self.may, self.hold, self.lanes, self.gap = may, hold, np.zeros_like(F), np.zeros_like(F)

    def place(self, w, d, t, lane, tries=6, wild=5.):
        """The best place for something w by d (as it stands turned) that looks towards OUT[t]: (score, a, b, y), a and b in the map."""
        F, L = self.F, self.L; dx, dz = OUT[t]; free = F & self.may & ~self.hold & ~self.lanes & ~self.gap; best = None; Wd, Dp = self.shape
        if not free.any(): return None
        B = np.pad(np.pad(~F, 1, constant_values=True).cumsum(0).cumsum(1), ((1, 0), (1, 0))); rect = lambda x0, z0, x1, z1: B[x1 + 1, z1 + 1] - B[x0, z1 + 1] - B[x1 + 1, z0] + B[x0, z0]
        for y in {int(v) for v in np.unique(L[free])}:
            ok = area(free & (L == y), w, d) == w * d
            if not ok.any(): continue
            st = area(F & (L == y), *((w, lane) if dz else (lane, d))); a, b = np.nonzero(ok); sa, sb = (a, b + d) if dz > 0 else (a, b - lane) if dz < 0 else (a - lane, b) if dx < 0 else (a + w, b)
            q = (sa >= 0) & (sb >= 0) & (sa < Wd) & (sb < Dp); a, b, sa, sb = a[q], b[q], sa[q], sb[q]; q = st[sa, sb] == (w if dz else d) * lane; a, b = a[q], b[q]
            if not len(a): continue
            A_, C_ = a + 1, b + 1; score = rect(A_ - 1, C_ - 1, A_ + w, C_ + d) - rect(A_, C_, A_ + w - 1, C_ + d - 1) + np.array([self.rng.random() * wild for _ in a])
            for j in np.argsort(-score)[:tries]:
                if (best is None or score[j] > best[0]) and joined(F & (L == y), self.hold | self.lanes, int(a[j]), int(b[j]), w, d, dx, dz, lane): best = (float(score[j]), int(a[j]), int(b[j]), y); break
        return best

    def take(self, a, b, w, d, t, lane):
        dx, dz = OUT[t]; self.F[a:a + w, b:b + d] = False; self.gap[max(0, a - 1):a + w + 1, max(0, b - 1):b + d + 1] = True       # (r115, the user: "なんか一部の建物重なってない？") an alley's breadth about every house: no eaves in another's roof
        sa, sb, sw, sd = (a, b + d, w, lane) if dz > 0 else (a, b - lane, w, lane) if dz < 0 else (a - lane, b, lane, d) if dx < 0 else (a + w, b, lane, d); self.lanes[sa:sa + sw, sb:sb + sd] = True

    def houses(self, most=40, each=None, order=ORDER, lane=2, high=99, colour=True):
        lib = library(self.k.P); out = []; used = {}; [used.__setitem__(q[0], used.get(q[0], 0) + 1) for q in getattr(self.k, 'packed', [])] if False else None; big = ('tavern', 'home_3', 'forge', 'store', 'barracks', 'hall_2', 'hall_4', 'tower', 'hall_1'); names = [n for n in order if n in lib and max(y for _x, y, _z in lib[n].c) <= high]
        while len(out) < most:
            put = 0
            for n in names:
                if len(out) >= most: break
                if used.get(n, 0) >= (each or {}).get(n, 2 if n in big else 4): continue
                pc = lib[n]; best = None
                for t in range(4):
                    r = self.place(*pc.size(t), t, lane)
                    if r and (best is None or r[0] > best[0]): best = (*r, t)
                if best is None: continue
                _, a, b, y, t = best; w, d = pc.size(t); m = tint(self.k.P['dir'], self.rng) if colour and n in dyes.HOUSES else {}
                for (x, h, z), s, be in pc.at(t):
                    if s in ('air', 'minecraft:air') and h: continue
                    self.g.set(x + a + self.ox, y + h, z + b + self.oz, dyed(s, m), be)
                self.take(a, b, w, d, t, lane); out.append((n, a + self.ox, b + self.oz, t)); used[n] = used.get(n, 0) + 1; put += 1
            if not put: break
        self.k.packed = getattr(self.k, 'packed', []) + out; return out

    def sheds(self, most=40, lane=1, sizes=((13, 5), (11, 5), (9, 5), (11, 4), (7, 5), (9, 4), (7, 4), (5, 5), (5, 4))):
        """Lean-tos against the walls: stables, carts' roofs, potters, wood, a cookhouse; no two alike beside each other."""
        out = []
        while len(out) < most:
            put = 0
            for (w0, d0) in sizes:
                best = None
                for t in range(4):
                    w, d = (w0, d0) if t % 2 == 0 else (d0, w0); r = self.place(w, d, t, lane)
                    if r and (best is None or r[0] > best[0]): best = (*r, t)
                if best is None or len(out) >= most: continue
                _, a, b, y, t = best; w, d = (w0, d0) if t % 2 == 0 else (d0, w0); shed(self.k, a + self.ox, y, b + self.oz, w0, d0, t, len(out) + self.rng.randrange(3), self.rng); self.take(a, b, w, d, t, lane); out.append((w0, d0)); put += 1
            if not put: break
        self.k.sheds = getattr(self.k, 'sheds', 0) + len(out); return out

    def bits(self, kinds, fields=None, most=70):
        """What stands about - beds, wells, carts, booths, barrels - each where it closes no way."""
        n = miss = 0; may = self.may
        if fields:
            self.may = np.zeros_like(may)
            for x0, z0, x1, z1 in fields: self.may[max(0, x0 - self.ox):max(0, x1 - self.ox + 1), max(0, z0 - self.oz):max(0, z1 - self.oz + 1)] = True
        while n < most and miss < 8:
            r, fn = self.rng.choice(kinds); w = 2 * r + 1; t = self.rng.randrange(4); p = self.place(w, w, t, 1, 4, 9.)
            if p is None: miss += 1; continue
            _, a, b, y = p; fn(self.k, a + r + self.ox, b + r + self.oz, y, r); self.F[a:a + w, b:b + w] = False; n += 1
        self.may = may; return n


def of(k, *names):
    """The first of these roles the plan has."""
    return next((n for n in names if n in k.roles), next(iter(k.roles)))


def shed(k, x0, y, z0, w, d, t, kind, rng):
    """A roof that falls towards the front on a row of posts, a wall behind and beside; what it is for tells what is in it."""
    import fillyard as FY
    g = k.g; P = k.P; at = lambda u, v: ((x0 + u, z0 + v), (x0 + d - 1 - v, z0 + u), (x0 + w - 1 - u, z0 + d - 1 - v), (x0 + v, z0 + w - 1 - u))[t]; F = ('south', 'west', 'north', 'east')[t]; back = {'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}[F]
    post = of(k, 'beam', 'wood', 'timber', 'panel', 'trim', 'wall'); roof = of(k, 'roof', 'tile', 'wall'); base, floor, wall = '#' + of(k, 'base', 'stonew', 'trim', 'wall'), '#' + of(k, 'floor', 'pave', 'wood'), '#' + of(k, 'wall', 'white', 'panel'); h = 4 if d > 4 else 3; put = lambda u, h_, v, s, be=None: g.set(at(u, v)[0], y + h_, at(u, v)[1], turned(s, t) if s[0] != '#' else s, be)
    for u in range(w):
        for v in range(d):
            e = u in (0, w - 1); b = v == 0; put(u, 0, v, base if e or b else floor)
            for q in range(1, h + 1):
                if b: put(u, q, v, wall)
                elif e and v < d - 1: put(u, q, v, wall if q < h or v < d - 2 else 'air')
            top = h + 1 + (d - 1 - v) * .5; i = int(top)                # the roof, half a block a pace
            put(u, i, v, '#%s|sb|bottom' % roof if top == i else '#' + roof if False else '#%s|sb|top' % roof)
            if b and top != i: put(u, i, v, '#' + roof)
        if u % 4 == 0 or u == w - 1: [put(u, q, d - 1, '#' + post) for q in range(1, h + 1)]
        elif d > 3: put(u, h, d - 1, '#%s|sb|top' % post)
    k_ = kind % 7; bar = ('barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); inside = range(1, w - 1); fence = P.get('fence', 'spruce_fence')
    if k_ == 0:                                                         # stalls for horses
        for u in inside:
            if u % 3 == 0: [put(u, 1, v, fence) for v in range(1, d - 1)]
            elif u % 3 == 1: put(u, 1, 1, 'hay_block[axis=y]')
            else: put(u, 0, 1, 'coarse_dirt')
    elif k_ == 1:                                                       # wood, cut and stacked
        lg = P['log'] if 'log' in P else 'spruce_log'
        for u in inside: [put(u, q, 1, lg.split('[')[0] + '[axis=z]') for q in range(1, 3 if u % 3 else 4)]
    elif k_ == 2: [put(u, 1, 1, *(bar if u % 2 else ('hay_block[axis=x]',))) for u in inside]; [put(u, 2, 1, *bar) for u in inside if u % 4 == 1]
    elif k_ == 3:                                                       # a workshop
        for u, s in zip(inside, ('smithing_table', 'crafting_table', 'grindstone[face=floor,facing=south]', 'stonecutter[facing=south]', 'loom[facing=south]', 'cartography_table', 'fletching_table', 'crafting_table')): put(u, 1, 1, s)
    elif k_ == 4:                                                       # a cookhouse
        for u in inside: put(u, 1, 1, *(('smoker[facing=south,lit=false]', {'id': 'minecraft:smoker'}) if u % 4 == 1 else ('furnace[facing=south,lit=false]', {'id': 'minecraft:furnace'}) if u % 4 == 2 else ('water_cauldron[level=3]',) if u % 4 == 3 else bar))
    elif k_ == 5:                                                       # arms: racks, targets, chests of shot
        for u in inside: put(u, 1, 1, *(('target[power=0]',) if u % 4 == 1 else bar if u % 4 == 3 else ('chiseled_bookshelf[facing=south,slot_0_occupied=false,slot_1_occupied=false,slot_2_occupied=false,slot_3_occupied=false,slot_4_occupied=false,slot_5_occupied=false]', {'id': 'minecraft:chiseled_bookshelf'}) if False else (fence,)))
        k.chest(*at(w // 2, 1)[:1], y + 1, at(w // 2, 1)[1], F)
    else:                                                               # the guard's beds
        for u in inside:
            if u % 2: X, Z = at(u, 2); (k.bed(X, y + 1, Z, back) if d > 4 else put(u, 1, 1, *bar))
    X, Z = at(w // 2, 1); g.put(X, y + h, Z, __import__('grandkit').lantern(P['lamp'], True)) if not g.empty(X, y + h + 1, Z) else None


def pack(k, fields, keep=(), seed=1, most=40, sheds=30, small=40, each=None, order=ORDER, lane=2, high=99, colour=True, ground=GROUND):
    """The whole of it: houses along lanes, small ones where only those fit, lean-tos against what walls are left bare."""
    y = Yard(k, fields, keep, seed, ground); a = y.houses(most, each, order, lane, high, colour); cots = ('cot_1', 'cot_2', 'cot_3', 'shop_3')
    b = y.houses(small, {n: 2 for n in order}, tuple(n for n in order if n not in cots), 1, high, colour) if small else []; c = y.sheds(sheds // 2) if sheds else []       # (then what is left goes to small houses and lean-tos by turns: no row of one and the same)
    b += y.houses(small, {n: 3 for n in cots}, ('shop_3', 'cot_3', 'cot_1', 'cot_2'), 1, high, colour) if small else []; c += y.sheds(sheds - sheds // 2, sizes=((15, 5), (7, 4), (12, 5), (5, 4), (9, 5), (10, 4), (6, 4), (8, 5))) if sheds else []
    k.yard_ = y; k.open_ = int((y.F & y.may).sum()); return a, b, c


def joined(F, must, a, b, w, d, dx, dz, lane):
    """With a house there, do the lanes about it still lead to one another?"""
    x0, x1, z0, z1 = max(0, a - 26), a + w + 26, max(0, b - 26), b + d + 26; A = F[x0:x1, z0:z1].copy(); M = must[x0:x1, z0:z1]; was, _ = ndimage.label(A); A[a - x0:a - x0 + w, b - z0:b - z0 + d] = False; now, n = ndimage.label(A)
    old = was[a - x0, b - z0]; same = (was == old) & A; ids = np.unique(now[same]); ids = ids[ids > 0]
    if len(ids) < 2: return bool(len(ids))
    size = {int(i): int((now == i).sum()) for i in ids}; edge = np.zeros_like(A); edge[0, :] = edge[-1, :] = True; edge[:, 0] = edge[:, -1] = True; main = max(size, key=size.get)
    for i in ids:
        if i != main and (size[int(i)] > 10 or (M & (now == i)).any() or (edge & (now == i)).any()): return False
    s = {(0, 1): (a - x0 + w // 2, b - z0 + d), (0, -1): (a - x0 + w // 2, b - z0 - 1), (-1, 0): (a - x0 - 1, b - z0 + d // 2), (1, 0): (a - x0 + w, b - z0 + d // 2)}[(dx, dz)]
    return 0 <= s[0] < A.shape[0] and 0 <= s[1] < A.shape[1] and now[s] == main
