"""yards.py (r114, the user: "なんか余白多すぎん"): what fills the bare ring of grass behind the capital's two walls, eleven by eleven, its front to the south (tools/citadel/strips.py sets them). The town's wall is a fortress's: a camp, a shell park,
a drill ground, a stable with its wagon, an armourer's lean-to, a watch-tower, a magazine under its earth, a bakehouse, a timber yard, a cistern; between them orchards and allotments for the siege. Within the king's own wall
it is a garden: parterres, a long pool, a pavilion of blue and gold, clipped trees."""
from nooks import *  # noqa: F401,F403
from nooks import Nook

BL, GD, WH = 'blue_wool', 'yellow_wool', 'white_wool'
SLAB = 'mud_brick_slab[type=%s,waterlogged=false]'
BAR = 'barrel[facing=up,open=false]'


def banner(n, a, b, col='blue', y=1, rot=0): n.at(a, y, b, '%s_banner[rotation=%d]' % (col, rot), {'id': 'minecraft:banner'})


def barrel(n, a, y, b, f='up'): n.at(a, y, b, 'barrel[facing=%s,open=false]' % f, {'id': 'minecraft:barrel'})


def ground(n, s, m=4):
    for a in range(-m, m + 1):
        for b in range(-m, m + 1): n.at(a, 0, b, s if isinstance(s, str) else s[(a + b) % len(s)])


def bags(n, cells):
    """Sandbags two high, a gap where one goes in."""
    for a, b in cells: n.at(a, 1, b, 'packed_mud'); n.at(a, 2, b, SLAB % 'bottom')


def yard_camp(n):
    ground(n, 'coarse_dirt')
    for c, w in ((-3, WH), (0, BL), (3, WH)):
        for b in (-4, -3, -2):
            for s in (-1, 1): n.at(c + s, 1, b, w)
            n.at(c, 2, b, w); n.at(c, 1, b, AIR if b > -4 else w)
        n.at(c, 1, -3, ('blue' if w == WH else 'white') + '_carpet')
        n.at(c, 3, -3, w.replace('wool', 'carpet'))
    n.at(0, 0, 1, '#base'); n.at(0, 1, 1, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]')
    for a, b, x in ((-2, 1, 'z'), (2, 1, 'z'), (0, 3, 'x'), (1, 3, 'x'), (-1, 3, 'x')): n.at(a, 1, b, n.k.log(x) if not (a and b == 3) else n.k.log(x))
    for a in (-4, 4): n.at(a, 1, 1, n.P['fence']); n.at(a, 2, 1, n.P['fence']); n.at(a, 1, 2, n.P['fence']); n.at(a, 2, 2, 'lantern[hanging=false,waterlogged=false]')
    barrel(n, -4, 1, 3); barrel(n, -4, 1, 4); barrel(n, -4, 2, 4); n.at(4, 1, 4, 'hay_block[axis=y]'); n.at(3, 1, 4, 'crafting_table'); banner(n, -2, 5, 'blue'); banner(n, 2, 5, 'white')


