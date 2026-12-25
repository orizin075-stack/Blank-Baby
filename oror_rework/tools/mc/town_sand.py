"""town_sand.py (r114): the Sands' town, after Yazd and Ghardaïa: houses of clay that lean a little inwards, shut to the street and open to a court; wind towers (بادگیر) that fetch the air down, domes, stairs up to roofs where people sleep, cloth over
the lanes; blue tiles only on what belongs to all of them."""
from townkit import *  # noqa: F401,F403


def H(nm, P, seed, **k):
    P = dict(P); P.update(bush=None, weed='dead_bush', bloom=('dead_bush',), yard='sand', pile='stripped_jungle_log', log='stripped_jungle_log'); P.update(k)
    return House(nm, P, seed, wall=('smooth_sandstone smooth_sandstone sandstone cut_sandstone sandstone stripped_oak_wood packed_mud', dict(base=.24, cloud=.85, foot=6, eave=.3, scale=5)), base=('sandstone stripped_oak_wood packed_mud mud_bricks packed_mud', dict(base=.4, cloud=.8, foot=4)),
                 trim=('smooth_quartz smooth_sandstone smooth_sandstone', dict(base=.3, cloud=.5, foot=0)), roof=('smooth_sandstone cut_sandstone', dict(foot=0)), tile=('prismarine_bricks warped_planks prismarine_bricks', dict(base=.4, cloud=.9, foot=0, scale=3)), blue=('lapis_block blue_concrete', dict(foot=0)),
                 ridge=('smooth_sandstone', dict(foot=0)), floor=('terracotta', dict(foot=0)), glass=('orange_stained_glass_pane', dict()), flue=('mud_bricks', dict()), pave=('smooth_sandstone cut_sandstone sandstone', dict(base=.3, cloud=.9, foot=0, scale=4)))


def clay(k, x0, z0, x1, z1, y0, h, role='wall', lean=True, beams=True, wall=True, win=(), floor=True, parapet=1, round_=True):
    """A cube of clay: its foot spreads, its beams' ends stand out under the roof, a low wall round the roof with worn corners."""
    g = k.g; W = Mat(role)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for q in range(h + 1): g.set(x, y0 + q, z, W.b if d == 0 else '#floor' if q == 0 else W.b if q == h else AIR)
            if y0 == 0: k.floors[(x, z)] = 0
    for f, n, at in k.sides(x0, z0, x1, z1):
        if lean:
            for q in range(-1, n + 2):
                x, z = at(q, 1); g.put(x, y0, z, '#base') if y0 == 0 else None; g.put(x, y0 + 1, z, Mat('base').st(OPP[f]) if y0 == 0 else None) if y0 == 0 else None
        if beams:
            for q in range(2, n - 1, 2): x, z = at(q, 1); g.put(x, y0 + h - 1, z, k.log('z' if f in ('north', 'south') else 'x'))
        if parapet:
            for q in range(n + 1):
                x, z = at(q, 0); g.set(x, y0 + h + 1, z, W.b if q % 4 != 2 else W.sb())
                if q in (0, n) and round_: g.set(x, y0 + h + 2, z, W.sb())
    for f, u, y, *r in win:
        at = [q for q in k.sides(x0, z0, x1, z1) if q[0][0] == f][0]; at, ff = at[2], at[0]; w, t = (r + [1, 2])[:2] if r else (1, 2)
        for a in range(w):
            for v in range(t): x, z = at(u + a, 0); g.set(x, y + v, z, k.P['fence'] if t > 2 or w > 1 else '#glass')
            x, z = at(u + a, 1); g.put(x, y - 1, z, W.up(OPP[ff])); g.put(x, y + t, z, W.sb())
    return y0 + h


