"""town_wa.py (r114): Wa's town, after Kyoto's machiya, Shirakawa's steep thatch, Kurashiki's storehouses and the old bath-house at Dogo: a street of shops wall to wall, lattices below, slit windows above, fire-walls (うだつ) between; the
baths and the pagoda stand over them all."""
from townkit import *  # noqa: F401,F403
from grandeast import *  # noqa: F401,F403
import grandeast  # noqa: F401

DO = 'dark_oak_fence'


def H(nm, P, seed, **k):
    P = dict(P); P.update(flowers=('azalea_bush', 'bamboo', 'fern', 'azalea_bush'), bush=None, weed='fern', bloom=('fern', 'moss_carpet', 'fern'), yard=('moss_block', 'moss_block', 'gravel', 'grass_block[snowy=false]'), pile='spruce_log'); P.update(k)
    return House(nm, P, seed, fine='wall', work='bracket lintel blind', bracket='wood', frame='wood', niche=('dark_oak_fence', None), wall=('white_concrete', dict(near='smooth_quartz')),
                 base=('polished_andesite', dict()), trim=('polished_deepslate', dict()),
                 quoin=('smooth_stone polished_andesite', dict()), roof=('deepslate_tiles polished_deepslate', dict(course=3)), ridge=('polished_deepslate', dict()),
                 thatch=('spruce_planks', dict()), shake=('dark_oak_planks spruce_planks', dict(course=3)), wood=('dark_oak_planks', dict()), boards=('spruce_planks', dict()),
                 beam=('dark_oak_planks', dict()), floor=('spruce_planks', dict(foot=0)), glass=('white_stained_glass_pane', dict()), flue=('andesite', dict()), pave=('packed_mud', dict()))


def koshi(k, x0, x1, z, y0, y1, back=True):
    """A lattice before a front that looks south: bars a block out, paper behind them."""
    g = k.g
    for x in range(x0, x1 + 1):
        g.set(x, y0 - 1, z + 1, k.wsb('top')); g.set(x, y1 + 1, z + 1, k.wsb('bottom')) if g.empty(x, y1 + 1, z + 1) else None
        for y in range(y0, y1 + 1): g.set(x, y, z + 1, DO); g.set(x, y, z, 'white_stained_glass_pane') if back else None


def noren(k, x0, x1, y, z, col):
    """The cloth in a shop's door."""
    for x in range(x0, x1 + 1): k.g.set(x, y, z, '%s_wall_banner[facing=south]' % col, {'id': 'minecraft:banner'})


def hisashi(k, x0, x1, z, y, out=3, f='south'):
    """A little roof along a front, over the street."""
    g, R = k.g, Mat('roof'); s = 1 if f == 'south' else -1
    for x in range(x0, x1 + 1):
        for i in range(out):
            h = [2, 1.5, 1, .5][i + (4 - out - (0 if out < 4 else 0)) - (1 if out == 3 else 0)] if False else (out - i) * .5; q = math.ceil(h) - 1
            g.set(x, y + q, z + s * (i + 1), R.b if h == int(h) else R.sb())
            if i < out - 1: g.put(x, y - 1, z + s * (i + 1), 'dark_oak_slab[type=top,waterlogged=false]') if (x - x0) % 3 == 0 else None


