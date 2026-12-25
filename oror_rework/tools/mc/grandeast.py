"""grandeast.py (r114): what the two eastern castles are put together from, on top of grandkit: curved stone feet, plastered storeys under hollowed roofs, gables on them, a stair that climbs within a house."""
from grandkit import *  # noqa: F401,F403


def ishi(self, x0, z0, x1, z1, y0, y1, spread=5, top='#pave', role='base', corner='trim', fill=True, sides='nsew'):
    """A stone foot in the curve of a fan (扇の勾配): it leans much below and stands upright above; its corners of long squared stones laid crosswise."""
    g, B_, T = self.g, Mat(role), Mat(corner); h = max(1, y1 - y0); off = lambda y: int(round(spread * max(0., 1 - (y - y0) / h) ** 1.9)); w, e, n, s = ('w' in sides), ('e' in sides), ('n' in sides), ('s' in sides)
    for y in range(y0, y1 + 1):
        o, u = off(y), off(y + 1) if y < y1 else off(y)
        X0, X1, Z0, Z1 = x0 - o * w, x1 + o * e, z0 - o * n, z1 + o * s
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                a, b = min(x - X0, X1 - x), min(z - Z0, Z1 - z); d = min(a, b)
                if d > 3 + spread and y < y1 and not fill: continue
                if d < o - u and y < y1: g.set(x, y, z, B_.st('east' if a <= b and x - X0 == a else 'west' if a <= b else 'south' if z - Z0 == b else 'north')); self.floors.setdefault((x, z), y0); continue
                cor = max(a, b) < (5 if ((y - y0) // 2 % 2) == (a < b) else 2) and d == 0
                g.set(x, y, z, top if y == y1 and d > 0 else T.b if cor or y == y1 else B_.b)
                if y == y1: self.floors[(x, z)] = y1
                elif d <= 1: self.floors.setdefault((x, z), y0)
    return y1


def storey(self, x0, z0, x1, z1, y, h, skirt=2, win=2, bay=4, role='wall', wood='wood', floor='#floor', bars='dark_oak_fence', loops=True, posts=False, sides='nsew', blind=''):
    """One floor: boards below, plaster above, lattice windows in pairs, loopholes between them, a beam on top."""
    g, W, D = self.g, Mat(role), Mat(wood)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for q in range(0, h + 1): g.set(x, y + q, z, (D.b if q < skirt or q == h else W.b) if d == 0 else floor if q == 0 else AIR)
    for f, n, at in self.sides(x0, z0, x1, z1, sides):
        b = self.bays(n, bay)
        for i in range(len(b) - 1):
            m = (b[i] + b[i + 1]) / 2
            if win and f[0] not in blind and b[i + 1] - b[i] >= 3:
                for k in ({math.floor(m), math.ceil(m)} if m != int(m) else {int(m)} if b[i + 1] - b[i] < 5 else {int(m) - 1, int(m), int(m) + 1}):
                    for q in range(skirt, skirt + win): x, z = at(k, 0); g.set(x, y + q, z, bars)
                    x, z = at(k, 1); g.put(x, y + skirt - 1, z, D.up(OPP[f])); g.put(x, y + skirt + win, z, D.sb('top')) if h > skirt + win else None
            if posts or i:
                x, z = at(b[i], 0); [g.set(x, y + q, z, D.b) for q in range(0, h + 1)] if posts else (g.set(x, y + skirt + 1, z, 'black_concrete') if loops and i and h > 4 else None)
    return y + h


def hafu(self, x, y, z, f, w=4, deep=5, role='roof', trim='trim', gold='gold_block', kara=False, steep=1.0):
    """A gable on a roof (千鳥破風), or a bowed one (唐破風): x, y, z the middle of its front, at the eaves."""
    g, R, T = self.g, Mat(role), Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); lo, hi = ('east', 'west') if sx else ('south', 'north')
    H = lambda q: (w * .72 * (math.cos(min(1, abs(q) / w) * math.pi) + 1) / 2 + .5) if kara else (w - abs(q)) * steep + .5 * (abs(q) > w - 1.5)
    for k in range(deep):
        for q in range(-w, w + 1):
            t = round(H(q) * 2) / 2; a, b = x + sx * q - dx * k, z + sz * q - dz * k; top = math.floor(t)
            for v in range(0, top + 1):
                if k == 0 or g.empty(a, y + v, b): g.set(a, y + v, b, '#wall' if v < top else R.b if k else T.b)
            up = y + top + 1
            if k == 0 or g.empty(a, up, b): g.set(a, up, b, (R.sb() if t - top < .5 else R.b) if kara or q == 0 else R.st(lo if q < 0 else hi))
            if k == 0:                                                 # it comes out over its front
                a, b = a + dx, b + dz; g.set(a, up, b, (R.sb() if t - top < .5 else R.b) if kara or q == 0 else R.st(lo if q < 0 else hi)); g.set(a, up - 1, b, T.b if abs(q) < w else T.up(hi if q > 0 else lo))
    g.set(x + dx, y + int(H(0)) - 1, z + dz, gold)
    for k in range(-1, deep): g.set(x - dx * k, y + int(H(0)) + 2, z - dz * k, T.sb() if k > -1 else T.b)


def climb(self, x, y, z, n, f, wide=2, role='wood', head=4):
    """A stair within a house, open below, through the floor over it."""
    g, T = self.g, Mat(role); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for i in range(n):
        for q in range(wide):
            a, b = x + sx * q + dx * i, z + sz * q + dz * i; g.set(a, y + i + 1, b, T.st(f))
            if i: g.set(a, y + i, b, T.up(OPP[f]))
            for h in range(2, head + 2):
                if i + h <= n + head: g.set(a, y + i + h, b, AIR)


def dobei(self, x0, z0, x1, z1, y, out, foot=0, h=4, role='wall', loops=4):
    """A plastered wall under its own little roof, loopholes in it."""
    g, W, R, D = self.g, Mat(role), Mat('roof'), Mat('wood'); n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); dx, dz = DIRS[out]
    for k in range(n + 1):
        x, z = x0 + ux * k, z0 + uz * k
        for q in range(foot): g.set(x, y + 1 + q, z, '#base')
        for q in range(foot, h): g.set(x, y + 1 + q, z, D.b if q == foot or k % 8 == 0 else 'black_concrete' if loops and k % loops == 2 and q == foot + 2 else W.b)
        g.set(x, y + h + 1, z, R.b); g.set(x, y + h + 2, z, R.sb())
        for s, f in ((1, out), (-1, OPP[out])): g.put(x + dx * s, y + h + 1, z + dz * s, R.st(OPP[f]))


