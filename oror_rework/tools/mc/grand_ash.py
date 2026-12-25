"""grand_ash.py (r114): the illagers' forge in the wastes, black stone bound in red. (The user: "いや龍とかはいらんから 建築技術を参考にして": gone are the claws, the tusks, the beast's mouth.) After Castel del Monte, Frederick II's castle: an octagon with an octagonal tower at each
corner; its gate a pointed arch within pilasters under a pediment. Over the towers crown steeples, as on St Giles' in Edinburgh: ribs that fly from pinnacles and meet under one point; here a fire burns within. A stepped foot with fire in its channels, furnaces with their stacks."""
from granddark import *  # noqa: F401,F403
import grandparts  # noqa: F401

C = 50


def ash(P):
    k = Castle('keep', P, 91, work='lintel bracket frieze blind', frieze=('red_glazed_terracotta gilded_blackstone', dict(lay='two')),
               wall=('polished_blackstone_bricks', dict()),
               base=('polished_blackstone polished_blackstone_bricks', dict()), rock=('smooth_basalt basalt[axis=y] blackstone blackstone polished_blackstone', dict(wild=True, base=.35, cloud=1., foot=5, scale=4)),
               trim=('red_nether_bricks', dict()),
               roof=('nether_bricks red_nether_bricks', dict(course=4)), fire=('shroomlight magma_block magma_block', dict(wild=True, base=.45, cloud=1.2, foot=0, scale=1.7, eave=0)),
               floor=('polished_blackstone', dict(foot=0)), beam=('mangrove_planks', dict()), glass=('orange_stained_glass_pane', dict()),
               pave=('polished_deepslate polished_blackstone_bricks', dict(lay='tile')))
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); k.ball = 'shroomlight'; k.stains = ('red', 'orange', 'yellow', 'magenta'); k.hangs = (8, 'red_wool', 'orange_wool', 'gold_block')
    # ------------------------------------------------------------------------------------ the ring of fire (magma behind basalt lips), the bridge over it
    for x in range(6, 95):
        for z in range(6, 97):
            d = max(abs(x - C) / 44, abs(z - 51) / 45, (abs(x - C) + abs(z - 51)) / 72)
            if d > 1: continue
            if d > .9: g.set(x, 0, z, '#rock' if d > .975 or d < .92 else '#fire'); g.set(x, 1, z, '#rock') if d > .985 and (x * 3 + z) % 5 < 3 else None
            else: g.set(x, 0, z, '#pave')
            k.floors[(x, z)] = 0
    for z in range(84, 99):
        for q in range(-4, 5): g.set(C + q, 0, z, '#pave' if abs(q) < 4 else T.b); k.floors[(C + q, z)] = 0; [g.set(C + q, y, z, AIR) for y in (1, 2)]; (g.set(C + q, 1, z, T.b if z % 3 == 0 else T.wl), g.set(C + q, 2, z, T.wl) if z % 3 == 0 else None) if abs(q) == 4 else None
    # ------------------------------------------------------------------------------------ the gate
    H = 13
    for x in range(12, 89):                                             # the wall, leaning in, on its top needles
        for z in range(76, 86):
            q = z - 76
            if abs(x - C) > 38 - max(0, z - 80): continue
            for y in range(1, H + 1):
                a, b = (y // 6), 9 - (y // 3)
                if a <= q <= b: g.set(x, y, z, '#pave' if y == H and a < q < b else T.b if y == H else BS.b if y < 4 else W.b)
        if abs(x - C) <= 36 and x % 6 == 2 and abs(x - C) > 8: k.needle(x, 86 - H // 4, H - 1, 6); [g.set(x, y, 86 - (y // 4), T.b) for y in range(1, H - 1)]
        elif x % 6 == 5 and abs(x - C) > 8: [g.set(x, y, 85 - y // 3 - 0, '#fire' if 4 < y < 9 else None) for y in range(4, 10)]
    portal(k, C, 84, H)
    # ------------------------------------------------------------------------------------ the mountain in three steps, fire down its middle channels
    lv = ((30, 20, 72, 0, 7), (24, 18, 62, 7, 14), (17, 18, 52, 14, 21))
    for i, (hw, z0, z1, y0, y1) in enumerate(lv): zig(k, C - hw, z0 - (2 - i) * 2, C + hw, z1, y0, y1)
    for (hw, z0, z1, y0, y1) in lv:
        k.flight(C, y0, z1 + y1 - y0, y1 - y0, 'north', 3, role='trim', under='wall'); [g.set(C + q, y1 + h, z, AIR) for q in range(-3, 4) for z in (z1, z1 + 1, z1 - 1) for h in (1, 2, 3, 4)]
        for s in (-1, 1):                                               # the runnels on both sides of the steps
            for i in range(y1 - y0 + 1):
                for q in (7, 8): z = z1 + 1 + (y1 - y0 - i) // 3; g.set(C + s * q, y0 + i, z + 0, '#fire'); g.set(C + s * q, y0 + i, z1 + 0, '#fire') if i == y1 - y0 else None
                for q in (6, 9): z = z1 + 1 + (y1 - y0 - i) // 3; g.set(C + s * q, y0 + i, z, T.b); g.set(C + s * q, y0 + i, z + 1, T.b)
            for z in range(z1 - 6, z1 + 1): [g.set(C + s * q, y1, z, '#fire' if q in (7, 8) else T.b) for q in (6, 7, 8, 9)]
    # ------------------------------------------------------------------------------------ the four pylons, their horns, their chains
    for x, z, h, y in ((20, 72, 34, 0), (80, 72, 34, 0), (18, 26, 40, 0), (82, 26, 40, 0)): pylon(k, x, z, y, h)
    # ------------------------------------------------------------------------------------ furnaces with stacks
    for x, z in ((24, 50), (76, 50), (30, 82 - 14), (70, 68)):
        y = 0 if z != 68 else 0
        forge(k, x, z, y) if z == 50 else None
    # ------------------------------------------------------------------------------------ the tower
    tower(k, C, 34, 21, P)
    k.gate = dict(z=82, half=2, y=(1, 7), under=(86, 93), x=C); k.start = (C, 1, 98)
    k.gunstand(28, H, 80, 1); k.gunstand(72, H, 80, 1)
    return k


def portal(k, cx, z, H):
    """The way in, as Frederick's: a pointed arch in three orders between fluted pilasters, a pediment over it, an eight-sided tower to either hand."""
    g = k.g; W, T = Mat('wall'), Mat('trim')
    for x in range(cx - 9, cx + 10):
        for zz in range(z - 8, z + 3):
            for y in range(1, 20): g.set(x, y, zz, W.b if y != 19 else T.b)
    for s in (-1, 1): k.tower(cx + s * 12, z - 1, 5, 0, 24, shape='oct', belts=(9, 16), headh=5, foot=2, footh=6, win=7, n=4, a0=90, roof=None, crown=True, floors=(7, 13, 19), door='north'); crownspire(k, cx + s * 12, z - 1, 5, 26, 13, 8)
    for x in range(cx - 3, cx + 4):                                     # the passage
        for zz in range(z - 9, z + 9):
            for y in range(1, 9 - max(0, abs(x - cx) - 1)): g.set(x, y, zz, AIR)
        for zz in range(z - 9, z + 6): g.set(x, 0, zz, '#pave')
    k.arch(cx, 0, z + 3, 'south', 2, 7, 4, orders=2, pointed=True); k.arch(cx, 0, z - 8, 'north', 2, 7, 3, orders=1, pointed=True)
    for q in range(-2, 3): g.set(cx + q, 7, z - 2, 'iron_bars'); g.set(cx + q, 8, z - 2, 'iron_bars') if abs(q) < 2 else None
    for s in (-1, 1):                                                   # pilasters, a band over them
        for q in (5, 6):
            for y in range(1, 13): g.set(cx + s * q, y, z + 3, T.b if y in (1, 2, 12) or q == 5 else 'polished_basalt[axis=y]')
        for y in (4, 5): g.set(cx + s * 3, y, z - 3, AIR); g.set(cx + s * 4, y, z - 3, '#fire')
    for q in range(-7, 8): g.set(cx + q, 13, z + 3, T.b); g.set(cx + q, 13, z + 4, T.up('north')); g.set(cx + q, 14, z + 3, T.sb())
    for v in range(0, 6):                                               # the pediment, in it a round window with the fire behind
        w = 7 - v * 1.35
        for q in range(-int(w), int(w) + 1): e = abs(q) + 1.35 > w; g.set(cx + q, 14 + v, z + 3, T.b if e else W.b); g.set(cx + q, 14 + v, z + 4, T.st('east' if q < 0 else 'west') if e and q else T.b if e else None) if e else None
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): g.set(cx + a, 16 + b, z + 3, '#glass'); g.set(cx + a, 16 + b, z + 2, '#fire')
    k.crested(cx - 7, z - 8, cx + 7, z + 2, 20, 'ns', 4, 4); [g.set(x, 20, zz, '#pave') for x in range(cx - 6, cx + 7) for zz in range(z - 7, z + 2)]
    for s in (-1, 1): k.banner(cx + s * 8, 17, z + 2, 'south', 'red_wool', 7, 0)


def crownspire(k, cx, cz, r, y, h, n=8, fire=True):
    """A crown steeple: a pinnacle over each corner, from each a rib that flies inward and up; where they meet a lantern and a point."""
    g, T = k.g, Mat('trim')
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; ca, sa = math.cos(a), math.sin(a); last = None
        for t in [q / 40 for q in range(41)]:
            d = r * (1 - t) + .9 * t; v = h * math.sin(t * math.pi / 2) ** .85; c = (round(cx + ca * d), round(y + v), round(cz + sa * d))
            for q in range(last[1] if last else c[1], c[1] + 1): g.set(c[0], q, c[2], T.b)
            if last and last[0] != c[0] and last[2] != c[2]: g.set(c[0], last[1], last[2], T.b); g.set(c[0], last[1] - 1, last[2], T.up('west' if ca < 0 else 'east')) if g.empty(c[0], last[1] - 1, last[2]) else None
            last = c
        x, z = round(cx + ca * r), round(cz + sa * r); [g.set(x, y + v, z, T.b) for v in range(0, 3)]; k.needle(x, z, y + 3, max(4, h // 3))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): g.set(cx + dx, y + h, cz + dz, T.b); g.set(cx + dx, y + h + 1, cz + dz, T.b if dx == 0 or dz == 0 else T.wl)
    g.set(cx, y + h - 1, cz, 'shroomlight'); k.needle(cx, cz, y + h + 2, max(5, h // 2), 'trim', 'shroomlight')
    if fire and r <= 5: g.set(cx, y, cz, '#fire'); g.set(cx, y + 1, cz, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def zig(k, x0, z0, x1, z1, y0, y1):
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); h = y1 - y0
    for y in range(y0 + (1 if y0 else 0), y1 + 1):
        o = (y1 - y) // 3
        for x in range(x0 - o, x1 + o + 1):
            for z in range(z0 - o, z1 + o + 1):
                a, b = min(x - x0 + o, x1 + o - x), min(z - z0 + o, z1 + o - z)
                if a + b < 5: continue
                e = min(a, b) == 0 or a + b == 5; g.set(x, y, z, '#pave' if y == y1 and not e else T.b if y == y1 else BS.b if y < y0 + 3 else W.b)
                if y == y1: k.floors[(x, z)] = y1
    for f, n, at in k.sides(x0, z0, x1, z1):                            # fins, slots with a glow behind
        b = k.bays(n, 8)
        for i, q in enumerate(b):
            if q < 5 or q > n - 5 or (f == 'south' and abs(q - n / 2) < 10): continue
            for y in range(y0, y1 + 3): [g.set(*(lambda p: (p[0], y, p[1]))(at(q, o)), T.b) for o in range(0, 1 + (y1 - y) // 3 + (2 if y < y1 else 1))]
            x, z = at(q, 1); k.needle(x, z, y1 + 2, 5)
            if i + 1 < len(b) and b[i + 1] - q >= 6 and not (f == 'south' and abs(b[i + 1] - n / 2) < 10):
                m = (q + b[i + 1]) // 2
                for y in range(y0 + 2, y1 - 1):
                    o = (y1 - y) // 3
                    for w in (-1, 0, 1):
                        if abs(w) + (y == y1 - 2) < 2: x, z = at(m + w, o); g.set(x, y, z, AIR); x, z = at(m + w, o - 1); g.set(x, y, z, 'iron_bars' if w and False else '#fire' if (y + w) % 3 else T.b)
        for q in range(0, n + 1):
            x, z = at(q, 0)
            if g.get(x, y1, z) and q % 3 != 2 and not (f == 'south' and abs(q - n / 2) < 4): g.put(x, y1 + 1, z, T.b if q % 3 == 0 else T.wl)


def pylon(k, cx, cz, y, h):
    g = k.g; W, T = Mat('wall'), Mat('trim'); s = 1 if cx > C else -1
    k.tower(cx, cz, 5, y, y + h, shape='oct', belts=(9, 18, 27), headh=5, foot=2.4, footh=10, win=7, n=4, a0=0, roof=None, crown=False, floors=(9, 18, 27), glass='#glass')
    crownspire(k, cx, cz, 5, y + h + 1, 17, 8)
    k.arch(cx - s * 5, y, cz, 'west' if s > 0 else 'east', 0, 3, 4); k.chains((cx - s * 5, y + h - 2, cz), (C + s * 12, 50 + (h - 34) // 2, 34 + (5 if cz > 50 else -5)), 9)


def forge(k, cx, cz, y):
    """A smithy under a steep roof, its stacks smoking, the great furnace open to the court."""
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); s = 1 if cx > C else -1; x0, x1 = (cx - 6, cx + 4) if s < 0 else (cx - 4, cx + 6)
    x0, x1 = (12, 19) if s < 0 else (81, 88); z0, z1 = 42, 60
    top = k.hall(x0, z0, x1, z1, y, (14,), bay=6, wide=1, plinth=2, floor='#floor'); k.roof(x0, z0, x1, z1, top + 1, 'z', 2.0, 1)
    for z in (46, 51, 56):
        k.tower(x0 + 1 if s < 0 else x1 - 1, z, 2, y, y + 26 + (z == 51) * 5, belts=(12, 18), head=1, headh=3, foot=0, win=0, roof=None, crown=False, floors=()); X = x0 + 1 if s < 0 else x1 - 1; t = y + 26 + (z == 51) * 5
        g.set(X, t + 1, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); [g.set(X + a, t + 1, z + b, T.st(OPP[outward(a, b)])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; g.set(X, t, z, 'hay_block[axis=y]')
    xx = x1 if s < 0 else x0; f = 'east' if s < 0 else 'west';  xi = xx - (2 if s < 0 else -2)
    for z in range(49, 54): [g.set(xi + (-4 if s < 0 else 4), y + v, z, '#fire' if 1 < v < 5 and z in (50, 51, 52) else T.b) for v in range(1, 7)]
    k.arch(xx, 7, 51, f, 1, 4, 3)
    [g.set(xx + (o if s < 0 else -o), 7 + v, z, AIR) for o in range(1, 5) for v in (1, 2, 3, 4) for z in (50, 51, 52)]; [g.set(xx + (o if s < 0 else -o), 7, z, '#pave') for o in (-1, 0, 1, 2) for z in (50, 51, 52)]
    for z in range(49, 54): [g.set(xi - s * -o, 7, z, '#floor') for o in (0, 1)]                      # one comes in from the first step of the mountain and down a ladder
    for q in range(1, 8): g.set(xi, q, 53, S('ladder', facing='west' if s < 0 else 'east', waterlogged='false'))
    g.set(xi, y + 1, 47, 'anvil[facing=north]'); g.set(xi, y + 1, 55, 'smithing_table'); g.set(xi - s, y + 1, 45, 'blast_furnace[facing=south,lit=true]') if False else None; k.chest(xi, y + 1, 44, 'south')


def tower(k, cx, cz, Y, P):
    """The keep: an octagon with an octagonal tower at each of its corners; out of it a lesser one goes up, on that the fire under a crown of ribs."""
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); D = metric('oct'); h = 46; N = 17
    prof = lambda v: 12 if v <= 26 else 9
    for v in range(0, h + 1):
        r = prof(v)
        for dx in range(-N, N + 1):
            for dz in range(-N, N + 1):
                d = D(dx, dz)
                if d <= r + .32: fl = v in (0, 15, 25, 35, h); g.set(cx + dx, Y + v, cz + dz, ('#floor' if fl else AIR) if d <= r - 1.8 else T.b if v in (14, 15, 25, 26, 35, h) else BS.b if v < 3 else W.b)
                elif d <= r + 1.32 and v in (14, 25, 35, h - 1): g.set(cx + dx, Y + v, cz + dz, T.up(OPP[outward(dx, dz)]))
                elif d <= r + 1.32 and v in (26, h): g.set(cx + dx, Y + v, cz + dz, T.b)
                elif v == 27 and 11.32 < d <= 12.32 + 1: g.set(cx + dx, Y + v, cz + dz, T.b if (dx + dz) % 3 == 0 else T.wl)
    for i in range(8):                                                  # the eight towers
        a = math.radians(i * 45 + 22.5); x, z = round(cx + math.cos(a) * 13), round(cz + math.sin(a) * 13)
        for v in range(-3, 34):
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    d = D(dx, dz)
                    if d <= 3.32 and (prof(v) + .32 < D(x + dx - cx, z + dz - cz) or v > 26): g.set(x + dx, Y + v, z + dz, T.b if v in (14, 26, 32, 33) else BS.b if v < 3 else '#fire' if v % 8 in (4, 5, 6) and (dx == 0 or dz == 0) and d > 2.4 and 3 < v < 30 and D(x + dx - cx, z + dz - cz) > 15.4 else W.b)
                    elif 3.32 < d <= 4.32 and v in (32, 33) and (v > 26): g.put(x + dx, Y + v, z + dz, T.up(OPP[outward(dx, dz)]) if v == 32 else T.b)
        k.spire(x, z, 4, Y + 34, 15 if i % 2 else 12, 'roof', shape='oct' if False else 'round', lucarne=False)
    for i in range(8):                                                  # between the fins tall slits that glow
        an = i * 45; a = math.radians(an)
        for y0, n in ((5, 7), (17, 6), (29, 5), (38, 6)):
            r = prof(y0 + 3); q = r + 1
            while D(math.cos(a) * q, math.sin(a) * q) > r + .1: q -= .2
            x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q); f = outward(math.cos(a), math.sin(a)); dx, dz = DIRS[f]
            if i == 2 and y0 == 5: continue
            for v in range(n): [g.set(x + dx * o, Y + y0 + v, z + dz * o, AIR) for o in (0, 1) if not g.empty(x + dx * o, Y + y0 + v, z + dz * o)]; g.set(x - dx, Y + y0 + v, z - dz, 'orange_stained_glass_pane' if v % 3 else T.b)
    for v in range(0, 10):                                              # the bowl of fire, flames over it
        r = 6.5 + v * .28
        for dx in range(-10, 11):
            for dz in range(-10, 11):
                d = math.hypot(dx, dz)
                if v < 4 and d <= r and d > r - 1.5: g.set(cx + dx, Y + h + 1 + v, cz + dz, T.b)
                elif v == 2 and d <= r - 1.5: g.set(cx + dx, Y + h + 1 + v, cz + dz, '#fire')
    crownspire(k, cx, cz, 9, Y + h + 1, 22, 8, False)
    L = lattice(17)
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            d = math.hypot(dx, dz)
            if d > 5.6: continue
            n = float(cloud(L, [dx * 1.], [0.], [dz * 1.], 2.2)[0]); t = int((15 - d * 1.9) * (.35 + n * 1.05))
            for v in range(0, t): u = v / max(1, t) + d / 9; g.set(cx + dx, Y + h + 4 + v, cz + dz, 'shroomlight' if u < .45 else 'orange_stained_glass' if u < .85 else 'red_stained_glass' if u < 1.1 else 'yellow_stained_glass')
    # a way in at the front, a stair that winds up, the hall
    k.arch(cx, Y, cz + 12, 'south', 2, 8, 5, orders=2, pointed=True)
    for q in range(-2, 3):
        for z in range(cz + 9, cz + 19): [g.set(cx + q, Y + v, z, AIR) for v in range(1, 9 - abs(q))]
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            d = math.hypot(x - cx, z - cz)
            if d < 10.5 and not g.empty(x, Y, z) and g.empty(x, Y + 1, z): g.set(x, Y, z, '#fire' if 8.0 < d < 9.1 and abs(x - cx) > 2 else 'polished_blackstone_bricks' if (x + z) % 2 else 'red_nether_bricks' if d < 5 else 'polished_blackstone')
    k.throne(cx, Y, cz - 6, 'south', 3, 3, cloth='red_wool', back=7); k.carpet(cx - 1, cz - 1, cx + 1, cz + 14, Y + 1, 'red_wool')
    k.chandelier(cx, Y + 14, cz + 2, 4, 2); [k.chest(cx + s * 5, Y + 1, cz - 8, 'south') for s in (-1, 1)]
    k.wind(cx - 7, cz + 3, Y, Y + 15); k.wind(cx + 5, cz - 2, Y + 15, Y + 25); k.wind(cx - 5, cz - 2, Y + 25, Y + 35)
    k.table(cx - 1, cz - 5, cx + 1, cz - 3, Y + 16); k.chest(cx, Y + 26, cz - 5); k.chest(cx, Y + 36, cz - 5); g.set(cx + 1, Y + 36, cz - 5, 'gold_block'); k.bed(cx + 4, Y + 26, cz + 2, 'south'); [g.set(cx, Y + v, cz, lantern('lantern', True)) for v in (24, 34, h - 1)]


CASTLES = {'dark_ash': ash}
