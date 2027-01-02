"""The City that Never Sleeps, as Las Vegas is laid out (r118, the user: "不夜賭都だけどそんなんじゃなくてラスベガス参考にして作り直して"; metro.City): one great avenue from the sign at the edge of the desert to the tower and on to the old street under its roof
of light; on both sides of it houses of rooms that are each a small country; behind them the line on its beam, the freeway, plain hotels, motels, glass towers; round about, houses with pools, as far as the water goes; then sand, and red mountains.

jackpot.py look [name,...]; jackpot.py pack <file>."""
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd

import below
import jackpot_sites as JS
import land
import vegas_sites as VS
import vegas_tower as JT
import vegas_town as VT
from jackpot_tower import storeys
from kit3 import *  # noqa: F401,F403
from metro import City, look, table
from raster import rect
from town3 import Town, ring
from vol3 import stand

HALF, G = 1500, 96
QUARTERS = {'water': (920, -290, 212, 162), 'race': (-850, -200, 188, 162), 'stadium': (810, 180, 188, 148)}
UNDER = [(-3, -1, 'smooth_stone')]
OUT = [(-160, 1284), (160, 1284), (160, 1196), (660, 1196), (660, 1010), (1010, 1010), (1010, 640), (1180, 640), (1180, -560), (1040, -560), (1040, -960), (560, -960), (560, -1200), (-700, -1200), (-700, -980), (-1010, -980), (-1010, -500), (-1180, -500), (-1180, 420), (-980, 420), (-980, 860), (-560, 860), (-560, 1130), (-160, 1130)]
STRIP, WAYS, AVES = 30, (884, 566, 300, -330, -620, -862), (-690, 340, 640)
ASPH = lambda u, d: 'gray_concrete' if (u * 7 + d * 3) % 11 else 'gray_concrete_powder' if False else 'black_concrete' if (u * 5 + d) % 23 == 0 else 'gray_concrete'
PALM = 'jungle_leaves[distance=7,persistent=true,waterlogged=false]'