def machiya(k, x0, x1, z0, z1, h1=3, h2=2, shop=True, col='blue', hinge=0, end=(1, 1), d=None, sign=True):
    """One town house, its side to the street (平入り), to the measure of the drawings of Takayama and Kyoto: the ground floor under seven feet and a half, over it a low loft, four metres to the eaves; the whole front below a lattice of dark wood set a
    foot out before paper and boards (出格子), a little roof all along it (通り庇), over that a wall of clay or plaster with one long slit of bars (虫籠窓); boards on the sides; a low roof of tiles whose edge lies on the neighbour's. h1, h2: not asked for any more."""
    g = k.g; R = Mat('roof'); L = k.log; F = 4; E = 7
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = x in (x0, x1) or z in (z0, z1); side = x in (x0, x1); post = (z - z0) % 4 == 0 if side else (x - x0) % 4 == 0; end_ = x in (x0, x1) and z in (z0, z1); k.floors[(x, z)] = 0
            g.set(x, 0, z, '#base' if e else '#floor'); g.set(x, F, z, L('z' if side and not end_ else 'x') if e else '#floor')
            for y in (1, 2, 3): g.set(x, y, z, (L() if end_ or post else 'dark_oak_planks' if y < 3 else '#wall') if e else AIR)
            for y in (5, 6): g.set(x, y, z, (L() if end_ else '#wall') if e else AIR)
    d = d if d is not None else x0 + 2 if shop else x1 - 3                                                                              # the door: two leaves of lattice, the shop's cloth over them
    for q in (-1, 2): [g.set(d + q, y, z1, L()) for y in (1, 2, 3)]
    for q in (0, 1): [g.set(d + q, y, z1, AIR) for y in (1, 2, 3)]; g.set(d + q, 0, z1, '#base'); g.set(d + q, 3, z1, L('x'))
    k.door(d, 1, z1, 'south', False, True); noren(k, d, d + 1, 3, z1 + 1, col)
    for x in range(x0 + 1, x1):                                         # the front
        if d - 1 <= x <= d + 2: continue
        g.set(x, 1, z1, 'dark_oak_planks'); g.set(x, 2, z1, 'white_stained_glass_pane'); g.set(x, 3, z1, 'white_stained_glass_pane')
        g.set(x, 1, z1 + 1, k.wsb('top') if shop else 'bamboo_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]'); g.set(x, 2, z1 + 1, DO); g.set(x, 3, z1 + 1, DO)
    for x in range(x0 - (end[0] > 0), x1 + (end[1] > 0) + 1): g.set(x, F, z1 + 1, R.st('north')); g.set(x, F, z1 + 2, R.sb())             # the little roof
    m = [x for x in range(x0 + 2, x1 - 1)]; s_ = 'x' if len(m) > 9 else ''
    for x in m:                                                         # the slit
        if s_ and x == (x0 + x1) // 2: continue
        g.set(x, 6, z1, DO); g.set(x, 5, z1, DO) if k.nm in ('home_2', 'shop_1', 'shop_4', 'forge') else None
    for x in range(x0 + 3, x1 - 2, 4): g.set(x, 2, z0, 'white_stained_glass_pane'); g.set(x, 6, z0, DO)
    t = k.kiri(x0, z0, x1, z1, E, 'x', 2, end)
    if shop and sign and x1 - x0 > 7: X = min(x1 - 4, d + 5); [g.set(X + q, 5, z1 + 1, 'stripped_spruce_wood[axis=x]') for q in (0, 1, 2)]                       # its name on the little roof
    return t


def lamp(k, x, z, y=0):
    g = k.g; g.set(x, y, z, '#base') if y == 0 else None; g.set(x, y + 1, z, 'polished_andesite'); g.set(x, y + 2, z, 'andesite_wall'); g.set(x, y + 3, z, lantern(k.P['lamp']))


def bamboo(k, x, z, n=5):
    for i in range(n): a, b = x + (i * 2) % 3, z + i // 2; [k.g.put(a, y, b, 'bamboo[age=1,leaves=%s,stage=0]' % ('large' if y > 5 else 'small' if y > 4 else 'none')) for y in range(1, 6 + i % 3)]; k.g.set(a, 0, b, 'moss_block')


