"""(r113, the user: "他のステージやダンジョンも確認して 改修して") The illagers' city, 邪悪な都, anew: it was boxes with pyramids for roofs.

    python3 -I tools/mc/citygen.py <overlay dir>

Now a walled town of crooked dark houses, a canal of lava through it, and over it a black cathedral with twin towers, flying
buttresses and a wheel of red glass; a pit for the beasts, a foundry, the place of the gallows; under the cathedral the
catacombs with two seals, and at the bottom the one they pray to. 192 square as before; ground at 30. The garrison is the
old one's (and its forgotten archbishop's), the treasure tables too.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dungeongen as D  # noqa: E402  (sets the ground to 30 in the other two)
import fortgen as F  # noqa: E402
import kingdomgen as K  # noqa: E402
from dungeongen import G, S, OPEN, Place, foe, arms, suit, age  # noqa: E402
from fortgen import VEC, NS, frame, secret, flamer, trap, gun, brazier, crane, hall  # noqa: E402
from structgen import Byte, Double, Float, Int, L, item  # noqa: E402

P = 'minecraft:pillager'
A = G + 5                 # the cathedral's terrace
D1, D2 = 14, 3            # the catacombs, the well under them
M = 96
DARK = ('polished_blackstone_bricks', 'deepslate_bricks', 'cracked_polished_blackstone_bricks', 'blackstone')
STYLES = [
    ('mud_bricks', ('cobbled_deepslate', 'deepslate_bricks', 'cobblestone', 'blackstone'), 'dark_oak', 'dark_oak_log', 'dark_oak_planks', 'dark_oak'),
    ('terracotta', ('polished_blackstone_bricks', 'blackstone', 'cobbled_deepslate', 'cracked_polished_blackstone_bricks'), 'deepslate_tile', 'spruce_log', 'spruce_planks', 'spruce'),
    ('red_nether_bricks', ('deepslate_bricks', 'cracked_deepslate_bricks', 'cobbled_deepslate', 'blackstone'), 'deepslate_tile', 'dark_oak_log', 'dark_oak_planks', 'dark_oak'),
    ('packed_mud', ('cobblestone', 'cobbled_deepslate', 'mossy_cobblestone', 'tuff'), 'spruce', 'dark_oak_log', 'spruce_planks', 'spruce'),
    ('gray_terracotta', ('blackstone', 'polished_blackstone_bricks', 'cobbled_deepslate', 'deepslate_bricks'), 'nether_brick', 'stripped_dark_oak_log', 'dark_oak_planks', 'dark_oak'),
]


class Slum(K.Town):
    """The kingdom's houses, meaner: nobody's trade, no chest of the crown."""
    def __init__(self, c):
        super().__init__(c)
        self.jobs, self.homes, self.beds = [], 100, 0
        self.bed = c.bed

        def bed(x, y, z, color, facing='south'):
            if self.beds < 70:
                self.beds += 1
                self.bed(x, y, z, c.r.choice(('gray', 'black', 'red', 'brown')), facing)
        c.bed = bed


def ground(c):
    """Trodden mud and broken paving, the streets paved, the canal of lava with its three bridges."""
    yard = ['coarse_dirt', 'gravel', 'mud', 'coarse_dirt', 'cobbled_deepslate', 'podzol', 'packed_mud']
    pave = ['cobbled_deepslate', 'deepslate_tiles', 'polished_blackstone_bricks', 'cracked_deepslate_tiles', 'cobbled_deepslate', 'blackstone']
    for x in range(192):
        for z in range(192):
            e = min(x, z, 191 - x, 191 - z)
            if e < 4 + math.sin(x * .3) + math.sin(z * .27 + 1):
                continue
            n = math.sin(x * .21 + math.sin(z * .17) * 2) + math.sin(z * .23 - x * .09) + (c.r.random() - .5) * .9
            m = yard[min(6, max(0, int((n + 2.3) / 4.6 * 7)))]
            road = abs(x - M) <= 6 and z > 88 or 18 < x < 173 and (abs(z - 132) <= 2 or abs(z - 156) <= 2 or 94 <= z <= 106) or abs(x - 20) <= 1 and z > 94 or abs(x - 171) <= 1 and z > 94 or 72 <= x <= 120 and 118 <= z <= 146 or x in range(47, 53) and 94 < z < 132 or x in range(140, 146) and 94 < z < 132
            if e < 11 and not road:
                m = c.r.choice(('grass_block', 'coarse_dirt', 'podzol', m))
            c.set(x, G - 1, z, 'dirt' if not road else 'cobbled_deepslate'); c.set(x, G, z, pave[min(5, max(0, int((n + 2.3) / 4.6 * 6)))] if road else m)
    for x in range(18, 174):                                       # the canal
        for z in range(107, 116):
            rim = z in (107, 115) or x in (18, 173)
            for y in range(G - 5, G + 1):
                c.set(x, y, z, c.r.choice(DARK) if rim or y < G - 3 else 'lava' if y < G else OPEN)
            if rim and x % 2 == 0:
                c.set(x, S, z, 'polished_blackstone_brick_wall[up=true]')
    for x, w in ((M, 5), (50, 3), (143, 3)):                       # its bridges, humped, a lamp at each corner
        for z in range(106, 117):
            for q in range(x - w, x + w + 1):
                c.set(q, G, z, 'polished_blackstone_bricks' if abs(q - x) < w else 'gilded_blackstone' if z % 5 == 1 else 'polished_blackstone'); c.b.pop((q, S, z), None)
                c.set(q, G - 1, z, 'polished_blackstone_bricks') if z in (108, 109, 113, 114) or 107 < z < 115 and abs(q - x) == w else None
                if abs(q - x) == w:
                    c.set(q, S, z, 'polished_blackstone_brick_wall[up=true]')
                    if z in (106, 116):
                        c.set(q, S, z, 'chiseled_polished_blackstone'); c.set(q, S + 1, z, 'soul_campfire[lit=true]')


def walls(c):
    T = G + 18
    c.curtain(17, 12, 174, 16, 5, T, 'north'); c.curtain(17, 175, 174, 179, 5, T, 'south'); c.curtain(12, 17, 16, 174, 5, T, 'west'); c.curtain(175, 17, 179, 174, 5, T, 'east')
    for x, z, a, b in ((16, 16, 'east', 'south'), (175, 16, 'west', 'south'), (16, 175, 'east', 'north'), (175, 175, 'west', 'north')):
        c.round_tower(x, z, 9, G + 32, 2.3, None, doors2=[(a, T + 1), (b, T + 1)])
    for x, w in ((13, 'west'), (178, 'east')):
        for z, k in ((62, 'mk_42'), (130, 'bl_132')):
            c.round_tower(x, z, 7, G + 25, None, None, doors2=[('north', T + 1), ('south', T + 1)]); gun(c, x, G + 26, z, k, w, P)
    for x, z, w, k in ((52, 13, 'north', 'mk_42'), (140, 13, 'north', 'mk_42'), (48, 178, 'south', 'mle_1934'), (144, 178, 'south', 'mle_1934')):
        c.round_tower(x, z, 7, G + 25, None, None, doors2=[('west', T + 1), ('east', T + 1)]); gun(c, x, G + 26, z, k, w, P)
    # the gate: two black towers bent together over it like horns
    for x, o in ((83, 'west'), (109, 'east')):
        c.round_tower(x, 178, 8, G + 36, 2.5, None, doors2=[('north', S), ('west', T + 1), ('east', T + 1)])
    c.box(90, G - 1, 172, 102, G + 27, 183)
    c.cut(92, S, 170, 100, S + 9, 185); c.cut(93, S + 10, 170, 99, S + 10, 185); c.cut(94, S + 11, 170, 98, S + 11, 185)
    c.fill(91, T, 173, 101, T, 182, 'dark_oak_planks'); c.cut(91, T + 1, 174, 101, T + 5, 181)
    for x0, x1 in ((86, 91), (101, 106)):
        c.box(x0, T - 1, 175, x1, T + 4, 179); c.cut(x0, T + 1, 176, x1, T + 3, 178); c.fill(x0, T, 176, x1, T, 178, 'dark_oak_planks')
    for x in range(92, 101):
        for z in range(168, 188):
            c.set(x, G, z, 'polished_blackstone_bricks' if x in (92, 100) else 'deepslate_tiles')
        for z in (174, 181):
            for y in range(S + 7, S + 12):
                if c.get(x, y, z) is None:
                    c.set(x, y, z, 'iron_bars')
    for i in range(9):                                              # a horned head over the arch: brow, horns of bone, eyes of fire
        for s in (-1, 1):
            c.fill(M + s * (4 + i // 2), G + 22 + i, 184, M + s * (5 + i // 2 + (i < 5)), G + 22 + i, 184, 'bone_block[axis=y]')
    for x in range(-5, 6):
        for y in range(G + 13, G + 24):
            w = 5.4 - abs(y - G - 19) * .42 - (max(0, G + 17 - y) * .3)
            if abs(x) <= w:
                eye = y in (G + 19, G + 18) and 1.5 < abs(x) < 4.5 and not (y == G + 18 and abs(x) == 4)
                c.set(M + x, y, 184, 'polished_blackstone_bricks' if not eye else 'shroomlight'); c.set(M + x, y, 185, 'chiseled_polished_blackstone' if y == G + 21 else 'polished_blackstone') if not eye else None
    F.corbelled_ = K.corbelled(c, [(x, 184) for x in range(90, 103) if abs(x - M) > 6], G + 27, None, 2, 3, 2)
    c.merlons(frame(90, 172, 102, 183), G + 28, 3, 1); c.fill(91, G + 27, 173, 101, G + 27, 182, 'polished_blackstone')
    for y in range(T + 1, G + 28):                                  # from the guardroom to its roof
        c.set(101, y, 180, 'ladder[facing=west]'); c.put(102, y, 180, 'deepslate_bricks')
    gun(c, 94, G + 28, 178, 'tow', 'south', P, 0); gun(c, 98, G + 28, 178, 'tow', 'south', P, 0)
    for z in (177, 179):
        for x in (94, 98):
            F.murder(c, x, T - 1, z, 'fire_charge'); c.cut(x, S + 10, z, x, T - 2, z)
    for x in (91, 101):
        F.hanging(c, x - 1, G + 14, 184, 3, 9, 'red', 'black')
    for x, w in ((66, 'west'), (126, 'east')):
        c.steps(x, 174, w, 'north', T)
    for z, w in ((44, 'north'), (100, 'south')):
        c.steps(17, z, w, 'east', T); c.steps(174, z, w, 'west', T)
    return T


def cathedral(c):
    """Black, sharp and too tall: a nave of six bays between aisles, transepts, a lantern tower with a spire, twin towers."""
    k = c.r
    st = lambda x, y, z: ('deepslate_bricks' if (y - A) % 6 == 0 else 'polished_blackstone_bricks', k.random())[0]      # (r114) one stone in courses; it was strewn with four
    tile = lambda x, y, z: 'polished_blackstone' if (x // 2 + z // 2) % 2 else 'red_nether_bricks' if (x + z) % 9 == 0 else 'deepslate_tiles'
    # the terrace, a battered wall round it, the flight up to it
    for x in range(64, 129):
        for z in range(19, 90):
            q = z < 24 and abs(x - M) > 28 - (24 - z)
            if q:
                continue
            c.box(x, G - 2, z, x, A, z) if min(x - 64, 128 - x, z - 19, 89 - z) < 2 else (c.fill(x, G - 2, z, x, A - 1, z, 'blackstone'))
            c.set(x, A, z, 'polished_deepslate' if (x - M) % 5 == 0 or (z - 54) % 5 == 0 else 'deepslate_tiles')
    c.merlons([p for p in frame(64, 19, 128, 89) if not (p[1] == 89 and abs(p[0] - M) < 12)], A + 1, 4, 2)
    for i in range(5):
        for x in range(M - 11, M + 12):
            c.set(x, A - i, 90 + i, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
            c.fill(x, G, 90 + i, x, A - i - 1, 90 + i, 'blackstone') if A - i - 1 >= G else None
            for y in range(A - i + 1, A + 6):
                c.b.pop((x, y, 90 + i), None)
    for s in (-1, 1):
        x = M + s * 12
        c.fill(x, S, 90, x, A + 1, 93, 'polished_blackstone_bricks'); c.set(x, A + 2, 93, 'soul_campfire[lit=true]')
        K.statue(c, x, 88, A + 1, 'south', 'polished_blackstone')
    z0, z1 = 36, 78                                                  # the nave between the crossing's far side and the front
    HA, HN = A + 14, A + 31
    # aisles, nave and choir: solid, then hollow
    c.fill(80, A, z0, 112, HA, z1, st); c.fill(88, A, z0, 104, HN, z1, st)
    c.fill(70, A, 43, 122, HN, 57, st)                               # transepts
    for x in range(80, 113):                                       # the round east end
        for z in range(21, z0):
            q = math.hypot(x - M, z - z0)
            if q <= 15.4:
                c.fill(x, A, z, x, HA if q > 8.6 else HN, z, st)
    # roofs
    for x in range(80, 113):
        for z in range(z0, z1 + 1):
            u = min(x - 80, 112 - x)
            if u < 8 and not 43 <= z <= 57:
                for y in range(HA + 1, HA + 2 + u):
                    c.set(x, y, z, 'deepslate_tiles')
                c.set(x, HA + 2 + u, z, f'deepslate_tile_stairs[facing={"east" if x < M else "west"},half=bottom]')
    K.gable(c, 88, z0, 104, z1, HN + 1, 'z', 1.6, 1, st); K.gable(c, 70, 43, 122, 57, HN + 1, 'x', 1.7, 1, st)
    for x in range(80, 113):
        for z in range(20, z0):
            q = math.hypot(x - M, z - z0)
            if q <= 9.3:
                for y in range(HN + 1, HN + 2 + int((9.3 - q) * 1.6)):
                    c.set(x, y, z, K.slate(c, x, y, z))
            elif q <= 15.8:
                for y in range(HA + 1, HA + 2 + int((15.8 - q) * 1.0)):
                    c.set(x, y, z, K.slate(c, x, y, z))
    # hollow it
    c.cut(82, A + 1, z0, 110, HA - 1, z1); c.cut(90, A + 1, z0, 102, HN - 1, z1); c.cut(72, A + 1, 45, 120, HN - 1, 55)
    for x in range(82, 111):
        for z in range(22, z0):
            q = math.hypot(x - M, z - z0)
            if q <= 13.4:
                c.cut(x, A + 1, z, x, HA - 1, z)
            if q <= 6.6:
                c.cut(x, A + 1, z, x, HN - 1, z)
    for x in range(72, 121):
        for z in range(22, 86):
            if c.get(x, A + 1, z) is None and c.get(x, A, z):
                c.set(x, A, z, tile(x, A, z))
    # the piers of the nave and choir, the arches between them, the vault's ribs
    piers = [z for z in range(z0, z1 + 1, 6) if not 44 <= z <= 56] + [44, 56]
    for z in range(z0, z1 + 1):
        for x in (89, 103):
            if 45 <= z <= 55:
                continue
            near = min(abs(z - q) for q in piers)
            for y in range(A + 1, HN):
                if near == 0 or y > A + 11 - (3 - near) * 1.0 if near < 4 else y > A + 11:
                    c.set(x, y, z, 'polished_basalt[axis=y]' if near == 0 and y < HN - 4 else st(x, y, z))
            if y and near >= 1:                                    # a gallery's row of small arches over them
                for y in range(A + 14, A + 17):
                    if z % 2:
                        c.b.pop((x, y, z), None)
    for z in piers + [z0 + 1]:
        for i in range(0, 7):
            for s in (-1, 1):
                x = M + s * (6 - i)
                y = HN - 1 - max(0, int((6 - i) ** 2 / 7.0))
                c.set(x, y, z, 'polished_basalt[axis=x]'); c.set(x, HN - 1, z, 'polished_blackstone_bricks') if y != HN - 1 else None
        if z not in (44, 56):
            c.hang(M, HN - 1, z, 9, 'soul_lantern')
            for s in (-1, 1):
                c.hang(M + s * 10, HA, z + 1, 5, 'soul_lantern') if z > 57 or z < 43 else None
                if z % 2 == 0 and z != 36:
                    c.torch(M + s * 5, A + 6, z, 'east' if s < 0 else 'west') if False else c.set(M + s * 6, A + 8, z, 'soul_lantern[hanging=false]') if c.get(M + s * 6, A + 7, z) else None
    for a in range(9):                                             # the choir's ring of piers
        t = math.pi + a * math.pi / 8
        x, z = round(M + math.cos(t) * 7.4), round(z0 + math.sin(t) * 7.4)
        c.fill(x, A + 1, z, x, HN - 1, z, 'polished_basalt[axis=y]')
    for x in range(86, 107):
        for z in range(26, z0):
            q = math.hypot(x - M, z - z0)
            if 6.6 < q < 8.4:
                c.fill(x, A + 11, z, x, HN - 1, z, st)
                if c.r.random() < .5 or (x + z) % 3:
                    for y in range(HA + 5, HN - 3):
                        if (x + z) % 3 == 0:
                            continue
                        c.set(x, y, z, 'red_stained_glass' if (y + x) % 5 else 'purple_stained_glass')
    # windows: the aisles', the clerestory's, the transepts' great ones
    red, vio = 'red_stained_glass_pane', 'purple_stained_glass_pane'
    for i, z in enumerate(range(z0 + 1, z1 - 3, 6)):
        if 40 <= z <= 58:
            continue
        for x, w in ((80, 'west'), (112, 'east')):
            K.lancets(c, x, A + 4, z + 1, w, 8, 3, red if i % 2 else vio)
        for x, w in ((88, 'west'), (104, 'east')):
            K.lancets(c, x, HA + 9, z + 1, w, 6, 3, red)
    for x, w in ((70, 'west'), (122, 'east')):
        K.lancets(c, x, A + 6, 47, w, 20, 7, vio)
    for x in (75, 113):
        for z, w in ((43, 'north'), (57, 'south')):
            K.lancets(c, x, A + 6, z, w, 18, 4, red)
    # buttresses that fly
    for z in [q for q in range(z0 + 3, z1 - 1, 6) if q < 41 or q > 60]:
        for s in (-1, 1):
            o = M + s * 21
            c.fill(o, A, z, o + s * 2, A + 22, z + 1, st); c.fill(o - s, A, z, o - s, A + 12, z + 1, st)
            K.spike(c, o + s, A + 23, z, 4) if False else [c.set(o + s, A + 23 + q, z, 'polished_blackstone_brick_wall[up=true]' if q > 1 else 'polished_blackstone_bricks') for q in range(5)]
            for i in range(1, 13):
                x = o - s * i
                y = A + 19 + int(i * .85)
                if x in (88, 104) or y >= HN:
                    break
                c.set(x, y, z, 'polished_blackstone_bricks'); c.set(x, y + 1, z, 'polished_blackstone_brick_slab[type=bottom]'); c.set(x, y - 1, z, 'polished_blackstone_brick_stairs[facing=%s,half=top]' % ('east' if s > 0 else 'west')) if i % 3 == 0 else None
    # the lantern over the crossing, its spire
    c.fill(88, HN + 1, 42, 104, A + 50, 58, st); c.cut(90, HN - 1, 44, 102, A + 47, 56)
    for x, z in ((88, 42), (104, 42), (88, 58), (104, 58)):
        c.box(x - 1, HN - 4, z - 1, x + 1, A + 54, z + 1, st)
        for q in range(12):
            c.set(x, A + 55 + q, z, 'polished_blackstone_bricks' if q < 5 else 'polished_blackstone_brick_wall[up=true]' if q < 10 else 'end_rod[facing=up]' if q == 10 else 'air') if q < 11 else None
            if q < 3:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c.set(x + a, A + 55 + q, z + b, 'deepslate_tiles')
    for s, w in ((42, 'north'), (58, 'south')):
        for x in (91, 98):
            K.lancets(c, x, A + 37, s, w, 9, 4, red)
    for s, w in ((88, 'west'), (104, 'east')):
        for z in (45, 52):
            K.lancets(c, s, A + 37, z, w, 9, 4, red)
    c.merlons(frame(87, 41, 105, 59), A + 51, 3, 1)
    for x in range(86, 107):
        for z in range(40, 61):
            q = max(abs(x - M), abs(z - 50), (abs(x - M) + abs(z - 50)) * .72)
            for y in range(0, 36):
                r = 8.4 * (1 - y / 36) ** 1.12
                if q <= r and (q > r - 1.6 or y > 30):
                    c.set(x, A + 51 + y, z, 'deepslate_tiles' if (y % 7) else 'gilded_blackstone')
    for q in range(5):
        c.set(M, A + 87 + q, 50, 'polished_blackstone_brick_wall[up=true]' if q < 3 else 'iron_bars')
    for y in range(A + 33, A + 47, 1):                              # what burns in it
        c.set(M, y, 50, 'chain[axis=y]') if y > A + 40 else None
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) + abs(b) in (2, 3):
                c.set(M + a, A + 40, 50 + b, 'gilded_blackstone'); c.set(M + a, A + 41, 50 + b, 'soul_campfire[lit=true]')
            elif abs(a) + abs(b) < 2:
                c.set(M + a, A + 40, 50 + b, 'crying_obsidian')
    # the front: twin towers, three doors, the wheel
    for x0, x1 in ((78, 89), (103, 114)):
        c.fill(x0, A, 75, x1, A + 52, 86, st)
        for x, z in ((x0, 75), (x1, 75), (x0, 86), (x1, 86)):
            c.box(x - (x == x0), A, z - (z == 75), x + (x == x1), A + 54, z + (z == 86), st)
            for q in range(8):
                c.set(x, A + 55 + q, z, 'deepslate_tiles' if q < 3 else 'polished_blackstone_brick_wall[up=true]')
        c.cut(x0 + 2, A + 1, 77, x1 - 2, A + 50, 84)
        for y in range(A + 12, A + 51, 12):                         # floors, a ladder through them
            c.fill(x0 + 2, y, 77, x1 - 2, y, 84, 'dark_oak_planks')
        for y in range(A + 1, A + 53):
            c.set(x0 + 2, y, 77, 'ladder[facing=south]')
        c.fill(x0 + 2, A + 52, 77, x1 - 2, A + 52, 84, 'polished_blackstone'); c.set(x0 + 2, A + 52, 77, 'ladder[facing=south]')
        c.merlons(frame(x0 - 1, 74, x1 + 1, 87), A + 53, 3, 1)
        for y, h in ((A + 15, 9), (A + 39, 9)):
            for x in (x0 + 2, x1 - 4):
                K.lancets(c, x, y, 86, 'south', h, 3, 'iron_bars' if y > A + 30 else red)
            o, w = (x0, 'west') if x0 < M else (x1, 'east')
            for z in (77, 81):
                K.lancets(c, o, y, z, w, h, 3, 'iron_bars' if y > A + 30 else red)
        cx = (x0 + x1) // 2
        for y in range(0, 24):                                      # spires
            r = 6.0 * (1 - y / 24)
            for x in range(x0 - 1, x1 + 2):
                for z in range(74, 88):
                    q = max(abs(x - cx - .5), abs(z - 80.5), (abs(x - cx - .5) + abs(z - 80.5)) * .72)
                    if q <= r and (q > r - 1.7 or y > 19) and y > 0:
                        c.set(x, A + 53 + y, z, 'deepslate_tiles' if y % 6 else 'polished_blackstone_bricks')
        c.cut(x0 + 2, A + 53, 77, x0 + 3, A + 55, 78)
        c.set(cx, A + 49, 80, 'chain[axis=y]'); c.set(cx, A + 48, 80, 'bell[attachment=ceiling,facing=north,powered=false]', {'id': 'minecraft:bell'})
        c.cut(x1 if x0 < M else x0, A + 1, 80, x1 if x0 < M else x0, A + 3, 81)
        c.cut(x1 - 1 if x0 < M else x0 + 1, A + 1, 80, x1 - 1 if x0 < M else x0 + 1, A + 3, 81)
        K.lancets(c, cx - 1, A + 1, 86, 'south', 7, 4, 'iron_bars')
    c.fill(90, A, 79, 102, HN + 4, 85, st); c.cut(90, A + 1, 79, 102, HN - 1, 82)
    for x in range(90, 103):
        for z in range(79, 86):
            c.set(x, A, z, tile(x, A, z))
    for i in range(4):                                              # the great door, stepped back in four orders
        w = 5 - i
        for x in range(M - w, M + w + 1):
            top = A + 8 + (4 - i) - max(0, abs(x - M) - 1) // 1 + (0 if abs(x - M) < w else 0)
            c.cut(x, A + 1, 85 - i, x, max(A + 4, top), 85 - i)
    for x in range(M - 2, M + 3):
        c.fill(x, A + 7, 82, x, A + 9, 82, 'iron_bars')
    cy = A + 22                                                    # the wheel of red glass
    for x in range(90, 103):
        for y in range(A + 15, A + 30):
            q, t = math.hypot(x - M, y - cy), math.atan2(y - cy, x - M)
            if q <= 6.4:
                c.cut(x, y, 83, x, y, 85)
                spoke = abs(math.sin(t * 4 + math.pi / 8)) * q < .62
                c.set(x, y, 84, 'gilded_blackstone' if q > 5.5 else 'polished_blackstone_bricks' if spoke and q > 1.2 else 'shroomlight' if q <= 1.2 else 'red_stained_glass' if int(q) % 2 else 'orange_stained_glass' if q < 4 else 'purple_stained_glass')
    K.gable(c, 90, 81, 102, 85, HN + 5, 'z', 1.9, 0, st)
    for x in range(90, 103):
        c.set(x, HN + 1, 86, 'polished_blackstone_brick_wall[up=true]') if x % 2 == 0 else None
        c.set(x, A + 13, 86, 'polished_blackstone_brick_wall[up=true]'); c.set(x, A + 12, 86, 'chiseled_polished_blackstone' if x % 2 else 'polished_blackstone_bricks')
    for x in (85, 107):
        F.hanging(c, x - 1, A + 36, 87, 3, 15, 'red', 'black')
    # ---- within: benches, the raised choir, the altar with its fire, the organ over the door
    for z in range(62, 76, 2):
        for x in list(range(91, 95)) + list(range(98, 102)):
            if k.random() < .88:
                c.put(x, A + 1, z, 'dark_oak_stairs[facing=south,half=bottom]')
    for z in range(37, 83):
        for x in (95, 96, 97):
            c.put(x, A + 1, z, 'red_carpet' if x == 96 or z % 5 else 'black_carpet')
    for x in range(91, 102):
        for z in range(36, 42):
            c.b.pop((x, A + 1, z), None); c.set(x, A + 1, z, 'polished_blackstone'); 
        c.set(x, A + 1, 42, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
    for x in range(94, 99):
        c.set(x, A + 2, 38, 'gilded_blackstone' if x in (94, 98) else 'crying_obsidian'); c.put(x, A + 3, 38, 'candle[candles=%d,lit=true]' % k.randint(1, 4)) if x != 96 else c.set(x, A + 3, 38, f'wither_skeleton_skull[rotation=0]', {'id': 'minecraft:skull'})
    for x in (91, 101):
        c.set(x, A + 2, 40, 'polished_blackstone_bricks'); c.set(x, A + 3, 40, 'soul_campfire[lit=true]')
    for x in range(91, 102):                                        # organ
        h = 6 - abs(x - M) // 2 + (x % 2)
        c.fill(x, A + 12, 79, x, A + 12, 82, 'dark_oak_planks'); c.fill(x, A + 13, 81, x, A + 12 + h, 81, 'waxed_copper_block' if x % 2 else 'gold_block') if h < 9 else None
        c.set(x, A + 13, 79, 'dark_oak_fence')
    for x, z in ((75, 47), (75, 53), (117, 47), (117, 53), (90, 60), (102, 60), (90, 41), (102, 41), (85, 74), (107, 74)):
        brazier(c, x, z, A + 1) if False else (c.set(x, A + 1, z, 'chiseled_polished_blackstone'), c.set(x, A + 2, z, 'soul_campfire[lit=true]'))
    for x, w in ((73, 'east'), (119, 'west')):
        c.chest(x, A + 1, 50, w, 'raider_vault')
        K.tomb(c, x + (3 if x < M else -4), 46, A + 1)
    c.cut(86, A + 1, 57, 87, A + 5, 58); c.cut(105, A + 1, 57, 106, A + 5, 58)


def catacombs(c):
    """Under the altar: bone and black stone; two seals, the well at the bottom and what answers from it."""
    wall = c.deep
    bone = lambda x, y, z: 'soul_soil' if c.r.random() < .3 else 'deepslate_tiles'
    # the way down behind the altar
    c.round_room(M, 29, 4, D1 + 1, A - 1, None, bone)
    for x in range(M - 4, M + 5):
        for z in range(25, 34):
            q = math.hypot(x - M, z - 29)
            if q <= 4:
                c.cut(x, A, z, x, A, z)
            elif q <= 5.2 and z < 32 and c.get(x, A + 1, z) is None:
                c.set(x, A + 1, z, 'polished_blackstone_brick_wall[up=true]')
    K.spiral(c, M, 29, 1.0, 4.0, D1, A, 2.6, math.pi / 2 - .3 - (A - D1) / 2.6, 'polished_blackstone_bricks')
    c.fill(M, D1 + 1, 29, M, A, 29, 'polished_basalt[axis=y]')
    for y in range(D1 + 5, A - 2, 7):
        c.set(M, y, 29, 'pearlescent_froglight[axis=y]')
    K.corridor(c, M, 34, M, 46, D1, 4, wall, bone)
    # the round of skulls
    c.round_room(M, 58, 12, D1 + 1, D1 + 6, wall, bone, 5)
    K.bones(c, M - 14, D1 + 1, 44, M + 14, D1 + 5, 72)
    for a in range(8):
        t = a * math.pi / 4 + math.pi / 8
        x, z = round(M + math.cos(t) * 8), round(58 + math.sin(t) * 8)
        c.fill(x, D1 + 1, z, x, D1 + 8, z, 'polished_basalt[axis=y]'); c.set(x, D1 + 4, z, 'pearlescent_froglight[axis=y]'); c.set(x, D1 + 1, z, 'chiseled_polished_blackstone')
    for x in range(M - 2, M + 3):
        for z in range(56, 61):
            c.set(x, D1, z, 'magma_block' if abs(x - M) + abs(z - 58) < 2 else 'crying_obsidian' if (x + z) % 2 else 'gilded_blackstone')
    K.trial(c, M, D1 + 1, 58, 'wither_skeleton', {'HandItems': L(10, [item('stone_sword', 1, {'sharpness': 2}), {}])}, 7, 3)
    for z in (52, 64):
        for s in (-1, 1):
            K.vault(c, M + s * 9, D1 + 1, z, 'east' if s < 0 else 'west', 'fort_hidden') if z == 52 and s < 0 else c.put(M + s * 9, D1 + 1, z, 'skeleton_skull[rotation=%d]' % c.r.randint(0, 15), {'id': 'minecraft:skull'})
    # west: the cells; a closed fight, then the first seal
    K.corridor(c, M - 13, 58, M - 20, 58, D1, 4, wall, bone); c.cut(M - 14, D1 + 1, 57, M - 10, D1 + 4, 59)
    c.room(50, D1 + 1, 47, 75, D1 + 6, 69, wall, 'blackstone')
    for i, z in enumerate(range(47, 69, 6)):
        for x0, x1, bx in ((50, 54, 55), (70, 75, 69)):
            if x0 == 70 and 52 < z + 5 and z < 62:
                continue
            c.fill(x0, D1 + 1, z + 5, x1, D1 + 6, z + 5, wall)
            for q in range(z, z + 5):
                for y in range(D1 + 1, D1 + 7):
                    c.set(bx, y, q, 'iron_bars' if y < D1 + 6 and not (q == z + 2 and y < D1 + 3 and (i + x0) % 3) else 'air' if False else 'polished_blackstone_bricks' if y == D1 + 6 else OPEN)
            c.put((x0 + x1) // 2, D1 + 1, z + 1, c.r.choice(('skeleton_skull[rotation=3]', 'bone_block[axis=x]', 'cauldron', 'hay_block[axis=x]')), None)
            c.put(x0 + 1, D1 + 5, z + 3, 'chain[axis=y]'); c.put(x0 + 1, D1 + 6, z + 3, 'chain[axis=y]')
    for z in (50, 58, 66):
        c.hang(62, D1 + 7, z, 2, 'soul_lantern')
    c.fill(59, D1 + 1, 69, 65, D1 + 5, 69, 'polished_blackstone_bricks'); L1 = (62, D1 + 2, 68); c.set(*L1, 'lever[face=wall,facing=north,powered=false]')
    c.mark(62, D1 - 1, 58, {'Kind': 'fight', 'Begin': '鉄格子が落ちた。看守たちが鎖を鳴らして集まってくる', 'Say': '牢獄は静まった。奥の封印に触れられる', 'Room': [56, D1 + 1, 47, 68, D1 + 6, 69], 'Doors': [76, D1 + 1, 57, 76, D1 + 4, 59],
           'Spots': [58, D1 + 1, 50, 66, D1 + 1, 50, 58, D1 + 1, 64, 66, D1 + 1, 64],
           'Waves': L(9, [L(10, [foe('vindicator', 3, '看守', arms(item('iron_axe', 1, {'sharpness': 3}), hp=70)), foe('vex', 3)]),
                          L(10, [foe('pillager', 3, '看守', arms(item('crossbow', 1, {'quick_charge': 3}), hp=60)), foe('witch', 1)]),
                          L(10, [foe('vindicator', 1, '獄長グルゴール', {**arms(item('netherite_axe', 1, {'sharpness': 5, 'knockback': 2}), hp=620, **suit('netherite', 3)), 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(620)}, {'id': 'minecraft:generic.scale', 'base': Double(1.35)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(.8)}])}), foe('evoker', 1)])])})
    # east: where the blights are brewed; plates that burn, a door that is not there, the second seal
    K.corridor(c, M + 13, 58, M + 20, 58, D1, 4, wall, bone); c.cut(M + 10, D1 + 1, 57, M + 14, D1 + 4, 59)
    c.room(117, D1 + 1, 47, 141, D1 + 6, 69, wall, 'polished_blackstone')
    for z in range(49, 69, 6):
        for x in (122, 129, 136):
            if (x, z) != (129, 61):
                c.fill(x, D1 + 1, z, x + 2, D1 + 1, z, 'polished_blackstone_brick_slab[type=top]'); c.set(x, D1 + 2, z, 'brewing_stand'); c.set(x + 1, D1 + 2, z, c.r.choice(('lantern[hanging=false]', 'candle[candles=3,lit=true]', 'decorated_pot'))); c.set(x + 2, D1 + 2, z, c.r.choice(('potted_wither_rose', 'potted_crimson_fungus', 'potted_warped_roots')))
    for z in range(48, 69, 5):
        c.fill(141, D1 + 1, z, 141, D1 + 4, z + 1, 'bookshelf'); c.set(119, D1 + 1, z, 'water_cauldron[level=3]')
    for x in (121, 128, 135):
        for z in (52, 64):
            c.hang(x, D1 + 7, z, 2, 'soul_lantern')
    for z in (54, 58, 62):
        flamer(c, 126, D1, z)
    c.chest(140, D1 + 1, 47, 'south', 'raider_vault'); c.chest(140, D1 + 1, 69, 'north', 'fort_armory')
    keep, c.stones = c.stones, ('deepslate_bricks',) + tuple(c.stones[1:])
    secret(c, 142, D1 + 1, 57, 'south', 'east'); c.stones = keep
    c.room(145, D1 + 1, 54, 151, D1 + 4, 62, wall, 'gilded_blackstone'); L2 = (151, D1 + 2, 58); c.set(*L2, 'lever[face=wall,facing=west,powered=false]')
    c.chest(148, D1 + 1, 54, 'south', 'raider_vault'); c.chest(148, D1 + 1, 62, 'north', 'fort_hidden'); c.hang(148, D1 + 5, 58, 1, 'soul_lantern')
    # south: the sealed door, the long stair, the well
    c.room(M - 2, D1 + 1, 71, M + 2, D1 + 5, 78, wall, bone)
    for x in range(M - 2, M + 3):
        for y in range(D1 + 1, D1 + 6):
            c.set(x, y, 74, 'crying_obsidian' if abs(x - M) < 2 and y < D1 + 5 else 'gilded_blackstone'); c.set(x, y, 75, 'obsidian' if abs(x - M) < 2 and y < D1 + 5 else 'polished_blackstone_bricks')
    c.mark(M, D1 - 1, 74, {'Kind': 'seals', 'Levers': [*L1, *L2], 'Door': [M - 1, D1 + 1, 74, M + 1, D1 + 4, 75], 'Say': '二つの封印が解けた。黒き井戸への扉が、内側から開いた……'})
    for i in range(D1 - D2):
        c.room(M - 2, D1 - i, 79 + i, M + 2, D1 + 5 - i, 79 + i, wall, None)
        for x in range(M - 2, M + 3):
            c.set(x, D1 - i, 79 + i, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
        if i % 4 == 2:
            for s, f in ((-2, 'east'), (2, 'west')):
                c.set(M + s, D1 + 3 - i, 79 + i, f'soul_wall_torch[facing={f}]')
    c.round_room(M, 105, 15, D2 + 1, D2 + 8, lambda x, y, z: c.r.choice(DARK + ('polished_deepslate', 'gilded_blackstone') if c.r.random() < .15 else DARK), 'polished_blackstone', 4)
    for x in range(M - 15, M + 16):
        for z in range(90, 121):
            q = math.hypot(x - M, z - 105)
            if q <= 14.7:
                t = math.atan2(z - 105, x - M)
                star = abs(math.sin(t * 2.5)) * q < .8
                c.set(x, D2, z, 'crying_obsidian' if q < 2 else 'magma_block' if 8 < q < 9.2 else 'gilded_blackstone' if star and q < 8 else 'polished_blackstone_bricks' if q > 11 else 'polished_blackstone')
    for a in range(10):
        t = a * math.pi / 5
        x, z = round(M + math.cos(t) * 12.4), round(105 + math.sin(t) * 12.4)
        c.fill(x, D2 + 1, z, x, D2 + 8, z, 'polished_basalt[axis=y]'); c.set(x, D2 + 3, z, 'pearlescent_froglight[axis=y]'); c.set(x, D2 + 6, z, 'chiseled_polished_blackstone')
    c.mark(M, D2 - 1, 105, {'Kind': 'fight', 'Begin': '黒き井戸の底で、祈りの主が目を覚ました', 'Say': '祈りは絶えた。都の宝は、もう誰のものでもない', 'Room': [M - 13, D2 + 1, 93, M + 13, D2 + 9, 118], 'Doors': [M - 2, D2 + 1, 89, M + 2, D2 + 5, 89, M - 2, D2 + 1, 121, M + 2, D2 + 4, 121],
           'Spots': [M - 6, D2 + 1, 100, M + 6, D2 + 1, 100, M - 6, D2 + 1, 111, M + 6, D2 + 1, 111],
           'Waves': L(9, [L(10, [foe('evoker', 2, '黒衣の司祭', arms(None, hp=120)), foe('wither_skeleton', 4, None, arms(item('netherite_sword', 1, {'sharpness': 2}), hp=80))]),
                          L(10, [foe('ravager', 1, '贄喰らい', {**arms(None, hp=520)}), foe('illusioner', 1, None, arms(item('bow', 1, {'power': 4}), hp=140))]),
                          L(10, [foe('evoker', 1, '邪悪な都の大司教', {**arms(None, hp=1100, **suit('netherite', 4)), 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(1100)}, {'id': 'minecraft:generic.scale', 'base': Double(1.6)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(1)}]),
                                 'NeoForgeData': {'OrorMind': {'Schema': Int(1), 'LevelInitialized': Byte(1), 'BaseLevel': Int(5), 'Elite': Byte(0), 'Born': Int(0), 'LastClock': Int(0), 'Stance': 'aggressive'}}}), foe('vindicator', 3, '聖堂騎士', arms(item('netherite_axe', 1, {'sharpness': 4}), hp=160, **suit('netherite', 2)))])])})
    c.room(M - 2, D2 + 1, 121, M + 2, D2 + 4, 124, wall, 'polished_blackstone'); c.room(M - 8, D2 + 1, 125, M + 8, D2 + 5, 134, lambda x, y, z: 'gilded_blackstone' if c.r.random() < .3 else 'polished_blackstone_bricks', 'polished_blackstone')
    for i, x in enumerate((M - 8, M - 4, M, M + 4, M + 8)):
        c.chest(x, D2 + 1, 134, 'north', 'raider_vault' if i % 2 == 0 else 'fort_hidden')
    for x in range(M - 8, M + 9):
        for z in range(130, 134):
            if c.r.random() < .28 and (x - M) % 4:
                c.put(x, D2 + 1, z, c.r.choice(('gold_block', 'raw_gold_block', 'gold_block', 'emerald_block', 'light_weighted_pressure_plate[power=0]')))
    c.hang(M - 5, D2 + 6, 128, 1, 'soul_lantern'); c.hang(M + 5, D2 + 6, 128, 1, 'soul_lantern')
    # and up again: a shaft with a ladder into a cellar of the gallows place
    c.room(M + 9, D2 + 1, 128, M + 12, D2 + 3, 128, wall, bone)
    c.room(M + 13, D2 + 1, 128, M + 13, G, 128, wall, bone)
    for y in range(D2 + 1, G + 1):
        c.set(M + 13, y, 128, 'ladder[facing=west]'); c.set(M + 14, y, 128, 'deepslate_bricks')
    c.set(M + 13, S, 128, 'dark_oak_trapdoor[facing=east,half=bottom,open=false]')


def town(c):
    t = Slum(c)
    keep = K.STYLES[:]; K.STYLES[:] = STYLES
    for x0, x1 in ((23, 70), (123, 169)):
        t.row(x0, x1, 129, 'south', 11, (1, 2, 3, 3)); t.row(x0, x1, 135, 'north', 9, (2, 2, 3, 1))
    for x0, x1 in ((23, 88), (104, 169)):
        t.row(x0, x1, 153, 'south', 8, (2, 3, 1, 2)); t.row(x0, x1, 159, 'north', 10, (1, 2, 2, 3))
    K.STYLES[:] = keep
    # the place of the gallows
    c.fill(78, S, 138, 90, S + 2, 144, 'dark_oak_planks'); c.cut(79, S, 139, 89, S + 1, 143)
    for i in range(3):
        c.fill(91 + i, S + 2 - i, 140, 91 + i, S + 2 - i, 142, 'dark_oak_stairs[facing=west,half=bottom]')
    for x in (79, 89):
        c.fill(x, S + 3, 141, x, S + 8, 141, 'dark_oak_log[axis=y]')
    c.fill(79, S + 9, 141, 89, S + 9, 141, 'dark_oak_log[axis=x]')
    for x in (81, 84, 87):
        c.fill(x, S + 7, 141, x, S + 8, 141, 'chain[axis=y]'); c.set(x, S + 6, 141, 'dark_oak_fence')
    for x, z in ((74, 120), (118, 120), (74, 144), (118, 144)):
        brazier(c, x, z)
    # a pillar of the raids they have won, banners about it
    for k in range(16):
        w = 2 if k < 3 else 1
        c.fill(112 - w, S + k, 136 - w, 112 + w, S + k, 136 + w, 'polished_blackstone_bricks' if k % 5 else 'gilded_blackstone')
    c.set(112, S + 16, 136, 'crying_obsidian'); c.set(112, S + 17, 136, 'soul_campfire[lit=true]')
    for (x, z, w) in ((112, 138, 'south'), (112, 134, 'north'), (110, 136, 'west'), (114, 136, 'east')):
        for y in (S + 6, S + 10, S + 13):
            c.flag(x, y, z, w, 'black' if y % 2 else 'red')
    # stalls of stolen goods along the square before the cathedral
    for i, x in enumerate(list(range(26, 82, 9)) + list(range(110, 166, 9))):
        if 44 < x + 3 and x < 54 or 138 < x + 3 and x < 147:
            continue
        for a, b in ((0, 0), (5, 0), (0, 3), (5, 3)):
            c.fill(x + a, S, 95 + b, x + a, S + 2, 95 + b, 'dark_oak_fence')
        for a in range(-1, 7):
            for b in range(-1, 5):
                c.set(x + a, S + 3 + (1 if 0 < b < 3 else 0), 95 + b, ('red_wool', 'black_wool', 'gray_wool', 'purple_wool', 'brown_wool')[i % 5] if a % 2 else 'black_wool')
        c.fill(x + 1, S, 98, x + 4, S, 98, 'barrel[facing=up]'); c.set(x + 2, S + 1, 98, c.r.choice(('decorated_pot', 'lantern[hanging=false]', 'brewing_stand')))
    for x in (24, 167):
        for z in (102, 120):
            crane(c, x, z, 'east' if x < M else 'west') if c.get(x, S, z) is None and False else None


def pit(c):
    """Where the beasts are kept hungry: an oval sunk in the ground, tiers of stone round it, a gate and a box for the lord."""
    cx, cz = 40, 62
    for x in range(20, 62):
        for z in range(40, 86):
            q = math.hypot((x - cx) / 1.0, (z - cz) / 1.12)
            if q <= 19.5:
                if q <= 12:
                    c.cut(x, G - 5, z, x, G, z); c.set(x, G - 6, z, c.r.choice(('sand', 'coarse_dirt', 'sand', 'red_sand', 'gravel', 'soul_soil'))); c.set(x, G - 7, z, 'blackstone')
                elif q <= 13.2:
                    c.box(x, G - 7, z, x, G + 1, z); c.set(x, G + 2, z, 'iron_bars')
                else:
                    h = min(4, int((q - 13.2) / 1.6))
                    c.box(x, G - 1, z, x, G + h, z); c.set(x, G + h + 1, z, 'polished_blackstone_brick_slab[type=bottom]') if q < 18 and (x + z) % 3 else None
                    if q > 18.4:
                        c.box(x, G, z, x, G + 7, z); c.set(x, G + 8, z, 'polished_blackstone_brick_wall[up=true]' if (x + z) % 2 else 'polished_blackstone_bricks')
    c.cut(cx + 13, S, cz - 2, cx + 21, S + 4, cz + 2)                 # the public's door, the stair to the sand
    for z in range(cz - 2, cz + 3):
        for x in range(cx + 13, cx + 21):
            c.set(x, G, z, 'deepslate_tiles')
    for i in range(6):
        for z in range(cz - 1, cz + 2):
            c.cut(cx + 13 - i, G - i + 1, z, cx + 13 - i, S + 3, z); c.set(cx + 13 - i, G - i, z, 'polished_blackstone_brick_stairs[facing=east,half=bottom]')
            c.fill(cx + 13 - i, G - 7, z, cx + 13 - i, G - i - 1, z, 'blackstone')
    for z in (cz - 9, cz, cz + 9):                                   # dens under the west stands
        c.cut(cx - 16, G - 5, z - 1, cx - 11, G - 2, z + 1)
        c.fill(cx - 16, G - 6, z - 1, cx - 11, G - 6, z + 1, 'coarse_dirt')
        for y in range(G - 5, G - 1):
            for q in (z - 1, z + 1):
                c.set(cx - 12, y, q + (q - z), 'iron_bars')
        c.set(cx - 16, G - 5, z, 'bone_block[axis=x]')
    for a in range(12):
        t = a * math.pi / 6 + .26
        x, z = round(cx + math.cos(t) * 18.9), round(cz + math.sin(t) * 18.9 * 1.12)
        c.box(x, S, z, x, G + 11, z); c.set(x, G + 12, z, 'polished_blackstone_bricks'); c.set(x, G + 13, z, 'soul_campfire[lit=true]')
    for x, z in ((cx - 4, cz - 6), (cx + 5, cz + 7), (cx + 3, cz - 9)):
        c.fill(x, G - 5, z, x, G - 3, z, 'dark_oak_fence'); c.set(x, G - 2, z, 'skeleton_skull[rotation=5]', {'id': 'minecraft:skull'})
    c.set(cx - 3, G - 5, cz + 4, 'bone_block[axis=x]'); c.set(cx + 2, G - 5, cz - 2, 'bone_block[axis=z]')


def foundry(c):
    """Furnaces, a hall under two chimneys, the engines they build."""
    hall(c, 146, 30, 168, 48, 2, 'x', [(156, 48, 'south'), (146, 38, 'west')], None, chimney=(165, 33))
    hall(c, 150, 60, 169, 74, 1, 'x', [], None, light=5)
    c.cut(150, S, 63, 150, S + 3, 71)
    for x, z in ((172 - 3, 52), (140, 32)):
        for y in range(S, G + 34):
            r = 3.2 - (y - S) * .045
            c.disc(x, z, max(1.6, r), y, y, (lambda a, b, d: 'bricks' if c.r.random() < .7 else 'nether_bricks') if y % 8 else (lambda a, b, d: 'deepslate_bricks'))
        c.set(x, G + 34, z, 'campfire[lit=true,signal_fire=true]'); c.set(x, G + 33, z, 'hay_block[axis=y]')
    for x in (154, 160, 165):
        for a in range(3):
            c.set(x + a - 1, G, 66, 'magma_block'); c.set(x + a - 1, G - 1, 66, 'blackstone')
        c.set(x, S, 66, 'lava_cauldron'); c.set(x, S, 63, 'blast_furnace[facing=south]'); c.set(x + 1, S, 63, 'blast_furnace[facing=south]'); c.set(x, S, 70, 'anvil[facing=north]')
    c.chest(168, S, 72, 'west', 'fort_armory'); c.chest(167, S, 45, 'west', 'raider_vault')
    F.trebuchet(c, 141, 70, 'east') if False else None
    for x in (140, 151, 162):
        F.trebuchet(c, x, 84, 'south')
    F.balls(c, 146, 79, 'polished_blackstone'); F.balls(c, 157, 79, 'magma_block')
    for x, z in ((136, 60), (136, 74), (146, 56), (134, 44)):
        brazier(c, x, z)


def horde(c, T):
    m = 0
    who = {
        'pillager': [(28 + 10 * i, T + 1, 177) for i in range(2)] + [(60 + 8 * i, T + 1, 177) for i in range(2)] + [(118 + 8 * i, T + 1, 177) for i in range(3)] + [(156 + 6 * i, T + 1, 177) for i in range(2)]
                    + [(30 + 10 * i, T + 1, 14) for i in range(2)] + [(64 + 11 * i, T + 1, 14) for i in range(6)] + [(152 + 9 * i, T + 1, 14) for i in range(2)]
                    + [(14, T + 1, z) for z in (30, 48, 78, 96, 114, 148, 162)] + [(177, T + 1, z) for z in (30, 48, 78, 96, 114, 148, 162)]
                    + [(94, T + 1, 176), (98, T + 1, 176), (91, S, 165), (101, S, 165), (91, S, 120), (101, S, 120), (60, S, 100), (130, S, 100), (30, S, 104), (160, S, 104), (82, A + 1, 88), (110, A + 1, 88), (83, A + 13, 81), (109, A + 13, 81),
                       (92, A + 1, 80), (100, A + 1, 80), (152, S, 54), (160, S, 56), (76, S, 132), (116, S, 128), (50, S, 104), (143, S, 104)],
        'vindicator': [(94, S, 160), (98, S, 160), (94, S, 124), (98, S, 124), (86, S + 3, 140), (82, S + 3, 142), (90, A + 1, 88), (102, A + 1, 88), (94, A + 1, 84), (98, A + 1, 84), (86, A + 1, 70), (106, A + 1, 70), (86, A + 1, 62), (106, A + 1, 62),
                       (80, A + 1, 50), (112, A + 1, 50), (36, S, 132), (54, S, 132), (138, S, 132), (156, S, 132), (40, S, 156), (64, S, 156), (128, S, 156), (152, S, 156), (152, S, 40), (160, S, 40), (155, S, 68), (162, S, 69), (58, S, 62), (62, S, 90), (130, S, 90), (96, S, 104)],
        'evoker': [(93, A + 2, 40), (99, A + 2, 40), (96, A + 1, 46), (92, A + 1, 52), (100, A + 1, 52), (116, S, 142), (80, S, 122), (127, D1 + 1, 56)],
        'witch': [(124, D1 + 1, 66), (133, D1 + 1, 52), (128, S, 104), (62, S, 104), (24, S, 156), (168, S, 156), (133, D1 + 1, 66), (106, S, 120)],
        'illusioner': [(M, A + 1, 60), (89, A + 1, 50), (103, A + 1, 50), (112, S, 142)],
        'ravager': [(26, G - 5, 53), (26, G - 5, 62), (26, G - 5, 71), (40, G - 5, 60), (40, G - 5, 68), (138, S, 94)]}
    for k, ps in who.items():
        for x, y, z in ps:
            b = len(c.ents)
            up = k == 'pillager' and y > G + 9
            c.who(x, y, z, k, {'NeoForgeData': {'OrorFortArm': ('machine', 'rocket', 'rifle')[m // 2 % 3]}} if up and m % 2 == 0 else None); m += len(c.ents) - b
    return m


def city(only=False):
    c = Place('illager_city', 192, 128, 1150, ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_blackstone_bricks', 'cobbled_deepslate'), ('cobbled_deepslate', 'blackstone', 'polished_blackstone_bricks'), 'polished_blackstone',
              'dark_oak_planks', 'dark_oak_log', 'dark_oak', 'deepslate_brick_stairs', 'deepslate_brick_slab', 'polished_blackstone_brick_wall', 'lantern', 'red', ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_blackstone_bricks', 'cobbled_deepslate'))
    c.spiked = True
    c.roof, c.roof2, c.roofs, c.pane, c.fence, c.stripped, c.weight, c.fire = 'deepslate_tiles', 'cracked_deepslate_tiles', 'deepslate_tile', 'iron_bars', 'dark_oak_fence', 'stripped_dark_oak_log', 'blackstone', 'campfire'
    if only:
        cathedral(c); return c
    ground(c); T = walls(c); cathedral(c); pit(c); foundry(c); town(c); catacombs(c)
    for i in range(24, 168, 2):                                      # stakes and heads on the bank outside
        for x, z in ((i, 7), (7, i), (184, i), (i, 184)):
            if z == 184 and 88 <= x <= 104:
                continue
            c.put(x, S, z, 'dark_oak_fence')
            if i % 4 == 0:
                c.put(x, S + 1, z, 'dark_oak_fence')
            if i % 12 == 0:
                c.put(x, S + 2, z, f'skeleton_skull[rotation={c.r.randint(0, 15)}]', {'id': 'minecraft:skull'})
    for z in list(range(98, 105, 6)) + list(range(120, 170, 12)):
        for x in (89, 103):
            if c.get(x, S, z) is None and c.get(x, S + 1, z) is None:
                c.set(x, S, z, 'polished_blackstone_brick_wall[up=true]'); c.set(x, S + 1, z, 'polished_blackstone_brick_wall[up=true]'); c.set(x, S + 2, z, 'soul_lantern[hanging=false]')
    age(c, {D1, D2}, set(DARK) | {'deepslate_bricks', 'cracked_deepslate_bricks', 'cobbled_deepslate', 'polished_deepslate', 'deepslate_tiles'}, rubble='blackstone')
    m = horde(c, T)
    c.close()
    print('garrison', m, 'guns', c.guns, 'beds', sum('part=foot' in s for s, _ in c.b.values()))
    return c


if __name__ == '__main__' and sys.argv[1] == '--cathedral':          # for the capital's town (towngen.py): its cathedral, in white
    json.dump([[x, y, z, q[0]] for (x, y, z), q in sorted(city(True).b.items()) if q[0] and y >= A and 64 <= x <= 128 and 19 <= z <= 94], open(sys.argv[2], 'w')); sys.exit()
if __name__ == '__main__':
    out = sys.argv[1]
    base = os.path.join(out, 'data', NS)
    print(city().save(os.path.join(base, 'structure', 'royal033', 'illager_city.nbt')))