def yard_shells(n):
    k = n.k; ground(n, '#pave', 5); T = Mat('trim')
    for a in (-4, 0, 4):
        for b in (-4, -1): [n.at(a, y, b, k.log()) for y in (1, 2, 3)]
    R = Mat('roof')
    for a in range(-5, 6): n.at(a, 4, 0, R.st('north')); n.at(a, 5, -1, R.st('north')); n.at(a, 6, -2, R.st('north')); n.at(a, 7, -3, R.sb()); n.at(a, 6, -3, R.b); n.at(a, 6, -4, R.st('south')); n.at(a, 5, -5, R.st('south')); n.at(a, 4, -5, AIR)
    for a in range(-4, 5): n.at(a, 4, -1, k.log('x')); n.at(a, 4, -4, k.log('x'))
    for a in (-4, 4): [n.at(a, y, b, '#wall') for y in (4, 5) for b in (-3, -2)]
    for a in (-3, -2, -1, 1, 2, 3):
        n.at(a, 1, -4, T.sb('top')); n.at(a, 2, -4, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        n.at(a, 1, -3, T.sb('bottom')) if abs(a) != 2 else barrel(n, a, 1, -3)
    n.at(0, 3, -2, 'lantern[hanging=true,waterlogged=false]'); barrel(n, 3, 1, -2); barrel(n, 3, 2, -3); n.at(3, 1, -3, BAR)
    bags(n, [(a, 5) for a in range(-5, 6) if abs(a) > 1] + [(s * 5, b) for s in (-1, 1) for b in range(2, 5)])
    for a in (-3, -2, 2, 3): n.at(a, 1, 2, 'lightning_rod[facing=east,powered=false,waterlogged=false]'); n.at(a, 1, 3, 'lightning_rod[facing=east,powered=false,waterlogged=false]')
    banner(n, -5, 1, 'red'); n.lamp(4, 4) if False else None; n.at(5, 1, 1, '#trim'); n.at(5, 2, 1, 'lantern[hanging=false,waterlogged=false]')


def yard_drill(n):
    F = n.P['fence']; ground(n, 'sand')
    for a in range(-5, 6):
        for b in range(-5, 6):
            if max(abs(a), abs(b)) == 5 and not (b == 5 and abs(a) < 2): n.at(a, 1, b, F)
    for a in (-3, 0, 3): n.at(a, 1, -4, 'hay_block[axis=y]'); n.at(a, 2, -4, 'target[power=0]'); n.at(a, 3, -4, 'hay_block[axis=x]'); n.at(a - 1, 1, -4, 'hay_block[axis=x]'); n.at(a + 1, 1, -4, 'hay_block[axis=x]')
    for a in (-3, 3): n.at(a, 1, 1, F); n.at(a, 2, 1, 'hay_block[axis=y]'); n.at(a - 1, 2, 1, F); n.at(a + 1, 2, 1, F); n.at(a, 3, 1, 'target[power=0]')
    for a in range(-4, 5): n.at(a, 0, 3, '#trim')
    for a, b in ((-5, 5), (5, 5), (-5, -5), (5, -5)): n.at(a, 2, b, 'lantern[hanging=false,waterlogged=false]')
    banner(n, -4, 4, 'blue'); banner(n, 4, 4, 'yellow'); barrel(n, 4, 1, -1); barrel(n, 4, 1, -2)


def yard_stable(n):
    k = n.k; ground(n, 'packed_mud', 5); R = Mat('roof'); F = n.P['fence']
    for a in (-5, -2, 2, 5):
        for b in (-5, -2): [n.at(a, y, b, k.log()) for y in (1, 2, 3)]
    for a in range(-5, 6):
        [n.at(a, y, -5, '#wall') for y in (1, 2, 3) if a not in (-5, -2, 2, 5)]
        for b in (-4, -3, -2):
            if a in (-5, 5): [n.at(a, y, b, '#wall') for y in (1, 2) if b != -2]
        n.at(a, 4, -1, R.sb('bottom')); n.at(a, 4, -2, R.sb('top')); n.at(a, 5, -3, R.sb('bottom')); n.at(a, 5, -4, R.sb('top')); n.at(a, 6, -5, R.sb('bottom')); n.at(a, 4, -5, '#wall'); n.at(a, 5, -5, '#wall')
    for a in (-5, 5): n.at(a, 4, -3, '#wall'); n.at(a, 4, -4, '#wall'); n.at(a, 3, -3, '#wall'); n.at(a, 3, -4, '#wall')
    for a in (-4, 4): n.at(a, 1, -4, 'water_cauldron[level=3]'); n.at(a + (1 if a < 0 else -1), 1, -4, 'hay_block[axis=x]')
    n.at(0, 1, -4, 'hay_block[axis=y]'); n.at(1, 1, -4, 'hay_block[axis=y]'); n.at(0, 2, -4, 'hay_block[axis=x]'); n.at(0, 3, -3, 'lantern[hanging=true,waterlogged=false]')
    for a in (-2, 2): [n.at(a, 1, b, F) for b in (-4, -3)]
    for a in (0, 1, 2, 3):                                              # the wagon: its bed, two wheels a side, the shafts
        for b in (2, 3): n.at(a, 1, b, k.wsb('top'))
        n.at(a, 2, 1, 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]') if False else None
    for a in (0, 3): n.at(a, 1, 1, 'grindstone[face=wall,facing=north]'); n.at(a, 1, 4, 'grindstone[face=wall,facing=south]')
    n.at(1, 2, 2, 'hay_block[axis=x]'); n.at(2, 2, 2, 'hay_block[axis=x]'); barrel(n, 3, 2, 3); barrel(n, 2, 2, 3); n.at(-1, 1, 2, F); n.at(-2, 1, 2, F); n.at(-4, 1, 4, 'hay_block[axis=z]'); n.at(-4, 1, 3, 'hay_block[axis=z]'); n.at(-4, 2, 4, 'hay_block[axis=x]'); n.lamp(-4, 1)


def yard_smith(n):
    k = n.k; ground(n, '#pave', 5); hut(k, -4, -4, 2, -1, 3, '#wall', posts=k.log(), open_='s', floor='#base', over=1, axis='x')
    for y in range(1, 9): n.at(3, y, -3, '#base')
    n.at(3, 9, -3, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]')
    n.at(2, 1, -3, 'blast_furnace[facing=west,lit=true]', {'id': 'minecraft:blast_furnace'}); n.at(2, 1, -2, 'lava_cauldron'); n.at(-1, 1, -2, 'anvil[facing=west]'); n.at(-3, 1, -3, 'smithing_table'); n.at(-2, 1, -3, 'grindstone[face=floor,facing=south]'); barrel(n, -3, 1, -2); n.at(0, 3, -3, 'lantern[hanging=true,waterlogged=false]')
    for a, b, h, s in ((3, 1, 2, 'coal_block'), (4, 1, 1, 'coal_block'), (3, 2, 1, 'coal_block'), (4, 0, 1, 'coal_block'), (-4, 2, 1, 'raw_iron_block'), (-4, 3, 2, 'raw_iron_block'), (-3, 3, 1, 'raw_iron_block'), (-4, 4, 1, 'raw_copper_block'), (0, 3, 1, 'iron_block')): [n.at(a, y, b, s) for y in range(1, h + 1)]
    n.at(1, 1, 3, 'water_cauldron[level=3]'); n.lamp(4, 4); n.lamp(-1, 5) if False else None; n.bed(-2, 5, 2, 5, n.fl, .9)


def yard_tower(n):
    k = n.k; F = n.P['fence']; ground(n, '#pave', 5); L = k.log()
    for a in (-2, 2):
        for b in (-3, 1): [n.at(a, y, b, L) for y in range(1, 12)]
    for y in (4, 8):
        for q in (-1, 0, 1): n.at(q, y, -3, k.log('x')); n.at(q, y, 1, k.log('x'))
        for q in (-2, -1, 0): n.at(-2, y, q, k.log('z')); n.at(2, y, q, k.log('z'))
    for y in (2, 3, 6, 7): n.at(-2, y, 0 if y % 2 else -2, F); n.at(2, y, 0 if y % 2 else -2, F); n.at(-1 if y % 2 else 1, y, -3, F)
    for a in range(-3, 4):
        for b in range(-4, 3):
            if not (a == 0 and b == -2): n.at(a, 8, b, k.wsb('top') if max(abs(a), abs(b + 1)) == 3 else '#floor')
            if max(abs(a), abs(b + 1)) == 3: n.at(a, 9, b, F)
    for y in range(1, 9): n.at(0, y, -3, L); n.at(0, y, -2, 'ladder[facing=south,waterlogged=false]')
    R = Mat('roof')
    for i, y in enumerate((11, 12, 13, 14)):
        m = 3 - i
        for a in range(-m, m + 1):
            for b in range(-1 - m, m):
                if max(abs(a), abs(b + 1)) == m: n.at(a, y, b, R.b if not m else R.st('south' if b + 1 == -m else 'north' if b + 1 == m else 'east' if a == -m else 'west'))
    n.at(0, 10, -1, 'lantern[hanging=true,waterlogged=false]'); [n.at(0, y, -1, 'chain[axis=y,waterlogged=false]') for y in (11, 12, 13)]
    bags(n, [(a, 5) for a in (-5, -4, -3, 3, 4, 5)] + [(-5, 4), (5, 4), (-5, 3), (5, 3)]); barrel(n, -4, 1, 3); barrel(n, 4, 1, 3); barrel(n, -5, 1, -4); barrel(n, 5, 1, -4); banner(n, -1, 3, 'blue'); n.lamp(4, -4) if False else None; n.at(3, 1, 3, 'crafting_table')


def yard_magazine(n):
    k = n.k; ground(n, '#pave', 5); T = Mat('trim')
    for b in range(-5, 2):
        for a in range(-5, 6):
            h = 5 - max(0, abs(a) - 1)
            for y in range(1, h + 1):
                if h > 0: n.at(a, y, b, 'grass_block[snowy=false]' if y == h else 'dirt')
    for b in range(-4, 2):
        for a in range(-2, 3):
            for y in range(1, 5): n.at(a, y, b, '#base' if abs(a) == 2 or y == 4 or b == -4 else AIR)
        [n.at(s * 2, 4, b, 'grass_block[snowy=false]') for s in (-1, 1)]
    for a in range(-4, 5):
        for y in range(1, 6):
            if y <= 6 - abs(a) and not (abs(a) <= 1 and y <= 3): n.at(a, y, 2, '#base')
        n.at(a, 7 - abs(a) if abs(a) < 5 else 1, 2, T.sb('bottom'))
    for a in (-1, 1): n.at(a, 3, 2, T.st('west' if a < 0 else 'east', 'top')); n.at(a, 1, 2, 'iron_bars'); n.at(a, 2, 2, 'iron_bars')
    n.at(0, 3, 2, T.sb('top'))
    for b in (-3, -2, -1, 0): barrel(n, -1, 1, b, 'east'); barrel(n, 1, 1, b, 'west'); barrel(n, -1, 2, b, 'east') if b < 0 else None; barrel(n, 1, 2, b, 'west') if b < -1 else None
    n.at(0, 3, -2, 'lantern[hanging=true,waterlogged=false]'); n.at(-3, 1, 3, 'lantern[hanging=false,waterlogged=false]'); n.at(3, 1, 3, 'lantern[hanging=false,waterlogged=false]')
    for a in (-4, 4): n.at(a, 1, 4, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); n.at(a, 0, 4, '#trim')
    for a, b in ((-3, -3), (3, -1), (-3, 0), (3, -4), (0, -4)): n.g.put(C + a, 6 - max(0, abs(a) - 1), Z + b, n.g.rng.choice(n.fl))


def yard_bake(n):
    k = n.k; ground(n, '#pave', 5); hut(k, -3, -4, 3, 0, 3, '#wall', posts=k.log(), open_='s', floor='#floor', over=1, axis='x')
    for a, s in ((-2, 'smoker'), (0, 'furnace'), (2, 'smoker')): n.at(a, 1, -3, s + '[facing=south,lit=true]', {'id': 'minecraft:' + s}); n.at(a, 2, -3, '#base')
    n.at(-1, 1, -3, '#base'); n.at(1, 1, -3, '#base')
    for y in range(1, 9): n.at(0, y, -5, '#base')
    n.at(0, 9, -5, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]')
    for a in (-1, 0, 1): n.at(a, 1, -1, k.wsb('top'))
    n.at(-1, 2, -1, 'cake[bites=0]'); barrel(n, -2, 1, -1); barrel(n, 2, 1, -1); n.at(0, 3, -2, 'lantern[hanging=true,waterlogged=false]')
    for a, b in ((-4, 3), (4, 3)):
        n.at(a, 1, b, 'hay_block[axis=y]'); n.at(a, 1, b + 1, 'hay_block[axis=x]')
    for a in (-1, 0, 1): n.at(a, 1, 3, k.wsb('top'))
    for a in (-1, 1): n.at(a, 1, 2, k.wst('north')); n.at(a, 1, 4, k.wst('south'))
    n.bed(-5, -4, -5, 1, n.fl, .9); n.bed(5, -4, 5, 1, n.fl, .9); n.lamp(-5, 5); n.lamp(5, 5)


def yard_timber(n):
    k = n.k; ground(n, 'coarse_dirt')
    for (b, sp), a0 in zip(((-4, 'spruce_log'), (-1, 'oak_log')), (-4, -4)):
        for i in range(3):
            for a in range(a0, a0 + 5): n.at(a, 1, b + i - 0, sp + '[axis=x]')
        for i in range(2): [n.at(a, 2, b + i, sp + '[axis=x]') for a in range(a0, a0 + 5)] if i == 0 or b == -4 else None
    for a in (2, 3, 4):
        for b in (-4, -3, -2): n.at(a, 1, b, 'spruce_planks'); n.at(a, 2, b, 'oak_planks' if b < -2 else 'spruce_slab[type=bottom,waterlogged=false]')
    for a in (2, 3): [n.at(a, y, b, 'stone_bricks') for b in (0, 1) for y in (1, 2) if not (y == 2 and a == 3)]
    n.at(-3, 1, 4, 'stonecutter[facing=south]'); n.at(-1, 1, 4, k.log('x')); n.at(0, 1, 4, k.log('x')); n.at(-1, 2, 4, n.P['fence']); n.at(2, 1, 4, 'crafting_table'); barrel(n, 3, 1, 4)
    for y in range(1, 7): n.at(4, y, 2, k.log())                        # the crane
    for a in range(1, 5): n.at(a, 7, 2, k.log('x'))
    n.at(1, 6, 2, 'chain[axis=y,waterlogged=false]'); n.at(1, 5, 2, 'chain[axis=y,waterlogged=false]'); n.at(1, 4, 2, 'spruce_log[axis=x]'); n.at(3, 6, 2, n.P['fence']); n.lamp(-4, 5); n.lamp(4, 5) if False else None


def yard_pool(n):
    T = Mat('trim'); ground(n, '#pave', 5)
    for a in range(-4, 5):
        for b in range(-3, 2):
            e = abs(a) == 4 or b in (-3, 1); n.at(a, 0, b, '#base' if e else 'water[level=0]'); n.at(a, 1, b, T.sb('bottom') if e else 'lily_pad' if (a * 3 + b * 5) % 9 == 0 else AIR)
    for a in (-4, 4):
        for b in (-3, 1): n.at(a, 1, b, T.b); n.at(a, 2, b, 'lantern[hanging=false,waterlogged=false]')
    for a in (-3, 3): n.at(a, 1, 4, n.k.wst('south')); n.at(a - 1, 1, 4, n.k.wst('south'))
    n.bed(-4, -5, 4, -5, n.fl, 1.0); n.bed(-1, 3, 1, 4, n.fl, 1.0); n.tree(0, 3, n.th, 2); [n.at(s * 5, 0, b, n.soil) or n.at(s * 5, 1, b, 'azalea' if b % 2 else 'flowering_azalea') for s in (-1, 1) for b in range(-3, 3)]


def yard_orchard(n):
    ground(n, n.soil, 5); T = Mat('trim')
    for q in range(-5, 6): n.at(q, 0, 0, '#pave'); n.at(0, 0, q, '#pave')
    for a in (-3, 3):
        for b in (-3, 3):
            for i in range(-1, 2):
                for j in range(-1, 2): n.g.put(C + a + i, 1, Z + b + j, n.g.rng.choice(n.fl)) if (i or j) else None
            n.tree(a, b, 5, 2)
    n.at(0, 1, 0, T.b); n.at(0, 2, 0, 'lantern[hanging=false,waterlogged=false]')
    for a, b, f in ((-1, 5, 'south'), (1, 5, 'south')): n.at(a, 0, b, '#pave'); n.at(a, 1, b, n.k.wst(f))


def yard_allot(n):
    F = n.P['fence']; ground(n, '#pave', 5)
    for a0, a1 in ((-4, -1), (1, 4)):
        for b0, b1 in ((-4, -1), (1, 4)):
            n.bed(a0, b0, a1, b1, n.crops, 1.0); n.at(a0 + 1, 0, b0 + 1, 'water[level=0]'); n.at(a0 + 1, 1, b0 + 1, AIR)
    for a in range(-5, 6):
        for b in range(-5, 6):
            if max(abs(a), abs(b)) == 5 and not (a == 0 or b == 0): n.at(a, 0, b, n.soil); n.at(a, 1, b, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]' if (a + b) % 3 else 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]')
    n.at(0, 1, 0, 'composter[level=4]'); n.at(-5, 1, 5, F); n.at(-5, 2, 5, 'lantern[hanging=false,waterlogged=false]'); n.at(5, 1, -5, F); n.at(5, 2, -5, 'lantern[hanging=false,waterlogged=false]')


