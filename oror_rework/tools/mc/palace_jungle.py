"""palace_jungle.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the grand palace of the kings of Siam by its river. White walls with merlons like the petals of a lotus; gates under crossing roofs and a golden point; a court with open halls and lotus ponds; a white terrace with a row of spires like cobs of maize along its front; on
it the golden bell with its needle (พระศรีรัตนเจดีย์) to one side, the library under seven roofs to the other (พระมณฑป), behind them the great temple, its roof in three steps; and in the midst on a foot of its own the hall of the cross (พระที่นั่งดุสิตมหาปราสาท), four roofs one within another to each side, over the crossing seven more and a spire of gold,
a hundred over the river. White, orange tiles with green edges, gold."""
import math, random
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import fillyard as FY
import citywall as CW
import quarter as QT

C = 114
L1, L2 = 6, 13
GL = 'lime_stained_glass_pane'


def siam(P):
    """(the user: "横に広くてもいいんよ") As it lies in the bend of its river, water on three sides: at the left the temple court with the golden bell, the library and the long hall of the emerald, in the middle the hall of the cross under the highest spire, at the right the houses of the court round their ponds; its wall is not a square but follows the river."""
    k = Castle('castle', P, 71, work='lintel frieze blind', niche=('end_stone_brick_wall', None), frieze=('chiseled_quartz_block gold_block', dict(lay='two')), wall=('smooth_quartz', dict()), base=('stone_bricks mossy_stone_bricks', dict(foot=2)), trim=('polished_diorite', dict()),
               roof=('acacia_planks mangrove_planks', dict(course=4)), green=('dark_prismarine', dict(foot=0)), gold=('gold_block', dict()), panel=('red_nether_bricks', dict()), floor=('polished_granite', dict(foot=0)), beam=('jungle_planks', dict()), glass=('lime_stained_glass_pane', dict()), pave=('polished_andesite smooth_stone', dict(lay='tile')))
    k.stains = ('lime', 'orange', 'yellow', 'green'); g = k.g; T, W_, BS = Mat('trim'), Mat('wall'), Mat('base'); H = 11; ZF = 132; k.mid = (C, 70); L = lattice(15); R = random.Random(3)
    pts = [(14, ZF), (200, ZF), (204, 74), (184, 18), (120, 6), (60, 10), (20, 30), (8, 80)]; D = CW.field(CW.poly(pts), -16, -14, 226, 158)
    # ------------------------------------------------------------------------------------ the river about it, reeds and lotus; the bridge
    for (x, z), (d, u) in D.items():
        m = (float(L[x // 8 & 63, 2, z // 8 & 63]) - .5) * 9
        if d >= 0: g.set(x, 0, z, '#pave')
        elif d > -13 - m: g.set(x, 0, z, '#base' if d > -2.2 else 'water[level=0]' if d < -2.2 and d > -11.5 - m else 'moss_block'); (g.set(x, 1, z, 'lily_pad') if g.rng.random() < .07 and abs(x - C) > 7 else None) if -11 - m < d < -3 else g.set(x, 1, z, g.rng.choice(('fern', 'blue_orchid', 'large_fern[half=lower]' if False else 'fern'))) if d < -11.5 - m and g.rng.random() < .3 and abs(x - C) > 7 else None
        else: continue
        k.floors[(x, z)] = 0
    for z in range(ZF - 3, ZF + 18):
        for q in range(-5, 6):
            g.set(C + q, 0, z, '#pave' if abs(q) < 5 else '#wall'); k.floors[(C + q, z)] = 0; g.set(C + q, 1, z, AIR)
            if abs(q) == 5 and z > ZF: g.set(C + q, 1, z, '#wall'); g.set(C + q, 2, z, '#wall' if z % 5 == 1 else T.sb()); (g.set(C + q, 3, z, '#gold'), g.set(C + q, 4, z, lantern())) if z % 5 == 1 else None
    # ------------------------------------------------------------------------------------ the white wall: straight before, along the river's bend behind; forts of three sizes
    petals(k, (14, ZF), (200, ZF), 'south', H); CW.ring(k, D, 0, H, 4, skip=lambda x, z: z > ZF - 5, crown='tail')
    for (x, z), r in zip(((16, ZF - 2), (198, ZF - 2), (202, 74), (182, 20), (120, 9), (60, 12), (22, 32), (11, 80), (62, ZF), (152, ZF), (176, ZF)), (6, 5, 4, 5, 3, 5, 4, 4, 4, 5, 3)): fort(k, x, z, r, H)
    prasatgate(k, C, ZF - 5, 0, H)
    CW.climb(k, C - 18, ZF - 7, 0, H, 'west')
    # ------------------------------------------------------------------------------------ the temple court at the left, on a low white terrace: the bell, the library, the long hall, a row of spires
    k.podium(22, 34, 84, 104, 0, 4, role='wall', lean=9, rib=7, top='#pave'); lotus(k, 22, 34, 84, 104, 4, [(48, 58)]); flight(k, 53, 104, 4, 0, 4)
    for z in range(66, 73): g.set(84, 5, z, AIR); g.set(84, 6, z, AIR)
    for i in range(4): [g.set(85 + i, 4 - i, z, T.st('west')) or [g.set(85 + i, h, z, W_.b) for h in range(0, 4 - i)] for z in range(67, 72)]
    chedi(k, 38, 82, 4, 13); mondop(k, 69, 84, 4); wat(k, 32, 40, 76, 56, 5, 10, 'x', 3, great=False)
    for x, h in ((26, 22), (47, 16), (62, 18), (71, 22), (80, 16)): prang(k, x, 100, 4, 2 if h == 16 else 3, h)
    # ------------------------------------------------------------------------------------ in the middle the hall of the cross
    k.podium(C - 28, 38, C + 28, 90, 0, L2 - 3, role='wall', lean=9, rib=0, top='#floor'); lotus(k, C - 28, 38, C + 28, 90, L2 - 3, [(C - 6, C + 6)], sides=True); flight(k, C, 90, L2 - 3, 0, 5)
    cross(k, C, 65, L2 - 3, P); [prang(k, C + s * 23, 86, L2 - 3, 2, 12) for s in (-1, 1)]
    wat(k, C - 24, 14, C + 24, 28, 1, 8, 'x', 3)
    # ------------------------------------------------------------------------------------ at the right the court: an open hall, a pond, a temple hall set across; the houses
    sala(k, 150, 52, 164, 82, 1, 7, 'z', 3, throne=False); pond(k, 176, 72, 8, 13); wat(k, 146, 24, 176, 36, 1, 7, 'x', 2); sala(k, 144, 100, 176, 112, 1, 6, 'x', 2, throne=False)
    k.gate = dict(z=ZF - 2, half=2, y=(1, 7), under=(ZF + 3, ZF + 12), x=C); k.start = (C, 1, ZF + 16); k.way_in = C
    for x, z, y in ((C - 9, 98, 0), (C + 9, 98, 0), (C - 9, 112, 0), (C + 9, 112, 0), (46, 108, 0), (60, 108, 0)): k.lamp(x, z, y)
    for x, z, y in ((C - 14, 96, 0), (C + 14, 96, 0), (186, 60, 0), (168, 92, 0), (26, 62, 4), (54, 64, 4)): clipped(k, x, z, y)
    QT.pack(k, [(8, 8, 204, ZF - 6)], keep=[(C - 5, 90, C + 5, ZF), (53, 104, C, 109)], seed=7, most=40, high=30, order=('home_2', 'shop_1', 'cot_1', 'tavern', 'home_1', 'hall_4', 'cot_2', 'shop_3', 'home_3', 'shop_5', 'cot_3', 'shop_2', 'hall_1', 'shop_4', 'store', 'forge'))
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, fl(FY.bed, tree='palm', h=8, soil='moss_block', flowers=('fern', 'orange_tulip', 'blue_orchid'), hedge='flowering_azalea_leaves')), (1, fl(FY.crate)), (2, fl(FY.stores)), (2, fl(FY.booth)), (1, lambda k, x, z, y, r: clipped(k, x, z, y)), (2, fl(FY.wagon, load='bamboo_block[axis=x]'))]
    FY.fill(k, C, [(8, 8, 204, ZF - 6)], KD, gap=1, pairs=False)
    k.gunstand(40, H, ZF - 1); k.gunstand(84, H, ZF - 1); k.gunstand(136, H, ZF - 1); k.gunstand(188, H, ZF - 1)
    return k


def flight(k, c, z, y1, y0, w, back=False):
    """Steps of white stone down from a terrace, cheeks that end in a gilded bud."""
    g = k.g; T = Mat('trim'); s = -1 if back else 1; n = y1 - y0
    for i in range(n):
        zz = z + s * (i + 1); v = y1 - i
        for q in range(-w - 1, w + 2):
            if abs(q) <= w: g.set(c + q, v, zz, T.st('south' if back else 'north')); [g.set(c + q, h, zz, '#wall') for h in range(y0, v)]; [g.set(c + q, h, zz, AIR) for h in range(v + 1, v + 6)]
            else: [g.set(c + q, h, zz, '#wall') for h in range(y0, v + 1)]; g.set(c + q, v + 1, zz, T.sb() if i < n - 1 else '#gold')
    for q in range(-w, w + 1): [g.set(c + q, y1 + h, z - s * o, AIR) for h in (1, 2, 3) for o in (0, 1)]


def lotus(k, x0, z0, x1, z1, y, gaps, sides=False):
    """A low rail round a terrace: posts with buds, between them green tiles pierced."""
    g = k.g; T = Mat('trim')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                if z in (z0, z1) and any(a <= x <= b for a, b in gaps): continue
                p = (x + z) % 6 == 0; g.set(x, y + 1, z, '#wall' if p else 'prismarine_wall'); g.set(x, y + 2, z, '#gold' if p and (x + z) % 12 == 0 else T.sb()) if p else None


def petals(k, a, b, out, h):
    """The wall: white, a walk on it, along its edge petals."""
    g = k.g; T, W_, BS = Mat('trim'), Mat('wall'), Mat('base'); (x0, z0), (x1, z1) = a, b; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); dx, dz = DIRS[out]; at = lambda q, o: (x0 + ux * q + dx * o, z0 + uz * q + dz * o); inn = OPP[out]
    for q in range(n + 1):
        for o in range(-3, 1):
            x, z = at(q, o)
            for v in range(0, h + 1): g.set(x, v, z, BS.b if v < 2 else T.b if v in (2, h - 1) and o == 0 else '#pave' if v == h and -3 <= o < 0 else W_.b)
        x, z = at(q, 1); g.put(x, 0, z, BS.b); g.put(x, 1, z, BS.st(inn)); g.put(x, h, z, T.up(inn)); g.put(x, h - 4, z, T.up(inn)) if q % 9 not in (0, 8) else None
        if q % 9 in (0, 8): [g.set(x, v, z, W_.b) for v in range(1, h)]
        elif q % 9 in (3, 4, 5): x, z = at(q, 0); [g.set(x, v, z, AIR) for v in range(4, 7 + (q % 9 == 4))]; x, z = at(q, -1); g.set(x, 5, z, '#green')
        j = q % 4; x, z = at(q, 0); lo, hi = k._dir(ux, uz), k._dir(-ux, -uz); g.set(x, h + 1, z, W_.b)
        if j == 1: g.set(x, h + 2, z, W_.b); g.set(x, h + 3, z, T.sb())
        elif j in (0, 2): g.set(x, h + 2, z, W_.st(lo if j == 0 else hi))
        x, z = at(q, -3); g.set(x, h + 1, z, T.wl)


