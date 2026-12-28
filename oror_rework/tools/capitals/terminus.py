"""The Citadel of the End built up (metro.City; docs/three_capitals_v2_4_761.md, A1). An island eight-cornered over the void; two ring canals cut right through it, so that the city is three rings bridged by eight avenues; lanes
run round, not across. In the middle the lily (terminus_palace.py). In the east a bay of nothing, where ships of the air lie.

terminus.py look [name,...]; terminus.py pack <file>."""
import math
import os
import sys

import numpy as np

import land
import terminus_houses as TH
from kit3 import *  # noqa: F401,F403
from metro import VOID, City, look, table
from raster import fill, rect
from town3 import Town, ring
from vol3 import Vol, stand

HALF, G = 1400, 96
WALL_R, STAR = 971, .025
CANAL = [(372, 15), (735, 12)]
LANES = [205, 252, 300, 345, 408, 460, 512, 564, 616, 668, 712, 762, 814, 866, 918]
QUARTERS = {'pearl': (-420, 175, 175, 140), 'homes': (-260, 660, 170, 150), 'works': (460, 420, 165, 155), 'academy': (-250, -540, 140, 135), 'guard': (570, -120, 155, 155), 'port': (800, 150, 130, 100)}
UNDER = [(-3, -1, 'end_stone')]


def star(r, n=96, s=STAR): return ring(r, n, s)


def wall_col(d, u):
    """The outer wall, twenty-four to a bay, forty high: pointed niches with cold light in them, and a crest of blades."""
    k = min(u, 24 - u); q = abs(u - 12); H = 38; nich = q < 6; head = int(30 - (q / 6) ** 2 * 12); crest = [9, 7, 5, 3, 2, 1, 0, 1, 2, 3, 2, 1, 1][k]; o = []
    a = lambda y0, y1, s: o.append((y0, y1, s)) if y1 >= y0 else None
    if d >= 8:
        if k <= 1: a(1, H - 6, 'purpur_pillar[axis=y]'); a(1, 3, 'obsidian')
        else: a(1, 1, 'obsidian')
        a(H - 3, H - 1, 'end_stone_bricks') if u % 3 == 0 else None; a(H, H, 'purpur_block'); a(H + 1, H + 1 + crest, 'end_stone_bricks' if k else 'purpur_pillar[axis=y]'); return o
    if d == 7:
        a(1, 4, 'obsidian'); a(5, H, 'end_stone_bricks')
        if nich: o[:] = [(1, 4, 'obsidian'), (5, 5, 'purpur_block'), (head + 1, H, 'end_stone_bricks'), (head + 1, head + 1, 'purpur_block')]
        a(H - 4, H - 4, 'purpur_block'); return o
    if d == 6: a(1, H - 1, 'crying_obsidian' if nich and q < 2 else 'purpur_block' if nich else 'end_stone_bricks'); a(9, 22, 'magenta_stained_glass') if q < 1 else None; a(H, H, 'smooth_quartz'); return o
    if d == 5: a(1, H - 1, 'end_stone_bricks'); a(9, 22, 'pearlescent_froglight[axis=y]') if q < 1 else None; a(H, H, 'smooth_quartz'); return o
    if -6 < d < 5:
        a(1, H - 1, 'end_stone'); a(H, H, 'smooth_quartz' if (d + u) % 6 else 'purpur_block')
        if -3 <= d <= 2: a(6, 6, 'purpur_block'); a(7, 11, 'air'); a(12, 12, 'pearlescent_froglight[axis=y]' if u % 12 == 0 and d == 0 else 'end_stone_bricks')
        return o
    if d == -6: a(1, H, 'end_stone_bricks'); return o
    if d == -7: a(1, H, 'purpur_pillar[axis=y]') if k <= 1 else a(1, 3, 'obsidian'); a(H - 2, H, 'end_stone_bricks'); a(H + 1, H + 1, 'end_stone_brick_wall'); return o
    return o


