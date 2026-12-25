"""grand_kara.py (r114): the palace of the bamboo country after the Forbidden City: the U of the noon gate with its five towers, a court with a bow-shaped stream and marble bridges, and on three terraces of white marble the hall of the throne
under two roofs of yellow tiles; halls to either side, pavilions at the corners."""
from grandeast import *  # noqa: F401,F403
import grandart  # noqa: F401

C = 50


def kara(P):
    k = Castle('keep', P, 31,
               wall=('red_concrete red_concrete red_terracotta red_concrete', dict(base=.25, cloud=.5, foot=3, eave=.2)),
               red=('red_concrete red_concrete red_concrete red_concrete red_nether_bricks', dict(base=.1, cloud=.3, foot=5, eave=.55)),
               base=('stone_bricks stone_bricks polished_andesite stone cobblestone mossy_stone_bricks', dict(base=.25, cloud=.8, foot=8, scale=4)),
               trim=('quartz_block smooth_quartz polished_diorite', dict(base=.25, cloud=.6, foot=3, eave=.35)),
               roof=('bamboo_mosaic bamboo_mosaic bamboo_planks waxed_cut_copper', dict(base=.22, cloud=.62, foot=0, scale=6, eave=.05)),
               ridge=('bamboo_planks bamboo_mosaic', dict(base=.4, cloud=.4, foot=0)), beam=('warped_planks dark_prismarine prismarine_bricks', dict(base=.3, cloud=.9, foot=0, scale=1.6)),
               wood=('mangrove_planks crimson_planks', dict(base=.3, cloud=.4, foot=0)), floor=('polished_granite', dict(foot=0)), glass=('yellow_stained_glass_pane', dict()),
               pave=('light_gray_concrete_powder smooth_stone polished_andesite andesite', dict(base=.35, cloud=.8, foot=0, scale=5)))
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof')
    k.pave(8, 8, 92, 97, 0, '#pave')
    for z in range(9, 98):                                              # the emperor's way
        for q in (-2, -1, 0, 1, 2): g.set(C + q, 0, z, 'smooth_quartz' if abs(q) < 2 else 'polished_andesite')
    # ------------------------------------------------------------------------------------ the wall and its corner towers
    H = 11
    for a, b, c, d in ((8, 78, 28, 86), (72, 78, 92, 86), (8, 8, 14, 86), (86, 8, 92, 86), (8, 8, 92, 13)): block(k, a, b, c, d, 0, H)
    for x, z in ((12, 82), (88, 82), (12, 12), (88, 12)): corner(k, x, z, H)
    # the gate: a U of red wall, the middle back, two arms coming out to the front
    block(k, 28, 76, 72, 88, 0, H + 1); block(k, 28, 88, 38, 97, 0, H + 1); block(k, 62, 88, 72, 97, 0, H + 1)
    for x, w, h in ((C, 2, 8), (C - 8, 1, 6), (C + 8, 1, 6)):
        for z in range(75, 90):
            for q in range(-w, w + 1):
                top = h - (1 if abs(q) == w else 0)
                for y in range(1, h + 1): g.set(x + q, y, z, AIR if y < top + 1 else None)
        for z in (88, 76):
            for q in range(-w - 1, w + 2):
                for y in range(1, h + 3):
                    if g.get(x + q, y, z) != AIR and (abs(q) == w + 1 or y > h) and y < h + 2: g.set(x + q, y, z, T.b)
    big(k, C - 13, 78, C + 13, 86, H + 1, 8, 2, double=True)
    for x in (33, 67):
        pav(k, x, 93, H + 1, 4, 6); gallery(k, x - 3 if x < C else x - 3, 82 - 3, x + 3, 88, H + 1)
    # ------------------------------------------------------------------------------------ the first court: a stream in a bow, five bridges
    for x in range(16, 85):
        zc = 68 + 4.5 * math.cos((x - C) / 34 * math.pi / 2 * 1.15)
        for z in range(60, 77):
            d = abs(z - zc)
            if d <= 2.2: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, AIR)
            elif d <= 3.2: g.set(x, 0, z, T.b); g.set(x, 1, z, 'diorite_wall' if (x % 4) else T.b)
    for x, w in ((C, 2), (C - 9, 1), (C + 9, 1), (C - 18, 1), (C + 18, 1)):
        zc = round(68 + 4.5 * math.cos((x - C) / 34 * math.pi / 2 * 1.15))
        for q in range(-w - 1, w + 2):
            for u in range(-5, 6):
                h = 0 if abs(u) == 5 else 1 if abs(u) >= 3 else 2; s = 'smooth_quartz'
                if abs(q) == w + 1: g.set(x + q, h + 0, zc + u, T.b); g.set(x + q, h + 1, zc + u, T.b if u % 2 == 0 else 'diorite_wall')
                else:
                    for y in range(0, h): g.set(x + q, y, zc + u, T.b) if abs(u) > 2 else None
                    g.set(x + q, h, zc + u, T.b if abs(u) < 2 else T.st('north' if u > 0 else 'south')); g.set(x + q, 0, zc + u, 'smooth_quartz') if abs(u) == 5 else None
                    [g.set(x + q, y, zc + u, AIR) for y in range(h + 1, h + 4)]
    for s in (-1, 1):                                                   # lions, lamps, trees, two pillars with clouds
        lion(k, C + s * 6, 61, 0); hua(k, C + s * 10, 96, 0) if False else hua(k, C + s * 15, 63, 0)
        for x, z in ((C + s * 28, 64), (C + s * 28, 74), (C + s * 22, 58)): k.tree(x, z, 0, 'pine', 7, 4)
        for z in (72, 60, 54): k.lamp(C + s * 4, z, 0)
    # ------------------------------------------------------------------------------------ three terraces of marble, the hall on them
    ys = (3, 6, 9)
    for i, (m, y) in enumerate(zip((34, 30, 26), ys)): terrace(k, C - m, 20 - (2 - i) * 2 - 2, C + m, 50 - i * 4, y - 3, y)
    for i, y in enumerate(ys):                                          # up in the middle and at the sides, the dragon's slab between
        z = 53 - i * 4
        for s, w in ((0, 4), (-20, 1), (20, 1)):
            for q in range(-w - 1, w + 2):
                for j in range(3):
                    a, b = C + s + q, z - j
                    if abs(q) == w + 1: [g.set(a, h, b, T.b) for h in range(y - 3, y - 2 + j + 1)]; g.set(a, y - 1 + j, b, 'diorite_wall')
                    else:
                        [g.set(a, h, b, T.b) for h in range(y - 3 + (1 if i == 0 else 1), y - 2 + j)]; g.set(a, y - 2 + j, b, ('chiseled_quartz_block' if j % 2 else 'quartz_block') if s == 0 and abs(q) < 1 and False else T.st('north'))
                        [g.set(a, h, b, AIR) for h in range(y - 1 + j, y + 4)]
            for q in range(-w, w + 1): g.set(C + s + q, y + 1, z - 3, AIR); g.set(C + s + q, y + 1, z - 2, AIR) if False else None
    big(k, C - 21, 20, C + 21, 36, 9, 10, 4, double=True, hall=True)
    # censers and cranes before it
    for s in (-1, 1):
        for q in (8, 14, 19): g.set(C + s * q, 10, 39, 'waxed_cut_copper'); g.set(C + s * q, 11, 39, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if q == 14 else 'waxed_cut_copper_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % ('west' if s > 0 else 'east'))
    # ------------------------------------------------------------------------------------ halls to either side, galleries along the wall
    for s in (-1, 1):
        x = C + s * 37 if False else (18 if s < 0 else 82)
        side(k, x, 56, s); side(k, x, 34, s) if False else None
    for s in (-1, 1):
        x = 19 if s < 0 else 81
        pav(k, x, 40, 0, 3, 5, foot=2); k.tree(x, 30, 0, 'cherry', 6, 4); k.tree(x, 48, 0, 'cherry', 6, 3)
    k.lawn(16, 15, 84, 15 + 0, 0, hedge=False) if False else None
    k.gate = dict(z=88, half=2, y=(1, 7), under=(89, 96), x=C); k.start = (C, 1, 97)
    k.gunstand(20, H, 82); k.gunstand(80, H, 82); k.gunstand(33, H + 1, 96) if False else None
    inside(k, P)
    for dz in (-1, 0, 1): [k.g.set(C + q, 0, 62 + dz, '#pave') for q in range(-8, 9)]
    k.screen(C - 5, C + 5, 62, 0, 6, 'wall', 'trim', 'roof')               # 影壁
    # ------------------------------------------------------------------------------------ the dragon that lies over the gate (r114: what castle this is, seen at one glance)
    k.roles.update(jade=(['oxidized_cut_copper', 'prismarine_bricks', 'dark_prismarine'], dict(foot=0, base=.42, cloud=.9, scale=4, eave=0)), jade2=(['dark_prismarine', 'warped_planks'], dict(foot=0, base=.5, cloud=.6, eave=0)), belly=(['smooth_sandstone', 'bamboo_planks'], dict(foot=0, base=.35, cloud=.6, eave=0)),
                   fin=(['red_concrete', 'red_concrete', 'crimson_planks'], dict(foot=0, base=.3, cloud=.6, eave=0)), gold=(['gold_block', 'raw_gold_block'], dict(foot=0, base=.1, cloud=.4, eave=0)), cloud=(['snow_block', 'smooth_quartz', 'calcite'], dict(foot=0, base=.25, cloud=.6, eave=.3)))
    k.serpent([(9, 26, 58), (12, 33, 70), (20, 41, 80), (31, 45, 88), (42, 44, 80), (49, 39, 70), (59, 37, 67), (69, 41, 73), (74, 49, 82), (68, 56, 91), (59, 55, 96), (54, 50, 95)], lambda t: .7 + 2.4 * math.sin(math.pi * min(.5, t * .8)) ** 1.1 if t < .62 else 3.1 - .5 * (t - .62) / .38)
    k.head((51, 47, 96), (-.35, -.38, .86), s=1.25); k.leg((31, 43, 86), (27, 39, 92), (28, 33, 91)); k.leg((71, 45, 78), (77, 41, 83), (74, 34, 86)); k.leg((60, 38, 68), (61, 37, 75), (57, 37, 79))
    for x, y, z, w in ((22, 34, 93, 7), (82, 43, 86, 7), (42, 53, 84, 6), (66, 34, 97, 6)): k.cloudlet(x, y, z, w)
    return k


def block(k, x0, z0, x1, z1, y0, y1):
    """The city wall: red on a grey foot, a walk on top between white parapets."""
    g = k.g; W, BS, T = Mat('red'), Mat('base'), Mat('trim')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for y in range(y0, y1 + 1): g.set(x, y, z, (T.b if d == 0 else '#pave') if y == y1 else BS.b if y < y0 + 3 else W.b)
            if d == 0: k.g.put(x, y1 + 1, z, 'stone_bricks' if (x + z) % 2 else 'stone_brick_slab[type=bottom,waterlogged=false]')
            elif not g.empty(x, y1 + 1, z) and 'stone_brick' in g.get(x, y1 + 1, z): g.set(x, y1 + 1, z, AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y0, z, BS.b); g.put(x, y0 + 1, z, BS.st(OPP[f])); g.put(x, y1, z, T.up(OPP[f]))


def cols(k, x0, z0, x1, z1, y, h, bay):
    pts = []
    for f, n, at in k.sides(x0, z0, x1, z1):
        b = k.bays(n, bay); b[0], b[-1] = 0, n
        pts += [at(q, 0) for q in b]
    for x, z in set(pts):
        for q in range(h): k.g.set(x, y + 1 + q, z, 'red_concrete' if q else 'smooth_quartz')
    return pts


def bracket(k, x0, z0, x1, z1, y):
    """The painted beam and the brackets that spread under the eaves (斗栱)."""
    g = k.g; B_ = Mat('beam')
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(0, n + 1):
            x, z = at(q, 0); g.set(x, y, z, 'gold_block' if q % 6 == 3 else B_.b); g.set(x, y + 1, z, B_.b)
            x, z = at(q, 1); g.put(x, y + 1, z, B_.up(OPP[f])) if q % 2 == 0 else g.put(x, y + 1, z, 'red_nether_brick_slab[type=top,waterlogged=false]')


def big(k, x0, z0, x1, z1, y, h, deep=3, double=True, hall=False):
    """A great hall: a row of red columns before latticed doors, the painted beams, two roofs one over the other."""
    g = k.g; R, T = Mat('roof'), Mat('trim'); a = 3
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2): g.set(x, y, z, T.b if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1) else '#floor'); [g.set(x, y + q, z, AIR) for q in range(1, h + 3)]
    cols(k, x0, z0, x1, z1, y, h, 5)
    X0, X1, Z0, Z1 = x0 + 2, x1 - 2, z0 + 2, z1 - 2
    for f, n, at in k.sides(X0, Z0, X1, Z1):
        b = k.bays(n, 5)
        for q in range(n + 1):
            x, z = at(q, 0); post = q in b or q in (0, n)
            for v in range(1, h + 2): g.set(x, y + v, z, 'red_concrete' if post else Mat('beam').b if v >= h else Mat('red').b if v == 1 or f != 'south' and q not in () and (f == 'north' or v < 3) else 'mangrove_fence' if v < h - 1 else 'gold_block' if q % 5 == 0 else 'mangrove_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f)
    m = (X0 + X1) // 2
    for q in range(-2, 3): [g.set(m + q, y + v, Z1, AIR) for v in range(1, h - 2)]; [g.set(m + q, y + v, Z0, AIR) for v in range(1, 5)] if not hall and abs(q) < 2 else None
    bracket(k, x0, z0, x1, z1, y + h + 1); yy = y + h + 3
    if double:
        k.sweep(x0, z0, x1, z1, yy - 1, a + 1, rise=.5, bend=.035, curl=1.6, top=a + 1 + 3, reach=9, ridge='ridge'); u0, u1, w0, w1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3; yb = yy + 4
        for f, n, at in k.sides(u0, w0, u1, w1):
            for q in range(n + 1): x, z = at(q, 0); [g.set(x, v, z, 'red_concrete' if q % 5 == 0 else Mat('red').b if v < yb + 1 else 'mangrove_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f) for v in range(yy - 1, yb + 2)]
        bracket(k, u0, w0, u1, w1, yb + 2)
        top = k.sweep(u0, w0, u1, w1, yb + 3, a + 1, rise=.62, bend=.04, curl=1.8, gable=None if hall else 'x', reach=9, ridge='ridge', fill='#red')
        beasts(k, u0 - a - 1, w0 - a - 1, u1 + a + 1, w1 + a + 1, yb + 3, top)
    else: top = k.sweep(x0, z0, x1, z1, yy - 1, a, rise=.6, bend=.04, curl=1.4, gable='x', reach=7, ridge='ridge', fill='#red')
    return top


def beasts(k, X0, Z0, X1, Z1, y, top):
    """What sits on the ridge: at its ends the dragons that swallow it."""
    g = k.g; m = (Z0 + Z1) // 2; r = (Z1 - Z0) // 2
    for x in (X0 + r, X1 - r):
        yy = max((q for q in range(top - 4, top + 5) if not g.empty(x, q, m)), default=top)
        g.set(x, yy + 1, m, 'gold_block'); g.set(x, yy + 2, m, 'gold_block'); g.set(x, yy + 3, m, 'waxed_cut_copper_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % ('west' if x > (X0 + X1) / 2 else 'east'))
    for x in range(X0 + r + 1, X1 - r):
        yy = max((q for q in range(top - 4, top + 5) if not g.empty(x, q, m)), default=top); g.set(x, yy + 1, m, Mat('ridge').b)


def terrace(k, x0, z0, x1, z1, y0, y1):
    """A terrace of white marble, moulded, a balustrade round it with a post at every third, water spouts under them."""
    g = k.g; T = Mat('trim')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for y in range(y0, y1 + 1): g.set(x, y, z, '#pave' if y == y1 and d else T.b)
            k.floors[(x, z)] = y1
            if d == 0:
                g.set(x, y1 + 1, z, T.b if (x + z) % 3 == 0 else 'diorite_wall'); g.set(x, y1 + 2, z, T.sb()) if (x + z) % 3 == 0 else None
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y1, z, T.up(OPP[f])); g.put(x, y0 + 1, z, T.st(OPP[f])) if y0 == 0 else None; g.put(x, y0, z, T.b) if y0 == 0 else None


def pav(k, x, z, y, r, h, foot=0):
    """A square pavilion under two roofs, the upper drawn to a gilded point."""
    g = k.g
    if foot:
        terrace(k, x - r - 2, z - r - 2, x + r + 2, z + r + 2, y, y + foot); y += foot
        for s in (-1, 1):
            for q in (-1, 0, 1): g.set(x + q, y + 1, z + s * (r + 2), AIR); g.set(x + q, y - 1 + 0, z + s * (r + 4), Mat('trim').st('north' if s > 0 else 'south')) if foot > 1 else None; g.set(x + q, y, z + s * (r + 3), Mat('trim').st('north' if s > 0 else 'south')); g.set(x + q, y - 1, z + s * (r + 3), Mat('trim').b); g.set(x + q, 0, z + s * (r + 3), Mat('trim').b); g.set(x + q, 0, z + s * (r + 4), Mat('trim').b)
    for a in range(-r, r + 1):
        for b in range(-r, r + 1): g.set(x + a, y, z + b, '#floor'); [g.set(x + a, y + q, z + b, AIR) for q in range(1, h + 2)]
    cols(k, x - r, z - r, x + r, z + r, y, h, 4); bracket(k, x - r, z - r, x + r, z + r, y + h)
    k.sweep(x - r, z - r, x + r, z + r, y + h + 1, 2, rise=.5, curl=1.3, top=4, reach=5, ridge='ridge'); yy = y + h + 4
    for a in range(-r + 2, r - 1):
        for b in range(-r + 2, r - 1):
            if max(abs(a), abs(b)) == r - 2: [g.set(x + a, yy + q, z + b, 'red_concrete' if abs(a) == abs(b) else 'mangrove_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % outward(a, b)) for q in range(-1, 2)]
    t = k.sweep(x - r + 2, z - r + 2, x + r - 2, z + r - 2, yy + 2, 3, rise=.75, bend=.07, curl=1.3, reach=5, ridge='ridge')
    for q in range(-1, 4): g.set(x, t + q, z, 'gold_block' if q < 3 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    return t


def corner(k, x, z, y):
    """The corner towers: a cross of gables under a crossing roof."""
    r = 4; g = k.g
    for a in range(-r, r + 1):
        for b in range(-r, r + 1): g.set(x + a, y, z + b, '#floor'); [g.set(x + a, y + q, z + b, AIR) for q in range(1, 9)]
    cols(k, x - r, z - r, x + r, z + r, y, 5, 4); bracket(k, x - r, z - r, x + r, z + r, y + 6)
    for a in range(-r + 1, r):
        for b in range(-r + 1, r):
            if max(abs(a), abs(b)) == r - 1 and abs(a) != 0 and abs(b) != 0: [g.set(x + a, y + q, z + b, Mat('red').b if q < 3 else 'mangrove_fence') for q in range(1, 6)]
    k.sweep(x - r, z - r, x + r, z + r, y + 7, 3, rise=.5, curl=1.4, top=5, reach=5, ridge='ridge')
    for f, (dx, dz) in DIRS.items(): k.hafu(x + dx * (r + 1), y + 8, z + dz * (r + 1), f, 3, 4, trim='ridge')
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2: [g.set(x + a, y + 10 + q, z + b, 'red_concrete') for q in range(0, 3)]
    t = k.sweep(x - 2, z - 2, x + 2, z + 2, y + 13, 3, rise=.8, bend=.08, curl=1.3, reach=5, ridge='ridge')
    for q in range(-1, 4): g.set(x, t + q, z, 'gold_block' if q < 3 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def gallery(k, x0, z0, x1, z1, y): pass


def side(k, x, z, s):
    x0, x1, z0, z1 = x - 3, x + 3, z - 9, z + 9; g = k.g; T = Mat('trim'); y = 2
    terrace(k, x0 - 1, z0 - 1, x1 + 1, z1 + 1, 0, y)
    for q in (-1, 0, 1): g.set(x - s * 4, y + 1, z + q, AIR); g.set(x - s * 5, 1, z + q, T.b); g.set(x - s * 5, 2, z + q, T.st('east' if s > 0 else 'west')); g.set(x - s * 6, 1, z + q, T.st('east' if s > 0 else 'west')); g.set(x - s * 6, 0, z + q, T.b); g.set(x - s * 5, 0, z + q, T.b)
    for a in range(x0, x1 + 1):
        for b in range(z0, z1 + 1): g.set(a, y, b, '#floor'); [g.set(a, y + q, b, AIR) for q in range(1, 9)]
    cols(k, x0, z0, x1, z1, y, 5, 4)
    for f, n, at in k.sides(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
        for q in range(n + 1): a, b = at(q, 0); [g.set(a, y + v, b, 'red_concrete' if q % 4 == 0 else Mat('red').b if v == 1 or f in ('north', 'south') or (f == 'west') == (s < 0) else 'mangrove_fence') for v in range(1, 7)]
    for q in (-1, 0, 1): [g.set(x - s * 2, y + v, z + q, AIR) for v in (1, 2, 3)]
    bracket(k, x0, z0, x1, z1, y + 6); k.sweep(x0, z0, x1, z1, y + 7, 3, rise=.62, curl=1.2, gable='z', reach=6, ridge='ridge', fill='#red'); k.chest(x, y + 1, z0 + 2, 'south'); k.chest(x, y + 1, z1 - 2, 'north'); k.table(x + s, z - 5, x + s, z - 2, y + 1); g.set(x, y + 5, z, lantern(k.P['lamp'], True)); g.set(x, y + 6, z, 'red_concrete')


def lion(k, x, z, y):
    g = k.g; T = Mat('trim'); [g.set(x + a, y + 1, z + b, T.b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; g.set(x, y + 2, z, 'waxed_cut_copper'); g.set(x, y + 3, z, 'waxed_cut_copper'); g.set(x, y + 2, z - 1, 'waxed_cut_copper_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'); g.set(x, y + 4, z, 'gold_block'); g.set(x, y + 2, z + 1, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]')


def hua(k, x, z, y):
    g = k.g; T = Mat('trim'); [g.set(x + a, y + 1, z + b, T.b if a == 0 and b == 0 else T.st(OPP[outward(a, b)])) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for q in range(2, 11): g.set(x, y + q, z, 'quartz_pillar[axis=y]')
    for a in (-2, -1, 1, 2): g.set(x + a, y + 9, z, T.sb('top'))
    g.set(x, y + 11, z, T.b); g.set(x, y + 12, z, 'gold_block')


def inside(k, P):
    """The hall of the throne: gilded columns in rows, the dais in the middle under a canopy, lamps, the treasure behind the screen."""
    g = k.g; y = 9; T = Mat('trim')
    for x in range(C - 18, C + 19):
        for z in range(23, 34): g.set(x, y, z, 'gold_block' if (x - C) % 6 == 0 and (z - 22) % 6 == 0 else 'polished_granite' if (x + z) % 2 else 'polished_blackstone')
    for x in range(C - 15, C + 16, 5):
        for z in (25, 32):
            if abs(x - C) > 2 or z == 25: [g.set(x, y + q, z, 'red_concrete' if q > 1 and q < 9 else 'gold_block') for q in range(1, 12)]
    k.throne(C, y, 26, 'south', 3, 4, cloth='yellow_wool', back=6); k.carpet(C - 1, 32, C + 1, 36, y + 1, 'yellow_wool')
    for x in (C - 10, C + 10, C - 4, C + 4): k.chandelier(x, y + 11, 29, 2)
    for s in (-1, 1): k.chest(C + s * 16, y + 1, 23, 'south'); k.chest(C + s * 2, y + 1, 23, 'south'); g.set(C + s * 17, y + 1, 30, 'waxed_cut_copper'); g.set(C + s * 17, y + 2, 30, lantern(P['lamp']))
    for x in range(C - 21, C + 22):                                     # ceilings close the halls
        for z in range(20, 37): g.put(x, y + 13, z, '#floor') if g.empty(x, y + 13, z) else None


CASTLES = {'folk_kara': kara}