def fort(k, x, z, r, h):
    """A round fort white as salt, a room on it under a tent of tiles with a golden point."""
    f = 'north' if z > 170 else 'south' if z < 16 else 'east' if x < C else 'west'; t = k.tower(x, z, r + 1, 0, h + 3, belts=(6,), headh=4, foot=1.6, footh=5, n=4, a0=0, win=6, crown=True, floors=(6, h), door=f)
    g = k.g; k.tower(x, z, r - 1, h + 3, h + 9, shape='oct', belts=(), head=0, headh=0, foot=0, footh=0, win=0, crown=False, floors=())
    for f_, (dx, dz) in DIRS.items(): [g.set(x + dx * o + dz * q, h + 3 + v, z + dz * o + dx * q, AIR) for o in (r - 1, r - 2) for v in (1, 2, 3) for q in ((-1, 0, 1) if v < 3 else (0,))]
    top = tent(k, x, z, r + 1, h + 10, 9, 'oct', r - 1); needle(k, x, z, top, 1, 6)


def tent(k, cx, cz, r, y, h, shape='sq', wall=0):
    """A steep roof that draws in with a curve, its edge and its corners green."""
    g = k.g; H1, H2 = {}, {}; D = metric(shape); R = r + .5
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = D(dx, dz)
            if d > R: continue
            t = 1 - d / R; v = round((.5 + h * (t ** 1.45 if t > 0 else 0)) * 2) / 2; e = d > R - 1.2 or shape == 'sq' and abs(dx) == abs(dz); (H2 if e else H1)[(cx + dx, cz + dz)] = v; [g.set(cx + dx, y + q, cz + dz, '#wall') for q in range(-1, int(v) + 1) if wall - 1.2 < d <= wall + .32]
    k.field(H1, 'roof', y, thick=2.); k.field(H2, 'green', y, thick=2.); return y + int(max(list(H1.values()) + list(H2.values())))


