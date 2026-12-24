"""castlekit.py (r113, "デザインとかは組み直し"): what the ten countries' castles are put together from. No two of them share a wall; they share these hands."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import growthgen as G  # noqa: E402
from growthgen import Plan, K, cells, stair, lantern, AIR, OPP, DIRS, S  # noqa: E402

TAU = 2 * math.pi
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
SL = lambda b, t='bottom': '%s[type=%s,waterlogged=false]' % (b, t)
TD = lambda b, f, o=True, h='bottom': '%s[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]' % (b, f, h, str(o).lower())
FIRE = 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'
BARREL = ('barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})


class Stone:
    """Walls as weather makes them: rough and dark at the foot, the good stone above, a few that have been replaced."""
    def __init__(self, g, low, main, odd=(), foot=4, wear=.12):
        self.g, self.low, self.main, self.odd, self.foot, self.wear = g, low, main, odd, foot, wear

    def __call__(self, y=99, y0=0):
        r = self.g.rng
        if r.random() < (1.15 - (y - y0) / max(1, self.foot)):
            return r.choice(self.low)
        if self.odd and r.random() < self.wear:
            return r.choice(self.odd)
        return r.choice(self.main)


class Hand:
    def __init__(self, p, wall, trim, trimst, trimslab, roof, roofst, roofslab, glass, wood, cren=None, rail=None):
        self.p, self.g, self.wall, self.trim, self.ts, self.tb = p, p.g, wall, trim, trimst, trimslab
        self.roof, self.rs, self.rb, self.glass, self.wood = roof, roofst, roofslab, glass, wood
        self.cren, self.rail = cren or trim, rail or p.P['stonewall']; self.lamp = p.P['lamp']

    # ------------------------------------------------------------------------------------------- floors
    def pave(self, x0, z0, x1, z1, mats, y=0, edge=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.g.set(x, y, z, edge if edge and (x in (x0, x1) or z in (z0, z1)) else mats if isinstance(mats, str) else self.g.rng.choice(mats))

    def floor(self, x0, z0, x1, z1, y, mat, border=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.g.set(x, y, z, border if border and (x in (x0, x1) or z in (z0, z1)) else mat)

    # ------------------------------------------------------------------------------------------- walls
    def box(self, x0, z0, x1, z1, y0, y1, bay=4, win=0, sill=2, floor=None, quoin=True, pier=False, belt=True, skip='', lancet=True, foot=True, glass=None):
        """A house of stone: quoins, a belt, windows in their bays with a sill and a hood, piers between them if it is tall."""
        g = self.g
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ex, ez = x in (x0, x1), z in (z0, z1)
                for y in range(y0, y1 + 1):
                    if not (ex or ez):
                        g.set(x, y, z, (floor or self.wood['plank']) if y == y0 else AIR); continue
                    k = (x - x0) if ez else (z - z0); n = (x1 - x0) if ez else (z1 - z0); m = (k - n // 2) % bay; cor = ex and ez
                    s = self.wall(y, y0)
                    if y == y0 or belt and y == y1 or quoin and cor and (y - y0) % 3 != 2:
                        s = self.trim
                    elif win and not cor and m == 0 and 1 < k < n - 1 and y0 + sill <= y < y0 + sill + win:
                        s = glass or self.glass
                    g.set(x, y, z, s)
        for side in 'nsew':
            if side in skip:
                continue
            f = {'n': 'north', 's': 'south', 'w': 'west', 'e': 'east'}[side]; dx, dz = DIRS[f]
            n = (x1 - x0) if side in 'ns' else (z1 - z0)
            for k in range(0, n + 1):
                x, z = (x0 + k, z0 if side == 'n' else z1) if side in 'ns' else (x0 if side == 'w' else x1, z0 + k); m = (k - n // 2) % bay
                if foot and g.empty(x + dx, y0, z + dz) and y0 <= 1:
                    g.set(x + dx, y0, z + dz, self.trim if g.get(x + dx, y0, z + dz) is None else self.trim)
                    if g.empty(x + dx, y0 + 1, z + dz):
                        g.set(x + dx, y0 + 1, z + dz, stair(self.ts, OPP[f]))
                if win and m == 0 and 1 < k < n - 1:
                    if g.empty(x + dx, y0 + sill - 1, z + dz):
                        g.set(x + dx, y0 + sill - 1, z + dz, stair(self.ts, OPP[f], 'top'))
                    if lancet and g.empty(x + dx, y0 + sill + win, z + dz):
                        g.set(x + dx, y0 + sill + win, z + dz, SL(self.tb))
                if pier and m == bay // 2 and 0 < k < n:
                    for y in range(y0, y1 - 1):
                        if g.empty(x + dx, y, z + dz) or y < y0 + 2:
                            g.set(x + dx, y, z + dz, self.trim if y in (y0, y1 - 2) or (y - y0) % 5 == 4 else self.wall(y, y0))
                    g.set(x + dx, y1 - 1, z + dz, stair(self.ts, OPP[f]))

    def curtain(self, a, b, y0, top, inside, loops=4, walk=True):
        """A wall one can walk on: a course of corbels, merlons with a cap, loops to shoot from; inside is where its yard lies."""
        g = self.g; (x0, z0), (x1, z1) = a, b; n = max(abs(x1 - x0), abs(z1 - z0)); ix, iz = DIRS[inside]; ox, oz = -ix, -iz
        for k in range(n + 1):
            x, z = round(x0 + (x1 - x0) * k / max(1, n)), round(z0 + (z1 - z0) * k / max(1, n))
            for y in range(y0, top + 1):
                g.set(x, y, z, self.trim if y in (y0, top) else self.wall(y, y0))
            if loops and k % loops == loops // 2:
                for y in (top - 3, top - 2):
                    g.set(x, y, z, 'iron_bars')
            if walk:
                g.set(x + ix, top, z + iz, self.trim if k % 3 else self.wall(9)); g.set(x + ix * 2, top, z + iz * 2, SL(self.tb, 'top'))
                g.set(x + ix, top - 1, z + iz, stair(self.ts, OPP[inside], 'top')) if g.empty(x + ix, top - 1, z + iz) else None
            if g.empty(x + ox, top, z + oz):
                g.set(x + ox, top, z + oz, stair(self.ts, inside, 'top'))
            g.set(x, top + 1, z, self.cren if k % 3 else SL(self.tb)); g.set(x, top + 2, z, SL(self.tb)) if k % 3 else None

    # ------------------------------------------------------------------------------------------- towers
    def round(self, cx, cz, r, y0, top, floors=(), crown=True, belt=8, slit=3, ladder='south', door=None, foot=True, n=4, a0=0, glass=None):
        """A round tower: battered foot, belts, lancets that climb round it, a corbelled crown with merlons. Floors with a ladder up through them all."""
        g = self.g; lit = glass or self.glass
        for y in range(y0, top + 1):
            out = 1 if foot and y < y0 + 2 else 0
            for x, z, d, a in cells(r + out, cx, cz):
                if d <= r - 1.05:
                    g.set(x, y, z, self.wood['plank'] if y in floors or y == y0 else AIR); continue
                if out and d > r + .3 and y == y0 + 1:
                    g.set(x, y, z, stair(self.ts, OPP[K.outward(x - cx, z - cz)])); continue
                s = self.trim if y in (y0, top) or (y - y0) % belt == belt - 1 else self.wall(y, y0)
                k = (y - y0) // belt; h = (y - y0) % belt
                if slit and d > r - 1.05 and 2 <= h < 2 + slit and y < top - 1:
                    q = (a - a0 - k * 360 / n / 2) % (360 / n)
                    if min(q, 360 / n - q) < 26 / max(1.6, r):
                        s = lit
                g.set(x, y, z, s)
        if crown:
            for x, z, d, a in cells(r + 1.2, cx, cz):
                if d > r + .3:
                    f = K.outward(x - cx, z - cz)
                    g.set(x, top - 1, z, stair(self.ts, OPP[f], 'top')); g.set(x, top, z, self.trim)
                    m = int(a / (360 / max(8, int(r * 3.4) // 2 * 2)) + .5) % 2
                    g.set(x, top + 1, z, self.cren if m else SL(self.tb)); g.set(x, top + 2, z, SL(self.tb)) if m else None
                elif d <= r + .3:
                    g.set(x, top, z, self.wood['plank'] if d < r - 1 else self.trim)
        if ladder:
            dx, dz = DIRS[ladder]; lx, lz = cx - dx * int(r - 1.1), cz - dz * int(r - 1.1)
            for y in range(y0 + 1, top + 1):
                g.set(lx, y, lz, S('ladder', facing=ladder, waterlogged='false'))
        if door:
            self.arch(cx + DIRS[door][0] * round(r), y0, cz + DIRS[door][1] * round(r), door, 0, 2, deep=int(r) if r < 3 else 2)
        for y in list(floors) + [top]:
            if y > y0 + 4:
                g.set(cx, y - 1, cz, lantern(self.lamp, True))

    def arch(self, x, y, z, f, half=1, high=3, deep=2, trim=None, door=None):
        """A way through a wall that looks to f, round-headed, its stones showing."""
        g = self.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); t = trim or self.trim
        for k in range(-deep + 1, 2):
            for q in range(-half - 1, half + 2):
                a, b = x + sx * q + dx * (k - 0), z + sz * q + dz * (k - 0)
                for h in range(1, high + 2):
                    inside = abs(q) <= half and (h <= high if abs(q) < half or half == 0 else h < high)
                    if inside:
                        g.set(a, y + h, b, AIR)
                    elif k == 0 and not g.empty(a, y + h, b):
                        g.set(a, y + h, b, t)
                if abs(q) <= half and half and k == 0 and abs(q) == half:
                    w = {(1, 0): ('west', 'east'), (0, 1): ('north', 'south')}[(sx, sz)]
                    g.set(a, y + high, b, stair(self.ts, w[1] if q > 0 else w[0], 'top'))

    def cone(self, cx, cz, r, y, h, tip=None, p=1.12, flare=.5, mat=None):
        m, st = mat or (self.roof, self.rs); K.cone(self.g, cx, cz, y, r, h, m, st, p, None, flare)
        for i, s in enumerate(tip or (self.wood['fence'], 'lightning_rod[facing=up,powered=false,waterlogged=false]')):
            self.g.set(cx, y + h + 1 + i, cz, s)
        for x, z, d, a in cells(r - 1, cx, cz):                        # hollow, so that it is an attic
            for i in range(0, h - 3):
                if d < (r + flare * max(0, 1 - i / 3)) * (1 - i / (h + .6)) ** p - 1.6:
                    self.g.set(x, y + i, z, AIR)

    def flag(self, x, y, z, wool, n=3, h=2, way=1):
        for k in range(1, n + 1):
            for i in range(h):
                if not (k == n and i == 0 and n > 3):
                    self.g.set(x + k * way, y - i, z, wool)

    # ------------------------------------------------------------------------------------------- roofs
    def gable(self, x0, z0, x1, z1, y, axis, fill, steep=1, over=1, crest=True, mat=None, wood=None, window=True, back=False):
        """A roof with two sides: one up for one in, or two (steep=2). Bargeboards, a ridge, the gable's own wall with a window in it."""
        g = self.g; roof, rs, rb = mat or (self.roof, self.rs, self.rb)
        u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); m = (v0 + v1) / 2
        at = (lambda u, yy, v: (u, yy, v)) if axis == 'x' else (lambda u, yy, v: (v, yy, u))
        F = {('x', 1): 'south', ('x', -1): 'north', ('z', 1): 'east', ('z', -1): 'west'}; top = y
        for v in range(v0 - over, v1 + over + 1):
            d = min(v - v0, v1 - v) + over; f = F[(axis, 1 if v < m else -1)]; yy = y + d * steep - (over * steep if over else 0) + (0 if steep == 1 else 0)
            for u in range(u0 - over, u1 + over + 1):
                if v == m:
                    g.set(*at(u, yy, v), roof); g.set(*at(u, yy + 1, v), SL(rb)); top = max(top, yy + 1)
                else:
                    if steep == 2:
                        g.set(*at(u, yy, v), roof if d else SL(rb, 'top')); g.set(*at(u, yy + 1, v), stair(rs, f))
                    else:
                        g.set(*at(u, yy, v), stair(rs, f))
                    if d and yy - 1 >= y and u0 <= u <= u1:
                        g.set(*at(u, yy - 1, v), roof)
                    top = max(top, yy + steep - 1)
                if v0 < v < v1:
                    for q in range(y, yy - (1 if v != m else 0)):
                        if u in (u0, u1):
                            g.set(*at(u, q, v), fill(q) if callable(fill) else fill)
                        elif u0 < u < u1:
                            g.set(*at(u, q, v), AIR)
        if window and (v1 - v0) >= 6:
            mi = int(m)
            for u in (u0, u1):
                for q in range(y + 1, y + 3):
                    g.set(*at(u, q, mi), self.glass)
        if crest:
            for u in (u0 - over, u1 + over):
                g.set(*at(u, top + 1, int(m)), self.wood['fence'])
        return top

    def hip(self, x0, z0, x1, z1, y, steep=1, out=1, flat=False, mat=None, curl=False, cap=None):
        """A roof with four sides."""
        g = self.g; roof, rs, rb = mat or (self.roof, self.rs, self.rb); a, b, c, d = x0 - out, x1 + out, z0 - out, z1 + out; i = 0; yy = y
        while a + i <= b - i and c + i <= d - i:
            l, r, t, bt = a + i, b - i, c + i, d - i
            for x in range(l, r + 1):
                for z in range(t, bt + 1):
                    edge = x in (l, r) or z in (t, bt)
                    if not edge:
                        if l + 1 < x < r - 1 or t + 1 < z < bt - 1:
                            pass
                        if yy > y or out == 0 or (x0 < x < x1 and z0 < z < z1):
                            g.set(x, yy, z, AIR) if (yy > y) else None
                        continue
                    if l == r or t == bt:
                        g.set(x, yy, z, roof); continue
                    f = 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'
                    if x in (l, r) and z in (t, bt):
                        g.set(x, yy, z, roof if not (curl and i == 0) else SL(rb, 'top')); continue
                    for q in range(steep - 1):
                        g.set(x, yy + q, z, roof)
                    g.set(x, yy + steep - 1, z, stair(rs, f))
            i += 1; yy += steep
        if curl:
            for x in (a, b):
                for z in (c, d):
                    g.set(x, y + 1, z, SL(rb))
        for s in (cap or ()):
            pass
        return yy

    # ------------------------------------------------------------------------------------------- inside
    def carpet(self, x0, z0, x1, z1, y, a, b=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.g.empty(x, y, z):
                    self.g.set(x, y, z, '%s_carpet' % (b if b and (x in (x0, x1) or z in (z0, z1)) else a))

    def chandelier(self, x, y, z, drop=2, arm=1):
        g = self.g
        for i in range(drop):
            g.set(x, y - i, z, 'chain[axis=y,waterlogged=false]')
        g.set(x, y - drop, z, self.wood['fence'])
        for dx, dz in DIRS.values():
            for k in range(1, arm + 1):
                g.set(x + dx * k, y - drop, z + dz * k, self.wood['fence'])
            g.set(x + dx * arm, y - drop - 1, z + dz * arm, lantern(self.lamp, True))

    def table(self, x0, z0, x1, z1, y):
        g = self.g
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                g.set(x, y, z, SL(self.wood['slab'], 'top'))
                if (x + z) % 3 == 0:
                    g.set(x, y + 1, z, 'candle[candles=%d,lit=true,waterlogged=false]' % (1 + (x * 7 + z) % 3))
        for x in range(x0, x1 + 1) if x1 - x0 >= z1 - z0 else ():
            for z, f in ((z0 - 1, 'north'), (z1 + 1, 'south')):
                g.set(x, y, z, stair(self.wood['st'], f)) if g.empty(x, y, z) else None
        for z in range(z0, z1 + 1) if z1 - z0 > x1 - x0 else ():
            for x, f in ((x0 - 1, 'west'), (x1 + 1, 'east')):
                g.set(x, y, z, stair(self.wood['st'], f)) if g.empty(x, y, z) else None

    def throne(self, x, y, z, f='south', seat=None, gold='gold_block', cloth='red_wool', step=None):
        """A dais of two steps against a wall, a high seat, cloth behind it, a light on either hand."""
        g = self.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); st = step or self.ts
        for q in range(-3, 4):
            for k in range(0, 3):
                a, b = x + sx * q + dx * k, z + sz * q + dz * k
                if abs(q) == 3 or k == 2:
                    g.set(a, y, b, stair(st, OPP[f] if k == 2 and abs(q) < 3 else (('west' if q > 0 else 'east') if sx else ('north' if q > 0 else 'south')) if k < 2 else OPP[f]))
                else:
                    g.set(a, y, b, self.trim)
        a, b = x + dx, z + dz
        g.set(a, y + 1, b, stair(seat or self.wood['st'], OPP[f])); g.set(a + sx, y + 1, b + sz, TD(self.wood['trap'], CW[f] if sx else f)); g.set(a - sx, y + 1, b - sz, TD(self.wood['trap'], OPP[CW[f]] if sx else f))
        for h in range(y + 1, y + 6):
            for q in (-1, 0, 1):
                g.set(x + sx * q, h, z + sz * q, gold if h == y + 5 or h == y + 4 and q else cloth)
        for q in (-2, 2):
            g.set(x + sx * q, y + 1, z + sz * q, self.rail); g.set(x + sx * q, y + 2, z + sz * q, lantern(self.lamp))

    def dorm(self, x, y, z, n, f='north', gap=2):
        for i in range(n):
            self.p.bed(x + i * gap, y, z, f)

    def shelves(self, x0, z0, x1, z1, y, h=3):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for q in range(h):
                    self.g.set(x, y + q, z, 'bookshelf' if (x + z + q) % 7 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]')

    def gunstand(self, x, z, y0, tall, r=1, mat=None, edge=None):
        """A place for a gun and the one who serves it: a block of masonry with a lip, a step up behind it; it stands where it sees over what is before it."""
        g = self.g
        for a in range(x - r, x + r + 1):
            for b in range(z - r, z + r + 1):
                if y0 <= 1:
                    g.set(a, 0, b, self.trim)
                for y in range(y0, y0 + tall):
                    ed_ = abs(a - x) == r or abs(b - z) == r; g.set(a, y, b, (edge or self.trim) if y in (y0, y0 + tall - 1) or not ed_ else mat or self.wall(9))
                for y in range(y0 + tall, min(63, y0 + tall + 6)):
                    if not g.empty(a, y, b):
                        g.set(a, y, b, AIR)
        out = {(x + d * k, z + t): f for t in range(-r, r + 1) for k, f, d in ((-(r + 1), 'east', 1), (r + 1, 'west', 1))}
        out.update({(x + t, z + k): f for t in range(-r, r + 1) for k, f in ((-(r + 1), 'south'), (r + 1, 'north'))})
        for (a, b), f in out.items():                                  # a sloping foot where it stands on the ground, a moulding under the lip where it is tall
            if y0 <= 1 and g.empty(a, 1, b) and not g.empty(a, 0, b):
                g.set(a, 1, b, stair(self.ts, f))
            if tall >= 4 and g.empty(a, y0 + tall - 1, b):
                g.set(a, y0 + tall - 1, b, stair(self.ts, f, 'top'))
        self.p.guns = getattr(self.p, 'guns', []) + [(x, y0 + tall, z)]

    def armoury(self, x, y, z, f='east'):
        g = self.g
        for i, s in enumerate(('smithing_table', 'anvil[facing=%s]' % ('north' if f in ('east', 'west') else 'east'), 'grindstone[face=floor,facing=%s]' % f, 'crafting_table')):
            sx, sz = (0, 1) if f in ('east', 'west') else (1, 0); g.set(x + sx * i, y, z + sz * i, s)

    def stair_up(self, x, y, z, n, f, wide=2, st=None, under=True, head=4):
        """A flight of n steps going up towards f."""
        g = self.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
        for i in range(n):
            for q in range(wide):
                a, b = x + dx * i + sx * q, z + dz * i + sz * q
                g.set(a, y + i, b, stair(st or self.ts, f))
                for h in range(1, head):
                    g.set(a, y + i + h, b, AIR)
                if under:
                    for h in range(1, min(i, 40) + 1):
                        g.set(a, y + i - h, b, self.wall(9)) if g.empty(a, y + i - h, b) else None

    def onion(self, cx, cz, r, y, h, mat, rib=None, tip=('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), neck=.82, belly=1.14, n=8):
        """An onion: a neck, a belly wider than the drum, a long drawn tip."""
        g = self.g; w = lambda t: neck + (belly - neck) * math.sin(min(1, t / .32) * math.pi / 2) if t < .32 else belly * max(0, 1 - ((t - .32) / .68) ** 1.35) ** 1.15 + .04
        for i in range(h + 1):
            t = i / h; rr = r * w(t); up = r * w(min(1, (i + 1) / h))
            for x, z, d, a in cells(rr, cx, cz):
                if d > min(rr, up) - 1.2 or i == h:
                    k = (a * n / 360 + i * .0) % 1
                    g.set(x, y + i, z, rib if rib and min(k, 1 - k) < .1 * 3 / max(1.5, rr) * 1.6 else mat if isinstance(mat, str) else g.rng.choice(mat))
                else:
                    g.set(x, y + i, z, AIR)
        for i, s in enumerate(tip):
            g.set(cx, y + h + 1 + i, cz, s)

    def shard(self, x, y, z, r, h, mats, lean=(0, 0), sides=6, tip=.28, turn=0., core=None, hollow=False):
        """A crystal: many-sided, a little askew, its last quarter drawn to a point. mats: from the foot up."""
        g = self.g
        for i in range(h + 1):
            t = i / h; rr = r * (1 - .18 * t) if t < 1 - tip else r * (1 - .18 * (1 - tip)) * (1 - (t - 1 + tip) / tip) + .3
            ox, oz = x + lean[0] * t * h, z + lean[1] * t * h
            for a in range(int(ox - r - 1), int(ox + r + 2)):
                for b in range(int(oz - r - 1), int(oz + r + 2)):
                    dx, dz = a - ox, b - oz; an = math.atan2(dz, dx) + turn; k = math.pi / sides
                    d = math.hypot(dx, dz) * math.cos((an % (2 * k)) - k)
                    if d <= rr * math.cos(k) + .35:
                        if hollow and d < rr * math.cos(k) - .85 and t < 1 - tip * .6:
                            g.set(a, y + i, b, AIR); continue
                        # by its facets, not by chance: each side one ice, the light ones and the dark in turn, frost toward the tip
                        side = int((an % TAU) / (2 * k)) if r > 1.3 else 0; ragged = ((side * 37 + int(d * 3)) % 5 - 2) * .02
                        s = mats[max(0, min(len(mats) - 1, int((t + ragged) * len(mats))))]
                        g.set(a, y + i, b, s if isinstance(s, str) else s[side % len(s)])


WOOD = {w: dict(plank=w + '_planks', log=w + '_log', fence=w + '_fence', slab=w + '_slab', st=w + '_stairs', trap=w + '_trapdoor', door=w + '_door') for w in ('oak', 'spruce', 'dark_oak', 'jungle', 'acacia', 'mangrove', 'cherry', 'birch')}
