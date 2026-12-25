"""grand_wa.py (r114): the East's castle after Himeji: over a moat a wall of stone in the curve of a fan, the great gate, two yards one above the other with pines and cherry trees, and on the third foot the keep of five roofs with three lesser
ones about it, joined by galleries."""
from grandeast import *  # noqa: F401,F403
import grandparts  # noqa: F401

C = 50


def wa(P):
    k = Castle('keep', P, 21, work='bracket lintel blind', bracket='wood', frame='wood', niche=('dark_oak_fence', None),
               wall=('smooth_quartz calcite', dict(eave=1)),
               base=('polished_andesite andesite stone', dict(vary=.55)),
               trim=('polished_deepslate', dict()),
               quoin=('smooth_stone polished_andesite', dict()),
               roof=('deepslate_tiles polished_deepslate', dict(course=3)),
               wood=('dark_oak_planks', dict()), beam=('dark_oak_planks', dict()), floor=('spruce_planks', dict(foot=0)), glass=('white_stained_glass_pane', dict()),
               pave=('light_gray_concrete_powder smooth_stone', dict(lay='tile')))
    g = k.g; W, T, BS, R, D = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'), Mat('wood'); A, B2, K = 5, 13, 22    # the lower yard, the upper one, the keep's foot
    # ------------------------------------------------------------------------------------ the moat and its bridge
    for x in range(6, 95):
        for z in range(91, 99):
            e = x in (6, 94) or z == 98; g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0
            if e and z == 98 and abs(x - C) > 4: g.set(x, 1, z, 'andesite_wall')
    # ------------------------------------------------------------------------------------ the first foot: the lower yard
    k.ishi(10, 12, 90, 86, 0, A, 4, corner='quoin')
    for z in range(81, 100):                                            # the bridge comes in level, then up through the gate
        for q in range(-4, 5):
            y = 1 if z >= 92 else 1
            if z <= 91:
                for h in range(1, A + 9): g.set(C + q, h, z, AIR) if abs(q) < 4 else None
                g.set(C + q, 0, z, '#pave') if abs(q) < 4 else None
            elif abs(q) < 4: g.set(C + q, 0, z, D.b); g.set(C + q, 1, z, 'dark_oak_fence') if abs(q) == 3 else None; g.set(C + q, 2, z, 'dark_oak_slab[type=bottom,waterlogged=false]') if abs(q) == 3 and z % 3 == 0 else None
            k.floors[(C + q, z)] = 0
    for s in (-1, 1): k.ishi(C + s * 4 - (4 if s < 0 else 0), 80, C + s * 4 + (4 if s > 0 else 0), 91, 0, 8, 2, corner='quoin', sides='s' + ('w' if s < 0 else 'e'))
    # the gate: heavy doors standing open under a long turret
    for q in range(-3, 4):
        for z in (84, 87): g.set(C + q, 7, z, D.b); g.set(C + q, 8, z, D.b)
    for q in (-3, 3):
        for z in range(83, 90):
            for h in range(1, 9): g.set(C + q, h, z, D.b if z in (84, 87) else BS.b)
        for z in (88, 89):
            for h in range(1, 7): g.set(C + q - (1 if q > 0 else -1), h, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % ('west' if q > 0 else 'east'))
    yy = 8
    k.storey(C - 10, 82, C + 10, 90, yy, 5, 2, 2, 5); ry = k.sweep(C - 10, 82, C + 10, 90, yy + 5, 3, curl=1.6, gable='x')
    k.hafu(C, yy + 6, 92, 'south', 4, 5, kara=True); shachi(k, C - 8, ry + 1, 86, -1); shachi(k, C + 8, ry + 1, 86, 1)
    # within the gate a stair up to the lower yard
    k.flight(C, 0, 80, A, 'north', 3, role='quoin'); [g.set(C + q, y, z, AIR) for q in range(-3, 4) for z in range(72, 77) for y in range(A + 1, A + 6)]
    # walls along the edge, turrets at the corners
    k.dobei(11, 86, C - 11, 86, A, 'south'); k.dobei(C + 11, 86, 89, 86, A, 'south'); k.dobei(10, 13, 10, 85, A, 'west'); k.dobei(90, 85, 90, 13, A, 'east')
    yagura(k, 15, 80, 5, 4, A, 3); yagura(k, 85, 80, 5, 4, A, 2); yagura(k, 86, 52, 3, 4, A, 2)
    # ------------------------------------------------------------------------------------ the lower yard
    k.lawn(24, 66, 42, 76, A, hedge=False, ground='moss_block', dens=.05); k.lawn(58, 62, 80, 76, A, hedge=False, ground='moss_block', dens=.05)
    pond(k, 68, 69, A)
    for x, z, h, r in ((27, 71, 7, 5), (76, 66, 8, 5), (60, 74, 6, 4), (17, 66, 7, 4)): k.tree(x, z, A, 'pine', h, r)
    for x, z in ((36, 73), (80, 74), (62, 64), (20, 58)): k.tree(x, z, A, 'cherry', 6, 4)
    for x, z in ((44, 74), (56, 74), (44, 66), (56, 66), (44, 58)): toro(k, x, z, A)
    storehouse(k, 14, 58, A); stage(k, 82, 67, A)
    # ------------------------------------------------------------------------------------ the second foot: the upper yard; its stair turns
    k.ishi(14, 14, 86, 52, A, B2, 4, corner='quoin')
    k.flight(66, A, 60, B2 - A, 'north', 3, role='quoin')
    for q in range(-3, 4):
        for z in range(48, 53): [g.set(66 + q, y, z, AIR) for y in range(B2 + 1, B2 + 7)]
    for s in (-1, 1):                                                   # its gate
        for h in range(1, 7): g.set(66 + s * 3, B2 + h, 51, D.b); g.set(66 + s * 4, B2 + h, 51, D.b)
    for q in range(-5, 6): g.set(66 + q, B2 + 6, 51, D.b); g.set(66 + q, B2 + 7, 51, D.b)
    k.sweep(61, 50, 71, 52, B2 + 7, 2, curl=1., gable='x', reach=4)
    k.dobei(15, 52, 60, 52, B2, 'south'); k.dobei(72, 52, 85, 52, B2, 'south'); k.dobei(14, 15, 14, 51, B2, 'west'); k.dobei(86, 51, 86, 15, B2, 'east'); k.dobei(15, 14, 85, 14, B2, 'north')
    goten(k, 62, 20, B2, P)
    for x, z in ((58, 46), (76, 46), (80, 40)): k.tree(x, z, B2, 'cherry', 6, 4)
    k.tree(54, 40, B2, 'pine', 7, 4)
    for x, z in ((62, 46), (70, 46)): toro(k, x, z, B2)
    # ------------------------------------------------------------------------------------ the third: the keep and its three companions
    k.ishi(18, 18, 50, 46, B2, K, 4, corner='quoin', top='#pave')
    k.flight(55, B2, 30, K - B2, 'west', 2, role='quoin'); [g.set(x, y, 30 + q, AIR) for x in range(45, 48) for q in range(-2, 3) for y in range(K + 1, K + 6)]
    tenshu(k, 28, 29, K, P)
    small(k, 45, 21, 4, 4, K, 3); small(k, 45, 41, 4, 4, K, 3); small(k, 22, 43, 4, 3, K, 2)
    for x0, z0, x1, z1 in ((26, 40, 41, 44), (43, 25, 47, 27), (43, 33, 47, 37)):   # galleries from one to the next
        t = k.storey(x0, z0, x1, z1, K, 5, 2, 2, 4, blind=''); k.sweep(x0, z0, x1, z1, t, 2, curl=.8, reach=4)
    for x in (41, 26): [g.set(x, K + h, z, AIR) for h in (1, 2, 3) for z in (42, 43)]
    for z in (25, 27, 33, 37): [g.set(45, K + h, z, AIR) for h in (1, 2, 3)]
    k.arch(44, K, 40, 'west', 0, 3, 2)
    k.gate = dict(z=86, half=2, y=(1, 6), under=(88, 93), x=C); k.start = (C, 1, 99)
    k.gunstand(26, A, 83); k.gunstand(74, A, 83); k.gunstand(18, B2, 49); k.gunstand(82, B2, 49)
    k.tree(37, 64, 5, 'cherry', 9, 6)
    return k