def home_1(P):
    k = H('home_1', P, 21); g = k.g                                     # a farmhouse on the town's edge: a deep hipped thatch with a ridge of its own (入母屋の茅葺), a tiled eave, an earthen floor by the door
    k.plinth(22, 14, 37, 25, 1); k.timber(22, 14, 37, 25, 1, 4, 5, brace=False, stud=False, box=False, shut=False, sunk=True, skip={('s', 1)}); k.entry(30, 25, deep=0, hood=False, lamp=False)
    for x in list(range(23, 27)) + list(range(33, 37)): [g.set(x, y, 25, '#boards' if y == 1 else 'white_stained_glass_pane' if y < 4 else k.log('x')) for y in (1, 2, 3, 4)]
    for x in (22, 27, 32, 37): [g.set(x, y, 25, k.log()) for y in range(1, 5)]
    koshi(k, 33, 36, 25, 2, 3, False); g.set(23, 1, 26, k.wsb('top')) if False else None
    for x in range(21, 39): g.set(x, 5, 26, Mat('roof').b if False else '#roof|st|north|bottom'); g.set(x, 5, 13, '#roof|st|south|bottom')
    for z in range(14, 26): g.set(21, 5, z, '#roof|st|east|bottom'); g.set(38, 5, z, '#roof|st|west|bottom')
    for x in range(22, 38):
        for z in range(14, 26):
            if x in (22, 37) or z in (14, 25): g.set(x, 5, z, k.log('x') if z in (14, 25) else k.log('z'))
    top = k.sweep(22, 14, 37, 25, 5, 0, rise=1.05, curl=0, bend=.02, role='thatch', gable='x', ridge='wood', fill='#boards', under=None)
    for x in range(24, 36, 3):                                          # the logs that hold the ridge down
        for q in (-1, 2): g.set(x, top, 19 + q, k.log('z', 'spruce_log'))
    for a in (25, 26, 27):                                              # the hearth sunk in the floor
        for b in (18, 19, 20): g.set(a, 0, b, 'smooth_stone' if (a, b) != (26, 19) else 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    g.set(26, 1, 19, AIR); k.keepoff |= {(a, 1, b) for a in (25, 26, 27) for b in (18, 19, 20)}
    k.yard(20, 26, 39, 33, ground=('packed_mud', 'packed_mud', 'moss_block', 'coarse_dirt'), fence='bamboo_fence', gap={(x, 33) for x in (29, 30, 31)}, flowers=('fern', 'azalea', 'fern')); k.pavement(29, 26, 31, 33); lamp(k, 28, 32); k.woodpile(20, 16, 6, 'z', 3); k.tree(36, 30, 0, 'pine', 6, 3); k.barrels(24, 27, n=3); bamboo(k, 21, 28)
    for x in range(33, 37): g.put(x, 1, 27, k.wsb('bottom', 'spruce_slab'))                                 # the veranda
    return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 22); g = k.g                                     # two shops wall to wall
    machiya(k, 20, 30, 14, 26, 3, 2, True, 'blue', end=(1, 0)); machiya(k, 31, 41, 14, 26, 3, 2, False, 'brown', end=(0, 1))
    k.pavement(18, 27, 43, 33); k.stairs(27, 15, 0, 4, 'west'); k.stairs(33, 15, 0, 4, 'east')
    for x in (33, 34, 35):                                              # what is for sale stands before it
        g.put(x, 1, 31, k.wsb('top'))
    g.put(33, 2, 31, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); g.put(35, 2, 31, 'potted_bamboo'); k.barrels(27, 31, n=3); g.put(24, 1, 31, 'water_cauldron[level=3]'); lamp(k, 31, 32); k.bench(19, 31, 'south', 2)
    g.set(36, 7, 29, k.log('z')) if False else None; [g.set(x, 3, 28, lantern('lantern', True)) for x in (24, 34)]; return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 23); g = k.g; D = Mat('wood')                    # a warrior's house behind its wall: rooms round a garden, a pond, a pine
    for x in range(18, 43):
        for z in range(10, 35): g.set(x, 0, z, 'gravel'); k.floors[(x, z)] = 0
    for a in ((18, 34, 42, 34, 'south'), (42, 34, 42, 10, 'east'), (18, 10, 18, 34, 'west'), (42, 10, 18, 10, 'north')): k.dobei(*a[:4], 0, a[4], foot=1, h=3, loops=0)
    for x in range(28, 33):                                             # the gate in it
        for y in range(1, 7):
            for z in (33, 34, 35): g.set(x, y, z, AIR)
    for x in (27, 33):
        for y in range(1, 6): g.set(x, y, 34, k.log()); g.set(x, y, 33, k.log()) if y < 5 else None
    for x in range(26, 35): g.set(x, 5, 34, k.log('x'))
    k.sweep(27, 33, 33, 35, 6, 1, curl=0.32, gable='x', reach=3)
    def room(x0, z0, x1, z1, ax, h=5):
        k.ishi(x0 - 1, z0 - 1, x1 + 1, z1 + 1, 0, 1, 0, corner='quoin', top=D.b); k.storey(x0, z0, x1, z1, 1, h, 1, 2, 4, posts=True, loops=False, bars='white_stained_glass_pane'); k.sweep(x0, z0, x1, z1, 1 + h, 2, curl=0.4, gable=ax, reach=5)
    room(21, 13, 39, 20, 'x', 4); room(21, 20, 27, 28, 'z', 4)
    for z in range(17, 24):
        for x in (23, 24, 25): [g.set(x, y, z, AIR) for y in (2, 3, 4)]
    for x in range(22, 27): [g.set(x, 1, z, '#floor') for z in range(19, 22)]
    for x in (30, 31): [g.set(x, y, z, AIR) for y in (2, 3) for z in (20, 21)]; g.set(x, 1, 22, D.st('north')); g.set(x, 0, 22, '#base')
    k.start = (30, 2, 18)
    for dx in range(-5, 6):                                             # the pond
        for dz in range(-4, 5):
            d = (dx / 5.) ** 2 + (dz / 3.6) ** 2 + .2 * math.sin(dx * 1.3 + dz); x, z = 35 + dx, 28 + dz
            if d < .75: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, 'lily_pad') if (dx * 5 + dz * 3) % 9 == 0 else None
            elif d < 1.15: g.set(x, 0, z, 'mossy_cobblestone'); g.put(x, 1, z, 'andesite_slab[type=bottom,waterlogged=false]') if (dx + dz) % 3 == 0 else None
    k.tree(39, 24, 0, 'pine', 7, 4); k.tree(21, 31, 0, 'cherry', 5, 3); lamp(k, 32, 24); lamp(k, 40, 31); lamp(k, 25, 31); bamboo(k, 40, 12, 4)
    for x, z in ((30, 24), (30, 26), (31, 28), (30, 30), (30, 32)): [g.set(x + a, 0, z, 'smooth_stone') for a in (0, 1)]
    for x in range(23, 26): g.set(x, 4, 13, 'white_wool') if False else None
    return k, k.furnish()


