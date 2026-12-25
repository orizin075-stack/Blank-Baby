"""town_terra.py (r114): the red earth's town, after Taos, the Dogon's granaries and the great mosque of Djenné: houses of mud that step back floor by floor, a ladder to every roof, the beams' ends in rows in the walls, horns on the corners; straw
hats on the granaries; drying corn, jars, cloths in many colours."""
from townkit import *  # noqa: F401,F403


def H(nm, P, seed, **k):
    P = dict(P); P.update(bush=None, weed='dead_bush', bloom=('dead_bush',), yard=('red_sand', 'coarse_dirt', 'red_sand'), pile='stripped_acacia_log', log='stripped_acacia_log'); P.update(k)
    return House(nm, P, seed, wall=('orange_terracotta orange_terracotta terracotta packed_mud terracotta brown_terracotta', dict(base=.3, cloud=1.0, foot=6, eave=.3, scale=4.5)), pale=('smooth_sandstone cut_sandstone white_terracotta', dict(base=.4, cloud=.8, foot=3)), base=('packed_mud mud_bricks packed_mud brown_terracotta', dict(base=.45, cloud=.8, foot=3)),
                 trim=('cut_sandstone smooth_sandstone', dict(base=.4, cloud=.5, foot=0)), roof=('mud_bricks packed_mud', dict(foot=0)), straw=('hay_block bamboo_mosaic bamboo_planks', dict(foot=0, base=.6, cloud=.7)), ridge=('mud_bricks', dict(foot=0)), floor=('acacia_planks', dict(foot=0)), glass=('yellow_stained_glass_pane', dict()),
                 flue=('mud_bricks', dict()), pave=('red_sandstone packed_mud coarse_dirt red_sand', dict(base=.35, cloud=1., foot=0, scale=4)))


def mud(k, x0, z0, x1, z1, y0, h, win=(), role='wall', horns=True, para=True, vig=2):
    """A room of mud: its corners worn round, its foot spreading, beams' ends in a row, a rim about the roof that swells at the corners."""
    g = k.g; W = Mat(role)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z); cor = x in (x0, x1) and z in (z0, z1)
            for q in range(h + 1):
                if cor and q > (1 if y0 == 0 else 0) and q <= h: g.put(x, y0 + q, z, AIR); continue
                g.set(x, y0 + q, z, W.b if d == 0 or d == 1 and (x in (x0 + 1, x1 - 1) and z in (z0 + 1, z1 - 1)) else '#floor' if q == 0 else W.b if q == h else AIR)
            if y0 == 0: k.floors[(x, z)] = 0
    for f, n, at in k.sides(x0, z0, x1, z1):
        if y0 == 0:
            for q in range(0, n + 1): x, z = at(q, 1); g.put(x, 0, z, '#base'); g.put(x, 1, z, Mat('base').st(OPP[f]))
        for q in range(2, n - 1, vig): x, z = at(q, 1); g.put(x, y0 + h - 1, z, k.log('z' if f in ('north', 'south') else 'x'))
        if para:
            for q in range(1, n):
                x, z = at(q, 0); e = q in (1, n - 1); g.set(x, y0 + h + 1, z, W.b if e or q % 3 else 'mud_brick_slab[type=bottom,waterlogged=false]')
                if e and horns: g.set(x, y0 + h + 2, z, 'mud_brick_wall' if False else 'mud_brick_slab[type=bottom,waterlogged=false]')
    for f, u, y, *r in win:
        q = [q for q in k.sides(x0, z0, x1, z1) if q[0][0] == f][0]; at = q[2]
        for v in range((r or [2])[0]): x, z = at(u, 0); g.set(x, y + v, z, '#glass')
        for a in (-1, 0, 1): x, z = at(u + a, 0); g.set(x, y + (r or [2])[0], z, k.log('x' if f in 'ns' else 'z'))
        x, z = at(u, 1); g.put(x, y - 1, z, W.up(OPP[q[0]]))
    return y0 + h


def ladder(k, x, z, y0, y1, f):
    """A ladder outside, up to a roof, its poles over the edge."""
    dx, dz = DIRS[f]
    for y in range(y0, y1 + 1):
        if is_open(k.g.get(x - dx, y, z - dz)): k.g.set(x - dx, y, z - dz, '#wall')
        k.g.set(x, y, z, S('ladder', facing=f, waterlogged='false'))
    k.g.set(x - dx, y1 + 1, z - dz, AIR); k.g.set(x - dx, y1 + 2, z - dz, AIR); k.g.set(x, y1 + 1, z, AIR)


