"""palace_west.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): Neuschwanstein as its king meant it, before the money ran out: with the great keep and the chapel in the upper court that were never built. It climbs: a bridge over the moat; the gatehouse of red brick between
round towers; a ward with gardens in a pattern; a wall of rock and stone twelve high with a double stair and two falls of water; the lower court with the knights' house to one side and the bower to the other; the keep, ninety high, a square shaft with a tower on it; the third step and the
palace right across it, five floors, two gables, its stair tower the highest of all but one; bridges in the air from one to the other."""
import math
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_west as GW
import fillyard as FY

C, W, D = 72, 145, 201
L1, L2 = 12, 21                                                         # the lower court, the palace's step


def swan(P):
    k = Castle('castle', P, 11, frieze=('blue_glazed_terracotta chiseled_quartz_block', dict(lay='two')), wall=('smooth_quartz quartz_bricks', dict(course=6)), base=('tuff_bricks', dict()), rock=('stone andesite tuff', dict(vary=.5)), trim=('polished_tuff', dict()),
               brick=('bricks', dict()), roof=('dark_prismarine warped_planks', dict(course=4)), tile=('bricks mangrove_planks', dict(course=4)), floor=('spruce_planks', dict()), beam=('dark_oak_planks', dict()), glass=('light_blue_stained_glass_pane', dict()), pave=('polished_andesite stone_bricks', dict(lay='tile')))
    k.stains = ('blue', 'light_blue', 'yellow', 'red'); k.hangs = (8, 'blue_wool', 'white_wool', 'gold_block'); k.slim = (1.3, 1.0); k.post = 'diorite_wall'; k.mid = (C, 100)
    g = k.g; W_, T, BS = Mat('wall'), Mat('trim'), Mat('base')
    # ------------------------------------------------------------------------------------ the ward, the moat about its front, the bridge on arches
    k.pave(10, 104, W - 11, 176, 0, '#pave')
    for x in range(4, W - 4):
        for z in range(180, 194):
            e = x in (4, W - 5) or z in (180, 193); g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0
            if z == 193 and abs(x - C) > 5: g.set(x, 1, z, T.b if x % 6 == 0 else T.wl)
    for z in range(178, D):
        for q in range(-5, 6):
            g.set(C + q, 0, z, T.b if abs(q) == 5 else '#pave'); k.floors[(C + q, z)] = 0
            if abs(q) == 5: g.set(C + q, 1, z, T.b if z % 7 == 4 else T.wl); (g.set(C + q, 2, z, T.b), g.set(C + q, 3, z, lantern())) if z % 7 == 4 else None
    # ------------------------------------------------------------------------------------ the outer wall
    H = 14
    k.curtain(8, 177, W - 9, 177, 0, H, 'south', bay=9, stairs=((16, 1), (112, -1))); k.curtain(8, 100, 8, 177, 0, H, 'west', bay=9); k.curtain(W - 9, 177, W - 9, 100, 0, H, 'east', bay=9)
    for x, h, rf in ((9, 32, 26), (W - 10, 36, 28)): t = k.tower(x, 176, 5, 0, h, belts=(13, 23), roof=None, crown=False, n=6, floors=(7, 14, 20, 26), a0=30, foot=2.0, wh=4, door='east' if x < C else 'west'); k.lanterned(x, 176, 6, t, rf)
    for x in (33, W - 34): k.tower(x, 178, 4, 0, 19, belts=(10,), headh=5, n=3, a0=40, floors=(7, 14), head=1, door='north')
    for z in (139,):
        for x in (8, W - 9): k.tower(x, z, 4, 0, 24, belts=(13,), headh=5, roof=17, n=4, a0=0, floors=(7, 14), door='east' if x < C else 'west')
    redgate(k, H)
    # ------------------------------------------------------------------------------------ the ward: gardens, basins, the stables and the kitchens along the walls
    for x0 in (30, W - 31 - 30):
        k.parterre(x0, 118, x0 + 30, 142, 0); k.fountain(x0 + 15, 130, 0, 5)
        for dx in (3, 27): [k.tree(x0 + dx, 118 + dz, 0, 'cypress', 9, 2) for dz in (3, 21)]
    for x0, f in ((14, 'east'), (W - 15 - 10, 'west')):
        t = k.hall(x0, 146, x0 + 10, 168, 0, (6, 5), bay=6, wide=1, role='brick', sides='nsew'); k.roof(x0, 146, x0 + 10, 168, t + 1, 'z', 1.7, 1, dormers=1, chim=((157, 1),)); [k.arch(x0 + 10 if f == 'east' else x0, 0, z, f, 1, 4, 3, orders=1) for z in (151, 163)]; k.table(x0 + 4, 155, x0 + 6, 157, 1); [k.bed(x0 + 5, 7, z, 'south') for z in (149, 153, 159)]; k.chest(x0 + 5, 7, 165, 'north'); k.chest(x0 + 5, 1, 165, 'north')
        for v in range(1, 7): g.set(x0 + 2, v, 148, S('ladder', facing='south', waterlogged='false'))
        [g.set(x0 + 2, v, 148, AIR) for v in (7, 8)]
    k.masu(C - 11, 146, C + 11, 164, 0, 8, 'w', 153, half=2)
    for x, z in ((C - 14, 116), (C + 14, 116), (C - 14, 144), (C + 14, 144), (46, 160), (W - 47, 160), (30, 112), (W - 31, 112)): k.lamp(x, z, 0)
    for x, z, h in ((33, 156, 8), (W - 34, 156, 9), (50, 170, 8), (W - 51, 170, 8)): k.tree(x, z, 0, 'oak', h, 4)
    # ------------------------------------------------------------------------------------ the first step: rock below, masonry above, two falls
    step(k, 12, 58, W - 13, 100, 0, L1); step(k, 12, 8, W - 13, 60, 0, L1)
    for s in (-1, 1): fall(k, C + s * 34, 101, L1, 0)
    k.flight(C, 0, 100 + L1, L1, 'north', 5, rail=True)
    for z in range(94, 101): [g.set(C + q, y, z, AIR) for q in range(-5, 6) for y in range(L1 + 1, L1 + 7)]
    for a, b in ((14, C - 11), (C + 11, W - 15)):
        for x in range(a, b + 1): g.set(x, L1 + 1, 100, T.b if (x - a) % 5 == 0 else T.wl); g.set(x, L1 + 2, 100, T.sb()) if (x - a) % 5 == 0 else None
    for s in (-1, 1): k.tower(C + s * 9, 99, 3, 0, 30, belts=(12, 20), headh=5, foot=1.8, roof=17, n=4, floors=(12, 19, 25), win=6)
    for q in range(-7, 8):                                              # the arch between them, a walk over it
        c = 22 + int(round(3 * (1 - (q / 7) ** 2)))
        for z in (98, 99, 100): [g.set(C + q, y, z, T.b if y == c else W_.b) for y in range(c, 28)]; g.set(C + q, 28, z, '#pave' if z == 99 else T.b if q % 2 else T.sb()); [g.set(C + q, y, z, AIR) for y in range(L1 + 1, c)]
    # ------------------------------------------------------------------------------------ the lower court: the knights' house, the bower, the keep and the chapel
    knights(k); bower(k); berg(k, 34, 44)
    k.chapel(108, 46, L1) if False else None
    k.fountain(C, 78, L1, 5)
    for x, z in ((C - 13, 92), (C + 13, 92), (C - 13, 68), (C + 13, 68)): k.lamp(x, z, L1); 
    for s in (-1, 1): k.tree(C + s * 17, 80, L1, 'cypress', 10, 2); k.tree(C + s * 17, 86, L1, 'cypress', 9, 2); k.lawn(C + s * 11 - 3, 82, C + s * 11 + 3, 90, L1, hedge=True)
    # ------------------------------------------------------------------------------------ the second step, the palace
    step(k, 46, 10, 120, 56, L1, L2); k.flight(C, L1, 56 + L2 - L1, L2 - L1, 'north', 4, rail=True)
    for z in range(50, 57): [g.set(C + q, y, z, AIR) for q in range(-4, 5) for y in range(L2 + 1, L2 + 7)]
    for a, b in ((47, C - 7), (C + 7, 119)):
        for x in range(a, b + 1): g.set(x, L2 + 1, 56, T.b if (x - a) % 5 == 0 else T.wl); g.set(x, L2 + 2, 56, T.sb()) if (x - a) % 5 == 0 else None
    for s in (-1, 1): fall(k, C + s * 22, 57, L2, L1, basin=2)
    palas(k, P)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(3, fl(FY.bed)), (2, fl(FY.well)), (3, fl(FY.bed, tree='oak', h=7, flowers=('cornflower', 'azure_bluet', 'allium'))), (2, fl(FY.wagon)), (3, fl(FY.butts)), (2, fl(FY.stores)), (2, fl(FY.booth))]
    FY.fill(k, C, [(12, 102, W - 13, 174), (36, 60, W - 37, 98), (48, 44, 118, 56), (14, 58, 45, 61)], KD)
    k.gate = dict(z=178, half=2, y=(1, 7), under=(180, 192), x=C); k.start = (C, 1, D - 1)
    k.gunstand(33, 19, 178); k.gunstand(W - 34, 19, 178); k.gunstand(9, H, 156); k.gunstand(W - 10, H, 156); k.gunstand(9, H, 118); k.gunstand(W - 10, H, 118)
    return k


