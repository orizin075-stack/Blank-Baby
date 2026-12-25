"""town_jungle.py (r114): the jungle's town, after the stilt villages of the Mekong and the timber halls of Luang Prabang: houses on posts over damp ground, roofs in two and three tiers whose ends curl up, galleries, rope and lanterns, orchids and
vines; stone, moss-grown, for what must last."""
from townkit import *  # noqa: F401,F403

JL, SJ = 'jungle_log', 'stripped_jungle_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(log=JL, st='jungle_stairs', slab='jungle_slab', plank='jungle_planks', trap='jungle_trapdoor', fence='jungle_fence', door='jungle_door', flowers=('fern', 'orange_tulip', 'blue_orchid', 'bamboo'), bush='flowering_azalea_leaves', weed='fern', bloom=('fern', 'blue_orchid', 'fern', 'short_grass'), yard=('moss_block', 'grass_block[snowy=false]', 'podzol'), pile='jungle_log'); P.update(k)
    return House(nm, P, seed, wall=('stripped_bamboo_block[axis=y] bamboo_planks bamboo_planks bamboo_mosaic', dict(base=.35, cloud=.9, foot=0, eave=.3)), panel=('stripped_jungle_wood[axis=y] jungle_planks jungle_planks', dict(base=.4, cloud=.8, foot=0)), stonew=('smooth_stone polished_andesite andesite stone_bricks mossy_stone_bricks tuff_bricks mossy_cobblestone', dict(base=.3, cloud=.85, foot=6, eave=.3)),
                 base=('andesite stone_bricks mossy_stone_bricks mossy_cobblestone moss_block', dict(base=.35, cloud=.8, foot=5, scale=4)), trim=('polished_andesite stone_bricks mossy_stone_bricks', dict(base=.4, cloud=.7, foot=0)), roof=('waxed_cut_copper acacia_planks bricks mangrove_planks', dict(base=.4, cloud=.9, foot=0, scale=4, eave=.1)),
                 thatch=('jungle_planks spruce_planks mud_bricks spruce_planks', dict(base=.4, cloud=1., foot=0, scale=3.5, eave=.15)), ridge=('dark_prismarine', dict(foot=0)), green=('dark_prismarine warped_planks', dict(foot=0, base=.4, cloud=.8)), gold=('raw_gold_block gold_block', dict(foot=0, base=.5)), floor=('jungle_planks', dict(foot=0)), glass=('lime_stained_glass_pane', dict()),
                 flue=('mud_bricks', dict()), pave=('polished_andesite andesite mossy_cobblestone moss_block', dict(base=.4, cloud=1., foot=0, scale=3)))


def deck(k, x0, z0, x1, z1, y, bay=4, rail=True, gap=(), posts=True):
    """A floor on posts; the ground under it stays as it is but for their feet."""
    g = k.g; X = [x0 + q for q in k.posts(x1 - x0, bay)]; Z = [z0 + q for q in k.posts(z1 - z0, bay)]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, y, z, '#floor'); k.floors[(x, z)] = 0; e = x in (x0, x1) or z in (z0, z1); g.put(x, 0, z, 'moss_block' if (x * 7 + z * 3) % 5 else 'podzol')
            if x in X or z in Z: g.set(x, y - 1, z, '%s[axis=%s]' % (SJ, 'z' if x in X else 'x'))
            if x in X and z in Z and posts: [g.set(x, v, z, JL + '[axis=y]') for v in range(1, y)]; g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base')
            if rail and e and (x, z) not in gap: g.set(x, y + 1, z, 'jungle_fence')