# ------------------------------------------------------------------------------------------------ within the king's wall
HEDGE = 'azalea_leaves[distance=1,persistent=true,waterlogged=false]'


def court_parterre(n):
    ground(n, 'smooth_sandstone', 5)
    for a in range(-5, 6):
        for b in range(-5, 6):
            d = abs(a) + abs(b); m = max(abs(a), abs(b))
            if m == 5 and a and b: n.at(a, 0, b, n.soil); n.at(a, 1, b, HEDGE)
            elif m < 4 and a and b and d in (4,): n.at(a, 0, b, n.soil); n.at(a, 1, b, HEDGE)
            elif a and b and (d < 4 or d > 5) and m < 5: n.at(a, 0, b, n.soil); n.at(a, 1, b, ('blue_orchid', 'oxeye_daisy', 'cornflower', 'white_tulip')[(a * a + b) % 4] if d > 4 else ('dandelion', 'orange_tulip')[(a + b) % 2])
    n.at(0, 1, 0, 'quartz_pillar[axis=y]'); n.at(0, 2, 0, 'potted_azalea_bush')
    for a, b in ((-5, -5), (5, -5), (-5, 5), (5, 5)): n.at(a, 1, b, 'quartz_block'); n.at(a, 2, b, 'lantern[hanging=false,waterlogged=false]')


