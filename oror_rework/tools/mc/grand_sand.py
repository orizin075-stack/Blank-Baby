"""grand_sand.py (r114): the palace of the desert after the Taj Mahal, the Registan and the Alhambra: a tall portal set with blue tiles, a court with a long pool between palms and arcades, a great turquoise dome over the hall of the throne, lesser
domes about it, four minarets."""
from grandkit import *  # noqa: F401,F403
import grandart  # noqa: F401

C = 50
TILE = ('lapis_block', 'cyan_terracotta', 'light_blue_terracotta', 'prismarine_bricks', 'yellow_terracotta', 'white_terracotta')


def ogive(q, w, h):
    """How high a pointed arch stands at q from its middle."""
    t = min(1., abs(q) / (w + .5)); return h - (t ** 1.45) * (w * 1.25)


def sand(P):
    k = Castle('keep', P, 41,
               wall=('smooth_sandstone smooth_sandstone cut_sandstone sandstone sandstone', dict(base=.2, cloud=.75, foot=7, eave=.35, scale=5)),
               base=('sandstone cut_sandstone birch_planks terracotta packed_mud', dict(base=.2, cloud=.8, foot=8, scale=4)),
               trim=('smooth_quartz quartz_block smooth_sandstone', dict(base=.2, cloud=.6, foot=0, eave=.3)),
               roof=('prismarine_bricks prismarine_bricks prismarine dark_prismarine', dict(base=.25, cloud=.7, foot=0, scale=5, eave=.1)),
               rib=('oxidized_cut_copper weathered_cut_copper', dict(base=.3, cloud=.5, foot=0)),
               tile=('prismarine_bricks cyan_concrete light_blue_concrete', dict(base=.45, cloud=1.1, foot=0, scale=1.8)), lapis=('lapis_block', dict()),
               floor=('smooth_quartz', dict(foot=0)), beam=('stripped_jungle_log[axis=x]', dict()), glass=('orange_stained_glass_pane', dict()),
               pave=('smooth_sandstone cut_sandstone sandstone birch_planks', dict(base=.3, cloud=.9, foot=0, scale=5)))
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); F = 2
    k.pave(7, 9, 93, 90, 0, '#base'); k.podium(9, 10, 91, 89, 0, F, lean=9, rib=0, top='#pave')
    for x in range(12, 89):                                             # a star floor
        for z in range(44, 87):
            u, v = (x - C) % 8, (z - 4) % 8
            if (u + v) % 8 == 0 or (u - v) % 8 == 0: g.set(x, F, z, 'white_terracotta')
            elif u == 0 and v == 4 or u == 4 and v == 0: g.set(x, F, z, 'light_blue_terracotta')
    for q in range(-3, 4):
        for i in range(F): g.set(C + q, i + 1, 92 - i + 0, T.st('north')); g.set(C + q, 0, 92 - i, '#base'); g.set(C + q, 1, 91, T.b) if i else None
        g.set(C + q, 0, 93, '#pave'); g.set(C + q, 0, 94, '#pave')
    # ------------------------------------------------------------------------------------ walls with arcades within, stepped merlons
    H = 12
    for a, b, f in (((10, 88), (C - 13, 88), 'south'), ((C + 13, 88), (90, 88), 'south'), ((10, 12), (10, 88), 'west'), ((90, 12), (90, 88), 'east')): riwaq(k, a, b, f, F, H, inner=True)
    # ------------------------------------------------------------------------------------ the portal
    k.g.box(C - 12, F + 1, 81, C + 12, F + 24, 89, W.b)
    for x in range(C - 9, C + 10):
        for z in range(81, 86):
            for y in range(F + 1, F + 22): g.set(x, y, z, AIR if C - 8 <= x <= C + 8 and y < F + 21 else W.b)
    iwan(k, C, 90, F, 12, 25, 'south', 5, door=(2, 8)); iwan(k, C, 80, F, 12, 21, 'north', 3, door=(2, 8), small=True)
    for q in range(-2, 3):
        for z in range(80, 91):
            for y in range(F + 1, F + 8): g.set(C + q, y, z, AIR)
    for s in (-1, 1): shaft(k, C + s * 13, 88, 2, F, F + 33, dome=True); k.chattri(C + s * 7, 84, F + 25, 2, 4)
    # ------------------------------------------------------------------------------------ four minarets
    for x, z, h in ((13, 85, 44), (87, 85, 44), (13, 15, 58), (87, 15, 58)): minaret(k, x, z, 4, F, F + h)
    # ------------------------------------------------------------------------------------ the court: a long pool, palms, beds of flowers
    for x in range(C - 5, C + 6):
        for z in range(50, 76):
            e = x in (C - 5, C + 5) or z in (50, 75); g.set(x, F, z, T.b if e else 'water[level=0]'); g.set(x, F - 1, z, 'cyan_terracotta' if not e else BS.b)
            if e and (x + z) % 2 == 0: g.set(x, F + 1, z, T.sb())
    for z in range(54, 74, 6): g.set(C, F, z, 'sea_lantern'); g.set(C, F + 1, z, 'lily_pad') if False else None
    for s in (-1, 1):
        for q in range(26):
            for w in range(4): g.set(C + s * (8 + w), F, 50 + q, 'grass_block[snowy=false]'); g.set(C + s * (8 + w), F + 1, 50 + q, S('oak_leaves', distance='1', persistent='true', waterlogged='false') if w in (0, 3) or q in (0, 25) else k.g.rng.choice(('orange_tulip', 'red_tulip', 'short_grass', 'poppy', 'allium', AIR)))
        for z in (53, 60, 67, 74): k.tree(C + s * 9 + (s > 0), z - 1, F, 'palm', 8 + (z % 3), 3)
        k.fountain(C + s * 22, 62, F, 4, water='water[level=0]')
        for z in (52, 72): k.tree(C + s * 22, z, F, 'palm', 9, 3); [g.set(C + s * 22 + a, F, z + b, 'sand') for a in (-1, 0, 1) for b in (-1, 0, 1)]
        for z in (56, 68): k.lamp(C + s * 15, z, F)
    # ------------------------------------------------------------------------------------ the palace on its own foot
    Y = F + 4; k.podium(C - 27, 12, C + 27, 45, F, Y, role='trim', lean=9, rib=0, top='#floor')
    for q in range(-6, 7):
        for i in range(4): [g.set(C + q, h, 49 - i, T.b) for h in range(F + 1, F + i + 1)]; g.set(C + q, F + 1 + i, 49 - i, T.st('north'))
    top = Y + 18
    for x in range(C - 23, C + 24):
        for z in range(14, 42):
            a, b = 23 - abs(x - C), min(z - 14, 41 - z)
            if a + b < 5: continue
            e = a + b < 7 or min(a, b) < 2
            for y in range(Y + 1, top + 1): g.set(x, y, z, W.b if e or y == top else AIR)
            if a + b in (5, 6) and e or min(a, b) == 0: g.set(x, top + 1, z, T.b if (x + z) % 3 else T.sb()); g.set(x, top, z, T.b); g.set(x, Y + 1, z, T.b)
    iwan(k, C, 42, Y, 10, 23, 'south', 4, door=(2, 7)); iwan(k, C, 13, Y, 10, 21, 'north', 3, door=None)
    for s in (-1, 1):
        iwan(k, C + s * 24, 28, Y, 8, 21, 'east' if s > 0 else 'west', 3, door=(1, 6))
        for y0 in (Y + 1, Y + 10):
            for x in (C + s * 15,): niche(k, x, y0, 41, 3, 7, 'south'); niche(k, x, y0, 14, 3, 7, 'north')
            for z in (19, 37): niche(k, C + s * 23, y0, z, 2, 7, 'east' if s > 0 else 'west') if False else None
    for f, n, at in k.sides(C - 23, 14, C + 23, 41):                      # a band of tiles round it
        for q in range(5, n - 4):
            x, z = at(q, 0)
            for y in (Y + 9, top - 1):
                if not g.empty(x, y, z): g.set(x, y, z, '#lapis' if q % 4 else 'gold_block')
    # the drum and the dome
    dr = 11
    for y in range(top + 1, top + 9):
        for dx in range(-dr - 1, dr + 2):
            for dz in range(-dr - 1, dr + 2):
                d = math.hypot(dx, dz)
                if d > dr + .32: continue
                an = (math.degrees(math.atan2(dz, dx)) % 360) / 360 * 24; w = abs(an - round(an)) < .22
                g.set(C + dx, y, 28 + dz, (T.b if y in (top + 1, top + 8) else '#lapis' if y == top + 7 else '#glass' if w and top + 3 <= y <= top + 5 else '#tile' if y in (top + 2, top + 6) else W.b) if d > dr - 1.7 else AIR)
        for dx in range(-dr - 1, dr + 2):
            for dz in range(-dr - 1, dr + 2):
                if y in (top + 8, top + 1) and dr + .32 < math.hypot(dx, dz) <= dr + 1.32: g.put(C + dx, y, 28 + dz, T.up(OPP[outward(dx, dz)]) if y == top + 8 else T.st(OPP[outward(dx, dz)]))
    for dx in range(-dr + 1, dr):
        for dz in range(-dr + 1, dr):
            if math.hypot(dx, dz) <= dr - 1.7: g.set(C + dx, top, 28 + dz, AIR)
    k.onion(C, 28, dr, top + 9, 22, 'roof', rib='rib', n=16, neck=.98, belly=1.12, full=.86)
    for s in (-1, 1):
        for z in (19, 37): k.cupola(C + s * 17, z, 4, top + 1, 5)
        k.cupola(C + s * 17, 28, 3, top + 1, 3) if False else None
    within(k, P, Y, top)
    k.gate = dict(z=88, half=2, y=(F + 1, F + 7), under=(90, 95), x=C); k.start = (C, 1, 94)
    k.gunstand(24, F + H, 87); k.gunstand(76, F + H, 87)
    k.screen(C - 5, C + 5, 78, 2, 6, 'wall', 'trim', 'trim', 'lapis_block')     # nobody sees in from the gate
    # ------------------------------------------------------------------------------------ the bird over the gate (r114)
    k.roles.update(gold=(['gold_block', 'raw_gold_block', 'gold_block'], dict(foot=0, base=.2, cloud=.6, eave=0)), bl=(['lapis_block', 'blue_concrete'], dict(foot=0, eave=0)), tl=(['prismarine_bricks', 'warped_planks'], dict(foot=0, eave=0)), beak=(['orange_terracotta'], dict(foot=0)))
    top = max(q[1] for q, s in k.g.c.items() if abs(q[0] - C) < 2 and q[2] == 88 and s != AIR); [k.g.set(C + a, top + v, 87 + b, '#trim' if v in (1, 6) or max(abs(a), abs(b)) == 2 and v == 2 else '#wall') for v in range(1, 7) for a in range(-2, 3) for b in range(-2, 3) if v in (1, 6) or max(abs(a), abs(b)) < 2]; k.bird(C, top + 7, 87, 18, 'gold', 'gold', 'tl', 'bl')
    return k


