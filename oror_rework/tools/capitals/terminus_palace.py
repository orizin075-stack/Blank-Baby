"""The Palace of the End (A1-5): a white lily three hundred blocks across at its foot, whose cup opens three hundred and twenty blocks above the city.

Three rings of petals stand about the stem, each higher than the one outside it; between them lie the courts and the halls where the king receives. The stem narrows, then opens like a trumpet into a floor three hundred and forty
across at Y 420: there the king fights, two hundred and forty blocks of open height over it, held in by sixteen ribs that lean together to a crystal at Y 660. Weight goes down the ribs, over the cup's rim, along the trumpet's
ribs into the stem. Four shafts of rising water lead up inside it and four down."""
import math

import numpy as np

from kit3 import D, sb, st
from vol3 import Vol, stand

W, PILLAR, VIO, RIB, OB, CRY, LIGHT, AME = 'smooth_quartz', 'quartz_pillar[axis=y]', 'purpur_block', 'purpur_pillar[axis=y]', 'obsidian', 'crying_obsidian', 'pearlescent_froglight[axis=y]', 'amethyst_block'
TOP = 324                                    # the king's floor over the ground (96 + 324 = 420)


def stem(y):
    """How wide the stem is at a height."""
    if y < 90: return 46 - 14 * (y / 90) ** .8
    if y < 190: return 32 - 5 * math.sin((y - 90) / 100 * math.pi / 2)
    return 27 + 143 * ((y - 190) / (TOP - 190)) ** 2.7


def cage(y):
    t = (y - TOP) / 240; return 168 * (1 - t ** 2.4) ** .75 + 7 * math.sin(t * math.pi) + 2