def step(k, x0, z0, x1, z1, y0, y1): k.podium(x0, z0, x1, z1, y0, y1, top='#pave', lean=4, rib=9)


def fall(k, x, z, y1, y0, basin=4):
    """Water out of an arch in the wall, down into a basin."""
    g = k.g; T = Mat('trim')
    for q in range(-3, 4):
        for y in range(y0, y1 + 1):
            for o in range(-2, 4): (g.set(x + q, y, z + o, T.b if abs(q) == 3 else '#rock') if o < 0 or abs(q) == 3 and o < 1 else g.set(x + q, y, z + o, AIR) if abs(q) < 3 else None)
    for q in (-1, 0, 1):
        g.set(x + q, y1 - 1, z - 1, 'water[level=0]'); g.set(x + q, y1, z - 1, T.sb('bottom')); g.set(x + q, y1 - 1, z, 'water[level=1]'); [g.set(x + q, y, z, 'water[level=8]') for y in range(y0 + 1, y1 - 1)]
    for q in (-2, 2): [g.set(x + q, y, z, '#rock') for y in range(y0, y1 + 1)]
    for q in range(-3, 4): g.set(x + q, y1, z, T.b)
    for q in range(-basin - 1, basin + 2):
        for o in range(0, basin + 1):
            e = abs(q) == basin + 1 or o == basin
            if o == 0 and abs(q) < 2: g.set(x + q, y0, z, 'water[level=0]'); continue
            if o == 0: continue
            g.set(x + q, y0, z + o, T.b if e else 'water[level=0]'); g.set(x + q, y0 + 1, z + o, T.sb() if e else AIR)


