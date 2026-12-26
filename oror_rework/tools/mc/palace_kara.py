"""palace_kara.py (r114, the user: "紫禁城とか江戸城とかそういうやつをできれば再現したいな", "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the Purple Forbidden City, a hundred and fifty wide and two hundred deep. In its own order from the
south: the noon gate between its arms (午門); the river of golden water in its bow and five bridges; the gate of supreme harmony; the great court with a two-storeyed pavilion on either hand; on three terraces of marble the three halls (太和殿, 中和殿, 保和殿); the gate of
heavenly purity; then, where the emperor's rooms lie, what the empress Wu built at Luoyang (明堂): a tower of three storeys, square, twelve-sided and round, two hundred and ninety feet of it, a ball of gold on top; the garden; the gate of divine might. To either side
six palaces in their walled courts (東西六宮), before them the halls of letters and of arms. Round it all the wall with its four corner towers, and the moat. Plan after the maps, forms after photographs in the Library of Congress."""
from grandeast import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_kara as GK
import fillyard as FY
import quarter as QT

C, W, D = 75, 151, 202
RD = 'stripped_mangrove_log'


def city(P):
    k = Castle('castle', P, 31, work='bracket frieze blind', bracket='beam', frame='beam', niche=('warped_fence', 'dark_prismarine'), frieze=('blue_glazed_terracotta dark_prismarine', dict(lay='two')),
               wall=('red_concrete', dict()), red=('red_concrete red_nether_bricks', dict(eave=1)), base=('stone_bricks', dict()), trim=('smooth_quartz diorite', dict()), roof=('bamboo_mosaic bamboo_planks', dict(course=4)),
               ridge=('bamboo_planks', dict()), beam=('dark_prismarine prismarine_bricks', dict(lay='alt')), blue=('blue_concrete lapis_block', dict(course=5)), bridge_=('lapis_block', dict()), wood=('mangrove_planks', dict()), floor=('polished_granite', dict(foot=0)),
               glass=('yellow_stained_glass_pane', dict()), pave=('smooth_stone polished_andesite', dict(lay='tile')))
    k.stains = ('red', 'yellow', 'orange', 'yellow'); k.mid = (C, 100); k.lim_ = (0, 220)
    g = k.g; T, BS = Mat('trim'), Mat('base')
    k.pave(8, 8, W - 9, D - 1, 0, '#pave')
    for x in range(0, W):                                               # the moat
        for z in range(0, D):
            d = min(x, W - 1 - x, z, 199 - z if 0 else D - 1 - z); south = z > 184
            if south and 54 <= x <= 96: continue
            if d == 0 or d == 7 or south and x in (53, 97): g.set(x, 0, z, T.b); g.set(x, 1, z, 'diorite_wall' if d == 7 or south and x in (53, 97) else AIR)
            elif d < 7: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, AIR)
    for z in range(16, D): [g.set(C + q, 0, z, 'smooth_quartz' if abs(q) < 2 else 'polished_andesite') for q in (-2, -1, 0, 1, 2)]                       # the emperor's way
    # ------------------------------------------------------------------------------------ the wall, its corner towers, its four gates
    H = 11
    for a in ((9, 178, 62, 185), (88, 178, 141, 185), (9, 9, 15, 185), (135, 9, 141, 185), (9, 9, 141, 15)): GK.block(k, *a, 0, H)
    for x, z in ((12, 182), (138, 182), (12, 12), (138, 12)): GK.corner(k, x, z, H)
    noon(k, H + 2); side_gates(k, H)
    # ------------------------------------------------------------------------------------ within the noon gate: the river, five bridges, the gate of supreme harmony
    river(k)
    GK.terrace(k, 56, 146, 94, 159, 0, 2); steps(k, C, 160, 2, 3, 0); steps(k, C, 145, 2, 3, 0, back=True); [steps(k, C + s * 13, 160, 2, 1, 0) for s in (-1, 1)]
    GK.big(k, 60, 149, 90, 156, 2, 8, 2, double=True); open_through(k, C, 149, 156, 2, 2, 4)
    for s in (-1, 1):                                                   # lesser gates beside it, galleries all round the two courts
        x0, x1 = (41, 55) if s < 0 else (95, 109); lang(k, x0, 151, x1, 155, 0, 'south', through=(x0 + x1) // 2)
        a = 40 if s < 0 else 106; lang(k, a, 162, a + 4, 176, 0, 'east' if s < 0 else 'west'); lang(k, a, 126, a + 4, 149, 0, 'east' if s < 0 else 'west'); lang(k, a, 72, a + 4, 110, 0, 'east' if s < 0 else 'west', through=92)
        tower_hall(k, C + s * 33, 118, s)
    # ------------------------------------------------------------------------------------ the three halls on their three terraces
    harmony(k)
    # ------------------------------------------------------------------------------------ the inner court: its gate, the tower of light, the garden, the gate of divine might
    for s in (-1, 1): wall(k, C + s * 11, 67, C + s * 32, 67, 6)
    GK.terrace(k, 64, 63, 86, 71, 0, 1); steps(k, C, 72, 1, 3, 0); steps(k, C, 62, 1, 3, 0, back=True); GK.big(k, 67, 65, 83, 69, 1, 6, 2, double=False); open_through(k, C, 65, 69, 1, 2, 4)
    light(k, C, 42); garden(k)
    # ------------------------------------------------------------------------------------ to either side: six palaces and six, the halls of arms and of letters, the dowager's garden
    for s in (-1, 1):
        for i, x0 in enumerate((17, 32)):
            for j, z0 in enumerate((17, 35, 53)):
                x = x0 if s < 0 else W - 1 - x0 - 13; court(k, x, z0, x + 13, z0 + 15, 'south', kind=(i + j) % 3)
        a, b = (17, 38) if s < 0 else (112, 133); court(k, a, 73, b, 97, 'south', kind=3, big=True); court(k, a, 100, b, 124, 'south', kind=4 if s < 0 else 5, big=True); court(k, a, 128, b, 156, 'south', kind=6, big=True)
        for z in (28, 46, 64, 98, 126, 158): k.lamp(C + s * 60 if z % 4 else C + s * 34, z, 0)
    for s in (-1, 1):
        for z in (131, 137, 143): k.lamp(C + s * 6, z, 0)
        GK.hua(k, C + s * 13, 191, 0) if False else None; GK.censer(k, C + s * 9, 134, 0); GK.censer(k, C + s * 20, 140, 0)
    k.gate = dict(z=186, half=2, y=(1, 7), under=(187, 194), x=C); k.start = (C, 1, D - 1)
    # (the user: "ちょっと余白が多いし") between the great courts and the wall, as on the old maps: offices, stores, stables, wells, houses of those who served
    QT.pack(k, [(16, 17, 134, 172)], keep=[(C - 34, 126, C + 34, 149), (C - 6, 60, C + 6, 175), (C - 30, 160, C + 30, 175), (C - 22, 18, C + 22, 70)], seed=21, most=30, high=18, order=('shop_1', 'cot_1', 'home_1', 'shop_3', 'hall_1', 'cot_3', 'shop_5', 'hall_5', 'cot_2', 'shop_2', 'home_2', 'store'))
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    FY.fill(k, C, [(16, 17, 134, 172)], [(1, fl(FY.crate)), (2, fl(FY.well)), (2, fl(FY.stores)), (2, fl(FY.bed, tree='pine', h=6, soil='moss_block', flowers=('peony' if False else 'pink_tulip', 'fern', 'azalea'), hedge=None)), (2, fl(FY.booth)), (2, fl(FY.wagon))])
    k.gunstand(28, H, 182); k.gunstand(W - 1 - 28, H, 182); k.gunstand(28, H, 12); k.gunstand(W - 1 - 28, H, 12)
    inside(k, P)
    for dz in (-1, 0, 1): [g.set(C + q, 0, 78 + dz, '#pave') for q in range(-6, 7)] if False else None
    return k


def steps(k, x, z, y, w, y0=0, back=False, rail=True):
    """A flight of marble down from a terrace at y, its first step at z, to the south (or the north)."""
    g = k.g; T = Mat('trim'); s = -1 if back else 1
    for i in range(y - y0 + 0):
        for q in range(-w - 1, w + 2):
            zz = z + s * i; v = y - i
            if abs(q) == w + 1:
                [g.set(x + q, h, zz, T.b) for h in range(y0, v + 1)]; g.set(x + q, v + 1, zz, 'diorite_wall') if rail else None
            else: [g.set(x + q, h, zz, T.b) for h in range(y0, v)]; g.set(x + q, v, zz, T.st('south' if back else 'north')); [g.set(x + q, h, zz, AIR) for h in range(v + 1, v + 6)]
    for q in range(-w, w + 1): [g.set(x + q, h, z - s, AIR) for h in (y + 1, y + 2)]


def open_through(k, x, z0, z1, y, w, h):
    for z in range(z0, z1 + 1): [k.g.set(x + q, y + v, z, AIR) for q in range(-w, w + 1) for v in range(1, h + 1)]


def wall(k, x0, z0, x1, z1, h=6, y=0, gap=()):
    """A palace wall: red on a white foot, yellow tiles over it."""
    g = k.g; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); vx, vz = abs(uz), abs(ux); R = Mat('roof'); lo, hi = ('east', 'west') if vx else ('south', 'north')
    for q in range(n + 1):
        x, z = x0 + ux * q, z0 + uz * q
        if (x, z) in gap: continue
        [g.set(x, y + v, z, '#trim' if v == 1 else '#beam' if v == h else '#wall') for v in range(1, h + 1)]; g.set(x, y + h + 1, z, R.b); g.set(x, y + h + 2, z, R.sb())
        for s, f in ((-1, lo), (1, hi)): g.put(x + vx * s, y + h + 1, z + vz * s, R.st(f))