def tiers(k, x0, z0, x1, z1, y, axis='z', n=2, role='roof', over=2, end=2, pitch=1.5, step=4, edge='dark_prismarine_stairs'):
    """A roof in tiers: the middle higher than its ends, each with its own gable, their points curling up."""
    g = k.g; L = (z0, z1) if axis == 'z' else (x0, x1); top = y
    for i in range(n):
        a, b = L[0] + i * step, L[1] - i * step
        if b - a < 3: break
        q = dict(axis=axis, pitch=pitch, over=over, end=end, role=role, flare=2, edge=edge, frame=False, window=False, fill='#panel')
        top = k.saddle(x0, a, x1, b, y + i * 2, **q) if axis == 'z' else k.saddle(a, z0, b, z1, y + i * 2, **q)
        for u, s in ((a - end, -1), (b + end, 1)):                      # the point
            m = (x0 + x1) // 2 if axis == 'z' else (z0 + z1) // 2
            for d, h in ((0, 1), (1, 1), (1, 2), (2, 3)): p = (m, top + h, u + s * d) if axis == 'z' else (u + s * d, top + h, m); g.set(*p, '#gold' if d == 2 else '#ridge')
        for u in (a, b):                                                # a fan of carving in the gable
            m = (x0 + x1) // 2 if axis == 'z' else (z0 + z1) // 2
            for d in (-2, -1, 0, 1, 2):
                for v in range(2, 5 - abs(d)): p = (m + d, y + i * 2 + v, u) if axis == 'z' else (u, y + i * 2 + v, m + d); g.set(*p, '#gold' if (d + v) % 2 == 0 else '#green') if not g.empty(*p) and 'roof' not in g.get(*p) else None
    return top


def room(k, x0, z0, x1, z1, y, h, bay=4, fill='#wall', skip=()):
    """Walls of split bamboo between posts, shutters propped open."""
    g = k.g; k.timber(x0, z0, x1, z1, y, h, bay, fill=fill, win=(), brace=False, stud=False, w=SJ, pw=JL)
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = k.posts(n, bay)
        for i in range(len(P_) - 1):
            lo, hi = P_[i] + 1, P_[i + 1] - 1
            if (f[0], i) in skip or hi < lo: continue
            for q in range(lo, hi + 1):
                x, z = at(q, 0); g.set(x, y + 1, z, '#panel'); g.set(x, y + 2, z, '#glass'); g.set(x, y + 3, z, '#glass') if h > 4 else None; x, z = at(q, 1); g.put(x, y + (4 if h > 4 else 3), z, k.tr(f, 'top', False)); g.put(x, y + 1, z, k.tr(f, 'top', False)) if q % 2 else None


def steps(k, x, z, y, f='south', half=1):
    g = k.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for i in range(y):
        for q in range(-half, half + 1):
            a, b = x + sx * q + dx * (i + 1), z + sz * q + dz * (i + 1); g.set(a, y - i, b, k.wst(OPP[f])); g.set(a, 0, b, '#base'); g.put(a, y - i - 1, b, k.wst(f, 'top')) if y - i > 1 else None; [g.set(a, y - i + v, b, AIR) for v in (1, 2, 3)]
        for q in (-half - 1, half + 1): a, b = x + sx * q + dx * (i + 1), z + sz * q + dz * (i + 1); g.put(a, y - i, b, 'jungle_planks'); g.put(a, y - i + 1, b, 'jungle_fence')
    for q in range(-half, half + 1): g.set(x + sx * q + dx * (y + 1), 0, z + sz * q + dz * (y + 1), '#pave')


def green(k, x0, z0, x1, z1, y0, y1, n=20):
    """Vines down its posts and eaves, moss at its feet."""
    g, R = k.g, k.g.rng
    for _ in range(n * 6):
        x, z, y = R.randint(x0, x1), R.randint(z0, z1), R.randint(y0, y1)
        if not g.empty(x, y, z): continue
        for f, (dx, dz) in DIRS.items():
            s = g.get(x + dx, y, z + dz)
            if s and any(q in s for q in ('log', '#base', '#stonew', '#panel')) and 'stairs' not in s:
                for v in range(R.randint(1, 3)):
                    if not g.empty(x, y - v, z) or not g.get(x + dx, y - v, z + dz) or y - v < 1: break
                    s2 = g.get(x + dx, y - v, z + dz)
                    if not any(q in s2 for q in ('log', '#base', '#stonew', '#panel')): break
                    g.set(x, y - v, z, 'vine[east=%s,north=%s,south=%s,up=false,west=%s]' % tuple(str(f == q).lower() for q in ('east', 'north', 'south', 'west')))
                n -= 1; break
        if n <= 0: return