def door(k, x, z, y=1, blue=True):
    g = k.g; k.door(x, y, z, 'south', False)
    for q in (-1, 1): [g.set(x + q, y + v, z, k.log()) for v in (0, 1)]
    for q in (-1, 0, 1): g.set(x + q, y + 2, z, k.log('x'))
    g.set(x, y, z + 1, AIR); g.set(x, y + 1, z + 1, AIR); g.set(x, y - 1, z + 1, '#base'); [g.put(x + q, y + 3, z + 1, '#trim|sb|bottom') for q in (-1, 0, 1)]


def granary(k, cx, cz, h=6, r=2, legs=True):
    """A granary on stones, under a hat of straw."""
    g = k.g; y0 = 2 if legs else 0
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)): [g.set(cx + dx * (r - 1), y, cz + dz * (r - 1), 'mud_bricks') for y in range(0, y0)]
    for y in range(y0, y0 + h):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = math.hypot(dx, dz)
                if d <= r + .3: g.set(cx + dx, y, cz + dz, '#base' if y == y0 else ('#trim' if y == y0 + h - 2 and (dx + dz) % 2 == 0 else '#wall') if d > r - .8 else AIR)
    k.spire(cx, cz, r + .4, y0 + h, r * 2 + 2, 'straw', flare=1.3, tip=('mud_brick_wall',)); g.set(cx, y0 + 2, cz + r, k.tr('south', 'bottom', False)) if False else g.set(cx, y0 + 2, cz + r, 'acacia_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]'); 


def rugs(k, x0, x1, y, z, cols=('red', 'yellow', 'orange', 'cyan')):
    for i, x in enumerate(range(x0, x1 + 1)): k.g.put(x, y, z, '%s_wall_banner[facing=south]' % cols[i % len(cols)], {'id': 'minecraft:banner'})


def jars(k, *at):
    for x, z in at: k.g.put(x, 1, z, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); k.g.put(x, 0, z, '#pave')


