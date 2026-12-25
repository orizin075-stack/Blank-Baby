"""town_snow.py (r114): the North's town, after Kizhi and Suzdal: houses of logs laid crosswise at the corners, on a stone foot out of the snow; carved boards about the windows, a covered stair, roofs like barrels and tents; snow lies on them."""
from townkit import *  # noqa: F401,F403

LG, ST_ = 'spruce_log', 'stripped_spruce_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(flowers=('white_tulip', 'blue_orchid', 'fern'), bush=None, weed='fern', bloom=('fern',), yard=('snow_block', 'snow_block', 'podzol'), pile='spruce_log', st='spruce_stairs', slab='spruce_slab'); P.update(k)
    return House(nm, P, seed, wall=('spruce_planks', dict(foot=0)), white=('snow_block calcite smooth_quartz polished_diorite light_gray_concrete_powder', dict(base=.15, cloud=.5, foot=5, eave=.35)), brick=('bricks bricks terracotta granite', dict(base=.3, cloud=.6, foot=3, eave=.25)),
                 base=('smooth_stone polished_andesite stone cobblestone stone_bricks', dict(base=.35, cloud=.8, foot=4, scale=4)), trim=('smooth_quartz quartz_block polished_diorite', dict(base=.2, cloud=.6, foot=0, eave=.3)), roof=('smooth_quartz smooth_quartz spruce_planks spruce_planks dark_oak_planks dark_oak_planks', dict(base=.42, cloud=1.1, foot=0, scale=5, eave=.1)),
                 tile=('oxidized_cut_copper prismarine_bricks dark_prismarine dark_prismarine', dict(base=.45, cloud=.8, foot=0, scale=4, eave=.1)), ridge=('smooth_quartz spruce_planks', dict(foot=0, base=.4, cloud=1.1)), blue=('blue_concrete lapis_block', dict(foot=0)), sky=('light_blue_concrete', dict(foot=0)), red=('red_concrete red_nether_bricks', dict(foot=0)), gold=('gold_block raw_gold_block', dict(foot=0, base=.1)),
                 floor=('spruce_planks', dict(foot=0)), glass=('light_blue_stained_glass_pane', dict()), flue=('bricks granite bricks stone_bricks', dict(cloud=.8)), pave=('snow_block light_gray_concrete_powder smooth_stone andesite cobblestone', dict(base=.45, cloud=1., foot=0, scale=3)))


def carved(k, x, y, z, f, w=1, col='white'):
    """A window with carved boards about it: white below and at the sides, a little gable in the country's blue over it."""
    g = k.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); inn = OPP[f]; a, b = ('east', 'west') if sx else ('south', 'north')
    for q in range(w):
        for v in (0, 1): g.set(x + sx * q, y + v, z + sz * q, '#glass')
    for q in range(-1, w + 1):
        p, r = x + sx * q + dx, z + sz * q + dz
        if q in (-1, w): [g.put(p, y + v, r, k.tr(f, w='birch_trapdoor')) for v in (0, 1)]
        g.put(p, y - 1, r, Mat('trim').up(inn)); g.put(p, y + 2, r, Mat('trim').sb('bottom') if q in (-1, w) else Mat('trim').b if w == 1 else Mat('trim').st(a if q == 0 else b))


def logs(k, x0, z0, x1, z1, y0, h, win=(), floor=True, ends=True, strip=False):
    """Logs laid round and round, their ends crossed at the corners."""
    g = k.g; w = ST_ if strip else LG
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for q in range(h + 1): g.set(x, y0 + q, z, ('%s[axis=%s]' % (w, 'x' if z in (z0, z1) and not (x in (x0, x1) and q % 2) else 'z')) if d == 0 else '#floor' if q in (0, h) else AIR)
    if ends:
        for x, dx in ((x0, -1), (x1, 1)):
            for z, dz in ((z0, -1), (z1, 1)):
                for q in range(h + 1): g.put(x + (dx if q % 2 == 0 else 0), y0 + q, z + (dz if q % 2 else 0), '%s[axis=%s]' % (w, 'x' if q % 2 == 0 else 'z'))
    for f, u, y, *r in win:
        q = [q for q in k.sides(x0, z0, x1, z1) if q[0][0] == f][0]; x, z = q[2](u, 0); ww = (r or [1])[0]
        if q[0] in ('north', 'east') and ww > 1: x, z = q[2](u + ww - 1, 0)
        carved(k, x, y, z, q[0], ww)
    return y0 + h


