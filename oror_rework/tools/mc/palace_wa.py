"""palace_wa.py (r114, the user: "江戸城とか…再現したいな", "もっとファンタジとかも参考にね　荘厳に美しく"): Edo's castle at its greatest, in Kan'ei's time. Over a moat on all sides walls of stone in the curve of a fan; the great gate with its square within, where the way bends; the
outer yard with the hall of the hundred guards, stores, the garden of the second bailey; the inner moat and the causeway; on the second foot of stone the palace: a sea of roofs, hall behind hall about small courts (表・中奥・大奥); the turret that looks to Fuji on its corner,
long galleries on the walls; behind it all, on a foot of its own fourteen high, the keep of five roofs, their edges of copper, the greatest there was. Nothing on it but what was there: gables, gilt at their peaks. Measures of the keep: twenty-two fathoms and five feet over its foot."""
from grandeast import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_wa as GW
import fillyard as FY
import grandshift as SH
import quarter as QT

C, W, D = 75, 151, 201
A, B, K = 7, 18, 32                                                     # the outer yard, the inner one, the keep's foot


def edo(P):
    k = Castle('castle', P, 21, work='bracket lintel blind', bracket='wood', frame='wood', niche=('dark_oak_fence', None), rims={'croof': 'copper'},
               wall=('white_concrete', dict(near='smooth_quartz')), base=('andesite cobblestone stone cobblestone stone_bricks', dict(vary=.62)), trim=('polished_deepslate', dict()), quoin=('smooth_stone polished_andesite', dict()),
               ridge=('polished_deepslate', dict()), roof=('deepslate_tiles', dict()), croof=('waxed_weathered_cut_copper', dict()), copper=('waxed_oxidized_cut_copper', dict()), bark=('spruce_planks', dict()), wood=('dark_oak_planks', dict()), beam=('dark_oak_planks', dict()), floor=('spruce_planks', dict(foot=0)),
               glass=('white_stained_glass_pane', dict()), pave=('gravel', dict()), flag=('smooth_stone', dict()), mat=('bamboo_mosaic', dict()))
    g = k.g; k.mid = (C, 100); BS, Q, D_ = Mat('base'), Mat('quoin'), Mat('wood')
    # ------------------------------------------------------------------------------------ the moat
    for x in range(W):
        for z in range(D):
            d = min(x, W - 1 - x, z, 199 - z); g.set(x, 0, z, 'water[level=0]' if 0 < d < 16 or d >= 16 and False else '#base' if d <= 0 else '#base'); k.floors[(x, z)] = 0
            if d == 0 and not (z == 199 and abs(x - C) < 5): g.set(x, 1, z, 'andesite_wall')
    for x in range(-60, 5):                                             # the western bailey's own moat, one water with the other
        for z in range(50, 178):
            d = min(x + 60, z - 50, 177 - z); e = d == 0 and (x < 0 or z in (50, 177)); n = x < 0 or 51 <= z <= 176
            if x < 0 or n and x == 0: g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0; g.set(x, 1, z, 'andesite_wall' if e else AIR)
    # ------------------------------------------------------------------------------------ the outer foot of stone, folded so that no one stands under it unseen
    k.ishi(12, 12, 138, 186, 0, A, 3, corner='quoin'); [k.ishi(x, 176, x + 16, 191, 0, A, 3, corner='quoin') for x in (12, 122)]; [k.ishi(8, z, 14, z + 14, 0, A, 3, corner='quoin', sides='wns') for z in (100, 40)]; [k.ishi(136, z, 142, z + 14, 0, A, 3, corner='quoin', sides='ens') for z in (100, 40)]
    great_gate(k)
    for a in ((29, 186, 58, 186, 'south'), (92, 186, 121, 186, 'south'), (12, 17, 12, 116, 'west'), (12, 124, 12, 175, 'west'), (138, 175, 138, 17, 'east'), (138, 12, 12, 12, 'north')): k.dobei(*a[:4], A, a[4])
    for x, z, a, b, n in ((21, 183, 6, 6, 3), (129, 183, 6, 6, 3), (15, 107, 4, 5, 2), (135, 107, 4, 5, 2), (15, 47, 4, 5, 2), (135, 47, 4, 5, 2), (16, 16, 4, 4, 2), (134, 16, 4, 4, 2)): GW.yagura(k, x, z, a, b, A, n)
    # ------------------------------------------------------------------------------------ the outer yard
    long_house(k, 24, 150, 58, 156, A, 'the hundred guards'); [GW.storehouse(k, 16 + i * 10, 132, A) for i in range(3)]; long_house(k, 24, 166, 52, 171, A); garden(k, 116, 150, A)
    for x, z, h, r in ((20, 122, 8, 5), (60, 160, 8, 5), (30, 177, 7, 4), (64, 128, 7, 4), (92, 172, 8, 5), (130, 128, 7, 4), (16, 80, 8, 4), (134, 80, 8, 4), (16, 30, 7, 4), (134, 30, 7, 4), (16, 62, 7, 4), (134, 62, 7, 4)): k.tree(x, z, A, 'pine', h, r)
    for x, z in ((48, 178), (102, 178), (18, 96), (132, 96), (46, 128), (90, 128), (112, 178)): k.tree(x, z, A, 'cherry', 7, 4)
    for x in range(62, 90):
        for z in (143, 144, 145): g.set(x, A, z, '#flag')
    for z in range(126, 165): [g.set(C - 23 + q, A, z, '#flag') for q in (-2, -1, 0, 1, 2)]
    for z in range(165, 172): [g.set(x, A, z, '#flag') for x in range(99, 104)]
    for x in range(54, 104):
        for z in (161, 162, 163): g.set(x, A, z, '#flag')
    for x, z in ((57, 138), (49, 138), (57, 124), (49, 124), (70, 160), (84, 160), (98, 160)): GW.toro(k, x, z, A)
    west(k, P)
    # ------------------------------------------------------------------------------------ the inner moat, the causeway, the second foot
    for x in range(20, 131):
        for z in range(119, 125):
            if abs(x - 52) > 4: g.set(x, A, z, 'water[level=0]' if 119 < z < 124 and 20 < x < 130 else '#base'); g.set(x, A - 1, z, '#base'); [g.set(x, A + v, z, AIR) for v in (1, 2, 3)]
    k.ishi(24, 17, 126, 114, A, B, 3, corner='quoin'); k.ishi(24, 104, 38, 118, A, B, 3, corner='quoin', sides='ws')
    middle_gate(k)
    for a in ((39, 114, 45, 114, 'south'), (59, 114, 126, 114, 'south'), (24, 17, 24, 103, 'west'), (126, 113, 126, 17, 'east'), (126, 17, 24, 17, 'north')): k.dobei(*a[:4], B, a[4])
    fujimi(k, 31, 111); GW.yagura(k, 119, 108, 5, 5, B, 3); GW.yagura(k, 31, 25, 5, 5, B, 2); GW.yagura(k, 119, 25, 5, 5, B, 2)     # (r115, the user: "なんか一部の建物重なってない？") their eaves clear of the outer corner's
    gallery(k, 70, 109, 112, 113, B)                                    # the long turret on its wall
    palace(k, P)
    # ------------------------------------------------------------------------------------ the keep on its foot
    k.ishi(54, 24, 96, 56, B, K, 5, corner='quoin'); k.flight(C, B, 74, K - B, 'north', 3, role='quoin')
    for z in range(54, 62): [g.set(C + q, y, z, AIR) for q in range(-3, 4) for y in range(K + 1, K + 6)]; 
    for z in range(56, 62): [g.set(C + q, K, z, '#flag') for q in range(-3, 4)]; [g.set(C + q, y, z, '#base') for q in range(-4, 5) for y in range(B + 1, K)]
    for a in ((54, 56, 70, 56, 'south'), (80, 56, 96, 56, 'south'), (54, 24, 54, 55, 'west'), (96, 55, 96, 24, 'east'), (96, 24, 54, 24, 'north')): k.dobei(*a[:4], K, a[4], h=3, loops=0)
    keep(k, C, 39, K, P)
    k.gate = dict(z=187, half=2, y=(1, 6), under=(188, 193), x=C); k.start = (C, 1, 200); k.way_in = C
    # (the user: "ちょっと余白が多いし") the lords' houses, stores and stables that stood in every yard of it
    QT.pack(k, [(15, 126, 135, 183), (-44, 68, 2, 158), (15, 20, 22, 124), (128, 20, 135, 124), (27, 98, 124, 111)], keep=[(56, 158, 104, 166), (72, 160, 78, 166), (48, 119, 56, 165), (98, 165, 106, 180), (46, 98, 58, 112), (-2, 116, 16, 124)], seed=11, most=40, high=24,
            order=('home_2', 'shop_1', 'cot_1', 'store', 'home_1', 'cot_3', 'shop_3', 'home_3', 'cot_2', 'hall_1', 'shop_2', 'barracks', 'shop_5', 'hall_5', 'shop_4'))
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(1, lambda k, x, z, y, r: GW.toro(k, x, z, y)), (2, fl(FY.bed, tree='pine', h=6, soil='moss_block', flowers=('fern', 'azalea', 'blue_orchid'), hedge=None, edge='flag', dens=.3)), (1, fl(FY.crate)), (2, fl(FY.well)), (2, fl(FY.stores)), (2, fl(FY.booth))]
    FY.fill(k, C, [(15, 126, 135, 183), (-44, 68, 2, 158), (15, 20, 22, 124), (128, 20, 135, 124)], KD, gap=1, pairs=False, aisle=0)
    k.gunstand(40, A, 182); k.gunstand(110, A, 182); k.gunstand(60, B, 107); k.gunstand(116, B, 98)
    for i, c in enumerate(('red', 'white', 'purple', 'yellow', 'blue')): [GW.nobori(k, C + s * (26 + 4 * i), 165, A, c) for s in (-1, 1)]
    return k


