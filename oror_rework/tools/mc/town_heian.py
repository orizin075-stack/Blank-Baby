"""town_heian.py (r114): the court's city: along the streets the low houses the scrolls show, wicker and boards under shingles that poles and stones hold down, a shelf let down before the shop; behind walls of beaten earth a noble's mansion,
its rooms round a pond (寝殿造); storehouses of laid logs on posts (校倉); in vermilion only what is public: the gate of the city, the pagoda, the towers, the hall of feasts that spreads its wings over the water. All of it under bark."""
from townkit import *  # noqa: F401,F403
from heiankit import *  # noqa: F401,F403
import heiankit as HK

OL, OF_ = 'stripped_oak_log', 'oak_fence'
oak = lambda a='y': OL + '[axis=%s]' % a


def H(nm, P, seed, **k):
    P = dict(P); P.update(flowers=('azalea_bush', 'bamboo', 'fern', 'lily_of_the_valley'), bush=None, weed='fern', bloom=('fern', 'azalea', 'fern', 'lily_of_the_valley'), yard=('moss_block', 'gravel', 'moss_block', 'packed_mud'), pile='stripped_oak_log'); P.update(k)
    return House(nm, P, seed, fine='wall', work='bracket', bracket='beam', frame='wood', niche=('oak_fence', None), wall=('white_concrete', dict(near='smooth_quartz')), base=('polished_andesite', dict()), trim=('smooth_stone', dict()), quoin=('smooth_stone', dict()),
                 **RED, roof=('spruce_planks', dict()), ridge=('dark_oak_planks', dict()), wood=('oak_planks', dict()), boards=('oak_planks', dict()), wick=('bamboo_mosaic', dict()), floor=('birch_planks', dict(foot=0)),
                 glass=('white_stained_glass_pane', dict()), flue=('mud_bricks', dict()), pave=('packed_mud', dict()), sand=('gravel', dict()))


def noren(k, x0, x1, y, z, col):
    for x in range(x0, x1 + 1): k.g.set(x, y, z, '%s_wall_banner[facing=south]' % col, {'id': 'minecraft:banner'})


