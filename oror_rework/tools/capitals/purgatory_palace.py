"""The Golden Palace in the midst of the Great Purgatory Kingdom: three hundred blocks across, three hundred and thirty high (A2-2, A2-5).

A court two hundred and fifty blocks across lies under one eight-sided dome; the king's seven arrays need all of it. The dome's thrust goes the way it does at Hagia Sophia and the Florentine cathedral: down eight ribs into eight
towers; from the towers ribs spring free through the air to the lantern over the dome's eye, which carries the spire. From the south a hall a hundred and fifty long, in the manner of a basilica, leads up to the court. Gold lies on
what carries (ribs, strings, crowns); what fills is dark stone and red brick, so that one reads the frame from a mile off."""
import math

import numpy as np

from kit3 import D, lamp, sb, st
from vol3 import Vol, stand

BODY, RED, DARK, GOLD, GILT, TRIM, LIGHT, GLASS = 'polished_blackstone_bricks', 'red_nether_bricks', 'polished_blackstone', 'gold_block', 'gilded_blackstone', 'chiseled_polished_blackstone', 'ochre_froglight[axis=y]', 'orange_stained_glass'
F = 14                                       # the court's floor, over the ground


def front(V, y, ring, u, y0, h, bay, order):
    """One storey of a wall's face at height y: a row of arches between piers, so high from y0 on. order: 0 the great lights, 1 blind arches, 2 a gallery."""
    v = y - y0; a = np.abs((np.abs(u) + bay / 2) % bay - bay / 2); half = bay / 2 - 2.2; pier = a > bay / 2 - 1.4; head = h - 5 - np.clip(a / max(half, 1), 0, 1) ** 2.2 * h * .28; inside = (a < half) & (v < head) & (v > 2)
    V.lay(y, ring, BODY if order != 1 else RED); V.lay(y, ring & pier, DARK if order != 0 else GILT); V.lay(y, ring & (a < half + 1) & (v < head + 1.6) & (v > 1), GOLD if order == 0 else DARK); V.lay(y, ring & inside, RED if order == 0 else 'nether_bricks')
    if order == 0: V.lay(y, ring & inside & (a < half - 1), GLASS if v % 7 else DARK); V.lay(y, ring & inside & (a < .6), DARK)
    if order == 2: V.lay(y, ring & inside, LIGHT if v % 5 == 0 else GLASS)
    if v == 0: V.lay(y, ring, GOLD)
    if v == h - 1: V.lay(y, ring, TRIM)