def build(quarters=True):
    c = City('terminus', HALF, -112, 752, 'end_stone'); c.wild(land.terminus, land.TERMINUS)
    m = c.poly(star(WALL_R + 14), G, 0, [*UNDER, (0, 0, 'end_stone_bricks')], None); c.level = m.astype(np.int32)
    bay = [(700, 92), (676, 150), (700, 208), (760, 236), (1240, 330), (1240, -30), (760, 64)]; c.poly(bay, VOID, 0, [(0, 0, 'air')], None, kind=2)
    c.free = c.kind == 1
    quay = lambda i: [[*UNDER, (0, 0, 'purpur_block'), (1, 1, 'end_stone_brick_wall' if i % 6 else 'smooth_quartz'), *([(2, 2, 'smooth_quartz'), (3, 3, 'pearlescent_froglight[axis=y]'), (4, 4, 'end_rod[facing=up]')] if i % 12 == 0 else [])]]
    def edge(line, half, closed=True):                                  # a parapet along the void
        z, x = c.stroke(line, [[quay(i)[0] for i in range(24)], [[*UNDER, (0, 0, 'smooth_quartz')]] * 24], half + 1, closed=closed, on=[1]); c.free[z, x] = False
    for r, h in CANAL:
        L = star(r, 96, STAR * .8); edge(L, h); z, x = c.stroke(L, [[[(0, 0, 'air')]]] * (h + 1), 0, h=VOID, closed=True, kind=2, on=[1]); c.free[z, x] = False
    edge(bay, 0); tab = [[(lambda R: [(-8, 0, 'end_stone_bricks'), *R] if R or a <= 7 else None)(wall_col(a, b)) for b in range(24)] for a in range(-7, 9)]; W = star(WALL_R, 96)
    z, x = c.stroke(W, tab, -7, h=G, closed=True, signed=True, kind=3, on=[0, 1]); c.free[z, x] = False
    avenues(c); T = Town(c, 9); parts(c, T, W)
    if quarters: town(c, T)
    import gates3
    c.draw('door', gates3.terminus()); N = dict(pearl='真珠商業区', homes='黒曜居住区', works='異相工房区', academy='虚数学府・大魔導院', guard='月蝕練兵区・将軍府', port='東外郭浮島港')
    c.marks.update(arrive=[0, G + 1, 1036], leave=[0, G + 1, 1056], mage=[-250, G + 1, -540, 62, 62, 60], general=[562, G + 1, -114, 80, 70, 48], king=[0, G + 325, 0, 135, 135, 200], below=-108,
                   quarters=[[N[q], x - w, z - d, x + w, z + d] for q, (x, z, w, d) in QUARTERS.items()] + [['終焉宮', -160, -160, 160, 160], ['南正門・紫門観光駅', -50, 960, 50, 1070], ['外壁北観測域', -160, -850, -60, -750], ['王城地下基盤入口', 90, -292, 150, -232]])
    c.town = T; return c


def avenues(c):
    """Eight, from the palace's foot to the wall; over the canals they are bridges, eleven blocks thick at the banks."""
    def tile(d, u, half):
        dia = abs((u + 8) % 16 - 8) + d
        return 'purpur_block' if d == half or dia == 7 else 'smooth_quartz' if d == half - 1 or dia < 3 else 'obsidian' if dia == 3 else 'pearlescent_froglight[axis=y]' if d == half - 3 and u % 16 == 0 else 'smooth_quartz' if (d + u) % 9 == 0 else 'end_stone_bricks'
    for i in range(8):
        a = i * math.pi / 4; half = 13 if i % 2 == 0 else 10; end = 1030 if i == 2 else 1000 if i % 4 == 2 else 976 if i == 4 else 660 if i == 0 else 940; line = [(round(r * math.cos(a)), round(r * math.sin(a))) for r in (150, end)]
        rail = lambda d, u: [(1, 1, 'end_stone_brick_wall' if u % 8 else 'smooth_quartz')] + ([(2, 3, 'purpur_pillar[axis=y]'), (4, 4, 'pearlescent_froglight[axis=y]')] if u % 8 == 0 else []) if d == half else []
        z, x = c.stroke(line, [[[*UNDER, (0, 0, tile(d, u, half))] for u in range(48)] for d in range(half + 1)], 0, kind=4, on=[0, 1]); c.free[z, x] = False
        z, x = c.stroke(line, [[[(-6, -5, 'obsidian'), (-4, -1, 'end_stone_bricks'), (0, 0, tile(d, u, half)), *rail(d, u)] for u in range(48)] for d in range(half + 1)], 0, h=G, deep=6, kind=4, on=[2]); c.free[z, x] = False


def lane(d, u): return [*UNDER, (0, 0, 'purpur_block' if d == 3 else 'smooth_quartz' if u % 10 == 0 or d == 0 and u % 5 == 0 else 'polished_diorite' if (d + u) % 3 == 0 else 'end_stone_bricks')]


