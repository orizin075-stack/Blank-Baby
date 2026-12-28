"""The great buildings of the End city's quarters (A1-2, A1-5): the academy's ring where the great mage fights and the spire of research over it, the court of the eclipse with the general's tower, the pearl market, the phase
works, the harbour of the void, the observatory, the shaft that goes down under the island to the old palace that hangs there. The same middle and front as elsewhere: 0, 0, south."""
import math

import numpy as np

import terminus_houses as TH
from kit3 import D, lamp, sb, st, wl
from vol3 import Vol

E, W, VIO, RIB, OB, CRY, AME, LIGHT, CAL = 'end_stone_bricks', 'smooth_quartz', 'purpur_block', 'purpur_pillar[axis=y]', 'obsidian', 'crying_obsidian', 'amethyst_block', 'pearlescent_froglight[axis=y]', 'calcite'
TAU = 2 * math.pi


def near(a, N, r, off=0.): return np.abs((a / TAU * N + off + .5) % 1 - .5) * r * TAU / N      # how far from the nearest of N rays


def academy():
    """A ring 150 across and 72 high with three galleries, a dome of blue glass on sixteen ribs, and from its crown the spire of research up to 240."""
    V = Vol(-86, -4, -86, 86, 246, 86); r, a = V.r, V.t; V.rise(r <= 84, -4, 0, E); V.lay(0, r <= 75, W); V.lay(0, (r <= 75) & (np.floor(r / 6) % 2 == 0) & (np.floor(a / TAU * 24) % 2 == 0), CAL); V.lay(0, (r <= 75) & (near(a, 8, r) < .8), VIO); [V.lay(0, np.abs(r - q) < .8, AME if q == 40 else VIO) for q in (12, 24, 40, 60)]
    for y in range(1, 74):
        t = max(0, (y - 40) / 34); R = 79 * math.sqrt(max(0, 1 - t ** 2.0)) if y > 40 else 79; R2 = 79 * math.sqrt(max(0, 1 - min(1, max(0, (y - 39) / 34)) ** 2)) if y >= 40 else 79; th = 3 if y <= 40 else max(2.0, R - R2 + 1.6); s = (r <= R) & (r > R - th); V.lay(y, r <= R - th, 'air'); k = near(a, 16, r); m = near(a, 16, r, .5)
        if y <= 40: V.lay(y, s, CAL); V.lay(y, (r <= R + 3) & (r > R - 3) & (k < 2), W if y % 14 else VIO); V.lay(y, s & (m < 7 - np.maximum(0, (y % 14) - 8) ** 2 * .35) & (y % 14 > 2), 'light_blue_stained_glass' if y % 14 not in (6,) else 'purple_stained_glass'); V.lay(y, (r <= R + 1.4) & (r > R - 3), VIO) if y % 14 == 0 or y == 40 else None; V.lay(y, s & (m < 1), LIGHT if y % 7 == 0 else 'light_blue_stained_glass') if y % 14 > 2 else None
        else: V.lay(y, s, 'light_blue_stained_glass'); V.lay(y, (r <= R + 1) & (r > R - th - 1) & (k < 1.4), W); V.lay(y, (r <= R + 1) & (r > R - 1) & (k < .6), AME); V.lay(y, s & (near(a, 64, r) < .5) & (r > 20), 'white_stained_glass'); V.lay(y, s, VIO) if (y - 40) % 11 == 0 else None
        for y0, q in ((14, 64), (28, 67)):
            if y == y0: V.lay(y, (r > q) & (r <= 76), W); V.lay(y, (r > q) & (r <= q + 1.2), VIO); V.lay(y - 1, (r > q) & (r <= q + 2.4), OB); V.lay(y - 1, (r > q + 3) & (r < 75) & (near(a, 32, r) < .6) & (np.abs(r - 70) < .6), LIGHT)
            if y == y0 + 1: V.lay(y, (r > q) & (r <= q + 1), 'end_stone_brick_wall')
            if y < y0 and y0 == 14 or 14 < y < 28 and y0 == 28: V.lay(y, (np.abs(r - q - 1) < 1) & (k < 1), RIB)
        V.lay(y, (r > 72) & (r < 84) & (near(a, 4, r) < 5 - max(0, y - 6)), 'air') if y < 11 else None
    for i in range(4):                                                  # the gates of coordinates, and two wells of weight
        b = i * TAU / 4 + TAU / 8; X, Z = 46 * math.cos(b), 46 * math.sin(b); q = np.hypot(V.x - X, V.z - Z); V.lay(1, q < 5, OB); V.lay(1, q < 4, VIO); [V.lay(y, (np.abs(np.hypot((V.x - X) * math.sin(b) - (V.z - Z) * math.cos(b), y - 8.) - 6) < .9) & (np.abs((V.x - X) * math.cos(b) + (V.z - Z) * math.sin(b)) < .8), CRY if y % 3 else LIGHT) for y in range(1, 16)]
    for y in range(66, 246):                                            # the spire: seven rings on a stem that narrows
        v = y - 66; R = 15 - v * .05 if v < 10 else 9.5 - v * .03; s = (r <= R) & (r > R - 2.2); V.lay(y, r <= R - 2.2, 'air' if v % 12 else CAL); V.lay(y, s, CAL); V.lay(y, (r <= R + .7) & (r > R - 1.4) & (near(a, 8, r) < 1), AME if v % 12 else W); V.lay(y, s & (near(a, 8, r, .5) < 1) & (v % 12 > 3) & (v % 12 < 10), 'light_blue_stained_glass' if v % 12 != 6 else LIGHT)
        j = v % 24
        if v > 20 and v < 160 and j < 7: q = R + (12 - v * .045) * math.sin((j + .5) / 7 * math.pi) ** .5; g = (r <= q) & (r > R); V.lay(y, g, W if j in (0, 6) else 'air'); V.lay(y, g & (r > q - 1.3), VIO if j in (0, 6) else 'light_blue_stained_glass'); V.lay(y, g & (r > q - 1.3) & (near(a, 16, r) < .7), AME)
        if v > 160: q = 5 * (1 - (v - 160) / 20) ** 1.3; V.lay(y, r <= 9, 'none' if False else 'air'); V.lay(y, r <= q + .5, W if y % 4 else AME)
    d = D(); TH.spiral(d, 67, 224, W, AME, 1); V.paste(d, 0, 0, 0); return V


