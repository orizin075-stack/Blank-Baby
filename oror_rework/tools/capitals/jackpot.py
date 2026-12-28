"""The City that Never Sleeps built up (metro.City; docs/three_capitals_v2_4_761.md, A3): two thousand six hundred across, a plain of streets at right angles cut by twelve boulevards that run out from the tower and by four
that run round it, as in the cities of the great age of boulevards; at the rim the ring line on its viaduct. In the west the sea.

jackpot.py look [name,...]; jackpot.py pack <file>."""
import math
import os
import sys

import numpy as np

import jackpot_houses as JH
import jackpot_sites as JS
import jackpot_tower as JT
import land
from kit3 import *  # noqa: F401,F403
from metro import City, look, table
from raster import rect
from town3 import Town, paving, ring
from vol3 import stand

HALF, G, QUAY = 1500, 96, -1096
QUARTERS = {'casino': (-350, 145, 178, 142), 'finance': (440, -20, 158, 162), 'platinum': (-470, -380, 182, 142), 'stadium': (810, 180, 188, 148), 'water': (920, -290, 212, 162), 'race': (-850, -200, 188, 162), 'homes': (-140, -820, 202, 187), 'market': (40, 620, 172, 137), 'station': (0, 1160, 160, 74)}
UNDER = [(-3, -1, 'smooth_stone')]
RINGS = [(168, 7), (440, 9), (720, 9), (1030, 9)]


def road(d, half, u):
    """Asphalt, a line down the middle, a kerb, a pavement, lamps along it."""
    walk = 3 if half < 7 else 4
    if d > half - walk:
        if d == half - walk + 1: return [*UNDER, (0, 0, 'smooth_stone'), *([(1, 1, 'polished_blackstone'), (2, 4, 'polished_blackstone_wall'), (5, 5, 'sea_lantern' if u % 32 else 'ochre_froglight[axis=y]'), (6, 6, 'polished_blackstone_slab[type=bottom,waterlogged=false]')] if u % 16 == 0 else [])]
        return [*UNDER, (0, 0, 'polished_andesite' if (u + d) % 4 else 'andesite')]
    return [*UNDER, (0, 0, 'white_concrete' if d == 0 and u % 8 < 4 else 'yellow_concrete' if half > 8 and d == half - walk and u % 2 else 'gray_concrete' if (u * 7 + d * 3) % 11 else 'gray_concrete_powder')]


def boulevard(d, u, half=12):
    """With a green strip down its middle, a round tree every sixteen."""
    if d > 3: return road(d - 3, half - 3, u) if d > 4 else [*UNDER, (0, 0, 'smooth_quartz')]
    q = math.hypot(d, min(u % 16, 16 - u % 16)); o = [*UNDER, (0, 0, 'smooth_quartz' if d == 3 else 'grass_block[snowy=false]')]; L = 'cherry_leaves[distance=7,persistent=true,waterlogged=false]'
    if q < .5: return o + [(1, 5, 'cherry_log[axis=y]'), (6, 8, L)]
    if q <= 3.3: a = 5 if q > 2 else 4; o += [(a + (q > 2.9), 7 if q > 2.4 else 8, L)]
    elif u % 16 == 8 and d == 0: o += [(1, 1, 'pink_petals[facing=north,flower_amount=4]')]
    return o