def iwan(k, cx, z, y, w, h, f, deep, door=None, small=False):
    """A portal: a tall frame of tiles, in it a deep niche under a pointed arch, its half dome hung with stalactites, a door at its back."""
    g = k.g; T, W = Mat('trim'), Mat('wall'); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); cz = z
    if f in ('east', 'west'): cx, cz = cx, z
    at = lambda q, o: (cx + sx * q + dx * o, cz + sz * q + dz * o); a = w - 4; ah = h - 5
    for q in range(-w, w + 1):
        for v in range(1, h + 1):
            for o in range(-deep - 1, 1):
                x, zz = at(q, o); edge = abs(q) > w - 1 or v == h; band = (abs(q) == w - 2 or v == h - 2) and v <= h - 2 and abs(q) <= w - 2
                if o == 0: g.set(x, y + v, zz, T.b if edge else ('#lapis' if (v + abs(q)) % 3 else 'gold_block' if (v + abs(q)) % 6 == 0 else '#tile') if band else W.b)
                elif g.empty(x, y + v, zz) or o == -deep - 1: g.set(x, y + v, zz, W.b)
    for q in range(-a, a + 1):
        c = ogive(q, a, ah)
        for v in range(1, h):
            x, zz = at(q, 0)
            if v <= c: g.set(x, y + v, zz, AIR)
            elif v <= c + 1.3 and abs(q) <= a: g.set(x, y + v, zz, T.b)
            elif v < h - 2 and abs(q) < w - 2: g.set(x, y + v, zz, '#tile' if (q + v) % 2 else '#lapis' if (q - v) % 4 == 0 else 'smooth_quartz')
        for o in range(1, deep + 1):
            cc = ogive(q, max(1, a - o * .5), ah - o * 1.3) if abs(q) <= a - (o - 1) * .55 else 0
            for v in range(1, h - 1):
                x, zz = at(q, -o)
                if v <= cc: g.set(x, y + v, zz, AIR)
                elif v <= cc + 1.2 and cc > 0: g.set(x, y + v, zz, T.up(f) if (q + o) % 2 else '#tile')
                elif v < h - 1: g.set(x, y + v, zz, W.b)
    for q in range(-w - 1, w + 2):                                       # its top: a row of leaves
        x, zz = at(q, 0); g.set(x, y + h + 1, zz, T.b if q % 2 == 0 else T.sb()); g.set(x, y + h + 2, zz, T.sb()) if q % 2 == 0 else None; x, zz = at(q, 1); g.put(x, y + h, zz, T.up(OPP[f]))
    b = -deep - 1
    if door:
        dw, dh = door
        for q in range(-dw - 1, dw + 2):
            for v in range(1, dh + 3):
                for o in (b, b - 1):
                    x, zz = at(q, o); c = ogive(q, dw, dh) if abs(q) <= dw else 0
                    g.set(x, y + v, zz, AIR if v <= c else ('#lapis' if o == b and v <= dh + 1 else '#tile') if o == b and v <= dh + 2 else W.b)
        for q in range(-a + 2, a - 1):
            for v in range(dh + 4, int(ogive(q, a - 2, ah - deep * 1.3)) - 1): x, zz = at(q, b); g.set(x, y + v, zz, '#glass' if (q + v) % 2 and abs(q) < 4 else T.b)
    else:
        for q in range(-a + 2, a - 1):
            for v in range(3, int(ogive(q, a - 2, ah - deep * 1.3)) - 1): x, zz = at(q, b); g.set(x, y + v, zz, '#glass' if (q + v) % 2 and abs(q) < 5 else '#tile' if v % 5 == 0 else T.b)


