"""town_ice.py (r114): the ice country's town: houses with roofs like split crystal down to the ground, frames of quartz, walls of deep-sea stone; blades of blue ice between them, the light of the sea under the street."""
from townkit import *  # noqa: F401,F403
from grand_ice import blade

SL_, SS = 'spruce_log', 'stripped_spruce_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(log=SL_, st='spruce_stairs', slab='spruce_slab', plank='spruce_planks', trap='warped_trapdoor', fence='warped_fence', door='warped_door', flowers=None, bush=None, weed=None, bloom=(), yard=('snow_block', 'snow_block', 'packed_ice'), pile=SL_, lamp='soul_lantern'); P.update(k)
    k = House(nm, P, seed, wall=('prismarine_bricks dark_prismarine deepslate_tiles deepslate_bricks', dict(base=.35, cloud=.8, foot=5, eave=.25)), crys=('snow_block packed_ice packed_ice blue_ice', dict(base=.35, cloud=.9, foot=0, eave=0, scale=4)), base=('polished_deepslate deepslate_bricks deepslate_tiles', dict(base=.35, cloud=.8, foot=4, scale=4)),
              trim=('smooth_quartz quartz_block', dict(base=.2, cloud=.6, foot=0, eave=.3)), roof=('smooth_quartz prismarine_bricks prismarine_bricks dark_prismarine', dict(base=.4, cloud=1.05, foot=0, scale=4)), ridge=('smooth_quartz', dict(foot=0)), pale=('snow_block calcite packed_ice', dict(base=.3, cloud=.8, foot=0)), floor=('spruce_planks', dict(foot=0)), beam=('blue_ice', dict()),
              glass=('light_blue_stained_glass_pane', dict()), flue=('deepslate_bricks polished_deepslate', dict(foot=0)), pave=('snow_block packed_ice polished_diorite light_gray_concrete_powder', dict(base=.35, cloud=1.1, foot=0, scale=4)))
    k.ball = 'sea_lantern'; return k


def shard(k, x0, z0, x1, z1, y, axis='z', pitch=2.0, over=2, end=2, foot=0, **q):
    """A blade of a roof: steep, its edges of quartz, its point past the gable; ice stands on its ridge."""
    t = k.saddle(x0, z0, x1, z1, y, axis, pitch, over, end, flare=0, edge='smooth_quartz_stairs', frame=False, fill='#wall', **q); m = (x0 + x1) // 2 if axis == 'z' else (z0 + z1) // 2; a, b = (z0, z1) if axis == 'z' else (x0, x1)
    for u in range(a - end, b + end + 1, 2):
        h = 1 + int(2.2 * abs((u - (a + b) / 2) / ((b - a) / 2 + end)) ** 1.5 + .6)
        for v in range(1, h + 1): p = (m, t + v, u) if axis == 'z' else (u, t + v, m); k.g.set(*p, '#crys' if v < h else 'light_blue_stained_glass')
    return t


