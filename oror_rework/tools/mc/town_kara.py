"""town_kara.py (r114): Hua's town, after the white villages of Huizhou (马头墙, 天井), the tea-houses of Jiangnan and the drum towers: whitewashed walls that step up over grey tiles, a court open to the rain in the middle of each house; red
pillars and golden roofs only where the emperor's servants are."""
from townkit import *  # noqa: F401,F403

RD = 'stripped_mangrove_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(st='mangrove_stairs', slab='mangrove_slab', plank='mangrove_planks', flowers=('red_tulip', 'pink_tulip', 'bamboo', 'orange_tulip'), bush=None, weed='fern', bloom=('peony[half=lower]',) if False else ('pink_tulip', 'red_tulip', 'fern'), yard='grass_block[snowy=false]', pile='mangrove_log'); P.update(k)
    return House(nm, P, seed, fine='wall red', work='bracket frieze blind', bracket='beam', frame='beam', niche=('warped_fence', None), frieze=('blue_glazed_terracotta dark_prismarine', dict(lay='two')), wall=('white_concrete', dict(near='smooth_quartz')), red=('red_concrete red_nether_bricks', dict(eave=1)),
                 base=('stone_bricks', dict()), trim=('deepslate_tiles', dict()), quartz=('smooth_quartz', dict()),
                 roof=('deepslate_tiles polished_deepslate', dict(course=3)), gold=('bamboo_mosaic bamboo_planks', dict(course=3)), green=('dark_prismarine warped_planks', dict(course=3)),
                 ridge=('polished_deepslate', dict()), gridge=('bamboo_planks', dict()), beam=('dark_prismarine prismarine_bricks', dict(lay='alt')), wood=('mangrove_planks', dict()),
                 floor=('polished_granite', dict(foot=0)), glass=('yellow_stained_glass_pane', dict()), flue=('bricks', dict()), pave=('smooth_stone polished_andesite', dict(lay='tile')))


def horse(k, x, z0, z1, y, h=5, steps=3, th=1):
    """A horse-head wall across the end of a roof that runs along x: it goes down in steps to either side, each under a coping whose ends turn up."""
    g, R = k.g, Mat('roof'); m = (z0 + z1) / 2; half = (z1 - z0) / 2
    for z in range(z0, z1 + 1):
        s = min(steps - 1, int(abs(z - m) / (half + .5) * steps)); top = y + h - s * 2
        for q in range(y, top + 1): g.set(x, q, z, '#wall')
        for d in (-1, 0, 1): g.set(x + d, top + 1, z, R.b if d == 0 else R.st('east' if d < 0 else 'west'))
        g.set(x, top + 2, z, R.sb())
        nx = min(steps - 1, int(abs(z + (1 if z > m else -1) - m) / (half + .5) * steps))
        if nx > s or z in (z0, z1): g.set(x, top + 2, z, R.b); g.set(x, top + 3, z, R.sb())


