"""The great buildings of the Purgatory Kingdom's quarters (A2-2, A2-5): the market's hall and the golden square, the foundry with its three furnaces, the hall of three crucibles and the retort tower, the drill court of a hundred
hammers and the keep over it, the barns and fungus fields, the river harbour, the house of healing, the envoys' gate. Each is drawn with its middle at 0, 0, its front to the south; y 0 is the ground's top block."""
import math

import numpy as np

from kit3 import D, lamp, sb, st, trap, wl
from vol3 import Vol

BR, PB, NB, RB, GOLD, GILT, TRIM, LIGHT, SHR = 'polished_blackstone_bricks', 'polished_blackstone', 'nether_bricks', 'red_nether_bricks', 'gold_block', 'gilded_blackstone', 'chiseled_polished_blackstone', 'ochre_froglight[axis=y]', 'shroomlight'
FIRE = 'fire[age=0,east=false,north=false,south=false,up=false,west=false]'


def wave(u, p): return np.abs((u + p / 2) % p - p / 2)                  # the distance from the nearest of a row of lines p apart


def bazaar():
    """The hall of the beaten gold: a hundred and fifty by ninety, its nave under ribs, a dome where the two naves cross; stalls in the aisles."""
    V = Vol(-77, -3, -47, 77, 70, 47); x, z = np.abs(V.x), np.abs(V.z); r = V.r; m = (x <= 74) & (z <= 43); V.rise((x <= 76) & (z <= 46), -3, 0, 'blackstone'); V.lay(0, m, PB); V.lay(0, m & ((np.floor(x / 4) + np.floor(z / 4)) % 2 == 0), RB); V.lay(0, ((z <= 5) | (x <= 5)) & m, BR); V.lay(0, ((wave(z, 200) == 5) & (x <= 74)) | ((x == 5) & (z <= 43)), GOLD)
    for y in range(1, 45):
        nave = (z <= 13) | (x <= 13); u = np.where(z <= 13, z, x); w = np.where(z <= 13, x, z); top = np.where(nave, 26 + 13 * np.sqrt(np.clip(1 - (u / 13.5) ** 2, 0, 1)), 15 + 5 * np.sqrt(np.clip(1 - (((np.minimum(x, 1e9) * 0 + z) - 28) / 15.5) ** 2, 0, 1))); top = np.where(m, top, -1); rib = wave(w, 10) < 1; V.lay(y, m & (y < top - 1), 'air'); s = m & (y >= top - 1.2) & (y < top + .4); V.lay(y, s, NB); V.lay(y, s & rib, GOLD); V.lay(y, s & (wave(w + 5, 10) < 1.2) & (y % 5 < 2), SHR)
        e = m & ((x > 72.5) | (z > 41.5)); q = np.where(x > 72.5, z, x); k = wave(q, 10); lim = np.where(nave & (((x > 72.5) & (z <= 13)) | ((z > 41.5) & (x <= 13))), top, 15); V.lay(y, e & (y <= lim), BR); V.lay(y, e & (y <= 14) & (k < 1.2), PB); V.lay(y, e & (y > 2) & (k > 2.2) & (y < 12 - (5 - k) * .0 - np.maximum(0, wave(q + 5, 10) - 1) ** 2 * .9), 'orange_stained_glass' if y % 4 else GOLD); V.lay(y, e, GOLD) if y == 14 else None
        big = m & (((x > 72.5) & (z <= 11)) | ((z > 41.5) & (x <= 11))); h = np.where(x > 72.5, z, x); V.lay(y, big & (y < 34 - (h / 5) ** 2), GOLD); V.lay(y, big & (y < 32.5 - (h / 5) ** 2) & (h < 10), RB); V.lay(y, big & (y > 14) & (y < 30 - (h / 4) ** 2) & (h < 8), 'orange_stained_glass' if y % 5 else GOLD); V.lay(y, big & (h <= 5) & (y < 11 - h * .5), 'air')
        p = m & (wave(w, 10) < .6) & (np.abs(u - 13.5) < 1) & nave | m & ~nave & (wave(x, 10) < .6) & (np.abs(z - 28) < .6); V.lay(y, p & (y < top - 1), PB if y % 8 else GOLD)
    for y in range(26, 66): t = max(0, (y - 38) / 22); R = 17 if y < 38 else 17 * math.sqrt(max(0, 1 - t * t)); a = V.t / (2 * math.pi) * 12; k = np.abs((a + .5) % 1 - .5) * r * .52; s = (r <= R) & (r > R - 1.6 - t * 3); V.lay(y, r <= R - 1.6, 'air'); V.lay(y, s, NB if y >= 38 else BR); V.lay(y, s & (k < .9), GOLD); V.lay(y, s & (k > 2) & (28 < y < 36), 'orange_stained_glass') ; V.lay(y, s, GOLD) if y in (26, 37) else None
    V.rise(r <= 2.2, 60, 63, GOLD); V.rise(r < .8, 64, 70, GOLD)
    for i, (X, Z) in enumerate([(a, b) for a in range(-65, 66, 10) for b in (-34, -21, 21, 34) if abs(a) > 14]):
        for a in range(-2, 3):
            for b in range(-2, 3):
                if abs(a) == abs(b) == 2: V.set(X + a, 1, Z + b, 'crimson_fence'); V.set(X + a, 2, Z + b, 'crimson_fence'); V.set(X + a, 3, Z + b, 'crimson_fence')
                V.set(X + a, 4, Z + b, ('red_wool', 'orange_wool', 'yellow_wool')[i % 3] if a % 2 else 'black_wool'); abs(b) == 1 and abs(a) < 2 and V.set(X + a, 1, Z + b, ['raw_gold_block', GOLD, 'quartz_block', 'nether_wart_block', 'barrel[facing=up,open=false]', 'ancient_debris[axis=y]' if False else 'gilded_blackstone'][(i + a + b) % 6])
    V.rise(r <= 8, 0, 0, GOLD); V.lay(1, (r <= 7) & (r > 5.5), PB); V.lay(0, r <= 5.5, 'magma_block'); V.lay(1, r <= 5.5, 'lava[level=0]'); V.rise(r <= 1.5, 0, 8, PB); V.lay(9, r <= 3, GOLD); return V