def kiri(self, x0, z0, x1, z1, y, axis='x', over=2, end=1, role='roof', ridge='ridge', fill='#wall', cap=True, steep=99, under=None):
    """A plain roof of two sides (切妻), as on the town houses of Kyoto and Takayama: half a block to the step (their tiles lie at four and a half in ten), thin at the eaves and the verge, one low course of ridge. y: over the wall's head. end: how
    far out over the gables, or (at the low end, at the high end). steep: from so many steps in, a whole block to the step (thatch: 1). Returns the ridge's height."""
    g, R, T = self.g, Mat(role), Mat(ridge); u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); e0, e1 = end if isinstance(end, tuple) else (end, end); m = (v0 + v1) / 2; at = (lambda u, v, q: (u, q, v)) if axis == 'x' else (lambda u, v, q: (v, q, u))
    lo, hi = ('south', 'north') if axis == 'x' else ('east', 'west'); n = (v1 - v0) / 2 + over; hh = lambda d: .5 + min(d, steep) * .5 + max(0, d - steep) * 1.; py = 0
    for u in range(u0 - e0, u1 + e1 + 1):
        for v in range(v0 - over, v1 + over + 1):
            d = n - abs(v - m); t = hh(math.floor(d) if d == int(d) else math.floor(d)); iy = math.ceil(t) - 1; mid = abs(v - m) < .6; inn = d >= over and u0 <= u <= u1; py = max(py, iy)
            g.set(*at(u, v, y + iy), R.sb() if t != int(t) else R.b if mid else R.st(lo if v < m else hi))
            if inn or (t == int(t) and False): g.put(*at(u, v, y + iy - 1), R.b if t != int(t) or mid else R.b) if iy > 0 and g.empty(*at(u, v, y + iy - 1)) and (u not in (u0, u1)) and False else None
            if u in (u0, u1) and v0 <= v <= v1: [g.set(*at(u, v, y + q), fill) for q in range(0, iy)]
            elif v in (v0, v1) and u0 <= u <= u1: [g.set(*at(u, v, y + q), fill) for q in range(0, iy)]
            if cap and mid: g.set(*at(u, v, y + iy + (1 if t == int(t) else 0)), T.sb() if t == int(t) else T.b)
    return y + py + 1


Castle.ishi, Castle.storey, Castle.hafu, Castle.climb, Castle.dobei, Castle.kiri = ishi, storey, hafu, climb, dobei, kiri
