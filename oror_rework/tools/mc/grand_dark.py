"""grand_dark.py (r114): the illagers' cathedral-castle after Notre-Dame, Cologne and every count's castle on its rock: a bridge of steps up to a crag, two towers with needles, a rose of purple glass, a nave held up by flying buttresses, the
highest needle over the crossing; below it a wall of spikes, dead trees, graves."""
from granddark import *  # noqa: F401,F403
import grandart  # noqa: F401

C = 50
GL = ('purple', 'magenta', 'black', 'purple', 'blue')


def dark(P):
    k = Castle('keep', P, 81,
               wall=('polished_tuff tuff_bricks tuff_bricks cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles', dict(base=.3, cloud=.62, foot=12, eave=.34, scale=6)),
               base=('cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles polished_blackstone_bricks', dict(base=.3, cloud=.7, foot=8)),
               rock=('tuff cobbled_deepslate deepslate cobbled_deepslate smooth_basalt blackstone', dict(base=.3, cloud=1., foot=6, scale=3.5)),
               trim=('polished_deepslate deepslate_tiles polished_blackstone_bricks', dict(base=.45, cloud=.5, foot=0, eave=.15)),
               roof=('deepslate_bricks deepslate_tiles polished_blackstone_bricks polished_blackstone_bricks', dict(base=.45, cloud=.9, foot=0, scale=6, eave=.05)),
               floor=('polished_blackstone', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('purple_stained_glass_pane', dict()),
               pave=('cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles blackstone', dict(base=.35, cloud=.9, foot=0, scale=4)))
    k.slim = (1.12, 1.25)
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); Y = 11; k.ball = 'amethyst_block'
    def place(x, z):                                                    # the flat of the crag: the church and a walk round it, the square before it
        a = min(26 - abs(x - C), z - 12, 76 - z) + (0 if z > 24 else -max(0, abs(x - C) + (24 - z) - 30)); return a
    k.crag(place, Y, reach=13, z1=88, x0=8, x1=92)
    # ------------------------------------------------------------------------------------ the wall below, its gate
    H = 11
    for x in range(8, 93):
        for z in range(84, 97): g.put(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    k.curtain(8, 93, C - 6, 93, 0, H, 'south', bay=8, stairs=((26, 1),)); k.curtain(C + 6, 93, 92, 93, 0, H, 'south', bay=8, stairs=((12, -1),))
    for x, h, r, rf in ((10, 25, 5, 24), (90, 29, 5, 26), (29, 16, 3, None), (71, 16, 3, None)): k.tower(x, 92, r, 0, h, shape='oct', belts=(9, 17) if h > 20 else (9,), headh=5, roof=rf, n=4, a0=0, foot=2, floors=(6, 11, 17), door='north')
    for s in (-1, 1): k.tower(C + s * 7, 92, 4, 0, 21, shape='oct', belts=(8, 15), headh=5, roof=13, n=4, a0=0, foot=1.6, floors=(8, 15), door='north')
    g.box(C - 4, 1, 89, C + 4, 15, 95, W.b)
    for q in range(-2, 3):
        for z in range(87, 99): [g.set(C + q, y, z, AIR) for y in range(1, 9 - abs(q))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, 95, 'south', 2, 7, 3, orders=1, pointed=True); k.lancet(C, 11, 95, 'south', 1, 4, GL)
    for q in range(-4, 5): h = 4 - abs(q); [g.set(C + q, 16 + v, 95, T.b if v == h else W.b) for v in range(0, h + 1)]
    k.pinnacle(C, 95, 21, 4); [k.horn([(C + s * 3, 9, 95), (C + s * 5, 12, 98), (C + s * 3, 17, 98)], 'trim', .9, .3) for s in (-1, 1)]
    for a, b in ((8, 1), (92, -1)):                                     # it runs back along the sides and dies into the rock
        for z in range(62, 93):
            t = H - max(0, (76 - z)) * .55
            for o in range(0, 3): [g.put(a + b * o, y, z, W.b if y > 2 else BS.b) for y in range(0, int(t) + 1)]
            if z % 4 < 2: g.put(a, int(t) + 1, z, T.b); g.put(a, int(t) + 2, z, T.st('east' if b > 0 else 'west'))
    # ------------------------------------------------------------------------------------ the steps up the rock, on arches
    for i in range(Y):
        z = 86 - i
        for q in range(-4, 5):
            if abs(q) < 4: g.set(C + q, i + 1, z, T.st('north')); [g.set(C + q, h, z, BS.b) for h in range(0, i + 1)]; [g.set(C + q, h, z, AIR) for h in range(i + 2, i + 10)]
            else: [g.set(C + q, h, z, BS.b) for h in range(0, i + 3)]; g.set(C + q, i + 3, z, T.b if i % 3 == 0 else T.sb()); (g.set(C + q, i + 4, z, T.b), g.set(C + q, i + 5, z, 'soul_lantern[hanging=false,waterlogged=false]')) if i % 3 == 0 else None
    for z in range(66, 77):
        for x in range(C - 20, C + 21): g.set(x, Y, z, '#pave')
    # ------------------------------------------------------------------------------------ the church
    church(k, Y, P)
    # ------------------------------------------------------------------------------------ graves, dead trees, crystals
    for x, z, h, r in ((18, 80, 9, 6), (82, 78, 10, 6), (14, 58, 8, 5), (86, 54, 8, 5), (30, 84, 6, 4)): k.tree(x, z, max(q for q in range(0, 14) if not g.empty(x, q, z)), 'dead', h, r)
    R_ = g.rng
    for x in list(range(16, 40, 4)) + list(range(62, 86, 4)):
        for z in (82, 86):
            t = max((q for q in range(0, 14) if not g.empty(x, q, z)), default=0)
            if t < 9 and g.empty(x, t + 1, z): g.set(x, t + 1, z, R_.choice(('cobbled_deepslate_wall', 'polished_blackstone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', 'chiseled_deepslate'))); g.set(x, t + 2, z, 'polished_blackstone_brick_slab[type=bottom,waterlogged=false]') if R_.random() < .5 else None; g.set(x, t, z + 1, 'podzol[snowy=false]')
    for x, z in ((22, 70), (78, 66), (12, 72), (88, 68), (20, 40), (80, 36)):
        t = max((q for q in range(0, 14) if not g.empty(x, q, z)), default=0)
        for i in range(4): a = i * 1.7; k.horn([(x, t, z), (x + math.cos(a) * 1.5, t + 3 + i % 2 * 2, z + math.sin(a) * 1.5)], 'crystal', .8, .3)
    k.roles['crystal'] = (['amethyst_block'], dict(foot=0, base=.3, cloud=.4, scale=3, eave=0))
    k.gate = dict(z=93, half=2, y=(1, 6), under=(95, 100), x=C); k.start = (C, 1, 98)
    k.gunstand(20, H, 91, 1); k.gunstand(80, H, 91, 1)
    # ------------------------------------------------------------------------------------ what lies round the crag: the bones of a dragon, its skull over the gate (r114)
    k.roles['bone'] = (['smooth_quartz', 'calcite', 'bone_block[axis=y]', 'smooth_sandstone', 'smooth_sandstone'], dict(foot=0, base=.42, cloud=.9, scale=4, eave=.35))
    k.bones([(34, 8, 7), (20, 15, 10), (12, 24, 22), (10, 32, 38), (15, 38, 54), (20, 44, 68), (30, 47, 80), (42, 45, 87), (50, 40, 89)], 1.7, 6, (7, 13), skip=((.72, 1),)); k.skull((50, 37, 92), (0, -.3, .95), 1.35)
    return k


def church(k, Y, P):
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); z0, z1 = 26, 62; HN, HA = 34, 16; bays = list(range(z0, z1 + 1, 6))
    # the nave and its aisles
    for x in range(C - 14, C + 15):
        for z in range(z0, z1 + 1):
            a = abs(x - C)
            for v in range(0, HN + 1):
                s = AIR
                if v == 0: s = '#floor'
                elif a >= 13: s = W.b if v <= HA else None
                elif a in (7, 8): s = W.b if v > HA - 4 or (z - z0) % 6 in (0, 1, 5) and v <= HA - 4 else AIR
                elif a > 8: s = AIR if v < HA else W.b if v == HA else None
                if s: g.set(x, Y + v, z, s)
    for x in range(C - 14, C + 15):                                     # the aisles' roofs lean on the nave
        a = abs(x - C)
        if a >= 9:
            for z in range(z0, z1 + 1): h = HA + 1 + (15 - a) * .8; [g.set(x, Y + v, z, R.b) for v in range(HA + 1, int(h) + 1)]; g.set(x, Y + int(h) + 1, z, R.st('east' if x < C else 'west'))
    for s in (-1, 1):
        f = 'west' if s < 0 else 'east'
        for i, z in enumerate(bays):
            for o, h in ((14, 17), (15, 17)): [g.set(C + s * o, Y + v, z, T.b if v % 6 == 0 else W.b) for v in range(0, h)]
            for zz in (z, z + (1 if i == 0 else -1 if i == len(bays) - 1 else 0)):   # the pier that stands off, its needle, two arches to the nave
                for o in (19, 20, 21): [g.set(C + s * o, Y + v, zz, BS.b if v < 3 else T.b if v % 7 == 6 else W.b) for v in range(-4, 27 - (o == 21) * 6)]
            g.set(C + s * 21, Y + 21, z, T.st('east' if s < 0 else 'west')); k.pinnacle(C + s * 20, z, Y + 27, 8); k.pinnacle(C + s * 19, z, Y + 27, 5)
            for y0, y1 in ((17, 24), (24, 31)):
                for o in range(9, 19):
                    t = (18 - o) / 9; h = y0 + (y1 - y0) * (1 - (1 - t) ** 1.8); g.set(C + s * o, Y + round(h), z, T.b); g.set(C + s * o, Y + round(h) + 1, z, T.st('east' if s < 0 else 'west')); g.put(C + s * o, Y + round(h) - 1, z, T.up('west' if s < 0 else 'east')) if o > 14 else None
        for z in [b + 3 for b in bays[:-1]]:
            k.lancet(C + s * 14, Y + 4, z, f, 1, 9, GL); k.lancet(C + s * 8, Y + 21, z, f, 1, 11, GL)
        for z in range(z0, z1 + 1): g.set(C + s * 9, Y + HN, z, T.up('east' if s < 0 else 'west')); g.set(C + s * 8, Y + HN + 1, z, T.b if z % 3 else T.wl); g.set(C + s * 15, Y + HA + 1, z, T.b if z % 3 else T.wl) if (z - z0) % 6 else None; g.put(C + s * 15, Y + HA, z, T.up('east' if s < 0 else 'west')); g.put(C + s * 15, Y, z, BS.b); g.put(C + s * 15, Y + 1, z, BS.st('east' if s < 0 else 'west'))
    for x in range(C - 8, C + 9): [g.set(x, Y + v, z0, W.b) for v in range(1, HN + 1) if abs(x - C) == 8]
    k.roof(C - 8, z0, C + 8, z1, Y + HN + 1, 'z', 1.9, 1, ends=(False, False), eave=1.5)
    # the transept
    tz = 34
    for x in range(C - 23, C + 24):
        for z in range(tz - 5, tz + 6):
            a, b = abs(x - C), abs(z - tz)
            for v in range(0, HN + 1):
                if a <= 8: s = AIR if 0 < v < HN and b < 5 else None
                else: s = '#floor' if v == 0 else W.b if b >= 4 or a >= 22 or v == HN else AIR
                if a > 8 and a < 14 and b >= 4 and 0 < v < HA - 4 and b < 6 and False: s = AIR
                if s: g.set(x, Y + v, z, s)
    for s in (-1, 1):
        f = 'west' if s < 0 else 'east'; k.rose(C + s * 23, Y + 25, tz, f, 4, ('magenta', 'purple', 'blue')); k.lancet(C + s * 23, Y + 6, tz, f, 2, 11, GL)
        for z in (tz - 5, tz + 5):
            for o in (22, 23): [g.set(C + s * o, Y + v, z + (1 if z > tz else -1), W.b) for v in range(-3, 30)]
            [g.set(C + s * 24, Y + v, z, W.b) for v in range(-3, 28)]; k.pinnacle(C + s * 23, z, Y + HN + 1, 9)
        k.roof(C - 23 if s < 0 else C + 6, tz - 5, C - 6 if s < 0 else C + 23, tz + 5, Y + HN + 1, 'x', 2.0, 1, ends=(s < 0, s > 0), eave=1.5, crest=True)
        for x in (C + s * 12, C + s * 17): [k.lancet(x, Y + 18, tz + t * 5, 'south' if t > 0 else 'north', 1, 11, GL) for t in (-1, 1)]
    # the choir's end: half an octagon, its own fan of flying arches
    D = metric('oct')
    for x in range(C - 9, C + 10):
        for z in range(z0 - 11, z0 + 1):
            d = D(x - C, z - z0)
            if d <= 8.4:
                for v in range(0, HN + 1): g.set(x, Y + v, z, '#floor' if v == 0 else W.b if d > 6.6 or v == HN else AIR)
    for i in range(5):
        an = math.pi + (i + .5) * math.pi / 5; x, z = C + math.cos(an) * 8.2, z0 + math.sin(an) * 8.2; f = outward(math.cos(an), math.sin(an)); X, Z = round(x), round(z)
        while D(X - C, Z - z0) > 8.4: Z += 1 if Z < z0 else 0; X -= (X > C) - (X < C) if abs(X - C) > abs(Z - z0) else 0
        k.lancet(X, Y + 5, Z, f, 1, 10, GL); k.lancet(X, Y + 20, Z, f, 1, 10, GL)
    for i in range(6):
        an = math.pi + i * math.pi / 5
        if i in (0, 5): continue
        px, pz = C + math.cos(an) * 15, z0 + math.sin(an) * 13
        for a in (0, 1): [g.set(px + a * (1 if px > C else -1) * 0 + math.cos(an) * a, Y + v, pz + math.sin(an) * a, W.b if v % 7 else T.b) for v in range(-9, 22)]
        k.pinnacle(round(px), round(pz), Y + 22, 7)
        for t in range(0, 9): u = t / 8; g.set(px + (C + math.cos(an) * 8.5 - px) * u, Y + 17 + round(9 * (1 - (1 - u) ** 1.8)), pz + (z0 + math.sin(an) * 8.5 - pz) * u, T.b)
    for i in range(0, 17):                                              # its roof
        q = 9.4 * (1 - i / 17)
        for x in range(C - 10, C + 11):
            for z in range(z0 - 10, z0 + 1):
                d = D(x - C, z - z0)
                if q - 1.6 < d <= q + .3: g.set(x, Y + HN + 1 + i, z, R.b if d <= q - .7 else R.st(OPP[outward(x - C, z - z0)]))
    # the needle over the crossing
    k.tower(C, tz, 4, Y + HN + 8, Y + HN + 22, shape='oct', belts=(5, 12), head=1, headh=3, foot=0, footh=0, win=0, n=8, a0=0, roof=None, crown=False, floors=())
    for i in range(8): k.slot(C, tz, 4, Y + HN + 14, 5, i * 45, D, 'air', T, deep=False)
    k.spire(C, tz, 4, Y + HN + 23, 27, shape='oct', flare=.9, lucarne=True)
    for dx in (-1, 1):
        for dz in (-1, 1): k.pinnacle(C + dx * 4, tz + dz * 4, Y + HN + 21, 7)
    # ------------------------------------------------------------------------------------ the front: two towers, three doors, the rose between
    zf = 68
    for s in (-1, 1):
        cx = C + s * 13; top = Y + (47 if s < 0 else 50)
        k.tower(cx, 64, 6, Y, top, shape='sq', belts=(15, 27, 38), headh=4, head=1, foot=1, footh=3, win=0, n=4, roof=None, crown=False, floors=(15, 27, 38))
        for f, (dx, dz) in DIRS.items():
            if (f == 'east' and s < 0) or (f == 'west' and s > 0): k.lancet(cx + dx * 6, top - 16, 64 + dz * 6, f, 2, 10, GL, deep=1); continue
            [k.lancet(cx + dx * 6 + abs(dz) * q, Y + 17, 64 + dz * 6 + abs(dx) * q, f, 1, 8, GL) for q in (-2 - 0, 2)]; k.lancet(cx + dx * 6, Y + 29, 64 + dz * 6, f, 2, 7, GL); k.lancet(cx + dx * 6, top - 7 - 5, 64 + dz * 6, f, 2, 8, ('black', 'purple'))
        for a in (-1, 1):                                               # corner buttresses, stepped, with needles
            for b in (-1, 1):
                for (o, p, h) in ((7, 6, 34), (6, 7, 34), (7, 5, 30), (5, 7, 30), (8, 6, 20), (6, 8, 20)): [g.put(cx + a * o, Y + v, 64 + b * p, T.b if v % 9 == 8 else W.b) for v in range(-2, h)]; g.put(cx + a * o, Y + h, 64 + b * p, T.st(OPP[outward(a * o, b * p)]))
                k.pinnacle(cx + a * 6, 64 + b * 6, top + 1, 11); k.pinnacle(cx + a * 7, 64 + b * 7, top - 3, 6) if False else None
        for f, n, at in k.sides(cx - 7, 57, cx + 7, 71):
            for q in range(0, n + 1): x, z = at(q, 0); g.set(x, top + 1, z, T.b if q % 2 == 0 else T.wl)
        k.spire(cx, 64, 5, top + 1, 27 if s < 0 else 30, shape='oct', flare=.4, lucarne=True)
        k.arch(cx, Y, 70, 'south', 1, 6, 5, orders=2, pointed=True)
        for z in range(56, 66): [g.set(cx + q, Y + v, z, AIR) for q in (-1, 0, 1) for v in range(1, 6)]
    for x in range(C - 7, C + 8):                                       # between them
        for z in range(62, zf + 1):
            for v in range(0, 36): g.set(x, Y + v, z, '#floor' if v == 0 else W.b if z > zf - 3 or z == 62 and False else AIR)
    k.rose(C, Y + 24, zf, 'south', 5, ('magenta', 'purple', 'blue'))
    for q in range(-7, 8): g.set(C + q, Y + 16, zf + 1, T.up('north')); g.set(C + q, Y + 32, zf + 1, T.up('north')); g.set(C + q, Y + 17, zf + 1, T.wl if q % 2 else T.b)
    for q in range(-6, 7, 2): [g.set(C + q, Y + v, zf, AIR if v < 14 else T.b) for v in range(12, 15)] if abs(q) > 2 else None
    k.arch(C, Y, zf, 'south', 2, 8, 6, orders=3, pointed=True)
    for q in range(-2, 3):
        for z in range(58, zf + 1): [g.set(C + q, Y + v, z, AIR) for v in range(1, 9 - abs(q))]
    for i in range(12):                                                 # the gable over it
        for q in range(-7 + i * 7 // 11, 8 - i * 7 // 11): [g.set(C + q, Y + 36 + i, zf - o, T.b if abs(q) == 7 - i * 7 // 11 else W.b) for o in (0, 1)]
    k.pinnacle(C, zf, Y + 48, 5)
    # ------------------------------------------------------------------------------------ within
    for x in range(C - 6, C + 7):
        for z in range(20, 62):
            if g.get(x, Y, z): g.set(x, Y, z, 'polished_blackstone_bricks' if (x + z) % 2 else 'deepslate_tiles')
    for z in bays:
        for s in (-1, 1): [g.set(C + s * 6, Y + v, z, T.b) for v in range(1, HN - 6)]
        for q in range(-6, 7): c = HN - 1 - int((abs(q) / 6.5) ** 1.6 * 7); g.set(C + q, Y + c, z, T.b); g.put(C + q, Y + c + 1, z, T.b)
    k.carpet(C - 1, 25, C + 1, 66, Y + 1, 'purple_wool'); k.throne(C, Y, 23, 'south', 4, 3, cloth='purple_wool', back=8)
    for z in (44, 56): [g.set(C, Y + v, z, 'chain[axis=y,waterlogged=false]') for v in range(HN - 9, HN)]; [g.set(C + round(math.cos(a * math.pi / 4) * 2), Y + HN - 10, z + round(math.sin(a * math.pi / 4) * 2), 'polished_blackstone_brick_wall') or g.set(C + round(math.cos(a * math.pi / 4) * 2), Y + HN - 9, z + round(math.sin(a * math.pi / 4) * 2), 'soul_lantern[hanging=false,waterlogged=false]') for a in range(8)]; g.set(C, Y + HN - 10, z, 'polished_blackstone_bricks'); [g.set(C + a, Y + HN - 10, z + b, 'polished_blackstone_brick_wall') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for z in range(38, 58, 3): [g.set(C + s * q, Y + 1, z, 'dark_oak_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]') for s in (-1, 1) for q in (3, 4, 5)]
    for s in (-1, 1):
        for z in (30, 40, 52): g.set(C + s * 11, Y + 1, z, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]') if False else g.set(C + s * 11, Y + 12, z, 'soul_lantern[hanging=true,waterlogged=false]'); [g.set(C + s * 11, Y + v, z, 'chain[axis=y,waterlogged=false]') for v in range(13, HA)]
        k.chest(C + s * 20, Y + 1, tz - 2, 'west' if s > 0 else 'east'); k.chest(C + s * 5, Y + 1, 21, 'south'); k.shelves(C + s * 12, 44, C + s * 12, 50, Y + 1, 3)
    for z in (tz - 4, tz + 4):
        for s in (-1, 1): [g.set(C + s * o, Y + v, z + (1 if z > tz else -1) * 0, AIR) for o in range(9, 13) for v in range(1, 9)]


CASTLES = {'dark': dark}
