"""The Great Purgatory Kingdom built up (metro.City): terraces, walls, avenues, the river of fire. The buildings are in purgatory_build.py.

purgatory.py look [name,...]: pictures; purgatory.py pack: writes the game's file."""
import math
import os
import sys

import numpy as np

import land
import purgatory_plan as PP
from metro import VOID, City, look, table
from raster import Lots, rect

G0, STEP = PP.GROUND, PP.STEP
# what the walls are made of, from the plain outermost to the seventh: base, body, rib, panel, trim, band, light, walk, how high, panel's period
WALL = [
    dict(base='blackstone', body='polished_blackstone_bricks', rib='polished_basalt[axis=y]', back='cracked_polished_blackstone_bricks', trim='polished_blackstone', band='waxed_oxidized_cut_copper', light='magma_block', walk='polished_blackstone', h=46, p=16),
    dict(base='polished_blackstone', body='nether_bricks', rib='red_nether_bricks', back='cracked_nether_bricks', trim='polished_blackstone_bricks', band='waxed_cut_copper', light='shroomlight', walk='nether_bricks', h=28, p=14),
    dict(base='deepslate_bricks', body='polished_blackstone_bricks', rib='deepslate_tiles', back='red_nether_bricks', trim='polished_deepslate', band='waxed_cut_copper', light='shroomlight', walk='deepslate_tiles', h=30, p=16),
    dict(base='polished_basalt[axis=y]', body='smooth_basalt', rib='polished_blackstone_bricks', back='nether_bricks', trim='polished_blackstone', band='waxed_exposed_cut_copper', light='shroomlight', walk='smooth_basalt', h=32, p=18),
    dict(base='polished_blackstone', body='red_nether_bricks', rib='polished_blackstone_bricks', back='nether_bricks', trim='chiseled_polished_blackstone', band='gold_block', light='shroomlight', walk='polished_blackstone_bricks', h=34, p=16),
    dict(base='polished_blackstone', body='polished_blackstone_bricks', rib='gilded_blackstone', back='crimson_planks', trim='polished_blackstone', band='gold_block', light='ochre_froglight[axis=y]', walk='polished_blackstone', h=38, p=16),
    dict(base='polished_blackstone', body='polished_blackstone', rib='gold_block', back='red_nether_bricks', trim='polished_blackstone_bricks', band='gold_block', light='ochre_froglight[axis=y]', walk='polished_blackstone_bricks', h=52, p=20),
]


def wall_column(w, d, u):
    """The wall's column d blocks from its middle line (outward positive), u along its pattern: runs counted from the ground before it."""
    h, p = w['h'], w['p']; rib = u in (0, 1); mid = p / 2 + .5; q = abs(u + .5 - mid - .5); arch = u > 2 and u < p - 0 and q < p / 2 - 2.2; top = int(h - 9 - max(0, q - 1.5) ** 1.55 * .85); merl = u % 4 < 2; out = []
    add = lambda a, b, s: out.append((a, b, s))
    if d >= 9:                                                           # the foot, and what hangs out over it
        if d == 9: add(1, 3 if rib else 2, w['base']); add(h - 2, h - 2, w['trim']) if u % 2 == 0 else None; add(h - 1, h, w['trim']); add(h + 1, h + 2, w['body']); add(h + 3, h + 4, w['trim']) if merl else None
        if d == 10: add(1, 1, w['base'])
        return out
    if d == 8:
        if rib: add(1, h - 1, w['rib']); add(1, 3, w['base'])
        else: add(1, 4, w['base']); add(h - 7, h - 4, w['body']) if not arch else add(h - 5, h - 4, w['body']); add(h - 3, h - 3, w['band'])
        add(h - 2, h, w['trim']); return out
    if d == 7:
        if arch: add(1, 5, w['base']); add(6, 6, w['trim']); add(top + 1, h, w['body']); add(top + 1, top + 1, w['trim'])
        else: add(1, h, w['body']); add(1, 4, w['base'])
        return out
    if d == 6:
        add(1, h, w['back'] if arch else w['body'])
        if arch and q < 1.2: add(9, 11, w['light']); add(17, top - 4, w['light']) if top > 26 else None
        return out
    if -6 <= d <= 5:
        add(1, h - 1, 'blackstone'); add(h, h, w['walk'] if d not in (-6, 5) else w['trim'])
        if d in (0, 1) and u % 8 == 4: add(h, h, w['band'])
        if -3 <= d <= 2: add(7, 7, w['walk']); add(8, 11, 'air'); add(12, 12, w['trim']); add(12, 12, w['light']) if u == p // 2 and d in (-1, 0) else None
        return out
    if d == -7: add(1, h, w['body']); return out
    if d == -8:
        if rib: add(1, h, w['rib'])
        else: add(h - 3, h - 3, w['band']); add(h - 2, h, w['trim'])
        add(h + 1, h + 1, w['trim']); return out
    return out


