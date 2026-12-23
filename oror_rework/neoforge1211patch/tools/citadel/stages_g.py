"""stages_g.py: the last nine of the gods' stages built anew (r113): Yggdrasil, Miyohime, Innocence, Brutality, Cursed Love,
Relentless Research, Forbidden Arcana, Fallen Savior, Sweet Pact. See stages_c.py."""
import math
from stage_kit import AIR, W, C, S, stair, slab, lantern, outward, OPP, DIRS
from kit_c import *
from stages_a import vring

LV = lambda n: n + '_leaves[distance=1,persistent=true,waterlogged=false]'


def yggdrasil(g):
    """玖天神樹 イグドラシル (fresh leaf green; branches, leaves; roots that bind, the nine crowns that rain healing light): 「九界の神樹」.
    The tree fills the north of the place: a trunk one could build a chapel in, and someone has - a door between two
    roots, windows lit up the bole, a stair winding round it from house to house; nine crowns above, each its own green;
    light falling from them like rain; the roots come out over the meadow and stand round the seal."""
    g.floor_block = 'minecraft:moss_block'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'moss_block' if noise(x, z) > 0 else 'grass_block[snowy=false]' if noise(x, z) > -.55 else 'rooted_dirt', 40)
    bk = ('oak_wood[axis=y]', 'oak_wood[axis=y]', 'dark_oak_wood[axis=y]')
    tx, tz = C, 10
    for y in range(0, 44):                                             # the bole, fluted
        t = y / 43
        R = 8.2 * (1 - t) ** .9 + 2.6 + 3.2 * math.exp(-y / 3.5)
        for x, z, d, a in cells(R * 1.2, tx + 1.5 * math.sin(t * 3), tz + t * 3):
            q = R * (1 + .13 * math.sin(math.radians(a * 7) + y * .12))
            if d <= q and (d > q - 2.6 or not 0 < y < 9):
                g.set(x, y, z, M(g, bk))
            elif d <= q:
                g.set(x, y, z, 'spruce_planks' if y == 0 or y == 8 else AIR)
    lev = [(C, 50, 14, 8.5, 'oak'), (C - 15, 40, 12, 6.2, 'azalea'), (C + 15, 42, 13, 6.4, 'birch'), (C - 9, 46, 24, 6., 'jungle'), (C + 10, 48, 23, 5.8, 'oak'), (C - 18, 31, 20, 4.8, 'oak'), (C + 18, 32, 21, 4.8, 'azalea'), (C - 8, 53, 6, 5.4, 'birch'), (C + 8, 54, 5, 5.4, 'jungle')]
    for i, (x, y, z, c, k) in enumerate(lev):                          # the nine
        g.curve([(tx, 26 + i % 3 * 4, tz + 2), (tx + (x - tx) * .4, y - 8, tz + (z - tz) * .4), (x, y - 1, z)], bk[i % 3], r0=2.6 if i else 3., r1=.9)
        ri = int(c + 2)
        for dx in range(-ri, ri + 1):
            for dy in range(-ri, ri + 1):
                for dz in range(-ri, ri + 1):
                    q = math.sqrt(dx * dx + (dy / .62) ** 2 + dz * dz) + r.random() * 1.3
                    if q <= c + .5 and (q > c - 2.6 or dy < 0):
                        g.put(x + dx, y + dy, z + dz, LV('flowering_azalea' if k == 'azalea' and r.random() < .3 else k))
        for n in range(5):                                             # light falling
            p = pol(n * 72 + i * 31, c * .7, x, z); L = 4 + (n * 3 + i) % 7
            for y2 in range(int(y - c * .5) - L, int(y - c * .5) + 1):
                if math.hypot(p[0] - C, p[1] - C) > 7 or y2 > 16:
                    g.put(p[0], y2, p[1], 'chain[axis=y,waterlogged=false]' if y2 > y - c * .5 - L else 'shroomlight')
    for q in range(-1, 2):                                             # the door
        for y in range(1, 6 if q == 0 else 5):
            for z in range(13, 26):
                if g.get(C + q, y, z) and 'wood' in g.get(C + q, y, z):
                    g.set(C + q, y, z, AIR)
    for s in (-1, 1):
        g.set(C + s * 2, 5, 20, lantern(hanging=True)); g.set(C + s * 3, 1, 9, 'bookshelf'); g.set(C + s * 3, 2, 9, 'bookshelf')
    g.set(C, 1, 7, 'enchanting_table')
    for i in range(110):                                               # the stair round it, and its houses
        t = i / 109; a = 60 + t * 560; y = 1 + t * 32
        R = 8.2 * (1 - y / 43) ** .9 + 2.6 + 3.2 * math.exp(-y / 3.5) + 1.6
        for w in (0, .8, 1.6):
            p = pol(a, R + w, tx + 1.5 * math.sin(y / 43 * 3), tz + y / 43 * 3); g.set(p[0], y, p[1], 'spruce_planks')
            for k in range(1, 4):
                if not g.empty(p[0], y + k, p[1]) and w:
                    g.set(p[0], y + k, p[1], AIR)
        if i % 4 == 0:
            p = pol(a, R + 2.4, tx + 1.5 * math.sin(y / 43 * 3), tz + y / 43 * 3); g.set(p[0], y + 1, p[1], 'oak_fence'); g.set(p[0], y, p[1], 'spruce_planks')
            if i % 12 == 0:
                g.set(p[0], y + 2, p[1], lantern())
    for (a, y) in ((20, 13), (165, 19), (60, 26)):
        R = 8.2 * (1 - y / 43) ** .9 + 2.6 + 3.5; p = pol(a, R, tx, tz + 1); px, pz = round(p[0]), round(p[1])
        g.cyl(px, pz, 3, y - 1, y - 1, 'spruce_planks'); g.cyl(px, pz, 3, y, y + 3, 'stripped_oak_wood[axis=y]', hollow=True); g.cyl(px, pz, 2, y, y + 3, AIR)
        for b in (0, 90, 180, 270):
            q = pol(b, 3, px, pz); g.set(q[0], y + 1, q[1], 'yellow_stained_glass'); g.set(q[0], y + 2, q[1], 'yellow_stained_glass')
        cone(g, px, pz, y + 4, 4, 5, LV('azalea') if False else 'moss_block', None, 1.1)
    for i in range(9):                                                 # the roots
        a = 20 + i * 17.5 if i < 5 else 90 + (i - 4) * 17.5
        s = -1 if i % 2 else 1; e = pol(90 - s * (28 + i * 14), 19 - i % 3)
        g.curve([(C + s * (3 + i % 4), 4, tz + 7), (C + s * (9 + i), 7 - i % 3, 24 + i), (e[0], 3 + i % 3, e[1] - 3), (e[0], 0, e[1])], bk[i % 3], r0=1.9, r1=.6)
    fl = ('dandelion', 'oxeye_daisy', 'azure_bluet', 'short_grass', 'fern', 'lily_of_the_valley', 'pink_tulip')
    for i in range(420):
        x, z = r.randint(3, 51), r.randint(16, 51)
        if g.empty(x, 1, z) and any(k in (g.get(x, 0, z) or '') for k in ('moss', 'grass_block')) and math.hypot(x - C, z - C) > 6:
            g.set(x, 1, z, fl[i % 7])