def lang(k, x0, z0, x1, z1, y, f, h=4, through=None):
    """A long low gallery round a court (廊廡): a wall at its back, red pillars and lattice to the court, a yellow roof along it."""
    g = k.g; ax = 'x' if f in ('north', 'south') else 'z'
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): g.set(x, y, z, '#floor'); k.floors[(x, z)] = y; [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
    for ff, n, at in k.sides(x0, z0, x1, z1):
        for q in range(n + 1):
            x, z = at(q, 0); front = ff == f
            for v in range(1, h + 1): g.set(x, y + v, z, ('red_concrete' if q % 4 == 0 and v < h else '#beam' if v == h else 'mangrove_fence' if v > 1 else '#red') if front else '#beam' if v == h else '#wall')
    m = ((x0 + x1) if ax == 'x' else (z0 + z1)) // 2; doors = [through] if through is not None else [m - 6, m + 6] if (x1 - x0 if ax == 'x' else z1 - z0) > 16 else [m]
    for u in doors:
        for ff, n, at in k.sides(x0, z0, x1, z1):
            if ff == f or through is not None and ff == OPP[f]:
                q0 = u - (x0 if ax == 'x' else z0)
                for q in (-1, 0, 1) if through is not None else (0,): x, z = at(q0 + q, 0); [g.set(x, y + v, z, AIR) for v in (1, 2, 3)]
    k.kiri(x0, z0, x1, z1, y + h + 1, ax, 1, 1, fill='#red')


def noon(k, H):
    """The noon gate: a U of red wall higher than the rest, three ways through it, on its middle the hall under two roofs, on its arms a gallery and two pavilions each (五鳳楼)."""
    g = k.g; T = Mat('trim'); z0, z1 = 175, 187
    GK.block(k, 57, z0, 93, z1, 0, H); GK.block(k, 57, z1 - 1, 66, 200, 0, H); GK.block(k, 84, z1 - 1, 93, 200, 0, H)
    for x in range(58, 66): [g.set(x, H + v, z, AIR) for v in (1, 2) for z in (z1 - 1, z1)]
    for x in range(85, 93): [g.set(x, H + v, z, AIR) for v in (1, 2) for z in (z1 - 1, z1)]
    for x, w, h in ((C, 2, 8), (C - 7, 1, 6), (C + 7, 1, 6)):
        for z in range(z0 - 1, z1 + 2):
            for q in range(-w, w + 1): [g.set(x + q, y, z, AIR) for y in range(1, h + 1 - (abs(q) == w))]; g.set(x + q, 0, z, 'smooth_quartz' if w == 2 and abs(q) < 2 else '#pave')
        for z in (z0, z1):
            for q in range(-w - 1, w + 2):
                for y in range(1, h + 2):
                    if g.get(x + q, y, z) not in (AIR, 'minecraft:air'): g.set(x + q, y, z, T.b)
    GK.big(k, 62, 178, 88, 185, H, 8, 2, double=True)
    for s in (-1, 1):
        x = 61.5 + (0 if s < 0 else 27); a = 61 if s < 0 else 89
        GK.pav(k, a, 196, H, 4, 6); lang(k, a - 2, 187, a + 2, 191, H, 'east' if s < 0 else 'west', 4) if False else None
        for z in range(188, 191): k.lamp(a, 189, H, 2) if z == 189 else None
        for i in range(H):                                              # up to it from within: a ramp along its foot on either side
            xx = C + s * (20 + i); [g.set(xx, i + 1, z, T.st('west' if s < 0 else 'east')) or [g.set(xx, y, z, '#base') for y in range(0, i + 1)] or [g.set(xx, y, z, AIR) for y in range(i + 2, i + 6)] for z in (173, 174)]
            g.set(xx, i + 1, 172, '#red'); g.set(xx, i + 2, 172, '#trim'); [g.set(xx, y, 172, '#red') for y in range(0, i + 1)]
    # the walk of the wall lies two lower: steps down to it
    for s in (-1, 1):
        for i, x in enumerate((56, 55) if s < 0 else (94, 95)):
            for z in range(179, 185): g.set(x, H - i, z, T.st('east' if s < 0 else 'west')); [g.set(x, H - i + v, z, AIR) for v in range(1, 5)]
        for z in range(179, 185): x = 57 if s < 0 else 93; [g.set(x, H + v, z, AIR) for v in (1, 2)]
        for x in range(*((34, 45) if s < 0 else (106, 117))): pass
        a, b = (43, 46) if s < 0 else (104, 107)                        # from the ramp's head to the wall
        for x in range(a, b + 1):
            for z in range(172, 179): [g.set(x, y, z, '#pave' if y == 11 else '#red' if y > 2 else '#base') for y in range(0, 12)]; [g.set(x, y, z, AIR) for y in range(12, 17)]


def side_gates(k, H):
    """The gates of divine might, of the east and of the west: a tower on the wall, a way through it."""
    g = k.g; T = Mat('trim'); GK.block(k, 60, 7, 90, 17, 0, H)
    for x, w, h in ((C, 2, 7),):
        for z in range(6, 19):
            for q in range(-w, w + 1): [g.set(x + q, y, z, AIR) for y in range(1, h + 1 - (abs(q) == w))]; g.set(x + q, 0, z, '#pave')
    for z in range(0, 8):                                               # over the moat
        for q in range(-3, 4): g.set(C + q, 0, z, T.b if abs(q) == 3 else '#pave'); g.set(C + q, 1, z, 'diorite_wall' if abs(q) == 3 else AIR)
    GK.big(k, 64, 9, 86, 15, H, 6, 2, double=True); [k.g.set(x, H + v, z, AIR) for x in (60, 90) for z in range(10, 15) for v in (1, 2)]
    for s in (-1, 1): x = 12 if s < 0 else 138; GK.pav(k, x, 142, H, 3, 6)


def river(k):
    g = k.g; T = Mat('trim'); zc = lambda x: 167 + 4.2 * math.cos((x - C) / 34 * math.pi / 2 * 1.15)
    for x in range(46, 105):
        for z in range(158, 176):
            d = abs(z - zc(x))
            if d <= 2.0: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, AIR)
            elif d <= 3.0 and z > 160: g.set(x, 0, z, T.b); g.set(x, 1, z, 'diorite_wall' if x % 4 else T.b)
    for x, w in ((C, 2), (C - 8, 1), (C + 8, 1), (C - 15, 1), (C + 15, 1)):
        z_ = round(zc(x))
        for q in range(-w - 1, w + 2):
            for u in range(-4, 5):
                h = 0 if abs(u) == 4 else 1 if abs(u) >= 2 else 2
                if abs(q) == w + 1: g.set(x + q, h, z_ + u, T.b); g.set(x + q, h + 1, z_ + u, T.b if u % 2 == 0 else 'diorite_wall')
                else:
                    [g.set(x + q, y, z_ + u, T.b) for y in range(0, h) if abs(u) > 1]; g.set(x + q, h, z_ + u, T.b if abs(u) < 2 else T.st('north' if u > 0 else 'south')) if h else g.set(x + q, 0, z_ + u, 'smooth_quartz'); [g.set(x + q, y, z_ + u, AIR) for y in range(h + 1, h + 4)]