def build(quarters=True):
    c = City('jackpot', HALF, -112, 896, 'stone'); c.wild(land.jackpot, land.JACKPOT); edge = [(max(QUAY, x), z) for x, z in ring(1296, 120)]; seen = []
    for p in edge:
        if not seen or p != seen[-1]: seen.append(p)
    m = c.poly(seen, G, 6, [*UNDER, (0, 0, 'polished_andesite')], [*UNDER, (0, 0, 'andesite')]); c.level = m.astype(np.int32); c.free = c.kind == 1
    x, z, w, d = QUARTERS['water'][0], QUARTERS['water'][1], 200, 150; lake = [(round(x + w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a))), round(z + d * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)))) for a in (math.pi * 2 * i / 48 for i in range(48))]
    c.poly(lake, G, 0, [(-9, -9, 'smooth_stone'), (-8, -8, 'prismarine'), (-7, -1, 'water'), (0, 0, 'air')], None, kind=2); bank(c, lake, 5)
    isle = [(round(x + 118 * math.cos(a)), round(z + 58 * math.sin(a))) for a in (math.pi * 2 * i / 48 for i in range(48))]; c.poly(isle, G, 0, [(-9, -1, 'smooth_stone'), (0, 0, 'grass_block[snowy=false]')], None, kind=6); bank(c, isle, 4, kind=6); c.lake = (lake, isle)
    for r, h in RINGS: zz, xx = c.stroke(ring(r, 120), [[road(d, h, u) for u in range(32)] for d in range(h + 1)], 0, closed=True, kind=4, on=[1]); c.free[zz, xx] = False
    for i in range(12):
        a = i * math.pi / 6; out = 1088 if i == 3 else 1290 if i not in (0, 1, 11, 6, 5, 7) else {0: 610, 1: 1290, 11: 700, 6: 650, 5: 1240, 7: 650}[i]; L = [(round(q * math.cos(a)), round(q * math.sin(a))) for q in (168, out)]; zz, xx = c.stroke(L, [[boulevard(d, u) for u in range(32)] for d in range(13)], 0, kind=4, on=[1, 4]); c.free[zz, xx] = False
    square(c); T = Town(c, 3); parts(c, T)
    if quarters: town(c, T)
    import gates3
    c.draw('door', gates3.jackpot()); N = dict(casino='煌楽大通り・一般カジノ街', finance='富嶺金融区', platinum='白金街区', stadium='栄冠競技場', water='水上競走区', race='宝冠競走苑', homes='彩灯住宅区', market='万商大市場', station='南正門・大環状駅'); S, _ = JT.storeys(); u = c.under
    c.marks.update(arrive=[0, G + 1, 1236], leave=[0, G + 1, 1256], king=[0, G + S[-1][0] + 1, 0, 73, 73, 40], mage=[u[0], G - 157, u[1], 82, 82, 60], floors=[v for s in S for v in (G + s[0], s[1], s[2])], tower=[0, G, 0], pit=[u[0], G, u[1]],
                   quarters=[[N[q], x - w, z - d, x + w, z + d] for q, (x, z, w, d) in QUARTERS.items()] + [['天運大楼・王冠広場', -160, -160, 160, 160], ['地下影賭街入口', u[0] - 16, u[1] - 16, u[0] + 16, u[1] + 16]])
    c.town = T; return c


def bank(c, line, w, kind=1):
    """A promenade along water: a balustrade, lamps."""
    tab = [[[*UNDER, (0, 0, 'smooth_quartz'), (1, 1, 'stone_brick_wall' if u % 8 else 'polished_blackstone'), *([(2, 3, 'polished_blackstone_wall'), (4, 4, 'sea_lantern')] if u % 8 == 0 else [])] for u in range(16)]] + [[[*UNDER, (0, 0, 'polished_andesite' if (u + d) % 3 else 'smooth_quartz')] for u in range(16)] for d in range(w - 1)]
    zz, xx = c.stroke(line, tab, 0 if kind == 1 else -w + 1, closed=True, signed=True, kind=5, on=[kind]) if kind == 1 else c.stroke(line, tab[::-1], -w + 1, closed=True, signed=True, kind=5, on=[kind]); c.free[zz, xx] = False


