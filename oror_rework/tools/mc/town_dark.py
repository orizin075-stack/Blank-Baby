"""town_dark.py (r114): the dark's town: houses too tall for their feet, leaning over the lane, black timber and grey stone under roofs like blades; purple light behind narrow panes, lanterns on chains, cages, thorns. Their hovels are tents of hide
about a fire; what stands over all of it is a crooked tower with the moon in its head."""
from townkit import *  # noqa: F401,F403
from granddark import *  # noqa: F401,F403
import granddark  # noqa: F401

DK = 'dark_oak_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(log=DK, st='dark_oak_stairs', slab='dark_oak_slab', plank='dark_oak_planks', trap='dark_oak_trapdoor', fence='dark_oak_fence', door='dark_oak_door', flowers=('wither_rose', 'dead_bush', 'crimson_fungus'), bush=None, weed='dead_bush', bloom=('dead_bush', 'wither_rose'), yard=('coarse_dirt', 'podzol', 'gravel'), pile=DK, lamp='soul_lantern'); P.update(k)
    k = House(nm, P, seed, wall=('polished_tuff tuff_bricks tuff cobbled_deepslate', dict(base=.3, cloud=.8, foot=3, eave=.35)), stonew=('polished_tuff tuff_bricks cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles', dict(base=.32, cloud=.7, foot=8, eave=.3)),
              base=('cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles', dict(base=.4, cloud=.8, foot=5)), trim=('polished_deepslate deepslate_tiles polished_blackstone_bricks', dict(base=.45, cloud=.5, foot=0)), roof=('deepslate_bricks deepslate_tiles polished_blackstone_bricks polished_blackstone_bricks', dict(base=.4, cloud=.9, foot=0, scale=5, eave=.05)),
              ridge=('polished_blackstone_bricks', dict(foot=0)), hide=('brown_wool brown_wool gray_wool brown_terracotta', dict(base=.35, cloud=1., foot=0, scale=3)), floor=('dark_oak_planks', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('purple_stained_glass_pane', dict()), flue=('cobbled_deepslate deepslate_bricks', dict(cloud=.9)), crystal=('amethyst_block', dict(foot=0)),
              pave=('cobbled_deepslate gravel tuff deepslate_bricks coarse_dirt', dict(base=.4, cloud=1., foot=0, scale=3)))
    k.ball = 'amethyst_block'; return k


def thorn(k, x, z, y, h=5, a=0): k.horn([(x, y, z), (x + math.cos(a) * h * .3, y + h * .6, z + math.sin(a) * h * .3), (x + math.cos(a) * h * .9, y + h, z + math.sin(a) * h * .9)], 'trim', 1.0, .3)


def cage(k, x, y, z, drop=2):
    g = k.g
    for q in range(drop): g.set(x, y - q, z, 'chain[axis=y,waterlogged=false]')
    b = y - drop
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            g.put(x + dx, b, z + dz, 'dark_oak_slab[type=bottom,waterlogged=false]'); g.put(x + dx, b - 3, z + dz, 'dark_oak_slab[type=top,waterlogged=false]')
            for v in (1, 2): g.put(x + dx, b - v, z + dz, 'iron_bars' if dx or dz else AIR)
    g.set(x, b - 2, z, 'skeleton_skull[powered=false,rotation=4]', {'id': 'minecraft:skull'})


def lampon(k, x, y, z, f, n=1):
    dx, dz = DIRS[f]; k.g.set(x + dx, y, z + dz, DK + '[axis=%s]' % ('x' if dx else 'z')); [k.g.set(x + dx, y - q, z + dz, 'chain[axis=y,waterlogged=false]') for q in range(1, n + 1)]; k.g.set(x + dx, y - n - 1, z + dz, lantern('soul_lantern', True))


def crooked(k, x0, z0, x1, z1, hs, axis='z', lean=((1, 1), (1, 1)), door=None, pitch=2.0, stone=True, over=1, win=None):
    """Floor on floor, each a block out to the street and a little to one side."""
    y = 0; k.plinth(x0, z0, x1, z1, 1 if not stone else hs[0]); a = [x0, z0, x1, z1]
    if stone:
        for f, n, at in k.sides(*a):
            for q in range(2, n - 1, 3):
                x, z = at(q, 0); [k.g.set(x, v, z, 'iron_bars') for v in (2, 3)]
    else: k.timber(*a, 1, hs[0] - 1, 4, sunk=True, brace=False, box=False, shut=False)
    y = hs[0]
    for i, h in enumerate(hs[1:]):
        s, o = lean[i % len(lean)]; k.jetty(*a, y, 4, sides='s'); a[3] += o; a[0] += min(0, s); a[2] += max(0, s); a[0] += max(0, s) * 0; k.timber(*a, y, h, 4, brace=False, box=False, shut=False, tall=min(3, h - 2)); y += h
    top = k.saddle(*a, y, axis, pitch, over, 1, flare=1, frame=True, window=True); return a, y, top


def home_1(P):
    k = H('home_1', P, 81); g = k.g                                     # hides over poles, two of them, and the fire between
    for cx, w, z0, z1 in ((24, 4, 15, 24), (35, 5, 13, 24)):
        H_ = {}
        for x in range(cx - w - 1, cx + w + 2):
            for z in range(z0, z1 + 1): d = abs(x - cx); sag = .5 * math.sin((z - z0) / (z1 - z0) * math.pi); H_[(x, z)] = 1 + max(0, round((max(0, (w + 1.4 - d)) ** 1.12 * 1.15 - sag) * 2) / 2)
        for (x, z), h in H_.items(): g.set(x, 0, z, 'coarse_dirt' if (x * 3 + z) % 4 else 'podzol'); k.floors[(x, z)] = 0
        T = {q: h for q, h in H_.items()}
        for (x, z), h in T.items():
            t = math.ceil(h) - 1
            if t < 1: g.set(x, 1, z, '#hide'); continue
            for y in range(1, t + 1): g.set(x, y, z, '#hide' if y >= t - (1 if abs(x - cx) > 1 else 0) or z == z0 and y > 0 else AIR)
        for z in (z0, (z0 + z1) // 2, z1): t = math.ceil(H_[(cx, z)]) - 1; g.set(cx, t + 1, z, DK + '[axis=z]'); [g.set(cx, y, z, 'dark_oak_fence') for y in range(1, t)] if z == z1 and False else None
        for z in range(z0 - 1, z1 + 2): g.set(cx, math.ceil(H_[(cx, min(z1, max(z0, z)))]), z, DK + '[axis=z]')
        for s in (-1, 1): t = math.ceil(H_[(cx, z1)]); g.set(cx + s, t + 1, z1 + 1, DK + '[axis=y]'); g.set(cx + 2 * s, t + 2, z1 + 1, DK + '[axis=y]')
    g.set(35, 3, 25, 'skeleton_skull[powered=false,rotation=8]', {'id': 'minecraft:skull'}) if False else None
    for x in range(20, 42):
        for z in range(25, 32):
            if math.hypot((x - 30) / 9, (z - 27) / 5) < 1: g.put(x, 0, z, '#pave')
    for a in range(8): g.set(30 + round(1.6 * math.cos(a * .785)), 1, 28 + round(1.6 * math.sin(a * .785)), 'cobbled_deepslate_slab[type=bottom,waterlogged=false]')
    g.set(30, 1, 28, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(30, 1, 26, AIR); [g.set(30, y, 24 + 1, AIR) for y in ()]
    for x in (28, 32): [g.set(x, y, 28, 'dark_oak_fence') for y in (2, 3)] if False else None
    k.start = (35, 1, 22); k.woodpile(28, 20, 3, 'x', 2); k.barrels(29, 23, n=2); g.put(26, 1, 30, k.log('x')); g.put(34, 1, 30, k.log('x')); thorn(k, 21, 28, 0, 5, 2.4); thorn(k, 40, 28, 0, 5, .6)
    g.set(24, 1, 26, AIR); g.set(33, 1, 26, 'dark_oak_fence'); g.set(33, 2, 26, lantern('soul_lantern')); k.lim = (-20, 90); return k, k.furnish([('bed', 'low', 2), ('chest', 'low', 1), ('craft', 'low', 1), ('barrel', 'low', 1)], False)


def home_2(P):
    k = H('home_2', P, 82); g = k.g                                     # one room wide and four floors high, leaning
    a, y, top = crooked(k, 25, 14, 34, 24, (5, 4, 4, 4), 'z', ((1, 1), (-1, 1), (1, 0)), pitch=2.5)
    k.entry(29, 24, deep=0, hood=False, lamp=False); lampon(k, 31, 4, 24, 'south'); lampon(k, a[2], 12, 20, 'east', 2); k.start = (29, 1, 22)
    k.stairs(27, 15, 0, 5, 'east'); k.stairs(32, 17, 5, 9, 'west'); k.stairs(27, 15, 9, 13, 'east'); k.up(33, 15, 13, 17, 'south'); k.stack(27, 16, 17, top + 3, (1, 2)); k.pavement(23, 25, 38, 31); k.barrels(33, 27, n=3); k.lamp(24, 30, 0); thorn(k, 37, 28, 0, 5, .5); g.set(30, top + 2, a[3] + 1, 'lightning_rod[facing=up,powered=false,waterlogged=false]') if False else None
    k.jetty(a[0], a[1], a[2], a[3], 17, 4, sides='s') if False else None; return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 83); g = k.g                                     # a manor gone to seed: a high wing, a low one, a round turret, a dead tree in the court
    a, y, top = crooked(k, 18, 12, 29, 25, (5, 5, 4), 'z', ((-1, 1), (0, 1)), pitch=2.); 
    k.plinth(30, 14, 42, 22, 5); k.timber(29, 14, 42, 22, 5, 4, 4, brace=False, box=False, shut=False, sides='sen'); k.saddle(29, 14, 42, 22, 9, 'x', 1.75, 2, 1, flare=1, ends=(False, True)); k.gablet(36, 21, 'south', 1, 2, 5)
    for z in (17, 18): [g.set(x, y0 + v, z, AIR) for x in (28, 29, 30, 31) for y0 in (0, 5) for v in (1, 2, 3)]; [g.set(x, y0, z, '#floor') for x in (28, 29, 30, 31) for y0 in (0, 5)]
    k.tower(42, 24, 3, 0, 14, role='stonew', trim='trim', belts=(6,), foot=1.2, footh=4, head=1, headh=4, win=5, floors=(), crown=False, wh=2); k.spire(42, 24, 4, 15, 15, flare=1.1); [g.set(42, v, 24, AIR) for v in ()]
    k.entry(35, 22, deep=0, hood=False, lamp=False); lampon(k, 33, 4, 22, 'south'); k.start = (35, 1, 20); k.stairs(20, 13, 0, 5, 'east'); k.stairs(26, 15, 5, 10, 'west'); k.up(27, 13, 10, 14, 'south'); k.stack(20, 14, 14, top + 3, (1, 2))
    k.yard(16, 28, 46, 35, fence='#base|wl', gap={(x, 35) for x in (34, 35, 36)}); k.pavement(34, 23, 36, 35); k.tree(28, 30, 0, 'dead', 8, 5); g.set(33, 2, 35, lantern('soul_lantern')); g.set(37, 2, 35, lantern('soul_lantern')); cage(k, 31, 7, 28, 1) if False else None
    [g.put(x, 1, 31, s) for x, s in ((20, 'mossy_cobblestone_wall'), (22, 'cobbled_deepslate_wall'), (24, 'mossy_cobblestone_wall'))]; return k, k.furnish()


def store(P):
    k = H('store', P, 84); g = k.g                                      # where the plunder lies: a black barn, its ridge set with thorns, chains and a hoist
    k.plinth(19, 13, 41, 26, 3); k.timber(19, 13, 41, 26, 3, 5, 4, brace=False, box=False, shut=False, sunk=True, tall=2); k.saddle(19, 13, 41, 26, 8, 'x', 1.5, 2, 1, flare=1); k.gablet(30, 25, 'south', 2, 4, 7)
    for x in range(27, 34): [g.set(x, y, 26, DK + '[axis=y]' if x in (27, 33) else DK + '[axis=x]' if y == 7 else AIR) for y in range(1, 8)]; g.set(x, 0, 26, '#pave'); [g.set(x, y, 27, AIR) for y in (1, 2)]; g.set(x, 0, 27, '#pave')
    for x in (28, 32): [g.set(x, y, 26, 'iron_bars') for y in (4, 5, 6)]
    for x in range(21, 41, 4): thorn(k, x, 19, k.last['top'] - 1 if False else 19, 4, 1.6 if x % 8 else -1.6)
    k.start = (30, 1, 23); k.pavement(17, 28, 43, 34); k.barrels(20, 30, n=4); k.barrels(37, 30, n=4); g.put(25, 1, 31, 'chiseled_deepslate'); g.put(26, 1, 31, 'gold_block'); lampon(k, 26, 7, 26, 'south'); lampon(k, 34, 7, 26, 'south'); k.up(21, 15, 0, 8, 'south')
    [g.set(35, y, 32, DK + '[axis=y]') for y in range(1, 8)]; g.set(35, 0, 32, '#base'); [g.set(x, 8, 32, DK + '[axis=x]') for x in range(32, 37)]; cage(k, 32, 7, 32, 1); return k, k.furnish()


def forge(P):
    k = H('forge', P, 85); g = k.g                                      # the armourers': a black hall with a fire's mouth, three flues like spikes, soul fire
    k.plinth(18, 13, 31, 25, 5); k.jetty(18, 13, 31, 25, 5, 4, sides='s'); k.timber(18, 13, 31, 26, 5, 4, 4, brace=False, box=False, shut=False); k.saddle(18, 13, 31, 26, 9, 'z', 2., 1, 1, flare=1); k.entry(27, 25, deep=0, hood=False, lamp=False); lampon(k, 25, 4, 25, 'south'); [g.set(x, 3, 25, 'iron_bars') for x in (20, 21, 22)]
    for x in range(32, 46):
        for z in range(13, 27): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
        [g.set(x, y, 13, '#stonew') for y in range(1, 6)]
    for x in (32, 38, 45):
        for z in (19, 26): [g.set(x, y, z, DK + '[axis=y]') for y in range(1, 6)]; g.set(x, 1, z, '#base')
    k.saddle(32, 13, 45, 26, 5, 'x', 1.25, 1, 1, flare=1, ends=(False, True))
    for cx, h in ((35, 19), (39, 23), (43, 19)):
        for y in range(0, h + 1):
            r = 1 if y > 5 else 2
            for dx in range(-r, r + 1):
                for dz in range(-1, 2): g.set(cx + dx, y, 12 + dz, '#flue' if abs(dx) == r or abs(dz) == 1 or y < 1 else AIR) if y < h - 1 or (dx + dz) % 2 else None
        g.set(cx, h - 1, 12, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); g.set(cx, 1, 14, 'blast_furnace[facing=south,lit=true]'); g.set(cx, 2, 14, 'chiseled_deepslate')
    for x, z, s in ((36, 18, 'anvil[facing=east]'), (41, 21, 'anvil[facing=north]'), (34, 22, 'smithing_table'), (43, 17, 'grindstone[face=floor,facing=south]'), (38, 23, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for z in (16, 17, 18): [g.set(x, y, z, AIR) for x in (31, 32) for y in (1, 2, 3)]; g.set(31, 0, z, '#floor')
    k.start = (27, 1, 23); k.stairs(20, 15, 0, 5, 'east'); k.pavement(17, 27, 46, 33); g.put(33, 1, 29, 'water_cauldron[level=3]'); k.barrels(41, 29, n=3); k.woodpile(19, 29, 4, 'x', 3); k.lamp(29, 32, 0); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 86); g = k.g                                     # the raiders' inn: four floors out of true, a bay on crooked props, a boar's head over the door
    a, y, top = crooked(k, 18, 12, 38, 25, (6, 4, 4), 'x', ((-1, 1), (1, 1)), pitch=2., stone=True, over=2)
    for x in (22, 28, 34): k.gablet(x, a[3] - 2, 'south', 1, 3, 6)
    k.tower(41, 22, 4, 0, 21, role='stonew', trim='trim', belts=(6, 12), foot=1.4, footh=4, head=1, headh=5, win=5, floors=(6, 10, 14), crown=False, wh=2); k.spire(41, 22, 5, 22, 17, flare=1.2)
    for y0, z in ((0, 21), (6, 21), (10, 21)): [g.set(x, y0 + v, z, AIR) for x in (36, 37, 38, 39) for v in (1, 2)]; [g.set(x, y0, z, '#floor') for x in (36, 37, 38, 39)]
    for q in (0, 1): k.door(27 + q, 1, 25, 'south', False, False, main=q == 0)
    for q in (-1, 2): [g.set(27 + q, v, 25, DK + '[axis=y]') for v in (1, 2, 3)]
    for q in range(-1, 3): g.set(27 + q, 3, 25, DK + '[axis=x]')
    g.set(27, 0, 26, '#base'); g.set(28, 0, 26, '#base'); [g.set(27 + q, v, 26, AIR) for q in (0, 1) for v in (1, 2)]; k.start = (27, 1, 23); lampon(k, 24, 5, 26, 'south', 1); lampon(k, 32, 5, 26, 'south', 1)
    k.stairs(20, 14, 0, 6, 'east'); k.stairs(34, 14, 6, 10, 'west'); k.stairs(20, 14, 10, 14, 'east'); k.stack(33, 14, 14, top + 3, (2, 1)); k.sign(30, 10, a[3] + 1, 'south', 'purple_wool'); k.pavement(16, 28, 46, 35)
    for x in (20, 25): k.table(x, 32, x + 2, 32, 1)
    k.barrels(36, 31, n=4); k.lamp(18, 34, 0); k.lamp(33, 34, 0); k.table(24, 18, 30, 18, 1); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 87); g = k.g                                   # the band's hall: ribs of black stone, a gate like a mouth, spears about the yard
    t = k.hall(17, 13, 43, 23, 0, (6, 4), 5, role='stonew', plinth=2, kind='arch'); k.saddle(17, 13, 43, 23, t, 'x', 2., 1, 1, flare=1, frame=False)
    for x in (17, 23, 37, 43): k.pinnacle(x, 25, 0, 14, trim='trim') if False else [g.set(x, y, 25, '#trim') for y in range(0, 12)] and k.pinnacle(x, 25, 12, 5)
    k.arch(30, 0, 23, 'south', 1, 4, 3, orders=1, pointed=True)
    for s in (-1, 1): thorn(k, 30 + s * 3, 25, 0, 8, math.pi / 2 - s * .5)
    k.start = (30, 1, 20); k.stairs(20, 15, 0, 6, 'east'); k.up(41, 15, 6, 10, 'south'); k.pavement(14, 26, 46, 35); lampon(k, 26, 5, 24, 'south'); lampon(k, 34, 5, 24, 'south')
    for x in range(14, 47, 3):
        if not 25 < x < 35: [g.set(x, y, 35, 'dark_oak_fence') for y in (1, 2, 3)]; g.set(x, 4, 35, 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]')
    [(g.put(x, 1, 31, 'hay_block[axis=y]'), g.put(x, 2, 31, 'target')) for x in (18, 21)]; [(g.put(x, 1, 31, k.wsb('top')), g.put(x, 2, 31, 'iron_bars')) for x in (38, 39, 41)]
    [g.set(24, y, 31, DK + '[axis=y]') for y in range(1, 8)]; [g.set(x, 8, 31, DK + '[axis=x]') for x in (24, 25, 26)]; cage(k, 26, 7, 31, 1); k.banner(27, 9, 23, 'south', 'black_wool', 6, 0); k.banner(33, 9, 23, 'south', 'black_wool', 6, 0); return k, k.furnish()


def tower(P):
    k = H('tower', P, 88); g = k.g                                      # the crooked tower: each stage a little aside of the one below, a moon of amethyst between two horns
    y = 0; at = ((30, 24, 5, 9), (30, 24, 4, 8), (31, 24, 4, 8), (31, 23, 4, 7)); fl = [0]
    for i, (cx, cz, r, h) in enumerate(at):
        k.tower(cx, cz, r, y, y + h, role='stonew', trim='trim', belts=(h,), foot=1.8 if i == 0 else 0, footh=6, head=0, win=4, floors=(), crown=False, wh=3, n=4, a0=45 * (i % 2)); y += h; fl.append(y)
        for dx in range(-r + 1, r):
            for dz in range(-r + 1, r):
                if math.hypot(dx, dz) < r - 1.2: g.set(cx + dx, y, cz + dz, '#floor'); 
    for x in (29, 30, 31): [g.set(x, v, z, AIR) for z in range(28, 32) for v in (1, 2, 3)]; [g.set(x, 0, z, '#floor') for z in range(28, 32)]
    k.arch(30, 0, 31, 'south', 1, 3, 3, pointed=True); k.start = (30, 1, 27); cx, cz = 31, 23
    k.tower(cx, cz, 4, y, y + 6, role='stonew', trim='trim', belts=(1,), foot=0, head=1, headh=5, win=0, floors=(), crown=True)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if math.hypot(dx, dz) < 3.6: g.set(cx + dx, y + 6, cz + dz, '#floor'); [g.set(cx + dx, y + v, cz + dz, AIR) for v in range(1, 6)] if math.hypot(dx, dz) < 3 else None
    for i in range(4): cx_ = (at[i][0] + (at[i + 1][0] if i < 3 else 31)) // 2; k.up(cx_ + (1 if i % 2 else -1), 24 - 2 if i < 3 else 21, fl[i], fl[i + 1], 'south')
    k.up(cx - 1, cz - 2, y, y + 6, 'south'); Y = y + 7
    for s in (-1, 1): k.horn([(cx + s * 4, Y, cz), (cx + s * 9, Y + 7, cz), (cx + s * 4, Y + 15, cz), (cx + s * 1.5, Y + 16, cz)], 'trim', 1.5, .4)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            for dz in range(-3, 4):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d <= 2.7: g.set(cx + dx, Y + 9 + dy, cz + dz, '#crystal' if d > 1.6 else 'shroomlight' if d < 1 else 'purple_stained_glass')
    k.chains((cx - 7, Y + 6, cz), (cx, Y + 6, cz), 1) if False else None; lampon(k, 30, 8, 29, 'south', 1); lampon(k, 35, 16, 24, 'east', 3); cage(k, 26 - 2, 15, 24, 1) if False else None; k.pavement(22, 31, 38, 35); thorn(k, 23, 33, 0, 6, 2.6); thorn(k, 37, 33, 0, 6, .5); return k, k.furnish()


def gate(P):
    k = H('gate', P, 89); g = k.g                                       # a mouth of black stone between two spires; bars like teeth, chains
    k.hall(22, 18, 38, 26, 0, (9, 5), 6, role='stonew', plinth=2, pier=False, wide=2, kind='arch'); k.saddle(22, 18, 38, 26, 14, 'x', 2., 1, 0, flare=1, frame=False, ends=(False, False))
    for s in (-1, 1): k.tower(30 + s * 9, 23, 4, 0, 21, role='stonew', trim='trim', belts=(9, 15), foot=1.8, footh=7, headh=5, n=5, a0=90, floors=(9, 15), crown=False, win=6); k.spire(30 + s * 9, 23, 5, 22, 19, flare=1.2)
    for z in range(15, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 8 - (abs(q) == 2) - (abs(q) > 0))]
    k.arch(30, 0, 27, 'south', 2, 7, 2, orders=1, pointed=True); k.arch(30, 0, 18, 'north', 2, 7, 2, orders=1, pointed=True)
    for q in range(-2, 3): g.set(30 + q, 8 - abs(q), 25, 'iron_bars'); g.set(30 + q, 7 - abs(q), 25, 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]')
    for s in (-1, 1): k.horn([(30 + s * 4, 9, 28), (30 + s * 7, 13, 30), (30 + s * 3, 18, 31)], 'trim', 1.3, .4); lampon(k, 30 + s * 4, 7, 27, 'south', 1)
    k.banner(30, 13, 26, 'south', 'purple_wool', 4, 0); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 90); g = k.g
    k.tower(30, 24, 5, 0, 18, role='stonew', trim='trim', belts=(8,), foot=2, footh=7, headh=5, n=6, floors=(6, 12), crown=False, win=5, door='south'); k.spire(30, 24, 6, 19, 18, flare=1.3); [thorn(k, 30 + round(6 * math.cos(a)), 24 + round(6 * math.sin(a)), 17, 5, a) for a in (.785, 2.356, 3.927, 5.498)]; k.start = (30, 1, 26); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 81), 'round', 'stonew', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'dark': town}
