"""The City that Never Sleeps: the station, the stadium, the race course, the great market (A3-5)."""
import math

import numpy as np

from kit3 import D, lamp, sb, st
from vol3 import Vol

GOLD, BLACK, WHITE, CREAM, LIGHT, SEA = 'gold_block', 'polished_blackstone', 'smooth_quartz', 'quartz_bricks', 'ochre_froglight[axis=y]', 'sea_lantern'


def station():
    """The great ring station: 290 by 130, 45 high. A shed of glass on arches of iron over the lines, before it (south) a hall of stone with three doors; the line runs through at the viaduct's height."""
    V = Vol(-146, -3, -66, 146, 58, 66); x, z = V.x, V.z; ax = np.abs(x); V.rise((ax <= 145) & (np.abs(z) <= 65), -3, 0, 'smooth_stone'); V.lay(0, (ax <= 145) & (np.abs(z) <= 65), WHITE); V.lay(0, (ax <= 144) & (np.abs(z) <= 64) & ((np.floor(x / 5) + np.floor(z / 5)) % 2 == 0), 'polished_blackstone')
    # the shed: z -62 .. 12, its middle at -25
    c, R = -25, 36
    for y in range(1, 47):
        q = R * math.sqrt(max(0, 1 - ((y - 6) / 38) ** 2)) if y > 6 else R; q2 = R * math.sqrt(max(0, 1 - min(1, (y - 5) / 38) ** 2)) if y > 5 else R; d = np.abs(z - c); m = (ax <= 144) & (d <= q); V.lay(y, m, 'air'); s = (ax <= 144) & (d <= q) & (d > min(q2, q) - 1.4); rib = V.xi % 12 == 0
        V.lay(y, s, 'light_blue_stained_glass' if y > 9 else CREAM); V.lay(y, s & (V.xi % 4 == 0) & (y > 9), 'white_stained_glass'); V.lay(y, (ax <= 144) & (d <= q + 1) & (d > q2 - 2) & rib, 'iron_block' if y > 9 else 'quartz_pillar[axis=y]'); V.lay(y, s & (d < 2), LIGHT if y % 2 else GOLD) if y > 42 else None
        e = (ax <= 145) & (ax > 143) & (d <= q); V.lay(y, e, 'white_stained_glass'); V.lay(y, e & ((np.abs(V.zi - c) % 8 == 0) | (y % 9 == 0)), 'iron_block'); V.lay(y, e & (d < 9) & (y < 26), 'air')
    # tracks and platforms at the height of the viaduct (its deck lies 13 up)
    for t in (-14, 14):
        V.rise((ax <= 143) & (np.abs(z - c - t * .8) <= 4), 10, 11, 'smooth_stone')
    deck = (ax <= 145) & (np.abs(z - c) <= 24); V.rise(deck, 11, 12, 'smooth_stone'); V.lay(12, deck, WHITE); V.lay(12, deck & (np.abs(np.abs(z - c) - 6) < .6), 'yellow_concrete'); tr = (ax <= 146) & (np.abs(z - c) <= 5); V.lay(12, tr, 'gray_concrete'); V.lay(12, tr & (np.abs(np.abs(z - c) - 2) < .6), 'iron_block'); V.lay(12, deck & (np.abs(z - c) > 23.4), GOLD); V.lay(13, deck & (np.abs(z - c) > 23.4), 'iron_bars')
    for k in range(-132, 133, 24): V.rise((np.abs(x - k) < 1.6) & (np.abs(np.abs(z - c) - 15) < 1.6), 1, 10, 'quartz_pillar[axis=y]'); V.rise((np.abs(x - k) < 2.6) & (np.abs(np.abs(z - c) - 15) < 2.6), 10, 10, GOLD); [V.set(k, 13 + i, c + s * 12, ['polished_blackstone_wall', 'polished_blackstone_wall', LIGHT][i]) for s in (-1, 1) for i in range(3)]; [V.set(k + 8 + i, 13, c + s * 15, st('dark_oak_planks', 'south' if s > 0 else 'north')) for s in (-1, 1) for i in range(3)]
    for s in (-1, 1):                                                   # stairs up to the platforms
        for i in range(12): V.rise((np.abs(ax - 40 - i) < .6) & (np.abs(z - c - s * 19) < 3), 1 + i, 1 + i, st('smooth_quartz', 'east')); V.rise((np.abs(ax - 40 - i) < .6) & (np.abs(z - c - s * 19) < 3), 2 + i, 6 + i, 'air')
    for k in (-86, -58, -30, 30):                                       # a train standing there
        m = (np.abs(x - k) <= 12) & (np.abs(z - c) <= 2.4)
        for y in range(13, 18): e = m & ((np.abs(x - k) > 11) | (np.abs(z - c) > 1.4)); V.lay(y, m, 'air' if y < 17 else 'red_concrete'); V.lay(y, e, {13: 'polished_blackstone', 14: 'red_concrete', 15: 'white_stained_glass', 16: 'cream' if False else 'white_concrete', 17: 'red_concrete'}[y]); V.lay(y, e & (V.xi % 6 == 0), 'white_concrete') if y == 15 else None
        V.lay(18, m & (np.abs(z - c) < 1.4), GOLD)
    # the hall before it: z 14 .. 62
    for y in range(1, 41):
        m = (ax <= 120) & (z >= 14) & (z <= 60); e = m & ((ax > 118) | (z > 58) | (z < 16)); top = 26; mid = (ax <= 34) & (z >= 14) & (z <= 62); em = mid & ((ax > 31) | (z > 59.5) | (z < 16.5))
        if y <= top:
            k = np.abs((x + 6) % 12 - 6); V.lay(y, m, 'air'); V.lay(y, e, CREAM); V.lay(y, e & (k > 4.6), 'quartz_pillar[axis=y]'); V.lay(y, e & (k < 3) & (y > 3) & (y < 19 - k), 'orange_stained_glass' if y % 5 else 'smooth_quartz'); V.lay(y, m, GOLD) if False else None
            if y in (20, 25): V.lay(y, (ax <= 121) & (z >= 14) & (z <= 61) & ((ax > 118) | (z > 58)), GOLD if y == 20 else WHITE)
            if y == top: V.lay(y, m, WHITE); V.lay(y, m & (V.xi % 8 == 0) & (V.zi % 8 == 0), LIGHT)
        if y <= 40: V.lay(y, mid, 'air'); V.lay(y, em, CREAM); kk = np.abs((x + 11) % 22 - 11); V.lay(y, em & (z > 59.5) & (kk < 8 * (1 - max(0, (y - 14) / 16) ** 2) ** 1) & (y < 30), 'light_blue_stained_glass' if y > 7 else 'air'); V.lay(y, em & (z > 59.5) & (np.abs(kk - 9.6) < 1.3), 'quartz_pillar[axis=y]'); V.lay(y, em & (z > 59.5), GOLD) if y in (31, 39) else None
        if y in (1, 2, 3, 4, 5, 6, 7): V.lay(y, (z < 17) & (z >= 10) & ((np.abs(x) < 16) | (np.abs(ax - 80) < 8)), 'air')
    for y in range(40, 50): q = (50 - y) / 10; V.lay(y, (ax <= 34 * q ** .7) & (z >= 14) & (z <= 62) & (ax > 34 * max(0, q - .1) ** .7 - 1.5), 'waxed_oxidized_cut_copper'); V.lay(y, (ax <= 34 * q ** .7) & (z > 60.5) & (z <= 62), GOLD if y % 4 == 0 else CREAM); V.lay(y, (np.abs(ax - 0) < 5) & (z > 61) & (np.abs(y - 43) + ax < 5), LIGHT)
    for k in range(-100, 101, 25): V.set(k, 1, 40, GOLD); [V.set(k + i, 1, 40 + s * 2, st('dark_oak_planks', 'south' if s > 0 else 'north')) for i in range(-3, 4) for s in (-1, 1)]
    for i in range(-28, 29, 8): V.set(i, 1, 24, 'quartz_block'); V.set(i, 2, 24, 'lectern[facing=south,has_book=false,powered=false]'); V.set(i, 1, 23, st('dark_oak_planks', 'north'))
    return V


