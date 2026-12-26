"""palace_terra.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the red earth's city on its rock. What the pueblo of Taos does, houses set back one over another five high with ladders between, is done here to a whole hill, as the ksar of Aït Benhaddou climbs its slope; walls with towers that draw in upward and carved heads; a ward with
market, granaries, ovens and acacias; terraces that rise to either hand of one great stair, water led down beside it from basin to basin; and on top the great hall of Djenné, its ribs and points, three towers before it, the middle one eighty over the plain, white domes to its sides. Mud in three tones, pale frames, a line of turquoise."""
import math
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_terra as GT
import fillyard as FY

C, W, D = 75, 151, 201
LV = (0, 8, 16, 24, 32)


def ksar(P):
    k = Castle('castle', P, 51, work='lintel bracket frieze blind', frieze=('orange_glazed_terracotta white_terracotta', dict(lay='two')), wall=('packed_mud mud_bricks', dict(foot=2)), red=('orange_terracotta mud_bricks', dict(foot=2)), lime=('white_terracotta smooth_sandstone', dict()), teal=('oxidized_cut_copper', dict()),
               rock=('red_sandstone terracotta brown_terracotta red_sandstone', dict(wild=True, base=.35, cloud=1., foot=5, scale=4)), base=('mud_bricks', dict()), trim=('smooth_sandstone sandstone', dict()), pale=('smooth_sandstone sandstone', dict()), roof=('packed_mud mud_bricks', dict()), floor=('packed_mud', dict(foot=0)),
               beam=('stripped_acacia_log[axis=x]', dict()), glass=('yellow_stained_glass_pane', dict()), pave=('terracotta mud_bricks', dict(lay='tile')))
    k.stains = ('red', 'yellow', 'orange', 'light_blue'); k.hangs = (8, 'yellow_wool', 'red_wool', 'black_wool'); k.mid = (C, 100)
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); H = 13; R = g.rng
    k.pave(8, 8, W - 9, 190, 0, '#pave')
    # ------------------------------------------------------------------------------------ the dry bed before it, a bridge of palm trunks and stone
    for x in range(4, W - 4):
        for z in range(188, 197):
            e = x in (4, W - 5) or z in (188, 196); g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0; g.set(x, 1, z, 'mud_brick_wall' if x % 3 else '#wall') if z == 196 and abs(x - C) > 5 else None
    for z in range(186, D):
        for q in range(-5, 6): g.set(C + q, 0, z, '#pave' if abs(q) < 5 else '#wall'); k.floors[(C + q, z)] = 0; (g.set(C + q, 1, z, '#wall'), g.set(C + q, 2, z, 'mud_brick_wall' if z % 5 else '#wall'), g.set(C + q, 3, z, lantern()) if z % 5 == 0 else None) if abs(q) == 5 else None
    # ------------------------------------------------------------------------------------ the wall, its towers, the gate
    for a, b, f in (((9, 184), (C - 14, 184), 'south'), ((C + 14, 184), (W - 10, 184), 'south'), ((9, 9), (9, 184), 'west'), ((W - 10, 9), (W - 10, 184), 'east'), ((9, 9), (W - 10, 9), 'north')): GT.wallrun(k, a, b, f, 0, H)
    for x, z, h, r in ((11, 182, 33, 6), (W - 12, 182, 37, 6), (11, 11, 27, 6), (W - 12, 11, 30, 6), (36, 184, 22, 5), (W - 37, 184, 25, 5), (10, 146, 21, 5), (W - 11, 146, 23, 5), (10, 108, 24, 5), (W - 11, 108, 21, 5), (10, 70, 21, 5), (W - 11, 70, 24, 5), (10, 38, 20, 4), (W - 11, 38, 20, 4), (44, 10, 21, 4), (W - 45, 10, 23, 4)):
        GT.kasbah(k, x, z, r, r, 0, h, carve=True, role='red' if (x + z) % 3 == 0 else 'wall'); f = 'north' if z > 180 else 'south' if z < 12 else 'east' if x < C else 'west'; dx, dz = DIRS[f]
        for o in range(r - 2, r + 3): [g.set(x + dx * o, v, z + dz * o, AIR) for v in (1, 2, 3)]
        for v in range(1, H + 2): X, Z = x - dx * (r - 3) + dz * (r - 3), z - dz * (r - 3) + dx * (r - 3); g.set(X, v, Z, S('ladder', facing=f, waterlogged='false')); g.put(X - dx, v, Z - dz, W_.b)
        for v in (H + 1, H + 2, H + 3): [(g.set(x + o * dz, v, z + o * dx, AIR), g.set(x - o * dz, v, z - o * dx, AIR)) for o in range(0, r + 2)] if False else None
    gate(k)
    for s, x0 in ((1, W - 52), (-1, 51)):                               # up to the walk from within
        for i in range(H):
            x = x0 + s * i
            for z in (179, 180): g.set(x, i + 1, z, T.st('east' if s > 0 else 'west')); [g.set(x, y, z, W_.b) for y in range(1, i + 1)]; [g.set(x, y, z, AIR) for y in range(i + 2, i + 6)]
        for x in (x0 + s * H, x0 + s * (H + 1)): [g.set(x, y, z, '#pave' if y == H else W_.b) for y in range(1, H + 1) for z in (179, 180)]; [g.set(x, H + v, z, AIR) for v in (1, 2) for z in (179, 180, 181)]
    # ------------------------------------------------------------------------------------ the hill: rock at its flanks, four terraces, on each houses on houses
    k.crag(lambda x, z: min(60 - abs(x - C), z - 14, 132 - z), 8, reach=5, x0=12, x1=W - 13, z0=12, z1=140, seed=3, rough=1.6)
    k.crag(lambda x, z: min(48 - abs(x - C), z - 14, 112 - z), 16, reach=3, x0=16, x1=W - 17, z0=12, z1=120, seed=4, rough=1.4)
    k.crag(lambda x, z: min(37 - abs(x - C), z - 14, 90 - z), 24, reach=3, x0=24, x1=W - 25, z0=12, z1=98, seed=5, rough=1.4)
    k.crag(lambda x, z: min(28 - abs(x - C), z - 14, 68 - z), 32, reach=3, x0=34, x1=W - 35, z0=12, z1=76, seed=6, rough=1.2)
    for z1, y0 in ((132, 0), (112, 8), (90, 16), (68, 24)):
        for x in range(C - 8, C + 9): [g.set(x, y, z, '#pave' if y in (y0, y0 + 8) else W_.b) for z in range(z1 - 1, z1 + 1) for y in range(y0, y0 + 9)]
        k.flight(C, y0, z1 + 8, 8, 'north', 5, role='trim', under='wall'); [g.set(C + q, y0 + 8 + v, z, AIR) for q in range(-5, 6) for z in range(z1 - 5, z1 + 1) for v in range(1, 7)]
        for z in range(z1 - 6, z1): [g.set(C + q, y0 + 8, z, '#pave') for q in range(-6, 7)]
        for s in (-1, 1): fall(k, C + s * 9, z1, y0 + 8, y0)
    # the houses: rows along each terrace's edge, two and three high, the upper set back
    rows = {8: (128, 60), 16: (108, 48), 24: (86, 37)}
    for y, (z1, w) in rows.items():
        for s in (-1, 1):
            x = 16
            while x + 4 <= w - 3:
                a = R.choice((4, 4, 5)); b = R.choice((4, 5)); stack(k, C + s * (x + a - 4), z1 - b, a, b, y, R.choice((2, 2, 3)), 'south'); x += 2 * a + 3
            z = z1 - 19
            while z - 8 > 16: stack(k, C + s * (w - 4), z - 4, 3, 4, y, 1 + (z % 3 == 0), 'south'); z -= 15             # and down its flanks
    # ------------------------------------------------------------------------------------ the great hall on the height
    hall(k, 32, P)
    # ------------------------------------------------------------------------------------ the ward: market, granaries, ovens, a well under the acacias
    for x, z, h, r in ((30, 154, 8, 5), (W - 31, 154, 8, 5), (54, 150, 8, 5), (W - 55, 152, 8, 5), (24, 150, 7, 4), (W - 25, 150, 7, 4)): k.tree(x, z, 0, 'acacia', h, r)
    for s in (-1, 1):
        for i, x in enumerate((44, 52, 60)): GT.granary(k, C + s * (x - 4), 144 + (i % 2) * 7, 0)
        for z in (158, 166): [GT.stall(k, C + s * x, z, 0, c) for x, c in ((18, 'orange'), (27, 'white'))]
        stack(k, C + s * 52, 168, 5, 4, 0, 2, 'north'); stack(k, C + s * 40, 168, 4, 4, 0, 1, 'north')
    k.fountain(C - 22, 148, 0, 3); k.fountain(C + 22, 148, 0, 3); k.masu(C - 11, 152, C + 11, 170, 0, 8, 'e', 159, half=2)
    for x, z in ((C - 13, 144), (C + 13, 144), (C - 13, 174), (C + 13, 174)): k.lamp(x, z, 0)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, fl(FY.stores)), (3, fl(FY.bed, tree='acacia', h=6, soil='coarse_dirt', flowers=('dead_bush', 'orange_tulip', 'dead_bush'), hedge=None)), (2, oven), (2, fl(FY.wagon)), (2, fl(FY.booth)), (3, fl(FY.butts))]
    FY.fill(k, C, [(14, 134, W - 15, 180), (18, 16, W - 19, 130)], KD)
    k.gate = dict(z=183, half=2, y=(1, 7), under=(188, 195), x=C); k.start = (C, 1, D - 1)
    k.gunstand(24, H, 183, 1); k.gunstand(W - 25, H, 183, 1); k.gunstand(28, H, 10, 1); k.gunstand(W - 29, H, 10, 1)
    return k