def foot(k, x0, z0, x1, z1, h=2):
    k.plinth(x0, z0, x1, z1, h)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): k.g.set(x, h, z, '#base' if x in (x0, x1) or z in (z0, z1) else '#floor'); [k.g.set(x, y, z, '#base') for y in range(1, h)]


def gable(k, x0, z0, x1, z1, y, axis='z', pitch=1.25, over=2, end=2, role='roof', carve=True, win=True):
    """A steep roof whose front is hung with carved white boards, a round window in it."""
    top = k.saddle(x0, z0, x1, z1, y, axis, pitch, over, end, role, flare=1, edge='birch_stairs' if False else 'smooth_quartz_stairs', frame=False, window=False, fill='#wall')
    if win and axis == 'z':
        m = (x0 + x1) // 2; carved(k, m, y + 3, z1, 'south'); [k.g.put(x, y + 1, z1 + 1, Mat('trim').up('north')) for x in range(x0, x1 + 1)]
    return top


def bochka(k, x0, z0, x1, z1, y, axis='z', role='tile', end=1, rise=1.0):
    """A roof like a barrel with a keel."""
    H = {}; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); m = (v0 + v1) / 2; half = (v1 - v0) / 2 + 1
    for u in range(u0 - end, u1 + end + 1):
        for v in range(v0 - 1, v1 + 2):
            t = abs(v - m) / half; h = (half * .98 * max(0, 1 - t ** 2.2) ** .5 + max(0, 1.8 - abs(v - m)) * .9) * rise; H[(u, v) if axis == 'x' else (v, u)] = 1 + round(h * 2) / 2
    k.field(H, role, y)
    for u, du in ((u0, -1), (u1, 1)):
        for v in range(v0, v1 + 1):
            t = H[(u, v) if axis == 'x' else (v, u)]
            for q in range(1, int(math.ceil(t)) - 1): x, z = (u, v) if axis == 'x' else (v, u); k.g.put(x, y + q, z, '#wall')
            if end:
                x, z = (u + du * end, v) if axis == 'x' else (v, u + du * end); q = math.ceil(t) - 1; k.g.set(x, y + q, z, '#trim' if t == int(t) else '#trim|sb|bottom'); k.g.set(x, y + q - 1, z, '#trim') if q > 0 else None
    return y + math.ceil(max(H.values()))


def tent(k, cx, cz, r, y, h, onion=True, role='tile', shape='oct'):
    k.spire(cx, cz, r, y, h, role, shape=shape, flare=1.3, tip=('#white',)); t = y + h + 1
    return k.onion(cx, cz, 2, t, 4, 'gold' if onion == 'gold' else 'blue' if onion else role, None if onion == 'gold' else 'white', neck=.8) if onion else t


