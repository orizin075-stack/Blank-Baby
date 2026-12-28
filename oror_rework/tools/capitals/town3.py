"""How the three great cities' streets are laid and lined with houses.

Streets go only where the ground is free over their whole width (walls, rivers, squares and what already stands cut them off); houses stand along both sides with their fronts on the street, as wide and as deep as there is room for;
then what is left between them is filled with small things. Nothing ever stands on anything else: every drawing asks for its whole ground (Lots) and takes it with a margin."""
import random

import numpy as np

from raster import Lots, rect


class Town:
    def __init__(self, c, seed=1): self.c, self.r = c, random.Random(seed); self.lots = Lots(c, c.free & (c.kind == 1)); self.streets = []; self.count = {}; self.guests = []

    def fresh(self): self.lots.sum()

    def runs(self, axis, at, half, lo, hi, least=22):
        """Where along that line the street's whole width is free."""
        c = self.c; f = self.lots.free; a = f[at - half + c.half:at + half + 1 + c.half, lo + c.half:hi + 1 + c.half].all(0) if axis == 'x' else f[lo + c.half:hi + 1 + c.half, at - half + c.half:at + half + 1 + c.half].all(1); out = []; s = None
        for i, v in enumerate(list(a) + [False]):
            if v and s is None: s = i
            if not v and s is not None:
                if i - s >= least: out.append((lo + s, lo + i - 1))
                s = None
        return out

    def street(self, axis, at, half, lo, hi, tab, name='', least=22, kind=1):
        """tab[distance from its edge][way along]: columns."""
        for a, b in self.runs(axis, at, half, lo, hi, least):
            self.c.band(axis, at, half, a, b, {1: tab}, kind=kind); q = (slice(at - half + self.c.half, at + half + 1 + self.c.half), slice(a + self.c.half, b + 1 + self.c.half)); self.lots.free[q if axis == 'x' else q[::-1]] = False; self.streets.append((axis, at, half, a, b, name))

    def grid(self, box, px, pz, half, tab, name, least=22, jitter=5, cross=True):
        """Streets both ways through a quarter, not all the same way apart. Those that run along x are laid first; those across them join them (crossings are free of houses anyway)."""
        x0, z0, x1, z1 = box; r = self.r; z = z0 + pz // 2; ways = []
        while z < z1 - half: ways.append(('x', z, x0, x1)); z += pz + r.randint(-jitter, jitter)
        x = x0 + px // 2; downs = []
        while x < x1 - half: downs.append(('z', x, z0, z1)); x += px + r.randint(-jitter, jitter)
        free = self.lots.free.copy()                                    # (both ways see the ground as it was before either)
        for ax, at, lo, hi in ways: self.street(ax, at, half, lo, hi, tab, name, least)
        if cross:
            now = self.lots.free; self.lots.free = free; mark = len(self.streets)
            for ax, at, lo, hi in downs: self.street(ax, at, half, lo, hi, tab, name, least)
            self.lots.free = now
            for ax, at, h, a, b, _ in self.streets[mark:]: now[a + self.c.half:b + 1 + self.c.half, at - h + self.c.half:at + h + 1 + self.c.half] = False
        self.fresh()

    def put(self, name, x, y, z, turn, margin=1):
        """Stands it there if its ground is free."""
        x0, z0, x1, z1 = self.c.ground(name, x, z, turn)
        if not self.lots.ok(x0, z0, x1 - x0 + 1, z1 - z0 + 1): return False
        self.c.stand(name, x, self.height(x0, z0) if y is None else y, z, turn); self.lots.take(x0 - margin, z0 - margin, x1 - x0 + 1 + 2 * margin, z1 - z0 + 1 + 2 * margin); self.count[name] = self.count.get(name, 0) + 1; self.guests.append((name, x, z, turn)); return True

    def spot(self, x, z, x0, z0, w, d, far=160):
        """The nearest place to x, z where a building whose ground runs from x0, z0 for w by d finds room."""
        self.fresh()
        for q in range(0, far, 4):
            L = [(x, z)] if q == 0 else [(x + a, z + b) for a in range(-q, q + 1, 4) for b in range(-q, q + 1, 4) if max(abs(a), abs(b)) == q]
            for a, b in sorted(L, key=lambda p: (p[0] - x) ** 2 + (p[1] - z) ** 2):
                if self.lots.ok(a + x0, b + z0, w, d): self.lots.take(a + x0, b + z0, w, d); return a, b
        raise ValueError('no room by %d %d for %d by %d' % (x, z, w, d))

    def height(self, x, z): return int(self.c.H[z + self.c.half, x + self.c.half])

    def line(self, names, streets=None, gap=(0, 1, 2), setback=0, level=True):
        """Houses along both sides of the streets. names: {quarter: [(drawing, weight), ...]}."""
        c, r = self.c, self.r
        for axis, at, half, a, b, q in (self.streets if streets is None else streets):
            if q not in names: continue
            for side in (-1, 1):
                turn = ({-1: 0, 1: 2} if axis == 'x' else {-1: 3, 1: 1})[side]; s = a + r.randint(0, 4); last = None      # north of a street one looks south; west of it, east
                while s < b - 6:
                    L = [n for n, w in names[q] for _ in range(w) if n != last]; r.shuffle(L); done = False; seen = set()
                    for n in L:
                        if n in seen: continue
                        seen.add(n); x0, z0, x1, z1 = c.ground(n, 0, 0, turn); w = (x1 - x0 if axis == 'x' else z1 - z0) + 1
                        if s + w - 1 > b + 2: continue
                        edge = at + side * (half + 1 + setback)
                        if axis == 'x': x, z = s - x0, edge - (z0 if side > 0 else z1)
                        else: z, x = s - z0, edge - (x0 if side > 0 else x1)
                        X0, Z0, X1, Z1 = c.ground(n, x, z, turn)
                        if level and self.lots.ok(X0, Z0, X1 - X0 + 1, Z1 - Z0 + 1) and self.put(n, x, None, z, turn, 0): s += w + r.choice(gap); last = n; done = True; break
                    if not done: s += 3

    def infill(self, names, box, step=3, tries=1, margin=1):
        """Small things on what is left."""
        c, r = self.c, self.r; x0, z0, x1, z1 = box; L = [n for n, w in names for _ in range(w)]; size = {n: [c.ground(n, 0, 0, t) for t in range(4)] for n, _ in names}; self.fresh()
        for z in range(z0, z1, step):
            for x in range(x0, x1, step):
                if not self.lots.free[z + c.half, x + c.half]: continue
                for _ in range(tries):
                    n = r.choice(L); t = r.randrange(4); a, b, e, f = size[n][t]
                    if self.put(n, x - a, None, z - b, t, margin): break


