"""stages_f.py: ten more of the gods' stages built anew (r113): Bahamut, Nun, Arcana, Eomaia, Demiurgos, Hakyoku, Shinra, Ain
Sof Aur, Angra Mainyu, Magna Mater. See stages_c.py."""
import math
from stage_kit import AIR, W, C, S, stair, slab, lantern, outward, OPP, DIRS
from kit_c import *
from stages_a import vring


def bahamut(g):
    """大海皇鯨 バハムート (a whale guardian; teal and sea green; fins, horns, coral; healing tides, the conch): 「珊瑚の海皇宮」, on the
    open sea. The whale has come up under the court: its back is the terrace at the north, its flukes stand out of the
    water behind, its breath a fountain over the hall of the shell; coral in every colour, a conch as big as a chapel."""
    g.floor_block = 'minecraft:prismarine_bricks'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'sea_lantern' if abs(d - 11.5) < .5 and int(a) % 24 < 6 else 'dark_prismarine' if abs(d - 11.5) < 1 or abs(d - 7) < .4 else 'prismarine_bricks' if d < 11.5 else 'water' if d < 23.6 and noise(x, z, 1) > -.05 and min(abs(x - C), 99) > 3 else 'prismarine' if d < 24 else 'prismarine_bricks', 36)
    for x, z, d, a in cells(26):
        if d > 24.6 and not 80 < a < 100:
            g.set(x, 1, z, 'prismarine_wall' if int(a) % 12 else 'sea_lantern')
    bk = ('cyan_terracotta', 'dark_prismarine', 'cyan_terracotta')
    for dx in range(-17, 18):                                          # the back
        for dz in range(-10, 11):
            for dy in range(0, 12):
                q = (dx / 17) ** 2 + (dz / 9.5) ** 2 + (dy / 9.5) ** 2
                if q <= 1:
                    g.set(C + dx, dy + 1, 11 + dz, 'prismarine_bricks' if dy > 7 and abs(dx) < 9 and abs(dz) < 6 else M(g, bk) if q > .7 else 'prismarine')
    for s in (-1, 1):                                                  # its flukes, its fins
        g.curve([(C + s * 2, 1, 3), (C + s * 2, 16, 1), (C + s * 6, 24, 2)], 'cyan_terracotta', r0=2.4, r1=1.8)
        for k in range(9):
            g.curve([(C + s * 3, 22 + k * .4, 2), (C + s * (11 + k), 25 + k * 1.1, 3), (C + s * (20 - k * .6), 21 + k * 1.7, 4 + k * .2)], 'dark_prismarine' if k % 3 else 'cyan_terracotta', r0=1.4, r1=.5)
        g.curve([(C + s * 15, 3, 14), (C + s * 21, 5, 20), (C + s * 23, 1, 28)], 'cyan_terracotta', r0=2.6, r1=.8)
    for k in range(13):                                                # the hall of the shell, on its back
        t = math.radians(180 * k / 12)
        for i in range(60):
            u = i / 59
            x, y = C + math.cos(t) * 12.5 * u, 10 + math.sin(t) * 15 * u
            for w in (-.5, .5):
                g.set(x - math.sin(t) * w, y + math.cos(t) * w, 10 - 4.5 * math.sin(u * math.pi * .5) + 1.2 * (k % 2), 'gold_block' if u > .95 else 'smooth_quartz' if k % 2 else 'pink_terracotta' if u < .5 else 'white_concrete')
    for x in range(C - 12, C + 13):
        for y in range(10, 26):
            u = math.hypot((x - C) / 12.5, (y - 10) / 15)
            if u < 1:
                g.put(x, y, 10 - 4.5 * math.sin(u * math.pi * .5) - .4, 'pink_concrete' if u < .4 else 'white_terracotta')
    g.sphere(C, 13, 11, 2.2, 'sea_lantern'); g.sphere(C, 13, 11, 2.6, 'white_stained_glass', shell=.8)
    for k in range(8):                                                 # its breath
        a = k * .785; g.curve([(C, 26, 6), (C, 40, 6), (C + math.cos(a) * 7, 41, 6 + math.sin(a) * 6), (C + math.cos(a) * 9, 30, 6 + math.sin(a) * 7)], 'light_blue_stained_glass' if k % 2 else 'white_stained_glass', r0=.9, r1=.4)
    for i in range(11):                                                # the stair up to it
        for x in range(C - 3, C + 4):
            z = 22 - i
            for y in range(1, 1 + i):
                g.set(x, y, z, 'prismarine_bricks')
            g.set(x, 1 + i, z, stair('prismarine_brick_stairs', 'north')) if i < 9 else None
            for y in range(2 + i, 8 + i):
                if i < 9:
                    g.set(x, y, z, AIR)
    kinds = ('tube', 'brain', 'bubble', 'fire', 'horn')                # the coral
    for i in range(34):
        x, z = pol(r.uniform(-60, 240), r.uniform(14, 23.5))
        if z < 24 and abs(x - C) < 18 or abs(x - C) < 7:
            continue
        k = kinds[i % 5]
        for b in range(3):
            a = b * 2.1 + i; g.curve([(x, 0, z), (x + math.cos(a), 3, z + math.sin(a)), (x + math.cos(a) * 3, 4 + (i + b) % 5, z + math.sin(a) * 3)], 'dead_%s_coral_block' % k if False else {'tube': 'blue_concrete', 'brain': 'pink_concrete', 'bubble': 'purple_concrete', 'fire': 'red_concrete', 'horn': 'yellow_concrete'}[k], r0=.8, r1=.4)
    for i in range(300):                                               # the conch
        t = i / 299; a = t * 3.6 * TAU; rr = 5.2 * (1 - t) + .3
        g.ball(43 + math.cos(a) * rr * .8, 5 + t * 13, 37 + math.sin(a) * rr * .8, 2.2 * (1 - t) + .5, 'white_terracotta' if i % 26 < 20 else 'orange_terracotta')
    g.sphere(39, 4, 41, 3, 'pink_concrete'); g.sphere(38, 4, 43, 2.4, AIR)
    for s in (-1, 1):
        for z in (44, 49):                                             # whale ribs over the way in
            g.curve([(C + s * 8, 0, z), (C + s * 9, 12, z), (C, 16, z)], 'bone_block[axis=y]', r0=1.3, r1=.7)