def block(k, x0, z0, x1, z1, h, win=(), y0=0, floors=(), sides='nsew'):
    """White walls on a grey foot, few and small windows."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for q in range(h + 1): g.set(x, y0 + q, z, ('#base' if q < 2 else '#wall') if d == 0 else '#floor' if q == 0 or q in floors or q == h else AIR)
            k.floors[(x, z)] = 0
    for f, u, y in win:                                                 # a window under a little hood of tiles
        at = [q for q in k.sides(x0, z0, x1, z1) if q[0][0] == f][0]; n, at = at[1], at[2]
        for w in (0, 1): x, z = at(u + w, 0); [g.set(x, y + v, z, '#glass') for v in (0, 1)]
        for w in range(-1, 3): x, z = at(u + w, 1); g.set(x, y + 2, z, Mat('roof').st(OPP[{'n': 'north', 's': 'south', 'e': 'east', 'w': 'west'}[f]])); g.put(x, y - 1, z, Mat('trim').up(OPP[{'n': 'north', 's': 'south', 'e': 'east', 'w': 'west'}[f]])) if w in (0, 1) else None


def portal(k, x, z, y=0, w=1, lamps=True):
    """A door in a white wall: a frame of carved grey stone, a hood over it with its ends turned up."""
    g, T, R = k.g, Mat('trim'), Mat('roof')
    for q in range(-w - 1, w + 2):
        for v in range(1, 6): g.set(x + q, y + v, z, T.b if abs(q) == w + 1 or v > 3 else AIR)
        g.set(x + q, y + 4, z, 'chiseled_deepslate' if q == 0 else T.b); g.set(x + q, y + 5, z, 'gold_block' if q == 0 else T.b)
    for q in range(-w - 2, w + 3):
        g.set(x + q, y + 6, z + 1, R.st('north')); g.set(x + q, y + 6, z, R.b); g.set(x + q, y + 7, z, R.sb())
        if abs(q) == w + 2: g.set(x + q, y + 7, z, R.b); g.set(x + q, y + 8, z, R.sb())
        g.put(x + q, y + 5, z + 1, T.up('north'))
    if lamps: [g.set(x + s * (w + 1), y + 4, z + 1, lantern('lantern', True)) for s in (-1, 1)]; [g.set(x + s * (w + 1), y + 3, z + 1, 'red_wool') for s in ()]
    for q in range(-w, w + 1): g.set(x + q, y, z, '#base'); g.set(x + q, y, z + 1, '#base')


def moon(k, x, z, y, r=2):
    g = k.g
    for dx in range(-r - 1, r + 2):
        for dy in range(-r - 1, r + 2):
            d = math.hypot(dx, dy)
            if d <= r + .35: g.set(x + dx, y + r + dy, z, AIR) if y + r + dy > 0 else None
            elif d <= r + 1.3 and y + r + dy > 0: g.set(x + dx, y + r + dy, z, '#trim')


def low(k, x0, z0, x1, z1, y, ax='x', ends=(False, False), role='roof', edge='deepslate_tile_stairs'): return k.saddle(x0, z0, x1, z1, y, ax, .75, 1, 0, role, flare=2, edge=edge, frame=False, window=False, ends=ends)


def pavilion(k, x0, z0, x1, z1, y, h, role='gold', over=3, rail=False, gable=None, top=None, curl=1.1, rise=.6, walls=True, bay=4, ridge='gridge', open_=()):
    """Red pillars, panels between them, brackets of blue and green, a roof that lifts its corners."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for q in range(h + 1): g.set(x, y + q, z, '#floor' if q == 0 else ('#beam' if q >= h - 1 else AIR) if d == 0 else AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = k.posts(n, bay)
        for q in range(n + 1):
            x, z = at(q, 0); post = q in P_
            for v in range(1, h - 1):
                if post: g.set(x, y + v, z, RD + '[axis=y]')
                elif walls and f[0] not in open_: g.set(x, y + v, z, '#wood' if v < 2 or v == h - 2 else '#glass')
            x, z = at(q, 1); g.put(x, y + h - 1, z, Mat('beam').up(OPP[f])) if q % 2 == 0 else None
            if rail: g.set(x, y, z, '#wood'); g.set(x, y + 1, z, 'mangrove_fence')
        if rail: x, z = at(-1, 1); g.set(x, y, z, '#wood'); g.set(x, y + 1, z, 'mangrove_fence')
        for q in P_:
            x, z = at(q, 1); g.put(x, y + h - 2, z, lantern('lantern', True)) if q in (P_[0], P_[-1]) or len(P_) < 4 else None
    return k.sweep(x0, z0, x1, z1, y + h, over, rise=rise, curl=curl, gable=gable, top=top, reach=5, ridge=ridge, role=role, fill='#red')