def niche(k, cx, y, z, w, h, f):
    g = k.g; T, W = Mat('trim'), Mat('wall'); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for q in range(-w - 1, w + 2):
        for v in range(0, h + 2):
            x, zz = cx + sx * q, z + sz * q; c = ogive(q, w, h) if abs(q) <= w else -1
            if v and v <= c: g.set(x, y + v, zz, AIR); g.set(x - dx, y + v, zz - dz, '#glass' if abs(q) < 2 and 2 <= v <= c - 2 else '#tile' if v == 1 else W.b)
            elif abs(q) <= w + 1 and (c < 0 and v <= h - w or c >= 0 and v <= c + 1.3 or v == 0): g.set(x, y + v, zz, T.b)
            elif v <= h: g.set(x, y + v, zz, '#tile' if (q + v) % 2 else '#lapis')


def shaft(k, cx, cz, r, y0, y1, dome=False):
    k.tower(cx, cz, r, y0, y1, belts=tuple(range(8, y1 - y0, 8)), foot=1.4, footh=5, head=1, headh=4, win=0, roof=None, crown=False, floors=())
    k.onion(cx, cz, r + .6, y1 + 1, 6, 'roof', neck=.9, belly=1.12, full=.7)


def minaret(k, cx, cz, r, y0, y1):
    """Three shafts one on another, each with a gallery on stalactites, bands of tiles, a lantern under a small dome; a stair winds up it."""
    g = k.g; T = Mat('trim'); a, b = y0 + int((y1 - y0) * .5), y0 + int((y1 - y0) * .8)
    for q, u, v in ((r, y0, a), (r - .8, a, b), (r - 1.6, b, y1)):
        k.tower(cx, cz, q, u, v, belts=(), foot=1.8 if u == y0 else 0, footh=7, head=0, headh=0, win=6 if u == y0 else 5, n=4, crown=False, floors=(), shape='round' if u else 'oct', wh=2)
        for y in range(u + 9, v - 3, 8):                                 # bands
            for dx in range(-5, 6):
                for dz in range(-5, 6):
                    d = math.hypot(dx, dz)
                    if q - .68 < d <= q + .32: g.set(cx + dx, y, cz + dz, '#lapis'); g.set(cx + dx, y + 1, cz + dz, '#tile' if (dx + dz) % 2 else 'gold_block'); g.set(cx + dx, y + 2, cz + dz, '#lapis')
    for y, q in ((a, r), (b, r - .8)):
        for i, o in ((-2, .9), (-1, 1.6), (0, 2.2)):
            for dx in range(-8, 9):
                for dz in range(-8, 9):
                    d = math.hypot(dx, dz)
                    if q + .32 < d <= q + o + .32: g.put(cx + dx, y + i, cz + dz, T.up(OPP[outward(dx, dz)]) if i < 0 and d > q + o - .7 else T.b)
                    if i == 0 and q + 1.2 < d <= q + 2.52: g.put(cx + dx, y + 1, cz + dz, 'sandstone_wall')
    k.wind(cx, cz, y0, a, 2, role='trim')
    for f, (dx, dz) in DIRS.items(): [g.set(cx + dx * o, a + h, cz + dz * o, AIR) for o in (2, 3, 4) for h in (1, 2, 3)] if f in ('north', 'south') else None
    f = 'north' if cz > 50 else 'south'; k.arch(cx, y0, cz + DIRS[f][1] * r, f, 0, 3, 4)
    for i in range(8):
        an = i * math.pi / 4; [g.set(cx + round(math.cos(an) * 2.2), y1 + q, cz + round(math.sin(an) * 2.2), 'sandstone_wall' if q < 3 else T.b) for q in range(1, 5)]
    k.onion(cx, cz, 2.6, y1 + 5, 6, 'roof', neck=.95, belly=1.1, full=.7); g.set(cx, y1 + 2, cz, lantern()); g.set(cx, y1 + 1, cz, T.b)