def court_pool(n):
    ground(n, 'smooth_sandstone', 5)
    for a in range(-4, 5):
        for b in range(-2, 3):
            e = abs(a) == 4 or abs(b) == 2; n.at(a, 0, b, 'smooth_quartz' if e else 'water[level=0]'); n.at(a, 1, b, 'smooth_quartz_slab[type=bottom,waterlogged=false]' if e else 'lily_pad' if abs(a) == 2 and b == 0 else AIR)
    n.at(0, 0, 0, 'smooth_quartz'); n.at(0, 1, 0, 'quartz_pillar[axis=y]'); n.at(0, 2, 0, 'sea_lantern')
    for b in (-4, 4):
        n.bed(-5, b, 5, b, ('blue_orchid', 'white_tulip', 'cornflower', 'dandelion'), 1.0)
        for a in (-4, 0, 4): n.at(a, 1, b, HEDGE); n.at(a, 2, b, HEDGE); n.at(a, 3, b, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')


def court_pavilion(n):
    ground(n, ('smooth_quartz', 'light_blue_terracotta'), 5)
    for a in (-3, 3):
        for b in (-3, 3): [n.at(a, y, b, 'quartz_pillar[axis=y]') for y in (1, 2, 3, 4)]
    for i, y in enumerate((5, 6, 7, 8)):
        m = 4 - i
        for a in range(-m, m + 1):
            for b in range(-m, m + 1):
                if max(abs(a), abs(b)) == m or i == 3: n.at(a, y, b, GD if (a + b) % 2 == 0 and i == 0 else BL if (max(abs(a), abs(b)) == m and (a if abs(b) == m else b) % 2 == 0) else WH)
    n.at(0, 9, 0, 'gold_block'); n.at(0, 7, 0, 'chain[axis=y,waterlogged=false]'); n.at(0, 6, 0, 'lantern[hanging=true,waterlogged=false]')
    for a in range(-4, 5):
        for b in (-4, 4):
            if a % 2 == 0: n.at(a, 4, b, 'yellow_wall_banner[facing=%s]' % ('south' if b > 0 else 'north'), {'id': 'minecraft:banner'}) if False else None
    n.at(0, 1, 0, 'dark_oak_slab[type=top,waterlogged=false]'); n.at(1, 1, 0, 'dark_oak_slab[type=top,waterlogged=false]'); n.at(-1, 1, 0, 'dark_oak_slab[type=top,waterlogged=false]'); n.at(0, 2, 0, 'potted_blue_orchid')
    for a in (-1, 1): n.at(a, 1, -1, 'dark_oak_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'); n.at(a, 1, 1, 'dark_oak_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]')
    for a, b in ((-5, -5), (5, -5), (-5, 5), (5, 5)): n.at(a, 0, b, n.soil); n.at(a, 1, b, 'flowering_azalea')


def court_trees(n):
    ground(n, n.soil, 5)
    for q in range(-5, 6): n.at(0, 0, q, 'smooth_sandstone'); n.at(q, 0, 0, 'smooth_sandstone')
    for a in (-3, 3):
        for b in (-3, 3):
            for i in range(-1, 2):
                for j in range(-1, 2): n.g.put(C + a + i, 1, Z + b + j, ('blue_orchid', 'white_tulip', 'azure_bluet')[(i + j) % 3]) if (i or j) else None
            n.k.tree(C + a, Z + b, 0, 'cherry', 5, 2)
    n.at(0, 1, 0, 'quartz_block'); n.at(0, 2, 0, 'lantern[hanging=false,waterlogged=false]')


def court_guard(n):
    ground(n, 'smooth_sandstone', 5)
    for c, w in ((-3, WH), (1, BL)):
        for b in (-4, -3, -2, -1):
            for s in (-1, 1): n.at(c + s, 1, b, w); n.at(c + s, 2, b, w)
            n.at(c, 3, b, GD if b == -1 else w); n.at(c, 1, b, AIR if b > -4 else w); n.at(c, 2, b, AIR if b > -4 else w)
        n.at(c, 1, -3, 'blue_carpet'); n.at(c, 1, -2, 'blue_carpet')
    n.at(0, 1, 2, 'target[power=0]'); n.at(0, 2, 2, 'target[power=0]'); [n.at(4, y, -3, n.P['fence']) for y in (1,)]; barrel(n, 4, 1, -1); barrel(n, 4, 1, -2); barrel(n, 4, 2, -2)
    for a in (-4, 4): banner(n, a, 3, 'blue'); n.at(a, 1, 5, 'quartz_block'); n.at(a, 2, 5, 'lantern[hanging=false,waterlogged=false]')
    n.bed(-2, 5, 2, 5, n.fl, 1.0)


# ------------------------------------------------------------------------------------------------ before the fortress
def out_trench(n):
    """A length of trench: two down, planks on its floor, its earth heaped to the south and sandbags on that; a dugout to the north."""
    path = {}
    for a in range(-7, 8): path[a] = -1 if (a + 7) // 5 % 2 == 0 else 1
    cells = set()
    for a in range(-7, 8):
        for b in range(min(path[a], path.get(a - 1, path[a])), max(path[a], path.get(a - 1, path[a])) + 2): cells.add((a, b))
    for a, b in cells:
        n.at(a, -2, b, 'spruce_planks'); n.at(a, -1, b, AIR); n.at(a, 0, b, AIR); n.at(a, 1, b, AIR)
    for a, b in list(cells):
        for da in (-1, 0, 1):
            for db in (-1, 0, 1):
                q = (a + da, b + db)
                if q in cells or abs(q[0]) > 7: continue
                n.at(q[0], -1, q[1], 'packed_mud'); n.at(q[0], 0, q[1], 'coarse_dirt'); n.at(q[0], -2, q[1], 'dirt')
                if db > 0 or q[1] >= path.get(q[0], 0) + 2: n.at(q[0], 1, q[1], 'packed_mud' if q[0] % 4 else SLAB % 'bottom')
    for a in (-3, 4): n.at(a, -1, path[a], 'spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'); n.at(a, -1, path[a] - 1, 'dirt'); n.at(a, 0, path[a] - 1, 'spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'); n.at(a, 0, path[a], AIR); n.at(a, 1, path[a] - 1, AIR); n.at(a, -1, path[a] - 2, 'dirt'); n.at(a, 0, path[a] - 2, 'coarse_dirt'); n.at(a, 1, path[a] - 2, AIR)
    for a in (-6, 0, 6):
        b = path[a] + 3; n.at(a, 1, b + 1, 'iron_bars'); n.at(a - 1, 1, b + 1, 'iron_bars'); n.at(a + 1, 1, b + 1, 'iron_bars')
    n.at(-7, -1, path[-7], BAR) if False else None; barrel(n, 7, -1, path[7]); n.at(-7, -1, path[-7] + 1, 'lantern[hanging=false,waterlogged=false]'); n.at(2, -1, path[2] + 1, 'lantern[hanging=false,waterlogged=false]')


def out_teeth(n):
    """Dragon's teeth in three rows, wire before them."""
    for i, b in enumerate((-3, 0, 3)):
        for a in range(-7 + i % 2 * 2, 8, 4):
            n.at(a, 0, b, 'stone_bricks'); n.at(a, 1, b, 'polished_andesite'); n.at(a, 2, b, 'andesite_wall'); n.at(a + 1, 1, b, 'polished_andesite_slab[type=bottom,waterlogged=false]') if a < 7 else None; n.at(a - 1, 1, b, 'polished_andesite_slab[type=bottom,waterlogged=false]') if a > -7 else None
    for a in range(-7, 8):
        if a % 3 == 0: n.at(a, 1, 5, 'spruce_fence')
        else: n.at(a, 1, 5, 'iron_bars')


def out_pond(n):
    R = n.g.rng
    for a in range(-7, 8):
        for b in range(-6, 7):
            d = (a / 6.6) ** 2 + (b / 5.0) ** 2 + (R.random() - .5) * .12
            if d < .85: n.at(a, 0, b, 'water[level=0]'); n.at(a, -1, b, 'clay' if d < .3 else 'sand'); n.at(a, 1, b, 'lily_pad' if R.random() < .12 else AIR)
            elif d < 1.25: n.at(a, 0, b, 'sand' if R.random() < .5 else GRASS); n.at(a, 1, b, 'sugar_cane') if R.random() < .0 else None
            elif d < 1.9 and R.random() < .4: n.at(a, 0, b, GRASS); n.at(a, 1, b, R.choice(('fern', 'blue_orchid', 'short_grass', 'azure_bluet')))
    n.at(-7, 1, 3, 'mossy_cobblestone'); n.at(7, 1, -2, 'mossy_cobblestone'); n.at(6, 1, -4, 'mossy_cobblestone_slab[type=bottom,waterlogged=false]')


OUTS = (out_trench, out_teeth, out_pond)
YARDS = (yard_camp, yard_shells, yard_drill, yard_stable, yard_smith, yard_tower, yard_magazine, yard_bake, yard_timber, yard_pool, yard_orchard, yard_allot)
COURTS = (court_parterre, court_pool, court_pavilion, court_trees, court_guard)


def yards(P):
    out = []
    for i, f in enumerate(YARDS + COURTS): n = Nook(P, f.__name__, 5, 300 + i); f(n); out.append(n.done())
    for i, f in enumerate(OUTS):
        n = Nook(P, f.__name__, 7, 330 + i); n.g.c.clear(); f(n); out.append(n.done())
    return out


if __name__ == '__main__':
    import subprocess, sys
    import grandlook
    col, out = sys.argv[1:3]; P = dict(grandlook.LAND['folk']); P['dir'] = 'folk'; P.setdefault('dark', False); a = []
    for j, k in enumerate(yards(P)): s = k.save(out); a.append('%s/growth/folk/%s.nbt@%d,0,%d' % (out, k.nm, j % 5 * 13, j // 5 * 14)); print(k.nm, s)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/yards.png', 'se'] + a + ['--fov=45', '--eye=31,58,96', '--at=31,0,27', '--size=1700x1400', '--ground=stone_bricks'])
