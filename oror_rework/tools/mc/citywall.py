"""citywall.py (r114, the user: "サイズが統一されすぎてるかな もっと多様でいいよ 横に広くてもいいんよ"): walls that follow any outline - a circle, an oval, a polygon - and moats before them. An outline is a function (x, z) -> (how far within its edge, how far along it)."""
import math
from grandkit import *  # noqa: F401,F403


def oval(cx, cz, a, b, p=2.0):
    """An ellipse (p > 2: squarer)."""
    def f(x, z):
        u, v = (x - cx) / a, (z - cz) / b; r = (abs(u) ** p + abs(v) ** p) ** (1 / p)
        if r < 1e-6: return min(a, b), 0
        g = math.hypot(u / a, v / b) / r if p == 2 else math.hypot(abs(u) ** (p - 1) / a, abs(v) ** (p - 1) / b) / r ** (p - 1)                     # how fast r grows here
        return (1 - r) / max(g, 1e-6), math.atan2(v, u) * (a + b) / 2
    return f


def poly(pts):
    """A polygon, its corners in order."""
    n = len(pts); L = [0]
    for i in range(n): L.append(L[-1] + math.dist(pts[i], pts[(i + 1) % n]))
    def f(x, z):
        best, at, ins = 1e9, 0, False
        for i in range(n):
            (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]; dx, dz = bx - ax, bz - az; q = dx * dx + dz * dz; t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / q)); d = math.hypot(x - ax - t * dx, z - az - t * dz)
            if d < best: best, at = d, L[i] + t * math.sqrt(q)
            if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax: ins = not ins
        return best if ins else -best, at
    return f


def field(f, x0, z0, x1, z1): return {(x, z): f(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def pave(k, D, s='#pave', y=0, from_=0):
    for (x, z), (d, _s) in D.items():
        if d >= from_: k.g.set(x, y, z, s); k.floors[(x, z)] = y


def moat(k, D, a, b, s='water[level=0]', edge='#base', rail=None, skip=None):
    """A ditch from a to b blocks without the edge, kerbs on both its sides."""
    g = k.g
    for (x, z), (d, u) in D.items():
        q = -d
        if not a <= q <= b or skip and skip(x, z): continue
        e = q < a + 1 or q > b - 1; g.set(x, 0, z, edge if e else s); k.floors[(x, z)] = 0
        if rail and q > b - 1: g.set(x, 1, z, rail(x, z))


def ring(k, D, y0, h, th=4, role='wall', trim='trim', base='base', walk='#pave', bay=9, loops=True, skip=None, crown='merlon'):
    """The wall itself: thick, a foot that spreads, pilasters with blind arches between, a string, corbels, a walk between a breastwork and a low rail."""
    g = k.g; W, T, F = Mat(role), Mat(trim), Mat(base); top = y0 + h
    out = lambda x, z: outward(*(lambda a, b: (a, b))(*grad(x, z)))
    def grad(x, z):
        gx = D.get((x + 1, z), (0,))[0] - D.get((x - 1, z), (0,))[0]; gz = D.get((x, z + 1), (0,))[0] - D.get((x, z - 1), (0,))[0]; return -gx, -gz
    for (x, z), (d, u) in D.items():
        if d < -2.2 or d >= th or skip and skip(x, z): continue
        q = u % bay; m = abs(q - bay / 2)
        if d >= 0:
            for y in range(y0, top + 1): g.set(x, y, z, F.b if y < y0 + 3 else T.b if y == top - 4 and d < 1 else W.b if y < top else T.b if d < 1 or d >= th - 1 else walk)
            k.floors[(x, z)] = y0
            if d < 1:
                g.set(x, top + 1, z, W.b); j = int(u) % 4
                if crown == 'merlon': g.set(x, top + 2, z, T.b if j < 2 else T.sb())
                if j < 2 and crown == 'merlon': g.set(x, top + 3, z, T.sb())
                if crown == 'tail': (g.set(x, top + 2, z, W.b), g.set(x, top + 3, z, W.sb()) if j != 1 else None) if j < 3 else None
                if m < 2.6 and h > 8:                                   # the blind arch
                    c = top - 6 - (1 if m > 1.6 else 0)
                    for y in range(y0 + 4, c + 1): g.set(x, y, z, AIR)
                    g.set(x, y0 + 4, z, F.sb()) if False else None
            elif d < 2 and m < .6 and loops and h > 8: [g.set(x, y, z, 'iron_bars') for y in (y0 + 6, y0 + 7)]
            if d >= th - 1: g.set(x, top + 1, z, T.wl)
        elif d >= -1:
            f = OPP[out(x, z)]
            if m > bay / 2 - 1.1: [g.put(x, y, z, F.b if y < y0 + 3 else W.b) for y in range(y0, top - 3)]; g.put(x, top - 3, z, T.st(f))
            else: g.put(x, y0, z, F.b); g.put(x, y0 + 1, z, F.b); g.put(x, y0 + 2, z, F.st(f))
            g.put(x, top - 1, z, T.up(f)) if int(u) % 3 != 1 else None; g.set(x, top, z, T.b)
        elif d >= -2: g.put(x, y0, z, F.b); g.put(x, y0 + 1, z, F.st(OPP[out(x, z)])) if m > bay / 2 - 1.1 else None


def climb(k, x, z, y0, h, f, half=1, role='trim', under='wall'):
    """A stair up along the inside of a wall towards f, its first step at (x, z); at its head a landing that reaches to the walk on either side."""
    g = k.g; T, W = Mat(role), Mat(under); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for i in range(h):
        for q in range(-half, half + 1):
            a, b = x + dx * i + sx * q, z + dz * i + sz * q; g.set(a, y0 + i + 1, b, T.st(f)); [g.set(a, y, b, W.b) for y in range(y0 + 1, y0 + i + 1)]; [g.set(a, y0 + v, b, AIR) for v in range(i + 2, i + 6)]
    for i in range(h, h + 3):
        for s in (-1, 1):                                               # out to the wall, however far it bends away there
            run = []
            for q in range(half + 1, half + 10):
                a, b = x + dx * i + sx * q * s, z + dz * i + sz * q * s
                if g.get(a, y0 + h, b) not in (None, AIR): [(g.set(*c, '#pave'), [g.put(c[0], y, c[2], W.b) for y in range(y0 + h - 2, y0 + h)], [g.set(c[0], y0 + h + v, c[2], AIR) for v in (1, 2, 3)]) for c in run]; [g.set(a, y0 + h + v, b, AIR) for v in (1, 2)]; break
                run.append((a, y0 + h, b))
        for q in range(-half - 4, half + 5):
            a, b = x + dx * i + sx * q, z + dz * i + sz * q; s = g.get(a, y0 + h, b)
            if abs(q) <= half or s is not None and s != AIR: g.set(a, y0 + h, b, '#pave' if abs(q) <= half or s == '#trim' and not g.empty(a, y0 + h + 1, b) and False else s); [g.set(a, y0 + h + v, b, AIR) for v in (1, 2)] if abs(q) <= half + 1 else None
            if abs(q) <= half: [g.set(a, y, b, W.b) for y in range(y0 + 1, y0 + h)]