def gate():
    """Two blades that lean apart, seventy-two across, a pointed arch between them, rooms in both (A1-2: the Violet Gate)."""
    V = Vol(-38, -4, -13, 38, 64, 13); x, z = np.abs(V.x), np.abs(V.z)
    for y in range(-4, 65):
        h = 8.5 * (1 - max(0, (y - 14) / 26) ** 2.2) if y < 40 else 0; t = max(0, y) / 58
        if y <= 0: V.lay(y, (x <= 36) & (z <= 11), 'obsidian' if y < 0 else 'end_stone_bricks')
        elif t <= 1:
            mid, w = 22 + 6 * t ** 2, 13.5 * (1 - t ** 2.8) ** .8; b = (np.abs(x - mid) <= w) & (z <= 11 - 5 * t); e = np.minimum(w - np.abs(x - mid), 11 - 5 * t - z); V.lay(y, b, 'air' if False else 'end_stone_bricks'); V.lay(y, b & (e < 1.2), 'smooth_quartz' if y > 5 else 'obsidian'); V.lay(y, b & (e < 1.2) & (w - np.abs(x - mid) < 1.3), 'purpur_pillar[axis=y]'); V.lay(y, b & (e >= 2.4), 'air' if y % 10 else 'purpur_block') if y < 48 else None
            V.lay(y, b & (e < 1.2) & (np.abs(x - mid) < 1.3) & (y % 10 > 2) & (y % 10 < 9), 'magenta_stained_glass' if y % 10 != 5 else 'pearlescent_froglight[axis=y]'); V.lay(y, b & (e < 1.2) & (np.abs(np.abs(x - mid) - 5) < .8) & (y % 10 > 3) & (y % 10 < 8) & (y < 40), 'purple_stained_glass')
            V.lay(y, b & (e < 1.2) & (y % 10 == 0), 'purpur_block')
        if 0 < y < 48: a = (x <= 12) & (z <= 8); V.lay(y, a, 'end_stone_bricks', 'none'); f = a & (z > 7); V.lay(y, f, 'smooth_quartz'); V.lay(y, f & (x <= h + 2.2) & (y < 42), 'purpur_block'); V.lay(y, f & (x <= h + 1) & (y < 41), 'obsidian'); V.lay(y, a & (z <= 5) & (y > 41), 'air'); V.lay(y, f & (np.abs((x + 3) % 6 - 3) < 1.1) & (y > 42) & (y < 46), 'magenta_stained_glass'); V.lay(y, (x <= h) & (z <= 12), 'air'); V.lay(y, a & (y == 47), 'purpur_block') if y == 47 else None; V.lay(y, a & (x > h) & (x <= h + 1.2) & (z % 5 < 1), 'purpur_pillar[axis=y]')
        if y == 9: V.lay(y, (x > h) & (x <= h + 1.2) & (z <= 6) & (z % 5 < 1), 'pearlescent_froglight[axis=y]')
    for s in (-1, 1):
        d = D(); spiral = TH.spiral; spiral(d, 1, 39, 'end_stone_bricks', 'purpur_pillar[axis=y]', 4); V.paste(d, s * 23, 0, 0); [V.set(s * X, y, 0, 'air') for X in range(9, 21) for y in (1, 2)]; [V.set(s * X, 3, 0, 'purpur_block') for X in range(9, 12)]
    return V