def porch(k, x, z, y, n=3, f='south', roof=True):
    """A covered stair to a door that stands high: x, z the door, y its floor."""
    g = k.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for d in range(1, 3):
        for q in range(-1, 2): g.set(x + sx * q + dx * d, y, z + sz * q + dz * d, '#floor'); [g.set(x + sx * q + dx * d, v, z + sz * q + dz * d, '#base') for v in range(0, y)]; [g.set(x + sx * q + dx * d, y + v, z + sz * q + dz * d, AIR) for v in (1, 2, 3)]
    for i in range(y):
        for q in range(-1, 2):
            a, b = x + sx * q + dx * (3 + i), z + sz * q + dz * (3 + i); g.set(a, y - i, b, k.wst(OPP[f])); [g.set(a, v, b, '#base') for v in range(0, y - i)]; [g.set(a, y - i + v, b, AIR) for v in (1, 2, 3)]
    for q in (-2, 2):
        for d in range(1, 3 + y):
            a, b = x + sx * q + dx * d, z + sz * q + dz * d; yy = y if d < 3 else y - d + 3; g.set(a, 0, b, '#base'); [g.put(a, v, b, '#base') for v in range(1, yy + 1)]; g.set(a, yy + 1, b, 'spruce_fence' if d not in (2, 2 + y) else ST_ + '[axis=y]')
        for v in range(1, 4): g.set(x + sx * q + dx * 2, y + v, z + sz * q + dz * 2, ST_ + '[axis=y]')
    if roof:
        for d in range(1, 4):
            for q in range(-3, 4): h = y + 4 + (3 - abs(q)) * .5; v = math.ceil(h); a, b = x + sx * q + dx * d, z + sz * q + dz * d; g.set(a, v, b, '#roof' if h == int(h) else '#roof|sb|bottom')
        for q in range(-2, 3): g.set(x + sx * q + dx * 3, y + 4 + (0 if abs(q) > 1 else 0), z + sz * q + dz * 3, '#trim|sb|top'); 
        g.set(x + sx * 1 + dx * 2, y + 3, z + sz * 1 + dz * 2, lantern('lantern', True))


def dr(k, x, y, z, f='south'):
    g = k.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); k.door(x, y, z, f, False)
    for q in (-1, 1): [g.set(x + sx * q, y + v, z + sz * q, ST_ + '[axis=y]') for v in (0, 1)]
    for q in (-1, 0, 1): g.set(x + sx * q, y + 2, z + sz * q, '%s[axis=%s]' % (ST_, 'x' if sx else 'z')); 