def nun(g):
    """天変万化 ヌン (ink black and violet; tentacles; the jester's staff, the thousand masks): 「千面の仮面劇場」. A playhouse with its
    back wall gone to the night: boxes in three rows round the pit, the great arch over the stage hung with crimson, and
    in the middle of it a face that is weeping on one side and laughing on the other, with every other face of his
    hanging on threads before it; out of the trap come the arms."""
    g.floor_block = 'minecraft:polished_blackstone'
    ground(g, 26, lambda x, z, d, a: 'purple_concrete' if (int(a / 30) + (d > 6)) % 2 and d < 12 else 'black_concrete' if d < 12 else 'gold_block' if d < 13 else 'dark_oak_planks' if int(d) % 2 else 'spruce_planks', 36)
    st, tr = ('dark_oak_planks', 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]'), 'gold_block'
    for x, z, d, a in cells(26):                                       # stalls, then the boxes
        if 190 < a < 350 or 82 < a < 98 and d < 26:
            continue
        if 14 < d < 21.6:
            h = int((d - 14) / 2) + 1
            for y in range(1, h + 1):
                g.set(x, y, z, 'dark_oak_planks' if y < h else 'red_wool' if int(d) % 2 else 'dark_oak_planks')
        elif d >= 21.6:
            for y in range(1, 26):
                lv = (y - 1) % 8
                k = a % 15
                post = min(k, 15 - k) * d / 57 < .6
                if d > 25.2:
                    s = 'gilded_blackstone' if y % 8 == 0 else 'polished_blackstone' if min(k, 15 - k) < 1.6 else 'red_stained_glass' if lv in (2, 3, 4) and abs(k - 7.5) < 1.6 else 'polished_blackstone_bricks'
                elif lv == 7 or y == 1:
                    s = 'gold_block' if d < 22.6 and y > 1 else 'dark_oak_planks'
                elif d < 22.6:
                    s = 'gilded_blackstone' if post else 'red_terracotta' if lv in (0,) else 'red_wool' if lv == 6 else 'crimson_hyphae[axis=y]' if lv == 5 and min(k, 15 - k) < 3 else AIR
                else:
                    s = AIR if not post else 'red_wool' if lv < 5 else AIR
                g.set(x, y, z, s)
            for y, s in ((26, 'gold_block'), (27, 'polished_blackstone_wall')):
                if d > 24.6 or y == 26:
                    g.set(x, y, z, s)
    for x in range(C - 17, C + 18):                                    # the arch of the stage
        for y in range(1, 34):
            u = abs(x - C)
            op = u <= 12 and y < 20 + 5 * math.sqrt(max(0, 1 - (u / 12.5) ** 2))
            if y > 31 - max(0, u - 11) * 1.6:
                continue
            for z in (11, 12, 13):
                rim = u <= 14 and not op and y < 22 + 6 * math.sqrt(max(0, 1 - (u / 14.6) ** 2))
                if not op:
                    g.set(x, y, z, 'gold_block' if rim and z == 13 else 'polished_blackstone_bricks' if (x + y) % 5 else 'gilded_blackstone')
            if op:                                                     # the curtain drawn aside, the swag over it
                f = 12 - u + (0 if y > 9 else -(9 - y) * .2)
                if f < 5.2 - 2.2 * math.sin(max(0, min(1, (y - 6) / 14)) * math.pi):
                    g.set(x, y, 11 + (x % 2), 'red_wool' if x % 3 else 'red_concrete')
                elif y > 19 + 2.4 * abs(math.sin(x * .55)):
                    g.set(x, y, 12, 'red_wool' if x % 3 else 'gold_block' if y < 21.5 else 'red_wool')
    for x in range(C - 14, C + 15):
        for z in range(2, 15):
            if z < 14 or abs(x - C) < 14:
                g.set(x, 1, z, 'dark_oak_planks'); g.set(x, 2, z, 'spruce_planks' if x % 2 else 'dark_oak_planks') if z < 14 else g.set(x, 2, z, stair('dark_oak_stairs', 'north'))
    def mask(cx, cy, z, r, kind, c0, c1, line):                        # a face, r high
        for dx in range(-r, r + 1):
            for dy in range(-r - 2, r + 1):
                w = r * .82 * math.sqrt(max(0, 1 - (dy / (r + 2.2 if dy < 0 else r + .3)) ** 2))
                if abs(dx) > w:
                    continue
                s = c0 if dx < 0 or kind != 'both' else c1
                k = kind if kind != 'both' else ('sad' if dx < 0 else 'glad')
                ex, ey = abs(dx) - r * .38, dy - r * .22
                if abs(ex) <= r * .24 and abs(ey - (ex * .5 if k == 'sad' else -ex * ex * .16) * (1 if k == 'sad' else 1)) <= max(.6, r * .13):
                    s = line
                m = dy + r * .42 - (dx * dx / r * .5 if k == 'glad' else -dx * dx / r * .5)
                if abs(m) <= max(.55, r * .11) and abs(dx) < r * .52:
                    s = line
                if k == 'sad' and abs(dx + r * .38) < .6 and -r * .3 < dy < r * .05:
                    s = 'light_blue_concrete'
                g.set(cx + dx, cy + dy, z + (1 if abs(dx) < w - 1.4 else 0), s)
    mask(C, 17, 5, 11, 'both', 'white_concrete', 'black_concrete', 'purple_concrete')
    for dy in range(-13, 12):
        g.set(C, 17 + dy, 7, 'gold_block') if dy % 4 == 0 else None
    for i, (x, y, r, k, a, b) in enumerate(((C - 9, 11, 3, 'glad', 'yellow_concrete', 0), (C + 9, 12, 3, 'sad', 'light_blue_concrete', 0), (C - 5, 27, 2, 'sad', 'pink_concrete', 0), (C + 6, 28, 2, 'glad', 'lime_concrete', 0), (C - 11, 21, 2, 'glad', 'red_concrete', 0), (C + 11, 20, 2, 'glad', 'orange_concrete', 0))):
        mask(x, y, 9, r, k, a, a, 'black_concrete')
        for yy in range(y + r + 1, 31):
            g.put(x, yy, 9, 'chain[axis=y,waterlogged=false]')
    for k in range(6):                                                 # the arms out of the trap
        s = -1 if k % 2 else 1
        g.curve([(C + s * (4 + k), 1, 11), (C + s * (8 + k * 1.5), 8, 16), (C + s * (15 + k), 13 + k, 20 + k), (C + s * (10 + k * 2), 9 + k * 2, 26 + k * 2)], 'purple_terracotta' if k % 3 else 'black_concrete', r0=1.6, r1=.4)
    for a in range(0, 181, 30):
        if a != 90:
            x, z = pol(a, 13.4); g.set(x, 1, z, 'gold_block'); g.set(x, 2, z, 'shroomlight')


