"""stages_d.py: ten of the gods' stages built anew (r113): Kokuhaku, Riha, Tenki, Chaos, Berit, Elseria, Valeria, Huang
Linghua, Mels, Hephaistos. See stages_c.py."""
import math
from stage_kit import AIR, W, C, S, stair, slab, lantern, outward, OPP, DIRS
from kit_c import *


def kokuhaku(g):
    """剣神 炬珀 (quiet; white hair, pale blue; horns, tail, a sword): 「白銀の剣界」. A white garden raked in ripples round the
    duelling square. North, on a low hall, the sword of the place, as high as a tower, driven down through its roof; about
    it a wood of blades, each leaning its own way; two crossed for the gate; cuts of light left hanging in the air."""
    g.floor_block = 'minecraft:polished_diorite'

    def f(x, z, d, a):
        if max(abs(x - C), abs(z - C)) <= 8:
            return 'light_blue_terracotta' if max(abs(x - C), abs(z - C)) == 8 else 'polished_diorite' if (x + z) % 2 else 'smooth_quartz'
        return 'quartz_bricks' if d > 25 else 'smooth_quartz' if int(d) % 3 == 0 else 'calcite'
    ground(g, 26, f, 30)
    rail(g, 26, 1, 'diorite_wall', 'polished_diorite', 15, gaps=((80, 100),))
    hall(g, C - 11, 4, C + 11, 13, 1, 6, 'white_concrete', 'dark_oak_log[axis=y]', 'deepslate_tiles', 'deepslate_tile_stairs', 'x', 'white_stained_glass', 4, 'south', 'spruce_planks', .62, 2)
    for x in range(C - 9, C + 10, 6):
        g.set(x, 5, 9, lantern('soul_lantern', True)); g.set(x, 6, 9, 'chain[axis=y,waterlogged=false]')
    for x in (C - 8, C - 5, C + 5, C + 8):                            # swords on their racks along the back
        g.set(x, 1, 5, 'dark_oak_planks'); g.line((x, 2, 5), (x, 4, 5), 'iron_bars')
    blade(g, (C, 1, 8), (0, 1, 0), 58, 3.2, 'white_concrete', 'light_blue_stained_glass', 'light_blue_terracotta', 'stripped_dark_oak_log[axis=y]', gw=8, core='iron_block')
    for s in (-1, 1):                                                  # the gate of two
        blade(g, (C + s * 7, 1, 49), (-s * .42, 1, 0), 22, 1.3, 'iron_block', 'white_concrete', 'light_blue_terracotta')
    r = g.rng
    for i in range(26):                                                # the wood of blades
        a = r.choice((r.uniform(-62, 58), r.uniform(122, 242)))
        d = r.uniform(12.5, 24)
        x, z = pol(a, d)
        L = r.uniform(8, 12) if d < 16 else r.uniform(11, 22)
        ln = (r.uniform(-.16, .16), 1, r.uniform(-.16, .16))
        blade(g, (round(x), 0, round(z)), ln, L, .1 if L < 13 else .5, 'iron_block' if i % 3 else 'white_concrete', 'light_gray_concrete' if i % 2 else 'white_concrete', ('light_blue_terracotta', 'gray_concrete', 'gold_block')[i % 3], flat=(1, 0) if i % 2 else (0, 1), gw=1.0 if L < 16 else 2.0)
        for q in range(3):
            g.put(x + r.randint(-1, 1), 1, z + r.randint(-1, 1), 'polished_diorite_slab[type=bottom,waterlogged=false]')
    for i, (a, b, c) in enumerate((((4, 22, 40), (30, 30, 12), .3), ((50, 18, 44), (20, 34, 26), .3), ((8, 17, 14), (47, 25, 30), .3))):
        for k in range(120):                                           # the cuts
            t = k / 119
            y = a[1] + (b[1] - a[1]) * t + math.sin(t * math.pi) * 3
            g.put(a[0] + (b[0] - a[0]) * t, y, a[2] + (b[2] - a[2]) * t, 'light_blue_stained_glass' if .15 < t < .85 else 'white_stained_glass')
    for (x, z) in ((7, 38), (47, 38)):                                 # two pines under snow
        bigtree(g, x, 1, z, 9, 'dark_oak_wood[axis=y]', ('snow_block', 'snow_block', 'spruce_leaves[distance=1,persistent=true,waterlogged=false]'), 5, 4, .9, .4, 2.4, k=x, lean=(2 if x < C else -2, 0), roots=3)


def riha(g):
    """天冠詠者 理覇 (white and gold; a halo; words of power): 「天冠の詠唱座」. A round theatre of white stone, its seats in five
    rises under a gallery of arches, the crown of light turning over the stage; behind it the castle of light of her
    legend, nine spires of glass and gold climbing to the one in the middle."""
    g.floor_block = 'minecraft:smooth_quartz'
    ground(g, 26, lambda x, z, d, a: 'gold_block' if abs(d - 11) < .5 or abs(d - 6.5) < .5 else 'quartz_bricks' if (int(a / 15) + int(d / 3)) % 2 else 'smooth_quartz', 34)
    for x, z, d, a in cells(26):                                       # the seats, open north and south
        if d >= 14 and not (76 <= a <= 104) and not (222 <= a <= 318):
            n = int((d - 14) / 2)
            for y in range(1, 2 + n):
                g.set(x, y, z, 'smooth_quartz' if y <= n else stair('smooth_quartz_stairs', outward(x - C, z - C)) if (d - 14) % 2 < 1 else 'quartz_bricks')
    arcade(g, 25, 24, 7, 9, 'smooth_quartz', 'quartz_bricks', .9, gaps=(4, 5, 6, 7) and (5, 6, 15, 16, 17, 18, 19, 20), start=0, key='gold_block')
    for k in range(24):
        if k not in (6, 15, 16, 17, 18, 19, 20, 21):
            x, z = pol(k * 15, 25); g.set(x, 17, z, 'gold_block'); g.set(x, 18, z, 'end_rod[facing=up,waterlogged=false]')
    for (x, z, r, h) in ((C, 7, 4, 40), (C - 9, 8, 3, 27), (C + 9, 8, 3, 27), (C - 16, 12, 2, 19), (C + 16, 12, 2, 19), (C - 5, 13, 1, 22), (C + 5, 13, 1, 22), (C - 13, 5, 1, 24), (C + 13, 5, 1, 24)):
        drum(g, x, z, r, 1, h, ('smooth_quartz', 'white_concrete'), 'gold_block' if r == 1 else 'quartz_bricks', 8, 'yellow_stained_glass' if r > 1 else None, door=90 if r == 4 else None)
        for y in range(5, h - 3):
            if r > 1 and y % 8 in (2, 3, 4, 5):
                for a in (45, 135, 225, 315):
                    px, pz = pol(a, r, x, z); g.set(px, y, pz, 'white_stained_glass')
        cone(g, x, z, h + 1, r + .6, r * 3 + 5, 'gold_block' if r < 3 else ('yellow_terracotta', 'gold_block'), None, 1.25, 'end_rod[facing=up,waterlogged=false]')
    for x in range(C - 15, C + 16):                                    # the wall of arches between them
        k = abs(x - C) % 5
        for y in range(1, 13):
            if y == 12 or y == 11 or not (k in (1, 2, 3) and y < (9 if k == 2 else 8)) or False:
                g.put(x, y, 10, 'quartz_bricks' if y > 10 else 'smooth_quartz')
        g.put(x, 13, 10, 'gold_block' if x % 3 == 0 else 'smooth_quartz_slab[type=bottom,waterlogged=false]')
    ring3(g, (C, 23, C), 9, 'gold_block', (.12, 0), 1.0); ring3(g, (C, 23, C), 10.8, 'yellow_stained_glass', (.12, 0), .5)
    ring3(g, (C, 27, C), 6, 'gold_block', (-.5, .35), .5); ring3(g, (C, 30, C), 13, 'white_stained_glass', (.32, -.2), .5, 'gold_block')
    for a in (60, 120, 180, 0):
        x, z = pol(a, 12.5); g.set(x, 1, z, 'quartz_pillar[axis=y]'); g.set(x, 2, z, 'lectern[facing=%s,has_book=false,powered=false]' % OPP[outward(x - C, z - C)])