def court():
    """The Court of the Eclipse: 170 by 150 for the duel, black and white halves of one disc for a floor, eight pillars to hide behind, seats under a colonnade; behind it in the north the general's tower, 140 high."""
    V = Vol(-104, -4, -126, 104, 146, 92); X, Z = V.x, V.z; q = np.hypot(X / 85, Z / 75); r = V.r; a = np.arctan2(Z / 75, X / 85); o = np.hypot(X / 102, Z / 90); m = o <= 1; V.rise(m, -4, 0, E); V.lay(0, q <= 1, W); V.lay(0, (q <= 1) & (np.hypot(X - 14, Z) > 48) & (r <= 62), OB); V.lay(0, (np.abs(r - 62) < .9), VIO); V.lay(0, (q <= 1) & (r > 63) & (near(a, 32, r) < .8), VIO); V.lay(0, (q <= 1) & (q > .97), OB)
    H = np.where(q > 1, np.floor(4 + (o - .83) / .17 * 22), 0); k = near(a, 24, r)
    for y in range(1, 52):
        s = m & (q > 1); V.lay(y, s & (y <= H), E); V.lay(y, s & (y == H), VIO if False else W); V.lay(y, s & (y == H) & (k < 1.6), OB); V.lay(y, m & (q <= 1), 'air'); w = m & (o > .972); V.lay(y, w & (y < 34), E); V.lay(y, w & (y < 34) & (k > 3) & (y % 16 > 3) & (y % 16 < 14 - np.maximum(0, k - 6) * .0), 'purple_stained_glass' if y % 5 else VIO); V.lay(y, (o <= 1.012) & (o > .965) & (k < 1.8) & (y < 40), RIB if y % 16 else OB); V.lay(y, (o <= 1.01) & (o > .95), OB if y == 34 else VIO) if y in (34, 35) else None
        c = m & (np.abs(o - .905) < .012) & (k < 1.3) & (y > H) & (y < 38); V.lay(y, c, W); V.lay(y, m & (o > .88) & (y == 38), VIO); V.lay(y, m & (o > .885) & (y == 39), OB); V.lay(y, m & (o > .88) & (o < .895) & (y == 40) & (np.floor(a / TAU * 180) % 2 == 0), W)
        if 40 <= y < 50: V.lay(y, m & (o > .96) & (near(a, 24, r) < 4 * (1 - (y - 40) / 10)), RIB if y < 48 else LIGHT)
        V.lay(y, (q > .98) & (o <= 1.02) & (near(a, 4, r) < 5 - max(0, y - 8)), 'air') if y < 13 else None
    for i in range(8):
        b = i * TAU / 8 + TAU / 16; Xc, Zc = 56 * math.cos(b), 48 * math.sin(b); p = np.maximum(np.maximum(np.abs(X - Xc), np.abs(Z - Zc)), (np.abs(X - Xc) + np.abs(Z - Zc)) / 1.41); V.rise(p <= 3.4, 1, 24, OB if i % 2 else W); V.rise(p <= 4.4, 1, 2, VIO); V.rise(p <= 4.4, 23, 24, VIO); V.rise((p <= 3.4) & (p > 2.4) & ((np.abs(X - Xc) < .8) | (np.abs(Z - Zc) < .8)), 5, 20, CRY if i % 2 else AME); V.rise(p <= 2, 25, 27, LIGHT if i % 2 == 0 else CRY)
    r2 = np.hypot(X, Z + 106); a2 = np.arctan2(Z + 106, X)               # the general's tower: two blades of black and white about one stem
    for y in range(1, 146):
        R = 17 - y * .05; s = (r2 <= R) & (r2 > R - 2.4); half = X >= 0; V.lay(y, r2 <= R - 2.4, 'air' if y % 13 else 'polished_blackstone'); V.lay(y, s & half, OB); V.lay(y, s & ~half, W); V.lay(y, s & (near(a2, 8, r2, .5) < 1.4) & (y % 13 > 3) & (y % 13 < 10), 'purple_stained_glass' if y % 13 != 6 else LIGHT); V.lay(y, (r2 <= R + .8) & (r2 > R - 1.4) & (near(a2, 8, r2) < 1), RIB); V.lay(y, (r2 <= R + 1.2) & (r2 > R - 2), VIO) if y % 13 == 0 else None
        if y > 118: V.lay(y, r2 <= R + 1, 'air'); g = (y - 118) / 28; [V.lay(y, (np.hypot(X - sx * (10 - g * 7), Z + 106) <= 6 * (1 - g) + .6), OB if sx > 0 else W) for sx in (-1, 1)]; V.lay(y, r2 <= 2.4 * (1 - g) + .5, LIGHT)
    d = D(); TH.spiral(d, 1, 116, 'polished_blackstone', RIB, 1); V.paste(d, 0, 0, -106); V.rise((np.abs(X) <= 1) & (Z > -93) & (Z < -84), 1, 3, 'air'); return V


