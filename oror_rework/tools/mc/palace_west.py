"""palace_west.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): Neuschwanstein as its king meant it, before the money ran out: with the great keep and the chapel in the upper court that were never built. It climbs: a bridge over the moat; the gatehouse of red brick between
round towers; a ward with gardens in a pattern; a wall of rock and stone twelve high with a double stair and two falls of water; the lower court with the knights' house to one side and the bower to the other; the keep, ninety high, a square shaft with a tower on it; the third step and the
palace right across it, five floors, two gables, its stair tower the highest of all but one; bridges in the air from one to the other."""
import math
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_west as GW
import fillyard as FY
import grandshift as SH
import quarter as QT

C, W, D = 72, 145, 201
L1, L2 = 12, 21                                                         # the lower court, the palace's step


def swan(P):
    """(the user: "横に広くてもいいんよ") Along its ridge, as one sees it from the bridge over the gorge: at the right the red gatehouse and the ward with its houses; the lower court in the middle, the great keep over it; at the left end, high over the lake, the palace, broadside."""
    k = Castle('castle', P, 11, frieze=('blue_glazed_terracotta chiseled_quartz_block', dict(lay='two')), wall=('smooth_quartz quartz_bricks', dict(course=6)), base=('tuff_bricks', dict()), rock=('stone andesite tuff', dict(vary=.5)), trim=('polished_tuff', dict()),
               brick=('bricks', dict()), roof=('dark_prismarine warped_planks', dict(course=4)), tile=('bricks mangrove_planks', dict(course=4)), floor=('spruce_planks', dict()), beam=('dark_oak_planks', dict()), glass=('light_blue_stained_glass_pane', dict()), pave=('polished_andesite stone_bricks', dict(lay='tile')))
    k.stains = ('blue', 'light_blue', 'yellow', 'red'); k.hangs = (8, 'blue_wool', 'white_wool', 'gold_block'); k.slim = (1.3, 1.0); k.post = 'diorite_wall'; k.mid = (100, 60)
    g = k.g; W_, T, BS = Mat('wall'), Mat('trim'), Mat('base'); X0, XE, GX, H = 64, 196, 158, 13; FX = 124; L = lattice(5)
    # ------------------------------------------------------------------------------------ the lake at the foot of the palace, the moat that runs into it, the bridge on arches
    for x in range(0, XE + 6):
        for z in range(70, 128):
            n = (float(L[x // 6 & 63, 1, z // 6 & 63]) - .5) * 10
            lake = x < X0 + 2 and z > 78 and ((x - 34) / (37 + n * .6)) ** 2 + ((z - 98) / (27 + n * .5)) ** 2 < 1; mt = 114 <= z <= 124 and x >= 40
            if lake or mt and not (z in (114, 124) or x == XE + 5): g.set(x, 0, z, 'water[level=0]'); k.floors[(x, z)] = 0
            elif mt: g.set(x, 0, z, '#base'); k.floors[(x, z)] = 0; g.set(x, 1, z, T.b if x % 6 == 0 else T.wl) if z == 124 and x > 66 and abs(x - GX) > 5 else None
    for (x, z) in [(x, z) for x in range(0, 70) for z in range(76, 128) if (g.get(x, 0, z) or '').endswith('water[level=0]')]:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1): g.put(x + dx, 0, z + dz, 'moss_block' if (x * 3 + z) % 3 else 'stone')
        if g.rng.random() < .03: g.set(x, 1, z, 'lily_pad')
    for z in range(110, 128):
        for q in range(-5, 6):
            g.set(GX + q, 0, z, T.b if abs(q) == 5 else '#pave'); k.floors[(GX + q, z)] = 0
            if abs(q) == 5: g.set(GX + q, 1, z, T.b if z % 6 == 4 else T.wl); (g.set(GX + q, 2, z, T.b), g.set(GX + q, 3, z, lantern())) if z % 6 == 4 else None
    # ------------------------------------------------------------------------------------ the ward's wall, no two towers of one height
    k.pave(X0, 82, XE, 112, 0, '#pave'); k.pave(158, 12, XE, 112, 0, '#pave')
    k.curtain(X0, 111, XE, 111, 0, H, 'south', bay=9, stairs=((16, 1), (112, 1))); k.curtain(X0, 82, X0, 111, 0, H, 'west', bay=9); k.curtain(XE, 111, XE, 12, 0, H, 'east', bay=9); k.curtain(XE, 12, 158, 12, 0, H, 'north', bay=9)
    t = k.tower(XE - 1, 110, 7, 0, 40, belts=(13, 25), roof=None, crown=False, n=6, floors=(7, 14, 20, 26, 32), a0=30, foot=2.2, wh=4, door='west'); k.lanterned(XE - 1, 110, 8, t, 32)
    for x, z, r, h, rf, sh, dr in ((X0 + 1, 109, 5, 25, 20, 'round', 'east'), (92, 112, 4, 19, None, 'round', 'north'), (132, 112, 3, 17, 11, 'round', None), (178, 112, 3, 17, None, 'round', None), (XE, 74, 4, 23, None, 'sq', 'west'), (XE, 42, 4, 21, 15, 'round', 'west'), (XE - 1, 13, 5, 31, 22, 'round', 'south'), (174, 12, 4, 20, 13, 'round', 'south')):
        k.tower(x, z, r, 0, h, shape=sh, belts=(12,), headh=5, roof=rf, n=4, a0=0, floors=(7, 14, 20) if r > 3 else (), door=dr)
    with SH.at(k, GX - C, 0, -68): redgate(k, 14)
    # ------------------------------------------------------------------------------------ the first step: rock, masonry; a flight up from the ward under its own small gate
    step(k, 8, 12, 162, 84, 0, L1); step(k, 8, 10, 86, 70, L1, L2)
    k.flight(FX, 0, 84 + L1, L1, 'north', 4, rail=True)
    for z in range(78, 85): [g.set(FX + q, y, z, AIR) for q in range(-4, 5) for y in range(L1 + 1, L1 + 7)]
    for s, h, rf in ((-1, 27, 14), (1, 31, 18)): k.tower(FX + s * 8, 83, 3, 0, h, belts=(12, 20), headh=5, foot=1.8, roof=rf, n=4, floors=(), win=6)
    for q in range(-6, 7):
        c = 20 + int(round(3 * (1 - (q / 6) ** 2)))
        for z in (82, 83, 84): [g.set(FX + q, y, z, T.b if y == c else W_.b) for y in range(c, 26)]; g.set(FX + q, 26, z, T.b if q % 2 else T.sb()); [g.set(FX + q, y, z, AIR) for y in range(L1 + 1, c)]
    for x in list(range(10, FX - 10)) + list(range(FX + 11, 162)): g.set(x, L1 + 1, 84, T.b if x % 5 == 0 else T.wl) if g.empty(x, L1 + 1, 84) else None; g.set(x, L1 + 2, 84, T.sb()) if x % 5 == 0 and g.empty(x, L1 + 2, 84) else None
    # ------------------------------------------------------------------------------------ the lower court: the knights' house behind it, the bower, the chapel, the keep
    with SH.at(k, 212, 0, -2, 1): knights(k)
    with SH.at(k, 26, 0, -12): bower(k)
    berg(k, 99, 28); k.chapel(107, 70, L1); k.fountain(FX + 2, 60, L1, 4)
    # ------------------------------------------------------------------------------------ the second step, turned towards the court; the palace over its cliff
    k.flight(86 + L2 - L1, L1, 56, L2 - L1, 'west', 3, rail=True)
    for x in range(80, 87): [g.set(x, y, 56 + q, AIR) for q in range(-3, 4) for y in range(L2 + 1, L2 + 7)]
    for x in range(9, 86): g.set(x, L2 + 1, 70, T.b if x % 5 == 0 else T.wl); g.set(x, L2 + 2, 70, T.sb()) if x % 5 == 0 else None
    for z in list(range(12, 52)) + list(range(61, 70)): g.set(86, L2 + 1, z, T.b if z % 5 == 0 else T.wl) if g.empty(86, L2 + 1, z) else None
    with SH.at(k, -38, 0, -3): palas(k, P)
    for x in (22, 58): fall(k, x, 71, L2, L1, basin=2); fall(k, x, 85, L1, 0, basin=2); [(g.set(x + q, L1, z, 'water[level=0]' if q == 0 else T.b)) for z in range(74, 85) for q in (-1, 0, 1)]
    k.parterre(27, 53, 45, 67, L2); k.parterre(57, 53, 75, 67, L2)
    for x, z, h in ((14, 77, 9), (31, 78, 8), (42, 77, 9), (50, 78, 7), (68, 77, 8), (79, 78, 9)): k.tree(x, z, L1, 'cypress' if h != 8 else 'oak', h, 2 if h != 8 else 3)
    # ------------------------------------------------------------------------------------ the ward built up like the little town it was; what stands about
    k.gate = dict(z=110, half=2, y=(1, 7), under=(114, 124), x=GX); k.start = (GX, 1, 127); k.way_in = GX
    for x, z, y in ((FX - 9, 92, 0), (FX + 9, 92, 0), (FX - 7, 70, L1), (FX + 11, 70, L1), (12, 60, L2), (50, 60, L2), (82, 64, L2)): k.lamp(x, z, y)
    QT.pack(k, [(X0, 82, XE, 111), (158, 12, XE, 111)], keep=[(FX - 5, 85, FX + 5, 104), (FX, 96, GX, 101), (GX - 5, 84, GX + 5, 112)], seed=5, most=30, high=40)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, fl(FY.well)), (2, fl(FY.wagon)), (1, fl(FY.crate)), (2, fl(FY.booth)), (2, fl(FY.bed, tree='cypress', h=7)), (2, fl(FY.stores)), (1, fl(FY.crate))]
    FY.fill(k, FX, [(X0, 82, XE, 110), (158, 14, XE, 110), (88, 40, 160, 80), (10, 48, 84, 68)], KD, gap=1, pairs=False, aisle=3)
    k.gunstand(84, H, 110); k.gunstand(110, H, 110); k.gunstand(188, H, 110); k.gunstand(XE - 1, H, 90); k.gunstand(XE - 1, H, 28)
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
    for y, z in ((q, cz - 6) for q in (12, 20, 28, 36, 44)): k.chest(cx - 5, y + 1, z, 'south'); k.chandelier(cx + 2, y + 7, cz + 1, 2)
    k.shelves(cx + 4, cz + 6, cx + 6, cz + 6, 21, 4); k.bed(cx + 5, 29, cz - 4, 'south'); g.set(cx + 5, 37, cz - 4, 'enchanting_table', {'id': 'minecraft:enchanting_table'})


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