def beacon(h=76, r=9):
    """A tower of the wall: a stem that opens into a cup, where the guns of the sky stand about a crystal."""
    V = Vol(-r - 9, -4, -r - 9, r + 9, h + 24, r + 9); rr, a = V.r, V.t
    for y in range(-4, h + 1):
        q = r + 3 - min(3, max(0, y) / 6) if y < 18 else r - 1.5 * math.sin((y - 18) / (h - 30) * math.pi / 2) if y < h - 12 else r - 1.5 + 8 * ((y - h + 12) / 12) ** 2; k = np.abs((a / (2 * math.pi) * 8 + .5) % 1 - .5) * rr * math.pi / 4; s = (rr <= q) & (rr > q - 2 - (1.5 if y > h - 12 else 0)); V.lay(y, rr <= q - 2, 'air' if y > 0 and y % 14 else 'purpur_block'); V.lay(y, s, 'end_stone_bricks' if y > 5 else 'obsidian'); V.lay(y, (rr <= q + .8) & (rr > q - 1.5) & (k < 1), 'purpur_pillar[axis=y]'); m = np.abs((a / (2 * math.pi) * 8) % 1 - .5) * rr * math.pi / 4
        if 8 < y < h - 14: V.lay(y, s & (m < 1) & (y % 14 > 4) & (y % 14 < 11), 'magenta_stained_glass' if y % 14 != 7 else 'pearlescent_froglight[axis=y]')
        if y % 14 == 0 and y > 5: V.lay(y, (rr <= q + .8) & (rr > q - 2), 'purpur_block')
    d = D(); TH.spiral(d, 1, h, 'end_stone_bricks', 'purpur_pillar[axis=y]', 1); V.paste(d, 0, 0, 0); q = r + 6.4; V.lay(h, (rr <= q) & (rr > 2.3), 'smooth_quartz'); V.lay(h, (rr <= q) & (rr > q - 1), 'purpur_block'); V.lay(h + 1, (rr <= q) & (rr > q - 1) & (np.floor(a * 9) % 2 == 0), 'end_stone_bricks')
    for i in range(8):
        b = i * math.pi / 4
        for k in range(0, 40): t = k / 39; g = q - .6 - (q - 1.5) * t ** 2.2; y = h + 1 + round(20 * t ** .8); V.set(round(g * math.cos(b)), y, round(g * math.sin(b)), 'purpur_pillar[axis=y]' if t < .9 else 'smooth_quartz')
    for y in range(h + 12, h + 19): V.lay(y, np.abs(V.x) + np.abs(V.z) <= 3.4 - abs(y - h - 15), 'amethyst_block' if y != h + 15 else 'pearlescent_froglight[axis=y]')
    [V.set(a_, y, b_, 'air') for a_, b_ in ((0, r), (0, r + 1), (0, r + 2), (0, r + 3), (0, r - 1), (0, r - 2), (0, r - 3)) for y in (1, 2, 3)]; return V


def parts(c, T, W):
    import terminus_palace as TP
    TP.build(c, 0, G, 0); T.lots.take(-160, -160, 321, 321); g = gate(); stand(c, 'gate', g, 0, G, 995, (0,)); b = beacon(); stand(c, 'beacon', b, 0, 0, 0, ()); T.lots.take(-45, 965, 91, 60)
    n = 0
    for i in range(24):                                                 # towers where the wall turns, none by the gate or in the bay
        a = i * math.pi / 12; r = WALL_R * (1 + STAR * math.cos(8 * a)); x, z = round(r * math.cos(a)), round(r * math.sin(a))
        if abs(x) < 70 and z > 0 or x > 700 and -40 < z < 330: continue
        stand(c, 'beacon', b, x, G, z, (0,)); T.lots.take(x - 20, z - 20, 41, 41); n += 1
    landmarks(c, T)


def landmarks(c, T):
    import terminus_sites as TS
    def big(name, f, x, z, margin=5, foot=None):
        v = f(); stand(c, name, v, x, G, z, (0,)); a, b, w, d = (v.x0, v.z0, v.w, v.d) if foot is None else (-foot, -foot, 2 * foot + 1, 2 * foot + 1); q = rect(c, x + a - margin, z + b - margin, x + a + w + margin, z + b + d + margin); T.lots.free[q] = False
    big('academy', TS.academy, -250, -540); big('court', TS.court, 562, -114); big('pearl', TS.pearl, -442, 192); big('phase', TS.phase, 530, 330); big('observatory', TS.observatory, -110, -800); big('shaft', TS.shaft, 120, -262, 2, 29)
    c.draw('dock', TS.dock()); c.draw('skyboat', TS.skyboat())
    for x, z, t in ((836, 50, 0), (920, 34, 0), (1004, 18, 0), (836, 250, 2), (920, 266, 2), (1004, 282, 2)): c.stand('dock', x, G, z, t); x0, z0, x1, z1 = c.ground('dock', x, z, t); T.lots.free[rect(c, x0 - 3, z0 - 3, x1 + 3, z1 + 3)] = False
    for i, (x, z, t, y) in enumerate(((862, 82, 0, 1), (946, 66, 2, 2), (1030, 50, 0, 1), (862, 220, 2, 1), (946, 236, 0, 0), (760, 150, 1, 6), (1090, 160, 3, 14))): c.stand('skyboat', x, G + y, z, t)