def palace():
    V = Vol(0, -3, 0, 158, 334, 158); o, r, u, x, z = V.o, V.r, V.u, V.x, V.z; ang = V.t; V.lay(-3, o <= 156, DARK); V.rise(o <= 156, -2, 0, DARK)
    # the podium, in three steps, each edged with gold; stairs on the axes
    for y in range(1, F + 1):
        q = 154 if y <= 5 else 149 if y <= 10 else 144; V.lay(y, o <= q, BODY); e = (o <= q) & (o > q - 1); k = (np.abs(u) + 4) % 8
        V.lay(y, e & (k < 1.5), DARK)
        if y % 5 in (2, 3): V.lay(y, e & (k > 3) & (k < 5), LIGHT if y % 5 == 2 else GLASS)
        if y % 5 == 0 or y == F: V.lay(y, e, GOLD)
        for a, b in ((x, z), (z, x)):                                   # the flight: a step in for a step up
            s = (np.abs(b) <= 20) & (a > 140) & (a <= 157); V.lay(y, s & (a > 157 - y), 'air'); V.lay(y, s & (a <= 157 - y) & (a > 156 - y), RED if y % 2 else DARK); V.lay(y, (np.abs(b) > 20) & (np.abs(b) <= 22) & (a > 140) & (a <= 158 - y * .0) & (a <= 157), DARK if y < F else GOLD)
    V.lay(F, o <= 144, BODY)
    # the court's floor: rays of gold about a ring, and between them dark stone and red
    for m, s in ((o <= 134, DARK), ((r <= 122) & (np.abs((ang / (math.pi / 16)) % 1 - .5) < .5), 'polished_blackstone_bricks'), ((r <= 122) & (np.floor(ang / (math.pi / 16)) % 2 == 0), RED), ((r <= 122) & (np.abs((ang / (math.pi / 16) + .5) % 1 - .5) * r * math.pi / 16 < .8), GOLD), ((r <= 80) & (r > 76), GOLD), ((r <= 76) & (r > 44), 'nether_bricks'),
                 ((r <= 76) & (r > 44) & (np.abs((ang / (math.pi / 8)) % 1 - .5) * r < 12 - np.abs(r - 60) * .6), GILT), ((r <= 44) & (r > 41), GOLD), (r <= 41, DARK), ((r <= 41) & ((np.floor(r / 5) + np.floor(ang / (math.pi / 8))) % 2 == 0), RED), (r <= 6, GOLD), ((r <= 122) & (r > 119), GOLD)): V.lay(F, m, s)
    # the drum: its walls seven thick, three orders outside; within, piers, two galleries for those who watch
    top = 98; wall = (o <= 137) & (o > 129)
    V.rise(o <= 129, F + 1, top, 'air'); V.rise(wall, F + 1, top, BODY); ring = (o <= 137) & (o > 136); back = (o <= 136) & (o > 135)
    for y in range(F + 1, top + 1):
        for y0, h, bay, order in ((F + 1, 34, 18, 1), (F + 35, 32, 18, 0), (F + 67, 18, 9, 2)):
            if y0 <= y < y0 + h: front(V, y, ring, u, y0, h, bay, order)
    k = np.abs((np.abs(u) + 9) % 18 - 9); rib = (k > 7.6) & (o > 137) & (o <= 139)
    V.rise(rib, F + 1, top - 2, DARK); V.rise(rib & (o <= 138), F + 1, top - 2, GILT)
    for y in (F + 34, F + 66, top - 2): V.lay(y, (o > 137) & (o <= 139.6), GOLD); V.lay(y + 1, (o > 137) & (o <= 139), DARK)
    for y0, q in ((F + 24, 118), (F + 46, 121)):                        # the galleries within
        V.lay(y0, (o > q) & (o <= 129), RED); V.lay(y0, (o > q) & (o <= q + 1.2), GOLD); V.lay(y0 + 1, (o > q) & (o <= q + 1), 'polished_blackstone_brick_wall'); V.lay(y0 - 1, (o > q) & (o <= q + 3), DARK); V.lay(y0 - 1, (o > q + 3) & (o <= 129) & (V.xi % 7 == 0) & (V.zi % 7 == 0), LIGHT)
    k2 = np.abs((np.abs(u) + 11) % 22 - 11) > 8.6; col = (o > 116.5) & (o <= 121) & k2
    V.rise(col, F + 1, top, DARK); V.rise(col & (o <= 117.5), F + 1, top, GILT)
    for y in range(F + 1, top):                                         # the inside of the wall between the galleries: panels, and windows that show
        a = np.abs((np.abs(u) + 9) % 18 - 9); inn = (o > 129) & (o <= 130.2); v = (y - F) % 23; V.lay(y, inn & (a < 6) & (v > 3) & (v < 18), RED); V.lay(y, inn & (a < 2) & (v > 4) & (v < 16), LIGHT if v % 4 == 0 else GLASS); V.lay(y, inn & (v == 0), GOLD)
    # the great doors on the four axes
    for a, b in ((x, z), (z, x)):
        for y in range(F + 1, F + 62):
            w = 26 - max(0, y - F - 44) * 1.1; V.lay(y, (np.abs(b) <= w) & (a > 128) & (a <= 145), BODY); f = (np.abs(b) <= w) & (a > 144) & (a <= 145); V.lay(y, f & (np.abs(b) > w - 2), GOLD); V.lay(y, f & (np.abs(np.abs(b) - 17) < 1), GILT)
            hw = 13 * (1 - max(0, (y - F - 14) / 30) ** 2.1) if y < F + 44 else 0
            for q in range(4): V.lay(y, (np.abs(b) <= hw + 3 - q) & (a > 144 - q * 3) & (a <= 145 - q * 3) & (y < F + 47 - q), (GOLD, RED, GILT, DARK)[q]); V.lay(y, (np.abs(b) <= hw + 2 - q) & (a > 144 - q * 3) & (a <= 147) & (y < F + 46 - q), 'air')
            V.lay(y, (np.abs(b) <= hw - 1) & (a > 112), 'air')
            if F + 48 <= y <= F + 56: V.lay(y, f & (np.hypot(b, y - F - 52) < 4), LIGHT); V.lay(y, f & (np.abs(np.hypot(b, y - F - 52) - 4.6) < .8), GOLD)
    # the dome: eight ribs of gold, courses of dark brick with a net of gilt bands, eyes of light
    rise = 66; base = top + 1
    for y in range(base, base + rise):
        t = (y - base) / rise; R = 136 * (1 - t ** 2.15) ** .62; Rn = 136 * (1 - min(1, (y + 1 - base) / rise) ** 2.15) ** .62; th = max(3.2, R - Rn + 1.4); s = (o <= R) & (o > R - th); V.lay(y, (o <= R - th), 'air'); V.lay(y, s, 'nether_bricks'); out = s & (o > R - max(1.0, R - Rn))
        edge = np.abs(u) > (R * .41421356 - 2.6); n = (u / 2.6 + (y - base) / 2.2); m2 = (u / 2.6 - (y - base) / 2.2); V.lay(y, out & ((np.floor(n) % 6 == 0) | (np.floor(m2) % 6 == 0)), RED); V.lay(y, out & (np.abs(u) < 1.2), GILT); V.lay(y, out & edge, GOLD)
        if (y - base) % 14 == 7 and t < .8: V.lay(y, s & (np.abs((np.abs(u) + 7) % 14 - 7) < 1.3) & ~edge, LIGHT)
        if (y - base) % 14 in (6, 8) and t < .8: V.lay(y, s & (np.abs((np.abs(u) + 7) % 14 - 7) < .8) & ~edge, LIGHT)
        if (y - base) in (0, 1): V.lay(y, (o <= 140) & (o > 134), DARK if y == base else GOLD)
    V.lay(base + 2, (o <= 140) & (o > 138.6) & (np.abs(u) % 4 < 2), DARK)
    # over its eye the lantern: arches, a gallery, and the spire on eight ribs
    y0 = base + rise - 14
    for y in range(y0, 335):
        v = y - y0
        if v < 52: R, bay = 27 - (2 if v > 30 else 0), 11
        elif v < 86: R, bay = 18, 7.5
        else: R, bay = max(.6, 13 * max(0, 1 - (v - 86) / 84) ** 1.35), 99
        if R < .7 and y < 330: V.lay(y, r <= .8, GOLD); continue
        s = (o <= R) & (o > R - 2); V.lay(y, o <= R - 2, 'air') if v > 12 else None
        if v < 86:
            w = v % 26 if v < 52 else (v - 52) % 34; h = 26 if v < 52 else 34; a = np.abs((np.abs(u) + bay / 2) % bay - bay / 2); V.lay(y, s, BODY); V.lay(y, s & (a < bay / 2 - 1.6) & (w > 3) & (w < h - 5 - (a / 3) ** 2 * 2), LIGHT if w % 6 == 0 else GLASS); V.lay(y, s & (a >= bay / 2 - 1.3), GOLD); V.lay(y, (o <= R + (1.6 if w in (0, h - 1) else 0)) & (o > R - 2), GOLD if w == 0 else DARK) if w in (0, h - 1) else None
            if v in (52, 86): V.lay(y, o <= R + 9, DARK)
        else: V.lay(y, s, RED); V.lay(y, (o <= R + .5) & (o > R - 1.4) & (np.abs(u) > R * .4142 - 1.3), GOLD); V.lay(y, s & (np.abs(u) < .8), LIGHT if v % 9 < 4 else GILT); V.lay(y, (o <= R + 1.5), GOLD) if (v - 86) % 21 == 20 else None
    # eight towers at the corners, and the ribs that leap from them to the lantern
    for a in (math.pi / 8, 3 * math.pi / 8):
        cx, cz = 143 * math.cos(a), 143 * math.sin(a); X, Z = x - cx, z - cz; c, s_ = math.cos(a), math.sin(a); L, M = X * c + Z * s_, -X * s_ + Z * c; q = np.maximum(np.maximum(abs(L), abs(M)), (abs(L) + abs(M)) / 1.4142); th = np.where((abs(L) + abs(M)) / 1.4142 > np.maximum(abs(L), abs(M)), (np.abs(L) - np.abs(M)) / 1.4142, np.where(abs(L) > abs(M), M, L))
        for y in range(1, 262):
            R = 15 if y < 20 else 13 if y < 150 else 11 if y < 196 else 0
            if R:
                w = (y - 20) % 44 if y < 150 else (y - 150) % 46; wall_ = (q <= R) & (q > R - 2.2); V.lay(y, q <= R - 2.2, 'air') if y > F else None; V.lay(y, wall_, BODY if y >= 20 else DARK); e = np.abs(th) > R * .4142 - 1.3
                V.lay(y, wall_ & (np.abs(th) < 2.4) & (w > 6) & (w < 36 - th ** 2 * 1.3), RED); V.lay(y, wall_ & (np.abs(th) < 1.2) & (w > 8) & (w < 33), LIGHT if w % 8 == 0 else GLASS); V.lay(y, (q <= R + .6) & (q > R - 1.4) & e, GOLD if w % 11 == 0 else GILT)
                if y > F and w == 0: V.lay(y, q <= R, DARK)
                if w in (42, 43, 0, 1) and y > 30: g = R + (1.5 if w == 42 else 3); V.lay(y, (q <= g) & (q > R - 2), GOLD if w == 43 else DARK)
                if w == 1 and y > 60: V.lay(y, (q <= R + 3) & (q > R + 2), 'polished_blackstone_brick_wall')
            else:
                t = (y - 196) / 66; g = 12.5 * (1 - t) ** 1.5 + .4; V.lay(y, (q <= g) & (q > g - 1.6), RED); V.lay(y, (q <= g + .3) & (q > g - 1.6) & (np.abs(th) > g * .4142 - 1.0), GOLD); V.lay(y, q <= g + 1.6, GOLD) if (y - 196) in (0, 18, 36) else None
        across = np.abs(-x * math.sin(a) + z * math.cos(a)); along = x * math.cos(a) + z * math.sin(a)
        for i in range(0, 1100):                                       # the rib: from the tower at 172 up over the dome to the lantern at 206
            t = i / 1099; q0 = 134 - t * 109; y = 158 + 34 * math.sin(t * math.pi * .62) + 14 * t; m = (np.abs(along - q0) < .9) & (across < 2.2)
            for v in range(-4, 1): V.lay(int(y) + v, m, GOLD if v == 0 else DARK if v == -4 else GILT)
            if i % 90 < 8 and i > 60: V.rise((np.abs(along - q0) < .9) & (across < 1.2), int(y) - 13, int(y) - 5, DARK)
    # light inside: lamps in the dome's ribs hang on chains
    for q in (60, 92):
        for i in range(0, 5):
            a = i * math.pi / 8 + math.pi / 16
            if a > math.pi / 2: break
            X, Z = round(q * math.cos(a)), round(q * math.sin(a)); yy = next((y for y in range(base + rise, F, -1) if V.get(X, y, Z) not in (None, 'air')), None)
            if yy: [V.set(X, y, Z, 'chain[axis=y,waterlogged=false]') for y in range(F + 52, yy)]; [V.set(X + i_, F + 51 + (0 if i_ or k_ else 0), Z + k_, GOLD if abs(i_) + abs(k_) == 2 else LIGHT) for i_ in range(-2, 3) for k_ in range(-2, 3) if abs(i_) + abs(k_) <= 2]
    return V