S = [('blackstone', 'polished_blackstone'), ('polished_blackstone_bricks', 'blackstone'), ('smooth_basalt', 'polished_basalt[axis=x]'), ('nether_bricks', 'polished_blackstone_bricks'), ('polished_blackstone_bricks', 'polished_blackstone'), ('deepslate_tiles', 'polished_deepslate'), ('polished_blackstone', 'gilded_blackstone')]
UNDER = [(-3, -1, 'blackstone')]
RIVER = [(940, -1010), (905, -760), (800, -440), (560, -168), (380, -96), (282, 40), (268, 330), (180, 392), (-150, 390), (-250, 330), (-262, 372), (-330, 470), (-560, 640), (-720, 820), (-860, 1000)]


def build(quarters=True):
    P = PP.plan(); c = City('purgatory', PP.HALF, -64, 736, 'blackstone'); c.wild(land.purgatory, land.PURGATORY)
    # the terraces: great slabs, a joint every ninth block, another stone on each step
    inside = [c.poly(w, G0 + STEP * k, 9 if k < 5 else 7, [*UNDER, (0, 0, a)], [*UNDER, (0, 0, b)]) for k, (w, (a, b)) in enumerate(zip(P['walls'], S))]
    c.level = sum(i.astype(np.int32) for i in inside); c.free = c.level > 0; river(c); avenues(c); walls(c, P); gates(c, P); houses(c, P) if quarters else None; marks(c); return c, P


def marks(c):
    """What the game has to know by name: where one arrives and leaves, where the great ones fight, what the quarters are called."""
    import gates3
    h = lambda x, z: int(c.H[z + c.half, x + c.half]); c.draw('door', gates3.purgatory())
    c.marks.update(arrive=[0, G0 + 1, 1086], leave=[0, G0 + 1, 1120], mage=[396, h(396, -330) + 1, -330, 88, 68, 80], general=[-470, h(-470, -300) + 1, -300, 76, 64, 60], king=[0, G0 + STEP * 6 + 15, 0, 118, 118, 90],
                   quarters=[[n, x - w, z - d, x + w, z + d] for x, z, w, d, _, n in PP.QUARTERS.values()] + [['黄金王宮', -150, -150, 150, 290], ['黄金門・南交易駅', -60, 960, 60, 1080]])


def river(c):
    """The river of fire: from the sea in the north-east by the harbour, about the palace's foot, past the forges and out in the south-west; it lies four blocks under its banks, and at each wall it falls a step or climbs one by a lock."""
    from scipy.interpolate import splev, splprep
    t, _ = splprep(np.array(RIVER, float).T, s=0, k=3); pts = np.array(splev(np.linspace(0, 1, 90), t)).T; c.river = pts
    lamp = lambda i: [(1, 1, 'polished_blackstone_brick_wall')] if i % 8 else [(1, 2, 'polished_blackstone'), (3, 3, 'shroomlight')]
    quay = [[[(-12, -1, 'polished_blackstone_bricks'), (0, 0, 'polished_blackstone'), *lamp(i)] for i in range(16)]] + [[[*UNDER, (0, 0, 'polished_blackstone_bricks' if (i + q) % 4 else 'waxed_cut_copper')] for i in range(16)] for q in (1, 2)] + [[[*UNDER, (0, 0, 'polished_blackstone')]] * 16]
    z, x = c.stroke(pts, quay, 13, on=[1]); c.free[z, x] = False
    z, x = c.stroke(pts, [[[(-12, -9, 'blackstone'), (-8, -7, 'magma_block'), (-6, -5, 'lava'), (-4, 0, 'air')]]] * 13, 0, kind=2, on=[1]); c.free[z, x] = False