def redgate(k, H):
    """The gatehouse: red brick, corners of pale stone, stepped gables, two round towers with battlements; three arches one within another."""
    g = k.g; T = Mat('trim'); B_ = Mat('brick'); z0, z1 = 166, 178
    t = k.hall(C - 11, z0, C + 11, z1, 0, (10, 6, 6), bay=8, wide=2, plinth=2, pier=False, role='brick'); k.roof(C - 11, z0, C + 11, z1, t + 1, 'x', 1.7, 1, ends=(False, False), dormers=0)
    for s in (-1, 1): k.stonegable(C + s * 6, t, z1, 'south', 2, 5, 'brick', needles=False); k.stonegable(C + s * 6, t, z0, 'north', 2, 5, 'brick', needles=False)
    for s in (-1, 1):
        k.tower(C + s * 13, 177, 5, 0, 34, role='brick', belts=(10, 18), headh=7, n=4, a0=90, floors=(10, 16, 22, 28), door='north', roof=None); top = k.tower(C + s * 13, 177, 3, 35, 44, role='brick', belts=(), headh=3, foot=0, footh=0, n=4, a0=90, floors=(), roof=16)
    for q in range(-3, 4):
        for y in range(1, 9 - (abs(q) == 3)):
            for z in range(z0 - 2, z1 + 4): g.set(C + q, y, z, AIR)
        for z in range(z0 - 2, z1 + 4): g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, z1 + 1, 'south', 3, 7, 3, orders=1, pointed=True); k.arch(C, 0, z0, 'north', 3, 7, 2, orders=1, pointed=True)
    for z in range(z0 + 1, z1):
        for q in (-4, 4): [g.set(C + q, y, z, T.b if z % 4 == 0 else B_.b) for y in range(1, 10)]
    k.vault(C - 3, z0 + 1, C + 3, z1 - 1, 9, 2, 'z', bay=4, lamp=False)
    for z in (z0 + 3, z1 - 3): g.set(C, 7, z, lantern(k.P['lamp'], True)); g.put(C, 8, z, 'chain[axis=y,waterlogged=false]')
    for s in (-1, 1): k.banner(C + s * 7, 20, z1, 'south', long=8, w=1); k.oriel(C + s * 13, 14, 183, 'south', 0, 4, 'brick', tip=False)
    k.chest(C - 9, 11, z0 + 3, 'south'); k.chest(C + 9, 11, z0 + 3, 'south'); k.bed(C - 5, 11, z0 + 3, 'south'); k.bed(C + 5, 11, z0 + 3, 'south')
    for s in (-1, 1): [g.set(C + s * v, y, 175, AIR) for v in (8, 9, 10, 11) for y in (11, 12, 13)]


