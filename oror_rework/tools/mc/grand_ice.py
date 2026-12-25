"""grand_ice.py (r114): the illagers' palace of ice: out of a frozen lake a stair in two arms sweeps up to a hall grown from one crystal, blades of ice leaning out from its foot, high needles about the highest, bridges between them, the dark rock it
froze on showing below."""
from granddark import *  # noqa: F401,F403

C = 50


def ice(P):
    k = Castle('keep', P, 101, work='lintel frieze blind', niche=(None, 'blue_ice'), frieze=('light_blue_glazed_terracotta chiseled_quartz_block', dict(lay='two')),
               wall=('packed_ice blue_ice', dict(foot=6)),
               crys=('packed_ice', dict()), deep=('blue_ice', dict(foot=0)),
               base=('dark_prismarine', dict()), rock=('snow_block cobbled_deepslate deepslate deepslate_tiles', dict(wild=True, base=.4, cloud=.9, foot=5, scale=4)),
               trim=('smooth_quartz diorite', dict()), roof=('prismarine_bricks', dict()),
               floor=('packed_ice', dict(foot=0)), beam=('blue_ice', dict()), glass=('light_blue_stained_glass', dict()),
               pave=('snow_block packed_ice', dict(lay='tile')))
    k.stains = ('blue', 'light_blue', 'magenta', 'cyan'); k.hangs = (6, 'cyan_wool', 'white_wool', 'sea_lantern')
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); k.ball = 'sea_lantern'; Y = 12
    # ------------------------------------------------------------------------------------ the lake, frozen; what stands up out of it
    L = lattice(33)
    for x in range(6, 95):
        for z in range(6, 97):
            d = math.hypot((x - C) / 44, (z - 51) / 45); n = float(L[x & 63, 3, z & 63])
            if d <= 1: g.set(x, 0, z, 'snow_block' if d > .955 else 'blue_ice' if float(L[(x // 3) & 63, 9, (z // 3) & 63]) < .3 else 'packed_ice'); k.floors[(x, z)] = 0; g.set(x, 1, z, 'snow[layers=%d]' % (1 + int(n * 3))) if d > .8 and n < .5 else None
    for z in range(70, 98):
        for q in range(-4, 5): g.set(C + q, 0, z, '#pave' if abs(q) < 4 else T.b); g.set(C + q, 1, z, AIR); k.floors[(C + q, z)] = 0
        if z % 7 == 0 and z > 76: [blade(k, C + s * 6, z, 0, 1.6, 9 + (z // 7 % 2) * 3, (s * .16, .05)) for s in (-1, 1)]
    # (the user: "なんか余白多すぎん") a garden on the ice: beds of small crystals within a kerb of snow, a white fir between them, lanterns under the ice
    for s in (-1, 1):
        for i, (a, b, r) in enumerate(((15, 78, 4), (27, 74, 5), (35, 62, 4), (37, 46, 4), (35, 31, 3))):
            x0, z0 = C + s * a, b
            for x in range(x0 - r - 1, x0 + r + 2):
                for z in range(z0 - r - 1, z0 + r + 2):
                    d = math.hypot(x - x0, z - z0)
                    if d <= r + .4: g.set(x, 0, z, 'sea_lantern' if (x + z) % 5 == 0 and r - 1.6 < d < r - .4 else 'snow_block'); g.set(x, 1, z, T.sb('bottom') if d > r - .6 else 'snow[layers=%d]' % (1 + (x * 3 + z) % 3))
            if i % 2 == 0: [blade(k, x0 + round(math.cos(q * 1.26 + i) * (r - 2.0)), z0 + round(math.sin(q * 1.26 + i) * (r - 2.0)), 1, 1.0, 4 + (q * 3 + i) % 5, (math.cos(q * 1.26 + i) * .15, math.sin(q * 1.26 + i) * .15)) for q in range(5)]; blade(k, x0, z0, 1, 1.5, 11 - i)
            else:
                for y in range(1, 11):                                  # the fir
                    w = 0 if y < 3 else max(0, (3.2 if y % 2 else 2.2) - (y - 3) * .3)
                    for dx in range(-3, 4):
                        for dz in range(-3, 4):
                            if 0 < math.hypot(dx, dz) <= w: g.set(x0 + dx, y, z0 + dz, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]'); g.set(x0 + dx, y + 1, z0 + dz, 'snow[layers=1]') if math.hypot(dx, dz) > w - 1 else None
                    g.set(x0, y, z0, 'spruce_log[axis=y]' if y < 10 else 'spruce_leaves[distance=1,persistent=true,waterlogged=false]')
                g.set(x0, 11, z0, 'sea_lantern')
    # the gate: two blades crossed, a curtain of spikes to either hand
    for s in (-1, 1):
        blade(k, C + s * 9, 88, 0, 4, 34, (-s * .10, 0), core=True); blade(k, C + s * 14, 87, 0, 3, 24, (s * .10, .05)); blade(k, C + s * 19, 86, 0, 2.6, 17, (s * .16, .08))
        for i in range(9): a = math.radians(66 - i * 17) ; x, z = C + s * math.cos(a) * 41, 51 + math.sin(a) * 41; blade(k, round(x), round(z), 0, 2.4 + (i % 3) * .6, 13 + (i * 7) % 11, (s * math.cos(a) * .2, math.sin(a) * .2)) if i else None
    for q in range(-7, 8):
        c = 13 - abs(q) * .8
        for z in (87, 88, 89):
            for v in range(int(c), 17 - abs(q) // 3): g.set(C + q, v, z, T.b if v == int(c) else W.b)
        if abs(q) < 7: k.g.set(C + q, 17 - abs(q) // 3, 88, T.sb())
    for q in range(-5, 6, 2): k.horn([(C + q, 12, 89), (C + q, 9 + abs(q) * .5, 89)], 'crys', .4, .3)
    for s in (-1, 1): wallrun(k, C + s * 24, C + s * 35, s)
    # ------------------------------------------------------------------------------------ the rock and the terrace on it
    k.crag(lambda x, z: 23.5 - math.hypot(x - C, (z - 38) * 1.04), Y, reach=8, top='#pave', seed=8, x0=14, x1=86, z0=8, z1=74, rough=1.6)
    for i in range(72):                                                 # its rail
        a = i * math.pi / 36; x, z = C + math.cos(a) * 23, 38 + math.sin(a) * 22
        if math.sin(a) > .92: continue
        g.set(x, Y + 1, z, T.b if i % 3 == 0 else 'diorite_wall'); g.set(x, Y + 2, z, T.sb()) if i % 3 == 0 else None
    # the stair: straight, then parted in two arms that turn back on themselves
    k.flight(C, 0, 73, 6, 'north', 4, role='trim', under='base')
    for x in range(C - 14, C + 15):
        for z in range(62, 68): g.set(x, 6, z, '#pave' if min(z - 62, 67 - z, x - C + 14, C + 14 - x) > 0 else T.b); [g.set(x, y, z, BS.b) for y in range(1, 6)]; [g.set(x, y, z, AIR) for y in range(7, 14)]; k.floors[(x, z)] = 6
    for s in (-1, 1):
        for i in range(6):
            for q in range(-2, 3):
                x, z = C + s * (10 + q), 61 - i; g.set(x, 7 + i, z, T.st('north') if abs(q) < 2 else T.b); [g.set(x, y, z, BS.b) for y in range(1, 7 + i)]; [g.set(x, y, z, AIR) for y in range(8 + i, 15 + i)]; g.set(x, 8 + i, z, T.b if i % 2 == 0 else T.sb()) if abs(q) == 2 else None
        for x in range(C - 14, C + 15): (g.set(x, 7, 67, T.b if x % 3 == 0 else 'diorite_wall') if abs(x - C) > 4 else None)
    for x in range(C - 13, C + 14):
        for z in range(52, 57): g.set(x, Y, z, '#pave'); [g.put(x, y, z, BS.b) for y in range(1, Y)] if z < 56 else None; [g.set(x, y, z, AIR) for y in range(Y + 1, Y + 7)]
    for x in range(C - 7, C + 8): [g.set(x, y, 56, T.b if y == Y else BS.b) for y in range(7, Y + 1)]; g.set(x, Y + 1, 56, T.b if x % 3 == 0 else 'diorite_wall')
    # ------------------------------------------------------------------------------------ the crystal
    palace(k, C, 34, Y, P)
    k.gate = dict(z=88, half=3, y=(1, 8), under=(90, 96), x=C); k.start = (C, 1, 97)
    for s in (-1, 1): stand(k, C + s * 24, 60, 0)
    return k


def stand(k, x, z, y):
    g = k.g; T = Mat('trim'); n = 5
    for v in range(1, n + 1):
        for a in range(-2, 3):
            for b in range(-2, 3): g.set(x + a, y + v, z + b, T.b if v == n else Mat('base').b) if max(abs(a), abs(b)) < 2 or v < 3 else None
    k.gunstand(x, y + n, z, 1)


def blade(k, cx, cz, y, r, h, lean=(0, 0), core=False, role='crys', sides=6, turn=None):
    """A crystal: six-sided, drawing in a little and then sharply to its point, one face bright, its edges pale."""
    g = k.g; tn = turn if turn is not None else (cx * 13 + cz * 7) % 60; n = sides; m = int(r + 2)
    for v in range(0, h + 1):
        t = v / h; q = r * (1 - t * .28) if t < .66 else r * .815 * (1 - (t - .66) / .34); ox, oz = lean[0] * v, lean[1] * v
        for dx in range(-m, m + 1):
            for dz in range(-m, m + 1):
                x, z = round(cx + ox) + dx, round(cz + oz) + dz; px, pz = x - cx - ox, z - cz - oz; a = (math.degrees(math.atan2(pz, px)) + tn) % (360 / n) - 180 / n; d = math.hypot(px, pz) * math.cos(math.radians(a)) / math.cos(math.radians(0)); face = int(((math.degrees(math.atan2(pz, px)) + tn) % 360) // (360 / n))
                if d <= q * .9 + .25: g.set(x, y + v, z, 'sea_lantern' if core and d < .6 and v % 9 == 4 else ('snow_block', 'packed_ice', 'packed_ice', 'blue_ice', 'blue_ice', 'packed_ice')[face % 6] if abs(a) < 180 / n - 9 or r < 2 else 'snow_block')


def wallrun(k, xa, xb, s): pass


def palace(k, cx, cz, Y, P):
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); D = metric('oct'); R0 = 13; H = 20
    # the hall: eight sides, ribs of white, tall panes with light behind
    for v in range(0, H + 1):
        for dx in range(-R0 - 1, R0 + 2):
            for dz in range(-R0 - 1, R0 + 2):
                d = D(dx, dz)
                if d <= R0 + .32: g.set(cx + dx, Y + v, cz + dz, ('#floor' if v in (0, H) else AIR) if d <= R0 - 1.8 else T.b if v in (0, 1, H) else W.b)
                elif d <= R0 + 1.32 and v in (0, 1, H, H - 1): g.set(cx + dx, Y + v, cz + dz, T.b if v == 0 else T.st(OPP[outward(dx, dz)]) if v == 1 else T.b if v == H else T.up(OPP[outward(dx, dz)]) if (dx + dz) % 2 else None)
    for i in range(16):
        an = i * 22.5; a = math.radians(an); q = R0 + 1
        while D(math.cos(a) * q, math.sin(a) * q) > R0 + .1: q -= .2
        x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q); f = outward(math.cos(a), math.sin(a)); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
        if i % 2 == 0 and i != 4:
            for q in (-2, -1, 0, 1, 2):
                for v in range(3, 17 - abs(q) * 2):
                    X, Z = x + sx * q, z + sz * q
                    if not g.empty(X, Y + v, Z): g.set(X, Y + v, Z, AIR)
                    g.set(X - dx, Y + v, Z - dz, 'light_blue_stained_glass' if (v + q) % 5 else 'white_stained_glass' if v % 2 else 'cyan_stained_glass')
        elif i % 2: k.horn([(x + dx, Y, z + dz), (x + dx * 1.2, Y + 12, z + dz * 1.2), (x + dx * 2.6, Y + 22, z + dz * 2.6), (x + dx * 3.4, Y + 31 + (i % 4) * 2, z + dz * 3.4)], 'trim', 1.0, .4)
    # one within another it goes up: drum on drum, each with its ring of blades
    y, r = Y + H, 10
    for j, (r, h) in enumerate(((9.5, 11), (7.2, 11), (5.2, 12))):
        k.tower(cx, cz, r, y + 1, y + h, shape='oct', belts=(), head=0, headh=0, foot=0, footh=0, win=0, roof=None, crown=False, floors=())
        for i in range(8):
            k.slot(cx, cz, r, y + 4, h - 6, i * 45, D, 'light_blue_stained_glass', T, deep=r >= 5)
            a = math.radians(i * 45 + 22.5); blade(k, round(cx + math.cos(a) * (r + 1.6)), round(cz + math.sin(a) * (r + 1.6)), y - 2, 1.9 - j * .25, h + 9 - j, (math.cos(a) * (.13 - j * .02), math.sin(a) * (.13 - j * .02)))
        for dx in range(-12, 13):
            for dz in range(-12, 13):
                d = D(dx, dz)
                if d <= r + .32: g.set(cx + dx, y + h, cz + dz, T.b if d > r - 1.2 else '#floor')
                elif d <= r + 1.32: g.put(cx + dx, y + h, cz + dz, T.up(OPP[outward(dx, dz)]))
        y += h
    blade(k, cx, cz, y, 4.6, 34, core=True, turn=30)                     # and the highest needle
    for i in range(6): a = i * math.pi / 3; blade(k, round(cx + math.cos(a) * 4.4), round(cz + math.sin(a) * 4.4), y - 1, 1.7, 14 + (i % 2) * 5, (math.cos(a) * .1, math.sin(a) * .1))
    # four lesser towers, bridges to them
    for x, z, h, rf in ((cx - 21, cz + 6, 30, 22), (cx + 21, cz + 6, 34, 24), (cx - 15, cz - 14, 26, 20), (cx + 15, cz - 14, 28, 21)):
        k.tower(x, z, 4, Y - 9, Y + h, shape='oct', belts=(16, 27), head=1, headh=5, foot=1.6, footh=8, win=7, n=4, a0=0, roof=None, crown=False, floors=(9, 16, 23, 30), glass='light_blue_stained_glass'); blade(k, x, z, Y + h + 1, 4.2, rf, core=True)
        for i in range(8): a = math.radians(i * 45 + 22.5); blade(k, round(x + math.cos(a) * 5), round(z + math.sin(a) * 5), Y + h - 3, 1.2, 9, (math.cos(a) * .16, math.sin(a) * .16))
        n = int(math.dist((x, z), (cx, cz)) - 15)
        ux, uz = (cx - x) / math.dist((x, z), (cx, cz)), (cz - z) / math.dist((x, z), (cx, cz)); L = math.dist((x, z), (cx, cz))
        for t in range(40, int(L * 10) - 118):                           # the bridge: a bow of ice, its rail
            u = t / 10; bx, bz = x + ux * u, z + uz * u; e = (u - 4) / max(1, L - 16); yy = Y + 16 + math.sin(min(1, max(0, e)) * math.pi) * 1.5
            for w in (-2, -1, 0, 1, 2): px, pz = bx - uz * w, bz + ux * w; g.put(px, round(yy), pz, T.b) if abs(w) < 2 or True else None; (g.put(px, round(yy) + 1, pz, 'diorite_wall') if abs(w) == 2 else None)
        k.arch(x, Y, z + (4 if z < cz else 4), 'south', 0, 3, 3)
    # the way in
    k.arch(cx, Y, cz + R0, 'south', 2, 9, 4, orders=2, pointed=True)
    for q in range(-2, 3):
        for z in range(cz + R0 - 4, cz + R0 + 5): [g.set(cx + q, Y + v, z, AIR) for v in range(1, 9 - abs(q))]
    for s in (-1, 1): blade(k, cx + s * 6, cz + R0 + 3, Y, 1.6, 14, (s * .1, .06))
    # within: a floor like a snowflake, the throne among blades, light in the ice
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            d = math.hypot(dx, dz)
            if D(dx, dz) <= 11.2: a = (math.degrees(math.atan2(dz, dx)) + 30) % 60 - 30; arm = abs(math.radians(a)) * d < .7 or abs(abs(a) - 30) < 0 or (d > 4 and abs(abs(math.radians(a)) * d - (d % 4) * .9) < .5); g.set(cx + dx, Y, cz + dz, 'snow_block' if arm else 'blue_ice' if d < 3 or int(d) % 5 == 0 else 'packed_ice')
    k.throne(cx, Y, cz - 7, 'south', 3, 3, cloth='light_blue_wool', gold='sea_lantern', back=6); k.carpet(cx - 1, cz - 2, cx + 1, cz + 15, Y + 1, 'light_blue_wool')
    for s in (-1, 1):
        blade(k, cx + s * 4, cz - 9, Y + 1, 1.2, 9, (s * .1, 0)); blade(k, cx + s * 6, cz - 8, Y + 1, 1.0, 6, (s * .16, 0)); k.chest(cx + s * 8, Y + 1, cz - 6, 'south'); k.pillars([(cx + s * 7, cz + 4), (cx + s * 7, cz - 2)], Y + 1, Y + H - 1); k.bed(cx + s * 9, Y + 1, cz + 2, 'north')
    for i in range(10): a = i * math.pi / 5; [g.set(cx + round(math.cos(a) * 3), Y + H - 1 - v, cz + round(math.sin(a) * 3), 'packed_ice' if v else 'sea_lantern') for v in range(0, 2 + i % 3)]
    k.chandelier(cx, Y + H - 1, cz, 4, 1); k.wind(cx + 8, cz + 6, Y, Y + H); [g.set(cx + 8 - o, Y + H + v, cz + 6 - round(o * .75) + w, AIR) for o in range(1, 6) for v in (1, 2, 3) for w in (0, 1)]; k.chest(cx, Y + H + 1, cz - 5, 'south'); k.chest(cx + 1, Y + H + 1, cz - 5, 'south')


CASTLES = {'dark_ice': ice}
