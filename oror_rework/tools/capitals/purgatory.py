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
    c.level = sum(i.astype(np.int32) for i in inside); c.free = c.level > 0; river(c); avenues(c); walls(c, P); return c, P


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
        c.band(axis if axis == 'x' else 'z', at, half, lo, hi, tabs, {0: G0}); box = rect(c, at - half, lo, at + half, hi) if axis == 'z' else rect(c, lo, at - half, hi, at + half); c.free[box] = False


def walls(c, P):
    for k, (w, W) in enumerate(zip(P['walls'], WALL)):
        g = G0 + STEP * (k - 1) if k else G0; tab = [[(lambda R: [(-6, 0, W['base']), *R] if R or a <= 8 else None)(wall_column(W, a, b)) for b in range(W['p'])] for a in range(-8, 11)]
        z, x = c.stroke(w, tab, -8, h=g, closed=True, signed=True, kind=3); c.free[z, x] = False


SHOTS = {
    'air': ((0, 1180, 1500), (0, 150, 120), 50), 'south': ((120, 330, 1330), (0, 200, 500), 58), 'gate': ((34, 178, 1140), (0, 200, 700), 66), 'east': ((1180, 420, 560), (500, 170, 0), 56), 'wall': ((110, 190, 1090), (-60, 185, 1010), 62), 'river': ((210, 196, 470), (-60, 176, 380), 62), 'street': ((14, 173, 900), (0, 184, 600), 70),
}


def picture(c, names, out, size=(1500, 940), spp=3, mood='hell', region=None):
    raw = out + '.raw'; c.raw(raw, table()); look(raw, [(out + '_' + n + '.png', *SHOTS[n][:2], SHOTS[n][2], size, spp) for n in names], mood, region); os.remove(raw)


if __name__ == '__main__':
    import time
    t = time.time(); c, P = build(); print('built', round(time.time() - t, 1), 's', len(c.cols), 'columns', len(c.pal), 'blocks')
    S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    if sys.argv[1] == 'look': picture(c, sys.argv[2].split(','), S + 'pg', mood='hell-' if 'air' in sys.argv[2] else 'hell'); print(round(time.time() - t, 1), 's')
    if sys.argv[1] == 'pack': print(c.pack(sys.argv[2]), round(time.time() - t, 1), 's')