def body(k, x0, z0, x1, z1, h, y0=0, win=(), floors=(), post=4):
    """Dark stone between ribs of quartz, narrow lights."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z); k.floors[(x, z)] = 0
            for q in range(h + 1): g.set(x, y0 + q, z, ('#base' if q < 2 and y0 == 0 else '#trim' if q == h else '#wall') if d == 0 else '#floor' if q in (0, h) or q in floors else AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = k.posts(n, post)
        for q in P_:
            x, z = at(q, 1); [g.put(x, y0 + v, z, '#trim' if v > 1 or y0 else '#base') for v in range(h)]; g.put(x, y0 + h, z, Mat('trim').st(OPP[f]))
        for i in range(len(P_) - 1):
            if (f[0], i) in win or (f[0], '*') in win:
                m = (P_[i] + P_[i + 1]) // 2
                for base in [0] + list(floors):
                    top = min([v for v in floors if v > base] + [h]) - base
                    if top < 4: continue
                    for v in range(2, min(top, 5)): x, z = at(m, 0); g.set(x, y0 + base + v, z, '#glass')
                    x, z = at(m, 1); g.put(x, y0 + base + 1, z, Mat('trim').up(OPP[f])); g.put(x, y0 + base + min(top, 5), z, Mat('trim').up(OPP[f]))
    return y0 + h


def dr(k, x, z, y=1):
    g = k.g; k.door(x, y, z, 'south', False)
    for q in (-1, 1): [g.set(x + q, y + v, z, '#trim') for v in (0, 1, 2)]; g.set(x + q, y + 2, z + 1, lantern('soul_lantern', True)); g.set(x + q, y + 3, z + 1, '#trim')
    g.set(x, y + 2, z, '#trim'); g.set(x, y + 3, z, '#trim'); g.set(x, y + 3, z + 1, '#trim|st|north|top'); [g.set(x, y + v, z + 1, AIR) for v in (0, 1)]; g.set(x, y - 1, z + 1, '#base')


def ices(k, *at):
    for x, z, r, h, lean in at: blade(k, x, z, 0, r, h, lean)


def post(k, x, z):
    g = k.g; g.set(x, 0, z, '#pave'); g.set(x, 1, z, '#trim'); [g.set(x, y, z, '#crys') for y in (2, 3)]; g.set(x, 4, z, 'sea_lantern'); g.set(x, 5, z, '#trim|sb|bottom')


def home_1(P):
    k = H('home_1', P, 101); g = k.g                                    # a roof from the ground up, nothing else
    for x in range(24, 37):
        for z in range(15, 25): g.set(x, 0, z, '#floor'); k.floors[(x, z)] = 0
    shard(k, 24, 15, 36, 24, 0, 'z', 1.5, 1, 1, window=False)
    for z in (15, 24): [g.set(x, y, z, '#wall' if abs(x - 30) > 1 or y > 5 else '#glass' if y in (4, 5) else '#wall') for x in range(26, 35) for y in range(1, 8) if not g.empty(x, y + 1, z) and '#roof' not in (g.get(x, y, z) or '')]
    dr(k, 30, 24) if False else k.door(30, 1, 24, 'south', False); [g.set(30 + q, y, 24, '#trim') for q in (-1, 1) for y in (1, 2, 3)]; g.set(30, 3, 24, '#trim'); g.set(30, 1, 25, AIR); g.set(30, 2, 25, AIR); g.set(30, 0, 25, '#base'); k.start = (30, 1, 22); k.lim = (-20, 90); ices(k, (22, 27, 1, 6, (-.1, .1)), (38, 26, 1.2, 8, (.12, .1)), (39, 23, .8, 4, (.2, 0))); k.pavement(28, 26, 32, 29); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 102); g = k.g                                    # tall and narrow, two floors and a loft of ice
    body(k, 24, 13, 34, 24, 9, win={('s', 0), ('s', 2), ('w', '*'), ('e', '*')}, floors=(5,)); shard(k, 24, 13, 34, 24, 9, 'z', 2., 2, 2); dr(k, 29, 24); k.start = (29, 1, 22); k.stairs(26, 15, 0, 5, 'east'); k.up(32, 14, 5, 9, 'south')
    k.stack(26, 15, 9, 24, (1, 2)); ices(k, (21, 27, 1.2, 9, (-.12, .08)), (22, 24, .9, 5, (-.2, 0)), (37, 28, 1., 6, (.15, .1))); k.pavement(23, 25, 36, 31); post(k, 25, 30); post(k, 33, 30); k.barrels(32, 27, n=2); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 103); g = k.g                                    # three blades crossing: a great one, a lesser across it, a turret of ice
    body(k, 19, 13, 41, 23, 6, win={('s', 0), ('s', 1), ('s', 4), ('s', 5), ('n', '*'), ('w', '*'), ('e', '*')}); shard(k, 19, 13, 41, 23, 6, 'x', 1.75, 2, 2); a = dict(k.last); body(k, 26, 21, 34, 27, 7, win={('s', 0), ('s', 1)} if False else set()); 
    for x in range(27, 34): [g.set(x, y, z, AIR) for z in range(20, 25) for y in (1, 2, 3, 4, 5)]
    shard(k, 26, 17, 34, 27, 7, 'z', 2., 2, 2, ends=(False, True)); dr(k, 30, 27); k.start = (30, 1, 25); k.stairs(21, 15, 0, 6, 'east')
    for x in range(20, 41): [g.set(x, 6, z, '#floor') for z in range(14, 23) if g.empty(x, 6, z) and x > 27]
    ices(k, (42, 27, 1.6, 15, (.08, .05)), (44, 25, 1.1, 9, (.18, 0)), (17, 26, 1.3, 11, (-.1, .08)), (16, 23, .9, 6, (-.2, 0))); k.pavement(24, 28, 36, 34); post(k, 26, 33); post(k, 34, 33); k.barrels(37, 26, n=3); return k, k.furnish()


def store(P):
    k = H('store', P, 104); g = k.g                                     # the ice-cellar: a mound of snow and stone with doors into it, blocks of ice in stacks
    H_ = {}
    for x in range(18, 43):
        for z in range(11, 27):
            d = math.hypot((x - 30) / 12.4, (z - 18) / 8.2)
            if d <= 1: H_[(x, z)] = 1 + round(2 * 10 * (1 - d ** 2.4) ** .6) / 2
    for (x, z), h in H_.items(): g.set(x, 0, z, '#floor'); k.floors[(x, z)] = 0; [g.set(x, y, z, '#pale' if y >= math.ceil(h) - 2 else AIR) for y in range(1, math.ceil(h) - 1)]
    k.field(H_, 'roof', 0); body(k, 25, 21, 35, 27, 6, win={('s', 0), ('s', 2)}); 
    for x in range(26, 35): [g.set(x, y, z, AIR) for z in range(20, 25) for y in (1, 2, 3, 4)]; g.set(x, 0, 20, '#floor')
    shard(k, 25, 21, 35, 27, 6, 'z', 1.5, 1, 1, ends=(False, True), window=False); [g.set(30 + q, y, 27, AIR if abs(q) < 2 and y < 5 else '#trim') for q in range(-2, 3) for y in range(1, 6)]; k.start = (30, 1, 24)
    k.pavement(18, 28, 42, 33); [g.put(x, y, 30, 'packed_ice') for x in (20, 21, 22) for y in (1, 2) if not (x == 22 and y == 2)]; g.put(20, 1, 31, 'blue_ice'); k.barrels(37, 30, n=4); post(k, 26, 32); post(k, 34, 32); ices(k, (44, 24, 1.1, 8, (.14, 0)), (16, 22, 1.1, 7, (-.14, .05))); return k, k.furnish()


def forge(P):
    k = H('forge', P, 105); g = k.g                                     # cold-smiths: soul fire under a hood of ice, an open shop under one great shard
    body(k, 17, 13, 28, 24, 8, win={('s', 0), ('w', '*'), ('n', '*')}, floors=(4,)); shard(k, 17, 13, 28, 24, 8, 'z', 2., 2, 2); dr(k, 24, 24); k.start = (24, 1, 22); k.stairs(19, 15, 0, 4, 'east')
    for x in range(29, 45):
        for z in range(13, 27): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
        [g.set(x, y, 13, '#wall' if y > 1 else '#base') for y in range(1, 5)]
    for x in (31, 37, 44):
        for z in (19, 26): [g.set(x, y, z, '#trim') for y in range(1, 6)]
    shard(k, 31, 13, 44, 26, 5, 'x', 1.25, 1, 1, ends=(False, True)); blade(k, 38, 12, 0, 3, 20, (0, -.02)); g.set(38, 1, 15, 'soul_campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    for x in (36, 37, 39, 40): g.set(x, 1, 15, 'blast_furnace[facing=south,lit=true]' if x in (36, 40) else 'blue_ice'); g.set(x, 2, 15, '#trim'); 
    g.set(38, 3, 15, '#trim'); g.set(37, 3, 15, '#trim'); g.set(39, 3, 15, '#trim')
    for x, z, s in ((35, 19, 'anvil[facing=east]'), (41, 21, 'anvil[facing=north]'), (33, 22, 'smithing_table'), (42, 17, 'grindstone[face=floor,facing=south]'), (38, 23, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for z in (17, 18): [g.set(x, y, z, AIR) for x in (28, 29, 30) for y in (1, 2, 3)]; g.set(28, 0, z, '#floor')
    k.pavement(16, 25, 46, 32); g.put(31, 1, 29, 'water_cauldron[level=3]'); k.barrels(41, 29, n=3); post(k, 20, 31); post(k, 34, 31); ices(k, (15, 27, 1.1, 8, (-.12, .06))); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 106); g = k.g                                    # the hall of the frozen hearth: a long shard, two across it, balconies of quartz, a cluster of ice like an organ behind
    body(k, 17, 10, 43, 24, 11, win={('s', 0), ('s', 1), ('s', 2), ('s', 4), ('s', 5), ('s', 6), ('n', '*'), ('w', '*'), ('e', '*')}, floors=(6,)); shard(k, 17, 10, 43, 24, 11, 'x', 1.5, 2, 2)
    for cx in (22, 38): body(k, cx - 4, 22, cx + 4, 27, 11, win={('s', 0), ('s', 1)}, floors=(6,)); [g.set(x, y0 + v, z, AIR) for x in range(cx - 3, cx + 4) for z in range(21, 25) for y0 in (0, 6) for v in (1, 2, 3, 4)]; [g.set(x, 6, z, '#floor') for x in range(cx - 3, cx + 4) for z in (22, 23, 24)]; shard(k, cx - 4, 17, cx + 4, 27, 11, 'z', 2.25, 2, 2, ends=(False, True))
    for x in range(27, 34): g.set(x, 6, 25, '#floor'); g.set(x, 6, 26, '#trim'); g.set(x, 7, 26, 'diorite_wall'); g.set(x, 5, 26, '#trim|st|north|top')
    for x in (27, 33): [g.set(x, y, 26, '#trim') for y in range(1, 6)]
    k.arch(30, 0, 24, 'south', 1, 4, 2); [g.set(30, y, 24, AIR) for y in (7, 8)]; k.start = (30, 1, 22)
    k.stairs(19, 12, 0, 6, 'east'); k.stairs(36, 12, 6, 11, 'west')
    for i, x in enumerate(range(20, 42, 4)): blade(k, x, 7, 0, 1.8, 20 + (6 if i in (2, 3) else 2 if i in (1, 4) else -4), ((x - 30) * .006, -.05))
    k.pavement(16, 28, 44, 35); k.table(19, 31, 22, 31, 1); k.table(37, 31, 40, 31, 1); post(k, 26, 34); post(k, 34, 34); k.table(26, 17, 33, 17, 1); k.barrels(32, 30, n=3); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 107); g = k.g                                  # shield-hall: a low long blade, a watch-shard at its end, targets of ice
    body(k, 16, 13, 36, 23, 6, win={('s', 0), ('s', 1), ('s', 3), ('s', 4), ('n', '*'), ('w', '*')}); shard(k, 16, 13, 36, 23, 6, 'x', 1.5, 2, 2); [g.set(x, 6, z, '#floor') for x in range(17, 36) for z in range(14, 23)]
    body(k, 37, 13, 46, 22, 15, win={('s', '*'), ('e', '*')}, floors=(6, 11)); shard(k, 37, 13, 46, 22, 15, 'z', 2.5, 1, 1)
    for y0 in (0, 6): [g.set(x, y0 + v, z, AIR) for x in (35, 36, 37, 38) for z in (17, 18) for v in (1, 2, 3)]; [g.set(x, y0, z, '#floor') for x in (36, 37) for z in (17, 18)]
    k.arch(26, 0, 23, 'south', 1, 4, 2); k.start = (26, 1, 20); k.stairs(18, 15, 0, 6, 'east'); k.up(44, 14, 6, 11, 'south'); k.up(40, 14, 11, 15, 'south'); k.pavement(14, 24, 48, 34)
    [(g.put(x, 1, 31, 'packed_ice'), g.put(x, 2, 31, 'target')) for x in (17, 20)]; [(g.put(x, 1, 31, k.wsb('top')), g.put(x, 2, 31, 'iron_bars')) for x in (36, 37, 39)]; post(k, 23, 33); post(k, 29, 33); k.banner(26, 8, 24, 'south', 'cyan_wool', 3, 0) if False else None; ices(k, (45, 32, 1.4, 10, (.1, .06)), (14, 30, 1.1, 8, (-.12, .05)), (13, 27, .8, 5, (-.2, 0))); return k, k.furnish()


def tower(P):
    k = H('tower', P, 108); g = k.g; D = metric('oct')                  # a needle of dark stone inside a sheaf of ice, a light in its point
    fl = [0, 7, 14, 21, 28]
    for y in range(0, 30):
        r = 5 if y < 14 else 4
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = D(dx, dz)
                if d <= r + .3: g.set(30 + dx, y, 24 + dz, '#floor' if y in fl and d < r - .6 else ('#trim' if y in fl or abs(dx) == abs(dz) else '#base' if y < 3 else '#wall') if d > r - .6 else AIR); k.floors[(30 + dx, 24 + dz)] = 0
    for f, (dx, dz) in DIRS.items():
        for y0 in fl[1:4]: r = 5 if y0 < 14 else 4; [g.set(30 + dx * r, y0 + v, 24 + dz * r, '#glass') for v in (2, 3, 4)]
    for a in range(8): an = a * math.pi / 4 + .39; h = (24, 15, 19, 12, 22, 14, 20, 13)[a]; X, Z = 30 + 7 * math.cos(an), 24 + 7 * math.sin(an); (blade(k, X, Z, 0, 1.7 if h > 15 else 1.3, h, (math.cos(an) * .03, math.sin(an) * .03)) if not (Z > 28 and abs(X - 30) < 4) else None)
    for y in range(28, 34):
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                d = D(dx, dz)
                if d <= 5.3: g.set(30 + dx, y, 24 + dz, '#floor' if y == 28 and d < 4.4 else '#trim' if y in (28, 33) and d > 3.4 else '#trim' if abs(dx) == abs(dz) and d > 4 else 'diorite_wall' if y == 29 and d > 4.4 else '#floor' if y == 33 else AIR)
    blade(k, 30, 24, 34, 4.5, 17, (0, 0)); [g.set(30, y, 24, 'sea_lantern') for y in (36, 40)]
    for x in (29, 30, 31): [g.set(x, y, z, AIR) for z in range(27, 32) for y in (1, 2, 3)]; [g.set(x, 0, z, '#floor') for z in range(27, 32)]
    k.arch(30, 0, 29, 'south', 1, 3, 2, orders=1); k.start = (30, 1, 27)
    for i in range(4): x = 28 if i % 2 else 32; z = 21 if i < 2 else 22; k.up(x if i < 2 else (29 if i % 2 else 31), z, fl[i], fl[i + 1], 'south')
    for i in range(4): x = (28 if i % 2 else 32) if i < 2 else (29 if i % 2 else 31); z = 20 if i < 2 else 21; [g.set(x, y, z, '#wall') for y in range(fl[i] + 1, fl[i + 1] + 1) if D(x - 30, z - 24) <= 5.3]
    k.pavement(24, 31, 36, 35); post(k, 26, 34); post(k, 34, 34); return k, k.furnish()


def gate(P):
    k = H('gate', P, 109); g = k.g                                      # two sheaves of ice, a house of dark stone hung between them
    body(k, 23, 18, 37, 26, 7, 8, win={('s', '*'), ('n', '*')}); shard(k, 23, 18, 37, 26, 15, 'x', 1.75, 1, 0, ends=(False, False))
    for s in (-1, 1):
        x0, x1 = (22, 27) if s < 0 else (33, 38)
        for x in range(x0, x1 + 1):
            for z in range(18, 27): [g.set(x, y, z, '#base' if y < 3 else '#wall') for y in range(0, 8)]; k.floors[(x, z)] = 0
        for dx, dz, r, h in ((9, 22, 3.6, 27), (10, 27, 2.2, 17), (10, 17, 2.2, 19), (5, 28, 1.4, 11), (13, 23, 1.8, 13)): blade(k, 30 + s * dx, dz, 0, r, h, (s * .04, 0))
    for z in range(15, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 8)]
    for z in (18, 26):
        for q in (-3, 3): [g.set(30 + q, y, z, '#trim') for y in range(1, 8)]
        for q in (-2, 2): g.set(30 + q, 7, z, '#trim|st|%s|top' % ('west' if q < 0 else 'east'))
    for q in (-1, 0, 1): g.set(30 + q, 7, 25, 'light_blue_stained_glass')
    g.set(30, 7, 22, 'sea_lantern'); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 110); g = k.g; D = metric('oct'); fl = (0, 6, 12)
    for y in range(0, 18):
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = D(dx, dz); r = 5 if y < 12 else 5.6
                if d <= r + .3: g.set(30 + dx, y, 24 + dz, '#floor' if y in fl and d < r - .6 else ('#trim' if y in (6, 12, 17) or abs(dx) == abs(dz) else '#base' if y < 3 else '#wall' if not (y in (14, 15) and (dx + dz) % 2) else '#glass') if d > r - .6 else AIR); k.floors[(30 + dx, 24 + dz)] = 0
    blade(k, 30, 24, 18, 6, 18, (0, 0)); [blade(k, 30 + 7 * math.cos(a), 24 + 7 * math.sin(a), 0, 1.5, h, (math.cos(a) * .04, math.sin(a) * .04)) for a, h in ((-.4, 15), (-1.6, 19), (-2.8, 13), (2.7, 9), (.5, 10))]
    for x in (29, 30, 31): [g.set(x, y, z, AIR) for z in range(27, 31) for y in (1, 2, 3)]; [g.set(x, 0, z, '#floor') for z in range(27, 31)]
    k.up(32, 21, 0, 6, 'south'); k.up(28, 21, 6, 12, 'south'); [g.set(x, y, 20, '#wall') for x, a, b in ((32, 1, 7), (28, 7, 13)) for y in range(a, b)]; k.start = (30, 1, 27); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 101), 'oct', 'wall', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'dark_ice': town}
