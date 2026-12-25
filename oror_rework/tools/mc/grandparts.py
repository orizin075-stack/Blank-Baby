"""grandparts.py (r114, the user: "もう少し凝ったの作って"): what makes a building rich in form and not only in its face. Each is a piece of real building: a spire in two stages with an open lantern between them, bays that hang out of a wall under roofs of their own,
gables of stone before a roof, walks on columns round a court, bridges from tower to tower, parapets with needles, buttresses that step back, arches that fly. They are hung on Castle; everything hangs outside or over one's head, so that no way is shut."""
import math
from grandkit import *  # noqa: F401,F403
from grandkit import Castle, Mat, DIRS, OPP, CW, CCW, AIR, outward, lantern

ROD = 'lightning_rod[facing=up,powered=false,waterlogged=false]'


def needle(self, x, z, y, h=5, role='trim', ball=None):
    """A pinnacle: a stone, a shaft, a cap, a point; h over all."""
    g, T = self.g, Mat(role); g.put(x, y, z, T.b)
    for v in range(1, h - 1): g.put(x, y + v, z, T.wl)
    if h > 4:
        for f, (dx, dz) in DIRS.items(): g.put(x + dx, y + 1, z + dz, T.st(OPP[f]))
    g.put(x, y + h - 1, z, ball or T.b); g.put(x, y + h, z, ROD)


def crested(self, x0, z0, x1, z1, y, sides='nsew', every=6, h=4, role='trim', out=1):
    """A parapet along the top of a wall: a rail of small posts on a course that juts out, a needle at every sixth and at the corners."""
    g, T = self.g, Mat(role)
    for f, n, at in self.sides(x0, z0, x1, z1, sides):
        m = max(1, round((n + 2 * out) / every)); P = {round(i * (n + 2 * out) / m) for i in range(m + 1)}
        for i, k in enumerate(range(-out, n + out + 1)):
            x, z = at(k, out)
            g.put(x, y - 1, z, T.up(OPP[f])); g.set(x, y, z, T.b)
            if i in P: self.needle(x, z, y + 1, h, role)
            else: g.put(x, y + 1, z, T.wl); g.put(x, y + 2, z, T.sb()) if i % 2 == 0 else None