def square(c):
    """The Crown's square about the tower: rays of white and black, a ring of basins."""
    rows = [[None if d < 0 else [*UNDER, (0, 0, 'smooth_quartz' if (u // 8) % 2 == 0 else 'polished_blackstone' if d % 9 == 0 else 'polished_andesite')] for u in range(16)] for d in range(0, 24)]; zz, xx = c.stroke(ring(137, 96), rows[::-1] + rows[1:], -23, closed=True, signed=True, kind=5, on=[1]); c.free[zz, xx] = False
    pool = [[[(-3, -3, 'sea_lantern' if (u + d) % 5 == 0 else 'light_blue_concrete'), (-2, 0, 'water')] if 8 <= u < 40 and abs(d) < 5 else [*UNDER, (0, 0, 'smooth_quartz'), (1, 1, 'smooth_quartz_slab[type=bottom,waterlogged=false]')] if 7 <= u <= 40 and abs(d) <= 5 else None for u in range(72)] for d in range(-5, 6)]; c.stroke(ring(138, 144), pool, -5, closed=True, signed=True, kind=5, on=[5], start=36)


def parts(c, T):
    JT.build(c, 0, G, 0); T.lots.take(-114, -114, 229, 229); q = QUARTERS; stand(c, 'station', JS.station(), 0, G, 1160, (0,)); T.lots.take(-150, 1090, 301, 140)
    line = ring(1135, 160); n = len(line)                              # the ring line on its viaduct
    def deck(d, u, pier):
        o = [*UNDER, (0, 0, 'polished_andesite')]; e = d == 5
        if pier and u % 16 in (0, 1, 2) and d <= 4: o += [(1, 10, 'quartz_bricks' if d < 4 else 'quartz_pillar[axis=y]')]
        elif pier and d <= 4: k = min(abs(u % 16 - 1), 16 - abs(u % 16 - 1)); o += [(9 if k < 4 else 10, 10, 'quartz_bricks')] if k < 6 else []
        return o + [(11, 12, 'smooth_stone' if not e else 'gold_block'), (12, 12, 'iron_block' if d == 2 else 'gray_concrete' if d < 5 else 'smooth_quartz'), *([(13, 13, 'iron_bars')] if e else [])]
    for on, pier in (([4], False), ([1, 2, 5], True)): zz, xx = c.stroke(line, [[deck(d, u, pier) for u in range(16)] for d in range(6)], 0, closed=True, kind=5, on=on); T.lots.free[zz, xx] = False
    x, z, *_ = q['stadium']; mirror(c, 'bowl', JS.bowl(), x, G, z); T.lots.take(x - 184, z - 144, 369, 289)
    x, z, *_ = q['market']; m = JS.market(); mirror(c, 'market', m, x, G, z); T.lots.take(x - 80, z - 60, 161, 121)
    def big(name, v, x, z, margin=3, foot=None):
        a, b, w, d = (v.x0, v.z0, v.w, v.d) if foot is None else (-foot, -foot, 2 * foot + 1, 2 * foot + 1); X, Z = T.spot(x, z, a - margin, b - margin, w + 2 * margin, d + 2 * margin); stand(c, name, v, X, G, Z, (0,)); return X, Z
    c.under = big('under', JS.underworld(), -120, 152, 2, 15); o, h = JS.opera(), JS.resort(); print('opera', big('opera', o, -290, 92), 'resorts', big('resort', h, -250, 240), big('resort', h, -470, -395), 'under', c.under)
    race(c, T); c.draw('palm', JS.palm()); x, z, *_ = q['water']
    for i in range(40): a = i * 2.4; r = .82 * math.sqrt((i + 1) / 41); c.stand('palm', round(x + 104 * r * math.cos(a)), G, round(z + 48 * r * math.sin(a)), i % 4)
    b = D()                                                             # the gates of the race on the water
    for s in (-1, 1): b.box(s * 7, -1, 0, s * 7, 8, 0, 'red_concrete'); b.box(s * 7, 3, 0, s * 7, 5, 0, 'white_concrete'); b.set(s * 7, 9, 0, 'sea_lantern')
    for a in range(-6, 7): b.set(a, 9 + round(2.5 * math.cos(a / 7 * 1.5)), 0, 'red_concrete' if a % 4 < 2 else 'white_concrete')
    c.draw('buoy', b.done())
    for i in range(12): a = i * math.pi / 6; c.stand('buoy', round(x + 158 * math.cos(a)), G, round(z + 98 * math.sin(a)), 0 if abs(math.cos(a)) > .7 else 1)
    c.draw('stand', JS.grandstand()); c.stand('stand', x, G, z - 164 + 12 if False else z - 160, 0); T.lots.take(x - 66, z - 182, 133, 30)


def mirror(c, name, v, x, y, z):
    """A quarter stood four times where the building is longer than it is deep: mirrored, not turned."""
    from vol3 import Vol
    a = v.a; n = Vol(-(v.x0 + v.w - 1), v.y0, -(v.z0 + v.d - 1), v.x0 + v.w - 1, v.y0 + v.h - 1, v.z0 + v.d - 1); n.pal, n.pid = list(v.pal), dict(v.pid)
    from metro import turned
    def flip(A, how):
        ids = np.arange(len(v.pal)); [ids.__setitem__(i, n.id(turned(s, 0, True) if how == 'x' else turned(turned(s, 2), 0, True) if how == 'z' else turned(s, 2))) for i, s in enumerate(v.pal) if s and '=' in s]; return ids[A].astype(np.uint16)
    W, L = v.w, v.d; n.a[:, L - 1:, W - 1:] = a; n.a[:, L - 1:, :W] = flip(a, 'x')[:, :, ::-1]; n.a[:, :L, W - 1:] = flip(a, 'z')[:, ::-1]; n.a[:, :L, :W] = flip(a, 'xz')[:, ::-1, ::-1]; stand(c, name, n, x, y, z, (0,))


def race(c, T):
    """The jewelled course: a track of sand round a garden, rails, a stand."""
    x, z, w, d = QUARTERS['race']; oval = lambda a, b, n=72: [(round(x + a * math.copysign(abs(math.cos(t)) ** .72, math.cos(t))), round(z + b * math.copysign(abs(math.sin(t)) ** .72, math.sin(t)))) for t in (math.pi * 2 * i / n for i in range(n))]
    c.poly(oval(178, 128), G, 0, [*UNDER, (0, 0, 'grass_block[snowy=false]')], None, kind=6); zz, xx = c.stroke(oval(146, 98), [[[*UNDER, (0, 0, 'smooth_sandstone' if u % 40 == 0 and d < 11 else 'sand' if False else 'packed_mud' if (d * 5 + u) % 7 else 'coarse_dirt'), *([(1, 1, 'birch_fence')] if d == 11 else [])] for u in range(40)] for d in range(12)], 0, closed=True, kind=5, on=[6]); T.lots.free[rect(c, x - 184, z - 134, x + 184, z + 134)] = False
    pond = [(round(x + 62 * math.cos(t)), round(z + 30 * math.sin(t))) for t in (math.pi * 2 * i / 40 for i in range(40))]; c.poly(pond, G, 0, [(-4, -4, 'clay'), (-3, 0, 'water')], None, kind=2); c.draw('stand', JS.grandstand()); c.stand('stand', x, G, z - 128, 0) if False else None; c.stand('stand', x, G, z + 146, 2); c.draw('garden', JS.garden()); [c.stand('garden', x + a, G, z + b, 0) for a, b in ((-92, 0), (92, 0), (-62, -52), (0, -56), (62, -52), (-62, 52), (0, 56), (62, 52))]; T.lots.take(x - 64, z + 138, 129, 24)


def town(c, T):
    K = {'casino': [JH.block('casino', 25, 17, 5, seed=1, dome=True), JH.block('noir', 21, 15, 4, 'flat', 2), JH.block('casino', 21, 15, 4, seed=3), JH.block('noir', 17, 15, 6, 'mansard', 4), JH.block('casino', 29, 17, 4, 'flat', 5), JH.sky('jet', 21, 21, 14, 6, crown='sign'), JH.block('casino', 17, 15, 6, seed=7, dome=True)],
         'platinum': [JH.block('platinum', 25, 17, 5, seed=3, dome=True), JH.block('platinum', 21, 15, 4, 'mansard', 8), JH.block('platinum', 17, 15, 6, 'flat', 9), JH.sky('white', 21, 21, 15, 10, crown='fin'), JH.block('platinum', 29, 17, 4, seed=11, dome=True)],
         'finance': [JH.sky('jet', 23, 23, 22, 1), JH.sky('steel', 21, 25, 18, 2, crown='fin'), JH.sky('sea', 25, 21, 12, 3, crown='sign'), JH.sky('bronze', 21, 21, 16, 4, steps=4), JH.sky('white', 19, 19, 24, 5, steps=2), JH.block('platinum', 21, 17, 5, 'flat', 12), JH.sky('steel', 25, 19, 9, 6, steps=2, crown='steps')],
         'market': [JH.block('market', 21, 15, 3, 'gable', 10), JH.block('market', 17, 13, 3, 'mansard', 11), JH.block('market', 25, 15, 2, 'gable', 12), JH.block('market', 13, 13, 4, 'gable', 13)]}
    homes = []
    for i, (q, w, l, f, ro) in enumerate([('rose', 11, 11, 3, 'gable'), ('sky', 9, 11, 4, 'mansard'), ('lemon', 11, 11, 3, 'gable'), ('mint', 13, 11, 3, 'mansard'), ('lilac', 9, 11, 3, 'gable'), ('peach', 11, 13, 4, 'mansard'), ('rose', 13, 11, 4, 'mansard'), ('sky', 11, 11, 2, 'gable'), ('lemon', 9, 11, 4, 'mansard'), ('mint', 11, 11, 4, 'gable'), ('lilac', 15, 13, 5, 'mansard'), ('peach', 13, 11, 2, 'gable')]): homes.append(JH.block(q, w, l, f, ro, 20 + i, arcade=i % 4 == 3, sign=False, door=('oak', 'spruce', 'birch')[i % 3]))
    K['homes'] = homes; names = {}
    for q, L in K.items():
        for i, d in enumerate(L): c.draw('%s%d' % (q, i), d)
        names[q] = [('%s%d' % (q, i), 2 if q != 'finance' or i < 5 else 1) for i in range(len(L))]
    names['rim'] = names['homes'] + names['market']; names['inner'] = names['casino'] + [('homes%d' % i, 1) for i in (1, 5, 6, 8, 10)]; names['mid'] = names['platinum'] + [('casino1', 1), ('casino3', 1), ('finance2', 1), ('finance6', 1)] + [('homes%d' % i, 1) for i in range(0, 12, 2)]
    tab = [[road(abs(v), 5, u) for u in range(32)] for v in range(-5, 6)]
    zones = [(q, (x - w, z - d, x + w, z + d)) for q, (x, z, w, d) in QUARTERS.items() if q in K]
    for q, box in zones: T.grid(box, *dict(casino=(78, 50), platinum=(80, 50), finance=(68, 60), market=(66, 46), homes=(62, 40))[q], 5, tab, q, least=26, jitter=4)
    X = np.hypot(c.X, c.Z); keep = T.lots.free.copy()
    for q, lo, hi, px, pz in (('inner', 160, 440, 74, 46), ('mid', 440, 720, 72, 46), ('rim', 720, 1300, 64, 42)): T.lots.free = keep & (X >= lo) & (X < hi); T.grid((-hi, -hi, hi, hi), px, pz, 5, tab, q, least=26, jitter=5); keep &= T.lots.free | (X < lo) | (X >= hi)
    T.lots.free = keep; T.fresh(); T.line(names); T.infill(yards(c), (-1290, -1290, 1290, 1290), 7, margin=3); print('houses', sum(T.count.values()), 'kinds', len(T.count))


def yards(c):
    L = []
    def add(n, w, f): d = D(); f(d); c.draw(n, d.done()); L.append((n, w))
    leaf = lambda k: '%s_leaves[distance=7,persistent=true,waterlogged=false]' % k
    def bed(d, k='oak'):
        for x in range(-2, 3):
            for z in range(-2, 3): e = max(abs(x), abs(z)) == 2; d.set(x, 1, z, sb('smooth_quartz', 'top') if e else 'grass_block[snowy=false]'); d.set(x, 2, z, ['poppy', 'dandelion', 'cornflower', 'allium'][(x * 3 + z) % 4]) if not e and (x or z) else None
        d.box(0, 2, 0, 0, 5, 0, k + '_log[axis=y]')
        for y, q in ((5, 2), (6, 2.3), (7, 1.5)):
            for x in range(-2, 3):
                for z in range(-2, 3):
                    if math.hypot(x, z) <= q and (x or z or y > 5): d.set(x, y, z, leaf(k))
    add('j_tree', 2, bed); add('j_blossom', 1, lambda d: bed(d, 'cherry'))
    def cafe(d):
        for s in (-1, 1): d.set(s * 2, 1, 0, 'dark_oak_fence'); d.set(s * 2, 2, 0, 'heavy_weighted_pressure_plate[power=0]'); d.set(s * 3, 1, 0, st('dark_oak_planks', 'east' if s > 0 else 'west')); d.set(s, 1, 0, st('dark_oak_planks', 'west' if s > 0 else 'east'))
        d.box(0, 1, 0, 0, 3, 0, 'dark_oak_fence')
        for x in range(-3, 4):
            for z in range(-1, 2): d.set(x, 4, z, 'red_wool' if x % 2 else 'white_wool')
        d.set(0, 5, 0, 'ochre_froglight[axis=y]')
    add('j_cafe', 2, cafe)
    def kiosk(d):
        for x in range(-1, 2):
            for z in range(-1, 2):
                e = x and z
                for y in (1, 2, 3): d.set(x, y, z, 'polished_blackstone' if y == 1 or e else 'yellow_stained_glass' if x or z else 'ochre_froglight[axis=y]')
                d.set(x, 4, z, 'gold_block' if e else 'polished_blackstone'); d.set(x, 5, z, sb('polished_blackstone'))
        d.set(0, 5, 0, 'gold_block'); d.set(0, 6, 0, 'sea_lantern'); d.set(0, 7, 0, 'end_rod[facing=up]')
    add('j_kiosk', 1, kiosk)
    def fountain(d):
        for x in range(-3, 4):
            for z in range(-3, 4):
                q = math.hypot(x, z)
                if q <= 3.4: d.set(x, 0, z, 'smooth_quartz' if q > 2.4 else 'sea_lantern' if (x + z) % 2 else 'light_blue_concrete'); d.set(x, 1, z, 'quartz_block' if q > 2.4 else 'water[level=0]')
        d.box(0, 1, 0, 0, 3, 0, 'quartz_pillar[axis=y]'); d.set(0, 4, 0, 'gold_block')
    add('j_fountain', 1, fountain); return L


SHOTS = {'air': ((0, 1100, 1700), (0, 200, 80), 54), 'south': ((160, 330, 1560), (0, 330, 200), 62), 'over': ((560, 620, 900), (0, 230, 0), 62), 'avenue': ((7, 103, 520), (0, 240, 100), 78), 'street': ((-5, 101, 330), (-90, 112, 215), 80), 'finance': ((640, 240, 260), (400, 160, -40), 66), 'race': ((-700, 190, 60), (-850, 100, -190), 66), 'stadium': ((1010, 300, 480), (800, 110, 170), 60), 'station': ((120, 170, 1370), (0, 110, 1150), 62), 'homes': ((-40, 150, -640), (-160, 100, -790), 70), 'market': ((190, 180, 800), (30, 110, 600), 64), 'casino': ((-150, 200, 330), (-290, 120, 190), 68), 'wheel': ((-66, -34, 196), (-150, -30, 130), 84), 'water': ((1080, 230, -20), (910, 96, -290), 62)}


if __name__ == '__main__':
    import time
    t = time.time(); c = build(); print('built', round(time.time() - t, 1), 's', len(c.cols), 'columns', len(c.pal), 'blocks', len(c.places), 'places'); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    if sys.argv[1] == 'look':
        for mood in ('night', 'night-'):
            names = [n for n in sys.argv[2].split(',') if (n in ('air', 'over')) == (mood == 'night-')]
            if names: raw = S + 'jp%s.raw' % mood; c.raw(raw, table()); look(raw, [(S + 'jp_%s.png' % n, *SHOTS[n][:2], SHOTS[n][2], (1500, 940), 3) for n in names], mood); os.remove(raw)
    if sys.argv[1] == 'pack': print(c.pack(sys.argv[2]))
    print(round(time.time() - t, 1), 's')