def avenues(c):
    """Four golden avenues from the palace's court out through seven gates each and on over the sea of fire, there and over the river on arches."""
    for name, (axis, at, sg) in PP.AVENUES.items():
        half = 17 if name == 's' else 13; lo, hi = sorted((176 * sg, (PP.HALF - 1) * sg)); tabs = {0: [], 1: [], 2: []}
        for v in range(-half, half + 1):
            rows = {k: [] for k in tabs}; d = abs(v)
            for s in range(48):
                dia = abs((s + 6) % 12 - 6) + d; t = 'polished_blackstone_bricks'
                for m, q in ((d >= half - 5, 'smooth_basalt'), (d >= half - 5 and (s % 6 == 0 or d == half - 2), 'polished_blackstone'), (d == half - 6, 'gold_block'), (d == half, 'polished_blackstone'), (dia == 5, 'gold_block'), (dia < 5, 'red_nether_bricks'), (dia <= 1, 'gilded_blackstone'), (5 < d < half - 6 and s % 12 == 0, 'chiseled_polished_blackstone')):
                    if m: t = q
                i = s % 24; arch = int(round(math.sqrt(max(0, 10.2 ** 2 - (i - 12) ** 2)))) if abs(i - 12) <= 10 else 0; rail = [(1, 1, 'polished_blackstone_brick_wall' if s % 8 else 'polished_blackstone')] + ([(2, 2, 'gold_block'), (3, 3, 'shroomlight')] if s % 8 == 0 else []) if d == half else []
                rows[1].append([(-5, -1, 'polished_blackstone_bricks'), (0, 0, t)]); rows[2].append([(-12, -9, 'blackstone'), (-8, -7, 'magma_block'), (-6, -5, 'lava'), (-4, -3, 'air'), (-2, -1, 'polished_blackstone_bricks'), (0, 0, t), *rail])
                rows[0].append(([(-34, -14, 'blackstone'), (-14, -13, 'lava'), (-12, -13 + arch, 'air'), (-12 + arch, -1, 'polished_blackstone_bricks')] if arch else [(-34, -1, 'polished_blackstone_bricks')]) + [(0, 0, t), *rail])
            for k in tabs: tabs[k].append(rows[k])
        c.band(axis if axis == 'x' else 'z', at, half, lo, hi, tabs, {0: G0}, kind=4); box = rect(c, at - half, lo, at + half, hi) if axis == 'z' else rect(c, lo, at - half, hi, at + half); c.free[box] = False


def walls(c, P):
    for k, (w, W) in enumerate(zip(P['walls'], WALL)):
        g = G0 + STEP * (k - 1) if k else G0; tab = [[(lambda R: [(-6, 0, W['base']), *R] if R or a <= 8 else None)(wall_column(W, a, b)) for b in range(W['p'])] for a in range(-8, 11)]
        z, x = c.stroke(w, tab, -8, h=g, closed=True, signed=True, kind=3, on=[0, 1, 4]); c.free[z, x] = False
        rise = STEP if k else 0; tab = [[watergate(W, a, b, rise) for b in range(8)] for a in range(-8, 11)]; z, x = c.stroke(w, tab, -8, h=g, closed=True, signed=True, kind=3, on=[2]); c.free[z, x] = False