def kura(k, x0, z0, x1, z1, h=8, door='south'):
    """A storehouse: plaster a foot thick, black tiles with white joints below, one small window under the roof."""
    g = k.g; k.ishi(x0 - 1, z0 - 1, x1 + 1, z1 + 1, 0, 1, 0, corner='quoin')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for y in range(2, h + 1): g.set(x, y, z, ('deepslate_tiles' if y < 5 else 'smooth_quartz') if d == 0 and y < 6 else '#wall' if d == 0 else AIR)
            if d: g.set(x, 1, z, '#floor'); g.set(x, 5, z, '#floor') if False else None
    m = (x0 + x1) // 2
    for f, zz, dz in (('south', z1, 1),):
        for q in (-1, 0, 1):
            for y in (2, 3, 4): g.set(m + q, y, zz, AIR if q == 0 and y < 4 else '#wall')
        for q in (-1, 1): [g.set(m + q, y, zz + 1, k.tr('south', w='spruce_trapdoor')) for y in (2, 3)]
        g.set(m, 1, zz + 1, '#quoin'); g.set(m, 1, zz + 2, Mat('quoin').st('north')); g.set(m, 0, zz + 2, '#base')
    for zz, dz in ((z0, -1), (z1, 1)): g.set(m, h - 1, zz, 'iron_bars'); [g.set(m + q, h - 1, zz + dz, k.tr('south' if dz > 0 else 'north')) for q in (-1, 1)]; g.set(m, h - 2, zz + dz, k.wsb('top'))
    k.saddle(x0, z0, x1, z1, h, 'z', .75, 2, 1, flare=2, edge='deepslate_tile_stairs', frame=False, window=False)