def pearl():
    """The pearl market: a round of forty stalls under eight petals that lean out like an open flower, a pool in the midst."""
    V = Vol(-52, -4, -52, 52, 46, 52); r, a = V.r, V.t; V.rise(r <= 50, -4, 0, E); V.lay(0, r <= 48, W); V.lay(0, (r <= 48) & (np.floor(r / 4 + a / TAU * 16) % 2 == 0), VIO); V.lay(0, r <= 9, 'water[level=0]'); V.lay(-1, r <= 9, LIGHT); V.lay(-2, r <= 9, 'purple_stained_glass'); V.lay(0, (r <= 10.4) & (r > 9), W); V.lay(1, (r <= 10.4) & (r > 9), sb(W)); V.rise(r <= 1.5, -1, 8, W); [V.lay(9 + i, r <= 4 - i * .9, 'pearlescent_froglight[axis=y]' if i in (1, 2) else W) for i in range(4)]
    for y in range(1, 44):
        g = np.abs((a / TAU * 8 + .5) % 1 - .5); t = y / 42; q = 14 + 32 * t ** .5 if y > 12 else 0
        if y <= 16: c = (np.abs(r - 28) < 1.2) & (near(a, 16, r) < 1.2) | (np.abs(r - 46) < 1.2) & (near(a, 24, r) < 1.2); V.lay(y, c, RIB if y % 8 else W)
        if y > 14: s = (y - 14) / 28; Rm = 26 + 24 * s; wide = .5 * (1 - s ** 2.2) ** .6; p = (g <= wide) & (np.abs(r - Rm) < 1.3 + .6); V.lay(y, p, 'magenta_stained_glass'); V.lay(y, p & (g > wide - .035), VIO); V.lay(y, p & (g < .02), W); V.lay(y, p & (np.abs(g - wide / 2) < .012), 'pink_stained_glass')
        if y in (15, 16): V.lay(y, (r <= 48) & (r > 27), W if y == 15 else VIO); V.lay(15, (np.abs(r - 37) < .8) & (near(a, 32, r) < 1.2), LIGHT)
        if y == 17: V.lay(y, (np.abs(r - 47.4) < .7), 'end_stone_brick_wall')
    for i in range(40):
        b = i * TAU / 40; X, Z = round(38 * math.cos(b)), round(38 * math.sin(b)); [V.set(X + dx, 1, Z + dz, [AME, 'barrel[facing=up,open=false]', 'quartz_block', sb(VIO, 'top')][(i + dx * 2 + dz) % 4]) for dx in (0, 1) for dz in (0, 1)]; V.set(X, 2, Z, ['amethyst_cluster[facing=up,waterlogged=false]', lamp(False, True), 'potted_allium', 'purple_candle[candles=3,lit=true,waterlogged=false]'][i % 4]) if V.get(X, 1, Z) in (AME, 'quartz_block', 'barrel[facing=up,open=false]') else None
    return V