def knights(k):
    """The knights' house, along the west side: arcades on its ground floor, gables, a square stair tower."""
    g = k.g; t = k.hall(18, 62, 34, 96, L1, (8, 7, 6), bay=8, wide=2, plinth=2); k.roof(18, 62, 34, 96, t + 1, 'z', 1.9, 1, dormers=2, chim=((74, 1), (86, -1))); k.cloister(38, 64, 38, 94, L1, 'east', 5, 5, wide=4)
    for z in (69, 89): k.stonegable(34, t + 1, z, 'east', 2, 6)
    k.arch(34, L1, 79, 'east', 1, 5, 3, orders=1); k.arch(34, L1, 69, 'east', 0, 3, 3, orders=1)
    k.tower(18, 96, 4, 0, 46, belts=(14, 24, 34), headh=6, roof=22, n=4, foot=2, floors=(12, 20, 27, 33, 40), wh=4, win=8); k.tower(18, 62, 3, L1, 38, belts=(10,), headh=5, roof=16, n=4, foot=1.4, floors=())
    stairs(k, 21, 65, L1, (8, 7), 'south'); k.table(26, 70, 27, 80, L1 + 1); [k.chandelier(26, L1 + 7, z, 2) for z in (72, 86)]
    for z in (76, 82, 88): k.bed(22, L1 + 9, z, 'east'); k.chest(31, L1 + 9, z, 'west')
    k.shelves(30, 65, 31, 65, L1 + 16, 3); k.chest(22, L1 + 16, 92, 'north')
    for z in (70, 80, 90): g.set(26, L1 + 13, z, lantern(k.P['lamp'], True)) if not g.empty(26, L1 + 14, z) else None


def bower(k):
    """The bower, along the east side: smaller, with bays and a garden before it; the chapel's nave runs on from it."""
    g = k.g; x0, x1 = W - 35, W - 19; t = k.hall(x0, 66, x1, 92, L1, (8, 7, 6), bay=7, wide=2, plinth=2); k.roof(x0, 66, x1, 92, t + 1, 'z', 1.9, 1, dormers=2, chim=((79, 1),))
    for z in (73, 85): k.oriel(x0, L1 + 10, z, 'west', 1, 4, floors=2); k.stonegable(x0, t + 1, z, 'west', 2, 6)
    k.arch(x0, L1, 79, 'west', 1, 5, 3, orders=1)
    k.tower(x1, 92, 4, 0, 44, belts=(14, 24, 34), headh=6, roof=20, n=4, foot=2, floors=(12, 20, 27, 33, 38), wh=4, win=8); k.tower(x1, 66, 3, L1, 36, belts=(10,), headh=5, roof=15, n=4, foot=1.4, floors=())
    stairs(k, x1 - 4, 68, L1, (8, 7), 'south'); k.table(x0 + 6, 74, x0 + 7, 82, L1 + 1); k.chandelier(x0 + 7, L1 + 7, 78, 2)
    for z in (74, 80, 86): k.bed(x0 + 4, L1 + 9, z, 'east'); k.chest(x0 + 3, L1 + 9, z + 2, 'east')
    k.shelves(x0 + 3, 68, x0 + 6, 68, L1 + 16, 3); k.chest(x0 + 4, L1 + 16, 89, 'north')


def stairs(k, x, z, y, hs, f):
    """A straight stair from floor to floor, two wide, turning back above itself."""
    g = k.g; T = Mat('trim'); dz = 1 if f == 'south' else -1; back = OPP[f]
    for i, h in enumerate(hs):
        a = z if i % 2 == 0 else z + dz * (hs[0] - 1); d = dz if i % 2 == 0 else -dz; ff = f if i % 2 == 0 else back; X = x + (i % 2) * 2
        for j in range(h):
            for q in (0, 1): zz = a + d * j; g.set(X + q, y + j + 1, zz, T.st(ff)); g.put(X + q, y + j, zz, T.up(OPP[ff])) if j else None; [g.set(X + q, y + v, zz, AIR) for v in range(j + 2, j + 6)]
        y += h