def riwaq(k, a, b, out, y, h, inner=True):
    """The wall of the court: outside blind niches with tiles, within an arcade on columns, on top stepped merlons."""
    g = k.g; W, T = Mat('wall'), Mat('trim'); (x0, z0), (x1, z1) = a, b; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); dx, dz = DIRS[out]; at = lambda q, o: (x0 + ux * q + dx * o, z0 + uz * q + dz * o); m = max(1, round(n / 7)); st = n / m
    for q in range(n + 1):
        c = abs(((q % st) - st / 2)); w = st / 2 - 1.2; ar = ogive(c, w, h - 4) if c <= w + .4 else 0
        for v in range(1, h + 1):
            for o in range(-6, 1):
                x, z = at(q, o)
                s = (T.b if v in (1, h) else '#lapis' if v == h - 1 and o == 0 else W.b) if o > -2 or v >= h else (T.b if o == -6 and v == h - 1 else W.b if o == -6 and v > ar else AIR)
                if o == -6 and 0 < v <= ar: s = AIR
                if o == 0 and 2 < v <= ar - 1: s = AIR
                if o == -1 and 2 < v <= ar - 1: s = '#tile' if (q + v) % 2 and v < 5 else W.b
                g.set(x, y + v, z, s)
        x, z = at(q, 0); j = q % 4; g.set(x, y + h + 1, z, T.b if j != 3 else T.sb()); g.set(x, y + h + 2, z, T.b if j == 1 else T.sb()) if j < 3 else None; x, z = at(q, 1); g.put(x, y + h, z, T.up(OPP[out])); g.put(x, y + 1, z, 'cut_sandstone'); x, z = at(q, -6); g.set(x, y + h + 1, z, 'sandstone_wall') if q % 1 == 0 else None
        x, z = at(q, -7); g.put(x, y + h, z, T.up(out))
        if abs(c) < .6: x, z = at(q, -3); g.set(x, y + h - 1, z, lantern('lantern', True))