def lanterned(self, cx, cz, r, y, h, role='roof', trim='trim', low=.36, light=None, needles=4):
    """A spire in two stages: a bell of tiles, on it an open lantern on columns with a light in it, on that the needle; and small towers round its foot. r: of the tower's head. Returns its top."""
    g, R, T = self.g, Mat(role), Mat(trim); lo = max(4, int(h * low)); r2 = max(2, int(round(r * .5))); L = light or lantern(self.P['lamp'])
    e = r + 1; N = [e] + [max(r2, int(round(r2 + (r - r2) * (1 - i / lo) ** 1.5 + .2))) for i in range(1, lo + 1)]
    for i, n in enumerate(N):
        up = self.disc(N[i + 1], 'spire') if i < lo else set(); inn = self.disc(max(0, min(n, N[min(i + 1, lo)]) - 1), 'spire')
        for q in self.disc(n, 'spire'):
            c = (cx + q[0], y + i, cz + q[1])
            g.set(*c, R.st(OPP[outward(*q)]) if i < lo and q not in up else R.b if i == lo or q not in inn else AIR)
    for q in self.disc(e, 'spire') - self.disc(r, 'spire'): g.put(cx + q[0], y - 1, cz + q[1], T.up(OPP[outward(*q)]))
    a = y + lo + 1; ring = self.disc(r2, 'spire') - self.disc(r2 - 1, 'spire'); inn = self.disc(r2 - 1, 'spire'); hh = 4 if r2 < 4 else 5
    for q in self.disc(r2, 'spire'): g.set(cx + q[0], a, cz + q[1], T.b)
    for q in self.disc(r2 + 1, 'spire') - self.disc(r2, 'spire'): g.set(cx + q[0], a, cz + q[1], T.up(OPP[outward(*q)]))
    for v in range(1, hh):
        for q in inn: g.set(cx + q[0], a + v, cz + q[1], AIR)
        for q in ring:
            post = abs(q[0]) == abs(q[1]) or 0 in q and r2 > 2 or r2 <= 2 and 0 not in q
            g.set(cx + q[0], a + v, cz + q[1], T.b if post and v in (1, hh - 1) else T.wl if post else (T.up(OPP[outward(*q)]) if v == hh - 1 else AIR))
    g.set(cx, a + 1, cz, T.b); g.set(cx, a + 2, cz, L)
    for q in self.disc(r2, 'spire'): g.set(cx + q[0], a + hh, cz + q[1], T.b)
    k = self.slim; self.slim = (1.0, 1.0); top = self.spire(cx, cz, r2, a + hh + 1, max(6, h - lo - hh - 1), role, lucarne=False, flare=1.0); self.slim = k
    for i in range(needles):                                             # the small ones about its foot
        an = math.pi / 4 + i * 2 * math.pi / needles; x, z = round(cx + math.cos(an) * (r + .3)), round(cz + math.sin(an) * (r + .3))
        g.set(x, y, z, T.b); self.needle(x, z, y + 1, max(5, h // 5), trim)
    return top


def oriel(self, x, y, z, f, w=1, h=4, role='wall', roof='roof', trim='trim', glass='#glass', floors=1, tip=True):
    """A bay hung out of a wall at (x, z), the wall's own face; its floor at y: three rings of stone under it, windows on three sides, a steep roof of its own with a point."""
    g, W, T, R = self.g, Mat(role), Mat(trim), Mat(roof); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); at = lambda q, o: (x + sx * q + dx * o, z + sz * q + dz * o); inn = OPP[f]; W1 = w + 1; a_, b_ = ('west', 'east') if sx else ('north', 'south')
    for i, (o, ww) in enumerate(((1, W1 - 1), (2, W1))):                 # what it stands on
        for q in range(-ww, ww + 1):
            for oo in range(1, o + 1): p = at(q, oo); g.put(p[0], y - 2 + i, p[1], T.up(inn) if oo == o and abs(q) < ww else T.b if oo < o else T.up(OPP[a_ if q < 0 else b_]))
    H = h * floors + (floors - 1)
    for v in range(0, H + 2):
        band = v == 0 or v == H + 1 or v % (h + 1) == 0
        for q in range(-W1, W1 + 1):
            for o in (1, 2):
                if o == 2 or abs(q) == W1:
                    p = at(q, o); c = abs(q) == W1 and o == 2; g.set(p[0], y + v, p[1], T.b if band or c else W.b if v % (h + 1) == 1 else glass)
                elif 0 < v <= H: p = at(q, o); g.set(p[0], y + v, p[1], AIR if v % (h + 1) else '#floor')
    top = y + H + 2
    for i in range(0, W1 + 3):                                           # its roof: three slopes that lean on the wall
        ww = W1 + 1 - i * (W1 + 1) / (W1 + 2.2)
        for q in range(-W1 - 1, W1 + 2):
            for o in range(1, 4):
                if abs(q) <= ww + .01 and o <= 3 - i * .55 or i == 0 and o <= 3:
                    e = abs(q) + 1 > ww or o + 1 > 3 - i * .55; p = at(q, o)
                    s = R.st(inn) if e and o + 1 > 3 - i * .55 and abs(q) + 1 <= ww else R.st(OPP[a_ if q < 0 else b_]) if e and q else R.b
                    (g.set if i == 0 else g.put)(p[0], top + i, p[1], s)
    if tip: p = at(0, 1); self.needle(p[0], p[1], top + W1 + 3, 3, trim)
    return top


def stonegable(self, x, y, z, f, w=2, h=5, role='wall', trim='trim', glass='#glass', needles=True):
    """A gable of stone that stands before a roof on the wall's head, as on the Loire: two lights, a pediment that steps, needles at either side."""
    g, W, T = self.g, Mat(role), Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); at = lambda q, o=0: (x + sx * q + dx * o, z + sz * q + dz * o); a_, b_ = ('east', 'west') if sx else ('south', 'north')
    for v in range(0, h + w + 2):
        ww = w if v < h else w - (v - h)
        if ww < 0: break
        for q in range(-ww, ww + 1):
            p = at(q); edge = abs(q) == ww; win = abs(q) <= w - 1 and 1 <= v < h and (q != 0 or w < 2)
            g.set(p[0], y + v, p[1], glass if win and not edge else T.b if edge or v in (0, h) or q == 0 and v < h else W.b)
            for b in range(1, 5):                                        # behind it, back to the roof
                p2 = at(q, -b); g.put(p2[0], y + v, p2[1], W.b if edge or v == 0 else W.b)
        if v >= h and ww > 0:
            for q, s in ((-ww, a_), (ww, b_)): p = at(q, 1); g.put(p[0], y + v, p[1], T.st(s))
    p = at(0); self.needle(p[0], p[1], y + h + w + 1, 4, trim)
    if needles:
        for q in (-w - 1, w + 1):
            p = at(q); [g.set(p[0], y + v, p[1], T.b) for v in range(0, 3)]; self.needle(p[0], p[1], y + 3, h - 1, trim)