def town(c, T):
    """Lanes about the middle, houses along both sides of them; what each quarter builds is its own."""
    KIT = {
        'pearl': [TH.tower('pearl', 5, 3, seed=1), TH.tower('pearl', 6, 4, 'round', roof='twin', seed=2), TH.hall('pearl', 21, 15, 2, 7, 3), TH.tower('pearl', 4, 4, roof='petal', seed=4, flare=3), TH.hall('pearl', 17, 13, 1, 8, 5), TH.tower('pearl', 7, 2, roof='crown', seed=6)],
        'ivory': [TH.tower('ivory', 5, 2, seed=31), TH.tower('ivory', 4, 3, 'round', roof='twin', seed=32, flare=1), TH.hall('ivory', 19, 13, 1, 7, 33), TH.tower('ivory', 6, 3, roof='petal', seed=34, flare=3), TH.tower('ivory', 4, 7, roof='petal', seed=35, stem_=2), TH.tower('ivory', 5, 4, 'round', roof='crown', seed=36), TH.tower('ivory', 3, 2, roof='petal', seed=37, flare=2)],
        'violet': [TH.tower('violet', 5, 3, 'round', seed=41), TH.hall('violet', 23, 13, 2, 7, 42), TH.tower('violet', 6, 2, roof='crown', seed=43, flare=1), TH.tower('violet', 4, 5, roof='twin', seed=44, flare=3)],
        'homes': [TH.tower('homes', 5, 8, seed=3, stem_=2), TH.tower('homes', 4, 5, 'round', roof='crown', seed=4), TH.tower('homes', 6, 11, roof='twin', seed=5, stem_=3), TH.tower('homes', 4, 6, seed=6, flare=1), TH.tower('homes', 5, 4, 'round', seed=7), TH.tower('homes', 5, 14, roof='petal', seed=8, stem_=4, flare=1), TH.tower('homes', 6, 3, roof='crown', seed=9)],
        'works': [TH.tower('works', 7, 3, roof='crown', seed=6, stem_=0, flare=0), TH.hall('works', 27, 17, 1, 10, 10), TH.tower('works', 5, 5, seed=11, flare=2), TH.hall('works', 19, 15, 2, 7, 12), TH.tower('works', 6, 4, 'round', roof='twin', seed=13)],
        'academy': [TH.tower('academy', 6, 5, 'round', roof='twin', seed=7, flare=3), TH.tower('academy', 5, 7, seed=14), TH.hall('academy', 23, 15, 2, 7, 15), TH.tower('academy', 4, 9, 'round', seed=16, flare=2, stem_=3), TH.tower('academy', 7, 3, roof='crown', seed=17)],
        'guard': [TH.tower('guard', 6, 4, roof='crown', seed=8), TH.hall('guard', 25, 13, 2, 7, 18), TH.tower('guard', 5, 6, roof='crown', seed=19, stem_=2), TH.tower('guard', 7, 2, roof='crown', seed=20, flare=1), TH.tower('guard', 4, 7, roof='petal', seed=21)],
        'port': [TH.tower('port', 5, 3, seed=9), TH.hall('port', 25, 15, 2, 7, 22), TH.tower('port', 6, 4, 'round', roof='twin', seed=23), TH.hall('port', 17, 13, 1, 8, 24)]}
    names = {}
    for q, L in KIT.items():
        for i, d in enumerate(L): c.draw('%s%d' % (q, i), d)
        names[q] = [('%s%d' % (q, i), 2) for i in range(len(L))]
    mix = lambda **k: [(n, w * k[q]) for q in k for n, w in names[q]]
    def what(x, z):
        r = math.hypot(x, z)
        for q, (X, Z, w, d) in QUARTERS.items():
            if abs(x - X) <= w + 20 and abs(z - Z) <= d + 20: return names[q]
        return mix(guard=1, academy=1, ivory=2) if r < 372 else [mix(ivory=3, violet=1), mix(ivory=1, violet=3), mix(academy=2, ivory=2), mix(ivory=2, pearl=1, homes=1)][int((math.atan2(z, x) + 3.15) * 8 / 6.3) % 4] if r < 735 else [mix(ivory=4, violet=1), mix(violet=3, ivory=1), mix(homes=1, ivory=2, violet=1), mix(ivory=3, port=1)][int((math.atan2(z, x) + 3.15) * 16 / 6.3) % 4]
    lines = []
    for r in LANES:                                                     # laid as arcs: cut wherever the ground is taken
        L = star(r, 128, STAR * .8); half = 3; z, x = c.stroke(L, [[lane(d, u) for u in range(20)] for d in range(half + 1)], 0, closed=True, kind=5, on=[1]); T.lots.free[z, x] = False; lines.append((r, L))
    spokes = []                                                         # and short lanes across, between the avenues
    for i in range(32):
        if i % 4 == 0: continue
        a = i * math.pi / 16; lo, hi = (408, 712) if i % 2 == 0 else (762, 918); L = [(round(lo * math.cos(a)), round(lo * math.sin(a))), (round(hi * math.cos(a)), round(hi * math.sin(a)))]; z, x = c.stroke(L, [[lane(d, u) for u in range(20)] for d in range(3)], 0, kind=5, on=[1]); T.lots.free[z, x] = False
    c.draw('t_garden', garden())
    for i in range(16):
        a = (i + .5) * math.pi / 8
        for r in (538, 840): T.put('t_garden', round(r * math.cos(a)), None, round(r * math.sin(a)), i % 4, 2)
    T.fresh()
    for r, L in lines:
        n = 8                                                           # an arc at a time, so that each asks what quarter it runs through
        for i in range(0, 128, n): P = [L[(i + k) % 128] for k in range(n + 1)]; m = P[n // 2]; T.along(P, 3, what(*m), sides=(-1, 1), slack=8)
    T.infill(yards(c), (-980, -980, 980, 980), 7, margin=3); print('houses', sum(T.count.values()), 'kinds', len(T.count))


def garden():
    """A round garden: a pool about a crystal, eight glass trees, benches."""
    d = D(); d.R = 14
    for x in range(-14, 15):
        for z in range(-14, 15):
            q = math.hypot(x, z); a = math.atan2(z, x)
            if q > 14.3: continue
            for y in (-3, -2, -1): d.set(x, y, z, 'end_stone')
            d.set(x, 0, z, 'purpur_block' if q > 13.3 else 'smooth_quartz' if 6 < q <= 7.2 else 'end_stone_bricks')
            if q <= 6: d.set(x, 0, z, 'water[level=0]'); d.set(x, -1, z, 'purple_stained_glass'); d.set(x, -2, z, 'pearlescent_froglight[axis=y]')
            elif q <= 7.2: d.set(x, 1, z, sb('smooth_quartz'))
            if q < 1.6: d.set(x, 0, z, 'calcite'); d.set(x, 1, z, 'amethyst_block'); d.box(x, 1, z, x, 9 - int(q * 5), z, 'amethyst_block')
            if 8.6 < q < 12.4 and abs(a / math.pi * 4 - round(a / math.pi * 4)) > .3: d.set(x, 1, z, 'moss_carpet' if False else 'pink_petals[facing=north,flower_amount=4]' if (x * 7 + z * 3) % 3 else 'air'); d.set(x, 0, z, 'moss_block')
    d.set(0, 10, 0, 'amethyst_cluster[facing=up,waterlogged=false]')
    for i in range(8):
        a = (i + .5) * math.pi / 4; X, Z = round(10.6 * math.cos(a)), round(10.6 * math.sin(a)); d.box(X, 1, Z, X, 5, Z, 'purpur_pillar[axis=y]')
        for y, q in ((5, 2), (6, 2.5), (7, 1.6), (8, .8)):
            for x in range(-3, 4):
                for z in range(-3, 4):
                    if math.hypot(x, z) <= q and (x or z or y > 5): d.set(X + x, y, Z + z, 'magenta_stained_glass' if (x + z + y + i) % 3 else 'pink_stained_glass' if (x + y) % 4 else 'pearlescent_froglight[axis=y]')
    return d.done()


def yards(c):
    L = []
    def add(n, w, f): d = D(); f(d); c.draw(n, d.done()); L.append((n, w))
    add('t_lamp', 3, lambda d: (d.set(0, 1, 0, 'obsidian'), d.box(0, 2, 0, 0, 4, 0, 'end_stone_brick_wall'), d.set(0, 5, 0, 'pearlescent_froglight[axis=y]'), d.set(0, 6, 0, 'end_rod[facing=up]')))
    def crystal(d):
        for x in range(-2, 3):
            for z in range(-2, 3): e = max(abs(x), abs(z)) == 2; d.set(x, 1, z, sb('purpur_block') if e else 'calcite')
        d.box(0, 2, 0, 0, 5, 0, 'amethyst_block'); d.set(0, 6, 0, 'amethyst_cluster[facing=up,waterlogged=false]'); d.set(1, 2, 0, 'amethyst_block'); d.set(1, 3, 0, 'amethyst_cluster[facing=up,waterlogged=false]'); d.set(0, 2, -1, 'amethyst_block'); d.set(-1, 2, 0, 'large_amethyst_bud[facing=up,waterlogged=false]'); d.set(0, 3, -1, 'large_amethyst_bud[facing=up,waterlogged=false]')
    add('t_crystal', 3, crystal)
    def tree(d):                                                        # no tree grows here: they make them, of stem and glass
        d.box(0, 1, 0, 0, 6, 0, 'purpur_pillar[axis=y]')
        for x in range(-2, 3):
            for z in range(-2, 3): d.set(x, 0, z, 'end_stone_bricks'); d.set(x, 1, z, sb('end_stone_bricks')) if max(abs(x), abs(z)) == 2 else None
        for y, r in ((5, 2), (6, 2.6), (7, 2.2), (8, 1.2)):
            for x in range(-3, 4):
                for z in range(-3, 4):
                    if math.hypot(x, z) <= r and (x or z or y > 6): d.set(x, y, z, 'magenta_stained_glass' if (x + z + y) % 3 else 'pink_stained_glass' if (x * z + y) % 4 else 'pearlescent_froglight[axis=y]')
    add('t_tree', 2, tree)
    def seat(d):
        for x in (-1, 0, 1): d.set(x, 1, 0, st('purpur_block', 'north'))
        for s, f in ((-2, 'west'), (2, 'east')): d.set(s, 1, 0, 'end_stone_bricks'); d.set(s, 2, 0, lamp(False, True))
    add('t_seat', 2, seat)
    def stall(d):
        for x in (-2, 2):
            for z in (-1, 1): d.box(x, 1, z, x, 3, z, 'end_stone_brick_wall')
        for x in range(-3, 4):
            for z in range(-2, 3): d.set(x, 4 if abs(z) < 2 else 3, z, 'magenta_wool' if (x + z) % 2 else 'white_wool') if abs(z) < 2 or abs(x) < 3 else None
        for x in (-1, 0, 1): d.set(x, 1, 1, sb('purpur_block', 'top')); d.set(x, 1, -1, ['amethyst_block', 'barrel[facing=up,open=false]', 'quartz_block'][x + 1])
        d.set(0, 3, 0, lamp(True, True))
    add('t_stall', 1, stall); return L


SHOTS = {'air': ((0, 1100, 1500), (0, 60, 80), 54), 'south': ((130, 300, 1330), (0, 230, 200), 60), 'gate': ((40, 112, 1090), (0, 130, 900), 70), 'street': ((-30, 100, 560), (0, 130, 300), 74), 'canal': ((60, 130, 800), (-140, 90, 640), 72), 'lane': ((-248, 101, 620), (-180, 108, 640), 76), 'bay': ((1050, 260, 420), (780, 90, 130), 62), 'over': ((420, 420, 760), (0, 220, 0), 60), 'academy': ((-60, 260, -330), (-250, 160, -540), 64), 'court': ((400, 210, 40), (560, 120, -110), 64), 'pearl': ((-350, 160, 300), (-450, 110, 180), 66), 'under': ((330, -60, 60), (120, -40, -262), 60), 'works': ((420, 180, 470), (530, 130, 330), 66), 'market': ((-300, 170, 300), (-420, 100, 170), 66)}


if __name__ == '__main__':
    import time
    t = time.time(); c = build(); print('built', round(time.time() - t, 1), 's', len(c.cols), 'columns', len(c.pal), 'blocks', len(c.places), 'places'); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    if sys.argv[1] == 'look':
        for mood in ('end', 'end-'):
            names = [n for n in sys.argv[2].split(',') if (n in ('air', 'over')) == (mood == 'end-')]
            if names: raw = S + 'tm%s.raw' % mood; c.raw(raw, table()); look(raw, [(S + 'tm_%s.png' % n, *SHOTS[n][:2], SHOTS[n][2], (1500, 940), 3) for n in names], mood); os.remove(raw)
    if sys.argv[1] == 'pack': print(c.pack(sys.argv[2]))
    print(round(time.time() - t, 1), 's')
