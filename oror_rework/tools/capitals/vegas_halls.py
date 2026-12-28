"""What each great house of the city of play has within that no other has (r118, the user: "内装って建築も重要だからね", "デザインは統一しないでね"): over the gaming floor its own ceiling, in the middle something to walk round, words hung over the ways.
As the real ones do it: a sky painted over a street, a garden under flowers of glass, a tent, a tavern, water in a drum of glass. Nothing alive among it."""
import math

import numpy as np

from kit3 import st
from vegas_kit import AMBER, COOL, G, GREEN, PINK, ROSY, WARM, C, car, disc, leaf, palm, write

GOLD, QZ, PIL = 'gold_block', 'smooth_quartz', 'quartz_pillar[axis=y]'
down = 'end_rod[facing=down]'; hung = 'lantern[hanging=true,waterlogged=false]'; chain = 'chain[axis=y,waterlogged=false]'
hsh = lambda a, b, n: ((a * 7919) ^ (b * 104729) ^ (a * b * 31)) % n
# name: the middle x, z, how wide the round place is, the hall's height, its ceiling, its middle, the words
HALLS = {
    'pyramid': (0, 0, 14, 11, 'stars', 'obelisk', 'SLOTS'), 'castle': (8, 26, 13, 13, 'beams', 'tavern', 'TAVERN'), 'skyline': (30, 0, 13, 14, 'strings', 'street', 'DELI'), 'lakeside': (-20, 0, 14, 13, 'blossom', 'garden', 'GARDEN'),
    'paris': (14, -34, 13, 13, 'sky', 'pavilion', 'CAFE'), 'emerald': (40, 0, 14, 15, 'crystal', 'bar', 'POKER'), 'chips': (14, 0, 14, 13, 'roulette', 'dice', 'DICE'), 'rome': (-6, -50, 14, 14, 'coffer', 'fountain', 'FORUM'),
    'venice': (-4, 0, 14, 13, 'dusk', 'canal', 'CANAL'), 'volcano': (-20, 0, 11, 12, 'lava', 'aquarium', 'AQUA'), 'bronze': (10, 0, 13, 12, 'parasols', 'tree', 'LOTUS'), 'bigtop': (0, 0, 13, 13, 'tent', 'ring', 'CIRCUS'), 'lyre': (16, 0, 13, 13, 'waves', 'stage', 'LIVE')}


def dress(V, name):
    cx, cz, R, h, top, mid, word = HALLS[name]; x, z = V.xi - cx, V.zi - cz; r = np.hypot(x, z); floor = V.a[0 - V.y0]; ok = np.isin(floor, [V.pid[s] for s in ('polished_blackstone', GOLD) if s in V.pid]) & (V.a[h - V.y0] > 0); I = ok
    ceiling(V, I, x, z, r, h, top, R); M = I & (r <= R)
    if mid != 'obelisk': V.rise(M, 1, h - 2, 'air')
    V.lay(0, M, 'polished_blackstone'); V.lay(1, M & (r > R - 1.2), GOLD) if False else None; V.lay(0, M & (r > R - 1.2), GOLD); middle(V, M, x, z, r, h, mid, cx, cz, R)
    n = sum(1 for ch in word) * 6 + 2
    for s in (-1, 1):                                                   # the words, over the ways to the middle: seen from the doors and from behind
        X = cx + s * (R + 3)
        if 0 <= X - V.x0 < V.w and I[round(cz) - V.z0, X - V.x0]: write(V, word, X, h - 8, cz, 'east' if s > 0 else 'west', '~' + dict(SLOTS='orange', TAVERN='yellow', DELI='red', GARDEN='lime', CAFE='light_blue', POKER='green', DICE='red', FORUM='yellow', CANAL='pink', AQUA='cyan', LOTUS='magenta', CIRCUS='yellow', LIVE='blue')[word])
    return V


