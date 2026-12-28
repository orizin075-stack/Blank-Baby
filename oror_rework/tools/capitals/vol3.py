"""A block of stone to carve the great buildings from: layers of whole masks instead of single places. A building of four or eight like sides is carved once as a quarter and stood four times."""
import numpy as np

from metro import join, split


class Vol:
    def __init__(self, x0, y0, z0, x1, y1, z1):
        self.x0, self.y0, self.z0 = x0, y0, z0; self.w, self.h, self.d = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1; self.a = np.zeros((self.h, self.d, self.w), np.uint16); self.pal, self.pid = [None], {}
        self.x, self.z = np.meshgrid(np.arange(x0, x1 + 1, dtype=np.float32), np.arange(z0, z1 + 1, dtype=np.float32)); self.r = np.hypot(self.x, self.z); a, b = abs(self.x), abs(self.z); self.o = np.maximum(np.maximum(a, b), (a + b) / 1.41421356); self.t = np.arctan2(self.z, self.x)
        self.xi, self.zi = np.round(self.x).astype(int), np.round(self.z).astype(int); self.diag = (a + b) / 1.41421356 > np.maximum(a, b)
        self.u = np.where(self.diag, (self.x * np.sign(self.z + 1e-6) - self.z * np.sign(self.x + 1e-6)) / 1.41421356 * np.sign(self.x + 1e-6) * np.sign(self.z + 1e-6), np.where(a > b, self.z, self.x))     # along the face one stands nearest to
        self.be = {}

    def id(self, s):
        if s not in self.pid: self.pid[s] = len(self.pal); self.pal.append(s)
        return self.pid[s]

    def lay(self, y, m, s, only=None):
        """At one height: s where m; only 'air': where something is; 'none': where nothing is yet."""
        if not self.y0 <= y < self.y0 + self.h: return
        L = self.a[y - self.y0]
        if only == 'none': m = m & (L == 0)
        elif only == 'some': m = m & (L > 0)
        elif only: m = m & (L == self.id(only))
        L[m] = self.id(s)

    def rise(self, m, y0, y1, s, only=None):
        for y in range(max(y0, self.y0), min(y1, self.y0 + self.h - 1) + 1): self.lay(y, m, s, only)

    def set(self, x, y, z, s, be=None):
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        if 0 <= i < self.w and 0 <= j < self.h and 0 <= k < self.d: self.a[j, k, i] = self.id(s); be and self.be.__setitem__((x, y, z), be)

    def get(self, x, y, z):
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        return self.pal[self.a[j, k, i]] if 0 <= i < self.w and 0 <= j < self.h and 0 <= k < self.d else None

    def paste(self, d, x, y, z, turn=0):
        """A drawing of kit3 set into it."""
        from metro import turned
        cos = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn % 4]; memo = {}
        for (a, b, c), s in d.c.items():
            if s not in memo: memo[s] = turned(s, turn)
            X, Z = a * cos[0] - c * cos[1], a * cos[1] + c * cos[0]; self.set(x + X, y + b, z + Z, memo[s], d.be.get((a, b, c)))


def stand(city, name, v, x, y, z, turns=(0,), cut=48):
    """Sets it down in pieces of so many blocks each way: a piece is read only when somebody comes near, and like pieces are kept once."""
    ids = np.array([0] + [city.st(s) + 1 for s in v.pal[1:]], np.uint16); A = ids[v.a]; seen = city.__dict__.setdefault('pieces', {})
    for j in range(0, v.h, cut):
        for k in range(0, v.d, cut):
            for i in range(0, v.w, cut):
                q = A[j:j + cut, k:k + cut, i:i + cut]
                if not q.any(): continue
                Y, Z, X = np.nonzero(q); lo = Y.min(), Z.min(), X.min(); q = q[lo[0]:Y.max() + 1, lo[1]:Z.max() + 1, lo[2]:X.max() + 1]; at = (v.x0 + i + int(lo[2]), v.y0 + j + int(lo[0]), v.z0 + k + int(lo[1])); h, d, w = q.shape
                be = [((a - at[0], b - at[1], c - at[2]), t) for (a, b, c), t in v.be.items() if 0 <= a - at[0] < w and 0 <= b - at[1] < h and 0 <= c - at[2] < d]; key = (q.shape, q.tobytes(), str(be)); n = seen.get(key)
                if n is None: n = '%s.%d.%d.%d' % (name, i // cut, j // cut, k // cut); seen[key] = n; assert n not in city.tpl, n; city.tpl[n] = dict(cells=q.copy(), at=(0, 0, 0), be=be, i=len(city.tpl))
                for t in turns:
                    a, b = at[0], at[2]; px, pz = [(a, b), (-b - d + 1, a), (-a - w + 1, -b - d + 1), (b, -a - w + 1)][t % 4]; city.place(n, x + px, y + at[1], z + pz, t)