def fall(k, x, z, y1, y0):
    """Water that comes down a runnel beside the stair."""
    g = k.g; T = Mat('trim')
    for q in (-1, 0, 1):
        for y in range(y0, y1 + 1): g.set(x + q, y, z, '#wall'); g.set(x + q, y, z + 1, '#pale' if q else AIR)
        g.set(x + q, y1 + 1, z + 1, AIR); g.set(x + q, y1 + 1, z, '#pale')
    g.set(x, y1, z, 'water[level=0]'); g.set(x, y1 + 1, z, T.sb('top')); g.set(x, y1, z - 1, 'water[level=0]'); g.set(x, y1, z + 1, 'water[level=1]'); [g.set(x, y, z + 1, 'water[level=8]') for y in range(y0 + 1, y1)]; g.set(x, y0, z + 1, 'water[level=0]')
    for o in range(2, 7): g.set(x, y0, z + o, 'water[level=0]'); [g.set(x + q, y0, z + o, '#pale') for q in (-1, 1)]
    for q in (-1, 0, 1): g.set(x + q, y0, z + 7, '#pale')


def oven(k, x, z, y, r):
    """A round oven of mud as one bakes bread in outdoors, wood beside it."""
    g = k.g
    for v in range(0, 4):
        for a in range(-2, 3):
            for b in range(-2, 3):
                d = math.hypot(a, b); q = (2.3, 2.3, 1.7, .8)[v]
                if d <= q: g.set(x + a, y + 1 + v, z + b, AIR if d < q - .9 and v < 2 else '#wall')
    g.set(x, y + 1, z + 2, AIR); g.set(x, y + 1, z, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]'); g.set(x, y, z, '#base')