def watergate(W, d, u, rise):
    """Where the river goes under a wall: arches between piers that stand in the fire, a grille in each, and behind it the fall from the step above."""
    h = W['h']; q = min(u, 8 - u); top = [None, 4, 6, 8, 9][q] if q else None; up = d <= -4; lava = (-6, rise - 5 if up else -5, 'lava'); body = wall_column(W, 9 if d >= 9 else d, 5)
    if d >= 9: return [r for r in body if r[0] > 9] and [(-12, -9, 'blackstone'), (-8, -7, 'magma_block'), (-6, -5, 'lava'), (-4, 12, 'air'), *[r for r in body if r[0] > 9]]
    if q == 0: return [(-12, h - 1, W['base']), (h, h, W['walk']), *[r for r in body if r[1] >= h - 7]]
    return [(-12, -9, 'blackstone'), (-8, -7, 'magma_block'), lava, (lava[1] + 1, top + (rise if up else 0), 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]' if d == 3 and u % 2 == 0 else 'air'), (top + 1 + (rise if up else 0), h - 1, W['body']), (top + 1 + (rise if up else 0), top + 1 + (rise if up else 0), W['trim']), (h, h, W['walk']), *[r for r in body if r[0] >= h - 7]]


GATES = [(86, 65, 17, 11, 26), (74, 50, 15, 9, 21), (72, 52, 15, 9, 22), (76, 56, 15, 9, 23), (78, 58, 16, 9, 24), (80, 62, 16, 10, 25), (90, 78, 18, 11, 30)]


def gates(c, P):
    """Seven gates on each of the four avenues; towers on the walls' corners and along them."""
    import purgatory_parts as PA
    turn = dict(s=0, w=1, n=2, e=3); taken = []
    for k, (w, W, G) in enumerate(zip(P['walls'], WALL, GATES)):
        g = G0 + STEP * (k - 1) if k else G0; c.draw('gate%d' % k, PA.gate(W, *G, step=STEP if k else 0, way=k)); at = []
        for a, v in P['gates'][k].items():
            axis, line, _ = PP.AVENUES[a]; x, z = (line, v) if axis == 'z' else (v, line); c.stand('gate%d' % k, x, g, z, turn[a]); at.append((x, z)); x0, z0, x1, z1 = c.ground('gate%d' % k, x, z, turn[a]); c.free[rect(c, x0 - 3, z0 - 3, x1 + 3, z1 + 3)] = False
        kind, r, hi = [('oct', 13, 64), ('disc', 9, 42), ('square', 9, 44), ('oct', 10, 46), ('square', 10, 50), ('disc', 11, 54), ('oct', 12, 74)][k]; c.draw('tower%d' % k, PA.tower(W, kind, r, hi)); kind, r, hi = [('square', 8, 54), ('square', 7, 36), ('disc', 7, 37), ('square', 8, 39), ('oct', 8, 42), ('square', 8, 46), ('disc', 9, 62)][k]; c.draw('turret%d' % k, PA.tower(W, kind, r, hi)); n = len(w)
        for i in range(n):
            a, b, e = w[i - 1], w[i], w[(i + 1) % n]; u, v = b - a, e - b; bend = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], float(u @ v)))); x, z = int(b[0]), int(b[1])
            if any(abs(x - p) < 62 and abs(z - q) < 62 for p, q in at) or c.kind[z + c.half, x + c.half] == 2 or (c.kind[z - 14 + c.half:z + 15 + c.half, x - 14 + c.half:x + 15 + c.half] == 2).any() or any(math.hypot(x - p, z - q) < 58 for p, q, _ in taken if _ == k): continue
            name = ('tower%d' if bend > 24 or k in (0, 6) and i % 3 == 0 else 'turret%d') % k; c.stand(name, x, g, z); taken.append((x, z, k)); x0, z0, x1, z1 = c.ground(name, x, z); c.free[rect(c, x0 - 1, z0 - 1, x1 + 1, z1 + 1)] = False


