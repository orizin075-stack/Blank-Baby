"""squares.py (r113): the middle of each country's towns: what stands there is their own; benches, lamps, and for the villagers the bell."""
from housekit import *  # noqa: F401,F403


def square(P):
    b = Home('square', P); g = b.g; C = 20; d0 = P.get('dir', 'folk'); dark = b.p.dark; h = b.h
    pave = {'folk': ('cobblestone', 'stone_bricks', 'gravel', 'andesite'), 'folk_wa': ('gravel', 'gravel', 'andesite', 'moss_block'), 'folk_kara': ('stone_bricks', 'polished_andesite', 'stone_bricks'), 'folk_sand': ('smooth_sandstone', 'cut_sandstone', 'sandstone'), 'folk_terra': ('packed_mud', 'mud_bricks', 'packed_mud'),
            'folk_snow': ('cobblestone', 'gravel', 'spruce_planks'), 'folk_jungle': ('mossy_cobblestone', 'moss_block', 'packed_mud', 'mossy_stone_bricks'), 'dark': ('coarse_dirt', 'cobbled_deepslate', 'gravel'), 'dark_ash': ('blackstone', 'gravel', 'polished_blackstone_bricks'), 'dark_ice': ('snow_block', 'packed_ice', 'snow_block')}[d0]
    sq = d0 in ('folk_wa', 'folk_kara', 'folk_sand')
    for x in range(C - 6, C + 7):
        for z in range(C - 6, C + 7):
            d = max(abs(x - C), abs(z - C)) if sq else math.hypot(x - C, z - C)
            if d <= 6.3:
                e = d > (5.5 if sq else 5.4); g.set(x, 0, z, (P['trim'] if d0 != 'dark_ice' else 'prismarine_bricks') if e else 'smooth_quartz' if d0 == 'folk_kara' and (x == C or z == C) else ('prismarine_bricks' if d0 == 'folk_sand' and abs(x - C) == abs(z - C) else g.rng.choice(pave)))
    def bench(st, r=3):
        for f, (dx, dz) in DIRS.items():
            for q in (-1, 0, 1):
                if f != 'north' or dark:
                    g.set(C + dx * r + dz * q, 1, C + dz * r + dx * q, stair(st, f))
    def ring(st):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 0, C + dz, st)
                if dx or dz:
                    g.set(C + dx, 1, C + dz, None or st) if False else None
    if d0 == 'folk':                                                   # a fountain of stone
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 1, C + dz, 'stone_brick_wall' if dx and dz else SL('stone_brick_slab') if dx or dz else 'chiseled_stone_bricks')
        g.set(C, 2, C, 'stone_brick_wall'); g.set(C, 3, C, 'water_cauldron[level=3]'); bench(P['st'])
    elif d0 == 'folk_wa':                                              # a cherry, a stone lantern
        for y in range(1, 5):
            g.set(C, y, C, 'cherry_log[axis=y]')
        for y0, r in ((4, 2.3), (5, 2.7), (6, 2.0), (7, 1.0)):
            for x, z, d, a in cells(r, C, C):
                g.set(x, y0, z, 'cherry_leaves[distance=1,persistent=true,waterlogged=false]') if is_open(g.get(x, y0, z)) and g.rng.random() < .92 else None
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 0, C + dz, 'grass_block[snowy=false]')
        bench('spruce_stairs', 4)
    elif d0 == 'folk_kara':                                            # a great urn for incense on a stone
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 1, C + dz, SL('quartz_slab') if dx or dz else 'chiseled_quartz_block')
        g.set(C, 2, C, 'waxed_exposed_cut_copper'); g.set(C, 3, C, FIRE); g.set(C - 1, 2, C, 'waxed_exposed_cut_copper_stairs[facing=east,half=top,shape=straight,waterlogged=false]'); g.set(C + 1, 2, C, 'waxed_exposed_cut_copper_stairs[facing=west,half=top,shape=straight,waterlogged=false]'); bench('mangrove_stairs', 4)
    elif d0 == 'folk_sand':                                            # an eight-pointed basin in tiles
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 0, C + dz, 'water[level=0]' if (dx or dz) else 'prismarine_bricks')
        for q in range(-2, 3):
            for s in (-2, 2):
                g.set(C + q, 0, C + s, 'prismarine_bricks'); g.set(C + s, 0, C + q, 'prismarine_bricks'); g.set(C + q, 1, C + s, SL('smooth_sandstone_slab')); g.set(C + s, 1, C + q, SL('smooth_sandstone_slab'))
        g.set(C, 1, C, 'chiseled_sandstone'); g.set(C, 2, C, 'sandstone_wall'); g.set(C, 3, C, lantern()); bench('jungle_stairs', 4)
    elif d0 == 'folk_terra':                                           # an oven like a beehive
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in (1, 2):
                    if abs(dx) + abs(dz) + y < 4:
                        g.set(C + dx, y, C + dz, 'terracotta')
        g.set(C, 1, C + 1, 'furnace[facing=south,lit=true]'); g.set(C, 3, C, FIRE); bench('acacia_stairs')
    elif d0 == 'folk_snow':                                            # a rune stone, a fire before it
        for y in range(1, 5):
            g.set(C, y, C, 'stone' if y in (1, 4) else 'chiseled_stone_bricks')
        g.set(C - 1, 1, C, 'cobblestone_wall'); g.set(C + 1, 1, C, 'cobblestone_wall'); g.set(C, 1, C + 1, FIRE); bench('spruce_stairs')
    elif d0 == 'folk_jungle':                                          # a stone face, moss on it
        for y in range(1, 5):
            for dx in (-1, 0, 1):
                g.set(C + dx, y, C, 'mossy_stone_bricks' if y in (1, 4) and (y == 1 or dx == 0) else 'andesite' if y < 4 else SL('mossy_stone_brick_slab'))
        g.set(C, 2, C + 1, stair('andesite_stairs', 'north', 'top')); g.set(C - 1, 3, C + 1, SL('stone_brick_slab', 'top')) if False else None; g.set(C, 1, C + 1, FIRE); bench('jungle_stairs')
    elif d0 == 'dark':                                                 # a dead tree with lamps, a fire
        for y in range(1, 7):
            g.set(C, y, C - 1, 'dark_oak_wood[axis=y]')
        for dx, y, dz in ((-1, 5, 0), (-2, 6, 0), (1, 4, 0), (2, 5, 0), (0, 6, -1), (0, 7, -2), (-1, 6, 0), (2, 4, 0)):
            g.set(C + dx, y, C - 1 + dz, 'dark_oak_wood[axis=y]')
        g.set(C + 2, 3, C - 1, 'soul_lantern[hanging=true,waterlogged=false]'); g.set(C - 2, 5, C - 1, 'soul_lantern[hanging=true,waterlogged=false]'); g.set(C, 1, C, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); bench('dark_oak_stairs')
    elif d0 == 'dark_ash':                                             # a bowl of fire between horns
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g.set(C + dx, 1, C + dz, 'polished_blackstone_brick_slab[type=bottom,waterlogged=false]' if dx or dz else 'magma_block')
        g.set(C, 2, C, FIRE)
        for s in (-1, 1):
            for y in range(1, 5):
                g.set(C + s * 2, y, C - 1, 'basalt[axis=y]' if y < 4 else 'polished_blackstone_brick_wall')
        bench('mangrove_stairs', 4)
    elif d0 == 'dark_ice':                                             # a crystal, light in its foot
        h.shard(C, 1, C, 1.4, 8, (('blue_ice', 'packed_ice'), 'packed_ice', 'snow_block'), (.04, 0), 5, .5, .4); g.set(C, 1, C, 'sea_lantern'); g.set(C, 1, C + 1, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); bench('spruce_stairs')
    for s in (-1, 1):                                                  # lamps
        for q in (-1, 1):
            x, z = C + s * (5 if sq else 4), C + q * (5 if sq else 4)
            for y in (1, 2, 3):
                g.set(x, y, z, P['fence'] if y > 1 else P['stonewall'])
            g.set(x, 4, z, lantern(P['lamp']))
    if not dark:                                                       # the bell under its own small roof
        for s in (-1, 1):
            for y in (1, 2):
                g.set(C + s, y, C - 5, P['fence'])
        for q in (-1, 0, 1):
            g.set(C + q, 3, C - 5, P['plank'] if q == 0 else P['roofslab'] + '[type=bottom,waterlogged=false]')
        g.set(C, 2, C - 5, 'bell[attachment=ceiling,facing=north,powered=false]')
    elif d0 != 'dark_ice':
        g.set(C, 1, C - 5, P['log'] + '[axis=y]' if P.get('log') else P['post'])
        for y in range(2, 8):
            g.set(C, y, C - 5, P.get('post'))
        for i in range(4):
            for q in (-1, 0, 1):
                g.set(C + q, 7 - i, C - 4, ('black_wool' if d0 == 'dark' else 'red_wool') if abs(q) + abs(i - 1) > 1 else ('purple_wool' if d0 == 'dark' else 'black_wool')) if i < 3 or q == 0 else None
        g.set(C, 8, C - 5, 'skeleton_skull[rotation=0]')
    return b.p