def home_1(P):
    k = H('home_1', P, 61); g = k.g
    foot(k, 24, 14, 36, 24, 2); logs(k, 24, 14, 36, 24, 2, 5, [('s', 2, 4), ('s', 10, 4), ('w', 3, 4), ('w', 7, 4), ('e', 3, 4), ('e', 7, 4), ('n', 6, 4)]); gable(k, 24, 14, 36, 24, 7, 'z', 1.25)
    dr(k, 30, 3, 24); porch(k, 30, 24, 2); k.stairs(26, 16, 2, 7, 'east'); k.stack(33, 17, 7, 18, (2, 2)); k.start = (30, 3, 22)
    k.yard(20, 25, 40, 31, fence='spruce_fence', gap={(x, 31) for x in (29, 30, 31)}); k.pavement(29, 29, 31, 31); k.woodpile(38, 16, 6, 'z', 3); k.tree(23, 28, 0, 'spruce', 8, 2.6); k.barrels(36, 27, n=3); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 62); g = k.g                                     # two floors under one long roof, a gallery across the front, the beasts' yard under the same roof behind
    foot(k, 23, 10, 37, 26, 1); logs(k, 23, 10, 37, 26, 1, 5, [('s', 2, 3), ('s', 11, 3, 2), ('w', 4, 3), ('w', 12, 3), ('e', 4, 3), ('e', 12, 3)]); logs(k, 23, 10, 37, 26, 6, 4, [('s', 2, 8), ('s', 6, 8, 2), ('s', 12, 8), ('w', 4, 8), ('w', 12, 8), ('e', 4, 8), ('e', 12, 8)], strip=True)
    for x in range(22, 39):                                             # the gallery
        for z in (27, 28): g.set(x, 6, z, '#floor')
        g.set(x, 7, 28, 'spruce_fence'); g.put(x, 5, 28, '#trim|st|north|top')
        if (x - 22) % 4 == 0: [g.set(x, y, 28, ST_ + '[axis=y]') for y in list(range(1, 6)) + [8, 9, 10]]; g.set(x, 0, 28, '#base')
    top = gable(k, 23, 10, 37, 28, 10, 'z', 1.25, 2, 1)
    dr(k, 28, 2, 26); g.set(28, 1, 27, '#base|st|north|bottom'); g.set(28, 0, 27, '#base'); k.door(33, 7, 26, 'south', False, main=False) if False else None; [g.set(29, y, 26, AIR) for y in (7, 8)]; k.start = (28, 2, 24)
    k.stairs(25, 12, 1, 6, 'east'); k.stairs(34, 14, 6, 10, 'west'); k.stack(33, 14, 10, 24, (2, 2)); k.pavement(21, 27, 39, 32); k.woodpile(32, 30, 5, 'x', 3); k.barrels(24, 30, n=3); k.bench(26, 27, 'south', 2) if False else None; k.lamp(21, 31, 0); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 63); g = k.g                                     # a boyar's: a hall under a barrel roof, a tower under a tent, a covered stair between them
    foot(k, 18, 12, 31, 26, 2); logs(k, 18, 12, 31, 26, 2, 5, [('w', 3, 4), ('w', 10, 4), ('s', 3, 4, 2), ('s', 9, 4, 2), ('n', 4, 4), ('n', 9, 4)]); logs(k, 18, 12, 31, 26, 7, 4, [('w', 3, 9), ('w', 10, 9), ('s', 3, 9, 2), ('s', 9, 9, 2)], strip=True); bochka(k, 18, 12, 31, 26, 11, 'z', 'tile', 1)
    carved(k, 24, 13, 26, 'south', 2)
    foot(k, 34, 12, 43, 21, 2); logs(k, 34, 12, 43, 21, 2, 6, [('e', 4, 4, 2), ('s', 4, 4, 2), ('n', 4, 4, 2)]); logs(k, 33, 11, 44, 22, 8, 5, [(f, 5, 10, 2) for f in 'nse'], strip=True); tent(k, 38.5 if False else 38, 16, 6, 13, 11, 'gold', 'roof', 'sq')
    for z in range(14, 20):                                             # the passage from the one to the other
        for x in (31, 32, 33, 34): [g.set(x, y, z, '#base' if y < 2 else '#floor' if y == 2 else AIR if 15 <= z <= 18 and y < 6 else ST_ + '[axis=x]') for y in range(0, 7)]
    for x in (32, 33): [g.set(x, 7, z, '#roof') for z in range(13, 21)]
    dr(k, 25, 3, 26); 
    for x in range(20, 30): [g.set(x, y, z, AIR) for z in () for y in ()]
    porch(k, 25, 26, 2); k.start = (25, 3, 24); k.stairs(20, 14, 2, 7, 'east'); k.up(41, 13, 2, 8, 'south')
    k.yard(17, 27, 45, 34, fence='spruce_fence', gap={(x, 34) for x in (24, 25, 26)}); k.pavement(24, 31, 26, 34); k.tree(39, 29, 0, 'spruce', 11, 3.4); k.tree(19, 31, 0, 'spruce', 7, 2.4); k.woodpile(33, 24, 6, 'x', 3); k.barrels(30, 30, n=3); k.lamp(28, 33, 0); return k, k.furnish()


def store(P):
    k = H('store', P, 64); g = k.g                                      # a barn on its stones, wide doors, sledges and logs before it
    foot(k, 20, 13, 40, 25, 1); logs(k, 20, 13, 40, 25, 1, 6, [('w', 6, 5), ('e', 6, 5)]); k.saddle(20, 13, 40, 25, 7, 'x', 1.0, 3, 2, edge='smooth_quartz_stairs', frame=False, flare=1); k.gablet(30, 25, 'south', 2, 3, 6, edge='smooth_quartz_stairs')
    for x in range(27, 34): [g.set(x, y, 25, ST_ + '[axis=y]' if x in (27, 33) else ST_ + '[axis=x]' if y == 6 else AIR) for y in range(1, 7)]; g.set(x, 1, 26, '#base|st|north|bottom') if 27 < x < 33 else None; g.set(x, 1, 25, '#floor'); g.set(x, 0, 26, '#base')
    for x in (26, 34): [g.set(x, y, 26, k.tr('south', w='birch_trapdoor')) for y in range(2, 6)]
    k.start = (30, 2, 23); k.pavement(18, 27, 42, 33); k.woodpile(19, 29, 6, 'x', 4); k.barrels(35, 29, n=4); [g.put(x, 1, 31, k.wsb('top')) for x in range(29, 33)]; g.put(30, 2, 31, 'hay_block[axis=x]'); g.put(31, 2, 31, 'hay_block[axis=x]'); g.put(33, 1, 31, k.tr('east')); k.lamp(41, 32, 0); k.up(22, 15, 1, 7, 'south'); return k, k.furnish()


