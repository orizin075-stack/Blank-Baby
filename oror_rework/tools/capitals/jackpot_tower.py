"""天運大楼, the Tower of Heaven's Luck (A3-1 .. A3-3, A3-7): fifty real storeys, six hundred and seventy-eight blocks, from a foot two hundred and twenty across.

Setbacks as the towers of the nineteen-twenties have them, each with its terrace: storeys 1-10 a hundred and sixty across, then 145, 130, 115, 98, and the fiftieth 90 with the crown's floor flung out to 150 about it. Gilt fins run
unbroken from the foot to each setback; between them dark glass and a line of light at every floor, so that at night one can count the storeys from the plain. In the middle a shaft of twenty-six: eight tubes of water that lift and
lower, and four stairs that wind about them, each a quarter turn from floor to floor. Every storey is its own: its colours, what is played there, how its rooms are cut."""
import math
import random

import numpy as np

from kit3 import D, lamp, nm, sb, st
from vol3 import Vol, stand

GOLD, BLACK, WHITE, CREAM, LIGHT, SEA = 'gold_block', 'polished_blackstone', 'smooth_quartz', 'quartz_bricks', 'ochre_froglight[axis=y]', 'sea_lantern'
PODIUM = 16


def storeys():
    """(floor's height over the ground, how high the storey is, radius) for 1..50."""
    o, y = [], PODIUM
    for n in range(1, 51): h, r = (12, 80) if n <= 10 else (11, 72) if n <= 20 else (11, 65) if n <= 30 else (13, 57) if n <= 40 else (16, 49) if n <= 49 else (24, 45); o.append((y, h, r)); y += h
    return o, y


# what the ten kinds of storey are: carpets, wood, glass, what stands in the halls
THEME = [('red', 'yellow', 'dark_oak', 'orange', 'roulette'), ('green', 'lime', 'spruce', 'lime', 'cards'), ('blue', 'light_blue', 'dark_oak', 'light_blue', 'slots'), ('purple', 'magenta', 'cherry', 'magenta', 'dice'), ('black', 'white', 'birch', 'white', 'chess'), ('orange', 'red', 'mangrove', 'orange', 'bar'), ('cyan', 'blue', 'warped', 'cyan', 'aqua'), ('pink', 'white', 'cherry', 'pink', 'stage'), ('gray', 'yellow', 'dark_oak', 'yellow', 'bank'), ('yellow', 'black', 'crimson', 'red', 'arena')]