def paving(half, period, f):
    """f(distance from the middle, way along) -> the block of the street's top."""
    return [[f(abs(v), u) for u in range(period)] for v in range(-half, half + 1)]


def _along(self, line, half, names, closed=False, step=3, sides=(-1, 1), slack=9, gap=(0, 1, 2)):
    """Houses along a road that bends: each faces the road as nearly as four ways allow, as close to it as its ground lets it."""
    import math
    c, r = self.c, self.r; P = [tuple(map(float, p)) for p in line]; P += [P[0]] if closed else []; L = [n for n, w in names for _ in range(w)]
    for side in sides:
        s0 = 0.; nxt = r.random() * 6; last = None
        for a, b in zip(P, P[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l < 1e-6: continue
            u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); v = (-u[1] * side, u[0] * side)
            while nxt < s0 + l:
                t = nxt - s0; q = r.sample(L, len(L)); done = False; turn = 0 if abs(v[1]) >= abs(v[0]) and v[1] < 0 else 2 if abs(v[1]) >= abs(v[0]) else 3 if v[0] < 0 else 1; seen = set()
                for n in q:
                    if n == last or n in seen: continue
                    seen.add(n); x0, z0, x1, z1 = c.ground(n, 0, 0, turn); w = max(x1 - x0, z1 - z0) + 1
                    for off in range(0, slack):                          # its middle so far from the road's middle
                        m = half + 1 + off + (abs(v[0]) * (x1 - x0 + 1) + abs(v[1]) * (z1 - z0 + 1)) / 2; mx, mz = a[0] + u[0] * (t + w / 2) + v[0] * m, a[1] + u[1] * (t + w / 2) + v[1] * m; x, z = round(mx - (x0 + x1) / 2), round(mz - (z0 + z1) / 2)
                        if self.put(n, x, None, z, turn, 1): done = True; break
                    if done or len(seen) > 5: break
                if done: nxt += w + r.choice(gap); last = n
                else: nxt += step
            s0 += l


Town.along = _along


def ring(r, n=96, star=0.0, k=8, x=0, z=0):
    """A closed line about the middle; star: how far its points stand out (at the k ways, the first along +x)."""
    import math
    return [(round(x + r * (1 + star * math.cos(k * a)) * math.cos(a)), round(z + r * (1 + star * math.cos(k * a)) * math.sin(a))) for a in (2 * math.pi * i / n for i in range(n))]