def home_1(P):
    k = H('home_1', P, 71); g = k.g
    deck(k, 23, 13, 37, 27, 3, 5, gap={(x, 27) for x in (29, 30, 31)}); room(k, 25, 14, 35, 23, 3, 4, 5, skip={('s', 1)} if False else {('s', 0)}); tiers(k, 24, 14, 36, 25, 7, 'z', 2, 'thatch', edge='jungle_stairs')
    for x in (24, 36): [g.set(x, y, 26, SJ + '[axis=y]') for y in range(4, 8)]
    k.door(29, 4, 23, 'south', False); g.set(28, 4, 23, JL + '[axis=y]'); g.set(28, 5, 23, JL + '[axis=y]'); [g.set(q, 6, 23, SJ + '[axis=x]') for q in (28, 29)]
    steps(k, 30, 27, 3); k.start = (30, 4, 25); k.up(27, 15, 3, 7, 'south'); k.yard(21, 13, 39, 32) if False else None; g.set(26, 6, 26, lantern('lantern', True)) if False else None; k.pavement(28, 31, 32, 33); k.tree(22, 30, 0, 'palm', 7, 3); k.barrels(33, 25, 4, 2); k.woodpile(32, 15, 4, 'z', 2); green(k, 22, 12, 38, 28, 1, 8, 14); g.set(24, 7, 27, lantern('lantern', True)); g.set(36, 7, 27, lantern('lantern', True)); g.set(24, 8, 27, '#floor') if False else None
    return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 72); g = k.g                                     # two houses on one deck, a bridge between, boats' nets drying
    deck(k, 18, 12, 42, 27, 3, 4, gap={(x, 27) for x in (29, 30, 31)}); room(k, 19, 13, 28, 23, 3, 4, 3, skip={('s', 2)}); room(k, 33, 13, 41, 21, 3, 5, 4, skip={('s', 0)}); room(k, 33, 13, 41, 21, 8, 4, 4)
    tiers(k, 19, 13, 28, 23, 7, 'z', 2, 'thatch', edge='jungle_stairs'); tiers(k, 33, 13, 41, 21, 12, 'z', 2, 'roof')
    k.door(26, 4, 23, 'south', False); k.door(35, 4, 21, 'south', False, main=False); k.start = (30, 4, 25); steps(k, 30, 27, 3)
    [g.set(28, y, 17, AIR) for y in (4, 5)]; [g.set(33, y, 17, AIR) for y in (4, 5)]; k.up(39, 14, 3, 8, 'south'); k.up(21, 14, 3, 7, 'south') if False else None
    for x in (29, 32): [g.set(x, y, 14, 'jungle_fence') for y in (4, 5, 6)]
    for x in (30, 31): g.set(x, 6, 14, 'chain[axis=x,waterlogged=false]'); g.set(x, 5, 14, 'cobweb')
    k.pavement(27, 31, 33, 33); k.tree(40, 31, 0, 'palm', 8, 3); k.tree(20, 31, 0, 'palm', 6, 3); k.barrels(23, 25, 4, 2); green(k, 17, 11, 43, 28, 1, 12, 22); [g.put(x, 7, 26, lantern('lantern', True)) for x in ()]; return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 73); g = k.g                                     # an elder's: a great hall with galleries, a rice pond before it
    deck(k, 18, 10, 42, 26, 4, 4, gap={(x, 26) for x in (28, 29, 30, 31, 32)}); room(k, 21, 12, 39, 22, 4, 5, 3, fill='#panel', skip={('s', 2), ('s', 3)}); tiers(k, 19, 11, 41, 24, 9, 'x', 3, 'roof', over=2, end=2, pitch=1.5, step=4)
    for x in (19, 24, 36, 41): [g.set(x, y, 25, SJ + '[axis=y]') for y in range(5, 10)]
    for q in (29, 30): k.door(q, 5, 22, 'south', False, False, main=q == 30)
    for q in (28, 31): [g.set(q, y, 22, JL + '[axis=y]') for y in range(5, 9)]
    for q in (29, 30): g.set(q, 7, 22, '#gold'); g.set(q, 8, 22, '#green')
    k.gablet(30, 24, 'south', 2, 1, 6, edge='dark_prismarine_stairs', fill='#gold') if False else None
    steps(k, 30, 26, 4, half=2); k.start = (30, 5, 24); k.stairs(23, 14, 4, 9, 'east'); [g.set(x, 8, 25, lantern('lantern', True)) for x in (22, 27, 33, 38)]; [g.set(x, 9, 25, SJ + '[axis=x]') for x in range(19, 42)]
    for x0 in (18, 35):                                                 # rice
        for x in range(x0, x0 + 8):
            for z in range(28, 35): e = x in (x0, x0 + 7) or z in (28, 34); g.set(x, 0, z, 'mud' if e else 'water[level=0]' if (x + z) % 3 else 'mud'); g.put(x, 1, z, 'mangrove_propagule[age=0,hanging=false,stage=0,waterlogged=false]' if not e and (x + z) % 3 == 0 and (x * z) % 2 else 'jungle_fence' if False else 'fern' if e and (x * 3 + z) % 5 == 0 and False else None) if not e else None; k.floors[(x, z)] = 0
    k.pavement(28, 31, 32, 35); k.tree(43, 27, 0, 'palm', 8, 3) if False else None; k.woodpile(20, 12, 5, 'z', 2); green(k, 17, 9, 43, 27, 1, 9, 26); return k, k.furnish()