def stack(k, cx, cz, a, b, y, n, f, back=False):
    """Houses one on another: each less than the one under it and set back, so that its roof is the next one's yard; a ladder against each wall to the one above; beams, small windows in pale frames, pots, drying peppers on the edge."""
    g = k.g; R = g.rng; dx, dz = DIRS[f]; role = R.choice(('wall', 'wall', 'red', 'lime')); y0 = y; p, q = a, b; ox, oz = 0, 0
    for i in range(n):
        h = 5; W_ = Mat(role); fr = '#pale' if role != 'lime' else '#teal'; X, Z = cx + ox, cz + oz
        for u in range(-p, p + 1):
            for w in range(-q, q + 1):
                e = abs(u) == p or abs(w) == q
                for v in range(0, h + 1): g.set(X + u, y + v, Z + w, W_.b if e or v == h else '#floor' if v == 0 else AIR)
                if e: g.set(X + u, y + h + 1, Z + w, W_.b if abs(u) == p and abs(w) == q else Mat(role).sb() if (u + w) % 2 else W_.b)
                if abs(u) == p and abs(w) == q: g.set(X + u, y + h + 2, Z + w, 'mud_brick_wall')
        for ff, m, at in k.sides(X - p, Z - q, X + p, Z + q):
            for u in range(1, m, 2): x, z = at(u, 1); g.put(x, y + h - 1, z, 'stripped_acacia_log[axis=%s]' % ('z' if DIRS[ff][1] else 'x'))
            for u in range(2, m - 1, 3):
                if ff == f and abs(u - m // 2) < 2: continue
                x, z = at(u, 0); g.set(x, y + 2, z, '#glass'); g.set(x, y + 3, z, fr); g.set(x, y + 1, z, fr)
        sx, sz = abs(dz), abs(dx); ex, ez = X + dx * p, Z + dz * q
        for v in (1, 2, 3): g.set(ex, y + v, ez, AIR if v < 3 else fr); [g.set(ex + sx * s, y + v, ez + sz * s, fr) for s in (-1, 1)]
        g.set(X, y + h - 1, Z, lantern('lantern', True)); tx, tz = X - dx * (p - 1), Z - dz * (q - 1)
        (k.bed(tx + sx * (min(p, 3) - 1 if sx else 0), y + 1, tz + sz * (min(q, 3) - 1 if sz else 0), 'north') if False else g.set(tx, y + 1, tz, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})) if i or (cx + cz) % 3 else k.chest(tx, y + 1, tz, f)
        c = R.choice(('red', 'orange', 'yellow')); [g.set(tx + sx * s, y + 1, tz + sz * s, '%s_carpet' % c) for s in (-2, 2)]
        if i < n - 1:                                                   # a ladder up the front to the roof, which is the yard of the next
            lx, lz = X + sx * (p - 1) + dx * (p + 1), Z + sz * (q - 1) + dz * (q + 1)
            for v in range(1, h + 2): g.set(lx, y + v, lz, S('ladder', facing=f, waterlogged='false')); g.set(lx - dx, y + v, lz - dz, W_.b) if v <= h else g.set(lx - dx, y + v, lz - dz, AIR)
            g.set(lx - dx, y + h + 2, lz - dz, AIR)
            if R.random() < .7: g.set(X - sx * (p - 1) + dx * (p - 1), y + h + 1, Z - sz * (q - 1) + dz * (q - 1), 'decorated_pot[cracked=false,facing=north,waterlogged=false]', {'id': 'minecraft:decorated_pot'})
            ox -= dx * 2; oz -= dz * 2; y += h; p2, q2 = max(3, p - 1 - (1 if not dx else 0)) if not dx else max(2, p - 2), max(2, q - 2) if not dx else max(3, q - 1); p, q = p2, q2
        else: y += h
    return y