def arcana(g):
    """運命流転 アルカナ (cream, white, gold; wings, a halo; the spindle staff, threads of fate, the cards): 「運命の糸車」. The wheel that
    spins what is to come, as high as a cathedral, and threads of gold drawn from it across the whole sky of the place to
    spindles standing round; under them a court laid out as a spread of cards, twelve that stand and one lying face up."""
    g.floor_block = 'minecraft:smooth_quartz'

    def f(x, z, d, a):
        for k in range(8):                                             # the spread
            ca = k * 45 + 22.5; px, pz = pol(ca, 14.5)
            u = (x - px) * math.cos(math.radians(ca)) + (z - pz) * math.sin(math.radians(ca)); v = -(x - px) * math.sin(math.radians(ca)) + (z - pz) * math.cos(math.radians(ca))
            if abs(u) < 5 and abs(v) < 3:
                if abs(u) > 4.2 or abs(v) > 2.3:
                    return 'gold_block'
                e = math.hypot(u, v)
                return ('red_concrete', 'blue_concrete', 'purple_concrete', 'yellow_concrete')[k % 4] if (e < 1.7 if k % 2 else abs(u) + abs(v) < 2) else 'white_concrete'
        return 'gold_block' if abs(d - 7) < .45 or abs(d - 25.4) < .7 else 'smooth_quartz' if d < 7 else 'white_terracotta' if (x + z) % 2 else 'smooth_sandstone'
    ground(g, 26, f, 40)
    wx, wy, wz = C, 23, 7                                              # the wheel
    vring(g, wx, wy, wz, 18, 'gold_block', 1.5); vring(g, wx, wy, wz, 14.5, 'smooth_quartz', .8); vring(g, wx, wy, wz + 1, 18, 'yellow_terracotta', .5)
    for k in range(12):
        t = k / 12 * TAU
        g.line((wx, wy, wz), (wx + math.cos(t) * 18, wy + math.sin(t) * 18, wz), 'gold_block' if k % 2 else 'smooth_quartz', r=.8)
        g.ball(wx + math.cos(t) * 18, wy + math.sin(t) * 18, wz + 1, 1.7, ('red', 'orange', 'yellow', 'lime', 'light_blue', 'purple')[k % 6] + '_concrete')
    g.ball(wx, wy, wz + 1, 3.6, 'gold_block'); g.ball(wx, wy, wz + 3, 2., 'shroomlight')
    for s in (-1, 1):
        g.line((wx + s * 12, 1, wz - 3), (wx, wy, wz - 2), 'smooth_quartz', r=1.3); g.line((wx + s * 12, 1, wz + 4), (wx, wy, wz + 2), 'smooth_quartz', r=1.3); g.box(wx + s * 12 - 2, 1, wz - 5, wx + s * 12 + 2, 2, wz + 6, 'quartz_bricks')
        for n in range(9):                                             # wings behind it
            t = math.radians(72 - n * 13); L = 25 - abs(n - 2) * 1.6
            g.line((wx + s * 8, wy + 10 - n * 2.2, 3), (wx + s * 8 + s * math.cos(t) * L * .72, wy + 10 - n * 2.2 + math.sin(t) * L * .8, 2), 'white_concrete' if n % 2 else 'smooth_quartz', r=.95)
    ring3(g, (wx, wy + 24, wz), 6, 'gold_block', (.2, 0), .7)
    for i, a in enumerate((8, 35, 62, 118, 145, 172, -16, 196)):       # spindles, the threads to them
        x, z = pol(a, 23.5); h = 15 + (i * 5) % 7
        g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'quartz_bricks'); g.line((x, 2, z), (x, h, z), 'smooth_quartz')
        for y in range(5, h - 1):
            g.ball(x, y, z, 1.5 * math.sin((y - 4) / (h - 5) * math.pi) + .3, 'gold_block' if y % 3 else 'yellow_terracotta')
        t = math.radians(i * 47); p = (wx + math.cos(t) * 17, wy + math.sin(t) * 17, wz + 1)
        for k in range(110):
            u = k / 109; q = (p[0] + (x - p[0]) * u, p[1] + (h - p[1]) * u - 5 * math.sin(u * math.pi), p[2] + (z - p[2]) * u)
            if math.hypot(q[0] - C, q[2] - C) > 6 or q[1] > 16:
                g.put(*q, 'gold_block' if k % 4 else 'yellow_stained_glass')
    for k in range(6):                                                 # cards standing
        a = (20, 50, 130, 160, 340, 200)[k]; x, z = pol(a, 19); dx, dz = -math.sin(math.radians(a)), math.cos(math.radians(a))
        for u in range(-2, 3):
            for y in range(1, 9):
                g.set(x + dx * u, y, z + dz * u, 'gold_block' if abs(u) == 2 or y in (1, 8) else ('red_concrete', 'blue_concrete', 'black_concrete')[k % 3] if abs(u) + abs(y - 4.5) < 2 else 'white_concrete')