def tenki(g):
    """唯我万象 天輝 (proud; cream and gold; a crown; 'kneel'): 「王権の玉座殿」. A mount of three terraces up to the hall of one
    seat: the grand stair between kneeling figures, two files of columns with nothing over them but the sky, and at the
    end, under a canopy that is itself a crown, the throne, the sun's rays standing out behind it."""
    g.floor_block = 'minecraft:smooth_quartz'
    g.seal_y = 7
    ground(g, 26, lambda x, z, d, a: 'smooth_sandstone' if (x // 2 + z // 2) % 2 else 'cut_sandstone', 34, square=True)
    for k, (r, y0, y1) in enumerate(((24, 1, 2), (22, 3, 4), (20, 5, 6))):
        for x in range(C - r, C + r + 1):
            for z in range(C - r, C + r + 1):
                m = max(abs(x - C), abs(z - C))
                for y in range(y0, y1 + 1):
                    s = ('smooth_quartz' if (x + z) % 2 else 'polished_diorite') if y == 6 else 'smooth_sandstone'
                    if m == r:
                        s = 'chiseled_sandstone' if y == y0 and (x + z) % 4 == 0 else 'gold_block' if y == y1 and k == 2 else 'cut_sandstone'
                    g.set(x, y, z, s)
    for x in range(C - 20, C + 21):
        for z in (C - 20, C + 20):
            if abs(x - C) > 5 or z < C:
                g.set(x, 7, z, 'gold_block' if (x - C) % 5 == 0 else 'sandstone_wall'); g.set(x, 8, z, 'gold_block') if (x - C) % 5 == 0 else None
        if True:
            for s in (-20, 20):
                g.set(C + s, 7, x, 'gold_block' if (x - C) % 5 == 0 else 'sandstone_wall'); g.set(C + s, 8, x, 'gold_block') if (x - C) % 5 == 0 else None
    for i in range(7):                                                 # the grand stair
        for x in range(C - 5, C + 6):
            z = C + 20 + i
            for y in range(1, 8):
                g.set(x, y, z, AIR if y > 6 - i else 'red_concrete' if abs(x - C) <= 1 and y == 6 - i else 'smooth_quartz')
            if 0 <= 6 - i and abs(x - C) > 1 and i < 7 and 7 - i - 0 >= 1:
                g.set(x, 6 - i + 0, z, stair('smooth_quartz_stairs', 'north')) if 6 - i >= 1 else None
    for s in (-1, 1):
        for i, z in enumerate((48, 52)):
            g.box(C + s * 8 - 1, 1, z - 1, C + s * 8 + 1, 3 if i else 5, z + 1, 'cut_sandstone'); robed(g, C + s * 8, 4 if i else 6, z, 7, 'smooth_sandstone', 'smooth_quartz', 'gold_block', 'pray', -1)
        for z in range(15, 46, 6):                                     # the columns
            x = C + s * 14
            pier(g, x, z, 7, 24, ('smooth_quartz', 'white_terracotta'), 'gold_block', 'gold_block')
            g.box(x - 1, 25, z - 1, x + 1, 25, z + 1, 'smooth_quartz'); robed(g, x, 26, z, 6, 'gold_block', 'gold_block', None, 'out')
            cloth(g, x - s * 2, z, 21, 9, 3, 'red_wool', 'yellow_wool', 'z', 'gold_block')
    for z in range(C - 17, C + 20):                                    # the carpet
        for x in (C - 1, C, C + 1):
            g.set(x, 6, z, 'red_concrete'); 
        g.set(C - 2, 6, z, 'gold_block'); g.set(C + 2, 6, z, 'gold_block')
    for k in range(4):                                                 # the dais
        g.box(C - 9 + k, 7 + k, 7, C + 9 - k, 7 + k, 16 - k * 2, 'smooth_quartz' if k % 2 else 'gold_block')
        for x in range(C - 9 + k, C + 10 - k):
            g.set(x, 7 + k, 17 - k * 2, stair('smooth_quartz_stairs', 'north'))
    g.box(C - 2, 11, 8, C + 2, 11, 10, 'red_concrete'); g.box(C - 3, 11, 7, C + 3, 21, 7, 'gold_block'); g.box(C - 2, 12, 8, C + 2, 19, 8, 'red_concrete')
    for s in (-1, 1):
        g.box(C + s * 3, 11, 8, C + s * 3, 13, 10, 'gold_block'); g.set(C + s * 3, 22, 7, 'gold_block'); g.set(C + s * 3, 23, 7, 'end_rod[facing=up,waterlogged=false]')
        for z in (7, 15):
            pier(g, C + s * 8, z, 9, 25, 'gold_block', 'smooth_quartz', 'smooth_quartz')
    for x, z, d, a in cells(11, C, 11):                                # the crown over it
        for y in range(26, 40):
            q = 10.3 + (y - 26) * .22
            pk = 31 + 8 * abs(math.cos(math.radians(a * 4)))
            if abs(d - 10) < .8 and y <= pk:
                g.set(x, y, z, 'gold_block' if y > 28 or y == 26 else 'red_concrete' if (int(a) // 15) % 2 else 'light_blue_concrete')
        if d < 9.3:
            g.set(x, 26, z, 'smooth_quartz' if d < 8 else 'gold_block')
    for k in range(8):
        x, z = pol(k * 45, 10, C, 11); g.ball(x, 40, z, 1.0, 'gold_block')
    for k in range(17):                                                # the sun's rays
        t = math.radians(k / 16 * 180)
        g.line((C + math.cos(t) * 14, 20 + math.sin(t) * 14, 4), (C + math.cos(t) * (24 if k % 2 else 20), 20 + math.sin(t) * (24 if k % 2 else 20), 3), 'gold_block' if k % 2 else 'yellow_concrete', r=.8)


def chaos(g):
    """万象混沌 カオス (violet and cyan; a core, eyes, tentacles; random change): 「虹核の原胎」. A place that fell in on itself: the
    ground wound into a whirl, pieces of other places caught in it - a tower on its side, a stair to nowhere, a tree root
    up - tentacles standing round, and over it the shell that broke, with the many coloured core looking out."""
    g.floor_block = 'minecraft:crying_obsidian'
    band = ('purple_terracotta', 'warped_nylium', 'obsidian', 'purpur_block', 'dark_prismarine', 'crying_obsidian', 'magenta_terracotta', 'cyan_terracotta')
    ground(g, 26, lambda x, z, d, a: band[int((a / 45 + d * .19) % 8)] if d > 5.5 else 'crying_obsidian' if (x + z) % 2 else 'purple_concrete', 40)
    for i in range(9):                                                 # tentacles
        a = i * 40 + 12
        if 75 < a < 105:
            continue
        x, z = pol(a, 23)
        q = [pol(a + 10, 25), pol(a + 26, 20), pol(a + 44, 13), pol(a + 78, 14)]
        h = 22 + (i * 7) % 9
        pts = [(x, 0, z), (q[0][0], h * .5, q[0][1]), (q[1][0], h * 1.15, q[1][1]), (q[2][0], h * 1.0, q[2][1]), (q[3][0], h * .72, q[3][1])]
        g.curve(pts, ('purple_concrete', 'magenta_concrete', 'purple_terracotta')[i % 3], r0=2.6, r1=.5)
        n = 40
        for k in range(4, n):                                          # suckers down the inside, a lit tip
            t = k / n; w = list(pts)
            while len(w) > 1:
                w = [tuple(u + (v - u) * t for u, v in zip(w[j], w[j + 1])) for j in range(len(w) - 1)]
            px, py, pz = w[0]; rr = 2.6 + (.5 - 2.6) * t
            dx, dz = C - px, C - pz; m = math.hypot(dx, dz) or 1
            if k % 2:
                g.set(px + dx / m * rr, py - rr * .3, pz + dz / m * rr, 'cyan_concrete' if k < 34 else 'sea_lantern')
    for dx in range(-12, 13):                                          # the shell, broken open below and before; the core
        for dy in range(-12, 13):
            for dz in range(-12, 13):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                x, y, z = C + dx, 36 + dy, C - 4 + dz
                if 10 < d <= 11.4 and not (dy < -4 + noise(dx * 2, dz * 2) * 4) and not (dz > 3 + noise(dx * 2, dy * 2, 2) * 5 and abs(dx) < 9):
                    g.set(x, y, z, M(g, ('obsidian', 'obsidian', 'crying_obsidian', 'purple_terracotta')))
                elif d <= 6.6:
                    k = int((math.atan2(dy, dx) / TAU * 6 + dz * .25) % 6)
                    g.set(x, y, z, 'sea_lantern' if d < 5 else ('cyan_stained_glass', 'magenta_stained_glass', 'purple_stained_glass', 'light_blue_stained_glass', 'lime_stained_glass', 'yellow_stained_glass')[k])
                    if dz > 0 and math.hypot(dx, dy) < 3.4 and d > 5.4:
                        g.set(x, y, z, 'black_concrete' if math.hypot(dx, dy) < 1.3 or abs(dx) < .6 else 'light_blue_concrete')
    ring3(g, (C, 36, C - 4), 14.5, 'cyan_stained_glass', (.5, .3), .5, 'sea_lantern')
    for i in range(24):                                                # shards of the shell round it
        a, r = i * 47 % 360, 15 + (i * 5) % 9
        x, z = pol(a, r); g.ball(x, 26 + (i * 11) % 24, z, .5 + (i % 3) * .5, ('obsidian', 'crying_obsidian', 'purpur_block')[i % 3])
    for k in range(14):                                                # a tower on its side
        for x, y, d, a in cells(3, 13, 4):
            if d > 1.9:
                g.set(x - 4, y, 33 + k, 'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]' if k == 13 and d > 2.6 else 'polished_andesite' if k % 6 == 5 else M(g, ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks')))
    for k in range(12):                                                # a stair to nowhere
        for q in range(4):
            g.set(41 + q, 1 + k, 45 - k, stair('quartz_stairs', 'north')); g.set(41 + q, k, 45 - k, 'smooth_quartz')
    bigtree(g, 43, 1, 15, 1, 'warped_hyphae[axis=y]', None, 1, 0, 1.5, roots=0)
    g.curve([(44, 1, 15), (44, 8, 15), (43, 14, 16)], 'warped_hyphae[axis=y]', r0=1.2, r1=2.)
    for k in range(7):
        a = k * 51; g.curve([(43, 13, 16), (43 + 3 * math.cos(a), 16, 16 + 3 * math.sin(a)), (43 + 6 * math.cos(a), 15 + k % 3, 16 + 6 * math.sin(a))], 'warped_hyphae[axis=y]', r0=1., r1=.3)
    for i in range(7):                                                 # crystals to stand behind
        x, z = pol(i * 51 + 25, 12 + i % 3)
        for k in range(4):
            g.line((x, 0, z), (x + math.cos(k * 1.7 + i) * 2.4, 3 + (k + i) % 4, z + math.sin(k * 1.7 + i) * 2.4), ('amethyst_block', 'cyan_stained_glass', 'purpur_pillar[axis=y]')[(i + k) % 3], r=.6)


def berit(g):
    """万界錬成 ベーリット (grey hair, white coat, gold; transmutation, chains): 「錬成工房」. The great athanor, a bottle of brick as
    high as a church, breathing over the circle; round its foot the laboratory's half ring, two floors of arched lights
    under copper; a still of glass with gold in it; and out of the paving, where someone has just clapped their hands,
    slabs of the ground itself thrown up to stand behind."""
    g.floor_block = 'minecraft:polished_deepslate'

    def f(x, z, d, a):
        if abs(d - 11) < .5 or abs(d - 7.6) < .45:
            return 'gold_block'
        for k in range(3):                                             # a triangle and its contrary within the circle
            for o in (90, 270):
                p, q = pol(o + k * 120, 11), pol(o + k * 120 + 120, 11)
                if abs((q[0] - p[0]) * (p[1] - z) - (p[0] - x) * (q[1] - p[1])) / math.dist(p, q) < .55 and d < 11:
                    return 'raw_gold_block' if o == 90 else 'gold_block'
        return 'polished_deepslate' if d < 11 else 'deepslate_tiles' if (int(d / 2) + int(a / 10)) % 2 else 'polished_andesite'
    ground(g, 26, f, 28)
    for x, z, d, a in cells(26):                                       # the half ring
        if d < 18.4 or not (186 <= a <= 354):
            continue
        y1 = 11 + int((min(d - 18.4, 26 - d)) * .9)
        k = (a - 186) / 12 % 1
        wall = d < 19.4 or d > 25.2 or a < 188 or a > 352
        for y in range(1, y1 + 1):
            if y == y1:
                g.set(x, y, z, 'waxed_oxidized_cut_copper' if int(a / 3) % 4 else 'waxed_weathered_cut_copper')
            elif y > 11:
                g.set(x, y, z, AIR if not wall else 'bricks')
            elif y in (6, 11):
                g.set(x, y, z, 'dark_oak_planks' if not wall else 'polished_andesite')
            elif wall:
                win = .3 < k < .7 and y % 5 in (2, 3, 4) and d < 19.4
                g.set(x, y, z, AIR if win and y < 5 and int((a - 186) / 12) in (3, 10) else 'orange_stained_glass' if win else 'polished_andesite' if k < .1 or k > .9 else M(g, ('bricks', 'bricks', 'granite')))
            else:
                g.set(x, y, z, AIR)
    for k in range(9):                                                 # benches, pots, books within
        x, z = pol(196 + k * 18.5, 24)
        g.set(x, 1, z, ('brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]', 'bookshelf', 'smithing_table', 'enchanting_table', 'cauldron', 'bookshelf', 'blast_furnace[facing=south,lit=true]', 'bookshelf', 'cartography_table')[k]); g.set(x, 7, z, 'bookshelf')
    for y in range(1, 42):                                             # the athanor
        t = y / 41
        r = 8.2 if t < .2 else 8.2 - (t - .2) / .32 * 4.9 if t < .52 else 3.3 - (t - .52) * 1.0
        for x, z, d, a in cells(r, C, 9):
            if d > r - 1.5 or y < 2:
                op = y < 8 and abs((a - 90 + 180) % 360 - 180) < 26 - max(0, y - 4) * 6
                g.set(x, y, z, AIR if op and y > 1 else 'polished_andesite' if y in (1, 9, 21, 39, 40) else 'gold_block' if y == 22 and int(a) % 20 < 8 else M(g, ('bricks', 'bricks', 'bricks', 'granite', 'terracotta')))
            else:
                g.set(x, y, z, 'magma_block' if y == 2 else AIR)
    g.box(C - 1, 38, 8, C + 1, 38, 10, 'bricks'); g.set(C, 39, 9, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    for s in (-1, 1):                                                  # flues from the roofs into it
        x, z = pol(270 + s * 50, 22); g.curve([(x, 14, z), (x, 24, z), (C + s * 3, 24, 9)], 'waxed_copper_block', r0=1., r1=1.)
    g.sphere(9, 9, 40, 5, 'light_gray_stained_glass', shell=1.2)      # the still
    for x, z, d, a in cells(3.6, 9, 40):
        for y in (5, 6, 7):
            if math.sqrt(d * d + (y - 9) ** 2) < 3.9:
                g.set(x, y, z, 'gold_block' if y < 7 else 'yellow_stained_glass')
    g.curve([(9, 14, 40), (9, 19, 40), (16, 18, 42), (17, 9, 43)], 'light_gray_stained_glass', r0=.9, r1=.6); g.box(15, 1, 41, 19, 1, 45, 'polished_andesite'); g.cyl(17, 43, 2, 2, 6, 'light_gray_stained_glass', hollow=True); g.cyl(17, 43, 1, 2, 4, 'gold_block')
    for k in range(3):
        x, z = pol(90 + k * 120, 4, 9, 40); g.line((x, 1, z), (9 + (x - 9) * .8, 6, 40 + (z - 40) * .8), 'waxed_copper_block', r=.4)
    g.set(9, 1, 40, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for (a, L, ln) in ((20, 9, 1), (45, 7, -1), (62, 11, 1), (128, 8, -1), (2, 6, 1), (150, 6, -1)):   # the ground thrown up
        x, z = pol(a, 15)
        for q in range(-2, 3):
            for y in range(0, L - abs(q)):
                dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
                g.ball(x - dz * q - dx * y * .35, y, z + dx * q - dz * y * .35, .6, 'deepslate_tiles' if (q + y) % 3 else 'gold_block' if y > L - 3 else 'polished_deepslate')


def elseria(g):
    """星脈魔祖 エルセリア (pale blue; elf ears, a staff; the seven suns): 「星辰の天文台」. A court of the night sky: its floor the
    chart of the stars, seven suns on their pillars down the two arms of a colonnade, the armillary sphere turning over
    the middle, and at the head the great dome, open along its slit, the telescope as long as a ship looking out."""
    g.floor_block = 'minecraft:blue_concrete'
    r = g.rng
    star = {(r.randint(3, 51), r.randint(3, 51)) for _ in range(130)}
    lines = [[(12, 30), (16, 26), (20, 28), (24, 24), (22, 19)], [(33, 40), (37, 36), (42, 37), (40, 31), (44, 27)], [(30, 14), (35, 17), (39, 14), (41, 20)], [(14, 42), (19, 45), (24, 42)]]
    ground(g, 26, lambda x, z, d, a: 'gold_block' if abs(d - 25.5) < .7 or abs(d - 12) < .4 else 'white_concrete' if (x, z) in star else 'blue_concrete' if (x * 7 + z * 3) % 5 else 'lapis_block', 32)
    for ln in lines:
        for p, q in zip(ln, ln[1:]):
            g.line((p[0], 0, p[1]), (q[0], 0, q[1]), 'light_blue_concrete')
        for p in ln:
            g.set(p[0], 0, p[1], 'sea_lantern')
    arcade(g, 23.5, 20, 1, 10, 'smooth_quartz', 'quartz_bricks', 1.0, gaps=(3, 4, 5, 6) and (3, 4, 5, 6, 13, 14, 15, 16), start=0, key='light_blue_concrete')
    for i, c in enumerate(('red', 'orange', 'yellow', 'white', 'light_blue', 'blue', 'purple')):       # the suns
        a = (152, 178, 204) [i] if i < 3 else 90 if i == 3 else (-24, 2, 28)[i - 4]
        if i == 3:
            continue
        x, z = pol(a, 23.5); g.cyl(x, z, 1, 11, 15, 'smooth_quartz'); g.sphere(x, 18.5, z, 2.6, c + '_stained_glass', shell=1.); g.sphere(x, 18.5, z, 1.4, 'shroomlight' if i < 3 else 'sea_lantern')
        ring3(g, (x, 18.5, z), 4, 'gold_block', (.4, i * .3), .4)
    drum(g, C, 10, 9, 1, 15, 'smooth_quartz', 'quartz_bricks', 6, 'light_blue_stained_glass', door=90)
    for x, z, d, a in cells(9.6, C, 10):                               # the dome and its slit
        for y in range(16, 28):
            q = math.sqrt(d * d + ((y - 16) * .92) ** 2)
            if 8.6 <= q <= 9.9:
                slit = abs(x - C) <= 1 and z > 8
                g.set(x, y, z, AIR if slit else 'gold_block' if y == 16 or abs(x - C) == 2 and z > 8 else 'waxed_weathered_copper' if int(a / 22.5) % 2 else 'waxed_oxidized_copper')
            elif q < 8.6:
                g.set(x, y, z, AIR)
    for i in range(0, 100):                                            # the telescope
        t = i / 99
        p = (C, 14 + t * 20, 8 + t * 18)
        g.ball(*p, 1.6 if t < .7 else 2.2 if t > .92 else 1.9, 'gold_block' if i % 24 < 3 or t > .95 else 'waxed_copper_block')
    g.ball(C, 34.6, 26.6, 1.2, 'light_blue_stained_glass'); g.box(C - 1, 2, 8, C + 1, 12, 9, 'polished_deepslate')
    for s in (-1, 1):                                                  # two small domes beside it
        drum(g, C + s * 14, 13, 4, 1, 10, 'smooth_quartz', 'quartz_bricks', 6, 'light_blue_stained_glass', door=90)
        g.dome(C + s * 14, 11, 13, 4, 'waxed_weathered_copper', rib='gold_block', inside=None); g.set(C + s * 14, 16, 13, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    c = (C, 26, C + 6)                                                 # the sphere of rings
    ring3(g, c, 9, 'gold_block', (0, 0), .7); ring3(g, c, 9, 'gold_block', (math.pi / 2, 0), .7); ring3(g, c, 9, 'waxed_copper_block', (math.pi / 2, math.pi / 2), .6); ring3(g, c, 7.4, 'light_blue_concrete', (.41, 0), .6, 'sea_lantern')
    g.ball(*c, 2.2, 'shroomlight'); g.line((C, 16, C + 6), (C, 36, C + 6), 'gold_block')


def valeria(g):
    """万機創匠 ヴァレリア (dark hair, brown coat, amber; a hammer that changes, drones): 「万機工房」. The bay of the Zero-type: her
    god-machine on one knee at the head of the yard, as high as a house on a house, one hand on the hammer it was made
    with; scaffolds and gantries climb it, mending arms bend over the deck, drones hang about, tool halls to each side."""
    g.floor_block = 'minecraft:polished_deepslate'

    def f(x, z, d, a):
        m = max(abs(x - C), abs(z - C))
        if m in (10, 11):
            return 'yellow_concrete' if (x + z) // 2 % 2 else 'black_concrete'
        return 'iron_block' if (x % 9 == 0 and z % 9 == 0) else 'gray_concrete' if x % 9 == 0 or z % 9 == 0 else 'polished_deepslate' if m < 10 or (x // 9 + z // 9) % 2 else 'light_gray_concrete'
    ground(g, 25, f, 34, square=True)
    B = lambda x0, y0, z0, x1, y1, z1, s: g.box(x0, y0, z0, x1, y1, z1, s)
    a, b, t, e = 'gray_concrete', 'brown_terracotta', 'gold_block', 'orange_stained_glass'
    # the machine: a knee down (its right, our left), a knee up, the body, the head, the arms
    B(16, 1, 8, 21, 5, 15, a); B(16, 1, 4, 21, 4, 8, b); B(17, 5, 6, 21, 9, 12, a); B(16, 3, 14, 21, 6, 16, t)
    B(32, 1, 12, 38, 3, 19, b); B(33, 3, 13, 37, 12, 17, a); B(32, 12, 7, 38, 15, 18, a); B(32, 11, 16, 38, 16, 19, t); B(33, 6, 18, 37, 8, 18, e)
    B(19, 9, 6, 35, 13, 12, b); B(18, 14, 5, 36, 24, 13, a); B(20, 15, 13, 34, 22, 14, b); B(24, 16, 14, 30, 21, 15, t); B(25, 17, 15, 29, 20, 15, e); B(26, 18, 16, 28, 19, 16, 'shroomlight')
    B(16, 23, 4, 38, 26, 13, b); B(20, 25, 3, 34, 27, 12, a)
    for s in (0, 1):
        x0 = 9 if s == 0 else 38
        B(x0, 19, 4, x0 + 7, 27, 13, a); B(x0, 26, 4, x0 + 7, 28, 13, t); B(x0 + 1, 21, 13, x0 + 6, 25, 14, b)
    B(23, 28, 5, 31, 35, 12, a); B(22, 30, 6, 32, 33, 11, b); B(24, 31, 12, 30, 32, 13, e); B(24, 33, 12, 30, 34, 13, a); B(25, 28, 12, 29, 30, 13, 'polished_deepslate')
    for s in (-1, 1):
        g.line((C + s * 4, 35, 9), (C + s * 9, 42, 7), t, r=.8); B(C + s * 6 - (1 if s > 0 else 0), 30, 7, C + s * 6 + (0 if s > 0 else 1), 33, 10, t)
    B(39, 14, 6, 44, 19, 12, b); B(39, 12, 10, 44, 15, 19, a); B(38, 11, 18, 43, 15, 22, t)          # the left arm on the raised knee
    B(10, 12, 6, 15, 19, 12, b); B(10, 9, 9, 15, 13, 19, a); B(10, 9, 18, 15, 14, 23, t)              # the right on the hammer
    B(12, 1, 20, 13, 24, 21, 'stripped_dark_oak_log[axis=y]'); B(8, 1, 17, 17, 6, 24, 'polished_deepslate'); B(8, 1, 18, 17, 6, 23, 'iron_block'); B(7, 2, 18, 7, 5, 23, t); B(18, 2, 18, 18, 5, 23, t)
    for (x, z) in ((5, 16), (5, 8), (49, 8), (49, 20)):                # scaffolds
        for y in range(1, 31):
            g.set(x, y, z, 'polished_deepslate_wall' if y % 6 else 'polished_deepslate')
    for x, z0, z1 in ((5, 8, 16), (49, 8, 20)):
        for y in (12, 18, 24, 30):
            for z in range(z0, z1 + 1):
                g.set(x, y, z, 'spruce_planks'); g.set(x + (1 if x < C else -1), y, z, 'spruce_planks'); g.set(x + (-1 if x < C else 1), y + 1, z, 'iron_bars')
        for y in range(1, 31):
            g.set(x + (1 if x < C else -1), y, z1, S('ladder', facing='south', waterlogged='false')) if False else g.set(x, y, z1 + 1, S('ladder', facing='south', waterlogged='false'))
    for s in (-1, 1):                                                  # tool halls either side, barrel roofed
        x0, x1 = (3, 11) if s < 0 else (43, 51)
        for z in range(29, 50):
            for x in range(x0, x1 + 1):
                u = (x - (x0 + x1) / 2) / 4.5
                top = 6 + int(round(math.sqrt(max(0, 1 - u * u)) * 4))
                rib = (z - 29) % 5 == 0
                edge = x in (x0, x1) or z in (29, 49)
                for y in range(1, top + 1):
                    if y == top or y > 6 + math.sqrt(max(0, 1 - min(1, abs(u) + .23) ** 2)) * 4:
                        g.set(x, y, z, 'polished_deepslate' if rib else 'waxed_cut_copper' if abs(u) > .35 else 'orange_stained_glass')
                    elif edge:
                        inner = x == (x1 if s < 0 else x0)
                        op = inner and 1 < (z - 29) % 5 < 5 and y < 5 and (z - 29) // 5 in (1, 2)
                        g.set(x, y, z, AIR if op else 'polished_deepslate' if rib else 'orange_stained_glass' if y == 4 and not rib else 'bricks')
                    else:
                        g.set(x, y, z, AIR)
        for i, z in enumerate(range(31, 48, 2)):
            g.set(x0 + 1 if s < 0 else x1 - 1, 1, z, ('anvil[facing=north]', 'smithing_table', 'blast_furnace[facing=east,lit=true]', 'grindstone[face=floor,facing=north]', 'stonecutter[facing=north]', 'crafting_table', 'waxed_copper_block', 'iron_block', 'redstone_block')[i])
    for (x, z, dx) in ((13, 27, 1), (41, 27, -1), (14, 46, 1), (40, 46, -1)):  # mending arms
        g.box(x - 1, 1, z - 1, x + 1, 2, z + 1, 'yellow_concrete'); g.line((x, 3, z), (x - dx * 2, 10, z), 'yellow_concrete', r=.9); g.ball(x - dx * 2, 10, z, 1.3, 'polished_deepslate')
        g.line((x - dx * 2, 10, z), (x + dx * 4, 15, z), 'yellow_concrete', r=.7); g.ball(x + dx * 4, 15, z, 1., 'polished_deepslate'); g.line((x + dx * 4, 15, z), (x + dx * 6, 11, z), 'iron_block'); g.set(x + dx * 6, 10, z, 'end_rod[facing=down,waterlogged=false]')
    for i, (x, y, z) in enumerate(((20, 22, 24), (36, 25, 26), (16, 28, 34), (39, 20, 38), (27, 30, 22), (24, 24, 44))):
        g.box(x - 1, y, z - 1, x + 1, y, z + 1, 'iron_block'); g.set(x, y - 1, z, 'shroomlight'); g.set(x, y + 1, z, 'orange_concrete')
        for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            g.set(x + dx, y + 1, z + dz, 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]'); g.set(x + dx, y, z + dz, 'polished_deepslate')


def huang_linghua(g):
    """黄天龍仙 皇玲華 (white hair, deep teal, gold; dragon horns, a spear; thunder dragons): 「黄天龍宮」. The palace of the yellow
    sky: a moon gate in a teal-capped wall, a marble court with ponds and bridges, side halls, and on three marble tiers
    the great hall under double eaves; two golden dragons climb their columns and look at each other over its ridge."""
    g.floor_block = 'minecraft:polished_diorite'
    ground(g, 26, lambda x, z, d, a: 'polished_granite' if abs(x - C) in (4,) else 'smooth_quartz' if abs(x - C) < 4 else 'polished_diorite' if (x // 2 + z // 2) % 2 else 'polished_andesite', 34, square=True)
    T, TS, R, O = 'dark_prismarine', 'dark_prismarine_stairs', 'red_terracotta', 'gold_block'

    def eaves(x0, z0, x1, z1, y, h, up=2):                             # a hipped roof, its corners turned up
        for i in range(h + 1):
            a0, b0, a1, b1 = x0 + i, z0 + i, x1 - i, z1 - i
            if a0 > a1 or b0 > b1:
                break
            yy = y + int(i * (.55 + .06 * i))
            for x in range(a0, a1 + 1):
                for z in range(b0, b1 + 1):
                    ed = x in (a0, a1) or z in (b0, b1)
                    if not ed:
                        continue
                    corner = min(x - a0, a1 - x) + min(z - b0, b1 - z)
                    lift = up - corner if i < 2 and corner < up else 0
                    f = 'south' if z == b0 else 'north' if z == b1 else 'east' if x == a0 else 'west'
                    g.set(x, yy + lift, z, O if corner == 0 and i % 2 == 0 else stair(TS, f)); g.set(x, yy + lift - 1, z, T)
        return y + int(h * (.55 + .06 * h))
    for k in range(3):                                                 # three tiers of marble
        g.box(C - 21 + k * 2, 1 + k, 3, C + 21 - k * 2, 1 + k, 20 - k * 2, 'smooth_quartz')
        for x in range(C - 21 + k * 2, C + 22 - k * 2):
            if abs(x - C) > 4:
                g.set(x, 2 + k, 20 - k * 2, 'diorite_wall' if (x - C) % 4 else 'chiseled_quartz_block')
            else:
                g.set(x, 1 + k, 21 - k * 2, stair('smooth_quartz_stairs', 'north')); g.set(x, 2 + k, 20 - k * 2, AIR)
    for x in range(C - 14, C + 15):                                    # the hall
        for z in range(4, 14):
            ed = x in (C - 14, C + 14) or z in (4, 13)
            post = (x - C) % 4 == 2 and z in (4, 13) or z % 3 == 1 and x in (C - 14, C + 14)
            g.set(x, 3, z, 'polished_granite')
            for y in range(4, 11):
                g.set(x, y, z, AIR if not ed or (abs(x - C) < 2 and z == 13 and y < 9) else R if post else O if y == 10 else 'yellow_stained_glass' if 5 < y < 9 and z == 13 else 'white_terracotta')
        if (x - C) % 4 == 2:                                           # the porch
            for y in range(4, 11):
                g.set(x, y, 16, R)
            g.set(x, 11, 16, O); g.set(x, 10, 15, O)
    for x in range(C - 14, C + 15):
        g.set(x, 11, 16, O if x % 2 else R); g.set(x, 11, 4, O); g.set(x, 11, 13, O)
    y = eaves(C - 19, 1, C + 19, 18, 12, 7, 3)
    g.box(C - 11, y - 1, 7, C + 11, y + 3, 12, 'white_terracotta'); 
    for x in range(C - 11, C + 12):
        for z in (7, 12):
            g.set(x, y, z, R if (x - C) % 4 == 2 else 'yellow_stained_glass' if (x - C) % 4 == 0 else 'white_terracotta'); g.set(x, y + 3, z, O); g.set(x, y + 1, z, R if (x - C) % 4 == 2 else 'yellow_stained_glass' if (x - C) % 4 == 0 else 'white_terracotta')
    y2 = eaves(C - 15, 3, C + 15, 16, y + 4, 6, 3)
    for x in range(C - 9, C + 10):
        g.set(x, y2 + 1, 9, O); g.set(x, y2 + 1, 10, O); g.set(x, y2, 9, T); g.set(x, y2, 10, T)
    for s in (-1, 1):
        for i in range(4):
            g.set(C + s * (9 + i // 2), y2 + 2 + i, 9, O)
        g.set(C + s * 3, 5, 5, 'gold_block')
    g.box(C - 2, 4, 5, C + 2, 4, 6, 'red_concrete'); g.box(C - 1, 5, 5, C + 1, 9, 5, O)
    for s in (-1, 1):                                                  # the dragon columns
        x, z = C + s * 17, 25
        g.cyl(x, z, 1, 1, 27, R); g.cyl(x, z, 2, 1, 2, 'smooth_quartz'); g.cyl(x, z, 2, 27, 28, O)
        for i in range(420):
            t = i / 419; a = t * 4.2 * TAU + (0 if s < 0 else math.pi)
            rr = 2.7
            px, pz, py = x + math.cos(a * s) * rr, z + math.sin(a * s) * rr, 3 + t * 25
            g.ball(px, py, pz, .95 if t > .12 else .4 + t * 5, O if i % 7 else 'yellow_terracotta')
        hx = x - s * 4
        g.box(min(hx, hx - s * 4), 29, z - 1, max(hx, hx - s * 4), 31, z + 1, O); g.box(min(x, hx), 28, z - 1, max(x, hx), 30, z + 1, O); g.set(hx - s, 32, z - 1, 'red_concrete'); g.set(hx - s, 32, z + 1, 'red_concrete')
        for q in (-1, 1):
            g.line((hx, 32, z + q), (hx + s * 5, 36, z + q * 2), 'quartz_block', r=.4); g.line((hx - s * 4, 30, z + q), (hx - s * 7, 27, z + q * 3), 'yellow_concrete', r=.3)
        # side halls and their ponds
        x0, x1 = (3, 12) if s < 0 else (42, 51)
        for xx in range(x0, x1 + 1):
            for zz in range(33, 46):
                ed = xx in (x0, x1) or zz in (33, 45); post = (xx - x0) % 3 == 0 and (zz - 33) % 4 == 0
                for yy in range(1, 6):
                    if ed:
                        g.set(xx, yy, zz, R if post else AIR if yy < 5 and xx == (x1 if s < 0 else x0) and (zz - 33) % 4 else 'white_terracotta')
                    else:
                        g.set(xx, yy, zz, AIR)
        eaves(x0 - 2, 31, x1 + 2, 47, 6, 6, 2)
        for xx in range(C + s * 12 - 2, C + s * 12 + 3):
            for zz in range(33, 46):
                g.set(xx, 0, zz, 'water' if abs(xx - C - s * 12) < 2 and 33 < zz < 45 and zz not in (39,) else 'smooth_quartz')
                if (xx + zz) % 5 == 0 and g.get(xx, 0, zz) == 'minecraft:water':
                    g.set(xx, 1, zz, 'lily_pad')
    for x in range(2, 53):                                             # the wall and the moon gate
        for y in range(1, 10 if abs(x - C) < 8 else 6):
            dd = math.hypot(x - C, y - 4.4)
            for z in (50, 51):
                g.set(x, y, z, AIR if dd < 4 else O if dd < 5 else R if y == 1 or (x - C) % 9 == 0 else 'white_terracotta')
        yt = 10 if abs(x - C) < 8 else 6
        for z, f in ((49, 'south'), (50, None), (51, None), (52, 'north')):
            g.set(x, yt + (0 if f else 1), z, stair(TS, f) if f else T)
    for x in (C - 8, C + 8):
        g.set(x, 12, 50, O); g.set(x, 13, 50, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def mels(g):
    """至高武王 メルス (quiet; a clear slime; liquid martial arts): 「流水の武闘場」. The ring on its pool at the foot of a fall: a cliff
    of dark stone at the north with three falls down it and the old dojo on its head; bamboo to either side, stones to step
    on across the water; four blades of water stand curling over the corners of the ring as if a kick had just gone by."""
    g.floor_block = 'minecraft:light_blue_concrete'
    g.seal_y = 3
    w, w2 = 'light_blue_stained_glass', 'white_stained_glass'
    ground(g, 26, lambda x, z, d, a: 'prismarine_bricks' if d > 24.4 else 'dark_prismarine', 34)
    for x, z, d, a in cells(26):
        g.set(x, 1, z, 'prismarine_bricks' if d > 24.4 else 'water')
        if d > 25.3 and not 80 < a < 100:
            g.set(x, 2, z, 'prismarine_wall' if int(a) % 15 else 'sea_lantern')
    g.box(C - 11, 1, C - 11, C + 11, 1, C + 11, 'prismarine_bricks'); g.box(C - 10, 1, C - 10, C + 10, 2, C + 10, 'quartz_bricks')
    for x in range(C - 9, C + 10):
        for z in range(C - 9, C + 10):
            m = max(abs(x - C), abs(z - C))
            g.set(x, 2, z, 'light_blue_concrete' if m == 9 or 3 < math.hypot(x - C, z - C) < 4.2 else 'white_concrete' if (x + z) % 2 else 'smooth_quartz')
    for s in (-1, 1):
        for q in (-1, 1):
            g.box(C + s * 10, 3, C + q * 10, C + s * 10, 6, C + q * 10, 'gold_block'); g.set(C + s * 10, 7, C + q * 10, lantern('soul_lantern'))
            x, z = C + s * 14, C + q * 13                              # the blades of water
            pts = [(x, 1, z), (x + s * 5, 10, z + q * 4), (x + s * 1, 20, z), (x - s * 9, 19, z - q * 7), (x - s * 11, 14, z - q * 9)]
            for k in range(3):
                g.curve([(p[0] + k * .8 * s, p[1] - k * 1.2, p[2]) for p in pts], (w, 'light_blue_stained_glass', w2)[k], r0=1.7 - k * .3, r1=.4)
        for k in range(-9, 10):
            for y in (4, 6):
                g.set(C + k, y, C + s * 10, 'chain[axis=x,waterlogged=false]') if abs(k) > 1 or s < 0 else None; g.set(C + s * 10, y, C + k, 'chain[axis=z,waterlogged=false]')
    for z in range(C + 11, W - 1):                                     # stones to step on
        for x in (C - 1, C, C + 1):
            if z % 3:
                g.set(x, 1, z, 'polished_andesite'); 
        g.set(C, 2, z, 'smooth_quartz_slab[type=bottom,waterlogged=false]') if z < C + 13 else None
    dark = ('deepslate', 'cobbled_deepslate', 'tuff', 'stone', 'andesite')
    for x, z, d, a in cells(26):                                       # the cliff
        if z > 13 + noise(x, 3) * 2.5 or a < 185 or a > 355:
            continue
        h = 21 + noise(x, z, 1) * 4 - abs(x - C) * .42 - max(0, z - 8) * .9
        for y in range(1, int(h)):
            g.set(x, y, z, 'moss_block' if y == int(h) - 1 else M(g, dark))
    for x0, ww in ((C - 11, 1), (C, 2), (C + 10, 1)):                  # the falls
        for x in range(x0 - ww, x0 + ww + 1):
            col = [z for z in range(1, 20) if not g.empty(x, 6, z)]
            for y in range(2, 30):
                zs = [z for z in range(1, 20) if not g.empty(x, y, z) and 'glass' not in (g.get(x, y, z) or '')]
                if zs:
                    g.set(x, y, max(zs) + 1, w if (x + y) % 3 else w2)
            for z in range(13, 18):
                g.put(x, 2, z, w2 + '_pane') if z < 16 and g.get(x, 1, z) == 'minecraft:water' else None
    top = 17
    for x in range(C - 10, C + 11):
        for z in range(2, 11):
            for y in range(12, top + 1):
                g.set(x, y, z, 'spruce_planks' if y == top else M(g, dark))
            for y in range(top + 1, top + 20):
                g.set(x, y, z, AIR)
    hall(g, C - 8, 3, C + 8, 9, top + 1, 5, 'white_terracotta', 'dark_oak_log[axis=y]', 'dark_prismarine', 'dark_prismarine_stairs', 'x', 'white_stained_glass', 4, 'south', None, .7, 2)
    for s in (-1, 1):                                                  # the way up: a stair cut in the cliff's side
        for i in range(17):
            a = 180 + 4 + i * 3 if s < 0 else 360 - 4 - i * 3
            for rr in (19.5, 20.5, 21.5):
                x, z = pol(a, rr)
                for y in range(1, 2 + i):
                    g.set(x, y, z, 'polished_andesite' if y == 1 + i else M(g, dark))
                for y in range(2 + i, 6 + i):
                    g.set(x, y, z, AIR)
        for i in range(26):                                            # bamboo
            x, z = pol(90 - s * (90 - g.rng.uniform(-28, 28)), g.rng.uniform(18, 23.5))
            for y in range(1, g.rng.randint(8, 16)):
                g.put(x, y, z, 'bamboo_block[axis=y]')
            g.ball(x, y, z, 1.2, 'jungle_leaves[distance=1,persistent=true,waterlogged=false]', only_empty=True)


def hephaistos(g):
    """典域工廠 ヘファイストス (slate and teal; a factory sphere, rings in orbit, drones): 「環状工廠」, deep underground. The sphere
    itself, as wide as the ring road of a town, hung over the floor by eight pylons that lean in and feed it; a two-storey
    factory round the wall with lit galleries, belts of cubes running to the middle, cyan light under the grates."""
    g.floor_block = 'minecraft:polished_deepslate'
    g.cavern = (27, 44)

    def f(x, z, d, a):
        k = a % 45
        if min(k, 45 - k) * d / 57 < 1.6 and d > 7:
            return 'cyan_concrete' if min(k, 45 - k) * d / 57 < .6 else 'polished_deepslate'
        return 'sea_lantern' if abs(d - 7) < .4 and int(a) % 30 < 9 else 'waxed_oxidized_cut_copper' if abs(d - 7) < 1 or abs(d - 16) < .5 else 'deepslate_tiles' if (int(d / 3) + int(a / 9)) % 2 else 'polished_deepslate'
    ground(g, 26, f, 40)
    for x, z, d, a in cells(26.6):                                     # the factory in the ring
        if d < 21.5 or 78 < a < 102:
            continue
        k = (a % 15) / 15
        for y in range(1, 15):
            if y in (7, 14):
                s = 'polished_deepslate' if d > 22.4 else 'waxed_oxidized_cut_copper'
            elif d < 22.5:
                s = 'polished_deepslate' if k < .16 or k > .84 else AIR if y < 6 or 8 < y < 13 else 'waxed_weathered_cut_copper'
                if y == 8 and .16 <= k <= .84:
                    s = 'iron_bars'
            elif d > 25.6:
                s = 'cyan_stained_glass' if y % 7 in (3, 4) and .3 < k < .7 else 'deepslate_bricks'
            else:
                s = AIR
            g.set(x, y, z, s)
    for k in range(24):
        a = k * 15 + 7.5
        if not 78 < a < 102:
            x, z = pol(a, 24.6)
            g.set(x, 1, z, ('blast_furnace[facing=north,lit=true]', 'smithing_table', 'waxed_copper_block', 'iron_block')[k % 4]); g.set(x, 8, z, ('redstone_lamp[lit=false]', 'waxed_copper_block', 'crafting_table')[k % 3])
            x, z = pol(a, 24); g.set(x, 13, z, lantern('soul_lantern', True)); g.set(x, 6, z, lantern('soul_lantern', True))
    c = (C, 27, C)                                                     # the sphere
    for dx in range(-10, 11):
        for dy in range(-10, 11):
            for dz in range(-10, 11):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d > 9.6:
                    continue
                lat, lon = math.degrees(math.asin(dy / max(d, .01))), math.degrees(math.atan2(dz, dx)) % 360
                if d > 8.3:
                    s = 'sea_lantern' if abs(lat) < 5 and int(lon) % 45 < 26 else 'cyan_concrete' if abs(lat) < 9 else 'polished_deepslate' if int(lon + 2) % 30 < 5 or abs(abs(lat) - 45) < 4 else 'waxed_weathered_cut_copper' if (int(lon / 30) + (lat > 0)) % 3 == 0 else 'light_gray_concrete' if (int(lon / 30) + (lat > 45)) % 2 else 'cyan_terracotta'
                    g.set(C + dx, 27 + dy, C + dz, s)
                elif d < 4:
                    g.set(C + dx, 27 + dy, C + dz, 'sea_lantern')
    ring3(g, c, 13, 'iron_block', (.35, .15), .9, 'sea_lantern'); ring3(g, c, 15.6, 'waxed_copper_block', (-.45, .3), .7, 'cyan_concrete'); ring3(g, c, 18, 'polished_deepslate', (.1, -.4), .6, 'sea_lantern')
    for k in range(8):                                                 # the pylons
        a = k * 45 + 22.5
        p, q, m = pol(a, 19.5), pol(a, 10.6), pol(a, 20.5)
        g.box(p[0] - 1, 1, p[1] - 1, p[0] + 1, 3, p[1] + 1, 'deepslate_bricks')
        g.curve([(p[0], 3, p[1]), (m[0], 17, m[1]), (m[0], 25, m[1]), (q[0], 25 + (k % 2) * 5, q[1])], 'polished_deepslate', r0=1.3, r1=.8)
        g.curve([(p[0], 4, p[1]), (m[0], 18, m[1]), (m[0], 26, m[1]), (q[0], 26 + (k % 2) * 5, q[1])], 'cyan_stained_glass', r0=.5, r1=.5)
    for k in range(4):                                                 # the belts and what they bring
        a = k * 90 + 45
        for r in range(8, 21):
            x, z = pol(a, r); g.set(x, 1, z, 'polished_deepslate_slab[type=bottom,waterlogged=false]')
            if r in (11, 15, 19):
                g.box(x - 1, 1, z - 1, x + 1, 3, z + 1, ('iron_block', 'waxed_cut_copper', 'cyan_terracotta')[r % 3]); g.set(x, 4, z, 'sea_lantern')
