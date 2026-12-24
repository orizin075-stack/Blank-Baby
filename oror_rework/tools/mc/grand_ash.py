"""grand_ash.py (r114): the illagers' forge in the wastes: a black mountain cut into steps with fire running down its channels, on it a tower like a clenched claw with a crown of flame; four pylons with horns, chains from them to the tower,
furnaces with their stacks, a gate that is a beast's open mouth."""
from granddark import *  # noqa: F401,F403

C = 50


def ash(P):
    k = Castle('keep', P, 91,
               wall=('smooth_basalt cobbled_deepslate deepslate_tiles blackstone polished_blackstone_bricks polished_blackstone_bricks', dict(base=.45, cloud=.7, foot=8, eave=.25, scale=6)),
               base=('smooth_basalt blackstone polished_blackstone_bricks blackstone', dict(base=.35, cloud=.8, foot=8, scale=4)), rock=('smooth_basalt basalt[axis=y] blackstone blackstone polished_blackstone', dict(base=.35, cloud=1., foot=5, scale=4)),
               trim=('red_nether_bricks nether_bricks nether_bricks nether_bricks polished_blackstone', dict(base=.5, cloud=.62, foot=0, eave=.1, scale=7)), horn=('bone_block[axis=y] smooth_sandstone terracotta brown_terracotta', dict(base=.1, cloud=.4, foot=0, scale=3)),
               roof=('red_nether_bricks nether_bricks polished_blackstone_bricks', dict(base=.35, cloud=.8, foot=0, scale=5)), fire=('shroomlight magma_block magma_block', dict(base=.45, cloud=1.2, foot=0, scale=1.7, eave=0)),
               floor=('polished_blackstone', dict(foot=0)), beam=('mangrove_planks', dict()), glass=('orange_stained_glass_pane', dict()),
               pave=('smooth_basalt cobbled_deepslate blackstone polished_blackstone_bricks', dict(base=.4, cloud=1., foot=0, scale=4)))
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); k.ball = 'shroomlight'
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
    # ------------------------------------------------------------------------------------ the gate: a beast's mouth
    H = 13
    for x in range(12, 89):                                             # the wall, leaning in, with claws along its top
        for z in range(76, 86):
            q = z - 76
            if abs(x - C) > 38 - max(0, z - 80): continue
            for y in range(1, H + 1):
                a, b = (y // 6), 9 - (y // 3)
                if a <= q <= b: g.set(x, y, z, '#pave' if y == H and a < q < b else T.b if y == H else BS.b if y < 4 else W.b)
        if abs(x - C) <= 36 and x % 6 == 2 and abs(x - C) > 8: k.horn([(x, H - 2, 83), (x, H + 2, 86), (x, H + 7, 83)], 'trim', 1.0, .3); [g.set(x, y, 86 - (y // 4), T.b) for y in range(1, H - 1)]
        elif x % 6 == 5 and abs(x - C) > 8: [g.set(x, y, 85 - y // 3 - 0, '#fire' if 4 < y < 9 else None) for y in range(4, 10)]
    maw(k, C, 84, H)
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
    for x, z in ((26, 26), (74, 26), (26, 58), (74, 58)):
        t = max((q for q in range(0, 30) if not g.empty(x, q, z)), default=0)
        for i in range(5): a = i * 1.3; k.horn([(x, t - 1, z), (x + math.cos(a) * 2, t + 3, z + math.sin(a) * 2), (x + math.cos(a) * 1.4, t + 6 + i % 3 * 2, z + math.sin(a) * 1.4)], 'rock', 1.1, .3)
    k.gate = dict(z=82, half=2, y=(1, 7), under=(86, 93), x=C); k.start = (C, 1, 98)
    k.gunstand(28, H, 80, 1); k.gunstand(72, H, 80, 1)
    return k


def maw(k, cx, z, H):
    """Brow, eyes of fire, a jaw of bone; one walks in between the teeth."""
    g = k.g; W, T = Mat('wall'), Mat('trim')
    for x in range(cx - 11, cx + 12):
        for zz in range(z - 8, z + 5):
            for y in range(1, 25):
                a = abs(x - cx); t = 11 - max(0, y - 13) * .55 - max(0, 5 - y) * .0; f = z + 3 - max(0, a - 5) * .55 - max(0, y - 11) * .32
                if a <= t and zz <= f: g.set(x, y, zz, W.b)
    for x in range(cx - 4, cx + 5):                                     # the throat
        for zz in range(z - 9, z + 6):
            for y in range(1, 11):
                a = abs(x - cx)
                if a <= 3 and y <= 9 - a * .7 or a == 4 and y < 5 and False: g.set(x, y, zz, AIR)
        for zz in range(z - 9, z + 6): g.set(x, 0, zz, '#pave')
    for a in (-4, 4): [g.set(cx + a, y, zz, T.b if y < 8 else W.b) for y in range(1, 9) for zz in range(z - 8, z + 3)]; [g.set(cx + a, y, zz, '#fire') for y in (3, 4) for zz in range(z - 6, z + 1, 3)]
    for i, a in enumerate((-3, -2, -1, 1, 2, 3)):                        # teeth above, tusks below
        n = 3 if abs(a) == 3 else 2 if abs(a) == 2 else 1; y0 = int(9 - abs(a) * .7); [g.set(cx + a, y0 - q, z + 3, '#horn' if q < n else 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]' if False else '#horn') for q in range(n)]
    for s in (-1, 1):
        k.horn([(cx + s * 5, 1, z + 4), (cx + s * 6, 5, z + 7), (cx + s * 4, 9, z + 6)], 'horn', 1.0, .3)
        k.horn([(cx + s * 8, 17, z), (cx + s * 16, 20, z + 3), (cx + s * 18, 30, z + 1), (cx + s * 12, 36, z - 1)], 'horn', 2.1, .4)
        for q in range(3, 8):                                           # an eye under a slanting brow
            for v in range(0, 3): g.set(cx + s * q, 13 + v + (q - 3) // 2, z + 3 - max(0, 13 + v - 11) * .32 - max(0, q - 5) * .5 + .0, '#fire' if v < 2 and 3 < q < 7 or v == 1 else T.b)
            [g.set(cx + s * q, 16 + (q - 3) // 2 + v, z + 3 - v, T.b) for v in (0, 1)]
        for v in (0, 1): g.set(cx + s, 11 + v, z + 4, T.b)
    for q in range(-1, 2): [g.set(cx + q, y, z + 4 - (y - 10) // 4, T.b) for y in range(10, 20)]
    for i in range(6): k.horn([(cx + (i - 2.5) * 3, 22, z - 2), (cx + (i - 2.5) * 3.6, 26, z - 4), (cx + (i - 2.5) * 3.2, 29 + (2 - abs(i - 2.5)) * 2, z - 5)], 'trim', 1.0, .3)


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
            x, z = at(q, 1); k.horn([(x, y1 + 2, z), (*[(lambda p: (p[0], y1 + 5, p[1]))(at(q, 2.5))][0],), (*[(lambda p: (p[0], y1 + 8, p[1]))(at(q, 1))][0],)], 'trim', .8, .3)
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
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4; x, z = cx + math.cos(a) * 5, cz + math.sin(a) * 5; k.horn([(x, y + h - 3, z), (x + math.cos(a) * 5, y + h + 4, z + math.sin(a) * 5), (x + math.cos(a) * 3.5, y + h + 14, z + math.sin(a) * 3.5), (cx + math.cos(a) * 1.5, y + h + 19, cz + math.sin(a) * 1.5)], 'trim', 1.8, .4)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if math.hypot(dx, dz) < 3.3: g.set(cx + dx, y + h + 1, cz + dz, T.b); g.set(cx + dx, y + h + 2, cz + dz, '#fire' if math.hypot(dx, dz) < 2.3 else T.b)
    for v in range(3, 7): r = 2.2 - (v - 3) * .6; [g.set(cx + dx, y + h + v, cz + dz, 'shroomlight' if math.hypot(dx, dz) < r * .6 else 'orange_stained_glass') for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2) if math.hypot(dx, dz) <= r + .2]
    k.arch(cx - s * 5, y, cz, 'west' if s > 0 else 'east', 0, 3, 4); k.chains((cx - s * 5, y + h - 2, cz), (C + s * 8, 56 + (h - 34), 34 + (4 if cz > 50 else -4)), 9)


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
    """The claw: a shaft with eight fins that sweep up past its head and close over the fire."""
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); D = metric('oct'); h = 46; N = 17
    prof = lambda v: 13 - 4.2 * (min(1, v / 26) ** .7) + (0 if v < 34 else 1.6 * ((v - 34) / 12) ** 1.6)
    for v in range(0, h + 1):
        r = prof(v)
        for dx in range(-N, N + 1):
            for dz in range(-N, N + 1):
                d = D(dx, dz)
                if d <= r + .32: fl = v in (0, 15, 25, 35, h); g.set(cx + dx, Y + v, cz + dz, ('#floor' if fl else AIR) if d <= r - 1.8 else T.b if v in (14, 15, 25, 35, h) else BS.b if v < 3 else W.b)
                elif d <= r + 1.32 and v in (14, 25, 35): g.set(cx + dx, Y + v, cz + dz, T.up(OPP[outward(dx, dz)]))
    for i in range(8):                                                  # between the fins tall slits that glow
        an = i * 45; a = math.radians(an)
        for y0, n in ((5, 7), (17, 6), (27, 6), (37, 6)):
            r = prof(y0 + 3); q = r + 1
            while D(math.cos(a) * q, math.sin(a) * q) > r + .1: q -= .2
            x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q); f = outward(math.cos(a), math.sin(a)); dx, dz = DIRS[f]
            if i == 2 and y0 == 5: continue
            for v in range(n): [g.set(x + dx * o, Y + y0 + v, z + dz * o, AIR) for o in (0, 1) if not g.empty(x + dx * o, Y + y0 + v, z + dz * o)]; g.set(x - dx, Y + y0 + v, z - dz, 'orange_stained_glass_pane' if v % 3 else T.b)
    for i in range(8):                                                  # the fins
        a = math.radians(i * 45 + 22.5); ca, sa = math.cos(a), math.sin(a); big = i % 2 == 0
        k.horn([(cx + ca * 17, Y - 2, cz + sa * 16), (cx + ca * 11.5, Y + 14, cz + sa * 11.5), (cx + ca * 9.4, Y + 30, cz + sa * 9.4), (cx + ca * 13, Y + 46, cz + sa * 13), (cx + ca * 17, Y + 56, cz + sa * 17), (cx + ca * 8, Y + (70 if big else 64), cz + sa * 8)], 'trim', 2.3, .5)
    for v in range(0, 10):                                              # the bowl of fire, flames over it
        r = 6.5 + v * .28
        for dx in range(-10, 11):
            for dz in range(-10, 11):
                d = math.hypot(dx, dz)
                if v < 4 and d <= r and d > r - 1.5: g.set(cx + dx, Y + h + 1 + v, cz + dz, T.b)
                elif v == 2 and d <= r - 1.5: g.set(cx + dx, Y + h + 1 + v, cz + dz, '#fire')
    L = lattice(17)
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            d = math.hypot(dx, dz)
            if d > 5.6: continue
            n = float(cloud(L, [dx * 1.], [0.], [dz * 1.], 2.2)[0]); t = int((15 - d * 1.9) * (.35 + n * 1.05))
            for v in range(0, t): u = v / max(1, t) + d / 9; g.set(cx + dx, Y + h + 4 + v, cz + dz, 'shroomlight' if u < .45 else 'orange_stained_glass' if u < .85 else 'red_stained_glass' if u < 1.1 else 'yellow_stained_glass')
    # a way in at the front, a stair that winds up, the hall
    k.arch(cx, Y, cz + 13, 'south', 2, 8, 5, orders=2, pointed=True)
    for q in range(-2, 3):
        for z in range(cz + 9, cz + 19): [g.set(cx + q, Y + v, z, AIR) for v in range(1, 9 - abs(q))]
    for s in (-1, 1): k.horn([(cx + s * 5, Y + 1, cz + 16), (cx + s * 7, Y + 7, cz + 19), (cx + s * 3, Y + 12, cz + 17)], 'horn', 1.3, .3)
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            d = math.hypot(x - cx, z - cz)
            if d < 10.5 and not g.empty(x, Y, z) and g.empty(x, Y + 1, z): g.set(x, Y, z, '#fire' if 8.0 < d < 9.1 and abs(x - cx) > 2 else 'polished_blackstone_bricks' if (x + z) % 2 else 'red_nether_bricks' if d < 5 else 'polished_blackstone')
    k.throne(cx, Y, cz - 6, 'south', 3, 3, cloth='red_wool', back=7); k.carpet(cx - 1, cz - 1, cx + 1, cz + 14, Y + 1, 'red_wool')
    k.chandelier(cx, Y + 14, cz + 2, 4, 2); [k.chest(cx + s * 5, Y + 1, cz - 8, 'south') for s in (-1, 1)]
    k.wind(cx - 7, cz + 3, Y, Y + 15); k.wind(cx + 5, cz - 2, Y + 15, Y + 25); k.wind(cx - 5, cz - 2, Y + 25, Y + 35)
    k.table(cx - 1, cz - 5, cx + 1, cz - 3, Y + 16); k.chest(cx, Y + 26, cz - 5); k.chest(cx, Y + 36, cz - 5); g.set(cx + 1, Y + 36, cz - 5, 'gold_block'); k.bed(cx + 4, Y + 26, cz + 2, 'south'); [g.set(cx, Y + v, cz, lantern('lantern', True)) for v in (24, 34, h - 1)]


CASTLES = {'dark_ash': ash}