def eomaia(g):
    """始祖神獣 エオマイア (tawny and olive; wings, antlers, claws; the beast-host, the horn of the first herds): 「始祖の獣巣」. A hollow
    in the first forest: standing stones painted with running beasts, the ribs of something older for a roof-tree, a nest
    of whole trunks at the north where it sleeps, and over the nest the antlers it cast, tall as oaks and hung with moss."""
    g.floor_block = 'minecraft:coarse_dirt'
    r = g.rng
    ground(g, 26, lambda x, z, d, a: 'coarse_dirt' if d < 9 + noise(x, z) * 3 else 'podzol[snowy=false]' if noise(x, z, 4) > .15 else 'grass_block[snowy=false]' if noise(x, z, 4) > -.3 else 'moss_block', 40)
    for k in range(13):                                                # the stones
        a = 90 + 14 + k * 27.4
        if 240 < a % 360 < 300:
            continue
        x, z = pol(a, 20); h = 10 + (k * 5) % 6; f = math.radians(a)
        for u in range(-2, 3):
            for v in range(-1, 2):
                for y in range(0, h - abs(u) // 2 - (k % 3 == 0) * (u > 0)):
                    px, pz = x - math.sin(f) * u + math.cos(f) * v, z + math.cos(f) * u + math.sin(f) * v
                    paint = v == -1 and 2 < y < h - 2 and ((y * 3 + u * 5 + k) % 7 == 0 or abs(y - 6 - u * (1 if k % 2 else -1) * .5) < .6)
                    g.set(px, y, pz, ('red_terracotta' if k % 2 else 'orange_terracotta') if paint else M(g, ('stone', 'andesite', 'mossy_cobblestone', 'tuff')))
        if k % 3 == 1:                                                 # a lintel to the next
            q = pol(a + 27.4, 20); n = 14
            for i in range(n + 1):
                for v in (-1, 0, 1):
                    g.ball(x + (q[0] - x) * i / n, 15, z + (q[1] - z) * i / n, 1., M(g, ('stone', 'andesite', 'mossy_cobblestone')))
    for i in range(26):                                                # the nest
        a = i * 27 + (i % 3) * 9; rr = 8.5 + (i % 4) * .7; y = 1 + (i // 7) * 1.3
        p, q = pol(a, rr, C, 10), pol(a + 62, rr, C, 10)
        if 60 < a % 360 < 90 and i > 6:
            continue
        g.line((p[0], y, p[1]), (q[0], y + (i % 3) * .8, q[1]), ('stripped_oak_wood[axis=y]', 'dark_oak_wood[axis=y]', 'oak_wood[axis=y]', 'spruce_wood[axis=y]')[i % 4], r=1.1)
    for x, z, d, a in cells(7.4, C, 10):
        g.set(x, 1, z, 'hay_block' if (x + z) % 3 else 'moss_block')
        if d < 3 and d > 1.9:
            g.set(x, 2, z, 'white_wool')
    for (x, z) in ((C - 2, 8), (C + 2, 9), (C, 12)):                   # eggs
        g.sphere(x, 3.2, z, 1.7, 'smooth_sandstone', squash=1.3)
    for s in (-1, 1):                                                  # the antlers
        main = [(C + s * 8, 1, 6), (C + s * 20, 10, 3), (C + s * 21, 30, 8), (C + s * 11, 50, 20)]
        g.curve(main, 'stripped_oak_wood[axis=y]', r0=2.4, r1=.7)
        for i, t in enumerate((.3, .45, .6, .72, .85)):
            w = list(main)
            while len(w) > 1:
                w = [tuple(u + (v - u) * t for u, v in zip(w[j], w[j + 1])) for j in range(len(w) - 1)]
            p = w[0]; L = 11 - i * 1.2
            g.curve([p, (p[0] + s * (4 - i), p[1] + L * .4, p[2] + 2), (p[0] + s * (2 - i * 1.5), p[1] + L, p[2] + 4 - i * 2)], 'stripped_oak_wood[axis=y]', r0=1.2, r1=.4)
            for k in range(3 + i % 2):
                for y in range(1, 5 + (i + k) % 4):
                    g.put(p[0] + k - 1, p[1] - y - 1, p[2] + (k % 2), 'moss_block' if y < 3 else 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
    for (x, z, h) in ((8, 42, 16), (47, 40, 18), (6, 24, 14)):
        bigtree(g, x, 1, z, h, 'dark_oak_wood[axis=y]', ('oak_leaves[distance=1,persistent=true,waterlogged=false]', 'oak_leaves[distance=1,persistent=true,waterlogged=false]', 'azalea_leaves[distance=1,persistent=true,waterlogged=false]'), 6, 5, 1.7, .6, 3.6, k=x)
    bx, bz = 44, 26                                                    # an elder's skull and spine
    for dx in range(-4, 5):
        for dy in range(-3, 4):
            for dz in range(-6, 7):
                if (dx / (4 if dz < 1 else 2.6)) ** 2 + (dy / 3.2) ** 2 + (dz / 6) ** 2 <= 1:
                    g.set(bx + dx, 3 + dy, bz + dz, 'bone_block[axis=z]')
    for s in (-1, 1):
        g.ball(bx + s * 2.6, 5, bz + 1, 1.1, 'black_concrete'); g.curve([(bx + s * 3, 6, bz - 3), (bx + s * 8, 9, bz - 5), (bx + s * 7, 15, bz)], 'bone_block[axis=y]', r0=1.1, r1=.4)
    for i in range(130):
        x, z = r.randint(3, 51), r.randint(3, 51)
        if g.empty(x, 1, z) and any(k in (g.get(x, 0, z) or '') for k in ('grass_block', 'moss', 'podzol')):
            g.set(x, 1, z, ('short_grass', 'fern', 'dandelion', 'oxeye_daisy', 'azalea')[i % 5])


def demiurgos(g):
    """空創龍王 デミウルゴス (a proud dragon; black and violet; wings, horns, gems; the star gate, small universes): 「星門の創界」, in the
    End. A slab of night with stars in it; the gate, a ring broader than the slab is deep, its gems lit, and through it
    another sky; before it his sword as a pillar; hung round about in cages of gold, the small worlds he is trying."""
    g.floor_block = 'minecraft:obsidian'
    r = g.rng
    st = {(r.randint(2, 52), r.randint(2, 52)): r.choice(('sea_lantern', 'white_concrete', 'light_blue_concrete')) for _ in range(120)}
    ground(g, 26, lambda x, z, d, a: 'amethyst_block' if abs(d - 25.4) < .7 or abs(d - 8) < .45 else st.get((x, z)) or ('purple_concrete' if noise(x * .7, z * .7, 7) > .42 else 'blue_concrete' if noise(x * .7, z * .7, 7) > .25 else 'obsidian' if (x + z) % 2 else 'black_concrete'), 44)
    for x, z, d, a in cells(26):                                       # the slab hangs in points
        n = int(max(0, (3 + 3 * noise(x * 2, z * 2, 3)) * (1 - d / 27) + 1))
        if d > 24.6 and int(a) % 10 < 4 and not 78 < a < 102:
            g.set(x, 1, z, 'purpur_block'); g.set(x, 2, z, 'purpur_pillar[axis=y]') if int(a) % 30 < 4 else None
    gx, gy, gz = C, 25, 7                                              # the gate
    vring(g, gx, gy, gz, 21, 'obsidian', 2.2); vring(g, gx, gy, gz + 2, 21, 'purpur_block', 1.); vring(g, gx, gy, gz + 1, 18.4, 'crying_obsidian', .8)
    for k in range(9):
        t = k / 9 * TAU + math.pi / 2; p = (gx + math.cos(t) * 21, gy + math.sin(t) * 21)
        g.ball(p[0], p[1], gz + 2, 2.6, 'gold_block'); g.ball(p[0], p[1], gz + 4, 1.5, ('magenta_stained_glass', 'light_blue_stained_glass', 'purple_stained_glass')[k % 3]); g.set(p[0], p[1], gz + 3, 'sea_lantern')
    for x in range(gx - 18, gx + 19):                                  # the other sky
        for y in range(gy - 18, gy + 19):
            d = math.hypot(x - gx, y - gy)
            if d < 17.6 and y > 0:
                a = math.atan2(y - gy, x - gx); sw = math.sin(a * 3 + d * .55)
                if d < 3:
                    g.set(x, y, gz, 'sea_lantern')
                elif sw > .35:
                    g.set(x, y, gz, 'purple_stained_glass' if d > 9 else 'magenta_stained_glass')
                elif sw < -.75:
                    g.set(x, y, gz, 'light_blue_stained_glass')
                elif (x * 7 + y * 11) % 53 == 0:
                    g.set(x, y, gz, 'sea_lantern')
    for s in (-1, 1):                                                  # dragons' heads at its foot
        g.box(C + s * 19 - 3, 1, gz - 3, C + s * 19 + 3, 6, gz + 5, 'obsidian'); g.box(C + s * 19 - 2, 5, gz + 4, C + s * 19 + 2, 10, gz + 9, 'black_concrete'); g.box(C + s * 19 - 1, 5, gz + 10, C + s * 19 + 1, 8, gz + 14, 'black_concrete')
        for q in (-1, 1):
            g.set(C + s * 19 + q * 2, 9, gz + 9, 'magenta_concrete'); g.curve([(C + s * 19 + q * 2, 10, gz + 6), (C + s * 19 + q * 5, 15, gz + 3), (C + s * 19 + q * 3, 20, gz + 6)], 'purpur_block', r0=1., r1=.4)
        for q in range(-1, 2, 2):
            g.set(C + s * 19 + q, 4, gz + 13, 'quartz_block')
    blade(g, (C + 15, 1, 35), (-.1, 1, .05), 38, 2.6, 'black_concrete', 'purple_concrete', 'gold_block', 'purpur_pillar[axis=y]', core='magenta_stained_glass', gw=6)
    worlds = (('lime_concrete', 'blue_concrete'), ('orange_concrete', 'red_concrete'), ('white_concrete', 'light_blue_concrete'), ('yellow_concrete', 'brown_concrete'), ('magenta_concrete', 'purple_concrete'))
    for i, (x, y, z, rr) in enumerate(((8, 13, 30, 3.4), (46, 19, 22, 3.), (11, 24, 45, 2.6), (43, 12, 46, 2.8), (6, 30, 20, 2.4))):
        for dx in range(-4, 5):
            for dy in range(-4, 5):
                for dz in range(-4, 5):
                    if dx * dx + dy * dy + dz * dz <= rr * rr:
                        g.set(x + dx, y + dy, z + dz, worlds[i][0 if noise(dx * 2 + i * 9, dz * 2 + dy * 2) > 0 else 1])
        ring3(g, (x, y, z), rr + 1.8, 'gold_block', (.5, i), .4); ring3(g, (x, y, z), rr + 1.8, 'gold_block', (math.pi / 2, i), .4)
    for i in range(20):
        x, z = pol(i * 77, 14 + i % 10); g.line((x, 0, z), (x + math.cos(i) * 1.5, 2 + i % 4, z + math.sin(i) * 1.5), 'amethyst_block' if i % 2 else 'purple_stained_glass', r=.5)


def hakyoku(g):
    """無窮覇帝 覇極 (small, proud; black and hot pink; mechanical claws, devouring cannons; evolves from death): 「覇帝の捕食要塞」, in a
    cavern of the Nether. The fortress is a jaw. Its lower teeth are the wall of the yard, its upper hang from the roof;
    behind them a throat lit red and pink, the throne at the back of it; four claws on jointed arms reach in over the
    field, and guns look out between the teeth."""
    g.floor_block = 'minecraft:polished_blackstone'
    g.cavern = (27, 42)
    ground(g, 26, lambda x, z, d, a: 'magenta_concrete' if min(a % 45, 45 - a % 45) * d / 57 < .55 and d > 5 or abs(d - 12) < .4 else 'gilded_blackstone' if abs(d - 5.5) < .4 else 'polished_blackstone_bricks' if (int(d / 2) + int(a / 15)) % 2 else 'polished_blackstone', 38)
    bk, tr = ('polished_blackstone_bricks', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks'), 'polished_blackstone'
    for x, z, d, a in cells(26):                                       # the lower jaw
        if d > 23.4 and not 80 < a < 100:
            h = 7 + (a > 180) * 3
            for y in range(1, h):
                g.set(x, y, z, 'magenta_concrete' if y == h - 2 and int(a) % 9 < 5 else M(g, bk) if y < h - 1 else tr)
    for k in range(20):
        a = k * 18 + 9
        if 80 < a < 100:
            continue
        x, z = pol(a, 23.5); H = 9 if k % 2 else 6
        for i in range(H):
            q = pol(a, 23.5 - i * .35); g.ball(q[0], 7 + (a > 180) * 3 + i, q[1], 1.7 * (1 - i / H) + .3, 'iron_block' if i > H * .4 else 'light_gray_concrete')
        for i in range(H + 3):                                         # and the upper
            q = pol(a + 9, 21 - i * .3); g.ball(q[0], 34 - i * 1.1, q[1], 1.9 * (1 - i / (H + 3)) + .3, 'iron_block' if i > H * .5 else 'polished_blackstone')
    for x in range(C - 14, C + 15):                                    # the throat
        for y in range(1, 33):
            u = math.hypot((x - C) / 14, (y - 13) / 19)
            if u <= 1 and y >= 1:
                for z in range(1, 11):
                    v = u + (10 - z) * .032
                    if v > .97:
                        g.set(x, y, z, 'crimson_nylium' if False else 'red_nether_bricks' if z % 3 else 'magenta_terracotta')
                    elif z == 1:
                        g.set(x, y, z, 'magenta_stained_glass' if (x + y) % 2 else 'pink_stained_glass'); 
                    else:
                        g.set(x, y, z, AIR)
            elif u <= 1.14:
                for z in range(4, 12):
                    g.set(x, y, z, 'polished_blackstone' if z < 11 else 'gilded_blackstone')
    for k in range(5):                                                 # a stair and the seat
        g.box(C - 5 + k // 2, 1 + k, 3, C + 5 - k // 2, 1 + k, 9 - k, tr); [g.set(x, 1 + k, 10 - k, stair('polished_blackstone_stairs', 'north')) for x in range(C - 5 + k // 2, C + 6 - k // 2)]
    g.box(C - 2, 6, 3, C + 2, 16, 3, 'black_concrete'); g.box(C - 1, 6, 4, C + 1, 6, 5, 'magenta_concrete')
    for s in (-1, 1):
        g.curve([(C + s * 3, 6, 3), (C + s * 6, 14, 3), (C + s * 2, 22, 4)], 'iron_block', r0=1.1, r1=.4); g.box(C + s * 2, 6, 4, C + s * 2, 8, 5, 'black_concrete')
    for a in (38, 142, 218, 322):                                      # the claws
        p0, p1, p2, p3 = pol(a, 22), pol(a, 24), pol(a, 16), pol(a, 11)
        g.cyl(p0[0], p0[1], 3, 1, 4, 'black_concrete'); g.cyl(p0[0], p0[1], 2, 5, 6, 'magenta_concrete')
        g.line((p0[0], 5, p0[1]), (p1[0], 17, p1[1]), 'polished_blackstone', r=1.7); g.ball(p1[0], 18, p1[1], 2.6, 'black_concrete'); g.ball(p1[0], 18, p1[1], 1.2, 'magenta_concrete')
        g.line((p1[0], 18, p1[1]), (p2[0], 25, p2[1]), 'polished_blackstone', r=1.4); g.ball(p2[0], 25, p2[1], 2.2, 'black_concrete')
        for q in (-1, 0, 1):
            e = pol(a + q * 26, 9.5); m = pol(a + q * 20, 14)
            g.curve([(p2[0], 25, p2[1]), (m[0], 24, m[1]), (e[0], 16.6, e[1])], 'iron_block', r0=1.2, r1=.4)
        g.line((p0[0] * .96 + C * .04, 5, p0[1] * .96 + C * .04), (p2[0], 24, p2[1]), 'magenta_stained_glass')
    for a in (12, 168, 60, 120):                                       # the guns
        x, z = pol(a, 22.5); q = pol(a, 13.5); g.ball(x, 9, z, 2.6, 'black_concrete'); g.line((x, 9, z), (q[0], 10.5, q[1]), 'polished_blackstone', r=1.3); g.ball(q[0], 10.5, q[1], 1.6, 'magenta_concrete'); g.set(*pol(a, 12)[:1], 10.5, pol(a, 12)[1], 'shroomlight')


def shinra(g):
    """万物天敵 シンラ (black hair, ivory, rose; horns; the parasol, the red-moon step, one silent thrust): 「紅月の狩場」. A garden kept
    for one kind of evening: the red moon comes up behind the hill, large; maples as red under it; a still pond with
    a crooked bridge, a tea house on its stilts, parasols left open on the raked sand, and lilies, lilies."""
    g.floor_block = 'minecraft:smooth_stone'
    r = g.rng

    def f(x, z, d, a):
        if math.hypot((x - 40) / 9, (z - 36) / 8) < 1 or math.hypot((x - 45) / 6, (z - 27) / 6) < 1:
            return 'water'
        if abs(x - C - 2 * math.sin(z * .25)) < 1.7 and z > 32:
            return 'polished_andesite' if (z // 2 + x) % 3 else 'stone_bricks'
        return 'smooth_quartz' if d < 11 and int(d) % 2 else 'calcite' if d < 11 else 'moss_block' if noise(x, z, 6) > -.05 else 'podzol[snowy=false]'
    ground(g, 26, f, 44)
    mx, my, mz, R = C - 3, 33, 4, 17                                   # the moon
    for x in range(mx - R, mx + R + 1):
        for y in range(my - R, my + R + 1):
            d = math.hypot(x - mx, y - my)
            if d <= R + .3:
                cr = noise(x * 1.1, y * 1.1, 2) > .38
                g.set(x, y, mz - 1 if d > R * .8 else mz, 'red_concrete' if not cr else 'red_terracotta'); g.set(x, y, mz - 2, 'shroomlight') if (x + y) % 4 == 0 and d < R - 1 else None
                if d < R * .93 and (x * 3 + y * 5) % 7 == 0:
                    g.set(x, y, mz if d <= R * .8 else mz - 1, 'red_stained_glass')
    for x, z, d, a in cells(26):                                       # the hill
        if z < 17:
            h = (17 - z) * .62 + noise(x, z, 3) * 2.2 - abs(x - C) * .1
            for y in range(1, int(h)):
                g.set(x, y, z, 'moss_block' if y >= int(h) - 1 else M(g, ('stone', 'andesite', 'cobblestone')))
    red = ('red_concrete_powder' if False else 'red_wool', 'nether_wart_block', 'red_wool', 'red_terracotta')
    for (x, z, h, k) in ((9, 18, 13, 1), (44, 15, 15, 2), (6, 45, 12, 3), (48, 46, 11, 4)):
        bigtree(g, x, 1 + (3 if z < 17 else 0), z, h, 'dark_oak_wood[axis=y]', red, 7, 6, 1.4, .5, 3.4, k=k, lean=(2 if x < C else -2, 1), roots=4)
    for i in range(17):                                                # the bridge
        t = i / 16; y = 1 + 3.2 * math.sin(t * math.pi); z = 34 + (2 if .3 < t < .7 else 0)
        for q in (0, 1, 2):
            g.set(32 + i, y, z + q, 'red_terracotta' if False else 'crimson_planks'); 
        for q in (-1, 3):
            g.set(32 + i, y + 1, z + q, 'crimson_fence'); g.set(32 + i, y, z + q, 'crimson_slab[type=top,waterlogged=false]')
    for x in range(4, 14):                                             # the tea house on its stilts
        for z in range(27, 36):
            if x in (4, 13) and z in (27, 35):
                for y in range(1, 9):
                    g.set(x, y, z, 'dark_oak_log[axis=y]')
            g.set(x, 3, z, 'spruce_planks')
            if x in (4, 13) or z in (27, 35):
                g.set(x, 4, z, 'dark_oak_fence') if not (x == 13 and 30 < z < 33) else None
                if z == 27 or x == 4:
                    for y in range(4, 8):
                        g.set(x, y, z, 'white_wool' if (x + z) % 3 else 'dark_oak_log[axis=y]')
    for i in range(6):
        for x in range(2 + i, 16 - i):
            for z in range(25 + i, 38 - i):
                if x in (2 + i, 15 - i) or z in (25 + i, 37 - i):
                    g.set(x, 8 + int(i * .8), z, 'deepslate_tiles')
    for i in range(3):
        for z in range(30, 33):
            g.set(14 + i, 3 - i, z, stair('spruce_stairs', 'west'))
    for (x, z, c) in ((18, 25, 'red'), (36, 21, 'pink'), (20, 40, 'white')):   # parasols
        for y in range(1, 7):
            g.set(x, y, z, 'dark_oak_fence')
        for px, pz, d, a in cells(3.6, x, z):
            g.set(px, 7 - int(d * .45), pz, c + '_wool' if int(a / 45) % 2 or d < 1 else 'white_wool' if c != 'white' else 'red_wool')
        g.set(x, 8, z, 'gold_block')
    g.line((C + 13, 0, 46), (C + 13, 27, 46), 'iron_block'); g.ball(C + 13, 27, 46, 1.1, 'gold_block'); g.set(C + 13, 24, 45, 'red_wool'); g.set(C + 13, 23, 45, 'red_wool')     # the needle
    for i in range(420):
        x, z = r.randint(2, 52), r.randint(2, 52)
        y = next((k for k in range(12, -1, -1) if not g.empty(x, k, z)), 0)
        if any(k in (g.get(x, y, z) or '') for k in ('moss', 'podzol')) and math.hypot(x - C, z - C) < 25.4 and y < 11:
            g.set(x, y + 1, z, ('red_tulip', 'poppy', 'poppy', 'red_tulip', 'crimson_roots')[i % 5] if False else ('red_tulip', 'poppy', 'poppy', 'fern')[i % 4])
    for z in (50, 45, 40):
        for s in (-1, 1):
            x = C + 2 * math.sin(z * .25) + s * 4; g.set(x, 1, z, 'stone_bricks'); g.set(x, 2, z, 'stone_brick_wall'); g.set(x, 3, z, 'smooth_stone'); g.set(x, 4, z, lantern()); g.set(x, 5, z, 'stone_brick_slab[type=bottom,waterlogged=false]')


def ain_sof_aur(g):
    """全界支配 アインソフオウル (lavender and white; a crown; branching worlds, the mirror of worlds): 「無限分岐の玉座」. The tree of what
    might have been: its trunk of white stone rises behind the throne and parts, and parts again, five times over, a small
    gate of light on every tip; mirrors stand round the court, each with another day in it."""
    g.floor_block = 'minecraft:smooth_quartz'

    def f(x, z, d, a):                                                 # the branching drawn in the floor
        n = 1 if d < 7 else 6 if d < 12 else 12 if d < 18 else 24
        k = (a % (360 / n)) if n > 1 else 99
        return 'purple_concrete' if n > 1 and min(k, 360 / n - k) * d / 57 < .55 or min(abs(d - q) for q in (7, 12, 18, 25)) < .4 else 'white_concrete' if (int(d) + int(a / 12)) % 2 else 'smooth_quartz' if d < 18 else 'purpur_block'
    ground(g, 26, f, 46)
    tips = []

    def branch(p, v, L, r, n):
        q = tuple(a + b * L for a, b in zip(p, v))
        m = tuple((a + b) / 2 + (0, 1.2, 0)[i] for i, (a, b) in enumerate(zip(p, q)))
        g.curve([p, m, q], 'smooth_quartz' if n > 2 else 'white_concrete' if n > 1 else 'purpur_block', r0=r, r1=r * .72)
        if n == 0:
            tips.append(q); return
        for s in (-1, 1):
            t = .52 - .03 * n
            a = math.atan2(v[1], v[0]) + s * t; dz = v[2] + .10 * s * (1 if n % 2 else -1) + .05
            branch(q, (math.cos(a) * .96, max(-.05, math.sin(a) * .96), dz), L * .8, r * .72, n - 1)
    branch((C, 1, 8), (0, 1, 0), 15, 3.2, 4)
    for i, (x, y, z) in enumerate(tips):                               # the gates
        for k in range(20):
            t = k / 20 * TAU; g.set(x + math.cos(t) * 1.9, y + 1.5 + math.sin(t) * 1.9, z, 'gold_block')
        g.ball(x, y + 1.5, z, 1.1, ('light_blue', 'magenta', 'lime', 'orange', 'yellow', 'cyan')[i % 6] + '_stained_glass'); g.set(x, y + 1.5, z, 'sea_lantern')
    for k in range(7):                                                 # roots
        a = -30 + k * 40; p = pol(a, 12, C, 9); g.curve([(C, 4, 8), (C + (p[0] - C) * .5, 2, 8 + (p[1] - 8) * .5), (p[0], 0, p[1])], 'smooth_quartz', r0=1.7, r1=.5)
    for k in range(3):                                                 # the throne
        g.box(C - 5 + k, 1 + k, 9, C + 5 - k, 1 + k, 16 - k, 'smooth_quartz' if k % 2 else 'purpur_block')
        for x in range(C - 5 + k, C + 6 - k):
            g.set(x, 1 + k, 17 - k, stair('purpur_stairs' if k % 2 == 0 else 'smooth_quartz_stairs', 'north'))
    g.box(C - 2, 4, 11, C + 2, 4, 13, 'purple_concrete'); g.box(C - 3, 4, 11, C - 3, 7, 13, 'gold_block'); g.box(C + 3, 4, 11, C + 3, 7, 13, 'gold_block')
    for x in range(C - 3, C + 4):
        for y in range(4, 16 - abs(x - C)):
            g.set(x, y, 10, 'gold_block' if abs(x - C) == 3 or y == 15 - abs(x - C) else 'purple_concrete')
    for k, a in enumerate((-18, 12, 42, 70, 110, 138, 168, 198)):      # the mirrors
        x, z = pol(a, 22.5); dx, dz = -math.sin(math.radians(a)), math.cos(math.radians(a))
        for u in range(-3, 4):
            for y in range(1, 15):
                q = math.hypot(u / 3.3, (y - 8) / 6.6)
                if q <= 1.06:
                    g.set(x + dx * u, y, z + dz * u, 'gold_block' if q > .84 else ('light_blue_concrete' if y > 8 else 'lime_concrete', 'orange_concrete' if y > 7 else 'purple_concrete', 'black_concrete' if (u + y) % 4 else 'white_concrete', 'white_concrete' if y > 6 else 'light_blue_concrete')[k % 4])
        g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'purpur_block'); g.set(x, 15, z, 'amethyst_block'); g.set(x, 16, z, 'end_rod[facing=up,waterlogged=false]')


def angra_mainyu(g):
    """全害惡徳 アンラマンユ (black and blood red; marks on the skin; shadow chains, the black cup, the seven sins): 「悪徳の黒杯殿」, in the
    badlands. Seven towers for seven sins stand in a half ring, chains from each to the cup; the cup itself is the temple,
    black, on nine steps, what it holds running over its lip and down in channels to the seal; wings of shadow over it."""
    g.floor_block = 'minecraft:polished_blackstone'
    ground(g, 26, lambda x, z, d, a: 'red_nether_bricks' if any(min(abs((a - s + 180) % 360 - 180), 99) * d / 57 < .8 for s in (270, 200, 235, 305, 340, 170, 10)) and d > 6 or abs(d - 6.5) < .5 else 'blackstone' if (int(d / 2) + int(a / 15)) % 2 else 'polished_blackstone_bricks' if d < 21 else 'red_terracotta' if noise(x, z) > 0 else 'blackstone', 40)
    bk, tr = ('polished_blackstone_bricks', 'blackstone', 'polished_blackstone_bricks'), 'red_nether_bricks'
    for k in range(9):                                                 # the steps
        q = 10 - k * .75
        g.box(C - q, 1 + k, 9 - q * .8, C + q, 1 + k, 9 + q * .8, tr if k % 3 == 2 else 'polished_blackstone_bricks')
    for x in range(C - 2, C + 3):
        for k in range(9):
            z = round(9 + (10 - k * .75) * .8) + 1
            g.set(x, 1 + k, z, stair('polished_blackstone_brick_stairs', 'north'))
    for y in range(9, 32):                                             # the cup
        t = (y - 9) / 22
        r = 4.5 - t * 14 if t < .2 else 1.8 if t < .36 else 1.8 + math.sin((t - .36) / .64 * math.pi / 2) ** .8 * 9.4
        for x, z, d, a in cells(r, C, 9):
            if t < .5 or d > r - 1.6:
                g.set(x, y, z, 'gold_block' if y in (30, 17) else 'red_nether_bricks' if y == 31 or t > .55 and min(a % 40, 40 - a % 40) * d / 57 < .7 else 'black_concrete')
            elif y > 27:
                g.set(x, y, z, 'red_concrete' if y == 28 else AIR)
            else:
                g.set(x, y, z, 'red_concrete')
    for a in (60, 90, 120, 200, 340):                                  # running over
        p = pol(a, 11.5, C, 9)
        for y in range(6, 31):
            g.put(p[0] + (30 - y) * .02 * (p[0] - C) / 11, y, p[1], 'red_stained_glass' if y % 3 else 'red_concrete')
    sins = ('red', 'yellow', 'lime', 'light_blue', 'purple', 'magenta', 'orange')
    for k in range(7):                                                 # the seven
        a = 168 + k * 34; x, z = pol(a, 23); x, z = round(x), round(z); h = 24 + (k % 3) * 4 + (6 if k == 3 else 0)
        if k == 3:
            z = 3; x = C; continue
        drum(g, x, z, 2, 1, h, bk, tr, 6)
        for i in range(8):
            q = i * .785; g.line((x + math.cos(q) * 2.4, h, z + math.sin(q) * 2.4), (x + math.cos(q) * 3.4, h + 5, z + math.sin(q) * 3.4), 'polished_blackstone', r=.5)
        g.ball(x, h + 2, z, 1.7, sins[k] + '_stained_glass'); g.set(x, h + 2, z, 'shroomlight')
        for y in range(4, h - 3, 6):
            g.set(*[round(v) for v in (pol(a + 180, 2.6, x, z)[0], y, pol(a + 180, 2.6, x, z)[1])], sins[k] + '_concrete')
        for i in range(90):                                            # its chain
            t = i / 89; g.put(x + (C - x) * t, h - 1 + (26 - h) * t - 7 * math.sin(t * math.pi), z + (9 - z) * t, 'black_concrete' if i % 6 < 4 else 'polished_blackstone')
    for s in (-1, 1):                                                  # the wings
        for n in range(8):
            t = math.radians(66 - n * 14); L = 27 - abs(n - 1.5) * 2.2
            g.curve([(C + s * 6, 32, 5), (C + s * 6 + s * math.cos(t) * L * .5, 38 + math.sin(t) * L * .5, 4), (C + s * 6 + s * math.cos(t) * L, 33 + math.sin(t) * L * .75, 2)], 'black_concrete' if n % 2 else 'obsidian', r0=1.3, r1=.5)
    for i, (a, d) in enumerate(((30, 15), (150, 15), (60, 19), (120, 19), (15, 21), (165, 21))):   # obelisks to stand behind
        x, z = pol(a, d); H = 7 + i % 3 * 3
        for y in range(1, H):
            w = 1 if y < H * .6 else 0
            g.box(x - w, y, z - w, x + w, y, z + w, 'red_nether_bricks' if y % 4 == 0 else M(g, bk))
        g.set(x, H, z, 'crying_obsidian')


def magna_mater(g):
    """始源母胎 マグナ・マーテル (leaf green and warm tan; wings, vines; seeds, roots, the womb of worlds): 「生命の母胎」, under the forest.
    A chamber the roots made: they come down the walls like the pillars of a crypt and meet over the middle, and where
    they meet hangs the great seed, glowing, something turning in it; below it is always spring - moss, flowers, a brook,
    pods opening along the walls."""
    g.floor_block = 'minecraft:moss_block'
    g.cavern = (27, 40)
    r = g.rng
    br = lambda x: C + 9 * math.sin(x * .17) + 9
    ground(g, 26, lambda x, z, d, a: 'water' if abs(z - br(x)) < 1.2 and d > 8 and d < 25 else 'moss_block' if noise(x, z) > -.2 else 'grass_block[snowy=false]' if d < 22 else 'rooted_dirt', 36)
    rt = ('oak_wood[axis=y]', 'dark_oak_wood[axis=y]', 'stripped_oak_wood[axis=y]')
    for k in range(12):                                                # the roots
        a = k * 30 + 15
        if 80 < a < 100:
            continue
        p, q, m = pol(a, 23.5), pol(a + 8, 25), pol(a, 8)
        g.curve([(p[0], 0, p[1]), (q[0], 14, q[1]), (q[0], 30, q[1]), (m[0], 34, m[1]), (C, 30, C)], rt[k % 3], r0=3.0, r1=1.2)
        for b in range(3):
            e = pol(a + (b - 1) * 14, 17 - b); g.curve([(p[0], 4, p[1]), (pol(a + (b - 1) * 7, 21)[0], 3, pol(a + (b - 1) * 7, 21)[1]), (e[0], 0, e[1])], rt[k % 3], r0=1.4, r1=.5)
        if k % 2:                                                      # a pod in the fork
            x, z = pol(a + 15, 22)
            for dx in range(-3, 4):
                for dy in range(-4, 5):
                    for dz in range(-3, 4):
                        e = math.sqrt((dx / 2.7) ** 2 + (dy / 4) ** 2 + (dz / 2.7) ** 2)
                        if e <= 1:
                            g.set(x + dx, 8 + dy, z + dz, 'shroomlight' if e < .45 else 'lime_stained_glass' if dy < 1 else 'green_terracotta')
            for y in range(12, 30):
                g.put(x, y, z, 'oak_wood[axis=y]')
    for dx in range(-7, 8):                                            # the seed
        for dy in range(-10, 11):
            for dz in range(-7, 8):
                e = math.sqrt((dx / (6.4 - max(0, dy) * .25)) ** 2 + (dy / 9.4) ** 2 + (dz / (6.4 - max(0, dy) * .25)) ** 2)
                if e <= 1:
                    a = math.degrees(math.atan2(dz, dx)) % 45
                    g.set(C + dx, 27 + dy, C + dz, ('stripped_oak_wood[axis=y]' if a < 9 + abs(dy) else 'lime_stained_glass' if dy < 2 else 'yellow_stained_glass') if e > .82 else 'shroomlight' if e < .42 else 'yellow_stained_glass' if e < .55 else AIR)
    for i in range(26):                                                # light on threads
        x, z = pol(i * 53, 10 + (i * 7) % 12); y1 = 31; n = 6 + (i * 5) % 13
        for y in range(y1 - n, y1 + 2):
            g.put(x, y, z, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]' if y % 3 else 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]')
        g.put(x, y1 - n - 1, z, 'shroomlight')
    for x, z, d, a in cells(14):                                       # hedges, open four ways
        if 12.6 < d < 14.2 and min(a % 90, 90 - a % 90) > 17:
            g.put(x, 1, z, 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]'); g.put(x, 2, z, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
    robed(g, C, 1, 6, 17, 'moss_block', 'smooth_sandstone', 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]', 'out')
    for s in (-1, 1):
        g.curve([(C + s * 2, 13, 5), (C + s * 9, 21, 3), (C + s * 15, 15, 5)], 'oak_leaves[distance=1,persistent=true,waterlogged=false]', r0=2.2, r1=1.)
    fl = ('dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'short_grass', 'fern')
    for i in range(420):
        x, z = r.randint(3, 51), r.randint(3, 51)
        if g.empty(x, 1, z) and any(k in (g.get(x, 0, z) or '') for k in ('moss', 'grass_block')) and math.hypot(x - C, z - C) > 6:
            g.set(x, 1, z, fl[i % 11])