def nave():
    """The hall that leads from the seventh gate up to the court: half of it (x from 0), a hundred and forty long; z 0 at its door."""
    V = Vol(-31, -3, -146, 31, 74, 14); x, z = np.abs(V.x), -V.z; H = 40
    V.rise((x <= 30) & (z >= -1), -3, 0, DARK)
    for y in range(1, F + 1): V.lay(y, (x <= 30) & (z >= 2), BODY); V.lay(y, (x <= 30) & (x > 29) & (z >= 2) & (V.zi % 8 == 0), GOLD); V.lay(y, (x <= 18) & (z < y + 1) & (z >= 0), 'air'); V.lay(y, (x <= 18) & (z >= y) & (z < y + 1), RED if y % 2 else DARK); V.lay(y, (x <= 18) & (z >= y + 1) & (z < F + 4), BODY); V.lay(y, (x > 18) & (x <= 30) & (z >= -1) & (z < 2), DARK)
    V.lay(F, (x <= 28) & (z > F), DARK); V.lay(F, (x <= 7) & (z > F), RED); V.lay(F, (np.abs(x - 7) < .6) & (z > F), GOLD); d = np.abs(V.zi % 14 - 7) + x; V.lay(F, (x < 6) & (d < 6) & (d > 4.5) & (z > F), GOLD); V.lay(F, (x > 8) & (x <= 17) & (V.zi % 6 < 3) & (z > F), 'nether_bricks')
    for y in range(F + 1, 75):
        v = y - F; aisle = v <= 24; w = 30 if aisle else 19; V.lay(y, (x <= w) & (z > 2) & (z <= 146), 'air') if y < F + H + 14 else None
        k = np.abs(V.zi % 12 - 6)
        if aisle:                                                       # outer walls, arches on piers between the aisle and the hall
            s = (x <= 30) & (x > 28) & (z > 2); V.lay(y, s, BODY); V.lay(y, s & (k > 4.5), GILT if v % 8 == 0 else DARK); V.lay(y, s & (k < 3) & (v > 4) & (v < 19 - (k / 2) ** 2), GLASS if v % 5 else LIGHT); V.lay(y, s, GOLD) if v in (1, 24) else None
            p = (x <= 19) & (x > 16) & (z > 6); V.lay(y, p & ((k > 4) | (v > 19 - (k / 2.2) ** 2)), DARK if v < 22 else BODY); V.lay(y, p & (k > 4) & (v % 9 == 0), GOLD)
        elif v <= H:                                                    # the clerestory
            s = (x <= 19) & (x > 17) & (z > 2); V.lay(y, s, BODY); V.lay(y, s & (k > 4.5), GILT); V.lay(y, s & (k < 3.4) & (v > 27) & (v < H - 2 - (k / 2) ** 2), GLASS if v % 6 else LIGHT); V.lay(y, s, GOLD) if v in (25, H) else None
            b = 30 - (v - 24) * 0.75; V.lay(y, (np.abs(x - b) < 1.1) & (x > 18) & (k > 4.5) & (z > 2), DARK)      # flying buttresses
        t = v - H
        if 0 < t <= 18: g = 20 * (1 - (t / 18) ** 1.8) ** .7; g2 = 20 * (1 - min(1, (t + 1) / 18) ** 1.8) ** .7; s = (x <= g) & (x > g2 - 1.3) & (z > 2); V.lay(y, s, 'nether_bricks'); V.lay(y, s & (k > 4.5), GOLD); V.lay(y, x <= .5, GOLD) if t == 18 else None; V.lay(y, s & (k < 1) & (t % 6 == 3), LIGHT)
        if v == 25: V.lay(y, (x > 19) & (x <= 31) & (z > 2), 'nether_bricks'); V.lay(y, (x > 30) & (z > 2), GOLD)
    for y in range(1, 75):                                              # its front: a gable between two slim towers, a deep door, a wheel of light
        v = y - F; m = (z >= 1) & (z <= 5); hw = 12 * (1 - max(0, (v - 12) / 18) ** 2) if v < 30 else 0; g = 20 if v < H else 20 * (1 - ((v - H) / 19) ** 1.8 if v - H < 19 else 0)
        if v > 0: V.lay(y, m & (x <= g), BODY); V.lay(y, (z < 2) & (z >= 1) & (x <= g) & (x > g - 1.5), GOLD); [V.lay(y, m & (z < 1.5 + q) & (z >= .5 + q) & (x <= hw + 2 - q), (GOLD, RED, GILT)[q]) for q in range(3)]; V.lay(y, m & (x <= hw - 1), 'air'); e = np.hypot(x, v - 38); f = (z >= 1) & (z < 2); V.lay(y, f & (e < 7), GLASS); V.lay(y, f & (e < 7.8) & (e > 6.4), GOLD); V.lay(y, f & (e < 6.4) & ((np.abs(x) < .6) | (abs(v - 38) < .6) | (np.abs(x - abs(v - 38)) < .7)), GOLD); V.lay(y, f & (e < 1.8), LIGHT)
        q = np.maximum(np.abs(x - 25), np.abs(z - 3)); s = 5.4 if y < 60 else 5.4 * (1 - (y - 60) / 15); V.lay(y, (q <= s) & (q > s - 1.6), BODY if y < 60 else RED); V.lay(y, (q <= s) & (np.abs(x - 25) > s - 1.5) & (np.abs(z - 3) > s - 1.5), GOLD); V.lay(y, (q <= s) & (q > s - 1) & ((np.abs(x - 25) < 1) | (np.abs(z - 3) < 1)) & (y % 12 > 3) & (y < 58), LIGHT if y % 12 == 6 else GLASS); V.lay(y, (q <= s + 1) & (q > s - 1), GOLD) if y in (18, 38, 59) else None
    for k in range(20, 146, 12): [V.set(0, y, -k, 'chain[axis=y,waterlogged=false]') for y in range(F + 34, F + H + 17)]; [V.set(a, F + 33, -k + b, LIGHT if a == b == 0 else GOLD) for a in (-1, 0, 1) for b in (-1, 0, 1)]; [V.set(a * 15, F + 1, -k, 'polished_blackstone_wall') or V.set(a * 15, F + 2, -k, GOLD) or V.set(a * 15, F + 3, -k, LIGHT) for a in (-1, 1)]
    return V


