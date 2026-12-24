"""houses_b.py (r113): the towns of the Sands, of the red earth, of the North and of the deep wood."""
from housekit import *  # noqa: F401,F403
from houses_a import bastion, butts


def beams(b, x0, z0, x1, z1, y, log, step=2):
    g = b.g
    for x in range(x0 + 1, x1, step):
        for z in (z0 - 1, z1 + 1):
            if is_open(g.get(x, y, z)):
                g.set(x, y, z, log + '[axis=z]')
    for z in range(z0 + 1, z1, step):
        for x in (x0 - 1, x1 + 1):
            if is_open(g.get(x, y, z)):
                g.set(x, y, z, log + '[axis=x]')


# =========================================================================================== the Sands
def sand(P):
    out = []; P = dict(P, base=('smooth_sandstone', 'sandstone', 'smooth_sandstone', 'cut_sandstone'), glass='cyan_stained_glass_pane', floor='polished_granite')
    tile = lambda b: b.g.rng.choice(('prismarine_bricks', 'prismarine_bricks', 'dark_prismarine'))
    def cube(b, x0, z0, x1, z1, y, H, win=(), wool=None, top=True, keep=False):
        """A flat-roofed house: smooth walls, a line of cut stone, pointed windows with a head of tiles, a stepped parapet."""
        g = b.g
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if ((f, m) in win or (None, m) in win) and not cor:
                if v in (2, 3):
                    return 'cyan_stained_glass_pane' if v == 3 else 'jungle_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f if False else 'cyan_stained_glass_pane'
                if v == 4 and HH > 4:
                    return tile(b)
            return 'cut_sandstone' if v == HH - 1 and HH > 4 else 'smooth_sandstone' if g.rng.random() < .85 else 'sandstone'
        b.walls(x0, z0, x1, z1, y, y + H, w, foot=None if y == 0 else 0, keep=keep)
        if top:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    ex, ez = x in (x0, x1), z in (z0, z1)
                    g.set(x, y + H, z, 'smooth_sandstone')
                    if ex and ez:
                        g.set(x, y + H + 1, z, 'cut_sandstone'); g.set(x, y + H + 2, z, SL('smooth_sandstone_slab'))
                    elif ex or ez:
                        g.set(x, y + H + 1, z, 'cut_sandstone' if (x + z) % 2 else SL('smooth_sandstone_slab'))
                    else:
                        g.set(x, y + H + 1, z, AIR)
            beams(b, x0, z0, x1, z1, y + H - 1, 'stripped_jungle_log')
    def cloth(b, x0, x1, z0, y, n, a, c):
        """An awning of striped cloth, falling away from the wall."""
        for i in range(n):
            for x in range(x0, x1 + 1):
                b.g.set(x, y - (i + 1) // 2, z0 + i, (a if (x - x0) % 2 else c) + '_wool') if i < 1 else b.g.set(x, y - (i + 1) // 2, z0 + i, (a if (x - x0) % 2 else c) + '_carpet') if False else b.g.set(x, y - i // 2, z0 + i, (a if (x - x0) % 2 else c) + '_wool')
        for x in (x0, x1):
            for y0 in range(1, y - (n - 1) // 2):
                b.g.set(x, y0, z0 + n - 1, 'jungle_fence')
    def windtower(b, x, z, y, n):
        """A tower that catches the wind: slits, a cap."""
        for v in range(n):
            for dx in range(3):
                for dz in range(3):
                    c = dx != 1 and dz != 1; mid = dx == 1 and dz == 1
                    b.g.set(x + dx, y + v, z + dz, AIR if mid and v < n - 1 else 'cut_sandstone' if v in (0, n - 1) else 'smooth_sandstone' if c or v < n - 4 else 'jungle_fence')
        for dx in range(-1, 4):
            for dz in range(-1, 4):
                b.g.set(x + dx, y + n, z + dz, SL('smooth_sandstone_slab'))
    b = Home('home_1', P); cube(b, 10, 10, 16, 15, 0, 4, {('west', 0), ('east', 0), ('south', -2)}); b.door(14, 1, 15); g = b.g
    for i in range(4):                                                 # a stair outside to the roof
        for y in range(1, i + 1):
            g.set(17, y, 15 - i, 'smooth_sandstone')
        g.set(17, i + 1, 15 - i, stair('smooth_sandstone_stairs', 'north')); g.set(17, 0, 15 - i, 'sandstone')
    g.set(17, 4, 11, 'smooth_sandstone'); g.set(16, 5, 11, AIR); g.set(17, 0, 11, 'sandstone'); [g.set(17, y, 11, 'smooth_sandstone') for y in (1, 2, 3)]; g.set(12, 5, 12, 'orange_carpet'); g.set(13, 5, 12, 'red_carpet'); out.append((b, b.fit(SETS['home_1'])))
    b = Home('home_2', P); g = b.g; cube(b, 10, 10, 18, 17, 0, 5, {('west', 0), ('east', 0), ('north', -2), ('north', 2), ('south', 2)}); b.clear(11, 6, 11, 17, 6, 16); cube(b, 10, 10, 15, 14, 5, 4, {('north', 0), ('west', 0), ('south', 1)}); windtower(b, 16, 10, 6, 7); b.door(13, 1, 17); b.up(11, 11, 0, 5, 'south')
    for y in (6, 7):
        g.set(13, y, 14, AIR)
    b.keepoff |= {(13, 6, 13), (13, 6, 15)}; cloth(b, 11, 15, 18, 4, 3, 'orange', 'white'); out.append((b, b.fit(SETS['home_2'])))
    # round a court with a pool, one side an arcade
    b = Home('home_3', P); g = b.g
    for x in range(9, 25):
        for z in range(9, 25):
            g.set(x, 0, z, 'smooth_sandstone' if (x + z) % 2 else 'cut_sandstone')
    cube(b, 9, 9, 24, 14, 0, 5, {('north', -4), ('north', 0), ('north', 4), ('south', -3), ('south', 4)}); cube(b, 9, 14, 13, 24, 0, 4, {('west', 0), ('west', 3)}, keep=False); cube(b, 19, 14, 24, 21, 0, 7, {('east', 0), ('north', 0), ('south', 0)})
    for z in (14,):
        for y in (1, 2, 3):
            g.set(11, y, z, AIR); g.set(21, y, z, AIR)
    for x in range(14, 25):                                            # its wall and gate
        for y in range(1, 5):
            g.set(x, y, 24, 'smooth_sandstone' if y < 4 else 'cut_sandstone')
        g.set(x, 5, 24, SL('smooth_sandstone_slab')) if x % 2 else None
    for z in range(22, 25):
        for y in range(1, 5):
            g.set(24, y, z, 'smooth_sandstone')
    for y in (1, 2, 3):
        g.set(16, y, 24, AIR); 
    g.set(15, 3, 25, tile(b)) if False else None; g.set(16, 4, 24, 'prismarine_bricks')
    for z in range(15, 24):                                            # the arcade before the west wing
        g.set(14, 4, z, SL('smooth_sandstone_slab', 'top')); 
        if z % 3 == 0:
            for y in (1, 2, 3):
                g.set(14, y, z, 'sandstone_wall')
    for x in (16, 17):
        for z in (17, 18, 19, 20):
            g.set(x, 0, z, 'water[level=0]')
    for x, z in ((15, 22), (18, 22)):
        g.set(x, 1, z, 'potted_azalea_bush')
    b.start = (16, 1, 23); b.p.door(16, 1, 14, 'south'); b.p.door(13, 1, 19, 'east'); b.keepoff |= {(16, 1, 13), (12, 1, 19), (11, 1, 13), (21, 1, 13), (11, 1, 15), (21, 1, 15)}; b.h.onion(21, 17, 2.7, 8, 5, 'prismarine_bricks', None, ('gold_block',), .95, 1.05) if False else None
    out.append((b, b.fit([('bed', 'low', 4), ('chest', 'low', 2), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1), ('pot', 'low', 2)])))
    # the store: three vaults side by side
    b = Home('store', P); g = b.g; cube(b, 10, 10, 22, 18, 0, 4, {}, top=False)
    for i in range(3):
        cx = 12 + i * 4
        for z in range(10, 19):
            for q, y in ((-2, 4), (-1, 5), (0, 6), (1, 5), (2, 4)):
                g.set(cx + q, y, z, 'cut_sandstone' if abs(q) == 2 else 'smooth_sandstone'); g.set(cx + q, y + 1, z, SL('smooth_sandstone_slab')) if abs(q) == 1 else None
                for v in range(4, y):
                    g.set(cx + q, v, z, 'smooth_sandstone' if z in (10, 18) else AIR)
        g.set(cx, 5, 18, 'cyan_stained_glass_pane'); g.set(cx, 5, 10, 'cyan_stained_glass_pane')
    b.hole(16, 1, 18, w=2, h=3); cloth(b, 13, 19, 19, 4, 3, 'yellow', 'white'); g.set(11, 1, 20, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); g.set(11, 0, 20, 'sandstone'); out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; cube(b, 10, 10, 21, 17, 0, 5, {('west', 0), ('east', 0), ('north', -3), ('north', 3)}); b.hole(16, 1, 17, w=2, h=3); cloth(b, 11, 20, 18, 4, 4, 'red', 'white')
    for x in range(10, 22):
        for z in range(18, 22):
            g.set(x, 0, z, 'smooth_sandstone' if (x + z) % 3 else 'sandstone')
    for y in range(0, 12):                                             # a kiln of clay beside it
        r = 2.6 if y < 3 else 2.2 if y < 5 else 1.5 if y < 8 else 1.0
        for x, z, d, a in cells(r, 23, 13):
            g.set(x, y, z, 'terracotta' if d > .6 or y < 2 else 'magma_block' if y == 2 else AIR)
    g.set(23, 12, 13, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(23, 1, 15, 'blast_furnace[facing=south,lit=true]'); g.set(13, 1, 20, 'anvil[facing=north]'); g.set(18, 1, 20, 'smithing_table'); out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 16))))
    # the caravanserai: a dome over the hall, rooms above, an awning
    b = Home('tavern', P); g = b.g; cube(b, 9, 10, 25, 20, 0, 5, {(None, -4), (None, 4), (None, 6), (None, -6), ('north', 0)}); cube(b, 9, 10, 15, 20, 5, 5, {('west', 0), ('north', 0), ('south', 0), ('west', 3)}); cube(b, 19, 10, 25, 20, 5, 5, {('east', 0), ('north', 0), ('south', 0), ('east', 3)})
    for x, z, d, a in cells(3.4, 17, 15):
        for y in range(5, 8):
            if 16 <= x <= 18 or d > 2.2:
                g.set(x, y, z, AIR if d < 2.4 else ('prismarine_bricks' if y == 7 else 'smooth_sandstone')) if 16 <= x <= 18 else None
    for x, z, d, a in cells(2.0, 17, 15):
        g.set(x, 5, z, AIR)
    for x in range(16, 19):
        for z in range(11, 20):
            if g.get(x, 5, z) == 'minecraft:air':
                pass
    for x, z, d, a in cells(2.7, 17, 15):
        if d > 1.7:
            for y in (6, 7):
                g.set(x, y, z, 'cut_sandstone' if y == 6 or abs(a % 90) > 20 and abs(a % 90) < 70 else 'cyan_stained_glass_pane') if 15 <= x <= 19 else None
    b.h.onion(17, 15, 2.7, 8, 7, 'prismarine_bricks', None, ('gold_block', 'gold_block'), .95, 1.12); b.door(16, 1, 20, two=True); b.up(10, 11, 0, 5, 'south'); b.up(24, 11, 0, 5, 'south')
    for y in (6, 7):
        g.set(15, y, 18, AIR); g.set(19, y, 18, AIR)
    b.keepoff |= {(14, 6, 18), (20, 6, 18), (11, 6, 11), (23, 6, 11)}; b.tables(((13, 17), (21, 17), (21, 14)), 1); cloth(b, 10, 14, 21, 4, 3, 'cyan', 'white'); cloth(b, 20, 24, 21, 4, 3, 'cyan', 'white'); out.append((b, b.fit(SETS['tavern'])))
    b = Home('barracks', P); g = b.g; cube(b, 10, 10, 28, 17, 0, 5, {(None, q) for q in (-7, -4, 4, 7)}); b.door(19, 1, 17)
    for s in (11, 27):
        for y in range(6, 10):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    g.set(s + dx, y, 11 + dz, 'smooth_sandstone' if y < 9 and not (y == 7 and (dx == 0 or dz == 0)) else 'cut_sandstone' if y == 9 else 'jungle_fence')
        b.h.onion(s, 11, 1.4, 10, 3, 'prismarine_bricks', None, (), 1, 1)
    for x in range(16, 23):
        w = abs(x - 19)
        for y in range(1, 9):
            g.set(x, y, 18, AIR if w < 2 and y < 4 or w == 0 and y == 4 else 'prismarine_bricks' if w == 2 and y < 7 or y == 6 and w < 2 else 'cut_sandstone' if w == 3 or y >= 7 else 'smooth_sandstone')
        g.set(x, 0, 18, 'smooth_sandstone'); g.set(x, 9, 18, 'cut_sandstone' if x % 2 else SL('smooth_sandstone_slab'))
    butts(b, (12, 15, 23, 26), 22); out.append((b, b.fit(SETS['barracks'])))
    # the minaret
    b = Home('tower', P); g = b.g; C = 20
    b.h.round(C, C, 3.2, 0, 7, (), False, 9, 0, None); b.h.round(C, C, 2.5, 7, 16, (), False, 5, 2, None, foot=False, glass='cyan_stained_glass_pane')
    for x, z, d, a in cells(3.9, C, C):
        g.set(x, 16, z, 'smooth_sandstone' if d < 3.0 else stair('smooth_sandstone_stairs', OPP[K.outward(x - C, z - C)], 'top')); 
        g.set(x, 17, z, 'sandstone_wall' if d > 3.0 else AIR); g.set(x, 18, z, AIR); g.set(x, 19, z, AIR)
    for k in range(4):
        dx, dz = ((1, 1), (1, -1), (-1, 1), (-1, -1))[k]
        for y in (17, 18, 19):
            g.set(C + dx * 2, y, C + dz * 2, 'cut_sandstone')
    for x, z, d, a in cells(2.9, C, C):
        g.set(x, 20, z, 'prismarine_bricks' if d > 2 else 'cut_sandstone')
    b.h.onion(C, C, 2.4, 21, 6, 'prismarine_bricks', None, ('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), .95, 1.1)
    for y in (6, 12):
        for x, z, d, a in cells(3.3 if y < 7 else 2.6, C, C):
            if d > (2.2 if y < 7 else 1.5):
                g.set(x, y, z, 'prismarine_bricks')
    b.door(C, 1, C + 3); b.up(C, C - 1, 0, 16, 'south'); 
    for y in range(1, 17):
        g.set(C, y, C - 2, 'smooth_sandstone')
    g.set(C, 19, C, lantern(hanging=True)); out.append((b, b.fit(SETS['tower'], False)))
    # the gate: one great pointed arch in tiles
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 7, C + 8):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, 'smooth_sandstone'); tall = 13 if w < 6 else 9
            for y in range(1, tall):
                arch = w <= 2 and y < 7 + (2 - w)
                fr = z in (18, 22)
                g.set(x, y, z, AIR if arch else ('cut_sandstone' if w == 5 or y in (1, tall - 1) else ('lapis_block' if (w + y) % 4 == 0 and (w - y) % 4 == 0 else 'dark_prismarine' if w == 4 or y == 11 else 'prismarine_bricks')) if w < 6 and fr else 'smooth_sandstone')
            g.set(x, tall, z, ('cut_sandstone' if (x + z) % 2 else SL('smooth_sandstone_slab')) if z in (18, 22) or w == (5 if w < 6 else 7) else AIR)
    for s in (-1, 1):
        b.h.onion(C + s * 7, 20, 1.6, 10, 4, 'prismarine_bricks', None, ('gold_block',), 1, 1.05); g.set(C + s * 7, 9, 20, 'cut_sandstone')
    g.set(C, 8, 20, lantern(hanging=True)); out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'round')))
    return out


