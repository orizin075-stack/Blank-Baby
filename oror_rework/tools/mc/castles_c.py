"""castles_c.py: the castles of the deep wood, of the dark, of the ash and of the ice (r113)."""
import math
from castlekit import *  # noqa: F401,F403


# =========================================================================================== the deep wood
def jungle(P):
    """The temple of the deep wood (after Angkor): two terraces with galleries, a tower like a lotus bud at each corner and the highest over the middle, steep stairs, a causeway with serpents for rails, the
    wood growing over all of it."""
    p = Plan('keep', P); g = p.g; C = 27; Z = 23
    wall = Stone(g, ('mossy_cobblestone', 'mossy_stone_bricks'), ('stone_bricks', 'andesite', 'stone_bricks', 'mossy_stone_bricks', 'tuff_bricks'), ('mossy_cobblestone', 'cracked_stone_bricks'), 3, .1)
    h = Hand(p, wall, 'stone_bricks', 'stone_brick_stairs', 'stone_brick_slab', 'tuff_bricks', 'tuff_brick_stairs', 'tuff_brick_slab', 'iron_bars', WOOD['jungle'], None, 'mossy_stone_brick_wall')
    for x in range(8, 47):
        for z in range(4, 46):
            if z < 42 or abs(x - C) < 5:
                g.set(x, 0, z, g.rng.choice(('mossy_cobblestone', 'moss_block', 'stone_bricks', 'mossy_stone_bricks')) if z < 42 else 'stone_bricks')
    def bud(cx, cz, r, y, hh, door=()):
        """The tower: a square room with doors, then rings that draw in, each with its points; a lotus on top."""
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                ed = max(abs(x - cx), abs(z - cz)) == r; cor = abs(x - cx) == r and abs(z - cz) == r
                for yy in range(y, y + 5):
                    g.set(x, yy, z, ('chiseled_stone_bricks' if yy == y + 4 and not cor else 'stone_bricks' if cor else wall(yy, y - 2)) if ed else AIR)
        n = 5; yy = y + 5
        for i in range(n):
            t = i / n; q = (r + .9) * (1 - t ** 1.7 * .92); st = max(1, round((hh - 5) / n))
            for k in range(st):
                for x in range(cx - r - 1, cx + r + 2):
                    for z in range(cz - r - 1, cz + r + 2):
                        a, b = abs(x - cx), abs(z - cz); lim = q - k * .32
                        if a <= lim and b <= lim and a + b <= lim * 1.62 + .3:
                            edge = a > lim - 1 or b > lim - 1 or a + b > lim * 1.62 - .7
                            inside = not edge and i < 3
                            g.set(x, yy, z, AIR if inside else wall(9) if k else 'stone_bricks')
                            if k == 0 and edge and (a == 0 or b == 0):
                                g.set(x, yy, z, 'chiseled_stone_bricks')
                yy += 1
            for x in range(cx - r - 1, cx + r + 2):                    # its points
                for z in range(cz - r - 1, cz + r + 2):
                    a, b = abs(x - cx), abs(z - cz)
                    if g.empty(x, yy, z) and not g.empty(x, yy - 1, z) and i < n - 1 and (a + b) % 2 == 0 and (a > q - 1.4 or b > q - 1.4 or a + b > q * 1.62 - 1):
                        g.set(x, yy - 0, z, 'stone_brick_wall') if False else None
        for k in range(3):
            g.set(cx, yy + k, cz, ('stone_bricks', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]')[k])
        for f in door:
            dx, dz = DIRS[f]
            for q in (-1, 0, 1):
                for v in range(4):
                    x, z = cx + dx * r + (dz and q), cz + dz * r + (dx and q)
                    g.set(x, y + v, z, AIR if q == 0 and v < 3 else 'stone_bricks')
            g.set(cx + dx * (r + 1), y + 3, cz + dz * (r + 1), stair('stone_brick_stairs', OPP[f], 'top')) if g.empty(cx + dx * (r + 1), y + 3, cz + dz * (r + 1)) else None
        for f in DIRS:                                                 # a false gable over each side
            dx, dz = DIRS[f]
            for q in (-1, 0, 1):
                x, z = cx + dx * (r + 1) + (dz and q), cz + dz * (r + 1) + (dx and q)
                g.set(x, y + 5, z, 'stone_bricks' if q == 0 else stair('stone_brick_stairs', {(1, 1): 'west', (1, -1): 'east', (0, 1): 'north', (0, -1): 'south'}[(1 if dz else 0, q)]))
            g.set(cx + dx * (r + 1), y + 6, cz + dz * (r + 1), stair('stone_brick_stairs', OPP[f]))
        return yy
    # the first terrace, moulded, and its gallery
    A, B, Y1 = 17, 17, 4
    def terrace(a, b, y0, y1):
        for y in range(y0, y1 + 1):
            o = 1 if y in (y0, y1) else 0
            for x in range(C - a - o, C + a + o + 1):
                for z in range(Z - b - o, Z + b + o + 1):
                    ed = x in (C - a - o, C + a + o) or z in (Z - b - o, Z + b + o)
                    deep = min(x - (C - a - o), (C + a + o) - x, z - (Z - b - o), (Z + b + o) - z)
                    if deep < 2 or y == y1:
                        g.set(x, y, z, ('stone_bricks' if o else wall(y, y0)) if ed else wall(9) if y < y1 else g.rng.choice(('stone_bricks', 'mossy_stone_bricks', 'stone_bricks', 'andesite')))
                    else:
                        g.set(x, y, z, AIR)
    terrace(A, B, 1, Y1)
    def gallery(a, b, y, gaps):
        """A gallery along the edge: a blind wall without, pillars within, a vault of stone on it."""
        for x in range(C - a, C + a + 1):
            for z in range(Z - b, Z + b + 1):
                m = max(abs(x - C) - a, abs(z - Z) - b); ex, ez = abs(x - C) == a, abs(z - Z) == b
                k = (x - C) if not ex or (ex and ez) else (z - Z); ring = min(a - abs(x - C), b - abs(z - Z))
                gate = any((abs(x - C) <= 1 and (z - Z) * s > 0 and s) for s in ((1, -1) if 'z' in gaps else (1,))) or 'x' in gaps and abs(z - Z) <= 1
                if ring == 0:
                    for v in range(4):
                        g.set(x, y + v, z, AIR if gate and v < 3 else 'iron_bars' if v in (1, 2) and k % 3 == 0 and not (ex and ez) else wall(y + v, y))
                elif ring == 2:
                    for v in range(3):
                        g.set(x, y + v, z, ('stone_brick_wall' if v else 'stone_bricks') if k % 3 == 0 and not gate or abs(x - C) == a - 2 and abs(z - Z) == b - 2 else AIR)
                    g.set(x, y + 3, z, 'stone_bricks')
                if ring in (0, 1, 2):
                    f = ('east' if x < C else 'west') if (a - abs(x - C)) == ring and (b - abs(z - Z)) != ring else ('south' if z < Z else 'north')
                    g.set(x, y + 4, z, 'tuff_bricks' if ring == 1 else stair('tuff_brick_stairs', f if ring == 0 else OPP[f]))
                    if ring == 1:
                        g.set(x, y + 5, z, SL('tuff_brick_slab')); g.set(x, y + 3, z, AIR) if (abs(x - C) + abs(z - Z)) % 7 else g.set(x, y + 3, z, lantern(hanging=True))
    gallery(A - 0, B - 0, Y1 + 1, 'zx')
    # the second terrace and its towers
    Y2 = 10; a2 = 10
    terrace(a2, a2, Y1 + 1, Y2); gallery(a2, a2, Y2 + 1, 'zx')
    for sx in (-1, 1):
        for sz in (-1, 1):
            bud(C + sx * 9, Z + sz * 9, 3, Y2 + 1, 13, [('west' if sx > 0 else 'east'), ('north' if sz > 0 else 'south')])
    # the middle: a third step, the great tower
    for y in range(Y2 + 1, Y2 + 5):
        o = 1 if y in (Y2 + 1, Y2 + 4) else 0
        for x in range(C - 5 - o, C + 6 + o):
            for z in range(Z - 5 - o, Z + 6 + o):
                g.set(x, y, z, 'stone_bricks' if o else wall(9))
    top = bud(C, Z, 4, Y2 + 5, 22, ('south', 'north', 'east', 'west'))
    # low towers at the corners of the first terrace, half fallen
    for sx, sz, hh in ((-1, 1, 9), (1, 1, 9), (-1, -1, 9), (1, -1, 7)):
        bud(C + sx * (A - 1), Z + sz * (B - 1), 2, Y1 + 1, hh, [('west' if sx > 0 else 'east'), ('north' if sz > 0 else 'south')])
    # the steep stairs, south (and north from the first to the second)
    def flight(z0, y0, y1, wide, sgn=1):
        n = y1 - y0 + 1
        for i in range(n):
            z = z0 - sgn * i
            for x in range(C - wide - 1, C + wide + 2):
                w = abs(x - C)
                for y in range(y0, y0 + i + 1):
                    if g.empty(x, y, z) or y == y0 + i or w == wide + 1:
                        g.set(x, y, z, (stair('stone_brick_stairs', 'north' if sgn > 0 else 'south') if y == y0 + i else 'stone_bricks') if w <= wide else 'stone_bricks')
                for v in range(1, 5):
                    if w <= wide:
                        g.set(x, y0 + i + v, z, AIR)
                if w == wide + 1:
                    g.set(x, y0 + i + 1, z, stair('stone_brick_stairs', 'north' if sgn > 0 else 'south'))
    flight(Z + B + 4, 1, Y1, 2); flight(Z + a2 + 6, Y1 + 1, Y2, 1); flight(Z + 9, Y2 + 1, Y2 + 4, 1); flight(Z - 9, Y2 + 1, Y2 + 4, 1, -1)
    # the causeway with its serpents
    for z in range(42, 46):
        for x in range(C - 4, C + 5):
            g.set(x, 0, z, 'stone_bricks' if abs(x - C) < 4 else 'mossy_stone_bricks')
    for s in (-1, 1):
        x = C + s * 4
        for z in range(41, 46):
            g.set(x, 1, z, 'mossy_stone_brick_wall' if z % 2 else 'stone_bricks'); g.set(x, 2, z, 'mossy_stone_brick_slab[type=bottom,waterlogged=false]')
        for q in (-1, 0, 1):                                           # its hood
            for y in (2, 3, 4):
                g.set(x + q, y, 45, 'chiseled_stone_bricks' if q == 0 and y == 3 else 'mossy_stone_bricks') if abs(q) + max(0, y - 3) < 2 or y == 2 and q == 0 else None
    for s in (-1, 1):
        h.gunstand(C + s * 8, 43, 1, 3)
    # what the wood has done with it
    for x, z, n in ((11, 40, 5), (43, 12, 7), (12, 7, 6)):
        pass
    vine = 'vine[east=%s,north=%s,south=%s,up=false,west=%s]'
    for (x, y, z), s in list(g.c.items()):
        if y > 2 and 'brick' in s and 'stair' not in s and 'slab' not in s and 'wall' not in s:
            for f, (dx, dz) in DIRS.items():
                if g.rng.random() < .028 and g.get(x + dx, y, z + dz) is None:
                    b = OPP[f]
                    for k in range(g.rng.randint(1, 4)):
                        if g.get(x + dx, y - k, z + dz) is None and not g.empty(x, y - k, z) and 'brick' in g.get(x, y - k, z):
                            g.set(x + dx, y - k, z + dz, vine % (str(b == 'east').lower(), str(b == 'north').lower(), str(b == 'south').lower(), str(b == 'west').lower()))
                        else:
                            break
    # a tree that has sat down on the gallery
    tx, tz = C + 13, Z + 6
    for y in range(Y1 + 1, 17):
        for dx in (0, 1):
            for dz in (0, 1):
                g.set(tx + dx, y, tz + dz, 'jungle_log[axis=y]')
    for a, b, n in ((-1, 0, 5), (2, 1, 6), (0, -1, 4), (1, 2, 6), (3, 0, 5)):
        for y in range(Y1 + 1 - (1 if a > 2 else 0), Y1 + n):
            g.set(tx + a, y, tz + b, 'jungle_wood[axis=y]') if g.empty(tx + a, y, tz + b) else None
    for ox, oy, oz, r in ((0, 17, 0, 4.2), (-3, 16, 2, 2.6), (3, 15, -2, 2.8), (1, 19, 1, 2.6)):
        for x, z, d, a in cells(r, tx + ox, tz + oz):
            for v in range(-1, 2):
                if d + abs(v) * 1.2 <= r and g.empty(x, oy + v, z) and g.rng.random() < .9:
                    g.set(x, oy + v, z, 'jungle_leaves[distance=1,persistent=true,waterlogged=false]')
    # within the great tower: the seat; below in the terraces: the stores, beds, a hidden room
    for x in range(C - 3, C + 4):
        for z in range(Z - 3, Z + 4):
            g.set(x, Y2 + 4, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
    T = Y2 + 5
    for q in (-1, 0, 1):
        g.set(C + q, T, Z - 2, 'chiseled_stone_bricks' if q else 'stone_bricks')
    g.set(C, T + 1, Z - 2, stair('jungle_stairs', 'north')); g.set(C - 1, T + 1, Z - 2, 'gold_block'); g.set(C + 1, T + 1, Z - 2, 'gold_block'); g.set(C - 1, T + 2, Z - 2, lantern()); g.set(C + 1, T + 2, Z - 2, lantern())
    g.set(C, T, Z - 1, stair('stone_brick_stairs', 'north')); h.carpet(C, Z, C, Z + 4, T, 'green'); p.chest(C - 3, T, Z - 3, 'south') if g.empty(C - 3, T, Z - 3) else None
    for y in (T, T + 1):
        g.set(C, y, Z - 4, g.get(C, y, Z - 4))
    # the room under the second terrace: a door behind the stair, on the north
    for x in range(C - 8, C + 9):
        for z in range(Z - 8, Z + 9):
            g.set(x, Y1, z, 'jungle_planks' if (x + z) % 5 else 'stripped_jungle_log[axis=x]')
            for y in range(Y1 + 1, Y2):
                if abs(x - C) in (4,) and (z - Z) % 4 == 0:
                    g.set(x, y, z, 'stone_bricks' if y not in (Y1 + 3,) else 'chiseled_stone_bricks')
                else:
                    g.set(x, y, z, AIR)
    for s in (-1, 1):
        for y in (Y1 + 1, Y1 + 2):
            for k in (8, 9, 10, 11):
                g.set(C + s * k, y, Z, AIR)
    for i in range(4):
        p.bed(C - 7 + i * 2, Y1 + 1, Z - 6, 'north')
    p.chest(C + 2, Y1 + 1, Z - 8, 'south'); p.chest(C + 3, Y1 + 1, Z - 8, 'south'); h.armoury(C + 7, Y1 + 1, Z + 3, 'west'); h.table(C - 2, Z + 3, C + 2, Z + 3, Y1 + 1); g.set(C - 7, Y1 + 1, Z + 6, *BARREL); g.set(C - 6, Y1 + 1, Z + 6, 'melon'); g.set(C - 7, Y1 + 1, Z + 7, 'hay_block[axis=y]')
    for x in (C - 6, C, C + 6):
        for z in (Z - 3, Z + 5):
            g.set(x, Y2 - 1, z, lantern(hanging=True))
    # a trap for the greedy: a chest under the first terrace, its way in behind the vines on the north
    for y in (1, 2):
        g.set(C, y, Z - B, AIR); g.set(C, y, Z - B - 1, AIR); g.set(C, y, Z - B + 1, AIR)
    for x in range(C - 3, C + 4):
        for z in range(Z - B + 2, Z - B + 7):
            for y in (1, 2, 3):
                g.set(x, y, z, wall(1) if abs(x - C) == 3 or z == Z - B + 6 or z == Z - B + 2 and x != C else AIR)
    p.chest(C - 2, 1, Z - B + 5, 'north'); p.chest(C + 2, 1, Z - B + 5, 'north'); g.set(C, 3, Z - B + 4, lantern(hanging=True))
    return p


# =========================================================================================== the dark
def dark(P):
    """The black minster (gothic): two sharp west towers, a rose of violet glass over a deep door, buttresses that fly, a nave, a crossing tower with a lantern of violet light, crypts."""
    p = Plan('keep', P); g = p.g; C = 27
    wall = Stone(g, ('cobbled_deepslate', 'deepslate_bricks'), ('deepslate_bricks', 'deepslate_bricks', 'deepslate_tiles', 'polished_deepslate', 'deepslate_bricks'), ('cracked_deepslate_bricks',), 3, .08)
    h = Hand(p, wall, 'polished_blackstone_bricks', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab', 'deepslate_tiles', 'deepslate_tile_stairs', 'deepslate_tile_slab', 'purple_stained_glass_pane', WOOD['dark_oak'], None, 'polished_blackstone_brick_wall')
    T = 'polished_blackstone_bricks'; V = 'purple_stained_glass_pane'; W2 = 'magenta_stained_glass_pane'
    for x in range(11, 44):
        for z in range(5, 46):
            if z > 8 or abs(x - C) < 10:
                g.set(x, 0, z, g.rng.choice(('cobbled_deepslate', 'cobbled_deepslate', 'tuff', 'deepslate_tiles')) if abs(x - C) > 9 else 'deepslate_tiles')
    X0, X1, Z0, Z1 = C - 5, C + 5, 10, 38                              # the nave
    H1, H2 = 9, 18                                                     # the aisle's eaves, the nave's
    def spire(cx, cz, r, y, hh):
        for i in range(hh + 1):
            q = r * (1 - i / hh)
            for x in range(cx - r, cx + r + 1):
                for z in range(cz - r, cz + r + 1):
                    a, b = abs(x - cx), abs(z - cz)
                    if a <= q + .3 and b <= q + .3 and a + b <= q * 1.7 + .4:
                        g.set(x, y + i, z, 'deepslate_tiles' if (i + a * 0) % 5 else T)
                        if i % 4 == 2 and (a == 0 or b == 0) and a + b > q - .8 and q > 1:   # crockets
                            f = K.outward(x - cx, z - cz); g.set(x + DIRS[f][0], y + i, z + DIRS[f][1], 'polished_blackstone_brick_wall')
        g.set(cx, y + hh + 1, cz, 'polished_blackstone_brick_wall'); g.set(cx, y + hh + 2, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    def pinnacle(x, z, y, n=3):
        for k in range(n):
            g.set(x, y + k, z, T if k == 0 else 'polished_blackstone_brick_wall')
        g.set(x, y + n, z, 'soul_lantern[hanging=false,waterlogged=false]' if (x + z) % 4 == 0 else 'polished_blackstone_brick_wall')
    # aisles
    for s in (-1, 1):
        a, b = sorted((C + s * 5, C + s * 9))
        for x in range(a, b + 1):
            for z in range(Z0 + 2, Z1 - 3):
                out = x == C + s * 9; end = z in (Z0 + 2, Z1 - 4); k = (z - Z0) % 5
                for y in range(1, H1 + 1):
                    if out or end:
                        g.set(x, y, z, T if y in (1, H1) else (V if y < 7 else W2) if out and k in (4, 0) and 3 <= y <= (7 if True else 6) and not end else wall(y))
                    else:
                        g.set(x, y, z, 'polished_deepslate' if y == 1 and False else AIR)
                g.set(x, 0, z, 'polished_blackstone' if (x + z) % 2 else 'deepslate_tiles')
                w = abs(x - C) - 5                                     # its lean roof
                g.set(x, H1 + 1 + (4 - w) // 1 - 0, z, stair('deepslate_tile_stairs', 'west' if s > 0 else 'east')) if w > 0 else None
                for y in range(H1 + 1, H1 + 1 + 4 - w):
                    if w > 0:
                        g.set(x, y, z, 'deepslate_tiles' if (out or end or y == H1 + 4 - w) else AIR)
        for z in range(Z0 + 4, Z1 - 5, 5):                             # buttresses, and what flies from them
            z += 0; x = C + s * 11
            for y in range(1, 16):
                g.set(C + s * 10, y, z, wall(y) if y < 9 or y > 14 and False else g.get(C + s * 10, y, z) or AIR) if y < 9 else None
                g.set(x, y, z, T if y in (1, 6, 12) else wall(y)) if y < 14 else None
            g.set(C + s * 12, 1, z, T); g.set(C + s * 12, 2, z, T); g.set(C + s * 12, 3, z, stair('polished_blackstone_brick_stairs', 'west' if s > 0 else 'east')); g.set(x, 0, z, 'deepslate_tiles'); g.set(C + s * 12, 0, z, 'deepslate_tiles'); g.set(C + s * 10, 0, z, 'deepslate_tiles')
            pinnacle(x, z, 14, 3)
            for k in range(5):                                         # the flying arch
                xx = C + s * (10 - k); yy = 12 + k * 1 - (0 if k else 0)
                g.set(xx, yy, z, stair('polished_blackstone_brick_stairs', 'west' if s > 0 else 'east')); g.set(xx, yy - 1, z, T)
                if k < 4:
                    g.set(xx, yy - 2, z, stair('polished_blackstone_brick_stairs', 'west' if s > 0 else 'east', 'top')) if g.empty(xx, yy - 2, z) else None
    # nave walls
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            ex, ez = x in (X0, X1), z in (Z0, Z1); k = (z - Z0) % 5
            g.set(x, 0, z, 'polished_blackstone' if (x + z) % 2 else 'deepslate_tiles')
            for y in range(1, H2 + 1):
                if ex and not ez:
                    pier_ = k == 4 or k == 0 and False
                    s = wall(9)
                    if y < 7:
                        s = T if k == 4 else AIR if y < 6 or k in (1, 2) else stair('polished_blackstone_brick_stairs', 'south' if k == 3 else 'north', 'top')
                        if Z1 - 4 <= z:
                            s = wall(y)
                    elif H1 + 5 <= y <= H2 - 2 and k in (1, 2):
                        s = V if y < H2 - 2 else W2
                    elif y == H2:
                        s = T
                    g.set(x, y, z, s)
                elif ez:
                    g.set(x, y, z, T if y in (1, H2) or ex else wall(y))
                else:
                    g.set(x, y, z, AIR)
    # the apse to the north: windows tall and thin
    for x in range(C - 3, C + 4):
        if abs(x - C) in (0, 2):
            for y in range(4, 14):
                g.set(x, y, Z0, V if y < 12 else W2)
    top = h.gable(X0, Z0, X1, Z1, H2 + 1, 'z', lambda y: wall(9), 2, 1, False)
    for z in range(Z0 + 1, Z1, 3):
        g.set(C, top, z, T); g.set(C, top + 1, z, 'polished_blackstone_brick_wall')
    # the two west towers (to the south: the door)
    for s in (-1, 1):
        cx = C + s * 8; cz = 38
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                a, b = abs(x - cx), abs(z - cz); ed = max(a, b) == 3; cor = a == 3 and b == 3
                g.set(x, 0, z, 'deepslate_tiles')
                for y in range(1, 27):
                    if not ed:
                        g.set(x, y, z, 'dark_oak_planks' if y in (9, 18, 26) else AIR); continue
                    m = (x - cx) if b == 3 else (z - cz)
                    st = T if cor or y in (1, 9, 18, 26) else V if abs(m) == 1 and (4 <= y <= 7 or 12 <= y <= 16) else AIR if abs(m) <= 1 and 20 <= y <= 22 else 'iron_bars' if abs(m) <= 1 and y == 23 else wall(y)
                    g.set(x, y, z, st)
        for a in (-1, 1):                                              # set-off buttresses at its corners
            for b in (-1, 1):
                for ox, oz in ((1, 0), (0, 1)):
                    x, z = cx + a * (3 + ox), cz + b * (3 + oz)
                    if not (11 <= x <= 43) or abs(x - C) < 5:
                        continue
                    for y in range(0, 20):
                        g.set(x, y, z, wall(y) if y < 18 else 'polished_blackstone_brick_wall') if g.empty(x, y, z) or y < 2 else None
                pinnacle(cx + a * 3, cz + b * 3, 27, 3)
        spire(cx, cz, 3, 27, 15 if s < 0 else 15)
        lx = cx - s * 0
        for y in range(1, 27):
            g.set(cx + s * 2, y, cz - 2, S('ladder', facing='south', waterlogged='false'))
        for y in (1, 2, 3):                                            # from the nave's end into the tower
            g.set(cx - s * 3, y, cz - 1, AIR); g.set(X1 if s > 0 else X0, y, cz - 1, AIR)
        for y in (10, 11):
            g.set(cx - s * 3, y, cz - 1, AIR) if False else None
    # the front between them: the deep door, the rose, a gallery of arches
    for z in range(Z1 - 1, Z1 + 4):
        for x in range(C - 4, C + 5):
            w = abs(x - C); d = z - Z1
            for y in range(1, 9):
                arch = w <= 1 + max(0, d - 0) * .9 and y <= 5 + max(0, d) * .6 - max(0, w - 1) * 1.0
                if d >= 0:
                    g.set(x, y, z, AIR if arch else T if (w + d) % 2 else 'polished_deepslate')
            g.set(x, 0, z, 'polished_blackstone')
        if z > Z1:
            for x in range(C - 4, C + 5):                              # a sharp gable over the door
                w = abs(x - C)
                for y in range(9, 14 - w):
                    g.set(x, y, z, wall(9)) if z < Z1 + 4 else None
                g.set(x, max(9, 14 - w), z, stair('deepslate_tile_stairs', 'east' if x < C else 'west') if w else 'deepslate_tiles')
    for x in range(C - 4, C + 5):
        for y in range(9, 20):
            d = math.hypot(x - C, y - 14.5)
            if d < 3.9 and y > 9:
                a = math.degrees(math.atan2(y - 14.5, x - C)) % 360
                g.set(x, y, Z1, T if d > 3.1 and False else V if int(a / 30) % 2 == 0 or d < 1 else W2)
    for x in range(C - 4, C + 5):
        for y in range(9, 14):
            if y >= 14 - abs(x - C) + 0 and g.get(x, y, Z1 + 1) and abs(x - C) and False:
                pass
    # the crossing tower
    cz = 20
    for x in range(C - 5, C + 6):
        for z in range(cz - 5, cz + 6):
            a, b = abs(x - C), abs(z - cz); m = max(a, b)
            for y in range(H2 + 1, 33):
                if m == 4:
                    k = (x - C) if b == 4 else (z - cz); g.set(x, y, z, T if a == 4 and b == 4 or y in (H2 + 1, 27, 32) else V if abs(k) in (1,) and 28 <= y <= 31 or abs(k) == 2 and 28 <= y <= 30 else wall(9))
                elif m < 4:
                    g.set(x, y, z, 'dark_oak_planks' if y == 26 else AIR if y > 26 or y < 26 else AIR)
    for a in (-4, 4):
        for b in (-4, 4):
            pinnacle(C + a, cz + b, 33, 4)
    spire(C, cz, 4, 33, 17)
    for x, z in ((C - 1, cz), (C + 1, cz)):
        g.set(x, 31, z, 'soul_lantern[hanging=true,waterlogged=false]'); g.set(x, 32, z, 'dark_oak_planks')
    for s in (-1, 1):
        h.gunstand(C + s * 9, 44, 1, 2)
    # inside: a throne in the choir, pews, candles, a crypt
    for z in range(Z0 + 1, Z0 + 6):
        for x in range(X0 + 1, X1):
            g.set(x, 1, z, 'polished_blackstone_bricks')
    for x in range(C - 2, C + 3):
        g.set(x, 1, Z0 + 6, stair('polished_blackstone_brick_stairs', 'north'))
    h.throne(C, 2, Z0 + 1, 'south', 'dark_oak_stairs', 'gilded_blackstone', 'purple_wool', 'polished_blackstone_brick_stairs')
    h.carpet(C - 1, Z0 + 7, C + 1, Z1 - 1, 1, 'purple', 'black'); h.carpet(C - 1, Z0 + 4, C + 1, Z0 + 5, 2, 'purple', 'black')
    for z in range(23, 35, 3):
        for x in (C - 4, C - 3, C + 3, C + 4):
            g.set(x, 1, z, stair('dark_oak_stairs', 'south'))
    for z in (15, 20, 26, 32):
        for y in range(H2 - 6, H2 + 1):
            pass
        h.chandelier(C, H2 + 1, z, 6, 1)
    for z in range(Z0 + 1, Z1, 5):                                     # ribs under the roof
        for x in range(X0 + 1, X1):
            w = abs(x - C)
            if w > 1:
                g.set(x, H2 - (0 if w < 4 else 1), z, stair('polished_blackstone_brick_stairs', 'east' if x > C else 'west', 'top')) if g.empty(x, H2 - (0 if w < 4 else 1), z) else None
    for s in (-1, 1):
        x = C + s * 7
        for i, z in enumerate((14, 17, 20)):
            p.bed(x, 1, z, 'north') if s < 0 else None
        p.chest(C + s * 8, 1, 13, 'south')
    h.armoury(C + 8, 1, 16, 'west'); g.set(C + 8, 1, 21, 'blast_furnace[facing=west,lit=true]'); g.set(C + 8, 1, 23, *BARREL); h.shelves(C + 6, 26, C + 6, 30, 1, 2) if False else h.shelves(C - 8, 24, C - 8, 30, 1, 3)
    for x in (C - 7, C + 7):
        for z in (16, 24, 31):
            g.set(x, H1, z, lantern(h.lamp, True)) if g.empty(x, H1, z) else None
    p.chest(C - 8, 10, 37, 'south'); p.chest(C + 8, 19, 37, 'south')
    for s in (-1, 1):                                                  # the dead outside, bare trees of iron
        for z in (12, 18, 24):
            x = C + s * 14
            g.set(x, 0, z, 'coarse_dirt'); g.set(x, 1, z, 'cobbled_deepslate_wall') ; g.set(x, 1, z + 1, 'wither_rose') if False else None
        g.set(C + s * 5, 1, 44, 'polished_blackstone_brick_wall'); g.set(C + s * 5, 2, 44, 'soul_lantern[hanging=false,waterlogged=false]')
    return p


# =========================================================================================== the ash
def ash(P):
    """The forge that is a fortress: a stepped mountain of basalt with fire in its seams, a hammer-hall in it, four fat furnaces with smoke, a bridge over a moat of lava, horns of black stone round the crown."""
    p = Plan('keep', P); g = p.g; C = 27; Z = 23
    wall = Stone(g, ('blackstone', 'basalt[axis=y]'), ('polished_blackstone_bricks', 'polished_blackstone_bricks', 'blackstone', 'polished_blackstone_bricks'), ('cracked_polished_blackstone_bricks', 'polished_basalt[axis=y]'), 4, .14)
    T = 'polished_blackstone'; R = 'red_nether_bricks'
    h = Hand(p, wall, T, 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab', R, 'red_nether_brick_stairs', 'red_nether_brick_slab', 'orange_stained_glass', WOOD['mangrove'], None, 'polished_blackstone_brick_wall')
    # the ground: a moat of fire, held in stone
    for x in range(8, 47):
        for z in range(4, 45):
            d = max(abs(x - C) + max(0, abs(z - Z) - 13) * .8, abs(z - Z) + max(0, abs(x - C) - 13) * .8)
            if d <= 19.4:
                ring = 16.2 < d <= 18.4 and not (abs(x - C) <= 2 and z > Z)
                g.set(x, 0, z, ('shroomlight' if (x * 5 + z * 3) % 7 == 0 else 'magma_block') if ring else 'blackstone' if d > 15 else 'polished_blackstone_bricks')   # (embers, not lava: lava sets trees and grass alight round it)
                if 18.4 < d:
                    g.set(x, 1, z, 'polished_blackstone_brick_wall' if (x + z) % 4 else 'polished_blackstone_bricks') if not (abs(x - C) <= 2 and z > Z) else None
    # the mountain in four steps, each battered, fire in its seams
    steps_ = ((15, 1, 8), (12, 9, 16), (8, 17, 24), (5, 25, 30))
    for i, (r, y0, y1) in enumerate(steps_):
        for y in range(y0, y1 + 1):
            q = r - round((y - y0) / (y1 - y0) * 2)
            for x in range(C - q, C + q + 1):
                for z in range(Z - q, Z + q + 1):
                    a, b = abs(x - C), abs(z - Z)
                    if a + b > q * 1.62 + 1:
                        continue
                    edge = a == q or b == q or a + b > q * 1.62
                    k = (x - C) if b >= a else (z - Z)
                    if edge or a + b > q * 1.62 - 1 or a == q - 1 or b == q - 1:
                        seam = k % 6 == 3 and y0 + 1 < y < y1 - 1 and edge
                        g.set(x, y, z, T if y in (y0, y1) or k % 6 in (2, 4) and edge and False else ('magma_block' if (y + k) % 3 else 'shroomlight') if seam else 'basalt[axis=y]' if edge and k % 6 in (2, 4) else wall(y, 1))
                    else:
                        g.set(x, y, z, 'polished_blackstone_bricks' if y == y1 or y == y0 and y0 > 1 and False else AIR)
        q = r - 2                                                      # a lip with teeth
        for x in range(C - q - 1, C + q + 2):
            for z in range(Z - q - 1, Z + q + 2):
                a, b = abs(x - C), abs(z - Z)
                if a + b <= (q + 1) * 1.62 + 1 and (a == q + 1 or b == q + 1 or a + b > (q + 1) * 1.62):
                    g.set(x, y1, z, stair('polished_blackstone_brick_stairs', OPP[K.outward(x - C, z - Z)], 'top')) if g.empty(x, y1, z) else None
                    if i < 3:
                        g.set(x, y1 + 1, z, 'polished_blackstone_bricks' if (x + z) % 3 else SL('polished_blackstone_brick_slab'))
    # the crown: horns, and the fire within
    for a in range(0, 360, 45):                                        # horns: out, up and in again, each block on the last
        r = 4.2; y = 30; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); last = None
        for k in range(24):
            t = k / 23; rr = 4.0 + math.sin(t * 2.7) * 2.0; yy = 30 + t * 8.5; pt = (round(C + c * rr), round(yy), round(Z + q * rr))
            if pt != last:
                g.set(*pt, 'basalt[axis=y]' if t < .72 else 'polished_blackstone_brick_wall'); last = pt
    for x, z, d, a in cells(2.6, C, Z):
        g.set(x, 30, z, 'magma_block' if d > 1.8 else 'lava[level=0]'); g.set(x, 29, z, 'polished_blackstone_bricks'); g.set(x, 31, z, AIR)
        if 1.8 < d:
            g.set(x, 31, z, 'polished_blackstone_brick_slab[type=bottom,waterlogged=false]')
    # the four furnaces: fat chimneys at the corners, bound in iron, smoking
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = C + sx * 12, Z + sz * 12; top = 21 if sz < 0 else 17
            for y in range(1, top + 1):
                r = 3.4 - y / top * 1.1 + (.7 if y > top - 2 else 0) + (.7 if y < 3 else 0)
                for x, z, d, a in cells(r, cx, cz):
                    if d < r - 1.4 and y > 1:
                        g.set(x, y, z, 'magma_block' if y == top - 1 else AIR); continue
                    s = 'nether_bricks' if y % 5 else 'red_nether_bricks'
                    if y > 2 and y % 5 in (2, 3) and int(a / 45 + .5) * 45 % 90 == 0 and abs((a + 22.5) % 45 - 22.5) < 9:
                        s = 'orange_stained_glass' if y < 12 else s
                    g.set(x, y, z, s if g.rng.random() > .14 else 'cracked_nether_bricks')
            for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                g.set(cx + dx, top, cz + dz, FIRE.replace('signal_fire=false', 'signal_fire=true'))
    # pipes from furnace to mountain
    for sx in (-1, 1):
        for k in range(4):
            g.set(C + sx * (11 - k), 12, Z - 10 + 0, 'cut_copper') if False else None
    # the way in: a bridge, a mouth with teeth
    for z in range(Z + 13, 46):
        for x in range(C - 3, C + 4):
            w = abs(x - C)
            g.set(x, 0, z, 'polished_blackstone_bricks')
            if w == 3 and z > Z + 15:
                g.set(x, 1, z, 'polished_blackstone_brick_wall' if z % 3 else T); g.set(x, 2, z, lantern()) if z % 3 == 0 else None
    for d in range(-1, 5):
        z = Z + 13 + d - 0
        for x in range(C - 5, C + 6):
            w = abs(x - C)
            for y in range(1, 13):
                arch = w <= 2 and y < 7 - (w == 2) or w == 3 and y < 5 and d > 2
                if arch:
                    g.set(x, y, z, AIR)
                elif d >= 0 and y < 11 - max(0, w - 2) * 2 + (1 if w == 0 else 0):
                    g.set(x, y, z, T if d == 4 and (w == 3 or y > 8) else wall(y, 1))
        for q in (-2, -1, 0, 1, 2):
            if d == 4:
                g.set(C + q, 7, z, 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]') if q % 2 == 0 and False else None
    for q in (-1, 0, 1):
        g.set(C + q, 6, Z + 17, 'iron_bars')
    for s in (-1, 1):                                                  # eyes over the mouth
        g.set(C + s * 2, 8, Z + 17, 'shroomlight'); g.set(C + s * 1, 9, Z + 17, 'magma_block')
        g.set(C + s * 4, 5, Z + 18, 'red_concrete'); g.set(C + s * 4, 4, Z + 18, 'red_concrete'); g.set(C + s * 4, 3, Z + 18, 'black_concrete')
        for k in range(5):                                             # tusks
            g.set(C + s * (5 + (k > 1)), 1 + k, Z + 18 + (k > 2), 'basalt[axis=y]')
    for s in (-1, 1):
        h.gunstand(C + s * 7, 44, 1, 2)
    # the hammer-hall within
    F = 0
    for x in range(C - 11, C + 12):
        for z in range(Z - 11, Z + 12):
            a, b = abs(x - C), abs(z - Z)
            if a + b <= 13 * 1.62 - 3:
                g.set(x, 0, z, 'polished_blackstone' if (x + z) % 2 else 'polished_blackstone_bricks')
    for sx in (-1, 1):                                                 # canals of fire along the way, columns between
        for z in range(Z - 5, Z + 9):
            g.set(C + sx * 5, 0, z, 'lava[level=0]'); g.set(C + sx * 4, 1, z, SL('polished_blackstone_brick_slab')); g.set(C + sx * 6, 1, z, SL('polished_blackstone_brick_slab'))
            g.set(C + sx * 5, 1, z, 'iron_bars') if False else None
        for z in (Z - 6, Z - 1, Z + 4, Z + 9):
            for y in range(1, 16):
                for dx, dz in ((0, 0),):
                    g.set(C + sx * 7, y, z, 'polished_basalt[axis=y]' if y not in (1, 7, 15) else T)
    for y in (8,):                                                     # the first step's roof is open over the middle: one looks up into the fire
        for x in range(C - 7, C + 8):
            for z in range(Z - 7, Z + 8):
                a, b = abs(x - C), abs(z - Z)
                if a + b <= 10:
                    g.set(x, y, z, AIR)
                elif a + b == 11:
                    g.set(x, y + 1, z, 'polished_blackstone_brick_wall')
    for x in range(C - 3, C + 4):
        for z in range(Z - 3, Z + 4):
            if abs(x - C) + abs(z - Z) <= 4:
                g.set(x, 16, z, AIR if abs(x - C) + abs(z - Z) < 4 else g.get(x, 16, z)); g.set(x, 24, z, AIR if abs(x - C) + abs(z - Z) < 4 else g.get(x, 24, z))
    h.throne(C, 1, Z - 10, 'south', 'mangrove_stairs', 'gilded_blackstone', 'red_wool', 'polished_blackstone_brick_stairs')
    h.carpet(C - 1, Z - 6, C + 1, Z + 11, 1, 'red', 'black')
    h.armoury(C + 9, 1, Z - 3, 'west'); g.set(C + 9, 1, Z + 2, 'blast_furnace[facing=west,lit=true]'); g.set(C + 9, 1, Z + 3, 'blast_furnace[facing=west,lit=true]'); g.set(C + 9, 1, Z + 4, *BARREL); g.set(C + 9, 1, Z - 5, 'anvil[facing=north]')
    for y in range(1, 9):
        g.set(C - 10, y, Z + 3, S('ladder', facing='east', waterlogged='false')); g.set(C - 11, y, Z + 3, wall(9))
    g.set(C - 10, 9, Z + 3, AIR)
    for i in range(3):
        p.bed(C - 9 + 0, 9, Z - 4 + i * 3 - 0, 'north')
    p.chest(C - 9, 1, Z - 6, 'south'); p.chest(C - 8, 1, Z - 7, 'south'); p.chest(C + 8, 9, Z - 4, 'south'); p.chest(C + 9, 1, Z - 6, 'south')
    for x in (C - 6, C + 6):
        g.set(x, 7, Z + 0, lantern(hanging=True)); g.set(x, 7, Z + 6, lantern(hanging=True))
    for y in range(9, 17):                                             # up to the second step, where the store of guns lies
        g.set(C - 8, y, Z + 5, S('ladder', facing='east', waterlogged='false')); g.set(C - 9, y, Z + 5, wall(9))
    for x in (C - 8, C - 7, C - 6):
        for y in (17, 18, 19):
            g.set(x, y, Z + 5, AIR)
    p.chest(C + 3, 17, Z - 4, 'south'); p.chest(C - 5, 17, Z + 2, 'east')
    return p


# =========================================================================================== the ice
def ice(P):
    """The palace of ice: one great crystal and a crowd about it, all a little askew, halls within them; a frozen lake before it with a bridge of clear ice, a stair, needles of ice along the wall."""
    p = Plan('keep', P); g = p.g; C = 27; Z = 20
    lo = ('packed_ice', 'packed_ice', 'blue_ice'); mid = ('packed_ice', 'light_blue_stained_glass', 'packed_ice'); hi = ('snow_block', 'packed_ice', 'white_stained_glass')
    M4 = (('blue_ice', 'blue_ice', 'packed_ice'), ('packed_ice', 'blue_ice', 'packed_ice'), ('packed_ice', 'light_blue_stained_glass', 'packed_ice'), ('packed_ice', 'snow_block'), ('snow_block', 'snow_block', 'white_stained_glass'))
    wall = lambda y=9, y0=0: g.rng.choice(('packed_ice', 'packed_ice', 'blue_ice', 'snow_block'))
    h = Hand(p, wall, 'prismarine_bricks', 'prismarine_brick_stairs', 'prismarine_brick_slab', 'dark_prismarine', 'dark_prismarine_stairs', 'dark_prismarine_slab', 'light_blue_stained_glass_pane', WOOD['spruce'], None, 'diorite_wall')
    for x, z, d, a in cells(20, C, 25):
        if z < 45:
            r = 19.2 + math.sin(math.radians(a * 5)) * .8
            if d <= r:
                lake = 32 < z < 42 and abs(x - C) < 13 - max(0, abs(z - 37) - 2) * 1.6
                g.set(x, 0, z, ('blue_ice' if g.rng.random() < .3 else 'packed_ice') if lake else 'snow_block' if g.rng.random() < .8 else 'packed_ice')
    # the wall: needles, of every height, leaning out
    for a in range(-60, 241, 8):
        t = math.radians(a + 0); x, z = C + math.cos(t) * 17.6, 25 - math.sin(t) * 17.6
        if z > 41 and abs(x - C) < 7:
            continue
        n = 6 + int(5 * abs(math.sin(a * 1.7))) + (3 if a % 24 == 0 else 0)
        h.shard(x, 1, z, 1.5 if n < 9 else 2.0, n, (('packed_ice', 'blue_ice'), 'packed_ice', ('snow_block', 'packed_ice')), (math.cos(t) * .12, -math.sin(t) * .12), 5, .4, a)
    # the gate: two shards that lean together
    for s in (-1, 1):
        h.shard(C + s * 5, 1, 42, 2.3, 17, M4, (-s * .20, 0), 5, .45, s)
        h.shard(C + s * 8, 1, 41, 1.8, 10, M4, (s * .1, 0), 5, .45, s)
    for y in range(1, 6):
        for z in range(39, 46):
            for x in range(C - 2, C + 3):
                g.set(x, y, z, AIR)
    # the bridge over the lake
    for z in range(30, 46):
        for x in range(C - 2, C + 3):
            g.set(x, 0, z, 'prismarine_bricks' if abs(x - C) == 2 else 'smooth_quartz' if (x + z) % 2 else 'polished_diorite')
        for s in (-3, 3):
            if z < 40 and z % 3 == 0:
                g.set(C + s, 0, z, 'prismarine_bricks'); g.set(C + s, 1, z, 'diorite_wall'); g.set(C + s, 2, z, 'soul_lantern[hanging=false,waterlogged=false]')
    # the plinth
    for i, r in enumerate((13.5, 12.3, 11.2)):
        for x, z, d, a in cells(r, C, Z):
            g.set(x, 1 + i, z, stair('prismarine_brick_stairs', OPP[K.outward(x - C, z - Z)]) if d > r - .7 else 'prismarine_bricks' if d > r - 2 else 'polished_diorite' if (x + z) % 2 else 'smooth_quartz')
    F = 4
    # the crystals: the great one hollow, a hall; five smaller about it, with rooms
    h.shard(C, F, Z, 8.6, 42, M4, (0, 0), 6, .5, .26, hollow=True)
    ring = ((-9, 4, 4.2, 23, -.10, .02), (9, 3, 4.4, 27, .10, .0), (-7, -7, 4.0, 30, -.07, -.08), (7, -7, 3.6, 20, .10, -.10), (-3, 9, 2.0, 12, -.1, .12), (4, 9, 2.0, 14, .1, .12), (12, -3, 2.2, 13, .2, 0), (-12, -2, 2.2, 15, -.2, 0), (0, -10, 2.6, 17, 0, -.16))
    for dx, dz, r, n, lx, lz in ring:
        h.shard(C + dx, 1, Z + dz, r, n, M4, (lx, lz), 6 if r > 3 else 5, .42, dx * .3 + dz, hollow=r > 3)
    # the hall within the great one: cleared, floors, a way up
    def room(cx, cz, r, y0, y1, mat, seams=True):
        for x, z, d, a in cells(r, cx, cz):
            g.set(x, y0 - 1, z, mat if (x + z) % 2 else 'packed_ice')
            for y in range(y0, y1):
                g.set(x, y, z, AIR)
    room(C, Z, 6.3, F, F + 11, 'smooth_quartz')
    for x, z, d, a in cells(6.0, C, Z):
        g.set(x, F + 11, z, 'prismarine_bricks' if d > 4.8 else 'light_blue_stained_glass' if d > 1 else 'sea_lantern')
    room(C, Z, 5.4, F + 12, F + 19, 'smooth_quartz')
    for x, z, d, a in cells(5.2, C, Z):
        g.set(x, F + 11, z, 'light_blue_stained_glass' if d < 4 and g.rng.random() < .5 else 'prismarine_bricks'); 
        g.set(x, F + 19, z, 'prismarine_bricks' if d > 1.2 else 'sea_lantern')
    g.set(C, F + 11, Z, 'sea_lantern')
    # the door: an arch cut to the south, a stair up the plinth
    for z in range(Z + 4, Z + 13):
        for x in range(C - 3, C + 4):
            w = abs(x - C)
            for y in range(F, F + 8):
                if w <= 1 and y < F + 5 or w == 0 and y < F + 6 or w == 2 and y < F + 3 and False:
                    g.set(x, y, z, AIR)
                elif w == 2 and y < F + 6 and Z + 7 <= z <= Z + 9:
                    g.set(x, y, z, 'prismarine_bricks')
            if w <= 1 and z < Z + 11:
                g.set(x, F - 1, z, 'smooth_quartz' if (x + z) % 2 else 'polished_diorite')
    for i in range(3):
        for x in range(C - 2, C + 3):
            z = Z + 11 + i; g.set(x, 3 - i, z, stair('prismarine_brick_stairs', 'north'))
            for y in range(1, 3 - i):
                g.set(x, y, z, 'prismarine_bricks')
            for y in range(4 - i, 9):
                g.set(x, y, z, AIR)
    h.throne(C, F, Z - 6, 'south', 'spruce_stairs', 'gold_block', 'light_blue_wool', 'prismarine_brick_stairs')
    h.carpet(C - 1, Z - 3, C + 1, Z + 6, F, 'light_blue', 'white')
    for a in range(6):                                                 # columns of clear ice with light in them
        x, z = round(C + math.cos(a * math.pi / 3 + .5) * 5.2), round(Z + math.sin(a * math.pi / 3 + .5) * 5.2)
        if abs(x - C) > 1:
            for y in range(F, F + 11):
                g.set(x, y, z, 'sea_lantern' if y == F + 5 else 'light_blue_stained_glass' if y not in (F, F + 10) else 'prismarine_bricks')
    for y in range(F, F + 13):
        g.set(C + 5, y, Z - 1 if False else Z, S('ladder', facing='west', waterlogged='false')); g.set(C + 6, y, Z, 'packed_ice')
    g.set(C + 5, F + 12, Z, S('ladder', facing='west', waterlogged='false'))
    for a in (90, 40, 140, 200, 340):                                  # windows cut through the ice: men stand at them when it is fought for
        for r in range(9, 24):
            x, z = K.pol(a, r / 2, C, Z)
            for dx, dz in ((0, 0), (1, 0), (0, 1)):
                for y in (F + 13, F + 14):
                    if r / 2 > 4.4 and not g.empty(round(x) + dx, y, round(z) + dz) and 'ladder' not in g.get(round(x) + dx, y, round(z) + dz):
                        g.set(round(x) + dx, y, round(z) + dz, AIR)
    for i in range(3):
        p.bed(C - 3 + i * 2, F + 12, Z - 2, 'north')
    p.chest(C - 4, F + 12, Z + 1, 'east'); h.shelves(C - 1, Z + 4, C + 1, Z + 4, F + 12, 2); p.chest(C + 2, F + 12, Z + 3, 'north')
    # rooms in the smaller ones, doors from the hall
    for dx, dz, r, f in ((-9, 4, 4.2, 'east'), (9, 3, 4.4, 'west')):
        cx, cz = C + dx, Z + dz
        room(cx, cz, 2.9, F, F + 6, 'spruce_planks')
        g.set(cx, F + 5, cz, 'soul_lantern[hanging=true,waterlogged=false]'); g.set(cx, F + 6, cz, 'packed_ice')
        for k in range(0, abs(dx)):
            x = C + (k if dx > 0 else -k)
            if k > 5:
                for y in range(F, F + 3):
                    g.set(x, y, cz, AIR); 
                g.set(x, F - 1, cz, 'smooth_quartz'); g.set(x, F + 3, cz, 'prismarine_bricks') if not g.empty(x, F + 3, cz) else None
    h.armoury(C + 11, F, Z + 1, 'west'); p.chest(C + 9, F, Z + 1, 'south'); g.set(C + 9, F, Z + 5, *BARREL)
    p.chest(C - 9, F, Z + 2, 'south'); p.chest(C - 11, F, Z + 4, 'east'); g.set(C - 9, F, Z + 6, 'blast_furnace[facing=north,lit=true]')
    return p


CASTLES = {'folk_jungle': jungle, 'dark': dark, 'dark_ash': ash, 'dark_ice': ice}