def phase():
    """The phase works: a hall like the hull of an upturned ship, and at its end a coil a hundred and ten high that bends the metal."""
    V = Vol(-66, -4, -30, 66, 118, 30); X, Z = V.x, V.z; OC, OX = 'waxed_oxidized_cut_copper', 'waxed_oxidized_copper'; V.rise((np.abs(X) <= 64) & (np.abs(Z) <= 28), -4, 0, 'polished_deepslate'); h = X < 34; L = np.clip(np.abs(X + 14) / 48, 0, 1); wv = 24 * np.sqrt(np.clip(1 - L ** 3, 0, 1)); rib = np.abs((X + 6) % 12 - 6) < 1
    for y in range(1, 36):
        q = wv * math.sqrt(max(0, 1 - (y / 34) ** 2.2)); q2 = wv * math.sqrt(max(0, 1 - min(1, (y + 1) / 34) ** 2.2)); m = np.abs(Z) <= q; s = m & (np.abs(Z) > np.minimum(q2, q) - 1.8) & (q > 0); V.lay(y, m, 'air'); e = m & (L > .93); V.lay(y, s | e, E); V.lay(y, (s | e) & (y % 9 > 2) & (y % 9 < 7) & ~rib, 'cyan_stained_glass'); V.lay(y, (np.abs(Z) <= q + 1) & (np.abs(Z) > q2 - 2) & rib & (q > 0), OC); V.lay(y, s & (np.abs(Z) < 1.2), LIGHT) if y > 30 else None
        V.lay(y, (Z > 10) & (np.abs(X + 14) < 4) & (y < 8), 'air')
    c = np.hypot(X - 46, Z); a = np.arctan2(Z, X - 46)
    for y in range(1, 116):
        R = 15 if y < 8 else 11 - (y - 8) * .05 if y < 96 else 9; V.lay(y, c <= R, 'air' if y % 16 else OX); s = (c <= R) & (c > R - 2); V.lay(y, s, 'polished_deepslate' if y < 96 else OC); V.lay(y, s & (near(a, 8, c, .5) < 1.2) & (y % 16 > 3) & (y % 16 < 13), 'cyan_stained_glass'); V.lay(y, (c <= R + .8) & (c > R - 1.4) & (near(a, 8, c) < 1), OC); j = (y - 12) % 16
        if 12 < y < 96 and j < 5: q = R + 7 - abs(j - 2) * .8; V.lay(y, (c <= q) & (c > R + (2 if j in (1, 2, 3) else 0)), OX if j in (0, 4) else AME if (y // 16) % 2 else 'cyan_stained_glass'); V.lay(y, (c <= R + 2.6) & (c > R) & (near(a, 8, c) < 1), OC)
        if y > 96: q = 9 * math.sqrt(max(0, 1 - ((y - 96) / 19) ** 2)); V.lay(y, c <= 16, 'air'); V.lay(y, c <= q, AME if y % 3 else LIGHT); V.lay(y, (c <= q + 1) & (near(a, 8, c) < 1), OC)
    for x in range(-50, 24, 9): [V.set(x + i, 1, z, b) for z in (-12, 10) for i, b in enumerate(('blast_furnace[facing=south,lit=true]', 'anvil[facing=east]', 'smithing_table', 'iron_block'))]; V.set(x, 1, 0, OB); V.set(x, 2, 0, 'amethyst_cluster[facing=up,waterlogged=false]'); V.set(x + 1, 1, 0, 'lodestone')
    V.rise((np.abs(Z) < 3) & (X > 28) & (X < 38), 1, 5, 'air'); return V


def observatory():
    """The tower that looks out over the north: thirty-six across at its foot, a hundred and twenty high, a slit dome of glass and a great lens."""
    V = Vol(-24, -4, -24, 24, 134, 24); r, a = V.r, V.t; V.rise(r <= 22, -4, 0, E)
    for y in range(1, 134):
        R = 18 - 7 * math.sin(min(1, y / 70) * math.pi / 2) if y < 84 else 11 + 9 * ((y - 84) / 16) ** 1.6 if y < 100 else 20 if y < 104 else 17 * math.sqrt(max(0, 1 - ((y - 106) / 25) ** 2)) if y >= 106 else 17; V.lay(y, r <= R - 2, 'air' if y % 14 or y > 98 else VIO); s = (r <= R) & (r > R - 2 - (1.6 if y > 120 else 0)); V.lay(y, s, E if y < 100 else 'purple_stained_glass' if y >= 106 else W); V.lay(y, (r <= R + .7) & (r > R - 1.6) & (near(a, 12 if y < 100 else 16, r) < .9), RIB if y < 100 else W); V.lay(y, s & (near(a, 12, r, .5) < 1) & (y % 14 > 4) & (y % 14 < 11) & (y < 88), 'magenta_stained_glass'); V.lay(y, (r <= R + 1) & (r > R - 2), VIO) if y % 14 == 0 and y < 90 else None
        if y in (100, 101): V.lay(y, (r <= 20) & (r > 1.9), W)
        if y in (102, 103): V.lay(y, r <= 18.6, 'air'); V.lay(y, (r <= 20) & (r > 18.6) & (np.floor(a * 18) % 2 == 0 if y == 103 else r > 0), W)
        if y >= 106: V.lay(y, s & (V.z < 0) & (np.abs(V.x) < 2.4), 'air')
    for k in range(-13, 15): t = 109 + k * .55; q = np.hypot(V.x, 0); [V.lay(int(round(t)) + v, (np.hypot(V.x, v) < 2.7) & (np.abs(V.z + k) < .6), W if abs(k) < 12 else VIO if k < 12 else 'light_blue_stained_glass') for v in range(-2, 3)]
    V.rise(r < 1.6, 102, 106, OB); d = D(); TH.spiral(d, 1, 100, E, RIB, 1); V.paste(d, 0, 0, 0); V.rise((np.abs(V.x) <= 1) & (V.z > 12), 1, 3, 'air'); return V


def shaft():
    """The way down: a round well forty-five across, a ramp about its wall, and under the island the old palace that hangs in the void, its towers pointing down to Y -96. Ground at 96."""
    V = Vol(-46, -200, -46, 46, 22, 46); r, a = V.r, V.t
    for y in range(-120, 1):                                            # through the rock; the wall of the well below it stands free
        V.lay(y, (r <= 26) & (r > 21.6), E); V.lay(y, r <= 21.6, 'air'); V.lay(y, (r <= 26) & (r > 21) & (near(a, 12, r) < 1), RIB); V.lay(y, (r <= 22.4) & (r > 21) & (near(a, 12, r, .5) < 1) & (y % 12 in (4, 5)), LIGHT)
    for i in range(2200): t = i / 2200; b = t * TAU * 7; y = round(-t * 119); [V.set(round(q * math.cos(b)), y, round(q * math.sin(b)), W if q < 20.5 else VIO) for q in np.arange(15.6, 21.8, .7)]; V.set(round(15 * math.cos(b)), y + 1, round(15 * math.sin(b)), 'end_stone_brick_wall'); V.set(round(15 * math.cos(b)), y, round(15 * math.sin(b)), VIO)
    for y in range(1, 20): V.lay(y, (np.abs(r - 24) < 1.6) & (near(a, 8, r) < 1.6), RIB if y < 16 else W); V.lay(y, (np.abs(r - 24 + (y - 14) * 1.2) < 1.4), W if y % 3 else VIO) if y > 13 else None
    V.lay(1, (r <= 25) & (r > 23.4) & (near(a, 8, r) > 2), 'end_stone_brick_wall'); V.lay(0, (r <= 28) & (r > 21.6), VIO)
    for y in range(-196, -118):                                         # the hanging palace
        d = -118 - y; R = 42 * math.sqrt(max(0, 1 - (d / 80) ** 1.5)); R2 = 42 * math.sqrt(max(0, 1 - min(1, (d + 1) / 80) ** 1.5)); s = (r <= R) & (r > R - 2.5 - (R - R2)); V.lay(y, r <= R - 2.5, 'air' if d % 16 else W); V.lay(y, s, OB if d % 16 > 1 else VIO); V.lay(y, (r <= R + 1) & (r > R - 2) & (near(a, 16, r) < 1), E); V.lay(y, s & (near(a, 16, r, .5) < 1.4) & (d % 16 > 4) & (d % 16 < 13), 'purple_stained_glass' if d % 5 else LIGHT); V.lay(y, (r <= R - 2.5) & (d % 16 == 0) & (near(a, 8, r) < .8), VIO); V.lay(y, (r < 5) & (d % 16 == 0) & (d > 0), 'air')
        V.lay(y, (r < 22) & (r > 20) & (near(a, 12, r) < 1), RIB) if d < 30 else None
    V.lay(-118, (r <= 42) & (r > 21), W); V.lay(-119, (r <= 21), W); V.lay(-119, (r <= 21) & (near(a, 8, r) < 1), AME); V.lay(-119, r < 5, 'air'); dd = D(); TH.spiral(dd, 1, 60, E, RIB, 1); V.paste(dd, 0, -184, 0); return V


def dock():
    """A pier of the void harbour: it hangs from the quay on two arms, a crane at its end."""
    d = D(4)
    for z in range(-6, 58):
        for x in range(-5, 6): d.set(x, 0, z, VIO if abs(x) == 5 else W if z % 8 == 0 else E); abs(x) < 4 - (z % 16) // 5 and d.set(x, -1, z, OB)
        for s in (-1, 1): d.set(s * 5, 1, z, 'end_stone_brick_wall') if z % 16 > 3 else None
        if z % 16 == 8: [d.set(s * 5, y, z, RIB) for s in (-1, 1) for y in (1, 2, 3)]; [d.set(s * 5, 4, z, LIGHT) for s in (-1, 1)]; [d.set(x, -2 - (4 - abs(x)), z, CRY) for x in range(-3, 4)]
    d.box(-2, 1, 48, 2, 14, 52, E); d.box(-1, 2, 49, 1, 13, 51, 'air'); d.box(-1, 1, 52, 1, 3, 52, 'air'); [d.set(0, 15, 50 + k, 'purpur_pillar[axis=z]') for k in range(-6, 15)]; d.box(-2, 15, 48, 2, 15, 52, VIO); d.box(0, 6, 62, 0, 14, 62, 'chain[axis=y,waterlogged=false]'); d.box(-1, 3, 61, 1, 5, 63, 'barrel[facing=up,open=false]'); d.set(0, 16, 50, LIGHT); return d.done()


def skyboat():
    """What lies there: a long slender hull with two fins, held up by a row of crystals."""
    d = D(5)
    for z in range(-19, 20):
        w = 5 * (1 - (abs(z) / 20) ** 2.4); h = 3 if abs(z) < 12 else 2
        for x in range(-6, 7):
            for y in range(-h - 2, 1):
                q = abs(x) / (w * (1 - (max(0, -y) / (h + 2.6)) ** 2) ** .5 + .01)
                if q <= 1: d.set(x, y, z, W if y == 0 and q > .8 else VIO if y == 0 else E if y > -3 else OB)
        if abs(z) < 16 and z % 5 == 0: d.set(0, -h - 3, z, AME); d.set(0, -h - 4, z, 'amethyst_cluster[facing=down,waterlogged=false]')
        if abs(z) < 18: [d.set(s * round(w), 1, z, 'end_stone_brick_wall') for s in (-1, 1) if w > 1.5]
    d.box(-2, 1, -9, 2, 4, -2, W); d.box(-1, 1, -8, 1, 3, -3, 'air'); d.box(-2, 2, -7, 2, 3, -4, 'purple_stained_glass'); d.box(-1, 2, -7, 1, 3, -4, 'air'); d.box(-3, 5, -10, 3, 5, -1, VIO); d.box(0, 1, -2, 0, 2, -2, 'air'); d.set(0, 4, -5, LIGHT)
    for s in (-1, 1):
        for k in range(9): d.box(s * (5 + k), 0 + k // 2, 4 + k, s * (5 + k), k // 2, 12 + k // 2, 'magenta_stained_glass' if k % 4 else VIO)
    d.box(0, 1, 9, 0, 11, 9, RIB); d.set(0, 12, 9, LIGHT); return d.done()


if __name__ == '__main__':
    import os
    import sys
    from metro import City, look, table
    from vol3 import stand
    L = dict(academy=(academy, 120), court=(court, 150), pearl=(pearl, 66), phase=(phase, 96), observatory=(observatory, 70), shaft=(shaft, 60)); c = City('x', 300, -100, 420, 'end_stone'); c.H[:] = 96; c.C[:] = c.col([(0, 0, E)]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); T = table()
    for n in sys.argv[1].split(','):
        f, R = L[n]; c.places, c.tpl, c.pieces = [], {}, {}; v = f(); stand(c, n, v, 0, 96, 0, (0,)); raw = '/tmp/st_%s.raw' % n; c.raw(raw, T); h = min(v.h, 260); look(raw, [(S + 'st_%s.png' % n, (R * .75, 96 + h * .75 + 12, R * 1.25), (0, 96 + h * .32, 0), 58, (900, 700), 3), (S + 'st_%s_i.png' % n, (min(R * .28, 30), 104, min(R * .24, 26)), (-R * .2, 106, -R * .2), 84, (900, 700), 4)], 'end'); print(n, len(c.tpl), 'pieces')