def windtower(k, x, z, y0, y1, r=2):
    """A wind tower: slots on its four sides between ribs, beams through it, a cap that juts out."""
    g = k.g; W = Mat('wall')
    for y in range(y0, y1 + 1):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                e = max(abs(dx), abs(dz)) == r; slot = y > y1 - 6 and y < y1 and e and (dx + r) % 2 == 1 and abs(dz) == r or y > y1 - 6 and y < y1 and e and (dz + r) % 2 == 1 and abs(dx) == r
                g.set(x + dx, y, z + dz, 'black_concrete' if slot and False else AIR if slot else W.b if e or y == y1 else AIR if y > y0 else '#floor')
                if slot: g.set(x + dx * (r - 1) // r if abs(dx) == r else x + dx, y, z + dz * (r - 1) // r if abs(dz) == r else z + dz, 'brown_concrete')
    for f, n, at in k.sides(x - r, z - r, x + r, z + r):
        for q in range(-1, n + 2): a, b = at(q, 1); g.set(a, y1, b, W.up(OPP[f])); g.set(a, y1 - 6, b, W.up(OPP[f])) if 0 <= q <= n else None
        a, b = at(1, 1); g.put(a, y1 - 3, b, k.log('z' if f in ('north', 'south') else 'x')); a, b = at(n - 1, 1); g.put(a, y1 - 3, b, k.log('z' if f in ('north', 'south') else 'x'))
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1): g.set(x + dx, y1 + 1, z + dz, W.sb())


def dome(k, x, z, r, y, role='wall', h=None):
    """A round dome, smooth (half blocks), a point on it."""
    h = h or r * 1.15 + .5; H = {}
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d = math.hypot(dx, dz)
            if d <= r + .35: H[(x + dx, z + dz)] = 1 + round(2 * h * max(0, 1 - (d / (r + .75)) ** 2.3) ** .55) / 2
    for (a, b) in H: k.g.set(a, y, b, Mat(role).b)
    k.field(H, role, y); t = y + math.ceil(H[(x, z)]); k.g.set(x, t, z, '#trim|sb|bottom' if role != 'tile' else 'gold_block'); k.g.set(x, t + 1, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]') if role == 'tile' else None
    return t


def iwan(k, x, z, w, h, y=0, deep=3, tile=True, open_=True):
    """A great pointed niche, its frame laid with tiles."""
    g = k.g
    for q in range(-w - 2, w + 3):
        for v in range(0, h + 4):
            fr = abs(q) == w + 2 or v >= h + 2; g.set(x + q, y + v, z, ('#blue' if (v + q) % 5 == 0 else '#tile') if fr and tile and v > 0 else '#wall'); 
    for q in range(-w - 2, w + 3): g.set(x + q, y + h + 4, z, '#trim|sb|bottom' if q % 2 else '#trim')
    for q in range(-w, w + 1):
        c = int(round(h - (abs(q) / (w + .5)) ** 1.5 * (w + 1) * .9))
        for v in range(1, c + 1):
            for o in range(deep): g.set(x + q, y + v, z - o, AIR)
        if c + 1 < h + 2: g.set(x + q, y + c + 1, z, '#trim')


def cloth(k, x0, x1, z0, z1, y, cols):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): k.g.put(x, y - (1 if min(x - x0, x1 - x) > (x1 - x0) / 2 - 1.5 else 0), z, cols[(x + z) % len(cols)])