def forge(P):
    k = H('forge', P, 65); g = k.g                                      # stone below, logs over it, a broad flue between house and shop
    k.plinth(18, 13, 30, 25, 5); logs(k, 18, 13, 30, 25, 5, 4, [('s', 3, 7), ('s', 8, 7, 2), ('w', 3, 7), ('w', 8, 7), ('n', 4, 7)], strip=True); gable(k, 18, 13, 30, 25, 9, 'z', 1.25, 2, 1); dr(k, 26, 1, 25); g.set(26, 1, 26, AIR); g.set(26, 2, 26, AIR); g.set(26, 0, 26, '#base'); [g.set(x, 3, 25, 'iron_bars') for x in (20, 21, 22)]
    for x in range(31, 45):
        for z in range(13, 27): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
        [g.set(x, y, 13, '#base') for y in range(1, 6)]
    for x in (31, 36, 40, 44):
        for z in (13, 19, 26): [g.set(x, y, z, LG + '[axis=y]') for y in range(1, 6)] if z != 19 or x in (44,) else None
    for x in range(31, 45): g.set(x, 5, 26, LG + '[axis=x]')
    for z in range(13, 27): g.set(44, 5, z, LG + '[axis=z]')
    k.saddle(31, 13, 44, 26, 5, 'x', .9, 2, 1, edge='smooth_quartz_stairs', frame=False, ends=(False, True), flare=1); k.stack(33, 11, 0, 19, (4, 3), 'flue', cap=True)
    for x in range(33, 38): g.set(x, 1, 14, 'blast_furnace[facing=south,lit=true]' if x in (33, 37) else 'lava_cauldron' if x == 35 else 'bricks'); g.set(x, 2, 14, 'bricks'); g.set(x, 3, 14, 'bricks')
    for x, z, s in ((36, 18, 'anvil[facing=east]'), (40, 21, 'anvil[facing=north]'), (33, 22, 'smithing_table'), (42, 17, 'grindstone[face=floor,facing=south]'), (38, 23, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for z in (16, 17, 18): [g.set(x, y, z, AIR) for x in (30, 31) for y in (1, 2, 3)]; g.set(30, 0, z, '#floor')
    k.start = (26, 1, 23); k.stairs(20, 15, 0, 5, 'east'); k.pavement(16, 26, 46, 32); g.put(32, 1, 29, 'water_cauldron[level=3]'); k.barrels(41, 29, n=3); k.woodpile(18, 28, 5, 'x', 3); k.lamp(29, 31, 0); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 66); g = k.g                                     # a palace of logs, every part under another roof
    foot(k, 17, 10, 43, 24, 2); logs(k, 17, 10, 43, 24, 2, 6, [('s', 3, 4, 2), ('s', 8, 4, 2), ('s', 17, 4, 2), ('s', 22, 4, 2), ('w', 4, 4), ('w', 10, 4), ('e', 4, 4), ('e', 10, 4), ('n', 5, 4, 2), ('n', 12, 4, 2), ('n', 19, 4, 2)]); logs(k, 17, 10, 43, 24, 8, 4, [('s', 3, 10, 2), ('s', 8, 10, 2), ('s', 17, 10, 2), ('s', 22, 10, 2), ('w', 4, 10), ('w', 10, 10), ('e', 4, 10), ('e', 10, 10)], strip=True)
    k.saddle(17, 10, 43, 24, 12, 'x', 1.0, 2, 1, edge='smooth_quartz_stairs', frame=False, flare=1, window=False)
    logs(k, 25, 18, 35, 25, 8, 9, [('s', 2, 11), ('s', 5, 11), ('s', 8, 11), ('s', 5, 14)], strip=True); bochka(k, 25, 16, 35, 25, 17, 'z', 'tile', 1); carved(k, 30, 19, 25, 'south')
    for x in range(26, 35): [g.set(x, y, 18, AIR) for y in (9, 10, 11)]; [g.set(x, 12, z, '#floor') for z in range(19, 25)]; [g.set(x, y, z, AIR) for z in range(19, 25) for y in (9, 10, 11)]
    logs(k, 38, 20, 46, 28, 0, 1) if False else None
    foot(k, 38, 19, 46, 27, 2); logs(k, 38, 19, 46, 27, 2, 12, [('s', 4, 5), ('e', 4, 5), ('s', 4, 10), ('e', 4, 10), ('w', 7, 10)]); [g.set(x, 8, z, '#floor') for x in range(39, 46) for z in range(20, 27)]; tent(k, 42, 23, 5, 14, 11, True, 'tile', 'oct')
    for y0 in (2, 8): [g.set(x, y0 + v, z, AIR) for x in (38, 39, 40, 41, 42) for z in (21, 22) for v in (1, 2, 3)]; [g.set(x, y0, z, '#floor') for x in (38, 39, 40, 41, 42, 43) for z in (21, 22, 23, 24)]
    dr(k, 30, 3, 24); [g.set(30, y, 25, AIR) for y in (3, 4, 5)]
    for x in range(25, 36): [g.set(x, y, 25, AIR) for y in range(3, 8)]; g.set(x, 7, 25, ST_ + '[axis=x]'); g.set(x, 8, 25, ST_ + '[axis=x]')
    porch(k, 30, 25, 2, roof=False); [g.set(x, y, 26 + 1, ST_ + '[axis=y]') for x in (25, 35) for y in range(1, 8)]; g.set(30, 2, 25, '#floor'); [g.set(x, 2, 25, '#floor') for x in range(26, 35)]
    k.start = (30, 3, 22); k.stairs(19, 12, 2, 8, 'east'); k.stairs(36, 12, 8, 12, 'west'); k.stack(22, 13, 12, 25, (2, 2)); k.pavement(16, 26, 47, 34); k.table(19, 30, 22, 30, 1); k.table(35, 31, 38, 31, 1); k.lamp(24, 33, 0); k.lamp(41, 33, 0); k.barrels(18, 27, n=4); k.table(34, 20, 36, 20, 3); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 67); g = k.g                                   # a long hall of the prince's men, a watch-house at its end, a stockade about the drill yard
    foot(k, 16, 12, 36, 22, 1); logs(k, 16, 12, 36, 22, 1, 5, [('s', 3, 3, 2), ('s', 14, 3, 2), ('n', 3, 3, 2), ('n', 9, 3, 2), ('n', 15, 3, 2), ('w', 5, 3)]); logs(k, 16, 12, 36, 22, 6, 4, [('s', 3, 8), ('s', 7, 8), ('s', 13, 8), ('s', 17, 8), ('n', 5, 8), ('n', 14, 8), ('w', 5, 8)], strip=True); k.saddle(16, 12, 36, 22, 10, 'x', 1.0, 2, 1, edge='smooth_quartz_stairs', frame=False, flare=1); k.gablet(26, 21, 'south', 1, 2, 5, edge='smooth_quartz_stairs')
    foot(k, 38, 13, 46, 21, 1); logs(k, 38, 13, 46, 21, 1, 9, [('s', 4, 4), ('e', 4, 4), ('e', 4, 7), ('s', 4, 7)]); logs(k, 37, 12, 47, 22, 10, 4, [(f, u, 12) for f in 'nsew' for u in (3, 7)], strip=True); tent(k, 42, 17, 5, 14, 10, False, 'roof', 'sq'); [g.set(x, 6, z, '#floor') for x in range(39, 46) for z in range(14, 21)]
    for y0 in (1, 6): [g.set(x, y0 + v, z, AIR) for x in (36, 37, 38) for z in (16, 17) for v in (1, 2, 3)]; [g.set(37, y0 + v, z, ST_ + '[axis=x]') for z in (15, 18) for v in range(0, 5)]; [g.set(37, y0 + 4, z, ST_ + '[axis=x]') for z in (16, 17)]; [g.set(x, y0, z, '#floor') for x in (36, 37, 38) for z in (16, 17)]
    [g.set(37, 0, z, '#base') for z in range(15, 19)]
    dr(k, 26, 2, 22); g.set(26, 1, 23, '#base|st|north|bottom'); g.set(26, 0, 23, '#base'); k.start = (26, 2, 20); k.stairs(18, 14, 1, 6, 'east'); k.up(44, 14, 1, 6, 'south'); k.up(41, 14, 6, 10, 'south')
    k.pavement(15, 23, 48, 34)
    for x in range(15, 49):                                             # the stockade
        if not 23 <= x <= 29: [g.set(x, y, 34, LG + '[axis=y]') for y in range(1, 3 + (x % 2))]
    for z in range(26, 34): [g.set(x, y, z, LG + '[axis=y]') for x in (15, 48) for y in range(1, 3 + (z % 2))]
    [(g.put(x, 1, 30, 'hay_block[axis=y]'), g.put(x, 2, 30, 'target')) for x in (18, 21)]; [(g.put(x, 1, 30, k.wsb('top')), g.put(x, 2, 30, 'iron_bars')) for x in (38, 39, 41)]; k.woodpile(32, 26, 4, 'x', 2); k.lamp(23, 33, 0); k.lamp(29, 33, 0); return k, k.furnish()