def cloister(self, x0, z0, x1, z1, y, f, h=5, bay=4, role='trim', roof='roof', wide=3, deck=False, post=None, beam=None):
    """A walk along a wall, open to the court on f: columns with arches between them, a roof that leans on the wall (or a deck with a rail). (x0, z0)-(x1, z1): the row of its columns; the wall is `wide` behind them."""
    g, T, R = self.g, Mat(role), Mat(roof); dx, dz = DIRS[f]; inn = OPP[f]; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); m = max(1, round(n / bay)); P = [round(i * n / m) for i in range(m + 1)]
    for k in range(n + 1):
        x, z = x0 + ux * k, z0 + uz * k; col = k in P
        if not g.empty(x, y + 1, z) or not g.empty(x, y + h + 1, z): continue
        if col:
            g.put(x, y + 1, z, T.b); [g.put(x, y + v, z, post or T.wl) for v in range(2, h - 1)]; g.put(x, y + h - 1, z, post or T.b)
        elif any(k + d in P for d in (-1, 1)):
            s = 1 if k + 1 in P else -1; fx = self._dir(ux * s, uz * s); g.put(x, y + h - 1, z, T.up(fx))
        g.put(x, y + h, z, Mat(beam).b if beam else T.b); g.put(x + dx, y + h, z + dz, (R if beam else T).up(inn))
        for o in range(1, wide + 1):
            a, b = x - dx * o, z - dz * o
            if deck: g.put(a, y + h, b, '#pave')
            else: g.put(a, y + h + (o + 1) // 2, b, R.sb('top') if o % 2 == 0 else R.st(inn) if False else R.sb('bottom') if o % 2 else R.b)
        if deck: g.put(x, y + h + 1, z, T.wl if not col else T.b); g.put(x, y + h + 2, z, T.sb()) if col else None
        else: g.put(x, y + h + 1, z, R.sb()); g.put(x + dx, y + h + 1, z + dz, R.sb()) if False else None
        if col and k // max(1, bay) % 2 == 0 and g.empty(x - dx, y + h - 1, z - dz): g.put(x - dx * 2, y + h - 1, z - dz * 2, lantern(self.P['lamp'], True)) if not g.empty(x - dx * 2, y + h, z - dz * 2) else None


def bridge(self, x0, z0, x1, z1, y, h=5, w=1, role='wall', roof='roof', trim='trim', sag=4):
    """A way from tower to tower in the air: closed, windows to both sides, a ridge over it, an arch under it that springs from the two."""
    g, W, T, R = self.g, Mat(role), Mat(trim), Mat(roof); n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); vx, vz = abs(uz), abs(ux); lo, hi = ('east', 'west') if vx else ('south', 'north')
    for k in range(n + 1):
        x, z = x0 + ux * k, z0 + uz * k; t = abs(k - n / 2) / max(1, n / 2); dn = int(round(sag * t ** 2))
        for q in range(-w - 1, w + 2):
            a, b = x + vx * q, z + vz * q; side = abs(q) == w + 1
            for v in range(-1 - dn, h + 1):
                s = T.b if v in (-1 - dn, h) else W.b if v < 0 else '#floor' if v == 0 and not side else (('#glass' if k % 3 == 1 and 1 < v < h - 1 else T.b if k % 3 == 2 and False else W.b) if side else AIR)
                if s != AIR: g.put(a, y + v, b, s)
                elif g.empty(a, y + v, b): g.set(a, y + v, b, AIR)
        for i in range(0, w + 3):
            for q in ((-w - 2 + i), (w + 2 - i)): a, b = x + vx * q, z + vz * q; g.put(a, y + h + 1 + i - (i == 0), b, R.b if i == w + 2 else R.st(lo if q < 0 else hi))
            for q in range(-w - 1 + i, w + 2 - i): g.put(x + vx * q, y + h + i, z + vz * q, R.b)
        if k % 4 == 2: g.put(x, y + h + w + 4, z, T.wl)


def stepped(self, x, z, f, y0, y1, role='wall', trim='trim', n=3, wide=0, point=True):
    """A buttress against a wall: it steps back twice as it goes up, each step under a slope of stone; a needle on its head."""
    g, W, T = self.g, Mat(role), Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); inn = OPP[f]
    for o in range(1, n + 1):
        t = y0 + int((y1 - y0) * (1 - (o - 1) / (n + .6)))
        for q in range(-wide, wide + 1):
            a, b = x + sx * q + dx * o, z + sz * q + dz * o
            for v in range(y0, t): g.put(a, v, b, T.b if (v - y0) % 6 == 5 else W.b)
            g.put(a, t, b, T.st(inn))
    if point: self.needle(x + dx, z + dz, y1 + 1, 5, trim)


