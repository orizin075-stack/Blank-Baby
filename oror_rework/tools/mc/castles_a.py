"""castles_a.py: the castles of the West, of Wa and of Hua (r113)."""
import math
from castlekit import *  # noqa: F401,F403


# =========================================================================================== the West
def west(P):
    """The white castle on its rock (after Neuschwanstein and the Loire): a gatehouse between two turrets, a yard that is no rectangle, a palace with a steep roof and dormers, a great round tower
    with a stair turret at its shoulder, a square tower, a chapel with a rose window."""
    p = Plan('keep', P); g = p.g; C = 27
    wall = Stone(g, ('stone_bricks', 'andesite', 'cobblestone', 'stone_bricks'), ('calcite', 'calcite', 'polished_diorite', 'calcite'), ('diorite', 'polished_andesite'), 4, .08)
    h = Hand(p, wall, 'stone_bricks', 'stone_brick_stairs', 'stone_brick_slab', 'deepslate_tiles', 'deepslate_tile_stairs', 'deepslate_tile_slab', 'light_blue_stained_glass_pane', WOOD['oak'], 'stone_bricks', 'stone_brick_wall')
    cop = ('waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper_stairs', 'waxed_oxidized_cut_copper_slab')
    # the yard: its corners where the rock had them
    yard = [(13, 19), (13, 35), (20, 38), (34, 38), (41, 33), (41, 22), (36, 12), (16, 12)]
    def within(x, z):
        c = False
        for i in range(len(yard)):
            (x0, z0), (x1, z1) = yard[i], yard[i - 1]
            if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
                c = not c
        return c
    for x in range(12, 43):
        for z in range(11, 40):
            if within(x, z):
                w = abs(x - C) < 2 and z > 24 or abs(z - 27) < 1.5 and 17 < x < 37
                g.set(x, 0, z, g.rng.choice(('stone_bricks', 'polished_andesite', 'andesite')) if w else g.rng.choice(('grass_block[snowy=false]', 'grass_block[snowy=false]', 'moss_block', 'cobblestone')))
    for (a, b, i) in (((13, 20), (13, 35), 'east'), ((14, 36), (20, 38), 'north'), ((34, 38), (40, 34), 'north'), ((41, 33), (41, 22), 'west')):
        h.curtain(a, b, 0, 8, i)
    # the palace
    h.box(14, 10, 32, 21, 0, 8, 4, 4, 3, pier=True, skip='')
    h.box(14, 10, 32, 21, 8, 14, 4, 3, 2, foot=False)
    top = h.gable(14, 10, 32, 21, 15, 'x', lambda y: wall(9), 2, 1)
    for x in (18, 23, 28):                                             # dormers toward the yard
        for q in (-1, 0, 1):
            for y in range(15, 19):
                g.set(x + q, y, 21, wall(9) if q else ('light_blue_stained_glass_pane' if y in (16, 17) else wall(9)))
            for k in range(1, 4):
                g.set(x + q, 19 - abs(q), 21 - k + 1, stair('deepslate_tile_stairs', 'east' if q < 0 else 'west') if q else 'deepslate_tiles')
        g.set(x, 20, 21, SL('deepslate_tile_slab')); g.set(x, 20, 22, 'oak_fence')
    for x, z in ((16, 13), (30, 18), (24, 12)):                        # chimneys
        for y in range(18, 29):
            g.set(x, y, z, 'bricks' if y < 28 else 'brick_wall')
        g.set(x, 29, z, FIRE)
    # the great tower and the stair turret on its shoulder
    h.round(35, 14, 4.4, 0, 33, (8, 14, 20, 26), True, 7, 3, 'west')
    h.cone(35, 14, 4.6, 34, 13, ('oak_fence', 'gold_block'))
    h.round(39, 18, 2.1, 0, 38, (), False, 6, 2, None, foot=False)
    for y in range(1, 34):
        g.set(39, y, 18, 'stone_brick_wall' if y > 32 else S('ladder', facing='west', waterlogged='false')); g.set(40, y, 18, 'stone_bricks')
    h.cone(39, 18, 2.6, 39, 9, None, 1.05, .3, cop[:2])
    # the square tower behind the palace's other end
    h.box(11, 8, 18, 15, 0, 23, 7, 0, belt=False, foot=True)
    for y0 in (3, 10, 17):
        for f, (x, z) in (('west', (11, 11)), ('north', (14, 8)), ('north', (15, 8)), ('west', (11, 12))):
            for y in range(y0, y0 + 3):
                g.set(x, y, z, h.glass)
    for y in (8, 14, 19):
        h.floor(12, 9, 17, 14, y, 'oak_planks')
    for x in range(10, 20):
        for z in range(7, 17):
            if x in (10, 19) or z in (7, 16):
                f = K.outward(x - 14.5, z - 11.5); g.set(x, 23, z, stair(h.ts, OPP[f], 'top')); g.set(x, 24, z, 'stone_bricks' if (x + z) % 3 else SL(h.tb))
            else:
                g.set(x, 24, z, 'oak_planks')
    h.hip(11, 8, 18, 15, 25, 2, 0); g.set(14, 33, 11, 'oak_fence'); g.set(15, 33, 12, 'oak_fence')
    for y in range(1, 25):
        g.set(16, y, 9, S('ladder', facing='south', waterlogged='false'))
    # the chapel against the east wall
    h.box(33, 22, 39, 31, 0, 7, 4, 4, 2, pier=True)
    h.gable(33, 22, 39, 31, 8, 'z', lambda y: wall(9), 2, 0, mat=cop)
    for q, y in ((0, 6), (0, 8), (-1, 7), (1, 7), (0, 7)):
        g.set(36 + q, y + 1, 31, 'yellow_stained_glass_pane' if q or y != 7 else 'orange_stained_glass_pane')
    h.arch(36, 0, 31, 'south', 1, 3); h.arch(33, 0, 26, 'west', 0, 2)
    for y in range(15, 23):
        g.set(36, y, 26, 'stone_bricks' if y < 17 else 'waxed_oxidized_cut_copper' if y < 20 else 'waxed_oxidized_cut_copper_slab[type=bottom,waterlogged=false]' if y == 20 else AIR)
    for z in (25, 27, 29):
        for s in (-2, 2):
            g.set(36 + s, 1, z, stair('oak_stairs', 'south')); g.set(36 + s // 2, 1, z, stair('oak_stairs', 'south'))
    g.set(36, 1, 23, 'polished_andesite'); g.set(36, 2, 23, 'candle[candles=4,lit=true,waterlogged=false]'); g.set(35, 1, 23, 'gold_block'); g.set(37, 1, 23, 'gold_block'); h.chandelier(36, 9, 27, 3)
    # the corner towers of the yard
    h.round(13, 36, 3.2, 0, 12, (8,), True, 7, 2, 'north', 'east'); h.gunstand(13, 36, 13, 1)
    h.round(41, 34, 3.2, 0, 11, (8,), True, 7, 2, 'north', 'west'); h.gunstand(41, 34, 12, 1)
    for cx, cz, y in ((13, 36, 12), (41, 34, 11)):
        for x, z, d, a_ in cells(4.4, cx, cz):
            if d > 2.2:
                g.set(x, y + 2, z, AIR)
                if not g.empty(x, y + 1, z):
                    g.set(x, y + 1, z, SL(h.tb))
    # the gatehouse
    h.box(22, 34, 32, 41, 0, 11, 5, 0, belt=True, foot=False)
    for x in range(23, 32):
        for z in range(35, 41):
            g.set(x, 5, z, 'oak_planks'); g.set(x, 0, z, 'polished_andesite')
    for s in (22, 32):
        h.round(s, 41, 2.6, 0, 14, (5, 11), False, 6, 2, 'north'); h.cone(s, 41, 3.1, 15, 11, None, 1.2, .5)
    h.gable(22, 34, 32, 40, 12, 'x', lambda y: wall(9), 1, 1)
    for q in (-2, -1, 0, 1, 2):
        for z in (34, 41):
            for y in range(1, 6):
                g.set(C + q, y, z, AIR if y < 6 - (abs(q) == 2) - (0 if abs(q) < 2 else 0) and not (abs(q) == 2 and y > 4) else 'stone_bricks')
        g.set(C + q, 5, 41, 'iron_bars'); g.set(C + q, 5, 34, 'stone_bricks')
        for y in (7, 8, 9):
            g.set(C + q, y, 41, h.glass if q in (-1, 0, 1) else 'stone_bricks')
    for q in (-3, 3):
        for y in (6, 7, 8, 9):
            g.set(C + q, y, 42, 'blue_wool' if y != 7 else 'white_wool')
    for y in range(1, 6):
        g.set(23, y, 36, S('ladder', facing='east', waterlogged='false'))
    g.set(23, 5, 36, S('ladder', facing='east', waterlogged='false'))
    for z in range(42, 45):                                            # the apron before it
        for x in range(C - 3, C + 4):
            g.set(x, 0, z, 'polished_andesite' if abs(x - C) < 3 else 'stone_bricks')
        for s in (-3, 3):
            g.set(C + s, 1, z, 'stone_brick_wall')
    for s in (-3, 3):
        g.set(C + s, 2, 44, lantern())
    # the yard: a well, a tree, the smith's lean-to, a stair to the wall walk
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            g.set(19 + dx, 1, 31 + dz, 'stone_brick_wall' if dx or dz else 'water[level=0]'); g.set(19 + dx, 0, 31 + dz, 'stone_bricks')
    for s in (-1, 1):
        g.set(19 + s, 2, 31, 'oak_fence'); g.set(19 + s, 3, 31, 'oak_fence')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            g.set(19 + dx, 4, 31 + dz, SL('deepslate_tile_slab') if dx or dz else 'deepslate_tiles')
    for y in range(1, 6):
        g.set(31, y, 26, 'oak_log[axis=y]') if False else None
    for x, z, d, a in cells(2.6, 22, 26):
        g.set(x, 0, z, 'grass_block[snowy=false]')
    for y in range(1, 6):
        g.set(22, y, 26, 'oak_log[axis=y]')
    for dy, r in ((4, 2.4), (5, 2.7), (6, 2.2), (7, 1.2)):
        for x, z, d, a in cells(r, 22, 26):
            if g.empty(x, dy, z) and g.rng.random() < .9:
                g.set(x, dy, z, 'oak_leaves[distance=1,persistent=true,waterlogged=false]')
    for z in range(23, 31):                                            # the lean-to along the west wall
        for x in range(14, 18):
            g.set(x, 0, z, 'cobblestone')
        for i, x in enumerate((17, 16, 15, 14)):
            g.set(x, 4 + (i + 1) // 2, z, SL('spruce_slab', 'top' if i % 2 == 0 else 'bottom')) if g.empty(x, 4 + (i + 1) // 2, z) else None
        if z in (23, 26, 30):
            for y in (1, 2, 3):
                g.set(17, y, z, 'oak_fence')
    h.armoury(14, 1, 24); g.set(14, 1, 29, 'blast_furnace[facing=east,lit=true]'); g.set(14, 1, 28, 'hay_block[axis=y]'); g.set(14, 1, 30, *BARREL); g.set(15, 3, 26, lantern(hanging=True)) if g.empty(15, 3, 26) else None
    h.stair_up(33, 1, 36, 7, 'east', 1) if False else None
    for x, z0, z1 in ((13, 33, 34), (14, 32, 34)):                     # from the corner towers to the wall walk
        for z in range(z0, z1 + 1):
            for y in (9, 10):
                g.set(x, y, z, AIR)
    for z in (31, 32):
        for x in (40, 41):
            for y in (9, 10):
                g.set(x, y, z, AIR)
            g.set(x, 8, z, 'stone_bricks')
    for s in (22, 32):                                                 # into the gate's turrets
        for y in (1, 2):
            g.set(s + (1 if s < C else -1), y, 39, AIR)
    for x, z in ((37, 16), (38, 16), (37, 17), (38, 17), (38, 18)):    # from the great tower's third room to its stair turret, and up to the look-out
        g.set(x, 20, z, 'oak_planks')
        for y in (21, 22):
            g.set(x, y, z, AIR)
    for x in (38, 39, 40):
        for z in (17, 18, 19):
            if (x, z) != (39, 18) and x < 40:
                g.set(x, 33, z, 'oak_planks')
    p.chest(38, 34, 17, 'south')
    # within the palace: the hall, a gallery, the rooms above
    h.floor(15, 11, 31, 20, 0, 'polished_andesite', 'dark_oak_planks'); h.arch(24, 0, 21, 'south', 1, 4)
    for q in (-1, 0, 1):
        g.set(24 + q, 0, 22, 'polished_andesite')
    h.throne(24, 1, 11, 'south', 'dark_oak_stairs', 'gold_block', 'blue_wool')
    h.carpet(23, 14, 25, 20, 1, 'blue', 'white')
    for x in (18, 21, 27, 30):                                         # posts down the hall
        for z in (14, 18):
            for y in range(1, 8):
                g.set(x, y, z, 'oak_log[axis=y]' if y not in (1, 7) else 'stone_bricks')
    h.chandelier(24, 7, 16, 1, 2); h.table(28, 16, 28, 16, 1) if False else None
    h.table(16, 15, 16, 19, 1); p.chest(15, 1, 11, 'south'); p.chest(31, 1, 11, 'south')
    for y in range(1, 15):
        g.set(31, y, 20, S('ladder', facing='west', waterlogged='false')) if y < 15 else None
    h.dorm(16, 9, 12, 3); h.dorm(26, 9, 12, 2); h.shelves(22, 11, 24, 11, 9); p.chest(20, 9, 11, 'south'); h.table(20, 16, 23, 16, 9); h.chandelier(24, 14, 16, 1)
    for x in range(15, 32):                                            # a wall with a door between the rooms
        pass
    h.arch(32, 0, 14, 'east', 0, 2, deep=2); h.arch(32, 8, 14, 'east', 0, 2, deep=2); h.arch(18, 0, 12, 'east', 0, 2, deep=2)
    p.chest(35, 27, 16, 'north') if False else p.chest(37, 27, 14, 'west'); p.chest(13, 20, 14, 'east')
    h.flag(35, 49, 14, 'blue_wool', 4, 2) if False else None
    h.flag(C, 21, 37, 'blue_wool', 3, 2) if False else None
    for y in range(19, 23):
        g.set(C, y, 37, 'oak_fence')
    h.flag(C, 22, 37, 'blue_wool', 4, 2)
    return p


# =========================================================================================== Wa
def tileroof(h, x0, z0, x1, z1, y, out=2, up=2, close=False):
    """The eaves of a storey: a shallow roof all round, its edge a slab lower and its corners lifted, white under it."""
    g = h.g
    for o in range(out, -up, -1):
        yy = y + out - o if o < out else y
        l, r, t, b = x0 - o, x1 + o, z0 - o, z1 + o
        if l > r or t > b:
            break
        for x in range(l, r + 1):
            for z in range(t, b + 1):
                if x in (l, r) or z in (t, b):
                    f = 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'; cor = x in (l, r) and z in (t, b)
                    if o == out:
                        g.set(x, y, z, SL(h.rb, 'top') if not cor else h.roof)
                        if cor:
                            g.set(x, y + 1, z, SL(h.rb))
                    else:
                        g.set(x, yy, z, h.roof if cor else stair(h.rs, f))
                        if o > 0 and g.empty(x, yy - 1, z):
                            g.set(x, yy - 1, z, 'white_concrete' if o == 1 else SL('dark_oak_slab', 'top')) if o == 1 else None


def chidori(h, x, y, z, f, w, deep=3, gold=True, white='white_concrete'):
    """A gable that stands on the slope of a roof and looks out: the three-cornered kind."""
    g = h.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for k in range(0, deep + 1):
        for q in range(-w, w + 1):
            top = y + w - abs(q); a, b = x + sx * q - dx * k, z + sz * q - dz * k
            if k == 0 and abs(q) < w:
                for yy in range(y, top):
                    g.set(a + dx * 0, yy, b, white if (q or yy != y + 1) else 'dark_oak_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f if False else white)
            for kk in ((-1, 0) if k == 0 else (0,)):
                aa, bb = a - dx * kk * 1 + (0), b - dz * kk
                g.set(aa, top, bb, stair(h.rs, ({1: ('west', 'east'), 0: ('north', 'south')}[sx][1 if q < 0 else 0])) if q else h.roof)
                if q == 0:
                    g.set(aa, top + 1, bb, SL(h.rb))
    if gold:
        g.set(x + dx, y + w - 1, z + dz, 'gold_block')


def wa(P):
    """The castle of Wa (after Himeji): a stone foot that leans in as it climbs, the great keep of five roofs at one corner of a small high yard, three lesser keeps at the others, roofed galleries from one to
    the next; below, a gate one has to turn through."""
    p = Plan('keep', P); g = p.g
    stone = lambda y=9, y0=0: g.rng.choice(('andesite', 'stone', 'andesite', 'cobblestone', 'polished_andesite', 'stone'))
    h = Hand(p, stone, 'dark_oak_planks', 'andesite_stairs', 'andesite_slab', 'deepslate_tiles', 'deepslate_tile_stairs', 'deepslate_tile_slab', 'dark_oak_fence', WOOD['dark_oak'], None, 'andesite_wall')
    W_, D_ = 'white_concrete', 'dark_oak_log[axis=y]'
    # the ground: a raked yard before the wall, the wall's own shape under it
    for x in range(10, 45):
        for z in range(5, 45):
            if 34 <= z and 13 <= x <= 41 or z < 34:
                g.set(x, 0, z, 'gravel' if (x + z) % 5 else 'andesite')
    # the stone foot: high, leaning, its corners of longer stones; hollow (a store and a well under the keep)
    H = 8
    lean = (3, 2.3, 1.7, 1.2, .8, .5, .3, .1, 0)
    for y in range(1, H + 1):
        o = round(lean[y - 1])
        for x in range(13 - o, 42 + o):
            for z in range(8 - o, 33 + o):
                ed = min(x - (13 - o), (41 + o) - x, z - (8 - o), (32 + o) - z); cor = (x - (13 - o) < 2 or (41 + o) - x < 2) and (z - (8 - o) < 2 or (32 + o) - z < 2)
                g.set(x, y, z, ('polished_andesite' if (y % 2) == (x + z) % 2 or cor and y % 3 == 0 else 'stone') if cor and ed == 0 else stone() if ed < 3 or y == H else AIR)
    def storey(x0, z0, x1, z1, y, tall, win=True, floor=True):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ex, ez = x in (x0, x1), z in (z0, z1); k = x - x0 if ez else z - z0; n = x1 - x0 if ez else z1 - z0
                for yy in range(y, y + tall + 1):
                    if not (ex or ez):
                        g.set(x, yy, z, 'spruce_planks' if yy == y and floor else AIR); continue
                    cor = ex and ez; low = yy < y + 2
                    s = 'dark_oak_planks' if low else W_
                    if cor:
                        s = D_ if low else W_
                    elif win and yy in (y + 3, y + 4 if tall > 5 else y + 3) and k % 4 in (1, 2) and 1 <= k <= n - 1:
                        s = 'dark_oak_fence'
                    elif yy == y + tall:
                        s = W_
                    g.set(x, yy, z, s)
    # the great keep
    KX, KZ = 21, 16; lv = [(9, 8, 9, 6), (8, 7, 17, 5), (7, 6, 24, 4), (5, 5, 30, 4)]   # half width, half depth, floor, height
    for i, (a, b, y, t) in enumerate(lv):
        storey(KX - a + 1 if False else KX - a, KZ - b, KX + a, KZ + b, y, t)
        if i < 3:
            na, nb, ny, nt = lv[i + 1]
            tileroof(h, KX - a, KZ - b, KX + a, KZ + b, y + t, 2, ny - y - t + 1 if False else 2)
            for x in range(KX - a + 1, KX + a):
                for z in range(KZ - b + 1, KZ + b):
                    if not (KX - na <= x <= KX + na and KZ - nb <= z <= KZ + nb):
                        yy = y + t + 1 + min(1, min(x - (KX - a), KX + a - x, z - (KZ - b), KZ + b - z) - 1 + 0)
                        g.set(x, min(ny, yy + 0), z, h.roof)
                    for yy in range(y + t, ny):
                        if KX - na < x < KX + na and KZ - nb < z < KZ + nb:
                            g.set(x, yy, z, AIR)
    # its gables: a great one west and east on the second roof, pairs and a curved one before
    chidori(h, KX, 23, KZ + 8, 'south', 4, 3); chidori(h, KX, 23, KZ - 8, 'north', 4, 3)
    chidori(h, KX - 5, 16, KZ + 9, 'south', 2, 2, False); chidori(h, KX + 5, 16, KZ + 9, 'south', 2, 2, False)
    chidori(h, KX - 9, 23, KZ, 'west', 4, 3); chidori(h, KX + 9, 23, KZ, 'east', 4, 3)
    for q in range(-3, 4):                                             # the curved gable
        t = 29 + (2 if abs(q) < 2 else 1 if abs(q) == 2 else 0)
        for k in (0, 1):
            g.set(KX + q, t, KZ + 7 + k, h.roof if abs(q) < 2 else stair(h.rs, 'east' if q < 0 else 'west'))
        for yy in range(29, t):
            g.set(KX + q, yy, KZ + 7, W_)
    g.set(KX, 30, KZ + 8, 'gold_block')
    # the top roof, two fish of gold
    tileroof(h, KX - 5, KZ - 5, KX + 5, KZ + 5, 34, 2, 3)
    h.gable(KX - 3, KZ - 3, KX + 3, KZ + 3, 37, 'x', W_, 1, 1, False, window=False)
    for s in (-4, 4):
        g.set(KX + s, 42, KZ, 'gold_block'); g.set(KX + s, 43, KZ, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for x in range(KX - 4, KX + 5):                                    # a rail round the top room
        for z in range(KZ - 4, KZ + 5):
            g.set(x, 34, z, 'spruce_planks') if g.get(x, 34, z) == AIR else None
    # the lesser keeps
    def small(cx, cz, a, b, up=2):
        y = 9
        for i in range(up):
            q = a - i, b - i
            storey(cx - q[0], cz - q[1], cx + q[0], cz + q[1], y, 5 if i == 0 else 4); y += 5 if i == 0 else 4
            if i < up - 1:
                tileroof(h, cx - q[0], cz - q[1], cx + q[0], cz + q[1], y, 2, 1); y += 1
                for x in range(cx - q[0] + 1, cx + q[0]):
                    for z in range(cz - q[1] + 1, cz + q[1]):
                        g.set(x, y, z, 'spruce_planks')
        tileroof(h, cx - q[0], cz - q[1], cx + q[0], cz + q[1], y, 2, 2)
        h.gable(cx - q[0] + 1, cz - q[1] + 1, cx + q[0] - 1, cz + q[1] - 1, y + 2, 'x' if a >= b else 'z', W_, 1, 1, False, window=False)
        for x in range(cx - q[0] + 1, cx + q[0]):
            for z in range(cz - q[1] + 1, cz + q[1]):
                g.set(x, y, z, W_) if g.empty(x, y, z) else None
    small(37, 12, 4, 4, 2); small(37, 28, 4, 4, 2); small(17, 29, 4, 3, 1)
    # the roofed galleries between them, about the small yard
    for (x0, z0, x1, z1, ax) in ((31, 10, 33, 13, 'x'), (35, 17, 39, 23, 'z'), (22, 27, 32, 31, 'x'), (14, 24, 18, 26, 'z')):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ed = z in (z0, z1) if ax == 'x' else x in (x0, x1)
                for y in range(9, 14):
                    g.set(x, y, z, 'spruce_planks' if y == 9 else (('dark_oak_planks' if y < 11 else 'dark_oak_fence' if y == 12 and (x + z) % 3 == 0 else W_) if ed else AIR))
        if ax == 'x':
            h.gable(x0, z0, x1, z1, 14, 'x', W_, 1, 1, False, window=False)
        else:
            h.gable(x0, z0, x1, z1, 14, 'z', W_, 1, 1, False, window=False)
    for x, z, f in ((30, 12, 'east'), (34, 12, 'east'), (37, 16, 'south'), (37, 24, 'south'), (33, 29, 'east'), (21, 29, 'east'), (16, 26, 'south'), (16, 23, 'south'), (13 + 3, 24, 'south')):
        dx, dz = DIRS[f]
        for k in (-1, 0, 1):
            for y in (10, 11):
                g.set(x + dx * k, y, z + dz * k, AIR)
    # the yard between them
    for x in range(31, 35):
        for z in range(14, 27):
            if g.get(x, 9, z) is None:
                g.set(x, 8, z, 'gravel' if (x * 2 + z) % 5 else 'moss_block')
    for y in range(9, 13):
        g.set(32, y, 20, 'cherry_log[axis=y]')
    for dy, r in ((12, 2.5), (13, 2.9), (14, 2.2)):
        for x, z, d, a in cells(r, 32, 20):
            if g.empty(x, dy, z) and g.rng.random() < .85:
                g.set(x, dy, z, 'cherry_leaves[distance=1,persistent=true,waterlogged=false]')
    # the stair through the foot, the gate below: one turns twice
    for i in range(9):                                                 # up against the face of the foot, through the gallery's wall
        z = 38 - i
        for q in range(-1, 4):
            for y in range(1, i + 1 + (q in (-1, 3))):
                g.set(23 + q, y, z, stone())
        for q in range(3):
            g.set(23 + q, i + 1, z, stair('andesite_stairs', 'north'))
            for y in range(i + 2, 13):
                g.set(23 + q, y, z, AIR)
        for q in (-1, 3):
            if z > 32:
                g.set(23 + q, i + 2, z, 'andesite_wall')
    for q in range(3):
        for z in (28, 29):
            g.set(23 + q, 9, z, 'spruce_planks')
    for y in (10, 11):
        g.set(29, y, 27, AIR)
    for x in range(21, 28):
        g.set(x, 14, 32, SL('deepslate_tile_slab')) if g.empty(x, 14, 32) else None
    # the outer wall and its gate house, set across from the stair
    for (x0, x1, z) in ((13, 23, 43), (31, 41, 43)):
        for x in range(x0, x1 + 1):
            g.set(x, 1, z, stone()); g.set(x, 2, z, stone()); g.set(x, 3, z, 'dark_oak_planks'); g.set(x, 4, z, W_ if (x % 5) else 'dark_oak_fence'); g.set(x, 5, z, h.roof)
            for s, f in ((-1, 'south'), (1, 'north')):
                g.set(x, 5, z + s, stair(h.rs, f)); 
            g.set(x, 6, z, SL(h.rb))
    for x in (13, 41):
        for z in range(37, 43):
            g.set(x, 1, z, stone()); g.set(x, 2, z, stone()); g.set(x, 3, z, 'dark_oak_planks'); g.set(x, 4, z, W_); g.set(x, 5, z, h.roof); g.set(x, 6, z, SL(h.rb))
            for s, f in ((-1, 'east'), (1, 'west')):
                g.set(x + s, 5, z, stair(h.rs, f))
    for x in range(23, 32):                                            # the gate house
        for z in range(41, 45):
            g.set(x, 0, z, 'polished_andesite')
            for y in range(1, 5):
                g.set(x, y, z, (D_ if x in (24, 30) else stone() if y < 3 else W_) if x in (23, 24, 30, 31) else AIR)
            for y in range(5, 9):
                ed = x in (23, 31) or z in (41, 44)
                g.set(x, y, z, 'dark_oak_planks' if y in (5, 6) and ed or y == 5 else ('dark_oak_fence' if y == 7 and x % 3 == 1 else W_) if ed else AIR)
    tileroof(h, 23, 41, 31, 44, 9, 1, 1); h.gable(24, 41, 30, 44, 10, 'x', W_, 1, 0, False, window=False)
    for x in range(24, 31):
        for z in (42, 43):
            g.set(x, 9, z, 'spruce_planks')
    g.set(25, 4, 42, lantern(hanging=True)); g.set(29, 4, 42, lantern(hanging=True))
    for x, z in ((16, 39), (39, 41), (33, 37), (20, 37)):              # lanterns of stone, a pine
        g.set(x, 1, z, 'andesite_wall'); g.set(x, 2, z, 'polished_andesite'); g.set(x, 3, z, lantern()); g.set(x, 0, z, 'andesite')
    for y in range(1, 6):
        g.set(37 - (y > 2) - (y > 4), y, 38, 'spruce_log[axis=y]')
    for x0, y0, r in ((36, 5, 2.2), (35, 6, 1.6), (38, 3, 1.4)):
        for x, z, d, a in cells(r, x0, 38):
            g.set(x, y0, z, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]') if g.empty(x, y0, z) else None
    for x in (15, 39):                                                 # gun platforms behind the outer wall's corners
        h.gunstand(x, 40, 1, 6, mat='andesite')
    # inside: the hall of mats with the seat of honour, ladders up, stores in the foot
    for x in range(KX - 8, KX + 9):
        for z in range(KZ - 7, KZ + 8):
            g.set(x, 9, z, ('bamboo_mosaic' if (x // 2 + z) % 2 else 'bamboo_planks'))
    h.throne(KX, 10, KZ - 7, 'south', 'cherry_stairs', 'gold_block', 'red_wool', 'dark_oak_stairs')
    for x in (KX - 5, KX + 5):
        for z in (KZ - 4, KZ, KZ + 4):
            for y in range(10, 15):
                g.set(x, y, z, D_)
    for x, z in ((KX - 3, KZ + 1), (KX + 3, KZ + 1)):
        g.set(x, 14, z, lantern(hanging=True))
    h.carpet(KX - 1, KZ - 4, KX + 1, KZ + 7, 10, 'red')
    for (x, z, a, b) in ((KX + 8, KZ - 6, 1, 9), (KX + 7, KZ - 5, 10, 17), (KX - 6, KZ - 4, 18, 24), (KX + 4, KZ - 3, 25, 30)):
        for y in range(a, b + 1):
            g.set(x, y, z - 1, D_ if y > 8 else stone()) if g.empty(x, y, z - 1) else None
            g.set(x, y, z, S('ladder', facing='south', waterlogged='false'))
    h.dorm(KX - 5, 18, KZ - 4, 3); p.chest(KX + 3, 18, KZ - 6, 'south'); h.shelves(KX - 2, KZ - 5, KX, KZ - 5, 25, 2); p.chest(KX - 3, 31, KZ - 3, 'south'); h.table(KX - 1, KZ, KX + 1, KZ, 25)
    p.chest(KX - 7, 10, KZ - 6, 'south'); h.armoury(KX - 7, 10, KZ + 1)
    for x in range(17, 38, 5):                                         # the store in the foot
        g.set(x, 1, 13, *BARREL); g.set(x, 2, 13, *BARREL); g.set(x, 1, 26, 'hay_block[axis=y]'); g.set(x, 7, 20, lantern(hanging=True)); g.set(x, 7, 14, lantern(hanging=True)); g.set(x, 7, 27, lantern(hanging=True))
    p.chest(18, 1, 12, 'south'); p.chest(24, 1, 12, 'south')
    for x, z in ((37, 10), (37, 30), (16, 30)):
        p.chest(x, 10, z, 'west' if x > 30 else 'north')
    for x, y, z in [(x, 11, 31) for x in (28, 31)] + [(x, 11, 32) for x in (35, 38)] + [(41, 11, z) for z in (11, 13, 27, 30)] + [(x, 11, 8) for x in (18, 24, 36, 38)] + [(12, 11, z) for z in (13, 19)] + [(x, 11, 32) for x in (15, 18)]:   # loopholes
        g.set(x, y, z, AIR)
    # from the galleries into the keep
    for y in (10, 11):
        g.set(KX + 9, y, 12, AIR); g.set(16, y, KZ + 8, AIR); g.set(16, y, KZ + 7, AIR) if False else None
    return p


CASTLES = {'folk': west, 'folk_wa': wa}
