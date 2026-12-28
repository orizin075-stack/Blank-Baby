"""What the three great cities' maps are drawn with: strokes along lines, filled shapes, lots."""
import math

import numpy as np
from PIL import Image, ImageDraw


def fill(c, pts):
    """The places inside a closed line: a place's middle is asked, row by row, how often the line is crossed west of it (MetroPlan.java does the same)."""
    P = [(float(x), float(z)) for x, z in pts]; out = np.zeros((c.n, c.n), bool); z0, z1 = int(min(z for _, z in P)), int(max(z for _, z in P))
    for z in range(max(-c.half, z0 - 1), min(c.half, z1 + 2)):
        y = z + .5; X = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(P, P[1:] + P[:1]) if (a[1] > y) != (b[1] > y))
        for q in range(0, len(X) - 1, 2):
            a, b = math.ceil(X[q] - .5), math.ceil(X[q + 1] - .5)
            if b > a: out[z + c.half, max(0, a + c.half):max(0, b + c.half)] = True
    return out


def stroke(c, pts, wide, closed=False, start=0.0):
    """Along a line of points: D, how far a place lies to the right of it (left: negative; seen from above, walking on), S, how far along, K, which stretch. Places farther than wide: D = 9999."""
    D = np.full((c.n, c.n), 9999., np.float32); S = np.zeros((c.n, c.n), np.float32); K = np.zeros((c.n, c.n), np.int16); P = [tuple(map(float, p)) for p in pts]; P = P + [P[0]] if closed else P; s = start; best = np.full((c.n, c.n), 1e9, np.float32)
    for k, (a, b) in enumerate(zip(P, P[1:])):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1e-6: continue
        x0, x1 = int(max(0, min(a[0], b[0]) - wide - 2 + c.half)), int(min(c.n, max(a[0], b[0]) + wide + 3 + c.half)); z0, z1 = int(max(0, min(a[1], b[1]) - wide - 2 + c.half)), int(min(c.n, max(a[1], b[1]) + wide + 3 + c.half))
        if x0 >= x1 or z0 >= z1: s += l; continue
        X, Z = c.X[z0:z1, x0:x1] - a[0], c.Z[z0:z1, x0:x1] - a[1]; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); t = X * u[0] + Z * u[1]; d = Z * u[0] - X * u[1]; tc = np.clip(t, 0, l); far = np.hypot(X - tc * u[0], Z - tc * u[1]).astype(np.float32)       # (as the game reckons it, to the last bit)
        w = (far < best[z0:z1, x0:x1]) & (far <= wide); best[z0:z1, x0:x1][w] = far[w]; sg = np.where(d >= 0, 1, -1); D[z0:z1, x0:x1][w] = (far * sg)[w]; S[z0:z1, x0:x1][w] = (s + tc)[w]; K[z0:z1, x0:x1][w] = k; s += l
    return D, S, K


def rect(c, x0, z0, x1, z1):
    """The places of a rectangle, both corners in it, as slices."""
    return slice(max(0, z0 + c.half), min(c.n, z1 + 1 + c.half)), slice(max(0, x0 + c.half), min(c.n, x1 + 1 + c.half))


def noise(shape, cell, seed, octaves=3):
    """Smooth noise about 0, roughly -1 .. 1."""
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1.; tot = 0
    for o in range(octaves):
        s = max(2, cell >> o); g = r.standard_normal((shape[0] // s + 3, shape[1] // s + 3)).astype(np.float32); zi, xi = np.arange(shape[0]) / s, np.arange(shape[1]) / s; z0, x0 = zi.astype(int), xi.astype(int); fz, fx = (lambda v: v * v * (3 - 2 * v))(zi - z0), (lambda v: v * v * (3 - 2 * v))(xi - x0)
        a = g[z0] * (1 - fz)[:, None] + g[z0 + 1] * fz[:, None]; out += amp * (a[:, x0] * (1 - fx)[None] + a[:, x0 + 1] * fx[None]); tot += amp; amp *= .5
    return out / tot


class Lots:
    """What ground is taken, and how a drawing finds its place on what is free."""
    def __init__(self, c, free): self.c, self.free = c, free.copy(); self.sum()

    def sum(self): self.I = np.pad(np.cumsum(np.cumsum(self.free.astype(np.int32), 0), 1), ((1, 0), (1, 0)))

    def ok(self, x, z, w, d):
        x += self.c.half; z += self.c.half
        if x < 0 or z < 0 or x + w > self.c.n or z + d > self.c.n: return False
        I = self.I; return I[z + d, x + w] - I[z, x + w] - I[z + d, x] + I[z, x] == w * d and self.free[z:z + d, x:x + w].all()

    def take(self, x, z, w, d): x += self.c.half; z += self.c.half; self.free[max(0, z):z + d, max(0, x):x + w] = False