def urns(self, pts, y, plant='flowering_azalea_leaves'):
    g, T = self.g, Mat('trim')
    for x, z in pts: g.put(x, y, z, T.b); g.put(x, y + 1, z, T.wl); g.put(x, y + 2, z, T.b if plant is None else S(plant, distance='1', persistent='true', waterlogged='false'))


def parterre(self, x0, z0, x1, z1, y, hedge='azalea_leaves', flowers=('red_tulip', 'white_tulip', 'pink_tulip', 'allium'), paths='#pave', border=True):
    """A garden as at Versailles: beds in a pattern that is the same to all four sides, clipped hedges about them, gravel between, a cone at each corner."""
    g = self.g; L = S(hedge, distance='1', persistent='true', waterlogged='false'); mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            a, b = abs(x - mx) / hx, abs(z - mz) / hz; ax, bz = abs(x - mx), abs(z - mz); e = min(hx - ax, hz - bz); r = math.hypot(ax, bz); R_ = min(hx, hz)
            g.set(x, y, z, paths); [g.set(x, y + v, z, AIR) for v in (1, 2)]
            if ax < 1.2 or bz < 1.2 or r < R_ * .34 or e < 1: continue
            d = abs(ax - bz * hx / hz); kind = 'hedge' if e < 2 or ax < 2.2 or bz < 2.2 or r < R_ * .34 + 1 or 1.2 < d < 2.3 else 'bed'
            g.set(x, y, z, 'grass_block[snowy=false]')
            if kind == 'hedge': g.set(x, y + 1, z, L)
            else: g.set(x, y + 1, z, flowers[int(ax + bz) % len(flowers)] if (int(ax) + int(bz)) % 2 == 0 else 'short_grass')
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = round(mx + sx * (hx - 1.5)), round(mz + sz * (hz - 1.5)); [g.set(x, y + v, z, L) for v in (1, 2, 3)]; [g.put(x + dx, y + 1, z + dz, L) for dx, dz in DIRS.values()] if border else None


for _f in (needle, crested, lanterned, oriel, stonegable, cloister, bridge, stepped, urns, parterre): setattr(Castle, _f.__name__, _f)


# ---------------------------------------------------------------------------------------------------- learnt from the builders' own lesson (the third video: "建築物情報理論"): smooth stone for the wall, stone with a grain for what bears, rough stone only for the edge; and each thing on a face is there for something
def grandwindow(self, x, y, z, f, w=1, h=8, head='round', glass='#glass', trim='trim', eye=False):
    """A tall light: a frame that stands out with foot and capital, a mullion and a transom, a head of its own (round, pointed, ogee), a small round light over it, a sill on brackets. (x, z) the wall's face, y its sill; the wall is two thick."""
    g, T = self.g, Mat(trim); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); inn = OPP[f]; a_, b_ = ('east', 'west') if sx else ('south', 'north'); at = lambda q, o=0: (x + sx * q + dx * o, z + sz * q + dz * o); sp = h - w - 1
    top = lambda q: sp + (int(round(math.sqrt(max(0, (w + .6) ** 2 - q * q)))) if head == 'round' else int(round((w + 1 - abs(q)) * (1.5 if head == 'ogee' else 1.2))))
    for q in range(-w - 1, w + 2):
        c = top(q) if abs(q) <= w else sp
        for v in range(0, c + 1):
            if abs(q) <= w:
                p, b = at(q), at(q, -1); mull = q == 0 and w >= 1 and v < sp; g.set(p[0], y + v, p[1], T.wl if mull else T.sb('top') if v == sp - 1 and w else AIR); g.set(b[0], y + v, b[1], glass)
            else:
                p, o = at(q), at(q, 1); g.set(p[0], y + v, p[1], T.b); g.put(o[0], y + v, o[1], T.b if v in (0, sp) else T.wl)
        p, o = at(q), at(q, 1); v = (c if abs(q) <= w else sp) + 1
        g.set(p[0], y + v, p[1], T.b); g.put(o[0], y + v, o[1], T.st(a_ if q < 0 else b_) if q else T.b)
        if abs(q) <= w: g.put(o[0], y + v - 1, o[1], T.up(inn)) if False else None
    for q in range(-w - 2, w + 3): o = at(q, 1); g.put(o[0], y - 1, o[1], T.sb('top') if abs(q) == w + 2 else T.up(inn))
    t = y + top(0) + 2
    if head == 'ogee': o = at(0, 1); g.put(o[0], t, o[1], T.wl); g.put(o[0], t + 1, o[1], T.sb())
    if eye:
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): p, q = at(a), at(a, -1); g.set(p[0], t + 3 + b, p[1], AIR); g.set(q[0], t + 3 + b, q[1], glass)
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (-2, 0), (0, 2), (0, -2)): p = at(a); g.set(p[0], t + 3 + b, p[1], T.b)


