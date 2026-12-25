"""town_west.py (r114): the West's town, after Rothenburg and Colmar: timber frames over a foot of stone, floors that jut out on their brackets, red roofs that ease off at the eaves; what belongs to all of them (the belfry, the gate, the
wall's towers, the barracks) in the castle's white stone under its blue slate."""
from townkit import *  # noqa: F401,F403


def H(nm, P, seed, **k):
    P = dict(P); P.update(post='dark_oak_log[axis=y]', log='dark_oak_log', plank='dark_oak_planks', st='dark_oak_stairs', slab='dark_oak_slab', trap='spruce_trapdoor', fence='dark_oak_fence', door='spruce_door', pile='oak_log',
                          flowers=('poppy', 'allium', 'pink_tulip', 'red_tulip', 'azure_bluet', 'cornflower'), bush='flowering_azalea_leaves'); P.update(k)
    return House(nm, P, seed, wall=('calcite calcite white_terracotta white_concrete smooth_quartz white_terracotta birch_planks', dict(base=.22, cloud=.7, foot=4, eave=.3)),
                 stonew=('calcite smooth_quartz polished_diorite light_gray_concrete_powder smooth_stone andesite', dict(base=.2, cloud=.6, foot=7)),
                 base=('smooth_stone andesite stone stone_bricks cobblestone mossy_cobblestone', dict(base=.34, cloud=.7, foot=5)), trim=('smooth_stone polished_andesite stone_bricks', dict(base=.3, cloud=.5, foot=0, eave=.2)),
                 ridge=('dark_oak_planks', dict(foot=0)), flue=('stone_bricks andesite cobblestone bricks', dict(base=.4, cloud=.9, foot=0)), roof=('granite bricks bricks mangrove_planks', dict(foot=0, base=.5, cloud=1.0, scale=4, eave=.12)), slate=('warped_planks warped_planks dark_prismarine dark_prismarine', dict(foot=0, base=.5, cloud=.9, eave=.1)),
                 thatch=('spruce_planks spruce_planks oak_planks', dict(foot=0, base=.5, cloud=1.)), floor=('spruce_planks', dict(foot=0)), glass=('glass_pane', dict()),
                 pave=('smooth_stone polished_andesite andesite stone gravel cobblestone', dict(base=.4, cloud=.9, foot=0, eave=.1, scale=3)))


