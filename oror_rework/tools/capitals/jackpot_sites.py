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