def throne():
    """The dais at the court's north end; its front looks south; z 0 its middle."""
    d = D(3); GO, R_ = GOLD, RED
    for y in range(0, 9):
        a, b = 26 - y * 1.5, 18 - y * 1.0
        for x in range(-26, 27):
            for z in range(-18, 19):
                if abs(x) <= a and -18 <= z <= b: e = abs(x) > a - 1.4 or z > b - 1; d.set(x, y, z, GO if e and y == 8 else st('polished_blackstone_bricks', 'north') if z > b - 1 and abs(x) < a - 1.4 and y < 8 else DARK if e else R_ if abs(x) <= 5 and y == 8 else BODY)
    for s in (-1, 1):                                                   # a wall of gold rays behind the seat
        for x in range(0, 15):
            for y in range(9, 48):
                q = math.hypot(x, y - 16); a = math.atan2(y - 16, x + .01)
                if q < 28 + 4 * math.cos(a * 12) and y > 8: d.set(s * x, y, -13, GO if int(a * 12 / math.pi * 2) % 2 == 0 or q > 26 else R_ if q > 10 else LIGHT if q < 3.4 and y > 14 else GILT); d.set(s * x, y, -14, DARK)
        d.box(s * 19, 9, -12, s * 21, 34, -10, GILT); d.box(s * 18, 35, -13, s * 22, 36, -9, GO); d.box(s * 19, 37, -12, s * 21, 38, -10, LIGHT); d.box(s * 20, 39, -11, s * 20, 42, -11, GO); d.box(s * 9, 9, 2, s * 9, 11, 2, 'polished_blackstone_wall'); d.set(s * 9, 12, 2, GO); d.set(s * 9, 13, 2, LIGHT)
    d.box(-3, 9, -10, 3, 9, -6, GO); d.box(-2, 10, -10, 2, 16, -10, GO); d.box(-1, 11, -10, 1, 15, -10, 'red_wool'); d.set(-2, 10, -9, GILT); d.set(2, 10, -9, GILT); d.box(-1, 10, -9, 1, 10, -8, st('crimson_planks', 'north')); d.box(-1, 10, -9, 1, 10, -9, sb('crimson_planks')); [d.set(a, 17 + (2 - abs(a)), -10, GO) for a in (-2, -1, 0, 1, 2)]
    for z in range(-5, 18): [d.set(x, max(0, min(8, 18 - z)) + (1 if 18 - z >= 8 else 1), z, 'red_carpet' if abs(x) < 3 else 'yellow_carpet') for x in range(-3, 4) if z <= 9]
    for s in (-1, 1): d.chest(s * 12, 9, -10, 'south', 'chests/bastion_treasure'); d.chest(s * 14, 9, -10, 'south', 'chests/bastion_treasure'); d.box(s * 11, 9, -12, s * 16, 9, -11, 'raw_gold_block'); d.box(s * 12, 10, -12, s * 14, 10, -12, GO)
    return d.done()


def build(c, x, y, z):
    stand(c, 'palace', palace(), x, y, z, (0, 1, 2, 3)); stand(c, 'nave', nave(), x, y, z + 286); c.draw('throne', throne()); c.stand('throne', x, y + F, z - 92)


if __name__ == '__main__':
    import os
    import time
    from metro import City, look, table
    t = time.time(); c = City('x', 330, 0, 360, 'blackstone'); c.H[:] = 10; c.C[:] = c.col([(0, 0, 'polished_blackstone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/'); build(c, 0, 10, 0); print(round(time.time() - t, 1), 's', len(c.tpl), 'pieces', len(c.places))
    raw = '/tmp/pp.raw'; c.raw(raw, table()); look(raw, [(S + 'pp_a.png', (210, 150, 325), (0, 140, 0), 66, (1000, 1000), 3), (S + 'pp_b.png', (20, 40, 316), (0, 70, 250), 72, (1000, 1000), 3), (S + 'pp_c.png', (-60, 34, 96), (20, 62, -60), 82, (1000, 800), 4), (S + 'pp_d.png', (0, 36, 262), (0, 40, 150), 70, (1000, 800), 4)], 'hell'); print(round(time.time() - t, 1), 's')