def chattri(self, cx, cz, y, r, h):
    """A little open kiosk on a roof."""
    g = self.g; T = Mat('trim')
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1): g.set(cx + dx, y, cz + dz, T.b); g.set(cx + dx, y + h + 1, cz + dz, T.b)
    for s in (-r, r):
        for t in (-r, r): [g.set(cx + s, y + q, cz + t, 'sandstone_wall' if 1 < q < h else T.b) for q in range(1, h + 1)]
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            if max(abs(dx), abs(dz)) == r + 1: g.put(cx + dx, y + h + 1, cz + dz, T.up(OPP[outward(dx, dz)]))
    self.onion(cx, cz, r + .2, y + h + 2, r * 2 + 2, 'roof', neck=.95, belly=1.1, full=.7)


def cupola(self, cx, cz, r, y, h):
    """A lesser dome on its own drum, arches round it."""
    g = self.g; T, W = Mat('trim'), Mat('wall')
    for q in range(0, h + 1):
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                d = math.hypot(dx, dz)
                if d <= r + .32:
                    an = (math.degrees(math.atan2(dz, dx)) % 360) / 45; w = abs(an - round(an)) < .27; g.set(cx + dx, y + q, cz + dz, AIR if d <= r - .7 and q < h else T.b if q in (0, h) else AIR if w and q < h - 1 else W.b)
                elif d <= r + 1.32 and q == h: g.put(cx + dx, y + q, cz + dz, T.up(OPP[outward(dx, dz)]))
    self.onion(cx, cz, r, y + h + 1, r * 2 + 3, 'roof', rib='rib', n=8, neck=.95, belly=1.12, full=.75)