def gate(k):
    """The gate: two great towers, between them a carved front with a deep way under it."""
    g = k.g; W_, T = Mat('wall'), Mat('trim')
    for s in (-1, 1): GT.kasbah(k, C + s * 12, 184, 7, 7, 0, 40, carve=True, role='red')
    g.box(C - 6, 1, 177, C + 6, 24, 186, W_.b)
    for q in range(-3, 4):
        for z in range(175, 190): [g.set(C + q, y, z, AIR) for y in range(1, 10 - (abs(q) == 3) * 2 - (abs(q) == 2))]; g.set(C + q, 0, z, '#pave')
    for z, o in ((187, -1), (176, 1)):
        for q in range(-4, 5):
            for v in range(1, 13):
                c = 9 - (abs(q) == 3) * 2 - (abs(q) == 2) if abs(q) < 4 else 0
                if abs(q) == 4 and v < 11 or abs(q) < 4 and c < v < 12: g.set(C + q, v, z, '#pale' if abs(q) == 4 or v == 11 else '#teal' if (q + v) % 2 else '#pale'); g.set(C + q, v, z + o, W_.b) if v > c else None
    GT.toron(k, C - 5, C + 5, 187, 14, 'south', 2); GT.carve(k, C - 5, C + 5, 16, 21, 186, 'south')
    for q in range(-6, 7):
        for z in (186, 177): g.set(C + q, 25, z, W_.b); GT.point(k, C + q, 25, z) if q % 2 == 0 else None
    g.set(C, 8, 182, lantern('lantern', True))


def dome(k, cx, cz, r, y, h=4):
    """A white dome on a low drum, a pale point."""
    g = k.g
    for v in range(h):
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                d = math.hypot(a, b)
                if d <= r + .32: g.set(cx + a, y + v, cz + b, ('#pale' if v in (0, h - 1) else '#teal' if v == h - 2 and (a + b) % 2 else '#lime') if d > r - 1 else AIR)
    for v in range(r + 1):
        q = r * math.sqrt(max(0, 1 - (v / (r + .6)) ** 2))
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                d = math.hypot(a, b)
                if d <= q + .3: g.set(cx + a, y + h + v, cz + b, 'smooth_quartz' if d > q - 1.6 or v == r else AIR)
    g.set(cx, y + h + r + 1, cz, 'mud_brick_wall'); g.set(cx, y + h + r + 2, cz, 'gold_block')


