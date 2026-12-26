"""grandshift.py (r114): a part of a castle, drawn once at its own place, set down elsewhere and turned: with at(k, dx, dy, dz, t): part(k, ...). t quarter turns: what looked south looks west, then north, then east."""
from contextlib import contextmanager
from quarter import FACE, turned

BACK = {v: k for k, v in FACE.items()}


def role(s, t):
    if s is None or not t: return s
    if s[0] == '#':
        if '|st|' not in s: return s
        p = s.split('|')
        for _ in range(t % 4): p[2] = FACE[p[2]]
        return '|'.join(p)
    return turned(s, t % 4)


class Moved:
    """The grid as seen from the moved part."""
    def __init__(self, g, dx, dy, dz, t):
        self.g, self.d, self.t = g, (dx, dy, dz), t % 4; self.rng = g.rng

    def p(self, x, y, z):
        x, y, z = round(x), round(y), round(z); a, b = ((x, z), (-z, x), (-x, -z), (z, -x))[self.t]; return a + self.d[0], y + self.d[1], b + self.d[2]

    def set(self, x, y, z, s, be=None):
        if s is None: return self.g.set(*self.p(x, y, z), s, be)
        if s[0] != '#' and '[' in s and not s.startswith('minecraft:'): s = 'minecraft:' + s
        return self.g.set(*self.p(x, y, z), role(s, self.t), be)

    def get(self, x, y, z): return role(self.g.get(*self.p(x, y, z)), 4 - self.t if self.t else 0)

    def empty(self, x, y, z): return self.g.empty(*self.p(x, y, z))

    def put(self, x, y, z, s, be=None):
        if self.empty(x, y, z): self.set(x, y, z, s, be)

    def box(self, x0, y0, z0, x1, y1, z1, s): [self.set(x, y, z, s) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)]

    @property
    def c(self): raise AttributeError('a moved part does not look through the whole grid')


class Floors:
    def __init__(self, f, m): self.f, self.m = f, m

    def q(self, k): a = self.m.p(k[0], 0, k[1]); return a[0], a[2]

    def __setitem__(self, k, v): self.f[self.q(k)] = v + self.m.d[1]

    def setdefault(self, k, v): return self.f.setdefault(self.q(k), v + self.m.d[1])

    def get(self, k, d=None): v = self.f.get(self.q(k)); return d if v is None else v - self.m.d[1]

    def __getitem__(self, k): return self.f[self.q(k)] - self.m.d[1]

    def __contains__(self, k): return self.q(k) in self.f


@contextmanager
def at(k, dx=0, dy=0, dz=0, t=0):
    g, f = k.g, k.floors; m = Moved(g, dx, dy, dz, t); k.g, k.floors = m, Floors(f, m)
    guns = len(k.guns) if isinstance(getattr(k, 'guns', None), list) else None
    try: yield k
    finally:
        k.g, k.floors = g, f
        if guns is not None: k.guns[guns:] = [m.p(*q[:3]) + tuple(q[3:]) for q in k.guns[guns:]]