def strip(d, u):
    """Half the great avenue, d from its middle: palms in a bed, four lanes, a kerb with lamps, a broad pavement, palms again."""
    s = [*UNDER]; t = u % 16
    if d <= 3:
        q = min(t, 16 - t); o = s + [(0, 0, 'smooth_quartz' if d == 3 else 'grass_block[snowy=false]')]
        if d == 0 and t == 0: return o + [(1, 9, 'jungle_log[axis=y]'), (10, 10, PALM)]
        if (d == 0 or q == 0) and d + q <= 3: return o + [(10 - (d + q == 3), 10 - (d + q == 3), PALM)] + ([(1, 1, 'ochre_froglight[axis=y]')] if d + q == 1 else [])
        return o + ([(1, 1, 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]')] if d < 2 and t in (5, 6, 7, 8, 9, 10, 11) else [(1, 1, 'pink_petals[facing=north,flower_amount=4]')] if d == 2 and t % 3 == 0 else [])
    if d < 18: return s + [(0, 0, 'yellow_concrete' if d == 4 else 'white_concrete' if d in (8, 13) and u % 8 < 3 else ASPH(u, d))]
    if d == 18: return s + [(0, 0, 'smooth_stone')] + ([(1, 1, 'polished_blackstone'), (2, 6, 'polished_blackstone_wall'), (7, 7, 'sea_lantern'), (8, 8, 'polished_blackstone_slab[type=bottom,waterlogged=false]')] if t == 8 else [(1, 1, 'polished_blackstone_wall')] if t % 4 == 0 else [])
    if d < 28: return s + [(0, 0, 'black_concrete' if d == 23 and u % 4 < 2 else 'smooth_quartz' if (u // 4 + d // 4) % 2 else 'polished_andesite')]
    q = min((u + 8) % 16, 16 - (u + 8) % 16); e = abs(d - 29); o = s + [(0, 0, 'grass_block[snowy=false]')]
    if e == 0 and q == 0: return o + [(1, 10, 'jungle_log[axis=y]'), (11, 11, PALM)]
    if (e == 0 or q == 0) and e + q <= 3: return o + [(11 - (e + q == 3), 11 - (e + q == 3), PALM)] + ([(1, 1, 'ochre_froglight[axis=y]')] if e + q == 1 else [])
    return o + ([(1, 2, 'azalea_leaves[distance=7,persistent=true,waterlogged=false]')] if t in (0, 1, 2, 3, 13, 14, 15) and e < 2 else [])


def way(half, d, u):
    """A crossing road, d from its middle."""
    walk = 5 if half > 12 else 3
    if d > half - walk:
        k = d == half - walk + 1; return [*UNDER, (0, 0, 'smooth_stone' if k else 'polished_andesite' if (u + d) % 4 else 'andesite'), *([(1, 7, 'light_gray_concrete'), (8, 8, 'sea_lantern')] if k and u % 24 == 0 else [])]
    return [*UNDER, (0, 0, 'yellow_concrete' if d <= 1 and half > 12 and d == 1 else 'yellow_concrete' if half <= 12 and d == 0 and u % 6 < 3 else 'white_concrete' if half > 12 and d == 6 and u % 8 < 3 else ASPH(u, d))]


def tab(f, half, period=48): return [[f(abs(v), u) for u in range(period)] for v in range(-half, half + 1)]


RUGS = []


def tables(c):
    """Every gaming table of the city, so that the game need not look for them: x, y, z of its middle (the cloth), how long it is each way, and 1 where a wheel stands on it. Found in the drawings (cloth on planks), put together where a drawing is cut."""
    cloth = {c.pid.get(k) for k in ('green_carpet', 'red_carpet', 'black_carpet')} - {None}; plate = {i for i, q in enumerate(c.pal) if q and q.startswith('heavy_weighted')}; wood = {i for i, q in enumerate(c.pal) if q and q.partition('[')[0].endswith('_planks')}
    found = {}; soft = ('_carpet', '_stairs', '_slab', '_fence', '_gate', '_trapdoor', '_door', '_wall', 'candle', 'lantern', 'chain', 'plate', 'button', 'pane', 'potted', 'rod', '_bars', 'water', 'leaves'); solid = [i for i, q in enumerate(c.pal) if q and q.partition('[')[0] not in ('air', 'lantern', 'cake', 'light') and not any(k in q.partition('[')[0] for k in soft)]
    for n, t in c.tpl.items():
        a = t['cells'].astype(int) - 1; on = np.isin(a, list(cloth | plate)); on[1:] &= np.isin(a[:-1], list(wood)); on[0] = False
        if on.any():                                                    # (r121: a rug on a boarded floor was taken for a table, where the boards go on beside the cloth; twenty-two of them in the tower)
            full = np.isin(a, solid); beside = np.zeros_like(on)
            for ax_, by in ((1, 1), (1, -1), (2, 1), (2, -1)):
                f = np.zeros_like(on); n_ = np.zeros_like(on); sl = [slice(None)] * 3; to = [slice(None)] * 3; sl[ax_], to[ax_] = (slice(1, None), slice(None, -1)) if by > 0 else (slice(None, -1), slice(1, None)); f[tuple(to)] = full[tuple(sl)]; n_[tuple(to)] = on[tuple(sl)]; g = np.zeros_like(on); g[1:] = f[:-1]; beside |= on & g & ~n_
            y, z, x = np.nonzero(on); found[t['i']] = (a.shape, [(int(i), int(j), int(k), int(a[j, k, i]) in plate, int(a[j, k, i]) == c.pid.get('green_carpet'), bool(beside[j, k, i])) for j, k, i in zip(y, z, x)])
    cells = {}
    for (i, px, py, pz, way) in c.places:
        if i not in found: continue
        (h, d, w), L = found[i]; t = way & 3
        for (x, y, z, pl, gr, bd) in L:
            x = w - 1 - x if way >= 4 else x; X, Z = [(x, z), (d - 1 - z, x), (w - 1 - x, d - 1 - z), (z, w - 1 - x)][t]; cells[(px + X, py + y, pz + Z)] = (pl, gr, bd)
    out, seen = [], set()
    for p in sorted(cells):
        if p in seen: continue
        st_, grp = [p], []; seen.add(p)
        while st_:
            q = st_.pop(); grp.append(q)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + dx, q[1], q[2] + dz)
                if n in cells and n not in seen: seen.add(n); st_.append(n)
        xs, zs = [q[0] for q in grp], [q[2] for q in grp]
        w_, d_ = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1
        if max(w_, d_) <= 5 and sum(cells[q][2] for q in grp) * 4 >= len(grp): RUGS.append(p); continue
        if max(w_, d_) > 5 or w_ * d_ < 4 or not any(cells[q][1] for q in grp): continue   # (what is broader is a rug on a boarded floor)
        out += [(min(xs) + max(xs)) // 2, p[1], (min(zs) + max(zs)) // 2, max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, int(any(cells[q][0] for q in grp))]
    return out


def build(quarters=True):
    c = City('jackpot', HALF, -112, 896, 'stone'); c.wild(land.jackpot, land.JACKPOT); m = c.poly(OUT, G, 7, [*UNDER, (0, 0, 'smooth_sandstone')], [*UNDER, (0, 0, 'sandstone')]); c.level = m.astype(np.int32); c.free = c.kind == 1
    # water: the lake of the races as it was, and the one before the house of the moon
    x, z, w, d = 920, -290, 200, 150; lake = [(round(x + w * math.copysign(abs(math.cos(a)) ** .5, math.cos(a))), round(z + d * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)))) for a in (math.pi * 2 * i / 48 for i in range(48))]
    c.poly(lake, G, 0, [(-9, -9, 'smooth_stone'), (-8, -8, 'prismarine'), (-7, -1, 'water'), (0, 0, 'air')], None, kind=2); bank(c, lake, 5); isle = [(round(x + 118 * math.cos(a)), round(z + 58 * math.sin(a))) for a in (math.pi * 2 * i / 48 for i in range(48))]; c.poly(isle, G, 0, [(-9, -1, 'smooth_stone'), (0, 0, 'grass_block[snowy=false]')], None, kind=6); bank(c, isle, 4, kind=6)
    zz, xx = c.stroke(ring(152, 120), [[way(16, d, u) for u in range(48)] for d in range(17)], 0, closed=True, kind=4, on=[1]); c.free[zz, xx] = False
    W16, S = tab(lambda d, u: way(16, d, u), 16), tab(strip, STRIP)
    for z in WAYS: c.band('x', z, 16, -1180, 1180, {1: W16}, kind=4)
    for x in AVES: c.band('z', x, 11, -1200, 1190, {1: tab(lambda d, u: way(11, d, u), 11)}, kind=4)
    cross = lambda d, u: [*UNDER, (0, 0, ASPH(u, d))]
    for a, b in ((160, 1086), (-862 + 0, -160)):
        cuts = sorted([z for z in WAYS if a < z < b]); lo = a
        for z in cuts + [b + 16]: c.band('z', 0, STRIP, lo, z - 17, {1: S}, kind=4) if z - 17 > lo else None; lo = z + 17
        for z in cuts:
            zebra = [[[*UNDER, (0, 0, 'white_concrete' if (v // 2) % 2 and u in (0, 1, 2, 30, 31, 32) and abs(v) < 18 else 'smooth_quartz' if abs(v) > 22 and u in (0, 32) else ASPH(u, v))] for u in range(33)] for v in range(-STRIP, STRIP + 1)]; c.band('z', 0, STRIP, z - 16, z + 16, {4: zebra}, kind=4)
    c.free = c.kind == 1; square(c); T = Town(c, 3); parts(c, T); play(c, T)
    if quarters: town(c, T)
    import gates3
    c.draw('door', gates3.jackpot()); SS, _ = storeys(); u = c.under
    c.marks['built'] = 121                                             # (to be raised whenever the city is built anew: pieces of an older one in somebody's world are laid again, MetroRenew)
    c.marks.update(arrive=[0, G + 1, 1236], leave=[0, G + 1, 1262], king=[0, G + SS[-1][0] + 1, 0, 73, 73, 40], mage=[u[0], G - 157, u[1], 82, 82, 60], floors=[v for s in SS for v in (G + s[0], s[1], s[2])], tower=[0, G, 0], pit=[u[0], G, u[1]], fountain=[-118, G, 432, 62, 78], fire=[c.fire[0], G + 27, c.fire[1]], wheel=[c.wheel[0], G + 74, c.wheel[1], 66], canopy=[0, G + 30, -1000, 14, 114],
                   quarters=[*[[n, *c.where[k]] for k, n in (('mire', '底なし沼の館'), ('leaps', '跳び渡りの館'), ('mart', '世界百貨店'), ('wells', '度胸の井戸'), ('stones', '石割り広場'), ('watch', '夜警の詰所'), ('screws', 'ねじ工場'), ('hut', '湖畔の舟小屋'), ('green', '緑の家'))], ['氷上の舟の競技場', -208, -303, -36, -179], ['地下影賭街入口', u[0] - 16, u[1] - 16, u[0] + 16, u[1] + 16], ['天運大楼・王冠広場', -168, -168, 168, 168], ['煌楽大通り（ストリップ）', -380, 168, 380, 1086], ['煌楽大通り（ストリップ北）', -380, -862, 380, -168], ['旧市街・天蓋街', -90, -1130, 90, -863], ['南正門・大環状駅', -160, 1087, 160, 1284], ['栄冠競技場', 622, 32, 998, 328], ['水上競走区', 708, -452, 1132, -128], ['宝冠競走苑', -1038, -362, -662, -38],
                             ['富嶺金融区', 380, -620, 690, -100], ['空の港', 650, 640, 1010, 1010], ['白金街区・芝の丘', -690, 300, -430, 600], ['彩灯住宅区', -1180, -1200, 1180, 1200]])
    c.town = T; c.marks['tables'] = tables(c); print('tables', len(c.marks['tables']) // 6, 'rugs', len(RUGS)); return c


def bank(c, line, w, kind=1):
    """A promenade along water: a balustrade, lamps."""
    tab_ = [[[*UNDER, (0, 0, 'smooth_quartz'), (1, 1, 'stone_brick_wall' if u % 8 else 'polished_blackstone'), *([(2, 3, 'polished_blackstone_wall'), (4, 4, 'sea_lantern')] if u % 8 == 0 else [])] for u in range(16)]] + [[[*UNDER, (0, 0, 'polished_andesite' if (u + d) % 3 else 'smooth_quartz')] for u in range(16)] for d in range(w - 1)]
    zz, xx = c.stroke(line, tab_, 0 if kind == 1 else -w + 1, closed=True, signed=True, kind=5, on=[kind]) if kind == 1 else c.stroke(line, tab_[::-1], -w + 1, closed=True, signed=True, kind=5, on=[kind]); c.free[zz, xx] = False


def square(c):
    """The ground about the tower: black and white in rays, a ring of basins lit from below."""
    rows = [[[*UNDER, (0, 0, 'smooth_quartz' if (u // 6) % 2 == 0 else 'black_concrete' if d % 7 == 0 else 'polished_andesite')] for u in range(12)] for d in range(0, 24)]; zz, xx = c.stroke(ring(124, 96), rows[::-1] + rows[1:], -23, closed=True, signed=True, kind=5, on=[1]); c.free[zz, xx] = False
    pool = [[[(-3, -3, 'sea_lantern' if (u + d) % 3 == 0 else 'light_blue_concrete'), (-2, 0, 'water')] if 8 <= u < 40 and abs(d) < 4 else [*UNDER, (0, 0, 'smooth_quartz'), (1, 1, 'smooth_quartz_slab[type=bottom,waterlogged=false]')] if 7 <= u <= 40 and abs(d) <= 4 else None for u in range(72)] for d in range(-4, 5)]; c.stroke(ring(125, 144), pool, -4, closed=True, signed=True, kind=5, on=[5], start=36)


def plot(c, x0, z0, x1, z1, a='polished_andesite', b='smooth_quartz', every=8):
    """A house's own ground: paved, so that nothing of the desert shows."""
    c.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], G, every, [*UNDER, (0, 0, a)], [*UNDER, (0, 0, b)])


def parts(c, T):
    JT.build(c, 0, G, 0); T.lots.take(-114, -114, 229, 229)
    def big(n, v, x, z, turn=0):
        """turn 2: it looks to the west, across the way."""
        c.solids[n] = v; stand(c, n, v, x, G, z, (turn,)); a, b, w, d = (v.x0, v.z0, v.w, v.d) if turn == 0 else (-(v.x0 + v.w - 1), -(v.z0 + v.d - 1), v.w, v.d); T.lots.take(x + a - 1, z + b - 1, w + 2, d + 2); F = nd.binary_dilation((v.a > 0).any(0), iterations=2); F = F if turn == 0 else F[::-1, ::-1]; c.gaps.append((x + a, z + b, ~F))
    c.solids, c.gaps = {}, []; q = QUARTERS
    # from the south, on the west side of the avenue
    big('pyramid', VS.pyramid(), -190, 985); big('castle', VS.castle(), -140, 652); big('skyline', VS.skyline(), -142, 798)
    lake = [(round(-118 + 78 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a))), round(432 + 96 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)))) for a in (math.pi * 2 * i / 48 for i in range(48))]; c.poly(lake, G, 0, [(-6, -6, 'smooth_stone'), (-5, -5, 'prismarine_bricks'), (-4, -1, 'water'), (0, 0, 'air')], None, kind=2); bank(c, lake, 5); T.lots.free[rect(c, -204, 330, -34, 534)] = False
    big('lakeside', VS.lakeside(), -262, 432); [c.draw('villa%d' % k, VS.village(k)) for k in range(4)]
    for i in range(7): c.stand('villa%d' % (i % 4), -178 + i * 15, G, 332, 0) if i % 4 != 2 or True else None
    v = VS.volcano(); big('volcano', v, -250, -10); c.fire = (-216, -10); big('rome', VS.rome(), -138, -478); big('bronze', VS.bronze(), -122, -741)
    # and on the east, looking across
    big('chips', VS.chips(), 134, 985, 2); big('emerald', VS.emerald(), 150, 726, 2); big('paris', VS.paris(), 138, 432, 2); big('wheel', VS.wheel(), 236, 14); c.wheel = (236, 14); big('venice', VS.venice(), 138, -476, 2); big('bigtop', VS.bigtop(), 118, -741, 2)
    big('moon', VS.moon(), 470, 14); big('lyre', VS.lyre(), 470, 432, 2); big('needle', VS.needle(), -240, -1010); big('canopy', VT.canopy(), 0, -1000); big('welcome', VT.welcome(), 0, 1066); T.lots.take(-46, 1040, 93, 50); big('station', VT.station(), 0, 1160); T.lots.take(-150, 1090, 301, 190)
    # the line on its beam, all along behind the houses of the east side
    def beam(d, u):
        o = [*UNDER, (0, 0, 'polished_andesite')]; return o + ([(1, 9, 'white_concrete')] if u % 24 < 2 and d == 0 else []) + ([(10, 11, 'light_gray_concrete'), (12, 12, 'white_concrete')] if d == 0 else [(10, 10, 'light_gray_concrete'), (11, 11, 'pearlescent_froglight[axis=y]' if u % 6 == 0 else 'light_gray_concrete')])
    over = lambda d, u: [*UNDER, (0, 0, ASPH(u, d))] + beam(d, 5)[len(UNDER) + 1:]
    c.band('z', 362, 1, -850, 1080, {1: tab(beam, 1), 4: tab(over, 1)}, kind=5); T.lots.take(358, -850, 9, 1931)
    for z in (980, 432, 90, -476): c.draw('stop', stop()) if 'stop' not in c.tpl else None; c.stand('stop', 362, G, z, 0)
    c.draw('train', train())                                            # (drawn, and set nowhere: three of them go to and fro between the halts, metro/client/VegasTraffic)
    # the freeway on its piers, to the west
    def free(d, u):
        o = [*UNDER, (0, 0, 'sand' if (u + d) % 5 else 'gravel')]; o += [(1, 8, 'light_gray_concrete')] if u % 24 < 3 and d in (6, 7, 8) else []; return o + [(9, 10, 'light_gray_concrete'), (11, 11, 'light_gray_concrete' if d == 0 or d == 17 else 'white_concrete' if d in (1, 16) else 'white_concrete' if d in (6, 11) and u % 8 < 3 else 'gray_concrete')] + ([(12, 12, 'light_gray_concrete')] if d in (0, 17) else []) + ([(13, 19, 'light_gray_concrete'), (20, 20, 'sea_lantern')] if d == 0 and u % 48 == 0 else [])
    FR = tab(free, 17); ov = [[[*UNDER, (0, 0, ASPH(u, v))] + [r for r in free(abs(v - 17), u) if r[0] > 8] for u in range(48)] for v in range(35)]; c.band('z', -412, 17, -1190, 850, {1: FR, 4: ov}, kind=5); T.lots.take(-430, -1190, 36, 2041); [c.draw('jam%d' % k, jam(k)) for k in range(3)]; [c.stand('jam%d' % (i % 3), -412, G + 11, -1160 + i * 74, 0) for i in range(27)]
    x, z, *_ = q['stadium']; mirror(c, 'bowl', JS.bowl(), x, G, z); T.lots.take(x - 184, z - 144, 369, 289); u = JS.underworld(below.floors); a, b = T.spot(-120, 152, -17, -17, 35, 35); stand(c, 'under', u, a, G, b, (0,)); c.under = (a, b); print('under', c.under); T.lots.free[rect(c, 706, -454, 1134, -126)] = False
    race(c, T); x, z = 920, -290; c.draw('palm', JS.palm())
    for i in range(40): a = i * 2.4; r = .82 * math.sqrt((i + 1) / 41); c.stand('palm', round(x + 104 * r * math.cos(a)), G, round(z + 48 * r * math.sin(a)), i % 4)
    b = D()
    for s in (-1, 1): b.box(s * 7, -1, 0, s * 7, 8, 0, 'red_concrete'); b.box(s * 7, 3, 0, s * 7, 5, 0, 'white_concrete'); b.set(s * 7, 9, 0, 'sea_lantern')
    for a in range(-6, 7): b.set(a, 9 + round(2.5 * math.cos(a / 7 * 1.5)), 0, 'red_concrete' if a % 4 < 2 else 'white_concrete')
    c.draw('buoy', b.done()); [c.stand('buoy', round(x + 158 * math.cos(i * math.pi / 6)), G, round(z + 98 * math.sin(i * math.pi / 6)), 0 if abs(math.cos(i * math.pi / 6)) > .7 else 1) for i in range(12)]; c.draw('stand', JS.grandstand()); c.stand('stand', x, G, z - 160, 0); T.lots.take(x - 66, z - 182, 133, 30)
    # grass for those who hit a small ball about; and the field where the ships of the air come down
    c.poly([(-676, 320), (-440, 320), (-440, 548), (-676, 548)], G, 0, [*UNDER, (0, 0, 'grass_block[snowy=false]')], None, kind=6); T.lots.free[rect(c, -676, 320, -440, 548)] = False
    for (X, Z, R) in ((-620, 370, 20), (-500, 420, 26), (-600, 500, 18)): P = [(round(X + R * math.cos(i * .4)), round(Z + R * .7 * math.sin(i * .4))) for i in range(16)]; c.poly(P, G, 0, [(-3, -3, 'clay'), (-2, 0, 'water')], None, kind=2)
    for (X, Z, R) in ((-560, 350, 9), (-650, 440, 10), (-540, 510, 9), (-470, 350, 8)): P = [(round(X + R * math.cos(i * .5)), round(Z + R * .7 * math.sin(i * .5))) for i in range(13)]; c.poly(P, G, 0, [*UNDER, (0, 0, 'sand')], None, kind=5)
    [c.stand('palm', -676 + 12 + (i * 53) % 220, G, 330 + (i * 37) % 210, i % 4) for i in range(34)]
    c.poly([(664, 660), (996, 660), (996, 996), (664, 996)], G, 0, [*UNDER, (0, 0, 'gray_concrete')], None, kind=5); T.lots.free[rect(c, 664, 660, 996, 996)] = False
    rw = [[[*UNDER, (0, 0, 'white_concrete' if abs(v) == 10 or (v == 0 and u % 16 < 8) else 'black_concrete'), *([(1, 1, 'sea_lantern')] if abs(v) == 11 and u % 12 == 0 else [])] for u in range(48)] for v in range(-11, 12)]
    c.band('z', 950, 11, 670, 986, {5: rw}, kind=5); import vegas_new as VN; c.draw('terminal', VN.terminal()); c.stand('terminal', 720, G, 830, 0); [c.marks.__setitem__('port_' + k, [0, 720 + v[0], G + v[1], 830 + v[2]]) for k, v in VN.MARK['terminal'].items()]; c.draw('jet', jet()); [c.stand('jet', X, G, Z, t) for X, Z, t in ((820, 740, 3), (820, 800, 3), (820, 860, 3), (948, 900, 0))]


def stop():
    """A halt of the line on its beam."""
    d = D(0)
    for z in range(-20, 21):
        for s in (-1, 1): [d.set(s * x, 12, z, 'white_concrete') for x in (3, 4, 5, 6)]; d.set(s * 6, 13, z, 'light_blue_stained_glass'); d.set(s * 6, 14, z, 'light_blue_stained_glass')
        for x in range(-7, 8): d.set(x, 18 + (abs(x) < 4), z, 'white_concrete' if (x + z) % 5 else 'sea_lantern')
        if z % 10 == 0: [d.box(s * 6, 1, z, s * 6, 18, z, 'white_concrete') for s in (-1, 1)]
    for s in (-1, 1): [d.box(s * 5, 0 + i, 20 + 12 - i, s * 4, 0 + i, 20 + 12 - i, 'smooth_quartz') for i in range(1, 13)]
    return d.done()


def train():
    d = D(0)
    for k in range(4):
        for z in range(-26 + k * 13, -15 + k * 13):
            for x in range(-2, 3):
                for y in range(13, 18): e = abs(x) == 2 or y in (13, 17); e and d.set(x, y, z, 'white_concrete' if y in (13, 17) else 'black_stained_glass' if y == 15 and z % 3 else 'magenta_concrete' if y == 14 else 'white_concrete')
            d.set(0, 17, z, 'sea_lantern') if z % 4 == 0 else None
    for x in (-1, 1): d.set(x, 14, 26 - 3, 'sea_lantern'); d.set(x, 14, -26, 'redstone_block')
    return d.done()


def jam(k):
    """Cars on the freeway: white lamps one way, red the other."""
    import random
    d = D(k); r = random.Random(k); q = {v: VT.car(v) for v in ('white', 'black', 'red', 'blue', 'light_gray', 'orange')}
    for lane in (3, 9, 14):
        for s in (-1, 1):
            z = -34 + r.randint(0, 6)
            while z < 34:
                c = q[r.choice(list(q))]
                for (x, y, w), b in c.c.items(): d.set(s * lane + w, y, z + x * (1 if s > 0 else -1), b)
                z += r.choice((8, 10, 13, 18))
    return d.done()


def jet():
    """A ship of the air at rest, its nose to the north."""
    d = D(0)
    for z in range(-20, 21):
        r = 3.2 if -14 < z < 12 else 3.2 * (1 - (abs(z + 14) / 7.5) ** 2) ** .5 if z <= -14 else 3.2 - (z - 12) * .30
        for x in range(-4, 5):
            for y in range(0, 9):
                q = math.hypot(x, y - 5 - max(0, z - 12) * .12)
                if q <= r and q > r - 1.3: d.set(x, y, z, 'red_concrete' if y == 4 else 'black_stained_glass' if y == 6 and z % 2 and abs(x) > 1 else 'white_concrete')
    for s in (-1, 1):
        for i in range(3, 22): [d.set(s * i, 4, z, 'light_gray_concrete') for z in range(-4 + i // 2, 4 + i // 4)]
        d.box(s * 9, 2, -4, s * 10, 3, 2, 'light_gray_concrete'); d.set(s * 21, 4, 8, 'sea_lantern'); [d.set(s * i, 7, z, 'light_gray_concrete') for i in range(1, 9) for z in range(14 + i // 3, 19)]
    for y in range(8, 16): d.box(0, y, 12 + (y - 8) // 2 + 1, 0, y, 20, 'red_concrete')
    d.box(0, 1, -12, 0, 1, -12, 'black_concrete'); [d.set(s * 3, 1, 3, 'black_concrete') for s in (-1, 1)]; return d.done()


def mirror(c, name, v, x, y, z):
    """A quarter stood four times where the building is longer than it is deep: mirrored, not turned."""
    from vol3 import Vol
    a = v.a; n = Vol(-(v.x0 + v.w - 1), v.y0, -(v.z0 + v.d - 1), v.x0 + v.w - 1, v.y0 + v.h - 1, v.z0 + v.d - 1); n.pal, n.pid = list(v.pal), dict(v.pid)
    from metro import turned
    def flip(A, how):
        ids = np.arange(len(v.pal)); [ids.__setitem__(i, n.id(turned(s, 0, True) if how == 'x' else turned(turned(s, 2), 0, True) if how == 'z' else turned(s, 2))) for i, s in enumerate(v.pal) if s and '=' in s]; return ids[A].astype(np.uint16)
    W, L = v.w, v.d; n.a[:, L - 1:, W - 1:] = a; n.a[:, L - 1:, :W] = flip(a, 'x')[:, :, ::-1]; n.a[:, :L, W - 1:] = flip(a, 'z')[:, ::-1]; n.a[:, :L, :W] = flip(a, 'xz')[:, ::-1, ::-1]; stand(c, name, n, x, y, z, (0,))


def play(c, T):
    """What was added for r121 (vegas_new), on the ground that lay open along the avenue on both sides of the crown's square. What the game must find of each goes into the marks: the way it looks, then place after place."""
    import vegas_new as VN
    turned = lambda x, z, t: [(x, z), (-z, x), (-x, -z), (z, -x)][t % 4]

    def put(name, x, z, t, pad=2):
        d = getattr(VN, name)(); c.draw(name, d); q = [turned(a, b, t) for a, _, b in d.c]; x0, x1, z0, z1 = min(a for a, _ in q) + x - pad, max(a for a, _ in q) + x + pad, min(b for _, b in q) + z - pad, max(b for _, b in q) + z + pad
        if not T.lots.ok(x0, z0, x1 - x0 + 1, z1 - z0 + 1): print('NO ROOM for', name, x0, z0, x1, z1)
        plot(c, x0, z0, x1, z1); T.lots.take(x0, z0, x1 - x0 + 1, z1 - z0 + 1); c.stand(name, x, G, z, t); m = VN.MARK.get(name, {})
        w = lambda p: [x + turned(p[0], p[2], t)[0], G + p[1], z + turned(p[0], p[2], t)[1]]; c.where[name] = (x0, z0, x1, z1)
        for k, v in m.items(): c.marks[name + '_' + k] = [t] + (w(v) if isinstance(v, tuple) else [n for p in v for n in w(p)])
    c.where = {}; T.fresh(); put('mire', 70, -226, 1); put('leaps', 78, -288, 1); put('mart', 79, 226, 1); put('wells', 152, 206, 1); put('stones', 148, 250, 1); put('watch', -58, 212, 3); put('screws', -340, 250, 0); put('hut', 880, -108, 2); put('green', 962, -106, 2)
    # the track of ice: a closed way with its bends, walls of red and white, a garden within
    X, Z = -122, -241; P = [(-50, 46), (0, 47), (50, 46), (72, 32), (70, 6), (46, -2), (40, -22), (66, -36), (52, -49), (10, -46), (-4, -24), (4, 8), (-16, 22), (-34, 8), (-30, -24), (-42, -47), (-66, -42), (-74, -8), (-74, 28)]; n = len(P); line = []
    for i in range(n):                                                  # a smooth line through them all
        a, b, e, f = (P[(i + k) % n] for k in (-1, 0, 1, 2))
        for k in range(10): t = k / 10; line.append(tuple(round(.5 * (2 * b[j] + (e[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * e[j] - f[j]) * t * t + (3 * b[j] - a[j] - 3 * e[j] + f[j]) * t ** 3) + (X, Z)[j], 2) for j in (0, 1)))
    c.poly([(X - 86, Z - 62), (X + 86, Z - 62), (X + 86, Z + 62), (X - 86, Z + 62)], G, 0, [*UNDER, (0, 0, 'smooth_quartz')], None, kind=5); c.poly([(X - 84, Z - 60), (X + 84, Z - 60), (X + 84, Z + 60), (X - 84, Z + 60)], G, 0, [*UNDER, (0, 0, 'grass_block[snowy=false]')], None, kind=6); T.lots.free[rect(c, X - 86, Z - 62, X + 86, Z + 62)] = False
    ice = lambda d, u: [*UNDER, (0, 0, 'white_concrete' if u < 2 and False else 'light_blue_concrete' if d == 5 else 'blue_ice' if (u * 3 + d) % 13 else 'packed_ice')]
    wall = lambda d, u: [*UNDER, (0, 0, 'polished_andesite'), *([(1, 1, ('red' if u % 8 < 4 else 'white') + '_concrete'), *([(2, 4, 'polished_blackstone_wall'), (5, 5, 'sea_lantern')] if u % 24 == 0 else [])] if d == 6 else [])]
    c.stroke(line, [[ice(d, u) if d < 6 else wall(d, u) for u in range(48)] for d in range(9)], 0, closed=True, kind=5, on=[6]); c.draw('icegate', VN.icegate()); c.draw('iceshed', VN.iceshed()); c.stand('icegate', X, G, Z + 47, 3); c.stand('iceshed', X - 8, G, Z + 24 + 2, 0) if False else None
    for a, b in ((-4, -24), (52, 18)): c.stand('palm', X + a + 14, G, Z + b, 0)
    long = [0]; [long.append(long[-1] + math.hypot(line[(i + 1) % len(line)][0] - line[i][0], line[(i + 1) % len(line)][1] - line[i][1])) for i in range(len(line))]; gates = []; at0 = min(range(len(line)), key=lambda i: math.hypot(line[i][0] - X, line[i][1] - Z - 47)); N = 48
    for k in range(N): want = (long[at0] + long[-1] * k / N) % long[-1]; i = max(j for j in range(len(line)) if long[j] <= want); gates += [round(line[i][0]), round(line[i][1])]
    c.marks['ice'] = [G + 1, X, Z + 47, *gates]; print('the track of ice is', round(long[-1]), 'long')
    c.stand('iceshed', X + 24, G, Z + 24, 2); c.marks['ice_desk'] = [2, X + 24, G + 1, Z + 24 - 5]
    for a, b in ((-56, -8), (-52, 10), (-52, -24), (20, -28), (24, -14), (18, 20), (-2, 30), (56, -18), (-16, -8), (-14, -34)): c.stand('palm', X + a, G, Z + b, (a + b) % 4)
    c.draw('parasol_r', VN.parasol('red')); c.draw('parasol_b', VN.parasol('light_blue')); c.draw('parasol_y', VN.parasol('yellow')); T.fresh()
    for i in range(9): c.stand('parasol_' + 'rby'[i % 3], X - 60 + i * 15, G, Z + 57, 2)
    for i in range(10):
        x, z = 752 + i * 12, -117
        if T.lots.ok(x - 3, z - 3, 7, 7): T.lots.take(x - 3, z - 3, 7, 7); c.stand('parasol_' + 'ybr'[i % 3], x, G, z, 2)


def race(c, T):
    """The jewelled course: a track of sand round a garden, rails, a stand."""
    x, z, w, d = QUARTERS['race']; oval = lambda a, b, n=72: [(round(x + a * math.copysign(abs(math.cos(t)) ** .72, math.cos(t))), round(z + b * math.copysign(abs(math.sin(t)) ** .72, math.sin(t)))) for t in (math.pi * 2 * i / n for i in range(n))]
    c.poly(oval(178, 128), G, 0, [*UNDER, (0, 0, 'grass_block[snowy=false]')], None, kind=6); zz, xx = c.stroke(oval(146, 98), [[[*UNDER, (0, 0, 'smooth_sandstone' if u % 40 == 0 and d < 11 else 'sand' if False else 'packed_mud' if (d * 5 + u) % 7 else 'coarse_dirt'), *([(1, 1, 'birch_fence')] if d == 11 else [])] for u in range(40)] for d in range(12)], 0, closed=True, kind=5, on=[6]); T.lots.free[rect(c, x - 184, z - 134, x + 184, z + 134)] = False
    pond = [(round(x + 62 * math.cos(t)), round(z + 30 * math.sin(t))) for t in (math.pi * 2 * i / 40 for i in range(40))]; c.poly(pond, G, 0, [(-4, -4, 'clay'), (-3, 0, 'water')], None, kind=2); c.draw('stand', JS.grandstand()); c.stand('stand', x, G, z - 128, 0) if False else None; c.stand('stand', x, G, z + 146, 2); c.draw('garden', JS.garden()); [c.stand('garden', x + a, G, z + b, 0) for a, b in ((-92, 0), (92, 0), (-62, -52), (0, -56), (62, -52), (-62, 52), (0, 56), (62, 52))]; T.lots.take(x - 64, z + 138, 129, 24)


def town(c, T):
    N = VT.drawings(c); road = tab(lambda d, u: way(5, d, u) if d < 3 else [*UNDER, (0, 0, 'smooth_stone')] + ([(1, 5, 'light_gray_concrete'), (6, 6, 'sea_lantern')] if d == 5 and u % 24 == 0 else []), 5, 48); T.fresh()
    # the second row: behind the great houses, along the crossing roads
    lines = lambda axis, L, half: [(axis, a, half, lo, hi, q) for a, lo, hi, q in L]
    first = lines('x', [(z, a, b, q) for z, q in ((884, 'road'), (566, 'second'), (300, 'second'), (-330, 'second'), (-620, 'second'), (-862, 'road')) for a, b, q in ((370, 640, q), (660, 1180, 'road'), (-1180, -432, 'road'), (32, 336, q), (-392, -32, q))], 16) + lines('z', [(340, -870, 1080, 'second'), (640, -640, 640, 'money'), (-690, -1190, 1180, 'road')], 11)
    T.line(N, [s for s in first if s[5] == 'second' or s[0] == 'z'], gap=(1, 2, 4), setback=1); T.line(N, [s for s in first if s[5] == 'road' and s[0] == 'x'], gap=(1, 2, 3), setback=1)
    for box, q, px, pz in (((380, -600, 628, -345), 'money', 78, 70), ((380, -850, 628, -636), 'flats', 74, 66), ((380, 582, 628, 868), 'flats', 74, 66), ((380, 900, 640, 1180), 'road', 88, 84), ((380, 60, 628, 284), 'second', 90, 84), ((380, -314, 690, -60), 'second', 84, 80)): T.grid(box, px, pz, 5, road, q, least=26, jitter=3)
    T.grid((-394, -850, 336, 1186), 92, 78, 5, road, 'mid', least=24, jitter=3); keep = T.lots.free.copy(); T.lots.free[rect(c, -430, -850, 640, 1190)] = False; T.grid((-1180, -1200, 1180, 1200), 54, 74, 5, road, 'homes', least=26, jitter=3); T.lots.free[rect(c, -430, -850, 640, 1190)] = keep[rect(c, -430, -850, 640, 1190)]; T.fresh(); T.line(N); B_ = VT.bits(c)
    for x, z, m in c.gaps: q = (slice(z + HALF, z + HALF + m.shape[0]), slice(x + HALF, x + HALF + m.shape[1])); T.lots.free[q] |= m & (c.kind[q] == 1) & (np.abs(c.X[q]) > STRIP)     # what is open of the great houses' own ground
    T.infill([b for b in B_ if 'ad' in b[0]], (-400, -1130, 640, 1284), 46, margin=2); T.infill([b for b in B_ if 'ad' not in b[0]], (-400, -1130, 640, 1284), 4, margin=1); T.infill(B_, (-1180, -1200, 1180, 1284), 7, margin=2); print('houses', sum(T.count.values()), 'kinds', len(T.count))


SHOTS = {'mire': ((-22, 118, -262), (60, 118, -226), 76), 'ice': ((-20, 150, -170), (-130, 96, -245), 74), 'play': ((-10, 190, -90), (20, 100, -250), 78), 'south2': ((-30, 150, 330), (60, 110, 200), 76), 'mart': ((-20, 130, 190), (70, 130, 228), 80), 'behind': ((190, 140, 290), (140, 100, 215), 76), 'hall2': ((720 - 4, 99, 880), (722, 100, 780), 84), 'shore': ((930, 130, -190), (920, 98, -100), 78), 'crown': ((52, 730, 52), (0, 738, 0), 80), 'crown2': ((26, 729, 8), (-20, 738, -10), 84), 'moon': ((390, 140, 160), (470, 130, 14), 80), 'chips': ((10, 118, 900), (120, 125, 1000), 84), 'motel': ((-640, 112, 905), (-560, 104, 860), 80), 'freeway': ((-440, 128, 240), (-405, 104, 60), 80), 'cars': ((90, 100, -380), (140, 110, -330), 80), 'bronze': ((40, 110, -640), (-120, 150, -760), 80), 'eye': ((22, 98, 520), (60, 125, 380), 84), 'hall': ((112, 99, 690), (150, 100, 740), 84), 'rome': ((40, 104, -430), (-80, 118, -500), 84), 'canal': ((92, 101, -440), (80, 112, -520), 84), 'lyre': ((330, 150, 470), (470, 150, 432), 70), 'needle': ((-120, 150, -880), (-240, 200, -1010), 74), 'volc': ((-160, 112, 60), (-240, 122, -20), 80), 'room': ((-248, 191, 430), (-240, 190, 440), 84), 'air': ((-620, 760, 1500), (40, 150, 120), 58), 'south': ((6, 128, 1130), (0, 230, 300), 74), 'lake': ((-20, 190, 560), (-150, 130, 330), 80), 'east': ((-240, 230, 440), (150, 150, 380), 70), 'north': ((-60, 250, -150), (20, 130, -760), 74), 'old': ((4, 101, -886), (0, 116, -980), 84), 'street': ((24, 100, 640), (-60, 130, 740), 84), 'wheel': ((60, 130, 250), (300, 150, 0), 74), 'homes': ((-900, 150, 640), (-760, 100, 520), 70), 'over': ((760, 520, 900), (0, 200, -40), 62), 'plan': ((0, 2600, 60), (0, 0, 0), 62), 'desert': ((-1050, 150, -1150), (-300, 200, -300), 70), 'port': ((1040, 190, 1060), (800, 100, 820), 70)}


if __name__ == '__main__':
    import time
    t = time.time(); c = build(); print('built', round(time.time() - t, 1), 's', len(c.cols), 'columns', len(c.pal), 'blocks', len(c.places), 'places'); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    if sys.argv[1] == 'look':
        for mood in ('night', 'night-'):
            names = [n for n in sys.argv[2].split(',') if (n in ('air', 'over', 'plan')) == (mood == 'night-')]
            if names: raw = S + 'jp%s.raw' % mood; c.raw(raw, table()); look(raw, [(S + 'jp_%s.png' % n, *SHOTS[n][:2], SHOTS[n][2], (1500, 940), 3) for n in names], mood); os.remove(raw)
    if sys.argv[1] == 'pack': print(c.pack(sys.argv[2]))
    print(round(time.time() - t, 1), 's')