Castle.chattri, Castle.cupola = chattri, cupola


def within(k, P, Y, top):
    """Under the dome the throne on a star of tiles, columns with arches about it, a gallery, side rooms with beds and chests."""
    g = k.g; T, W = Mat('trim'), Mat('wall'); cz = 28
    for x in range(C - 21, C + 22):
        for z in range(16, 40):
            if g.empty(x, Y + 1, z):
                d = math.hypot(x - C, z - cz); a = math.atan2(z - cz, x - C); star = d < 10 and abs(math.cos(a * 4)) * 4 + 5.5 > d
                g.set(x, Y, z, ('light_blue_terracotta' if int(d) % 3 == 0 else 'white_terracotta' if int(d) % 3 == 1 else 'lapis_block') if star else 'smooth_quartz' if (x + z) % 2 else 'cut_sandstone')
    for i in range(12):
        an = (i + .5) * math.pi / 6; x, z = C + round(math.cos(an) * 10.4), cz + round(math.sin(an) * 9.6); k.pillars([(x, z)], Y + 1, Y + 11)
    for i in range(72):                                                 # the ring they carry
        an = i * math.pi / 36
        for r in (10, 11): x, z = C + round(math.cos(an) * (r + .4)), cz + round(math.sin(an) * (r - .4)); g.set(x, Y + 12, z, T.b); g.set(x, Y + 13, z, '#lapis' if i % 4 else 'gold_block')
    k.throne(C, Y, 21, 'south', 3, 3, cloth='cyan_wool'); k.carpet(C - 1, 25, C + 1, 40, Y + 1, 'orange_wool')
    for y in range(top + 8, Y + 10, -1): g.set(C, y, cz, 'chain[axis=y,waterlogged=false]')
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            d = math.hypot(dx, dz)
            if 2.4 < d < 3.4: g.set(C + dx, Y + 10, cz + dz, 'gold_block' if (dx + dz) % 2 else 'jungle_fence'); g.set(C + dx, Y + 9, cz + dz, lantern('lantern', True)) if (dx + dz) % 2 else None
            elif d < 2.4 and (dx == 0 or dz == 0): g.set(C + dx, Y + 10, cz + dz, 'jungle_fence')
    for s in (-1, 1):
        x = C + s * 14
        for z in range(16, 40):
            for v in range(1, 14): g.set(x, Y + v, z, W.b if not (abs(z - cz) <= 2 and v < 7) else AIR) if g.empty(x, Y + v, z) else None
        k.bed(C + s * 18, Y + 1, 20, 'north'); k.chest(C + s * 17, Y + 1, 18, 'south'); k.chest(C + s * 18, Y + 1, 38, 'north'); k.table(C + s * 17, 33, C + s * 17, 35, Y + 1); k.shelves(C + s * 16, 17, C + s * 16, 17, Y + 1, 3)
        for z in (22, 34): g.set(C + s * 18, Y + 8, z, lantern('lantern', True)); [g.set(C + s * 18, y, z, 'chain[axis=y,waterlogged=false]') for y in range(Y + 9, top)]


CASTLES = {'folk_sand': sand}