def home_1(P):
    k = H('home_1', P, 41); g = k.g
    t = clay(k, 24, 15, 35, 24, 0, 5, win=[('s', 8, 3), ('w', 4, 3), ('e', 4, 3)]); clay(k, 28, 15, 35, 21, 5, 5, lean=False, win=[('w', 3, 8), ('s', 3, 8, 2, 1), ('e', 3, 8)])
    dome(k, 32, 18, 2, 11) if False else None; windtower(k, 25, 17, 6, 14, 1) if False else None; dome(k, 31, 18, 3, 10)
    k.door(27, 1, 24, 'south', False); [g.set(27 + q, y, 24, k.log()) for q in (-1, 1) for y in (1, 2, 3)]; g.set(27, 3, 24, k.log('x')); g.set(27, 0, 25, '#base'); g.set(27, 1, 25, AIR); k.start = (27, 1, 23)
    k.stairs(33, 17, 0, 5, 'north') if False else k.stairs(30, 16, 0, 5, 'east'); [g.set(28, y, 19, AIR) for y in (6, 7)]
    for x in range(24, 28): g.set(x, 9, 22, k.log('x')); [g.set(x, 9, z, k.log('x')) for z in (18, 20)]                    # a pergola on the roof
    for z in range(17, 24): g.set(24, 9, z, k.log('z')) if z != 23 else None
    for z in (17, 22): [g.set(24, y, z, k.P['fence']) for y in (7, 8)]
    cloth(k, 24, 27, 18, 21, 10, ('orange_wool', 'white_wool')); k.pavement(22, 25, 38, 30); k.tree(35, 29, 0, 'palm', 6, 3); k.awning(29, 34, 25, 4, 2, ('orange_wool', 'white_wool')); k.barrels(30, 26, n=2)
    for x, z in ((24, 27), (25, 28)): g.put(x, 1, z, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 42); g = k.g                                     # three floors, a wind tower, a room over the lane
    clay(k, 22, 13, 33, 26, 0, 5, win=[('w', 4, 3), ('w', 9, 3), ('s', 2, 3), ('s', 8, 3)]); clay(k, 22, 13, 33, 24, 5, 5, lean=False, win=[('w', 3, 8), ('w', 8, 8), ('s', 2, 7, 3, 3), ('s', 7, 7, 3, 3), ('n', 5, 8)]); clay(k, 22, 13, 29, 20, 10, 4, lean=False, win=[('w', 3, 12), ('s', 3, 12), ('n', 3, 12)])
    windtower(k, 32, 15, 11, 22, 2)
    for x in range(23, 33): g.set(x, 6, 25, k.log('x')) if False else None
    for a, b in ((24, 26), (29, 31)):                                   # two boxes of lattice stand out over the street
        for x in range(a - 1, b + 2):
            for y in range(6, 10): g.set(x, y, 25, k.P['fence'] if y in (7, 8) else k.P['plank']) if not g.get(x, y, 25) or True else None
            g.set(x, 10, 25, k.wsb('bottom')); g.set(x, 5, 26, k.wst('north', 'top')) if g.empty(x, 5, 26) else None
    k.door(27, 1, 26, 'south', False, True); 
    for q in (-1, 2): [g.set(27 + q, y, 26, k.log()) for y in (1, 2, 3)]
    for q in (0, 1): g.set(27 + q, 3, 26, k.log('x')); g.set(27 + q, 1, 27, AIR); g.set(27 + q, 0, 27, '#base')
    k.start = (27, 1, 25); k.stairs(24, 14, 0, 5, 'east'); k.stairs(28, 16, 5, 10, 'west'); [g.set(30, y, 18, AIR) for y in (11, 12)] if False else None; [g.set(26, y, 20, AIR) for y in (11, 12)]
    clay(k, 34, 15, 39, 25, 5, 4, lean=False, win=[('s', 2, 7), ('e', 5, 7)])                                             # over the lane, on an arch
    for z in range(15, 26):
        for x in (39,): [g.set(x, y, z, '#wall') for y in range(0, 5)]
    for x in range(34, 39):
        for z in range(15, 26): g.set(x, 0, z, '#pave'); g.set(x, 5, z, '#wall') if False else None
        d = min(x - 34, 38 - x); [g.set(x, y, 25, '#wall') for y in range(5 - (2 - d if d < 2 else 0), 5)]
    [g.set(33 + q, y, 19, AIR) for q in (0, 1) for y in (6, 7)]
    k.pavement(20, 27, 41, 32); k.awning(22, 25, 27, 4, 2, ('red_wool', 'white_wool')); k.barrels(37, 29, n=3); g.put(23, 1, 28, k.wsb('top')); g.put(23, 2, 28, 'potted_cactus'); k.lamp(31, 31, 0); k.tree(39, 30, 0, 'palm', 7, 3); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 43); g = k.g                                     # round a court with a pool and palms: an iwan at its back, two wind towers
    clay(k, 18, 10, 42, 33, 0, 6, beams=True, win=[('w', 5, 3), ('w', 17, 3), ('e', 5, 3), ('e', 17, 3), ('s', 4, 3), ('s', 19, 3)])
    for x in range(24, 37):
        for z in range(17, 28):
            for y in range(1, 9): g.set(x, y, z, AIR)
            e = x in (24, 36) or z in (17, 27); g.set(x, 0, z, '#pave')
    for f, n, at in k.sides(23, 16, 37, 28):                            # its walls, with blind arches
        inn = OPP[f]
        for q in range(n + 1):
            x, z = at(q, 0); m = (q - 1) % 4; [g.set(x, y, z, '#wall') for y in range(1, 7)]; g.set(x, 7, z, '#trim|sb|bottom')
            if m and 1 < q < n - 1 and f != 'north': [g.set(x, y, z, '#glass' if m == 2 and y < 4 else AIR if m == 2 else '#wall') for y in (2, 3)]
    iwan(k, 30, 16, 3, 7, 0, 4)
    for x in range(27, 34): [g.set(x, 0, z, '#floor') for z in range(12, 17)]
    for x in range(29, 32):
        for z in range(19, 26): e = x in (28, 32) or z in (19, 25); g.set(x, 0, z, 'water[level=0]' if not e else '#tile')
    for x, z in ((26, 19), (34, 19), (26, 25), (34, 25)): g.set(x, 0, z, 'grass_block[snowy=false]'); k.tree(x, z, 0, 'palm', 7, 2)
    windtower(k, 21, 13, 7, 17, 2); windtower(k, 39, 13, 7, 15, 2); dome(k, 30, 12, 3, 7) if False else None; dome(k, 21, 24, 2, 7); dome(k, 39, 24, 2, 7)
    for z in range(28, 34):                                             # the way in
        for x in (29, 30, 31): [g.set(x, y, z, AIR) for y in (1, 2, 3)]; g.set(x, 0, z, '#floor')
    iwan(k, 30, 34, 2, 5, 0, 1); [g.set(30 + q, y, 33, AIR) for q in (-1, 0, 1) for y in (1, 2, 3)]; k.start = (30, 1, 30)
    for x in (24, 36): [g.set(x + s, y, 22, AIR) for s in (-1, 1) for y in (1, 2)]
    for x in (23, 37): [g.set(x, y, z, AIR if z == 22 else '#wall') for z in (21, 22, 23) for y in (1, 2)]; g.set(x, 0, 22, '#floor')
    k.stairs(19, 26, 0, 6, 'north'); k.pavement(18, 35, 42, 37); g.set(27, 1, 35, '#trim'); g.set(27, 2, 35, lantern()); g.set(33, 1, 35, '#trim'); g.set(33, 2, 35, lantern()); return k, k.furnish()