def needle(k, x, z, y, r, h):
    """The golden point: rings, each less than the one below, then a rod."""
    g = k.g
    for v in range(h):
        q = r * (1 - v / h) + (.35 if v % 3 == 0 else 0)
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                if math.hypot(dx, dz) <= q + .3: g.set(x + dx, y + v, z + dz, '#gold')
    g.set(x, y + h, z, '#gold'); g.set(x, y + h + 1, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); return y + h + 1


def tierroof(k, x0, z0, x1, z1, y, axis, n, step=5, over=2, end=2, pitch=1.35, lift=3, gable=True, green=True):
    """The roof: n of them one within another, the middle highest; each breaks half way to a gentler skirt; orange tiles, a border of green, gilt points at the gables. Returns the highest ridge."""
    g = k.g; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); P = (lambda u, v: (u, v)) if axis == 'x' else (lambda u, v: (v, u)); m = (v0 + v1) / 2; hw = (v1 - v0) / 2 + over; top = y
    prof = lambda d: d * .5 if d <= 2 else 1 + (d - 2) * pitch if d <= hw * .55 else 1.5 + (d - 2) * pitch
    for i in range(n):
        a, b = u0 + i * step - end, u1 - i * step + end
        if b - a < 4: break
        Y = y + i * lift; H1, H2 = {}, {}; nx = (a + step + 3, b - step - 3) if i < n - 1 else (1, 0)
        for u in range(a, b + 1):
            if nx[0] <= u <= nx[1]: continue
            for v in range(v0 - over, v1 + over + 1):
                d = min(v - (v0 - over), v1 + over - v); h = .5 + round(prof(d) * 2) / 2; e = u in (a, b, a + 1, b - 1) and True and (u in (a, b) or d < 1) or d == 0 or abs(v - m) < 1; (H2 if e else H1)[P(u, v)] = h
        k.field(H1, 'roof', Y); k.field(H2, 'green', Y); pk = Y + math.ceil(max(H2.values())); top = pk
        for u, s in ((a, -1), (b, 1)):                                   # the gable a little back, its field of gold on red
            uu = u - s * end
            for v in range(v0, v1 + 1):
                d = min(v - (v0 - over), v1 + over - v); hh = int(prof(d))
                for q in range(0, hh):
                    if gable: x, z = P(uu, v); w = abs(v - m); g.set(x, Y + q, z, '#gold' if q == 0 or (int(w) + q) % 3 == 0 or w < 1 and q > 2 else '#green' if (int(w) - q) % 3 == 0 else '#panel') if g.empty(x, Y + q, z) or i == 0 else None
            for v in {math.floor(m), math.ceil(m)}:
                x, z = P(u, v); [g.set(x, pk + q, z, '#gold') for q in (0, 1)]
            x, z = P(u + s, math.floor(m)); g.set(x, pk + 1, z, '#gold'); g.set(x, pk + 2, z, '#gold'); x, z = P(u, math.floor(m)); g.set(x, pk + 2, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]') if False else None
            for v in (v0 - over, v1 + over): x, z = P(u, v); g.set(x, Y + 1, z, '#gold')
    return top