# =========================================================================================== the red earth
def terra(P):
    out = []; P = dict(P, base=('terracotta', 'terracotta', 'mud_bricks', 'terracotta'), floor='acacia_planks', glass='orange_stained_glass_pane', trim='cut_red_sandstone', path='packed_mud')
    def mud(b, x0, z0, x1, z1, y, H, win=(), top=True, keep=False, horns=True):
        """Mud: soft corners, small deep windows, beams through the wall, a rounded edge to the roof."""
        g = b.g
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if ((f, m) in win or (None, m) in win) and v == 3 and not cor:
                return 'orange_stained_glass_pane'
            return 'mud_bricks' if v == 1 or g.rng.random() < .05 else 'terracotta'
        b.walls(x0, z0, x1, z1, y, y + H, w, foot='mud_bricks' if y == 0 else 0, keep=keep)
        if top:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    ex, ez = x in (x0, x1), z in (z0, z1); g.set(x, y + H, z, 'terracotta' if ex or ez else 'packed_mud'); g.set(x, y + H + 1, z, ('terracotta' if horns else SL('mud_brick_slab')) if ex and ez else SL('mud_brick_slab') if ex or ez else AIR)
                    if ex and ez and horns:
                        g.set(x, y + H + 2, z, SL('mud_brick_slab'))
            beams(b, x0, z0, x1, z1, y + H - 1, 'stripped_acacia_log', 2)
    def lad(b, x, z, y0, y1, f):
        dx, dz = DIRS[f]
        for y in range(y0, y1 + 1):
            b.g.set(x, y, z, S('ladder', facing=f, waterlogged='false'))
        b.g.set(x - dx, y1 + 1, z - dz, AIR) if False else None
    b = Home('home_1', P); g = b.g; mud(b, 10, 10, 17, 15, 0, 4, {('west', 0), ('east', 0), ('north', 0)}); mud(b, 17, 11, 20, 15, 0, 3, {('east', 0)}, horns=False); b.door(13, 1, 15); b.clear(17, 1, 13, 17, 2, 13)
    g.set(19, 4, 13, 'orange_carpet') if False else None; g.set(9, 0, 13, 'mud_bricks'); g.set(9, 1, 13, 'decorated_pot[cracked=false,facing=west,waterlogged=false]'); out.append((b, b.fit(SETS['home_1'])))
    # three steps of rooms, ladders without
    b = Home('home_2', P); g = b.g; mud(b, 10, 10, 19, 19, 0, 4, {('west', 0), ('east', 0), ('north', 2), ('south', 3)}); mud(b, 10, 10, 19, 15, 4, 4, {('west', 0), ('east', 0), ('south', -2), ('south', 3)}); mud(b, 10, 10, 14, 15, 8, 4, {('west', 0), ('east', 0)}); b.door(13, 1, 19); b.up(18, 11, 0, 4, 'south')
    for y in (5, 6):
        g.set(15, y, 15, AIR)
    lad(b, 17, 16, 5, 9, 'south'); g.set(17, 9, 15, AIR); lad(b, 15, 12, 9, 13, 'east'); g.set(14, 13, 12, AIR); lad(b, 11, 20, 1, 5, 'south'); g.set(11, 5, 19, AIR); g.set(11, 0, 20, 'mud_bricks'); b.up(11, 11, 4, 8, 'south')
    for x, c in ((16, 'orange'), (17, 'red'), (18, 'yellow')):
        g.set(x, 5, 18, c + '_carpet') if is_open(g.get(x, 5, 18)) else None
    b.keepoff |= {(15, 5, 14), (17, 5, 14)}; out.append((b, b.fit(SETS['home_2'])))
    # a family's cluster round a round room
    b = Home('home_3', P); g = b.g
    for x in range(9, 27):
        for z in range(9, 25):
            g.set(x, 0, z, g.rng.choice(('packed_mud', 'packed_mud', 'coarse_dirt', 'mud_bricks')))
    mud(b, 10, 10, 18, 15, 0, 4, {('west', 0), ('north', 2), ('north', -2)}); mud(b, 18, 12, 25, 18, 0, 5, {('east', 0), ('north', 0), ('south', 0)}); mud(b, 10, 15, 14, 21, 0, 3, {('west', 0)}, horns=False)
    for y in (1, 2):
        g.set(12, y, 15, AIR); g.set(18, y, 14, AIR)
    b.door(16, 1, 15); b.keepoff |= {(12, 1, 14), (12, 1, 16), (17, 1, 14), (19, 1, 14)}
    for y in range(0, 4):                                              # the round room, half sunk
        for x, z, d, a in cells(3.3, 20, 22):
            g.set(x, y, z, 'mud_bricks' if y == 0 else 'terracotta' if d > 2.3 else AIR) if y < 3 else g.set(x, y, z, 'packed_mud' if d > 1 else FIRE if d < .5 and False else 'packed_mud')
    for y in (1, 2):
        g.set(17, y, 22, AIR)
    g.set(20, 1, 22, FIRE); g.set(20, 3, 22, AIR); lad(b, 21, 24, 1, 3, 'north') if False else None
    g.set(24, 1, 21, 'cactus[age=0]'); g.set(24, 0, 21, 'sand'); g.set(24, 2, 21, 'cactus[age=0]')
    out.append((b, b.fit([('bed', 'low', 4), ('chest', 'low', 2), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1), ('pot', 'low', 2)], box=(10, 10, 25, 21))))
    # the granaries: beehives of mud on a common floor, a covered place between
    b = Home('store', P); g = b.g; mud(b, 12, 11, 20, 18, 0, 4, {}, horns=False); b.hole(16, 1, 18, w=2, h=3)
    for cx, cz, r, hh in ((9, 14, 2.6, 8), (23, 14, 2.6, 8), (12, 8, 2.3, 7), (20, 8, 2.3, 7)):
        for y in range(0, hh):
            rr = r * (1 - (max(0, y - 2) / (hh - 1.5)) ** 2) ** .5 if y > 2 else r
            for x, z, d, a in cells(rr, cx, cz):
                g.set(x, y, z, 'mud_bricks' if y == 0 or y == 3 and d > rr - 1 else 'terracotta')
        g.set(cx, hh, cz, 'acacia_fence')
        for q in (-1, 1):
            g.set(cx + q * round(r), 3, cz, 'stripped_acacia_log[axis=x]')
    out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; mud(b, 10, 10, 21, 16, 0, 5, {('west', 0), ('east', 0), ('north', 3), ('north', -3)}); b.hole(16, 1, 16, w=2, h=3)
    for x in range(10, 22):                                            # a roof of poles before it
        for z in range(17, 22):
            g.set(x, 0, z, 'packed_mud' if (x + z) % 3 else 'mud_bricks'); g.set(x, 4, z, 'stripped_acacia_log[axis=z]' if x % 2 == 0 else AIR)
        g.set(x, 3, 21, 'stripped_acacia_log[axis=x]')
    for x in (10, 14, 18, 21):
        for y in (1, 2):
            g.set(x, y, 21, 'stripped_acacia_log[axis=y]')
    for cx in (23,):
        for y in range(0, 10):
            for x, z, d, a in cells((2.6, 2.6, 2.6, 2.4, 2.0, 1.5, 1.2, 1.0, 1.0, 1.0)[y], cx, 13):
                g.set(x, y, z, 'terracotta' if d > .6 or y < 2 else AIR)
        g.set(cx, 10, 13, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(cx, 1, 15, 'blast_furnace[facing=south,lit=true]')
    g.set(13, 1, 19, 'anvil[facing=north]'); g.set(18, 1, 19, 'smithing_table'); out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 15))))
    b = Home('tavern', P); g = b.g; mud(b, 10, 10, 26, 20, 0, 5, {(None, -5), (None, 5), ('north', 0)}); mud(b, 10, 10, 22, 16, 5, 5, {(None, -4), (None, 4), (None, 0), ('west', 0)}); mud(b, 10, 10, 15, 16, 10, 4, {('west', 0), ('south', 0), ('east', 0)}); b.door(17, 1, 20, two=True); b.up(25, 11, 0, 5, 'south') if False else b.up(21, 11, 0, 5, 'south')
    for y in (6, 7):
        g.set(19, y, 16, AIR)
    lad(b, 17, 17, 6, 11, 'south'); g.set(17, 11, 16, AIR); b.keepoff |= {(19, 6, 15)}
    for x in range(20, 26):                                            # cloths over the roof
        for z in (17, 18, 19):
            g.set(x, 9, z, ('orange', 'yellow', 'red')[x % 3] + '_wool')
    for x, z in ((20, 19), (25, 19), (25, 17)):
        for y in (6, 7, 8):
            g.set(x, y, z, 'acacia_fence')
    b.tables(((13, 17), (22, 17), (13, 14)), 1); out.append((b, b.fit(SETS['tavern'], box=(11, 11, 25, 19))))
    b = Home('barracks', P); g = b.g; mud(b, 10, 10, 28, 17, 0, 5, {(None, q) for q in (-7, -4, 4, 7)}); b.door(19, 1, 17)
    for cx in (10, 28):                                                # towers that lean in at its ends
        for y in range(0, 12):
            q = 2 if y < 6 else 1
            for x in range(cx - q, cx + q + 1):
                for z in range(18 - q, 18 + q + 1):
                    g.set(x, y, z, 'brown_terracotta' if y in (8, 10) and (x + z) % 2 else 'terracotta' if y else 'mud_bricks')
        for dx in (-1, 1):
            for dz in (-1, 1):
                g.set(cx + dx, 12, 18 + dz, 'red_sandstone_wall')
    butts(b, (13, 16, 22, 25), 22); out.append((b, b.fit(SETS['barracks'], box=(11, 11, 27, 16))))
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 19):
        q = 4 if y < 3 else 3 if y < 11 else 2
        for x in range(C - q, C + q + 1):
            for z in range(C - q, C + q + 1):
                ex, ez = abs(x - C) == q, abs(z - C) == q; k = x - C if ez else z - C; t = 18 - y
                if not (ex or ez):
                    g.set(x, y, z, 'mud_bricks' if y == 0 else 'acacia_planks' if y in (7, 15) else AIR if not (max(abs(x - C), abs(z - C)) == q - 1 and q > 2 and y < 11 and False) else 'terracotta'); continue
                g.set(x, y, z, 'terracotta' if ex and ez else 'cut_red_sandstone' if t in (0,) or y == 11 else 'brown_terracotta' if t in (4, 6) and k % 2 or t in (5,) and not k % 2 else AIR if t in (1, 2) and k % 2 == 0 else 'orange_stained_glass_pane' if y in (4, 5, 9) and k == 0 else 'terracotta')
    for dx in (-2, 2):
        for dz in (-2, 2):
            g.set(C + dx, 19, C + dz, 'cut_red_sandstone'); g.set(C + dx, 20, C + dz, 'red_sandstone_wall')
    for x in range(C - 1, C + 2):
        for z in range(C - 1, C + 2):
            g.set(x, 18, z, 'packed_mud')
    b.door(C, 1, C + 4); 
    for z in (C + 3,):
        for y in (1, 2):
            g.set(C, y, z, AIR)
    b.up(C, C - 1, 0, 15, 'south')
    for y in range(1, 16):
        g.set(C, y, C - 2, 'terracotta')
    out.append((b, b.fit(SETS['tower'], False)))
    b = Home('gate', P); g = b.g; C = 20
    for s in (-1, 1):
        cx = C + s * 6
        for y in range(0, 15):
            q = 3 if y < 5 else 2 if y < 12 else 1 + (y < 13)
            for x in range(cx - q, cx + q + 1):
                for z in range(20 - min(q, 2), 20 + min(q, 2) + 1):
                    k = x - cx; g.set(x, y, z, 'cut_red_sandstone' if y in (5, 12) else 'brown_terracotta' if y in (8, 10) and (k + z) % 2 else 'terracotta' if y else 'mud_bricks')
        for dx in (-1, 1):
            for dz in (-1, 1):
                g.set(cx + dx, 15, 20 + dz, 'red_sandstone_wall')
    for x in range(C - 3, C + 4):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, 'packed_mud')
            for y in range(1, 9):
                g.set(x, y, z, AIR if w <= 2 and y < 5 or w < 2 and y < 6 else 'brown_terracotta' if y == 7 and x % 2 else 'cut_red_sandstone' if y == 8 else 'terracotta') if w < 3 or is_open(g.get(x, y, z)) else None
            g.set(x, 9, z, 'terracotta' if x % 2 else SL('mud_brick_slab')) if z in (18, 22) else None
    for x in (C - 1, C + 1):
        g.set(x, 6, 23, 'stripped_acacia_log[axis=z]')
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'square')))
    return out