def tower_hall(k, x, z, s):
    """A pavilion of two storeys to the side of the great court (体仁閣, 弘義閣)."""
    g = k.g; x0, x1, z0, z1 = x - 4, x + 4, z - 7, z + 7; GK.terrace(k, x0 - 1, z0 - 1, x1 + 1, z1 + 1, 0, 2); f = 'west' if s > 0 else 'east'
    for q in (-2, -1, 0, 1, 2):
        X = x - s * 5; g.set(X, 3, z + q, AIR); g.set(X, 4, z + q, AIR); [(g.set(X - s * (i + 1), 2 - i, z + q, Mat('trim').st('east' if s > 0 else 'west')), g.set(X - s * (i + 1), 1 - i, z + q, '#trim')) for i in range(2)]
    for lv, (y, m, h) in enumerate(((2, 0, 6), (11, 1, 5))):
        a, b, c, d = x0 + m, x1 - m, z0 + m, z1 - m
        for xx in range(a, b + 1):
            for zz in range(c, d + 1): g.set(xx, y, zz, '#floor'); [g.set(xx, y + v, zz, AIR) for v in range(1, h + 1)]
        for ff, n, at in k.sides(a, c, b, d):
            for q in range(n + 1): X, Z = at(q, 0); [g.set(X, y + v, Z, 'red_concrete' if q % 4 == 0 else Mat('red').b if v == 1 or v == h - 1 else 'mangrove_fence' if ff != OPP[f] else '#wall') for v in range(1, h)]; g.set(X, y + h, Z, '#beam')
            if lv:
                for q in range(-1, n + 2): X, Z = at(q, 1); g.put(X, y, Z, '#wood'); g.set(X, y + 1, Z, 'mangrove_fence')
        for q in (-1, 0, 1): X = (a if s > 0 else b); [g.set(X, y + v, z + q, AIR) for v in (1, 2, 3)] if not lv or not q else None
        k.sweep(a, c, b, d, y + h + 1, 3, rise=.5, curl=1.3, gable='z' if lv else None, top=None if lv else 4, ridge='ridge', role='roof', fill='#red')
    for v in range(3, 12): g.set(x, v, z0 + 1, S('ladder', facing='south', waterlogged='false')); g.set(x, v, z0, '#red' if v < 11 else '#beam')
    g.set(x, 12, z0 + 1, AIR) if False else None
    [g.set(x, 11 + v, z0 + 1, S('ladder', facing='south', waterlogged='false') if v == 0 else AIR) for v in (0, 1, 2)]; g.set(x, 11, z0, '#beam')