def tower(P):
    k = H('tower', P, 68); g = k.g                                      # the bell tower: a square below, eight sides above, a stage for the bells, a tent and a gilded bulb
    foot(k, 24, 18, 36, 30, 1); logs(k, 24, 18, 36, 30, 1, 9, [(f, u, 4) for f in 'nwe' for u in (3, 9)] + [('s', 6, 7)]); [g.set(x, 6, z, '#floor') for x in range(25, 36) for z in range(19, 30)]
    H_ = {}
    for x in range(22, 39):
        for z in range(16, 33):
            d = min(x - 22, 38 - x, z - 16, 32 - z)
            if d < 4: H_[(x, z)] = 1 + d
    k.field(H_, 'roof', 10); D = metric('oct')
    for y in range(11, 25):
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                d = D(dx, dz)
                if d <= 5.3: g.set(30 + dx, y, 24 + dz, '#floor' if y in (11, 17, 23) and d < 4.4 else ('%s[axis=%s]' % (ST_ if y in (11, 17, 23) else LG, 'x' if abs(dz) >= abs(dx) else 'z')) if d > 4.4 else AIR)
    for f, (dx, dz) in DIRS.items():
        for y in (13, 19): carved(k, 30 + dx * 5, y, 24 + dz * 5, f)
    for y in range(24, 30):                                             # the bells
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = D(dx, dz)
                if d <= 6.3: g.set(30 + dx, y, 24 + dz, ('#floor' if y == 24 else '#trim') if y in (24, 29) else (ST_ + '[axis=y]' if (abs(dx), abs(dz)) in ((6, 2), (2, 6)) or abs(dx) == abs(dz) and d > 5 else 'spruce_fence' if y == 25 and d > 5.3 else AIR))
    tent(k, 30, 24, 6, 30, 14, 'gold', 'tile'); [g.set(30 + a, 28, 24 + b, 'bell[attachment=ceiling,facing=north,powered=false]') for a, b in ((0, 0), (2, 1), (-2, -1))]
    dr(k, 30, 2, 30); g.set(30, 1, 31, '#base|st|north|bottom'); g.set(30, 0, 31, '#base'); [g.set(30, y, 31, AIR) for y in (2, 3)]; k.start = (30, 2, 28)
    fl = [1, 6, 11, 17, 24]
    for i in range(4): k.up(28 if i % 2 else 32, 21 if i > 1 else 20, fl[i], fl[i + 1], 'south')
    for i in range(4): x = 28 if i % 2 else 32; z = 20 if i > 1 else 19; [g.set(x, y, z, ST_ + '[axis=y]') for y in range(fl[i] + 1, fl[i + 1] + 1)]
    k.pavement(22, 31, 38, 35); k.lamp(24, 34, 0); k.lamp(36, 34, 0); return k, k.furnish()