def home_1(P):
    k = H('home_1', P, 1); g = k.g
    k.plinth(24, 19, 36, 28); k.timber(24, 19, 36, 28, 1, 4, 4, skip={('s', 1)}, sunk=True); k.entry(30, 27)
    k.saddle(24, 19, 36, 28, 5, 'x', 1.25, 2, 1); k.gablet(33, 28, 's', 0, 3, 5) if False else None; k.gablet(33, 26, 'south', 1, 2, 5); k.gablet(27, 26, 'south', 1, 2, 5)
    k.stack(37, 23, 0, 15, (1, 2), taper=5)
    k.stairs(26, 21, 0, 5, 'east'); k.yard(22, 29, 38, 34, fence='#base|wl', gap={(29, 34), (30, 34), (31, 34)}); k.pavement(29, 29, 31, 34); g.set(28, 2, 34, lantern()); g.set(32, 2, 34, lantern())
    k.woodpile(21, 20, 4, 'z', 3); k.bush(24, 31); k.barrels(35, 30, n=3); k.bench(27, 29, 'south'); k.tree(35, 33, 0, 'oak', 5, 3) if False else k.bush(36, 32)
    return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 2); g = k.g; T = Mat('trim')                     # a merchant's: his shop below, two floors and a loft with its hoist
    k.plinth(25, 15, 35, 28, 5); k.arcade(25, 35, 28, 0, 4, 5, 'base')
    for x in range(26, 35):
        for y in range(1, 5): g.set(x, y, 27, '#base' if y == 1 and x != 30 or x == 30 and y > 2 else 'glass_pane' if x != 30 and y < 4 else '#base')
    k.door(30, 1, 27, 'south', False); g.set(30, 0, 28, '#base'); k.start = (30, 1, 26)
    k.jetty(25, 15, 35, 28, 5, 5, sides='sew'); k.timber(24, 15, 36, 29, 5, 4, 4, tall=2); k.jetty(24, 15, 36, 29, 9, 4, sides='s'); k.timber(24, 15, 36, 30, 9, 4, 4, box=True)
    k.saddle(24, 15, 36, 30, 13, 'z', 1.5, 2, 1, back=1); k.gablet(33, 21, 'east', 1, 2, 5); k.gablet(27, 21, 'west', 1, 2, 5); k.stack(27, 18, 15, 27)
    k.stairs(27, 17, 0, 5, 'south'); k.stairs(33, 26, 5, 9, 'north'); k.stairs(27, 18, 9, 13, 'south')
    k.awning(26, 29, 29, 4, 2, ('green_wool', 'white_wool'), False); k.awning(31, 34, 29, 4, 2, ('green_wool', 'white_wool'), False)
    k.pavement(23, 29, 37, 33); k.barrels(24, 31, n=4); g.put(35, 1, 31, 'pumpkin'); g.put(36, 1, 31, 'melon'); g.put(36, 1, 30, 'hay_block[axis=y]'); g.put(34, 1, 31, k.wsb('top')); g.put(26, 1, 31, k.wsb('top')); g.put(26, 2, 31, 'potted_poppy')
    k.sign(37, 8, 27, 'east', 'gold_block')
    for v, x in ((16, 30),): g.set(x, 17, 31, k.log('z')); g.set(x, 17, 32, k.log('z')); g.set(x, 16, 32, 'chain[axis=y,waterlogged=false]'); g.set(x, 15, 32, 'chain[axis=y,waterlogged=false]'); g.set(x, 14, 32, 'hay_block[axis=y]')
    k.lamp(23, 33, 0); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 3); g = k.g                                      # a well-to-do family's: a long house, a wing to the street, a round stair tower in the angle
    k.plinth(20, 14, 38, 23, 1); k.plinth(30, 23, 39, 31, 1); k.timber(20, 14, 38, 23, 1, 4, 4, sunk=True, skip={('s', 0), ('s', 1), ('s', 2), ('s', 3)}); k.timber(30, 22, 39, 31, 1, 4, 4, sunk=True, skip={('n', 0), ('n', 1), ('s', 1)}, sides='sew')
    for y in range(1, 5):
        for x in range(32, 38): [g.set(x, y, z, AIR) for z in (21, 22, 23, 24)]
    k.jetty(30, 22, 39, 31, 5, 4, sides='se'); k.timber(20, 14, 38, 23, 5, 4, 4, skip={('s', 2), ('s', 3)}); k.timber(30, 22, 40, 32, 5, 4, 5, sides='sew', skip={('w', 0)})
    for y in range(6, 9):
        for x in range(32, 37): [g.set(x, y, z, AIR) for z in (21, 22, 23, 24)]
    k.saddle(20, 14, 38, 23, 9, 'x', 1.25, 2, 1); a = dict(k.last); k.saddle(30, 18, 40, 32, 9, 'z', 1.25, 2, 1, ends=(False, True)); k.last = a; k.gablet(24, 21, 'south', 1, 2, 5)
    for y in range(10, 13):
        for x in range(33, 38): [g.set(x, y, z, AIR) for z in range(17, 24) if y < 12 or abs(x - 35) < 2]
    k.tower(28, 25, 3, 0, 13, role='wall', trim='trim', belts=(5,), foot=1, footh=3, head=0, win=5, floors=(), wh=2, crown=False); k.spire(28, 25, 3.4, 14, 11, 'roof', flare=1.2)
    for y in range(1, 13):
        for a_ in (-1, 0, 1):
            for b in (-1, 0, 1): g.set(28 + a_, y, 25 + b, AIR)
    k.wind(28, 25, 0, 9, 3)
    for y0 in (0, 5, 9):
        for y in (1, 2):
            for z in (21, 22, 23): g.set(28, y0 + y, z, AIR)
        for z in (22, 23): g.set(28, y0, z, '#floor')
    for y in (1, 2, 3): g.set(28, y, 27, AIR); g.set(28, y, 28, AIR)
    k.door(28, 1, 28, 'south', False); g.set(28, 3, 28, '#trim'); g.set(28, 0, 28, '#base'); g.set(27, 1, 28, '#trim'); g.set(29, 1, 28, '#trim'); g.set(27, 2, 28, '#trim'); g.set(29, 2, 28, '#trim'); k.start = (28, 1, 27)
    k.stack(23, 13, 0, 18, (2, 1), taper=7); k.yard(19, 24, 41, 36, fence='#base|wl', gap={(x, 36) for x in range(27, 30)}); k.pavement(27, 29, 29, 36); k.tree(23, 30, 0, 'oak', 6, 3); k.bush(39, 34); k.bush(33, 34); k.barrels(31, 33, n=3); k.bench(24, 33, 'south', 3)
    g.set(26, 2, 36, lantern()); g.set(30, 2, 36, lantern()); return k, k.furnish()