def poles(k, x0, x1, zs):
    """What holds the shingles down: a pole along the roof here and there, stones on it."""
    g = k.g
    for z in zs:
        y = max((v for (x, v, w), s in g.c.items() if x == (x0 + x1) // 2 and w == z and s != AIR), default=None)
        if y is None: continue
        for x in range(x0, x1 + 1):
            if not g.empty(x, y, z): g.set(x, y, z, oak('x') if (x - x0) % 5 != 2 else 'cobblestone')


def cho(k, x0, x1, z0, z1, h=4, up=0, shop=True, col='white', d=None, fill='#wick', roof=True, end=(1, 1)):
    """A townsman's house as the scrolls have it (年中行事絵巻, 信貴山縁起): low, its side to the street, round posts, wicker or boards between them to the breast, over that an opening whose shutter is pushed up and held with a stick, a cloth in the door;
    a flat roof of boards that poles and stones hold down. up: a loft under it."""
    pst = lambda a='y': 'stripped_spruce_log[axis=%s]' % a
    g = k.g; h = 3; d = d if d is not None else (x0 + 2 if shop else x1 - 3); top = 6 if up else 3
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = x in (x0, x1) or z in (z0, z1); side = x in (x0, x1); post = (z - z0) % 3 == 0 if side else (x - x0) % 3 == 0; c = side and z in (z0, z1); k.floors[(x, z)] = 0; g.set(x, 0, z, '#base' if e else '#floor')
            for y in (1, 2, 3): g.set(x, y, z, (pst() if c or post else fill if y < (3 if side else 2) else '#wall') if e else AIR)
            g.set(x, 4, z, (pst('z' if side and not c else 'x') if e else '#floor') if up else (pst('z' if side and not c else 'x') if e else AIR))
            for y in (5, 6) if up else (): g.set(x, y, z, (pst() if c or post else '#wall') if e else AIR)
    for q in (-1, 2): [g.set(d + q, y, z1, pst()) for y in (1, 2, 3)]
    for q in (0, 1): [g.set(d + q, y, z1, AIR) for y in (1, 2, 3)]; g.set(d + q, 0, z1, '#base'); g.set(d + q, 3, z1, pst('x'))
    k.door(d, 1, z1, 'south', False, True); noren(k, d, d + 1, 3, z1 + 1, col)
    for x in range(x0 + 1, x1):
        if d - 1 <= x <= d + 2 or (x - x0) % 3 == 0: continue
        g.set(x, 1, z1, fill); g.set(x, 2, z1, 'white_stained_glass_pane' if not shop else AIR); g.set(x, 3, z1, 'white_stained_glass_pane' if not shop else AIR)
        g.set(x, 3, z1 + 1, TR('dark_oak', 'south', 'top', 'false')); g.set(x, 1, z1 + 1, k.wsb('top')) if shop else None
        if shop: g.set(x, 2, z1, OF_)
    E = 7 if up else 5
    if up:
        for x in range(x0 - end[0], x1 + end[1] + 1): g.set(x, 4, z1 + 1, '#roof|st|north|bottom'); g.set(x, 4, z1 + 2, '#roof|sb|bottom')
        for x in range(x0 + 1, x1): g.set(x, 6, z1, OF_) if (x - x0) % 3 else None
    r = k.kiri(x0, z0, x1, z1, E, 'x', 2, end, fill='#boards') if roof else E
    if roof:                                                            # poles and stones
        m = (z0 + z1) // 2
        for zz in (m - 3, m + 3 + (z0 + z1) % 2):
            y = max((v for (x, v, w), s in g.c.items() if x == (x0 + x1) // 2 and w == zz and s != AIR), default=None)
            for x in range(x0 - end[0], x1 + end[1] + 1): g.set(x, y, zz, pst('x') if (x - x0) % 6 != 3 else 'andesite') if not g.empty(x, y, zz) else None
    return r


def home_1(P):
    k = H('home_1', P, 71); g = k.g; cho(k, 23, 37, 14, 23, 4, 0, True, 'white', d=26)                                                 # a townsman's house, his kitchen garden behind a wattle fence beside it
    k.pavement(21, 24, 39, 29); k.yard(18, 14, 21, 24, ground=('farmland[moisture=7]' if False else 'coarse_dirt', 'moss_block'), fence='bamboo_fence', gap={(20, 24), (19, 24)}); lantern_(k, 23, 28); k.barrels(35, 26, n=3); k.woodpile(38, 16, 5, 'z', 2)
    for x, s in ((30, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'), (32, 'potted_fern'), (34, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')): g.put(x, 2, 24, s) if not g.empty(x, 1, 24) else None
    g.put(25, 1, 28, 'water_cauldron[level=3]'); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 72); g = k.g; cho(k, 19, 29, 14, 25, 4, 2, True, 'purple', end=(1, 0)); cho(k, 31, 41, 15, 25, 4, 0, False, 'white', end=(0, 1))          # two under one street front: a dealer's with a loft, his neighbour's
    for y in range(1, 5): [g.set(30, y, z, '#wall') for z in range(15, 26)]; 
    k.pavement(17, 26, 43, 32); k.stairs(26, 15, 0, 4, 'west'); lantern_(k, 30, 31); k.barrels(38, 29, n=3); k.bench(36, 30, 'south', 2)
    for x, s in ((25, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'), (27, 'potted_bamboo')): g.put(x, 2, 26, s) if not g.empty(x, 1, 26) else None
    for i, x in enumerate((20, 21, 23)): g.put(x, 1, 30, ('hay_block[axis=x]', 'hay_block[axis=x]', 'barrel[facing=up,open=false]')[i])
    return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 73); g = k.g                                     # a mansion: the main house, a wing, the walk between, the pavilion one fishes from
    for x in range(17, 44):
        for z in range(9, 36): g.set(x, 0, z, 'gravel' if z < 28 or (x * 3 + z) % 4 else 'moss_block'); k.floors[(x, z)] = 0
    for a in ((17, 35, 43, 35), (43, 35, 43, 9), (17, 9, 17, 35), (43, 9, 17, 9)): tsuiji(k, *a, 0, 3)
    for x in range(27, 34):                                             # the gate in it
        for y in range(1, 9):
            for z in (34, 35, 36): g.set(x, y, z, AIR)
        g.set(x, 0, 35, '#base')
    for x in (27, 33): [g.set(x, y, 35, oak()) for y in range(1, 6)]
    for x in range(26, 35): g.set(x, 5, 35, oak('x')); [g.set(x, 6, 35 + s, '#roof|st|%s|bottom' % ('south' if s < 0 else 'north')) for s in (-1, 1)]; g.set(x, 6, 35, '#roof'); g.set(x, 7, 35, '#ridge|sb|bottom')
    room = lambda x0, z0, x1, z1, ax, h, o='': house(k, x0, z0, x1, z1, 1, h, 'roof', 'ridge', ax, 2, 0, open_=o, bay=3, col=oak, bars=OF_, rise=.62, curl=.7, ends=False, reach=5, solid='n')
    for x in range(20, 41):                                             # the raised floor, its rail
        for z in range(11, 22): e = x in (20, 40) or z == 21; g.set(x, 1, z, k.wsb('top') if e else '#floor'); g.set(x, 0, z, '#base' if (x % 4 == 0 and z % 4 == 1) else 'coarse_dirt'); k.floors[(x, z)] = 1
    room(22, 12, 38, 19, 'x', 5); room(18, 20, 24, 28, 'z', 4)
    for x in range(28, 33): [g.set(x, y, 19, AIR) for y in (2, 3, 4)]
    for x in list(range(23, 28)) + list(range(33, 38)):
        if 'fence' in str(g.get(x, 3, 19)): g.set(x, 2, 19, AIR); g.set(x, 3, 19, AIR); g.set(x, 4, 19, TR('bamboo', 'south')); g.set(x, 5, 19, '#wall') if g.empty(x, 5, 19) else None                        # blinds, half rolled up
    for x in range(20, 41): g.set(x, 2, 21, OF_) if not 28 <= x <= 32 and x > 24 else None
    for q in range(28, 33): g.set(q, 1, 22, k.wst('north')); g.set(q, 0, 22, '#base')
    for z in (20, 21): [g.set(x, y, z, AIR) for x in range(20, 24) for y in (2, 3, 4)]; [g.set(x, 1, z, '#floor') for x in range(19, 26)]
    for y in (2, 3, 4): [g.set(24, y, z, AIR) for z in (23, 24, 25)]
    for dx in range(-8, 9):                                             # the pond before it
        for dz in range(-4, 5):
            d = (dx / 7.6) ** 2 + (dz / 3.6) ** 2 + .15 * math.sin(dx * 1.1 + dz); x, z = 34 + dx, 28 + dz
            if not (25 < x < 43 and z < 34): continue
            if math.hypot(dx - 3, dz * 1.3) < 1.6: g.set(x, 0, z, 'moss_block'); continue
            if d < .8: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, 'lily_pad') if (dx * 5 + dz * 3) % 9 == 0 else None
            elif d < 1.15: g.set(x, 0, z, 'mossy_cobblestone' if (dx + dz) % 2 else 'stone')
    k.tree(37, 28, 0, 'pine', 5, 2)
    for z in range(23, 35): [g.set(x, 0, z, 'smooth_stone') for x in (30, 31)]; [g.set(x, 1, z, AIR) for x in (30, 31)]
    k.tree(40, 24, 0, 'cherry', 5, 3) if False else None; k.tree(20, 32, 0, 'cherry', 4, 3); lantern_(k, 27, 25); lantern_(k, 41, 33); HK.willow(k, 26, 32, 0, 5, 2); k.start = (30, 2, 17); return k, k.furnish()


def aze(k, x0, z0, x1, z1, h=6):
    """A storehouse of three-cornered logs laid crosswise, high on posts from damp and mice (校倉)."""
    g = k.g; F = 2
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2): g.put(x, 0, z, '#base' if (x - x0) % 4 == 0 and (z - z0) % 4 == 0 else 'coarse_dirt'); k.floors[(x, z)] = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = x in (x0, x1) or z in (z0, z1); g.set(x, F, z, '#floor' if not e else oak('x' if z in (z0, z1) else 'z')); [g.set(x, F + v, z, ('stripped_spruce_log[axis=%s]' % ('x' if z in (z0, z1) else 'z')) if e else AIR) for v in range(1, h)]
            if (x - x0) % 4 == 0 and (z - z0) % 4 == 0 or x in (x0, x1) and z in (z0, z1): g.set(x, 1, z, oak())
    for y in range(F + 1, F + h):                                       # the ends stand out at the corners, course by course
        for sx, X in ((-1, x0), (1, x1)):
            for sz, Z_ in ((-1, z0), (1, z1)): g.put(*((X + sx, y, Z_) if y % 2 else (X, y, Z_ + sz)), 'stripped_spruce_log[axis=%s]' % ('x' if y % 2 else 'z'))
    m = (x0 + x1) // 2
    for y in (3, 4): g.set(m, y, z1, AIR)
    for s in (-1, 1): [g.set(m + s, y, z1, oak()) for y in (3, 4)]
    g.set(m, 5, z1, oak('x')); k.door(m, 3, z1, 'south', False, main=False); g.set(m, 2, z1 + 1, '#base'); g.set(m, 1, z1 + 1, '#base'); g.set(m, 0, z1 + 1, '#base')
    for q in (-1, 0, 1): g.set(m + q, 2, z1 + 1, k.wsb('top')); g.set(m + q, 2, z1 + 2, k.wst('north')); g.set(m + q, 1, z1 + 2, k.wst('south', 'top')); g.set(m + q, 1, z1 + 3, k.wst('north')); g.set(m + q, 0, z1 + 3, '#base'); g.set(m + q, 0, z1 + 2, '#base')
    k.sweep(x0, z0, x1, z1, F + h, 2, rise=.6, curl=.7, gable='x', reach=5, ridge='ridge', fill='#boards'); k.keepoff |= {(m, 3, z1 - 1), (m, 3, z1 - 2)}


def store(P):
    k = H('store', P, 74); g = k.g; aze(k, 18, 13, 27, 21); aze(k, 33, 13, 42, 21); k.start = (22, 3, 19)                                # two of them, the cart between
    k.pavement(16, 23, 44, 30); wagon(k, 30, 26); k.barrels(18, 27, n=3); k.barrels(38, 27, n=3)
    for x, z, s in ((41, 28, 'hay_block[axis=x]'), (42, 28, 'hay_block[axis=x]'), (41, 27, 'hay_block[axis=z]'), (19, 25, 'hay_block[axis=x]')): g.put(x, 1, z, s)
    return k, k.furnish()


def wagon(k, x, z):
    """An ox-cart of the court without its ox (牛車): two great wheels, a cabin of wicker with a rounded roof, blinds before and behind, the shafts on their trestle."""
    g = k.g
    for s in (-2, 2):
        for a in range(-2, 3):
            for v in range(0, 4):
                d = math.hypot(a, v - 1.5)
                if 1.2 < d <= 2.2: g.set(x + s, 1 + v, z + a, 'dark_oak_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % ('west' if s > 0 else 'east') if False else 'dark_oak_planks' if d < 2.2 else AIR)
        g.set(x + s, 2, z, 'gold_block'); g.set(x + s, 3, z, 'dark_oak_fence')
    for a in range(-2, 3):
        for q in (-1, 0, 1):
            g.set(x + q, 2, z + a, 'dark_oak_planks'); [g.set(x + q, v, z + a, AIR if q == 0 and abs(a) < 2 else 'bamboo_mosaic' if abs(q) == 1 else TR('bamboo', 'south' if a > 0 else 'north') if v == 4 else AIR) for v in (3, 4)]; g.set(x + q, 5, z + a, 'spruce_planks' if q == 0 else 'spruce_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % ('east' if q < 0 else 'west'))
    for s in (-1, 1): [g.set(x + s, 2, z + 3 + i, 'dark_oak_slab[type=top,waterlogged=false]') for i in range(2)]; g.set(x + s, 1, z + 4, 'dark_oak_fence')


def forge(P):
    k = H('forge', P, 75); g = k.g                                      # the swordsmiths' yard: an open shed of tall posts, a hood over the fire, a smoke vent on the ridge, the master's house against it
    for x in range(17, 35):
        for z in range(12, 26): g.set(x, 0, z, '#base' if x in (17, 34) or z in (12, 25) else '#pave'); k.floors[(x, z)] = 0
    for f, n, at in k.sides(17, 12, 34, 25):
        P_ = HK.spans(n, 4)
        for q in range(n + 1):
            x, z = at(q, 0); [g.set(x, y, z, oak()) for y in range(1, 6)] if q in P_ else None; g.set(x, 5, z, oak('x' if f in ('north', 'south') else 'z'))
            if q not in P_ and f in ('north', 'west'): [g.set(x, y, z, '#wick' if y < 3 else '#wall') for y in range(1, 5)]
    t = k.sweep(17, 12, 34, 25, 6, 2, rise=.7, curl=.6, gable='x', reach=5, ridge='ridge', fill='#boards')
    for x in range(22, 30):
        for z in range(16, 22): e = x in (22, 29) or z in (16, 21); [g.set(x, y, z, (OF_ if (x + z) % 2 else oak()) if e else AIR) for y in range(t, t + 3)]
    k.sweep(22, 16, 29, 21, t + 3, 1, curl=.2, gable='x', reach=3, ridge='ridge', fill='#boards')
    for x in range(22, 28):                                             # the fire, the bellows, the hood
        for z in (13, 14): g.set(x, 1, z, 'mud_bricks' if x in (22, 27) or z == 13 else 'blast_furnace[facing=south,lit=true]' if x in (23, 26) else 'lava_cauldron'); g.set(x, 2, z, 'mud_bricks' if z == 13 else AIR)
        g.set(x, 3, 13, 'mud_bricks')
    for x, z, s in ((24, 18, 'anvil[facing=east]'), (20, 20, 'anvil[facing=north]'), (30, 19, 'smithing_table'), (30, 15, 'grindstone[face=floor,facing=south]'), (19, 15, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    cho(k, 36, 45, 14, 25, 4, 0, True, 'white'); k.start = (25, 1, 23)
    for z in (18, 19): [g.set(x, y, z, AIR) for x in (34, 35, 36) for y in (1, 2, 3)]; g.set(35, 0, z, '#pave'); g.set(36, 0, z, '#floor')
    k.pavement(15, 26, 47, 31); lantern_(k, 16, 29); g.put(32, 1, 28, 'water_cauldron[level=3]'); k.woodpile(19, 28, 4, 'x', 2)
    for x in (24, 25, 26): g.put(x, 1, 29, k.wsb('top')); g.put(x, 2, 29, 'iron_bars')
    return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 76); g = k.g                                     # the hall of feasts, after the phoenix hall: a middle under two roofs, wings that go out and come forward to a pavilion, water before it
    for x in range(14, 47):
        for z in range(9, 36): g.set(x, 0, z, 'gravel'); k.floors[(x, z)] = 0
    for x in range(23, 38):                                             # its foot
        for z in range(10, 24): e = x in (23, 37) or z in (10, 23); g.set(x, 1, z, '#quoin' if e else '#floor'); k.floors[(x, z)] = 1
    X0, X1, Z0, Z1 = 24, 36, 11, 21; h = 5
    for f, n, at in k.sides(X0, Z0, X1, Z1):
        P_ = HK.spans(n, 3)
        for q in range(n + 1): x, z = at(q, 0); [g.set(x, 1 + v, z, red() if q in P_ else '#wall' if f == 'north' or v == 1 or v == h - 1 else GR) for v in range(1, h)]
    for q in (-1, 0, 1): [g.set(30 + q, y, Z1, AIR) for y in range(2, 6)]
    eaves(k, X0, Z0, X1, Z1, 1 + h); k.sweep(X0, Z0, X1, Z1, 2 + h, 2, rise=.5, curl=.9, top=4, reach=6, ridge='ridge'); y = h + 4
    for x in range(26, 35):                                             # the upper room
        for z in range(13, 20):
            e = x in (26, 34) or z in (13, 19); g.set(x, y - 2, z, '#floor'); [g.set(x, y - 2 + v, z, red() if x in (26, 34) and z in (13, 19) or e and (x in (29, 31) and z == 19) else (GR if v in (3, 4) and (x + z) % 4 else '#wall') if e else AIR) for v in range(1, 6)]
    eaves(k, 26, 13, 34, 19, y + 4); t = k.sweep(26, 13, 34, 19, y + 5, 3, rise=.6, bend=.04, curl=1.2, gable='x', reach=6, ridge='ridge'); shibi(k, 23, 10, 37, 22, t, 'x', 6)
    k.stairs(33, 15, 1, y - 2, 'west') if False else k.up(27, 16, 1, y - 2, 'east')
    for s in (-1, 1):                                                   # the wings
        a, b = (16, 22) if s < 0 else (38, 44); w = 'n'
        walk(k, a, 13, b, 17, 1, w, 4, 'roof', 'ridge', 3); 
        for x in range(a, b + 1): [g.set(x, 0, z, '#base') for z in range(13, 18)]
        for z in (14, 15, 16): [g.set(23 if s < 0 else 37, y_, z, AIR) for y_ in (2, 3, 4)]; [g.set(X0 if s < 0 else X1, y_, z, AIR) for y_ in (2, 3, 4)]; [g.set(22 if s < 0 else 38, y_, z, AIR) for y_ in (2, 3, 4)]
        p, q_ = (15, 20) if s < 0 else (40, 45)
        house(k, p, 18, q_, 24, 1, 4, 'roof', 'ridge', 'z', 2, 0, bay=3, bars=GR, rise=.7, curl=.8, ends=False, reach=4, solid='w' if s < 0 else 'e')
        for x in range(p, q_ + 1): [g.set(x, 0, z, '#base') for z in range(18, 25)]
        m = (p + q_) // 2
        for x in (m, m + 1): [g.set(x, y_, z, AIR) for y_ in (2, 3, 4) for z in (17, 18)]; [g.set(x, y_, 24, AIR) for y_ in (2, 3, 4)]; g.set(x, 1, 25, Mat('quoin').st('north')); g.set(x, 0, 25, '#base')
        g.set(p + (1 if s < 0 else 4), 2, 14, AIR)
    for q in (-1, 0, 1): g.set(30 + q, 1, 24, Mat('quoin').st('north')); g.set(30 + q, 0, 24, '#base')
    for x in range(17, 44):                                             # the water, a flat bridge over it
        for z in range(26, 34):
            d = ((x - 30) / 13.4) ** 2 + ((z - 29.6) / 3.9) ** 2
            if d < .88: g.set(x, 0, z, 'water[level=0]'); (g.put(x, 1, z, 'lily_pad') if (x * 5 + z * 3) % 11 == 0 else None)
            elif d < 1.15: g.set(x, 0, z, 'stone' if (x + z) % 2 else 'moss_block')
    for z in range(25, 35):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#red'); g.set(30 + q, 1, z, AIR if abs(q) < 2 else RF if z not in (25, 34) else red())
    k.start = (30, 2, 19); lantern_(k, 26, 25); lantern_(k, 34, 25); [k.tree(x, 33, 0, t_, 4, 2) for x, t_ in ((16, 'cherry'), (44, 'pine'))]; k.pavement(26, 35, 34, 35); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 77); g = k.g; col = oak                        # the guards' long hall (武者所) in plain wood, a porch in the middle, the butts before it
    for x in range(15, 46):
        for z in range(12, 23): e = x in (15, 45) or z in (12, 22); g.set(x, 0, z, '#base'); g.set(x, 1, z, '#wood' if e else '#floor'); k.floors[(x, z)] = 1
    house(k, 16, 13, 44, 20, 1, 4, 'roof', 'ridge', 'x', 3, 1, bay=4, col=oak, bars=OF_, rise=.62, curl=.8, ends=False, reach=6, solid='n', back=False)
    for x in (22, 23, 37, 38): [g.set(x, y, z, AIR) for y in (2, 3, 4) for z in (20,)]
    for x in range(15, 46): g.set(x, 2, 22, OF_) if not (28 <= x <= 32) else None
    for q in range(-2, 3): g.set(30 + q, 1, 23, k.wst('north')); g.set(30 + q, 0, 23, '#base')
    for x in (27, 33): [g.set(x, y, 23, oak()) for y in range(1, 6)]
    g.set(27, 6, 23, oak('x')); [g.set(x, 6, 23, oak('x')) for x in range(27, 34)]; k.kiri(26, 21, 34, 24, 7, 'z', 1, 0, fill='#wall')
    k.start = (30, 2, 18); k.pavement(14, 24, 46, 32); HK.tsuiji(k, 14, 33, 25, 33, 0, 3); HK.tsuiji(k, 35, 33, 46, 33, 0, 3)
    for x in (16, 20, 24): g.put(x, 1, 26, 'hay_block[axis=y]'); g.put(x, 2, 26, 'target')
    for x in (36, 37, 38, 40, 41): g.put(x, 1, 27, k.wsb('top')); g.put(x, 2, 27, 'iron_bars')
    for x, c in ((27, 'white'), (33, 'purple')): pole(k, x, 30, 0, c, 7)
    lantern_(k, 44, 30); return k, k.furnish()


def tower(P):
    k = H('tower', P, 78); g = k.g                                      # the pagoda of three roofs that reach far out, each no smaller than it must be
    for x in range(20, 41):
        for z in range(14, 35):
            d = max(abs(x - 30), abs(z - 24))
            if d <= 9: g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base' if d > 7 else '#quoin'); g.set(x, 1, z, AIR) if d > 8 else None; k.floors[(x, z)] = 1 if d < 9 else 0
            if d == 8: g.set(x, 1, z, '#quoin')
            elif d <= 7: g.set(x, 2, z, '#floor' if d < 6 else '#quoin'); k.floors[(x, z)] = 2
    y, fl = 2, []
    for i, a in enumerate((5, 4, 3)):
        h = 6 if i == 0 else 5; x0, x1, z0, z1 = 30 - a, 30 + a, 24 - a, 24 + a; fl.append(y)
        for f, n, at in k.sides(x0, z0, x1, z1):
            P_ = (0, 3, n - 3, n) if a > 3 else (0, 2, 4, 6)
            for q in range(n + 1):
                x, z = at(q, 0); m = P_[1] < q < P_[2]
                for v in range(0, h + 1): g.set(x, y + v, z, '#beam' if v == 0 else red() if q in P_ else red('x' if f in ('north', 'south') else 'z') if v == h - 1 else 'dark_oak_planks' if m and v < h - 1 and a > 3 else '#wall' if v in (1, h) else GR if not m else '#wall')
            if i:
                for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y, z, '#red|sb|top'); g.put(x, y + 1, z, RF)                       # a rail
            for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y + h, z, Mat('beam').up(OPP[f])) if q % 2 else None
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1): g.set(x, y, z, '#floor'); [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
        last = i == 2; t = k.sweep(x0, z0, x1, z1, y + h + 1, 4, rise=.42 if not last else .72, bend=.035, curl=1.3, top=None if last else 4, reach=6, ridge='ridge'); y += h + 3
    for i, s in enumerate(('gold_block', 'chain[axis=y,waterlogged=false]', 'gold_block', 'chain[axis=y,waterlogged=false]', 'gold_block', 'chain[axis=y,waterlogged=false]', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]')): g.set(30, t + 1 + i, 24, s)
    for x in (29, 30, 31): [g.set(x, q, 29, AIR) for q in (3, 4, 5)]; g.set(x, 2, 32, Mat('quoin').st('north')); g.set(x, 1, 33, Mat('quoin').st('north')); g.set(x, 0, 33, '#base'); g.set(x, 0, 34, '#base')
    for i in range(2):
        s = 'south' if i % 2 == 0 else 'north'; z = 22 if i % 2 == 0 else 26
        for q in range(fl[i] + 1, fl[i + 1] + 1): g.set(28, q, z, S('ladder', facing=s, waterlogged='false')); g.set(28, q, z + (-1 if s == 'south' else 1), red())
        g.set(28, fl[i + 1] + 1, z, AIR); g.set(28, fl[i + 1] + 2, z, AIR)
    for x, z in ((23, 31), (37, 31), (23, 17), (37, 17)): lantern_(k, x, z, 2)
    k.start = (30, 3, 27); return k, k.furnish()


def gate(P):
    k = H('gate', P, 79); g = k.g                                       # the city's gate (羅城門): on a foot of stone seven bays of vermilion, open in the middle; a second storey with a rail
    for x in range(16, 45):
        for z in range(17, 29):
            mid = abs(x - 30) <= 3; g.set(x, 0, z, '#pave' if mid else '#base')
            if not mid:
                e = x in (16, 44, 26, 34) or z in (17, 28)
                for y in range(1, 8): g.set(x, y, z, (('#quoin' if y < 2 else red() if (x in (16, 21, 26, 34, 39, 44) and z in (17, 28) or x in (26, 34) and z in (17, 21, 24, 28)) else '#red' if y in (4, 7) else '#wall') if e else '#wall' if y < 7 else '#red'))
            else: [g.set(x, y, z, AIR) for y in range(1, 7)]; g.set(x, 7, z, '#red' if z in (17, 21, 24, 28) else '#floor')
            k.floors[(x, z)] = 0
    for x in range(15, 46):                                             # the roof between the storeys
        for zz, s in ((28, 1), (17, -1)):
            for i in range(3): v = 7 - i * .5; g.set(x, math.ceil(v), zz + s * (i + 1), '#roof' if v == int(v) else '#roof|sb|bottom' if False else '#roof|sb|top') if v == int(v) or True else None
        for z in range(17, 29): g.set(x, 8, z, '#floor') if 16 <= x <= 44 else None
    for z in range(14, 32):
        for q in range(-3, 4): g.put(30 + q, 0, z, '#pave')
    t = house(k, 18, 19, 42, 26, 8, 5, 'roof', 'ridge', 'x', 4, 0, bay=4, rise=.6, curl=1.3, reach=7)
    for f, n, at in k.sides(16, 17, 44, 28):
        for q in range(n + 1): x, z = at(q, 0); g.put(x, 9, z, RF)
    for x in (27, 33): g.set(x, 6, 27, lantern('lantern', True)) ; g.set(x, 6, 18, lantern('lantern', True))
    k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 80); g = k.g                                     # the towers named for the quarters: a room on pillars over the wall's corner, four small roofs about a high one
    for x in range(23, 38):
        for z in range(17, 32):
            d = max(abs(x - 30), abs(z - 24)); e = d == 7
            for y in range(0, 7): g.set(x, y, z, '#base' if y == 0 else ('#quoin' if y < 2 else red() if (x - 23) % 7 == 0 and (z - 17) % 7 == 0 or (x - 23) % 7 == 0 and z in (17, 31) or (z - 17) % 7 == 0 and x in (23, 37) else '#red' if y == 6 else '#wall') if e else AIR if d < 4 and y < 6 else '#wall' if y < 6 else '#floor')
            k.floors[(x, z)] = 0
            if e: g.set(x, 7, z, '#wall'); g.set(x, 8, z, '#roof|sb|bottom')
    for z in range(26, 33):
        for q in (-1, 0, 1): [g.set(30 + q, y, z, AIR) for y in range(1, 4)]; g.set(30 + q, 0, z, '#pave')
        for q in (-2, 2): [g.set(30 + q, y, 31, red()) for y in range(1, 5)]
    for q in range(-2, 3): g.set(30 + q, 4, 31, red('x'))
    for x in range(27, 34):
        for z in range(21, 28): g.set(x, 0, z, '#pave')
    turret(k, 30, 24, 6, 4, 5, True, 'roof', 'ridge'); k.up(28, 22, 0, 6, 'south')
    for y in range(1, 7): g.set(28, y, 21, oak())
    [g.set(28, y, 20, '#wall') for y in range(1, 6)]
    for f, (dx, dz) in DIRS.items(): [g.set(30 + dx * 6 + q * (dz != 0), 7, 24 + dz * 6 + q * (dx != 0), AIR) for q in (-1, 0, 1)]
    k.start = (30, 1, 25); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 81), 'sq', 'wall', 'red', 'base', crown='wall')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_heian': town}
