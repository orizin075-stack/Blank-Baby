"""palace_dark.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the castle of an order, after the Marienburg, on a rock like Saint Michael's: an outer ward with armoury and hospital behind a wall of eight-sided towers; the middle castle on a ledge of the rock, the grand master's palace with its corner turrets
to one side, the great refectory to the other; a stair of two flights cut into the crag under a gate; and on the height, a hundred and ten over the moat, the cathedral with its flying arches. Dark stone, pale tuff at the edges, crimson roofs, violet light."""
import math, random
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_dark as GD
import fillyard as FY
import citywall as CW
import grandshift as SH
import quarter as QT

C, W = 86, 173
L1, Y = 13, 28


def order(P):
    """(the user: "サイズが統一されすぎてるかな") Not broad but high: a rock in the water like Saint Michael's, a wall round its foot, a village that climbs it on two ledges between the wall and the abbey - its one street a stair - the grand master's house and the great refectory hung on its flanks, and on the top the cathedral; the highest of all the castles."""
    k = Castle('castle', P, 81, frieze=('purple_glazed_terracotta chiseled_deepslate', dict(lay='two')), wall=('deepslate_bricks deepslate_tiles', dict(course=6)), base=('deepslate_tiles', dict()),
               rock=('tuff cobbled_deepslate deepslate cobbled_deepslate smooth_basalt blackstone', dict(wild=True, base=.3, cloud=1., foot=6, scale=3.5)), trim=('polished_tuff', dict()), roof=('crimson_planks polished_blackstone_bricks', dict(course=4)),
               floor=('polished_blackstone', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('purple_stained_glass_pane', dict()), pave=('polished_deepslate deepslate_tiles', dict(lay='tile')))
    k.stains = ('blue', 'purple', 'magenta', 'red'); k.hangs = (8, 'purple_wool', 'black_wool', 'gold_block'); k.slim = (1.12, 1.0); k.ball = 'amethyst_block'
    k.roles['crystal'] = (['amethyst_block'], dict(foot=0, base=.3, cloud=.4, scale=3, eave=0))
    g = k.g; W_, T, BS = Mat('wall'), Mat('trim'), Mat('base'); H = 12; CZ = 78; k.mid = (C, CZ); L = lattice(41); ZF = CZ + 72; R = random.Random(5)
    O = CW.oval(C, CZ, 68, 72, 2.2); D = CW.field(O, C - 84, CZ - 88, C + 84, CZ + 88)
    # ------------------------------------------------------------------------------------ the water it stands in, sands about it, a causeway
    for (x, z), (d, u) in D.items():
        m = (float(L[x // 7 & 63, 2, z // 7 & 63]) - .5) * 6
        if d >= 0: g.set(x, 0, z, '#pave')
        elif d > -12 - m: g.set(x, 0, z, '#rock' if d > -2.4 else 'water[level=0]')
        k.floors[(x, z)] = 0
    for z in range(ZF - 4, ZF + 17):
        for q in range(-5, 6):
            g.set(C + q, 0, z, T.b if abs(q) == 5 else '#pave'); k.floors[(C + q, z)] = 0
            if abs(q) == 5 and z > ZF: g.set(C + q, 1, z, T.b); g.set(C + q, 2, z, T.b if z % 6 == 4 else T.wl); (g.set(C + q, 3, z, T.b), g.set(C + q, 4, z, 'soul_lantern[hanging=false,waterlogged=false]')) if z % 6 == 4 else None
    # ------------------------------------------------------------------------------------ the wall at its foot and its eight-sided towers
    CW.ring(k, D, 0, H, 4)
    n = 13
    for i in range(n):
        t = (i + .5) / n * 2 * math.pi; u, v = math.cos(t), math.sin(t); r_ = (abs(u) ** 2.2 + abs(v) ** 2.2) ** (-1 / 2.2); x, z = round(C + u * r_ * 66), round(CZ + v * r_ * 70)
        if abs(x - C) < 20 and z > CZ: continue
        r, h, rf = R.choice(((4, 18, 13), (4, 22, 17), (5, 26, 20), (6, 32, 25))); f = 'south' if v < -.7 else 'north' if v > .7 else 'east' if u < 0 else 'west'; t_ = k.tower(x, z, r, 0, h, shape='oct', belts=(12, 22), headh=6 if r > 4 else 5, foot=2, footh=7, n=4, a0=0, win=7, roof=None if r == 6 else rf, crown=False, floors=(6, 12, 18, 24), door=f)
        k.lanterned(x, z, r + 1, t_, rf, light='soul_lantern[hanging=false,waterlogged=false]') if r == 6 else None
    with SH.at(k, 0, 0, ZF - 183): gate(k, 14)
    CW.climb(k, C - 24, ZF - 8, 0, H, 'west')
    # ------------------------------------------------------------------------------------ the rock in three ledges
    e1, e2, e3 = CW.oval(C, CZ - 4, 51, 56, 2.2), CW.oval(C, CZ - 8, 43, 47, 2.6), CW.oval(C, CZ - 22, 33, 41, 2.6); Y1, Y2, Y3 = 11, 23, 38
    k.crag(lambda x, z: min(e1(x, z)[0], 122 - z), Y1, reach=6, x0=C - 60, x1=C + 60, z0=CZ - 70, z1=134, seed=7, rough=1.8)
    k.crag(lambda x, z: min(e2(x, z)[0], 108 - z), Y2, reach=4, x0=C - 52, x1=C + 52, z0=CZ - 66, z1=118, seed=11, rough=1.6)
    k.crag(lambda x, z: min(e3(x, z)[0], 88 - z), Y3, reach=5, x0=C - 44, x1=C + 44, z0=CZ - 70, z1=102, seed=13, rough=1.4)
    def rise(x, z, y0, y1, w):                                          # a stair cut into the rock, lamps on its cheeks
        for i in range(y1 - y0):
            zz = z + (y1 - y0) - i; y = y0 + i + 1
            for q in range(-w - 1, w + 2):
                if abs(q) <= w: g.set(x + q, y, zz, T.st('north')); [g.set(x + q, h, zz, BS.b) for h in range(y0, y)]; [g.set(x + q, h, zz, AIR) for h in range(y + 1, y + 9)]
                else: [g.set(x + q, h, zz, BS.b) for h in range(y0, y + 2)]; g.set(x + q, y + 2, zz, T.b if i % 4 == 0 else T.sb()); (g.set(x + q, y + 3, zz, T.b), g.set(x + q, y + 4, zz, 'soul_lantern[hanging=false,waterlogged=false]')) if i % 4 == 0 else None
        for q in range(-w - 1, w + 2):
            for zz in range(z - 6, z + 1): g.set(x + q, y1, zz, '#pave'); [g.set(x + q, h, zz, AIR) for h in range(y1 + 1, y1 + 8)]; [g.put(x + q, h, zz, BS.b) for h in range(y0, y1)]
        for q in range(-w, w + 1): [g.set(x + q, y0, zz, '#pave') for zz in range(z + y1 - y0 + 1, z + y1 - y0 + 4)]
    rise(C, 122, 0, Y1, 4); rise(C - 24, 107, Y1, Y2, 3); rise(C, 87, Y2, Y3, 4)
    # ------------------------------------------------------------------------------------ on the height the cathedral
    old = GD.C
    try: GD.C = C; GD.church(k, Y3, P)
    finally: GD.C = old
    for x in range(C - 34, C + 35):                                     # breastworks where it falls away
        for z in range(CZ - 64, 92):
            if g.get(x, Y3, z) == '#pave' and g.empty(x, Y3 + 1, z) and not (z > 82 and abs(x - C) < 6) and any((g.get(x + a, Y3, z + b) or AIR) == AIR for a, b in DIRS.values()): g.set(x, Y3 + 1, z, T.b if (x + z) % 5 == 0 else T.wl); g.set(x, Y3 + 2, z, T.sb()) if (x + z) % 5 == 0 else None
    # ------------------------------------------------------------------------------------ hung on its flanks: the refectory, the grand master's tower
    flank(k, C - 37, 72, Y2, P); flank2(k, C + 37, 70, Y2, P)
    # ------------------------------------------------------------------------------------ crystals in the clefts; the village on the ledges and behind the wall
    for a, r_ in ((20, 47), (48, 50), (-15, 47), (-40, 46), (200, 47), (165, 48), (220, 46), (140, 50), (-70, 48), (-105, 49)):
        b = math.radians(a); x, z = round(C + math.cos(b) * r_), round(CZ - 6 + math.sin(b) * r_ * 1.08); t = max((q for q in range(0, 40) if not g.empty(x, q, z)), default=0)
        for i in range(5): c = i * 1.45; k.horn([(x, t, z), (x + math.cos(c) * 2, t + 4 + i % 2 * 3, z + math.sin(c) * 2)], 'crystal', .9, .3)
    k.gate = dict(z=ZF - 1, half=2, y=(1, 7), under=(ZF + 2, ZF + 12), x=C); k.start = (C, 1, ZF + 15)
    for x, z, y in ((C - 9, 114, Y1), (C + 9, 114, Y1), (C + 8, 105, Y2), (C - 8, 105, Y2), (C - 9, 138, 0), (C + 9, 138, 0)): k.lamp(x, z, y)
    QT.pack(k, [(C - 70, CZ - 72, C + 70, ZF - 6)], keep=[(C - 5, 122, C + 5, ZF), (C - 6, 112, C + 6, 122), (C - 28, 101, C + 6, 107)], seed=5, most=40, high=34)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, fl(FY.stores)), (3, tombs), (1, fl(FY.crate)), (2, fl(FY.bed, tree='dead', h=7, soil='podzol[snowy=false]', flowers=('wither_rose', 'allium', 'fern'), hedge=None)), (2, fl(FY.booth)), (1, fl(FY.crate)), (2, fl(FY.well))]
    FY.fill(k, C, [(C - 70, CZ - 72, C + 70, ZF - 6)], KD, gap=1, pairs=False)
    k.gunstand(C - 34, H, round(CZ + 72 * (1 - (34 / 68) ** 2.2) ** (1 / 2.2)) - 2, 1); k.gunstand(C + 34, H, round(CZ + 72 * (1 - (34 / 68) ** 2.2) ** (1 / 2.2)) - 2, 1)
    return k


def flank(k, cx, cz, y, P):
    """The grand master's house: a tower of five floors against the rock, turrets hung on its corners."""
    g = k.g; x0, x1, z0, z1 = cx - 8, cx + 8, cz - 10, cz + 10; [g.set(x, h, z, '#base') for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for h in range(0, y) if g.empty(x, h, z)]
    t = k.hall(x0, z0, x1, z1, y, (8, 7, 7, 6), bay=6, wide=1, plinth=2); k.roof(x0 + 1, z0 + 1, x1 - 1, z1 - 1, t + 1, 'z', 2.2, 0, ends=(False, False)); gabled(k, x0, x1, z1, t, 'south'); gabled(k, x0, x1, z0, t, 'north')
    for x in (x0, x1):
        for z in (z0, z1): k.turret(x, z, 2, t - 7, t + 5, 11)
    k.arch(cx, y, z1, 'south', 1, 5, 3, orders=1, pointed=True)
    import palace_west as PW
    PW.stairs(k, x0 + 3, z0 + 3, y, (8, 7, 7), 'south'); k.table(cx + 2, cz - 3, cx + 3, cz + 4, y + 1); k.chandelier(cx + 1, y + 7, cz + 2, 2); k.shelves(x1 - 2, cz - 4, x1 - 2, cz + 4, y + 9, 4); k.bed(x1 - 3, y + 16, cz + 2, 'west'); k.chest(x1 - 3, y + 16, cz + 5, 'west'); k.chest(x1 - 3, y + 9, z1 - 3, 'west'); k.chest(x1 - 3, y + 1, z0 + 3, 'south'); k.chest(x1 - 3, y + 23, cz, 'west')


def flank2(k, cx, cz, y, P):
    """The great refectory on the other flank: one high room, tall lights in colours, its foot on arches down the rock."""
    g = k.g; x0, x1, z0, z1 = cx - 7, cx + 7, cz - 15, cz + 12; [g.set(x, h, z, '#base') for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for h in range(0, y) if g.empty(x, h, z)]
    t = k.hall(x0, z0, x1, z1, y, (17,), bay=7, wide=1, plinth=2, sides=''); k.roof(x0 + 1, z0 + 1, x1 - 1, z1 - 1, t + 1, 'z', 2.2, 0, ends=(False, False)); gabled(k, x0, x1, z1, t, 'south'); gabled(k, x0, x1, z0, t, 'north')
    for z in range(z0 + 5, z1 - 2, 7): [k.lancet(x, y + 5, z, f, 1, 9, GD.GL) for x, f in ((x0, 'west'), (x1, 'east'))]
    for z in range(z0 + 1, z1, 7): k.stepped(x1, z, 'east', y - 8, t - 1, n=2)
    k.arch(cx, y, z1, 'south', 1, 5, 3, orders=1, pointed=True); [k.table(cx + s * 3, z0 + 5, cx + s * 3, z1 - 7, y + 1) for s in (-1, 1)]; [k.chandelier(cx, y + 15, z, 5, 2) for z in (cz - 6, cz + 5)]; [k.chest(cx + s * 4, y + 1, z0 + 3, 'south') for s in (-1, 1)]


def tombs(k, x, z, y, r):
    """Stones of the order's dead in two rows about a little lantern of the dead."""
    g = k.g; T = Mat('trim')
    for a in range(-r, r + 1):
        for b in range(-r, r + 1): g.set(x + a, y, z + b, 'podzol[snowy=false]')
    for a in (-2, 2):
        for b in (-2, 0, 2): g.set(x + a, y + 1, z + b, 'chiseled_deepslate' if b else 'cobbled_deepslate_wall'); g.set(x + a, y + 2, z + b, T.sb()) if b else None
    g.set(x, y + 1, z, T.b); g.set(x, y + 2, z, T.wl); g.set(x, y + 3, z, 'soul_lantern[hanging=false,waterlogged=false]')


def gate(k, H):
    """The gatehouse: two great towers of eight sides, a gable stepped with needles, lancets, a pointed way under it."""
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); z0, z1 = 170, 182
    t = k.hall(C - 10, z0, C + 10, z1, 0, (11, 7, 6), bay=7, wide=1, plinth=2, pier=False); k.roof(C - 10, z0, C + 10, z1, t + 1, 'z', 2.0, 1)
    for s in (-1, 1): a = k.tower(C + s * 13, 181, 6, 0, 36, shape='oct', belts=(11, 23), headh=7, roof=None, crown=False, n=4, a0=0, foot=2.2, floors=(11, 18, 24, 30), door='north', win=8, wh=4); k.lanterned(C + s * 13, 181, 7, a, 32, light='soul_lantern[hanging=false,waterlogged=false]')
    for q in range(-3, 4):
        for z in range(z0 - 2, z1 + 4): [g.set(C + q, y, z, AIR) for y in range(1, 10 - abs(q))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, z1 + 1, 'south', 3, 8, 3, orders=2, pointed=True); k.arch(C, 0, z0, 'north', 3, 8, 2, orders=1, pointed=True)
    for s in (-1, 1): k.lancet(C + s * 4, 13, z1, 'south', 1, 8, GD.GL)
    k.lancet(C, 13, z1, 'south', 1, 9, GD.GL); [k.pinnacle(C + s * 10, z1, t + 1, 8) for s in (-1, 1)]
    for s in (-1, 1): [g.set(C + s * v, y, 179, AIR) for v in (7, 8, 9, 10) for y in (12, 13, 14)]
    for z in (z0 + 3, z1 - 3): g.set(C, 7, z, 'soul_lantern[hanging=true,waterlogged=false]'); [g.put(C, y, z, 'chain[axis=y,waterlogged=false]') for y in (8, 9)]
    k.chest(C - 7, 12, z0 + 3, 'south'); k.chest(C + 7, 12, z0 + 3, 'south'); k.bed(C - 4, 12, z0 + 3, 'south'); k.bed(C + 4, 12, z0 + 3, 'south')


def gabled(k, x0, x1, z, y, f, role='wall'):
    """A gable of blind lancets that goes up in steps, a needle on each (as all along the Baltic)."""
    g = k.g; T, W_ = Mat('trim'), Mat(role); m = (x0 + x1) / 2; n = (x1 - x0) / 2; o = 1 if f == 'south' else -1; top = 0
    for x in range(x0, x1 + 1):
        s = int(abs(x - m) // 3); h = max(2, int((n / 3 - s) * 6) + 1); top = max(top, h)
        for v in range(1, h + 1): g.set(x, y + v, z, W_.b); g.set(x, y + v, z - o, W_.b)
        g.set(x, y + h + 1, z, T.sb()); g.set(x, y + h + 1, z - o, T.sb())
        if int(abs(x - m)) % 3 == 1 and h > 5: [g.set(x, y + v, z, AIR) for v in range(2, h - 1)]; g.set(x, y + 2, z, T.st('north' if f == 'south' else 'south'))
        if abs(x - m) % 3 == 0 and abs(x - m) or x in (x0, x1): k.pinnacle(x, z, y + h + 1, 4)
    k.pinnacle(int(m), z, y + top + 1, 7)


def house(k, x0, z0, w, d, s):
    """A long house of the outer ward: two floors, a high roof, stepped gables to front and back."""
    g = k.g; x1, z1 = x0 + w, z0 + d; t = k.hall(x0, z0, x1, z1, 0, (7, 6), bay=6, wide=1, plinth=2); k.roof(x0, z0, x1, z1, t + 1, 'z', 2.0, 0, ends=(False, False), dormers=2)
    gabled(k, x0, x1, z1, t, 'south'); gabled(k, x0, x1, z0, t, 'north'); X, f = (x1, 'east') if s < 0 else (x0, 'west'); [k.arch(X, 0, z0 + v, f, 1, 5, 3, orders=1, pointed=True) for v in (8, 19)]
    x = x0 + 2
    for v in range(1, 9): g.set(x0 + 9, v, z0 + 2, S('ladder', facing='south', waterlogged='false')) if v < 8 else g.set(x0 + 9, v, z0 + 2, AIR)
    k.table(x0 + 8, z0 + 8, x0 + 9, z0 + 16, 1); k.chest(x0 + 3, 1, z0 + 3, 'south'); k.chest(x1 - 3, 1, z1 - 3, 'north'); k.shelves(x0 + 3, z1 - 2, x0 + 7, z1 - 2, 1, 3)
    for z in range(z0 + 5, z1 - 3, 5): k.bed(x0 + 3, 8, z, 'east'); k.bed(x1 - 3, 8, z, 'west')
    k.chest(x0 + 4, 8, z1 - 3, 'north'); k.chest(x1 - 4, 8, z1 - 3, 'north'); [k.chandelier((x0 + x1) // 2, 6, z, 1) for z in (z0 + 7, z0 + 19)]


def master(k, x0, z0):
    """The grand master's palace: three floors of tall lights, turrets hung on its corners, a parapet on corbels, a high roof."""
    g = k.g; x1, z1 = x0 + 20, z0 + 34; t = k.hall(x0, z0, x1, z1, L1, (9, 9, 8), bay=7, wide=1, plinth=2)
    k.roof(x0 + 1, z0 + 1, x1 - 1, z1 - 1, t + 1, 'z', 2.0, 0, ends=(False, False)); gabled(k, x0, x1, z1, t, 'south'); gabled(k, x0, x1, z0, t, 'north')
    for x in (x0, x1):
        for z in (z0, z1): k.turret(x, z, 3, t - 9, t + 7, 14)
    for z in (z0 + 10, z0 + 24): k.lancet(x1, L1 + 11, z, 'east', 1, 7, GD.GL); k.lancet(x0, L1 + 11, z, 'west', 1, 7, GD.GL)
    k.arch(x0 + 11, L1, z1, 'south', 1, 6, 4, orders=2, pointed=True)
    import palace_west as PW
    PW.stairs(k, x0 + 3, z0 + 3, L1, (9, 9), 'south'); k.table(x0 + 11, z0 + 8, x0 + 12, z0 + 16, L1 + 1); [k.chandelier(x0 + 11, L1 + 8, z, 2) for z in (z0 + 12, z0 + 25)]; k.carpet(x0 + 11, z0 + 19, x0 + 12, z1 - 2, L1 + 1, 'purple_wool')
    a = L1 + 9; k.pillars([(x0 + 10, z) for z in (z0 + 10, z0 + 17, z0 + 24)], a + 1, a + 8); k.shelves(x1 - 2, z0 + 18, x1 - 2, z0 + 22, a + 1, 4); k.table(x0 + 13, z0 + 5, x0 + 15, z0 + 6, a + 1); k.chest(x1 - 3, a + 1, z0 + 3, 'south'); k.chest(x0 + 4, a + 1, z1 - 3, 'north'); g.set(x1 - 4, a + 1, z1 - 4, 'enchanting_table', {'id': 'minecraft:enchanting_table'})
    b = L1 + 18; [k.bed(x1 - 3, b + 1, z, 'west') for z in (z0 + 6, z0 + 12, z0 + 26)]; k.chest(x0 + 3, b + 1, z1 - 4, 'east'); k.chest(x1 - 3, b + 1, z1 - 4, 'west'); [k.chandelier(x0 + 10, y + 7, z0 + 20, 1) for y in (a, b)]


def refectory(k, x0, z0):
    """The great refectory: one hall eighteen high, its vault on slender columns down the middle, spread like palms; tall lights in colours between buttresses; under it the cellar."""
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); x1, z1 = x0 + 18, z0 + 42; t = k.hall(x0, z0, x1, z1, L1, (19,), bay=7, wide=1, plinth=2, sides='', attic=True)
    k.roof(x0 + 1, z0 + 1, x1 - 1, z1 - 1, t + 1, 'z', 2.0, 0, ends=(False, False)); gabled(k, x0, x1, z1, t, 'south'); gabled(k, x0, x1, z0, t, 'north')
    for z in range(z0 + 5, z1 - 2, 8):
        for x, f in ((x0, 'west'), (x1, 'east')): k.lancet(x, L1 + 5, z, f, 1, 10, GD.GL)
    for z in range(z0 + 1, z1, 8):
        for x, f in ((x0, 'west'), (x1, 'east')): k.stepped(x, z, f, L1 + 1, t - 1, n=2)
    m = (x0 + x1) // 2
    for z in range(z0 + 9, z1 - 4, 8):
        for v in range(1, 13): g.set(m, L1 + v, z, T.b if v in (1, 12) else T.wl)
        for i in range(1, 7):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                p = (m + dx * i, L1 + 12 + min(6, int(6 * (i / 6) ** .6 + .5)), z + dz * i)
                if x0 + 1 < p[0] < x1 - 1 and z0 + 1 < p[2] < z1 - 1: g.put(*p, T.b)
    k.arch(m, L1, z1, 'south', 1, 5, 3, orders=1, pointed=True)
    for s in (-1, 1): k.table(m + s * 4, z0 + 7, m + s * 4, z1 - 8, L1 + 1) if False else [k.table(m + s * 4, a, m + s * 4, a + 6, L1 + 1) for a in (z0 + 5, z0 + 23, z0 + 32)]
    [k.chandelier(m + s * 4, L1 + 17, z, 6, 2) for s in (-1, 1) for z in (z0 + 12, z0 + 30)]
    for z in (z0 + 3, z1 - 3): [k.chest(m + s * 6, L1 + 1, z, 'south' if z < z0 + 9 else 'north') for s in (-1, 1)]


CASTLES = {'dark': order}