def store(P):
    k = H('store', P, 74); g = k.g                                      # the rice barns on their mushroom stones, a shed between
    for cx in (22, 38):
        for dx in (-3, 3):
            for dz in (-4, 4): g.set(cx + dx, 0, 18 + dz, '#base'); g.set(cx + dx, 1, 18 + dz, '#trim'); g.set(cx + dx, 2, 18 + dz, '#trim|sb|top') if False else g.set(cx + dx, 2, 18 + dz, '#trim')
        for x in range(cx - 4, cx + 5):
            for z in range(13, 24): g.set(x, 3, z, '#floor'); g.put(x, 0, z, 'moss_block'); k.floors[(x, z)] = 0
        for y in range(4, 9):
            o = (y - 3) // 3
            for x in range(cx - 3 - o, cx + 4 + o):
                for z in range(14 - o, 23 + o): g.set(x, y, z, ('#wall' if y % 3 else '#panel') if x in (cx - 3 - o, cx + 3 + o) or z in (14 - o, 22 + o) else AIR)
        tiers(k, cx - 5, 12, cx + 5, 24, 8, 'z', 2, 'thatch', edge='jungle_stairs', over=1); [g.set(cx + q, y, 22, AIR) for q in (0,) for y in (4, 5)]; [g.set(cx, y, 23, AIR) for y in (4, 5)]; g.set(cx, 3, 24, k.wst('north')); g.set(cx, 2, 25, k.wst('north')); g.set(cx, 1, 26, k.wst('north')); [g.set(cx, 0, z, '#base') for z in (24, 25, 26)]; g.set(cx, 1, 25, '#base'); g.set(cx, 2, 24, '#base'); g.set(cx, 1, 24, '#base'); g.set(cx, 0, 27, '#pave')
        for x in range(cx - 4, cx + 5): g.put(x, 9, 24, '#floor') if False else None
    for x in range(28, 33):
        for z in range(14, 26): g.set(x, 0, z, '#pave'); g.set(x, 6 if x == 30 else 5, z, '#thatch|sb|bottom' if x == 30 else '#thatch|sb|top') ; k.floors[(x, z)] = 0
    for x in (28, 32):
        for z in (14, 20, 25): [g.set(x, y, z, JL + '[axis=y]') for y in range(1, 5)]
    k.start = (22, 4, 20); k.pavement(18, 27, 42, 32); k.barrels(29, 16, n=4); k.barrels(35, 29, n=4); g.put(30, 1, 18, 'hay_block[axis=y]'); g.put(31, 1, 18, 'hay_block[axis=x]'); g.put(27, 1, 30, 'melon'); g.put(28, 1, 30, 'melon'); g.put(28, 1, 31, 'pumpkin'); green(k, 17, 11, 43, 26, 1, 8, 14); return k, k.furnish()


