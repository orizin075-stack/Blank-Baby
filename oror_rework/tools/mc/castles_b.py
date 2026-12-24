"""castles_b.py: the castles of Hua, of the Sands, of the red earth and of the North (r113)."""
import math
from castlekit import *  # noqa: F401,F403
from castles_a import tileroof


# =========================================================================================== Hua
def yellowroof(h, x0, z0, x1, z1, y, out, up, wall_under='red'):
    """A Hua roof of one storey: it sweeps, its corners fly up, brackets of blue and green under it."""
    g = h.g; o = out; yy = y
    for x in range(x0 - 1, x1 + 2):                                    # the brackets
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                k = x + z
                g.set(x, y - 1, z, ('warped_planks' if k % 2 else 'cyan_terracotta') if g.empty(x, y - 1, z) else g.get(x, y - 1, z))
    n = out + up
    for i in range(n + 1):
        o = out - i; l, r, t, b = x0 - o, x1 + o, z0 - o, z1 + o
        if l > r or t > b:
            break
        yy = y + (0, 1, 1, 2)[min(i, 3)] + max(0, i - 3)
        for x in range(l, r + 1):
            for z in range(t, b + 1):
                if x in (l, r) or z in (t, b):
                    f = 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'; cor = x in (l, r) and z in (t, b)
                    g.set(x, yy, z, SL(h.rb, 'top') if i == 0 else SL(h.rb) if i == 1 else h.roof if cor else stair(h.rs, f))
                    if yy > y and g.empty(x, yy - 1, z) and x0 <= x <= x1 and z0 <= z <= z1:
                        g.set(x, yy - 1, z, h.roof)
                    if i == 0:                                         # the edge climbs to its corners
                        near = min(min(x - l, r - x) if z in (t, b) else 99, min(z - t, b - z) if x in (l, r) else 99)
                        if near == 1:
                            g.set(x, yy + 1, z, SL(h.rb))
                        elif near == 0:
                            g.set(x, yy, z, AIR); g.set(x, yy + 1, z, h.roof if False else SL(h.rb, 'top')); g.set(x, yy + 1, z, stair(h.rs, {(1, 1): 'south', (0, 1): 'south', (1, 0): 'north', (0, 0): 'north'}[(int(x == l), int(z == t))], 'top'))
    return yy


