"""What was built in the city of play for r121 (the user: "システムや仕組みを参考に…ジャックポットシティのままで色々改装して"): the house of the great ball machine, the screw works, the watch's house with its cells, the track of ice, the hall of leaps, the wells of
daring, the stone breakers' yard, two huts by the lake, and the air port's hall done from within. Every drawing looks south; y 0 lies in the ground. What the game must find is in MARK, in each drawing's own places."""
import math
import random

from kit3 import D, ax, full, lamp, nm, sb, st, trap
from vegas_floor import AMBER, COOL, GREEN, PINK, ROSY, WARM, leaf
from vegas_kit import glyphs

MARK = {}
PIL = 'quartz_pillar[axis=y]'
ROD = lambda f: 'end_rod[facing=%s]' % f


def letters(d, text, x, y, z, on, back='black_concrete', pad=1):
    """Letters in lights on a board that looks south, its middle at x."""
    a = glyphs(text); h, w = a.shape; x0 = x - w // 2
    for r in range(-pad, h + pad):
        for c in range(-pad, w + pad): d.set(x0 + c, y + h - 1 - r, z, on if 0 <= r < h and 0 <= c < w and a[r, c] else back)


def sofa(d, x, z, n, f, c='crimson'):
    dx, dz = {'north': (1, 0), 'south': (1, 0), 'east': (0, 1), 'west': (0, 1)}[f]
    for i in range(n): d.set(x + dx * i, 1, z + dz * i, st(c, f))


def plant(d, x, y, z, k=0):
    d.set(x, y, z, 'polished_blackstone'); d.set(x, y + 1, z, leaf('azalea' if k % 2 else 'flowering_azalea')); d.set(x, y + 2, z, leaf('azalea')) if k % 3 else None


def drop(d, x, y, z, n, light=WARM, gold='gold_block'):
    """A lamp on a chain of n."""
    for i in range(n): d.set(x, y - i, z, 'chain[axis=y,waterlogged=false]')
    d.set(x, y - n, z, gold); d.set(x, y - n - 1, z, light)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): d.set(x + a, y - n - 1, z + b, trap('birch', {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(a, b)])); d.set(x + a * 2, y - n, z + b * 2, light) if False else None