def palace():
    V = Vol(0, -3, 0, 178, 590, 178); x, z, r, a = V.x, V.z, V.r, V.t; two = 2 * math.pi
    star = r / (1 + .045 * np.cos(8 * a))
    for y in range(-3, 13):                                             # the foot: twelve steps up, all round
        q = 146 - max(0, y) * 1.0; V.lay(y, star <= q, OB if y < 1 else W); V.lay(y, (star <= q) & (star > q - 1.1), VIO if y % 4 == 0 else W); V.lay(y, (star <= q) & (star > q - 1) & (np.abs((a / two * 64) % 1 - .5) < .1), LIGHT) if y in (4, 8) else None
    n = np.floor(a / two * 32 + .5); V.lay(12, star <= 134, 'end_stone_bricks'); V.lay(12, (star <= 134) & (np.floor(r / 9) % 2 == 0), W); V.lay(12, (star <= 134) & (np.abs((a / two * 32 + .5) % 1 - .5) * r * two / 32 < .8), VIO); V.lay(12, (star <= 134) & (np.abs(r % 18 - 9) < .7), VIO)
    # three rings of petals
    for ring, (N, off, r0, r1, h, th) in enumerate(((16, 0, 112, 137, 74, 2.6), (16, .5, 84, 108, 128, 2.8), (8, .5, 56, 82, 186, 3.2))):
        g = ((a / two * N + off + .5) % 1 - .5)                         # -.5 .. .5 across one petal
        for y in range(12, 12 + h + 1):
            t = (y - 12) / h; q = r0 + (r1 - r0) * t ** 2.2; wide = .5 * min(1, 1.32 * (1 - t ** 2.6) ** .8); e = np.abs(g) / max(wide, .02); s = (r <= q + th) & (r > q - .6) & (np.abs(g) <= wide); arc = np.abs(g) * r * two / N; edge = (wide - np.abs(g)) * r * two / N
            V.lay(y, s, W if ring != 1 else 'quartz_bricks'); V.lay(y, s & (edge < 1.6), VIO if ring != 2 else AME); V.lay(y, s & (arc < 1.1), RIB); vein = np.abs((edge - (y - 12) * .55) % 11 - 5.5) < .55; V.lay(y, s & vein & (edge > 1.6) & (arc > 1), PILLAR if ring != 1 else W)
            if t > .12 and t < .82: V.lay(y, s & (np.abs(arc - 5.5 * (1 - t * .6)) < 1.6) & ((y - 12) % 13 > 3) & ((y - 12) % 13 < 11), 'magenta_stained_glass' if ring % 2 == 0 else 'purple_stained_glass')
            if (y - 12) % 13 == 1: V.lay(y, s & (edge < 1.0), LIGHT)
            if y - 12 < 13:                                             # one walks in between and through them
                u = arc < 5 * (1 - max(0, (y - 17) / 8) ** 2) if y < 25 else np.zeros_like(s); V.lay(y, s & u, 'air')
    for r0, r1 in ((112, 86), (84, 58)):                                # the courts' lamps
        rr = (r0 + r1) / 2
        for i in range(0, 9):
            b = i * math.pi / 16 + math.pi / 32
            if b < math.pi / 2: X, Z = round(rr * math.cos(b)), round(rr * math.sin(b)); [V.set(X, y, Z, 'end_stone_brick_wall') for y in range(13, 17)]; V.set(X, 17, Z, LIGHT); V.set(X, 18, Z, 'end_rod[facing=up]')
    # the stem
    for y in range(12, TOP + 1):
        q = stem(y); q2 = stem(y - 1); th = max(3.0, q - q2 + 2.2); s = (r <= q) & (r > q - th); N = 16; k = np.abs((a / two * N + .5) % 1 - .5) * r * two / N; V.lay(y, r <= q - th, 'air') if y < TOP - 4 else None; V.lay(y, s, W); V.lay(y, (r <= q + 1.2) & (r > q - th) & (k < 1.3 + max(0, y - 230) * .012), VIO if y < 200 else OB); m = np.abs((a / two * N) % 1 - .5) * r * two / N
        if y < 190: V.lay(y, s & (m < 2.1) & ((y - 12) % 22 > 5) & ((y - 12) % 22 < 19 - m), 'magenta_stained_glass' if (y - 12) % 22 % 5 else LIGHT); V.lay(y, (r <= q + 1.4) & (r > q - th), VIO) if (y - 12) % 22 == 0 and y > 14 else None
        else:
            V.lay(y, s & (np.abs((q * .7) % 14 - 7) < .8), VIO) if y > 230 else None
            V.lay(y, s & (m < 1.6) & (int(q) % 9 < 3), LIGHT) if y > 215 else V.lay(y, s & (m < 1.4), 'purple_stained_glass')
    V.rise(r <= 40, 13, 60, 'air')                                      # the hall where he receives: round, fifty high, eight doors
    for y in range(13, 62): s = (r <= 44) & (r > 40); k = np.abs((a / two * 8 + .5) % 1 - .5) * r * two / 8; hw = 5 * (1 - max(0, (y - 20) / 8) ** 2) if y < 28 else 0; V.lay(y, (r <= stem(y) + 3) & (r > 38) & (k < hw), 'air') if hw > 0 else None
    V.lay(12, r <= 39, W); V.lay(12, (r <= 39) & (np.abs(r - 30) < .8), VIO); V.lay(12, (r <= 30) & (np.floor(r / 3 + a / two * 16) % 2 == 0), 'purple_concrete' if False else 'purpur_block'); V.lay(12, r <= 8, OB); V.lay(12, (r <= 8) & (r > 6.6), AME)
    for y in range(60, 63): V.lay(y, (r <= 41) & (r > 7), W); V.lay(y, (r <= 41) & (r > 7) & (np.abs((a / two * 16 + .5) % 1 - .5) * r * two / 16 < 1), VIO)
    V.lay(60, (r < 40) & (r > 12) & (V.xi % 6 == 0) & (V.zi % 6 == 0), LIGHT)
    for y0 in range(84, 190, 22): V.lay(y0, (r <= stem(y0) - 3) & (r > 11), VIO); V.lay(y0, (r <= stem(y0) - 3) & (r > 11) & (V.xi % 5 == 0) & (V.zi % 5 == 0), LIGHT); V.lay(y0 + 1, (r <= 12) & (r > 11), 'end_stone_brick_wall')
    # the shafts: rising water, and sinking
    for i, b in enumerate((math.pi / 8, 3 * math.pi / 8)):
        X, Z = round(9 * math.cos(b)), round(9 * math.sin(b)); q = np.maximum(np.abs(x - X), np.abs(z - Z)); V.rise((q <= 2) & (q > 1), 12, TOP, 'white_stained_glass'); V.rise(q <= 1, 13, TOP - 1, 'bubble_column[drag=%s]' % ('false' if i == 0 else 'true')); V.lay(12, q <= 1, 'soul_sand' if i == 0 else 'magma_block'); V.lay(TOP, q <= 1, 'water[level=0]')
        for y0 in (12, 62, *range(84, 190, 22)):                        # a way in at each floor
            for y in (y0 + 1, y0 + 2): V.set(X + (0 if i else 2), y, Z + (2 if i else 0), 'oak_wall_sign[facing=%s,waterlogged=false]' % ('south' if i else 'east') if False else 'white_stained_glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]')
    # the king's floor
    f = r <= 170; V.lay(TOP, f & ~((np.maximum(np.abs(x - round(9 * math.cos(math.pi / 8))), np.abs(z - round(9 * math.sin(math.pi / 8)))) <= 1) | (np.maximum(np.abs(x - round(9 * math.cos(3 * math.pi / 8))), np.abs(z - round(9 * math.sin(3 * math.pi / 8)))) <= 1)), W); V.lay(TOP - 1, f & (r > 12), 'end_stone_bricks', 'none'); V.lay(TOP - 1, f & (r > 12) & (r < 160), 'end_stone_bricks')
    for m, s in (((r <= 166) & (np.abs((a / two * 32 + .5) % 1 - .5) * r * two / 32 < .9) & (r > 60), VIO), ((r <= 135.8) & (r > 134.2), VIO), ((r <= 137) & (r > 135.8), LIGHT), ((r < 134) & (r > 60) & (np.floor(a / two * 32) % 2 == 0) & (np.floor(r / 12) % 2 == 0), 'purpur_block'), ((r <= 60) & (r > 58), OB), ((r <= 58) & (r > 40) & (np.floor(a / two * 48 + r / 6) % 2 == 0), AME), ((r <= 40) & (r > 38.4), VIO), ((r <= 24) & (r > 22), VIO), ((r <= 170) & (r > 166), OB)): V.lay(TOP, m, s)
    V.lay(TOP + 1, (r <= 170) & (r > 168.6), VIO); V.lay(TOP + 2, (r <= 170) & (r > 168.6) & (np.floor(a / two * 160) % 2 == 0), W)
    # the cage of ribs
    rib = np.abs((a / two * 16 + .5) % 1 - .5) * r * two / 16
    for y in range(TOP, TOP + 241):
        q, q2 = cage(y), cage(min(TOP + 240, y + 1)); th = max(3.4, abs(q - q2) + 2.6); wide = 2.6 * (1 - (y - TOP) / 300); V.lay(y, (r <= q + 1) & (r > q - th) & (rib < wide), W); V.lay(y, (r <= q + 1) & (r > q - 1) & (rib < .8), LIGHT if (y - TOP) % 12 in (0, 1) else VIO); V.lay(y, (r <= q - th + 1.2) & (r > q - th) & (rib < .8), AME)
        if (y - TOP) in (56, 57, 110, 111, 160, 161, 200, 201): V.lay(y, (r <= q + .6) & (r > q - 2), VIO if (y - TOP) % 2 else W)
        if (y - TOP) in (55, 109, 159): V.lay(y, (r <= q) & (r > q - 1.2) & (np.floor(a / two * 128) % 4 == 0), LIGHT)
    for y in range(TOP + 226, TOP + 262): q = 13 - abs(y - TOP - 243) * .75; V.lay(y, (np.abs(x) + np.abs(z) + 0 <= q) & (np.abs(x) + np.abs(z) > q - 1.8), AME if y % 3 else 'purple_stained_glass'); V.lay(y, (np.abs(x) + np.abs(z) <= 2), LIGHT) if q > 2 else None
    # four pillars that ring with his power, and rings of footing in the air
    for b in (math.pi / 4,):
        X, Z = 92 * math.cos(b), 92 * math.sin(b); q = np.maximum(np.maximum(abs(x - X), abs(z - Z)), (abs(x - X) + abs(z - Z)) / 1.4142)
        for y in range(TOP + 1, TOP + 62): h = 6 - (y - TOP) * .06; V.lay(y, q <= h, OB if (y - TOP) % 10 else VIO); V.lay(y, (q <= h) & (q > h - 1.1) & ((np.abs(x - X) < .8) | (np.abs(z - Z) < .8)), CRY if y % 5 else LIGHT)
        for y in range(TOP + 62, TOP + 74): h = 5 - abs(y - TOP - 67) * .8; V.lay(y, q <= h, AME)
    for y0, r0, r1, N, off in ((TOP + 28, 100, 116, 8, 0), (TOP + 58, 62, 78, 8, .5), (TOP + 92, 30, 44, 4, .0)):
        g = np.abs((a / two * N + off + .5) % 1 - .5); s = (r >= r0) & (r <= r1) & (g < .3); V.lay(y0, s, W); V.lay(y0, s & ((r < r0 + 1.2) | (r > r1 - 1.2) | (g > .28)), VIO); V.lay(y0 - 1, s & (r > r0 + 3) & (r < r1 - 3) & (g < .24), OB); V.lay(y0 - 2, s & (r > r0 + 6) & (r < r1 - 6) & (g < .15), CRY); V.lay(y0, s & (np.abs(r - (r0 + r1) / 2) < 1) & (g < .02), LIGHT)
    return V