def ceiling(V, I, x, z, r, h, kind, R):
    lay = V.lay; a = np.degrees(np.arctan2(z, x)) % 360
    def glass(cols, every=3): lay(h, I, 'white_concrete'); lay(h, I & (x % every == 1) & (z % every == 1), COOL); [lay(h - 1, I & (cols == i), G(c)) for i, c in enumerate(PAL)]
    if kind in ('sky', 'dusk'):                                         # the sky painted over a street, lit from behind
        cl = np.sin(x * .19 + 1.1 * np.sin(z * .09)) + np.sin(z * .23 + x * .06) + .6 * np.sin((x + z) * .31); PAL = ('light_blue', 'white', 'cyan') if kind == 'sky' else ('purple', 'pink', 'magenta', 'orange')
        glass(np.where(cl > 1.1, 1, np.where(cl < -1.5, 2, 0)) if kind == 'sky' else np.where(cl > 1.0, 1, np.where(cl < -1.3, 3, np.where(cl > .3, 2, 0))))
    elif kind == 'blossom':                                             # flowers of glass, one beside the other
        PAL = ('white', 'red', 'orange', 'yellow', 'light_blue', 'magenta', 'lime'); u, v = x % 12 - 6, z % 12 - 6; q = np.hypot(u, v); t = np.arctan2(v, u); k = (x // 12 * 3 + z // 12 * 5) % 5; glass(np.where(q < 1.3, 3, np.where(q < 3.6 + 1.7 * np.cos(t * 6), 1 + k, np.where(q < 5.6, 6, 0))), 2)
    elif kind == 'waves': PAL = ('blue', 'light_blue', 'magenta', 'purple', 'pink'); glass(np.floor((np.sin(x * .16) * 5 + z * .55 + np.sin(z * .1) * 4) % 5).astype(int))
    elif kind == 'stars':
        lay(h, I, 'black_concrete'); lay(h, I & ((x + z) % 14 == 0) | I & ((x - z) % 14 == 0), GOLD); s = hsh(x, z, 29); lay(h, I & (s == 0), COOL); lay(h - 1, I & (s == 7), down)
    elif kind == 'beams':                                               # a hall of the old kind: great timbers, braces, lamps on chains, cloths
        lay(h, I, 'dark_oak_planks'); b = z % 9 == 0; [lay(h - k, I & b, 'spruce_log[axis=x]') for k in (1, 2)]; [lay(h - 2 - k, I & b & np.isin(x % 18, (k, 18 - k)), 'spruce_planks') for k in (1, 2, 3)]; lay(h - 1, I & (x % 18 == 0), 'spruce_log[axis=z]')
        l = I & (z % 9 == 4) & (x % 9 == 4); lay(h - 1, l, chain); lay(h - 2, l, chain); lay(h - 3, l, hung)
        for q in (3, 4, 5): f = I & b & (x % 18 >= 7) & (x % 18 <= 11) & ((q < 5) | (x % 18 != 9)); lay(h - q, f, np.nan and '' or 'red_wool'); lay(h - q, f & (x % 18 == 9), 'yellow_wool'); lay(h - q, f & (z // 9 % 2 == 0) & (x % 18 != 9), 'blue_wool')
    elif kind == 'strings':                                             # between brick walls: iron, and strings of small lamps
        lay(h, I, 'black_concrete'); lay(h - 1, I & (x % 12 == 0), 'polished_blackstone'); lay(h - 1, I & (z % 5 == 0) & (x % 12 != 0), 'chain[axis=x,waterlogged=false]'); lay(h - 2, I & (z % 5 == 0) & (x % 3 == 1), hung); lay(h, I & (x % 12 == 6) & (z % 5 == 2), WARM)
    elif kind == 'crystal':                                             # rain of light
        lay(h, I, 'smooth_quartz'); lay(h, I & (x % 8 == 0) | I & (z % 8 == 0), GOLD); lay(h, I & (np.maximum(abs(x % 8 - 4), abs(z % 8 - 4)) == 2), G('lime')); u, v = x % 16 - 8, z % 16 - 8; q = np.hypot(u, v); w = q < 4.4; lay(h - 1, I & w, GOLD); lay(h - 1, I & (q < 3.4), GREEN)
        for k in range(2, 6): lay(h - k, I & (q < 5.2 - k * .8) & ((u + v) % 2 == 0), down if k == 5 else 'lime_stained_glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]' if k % 2 else 'chain[axis=y,waterlogged=false]')
        for k in range(2, 5): lay(h - k, I & (q < .5), GREEN)
    elif kind == 'roulette':                                            # the wheel itself, over the whole room
        lay(h, I, 'dark_oak_planks'); n = np.floor(a / (360 / 37)).astype(int); w = r % 30; b = (w > 12) & (w < 24); lay(h, I & b, 'red_concrete'); lay(h, I & b & (n % 2 == 0), 'black_concrete'); lay(h, I & b & (n == 0), 'green_concrete'); lay(h, I & ((abs(w - 12) < .8) | (abs(w - 24) < .8)), GOLD); lay(h, I & (abs(w - 18) < .8) & (n % 2 == 0), WARM); lay(h, I & (w < 11) & (np.abs((a + 22.5) % 45 - 22.5) * np.maximum(w, 1) < 60), GOLD); lay(h, I & (r < 4), WARM)
    elif kind == 'coffer':                                              # marble boxes, a rose of gold in each
        lay(h, I, 'quartz_bricks'); u, v = np.abs(x % 7 - 3), np.abs(z % 7 - 3); lay(h - 1, I & ((u == 3) | (v == 3)), QZ); lay(h, I & (u + v <= 2), 'light_blue_concrete'); lay(h, I & (u + v == 1), GOLD); lay(h, I & (u + v == 0), COOL)
    elif kind == 'lava':                                                # the mountain's own underside
        c = np.abs(np.sin(x * .17 + np.sin(z * .13) * 2) + np.sin(z * .21 + np.sin(x * .11) * 2)); lay(h, I, 'blackstone'); lay(h - 1, I & (c > .5), 'smooth_basalt'); lay(h - 1, I & (c > 1.2), 'blackstone'); lay(h - 2, I & (c > 1.65), 'smooth_basalt'); lay(h, I & (c < .22), AMBER); lay(h, I & (c >= .22) & (c < .36), 'magma_block')
    elif kind == 'parasols':                                            # open parasols of every colour under a trellis
        lay(h, I, 'mangrove_planks'); lay(h, I & (x % 5 == 2) & (z % 5 == 2), WARM); lay(h - 1, I & ((x % 5 == 0) | (z % 5 == 0)), 'stripped_mangrove_wood[axis=y]'); u, v = x % 10 - 5, (z + x // 10 * 5) % 10 - 5; q = np.hypot(u, v); k = (x // 10 * 2 + (z + x // 10 * 5) // 10 * 3) % 6
        for i, c in enumerate(('red', 'orange', 'yellow', 'pink', 'light_blue', 'lime')): m = I & (k == i); lay(h - 3, m & (q < 2.3), c + '_wool'); lay(h - 4, m & (q >= 2.3) & (q < 3.7), c + '_wool'); lay(h - 4, m & (q < .5), chain); lay(h - 5, m & (q < .5), hung); lay(h - 2, m & (q < .5), chain); lay(h - 1, m & (q < .5), chain)
    elif kind == 'tent':                                                # two colours running to the mast
        n = np.floor(a / 15).astype(int) % 2; lay(h, I, 'red_wool'); lay(h, I & (n == 1), 'white_wool'); lay(h - 1, I & (r % 16 > 14), 'yellow_wool'); lay(h - 2, I & (r % 16 > 14) & (np.floor(a / 7.5).astype(int) % 2 == 0), 'yellow_wool'); lay(h, I & (r % 8 < 1) & (n == 1), WARM)


def middle(V, M, x, z, r, h, kind, cx, cz, R):
    lay, rise, put = V.lay, V.rise, lambda a, y, b, s: V.set(cx + a, y, cz + b, s); ring = lambda n, q, f=0: [(round(q * math.cos(2 * math.pi * (i + f) / n)), round(q * math.sin(2 * math.pi * (i + f) / n))) for i in range(n)]
    if kind == 'obelisk':
        for y in range(1, 34): w = 3.4 - y * .06; m = M & (np.maximum(abs(x), abs(z)) <= w); lay(y, m, 'cut_sandstone' if y % 6 else GOLD); lay(y, m & (np.maximum(abs(x), abs(z)) > w - 1) & ((x == 0) | (z == 0)) & (y % 6 != 0), GOLD if y % 6 in (2, 4) else 'lapis_block')
        for y in range(34, 37): lay(y, M & (np.maximum(abs(x), abs(z)) <= 36 - y), WARM if y == 36 else GOLD)
        lay(1, M & (r > 5.4) & (r < 6.4), GOLD); lay(1, M & (r > 6.4) & (r < 9.4), 'water[level=0]'); lay(1, M & (r >= 9.4) & (r < 10.4), 'cut_sandstone'); lay(0, M & (r > 6) & (r < 9.6), 'lapis_block')
        for a, b in ring(8, 12): V.paste(palm(6, a + b), cx + a, 0, cz + b, 0) if (a, b) in ring(4, 12) else (put(a, 1, b, 'cut_sandstone'), put(a, 2, b, WARM))
    elif kind in ('bar', 'tavern'):                                     # a counter all round, bottles on their shelves in the middle, stools
        wood, top, cloth = ('dark_oak', 'polished_blackstone', 'lime') if kind == 'bar' else ('spruce', 'barrel[facing=up,open=false]', 'red'); lay(1, M & (r > 6.4) & (r < 7.6), wood + '_planks'); lay(2, M & (r > 6.4) & (r < 7.6), 'polished_blackstone_slab[type=bottom,waterlogged=false]' if kind == 'bar' else 'spruce_slab[type=bottom,waterlogged=false]'); lay(1, M & (r < 5.6), wood + '_planks') if False else None
        [put(a, 1, b, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]' if kind == 'tavern' else 'polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]') or put(a, 2, b, cloth + '_carpet') for a, b in ring(16, 9)]
        for y in range(1, h - 2): c = M & (r < 2.6); lay(y, c, wood + '_log[axis=y]' if kind == 'tavern' else 'polished_blackstone'); y % 3 and [put(a, y, b, [G('red'), G('lime'), G('yellow'), G('light_blue'), G('orange'), G('magenta')][(i + y) % 6]) for i, (a, b) in enumerate(ring(12, 3))]; y % 3 or lay(y, M & (r < 3.7), GOLD if kind == 'bar' else 'stripped_spruce_wood[axis=y]')
        for a, b in ring(8, 7): rise(M & (x == a) & (z == b), 3, 7, GOLD if kind == 'bar' else 'spruce_log[axis=y]')
        lay(8, M & (r > 5.4) & (r < 8.6), wood + '_planks'); lay(8, M & (r > 6.4) & (r < 7.6), GREEN if kind == 'bar' else AMBER); lay(9, M & (r > 5.4) & (r < 8.6), GOLD if kind == 'bar' else 'spruce_planks'); [put(a, 7, b, hung) for a, b in ring(8, 6, .5)]
        if kind == 'tavern': [(put(a, 1, b, 'barrel[facing=up,open=false]'), put(a, 2, b, 'candle[candles=3,lit=true,waterlogged=false]')) for a, b in ring(6, 11.4, .5)]
    elif kind == 'street':                                              # a corner of the town outside: kerbs, a cab, lamps, the way down to the trains
        lay(0, M, 'gray_concrete'); lay(0, M & (abs(x) < 1) & (z % 4 < 2), 'yellow_concrete'); lay(1, M & (abs(x) > 6), 'smooth_stone_slab[type=bottom,waterlogged=false]'); V.paste(car('yellow', 'sedan'), cx - 3, 0, cz + 2, 0); V.paste(car('yellow', 'sedan'), cx + 3, 0, cz - 4, 2)
        for a, b in ((-7, -7), (7, 7), (-7, 7), (7, -7)): [put(a, y, b, 'polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]') for y in range(1, 6)]; put(a, 6, b, WARM); put(a, 7, b, 'polished_blackstone')
        for a in (9, 10, 11):
            for b in range(-3, 4): put(a, 1, b, 'air'); put(a, 0, b, 'polished_blackstone')
        for b in range(-4, 5): [put(8, y, b, 'green_concrete' if y == 1 else 'iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]') for y in (1, 2)]
        for a, b in ((8, -4), (8, 4)): [put(a, y, b, 'green_concrete') for y in (3, 4)]; put(a, 5, b, GREEN)
        for a in range(-12, -7):
            for b in range(-2, 3): put(a, 5, b, 'red_wool' if b % 2 else 'white_wool'); put(a, 1, b, 'oak_planks' if a in (-12, -8) or abs(b) == 2 else 'air'); put(a, 2, b, ['red_carpet', 'yellow_carpet', 'white_carpet'][(a + b) % 3] if a in (-12, -8) or abs(b) == 2 else 'air')
        for a, b in ((-12, -2), (-12, 2), (-8, -2), (-8, 2)): [put(a, y, b, 'oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]') for y in (3, 4)]
    elif kind == 'garden':                                              # beds in rings, and great flowers of glass on their stems
        F = ('red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'allium', 'blue_orchid', 'cornflower', 'oxeye_daisy'); a = (np.degrees(np.arctan2(z, x)) % 360) // 45; path = (abs(x) < 1.6) | (abs(z) < 1.6)
        for lo, hi, s in ((3.2, 6.2, 0), (8, 11.6, 3)):
            b = M & (r > lo) & (r < hi) & ~path; lay(0, b, 'grass_block[snowy=false]'); [lay(1, b & (a == i), F[(i + s) % 8]) for i in range(8)]; lay(1, b & ((r > hi - .9) | (r < lo + .8)), leaf('flowering_azalea' if s else 'azalea'))
        lay(0, M & path, 'polished_diorite'); lay(1, M & (r < 2.4), 'quartz_bricks'); lay(1, M & (r < 1.5), 'water[level=0]'); put(0, 2, 0, COOL)
        for i, (a, b) in enumerate(ring(8, 9.6, .5)):
            t = 4 + i * 3 % 4; c = ('red', 'yellow', 'magenta', 'orange', 'light_blue', 'pink', 'purple', 'white')[i]; [put(a, y, b, 'green_concrete') for y in range(1, t)]; put(a, t, b, WARM); [put(a + p, t, b + q, G(c)) for p in (-1, 0, 1) for q in (-1, 0, 1) if p or q]; [put(a + p, t + 1, b + q, G(c)) for p, q in ((2, 0), (-2, 0), (0, 2), (0, -2), (2, 1), (-2, 1), (1, 2), (1, -2), (2, -1), (-2, -1), (-1, 2), (-1, -2))]
    elif kind == 'pavilion':                                            # an iron kiosk among little tables, under the painted sky
        lay(0, M, 'polished_andesite'); lay(0, M & ((x + z) % 2 == 0), 'polished_diorite'); lay(1, M & (r < 5.6), 'smooth_quartz_slab[type=bottom,waterlogged=false]')
        for a, b in ring(8, 5): [put(a, y, b, 'oxidized_cut_copper' if y in (1, 6) else 'chain[axis=y,waterlogged=false]' if False else 'waxed_oxidized_copper_bulb' if False else 'dark_prismarine') for y in range(1, 7)]
        for k in range(5): lay(7 + k, M & (r < 6.4 - k * 1.5) & (r > 4.2 - k * 1.5), 'oxidized_cut_copper' if k % 2 == 0 else 'waxed_oxidized_cut_copper' if False else 'oxidized_copper') if 7 + k < h - 1 else None
        lay(6, M & (r < 1), WARM); lay(7, M & (r < 1), chain); [put(a, 2, b, 'dark_oak_planks') for a, b in ring(1, 0)]
        for i, (a, b) in enumerate(ring(8, 9.4, .5)): put(a, 1, b, 'dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]'); put(a, 2, b, ('red', 'white')[i % 2] + '_carpet'); put(a + 1, 1, b, st('birch_planks', 'east')); put(a - 1, 1, b, st('birch_planks', 'west'))
        for a, b in ring(4, 12, .5): [put(a, y, b, 'polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]') for y in range(1, 5)]; put(a, 5, b, WARM)
    elif kind == 'dice':                                                # two dice taller than a man, on stacks of chips
        for s, (a, b), col, dot in ((5, (-5, -3), 'red_concrete', COOL), (5, (3, 4), 'white_concrete', 'black_concrete')):
            lay(1, M & (np.hypot(x - a, z - b) < 5), 'gold_block' if False else ('blue_concrete' if s else '')); lay(1, M & (np.hypot(x - a, z - b) < 5) & (np.floor(np.degrees(np.arctan2(z - b, x - a)) / 30) % 2 == 0), 'white_concrete')
            for p in range(-3, 4):
                for q in range(-3, 4):
                    for y in range(7): e = abs(p) == 3, abs(q) == 3, y in (0, 6); sum(e) and sum(e) < 3 and put(a + p, 2 + y, b + q, col)
            for u, v in ((-1, 1), (1, 5), (-1, 5), (1, 1), (0, 3)): put(a + 3, 2 + v, b + u * 1, dot); put(a - 3, 2 + v, b + u, dot); (u, v) != (0, 3) and (put(a + u, 2 + v, b + 3, dot), put(a + u, 2 + v, b - 3, dot))
        for i, (a, b) in enumerate(ring(6, 11.4)): [[put(a + p, y, b + q, C(('green', 'purple', 'orange', 'black', 'blue', 'red')[i]) if (p + q + y) % 2 else 'white_concrete') for p in (-1, 0, 1) for q in (-1, 0, 1) if abs(p) + abs(q) < 2] for y in range(1, 3 + i % 3)]
    elif kind == 'fountain':                                            # three basins of marble one over the other
        for q, y in ((9, 1), (5, 3), (2.6, 5)): lay(y, M & (r <= q) & (r > q - 1.2), 'quartz_bricks'); lay(y, M & (r <= q - 1.2), 'water[level=0]'); lay(y - 1, M & (r <= q), QZ if y > 1 else 'prismarine_bricks')
        rise(M & (r < 1.2), 1, 6, PIL); put(0, 7, 0, COOL); [put(a, 2, b, COOL) for a, b in ring(8, 8.4)]
        for i, (a, b) in enumerate(ring(8, 12, .5)): rise(M & (np.hypot(x - a, z - b) < 1.2), 1, h - 2, PIL); lay(1, M & (np.hypot(x - a, z - b) < 1.9), 'chiseled_quartz_block'); lay(h - 2, M & (np.hypot(x - a, z - b) < 1.9), GOLD)
    elif kind == 'canal':                                               # the water through the house, a bridge, boats at their posts
        w = abs(x) <= 3; lay(0, M & w, 'water[level=0]'); lay(-1, M & w, 'dark_prismarine'); lay(0, M & (abs(x) == 4), 'chiseled_stone_bricks'); lay(1, M & (abs(x) == 4) & (z % 4 == 0), 'white_concrete'); lay(2, M & (abs(x) == 4) & (z % 4 == 0), 'blue_concrete')
        for a in range(-6, 7): t = 3 - round(abs(a) ** 2 / 14); [put(a, max(1, t), b, 'smooth_sandstone') for b in (-1, 0, 1)]; [put(a, max(1, t) + 1, b, 'sandstone_wall[east=low,north=none,south=none,up=true,waterlogged=false,west=low]') for b in (-2, 2)]; [put(a, max(1, t), b, 'smooth_sandstone') for b in (-2, 2)]
        for a, b, s in ((-1, 7, 1), (1, -7, -1)): [put(a, 1, b + k, 'black_concrete' if abs(k) < 3 else 'dark_oak_slab[type=bottom,waterlogged=false]') for k in range(-3, 4)]; [put(a, 2, b + k, 'red_carpet') for k in (-1, 0, 1)]; put(a, 2, b + 3 * s, 'red_concrete'); put(a, 3, b + 3 * s, WARM)
        for i, (a, b) in enumerate(((-9, -5), (-9, 5), (9, -5), (9, 5))):  # little fronts with an awning
            for p in range(-2, 3): [put(a, y, b + p, ('pink_terracotta', 'yellow_terracotta', 'orange_terracotta', 'white_terracotta')[i] if abs(p) == 2 or y > 3 else G('orange') if y > 1 else 'smooth_sandstone') for y in range(1, 7)]; put(a + (1 if a < 0 else -1), 4, b + p, 'red_wool' if p % 2 else 'white_wool')
            put(a - (1 if a < 0 else -1), 2, b, WARM); put(a - (1 if a < 0 else -1), 3, b, WARM); [put(a, 7, b + p, 'brick_slab[type=bottom,waterlogged=false]') for p in range(-2, 3)]
    elif kind == 'aquarium':                                            # the sea in a drum of glass from floor to ceiling
        T = h - 2; rise(M & (r <= 6.4) & (r > 5.4), 2, T - 1, G('light_blue')); rise(M & (r <= 5.4), 2, T - 1, 'water[level=0]'); lay(1, M & (r <= 7), 'dark_prismarine'); lay(T, M & (r <= 7), 'dark_prismarine'); lay(T, M & (r <= 5), COOL); lay(1, M & (r <= 5), 'sand')
        for i, (a, b) in enumerate(ring(9, 3.6) + ring(4, 1.6)): c = ('tube', 'brain', 'bubble', 'fire', 'horn')[i % 5]; t = 2 + i * 3 % 4; [put(a, y, b, c + '_coral_block') for y in range(2, t + 1)]; put(a, t + 1, b, c + '_coral[waterlogged=true]')
        [put(a, 2, b, 'sea_pickle[pickles=4,waterlogged=true]') for a, b in ring(5, 2.6, .5)]; [rise(M & (x == a) & (z == b), 1, T, GOLD) for a, b in ring(8, 7)]; lay(1, M & (r > 7.6) & (r < 9), 'dark_oak_slab[type=bottom,waterlogged=false]')
    elif kind == 'tree':                                                # a red tree that fills the room, lanterns in it, a bench about it
        lay(1, M & (r < 4.6), 'polished_blackstone_bricks'); lay(1, M & (r < 3.6), 'moss_block'); lay(2, M & (r < 3.6) & (r > 2), leaf('azalea')); rise(M & (r < 1.7), 2, h - 4, 'cherry_wood[axis=y]'); lay(1, M & (r > 5) & (r < 6.4), 'mangrove_slab[type=bottom,waterlogged=false]')
        for a, b in ring(6, 1): [put(round(a * k * 1.6), h - 6 + k // 2, round(b * k * 1.6), 'cherry_wood[axis=y]') for k in range(1, 6)]
        for y, q in ((h - 5, 8), (h - 4, 10), (h - 3, 10.5), (h - 2, 9)): lay(y, M & (r < q + np.sin(np.arctan2(z, x) * 5) * 1.6) & (r > (5 if y == h - 5 else 1.7)) & (hsh(V.xi, V.zi + y * 3, 7) > 0), leaf('cherry'))
        [(put(a, h - 6, b, chain), put(a, h - 7, b, hung)) for a, b in ring(10, 7.4)]
    elif kind == 'ring':                                                # the ring of sand, its kerb, tubs and hoops, the mast's ropes
        lay(0, M & (r < 9), 'smooth_red_sandstone'); lay(1, M & (r >= 8.2) & (r < 9.6), 'red_concrete'); lay(1, M & (r >= 8.2) & (r < 9.6) & (np.floor(np.degrees(np.arctan2(z, x)) / 15) % 2 == 0), 'white_concrete'); lay(1, M & (r >= 8.2) & (r < 9.6) & (z == 0) & (x > 0), 'air')
        for i, (a, b) in enumerate(ring(4, 5)): c = ('blue', 'yellow', 'green', 'magenta')[i]; [put(a + p, 1, b + q, C(c)) for p in (-1, 0, 1) for q in (-1, 0, 1) if abs(p) + abs(q) < 2]; put(a, 2, b, WARM)
        rise(M & (r < .8), 1, h - 2, GOLD); [[put(round(a * k / 8), h - 2 - k // 3, round(b * k / 8), 'yellow_wool' if k % 2 else 'red_wool') for k in range(1, 9)] for a, b in ring(8, 11)]
        for s in (-1, 1): [put(7 * s, y, q, 'chain[axis=y,waterlogged=false]') for q in (-1, 1) for y in range(6, h - 1)]; [put(7 * s, 5, q, 'dark_oak_slab[type=top,waterlogged=false]') for q in (-1, 0, 1)]
    elif kind == 'stage':                                               # a round stage under a gate of light, and towers of sound
        lay(1, M & (r < 7.6), 'black_concrete'); lay(1, M & (r > 6.6) & (r < 7.6), PINK); lay(2, M & (r < 5.6), 'black_concrete'); lay(2, M & (r > 4.6) & (r < 5.6), COOL); lay(3, M & (r < 5.6), 'black_carpet')
        for k in range(0, 181, 6):
            for q, s in ((7.4, G('magenta')), (6.4, PINK)): put(-1 if q > 7 else -2, 2 + round(math.sin(math.radians(k)) * (h - 5) * q / 7.4), round(math.cos(math.radians(k)) * q), s)
        for b in (-9, 9): [put(a, y, b + q, 'note_block' if (a + y) % 2 else 'jukebox') for a in (-1, 0, 1) for q in (0, 1 if b > 0 else -1) for y in range(1, 5)]; put(0, 5, b, ROSY)
        [put(a, 3, b, s) for a, b, s in ((0, 0, 'jukebox'), (-3, 2, 'note_block'), (-3, 3, 'note_block'), (2, -2, 'lightning_rod[facing=up,powered=false,waterlogged=false]'), (2, 2, 'lightning_rod[facing=up,powered=false,waterlogged=false]'))]