# =========================================================================================== the North
def north(P):
    out = []; P = dict(P, base=('cobblestone', 'cobblestone', 'stone', 'mossy_cobblestone'), glass='yellow_stained_glass_pane', roof='dark_oak_planks', roofst='dark_oak_stairs', roofslab='dark_oak_slab')
    L = lambda a: 'spruce_log[axis=%s]' % a
    def logs(b, x0, z0, x1, z1, y, H, win=(), stone=0, keep=False, foot=None):
        """Logs laid on one another, their ends crossing at the corners."""
        g = b.g
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if v <= stone:
                return b.base()
            if ((f, m) in win or (None, m) in win) and v == stone + 2:
                return 'yellow_stained_glass_pane'
            return L('x' if (f in ('north', 'south')) == (not cor or v % 2 == 0) else 'z')
        b.walls(x0, z0, x1, z1, y, y + H, w, foot=foot, keep=keep)
        for v in range(stone + 1, H + 1):
            for x, sx in ((x0, -1), (x1, 1)):
                for z, sz in ((z0, -1), (z1, 1)):
                    if v % 2 == 0:
                        g.set(x + sx, y + v, z, L('x')) if is_open(g.get(x + sx, y + v, z)) else None
                    else:
                        g.set(x, y + v, z + sz, L('z')) if is_open(g.get(x, y + v, z + sz)) else None
    def turf(b, x0, z0, x1, z1, y, axis, over=1):
        """A roof of living grass on boards, one up for two in; at its ends boards that cross."""
        g = b.g; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); at = (lambda u, yy, v: (u, yy, v)) if axis == 'x' else (lambda u, yy, v: (v, yy, u)); m = (v0 + v1) / 2
        for v in range(v0 - over, v1 + over + 1):
            d = min(v - v0, v1 - v) + over; yy = y - 1 + (d + 1) // 2 + (1 if over else 0) - 0
            for u in range(u0 - over, u1 + over + 1):
                g.set(*at(u, yy, v), 'grass_block[snowy=false]'); g.set(*at(u, yy - 1, v), 'spruce_planks') if d and (is_open(g.get(*at(u, yy - 1, v)))) else None
                if g.rng.random() < .16:
                    g.set(*at(u, yy + 1, v), g.rng.choice(('short_grass', 'short_grass', 'fern', 'dandelion', 'azure_bluet'))) if is_open(g.get(*at(u, yy + 1, v))) else None
                if u in (u0 - over, u1 + over):
                    g.set(*at(u, yy, v), 'spruce_planks'); g.set(*at(u, yy + 1, v), SL('spruce_slab') if d % 2 else AIR) if v != m else None
                if v0 < v < v1:
                    for q in range(y, yy - 1):
                        g.set(*at(u, q, v), 'spruce_planks' if u in (u0, u1) else AIR) if u0 <= u <= u1 else None
        top = y - 1 + (int(m - v0) + over + 1) // 2 + (1 if over else 0)
        for u, s in ((u0 - over, -1), (u1 + over, 1)):                 # the crossed boards
            for q in (-1, 1):
                g.set(*at(u, top + 1, int(m) + q), stair('spruce_stairs', ({1: 'south', -1: 'north'} if axis == 'x' else {1: 'east', -1: 'west'})[-q])); g.set(*at(u, top + 2, int(m) + q), 'spruce_fence')
            g.set(*at(u, top + 1, int(m)), 'spruce_planks')
        return top
    def steep(b, x0, z0, x1, z1, y, axis, s=2, dragons=True):
        top = b.h.gable(x0, z0, x1, z1, y, axis, 'spruce_planks', s, 1, False)
        if dragons:
            m = ((z0 + z1) // 2) if axis == 'x' else ((x0 + x1) // 2)
            for u, f in (((x0 - 1, 'west'), (x1 + 1, 'east')) if axis == 'x' else ((z0 - 1, 'north'), (z1 + 1, 'south'))):
                dx, dz = DIRS[f]; x, z = (u, m) if axis == 'x' else (m, u)
                b.g.set(x, top, z, 'dark_oak_planks'); b.g.set(x, top + 1, z, 'dark_oak_planks'); b.g.set(x + dx, top + 1, z + dz, stair('dark_oak_stairs', OPP[f], 'top')); b.g.set(x + dx, top + 2, z + dz, 'dark_oak_planks'); b.g.set(x + 2 * dx, top + 2, z + 2 * dz, stair('dark_oak_stairs', OPP[f], 'top')); b.g.set(x + dx, top + 3, z + dz, stair('dark_oak_stairs', OPP[f]))
        return top
    b = Home('home_1', P); logs(b, 10, 10, 18, 15, 0, 3, {('west', 0), ('east', 0), ('south', -3), ('north', 0)}); turf(b, 10, 10, 18, 15, 4, 'x'); b.door(15, 1, 15); b.smoke(12, 12, 6, 8, 'cobblestone'); g = b.g
    for z in (11, 12, 13):
        g.set(20, 0, z, 'dirt'); g.set(20, 1, z, L('z')); g.set(20, 2, z, L('z')) if z < 13 else None
    b.g.set(12, 5, 12, AIR) if False else None; out.append((b, b.fit(SETS['home_1'])))
    # the loft house: a small stone room, a wide room of logs over it
    b = Home('home_2', P); g = b.g; b.walls(11, 11, 17, 17, 0, 4, lambda k, n, v, H, f, cor: 'yellow_stained_glass_pane' if v == 2 and k == n // 2 and f != 'south' else b.base())
    for x in range(9, 20):
        for z in range(9, 20):
            g.set(x, 4, z, 'spruce_planks'); 
            if x in (9, 19) or z in (9, 19):
                g.set(x, 3, z, stair('spruce_stairs', OPP[K.outward(x - 14, z - 14)], 'top'))
    logs(b, 10, 10, 18, 18, 4, 4, {(None, 0), (None, -2), (None, 2)}, foot=0); steep(b, 10, 10, 18, 18, 9, 'z'); b.door(14, 1, 17); b.up(16, 12, 0, 4, 'south'); b.g.set(14, 3, 18, AIR) if False else None; out.append((b, b.fit(SETS['home_2'])))
    # the long house: walls that swell like a ship's side
    b = Home('home_3', P); g = b.g
    for z in range(9, 27):
        t = (z - 17.5) / 9; hw = round(5.2 - 1.9 * t * t)
        for x in range(18 - hw, 18 + hw + 1):
            ed = abs(x - 18) == hw or z in (9, 26); g.set(x, 0, z, b.base() if ed else 'spruce_planks' if abs(x - 18) != 0 or not 13 < z < 22 else 'cobblestone')
            top = 4 + (hw - abs(x - 18)) + (0 if abs(t) < .55 else 0)
            for y in range(1, top + 1):
                g.set(x, y, z, (L('y') if z % 3 == 0 else 'spruce_planks' if y > 1 else b.base()) if ed and y < top else 'dark_oak_planks' if y == top else AIR)
            g.set(x, top + 1, z, stair('dark_oak_stairs', 'east' if x < 18 else 'west') if x != 18 else SL('dark_oak_slab')) if x != 18 or True else None
        for s in (-1, 1):                                              # eaves, and posts that lean on the wall
            g.set(18 + s * (hw + 1), 4, z, stair('dark_oak_stairs', 'west' if s > 0 else 'east')); 
            if z % 3 == 0:
                g.set(18 + s * (hw + 1), 0, z, b.base()); g.set(18 + s * (hw + 1), 1, z, L('y')); g.set(18 + s * (hw + 1), 2, z, L('y')); g.set(18 + s * (hw + 1), 3, z, 'spruce_fence')
    for z in (9, 26):
        for y in (2, 5):
            g.set(18 + (2 if y == 2 else 0), y, z, 'yellow_stained_glass_pane'); g.set(18 - (2 if y == 2 else 0), y, z, 'yellow_stained_glass_pane')
    b.door(18, 1, 26); 
    for z in (15, 17, 19):
        g.set(18, 0, z, FIRE.replace('signal_fire=false', 'signal_fire=true')) if False else None
    g.set(18, 0, 17, FIRE); b.keepoff |= {(18, 1, z) for z in range(10, 26)}; out.append((b, b.fit([('bed', 'low', 4), ('chest', 'low', 2), ('barrel', 'low', 2), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1)])))
    # the storehouse on its stones: it stands off the ground for the mice's sake
    b = Home('store', P); g = b.g
    for x in range(10, 21, 5):
        for z in (10, 14, 18):
            g.set(x, 0, z, 'cobblestone'); g.set(x, 1, z, 'cobblestone_slab[type=bottom,waterlogged=false]' if False else 'cobblestone')
    for x in range(9, 22):
        for z in range(9, 21):
            g.set(x, 2, z, 'spruce_planks' if 10 <= x <= 20 and 10 <= z <= 18 or z > 18 else SL('spruce_slab', 'top')) if not (z == 20 and not 13 <= x <= 17) else None
    logs(b, 10, 10, 20, 18, 2, 4, {('west', 0), ('east', 0)}, foot='spruce_planks'); steep(b, 10, 10, 20, 18, 7, 'x', 1); b.hole(15, 3, 18, w=2, h=3)
    for x in (14, 15, 16):
        g.set(x, 0, 22, 'cobblestone'); g.set(x, 0, 21, 'cobblestone'); g.set(x, 1, 22, stair('cobblestone_stairs', 'north')); g.set(x, 1, 21, 'cobblestone'); g.set(x, 2, 21, stair('cobblestone_stairs', 'north'))
    out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; logs(b, 10, 10, 21, 16, 0, 5, {('west', 0), ('north', 3), ('north', -3)}, 2); steep(b, 10, 10, 21, 16, 6, 'x', 1); b.hole(15, 1, 16, w=2, h=3)
    for x in range(10, 22):
        for z in range(17, 22):
            g.set(x, 0, z, b.base())
        for i, z in enumerate((21, 20, 19, 18)):
            g.set(x, 3 + (i + 1) // 2, z, SL('dark_oak_slab', 'top' if i % 2 == 0 else 'bottom'))
    for x in (10, 14, 17, 21):
        for y in (1, 2):
            g.set(x, y, 21, L('y'))
    for y in range(0, 14):
        q = 2 if y < 5 else 1 if y < 9 else 0
        for x in range(22 - 0, 22 + 2 * q + 1):
            for z in range(13 - q, 13 + q + 1):
                g.set(x, y, z, b.base())
    g.set(22, 14, 13, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(21, 1, 13, 'blast_furnace[facing=west,lit=true]'); g.set(12, 1, 19, 'anvil[facing=north]'); g.set(19, 1, 19, 'smithing_table'); out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 15))))
    # the mead hall: a great roof to the ground, dragons on it
    b = Home('tavern', P); g = b.g; logs(b, 11, 10, 23, 24, 0, 5, {('west', -4), ('west', 0), ('west', 4), ('east', -4), ('east', 0), ('east', 4)}, 1)
    for x in range(8, 27):
        d = min(x - 8, 26 - x); y = 2 + d; f = 'east' if x < 17 else 'west'
        for z in range(9, 26):
            g.set(x, y, z, stair('dark_oak_stairs', f) if x != 17 else 'dark_oak_planks') if not (d < 3 and False) else None
            if d and x != 17:
                g.set(x, y - 1, z, 'dark_oak_planks') if is_open(g.get(x, y - 1, z)) else None
            if 11 < x < 23 and 10 < z < 24:
                for v in range(1, y - 1):
                    if v > 5:
                        g.set(x, v, z, AIR)
            if z in (10, 24) and 11 <= x <= 23:
                for v in range(5, y - (1 if x != 17 else 0)):
                    g.set(x, v, z, 'spruce_planks' if (x + v) % 5 else 'stripped_spruce_log[axis=y]')
        for z in range(9, 26, 4):
            if d < 3:
                g.set(x, 0, z, b.base()) if d in (0, 1) else None
                for v in range(1, y):
                    g.set(x, v, z, L('y') if d == 1 else g.get(x, v, z) or AIR) if d == 1 else None
    for z, f in ((9, 'north'), (25, 'south')):
        dx, dz = DIRS[f]; g.set(17, 12, z, 'dark_oak_planks'); g.set(17, 12, z + dz, stair('dark_oak_stairs', OPP[f], 'top')); g.set(17, 13, z + dz, 'dark_oak_planks'); g.set(17, 13, z + 2 * dz, stair('dark_oak_stairs', OPP[f], 'top')); g.set(17, 14, z + dz, stair('dark_oak_stairs', OPP[f]))
        for y in (7, 8, 9):
            g.set(17, y, z - dz, 'yellow_stained_glass_pane')
    b.door(16, 1, 24, two=True)
    for z in range(14, 21):
        g.set(17, 0, z, FIRE if z % 3 == 0 else 'cobblestone'); b.keepoff.add((17, 1, z))
    for s in (-1, 1):                                                  # lofts with the beds
        for x in range(17 + s * 3, 17 + s * 6, s):
            for z in range(11, 24):
                g.set(x, 5, z, 'spruce_planks')
            if False:
                pass
        for z in range(11, 24):
            g.set(17 + s * 3, 6, z, 'spruce_fence') if z != 22 else None
        b.up(17 + s * 5, 11, 0, 5, 'south')
        for z in (13, 17, 21):
            for y in range(1, 5):
                g.set(17 + s * 3, y, z, L('y'))
    for s in (-1, 1):
        for z in (15, 16, 18, 19):
            g.set(17 + s * 4, 1, z, SL('spruce_slab', 'top')); g.set(17 + s * 5, 1, z, stair('spruce_stairs', 'east' if s > 0 else 'west'))
    out.append((b, b.fit(SETS['tavern'])))
    b = Home('barracks', P); g = b.g; logs(b, 10, 10, 28, 17, 0, 4, {(None, q) for q in (-7, -4, 4, 7)}, 1); turf(b, 10, 10, 28, 17, 5, 'x'); b.door(19, 1, 17)
    for x in (13, 16, 22, 25):                                         # round shields on the wall
        g.set(x, 3, 18, ('blue_wool', 'white_wool')[x % 2]) 
    butts(b, (12, 15, 23, 26), 21); out.append((b, b.fit(SETS['barracks'])))
    # the watch tower of logs, a silver onion on it
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 15):
        q = 3
        for x in range(C - q, C + q + 1):
            for z in range(C - q, C + q + 1):
                ex, ez = abs(x - C) == q, abs(z - C) == q; k = x - C if ez else z - C
                g.set(x, y, z, (b.base() if y < 3 else 'yellow_stained_glass_pane' if y in (6, 11) and k == 0 else L('y') if ex and ez else L('x' if ez else 'z')) if ex or ez else b.base() if y == 0 else 'spruce_planks' if y == 8 else AIR)
    for x in range(C - 4, C + 5):
        for z in range(C - 4, C + 5):
            m = max(abs(x - C), abs(z - C)); cor = abs(x - C) == abs(z - C) == 4
            g.set(x, 15, z, 'spruce_planks'); g.set(x, 14, z, stair('spruce_stairs', OPP[K.outward(x - C, z - C)], 'top')) if m == 4 else None
            for y in (16, 17, 18, 19):
                g.set(x, y, z, L('y') if cor or m == 4 and y == 19 else 'spruce_planks' if m == 4 and y == 16 else AIR)
    for i in range(3):
        for x in range(C - 5 + i, C + 6 - i):
            for z in range(C - 5 + i, C + 6 - i):
                if max(abs(x - C), abs(z - C)) == 5 - i:
                    cor = abs(x - C) == abs(z - C); g.set(x, 20 + i, z, 'dark_oak_planks' if cor else stair('dark_oak_stairs', OPP[K.outward(x - C, z - C)]))
    for x, z, d, a in cells(2.6, C, C):
        for y in range(22, 25):
            g.set(x, y, z, 'stripped_spruce_log[axis=y]' if y < 24 else 'dark_oak_planks')
    b.h.onion(C, C, 2.4, 25, 7, ('polished_andesite', 'andesite', 'polished_andesite'), None, ('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'), .86, 1.25); b.door(C, 1, C + 3); b.up(C, C - 2, 0, 15, 'south'); g.set(C + 1, 19, C, lantern(hanging=True)); g.set(C + 1, 20, C, 'spruce_planks'); out.append((b, b.fit(SETS['tower'], False)))
    b = Home('gate', P); g = b.g; C = 20
    for s in (-1, 1):
        for x in range(C + s * 5 - 2, C + s * 5 + 3):
            for z in range(18, 23):
                m = max(abs(x - C - s * 5), abs(z - 20))
                for y in range(0, 7):
                    g.set(x, y, z, (b.base() if y < 2 else L('y')) if m == 2 else b.base() if y == 0 else AIR)
    for x in range(C - 7, C + 8):
        for z in range(18, 23):
            w = abs(x - C)
            if w < 3:
                g.set(x, 0, z, 'spruce_planks' if z % 3 else L('x'))
                for y in range(1, 7):
                    g.set(x, y, z, AIR)
            g.set(x, 7, z, 'spruce_planks')
            if w == 7 or z in (18, 22):
                g.set(x, 8, z, 'spruce_planks' if (x + z) % 2 else 'spruce_fence')
                if w == 7 and z in (18, 22) or w == 3 and z in (18, 22):
                    for y in (8, 9, 10):
                        g.set(x, y, z, L('y'))
    for x in range(C - 2, C + 3):
        for z in (18, 22):
            g.set(x, 6, z, stair('spruce_stairs', 'north' if z == 22 else 'south', 'top') if abs(x - C) < 2 else L('y')) if False else None
    steep(b, C - 7, 18, C + 7, 22, 11, 'x', 1)
    for s in (-1, 1):
        g.set(C + s * 3, 5, 23, 'blue_wool'); g.set(C + s * 3, 4, 23, 'white_wool'); g.set(C + s * 3, 6, 23, 'blue_wool')
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'eight'))); g = b.g
    for (x, y, z), s in list(g.c.items()):
        if y == 10 and not is_open(s):
            g.set(x, y, z, L('y')); g.set(x, 11, z, 'spruce_fence') if (x + z) % 2 else None
    return out


