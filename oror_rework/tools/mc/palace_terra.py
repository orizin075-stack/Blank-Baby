"""palace_terra.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the red earth's city on its rock. What the pueblo of Taos does, houses set back one over another five high with ladders between, is done here to a whole hill, as the ksar of Aït Benhaddou climbs its slope; walls with towers that draw in upward and carved heads; a ward with
market, granaries, ovens and acacias; terraces that rise to either hand of one great stair, water led down beside it from basin to basin; and on top the great hall of Djenné, its ribs and points, three towers before it, the middle one eighty over the plain, white domes to its sides. Mud in three tones, pale frames, a line of turquoise."""
import math, random
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_terra as GT
import fillyard as FY
import grandshift as SH
import quarter as QT

C = 104
LV = (0, 8, 16, 24, 32)


def ksar(P):
    """(the user: "横に広くてもいいんよ") Broadside to the plain as the ksar lies on its slope: a wall two hundred long, four terraces behind it one over another, broad and shallow, each crowded with houses of every size; the great stair a little to one side, a lesser at the other end; on the height the great hall in the middle, a keep at either end of the ridge."""
    k = Castle('castle', P, 51, work='lintel bracket frieze blind', frieze=('orange_glazed_terracotta white_terracotta', dict(lay='two')), wall=('packed_mud mud_bricks', dict(foot=2)), red=('orange_terracotta mud_bricks', dict(foot=2)), lime=('white_terracotta smooth_sandstone', dict()), teal=('oxidized_cut_copper', dict()),
               rock=('red_sandstone terracotta brown_terracotta red_sandstone', dict(wild=True, base=.35, cloud=1., foot=5, scale=4)), base=('mud_bricks', dict()), trim=('smooth_sandstone sandstone', dict()), pale=('smooth_sandstone sandstone', dict()), roof=('packed_mud mud_bricks', dict()), floor=('packed_mud', dict(foot=0)),
               beam=('stripped_acacia_log[axis=x]', dict()), glass=('yellow_stained_glass_pane', dict()), pave=('terracotta mud_bricks', dict(lay='tile')))
    k.stains = ('red', 'yellow', 'orange', 'light_blue'); k.hangs = (8, 'yellow_wool', 'red_wool', 'black_wool'); k.mid = (C, 60)
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); H = 12; R = random.Random(8); L = lattice(9); ZF = 122; X0, X1 = 8, 206
    k.pave(X0, 90, X1, ZF, 0, '#pave')
    # ------------------------------------------------------------------------------------ the river bed, a thread of water in it, palms; the bridge
    for x in range(0, 214):
        for z in range(ZF + 3, ZF + 17):
            n = (float(L[x // 9 & 63, 2, z // 9 & 63]) - .5) * 5; m = ZF + 10 + 2.4 * math.sin(x * .06); s = 'water[level=0]' if abs(z - m) < 3 + n * .3 else 'red_sand' if (x * 3 + z) % 5 else 'coarse_dirt'; g.set(x, 0, z, s); k.floors[(x, z)] = 0
    for x, h in ((14, 8), (40, 7), (62, 9), (140, 8), (166, 9), (196, 7)): z = ZF + 14; k.tree(x, z, 0, 'palm', h, 3)
    for z in range(ZF, ZF + 19):
        for q in range(-5, 6): g.set(C + q, 0, z, '#pave' if abs(q) < 5 else '#wall'); k.floors[(C + q, z)] = 0; (g.set(C + q, 1, z, '#wall'), g.set(C + q, 2, z, 'mud_brick_wall' if z % 5 else '#wall'), g.set(C + q, 3, z, lantern()) if z % 5 == 0 else None) if abs(q) == 5 and z > ZF + 2 else None
    # ------------------------------------------------------------------------------------ the wall along the plain, its towers of all sizes; at the sides it climbs with the hill
    GT.wallrun(k, (X0, ZF), (C - 14, ZF), 'south', 0, H); GT.wallrun(k, (C + 14, ZF), (X1, ZF), 'south', 0, H); GT.wallrun(k, (X0, 88), (X0, ZF), 'west', 0, H); GT.wallrun(k, (X1, 88), (X1, ZF), 'east', 0, H)
    for i, (x, z, r, h) in enumerate(((X0 + 2, ZF - 2, 6, 31), (X1 - 2, ZF - 2, 7, 38), (28, ZF, 4, 18), (46, ZF, 5, 25), (C + 32, ZF, 4, 17), (C + 52, ZF, 6, 30), (178, ZF, 4, 20), (X0 + 1, 100, 4, 21), (X1 - 1, 98, 5, 24))):
        GT.kasbah(k, x, z, r, r, 0, h, carve=True, role='red' if i % 3 == 0 else 'wall'); f = 'north' if z > ZF - 4 else 'east' if x < C else 'west'; dx, dz = DIRS[f]
        for o in range(r - 2, r + 3): [g.set(x + dx * o, v, z + dz * o, AIR) for v in (1, 2, 3)]
        if r > 3:
            for v in range(1, H + 2): X, Z = x - dx * (r - 3) + dz * (r - 3), z - dz * (r - 3) + dx * (r - 3); g.set(X, v, Z, S('ladder', facing=f, waterlogged='false')); g.put(X - dx, v, Z - dz, W_.b)
    with SH.at(k, 0, 0, ZF - 184): gate(k)
    for s, x0 in ((1, C + 22), (-1, C - 22)):                           # up to the walk from within
        for i in range(H):
            x = x0 + s * i
            for z in (ZF - 5, ZF - 4): g.set(x, i + 1, z, T.st('east' if s > 0 else 'west')); [g.set(x, y, z, W_.b) for y in range(1, i + 1)]; [g.set(x, y, z, AIR) for y in range(i + 2, i + 6)]
        for x in (x0 + s * H, x0 + s * (H + 1)): [g.set(x, y, z, '#pave' if y == H else W_.b) for y in range(1, H + 1) for z in (ZF - 5, ZF - 4)]; [g.set(x, H + v, z, AIR) for v in (1, 2) for z in (ZF - 5, ZF - 4, ZF - 3)]
    # ------------------------------------------------------------------------------------ the hill: four terraces, broad and shallow, their ends falling away as rock
    terr = ((8, 99, 95), (16, 81, 84), (24, 63, 70), (32, 45, 52))         # how high, where its front is, how far it runs to either side
    for n, (y, z1, hw) in enumerate(terr): k.crag(lambda x, z, hw=hw, z1=z1, n=n: min(hw - abs(x - C - (n - 1) * 3 * (n < 3)), z - 4 - n * .5, z1 - z), y, reach=4, x0=2, x1=212, z0=2, z1=z1 + 8, seed=3 + n, rough=1.8)
    SX = (C, C - 4, C - 4, C)
    for n, (y, z1, hw) in enumerate(terr):
        X = SX[n]; y0 = y - 8
        for x in range(X - 8, X + 9): [g.set(x, h, z, '#pave' if h in (y0, y) else W_.b) for z in range(z1 - 1, z1 + 1) for h in range(y0, y + 1)]
        k.flight(X, y0, z1 + 8, 8, 'north', 5 - (n > 0), role='trim', under='wall'); [g.set(X + q, y + v, z, AIR) for q in range(-5, 6) for z in range(z1 - 5, z1 + 1) for v in range(1, 7)]
        for z in range(z1 - 6, z1): [g.set(X + q, y, z, '#pave') for q in range(-6, 7)]
        fall(k, X - 9, z1, y, y0); fall(k, X + 9, z1, y, y0) if n % 2 == 0 else None
        for e in ((-1, 1) if n < 3 else ()):                            # and a narrow stair near either end
            X2 = C + e * (hw - 20 - n * 5)
            for x in range(X2 - 3, X2 + 4): [g.set(x, h, z, '#pave' if h in (y0, y) else W_.b) for z in range(z1 - 1, z1 + 1) for h in range(y0, y + 1)]
            k.flight(X2, y0, z1 + 8, 8, 'north', 1, role='trim', under='wall'); [g.set(X2 + q, y + v, z, AIR) for q in range(-1, 2) for z in range(z1 - 2, z1 + 1) for v in range(1, 5)]
    # ------------------------------------------------------------------------------------ on the height the great hall; a keep at either end of the ridge
    with SH.at(k, 0, 0, -10): hall(k, 32, P)
    for x, z, y, r, h, ro in ((C - 58, 30, 24, 7, 38, 'red'), (C + 60, 34, 24, 6, 30, 'wall'), (C + 78, 52, 16, 5, 22, 'red'), (C - 78, 48, 16, 5, 20, 'wall')):
        GT.kasbah(k, x, z, r, r, y, h, carve=True, role=ro); [g.set(x, y + v, z + o, AIR) for v in (1, 2, 3) for o in range(r - 2, r + 3)]
        for v in range(1, h): g.set(x - r + 3, y + v, z, S('ladder', facing='east', waterlogged='false')); g.put(x - r + 2, y + v, z, W_.b)
        k.chest(x + 1, y + 1, z - r + 3, 'south'); k.chest(x + 1, y + 13, z - r + 4, 'south')
    # ------------------------------------------------------------------------------------ the houses: stepped ones along every terrace, then the town's own, sheds against the walls, ovens, granaries
    for y, z1, hw in ((8, 96, 90), (16, 78, 78), (24, 60, 64)):
        for s in (-1, 1):
            x = 14
            while x < hw - 6:
                a, b, n = R.choice(((3, 3, 1), (4, 4, 2), (5, 5, 3), (4, 5, 3), (6, 4, 2), (3, 4, 2), (5, 4, 1), (6, 5, 4 if y > 8 else 3))); X = C + s * (x + a); w = R.randrange(3)
                if all((g.get(X + p, y, z1 - b - w + q) or '').startswith('#pave') and g.empty(X + p, y + 1, z1 - b - w + q) for p in (-a, 0, a) for q in (-b, 0, b)): stack(k, X, z1 - b - w, a, b, y, n, 'south')
                x += 2 * a + R.choice((1, 2, 3, 4))
    for x, z, h, r in ((30, 112, 8, 5), (C + 46, 110, 8, 5), (188, 110, 7, 4)): k.tree(x, z, 0, 'acacia', h, r)
    for x, z in ((58, 108), (66, 110), (150, 108)): GT.granary(k, x, z, 0)
    k.gate = dict(z=ZF - 1, half=2, y=(1, 7), under=(ZF + 3, ZF + 15), x=C); k.start = (C, 1, ZF + 18)
    QT.pack(k, [(10, 100, 204, ZF - 4)] + [(C - hw, 8, C + hw, z1) for y, z1, hw in terr], keep=[(C - 6, 94, C + 6, ZF), (C - 12, 45, C + 8, 99)], seed=4, most=40, high=24, order=('shop_1', 'cot_1', 'home_1', 'shop_3', 'hall_1', 'cot_2', 'shop_4', 'shop_2', 'hall_3', 'cot_3', 'shop_5', 'hall_4', 'store', 'tavern', 'forge'))
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, oven), (1, fl(FY.crate)), (2, fl(FY.stores)), (2, fl(FY.booth)), (1, fl(FY.crate)), (2, fl(FY.wagon)), (2, fl(FY.bed, tree=None, soil='coarse_dirt', flowers=('dead_bush', 'orange_tulip', 'dead_bush'), hedge=None, edge='pale'))]
    FY.fill(k, C, [(10, 8, 204, ZF - 4)], KD, gap=1, pairs=False, aisle=5)
    k.gunstand(38, H, ZF - 1, 1); k.gunstand(146, H, ZF - 1, 1); k.gunstand(170, H, ZF - 1, 1); k.gunstand(20, H, ZF - 1, 1)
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