def bowl(a=178, b=138, h=58):
    """The stadium of the crowned: an oval of 360 by 280, seats for all the city about a floor of 150 by 100; its roof is a ring of white sails. A quarter of it."""
    V = Vol(0, -10, 0, a + 4, h + 26, b + 4); x, z = V.x, V.z; A, B = 78, 52; q = np.hypot(x / a, z / b); i0 = np.hypot(x / A, z / B); t = np.clip((q - (i0 > 1) * 0 - .0), 0, 9); out = np.hypot(x / a, z / b); den = out - 1; r = np.hypot(x, z); R1 = r / np.maximum(i0, 1e-6); R2 = r / np.maximum(out, 1e-6); f = np.clip((r - R1) / np.maximum(R2 - R1, 1), 0, 1); ang = np.arctan2(z / b, x / a) / (math.pi / 2)
    V.rise(out <= 1, -10, -1, 'smooth_stone'); V.lay(-2, i0 <= 1.0, 'smooth_sandstone'); V.rise(i0 <= 1, -1, h, 'air'); V.lay(-1, i0 <= 1.0, 'air'); V.lay(-2, (i0 <= 1) & (i0 > .97), WHITE); V.lay(-2, (np.abs(r - 16) < .7), 'red_concrete'); V.lay(-2, (np.abs(x) < .7) & (i0 < .97), 'white_concrete'); V.lay(-2, (r < 3), GOLD)
    H = np.where(i0 > 1, np.floor(3 + f ** 1.35 * (h - 8)), -2); aisle = np.abs((ang * 6 + .5) % 1 - .5) * r * .26 < 1.0; tier = np.floor(f * 26); wallr = (f > .985) | (out > .985)
    for y in range(-1, h + 1):
        m = (i0 > 1) & (out <= 1); V.lay(y, m & (y < H - 5) & (f < .97), 'air'); V.lay(y, m & (y <= H) & (y >= H - 4), WHITE); s = m & (y == H + 0) & ~aisle; col = ['red_concrete', 'black_concrete', 'yellow_concrete', 'white_concrete']; band = np.floor(ang * 6) % 2; V.lay(y, s & (band == 0), 'red_concrete'); V.lay(y, s & (band == 1), 'blue_concrete'); V.lay(y, m & (y == H) & (f > .40) & (f < .47), GOLD); V.lay(y, m & (y == H + 1) & ~aisle & (np.floor(r) % 2 == 0) & ((f < .38) | (f > .5)), 'smooth_quartz_slab[type=bottom,waterlogged=false]')
        k = np.abs((ang * 16 + .5) % 1 - .5) * r * math.pi / 32; w = m & (out > .97); V.lay(y, w, 'air') if y > 0 else None; V.lay(y, w & (out > .985), CREAM); V.lay(y, w & (out > .985) & (k > 2) & (y % 14 > 1) & (y % 14 < 11), 'air' if y < 14 else 'light_blue_stained_glass'); V.lay(y, (out <= 1.015) & (out > .97) & (k < 1.6), 'quartz_pillar[axis=y]'); V.lay(y, (out <= 1.01) & (out > .97), GOLD if y % 14 == 0 else WHITE) if y % 14 in (0, 13) and y > 0 else None
        V.lay(y, m & (np.abs(z) < 6) & (y >= 0) & (y < 9) | m & (np.abs(x) < 6) & (y >= 0) & (y < 9), 'air')
        V.lay(y, m & (y == 0) & ((np.abs(z) < 6) | (np.abs(x) < 6)), 'polished_blackstone')
    V.lay(-1, (i0 > 1) & (out <= 1) & (H > 3), 'polished_andesite', 'none'); V.lay(0, (i0 > 1) & (out <= .985) & (f > .12), 'polished_andesite')
    for y in range(h, h + 26):                                          # the sails: from the rim up and in over the seats, hung from masts
        g = np.abs((ang * 8 + .5) % 1 - .5) * 2; Y = h + 4 + 14 * (1 - g ** 1.5) + (1 - np.clip((out - .62) / .4, 0, 1)) * 8; m = (out <= 1.01) & (out > .62); V.lay(y, m & (np.abs(y - Y) < .9), 'white_concrete' if True else ''); V.lay(y, m & (np.abs(y - Y) < .9) & (g > .93), 'iron_block'); V.lay(y, m & (np.abs(y - Y) < .9) & (out < .635), GOLD); V.lay(y, m & (np.abs(y - Y + 1.4) < .7) & (out < .66) & (np.floor(ang * 64) % 2 == 0), SEA)
    for i in range(0, 9):
        b_ = i / 8 * math.pi / 2; X, Z = a * .995 * math.cos(b_), b * .995 * math.sin(b_); V.rise(np.hypot(x - X, z - Z) < 1.5, 0, h + 22, 'iron_block'); V.rise(np.hypot(x - X, z - Z) < 1.2, h + 22, h + 25, LIGHT)
    return V