def houses(c, P):
    """The streets of every quarter, the houses along them and what stands between."""
    import purgatory_houses as PH
    from kit3 import D, lamp, sb, st
    from town3 import Town, paving
    T = Town(c, 5); top = lambda s, *more: [(-2, -1, 'blackstone'), (0, 0, s), *more]
    ROAD = {
        'market': paving(4, 12, lambda d, u: top('gold_block' if d == 4 and u % 6 == 0 else 'polished_blackstone' if d == 4 else 'red_nether_bricks' if d + abs(u - 6) == 4 else 'polished_blackstone_bricks')),
        'forge': paving(5, 8, lambda d, u: top('polished_basalt[axis=y]' if d == 5 else 'waxed_cut_copper' if d == 2 else 'polished_deepslate' if (u + d) % 4 else 'deepslate_tiles')),
        'alchemy': paving(4, 10, lambda d, u: top('waxed_oxidized_cut_copper' if d == 4 else 'verdant_froglight[axis=y]' if d == 0 and u == 5 else 'deepslate_tiles' if (d + u) % 2 else 'polished_deepslate')),
        'farms': paving(3, 9, lambda d, u: top('stripped_crimson_hyphae[axis=x]' if d == 3 else 'packed_mud' if (d * 3 + u) % 4 else 'coarse_dirt')),
        'camp': paving(5, 10, lambda d, u: top('red_nether_bricks' if d == 5 and u % 5 < 3 else 'polished_blackstone' if d == 5 else 'deepslate_bricks' if u % 10 in (0, 1) else 'deepslate_tiles')),
        'harbour': paving(4, 8, lambda d, u: top('waxed_oxidized_cut_copper' if d == 4 and u % 4 == 0 else 'polished_basalt[axis=y]' if d == 4 else 'smooth_basalt' if (d + u) % 3 else 'polished_blackstone_bricks')),
        'homes': paving(3, 8, lambda d, u: top('polished_blackstone' if d == 3 else 'nether_bricks' if d == 0 or u % 8 == 0 else 'polished_blackstone_bricks')),
        'embassy': paving(4, 10, lambda d, u: top('quartz_bricks' if d == 4 else 'gold_block' if d == 0 and u % 5 == 0 else 'polished_deepslate')),
        'stores': paving(4, 8, lambda d, u: top('polished_blackstone' if d == 4 else 'polished_blackstone_bricks' if (d + u) % 4 else 'chiseled_polished_blackstone'))}
    KIT = {                                                              # width, depth, storeys, roof, the rest
        'market': [(17, 13, 3, 'vault', dict(arcade=True, bow=True)), (21, 15, 4, 'step', dict(arcade=True)), (13, 13, 3, 'flat', dict(arcade=True)), (11, 11, 4, 'hip', dict(bow=True)), (15, 13, 5, 'step', dict(bow=True)), (23, 15, 3, 'vault', dict(arcade=True))],
        'forge': [(19, 15, 2, 'stack', dict(chimney=2)), (15, 13, 3, 'stack', dict(chimney=1)), (23, 17, 2, 'vault', dict(chimney=2, high=6)), (13, 13, 3, 'flat', dict(chimney=1)), (17, 13, 2, 'hip', dict(chimney=2))],
        'alchemy': [(15, 13, 4, 'hip', dict(bow=True)), (13, 13, 5, 'step', {}), (19, 13, 3, 'vault', dict(bow=True)), (11, 11, 6, 'hip', {}), (17, 15, 3, 'flat', dict(bow=True))],
        'farms': [(17, 13, 2, 'vault', {}), (13, 11, 2, 'hip', {}), (21, 13, 2, 'vault', dict(high=6)), (11, 9, 2, 'hip', {})],
        'camp': [(23, 11, 2, 'step', dict(chimney=2)), (27, 11, 2, 'flat', {}), (17, 13, 3, 'flat', {}), (13, 13, 4, 'step', {})],
        'harbour': [(19, 13, 3, 'vault', dict(arcade=True)), (23, 15, 2, 'vault', dict(high=7)), (13, 11, 3, 'hip', dict(bow=True)), (15, 13, 4, 'step', dict(bow=True))],
        'homes': [(13, 11, 3, 'vault', {}), (11, 11, 2, 'hip', {}), (15, 13, 3, 'flat', dict(bow=True)), (9, 11, 3, 'hip', {}), (11, 9, 2, 'vault', {}), (13, 13, 4, 'step', {}), (9, 9, 2, 'flat', {}), (17, 13, 3, 'vault', dict(bow=True)), (19, 13, 4, 'flat', {})],
        'embassy': [(15, 13, 3, 'hip', dict(bow=True)), (19, 15, 3, 'step', dict(bow=True)), (13, 13, 4, 'hip', {})]}
    KIT['stores'] = KIT['camp']; names = {}
    for q, L in KIT.items():
        if q == 'stores': names[q] = names['camp']; continue
        names[q] = []
        for i, (w, l, f, roof, k) in enumerate(L):
            for v in range(2 if q == 'homes' or w < 16 else 1): n = '%s%d%s' % (q, i, 'ab'[v]); c.draw(n, PH.house(q, w, l, f, roof, 11 * i + v * 101 + 3, **k)); names[q].append((n, 3 if w < 16 else 2))
    SITE = {q: (x - w, z - d, x + w, z + d) for q, (x, z, w, d, *_) in PP.QUARTERS.items()}
    landmarks(c, T, SITE)
    pitch = dict(market=(58, 44), forge=(62, 46), alchemy=(56, 42), farms=(70, 60), camp=(76, 44), harbour=(62, 44), stores=(66, 42), embassy=(56, 40))
    for q, box in SITE.items(): T.grid(box, *pitch[q], (len(ROAD[q]) - 1) // 2, ROAD[q], q)
    n = PP.HALF - 150
    for k in range(-26, 27): T.grid((-n, k * 40 - 20, n, k * 40 + 19), 57, 40, 3, ROAD['homes'], 'homes', least=26, jitter=0) if False else None
    T.grid((-n, -n, n, n), 54, 38, 3, ROAD['homes'], 'homes', least=26, jitter=6); T.line(names)
    small = yards(c); T.infill(small, (-n, -n, n, n), 7, margin=3); print('houses', sum(v for k, v in T.count.items()), 'kinds', len(T.count)); return T


def landmarks(c, T, SITE):
    import purgatory_palace as PL
    import purgatory_sites as PS
    from vol3 import stand
    PL.build(c, 0, G0 + STEP * 6, 0); T.lots.take(-162, -162, 324, 324); T.lots.take(-36, 120, 72, 200)

    def big(name, f, x, z, margin=6, turn=0):
        v = f(); y = T.height(x, z); stand(c, name, v, x, y, z, (turn,)); T.lots.take(x + v.x0 - margin, z + v.z0 - margin, v.w + 2 * margin, v.d + 2 * margin)
    sq = [(60, 545), (150, 545), (150, 635), (60, 635)]; g = T.height(105, 590); c.poly(sq, g, 5, [*UNDER, (0, 0, 'polished_blackstone_bricks')], [*UNDER, (0, 0, 'gold_block')], kind=5); T.lots.free[rect(c, 58, 543, 152, 637)] = False
    big('altar', PS.altar, 105, 590, 0); big('bazaar', PS.bazaar, -106, 590); big('foundry', PS.foundry, -450, 140); big('crucibles', PS.crucibles, 396, -330); big('retort', PS.retort, 544, -262); big('drill', PS.drill, -470, -300); big('healing', PS.healing, -100, -590); big('envoys', PS.envoys, -100, -332)
    for i in range(3): c.draw('field%d' % i, PS.field(i))
    s = PS.silo(); n = 0
    for z in (300, 345, 420, 465):
        for x in (350, 392, 434, 520, 562): T.put('field%d' % (n % 3), x, None, z, 2 if n % 2 else 0, 2); n += 1
    for i, (x, z) in enumerate(((604, 300), (604, 325), (604, 350), (604, 420), (604, 445), (20, -540), (20, -565), (20, -590))): stand(c, 'silo', s, x, T.height(x, z), z, (0,)) if i == 0 else c.stand('silo.0.0.0', x + s.x0, T.height(x, z) + s.y0, z + s.z0, 0) if False else stand(c, 'silo', s, x, T.height(x, z), z, (0,)); T.lots.take(x - 11, z - 11, 23, 23)
    # the harbour: a basin off the river, piers, barges, cranes, the light
    g = T.height(700, 60); basin = [(566, -96), (820, -96), (820, -6), (566, -6)]; c.poly(basin, g, 0, [(-12, -9, 'blackstone'), (-8, -7, 'magma_block'), (-6, -5, 'lava'), (-4, 0, 'air')], None, kind=2); T.lots.free[rect(c, 560, -102, 826, 0)] = False
    kerb = [[[*UNDER, (0, 0, 'waxed_oxidized_cut_copper' if d == 0 else 'polished_basalt[axis=y]' if (u + d) % 4 else 'polished_blackstone'), *([(1, 1, 'polished_blackstone'), (2, 2, 'shroomlight')] if d == 0 and u % 12 == 0 else [])] for u in range(12)] for d in range(9)]; zz, xx = c.stroke(basin, kerb, 0, closed=True, signed=True, kind=5, on=[1]); T.lots.free[zz, xx] = False
    for i, x in enumerate((612, 664, 716, 768)):                        # piers
        c.poly([(x - 4, -96), (x + 5, -96), (x + 5, -34), (x - 4, -34)], g, 4, [(-12, -5, 'polished_blackstone'), (-4, -1, 'air'), (0, 0, 'crimson_planks')], [(-12, -5, 'polished_blackstone'), (-4, -2, 'air'), (-1, 0, 'stripped_crimson_stem[axis=z]')], kind=5)
    c.draw('barge', PS.barge()); c.draw('crane', PS.crane()); [c.stand('barge', x, g + 1, z, t) for x, z, t in ((590, -62, 0), (638, -60, 2), (690, -66, 0), (742, -58, 0), (794, -64, 2), (640, -20, 1), (730, -20, 3))]; [T.put('crane', x, None, z, t, 1) for x, z, t in ((612, 14, 2), (690, 14, 2), (768, 14, 2))]
    p = PS.port(); stand(c, 'port', p, 842, T.height(842, 24), 24, (0,)); T.lots.take(826, 8, 33, 33)


def yards(c):
    """What stands between the houses: a brazier, a stall, a well of fire with its grille, crates, a fungus in its bed, a lamp."""
    from kit3 import D, lamp, sb, st, wl, trap
    L = []; F = 'fire[age=0,east=false,north=false,south=false,up=false,west=false]'

    def add(n, w, f): d = D(); f(d); c.draw(n, d.done()); L.append((n, w))
    add('y_lamp', 5, lambda d: (d.set(0, 1, 0, 'polished_blackstone'), d.box(0, 2, 0, 0, 4, 0, 'polished_blackstone_wall'), d.set(0, 5, 0, 'polished_blackstone'), [(d.set(a, 5, b, 'crimson_fence'), d.set(a, 4, b, lamp(True))) for a, b in ((1, 0), (-1, 0))]))
    add('y_fire', 3, lambda d: (d.box(-1, 0, -1, 1, 0, 1, 'polished_blackstone'), d.box(-1, 1, -1, 1, 1, 1, 'polished_blackstone_bricks'), [d.set(a, 1, b, st('polished_blackstone_bricks', f)) for f, a, b in (('south', 0, -1), ('north', 0, 1), ('east', -1, 0), ('west', 1, 0))], d.set(0, 1, 0, 'netherrack'), d.set(0, 2, 0, F), [d.box(a, 2, b, a, 3, b, 'polished_blackstone_wall') for a in (-1, 1) for b in (-1, 1)], d.box(-1, 4, -1, 1, 4, 1, sb('nether_bricks')), d.set(0, 4, 0, 'waxed_cut_copper')))
    for n, a, b in (('y_stall1', 'red_wool', 'yellow_wool'), ('y_stall2', 'orange_wool', 'black_wool')):
        def stall(d, a=a, b=b):
            for x in (-2, 2): d.box(x, 1, -1, x, 3, -1, 'crimson_fence'); d.box(x, 1, 1, x, 2, 1, 'crimson_fence')
            for x in range(-2, 3): d.set(x, 4, -1, a if x % 2 else b); d.set(x, 4, 0, a if x % 2 else b); d.set(x, 3, 1, a if x % 2 else b); d.set(x, 1, 1, sb('crimson_planks', 'top')) if abs(x) < 2 else None; d.set(x, 1, -2, ['barrel[facing=up,open=false]', 'raw_gold_block', 'nether_wart_block', 'crimson_stem[axis=y]', 'barrel[facing=south,open=false]'][x + 2])
            d.set(0, 3, 0, lamp(True))
        add(n, 2, stall)
    add('y_crates', 4, lambda d: (d.set(0, 1, 0, 'barrel[facing=up,open=false]'), d.set(1, 1, 0, 'crimson_stem[axis=x]'), d.set(0, 1, 1, 'barrel[facing=south,open=false]'), d.set(0, 2, 0, 'crimson_stem[axis=z]'), d.set(1, 1, 1, 'raw_copper_block')))
    def bed(d, n='crimson'):
        for x in range(-2, 3):
            for z in range(-2, 3): e = max(abs(x), abs(z)) == 2; d.set(x, 1, z, 'polished_blackstone' if e and (abs(x) == abs(z)) else sb('polished_blackstone', 'top') if e else n + '_nylium'); d.set(x, 2, z, n + '_roots') if not e and (x or z) and (x + z) % 2 else None
        d.box(0, 2, 0, 0, 7, 0, n + '_stem[axis=y]'); w = 'nether_wart_block' if n == 'crimson' else 'warped_wart_block'
        for y, r in ((5, 2), (6, 2), (7, 2), (8, 1)):
            for x in range(-r, r + 1):
                for z in range(-r, r + 1):
                    if (x or z) and not (abs(x) == r and abs(z) == r and r > 1) and (y > 5 or max(abs(x), abs(z)) == 2): d.set(x, y, z, 'shroomlight' if (x * 3 + z * 5 + y) % 9 == 0 else w)
        d.set(0, 8, 0, w)
    add('y_fungus', 2, bed)
    def well(d):
        for x in range(-2, 3):
            for z in range(-2, 3): e = max(abs(x), abs(z)) == 2; d.set(x, 0, z, 'polished_blackstone'); d.set(x, 1, z, 'polished_blackstone_brick_wall' if e else 'magma_block' if x == z == 0 else 'polished_blackstone'); d.set(x, 2, z, 'iron_bars') if not e and (x or z) else None
        for x in (-2, 2):
            for z in (-2, 2): d.box(x, 1, z, x, 3, z, 'polished_basalt[axis=y]'); d.set(x, 4, z, lamp())
    add('y_well', 1, well); return L


SHOTS = {
    'palace': ((250, 420, 700), (0, 290, 60), 60), 'over': ((520, 560, 900), (-20, 200, 60), 58), 'court': ((40, 214, 420), (0, 300, 100), 70), 'port': ((860, 250, 130), (680, 172, -50), 66), 'forge': ((-330, 270, 330), (-460, 205, 130), 64), 'camp': ((-330, 290, -120), (-480, 200, -310), 62), 'alchemy': ((620, 330, -120), (430, 230, -320), 60), 'farms': ((640, 250, 520), (460, 185, 380), 62), 'gold': ((205, 236, 680), (0, 195, 590), 70), 'healing': ((40, 270, -470), (-80, 195, -590), 62),
    'air': ((0, 1180, 1500), (0, 150, 120), 50), 'south': ((120, 330, 1330), (0, 200, 500), 58), 'gate': ((34, 178, 1140), (0, 200, 700), 66), 'east': ((1180, 420, 560), (500, 170, 0), 56), 'wall': ((110, 190, 1090), (-60, 185, 1010), 62), 'homes': ((-262, 196, 760), (-330, 184, 690), 66), 'market': ((60, 196, 690), (0, 184, 590), 70), 'river': ((210, 196, 470), (-60, 176, 380), 62), 'street': ((14, 173, 900), (0, 184, 600), 70),
}


def picture(c, names, out, size=(1500, 940), spp=3, mood='hell', region=None):
    raw = out + '.raw'; c.raw(raw, table()); look(raw, [(out + '_' + n + '.png', *SHOTS[n][:2], SHOTS[n][2], size, spp) for n in names], mood, region); os.remove(raw)


if __name__ == '__main__':
    import time
    t = time.time(); c, P = build(); print('built', round(time.time() - t, 1), 's', len(c.cols), 'columns', len(c.pal), 'blocks')
    S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    if sys.argv[1] == 'look': picture(c, sys.argv[2].split(','), S + 'pg', mood='hell-' if 'air' in sys.argv[2] else 'hell'); print(round(time.time() - t, 1), 's')
    if sys.argv[1] == 'pack': print(c.pack(sys.argv[2]), round(time.time() - t, 1), 's')