def altar():
    """The golden square's fire: a bowl twenty-four across on eight piers, steps on every side."""
    V = Vol(-24, -2, -24, 24, 34, 24); r, o, a = V.r, V.o, V.t / (2 * math.pi); V.rise(o <= 23, -2, 0, 'blackstone')
    for y in range(0, 7): V.lay(y, o <= 23 - y * 1.4, BR); V.lay(y, (o <= 23 - y * 1.4) & (o > 22 - y * 1.4), GOLD if y in (0, 6) else PB)
    V.lay(6, o <= 12, RB); V.lay(6, (o <= 13) & (np.abs((a * 8 + .5) % 1 - .5) * r * .78 < .8), GOLD); k = np.abs((a * 8 + .5) % 1 - .5) * r * .785
    for y in range(7, 20): V.lay(y, (r <= 9.5) & (r > 6.5) & (k < 1.2), GILT if y % 4 else GOLD); V.lay(y, (r <= 3 - (y > 9)), PB if y % 4 else GOLD)
    for y in range(18, 27): R = 7 + 5 * math.sqrt((y - 17) / 9); V.lay(y, r <= R, GOLD if y in (18, 26) else GILT); V.lay(y, r <= R - 1.6, 'magma_block' if y < 25 else 'lava[level=0]'); V.lay(y, (r <= R + .6) & (r > R - 1.2) & (k < 1), GOLD)
    for y in range(26, 34): V.lay(y, (r <= 12.4) & (r > 11) & (np.abs((a * 16 + .5) % 1 - .5) * r * .39 < .7) & (y < 30), GOLD); V.lay(y, (r < 5 * (1 - (y - 26) / 8)), 'shroomlight' if y < 31 else LIGHT)
    return V


