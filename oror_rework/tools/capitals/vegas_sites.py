"""The great houses along the Strip (r118): each a small country of its own, as they are there; every one stood about 0, 0 with its street front to the east (+x), and turned where it stands across the way."""
import math
import random

import numpy as np
from scipy import ndimage as nd

from kit3 import D, lamp, sb, st
from vegas_kit import *  # noqa: F401,F403
from vol3 import Vol

GOLD, QZ, BLK = 'gold_block', 'smooth_quartz', 'polished_blackstone'


def pyramid():
    """A mountain of black glass, its edges drawn in light, a shaft of light out of its top; inside it is hollow to the very point, the rooms hang along its slopes. An obelisk and a way of palms before it."""
    B, H = 64, 86; V = Vol(-B - 2, 0, -B - 2, B + 62, H + 12, B + 2); o = np.maximum(np.abs(V.x), np.abs(V.z)); ax = np.abs(V.x) > np.abs(V.z); u = np.where(ax, V.zi, V.xi)
    for y in range(1, H + 1):
        R = B * (1 - (y - 1) / H); f, q = divmod(y - 1, 4); S = (o <= R) & (o > R - 1.6); I = o <= R - 1.6; V.lay(y, I, 'air')
        look = 'black_stained_glass' if q else 'black_concrete'; V.lay(y, S, look); V.lay(y, S & (u % 8 == 0), 'black_concrete'); w = q == 2
        if w: V.lay(y, S & np.isin(u % 8, (3, 4)) & (((u // 8) * 7 + f * 5) % 11 < 4), WARM)
        V.lay(y, S & (np.abs(np.abs(V.x) - np.abs(V.z)) < 1.4), COOL if y % 3 else 'white_concrete')
        # a gallery of rooms along each slope, looking into the hollow
        if R > 14 and f >= 3:
            g = I & (o > R - 11); 
            if q == 0: V.lay(y, g, QZ); V.lay(y, g & (o < R - 10), GOLD)
            else: V.lay(y, g & (o < R - 7) & (o > R - 8.1), 'smooth_sandstone') if q else None; V.lay(y, g & (o > R - 7) & (u % 8 == 0), 'smooth_sandstone'); q == 1 and V.lay(y, g & (o < R - 10), 'iron_bars'); q == 3 and V.lay(y, g & (o < R - 8.4) & (o > R - 9.6) & (u % 8 == 4), WARM); q == 1 and V.lay(y, g & (o < R - 7) & (o > R - 8.1) & (u % 8 == 4), 'air'); q == 2 and V.lay(y, g & (o < R - 7) & (o > R - 8.1) & (u % 8 == 4), 'air')
    gaming(V, o <= B - 14, 0, 11, ('orange', 'black'), 'acacia', keep=(np.abs(V.x) < 16) & (np.abs(V.z) < 16)); V.rise((np.abs(V.x) < 15) & (np.abs(V.z) < 15), 10, 11, 'air')
    # in the hollow: a small temple under a sky of lamps
    t = (np.abs(V.x) < 11) & (np.abs(V.z) < 11); V.lay(1, t, 'cut_sandstone'); V.lay(2, t & (o < 9.5), 'smooth_sandstone'); [V.rise((np.abs(np.abs(V.x) - 7) < 1.1) & (np.abs(np.abs(V.z) - k) < 1.1), 3, 15, 'cut_sandstone') for k in (2.5, 7)]; V.lay(16, o < 9.5, 'smooth_sandstone'); V.lay(17, o < 10.5, 'chiseled_sandstone'); V.lay(18, o < 10.5, GOLD); V.lay(3, (o < 3), GOLD); V.lay(4, (o < 1.5), 'beacon')
    # the point
    V.rise(o < 1.6, H - 4, H - 1, 'iron_block'); V.lay(H, o < 1.6, 'iron_block'); V.set(0, H + 1, 0, 'beacon', dict(id='minecraft:beacon')); door(V, B - 6, 0, 13, 9, 0, 'z', 12)
    # before it
    for y in range(1, 8): V.lay(y, box(V, B - 2, -11 + y // 2, B + 8, 11 - y // 2) & (np.abs(V.z) > 6), 'smooth_sandstone')
    for y in range(8, 12): V.lay(y, box(V, B - 6, -9, B + 8, 9), 'cut_sandstone' if y < 11 else GOLD)
    write(V, 'PYRAMID', B + 8, 8, 0, 'east', WARM, None, 1, 0) if False else None
    for y in range(0, 34): R = 4.2 - y * .075; V.lay(y, box(V, B + 40 - R, -R, B + 40 + R, R), 'smooth_sandstone' if y % 7 else 'chiseled_sandstone'); 
    for y in range(34, 39): R = 1.9 - (y - 34) * .45; V.lay(y, box(V, B + 40 - R, -R, B + 40 + R, R), GOLD)
    [V.set(B + 40 + a, 1, b, COOL) for a in (-6, 6) for b in (-6, 6)]; V.lay(0, box(V, B + 30, -10, B + 50, 10), 'smooth_sandstone'); return V


def castle():
    """White walls and a crowd of towers under roofs like a jester's caps, a moat, a bridge; two long houses of rooms behind."""
    V = Vol(-120, -3, -72, 104, 128, 72); W, N = 'quartz_bricks', 'white_concrete'; sk = lit(W, 'light_blue_stained_glass', WARM, 6, 2, 4, 6, 4, QZ, 3, QZ)
    for s in (-1, 1):
        M = bar(V, -104, s * 14, -46, s * 62, 21); h = tower(V, M, 12, 24, sk, 4, cornice='red_nether_bricks', carpet='blue', core=(-76, s * 38)); d, ax = shell(M); u = np.where(ax, V.zi, V.xi)
        for y in range(h + 1, h + 9): V.lay(y, M & (d <= 2 + (y - h) // 3) & (d > (y - h) // 3), 'red_nether_bricks' if y % 3 else 'red_concrete')
        for (x, z) in ((-104, s * 14), (-46, s * 62)): drum(V, x, z, 13, 1, h + 8, W, 14, WARM, band=QZ); cone(V, x, z, h + 9, 14, 24, 'blue_concrete' if s > 0 else 'red_concrete', 'light_blue_concrete' if s > 0 else 'orange_concrete')
    P = box(V, -60, -56, 34, 56); r = hall(V, P, 0, 13, W, 'orange_stained_glass', carpets=('blue', 'light_blue'), wood='spruce')
    # the moat before it, and the bridge
    V.rise(box(V, 46, -64, 78, 64), -3, -1, 'prismarine'); V.lay(0, box(V, 46, -64, 78, 64), 'water[level=0]'); V.lay(-1, box(V, 46, -64, 78, 64), 'water[level=0]'); V.lay(-2, box(V, 46, -64, 78, 64) & (V.xi % 7 == 0) & (V.zi % 7 == 0), COOL); e = box(V, 45, -65, 79, 65) & ~box(V, 46, -64, 78, 64); V.lay(0, e, QZ); V.lay(1, e, 'stone_brick_wall'); V.rise(box(V, 34, -7, 96, 7), 0, 0, 'spruce_planks'); V.lay(1, box(V, 34, -7, 96, 7), 'air'); V.lay(1, box(V, 40, -7, 84, 7) & (np.abs(V.z) > 6), 'dark_oak_fence')
    q = box(V, 34, -58, 44, 58)
    for y in range(1, 24): V.lay(y, q, W if (y % 6 or y < 2) else QZ); V.lay(y, box(V, 35, -56, 42, 56), 'air' if y % 6 else 'spruce_planks')
    V.lay(24, box(V, 33, -59, 45, 59), QZ); V.lay(25, box(V, 33, -59, 45, 59) & ~box(V, 34, -58, 44, 58) & ((V.xi + V.zi) % 4 < 2), W); V.lay(26, box(V, 33, -59, 45, 59) & ~box(V, 34, -58, 44, 58) & ((V.xi + V.zi) % 4 < 2), W); [V.lay(y, (V.xi == 44) & (V.zi % 9 == 4) & (np.abs(V.z) < 57), WARM) for y in (9, 10, 15, 16)]
    caps = ['red', 'blue', 'yellow', 'green', 'orange', 'purple', 'light_blue', 'magenta']; r_ = random.Random(4)
    T = [(40, -58, 8, 46), (40, 58, 8, 46), (42, -36, 6, 38), (42, 36, 6, 38), (42, -16, 7, 58), (42, 16, 7, 58), (30, -26, 6, 66), (30, 26, 6, 66), (18, -10, 7, 78), (18, 12, 5, 70), (8, -40, 6, 52), (8, 42, 6, 54), (-6, -16, 9, 88), (-4, 22, 7, 74), (28, 0, 5, 50), (20, -46, 4, 44), (20, 48, 4, 42)]
    for i, (x, z, R, h) in enumerate(T):
        drum(V, x, z, R, 1, h, W, 8 if R > 5 else 6, WARM, band=QZ); m = np.hypot(V.x - x, V.z - z); V.lay(h - 3, (m <= R + 1.4) & (m > R - .5), QZ); V.rise((m <= R + 1.4) & (m > R + .3), h - 2, h, W); V.lay(h + 1, (m <= R + 1.4), WARM); cone(V, x, z, h + 2, R + 2, int(R * 2.3) + 4, C(caps[i % 8]), C(caps[(i * 3 + 1) % 8]) if i % 3 == 0 else None)
    # the gate
    for y in range(1, 17): w = 6 if y < 10 else 6 - (y - 10) * .9; V.lay(y, box(V, 30, -w, 46, w), 'air')
    V.lay(0, box(V, 30, -6, 46, 6), 'red_concrete'); V.lay(17, box(V, 45, -7, 45, 7), GOLD); write(V, 'KNIGHT', 50, 21, 0, 'east', WARM, 'red_concrete', 1, 2); [V.rise(box(V, 50, z, 50, z), 1, 21, GOLD) for z in (-17, 17)]; door(V, 32, 0, 9, 8, 0, 'z', 4); return V


def stepped(V, x, z, w, d, y0, h, wall, glass, light, crown='spire', n=6, seed=1, trim='smooth_quartz'):
    """One old tower of a great city, drawn in towards its top."""
    k = [(0, .55, 0), (.55, .8, .16), (.8, .93, .3), (.93, 1, .42)]; sk = lit(wall, glass, light, n, 1 if n < 5 else 2, 4, 6, 4, None, seed, trim)
    for a, b, inn in k: M = box(V, x - w / 2 * (1 - inn), z - d / 2 * (1 - inn), x + w / 2 * (1 - inn), z + d / 2 * (1 - inn)); y = y0 + int(h * a / 4) * 4; f = max(1, int(h * b / 4) - int(h * a / 4)); t = tower(V, M, y, f, sk, 4, 'hotel' if w * (1 - inn) > 17 else None, cornice=trim if a == .93 else None, seed=seed)
    if crown == 'spire':
        for q in range(26): R = 3.4 * (1 - q / 26) ** 1.5; V.lay(t + 1 + q, box(V, x - R, z - R, x + R, z + R), 'iron_block' if q % 4 else light)
    if crown == 'fans':
        for q in range(24):
            R = w * .29 * (1 - (q / 24) ** 1.6); m = box(V, x - R, z - R, x + R, z + R); V.lay(t + q, m, 'iron_block' if False else 'light_gray_concrete'); a = np.maximum(np.abs(V.x - x), np.abs(V.z - z)); V.lay(t + q, m & (a > R - 1) & ((q + np.minimum(np.abs(V.xi - x), np.abs(V.zi - z)).astype(int)) % 6 < 2), WARM)
        for q in range(24, 44): V.set(x, t + q, z, 'iron_block' if q % 5 else WARM)
    return t


def skyline():
    """A whole city's towers pressed together on one plot, as one sees them from a ship; and a red track that runs in and out between them."""
    V = Vol(-112, 0, -64, 104, 210, 64); P = box(V, -100, -56, 62, 56); r = hall(V, P, 0, 14, 'bricks', 'yellow_stained_glass', carpets=('gray', 'yellow'), wood='oak')
    L = [(-72, -26, 40, 36, 150, 'smooth_sandstone', G('gray'), WARM, 'spire', 6), (-66, 28, 34, 34, 128, 'light_gray_concrete', G('black'), WARM, 'fans', 6), (-20, -34, 30, 30, 96, 'bricks', G('black'), AMBER, None, 6), (-22, 24, 36, 28, 112, 'cyan_terracotta', G('light_blue'), COOL, None, 6), (16, -28, 26, 32, 80, 'white_terracotta', G('gray'), WARM, 'spire', 6), (20, 14, 24, 24, 104, 'terracotta', G('black'), WARM, 'fans', 6), (22, 42, 26, 20, 68, 'polished_granite', G('gray'), WARM, None, 6), (46, -8, 20, 18, 56, 'green_terracotta', G('black'), WARM, None, 6), (-104 + 12, 4, 20, 18, 92, 'light_blue_terracotta', G('blue'), COOL, None, 6)]
    for i, (x, z, w, d, h, wl_, g, l, c, n) in enumerate(L): stepped(V, x, z, w, d, 12, h, wl_, g, l, c, n, i + 2)
    # a row of small houses to the street, each its own colour
    cs = ['bricks', 'white_terracotta', 'orange_terracotta', 'polished_granite', 'light_gray_terracotta', 'red_terracotta', 'yellow_terracotta']
    for i in range(8):
        z0 = -56 + i * 14; w = cs[i % 7]; h = 16 + (i * 5) % 9
        for y in range(1, h + 1): m = box(V, 62, z0, 80, z0 + 13); V.lay(y, m & ~box(V, 63, z0 + 1, 79, z0 + 12), w); V.lay(y, box(V, 63, z0 + 1, 79, z0 + 12), 'air' if y % 5 else 'oak_planks'); V.lay(y, (V.xi == 80) & (V.zi > z0) & (V.zi < z0 + 13) & ((V.zi - z0) % 4 > 1), WARM if (y % 5 in (2, 3)) and (i + y // 5) % 3 else G('black') if y % 5 in (2, 3) else w)
        V.lay(h + 1, box(V, 61, z0, 81, z0 + 13), QZ if i % 2 else 'dark_oak_planks'); V.rise(box(V, 80, z0 + 1, 80, z0 + 12) & ((V.zi - z0) % 4 > 1), 1, 3, 'air'); V.rise(box(V, 79, z0 + 1, 79, z0 + 12) & ((V.zi - z0) % 4 > 1), 1, 3, ['orange', 'light_blue', 'yellow', 'pink'][i % 4] + '_stained_glass'); V.lay(4, box(V, 81, z0 + 1, 82, z0 + 12), ['red', 'green', 'blue', 'yellow'][i % 4] + '_wool'); V.lay(1, box(V, 80, z0 + 6, 80, z0 + 7), 'air')
    track(V, [(90, 8, -50), (92, 24, -20), (84, 52, 6), (90, 66, 34), (60, 60, 58), (10, 40, 60), (-40, 30, 60), (-100, 36, 58), (-108, 60, 20), (-108, 44, -30), (-90, 26, -60), (-40, 40, -60), (10, 58, -60), (50, 44, -60), (74, 20, -58)], 'red_concrete', 'light_gray_concrete')
    door(V, 72, 0, 11, 9, 0, 'z', 12); write(V, 'BIG CITY', 82, 30, 0, 'east', WARM, 'black_concrete', 2, 2); [V.rise(box(V, 80, z, 81, z), 26, 30, 'iron_block') for z in (-40, -14, 14, 40)]; return V


def lakeside():
    """A long house bent about a lake, sand-coloured, a line of light under its eaves, a lantern over its middle."""
    V = Vol(-60, 0, -118, 66, 176, 118); sk = lit('smooth_sandstone', G('gray'), WARM, 8, 3, 4, 6, 4, 'cut_sandstone', 5, 'cut_sandstone'); M = arc(V, 128, 0, 158, 20, 132, 228); m2 = arc(V, 128, 0, 160, 26, 171, 189)
    P = arc(V, 128, 0, 146, 74, 134, 226); hall(V, P, 0, 13, 'smooth_sandstone', 'orange_stained_glass', carpets=('red', 'orange'), wood='mangrove', arch=5)
    h = tower(V, M, 12, 30, sk, 4, cornice='smooth_sandstone', carpet='red', core=(-30, 0), ribs=(24, 3, 'cut_sandstone', WARM)); h2 = tower(V, m2, 12, 33, sk, 4, cornice='smooth_sandstone')
    for y in (12 + 40, 12 + 80): d, _ = shell(M); O = nd.binary_dilation(M, iterations=1) & ~M; V.lay(y, O, 'cut_sandstone'); V.lay(y - 1, O, WARM)
    d, ax = shell(M | m2); u = np.where(ax, V.zi, V.xi)
    for k in range(6): V.lay(h + 1 + k, M & (d > k) & (d <= k + 2) & ~m2, 'cyan_terracotta')
    drum(V, -32, 0, 11, h2, h2 + 14, 'smooth_sandstone', 8, WARM, band=QZ); m = np.hypot(V.x + 32, V.z); V.lay(h2 + 15, m <= 12.6, 'cut_sandstone'); V.lay(h2 + 14, (m <= 12.6) & (m > 11), WARM); dome(V, -32, 0, h2 + 16, 11, 'cyan_terracotta', None, GOLD); drum(V, -32, 0, 3, h2 + 27, h2 + 33, QZ, 6, WARM); cone(V, -32, 0, h2 + 34, 4, 8, GOLD)
    porch(V, 16, -17, 40, 17, 0, 12, 'smooth_sandstone'); door(V, 16, 0, 13, 9, 0, 'z', 6); write(V, 'LUNA', 42, 13, 0, 'east', WARM, 'cut_sandstone', 1, 1); return V


def village(k=0):
    """Small houses of a lake's shore: a few drawings, stood along the water."""
    d = D(k); cs = [('orange_terracotta', 'white_terracotta'), ('yellow_terracotta', 'smooth_sandstone'), ('pink_terracotta', 'smooth_quartz'), ('white_terracotta', 'cut_sandstone')][k % 4]; w, h = (9, 11, 13, 9)[k % 4], (9, 12, 8, 15)[k % 4]; a = w // 2
    d.shell(-a, 1, -9, a, h, 0, cs[0]); d.box(-a, 0, -9, a, 0, 0, 'smooth_sandstone')
    for y in range(5, h, 5): d.box(-a + 1, y, -8, a - 1, y, -1, 'spruce_planks')
    for x in range(-a, a + 1): d.set(x, h + 1, 1, cs[1]); d.set(x, h, 1, WARM if x % 2 else cs[1])
    for y in range(2, h):
        for x in range(-a + 2, a - 1, 3):
            if y % 5 in (2, 3): d.set(x, y, 0, WARM if (x + y) % 4 else G('gray')); d.set(x, y, -9, WARM if (x + y) % 3 else G('gray'))
    for i in range(0, 6): d.box(-a - 1, h + 1 + i, -10 + i, a + 1, h + 1 + i, 1 - i, 'granite' if False else 'red_terracotta') if i < 5 else None
    d.box(-1, 1, 0, 1, 3, 0, 'air'); d.box(-2, 1, 0, -2, 4, 0, cs[1]); d.box(2, 1, 0, 2, 4, 0, cs[1]); d.box(-2, 4, 0, 2, 4, 0, cs[1])
    for x in range(-a, a + 1): d.set(x, 4, 1, ['red_wool', 'white_wool'][x % 2]); d.set(x, 4, 2, ['red_wool', 'white_wool'][x % 2])
    [d.set(x, 1, 3, st('spruce_planks', 'south')) for x in (-3, 3)]; d.box(-a + 1, 1, -8, a - 1, 1, -1, 'red_carpet'); d.box(-a + 1, 1, -8, a - 1, 1, -8, 'spruce_planks'); d.box(-a + 1, 2, -8, a - 1, 2, -8, 'bookshelf'); d.set(0, 4, -4, WARM); return d.done()


def paris():
    """A tower of gilded iron with its feet in the hall; behind it a palace under blue slate; a balloon by the street, an arch."""
    V = Vol(-128, 0, -112, 100, 188, 112); sk = lit('smooth_sandstone', G('black'), WARM, 8, 2, 4, 6, 4, None, 21, 'cut_sandstone'); P = box(V, -60, -84, 44, 84); hall(V, P, 0, 13, 'smooth_sandstone', 'orange_stained_glass', carpets=('blue', 'yellow'), wood='oak', arch=5)
    M = bar(V, -84, -96, -84, 96, 23) | bar(V, -84, 0, -122, 0, 22) | box(V, -96, -104, -50, -82) | box(V, -96, 82, -50, 104); h = tower(V, M, 0, 28, sk, 4, cornice='cut_sandstone', carpet='blue', core=(-84, 40), ribs=(24, 4, 'smooth_sandstone', WARM)); d, ax = shell(M); u = np.where(ax, V.zi, V.xi)
    for k in range(13): t = 1 + int(k * .5); V.lay(h + 1 + k, M & (d > t) & (d <= t + 2), 'cyan_terracotta' if k < 12 else GOLD); V.lay(h + 1 + k, M & (d > t + 2), 'air' if k < 12 else 'cyan_terracotta'); V.lay(h + 1 + k, M & (d == t + 1) & (u % 8 < 3) & (k in (3, 4, 5)), WARM)
    for (x, z) in ((-96, -104), (-50, -104), (-96, 104), (-50, 104), (-122, -10), (-122, 10)): drum(V, x, z, 6, 1, h + 4, 'smooth_sandstone', 6, WARM, band='cut_sandstone'); cone(V, x, z, h + 5, 7, 16, 'cyan_terracotta')
    # the tower
    X, Z, H = 28, 0, 150
    for y in range(1, H + 1):
        a = 25 * math.exp(-y / 40.) + 1.2; w = max(1.4, 8.5 * math.exp(-y / 52.)); dx, dz = np.abs(V.x - X), np.abs(V.z - Z); o = np.maximum(dx, dz)
        if y in (30, 31, 62, 63, 128, 129): R = {30: 17, 31: 17, 62: 10, 63: 10, 128: 6, 129: 6}[y]; V.lay(y, o <= R, 'cut_copper' if False else GOLD if y % 2 == 0 else 'waxed_cut_copper'); V.lay(y + 1, (o <= R) & (o > R - 1), 'iron_bars'); V.lay(y - 1, (o <= R) & (o > R - 1.2), WARM); continue
        leg = (np.abs(dx - a + w / 2) <= w / 2) & (np.abs(dz - a + w / 2) <= w / 2) if a > w else o <= a; edge = leg & ((dx > a - 1) | (dx < a - w + 1) | (dz > a - 1) | (dz < a - w + 1)); i, j = V.xi - X, V.zi - Z; lat = ((i + j + y) % 5 == 0) | ((i - j + y * 2) % 7 == 0) | ((y - i) % 5 == 0); cor = leg & ((dx > a - 1) | (dx < a - w + 1)) & ((dz > a - 1) | (dz < a - w + 1))
        V.lay(y, edge & lat, 'waxed_cut_copper'); V.lay(y, cor, GOLD if y % 3 else WARM)
        if y < 30: ar = (o <= a) & (o > a - 1.4) & ~leg & (np.abs(np.minimum(dx, dz)) > 0) & (y > 29 - 13 * (1 - (np.minimum(dx, dz) / (a - w + .1)) ** 2) ** .5 * 0 - (np.minimum(dx, dz) / (a - w + .1)) ** 3 * 22); V.lay(y, ar, 'waxed_cut_copper'); V.lay(y, ar & (V.xi + V.zi + y) % 4 == 0, WARM) if False else None
    V.rise((np.abs(V.x - X) < 1) & (np.abs(V.z - Z) < 1), 130, 176, 'iron_block'); [V.set(X, y, Z, WARM) for y in range(134, 178, 6)]; V.rise(np.maximum(np.abs(V.x - X), np.abs(V.z - Z)) < 4, 131, 136, G('yellow')); V.lay(137, np.maximum(np.abs(V.x - X), np.abs(V.z - Z)) < 5, GOLD); V.rise(box(V, X - 9, -9, X + 9, 9), 14, 26, 'air')
    # the balloon over its screen
    X, Z = 80, -70
    for f, (a, b) in dict(east=(4, 0), west=(-4, 0), south=(0, 4), north=(0, -4)).items(): screen(V, X + a * 2, 6, Z + b * 2, 13, 12, f, rays('blue', 'light_blue', 'yellow') if a else rays('magenta', 'purple', 'yellow'))
    V.rise(box(V, X - 3, Z - 3, X + 3, Z + 3), 0, 5, BLK); q = np.hypot(V.x - X, V.z - Z); t = np.arctan2(V.z - Z, V.x - X)
    for y in range(21, 54): R = 16 * math.sqrt(max(0, 1 - ((y - 38) / 16.6) ** 2)) if y > 27 else 5 + (y - 21) * 1.2; m = (q <= R + .3) & (q > R - 1.8); V.lay(y, m, 'blue_concrete'); V.lay(y, m & (np.floor(t * 8 / math.pi) % 2 == 0), 'light_blue_concrete'); V.lay(y, m & (np.abs((t * 8 / math.pi + .5) % 1 - .5) < .10), GOLD if y % 3 else WARM); (y in (30, 37, 38, 45)) and V.lay(y, m, GOLD if y != 38 else WARM)
    # the arch
    for y in range(1, 30): m = box(V, 66, 46, 82, 76); V.lay(y, m, 'smooth_sandstone' if y % 9 else 'cut_sandstone'); w = 5.5 if y < 13 else 5.5 * math.sqrt(max(0, 1 - ((y - 13) / 6) ** 2)); V.lay(y, m & (np.abs(V.z - 61) <= w), 'air') if y < 19 else None; V.lay(y, m & (np.abs(V.x - 74) <= 3 - max(0, y - 9) * .8), 'air') if y < 12 else None
    V.lay(24, box(V, 65, 45, 83, 77), GOLD); V.lay(30, box(V, 65, 45, 83, 77), 'cut_sandstone'); V.lay(23, box(V, 65, 45, 83, 77) & ~box(V, 66, 46, 82, 76), WARM); V.lay(31, box(V, 65, 45, 83, 77) & ~box(V, 66, 46, 82, 76), 'cut_sandstone')
    door(V, 44, 0, 13, 9, 0, 'z', 5); write(V, 'LUMIERE', 46, 14, -52, 'east', WARM, 'blue_concrete', 1, 2); return V


def emerald():
    """The largest of them, green glass from end to end: three arms, lines of green light every tenth floor, a gilded rotunda at the corner."""
    V = Vol(-118, 0, -112, 112, 172, 112); sk = lit('green_concrete', G('green'), GREEN, 8, 3, 3, 6, 4, G('lime'), 6, 'lime_terracotta'); P = box(V, -70, -92, 70, 92); hall(V, P, 0, 15, 'green_terracotta', G('lime'), carpets=('green', 'lime'), wood='dark_oak', light=GREEN)
    M = bar(V, -30, 0, 26, -104, 25) | bar(V, -30, 0, 26, 104, 25) | bar(V, -30, 0, -112, 0, 25) | disc(V, -30, 0, 20); h = tower(V, M, 12, 34, sk, 4, cornice=GOLD, carpet='green', core=(-60, 0), ribs=(32, 2, GREEN, None)); O = nd.binary_dilation(M, iterations=1) & ~M
    for y in range(12 + 40, h, 40): V.lay(y, O, GOLD); V.lay(y + 1, O, GREEN); V.lay(y + 2, O, GOLD)
    d, ax = shell(M)
    for k in range(5): V.lay(h + 1 + k, M & (d > 2 + k) & (d <= 4 + k), GOLD if k % 2 else GREEN)
    for f, (x, z) in dict(east=(38, -100), west=(-114, 0)).items(): write(V, 'EMERALD', x + (2 if f == 'east' else -1), h - 14, z, f, GREEN, 'black_concrete', 1, 1) if False else None
    # the rotunda
    drum(V, 82, 0, 24, 1, 22, GOLD, 16, WARM, step=7, band=QZ); q = np.hypot(V.x - 82, V.z); V.lay(23, q <= 26, GOLD); V.lay(22, (q <= 26) & (q > 24), GREEN); dome(V, 82, 0, 24, 22, 'green_concrete', G('lime'), GOLD); drum(V, 82, 0, 4, 46, 54, GOLD, 6, GREEN); cone(V, 82, 0, 55, 5, 14, GOLD, None, GREEN); door(V, 104, 0, 13, 11, 0, 'z', 5); door(V, 62, 0, 11, 9, 0, 'z', 12); V.lay(1, (q < 21), 'green_carpet'); V.lay(0, (q < 21), BLK)
    for s in (-1, 1): screen(V, 74, 4, s * 62, 46, 22, 'east', rays('lime', 'green', 'yellow', 24) if s > 0 else waves('green', 'lime', 'yellow', 'white'))
    return V


def chips():
    """Two dice as large as houses lie where they fell, a hand of cards stands behind them, and three stacks of chips are the hotel."""
    V = Vol(-100, 0, -98, 96, 150, 98); P = box(V, -66, -72, 40, 72); hall(V, P, 0, 13, 'white_concrete', G('red'), carpets=('red', 'black'), wood='dark_oak', arch=7); cs = ['red', 'black', 'green', 'blue', 'purple', 'orange']; r = random.Random(12)
    for (x, z, R, n, k) in ((-56, -42, 25, 24, 0), (-56, 44, 23, 18, 2), (-10, 0, 20, 14, 3)):
        for i in range(n):
            y = 13 + i * 5; a, b = r.uniform(-1, 1), r.uniform(-1, 1); q = np.hypot(V.x - x - a, V.z - z - b); t = np.arctan2(V.z - z - b, V.x - x - a) + i * .1; c = cs[(i // 5 + k) % 6]; S = (q <= R) & (q > R - 1.5); I = q <= R - 1.5
            for v in range(5):
                V.lay(y + v, I, 'air' if v else QZ); V.lay(y + v, S, C(c)); w = np.floor(t * 12 / math.pi) % 4 == 0; V.lay(y + v, S & w, 'white_concrete' if v != 2 else WARM)   # (chips of one colour lie together, and their marks run up in a slow turn: each of another colour was a flicker from afar)
            V.lay(y, S, C('light_gray')); V.lay(y + 1, I, c + '_carpet'); V.lay(y + 4, I & (np.abs(q - R * .5) < 1) & (np.floor(t * 8 / math.pi) % 2 == 0), WARM); [V.rise((np.abs(V.xi - x - e) < 1) & (np.abs(V.zi - z - f) < 1), y + 1, y + 4, 'white_concrete') for e in (-8, 8) for f in (-8, 8)]; V.rise((V.xi == x) & (V.zi == z), y, y + 4, 'ladder[facing=south,waterlogged=false]'); V.rise((V.xi == x) & (V.zi == z - 1), y, y + 4, 'white_concrete')
        y = 13 + n * 5; q = np.hypot(V.x - x, V.z - z); V.lay(y, q <= R, C(cs[k])); V.lay(y, (q <= R - 4) & (q > R - 6), GOLD); V.lay(y, q <= R - 6, 'white_concrete'); V.lay(y + 1, (q <= R) & (q > R - 1), WARM)
    def die(x, y, z, n, a, pip, faces):
        V.rise(box(V, x, z, x + n - 1, z + n - 1), y, y + n - 1, a); V.rise(box(V, x + 2, z + 2, x + n - 3, z + n - 3), y + 2, y + n - 3, 'air')
        for q in range(n):                                              # its edges taken off
            for (i, j) in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)): V.set(x + i, y + q, z + j, 'air'); V.set(x + q, y + i, z + j, 'air'); V.set(x + i, y + j, z + q, 'air')
        SP = {1: [(.5, .5)], 2: [(.25, .25), (.75, .75)], 3: [(.25, .25), (.5, .5), (.75, .75)], 4: [(.25, .25), (.75, .25), (.25, .75), (.75, .75)], 5: [(.25, .25), (.75, .25), (.25, .75), (.75, .75), (.5, .5)], 6: [(.25, .22), (.75, .22), (.25, .5), (.75, .5), (.25, .78), (.75, .78)]}
        for f, k in faces.items():
            for (p, q) in SP[k]:
                for i in range(n):
                    for j in range(n):
                        e = math.hypot(i + .5 - p * n, j + .5 - q * n)
                        if e < n * .105: X, Y, Z = dict(east=(x + n - 1, y + j, z + i), west=(x, y + j, z + i), south=(x + i, y + j, z + n - 1), north=(x + i, y + j, z), up=(x + i, y + n - 1, z + j))[f]; V.set(X, Y, Z, pip if e < n * .08 else 'black_concrete')
    die(46, 1, -46, 30, 'red_concrete', COOL, dict(east=5, west=2, south=3, north=4, up=6)); die(56, 1, 14, 26, 'white_concrete', ROSY, dict(east=6, west=1, south=2, north=5, up=3))
    for i, (rk, su) in enumerate((('A', 'S'), ('K', 'H'), ('Q', 'C'), ('J', 'D'))):   # a hand of cards on the hall's roof, spread
        z = 42 - i * 28; screen(V, 24, 16 + (i % 2) * 5, z, 20, 30, 'east', spot_card(rk, su), 'gold_block'); V.rise(box(V, 20, z - 10, 22, z + 10), 14, 48, 'red_concrete')
    door(V, 40, 0, 13, 9, 0, 'z', 5); return V


def wheel():
    """The great wheel: two rims of light, spokes as thin as they can be. Its twenty-eight cabins go round (metro/MetroWheel): here are only the rims they hang on."""
    R, Y = 62, 74; V = Vol(-16, 0, -R - 8, 16, Y + R + 9, R + 8); yy = np.arange(V.h)[:, None] + V.y0; zz = np.arange(V.z0, V.z0 + V.d)[None]; q = np.hypot(yy - Y, zz); t = np.arctan2(yy - Y, zz)
    def plane(x, m, s): V.a[:, :, x - V.x0][m] = V.id(s)
    for x in (-3, 3): plane(x, np.abs(q - R) < 1.1, G('magenta')); plane(x, np.abs(q - R + 3) < .7, 'white_concrete'); plane(x, (np.abs(q - R + 1.5) < .8) & (np.floor(t * 28 / math.pi) % 2 == 0), 'white_concrete')
    for x in (-2, 2): plane(x, np.abs(q - R) < 1.1, np and PINK); k = np.floor((t / math.pi + 1) * 6).astype(int) % 6; [plane(x, (np.abs(q - R) < 1.1) & (k == i), s) for i, s in enumerate((PINK, COOL, PINK, COOL, PINK, COOL))]; [plane(int(math.copysign(3, x)), (np.abs(q - R) < 1.1) & (k == i), G(s)) for i, s in enumerate(('magenta', 'blue', 'purple', 'light_blue', 'pink', 'blue'))]
    for x in (-1, 1): s = np.abs(((t * 28 / math.pi) + .5) % 1 - .5) * q * math.pi / 28; plane(x, (s < .55) & (q < R - 2) & (q > 6) & (np.floor(t * 28 / math.pi + .5) % 2 == (0 if x > 0 else 1)), 'light_gray_concrete')
    for x in range(-6, 7): plane(x, q < (6.5 if abs(x) < 4 else 4.5), 'white_concrete'); plane(x, (q < 5) & (q > 3.6), COOL) if abs(x) == 6 or abs(x) == 3 else None
    for i in ():
        a = i / 28 * 2 * math.pi; cy, cz = Y + (R + 4) * math.sin(a), (R + 4) * math.cos(a)
        for x in range(-3, 4):
            m = np.sqrt((yy - cy) ** 2 + (zz - cz) ** 2 + (x * 1.0) ** 2); plane(x, m < 3.7, G('light_blue')); plane(x, m < 2.7, 'air'); plane(x, (m < 3.7) & (np.abs(yy - round(cy) + 3) < .6), 'white_concrete'); x == 0 and plane(x, (np.abs(yy - round(cy) + 2) < .6) & (np.abs(zz - round(cz)) < .6), COOL)
    for s in (-1, 1):
        for (z0) in (-34, 34):
            for y in range(1, Y + 1): t_ = y / Y; X, Z = s * (14 - 7 * t_), z0 * (1 - t_); V.lay(y, box(V, X - 1.6, Z - 1.6, X + 1.6, Z + 1.6), 'white_concrete'); y % 6 == 0 and V.lay(y, box(V, X + s * 1.6 - .6, Z - .6, X + s * 1.6 + .6, Z + .6), COOL)
    V.lay(1, box(V, -9, -22, 9, 22), QZ); V.lay(6, box(V, -10, -24, 10, 24), QZ); V.lay(5, box(V, -10, -24, 10, 24) & ((V.xi + V.zi) % 4 == 0), COOL); [V.rise(box(V, x, z, x, z), 2, 5, 'white_concrete') for x in (-9, 9) for z in range(-22, 23, 11)]; return V


def moon():
    """The Sphere of this place: a full moon a hundred and twenty across that has come down behind the houses, all of it light; within, seats in a bowl before a sky."""
    R, Y = 58, 36; V = Vol(-R - 14, 0, -R - 14, R + 14, Y + R + 2, R + 14); g = np.random.default_rng(5); crater = [(g.normal(size=3), g.uniform(2.5, 11)) for _ in range(46)]; crater = [(c / np.linalg.norm(c), w) for c, w in crater]
    for y in range(0, Y + R + 1):
        e = np.sqrt(V.x ** 2 + V.z ** 2 + (y - Y) ** 2); S = (e <= R + .2) & (e > R - 1.6); V.lay(y, e <= R - 1.6, 'air'); X, Yy, Z = V.x / R, (y - Y) / R, V.z / R
        dark = .9 * np.clip(np.sin(X * 3.1 + 1.3 + 1.2 * np.sin(Z * 2.3)) + np.sin(Yy * 3.7 + Z * 2.1 + .6) + np.sin(Z * 3.3 - Yy * 2.7 + X * 1.4), -1, 2.2) - .55 + .35 * np.sin(X * 9 + Z * 7) * np.sin(Yy * 11 - Z * 5)
        for c, w in crater: a = np.arccos(np.clip((V.x * c[0] + (y - Y) * c[1] + V.z * c[2]) / np.maximum(e, 1), -1, 1)) * R; dark = np.where(a < w * .78, dark + .75, np.where(a < w, -1., np.where((a < w * 2.6) & (((np.arctan2(V.z * c[0] - V.x * c[2], (y - Y) + .01) * 7) % 1) < .16), dark - .7, dark)))
        k = (V.xi + V.zi + y) % 2; V.lay(y, S, WARM); V.lay(y, S & (dark > .25) & (k == 0) & (V.xi % 2 == 0), 'yellow_concrete'); V.lay(y, S & (dark > .6) & (k == 0), 'yellow_concrete'); V.lay(y, S & (dark > 1.0) & (k == 1), 'honeycomb_block'); V.lay(y, S & (dark > 1.45), 'yellow_terracotta'); V.lay(y, S & (dark > 1.45) & (V.xi % 3 == 0) & (V.zi % 3 == 0), WARM)
        inner = (e <= R - 3) & (e > R - 4.2) & (V.x > -20 + max(0, 24 - y)) & (y > 20); V.lay(y, inner, 'black_concrete'); V.lay(y, inner & ((V.xi * 7 + V.zi * 13 + y * 5) % 37 == 0), COOL); V.lay(y, inner & ((V.xi * 5 + V.zi * 3 + y * 11) % 53 == 0), PINK)
    q = np.hypot(V.x, V.z); r0 = math.sqrt(R * R - Y * Y) if R > Y else R
    for k in range(17): V.lay(2 + k, (V.x < 14) & (q <= 52) & (q > 16 + k * 2) & (np.abs(np.degrees(np.arctan2(V.z, V.x))) > 62), BLK if (q.astype(int) % 2).any() and k % 2 else 'red_concrete'); V.lay(3 + k, (V.x < 14) & (q <= 18 + k * 2) & (q > 16 + k * 2) & (np.abs(np.degrees(np.arctan2(V.z, V.x))) > 62), st('crimson_planks', 'west'))
    V.lay(1, q <= 50, BLK); V.lay(1, (q <= 50) & (np.floor(np.degrees(np.arctan2(V.z, V.x)) / 7) % 2 == 0), 'black_concrete'); V.lay(2, disc(V, 26, 0, 12), 'dark_oak_planks'); V.lay(3, disc(V, 26, 0, 11), 'dark_oak_planks')
    for k in range(8): m = (q <= R + 13 - k) & (q > R - 4 - k); V.lay(k, m & (k == 0), QZ); V.lay(k, (q <= R + 6) & (q > R + 4.4), 'white_concrete') if k in (5, 6) else None; V.lay(6, (q <= R + 6) & (q > R + 4.4) & (np.floor(np.degrees(np.arctan2(V.z, V.x)) / 4) % 2 == 0), COOL)
    for a in range(0, 360, 20): X, Z = (R + 5) * math.cos(math.radians(a)), (R + 5) * math.sin(math.radians(a)); V.rise(box(V, X - .6, Z - .6, X + .6, Z + .6), 1, 5, 'white_concrete')
    for s in (-1, 1): door(V, s * (R - 9), 0, 13, 10, 0, 'z', 12)
    return V


def rome():
    """Marble, and more marble: a round theatre in arcades, a temple's front, a long basin with jets between cypresses, four white towers washed in blue."""
    V = Vol(-128, 0, -112, 104, 150, 112); W = 'quartz_bricks'; sk = lit(W, G('blue'), COOL, 6, 2, 4, 6, 4, G('light_blue'), 7, QZ); P = box(V, -72, -92, 24, 60); hall(V, P, 0, 14, QZ, G('light_blue'), carpets=('purple', 'light_blue'), wood='birch', light=COOL)
    for (x0, z0, x1, z1, n) in ((-116, -100, -92, -44, 30), (-124, -34, -100, 26, 26), (-112, 40, -88, 100, 32), (-80, 66, -20, 88, 22)):
        M = box(V, x0, z0, x1, z1); h = tower(V, M, 0, n, sk, 4, cornice=QZ, carpet='purple', ribs=(12, 2, 'quartz_pillar[axis=y]', COOL)); d, ax = shell(M); e = M & (d <= 2); V.lay(h + 1, M, QZ)
        for k in range(8): V.lay(h + 2 + k, M & (np.abs(V.x - (x0 + x1) / 2) <= (x1 - x0) / 2 - k * 1.5) & (np.abs(V.z - (z0 + z1) / 2) <= (z1 - z0) / 2), W if k < 7 else GOLD)
    # the theatre
    q = np.hypot((V.x - 58) / 38, (V.z - 66) / 44); t = np.arctan2((V.z - 66) / 44, (V.x - 58) / 38); n = 32
    for y in range(0, 37):
        f, v = divmod(y, 12); w = np.abs((t * n / (2 * math.pi)) % 1 - .5) * 2; S = (q <= 1) & (q > .90); V.lay(y, (q <= .90), 'air' if y else QZ); V.lay(y, S, W if v else GOLD if f else QZ); (0 < v < 10) and V.lay(y, S & (w < .60 - max(0, v - 6) * .13), 'air'); (0 < v < 10) and V.lay(y, S & (q < .92) & (w < .60 - max(0, v - 6) * .13), WARM if v < 3 else G('orange')); V.lay(y, (q <= 1.02) & (q > .97) & (w > .84), 'quartz_pillar[axis=y]')
        k = .88 - y * .016; V.lay(y, (q <= .90) & (q > k) & (y < 26), QZ if y % 2 else 'red_concrete') if y else None
    V.lay(36, (q <= 1.03) & (q > .88), QZ); V.lay(37, (q <= 1.03) & (q > .99), QZ); V.lay(1, q <= .5, 'red_sand' if False else 'smooth_sandstone'); [V.set(round(58 + 38 * .8 * math.cos(a)), 38, round(66 + 44 * .8 * math.sin(a)), COOL) for a in np.arange(0, 6.28, .2)] if False else None; V.rise((q < 1) & (np.abs(V.z - 66) < 4), 1, 8, 'air')
    # the temple's front on the street
    for (x, z, w, n_) in ((40, -40, 26, 9),):
        for k in range(5): V.lay(k, box(V, x - 16 + k, z - w - 4 + k, x + 20 - k, z + w + 4 - k), QZ)
        for i in range(n_): Z = z - w + 2 + i * (2 * w - 4) / (n_ - 1); [V.rise(np.hypot(V.x - X, V.z - Z) < 1.7, 5, 24, 'quartz_pillar[axis=y]') for X in (x + 12, x - 4)]; [V.set(round(x + 12) + 2, 5, round(Z), COOL)]
        V.rise(box(V, x - 12, z - w, x + 15, z + w), 25, 28, QZ); V.lay(27, box(V, x - 13, z - w - 1, x + 16, z + w + 1), GOLD); V.rise(box(V, x - 11, z - w + 3, x + 9, z + w - 3), 25, 25, 'air')
        for k in range(14): V.lay(29 + k, box(V, x - 13, z - w - 1 + k * 2, x + 16, z + w + 1 - k * 2), QZ); V.lay(29 + k, box(V, x + 15, z - w + 2 + k * 2, x + 15, z + w - 2 - k * 2), 'light_blue_concrete' if k < 11 else GOLD); V.lay(29 + k, box(V, x + 16, z - w + 2 + k * 2, x + 16, z + w - 2 - k * 2), 'air')
        V.lay(5, box(V, x - 14, z - w, x - 6, z + w), QZ); V.rise(box(V, x - 14, z - w, x - 12, z + w), 5, 24, W); V.rise(box(V, x - 14, z - 5, x - 12, z + 5), 5, 14, 'air')
    b = box(V, 70, -76, 88, -4); V.lay(0, box(V, 68, -78, 90, -2), QZ); V.lay(1, box(V, 68, -78, 90, -2) & ~b, QZ); V.lay(0, b, 'prismarine_bricks'); V.lay(1, b, 'water[level=0]'); [V.rise(box(V, 79, z, 79, z), 1, 5, COOL if z % 2 else 'packed_ice') for z in range(-72, -7, 8)]
    for z in range(-84, 6, 9): [(V.rise(np.hypot(V.x - x, V.z - z) < 1.6, 1, 9, leaf('spruce')), V.rise(np.hypot(V.x - x, V.z - z) < .7, 10, 12, leaf('spruce'))) for x in (66, 93)]
    write(V, 'EMPIRE', 58, 44, -40, 'east', COOL, 'purple_concrete', 1, 2) if False else None; door(V, 24, -40, 13, 10, 0, 'z', 14); return V


def venice():
    """Canals of clear green water between painted houses, a bridge of stone, a bell tower of brick, a palace all in lozenges; and over them a house of three arms."""
    V = Vol(-128, -4, -112, 100, 186, 112); sk = lit('yellow_terracotta', G('gray'), WARM, 8, 3, 4, 6, 4, 'white_terracotta', 8, 'smooth_quartz'); M = bar(V, -78, 0, -78, 106, 23) | bar(V, -78, 0, -78, -106, 23) | bar(V, -78, 0, -122, 0, 23) | disc(V, -78, 0, 17); P = box(V, -64, -88, 26, 88); hall(V, P, 0, 13, 'white_terracotta', 'orange_stained_glass', carpets=('orange', 'magenta'), wood='cherry', arch=5)
    h = tower(V, M, 0, 34, sk, 4, cornice=QZ, carpet='orange', core=(-78, 20), ribs=(32, 4, 'orange_terracotta', WARM)); d, ax = shell(M); [V.lay(h + 1 + k, M & (d > 1 + k // 2) & (d <= 3 + k // 2), 'red_terracotta') for k in range(9)]
    # the water: one long canal before the houses, two that go in
    for m in (box(V, 48, -108, 62, 108), box(V, 28, -52, 62, -42), box(V, 28, 42, 62, 52)): V.rise(m, -4, -4, 'prismarine'); V.rise(m, -3, -1, 'water[level=0]'); V.lay(0, m, 'air'); V.lay(-4, m & (V.xi % 6 == 0) & (V.zi % 6 == 0), COOL)
    wet = box(V, 48, -108, 62, 108) | box(V, 28, -52, 62, -42) | box(V, 28, 42, 62, 52); rim = nd.binary_dilation(wet, iterations=1) & ~wet; V.rise(rim, -4, 0, QZ); V.lay(1, rim & ((V.xi + V.zi) % 3 != 0), 'stone_brick_wall'); 
    cs = [('red_terracotta', 'white_terracotta'), ('orange_terracotta', QZ), ('pink_terracotta', QZ), ('yellow_terracotta', 'white_terracotta'), ('bricks', QZ), ('light_blue_terracotta', QZ), ('white_terracotta', 'pink_terracotta')]; z = -106; i = 0
    while z < 100:                                                      # houses along the canal, their feet at the water's edge
        w = 10 + (i * 7) % 6; hh = 14 + (i * 5) % 11
        if not any(a - w < z < b for a, b in ((-54, -40), (40, 54), (-16, 16))):
            m = box(V, 28, z, 46, z + w - 1); e = m & ~box(V, 29, z + 1, 45, z + w - 2); a, b = cs[i % 7]
            for y in range(1, hh + 1): V.lay(y, m, 'air' if y % 5 else 'spruce_planks'); V.lay(y, e, a if y % 5 else b); f = (V.zi - z) % 3 == 1; V.lay(y, e & (V.xi == 46) & f & (V.zi > z) & (V.zi < z + w - 1), (WARM if (i + y // 5) % 3 else G('black')) if y % 5 in (2, 3, 4) else b); y == 1 and V.lay(y, m & ~e, 'red_carpet')
            for k in range(4): V.lay(hh + 1 + k, box(V, 27 + k * 2, z - 1, 47 - k * 2, z + w), 'red_nether_bricks' if False else 'terracotta')
            V.rise(box(V, 46, z + w // 2, 46, z + w // 2), 1, 3, 'air')
        z += w + 1; i += 1
    # the bridge
    for x in range(44, 67): y = round(7 * math.sin(math.pi * (x - 43) / 24)); V.lay(y, box(V, x, -8, x, 8), QZ); V.lay(max(0, y - 1), box(V, x, -8, x, 8), QZ); V.lay(y + 1, box(V, x, -8, x, 8) & (np.abs(V.z) > 7), 'stone_brick_wall'); [V.rise(box(V, x, s * 5 - 1, x, s * 5 + 1), y + 1, y + 6, 'white_terracotta' if x % 4 else 'air') or V.lay(y + 7, box(V, x, s * 5 - 2, x, s * 5 + 2), QZ) for s in (-1, 1) if 48 <= x <= 62]
    # the bell tower and the palace
    X, Z = 80, -72
    for y in range(1, 78): m = box(V, X - 7, Z - 7, X + 7, Z + 7); e = m & ~box(V, X - 5, Z - 5, X + 5, Z + 5); V.lay(y, m & ~e, 'air'); V.lay(y, e, 'bricks'); V.lay(y, e & (((V.xi - X) % 4 == 0) | ((V.zi - Z) % 4 == 0)) & (np.maximum(np.abs(V.x - X), np.abs(V.z - Z)) > 6.5), 'red_terracotta'); y % 12 == 6 and V.lay(y, e & ((V.xi == X) | (V.zi == Z)), WARM)
    for y in range(78, 92): m = box(V, X - 8, Z - 8, X + 8, Z + 8); V.lay(y, m & ((np.abs(V.x - X) > 6) | (np.abs(V.z - Z) > 6)) & ((V.xi - X) % 4 == 0) & ((V.zi - Z) % 4 == 0), QZ); V.lay(y, box(V, X - 2, Z - 2, X + 2, Z + 2), WARM if y < 88 else GOLD)
    V.lay(78, box(V, X - 9, Z - 9, X + 9, Z + 9), QZ); V.rise(box(V, X - 9, Z - 9, X + 9, Z + 9), 91, 94, QZ); V.lay(93, box(V, X - 9, Z - 9, X + 9, Z + 9) & ~box(V, X - 8, Z - 8, X + 8, Z + 8), WARM); [V.lay(95 + k, box(V, X - 8 + k * .32, Z - 8 + k * .32, X + 8 - k * .32, Z + 8 - k * .32), 'green_terracotta' if k < 24 else GOLD) for k in range(27)]
    m = box(V, 68, 22, 92, 100); e = m & ~box(V, 70, 24, 90, 98); u = np.where((V.xi == 68) | (V.xi == 92) | (V.xi == 69) | (V.xi == 91), V.zi, V.xi)
    for y in range(1, 33): V.lay(y, m & ~e, 'air' if y % 8 else 'cherry_planks'); a = 'pink_terracotta' if y > 16 else QZ; V.lay(y, e, a); V.lay(y, e & (y > 16) & (((u + y) % 6 == 0) | ((u - y) % 6 == 0)), 'white_terracotta'); (y < 8) and V.lay(y, e & (u % 5 > 1), 'air' if y < 6 else QZ); (8 < y < 16) and V.lay(y, e & (u % 4 > 1), WARM if y in (10, 11) else 'air' if y < 14 else QZ); (20 < y < 27) and V.lay(y, e & (u % 10 > 6), WARM)
    V.lay(33, m, QZ); V.lay(34, e & (u % 2 == 0), QZ); V.lay(35, e & (u % 4 == 0), QZ); V.lay(1, m & ~e, 'magenta_carpet'); door(V, 26, 0, 13, 9, 0, 'z', 5); return V


def volcano():
    """A mountain of black rock in a lagoon under palms; it burns from the top. Behind it a house of three arms, white and gold by turns."""
    V = Vol(-100, -4, -96, 76, 140, 96); M = bar(V, -52, 0, -20, -84, 22) | bar(V, -52, 0, -20, 84, 22) | bar(V, -52, 0, -96, 0, 22) | disc(V, -52, 0, 17); P = box(V, -44, -50, 2, 50); hall(V, P, 0, 12, QZ, G('yellow'), carpets=('lime', 'yellow'), wood='jungle', arch=5)
    sk = [[[QZ] * 8, ['white_concrete'] * 8, [QZ if b % 4 == 0 else WARM if (b // 4 * 3 + f * 2) % 7 < 2 else G('orange') for b in range(8)], [QZ if b % 4 == 0 else WARM if (b // 4 * 3 + f * 2) % 7 < 2 else G('orange') for b in range(8)]] for f in range(7)]; h = tower(V, M, 0, 30, sk, 4, cornice=GOLD, carpet='yellow', core=(-52, 18), ribs=(24, 2, GOLD, WARM)); L = disc(V, 38, 0, 34, 74) & (V.x > 6)
    V.rise(L, -4, -4, 'prismarine'); V.rise(L, -3, 0, 'water[level=0]'); V.lay(-4, L & (V.xi % 7 == 0) & (V.zi % 7 == 0), COOL); e = nd.binary_dilation(L, iterations=2) & ~L; V.lay(0, e, 'smooth_sandstone'); V.lay(1, e & ((V.xi * 3 + V.zi) % 5 < 2), 'cobblestone'); r = np.random.default_rng(3); n = nd.gaussian_filter(r.normal(size=V.x.shape), 3); n /= n.std()
    q = np.hypot(V.x - 34, V.z); a = np.arctan2(V.z, V.x - 34)
    for y in range(-3, 31): R = 27 * (1 - (max(0, y) / 33.) ** .8) + 3 + n * 1.8; m = q <= R; V.lay(y, m, 'blackstone'); V.lay(y, m & (n > .6), 'basalt[axis=y]'); g = m & (np.abs(np.sin(a * 2.5 + y * .12 + n * .5)) < .22 - y * .001); V.lay(y, g, 'magma_block' if y % 3 else AMBER); y > 26 and V.lay(y, q <= R - 3, 'air'); y == 26 and V.lay(y, q <= 5, AMBER); y == 27 and V.lay(y, q <= 5, 'orange_stained_glass')
    door(V, 2, 0, 11, 8, 0, 'z', 5); return V


def bronze():
    """Two thin houses of brown glass bent the same way, ruled with white lines at every floor, each cut off in a slope at the top; a hill of pines hides their foot."""
    V = Vol(-96, 0, -112, 84, 200, 112); P = box(V, -52, -96, 30, 96) & (np.hypot(V.x + 230, V.z) < 262); hall(V, P, 0, 12, 'brown_terracotta', 'orange_stained_glass', carpets=('brown', 'red'), wood='mangrove', light=AMBER)
    sk = [[['white_concrete'] * 8, [G('brown')] * 8, [G('brown')] * 8, [WARM if (b * 5 + f * 3) % 11 == 0 else G('orange') if (b + f) % 7 == 0 else G('brown') for b in range(8)]] for f in range(11)]
    for z0, n, w in ((-54, 46, 1), (54, 38, -1)):
        M = arc(V, -150 + 30, z0, 78, 19, -40, 40); h = tower(V, M, 0, n, sk, 4, carpet='brown', core=(-42, z0), top=False)
        for y in range(h - 46, h + 1): cut = M & ((V.z - z0) * w > 50 - (y - h + 46) * 2.0); V.lay(y, cut, 'air'); d, _ = shell(M & ~cut); V.lay(y, M & ~cut & (d <= 1) & ((V.z - z0) * w > 47 - (y - h + 46) * 2.0), 'white_concrete' if y % 4 else WARM); y == h and V.lay(y, M & ~cut, 'brown_concrete')
        for y in range(h - 44, h, 1): cut = M & ((V.z - z0) * w > 50 - (y - h + 46) * 2.0); V.lay(y - 1, cut & (V.a[y - 1 - V.y0] > 0) & ((V.z - z0) * w <= 52 - (y - 1 - h + 46) * 2.0), 'brown_concrete')
    r = np.random.default_rng(9); hill = np.clip(9 - np.abs(V.x - 52) * .55, 0, 9) * np.clip((94 - np.abs(V.z)) / 20, 0, 1) * (np.abs(V.z) > 13)
    for y in range(0, 10): V.lay(y, hill > y, 'grass_block[snowy=false]' if y else 'dirt'); V.lay(y, hill > y + 1, 'dirt')
    for _ in range(70):
        x, z = int(r.integers(40, 66)), int(r.integers(-92, 93))
        if abs(z) < 16: continue
        y = int(np.ceil(hill[z - V.z0, x - V.x0])); t = int(r.integers(7, 12)); V.rise(box(V, x, z, x, z), y, y + t, 'spruce_log[axis=y]'); [V.lay(y + k, (np.hypot(V.x - x, V.z - z) <= (t + 2 - k) * .33 + (.7 if k % 2 else 0)), leaf('spruce'), 'none') for k in range(2, t + 2)]
    porch(V, 30, -15, 66, 15, 0, 9, 'brown_terracotta', GOLD, 'polished_granite', AMBER); door(V, 30, 0, 13, 8, 0, 'z', 6); return V


def bigtop():
    """A circus that has settled down for good: a tent of pink and white as high as a church, small tents about it, a glass dome with a track inside, a plain pink house of rooms behind."""
    V = Vol(-112, 0, -96, 84, 130, 96); sk = lit('pink_terracotta', G('magenta'), PINK, 6, 2, 4, 6, 4, 'white_terracotta', 4, 'white_terracotta'); M = box(V, -106, -84, -84, 60); h = tower(V, M, 0, 26, sk, 4, cornice='white_concrete', carpet='pink', core=(-95, 0), ribs=(18, 3, 'white_concrete', PINK)); P = box(V, -82, -66, 24, 66); hall(V, P, 0, 13, 'white_concrete', G('pink'), carpets=('pink', 'yellow'), wood='birch', light=PINK)
    def tent(x, z, R, y0, w, hh, a, b, u=12):
        q = np.hypot(V.x - x, V.z - z); t = np.arctan2(V.z - z, V.x - x); k = np.floor(t * u / math.pi) % 2 == 0
        for y in range(y0, y0 + w): S = (q <= R + .3) & (q > R - 1.4); V.lay(y, (q <= R - 1.4), 'air'); V.lay(y, S, a); V.lay(y, S & k, b); y == y0 + w - 1 and V.lay(y, (q <= R + 2) & (q > R), WARM)
        for y in range(hh): r1 = R * (1 - y / hh) ** 1.55 + 1.2 + (1.6 if y < 2 else 0); r2 = R * (1 - (y + 1) / hh) ** 1.55 + 1.2; S = (q <= r1 + .3) & (q > r2 - 1.2); V.lay(y0 + w + y, q <= r2 - 1.2, 'air'); V.lay(y0 + w + y, S, a); V.lay(y0 + w + y, S & k, b); V.lay(y0 + w + y, S & (np.abs((t * u / math.pi) % 1) < .07) & (y % 3 == 0), WARM)
        V.rise(q < 1, y0 + w + hh - 1, y0 + w + hh + 8, GOLD); [V.set(x, y0 + w + hh + 6 + i, z + 1 + j, 'red_wool') for i in (0, 1) for j in range(4)]
    tent(46, 0, 30, 1, 16, 38, 'white_concrete', 'pink_concrete', 14); [tent(x, z, 11, 1, 8, 15, 'white_concrete', c, 8) for x, z, c in ((62, -46, 'red_concrete'), (40, -60, 'yellow_concrete'), (62, 46, 'light_blue_concrete'), (40, 60, 'lime_concrete'))]
    V.lay(1, disc(V, 46, 0, 28), 'yellow_carpet'); V.lay(1, disc(V, 46, 0, 12), 'red_carpet'); V.rise(disc(V, 46, 0, 13) & ~disc(V, 46, 0, 12), 1, 1, 'white_concrete')
    dome(V, -34, 0, 14, 36, G('magenta'), G('pink'), 'white_concrete', 34); track(V, [(-34 + 28 * math.cos(a), 20 + 8 * math.sin(a * 3), 28 * math.sin(a)) for a in np.arange(0, 6.2, .7)], 'yellow_concrete', 'white_concrete', 15); door(V, 74, 0, 11, 9, 0, 'z', 6); door(V, 20, 0, 11, 9, 0, 'z', 9); return V


def lyre():
    """A house in the shape of a lyre: two arms that bend out and in again, and between them seven strings of light drawn up into the sky."""
    V = Vol(-40, 0, -84, 60, 176, 84); P = box(V, -28, -76, 40, 76); hall(V, P, 0, 13, 'black_concrete', G('light_blue'), carpets=('blue', 'magenta'), wood='warped', light=COOL)
    for f in range(37):
        y = 13 + f * 4; t = f / 36; c = 10 + 46 * math.sin(math.pi * min(1, .12 + t * .78)) ** 1.25; w = 13 - 4 * t
        for s in (-1, 1):
            m = box(V, -16, s * c - w, 14, s * c + w); V.lay(y, m, 'white_concrete')
            for q in (1, 2, 3): e = m & ~box(V, -15, s * c - w + 1, 13, s * c + w - 1); V.lay(y + q, m & ~e, 'air'); V.lay(y + q, e, G('blue')); V.lay(y + q, e & (((V.zi * 3 + V.xi + f * 5) % 11) < 2) & (q > 1), COOL); V.lay(y + q, e & (np.abs(V.z - s * (c + w)) < 1.2) & (np.abs(V.x - 14) < 1), COOL); V.lay(y + q, e & (np.abs(V.z - s * (c - w)) < 1.2) & (np.abs(V.x - 14) < 1), PINK)
            V.lay(y + 1, m & (V.xi % 6 == 0) & ~e, 'light_blue_carpet'); V.lay(y + 4, m, 'white_concrete')
    V.rise(box(V, -8, -52, 6, 52), 140, 144, 'white_concrete'); V.lay(142, box(V, 7, -52, 7, 52), COOL); V.rise(box(V, -8, -20, 6, 20), 13, 18, 'white_concrete')
    for i in range(-3, 4): V.rise(box(V, 0, i * 5, 0, i * 5), 18, 139, [COOL, PINK, WARM, GREEN, WARM, PINK, COOL][i + 3]); V.lay(145, box(V, -1, i * 5 - 1, 1, i * 5 + 1), 'iron_block'); V.set(0, 146, i * 5, 'beacon', dict(id='minecraft:beacon'))
    for s in (-1, 1): dome(V, -1, s * 38, 162, 8, 'white_concrete', G('light_blue')) if False else None
    door(V, 40, 0, 13, 9, 0, 'z', 5); screen(V, 41, 3, -48, 40, 9, 'east', waves('blue', 'magenta', 'light_blue', 'purple')); screen(V, 41, 3, 48, 40, 9, 'east', waves('magenta', 'blue', 'purple', 'light_blue')); return V


def needle():
    """Three white legs drawn together, one shaft, a round house of glass two hundred and forty over the street, a red mast."""
    V = Vol(-34, 0, -34, 34, 330, 34); q = V.r; t = np.arctan2(V.z, V.x)
    for y in range(1, 236):
        k = max(0, 1 - y / 150); leg = [np.hypot(V.x - (6 + 24 * k ** 1.6) * math.cos(a), V.z - (6 + 24 * k ** 1.6) * math.sin(a)) for a in (0, 2.094, 4.189)]; w = 2.6 + 2.4 * k; m = np.minimum.reduce(leg) <= w; V.lay(y, m, 'white_concrete'); V.lay(y, (q <= 5) & (q > 3.6), 'white_concrete' if y % 12 else COOL); y % 24 == 0 and V.lay(y, q <= 8, 'white_concrete'); V.lay(y, m & (q >= 6 + 24 * k ** 1.6 + w - 1) & (y % 6 == 0), COOL)
    for y in range(236, 276):
        v = y - 236; R = 7 + 23 * min(1, v / 14.) ** .7 if v < 16 else 30 - (v - 16) * .30 if v < 28 else 26 - (v - 28) * 1.7; S = (q <= R) & (q > R - 1.6); V.lay(y, q <= R - 1.6, 'air' if v % 8 else 'smooth_quartz'); V.lay(y, S, 'white_concrete'); (v in (17, 18, 19, 25, 26, 27)) and V.lay(y, S, G('light_blue')); (v in (15, 23)) and V.lay(y, S, np and PINK if v == 15 else COOL); V.lay(y, S & (np.floor(t * 16 / math.pi) % 4 == 0) & (v in (17, 18, 19, 25, 26, 27)), 'white_concrete'); v % 8 == 1 and V.lay(y, (q <= R - 2), 'blue_carpet')
    for y in range(276, 330): V.lay(y, q <= 3.4 * (1 - (y - 276) / 60), 'red_concrete' if (y // 8) % 2 else 'white_concrete')
    V.set(0, 329, 0, ROSY); V.rise((q <= 3), 1, 244, 'air'); V.rise((V.xi == 0) & (V.zi == 2), 1, 262, 'ladder[facing=north,waterlogged=false]'); V.rise((V.xi == 0) & (V.zi == 3), 1, 262, 'white_concrete'); hall(V, (q <= 32) & (q > 7), 0, 9, 'white_concrete', G('blue'), carpets=('blue', 'red'), light=COOL); door(V, 30, 0, 9, 7, 0, 'z', 5); return V


def _dressed(f):
    import vegas_halls
    return lambda: vegas_halls.dress(f(), f.__name__)


for _n in ('pyramid', 'castle', 'skyline', 'lakeside', 'paris', 'emerald', 'chips', 'rome', 'venice', 'volcano', 'bronze', 'bigtop', 'lyre'): globals()[_n] = _dressed(globals()[_n])