def miyohime(g):
    """万律自在神 御世姫命 (small, playful; indigo and violet; a halo, crystals; the kagura bell, gravity turned upside down): 「神楽の御社」,
    in the End. The shrine came loose of the ground and nobody told it: the great hall stands as it should on its rock
    with the kagura floor before it, and above, upside down, hangs the other half of the valley - pines, lanterns, a
    second torii - reaching down to it; bells as big as men, a rope as thick as a man between the front posts."""
    g.floor_block = 'minecraft:spruce_planks'
    g.seal_y = 2
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'polished_andesite' if abs(x - C) < 3 and z > 34 else 'end_stone' if noise(x, z) > .1 else 'end_stone_bricks' if noise(x, z) > -.3 else 'purpur_block' if d > 20 else 'smooth_quartz', 46)
    g.box(C - 9, 1, C - 7, C + 9, 1, C + 7, 'spruce_planks')           # the floor of the dance
    for x in range(C - 9, C + 10):
        for z in (C - 7, C + 7):
            if abs(x - C) > 2 or z < C:
                g.set(x, 2, z, 'crimson_fence' if (x - C) % 9 else 'crimson_hyphae[axis=y]')
    for z in range(C - 7, C + 8):
        for x in (C - 9, C + 9):
            g.set(x, 2, z, 'crimson_fence' if (z - C) % 7 else 'crimson_hyphae[axis=y]')
    for s in (-1, 1):
        for z in (C - 7, C + 7):
            for y in range(2, 6):
                g.set(C + s * 9, y, z, 'crimson_hyphae[axis=y]')
            g.set(C + s * 9, 6, z, 'gold_block')
    def torii(cx, z, h, w, inv=None):                                  # inv: hung upside down from this height
        Y = (lambda y: y) if inv is None else (lambda y: inv - y)
        for s in (-1, 1):
            for y in range(0, h + 1):
                g.ball(cx + s * w, Y(y), z, .95 if y < h else .5, 'red_concrete' if y > 1 else 'black_concrete')
        for x in range(cx - w - 4, cx + w + 5):
            u = abs(x - cx) / (w + 4); y = h + 1 + round(u ** 3 * 2)
            for dz in (-1, 0, 1):
                g.set(x, Y(y), z + dz, 'red_concrete'); g.set(x, Y(y + 1), z + dz, 'black_concrete')
            if abs(x - cx) <= w + 1:
                g.set(x, Y(h - 3), z, 'red_concrete')
        g.box(cx - 1, Y(h - 2), z, cx + 1, Y(h), z, 'gold_block')
    torii(C, 48, 12, 6); torii(C, 40, 9, 5)
    # the hall: raised, a deep roof, crossed beams
    g.box(C - 13, 1, 3, C + 13, 3, 15, 'stone_bricks'); g.box(C - 12, 4, 4, C + 12, 4, 14, 'spruce_planks')
    for i in range(4):
        for x in range(C - 3, C + 4):
            g.set(x, 4 - i, 16 + i, stair('stone_brick_stairs', 'north')) if i < 4 and 4 - i > 0 else None
            for y in range(1, 4 - i):
                g.set(x, y, 16 + i, 'stone_bricks')
    for x in range(C - 11, C + 12):
        for z in range(5, 14):
            if x in (C - 11, C + 11) or z in (5, 11):
                post = (x - C) % 4 == 3 or x in (C - 11, C + 11) and z % 3 == 2
                for y in range(5, 12):
                    g.set(x, y, z, 'red_concrete' if post else AIR if z == 11 and abs(x - C) < 3 else 'white_concrete' if y in (5, 6, 11) else 'white_stained_glass')
        if (x - C) % 5 == 0:
            for y in range(5, 12):
                g.set(x, y, 14, 'red_concrete')
    for i in range(12):                                                # the roof, its curve
        yy = 12 + round(i * (.55 + i * .075))
        for x in range(C - 16 + (i < 2) * -1, C + 17 + (i < 2)):
            for z in (1 + i - 1, 18 - i + 1):
                if 0 <= z <= 19:
                    for y in range(yy - 1, yy + 1):
                        g.set(x, y, z, 'deepslate_tiles')
                    if x in (C - 16, C + 16) and i > 1:
                        for y in range(11, yy - 1):
                            g.set(x, y, z, AIR)
        for z in range(i, 20 - i):
            for x in (C - 12, C + 12):
                if 11 < yy:
                    g.put(x, yy - 1, z, 'white_concrete')
    ry = 12 + round(9 * (.55 + 9 * .075)) + 2
    g.box(C - 17, ry, 9, C + 17, ry + 1, 10, 'deepslate_tiles')
    for x in range(C - 14, C + 15, 4):
        g.box(x, ry + 2, 8, x, ry + 2, 11, 'gold_block')
    for s in (-1, 1):
        for q in (-1, 1):
            g.line((C + s * 17, ry, 9.5), (C + s * 17, ry + 9, 9.5 + q * 5), 'gold_block' if q > 0 else 'red_concrete', r=.6)
    for i in range(60):                                                # the rope
        t = i / 59; g.ball(C - 6 + 12 * t, 11 - 2.4 * math.sin(t * math.pi), 15, 1.0, 'hay_block' if i % 6 < 3 else 'yellow_terracotta')
    for x in (C - 3, C, C + 3):
        for y in (7, 8):
            g.set(x, y, 15, 'white_wool')
    for s in (-1, 1):                                                  # the bells
        x, z = C + s * 18, 30
        for y in range(1, 13):
            for q in (-3, 3):
                g.set(x + q, y, z, 'red_concrete')
        g.box(x - 4, 13, z, x + 4, 13, z, 'black_concrete'); g.set(x, 12, z, 'chain[axis=y,waterlogged=false]')
        for y in range(5, 12):
            g.cyl(x, z, 1.9 if y > 6 else 2.4, y, y, 'gold_block' if y % 3 else 'yellow_terracotta')
        g.set(x, 4, z, 'shroomlight')
    top = 60                                                           # the valley upside down
    for x, z, d, a in cells(22, C, 30):
        t = int(7 * (1 - (d / 22) ** 2) + 2.5 * noise(x, z, 9) + 1)
        for y in range(0, max(1, t)):
            g.set(x, top + 3 - y, z, 'moss_block' if y == max(1, t) - 1 else 'end_stone' if y else 'stone')
    for (x, z, h) in ((C - 12, 24, 12), (C + 13, 34, 13), (C - 9, 40, 10), (C + 6, 20, 9)):
        y0 = 54
        for y in range(0, h):
            g.set(x, y0 - y, z, 'spruce_log[axis=y]')
        for y in range(2, h + 2):
            R = (h + 2 - y) * .36 + (y % 3 == 2) * .8
            for px, pz, d, _ in cells(R, x, z):
                g.put(px, y0 - y, pz, LV('spruce') if (px + pz) % 9 else 'purple_stained_glass')
    torii(C + 1, 31, 10, 5, 54)
    for i in range(12):
        x, z = pol(i * 67, 12 + i % 5, C, 30); y = 50
        g.set(x, y, z, 'stone_bricks'); g.set(x, y - 1, z, 'stone_brick_wall'); g.set(x, y - 2, z, lantern(hanging=True)); [g.put(x, k, z, 'end_stone') for k in range(51, 57)]
    for i in range(18):
        x, z = pol(i * 47, 17 + i % 8); g.ball(x, 18 + (i * 13) % 26, z, 1. + i % 3 * .6, ('end_stone', 'amethyst_block', 'purpur_block')[i % 3])
    for z in range(36, 53, 4):
        for s in (-1, 1):
            x = C + s * 9; g.set(x, 1, z, 'stone_bricks'); g.set(x, 2, z, 'stone_brick_wall'); g.set(x, 3, z, 'smooth_stone'); g.set(x, 4, z, lantern('soul_lantern')); g.set(x, 5, z, 'stone_brick_slab[type=bottom,waterlogged=false]')