def home_1(P):
    k = H('home_1', P, 31); g = k.g                                     # a small white house, its two ends stepped, a walled front yard with a round gate
    block(k, 23, 14, 37, 22, 8, [('s', 2, 6), ('s', 11, 6), ('n', 3, 6), ('n', 10, 6)], floors=(4,)); low(k, 23, 14, 37, 22, 8)
    for x in (22, 38): horse(k, x, 13, 23, 0 + 1, 12, 3)
    portal(k, 30, 22, 0, 0); k.door(30, 1, 21, 'south', False) if False else k.door(30, 1, 22, 'south', False); g.set(30, 3, 22, '#trim')
    k.stairs(26, 15, 0, 4, 'east'); k.start = (30, 1, 20)
    for x in range(22, 39):
        for z in (30,):
            for y in range(1, 5): g.set(x, y, z, '#base' if y < 2 else '#wall')
            g.set(x, 5, z, Mat('roof').b); g.set(x, 5, z + 1, Mat('roof').st('north')); g.set(x, 5, z - 1, Mat('roof').st('south')); g.set(x, 6, z, Mat('roof').sb())
    for z in range(23, 31):
        for x in (22, 38): [g.set(x, y, z, '#base' if y < 2 else '#wall' if y < 5 else Mat('roof').b) for y in range(1, 6)]; g.set(x, 6, z, Mat('roof').sb())
    moon(k, 30, 30, 0, 2); k.yard(23, 23, 37, 29); k.pavement(29, 23, 31, 33); k.tree(26, 27, 0, 'cherry', 5, 3); k.barrels(35, 25, n=3); k.bush(34, 28, leaf='azalea_leaves')
    for x in (29, 30, 31): [g.set(x, y, 30, AIR) for y in (1, 2)]; g.set(x, 0, 30, '#base')
    return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 32); g = k.g                                     # the merchant's: shop to the street, a court open to the rain behind it, three wings of two floors round that
    block(k, 21, 11, 39, 28, 9, [('e', 3, 6), ('e', 12, 6), ('w', 3, 6), ('w', 12, 6), ('n', 4, 6), ('n', 13, 6)], floors=(5,))
    for x in range(27, 34):                                             # the court
        for z in range(16, 22):
            e = x in (27, 33) or z in (16, 21)
            for y in range(1, 13): g.set(x, y, z, AIR if not e or y < 5 and not (x in (27, 33) and z in (16, 21)) else ('#wood' if y in (5, 9) else RD + '[axis=y]' if x in (27, 33) and z in (16, 21) else 'mangrove_fence' if y == 6 else AIR) if y < 10 else AIR)
            g.set(x, 0, z, '#base' if e else 'water[level=0]' if (x, z) in ((30, 18), (30, 19), (29, 18), (29, 19), (31, 18), (31, 19)) else '#pave')
    low(k, 21, 22, 39, 28, 9); low(k, 21, 11, 39, 15, 9)
    for s, (a, b) in ((1, (21, 26)), (-1, (34, 39))):
        for x in range(a, b + 1):
            for z in range(15, 23): i = (x - a) if s < 0 else (b - x); h = 9.5 + i * .5; q = math.ceil(h); g.put(x, q, z, Mat('roof').b if h == int(h) else Mat('roof').sb())
    for x in (20, 40): horse(k, x, 10, 29, 1, 13, 4)
    for x in range(22, 39):                                             # the shop front, all of wood
        for y in range(1, 5): g.set(x, y, 28, RD + '[axis=y]' if x in (22, 27, 33, 38) else AIR if 28 <= x <= 32 else '#wood' if y in (1, 4) else 'mangrove_fence')
        g.set(x, 5, 28, 'warped_planks'); g.set(x, 6, 29, Mat('roof').sb()); g.set(x, 5, 30, Mat('roof').b); g.set(x, 6, 28, Mat('roof').b); g.set(x, 5, 29, Mat('roof').b)
        g.set(x, 5, 31, Mat('roof').st('north'))
    for x in range(24, 37, 3): [g.set(x + q, 8, 28, 'mangrove_fence') for q in (0, 1)]; [g.set(x + q, 7, 28, 'mangrove_fence') for q in (0, 1)]
    for x in (28, 32): g.set(x, 4, 29, lantern('lantern', True)); g.set(x, 3, 29, 'red_wool') if False else None
    k.start = (30, 1, 26); k.stairs(23, 26, 0, 5, 'east'); k.pavement(19, 29, 41, 34); k.stall(20, 31, 4, ('red_wool', 'yellow_wool')); k.barrels(37, 32, n=4)
    g.set(26, 7, 30, 'yellow_wool'); g.set(26, 6, 30, 'yellow_wool'); g.set(26, 8, 30, k.log('z')); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 33); g = k.g                                     # a scholar's garden: a hall, a covered walk, a pavilion over a pond, all within a white wall
    for x in range(17, 44):
        for z in range(9, 35): g.set(x, 0, z, 'grass_block[snowy=false]'); k.floors[(x, z)] = 0
    for (x0, z0, x1, z1) in ((17, 34, 43, 34), (17, 9, 43, 9), (17, 9, 17, 34), (43, 9, 43, 34)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                up = 5 + int(1.4 * math.sin((x + z) * .45) + .5)        # the coping goes up and down like a dragon's back
                for y in range(1, up): g.set(x, y, z, '#base' if y < 2 else '#wall')
                g.set(x, up, z, Mat('roof').b); g.set(x, up + 1, z, Mat('roof').sb())
    for x in range(21, 41, 5):                                          # windows of fretwork in it
        if abs(x - 30) > 3: [g.set(x + a, 3, 34, 'mangrove_fence') for a in (0, 1)]; [g.set(x + a, 2, 34, 'mangrove_fence') for a in (0, 1)]
    block(k, 19, 11, 41, 18, 9, [('n', 4, 6), ('n', 17, 6), ('s', 2, 6), ('s', 8, 6), ('s', 13, 6), ('s', 19, 6)], floors=(5,)); low(k, 19, 11, 41, 18, 9)
    for x in (18, 42): horse(k, x, 10, 19, 1, 13, 3)
    for x in range(26, 35):
        for y in range(1, 5): g.set(x, y, 18, RD + '[axis=y]' if x in (26, 29, 31, 34) else '#glass' if y in (2, 3) else '#wood')
    k.door(30, 1, 18, 'south', False); g.set(30, 3, 18, '#wood'); g.set(30, 4, 18, '#wood')
    for x in range(20, 41): g.set(x, 6, 19, Mat('roof').b); g.set(x, 5, 20, Mat('roof').b); g.set(x, 6, 20, Mat('roof').sb()); g.set(x, 5, 21, Mat('roof').st('north')); g.set(x, 0, 19, '#base'); g.set(x, 0, 20, '#base')
    for x in (20, 25, 35, 40): [g.set(x, y, 20, RD + '[axis=y]') for y in range(1, 5)]; g.set(x, 4, 21, lantern('lantern', True))
    portal(k, 30, 34, 0, 1); k.stairs(21, 13, 0, 5, 'east'); k.start = (30, 1, 16)
    for dx in range(-8, 9):                                             # the pond and the pavilion in it
        for dz in range(-5, 6):
            d = (dx / 7.) ** 2 + (dz / 4.4) ** 2 + .16 * math.sin(dx * 1.1 + dz); x, z = 36 - 1 + dx, 27 + dz
            if x > 42 or x < 32 or z > 33: continue
            if d < .9: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, 'lily_pad') if (dx * 5 + dz * 3) % 7 == 0 else None
            elif d < 1.2: g.set(x, 0, z, ('mossy_cobblestone', 'stone', 'andesite')[(dx * 3 + dz) % 3]); g.put(x, 1, z, 'mossy_cobblestone_slab[type=bottom,waterlogged=false]') if (dx + dz) % 3 == 0 else None
    for x in range(36, 41):
        for z in range(25, 30): g.set(x, 1, z, '#wood'); g.set(x, 0, z, '#base')
    for x in (36, 40):
        for z in (25, 29): [g.set(x, y, z, RD + '[axis=y]') for y in range(2, 6)]
    k.sweep(36, 25, 40, 29, 5, 2, rise=.8, bend=.08, curl=1.1, reach=4, ridge='ridge'); [g.set(x, 1, 27, '#wood') for x in (33, 34, 35)]
    k.pavement(29, 21, 31, 33); k.tree(22, 28, 0, 'cherry', 6, 4); k.tree(25, 24, 0, 'pine', 6, 3)
    for x, z, h in ((21, 23, 4), (22, 23, 3), (22, 24, 2), (20, 23, 2)): [g.set(x, y, z, ('stone', 'andesite', 'diorite')[(y + x) % 3]) for y in range(1, h + 1)]          # a scholar's rock
    return k, k.furnish()


