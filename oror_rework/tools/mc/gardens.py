"""gardens.py (r114, the user: "もうちょい細かくデザインをよくして なんというかのっぺりしてる"; seen in the game: bare lawns between the houses): three small gardens for each country, eleven across, laid by the villagers in the gaps of their streets.
One comes in from the south, in the middle; there is somewhere to sit, a light, something that grows."""
import importlib
from townkit import *  # noqa: F401,F403
from squares import MOD

Z, R_ = 24, 5
GRASS = 'grass_block[snowy=false]'


def bed(k, ground=GRASS, edge=None, corner=None, gap=1, path='#pave', back=True):
    """The ground, what goes about it, the way in to the middle."""
    g = k.g
    for a in range(-R_, R_ + 1):
        for b in range(-R_, R_ + 1):
            e = max(abs(a), abs(b)) == R_; way = path and abs(a) <= gap and b >= 0; g.set(C + a, 0, Z + b, path if way else ground(a, b) if callable(ground) else ground); k.floors[(C + a, Z + b)] = 0
            if e and edge and not (b == R_ and abs(a) <= gap): g.set(C + a, 1, Z + b, corner if corner and abs(a) == abs(b) else edge)


def plant(k, a, b, n, tall=False):
    g = k.g; x, z = C + a, Z + b
    if not g.empty(x, 1, z): return
    if tall: g.set(x, 1, z, n + '[half=lower]'); g.set(x, 2, z, n + '[half=upper]')
    else: g.set(x, 1, z, n)


def rows(k, a0, b0, a1, b1, names, tall=()):
    for i, b in enumerate(range(b0, b1 + 1)):
        for a in range(a0, a1 + 1): n = names[(i + a) % len(names)]; plant(k, a, b, n, n in tall)


def pool(k, cells, rim, y=0, fluid='water[level=0]', pads=.16):
    g = k.g
    for a, b in cells: g.set(C + a, y, Z + b, fluid); g.set(C + a, y - 1, Z + b, rim) if False else None
    for a, b in cells:
        for da, db in DIRS.values():
            q = (a + da, b + db)
            if q not in cells: g.set(C + q[0], y, Z + q[1], rim)
        if 'water' in fluid and g.rng.random() < pads: g.put(C + a, y + 1, Z + b, 'lily_pad')