def store(P):
    k = H('store', P, 4); g = k.g                                       # the tithe barn: stone and buttresses, a great roof, its hoist over the doors
    k.plinth(20, 14, 40, 28, 4, batter=True); k.timber(20, 14, 40, 28, 4, 4, 4, low=None, sunk=True, shut=False, box=False, tall=1)
    for f, n, at in k.sides(20, 14, 40, 28):
        for q in k.posts(n, 5):
            for y in range(1, 5): x, z = at(q, 1); g.set(x, y, z, '#base' if y < 4 else Mat('base').st(OPP[f]))
    k.saddle(20, 14, 40, 28, 8, 'x', 1.25, 2, 1, hip=0); k.gablet(30, 27, 'south', 2, 4, 9)
    for x in range(28, 33):
        for y in range(1, 6 if abs(x - 30) < 2 else 5):
            for z in (27, 28, 29): g.set(x, y, z, AIR)
        for z in (27, 28, 29): g.set(x, 0, z, '#pave')
    for x in (27, 33):
        for y in range(1, 6): g.set(x, y, 28, k.log()); g.set(x, y, 27, '#base')
    for x in range(27, 34): g.set(x, 6, 28, k.log('x'))
    for x, s in ((28, 'west'), (32, 'east')): g.set(x, 5, 28, k.wst(s, 'top'))
    g.set(30, 14, 28, k.log('z')); g.set(30, 14, 29, k.log('z')); g.set(30, 14, 30, k.log('z')); [g.set(30, y, 30, 'chain[axis=y,waterlogged=false]') for y in (13, 12, 11)]; g.set(30, 10, 30, 'hay_block[axis=y]')
    k.start = (30, 1, 26); k.pavement(18, 29, 42, 34); k.barrels(21, 31, n=4); k.barrels(37, 32, n=3)
    for x, y, z in ((23, 1, 31), (24, 1, 31), (24, 2, 31), (25, 1, 32)): g.put(x, y, z, 'hay_block[axis=x]')
    for x in range(34, 37): g.put(x, 1, 31, k.wsb('top')); g.put(x, 2, 31, 'hay_block[axis=x]') if x < 36 else None                    # a cart
    for x in (34, 36):
        for z in (30, 32): g.put(x, 1, z, k.tr('north' if z == 30 else 'south'))
    g.put(37, 1, 31, 'dark_oak_fence') if g.empty(37, 1, 31) else None; k.lamp(19, 33, 0); k.lamp(41, 33, 0); k.up(22, 16, 0, 8, 'south'); return k, k.furnish()