def berg(k, cx, cz):
    """The keep that was never built (der Bergfried): a square shaft with corner turrets, on it an eight-sided tower, on that a spire; ninety over its court. The chapel leans against its foot to the east."""
    g = k.g; top = k.tower(cx, cz, 9, 0, 62, shape='sq', belts=(12, 24, 38), headh=8, head=2, roof=None, crown=True, n=4, foot=2.4, floors=(12, 20, 28, 36, 44, 54), wh=5, win=9)
    for x in (cx - 6, cx + 6): k.stepped(x, cz + 9, 'south', L1 + 1, 46)
    for z in (cz - 6, cz + 6): k.stepped(cx - 9, z, 'west', 1, 46)
    for a in (-1, 1):
        for b in (-1, 1): k.turret(cx + a * 11, cz + b * 11, 3, 52, 68, 14)
    t = k.tower(cx, cz, 6, 63, 84, shape='oct', belts=(8,), headh=6, roof=None, crown=False, n=8, a0=0, foot=0, footh=0, floors=(), wh=5, win=8); k.ring(cx, cz, 7, 72, 5); k.lanterned(cx, cz, 7, t, 34, needles=8)
    k.arch(cx, L1, cz + 9, 'south', 1, 5, 4, orders=1); k.flag(cx, t + 37, cz, 5, 7)
    for y, z in ((12, 38), (20, 38), (28, 38), (36, 38), (44, 38)): k.chest(cx - 5, y + 1, z, 'south'); k.chandelier(cx + 2, y + 7, cz + 1, 2)
    k.shelves(cx + 4, cz + 6, cx + 6, cz + 6, 21, 4); k.bed(cx + 5, 29, 40, 'south'); g.set(cx + 5, 37, 40, 'enchanting_table', {'id': 'minecraft:enchanting_table'})