def shachi(k, x, y, z, s):
    """The gilded fish on the ridge's end, tail up."""
    g = k.g; g.set(x, y, z, 'gold_block'); g.set(x, y + 1, z, 'gold_block'); g.set(x + s, y + 2, z, 'gold_block') if False else g.set(x, y + 2, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def yagura(k, cx, cz, a, b, y, n):
    """A corner turret on its own low foot: n floors, each a little less than the one below."""
    k.ishi(cx - a - 1, cz - b - 1, cx + a + 1, cz + b + 1, y, y + 3, 1, corner='quoin'); y += 3
    for i in range(n):
        p, q = a - i, b - i; t = k.storey(cx - p, cz - q, cx + p, cz + q, y, 5 if i == 0 else 4, 1, 2, 4)
        if i < n - 1:
            k.sweep(cx - p, cz - q, cx + p, cz + q, t, 2, curl=.8, top=3, reach=5); y = t + 2
            for f, (dx, dz) in DIRS.items(): k.hafu(cx + dx * (p + 1), t + 1, cz + dz * (q + 1), f, 2, 3) if i == 0 and min(a, b) > 3 else None
            for u, w in [(u, w) for u in range(-p, p + 1) for w in range(-q, q + 1) if max(abs(u) - p, abs(w) - q) == 0] if i == n - 2 else []: g_ = k.g; g_.put(cx + u, y, cz + w, 'mangrove_slab[type=top,waterlogged=false]'); g_.put(cx + u, y + 1, cz + w, 'mangrove_fence')      # a red rail about the topmost floor
        else: r = k.sweep(cx - p, cz - q, cx + p, cz + q, t, 2, curl=1., gable='x' if a >= b else 'z', reach=5); shachi(k, cx - p + 3, r + 1, cz, -1); shachi(k, cx + p - 3, r + 1, cz, 1)
    return r


def small(k, cx, cz, a, b, y, n):
    r = 0
    for i in range(n):
        p, q = a - (i > 1), b - (i > 1); t = k.storey(cx - p, cz - q, cx + p, cz + q, y, 5, 2 if i == 0 else 1, 2, 4)
        if i < n - 1: k.sweep(cx - p, cz - q, cx + p, cz + q, t, 2, curl=.8, top=2 + (i == 1), reach=5); y = t + 2
        else: r = k.sweep(cx - p, cz - q, cx + p, cz + q, t, 2, curl=1., gable='x' if cz < 30 else 'z', reach=5)
    return r


def tenshu(k, cx, cz, y, P):
    """The keep: five roofs, on them gables by turns, the floors of straw mats, a stair through all of them, the lord's seat below and the treasure on top."""
    g = k.g; dims = ((10, 9), (9, 8), (8, 7), (6, 5), (5, 4)); hs = (8, 7, 7, 6, 6); Y = y; fl = []
    for i, ((a, b), h) in enumerate(zip(dims, hs)):
        t = k.storey(cx - a, cz - b, cx + a, cz + b, Y, h, 2 if i == 0 else 1, 2 if i else 3, 5 if i < 3 else 4, floor='bamboo_mosaic'); fl.append(Y)
        if i < 4:
            na = dims[i + 1][0]; ov = 3 if i < 2 else 2; k.sweep(cx - a, cz - b, cx + a, cz + b, t, ov, curl=1.1, top=ov + a - na, reach=6, rise=.6)
            for f, (dx, dz) in DIRS.items():
                if i in (0, 2) and dx == 0: k.hafu(cx, t + 1, cz + dz * (b + 1), f, 4 if i == 0 else 3, 4)
                if i == 1 and dz == 0: k.hafu(cx + dx * (a + 1), t + 1, cz, f, 4, 4)
                if i == 1 and dx == 0: [k.hafu(cx + s * 5, t + 1, cz + dz * (b + 1), f, 2, 3) for s in (-1, 1)]
                if i == 3 and dx == 0: k.hafu(cx, t + 1, cz + dz * (b + 1), f, 3, 3, kara=True)
            Y = t + 2
        else:
            r = k.sweep(cx - a, cz - b, cx + a, cz + b, t, 3, curl=1.4, gable='x', reach=7, rise=.62)
            for s in (-1, 1): shachi(k, cx + s * (a - 2), r + 1, cz, s)
            for q in range(-a - 1, a + 2):                              # a gallery round the topmost floor
                for w in range(-b - 1, b + 2):
                    if abs(q) == a + 1 or abs(w) == b + 1: g.set(cx + q, Y, cz + w, Mat('wood').sb('top')); g.set(cx + q, Y + 1, cz + w, 'mangrove_fence')
    for i in range(4):                                                  # stairs, now along one wall, now along the other
        n = fl[i + 1] - fl[i]; a, b = dims[i + 1]; w = -1 if i % 2 else 1
        for q in range(n - hs[i] + 1): [g.set(cx + u, fl[i] + hs[i] + q, cz + v, AIR) for u in range(-a + 1, a) for v in range(-b + 1, b)] if q and fl[i] + hs[i] + q < fl[i + 1] else None
        k.climb(cx - w * (n // 2), fl[i], cz + w * (b - 2) - (1 if w > 0 else 0), n, 'east' if w > 0 else 'west')
    k.throne(cx, y, cz - 6, 'south', 2, 2, cloth='red_wool'); k.carpet(cx - 1, cz - 2, cx + 1, cz + 8, y + 1, 'red_wool')
    for q in (-1, 0, 1):
        for h in (1, 2, 3, 4): g.set(cx + 9, y + h, cz + 1 + q, AIR) if False else None
    for h in (1, 2, 3, 4): [g.set(cx + 10, y + h, cz + q, AIR) for q in (0, 1, 2)]      # the way in, from the head of the stair
    for s in (-1, 1):
        for z in (cz - 3, cz + 3): [g.set(cx + s * 6, y + h, z, '#wood') for h in range(1, 7)]; g.set(cx + s * 6, y + 4, z + 1, 'lantern[hanging=false,waterlogged=false]') if False else None
        g.set(cx + s * 3, y + 6, cz + 2, lantern(P['lamp'], True)); g.set(cx + s * 4, y + 1, cz - 7, 'armor_stand') if False else None
    for i in (1, 2, 3): [g.set(cx + s * 3, fl[i] + hs[i] - 1, cz, lantern(P['lamp'], True)) for s in (-1, 1)]; k.chest(cx - dims[i][0] + 1, fl[i] + 1, cz, 'east'); k.shelves(cx - 2, cz - dims[i][1] + 1, cx + 2, cz - dims[i][1] + 1, fl[i] + 1, 2)
    k.chest(cx - 1, fl[4] + 1, cz - 3); k.chest(cx + 1, fl[4] + 1, cz - 3); g.set(cx, fl[4] + 1, cz - 3, 'gold_block'); g.set(cx, fl[4] + 5, cz, lantern(P['lamp'], True))


def goten(k, x0, z0, y, P):
    """The palace on the upper yard: a broad low house under a great roof, paper doors, mats, a verandah."""
    g = k.g; x1, z1 = x0 + 19, z0 + 15; D = Mat('wood')
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 2, z1 + 3): g.set(x, y, z, 'andesite'); g.set(x, y + 1, z, D.sb('top') if x in (x0 - 2, x1 + 2) or z in (z0 - 2, z1 + 2) or min(x - x0, x1 - x, z - z0, z1 - z) < 0 else 'bamboo_mosaic')
    t = k.storey(x0, z0, x1, z1, y + 1, 5, 1, 0, 4, floor='bamboo_mosaic', posts=True, loops=False)
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(2, n - 1):
            if q % 4: [g.set(at(q, 0)[0], y + 1 + h, at(q, 0)[1], 'white_stained_glass_pane') for h in (1, 2, 3)]
    for q in (-1, 0, 1): [g.set((x0 + x1) // 2 + q, y + 1 + h, z1, AIR) for h in (1, 2, 3)]
    g.set((x0 + x1) // 2, y + 1, z1 + 3, D.st('north')); [g.set((x0 + x1) // 2 + q, y + 1, z1 + 3, D.st('north')) for q in (-1, 1)]
    r = k.sweep(x0, z0, x1, z1, t, 4, curl=1.6, gable='x', reach=7); k.hafu((x0 + x1) // 2, t + 1, z1 + 3, 'south', 4, 5, kara=True); shachi(k, x0 + 3, r + 1, (z0 + z1) // 2, -1); shachi(k, x1 - 3, r + 1, (z0 + z1) // 2, 1)
    for x in range(x0 + 5, x1, 5):
        for z in (z0 + 5, z0 + 10): [g.set(x, y + 1 + h, z, D.b) for h in range(1, 5)]
    for x in (x0 + 3, x0 + 8, x0 + 13): k.bed(x, y + 2, z0 + 2, 'north'); k.chest(x + 1, y + 2, z0 + 1)
    k.table(x0 + 8, z0 + 8, x0 + 11, z0 + 8, y + 2)
    for x in (x0 + 4, x0 + 10, x0 + 16): g.set(x, t - 1, z0 + 8, lantern(P['lamp'], True))


def pond(k, cx, cz, y):
    g = k.g
    for dx in range(-7, 8):
        for dz in range(-5, 6):
            d = (dx / 6.6) ** 2 + (dz / 4.6) ** 2 + .16 * math.sin(dx * 1.1) + .13 * math.cos(dz * 1.7)
            if d < .82: g.set(cx + dx, y, cz + dz, 'water[level=0]'); g.set(cx + dx, y + 1, cz + dz, 'lily_pad' if (dx * 7 + dz * 3) % 11 == 0 else AIR)
            elif d < 1.15: g.set(cx + dx, y, cz + dz, ('andesite', 'stone', 'mossy_cobblestone')[(dx * 3 + dz) % 3]); g.set(cx + dx, y + 1, cz + dz, ('andesite_slab[type=bottom,waterlogged=false]' if (dx + dz) % 3 == 0 else AIR))
    for q in range(-5, 6):                                              # a red bow over it
        h = 1 + (1 if abs(q) < 4 else 0) + (1 if abs(q) < 2 else 0)
        for s in (-1, 0, 1): g.set(cx + 1 + s, y + h - (1 if abs(q) == 5 else 0) + 0, cz + q, 'mangrove_slab[type=bottom,waterlogged=false]' if abs(q) in (3, 5, 1) and False else 'mangrove_planks')
        for s in (-1, 1): g.set(cx + 1 + s * 2, y + h + 0, cz + q, 'mangrove_planks'); g.set(cx + 1 + s * 2, y + h + 1, cz + q, 'mangrove_fence')


def toro(k, x, z, y):
    g = k.g; g.set(x, y + 1, z, 'polished_andesite'); g.set(x, y + 2, z, 'andesite_wall'); g.set(x, y + 3, z, lantern(k.P['lamp'])); g.set(x, y + 4, z, 'smooth_stone_slab[type=top,waterlogged=false]') if False else None


def stage(k, cx, cz, y):
    """The noh stage over against the pond: a floor of cypress on stones, four posts, an old pine painted on the back wall, a roof of its own, the bridge the players come by."""
    g = k.g; D = Mat('wood')
    for a in range(-3, 4):
        for b in range(-3, 4):
            g.set(cx + a, y, cz + b, 'gravel'); g.set(cx + a, y + 1, cz + b, 'bamboo_mosaic' if max(abs(a), abs(b)) < 3 else D.sb('top')); [g.set(cx + a, y + v, cz + b, AIR) for v in range(2, 7)]
    for a in (-3, 3):
        for b in (-3, 3): [g.set(cx + a, y + v, cz + b, 'stripped_spruce_log[axis=y]') for v in range(1, 6)]
    for b in range(-2, 3):
        for v in range(2, 6): g.set(cx + 3, y + v, cz + b, 'green_terracotta' if (b, v) in ((0, 4), (-1, 4), (1, 4), (0, 5), (-2, 3), (2, 3), (1, 3)) else 'brown_terracotta' if b == 0 and v < 4 else 'birch_planks')
    for a in range(-3, 4):
        for b in range(-3, 4): g.put(cx + a, y + 6, cz + b, D.b if max(abs(a), abs(b)) == 3 else 'spruce_planks')
    r = k.sweep(cx - 3, cz - 3, cx + 3, cz + 3, y + 6, 2, curl=1., gable='x', reach=5); k.hafu(cx - 4, y + 7, cz, 'west', 2, 3)
    g.set(cx, y + 5, cz, lantern(k.P['lamp'], True))
    for b in range(4, 8):
        for a in (1, 2): g.put(cx + a, y + 1, cz + b, D.sb('top')) if g.empty(cx + a, y + 1, cz + b) else None
    for s in (-1, 1): g.put(cx - 4, y + 1, cz + s, D.st('east'))


def storehouse(k, x0, z0, y):
    g = k.g; k.ishi(x0 - 1, z0 - 1, x0 + 7, z0 + 6, y, y + 1, 0, corner='quoin'); t = k.storey(x0, z0, x0 + 6, z0 + 5, y + 1, 6, 2, 1, 6, loops=False); k.sweep(x0, z0, x0 + 6, z0 + 5, t, 1, curl=.4, gable='x', reach=3)
    for h in (2, 3): [g.set(x0 + 6 + o, y + h, z0 + 3, AIR) for o in (0, 1, 2)]
    g.set(x0 + 8, y + 1, z0 + 3, '#quoin|st|west|bottom') if False else None
    for q in range(1, 5): g.set(x0 + 1, y + 2, z0 + q, BARREL[0], BARREL[1])


BARREL = ('barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
CASTLES = {'folk_wa': wa}