def west(k, P):
    """The western bailey (西の丸), where the old lord lives: a foot of its own in the moat, a bridge to the outer yard, a palace half as large as the great one about its garden, turrets on three corners."""
    g = k.g; D_ = Mat('wood'); k.ishi(-48, 62, 3, 164, 0, A, 3, corner='quoin'); k.ishi(-52, 146, -34, 169, 0, A, 3, corner='quoin', sides='wse')
    for a in ((-32, 164, 3, 164, 'south'), (-48, 67, -48, 145, 'west'), (3, 163, 3, 125, 'east'), (3, 115, 3, 63, 'east'), (3, 62, -48, 62, 'north')): k.dobei(*a[:4], A, a[4])
    GW.yagura(k, -43, 159, 6, 6, A, 3); GW.yagura(k, -43, 67, 5, 5, A, 2); GW.yagura(k, -1, 159, 4, 5, A, 2); GW.yagura(k, -1, 67, 4, 4, A, 2)
    for x in range(2, 15):                                              # the bridge between the two feet, a roofed gate at its end
        for q in range(-3, 4):
            z = 120 + q; g.set(x, A, z, D_.b if x < 12 else '#flag'); g.set(x, A - 1, z, D_.sb('top')) if x in (5, 9) else None; [g.set(x, A + v, z, AIR) for v in range(1, 6)]; g.set(x, A + 1, z, 'dark_oak_fence') if abs(q) == 3 and 3 < x < 12 else None
    for z in (117, 123): [g.set(3, A + v, z, D_.b) for v in range(1, 6)]; [g.set(0, A + v, z, D_.b) for v in range(1, 6)]
    k.sweep(-1, 116, 4, 124, A + 6, 2, gable='z', rise=.5, curl=.4)
    for i, (x0, z0, x1, z1, ax, ka, h) in enumerate(((-40, 78, -20, 89, 'x', 'south', 6), (-14, 77, -4, 93, 'z', None, 5), (-42, 96, -30, 110, 'z', None, 5))): hall(k, x0, z0, x1, z1, A, h, ax, ka, 'bark' if i == 2 else 'roof')
    with SH.at(k, -132, 0, -16): garden(k, 116, 150, A, False)
    for x, z, h, r_ in ((-22, 96, 8, 4), (-40, 116, 7, 4), (-10, 100, 7, 4)): k.tree(x, z, A, 'pine' if h != 7 or x < -30 else 'cherry', h, r_)
    for x, z in ((-28, 80), (-34, 80), (-38, 100), (-8, 86)): k.chest(x, A + 2, z, 'south')
    k.table(-28, 82, -24, 82, A + 2); k.bed(-38, A + 2, 104, 'east')