def forge(P):
    k = H('forge', P, 5); g = k.g                                       # the gunsmiths': a stone workshop under a dwelling, a yard under an open roof, the great flue
    k.plinth(18, 14, 30, 27, 4); k.jetty(18, 14, 30, 27, 5, 4, sides='sw'); k.timber(17, 14, 30, 28, 5, 4, 4); k.saddle(17, 14, 30, 28, 9, 'z', 1.25, 2, 1)
    for x in range(20, 24):
        for y in (2, 3): g.set(x, y, 27, 'iron_bars')
    k.entry(26, 27, two=False, deep=0, hood=False); g.set(26, 3, 27, k.log('x'))
    for x in range(31, 43):                                             # the open shop
        for z in range(14, 28): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    for x in range(31, 43):
        for y in range(1, 5): g.set(x, y, 14, '#base')
    for x in (34, 38, 42):
        for z in (18, 23, 27):
            if x == 42 or z == 27: [g.set(x, y, z, k.log()) for y in range(1, 6)]; g.set(x, 1, z, '#base')
    for x in range(31, 43): g.set(x, 5, 27, k.log('x')); g.set(x, 5, 14, k.log('x')); g.put(x, 4, 27, k.wst('west' if x in (35, 39, 32) else 'east', 'top')) if x in (33, 35, 37, 39, 41, 32) else None
    for z in range(14, 28): g.set(42, 5, z, k.log('z')); g.set(31, 5, z, k.log('z')) if g.empty(31, 5, z) else None
    k.saddle(31, 14, 42, 27, 5, 'x', .75, 2, 1, ends=(False, True), frame=True); k.stack(34, 12, 0, 17, (3, 2), taper=8, cap=True)
    for x in range(33, 37):
        for y in (1, 2): g.set(x, y, 14, 'blast_furnace[facing=south,lit=true]' if y == 1 and x in (33, 36) else 'lava_cauldron' if y == 1 else 'chiseled_stone_bricks')
    for x, z, s in ((36, 20, 'anvil[facing=east]'), (39, 22, 'anvil[facing=north]'), (34, 23, 'smithing_table'), (40, 17, 'grindstone[face=floor,facing=south]'), (38, 17, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    for x in (30,):
        for z in (17, 18): [g.set(x, y, z, AIR) for y in (1, 2, 3)]
    k.pavement(17, 28, 43, 32); g.put(20, 1, 30, 'water_cauldron[level=3]'); k.barrels(41, 29, n=3); k.woodpile(32, 30, 3, 'x', 2); k.sign(29, 7, 29, 'south', 'iron_block'); k.lamp(24, 31, 0); g.set(37, 4, 21, lantern('lantern', True)); g.set(37, 5, 21, 'chain[axis=y,waterlogged=false]')
    k.stairs(20, 16, 0, 5, 'south'); return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 6); g = k.g                                      # the inn: three floors, a gallery along the front, a round corner tower
    k.plinth(18, 13, 40, 27, 1); k.timber(18, 13, 40, 27, 1, 5, 4, sunk=True, tall=3, skip={('s', 2), ('s', 3)}); k.entry(29, 26, two=True, deep=1)
    k.jetty(18, 13, 40, 27, 6, 4, sides='sw'); k.timber(17, 13, 40, 28, 6, 4, 4); k.jetty(17, 13, 40, 28, 10, 4, sides='s'); k.timber(17, 13, 40, 29, 10, 4, 4); k.saddle(17, 13, 40, 29, 14, 'x', 1.0, 2, 1)
    for x in (22, 28, 34): k.gablet(x, 27, 'south', 1, 2, 6)
    k.tower(41, 27, 4, 0, 17, role='stonew', trim='trim', belts=(6, 11), foot=1.4, footh=4, head=1, headh=4, win=5, floors=(6, 11), crown=False, wh=2); k.spire(41, 27, 5, 18, 15, 'slate', flare=1.2)
    for y0, z in ((0, 24), (6, 24), (10, 24)):
        for x in (37, 38, 39):
            for y in (1, 2): g.set(x, y0 + y, z, AIR)
        for x in (37, 38, 39): g.set(x, y0, z, '#floor')
    k.stairs(20, 15, 0, 6, 'east'); k.stairs(34, 15, 6, 10, 'west'); k.stairs(21, 15, 10, 14, 'east') if False else k.up(20, 15, 10, 14, 'east')
    k.stack(35, 12, 0, 25, (2, 1), taper=8); k.pavement(16, 28, 46, 34)
    for x in range(20, 29, 4): g.put(x, 1, 31, k.P['fence']); g.put(x, 2, 31, 'spruce_pressure_plate[powered=false]'); g.put(x - 1, 1, 31, k.wst('west')); g.put(x + 1, 1, 31, k.wst('east'))
    k.sign(26, 9, 30, 'south', 'red_wool'); k.barrels(35, 31, n=4); k.lamp(18, 33, 0); k.lamp(34, 33, 0); k.table(24, 19, 31, 19, 1); k.table(24, 23, 27, 23, 1); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 7); g = k.g                                    # the watch's hall: white stone, slate, a square tower at its end, the yard where they drill
    top = k.hall(16, 13, 36, 23, 0, (5, 5), 5, role='stonew', trim='trim', wide=1, plinth=2); k.roof(16, 13, 36, 23, top, 'x', 1.5, 1, 'slate', 'trim', '#stonew', dormers=3)
    k.tower(39, 18, 5, 0, 20, role='stonew', shape='sq', belts=(5, 10), foot=1, footh=4, head=1, headh=5, win=5, floors=(5, 10, 15), wh=3); k.arch(26, 0, 23, 'south', 1, 4, 3, orders=1)
    for z in (22, 23, 24): [g.set(26 + q, 0, z, '#pave') for q in (-1, 0, 1)]
    for y0 in (0, 5):
        for x in (33, 34, 35, 36):
            for y in (1, 2): g.set(x, y0 + y, 18, AIR)
            g.set(x, y0, 18, '#floor')
    k.start = (26, 1, 20); k.stairs(19, 15, 0, 5, 'east'); k.pavement(15, 24, 45, 34)
    for x in (18, 22, 32): g.put(x, 1, 32, 'dark_oak_fence'); g.put(x, 2, 32, 'target'); g.put(x, 1, 33, 'hay_block[axis=x]') if False else None
    for x in (37, 38, 39): g.put(x, 1, 31, k.wsb('top')); g.put(x, 2, 31, 'iron_bars') if x != 38 else None
    for q in (-3, 3): k.banner(26 + q, 9, 23, 'south', None, 6, 0)
    k.lamp(23, 33, 0); k.lamp(29, 33, 0); k.barrels(42, 30, n=4); k.flag(39, 23, 18, 5, 5, way=(1, 0)); return k, k.furnish()