def oven(k, x, z):
    g = k.g
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): g.set(x + dx, 0, z + dz, '#base'); g.set(x + dx, 1, z + dz, 'mud_bricks' if (dx, dz) != (0, 1) else AIR); g.set(x + dx, 2, z + dz, 'mud_bricks' if (dx, dz) == (0, 0) else 'mud_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % OPP[outward(dx, dz)])
    g.set(x, 1, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(x, 3, z, 'mud_brick_slab[type=bottom,waterlogged=false]')


def home_1(P):
    k = H('home_1', P, 51); g = k.g
    mud(k, 23, 14, 35, 24, 0, 5, [('w', 5, 3), ('e', 5, 3), ('s', 9, 3)]); mud(k, 23, 14, 30, 20, 5, 4, [('w', 3, 7), ('s', 2, 7), ('n', 3, 7)])
    door(k, 28, 24); k.start = (28, 1, 22); k.up(25, 16, 0, 5, 'south'); [g.set(28, y, 20, AIR) for y in (6, 7)]; ladder(k, 36, 21, 1, 5, 'east'); rugs(k, 32, 34, 5, 25); oven(k, 33, 28); jars(k, (25, 27), (26, 28), (24, 28)); k.pavement(22, 25, 38, 30)
    for x in (31, 34): [g.set(x, y, 22, k.P['fence']) for y in (6, 7)] if False else None
    for z in (17, 22): g.set(34, 6, z, k.P['fence']) if g.empty(34, 6, z) else None; g.set(34, 7, z, k.P['fence'])
    for x in range(31, 35): [g.set(x, 8, z, k.log('x')) for z in (17, 22)]; [g.set(x, 8, z, 'oak_leaves[distance=1,persistent=true,waterlogged=false]' if False else '#straw|sb|bottom') for z in range(18, 22)]
    g.set(31, 6, 17, k.P['fence']); g.set(31, 7, 17, k.P['fence']); g.set(31, 6, 22, k.P['fence']); g.set(31, 7, 22, k.P['fence']); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 52); g = k.g                                     # four steps, each a family's
    mud(k, 21, 12, 39, 26, 0, 5, [('w', 4, 3), ('w', 10, 3), ('e', 4, 3), ('e', 10, 3), ('s', 3, 3), ('s', 14, 3)]); mud(k, 21, 12, 36, 21, 5, 4, [('w', 4, 7), ('s', 4, 7), ('s', 12, 7), ('n', 5, 7)]); mud(k, 24, 12, 32, 18, 9, 4, [('s', 2, 11), ('w', 3, 11), ('n', 4, 11)]); mud(k, 27, 12, 31, 16, 13, 3, [('s', 2, 14, 1)])
    door(k, 29, 26); k.start = (29, 1, 24); k.up(23, 14, 0, 5, 'south'); k.up(34, 14, 5, 9, 'south'); [g.set(29, y, 21, AIR) for y in (6, 7)]; [g.set(29, y, 18, AIR) for y in (10, 11)]; [g.set(33, y, 15, AIR) for y in ()]
    [g.set(32, y, 15, AIR) for y in (10, 11)]; ladder(k, 38 + 2, 23, 1, 5, 'east'); ladder(k, 24, 22, 6, 9, 'south'); ladder(k, 27, 19, 10, 13, 'south')
    rugs(k, 32, 35, 5, 27); rugs(k, 23, 25, 9, 22) if False else None; jars(k, (24, 29), (25, 29), (36, 29)); k.pavement(20, 27, 41, 32); oven(k, 38, 30); k.stall(22, 30, 4, ('yellow_wool', 'red_wool')); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 53); g = k.g                                     # a chief's: painted white and red, two wings about a court with a round hall
    mud(k, 18, 11, 42, 20, 0, 6, [('n', 5, 3), ('n', 12, 3), ('n', 19, 3), ('s', 4, 3), ('s', 20, 3)]); mud(k, 18, 20, 25, 31, 0, 5, [('w', 5, 3), ('e', 8, 3), ('s', 3, 3)]); mud(k, 35, 20, 42, 31, 0, 5, [('e', 5, 3), ('w', 8, 3), ('s', 3, 3)]); mud(k, 24, 11, 36, 18, 6, 5, [('s', 3, 8), ('s', 9, 8), ('n', 4, 8), ('n', 8, 8)], 'pale')
    for x in range(19, 25): [g.set(x, y, 20, AIR) for y in (1, 2, 3) if x in (21, 22)]; g.set(x, 0, 20, '#floor')
    for x in range(36, 42): [g.set(x, y, 20, AIR) for y in (1, 2, 3) if x in (38, 39)]; g.set(x, 0, 20, '#floor')
    for i, x in enumerate(range(26, 35)):                               # a band of drawing under the white room
        g.set(x, 5, 20, 'red_terracotta' if i % 2 else 'white_terracotta') ; g.set(x, 4, 20, 'white_terracotta' if i % 2 else 'red_terracotta')
    door(k, 30, 20); k.start = (30, 1, 18); k.up(26, 13, 0, 6, 'south'); [g.set(30, y, 18, AIR) for y in (7, 8)]; ladder(k, 26, 27, 1, 5, 'east')
    for s in (-1, 1): [g.set(30 + s * 8, y, 11 + 0, '#wall') for y in ()]
    for x in (24, 36):                                                  # horns on the white room
        for z in (11, 18): g.set(x + (1 if x == 24 else -1), 13, z + (1 if z == 11 else -1), 'mud_brick_wall')
    k.pavement(18, 21, 42, 34); g.set(30, 0, 27, 'coarse_dirt'); k.tree(30, 27, 0, 'acacia', 6, 4); jars(k, (27, 22), (33, 22), (34, 23)); oven(k, 28, 31) if False else None; rugs(k, 19, 24, 5, 32); rugs(k, 36, 41, 5, 32); k.bench(29, 24, 'south', 3); k.well(37, 34) if False else None; return k, k.furnish()


def store(P):
    k = H('store', P, 54); g = k.g                                      # granaries on their stones about a threshing floor
    mud(k, 23, 12, 37, 20, 0, 6, [('n', 4, 3), ('n', 10, 3), ('s', 2, 3), ('s', 12, 3)]); door(k, 30, 20); k.start = (30, 1, 18)
    for x, z, h in ((20, 24, 7), (19, 17, 5), (40, 24, 7), (41, 17, 5), (25, 28, 5) if False else (20, 30, 5), (40, 30, 5)): granary(k, x, z, h)
    k.pavement(16, 21, 44, 33); [g.put(x, 1, z, 'hay_block[axis=y]') for x, z in ((26, 24), (27, 24), (26, 25))]; g.put(26, 2, 24, 'hay_block[axis=x]'); k.barrels(33, 24, n=4); jars(k, (28, 30), (29, 31), (32, 30)); rugs(k, 27, 28, 5, 21); rugs(k, 32, 33, 5, 21); return k, k.furnish()