def gate(P):
    k = H('gate', P, 69); g = k.g                                       # a gate tower of logs with a chapel's bulbs over the way
    for s in (-1, 1): x0, x1 = (20, 26) if s < 0 else (34, 40); k.plinth(x0, 18, x1, 27, 3); logs(k, x0, 18, x1, 27, 3, 6, [('s', 3, 5), ('n', 3, 5)])
    for x in range(20, 41):
        for z in range(18, 28): g.set(x, 9, z, '#floor')
    for z in range(18, 28, 3): [g.set(x, 8, z, LG + '[axis=x]') for x in range(27, 34)]
    logs(k, 19, 17, 41, 28, 9, 5, [('s', 3, 11, 2), ('s', 8, 11), ('s', 13, 11), ('s', 17, 11, 2), ('n', 4, 11, 2), ('n', 16, 11, 2)], strip=True); k.saddle(19, 17, 41, 28, 14, 'x', 1., 2, 1, edge='smooth_quartz_stairs', frame=False, flare=1)
    logs(k, 26, 18, 34, 27, 14, 6, [('s', 4, 17), ('n', 4, 17)], strip=True); tent(k, 30, 22, 5, 20, 10, 'gold', 'tile', 'sq')
    for s in (-1, 1): k.onion(30 + s * 8, 22, 2, 20, 5, 'blue', 'white', neck=.8); [g.set(30 + s * 8 + a, y, 22 + b, '#white') for a in (-1, 0, 1) for b in (-1, 0, 1) for y in (17, 18, 19)]
    for z in range(16, 31):
        for q in range(-3, 4): g.set(30 + q, 0, z, '#pave') if abs(q) < 3 or 18 <= z <= 27 else None; [g.set(30 + q, y, z, AIR) for y in range(1, 8)]
    for z in (18, 27):
        for q in (-3, 3): [g.set(30 + q, y, z, ST_ + '[axis=y]') for y in range(1, 8)]
        for q in (-2, 2): g.set(30 + q, 7, z, k.wst('west' if q < 0 else 'east', 'top'))
    g.set(30, 7, 22, lantern('lantern', True)); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 70); g = k.g; D = metric('oct')
    for y in range(0, 17):
        r = 5 if y < 11 else 6
        for dx in range(-7, 8):
            for dz in range(-7, 8):
                d = D(dx, dz)
                if d <= r + .3: g.set(30 + dx, y, 24 + dz, '#floor' if y in (0, 5, 11) and d < r - .6 else ('#base' if y < 4 else '%s[axis=%s]' % (ST_ if y > 10 else LG, 'x' if abs(dz) >= abs(dx) else 'z')) if d > r - .6 else AIR); k.floors[(30 + dx, 24 + dz)] = 0
    for f, (dx, dz) in DIRS.items(): carved(k, 30 + dx * 6, 13, 24 + dz * 6, f); (carved(k, 30 + dx * 5, 7, 24 + dz * 5, f) if f != 'south' else None)
    tent(k, 30, 24, 6, 17, 12, False, 'roof', 'oct'); g.set(30, 30, 24, 'gold_block')
    dr(k, 30, 1, 29); g.set(30, 0, 30, '#base'); k.start = (30, 1, 27); k.up(32, 21, 0, 5, 'south'); k.up(28, 21, 5, 11, 'south'); [g.set(x, y, 20, LG + '[axis=y]') for x in (28, 32) for y in range(1, 12) if D(x - 30, -4) <= 5.3]; return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 61), 'oct', 'brick', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_snow': town}