def palas(k, P):
    """The palace: a long house of five floors, two gables to the court, a great arched balcony before the hall of the throne; a tower of eight sides at one end, the stair tower at the other."""
    g = k.g; Y = L2; W_, T = Mat('wall'), Mat('trim'); x0, x1, z0, z1 = 50, 116, 16, 40; m = C
    top = k.hall(x0, z0, x1, z1, Y, (9, 10, 8, 7), bay=8, wide=2, plinth=2); k.roof(x0, z0, x1, z1, top + 1, 'x', 1.8, 1, chim=((57, 1), (88, -1), (100, 1), (110, -1)))
    for x in (54, 90, 98, 106): k.stonegable(x, top + 1, z1, 'south', 2, 7)
    for x in (58, 70, 82, 94, 106): k.stonegable(x, top + 1, z0, 'north', 2, 7)
    k.crested(x0, z0, x1, z1, top + 1, 'ns', 7, 4)
    t2 = k.hall(m - 10, 36, m + 10, 47, Y, (9, 10, 8, 7, 5), bay=7, wide=3, sides='sew', plinth=2); k.roof(m - 10, 28, m + 10, 47, t2 + 1, 'z', 2.0, 2, ends=(False, True))
    for s in (-1, 1): k.tower(m + s * 11, 47, 3, Y, t2 + 8, belts=(9, 19, 27), headh=5, roof=20, n=4, foot=1.6, footh=6, floors=(), win=7)
    for q in range(-7, 8):                                              # two balconies one over the other, on columns
        for lv in (9, 19):
            for o in (1, 2, 3, 4): g.set(m + q, Y + lv, 47 + o, T.b if o < 4 else T.sb('top')); g.set(m + q, Y + lv + 1, 51, T.wl) if o == 4 else None
            if abs(q) == 7: [g.set(m + q, Y + lv + 1, 47 + o, T.wl) for o in (1, 2, 3, 4)]
        if q in (-7, -3, 3, 7): [g.set(m + q, y, 50, T.b if y in (Y + 1, Y + 8, Y + 10, Y + 18) else T.wl) for y in range(Y + 1, Y + 19) if y != Y + 9]
    for lv in (9, 19): [g.set(m + q, Y + lv + v, z, AIR) for q in (-1, 0, 1) for v in range(1, 6 - (q != 0)) for z in (45, 46, 47)]
    k.arch(m, Y, 47, 'south', 2, 6, 4, orders=1)
    for q in range(-2, 3): [g.set(m + q, y, z, AIR) for z in range(35, 46) for y in range(Y + 1, Y + 7)]
    for lv, hh in ((9, 6), (19, 5), (27, 5)): [g.set(m + q, Y + lv + v, z, AIR) for q in range(-3, 4) for z in (36, 37, 38, 39, 40) for v in range(1, hh)]
    # ---- its towers
    top3 = k.tower(118, 41, 6, 0, 84, belts=(21, 33, 45, 59), headh=8, roof=None, crown=False, n=4, foot=2.6, spiral=True, a0=45, wh=4, win=8, door=None); k.lanterned(118, 41, 7, top3, 38, needles=8); k.ring(118, 41, 7, 64, 5); [k.turret(118 + dx * 7, 41 + dz * 7, 2, 68, 76, 10) for dx, dz in ((1, 0), (0, -1), (0, 1))]
    k.arch(111, Y, 41, 'west', 0, 3, 7)
    k.tower(x0, z0, 4, Y, 74, shape='oct', belts=(10, 20, 30), headh=6, roof=26, n=4, foot=1.6, floors=(), wh=4, win=8); k.tower(x1, z0, 4, Y, 68, belts=(10, 20, 30), headh=6, roof=22, n=4, foot=1.6, floors=(), wh=4, win=8); k.tower(x0, z1, 3, Y, 62, belts=(10, 20, 30), headh=5, roof=19, n=4, foot=1.4, floors=(), wh=3, win=8)
    k.cloister(80 + 5, 44, 110, 44, Y, 'south', 5, 5, wide=4); k.bridge(43, 38, 50, 38, 41, 5, 1) if False else None
    k.bridge(43, 30, x0, 30, Y + 9, 5, 1)                               # from the palace into the keep, in the air
    for x in range(41, 53): [g.set(x, Y + 9 + v, 30, AIR) for v in (1, 2, 3)] if False else None
    # ---- within
    for x in range(x0 + 3, x1 - 2):
        for z in range(z0 + 2, z1 - 1): g.set(x, Y, z, 'polished_andesite' if (x // 2 + z // 2) % 2 else 'smooth_quartz')
    k.pillars([(x, z) for x in range(56, 112, 7) for z in (22, 34)], Y + 1, Y + 8); k.throne(56, Y, 28, 'east', 4, 4, back=6); k.carpet(63, 27, 111, 29, Y + 1); k.carpet(m - 1, 30, m + 1, 46, Y + 1)
    for x in (66, 80, 94, 108): k.chandelier(x, Y + 8, 28, 2)
    stairs(k, 108, 19, Y, (9, 10, 8), 'south')
    a = Y + 9                                                           # the singers' hall over it, from end to end
    for x in range(x0 + 3, 104): [g.set(x, a, z, '#floor' if (x + z) % 6 else 'dark_oak_planks') for z in range(z0 + 2, z1 - 1)]
    for x in range(58, 104, 9): k.chandelier(x, a + 9, 28, 3, 3)
    k.table(60, 21, 74, 22, a + 1); k.table(60, 34, 66, 35, a + 1); [k.chest(x, a + 1, 18, 'south') for x in (56, 78, 92)]; [k.banner(x, a + 8, 17, 'south', long=5, w=0) for x in (62, 72, 82, 92)]
    a = Y + 19                                                          # rooms, the library
    for x in (62, 76, 90):
        for z in range(z0 + 2, z1 - 1): [g.set(x, a + v, z, '#wall' if z not in (27, 28, 29) or v > 3 else AIR) for v in range(1, 8)]
    for x in (54, 66, 80, 94): k.bed(x + 1, a + 1, 19, 'north'); k.chest(x + 4, a + 1, 18, 'south'); g.set(x, a + 1, 18, 'bookshelf'); g.set(x, a + 2, 18, lantern(P['lamp'])); k.carpet(x, 22, x + 5, 33, a + 1); k.chandelier(x + 3, a + 7, 28, 1, 3)
    k.shelves(66, 38, 74, 38, a + 1, 4); k.shelves(92, 38, 102, 38, a + 1, 4); k.table(94, 31, 98, 32, a + 1)
    a = Y + 27
    for x, z in ((54, 19), (60, 37), (84, 19), (100, 37), (104, 19)): k.chest(x, a + 1, z, 'south' if z < 28 else 'north')
    for x in (56, 66, 76, 86, 96): g.set(x, a + 1, 19, *GW.BARREL)
    for x in range(56, 106, 10): g.set(x, a + 5, 28, lantern(P['lamp'], True)) if not g.empty(x, a + 6, 28) else g.set(x, a + 1, 28, lantern(P['lamp']))


CASTLES = {'folk': swan}