def frame_(k, at, q, y, h, half=1, glass=True):
    """A window or a door in a frame of gold that ends in a crown of steps."""
    g = k.g; T = Mat('trim')
    for a in range(-half - 1, half + 2):
        for v in range(0, h + 1):
            x, z = at(q + a, 0); X, Z = at(q + a, 1); X2, Z2 = at(q + a, -1)
            if abs(a) == half + 1: g.set(x, y + v, z, '#gold' if v < h else '#wall'); 
            elif v == h: g.set(x, y + v, z, '#gold')
            else: g.set(x, y + v, z, AIR); g.set(X2, y + v, Z2, GL if glass else AIR)
    for i in range(half + 2): [g.set(*(lambda p: (p[0], y + h + 1 + i, p[1]))(at(q + a, 0)), '#gold' if abs(a) == half + 1 - i or i == half + 1 else '#green') for a in range(-(half + 1 - i), half + 2 - i)]


def wat(k, x0, z0, x1, z1, y, h, axis, n, great=False):
    """A temple: white walls, tall lights framed in gold, a walk of square pillars round it, porches at its ends, the roof in tiers."""
    g = k.g; T = Mat('trim'); o = 4 if great else 0; f0, f1 = (('west', 'east') if axis == 'x' else ('north', 'south'))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for v in range(0, h + 1): g.set(x, y + v, z, '#wall' if d < 2 else '#floor' if v == 0 else '#beam' if v == h else AIR)
    if great:                                                           # the pillars about it
        for f, m, at in k.sides(x0 - o + 1, z0 - o + 1, x1 + o - 1, z1 + o - 1):
            for q in range(0, m + 1):
                x, z = at(q, 0); g.set(x, y + h - 1, z, T.b); g.set(x, y + h, z, '#wall')
                if q % 6 == 0 or q == m: [g.set(x, y + v, z, '#wall' if v not in (1, h - 2) else '#gold') for v in range(1, h - 1)]
    for f, m, at in k.sides(x0, z0, x1, z1):
        long_ = (f in ('north', 'south')) == (axis == 'x'); mid = m // 2
        if long_:
            for q in range(5, m - 3, 6): frame_(k, at, q, y + 2, max(3, h - 6), 1)
        else: frame_(k, at, mid, y + 1, 6 if great else 4, 1, False); [frame_(k, at, mid + s * 6, y + 2, h - 6, 1) for s in (-1, 1)] if great else None
        for q in range(-1, m + 2): x, z = at(q, 1); g.put(x, y + h - 1, z, T.up(OPP[f])); g.put(x, y + 1, z, T.st(OPP[f])) if g.empty(x, y + 1, z) and g.empty(x, y + 2, z) and (not long_ and abs(q - mid) > 2 or long_) else None
        if not long_:
            for q in (-1, 0, 1): [g.set(*(lambda p: (p[0], y + v, p[1]))(at(mid + q, a)), AIR) for a in (-1, 0, 1) for v in (1, 2, 3)]
    if great:
        for q in (-1, 0, 1): [g.set((x0 + x1) // 2 + q, y + v, z1 - a, AIR) for a in (0, 1, -1) for v in range(1, 6)]
        for s in (-1, 1): [g.set((x0 + x1) // 2 + s * 24 + q, y + v, z1 - a, AIR) for a in (0, 1, -1) for v in range(1, 6) for q in (-1, 0, 1)]
        for q in (-2, 2): [g.set((x0 + x1) // 2 + q, y + v, z1, '#gold') for v in range(1, 7)]
        for q in range(-2, 3): g.set((x0 + x1) // 2 + q, y + 6, z1, '#gold')
    top = tierroof(k, x0 - (o and 3), z0 - (o and 3), x1 + (o and 3), z1 + (o and 3), y + h + 1, axis, n, step=8 if great else 6, lift=3)
    # within: pillars, an altar in steps with gilded vessels, chests
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    if great:
        for x in range(x0 + 6, x1 - 4, 8):
            for z in (z0 + 5, z1 - 5): [g.set(x, y + v, z, '#gold' if v in (1, h - 1) else '#panel') for v in range(1, h)]
        for i in range(4):
            for x in range(cx - 7 + i * 2, cx + 8 - i * 2):
                for z in range(z0 + 2, z0 + 7 - i): g.set(x, y + 1 + i, z, '#gold' if x in (cx - 7 + i * 2, cx + 7 - i * 2) or z == z0 + 6 - i else '#green')
        for q in range(-5, 6, 2): g.set(cx + q, y + 2 + (abs(q) < 5) + (abs(q) < 3), z0 + 5 - (abs(q) < 5) - (abs(q) < 3), 'yellow_candle[candles=4,lit=true,waterlogged=false]')
        k.carpet(x0 + 4, cz, x1 - 4, cz, y + 1, 'orange_wool'); [k.chandelier(x, y + h - 1, cz, 3, 2) for x in (cx - 20, cx - 8, cx + 8, cx + 20)]; [k.chest(cx + s * a, y + 1, z0 + 3, 'south') for s in (-1, 1) for a in (12, 20, 26)]
    else:
        a, b = (x0 + 2, z0 + 3) if axis == 'z' else (x0 + 3, z0 + 2); k.chest(a, y + 1, b, 'east' if axis == 'z' else 'south'); k.chest(x1 - 2, y + 1, z1 - 3, 'west'); k.bed(x1 - 3, y + 1, z0 + 5, 'west') if axis == 'z' else None; k.table(cx, cz - 1, cx, cz + 1, y + 1); g.set(cx, y + h - 1, cz, lantern(k.P['lamp'], True))
    return top


def sala(k, x0, z0, x1, z1, y, h, axis, n, throne=False):
    """A hall without walls: square white pillars, a floor two steps up, a roof in tiers."""
    g = k.g; T = Mat('trim')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2): e = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1); g.set(x, y - 1, z, '#wall'); g.set(x, y, z, T.b if e else '#floor'); k.floors[(x, z)] = y; g.set(x, y + h + 1, z, '#beam') if not e else None; [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
    for f, m, at in k.sides(x0, z0, x1, z1):
        for q in range(0, m + 1): x, z = at(q, 0); g.set(x, y + h, z, T.b); g.set(x, y + h + 1, z, '#gold' if q % 2 else '#green'); ([g.set(x, y + v, z, '#gold' if v in (1, h - 1) else '#wall') for v in range(1, h)] if q % 6 == 0 or q == m else g.set(x, y + h - 1, z, T.sb('top')))
        for q in range(-1, m + 2): x, z = at(q, 2); g.put(x, y, z, T.st(OPP[f])) if False else g.put(x, y, z, T.sb())
    cx = (x0 + x1) // 2
    for z in range(z0 + 6, z1 - 3, 6): [[g.set(cx + s * 4, y + v, z, '#gold' if v in (1, h) else '#panel') for v in range(1, h + 1)] for s in (-1, 1)]; g.set(cx, y + h, z, lantern(k.P['lamp'], True))
    tierroof(k, x0, z0, x1, z1, y + h + 2, axis, n, step=5, lift=2)
    if throne: k.throne(cx, y, z0 + 4, 'south', 2, 2, cloth='orange_wool', back=4)
    else: [k.table(cx + s * 6, z0 + 6, cx + s * 6, z0 + 11, y + 1) for s in (-1, 1)]; [FY.stores(k, cx + s * 6, z1 - 5, y) for s in (-1, 1)]
    for s in (-1, 1): k.chest(cx + s * 7, y + 1, z0 + 2, 'south'); k.chest(cx + s * 7, y + 1, z1 - 2, 'north')


def prasatgate(k, cx, cz, y, h):
    """The gate: a white cube, porches before and behind, four roofs that cross, over them a tent in tiers and a needle."""
    g = k.g; T = Mat('trim'); r = 8; hh = 17
    for x in range(cx - 13, cx + 14):
        for z in range(cz - r + 1, cz + r - 1):
            for v in range(0, h + 2): g.set(x, y + v, z, '#base' if v < 2 else '#wall' if v < h + 1 else '#pave')
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1): d = max(abs(x - cx), abs(z - cz)); [g.set(x, y + v, z, ('#base' if v < 2 else '#wall') if d > r - 2 else AIR if v not in (9, hh) else '#floor') for v in range(0, hh + 1)]
    for q in range(-3, 4):
        for z in range(cz - r - 4, cz + r + 5): [g.set(cx + q, y + v, z, AIR) for v in range(1, 9 - (abs(q) == 3) * 2 - (abs(q) == 2))]; g.set(cx + q, y, z, '#pave')
    for s, z in ((1, cz + r), (-1, cz - r)):
        for q in range(-5, 6):
            for v in range(1, 14):
                c = 7 - (abs(q) == 3) * 2 - (abs(q) == 2) if abs(q) <= 3 else 0; edge = v == c + 1 and abs(q) <= 3 or abs(q) == 4 and v < 9
                if edge: g.set(cx + q, y + v, z, '#gold'); g.set(cx + q, y + v, z + s, '#gold') if v > 1 or True else None
                elif v > c and abs(q) < 4 and v < 13 - abs(q): g.set(cx + q, y + v, z + s, '#gold' if v == 12 - abs(q) else '#green')
        for a in (-5, 5): [g.set(cx + a, y + v, z + s, '#wall' if v not in (1, 13) else '#gold') for v in range(1, 14)]
    tierroof(k, cx - r, cz - r - 1, cx + r, cz + r + 1, y + hh + 1, 'z', 2, step=4, lift=3); tierroof(k, cx - r - 1, cz - r, cx + r + 1, cz + r, y + hh + 1, 'x', 2, step=4, lift=3)
    t = tiers(k, cx, cz, 6, y + hh + 12, 5); needle(k, cx, cz, t, 2, 16)
    for s in (-1, 1): [g.set(cx + s * a, y + h + 1 + v, z, AIR) for a in (r, r - 1) for z in (cz + 3, cz + 4) for v in (1, 2, 3)]; [g.set(cx + s * (r - 2 - i), y + h - i + 1, z, '#floor') for i in range(1) for z in (cz + 3, cz + 4)]
    for x in range(cx - r + 2, cx + r - 1): [g.set(x, y + h + 1, z, '#floor') for z in range(cz - r + 2, cz + r - 1)]
    for s in (-1, 1): k.chest(cx + s * 5, y + h + 2, cz - 5, 'south')


def tiers(k, cx, cz, r, y, n, wall='#gold'):
    """Square roofs one on another, each less: a band of gold, tiles with green edges."""
    g = k.g
    for i in range(n):
        q = r - round(i * (r - 1.2) / n); H1, H2 = {}, {}
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1):
                d = max(abs(dx), abs(dz))
                if d < q: g.set(cx + dx, y, cz + dz, wall if d == q - 1 else '#wall'); g.set(cx + dx, y + 1, cz + dz, '#green' if d == q - 1 and (dx + dz) % 2 else wall if d == q - 1 else '#wall')
                (H2 if d == q or abs(dx) == abs(dz) else H1)[(cx + dx, cz + dz)] = .5 + (q - d) * 1.0
        k.field({p: min(v, 2.5) for p, v in H1.items()}, 'roof', y + 2); k.field({p: min(v, 2.5) for p, v in H2.items()}, 'green', y + 2)
        for a in (-q, q):
            for b in (-q, q): g.set(cx + a, y + 3, cz + b, '#gold')
        y += 4
    return y


def cross(k, cx, cz, y, P):
    """The hall of the cross: four arms, white, their gables gold; within it one room."""
    g = k.g; T = Mat('trim'); a, b, w, h = 23, 21, 7, 13
    inn = lambda dx, dz, o=0: abs(dx) <= a - o and abs(dz) <= w - o or abs(dx) <= w - o and abs(dz) <= b - o
    for dx in range(-a, a + 1):
        for dz in range(-b, b + 1):
            if inn(dx, dz): [g.set(cx + dx, y + v, cz + dz, '#floor' if v == 0 else '#wall' if not inn(dx, dz, 2) or v == h and not (abs(dx) < 6 and abs(dz) < 6) else AIR) for v in range(0, h + 1)]
    for f, (ux, uz) in DIRS.items():                                    # lights along the arms, a great door at every end
        L = a if ux else b
        end = lambda q, o, ux=ux, uz=uz, L=L: (cx + ux * (L + o) + uz * q, cz + uz * (L + o) + ux * q); frame_(k, end, 0, y + 1, 7, 1, False)
        for q in (-1, 0, 1): [g.set(*(lambda p: (p[0], y + v, p[1]))(end(q, o)), AIR) for o in (-1, 0, 1) for v in range(1, 5)]
        for s in (-1, 1):
            side = lambda q, o, ux=ux, uz=uz, s=s: (cx + ux * (w + 5 + q) + (uz * s) * (w + o), cz + uz * (w + 5 + q) + (ux * s) * (w + o)); [frame_(k, side, q, y + 3, 6, 1) for q in (0, 7) if w + 5 + q + 2 < L]
            [g.set(*(lambda p: (p[0], y + v, p[1]))(end(s * 5, 1)), '#wall' if v not in (1, h - 1) else '#gold') for v in range(1, h)]
        for q in range(-w - 1, w + 2): x, z = end(q, 1); g.put(x, y + h - 1, z, T.up(OPP[f]))
    t = tierroof(k, cx - w, cz - b, cx + w, cz + b, y + h + 1, 'z', 4, step=4, lift=3, over=3); tierroof(k, cx - a, cz - w, cx + a, cz + w, y + h + 1, 'x', 4, step=4, lift=3, over=3)
    for dx in range(-5, 6):                                             # open under the spire
        for dz in range(-5, 6): [g.set(cx + dx, v, cz + dz, AIR if max(abs(dx), abs(dz)) < 5 else '#wall') for v in range(y + h, y + h + 16)]
    for v in (y + h + 3, y + h + 9): [g.set(cx + p, v, cz + q, '#gold') for p in range(-5, 6) for q in range(-5, 6) if max(abs(p), abs(q)) == 5]
    e = tiers(k, cx, cz, 9, max(t - 2, y + h + 14), 7); needle(k, cx, cz, e, 3, 26)
    k.throne(cx, y, cz - 6, 'south', 4, 4, cloth='orange_wool', back=7); k.carpet(cx - 1, cz, cx + 1, cz + b - 2, y + 1, 'orange_wool')
    for s in (-1, 1):
        for q in (-5, 5): [g.set(cx + s * 5, y + v, cz + q, '#gold' if v in (1, h - 1) else '#panel') for v in range(1, h + 1)]
        k.chest(cx + s * 19, y + 1, cz - 4, 'south'); k.chest(cx + s * 19, y + 1, cz + 4, 'north'); k.chest(cx + s * 4, y + 1, cz - b + 3, 'south'); k.bed(cx + s * 15, y + 1, cz - 4, 'south'); k.shelves(cx + s * 12, cz + 5, cx + s * 14, cz + 5, y + 1, 3)
        k.chandelier(cx + s * 14, y + h - 1, cz, 3, 2)
    k.chandelier(cx, y + h + 14, cz + 3, 13, 2) if False else None; g.set(cx, y + h - 1, cz + 14, lantern(P['lamp'], True)); g.set(cx, y + h - 1, cz - 14, lantern(P['lamp'], True))
    for y_ in range(y + h - 2, y + h + 16): g.put(cx, y_, cz, 'chain[axis=y,waterlogged=false]')
    for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)): g.set(cx + p, y + h - 2, cz + q, '#gold'); g.set(cx + p, y + h - 3, cz + q, lantern(P['lamp'], True))
    g.set(cx, y + h - 2, cz, '#gold')


def chedi(k, cx, cz, y, r):
    """The golden bell: three rings, a bell that swells at its foot, a square throne on it, rings, a needle. In its foot a chamber."""
    g = k.g; y0 = y
    for i, (R, h) in enumerate(((r, 2), (r - 1, 2), (r - 2, 2))):
        for v in range(h):
            for dx in range(-r - 1, r + 2):
                for dz in range(-r - 1, r + 2):
                    q = max(abs(dx), abs(dz)); cut = abs(dx) + abs(dz) <= R * 1.62
                    if q <= R and cut and y < 99: g.set(cx + dx, y + 1, cz + dz, '#wall' if i < 2 else '#gold')
            y += 1
    prof = [(0, r - 3), (1, r - 2.6), (2, r - 3), (3, r - 2.6), (4, r - 3.4), (6, r - 4), (9, r - 4.6), (12, r - 5.2), (15, r - 6.2), (17, r - 7.6), (18, r - 9)]
    for v in range(0, 19):
        R = next(a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if a[0] <= v <= b[0])
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = math.hypot(dx, dz)
                if d <= R + .3 and d > R - 2.2: g.set(cx + dx, y + 1 + v, cz + dz, '#gold')
                elif d <= R - 2.2: g.set(cx + dx, y + 1 + v, cz + dz, AIR)
    y += 19
    for v in range(4): [g.set(cx + dx, y + 1 + v, cz + dz, '#gold' if v in (0, 3) or max(abs(dx), abs(dz)) < 2 or (dx + dz) % 2 else '#wall') for dx in range(-3, 4) for dz in range(-3, 4) if max(abs(dx), abs(dz)) <= (3 if v in (0, 3) else 2)]
    needle(k, cx, cz, y + 5, 3, 24)
    # the chamber: a way in from the south, a stair of one's own height down into the foot
    for z in range(cz + 3, cz + r + 1):
        for q in (-1, 0, 1): [g.set(cx + q, y0 + v, z, AIR) for v in (1, 2, 3)]; g.set(cx + q, y0, z, '#pave')
        for q in (-2, 2): [g.set(cx + q, y0 + v, z, '#wall' if z < cz + r - 1 else '#gold') for v in (1, 2, 3, 4)]
        [g.set(cx + q, y0 + 4, z, '#wall' if z < cz + r - 1 else '#gold') for q in (-1, 0, 1)]
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            if math.hypot(dx, dz) <= 5.3: [g.set(cx + dx, y0 + v, cz + dz, '#floor' if v == 0 else AIR) for v in range(0, 7)]
    for s in (-1, 1): k.chest(cx + s * 3, y0 + 1, cz - 3, 'south')
    for v in range(1, 5): g.set(cx, y0 + v, cz - 1, '#gold' if v < 4 else 'yellow_candle[candles=4,lit=true,waterlogged=false]')
    for s in (-1, 1): g.set(cx + s * 4, y0 + 1, cz + 1, '#gold'); g.set(cx + s * 4, y0 + 2, cz + 1, lantern())


def mondop(k, cx, cz, y):
    """The library: a square house on a white foot, pillars about it, green glass and gold, over it seven roofs that draw in to a needle."""
    g = k.g; T = Mat('trim'); r = 13
    for i in range(3): [g.set(cx + dx, y + 1 + i, cz + dz, '#wall' if max(abs(dx), abs(dz)) >= r - i - 1 or i < 2 else '#floor') for dx in range(-r + i, r - i + 1) for dz in range(-r + i, r - i + 1)]
    Y = y + 3
    for i in range(3): [g.set(cx + q, Y - i, cz + r - 2 + i + 0, T.st('north')) or [g.set(cx + q, v, cz + r - 2 + i, AIR) for v in range(Y - i + 1, Y + 4)] for q in range(-2, 3)]
    for dx in range(-7, 8):
        for dz in range(-7, 8): d = max(abs(dx), abs(dz)); [g.set(cx + dx, Y + v, cz + dz, ('#green' if v % 4 else '#gold') if d == 7 and v else '#floor' if v == 0 else AIR) for v in range(0, 11)]
    for f, m, at in k.sides(cx - 7, cz - 7, cx + 7, cz + 7):
        frame_(k, at, 7, Y + 1, 6, 1, False)
        for q in (-1, 0, 1): [g.set(*(lambda p: (p[0], Y + v, p[1]))(at(7 + q, 0)), AIR) for v in (1, 2, 3, 4)]
    for f, m, at in k.sides(cx - 10, cz - 10, cx + 10, cz + 10):
        for q in range(0, m + 1): x, z = at(q, 0); g.set(x, Y + 10, z, T.b); [g.set(x, Y + v, z, '#gold' if v in (1, 9) else '#wall') for v in range(1, 10)] if q % 5 == 0 else None
    for dx in range(-10, 11):
        for dz in range(-10, 11): g.set(cx + dx, Y + 11, cz + dz, '#gold' if max(abs(dx), abs(dz)) == 10 else '#beam')
    t = tiers(k, cx, cz, 12, Y + 12, 6); needle(k, cx, cz, t, 2, 18)
    [k.shelves(cx + s * 5, cz + q, cx + s * 5, cz + q + 3, Y + 1, 5) for s in (-1, 1) for q in (-5, 2)]; k.chest(cx - 2, Y + 1, cz - 5, 'south'); k.chest(cx + 2, Y + 1, cz - 5, 'south'); g.set(cx, Y + 1, cz - 1, 'enchanting_table', {'id': 'minecraft:enchanting_table'}); k.chandelier(cx, Y + 10, cz, 2, 2)


def prang(k, cx, cz, y, r, h):
    """A spire like a cob of maize: a square foot in steps, ribs, rings of green and gold."""
    g = k.g; D = metric('oct')
    for i in range(4): [g.set(cx + dx, y + 1 + i, cz + dz, '#wall' if i % 2 == 0 else '#gold' if max(abs(dx), abs(dz)) == r + 1 - i // 2 and (dx + dz) % 2 == 0 else '#wall') for dx in range(-r - 1 + i // 2, r + 2 - i // 2) for dz in range(-r - 1 + i // 2, r + 2 - i // 2)]
    for v in range(h):
        t = v / h; q = (r + .35) * (1 - t ** 2.6) ** .7
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                if D(dx, dz) <= q + .3: g.set(cx + dx, y + 5 + v, cz + dz, '#green' if v % 5 == 3 else '#gold' if v % 5 == 4 and (dx + dz) % 2 else '#wall')
    needle(k, cx, cz, y + 5 + h, 1, 4)


def pond(k, cx, cz, a, b):
    g = k.g; T = Mat('trim')
    for x in range(cx - a, cx + a + 1):
        for z in range(cz - b, cz + b + 1):
            d = min(a - abs(x - cx), b - abs(z - cz)); g.set(x, 0, z, T.b if d == 0 else 'water[level=0]'); g.set(x, 1, z, 'prismarine_wall' if d == 0 and (abs(x - cx) > 1 and abs(z - cz) > 1) else AIR if d else AIR)
            if d and g.rng.random() < .16: g.set(x, 1, z, 'lily_pad')
            elif d and g.rng.random() < .05: g.set(x, 0, z, '#wall'); g.set(x, 1, z, 'pink_petals[facing=north,flower_amount=4]')


def clipped(k, x, z, y):
    """A tree clipped to clouds, in a pot of white stone."""
    g = k.g; T = Mat('trim'); lv = S('jungle_leaves', distance='1', persistent='true', waterlogged='false')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): g.set(x + a, y + 1, z + b, T.b if a or b else 'rooted_dirt')
    for v in range(2, 7): g.set(x, y + v, z, 'jungle_wood[axis=y]')
    for dx, dy, dz, r in ((0, 7, 0, 1.6), (2, 5, 0, 1.2), (-2, 5, 1, 1.2), (0, 4, -2, 1.2), (1, 4, 2, 1.0)):
        for a in (-2, -1, 0, 1, 2):
            for b in (-1, 0, 1):
                for c in (-2, -1, 0, 1, 2):
                    if a * a + b * b * 1.8 + c * c <= r * r + .3: g.put(x + dx + a, y + dy + b, z + dz + c, lv)


CASTLES = {'folk_jungle': siam}