def grandstand(w=121):
    """Seats under a roof that hangs out over them, for the race course: looks south."""
    d = D(4); a = w // 2
    for x in range(-a, a + 1):
        for k in range(14):
            y = 1 + k; z = -k; d.box(x, 0, z, x, y - 1, z, 'smooth_quartz' if x % 12 else 'quartz_pillar[axis=y]'); d.set(x, y, z, st('dark_oak_planks' if x % 12 else 'smooth_quartz', 'south') if x % 12 and k % 2 == 0 else sb('smooth_quartz'))
        for y in range(0, 29): d.set(x, y, -14, ('quartz_pillar[axis=y]' if x % 12 == 0 else 'light_blue_stained_glass' if 16 < y < 25 or 3 < y < 13 and x % 12 not in (1, 11) else 'quartz_bricks'))
        for z in range(-17, 5): t = (z + 17) / 22; y = 27 + round(4 * t); d.set(x, y, z, 'red_concrete' if x % 12 == 0 else 'white_concrete'); d.set(x, y - 1, 4, GOLD) if z == 4 else None
        if x % 12 == 0: d.box(x, 15, -13, x, 26, -13, 'iron_block'); d.set(x, 26, 0, LIGHT)
    return d.done()


def market():
    """The hall of ten thousand wares: green iron and glass, a nave and four aisles, crossed in the middle by another under a glass dome (340 by 270 is the quarter; the hall 150 by 110). A quarter of it."""
    V = Vol(0, -3, 0, 80, 74, 60); x, z = V.x, V.z; r = V.r; m = (x <= 76) & (z <= 56); V.rise(m, -3, 0, 'polished_granite'); V.lay(0, m & ((np.floor(x / 4) + np.floor(z / 4)) % 2 == 0), 'smooth_sandstone'); G = 'waxed_oxidized_cut_copper'
    for y in range(1, 40):
        nave = (z <= 14) | (x <= 14); u = np.where(z <= 14, z, x); hi = 24 + np.sqrt(np.maximum(0, 14 ** 2 - u ** 2)) * .85; low = 15 + (V.xi % 14 < 7) * 0 + np.where(nave, 0, 5 * (1 - np.abs((z - 14) % 14 - 7) / 7)); top = np.where(nave, hi, low); V.lay(y, m & (y < top), 'air'); s = m & (np.abs(y - top) < 1.0); V.lay(y, s, 'white_stained_glass' if y % 3 else 'lime_stained_glass'); V.lay(y, s & ((V.xi % 7 == 0) & (z > 14) | (V.xi % 7 == 0) & (z <= 14) | (V.zi % 7 == 0) & (x <= 14)), G)
        e = m & ((x > 74.5) | (z > 54.5)); w = np.where(x > 74.5, z, x); k = np.abs((w + 7) % 14 - 7); V.lay(y, e & (y <= np.where(nave & ((x > 74.5) & (z <= 14) | (z > 54.5) & (x <= 14)), top, 15)), 'bricks'); V.lay(y, e & (k < 5) & (y > 1) & (y < 12 - (k / 2.4) ** 2) & (y < 15), 'white_stained_glass' if y % 4 else G); V.lay(y, e & (k > 5.6) & (y < 16), 'smooth_sandstone'); V.lay(y, e, G) if y == 15 else None; big = (x > 74.5) & (z <= 11) | (z > 54.5) & (x <= 11); V.lay(y, big & m & (y < top - 2) & (y > 9), 'light_blue_stained_glass'); V.lay(y, big & m & ((V.zi % 4 == 0) & (x > 74.5) | (V.xi % 4 == 0) & (z > 54.5)) & (y > 9) & (y < top - 2), G); V.lay(y, m & ((x > 74.5) & (z < 5) | (z > 54.5) & (x < 5)) & (y < 7), 'air')
        p = (np.abs(x % 14 - 0) < .6) & (np.abs(z % 14 - 0) < .6) & (x > 0) & (z > 0) & (x < 74) & (z < 54); V.lay(y, p & (y < top), G if y % 7 else GOLD)
    for y in range(24, 64): t = (y - 34) / 26; R = 17 if y < 34 else 17 * math.sqrt(max(0, 1 - t ** 2)); a = V.t / (math.pi / 2); k = np.abs((a * 6 + .5) % 1 - .5) * r * .26; s = (r <= R) & (r > R - 1.5 - max(0, t) * 2); V.lay(y, r <= R - 1.5, 'air'); V.lay(y, s, 'white_stained_glass'); V.lay(y, s & (k < .8), G); V.lay(y, s, G) if y in (24, 33, 34) else None
    V.rise(r <= 2.6, 59, 66, G); V.rise(r <= 1.6, 61, 64, LIGHT); V.rise(r < .8, 67, 74, GOLD); V.lay(0, r < 9, 'water[level=0]'); V.lay(-1, r < 9, SEA); V.lay(1, (r < 10.4) & (r >= 9), sb('smooth_quartz')); V.lay(0, (r < 10.4) & (r >= 9), 'smooth_quartz'); V.rise(r < 1.5, -1, 6, 'smooth_quartz'); V.lay(7, r < 3, 'smooth_quartz')
    goods = ['melon', 'pumpkin', 'hay_block[axis=y]', 'barrel[facing=up,open=false]', 'emerald_block', 'lapis_block', 'copper_block', 'honeycomb_block', 'moss_block', 'orange_wool', 'light_blue_wool', 'pink_wool']; n = 0
    for X in range(19, 74, 7):
        for Z in range(19, 54, 7):
            n += 1; c1 = ['red_wool', 'green_wool', 'orange_wool', 'blue_wool'][n % 4]
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if abs(i) == 2 and abs(j) == 2: V.rise((V.xi == X + i) & (V.zi == Z + j), 1, 3, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
                    V.set(X + i, 4, Z + j, c1 if i % 2 else 'white_wool')
                    if abs(j) == 1 and abs(i) < 2: V.set(X + i, 1, Z + j, goods[(n * 3 + i + j) % 12])
    return V


def palm():
    d = D(); d.box(0, 1, 0, 0, 3, 0, 'jungle_log[axis=y]'); d.box(1, 4, 0, 1, 7, 0, 'jungle_log[axis=y]'); L = 'jungle_leaves[distance=7,persistent=true,waterlogged=false]'; d.set(1, 8, 0, L)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        for k in range(1, 4): d.set(1 + a * k, 8 - (k == 3), b * k, L)
    d.set(0, 0, 0, 'grass_block[snowy=false]'); return d.done()


# ===================================================================================================================== under the city (A3-4, A3-7): nine floors down
TAU = 2 * math.pi


def wave(u, p): return np.abs((u + p / 2) % p - p / 2)


UNDER = [('裏路地の口', 'bricks', 'cobbled_deepslate', 'mud_bricks', 'orange'), ('信用を失う通り', 'deepslate_bricks', 'gray_concrete', 'brown_terracotta', 'yellow'), ('偽札劇場', 'red_concrete', 'dark_oak_planks', 'gold_block', 'red'), ('払戻不能の迷路', 'green_terracotta', 'polished_blackstone', 'lime_terracotta', 'lime'), ('六賽回廊', 'smooth_quartz', 'black_concrete', 'white_concrete', 'white'), ('逆転盤庁', 'polished_blackstone_bricks', 'red_concrete', 'black_concrete', 'magenta'), ('賭貨の倉', 'iron_block', 'polished_deepslate', 'raw_gold_block', 'yellow'), ('狂笑の観覧席', 'purple_terracotta', 'crimson_planks', 'gilded_blackstone', 'purple')]


def underworld(floors=None):
    """The way in is a round pit twenty-five across in a back street; about it eight floors, ten apart, each another place; under them all the hall of the mad wheel, 170 across and seventy high, its floor at Y -62. Ground 96."""
    V = Vol(-90, -166, -90, 90, 14, 90); x, z, r, a = V.x, V.z, V.r, V.t; q = np.maximum(np.abs(x), np.abs(z)); GLOW = {'orange': 'shroomlight', 'yellow': LIGHT, 'red': 'redstone_lamp[lit=true]', 'lime': 'verdant_froglight[axis=y]', 'white': SEA, 'magenta': 'pearlescent_froglight[axis=y]', 'purple': 'pearlescent_froglight[axis=y]'}
    for n, (name, wall, floor, trim, col) in enumerate(UNDER):
        y0 = -12 - 10 * n; W = 46; m = q <= W; g = GLOW[col]; s = 7 + n % 3; V.lay(y0, q <= W + 2, floor); V.rise(m, y0 + 1, y0 + 8, 'air'); V.rise((q > W) & (q <= W + 2), y0 + 1, y0 + 8, wall); V.lay(y0 + 9, q <= W + 2, wall)
        if n == 0: b = (wave(x, 23) > 4) & (wave(z, 23) > 4) & (r > 18)
        elif n == 1: b = (np.abs(wave(r, 16) - 7) < 1.2) & (wave(a / TAU * 12, 1) * r * TAU / 12 > 3) & (r > 17)
        elif n == 2: b = ((np.abs(q - 30) < 1) & (wave(x, 22) > 3) & (wave(z, 22) > 3))
        elif n == 3:                                                    # a maze: every other wall cut by a rule
            cx, cz = np.floor(x / 7), np.floor(z / 7); h = (cx * 7919 + cz * 104729) % 5; b = ((x % 7 < 1) & (h < 3) | (z % 7 < 1) & (h > 1)) & (r > 17) & (q < W - 3)
        elif n == 4: b = (np.maximum(wave(x, 18), wave(z, 18)) > 7.6) & (np.minimum(wave(x, 18), wave(z, 18)) > 3) & (r > 18)
        elif n == 5: b = (np.abs(r - 32) < 1) & (wave(a / TAU * 8, 1) * r * TAU / 8 > 4) | (r > 32) & (wave(a / TAU * 8 + .5, 1) * r * TAU / 8 < .8)
        elif n == 6: b = (np.maximum(wave(x + 12, 24), wave(z + 12, 24)) > 11) & (np.minimum(wave(x + 12, 24), wave(z + 12, 24)) > 2.4) & (r > 18)
        else: b = (r > 30) & (r < 32) & (wave(a / TAU * 6, 1) * r * TAU / 6 > 5)
        V.rise(b & m, y0 + 1, y0 + 8, wall); V.rise(b & m & (V.xi + V.zi * 3) % 9 == 0, y0 + 3, y0 + 4, col + '_stained_glass'); V.lay(y0 + 1, b & m, trim); V.lay(y0 + 8, b & m, trim); V.lay(y0 + 9, m & (wave(x, 6) < .6) & (wave(z, 6) < .6), g); V.lay(y0 + 3, (q > W) & (q <= W + 1) & (wave(x + z, 8) < .6), g); V.lay(y0, m & ((np.floor(x / s) + np.floor(z / s)) % 2 == 0), trim if n in (2, 4, 5) else floor); V.lay(y0 + 1, m & ~b & (r > 20) & (np.hypot(wave(x + 5, 23), wave(z + 5, 23)) < 5) & (n in (1, 2, 5, 7)), col + '_carpet')
        for i in range(36):                                             # what stands there
            b_ = i * 2.399; q0 = 20 + 24 * ((i * .618) % 1); X, Z = round(q0 * math.cos(b_)), round(q0 * math.sin(b_))
            if any(V.get(X + u, y0 + v, Z + w) not in ('air', col + '_carpet') for u in (-1, 0, 1) for v in (1, 2) for w in (-1, 0, 1)): continue
            t = (i + n) % 6
            if n == 6: [V.set(X + u, y0 + 1 + h, Z + w, ('raw_gold_block', 'gold_block', 'emerald_block', 'barrel[facing=up,open=false]')[(u + w + h + i) % 4]) for u in (-1, 0, 1) for w in (-1, 0, 1) for h in range(2 - abs(u) * abs(w) + (u == w == 0))]
            elif t in (0, 1): [V.set(X + u, y0 + 1, Z, 'dark_oak_planks') or V.set(X + u, y0 + 2, Z, ('green', 'red', 'black')[(u + i) % 3] + '_carpet') for u in (-1, 0, 1)]; V.set(X, y0 + 1, Z + 1, st('dark_oak_planks', 'south')); V.set(X, y0 + 1, Z - 1, st('dark_oak_planks', 'north'))
            elif t == 2: [V.set(X, y0 + 1 + h, Z, s_) for h, s_ in enumerate(('polished_blackstone', 'dispenser[facing=south,triggered=false]', g))]; V.set(X + 1, y0 + 1, Z, 'polished_blackstone'); V.set(X + 1, y0 + 2, Z, 'observer[facing=south,powered=false]'); V.set(X + 1, y0 + 3, Z, g)
            elif t == 3: V.set(X, y0 + 1, Z, 'barrel[facing=up,open=false]'); V.set(X + 1, y0 + 1, Z, 'barrel[facing=south,open=false]'); V.set(X, y0 + 2, Z, lamp())
            elif t == 4: V.set(X, y0 + 1, Z, 'lectern[facing=south,has_book=false,powered=false]'); V.set(X + 1, y0 + 1, Z, 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=true]')
            else: V.set(X, y0 + 1, Z, 'chest[facing=south,type=single,waterlogged=false]', dict(id='minecraft:chest', LootTable='minecraft:chests/abandoned_mineshaft' if i % 2 else 'minecraft:chests/woodland_mansion')) if i % 3 == 0 else V.set(X, y0 + 1, Z, 'cobweb' if n in (0, 3) else 'decorated_pot[cracked=false,facing=north,waterlogged=false]')
    if floors: floors(V)                                                # (below.py: each floor a place of its own)
    # the pit through all of them: a ramp about its wall, a lift of water up and one down
    top = -92
    for y in range(top, 1):
        V.lay(y, r <= 14.4, 'air'); open_ = (y + 12) % 10 in (1, 2, 3, 4) and y < -10 and y > top; V.lay(y, (r <= 14.4) & (r > 12.6), 'polished_blackstone_bricks'); V.lay(y, (r <= 14.4) & (r > 12.6) & (wave(a / TAU * 4 + .5, 1) * r * TAU / 4 < 2.6), 'air') if open_ else None; V.lay(y, (r <= 14.4) & (r > 12.6) & (wave(a / TAU * 12, 1) * r * TAU / 12 < .6), GOLD if y % 10 == 8 else 'polished_blackstone'); V.lay(y, r <= 2.4, 'black_stained_glass'); V.lay(y, (np.abs(x - 1) < .6) & (np.abs(z) < .6), 'bubble_column[drag=false]'); V.lay(y, (np.abs(x + 1) < .6) & (np.abs(z) < .6), 'bubble_column[drag=true]')
        if (y + 12) % 10 == 0 and y < 0: V.lay(y, (r <= 12.6) & (r > 2.4), 'polished_blackstone'); [V.set(2 * s_, y + v, 0, 'birch_wall_sign[facing=south,waterlogged=false]') for s_ in (-1, 1) for v in (1, 2)]; [V.set(2 * s_, y + v, 1, 'polished_blackstone') or V.set(2 * s_, y + v, -1, 'polished_blackstone') for s_ in (-1, 1) for v in (1, 2)]
    for i in range(1800): t = i / 1800; b = t * TAU * 8.2; y = round(-t * 91); [V.set(round(w * math.cos(b)), y, round(w * math.sin(b)), 'polished_blackstone') for w in np.arange(8.2, 12.6, .7)]; [V.set(round(w * math.cos(b)), y + v, round(w * math.sin(b)), 'air') for w in np.arange(8.2, 12.4, .7) for v in (1, 2, 3)]; V.set(round(7.6 * math.cos(b)), y, round(7.6 * math.sin(b)), GOLD) if i % 9 < 5 else None
    V.set(1, top, 0, 'soul_sand'); V.set(-1, top, 0, 'magma_block'); V.lay(1, (r <= 14.4) & (r > 12.6), 'polished_blackstone_wall'); V.rise((r <= 14.4) & (r > 2.4) & (x > 5) & (np.abs(z) < 3), 0, 3, 'air')
    for y in range(1, 12): V.lay(y, (np.abs(r - 13.5) < 1) & (wave(a / TAU * 8, 1) * r * TAU / 8 < 1), 'polished_blackstone_bricks'); V.lay(y, (r <= 15 - (y - 7) * 2.6) & (r > 12 - (y - 7) * 2.6), 'black_concrete' if y % 2 else 'red_concrete') if y >= 7 else None
    # the hall of the mad wheel
    f = -158
    for y in range(f, top + 1):
        h = y - f; R = 86 * math.sqrt(max(0, 1 - (max(0, h - 20) / 48.) ** 2.4)) if h > 20 else 86; R2 = 86 * math.sqrt(max(0, 1 - min(1, max(0, h - 19) / 48.) ** 2.4)) if h > 19 else 86
        if h == 0: V.lay(y, r <= 88, 'polished_blackstone'); continue
        if h > 68: break
        th = 2.4 + R - R2; s = (r <= R + 1) & (r > R - th); V.lay(y, r <= R - th, 'air'); k = wave(a / TAU * 24, 1) * r * TAU / 24; V.lay(y, s, 'black_concrete' if h > 20 else 'polished_blackstone_bricks'); V.lay(y, s & (np.floor(a / TAU * 24 + h * .12) % 2 == 0) & (h > 20), 'red_concrete'); V.lay(y, s & (k < 1) & (h <= 20), GOLD); V.lay(y, s & (k > 3) & (h > 4) & (h < 17), 'purple_stained_glass'); V.lay(y, s & (k > 5) & (h in (8, 9, 12, 13)), 'pearlescent_froglight[axis=y]')
    V.lay(f, r <= 84, 'red_concrete'); V.lay(f, (r <= 84) & (np.floor(a / TAU * 38) % 2 == 0), 'black_concrete'); V.lay(f, (r <= 84) & (np.floor(a / TAU * 38) == 0), 'green_concrete'); [V.lay(f, np.abs(r - w) < .9, GOLD) for w in (22, 52, 83)]; V.lay(f, r <= 21, 'dark_oak_planks'); V.lay(f, (r <= 21) & (wave(a / TAU * 8, 1) * r * TAU / 8 < .9), GOLD); V.lay(f + 1, (r <= 22) & (r > 20.6), sb(GOLD) if False else 'gold_block'); V.rise(r < 3, f + 1, f + 5, GOLD); V.rise(r < 1.2, f + 6, f + 11, LIGHT)
    for i in range(6):                                                  # six towers of dice, four strong rooms
        b = i * TAU / 6 + .3; X, Z = 66 * math.cos(b), 66 * math.sin(b); d = np.maximum(np.abs(x - X), np.abs(z - Z))
        for j in range(3): k = 6 - j; yy = f + 1 + sum(2 * (6 - u) + 1 for u in range(j)); V.rise(d <= k, yy, yy + 2 * k, 'smooth_quartz' if (i + j) % 2 else 'red_concrete'); [V.rise((d <= k) & (np.abs(np.maximum(np.abs(x - X), 0) - k * .5) < 1.1) & (d > k - .9), yy + k + dy, yy + k + dy + 1, 'black_concrete' if (i + j) % 2 else 'smooth_quartz') for dy in ((-k // 2, k // 2) if (i + j) % 3 else (-1,))]
    for i in range(4): b = i * TAU / 4 + TAU / 8 + .1; X, Z = 40 * math.cos(b), 40 * math.sin(b); d = np.maximum(np.abs(x - X), np.abs(z - Z)); V.rise(d <= 4, f + 1, f + 5, 'iron_block'); V.rise(d <= 2.6, f + 1, f + 4, 'raw_gold_block' if i % 2 else 'gold_block'); V.lay(f + 6, d <= 4.6, 'polished_blackstone')
    for y in range(f + 1, top): V.lay(y, (np.abs(r - 30) < 1.4) & (np.abs(a - (((y - f) * .11 + math.pi) % TAU - math.pi)) * 30 < 4.2), 'polished_blackstone') if y < top else None      # a stair that hangs in the air, down from the pit
    return V


def opera():
    """The great house of plays on the boulevard: a hundred by seventy, fifty high under a copper dome; a stage, a horseshoe of three tiers."""
    V = Vol(-52, -3, -38, 52, 62, 38); x, z = V.x, V.z; ax = np.abs(x); m = (ax <= 48) & (np.abs(z) <= 34); V.rise((ax <= 50) & (np.abs(z) <= 36), -3, 0, 'smooth_stone'); V.lay(0, m, 'red_concrete'); V.lay(0, m & (z > 20), WHITE); V.lay(0, m & (z > 20) & ((V.xi // 3 + V.zi // 3) % 2 == 0), 'polished_blackstone'); R = np.hypot(x * .72, z - 0)
    for y in range(1, 36):
        s = m & ((ax > 46) | (np.abs(z) > 32)); u = np.where(ax > 46, z, x); k = wave(u, 12); V.lay(y, m, 'air'); V.lay(y, s, CREAM); V.lay(y, (ax <= 49) & (np.abs(z) <= 35) & ((ax > 46) | (np.abs(z) > 32)) & (k > 4.6), 'quartz_pillar[axis=y]'); V.lay(y, s & (k < 3) & (y > 12) & (y < 28 - k), 'yellow_stained_glass' if y % 5 else GOLD); V.lay(y, s & (k < 3) & (y > 2) & (y < 9 - np.maximum(0, k - 1)), 'yellow_stained_glass'); V.lay(y, (ax <= 49) & (np.abs(z) <= 35) & ((ax > 46) | (np.abs(z) > 32)), GOLD if y in (10, 30) else WHITE) if y in (10, 11, 30, 35) else None
        V.lay(y, m & (z > 32) & (wave(x + 6, 12) < 3) & (ax < 20) & (y < 8), 'air'); V.lay(y, m & (z > 19) & (z < 20.5) & (ax < 46), 'red_concrete'); V.lay(y, m & (z > 19) & (z < 20.5) & (wave(x, 24) < 3) & (y < 6), 'air')
        H = m & (z < 19) & (z > -16); tier = H & (R > 25) & (ax < 45); V.lay(y, tier, 'dark_oak_planks') if y in (7, 14, 21) else None; V.lay(y, H & (R > 25) & (R < 26.2) & (ax < 45), GOLD) if y in (7, 14, 21) else V.lay(y, H & (R > 25) & (R < 26.2) & (ax < 45), 'red_wool') if y in (8, 15, 22) else None; V.lay(y, H & (np.abs(R - 26) < .8) & (wave(a := V.t / TAU * 20, 1) < .06) & (ax < 45), GOLD) if y < 21 else None
        pr = m & (z <= -14) & (z > -16.4); V.lay(y, pr, CREAM); V.lay(y, pr & (ax < 17) & (y < 25 - (ax / 6) ** 2) & (y > 3), 'air'); V.lay(y, pr & (ax >= 17) & (ax < 19) & (y < 25), GOLD); V.lay(y, m & (z < -28) & (z > -30) & (ax < 24) & (y > 3), 'red_wool' if (V.xi % 4 == 0).any() and y % 2 else 'red_concrete'); V.lay(y, m & (z <= -15) & (z >= -17) & (ax < 17) & (ax > 12 - max(0, 22 - y) * .25) & (y > 3) & (y < 24), 'red_wool')
    V.rise(m & (z < -14) & (ax < 40), 1, 3, 'dark_oak_planks'); V.lay(1, m & (z < 17) & (z > -12) & (R < 24) & (V.zi % 2 == 0) & (ax > 1) , st('crimson_planks', 'south')); V.lay(35, m, WHITE); V.lay(34, m & (z < 19) & (z > -13) & (wave(R, 8) < .8), LIGHT)
    for y in range(35, 62): t = (y - 38) / 20; q = 26 if y < 38 else 26 * math.sqrt(max(0, 1 - t * t)); rr = np.hypot(x, z - 2); s = (rr <= q) & (rr > q - 2 - max(0, t) * 3); V.lay(y, rr <= q - 2, 'air'); V.lay(y, s, 'waxed_oxidized_cut_copper' if y >= 38 else WHITE); V.lay(y, s & (wave(np.arctan2(z - 2, x) / TAU * 16, 1) * rr * TAU / 16 < .8), GOLD)
    V.rise(np.hypot(x, z - 2) < 1.6, 56, 62, GOLD); return V


def resort():
    """A palace of play as big as a street: two curved wings of forty rooms about a basin whose water dances; its name in light over the door."""
    V = Vol(-66, -3, -30, 66, 78, 48); x, z = V.x, V.z; r = np.hypot(x, z - 62); a = np.arctan2(62 - z, x); V.rise((np.abs(x) <= 64) & (z <= 46) & (z >= -28) & (r > 30), -3, 0, 'smooth_stone'); w = (r <= 86) & (r > 66) & (np.abs(x) <= 63); u = a * 76
    for y in range(1, 76):
        H = 40 + 28 * np.clip(1 - np.abs(x) / 16, 0, 1) ** .3 * (np.abs(x) < 16) + np.where((np.abs(x) > 24) & (np.abs(x) < 40), 6, 0); m = w & (y <= H); fl = y % 5 == 0; s = m & ((r <= 67.4) | (r > 84.6) | (np.abs(x) > 61.6)); k = wave(u, 6); V.lay(y, m, 'air' if not fl else WHITE); V.lay(y, s, CREAM); V.lay(y, s & (k > 1.4) & (y % 5 in (2, 3)), 'yellow_stained_glass'); V.lay(y, w & (r <= 67.4) & (k < .6) & (y <= H), 'quartz_pillar[axis=y]'); V.lay(y, m & (y > H - 1), 'deepslate_tiles'); V.lay(y, m & (y > H - 1) & ((r <= 67.4) | (r > 84.6)), GOLD); V.lay(y, (r <= 66) & (r > 64.6) & (np.abs(x) < 62) & (k > 1) & (y < 38) & fl, sb(WHITE, 'top'))
        V.lay(y, m & (np.abs(u - 76 * math.pi / 2) % 18 < 1) & ~s, CREAM) if y > 6 else None
        c = (np.abs(x) < 15) & (r > 64) & (r <= 67.4) & (y <= H); V.lay(y, c, 'black_concrete' if y > 8 else CREAM); V.lay(y, c & (y > 40) & (y < 62) & (np.abs(np.abs(x) - 11) < 1), 'pearlescent_froglight[axis=y]'); V.lay(y, c & (np.abs(y - 51) * .9 + np.abs(x) * 1.0 < 8) & (np.abs(y - 51) * .9 + np.abs(x) > 5.6) & (r < 65.2), LIGHT); V.lay(y, (np.abs(x) < 5) & (r > 60) & (r <= 70) & (y < 7), 'air')
        if y == 8: V.lay(y, (np.abs(x) < 13) & (r > 58) & (r <= 66), GOLD)
        if y < 8: V.lay(y, (np.abs(np.abs(x) - 12) < .8) & (np.abs(r - 59) < .8), GOLD)
        if y > 66: V.lay(y, (np.abs(x) < 9 * (1 - (y - 66) / 10)) & w, 'waxed_oxidized_cut_copper')
    b = (r < 54) & (z <= 46) & (np.abs(x) < 60); V.lay(0, b, 'water[level=0]'); V.lay(-1, b, 'light_blue_concrete'); V.lay(-1, b & (wave(r, 9) < 1) & (wave(a * 24, 3) < 1), SEA); V.lay(0, (r < 55.4) & (r >= 54) & (z <= 46), WHITE); V.lay(1, (r < 55.4) & (r >= 54) & (z <= 46), sb(WHITE))
    for i in range(-5, 6): t = math.pi / 2 + i * .16; X, Z = round(44 * math.cos(t)), round(62 - 44 * math.sin(t)); V.rise(np.hypot(x - X, z - Z) < 1.2, -1, 0, WHITE); [V.set(X, y, Z, 'light_blue_stained_glass' if y % 3 else 'white_stained_glass') for y in range(1, 10 - abs(i))]; [V.set(X + q, 9 - abs(i) - abs(q), Z, 'white_stained_glass') for q in (-1, 1)]
    V.rise(w & (np.abs(x) < 60) & (r > 70) & (r < 82), 1, 4, 'air'); return V


def garden():
    """What lies within the race course: hedges for the jumpers, beds of flowers, a pavilion."""
    d = D(9); L = 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
    for x in range(-13, 14):
        for z in range(-9, 10):
            e = abs(x) == 13 or abs(z) == 9
            if e and not (abs(x) < 2 or abs(z) < 2): d.set(x, 1, z, L)
            elif not e: d.set(x, 0, z, 'smooth_sandstone' if abs(x) < 2 or abs(z) < 2 or math.hypot(x, z) < 4.4 else 'grass_block[snowy=false]'); (abs(x) % 4 == 3 and abs(z) > 3) and d.set(x, 1, z, ('red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip')[(x // 4) % 4])
    for i in range(8): a = i * math.pi / 4; X, Z = round(3.4 * math.cos(a)), round(3.4 * math.sin(a)); d.box(X, 1, Z, X, 4, Z, 'quartz_pillar[axis=y]')
    for y, q in ((5, 4.6), (6, 3.8), (7, 2.6), (8, 1.2)): [d.set(x, y, z, WHITE if y == 5 and math.hypot(x, z) > 3.6 else 'waxed_oxidized_cut_copper') for x in range(-5, 6) for z in range(-5, 6) if math.hypot(x, z) <= q]
    d.set(0, 9, 0, GOLD); d.set(0, 4, 0, lamp(True)); return d.done()


if __name__ == '__main__':
    import os
    import sys
    from metro import City, look, table
    from vol3 import stand
    L = dict(underworld=(underworld, 60), opera=(opera, 76), resort=(resort, 92)); c = City('x', 300, -112, 420, 'stone'); c.H[:] = 96; c.C[:] = c.col([(0, 0, 'smooth_stone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); T = table()
    for n in sys.argv[1].split(','):
        f, R = L[n]; c.places, c.tpl, c.pieces = [], {}, {}; v = f(); stand(c, n, v, 0, 96, 0, (0,)); raw = '/tmp/st_%s.raw' % n; c.raw(raw, T); h = v.h
        if n == 'underworld': shots = [(S + 'st_uw%d.png' % i, e, at, 84, (900, 700), 4) for i, (e, at) in enumerate((((40, 87, 34), (0, 86, 0)), ((38, 67, 30), (-10, 66, 0)), ((34, 47, 30), (0, 46, -10)), ((36, 27, 30), (0, 26, -10)), ((56, -50, 50), (-20, -40, -20)), ((22, 118, 34), (0, 94, 0))))]
        else: shots = [(S + 'st_%s.png' % n, (R * .5, 96 + h * .7, R * 1.3), (0, 96 + h * .3, 0), 58, (900, 700), 3), (S + 'st_%s_i.png' % n, (0, 106, 16), (0, 108, -20), 90, (900, 700), 4)]
        look(raw, shots, 'night'); print(n, len(c.tpl), 'pieces')