def kara(P):
    """The hall of Hua (after the Hall of Supreme Harmony and the corner towers of the Forbidden City): three white terraces with rails, a stair in three with a carved way in the middle,
    a hall of red columns under a double yellow roof, covered walks to a bell tower and a drum tower whose roofs cross, a gate of three doors."""
    p = Plan('keep', P); g = p.g; C = 27
    white = ('smooth_quartz', 'quartz_block', 'smooth_quartz', 'polished_diorite')
    h = Hand(p, lambda y=9, y0=0: 'red_terracotta', 'quartz_bricks', 'quartz_stairs', 'quartz_slab', 'yellow_terracotta', 'bamboo_mosaic_stairs', 'bamboo_mosaic_slab', 'yellow_stained_glass_pane', WOOD['mangrove'], None, 'diorite_wall')
    h.roof, h.rs, h.rb = 'bamboo_mosaic', 'bamboo_mosaic_stairs', 'bamboo_mosaic_slab'
    red, col = 'red_terracotta', 'red_concrete'
    # the court
    for x in range(8, 47):
        for z in range(6, 46):
            g.set(x, 0, z, 'smooth_quartz' if abs(x - C) <= 1 else g.rng.choice(('stone_bricks', 'stone_bricks', 'polished_andesite', 'stone')) if abs(x - C) < 7 or z < 30 else g.rng.choice(('polished_andesite', 'stone_bricks', 'andesite')))
    # three terraces, each with its rail and heads
    for i, (a, z0, z1) in enumerate(((17, 7, 32), (15, 8, 30), (13, 9, 28))):
        y = 1 + i
        for x in range(C - a, C + a + 1):
            for z in range(z0, z1 + 1):
                ed = x in (C - a, C + a) or z in (z0, z1)
                g.set(x, y, z, 'chiseled_quartz_block' if ed and (x + z) % 4 == 0 else 'quartz_bricks' if ed else g.rng.choice(white) if i < 2 else 'smooth_quartz')
                if ed and not (abs(x - C) <= 4 and z == z1):
                    g.set(x, y + 1, z, 'diorite_wall'); 
                    if (x + z) % 4 == 0:
                        g.set(x, y + 2, z, 'quartz_slab[type=bottom,waterlogged=false]')
    for i in range(3):                                                 # the stair in three: the middle one carved
        for z, y in ((33 - i * 2 + 1, 1 + i), ):
            for x in range(C - 4, C + 5):
                w = abs(x - C)
                g.set(x, y, 35 - i * 2 - 1, stair('quartz_stairs', 'north') if w not in (2, ) else 'quartz_bricks')
                for k in range(35 - i * 2 - 2, 28 - 1, -1):
                    if g.empty(x, y, k):
                        g.set(x, y, k, 'smooth_quartz')
                if w == 2:
                    g.set(x, y + 1, 35 - i * 2 - 1, 'diorite_wall')
                elif w in (0, 1):
                    g.set(x, y, 35 - i * 2 - 1, stair('quartz_stairs', 'north'))
    for x in range(C - 4, C + 5):
        for z, y in ((33, 1), (31, 2), (29, 3)):
            for q in range(1, 3):
                if g.get(x, y + q, z) and 'wall' in g.get(x, y + q, z) and abs(x - C) != 2:
                    g.set(x, y + q, z, AIR)
    # the hall: eleven bays wide, columns before it
    X0, X1, Z0, Z1, F = C - 11, C + 11, 11, 24, 4
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            g.set(x, F - 1, z, 'polished_blackstone' if (x + z) % 2 else 'polished_deepslate')
            for y in range(F, F + 9):
                g.set(x, y, z, AIR)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            inner = X0 + 1 <= x <= X1 - 1 and Z0 + 1 <= z <= Z1 - 3
            edge = inner and (x in (X0 + 1, X1 - 1) or z in (Z0 + 1, Z1 - 3))
            post = (x - C) % 4 == 0 or (x in (X0 + 1, X1 - 1) and (z - Z0) % 4 == 1)
            for y in range(F, F + 7):
                if edge:
                    front = z == Z1 - 3
                    s = col if post else ('red_wool' if False else ('mangrove_planks' if y < F + 2 else 'yellow_stained_glass_pane' if y < F + 5 else 'warped_planks' if y == F + 6 else 'gold_block' if (x - C) % 4 == 2 else 'cyan_terracotta')) if front else (red if y < F + 5 else 'cyan_terracotta' if y == F + 5 else 'warped_planks')
                    g.set(x, y, z, s)
    for x in range(X0, X1 + 1, 1):                                     # the columns before the doors, their beam
        if (x - C) % 4 == 0 or x in (X0, X1):
            for y in range(F, F + 6):
                g.set(x, y, Z1, col if y > F else 'chiseled_quartz_block')
        g.set(x, F + 6, Z1, 'warped_planks' if (x - C) % 4 else 'gold_block'); g.set(x, F + 5, Z1, 'cyan_terracotta') if (x - C) % 4 else None
    for q in range(-1, 2):                                             # three doors
        for k in (-8, 0, 8) if q == 0 or True else ():
            for y in range(F, F + 4):
                g.set(C + k + q, y, Z1 - 3, AIR if abs(k) == 0 or q == 0 or True else 'mangrove_planks')
    y1 = yellowroof(h, X0, Z0, X1, Z1, F + 8, 3, 3)
    a0, a1, b0, b1 = X0 + 3, X1 - 3, Z0 + 3, Z1 - 3                    # the upper storey
    for x in range(a0, a1 + 1):
        for z in range(b0, b1 + 1):
            for y in range(F + 7, F + 16):
                ed = x in (a0, a1) or z in (b0, b1)
                if not ed:
                    g.set(x, y, z, AIR)
                elif y >= F + 10:
                    g.set(x, y, z, col if (x - C) % 4 == 0 and z in (b0, b1) or x in (a0, a1) and z in (b0, b1) else 'yellow_stained_glass_pane' if y in (F + 12, F + 13) else 'warped_planks' if y == F + 15 else red)
                elif g.empty(x, y, z):
                    g.set(x, y, z, red)
    y2 = yellowroof(h, a0, b0, a1, b1, F + 17, 3, 0)
    top = h.gable(a0 + 1, b0 + 0, a1 - 1, b1 - 0, F + 19, 'x', red, 1, 0, False, window=False)
    for x in range(a0 + 1, a1):
        g.set(x, top + 0, (b0 + b1) // 2, h.roof); g.set(x, top + 1, (b0 + b1) // 2, SL(h.rb))
    for s in (a0 + 1, a1 - 1):                                         # the ridge's dragons
        g.set(s, top + 1, (b0 + b1) // 2, 'gold_block'); g.set(s + (1 if s == a0 + 1 else -1), top + 1, (b0 + b1) // 2, 'cut_copper_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % ('west' if s == a0 + 1 else 'east')); g.set(s, top + 2, (b0 + b1) // 2, 'gold_block')
    g.set(C, top + 2, (b0 + b1) // 2, 'gold_block'); g.set(C, top + 3, (b0 + b1) // 2, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # the bell tower and the drum tower: square, on a red foot, two crossing roofs
    for s in (-1, 1):
        cx, cz = C + s * 15, 37
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                ed = max(abs(x - cx), abs(z - cz)) == 4
                for y in range(1, 8):
                    way = abs(z - cz) <= 0 and abs(x - cx) >= 4 and False
                    g.set(x, y, z, ('stone_bricks' if y < 3 else 'quartz_bricks' if y == 7 else red) if ed else 'mangrove_planks' if y == 7 else AIR)
                if ed:
                    g.set(x, 8, z, 'diorite_wall')
        for y in (1, 2, 3):                                            # its door looks into the court
            for q in (0,):
                g.set(cx - s * 4, y, cz + q, AIR)
        for y in range(1, 9):
            g.set(cx + s * 3, y, cz - 3, S('ladder', facing='south' if True else 'north', waterlogged='false'))
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                cor = abs(x - cx) == 2 and abs(z - cz) == 2
                for y in range(8, 13):
                    if cor:
                        g.set(x, y, z, col)
                    elif max(abs(x - cx), abs(z - cz)) == 2 and y == 12:
                        g.set(x, y, z, 'warped_planks')
        yy = yellowroof(h, cx - 2, cz - 2, cx + 2, cz + 2, 13, 2, 0)
        for x in range(cx - 1, cx + 2):
            for z in range(cz - 1, cz + 2):
                for y in range(13, 17):
                    g.set(x, y, z, red if y < 16 else 'warped_planks')
        yellowroof(h, cx - 1, cz - 1, cx + 1, cz + 1, 17, 2, 0)
        h.gable(cx - 2, cz - 1, cx + 2, cz + 1, 18, 'x', red, 1, 0, False, window=False); h.gable(cx - 1, cz - 2, cx + 1, cz + 2, 18, 'z', red, 1, 0, False, window=False)
        g.set(cx, 20, cz, 'gold_block'); g.set(cx, 21, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        if s < 0:
            g.set(cx, 12, cz, 'warped_planks'); g.set(cx, 11, cz, 'bell[attachment=ceiling,facing=north,powered=false]'); g.set(cx - 0, 12, cz, 'mangrove_planks')
        else:
            g.set(cx, 8, cz, 'mangrove_fence'); g.set(cx, 9, cz, 'red_wool'); g.set(cx - 1, 9, cz, 'white_wool'); g.set(cx + 1, 9, cz, 'white_wool')
        # the covered walk from its tower to the hall
        for z in range(28, 33):
            for x in (cx - 1, cx, cx + 1):
                pass
    for s in (-1, 1):
        x = C + s * 18
        for z in range(9, 33):
            for q in (0, s):
                g.set(x + q, 1, z, 'quartz_bricks' if q == 0 else 'stone_bricks') if g.empty(x + q, 1, z) else None
            for y in range(2, 6):
                g.set(x + s, y, z, red if (z - 9) % 4 else col) if y < 5 or True else None
            if (z - 9) % 4 == 0:
                for y in range(2, 6):
                    g.set(x - s * 0, y, z, col) if False else None
            g.set(x + s, 6, z, h.roof); g.set(x + s, 7, z, SL(h.rb)); g.set(x, 6, z, stair(h.rs, 'east' if s > 0 else 'west')); g.set(x + 2 * s, 6, z, stair(h.rs, 'west' if s > 0 else 'east'))
            if (z - 9) % 4 == 2:
                g.set(x, 5, z, lantern(hanging=True))
    for x in range(C - 18, C + 19):                                    # the back wall
        for y in range(1, 6):
            g.set(x, y, 5, red if (x - C) % 4 else col) if y > 1 else g.set(x, y, 5, 'stone_bricks')
        g.set(x, 6, 5, h.roof); g.set(x, 7, 5, SL(h.rb)); g.set(x, 6, 4, stair(h.rs, 'south')); g.set(x, 6, 6, stair(h.rs, 'north')); g.set(x, 0, 5, 'stone_bricks')
    # the gate of three doors
    for x in range(C - 11, C + 12):
        for z in (42, 43, 44):
            w = abs(x - C); dr = w <= 1 or 5 <= w <= 6
            for y in range(1, 7):
                hi = 5 if w <= 1 else 4
                g.set(x, y, z, AIR if dr and y < hi else ('stone_bricks' if y == 1 else 'gold_block' if y == hi and dr and z == 44 and w in (0, 5) else red))
    yellowroof(h, C - 11, 42, C + 11, 44, 8, 1, 0)
    for x in range(C - 11, C + 12):
        for z in (42, 43, 44):
            g.set(x, 7, z, 'cyan_terracotta' if x % 2 else 'warped_planks'); g.set(x, 8, z, h.roof)
        g.set(x, 9, 43, h.roof if abs(x - C) > 4 else red); g.set(x, 9, 42, stair(h.rs, 'south')) if abs(x - C) > 4 else None; g.set(x, 9, 44, stair(h.rs, 'north')) if abs(x - C) > 4 else None; g.set(x, 10, 43, SL(h.rb)) if abs(x - C) > 4 else None
    for x in range(C - 4, C + 5):
        for z in (42, 43, 44):
            for y in (9, 10, 11):
                g.set(x, y, z, col if abs(x - C) in (4, 0) and False or abs(x - C) == 4 else 'yellow_stained_glass_pane' if z != 43 and y == 10 and x % 2 else red if z != 43 else AIR)
    yellowroof(h, C - 4, 42, C + 4, 44, 12, 2, 0); h.gable(C - 4, 42, C + 4, 44, 13, 'x', red, 1, 0, False, window=False)
    for s in (-1, 1):
        for k in (0, 1):                                               # walls from gate to towers
            pass
        for x in range(C + s * 12, C + s * 12 + s * 0 + (1 if s > 0 else -1), s):
            pass
        g.set(C + s * 3, 6, 45, 'red_wool'); g.set(C + s * 3, 5, 45, 'red_wool'); g.set(C + s * 3, 4, 45, 'yellow_wool')
    for s in (-1, 1):
        h.gunstand(C + s * 15, 44, 1, 2, mat='quartz_bricks')
    # lions, incense, a pine in a pot
    for s in (-1, 1):
        x = C + s * 6
        for y, m in ((1, 'chiseled_quartz_block'), (2, 'cut_copper'), (3, 'waxed_exposed_copper')):
            g.set(x, y, 36, m)
        g.set(x, 1, 37, 'quartz_block'); g.set(x, 2, 37, 'cut_copper_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
    for x, z in ((C - 8, 32 - 1), (C + 8, 31)):
        g.set(x, 3, z, 'waxed_exposed_copper') if g.empty(x, 3, z) else None
        g.set(x, 4, z, FIRE) if g.empty(x, 4, z) else None
    # the hall within: the dragon throne, columns of gold, chests behind, beds in the loft
    h.throne(C, F, Z0 + 2, 'south', 'mangrove_stairs', 'gold_block', 'yellow_wool', 'quartz_stairs')
    for x in (C - 8, C - 4, C + 4, C + 8):
        for y in range(F, F + 9):
            g.set(x, y, Z0 + 6, 'gold_block' if abs(x - C) == 4 and y in (F, F + 8) else col)
    h.carpet(C - 1, Z0 + 5, C + 1, Z1 - 1, F, 'yellow', 'red')
    for x in (C - 6, C, C + 6):
        g.set(x, F + 7, Z0 + 7, lantern(hanging=True)) if False else h.chandelier(x, F + 9, Z0 + 7, 2)
    for x in range(X0 + 2, X1 - 1):                                    # a loft all round the hall
        for z in range(Z0 + 2, Z1 - 3):
            if abs(x - C) > 5:
                g.set(x, F + 7, z, 'mangrove_planks')
                if abs(x - C) == 6 and g.empty(x, F + 8, z):
                    g.set(x, F + 8, z, 'mangrove_fence')
    for y in range(F, F + 8):
        g.set(X0 + 2, y, Z1 - 4, S('ladder', facing='north', waterlogged='false')); g.set(X1 - 2, y, Z1 - 4, S('ladder', facing='north', waterlogged='false'))
    for i in range(3):
        p.bed(X0 + 3 + i, F + 8, Z0 + 3 + 1, 'north') if i < 1 else None
    p.bed(X0 + 4, F + 8, 15, 'north'); p.bed(X1 - 4, F + 8, 15, 'north'); p.bed(X1 - 5, F + 8, 15, 'north')
    p.chest(X0 + 2, F, Z0 + 2, 'south'); p.chest(X1 - 2, F, Z0 + 2, 'south'); p.chest(C - 5, F, Z0 + 2, 'south'); p.chest(X1 - 3, F + 8, Z0 + 5, 'south')
    h.armoury(X1 - 3, F, Z0 + 3, 'west'); h.shelves(X0 + 2, Z0 + 4, X0 + 2, Z0 + 8, F, 3)
    p.chest(C - 15, 1, 40, 'north'); p.chest(C + 15, 1, 40, 'north'); g.set(C + 14, 1, 40, *BARREL)
    return p


# =========================================================================================== the Sands
def sand(P):
    """The palace of the Sands (after the Alhambra and the great tombs of Agra and Samarkand): a high iwan in blue tiles, a ribbed dome of turquoise on a drum of windows, four slender minarets, a court with
    a long pool, orange trees and an arcade of thin pillars."""
    p = Plan('keep', P); g = p.g; C = 27
    wall = Stone(g, ('sandstone', 'cut_sandstone'), ('smooth_sandstone', 'smooth_sandstone', 'sandstone', 'cut_sandstone'), ('birch_planks',), 2, .0)
    h = Hand(p, wall, 'cut_sandstone', 'smooth_sandstone_stairs', 'smooth_sandstone_slab', 'smooth_sandstone', 'smooth_sandstone_stairs', 'smooth_sandstone_slab', 'cyan_stained_glass_pane', WOOD['jungle'], None, 'sandstone_wall')
    tile = ('prismarine_bricks', 'prismarine_bricks', 'warped_planks', 'dark_prismarine')
    blue = 'prismarine_bricks'
    for x in range(8, 47):
        for z in range(6, 47):
            g.set(x, 0, z, ('smooth_sandstone' if (x + z) % 2 else 'cut_sandstone') if z > 24 else 'smooth_sandstone')
    # a plinth under the palace
    for x in range(9, 46):
        for z in range(6, 25):
            ed = x in (9, 45) or z in (6, 24)
            g.set(x, 1, z, 'cut_sandstone' if ed else 'smooth_sandstone'); g.set(x, 2, z, 'smooth_sandstone' if not ed else SL('smooth_sandstone_slab'))
    for i in range(2):
        for x in range(C - 4, C + 5):
            g.set(x, 1 + i, 26 - i - 0, stair('smooth_sandstone_stairs', 'north'))
            if i == 0:
                g.set(x, 1, 25, 'smooth_sandstone')
    for x in range(C - 4, C + 5):
        g.set(x, 2, 24, 'smooth_sandstone')
    F = 3
    # the wings
    for s in (-1, 1):
        a, b = sorted((C + s * 7, C + s * 16))
        h.box(a, 8, b, 21, F, F + 8, 3, 0, floor='polished_granite', foot=False, belt=True)
        for face, zz in (('south', 21), ('north', 8)):                 # blind arches in two rows, their heads tiled
            for x in range(a + 1, b):
                for y in range(F + 1, F + 8):
                    k = (x - a) % 3
                    if k != 0 and y in (F + 1, F + 2, F + 3, F + 5, F + 6):
                        g.set(x, y, zz, 'cyan_stained_glass_pane' if y in (F + 2, F + 6) and face == 'south' and k == 1 else g.rng.choice(tile) if y in (F + 3, F + 6) else 'cut_sandstone')
        for x in range(a - 1, b + 2):                                  # a parapet of teeth
            for z in range(7, 23):
                if x in (a - 1, b + 1) or z in (7, 22):
                    g.set(x, F + 8, z, stair('smooth_sandstone_stairs', OPP[K.outward(x - (a + b) / 2, (z - 14.5) * .7)], 'top'))
                if (x in (a, b) or z in (8, 21)) and a <= x <= b and 8 <= z <= 21:
                    g.set(x, F + 9, z, 'cut_sandstone' if (x + z) % 2 else SL('smooth_sandstone_slab'))
        for x in range(a, b + 1):
            for z in range(8, 22):
                if g.empty(x, F + 8, z):
                    g.set(x, F + 8, z, 'smooth_sandstone')
        cx = (a + b) // 2                                              # a small dome on each
        for x, z, d, an in cells(3.1, cx, 14):
            for y in range(F + 9, F + 11):
                g.set(x, y, z, ('cyan_stained_glass_pane' if y == F + 10 and int(an / 45 + .5) % 2 == 0 else 'cut_sandstone') if d > 2 else AIR)
        h.onion(cx, 14, 2.9, F + 11, 6, blue, 'smooth_sandstone', ('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), .95, 1.12)
        for x, z, d, an in cells(1.9, cx, 14):
            g.set(x, F + 8, z, AIR)
    # the great hall in the middle and its iwan
    h.box(C - 8, 7, C + 8, 22, F, F + 13, 4, 0, floor='polished_granite', foot=False)
    for x in range(C - 7, C + 8):                                      # the frame of the great arch, tiled
        for y in range(F, F + 18):
            w, ht = abs(x - C), y - F
            arch = w <= 4 and ht < 9 + (4 - w) * .9 and ht < 13
            for z in (23, 24):
                if arch:
                    g.set(x, y, z, AIR)
                elif ht < 17:
                    band = w in (7, 5) or ht in (16, 14)
                    g.set(x, y, z, 'cut_sandstone' if band else ('gold_block' if ht % 6 == 3 else 'lapis_block' if ht % 6 in (2, 4) else 'dark_prismarine') if w == 6 else 'dark_prismarine' if ht == 15 else 'lapis_block' if (w + ht) % 4 == 0 and (w - ht) % 4 == 0 else 'prismarine_bricks')
                elif w % 2:
                    g.set(x, y, z, 'cut_sandstone' if z == 23 else SL('smooth_sandstone_slab'))
            if arch:                                                   # the back of the niche: tiles, a door, a window over it
                g.set(x, y, 22, 'cut_sandstone' if ht == 0 and False else AIR if w <= 1 and ht < 4 else 'cyan_stained_glass_pane' if w <= 2 and 5 <= ht <= 8 else 'dark_prismarine' if ht % 4 == 3 else 'smooth_sandstone' if w == 3 else 'prismarine_bricks')
            elif g.empty(x, y, 22) and ht < 15:
                g.set(x, y, 22, 'smooth_sandstone')
    for s in (-1, 1):                                                  # slim turrets at the frame's sides
        for y in range(F, F + 19):
            g.set(C + s * 8, y, 24, 'smooth_sandstone' if y % 4 else 'cut_sandstone'); g.set(C + s * 8, y, 23, 'smooth_sandstone')
        g.set(C + s * 8, F + 19, 24, 'prismarine_bricks'); g.set(C + s * 8, F + 20, 24, 'sandstone_wall'); g.set(C + s * 8, F + 21, 24, 'gold_block')
    # the drum and the dome
    DY = F + 14
    for x in range(C - 9, C + 10):
        for z in range(6, 24):
            if x in (C - 9, C + 9) or z in (6, 23):
                g.set(x, F + 13, z, stair('smooth_sandstone_stairs', OPP[K.outward(x - C, z - 14.5)], 'top')) if g.empty(x, F + 13, z) else None
            elif x in (C - 8, C + 8) or z in (7, 22):
                g.set(x, F + 14, z, 'cut_sandstone' if (x + z) % 2 else SL('smooth_sandstone_slab')) if g.empty(x, F + 14, z) else None
    for x, z, d, an in cells(6.6, C, 14):
        for y in range(DY - 1, DY + 6):
            k = int(an / (360 / 16) + .5) % 2
            if d > 5.5:
                g.set(x, y, z, 'cut_sandstone' if y in (DY, DY + 5) else 'cyan_stained_glass_pane' if y in (DY + 2, DY + 3) and k else g.rng.choice(tile) if y == DY + 4 else 'smooth_sandstone')
            else:
                g.set(x, y, z, AIR)
    h.onion(C, 14, 6.4, DY + 6, 14, blue, 'dark_prismarine', ('gold_block', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), .97, 1.13, 12)
    # four minarets
    for cx, cz, top in ((10, 8, 27), (44, 8, 27), (10, 43, 21), (44, 43, 21)):
        for y in range(0 if cz > 30 else 2, top + 1):
            t = y / top; r = 2.3 if y < 6 else 1.6
            for x, z, d, an in cells(r, cx, cz):
                edge = d > r - 1.0
                g.set(x, y, z, ('cut_sandstone' if y % 7 == 6 or y in (5, 6) else (g.rng.choice(tile) if y % 7 == 5 else 'smooth_sandstone')) if edge or y % 7 == 6 else 'smooth_sandstone')
        for lv in (top - 7, top):                                      # its balconies
            for x, z, d, an in cells(2.9, cx, cz):
                g.set(x, lv, z, stair('smooth_sandstone_stairs', OPP[K.outward(x - cx, z - cz)], 'top') if d > 2.2 else 'smooth_sandstone'); 
                if d > 2.2:
                    g.set(x, lv + 1, z, 'sandstone_wall')
        for a in range(4):
            dx, dz = ((1, 1), (1, -1), (-1, 1), (-1, -1))[a]
            for y in range(top + 1, top + 4):
                g.set(cx + dx, y, cz + dz, 'sandstone_wall')
        g.set(cx, top + 1, cz, lantern())
        h.onion(cx, cz, 1.9, top + 4, 4, 'prismarine_bricks', None, ('gold_block',), 1.0, 1.05)
    # the court's arcade: thin pillars in pairs, a roof one can walk
    for s in (-1, 1):
        xo, xi = C + s * 18, C + s * 14
        for z in range(25, 45):
            for x in range(min(xo, xi), max(xo, xi) + 1):
                if x == xo:
                    for y in range(1, 8):
                        g.set(x, y, z, 'cut_sandstone' if y in (1, 7) else wall(y))
                    if z % 4 == 1:
                        g.set(x, 4, z, 'iron_bars'); g.set(x, 5, z, 'iron_bars')
                elif x == xi:
                    k = (z - 25) % 4
                    for y in range(1, 6):
                        g.set(x, y, z, ('chiseled_sandstone' if y == 1 else 'sandstone_wall') if k == 0 and y < 4 else 'cut_sandstone' if k == 0 else (stair('smooth_sandstone_stairs', 'south' if k == 3 else 'north', 'top') if y == 5 and k in (1, 3) else g.rng.choice(tile) if y == 5 and False else AIR))
                    g.set(x, 5, z, g.get(x, 5, z) if k in (0, 1, 3) else 'smooth_sandstone')
                g.set(x, 6, z, 'smooth_sandstone' if x != xi else g.rng.choice(tile))
            g.set(xi, 7, z, 'cut_sandstone' if z % 2 else SL('smooth_sandstone_slab')); g.set(xo, 8, z, 'cut_sandstone' if z % 2 else SL('smooth_sandstone_slab'))
            if (z - 25) % 4 == 2:
                g.set(xi + s * 2, 5, z, lantern(hanging=True))
    # the gate and its wall
    for x in range(C - 15, C + 16):
        w = abs(x - C)
        for z in (44, 45):
            for y in range(1, 7 + (5 if w < 6 else 0)):
                arch = w <= 2 and y < 6 + (2 - w)
                g.set(x, y, z, AIR if arch else 'cut_sandstone' if y == 1 or w == 5 or w < 6 and y == 11 else ('dark_prismarine' if w == 4 or y == 10 else 'lapis_block' if (w + y) % 4 == 0 and (w - y) % 4 == 0 else 'prismarine_bricks') if w < 5 and z == 45 and y > 1 else wall(y, 1))
            if w >= 6:
                g.set(x, 7, z, 'cut_sandstone' if x % 2 else SL('smooth_sandstone_slab'))
            else:
                g.set(x, 12, z, 'cut_sandstone' if x % 2 == 0 else SL('smooth_sandstone_slab'))
        for y in (1,):
            g.set(x, 0, 46, 'smooth_sandstone') if w < 4 else None
    # the pool, the trees, the paths
    for z in range(28, 41):
        for x in range(C - 2, C + 3):
            ed = abs(x - C) == 2 or z in (28, 40)
            g.set(x, 0, z, 'cut_sandstone' if ed else 'prismarine_bricks'); g.set(x, 1, z, SL('smooth_sandstone_slab') if ed else AIR)
            if not ed:
                g.set(x, 0, z, 'water[level=0]')
    for z in (31, 34, 37):
        g.set(C, 0, z, 'sea_lantern') if z == 34 else None
    for s in (-1, 1):
        for z in (30, 34, 38):
            x = C + s * 8
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    g.set(x + dx, 0, z + dz, 'grass_block[snowy=false]')
            for y in range(1, 4):
                g.set(x, y, z, 'jungle_log[axis=y]')
            for dy, r in ((3, 1.5), (4, 1.9), (5, 1.2)):
                for a, b, d, an in cells(r, x, z):
                    if g.empty(a, dy, b):
                        g.set(a, dy, b, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]' if g.rng.random() < .8 else 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]')
    # within: the hall under the dome, a fountain, the seat; stairs up the wings, beds and stores
    for x in range(C - 7, C + 8):
        for z in range(8, 22):
            g.set(x, F, z, 'polished_granite' if (x + z) % 2 else 'smooth_sandstone')
            for y in range(F + 1, DY + 1):
                if y < DY - 1 or math.hypot(x - C, z - 14) < 5.6:
                    g.set(x, y, z, AIR)
    for x in range(C - 1, C + 2):
        for y in range(F + 1, F + 5):
            g.set(x, y, 22, AIR)
        g.set(x, F, 22, 'smooth_sandstone'); g.set(x, F - 1 + 1, 23, 'smooth_sandstone'); g.set(x, F, 24, 'smooth_sandstone')
    for x in range(C - 4, C + 5):
        g.set(x, F, 23, 'smooth_sandstone'); g.set(x, F, 24, 'smooth_sandstone'); g.set(x, F, 25, stair('smooth_sandstone_stairs', 'north')); g.set(x, 1, 25, 'smooth_sandstone'); g.set(x, 2, 25, 'smooth_sandstone'); g.set(x, 2, 26, stair('smooth_sandstone_stairs', 'north')); g.set(x, 1, 26, 'smooth_sandstone'); g.set(x, 1, 27, stair('smooth_sandstone_stairs', 'north'))
    for y in range(F + 1, F + 12):                                     # the corners bent in to carry the drum
        for sx in (-1, 1):
            for sz in (-1, 1):
                k = max(0, y - (F + 8))
                for q in range(k + 1):
                    for r in range(k + 1 - q):
                        g.set(C + sx * (7 - q), y, 14 + sz * (7 - r) - (1 if sz > 0 else -1), g.rng.choice(tile) if k else 'cut_sandstone') if 8 <= 14 + sz * (7 - r) - (1 if sz > 0 else -1) <= 21 else None
    h.throne(C, F + 1, 8, 'south', 'jungle_stairs', 'gold_block', 'cyan_wool', 'smooth_sandstone_stairs')
    h.carpet(C - 1, 11, C + 1, 21, F + 1, 'cyan', 'orange')
    h.chandelier(C, DY + 5, 14, 7, 2)
    for s in (-1, 1):
        for y in (F + 1, F + 2, F + 3):                                # doors to the wings
            for k in (7, 8):
                g.set(C + s * k, y, 17, AIR)
        for z in (11, 14):
            g.set(C + s * 5, F + 1, z, 'chiseled_sandstone'); g.set(C + s * 5, F + 2, z, lantern())
    for s in (-1, 1):
        h.gunstand(C + s * 12, 19, F + 9, 1)
    a = C - 16
    for y in range(F + 1, F + 9):
        g.set(a + 1, y, 9, S('ladder', facing='south', waterlogged='false')); g.set(C + 15, y, 9, S('ladder', facing='south', waterlogged='false'))
    h.dorm(C - 14, F + 1, 11, 3); h.shelves(C - 15, 20, C - 11, 20, F + 1, 3); h.table(C - 12, 15, C - 12, 17, F + 1); p.chest(C - 9, F + 1, 9, 'south')
    h.armoury(C + 15, F + 1, 13, 'west'); p.chest(C + 11, F + 1, 9, 'south'); p.chest(C + 12, F + 1, 9, 'south'); g.set(C + 10, F + 1, 20, *BARREL); g.set(C + 11, F + 1, 20, *BARREL); g.set(C + 13, F + 1, 20, 'blast_furnace[facing=north,lit=true]')
    for x in (C - 12, C + 12):
        g.set(x, F + 7, 18, lantern(hanging=True)); g.set(x, F + 7, 11, lantern(hanging=True))
    p.chest(C - 14, F + 9, 10, 'south'); p.chest(C - 17, 1, 28, 'east'); p.chest(C + 17, 1, 28, 'west')
    return p



# =========================================================================================== the red earth
def terra(P):
    """The kasbah of the red earth (after Ait Benhaddou and Taos): houses of mud piled on one another like steps, towers that lean in as they climb with a lace of openings at the top, beams that stick out,
    ladders from roof to roof, a way in that winds."""
    p = Plan('keep', P); g = p.g; C = 27
    wall = Stone(g, ('mud_bricks', 'terracotta', 'mud_bricks'), ('terracotta',), ('mud_bricks', 'brown_terracotta'), 4, .035)
    h = Hand(p, wall, 'cut_red_sandstone', 'red_sandstone_stairs', 'red_sandstone_slab', 'packed_mud', 'red_sandstone_stairs', 'red_sandstone_slab', 'orange_stained_glass_pane', WOOD['acacia'], None, 'red_sandstone_wall')
    beam = 'stripped_acacia_log'
    for x in range(9, 46):
        for z in range(7, 46):
            if math.hypot((x - C) / 19., (z - 26) / 20.) < 1.03:
                g.set(x, 0, z, g.rng.choice(('mud_bricks', 'packed_mud', 'coarse_dirt', 'mud_bricks')))
    def house(x0, z0, x1, z1, y0, y1, open_=('south',), beams=True, win=True, floor='acacia_planks'):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ex, ez = x in (x0, x1), z in (z0, z1); cor = ex and ez
                if y0 <= 1 and g.get(x, 0, z) is None:
                    g.set(x, 0, z, 'packed_mud')
                for y in range(y0, y1 + 1):
                    if ex or ez:
                        g.set(x, y, z, wall(y, y0))
                    else:
                        g.set(x, y, z, floor if y == y0 and y0 > 1 else 'packed_mud' if y == y1 else AIR)
                if ex or ez:                                           # a soft parapet, its corners up like horns
                    g.set(x, y1 + 1, z, 'packed_mud' if not cor else 'mud_bricks'); 
                    if cor:
                        g.set(x, y1 + 2, z, SL('red_sandstone_slab'))
        if beams:
            for x in range(x0 + 2, x1 - 1, 3):
                for z, f in ((z0 - 1, 'z'), (z1 + 1, 'z')):
                    if g.empty(x, y1 - 1, z):
                        g.set(x, y1 - 1, z, beam + '[axis=z]')
            for z in range(z0 + 2, z1 - 1, 3):
                for x in (x0 - 1, x1 + 1):
                    if g.empty(x, y1 - 1, z):
                        g.set(x, y1 - 1, z, beam + '[axis=x]')
        if win:
            for x in range(x0 + 3, x1 - 1, 4):
                for z in (z0, z1):
                    for y in (y0 + 3,):
                        g.set(x, y, z, 'orange_stained_glass_pane')
            for z in range(z0 + 3, z1 - 1, 4):
                for x in (x0, x1):
                    g.set(x, y0 + 3, z, 'orange_stained_glass_pane')
        g.set((x0 + x1) // 2, y1 - 1, (z0 + z1) // 2, lantern(hanging=True))
    def tower(cx, cz, r, y0, top, floors=()):
        """Four-sided, leaning in; near its top a lace of holes in rows, horns at the corners."""
        for y in range(y0, top + 1):
            q = r - round((y - y0) / max(1, top - y0) * 1.35)
            for x in range(cx - q, cx + q + 1):
                for z in range(cz - q, cz + q + 1):
                    ex, ez = abs(x - cx) == q, abs(z - cz) == q; k = (x - cx) if ez else (z - cz); t = top - y
                    if not (ex or ez):
                        g.set(x, y, z, 'acacia_planks' if y in floors else 'packed_mud' if y == top - 1 else AIR if q > 1 or y < top else wall(9)); continue
                    s = wall(y, y0)
                    if not (ex and ez):
                        if t in (2, 5) and k % 2 == 0:
                            s = 'smooth_red_sandstone_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % ('north' if ez else 'west') if False else 'brown_terracotta'
                        elif t == 7:
                            s = 'cut_red_sandstone'
                        elif t in (3, 4) and k % 2 == 0:
                            s = 'orange_stained_glass_pane' if k == 0 else 'brown_terracotta'
                        elif (y - y0) % 7 == 4 and k == 0 and t > 8:
                            s = 'orange_stained_glass_pane'
                    g.set(x, y, z, s)
        q = r - 1
        for x in (cx - q, cx + q):
            for z in (cz - q, cz + q):
                g.set(x, top + 1, z, 'cut_red_sandstone'); g.set(x, top + 2, z, 'red_sandstone_wall'); g.set(x, top + 3, z, SL('red_sandstone_slab')) if False else None
        for k in range(-q + 1, q):
            for x, z in ((cx + k, cz - q), (cx + k, cz + q), (cx - q, cz + k), (cx + q, cz + k)):
                g.set(x, top + 1, z, 'cut_red_sandstone' if k == 0 else SL('red_sandstone_slab'))
    # the outer ring: low houses round a court that is not square, every one its own height
    house(11, 30, 19, 38, 1, 6); house(35, 29, 43, 37, 1, 5); house(10, 19, 17, 30, 1, 8); house(37, 18, 44, 29, 1, 7)
    house(13, 9, 24, 20, 1, 9); house(30, 9, 41, 19, 1, 10)
    # the great house in the middle, in three steps, drawing back
    house(17, 8, 37, 22, 1, 12, win=False); house(19, 9, 35, 19, 12, 19); house(22, 10, 32, 17, 19, 25)
    # towers
    tower(15, 11, 4, 1, 21, (9, 15)); tower(39, 11, 4, 1, 24, (10, 17)); tower(11, 34, 3, 1, 13, (6,)); tower(43, 33, 3, 1, 12, (6,)); tower(33, 14, 3, 19, 33, (25,))
    tower(21, 41, 3, 1, 14, (6,)); tower(33, 41, 3, 1, 15, (6,))
    h.gunstand(21, 41, 14, 1); h.gunstand(33, 41, 15, 1)
    # the wall between, and the gate between two towers
    for a, b in (((13, 38), (18, 41)), ((36, 41), (42, 37))):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for k in range(n * 2 + 1):
            x, z = round(a[0] + (b[0] - a[0]) * k / n / 2), round(a[1] + (b[1] - a[1]) * k / n / 2)
            for y in range(1, 7):
                g.set(x, y, z, wall(y, 1)); g.set(x, 0, z, 'packed_mud')
            g.set(x, 7, z, 'terracotta' if k % 4 < 2 else SL('red_sandstone_slab'))
    for x in range(24, 31):
        for z in (40, 41, 42):
            for y in range(1, 11):
                w = abs(x - C); arch = w <= 1 and y < 5 or w == 2 and y < 4
                g.set(x, y, z, AIR if arch else 'cut_red_sandstone' if (w == 3 or y in (5,)) and z == 42 else wall(y, 1))
            g.set(x, 11, z, 'terracotta' if x % 2 else SL('red_sandstone_slab'))
        for k, m in ((7, 'brown_terracotta'), (8, 'yellow_terracotta'), (9, 'brown_terracotta')):
            if (x + k) % 2:
                g.set(x, k, 42, m)
    for s in (-1, 1):
        g.set(C + s * 3, 5, 43, 'yellow_wool'); g.set(C + s * 3, 4, 43, 'red_wool'); g.set(C + s * 3, 6, 43, 'yellow_wool')
    # the court: an oven, pots, a cloth over the stalls, a cactus
    for x in range(20, 25):                                            # cloths between posts
        for z in range(31, 35):
            if (x, z) in ((20, 31), (20, 34), (24, 31), (24, 34)):
                for y in (1, 2, 3):
                    g.set(x, y, z, 'acacia_fence')
            g.set(x, 4, z, ('orange_wool', 'yellow_wool', 'red_wool')[(x) % 3])
    g.set(21, 1, 31, *BARREL); g.set(22, 1, 31, SL('acacia_slab', 'top')); g.set(23, 1, 31, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in (1, 2, 3):
                if abs(dx) + abs(dz) + (y - 1) < 3:
                    g.set(33 + dx, y, 32 + dz, 'terracotta' if (dx or dz or y == 3) else AIR)
    g.set(33, 1, 33, 'furnace[facing=south,lit=true]'); g.set(33, 4, 32, FIRE)
    g.set(20, 0, 26, 'sand'); [g.set(20, y, 26, 'cactus[age=0]') for y in (1, 2)]
    # stairs and ladders: from the court to the roofs, from roof to roof
    for q in (-1, 0, 1):                                               # the great house's door
        for y in (1, 2, 3, 4):
            g.set(C + q, y, 22, AIR if abs(q) < 1 or y < 4 else wall(9))
        g.set(C + q, 5, 22, beam + '[axis=x]')
    h.stair_up(28, 13, 21, 0, 'east', 1) if False else None
    def lad(x, z, a, b, f):
        """A ladder on a wall, with a way through the parapet at its head."""
        dx, dz = DIRS[OPP[f]]
        for y in range(a, b + 1):
            g.set(x, y, z, S('ladder', facing=f, waterlogged='false'))
            if g.empty(x + dx, y, z + dz) and y < b:
                g.set(x + dx, y, z + dz, wall(9))
        for y in (b, b + 1, b + 2):
            g.set(x + dx, y, z + dz, AIR)
        for y in (a, a + 1):
            g.set(x - dx, y, z - dz, AIR) if g.get(x - dx, y, z - dz) and 'log' in g.get(x - dx, y, z - dz) else None
    lad(20, 23, 1, 13, 'south'); lad(34, 20, 13, 20, 'south'); lad(24, 18, 20, 26, 'south')
    for y in range(1, 13):                                             # and within, from the hall to the rooms above
        g.set(35, y, 20, S('ladder', facing='west', waterlogged='false')); g.set(36, y, 20, wall(9))
    # doors into the smaller houses
    for x, z in ((15, 30), (17, 26), (37, 24), (13, 20), (14, 19)):
        for y in (1, 2):
            g.set(x, y, z, AIR)
    for x, z, f in ((19, 34, 'e'), (35, 33, 'w')):
        for y in (1, 2):
            g.set(x, y, z, AIR)
    for (x, z) in ((17, 14), (37, 14), (18, 14 - 3)):
        for y in (1, 2):
            g.set(x, y, z, AIR) if (x, z) != (17, 14) else None
    # within
    for x in range(18, 37):
        for z in range(9, 22):
            g.set(x, 0, z, 'smooth_red_sandstone' if (x + z) % 2 else 'packed_mud')
    for x in (22, 32):
        for z in (12, 18):
            for y in range(1, 12):
                g.set(x, y, z, beam + '[axis=y]' if y not in (1, 11) else 'cut_red_sandstone')
    h.throne(C, 1, 9, 'south', 'acacia_stairs', 'gold_block', 'yellow_wool', 'red_sandstone_stairs'); h.carpet(C - 1, 12, C + 1, 21, 1, 'orange', 'yellow')
    h.chandelier(C, 11, 15, 2, 2); p.chest(20, 1, 9, 'south'); p.chest(34, 1, 9, 'south'); g.set(35, 1, 9, *BARREL)
    h.dorm(22, 13, 11, 3); p.bed(31, 13, 11, 'north'); p.chest(33, 13, 10, 'south'); h.table(25, 15, 28, 15, 13)
    p.chest(23, 20, 11, 'south'); h.shelves(25, 11, 28, 11, 20, 2)
    h.armoury(15, 1, 32); p.chest(17, 1, 37, 'north'); g.set(38, 1, 30, *BARREL); g.set(37, 1, 36, 'hay_block[axis=y]'); p.chest(38, 1, 36, 'north'); g.set(12, 1, 22, 'loom[facing=east]'); g.set(12, 1, 24, 'hay_block[axis=y]')
    for x, y0, z in ((30, 13, 19), (27, 20, 17), (24, 13, 19)):        # from the terraces into the upper rooms
        for y in (y0, y0 + 1):
            g.set(x, y, z, AIR)
    p.bed(12, 1, 27, 'west') if False else None
    return p


# =========================================================================================== the North
def north(P):
    """The hall of the North (after the stave churches and the pogosts of the lakes): roof over roof in dark shingles with dragons at every gable, a high steeple in five steps, a gallery all round, a ring
    of sharpened logs with watch posts, runestones, fires."""
    p = Plan('keep', P); g = p.g; C = 27
    base = lambda y=9, y0=0: g.rng.choice(('cobblestone', 'stone', 'andesite', 'cobblestone', 'mossy_cobblestone'))
    pl = lambda y=9, y0=0: g.rng.choice(('spruce_planks',) * 6 + ('dark_oak_planks',))
    h = Hand(p, pl, 'stripped_spruce_log[axis=y]', 'cobblestone_stairs', 'cobblestone_slab', 'dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab', 'yellow_stained_glass_pane', WOOD['spruce'], None, 'cobblestone_wall')
    log = 'spruce_log[axis=y]'
    for x in range(9, 46):
        for z in range(7, 46):
            if math.hypot((x - C) / 18.6, (z - 26.5) / 19.6) < 1.0:
                w = abs(x - C) <= 1 and z > 30
                g.set(x, 0, z, 'spruce_planks' if w and z % 3 else 'stripped_spruce_log[axis=x]' if w else g.rng.choice(('coarse_dirt', 'podzol[snowy=false]', 'coarse_dirt', 'rooted_dirt', 'coarse_dirt')))
    # the ring of logs on its bank
    done = set()
    for a in range(0, 1440):
        t = math.radians(a / 4); x, z = round(C + math.cos(t) * 18.4), round(26.5 + math.sin(t) * 19.4)
        if (x, z) in done or abs(x - C) <= 2 and z > 30:
            continue
        done.add((x, z)); n = 5 + (1 if (x * 7 + z * 3) % 3 == 0 else 0)
        g.set(x, 0, z, base()); g.set(x, 1, z, base())
        for y in range(2, n):
            g.set(x, y, z, log)
        g.set(x, n, z, 'spruce_fence')
        for r, y, s in ((17.3, 4, SL('spruce_slab', 'top')), (16.4, 4, SL('spruce_slab', 'top'))):
            xx, zz = round(C + math.cos(t) * r), round(26.5 + math.sin(t) * (r + 1))
            if (xx, zz) not in done and not (abs(xx - C) <= 3 and zz > 30):
                g.set(xx, y, zz, s)
    # the gate: two posts carved like prows, a roofed fighting deck
    for s in (-1, 1):
        for x in (C + s * 3, C + s * 4):
            for z in (44, 45):
                for y in range(1, 10 if x == C + s * 3 else 7):
                    g.set(x, y, z, log if y > 1 else base())
        for z in (43, 44, 45):
            g.set(C + s * 3, 0, z, base()); g.set(C + s * 4, 0, z, base())
    for x in range(C - 4, C + 5):
        for z in range(42, 47):
            g.set(x, 6, z, 'spruce_planks')
            if x in (C - 4, C + 4) or z in (42, 46):
                g.set(x, 7, z, 'spruce_fence')
                if z == 46:
                    g.set(x, 5, z, stair('spruce_stairs', 'north', 'top'))
        if abs(x - C) <= 2:
            for z in (44, 45):
                for y in range(1, 6):
                    g.set(x, y, z, AIR if y < 5 else 'dark_oak_planks')
    for x in (C - 4, C + 4):
        for z in (42, 46):
            for y in (7, 8, 9):
                g.set(x, y, z, log)
    h.gable(C - 4, 42, C + 4, 46, 10, 'x', pl, 1, 1, False, window=False)
    for y in range(1, 7):
        g.set(C - 4, y, 42 - 0, S('ladder', facing='north', waterlogged='false')) if False else g.set(C - 4, y, 43, S('ladder', facing='north', waterlogged='false'))
        g.set(C - 4, y, 44, log)
    g.set(C - 4, 6, 43, S('ladder', facing='north', waterlogged='false')); g.set(C - 4, 7, 43, AIR)
    for s in (-1, 1):                                                  # from the gate's deck along the wall
        g.set(C + s * 4, 7, 42, AIR); g.set(C + s * 4, 8, 42, AIR); g.set(C + s * 5, 5, 42, 'spruce_planks'); g.set(C + s * 5, 6, 42, AIR); g.set(C + s * 5, 7, 42, AIR); g.set(C + s * 6, 4, 42, 'spruce_planks'); g.set(C + s * 6, 5, 42, AIR); g.set(C + s * 6, 6, 42, AIR)
    # the hall's foot of stone, with a gallery
    X0, X1, Z0, Z1 = 16, 38, 12, 31
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            ed = x in (X0 - 1, X1 + 1) or z in (Z0 - 1, Z1 + 1)
            g.set(x, 0, z, base()); g.set(x, 1, z, base() if ed else 'spruce_planks'); 
    def dragon(x, y, z, f):
        """A prow at the end of a ridge: neck, head, tongue."""
        dx, dz = DIRS[f]
        for i, (a, b, s) in enumerate(((0, 0, 'dark_oak_planks'), (1, 1, 'dark_oak_planks'), (1, 2, stair('dark_oak_stairs', OPP[f])), (2, 1, 'dark_oak_fence') if False else (1, 0, stair('dark_oak_stairs', OPP[f], 'top')))):
            g.set(x + dx * a, y + b, z + dz * a, s)
        g.set(x + dx * 2, y + 2, z + dz * 2, stair('dark_oak_stairs', OPP[f], 'top'))
    def lean(x0, z0, x1, z1, y, n=3):
        """A pent roof all round, n deep, going up toward the wall inside it."""
        for i in range(n):
            l, r, t, b = x0 + i, x1 - i, z0 + i, z1 - i
            for x in range(l, r + 1):
                for z in range(t, b + 1):
                    if x in (l, r) or z in (t, b):
                        cor = x in (l, r) and z in (t, b)
                        g.set(x, y + i, z, 'dark_oak_planks' if cor else stair('dark_oak_stairs', 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'))
    # the gallery: posts, small arches, a pent roof
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            ed = x in (X0, X1) or z in (Z0, Z1); k = (x - X0) if z in (Z0, Z1) else (z - Z0)
            for y in range(2, 6):
                if ed:
                    dr = z == Z1 and abs(x - C) <= 1
                    g.set(x, y, z, AIR if dr and y < 5 else log if k % 3 == 0 or (x in (X0, X1) and z in (Z0, Z1)) or z == Z0 and k % 3 == 0 else ('spruce_planks' if y == 2 else 'spruce_fence' if y == 3 and False else stair('spruce_stairs', ('east' if k % 3 == 1 else 'west') if z in (Z0, Z1) else ('south' if k % 3 == 1 else 'north'), 'top') if y == 5 else AIR))
                else:
                    g.set(x, y, z, AIR)
    lean(X0 - 1, Z0 - 1, X1 + 1, Z1 + 1, 6, 4)
    # the nave: staves, a steep roof, a second storey of light
    a0, a1, b0, b1 = X0 + 3, X1 - 3, Z0 + 3, Z1 - 3
    for x in range(a0, a1 + 1):
        for z in range(b0, b1 + 1):
            ex, ez = x in (a0, a1), z in (b0, b1); k = (x - a0) if ez else (z - b0)
            for y in range(2, 13):
                if ex or ez:
                    g.set(x, y, z, log if ex and ez or k % 4 == 0 else 'yellow_stained_glass_pane' if y in (10, 11) and k % 4 == 2 else 'stripped_spruce_log[axis=%s]' % ('x' if ez else 'z') if y in (9, 12) else pl())
                else:
                    g.set(x, y, z, AIR)
    for q in (-1, 0, 1):
        for y in (2, 3, 4):
            g.set(C + q, y, b1, AIR if y < 4 or q == 0 else 'spruce_planks')
        for z in (Z1 + 2, ):
            g.set(C + q, 1, z, stair('cobblestone_stairs', 'north'))
        g.set(C + q, 1, Z1 + 1, base())
    top = h.gable(a0, b0, a1, b1, 13, 'z', pl, 2, 1, False, window=False) if False else None
    # the main roof runs along the hall; a cross roof over the door
    u = (a0 + a1) // 2
    top = h.gable(a0, b0, a1, b1, 13, 'z', pl, 1, 2, False)
    for q in range(-1, 2):
        for y in (14, 15, 16):
            for z in (b0, b1):
                g.set(C + q, y, z, 'yellow_stained_glass_pane' if y < 16 or q == 0 else pl())
    dragon(C, top, b1 + 2, 'south'); dragon(C, top, b0 - 2, 'north')
    # the porch: its own little gable
    for x in range(C - 3, C + 4):
        for z in range(Z1 - 0, Z1 + 1):
            pass
    h.gable(C - 3, Z1 - 3, C + 3, Z1 + 1, 7, 'z', pl, 1, 0, False, window=False); dragon(C, 11, Z1 + 1, 'south')
    # the great tower: four-sided, then eight; a silver onion on it, four about its shoulders, others on the ridges (after Kizhi)
    silver = ('polished_andesite', 'polished_andesite', 'andesite', 'polished_diorite')
    sz = 19
    def bulb(cx, cz, r, y, n, hh):
        """A drum of logs with little windows and its onion; a collar of shingles under it."""
        for yy in range(y, y + n):
            for x, z, d, a in cells(r, cx, cz):
                g.set(x, yy, z, AIR if d < r - 1.05 and r > 2 else 'yellow_stained_glass_pane' if r > 2 and yy in (y + n - 3, y + n - 2) and int(a / 45 + .5) * 45 % 90 == 0 and abs((a + 22.5) % 45 - 22.5) < 14 else 'stripped_spruce_log[axis=y]' if yy < y + n - 1 else 'dark_oak_planks')
        for x, z, d, a in cells(r + 1, cx, cz):
            if d > r + .3:
                g.set(x, y + n - 1, z, stair('dark_oak_stairs', OPP[K.outward(x - cx, z - cz)]))
        h.onion(cx, cz, r, y + n, hh, silver, None, ('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), .86, 1.25)
    for x in range(C - 5, C + 6):
        for z in range(sz - 5, sz + 6):
            ed = max(abs(x - C), abs(z - sz)) == 5; cor = abs(x - C) == 5 and abs(z - sz) == 5; k = (x - C) if abs(z - sz) == 5 else (z - sz)
            for y in range(17, 25):
                g.set(x, y, z, (log if cor else 'yellow_stained_glass_pane' if y in (21, 22) and abs(k) == 2 else 'dark_oak_planks' if y == 24 else 'stripped_spruce_log[axis=%s]' % ('x' if abs(z - sz) == 5 else 'z')) if ed else 'spruce_planks' if y in (17, 24) else AIR)
    lean(C - 6, sz - 6, C + 6, sz + 6, 24, 3)
    bulb(C, sz, 3.6, 25, 8, 11)
    for sx in (-1, 1):
        for q in (-1, 1):
            bulb(C + sx * 5, sz + q * 5, 1.6, 25, 3, 5)
    for x, z in ((a0 + 1, b1 - 2), (a1 - 1, b1 - 2)):                  # on the nave's shoulders
        bulb(x, z, 1.6, 13, 4, 5)
    bulb(C, b1 - 2, 1.6, top - 1, 3, 5)
    # turrets at the corners of the nave
    for x in (a0 + 1, a1 - 1):
        for z in (b1 - 1, ):
            pass
    # rune stones, fires, wood, racks
    for x, z in ((18, 37), (36, 37), (20, 41)):
        for y in range(1, 4):
            g.set(x, y, z, 'stone' if y < 3 else 'stone_slab[type=bottom,waterlogged=false]')
        g.set(x, 2, z, 'chiseled_stone_bricks')
    for x in (C - 5, C + 5):
        g.set(x, 0, 36, 'cobblestone'); g.set(x, 1, 36, FIRE)
        for dx, dz in DIRS.values():
            g.set(x + dx, 1, 36 + dz, 'cobblestone_slab[type=bottom,waterlogged=false]')
    for y in (1, 2):
        for z in range(24, 29):
            g.set(41, y, z, 'spruce_log[axis=x]')
    for z in range(20, 24):
        g.set(12, 1, z, 'spruce_fence'); g.set(12, 2, z, 'spruce_fence' if z in (20, 23) else 'spruce_trapdoor[facing=east,half=bottom,open=false,powered=false,waterlogged=false]')
    for x in (15, 39):
        h.gunstand(x, 37, 1, 5, mat='spruce_log[axis=y]', edge='spruce_planks')
        for y in range(1, 6):
            g.set(x + (2 if x < C else -2), y, 37, S('ladder', facing='east' if x < C else 'west', waterlogged='false'))
    # within: the long fire, benches, the high seat, lofts with beds
    for x in range(a0 + 1, a1):
        for z in range(b0 + 1, b1):
            g.set(x, 1, z, 'spruce_planks' if (x + z) % 7 else 'dark_oak_planks')
    for z in range(20, 25):
        g.set(C, 1, z, FIRE.replace('signal_fire=false', 'signal_fire=true') if z % 2 == 0 else 'cobblestone'); g.set(C - 1, 1, z, 'stone_bricks'); g.set(C + 1, 1, z, 'stone_bricks'); 
    h.throne(C, 2, b0 + 1, 'south', 'dark_oak_stairs', 'gold_block', 'blue_wool', 'cobblestone_stairs')
    for s in (-1, 1):
        x = C + s * 4
        for z in range(19, 26):
            g.set(x, 2, z, SL('spruce_slab', 'top')); g.set(x + s, 2, z, stair('spruce_stairs', 'east' if s > 0 else 'west'))
            if z % 3 == 0:
                g.set(x, 3, z, 'candle[candles=3,lit=true,waterlogged=false]')
        for z in (b0 + 1, b0 + 5, b0 + 9):
            pass
        for x in range(C + s * 5, C + s * 8, s):                       # the lofts
            for z in range(b0 + 1, b1):
                g.set(x, 7, z, 'spruce_planks')
                if x == C + s * 5:
                    g.set(x, 8, z, 'spruce_fence')
        for y in range(2, 9):
            g.set(C + s * 7, y, b1 - 1, S('ladder', facing='north', waterlogged='false'))
        for z in (b0 + 2, b0 + 5, b0 + 8):
            p.bed(C + s * 7, 8, z, 'north')
        p.chest(C + s * 7, 2, b0 + 1, 'south')
    for z in (17, 22, 26):
        h.chandelier(C, 13, z, 2, 1)
    for x in range(C - 5, C + 6):                                      # the steeple's floor over the nave
        for z in range(sz - 5, sz + 6):
            if g.get(x, 17, z) in (None, AIR):
                g.set(x, 17, z, 'spruce_planks')
    for y in range(8, 34):
        s = 0
    p.chest(C - 6, 8, b0 + 1, 'south'); h.armoury(X0 + 1, 2, 14); p.chest(X1 - 1, 2, 14, 'west'); g.set(X1 - 1, 2, 16, *BARREL); g.set(X1 - 1, 2, 17, *BARREL)
    for q in (0,):                                                     # side doors to the gallery
        for y in (2, 3):
            g.set(a0, y, 21, AIR); g.set(a1, y, 21, AIR)
    for x, z in ((C - 9, 29), (C + 9, 29), (C - 9, 14), (C + 9, 14)):
        g.set(x, 5, z, lantern(hanging=True))
    return p


CASTLES = {'folk_kara': kara, 'folk_sand': sand, 'folk_terra': terra, 'folk_snow': north}