def forge(P):
    k = H('forge', P, 55); g = k.g                                      # smelters like great jars in a row, a shop under a roof of poles
    mud(k, 17, 12, 30, 22, 0, 6, [('w', 5, 3), ('n', 4, 3), ('n', 9, 3), ('s', 3, 3)]); mud(k, 17, 12, 25, 18, 6, 4, [('s', 4, 8), ('w', 3, 8)]); door(k, 26, 22); k.start = (26, 1, 20); k.up(19, 14, 0, 6, 'south')
    for x in range(31, 45):
        for z in range(12, 26): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
        for z in range(14, 26): g.set(x, 6, z, '#straw|sb|bottom') if (x + z) % 5 else None
        for z in (14, 19, 25): g.set(x, 5, z, k.log('x'))
    for x in (33, 38, 43):
        for z in (19, 25): [g.set(x, y, z, k.log()) for y in range(1, 5)]
    for cx, h in ((33, 9), (38, 12), (43, 9)):
        for y in range(0, h + 1):
            r = 2.3 * (1 - (y / h) ** 2 * .55)
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    if d <= r + .3: g.set(cx + dx, y, 12 + dz, '#base' if y == 0 else ('red_terracotta' if y == h - 3 else '#wall') if d > r - .9 else 'magma_block' if y == 1 else AIR)
        g.set(cx, h - 2, 12, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(cx, 1, 14, 'blast_furnace[facing=south,lit=true]'); g.set(cx, 2, 14, 'mud_bricks')
    for z in (16, 17, 18): [g.set(x, y, z, AIR) for x in (30, 31) for y in (1, 2, 3)]; g.set(30, 0, z, '#floor')
    for x, z, s in ((35, 18, 'anvil[facing=east]'), (40, 21, 'anvil[facing=north]'), (36, 22, 'smithing_table'), (42, 17, 'grindstone[face=floor,facing=south]'), (34, 23, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    k.pavement(16, 23, 46, 31); jars(k, (19, 25), (20, 25)); k.barrels(29, 27, n=3); g.put(33, 1, 28, 'water_cauldron[level=3]'); k.woodpile(39, 28, 4, 'x', 2); rugs(k, 19, 22, 5, 23); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 56); g = k.g                                     # the great house: five floors in steps, roof upon roof with awnings on them
    mud(k, 16, 9, 44, 27, 0, 6, [('w', 5, 3), ('w', 12, 3), ('e', 5, 3), ('e', 12, 3), ('s', 5, 3), ('s', 9, 3), ('s', 19, 3), ('s', 23, 3)], vig=3); mud(k, 18, 9, 41, 22, 6, 5, [('s', 4, 8), ('s', 9, 8), ('s', 18, 8), ('w', 6, 8), ('e', 6, 8), ('n', 6, 8), ('n', 16, 8)]); mud(k, 21, 9, 37, 18, 11, 5, [('s', 3, 13), ('s', 13, 13), ('w', 4, 13), ('e', 4, 13)], 'pale'); mud(k, 25, 9, 34, 15, 16, 4, [('s', 4, 18), ('w', 3, 18)]); mud(k, 28, 9, 32, 13, 20, 3, [('s', 2, 21, 1)])
    for q in (0, 1): k.door(29 + q, 1, 27, 'south', False, False, main=q == 0)
    for q in (-1, 2): [g.set(29 + q, y, 27, k.log()) for y in (1, 2)]
    for q in range(-1, 3): g.set(29 + q, 3, 27, k.log('x')); g.put(29 + q, 4, 28, '#trim|sb|bottom')
    for q in (0, 1): [g.set(29 + q, y, 28, AIR) for y in (1, 2)]; g.set(29 + q, 0, 28, '#base')
    k.start = (29, 1, 25); k.stairs(19, 11, 0, 6, 'east'); k.stairs(38, 11, 6, 11, 'west'); [g.set(30, y, 22, AIR) for y in (7, 8)]; [g.set(29, y, 18, AIR) for y in (12, 13)]; [g.set(29, y, 15, AIR) for y in (17, 18)]; ladder(k, 26, 16, 12, 16, 'south'); ladder(k, 43 + 2, 20, 1, 6, 'east'); ladder(k, 36, 19, 12, 11, 'south')
    def shade(x0, x1, z0, z1, y, cols):                                 # cloth on poles, on the roofs
        for x in (x0, x1):
            for z in (z0, z1): [g.set(x, y + v, z, k.P['fence']) for v in (1, 2)]
        for x in range(x0, x1 + 1): [g.set(x, y + 3, z, cols[(x - x0) % len(cols)]) for z in range(z0, z1 + 1)]
    shade(18, 22, 23, 25, 6, ('red_wool', 'yellow_wool')); shade(37, 41, 23, 25, 6, ('orange_wool', 'white_wool')); shade(33, 36, 20, 21, 11, ('cyan_wool', 'yellow_wool')) if False else None
    k.pavement(16, 28, 45, 35); k.table(20, 31, 23, 31, 1); k.table(35, 31, 38, 31, 1); oven(k, 42, 33); jars(k, (26, 30), (33, 30), (34, 30)); k.lamp(27, 34, 0); k.lamp(32, 34, 0); rugs(k, 20, 23, 5, 28); rugs(k, 36, 39, 5, 28); k.table(24, 20, 29, 20, 1); return k, k.furnish()


def toron(k, x, z, r, h, y0=0, role='wall'):
    """A tower like Djenné's: it draws in as it goes up, poles stand out of it row over row, an egg on its point."""
    g = k.g
    for y in range(y0, y0 + h + 1):
        t = (y - y0) / h; R = r * (1 - .35 * t)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) <= R + .2 and abs(dx) + abs(dz) <= R * 1.7 + .6: g.set(x + dx, y, z + dz, ('#base' if y - y0 < 1 else '#' + role) if max(abs(dx), abs(dz)) > R - 1.2 else AIR if r > 2 else '#' + role)
        if (y - y0) % 4 == 3 and y < y0 + h - 1:
            q = int(R + .2) + 1
            for s in (-1, 1): g.put(x + s, y, z + q, k.log('z')); g.put(x + s, y, z - q, k.log('z')); g.put(x + q, y, z + s, k.log('x')); g.put(x - q, y, z + s, k.log('x'))
    t = y0 + h
    for i, (q, s) in enumerate(((1, '#' + role), (0, '#' + role), (0, 'mud_brick_wall'), (0, 'smooth_quartz'))):
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1): g.set(x + dx, t + 1 + i, z + dz, s)