def tower(P):
    k = H('tower', P, 8); g = k.g; T = Mat('trim')                      # the belfry: what is seen from every street
    k.tower(30, 24, 5, 0, 25, role='stonew', shape='sq', belts=(6, 12, 18), foot=1.6, footh=6, head=0, win=6, floors=(6, 12, 18), wh=3, crown=False, door='south')
    for y in range(26, 32):                                             # the bells' stage, open on every side
        for x in range(25, 36):
            for z in range(19, 30):
                e = x in (25, 35) or z in (19, 29); p = (x - 25) % 5 < 1 or (z - 19) % 5 < 1; c = x in (25, 26, 34, 35) and z in (19, 20, 28, 29)
                g.set(x, y, z, '#floor' if y == 26 and not e else T.b if y in (26, 31) and (e or y == 31) else '#stonew' if e and ((x in (25, 35) and (z - 19) % 5 == 0) or (z in (19, 29) and (x - 25) % 5 == 0)) else T.wl if e and y == 27 else AIR)
    for f, n, at in k.sides(25, 19, 35, 29):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, 31, z, T.up(OPP[f])); g.put(x, 25, z, T.up(OPP[f]))
        for i in (1, 4, 6, 9): x, z = at(i, 0); g.set(x, 30, z, T.up((CCW if i in (1, 6) else CW)[OPP[f]]))
    k.spire(30, 24, 5.6, 32, 19, 'slate', shape='oct', flare=1.6); g.set(30, 30, 24, 'bell[attachment=ceiling,facing=north,powered=false]'); g.set(30, 31, 24, T.b)
    for a in (-1, 1):
        for b in (-1, 1): k.spire(30 + 5 * a, 24 + 5 * b, 1, 32, 7, 'slate', flare=.6)
    for y in range(19, 27): g.set(27, y, 21, S('ladder', facing='east', waterlogged='false')); g.set(26, y, 21, '#stonew')
    g.set(27, 27, 21, AIR); k.pavement(23, 17, 37, 34)
    for x, z in ((24, 33), (36, 33)): k.lamp(x, z, 0)
    k.start = (30, 1, 26); return k, k.furnish()


def gate(P):
    k = H('gate', P, 9); g = k.g; T = Mat('trim')
    k.hall(24, 17, 36, 25, 0, (8, 5), 6, role='stonew', plinth=2, pier=False, wide=2); k.roof(24, 17, 36, 25, 13, 'x', 1.5, 1, 'slate', 'trim', '#stonew', ends=(False, False), dormers=1)
    for s in (-1, 1): k.tower(30 + s * 8, 23, 4, 0, 20, role='stonew', belts=(8, 14), foot=1.8, footh=6, headh=5, n=4, a0=90, floors=(8, 14), crown=False, win=6); k.spire(30 + s * 8, 23, 5, 21, 15, 'slate')
    for z in range(15, 31):
        for q in range(-2, 3):
            g.set(30 + q, 0, z, '#pave')
            for y in range(1, 7 - (abs(q) == 2)): g.set(30 + q, y, z, AIR)
        if 17 <= z <= 25:
            for q in (-3, 3): [g.set(30 + q, y, z, '#stonew') for y in range(1, 8)]
            for q in range(-2, 3): g.set(30 + q, 7, z, '#stonew')
    k.arch(30, 0, 26, 'south', 2, 5, 2, orders=1); k.arch(30, 0, 17, 'north', 2, 5, 2, orders=1)
    for x in range(28, 33): g.set(x, 6, 24, 'iron_bars'); g.set(x, 5, 24, 'iron_bars') if abs(x - 30) < 2 else None
    for s in (-1, 1): k.banner(30 + s * 5, 12, 25, 'south', None, 6, 0)
    k.banner(30, 12, 25, 'south', None, 4, 1); g.set(30, 6, 21, lantern('lantern', True)); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 10); g = k.g
    k.tower(30, 24, 5, 0, 17, role='stonew', belts=(8,), foot=2, footh=6, headh=5, n=6, floors=(6, 12), crown=False, win=5, door='south'); k.spire(30, 24, 6, 18, 16, 'slate'); k.start = (30, 1, 26); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 11), 'round', 'stonew', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk': town}
