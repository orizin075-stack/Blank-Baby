"""granddark.py (r114): what the three dark castles share on top of grandkit: rock, horns, tall lights with tracery, chains."""
from grandkit import *  # noqa: F401,F403


def crag(self, inside, y1, role='rock', reach=9, top='#pave', seed=5, x0=4, x1=96, z0=4, z1=96, rough=2.4):
    """A height of living rock under a place: flat where inside(x, z) >= 0 (how far in from its edge), falling away in ledges beyond."""
    g = self.g; L = lattice(seed); K = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]; X = np.array([q[0] for q in K]); Z = np.array([q[1] for q in K]); n1 = cloud(L, X, X * 0, Z, 7.); n2 = cloud(L, X, X * 0 + 9, Z, 2.6)
    for (x, z), a, b in zip(K, n1, n2):
        d = inside(x, z); e = d + (a - .5) * rough * 2 + (b - .5) * rough
        if d >= 0: h = y1
        else:
            t = max(0., 1 + (e - 1) / reach)
            if t <= .02: continue
            h = int(y1 * t ** 1.35 + (b - .5) * 2.2); h = max(0, min(y1 - 1, h))
        for y in range(0, h + 1): g.set(x, y, z, top if y == h and d >= 0 else '#' + role)
        self.floors[(x, z)] = h if d >= 0 else 0


def horn(self, pts, role, r0, r1, n=None):
    """A curved horn or claw through the points, thinning."""
    g = self.g; n = n or int(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * 2.2) + 2
    for i in range(n + 1):
        t = i / n; q = list(pts)
        while len(q) > 1: q = [tuple(a + (b - a) * t for a, b in zip(q[k], q[k + 1])) for k in range(len(q) - 1)]
        x, y, z = q[0]; r = r0 + (r1 - r0) * t; m = int(math.ceil(r))
        for dx in range(-m, m + 1):
            for dy in range(-m, m + 1):
                for dz in range(-m, m + 1):
                    if dx * dx + dy * dy + dz * dz <= r * r + .3: g.set(x + dx, y + dy, z + dz, '#' + role)


def lancet(self, x, y, z, f, half, h, cols, deep=1, trim='trim', bars='polished_blackstone_brick_wall'):
    """A tall pointed light: its frame, glass in colours set back, a bar up the middle and across, a little rose in its head."""
    g, T = self.g, Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for q in range(-half - 1, half + 2):
        c = h - (abs(q) / (half + .6)) ** 1.5 * (half + 1) * 1.25 if abs(q) <= half else -1
        for v in range(0, h + 2):
            a, b = x + sx * q, z + sz * q
            if v <= c and abs(q) <= half:
                for o in range(deep): g.set(a - dx * o, y + v, b - dz * o, AIR)
                mid = q == 0 and half >= 2 and v < h - half - 1; s = bars if mid or v % 6 == 5 and v < h - half - 2 else '%s_stained_glass%s' % (cols[(v // 3 + abs(q)) % len(cols)], '_pane'); g.set(a - dx * deep, y + v, b - dz * deep, s)
            elif abs(q) <= half and v <= c + 1.6 or abs(q) == half + 1 and v <= h - half: g.set(a, y + v, b, T.b)
        a, b = x + sx * q, z + sz * q; g.set(a, y - 1, b, T.b); g.put(a + dx, y - 1, b + dz, T.up(OPP[f]))


def pinnacle(self, x, z, y, h=6, r=0, trim='trim', tip='lightning_rod[facing=up,powered=false,waterlogged=false]'):
    g, T = self.g, Mat(trim)
    for q in range(h):
        g.set(x, y + q, z, T.b if q < h * .6 else T.wl)
        if q in (0, int(h * .4)): [g.put(x + dx, y + q, z + dz, T.st(OPP[f])) for f, (dx, dz) in DIRS.items()]
    g.set(x, y + h, z, tip)


def rose(self, x, y, z, f, r, cols, trim='trim', deep=1):
    g, T = self.g, Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for a in range(-r - 1, r + 2):
        for b in range(-r - 1, r + 2):
            d = math.hypot(a, b); X, Z = x + sx * a, z + sz * a
            if d <= r + .3:
                an = math.degrees(math.atan2(b, a)) % 45; spoke = min(an, 45 - an) * math.pi / 180 * d < .42 and 1.4 < d; ring = abs(d - r * .55) < .5
                for o in range(deep): g.set(X - dx * o, y + b, Z - dz * o, AIR)
                g.set(X - dx * deep, y + b, Z - dz * deep, T.b if spoke or d < .6 else T.b if ring and False else '%s_stained_glass' % cols[(0 if d < r * .4 else 1 if d < r * .72 else 2) % len(cols)])
            elif d <= r + 1.35: g.set(X, y + b, Z, T.b); g.put(X + dx, y + b, Z + dz, T.b) if d > r + .9 and False else None


def chains(self, p0, p1, sag=6, block='chain'):
    g = self.g; n = int(math.dist(p0, p1) * 1.4); last = None
    for i in range(n + 1):
        t = i / n; x, y, z = (a + (b - a) * t for a, b in zip(p0, p1)); y -= sag * 4 * t * (1 - t); k = (round(x), round(y), round(z))
        if k != last: ax = 'x' if abs(p1[0] - p0[0]) >= abs(p1[2] - p0[2]) else 'z'; g.put(*k, '%s[axis=%s,waterlogged=false]' % (block, ax if last is None or k[1] == last[1] else 'y')); last = k


Castle.crag, Castle.horn, Castle.lancet, Castle.pinnacle, Castle.rose, Castle.chains = crag, horn, lancet, pinnacle, rose, chains