def round_(r, a0=0, b0=0): return {(a0 + a, b0 + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if math.hypot(a, b) <= r + .3}


def post(k, a, b, h, s, top=None):
    for y in range(1, h + 1): k.g.set(C + a, y, Z + b, s)
    if top: k.g.set(C + a, h + 1, Z + b, top)


def rock(k, a, b, h, names=('andesite', 'stone', 'mossy_cobblestone')):
    R = k.g.rng
    for y in range(1, h + 1):
        for da, db in ((0, 0), (1, 0), (0, 1), (-1, 0))[:max(1, 4 - y)]: k.g.set(C + a + da, y, Z + b + db, R.choice(names))


# ---------------------------------------------------------------------------------------------------- the west: roses, apples, an arbour
def folk_1(k):
    L = k.leaf('azalea_leaves'); bed(k, edge=L, corner='#trim'); g = k.g
    for s in (-1, 1):
        for t in (-1, 1): g.set(C + s * R_, 2, Z + t * R_, k.leaf('flowering_azalea_leaves')); rows(k, *sorted((s * 2, s * 4)), *(0,) * 0) if False else None
    for b in (-1, 0, 1): [g.set(C + a, 0, Z + b, '#pave') for a in range(-4, 5)]
    [g.set(C, 0, Z + b, '#pave') for b in range(-4, 0)]; [g.set(C + a, 0, Z + b, '#pave') for a in (-1, 1) for b in range(-4, 0)]
    for a0, a1 in ((-4, -2), (2, 4)):
        rows(k, a0, -4, a1, -2, ('rose_bush', 'allium', 'white_tulip'), ('rose_bush',)); rows(k, a0, 2, a1, 4, ('pink_tulip', 'azure_bluet', 'peony'), ('peony',))
    g.set(C, 1, Z, '#trim'); g.set(C, 2, Z, '#trim|wl'); g.set(C, 3, Z, '#trim|sb|bottom'); g.set(C, 4, Z, 'potted_flowering_azalea_bush') if False else None
    k.bench(C - 1, Z - 4, 'south', 3) if False else None; k.bench(C - 4, Z, 'east', 1); k.bench(C + 4, Z, 'west', 1); k.lamp(C - 2, Z + 1, 0, 2) if False else None; g.set(C, 3, Z, '#trim'); g.set(C, 4, Z, lantern())


def folk_2(k):
    bed(k, edge=k.P['fence'], corner=k.log(), path='dirt_path'); g = k.g
    for a, b in ((-3, -3), (3, -3), (-3, 2), (3, 2)): k.tree(C + a, Z + b, 0, 'oak', 4, 2)
    for a in (-1, 0, 1): g.set(C + a, 1, Z - 4, 'beehive[facing=south,honey_level=3]' if a else k.log('x'))
    g.set(C - 1, 1, Z - 1, 'hay_block[axis=x]'); g.set(C + 1, 1, Z - 2, 'composter[level=5]'); k.bench(C + 3, Z + 4, 'north', 1)
    for a, b in ((-4, 0), (4, -1), (-2, 4), (2, -2), (0, -2), (-4, 4), (4, 4)): plant(k, a, b, 'oxeye_daisy')
    for s in (-1, 1): g.set(C + s * 2, 1, Z + 5, k.log()); g.set(C + s * 2, 2, Z + 5, lantern())


def folk_3(k):
    bed(k, edge='#trim|sb|bottom', corner='#trim'); g = k.g; pool(k, round_(1, 3, -2) | {(3, 0), (2, 0)}, '#base')
    for b in (-4, -1, 2):
        for s in (-1, 1): post(k, s * 2, b, 3, k.P['fence']) if (s * 2, b) != (2, -1) else post(k, 2, -1, 3, k.P['fence'])
    for b in range(-4, 3):
        for a in range(-2, 3): g.set(C + a, 4, Z + b, k.log('x') if b in (-4, -1, 2) else k.leaf('flowering_azalea_leaves') if (a + b) % 2 else k.leaf('azalea_leaves')) if abs(a) < 3 else None
    for a in (-1, 0, 1): [g.set(C + a, 0, Z + b, '#pave') for b in range(-4, 0)]
    k.bench(C - 1, Z - 4, 'south', 3); g.set(C, 3, Z - 1, lantern('lantern', True)); rows(k, -4, -4, -3, 4, ('lilac', 'cornflower', 'lily_of_the_valley'), ('lilac',)); rows(k, 3, 2, 4, 4, ('orange_tulip', 'azure_bluet'))


# ---------------------------------------------------------------------------------------------------- the isles: raked gravel, a pond, bamboo
def folk_wa_1(k):
    f = lambda a, b: 'light_gray_concrete_powder' if b % 2 else 'gravel'; bed(k, f, k.P['fence'], k.log(), 1, None); g = k.g
    for a, b, r in ((-2, -2, 1), (3, 0, 1)):
        for (x, z) in round_(r + 1, a, b): g.set(C + x, 0, Z + z, 'gravel')
        for (x, z) in round_(r, a, b): g.set(C + x, 0, Z + z, 'moss_block')
    rock(k, -2, -2, 3, ('stone', 'andesite')); rock(k, 3, 0, 2, ('stone', 'andesite')); k.tree(C + 2, Z - 3, 0, 'pine', 5, 3)
    for b in range(2, 6): g.set(C, 0, Z + b, 'smooth_stone') if b % 2 == 0 or b == 5 else None
    for a, y, s in ((-3, 1, 'polished_andesite'), (-3, 2, 'andesite_wall'), (-3, 3, lantern()), (-3, 4, 'stone_brick_slab[type=bottom,waterlogged=false]')): g.set(C + a, y, Z + 3, s)
    k.bench(C + 2, Z + 4, 'north', 2)


def folk_wa_2(k):
    bed(k, 'moss_block', None, None, 1, None); g = k.g; W = round_(2, -1, -1) | round_(2, 2, 0) | {(0, 1)}; pool(k, W, 'andesite')
    for a in range(-3, 4): g.set(C + a, 1, Z, 'spruce_slab[type=bottom,waterlogged=false]' if abs(a) == 3 else 'spruce_slab[type=top,waterlogged=false]')
    for a in (-2, 0, 2): g.put(C + a, 2, Z - 1, 'mangrove_fence') if False else None
    k.tree(C - 4, Z - 4, 0, 'cherry', 4, 3); rock(k, 4, -3, 2, ('stone', 'andesite')); rock(k, -4, 3, 1, ('andesite',)); [g.set(C + a, 0, Z + b, 'smooth_stone') for a, b in ((0, 5), (0, 3), (-2, 4), (4, 1), (4, 4))]
    for y, s in ((1, 'polished_andesite'), (2, 'andesite_wall'), (3, lantern())): g.set(C + 3, y, Z + 4, s)
    k.bench(C - 3, Z + 5, 'north', 2) if False else None; rows(k, -5, 4, -3, 5, ('fern', 'azalea'))


def folk_wa_3(k):
    way = {(0, 5), (0, 4), (0, 3), (1, 3), (1, 2), (1, 1), (0, 1), (0, 0), (-1, 0), (-1, -1), (-1, -2), (0, -2), (0, -3), (1, 4), (1, 5), (-1, 5), (-1, 1), (0, -4), (1, -3), (1, -4)}
    bed(k, lambda a, b: '#pave' if (a, b) in way else 'podzol[snowy=false]' if (a * 3 + b) % 4 else 'moss_block', None, None, 1, None); g = k.g; R = g.rng
    for a in range(-5, 6):
        for b in range(-5, 5):
            if (a, b) in way or any((a + i, b + j) in way for i in (-1, 0, 1) for j in (-1, 0, 1)) and (a + b) % 2 or (a * 2 + b * 3) % 5 > 2: continue
            h = R.randint(5, 9)
            for y in range(1, h + 1): g.set(C + a, y, Z + b, 'bamboo[age=1,leaves=%s,stage=0]' % ('large' if y >= h - 1 else 'small' if y == h - 2 else 'none'))
    k.bench(C, Z - 4, 'south', 2)
    for a, b in ((2, 4), (-2, -3)): [g.set(C + a, y, Z + b, s) for y, s in ((1, 'polished_andesite'), (2, 'andesite_wall'), (3, lantern()))]


# ---------------------------------------------------------------------------------------------------- the court: a stream that winds for the feast of cups, an island with its bow of a bridge, a trellis of wisteria
def folk_heian_1(k):
    import heiankit as HK
    bed(k, 'moss_block', None, None, 1, None); g = k.g
    for a in range(-5, 6):
        c = round(2.4 * math.sin(a * .75)); g.set(C + a, 0, Z + c, 'water[level=0]')
        n = round(2.4 * math.sin((a + 1) * .75))
        for b in range(min(c, n), max(c, n) + 1): g.set(C + a, 0, Z + b, 'water[level=0]') if a < 5 else None
    for a in range(-5, 6):
        for b in range(-5, 6):
            if 'water' in g.get(C + a, 0, Z + b): continue
            near = any('water' in (g.get(C + a + i, 0, Z + b + j) or '') for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near and (a * 3 + b) % 4 == 0: g.set(C + a, 1, Z + b, ('andesite_slab[type=bottom,waterlogged=false]', 'stone_slab[type=bottom,waterlogged=false]')[(a + b) % 2])
            elif not near and (a * 5 + b * 3) % 6 == 0: g.set(C + a, 1, Z + b, ('fern', 'azalea', 'lily_of_the_valley', 'bush' if False else 'fern')[(a + b) % 4])
    for b in range(3, 6): g.set(C, 0, Z + b, 'smooth_stone'); g.set(C, 1, Z + b, AIR)
    HK.lantern_(k, C - 4, Z + 4); k.tree(C + 3, Z - 3, 0, 'pine', 4, 2)


def folk_heian_2(k):
    import heiankit as HK
    bed(k, 'gravel', None, None, 1, None); g = k.g; W = round_(4, 0, -1); pool(k, W, 'mossy_cobblestone', pads=.1)
    for q in round_(1, 1, -2): g.set(C + q[0], 0, Z + q[1], 'moss_block'); g.set(C + q[0], 1, Z + q[1], AIR)
    k.tree(C + 1, Z - 2, 0, 'cherry', 4, 2)
    for b in range(-1, 5): h = 1 if b in (1, 2, 3) else 0; [g.set(C - 1 + q, h, Z + b, 'acacia_planks') for q in (0, 1)]; [g.set(C - 1 + q, h + 1, Z + b, AIR) for q in (0, 1)]
    for s in (-2, 1): [g.set(C + s, 1 + (b in (1, 2, 3)), Z + b, 'acacia_fence') for b in (1, 2, 3)]; [g.set(C + s, 1, Z + b, 'acacia_planks') for b in (1, 2, 3)]
    HK.lantern_(k, C + 4, Z + 4); g.set(C - 4, 1, Z + 4, 'azalea')


def folk_heian_3(k):
    import heiankit as HK
    bed(k, 'moss_block', None, None, 1, 'gravel'); g = k.g; L = k.log()
    for a in (-4, 0, 4):
        for b in (-4, 1): [g.set(C + a, v, Z + b, L) for v in (1, 2, 3)]
    for a in range(-5, 6):
        for b in range(-5, 3):
            if b in (-4, 1) or a in (-4, 0, 4): g.set(C + a, 4, Z + b, k.log('x') if b in (-4, 1) else k.log('z'))
            elif (a + b) % 2: g.set(C + a, 4, Z + b, k.leaf('flowering_azalea_leaves')); g.set(C + a, 3, Z + b, k.leaf('flowering_azalea_leaves')) if (a * 3 + b) % 4 == 0 else None
    k.bench(C - 3, Z - 3, 'south', 2); k.bench(C + 2, Z - 3, 'south', 2); HK.lantern_(k, C - 3, Z + 4); HK.lantern_(k, C + 3, Z + 4)


# ---------------------------------------------------------------------------------------------------- the middle kingdom: a rock in a pond behind a moon gate, peonies, a stone table
def folk_kara_1(k):
    bed(k, '#pave', None, None, 1); g = k.g; pool(k, round_(3, 0, -1) - {(0, -1), (1, -1), (0, -2)}, '#quartz', pads=.3)
    for a, b, h in ((0, -1, 5), (1, -1, 3), (0, -2, 4)):
        for y in range(0, h + 1): g.set(C + a, y, Z + b, ('calcite', 'tuff', 'diorite')[(y + a) % 3] if y != 2 or a else 'calcite')
    for a in range(-5, 6):
        for y in range(1, 5):
            if not (abs(a) <= 1 and y <= 3): g.set(C + a, y, Z + 5, '#base' if y == 1 else '#wall')
        g.set(C + a, 5, Z + 5, '#roof|sb|bottom')
    for s in (-1, 1): g.set(C + s, 3, Z + 5, '#wall'); k.tree(C + s * 4, Z + 2, 0, 'cherry', 3, 2) if s > 0 else [plant(k, -4 + i, 3, 'azalea') for i in (0, 1)]
    for b in range(-4, 4): g.set(C - 5, 1, Z + b, '#quartz|sb|bottom') if b % 2 else None
    k.lamp(C + 5, Z - 4, 0, 2)


def folk_kara_2(k):
    bed(k, '#pave', None, None, 1); g = k.g; Q = Mat('quartz')
    for r, y in ((4, 1), (2, 2)):
        for a in range(-r, r + 1):
            for b in range(-r - 1, r):
                e = max(abs(a), abs(b + .5) + .5) >= r; g.set(C + a, y, Z + b, Q.b if e else GRASS)
                if not e and y == 1 and False: pass
    for a in range(-3, 4):
        for b in range(-4, 3):
            if max(abs(a), abs(b + .5) + .5) > 2 and g.get(C + a, 1, Z + b) and 'grass' in g.get(C + a, 1, Z + b): g.set(C + a, 2, Z + b, 'peony[half=lower]'); g.set(C + a, 3, Z + b, 'peony[half=upper]')
    k.tree(C, Z - 1, 2, 'cherry', 4, 3)
    for s in (-1, 1): k.bench(C + s * 5 - (0 if s < 0 else 0), Z, 'west' if s > 0 else 'east', 1); k.lamp(C + s * 4, Z + 5, 0, 2)


def folk_kara_3(k):
    bed(k, '#pave', None, None, 1); g = k.g; R = g.rng
    for a in range(-5, 6):
        for b in range(-5, 6):
            if max(abs(a), abs(b)) == 5 and b < 4 or abs(a) >= 4 and b < 0:
                g.set(C + a, 0, Z + b, 'moss_block')
                if (a + b) % 2 == 0:
                    h = R.randint(4, 7); [g.set(C + a, y, Z + b, 'bamboo[age=1,leaves=%s,stage=0]' % ('large' if y >= h - 1 else 'none')) for y in range(1, h + 1)]
    g.set(C, 1, Z - 1, '#quartz'); g.set(C, 2, Z - 1, 'smooth_stone_slab[type=bottom,waterlogged=false]')
    for a, b in ((-2, -1), (2, -1), (0, -3), (0, 1)): g.set(C + a, 1, Z + b, 'chiseled_quartz_block')
    k.lamp(C + 4, Z + 3, 0, 2); rock(k, -3, 3, 3, ('calcite', 'tuff'))


# ---------------------------------------------------------------------------------------------------- the sands: four waters, date palms, jars in the shade
def folk_sand_1(k):
    bed(k, '#pave', '#trim|sb|bottom', '#trim', 1); g = k.g; W = {(0, b) for b in range(-4, 4)} | {(a, 0) for a in range(-4, 5)}; pool(k, W | round_(1), '#trim', pads=.05)
    for s in (-1, 1):
        for t in (-1, 1):
            for a in range(2, 5):
                for b in range(2, 5): g.set(C + s * a, 0, Z + t * b, GRASS)
            k.tree(C + s * 3, Z + t * 3, 0, 'palm', 6, 2); rows(k, *sorted((s * 2, s * 4)), *sorted((t * 2, t * 4)), ('blue_orchid', 'white_tulip', 'fern'))
    g.set(C, 0, Z, '#trim'); g.set(C, 1, Z, '#tile'); g.set(C, 2, Z, '#trim|sb|bottom')


def folk_sand_2(k):
    bed(k, '#pave', None, None, 1); g = k.g; k.tree(C - 4, Z - 3, 0, 'palm', 7, 3); k.tree(C + 4, Z + 2, 0, 'palm', 6, 3); k.tree(C - 4, Z + 4, 0, 'palm', 5, 2)
    for a in (-2, 2):
        for b in (-3, 1): post(k, a, b, 3, k.P['fence'])
    for a in range(-3, 4):
        for b in range(-4, 3): g.set(C + a, 4, Z + b, 'white_wool' if (a + 9) % 2 else 'cyan_wool')
    for a in range(-1, 2):
        for b in range(-2, 1): g.set(C + a, 1, Z + b, 'red_carpet' if (a + b) % 2 else 'orange_carpet')
    for a, b in ((4, -4), (3, -4), (4, -3)): g.set(C + a, 1, Z + b, 'decorated_pot[cracked=false,facing=north,waterlogged=false]')
    g.set(C, 3, Z - 1, lantern('lantern', True))


def folk_sand_3(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for a0 in (-5, 2):
        for b0 in (-5, 0):
            for a in range(4):
                for b in range(4): e = a in (0, 3) or b in (0, 3); g.set(C + a0 + a, 1, Z + b0 + b, '#base' if e else GRASS)
            for a in (1, 2): [g.set(C + a0 + a, 2, Z + b0 + b, n) for b, n in ((1, 'allium' if a0 < 0 else 'orange_tulip'), (2, 'fern' if b0 else 'cornflower'))]
    pool(k, {(0, b) for b in range(-4, -1)}, '#trim', pads=0); g.set(C, 1, Z - 5, '#trim'); g.set(C, 2, Z - 5, '#trim|sb|bottom'); k.lamp(C - 1, Z - 0, 0, 2) if False else k.lamp(C + 5, Z + 5, 0, 2)


# ---------------------------------------------------------------------------------------------------- the red earth: cactuses and jars, an acacia to sit under, dyers' poles
def folk_terra_1(k):
    bed(k, lambda a, b: 'red_sandstone' if max(abs(a), abs(b)) == 5 else 'red_sand', None, None, 1); g = k.g
    for a in range(-5, 6):
        for b in range(-5, 6):
            if max(abs(a), abs(b)) == 5 and not (b == 5 and abs(a) < 2): g.set(C + a, 1, Z + b, '#base|sb|bottom')
    for a, b, h in ((-3, -3, 4), (3, -3, 3), (-3, 1, 3), (3, 1, 5), (0, -3, 2)): post(k, a, b, h, 'cactus[age=0]')
    for a, b in ((-1, -2), (2, -1), (-2, 3), (3, 3), (-4, -1), (1, -4)): plant(k, a, b, 'dead_bush')
    for a, b in ((0, -1), (-4, 3)): g.set(C + a, 1, Z + b, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')


def folk_terra_2(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for q in round_(2, 0, -1): g.set(C + q[0], 0, Z + q[1], GRASS)
    k.tree(C, Z - 1, 0, 'acacia', 6, 4)
    for f, (dx, dz) in DIRS.items():
        for q in (-1, 0, 1): g.set(C + dx * 3 + (q if dz else 0), 1, Z - 1 + dz * 3 + (q if dx else 0), 'mud_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % OPP[f])
    for a, b in ((-4, 4), (-5, 4), (-4, 3)): g.set(C + a, 1, Z + b, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    g.set(C + 4, 1, Z + 4, '#base'); g.set(C + 4, 2, Z + 4, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def folk_terra_3(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for i, (b, cols) in enumerate(((-4, ('orange', 'yellow')), (-1, ('red', 'white')), (2, ('cyan', 'orange')))):
        for s in (-1, 1): [post(k, s * a, b, 3, k.P['fence']) for a in (2, 5)]
        for s in (-1, 1): [g.set(C + s * a, 4, Z + b, k.log('x')) for a in range(2, 6)]; [g.set(C + s * a, y, Z + b, cols[s > 0] + '_wool') for a in (3, 4) for y in (2, 3)]
    for s, c in ((-1, 'water_cauldron[level=3]'), (1, 'water_cauldron[level=2]')): g.set(C + s * 4, 1, Z + 4, c)
    g.set(C - 3, 1, Z + 4, 'orange_wool'); g.set(C + 3, 1, Z + 4, 'hay_block[axis=x]')


# ---------------------------------------------------------------------------------------------------- the north: firs with lights, a frozen pond, a wood yard
def folk_snow_1(k):
    bed(k, 'snow_block', k.P['fence'], k.log(), 1); g = k.g
    for a, b, h in ((-3, -3, 8), (3, -3, 7), (0, -3, 5), (-4, 1, 5), (4, 1, 6)): k.tree(C + a, Z + b, 0, 'spruce', h, 2)
    for a, b in ((-2, 1), (2, 1)): k.lamp(C + a, Z + b, 0, 2)
    k.bench(C - 1, Z - 1, 'south', 3)


def folk_snow_2(k):
    bed(k, 'snow_block', None, None, 1); g = k.g; W = round_(3, 0, -1); pool(k, W, '#base', fluid='packed_ice', pads=0)
    for b in range(1, 4): [g.set(C + a, 1 if b < 3 else 0, Z + b - 1, 'spruce_slab[type=bottom,waterlogged=false]') if b < 3 else None for a in (-1, 0, 1)]
    k.tree(C - 4, Z - 4, 0, 'spruce', 7, 2); k.tree(C + 4, Z - 4, 0, 'spruce', 6, 2); k.lamp(C + 3, Z + 4, 0, 2); k.bench(C - 4, Z + 4, 'north', 2)
    for a, b, h in ((-5, 0, 1), (5, 0, 2), (4, -1, 1)): rock(k, a, b, 1, ('stone', 'andesite')) if abs(a) < 5 else g.set(C + a, 1, Z + b, 'snow[layers=3]')


def folk_snow_3(k):
    bed(k, 'snow_block', None, None, 1); g = k.g; k.woodpile(C - 5, Z - 4, 5, 'x', 3); k.woodpile(C - 5, Z - 5, 5, 'x', 2); k.woodpile(C + 3, Z - 2, 3, 'x', 2)
    for a in (1, 5):
        for b in (-5, -3): post(k, a, b, 3, k.P['fence'])
    for a in range(0, 6):
        for b in range(-5, -1): g.set(C + a, 4, Z + b, 'spruce_slab[type=bottom,waterlogged=false]')
    g.set(C - 3, 1, Z, k.log()); g.set(C - 3, 2, Z, 'stone_button[face=floor,facing=north,powered=false]'); g.set(C - 2, 1, Z + 1, k.log('x')); k.tree(C - 4, Z + 3, 0, 'spruce', 6, 2); k.barrels(C + 4, Z + 3); k.lamp(C + 2, Z + 1, 0, 2)


# ---------------------------------------------------------------------------------------------------- the jungle: lotus, a house for the spirits, orchids under bamboo
def folk_jungle_1(k):
    bed(k, 'moss_block', None, None, 1); g = k.g; W = {(a, b) for a in range(-4, 5) for b in range(-4, 2) if abs(a) > 1 or b < -1}; pool(k, W, '#base', pads=.35)
    [g.set(C + a, 0, Z + b, '#pave') for a in (-1, 0, 1) for b in range(-1, 2)]; g.set(C, 1, Z - 1, '#trim'); g.set(C, 2, Z - 1, '#trim|wl'); g.set(C, 3, Z - 1, 'gold_block'); g.set(C, 4, Z - 1, lantern())
    for s in (-1, 1): k.tree(C + s * 4, Z + 4, 0, 'palm', 5, 2); plant(k, s * 3, 3, 'fern'); plant(k, s * 5, 3, 'azalea')


def folk_jungle_2(k):
    bed(k, 'moss_block', None, None, 1); g = k.g; post(k, 0, -2, 2, '#base'); 
    for a in (-1, 0, 1):
        for b in (-3, -2, -1): g.set(C + a, 3, Z + b, '#trim|sb|bottom'); g.set(C + a, 5, Z + b, '#roof|st|%s|bottom' % ('east' if a < 0 else 'west') if a else '#roof')
    for a in (-1, 1): [g.set(C + a, 4, Z + b, k.P['fence']) for b in (-3, -1)]
    g.set(C, 4, Z - 2, 'gold_block'); g.set(C, 6, Z - 2, '#ridge|sb|bottom'); g.set(C, 4, Z - 1, 'candle[candles=3,lit=true,waterlogged=false]')
    for a, b, h in ((-4, -3, 6), (4, -4, 7), (-4, 3, 5), (4, 2, 6)): k.tree(C + a, Z + b, 0, 'palm', h, 3)
    for a, b in ((-2, 1), (2, 0), (3, -1), (-3, -1), (2, 4), (-2, 4)): plant(k, a, b, 'blue_orchid')


def folk_jungle_3(k):
    bed(k, GRASS, None, None, 1); g = k.g
    for b in (-4, -1, 2):
        for s in (-1, 1):
            for a in (2, 5): post(k, s * a, b, 3, k.P['fence'])
            for a in range(2, 6): g.set(C + s * a, 4, Z + b, 'bamboo_block[axis=x]')
    for s in (-1, 1): [g.set(C + s * a, 4, Z + b, k.leaf('jungle_leaves')) for a in range(2, 6) for b in (-3, -2, 0, 1) if (a + b) % 2]
    for a0, a1 in ((-5, -2), (2, 5)): rows(k, a0, -3, a1, -2, ('blue_orchid', 'fern', 'allium')); rows(k, a0, 0, a1, 1, ('pink_tulip', 'blue_orchid')); rows(k, a0, 3, a1, 4, ('fern', 'azalea'))
    for a in (-1, 0, 1): [g.set(C + a, 0, Z + b, '#pave') for b in range(-4, 0)]
    k.bench(C - 1, Z - 4, 'south', 3); k.lamp(C, Z - 5, 0, 3)


# ---------------------------------------------------------------------------------------------------- the dark: a tree of crystal, graves, mushrooms by candlelight
def dark_1(k):
    bed(k, 'podzol[snowy=false]', '#trim|wl', '#trim', 1); g = k.g; k.tree(C, Z - 2, 0, 'dead', 7, 4)
    for a, b, h in ((-2, -3, 3), (2, -1, 2), (3, -3, 4)): post(k, a, b, h, 'amethyst_block', 'amethyst_cluster[facing=up,waterlogged=false]')
    for a, b in ((-4, 1), (4, 2), (-3, -1), (-4, -4), (2, 3)): plant(k, a, b, 'brown_mushroom')
    for s in (-1, 1): g.set(C + s * 2, 1, Z + 5, '#trim'); g.set(C + s * 2, 2, Z + 5, lantern('soul_lantern'))


def dark_2(k):
    bed(k, 'podzol[snowy=false]', 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]', '#trim', 1); g = k.g
    for a in (-4, -2, 2, 4):
        for b in (-3, 0, 3) if abs(a) > 1 else (): g.set(C + a, 1, Z + b, '#trim'); g.set(C + a, 2, Z + b, '#trim|sb|bottom') if (a + b) % 4 else None; g.set(C + a, 0, Z + b + 1, 'coarse_dirt'); plant(k, a, b + 1, 'red_mushroom' if (a * b) % 3 == 0 else 'candle[candles=2,lit=true,waterlogged=false]') if b < 3 else None
    for y in range(1, 5): g.set(C, y, Z - 4, '#trim')
    g.set(C - 1, 3, Z - 4, '#trim|st|east|top'); g.set(C + 1, 3, Z - 4, '#trim|st|west|top'); [g.set(C + a, 0, Z + b, '#pave') for a in (-1, 0, 1) for b in range(-3, 0)]


def dark_3(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for s in (-1, 1):
        for a in range(2, 6):
            for b in range(-5, 5): e = a in (2, 5) or b in (-5, 4); g.set(C + s * a, 1, Z + b, '#base' if e else 'mycelium[snowy=false]')
        for a in (3, 4): [g.set(C + s * a, 2, Z + b, ('red_mushroom', 'brown_mushroom', 'purple_candle[candles=3,lit=true,waterlogged=false]')[(a + b) % 3]) for b in range(-4, 4)]
    post(k, 0, -4, 3, '#trim|wl', lantern('soul_lantern')); g.set(C, 1, Z - 4, '#trim')


# ---------------------------------------------------------------------------------------------------- the ashes: a red fungus bed, a bowl of embers, basalt
def dark_ash_1(k):
    bed(k, 'crimson_nylium', '#trim|wl', '#trim', 1); g = k.g
    for a, b, h in ((-3, -3, 5), (3, -2, 6)):
        post(k, a, b, h, 'crimson_stem[axis=y]')
        for da in range(-2, 3):
            for db in range(-2, 3):
                if abs(da) + abs(db) < 4: g.put(C + a + da, h + 1, Z + b + db, 'nether_wart_block'); g.put(C + a + da, h, Z + b + db, 'nether_wart_block') if max(abs(da), abs(db)) == 2 else None
        g.set(C + a + 1, h, Z + b, 'shroomlight'); g.put(C + a, h + 2, Z + b, 'nether_wart_block')
    for a in range(-4, 5):
        for b in range(-4, 5):
            if (a * 3 + b * 5) % 7 in (0, 3) and not (abs(a) <= 1 and b >= 0): plant(k, a, b, 'crimson_roots' if (a + b) % 3 else 'crimson_fungus')


def dark_ash_2(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for q in round_(2, 0, -1): g.set(C + q[0], 1, Z + q[1], '#fire' if q in round_(1, 0, -1) else '#base')
    g.set(C, 2, Z - 1, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for a, b, h in ((-4, -4, 4), (4, -4, 5), (-4, 2, 3), (4, 2, 4), (-3, -4, 2), (4, -3, 3), (4, 3, 2)): post(k, a, b, h, 'basalt[axis=y]')
    for f, x, z in (('east', C - 4, Z - 1), ('west', C + 4, Z - 1)): k.bench(x, z, f, 1)


def dark_ash_3(k):
    bed(k, 'soul_soil', None, None, 1); g = k.g
    for b in (-4, -1, 2):
        for s in (-1, 1): post(k, s * 3, b, 3, 'polished_basalt[axis=y]'); g.set(C + s * 2, 4, Z + b, 'polished_basalt[axis=x]'); g.set(C + s * 1, 5, Z + b, 'polished_basalt[axis=x]')
        g.set(C, 5, Z + b, 'polished_basalt[axis=x]'); g.set(C, 4, Z + b, lantern('lantern', True))
    for a in (-1, 0, 1): [g.set(C + a, 0, Z + b, '#pave') for b in range(-4, 0)]
    for s in (-1, 1): [plant(k, s * a, b, 'warped_roots' if (a + b) % 2 else 'nether_sprouts') for a in (4, 5) for b in range(-4, 5) if (a * b) % 3]
    k.bench(C - 1, Z - 4, 'south', 3)


# ---------------------------------------------------------------------------------------------------- the ice: crystals, a mirror, white firs
def dark_ice_1(k):
    bed(k, 'snow_block', None, None, 1); g = k.g
    for a, b, h in ((-3, -3, 6), (-2, -4, 4), (-4, -2, 3), (3, -3, 7), (4, -3, 4), (3, -4, 3), (0, -4, 4), (-4, 2, 3), (4, 2, 4), (4, 3, 2)): post(k, a, b, h, '#crys')
    for a, b in ((-3, -2), (3, -2)): g.set(C + a, 1, Z + b, 'sea_lantern')
    k.bench(C - 1, Z - 2, 'south', 3)


def dark_ice_2(k):
    bed(k, 'snow_block', None, None, 1); g = k.g; pool(k, round_(3, 0, -1), '#trim', fluid='blue_ice', pads=0)
    for q in range(8): an = q * math.pi / 4 + .4; a, b = round(math.cos(an) * 4.6), round(math.sin(an) * 4.6 - 1); (post(k, a, b, 2 + q % 3, '#crys') if not (abs(a) <= 1 and b > 0) and abs(b) <= 5 else None)
    k.lamp(C + 3, Z + 5, 0, 2)


def dark_ice_3(k):
    bed(k, 'snow_block', k.P['fence'], k.log(), 1); g = k.g
    for a, b, h in ((-3, -3, 8), (3, -3, 6), (-4, 1, 5), (4, 1, 7), (0, -4, 5)): k.tree(C + a, Z + b, 0, 'spruce', h, 2)
    k.lamp(C + 2, Z + 1, 0, 2); k.bench(C - 1, Z - 1, 'south', 3)


EXTRA = {}                                                               # what culture.py adds: three places more


def gardens(P, which=(1, 2, 3, 4, 5, 6)):
    import culture  # noqa: F401
    out = []
    for i in which:
        k = importlib.import_module(MOD[P['dir']]).H('garden_%d' % i, P, 20 + i); n = '%s_%d' % (P['dir'], i); (globals().get(n) or EXTRA[n])(k); g = k.g
        for q in [q for q in g.c if max(abs(q[0] - C), abs(q[2] - Z)) > R_]: g.c.pop(q)                        # (what hangs over its edge is a neighbour's)
        k.work = ''; k.paint(); k.turn_corners(); connect(g); k.done = True
        if not k.dark: k.lit()
        k.start = (C, 1, Z + R_); out.append(k)
    return out