def store(P):
    k = H('store', P, 34); g = k.g                                      # the granary: round bins of plaster under caps of tiles, a guarded court
    block(k, 20, 12, 40, 20, 6, [('n', 4, 4), ('n', 15, 4)]); low(k, 20, 12, 40, 20, 6)
    for x in (19, 41): horse(k, x, 11, 21, 1, 10, 3)
    portal(k, 30, 20, 0, 1); k.start = (30, 1, 17)
    for cx in (22, 38):
        for y in range(0, 7):
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    if d <= 3.4: g.set(cx + dx, y, 26 + dz, '#base' if y < 1 else '#red' if y in (2, 5) and d > 2.4 else '#wall' if d > 2.4 else '#floor' if y == 0 else 'hay_block[axis=y]' if y < 3 else AIR)
        k.spire(cx, 26, 3.2, 7, 5, 'roof', flare=1.2, tip=('gold_block',))
    k.pavement(18, 21, 42, 33); k.barrels(27, 28, n=4); k.barrels(33, 29, n=3); g.put(31, 1, 29, 'hay_block[axis=x]'); k.lamp(26, 32, 0); k.lamp(34, 32, 0); return k, k.furnish()


def forge(P):
    k = H('forge', P, 35); g = k.g                                      # the fire-arms office: a red gate-hall before a yard with the furnace towers
    block(k, 18, 12, 32, 20, 8, [('n', 3, 5), ('n', 9, 5), ('s', 2, 6), ('s', 11, 6)], floors=(4,)); low(k, 18, 12, 32, 20, 8)
    for x in (17, 33): horse(k, x, 11, 21, 1, 12, 3)
    portal(k, 25, 20, 0, 1); k.start = (25, 1, 17); k.stairs(20, 13, 0, 4, 'east')
    for x in range(34, 47):
        for z in range(12, 29): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    t = pavilion(k, 35, 14, 45, 26, 0, 6, 'green', 2, gable='x', curl=.9, walls=False, bay=5, ridge='ridge')
    for x in range(35, 46): [g.set(x, y, 14, '#wall' if y > 1 else '#base') for y in range(1, 5)]
    for cx in (37, 43):                                                 # two furnaces, bottle-shaped
        for y in range(1, 13):
            r = 2.2 - y * .12
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    if d <= r + .3: g.set(cx + dx, y, 12 + dz, ('bricks', 'granite', 'bricks')[(y + dx) % 3] if d > r - .9 else 'magma_block' if y == 1 else AIR)
        g.set(cx, 11, 12, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(cx, 1, 14, 'blast_furnace[facing=south,lit=true]'); g.set(cx, 2, 14, 'chiseled_deepslate')
    for x, z, s in ((38, 19, 'anvil[facing=east]'), (42, 21, 'anvil[facing=north]'), (40, 16, 'smithing_table'), (44, 18, 'grindstone[face=floor,facing=south]'), (36, 22, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for z in (16, 17, 18): [g.set(x, y, z, AIR) for x in (32, 33, 34, 35) for y in (1, 2, 3)]; [g.set(x, 0, z, '#floor') for x in (32, 33)]
    k.pavement(16, 21, 47, 32); g.put(33, 1, 24, 'water_cauldron[level=3]'); k.barrels(29, 24, n=4); k.lamp(21, 30, 0); k.lamp(31, 30, 0); k.woodpile(18, 24, 4, 'x', 2)
    for i, x in enumerate((36, 38, 40)): g.put(x, 1, 29, k.wsb('top')); g.put(x, 2, 29, 'iron_bars') if i % 2 == 0 else None
    return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 36); g = k.g; Q = Mat('quartz')                  # the tea-house of three floors, golden, its galleries hung with lanterns
    for x in range(16, 45):
        for z in range(9, 29): g.set(x, 0, z, '#base'); g.set(x, 1, z, '#quartz' if x in (16, 44) or z in (9, 28) else '#floor'); k.floors[(x, z)] = 0
    for f, n, at in k.sides(17, 10, 43, 27):
        for q in range(-1, n + 2): x, z = at(q, 1); g.set(x, 2, z, 'polished_diorite_slab[type=bottom,waterlogged=false]' if False else AIR)
    y = 1; dims = ((11, 7, 6), (9, 5, 5), (6, 3, 5)); fl = []
    for i, (a, b, h) in enumerate(dims):
        fl.append(y); last = i == 2; na, nb = dims[i + 1][:2] if not last else (0, 0)
        pavilion(k, 30 - a, 18 - b, 30 + a, 18 + b, y, h, 'gold', 3 if i < 2 else 3, rail=i > 0, gable='x' if last else None, top=None if last else 3 + min(a - na, b - nb) - 1, bay=4 if i < 2 else 3, rise=.55 if not last else .7); y += h + (2 if not last else 0)
    for i in range(2): (k.stairs(22, 13, fl[0], fl[1], 'east') if i == 0 else k.stairs(37, 15, fl[1], fl[2], 'west'))
    for x in range(28, 33): [g.set(x, q, 25, AIR) for q in (2, 3, 4)]; g.set(x, 1, 29, Q.st('north')); g.set(x, 0, 29, '#base')
    for s in (-1, 1):                                                   # the drum stones at the door
        g.set(30 + s * 5, 1, 30, '#quartz'); g.set(30 + s * 5, 2, 30, 'chiseled_stone_bricks'); g.set(30 + s * 5, 3, 30, 'smooth_stone_slab[type=bottom,waterlogged=false]'); g.set(30 + s * 5, 0, 30, '#base')
    k.start = (30, 2, 22); k.pavement(16, 29, 44, 35); k.table(24, 32, 27, 32, 1); k.table(34, 32, 37, 32, 1); k.lamp(18, 33, 0); k.lamp(42, 33, 0); k.table(26, 19, 32, 19, 2); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 37); g = k.g                                   # the banner-men's hall: red walls, green tiles, the drill yard before it
    for x in range(15, 46):
        for z in range(11, 25): g.set(x, 0, z, '#base'); g.set(x, 1, z, '#quartz' if x in (15, 45) or z in (11, 24) else '#floor'); k.floors[(x, z)] = 0
    pavilion(k, 18, 13, 42, 22, 1, 6, 'green', 3, gable='x', curl=1.1, bay=4, rise=.62, ridge='ridge')
    for f, n, at in k.sides(18, 13, 42, 22, 'new'):
        for q in range(1, n): x, z = at(q, 0); [g.set(x, y, z, '#red') for y in range(2, 5)] if q not in k.posts(n, 4) else None
    for x in (29, 30, 31): [g.set(x, y, 22, AIR) for y in (2, 3, 4)]; g.set(x, 1, 25, Mat('quartz').st('north')); g.set(x, 0, 25, '#base')
    k.start = (30, 2, 20); k.pavement(15, 25, 45, 35)
    for x in (18, 42):                                                  # the banners' poles
        g.set(x, 1, 32, '#quartz'); [g.set(x, y, 32, 'mangrove_fence') for y in range(2, 11)]; g.set(x, 11, 32, 'gold_block'); [g.set(x + 1, y, 32, 'red_wool' if y % 3 else 'yellow_wool') for y in range(5, 10)]
    for x in (22, 25): g.put(x, 1, 30, 'hay_block[axis=y]'); g.put(x, 2, 30, 'target')
    for x in (34, 35, 36, 37): g.put(x, 1, 30, k.wsb('top')); g.put(x, 2, 30, 'iron_bars') if x % 2 else None
    g.set(30, 1, 33, '#quartz') if False else None; return k, k.furnish()


def tower(P):
    k = H('tower', P, 38); g = k.g                                      # the drum tower (after Xi'an's): a foot of grey brick with a way through it, sunk panels between its pilasters, battlements, two golden-roofed floors over it
    for y in range(0, 13):
        o = (12 - y) // 5
        for x in range(22 - o, 39 + o):
            for z in range(16 - o, 33 + o):
                d = min(x - 22 + o, 38 + o - x, z - 16 + o, 32 + o - z); inn = 25 <= x <= 35 and 19 <= z <= 29
                if y < 12 and inn: g.set(x, y, z, '#floor' if y in (0, 6) else AIR)
                else: g.set(x, y, z, '#base' if y < 2 else '#quartz' if y == 12 and d < 1 else '#floor' if y == 12 else '#base')
                k.floors[(x, z)] = 0
    for f, n, at in k.sides(22, 16, 38, 32):
        for q in range(-1, n + 2): x, z = at(q, 0 if 0 <= q <= n else 1); g.set(x, 13, z, '#base') if 0 <= q <= n else None; g.set(x, 14, z, '#base' if q % 4 < 2 else '#base|sb|bottom') if 0 <= q <= n else None; x, z = at(q, 1); g.put(x, 11, z, Mat('quartz').up(OPP[f]))
        for a, b in ((1, 4), (n - 4, n - 1)) + (((6, n - 6),) if f != 'south' else ()):   # the panels: a frame a block out, within it a window of lattice under a slab
            for y in range(3, 10):
                o = 1 + (12 - y) // 5
                for q in range(a - 1, b + 2):
                    if q in (a - 1, b + 1) or y in (3, 9): x, z = at(q, o); g.set(x, y, z, '#base')
                    else: x, z = at(q, o - 1); g.set(x, y, z, '#red')
    for z in range(29, 36):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 6 - (abs(q) == 2))] if z < 35 else None
    for q in range(-3, 4):
        for y in range(1, 8):
            if (abs(q) == 3 and y < 6 or y == 6 or y == 5 and abs(q) == 2) and not g.empty(30 + q, y, 32): g.set(30 + q, y, 33, '#quartz') if g.empty(30 + q, y, 33) or True else None
    for q in range(-2, 3): [g.set(30 + q, y, 33, AIR) for y in range(1, 6 - (abs(q) == 2))]
    k.door(30, 1, 30, 'south', False, False); 
    for q in (-2, -1, 1, 2): [g.set(30 + q, y, 30, '#wood') for y in range(1, 6)]
    for y in (3, 4, 5): g.set(30, y, 30, '#wood')
    pavilion(k, 25, 19, 35, 29, 12, 6, 'gold', 3, top=3, bay=5, rise=.55); pavilion(k, 27, 21, 33, 27, 20, 5, 'gold', 3, rail=True, bay=3, rise=.8)
    k.stairs(27, 20, 0, 6, 'east'); k.stairs(33, 22, 6, 12, 'west', under=True)
    top = max(q[1] for q, s in g.c.items() if q[0] == 30 and q[2] == 24 and s != AIR); [g.set(30, top + 1 + i, 24, 'gold_block') for i in (0, 1)]; g.set(30, top + 3, 24, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for x in (29, 30, 31):
        for y in (14, 15): g.set(x, y, 24, 'red_wool' if x == 30 else 'gold_block' if False else 'stripped_mangrove_log[axis=x]')          # the drum
        [g.set(x, y, 29, AIR) for y in (13, 14, 15)]
    k.start = (30, 1, 27); return k, k.furnish()


def gate(P):
    k = H('gate', P, 39); g = k.g                                       # a red block with one vaulted way, a hall in gold upon it
    for y in range(0, 10):
        for x in range(16, 45):
            for z in range(17, 28): g.set(x, y, z, '#base' if y < 2 else '#red' if y < 9 else '#quartz' if x in (16, 44) or z in (17, 27) else '#floor'); k.floors[(x, z)] = 0
    for f, n, at in k.sides(16, 17, 44, 27):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, 8, z, Mat('quartz').up(OPP[f]))
        for q in range(0, n + 1): x, z = at(q, 0); g.set(x, 10, z, '#quartz' if q % 4 < 2 else 'diorite_wall')
    for z in range(15, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 7 - (abs(q) == 2) - (abs(q) > 0 and False))]
    for z in (17, 27):
        s = 1 if z == 27 else -1
        for q in range(-3, 4):
            for y in range(1, 8):
                if abs(q) == 3 and y < 7 or y == 7 or y == 6 and abs(q) == 2: g.set(30 + q, y, z + s, '#quartz')
    pavilion(k, 21, 19, 39, 25, 9, 6, 'gold', 3, gable='x', bay=3, rise=.62, curl=1.2)
    for s in (-1, 1): g.set(30 + s * 5, 1, 30, '#quartz'); g.set(30 + s * 5, 2, 30, 'waxed_cut_copper'); g.set(30 + s * 5, 3, 30, 'waxed_cut_copper_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'); g.set(30 + s * 5, 0, 30, '#base')
    k.banner(24, 8, 27, 'south', 'yellow_wool', 6, 0); k.banner(36, 8, 27, 'south', 'yellow_wool', 6, 0); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 40); g = k.g
    for y in range(0, 10):
        for x in range(24, 37):
            for z in range(18, 31):
                inn = 27 <= x <= 33 and 21 <= z <= 27; g.set(x, y, z, ('#floor' if y == 0 else AIR) if inn and y < 9 else '#base' if y < 2 else '#red' if y < 9 else '#quartz' if x in (24, 36) or z in (18, 30) else '#floor'); k.floors[(x, z)] = 0
    for f, n, at in k.sides(24, 18, 36, 30):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, 8, z, Mat('quartz').up(OPP[f]))
        for q in range(0, n + 1): x, z = at(q, 0); g.set(x, 10, z, '#quartz' if q % 4 < 2 else 'diorite_wall')
    pavilion(k, 26, 20, 34, 28, 9, 5, 'gold', 3, top=3, bay=4, rise=.55); pavilion(k, 28, 22, 32, 26, 16, 4, 'gold', 2, bay=2, rise=.9)
    for z in range(27, 33): [g.set(30 + q, y, z, AIR) for q in (-1, 0, 1) for y in (1, 2, 3)]; [g.set(30 + q, 0, z, '#pave') for q in (-1, 0, 1)]
    k.up(28, 21, 0, 9, 'south'); k.up(29, 23, 9, 16, 'south') if False else None; [g.set(30, y, 28, AIR) for y in (10, 11, 12)]; k.start = (30, 1, 25); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 31), 'sq', 'red', 'quartz')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_kara': town}