def store(P):
    k = H('store', P, 44); g = k.g                                      # the caravans' storehouse: vault by vault under one row of domes, camels' cloth before it
    clay(k, 18, 13, 42, 24, 0, 6, beams=False, win=[('n', 4, 4), ('n', 12, 4), ('n', 20, 4)]); [dome(k, x, 18, 3, 7) for x in (22, 30, 38)]
    for x in (26, 34): [g.set(x, y, z, '#wall') for z in range(14, 24) for y in range(1, 6)]; [g.set(x, y, z, AIR) for z in (18, 19) for y in (1, 2, 3)]
    for cx in (22, 30, 38):
        for q in range(-3, 4):
            c = 5 - (1 if abs(q) == 2 else 0)
            for y in range(1, 7): g.set(cx + q, y, 24, '#trim' if abs(q) == 3 or y > c else AIR)
            g.set(cx + q, 0, 24, '#pave')
    for cx in (22, 38):
        for q in range(-2, 3): [g.set(cx + q, y, 23, '#wall' if abs(q) > 1 or y > 3 else k.P['fence']) for y in range(1, 6)]
    k.start = (30, 1, 22); cloth(k, 20, 25, 25, 28, 5, ('red_wool', 'white_wool')); cloth(k, 35, 40, 25, 28, 5, ('cyan_wool', 'white_wool'))
    for x in (20, 25, 35, 40): [g.put(x, y, 28, k.P['fence']) for y in range(1, 5)]
    k.pavement(16, 25, 44, 32); k.barrels(21, 26, n=4); k.barrels(37, 26, n=3); [g.put(x, 1, 30, 'decorated_pot[cracked=false,facing=south,waterlogged=false]') for x in (27, 28, 33)]; g.put(24, 1, 30, 'hay_block[axis=x]'); g.put(25, 1, 30, 'hay_block[axis=x]'); g.put(24, 2, 30, 'yellow_carpet'); k.tree(17, 30, 0, 'palm', 7, 3); return k, k.furnish()