def innocence(g):
    """無垢なる全能 (small, white and lilac; a halo, crystals; stuffed toys marching, the toy box): 「おもちゃの部屋」. The corner of a room
    where one is as small as a toy soldier: two walls papered with stars and a window with the moon in it, a bed like a
    hill with its quilt, a castle of blocks gone up to the ceiling, a train going round, the bear sitting where it was
    left, and the lid of the toy box open."""
    g.floor_block = 'minecraft:birch_planks'

    def f(x, z, d, a):
        if d < 13:
            return ('pink_wool', 'white_wool', 'magenta_wool', 'white_wool', 'light_blue_wool', 'white_wool', 'yellow_wool')[int(d / 2)]
        return 'stripped_birch_log[axis=x]' if z % 5 == 0 else 'birch_planks' if (z // 5) % 2 else 'oak_planks'
    ground(g, 26, f, 42, square=True)
    for k in range(1, 53):                                             # the walls
        for y in range(1, 41):
            pat = (k * 3 + y * 5) % 23 == 0 or (k * 3 + y * 5) % 23 == 3 and k % 2
            s = 'white_concrete' if y in (1, 2, 3) else 'gold_block' if pat else 'purple_terracotta' if False else 'magenta_terracotta' if (k // 4) % 2 else 'light_blue_terracotta'
            if y > 40 - max(0, k - 34) * 1.1:
                continue
            g.set(k, y, 1, s if y != 4 else 'smooth_quartz'); g.set(1, y, k, s if y != 4 else 'smooth_quartz')
    for x in range(30, 47):                                            # the window, the moon
        for y in range(14, 35):
            e = x in (30, 46) or y in (14, 34) or x == 38 or y == 24
            g.set(x, y, 1, 'smooth_quartz' if e else 'yellow_stained_glass' if math.hypot(x - 42, y - 29) < 3.4 else 'blue_stained_glass' if (x * y) % 11 else 'white_stained_glass'); g.set(x, y, 0, 'shroomlight' if math.hypot(x - 42, y - 29) < 3 else 'black_concrete')
        g.set(x, 13, 2, 'smooth_quartz')
    for s in (-1, 1):
        for y in range(9, 37):
            for q in range(4):
                g.set(38 + s * (9 + q), y, 2, 'pink_wool' if q % 2 else 'white_wool')
    for x in range(4, 23):                                             # the bed
        for z in range(3, 18):
            g.set(x, 6, z, 'birch_planks'); 
            for y in range(7, 10):
                g.set(x, y, z, 'white_wool')
            if z > 7:
                h = 10 + round(.8 * math.sin(x * .7) * math.sin(z * .6))
                for y in range(8, h + 1):
                    g.set(x, y, z, ('light_blue_wool', 'pink_wool', 'yellow_wool', 'lime_wool')[(x // 3 + z // 3) % 4])
    for x in (4, 22):
        for z in (3, 17):
            for y in range(1, 13):
                g.set(x, y, z, 'birch_log[axis=y]')
            g.ball(x, 13, z, 1., 'gold_block')
    g.box(8, 10, 3, 18, 12, 6, 'white_wool')
    for i in range(9):                                                 # a stair of books up to it
        g.box(23 + (8 - i) * 1, 1, 9, 23 + (8 - i), 1 + i, 13, ('red', 'blue', 'green', 'yellow')[i % 4] + '_concrete')
    cols = ('red', 'yellow', 'blue', 'lime', 'orange')
    for i, (x, z, w, h) in enumerate(((44, 8, 6, 14), (36, 6, 5, 22), (49, 15, 4, 9), (30, 5, 4, 12))):     # the castle of blocks
        for y in range(1, h + 1):
            for dx in range(-w // 2, w // 2 + 1):
                for dz in range(-w // 2, w // 2 + 1):
                    if abs(dx) == w // 2 or abs(dz) == w // 2 or y % 4 == 0:
                        g.set(x + dx, y, z + dz, AIR if y < 5 and abs(dx) < 2 and dz > 0 and i < 2 else cols[(y // 4 + i) % 5] + '_concrete')
        if i % 2 == 0:
            cone(g, x, z, h + 1, w / 2 + 1, w + 2, cols[(i + 2) % 5] + '_concrete', None, 1.)
        else:
            for dx in range(-w // 2, w // 2 + 1, 2):
                for dz in (-w // 2, w // 2):
                    g.box(x + dx, h + 1, z + dz, x + dx, h + 2, z + dz, cols[(i + 3) % 5] + '_concrete')
    def ell(c, r, s, face=None):
        for dx in range(-int(r[0]) - 1, int(r[0]) + 2):
            for dy in range(-int(r[1]) - 1, int(r[1]) + 2):
                for dz in range(-int(r[2]) - 1, int(r[2]) + 2):
                    if (dx / r[0]) ** 2 + (dy / r[1]) ** 2 + (dz / r[2]) ** 2 <= 1:
                        g.set(c[0] + dx, c[1] + dy, c[2] + dz, s)
    b, l = 'brown_wool', 'white_terracotta'                            # the bear
    bx, bz = 11, 41
    ell((bx, 7, bz), (6, 7, 5.5), b); ell((bx + 2, 7, bz), (4.6, 5, 4.4), l); ell((bx, 18, bz), (5.6, 5.4, 5.2), b); ell((bx + 4, 17, bz), (2.6, 2.2, 2.4), l); g.ball(bx + 6, 18, bz, 1., 'black_concrete')
    for q in (-1, 1):
        ell((bx, 23, bz + q * 4), (2, 2.4, 2.2), b); g.ball(bx + 5, 20, bz + q * 2.4, .9, 'black_concrete'); ell((bx + 5, 3, bz + q * 5), (5, 2.8, 2.6), b); ell((bx + 9, 3.4, bz + q * 5), (1.4, 2.6, 2.4), l); ell((bx + 1.5, 9, bz + q * 6.4), (2.6, 4, 2.2), b)
    g.box(bx + 4, 12, bz - 3, bx + 5, 14, bz - 1, 'red_wool'); g.box(bx + 4, 12, bz + 1, bx + 5, 14, bz + 3, 'red_wool'); g.set(bx + 5, 13, bz, 'red_concrete')
    g.box(38, 1, 40, 50, 8, 50, 'red_concrete', hollow=True); g.box(39, 1, 41, 49, 7, 49, 'light_gray_concrete'); g.box(39, 8, 41, 49, 8, 49, AIR)       # the toy box
    for x in range(38, 51):
        for i in range(11):
            g.set(x, 9 + i, 51 + (i > 6), 'red_concrete' if i % 10 and x not in (38, 50) else 'gold_block')
    for z in (40,):
        for x in range(38, 51):
            g.set(x, 5, 40, 'gold_block'); g.set(x, 1, 40, 'gold_block')
        g.box(43, 4, 39, 45, 6, 39, 'gold_block')
    g.sphere(42, 9, 45, 2.8, 'light_blue_concrete'); g.box(45, 7, 43, 48, 11, 46, 'lime_concrete'); g.line((41, 8, 48), (43, 17, 47), 'yellow_concrete', r=.8); g.ball(43, 18, 47, 1.8, 'pink_concrete')
    n = 0
    for x in range(W):                                                 # the train on its track
        for z in range(W):
            d = math.hypot(x - C, z - C)
            if 15.2 < d < 17.8 and g.empty(x, 1, z):
                k = int(math.degrees(math.atan2(z - C, x - C)) % 8)
                g.set(x, 1, z, 'oak_slab[type=bottom,waterlogged=false]' if k < 4 or not 15.8 < d < 17.2 else 'iron_block' if False else AIR)
    for i, c in enumerate(('red', 'blue', 'yellow', 'lime')):
        x, z = pol(62 - i * 19, 16.5); g.box(x - 1, 2, z - 1, x + 1, 4 + (i == 0), z + 1, c + '_concrete'); g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'black_concrete')
        if i == 0:
            g.line((x, 6, z), (x, 8, z), 'black_concrete')
    for i, a in enumerate((172, 184, 196, 208)):                       # tin soldiers
        x, z = pol(a, 13); g.box(x, 1, z, x, 2, z, 'blue_concrete'); g.box(x, 3, z, x, 4, z, 'red_concrete'); g.set(x, 5, z, 'white_terracotta'); g.set(x, 6, z, 'black_concrete'); g.set(x + 1, 4, z, 'chain[axis=y,waterlogged=false]')
    for i in range(7):                                                 # crystals and a mobile of stars
        x, z = pol(i * 51, 14); y = 27 + i % 3 * 3; g.ball(x, y, z, 1.6, ('yellow_concrete', 'light_blue_stained_glass', 'magenta_stained_glass')[i % 3]); [g.put(x, k, z, 'chain[axis=y,waterlogged=false]') for k in range(y + 2, 40)]
    ring3(g, (C, 40, C), 14, 'smooth_quartz', (0, 0), .5)


def brutality(g):
    """凄惨たる暴虐 (soot black and fire red; claws, marks; the oni's iron club, fists that crack the bedrock): 「暴虐の破砕場」. Something
    was built here once and it hit it. The ground is a crater, its plates tipped up round the rim like a crown; a fist
    of black stone as big as a gatehouse has been driven through from below; the iron club stands where it was let go;
    fire in every crack; what is left of a gate, and chains."""
    g.floor_block = 'minecraft:blackstone'
    r = g.rng
    ck = [r.uniform(0, 360) for _ in range(13)]
    ground(g, 26, lambda x, z, d, a: 'magma_block' if min(abs((a - c + 180) % 360 - 180) for c in ck) * d / 57 < .75 + .4 * math.sin(d) and d > 2 or abs(d - 9 - 1.5 * noise(x, z)) < .5 else M(g, ('blackstone', 'basalt[axis=y]', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks')), 40)
    st = ('blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'basalt[axis=y]')
    for k in range(22):                                                # the plates of the rim
        a = k * 360 / 22 + r.uniform(-4, 4)
        if 78 < a % 360 < 102:
            continue
        L, w = 10 + (k * 7) % 9, 3 + k % 2
        p = pol(a, 18.5); f = math.radians(a); tl = .62 + (k % 3) * .12
        for i in range(L * 2):
            for q in range(-w * 2, w * 2 + 1):
                u, v = i / 2, q / 2
                if abs(v) > w - max(0, u - L * .6) * .5 + noise(k, u * 3) * .8:
                    continue
                x = p[0] + math.cos(f) * u * math.cos(math.pi / 2 * tl) - math.sin(f) * v; z = p[1] + math.sin(f) * u * math.cos(math.pi / 2 * tl) + math.cos(f) * v; y = u * math.sin(math.pi / 2 * tl)
                for t in (0, 1):
                    g.set(x + math.cos(f) * t, y, z + math.sin(f) * t, 'magma_block' if t == 0 and (i + q * 3) % 13 == 0 else M(g, st))
    fx, fz = C, 9                                                      # the fist
    for y in range(0, 24):
        t = y / 23; R = 5.6 - 1.4 * math.sin(t * math.pi)
        for x, z, d, a in cells(R, fx + math.sin(y * .2), fz):
            g.set(x, y, z, 'magma_block' if min(abs((a - c + y * 4) % 360) for c in ck[:5]) < 5 else M(g, ('polished_blackstone', 'blackstone', 'black_concrete')))
    g.box(fx - 8, 24, fz - 6, fx + 8, 36, fz + 6, 'blackstone')
    for x in range(fx - 8, fx + 9):
        for y in range(24, 37):
            for z in (fz - 6, fz + 6):
                g.set(x, y, z, M(g, ('polished_blackstone', 'blackstone', 'black_concrete')))
    for k in range(4):                                                 # the fingers folded
        x0 = fx - 8 + k * 4
        g.box(x0, 34, fz - 5, x0 + 3, 39, fz + 8, 'black_concrete'); g.box(x0, 26, fz + 7, x0 + 3, 35, fz + 10, 'polished_blackstone'); g.box(x0 + 1, 34, fz + 11, x0 + 2, 35, fz + 11, 'magma_block')
        for y in range(26, 40):
            g.set(x0 + 3, y, fz + 10, 'blackstone'); g.set(x0 + 3, y, fz + 9, AIR) if y > 35 else None
        g.box(x0 + 1, 40, fz, x0 + 2, 41, fz + 3, 'gray_concrete')
        g.line((x0 + 1.5, 26, fz + 10), (x0 + 1.5, 23, fz + 7), 'iron_block', r=.6)
    g.box(fx + 8, 25, fz + 2, fx + 11, 31, fz + 11, 'black_concrete'); g.box(fx + 1, 27, fz + 11, fx + 10, 30, fz + 13, 'polished_blackstone')
    for i in range(46):                                                # the club
        t = i / 45; x, z = 45 - t * 3, 36 - t * 4; R = 3.6 * (1 - t * .72) if t < .72 else 1.1
        for px, pz, d, a in cells(R, x, z):
            g.set(px, i + 0, pz, 'iron_block' if t < .72 and i % 9 == 8 else 'polished_deepslate' if t < .72 else 'red_wool' if i % 3 else 'black_wool')
        if t < .7 and i % 5 == 2:
            for q in range(8):
                e = pol(q * 45 + i * 9, R + 1.6, x, z); g.ball(e[0], i, e[1], .5, 'iron_block')
    g.cyl(42, 32, 2, 46, 47, 'gold_block')
    for s in (-1, 1):                                                  # a gate that was
        x = C + s * 8; H = 17 if s < 0 else 9
        for y in range(1, H):
            g.box(x - 2, y, 47, x + 2 - (y > H - 4) * 2, y, 50, M(g, ('polished_blackstone_bricks', 'cracked_polished_blackstone_bricks')))
        cloth(g, x, 46, H - 2, 9, 3, 'red_wool', 'black_wool', 'x', 'gold_block')
    for k in range(3):                                                 # chains
        p = pol((200, 330, 140)[k], 22); [g.put(p[0] + (C + (k - 1) * 6 - p[0]) * i / 60, 16 + 12 * i / 60 - 6 * math.sin(i / 60 * math.pi), p[1] + (12 - p[1]) * i / 60, 'black_concrete' if i % 5 < 3 else 'gray_concrete') for i in range(61)]
    for i in range(26):                                                # boulders
        x, z = pol(r.uniform(0, 360), r.uniform(9.5, 17)); 
        if abs(x - C) > 3 or z < C:
            g.ball(x, 1, z, r.uniform(.6, 2.2), M(g, st))


def cursed_love(g):
    """邪沌の呪詛 (near-black and dusky rose; vines; the tragic puppet, white flowers that turn to black roses): 「悲劇の庭園劇場」. A garden
    theatre at dusk. On the left hand everything is still in white bloom; past the middle line it has turned. The stage
    at the north holds two great puppets hung by their strings from hands that come out of the dark - she in white, he in
    black - reaching, not touching; over the parterre a heart of iron, broken."""
    g.floor_block = 'minecraft:mossy_stone_bricks'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: ('smooth_quartz' if x < C else 'blackstone') if d < 8 or abs(x - C) < 2 and z > 30 else ('white_concrete' if x < C else 'black_concrete') if abs(d - 8.4) < .6 else 'moss_block' if x < C + noise(z, 3) * 2 else 'podzol[snowy=false]' if noise(x, z) > 0 else 'soul_soil', 44)
    def rose(x, y, z, c, l):
        g.ball(x, y, z, 1.4, l, only_empty=True)
        for q in range(4):
            p = pol(q * 90 + x * 30, 1.2, x, z); g.set(p[0], y + q % 2, p[1], c)
    for s in (-1, 1):                                                  # hedges cut in rings, pergolas of roses
        lf, fl = (LV('azalea'), 'white_wool') if s < 0 else (LV('dark_oak'), 'black_wool' if False else 'red_terracotta')
        for x, z, d, a in cells(25):
            if (x - C) * s > 3 and (abs(d - 12.5) < .8 or abs(d - 17) < .8) and not (a % 60 < 9):
                g.set(x, 1, z, lf); g.set(x, 2, z, lf if (x + z) % 4 else fl)
        for k in range(5):
            a = 90 - s * (28 + k * 27) if True else 0
            p, q = pol(a, 20), pol(a, 25)
            for t in range(25):
                u = t / 24 * math.pi; x = (p[0] + q[0]) / 2 + math.cos(u) * (q[0] - p[0]) / 2; z = (p[1] + q[1]) / 2 + math.cos(u) * (q[1] - p[1]) / 2; y = 1 + math.sin(u) * 9
                g.set(x, y, z, 'white_concrete' if s < 0 else 'polished_blackstone'); 
                if t % 4 == 0:
                    rose(x, y, z, fl, lf)
        for i in range(120):
            x, z = r.randint(3, 51), r.randint(18, 51)
            if (x - C) * s > 2 and g.empty(x, 1, z) and 8.8 < math.hypot(x - C, z - C) < 25 and any(k in (g.get(x, 0, z) or '') for k in ('moss', 'podzol')):
                g.set(x, 1, z, ('lily_of_the_valley', 'white_tulip', 'oxeye_daisy')[i % 3] if s < 0 else ('wither_rose', 'wither_rose', 'poppy')[i % 3])
    g.box(C - 19, 1, 3, C + 19, 3, 14, 'dark_oak_planks'); g.box(C - 19, 3, 3, C + 19, 3, 14, 'spruce_planks')    # the stage
    for x in range(C - 19, C + 20):
        g.set(x, 3, 15, stair('dark_oak_stairs', 'north')); g.set(x, 2, 15, 'dark_oak_planks'); g.set(x, 1, 15, 'dark_oak_planks')
        for y in range(4, 41):                                         # the frame
            u = abs(x - C); op = u < 16 and y < 30 + 4 * math.sqrt(max(0, 1 - (u / 16) ** 2))
            if not op and y < 39 - max(0, u - 12) * .5:
                for z in (12, 13):
                    g.set(x, y, z, 'gold_block' if (u == 16 or not op and u < 16 and y < 35) and z == 13 and (y % 3 or u < 16) else 'dark_oak_planks' if u % 4 else 'stripped_dark_oak_log[axis=y]')
            elif op:
                e = 16 - u + (y > 12) * -0
                if e < 5 - 2.6 * math.sin(min(1, max(0, (y - 8) / 22)) * math.pi):
                    g.set(x, y, 11 + x % 2, 'crimson_hyphae[axis=y]' if x % 3 else 'red_terracotta')
                g.set(x, y, 3, 'black_concrete' if x > C else 'purple_terracotta' if False else 'gray_concrete')
    def puppet(x, y, robe, dark, s):
        z = 8
        for i in range(12):                                            # skirt, bodice, head, arms
            R = 4.4 - i * .28
            for px, pz, d, a in cells(R, x, z):
                if d > R - 1.3 or i == 0:
                    g.set(px, y + i, pz, robe if int(a / 30) % 2 else dark)
        for i in range(12, 17):
            g.cyl(x, z, 1.4 + (i - 12) * .16, y + i, y + i, robe)
        g.sphere(x, y + 20, z, 2.8, 'white_terracotta' if s < 0 else 'gray_concrete'); g.set(x - s * 1, y + 21, z + 3, 'black_concrete'); g.set(x - s * 2, y + 20, z + 2, 'black_concrete')
        for i in range(8):
            g.ball(x + s * 1.6, y + 22 - i, z - 1, 2.0 - i * .1, 'light_gray_wool' if s < 0 else 'black_wool')
        h = [(x - s * 9, y + 17, z + 3), (x + s * 5, y + 8, z + 2)]
        for k, e in enumerate(h):
            m = (x - s * (4 if k == 0 else -4), y + (14 if k == 0 else 11), z + 2)
            g.line((x, y + 16, z), m, dark, r=.8); g.ball(*m, 1.1, 'gold_block'); g.line(m, e, 'white_terracotta' if s < 0 else 'gray_concrete', r=.7)
        for e in h + [(x, y + 23, z)]:
            for yy in range(int(e[1]) + 1, 37):
                g.put(e[0], yy, e[2], 'chain[axis=y,waterlogged=false]')
    puppet(C - 9, 5, 'white_wool', 'pink_wool', -1); puppet(C + 9, 5, 'black_wool', 'red_terracotta', 1)
    for s in (-1, 1):                                                  # the hands
        x = C + s * 9
        g.box(x - 4, 38, 7, x + 4, 40, 11, 'light_gray_concrete' if s < 0 else 'black_concrete'); g.curve([(x, 40, 9), (x + s * 5, 48, 6), (x + s * 9, 56, 3)], 'light_gray_concrete' if s < 0 else 'black_concrete', r0=2.6, r1=2.2)
        for k in range(4):
            g.line((x - 4 + k * 2.6, 38, 11), (x - 4 + k * 2.6, 35, 13), 'light_gray_concrete' if s < 0 else 'black_concrete', r=.7)
    for k in range(200):                                               # the heart
        t = k / 200 * TAU; hx = 16 * math.sin(t) ** 3; hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        s = -1 if hx < 0 else 1
        g.ball(C + hx * .5 + s * 1.6, 27 + hy * .5 - (s > 0) * 2, 33, 1.0, 'white_concrete' if s < 0 else 'polished_blackstone')
    for k in range(12):
        z_ = (1 if k % 2 else -1); g.ball(C - 1.6 + z_ * .8, 33 - k * 1.1, 33, .6, 'white_concrete'); g.ball(C + 1.6 + z_ * .8, 31 - k * 1.1, 33, .6, 'polished_blackstone')


def relentless_research(g):
    """戒進の研究 (white coat, mint; a monocle; the great syringe, surgical machines, the isolation ward): 「隔離研究棟」. A theatre of
    operation: the round, in white tile, under a lamp with nine eyes on its arm; behind glass, two floors of the ward look
    down on it all the way round; tanks of green with shapes asleep in them stand between; and over the north, slung in
    its gantry and aimed at the middle of the floor, the syringe."""
    g.floor_block = 'minecraft:smooth_quartz'
    MG, GL = 'cyan_terracotta', 'lime_stained_glass'
    ground(g, 26, lambda x, z, d, a: 'lime_concrete' if abs(d - 12) < .45 or abs(d - 7) < .4 else 'light_gray_concrete' if d < 25 and (x % 4 == 0 or z % 4 == 0) else 'smooth_quartz' if d < 12 else 'white_concrete', 40)
    for x, z, d, a in cells(26):                                       # the ward
        if d < 19 or 80 < a < 100:
            continue
        k = a % 18; e = min(k, 18 - k) * d / 57
        for y in range(1, 19):
            if y in (9, 18) or y == 1:
                s = 'smooth_quartz' if d < 20.4 or y != 1 else 'light_gray_concrete'
            elif d < 20:
                s = 'white_concrete' if e < .8 or y in (2, 10, 8, 17) else GL + '_pane' if False else 'light_blue_stained_glass' if y < 9 else 'white_stained_glass'
                if y < 6 and int(a / 18) in (1, 8, 11, 18) and e > 1.4:
                    s = AIR
            elif d > 25.2:
                s = 'white_concrete' if y not in (5, 14) or e < .8 else 'lime_stained_glass'
            elif e < .6 and d > 21:
                s = 'light_gray_concrete'
            else:
                s = AIR
            g.set(x, y, z, s)
        if d < 20.4:
            g.set(x, 19, z, 'iron_bars')
        elif abs(d - 23) < .6 and int(a) % 18 < 3:
            g.set(x, 19, z, 'sea_lantern')
    for k in range(20):                                                # beds, benches
        a = k * 18 + 9
        if 80 < a < 100:
            continue
        x, z = pol(a, 23.3); g.set(x, 2, z, 'white_wool' if k % 2 else 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]'); g.set(x, 10, z, ('bookshelf', 'cauldron', 'smooth_quartz')[k % 3])
        p = pol(a, 22.5); g.set(p[0], 8, p[1], 'sea_lantern'); g.set(p[0], 17, p[1], 'sea_lantern')
    for i, a in enumerate((25, 155, 205, 335, 60, 120)):               # the tanks
        x, z = pol(a, 15.5); x, z = round(x), round(z)
        g.cyl(x, z, 2.4, 1, 2, 'polished_deepslate'); g.cyl(x, z, 2, 3, 10, 'lime_stained_glass'); g.cyl(x, z, 2.4, 11, 12, 'polished_deepslate'); g.set(x, 13, z, 'iron_block')
        for y in range(3, 11):
            g.set(x, y, z, ('white_wool', 'lime_concrete', 'white_wool', 'white_terracotta')[(y + i) % 4] if 3 < y < 9 else 'sea_lantern'); g.set(x + 1, y, z, 'white_terracotta') if y in (6, 7) else None
        g.curve([(x, 13, z), (x, 20, z), pol(a, 21)[:1] + (20,) + pol(a, 21)[1:]], MG, r0=.6, r1=.6)
    ax, az = C, 4                                                      # the lamp on its arm
    g.box(C + 17, 1, 14, C + 19, 3, 16, 'polished_deepslate')
    g.curve([(C + 18, 3, 15), (C + 18, 26, 15), (C + 10, 29, 22), (C + 4, 25, C)], 'light_gray_concrete', r0=1.3, r1=.9)
    for x, z, d, a in cells(6, C, C):
        g.set(x, 22, z, 'light_gray_concrete' if d > 5 or (int(d) + int(a / 40)) % 2 else 'white_concrete'); g.set(x, 23, z, 'light_gray_concrete') if d < 4.5 else None
    for k in range(9):
        x, z = pol(k * 45, 3.6) if k < 8 else (C, C); g.set(x, 21, z, 'sea_lantern'); g.set(x, 22, z, 'sea_lantern')
    p, v = (C, 45, 2), (0, -.62, .55)                                  # the syringe
    n = math.sqrt(sum(q * q for q in v)); v = tuple(q / n for q in v)
    for i in range(0, 110):
        t = i / 2; c = tuple(p[j] + v[j] * t for j in range(3))
        if t < 3:
            R, s = 4.2, 'iron_block'
        elif t < 9:
            R, s = 1.1, 'light_gray_concrete'
        elif t < 10.5:
            R, s = 5.2, 'white_concrete'
        elif t < 27:
            R, s = 3.3, 'glass'
        elif t < 29:
            R, s = 2.6, 'white_concrete'
        elif t < 31:
            R, s = 1.3, 'light_gray_concrete'
        elif t < 42:
            R, s = .5, 'iron_block'
        else:
            break
        ri = int(R + 1)
        for dx in range(-ri, ri + 1):
            for dy in range(-ri, ri + 1):
                for dz in range(-ri, ri + 1):
                    along = dx * v[0] + dy * v[1] + dz * v[2]; d = math.sqrt(max(0, dx * dx + dy * dy + dz * dz - along * along))
                    if abs(along) < .6 and d <= R:
                        st = s
                        if s == 'glass':
                            st = 'light_gray_stained_glass' if d > R - 1 and int(t) % 4 else 'black_concrete' if d > R - 1 and dx > 1 else 'lime_stained_glass' if t > 14 else 'white_stained_glass'
                        g.set(c[0] + dx, c[1] + dy, c[2] + dz, st)
    for s in (-1, 1):                                                  # its gantry
        g.line((C + s * 9, 19, 4), (C + s * 6, 40, 6), 'polished_deepslate', r=.9); g.line((C + s * 9, 19, 14), (C + s * 6, 34, 11), 'polished_deepslate', r=.9); g.line((C + s * 6, 40, 6), (C + s * 6, 34, 11), 'polished_deepslate', r=.7)
    g.line((C - 6, 40, 6), (C + 6, 40, 6), 'polished_deepslate', r=.8); g.line((C - 6, 34, 11), (C + 6, 34, 11), 'polished_deepslate', r=.8)
    for s in (-1, 1):
        g.box(C + s * 9 - 1, 1, 34, C + s * 9 + 1, 2, 38, 'white_concrete'); g.box(C + s * 9 - 1, 3, 34, C + s * 9 + 1, 3, 35, 'lime_concrete')


def forbidden_arcana(g):
    """外悪の魔導 (ink and violet; tentacles, crystals; the parasite grimoire, circles that multiply by themselves): 「禁術の研究陣」. The
    book is open and is not to be read. It hangs, as big as a house, in four chains over the north; its writing has run
    out over the floor and up the seven monoliths that were meant to hold it; circles come off its pages one after the
    other and go up; from the gutter between the leaves something has put its arms out."""
    g.floor_block = 'minecraft:obsidian'
    ru = lambda x, z: (x * 13 + z * 29 + x * z) % 7 < 3
    ground(g, 26, lambda x, z, d, a: 'purple_concrete' if min(abs(d - q) for q in (6.5, 11, 13.4, 19, 21)) < .45 else 'amethyst_block' if 11 < d < 13.4 and ru(x, z) or 19 < d < 21 and ru(z, x) else 'magenta_concrete' if d < 11 and min((a + d * 9) % 60, 60 - (a + d * 9) % 60) * d / 57 < .5 else 'obsidian' if (x + z) % 2 else 'black_concrete', 46)
    bx, by, bz = C, 27, 6                                              # the book
    for u in range(-34, 35):
        for v in range(-24, 25):
            x, y = u / 2, v / 2
            if abs(x) > 16.5 or abs(y) > 11.5:
                continue
            cv = 3.2 * math.sin(min(1, abs(x) / 16.5) * math.pi * .8) + .6
            cover = abs(x) > 15.4 or abs(y) > 10.4
            px, py, pz = bx + x, by + y + abs(x) * .12, bz + cv * (1 if not cover else .5)
            if cover:
                g.set(px, py, pz - 1, 'crying_obsidian' if (int(x) + int(y)) % 5 == 0 else 'black_concrete'); g.set(px, py, pz - 2, 'gold_block' if abs(x) > 15.4 and abs(y) > 9 else 'purple_terracotta')
            else:
                ln = int(y) % 2 == 0 and 2 < abs(x) < 14 and abs(y) < 9 and (int(x * 1.7) * 7 + int(y) * 3) % 9 != 0
                cir = x > 2 and abs(math.hypot(x - 8, y - 2) - 5) < .6 or x > 2 and abs(math.hypot(x - 8, y - 2) - 2.4) < .5
                g.set(px, py, pz, 'purple_concrete' if cir else 'black_concrete' if ln and not (x > 2 and y > -4) else 'white_terracotta' if abs(x) > 1 else 'obsidian')
                for k in range(1, 3):
                    g.set(px, py, pz - k, 'white_terracotta' if abs(x) < 15 else 'black_concrete')
    g.ball(bx - 8, by + 1, bz + 4, 2.6, 'white_concrete'); g.ball(bx - 8, by + 1, bz + 6, 1.3, 'magenta_concrete'); g.set(bx - 8, by + 1, bz + 7, 'black_concrete')
    for k, (x, y) in enumerate(((-16, 13), (16, 13), (-16, -10), (16, -10))):    # its chains
        a = (200, 340, 185, 355)[k]; p = pol(a, 24); hy = 44 if k < 2 else 3
        for i in range(70):
            t = i / 69; g.put(bx + x + (p[0] - bx - x) * t, by + y + (hy - by - y) * t, bz + (p[1] - bz) * t, 'gray_concrete' if i % 6 < 4 else 'black_concrete')
    for k in range(7):                                                 # the arms
        s = -1 if k % 2 else 1; t = k / 6
        g.curve([(bx + s * .5, by + 6 - t * 14, bz + 2), (bx + s * (4 + k), by + 4 - t * 16, bz + 12), (bx + s * (13 + k), 8 + k, bz + 20 + k * 2), (bx + s * (8 + k * 1.6), 14 - k, bz + 27 + k * 2)], ('purple_terracotta', 'black_concrete', 'purple_concrete')[k % 3], r0=1.8, r1=.4)
    for k in range(7):                                                 # the monoliths
        a = (18, 45, 72, 108, 135, 162, 198)[k] if k < 6 else 340
        x, z = pol(a, 23); H = 17 + (k * 5) % 9
        for y in range(0, H):
            w = 2 if y < H - 3 else 1
            for u in range(-w, w + 1):
                for v in (-1, 0, 1):
                    f = math.radians(a); px, pz = x - math.sin(f) * u + math.cos(f) * v, z + math.cos(f) * u + math.sin(f) * v
                    g.set(px, y, pz, 'magenta_concrete' if v == -1 and abs(u) < 2 and (y * 5 + u * 3 + k) % 7 < 2 and 2 < y < H - 3 else 'obsidian' if (y + u) % 3 else 'crying_obsidian')
    for i, (y, R) in enumerate(((17, 9), (21, 7.4), (25, 6), (29, 4.8), (33, 3.8), (37, 3), (41, 2.2), (45, 1.6))):   # the circles
        ring3(g, (C + i * .4, y, C + 3 - i * .9), R, 'magenta_stained_glass' if i % 2 else 'purple_stained_glass', (.12 * i, .08 * i), .45, 'amethyst_block')
    for i in range(9):
        x, z = pol(i * 41 + 15, 16); [g.line((x, 0, z), (x + math.cos(i * 2 + k * 2.1) * 2.6, 4 + (i + k) % 4, z + math.sin(i * 2 + k * 2.1) * 2.6), 'amethyst_block' if k else 'purple_stained_glass', r=.6) for k in range(3)]


def fallen_savior(g):
    """救堕せし勇者 (ash gold and steel; a holy sword, marks; endless rising, the grey sanctuary): 「灰色の聖域」. What is left of the great
    chapel stands in ash: the apse with its tall lights and no roof, one row of the nave and the stumps of the other, an
    angel without a head still holding out her hands; and the sword, that came down through the vault, standing in the
    crossing with the light on it; at every pillar's foot, the swords of those who came before."""
    g.floor_block = 'minecraft:smooth_stone'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'polished_andesite' if abs(x - C) < 7 and noise(x, z) > -.35 and (x + z) % 2 else 'smooth_stone' if abs(x - C) < 7 and noise(x, z) > -.35 else 'light_gray_concrete_powder' if False else M(g, ('gravel' if False else 'tuff', 'andesite', 'light_gray_terracotta', 'cobblestone')) if noise(x, z, 2) < .3 else 'coarse_dirt', 44)
    st, tr = ('stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'andesite', 'mossy_stone_bricks'), 'polished_andesite'
    for x, z, d, a in cells(17, C, 17):                                # the apse
        if z > 17 or d < 14.6:
            continue
        k = (a % 25.7) / 25.7; e = abs(k - .5) * 2
        H = 34 - 16 * max(0, noise(a * .22, 1)) - (a < 205) * 9
        for y in range(1, int(H)):
            lan = e < .62 and 5 < y < 27 - (e * 5) ** 1.5
            g.set(x, y, z, (AIR if d > 16 or d < 15.4 else 'light_gray_stained_glass' if noise(x * 3, y * 2) > .1 else AIR) if lan else tr if e > .9 or y in (4, 28) else M(g, st))
        if e > .86 and d > 16.4:
            for k2 in (1, 2, 3):
                p = pol(a, 16.6 + k2, C, 17)
                for y in range(1, int(H) - 5 * k2):
                    g.set(p[0], y, p[1], M(g, st))
    for s in (-1, 1):                                                  # the nave
        for i, z in enumerate(range(20, 48, 7)):
            h = (27, 24, 27, 22)[i] if s < 0 else (13, 6, 9, 4)[i]
            pier(g, C + s * 11, z, 1, h, st, tr)
            if s < 0 and i < 3:
                for k in range(1, 7):
                    y = 15 + 6 * math.sqrt(max(0, 1 - ((k - 3.5) / 3.6) ** 2))
                    for yy in range(int(y), 27 - (i == 1) * k // 1):
                        g.set(C - 11, yy, z + k, M(g, st))
                    if 1 < k < 6:
                        g.set(C - 11, int(y) + 3, z + k, 'light_gray_stained_glass')
            if s < 0:                                                  # a rib that goes nowhere
                g.curve([(C - 11, h, z), (C - 9, h + 9, z), (C - 2 - i, h + 13 - i * 2, z)], M(g, st), r0=1., r1=.8)
            for k in range(3):                                         # swords at its foot
                blade(g, (C + s * (13 + k), 0, z + k - 1), (s * .1 * k, 1, .08 * (k - 1)), 6 + k % 2, .1, 'iron_block', 'iron_block', 'gray_concrete', gw=.8)
    for i in range(3):                                                 # drums of the fallen ones
        x0, z0 = C + 14 + i, 24 + i * 9
        for k in range(9):
            for y, zz, d, a in cells(1.6, 2, z0 + k * .3):
                g.set(x0 + k - 4, y, zz, tr if k % 4 == 0 else M(g, st))
    blade(g, (C, 1, 14), (.03, 1, .06), 56, 3.4, 'light_gray_concrete', 'white_concrete', 'gold_block', 'brown_terracotta', core='yellow_stained_glass', gw=9)
    for x, z, d, a in cells(6, C, 14):                                 # where it came down
        h = 3.2 * max(0, 1 - abs(d - 4.2) / 2) * (1 + noise(x * 2, z * 2))
        for y in range(1, int(h) + 1):
            g.put(x, y, z, M(g, st))
    ax, az = C + 17, 13                                                # the angel
    g.box(ax - 2, 1, az - 2, ax + 2, 4, az + 2, tr); robed(g, ax, 5, az, 18, ('smooth_stone', 'andesite'), 'smooth_stone', None, 'out')
    for y in range(20, 24):
        g.box(ax - 2, y, az - 2, ax + 2, y, az + 2, AIR)
    wing(g, ax - 1, 17, az - 2, -1, 11, 'smooth_stone', n=6); wing(g, ax + 1, 17, az - 2, 1, 7, 'smooth_stone', n=3)
    g.sphere(ax - 5, 2, az + 6, 1.8, 'smooth_stone')
    for i in range(160):
        x, z = pol(r.uniform(0, 360), r.uniform(8, 25)); 
        if g.empty(x, 1, z) and g.get(round(x), 0, round(z)):
            q = i % 8
            g.set(x, 1, z, M(g, st) if q == 0 else 'dead_bush' if q == 1 and 'dirt' in g.get(round(x), 0, round(z)) else 'cobblestone_slab[type=bottom,waterlogged=false]' if q in (2, 3) else 'gray_carpet' if q == 4 else 'light_gray_carpet')


def sweet_pact(g):
    """甘契の未怪 (smoke grey and honey gold; the scales of future debts, the honeyed contract): 「契約の天秤市」. The market opens when one
    is out of other ways. Its stalls go round in a ring and up the hill behind in terraces, striped, lit, full of jars;
    lanterns on strings from every ridge meet at the top of the great balance, whose pans hang either side of the way - in
    one a heap of gold, in the other nothing, and it is the empty one that is down."""
    g.floor_block = 'minecraft:polished_blackstone'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'honeycomb_block' if (abs(d - 8) < .5 or abs(d - 14.4) < .5) else 'gold_block' if d < 8 and min(a % 60, 60 - a % 60) * d / 57 < .4 else 'polished_blackstone' if d < 8 else 'smooth_stone' if (int(d) + int(a / 9)) % 3 else 'polished_andesite', 44)
    def stall(x, z, face, c, y0=1):
        dx, dz = DIRS[face]; sx, sz = abs(dz), abs(dx)
        for u in range(-3, 4):
            for v in range(-2, 3):
                px, pz = x + sx * u + dx * v, z + sz * u + dz * v
                g.set(px, y0 - 1, pz, 'dark_oak_planks')
                yy = y0 + 5 + (1 if v < 1 else 0) - (v == 2)
                g.set(px, yy, pz, c + '_wool' if u % 2 else 'white_wool')
                if abs(u) == 3 and abs(v) == 2:
                    for y in range(y0, yy):
                        g.set(px, y, pz, 'dark_oak_fence')
                if v == 1:
                    g.set(px, y0, pz, 'dark_oak_planks' if u % 3 else 'barrel[facing=up,open=false]'); g.set(px, y0 + 1, pz, ('honey_block', 'gold_block', 'candle[candles=3,lit=true,waterlogged=false]', 'decorated_pot', 'cake[bites=0]', 'honeycomb_block', 'raw_gold_block')[(u + 3 + x) % 7])
                if v == -2 and abs(u) < 3:
                    for y in range(y0, y0 + 5):
                        g.set(px, y, pz, 'dark_oak_planks' if y % 2 else 'bookshelf' if (u + y) % 3 else 'honey_block')
        g.set(x, y0 + 4, z, lantern(hanging=True)); g.set(x + sx * 3 + dx * 3, y0 + 3, z + sz * 3 + dz * 3, lantern(hanging=True)); g.set(x + sx * 3 + dx * 3, y0 + 4, z + sz * 3 + dz * 3, 'dark_oak_fence')
    for x, z, d, a in cells(26):                                       # the hill in terraces
        if 200 < a < 340 and d > 15:
            h = 4 if d < 20.5 else 9
            for y in range(1, h + 1):
                g.set(x, y, z, 'polished_blackstone_bricks' if y < h else 'smooth_stone')
            if abs(d - 15.6) < .5 or abs(d - 21) < .5:
                g.set(x, h + 1, z, 'blackstone_wall') if not 262 < a < 278 else None
    for i in range(9):                                                 # the stair up it
        for x in range(C - 2, C + 3):
            z = 14 - i; h = min(9, i + 1)
            g.set(x, h, z, stair('polished_blackstone_brick_stairs', 'north'))
            for y in range(1, h):
                g.set(x, y, z, 'polished_blackstone_bricks')
            for y in range(h + 1, h + 7):
                g.set(x, y, z, AIR)
    cl = ('orange', 'yellow', 'red', 'brown', 'orange', 'yellow')
    for i, (a, f) in enumerate(((20, 'west'), (-14, 'west'), (52, 'west'), (160, 'east'), (194, 'east'), (128, 'east'))):
        x, z = pol(a, 18.8); stall(round(x), round(z), f, cl[i])
    for i, (x, z, y) in enumerate(((C - 11, 11, 5), (C + 11, 11, 5), (C - 12, 5, 10), (C + 12, 5, 10))):
        stall(x, z, 'south', cl[i + 1], y)
    px, pz = C, 4                                                      # the balance
    g.cyl(px, pz, 3, 10, 11, 'polished_blackstone'); g.cyl(px, pz, 1.4, 12, 46, 'gold_block')
    for y in (18, 28, 38):
        g.cyl(px, pz, 2.2, y, y, 'honeycomb_block')
    g.ball(px, 48, pz, 2.4, 'gold_block'); g.set(px, 51, pz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    L, R = (C - 18, 48, 8), (C + 18, 41, 8)
    for i in range(80):
        t = i / 79; g.ball(L[0] + (R[0] - L[0]) * t, L[1] + (R[1] - L[1]) * t + 2.4 * math.sin(t * TAU), 4 + 4 * abs(t - .5) * 2, 1.2, 'gold_block' if i % 13 else 'honeycomb_block')
    for (x, y, z), pan, full in ((L, 26, True), (R, 15, False)):
        for k in range(4):
            q = pol(k * 90 + 45, 5, x, z + 2); g.line((x, y, z), (q[0], pan, q[1]), 'chain[axis=y,waterlogged=false]')
        for px2, pz2, d, a in cells(6, x, z + 2):
            for y2 in range(3):
                if d <= 6 - (2 - y2) * 1.6 and (d > 4.6 - (2 - y2) * 1.6 or y2 == 0):
                    g.set(px2, pan - 2 + y2, pz2, 'gold_block')
            if full:
                for y2 in range(int(4.6 - d * .8 + noise(px2 * 3, pz2 * 3))):
                    g.set(px2, pan - 1 + y2, pz2, ('raw_gold_block', 'gold_block', 'yellow_terracotta')[(px2 + y2 + pz2) % 3])
    for k in range(12):                                                # lanterns on their strings
        a = k * 30 + 15; e = pol(a, 23); y1 = 8 if not 200 < a < 340 else 17
        for i in range(60):
            t = i / 59; x, z = C + (e[0] - C) * t, 5 + (e[1] - 5) * t; y = 44 + (y1 - 44) * t - 7 * math.sin(t * math.pi)
            if math.hypot(x - C, z - C) > 6 or y > 17:
                g.put(x, y, z, 'dark_oak_fence' if False else 'iron_bars'); 
                if i % 7 == 3:
                    g.put(x, y - 1, z, 'shroomlight' if i % 2 else 'orange_stained_glass')
    for s in (-1, 1):                                                  # the contract, unrolled
        x = C + s * 8
        for i in range(13):
            for u in range(-2, 3):
                g.set(x + u, 13 - i if i < 12 else 1, 50, 'dark_oak_log[axis=x]' if i in (0,) else 'white_terracotta' if abs(u) == 2 or i % 2 else 'black_concrete' if (u + i * 3) % 5 else 'white_terracotta')
        g.set(x + 1, 3, 51, 'red_concrete'); g.set(x + 1, 2, 51, 'red_concrete'); g.set(x + 2, 3, 51, 'red_concrete')
        for y in range(1, 15):
            g.set(x - 3, y, 50, 'dark_oak_fence'); g.set(x + 3, y, 50, 'dark_oak_fence')