def forge(P):
    k = H('forge', P, 75); g = k.g                                      # stone, moss-grown, with a shop open to the air
    for x in range(17, 45):
        for z in range(12, 27): g.set(x, 0, z, '#base' if x in (17, 44) or z in (12, 26) else '#pave'); g.set(x, 1, z, '#trim|sb|bottom' if False else AIR); k.floors[(x, z)] = 0
    k.hall(18, 13, 30, 23, 0, (6,), 5, role='stonew', plinth=2, cornice=True); tiers(k, 18, 13, 30, 23, 6, 'x', 2, 'roof', over=2, end=1, step=3); k.arch(26, 0, 23, 'south', 0, 3, 3)
    for x in (32, 38, 44):
        for z in (13, 25): [g.set(x, y, z, JL + '[axis=y]') for y in range(1, 7)]
    for x in range(32, 45): [g.set(x, 6, z, SJ + '[axis=x]') for z in (13, 25)]; [g.set(x, y, 13, '#stonew') for y in range(1, 4) if x not in (32, 38, 44)]
    tiers(k, 32, 13, 44, 25, 6, 'x', 2, 'thatch', edge='jungle_stairs', over=2, end=1, pitch=1., step=3); 
    for y in range(0, 15):                                              # the furnace: a stepped shrine to fire
        r = 3 - y // 4
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) == r or y == 0: g.set(38 + dx, y, 12 + dz, '#base' if y < 3 else '#stonew')
    g.set(38, 13, 12, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x in (36, 37, 38, 39, 40): g.set(x, 1, 15, 'blast_furnace[facing=south,lit=true]' if x in (36, 40) else 'lava_cauldron' if x == 38 else '#base'); g.set(x, 2, 15, 'chiseled_stone_bricks' if x != 38 else AIR); g.set(x, 3, 15, '#stonew')
    for x, z, s in ((36, 19, 'anvil[facing=east]'), (41, 21, 'anvil[facing=north]'), (34, 22, 'smithing_table'), (42, 17, 'grindstone[face=floor,facing=south]'), (38, 23, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for z in (17, 18): [g.set(x, y, z, AIR) for x in (28, 29, 30, 31, 32) for y in (1, 2, 3)]; [g.set(x, 0, z, '#pave') for x in range(28, 34)]
    k.start = (26, 1, 20); k.pavement(16, 27, 45, 32); g.put(31, 1, 29, 'water_cauldron[level=3]'); k.barrels(41, 28, n=3); k.woodpile(19, 28, 4, 'x', 2); k.lamp(23, 31, 0); green(k, 16, 11, 45, 27, 1, 9, 20); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 76); g = k.g                                     # the long house of guests: two floors of galleries, a great roof in three tiers, a landing with lanterns
    deck(k, 16, 9, 44, 28, 3, 4, gap={(x, 28) for x in range(27, 34)}); room(k, 19, 11, 41, 23, 3, 6, 4, fill='#panel', skip={('s', 2), ('s', 3)}); 
    for x in range(17, 44):
        for z in range(10, 27): g.set(x, 9, z, '#floor')
    for f, n, at in k.sides(17, 10, 43, 26):
        for q in range(n + 1): x, z = at(q, 0); g.set(x, 10, z, 'jungle_fence'); [g.set(x, y, z, SJ + '[axis=y]') for y in list(range(4, 9)) + list(range(10, 15))] if q in k.posts(n, 5) else None; g.set(x, 14, z, SJ + '[axis=%s]' % ('x' if f in ('north', 'south') else 'z')); g.set(x, 8, z, SJ + '[axis=%s]' % ('x' if f in ('north', 'south') else 'z')) if g.empty(x, 8, z) else None
    room(k, 19, 12, 41, 23, 9, 5, 4, skip={('s', 2)}); tiers(k, 17, 10, 43, 26, 14, 'x', 3, 'roof', over=2, end=2, pitch=1.25, step=5)
    for q in (29, 30, 31): [g.set(q, y, 23, AIR) for y in (4, 5, 6)]
    for q in (28, 32): [g.set(q, y, 23, JL + '[axis=y]') for y in range(4, 9)]
    for q in (29, 30, 31): g.set(q, 7, 23, '#gold'); g.set(q, 8, 23, '#green')
    g.set(26, 10, 23, 'jungle_door[facing=north,half=lower,hinge=left,open=false,powered=false]') if False else [g.set(29, y, 23, AIR) for y in (10, 11)]
    k.start = (30, 4, 21); steps(k, 30, 28, 3, half=2); k.stairs(21, 13, 3, 9, 'east'); k.up(39, 13, 9, 14, 'south')
    for x in (17, 22, 27, 33, 38, 43): g.set(x, 7, 27, lantern('lantern', True)); g.set(x, 8, 27, SJ + '[axis=z]')
    k.pavement(16, 32, 44, 35); k.stall(18, 32, 4, ('green_wool', 'yellow_wool')); k.stall(38, 32, 4, ('orange_wool', 'white_wool')); k.table(23, 18, 28, 18, 4); k.table(33, 18, 37, 18, 4); green(k, 15, 8, 45, 29, 1, 14, 34); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 77); g = k.g                                   # a guard-hall of old stone with a new roof, watch-stands of bamboo
    k.podium(18, 12, 42, 23, 0, 2, 'base', lean=9, rib=0, top='#floor'); k.hall(19, 13, 41, 22, 2, (6,), 5, role='stonew', plinth=1, open_=(6,)); tiers(k, 19, 13, 41, 22, 8, 'x', 3, 'roof', over=2, end=1, pitch=1.5, step=4)
    for x in range(20, 41): [g.set(x, 8, z, '#floor') for z in range(15, 21)]
    k.arch(30, 2, 22, 'south', 1, 4, 3); [g.set(30 + q, 2, z, '#floor') for q in (-1, 0, 1) for z in (21, 22, 23)]; [(g.set(30 + q, 2, 24, '#trim|st|north|bottom'), g.set(30 + q, 1, 24, '#base'), g.set(30 + q, 1, 25, '#trim|st|north|bottom'), g.set(30 + q, 0, 25, '#base'), g.set(30 + q, 0, 24, '#base')) for q in (-1, 0, 1)]
    k.start = (30, 3, 19); k.stairs(22, 15, 2, 8, 'east')
    for x in (17, 43):                                                  # the watch-stands
        for dx in (-1, 2):
            for dz in (0, 3): [g.set(x + dx, y, 27 + dz, JL + '[axis=y]') for y in range(1, 12)]; g.set(x + dx, 0, 27 + dz, '#base')
        for a in range(-2, 4):
            for b in range(-1, 5): g.set(x + a, 7, 27 + b, '#floor'); g.set(x + a, 8, 27 + b, 'jungle_fence') if a in (-2, 3) or b in (-1, 4) else None; g.set(x + a, 12, 27 + b, '#thatch|sb|top'); g.set(x + a, 13, 27 + b, '#thatch|sb|bottom') if a not in (-2, 3) and b not in (-1, 4) else None
        [g.set(x, y, 28, S('ladder', facing='east', waterlogged='false')) for y in range(1, 9)]; [g.set(x - 1, y, 28, 'jungle_planks') for y in range(1, 9)]; g.set(x, 9, 28, AIR)
    k.pavement(21, 24, 39, 34); [(g.put(x, 1, 31, 'hay_block[axis=y]'), g.put(x, 2, 31, 'target')) for x in (23, 26)]; [(g.put(x, 1, 31, k.wsb('top')), g.put(x, 2, 31, 'iron_bars')) for x in (34, 35, 37)]; k.lamp(27, 33, 0); k.lamp(33, 33, 0); green(k, 15, 10, 46, 32, 1, 10, 26); return k, k.furnish()


def tower(P):
    k = H('tower', P, 78); g = k.g                                      # a tower like a bud of stone, five rings, faces of gold; a banyan's roots over its foot
    k.podium(23, 17, 37, 31, 0, 3, 'base', lean=9, rib=0, top='#floor'); y = 3; fl = [3]; lev = ((6, 6), (5, 6), (5, 5), (4, 5), (3, 5))
    for i, (r, h) in enumerate(lev):
        for v in range(h + 1):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    a, b = abs(dx), abs(dz); e = max(a, b) == r or a + b > r * 1.7
                    if a + b > r * 1.7 + 1: continue
                    g.set(30 + dx, y + v, 24 + dz, '#floor' if v in (0, h) and not e else '#trim' if v == h else ('#stonew' if e else AIR))
        for f, (dx, dz) in DIRS.items():                                # a niche on each side, a pointed frame, gold
            sx, sz = abs(dz), abs(dx)
            for q in (-1, 0, 1):
                for v in range(1, h - 1): g.set(30 + dx * (r + 1) + sx * q, y + v, 24 + dz * (r + 1) + sz * q, '#trim' if q or v == h - 2 else AIR); 
            for v in range(1, h - 2): g.set(30 + dx * r, y + v, 24 + dz * r, 'jungle_fence' if v < 3 else AIR)
            g.set(30 + dx * (r + 1), y + h - 1, 24 + dz * (r + 1), '#gold')
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                if max(abs(dx), abs(dz)) == r + 1 and abs(dx) + abs(dz) <= r * 1.7 + 1.5: g.put(30 + dx, y + h, 24 + dz, Mat('trim').up(OPP[outward(dx, dz)])); g.put(30 + dx, y + h + 1, 24 + dz, '#trim|wl') if (dx + dz) % 2 == 0 else None
        y += h; fl.append(y)
    k.onion(30, 24, 3, y + 1, 8, 'stonew', neck=1., belly=1.05, tip='#gold')
    for x in (29, 30, 31): [g.set(x, v, z, AIR) for z in (30, 31) for v in (4, 5, 6)]; [(g.set(x, 3 - i, 32 + i, '#trim|st|north|bottom'), [g.set(x, v, 32 + i, '#base') for v in range(0, 3 - i)]) for i in range(3)]
    k.start = (30, 4, 28)
    for i in range(5): x = 28 if i % 2 else 32; z = 24 - min(lev[i][0], lev[min(i + 1, 4)][0]) + 1 + (1 if i > 1 else 1); k.up(x if i < 4 else 31 - 1 + 0, z, fl[i], fl[i + 1], 'south')
    k.pavement(22, 32, 38, 36); k.lamp(25, 35, 0); k.lamp(35, 35, 0); green(k, 20, 14, 40, 33, 1, 24, 40); k.tree(23, 34, 0, 'palm', 7, 3) if False else None; return k, k.furnish()


def gate(P):
    k = H('gate', P, 79); g = k.g                                       # two stone piers with buds, a roof in tiers across them
    for s in (-1, 1): 
        k.podium(30 + s * 8 - 4, 18, 30 + s * 8 + 4, 27, 0, 9, 'base', lean=9, rib=4, top='#floor')
        for y in range(3, 9): [g.set(30 + s * 8 + q, y, 28, '#trim' if abs(q) == 2 or y in (3, 8) else '#stonew') for q in range(-2, 3)]
        g.set(30 + s * 8, 6, 29, '#gold'); 
    for x in range(27, 34):
        for z in range(18, 28): g.set(x, 8, z, SJ + '[axis=x]' if z % 3 == 0 else '#floor'); g.set(x, 9, z, '#floor')
    for x in range(18, 43):
        for z in (18, 27): g.set(x, 10, z, 'jungle_fence')
    for z in range(18, 28): [g.set(x, 10, z, 'jungle_fence') for x in (18, 42)]
    for x in (19, 25, 35, 41):
        for z in (19, 26): [g.set(x, y, z, JL + '[axis=y]') for y in range(10, 15)]
    for x in range(19, 42): [g.set(x, 14, z, SJ + '[axis=x]') for z in (19, 26)]
    tiers(k, 19, 19, 41, 26, 14, 'x', 3, 'roof', over=2, end=1, pitch=1.5, step=4)
    for z in range(16, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 8)]
    for z in (18, 27): [g.set(30 + q, y, z, JL + '[axis=y]') for q in (-3, 3) for y in range(1, 8)]
    g.set(28, 7, 22, lantern('lantern', True)); g.set(32, 7, 22, lantern('lantern', True)); green(k, 16, 16, 44, 30, 1, 9, 24); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 80); g = k.g
    k.podium(25, 19, 35, 29, 0, 8, 'base', lean=9, rib=5, top='#floor')
    for x in range(28, 33):
        for z in range(22, 27): [g.set(x, y, z, AIR if y else '#pave') for y in range(0, 8)]
    for z in range(26, 32): [g.set(30 + q, y, z, AIR) for q in (-1, 0, 1) for y in (1, 2, 3)]; [g.set(30 + q, 0, z, '#pave') for q in (-1, 0, 1)]
    room(k, 26, 20, 34, 28, 8, 5, 4, fill='#panel'); tiers(k, 25, 19, 35, 29, 13, 'z', 2, 'roof', over=2, end=1, step=3); k.up(28, 22, 0, 8, 'south'); k.start = (30, 1, 25); green(k, 23, 17, 37, 31, 1, 8, 16); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 71), 'oct', 'stonew', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_jungle': town}