def forge(P):
    k = H('forge', P, 45); g = k.g                                      # the gunsmiths' bazaar: a dome with a hole over the fire, an open row of arches, a tall flue
    clay(k, 18, 12, 30, 24, 0, 7, beams=True, win=[('w', 4, 3), ('w', 8, 3), ('s', 2, 3)])
    dome(k, 24, 18, 5, 7)
    for x in range(31, 45):
        for z in range(13, 26): g.set(x, 0, z, '#pave'); g.set(x, 6, z, '#wall'); k.floors[(x, z)] = 0
        [g.set(x, y, 13, '#wall') for y in range(1, 6)]; g.set(x, 7, 25, '#wall|sb|bottom' if x % 3 else '#wall')
    k.arcade(31, 44, 25, 0, 5, 4, 'trim'); [g.set(44, y, z, '#wall') for z in range(13, 26) for y in range(1, 6) if z % 4 != 1 or y > 4 or z in (13, 25)]
    for z in (17, 18, 19): [g.set(x, y, z, AIR) for x in (30, 31) for y in (1, 2, 3)]; g.set(30, 0, z, '#floor')
    for y in range(0, 17):                                              # the flue, twisted a little
        for a in range(3):
            for b in range(3): g.set(39 + a, y, 11 + b, ('mud_bricks', 'bricks', 'mud_bricks', 'packed_mud')[(y + a * 2 + b) % 4]) if y < 14 or (a, b) != (1, 1) else None
    g.set(40, 14, 12, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x in (38, 42): g.set(x, 1, 14, 'blast_furnace[facing=south,lit=true]'); g.set(x, 2, 14, 'mud_bricks')
    for x in (39, 40, 41): g.set(x, 1, 14, 'lava_cauldron' if x == 40 else 'mud_bricks'); g.set(x, 3, 14, 'mud_bricks')
    for x, z, s in ((34, 18, 'anvil[facing=east]'), (38, 20, 'anvil[facing=north]'), (42, 18, 'smithing_table'), (35, 22, 'grindstone[face=floor,facing=south]'), (41, 22, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    [g.set(24 + q, y, 24, AIR if abs(q) < 1 else k.log()) for q in (-1, 0, 1) for y in (1, 2, 3)]; g.set(24, 3, 24, k.log('x')); g.set(23, 3, 24, k.log('x')); g.set(25, 3, 24, k.log('x')); k.door(24, 1, 24, 'south', False); g.set(24, 1, 25, AIR); g.set(24, 0, 25, '#base'); k.start = (24, 1, 22)
    k.pavement(16, 26, 46, 31); k.awning(26, 30, 25, 4, 2, ('orange_wool', 'white_wool')); k.barrels(27, 28, n=3); g.put(33, 1, 28, 'water_cauldron[level=3]'); k.lamp(20, 29, 0); [g.put(x, 1, 29, k.wsb('top')) for x in (36, 37, 38)]; g.put(37, 2, 29, 'iron_bars'); g.put(36, 2, 29, 'iron_bars')
    return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 46); g = k.g                                     # the caravanserai: arcades in two rows round a court, a tiled portal, corner turrets
    clay(k, 16, 9, 44, 31, 0, 10, beams=False, parapet=1, win=[(f, u, y) for f, us in (('w', (4, 9, 14, 19)), ('e', (4, 9, 14, 19)), ('n', (5, 11, 17, 23))) for u in us for y in (3, 8)])
    for x in range(22, 39):
        for z in range(15, 26):
            for y in range(1, 12): g.set(x, y, z, AIR)
            g.set(x, 0, z, '#pave')
    for f, n, at in k.sides(21, 14, 39, 26):                            # its walls: arches below, arches above, a gallery between
        P_ = k.posts(n, 4)
        for q in range(n + 1):
            x, z = at(q, 0); near = min(abs(q - p) for p in P_)
            for y in range(0, 12): g.set(x, y, z, '#pave' if y == 0 else '#trim' if q in P_ or y in (5, 10) else '#tile' if y in (4, 9) and near == 1 and False else Mat('trim').up(('east' if f in ('north',) else 'west') if False else f) if y in (4, 9) and near == 1 and False else AIR if y != 11 else '#trim|sb|bottom')
            if q in P_: continue
            if near == 1: g.set(x, 4, z, '#trim'); g.set(x, 9, z, '#trim')
            g.set(x, 6, z, k.P['fence'])
        for q in range(1, n):                                           # the floor of the gallery and the rooms' wall behind it
            for o in (-1, -2):
                x, z = at(q, -o) if False else at(q, 0)
    for x in range(17, 44):
        for z in range(10, 31):
            inn = 21 <= x <= 39 and 14 <= z <= 26
            if not inn: g.set(x, 5, z, '#floor')
    iwan(k, 30, 32, 3, 8, 0, 1)
    for z in range(26, 33):
        for x in (28, 29, 30, 31, 32): [g.set(x, y, z, AIR) for y in range(1, 5)]; g.set(x, 0, z, '#floor')
    for x in (26, 34): [g.set(x, y, z, '#wall') for z in range(27, 31) for y in range(1, 5)]
    for s in (-1, 1): k.tower(30 + s * 14, 31, 2, 0, 15, role='wall', trim='trim', belts=(10,), foot=.6, footh=3, head=0, win=0, floors=(), crown=False); dome(k, 30 + s * 14, 31, 2, 16, 'tile')
    k.fountain(30, 20, 0, 2); [k.tree(x, z, 0, 'palm', 7, 3) for x, z in ((25, 18), (35, 22))]; k.table(24, 23, 26, 23, 1); k.table(34, 17, 36, 17, 1)
    k.stairs(18, 12, 0, 5, 'south'); k.stairs(42, 27, 5, 10, 'north') if False else None; k.start = (30, 1, 28)
    k.pavement(16, 33, 44, 36); k.lamp(24, 35, 0); k.lamp(36, 35, 0); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 47); g = k.g                                   # a little fort of clay (قصبة): four towers that lean in, a yard, slits
    clay(k, 18, 12, 42, 21, 0, 8, win=[('n', 4, 5), ('n', 10, 5), ('n', 16, 5), ('w', 4, 5), ('e', 4, 5), ('s', 4, 6), ('s', 18, 6)]); [g.set(x, 4, z, '#floor') for x in range(19, 42) for z in range(13, 21)]
    for x, z, h in ((17, 11, 13), (43, 11, 13), (17, 22, 12), (43, 22, 12)):
        for y in range(0, h + 1):
            r = 3 - (y > 5)
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1): g.set(x + dx, y, z + dz, '#base' if y < 2 else '#wall')
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) == 2: g.set(x + dx, h + 1, z + dz, '#wall' if (dx + dz) % 2 == 0 else '#wall|sb|bottom')
                if abs(dx) == 2 and abs(dz) == 2: g.set(x + dx, h + 2, z + dz, '#wall|wl' if False else 'sandstone_wall')
        for f, (dx, dz) in DIRS.items(): [g.put(x + dx * 3 + (s if dz else 0), h - 2, z + dz * 3 + (s if dx else 0), k.log('x' if dx else 'z')) for s in (-1, 1)]; g.set(x + dx * 2, h - 4, z + dz * 2, 'black_concrete'); g.set(x + dx * 2, h - 5, z + dz * 2, 'black_concrete')
    iwan(k, 30, 22, 2, 5, 0, 2); k.start = (30, 1, 19); [g.set(30 + q, 0, z, '#floor') for q in (-1, 0, 1) for z in (21, 22)]; k.stairs(20, 13, 0, 4, 'east'); k.up(40, 14, 4, 8, 'south')
    k.pavement(14, 23, 46, 34); [(g.put(x, 1, 30, 'hay_block[axis=y]'), g.put(x, 2, 30, 'target')) for x in (18, 22)]; [(g.put(x, 1, 30, k.wsb('top')), g.put(x, 2, 30, 'iron_bars')) for x in (36, 37, 39)]
    k.lamp(26, 32, 0); k.lamp(34, 32, 0); k.banner(25, 7, 21, 'south', None, 5, 0); k.banner(35, 7, 21, 'south', None, 5, 0); k.tree(44, 30, 0, 'palm', 7, 3); return k, k.furnish()


