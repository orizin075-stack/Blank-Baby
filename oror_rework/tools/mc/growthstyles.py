"""growthstyles.py <structure dir> [--look <png>]: the countries (r113; the user: "城や建物は国や地域ごとにレパートリーを"). The plans of growthgen in the wood, stone and
roofs of each land, and for five of them a castle of their own: 和 a tenshu, 華 a palace of red walls and yellow tiles on three white terraces (the user: "中華風のお城も欲しいかな"), 砂・赤土 a palace round a court under a dome (or flat adobe towers), 北 a house of three roofs, 密林 a
stepped pyramid. structure/growth/<style>/<name>.nbt; realm/Style.java says whose land is which."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growthgen as G  # noqa: E402
from growthgen import Plan, M, K, cells, stair, slab, lantern, AIR, OPP, S  # noqa: E402


# ================================================================================================ the roofs
def flat(p, a0, b0, a1, b1, y0, axis, floors):
    """A terrace: a low parapet with raised corners, beams standing out under it, an awning before the house."""
    g, P = p.g, p.P
    for x in range(a0, a1 + 1):
        for z in range(b0, b1 + 1):
            ex, ez = x in (a0, a1), z in (b0, b1)
            g.set(x, y0, z, P['trim'] if ex or ez else P['roof'])
            if ex and ez:
                g.set(x, y0 + 1, z, P['trim']); g.set(x, y0 + 2, z, P['stoneslab'] + '[type=bottom,waterlogged=false]')
            elif ex or ez:
                g.set(x, y0 + 1, z, P['stonewall'] if (x + z) % 2 else P['stoneslab'] + '[type=bottom,waterlogged=false]')
    for x in range(a0 + 1, a1, 2):                                     # the beams' ends
        for z in (b0 - 1, b1 + 1):
            if g.empty(x, y0 - 1, z):
                g.set(x, y0 - 1, z, P['log'] + '[axis=z]')
    return y0


def eaves(p, a0, b0, a1, b1, y0, axis, floors):
    """A tiled roof, its eaves far out and turned up at the corners, a ridge with two gold fish."""
    g, P = p.g, p.P
    u0, u1, v0, v1 = (a0, a1, b0, b1) if axis == 'x' else (b0, b1, a0, a1)
    at = lambda u, y, v: (u, y, v) if axis == 'x' else (v, y, u)
    m = (v0 + v1) / 2
    for v in range(v0 - 2, v1 + 3):
        d = min(v - v0, v1 - v)
        f = {('x', True): 'south', ('x', False): 'north', ('z', True): 'east', ('z', False): 'west'}[(axis, v < m)]
        for u in range(u0 - 2, u1 + 3):
            y = y0 + 1 + max(d, -1)
            if d <= -2:                                                # the outermost course lies flat
                y = y0; g.set(*at(u, y, v), P['roofslab'] + '[type=top,waterlogged=false]')
            else:
                g.set(*at(u, y, v), P['roofslab'] + '[type=bottom,waterlogged=false]' if v == m else stair(P['roofst'], f))
                if v == m:
                    g.set(*at(u, y - 1, v), P['roof'])
            if u in (u0, u1) and d >= 0:
                for yy in range(y0 + 1, y):
                    g.set(*at(u, yy, v), P['post'] if v == m else P['wall'])
            elif u0 < u < u1 and d > 0:
                for yy in range(y0 + 1, y):
                    g.set(*at(u, yy, v), AIR)
    for u in (u0 - 2, u1 + 2):                                         # the corners
        for v in (v0 - 2, v1 + 2):
            g.set(*at(u, y0 + 1, v), P['roofslab'] + '[type=bottom,waterlogged=false]')
    top = y0 + 1 + int((v1 - v0) / 2)
    for u in (u0 - 1, u1 + 1):
        g.set(*at(u, top + 1, int(m)), P.get('finial', P['roofslab'] + '[type=bottom,waterlogged=false]'))
    return y0


# ================================================================================================ the lands
def land(first, /, **k):
    d = dict(first); d.update(k); return d


beam = lambda w: (lambda a: w + '[axis=%s]' % a)
WA = land(G.FOLK, dir='folk_wa', base=('stone', 'andesite', 'cobblestone', 'polished_andesite'), wall='white_concrete', post='dark_oak_log[axis=y]', log='dark_oak_log', beam=beam('stripped_dark_oak_log'), plank='spruce_planks',
          floor='bamboo_planks', trim='polished_andesite', roof='deepslate_tiles', roofst='deepslate_tile_stairs', roofslab='deepslate_tile_slab', glass='white_stained_glass_pane', fence='dark_oak_fence', door='spruce_door',
          slab='dark_oak_slab', st='dark_oak_stairs', trap='spruce_trapdoor', wool=('red', 'white', 'pink', 'purple'), bed='white', stone='polished_andesite', stonest='andesite_stairs', stoneslab='andesite_slab',
          stonewall='andesite_wall', path='gravel', banner='red_wool', roofkind=eaves)
KARA = land(G.FOLK, dir='folk_kara', base=('stone_bricks', 'polished_andesite', 'stone_bricks', 'stone'), wall='red_concrete', post='stripped_mangrove_log[axis=y]', log='stripped_mangrove_log', beam=beam('green_glazed_terracotta') if False else (lambda a: 'cyan_terracotta'),
            plank='mangrove_planks', floor='polished_granite', trim='stone_bricks', roof='bamboo_mosaic', roofst='bamboo_mosaic_stairs', roofslab='bamboo_mosaic_slab', glass='yellow_stained_glass_pane', fence='mangrove_fence', door='mangrove_door',
            slab='mangrove_slab', st='mangrove_stairs', trap='mangrove_trapdoor', wool=('red', 'yellow', 'orange', 'white'), bed='red', stone='polished_diorite', stonest='polished_diorite_stairs', stoneslab='polished_diorite_slab',
            stonewall='diorite_wall', path='stone_bricks', banner='yellow_wool', roofkind=eaves, finial='gold_block')
SAND = land(G.FOLK, dir='folk_sand', base=('sandstone', 'smooth_sandstone', 'cut_sandstone', 'sandstone'), wall='smooth_sandstone', post='chiseled_sandstone', log='stripped_jungle_log', beam=beam('stripped_jungle_log'),
            plank='jungle_planks', floor='terracotta', trim='cut_sandstone', roof='smooth_sandstone', roofst='smooth_sandstone_stairs', roofslab='smooth_sandstone_slab', glass='orange_stained_glass_pane', fence='jungle_fence',
            door='jungle_door', slab='jungle_slab', st='jungle_stairs', trap='jungle_trapdoor', wool=('orange', 'red', 'yellow', 'cyan'), bed='orange', stone='cut_sandstone', stonest='sandstone_stairs', stoneslab='sandstone_slab',
            stonewall='sandstone_wall', path='smooth_sandstone', banner='orange_wool', roofkind=flat, dome=('prismarine_bricks', 'dark_prismarine'))
TERRA = land(G.FOLK, dir='folk_terra', base=('packed_mud', 'packed_mud', 'mud_bricks', 'packed_mud'), wall='orange_terracotta', post='stripped_acacia_log[axis=y]', log='stripped_acacia_log', beam=beam('stripped_acacia_log'),
             plank='acacia_planks', floor='acacia_planks', trim='cut_red_sandstone', roof='red_terracotta', roofst='red_sandstone_stairs', roofslab='red_sandstone_slab', glass='yellow_stained_glass_pane', fence='acacia_fence',
             door='acacia_door', slab='acacia_slab', st='acacia_stairs', trap='acacia_trapdoor', wool=('yellow', 'red', 'orange', 'brown'), bed='yellow', stone='cut_red_sandstone', stonest='red_sandstone_stairs',
             stoneslab='red_sandstone_slab', stonewall='red_sandstone_wall', path='packed_mud', banner='yellow_wool', roofkind=flat)
SNOW = land(G.FOLK, dir='folk_snow', base=('stone_bricks', 'cobblestone', 'stone', 'stone_bricks'), wall='spruce_planks', post='spruce_log[axis=y]', log='spruce_log', beam=beam('stripped_spruce_log'), plank='spruce_planks',
            floor='spruce_planks', trim='stone_bricks', roof='polished_diorite', roofst='polished_diorite_stairs', roofslab='polished_diorite_slab', glass='light_blue_stained_glass_pane', fence='spruce_fence', door='spruce_door',
            slab='spruce_slab', st='spruce_stairs', trap='spruce_trapdoor', wool=('blue', 'white', 'light_blue', 'gray'), bed='blue', path='cobblestone', banner='blue_wool')
JUNGLE = land(G.FOLK, dir='folk_jungle', base=('mossy_cobblestone', 'mossy_stone_bricks', 'cobblestone', 'mud_bricks'), wall='bamboo_planks', post='jungle_log[axis=y]', log='jungle_log', beam=beam('stripped_jungle_log'),
              plank='bamboo_planks', floor='jungle_planks', trim='mossy_stone_bricks', roof='mangrove_planks', roofst='mangrove_stairs', roofslab='mangrove_slab', glass='lime_stained_glass_pane', fence='jungle_fence',
              door='bamboo_door', slab='bamboo_slab', st='bamboo_stairs', trap='bamboo_trapdoor', wool=('green', 'lime', 'yellow', 'brown'), bed='green', stone='mossy_stone_bricks', stonest='mossy_stone_brick_stairs',
              stoneslab='mossy_stone_brick_slab', stonewall='mossy_cobblestone_wall', path='packed_mud', banner='green_wool')
ASH = land(G.DARK, dir='dark_ash', dark=True, base=('blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'basalt[axis=y]'), wall='mangrove_planks', post='mangrove_log[axis=y]', log='mangrove_log',
           beam=beam('stripped_mangrove_log'), plank='mangrove_planks', floor='mangrove_planks', trim='polished_blackstone_bricks', roof='red_nether_bricks', roofst='red_nether_brick_stairs', roofslab='red_nether_brick_slab',
           fence='mangrove_fence', door='mangrove_door', slab='mangrove_slab', st='mangrove_stairs', trap='mangrove_trapdoor', wool=('red', 'black', 'orange', 'gray'), bed='red', lamp='lantern', stone='polished_blackstone_bricks',
           stonest='polished_blackstone_brick_stairs', stoneslab='polished_blackstone_brick_slab', stonewall='polished_blackstone_brick_wall', path='blackstone', banner='red_wool', cones=('red_nether_bricks', 'polished_blackstone'))
ICE = land(G.DARK, dir='dark_ice', dark=True, base=('deepslate_bricks', 'cracked_deepslate_bricks', 'cobbled_deepslate', 'deepslate_tiles'), wall='spruce_planks', post='stripped_spruce_log[axis=y]', log='spruce_log', beam=beam('stripped_spruce_log'),
           plank='spruce_planks', floor='spruce_planks', trim='deepslate_tiles', roof='dark_prismarine', roofst='dark_prismarine_stairs', roofslab='dark_prismarine_slab', fence='spruce_fence', door='spruce_door', slab='spruce_slab',
           st='spruce_stairs', trap='spruce_trapdoor', wool=('light_blue', 'cyan', 'gray', 'black'), bed='cyan', path='snow_block', banner='cyan_wool', cones=('blue_ice', 'packed_ice'))


# ================================================================================================ the castles
def room(p, x0, x1, y0, y1, z0, z1, wall, post, bay=4, floor=None, lit=True, windows=None):
    """A storey: posts and panels, hollow, its floor in, lamps on chains."""
    g, P = p.g, p.P
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            ex, ez = x in (x0, x1), z in (z0, z1)
            for y in range(y0, y1 + 1):
                if y == y0:
                    g.set(x, y, z, P['trim'] if ex or ez else floor or P['floor'])
                elif not (ex or ez):
                    g.set(x, y, z, AIR)
                else:
                    k = (x - x0) % bay if ez else (z - z0) % bay
                    corner = ex and ez
                    win = windows and not corner and k == bay // 2 and y0 + 2 <= y <= min(y1 - 1, y0 + 1 + windows)
                    g.set(x, y, z, post if corner or k == 0 else P['glass'] if win else wall if isinstance(wall, str) else M(g, wall))
    if lit:
        for x in range(x0 + 3, x1 - 1, 6):
            for z in range(z0 + 3, z1 - 1, 6):
                g.set(x, y1, z, lantern(P['lamp'], True))


def skirt(p, x0, x1, z0, z1, y, out=2):
    """The eaves of a storey: a course of stairs a side, a flat edge beyond, the corners turned up."""
    g, P = p.g, p.P
    for o in range(1, out + 1):
        yy = y + 1 - o
        for x in range(x0 - o, x1 + o + 1):
            for z, f in ((z0 - o, 'south'), (z1 + o, 'north')):
                g.set(x, yy, z, stair(P['roofst'], f))
        for z in range(z0 - o + 1, z1 + o):
            for x, f in ((x0 - o, 'east'), (x1 + o, 'west')):
                g.set(x, yy, z, stair(P['roofst'], f))
    for x in (x0 - out, x1 + out):
        for z in (z0 - out, z1 + out):
            g.set(x, y + 1 - out, z, P['roof']); g.set(x, y + 2 - out, z, P['roofslab'] + '[type=bottom,waterlogged=false]')


def throne(p, x, y, z, w='gold_block', seat='quartz_stairs'):
    g, P = p.g, p.P
    for q in (-2, -1, 0, 1, 2):
        g.set(x + q, y, z, P['stone']); g.set(x + q, y, z + 1, P['stone']); g.set(x + q, y, z + 2, stair(P['stonest'], 'north'))
    g.set(x, y + 1, z + 1, stair(seat, 'south')); g.set(x - 1, y + 1, z + 1, w); g.set(x + 1, y + 1, z + 1, w)
    for yy in range(y + 1, y + 5):
        for q in (-1, 0, 1):
            g.set(x + q, yy, z, w if yy == y + 4 or q and yy == y + 3 else P['banner'])


def quarters(p, x, y, z):
    """Beds and chests by a wall that looks south."""
    p.bed(x, y, z, 'north'); p.bed(x + 1, y, z, 'north'); p.chest(x + 3, y, z - 0, 'south'); p.g.set(x + 4, y, z, 'bookshelf')


def tenshu(P):
    """The castle of the country of Wa: a battered stone foot, three storeys of white wall and dark post each under its eaves, a gabled top with gold fish."""
    p = Plan('keep', P); g = p.g; C = 27; Z = 22
    for x in range(C - 14, C + 15):
        for z in range(Z - 14, Z + 19):
            g.set(x, 0, z, M(g, ('gravel', 'andesite', 'gravel', 'polished_andesite')) if z > Z + 13 or max(abs(x - C), abs(z - Z)) > 13 else P['stone'])
    for y in range(1, 7):                                              # the foot, leaning in
        h = 13 - (y + 1) // 2
        for x in range(C - h, C + h + 1):
            for z in range(Z - h, Z + h + 1):
                m = max(abs(x - C), abs(z - Z))
                g.set(x, y, z, M(g, P['base']) if m >= h - 2 or y == 6 else AIR)
    for x in range(C - 9, C + 10, 6):
        for z in range(Z - 9, Z + 10, 6):
            g.set(x, 5, z, lantern(P['lamp'], True))
    for q in range(-2, 3):                                             # the stair up to it, between low walls
        for i in range(7):
            z = Z + 9 + 7 - i
            for y in range(0, i):
                g.set(C + q, y, z, M(g, P['base']))
            g.set(C + q, i, z, stair(P['stonest'], 'north') if i else P['stone'])
            for y in range(i + 1, 12):
                if z > Z + 9:
                    g.set(C + q, y, z, AIR)
    for s in (-3, 3):
        for i in range(7):
            z = Z + 16 - i
            for y in range(0, i + 1):
                g.set(C + s, y, z, M(g, P['base']))
            g.set(C + s, i + 1, z, P['stonewall'])
        g.set(C + s, 1, Z + 17, P['stonewall']); g.set(C + s, 2, Z + 17, lantern(P['lamp']))
    for n, (h, y0) in enumerate(((9, 6), (7, 15), (5, 24))):           # the storeys
        room(p, C - h, C + h, y0, y0 + 6, Z - h, Z + h, P['wall'], P['post'], 3, windows=2)
        for x in range(C - h, C + h + 1):
            for z in range(Z - h, Z + h + 1):
                if x in (C - h, C + h) or z in (Z - h, Z + h):
                    g.set(x, y0 + 1, z, P['post']); g.set(x, y0 + 6, z, P['beam']('x' if z in (Z - h, Z + h) else 'z'))
        if n < 2:
            for x in range(C - h, C + h + 1):
                for z in range(Z - h, Z + h + 1):
                    g.set(x, y0 + 7, z, P['roof'])
                    g.set(x, y0 + 8, z, P['roof']) if max(abs(x - C), abs(z - Z)) == h else None
            skirt(p, C - h, C + h, Z - h, Z + h, y0 + 8, 3)
            for z0, d in ((Z + h, 1), (Z - h, -1)):                    # a gable over the eaves before and behind
                for q in range(-4, 5):
                    for k in range(0, 4):
                        z = z0 + d * k; top = y0 + 8 + 4 - abs(q)
                        for yy in range(y0 + 8 - k + 1, top):
                            g.set(C + q, yy, z, (P['wall'] if abs(q) < 3 else P['post']) if k == 2 else P['roof'] if k < 2 else AIR) if k < 3 else None
                        g.set(C + q, top, z, stair(P['roofst'], 'east' if q < 0 else 'west') if q else P['roof'])
                g.set(C, y0 + 13, z0 + d * 3, 'gold_block')
    eaves(p, C - 5, Z - 5, C + 5, Z + 5, 31, 'x', 3)
    for x in range(C - 5, C + 6):
        for z in range(Z - 5, Z + 6):
            if max(abs(x - C), abs(z - Z)) < 5:
                g.set(x, 31, z, P['floor'])
    for q in (-1, 0, 1):                                               # the way in, a small roof over it
        for y in (7, 8, 9):
            g.set(C + q, y, Z + 9, AIR)
        g.set(C + q, 6, Z + 10, P['stone'])
    for q in range(-2, 3):
        g.set(C + q, 10, Z + 9, P['post'])
    throne(p, C, 7, Z - 8, 'gold_block', 'cherry_stairs')
    for z in range(Z - 4, Z + 9):
        g.set(C, 6, z, 'red_concrete'); g.set(C - 1, 6, z, 'red_concrete'); g.set(C + 1, 6, z, 'red_concrete')
    for s in (-1, 1):                                                  # screens, armour of the house, braziers
        for z in (Z - 5, Z - 1, Z + 3):
            for y in (7, 8, 9, 10):
                g.set(C + s * 5, y, z, P['post'])
        g.set(C + s * 8, 7, Z - 8, 'smithing_table'); p.chest(C + s * 7, 7, Z - 8, 'south')
        for y in range(8, 12):
            g.set(C + s * 4, y, Z - 8, P['banner'])
    lad = [(C + 7, Z - 7, 1, 6), (C - 6, Z - 5, 7, 15), (C + 4, Z - 3, 16, 24), (C - 3, Z - 3, 25, 31)]
    for x, z, a, b in lad:                                             # from the store in the foot to the top
        for y in range(a, b + 1):
            g.set(x, y, z - 1, P['post'] if y > 6 else M(g, P['base'])); g.set(x, y, z, S('ladder', facing='south', waterlogged='false'))
    quarters(p, C - 3, 16, Z - 6); quarters(p, C - 1, 25, Z - 4)
    for x in range(C - 9, C + 9, 4):
        g.set(x, 1, Z - 9, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    p.chest(C - 8, 1, Z - 8, 'south'); p.chest(C - 7, 1, Z - 8, 'south')
    for x, z in ((C - 11, Z + 16), (C + 11, Z + 16), (C - 7, Z + 17), (C + 7, Z + 17)):   # stone lanterns, a tree on either hand
        g.set(x, 1, z, P['stonewall']); g.set(x, 2, z, P['stone']); g.set(x, 3, z, lantern(P['lamp']))
    return p


def palace(P):
    """The castle of the lands of sand and red earth: four towers at the corners of a high wall, a court with a tiled floor, the hall behind it under a dome (or under stepped roofs of clay)."""
    p = Plan('keep', P); g = p.g; C = 27; dome = P.get('dome')
    for x in range(C - 15, C + 16):
        for z in range(6, 42):
            g.set(x, 0, z, P['path'] if (x + z) % 7 else P['trim'])
    for x in range(C - 14, C + 15):                                    # the wall
        for z in range(8, 39):
            ex, ez = x in (C - 14, C + 14), z in (8, 38)
            if ex or ez:
                for y in range(1, 9):
                    k = (x - C) % 6 if ez else (z - 8) % 6
                    g.set(x, y, z, P['trim'] if y in (1, 7) or k == 0 else P['glass'] if y in (4, 5) and k == 3 else M(g, P['base']))
                g.set(x, 9, z, P['trim'] if (x + z) % 3 else P['stoneslab'] + '[type=bottom,waterlogged=false]')
    for s in (-1, 1):                                                  # the towers
        for z in (8, 38):
            cx = C + s * 14
            if dome:
                K.drum(g, cx, z, 3, 0, 17, P['base'], P['trim'], 7, None, True, None, True)
                for y, r in ((18, 3.4), (19, 3.6), (20, 3.3), (21, 2.6), (22, 1.6), (23, .6)):
                    for x, zz, d, a in cells(r, cx, z):
                        if d > r - 1.5 or y > 21:
                            g.set(x, y, zz, dome[1] if y == 18 else dome[0])
                g.set(cx, 24, z, 'gold_block'); g.set(cx, 25, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
            else:
                for y in range(0, 19):
                    r = 4 if y < 3 else 3
                    for x in range(cx - r, cx + r + 1):
                        for zz in range(z - r, z + r + 1):
                            m = max(abs(x - cx), abs(zz - z))
                            g.set(x, y, zz, AIR if m < r and 0 < y < 18 and r == 3 and m < 3 else P['trim'] if y in (2, 17) else M(g, P['base']))
                    if y in (6, 11, 16):                               # the beams' ends
                        for q in (-2, 0, 2):
                            for dx, dz, ax in ((4, q, 'x'), (-4, q, 'x'), (q, 4, 'z'), (q, -4, 'z')):
                                g.set(cx + dx, y, z + dz, P['log'] + '[axis=%s]' % ax)
                for x in range(cx - 3, cx + 4):
                    for zz in range(z - 3, z + 4):
                        if max(abs(x - cx), abs(zz - z)) == 3 and (x + zz) % 2:
                            g.set(x, 19, zz, P['trim'])
            for y in range(1, 17):
                if g.get(cx, y, z) == AIR or y == 1:
                    g.set(cx, y, z, S('ladder', facing='south', waterlogged='false')); g.set(cx, y, z - 1, M(g, P['base']))
            for k in (2, 3, 4):                                        # a way in from the court
                for y in (1, 2):
                    g.set(cx - s * k, y, z + (1 if z < 20 else -1), AIR); g.set(cx - s * 2, y, z + (1 if z < 20 else -1), AIR)
            g.set(cx - s, 5, z + 1, lantern(P['lamp'], True)) if g.get(cx - s, 5, z + 1) == AIR and False else None
    for s in (-1, 1):                                                  # up to the wall from the court
        for y in range(1, 10):
            g.set(C + s * 13, y, 23, S('ladder', facing='west' if s > 0 else 'east', waterlogged='false'))
        g.set(C + s * 14, 9, 23, AIR)
    for q in range(-2, 3):                                             # the gate, a pointed arch
        for y in range(1, 8):
            g.set(C + q, y, 38, AIR if y < 7 - abs(q) else P['trim'])
    for q in range(-4, 5):
        for y in range(7, 13):
            if abs(q) == 4 or y in (12,) or y - 7 > 5 - abs(q) // 2:
                g.set(C + q, y, 38, P['trim'])
            else:
                g.set(C + q, y, 38, g.get(C + q, y, 38) or M(g, P['base']))
    for x in range(C - 7, C + 8):                                      # the court's floor
        for z in range(27, 37):
            m = max(abs(x - C) / 1.5, abs(z - 31.5))
            g.set(x, 0, z, 'light_blue_glazed_terracotta[facing=north]' if m < 3 else 'white_concrete' if m < 4 else P['trim'])
    for s in (-1, 1):
        for z in (28, 35):                                             # palms or cactus-wood trees in tubs
            x = C + s * 9
            g.set(x, 1, z, 'dirt')
            for y in range(2, 7):
                g.set(x, y, z, P['log'] + '[axis=y]')
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(dx) + abs(dz) in (1, 2) and (dx == 0 or dz == 0 or abs(dx) == abs(dz)):
                        g.set(x + dx, 7 if abs(dx) + abs(dz) < 2 else 6, z + dz, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
            g.set(x, 7, z, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
        for z in range(27, 37, 3):                                     # an arcade along the sides
            for y in range(1, 6):
                g.set(C + s * 11, y, z, P['post'])
                if z == 30:
                    g.set(C + s * 10, y, z, S('ladder', facing='west' if s > 0 else 'east', waterlogged='false')); g.set(C + s * 10, 6, z, S('ladder', facing='west' if s > 0 else 'east', waterlogged='false'))
        for z in range(26, 38):
            for q in (11, 12, 13):
                g.set(C + s * q, 6, z, P['roofslab'] + '[type=bottom,waterlogged=false]')
            if z % 4 == 0:
                g.set(C + s * 12, 5, z, lantern(P['lamp'], True))
    room(p, C - 10, C + 10, 0, 12, 9, 25, P['base'], P['trim'], 5, floor=P['floor'], lit=False, windows=6)   # the hall
    for x in range(C - 10, C + 11):
        for z in range(9, 26):
            g.set(x, 13, z, P['trim'] if x in (C - 10, C + 10) or z in (9, 25) else P['roof'])
            if (x in (C - 10, C + 10) or z in (9, 25)) and (x + z) % 2:
                g.set(x, 14, z, P['trim'])
    for q in range(-2, 3):
        for y in range(1, 8):
            g.set(C + q, y, 25, AIR if y < 7 - abs(q) else P['trim'])
    if dome:
        for y in range(13, 18):
            for x, z, d, a in cells(7.2, C, 17):
                g.set(x, y, z, AIR if d < 6 else P['trim'] if y in (13, 17) else P['glass'] if int(a) % 45 < 14 and y in (14, 15, 16) else M(g, P['base']))
        for i in range(0, 9):
            r = 7.6 * (1 - (i / 8.6) ** 2.2) ** .5
            for x, z, d, a in cells(r, C, 17):
                if d > r - 1.7 or i == 8:
                    g.set(x, 18 + i, z, 'gold_block' if i == 0 and int(a / 22.5) % 2 else dome[1] if i == 0 or int((a + 5) / 45) != int((a - 5) / 45) else dome[0])
                else:
                    g.set(x, 18 + i, z, AIR)
        g.set(C, 27, 17, 'gold_block'); g.set(C, 28, 17, 'gold_block'); g.set(C, 29, 17, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        for y in range(16, 26):
            g.set(C, y, 17, 'chain[axis=y,waterlogged=false]')
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            g.set(C + dx, 15, 17 + dz, lantern(P['lamp'], dx == 0 and dz == 0) if not (dx or dz) else P['fence'])
    else:
        for n, (h, y0) in enumerate(((7, 13), (5, 18), (3, 23))):
            room(p, C - h, C + h, y0, y0 + 4, 17 - h, 17 + h, P['base'], P['trim'], 4, windows=2)
            for x in range(C - h, C + h + 1):
                for z in range(17 - h, 18 + h):
                    ed = x in (C - h, C + h) or z in (17 - h, 17 + h)
                    g.set(x, y0 + 5, z, P['trim'] if ed else P['roof'])
                    if ed and (x + z) % 2:
                        g.set(x, y0 + 6, z, P['trim'])
            for q in range(-h + 1, h, 2):
                for dx, dz, ax in ((h + 1, q, 'x'), (-h - 1, q, 'x'), (q, h + 1, 'z'), (q, -h - 1, 'z')):
                    g.set(C + dx, y0 + 4, 17 + dz, P['log'] + '[axis=%s]' % ax)
        for x, z, a, b in ((C + 8, 11, 1, 13), (C - 3, 14, 14, 18), (C + 2, 17, 19, 23), (C - 1, 16, 24, 28)):
            for y in range(a, b + 1):
                g.set(x, y, z - 1, M(g, P['base'])); g.set(x, y, z, S('ladder', facing='south', waterlogged='false'))
        for h, y0 in ((7, 13), (5, 18), (3, 23)):                      # out on each terrace
            for y in (1, 2):
                g.set(C + h, y0 + y, 14 if h > 3 else 16, AIR)
        g.set(C, 29, 17, ('campfire') + '[facing=north,lit=true,signal_fire=false,waterlogged=false]')
        quarters(p, C - 4, 14, 11)
        for y in range(10, 15):                                        # from the back wall up to the terrace
            g.set(C, y, 8, S('ladder', facing='north', waterlogged='false'))
    for x in range(C - 9, C + 10, 6):
        for z in (12, 22):
            g.set(x, 11, z, 'chain[axis=y,waterlogged=false]'); g.set(x, 10, z, lantern(P['lamp'], True))
    for s in (-1, 1):
        for z in (13, 17, 21):
            for y in range(1, 13):
                g.set(C + s * 6, y, z, P['post'] if y not in (1, 12) else P['trim'])
        p.chest(C + s * 9, 1, 10, 'south'); p.chest(C + s * 9, 1, 11, 'east' if s < 0 else 'west')
        for y in range(3, 11):
            g.set(C + s * 3, y, 10, P['banner'])
        g.set(C + s * 9, 1, 24, 'smithing_table')
    for z in range(14, 27):
        for q in (-1, 0, 1):
            g.set(C + q, 0, z, 'red_concrete' if dome else 'yellow_concrete')
    throne(p, C, 1, 10)
    quarters(p, C - 9, 1, 16) if False else None
    return p


def hall3(P):
    """The castle of the north: a long house on a stone foot under three steep roofs, one above the other, a spire over all; two round towers of stone behind."""
    p = Plan('keep', P); g = p.g; C = 27
    for x in range(C - 13, C + 14):
        for z in range(7, 42):
            g.set(x, 0, z, P['stone'] if (x * 3 + z) % 5 else M(g, P['base']))
    for y in range(1, 4):                                              # the foot
        for x in range(C - 11, C + 12):
            for z in range(12, 37):
                ed = x in (C - 11, C + 11) or z in (12, 36)
                g.set(x, y, z, M(g, P['base']) if ed or y == 3 else 'cobblestone')
    room(p, C - 10, C + 10, 3, 10, 13, 35, P['wall'], P['post'], 4, windows=4, lit=False)
    def roof(h, z0, z1, y0, ov=1):
        for v in range(-h - ov, h + ov + 1):
            y = y0 + int((h + ov - abs(v)) * 1.0)
            for z in range(z0 - ov, z1 + ov + 1):
                g.set(C + v, y, z, stair(P['roofst'], 'east' if v < 0 else 'west') if v else P['roof'])
                g.set(C + v, y - 1, z, P['roof']) if abs(v) < h + ov else None
                if z in (z0, z1) and abs(v) < h:
                    for yy in range(y0, y - 1):
                        g.set(C + v, yy, z, P['post'] if v % 4 == 0 else P['wall'])
                elif z0 < z < z1 and abs(v) < h:
                    for yy in range(y0, y - 1):
                        g.set(C + v, yy, z, AIR)
        for z, d in ((z0 - ov - 1, -1), (z1 + ov + 1, 1)):             # the beasts' heads on the gable's ends
            t = y0 + h + ov
            g.set(C, t, z, P['log'] + '[axis=z]'); g.set(C, t + 1, z + d, P['log'] + '[axis=y]') if 0 <= z + d < 55 else None
    roof(10, 13, 35, 11)
    room(p, C - 6, C + 6, 17, 21, 17, 31, P['wall'], P['post'], 3, windows=2)
    for x in range(C - 5, C + 6):
        for z in range(18, 31):
            for y in range(11, 17):
                if abs(x - C) + (y - 11) < 9:
                    g.set(x, y, z, AIR)
            g.set(x, 17, z, P['floor'])
    roof(6, 17, 31, 22)
    room(p, C - 3, C + 3, 27, 31, 21, 27, P['wall'], P['post'], 3, windows=2)
    for x in range(C - 2, C + 3):
        for z in range(22, 27):
            for y in range(23, 27):
                g.set(x, y, z, AIR)
            g.set(x, 27, z, P['floor'])
    for i in range(12):                                                # the spire
        r = 4 - i * .36
        for x in range(C - 5, C + 6):
            for z in range(19, 30):
                m = max(abs(x - C), abs(z - 24))
                if r - 1 < m <= r:
                    g.set(x, 32 + i, z, P['roof'] if m == 0 else stair(P['roofst'], OPP[('east' if x > C else 'west') if abs(x - C) >= abs(z - 24) else ('south' if z > 24 else 'north')]))
                elif m <= r:
                    g.set(x, 32 + i, z, P['roof'])
    g.set(C, 44, 24, P['fence']); g.set(C, 45, 24, 'gold_block')
    for s in (-1, 1):                                                  # the towers behind
        K.drum(g, C + s * 10, 12, 3, 0, 22, P['base'], P['trim'], 7, P['glass'], True, None, True)
        K.cone(g, C + s * 10, 12, 23, 4.2, 9, P['roof'], None, 1.1, P['fence'])
        for y in (7, 14):
            for x, z, d, a in cells(1.9, C + s * 10, 12):
                g.set(x, y, z, P['floor'])
        p.ladder(C + s * 10 + s, 12, 1, 21, 'west' if s > 0 else 'east')
        for k in (1, 2, 3):
            for y in (4, 5):
                g.set(C + s * 9, y, 12 + k, AIR)
        g.set(C + s * 9, 3, 13, P['stone'])
    for q in range(-1, 2):                                             # the door, its stair
        for y in range(4, 8):
            g.set(C + q, y, 35, AIR if y < 7 else P['post']); g.set(C + q, y, 36, AIR)
        for i in range(3):
            g.set(C + q, 3 - i, 37 + i, stair(P['stonest'], 'north'))
            for y in range(0, 3 - i):
                g.set(C + q, y, 37 + i, P['stone'])
        g.set(C + q, 3, 36, P['stone'])
    for q in range(-2, 3):
        g.set(C + q, 8, 36, stair(P['roofst'], 'east' if q < 0 else 'west') if q else P['roof'])
    for z in range(17, 34, 4):                                         # posts, the long fire
        for s in (-1, 1):
            for y in range(4, 11):
                g.set(C + s * 6, y, z, P['post'])
            g.set(C + s * 5, 9, z, lantern(P['lamp'], False) if False else '%s[facing=%s]' % ('wall_torch', 'east' if s < 0 else 'west'))
    for z in range(22, 31):
        g.set(C, 3, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if z % 2 else P['stone'])
        for s in (-1, 1):
            g.set(C + s, 3, z, P['stone'])
            g.set(C + s * 4, 4, z, stair(P['st'], 'west' if s < 0 else 'east') if z % 4 else P['post'])
    throne(p, C, 4, 14)
    for s in (-1, 1):
        p.chest(C + s * 9, 4, 15, 'south'); p.bed(C + s * 8, 4, 19, 'north'); p.bed(C + s * 9, 4, 19, 'north')
        for y in range(5, 10):
            g.set(C + s * 3, y, 14, P['banner'])
        g.set(C + s * 9, 4, 33, 'smithing_table')
    for x, z, a, b in ((C + 5, 19, 11, 17), (C + 2, 23, 22, 27)):
        for y in range(a, b + 1):
            g.set(x, y, z - 1, P['post']); g.set(x, y, z, S('ladder', facing='south', waterlogged='false'))
    for y in range(4, 11):
        g.set(C + 5, y, 18, P['post']); g.set(C + 5, y, 19, S('ladder', facing='south', waterlogged='false'))
    for z in (18, 24, 30):
        g.set(C, 16, z, lantern(P['lamp'], True))
    quarters(p, C - 4, 18, 18)
    return p


def pyramid(P):
    """The castle of the forest: five steps of mossy stone, a stair up the middle to a temple with a fire; within it, at the ground, the hall."""
    p = Plan('keep', P); g = p.g; C = 27; Z = 23
    for x in range(C - 15, C + 16):
        for z in range(Z - 15, Z + 19):
            g.set(x, 0, z, M(g, ('packed_mud', 'mossy_cobblestone', 'packed_mud', 'moss_block')) if max(abs(x - C), abs(z - Z)) > 14 else P['stone'])
    for n in range(5):
        h, y0 = 14 - n * 2 - (n > 2), 1 + n * 3
        for y in range(y0, y0 + 3):
            for x in range(C - h, C + h + 1):
                for z in range(Z - h, Z + h + 1):
                    m = max(abs(x - C), abs(z - Z))
                    if m <= 9 - (y0 > 6) * 2 and y < 9:
                        g.set(x, y, z, AIR)
                    elif m > h - 3 or y == y0 + 2 or m <= 11 and y < 10 or m <= 4 and n > 2:
                        g.set(x, y, z, P['trim'] if y == y0 + 2 and m == h or abs(x - C) == h and abs(z - Z) == h else M(g, P['base']))
                    else:
                        g.set(x, y, z, 'dirt')
        for s in (-1, 1):                                              # braziers and carved faces at the corners of each step
            g.set(C + s * h, y0 + 3, Z + h, P['stonewall']); g.set(C + s * h, y0 + 4, Z + h, lantern(P['lamp']))
            if n % 2 == 0:
                g.set(C + s * (h - 2), y0 + 1, Z + h, 'gold_block'); g.set(C + s * (h - 2), y0, Z + h, 'chiseled_stone_bricks')
    rng = g.rng
    for (x, y, z), s in list(g.c.items()):                             # moss
        if y > 2 and s != AIR and rng.random() < .06 and g.get(x, y + 1, z) is None and max(abs(x - C), abs(z - Z)) < 14 and g.empty(x, y + 1, z) and 'lantern' not in s and 'wall' not in s:
            g.set(x, y + 1, z, 'moss_carpet')
    for s in (-1, 1):                                                  # two flights, one either side of the way in
        for y in range(1, 16):
            z = Z + 20 - y
            for q in range(2, 7):
                x = C + s * q
                for yy in range(1, y):
                    g.set(x, yy, z, M(g, P['base']))
                g.set(x, y, z, P['trim'] if q in (2, 6) else stair(P['stonest'], 'north'))
                if q in (2, 6):
                    g.set(x, y + 1, z, P['stonewall'])
                else:
                    for yy in range(y + 1, y + 4):
                        g.set(x, yy, z, AIR)
            if y == 15:
                for q in range(0, 7):
                    g.set(C + s * q, 15, z, P['trim']) if g.get(C + s * q, 15, z) is None or q == 0 or q == 1 else None
    for q in (-1, 0, 1):                                               # no one falls between them from above
        g.set(C + q, 16, Z + 5, P['stonewall'])
    for q in (-1, 0, 1):                                               # the way in between them, to the hall
        for z in range(Z + 7, Z + 20):
            for y in (1, 2, 3):
                g.set(C + q, y, z, AIR)
            g.set(C + q, 0, z, P['trim'])
        for z in range(Z + 10, Z + 15):
            g.set(C + q, 4, z, P['trim'])
    for z in (Z + 10, Z + 13):
        g.set(C, 3, z, lantern(P['lamp'], True))
    for y in range(16, 21):                                            # the temple on the top
        for x in range(C - 4, C + 5):
            for z in range(Z - 4, Z + 5):
                m = max(abs(x - C), abs(z - Z))
                if m == 4 and (x - C) % 4 == 0 and (z - Z) % 4 == 0 or m == 4 and abs(x - C) == 4 and abs(z - Z) == 4:
                    g.set(x, y, z, P['post'])
                elif m == 4 and z == Z - 4:
                    g.set(x, y, z, M(g, P['base']))
                else:
                    g.set(x, y, z, AIR)
    for n in range(5):
        for x in range(C - 5 + n, C + 6 - n):
            for z in range(Z - 5 + n, Z + 6 - n):
                if max(abs(x - C), abs(z - Z)) == 5 - n or n == 4:
                    f = OPP[('east' if x > C else 'west') if abs(x - C) >= abs(z - Z) else ('south' if z > Z else 'north')]
                    g.set(x, 21 + n, z, stair(P['roofst'], f) if n < 4 else P['roof'])
                elif n == 0:
                    g.set(x, 21, z, AIR)
    g.set(C, 26, Z, 'gold_block'); g.set(C, 16, Z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); g.set(C, 15, Z, 'hay_block[axis=y]')
    for x in range(C - 9, C + 10):                                     # the hall
        for z in range(Z - 9, Z + 10):
            g.set(x, 0, z, P['floor'] if abs(x - C) > 1 else 'green_concrete')
            if g.empty(x, 9, z):
                g.set(x, 9, z, P['trim'])
    for s in (-1, 1):
        for z in (Z - 6, Z - 1, Z + 4):
            K.pier(g, C + s * 5, z, 1, 8, P['base'], P['trim'])
            g.set(C + s * 5 - s * 2, 4, z, lantern(P['lamp'])) if False else g.set(C + s * 3, 8, z, lantern(P['lamp'], True)); g.set(C + s * 8, 8, z, lantern(P['lamp'], True)) if g.empty(C + s * 8, 8, z) else None
        p.chest(C + s * 7, 1, Z - 8, 'south'); p.bed(C + s * 7, 1, Z + 1, 'north'); g.set(C + s * 7, 1, Z + 6, 'smithing_table')
        for y in range(3, 8):
            g.set(C + s * 3, y, Z - 8, P['banner'])
    throne(p, C, 1, Z - 8)
    return p


def hip(p, x0, x1, z0, z1, y, out=2):
    """A roof that falls to all four sides from a ridge along x, its eaves turned up at the corners, small beasts along the ridge's ends."""
    g, P = p.g, p.P
    x0 -= out; x1 += out; z0 -= out; z1 += out; n = 0
    while z0 + n <= z1 - n:
        a, b, c, d = x0 + n, x1 - n, z0 + n, z1 - n
        for x in range(a, b + 1):
            for z in range(c, d + 1):
                if not (x in (a, b) or z in (c, d)):
                    if n and g.get(x, y + n, z) is None:
                        pass
                    g.set(x, y + n, z, AIR) if n else None
                    continue
                if c == d:
                    g.set(x, y + n, z, P['roof'])
                elif z in (c, d) and not (x in (a, b)):
                    g.set(x, y + n, z, stair(P['roofst'], 'south' if z == c else 'north'))
                elif x in (a, b) and z not in (c, d):
                    g.set(x, y + n, z, stair(P['roofst'], 'east' if x == a else 'west'))
                else:
                    g.set(x, y + n, z, P['roof'])
        n += 1
    top = y + n
    for x in range(x0 + n, x1 - n + 1):
        g.set(x, top, (z0 + z1) // 2, P['roofslab'] + '[type=bottom,waterlogged=false]')
    for x in (x0 + n - 1, x1 - n + 1):
        g.set(x, top, (z0 + z1) // 2, 'gold_block')
    for x in (x0, x1):
        for z in (z0, z1):
            g.set(x, y + 1, z, P['roofslab'] + '[type=bottom,waterlogged=false]'); g.set(x + (1 if x == x0 else -1), y - 1, z + (1 if z == z0 else -1), lantern(P['lamp'], True))
    return top


def kara(P):
    """The castle of the country of Hua: the great hall under two roofs on three white terraces, a stair with a carved way up the middle, two corner towers, a pair of lions."""
    p = Plan('keep', P); g = p.g; C = 27; white = ('smooth_quartz', 'quartz_bricks', 'smooth_quartz', 'polished_diorite')
    for x in range(C - 15, C + 16):
        for z in range(5, 43):
            g.set(x, 0, z, 'stone_bricks' if (x + z) % 4 else 'polished_andesite')
    for n, (h, za, zb) in enumerate(((14, 6, 32), (13, 7, 30), (12, 8, 28))):   # the terraces, their balustrades
        y = 1 + n * 2
        for x in range(C - h, C + h + 1):
            for z in range(za, zb + 1):
                ed = x in (C - h, C + h) or z in (za, zb)
                for q in (0, 1):
                    g.set(x, y + q, z, M(g, white) if ed or q == 1 or max(abs(x - C) - (h - 3), za + 2 - z, z - zb + 2) >= 0 else AIR if n == 9 else M(g, ('stone', 'stone', 'cobblestone')))
                if ed:
                    g.set(x, y + 2, z, 'quartz_pillar[axis=y]' if (x - C) % 4 == 0 and z in (za, zb) or (z - za) % 4 == 0 and x in (C - h, C + h) else 'diorite_wall')
    for i in range(6):                                                 # the stair: two flights and the carved way between
        for z0 in (34 - i,):
            for q in range(-5, 6):
                for y in range(1, i + 1):
                    g.set(C + q, y, z0, M(g, white))
                g.set(C + q, i + 1, z0, 'chiseled_quartz_block' if abs(q) < 2 and i < 6 else stair('quartz_stairs', 'north') if abs(q) < 5 else 'smooth_quartz')
                for y in range(i + 2, i + 6):
                    g.set(C + q, y, z0, AIR if abs(q) < 5 else 'diorite_wall' if y == i + 2 else AIR)
    for q in range(-4, 5):                                             # the ways through the balustrades
        for z in (28, 30, 32):
            for y in range(3, 10):
                if z == 28 and y > 6 or z == 30 and y > 4 and y > 6 or z == 32 and y > 6:
                    g.set(C + q, y, z, AIR)
        for y in (7, 8, 9):
            g.set(C + q, y, 28, AIR); g.set(C + q, y, 29, AIR)
    # the great hall
    room(p, C - 10, C + 10, 6, 13, 10, 24, P['wall'], P['post'], 4, windows=4, lit=False)
    for x in range(C - 10, C + 11):
        for z in range(10, 25):
            if x in (C - 10, C + 10) or z in (10, 24):
                g.set(x, 7, z, P['trim'] if (x - C + 10) % 4 and z in (10, 24) or z not in (10, 24) else P['post']); g.set(x, 12, z, 'cyan_terracotta'); g.set(x, 13, z, 'lime_terracotta' if (x + z) % 2 else 'cyan_terracotta')
    for x in range(C - 12, C + 13, 4):                                 # the veranda's columns
        for z in (8, 26):
            for y in range(7, 13):
                g.set(x, y, z, P['post'])
            g.set(x, 13, z, 'cyan_terracotta')
    for z in range(8, 27, 6):
        for x in (C - 12, C + 12):
            for y in range(7, 13):
                g.set(x, y, z, P['post'])
            g.set(x, 13, z, 'cyan_terracotta')
    for x in range(C - 10, C + 11):
        for z in range(10, 25):
            g.set(x, 14, z, P['roof'] if x in (C - 10, C + 10) or z in (10, 24) else P['floor'])
    skirt(p, C - 11, C + 11, 9, 25, 15, 3)
    for x in range(C - 11, C + 12):
        for z in range(9, 26):
            if x in (C - 11, C + 11) or z in (9, 25):
                g.set(x, 15, z, P['roof']); g.set(x, 14, z, P['roof'])
    room(p, C - 9, C + 9, 15, 19, 11, 23, P['wall'], P['post'], 3, windows=2)
    for x in range(C - 9, C + 10):
        for z in range(11, 24):
            if x in (C - 9, C + 9) or z in (11, 23):
                g.set(x, 19, z, 'cyan_terracotta' if (x + z) % 2 else 'lime_terracotta')
    hip(p, C - 9, C + 9, 11, 23, 20, 3)
    for q in (-2, -1, 0, 1, 2):
        for y in range(7, 12):
            g.set(C + q, y, 24, AIR if y < 11 else 'gold_block' if q == 0 else P['post'])
    for s in (-1, 1):                                                  # red columns inside, lamps, banners, coffers
        for z in (13, 17, 21):
            for y in range(7, 14):
                g.set(C + s * 5, y, z, P['post'] if y not in (7, 13) else 'gold_block')
            g.set(C + s * 8, 12, z, 'chain[axis=y,waterlogged=false]'); g.set(C + s * 8, 11, z, lantern(P['lamp'], True)); g.set(C + s * 2, 13, z, lantern(P['lamp'], True))
        for y in range(8, 13):
            g.set(C + s * 3, y, 11, P['banner'])
        p.chest(C + s * 8, 7, 11, 'south'); p.chest(C + s * 7, 7, 11, 'south'); g.set(C + s * 9, 7, 22, 'smithing_table'); g.set(C + s * 9, 7, 21, 'decorated_pot[cracked=false,facing=north,waterlogged=false]', {'id': 'minecraft:decorated_pot'})
    for z in range(13, 25):
        for q in (-1, 0, 1):
            g.set(C + q, 6, z, 'red_concrete' if q else 'yellow_concrete')
    throne(p, C, 7, 11, 'gold_block', 'mangrove_stairs')
    for y in range(7, 16):                                             # up to the upper storey
        g.set(C + 8, y, 22, P['post']) if False else g.set(C + 9, y, 14, P['post']); g.set(C + 8, y, 14, S('ladder', facing='west', waterlogged='false'))
    quarters(p, C - 3, 16, 12)
    for s in (-1, 1):                                                  # the corner towers before the hall
        cx, z = C + s * 12, 37
        for y in range(1, 9):
            for x in range(cx - 3, cx + 4):
                for zz in range(z - 3, z + 4):
                    m = max(abs(x - cx), abs(zz - z))
                    if m == 3:
                        g.set(x, y, zz, M(g, white) if y < 3 else 'cyan_terracotta' if y == 8 else P['post'] if abs(x - cx) == 3 and abs(zz - z) == 3 else P['glass'] if y in (5, 6) and 0 in (x - cx, zz - z) else P['wall'])
                    else:
                        g.set(x, y, zz, AIR if y < 8 else P['floor'])
        for y in range(1, 9):
            g.set(cx, y, z - 2, S('ladder', facing='south', waterlogged='false'))
        for y in (1, 2):
            g.set(cx - s * 3, y, z, AIR)
        room(p, cx - 2, cx + 2, 8, 12, z - 2, z + 2, P['wall'], P['post'], 2, windows=2)
        g.set(cx, 8, z - 1, AIR) if False else g.set(cx, 8, z - 1, S('ladder', facing='south', waterlogged='false')) if False else None
        skirt(p, cx - 2, cx + 2, z - 2, z + 2, 12, 2)
        hip(p, cx - 2, cx + 2, z - 2, z + 2, 13, 1)
        lx = C + s * 7                                                 # a lion
        g.set(lx, 1, 37, 'quartz_bricks'); g.set(lx, 2, 37, 'chiseled_quartz_block'); g.set(lx, 2, 36, 'smooth_quartz'); g.set(lx, 3, 37, 'smooth_quartz'); g.set(lx, 1, 36, 'quartz_bricks'); g.set(lx, 4, 37, stair('quartz_stairs', 'north'))
    g.set(C, 1, 39, 'cauldron'); g.set(C, 0, 39, 'gold_block')
    return p


CASTLES = {'folk_kara': kara, 'folk_wa': tenshu, 'folk_sand': palace, 'folk_terra': palace, 'folk_snow': hall3, 'folk_jungle': pyramid, 'dark_ash': G.keep, 'dark_ice': G.keep}
LANDS = (WA, KARA, SAND, TERRA, SNOW, JUNGLE, ASH, ICE)


def plans(P):
    dark = P.get('dark', False)
    return [G.square(P)] + ([G.tent(P), G.home(P, 2), G.home(P, 3), G.pen(P)] if dark else [G.home(P, 1), G.home(P, 2), G.home(P, 3), G.field(P)]) + \
        [G.store(P), G.forge(P), G.tower(P), G.tavern(P), G.barracks(P), G.gate(P), G.bastion(P), CASTLES[P['dir']](P)]


if __name__ == '__main__':
    out = sys.argv[1]
    for P in LANDS:
        for p in plans(P):
            print(P['dir'], p.n, *p.save(out))
