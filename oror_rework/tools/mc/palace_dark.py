"""palace_dark.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the castle of an order, after the Marienburg, on a rock like Saint Michael's: an outer ward with armoury and hospital behind a wall of eight-sided towers; the middle castle on a ledge of the rock, the grand master's palace with its corner turrets
to one side, the great refectory to the other; a stair of two flights cut into the crag under a gate; and on the height, a hundred and ten over the moat, the cathedral with its flying arches. A gallery on tall arches runs from the palace out to a tower in the wall (at the Marienburg the Dansker). Dark stone, pale tuff at the edges, crimson roofs, violet light."""
import math
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_dark as GD
import fillyard as FY

C, W, D = 75, 151, 201
L1, Y = 13, 28


def order(P):
    k = Castle('castle', P, 81, frieze=('purple_glazed_terracotta chiseled_deepslate', dict(lay='two')), wall=('deepslate_bricks deepslate_tiles', dict(course=6)), base=('deepslate_tiles', dict()),
               rock=('tuff cobbled_deepslate deepslate cobbled_deepslate smooth_basalt blackstone', dict(wild=True, base=.3, cloud=1., foot=6, scale=3.5)), trim=('polished_tuff', dict()), roof=('crimson_planks polished_blackstone_bricks', dict(course=4)),
               floor=('polished_blackstone', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('purple_stained_glass_pane', dict()), pave=('polished_deepslate deepslate_tiles', dict(lay='tile')))
    k.stains = ('blue', 'purple', 'magenta', 'red'); k.hangs = (8, 'purple_wool', 'black_wool', 'gold_block'); k.slim = (1.12, 1.0); k.ball = 'amethyst_block'; k.mid = (C, 100)
    k.roles['crystal'] = (['amethyst_block'], dict(foot=0, base=.3, cloud=.4, scale=3, eave=0))
    g = k.g; W_, T, BS = Mat('wall'), Mat('trim'), Mat('base'); H = 14
    k.pave(8, 100, W - 9, 182, 0, '#pave')
    # ------------------------------------------------------------------------------------ the rock in two ledges
    k.crag(lambda x, z: min(60 - abs(x - C), z - 12, 124 - z, (z - 12 + 60 - abs(x - C)) * .7 - 8), L1, reach=8, x0=5, x1=W - 6, z0=4, z1=140, seed=7)
    k.crag(lambda x, z: min(31 - abs(x - C), z - 9, 83 - z), Y, reach=13, x0=22, x1=W - 23, z0=4, z1=104, seed=11)
    # ------------------------------------------------------------------------------------ the moat, the bridge
    for x in range(4, W - 4):
        for z in range(184, 196):
            e = x in (4, W - 5) or z in (184, 195); g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0; g.set(x, 1, z, T.b if x % 6 == 0 else T.wl) if z == 195 and abs(x - C) > 5 else None
    for z in range(182, D):
        for q in range(-5, 6):
            g.set(C + q, 0, z, T.b if abs(q) == 5 else '#pave'); k.floors[(C + q, z)] = 0
            if abs(q) == 5: g.set(C + q, 1, z, T.b); g.set(C + q, 2, z, T.b if z % 6 == 4 else T.wl); (g.set(C + q, 3, z, T.b), g.set(C + q, 4, z, 'soul_lantern[hanging=false,waterlogged=false]')) if z % 6 == 4 else None
    # ------------------------------------------------------------------------------------ the outer wall
    k.curtain(8, 181, W - 9, 181, 0, H, 'south', bay=9, stairs=((18, 1), (114, -1))); k.curtain(8, 104, 8, 181, 0, H, 'west', bay=9); k.curtain(W - 9, 181, W - 9, 104, 0, H, 'east', bay=9)
    for x, h, rf in ((10, 34, 30), (W - 11, 38, 32)): t = k.tower(x, 180, 6, 0, h, shape='oct', belts=(12, 24), headh=6, roof=None, crown=False, n=4, a0=0, foot=2.2, floors=(7, 14, 21, 28), door='north'); k.lanterned(x, 180, 7, t, rf, light='soul_lantern[hanging=false,waterlogged=false]')
    for x in (36, W - 37): t = k.tower(x, 181, 4, 0, 24, shape='oct', belts=(12,), headh=5, roof=19, n=4, a0=0, foot=2, floors=(7, 14, 19), door='north')
    for z, h in ((142, 26), (104, 30)):
        for x in (9, W - 10): k.tower(x, z, 5, 0, h, shape='oct', belts=(12, 20), headh=6, roof=22, n=4, a0=0, foot=2, floors=(7, 14, 21), door='east' if x < C else 'west')
    gate(k, H)
    # ------------------------------------------------------------------------------------ the outer ward: armoury and hospital, steep gables stepped like stairs
    for s in (-1, 1): house(k, 18 if s < 0 else W - 36, 146, 17, 26, s)
    k.masu(C - 11, 148, C + 11, 166, 0, 8, 'w', 155, half=2)
    # ------------------------------------------------------------------------------------ the first flight, the middle castle
    k.flight(C, 0, 124 + L1, L1, 'north', 5, rail=True)
    for z in range(116, 126): [g.set(C + q, L1 + v, z, AIR) for q in range(-5, 6) for v in range(1, 7)]
    for z in range(118, 126): [g.set(C + q, L1, z, '#pave') for q in range(-5, 6)]
    for s in (-1, 1): k.tower(C + s * 9, 122, 4, 4, 38, shape='oct', belts=(12, 22), headh=5, roof=19, n=4, a0=0, foot=0, footh=0, floors=(L1, 21, 28), win=7)
    for q in range(-6, 7):
        c = 23 + int(round(4 * (1 - abs(q) / 6.)))
        for z in (121, 122, 123): [g.set(C + q, y, z, T.b if y == c else W_.b) for y in range(c, 31)]; g.set(C + q, 31, z, '#pave' if z == 122 else T.b if q % 2 else T.sb())
    k.lancet(C, 27, 123, 'south', 0, 2, GD.GL) if False else None
    master(k, 18, 64); refectory(k, W - 36, 60)
    # ------------------------------------------------------------------------------------ the second flight, cut into the crag; the cathedral
    n = Y - L1; z0 = 82 + n
    for i in range(n):
        z = z0 - i; y = L1 + i + 1
        for q in range(-5, 6):
            if abs(q) < 5: g.set(C + q, y, z, T.st('north')); [g.set(C + q, h, z, BS.b) for h in range(L1, y)]; [g.set(C + q, h, z, AIR) for h in range(y + 1, y + 9)]
            else: [g.set(C + q, h, z, BS.b) for h in range(L1, y + 2)]; g.set(C + q, y + 2, z, T.b if i % 4 == 0 else T.sb()); (g.set(C + q, y + 3, z, T.b), g.set(C + q, y + 4, z, 'soul_lantern[hanging=false,waterlogged=false]')) if i % 4 == 0 else None
    for z in range(z0 + 1, 118): [g.set(C + q, L1, z, '#pave') for q in range(-5, 6)]
    old = GD.C
    try: GD.C = C; GD.church(k, Y, P)
    finally: GD.C = old
    for x in range(C - 31, C + 32):                                     # a parapet where the height falls away
        for z in range(9, 84):
            d = min(31 - abs(x - C), z - 9, 83 - z)
            if d == 0 and g.empty(x, Y + 1, z) and not (z > 80 and abs(x - C) < 6): g.set(x, Y + 1, z, T.b if (x + z) % 5 == 0 else T.wl); g.set(x, Y + 2, z, T.sb()) if (x + z) % 5 == 0 else None
    for x in range(14, W - 14):                                         # and along the ledge's front
        if g.get(x, L1, 124) == '#pave' and g.empty(x, L1 + 1, 124) and abs(x - C) > 5: g.set(x, L1 + 1, 124, T.b if x % 5 == 0 else T.wl); g.set(x, L1 + 2, 124, T.sb()) if x % 5 == 0 else None
    # ------------------------------------------------------------------------------------ dead trees, crystals in the clefts, what stands about
    for x, z, h, r in ((20, 134, 10, 6), (W - 21, 134, 10, 6), (50, 172, 9, 5), (W - 51, 172, 9, 5)): k.tree(x, z, 0, 'dead', h, r)
    for x, z in ((40, 108), (W - 41, 108), (46, 90), (W - 47, 88), (18, 128), (W - 19, 127), (30, 40), (W - 31, 36), (22, 30), (W - 23, 52)):
        t = max((q for q in range(0, 28) if not g.empty(x, q, z)), default=0)
        for i in range(5): a = i * 1.45; k.horn([(x, t, z), (x + math.cos(a) * 2, t + 4 + i % 2 * 3, z + math.sin(a) * 2)], 'crystal', .9, .3)
    for x, z, y in ((C - 14, 114, L1), (C + 14, 114, L1), (C - 14, 102, L1), (C + 14, 102, L1), (C - 14, 142, 0), (C + 14, 142, 0), (C - 14, 172, 0), (C + 14, 172, 0)): k.lamp(x, z, y)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(3, fl(FY.bed, tree='dead', h=7, soil='podzol[snowy=false]', flowers=('wither_rose', 'allium', 'fern'), hedge='azalea_leaves')), (2, fl(FY.stores)), (3, tombs), (2, fl(FY.well)), (2, fl(FY.wagon)), (3, fl(FY.butts)), (2, fl(FY.booth))]
    FY.fill(k, C, [(13, 126, W - 14, 178), (14, 58, W - 15, 122)], KD)
    k.gate = dict(z=182, half=2, y=(1, 7), under=(184, 194), x=C); k.start = (C, 1, D - 1)
    k.gunstand(36, 24 if False else H, 178, 1) if False else None; k.gunstand(24, H, 180, 1); k.gunstand(W - 25, H, 180, 1); k.gunstand(10, H, 124, 1); k.gunstand(W - 11, H, 124, 1)
    return k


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
    k.arch(x1, L1, z0 + 17, 'east', 1, 6, 4, orders=2, pointed=True)
    import palace_west as PW
    PW.stairs(k, x0 + 3, z0 + 3, L1, (9, 9), 'south'); k.table(x0 + 11, z0 + 8, x0 + 12, z0 + 16, L1 + 1); [k.chandelier(x0 + 11, L1 + 8, z, 2) for z in (z0 + 12, z0 + 25)]; k.carpet(x0 + 5, z0 + 17, x1 - 2, z0 + 18, L1 + 1, 'purple_wool')
    a = L1 + 9; k.pillars([(x0 + 10, z) for z in (z0 + 10, z0 + 17, z0 + 24)], a + 1, a + 8); k.shelves(x1 - 2, z0 + 18, x1 - 2, z0 + 22, a + 1, 4); k.table(x0 + 13, z0 + 5, x0 + 15, z0 + 6, a + 1); k.chest(x1 - 3, a + 1, z0 + 3, 'south'); k.chest(x0 + 4, a + 1, z1 - 3, 'north'); g.set(x1 - 4, a + 1, z1 - 4, 'enchanting_table', {'id': 'minecraft:enchanting_table'})
    b = L1 + 18; [k.bed(x1 - 3, b + 1, z, 'west') for z in (z0 + 6, z0 + 12, z0 + 26)]; k.chest(x0 + 3, b + 1, z1 - 4, 'east'); k.chest(x1 - 3, b + 1, z1 - 4, 'west'); [k.chandelier(x0 + 10, y + 7, z0 + 20, 1) for y in (a, b)]
    # the gallery on arches out to the tower in the wall
    k.bridge(9, 109, x0 + 4, 109, L1 + 6, 5, 1) if False else None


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
    k.arch(x0, L1, z0 + 17, 'west', 1, 6, 4, orders=2, pointed=True); k.arch(m, L1, z1, 'south', 1, 5, 3, orders=1, pointed=True)
    for s in (-1, 1): k.table(m + s * 4, z0 + 7, m + s * 4, z1 - 8, L1 + 1) if False else [k.table(m + s * 4, a, m + s * 4, a + 6, L1 + 1) for a in (z0 + 5, z0 + 23, z0 + 32)]
    [k.chandelier(m + s * 4, L1 + 17, z, 6, 2) for s in (-1, 1) for z in (z0 + 12, z0 + 30)]
    for z in (z0 + 3, z1 - 3): [k.chest(m + s * 6, L1 + 1, z, 'south' if z < z0 + 9 else 'north') for s in (-1, 1)]


CASTLES = {'dark': order}