def tower(P):
    k = H('tower', P, 48); g = k.g                                      # the tall minaret, bands of blue round it
    for y in range(0, 7):
        for x in range(24, 37):
            for z in range(18, 31):
                d = min(x - 24, 36 - x, z - 18, 30 - z); inn = d > 3; g.set(x, y, z, '#base' if y < 1 else '#wall' if d < 1 or y == 6 or not inn else AIR if y else '#floor'); k.floors[(x, z)] = 0
    k.tower(30, 24, 4, 6, 26, role='wall', trim='trim', belts=(7, 14), foot=0, head=1, headh=3, win=7, floors=(6, 12, 18), crown=False, wh=2, n=4)
    for y, r in ((11, 4), (12, 4), (18, 4), (19, 4), (24, 5)):
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = math.hypot(dx, dz)
                if r - .68 < d <= r + .32 and not g.empty(30 + dx, y, 24 + dz) and 'ladder' not in g.get(30 + dx, y, 24 + dz): g.set(30 + dx, y, 24 + dz, '#blue' if (dx + dz + y) % 3 == 0 else '#tile')
    k.merlons([(30 + dx, 24 + dz, outward(dx, dz)) for dx in range(-6, 7) for dz in range(-6, 7) if 4.32 < math.hypot(dx, dz) <= 5.32], 27, 30, 24, 'trim')
    k.tower(30, 24, 2, 26, 34, role='wall', trim='trim', belts=(4,), foot=0, head=0, win=0, floors=(), crown=False); [g.set(30 + dx * 2, y, 24 + dz * 2, AIR) for dx, dz in DIRS.values() for y in (28, 29, 32, 33)]; k.onion(30, 24, 3, 35, 6, 'tile', neck=.8)
    for x in (29, 30, 31): [g.set(x, y, z, AIR) for z in range(27, 31) for y in (1, 2, 3)]; [g.set(x, 0, z, '#floor') for z in range(27, 31)]
    iwan(k, 30, 31, 1, 4, 0, 1)
    for y in range(1, 7): 
        for x in range(28, 33):
            for z in range(22, 28): g.set(x, y, z, AIR) if y < 6 else None
    q = next((x, z) for (x, y, z), s in g.c.items() if y == 10 and 'ladder' in s); f = g.get(q[0], 10, q[1]).split('facing=')[1].split(',')[0]; dx, dz = DIRS[OPP[f]]
    for y in range(1, 8): g.set(q[0], y, q[1], S('ladder', facing=f, waterlogged='false')); g.set(q[0] + dx, y, q[1] + dz, '#wall')
    k.start = (30, 1, 28); k.pavement(22, 31, 38, 35); return k, k.furnish()


