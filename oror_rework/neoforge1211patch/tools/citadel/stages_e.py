"""stages_e.py: ten more of the gods' stages built anew (r113): Nortia, Lucifara, Taika, Mary Sue, Savior, Gokuka, Merlinus,
Enkou, Kurma, Teia. See stages_c.py."""
import math
from stage_kit import AIR, W, C, S, stair, slab, lantern, outward, OPP, DIRS
from kit_c import *


def nortia(g):
    """無法遊戯 ノルティア (small, pastel violet and gold; a squeaky hammer, dice, 'red light', tag): 「無法の遊園地」. The fair after
    closing time: a great wheel with its painted cars, a big top striped to its flag, a coaster's track looping over the
    board of squares one plays on, a die as big as a house, and at the way in the light that is always about to be red."""
    g.floor_block = 'minecraft:purple_concrete'
    pal = ('pink', 'light_blue', 'yellow', 'lime', 'magenta', 'orange', 'white')

    def f(x, z, d, a):
        if 13 < d < 17.5:
            return 'white_concrete' if abs((a / 12) % 1 - .5) > .44 else pal[int(a / 12) % 7] + '_concrete'
        return 'gold_block' if abs(d - 13) < .5 or abs(d - 17.8) < .5 else 'purple_concrete' if d < 13 and (x // 2 + z // 2) % 2 else 'pink_terracotta' if d < 13 else 'magenta_terracotta' if (x // 3 + z // 3) % 2 else 'purple_terracotta'
    ground(g, 26, f, 34)
    wx, wy, wz = C, 24, 6                                              # the great wheel
    for z in (wz - 2, wz + 2):
        ringz = [(math.cos(k / 120 * TAU), math.sin(k / 120 * TAU)) for k in range(120)]
        for c, s in ringz:
            g.ball(wx + c * 19, wy + s * 19, z, .5, 'white_concrete' if z < wz else 'pink_concrete'); g.set(wx + c * 14, wy + s * 14, z, 'gold_block')
        for k in range(12):
            t = k / 12 * TAU; g.line((wx, wy, z), (wx + math.cos(t) * 19, wy + math.sin(t) * 19, z), 'white_concrete')
        for s in (-1, 1):
            g.line((wx + s * 9, 1, z), (wx, wy, z), 'purple_concrete', r=.9)
    g.box(wx, wy, wz - 3, wx, wy, wz + 3, 'gold_block')
    for k in range(12):
        t = k / 12 * TAU; x, y = round(wx + math.cos(t) * 19), round(wy + math.sin(t) * 19)
        g.box(x - 1, y - 3, wz - 1, x + 1, y - 1, wz + 1, pal[k % 7] + '_concrete'); g.box(x - 1, y - 2, wz - 1, x + 1, y - 2, wz + 1, 'light_blue_stained_glass'); g.set(x, y, wz, 'gold_block')
    for x, z, d, a in cells(8, 11, 38):                                # the big top
        for y in range(1, 20):
            r = 7.5 if y < 7 else 8.6 * (1 - (y - 7) / 12.5) ** 1.25
            if d <= r and (d > r - 1.2):
                op = y < 5 and (a > 300 or a < 20) and abs((a + 360 - 340) % 360) < 40
                g.set(x, y, z, AIR if op else 'gold_block' if y == 7 else ('magenta_wool' if int(a / 15) % 2 else 'white_wool'))
    g.line((11, 19, 38), (11, 23, 38), 'gold_block'); g.box(12, 22, 38, 14, 23, 38, 'yellow_wool')
    for i in range(700):                                               # the coaster
        t = i / 699; a = 15 + t * 330; r = 23.5
        y = 7 + 6 * math.sin(t * 13) + (9 * math.exp(-((t - .28) / .05) ** 2))
        x, z = pol(a - 90, r)
        if 262 < (a - 90) % 360 < 278 or 80 < (a - 90) % 360 < 100 and y < 9:
            y = max(y, 9)
        for q in (-1, 1):
            g.set(C + (x - C) * (1 + q * .035), y, C + (z - C) * (1 + q * .035), 'red_concrete')
        if i % 9 == 0:
            g.set(x, y, z, 'white_concrete')
        if i % 45 == 0 and not 80 < (a - 90) % 360 < 100:
            for k in range(1, int(y)):
                g.put(x, k, z, 'white_concrete')
    def die(x, y, z, n, c, dot):
        g.box(x, y, z, x + n, y + n, z + n, c)
        m = n // 2
        for u, v in ((1, 1), (n - 1, n - 1), (m, m), (1, n - 1), (n - 1, 1)):
            g.set(x + u, y + v, z + n, dot); g.set(x + n, y + v, z + u, dot); g.set(x, y + v, z + u, dot)
        g.set(x + m, y + n, z + m, dot)
    die(39, 1, 34, 6, 'white_concrete', 'black_concrete'); die(37, 1, 42, 3, 'red_concrete', 'white_concrete'); die(41, 7, 36, 3, 'light_blue_concrete', 'white_concrete')
    for i, (x, z) in enumerate(((10, 20), (44, 24), (16, 47), (41, 48))):     # blocks of a child's letters
        for y, c in enumerate(('red', 'yellow', 'blue')[:1 + i % 3]):
            g.box(x, 1 + y * 3, z, x + 2, 3 + y * 3, z + 2, c + '_concrete'); g.set(x + 1, 2 + y * 3, z + 2, 'white_concrete')
    for y in range(1, 9):                                              # the light
        g.set(C + 7, y, 50, 'gray_concrete')
    g.box(C + 5, 9, 49, C + 9, 21, 51, 'black_concrete')
    for y, c in ((19, 'redstone_block'), (15, 'gray_concrete'), (11, 'gray_concrete')):
        g.box(C + 6, y - 1, 52, C + 8, y + 1, 52, c); g.box(C + 5, y + 2, 53, C + 9, y + 2, 53, 'black_concrete')
    g.line((C - 7, 1, 49), (C - 10, 15, 47), 'yellow_concrete', r=.7); g.box(C - 14, 14, 45, C - 6, 19, 49, 'pink_concrete'); g.box(C - 14, 14, 45, C - 14, 19, 49, 'gold_block'); g.box(C - 6, 14, 45, C - 6, 19, 49, 'gold_block')
    for i in range(9):                                                 # balloons
        x, z = pol(i * 41 + 20, 21); h = 13 + i * 5 % 9
        for y in range(1, h, 1):
            g.put(x, y, z, 'chain[axis=y,waterlogged=false]')
        g.ball(x, h + 1, z, 1.8, pal[i % 7] + '_concrete')


def lucifara(g):
    """失楽堕天 ルシファーラ (dark violet, crimson; black wings, a scythe; the rose garden of illusion): 「薔薇の失楽園」. A cathedral with
    the sky for a roof: the nave's arches standing to their springing, buttresses holding up nothing, the west front whole
    with its rose still lit, two black wings grown over it from behind; briars and red roses in the aisles."""
    g.floor_block = 'minecraft:polished_blackstone'
    dk, tr = ('polished_blackstone_bricks', 'blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks'), 'polished_blackstone'
    ground(g, 26, lambda x, z, d, a: 'crimson_hyphae[axis=y]' if abs(x - C) < 2 and z > 14 else 'gilded_blackstone' if abs(abs(x - C) - 9) < 1 and z % 2 else 'black_concrete' if (x + z) % 2 and abs(x - C) < 9 else 'polished_blackstone' if abs(x - C) < 9 else 'podzol[snowy=false]' if (x * 7 + z * 5) % 9 else 'blackstone', 36)
    for s in (-1, 1):                                                  # the nave
        for i, z in enumerate(range(16, 49, 7)):
            h = (24, 21, 24, 15, 9)[i] + (3 if s > 0 and i in (1, 3) else 0)
            pier(g, C + s * 10, z, 1, h, dk, tr)
            pier(g, C + s * 19, z, 1, max(6, h - 9), dk, tr)
            if h > 14:
                g.curve([(C + s * 19, max(6, h - 9), z), (C + s * 16, h - 1, z), (C + s * 11, h - 2, z)], 'polished_blackstone_bricks', r0=1., r1=.8)
                cone(g, C + s * 19, z, h - 8, 1.2, 6, 'polished_blackstone', None, 1.1)
            if i < 4:                                                  # the arch to the next, broken by the way in
                for k in range(1, 7):
                    y = 13 + math.sqrt(max(0, 1 - ((k - 3.5) / 3.5) ** 2)) * 5
                    if h > 14 and (i < 2 or k < 4):
                        for yy in range(int(y), int(y) + 2 + (i < 2) * 4):
                            g.set(C + s * 10, yy, z + k, M(g, dk)); 
                        if i < 2 and k in (3, 4):
                            for yy in range(int(y) + 3, int(y) + 5):
                                g.set(C + s * 10, yy, z + k, 'red_stained_glass')
    for x in range(C - 15, C + 16):                                    # the front
        for y in range(1, 41):
            gable = 38 - abs(x - C) * 1.55 if abs(x - C) <= 9 else 25 - (abs(x - C) - 9) * .2
            if y > gable:
                continue
            for z in (10, 11, 12):
                dd = math.hypot(x - C, y - 20)
                port = abs(x - C) <= 3 and y < 10 - abs(x - C)
                lan = abs(abs(x - C) - 12) <= 1 and 5 < y < 20 - abs(abs(x - C) - 12) * 2
                st = M(g, dk)
                if port or lan and z == 12:
                    st = AIR if port or z == 12 else st
                if lan and z == 11:
                    st = 'red_stained_glass' if y % 4 else 'purple_stained_glass'
                if dd < 7.6:
                    t = math.degrees(math.atan2(y - 20, x - C)) % 30
                    st = AIR if z == 12 and dd < 6.8 else ('polished_blackstone' if dd > 6.8 or t < 4 or abs(dd - 3.6) < .5 else 'red_stained_glass' if dd > 4 else 'magenta_stained_glass') if z == 11 else ('shroomlight' if z == 10 and dd < 6.8 and (x + y) % 3 == 0 else AIR if z == 10 and dd < 6.8 else st)
                g.set(x, y, z, st)
        if abs(x - C) <= 9:
            g.set(x, int(39 - abs(x - C) * 1.55), 12, 'gilded_blackstone')
    for s in (-1, 1):
        for z in (11,):
            drum(g, C + s * 17, 10, 3, 1, 33, dk, tr, 8, 'red_stained_glass'); cone(g, C + s * 17, 10, 34, 3.8, 15, 'black_concrete', 'polished_blackstone_brick_stairs', 1.1, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        wing(g, C + s * 2, 33, 8, s, 22, 'black_concrete', 'crimson_hyphae[axis=y]', n=9, rise=.62)
    red = ('red_tulip', 'poppy', 'wither_rose', 'rose_bush[half=lower]')
    r = g.rng
    for i in range(230):                                               # the garden
        x, z = r.randint(3, 51), r.randint(15, 50)
        if abs(x - C) > 11 and math.hypot(x - C, z - C) < 25 and g.empty(x, 1, z) and 'podzol' in (g.get(x, 0, z) or ''):
            if i % 5 == 0:
                g.box(x, 1, z, x, 1 + i % 2, z, 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]' if i % 2 else 'dark_oak_leaves[distance=1,persistent=true,waterlogged=false]')
            elif i % 5 == 1:
                g.set(x, 1, z, 'rose_bush[half=lower]'); g.set(x, 2, z, 'rose_bush[half=upper]')
            else:
                g.set(x, 1, z, red[i % 3])
    for s in (-1, 1):
        for i in range(5):                                             # briars up the piers
            z = 16 + i * 7
            g.curve([(C + s * 14, 1, z + 3), (C + s * 13, 8, z + 1), (C + s * 11, 11 - i, z)], 'dark_oak_wood[axis=y]', r0=.7, r1=.4); g.ball(C + s * 12, 8, z + 1, 1.2, 'nether_wart_block', only_empty=True)
    g.set(C, 1, 14, 'gold_block'); g.set(C, 2, 14, 'polished_blackstone_wall'); g.set(C, 3, 14, 'gold_block'); g.set(C, 4, 14, 'cauldron')


def taika(g):
    """超克覇王 辿迦 (quiet; dark crimson; horns; the stamping fist): 「覇王の闘技場」. An arena of three tiers of arches, broken down
    on one side as if something had been thrown through it; the sand cracked in rays from the middle; over the emperor's
    gate the skull of what he beat, its horns across the whole north, crimson awnings above the seats."""
    g.floor_block = 'minecraft:packed_mud'
    cr = [g.rng.uniform(0, 360) for _ in range(11)]
    ground(g, 26, lambda x, z, d, a: 'magma_block' if d > 3 and min(abs((a - c + 180) % 360 - 180) for c in cr) * d < 26 + 3 * math.sin(d * 1.7) and d < 15 else 'mud_bricks' if d > 15.5 else M(g, ('packed_mud', 'packed_mud', 'coarse_dirt', 'smooth_sandstone')), 36)
    st, tr = ('mud_bricks', 'mud_bricks', 'packed_mud', 'mud_bricks'), 'bricks'
    def top(a):                                                        # broken from 20 to 80 degrees
        q = abs((a - 50 + 180) % 360 - 180)
        return 29 if q > 46 else 7 + max(0, q - 12) * .62 + 3 * noise(a, a * .3)
    for x, z, d, a in cells(26):                                       # the seats: a wall to the sand, then up
        if d < 15.5 or 82 < a < 98 or 262 < a < 278:
            continue
        h = 4 if d < 16.5 else 4 + int((d - 16.5) * 1.35)
        h = min(h, int(top(a)))
        for y in range(1, h + 1):
            g.set(x, y, z, tr if y in (1, 4) and d < 16.5 else M(g, st) if y < h else stair('mud_brick_stairs', outward(x - C, z - C)) if int((d - 16.5) * 1.35) != int((d - 17.5) * 1.35) and d > 17 else 'packed_mud')
    for lvl in range(3):
        arcade(g, 25.2, 28, 1 + lvl * 9, 9, st, tr, 1.0, gaps=(6, 7, 20, 21) if lvl < 1 else (20, 21), start=0, key='smooth_quartz')
    for x, z, d, a in cells(27):                                       # what is broken is broken
        if d > 23.8:
            for y in range(int(top(a)) + 1, 36):
                if g.get(x, y, z) not in (None, AIR):
                    g.set(x, y, z, AIR)
    for a in (152, 208, 335):                                          # steps cut up to the seats
        for i in range(4):
            for w in (-3, 0, 3):
                x, z = pol(a + w, 12.6 + i)
                for y in range(1, 2 + i):
                    g.set(x, y, z, 'bricks' if y == 1 + i else 'mud_bricks')
                for y in range(2 + i, 8 + i):
                    g.set(x, y, z, AIR)
    for i in range(40):                                                # and lies about
        a = 50 + g.rng.uniform(-26, 26); x, z = pol(a, g.rng.uniform(13, 21))
        g.box(x, 5 if math.hypot(x - C, z - C) > 16 else 1, z, x + i % 3, 5 + i % 2 if math.hypot(x - C, z - C) > 16 else 1 + i % 2, z + (i // 2) % 2, M(g, st))
    for k in range(28):                                                # awnings of crimson on masts
        a = k * 360 / 28 + 6.4
        if abs((a - 50 + 180) % 360 - 180) < 52 or 255 < a < 285:
            continue
        p, q = pol(a, 25.5), pol(a, 16.5)
        for y in range(28, 34):
            g.set(p[0], y, p[1], 'dark_oak_log[axis=y]')
        for t in range(20):
            u = t / 19
            for w in (-1.3, -.5, .5, 1.3):
                x, z = pol(a + w * 4, 25.5 - 9 * u); g.put(x, 33 - 5 * u - 1.6 * math.sin(u * math.pi), z, 'red_wool' if k % 2 else 'black_wool' if False else 'red_terracotta')
    x0, x1 = C - 6, C + 6                                              # the gate and the skull
    g.box(x0, 1, 1, x1, 20, 6, 'mud_bricks'); g.box(C - 3, 1, 1, C + 3, 9, 6, AIR); g.arch(C - 3, C + 3, 6, 9, 3, tr)
    bn, dr = 'bone_block[axis=y]', 'smooth_quartz'
    for dx in range(-7, 8):
        for dy in range(-7, 8):
            for dz in range(-5, 6):
                if (dx / 6.8) ** 2 + (dy / 6.6) ** 2 + (dz / 5) ** 2 <= 1:
                    g.set(C + dx, 27 + dy, 7 + dz, bn if (dx + dy) % 3 else dr)
    g.box(C - 4, 18, 6, C + 4, 22, 12, bn); g.box(C - 3, 18, 13, C + 3, 21, 13, dr)
    for s in (-1, 1):
        g.ball(C + s * 3, 27, 11, 1.9, 'black_concrete'); g.ball(C + s * 3, 27, 11, .9, 'redstone_block'); g.set(C + s, 23, 12, 'black_concrete')
        g.curve([(C + s * 6, 31, 7), (C + s * 20, 33, 5), (C + s * 27, 44, 8), (C + s * 21, 54, 14)], ('bone_block[axis=y]'), r0=2.6, r1=.5)
        for t in range(-3, 4, 2):
            g.set(C + t, 17, 12, dr); g.set(C + t, 16, 12, 'quartz_pillar[axis=y]') if abs(t) == 3 else None
        cloth(g, C + s * 9, 15.0 // 1, 24, 15, 5, 'red_wool', 'black_wool', 'x', 'gold_block')


def mary_sue(g):
    """覚醒進化 メアリー・スー (honey hair, cream, gold; a crown; the hero's tale, chapter after chapter): 「英雄譚の書架宮」. She stands on the
    open book. Round it the library whose shelves go up out of sight: two walls of books with their galleries and rolling
    ladders, a great window at the end where the story's sun rises, pages turned loose and flying up toward it."""
    g.floor_block = 'minecraft:smooth_quartz'
    g.seal_y = 2
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'dark_oak_planks' if (x // 2) % 2 else 'spruce_planks', 40, square=True)
    for x in range(C - 14, C + 15):                                    # the book
        for z in range(C - 10, C + 13):
            e = x in (C - 14, C + 14) or z in (C - 10, C + 12)
            u = abs(x - C)
            g.set(x, 1, z, 'brown_terracotta' if e and u > 0 else 'gold_block' if e else 'white_concrete' if u else 'red_concrete')
            if not e and u:
                line = z % 2 == 0 and 2 < u < 12 and C - 8 < z < C + 10 and (x * 7 + z * 13) % 11
                g.set(x, 1, z, 'light_gray_concrete' if line and math.hypot(x - C, z - C) > 5 else 'smooth_quartz')
    for z in range(C + 13, C + 22):
        g.set(C, 0, z, 'red_concrete'); g.set(C - 1, 0, z, 'red_concrete'); g.set(C + 1, 0, z, 'red_concrete')
    sh = lambda x, y, z: 'gold_block' if y % 8 == 0 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]' if r.random() < .12 else 'bookshelf'
    for s in (-1, 1):                                                  # the two walls
        for z in range(4, 52):
            bay = (z - 4) % 8
            top = 34 - max(0, z - 26) * .75
            for k in range(3):
                x = C + s * (24 + k)
                for y in range(1, int(top) + 1):
                    p = bay in (0,)
                    g.set(x, y, z, ('dark_oak_log[axis=y]' if p else 'stripped_dark_oak_log[axis=z]' if y % 8 == 0 else sh(x, y, z)) if k < 2 else 'dark_oak_planks')
            if bay == 0 and top > 10:
                for y in range(1, int(top) + 2):
                    g.set(C + s * 23, y, z, 'stripped_dark_oak_log[axis=y]' if y % 8 else 'gold_block')
                g.set(C + s * 23, int(top) + 2, z, 'gold_block'); g.set(C + s * 23, int(top) + 3, z, lantern())
            for y in (8, 16, 24):                                      # galleries
                if y < top - 3:
                    g.set(C + s * 23, y, z, 'spruce_planks'); g.set(C + s * 22, y, z, 'spruce_planks'); g.set(C + s * 21, y, z, 'dark_oak_slab[type=top,waterlogged=false]'); g.set(C + s * 21, y + 1, z, 'dark_oak_fence')
            if z in (15, 32):
                for y in range(1, 26 if z < 30 else 17):
                    g.set(C + s * 23, y, z, S('ladder', facing='west' if s > 0 else 'east', waterlogged='false'))
    for x in range(C - 26, C + 27):                                    # the end wall and its window
        for y in range(1, 41):
            dd = math.hypot(x - C, y - 22)
            top = 40 - max(0, abs(x - C) - 12) * .45
            if y > top:
                continue
            for z in (1, 2, 3):
                if dd < 14.4:
                    t = math.degrees(math.atan2(y - 22, x - C)) % 360
                    s_ = 'gold_block' if dd > 13.4 or abs(dd - 5.4) < .55 or min(t % 22.5, 22.5 - t % 22.5) * dd / 57 < .5 and dd > 5 else ('yellow_stained_glass' if dd < 5 else 'orange_stained_glass' if y < 22 and dd < 10 else 'light_blue_stained_glass' if y > 26 else 'white_stained_glass')
                    g.set(x, y, z, s_ if z == 2 else 'shroomlight' if z == 1 and dd < 4 else AIR)
                else:
                    g.set(x, y, z, 'dark_oak_planks' if z < 3 else 'stripped_dark_oak_log[axis=y]' if abs(x - C) % 8 == 0 else sh(x, y, z))
    for i in range(46):                                                # the loose pages
        t = i / 46; a = t * 900; rr = 5 + 13 * (1 - t)
        x, z = pol(a, rr); y = 15 + t * 26; x, z = x * (1 - t * .3) + C * t * .3, z * (1 - t * .7) + 6 * t * .7
        for u in range(2):
            for v in range(3):
                g.put(x + u, y + v * .5, z + v, 'white_concrete' if v else 'light_gray_concrete')
    for (x, z) in ((C - 17, 16), (C + 17, 16), (C - 17, 36), (C + 17, 36)):   # reading desks
        g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'dark_oak_planks'); g.set(x, 2, z, 'lectern[facing=south,has_book=false,powered=false]'); g.set(x + 1, 2, z - 1, 'candle[candles=3,lit=true,waterlogged=false]')
    g.box(C - 2, 1, 6, C + 2, 2, 9, 'andesite'); g.box(C - 1, 3, 7, C + 1, 3, 8, 'polished_andesite'); blade(g, (C, 3, 7), (.08, 1, 0), 12, 1., 'iron_block', 'white_concrete', 'gold_block', 'brown_terracotta')


def savior(g):
    """救世天主 セイヴァー (white and pale gold; a halo, a staff, the holy shield; healing): 「最後の聖域」. A white court with water
    running from a font under the high altar; behind it the chapel's apse, and folded round the chapel twelve wings, as
    if it had only just come down; the halo over it all; shields between the cypresses for those who need to hide."""
    g.floor_block = 'minecraft:smooth_quartz'
    ground(g, 26, lambda x, z, d, a: 'water' if abs(d - 13) < .7 or abs(x - C) < 1 and 13 < C - z < 17 else 'gold_block' if (abs(x - C) < 1 or abs(z - C) < 1) and d < 11 or abs(d - 11) < .5 else 'quartz_bricks' if d < 12 else 'grass_block[snowy=false]' if d > 15 and min(abs(x - C), abs(z - C)) > 4 else 'smooth_quartz', 40)
    wt, tr = ('smooth_quartz', 'white_concrete', 'quartz_bricks'), 'quartz_bricks'
    hall(g, C - 8, 2, C + 8, 11, 1, 15, wt, 'smooth_quartz', 'light_gray_concrete', 'polished_diorite_stairs', 'z', 'yellow_stained_glass', 4, 'south', 'smooth_quartz', 1.5, 1)
    for y in range(9, 24):                                             # the light in its front
        for x in range(C - 5, C + 6):
            if abs(x - C) <= 4 - max(0, y - 18) and y < 23:
                g.set(x, y, 11, 'gold_block' if x == C or y == 15 else 'yellow_stained_glass' if (x + y) % 2 else 'white_stained_glass'); g.set(x, y, 12, AIR)
    for s in (-1, 1):
        drum(g, C + s * 10, 10, 2, 1, 27, 'smooth_quartz', 'gold_block', 9); cone(g, C + s * 10, 10, 28, 2.6, 12, 'gold_block', None, 1.2, 'end_rod[facing=up,waterlogged=false]')
        for k in range(6):                                             # twelve wings
            a = 78 - k * 25
            x, y = C + s * (9 + k * .6), 17 - k * 2.4
            L = 24 - abs(k - 1.5) * 2.4
            for n in range(5):
                t = math.radians(a - n * 3.2)
                q = L * (1 - n * .11)
                g.line((x, y - n * .8, 7 - k * .5), (x + s * math.cos(t) * q, y - n * .8 + math.sin(t) * q, 5 - k * .5), 'white_concrete' if n % 2 == 0 else 'smooth_quartz', r=.95)
            t = math.radians(a); g.line((x, y + 1, 7 - k * .5), (x + s * math.cos(t) * L * .8, y + 1 + math.sin(t) * L * .8, 5 - k * .5), 'gold_block', r=.5)
    ring3(g, (C, 44, 9), 9, 'gold_block', (.25, 0), .9); ring3(g, (C, 44, 9), 11, 'yellow_stained_glass', (.25, 0), .5)
    for i, a in enumerate((20, 50, 130, 160, 200, 340)):               # shields and cypresses
        x, z = pol(a, 18.5); f = outward(x - C, z - C)
        for u in range(-2, 3):
            for y in range(1, 9):
                if abs(u) <= (2 if y > 4 else (y - 1) * .7):
                    dx, dz = -math.sin(math.radians(a)), math.cos(math.radians(a))
                    g.set(x + dx * u, y, z + dz * u, 'gold_block' if u == 0 or y == 6 or abs(u) == 2 else 'white_concrete')
        for q in (-9, 9):
            px, pz = pol(a + q, 22); h = 11
            for y in range(1, h):
                g.ball(px, y, pz, .5 if y in (1, h - 1) else 1.1, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]', only_empty=True)
    g.box(C - 3, 1, 15, C + 3, 1, 17, 'quartz_bricks'); g.box(C - 2, 2, 15, C + 2, 2, 16, 'smooth_quartz'); g.set(C, 3, 15, 'gold_block')
    for a in (35, 145):
        x, z = pol(a, 13); g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'smooth_quartz'); robed(g, x, 2, z, 8, 'smooth_quartz', 'smooth_quartz', 'gold_block', 'pray', -1)


def gokuka(g):
    """外業呪禍 獄華 (dark violet; horns, claws; poison and curses, the black flower that opens): 「呪花の門」. The bog where the flower
    grows: black water and boards over it, a file of rotten torii to the seal, a shrine half sunk, dead willows hung with
    slips of paper, and out of the north the flower itself, open, as wide as the shrine's whole ground, breathing."""
    g.floor_block = 'minecraft:blackstone'
    r = g.rng

    def f(x, z, d, a):
        if abs(x - C) <= 2 and z > C + 5 or d < 7:
            return 'dark_oak_planks' if d >= 7 else 'blackstone' if (x + z) % 3 else 'gilded_blackstone'
        return 'water' if noise(x * .8, z * .8, 5) > .12 and d < 24 and d > 8.5 and z > 13 else M(g, ('mud', 'podzol[snowy=false]', 'soul_soil', 'moss_block'))
    ground(g, 26, f, 36)
    for i, z in enumerate((50, 46, 42, 38)):                           # the torii
        h = 10 + i; tilt = (-.06, .08, -.03, .05)[i]
        for s in (-1, 1):
            g.line((C + s * 5, 0, z), (C + s * 4.4 + tilt * h, h, z), 'crimson_hyphae[axis=y]' if (i + s) % 3 else 'dark_oak_wood[axis=y]', r=.9)
        g.line((C - 7 + tilt * h, h + 1.4, z), (C + tilt * h, h + .6, z), 'polished_blackstone', r=.8); g.line((C + tilt * h, h + .6, z), (C + 7 + tilt * h, h + 1.4, z), 'polished_blackstone', r=.8)
        g.line((C - 5 + tilt * h, h - 2, z), (C + 5 + tilt * h, h - 2, z), 'crimson_hyphae[axis=x]')
        for x in range(C - 3, C + 4, 2):
            g.set(x, h - 3, z, 'white_wool'); g.set(x, h - 4, z, 'white_wool') if x % 4 else None
    fx, fz = C, 9                                                      # the flower
    g.curve([(fx, 0, fz - 5), (fx - 3, 8, fz - 4), (fx + 2, 15, fz - 3), (fx, 22, fz)], 'warped_hyphae[axis=y]', r0=3.2, r1=2.)
    cy = 25
    for lay, (n, L, up, wd, m) in enumerate(((9, 19, .22, 3.6, 'black_concrete'), (8, 14, .55, 3.0, 'purple_concrete'), (7, 9, 1.0, 2.4, 'magenta_concrete'))):
        for k in range(n):
            a = k / n * TAU + lay * .35
            for i in range(int(L * 3)):
                t = i / (L * 3)
                w = wd * math.sin(math.pi * min(1, .12 + t * .95)) ** .7
                px, pz = fx + math.cos(a) * L * t, fz + math.sin(a) * L * t * .92
                py = cy + math.sin(t * math.pi * .62) * L * up - (t ** 3) * 3 * (lay == 0)
                q = -w
                while q <= w:
                    g.set(px - math.sin(a) * q, py + abs(q) * .22, pz + math.cos(a) * q, 'purple_terracotta' if abs(q) < .5 else m if abs(q) < w - .8 else ('purple_concrete', 'magenta_concrete', 'pink_terracotta')[lay]); q += .55
    g.sphere(fx, cy + 2, fz, 3, 'shroomlight'); g.sphere(fx, cy + 2, fz, 3.4, 'purple_stained_glass', shell=.7)
    for k in range(10):
        a = k * .63; g.curve([(fx, cy + 3, fz), (fx + math.cos(a) * 3, cy + 9, fz + math.sin(a) * 3), (fx + math.cos(a) * 6, cy + 11, fz + math.sin(a) * 6)], 'magenta_stained_glass', r0=.5, r1=.5); g.ball(fx + math.cos(a) * 6, cy + 11, fz + math.sin(a) * 6, .9, 'shroomlight')
    for s in (-1, 1):                                                  # its leaves, roots over the ground
        for k in range(3):
            g.curve([(fx, 3 + k * 5, fz - 3), (fx + s * 9, 12 + k * 5, fz - 2), (fx + s * (17 + k), 7 + k * 5, fz + 3)], 'dark_prismarine' if k % 2 else 'warped_wart_block', r0=1.6, r1=.5)
        for k in range(4):
            g.curve([(fx, 1, fz), (fx + s * (6 + k * 2), 2, fz + 5 + k * 3), (fx + s * (13 + k * 3), 0, fz + 9 + k * 7)], 'warped_hyphae[axis=y]', r0=1.3, r1=.4)
    hall(g, 5, 26, 13, 34, 0, 5, ('dark_oak_planks', 'spruce_planks'), 'dark_oak_log[axis=y]', 'deepslate_tiles', 'deepslate_tile_stairs', 'z', 'purple_stained_glass', 4, 'east', 'dark_oak_planks', .8, 2)
    for (x, z, h) in ((44, 22, 13), (46, 40, 15), (12, 44, 12)):       # the willows
        bigtree(g, x, 1, z, h, 'dark_oak_wood[axis=y]', None, 7, 6, 1.6, k=x)
        for i in range(16):
            a = i * .4; px, pz = x + math.cos(a) * (3 + i % 4), z + math.sin(a) * (3 + i % 4)
            for y in range(h - 5 - i % 3, h):
                g.put(px, y, pz, 'warped_wart_block' if i % 4 else 'white_wool' if y == h - 5 - i % 3 else 'chain[axis=y,waterlogged=false]')
    for i in range(150):
        x, z = r.randint(3, 51), r.randint(15, 51)
        if g.empty(x, 1, z) and any(k in (g.get(x, 0, z) or '') for k in ('podzol', 'moss', 'mud')) and math.hypot(x - C, z - C) > 7:
            g.set(x, 1, z, ('red_tulip', 'wither_rose', 'allium', 'dead_bush', 'crimson_roots', 'poppy')[i % 6]) if i % 6 != 3 else None
    for (x, z) in ((C - 5, 36), (C + 5, 36), (C - 5, 44), (C + 5, 44)):
        g.set(x, 1, z, 'polished_blackstone'); g.set(x, 2, z, 'polished_blackstone_wall'); g.set(x, 3, z, 'soul_soil'); g.set(x, 4, z, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def merlinus(g):
    """魔導深淵 メルリヌス (small; deep violet, lilac; a staff; reflected spells, many-layered circles): 「深淵の魔導塔」. The tower goes
    up crooked, each storey turned a little on the one below and wider than it should be, a violet hat on every turret,
    windows lit at all hours; books and stones drift round it, and from its foot the great circle spreads over the yard."""
    g.floor_block = 'minecraft:polished_deepslate'
    star = [pol(270 + k * 144, 13) for k in range(6)]

    def f(x, z, d, a):
        if any(abs((q[0] - p[0]) * (p[1] - z) - (p[0] - x) * (q[1] - p[1])) / math.dist(p, q) < .6 for p, q in zip(star, star[1:])) and d < 13.4:
            return 'amethyst_block'
        if abs(d - 13.4) < .6 or abs(d - 17.5) < .5:
            return 'purple_concrete'
        if 14 < d < 17:
            return 'amethyst_block' if (int(a / 5) * 7) % 5 < 2 and 14.7 < d < 16.3 else 'obsidian'
        return 'polished_deepslate' if d < 17 else M(g, ('deepslate_tiles', 'deepslate_bricks', 'cobbled_deepslate'))
    ground(g, 26, f, 40)
    bd, tr = ('deepslate_bricks', 'deepslate_tiles', 'cobbled_deepslate', 'deepslate_bricks'), 'polished_deepslate'
    x, z = C, 10
    levels = [(1, 13, 7, 0, 0), (13, 23, 5.4, 1, 0), (23, 32, 6.4, -1, 1), (32, 41, 4.6, 1, 0), (41, 48, 5.2, 0, 1)]
    for i, (y0, y1, r, ox, oz) in enumerate(levels):
        x += ox; z += oz
        drum(g, x, z, r, y0, y1, bd, tr, 11, None, door=90 if i == 0 else None, foot=i == 0)
        for k in range(6):
            a = k * 60 + i * 25
            for y in range(y0 + 4, y0 + 7):
                p = pol(a, r, x, z); g.set(*[round(v) for v in (p[0], y, p[1])], 'yellow_stained_glass' if y < y0 + 6 else 'purple_stained_glass')
        if i in (1, 2, 3):                                             # a turret on its shoulder
            a = (160, 20, 230)[i - 1]; p = pol(a, r + 2.4, x, z)
            for y in range(y0 - 2, y0 + 1):
                g.cyl(p[0], p[1], y - y0 + 3, y, y, tr)
            drum(g, round(p[0]), round(p[1]), 3, y0 + 1, y0 + 8, bd, tr, 9, 'yellow_stained_glass', foot=False); cone(g, round(p[0]), round(p[1]), y0 + 9, 3.6, 9, 'purple_concrete', None, 1.35, 'end_rod[facing=up,waterlogged=false]')
    for i in range(15):                                                # the hat, bent at the top
        t = i / 14; g.cyl(x + t * t * 3, z + t * 1.5, 7.4 * (1 - t) ** 1.25 + .2, 49 + i, 49 + i, 'purple_concrete' if i % 5 else 'magenta_terracotta' if i else 'amethyst_block')
    for q in range(1, 13):                                             # the ground room: books, a pot, a stair of shelves
        for a in (150, 180, 210, 240, 300, 330, 0, 30):
            if q < 6:
                p = pol(a, 5.4, C, 10); g.set(p[0], q, p[1], 'bookshelf')
    g.set(C, 1, 8, 'enchanting_table'); g.set(C + 2, 1, 8, 'cauldron'); g.set(C - 2, 1, 8, 'lectern[facing=south,has_book=false,powered=false]')
    c = (C, 30, 10)                                                    # what drifts round it
    for i in range(30):
        a = i * 37; rr = 12 + (i * 5) % 6; y = 8 + (i * 17) % 44
        p = pol(a, rr, C, 12)
        if i % 3 == 0:
            g.box(p[0], y, p[1], p[0] + 1, y, p[1] + 1, 'bookshelf')
        elif i % 3 == 1:
            g.ball(p[0], y, p[1], 1. + (i % 4) * .3, ('deepslate_tiles', 'amethyst_block')[i % 2])
        else:
            g.ball(p[0], y, p[1], 1.2, 'purple_stained_glass'); g.set(p[0], y, p[1], 'sea_lantern')
    ring3(g, (C, 21, C), 12, 'purple_stained_glass', (.1, 0), .5, 'amethyst_block'); ring3(g, (C, 25, C), 8, 'magenta_stained_glass', (.1, 0), .5, 'amethyst_block'); ring3(g, (C, 29, C), 4, 'purple_stained_glass', (.1, 0), .5)
    for k in range(5):                                                 # standing stones at the star's points
        p = pol(270 + k * 72, 19)
        if k == 0:
            continue
        for y in range(1, 9 + k % 3 * 2):
            g.box(p[0] - 1, y, p[1] - (y < 6), p[0] + 1 - (y > 7), y, p[1] + (y < 7), M(g, ('deepslate', 'cobbled_deepslate', 'polished_deepslate')))
        g.box(p[0], 4, p[1] - 1, p[0], 6, p[1] + 1, 'amethyst_block')


def enkou(g):
    """災極海獣 淵煌 (abyssal navy, glowing cyan; fins, horns, teeth; the trident, whirlpools): 「深淵の海獣窟」, on the deep sea floor.
    One goes in at the jaws. The ribs of the leviathan stand round the floor like a nave, its spine over them; the skull
    of it, horned and toothed, is the gate at the south, its eyes lit; at the north the trident stands in a reef of black
    glass, and vents breathe light out of the dark."""
    g.floor_block = 'minecraft:dark_prismarine'
    ground(g, 26, lambda x, z, d, a: 'sea_lantern' if (x * 5 + z * 11) % 37 == 0 and d > 6 else 'dark_prismarine' if noise(x, z, 2) > .1 else M(g, ('deepslate', 'cobbled_deepslate', 'prismarine_bricks', 'black_concrete')), 34)
    bn = ('bone_block[axis=y]', 'bone_block[axis=y]', 'smooth_quartz')
    for i, z in enumerate(range(8, 44, 5)):                            # the ribs and the spine
        for s in (-1, 1):
            h = 25 - abs(z - 24) * .25
            g.curve([(C, h + 3, z), (C + s * 15, h + 3, z), (C + s * 24, h * .7, z + 1), (C + s * 22, 0, z + 2)], 'bone_block[axis=y]', r0=1.5, r1=.8)
        g.ball(C, 28 - abs(z - 24) * .25, z, 2.4, 'smooth_quartz'); g.line((C, 30, z), (C, 34 - abs(z - 24) * .1, z - 2), 'bone_block[axis=y]', r=.8)
    g.curve([(C, 27, 6), (C, 29, 24), (C, 24, 44)], 'bone_block[axis=z]', r0=1.6, r1=1.6)
    for dx in range(-11, 12):                                          # the skull
        for dy in range(-8, 9):
            for dz in range(-9, 10):
                q = (dx / 10.6) ** 2 + (dy / (7.6 if dy > 0 else 6)) ** 2 + (dz / 8.6) ** 2
                if q > 1 or q < .52 and dy < 2:
                    continue
                if dy < 1 and abs(dx) < 7:
                    continue
                g.set(C + dx, 14 + dy, 46 + dz * .8, M(g, bn))
    for s in (-1, 1):
        g.ball(C + s * 6, 17, 51, 2.3, 'black_concrete'); g.ball(C + s * 6, 17, 52, 1.2, 'sea_lantern')
        g.curve([(C + s * 8, 19, 45), (C + s * 20, 25, 44), (C + s * 24, 36, 36)], 'black_concrete', r0=2., r1=.4)
        g.curve([(C + s * 9, 10, 44), (C + s * 10, 2, 46), (C + s * 7, 1, 52)], 'bone_block[axis=y]', r0=1.8, r1=.9)
        for k in range(5):
            x = C + s * (1 + k * 1.6); g.line((x, 12, 52 - k), (x, 7 - (k in (1, 3)) * 2, 52 - k), 'smooth_quartz', r=.4)
            g.line((C + s * (8.5 - k * .3), 1, 46 + k * 1.4), (C + s * (8 - k * .3), 4 + k % 2, 46 + k * 1.4), 'smooth_quartz', r=.4)
    for k in range(9):                                                 # the reef and the trident
        a = k * 40; x, z = C + math.cos(a) * 6, 8 + math.sin(a) * 4
        g.line((x, 0, z), (x + math.cos(a) * 3, 5 + k % 4 * 2, z + math.sin(a) * 2), 'obsidian' if k % 3 else 'crying_obsidian', r=1.1)
    g.line((C, 1, 8), (C, 40, 7), 'dark_prismarine', r=1.1)
    for y in (12, 20, 28):
        g.cyl(C, 7, 2, y, y, 'gold_block')
    g.line((C - 7, 41, 7), (C + 7, 41, 7), 'prismarine_bricks', r=1.2)
    for x, h in ((-7, 53), (0, 58), (7, 53)):
        g.line((C + x, 41, 7), (C + x, h, 7), 'prismarine_bricks', r=1.); g.line((C + x, h - 5, 7), (C + x, h + 2, 7), 'sea_lantern', r=.4); g.ball(C + x, h - 4, 7, 1.7, 'prismarine_bricks')
    for i, a in enumerate((165, 200, 340, 15, 130, 50)):               # vents, coral
        x, z = pol(a, 18)
        cone(g, round(x), round(z), 1, 2.6, 5 + i % 3, 'magma_block' if i % 2 else ('blackstone', 'basalt[axis=y]'), None, .8); g.set(x, 7 + i % 3, z, 'sea_lantern')
        for k in range(3):
            p = pol(a + 9 + k * 4, 21 - k); g.line((p[0], 0, p[1]), (p[0], 2 + (i + k) % 4, p[1]), ('tube_coral_block', 'dead_brain_coral_block', 'bubble_coral_block')[k])


def kurma(g):
    """嶺脈地龍 クールマ (a turtle guardian; moss greens; mountains on its back; earthquakes): 「大地の甲羅山」. The turtle has been asleep
    so long that it is the country. One comes up between its forefeet, past the head with its beard of vines, on to the
    shell: plates like terraces, five peaks with snow on them round its rim, pines, a spring falling down one flank, and
    the seal in the level hollow at the top."""
    g.floor_block = 'minecraft:mossy_stone_bricks'
    g.seal_y = 9
    ground(g, 26, lambda x, z, d, a: 'grass_block[snowy=false]' if noise(x, z) > -.1 else 'moss_block', 44)
    st = ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone')
    for x, z, d, a in cells(23):                                       # the shell
        h = int(round(8.2 * math.sqrt(max(0, 1 - (max(0, d - 11) / 12.5) ** 2))))
        for y in range(1, h + 1):
            k = (a + (7 if d > 16 else 0)) % 40
            seam = min(k, 40 - k) * d / 57 < .8 and d > 9 or abs(d - 16.2) < .5 or abs(d - 9.2) < .5
            g.set(x, y, z, 'deepslate_tiles' if seam else ('mossy_stone_bricks' if d < 9 else 'moss_block' if noise(x * 2, z * 2) > 0 else 'green_terracotta') if y == h else M(g, st))
        if d > 21 and h < 3:
            for y in range(1, 3):
                g.set(x, y, z, 'smooth_sandstone')
    for i, a in enumerate((206, 243, 297, 334, 270)):                  # the peaks
        x, z = pol(a, 17.5 if i < 4 else 19); H = (17, 24, 27, 19, 36)[i]
        for px, pz, d, _ in cells(6 if i < 4 else 8, x, z):
            R = 6 if i < 4 else 8
            if math.hypot(px - C, pz - C) < 8:
                continue
            t = H * max(0, 1 - d / (R + .6)) ** 1.15 * (1 + .25 * noise(px * 2, pz * 2, i)) + 3
            for y in range(4, 5 + int(t)):
                g.set(px, y, pz, 'snow_block' if y > 5 + H * .52 + noise(px * 3, pz * 3) * 2 else 'moss_block' if y > t + 3 and t < H * .4 else M(g, ('stone', 'andesite', 'stone', 'tuff')))
    for i, (a, r) in enumerate(((20, 19), (40, 20), (140, 19), (158, 20), (60, 21), (122, 21), (180, 18), (0, 18))):   # pines
        x, z = pol(a, r); y0 = next((y for y in range(12, 0, -1) if not g.empty(x, y, z)), 1) + 1
        for y in range(y0, y0 + 9):
            g.set(x, y, z, 'spruce_log[axis=y]')
        for y in range(y0 + 2, y0 + 11):
            R = (y0 + 11 - y) * .32 + ((y - y0) % 3 == 2) * .8
            for px, pz, d, _ in cells(R, round(x), round(z)):
                g.put(px, y, pz, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]')
    hz = 47                                                            # head, feet, tail
    for dx in range(-6, 7):
        for dy in range(-5, 6):
            for dz in range(-6, 7):
                if (dx / 5.4) ** 2 + (dy / 4.6) ** 2 + (dz / 5.8) ** 2 <= 1:
                    g.set(C + 15 + dx * .8, 6 + dy, 45 + dz, 'moss_block' if dy > 2 else M(g, ('green_terracotta', 'mossy_cobblestone', 'green_terracotta')))
    g.curve([(C + 11, 4, C + 13), (C + 14, 5, 42)], 'green_terracotta', r0=3., r1=3.)
    for s in (-1, 1):
        g.ball(C + 15 + s * 4, 7, 48, 1., 'yellow_concrete'); g.set(C + 15 + s * 5, 7, 48, 'black_concrete')
    g.box(C + 12, 4, 51, C + 18, 4, 51, 'deepslate_tiles')
    for i in range(7):
        g.box(C + 12 + i, 1, 50, C + 12 + i, 3 - i % 2, 50, 'moss_block')
    for (a, r) in ((130, 23), (50, 22.5), (215, 23), (325, 23)):
        x, z = pol(a, r)
        if a == 50:
            x -= 0
        g.sphere(x, 2, z, 3.6, 'green_terracotta', squash=.8)
        for q in (-1, 0, 1):
            p = pol(a + q * 5, r + 3); g.ball(p[0], 1, p[1], .8, 'smooth_quartz')
    for i in range(11):                                                # the way up: a stair to the south
        z = C + 23 - i
        for x in range(C - 2, C + 3):
            h = min(8, i)
            for y in range(1, h + 1):
                g.set(x, y, z, 'mossy_stone_bricks')
            g.set(x, h + 1, z, stair('mossy_stone_brick_stairs', 'north')) if i < 8 else None
            for y in range(h + 2, h + 7):
                g.set(x, y, z, AIR)
    x, z = pol(180, 21)
    for y in range(1, 12):                                             # the spring
        for q in range(-1, 2):
            g.set(9 - (10 - y) * .35, y, C + q, 'light_blue_stained_glass' if (y + q) % 3 else 'white_stained_glass')
    for a in range(0, 360, 45):
        if a != 90:
            px, pz = pol(a, 10.5); g.box(px, 9, pz, px, 11, pz, 'mossy_stone_brick_wall' if False else 'mossy_stone_bricks'); g.set(px, 12, pz, lantern())


def teia(g):
    """光越天龍 テイア (a playful dragon; pale blue and light; wings, horns; the light bow): 「天の光翔台」. A perch in the sky: a
    slender mast with the round terrace on its head, wings of white stone and glass spread from it on either hand as wide
    as the place allows, the bow of light bent behind it with its string drawn, arrows of light passing; a stair winds
    up between clouds."""
    g.floor_block = 'minecraft:smooth_quartz'
    g.seal_y = 13
    ground(g, 26, lambda x, z, d, a: 'smooth_quartz' if d < 25 and int(d) % 4 else 'light_blue_concrete' if d < 25 else 'quartz_bricks', 46)
    for y in range(1, 12):                                             # the mast and its fan of ribs
        t = y / 11
        g.cyl(C, C, 4.5 - 1.5 * math.sin(t * math.pi) + (t ** 4) * 7, y, y, 'smooth_quartz' if y % 4 else 'light_blue_concrete')
    for k in range(12):
        p, q = pol(k * 30, 3.5), pol(k * 30, 12.5); g.curve([(p[0], 2, p[1]), (p[0], 9, p[1]), (q[0], 11, q[1])], 'quartz_bricks', r0=.8, r1=.8)
    for x, z, d, a in cells(13.4):
        g.set(x, 12, z, 'light_blue_concrete' if d > 12.6 else 'sea_lantern' if abs(d - 9.5) < .5 and int(a) % 30 < 7 else 'white_concrete' if abs(d - 9.5) < .5 else 'quartz_bricks' if (int(a / 15) + int(d / 3)) % 2 else 'smooth_quartz')
    rail(g, 13.4, 13, 'diorite_wall', 'smooth_quartz', 30, gaps=((78, 102),))
    for s in (-1, 1):                                                  # the wings
        for k in range(11):
            t = k / 10
            a = math.radians(-28 + 62 * t)
            L = 13.5 - 3.2 * t
            bx, bz = C + s * 12, C + 3 - k * 1.1
            for i in range(int(L * 2.5)):
                u = i / (L * 2.5)
                x = bx + s * math.cos(a) * L * u; z = bz - math.sin(a) * L * u; y = 12 + 9 * u ** 1.4 * (.6 + .5 * t) + t * 3
                g.ball(x, y, z, .95 if u < .7 else .6, ('white_concrete', 'smooth_quartz', 'light_blue_concrete')[k % 3] if u < .72 else 'light_blue_stained_glass')
        g.curve([(C + s * 11, 13, C + 4), (C + s * 18, 20, C - 5), (C + s * 25, 30, C - 14)], 'gold_block', r0=1.1, r1=.5)
    for i in range(400):                                               # the bow and its string
        t = i / 399; y = 16 + t * 44
        g.ball(C + math.sin(t * math.pi) * 0, y, 9 - math.sin(t * math.pi) * 7 + (3 * math.cos((t - .5) * TAU * 1.5) if t < .12 or t > .88 else 0), 1.0 if .1 < t < .9 else .6, 'gold_block' if .44 < t < .56 or t < .03 or t > .97 else 'light_blue_concrete' if i % 40 < 30 else 'sea_lantern')
    g.line((C, 16, 9), (C, 38, 17), 'white_stained_glass'); g.line((C, 38, 17), (C, 60, 9), 'white_stained_glass')
    g.line((C, 38, 18), (C, 38, 0), 'light_blue_stained_glass', r=.5); g.ball(C, 38, 1, 1.2, 'sea_lantern')
    for i in range(6):                                                 # arrows passing
        a = 20 + i * 53; p, q = pol(a, 25), pol(a + 150, 25); y = 30 + i * 4 % 17
        m = .35
        g.line((p[0], y, p[1]), (p[0] + (q[0] - p[0]) * m, y + 3, p[1] + (q[1] - p[1]) * m), 'light_blue_stained_glass'); g.ball(p[0] + (q[0] - p[0]) * m, y + 3, p[1] + (q[1] - p[1]) * m, .9, 'sea_lantern')
    for i in range(48):                                                # the stair round the mast
        a = 90 + 360 * 1.0 * (i / 47) - 360
        y = 1 + i * 11 / 47
        for rr in (14.6, 15.6, 16.6, 17.4):
            x, z = pol(a, rr); g.set(x, y, z, 'smooth_quartz'); 
            for k in range(1, 5):
                if not g.empty(x, y + k, z) and rr < 17:
                    g.set(x, y + k, z, AIR)
        x, z = pol(a, 18); g.set(x, y + 1, z, 'diorite_wall') if i % 2 else g.set(x, y, z, 'light_blue_concrete')
    for x in range(C - 2, C + 3):
        for z in range(C + 12, C + 18):
            g.set(x, 12, z, 'smooth_quartz')
            for y in range(13, 17):
                g.set(x, y, z, AIR)
    for i in range(7):                                                 # clouds
        x, z = pol(i * 52 + 15, 21); y = 3 + i % 3 * 2
        for k in range(4):
            g.sphere(x + math.cos(k * 2) * 2, y + k % 2, z + math.sin(k * 2) * 2, 2.2, 'white_wool', squash=.6)