def throne():
    """Where he sits when he receives: under the stem, at the hall's north."""
    d = D(5)
    for y in range(0, 5):
        q = 12 - y * 1.6
        for x in range(-13, 14):
            for z in range(-13, 14):
                if math.hypot(x, z) <= q: d.set(x, y, z, VIO if math.hypot(x, z) > q - 1.2 else W if y < 4 else OB)
    for i in range(-6, 7):                                              # a fan of blades
        a = i * .2; h = 26 - abs(i) * 2
        for k in range(5, h): X = round(math.sin(a) * k * .55); d.set(X, 4 + k, -4, W if k % 5 else LIGHT); d.set(X, 4 + k, -5, VIO)
    d.box(-1, 5, -3, 1, 9, -3, AME); d.box(-2, 5, -3, -2, 11, -3, VIO); d.box(2, 5, -3, 2, 11, -3, VIO); d.set(0, 5, -2, st('purpur_block', 'north')); d.set(-1, 5, -2, st('purpur_block', 'west')); d.set(1, 5, -2, st('purpur_block', 'east'))
    for s in (-1, 1): d.chest(s * 5, 5, -2, 'south', 'chests/end_city_treasure'); d.box(s * 7, 4, 3, s * 7, 8, 3, 'end_stone_brick_wall'); d.set(s * 7, 9, 3, LIGHT)
    return d.done()


def build(c, x, y, z):
    stand(c, 'lily', palace(), x, y, z, (0, 1, 2, 3)); c.draw('throne', throne()); c.stand('throne', x, y + 12, z - 26)


if __name__ == '__main__':
    import os
    import time
    from metro import City, look, table
    t = time.time(); c = City('x', 330, 0, 760, 'end_stone'); c.H[:] = 96; c.C[:] = c.col([(0, 0, 'end_stone_bricks')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); build(c, 0, 96, 0); print(round(time.time() - t, 1), 's', len(c.tpl), 'pieces', len(c.places))
    raw = '/tmp/pp.raw'; c.raw(raw, table()); look(raw, [(S + 'pp_a.png', (330, 260, 760), (0, 350, 0), 56, (1000, 1000), 3), (S + 'pp_b.png', (120, 104, 200), (0, 190, 0), 74, (1000, 1000), 3), (S + 'pp_c.png', (-110, 428, 100), (30, 470, -40), 86, (1000, 800), 4), (S + 'pp_d.png', (0, 114, 34), (0, 126, -20), 80, (1000, 800), 4)], 'end'); print(round(time.time() - t, 1), 's')