def gate(P):
    k = H('gate', P, 49); g = k.g                                       # a tiled portal between two round towers
    for x in range(21, 40):
        for z in range(19, 26):
            for y in range(0, 13): g.set(x, y, z, '#wall' if y < 12 else '#trim'); k.floors[(x, z)] = 0
        g.set(x, 13, 25, '#trim' if x % 3 else '#trim|sb|bottom'); g.set(x, 13, 19, '#trim' if x % 3 else '#trim|sb|bottom')
    iwan(k, 30, 26, 4, 9, 0, 2); 
    for z in range(17, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 7 - (abs(q) == 2))]
    for q in range(-3, 4): [g.set(30 + q, y, 24, '#trim') for y in range(1, 8) if abs(q) == 3 or y == 7 or abs(q) == 2 and y == 6]
    for q in range(-3, 4): [g.set(30 + q, y, 18, '#trim') for y in range(1, 8) if abs(q) == 3 or y == 7 or abs(q) == 2 and y == 6]
    for s in (-1, 1):
        k.tower(30 + s * 11, 23, 4, 0, 14, role='wall', trim='trim', belts=(8,), foot=1.4, footh=6, headh=4, n=5, a0=90, win=5, floors=(7,), crown=True, wh=2); dome(k, 30 + s * 11, 23, 3, 15, 'tile')
    g.set(30, 6, 22, lantern('lantern', True)); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 50); g = k.g
    k.tower(30, 24, 5, 0, 13, role='wall', trim='trim', belts=(7,), foot=2, footh=7, headh=4, n=6, win=5, floors=(6,), wh=2, door='south'); dome(k, 30, 24, 3, 14, 'tile')
    k.start = (30, 1, 26); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 41), 'oct', 'wall', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_sand': town}
