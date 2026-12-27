"""grandkit.py (r114, the user: "サイズが小さいしチープすぎるんよ もっと美しく マイクラ建築色々調べて学んでみ"): the hands for castles ninety blocks wide.

What was read about how the good builders do it, and where it is in here:
- a wall is put up in ONE stand-in material and painted afterwards (paint): its stones ordered from light to dark, neighbours in the order next to neighbours on the wall, dark at the foot, under eaves and where the rain
  runs off a sill, the rest in slow clouds. Never strewn at random ("splattering"), which is what the small castles did.
- depth has a reason: piers carry, windows lie back in their bays, strings and cornices throw the water off, corbels hold up what juts out (hall, tower, curtain).
- an outline first: one main mass, towers a third to a half of it, no two of one height, steep roofs that come out over the wall and curve at the eaves (roof, spire, sweep).
- few colours: wall, trim, roof, and a little of a fourth.
A place's material is '#role', '#role|st|<facing>|<half>', '#role|sb|<type>', '#role|wl'; roles are given their palettes when the plan is made."""
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from growthgen import stair, lantern, OPP, DIRS, S, connect, SG  # noqa: E402

AIR = 'minecraft:air'
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}; CCW = {v: k for k, v in CW.items()}
ODD = {'stone_bricks': 'stone_brick', 'mossy_stone_bricks': 'mossy_stone_brick', 'deepslate_bricks': 'deepslate_brick', 'deepslate_tiles': 'deepslate_tile', 'polished_blackstone_bricks': 'polished_blackstone_brick', 'bricks': 'brick',
       'nether_bricks': 'nether_brick', 'red_nether_bricks': 'red_nether_brick', 'tuff_bricks': 'tuff_brick', 'mud_bricks': 'mud_brick', 'prismarine_bricks': 'prismarine_brick', 'end_stone_bricks': 'end_stone_brick',
       'quartz_block': 'quartz', 'purpur_block': 'purpur'}
STAIRS = set('stone cobblestone mossy_cobblestone stone_bricks mossy_stone_bricks andesite polished_andesite diorite polished_diorite granite polished_granite cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles '
             'tuff polished_tuff tuff_bricks sandstone smooth_sandstone red_sandstone smooth_red_sandstone bricks mud_bricks nether_bricks red_nether_bricks blackstone polished_blackstone polished_blackstone_bricks prismarine '
             'prismarine_bricks dark_prismarine end_stone_bricks quartz_block smooth_quartz purpur_block cut_copper exposed_cut_copper weathered_cut_copper oxidized_cut_copper waxed_cut_copper waxed_exposed_cut_copper '
             'waxed_weathered_cut_copper waxed_oxidized_cut_copper bamboo_mosaic'.split()) | {w + '_planks' for w in 'oak spruce birch jungle acacia dark_oak mangrove cherry bamboo crimson warped'.split()}
SLABS = STAIRS | {'smooth_stone', 'cut_sandstone', 'cut_red_sandstone'}
WALLS = set('cobblestone mossy_cobblestone stone_bricks mossy_stone_bricks andesite diorite granite cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles tuff polished_tuff tuff_bricks sandstone red_sandstone bricks '
            'mud_bricks nether_bricks red_nether_bricks blackstone polished_blackstone polished_blackstone_bricks prismarine end_stone_bricks'.split())


def stem(n):
    return ODD.get(n) or (n[:-7] if n.endswith('_planks') else n)


SEE = ('air', 'glass', 'pane', 'bars', 'water', 'lava', 'lantern', 'torch', 'chain', 'ladder', 'carpet', 'banner', 'rod', 'leaves', 'vine', 'button', 'candle', 'bell', 'head', 'pot', 'sapling', 'short_grass', 'fern', 'fence', 'trapdoor', 'tulip', 'poppy',
       'dandelion', 'daisy', 'allium', 'bluet', 'cornflower', 'lily', 'rose', 'petals', 'campfire', 'door', 'snow[', 'roots', 'fungus', 'lichen', 'cluster', 'bed')


def B(s):
    return s if s[0] == '#' or ':' in s.split('[')[0] else 'minecraft:' + s       # (r116: the machines of the pack's Create, by their own names)


class Big:
    """A grid as wide as it has to be."""
    def __init__(self, seed=0):
        self.c, self.be, self.rng = {}, {}, random.Random(seed)

    def set(self, x, y, z, s, be=None):
        k = (int(round(x)), int(round(y)), int(round(z)))
        if k[1] < 0 or s is None:
            return
        self.c[k] = B(s)
        if be is not None: self.be[k] = be
        else: self.be.pop(k, None)

    def get(self, x, y, z):
        return self.c.get((x, y, z))

    def empty(self, x, y, z):
        s = self.c.get((x, y, z)); return s is None or s == AIR

    def put(self, x, y, z, s, be=None):
        if self.empty(int(round(x)), int(round(y)), int(round(z))):
            self.set(x, y, z, s, be)

    def box(self, x0, y0, z0, x1, y1, z1, s):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, s)


class Mat:
    """A role's blocks."""
    def __init__(self, role): self.r, self.b, self.wl = role, '#' + role, '#%s|wl' % role
    def st(self, f, half='bottom'): return '#%s|st|%s|%s' % (self.r, f, half)
    def up(self, f): return self.st(f, 'top')
    def sb(self, t='bottom'): return '#%s|sb|%s' % (self.r, t)


def metric(kind):
    if kind == 'oct': return lambda a, b: max(abs(a), abs(b), (abs(a) + abs(b)) / 1.38)
    if kind == 'sq': return lambda a, b: max(abs(a), abs(b))
    return lambda a, b: math.hypot(a, b)


def outward(dx, dz):
    if abs(dx) >= abs(dz): return 'east' if dx > 0 else 'west'
    return 'south' if dz > 0 else 'north'


def lattice(seed):
    return np.random.default_rng(seed).random((64, 64, 64), dtype=np.float32)


def cloud(L, x, y, z, s):
    """Slow noise 0..1 at places x, y, z (arrays), its clouds about s wide."""
    p = [np.asarray(v, dtype=np.float64) / s + 17.3 for v in (x, y, z)]; i = [np.floor(v).astype(int) for v in p]; f = [v - k for v, k in zip(p, i)]; f = [t * t * (3 - 2 * t) for t in f]; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2]) * L[(i[0] + a) & 63, (i[1] + b) & 63, (i[2] + c) & 63]
    return o


