"""squares.py (r114): the middle of each country's towns, thirteen across: something high that the avenues lead to, places to sit, lamps, a stall or two; for the villagers the bell. Laid with townkit.py like the houses."""
import importlib
from townkit import *  # noqa: F401,F403

MOD = {'folk': 'town_west', 'folk_wa': 'town_wa', 'folk_heian': 'town_heian', 'folk_kara': 'town_kara', 'folk_sand': 'town_sand', 'folk_terra': 'town_terra', 'folk_snow': 'town_snow', 'folk_jungle': 'town_jungle', 'dark': 'town_dark', 'dark_ash': 'town_ash', 'dark_ice': 'town_ice'}
Z = 24
BELL = 'bell[attachment=%s,facing=north,powered=false]'


def disc(k, r, y, s, edge=None, cx=C, cz=Z, kind='round', r0=-1):
    D = metric(kind)
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = D(x - cx, z - cz)
            if r0 < d <= r + .3: k.g.set(x, y, z, edge if edge and d > r - .7 else s); k.floors.setdefault((x, z), 0)


def seats(k, r, st=None):
    """Benches to the four diagonals, turned to the middle; the avenues stay open."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            for a, b, f in ((r, r - 1, 'west' if sx > 0 else 'east'), (r, r - 2, 'west' if sx > 0 else 'east')): k.g.put(C + sx * a, 1, Z + sz * b, k.wst(OPP[f], w=st))


def lamps(k, at, h=3):
    for x, z in at: k.lamp(C + x, Z + z, 0, h)


CORN = [(-5, -5), (5, -5), (-5, 5), (5, 5)]


def folk(k):
    g, T = k.g, Mat('trim'); disc(k, 6, 0, '#pave', '#trim'); disc(k, 3, 1, 'water[level=0]', '#base', kind='oct'); disc(k, 3, 0, '#base', kind='oct')          # a fountain in two bowls, a gilded knight on its column
    for y in range(1, 4): g.set(C, y, Z, T.b)
    for f, (dx, dz) in DIRS.items(): g.set(C + dx, 1, Z + dz, T.b); g.set(C + dx, 3, Z + dz, T.up(OPP[f])); g.set(C + dx, 4, Z + dz, 'smooth_stone_slab[type=bottom,waterlogged=true]' if False else T.sb())
    g.set(C, 4, Z, 'water[level=0]' if False else T.b); [g.set(C, y, Z, T.wl if y < 7 else T.b) for y in (5, 6, 7)]; g.set(C, 8, Z, 'gold_block'); g.set(C, 9, Z, 'gold_block'); g.set(C, 10, Z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for a, b in ((5, 0), (-5, 0)): pass
    seats(k, 5); lamps(k, [(-4, -6 + 1), (4, 5)]) if False else None
    for x, z in ((-5, -4), (5, 4)): k.stall(C + x - (0 if x < 0 else 2), Z + z - 1, 2) if False else None
    for sx, sz in ((-1, -1), (1, 1)): g.set(C + sx * 4, 1, Z + sz * 4, T.b); g.set(C + sx * 4, 2, Z + sz * 4, k.leaf('flowering_azalea_leaves')); 
    lamps(k, [(-4, 4)]); g.set(C + 4, 1, Z - 4, T.b); g.set(C + 4, 2, Z - 4, BELL % 'floor')


def folk_wa(k):
    g = k.g; disc(k, 6, 0, '#pave', '#quoin', kind='sq'); disc(k, 2, 0, 'moss_block', cx=C - 3, cz=Z - 3); L = k.log()                # where two streets cross: the fire-watch's ladder tower with its bell, the board with the lord's orders under its roof, a well, a cherry
    disc(k, 1, 1, 'moss_block', cx=C - 3, cz=Z - 3); k.tree(C - 3, Z - 3, 1, 'cherry', 5, 3)
    for v in range(-6, 7): g.set(C, 0, Z + v, '#quoin'); g.set(C + v, 0, Z, '#quoin')
    x0, z0 = C + 2, Z - 5                                               # the tower
    for x in (x0, x0 + 3):
        for z in (z0, z0 + 3): g.set(x, 0, z, '#base'); [g.set(x, y, z, L) for y in range(1, 11)]
    for y in (3, 6): [g.set(x0 + a, y, z0 + b, k.log('x') if b in (0, 3) else k.log('z')) for a in range(4) for b in range(4) if (a in (0, 3)) != (b in (0, 3))]
    for a in range(-1, 5):
        for b in range(-1, 5):
            e = a in (-1, 4) or b in (-1, 4); g.set(x0 + a, 8, z0 + b, '#boards'); g.set(x0 + a, 9, z0 + b, k.P['fence']) if e else None
            d = min(a + 1, 4 - a, b + 1, 4 - b); f = 'east' if a + 1 == d else 'west' if 4 - a == d else 'south' if b + 1 == d else 'north'; g.set(x0 + a, 11 + d, z0 + b, '#roof|st|%s|bottom' % f if d < 2 else '#roof')
    for y in range(1, 9): g.set(x0 + 1, y, z0 + 3, k.log() if False else 'ladder[facing=south,waterlogged=false]'); g.set(x0 + 1, y, z0 + 2, '#boards')
    g.set(x0 + 1, 9, z0 + 3, AIR); g.set(x0 + 2, 11, z0 + 1, k.log('x')); g.set(x0 + 2, 10, z0 + 1, BELL % 'ceiling'); g.set(x0 + 2, 1, z0 + 4, 'polished_andesite'); g.set(x0 + 2, 2, z0 + 4, BELL % 'floor')
    for a in (-5, -4, -3, -2): g.set(C + a, 0, Z + 3, '#base'); g.set(C + a, 1, Z + 3, '#base'); [g.set(C + a, y, Z + 3, '#boards' if a in (-4, -3) else L) for y in (2, 3)]; [g.set(C + a, 4, Z + 3 + b, '#roof|st|%s|bottom' % ('south' if b < 0 else 'north') if b else k.log('x')) for b in (-1, 0, 1)]; g.set(C + a, 5, Z + 3, '#roof|sb|bottom')       # the board
    for a in (-4, -3): g.set(C + a, 3, Z + 4, 'white_wall_banner[facing=south]', {'id': 'minecraft:banner'})
    for a in (-1, 0, 1):                                                # the well
        for b in (-1, 0, 1): c = a == b == 0; g.set(C + 4 + a, 0, Z + 4 + b, 'water[level=0]' if c else '#base'); g.set(C + 4 + a, 1, Z + 4 + b, AIR if c else k.wsb('bottom', 'spruce_slab') if False else '#quoin' if a and b else '#quoin|sb|bottom')
    for x, z in ((-5, 5), (5, -6 + 12 - 4)): g.set(C + x, 1, Z + z, 'polished_andesite'); g.set(C + x, 2, Z + z, 'andesite_wall'); g.set(C + x, 3, Z + z, lantern())
    k.bench(C - 6, Z - 1, 'east', 1)


def folk_heian(k):                                                    # where the avenue of willows is crossed: the high stage of the court's dances with its rail, the two great drums, a well under its roof
    import heiankit as HK
    g = k.g; disc(k, 6, 0, '#pave', '#quoin', kind='sq')
    for a in range(-2, 3):
        for b in range(-2, 3): g.set(C + a, 1, Z + b, 'green_wool' if max(abs(a), abs(b)) < 2 else '#red')
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2 and not (a == 0 or b == 0): g.set(C + a, 2, Z + b, HK.RF if abs(a) != abs(b) else HK.red())
    for f, (dx, dz) in DIRS.items(): g.set(C + dx * 3, 1, Z + dz * 3, Mat('quoin').st(OPP[f]))
    for s in (-1, 1): HK.willow(k, C + s * 5, Z + 5 * s, 0, 6, 2)
    x, z = C + 4, Z - 4                                                 # the well
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): g.set(x + a, 0, z + b, 'water[level=0]' if a == b == 0 else '#base'); g.set(x + a, 1, z + b, AIR if a == b == 0 else '#quoin|sb|bottom' if a == 0 or b == 0 else '#quoin'); 
    for a in (-1, 1): [g.set(x + a, y, z + b, k.log()) for y in (2, 3) for b in (-1, 1)]
    k.kiri(x - 1, z - 1, x + 1, z + 1, 4, 'x', 1, 1); g.set(C - 4, 1, Z - 4, '#quoin'); g.set(C - 4, 2, Z - 4, BELL % 'floor'); HK.lantern_(k, C - 5, Z + 4); HK.lantern_(k, C + 5, Z - 1 + 3)


def folk_kara(k):
    g, Q = k.g, Mat('quartz'); disc(k, 6, 0, '#pave', '#quartz', kind='sq'); [g.set(C + a, 0, Z + b, '#quartz') for a in range(-6, 7) for b in (0,)]; [g.set(C, 0, Z + b, '#quartz') for b in range(-6, 7)]
    disc(k, 2, 1, '#quartz', kind='sq'); [g.set(C + dx * 3 + (q if dz else 0), 1, Z + dz * 3 + (q if dx else 0), Q.st(OPP[f])) for f, (dx, dz) in DIRS.items() for q in (-2, -1, 0, 1, 2)]           # the great urn under a roof of gold on four red pillars
    for x in (-2, 2):
        for z in (-2, 2): [g.set(C + x, y, Z + z, 'stripped_mangrove_log[axis=y]') for y in range(2, 7)]
    for x in range(-2, 3):
        for z in (-2, 2): g.set(C + x, 6, Z + z, '#beam'); g.set(C + z, 6, Z + x, '#beam')
    k.sweep(C - 2, Z - 2, C + 2, Z + 2, 6, 2, rise=.9, bend=.08, curl=1., reach=4, ridge='gridge', role='gold'); t = max(q[1] for q, s in g.c.items() if q[0] == C and q[2] == Z and s != AIR); g.set(C, t + 1, Z, 'gold_block'); g.set(C, t + 2, Z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    g.set(C, 2, Z, 'waxed_exposed_cut_copper'); g.set(C, 3, Z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); [g.set(C + s, 2, Z, 'waxed_exposed_cut_copper_stairs[facing=%s,half=top,shape=straight,waterlogged=false]' % ('east' if s < 0 else 'west')) for s in (-1, 1)]
    for x, z in ((-5, 4), (5, 4)): g.set(C + x, 1, Z + z, '#quartz'); g.set(C + x, 2, Z + z, 'waxed_cut_copper'); g.set(C + x, 3, Z + z, 'waxed_cut_copper_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
    lamps(k, [(-5, -5), (5, -5)]); g.set(C + 4, 1, Z - 4, '#quartz'); g.set(C + 4, 2, Z - 4, BELL % 'floor')


def folk_sand(k):
    g = k.g; disc(k, 6, 0, '#pave', '#tile', kind='oct'); disc(k, 3, 0, 'water[level=0]', '#blue', kind='oct'); disc(k, 3, 1, None, None) if False else None      # a pool of blue tiles, a jet of light, cloths drawn over it from pole to pole
    for f, (dx, dz) in DIRS.items(): [g.set(C + dx * 3 + (q if dz else 0), 1, Z + dz * 3 + (q if dx else 0), '#trim|sb|bottom') for q in (-1, 0, 1)]
    g.set(C, 0, Z, '#tile'); g.set(C, 1, Z, '#trim'); g.set(C, 2, Z, 'sandstone_wall'); g.set(C, 3, Z, 'sea_lantern'); g.set(C, 4, Z, '#trim|sb|bottom')
    for x, z in CORN: [g.set(C + x * 4 // 5 + (1 if False else 0), y, Z + z * 4 // 5, 'jungle_fence') for y in range(1, 7)]
    for x, z in ((-4, -4), (4, 4)): pass
    for i in range(-4, 5):                                              # two sails, crossed corners
        for j in range(-4, 5):
            if i + j < -3 or i + j > 3: g.set(C + i, 6 - (abs(i - j) < 4), Z + j, ('orange_wool', 'white_wool')[(i + j) % 2])
    k.bench(C - 5, Z - 1, 'east', 2); k.bench(C + 5, Z + 1, 'west', 2); g.set(C + 4, 1, Z - 5, '#trim'); g.set(C + 4, 2, Z - 5, BELL % 'floor'); g.set(C - 4, 1, Z + 5, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); g.set(C - 5, 0, Z + 4, '#trim')


def folk_terra(k):
    g = k.g; disc(k, 6, 0, '#pave', '#trim'); disc(k, 2, 0, 'coarse_dirt'); k.tree(C, Z, 0, 'acacia', 7, 5)                                                      # the council's tree, a ring of seats, a post of faces, drums
    for a in range(16):
        an = a * math.pi / 8; x, z = C + round(4 * math.cos(an)), Z + round(4 * math.sin(an))
        if min(abs(x - C), abs(z - Z)) > 1: g.set(x, 1, z, 'mud_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % outward(x - C, z - Z))
    for y, s in ((1, 'red_terracotta'), (2, 'white_terracotta'), (3, 'carved_pumpkin[facing=south]'), (4, 'yellow_terracotta'), (5, 'carved_pumpkin[facing=south]'), (6, 'mud_brick_wall')): g.set(C - 5, y, Z - 4, s)
    g.set(C + 5, 1, Z - 4, '#base'); g.set(C + 5, 2, Z - 4, BELL % 'floor'); g.set(C + 5, 1, Z + 4, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(C + 4, 1, Z + 5, 'jukebox[has_record=false]'); g.set(C - 5, 1, Z + 4, '#base'); g.set(C - 5, 2, Z + 4, lantern())


def folk_snow(k):
    g = k.g; disc(k, 6, 0, '#pave', '#base'); disc(k, 3, 1, 'snow_block', '#base', kind='oct'); k.tree(C, Z, 1, 'spruce', 12, 4.2)                               # a great fir hung with lamps, a star on it
    for (x, y, z), s in list(g.c.items()):
        if 'spruce_leaves' in s and (x * 7 + y * 5 + z * 3) % 11 == 0 and g.empty(x, y - 1, z): g.set(x, y - 1, z, lantern('lantern', True))
    t = max(q[1] for q, s in g.c.items() if q[0] == C and q[2] == Z); g.set(C, t + 1, Z, 'gold_block'); g.set(C, t + 2, Z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    seats(k, 5); lamps(k, [(-4, 4)]); 
    for x in (3, 5): [g.set(C + x, y, Z - 4, 'stripped_spruce_log[axis=y]') for y in (1, 2)]
    for x in range(2, 7): [g.set(C + x, 3 + (z == 0), Z - 4 + z, '#roof|st|%s|bottom' % ('south' if z < 0 else 'north') if z else '#roof|sb|bottom') for z in (-1, 0, 1)]
    g.set(C + 4, 3, Z - 4, k.log('x')); g.set(C + 4, 2, Z - 4, BELL % 'ceiling')


def folk_jungle(k):
    g = k.g; disc(k, 6, 0, '#pave', '#base', kind='sq'); disc(k, 3, 0, 'water[level=0]', '#base', kind='sq')                                                      # a little temple tower in a pool, a light to each of the four avenues
    for y in range(0, 9):
        r = 2 if y < 7 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) < 2 * r + (y < 2 or r < 2): g.set(C + dx, y, Z + dz, '#stonew')
    for f, (dx, dz) in DIRS.items():                                    # in each side a niche with a light, a small pediment over it
        sx, sz = abs(dz), abs(dx); a_, b_ = ('east', 'west') if dz else ('south', 'north')
        for v in (3, 4): g.set(C + dx * 2, v, Z + dz * 2, 'air')
        g.set(C + dx * 2, 3, Z + dz * 2, lantern(k.P['lamp'])); g.set(C + dx * 2, 2, Z + dz * 2, '#trim'); g.set(C + dx * 3, 2, Z + dz * 3, '#trim|sb|top')
        for q in (-1, 1): g.set(C + dx * 3 + sx * q, 5, Z + dz * 3 + sz * q, '#trim|st|%s|bottom' % (a_ if q < 0 else b_)); g.set(C + dx * 3 + sx * q, 4, Z + dz * 3 + sz * q, '#trim|st|%s|top' % OPP[f])
        g.set(C + dx * 3, 5, Z + dz * 3, '#trim'); g.set(C + dx * 3, 6, Z + dz * 3, '#trim|sb|bottom')
    g.set(C, 9, Z, '#gold'); g.set(C, 10, Z, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); seats(k, 5); lamps(k, [(-5, 5), (5, 5)]) if False else None
    g.set(C - 5, 1, Z + 5, '#base'); g.set(C - 5, 2, Z + 5, lantern()); g.set(C + 5, 1, Z - 5, '#base'); g.set(C + 5, 2, Z - 5, BELL % 'floor'); [g.set(C + x, 1, Z + z, 'lily_pad') for x, z in ((3, 3), (-3, -2))] if False else None


def dark(k):
    g = k.g; disc(k, 6, 0, '#pave', '#base'); disc(k, 3, 0, '#base'); disc(k, 2, 1, '#trim', kind='oct')                                                          # a needle of black stone, amethyst in its point, four cages on chains
    for y in range(2, 13):
        r = 1 if y < 9 else 0
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) < 2 or y < 5: g.set(C + dx, y, Z + dz, '#trim')
    g.set(C, 13, Z, '#crystal'); g.set(C, 14, Z, 'amethyst_cluster[facing=up,waterlogged=false]')
    for f, (dx, dz) in DIRS.items(): g.set(C + dx, 10, Z + dz, '#trim|st|%s|bottom' % OPP[f]); g.set(C + dx * 2, 9, Z + dz * 2, 'polished_blackstone_brick_wall'); g.set(C + dx * 2, 8, Z + dz * 2, 'chain[axis=y,waterlogged=false]'); g.set(C + dx * 2, 7, Z + dz * 2, lantern('soul_lantern', True)); g.set(C + dx, 9, Z + dz, '#trim')
    for x, z in CORN: g.set(C + x * 4 // 5, 1, Z + z * 4 // 5, '#base'); g.set(C + x * 4 // 5, 2, Z + z * 4 // 5, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    seats(k, 5)


def dark_ash(k):
    g = k.g; disc(k, 6, 0, '#pave', '#base'); disc(k, 3, 0, '#fire', '#trim'); disc(k, 2, 1, '#trim', kind='oct'); disc(k, 1, 2, '#trim'); disc(k, 2, 3, '#trim', kind='oct'); disc(k, 1, 3, '#fire', kind='sq')                     # a bowl of fire under a crown of four ribs
    g.set(C, 4, Z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    from town_ash import crown
    crown(k, C, Z, 5, 1, 9)
    seats(k, 5)


def dark_ice(k):
    from grand_ice import blade
    g = k.g; disc(k, 6, 0, '#pave', '#trim'); disc(k, 3, 0, 'blue_ice'); g.set(C, 0, Z, 'sea_lantern')                                                           # a sheaf of ice, the sea's light under it
    for x, z, r, h, l in ((0, 0, 1.9, 13, (0, 0)), (2, 1, 1.2, 8, (.12, .06)), (-2, 1, 1.2, 9, (-.12, .06)), (1, -2, 1.1, 7, (.06, -.14)), (-1, -2, 1., 6, (-.08, -.14)), (0, 3, .9, 4, (0, .2))): blade(k, C + x, Z + z, 1, r, h, l)
    for x, z in ((-5, -4), (5, 4), (-5, 4), (5, -4)): g.set(C + x, 1, Z + z, '#trim'); [g.set(C + x, y, Z + z, '#crys') for y in (2, 3)]; g.set(C + x, 4, Z + z, 'sea_lantern')


def square(P):
    k = importlib.import_module(MOD[P['dir']]).H('square', P, 9); globals()[P['dir']](k); g = k.g
    for q in [q for q in g.c if max(abs(q[0] - C), abs(q[2] - Z)) > 6 and q[1] == 0]: g.c.pop(q)
    k.paint(); k.turn_corners(); connect(g); k.done = True
    if not k.dark: k.lit()
    lo, hi = k.bounds(); m = max(C - lo[0], hi[0] - C, Z - lo[2], hi[2] - Z); 
    for x in (C - m, C + m): g.put(x, 0, Z, 'air') if False else None
    k.start = None; return k


def ground(P): return square(P)