def panels(self, x, y0, y1, z, f, step=5, accent='blue_glazed_terracotta', role='wall', trim='trim'):
    """A corner's pilaster, three broad: framed squares one over another, in each a glazed tile (as on the Church of the Saviour)."""
    g, T, W = self.g, Mat(trim), Mat(role); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); at = lambda q, o=1: (x + sx * q + dx * o, z + sz * q + dz * o)
    for v in range(y0, y1 + 1):
        k = (v - y0) % step
        for q in (-1, 0, 1): p = at(q); g.put(p[0], v, p[1], T.b if k == 0 or q else accent if k == step // 2 + (step % 2 == 0) * 0 and step >= 4 else W.b)
        if k == 0: [g.put(*(lambda p: (p[0], v, p[1]))(at(q, 2)), T.up(OPP[f])) for q in (-1, 0, 1)]
    for q in (-1, 0, 1): p = at(q); g.put(p[0], y1 + 1, p[1], T.st(OPP[f]))


def eavesband(self, x0, z0, x1, z1, y, sides='nsew', roof='roof', trim='trim'):
    """A narrow roof along a floor's line, on a moulding: what keeps the rain off the storey below."""
    g, R, T = self.g, Mat(roof), Mat(trim)
    for f, n, at in self.sides(x0, z0, x1, z1, sides):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y - 1, z, T.up(OPP[f])); g.set(x, y, z, R.st(OPP[f])) if g.empty(x, y, z) else None


def tentgables(self, cx, cz, r, y, rows=2, role='white', trim='trim', roof='roof'):
    """The foot of a tent roof set round with gables like flames, row over row, each row a block in."""
    g, T, W = self.g, Mat(trim), Mat(role if role in self.roles else 'wall')
    for row in range(rows):
        q = r + 1 - row
        for f, (dx, dz) in DIRS.items():
            sx, sz = abs(dz), abs(dx)
            for c in ((-(q // 2 + 1), q // 2 + 1) if (row + (r > 4)) % 2 else (0,)) if q > 2 else (0,):
                for u, hh in ((-1, 2), (0, 4), (1, 2)):
                    a, b = cx + dx * q + sx * (c + u), cz + dz * q + sz * (c + u)
                    for v in range(0, hh): g.set(a, y + row * 3 + v, b, T.b if u or v == hh - 1 or v == 0 else W.b)
                    if u == 0: g.put(a, y + row * 3 + hh, b, T.wl)


def pailou(self, cx, z, y, bays=((0, 3, 9), (-8, 3, 7), (8, 3, 7)), post='stripped_mangrove_log[axis=y]', beam='beam', roof='roof', ridge='ridge'):
    """A gate of honour: posts on drums of stone, painted beams, over each bay a roof of its own, the middle one higher."""
    g, B_, T = self.g, Mat(beam), Mat('trim')
    for c, w, h in bays:
        for s in (-1, 1):
            x = cx + c + s * (w + 1)
            for v in range(1, h + 2): g.set(x, y + v, z, T.b if v == 1 else post)
            for dz in (-1, 1): g.put(x, y + 1, z + dz, T.b); g.put(x, y + 2, z + dz, T.wl)
        for q in range(-w - 1, w + 2):
            for v in (h - 1, h, h + 1): g.set(cx + c + q, y + v, z, B_.b if v != h else ('blue_glazed_terracotta' if q % 2 else 'gold_block' if q == 0 else 'red_concrete')) if abs(q) <= w else None
            for dz in (-1, 1): g.put(cx + c + q, y + h + 1, z + dz, B_.up('north' if dz > 0 else 'south')) if q % 2 == 0 else None
        self.sweep(cx + c - w - 1, z - 1, cx + c + w + 1, z + 1, y + h + 1, 1, rise=.8, curl=.9, reach=3, ridge=ridge, role=roof, under=None)


for _f in (grandwindow, panels, eavesband, tentgables, pailou): setattr(Castle, _f.__name__, _f)