class Castle:
    """name, the country's P (its folder, wool, lamp ...), and the roles: role=(stones, options). The first stone is the face, and the face is of one colour. Options: foot = so many courses at the ground of the last stone, eave = a course of the second under what juts out,
    vary = a share of hewn stones of the same colour, lay = 'tile' | 'alt' | 'star' (a pattern), wild = rock and fire, in clouds. (The user, of the castles before: "もっときれいにしてほしい": six stones in clouds on one wall looked like dirt.)"""
    def __init__(self, name, P, seed=0, **roles):
        self.n, self.P, self.dir, self.dark = name, P, P['dir'], P.get('dark', False); self.g = Big(seed); self.roles = {}; self.floors = {}; self.guns = []; self.seed = seed; self.gate = None; self.start = None; self.ball = 'gold_block'
        for k, v in roles.items():
            if k in ('work', 'bracket', 'niche', 'fine', 'frame', 'rims'): setattr(self, k, v); continue
            pal, opt = v if isinstance(v, tuple) else (v, {}); self.roles[k] = (pal.split() if isinstance(pal, str) else pal, dict(opt))

    M = staticmethod(Mat)
    slim, rims = (1.0, 1.0), {}
    mid = (50, 50)                                                      # the flagstones are laid from here

    # ================================================================================================ the ground
    def pave(self, x0, z0, x1, z1, y, s, edge=None, test=None, under=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if test is None or test(x, z):
                    e = edge and (x in (x0, x1) or z in (z0, z1)); self.g.set(x, y, z, edge if e else s(x, z) if callable(s) else s); self.floors[(x, z)] = y
                    if under:
                        for q in range(0, y): self.g.put(x, q, z, under)

    def podium(self, x0, z0, x1, z1, y0, y1, role='base', lean=5, rib=8, top=None, trim='trim', sides='nsew', cut=0):
        """A great foot of masonry, its sides leaning in (one in for every lean up), ribs, a moulding round its top."""
        g, B_, T = self.g, Mat(role), Mat(trim)
        for y in range(y0, y1 + 1):
            o = (y1 - y) // lean
            for x in range(x0 - o, x1 + o + 1):
                for z in range(z0 - o, z1 + o + 1):
                    a, b = min(x - x0, x1 - x), min(z - z0, z1 - z)
                    if cut and a + b < cut - o: continue
                    e = min(a, b) <= -o or cut and a + b <= cut - o
                    if e and y < y1 and (y1 - y + 1) // lean < o + 0 and (y1 - y) % lean == 0 and o:
                        g.set(x, y, z, B_.st(OPP['west' if a <= b and x - x0 == a else 'east' if a <= b else 'north' if z - z0 == b else 'south']))
                    else:
                        g.set(x, y, z, (top or B_.b) if y == y1 else B_.b)
                    if y == y1: self.floors[(x, z)] = y1
                    elif e: self.floors.setdefault((x, z), y0)
        for f, n, at in self.sides(x0, z0, x1, z1, sides):
            for k in range(-1, n + 2):
                x, z = at(k, 1); g.put(x, y1, z, T.up(OPP[f]))
            if rib:
                m = max(1, round((n - 4) / rib))
                for i in range(m + 1):
                    k = round(2 + (n - 4) * i / m)
                    for y in range(y0, y1):
                        o = (y1 - y) // lean + 1 + (1 if y - y0 < 3 else 0)
                        for q in range(1, o + 1):
                            x, z = at(k, q); g.set(x, y, z, T.b if y == y1 - 1 else B_.b)

    def sides(self, x0, z0, x1, z1, which='nsew'):
        """Each side of a square: the way it looks, its length, and where the k-th place stands so far out of it."""
        o = []
        if 'n' in which: o.append(('north', x1 - x0, lambda k, q: (x1 - k, z0 - q)))
        if 's' in which: o.append(('south', x1 - x0, lambda k, q: (x0 + k, z1 + q)))
        if 'w' in which: o.append(('west', z1 - z0, lambda k, q: (x0 - q, z0 + k)))
        if 'e' in which: o.append(('east', z1 - z0, lambda k, q: (x1 + q, z1 - k)))
        return o

    # ================================================================================================ houses of stone
    def bays(self, n, bay):
        """Where the piers stand along a wall of n: the same from both ends."""
        if bay >= 7 and n >= 2 * bay - 2:                                # broad bays all of one even width, so that each window is in the middle of its own; what is over goes to the two at the ends
            best = min(((abs(g - bay) * 2 + abs(e - g) + (e % 2) * 3 + (e < 6) * 9, m, g, e) for m in range(2, n // 5 + 2) for g in (6, 8, 10) for e in [(n - (m - 2) * g) / 2] if e == int(e) and e >= 5), default=None)
            if best: _, m, g, e = best; e = int(e); return [0] + [e + g * i for i in range(m - 1)] + [n]
        m = max(1, round((n - 2) / bay)); b = [0] * (m + 1)
        for i in range(m // 2 + 1):
            b[i] = round(1 + (n - 2) * i / m); b[m - i] = n - b[i]
        return b

    def hall(self, x0, z0, x1, z1, y0, st=(6, 5), bay=6, wide=1, kind='arch', role='wall', trim='trim', sides='nsew', floor='#floor', plinth=2, pier=True, glass='#glass', cornice=True, blind='', open_=(), low=False, attic=True):
        """A house: walls two thick, piers one out, each window back in its bay under an arch, a string at each floor, a cornice on corbels. Returns the height of its top."""
        g, W, T, BS = self.g, Mat(role), Mat(trim), Mat('base'); Y = [y0]
        for h in st: Y.append(Y[-1] + h)
        top = Y[-1]
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                d = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(y0, top + 1):
                    g.set(x, y, z, W.b if d < 2 else floor if y in Y and y - y0 not in open_ and (y < top or attic) else AIR)
        for f, n, at in self.sides(x0, z0, x1, z1, sides):
            inn = OPP[f]; b = self.bays(n, bay)
            for s, h in enumerate(st):
                a, e = Y[s] + (2 if s or low else 3), Y[s + 1] - (4 if bay >= 7 and s == 1 and h >= 9 else 2)
                if f[0] in blind and s == 0: a = e + 1
                for i in range(len(b) - 1):
                    lo, hi = b[i] + 2, b[i + 1] - 2
                    if hi < lo or e - a < 1: continue
                    if hi - lo >= 6: lo += 1; hi -= 1
                    if bay >= 7 and kind != 'rect' and hi - lo >= 2: c2 = (lo + hi) // 2; lo, hi = c2 - 1, c2 + 1 + (lo + hi) % 2      # three broad, quiet wall to either hand
                    for k in range(lo, hi + 1):
                        for y in range(a, e + 1):
                            x, z = at(k, 0); g.set(x, y, z, AIR)
                        x, z = at(k, 0); g.set(x, a, z, T.st(inn)); g.set(x, a - 1, z, T.b)
                        x, z = at(k, 1); g.put(x, a - 1, z, T.up(inn))
                    if hi > lo and kind != 'rect':
                        for k, w in ((lo, CCW[inn]), (hi, CW[inn])):
                            x, z = at(k, 0); g.set(x, e, z, T.st(w if f in ('south', 'north', 'east', 'west') else w, 'top'))
                    m = hi - lo + 1; w = m if bay >= 7 else min(m, max(wide, 1)); w -= (m - w) % 2; w = max(w, 1 if m % 2 else 2 if m > 1 else 1); q0 = lo + (m - w) // 2
                    for k in range(q0, q0 + w):
                        for y in range(a + 1, e + (1 if w == 1 or 0 < k - q0 < w - 1 else 0)):
                            x, z = at(k, -1); g.set(x, y, z, glass)
                    if w > 1:
                        for k, ww in ((q0, CCW[inn]), (q0 + w - 1, CW[inn])):
                            x, z = at(k, -1); g.set(x, e, z, T.st(ww, 'top'))
                    if kind != 'rect' and bay >= 7 and m >= 3 and e - a >= 2: self.casing(at, lo, hi, a, e, inn, f, T, h >= 8 and s == 1)
                if s:
                    for k in range(-1, n + 2):
                        x, z = at(k, 1); g.put(x, Y[s], z, T.up(inn)); x, z = at(k, 0); g.set(x, Y[s], z, T.b) if 0 <= k <= n and bay < 7 else None
            if pier:
                for i, k in enumerate(b):
                    if i in (0, len(b) - 1): continue
                    for y in range(y0, top - 1):
                        x, z = at(k, 1); g.set(x, y, z, T.b if (y - y0) in (0,) or y in Y and bay < 7 else W.b)
                    x, z = at(k, 1); g.set(x, top - 1, z, T.st(inn))
                    for y in range(y0, y0 + min(st[0], 6 if bay < 7 else 4)):
                        x, z = at(k, 2); g.set(x, y, z, BS.b) if y < y0 + min(st[0], 6 if bay < 7 else 4) - 1 else g.set(x, y, z, T.st(inn))
                for k in (0, n):                                       # the corners, clasped
                    for q, o in ((0, 1), (1 if k == 0 else -1, 1)):
                        for y in range(y0, top - 1):
                            x, z = at(k + q, o); g.set(x, y, z, T.b if (y - y0) % 4 < 2 else W.b)
                        x, z = at(k + q, o); g.set(x, top - 1, z, T.st(inn))
                    x, z = at(k - 1 if k == 0 else k + 1, 1)
                    for y in range(y0, top - 2): g.set(x, y, z, T.b if (y - y0) % 4 < 2 else W.b)
                    g.set(x, top - 2, z, T.st(inn))
            for p in range(plinth):
                for k in range(-1, n + 2):
                    x, z = at(k, 1); g.put(x, y0 + p, z, BS.b if p < plinth - 1 else BS.st(inn))
            if cornice:                                                # in layers, each a little farther out: a carved band, teeth, a shelf, its lip
                for k in range(-2, n + 3):
                    x, z = at(k, 1)
                    if -1 <= k <= n + 1: g.put(x, top - 1, z, T.up(inn)) if k % 2 == 0 else None; g.set(x, top, z, T.b)
                    x, z = at(k, 2); g.put(x, top, z, T.sb('top'))
                    if 0 < k < n and 'frieze' in self.roles:
                        x, z = at(k, 0)
                        if g.get(x, top - 2, z) == W.b and g.empty(*(lambda p: (p[0], top - 2, p[1]))(at(k, 1))): g.set(x, top - 2, z, '#frieze')
        return top

    post = None                                                         # the thin posts of its windows, where the wall's own stone has none

    def casing(self, at, lo, hi, a, e, inn, f, T, rich):
        """What stands in a window and round it (the third video: a dark ground, before it tracery; each piece there for something): a mullion and a transom before the glass, a shelf under it, all in the wall's own stone, so that the light draws them and no line does; on the
        chief floor a pediment. Between two of them the wall is left in peace."""
        g = self.g; W = Mat('case' if 'case' in self.roles else 'wall'); m = hi - lo + 1; put = lambda k, o, y, s: g.put(*(lambda p: (p[0], y, p[1]))(at(k, o)), s); fix = lambda k, o, y, s: g.set(*(lambda p: (p[0], y, p[1]))(at(k, o)), s); lft, rgt = CCW[inn], CW[inn]; P_ = self.post or T.wl
        if m % 2: [fix((lo + hi) // 2, 0, y, P_) for y in range(a + 1, e + 1)]
        if e - a >= 4: [fix(k, 0, e - 2, W.sb('top')) for k in range(lo, hi + 1)]
        for k in range(lo, hi + 1): fix(k, 0, a, W.st(inn))
        for k in range(lo - 1, hi + 2): fix(k, 1, a - 1, W.up(inn))
        if rich:
            for k in range(lo - 1, hi + 2): put(k, 1, e + 1, W.sb('top'))
            mid = (lo + hi) / 2
            for k in range(lo - 1, hi + 2):
                d = abs(k - mid); q = m / 2 + .5 - d
                if q >= 0: put(k, 1, e + 2, W.st(rgt if k < mid else lft) if q < 1 else W.b)
                if q >= 1.4: put(k, 1, e + 3, W.sb() if d < .6 and m % 2 or q >= 2 else W.st(rgt if k < mid else lft))

    # ================================================================================================ roofs
    def field(self, H, role='roof', y=0, thick=1.0, under=None):
        """A roof as a sheet over the ground: H[(x, z)] = how high its top is there, in halves; slabs and stairs where they make it smooth, no hole however steep."""
        g, R = self.g, Mat(role); T = {k: round(v * 2) / 2 for k, v in H.items()}
        for (x, z), t in T.items():
            nb = {f: T.get((x + dx, z + dz)) for f, (dx, dz) in DIRS.items()}; ns = [v for v in nb.values() if v is not None]; low = min(ns + [t - thick]) if len(ns) == 4 else min([t - thick] + [v for v in ns if v < t])
            iy = math.ceil(t) - 1; y0 = math.floor(min(low, t - thick) + .001)
            for q in range(max(y0, iy - 40), iy): g.set(x, y + q, z, R.b)
            if t != int(t): g.set(x, y + iy, z, R.sb())
            else:
                hi = max(nb, key=lambda f: -99 if nb[f] is None else nb[f]); back = nb[OPP[hi]]
                g.set(x, y + iy, z, R.st(hi) if nb[hi] is not None and nb[hi] > t and (back is None or back < t) else R.b)
            if under: g.put(x, y + y0 - 1, z, under)
        return T

    def roof(self, x0, z0, x1, z1, y, axis='x', pitch=2.0, over=2, role='roof', trim='trim', fill='#wall', hip=0., ends=(True, True), crest=True, window=True, eave=1.0, dormers=0, chim=()):
        """Two steep sides that ease off at the eaves, bargeboards on the gables, the gable's own wall with a window; a crest along the ridge. hip = how far the ends are hipped."""
        g, T, RR = self.g, Mat(trim), Mat(role); u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); m = (v0 + v1) / 2; P = (lambda u, v: (u, v)) if axis == 'x' else (lambda u, v: (v, u))
        rise = lambda d: d * eave if d <= 2 else 2 * eave + (d - 2) * pitch
        H = {}; e0, e1 = u0 - (over if ends[0] else 0), u1 + (over if ends[1] else 0)
        for u in range(e0, e1 + 1):
            for v in range(v0 - over, v1 + over + 1):
                d = min(v - (v0 - over), (v1 + over) - v)
                if hip: d = min(d, max(0, (min(u - e0, e1 - u)) * hip))
                H[P(u, v)] = 1 + rise(d)
        self.field(H, role, y - 1)
        top = y + rise((v1 - v0) / 2 + over); wx, wz = ('west', 'east') if axis == 'x' else ('north', 'south')
        if not hip:
            for u, f, on in ((u0, wx, ends[0]), (u1, wz, ends[1])):
                if not on: continue
                du = -1 if u == u0 else 1
                for v in range(v0, v1 + 1):
                    hh = int(rise(min(v - v0, v1 - v) + over))
                    for yy in range(y, y + hh):
                        for q in (0, -du): g.set(*self._p(P, u + q, v, yy), fill)
                    if abs(v - m) <= .5 and window and hh > 7:
                        for yy in range(y + 3, y + min(hh - 4, 9)): g.set(*self._p(P, u, v, yy), AIR); g.set(*self._p(P, u - du, v, yy), '#glass')
                        g.set(*self._p(P, u, v, y + 2), T.b); g.put(*self._p(P, u + du, v, y + 2), T.up(OPP[f]))
                for v in range(v0 - over, v1 + over + 1):               # the bargeboard, and what holds it
                    d = min(v - (v0 - over), (v1 + over) - v); t = y + rise(d); uu = u + du * over; pr = y + rise(max(0, d - 1)) if d else t - 1
                    for yy in range(int(pr), int(t) + 1): g.set(*self._p(P, uu, v, yy), T.b)
                    if d and v != m:
                        nf = {('x', True): 'south', ('x', False): 'north', ('z', True): 'east', ('z', False): 'west'}[(axis, v < m)]
                        g.set(*self._p(P, uu, v, int(t)), T.st(nf)); g.put(*self._p(P, uu, v, int(pr) - 1), T.up(OPP[nf]))
        if crest:
            for u in range(e0, e1 + 1):
                if hip and min(u - e0, e1 - u) * hip < (v1 - v0) / 2 + over: continue
                for v in {math.floor(m), math.ceil(m)}:
                    yy = max((q for q in range(int(top) - 2, int(top) + 3) if not g.empty(*self._p(P, u, v, q))), default=int(top)); g.set(*self._p(P, u, v, yy + 1), T.sb() if (u - u0) % 4 else T.b)
                    if (u - u0) % 4 == 0 and v == math.floor(m): g.set(*self._p(P, u, v, yy + 2), self.P.get('finial', 'lightning_rod[facing=up,powered=false,waterlogged=false]'))
        if dormers:
            for i in range(dormers):
                u = round(u0 + (u1 - u0) * (i + .5) / dormers); d = over + 3
                for sgn, f in ((-1, 'north' if axis == 'x' else 'west'), (1, 'south' if axis == 'x' else 'east')):
                    v = v0 + 3 if sgn < 0 else v1 - 3; self.dormer(*self._p(P, u, v, int(y + rise(d)) - 2), f, role, trim)
        for u, side in chim:
            v = m + side * (v1 - v0) * .28
            for q in range(int(y), int(top) + 3):
                for a in (0, 1): g.set(*self._p(P, u + a, round(v), q), Mat('base').b)
            for a in (0, 1): g.set(*self._p(P, u + a, round(v), int(top) + 3), T.sb())
        return int(top)

    @staticmethod
    def _p(P, u, v, y):
        x, z = P(u, v); return x, y, z

    def dormer(self, x, y, z, f, role='roof', trim='trim'):
        """A little gabled window standing out of a roof; x, y, z the foot of its front."""
        g, T, R = self.g, Mat(trim), Mat(role); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); inn = OPP[f]
        for back in range(0, 5):
            for q in (-2, -1, 0, 1, 2):
                a, b = x + sx * q - dx * back, z + sz * q - dz * back
                if abs(q) < 2:
                    for h in range(0, 4):
                        s = ('#glass' if q == 0 and 1 <= h <= 2 else T.b if abs(q) == 1 else '#wall') if back == 0 else AIR if q == 0 and back < 3 else '#wall'
                        if back == 0 or g.empty(a, y + h, b): g.set(a, y + h, b, s)
                r = (DIRS['east' if sx else 'south']); side = ('east' if sx else 'south') if q < 0 else ('west' if sx else 'north')
                hh = 3 + (2 - abs(q))
                for o in ((0, -1) if back == 0 else (0,)):
                    aa, bb = a - dx * o, b - dz * o
                    if back == 0 or g.empty(aa, y + hh, bb): g.set(aa, y + hh, bb, R.st(side) if q else R.b)
        g.set(x + dx, y + 6, z + dz, T.sb()); g.put(x + dx, y - 1, z + dz, T.up(inn)); g.put(x + dx, y, z + dz, T.sb('bottom'))

    def sweep(self, x0, z0, x1, z1, y, over=4, rise=.52, curl=2.5, bend=.03, role='roof', gable=None, ridge='trim', fill='#wall', top=None, reach=8, under='#beam'):
        """An eastern roof, drawn after sections and elevations of real ones (the restoration of the palace gate at Nara, town houses at Kyoto and Takayama; the user: "なんというかエセ日本とか似非中華を見てる気分"): thin at the eaves, flat there and steeper
        towards the ridge, the eaves a straight line that lifts by half a block at its very ends (a whole one where curl is over 1.2: the middle kingdom), the hips a line in the sheet, no row of lumps; one course of ridge.
        gable = 'x'/'z': two gables stand on it (入母屋), a pace back under their verge. Returns the ridge's own height."""
        g, T, R = self.g, Mat(ridge), Mat(role); X0, Z0, X1, Z1 = x0 - over, z0 - over, x1 + over, z1 + over; W_, D_ = X1 - X0, Z1 - Z0; cap = top if top is not None else 99
        r_ = min(.6, max(.4, rise * .85)); up = lambda d: r_ * d + bend * d * d; half = (D_ if gable != 'z' else W_) / 2 if gable else min(W_, D_) / 2
        gi = over + 1 if min(W_, D_) > 9 else over; far = 1.2 < curl; H = {}
        hs = [.5]                                                       # half a block a step, a whole one where the true curve has run ahead: never a flat between two jumps
        for d in range(1, int(max(W_, D_) / 2) + 3): hs.append(hs[-1] + (1. if .5 + up(d) - hs[-1] >= 1 else .5))
        hh = lambda d: hs[int(d)] if d == int(d) else (hs[int(d)] + hs[int(d) + 1]) / 2 // .5 * .5
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                a, b = min(x - X0, X1 - x), min(z - Z0, Z1 - z); d = min(a, b)
                if gable == 'x' and a >= gi: d = b
                if gable == 'z' and b >= gi: d = a
                if d > cap: continue
                e = max(a, b); H[(x, z)] = (hh(d), d, a, b, (1. if e < 1 else .5 if e < 3 else 0.) if far and d < 2 else 0.)
        lines = {}
        n = gi if gable else int(min(min(W_, D_) // 2, cap))
        for sx in (0, 1):                                               # the hips
            for sz in (0, 1):
                for i in range(0, n + 1): lines[(X1 - i if sx else X0 + i, Z1 - i if sz else Z0 + i)] = 1
        t_ = {q: v[0] + v[4] for q, v in H.items()}
        for (x, z), t in t_.items():
            _, d, a, b, _l = H[(x, z)]; M = Mat(self.rims[role]) if d == 0 and role in self.rims else R; nb = {f: t_.get((x + dx, z + dz)) for f, (dx, dz) in DIRS.items()}; ns = [v for v in nb.values() if v is not None]
            low = min([v for v in ns if v < t] + [t - (.5 if min(a, b) < over and not _l else 1.)]); iy = math.ceil(t) - 1
            for q in range(max(math.floor(low + .001), iy - 40), iy): g.set(x, y + q, z, R.b)
            if t != int(t): g.set(x, y + iy, z, M.sb())
            else:
                hi = max(nb, key=lambda f: -99 if nb[f] is None else nb[f]); back = nb[OPP[hi]]; fx = 'east' if x - X0 == a else 'west'; inn = t_.get((x + DIRS[fx][0], z + (1 if z - Z0 == b else -1)))
                if (x, z) in lines and a == b and inn is not None and inn > t: g.set(x, y + iy, z, M.st(fx))                    # (on the hip it is the cell across the corner that lies higher)
                else: g.set(x, y + iy, z, M.st(hi) if nb[hi] is not None and nb[hi] > t and (back is None or back < t) else M.b)
        if under:                                                       # rafters' ends under the eaves
            for (x, z), t in t_.items():
                a, b = H[(x, z)][2:4]; e = min(a, b)
                if 0 < e < over and max(a, b) > over and (x if b == e else z) % 2 == 0 and t > .5: v = y + math.ceil(t) - 2 + (t != int(t)) * 0; g.put(x, v, z, Mat(under[1:]).sb('top') if under[0] == '#' else under) if v >= y - 1 and e == over - 1 else None
        peak = max(t_.values()); py = y + math.ceil(peak) - 1
        if gable:
            lo, hi = (X0 + gi, X1 - gi) if gable == 'x' else (Z0 + gi, Z1 - gi); m = ((Z0 + Z1) if gable == 'x' else (X0 + X1)) / 2; at = (lambda u, v, q: (u, q, v)) if gable == 'x' else (lambda u, v, q: (v, q, u)); s0, s1 = ('south', 'north') if gable == 'x' else ('east', 'west')
            for u, du in ((lo, -1), (hi, 1)):
                for v in range(math.ceil(m - half), math.floor(m + half) + 1):
                    d = half - abs(v - m)
                    if d < gi: continue
                    t = hh(d); iy = math.ceil(t) - 1; base = math.ceil(hh(gi - 1))
                    for q in range(base, iy - 1): g.set(*at(u, v, y + q), fill)                    # the gable's own wall
                    for o in (1,):                                      # its verge, a pace out
                        nx = hh(d + 1) if abs(v - m) >= 1 else t; c = at(u + du * o, v, y + iy)
                        g.set(*c, T.sb() if t != int(t) else T.st(s0 if v < m else s1) if nx > t else T.b); g.put(*at(u + du * o, v, y + iy - 1), T.up(s1 if v < m else s0)) if t != int(t) and abs(v - m) >= 1 else None
            for u in range(lo - 1, hi + 2):
                for v in {math.floor(m), math.ceil(m)}: c = at(u, v, py); was = g.get(*c) or ''; slab = '|sb|' in was; g.set(*c, T.b); g.set(*at(u, v, py + 1), T.sb()) if half >= 6 else None
            return py + (half >= 6)
        if top is None:                                                 # a hipped ridge, or a point
            ax = 'x' if W_ >= D_ else 'z'; k = min(W_, D_) // 2; a0, a1 = (X0 + k, X1 - k) if ax == 'x' else (Z0 + k, Z1 - k); ms = {math.floor((Z0 + Z1) / 2), math.ceil((Z0 + Z1) / 2)} if ax == 'x' else {math.floor((X0 + X1) / 2), math.ceil((X0 + X1) / 2)}
            for u in range(a0, a1 + 1):
                for v in ms: c = (u, py, v) if ax == 'x' else (v, py, u); g.set(*c, T.b); g.set(c[0], py + 1, c[2], T.sb()) if k >= 6 else None
            return py + (k >= 6)
        return y + math.ceil(hh(min(half, cap)))

    @staticmethod
    def disc(n, shape='round'):
        """The clean plan of a round of n blocks about its middle: whole numbers only, so that no lone block sticks out of its edge."""
        if shape == 'sq': return {(a, b) for a in range(-n, n + 1) for b in range(-n, n + 1)}
        m = int(1.414 * n + .5)
        return {(a, b) for a in range(-n, n + 1) for b in range(-n, n + 1) if abs(a) + abs(b) <= m} if shape in ('oct', 'spire') else {(a, b) for a in range(-n, n + 1) for b in range(-n, n + 1) if math.hypot(a, b) <= n + .35}

    def spire(self, cx, cz, r, y, h, role='roof', shape='round', flare=1.3, p=1.0, tip=None, lucarne=True, trim='trim', ball=None):
        """A steep roof on a tower: rings of eight straight sides, each drawn in by one block over the last and rounded off with stairs, eased out at the eaves; hollow, a ball and a point.
        slim: how much taller, and how far it is drawn in between eaves and point (a needle, not a cone)."""
        if r >= 3: h = int(h * self.slim[0]); p = self.slim[1] if p == 1.0 else p
        g, R, T = self.g, Mat(role), Mat(trim); e = max(1, int(round(r + flare))); r0 = max(1, int(math.floor(r + .5))); kind = 'sq' if shape == 'sq' else 'spire'; m = lambda n: int(1.414 * n + .5)
        def ring(k):                                                    # by halves: first the corners go in, then the sides
            n = (k + 1) // 2; D_ = self.disc(n, kind)
            return D_ if k % 2 == 0 or kind == 'sq' or n < 3 else {q for q in D_ if abs(q[0]) + abs(q[1]) <= m(n - 1) + 1}
        N = [2 * e] + [max(0, min(2 * r0, int(math.ceil(2 * r0 * max(0., 1 - (i - 1) / h) ** p - .001)))) for i in range(1, h + 1)] + [-1]; N = [k + k % 2 if k < 5 and k > 0 else k for k in N]
        for i in range(h + 1):
            a, b = ring(N[i]), ring(N[i + 1]) if N[i + 1] >= 0 else set(); inn = ring(max(0, min(N[i], N[i + 1]) - 2)) if min(N[i], N[i + 1]) >= 2 else set()
            for q in a:
                c = (cx + q[0], y + i, cz + q[1])
                if q not in b and b: g.set(*c, R.st(OPP[outward(*q)]))                    # (the ledge of a ring)
                elif q in inn: g.set(*c, AIR)
                else: g.set(*c, R.b)
        for q in ring(2 * e) - self.disc(r0, kind): g.put(cx + q[0], y - 1, cz + q[1], T.up(OPP[outward(*q)]))        # what the eaves rest on
        if lucarne and r >= 4 and h >= 11 and kind != 'sq':              # to each side a small window in the slope, its hood of tiles
            n = (N[3] + 1) // 2
            for f, (dx, dz) in DIRS.items():
                x, z = cx + dx * n, cz + dz * n
                g.set(x, y + 3, z, '#glass'); g.set(x, y + 4, z, '#glass'); g.set(x + dx, y + 2, z + dz, T.sb('top')); g.set(x + dx, y + 5, z + dz, R.st(OPP[f])); g.set(x, y + 5, z, R.b)
                for q in (-1, 1):
                    for v in (3, 4): g.set(x + abs(dz) * q, y + v, z + abs(dx) * q, R.b)
        for k, s in enumerate(tip or (T.b, ball or self.ball, 'lightning_rod[facing=up,powered=false,waterlogged=false]')): g.set(cx, y + h + 1 + k, cz, s)
        return y + h

    def onion(self, cx, cz, r, y, h, role, rib=None, tip='gold_block', neck=.72, belly=1.16, twist=0., n=8, lat=False, full=.45):
        """A dome that swells and draws in to a point. rib: a second role in n stripes, twisted as they go up; lat: in rings."""
        g, R = self.g, Mat(role); E = None if not rib else Mat(rib)
        def rad(t):
            if t < .30: return r * (neck + (belly - neck) * math.sin(t / .30 * math.pi / 2))
            u = (t - .30) / .70; return r * belly * ((1 - full) * (1 - u) ** .62 * (1 - .55 * u) + full * (1 - u ** 2) ** .62) if u < 1 else 0
        for i in range(h + 1):
            a, b, lo = (float(round(rad(min(1, max(0, (i + o) / h))))) for o in (0, 1, -1)); q = int(a + 1.5); lo = lo if i else 0   # (whole numbers: clean rings)
            for dx in range(-q, q + 1):
                for dz in range(-q, q + 1):
                    d = math.hypot(dx, dz)
                    if d > a + .3: continue
                    if d > min(a, b, lo if i else a) - 1.05 or i == h:
                        an = (math.degrees(math.atan2(dz, dx)) + twist * i) % 360; w = E and (i % 4 < 2 if lat else int(an / (360 / n / 2)) % 2 == 0); M = E if w else R; f = outward(dx, dz)
                        g.set(cx + dx, y + i, cz + dz, M.st(OPP[f]) if d > b + .3 and i > h * .3 and a - b < 1.3 and a > 1 else M.up(OPP[f]) if i and d > lo + .3 and i < h * .3 else M.b)
                    else: g.set(cx + dx, y + i, cz + dz, AIR)
        for k in range(1, 3): g.set(cx, y + h + k, cz, tip)
        g.set(cx, y + h + 3, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); return y + h

    # ================================================================================================ towers
    def tower(self, cx, cz, r, y0, y1, role='wall', trim='trim', shape='round', belts=(10,), foot=2.2, footh=9, head=1, headh=5, win=6, roof=None, crown=True, floors=None, spiral=False, n=4, a0=0, ribs=0, glass='#glass', wh=3, rolef='base', door=None):
        """A tower: a foot that spreads, belts, windows that lie back one over another, a head on corbels with its own ring of windows, merlons or a spire (roof = its height). Within: floors, or a stair that winds up it."""
        g, W, T, F = self.g, Mat(role), Mat(trim), Mat(rolef); D = metric(shape); N = int(r + foot + head + 3); neck = y1 - headh if head else y1; bl = set()
        for b in belts: bl.add(y0 + b if b < 1000 else b)
        fl = set(floors if floors is not None else range(y0 + 6, y1, 6)) if not spiral else set()
        spread = lambda y: round(foot * max(0., 1 - (y - y0) / max(1, footh)) ** 2) if y < y0 + footh else 0
        plinth = next(y for y in range(y0, y1 + 9) if spread(y) == 0) + 1 if foot else y0; last = plinth if foot else y0 - 99; keep = set()            # the foot ends in a course of its own; between the belts there is quiet wall
        for b in sorted(bl):
            if b - last >= 10 and neck - b >= 5: keep.add(b); last = b
        bl = keep | ({plinth} if foot and plinth < neck - 3 else set())
        for y in range(y0, y1 + 1):
            R, nx = r + spread(y), r + spread(y + 1)
            if y > neck: R = r + head
            for dx in range(-N, N + 1):
                for dz in range(-N, N + 1):
                    d = D(dx, dz)
                    if d > R + .32: continue
                    x, z, f = cx + dx, cz + dz, outward(dx, dz); th = r - 1.75 if r >= 4 else r - .75
                    if y > neck: th = r + head - .9
                    if d <= th:
                        g.set(x, y, z, '#floor' if y in fl or y == y0 or y == y1 else AIR); continue
                    if y == neck and head:
                        g.set(x, y, z, T.b); continue
                    if d > nx + .32 and y < neck: g.set(x, y, z, F.st(OPP[f])); continue
                    g.set(x, y, z, T.b if y in bl or y == y1 or y == neck + 1 else F.b if y < plinth else W.b)
            ring = [(dx, dz) for dx in range(-N, N + 1) for dz in range(-N, N + 1) if r + .32 < D(dx, dz) <= r + 1.32]
            if y in bl or y == neck:
                for dx, dz in ring:
                    if y == neck or y in bl: g.put(cx + dx, y, cz + dz, T.up(OPP[outward(dx, dz)]))
            if head and y == neck - 1 and r >= 5:
                for dx, dz in ring:
                    if (dx + dz) % 2 == 0: g.put(cx + dx, y, cz + dz, T.up(OPP[outward(dx, dz)]))
        if ribs:
            for i in range(ribs):
                an = 2 * math.pi * (i + .5) / ribs; q = r + 1
                while D(math.cos(an) * q, math.sin(an) * q) > r + 1.2: q -= .2
                x, z = round(cx + math.cos(an) * q), round(cz + math.sin(an) * q); f = outward(x - cx, z - cz)
                for y in range(y0, neck): g.put(x, y, z, T.b if y in bl else W.b)
        # windows
        if win:
            k = 0; y = y0 + (footh if foot else 0) + 1
            while y + wh < neck - 1:
                for i in range(n):
                    an = (a0 + i * 360 / n) % 360; self.slot(cx, cz, r, y, wh, an, D, glass, T)
                k += 1; y += win
        if head:
            m = max(6, int((r + head) * 2.2) // 2 * 2)
            for i in range(m):
                self.slot(cx, cz, r + head, neck + 2, max(1, headh - 3), i * 360 / m + a0, D, glass if roof else 'air', T, deep=False)
        if spiral: self.wind(cx, cz, y0, y1, r)
        if roof:
            self.spire(cx, cz, r + head, y1 + 1, roof, shape=shape)
        elif crown:
            self.merlons([(cx + dx, cz + dz, outward(dx, dz)) for dx in range(-N, N + 1) for dz in range(-N, N + 1) if r + head - .68 < D(dx, dz) <= r + head + .32], y1 + 1, cx, cz, trim)
        if door:
            o = math.ceil(foot) if foot else 0
            for f in (door if isinstance(door, (list, tuple)) else (door,)): self.arch(cx + DIRS[f][0] * (int(r) + o), y0, cz + DIRS[f][1] * (int(r) + o), f, 0, 3, 4 + o)
        if fl and not spiral and r >= 4: self.rungs(cx, cz, r, y0, y1 if crown and not roof else max([y for y in fl if y <= y1 - 3], default=y0), D, W)
        return y1 + 1

    def rungs(self, cx, cz, r, y0, y1, D, W):
        """A ladder up through a tower's floors, on the side where the wall behind it is whole."""
        g = self.g; best = None
        for f, (dx, dz) in DIRS.items():
            q = int(r)
            while D(dx * q, dz * q) > r - 1.75: q -= 1
            n = sum(1 for y in range(y0 + 1, y1 + 1) if g.empty(cx + dx * (q + 1), y, cz + dz * (q + 1)) or 'glass' in (g.get(cx + dx * (q + 1), y, cz + dz * (q + 1)) or ''))
            if best is None or n < best[0]: best = (n, f, q)
        _, f, q = best; dx, dz = DIRS[f]; x, z = cx + dx * q, cz + dz * q
        for y in range(y0 + 1, y1 + 1):
            s = g.get(x + dx, y, z + dz)
            if s is None or s == AIR or 'glass' in s: g.set(x + dx, y, z + dz, W.b)
            g.set(x, y, z, S('ladder', facing=OPP[f], waterlogged='false'))
        for y in (y1 + 1, y1 + 2): g.set(x, y, z, AIR)

    def slot(self, cx, cz, r, y, h, an, D, glass, T, deep=True):
        """A window in a round wall: it lies back, with a sill before it and a stone over it."""
        g = self.g; a = math.radians(an); q = r + .4
        while D(math.cos(a) * q, math.sin(a) * q) > r + .1 and q > 1: q -= .2
        x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q)
        while D(x - cx, z - cz) > r + .32: x -= (x > cx) - (x < cx); z -= (z > cz) - (z < cz)
        f = outward(math.cos(a), math.sin(a)); dx, dz = DIRS[f]
        for k in range(h):
            if deep and r >= 4 and not g.empty(x - dx, y + k, z - dz): g.set(x, y + k, z, AIR if k < h - 1 else T.up(OPP[f])); g.set(x - dx, y + k, z - dz, glass)
            else: g.set(x, y + k, z, glass)
        if deep: g.set(x, y + h, z, T.b); g.set(x, y - 1, z, T.b); g.put(x + dx, y - 1, z + dz, T.up(OPP[f])) if r >= 6 else None      # (sills on a slender tower were warts)

    def merlons(self, ring, y, cx, cz, trim='trim', role=None):
        g, T = self.g, Mat(trim); ring = sorted(ring, key=lambda q: math.atan2(q[1] - cz, q[0] - cx)); n = len(ring); m = max(4, round(n / 4)) * 2
        for i, (x, z, f) in enumerate(ring):
            if int(i * m / n) % 2 == 0: g.set(x, y, z, T.b); g.set(x, y + 1, z, T.st(OPP[f]))
            else: g.set(x, y, z, T.sb())

    def wind(self, cx, cz, y0, y1, r=3, core='#trim', role='trim', out=None):
        """A stair that winds up round its post, half a step at a time: four up for each turn; it lets one out at the floor y1."""
        g, T = self.g, Mat(role); ring = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]; n = (y1 - y0) * 2
        for x in range(-1, 2):
            for z in range(-1, 2):
                for y in range(y0 + 1, y1 + 4):
                    if (x, z) != (0, 0) or y > y1: g.set(cx + x, y, cz + z, AIR)
        for y in range(y0, y1 + 1): g.set(cx, y, cz, core)
        for i in range(1, n + 1):
            x, z = ring[i % 8]; h = i / 2; yy = y0 + math.ceil(h); g.set(cx + x, yy, cz + z, T.sb() if h != int(h) else T.b)
        for i, (x, z) in enumerate(ring):
            if i > n % 8 or True:
                if g.empty(cx + x, y1, cz + z) and i not in [(n - q) % 8 for q in range(0, 6)]: g.set(cx + x, y1, cz + z, '#floor')
        for y in range(y0 + 5, y1, 8): g.set(cx, y, cz, 'glowstone' if not self.dark else 'shroomlight')

    # ================================================================================================ curtain walls
    def curtain(self, x0, z0, x1, z1, y0, top, out, role='wall', trim='trim', th=4, bay=9, loops=True, blind=True, walk='#pave', stairs=()):
        """A wall to walk on, th thick, (x0, z0) to (x1, z1) its outer face: buttresses with blind arches between, a parapet on corbels over the drop, merlons; stairs = how far along a flight goes up within."""
        g, W, T, F = self.g, Mat(role), Mat(trim), Mat('base'); dx, dz = DIRS[out]; inn = OPP[out]; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = ((x1 > x0) - (x1 < x0)), ((z1 > z0) - (z1 < z0)); at = lambda k, o: (x0 + ux * k + dx * o, z0 + uz * k + dz * o)
        b = self.bays(n, bay)
        for k in range(n + 1):
            for o in range(-th + 1, 1):
                x, z = at(k, o)
                for y in range(y0, top + 1): g.set(x, y, z, (walk if o > -th + 1 else T.b) if y == top else F.b if y < y0 + 3 else W.b)
            x, z = at(k, 1)
            for y in range(y0, y0 + 3): g.put(x, y, z, F.b if y < y0 + 2 else F.st(inn))
            # the parapet, one out, on its corbels
            g.put(x, top - 2, z, T.up(inn)) if k % 3 != 1 else None
            g.put(x, top - 1, z, W.b if k % 3 != 1 else T.up(inn)); g.set(x, top, z, T.b); g.set(x, top + 1, z, W.b)
            j = k % 4; g.set(x, top + 2, z, (T.b if j < 2 else T.sb()) if (n - k) > 0 else T.b)
            if j < 2: g.set(x, top + 3, z, T.st(inn))
            if loops and j == 0 and 3 < k < n - 3: pass
            x, z = at(k, -th + 1); x2, z2 = at(k, -th); g.put(x2, top, z2, T.up(out)); g.put(x, top + 1, z, T.wl) if k % 1 == 0 else None
        for i in range(len(b)):
            k = b[i]
            for o, h in ((1, top - 3), (2, y0 + (top - y0) * 2 // 3)):
                x, z = at(k, o)
                for y in range(y0, h): g.set(x, y, z, F.b if y < y0 + 3 else T.b if (y - y0) % 4 == 3 else W.b)
                g.set(x, h, z, T.st(inn))
            if blind and i + 1 < len(b) and b[i + 1] - k >= 5 and top - y0 > 8:
                lo, hi = k + 2, b[i + 1] - 2
                for q in range(lo, hi + 1):
                    d = min(q - lo, hi - q); e = top - 4 - (1 if d == 0 else 0)
                    for y in range(y0 + 3, e + 1): x, z = at(q, 0); g.set(x, y, z, AIR)
                    x, z = at(q, 0); g.set(x, y0 + 3, z, F.st(inn))
                    if d == 0: g.set(x, e + 1, z, T.up(self._along(ux, uz, q == lo)))
                if loops:
                    q = (lo + hi) // 2; x, z = at(q, -1)
                    for y in (y0 + 5, y0 + 6, y0 + 7): g.set(x, y, z, 'iron_bars')
        for s, way in stairs:                                           # up along the inner side
            h = top - y0
            for i in range(h):
                for o in (-th, -th - 1):
                    x, z = at(s + way * i, o); f = self._along(ux * way, uz * way, False)
                    for y in range(y0 + 1, y0 + i + 1): g.set(x, y, z, W.b)
                    g.set(x, y0 + i + 1, z, T.st(self._dir(ux * way, uz * way)))
                    for y in range(i + 2, i + 5): g.set(x, y0 + y, z, AIR)
            for q in (h, h + 1):
                for o in (-th, -th - 1):
                    x, z = at(s + way * q, o); g.set(x, top, z, T.b)
                    for y in (1, 2, 3): g.set(x, top + y, z, AIR)
                    x, z = at(s + way * q, -th + 1); g.set(x, top + 1, z, AIR)
                    for y in range(y0 + 1, top): g.put(*(lambda a: (a[0], y, a[1]))(at(s + way * q, o)), W.b)

    def ivy(self, n=60, box=None, roles=('wall', 'base', 'trim'), leaf='oak_leaves', seed=7):
        """Ivy climbs where walls have stood long: from the foot up in ragged tongues, leaves where it is thick; not on one side as on the other."""
        g, R = self.g, random.Random(seed); T = tuple('#' + r for r in roles); foot = [k for k, s in g.c.items() if s in T and 1 <= k[1] - self.floors.get((k[0], k[2]), 0) <= 5 and any(g.empty(k[0] + d[0], k[1], k[2] + d[1]) for d in DIRS.values()) and (box is None or box[0] <= k[0] <= box[2] and box[1] <= k[2] <= box[3])]
        R.shuffle(foot)
        for (x, y, z) in foot:
            fs = [(f, d) for f, d in DIRS.items() if g.empty(x + d[0], y, z + d[1])]
            if not fs or n <= 0: continue
            f, (dx, dz) = fs[0]; n -= 1; sx, sz = abs(dz), abs(dx); W = R.randint(3, 7); top = R.randint(7, 20)
            for q in range(-W, W + 1):
                h = int(top * (1 - (abs(q) / (W + 1)) ** 1.6) * (.7 + .5 * R.random()))
                for v in range(0, h):
                    a, b = x + sx * q, z + sz * q; s = g.get(a, y + v, b); p = (a + dx, y + v, b + dz)
                    if s is None or s[0] != '#' or '|' in s or not g.empty(*p) or (p[0], p[2]) not in self.floors and v == 0 and False: continue
                    g.set(*p, S(leaf, distance='1', persistent='true', waterlogged='false') if R.random() < .28 * (1 - v / max(1, h)) + .06 and v > 0 else 'vine[east=%s,north=%s,south=%s,up=false,west=%s]' % tuple(str(OPP[f] == e).lower() for e in ('east', 'north', 'south', 'west')))

    def masu(self, x0, z0, x1, z1, y, h, exit='w', at=None, role='wall', trim='trim', base='base', walk='#pave', half=1, high=4):
        """A square within the gate (枡形; the bent entrance of the crusaders' castles): who has forced the gate stands in a well between walls that are manned, and the way on is not before him but at his side. Open to the south, where the gate is.
        x0..x1, z0..z1: its outer faces; three thick, a walk on top with a breastwork to either hand, blind arches and slits within; at: where along z the way out is."""
        g, W, T, B_ = self.g, Mat(role), Mat(trim), Mat(base); at = at if at is not None else z0 + 6
        def run(cells, f):
            """cells: (along, out) -> x, z with out 0 the outer face, 2 the inner."""
            n, P = cells; inn = OPP[f]
            for k in range(n + 1):
                for o in range(3):
                    x, z = P(k, o)
                    for q in range(1, h + 1): g.set(x, y + q, z, B_.b if q < 3 else walk if q == h and o == 1 else T.b if q == h else W.b)
                    g.put(x, y, z, B_.b)
                    for q in range(1, 4): g.set(x, y + h + q, z, AIR)
                for o, ff in ((0, f), (2, inn)):
                    x, z = P(k, o); g.set(x, y + h + 1, z, T.b if k % 4 < 2 else T.sb()); g.set(x, y + h + 2, z, T.st(OPP[ff])) if k % 4 < 2 else None
                    x, z = P(k, -1 if o == 0 else 3); g.put(x, y + h, z, T.up(OPP[ff])); g.put(x, y + 1, z, B_.st(OPP[ff]))
                x, z = P(k, 2); x2, z2 = P(k, 1)                        # blind arches on the inner face, a slit in every other
                if 2 < k < n - 1 and k % 5 != 0:
                    top = h - 2 if k % 5 in (2, 3) else h - 3
                    for q in range(3, top + 1): g.set(x, y + q, z, AIR)
                    if k % 10 == 2: [g.set(x2, y + q, z2, 'iron_bars') for q in (4, 5)]
        run((x1 - x0, lambda k, o: (x0 + k, z0 + o)), 'north'); run((z1 - z0 - 1, lambda k, o: (x0 + o, z0 + 1 + k)), 'west'); run((z1 - z0 - 1, lambda k, o: (x1 - o, z0 + 1 + k)), 'east')
        for x in range(x0 + 1, x1):                                     # the walks meet at the corners
            for z in range(z0 + 1, z0 + 3):
                if x in (x0 + 1, x1 - 1) or z == z0 + 1: g.set(x, y + h, z, walk); [g.set(x, y + h + q, z, AIR) for q in (1, 2)]
        s = 1 if exit == 'w' else -1; X = x0 if exit == 'w' else x1; f = 'west' if exit == 'w' else 'east'
        for q in range(-half - 1, half + 2):                            # the way out, a hood of stone over it on either face
            for o in range(-1, 4):
                x = X + s * o
                for v in range(1, high + 2):
                    if abs(q) <= half and v <= high - (1 if abs(q) == half and half > 1 else 0): g.set(x, y + v, at + q, AIR)
                    elif 0 <= o <= 2 or v == high + 1: g.set(x, y + v, at + q, T.b)
                if abs(q) <= half: g.set(x, y, at + q, walk); self.floors.setdefault((x, at + q), y)
        m = (x0 + x1) // 2; X = x0 + 4                                  # up to the walk, from without
        for v in range(1, h + 1): g.set(X, y + v, z0 - 1, S('ladder', facing='north', waterlogged='false')); g.set(X, y + v, z0, W.b)
        for v in (1, 2): g.set(X, y + h + v, z0, AIR); g.set(X, y + h + v, z0 - 1, AIR)
        for a in (x0 + 5, x1 - 5): g.set(a, y + 5, z0 + 3, '%s[facing=south]' % ('soul_wall_torch' if self.dark else 'wall_torch')) if g.empty(a, y + 5, z0 + 3) and not g.empty(a, y + 5, z0 + 2) else None

    def screen(self, x0, x1, z, y, h=6, body='wall', trim='trim', cap='roof', face='gold_block', ground='#pave'):
        """A screen wall before a gate (影壁): nobody looks in, nobody runs straight through. A foot, a field with a roundel, a coping."""
        g, B_, T, R = self.g, Mat(body), Mat(trim), Mat(cap); m = (x0 + x1) // 2
        for x in range(x0 - 1, x1 + 2):
            for o in (-1, 0, 1):
                e = x in (x0 - 1, x1 + 1)
                for v in range(1, h + 1):
                    if v < 3: g.set(x, y + v, z + o, T.b if v == 1 and (o or e) else T.st('north' if o > 0 else 'south' if o < 0 else 'east' if x < x0 else 'west') if v == 2 and (o or e) else T.b)
                    elif o == 0 and not e: g.set(x, y + v, z, T.b if x in (x0, x1) or v == h else B_.b)
                if not e: g.set(x, y + h + 1, z + o, R.b if o == 0 else R.st('north' if o > 0 else 'south')); g.set(x, y + h + 2, z, R.sb()) if o == 0 else None
        for o in (-1, 1):
            for dx in range(-2, 3):
                for dy in range(-1, 2):
                    if abs(dx) + abs(dy) < 3: g.set(m + dx, y + 4 + dy, z + o, T.b if abs(dx) + abs(dy) == 2 else face if (dx, dy) == (0, 0) else T.b) if (dx, dy) != (0, 0) else g.set(m, y + 4, z + o, face)

    @staticmethod
    def _dir(dx, dz): return {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(dx, dz)]

    def _along(self, ux, uz, first): return self._dir(-ux, -uz) if first else self._dir(ux, uz)

    def arch(self, x, y, z, f, half=1, high=4, deep=3, trim='trim', pointed=False, orders=0, front=1):
        """A way through: x, z the middle of its outer face, y its floor. orders: so many arches one within another before it."""
        g, T = self.g, Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); lf, rt = ('west', 'east') if sx else ('north', 'south')
        def crown(q, w, h):
            """How high the opening is at q from its middle."""
            t = abs(q) / (w + .5); return h - (t ** 2.2 * (w + .6) * (1.15 if not pointed else 0) if not pointed else t * (w + 1) * 1.05)
        for o in range(orders, -deep, -1):
            w = half + max(0, o if o > 0 else 0); hh = high + max(0, o)
            for q in range(-w - 1, w + 2):
                a, b = x + sx * q + dx * o, z + sz * q + dz * o; c = int(round(crown(q, w, hh))) if abs(q) <= w else 0
                for h in range(1, hh + 2):
                    if abs(q) <= w and h <= c: g.set(a, y + h, b, AIR)
                    elif o >= 0 and (abs(q) == w + 1 and h <= hh - w * .4 or abs(q) <= w and h <= c + 1): g.set(a, y + h, b, T.b)
                if abs(q) <= w and q and half and c < int(round(crown(abs(q) - 1, w, hh))): g.set(a, y + c + 0, b, AIR); g.set(a, y + c + 1, b, T.up(rt if q > 0 else lf)) if o >= 0 or True else None
        return self

    # ================================================================================================ steps
    def flight(self, x, y, z, n, f, half=2, role='trim', under='base', rail=True, head=5):
        """A broad stair: x, z the middle of its first step, y the ground it stands on, going up towards f."""
        g, T, U = self.g, Mat(role), Mat(under); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
        for i in range(n):
            for q in range(-half - 1, half + 2):
                a, b = x + sx * q + dx * i, z + sz * q + dz * i
                if abs(q) <= half:
                    g.set(a, y + i + 1, b, T.st(f))
                    for h in range(y + 1, y + i + 1): g.set(a, h, b, U.b)
                    for h in range(2, head + 1): g.set(a, y + i + h, b, AIR)
                elif rail:
                    for h in range(y + 1, y + i + 2): g.set(a, h, b, U.b)
                    g.set(a, y + i + 2, b, T.b if i % 4 == 0 else T.sb());
                    if i % 4 == 0: g.set(a, y + i + 3, b, T.sb())
                self.floors.setdefault((a, b), y)

    # ================================================================================================ what stands about
    def tree(self, x, z, y, kind='oak', h=8, r=4):
        g, R = self.g, self.g.rng; lv = lambda n: S(n, distance='1', persistent='true', waterlogged='false'); log = lambda n, a='y': '%s[axis=%s]' % (n, a)
        def blob(cx, cy, cz, a, b, leaf, dens=.93):
            for dx in range(-int(a + 1), int(a + 2)):
                for dy in range(-int(b + 1), int(b + 2)):
                    for dz in range(-int(a + 1), int(a + 2)):
                        d = (dx / a) ** 2 + (dy / b) ** 2 + (dz / a) ** 2
                        if d <= 1 and (d < .6 or R.random() < dens): g.put(cx + dx, cy + dy, cz + dz, lv(leaf))
        if kind in ('oak', 'birch', 'dark_oak', 'cherry', 'acacia', 'azalea'):
            w = {'azalea': 'oak_log', 'cherry': 'cherry_log'}.get(kind, kind + '_log'); leaf = {'azalea': 'flowering_azalea_leaves'}.get(kind, kind + '_leaves')
            for q in range(1, h): g.set(x, y + q, z, log(w))
            for i in range(4 if r > 3 else 3):
                a = i * 1.7 + R.random(); L = r * (.62 + .3 * R.random()); ex, ez, ey = x + math.cos(a) * L, z + math.sin(a) * L, y + h - 1 + R.randint(-1, 2)
                for t in range(1, 5): g.set(x + (ex - x) * t / 4, y + h * .6 + (ey - y - h * .6) * t / 4, z + (ez - z) * t / 4, log(w, 'x' if abs(ex - x) > abs(ez - z) else 'z'))
                blob(round(ex), round(ey) + 1, round(ez), r * .62, r * .46, leaf)
            blob(x, y + h + 1, z, r * .8, r * .55, leaf)
            for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                if R.random() < .6: g.put(x + dx, y + 1, z + dz, w.replace('_log', '_wood'))
            if kind == 'cherry':
                for _ in range(26):
                    a, b = x + R.randint(-r - 1, r + 1), z + R.randint(-r - 1, r + 1)
                    if g.empty(a, y + 1, b) and not g.empty(a, y, b): g.set(a, y + 1, b, 'pink_petals[facing=north,flower_amount=%d]' % R.randint(1, 4))
        elif kind == 'cypress':
            for q in range(1, h + 1):
                t = q / h; rr = r * (.55 + .75 * t) if t < .35 else r * (1.15 * (1 - t) ** .62 + .05)
                g.set(x, y + q, z, log('spruce_log')) if q < h - 1 else None
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        if q > 1 and math.hypot(dx, dz) <= rr: g.put(x + dx, y + q, z + dz, lv('spruce_leaves'))
        elif kind == 'spruce':
            for q in range(1, h + 1):
                g.set(x, y + q, z, log('spruce_log')) if q < h else g.set(x, y + q, z, lv('spruce_leaves')); rr = r * (1 - (q - 2) / (h - 1)) * (1 if q % 3 == 0 else .72 if q % 3 == 1 else .45)
                for dx in range(-int(r) - 1, int(r) + 2):
                    for dz in range(-int(r) - 1, int(r) + 2):
                        if q > 2 and 0 < math.hypot(dx, dz) <= rr + .4:
                            g.put(x + dx, y + q, z + dz, lv('spruce_leaves'))
                            if self.P['dir'] in ('folk_snow', 'dark_ice') and R.random() < .55: g.put(x + dx, y + q + 1, z + dz, 'snow[layers=1]')
            g.set(x, y + h + 1, z, lv('spruce_leaves'))
        elif kind == 'pine':                                            # the garden pine: a bent trunk, leaves in flat clouds
            px, pz = float(x), float(z); a = R.random() * 6.28
            for q in range(1, h + 1):
                px += math.cos(a) * .42 * math.sin(q * .9); pz += math.sin(a) * .42 * math.sin(q * .9); g.set(px, y + q, pz, log('spruce_log'))
                if q % 3 == 0 or q == h:
                    b = q * 2.2; L = r * (.95 - .5 * q / h); ex, ez = px + math.cos(b) * L * .7, pz + math.sin(b) * L * .7
                    for t in range(1, 4): g.set(px + (ex - px) * t / 3, y + q, pz + (ez - pz) * t / 3, log('spruce_log', 'x' if abs(ex - px) > abs(ez - pz) else 'z'))
                    blob(round(ex), y + q + 1, round(ez), max(1.6, r * .62 * (1 - .35 * q / h)), 1.05, 'spruce_leaves', .9)
            blob(round(px), y + h + 1, round(pz), r * .5, 1.2, 'spruce_leaves')
        elif kind == 'palm':
            a = R.random() * 6.28; px = x; pz = z
            for q in range(1, h + 1): px = x + math.cos(a) * (q / h) ** 2 * 2.2; pz = z + math.sin(a) * (q / h) ** 2 * 2.2; g.set(px, y + q, pz, log('jungle_log'))
            px, pz = round(px), round(pz)
            for i in range(8):
                b = i * math.pi / 4
                for t in range(1, r + 2): g.put(px + round(math.cos(b) * t), y + h + 1 - max(0, int(((t - 1) / r) ** 2 * 2.6)), pz + round(math.sin(b) * t), lv('jungle_leaves'))
            g.set(px, y + h + 1, pz, lv('jungle_leaves'))
        elif kind == 'dead':
            w = 'dark_oak_wood'
            for q in range(1, h + 1): g.set(x, y + q, z, w + '[axis=y]')
            for i in range(5):
                a = i * 2.4; L = r * (.6 + .5 * R.random()); q0 = h * (.45 + .11 * i)
                for t in range(1, 7): g.set(x + math.cos(a) * L * t / 6, y + q0 + (t / 6) ** 1.5 * r * .8, z + math.sin(a) * L * t / 6, w + '[axis=%s]' % ('x' if abs(math.cos(a)) > .7 else 'z'))

    def lamp(self, x, z, y, h=3):
        g, T = self.g, Mat('trim'); g.set(x, y + 1, z, T.b); [g.set(x, y + q, z, T.wl if q == 2 else self.P['fence']) for q in range(2, h + 1)]; g.set(x, y + h + 1, z, lantern(self.P['lamp']))

    def fountain(self, x, z, y, r=4, role='trim', water='water[level=0]'):
        g, T = self.g, Mat(role)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) / 1.38)
                if d > r + .3: continue
                if d > r - .75: g.set(x + dx, y + 1, z + dz, T.b if (dx + dz) % 2 else T.st(OPP[outward(dx, dz)]))
                else: g.set(x + dx, y, z + dz, T.b); g.set(x + dx, y + 1, z + dz, water)
        for q in range(1, 5): g.set(x, y + q, z, T.b if q in (1, 4) else T.wl)
        for f, (dx, dz) in DIRS.items(): g.set(x + dx, y + 4, z + dz, T.up(OPP[f])); g.set(x + dx, y + 1, z + dz, T.b)
        g.set(x, y + 5, z, T.wl); g.set(x, y + 6, z, 'sea_lantern' if not self.dark else 'shroomlight')

    def lawn(self, x0, z0, x1, z1, y, hedge=True, flowers=('poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium'), leaf='oak_leaves', gap=(), ground='grass_block[snowy=false]', dens=.16):
        g, R = self.g, self.g.rng
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1); g.set(x, y, z, ground); self.floors[(x, z)] = y
                if e and hedge and (x, z) not in gap: g.set(x, y + 1, z, S(leaf, distance='1', persistent='true', waterlogged='false'))
                elif not e and R.random() < dens: g.set(x, y + 1, z, R.choice(flowers) if R.random() < .6 else 'short_grass')

    def banner(self, x, y, z, f, col=None, long=5, w=1):
        """Cloth down a wall: wool in the country's colours, a pointed end."""
        g = self.g; c = col or self.P['banner']; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
        for q in range(-w, w + 1):
            for k in range(long + (0 if abs(q) == w and w else 1)): g.set(x + dx + sx * q, y - k, z + dz + sz * q, c if k % 5 != 2 or q else 'gold_block' if q == 0 else c)

    def flag(self, x, y, z, h=5, n=5, col=None, way=(1, 0)):
        g = self.g; c = col or self.P['banner']
        for q in range(h): g.set(x, y + q, z, self.P['fence'])
        for k in range(1, n + 1):
            for q in range(3 if k < n else 1): g.set(x + way[0] * k, y + h - 1 - q - (1 if k > n // 2 else 0) - (1 if k == n else 0), z + way[1] * k, c)

    def pillars(self, pts, y0, y1, role='trim', r=0, cap=True):
        """Columns: a base, a shaft, a capital that spreads."""
        g, T = self.g, Mat(role)
        for x, z in pts:
            for y in range(y0, y1 + 1):
                for dx in range(-r, r + 1):
                    for dz in range(-r, r + 1): g.set(x + dx, y, z + dz, T.b)
            for y, half in ((y0, 'bottom'), (y1, 'top')):
                for dx in range(-r - 1, r + 2):
                    for dz in range(-r - 1, r + 2):
                        if max(abs(dx), abs(dz)) == r + 1 and cap: g.put(x + dx, y, z + dz, T.st(OPP[outward(dx, dz)], half))

    def vault(self, x0, z0, x1, z1, y, h=4, axis='z', role='trim', fill='wall', bay=6, lamp=True):
        """Under a floor a pointed vault with ribs at each bay, chandeliers from its crown."""
        g, T, W = self.g, Mat(role), Mat(fill); a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == 'z' else (z0, z1, x0, x1); m = (a0 + a1) / 2; w = (a1 - a0) / 2 + .5
        for b in range(b0, b1 + 1):
            rib = (b - b0) % bay == 0
            for a in range(a0, a1 + 1):
                c = h * (1 - (abs(a - m) / w) ** 1.7)
                for q in range(h + 1):
                    if q >= c - (1 if rib else 0) and q < h:
                        x, z = (a, b) if axis == 'z' else (b, a); g.set(x, y - h + q, z, T.b if rib else W.b)
        if lamp:
            for b in range(b0 + bay // 2, b1, bay):
                x, z = (round(m), b) if axis == 'z' else (b, round(m)); self.chandelier(x, y - 1, z)

    def chandelier(self, x, y, z, drop=3, arm=1):
        g = self.g; L = lantern(self.P['lamp'], True)
        for q in range(drop): g.set(x, y - q, z, 'chain[axis=y,waterlogged=false]')
        g.set(x, y - drop, z, self.P['plank'])
        for dx, dz in DIRS.values(): g.set(x + dx * arm, y - drop, z + dz * arm, self.P['fence']); g.set(x + dx * arm, y - drop - 1, z + dz * arm, L)

    def throne(self, x, y, z, f='south', steps=3, half=3, gold='gold_block', cloth=None, back=5):
        """A dais in steps, the seat on it with a high back, lamps at its sides. x, z: the seat."""
        g, T = self.g, Mat('trim'); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); c = cloth or self.P['banner']
        self.seat = (x, y + steps + 1, z)
        for s in range(steps):
            w = half + (steps - 1 - s); d = 2 + (steps - 1 - s)
            for q in range(-w, w + 1):
                for k in range(-1, d + 1):
                    a, b = x + sx * q + dx * k, z + sz * q + dz * k; e = k == d or abs(q) == w
                    ff = OPP[f] if k == d else (('east' if sx else 'south') if q < 0 else ('west' if sx else 'north')); g.set(a, y + s + 1, b, (T.st(ff) if e else T.b) if not (q == 0 and s < 0) else c)
                    for h in range(2, 8): g.set(a, y + s + h, b, AIR)
        Y = y + steps; dark = 'black_wool' if 'black' not in c else 'gray_wool'; P_ = lambda q, k: (x + sx * q - dx * k, z + sz * q - dz * k); tall = max(back + 2, 7)
        for q in range(-2, 3):                                          # the back: a tall frame of gold, buttoned cloth in it, a crown on top (what stands for a palace in one piece: the throne and the crown)
            for h in range(1, tall + (1 if abs(q) < 2 else -1)):
                a, b = P_(q, 1); fr = abs(q) == 2 or h == tall or h == tall - 1 and abs(q) == 1; g.set(a, Y + h, b, gold if fr else c if (q + h) % 2 else dark)
        a, b = P_(0, 1); g.set(a, Y + tall + 1, b, 'redstone_block' if not self.dark else 'amethyst_block'); [g.set(*(lambda p: (p[0], Y + tall + 1, p[1]))(P_(q, 1)), gold) for q in (-1, 1)]; g.set(a, Y + tall + 2, b, gold)
        g.set(x, Y + 1, z, 'red_nether_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % OPP[f] if self.dark else 'dark_oak_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % OPP[f]); g.set(x - dx, Y, z - dz, gold)
        for q in (-1, 1):
            g.set(x + sx * q, Y + 1, z + sz * q, gold); a, b = x + sx * q * half, z + sz * q * half
            for h, s in ((1, gold), (2, self.P['fence']), (3, gold), (4, 'candle[candles=4,lit=true,waterlogged=false]')): g.set(a, Y + h, b, s)                    # a candlestick of three arms
            for e in (-1, 1):
                p, r = a + sx * e, b + sz * e
                if g.empty(p, Y + 3, r) and g.empty(p, Y + 4, r) and e * q > 0: g.set(p, Y + 3, r, gold); g.set(p, Y + 4, r, 'candle[candles=3,lit=true,waterlogged=false]')
        folds = (c, c.replace('_wool', '_concrete'), dark)                                                                                          # curtains in folds behind it, drawn aside, a pelmet with a fringe of gold
        for q in range(-half - 3, half + 4):
            for h in range(0, tall + 5):
                deep = 2 if (q + 60) % 3 else 3; a, b = P_(q, deep); open_ = abs(q) < half - (h < 5) and h < tall + 2
                if h >= tall + 3: a, b = P_(q, 2); g.put(a, Y + h, b, gold if h == tall + 3 and (q + 60) % 2 == 0 else c)
                elif not open_: g.put(a, Y + h, b, gold if h == 5 and abs(q) >= half - 1 else folds[1] if (q + 60) % 3 == 0 else folds[0])

    def carpet(self, x0, z0, x1, z1, y, col=None, edge=None):
        g = self.g; c = (col or self.P['banner']).replace('_wool', '_carpet')
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if g.empty(x, y, z) and not g.empty(x, y - 1, z) and not any(k in g.get(x, y - 1, z) for k in ('|st|', '|sb|', '_stairs', '_slab')): g.set(x, y, z, edge.replace('_wool', '_carpet') if edge and x in (x0, x1) else c)

    def chest(self, x, y, z, f='south'): self.g.set(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % f, {'id': 'minecraft:chest'})

    def bed(self, x, y, z, f='south'):
        g = self.g; c = self.P['bed']; dx, dz = DIRS[f]; g.set(x, y, z, '%s_bed[facing=%s,occupied=false,part=foot]' % (c, f), {'id': 'minecraft:bed'}); g.set(x + dx, y, z + dz, '%s_bed[facing=%s,occupied=false,part=head]' % (c, f), {'id': 'minecraft:bed'})

    def table(self, x0, z0, x1, z1, y):
        g = self.g; st = self.P['st']; ax = 'x' if x1 - x0 >= z1 - z0 else 'z'
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): g.set(x, y, z, self.P['slab'] + '[type=top,waterlogged=false]')
        n = (x1 - x0) if ax == 'x' else (z1 - z0)
        for k in range(0, n + 1, 2):
            for s in (0, 1):
                if ax == 'x': g.put(x0 + k, y, z0 - 1 if s == 0 else z1 + 1, stair(st, 'north' if s == 0 else 'south'))
                else: g.put(x0 - 1 if s == 0 else x1 + 1, y, z0 + k, stair(st, 'west' if s == 0 else 'east'))
            if k % 4 == 2: g.set((x0 + k) if ax == 'x' else (x0 + x1) // 2, y + 1, (z0 + z1) // 2 if ax == 'x' else z0 + k, 'candle[candles=3,lit=true,waterlogged=false]')

    def shelves(self, x0, z0, x1, z1, y, h=3):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for q in range(h): self.g.set(x, y + q, z, 'bookshelf' if (x + z + q) % 7 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]')

    def gunstand(self, x, y, z, r=1, role='trim'):
        """Where a gun stands: y the block it stands on."""
        g, T = self.g, Mat(role)
        for a in range(x - r, x + r + 1):
            for b in range(z - r, z + r + 1):
                g.set(a, y, b, T.b)
                for q in range(1, 7): g.set(a, y + q, b, AIR) if not g.empty(a, y + q, b) else None
        self.guns.append((x, y + 1, z))

    # ================================================================================================ the mason's finish
    fine = 'wall stonew red lime white brick pale'                      # the faces that are worked
    work = 'quoin lintel bracket blind frieze'                          # what is done to them in this country
    bracket, niche, frame = 'trim', (None, None), 'trim'                # of what its brackets are; what stands in a blind window, and what is behind it; what frames a window

    stains = None                                                       # the colours of its windows: border, field, lozenge, second lozenge
    hangs = None                                                        # its hangings: how many, the cloth, the stripe, the head

    def stain(self, A, B, C_, D):
        """(The user: "色彩豊かにすべきところは豊かに".) Leaded windows: each window by itself, whatever its shape - a border, a field, lozenges that cross in it; a slender one gets a light of another colour in its head and one in three below."""
        g = self.g; G = {k for k, s in g.c.items() if s == '#glass'}; tail = 'stained_glass_pane' if 'pane' in self.roles['glass'][0][0] else 'stained_glass'; left = set(G); say = lambda c: 'minecraft:%s_%s' % (c, tail)
        hard = lambda p: (lambda s: s is not None and s != AIR and s != '#glass')(g.c.get(p))
        while left:
            a = left.pop(); x, y, z = a; ax = 0 if not (hard((x, y, z - 1)) or hard((x, y, z + 1))) else 2; W_ = {a}; Q = [a]              # along which axis it lies
            while Q:
                p = Q.pop()
                for d in ((1, 0, 0) if ax == 0 else (0, 0, 1), (0, 1, 0)):
                    for s in (-1, 1):
                        q = tuple(p[i] + d[i] * s for i in range(3))
                        if q in left: left.discard(q); W_.add(q); Q.append(q)
            if len(W_) < 2: continue
            P2 = {(p[ax], p[1]) for p in W_}; u0, u1, v0, v1 = min(u for u, v in P2), max(u for u, v in P2), min(v for u, v in P2), max(v for u, v in P2); m = (u0 + u1) / 2
            for p in W_:
                u, v = p[ax], p[1]; e = any(q not in P2 for q in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1))); r = abs(u - m); t = v - v0
                if u1 - u0 < 3: c = A if v == v1 and len(P2) > 2 else C_ if len(P2) > 3 and t % 3 == 1 else B
                else: c = A if e else C_ if int(r * 2 + t * 2) % 6 == 0 else D if int(r * 2 - t * 2) % 6 == 0 else B
                g.c[p] = say(c)

    def hang(self, n, cloth, stripe, head, wide=3, gap=7, faces='south east west'):
        """Long cloths of the country's colours down its great bare walls, a stripe in the middle, a head of gold, the end in a point; the front first."""
        g = self.g; got = []; solid = lambda *p: not g.empty(*p)
        for f, (dx, dz) in DIRS.items():
            if f not in faces: continue
            sx, sz = abs(dz), abs(dx); planes = {}
            for (x, y, z), s in g.c.items():
                if s in ('#wall', '#red') and not solid(x + dx, y, z + dz) and not solid(x + dx * 2, y, z + dz * 2) and not solid(x + dx * 4, y, z + dz * 4): planes.setdefault(x * abs(dx) + z * abs(dz), set()).add((x * sx + z * sz, y))
            for c, M in planes.items():
                for _ in range(3):
                    R = self._bare(M)
                    if not R: break
                    u0, v0, w, h = R; M -= {(u0 + i, v0 + j) for i in range(-1, w + 1) for j in range(-1, h + 1)}
                    if h >= 8: got.append((min(h, 14) * min(w, 9) + (40 if f == 'south' else 0), f, c, u0, v0, w, h))
        used = []
        for _s, f, c, u0, v0, w, h in sorted(got, reverse=True):
            if len(used) >= n: break
            dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); hw = wide // 2 if w >= wide + 2 else 0; H = min(h - 2, 11); top = v0 + h - 2
            for u in ({u0 + w // 2} if w < 16 else {u0 + w // 4, u0 + w - 1 - w // 4}):
                at = lambda q, y: ((u + q) * sx + (c + dx) * abs(dx), y, (u + q) * sz + (c + dz) * abs(dz))
                if any(math.dist(at(0, top), o) < gap for o in used): continue
                used.append(at(0, top))
                for q in range(-hw, hw + 1):
                    for i in range(H):
                        if i >= H - 2 and abs(q) == hw and hw and i > H - 2 - (hw - 1): continue
                        g.set(*at(q, top - i), head if i == 0 else stripe if q == 0 and hw else cloth)

    def dress(self):
        """(The user, of the clean walls: "なんというかのっぺりしてる": clean, yes, but flat.) What a mason does to a face once it stands, everywhere by the same rules: long and short stones up its corners; a lintel and a sill to each window; a row of small brackets
        under what juts out, a carved band under each belt; and wherever a great piece of wall is left with nothing on it, blind windows set back in it, storey over storey, a string between them. Only outside, only where the sky is, never where one walks."""
        g = self.g; T = Mat('trim'); L_ = Mat(self.frame) if self.frame in self.roles else T; C_ = g.c; plain = {'#' + r for r in self.fine.split() if r in self.roles}; H = {}
        if 'trim' not in self.roles: return
        solid = lambda s: s is not None and s != AIR
        for (x, y, z), s in C_.items():
            if solid(s) and y > H.get((x, z), -99): H[(x, z)] = y
        fl = {}
        for (x, z), y in self.floors.items(): fl[(x, z)] = max(y, fl.get((x, z), -99))
        free = lambda x, y, z: not solid(C_.get((x, y, z)))
        def out(x, y, z, dx, dz):                                       # does the face look into the open
            for d in range(1, 6):
                if not free(x + dx * d, y, z + dz * d): return False
                if H.get((x + dx * d, z + dz * d), -99) < y: return True
            return False
        def high(x, y, z): return y - max((fl.get((x + a, z + b), 0) for a in (-1, 0, 1) for b in (-1, 0, 1) if fl.get((x + a, z + b), 0) <= y), default=0)
        F = {f: {k for k, s in C_.items() if s in plain and out(*k, *d)} for f, d in DIRS.items()}; do = {}
        # ------------------------------------------------ long and short work
        for f1, f2 in () if 'quoin' not in self.work else (('north', 'east'), ('east', 'south'), ('south', 'west'), ('west', 'north')):
            (ax, az), (bx, bz) = DIRS[f1], DIRS[f2]
            for (x, y, z) in F[f1] & F[f2]:
                if not all((x - bx * i, y, z - bz * i) in F[f1] or C_.get((x - bx * i, y, z - bz * i), '') in ('#trim', '#glass') for i in range(1, 4)) or not all((x - ax * i, y, z - az * i) in F[f2] or C_.get((x - ax * i, y, z - az * i), '') in ('#trim', '#glass') for i in range(1, 4)): continue
                do[(x, y, z)] = T.b
                if y % 4 < 2: do[(x - bx, y, z - bz)] = T.b if (x - bx, y, z - bz) in F[f1] else do.get((x - bx, y, z - bz)); do[(x - ax, y, z - az)] = T.b if (x - ax, y, z - az) in F[f2] else do.get((x - ax, y, z - az))
        # ------------------------------------------------ lintels and sills
        for (x, y, z), s in list(C_.items()):
            if s != '#glass' or 'lintel' not in self.work: continue
            for f, (dx, dz) in DIRS.items():
                if not out(x, y, z, dx, dz): continue
                if C_.get((x, y + 1, z)) in plain: do[(x, y + 1, z)] = L_.b
                if C_.get((x, y - 1, z)) in plain: do[(x, y - 1, z)] = L_.b
        # ------------------------------------------------ the carved band under a belt
        if 'frieze' in self.work and 'frieze' in self.roles:
            for f in DIRS:
                for (x, y, z) in F[f]:
                    if C_.get((x, y + 1, z)) in ('#trim', '#beam') and (x, y, z) not in do and all(C_.get((x, y - i, z)) in plain for i in (1, 2, 3)) and high(x + DIRS[f][0], y, z + DIRS[f][1]) >= 4: do[(x, y, z)] = '#frieze'
        # ------------------------------------------------ brackets under what juts out
        B_ = Mat(self.bracket) if self.bracket in self.roles else T
        for f, (dx, dz) in DIRS.items():
            for (x, y, z) in F[f] if 'bracket' in self.work else ():
                p = (x + dx, y, z + dz); u = C_.get((x + dx, y + 1, z + dz))
                if u is None or u[0] != '#' or not (u.startswith('#roof') or u in ('#trim', '#wood', '#beam', '#slate', '#tile', '#gold', '#green')) or (x * abs(dz) + z * abs(dx)) % 2 or high(*p) < 5: continue
                if not free(p[0], y - 1, p[2]): continue
                do[p] = B_.up(OPP[f])
        # ------------------------------------------------ blind windows in bare walls
        for f, (dx, dz) in DIRS.items():
            sx, sz = abs(dz), abs(dx); planes = {}
            for (x, y, z) in F[f]:
                if (x, y, z) in do or not free(x + dx * 2, y, z + dz * 2) or high(x + dx, y, z + dz) < 2: continue
                thin = free(x - dx, y, z - dz)
                if thin and (x, y, z) in F[OPP[f]] or not thin and C_.get((x - dx, y, z - dz)) not in plain: continue
                planes.setdefault((x * abs(dx) + z * abs(dz), thin), set()).add((x * sx + z * sz, y))
            for (c, thin), M in planes.items() if 'blind' in self.work else ():
                for _ in range(60):
                    R = self._bare(M)
                    if not R: break
                    u0, v0, w, h = R; M -= {(u0 + i, v0 + j) for i in range(w) for j in range(h)}; at = lambda u, v, o=0: (u * sx + (c + dx * o) * abs(dx), v, u * sz + (c + dz * o) * abs(dz))
                    nb = max(1, int(round(w / 5.5))); ns = max(1, h // 8); hs = h / ns
                    for j in range(ns):
                        lo, hi = v0 + int(round(j * hs)), v0 + int(round((j + 1) * hs)) - 1
                        if j:
                            for i in range(w): do[at(u0 + i, lo)] = T.b
                            lo += 1
                        n_ = hi - lo + 1; nh = min(5, n_ - 3)
                        if nh < 2: continue
                        a = lo + (n_ - nh) // 2
                        for i in range(nb):
                            b0, b1 = u0 + int(round(i * w / nb)), u0 + int(round((i + 1) * w / nb)) - 1; bw = b1 - b0 + 1; nw = 2 if bw % 2 == 0 else 1 if bw < 7 else 3; q0 = b0 + (bw - nw) // 2
                            for q in range(q0, q0 + nw):
                                for v in range(a, a + nh):
                                    do[at(q, v)] = self.niche[0] or ('#glass' if thin and 'glass' in self.roles else 'iron_bars' if thin else AIR)       # (a wall of one block: a real window)
                                    if not thin: do[at(q, v, -1)] = self.niche[1] or C_.get(at(q, v, -1))
                                do[at(q, a)] = L_.st(OPP[f]); do[at(q, a - 1)] = L_.b; do[at(q, a + nh)] = L_.b; do[at(q, a + nh - 1)] = L_.up(OPP[f])
        for k, s in do.items():
            if s is not None: g.set(*k, s)

    @staticmethod
    def _bare(M):
        """The greatest bare rectangle, five wide and six high at the least: (u, v, w, h)."""
        if len(M) < 30: return None
        u0, u1 = min(p[0] for p in M), max(p[0] for p in M); v0, v1 = min(p[1] for p in M), max(p[1] for p in M); H = [0] * (u1 - u0 + 2); best = (0, None)
        for v in range(v0, v1 + 1):
            for i in range(u1 - u0 + 1): H[i] = H[i] + 1 if (u0 + i, v) in M else 0
            st = []
            for i, h in enumerate(H):
                j = i
                while st and st[-1][1] >= h:
                    j, q = st.pop(); w = i - j
                    if w >= 5 and q >= 6 and w * min(q, 40) > best[0]: best = (w * q, (u0 + j, v - q + 1, w, q))
                st.append((j, h))
        return best[1]

    # ================================================================================================ paint
    def paint(self):
        """Every stand-in gets its stone: one colour to a face, straight courses at the foot and under the eaves, floors in a pattern; only rock and fire go in clouds."""
        g = self.g
        if self.stains: self.stain(*self.stains)
        if self.hangs: self.hang(*self.hangs)
        self.dress()
        for (x, y, z), s in list(g.c.items()):                          # what stands on a half block stands on a whole one (gilded points hung over their roofs by half a block)
            if s[0] == '#' and s.endswith('|sb|bottom'):
                u = g.c.get((x, y + 1, z))
                if u and (u[0] == '#' and '|sb|' not in u or u in ('gold_block', 'minecraft:gold_block', '#gold', '#gild') or 'lightning_rod' in u or u.endswith('|wl') or '_wall' in u and 'torch' not in u and 'banner' not in u): g.c[(x, y, z)] = s.split('|')[0]
        K = [k for k, s in g.c.items() if s[0] == '#']
        if not K: return
        lo = [min(k[i] for k in g.c) - 6 for i in range(3)]; hi = [max(k[i] for k in g.c) + 7 for i in range(3)]; O = np.zeros([hi[i] - lo[i] + 1 for i in range(3)], bool); W_ = np.zeros_like(O)
        for (x, y, z), s in g.c.items():
            if s[0] == '#' or not any(q in s for q in SEE): O[x - lo[0], y - lo[1], z - lo[2]] = True
            elif 'glass' in s or 'bars' in s: W_[x - lo[0], y - lo[1], z - lo[2]] = True
        fl = {}
        for (x, z), y in self.floors.items(): fl[(x, z)] = min(y, fl.get((x, z), 999))
        by = {}
        for k in K:
            r = g.c[k][1:].split('|')[0]; by.setdefault(r, []).append(k)
        L1, L2 = lattice(self.seed + 1), lattice(self.seed + 2); H = lattice(self.seed + 3)
        for r, ks in by.items():
            pal, o = self.roles[r]; o = dict(foot=0, eave=0, vary=0, lay=None, wild=False) | o; A = np.array(ks); x, y, z = A.T; X, Y, Z = x - lo[0], y - lo[1], z - lo[2]; N = len(pal); i = np.zeros(len(ks), int)
            if o['wild']:                                                  # rock and fire: as they grew
                s = o.get('base', .3) + o.get('cloud', .9) * (cloud(L1, x, y, z, o.get('scale', 4)) * .68 + cloud(L2, x, y, z, o.get('scale', 4) * .45) * .32 - .5) + (H[(x * 5 + y * 3) & 63, (y * 7 + z) & 63, (z * 3 + x * 11) & 63] - .5) * .8 / N
                i = np.clip((np.clip(s, 0, .999) * N).astype(int), 0, N - 1)
            nv = max(1, N - 1 - bool(o.get('course') or o['foot']))          # (the last stone is kept for the courses)
            if o['vary']: i = np.where(H[(x * 5 + y * 3) & 63, (y * 7 + z) & 63, (z * 3 + x * 11) & 63] < o['vary'], 1 + (H[(x * 3 + y) & 63, (y * 5 + z * 2) & 63, (z + x * 7) & 63] * nv).astype(int).clip(0, nv - 1), 0)   # hewn stones of one colour, no two alike
            if o['foot']:                                                  # the courses at the foot, straight and level
                base = np.array([min((fl[(a + p, c + q)] for p in (-3, -1, 0, 1, 3) for q in (-3, -1, 0, 1, 3) if (a + p, c + q) in fl and fl[(a + p, c + q)] <= b), default=-99) for a, b, c in ks]); i = np.where(y - base <= o['foot'], N - 1, i)
            if o['eave']:                                                  # one course in the shade of what juts out
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): i = np.where(~O[X + dx, Y, Z + dz] & O[X + dx, Y + 1, Z + dz] & ~O[X + 2 * dx, Y, Z + 2 * dz] & ~O[X + 3 * dx, Y, Z + 3 * dz] & ~O[X + 4 * dx, Y, Z + 4 * dz], 1, i)
            if o.get('course'): i = np.where(y % o['course'] == 0, o.get('of', N - 1), i)                                                                        # courses of another stone
            if o['lay'] == 'tile': cx, cz = self.mid; i = np.where(((x - cx) % 5 == 0) | ((z - cz) % 5 == 0), 1, i)                                                       # flagstones in a grid, from the middle out
            elif o['lay'] == 'two': i = np.where((x + z) % 2 == 1, 1, i)                                                                                                # one and one
            elif o['lay'] == 'alt': i = np.where((x + z) % 3 == 1, 1, i)                                                                                                # painted beams: two and one
            elif o['lay'] == 'star': u = x + z; i = np.where((u + y) % 4 == 0, N - 1, np.where((u - y) % 4 == 0, 1, i))                                                    # tiles that cross
            near = {}
            for kind, have in (('st', STAIRS), ('sb', SLABS), ('wl', WALLS)):
                ok = [q for q, n in enumerate(pal) if n.split('[')[0] in have]; near[kind] = [min(ok, key=lambda c: abs(c - q)) for q in range(len(pal))] if ok else None
            for k, q in zip(ks, i):
                t = g.c[k][1:].split('|')
                if len(t) == 1 and 'glazed' in pal[q]:                 # glazed tiles in fours, each turned a quarter from the next, so that the four make one figure
                    a, b, c = k; X_, Y_, Z_ = a - lo[0], b - lo[1], c - lo[2]
                    f = next((n for n, (dx, dz) in (('south', (0, 1)), ('north', (0, -1)), ('east', (1, 0)), ('west', (-1, 0))) if not O[X_ + dx, Y_, Z_ + dz]), 'south')
                    u = {'south': a, 'north': -a, 'east': -c, 'west': c}[f] % 2; w = {(0, 1): 0, (1, 1): 1, (1, 0): 2, (0, 0): 3}[(u, b % 2)]      # which of the four, going round from the upper left
                    g.c[k] = 'minecraft:%s[facing=%s]' % (pal[q], {'south': ('east', 'north', 'west', 'south'), 'east': ('north', 'west', 'south', 'east'), 'north': ('west', 'south', 'east', 'north'), 'west': ('south', 'east', 'north', 'west')}[f][w]); continue
                if len(t) == 1: g.c[k] = 'minecraft:' + pal[q]; continue
                nr = near[t[1]]
                if nr is None and not o.get('near'): g.c[k] = 'minecraft:' + pal[q]; continue
                n = stem(pal[nr[q]]) if nr else o['near']             # (plaster has no stairs of its own: the stone it is laid with)
                g.c[k] = 'minecraft:' + ('%s_stairs[facing=%s,half=%s,shape=straight,waterlogged=false]' % (n, t[2], t[3]) if t[1] == 'st' else '%s_slab[type=%s,waterlogged=false]' % (n, t[2]) if t[1] == 'sb' else n + '_wall')

    def turn_corners(self):
        """Stairs at corners take the shape the game gives them."""
        g = self.g; P = {}
        for k, s in g.c.items():
            if '_stairs[' in s:
                a = s.split('facing=')[1].split(',')[0]; P[k] = (a, 'half=top' in s)
        for (x, y, z), (f, h) in P.items():
            dx, dz = DIRS[f]; shape = 'straight'
            def take(d): q = P.get((x + DIRS[d][0], y, z + DIRS[d][1])); return q is None or q != (f, h)
            q = P.get((x + dx, y, z + dz)); ax = f in ('north', 'south')
            if q and q[1] == h and (q[0] in ('north', 'south')) != ax and take(OPP[q[0]]): shape = 'outer_left' if q[0] == CCW[f] else 'outer_right'
            else:
                q = P.get((x - dx, y, z - dz))
                if q and q[1] == h and (q[0] in ('north', 'south')) != ax and take(q[0]): shape = 'inner_left' if q[0] == CCW[f] else 'inner_right'
            if shape != 'straight': g.c[(x, y, z)] = g.c[(x, y, z)].replace('shape=straight', 'shape=' + shape)

    GLOW = (('sea_lantern', 15), ('shroomlight', 15), ('glowstone', 15), ('soul_lantern', 10), ('lantern', 15), ('campfire', 15), ('magma_block', 3), ('candle[candles=4', 12), ('candle[candles=3', 9), ('torch', 14), ('minecraft:light[', 11), ('lava', 15))

    def lit(self, level=11):
        """(a castle of ninety blocks has dark corners, and out of them come zombies) Where one can stand and no light falls, a light that is not seen; not in the illagers' castles: they like it dark."""
        g = self.g; L = {}; thru = lambda s: s is None or any(q in s for q in SEE) or '_slab' in s or '_stairs' in s
        def pour(c, v):
            if L.get(c, 0) >= v: return
            L[c] = v; Q = [c]
            while Q:
                n = []
                for (x, y, z) in Q:
                    w = L[(x, y, z)] - 1
                    if w <= 0: continue
                    for d in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                        if L.get(d, 0) < w and thru(g.c.get(d)): L[d] = w; n.append(d)
                Q = n
        for c, s in list(g.c.items()):
            for k, v in self.GLOW:
                if k in s and 'lit=false' not in s: pour(c, v); break
        free = lambda c: g.c.get(c) in (None, AIR); n = 0
        for (x, y, z), s in sorted(g.c.items(), key=lambda q: (q[0][1], q[0][0] // 7, q[0][2])):
            if s == AIR or thru(s) or 'leaves' in s: continue
            c = (x, y + 1, z)
            if free(c) and free((x, y + 2, z)) and L.get(c, 0) <= 1:
                p = next((q for q in ((x + a, y + 2, z + b) for a, b in ((4, 0), (3, 3), (0, 4), (4, 4), (2, 0), (0, 2), (0, 0))) if free(q) and (q[0], 0, q[2]) in g.c and L.get(q, 0) < 6 and free((q[0], q[1] - 1, q[2]))), (x, y + 2, z)); g.c[p] = 'minecraft:light[level=%d,waterlogged=false]' % level; pour(p, level); n += 1
                if L.get(c, 0) <= 1: g.c[(x, y + 2, z)] = 'minecraft:light[level=%d,waterlogged=false]' % level; pour((x, y + 2, z), level)
        self.lights = n

    done = False

    def bounds(self):
        """What the plan takes in; its gate in the middle of it, unless it says itself where one comes in."""
        solid = [k for k, s in self.g.c.items() if s != AIR]; lo = [min(p[k] for p in solid) for k in range(3)]; hi = [max(p[k] for p in solid) for k in range(3)]
        if self.gate and getattr(self, 'way_in', None) is None: m = max(self.gate['x'] - lo[0], hi[0] - self.gate['x']); lo[0], hi[0] = self.gate['x'] - m, self.gate['x'] + m
        return lo, hi

    def finish(self):
        if not self.done:
            self.done = True
            if self.gate and 'pave' in self.roles:                      # the way to its gate goes to the edge of its ground
                for z in range(self.start[2] - 1, self.bounds()[1][2] + 1):
                    for q in range(-self.gate['half'] - 1, self.gate['half'] + 2): self.g.put(self.gate['x'] + q, 0, z, '#pave')
            self.paint(); self.turn_corners(); connect(self.g)
            if not self.dark: self.lit()
        return self

    def save(self, out):
        """Air only where the ground would else come in (the layer y 0): what is over a building's floor is cleared by those who build it (Terrace)."""
        self.finish(); g = self.g; col = {(x, z) for (x, y, z), s in g.c.items() if y == 0 and s != AIR}; keep = {k: s for k, s in g.c.items() if s != AIR or k[1] == 0 or (k[0], k[2]) not in col}; lo, hi = self.bounds()
        c = SG.Canvas(self.n, hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, 1)
        c.b = {(x - lo[0], y - lo[1], z - lo[2]): (s.replace('minecraft:', '', 1), g.be.get((x, y, z))) for (x, y, z), s in keep.items() if all(lo[i] <= v <= hi[i] for i, v in enumerate((x, y, z)))}
        c.door = None if getattr(self, 'way_in', None) is None else self.way_in - lo[0]
        d = os.path.join(out, 'growth', self.dir); os.makedirs(d, exist_ok=True); c.save(os.path.join(d, self.n + '.nbt'), dense=True)
        return hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, sum(1 for s in keep.values() if s != AIR)