def store(P):
    k = H('store', P, 24); g = k.g                                      # two storehouses, a cart shed between
    kura(k, 19, 14, 27, 25, 8); kura(k, 33, 14, 41, 25, 9); k.start = (23, 2, 24)
    for z in (15, 24):
        for x in (29, 31): [g.set(x, y, z, k.log()) for y in range(1, 5)]
    for x in range(28, 33):
        for z in range(14, 26): g.set(x, 0, z, '#pave'); g.set(x, 5 + (x in (30,)) , z, Mat('roof').b if x in (28, 32) else Mat('roof').sb() if x != 30 else Mat('roof').sb('bottom'))
    k.woodpile(29, 14, 3, 'x', 3); k.barrels(29, 18, n=4)
    for x in range(29, 32): g.put(x, 1, 22, k.wsb('top')); g.put(x, 2, 22, 'hay_block[axis=x]') if x < 31 else None
    k.pavement(17, 27, 43, 33); lamp(k, 30, 31); k.barrels(20, 30, n=4); k.barrels(38, 30, n=3); g.put(35, 1, 31, 'hay_block[axis=y]'); g.put(35, 1, 30, 'hay_block[axis=x]'); return k, k.furnish()


def forge(P):
    k = H('forge', P, 25); g = k.g                                      # the gunsmiths of Kunitomo: an open workshop under a tall roof with a smoke vent, their house beside it
    for x in range(18, 36):
        for z in range(13, 28): g.set(x, 0, z, '#base' if x in (18, 35) or z in (13, 27) else '#pave'); k.floors[(x, z)] = 0
    for z in (13, 18, 23, 27):
        for x in (18, 24, 30, 35):
            if x in (18, 35) or z in (13, 27): [g.set(x, y, z, k.log()) for y in range(1, 6)]
    for x in range(18, 36):
        for z in (13, 27): g.set(x, 5, z, k.log('x'))
        for y in range(1, 5): g.set(x, y, 13, '#boards') if g.empty(x, y, 13) else None
    for z in range(13, 28):
        for x in (18, 35): g.set(x, 5, z, k.log('z'))
        for y in range(1, 5): g.set(18, y, z, '#wall' if y > 1 else '#boards') if g.empty(18, y, z) else None
    top = k.sweep(18, 13, 35, 27, 6, 2, rise=.7, curl=0.48, gable='x', reach=5); 
    for x in range(23, 31):                                             # the vent on its ridge
        for z in range(18, 23):
            e = x in (23, 30) or z in (18, 22); [g.set(x, y, z, (DO if (x + z) % 2 else k.log()) if e else AIR) for y in range(top, top + 3)]
    k.sweep(23, 18, 30, 22, top + 3, 1, curl=0.24, gable='x', reach=3); g.set(26, top + 1, 20, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(26, top, 20, 'hay_block[axis=y]')
    for x in range(24, 29):                                             # the bellows and the fire
        for z in (14, 15): g.set(x, 1, z, 'chiseled_stone_bricks' if x in (24, 28) else 'blast_furnace[facing=south,lit=true]' if z == 15 and x != 26 else 'lava_cauldron' if z == 15 else '#base'); g.set(x, 2, z, '#base' if z == 14 else AIR)
        g.set(x, 3, 14, '#base')
    for x, z, s in ((26, 19, 'anvil[facing=east]'), (22, 21, 'anvil[facing=north]'), (31, 20, 'smithing_table'), (31, 17, 'grindstone[face=floor,facing=south]'), (21, 17, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    machiya(k, 37, 46, 15, 26, 3, 2, True, 'black'); k.start = (27, 1, 25)
    for z in range(20, 23): [g.set(x, y, z, AIR) for x in (35, 36, 37) for y in (1, 2, 3)]; g.set(36, 0, z, '#pave'); g.set(37, 0, z, '#floor')
    k.pavement(16, 28, 47, 33); lamp(k, 17, 31); g.put(33, 1, 30, 'water_cauldron[level=3]'); k.woodpile(20, 30, 4, 'x', 2)
    for x in (24, 25, 26): g.put(x, 1, 31, k.wsb('top')); g.put(x, 2, 31, 'iron_bars')
    return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 26); g = k.g; D = Mat('wood'); T = Mat('trim')   # the baths: after Dogo: floor over floor of galleries and paper windows, on top the little drum-tower with its red panes
    k.ishi(17, 9, 43, 27, 0, 1, 0, corner='quoin', top=D.b); y = 1; lev = ((12, 8, 5), (9, 6, 4), (6, 4, 4)); fl = []
    for i, (a, b, h) in enumerate(lev):
        x0, x1, z0, z1 = 30 - a, 30 + a, 18 - b, 18 + b; fl.append(y); t = k.storey(x0, z0, x1, z1, y, h, 1, 2, 3 if i else 4, posts=True, loops=False, bars='white_stained_glass_pane')
        if i:                                                           # a gallery with a red rail round it
            for f, n, at in k.sides(x0, z0, x1, z1):
                for q in range(-1, n + 2): x, z = at(q, 1); g.set(x, y, z, D.b); g.set(x, y + 1, z, DO)
                for q in range(0, n + 1, 4): x, z = at(q, 1); g.set(x, y + h - 1, z, lantern('lantern', True)); g.set(x, y + h, z, D.b)
        na, nb = (lev[i + 1][:2] if i < 2 else (2, 2)); k.sweep(x0, z0, x1, z1, t, 2, curl=0.4, top=2 + min(a - na, b - nb) - (1 if i < 2 else 0), reach=5, rise=.6); y = t + 2
    t = k.storey(28, 16, 32, 20, y, 4, 1, 2, 2, posts=True, loops=False, bars='red_stained_glass_pane'); r = k.sweep(28, 16, 32, 20, t, 2, curl=0.48, rise=.9, reach=4); [g.set(30, r + 1 + i, 18, s) for i, s in enumerate(('gold_block', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]'))]
    for x in range(26, 35):                                             # the porch under a bowed gable
        for z in range(27, 31): g.set(x, 0, z, '#quoin')
    for x in (26, 34): [g.set(x, y, 30, k.log()) for y in range(1, 6)]; g.set(x, 4, 31, lantern('lantern', True)); g.set(x, 5, 31, k.log('z'))
    k.hafu(30, 6, 30, 'south', 5, 6, kara=True)
    for x in range(26, 35): g.set(x, 5, 30, k.log('x')); 
    for x in (29, 30, 31): [g.set(x, y, 26, AIR) for y in (2, 3, 4)]; g.set(x, 1, 27, Mat('quoin').st('north'))
    noren(k, 28, 32, 4, 27, 'blue'); k.start = (30, 2, 24)
    k.stairs(20, 12, 1, fl[1], 'east'); k.stairs(38, 14, fl[1], fl[2], 'west') if False else k.stairs(36, 13, fl[1], fl[2], 'west'); 
    k.pavement(15, 28, 45, 34); lamp(k, 24, 33); lamp(k, 36, 33)
    for dx in range(0, 7):                                              # an open bath beside it
        for dz in range(0, 5):
            e = dx in (0, 6) or dz in (0, 4); g.set(38 + dx, 0, 29 + dz, 'andesite' if e else 'water[level=0]'); g.put(38 + dx, 1, 29 + dz, 'andesite_slab[type=bottom,waterlogged=false]') if e and (dx + dz) % 2 else None
    g.set(41, 1, 28, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); k.tree(17, 32, 0, 'pine', 6, 3); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 27); g = k.g; D = Mat('wood')                  # the guards' row house on its stone foot, the hall for practice at its end
    k.ishi(16, 14, 34, 23, 0, 2, 1, corner='quoin', top='#floor'); t = k.storey(16, 14, 34, 23, 2, 5, 2, 2, 5); k.sweep(16, 14, 34, 23, t, 2, curl=0.32, gable='x', reach=5)
    k.ishi(35, 12, 45, 25, 0, 2, 1, corner='quoin', top='#floor'); t = k.storey(35, 12, 45, 25, 2, 7, 2, 3, 5); r = k.sweep(35, 12, 45, 25, t, 3, curl=0.4, gable='z', reach=6, rise=.62); k.hafu(40, t + 1, 27, 'south', 3, 4)
    for z in range(17, 20): [g.set(x, y, z, AIR) for x in (34, 35) for y in (3, 4, 5)]
    for x in (39, 40, 41): [g.set(x, y, 25, AIR) for y in (3, 4, 5)]; g.set(x, 2, 26, Mat('quoin').b); g.set(x, 1, 26, '#base'); g.set(x, 2, 27, Mat('quoin').st('north')); g.set(x, 1, 27, '#base'); g.set(x, 1, 28, Mat('quoin').st('north'))
    for x in (38, 42): [g.set(x, y, 26, k.log()) for y in range(1, 7)]; g.set(x, 6, 27, k.log('z')); g.set(x, 5, 27, lantern('lantern', True))
    k.start = (40, 3, 23); k.pavement(14, 26, 47, 34)
    for x in (18, 22, 26): g.put(x, 1, 27, 'hay_block[axis=y]'); g.put(x, 2, 27, 'target')
    for x in (30, 31, 32): g.put(x, 1, 31, k.wsb('top')); g.put(x, 2, 31, 'iron_bars')
    for x in (15, 28): g.set(x, 1, 32, k.log()); [g.set(x, y, 32, DO) for y in (2, 3, 4)]; [g.set(x, y, 33, 'blue_wool' if y < 5 else 'white_wool') for y in (3, 4, 5)]; g.set(x, 5, 32, DO)
    lamp(k, 36, 32); lamp(k, 44, 32); return k, k.furnish()


def tower(P):
    k = H('tower', P, 28); g = k.g; T = Mat('trim'); R = '#wood'  # the pagoda, five roofs one over another
    k.ishi(22, 16, 38, 32, 0, 2, 1, corner='quoin', top='#quoin'); y = 2; fl = []
    for i, a in enumerate((4, 4, 4, 3, 3)):
        h = 5 if i == 0 else 4; x0, x1, z0, z1 = 30 - a, 30 + a, 24 - a, 24 + a; fl.append(y)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1); post = (x - x0) % (a if a < 5 else 5) == 0 and z in (z0, z1) or (z - z0) % (a if a < 5 else 5) == 0 and x in (x0, x1); m = abs(x - 30) if z in (z0, z1) else abs(z - 24)
                for q in range(h + 1): g.set(x, y + q, z, (k.log() if post else '#floor' if q == 0 else R if q == h else '#boards' if q == h - 1 else 'dark_oak_fence' if m < 3 and 0 < q else '#wall') if e else '#floor' if q == 0 else AIR)
        for f, n, at in k.sides(x0, z0, x1, z1):                        # brackets, a red rail
            for q in range(-1, n + 2):
                x, z = at(q, 1); g.put(x, y + h, z, k.wst(OPP[f], 'top'))
                if i: g.put(x, y + 1, z, 'mangrove_fence') if False else None
        last = i == 4; k.sweep(x0, z0, x1, z1, y + h, 4, curl=0.36, rise=.5 if not last else .75, top=None if last else 4, reach=5, bend=.02 if not last else .04, under='#beam'); y += h + 2 if not last else h
    top = max(q[1] for q, s in g.c.items() if q[0] == 30 and q[2] == 24 and s != AIR)
    for i, s in enumerate(('gold_block', 'chain[axis=y,waterlogged=false]', 'gold_block', 'chain[axis=y,waterlogged=false]', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]')): g.set(30, top + 1 + i, 24, s)
    for x in (29, 30, 31): [g.set(x, q, 28, AIR) for q in (3, 4, 5)]; g.set(x, 2, 33, Mat('quoin').st('north')); g.set(x, 1, 33, '#base'); g.set(x, 1, 34, Mat('quoin').st('north')); g.set(x, 0, 34, '#base'); g.set(x, 0, 33, '#base')
    for i in range(4):
        s = 'south' if i % 2 == 0 else 'north'; z = 22 if i % 2 == 0 else 26
        for q in range(fl[i] + 1, fl[i + 1] + 1): g.set(28, q, z, S('ladder', facing=s, waterlogged='false')); g.set(28, q, z + (-1 if s == 'south' else 1), k.log())
        g.set(28, fl[i + 1] + 1, z, AIR); g.set(28, fl[i + 1] + 2, z, AIR)
    lamp(k, 24, 34) if False else None; lamp(k, 23, 31, 2); lamp(k, 37, 31, 2); lamp(k, 23, 17, 2); lamp(k, 37, 17, 2); k.start = (30, 3, 27); return k, k.furnish()


def gate(P):
    k = H('gate', P, 29); g = k.g; D = Mat('wood')                      # the gate of the turret kind: two stone feet, a house across them
    for s in (-1, 1): k.ishi(*((17, 18, 26, 27) if s < 0 else (34, 18, 43, 27)), 0, 7, 2, corner='quoin', sides='nsw' if s < 0 else 'nse')
    for z in range(15, 31):
        for q in range(-3, 4):
            g.set(30 + q, 0, z, '#pave')
            for y in range(1, 7): g.set(30 + q, y, z, AIR)
        if 18 <= z <= 27: [g.set(30 + q, y, z, k.log()) for q in (-3, 3) for y in range(1, 7)] if z % 3 == 0 else None
    for z in range(18, 28):
        for q in range(-3, 4): g.set(30 + q, 7, z, k.log('x') if z % 3 == 0 else D.b)
    t = k.storey(18, 18, 42, 27, 7, 5, 2, 2, 5); r = k.sweep(18, 18, 42, 27, t, 3, curl=0.44, gable='x', reach=5); k.hafu(30, t + 1, 29, 'south', 4, 5, kara=True)
    for x in range(27, 34): g.set(x, 6, 27, k.log('x')); g.set(x, 6, 18, k.log('x'))
    for x in (27, 33): g.set(x, 5, 28, lantern('lantern', True)); g.set(x, 6, 28, k.log('z'))
    for f in (-1, 1): [g.set(30 + f * 7 + q, y, 28, 'red_wool' if q else 'white_wool') for q in (0,) for y in range(3, 7)] if False else None
    k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 30); g = k.g                                     # a turret on the wall's corner
    k.ishi(24, 18, 36, 30, 0, 6, 2, corner='quoin'); t = k.storey(25, 19, 35, 29, 6, 4, 2, 1, 5); k.sweep(25, 19, 35, 29, t, 2, curl=0.4, top=4, reach=5); t2 = k.storey(27, 21, 33, 27, t + 2, 4, 1, 2, 3); k.sweep(27, 21, 33, 27, t2, 2, curl=0.4, gable='x', reach=4)
    for z in range(26, 34):
        for q in (-1, 0, 1): [g.set(30 + q, y, z, AIR) for y in range(1, 4)]; g.set(30 + q, 0, z, '#pave')
    for x in range(28, 33):
        for z in range(22, 27): [g.set(x, y, z, AIR if y else '#pave') for y in range(0, 6)]
    for a, b in ((0, 6), (6, t + 2)): k.up(28, 22, a, b, 'south')
    for y in range(1, t + 3): g.set(28, y, 21, '#base' if y < 6 else D_(k)) if is_open(g.get(28, y, 21)) else None
    k.start = (30, 1, 25); return k, k.furnish(FULL['tower'])


def D_(k): return k.log()


def bast(P): return bastion(H('bastion', P, 21), 'sq', 'base', 'quoin', crown='wall')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_wa': town}