def foundry():
    """The great foundry: three furnaces like bottles, a hundred and twenty high, a casting hall at their feet where the iron runs in channels."""
    V = Vol(-86, -4, -44, 86, 126, 44); X, Z = V.x, V.z; ax = np.abs(X); V.rise((ax <= 84) & (np.abs(Z) <= 42), -4, 0, 'blackstone'); V.lay(0, (ax <= 84) & (np.abs(Z) <= 42), 'polished_deepslate'); V.lay(0, (ax <= 84) & (np.abs(Z) <= 42) & (wave(X, 12) < 1), PB)
    c = 14; h0 = (ax <= 80) & (Z >= -12) & (Z <= 38); H = 26                                           # the hall: z -12 .. 38
    for y in range(1, 40):
        ridge = wave(Z - 1, 17); top = H + 8 - ridge * .9; V.lay(y, h0 & (y < top), 'air'); s = h0 & (y >= top - .2) & (y < top + 1.2); V.lay(y, s, 'deepslate_tiles'); V.lay(y, s & (((Z - 1) % 17) > 8.5) & (wave(X, 6) > .6), 'orange_stained_glass'); V.lay(y, s & (wave(X, 20) < 1), 'waxed_cut_copper'); e = h0 & ((ax > 78.5) | (Z > 36.5) | (Z < -10.5)); q = np.where(ax > 78.5, Z - 13, X); k = wave(q, 10); V.lay(y, e & (y <= np.minimum(top, 60)), BR); V.lay(y, e & (y < H) & (k < 1.3), 'polished_basalt[axis=y]'); V.lay(y, e & (y > 4) & (y < H - 3) & (k > 2.4) & (y % 9 > 1), 'orange_stained_glass' if y % 3 else 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]'); V.lay(y, e, 'waxed_cut_copper') if y in (2, H - 1) else None
        V.lay(y, h0 & (Z > 36) & (wave(X, 40) < 5) & (y < 9), 'air'); p = h0 & (wave(X, 20) < 1.1) & (wave(Z - 1, 17) > 7.5); V.lay(y, p & (y < top), 'polished_basalt[axis=y]' if y % 6 else 'waxed_cut_copper')
    for cx in (-50, 0, 50):                                             # the furnaces
        r = np.hypot(X - cx, Z + 27); a = np.arctan2(Z + 27, X - cx) / (2 * math.pi)
        for y in range(1, 122):
            R = 14 if y < 10 else 14 - (y - 10) * .02 if y < 34 else 13.5 - (y - 34) * .16 if y < 80 else 6.1 - (y - 80) * .02; R = R + (1.8 if y in (10, 34, 60, 80, 104, 119, 120) else 0); s = (r <= R) & (r > R - 2.4); k = np.abs((a * 8 + .5) % 1 - .5) * r * .785; V.lay(y, r <= R - 2.4, 'air' if y > 26 else 'magma_block' if y % 4 == 0 else 'lava[level=0]'); V.lay(y, s, BR if y < 80 else 'polished_deepslate'); V.lay(y, (r <= R + .6) & (r > R - 2) & (k < 1.1), 'waxed_oxidized_cut_copper' if y > 34 else 'polished_basalt[axis=y]'); V.lay(y, s, 'waxed_cut_copper') if y in (10, 34, 60, 80, 104, 119, 120) else None
            if y < 34: V.lay(y, s & (np.abs((a * 8) % 1 - .5) * r * .785 < 1.2) & (y % 11 in (4, 5, 6, 7)), 'orange_stained_glass')
            elif y < 80: V.lay(y, s & (np.abs((a * 8) % 1 - .5) * r * .785 < .7) & (y % 9 in (3, 4, 5)), 'shroomlight')
        V.lay(118, r <= 4, 'magma_block'); [V.set(cx + i, 119, -27 + j, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]') for i in (-1, 1) for j in (-1, 1)]
        m = (np.abs(X - cx) <= 2) & (Z >= -14) & (Z <= 30); V.lay(0, m & (np.abs(X - cx) <= 1), 'lava[level=0]'); V.lay(-1, m, 'magma_block'); V.lay(1, m & (np.abs(X - cx) == 2), 'polished_blackstone_wall'); V.rise((np.abs(X - cx) <= 2) & (Z >= -14) & (Z < -9), 1, 6, 'air'); V.lay(1, (np.abs(X - cx) <= 3) & (Z >= 26) & (Z <= 31), PB); V.lay(1, (np.abs(X - cx) <= 2) & (Z >= 27) & (Z <= 30), 'lava[level=0]')
        for i, zz in enumerate((-4, 6, 16)): [V.set(cx + s * 9, 1, zz + j, b) for s in (-1, 1) for j, b in enumerate(('anvil[facing=east]', 'smithing_table', 'blast_furnace[facing=south,lit=true]', 'grindstone[face=floor,facing=south]'))]
    for x in range(-70, 71, 20):                                        # lamps on long chains over the floor
        for z in (-3, 14, 30): yy = next((y for y in range(38, 10, -1) if V.get(x, y, z) not in (None, 'air')), 24); [V.set(x, y, z, 'chain[axis=y,waterlogged=false]') for y in range(13, yy)]; [V.set(x + i, 12, z + j, SHR if i == j == 0 else 'waxed_cut_copper') for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for y0 in (60, 61, 62): V.lay(y0, (np.abs(Z + 27) <= 2) & (ax <= 50) & (np.hypot(wave(X, 50), Z + 27) > 9), 'polished_deepslate' if y0 == 60 else 'air'); y0 == 61 and V.lay(61, (np.abs(np.abs(Z + 27) - 2) < .5) & (ax <= 50) & (np.hypot(wave(X, 50), Z + 27) > 10), 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
    return V


def crucibles():
    """The hall of the three crucibles, where the great alchemist works and fights: 190 by 150, eighty-five high, three columns of glass with fire in them, cooling channels, galleries on two levels, a roof of ribs and green glass."""
    V = Vol(-97, -4, -77, 97, 96, 77); X, Z = V.x, V.z; ax, az = np.abs(X), np.abs(Z); q = np.maximum(ax / 95, az / 75); o = np.maximum(q, (ax / 95 + az / 75) / 1.5); m = o <= 1; V.rise(m, -4, 0, 'deepslate_tiles'); V.lay(0, m & ((np.floor(X / 5) + np.floor(Z / 5)) % 2 == 0), 'polished_deepslate'); OX, OC = 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper'; u = np.where(ax / 95 > az / 75, Z, X)
    for y in range(1, 97):
        t = max(0, (y - 52) / 34); lim = math.sqrt(max(0, 1 - t ** 1.7)) if y > 52 else 1; s = (o <= lim) & (o > lim - .024 - t * .05); V.lay(y, o <= lim - .02, 'air') if lim > 0 and y < 86 else None; k = wave(u, 15)
        if y <= 52: V.lay(y, s, 'polished_deepslate'); V.lay(y, (o <= 1.012) & (o > .955) & (k < 1.4), OC); V.lay(y, s & (k > 3) & (y % 26 > 5) & (y % 26 < 23 - np.maximum(0, 5 - k) ** 2), 'lime_stained_glass' if y % 6 else OX); V.lay(y, (o <= 1.012) & (o > .96), GOLD if y != 1 else PB) if y in (1, 26, 52) else None
        elif lim > 0: V.lay(y, s, 'lime_stained_glass'); V.lay(y, s & ((k < 1.2) | (y % 8 == 0)), OC); V.lay(y, s & (o < .12), GOLD)
        for y0, w in ((14, .82), (30, .86)):
            if y == y0: V.lay(y, (o < .975) & (o > w), 'warped_planks'); V.lay(y, (o < w + .012) & (o > w - .002), OC)
            if y == y0 + 1: V.lay(y, (o < w + .010) & (o > w - .001), 'warped_fence[east=true,north=true,south=true,waterlogged=false,west=true]')
            if y < y0 and y0 == 14: V.lay(y, (o < w + .012) & (o > w - .006) & (wave(u, 15) < 1), OX)
        V.lay(y, (o > .9) & (((az < 7) & (y < 11)) | ((ax < 7) & (y < 11))) & (o <= 1.02), 'air') if y < 11 else None
    for i, (cx, cz) in enumerate(((-48, 10), (48, 10), (0, -34))):
        r = np.hypot(X - cx, Z - cz); a = np.arctan2(Z - cz, X - cx) / (2 * math.pi); k = np.abs((a * 8 + .5) % 1 - .5) * r * .785
        for y in range(1, 74):
            R = 13 if y < 5 else 10; V.lay(y, r <= R, PB if y < 5 else 'lava[level=0]' if y < 58 else 'orange_stained_glass'); V.lay(y, (r <= R) & (r > R - 1.2), OC if y < 5 or y > 60 or y % 14 == 0 else ('orange', 'lime', 'purple')[i] + '_stained_glass'); V.lay(y, (r <= R + 1) & (r > R - .5) & (k < 1), OX); V.lay(y, (r < R - 1.2) & (y % 7 == 3) & (y < 58), 'magma_block')
            if y > 60: V.lay(y, r <= 10 - (y - 60) * .55, OC)
        g = (r <= 19) & (r > 16); V.lay(0, g, 'magma_block' if i == 0 else 'lava[level=0]'); V.lay(0, g & ((np.abs(X - cx) < 3) | (np.abs(Z - cz) < 3)), 'iron_block'); V.lay(1, (np.abs(r - 13.6) < .7), 'iron_bars[east=true,north=true,south=true,waterlogged=false,west=true]')
    V.lay(0, m & (np.abs(Z - 40) < 1.6) & (ax < 80), 'water[level=0]'); V.lay(0, m & (np.abs(Z - 40) < 1.6) & (wave(X, 16) < 2), OC)
    for x in range(-78, 79, 13):
        for z in (-66, 60): [V.set(x + i, 1, z, ['cauldron', 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]', 'bookshelf', 'lectern[facing=south,has_book=false,powered=false]', 'amethyst_block'][i + 2]) for i in range(-2, 3)]; [V.set(x + i, 2, z, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]' if i == 0 else 'lime_stained_glass' if i == 2 else 'air') for i in (0, 2)]
    return V


def retort():
    """The alchemists' tower, a hundred and eighty high: three globes of glass on one stem, a pipe winding about it from globe to globe."""
    V = Vol(-26, -4, -26, 26, 184, 26); r, a = V.r, V.t / (2 * math.pi); OX, OC = 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper'; V.rise(V.o <= 22, -4, 0, 'deepslate_tiles'); G = ((58, 21, 'lime'), (108, 16, 'cyan'), (150, 11, 'purple'))
    for y in range(1, 184):
        R = 18 - y * .25 if y < 26 else 11.5 - y * .045; s = (r <= R) & (r > R - 2); k = np.abs((a * 8 + .5) % 1 - .5) * r * .785; V.lay(y, r <= R - 2, 'air' if y % 12 else 'warped_planks'); V.lay(y, s, 'polished_deepslate'); V.lay(y, (r <= R + .7) & (r > R - 1.5) & (k < .9), OC); V.lay(y, s & (np.abs((a * 8) % 1 - .5) * r * .785 < 1) & (y % 12 > 3) & (y % 12 < 9), 'lime_stained_glass'); V.lay(y, s, OX) if y % 12 == 0 else None
        for c, q, g in G:
            d = y - c
            if abs(d) <= q: w = math.sqrt(q * q - d * d); th = max(1.6, w - math.sqrt(max(0, q * q - (abs(d) + 1) ** 2)) + .4); V.lay(y, r <= w - th, 'air'); s2 = (r <= w) & (r > w - th); V.lay(y, s2, g + '_stained_glass'); V.lay(y, s2 & ((k < .8) | (d in (0, 7, -7))), OC); V.lay(y, (r <= w) & (r > 3), 'warped_planks') if d in (-q // 2, q // 3) else None; V.lay(y, (r <= 4) & (r > 2.6), OX); V.lay(y, (r <= 2.6), 'verdant_froglight[axis=y]' if y % 5 == 0 else 'air')
        if y > 164: q = 6 * (1 - (y - 164) / 20); V.lay(y, r <= q, OC); V.lay(y, r < 1, GOLD)
    for i in range(1500): t = i / 1500; y = 4 + t * 140; R = (18 - y * .25 if y < 26 else 11.5 - y * .045) + 2.6; g = [q for c, q, _ in G if abs(y - c) < q]; w = max([R] + [math.sqrt(q * q - (y - c) ** 2) + 2 for c, q, _ in G if abs(y - c) < q]); b = t * 2 * math.pi * 5; V.set(round(w * math.cos(b)), round(y), round(w * math.sin(b)), 'waxed_cut_copper')
    for x in range(-2, 3): [V.set(x, y, z, 'air') for y in range(1, 6 - abs(x)) for z in range(12, 19)]
    d = D(); from terminus_houses import spiral; spiral(d, 1, 162, 'warped_planks', OC, 1); V.paste(d, 0, 0, 0); return V


def drill():
    """The court of a hundred hammers: 180 by 160 under the open sky, stands on all sides, six pillars one may bring down, ramps, a rail for the rams, and at the north the keep a hundred high."""
    V = Vol(-104, -4, -122, 104, 118, 92); X, Z = V.x, V.z; ax, az = np.abs(X), np.abs(Z); q = np.maximum(ax - 78, az - 66); m = q <= 24; V.rise(m, -4, 0, 'deepslate_bricks'); f = q <= 0; V.lay(0, f, 'deepslate_tiles'); V.lay(0, f & (wave(X, 18) < 1), 'polished_deepslate'); V.lay(0, f & (wave(Z, 18) < 1), 'polished_deepslate'); V.lay(0, f & (np.abs(np.hypot(X, Z) - 30) < 1), RB); V.lay(0, f & (np.abs(q + 3) < .6), RB)
    u = np.where(ax - 78 > az - 66, Z, X); gate = (np.where(ax - 78 > az - 66, az, ax) <= 7)
    for y in range(1, 40):
        h = np.where(q > 0, np.where(q < 2, 5, np.where(q < 20, 5 + np.floor((q - 2) / 2) * 1.5, 33)), 0); s = m & (q > 0) & (y <= h); V.lay(y, s, 'deepslate_bricks'); V.lay(y, s & (y > h - 1.5) & (q >= 2) & (q < 20), 'deepslate_tiles'); V.lay(y, m & (q >= 2) & (q < 20) & (np.floor(h) + 1 == y) & (np.floor(q) % 2 == 0) & (wave(u, 24) > 1.5), 'polished_blackstone_slab[type=bottom,waterlogged=false]')
        w = m & (q >= 20); k = wave(u, 12); V.lay(y, w & (y < 34) & (q < 22), 'air'); V.lay(y, w & (y < 34) & (q >= 22), 'deepslate_tiles'); V.lay(y, m & (q >= 22) & (y < 36) & (k < 1.6), PB if y % 9 else RB); V.lay(y, m & (q >= 22.8) & (k > 3) & (y % 17 > 4) & (y % 17 < 14) & (y < 33), RB); V.lay(y, m & (q >= 22.8) & (k > 5) & (y % 17 > 6) & (y % 17 < 12) & (y < 33), SHR); V.lay(y, m & (q >= 21) & (y == 33), PB); V.lay(y, m & (q >= 23) & (y in (34, 35)) & (np.floor(u) % 4 < 2), PB)
        V.lay(y, m & (q > 0) & gate & (y < 13), 'air') if y < 13 else V.lay(y, m & (q > 0) & gate, RB) if y == 13 else None
        for sx in (-1, 1):
            for cz in (-34, 0, 34): b = np.maximum(np.abs(X - sx * 42), np.abs(Z - cz)); V.lay(y, (b <= (5 if y < 4 else 3.5 if y < 26 else 5)) & (y < 30), 'polished_basalt[axis=y]' if y % 7 else RB); V.lay(y, b <= 2, FIRE if y == 31 else 'netherrack') if y in (30, 31) else None
    for z in (-50, 50): V.lay(0, f & (np.abs(Z - z) < 1.6) & (ax < 70), 'iron_block'); V.lay(1, f & (np.abs(Z - z) < .6) & (ax < 70), 'rail[shape=east_west,waterlogged=false]')
    for sx in (-1, 1): [V.lay(y, (np.abs(X - sx * 66) <= 7) & (Z > -14 + y * 2) & (Z < 14 - y * 0) & (y <= 7), 'polished_deepslate') for y in range(1, 8)]
    for y in range(1, 56):                                              # a tower on each corner of the stands, cloths down the inner walls
        b = np.maximum(np.abs(ax - 95), np.abs(az - 83)); R = 8 if y < 44 else 9.5 if y < 48 else 10 * (1 - (y - 48) / 8); V.lay(y, (b <= R) & (Z < 92), 'deepslate_tiles' if y < 48 else 'blackstone'); V.lay(y, (b <= R + .5) & (b > R - 1.5) & (np.minimum(np.abs(ax - 95), np.abs(az - 83)) < 1) & (Z < 92), RB if y < 44 else PB); V.lay(y, (b <= R) & (Z < 92) & (np.abs(ax - 95) > R - 1) & (np.abs(az - 83) > R - 1), PB)
        if 21 <= y < 33: V.lay(y, m & (q >= 21) & (q < 22) & (wave(u + 12, 24) < 3) & (y > 21 + wave(u + 12, 24)), 'red_wool' if y < 31 else 'black_wool'); V.lay(y, m & (q >= 21) & (q < 22) & (wave(u, 24) < .6) & (y == 28), SHR)
    kx, kz = ax, np.abs(Z + 104)                                       # the keep, behind the north stand
    for y in range(1, 119):
        R = 17 if y < 40 else 14 if y < 72 else 11 if y < 94 else 0
        if R:
            b = np.maximum(kx, kz); o = np.maximum(b, (kx + kz) / 1.55); s = (o <= R) & (o > R - 2.2); g = np.where(kx > kz, Z + 104, X); V.lay(y, o <= R - 2.2, 'air' if y % 13 else 'polished_blackstone'); V.lay(y, s, 'deepslate_tiles'); V.lay(y, (o <= R + 1) & (o > R - 1.5) & (wave(g, R) < 1.2), PB if y % 9 else RB); V.lay(y, s & (wave(g + R / 2, R) < 1.1) & (y % 13 > 4) & (y % 13 < 10), 'iron_bars[east=true,north=true,south=true,waterlogged=false,west=true]' if y % 3 else SHR); V.lay(y, (o <= R + 1.4) & (o > R - 2), RB if y in (39, 71, 93) else PB) if y in (38, 39, 70, 71, 92, 93) else None
        else: t = (y - 94) / 24; R = 12 * (1 - t) ** 1.2; o = np.maximum(kx, kz); V.lay(y, (o <= R) & (o > R - 1.8), 'blackstone' if y % 6 else RB)
    d = D(); from terminus_houses import spiral; spiral(d, 1, 91, PB, PB, 1); V.paste(d, 0, 0, -104); [V.set(x, y, z, 'air') for x in (-1, 0, 1) for y in (1, 2, 3) for z in range(-90, -84)]; return V


def port():
    """The river harbour's light: eighty high, and its crane."""
    V = Vol(-14, -4, -14, 14, 92, 14); r, a = V.r, V.t / (2 * math.pi); OC = 'waxed_oxidized_cut_copper'; V.rise(r <= 13, -4, 0, PB)
    for y in range(1, 92):
        R = 12 - y * .3 if y < 10 else 9 - y * .055 if y < 74 else 7 if y < 84 else 7.5 * (1 - (y - 84) / 8.); s = (r <= R) & (r > R - 1.8); k = np.abs((a * 8 + .5) % 1 - .5) * r * .785; V.lay(y, r <= R - 1.8, 'air'); V.lay(y, s, 'smooth_basalt' if (y // 10) % 2 else BR); V.lay(y, (r <= R + .6) & (r > R - 1.6) & (k < .9), OC) if y < 75 else None
        if 75 <= y < 84: V.lay(y, s & (k >= .9), 'orange_stained_glass'); V.lay(y, r < 2.5, LIGHT if y > 76 else GOLD)
        if y in (74, 84): V.lay(y, (r <= 9) & (r > 1.8 if y == 74 else True), OC)
        if y == 75: V.lay(y, (r <= 9) & (r > 8), 'polished_blackstone_wall')
    d = D(); from terminus_houses import spiral; spiral(d, 1, 74, PB, 'polished_basalt[axis=y]', 1); V.paste(d, 0, 0, 0); [V.set(x, y, z, 'air') for x in (0,) for y in (1, 2, 3) for z in range(7, 13)]; return V


def crane():
    d = D(2)
    for s in (-1, 1): d.box(s * 3, 0, -2, s * 3, 13, -2, 'polished_basalt[axis=y]'); d.box(s * 3, 0, 2, s * 3, 13, 2, 'polished_basalt[axis=y]'); [d.set(s * 3, 1 + k * 3 % 13, -2 + k, 'iron_bars') for k in range(5)]
    d.box(-4, 14, -3, 4, 14, 3, PB); d.box(-2, 15, -2, 2, 18, 0, 'crimson_planks'); d.box(-1, 16, 1, 1, 17, 1, 'orange_stained_glass'); d.box(-3, 19, -3, 3, 19, 1, 'waxed_oxidized_cut_copper')
    for k in range(-6, 22): d.set(0, 20, k, 'crimson_stem[axis=z]'); d.set(0, 21 + max(0, 4 - abs(k) // 3), k, 'chain[axis=z,waterlogged=false]') if k % 1 == 0 and abs(k) < 13 else None
    d.box(0, 21, 0, 0, 25, 0, 'crimson_stem[axis=y]'); d.box(-1, 18, -7, 1, 20, -6, 'iron_block'); d.box(0, 9, 20, 0, 19, 20, 'chain[axis=y,waterlogged=false]'); d.box(-1, 6, 19, 1, 8, 21, 'barrel[facing=up,open=false]'); return d.done()


def barge():
    """A barge for the river of fire: it floats, its floor at the bank's height less two."""
    d = D(6)
    for z in range(-13, 14):
        w = 4 if abs(z) < 9 else 4 - (abs(z) - 8)
        for x in range(-w, w + 1): e = abs(x) == w or abs(z) == 13; d.set(x, -5, z, 'polished_blackstone'); d.set(x, -4, z, 'crimson_planks' if not e else PB); e and d.set(x, -3, z, 'waxed_oxidized_cut_copper')
    for z in (-6, -2, 2): [d.set(x, -3, z + j, ['barrel[facing=up,open=false]', 'raw_gold_block', 'crimson_stem[axis=z]', 'coal_block'][(x + z + j) % 4]) for x in (-2, -1, 1, 2) for j in (0, 1)]; [d.set(x, -2, z, 'barrel[facing=up,open=false]') for x in (-1, 2)]
    d.box(-2, -3, 6, 2, -1, 9, 'crimson_planks'); d.box(-1, -3, 6, 1, -2, 8, 'air'); d.box(-3, 0, 5, 3, 0, 10, 'waxed_oxidized_cut_copper'); d.set(0, -1, 6, SHR); d.box(0, -3, -9, 0, 6, -9, 'crimson_stem[axis=y]'); d.set(0, 7, -9, lamp()); return d.done()


def healing():
    """The house of healing: a cloister eighty by sixty, wards on three sides, a chapel of light on the fourth, stairs down to the stores."""
    V = Vol(-43, -16, -33, 43, 40, 33); X, Z = V.x, V.z; ax, az = np.abs(X), np.abs(Z); m = (ax <= 40) & (az <= 30); c = (ax <= 24) & (az <= 14); g = (ax <= 20) & (az <= 10); V.rise(m, -16, 0, 'blackstone'); V.lay(0, m, PB); V.lay(0, m & ((V.xi + V.zi) % 2 == 0), 'quartz_bricks'); V.lay(0, g, 'crimson_nylium'); V.lay(0, g & ((ax < 2) | (az < 2)), 'smooth_quartz'); V.lay(1, g & (ax >= 2) & (az >= 2) & ((V.xi * 3 + V.zi) % 4 == 0), 'crimson_roots'); r = V.r; V.lay(0, r < 5, 'smooth_quartz'); V.lay(1, (r < 5) & (r > 3.6), 'smooth_quartz'); V.lay(1, r <= 3.6, 'magma_block'); V.rise(r < 1.4, 1, 5, 'quartz_pillar[axis=y]'); V.lay(6, r < 2.2, LIGHT)
    for y in range(1, 24):
        u = np.where(ax / 40 > az / 30, Z, X); w = m & ~c; e = w & ((ax > 38.6) | (az > 28.6) | ((ax <= 25.2) & (az <= 15.2))); k = wave(u, 8); V.lay(y, w & (y < 14), 'air'); arc = (ax <= 25.2) & (az <= 15.2) & w; V.lay(y, e & (y < 14), 'quartz_bricks' if y > 2 else PB); V.lay(y, e & ~arc & (k > 2.2) & (y > 3) & (y < 11), 'red_stained_glass' if y % 4 else 'smooth_quartz'); V.lay(y, arc & (k > 1) & (y < 9 - np.maximum(0, 3 - k) ** 2 * .5), 'air'); V.lay(y, (m | ((ax <= 41) & (az <= 31))) & ~c & ((ax > 38.6) | (az > 28.6)) & (k < 1.1) & (y < 14), 'quartz_pillar[axis=y]'); d = np.minimum(np.minimum(40 - ax, 30 - az), np.maximum(ax - 24, az - 14)); V.lay(y, w & (np.abs(y - 13.5 - np.clip(d, 0, 9) * .8) < .9), 'red_nether_bricks') if y >= 13 else None; V.lay(y, w & (y > 13) & (y < 13 + np.clip(d, 0, 9) * .8), 'air') if y > 13 else None
        V.lay(y, m & (ax <= 2) & (Z > 28) & (y < 6), 'air')
    for y in range(1, 40):                                              # the chapel, north
        a = (ax <= 11) & (np.abs(Z + 24) <= 8); s = a & ((ax > 9.6) | (np.abs(Z + 24) > 6.6)); V.lay(y, a & (y < 26), 'air'); V.lay(y, s & (y < 26), 'quartz_bricks'); V.lay(y, s & (y < 26) & (wave(ax, 5) > 1) & (y > 4) & (y < 22), 'red_stained_glass' if y % 5 else GOLD); V.lay(y, s & (ax > 9.6) & (np.abs(Z + 24) > 6.6), GOLD); q = 13 * (1 - (y - 26) / 13.) if y >= 26 else 0; V.lay(y, (np.maximum(ax, np.abs(Z + 24) * 1.3) <= q) & (np.maximum(ax, np.abs(Z + 24) * 1.3) > q - 1.8), RB if y % 5 else GOLD) if y >= 26 else None; V.lay(y, a & (ax < 2) & (Z > -18) & (y < 6), 'air')
    for x in range(-35, 36, 5):
        for z, f in ((22, 'south'), (-22, 'north')):
            if abs(x) > 11 or z > 0 and abs(x) > 3: V.set(x, 1, z, 'red_bed[facing=%s,occupied=false,part=foot]' % f); V.set(x, 1, z + (1 if z > 0 else -1), 'red_bed[facing=%s,occupied=false,part=head]' % f); V.set(x + 1, 1, z, 'barrel[facing=up,open=false]'); V.set(x + 1, 2, z, lamp())
    v = (ax <= 36) & (az <= 26)                                         # the stores beneath, two floors
    for y0 in (-14, -7): V.rise(v, y0 + 1, y0 + 5, 'air'); V.lay(y0, v, 'polished_deepslate'); V.rise(v & (wave(X, 9) < 1) & (wave(Z, 9) < 1), y0 + 1, y0 + 5, PB); V.lay(y0 + 5, v & (wave(X + 4, 9) < .6) & (wave(Z + 4, 9) < .6), SHR); g2 = v & (wave(X, 9) > 2) & (wave(Z, 9) > 2.6) & (az > 4); V.lay(y0 + 1, g2, 'barrel[facing=up,open=false]' if y0 == -7 else 'nether_wart_block'); V.lay(y0 + 2, g2 & (V.xi % 3 > 0), 'barrel[facing=south,open=false]' if y0 == -7 else 'raw_gold_block' if False else 'crimson_stem[axis=y]')
    for i in range(14): [V.set(-34 + i, y, 0 + j, 'air') for y in range(-i, 5 - i) for j in (-1, 0, 1)] if i else None; [V.set(-34 + i, -i, j, st('polished_blackstone', 'west')) for j in (-1, 0, 1)]
    return V


def envoys():
    """The envoys' gate and house of other worlds: ninety high, pale stone in a dark land, three arches, a lantern of seven colours."""
    V = Vol(-34, -4, -22, 34, 94, 22); X, Z = V.x, V.z; ax, az = np.abs(X), np.abs(Z); V.rise((ax <= 32) & (az <= 20), -4, 0, PB); V.lay(0, (ax <= 32) & (az <= 20) & ((V.xi + V.zi) % 2 == 0), 'quartz_bricks')
    for y in range(1, 94):
        if y < 44: a, b = 30, 17
        elif y < 60: a, b = 18, 13
        else: a = b = 0
        if a:
            m = (ax <= a) & (az <= b); s = m & ((ax > a - 1.6) | (az > b - 1.6)); u = np.where(ax > a - 1.6, Z, X); k = wave(u, 10); V.lay(y, m, 'air' if y % 15 else 'smooth_quartz'); V.lay(y, s, 'quartz_bricks'); V.lay(y, (ax <= a + 1) & (az <= b + 1) & ((ax > a - 1) | (az > b - 1)) & (k < 1.1), 'quartz_pillar[axis=y]' if y % 15 else GOLD); V.lay(y, s & (k > 2.4) & (y > 16) & (y % 15 > 3) & (y % 15 < 12), 'cyan_stained_glass' if y % 5 else GOLD); V.lay(y, (ax <= a + 1.4) & (az <= b + 1.4) & ((ax > a - 1.6) | (az > b - 1.6)), GOLD) if y in (15, 43, 59) else None
            if y < 15: hw = 5 - max(0, y - 9); V.lay(y, m & (wave(X, 18) <= hw) & (ax < 26), 'air'); V.lay(y, m & (wave(X, 18) > hw) & (wave(X, 18) <= hw + 1.4) & (ax < 26) & (az > 15.6), GOLD)
        elif y < 94: t = (y - 60) / 34; q = 20 * (1 - t) ** 1.5; o = np.maximum(ax * .9, az * 1.2); V.lay(y, (o <= q) & (o > q - 1.8), 'waxed_oxidized_cut_copper'); V.lay(y, (o <= q + .3) & (np.abs(ax * .9 - az * 1.2) < 1), GOLD)
    for i, c in enumerate(('red', 'orange', 'yellow', 'lime', 'cyan', 'purple', 'magenta')): V.rise((ax <= 3) & (az <= 3), 45 + 2 * i, 46 + 2 * i, c + '_stained_glass'); V.rise((ax <= 1) & (az <= 1), 45, 58, LIGHT)
    d = D(); from terminus_houses import spiral; spiral(d, 1, 45, 'smooth_quartz', 'quartz_pillar[axis=y]', 1); V.paste(d, 24, 0, 0); return V


def field(kind):
    """A walled bed of fungus, or a pen, thirty-one by twenty-three."""
    d = D(kind)
    for x in range(-15, 16):
        for z in range(-11, 12):
            e = abs(x) == 15 or abs(z) == 11; d.set(x, 0, z, PB if e else ('crimson_nylium' if kind % 2 else 'soul_soil') if z % 4 else 'magma_block' if abs(x) < 14 and kind < 2 else 'crimson_nylium'); e and d.set(x, 1, z, wl(PB) if (x + z) % 5 else PB)
            if not e and kind < 2 and z % 4: d.set(x, 1, z, ('nether_wart[age=3]' if kind == 0 else 'crimson_fungus' if (x + z) % 3 == 0 else 'crimson_roots'))
            if not e and kind == 2 and (x * 7 + z * 5) % 23 == 0: d.set(x, 1, z, 'hay_block[axis=y]')
    if kind == 2:                                                       # a shed for the herd
        for x in range(-12, 13):
            for z in range(-9, -2): d.set(x, 6 + (1 if -8 < z < -3 else 0), z, RB); (x % 6 == 0 and z in (-9, -3)) and d.box(x, 1, z, x, 5, z, 'crimson_stem[axis=y]')
            d.box(x, 1, -9, x, 5, -9, 'crimson_planks')
        d.box(-3, 1, 4, 3, 1, 6, PB); d.box(-2, 1, 5, 2, 1, 5, 'water[level=0]')
    d.set(0, 1, 11, 'crimson_fence_gate[facing=south,in_wall=true,open=true,powered=false]'); return d.done()


def silo():
    V = Vol(-9, -3, -9, 9, 40, 9); r, a = V.r, V.t / (2 * math.pi); V.rise(r <= 8.4, -3, 0, PB)
    for y in range(1, 40): R = 8 if y < 28 else 8.6 * math.sqrt(max(0, 1 - ((y - 28) / 11) ** 2)); s = (r <= R) & (r > R - 1.6 - (2 if y > 34 else 0)); V.lay(y, r <= R - 1.6, 'nether_wart_block' if y < 16 else 'air'); V.lay(y, s, RB); V.lay(y, s & (np.abs((a * 8 + .5) % 1 - .5) * r * .785 < .8), PB); V.lay(y, s, 'waxed_cut_copper') if y in (1, 14, 28) else None
    V.rise(r < 1, 38, 40, GOLD); return V


if __name__ == '__main__':
    import os
    import sys
    from metro import City, look, table
    from vol3 import stand
    which = sys.argv[1].split(','); c = City('x', 300, 0, 260, 'blackstone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, PB)]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); L = dict(bazaar=(bazaar, 100), altar=(altar, 36), foundry=(foundry, 130), crucibles=(crucibles, 130), retort=(retort, 110), drill=(drill, 150), port=(port, 60), healing=(healing, 62), envoys=(envoys, 66), silo=(silo, 30)); T = table()
    for n in which:
        f, R = L[n]; c.places, c.tpl, c.pieces = [], {}, {}; v = f(); stand(c, n, v, 0, 20, 0, (0,)); raw = '/tmp/st_%s.raw' % n; c.raw(raw, T); h = v.h; look(raw, [(S + 'st_%s.png' % n, (R * .75, 20 + h * .75 + 12, R * 1.25), (0, 20 + h * .32, 0), 58, (900, 700), 3), (S + 'st_%s_i.png' % n, (min(R * .28, 30), 28, min(R * .24, 26)), (-R * .2, 30, -R * .2), 84, (900, 700), 4)], 'hell'); print(n, len(c.tpl), 'pieces')