# =========================================================================================== the deep wood
def jungle(P):
    out = []; P = dict(P, base=('mossy_cobblestone', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone'), roof='mud_bricks', roofst='mud_brick_stairs', roofslab='mud_brick_slab', glass='bamboo_fence', wall='bamboo_planks')
    J = 'jungle_log[axis=y]'
    def hut(b, x0, z0, x1, z1, y, H, win=(), porch=2, axis='x', steps=True, door=None, roof=True, high=2):
        """A hut on posts: a deck, walls of split bamboo between posts, a roof of leaves as steep as a hand on edge."""
        g = b.g
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 1 + porch):
                g.set(x, y, z, 'jungle_planks' if x0 <= x <= x1 or True else None)
                edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + porch)
                if edge and y > 0:
                    g.set(x, y, z, 'stripped_jungle_log[axis=%s]' % ('x' if z in (z0 - 1, z1 + porch) else 'z'))
                    g.set(x, y + 1, z, 'jungle_fence') if not (steps and z == z1 + porch and abs(x - (x0 + x1) // 2) <= 1) else None
        if y > 0:
            for x in range(x0 - 1, x1 + 2, max(2, (x1 - x0 + 2) // 2 if (x1 - x0) < 8 else (x1 - x0 + 2) // 3)):
                for z in (z0 - 1, (z0 + z1) // 2, z1 + porch):
                    g.set(x, 0, z, 'mossy_cobblestone')
                    for v in range(1, y):
                        g.set(x, v, z, J)
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if cor or m % 4 == 2:
                return J
            if v == HH:
                return 'stripped_jungle_log[axis=%s]' % ('x' if f in ('north', 'south') else 'z')
            return 'bamboo_fence' if ((f, m) in win or (None, m) in win) and v == 2 else 'bamboo_mosaic' if v == 1 else 'bamboo_planks'
        b.walls(x0, z0, x1, z1, y, y + H, w, 'jungle_planks', foot='jungle_planks')
        if steps and y > 0:
            c = (x0 + x1) // 2
            for i in range(y):
                for q in (-1, 0, 1):
                    z = z1 + porch + 1 + i; g.set(c + q, y - i, z, stair('jungle_stairs', 'north')); g.set(c + q, 0, z, 'mossy_cobblestone')
                    for v in range(1, y - i):
                        g.set(c + q, v, z, J if q and v == y - i - 1 or q and False else AIR) if q else g.set(c + q, v, z, AIR)
        if roof:
            thatch(b, x0, z0, x1, z1, y + H + 1, axis, high)
    def thatch(b, x0, z0, x1, z1, y, axis, st=2):
        """Eaves far out and low, then steep, then a ridge with crossed poles."""
        g = b.g; h = b.h
        for o in (2, 1):
            for x in range(x0 - o, x1 + o + 1):
                for z in range(z0 - o, z1 + o + 1):
                    if x in (x0 - o, x1 + o) or z in (z0 - o, z1 + o):
                        cor = x in (x0 - o, x1 + o) and z in (z0 - o, z1 + o)
                        g.set(x, y - 1 - (o - 1) * 1 + 0, z, 'mud_bricks' if cor else stair('mud_brick_stairs', 'east' if x == x0 - o else 'west' if x == x1 + o else 'south' if z == z0 - o else 'north'))
        top = h.gable(x0, z0, x1, z1, y, axis, 'bamboo_mosaic', st, 0, False, window=False)
        u = (x0, x1) if axis == 'x' else (z0, z1); m = (z0 + z1) // 2 if axis == 'x' else (x0 + x1) // 2
        for q in u:
            for s in (-1, 1):
                p = (q, top + 1, m + s) if axis == 'x' else (m + s, top + 1, q); v = top + 1
                while v > y and is_open(g.get(p[0], v, p[2])):
                    g.set(p[0], v, p[2], 'bamboo_fence'); v -= 1
        return top
    b = Home('home_1', P); hut(b, 10, 10, 16, 15, 2, 4, {('west', 0), ('east', 0), ('north', 0)}); b.door(13, 3, 15, step=False); out.append((b, b.fit(SETS['home_1'])))
    # two huts, one higher, a bridge between
    b = Home('home_2', P); g = b.g; hut(b, 10, 10, 16, 15, 2, 4, {('west', 0), ('north', 0)}); hut(b, 21, 9, 26, 14, 5, 4, {('east', 0), ('north', 0), ('south', 0)}, 1, 'z', False)
    for x in range(17, 21):
        for z in (12, 13):
            g.set(x, 2 + (x - 17), z, stair('jungle_stairs', 'east')) if x > 17 or True else None
            for v in range(1, 5):
                g.set(x, 2 + (x - 17) + v, z, AIR)
        for z in (11, 14):
            g.set(x, 2 + (x - 17), z, 'stripped_jungle_log[axis=x]'); g.set(x, 3 + (x - 17), z, 'jungle_fence')
    for z in (12, 13):
        g.set(17, 2, z, 'jungle_planks'); g.set(17, 3, z, stair('jungle_stairs', 'east')); g.set(18, 3, z, 'jungle_planks'); g.set(18, 4, z, stair('jungle_stairs', 'east')); g.set(19, 4, z, 'jungle_planks'); g.set(19, 5, z, stair('jungle_stairs', 'east')); g.set(20, 5, z, 'jungle_planks'); g.set(20, 6, z, AIR); g.set(20, 7, z, AIR)
        for x in (17, 18, 19):
            for v in range(3):
                g.set(x, x - 13 + v, z, AIR)
        g.set(16, 3, z, AIR); g.set(16, 4, z, AIR); g.set(21, 6, z, AIR); g.set(21, 7, z, AIR)
    b.keepoff |= {(15, 3, 12), (15, 3, 13), (22, 6, 12), (22, 6, 13)}; b.door(13, 3, 15, step=False); out.append((b, b.fit(SETS['home_2'])))
    # the long house on posts
    b = Home('home_3', P); g = b.g; hut(b, 10, 10, 24, 16, 3, 4, {('west', 0), ('east', 0), ('north', -4), ('north', 4), ('north', 0), ('south', 4), ('south', -4)}, 3); b.door(17, 4, 16, step=False)
    for x, z in ((12, 13), (13, 13), (20, 13), (21, 14)):
        g.set(x, 1, z, 'hay_block[axis=y]'); g.set(x, 0, z, 'packed_mud')
    out.append((b, b.fit([('bed', 'low', 4), ('chest', 'low', 2), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1), ('pot', 'low', 1)])))
    # the round store
    b = Home('store', P); g = b.g; C = 16
    for y in range(0, 6):
        for x, z, d, a in cells(5.2, C, C):
            k = round(a / 360 * 24)
            g.set(x, y, z, 'jungle_planks' if y == 0 and d < 4.3 else 'mossy_cobblestone' if y == 0 else (J if k % 3 == 0 else 'bamboo_mosaic' if y in (1, 5) else 'bamboo_planks') if d > 4.3 else AIR)
    for i in range(9):
        r = 6.9 - i * .82; yy = 5 + i
        for x, z, d, a in cells(r, C, C):
            if d > r - 1.7 or i == 8:
                g.set(x, yy, z, stair('mud_brick_stairs', OPP[K.outward(x - C, z - C)]) if d > r - .8 else 'mud_bricks') if d > 5.3 or yy > 5 else None
            elif yy > 5:
                g.set(x, yy, z, AIR)
    g.set(C, 14, C, 'bamboo_fence'); g.set(C, 15, C, 'bamboo_fence'); b.hole(C, 1, C + 5, w=2, h=3)
    for x in (15, 16, 17):
        g.set(x, 0, C + 5, 'jungle_planks'); g.set(x, 4, C + 5, 'stripped_jungle_log[axis=x]')
        for y in (1, 2, 3):
            g.set(x, y, C + 4, AIR); g.set(x, y, C + 6, AIR)
    out.append((b, b.fit(SETS['store'])))
    # the forge: a floor of stone, no walls to speak of, two roofs
    b = Home('forge', P); g = b.g
    for x in range(10, 23):
        for z in range(10, 21):
            g.set(x, 0, z, b.base())
            ed = x in (10, 22) or z in (10, 20); post = x in (10, 16, 22) and z in (10, 15, 20)
            for y in range(1, 6):
                g.set(x, y, z, J if post and not (x == 16 and z == 15) else 'mossy_cobblestone' if ed and z != 20 and y == 1 else 'mossy_cobblestone_wall' if ed and z != 20 and y == 2 and (x + z) % 2 else 'stripped_jungle_log[axis=%s]' % ('x' if z in (10, 20) else 'z') if ed and y == 5 else AIR)
    thatch(b, 10, 10, 22, 20, 6, 'x', 1)
    for x in (15, 16, 17):
        for z in (11, 12, 13):
            for y in range(1, 4):
                g.set(x, y, z, 'mossy_stone_bricks' if y < 3 or x == 16 else 'mossy_cobblestone_wall')
    for y in range(4, 14):
        g.set(16, y, 12, 'mossy_stone_bricks')
    g.set(16, 14, 12, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(16, 1, 13, 'blast_furnace[facing=south,lit=true]'); b.start = (16, 1, 19); b.keepoff |= {(x, 1, 19) for x in range(11, 22)} | {(16, 1, 14)}; out.append((b, b.fit(SETS['forge'])))
    b = Home('tavern', P); g = b.g; hut(b, 11, 10, 25, 18, 2, 4, {(None, -4), (None, 4), ('north', 0)}, 4, 'x', roof=False)
    for x in range(10, 27):
        for z in range(9, 23):
            ed = x in (10, 26) or z in (9, 22)
            g.set(x, 7, z, 'jungle_planks' if not ed else 'stripped_jungle_log[axis=%s]' % ('x' if z in (9, 22) else 'z'))
            if ed:
                g.set(x, 8, z, 'jungle_fence')
                if x in (10, 18, 26) and z in (9, 22) or x in (10, 26) and z == 15:
                    for y in range(3, 12):
                        if y != 7:
                            g.set(x, y, z, J)
    b.walls(13, 11, 23, 18, 7, 11, lambda k, n, v, H, f, cor: J if cor else 'bamboo_fence' if v == 2 and abs(k - n // 2) in (3, 1) and f != 'south' else 'bamboo_planks', 'jungle_planks', foot='jungle_planks'); thatch(b, 11, 10, 25, 21, 12, 'x', 1); b.door(17, 3, 18, two=True, step=False); b.door(18, 8, 18, step=False, main=False); b.up(22, 12, 2, 7, 'south')
    b.tables(((14, 15), (21, 15)), 3); out.append((b, b.fit(SETS['tavern'], box=(12, 11, 24, 17))))
    b = Home('barracks', P); g = b.g; hut(b, 10, 10, 28, 16, 1, 4, {(None, q) for q in (-7, -5, 5, 7, -1, 1)}, 2, high=1); b.door(19, 2, 16, step=False); butts(b, (12, 15, 23, 26), 23); out.append((b, b.fit(SETS['barracks'])))
    # a watch in a living tree
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 21):
        r = 2.2 if y < 3 else 1.5 if y < 17 else 1.0
        for x, z, d, a in cells(r, C, C - 1):
            g.set(x, y, z, 'jungle_log[axis=y]')
    for a in range(0, 360, 72):
        for k in range(1, 4):
            x, z = K.pol(a, 1.5 + k, C, C - 1); g.set(round(x), 0, round(z), 'jungle_wood[axis=y]'); g.set(round(x), 1, round(z), 'jungle_wood[axis=y]') if k < 3 else None
    for lv, r in ((7, 3.6), (14, 4.6)):
        for x, z, d, a in cells(r, C, C - 1):
            if d > 1.4:
                g.set(x, lv, z, 'jungle_planks' if d < r - .7 else 'stripped_jungle_log[axis=%s]' % ('x' if abs(z - C + 1) > abs(x - C) else 'z')); g.set(x, lv + 1, z, 'jungle_fence' if d > r - .7 else AIR); g.set(x, lv + 2, z, AIR)
    for y in range(1, 16):
        g.set(C, y, C + 1, S('ladder', facing='south', waterlogged='false'))
    for y in (1, 2, 8, 9, 15, 16):
        g.set(C, y, C + 2, AIR)
    for q in (-1, 1):
        for s in (-1, 1):
            for y in (15, 16, 17):
                g.set(C + q * 3, y, C - 1 + s * 3, 'jungle_fence')
    b.h.cone(C, C - 1, 5.2, 18, 6, ('bamboo_fence', 'bamboo_fence'), 1.0, .2)
    for y in range(18, 21):
        for x, z, d, a in cells(1.0, C, C - 1):
            g.set(x, y, z, 'jungle_log[axis=y]')
    for ox, oy, oz, r in ((-5, 11, -3, 2.4), (5, 12, 0, 2.2), (0, 10, -6, 2.4)):
        for x, z, d, a in cells(r, C + ox, C + oz):
            for v in (-1, 0, 1):
                if d + abs(v) <= r and is_open(g.get(x, oy + v, z)):
                    g.set(x, oy + v, z, 'jungle_leaves[distance=1,persistent=true,waterlogged=false]')
    b.p.chest(C + 3, 8, C - 1, 'west'); g.set(C - 3, 15, C - 1, *BARREL); g.set(C + 2, 17, C + 2, lantern(hanging=True)) if False else None; b.start = (C, 1, C + 2); out.append((b, []))
    # the wall's corners: a stone bud (the watch in the tree has no wall to join)
    b = Home('corner', P); g = b.g; C = 20
    for y in range(0, 12):
        q = 4 if y < 2 else 3
        for x in range(C - q, C + q + 1):
            for z in range(C - q, C + q + 1):
                ex, ez = abs(x - C) == q, abs(z - C) == q; k = x - C if ez else z - C
                g.set(x, y, z, ('stone_bricks' if ex and ez or y in (1, 7, 11) else 'chiseled_stone_bricks' if y == 6 and k == 0 else 'iron_bars' if y in (4, 5, 9) and k == 0 else g.rng.choice(('mossy_stone_bricks', 'stone_bricks', 'mossy_cobblestone'))) if ex or ez or y == 0 else AIR)
    y = 12
    for r, n in ((4.2, 1), (3.4, 2), (2.6, 2), (1.7, 2), (.9, 1)):
        for k in range(n):
            for x in range(C - 4, C + 5):
                for z in range(C - 4, C + 5):
                    a_, c_ = abs(x - C), abs(z - C)
                    if max(a_, c_) <= r and a_ + c_ <= r * 1.6 + .3:
                        g.set(x, y, z, 'stone_bricks' if k == 0 else g.rng.choice(('mossy_stone_bricks', 'stone_bricks')))
            y += 1
    g.set(C, y, C, 'gold_block'); g.set(C, y + 1, C, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); out.append((b, []))
    # the gate: a tower with a face on it, over a passage
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 7, C + 8):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, b.base()); tall = 14 - max(0, w - 2) * (1 if w < 5 else 2) if w < 5 else 7
            for y in range(1, tall):
                arch = w <= 2 and y < 5 or w <= 1 and y == 5
                g.set(x, y, z, AIR if arch else 'stone_bricks' if y in (1, tall - 1) else g.rng.choice(('mossy_stone_bricks', 'stone_bricks', 'mossy_cobblestone')))
            g.set(x, tall, z, SL('mossy_stone_brick_slab')) if w > 2 else None
    for z, f in ((23, 'north'), (17, 'south')):                        # the face: long eyes closed, a broad nose, a smile
        for x in range(C - 3, C + 4):
            for y in range(6, 14):
                w = abs(x - C)
                if w + max(0, y - 11) < 4:
                    g.set(x, y, z, 'andesite' if y != 6 or w < 3 else AIR)
        for s in (-1, 1):
            g.set(C + s * 2, 10, z, SL('stone_brick_slab', 'top')); g.set(C + s, 10, z, SL('stone_brick_slab', 'top')); g.set(C + s * 2, 7, z, stair('stone_brick_stairs', 'east' if s > 0 else 'west', 'bottom')) if False else None
        for q in (-2, -1, 0, 1, 2):
            g.set(C + q, 7, z, SL('andesite_slab', 'bottom' if abs(q) < 2 else 'top'))
        g.set(C, 9, z + (1 if z == 23 else -1), stair('andesite_stairs', f, 'top')); g.set(C, 8, z + (1 if z == 23 else -1), stair('andesite_stairs', f)) if False else None
    for x in (C - 1, C, C + 1):
        for z in (19, 20, 21):
            g.set(x, 14, z, 'mossy_stone_bricks'); g.set(x, 15, z, SL('mossy_stone_brick_slab') if (x, z) != (C, 20) else 'mossy_stone_bricks')
    g.set(C, 16, 20, 'gold_block')
    for x, y, z, r in ((C + 5, 7, 20, 2.0), (C - 6, 6, 19, 1.4)):
        for a_, c_, d, a in cells(r, x, z):
            for v in (0, 1):
                g.set(a_, y + v, c_, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]') if d + v <= r and is_open(g.get(a_, y + v, c_)) else None
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'star')))
    return out


TOWNS = {'folk_sand': sand, 'folk_terra': terra, 'folk_snow': north, 'folk_jungle': jungle}