def harmony(k):
    """Three terraces in the form of the sign for work, on them the hall of supreme harmony under two roofs, the square one, the hall of preserving harmony."""
    g = k.g; T = Mat('trim')
    for i, y in enumerate((3, 6, 9)):
        m = (2 - i) * 3
        for a in ((50 - m, 100 - m, 100 + m, 124 + m), (60 - m, 88 - m, 90 + m, 104 + m), (55 - m, 75 - m, 95 + m, 89 + m)):
            for x in range(a[0], a[2] + 1):
                for z in range(a[1], a[3] + 1): [g.set(x, v, z, '#pave' if v == y else T.b) for v in range(y - 3, y + 1)]; k.floors[(x, z)] = y; [g.set(x, y + v, z, AIR) for v in range(1, 4)]
        inn = lambda x, z: any(a[0] <= x <= a[2] and a[1] <= z <= a[3] for a in ((50 - m, 100 - m, 100 + m, 124 + m), (60 - m, 88 - m, 90 + m, 104 + m), (55 - m, 75 - m, 95 + m, 89 + m)))
        for x in range(50 - m, 101 + m):
            for z in range(75 - m, 125 + m):
                if inn(x, z) and not all(inn(x + p, z + q) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))):
                    g.set(x, y, z, T.b); g.set(x, y + 1, z, T.b if (x + z) % 3 == 0 else 'diorite_wall'); g.set(x, y + 2, z, T.sb()) if (x + z) % 3 == 0 else None
                    for dx, dz in DIRS.values():
                        if not inn(x + dx, z + dz): g.put(x + dx, y, z + dz, T.up(OPP[outward(dx, dz)]))
    for i, y in enumerate((3, 6, 9)):                                   # up in the middle and at the sides, before and behind
        m = (2 - i) * 3
        for x, w in ((C, 4), (C - 17, 1), (C + 17, 1)): steps(k, x, 125 + m, y, w, y - 3)
        steps(k, C, 74 - m, y, 3, y - 3, back=True)
    GK.big(k, 55, 104, 95, 120, 9, 11, 4, double=True, hall=True)
    # ---- the middle hall: square, one roof drawn to a ball of gold
    for x in range(69, 82):
        for z in range(88, 101): g.set(x, 9, z, '#floor'); [g.set(x, 9 + v, z, AIR) for v in range(1, 9)]
    GK.cols(k, 69, 88, 81, 100, 9, 6, 4)
    for f, n, at in k.sides(71, 90, 79, 98):
        for q in range(n + 1): x, z = at(q, 0); [g.set(x, 9 + v, z, 'red_concrete' if q % 4 == 0 else AIR if q in (3, 4, 5) and v < 5 else Mat('red').b if v in (1, 6) else 'mangrove_fence') for v in range(1, 7)]
    GK.bracket(k, 69, 88, 81, 100, 16); t = k.sweep(69, 88, 81, 100, 17, 3, rise=.62, curl=1.4, ridge='ridge', role='roof')
    [g.set(C, t + v, 94, 'gold_block') for v in (1, 2, 3)]
    GK.big(k, 60, 77, 90, 85, 9, 7, 3, double=True)