# ======================================================================================================= the great ball machine
def mire():
    d = D(7); W, N, S, H = 26, -25, 24, 27
    for x in range(-W, W + 1):
        for z in range(N, S + 1):
            e = min(W - abs(x), z - N, S - z); q = (x // 3 + z // 3) % 2
            d.set(x, 0, z, 'gold_block' if e == 2 else 'polished_blackstone' if e < 2 else 'polished_granite' if q else 'red_terracotta')
            if e == 0:
                u = z if abs(x) == W else x; k = abs((u + 60) % 6 - 3)
                for y in range(1, H + 1):
                    b = 'polished_blackstone' if y < 3 else 'gold_block' if y in (12, H) else PIL if k == 3 else 'crimson_planks' if y < 12 else 'red_terracotta'
                    if k < 2 and (4 <= y <= 9 or 15 <= y <= 23 - k * 2): b = 'magenta_stained_glass' if y % 4 else 'gold_block'
                    d.set(x, y, z, b)
    # the roof: a vault of green copper, ribs of gilt, a seam of glass along its back
    for z in range(N, S + 1):
        for x in range(-W - 1, W + 2):
            y = H + 1 + round(9 * math.cos(x / (W + 1) * 1.5)); lo = H + 1 + round(9 * math.cos(min(W + 1, abs(x) + 1) / (W + 1) * 1.5))
            for v in range(min(lo, y), y + 1): d.set(x, v, z, 'purple_stained_glass' if abs(x) < 4 and z % 6 else 'gold_block' if z % 6 == 0 else 'waxed_oxidized_cut_copper')
        if z in (N, S):
            for x in range(-W, W + 1):
                for y in range(H + 1, H + 1 + round(9 * math.cos(x / (W + 1) * 1.5))): d.set(x, y, z, 'red_terracotta' if (x + y) % 5 else 'gold_block')
    # a gallery round three sides, on columns, with its balustrade; two flights up to it
    for x in range(-W + 1, W):
        for z in range(N + 14, S):
            g = min(W - abs(x), S - z)
            if g <= 6:
                d.set(x, 10, z, 'dark_oak_planks' if (x + z) % 7 else 'stripped_dark_oak_log[axis=y]'); d.set(x, 11, z, 'red_carpet' if 2 <= g <= 4 else 'yellow_carpet' if g == 5 else None)
                if g == 6: d.set(x, 9, z, 'gold_block'); d.set(x, 11, z, 'stone_brick_wall' if (x + z) % 4 else 'gold_block'); (x + z) % 4 == 0 and d.set(x, 12, z, WARM)
                if g == 6 and (x + z) % 8 == 0: d.box(x, 1, z, x, 9, z, PIL); d.set(x, 1, z, 'gold_block')
                if g == 3 and (x * 3 + z) % 9 == 0: d.set(x, 10, z, WARM)
    for s in (-1, 1):
        for i in range(10):
            for w in range(3): d.set(s * (21 + w), 1 + i, -1 - i + 9, st('dark_oak', 'north')); [d.set(s * (21 + w), y, 8 - i, 'dark_oak_planks') for y in range(1, 1 + i)]; [d.set(s * (21 + w), y, 8 - i, 'air') for y in range(2 + i, 6 + i)]
            d.set(s * 20, 2 + i, 8 - i, 'stone_brick_wall')
        for z in range(-11, -1): [d.set(s * x, y, z, 'air') for x in (21, 22, 23) for y in ()]
    # the machine: its towers, its board of pins, three trays, each lower and nearer, and the field of holes below
    for s in (-1, 1):
        for y in range(1, 30):
            for x in range(8, 13):
                for z in range(-24, -17):
                    e = x in (8, 12) or z in (-18,)
                    if e or y > 27: d.set(s * x, y, z, 'gold_block' if y % 9 == 0 or x == 8 and y % 3 == 0 else 'black_concrete' if x == 8 else 'red_concrete' if (y // 3) % 2 else 'crimson_planks')
            d.set(s * 10, y, -17, (ROSY, WARM, PINK)[y % 3] if y % 2 else 'gold_block')
        for k in range(4): d.box(s * (9 + k), 28 + k, -23, s * (12 - k if k < 2 else 9 + k), 30 - k // 2, -19, 'white_concrete' if k % 2 else 'gold_block')
    for x in range(-7, 8):
        for y in range(14, 31):
            d.set(x, y, -23, 'purple_concrete' if (x + y) % 9 else 'amethyst_block')
            if abs(x) == 7 or y == 30: d.box(x, y, -22, x, y, -19, 'gold_block')
            elif y > 16 and (y % 2 == 0) and (x + (y // 2) % 2) % 2 == 0: d.set(x, y, -22, ROD('south'))
            if abs(x) < 7 and 15 < y < 30: d.set(x, y, -19, 'glass')
    for x in range(-6, 7):
        for z in (-22, -21, -20): d.set(x, 13, z, 'blue_ice' if abs(x) < 2 else 'gold_block' if abs(x) == 2 else 'black_concrete')
    for x in range(-9, 10): d.set(x, 31, -20, 'gold_block'); abs(x) < 7 and d.set(x, 32 + (2 if abs(x) < 3 else 1 if abs(x) < 5 else 0), -20, 'amethyst_block'); abs(x) < 7 and [d.set(x, v, -20, WARM) for v in range(32, 32 + (2 if abs(x) < 3 else 1 if abs(x) < 5 else 0))]
    for i, (y, z) in enumerate(((13, -19), (10, -15), (7, -11))):
        for x in range(-7, 8):
            for k in range(4):
                e = abs(x) in (6, 7); d.box(x, 1, z + k, x, y - 1, z + k, 'crimson_planks'); d.set(x, y, z + k, 'gold_block' if e else 'blue_ice'); e and abs(x) == 7 and d.set(x, y + 1, z + k, 'gold_block')
            d.set(x, y, z + 3, 'gold_block' if abs(x) > 0 else 'blue_ice'); abs(x) in (1, 2, 3, 4, 5) and d.set(x, y + 1, z + 3, sb('birch')); d.set(x, y - 2, z + 4, (WARM if x % 2 else 'gold_block')) if i < 2 or True else None
        for (x, k) in (((-3, 1), (3, 1)), ((-4, 1), (4, 1), (-2, 2), (2, 2)), ((-4, 0), (4, 0), (-2, 1), (2, 1), (-3, 2), (3, 2), (0, 0)))[i]: d.set(x, y, z + k, 'black_concrete')
    for x in range(-9, 10):
        for z in range(-6, 12):
            e = abs(x) == 9 or z in (11,)
            if e: d.box(x, -2, z, x, 0, z, 'polished_blackstone'); d.set(x, 1, z, 'gold_block' if (x + z) % 5 == 0 else 'crimson_fence'); (x + z) % 5 == 0 and d.set(x, 2, z, lamp())
            else:
                d.set(x, 0, z, 'air'); d.set(x, -1, z, 'air'); hole = (x % 4 == (0 if (z // 2) % 2 else 2)) and z % 2 == 0 and z > -5
                d.set(x, -2, z, 'black_concrete' if hole else 'blue_ice' if (x * 5 + z * 3) % 7 else 'packed_ice')
    for a in range(-1, 2):
        for b in range(-1, 2): d.set(a, -2, 8 + b, 'gold_block' if a or b else 'black_concrete')
    d.set(4, 0, 15, 'brown_concrete'); d.set(5, 0, 15, 'brown_terracotta'); d.set(5, 0, 16, 'brown_concrete'); d.set(4, 0, 16, 'brown_terracotta')          # (the stain)
    # the desk where one begins; seats; green; lamps in the vault
    for x in (-3, 3): d.box(x, 1, 13, x, 1, 14, 'waxed_oxidized_copper'); d.set(x, 2, 13, 'gold_block'); d.set(x, 3, 13, WARM)
    for x in (-2, -1, 0, 1, 2): d.set(x, 1, 13, 'polished_blackstone'); d.set(x, 2, 13, sb('birch')) if x else d.set(x, 2, 13, 'polished_blackstone_button[face=floor,facing=north,powered=false]')
    for s in (-1, 1):
        for z in (0, 6, 12): sofa(d, s * 14 - (0 if s > 0 else 2), z, 3, 'south'); d.set(s * 13 + (0 if s > 0 else 0), 1, z - 2, 'polished_blackstone') if False else None
        for z in (-9, -4): plant(d, s * 15, 1, z, z); plant(d, s * 18, 1, z, z + 1)
        for z in (-2, 10): drop(d, s * 12, H + 4, z, 5); drop(d, s * 5, H + 8, z + 4, 6, PINK)
    for x in range(-4, 5):
        for y in range(1, 9):
            edge = abs(x) == 4 or y == 8; d.set(x, y, S, 'gold_block' if edge else 'air'); edge and d.set(x, y, S + 1, 'gold_block')
        for z in range(S + 1, S + 6): d.set(x, 0, z, 'red_concrete' if abs(x) < 3 else 'gold_block'); d.set(x, 9, z, 'waxed_oxidized_cut_copper' if z < S + 5 else 'gold_block'); abs(x) == 4 and z == S + 5 and d.box(x, 1, z, x, 8, z, PIL); (x + z) % 3 == 0 and d.set(x, 8, z, WARM) if abs(x) < 4 and z < S + 5 else None
    [d.set(x, y, S + 1, 'black_concrete') for x in range(-23, 24) for y in range(15, 24)]; letters(d, 'THE PIT', 0, 16, S + 1, PINK); [d.set(x, y, S + 1, 'gold_block' if (x + y) % 2 else WARM) for x in range(-24, 25) for y in (14, 24)]
    for s_ in (-1, 1):                                                  # two round towers at the front, striped, with green caps and a light on each
        for y in range(0, 44):
            R = 4.4 if y < 33 else max(0.3, 5.4 * math.cos((y - 33) / 10 * 1.5))
            for a in range(-6, 7):
                for b in range(-6, 7):
                    q = math.hypot(a, b)
                    if q <= R and (q > R - 1.3 or y in (0, 32, 33)):
                        t = math.atan2(b, a) * 8 / math.pi; X, Z = s_ * 27 + a, S + b
                        if abs(X) < W - 1 and Z < S - 1 and y < 33: continue
                        d.set(X, y, Z, 'gold_block' if y in (12, 24, 32) else 'waxed_oxidized_cut_copper' if y > 32 else 'polished_blackstone' if y < 3 else WARM if y in (11, 23, 31) and int(t * 2) % 2 else 'white_terracotta' if int(t + 16 + y / 4) % 2 else 'red_terracotta')
        d.set(s_ * 27, 44, S, 'gold_block'); d.set(s_ * 27, 45, S, ROSY); d.set(s_ * 27, 46, S, ROD('up'))
    # the room of the current, under the west side: a shut door behind the gallery's stair, a flight down
    d.box(-24, -9, -23, -12, -3, -12, 'deepslate_bricks'); d.box(-23, -8, -22, -13, -4, -13, 'air'); d.box(-24, -9, -23, -12, -9, -12, 'polished_deepslate')
    for z in range(-22, -12, 2): [d.set(-23, y, z, ('waxed_copper_bulb[lit=true,powered=false]', 'observer[facing=east,powered=false]', 'waxed_exposed_copper_grate[waterlogged=false]', 'redstone_lamp[lit=true]')[(y + z) % 4]) for y in range(-8, -4)]; d.set(-23, -8, z + 1, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); d.set(-18, -4, z, COOL)
    for x in (-16, -15, -14): d.box(x, -8, -22, x, -6, -22, 'iron_block'); d.set(x, -7, -21, 'lever[face=wall,facing=south,powered=false]' if x == -15 else 'stone_button[face=wall,facing=south,powered=false]')
    for i in range(9): [d.set(-23 + 0 + w, -i, -3 - i, st('deepslate_bricks', 'south')) or [d.set(-23 + w, v, -3 - i, 'air') for v in range(1 - i, 4 - i)] for w in range(2)]; [d.set(-21, v, -3 - i, 'deepslate_bricks') for v in range(-i - 1, 4 - i) if v < 1]; [d.set(-24, v, -3 - i, 'deepslate_bricks') for v in range(-i - 1, 1)]
    for z in range(-12, -1): d.box(-21, 1, z, -21, 3, z, 'dark_oak_planks') if z < -1 else None; [d.set(x, 4, z, 'dark_oak_planks') for x in range(-25, -20)]
    d.box(-25, 1, -1, -21, 3, -1, 'dark_oak_planks'); d.door(-23, 1, -1, 'south', 'iron'); [d.set(-25, y, z, 'dark_oak_planks') for z in range(-12, -1) for y in (1, 2, 3)]
    MARK['mire'] = dict(desk=(0, 1, 15), board=(0, 29, -21), trays=[(0, 14, -18), (0, 11, -14), (0, 8, -10)], field=(0, -1, -5), gold=(0, -1, 8), switch=(-15, -8, -20), door=(-23, 1, 0), stain=(4, 1, 15)); return d.done()


# ======================================================================================================= the screw works
def screws():
    d = D(3); W, N, S = 19, -15, 14
    for x in range(-W, W + 1):
        for z in range(N, S + 1):
            e = min(W - abs(x), z - N, S - z); d.set(x, 0, z, 'polished_deepslate' if (x + z) % 2 else 'deepslate_tiles') if e else None
            if e == 0:
                u = z if abs(x) == W else x; k = (u + 60) % 6
                for y in range(1, 9): d.set(x, y, z, 'deepslate_bricks' if y == 1 else 'stone_bricks' if k == 0 else ('light_gray_stained_glass' if 3 <= y <= 6 and k in (2, 3, 4) else 'bricks'))
    for x in range(-W, W + 1):                                          # a roof like a saw, its glass to the north
        for z in range(N, S + 1):
            k = (z - N) % 10; y = 9 + (k + 1) // 2; d.set(x, y, z, 'waxed_weathered_cut_copper' if x % 6 else 'dark_oak_planks')
            if k == 0 and z > N: [d.set(x, v, z, 'light_gray_stained_glass' if x % 3 else 'dark_oak_planks') for v in range(10, 14)]
            if abs(x) == W: [d.set(x, v, z, 'bricks') for v in range(9, y)]
            if k == 5 and x % 6 == 3: d.set(x, y - 1, z, 'chain[axis=y,waterlogged=false]'); d.set(x, y - 2, z, lamp(True))
    # eight benches, each with its vice, its lever and the belt that brings the rods
    at = []
    for i in range(8):
        x = -14 + (i % 4) * 8; z = -6 if i < 4 else 4; s = 1 if i < 4 else -1
        for a in range(-2, 3): d.set(x + a, 1, z, 'polished_blackstone' if abs(a) < 2 else 'iron_block')
        d.set(x - 2, 2, z, 'grindstone[face=floor,facing=north]'); d.set(x + 2, 2, z, 'lantern[hanging=false,waterlogged=false]'); d.set(x, 2, z, 'lever[face=floor,facing=north,powered=false]'); d.set(x + 1, 2, z, 'light_weighted_pressure_plate[power=0]'); d.set(x - 1, 2, z, 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]')
        d.set(x, 1, z + 2 * s, 'barrel[facing=up,open=false]') if False else None; at.append((x, 2, z))
    for x in range(-17, 18):
        for z in (-8, 6): d.set(x, 1, z, 'smooth_stone'); d.set(x, 2, z, 'gray_carpet' if x % 3 else 'light_gray_carpet')
        x % 6 == 0 and [d.box(x, 3, z, x, 7, z, 'chain[axis=y,waterlogged=false]') for z in (-8, 6)]
    for x in (-16, -8, 0, 8, 16): d.set(x, 1, -1, 'cauldron'); d.set(x + 1, 1, -1, 'barrel[facing=up,open=false]'); d.set(x + 2, 1, -1, 'anvil[facing=north]') if x < 16 else None
    for x in (-3, 3): d.box(x, 1, 11, x, 1, 12, 'spruce_planks')
    for x in range(-3, 4): d.set(x, 1, 11, 'spruce_planks'); d.set(x, 2, 11, sb('spruce')) if x % 3 else d.set(x, 2, 11, 'lantern[hanging=false,waterlogged=false]')
    for x in (-1, 0, 1): [d.set(x, y, S, 'air') for y in (1, 2, 3)]; d.set(x, 4, S, 'dark_oak_planks')
    # behind: where the balls for the great machine are cast; an iron door, a press, moulds, a case of them
    for x in range(-W, W + 1):
        for z in range(N - 9, N + 1):
            e = min(W - abs(x), z - N + 9, N - z); d.set(x, 0, z, 'polished_deepslate'); d.set(x, 7, z, 'deepslate_tiles')
            if e == 0 and z < N: [d.set(x, y, z, 'deepslate_bricks' if (x + z) % 4 else 'polished_deepslate') for y in range(1, 7)]
    d.door(10, 1, N, 'south', 'iron'); [d.box(x, 1, N - 8, x, 3, N - 8, 'furnace[facing=south,lit=true]' if x % 2 else 'deepslate_tiles') for x in range(-16, -7)]
    for x in (-4, 4): d.box(x, 1, N - 6, x, 5, N - 3, 'iron_block')
    d.box(-3, 5, N - 6, 3, 5, N - 3, 'iron_block'); d.box(0, 3, N - 5, 0, 4, N - 5, 'piston[extended=false,facing=down]'); d.box(-2, 1, N - 6, 2, 1, N - 3, 'smooth_stone'); d.set(0, 2, N - 5, 'heavy_weighted_pressure_plate[power=0]'); d.set(3, 2, N - 3, 'observer[facing=south,powered=false]')
    for x in range(8, 17, 2): d.set(x, 1, N - 8, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]'); d.set(x, 2, N - 8, COOL); d.set(x + 1, 1, N - 8, 'barrel[facing=up,open=false]')
    for x in (-12, 0, 12): d.set(x, 6, N - 4, lamp(True))
    for x in (-15, 15): d.box(x - 1, 9, N - 7, x + 1, 24, N - 5, 'bricks'); d.box(x, 9, N - 6, x, 24, N - 6, 'air'); d.box(x - 1, 22, N - 7, x + 1, 22, N - 5, 'polished_blackstone'); d.set(x, 23, N - 6, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    letters(d, 'SCREWS', 0, 11, S + 1, AMBER); [d.set(x, 10, S + 1, 'dark_oak_planks') for x in range(-18, 19)]
    MARK['screws'] = dict(bench=at, desk=(0, 1, 9), door=(10, 1, N + 1), press=(0, 1, N - 1)); return d.done()


# ======================================================================================================= the watch and its cells
def watch():
    d = D(5); W, N, S = 18, -14, 13
    for x in range(-W, W + 1):
        for z in range(N, S + 1):
            e = min(W - abs(x), z - N, S - z); d.set(x, 0, z, 'polished_andesite' if (x // 2 + z // 2) % 2 else 'smooth_quartz'); d.set(x, 10, z, 'smooth_quartz'); e < 2 and d.set(x, 11, z, 'smooth_quartz' if e else 'blue_concrete')
            if e == 0:
                u = z if abs(x) == W else x; k = (u + 60) % 5
                for y in range(1, 10): d.set(x, y, z, 'blue_concrete' if y in (5, 9) else 'light_blue_stained_glass' if k in (1, 2, 3) and (y in (2, 3, 7, 8)) and z > N + 1 else 'white_concrete')
    for x in range(-W + 1, W):
        for z in range(N + 1, S): d.set(x, 5, z, 'birch_planks') if z < 2 else None; (x % 6 == 0 and z % 5 == 0) and d.set(x, 9 if z >= 2 else 4, z, COOL if z >= 2 else lamp(True))
    for x in range(-W + 1, W): d.set(x, 6, 1, 'birch_fence' if x % 4 else 'quartz_pillar[axis=y]')
    for x in range(-7, 8): d.set(x, 1, 5, 'birch_planks'); d.set(x, 2, 5, sb('blue' and 'smooth_quartz')) if x % 5 else d.set(x, 2, 5, 'lantern[hanging=false,waterlogged=false]')
    for x in (-7, 7): d.box(x, 1, 2, x, 1, 5, 'birch_planks')
    for x in (-15, -13, -11, 11, 13, 15): d.set(x, 1, 10, st('spruce', 'south')); 
    for x in range(-16, -8): [d.set(x, y, 2, 'iron_block' if x % 2 else 'light_gray_concrete') for y in (1, 2, 3)]; x % 2 and d.set(x, 2, 3, 'iron_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]')
    for i in range(5): [d.set(12 + i, 1 + i, z, st('birch', 'east')) for z in (3, 4)]; [d.set(12 + i, y, z, 'birch_planks') for z in (3, 4) for y in range(1, 1 + i)]
    for z in (3, 4): d.set(17, 5, z, 'birch_planks'); [d.set(x, 5, z, 'air') for x in (13, 14, 15, 16)]
    for x in (15, 16, 17): d.set(x, 5, 2, 'birch_planks'); d.set(x, 6, 1, 'air')
    cells = []                                                          # six cells along the back, a passage before them
    for i in range(6):
        x0 = -17 + i * 6; x1 = x0 + 5
        for z in range(N + 1, N + 7): d.box(x0 - 1, 1, z, x0 - 1, 4, z, 'deepslate_bricks')
        for x in range(x0, x1): d.set(x, 0, N + 7, 'deepslate_tiles'); [d.set(x, y, N + 7, 'iron_bars') for y in (1, 2, 3, 4)]; [d.set(x, 0, z, 'deepslate_tiles') for z in range(N + 1, N + 7)]; [d.set(x, y, N + 1, 'deepslate_bricks') for y in (1, 2, 3, 4)]
        d.set(x0, 1, N + 2, sb('spruce')); d.set(x0, 1, N + 3, sb('spruce')); d.set(x0, 2, N + 2, 'white_carpet') if False else None; d.set(x1 - 1, 1, N + 2, 'cauldron'); d.set(x0 + 2, 4, N + 4, lamp(True)); cells.append((x0 + 2, 1, N + 4))
    d.box(W - 1, 1, N + 1, W - 1, 4, N + 7, 'deepslate_bricks')
    for x in range(-W + 1, W): d.set(x, 1, N + 8, 'gray_carpet')
    for x in range(-W + 1, W): [d.set(x, y, 0, 'white_concrete') for y in (1, 2, 3, 4)] if abs(x) > 1 else None
    for x in (-2, 2): d.set(x, 2, 1, 'redstone_torch[lit=true]') if False else None
    for x in range(-16, 17, 4): d.set(x, 6, -9, 'birch_planks'); d.set(x + 1, 6, -9, 'birch_planks'); d.set(x, 6, -8, st('spruce', 'south')); d.set(x + 1, 7, -9, 'lantern[hanging=false,waterlogged=false]'); d.set(x, 7, N + 1, 'bookshelf'); d.set(x + 1, 7, N + 1, 'bookshelf'); d.set(x, 6, N + 1, 'barrel[facing=south,open=false]')
    for x in (-1, 0, 1): [d.set(x, y, S, 'air') for y in (1, 2, 3)]; d.set(x, 0, S + 1, 'smooth_quartz')
    for x in range(-4, 5): d.set(x, 5, S + 1, 'blue_concrete'); d.set(x, 5, S + 2, 'blue_concrete'); d.set(x, 4, S + 2, COOL if x % 2 else 'blue_concrete')
    for x in (-4, 4): d.box(x, 1, S + 2, x, 3, S + 2, PIL)
    for y in range(11, 21): [d.set(x, y, z, 'white_concrete' if y < 16 else 'light_blue_stained_glass' if y < 19 else 'blue_concrete') for x in range(-14, -9) for z in range(-10, -5) if x in (-14, -10) or z in (-10, -6) or y in (15, 20)]
    d.set(-12, 21, -8, 'beacon' if False else ROSY); d.set(-12, 22, -8, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); letters(d, 'WATCH', 0, 12, S, COOL, 'blue_concrete')
    MARK['watch'] = dict(cells=cells, desk=(0, 1, 7), out=(0, 1, S + 4)); return d.done()


# ======================================================================================================= the track of ice (the ground is laid by jackpot.py; here what stands over it)
def icegate():
    """The arch one sets off under, its lamps, and the board of times."""
    d = D(2)
    for s in (-1, 1):
        for y in range(1, 11): [d.set(s * 9 + a, y, b, 'white_concrete' if (y // 2) % 2 else 'red_concrete') for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for x in range(-10, 11):
        for y in range(11, 16): d.set(x, y, 0, 'black_concrete' if y < 15 and abs(x) < 10 else 'gold_block'); d.set(x, y, 1, None)
        d.set(x, 10, 0, COOL if x % 2 else 'red_concrete')
    for i, x in enumerate((-6, -3, 0, 3, 6)): d.set(x, 13, -1, ROSY); d.set(x, 13, 1, GREEN)
    return d.done()


def iceshed():
    """Where one signs on, and the boats lie: a low house of glass with a wing for a roof."""
    d = D(4)
    for x in range(-13, 14):
        for z in range(-6, 7):
            d.set(x, 0, z, 'light_blue_concrete' if (x + z) % 2 else 'white_concrete'); y = 6 + round(abs(x) * .28); d.set(x, y, z, 'white_concrete' if x % 4 else 'cyan_concrete'); e = abs(x) == 13 or z == -6
            if e: [d.set(x, v, z, 'light_blue_stained_glass' if (x + z) % 4 else 'white_concrete') for v in range(1, y)]
            if z == 6 and abs(x) in (13, 7): [d.set(x, v, z, 'white_concrete') for v in range(1, y)]
    for x in range(-9, 10): d.set(x, 1, 1, 'cyan_concrete'); d.set(x, 2, 1, sb('smooth_quartz'))
    for i, c in enumerate(('red', 'yellow', 'lime', 'light_blue', 'magenta')): x = -10 + i * 5; d.box(x, 1, -4, x + 2, 1, -3, c + '_concrete'); d.set(x + 1, 2, -4, c + '_carpet'); d.set(x, 2, -3, c + '_carpet')
    for x in (-8, 0, 8): d.set(x, 5 + round(abs(x) * .28), -1, COOL)
    return d.done()


# ======================================================================================================= the hall of leaps
def leaps():
    """A long hall: water below, and over it a way of stones from one end to the other and back, higher and harder; people look on from both sides. -> MARK: where it begins, what one comes to on the way, where it ends."""
    d = D(11); r = random.Random(11); W, N, S, H = 17, -38, 38, 26
    for x in range(-W, W + 1):
        for z in range(N, S + 1):
            e = min(W - abs(x), z - N, S - z); y = H + round(5 * math.cos(x / W * 1.5)); d.set(x, y, z, 'white_concrete' if z % 8 else 'orange_concrete'); z % 8 == 4 and abs(x) in (5, 11) and d.set(x, y - 1, z, COOL)
            if e == 0:
                u = z if abs(x) == W else x; k = (u + 80) % 8
                for v in range(0, y): d.set(x, v, z, 'orange_concrete' if v in (9, 17) else 'white_concrete' if k in (0, 1) or v < 2 else 'light_gray_concrete' if v % 9 > 6 else 'cyan_stained_glass')
            elif abs(x) < 9 and N + 4 < z < S - 4: d.set(x, -3, z, COOL if (x * 3 + z * 5) % 11 == 0 else 'light_blue_concrete'); [d.set(x, v, z, 'water[level=0]') for v in (-2, -1)]; d.set(x, 0, z, 'air')
            else: d.set(x, 0, z, 'smooth_quartz' if (x + z) % 2 else 'polished_diorite'); d.set(x, -3, z, 'stone'); abs(x) <= 9 and [d.set(x, v, z, 'white_concrete') for v in (-2, -1)]
    for s in (-1, 1):                                                   # seats in three rows along both sides, a rail before them
        for z in range(N + 5, S - 4):
            d.set(s * 9, 1, z, 'glass_pane'); 
            for k in range(3): d.box(s * (12 + k), 1, z, s * (12 + k), k + 1, z, 'white_concrete') if k else None; d.set(s * (12 + k), 1 + k, z, st(('warped', 'crimson', 'birch')[k], 'east' if s > 0 else 'west')) if z % 9 else d.set(s * (12 + k), 1 + k, z, sb('smooth_quartz'))
    way = []; P = []                                                    # the way: up one side, over, and back
    def step(x, y, z, b='orange_concrete', w=0):
        for a in range(-w, w + 1):
            for c in range(-w, w + 1): d.set(x + a, y, z + c, b)
        P.append((x, y, z))
    x, y, z = -5, 1, S - 6; z -= 1; step(x, y, z, 'lime_concrete', 1)
    hues = ['orange_concrete', 'yellow_concrete', 'white_concrete', 'light_blue_concrete']
    i = 0
    while z > N + 13: up = i % 4 == 1; z -= 3 if up or i % 3 else 4; x += (1, -1, 0)[i % 3]; y += up; step(x, y, z, hues[i % 4], 0); i += 1
    z -= 4; y += 1; step(-4, y, z, 'lime_concrete', 1); way.append((-4, y + 1, z)); x = -1
    for i, k in enumerate(('slime_block', 'honey_block', 'orange_concrete', 'blue_ice')): step(x + i * 2, y + (i > 1), z + (i % 2), k)
    y += 2; x = 7; step(x, y, z + 1, 'lime_concrete', 1); way.append((x, y + 1, z + 1)); z += 2; i = 0
    while z < S - 14:                                                   # and back, each stone within a running jump of the last: no more than three of air, and but two and a half where it climbs
        up = i % 5 == 2; z += 3 if up or i % 2 else 4; x = (6, 5, 4, 5, 6, 7)[i % 6]; y += up
        if i % 5 == 4: step(x, y, z, 'birch_fence'); d.set(x, y - 1, z, 'birch_planks')
        else: step(x, y, z, 'magenta_concrete' if i % 5 == 3 else hues[(i + 1) % 4])
        i += 1
    z += 4; step(x, y, z, 'gold_block', 1); end = (x, y + 1, z); [d.set(x + a, y + 1, z + 1, WARM) for a in (-1, 1)]
    for p in P:                                                         # every stone hangs from the roof on a thin chain, so that none floats
        top = H + round(5 * math.cos(p[0] / W * 1.5))
        k = nm(d.get(*p)); a = (p[0], p[2]); q = (1 if k in ('lime_concrete', 'gold_block') else 0)
        if q:
            for s in (-1, 1): [d.set(p[0] + s, v, p[2] - 1, 'chain[axis=y,waterlogged=false]') for v in range(p[1] + (2 if k == 'gold_block' else 1) + 0, top) if d.get(p[0] + s, v, p[2] - 1) is None]
        else: [d.set(p[0], v, p[2], 'prismarine_wall') for v in range(-2, p[1]) if nm(d.get(p[0], v, p[2])) in ('air', 'water') or d.get(p[0], v, p[2]) is None]
    for x in range(-2, 3): [d.set(x, v, S, 'air') for v in (1, 2, 3, 4)]; d.set(x, 5, S, 'orange_concrete')
    for x in range(-7, 8): x % 3 and d.set(x, 1, S - 3, 'orange_concrete') if abs(x) > 3 else None
    for v in range(1, 1): pass
    for k in range(20, 20): pass
    letters(d, 'LEAP', 0, 9, S + 1, AMBER)
    MARK['leaps_way'] = P; MARK['leaps'] = dict(start=(-5, 2, S - 7), stops=way, end=end, desk=(0, 1, S - 3)); return d.done()


# ======================================================================================================= the wells of daring
ORE = ('raw_gold_block', 'deepslate_gold_ore', 'deepslate_emerald_ore', 'deepslate_diamond_ore', 'deepslate_lapis_ore', 'deepslate_redstone_ore[lit=false]')


def wells():
    """A round house over four shafts, each with its pillar of treasure; water at the bottom, which nobody sees from above."""
    d = D(13); R = 15
    for x in range(-R - 1, R + 2):
        for z in range(-R - 1, R + 2):
            q = math.hypot(x, z)
            if q <= R + .4:
                d.set(x, 0, z, 'gold_block' if abs(q - 11.5) < .6 else 'polished_blackstone' if (int(q) % 3) else 'polished_deepslate'); y = 9 + round(8 * math.sqrt(max(0, 1 - (q / (R + .5)) ** 2)))
                d.set(x, y, z, 'dark_prismarine' if (int(math.degrees(math.atan2(z, x))) // 15) % 2 else 'prismarine_bricks'); q > R - 2 and [d.set(x, v, z, 'dark_prismarine') for v in range(9, y)] if q > R - 1.5 else None
                if q > R - .9:
                    a = math.degrees(math.atan2(z, x)) % 30
                    for v in range(1, 10): d.set(x, v, z, 'prismarine_bricks' if a < 8 or v in (1, 9) else 'cyan_stained_glass')
    MARK['wells'] = dict(tops=[], desk=(0, 1, 10)); SPOT = ((-6, -5), (6, -5), (-6, 5), (6, 5))
    for i, (cx, cz) in enumerate(SPOT):
        for y in range(-26, 1):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    e = max(abs(a), abs(b)) == 2
                    if e and y < 0: d.set(cx + a, y, cz + b, 'deepslate_bricks' if y % 6 else ('sea_lantern' if (a + b) % 2 else 'deepslate_tiles'))
                    elif not e and y > -26: d.set(cx + a, y, cz + b, 'water[level=0]' if y < -23 else 'air')
                    elif not e: d.set(cx + a, y, cz + b, 'deepslate_tiles')
        for a in range(-2, 3):
            for b in range(-2, 3):
                if max(abs(a), abs(b)) == 2: d.set(cx + a, 1, cz + b, ('red', 'yellow', 'lime', 'light_blue')[i] + '_carpet')
        [d.set(cx, y, cz, ORE[-y % 6]) for y in range(-23, 1)]; MARK['wells']['tops'].append((cx, 1, cz)); drop(d, cx, 15, cz, 4, COOL); [d.set(cx + a, 0, cz + b, COOL) for a in (-3, 3) for b in (-3, 3)]
    for x in range(-2, 3): d.set(x, 1, 8, 'dark_prismarine'); d.set(x, 2, 8, sb('prismarine_brick' if False else 'smooth_quartz')) if x % 2 else d.set(x, 2, 8, 'lantern[hanging=false,waterlogged=false]')
    for x in (-1, 0, 1): [d.set(x, v, z, 'air') for v in (1, 2, 3) for z in (14, 15)]; d.set(x, 4, 15, 'gold_block')
    for a in range(-5, 6): d.set(a, 5, 16, 'dark_prismarine'); d.set(a, 5, 17, 'dark_prismarine'); a % 2 and d.set(a, 4, 16, COOL)
    for s in (-5, 5): d.box(s, 1, 17, s, 4, 17, PIL)
    for a in range(0, 360, 30): d.set(round(13 * math.cos(math.radians(a + 15))), 9, round(13 * math.sin(math.radians(a + 15))), WARM); d.set(round(13 * math.cos(math.radians(a + 15))), 10, round(13 * math.sin(math.radians(a + 15))), 'dark_prismarine')
    for a in range(-10, 11, 5): plant(d, a, 1, -12 + abs(a) // 4, a) if a else None
    d.set(0, 17, 0, 'gold_block'); d.set(0, 18, 0, COOL); d.set(0, 19, 0, ROD('up')); return d.done()


# ======================================================================================================= the stone breakers' yard
def stones():
    d = D(17); r = random.Random(17)
    for x in range(-15, 16):
        for z in range(-11, 12):
            e = min(15 - abs(x), 11 - abs(z)); d.set(x, 0, z, 'smooth_quartz' if e == 0 else 'polished_andesite' if (x + z) % 2 else 'andesite'); e == 0 and not (z == 11 and abs(x) < 5) and d.set(x, 1, z, 'iron_bars' if (x + z) % 4 else 'polished_andesite')
    for x in range(-8, 9): d.set(x, 1, -4, 'smooth_quartz'); d.set(x, 1, -5, 'smooth_quartz'); d.set(x, 2, -5, 'light_blue_concrete' if x % 5 == 0 else None); d.set(x, 2, -4, 'light_weighted_pressure_plate[power=0]' if x % 4 == 0 else None)
    for x in range(-10, 11):
        for z in range(-10, -2): d.set(x, 6 + (z < -6), z, ('pink_concrete' if x % 4 < 2 else 'white_concrete')); z in (-10,) and [d.set(x, v, z, 'green_terracotta') for v in range(1, 7)]
        d.set(x, 5, -3, ('pink_concrete' if x % 4 < 2 else 'white_concrete')); x % 4 == 0 and d.set(x, 5, -6, COOL)
    for x in (-10, 10): [d.set(x, v, z, 'green_terracotta') for v in range(1, 7) for z in range(-10, -5)]; d.box(x, 1, -3, x, 5, -3, 'smooth_quartz')
    for i, b in enumerate(('coal_block', 'iron_block', 'lapis_block', 'gold_block', 'nether_quartz_ore', 'emerald_block', 'netherite_block')): x = -9 + i * 3; d.set(x, 1, -9, 'smooth_quartz'); d.set(x, 2, -9, b); d.set(x, 3, -9, 'glass')
    for (cx, cz, R) in ((-11, 6, 3.2), (11, 5, 3.6), (-12, -6, 0), (4, 8, 1.4)):    # heaps of tuff, a crane over the larger
        for x in range(-4, 5):
            for z in range(-4, 5):
                h = int(R - math.hypot(x, z) + r.random() * 1.2)
                for v in range(1, h + 1): d.set(cx + x, v, cz + z, 'tuff' if r.random() < .8 else 'polished_tuff' if r.random() < .5 else 'calcite')
    d.box(12, 1, -1, 12, 14, -1, 'iron_bars'); d.box(12, 0, -1, 12, 1, -1, 'yellow_concrete'); [d.set(12, 15, z, 'yellow_concrete') for z in range(-4, 7)]; d.box(12, 9, 5, 12, 14, 5, 'chain[axis=y,waterlogged=false]'); d.set(12, 8, 5, 'tuff'); d.set(12, 15, -4, 'iron_block')
    for x in (-5, 0, 5): d.set(x, 1, 3, 'stonecutter[facing=south]'); d.set(x + 1, 1, 3, 'smithing_table')
    for x in (-14, 14): d.box(x, 1, 10, x, 5, 10, 'polished_blackstone_wall'); d.set(x, 6, 10, COOL)
    MARK['stones'] = dict(desk=(0, 1, -2)); return d.done()


# ======================================================================================================= by the lake
def hut():
    """A boat shed on posts where somebody has better things to do than mend boats."""
    d = D(19)
    for x in range(-6, 7):
        for z in range(-5, 6):
            e = abs(x) == 6 or abs(z) == 5; d.set(x, 0, z, 'spruce_planks'); y = 5 + (6 - abs(x)) // 2; d.set(x, y, z, 'dark_oak_planks' if x % 2 else 'stripped_spruce_log[axis=z]')
            if e: [d.set(x, v, z, 'stripped_spruce_log[axis=y]' if abs(x) == 6 and abs(z) == 5 else 'spruce_planks' if (v + x + z) % 5 else 'cobweb' if False else 'dark_oak_planks') for v in range(1, y)]
    for x in (-1, 0, 1): [d.set(x, v, 5, 'air') for v in (1, 2, 3)]
    for x, b in ((-4, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]'), (-3, 'smithing_table'), (-2, 'cauldron'), (2, 'loom[facing=south]'), (3, 'barrel[facing=up,open=false]'), (4, 'composter[level=5]')): d.set(x, 1, -3, b)
    d.set(-4, 0, -3, 'spruce_planks'); d.set(0, 1, -3, 'grindstone[face=floor,facing=south]'); d.set(0, 5, 0, lamp(True)); [d.set(x, 1, 2, 'lily_of_the_valley' if False else 'potted_allium') for x in (-5, 5)]; d.set(-5, 1, -1, 'barrel[facing=east,open=false]'); d.set(-5, 2, -1, 'barrel[facing=up,open=false]')
    MARK['hut'] = dict(desk=(0, 1, -1)); return d.done()


def green():
    """A small green house with a round door: someone buys there, and asks nothing."""
    d = D(23)
    for x in range(-7, 8):
        for z in range(-6, 7):
            e = abs(x) == 7 or abs(z) == 6; d.set(x, 0, z, 'oak_planks' if (x + z) % 2 else 'spruce_planks'); y = 6 + (7 - abs(x)) * 2 // 3; d.set(x, y, z, 'green_terracotta' if z % 3 else 'mossy_cobblestone')
            if e: [d.set(x, v, z, 'green_concrete' if (v > 1) else 'mossy_stone_bricks') for v in range(1, y)]; abs(x) in (4,) and z == 6 and [d.set(x + a, v, z, 'yellow_stained_glass') for a in (-1, 0, 1) for v in (3, 4)]
    for x in (-1, 0, 1): [d.set(x, v, 6, 'air') for v in (1, 2, 3) if not (abs(x) == 1 and v == 3)]
    for x in range(-5, 6): d.set(x, 1, -1, 'dark_oak_planks') if abs(x) != 0 else d.set(x, 1, -1, 'emerald_block'); d.set(x, 2, -1, sb('dark_oak')) if x % 4 == 2 else None
    for x in range(-6, 7): d.set(x, 1, -5, 'bookshelf'); d.set(x, 2, -5, 'bookshelf' if x % 3 else 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for p in ((-5, 3), (5, 3)): plant(d, p[0], 1, p[1], 1)
    d.set(0, 7, 1, lamp(True)); d.box(5, 7, -3, 5, 13, -3, 'bricks'); d.set(5, 14, -3, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x in range(-9, 10): abs(x) > 1 and d.set(x, 1, 9, 'oak_fence' if x % 3 else 'mossy_cobblestone_wall'); abs(x) > 1 and x % 2 and d.set(x, 1, 8, ('allium', 'cornflower', 'azure_bluet')[x % 3]); d.set(x, 0, 8, 'grass_block[snowy=false]'); d.set(x, 0, 7, 'grass_block[snowy=false]'); d.set(x, 0, 9, 'grass_block[snowy=false]')
    MARK['green'] = dict(desk=(0, 1, 1)); return d.done()


def parasol(c):
    d = D(1); d.box(0, 1, 0, 0, 4, 0, 'birch_fence')
    for a in range(-2, 3):
        for b in range(-2, 3): abs(a) + abs(b) < 4 and d.set(a, 5 if max(abs(a), abs(b)) < 2 else 4, b, (c if (a + b) % 2 else 'white') + '_wool')
    for s in (-1, 1): d.set(s * 2, 1, 1, sb('acacia')); d.set(s * 2, 1, 2, sb('acacia')); d.set(s * 2, 1, 0, st('acacia', 'north'))
    return d.done()


# ======================================================================================================= the air port's hall
def terminal():
    """The long hall of the air port (121 by 53) as such a hall is used: desks and a board of flights on the town's side, the searching of bags, a street of shops, gates with rows of seats before the great windows, belts for the trunks; and above, behind glass, the lounge of the house's guests."""
    d = D(0); r = random.Random(5); L, W = 60, 26
    for z in range(-L, L + 1):
        for x in range(-W, W + 1):
            y = 13 + round(7 * math.cos(x / W * 1.45)); rib = z % 12 == 0; d.set(x, y, z, 'white_concrete' if not rib else 'light_gray_concrete'); rib and d.set(x, y - 1, z, 'white_concrete'); z % 12 == 6 and abs(x) % 7 == 3 and d.set(x, y, z, COOL)
            way = abs(x + 2) <= 2; d.set(x, 0, z, 'yellow_concrete' if abs(x + 2) == 3 and z % 2 else 'polished_andesite' if way else 'smooth_quartz' if (x // 3 + z // 3) % 2 else 'polished_diorite')
            if abs(x) == W or abs(z) == L: [d.set(x, v, z, 'light_blue_stained_glass' if v % 5 and (x + z) % 6 else 'white_concrete') for v in range(1, y)]
    for z in range(-L, L + 1, 12):                                      # slender props that fork
        for s in (-1, 1): d.box(s * 15, 1, z, s * 15, 9, z, 'white_concrete'); [d.set(s * (15 + k * q), 9 + k, z, 'white_concrete') for k in range(1, 5) for q in (-1, 1)] if abs(z) < L else None
    # the town's side (west): desks with their belts and the board over them
    for i, z in enumerate(range(-54, 55, 9)):
        if abs(z) < 5: continue
        for k in range(-3, 4): d.set(-19, 1, z + k, 'blue_concrete' if k % 3 else 'white_concrete'); d.set(-19, 2, z + k, sb('smooth_quartz')) if k % 3 else None
        d.set(-19, 2, z, 'light_gray_concrete'); d.set(-20, 1, z + 2, 'gray_carpet'); d.box(-23, 1, z - 3, -23, 1, z + 3, 'smooth_stone'); [d.set(-23, 2, z + k, 'gray_carpet' if k % 2 else 'black_carpet') for k in range(-3, 4)]; d.box(-22, 5, z - 3, -22, 6, z + 3, 'black_concrete'); [d.set(-21, 5 + (k % 2), z + k, trap('birch', 'east')) for k in (-2, 1)] if False else None
        for k in (-2, 0, 2): d.set(-22, 5, z + k, COOL)
        for k in range(1, 5): (k % 2) and [d.set(-19 + 2 + k, 1, z + q, 'chain[axis=x,waterlogged=false]' if False else 'birch_fence') for q in (-3, 3)]
    for z in range(-14, 15):                                            # the board of flights, hung across the hall
        for y in range(7, 12): d.set(-9, y, z, 'black_concrete' if 7 < y < 11 and abs(z) < 14 else 'yellow_concrete'); 7 < y < 11 and abs(z) < 14 and z % 5 and r.random() < .7 and d.set(-10, y, z, trap(r.choice(('birch', 'warped', 'bamboo')), 'west'))
    for z in (-12, 0, 12): [d.set(-9, v, z, 'chain[axis=y,waterlogged=false]') for v in range(12, 13 + round(7 * math.cos(-9 / W * 1.45)))]
    # the searching of bags: five gates in a wall of glass from end to end
    for z in range(-L + 1, L):
        g = min(abs(z - q) for q in (-44, -22, 0, 22, 44))
        if g > 2: [d.set(4, v, z, 'light_gray_stained_glass' if z % 6 else 'white_concrete') for v in (1, 2, 3)]; d.set(4, 4, z, 'white_concrete')
        elif g == 2: d.box(4, 1, z, 4, 4, z, 'yellow_concrete')
        else: d.set(4, 4, z, 'yellow_concrete'); d.set(4, 5, z, GREEN if g else 'yellow_concrete'); g == 0 and [d.set(x, 1, z + 4, 'gray_carpet') for x in ()]
    for q in (-44, -22, 0, 22, 44): [d.set(x, 1, q + 4, 'smooth_stone') for x in range(1, 8)]; [d.set(x, 2, q + 4, 'black_carpet') for x in range(1, 8) if x != 4]; d.box(3, 2, q + 4, 5, 3, q + 5, 'iron_block'); d.box(3, 1, q + 5, 5, 1, q + 5, 'iron_block')
    # the street of shops and the gates; rows of green seats looking out over the field
    for i, z in enumerate(range(-52, 53, 13)):
        if i % 2:
            c = ('pink', 'lime', 'orange', 'purple')[i // 2 % 4]; d.box(8, 1, z - 4, 8, 4, z - 4, c + '_concrete'); d.box(8, 1, z + 4, 8, 4, z + 4, c + '_concrete'); d.box(14, 1, z - 4, 14, 4, z + 4, 'white_concrete')
            for k in range(-4, 5): d.set(8, 5, z + k, c + '_concrete'); d.set(9, 4, z + k, c + '_wool'); [d.set(x, 5, z + k, 'white_concrete') for x in range(9, 15)]; d.set(13, 1, z + k, 'barrel[facing=west,open=false]' if k % 3 == 0 else 'bookshelf'); d.set(13, 2, z + k, ('potted_cactus', 'decorated_pot[cracked=false,facing=west,waterlogged=false]', 'candle[candles=2,lit=true,waterlogged=false]')[(k + 4) % 3])
            for k in (-3, -2, 2, 3): d.set(9, 1, z + k, 'birch_planks'); d.set(9, 2, z + k, sb('birch'))
            d.set(11, 4, z, COOL)
        else:
            for x in (16, 18, 20):
                for k in range(-5, 6): abs(k) != 0 and d.set(x, 1, z + k, st('warped', 'west')) ; d.set(x, 1, z, 'smooth_quartz'); d.set(x, 2, z, 'potted_fern')
            d.box(24, 1, z - 2, 24, 1, z + 2, 'warped_planks'); d.set(24, 2, z, 'lantern[hanging=false,waterlogged=false]'); d.box(25, 6, z - 2, 25, 8, z + 2, 'black_concrete'); [d.set(25, v, z + k, WARM) for v, k in ((7, -1), (7, 1), (6, 0), (8, 0))]
    for z in (-30, 0, 30): d.box(26, 1, z - 3, 26, 5, z + 3, 'air'); d.box(-26, 1, z - 3, -26, 5, z + 3, 'air'); d.box(26, 5, z - 2, 60, 5, z + 2, 'white_concrete'); d.box(26, 9, z - 2, 60, 9, z + 2, 'white_concrete'); [d.set(x, y, z + w, 'light_blue_stained_glass' if x % 8 else 'white_concrete') for x in range(27, 61) for y in (6, 7, 8) for w in (-2, 2)]; [d.set(x, 6, z, 'gray_carpet') for x in range(27, 60)]; [d.set(x, 1, 1, None) for x in ()]
    for z in (-30, 30):                                                 # the trunks come round: a belt in a loop by the town's doors
        for a in range(-6, 7):
            for b in range(-4, 5):
                q = (a / 6) ** 2 + (b / 4) ** 2
                if .5 < q <= 1.05: d.set(-12 + b, 1, z + 12 + a if z < 0 else z - 12 + a, 'smooth_stone'); d.set(-12 + b, 2, z + 12 + a if z < 0 else z - 12 + a, r.choice(('black_carpet', 'black_carpet', 'gray_carpet', 'barrel[facing=up,open=false]', 'chest[facing=east,type=single,waterlogged=false]')))
                elif q <= .5: d.set(-12 + b, 1, z + 12 + a if z < 0 else z - 12 + a, 'light_gray_concrete')
    # above the shops, behind glass: the lounge
    for z in range(-22, 23):
        for x in range(8, 24):
            e = x in (8, 23) or abs(z) == 22; d.set(x, 6, z, 'dark_oak_planks' if (x + z) % 2 else 'stripped_dark_oak_log[axis=x]'); d.set(x, 7, z, 'light_gray_stained_glass' if e else 'purple_carpet' if (x // 2 + z // 2) % 2 else 'black_carpet'); e and d.set(x, 8, z, 'light_gray_stained_glass' if (x + z) % 7 else 'white_concrete')
    for k in range(-5, 6): d.set(12, 7, k, 'dark_oak_planks'); d.set(12, 8, k, sb('polished_blackstone')) if k % 4 else d.set(12, 8, k, 'lantern[hanging=false,waterlogged=false]'); k % 2 == 0 and d.set(14, 7, k, st('dark_oak', 'east')); d.box(9, 7, k, 9, 10, k, 'dark_oak_planks'); d.set(10, 8, k, ('brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]', 'decorated_pot[cracked=false,facing=east,waterlogged=false]')[k % 2]); d.set(10, 7, k, 'barrel[facing=east,open=false]')
    for z in (-17, -11, 11, 17):
        for s, f in ((-2, 'north'), (2, 'south')): [d.set(x, 7, z + s, st('crimson', f)) for x in range(15, 20)]
        d.set(17, 7, z, sb('dark_oak', 'top')); d.set(16, 7, z, sb('dark_oak', 'top')); d.set(17, 8, z, 'candle[candles=4,lit=true,waterlogged=false]')
    for (x, z) in ((20, -4), (20, 4)): d.box(x - 1, 7, z - 1, x + 1, 7, z + 1, 'dark_oak_planks'); d.box(x - 1, 8, z - 1, x + 1, 8, z + 1, 'green_carpet')
    for i in range(6): [d.set(14 + w, 1 + i, 29 - i, st('smooth_quartz', 'north')) for w in range(3)]; [d.set(14 + w, v, 29 - i, 'smooth_quartz') for w in range(3) for v in range(1, 1 + i)]
    for w in range(3): d.set(14 + w, 7, 22, 'air'); d.set(14 + w, 8, 22, 'air'); d.set(14 + w, 6, 23, 'smooth_quartz')
    for (x, z) in ((-15, -20), (-15, 20), (18, -34), (18, 34), (-8, 52), (-8, -52)): plant(d, x, 1, z, x + z); plant(d, x + 1, 1, z, x)
    # the tower they are watched from
    for y in range(1, 44): [d.set(x, y, 78 + z, 'white_concrete' if (y // 6) % 2 or abs(x) < 2 or abs(z) < 2 else 'light_gray_concrete') for x in range(-3, 4) for z in range(-3, 4) if max(abs(x), abs(z)) == 3 and abs(x) + abs(z) < 6]
    for y in range(44, 53): R = 6 + (y - 44) // 2; [d.set(x, y, 78 + z, 'white_concrete' if y in (44, 45, 51, 52) else 'light_blue_stained_glass') for x in range(-R, R + 1) for z in range(-R, R + 1) if max(abs(x), abs(z), (abs(x) + abs(z)) / 1.4) <= R and (max(abs(x), abs(z), (abs(x) + abs(z)) / 1.4) > R - 1 or y in (44, 52))]
    d.set(0, 53, 78, 'white_concrete'); d.set(0, 54, 78, ROSY); d.box(0, 55, 78, 0, 60, 78, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); d.set(0, 51, 78, COOL)
    MARK['terminal'] = dict(lounge=(16, 7, 0), desk=(-16, 1, 0)); return d.done()


LOOK = {'leaps': [((0, 100, 35), (0, 104, -10)), ((-13, 101, 0), (4, 104, -24))], 'wells': [((9, 99, 11), (-4, 96, -6)), ((-6, 98.5, 2), (-6, 90, -4.9))], 'stones': [((10, 99.5, 9), (-4, 98, -6))], 'terminal': [((-5, 99, 50), (-3, 100, -20)), ((20, 99, 34), (12, 100, -30)), ((21.5, 105, 18), (12, 103.5, -10)), ((-14, 101, -38), (4, 99, 0))], 'green': [((5, 99, 4), (-3, 97, -4))], 'hut': [((4, 99, 3), (-3, 97, -3))]}