def great_gate(k):
    """The great gate (大手門): over the bridge a low gate of two posts under a small roof; behind it the square, walls and slits on all sides; to the right, through the long turret, the way on, and up."""
    g = k.g; D_ = Mat('wood'); Q = Mat('quoin'); x0, x1, z0, z1 = 62, 88, 165, 186
    for x in range(x0, x1 + 1):                                         # the square, cut into the foot
        for z in range(z0, z1 + 4):
            for y in range(1, A + 12): g.set(x, y, z, AIR) if x0 < x < x1 and z > z0 else None
            g.set(x, 0, z, '#flag' if x0 < x < x1 and z > z0 else '#base')
    for z in range(z0, z1 + 1):
        for x in (x0, x1): [g.set(x, y, z, '#base' if y < A else '#quoin') for y in range(1, A + 1)]
    for x in range(x0, x1 + 1): [g.set(x, y, z0, '#base' if y < A else '#quoin') for y in range(1, A + 1)]
    for x in list(range(x0, C - 4)) + list(range(C + 5, x1 + 1)):       # its outer wall
        for z in (185, 186, 187): [g.set(x, y, z, '#base' if y < 3 else '#quoin' if y == 3 else AIR) for y in range(1, 4)]
    k.dobei(x0, 186, C - 5, 186, 3, 'south', h=4); k.dobei(C + 5, 186, x1, 186, 3, 'south', h=4)
    for s in (-1, 1):                                                   # the outer gate
        for z in (186, 187): [g.set(C + s * 4, y, z, D_.b) for y in range(0, 8)]; [g.set(C + s * 3, y, z, D_.b) for y in range(1, 7)]
    for q in range(-5, 6): [g.set(C + q, y, z, D_.b) for y in (7, 8) for z in (186, 187)]
    k.sweep(C - 5, 186, C + 5, 187, 9, 2, gable='x', rise=.5, curl=.4)
    for z in range(188, 200):                                           # the bridge
        for q in range(-4, 5): g.set(C + q, 0, z, D_.b); g.set(C + q, 1, z, AIR); g.set(C + q, 1, z, 'dark_oak_fence') if abs(q) == 4 else None
        if z % 4 == 0: [g.set(C + s * 4, 2, z, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]') for s in (-1, 1)]
    for q in range(-4, 5): g.set(C + q, 0, 200, '#flag')
    for a in ((x0, z0, x1, z0, 'north'), (x0, 184, x0, z0 + 1, 'west')): k.dobei(*a[:4], A, OPP[a[4]] if False else a[4])
    # ---- the inner gate: a passage through the foot under the long turret, then the stair
    for x in range(86, 96):
        for z in range(170, 181):
            inn = 172 <= z <= 178
            for y in range(1, A + 1): g.set(x, y, z, AIR if inn and y < 7 else '#wood' if inn else '#quoin' if x in (88, 95) else '#base')
            g.set(x, 0, z, '#flag' if inn else '#base')
        if x in (88, 92): [g.set(x, y, z, D_.b) for y in range(1, 7) for z in (172, 178)]; [g.set(x, 6, z, D_.b) for z in range(172, 179)]
    t = k.storey(86, 166, 95, 184, A, 5, 2, 2, 5); r = k.sweep(86, 166, 95, 184, t, 3, curl=.5, gable='z'); GW.finial(k, 90, r + 1, 168, 1) if False else None; k.hafu(85, t + 1, 175, 'west', 4, 5, kara=True, gold='gold_block')
    for z in (174, 175, 176): [g.set(95, A + v, z, AIR) for v in (1, 2, 3)] if False else None
    k.flight(96, 0, 175, A, 'east', 3, role='quoin')
    for x in range(96, 104): [g.set(x, y, z, AIR) for z in range(172, 179) for y in range(max(1, x - 94), A + 7)]
    for x in range(96, 104): [g.set(x, y, z, '#base') for z in (170, 171, 179, 180) for y in range(1, A)]; [g.set(x, A, z, '#quoin') for z in (171, 179)]
    for x in range(103, 107): [g.set(x, A, z, '#flag') for z in range(172, 179)]


def middle_gate(k):
    """The way into the inner bailey: the causeway, a stair of eleven steps cut into the wall, a gate house across its head."""
    g = k.g; D_ = Mat('wood'); x = 52
    for z in range(100, 119):
        for q in range(-5, 6): [g.set(x + q, y, z, AIR if abs(q) < 5 else '#base' if y < B else '#quoin') for y in range(A + 1, B + (9 if abs(q) < 5 else 1))]; g.set(x + q, A, z, '#flag') if abs(q) < 5 else None
    k.flight(x, A, 117, B - A, 'north', 3, role='quoin')
    for z in range(100, 107): [g.set(x + q, y, z, '#base' if y < B else '#flag') for q in range(-4, 5) for y in range(A, B + 1)]
    for s in (-1, 1):
        for z in (101, 105): [g.set(x + s * 4, y, z, D_.b) for y in range(B + 1, B + 7)]
        for z in range(101, 106): [g.set(x + s * 5, y, z, '#base') for y in range(B + 1, B + 7)]; [g.set(x + s * 8, y, z, '#base') for y in range(B + 1, B + 7)]; [g.set(x + s * q, B + 6, z, '#quoin') for q in (5, 6, 7, 8)]; [g.set(x + s * q, y, z, '#base') for q in (6, 7) for y in range(B + 1, B + 6)]
    for z in (101, 105): [g.set(x + q, B + 6, z, D_.b) for q in range(-4, 5)]
    t = k.storey(x - 9, 100, x + 9, 106, B + 6, 5, 2, 2, 5); k.sweep(x - 9, 100, x + 9, 106, t, 3, curl=.5, gable='x'); k.hafu(x, t + 1, 108, 'south', 4, 4, gold='gold_block')


def long_house(k, x0, z0, x1, z1, y, name=''):
    """A long low house for guards: open rooms to the yard, a roof of tiles."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): e = x in (x0, x1) or z in (z0, z1); g.set(x, y, z, '#base' if e else '#floor'); [g.set(x, y + v, z, ('#wood' if (x - x0) % 4 == 0 or v == 4 or v == 1 and z != z1 else AIR if z == z1 and (x - x0) % 8 in (1, 2, 3) else 'white_stained_glass_pane' if z == z1 and v > 1 else '#wood' if z == z1 else '#wall') if e else AIR) for v in range(1, 5)]
    k.kiri(x0, z0, x1, z1, y + 5, 'x', 2, 1); [k.bed(x, y + 1, z0 + 1, 'east') for x in range(x0 + 6, x1 - 4, 10)]; k.chest(x0 + 1, y + 1, z0 + 1, 'south'); k.table(x0 + 10, z0 + 3, x0 + 13, z0 + 3, y + 1)
    for x in range(x0 + 6, x1, 8): g.set(x, y + 4, (z0 + z1) // 2, lantern(k.P['lamp'], True))


def gallery(k, x0, z0, x1, z1, y): t = k.storey(x0, z0, x1, z1, y, 5, 2, 2, 5); k.kiri(x0, z0, x1, z1, t, 'x', 2, 1); [k.g.set((x0 + x1) // 2 + q, y + v, z0, AIR) for q in (0, 1) for v in (1, 2, 3)]; [k.g.set(x, y + 4, (z0 + z1) // 2, lantern(k.P['lamp'], True)) for x in range(x0 + 5, x1, 9)]; k.chest(x0 + 1, y + 1, z0 + 2, 'east'); k.chest(x1 - 1, y + 1, z0 + 2, 'west')


def fujimi(k, cx, cz):
    """The turret of three storeys from which one saw Fuji."""
    y = B
    for i, (a, b, h) in enumerate(((7, 6, 6), (6, 5, 5), (4, 3, 5))):
        t = k.storey(cx - a, cz - b, cx + a, cz + b, y, h, 1, 2, 4, floor='#mat')
        if i < 2:
            k.sweep(cx - a, cz - b, cx + a, cz + b, t, 2, curl=.3, top=3, reach=5); [k.hafu(cx + dx * (a + 1), t + 1, cz + dz * (b + 1), f, 3, 3, gold='gold_block') for f, (dx, dz) in DIRS.items() if (i == 0) == (dz != 0)]; k.up_ = None
            for q in range(y + 1, t + 2): k.g.set(cx - 2, q, cz - 1, S('ladder', facing='south', waterlogged='false')); k.g.set(cx - 2, q, cz - 2, '#wood')
            y = t + 1
        else: r = k.sweep(cx - a, cz - b, cx + a, cz + b, t, 2, curl=.4, gable='x', reach=5); [GW.finial(k, cx + s * (a - 2), r + 1, cz, s) for s in (-1, 1)]
        for q in (y, y + 1, y + 2): k.g.set(cx - 2, q, cz - 1, AIR) if i < 2 and q > y else None
    for v in (1, 2, 3): [k.g.set(cx + 7, B + v, cz - 3 + q, AIR) for q in (0, 1)]; [k.g.set(cx + q, B + v, cz - 6, AIR) for q in (0, 1)]


def hall(k, x0, z0, x1, z1, y, h=5, ax='x', kara=None, roof='roof', open_=''):
    """One house of the palace: raised a step, a walk about it, paper and plaster between its posts, mats within."""
    g = k.g; D_ = Mat('wood')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2): e = min(x - x0, x1 - x, z - z0, z1 - z); g.set(x, y + 1, z, D_.sb('top') if e < 0 else '#mat'); g.set(x, y, z, 'andesite'); k.floors[(x, z)] = y; [g.set(x, y + 1 + v, z, AIR) for v in range(1, h + 1)]
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(n + 1): x, z = at(q, 0); p = q % 4 == 0 or q == n; [g.set(x, y + 1 + v, z, D_.b if p or v == h else 'white_stained_glass_pane' if v < 4 else '#wall') for v in range(1, h + 1)]
        for c in ({n // 2, n // 2 + 1} | ({n // 4, 3 * n // 4} if n > 18 else set())): x, z = at(c, 0); [g.set(x, y + 1 + v, z, AIR) for v in (1, 2, 3)]
    r = k.sweep(x0, z0, x1, z1, y + h + 2, 3, rise=.6, bend=.035, curl=.5, gable=ax, reach=6, role=roof)
    if kara: dx, dz = DIRS[kara]; k.hafu((x0 + x1) // 2 if dz else (x1 + 2 if dx > 0 else x0 - 2), y + h + 3, (z1 + 2 if dz > 0 else z0 - 2) if dz else (z0 + z1) // 2, kara, 4, 5, kara=True, gold='gold_block')
    for x in range(x0 + 5, x1 - 2, 7): g.set(x, y + h, (z0 + z1) // 2, lantern(k.P['lamp'], True))
    return r


def palace(k, P):
    """The palace of the inner bailey (本丸御殿): the great hall of audience to the south-east, the white room and the black behind it, the lord's own rooms, the women's quarters; walks between, small courts with a tree or a rock in each."""
    g = k.g; y = B
    for x, z0, z1 in ((C, 56, 113), (52, 76, 100)): pass
    H = [(84, 88, 108, 103, 'x', 'south', 6), (96, 66, 114, 80, 'z', None, 5), (102, 42, 118, 58, 'z', None, 5), (62, 80, 78, 96, 'z', None, 5), (32, 85, 44, 97, 'z', None, 5), (32, 63, 50, 76, 'x', None, 5), (32, 39, 46, 55, 'z', None, 5), (100, 20, 108, 34, 'z', None, 4)]      # (r115: three blocks of eaves to every one of them, and a strip of sky between)
    for i, (x0, z0, x1, z1, ax, ka, h) in enumerate(H): hall(k, x0, z0, x1, z1, y, h, ax, ka, 'bark' if i in (5, 6) else 'roof')
    def link(x0, z0, x1, z1):                                           # walks under roofs from house to house
        ax = 'x' if x1 - x0 > z1 - z0 else 'z'
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): g.set(x, y, z, 'andesite'); g.set(x, y + 1, z, '#floor'); [g.set(x, y + 1 + v, z, AIR) for v in (1, 2, 3)]
        for u in range(0, (x1 - x0 if ax == 'x' else z1 - z0) + 1, 3):
            for s in (0, 1): x, z = (x0 + u, (z0, z1)[s]) if ax == 'x' else ((x0, x1)[s], z0 + u); [g.set(x, y + 1 + v, z, '#wood') for v in (1, 2, 3)]
        k.kiri(x0, z0, x1, z1, y + 5, ax, 1, 0)
    for a in ((104, 81, 107, 87), (108, 59, 111, 65), (79, 91, 83, 94), (45, 88, 61, 91), (38, 77, 41, 84), (36, 56, 39, 62), (104, 35, 107, 41)): link(*a)
    for x in range(26, 125):                                            # what lies between: raked gravel, moss, stones, a tree here and there
        for z in range(19, 113):
            if g.get(x, y, z) == '#pave' and g.empty(x, y + 1, z) and (x * 7 + z * 3) % 37 == 0 and not (50 < x < 100 and 20 < z < 78): g.set(x, y, z, 'moss_block'); g.set(x, y + 1, z, ('azalea', 'fern', 'andesite')[(x + z) % 3])
    for x, z, t_, h in ((88, 78, 'cherry', 5), (56, 72, 'pine', 6), (54, 84, 'cherry', 5), (90, 66, 'pine', 6), (120, 84, 'pine', 6), (28, 80, 'pine', 6), (98, 34, 'cherry', 5) if False else (122, 56, 'pine', 6), (28, 50, 'cherry', 5), (62, 104, 'pine', 6), (120, 40, 'cherry', 5)): k.tree(x, z, y, t_, h, 3)
    for z in range(75, 109): [g.set(C + q, y, z, '#flag') for q in (-1, 0, 1)] if z > 97 else None
    for x in range(52, 82): [g.set(x, y, z, '#flag') for z in (98, 99, 100)]
    for x in (80, 81, 82): [g.set(x, y, z, '#flag') for z in range(74, 101)]
    for x in range(72, 83): [g.set(x, y, z, '#flag') for z in (75, 76, 77)]
    GW.stage(k, 88, 73, y) if False else None; k.bed(37, y + 2, 64, 'east'); k.bed(37, y + 2, 66, 'east'); k.bed(35, y + 2, 44, 'east'); k.bed(35, y + 2, 47, 'east'); k.bed(106, y + 2, 50, 'east')
    for x, z in ((86, 90), (106, 90), (98, 70), (112, 70), (104, 46), (116, 46), (64, 82), (76, 82), (34, 86), (42, 86), (48, 64), (34, 53), (44, 53), (102, 24), (106, 24)): k.chest(x, y + 2, z, 'south')
    k.table(92, 95, 98, 95, y + 2); k.table(104, 74, 106, 74, y + 2); k.table(68, 88, 70, 88, y + 2)


def garden(k, cx, cz, y, red=True):
    """The garden of the second bailey: a pond in the form of the sign for heart, islands, a bow of a bridge, a tea house, irises, stones, pines."""
    g = k.g
    for x in range(cx - 20, cx + 20):
        for z in range(cz - 17, cz + 16):
            if not (96 <= x <= 135 and 128 <= z <= 168): continue
            dx, dz = x - cx, z - cz; d = (dx / 13.5) ** 2 + (dz / 9.5) ** 2 + .22 * math.sin(dx * .55) + .2 * math.cos(dz * .7 + dx * .2); isl = min(math.hypot(dx - 5, dz + 2), math.hypot(dx + 6, dz - 1) + .8) < 2.3
            if d < .85 and not isl: g.set(x, y, z, 'water[level=0]'); g.set(x, y + 1, z, 'lily_pad' if (dx * 7 + dz * 3) % 17 == 0 else AIR)
            else:
                g.set(x, y, z, 'moss_block' if d < 1.7 or isl else '#pave')
                if d < 1.1 and not isl and (dx + dz) % 3 == 0: g.set(x, y + 1, z, ('andesite', 'stone', 'mossy_cobblestone')[(dx * 3 + dz) % 3])
                elif 1.1 < d < 1.6 and (dx * 5 + dz * 3) % 8 == 0: g.set(x, y + 1, z, ('azalea', 'fern', 'blue_orchid', 'azalea')[(dx + dz) % 4])
    k.tree(cx + 5, cz - 2, y, 'pine', 6, 3); k.tree(cx - 16, cz + 9, y, 'pine', 8, 4); k.tree(cx + 14, cz - 12, y, 'cherry', 7, 4); k.tree(cx - 14, cz - 12, y, 'cherry', 6, 4); GW.maple(k, cx + 15, cz + 10, y, 6) if red else k.tree(cx + 15, cz + 10, y, 'pine', 6, 3)
    for q in range(-5, 6):
        h = 1 + (abs(q) < 4) + (abs(q) < 2)
        for s in (-1, 0, 1): g.set(cx - 1 + s, y + h - (abs(q) == 5), cz + 4 + q - 4, 'spruce_planks'); [g.set(cx - 1 + s, y + h + v - (abs(q) == 5), cz + q, AIR) for v in (1, 2, 3)]
        for s in (-2, 2): g.set(cx - 1 + s, y + h, cz + q, 'spruce_planks'); g.set(cx - 1 + s, y + h + 1, cz + q, 'dark_oak_fence')
    x0, z0 = cx - 18, cz - 4                                            # the tea house
    hall(k, x0 + 1, z0 - 2, x0 + 7, z0 + 4, y, 4, 'z', None, 'bark'); [GW.toro(k, x, z, y) for x, z in ((cx - 9, cz - 9), (cx + 10, cz + 9), (cx + 1, cz + 11))]


def keep(k, cx, cz, y, P):
    """The keep of Kan'ei (寛永度天守): five roofs, a floor to each, plain black below the windows, white above, gables great and small in their order, the ridge gilt at its ends; the lord's seat on the ground floor, treasure under the top."""
    g = k.g; W_, D_ = Mat('wall'), Mat('wood'); dims = ((17, 13), (15, 11), (12, 9), (10, 7), (7, 5)); hs = (9, 9, 9, 8, 7); Y = y; fl = []; no = dict(gold='gold_block', role='croof')
    for i, ((a, b), h) in enumerate(zip(dims, hs)):
        t = Y + h; fl.append(Y)
        for x in range(cx - a, cx + a + 1):
            for z in range(cz - b, cz + b + 1):
                d = min(x - cx + a, cx + a - x, z - cz + b, cz + b - z)
                for q in range(0, h + 1): g.set(x, Y + q, z, (D_.b if q < (3 if i == 0 else 1) or q == h and False else W_.b) if d == 0 else '#mat' if q == 0 else AIR)
        for f, n, at in k.sides(cx - a, cz - b, cx + a, cz + b):
            m = n / 2; step = 5
            for u in range(-int(m // step), int(m // step) + 1):
                q0 = int(m + u * step)
                if not 2 <= q0 <= n - 2: continue
                for q in (q0 - 1, q0, q0 + 1):
                    for v in ((4, 5) if i else (4, 5)): x, z = at(q, 0); g.set(x, Y + v, z, 'dark_oak_fence')
                    x, z = at(q, 1); g.put(x, Y + 3, z, W_.up(OPP[f])); g.put(x, Y + 6, z, W_.sb('top'))
            
        if i < 4:
            na = dims[i + 1][0]; ov = 3; k.sweep(cx - a, cz - b, cx + a, cz + b, t, ov, curl=.4, bend=.02, rise=.5, top=ov + a - na, role='croof', under='#wall')
            for f, (dx, dz) in DIRS.items():
                fx, fz = cx + dx * (a + 1), cz + dz * (b + 1)
                if i == 0: [k.hafu(fx + (s * 8 if dz else 0), t + 1, fz + (s * 6 if dx else 0), f, 4, 4, **no) for s in (-1, 1)]
                if i == 1 and dx: k.hafu(fx, t + 1, cz, f, 7, 6, steep=.75, **no)
                if i == 1 and dz: k.hafu(cx, t + 1, fz, f, 5, 5, kara=True, **no)
                if i == 2 and dz: [k.hafu(cx + s * 6, t + 1, fz, f, 4, 4, **no) for s in (-1, 1)]
                if i == 2 and dx: k.hafu(fx, t + 1, cz, f, 4, 4, **no)
                if i == 3 and dz: k.hafu(cx, t + 1, fz, f, 5, 5, **no)
                if i == 3 and dx: k.hafu(fx, t + 1, cz, f, 3, 4, kara=True, **no)
            Y = t + 1
        else:
            r = k.sweep(cx - a, cz - b, cx + a, cz + b, t, 4, curl=.5, bend=.035, gable='x', rise=.64, role='croof', under='#wall')
            for s, f in ((1, 'south'), (-1, 'north')): k.hafu(cx, t + 1, cz + s * (b + 3), f, 4, 4, kara=True, **no)
            for s in (-1, 1): [g.set(cx + s * (a - 2), r + v, cz, 'gold_block') for v in (1, 2)]
            for u in range(-a - 1, a + 2):                              # the walk round the top floor
                for w in range(-b - 1, b + 2):
                    if max(abs(u) - a - 1, abs(w) - b - 1): continue
                    g.put(cx + u, Y, cz + w, D_.sb('top')); g.set(cx + u, Y + 1, cz + w, 'gold_block' if abs(u) == a + 1 and abs(w) == b + 1 else 'dark_oak_fence') if g.empty(cx + u, Y + 1, cz + w) else None
    for i in range(4):                                                  # stairs, now along one wall, now along the other
        n = fl[i + 1] - fl[i]; a, b = dims[i + 1]; w = -1 if i % 2 else 1; k.climb(cx - w * (n // 2), fl[i], cz + w * (b - 2) - (1 if w > 0 else 0), n, 'east' if w > 0 else 'west')
    k.throne(cx, y, cz - 9, 'south', 3, 4, cloth='red_wool', back=4); k.carpet(cx - 1, cz - 4, cx + 1, cz + 12, y + 1, 'red_wool')
    for q in range(-2, 3): [g.set(cx + q, y + v, cz + 13, AIR) for v in range(1, 6)]
    k.hafu(cx, y + 6, cz + 15, 'south', 4, 3, kara=True, **no)
    for s in (-1, 1):
        for z in (cz - 5, cz + 1, cz + 7): [g.set(cx + s * 8, y + v, z, D_.b if v < 7 else 'gold_block') for v in range(1, hs[0])]
        for x in (cx + s * 5, cx + s * 12): g.set(x, y + hs[0] - 1, cz + 3, lantern(P['lamp'], True))
        k.chest(cx + s * 15, y + 1, cz - 11, 'south'); k.chest(cx + s * 13, y + 1, cz - 11, 'south')
    for i in (1, 2, 3):
        [g.set(cx + s * 4, fl[i] + hs[i] - 1, cz, lantern(P['lamp'], True)) for s in (-1, 1)]; [k.chest(cx + s * (dims[i][0] - 1), fl[i] + 1, cz, 'west' if s > 0 else 'east') for s in (-1, 1)]; k.shelves(cx - 3, cz - dims[i][1] + 1, cx + 3, cz - dims[i][1] + 1, fl[i] + 1, 2)
    [k.chest(cx + q, fl[4] + 1, cz - 4) for q in (-2, 2)]; g.set(cx, fl[4] + 1, cz - 4, 'gold_block'); g.set(cx, fl[4] + 6, cz, lantern(P['lamp'], True))


CASTLES = {'folk_wa': edo}