def hall(k, Y, P):
    """The great hall: walls twenty high with ribs, each ending in a point, rows of beams; three towers before it; within it four rows of pillars, a light in the roof, the throne; two courts under white domes at its sides."""
    g = k.g; T = Mat('trim'); L = Mat('lime'); x0, x1, z0, z1 = C - 24, C + 24, 18, 44; h = 20
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z); [g.set(x, Y + v, z, L.b if d < 2 or v == h else '#floor' if v == 0 else AIR) for v in range(0, h + 1)]
            if d == 0: g.set(x, Y + h + 1, z, L.b)
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(0, n + 1):
            if q % 3 == 0:
                x, z = at(q, 1); [g.set(x, Y + v, z, L.b) for v in range(0, h + 2)]; x, z = at(q, 0); GT.point(k, x, Y + h + 2, z, 3); x, z = at(q, 1); g.set(x, Y + h + 2, z, T.st(OPP[f]))
            elif q % 3 == 1 and 3 < q < n - 3:
                for lo, hi in ((4, 7), (11, 15)):
                    x, z = at(q, 0); x2, z2 = at(q, -1); [(g.set(x, Y + v, z, AIR), g.set(x2, Y + v, z2, '#glass')) for v in range(lo, hi + 1)]; g.set(x, Y + lo - 1, z, T.b); g.set(x, Y + hi + 1, z, '#teal')
        for v in (9, 17):
            for q in range(2, n, 3): [g.put(*(lambda a: (a[0], Y + v, a[1]))(at(q, o)), 'stripped_acacia_log[axis=%s]' % ('z' if f in ('north', 'south') else 'x')) for o in (1, 2)]
    for x, hh, r in ((C, 50, 6), (C - 16, 38, 5), (C + 16, 38, 5)): GT.minar(k, x, 46, r, Y, hh)
    for q in range(-2, 3):
        for z in range(40, 55): [g.set(C + q, Y + v, z, AIR) for v in range(1, 8 - (abs(q) == 2) * 2 - (abs(q) == 1) * 0)]
    for q in (-3, 3): [g.set(C + q, Y + v, z, '#teal' if v % 3 == 0 else '#pale') for v in range(1, 8) for z in (53,)]
    for q in range(-2, 3): g.set(C + q, Y + 8, 53, '#teal' if q % 2 else '#pale')
    for x in range(C - 19, C + 20, 6):
        for z in (25, 37):
            if abs(x - C) > 1: [g.set(x, Y + v, z, 'acacia_log[axis=y]' if v not in (1, h - 1) else 'cut_red_sandstone') for v in range(1, h)]; g.set(x + 1, Y + 12, z, lantern('lantern', True)) if False else None
    for z in (25, 37): [g.put(x, Y + h - 1, z, 'stripped_acacia_log[axis=x]') for x in range(x0 + 2, x1 - 1)]
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1): g.set(x, Y, z, 'smooth_red_sandstone' if (x + z) % 4 else 'orange_terracotta')
    k.throne(C, Y, 23, 'south', 4, 4, cloth='orange_wool', back=6); k.carpet(C - 1, 28, C + 1, 50, Y + 1, 'yellow_wool', None)
    for s in (-1, 1):
        k.chest(C + s * 21, Y + 1, 21, 'south'); k.chest(C + s * 19, Y + 1, 21, 'south'); k.chest(C + s * 21, Y + 1, 41, 'north'); k.table(C + s * 16, 28, C + s * 16, 33, Y + 1); k.chandelier(C + s * 10, Y + h - 1, 31, 7, 2); k.banner(C + s * 6, Y + 16, 19, 'south', long=9); k.bed(C + s * 20, Y + 1, 31, 'south')
    k.chandelier(C, Y + h - 1, 34, 7, 3)
    # the domes over it, and those on the terrace beside
    dome(k, C, 28, 7, Y + h + 1, 5); [dome(k, C + s * 15, 31, 4, Y + h + 1, 4) for s in (-1, 1)]
    for x in range(C - 5, C + 6):
        for z in range(23, 34): g.set(x, Y + h, z, AIR) if math.hypot(x - C, z - 28) <= 5.4 else None


CASTLES = {'folk_terra': ksar}