def table(V, kind, x, z, y, T, k):
    """A table of that kind, five by three or so, about x, z."""
    a, b, w, g, _ = T; seat = lambda X, Z, f: V.set(X, y, Z, st(w + '_planks', f))
    if kind in ('roulette', 'dice', 'chess', 'cards'):
        for i in range(-2, 3):
            for j in (-1, 0, 1):
                if abs(i) == 2 and j and kind != 'roulette': continue
                V.set(x + i, y, z + j, w + '_planks' if (i + j) % 2 or kind != 'chess' else 'quartz_block'); V.set(x + i, y + 1, z + j, ('green' if kind in ('roulette', 'cards') else 'black' if (i + j) % 2 else 'white') + '_carpet')
        if kind == 'roulette': V.set(x - 1, y + 1, z, 'heavy_weighted_pressure_plate[power=0]'); [V.set(x + 1 + (i % 2), y + 1, z + i // 2 - 1, ('red' if i % 2 else 'black') + '_carpet') for i in range(6)]
        if kind == 'dice': V.set(x, y + 1, z, 'bone_block[axis=y]' if False else 'quartz_block'); V.set(x + 1, y + 1, z, 'stone_button[face=floor,facing=north,powered=false]')
        for i in (-1, 1): seat(x + i, z + 2, 'south'); seat(x + i, z - 2, 'north')
        seat(x + 3, z, 'east'); seat(x - 3, z, 'west')
    elif kind == 'slots':
        for i in range(-3, 4): V.set(x + i, y, z, BLACK); V.set(x + i, y + 1, z, 'observer[facing=south,powered=false]' if i % 2 else 'dispenser[facing=south,triggered=false]'); V.set(x + i, y + 2, z, [SEA, 'redstone_lamp[lit=true]', LIGHT][i % 3]); seat(x + i, z + 1, 'south') if i % 2 else None; seat(x + i, z - 1, 'north') if i % 2 == 0 else None
    elif kind == 'bar':
        for i in range(-3, 4): V.set(x + i, y, z + 1, w + '_planks'); V.set(x + i, y + 1, z + 1, sb('polished_blackstone')) if i % 3 else V.set(x + i, y + 1, z + 1, 'candle[candles=3,lit=true,waterlogged=false]'); V.set(x + i, y, z - 1, 'barrel[facing=south,open=false]'); V.set(x + i, y + 1, z - 1, g + '_stained_glass'); V.set(x + i, y + 2, z - 1, LIGHT if i % 3 == 0 else sb(w + '_planks')); seat(x + i, z + 2, 'south') if i % 2 else None
    elif kind == 'aqua':
        for i in range(-2, 3):
            for j in (-1, 0, 1):
                e = abs(i) == 2 or j
                for h in range(4): V.set(x + i, y + h, z + j, 'light_blue_stained_glass' if e and 0 < h < 3 else 'dark_prismarine' if h == 0 else SEA if h == 3 and not e else 'dark_prismarine' if h == 3 else 'water[level=0]')
        V.set(x, y, z, SEA)
    elif kind == 'stage':
        for i in range(-3, 4):
            for j in range(-2, 2): V.set(x + i, y, z + j, sb(w + '_planks', 'top') if abs(i) == 3 or j == 1 else w + '_planks')
        [V.set(x + i, y + h, z - 2, a + '_wool' if i % 2 else b + '_wool') for i in range(-3, 4) for h in range(1, 5)]; V.set(x - 1, y + 1, z, 'note_block[instrument=harp,note=0,powered=false]'); V.set(x + 1, y + 1, z - 1, 'jukebox[has_record=false]'); [seat(x + i, z + 3, 'south') for i in range(-3, 4, 2)]
    elif kind == 'bank':
        for i in range(-2, 3): V.set(x + i, y, z, 'iron_block' if i % 2 else GOLD); V.set(x + i, y + 1, z, 'iron_bars' if i % 2 else 'raw_gold_block'); V.set(x + i, y + 2, z, sb('smooth_quartz'))
        [V.set(x + i, y, z + 2, 'lectern[facing=south,has_book=false,powered=false]') for i in (-1, 1)]
    elif kind == 'arena':
        for i in range(-2, 3):
            for j in range(-2, 3): V.set(x + i, y, z + j, sb('polished_blackstone')) if max(abs(i), abs(j)) == 2 else V.set(x + i, y, z + j, sb(CREAM.replace('_bricks', '_block')))
        for i in (-2, 2): [(V.set(x + i, y + 1, z + j, GOLD), V.set(x + i, y + 2, z + j, LIGHT)) for j in (-2, 2)]


def shaft(V, y, h, top=False):
    """The middle: lifts of water, stairs about them, for one storey from the floor y."""
    x, z, r, a = V.x, V.z, V.r, V.t; V.rise(r <= 13.4, y, y + h - 1, 'air'); V.rise((r <= 6.6), y, y + h - 1, 'white_stained_glass'); V.rise(r <= 1.5, y, y + h - 1, GOLD); V.lay(y, (r <= 14.6) & (r > 13.2), GOLD)
    for i, b in enumerate((math.pi / 8, 3 * math.pi / 8)):
        X, Z = round(4.6 * math.cos(b)), round(4.6 * math.sin(b)); V.rise(np.maximum(np.abs(x - X), np.abs(z - Z)) < .6, y, y + h - 1, 'bubble_column[drag=%s]' % ('true' if i else 'false'))
        U, W = (X + 1, Z) if i == 0 else (X, Z + 1); F = 'south' if i == 0 else 'east'                                     # a sign holds the water where one steps out
        for v in (1, 2): V.set(U, y + v, Z if i == 0 else W, 'cherry_wall_sign[facing=%s,waterlogged=false]' % F) if False else V.set(U, y + v, W, 'birch_wall_sign[facing=%s,waterlogged=false]' % F); V.rise((np.abs(x - U) < .6) & (z > W) if i else (np.abs(z - W) < .6) & (x > U) & (r < 8), y + v, y + v, 'air') if v < 3 else None
        V.set(U, y + 3, W, SEA)
    V.lay(y, (r <= 8.6) & (r > 5.6), 'polished_blackstone', 'air'); V.lay(y, (r <= 8.6) & (r > 6.6), 'polished_blackstone')
    if not top:                                                         # a quarter turn up: treads of stairs, their underside a slope of slabs
        n = h
        for i in range(n):
            t0, t1 = i / n * math.pi / 2, (i + 1) / n * math.pi / 2; m = (r > 8.6) & (r <= 13.2) & (a >= t0) & (a < t1 + (.02 if i == n - 1 else 0)); f = 'south' if (t0 + t1) / 2 < math.pi / 4 else 'west'; V.lay(y + 1 + i, m, st('quartz_bricks' if False else 'smooth_quartz', f)); V.lay(y + i, m, WHITE if i else 'polished_blackstone')
        V.lay(y, (r > 8.6) & (r <= 13.2), 'polished_blackstone', 'air') if False else None
    V.lay(y, (r > 8.6) & (r <= 13.2) & (a < math.pi / 14), 'polished_blackstone')


def prow(V, n, y, h, R, last=False):
    """Eight ribs of building, two to a quarter: those between the axes stop earlier than those on them, so the outline climbs in steps to the crown."""
    x, z = V.x, V.z
    for i, b in enumerate((0, math.pi / 4, math.pi / 2)):
        if i == 1 and n > 34: continue
        L = x * math.cos(b) + z * math.sin(b); M = np.abs(-x * math.sin(b) + z * math.cos(b)); t = (n - 1) % 10 if n <= 40 else n - 41; out = 9 if i != 1 else 7; w = 7.5 if i != 1 else 5.5; m = (L > R - 2) & (V.r > R - 1.4) & (L <= R + out - np.maximum(0, M - w + 3)) & (M <= w); e = m & ~((L <= R + out - 1.2 - np.maximum(0, M - w + 3)) & (M <= w - 1.1))
        V.rise(m, y, y + h - 1, 'air'); V.lay(y, m, 'polished_blackstone'); V.rise(e, y, y + h - 1, 'quartz_bricks'); V.rise(e & (M < 2.2), y, y + h - 1, 'black_stained_glass'); V.rise(e & (M < .6), y, y + h - 1, LIGHT); V.rise(e & (np.abs(M - 2.8) < .6), y, y + h - 1, GOLD); V.rise(e & (M > w - 1.6), y, y + h - 1, 'quartz_pillar[axis=y]'); V.rise(e & (np.abs(M - 4.4) < .6) & (i != 1), y + 3, y + h - 3, 'black_stained_glass')
        V.rise((V.r <= R) & (V.r > R - 1.4) & (M < 2), y + 1, y + 4, 'air')


def storey(n, y, h, R, below):
    """The n-th: a quarter of it. A lobby about the shaft, halls cut by walls that run outward, a gallery along the glass."""
    T = THEME[(n * 7 + n // 10 * 3) % 10]; r_ = random.Random(n); V = Vol(0, y, 0, R + 11, y + h - 1, R + 11); r, a, x, z = V.r, V.t, V.x, V.z; q = a / (math.pi / 2); A, B, wood, glass, kind = T; kind2 = THEME[(n * 3 + 2) % 10][4]
    V.lay(y, r <= R, 'polished_blackstone'); V.rise(r <= R, y + 1, y + h - 1, 'air'); star = [np.floor(r / 5) % 2 == 0, (np.floor(q * 12) + np.floor(r / 6)) % 2 == 0, (V.xi // 4 + V.zi // 4) % 2 == 0, np.abs((q * 8) % 1 - .5) * r < 3, np.floor(r / 3 - q * 8) % 3 == 0][n % 5]
    fl = (r > 14.6) & (r < R - 1); V.lay(y, fl, wood + '_planks'); V.lay(y + 1, fl & (r > 22) & (r < R - 7) & star, A + '_carpet'); V.lay(y + 1, fl & (r > 22) & (r < R - 7) & ~star, B + '_carpet' if n % 2 else A + '_carpet'); V.lay(y, fl & (r <= 22), WHITE); V.lay(y, fl & (r <= 22) & (np.abs((q * 6) % 1 - .5) * r * .26 < .7), GOLD); V.lay(y, fl & (r >= R - 7), 'polished_andesite'); V.lay(y, fl & (np.abs(r - 22) < .6), GOLD)
    # the ceiling: coffers, a ring of light at the lobby and one along the halls
    top = y + h - 1; V.lay(top, r <= R - 1, 'smooth_quartz' if n % 3 else wood + '_planks'); V.lay(top - 0, fl & (np.abs((r - 18) % 14 - 7) < .8) & (np.floor(q * 24) % 2 == 0), LIGHT); V.lay(top, (np.abs(r - 18) < 1), LIGHT if n % 2 else SEA); V.lay(top, fl & (np.abs(q * 8 % 1 - .5) * r * .2 < .35) & (r > 23), GOLD)
    if h > 12: V.lay(top - 1, (r > 24) & (r < R - 8) & (np.abs((r - 24) % 9 - 4.5) < 1), wood + '_planks')
    # walls between the halls, with an opening in the middle of each; piers
    cuts = [(0,), (.5,), (0, .5), (.33, .67), (0, .33, .67)][n % 5]
    for c in cuts:
        d = np.abs((q - c) * r * math.pi / 2) if c else np.minimum(np.abs(z), np.abs(x)); w = (d < .8) & (r > 24) & (r < R - 6); V.rise(w, y + 1, top - 1, CREAM); V.rise(w & (np.floor(r) % 5 == 0), y + 1, top - 1, 'quartz_pillar[axis=y]'); V.rise(w & (np.abs(r - (24 + R - 6) / 2) < 3.2), y + 1, y + 4, 'air'); V.rise(w & (np.abs(r - (24 + R - 6) / 2) < 3.2), y + 5, y + 5, GOLD); V.rise(w & (np.floor(r) % 5 == 2), y + 3, y + 5, glass + '_stained_glass')
    for i in range(1, 8, 2):
        b = i * math.pi / 16
        for q0 in (23, R - 8): X, Z = q0 * math.cos(b), q0 * math.sin(b); m = np.maximum(np.abs(x - X), np.abs(z - Z)); V.rise(m < 1.1, y + 1, top - 1, 'quartz_pillar[axis=y]'); V.rise(m < 1.6, y + 1, y + 1, GOLD); V.rise(m < 1.6, top - 1, top - 1, GOLD)
    # tables, wherever there is room for one
    busy = np.zeros(r.shape, bool)
    for q0 in range(30, R - 11, 9):
        k = max(1, int(q0 * math.pi / 2 / 11))
        for i in range(k):
            b = (i + .5) / k * math.pi / 2; X, Z = round(q0 * math.cos(b)), round(q0 * math.sin(b)); lo = (slice(Z - 3, Z + 4), slice(X - 4, X + 5)); L = V.a[1 + 1][lo]
            if X - 4 < 0 or Z - 3 < 0 or L.size == 0 or busy[lo].any() or (L != V.id('air')).any(): continue
            busy[lo] = True; V.a[1][lo] = V.id(A + '_carpet'); table(V, kind if (i + q0) % 4 else kind2, X, Z, y + 1, T, i)
            yy = top - 1; V.set(X, yy, Z, 'chain[axis=y,waterlogged=false]'); V.set(X, yy - 1, Z, LIGHT if h > 11 else lamp(True)); [V.set(X + u, yy - 1, Z + w_, 'dark_oak_fence' if False else 'iron_bars[east=true,north=true,south=true,waterlogged=false,west=true]') for u, w_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    # the counter in the lobby, seats along the glass
    for i in range(6): b = (i + 1.5) / 8 * math.pi / 2; X, Z = round(18.5 * math.cos(b)), round(18.5 * math.sin(b)); V.set(X, y + 1, Z, 'quartz_block' if i % 5 else 'lectern[facing=west,has_book=false,powered=false]'); V.set(X, y + 2, Z, sb('polished_blackstone')) if i % 5 else None
    for i in range(int(R * .3)): b = (i + .5) / int(R * .3) * math.pi / 2; X, Z = round((R - 4) * math.cos(b)), round((R - 4) * math.sin(b)); V.set(X, y + 1, Z, st(wood + '_planks', 'west' if b < .78 else 'north') if i % 3 else 'potted_fern' if i % 2 else 'flower_pot' if False else 'potted_azalea_bush')
    if n % 5 == 0: V.set(26, y + 1, 26, 'chest[facing=north,type=single,waterlogged=false]', dict(id='minecraft:chest', LootTable='minecraft:chests/woodland_mansion'))
    # the skin: piers of white stone that run up unbroken, dark glass between them, in every bay one thin line of light from foot to setback; at the eight points of the compass a prow stands out, and rises past the setback
    N = 24; k = np.abs((q * N / 4 * 2 + .5) % 1 - .5) * r * math.pi / N; mid = np.abs((q * N / 4 * 2) % 1 - .5) * r * math.pi / N; skin = (r <= R) & (r > R - 1.3); fin = (r <= R + 1.5) & (r > R - 1.3) & (k < .9); V.rise(skin, y, top, 'black_stained_glass'); V.rise(skin & (mid < 1.7), y, top, 'gray_stained_glass'); V.rise(skin & (mid < .5) & (V.r > R - 1.3), y, top, LIGHT if n % 10 else GOLD); V.lay(y, skin & (mid >= .5), BLACK); V.lay(top, skin & (mid >= .5), BLACK); V.rise(fin, y, top, 'quartz_pillar[axis=y]'); prow(V, n, y, h, R)
    shaft(V, y, h); return V


def terrace(y, R, R2, n):
    """Where the tower steps in: a garden round it behind a parapet, and on each prow of the storeys below a lantern."""
    V = Vol(0, y - 2, 0, R + 13, y + 40, R + 13); r, a, x, z = V.r, V.t, V.x, V.z; q = a / (math.pi / 2); o = (r <= R + 1.5) & (r > R2 + 1.6); near = np.minimum(np.abs(x), np.abs(z)) < 8.2; near |= (np.abs(x - z) / 1.4142 < 6.2) & (n <= 34)
    V.lay(y - 1, (r <= R + 2.4) & (r > R - 1) & ~near, GOLD); V.lay(y, o & ~near, 'polished_andesite'); e = (r <= R + 1.5) & (r > R + .4) & ~near; V.lay(y, e, GOLD); V.lay(y + 1, e, 'quartz_bricks'); V.lay(y + 2, e & (np.floor(q * 60) % 2 == 0), BLACK); bed = (np.abs(r - (R + R2) / 2 - 1) < 1.2) & (np.floor(q * 24) % 3 != 0) & o & ~near; V.lay(y + 1, bed, 'moss_block'); V.lay(y + 2, bed & ((V.xi + V.zi) % 2 == 0), 'flowering_azalea')
    for i, b in enumerate((0, math.pi / 4, math.pi / 2)):
        if n > 41 or i == 1 and n > 34: continue
        L = x * math.cos(b) + z * math.sin(b); M = np.abs(-x * math.sin(b) + z * math.cos(b)); out = 9 if i != 1 else 7; w = 7.5 if i != 1 else 5.5
        for k in range(0, 34 if i != 1 else 24):                        # each prow ends in steps, and a thin blade
            t = k / (34. if i != 1 else 24.); W = w * (1 - t) ** 1.1 if k > 3 else w; O = R + out - (out + 0) * t ** 1.6 * .5; I = R - 4 + 8 * t; m = (M <= W) & (L <= O - np.maximum(0, M - W + 2)) & (L >= I) & (r > R2 + 1.6); g = m & ((M > W - 1.1) | (L > O - 1.2)); V.lay(y + k, m, 'polished_blackstone' if k == 0 else 'quartz_bricks'); V.lay(y + k, g, 'quartz_pillar[axis=y]'); V.lay(y + k, m & (M < .7), LIGHT if k % 3 else GOLD); V.lay(y + k, g, GOLD) if k in (3, 12, 22) else None
    return V


def podium():
    """The foot: a hall sixteen high with an arcade all round, four fan-shaped wings between the four great doors, and the square's first ring."""
    V = Vol(0, -3, 0, 114, PODIUM + 8, 114); r, a, x, z = V.r, V.t, V.x, V.z; q = a / (math.pi / 2); wing = 110 - 16 * (np.minimum(np.abs(x), np.abs(z)) < 20); u = np.minimum(np.abs(x), np.abs(z))
    V.rise(r <= 112, -3, -1, 'smooth_stone'); V.lay(0, r <= 112, 'polished_andesite'); m = r <= wing
    for y in range(1, PODIUM + 1):
        s = m & (r > wing - 2.4); k = np.abs((q * 20 + .5) % 1 - .5) * r * math.pi / 40; V.lay(y, m, 'air'); V.lay(y, s, CREAM if y > 1 else BLACK); V.lay(y, s & (k > 1.3) & (y > 1) & (y < 12 - (3 - np.minimum(k, 3)) ** 2 * .5), 'orange_stained_glass' if y % 4 else GOLD); V.lay(y, (r <= wing + 1) & (r > wing - 2) & (k < .9) & (u > 21), GOLD if y in (1, 13) else 'quartz_pillar[axis=y]')
        if y in (13, 14): V.lay(y, (r <= wing + 1.5) & (r > wing - 2.4), GOLD if y == 13 else BLACK)
        d = (u <= 9 * (1 - max(0, (y - 6) / 7) ** 2.2)) if y < 13 else None
        if d is not None: V.lay(y, d & (r > 90) & (r < 98), 'air')
        V.lay(y, (u <= 12) & (u > 10) & (r > 92) & (r < 97), GOLD) if y < 14 else None
    V.lay(PODIUM, r <= 82, 'air'); V.lay(PODIUM, m & (r > 81), WHITE); V.lay(PODIUM - 1, m & (r > 26) & (r < wing - 3), WHITE); V.lay(PODIUM - 1, m & (np.abs((r - 30) % 12 - 6) < .8) & (r > 30) & (r < wing - 4) & (np.floor(q * 40) % 2 == 0), LIGHT)
    f = m & (r > 14) & (r < wing - 2); V.lay(0, f, 'polished_blackstone'); V.lay(0, f & (np.floor(q * 16) % 2 == 0), 'smooth_quartz'); V.lay(0, f & (np.abs((q * 16 + .5) % 1 - .5) * r * math.pi / 32 < .7), GOLD); V.lay(0, f & (np.abs(r - 30) < 1), GOLD); V.lay(0, f & (np.abs(r - 66) < 1), GOLD); V.lay(1, (u < 5) & (r > 16) & (r < 94), 'red_carpet'); V.lay(1, (np.abs(u - 5) < .6) & (r > 16) & (r < 94), 'yellow_carpet')
    for q0, n in ((34, 3), (52, 4), (74, 6)):
        for i in range(n): b = (i + .5) / n * math.pi / 2; X, Z = q0 * math.cos(b), q0 * math.sin(b); p = np.hypot(x - X, z - Z); V.rise(p < 2.3, 1, PODIUM - 2, 'quartz_pillar[axis=y]'); V.rise(p < 3, 1, 1, GOLD); V.rise(p < 3.2, PODIUM - 2, PODIUM - 2, GOLD)
    for i in range(6):                                                  # stalls and beginners' tables
        b = (i + 1.2) / 7.4 * math.pi / 2
        for q0 in (43, 62, 84): X, Z = round(q0 * math.cos(b)), round(q0 * math.sin(b)); table(V, ['roulette', 'cards', 'slots', 'bar', 'dice', 'stage'][(i + q0) % 6], X, Z, 1, THEME[(i * 3 + q0) % 10], i) if min(X, Z) > 9 else None
    e = m & (r > wing - 1.2); V.lay(PODIUM + 1, e, GOLD); V.lay(PODIUM + 2, e & (np.floor(q * 80) % 2 == 0), BLACK); shaft(V, 0, PODIUM); V.lay(0, (r <= 13.4) & (r > 8.6), BLACK)
    for i, b in enumerate((math.pi / 8, 3 * math.pi / 8)): V.set(round(4.6 * math.cos(b)), 0, round(4.6 * math.sin(b)), 'magma_block' if i else 'soul_sand')
    return V


def crown(y0):
    """Over the forty-ninth: the fiftieth in its glass, the fighting floor flung out to seventy-five all round, and the crown."""
    V = Vol(0, y0 - 14, 0, 80, y0 + 176, 80); r, a, x, z = V.r, V.t, V.x, V.z; q = a / (math.pi / 2)
    for y in range(y0 - 14, y0):                                        # what carries it: ribs that spread
        t = (y - y0 + 14) / 14; R = 50 + 25 * t ** 1.8; k = np.abs((q * 6 + .5) % 1 - .5) * r * math.pi / 12; V.lay(y, (r <= R) & (r > 50.5) & (k < 1.2), GOLD); V.lay(y, (r <= R) & (r > R - 2.2) & (r > 50.5), BLACK); V.lay(y, (r <= R) & (r > R - 1.2) & (r > 50.5) & ((y - y0) % 4 == 0), LIGHT)
    f = (r <= 75) & (r > 45); V.lay(y0, f, BLACK); V.lay(y0, f & (np.floor(q * 9 + .5) % 2 == 0), 'red_concrete'); V.lay(y0, f & (np.floor(q * 9 + .5) % 2 == 1), 'black_concrete'); V.lay(y0, (np.abs(q * 9 % 1 - .5) * r * .17 > r * .087 - .7) & f, GOLD); V.lay(y0, f & (np.abs(r - 56) < .8), GOLD); V.lay(y0, f & (np.abs(r - 68) < .8), GOLD); V.lay(y0, f & (r > 73), WHITE); V.lay(y0 + 1, f & (r > 73.8), GOLD); V.lay(y0 + 2, f & (r > 73.8) & (np.floor(q * 60) % 2 == 0), GOLD)
    # inside, the crowned seat: open to the ring by eight arches
    for y in range(y0, y0 + 25):
        v = y - y0; k = np.abs((q * 6 + .5) % 1 - .5) * r * math.pi / 12; s = (r <= 45.5) & (r > 43); V.lay(y, r <= 43, 'air') if v else V.lay(y, r <= 43, WHITE); V.lay(y, s, BLACK if v < 2 else 'black_stained_glass'); V.lay(y, s & (k < 1.4), GOLD); m = np.abs((q * 6) % 1 - .5) * r * math.pi / 12; V.lay(y, s & (m < 4 * (1 - max(0, (v - 9) / 7) ** 2)) & (v > 0), 'air') if v < 16 else None; V.lay(y, s & (v % 8 == 0), GOLD) if v in (16, 24) else None
    V.lay(y0, (r <= 43) & (np.floor(q * 9 + .5) % 2 == 0) & (r > 20), 'red_concrete'); V.lay(y0, (r <= 43) & (np.floor(q * 9 + .5) % 2 == 1) & (r > 20), 'black_concrete'); V.lay(y0, (r <= 43) & (r > 20) & ((np.abs(r - 32) < .7) | (np.abs(r - 21) < 1) | (r > 42)), GOLD); V.lay(y0, r <= 20, 'polished_blackstone'); V.lay(y0, (r <= 20) & (np.abs((q * 4 + .5) % 1 - .5) * r * .39 < .8), GOLD)
    for b in (math.pi / 4,): X, Z = 30 * math.cos(b), 30 * math.sin(b); p = np.hypot(x - X, z - Z); V.rise(p < 1.6, y0 + 1, y0 + 23, GOLD); V.rise(p < 2.6, y0 + 1, y0 + 1, BLACK); V.rise(p < 2.6, y0 + 23, y0 + 23, BLACK)
    V.lay(y0 + 24, r <= 45.5, WHITE); V.lay(y0 + 24, (r < 43) & (np.abs(r % 10 - 5) < .9) & (np.floor(q * 16) % 2 == 0), LIGHT); V.lay(y0 + 24, (r < 9), 'glass')
    # the crown itself: seven tiers of arches, each set back into the one below, sunbursts of light in them; then the needle
    y1 = y0 + 24; R = 47.
    for tier in range(8):
        h = 18 - tier; R2 = R * .76 - 1; N = 3 if tier < 5 else 2
        for v in range(h + 1):
            y = y1 + v; m = np.abs((q * N) % 1 - .5) * r * math.pi / 2 / N; half = R * math.pi / 4 / N * .97; top_ = h * np.sqrt(np.clip(1 - (m / half) ** 2.0, 0, 1)); s_ = (r <= R) & (r > R - 2.4) & (v <= top_); V.lay(y, s_, 'quartz_bricks'); V.lay(y, s_ & (v > top_ - 1.6), GOLD); ray = np.arctan2(v + .5, m + .01) / (math.pi / 2) * 6; V.lay(y, s_ & (v <= top_ - 1.6) & (np.abs(ray % 1 - .5) < .22) & (np.hypot(m, v) > 3) & (np.floor(ray) % 2 == 0), GOLD); V.lay(y, s_ & (v <= top_ - 1.6) & (np.abs(ray % 1 - .5) < .22) & (np.hypot(m, v) > 5) & (np.floor(ray) % 2 == 1), LIGHT if tier % 3 == 0 else 'polished_blackstone'); V.lay(y, s_ & (np.hypot(m, v) <= 2.6), GOLD); V.lay(y, (r <= R - 2.4) & (r > R2 - 3), BLACK) if v == 0 else None
            c_ = (r <= R2 + 1.5 + (R - R2 - 4) * (1 - v / h) ** .7) & (r > R2 - 2.4); V.lay(y, c_, 'polished_blackstone', 'none') if v < h - 6 else None
        y1 += h - 6; R = R2
    for y in range(y1, min(y1 + 84, y0 + 170)): t = (y - y1) / 84; w = 4.6 * (1 - t) ** 1.2 + .5; V.lay(y, V.o <= w, 'quartz_bricks' if y % 9 else GOLD); V.lay(y, (V.o <= w + .4) & ((np.abs(x) < .6) | (np.abs(z) < .6)), LIGHT if y % 9 else GOLD)
    return V


def seat():
    """The king of gamblers' table, in the middle of the fiftieth: a wheel nine across, a throne behind it."""
    d = D(8)
    for x in range(-5, 6):
        for z in range(-5, 6):
            q = math.hypot(x, z)
            if q < 5.4: a = math.atan2(z, x); d.set(x, 1, z, 'dark_oak_planks' if q < 4.5 else sb('dark_oak_planks', 'top')); d.set(x, 2, z, ('red' if int(a * 18 / math.pi + 18) % 2 else 'black') + '_carpet' if 2.6 < q < 4.5 else 'green_carpet' if q >= 4.5 else GOLD if q < .8 else 'dark_oak_slab[type=bottom,waterlogged=false]')
    d.set(0, 3, 0, 'end_rod[facing=up]')
    for x in (-3, 0, 3): d.set(x, 1, 7, st('crimson_planks', 'south'))
    d.box(-3, 1, -13, 3, 1, -9, 'polished_blackstone'); [d.set(x, 1, -8, st('polished_blackstone', 'north')) for x in range(-3, 4)]; d.box(-2, 2, -13, 2, 9, -13, GOLD); d.box(-1, 3, -13, 1, 8, -13, 'red_wool'); d.set(0, 2, -12, st('crimson_planks', 'north')); d.set(-1, 2, -12, GOLD); d.set(1, 2, -12, GOLD); [d.set(x, 10 + 2 - abs(x), -13, GOLD) for x in range(-2, 3)]
    for s in (-1, 1): d.chest(s * 3, 2, -12, 'south', 'chests/end_city_treasure'); d.box(s * 5, 1, -11, s * 6, 2, -10, GOLD); d.set(s * 5, 3, -10, 'raw_gold_block')
    return d.done()


def build(c, x, y, z):
    S, top = storeys(); stand(c, 'podium', podium(), x, y, z, (0, 1, 2, 3)); prev = 110
    for n, (h0, h, R) in enumerate(S[:-1], 1):
        stand(c, 'f%d' % n, storey(n, h0, h, R, prev), x, y, z, (0, 1, 2, 3))
        if n in (11, 21, 31, 41): stand(c, 'terrace%d' % n, terrace(h0, S[n - 2][2], R, n), x, y, z, (0, 1, 2, 3))
        prev = R
    stand(c, 'crown', crown(S[-1][0]), x, y, z, (0, 1, 2, 3)); c.draw('seat', seat()); c.stand('seat', x, y + S[-1][0], z); return S


if __name__ == '__main__':
    import os
    import time
    from metro import City, look, table as colours
    t = time.time(); c = City('x', 260, 0, 896, 'stone'); c.H[:] = 96; c.C[:] = c.col([(0, 0, 'smooth_stone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); F = build(c, 0, 96, 0); print(round(time.time() - t, 1), 's', len(c.tpl), 'pieces', len(c.places), F[-1])
    raw = '/tmp/pp.raw'; c.raw(raw, colours()); y = 96 + F[6][0]; look(raw, [(S + 'pp_a.png', (420, 330, 830), (0, 400, 0), 56, (1000, 1000), 3), (S + 'pp_b.png', (90, 108, 185), (0, 200, 0), 74, (1000, 1000), 3), (S + 'pp_c.png', (36, y + 5, 60), (-10, y + 4, 10), 84, (1000, 800), 4), (S + 'pp_d.png', (60, 96 + F[-1][0] + 14, 52), (-10, 96 + F[-1][0] + 14, -10), 80, (1000, 800), 4)], 'night'); print(round(time.time() - t, 1), 's')