def light(k, x, z):
    """The tower of light (明堂): three storeys for the seasons, the hours and the turning year: below four-square and red, then twelve-sided under yellow, above round under blue; a mast through all of it, a ball of fire on top."""
    g = k.g; T = Mat('trim')
    for i, (r, y) in enumerate(((22, 3), (20, 6), (18, 9))): GK.terrace(k, x - r - 2, z - r + 1, x + r + 2, z + r - 1, y - 3, y)
    for i, (r, y) in enumerate(((22, 3), (20, 6), (18, 9))): steps(k, x, z + r, y, 3, y - 3); steps(k, x, z - r, y, 2, y - 3, back=True)
    y = 9; a = 14; h = 10                                                # ---- the square storey
    for xx in range(x - a, x + a + 1):
        for zz in range(z - a, z + a + 1): g.set(xx, y, zz, '#floor'); [g.set(xx, y + v, zz, AIR) for v in range(1, h + 3)]
    GK.cols(k, x - a, z - a, x + a, z + a, y, h, 4)
    for f, n, at in k.sides(x - a + 2, z - a + 2, x + a - 2, z + a - 2):
        for q in range(n + 1): xx, zz = at(q, 0); p = q % 4 == 0; [g.set(xx, y + v, zz, 'red_concrete' if p else '#beam' if v >= h - 1 else Mat('red').b if v == 1 else 'mangrove_fence' if v < h - 2 else 'gold_block' if q % 4 == 2 else '#red') for v in range(1, h + 1)]
        for q in (n // 2 - 1, n // 2, n // 2 + 1): xx, zz = at(q, 0); [g.set(xx, y + v, zz, AIR) for v in range(1, 6)]
    GK.bracket(k, x - a, z - a, x + a, z + a, y + h); k.sweep(x - a, z - a, x + a, z + a, y + h + 1, 4, rise=.5, curl=1.5, top=8, ridge='ridge', role='roof')
    y2 = y + h + 6; drum(k, x, z, y2, 11, 12, 12, 'roof', 5, 6); y3 = y2 + 12 + 6; drum(k, x, z, y3, 8, 11, 24, 'roof', 4, 5); y4 = y3 + 11 + 5; t = drum(k, x, z, y4, 5, 9, 24, 'blue', 4, 99); y3 = y4
    for v in range(0, 9): g.set(x, t + v, z, 'gold_block' if v < 2 or v in (4, 5) else 'waxed_copper_block' if v < 6 else 'chain[axis=y,waterlogged=false]' if v == 6 else 'gold_block' if v == 7 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for dx, dz in DIRS.values(): g.set(x + dx, t + 4, z + dz, 'gold_block'); g.set(x + dx, t + 5, z + dz, 'gold_block')
    # ---- the mast (巨木十圍) and the stair about it, floor to floor
    for v in range(y + 1, y3 + 8): [g.set(x + dx, v, z + dz, 'red_concrete' if v % 6 else 'gold_block') for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    ring = [(3, -2), (3, -1), (3, 0), (3, 1), (3, 2), (2, 3), (1, 3), (0, 3), (-1, 3), (-2, 3), (-3, 2), (-3, 1), (-3, 0), (-3, -1), (-3, -2), (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3)]
    path = [(dx, dz) for dx, dz in [(2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2)]]
    v = y; i = 0; way = {}
    while v < y3:
        dx, dz = path[i % 16]; nx = path[(i + 1) % 16]; corner = (dx, dz) in ((2, 2), (-2, 2), (-2, -2), (2, -2)); X, Z = x + dx, z + dz; f = outward(nx[0] - dx, nx[1] - dz)
        if corner: g.set(X, v, Z, '#wood')
        else: v += 1; g.set(X, v, Z, Mat('wood').st(f)); g.set(X, v - 1, Z, Mat('wood').up(OPP[f])) if g.empty(X, v - 1, Z) else None
        way[(X, Z, v)] = 1; [g.set(X, v + q, Z, AIR) for q in (1, 2, 3)]; i += 1
    top = v
    for (X, Z, q) in way:                                               # a rail on its outer side
        for ddx, ddz in DIRS.values():
            c = (X + ddx, q + 1, Z + ddz)
            if max(abs(c[0] - x), abs(c[2] - z)) == 3 and g.empty(*c) and q not in (y, y + 1, y2 - 1, y2, y3 - 1, y3) and not g.empty(c[0], q, c[2]) and False: g.set(*c, 'mangrove_fence')
    k.light_top = top


def drum(k, x, z, y, r, h, n, role, over, cap):
    """A storey of many sides: pillars at its corners, lattice, a rail round it, a roof whose rings follow its form."""
    g = k.g; ap = lambda an: math.cos(math.pi / n) / math.cos((an + math.pi / n) % (2 * math.pi / n) - math.pi / n); R, T = Mat(role), Mat('ridge' if role == 'roof' else 'bridge_')
    dist = lambda dx, dz: math.hypot(dx, dz) / (ap(math.atan2(dz, dx)) if (dx or dz) else 1)
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            d = dist(dx, dz)
            if d > r + 1.6: continue
            g.set(x + dx, y, z + dz, '#floor' if d <= r + .5 else '#wood')
            for v in range(1, h + 1): g.set(x + dx, y + v, z + dz, AIR) if d <= r + .5 else None
            if d > r + .5: g.set(x + dx, y + 1, z + dz, 'mangrove_fence'); continue
            edge = any(dist(dx + a, dz + b) > r + .5 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                an = math.degrees(math.atan2(dz, dx)) % (360 / min(n, 12)); post = min(an, 360 / min(n, 12) - an) < 4.6; door = min(abs(dx), abs(dz)) == 0
                for v in range(1, h + 1): g.set(x + dx, y + v, z + dz, '#beam' if v >= h - 1 else AIR if door and v < 4 else 'red_concrete' if post else Mat('red').b if v == 1 or v == h - 2 else 'mangrove_fence')
    H = {}
    for dx in range(-r - over - 1, r + over + 2):
        for dz in range(-r - over - 1, r + over + 2):
            d = dist(dx, dz)
            if d <= r + over + .5:
                q = r + over + .5 - d
                if q <= cap: H[(x + dx, z + dz)] = round((.5 + .55 * int(q) + .028 * int(q) ** 2 * (1.6 if cap > 50 else 1)) * 2) / 2
    k.field(H, role, y + h + 1, thick=.5); return y + h + 1 + math.ceil(max(H.values()))


def garden(k):
    """The garden behind: old pines and cypresses, a rock with a pavilion on it, a pond with a bridge, paths of pebbles."""
    g = k.g; T = Mat('trim')
    for x in range(48, 103):
        for z in range(17, 23):
            if abs(x - C) > 4: g.set(x, 0, z, 'moss_block' if (x * 3 + z) % 5 else 'grass_block[snowy=false]'); (g.set(x, 1, z, ('fern', 'azalea', 'peony' if False else 'pink_tulip', 'allium')[(x + z) % 4]) if (x * 5 + z * 3) % 7 == 0 else None)
    for s in (-1, 1):
        k.tree(C + s * 8, 20, 0, 'pine', 7, 3); k.tree(C + s * 26, 20, 0, 'cherry', 6, 3)
        for a in range(-4, 5):
            for b in range(-2, 3):
                if (a / 4.4) ** 2 + (b / 2.6) ** 2 <= 1: g.set(C + s * 17 + a, 0, 20 + b, 'water[level=0]'); g.set(C + s * 17 + a, 1, 20 + b, 'lily_pad' if (a + b) % 4 == 0 else AIR)


def court(k, x0, z0, x1, z1, f, kind=0, big=False):
    """One palace in its walls: its gate to the south, the hall at the back on a low terrace, a wing on either side, trees, jars of water against fire."""
    g = k.g; m = (x0 + x1) // 2; h = 4
    gap = {(m + q, z1) for q in ((-1, 0, 1) if big else (0, 1))}
    wall(k, x0, z1, x1, z1, 4, gap=gap); wall(k, x0, z0, x1, z0, 4); wall(k, x0, z0, x0, z1, 4); wall(k, x1, z0, x1, z1, 4)
    for (x, z) in gap: g.set(x, 0, z, '#trim'); g.set(x, 4, z, '#beam'); g.set(x, 5, z, '#roof'); g.set(x, 6, z, '#roof|sb|bottom'); [g.put(x, 5, z + s, Mat('roof').st('south' if s < 0 else 'north')) for s in (-1, 1)]
    a, b, d = (x0 + 3, x1 - 3, 7) if big else (x0 + 2, x1 - 2, 5); zz = z0 + 2 + d - 1
    for x in range(a, b + 1):                                           # the hall
        for z in range(z0 + 2, zz + 1):
            e = x in (a, b) or z in (z0 + 2, zz); g.set(x, 1, z, '#trim' if e else '#floor'); k.floors[(x, z)] = 1; [g.set(x, 1 + v, z, AIR) for v in range(1, h + 1)]
            if e:
                q = x - a; fr = z == zz and x not in (a, b)
                for v in range(1, h + 1): g.set(x, 1 + v, z, '#beam' if v == h else ('red_concrete' if q % 3 == 0 else '#red' if v == 1 else 'mangrove_fence') if fr else '#wall')
    for q in (0, 1) if not big else (-1, 0, 1): [g.set(m + q, 1 + v, zz, AIR) for v in (1, 2, 3)]; g.set(m + q, 1, zz + 1, Mat('trim').st('north')); g.set(m + q, 0, zz + 1, '#trim')
    k.sweep(a, z0 + 2, b, zz, 6, 2, rise=.6, curl=1.3, gable='x', ridge='ridge', role='roof', fill='#red')
    if big or kind != 1:                                                # the wings
        for s, (p, q_) in ((-1, (x0 + 1, x0 + 3)), (1, (x1 - 3, x1 - 1))):
            w0, w1 = zz + 3, z1 - 3
            if w1 - w0 < 3: continue
            for x in range(p, q_ + 1):
                for z in range(w0, w1 + 1):
                    e = x in (p, q_) or z in (w0, w1); inner = x == (q_ if s < 0 else p); g.set(x, 0, z, '#floor'); [g.set(x, v, z, ('#beam' if v == 4 else ('red_concrete' if (z - w0) % 3 == 0 else 'mangrove_fence' if v > 1 else '#red') if inner and z not in (w0, w1) else '#wall') if e else AIR) for v in range(1, 5)]
            z = (w0 + w1) // 2; [g.set(q_ if s < 0 else p, v, z, AIR) for v in (1, 2, 3)]; k.kiri(p, w0, q_, w1, 5, 'z', 1, 0, fill='#red')
    c = (zz + 2 + z1) // 2
    if kind in (0, 3): [k.tree(m + s * (4 if big else 2) + (0 if s < 0 else (0 if big else 1)), c + (2 if big else 0), 0, 'cherry' if s < 0 else 'pine', 5, 2) for s in ((-1, 1) if big else (-1,))]
    elif kind in (4, 5):                                                # a garden court: a pond, a rock, a tree
        for dx in range(-4, 5):
            for dz in range(-3, 4):
                r_ = (dx / 4.3) ** 2 + (dz / 3.2) ** 2
                if r_ <= 1: g.set(m + dx + (3 if dx > 5 else 0), 0, c + dz, 'water[level=0]' if abs(dx) > 1 else '#trim'); g.set(m + dx, 1, c + dz, 'lily_pad' if abs(dx) > 1 and (dx + dz) % 4 == 0 else AIR)
    else: [g.set(m + s, 1, c, 'water_cauldron[level=3]') for s in ((-2, 3) if not big else (-4, 4))]
    if big: GK.censer(k, m, z1 - 4, 0) if kind == 6 else None; [k.lamp(m + s * 3, z1 - 2, 0, 2) for s in (-1, 1)]
    k.chest(a + 1, 2, z0 + 3, 'south'); k.bed(b - 1, 2, z0 + 3, 'south') if not big else k.chest(b - 1, 2, z0 + 3, 'south')


def inside(k, P):
    """The throne in the hall of supreme harmony: pillars wound with gold in rows, the dais in the middle; a book hall in that of preserving harmony; beds and tables in the rest."""
    g = k.g; y = 9; T = Mat('trim')
    for x in range(58, 93):
        for z in range(107, 118): g.set(x, y, z, 'gold_block' if (x - C) % 6 == 0 and (z - 106) % 6 == 0 else 'polished_granite' if (x + z) % 2 else 'polished_blackstone')
    for x in range(C - 15, C + 16, 5):
        for z in (109, 116):
            if abs(x - C) > 2 or z == 109: [g.set(x, y + q, z, 'red_concrete' if 1 < q < 10 else 'gold_block') for q in range(1, 13)]
    k.throne(C, y, 110, 'south', 3, 4, cloth='yellow_wool', back=6); k.carpet(C - 1, 116, C + 1, 119, y + 1, 'yellow_wool')
    for x in (C - 10, C + 10, C - 5, C + 5): k.chandelier(x, y + 12, 113, 3)
    for s in (-1, 1): k.chest(C + s * 14, y + 1, 107, 'south'); k.chest(C + s * 12, y + 1, 107, 'south'); g.set(C + s * 16, y + 1, 114, 'waxed_cut_copper'); g.set(C + s * 16, y + 2, 114, lantern(P['lamp']))
    for x in range(C - 19, C + 20):
        for z in range(105, 120): g.put(x, y + 13, z, 'gold_block' if (x - C) % 5 == 0 and (z - 112) % 5 == 0 else '#beam' if (x + z) % 2 else '#floor') if g.empty(x, y + 13, z) and 57 < x < 93 and 106 < z < 118 else None
    k.shelves(64, 79, 68, 79, 10, 3); k.shelves(82, 79, 86, 79, 10, 3); k.table(72, 81, 78, 81, 10); k.chest(62, 10, 80, 'east'); k.chest(88, 10, 80, 'west')


CASTLES = {'folk_kara': city}