def barracks(P):
    k = H('barracks', P, 57); g = k.g                                   # after Djenné: three towers before a long wall of buttresses and points
    mud(k, 17, 12, 43, 22, 0, 8, [('n', 5, 5), ('n', 13, 5), ('n', 21, 5), ('w', 5, 5), ('e', 5, 5)], horns=False); [g.set(x, 4, z, '#floor') for x in range(18, 43) for z in range(13, 22) if (x in (18, 42)) + (z in (13, 21)) < 2]
    for x in range(18, 43, 3):                                          # buttresses that end in points
        for z, dz in ((22, 1), (12, -1)):
            if abs(x - 30) < 2 and z == 22: continue
            for y in range(0, 11): g.set(x, y, z + dz, '#wall' if y else '#base')
            g.set(x, 11, z + dz, 'mud_brick_wall'); g.set(x, 9, z, '#wall'); g.set(x, 10, z, '#wall')
    for x, h in ((21, 13), (39, 13)): toron(k, x, 24, 2, h)
    toron(k, 30, 24, 3, 17)
    for z in range(20, 29):
        for q in (-1, 0, 1): [g.set(30 + q, y, z, AIR) for y in (1, 2, 3)]; g.set(30 + q, 0, z, '#floor')
    for q in (-2, 2): [g.set(30 + q, y, 27, '#trim') for y in range(1, 4)]
    for q in range(-2, 3): g.set(30 + q, 4, 27, '#trim')
    k.start = (30, 1, 19); k.stairs(20, 14, 0, 4, 'east'); k.up(41, 14, 4, 8, 'south'); k.pavement(15, 23, 45, 35)
    [(g.put(x, 1, 32, 'hay_block[axis=y]'), g.put(x, 2, 32, 'target')) for x in (18, 22)]; [(g.put(x, 1, 32, k.wsb('top')), g.put(x, 2, 32, 'iron_bars')) for x in (36, 37, 39)]; k.lamp(26, 33, 0); k.lamp(34, 33, 0); rugs(k, 24, 27, 6, 23); rugs(k, 33, 36, 6, 23); return k, k.furnish()


