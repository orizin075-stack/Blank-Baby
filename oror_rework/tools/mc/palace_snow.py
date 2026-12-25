"""palace_snow.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the Kremlin of Moscow in the reign of the first tsars, drawn together and heaped up. Red walls with merlons like swallows' tails and a dozen towers under tents of green tile, a moat before them, over it the Saviour's gate (the
user: no clocks: it had none before 1491 either); a white hill of arcades; on it the square of the cathedrals, white with domes of gold - the Dormition to one side, the Archangel to the other - the bell tower of Ivan the Great, the palace of the Terem; one step higher the church of the great tent among its eight chapels. Four
colours: brick, white, gold, green."""
import math
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_snow as GS
import fillyard as FY

C, W, D = 75, 151, 201
L1, L2 = 10, 18


def kremlin(P):
    k = Castle('castle', P, 61, frieze=('blue_glazed_terracotta smooth_quartz', dict(lay='two')), wall=('bricks', dict()), white=('smooth_quartz', dict()), base=('stone_bricks', dict()), trim=('smooth_quartz diorite', dict()), roof=('dark_prismarine warped_planks', dict(course=4)),
               timber=('stripped_spruce_log[axis=x] spruce_planks', dict()), wood=('dark_oak_planks', dict()), red=('red_concrete red_nether_bricks', dict()), white2=('smooth_quartz', dict(foot=0)), green=('green_concrete dark_prismarine', dict()), gold=('gold_block', dict()),
               floor=('spruce_planks', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('light_blue_stained_glass_pane', dict()), pave=('smooth_stone polished_andesite', dict(lay='tile')))
    g = k.g; T = Mat('trim'); k.mid = (C, 100); k.pave(6, 6, W - 7, 184, 0, '#pave'); H = 14
    # ------------------------------------------------------------------------------------ the moat, the stone bridge
    for x in range(4, W - 4):
        for z in range(186, 197):
            e = x in (4, W - 5) or z in (186, 196); g.set(x, 0, z, '#base' if e else 'water[level=0]'); k.floors[(x, z)] = 0; g.set(x, 1, z, 'brick_wall' if x % 5 else '#wall') if z == 196 and abs(x - C) > 5 else None
    for z in range(184, D):
        for q in range(-5, 6):
            g.set(C + q, 0, z, '#wall' if abs(q) == 5 else '#pave'); k.floors[(C + q, z)] = 0
            if abs(q) == 5: g.set(C + q, 1, z, '#wall'); g.set(C + q, 2, z, '#wall' if z % 4 < 2 else T.sb()); g.set(C + q, 3, z, lantern()) if z % 8 == 1 else None
    # ------------------------------------------------------------------------------------ the wall and its towers
    for a, b, f in (((8, 180), (C - 9, 180), 'south'), ((C + 9, 180), (W - 9, 180), 'south'), ((8, 8), (8, 180), 'west'), ((W - 9, 8), (W - 9, 180), 'east'), ((8, 8), (W - 9, 8), 'north')): GS.kwall(k, a, b, f, 0, H)
    GS.tent(k, C, 178, 9, 0, 35, 34, gate=True)
    for s in (-1, 1): GS.tent(k, C + s * 14, 179, 4, 0, 21, 17)
    for x, z, h, rf in ((10, 178, 27, 24), (W - 11, 178, 30, 26), (10, 10, 24, 21), (W - 11, 10, 26, 22)):
        k.tower(x, z, 6, 0, h, belts=(12, 20), headh=6, win=7, n=4, a0=20, foot=2.2, floors=(7, 14, 20), rolef='base'); k.lanterned(x, z, 5, h + 3, rf + 3, needles=0); k.tentgables(x, z, 5, h + 3, 2); [g.set(x + dx, y, z + dz, '#wall') for y in (h + 1, h + 2) for dx in range(-6, 7) for dz in range(-6, 7) if 3.8 < math.hypot(dx, dz) <= 5.4]; GS.star(k, x, h + rf + 7, z)
    for x, z in ((36, 180), (W - 37, 180), (10, 136), (W - 11, 136), (10, 94), (W - 11, 94), (10, 52), (W - 11, 52), (44, 10), (W - 45, 10)): GS.tent(k, x, z, 5, 0, 21, 19)
    # ------------------------------------------------------------------------------------ the lower yard: the arsenal, the house of the orders, the king of cannon, the king of bells
    for s in (-1, 1):
        x0, x1 = (18, 48) if s < 0 else (W - 49, W - 19); t = k.hall(x0, 152, x1, 164, 0, (7, 7), bay=6, wide=1, role='wall', plinth=2); k.roof(x0, 152, x1, 164, t + 1, 'x', 1.5, 1, hip=1.5, crest=False); m = (x0 + x1) // 2
        [k.arch(m + d, 0, 152, 'north', 1, 5, 3, orders=1) for d in (-8, 8)]; k.table(m - 3, 157, m + 3, 158, 1)
        for v in range(1, 9): g.set(x0 + 3, v, 162, S('ladder', facing='north', waterlogged='false')); g.set(x0 + 3, v, 163, '#wall')
        for v in (8, 9): g.set(x0 + 3, v, 162, AIR) if v > 7 else None
        for x in range(x0 + 7, x1 - 3, 6): k.bed(x, 8, 155, 'north'); k.chandelier(x, 6, 158, 1)
        k.chest(x1 - 3, 1, 155, 'south'); k.chest(x1 - 3, 8, 155, 'south'); k.chest(x0 + 3, 1, 155, 'south')
    GS.cannon(k, C - 20, 140, 0); bell(k, C + 20, 140, 0)
    k.masu(C - 11, 146, C + 11, 164, 0, 8, 'e', 153, half=2)
    # ------------------------------------------------------------------------------------ the white hill, a stair of honour under two porches
    k.podium(20, 18, W - 21, 122, 0, L1, role='white', lean=9, rib=7, top='#pave'); GS.arcade(k, 20, 18, W - 21, 122, 0, L1); rail(k, 20, 18, W - 21, 122, L1, 6)
    k.flight(C, 0, 122 + L1, L1, 'north', 5, role='trim', under='white'); [g.set(C + q, L1 + v, z, AIR) for z in range(116, 123) for q in range(-5, 6) for v in range(1, 6)]
    for s in (-1, 1): k.flight(C + s * 40, 0, 122 + L1, L1, 'north', 2, role='trim', under='white'); [g.set(C + s * 40 + q, L1 + v, 122, AIR) for q in range(-2, 3) for v in range(1, 5)]
    for s in (-1, 1): tentporch(k, C + s * 9, 119, L1)
    # ------------------------------------------------------------------------------------ the square of the cathedrals
    cathedral(k, 42, 97, 12, 14, L1, 22, 4, P); cathedral(k, W - 43, 99, 10, 11, L1, 18, 3, P)
    ivan(k, W - 38, 66, L1)
    terem(k, 23, 26, L1, P)
    # ------------------------------------------------------------------------------------ one step higher: the great tent among its chapels
    k.podium(C - 22, 26, C + 22, 74, L1, L2, role='white', lean=9, rib=7, top='#pave'); GS.arcade(k, C - 22, 26, C + 22, 74, L1, L2 - L1); rail(k, C - 22, 26, C + 22, 74, L2, 5)
    k.flight(C, L1, 74 + L2 - L1, L2 - L1, 'north', 4, role='trim', under='white'); [g.set(C + q, L2 + v, z, AIR) for z in range(70, 75) for q in range(-4, 5) for v in range(1, 6)]
    cx, cz, F = C, 50, L2; GS.porch(k, cx, cz + 23, F); GS.main(k, cx, cz, F, P)
    dn = [('gold', None, 0, 8, False), ('green', 'white2', 0, 10, True), ('gold', None, 0, 8, False), ('green', 'white2', 24, 8, False)]
    for i in range(8):
        an = i * math.pi / 4 + math.pi / 4; big = i % 2 == 1; d = 15 if big else 17; x, z = round(cx + math.cos(an) * d), round(cz + math.sin(an) * d * .95); GS.chapel(k, x, z, 5 if big else 4, F, 24 if big else 17, *(('gold', None, 0, 10, False) if big else dn[1 + 2 * (i // 2 % 2)]))
    for z in range(cz + 7, cz + 25):
        for q in (-1, 0, 1): [g.set(cx + q, F + v, z, AIR) for v in range(1, 5)]; g.set(cx + q, F, z, 'red_nether_bricks' if (q + z) % 2 else 'smooth_quartz') if z < cz + 22 else None
    for z in (cz + 20, cz + 19):
        for q in (-2, 2): [g.set(cx + q, F + v, z, T.b) for v in range(1, 5)]
        for q in (-1, 0, 1): g.set(cx + q, F + 5, z, T.b)
    k.carpet(cx, cz - 1, cx, cz + 20, F + 1, 'red_wool')
    # ------------------------------------------------------------------------------------ what grows and stands about; the snow
    for x, z, h, r in ((26, 130, 12, 3), (W - 27, 130, 13, 3), (56, 172, 11, 3), (W - 57, 172, 12, 3), (14, 118, 12, 3), (W - 15, 118, 12, 3), (14, 70, 12, 3), (W - 15, 70, 11, 3), (14, 30, 12, 3), (W - 15, 30, 13, 3), (30, 12, 10, 2) if False else (60, 130, 10, 3), (90, 130, 10, 3)): k.tree(x, z, 0, 'spruce', h, r)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(3, fl(FY.bed, tree='spruce', h=9, soil='snow_block', flowers=('sweet_berry_bush[age=3]', 'fern', 'fern'), hedge=None, dens=.3)), (2, fl(FY.stores)), (2, fl(FY.well)), (2, fl(FY.wagon, load='spruce_log[axis=x]')), (3, fl(FY.butts)), (2, fl(FY.booth))]
    for x, z in ((C - 13, 112), (C + 13, 112), (C - 13, 88), (C + 13, 88), (C - 9, 134), (C + 9, 134)): k.lamp(x, z, L1 if z < 122 else 0)
    FY.fill(k, C, [(13, 124, W - 14, 176), (22, 78, W - 23, 116), (22, 20, W - 23, 60)], KD)
    drifts(k); GS.snowcap(k)
    k.gate = dict(z=187, half=2, y=(1, 7), under=(188, 195), x=C); k.start = (C, 1, D - 1)
    k.gunstand(24, H, 179, 1); k.gunstand(W - 25, H, 179, 1); k.gunstand(27, H, 9, 1); k.gunstand(W - 28, H, 9, 1)
    return k


def rail(k, x0, z0, x1, z1, y, n):
    g = k.g; T = Mat('trim')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1): g.set(x, y + 1, z, T.b if (x + z) % n == 0 else 'diorite_wall'); g.set(x, y + 2, z, T.sb()) if (x + z) % n == 0 else None


def tentporch(k, cx, cz, y):
    """A little tent on four fat columns, at either side of the stair's head."""
    g = k.g; T = Mat('trim')
    for a in (-2, 2):
        for b in (-2, 2): [g.set(cx + a, y + v, cz + b, T.b if v in (1, 3) else '#wall') for v in range(1, 6)]
    for a in range(-3, 4):
        for b in range(-3, 4): g.set(cx + a, y + 6, cz + b, T.b if max(abs(a), abs(b)) == 3 else '#wall')
    k.tentgables(cx, cz, 3, y + 7, 1); t = k.spire(cx, cz, 2, y + 7, 13, shape='oct', flare=1.0, lucarne=False); g.set(cx, y + 5, cz, lantern(k.P['lamp'], True)); GS.star(k, cx, t + 1, cz)


def bell(k, x, z, y):
    """The king of bells, that was never rung, on its foot of stone."""
    g = k.g; T = Mat('base'); R = (3.6, 3.4, 3.2, 3.0, 2.9, 2.6, 1.8)
    for a in range(-5, 6):
        for b in range(-5, 6):
            q = math.hypot(a, b)
            if q <= 5.2: g.set(x + a, y + 1, z + b, T.b if q <= 4.4 else T.st(OPP[outward(a, b)]))
            for v, r in enumerate(R):
                if r - 1.1 < q <= r + .3 or v == 6 and q <= r + .3: g.set(x + a, y + 2 + v, z + b, 'waxed_exposed_copper' if v not in (1, 4) else 'waxed_exposed_cut_copper')
    g.set(x, y + 9, z, 'waxed_exposed_cut_copper'); g.set(x, y + 10, z, 'gold_block')
    for v in (2, 3, 4): [g.set(x + a, y + v, z + 3, AIR) for a in (0, 1)]; g.set(x, y + 1, z + 4, T.b)
    k.chest(x, y + 2, z - 1, 'south')


def cathedral(k, cx, cz, a, b, y, h, r, P):
    """A white cathedral: strips of pilasters that end in round gables, a belt of little columns half way up, slits of windows, five drums under domes of gold; within four round pillars, a wall of gold with icons, lamps."""
    g = k.g; T = Mat('trim'); x0, x1, z0, z1 = cx - a, cx + a, cz - b, cz + b
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for v in range(0, h + 1): g.set(x, y + v, z, ('#base' if v < 2 else '#white') if d < 2 else 'red_nether_bricks' if v == 0 and (x + z) % 2 else 'smooth_quartz' if v == 0 else '#white' if v == h else AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        B = k.bays(n, 7)
        for q in range(-1, n + 2):
            x, z = at(q, 1); g.put(x, y, z, '#base'); g.put(x, y + 1, z, Mat('base').st(OPP[f])); g.put(x, y + h // 2, z, T.up(OPP[f])); g.put(x, y + h, z, T.up(OPP[f]))
            if q not in B and 0 < q < n and q % 2 == 0: [g.put(*(lambda p: (p[0], y + h // 2 - v, p[1]))(at(q, 1)), T.wl) for v in (1, 2)]; x, z = at(q, 1); g.put(x, y + h // 2 - 3, z, T.up(OPP[f]))
        for i, q in enumerate(B):
            for v in range(0, h): x, z = at(q, 1); g.set(x, y + v, z, '#white' if v > 1 else '#base')
            if i + 1 < len(B):
                m = (q + B[i + 1]) / 2; w = (B[i + 1] - q) / 2 + .4; c = int(m)
                for u in range(q, B[i + 1] + 1):                         # the round gable over the bay
                    top = math.sqrt(max(0, 1 - ((u - m) / w) ** 2)) * 4.2 + .4; x, z = at(u, 0)
                    for v in range(1, int(round(top)) + 1): g.set(x, y + h + v, z, T.b if v >= int(round(top)) else '#red' if v < 3 and abs(u - m) < 1.6 and False else '#white'); X, Z = at(u, -1); g.set(X, y + h + v, Z, '#white')
                    X, Z = at(u, 1); g.put(X, y + h + int(round(top)), Z, T.up(OPP[f]))
                for lo, hi in ((4, h // 2 - 4), (h // 2 + 3, h - 3)):
                    for u in ((c,) if hi - lo < 20 else (c,)):
                        for v in range(lo, hi + 1): x, z = at(u, 0); g.set(x, y + v, z, AIR); x, z = at(u, -1); g.set(x, y + v, z, '#glass')
                        x, z = at(u, 0); g.set(x, y + lo - 1, z, T.b); g.set(x, y + hi + 1, z, T.b)
    H = {}                                                              # a roof that falls gently away behind the gables
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1): H[(x, z)] = 1 + min(3, min(x - x0 - 2, x1 - 2 - x, z - z0 - 2, z1 - 2 - z) * .5)
    k.field(H, 'roof', y + h + 1)
    def drum(dx, dz, R, hh):
        top = y + h + hh; k.tower(cx + dx, cz + dz, R, y + h + 1, top, role='white', belts=(hh - 3,), head=0, headh=0, foot=0, footh=0, win=0, crown=False, floors=())
        for i in range(8): k.slot(cx + dx, cz + dz, R, y + h + 5, hh - 9, i * 45, metric('round'), '#glass', T, deep=False)
        for p in range(-R - 1, R + 2):
            for q in range(-R - 1, R + 2):
                d = math.hypot(p, q)
                if R - .68 < d <= R + .32 and (p + q) % 2 == 0: g.set(cx + dx + p, top + 1, cz + dz + q, T.b)
                elif R + .32 < d <= R + 1.32: g.put(cx + dx + p, top, cz + dz + q, T.up(OPP[outward(p, q)]))
        k.onion(cx + dx, cz + dz, R + .3, top + 1, R * 2 + 5, 'gold', full=.36, neck=.8, belly=1.2); GS.cross(k, cx + dx, top + R * 2 + 7, cz + dz)
    e, f_ = a - r - 2, b - r - 2
    for s in (-1, 1): [drum(s * e, t * f_, r, 12) for t in (-1, 1)]
    drum(0, 0, r + 1, 17)
    # ---- within
    for s in (-1, 1):
        for t in (-1, 1): [g.set(cx + s * (a // 2) + p, y + v, cz + t * (b // 2) + q, T.b if v in (1, h - 1) else '#white') for v in range(1, h) for p, q in ((0, 0), (1, 0), (0, 1), (1, 1))]
    for x in range(x0 + 2, x1 - 1): [g.set(x, y + v, z0 + 4, 'gold_block' if v in (1, 5, 9) or (x - cx) % 4 == 2 else ('blue_concrete', 'red_concrete', 'light_blue_concrete')[(x // 4 + v // 4) % 3]) for v in range(1, 10)] if abs(x - cx) > 1 else [g.set(x, y + v, z0 + 4, 'gold_block') for v in range(5, 11)]
    for s in (-1, 1): k.chest(cx + s * (a - 3), y + 1, z0 + 2, 'south'); k.chest(cx + s * (a - 2), y + 1, z1 - 2, 'north')
    g.set(cx, y + 1, z0 + 6, T.b); g.set(cx, y + 2, z0 + 6, 'white_candle[candles=4,lit=true,waterlogged=false]'); k.chandelier(cx, y + h - 1, cz, 5, 2); k.carpet(cx, z0 + 8, cx, z1 - 2, y + 1, 'red_wool')
    k.arch(cx, y, z1, 'south', 1, 5, 3, orders=1); inn = 'west' if cx < C else 'east'; X = x1 if cx < C else x0; k.arch(X, y, cz, 'east' if cx < C else 'west', 1, 5, 3, orders=1)


def ivan(k, x, z, y):
    """The bell tower of Ivan the Great: three eight-sided storeys, each less than the one under it, open for the bells, the highest dome of all in gold."""
    g = k.g; T = Mat('trim'); a = y
    for r, h, last in ((8, 30, False), (6, 20, False), (4, 14, True)):
        k.tower(x, z, r, a, a + h, shape='oct', role='white', belts=(h - 9, h // 2), headh=0, head=0, foot=1.6 if a == y else 0, footh=6, win=0, n=8, a0=0, floors=(), spiral=a == y, crown=False, ribs=8, wh=3)
        for i in range(8):
            for v in range(5, h - 14, 7): k.slot(x, z, r, a + v, 3, i * 45, metric('oct'), '#glass', T)
        for dx in range(-r - 1, r + 2):                                 # the bells' storey: arches to all sides
            for dz in range(-r - 1, r + 2):
                d = metric('oct')(dx, dz)
                if r - 1.75 < d <= r + .32 and (abs(dx) < 2 or abs(dz) < 2): [g.set(x + dx, a + h - v, z + dz, AIR) for v in range(2, 7)]
                if r - .68 < d <= r + .32: g.set(x + dx, a + h + 1, z + dz, T.b if (dx + dz) % 2 else T.sb())
                elif r + .32 < d <= r + 1.32: g.put(x + dx, a + h, z + dz, T.up(OPP[outward(dx, dz)]))
        for q in (-2, 2): g.set(x + q, a + h - 1, z, 'bell[attachment=ceiling,facing=north,powered=false]') if r > 4 and not g.empty(x + q, a + h, z) else None
        a += h + 1
    k.tower(x, z, 3, a, a + 6, role='white', belts=(), head=0, headh=0, foot=0, win=0, crown=False, floors=()); [g.set(x + dx, a + v, z + dz, 'gold_block') for v in (1, 4) for dx in range(-3, 4) for dz in range(-3, 4) if 2.3 < math.hypot(dx, dz) <= 3.32]
    k.onion(x, z, 4.2, a + 7, 13, 'gold', full=.38, neck=.76, belly=1.2); GS.cross(k, x, a + 21, z); k.arch(x, y, z + 9, 'south', 0, 4, 5)


def terem(k, x0, z0, y, P):
    """The palace of the Terem, four floors each less than the other, brick with white frames, a golden roof on top; before it the hall of facets, white stone cut to points; a red porch and its stair."""
    g = k.g; T = Mat('trim'); x1, z1 = x0 + 20, z0 + 34
    t = k.hall(x0, z0, x1, z1, y, (7, 7), bay=6, wide=1, plinth=2); b = k.hall(x0 + 3, z0 + 3, x1 - 3, z1 - 8, t, (6, 6), bay=5, wide=1, plinth=0); k.roof(x0 + 3, z0 + 3, x1 - 3, z1 - 8, b + 1, 'z', 1.9, 1, dormers=1); rail(k, x0, z0, x1, z1, t, 4)
    c = k.hall(x0 + 5, z1 - 2, x1 - 1, z1 + 14, y, (9, 5), bay=6, wide=1, role='white', plinth=2)
    for f, n, at in k.sides(x0 + 5, z1 - 2, x1 - 1, z1 + 14, 'se'):      # the facets
        for q in range(0, n + 1):
            for v in range(3, 13):
                x, z = at(q, 0); X, Z = at(q, 1)
                if g.get(x, y + v, z) == '#white' and (q + v) % 2 == 0 and g.empty(X, y + v, Z): g.set(X, y + v, Z, 'quartz_slab[type=%s,waterlogged=false]' % ('top' if v % 4 < 2 else 'bottom')) if False else None
    k.roof(x0 + 5, z1 - 2, x1 - 1, z1 + 14, c + 1, 'z', 1.7, 1, hip=1.7, crest=True); k.arch(x1 - 1, y, z1 + 6, 'east', 1, 5, 3, orders=1); k.arch(x1, y, z0 + 14, 'east', 1, 4, 3, orders=1); k.arch(x0 + 12, y, z1 - 2, 'south', 0, 3, 3) if False else None
    for z in (z1 - 3, z1 - 2, z1 - 1, z1, z1 - 4): [g.set(x0 + 12 + q, y + v, z, AIR) for q in (0, 1) for v in (1, 2, 3)]
    import palace_west as PW
    PW.stairs(k, x0 + 3, z0 + 3, y, (7, 7), 'south')
    for x in range(x0 + 5, x0 + 9): [g.set(x, t + v, z, AIR) for z in (z0 + 3, z0 + 4) for v in (1, 2, 3)] if False else None
    k.table(x0 + 8, z0 + 12, x0 + 13, z0 + 13, y + 1); k.table(x0 + 9, z1 + 4, x0 + 10, z1 + 10, y + 1); k.chandelier(x0 + 11, y + 8, z1 + 6, 2, 2)
    for z in (z0 + 14, z0 + 20, z0 + 26): k.bed(x0 + 5, y + 8, z, 'east'); k.chest(x0 + 2, y + 8, z + 2, 'east')
    k.chest(x1 - 3, y + 1, z0 + 3, 'south'); k.chest(x0 + 7, y + 1, z1 + 12, 'north'); k.shelves(x1 - 6, z0 + 2, x1 - 3, z0 + 2, y + 8, 3)
    for z in (z0 + 8, z0 + 18, z0 + 28): g.set(x0 + 11, y + 6, z, lantern(P['lamp'], True)); g.set(x0 + 11, y + 13, z, lantern(P['lamp'], True))


def drifts(k):
    g = k.g; L = lattice(91); K = [(x, z, y) for x in range(8, W - 8) for z in range(8, 184) for y in (0, L1, L2) if (g.get(x, y, z) or '').startswith('#pave') and g.empty(x, y + 1, z)]
    for (x, z, y), a in zip(K, cloud(L, [q[0] for q in K], [0] * len(K), [q[1] for q in K], 6)):
        if a > .6 and abs(x - C) > 5: g.set(x, y + 1, z, 'snow[layers=%d]' % min(5, 1 + int((a - .6) * 16)))


CASTLES = {'folk_snow': kremlin}