def tower(P):
    k = H('tower', P, 58); g = k.g                                      # the watchers' tower: rock below, five rooms over one another, each a little less
    y = 0; lev = ((6, 7), (5, 6), (4, 6), (4, 5), (3, 5)); fl = []
    for i, (r, h) in enumerate(lev): fl.append(y); mud(k, 30 - r, 24 - r, 30 + r, 24 + r, y, h, [(f, r + s, y + 2) for f in 'nsew' for s in ((-2, 2) if r > 4 else (0,)) if (f, i) != ('s', 0)], 'pale' if i in (2,) else 'wall'); y += h
    fl.append(y); door(k, 30, 30); k.start = (30, 1, 28)
    for i in range(5):
        r = lev[i][0]; nr = lev[i + 1][0] if i < 4 else 3; x = 30 - min(r, nr) + 1 + (0 if i % 2 == 0 else 1); z = 24 - min(r, nr) + 1; f = 'south'
        k.up(30 + (1 if i % 2 else -1), 24 - min(r, nr) + 1, fl[i], fl[i + 1], 'south')
    for s in (-1, 1):                                                   # a beacon under a hat of straw on top
        for t in (-1, 1): [g.set(30 + 2 * s, y + v, 24 + 2 * t, k.log()) for v in (1, 2, 3)]
    k.spire(30, 24, 3, y + 4, 6, 'straw', shape='sq', flare=1.2, tip=('mud_brick_wall', 'smooth_quartz')); g.set(30, y + 1, 24, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); [g.set(30, v, 24, AIR) for v in range(y + 2, y + 4)]
    k.pavement(22, 31, 38, 34); jars(k, (26, 32), (34, 32)); return k, k.furnish()


def gate(P):
    k = H('gate', P, 59); g = k.g                                       # two of the pole-studded towers, a wall between with a painted band
    for x in range(22, 39):
        for z in range(18, 27): [g.set(x, y, z, '#wall' if y else '#base') for y in range(0, 12)]; k.floors[(x, z)] = 0
        for z in (18, 26): g.set(x, 12, z, '#wall' if x % 2 else 'mud_brick_wall')
        g.set(x, 9, 27, 'red_terracotta' if x % 2 else 'white_terracotta'); g.set(x, 10, 27, 'white_terracotta' if x % 2 else 'red_terracotta'); g.set(x, 11, 27, '#trim|sb|bottom')
    for s in (-1, 1): toron(k, 30 + s * 10, 23, 5, 18); 
    for z in range(16, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 7 - (abs(q) == 2))]
    for z, o in ((27, 0), (17, 0)):
        for q in range(-3, 4): [g.set(30 + q, y, z, '#trim') for y in range(1, 8) if abs(q) == 3 or y == 7 or abs(q) == 2 and y == 6]
    for z in range(18, 27, 2): [g.set(30 + q, 7, z, k.log('x')) for q in range(-2, 3)]
    g.set(30, 6, 22, lantern('lantern', True)); rugs(k, 24, 25, 7, 27); rugs(k, 35, 36, 7, 27); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 60); g = k.g
    mud(k, 24, 18, 36, 30, 0, 7, [('n', 6, 4), ('w', 6, 4), ('e', 6, 4)]); mud(k, 26, 20, 34, 28, 7, 6, [(f, 4, 9) for f in 'nsew']); door(k, 30, 30); k.start = (30, 1, 28); k.up(28, 21, 0, 7, 'south'); k.up(31, 21, 7, 13, 'south')
    for s in (-1, 1):
        for t in (-1, 1): [g.set(30 + 3 * s, 14 + v, 24 + 3 * t, k.log()) for v in (0, 1, 2)]
    k.spire(30, 24, 4, 17, 6, 'straw', shape='sq', flare=1.2, tip=('mud_brick_wall',)); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 51), 'oct', 'wall', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_terra': town}
