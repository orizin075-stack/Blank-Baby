"""rows.py (r114, the user: "余白が多いし サイズが統一されすぎてるかな もっと多様でいいよ 横に広くてもいいんよ"): what is broader than one house, in the way each country builds (shops.OF). row_1..3: three to five of its houses wall to wall as one front, each of its own height,
depth and colour; manor_1: a great house, its court, its stables and its gate between two ranges on the street; manor_2: a farm or a brewer's, a barn across the back; long_1: a covered market as long as the block; long_2: a long house of two floors; shed_1..6: low
lean-tos for the gaps that are not square."""
import importlib, math, random
import dyes, gardens, quarter, shops, townlook
from grandkit import *  # noqa: F401,F403
from townkit import *  # noqa: F401,F403

MOD = {'folk': 'west', 'folk_wa': 'wa', 'folk_heian': 'heian', 'folk_kara': 'kara', 'folk_sand': 'sand', 'folk_terra': 'terra', 'folk_snow': 'snow', 'folk_jungle': 'jungle', 'dark': 'dark', 'dark_ash': 'ash', 'dark_ice': 'ice'}
_g = {}


def H(nm, P, seed): return importlib.import_module('town_' + MOD[P['dir']]).H(nm, P, seed)


def cropped(pc):
    """The piece without the open strips at its sides: from its first wall to its last; how far its front stands back."""
    up = {}
    for (x, y, z), s in pc.c.items():
        if y in (1, 2, 3) and s not in ('air', 'minecraft:air') and not any(q in s for q in ('leaves', 'tulip', 'fern', 'flower', 'lantern', 'potted', 'fence', 'grass', 'bush', 'barrel', 'hay', 'carpet', 'wall_', 'vine', 'sapling', 'log[', 'chest', '_bed', 'shelf', 'table', 'furnace', 'smoker', 'loom', 'cauldron', 'campfire', 'brewing', 'lectern', 'composter', 'anvil', 'pot[', 'grindstone', 'stonecutter', 'jukebox', 'candle')): up.setdefault(x, set()).add(z)
    wide = [x for x, q in up.items() if len(q) >= 4]; return min(wide), max(wide)


def put(k, pc, x0, y, z0, t=0, m=None, lo=-99, hi=999):
    """A piece set down; lo, hi: only its columns from lo to hi (of the piece as drawn)."""
    w, d = pc.w, pc.d; f = (lambda x, z: (x, z), lambda x, z: (d - 1 - z, x - lo_), lambda x, z: (hi_ - x, d - 1 - z), lambda x, z: (z, hi_ - x))[t]; lo_, hi_ = max(lo, 0), min(hi, w - 1)
    for (x, h, z), s in pc.c.items():
        if not lo_ <= x <= hi_ or s in ('air', 'minecraft:air') and h: continue
        a, b = f(x - (lo_ if t == 0 else 0), z); k.g.set(x0 + a, y + h, z0 + b, quarter.dyed(quarter.turned(s, t), m or {}), pc.be.get((x, h, z)))


def garden(P, rng):
    n = P['dir']
    if n not in _g:
        out = []
        for b in gardens.gardens(P): b.finish(); c = {q: s for q, s in b.g.c.items()}; out.append(quarter.Piece(b.nm if hasattr(b, 'nm') else b.n, c, dict(b.g.be), min(q[0] for q in c)))
        _g[n] = out
    return rng.choice(_g[n])


def ground(k, x0, z0, x1, z1, s=None):
    s = s or '#' + quarter.of(k, 'pave', 'floor', 'base')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): k.g.put(x, 0, z, s); k.floors.setdefault((x, z), 0)


def behind(k, x0, z0, x1, z1, seed, keep=(), sheds=4, bits=8):
    """What lies open behind and between: sheds against the walls, then a well, a bed, barrels, wood."""
    import fillyard as FY
    y = quarter.Yard(k, [(x0, z0, x1, z1)], keep, seed); y.sheds(sheds, 1, ((9, 4), (7, 4), (5, 4), (11, 4), (6, 4))); y.bits([(1, FY.crate), (1, FY.crate), (2, FY.stores), (2, FY.well), (2, lambda k, x, z, y, r: FY.bed(k, x, z, y, r, tree=None, soil=k.P.get('yard', ('grass_block[snowy=false]',))[0] if isinstance(k.P.get('yard'), (list, tuple)) else 'grass_block[snowy=false]', flowers=k.P.get('bloom', ('fern', 'short_grass', 'fern')), hedge=None))], None, bits); return y


def row(P, nm, pieces, seed):
    lib = quarter.library(P); rng = random.Random(seed * 31 + len(P['dir'])); k = H(nm, P, seed); cut = [(n, lib[n], *cropped(lib[n]), rng.choice((0, 0, 1, 2)), quarter.tint(P['dir'], rng)) for n in pieces if n in lib]
    while sum(h - l + 1 for _n, _p, l, h, _s, _m in cut) > 36: cut.pop()
    D = max(p.d + s for _n, p, _l, _h, s, _m in cut); x = 0; doors = []
    for n, p, l, h, s, m in cut:
        put(k, p, x, 0, D - s - p.d, 0, m, l, h); ground(k, x, D - s, x + h - l, D - 1); doors.append(x + p.door - l); x += h - l + 1
    ground(k, 0, 0, x - 1, D - 1); ground(k, 0, D, x - 1, D + 1); k.start = (doors[0], 1, D + 1); k.gate = None; behind(k, 0, 0, x - 1, D - 1, seed)
    for a in range(x):
        for b in (D, D + 1): k.g.c.pop((a, 0, b), None)
    k.way_in = doors[len(doors) // 2]; k.doors_ = doors; return k


def style(P):
    A = shops.OF[P['dir']](P); return A


def close(k, A, cells, y1=3):
    """A wall about the yard: a foot, posts at every fourth, a coping; none where a building stands."""
    of = lambda *a: '#' + quarter.of(k, *a); base, wall, post, cap = of('base', 'stonew', 'trim', 'wall'), of('wall', 'white', 'panel'), of('beam', 'wood', 'timber', 'trim', 'wall'), of('roof', 'tile', 'wall') + '|sb|bottom'; bare = P_bare(A)
    for i, (x, z) in enumerate(cells):
        if any(not k.g.empty(x, y, z) for y in (1, 2, 3)): continue
        for y in range(0, y1 + 1): k.g.set(x, y, z, base if y < 2 else post if i % 4 == 0 and not bare else wall)
        k.g.put(x, y1 + 1, z, (wall if i % 3 else AIR) if bare else cap)


def P_bare(A): return A.n in ('folk_sand', 'folk_terra')                # (mud walls: no posts in them, no tiles on them)


def backed(k, A, a, sides, h, what=0):
    """An open hall closed at its back, with what stands in it: horses' stalls, the harvest, a smith's things."""
    x0, z0, x1, z1 = a; g = k.g; wall = '#' + quarter.of(k, 'wall', 'white', 'panel'); n = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            on = {'n': z == z0, 's': z == z1, 'w': x == x0, 'e': x == x1}
            if any(on[q] for q in sides): [g.put(x, y, z, wall) for y in range(1, h)]
    inner = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1) if 'n' in sides and z == z0 + 1 or 'e' in sides and x == x1 - 1 or 'w' in sides and x == x0 + 1]
    for i, (x, z) in enumerate(inner):
        if what == 0: g.put(x, 1, z, ('hay_block[axis=y]', 'water_cauldron[level=3]', 'hay_block[axis=x]', 'composter[level=4]', 'barrel[facing=up,open=false]')[i % 5]); (g.put(x, 2, z, 'hay_block[axis=z]') if i % 5 == 2 else None)
        else: g.put(x, 1, z, ('barrel[facing=up,open=false]', 'smithing_table', 'hay_block[axis=x]', 'barrel[facing=south,open=false]', 'stonecutter[facing=south]', 'crafting_table', 'grindstone[face=floor,facing=south]')[i % 7]); (g.put(x, 2, z, 'barrel[facing=up,open=false]') if i % 7 == 0 else None)


def dig(k, P, x0, z0, w, d, rng):
    """The garden of the house in its court; where the country's garden is too large, a tree in a bed and a well."""
    G = garden(P, rng); t = 0
    if G.w <= w and G.d <= d and all(k.g.empty(x0 + a, 1, z0 + c) for a in range(G.w) for c in range(G.d)): put(k, G, x0 + (w - G.w) // 2, 0, z0 + (d - G.d) // 2, t); return True


def manor_1(P):
    """A merchant's or a captain's great house: long, two floors, at the back of its court; its people live either side of the gate; the stables along one side, a garden before the door."""
    A = style(P); k = A.H('manor_1', 601); A.col = A.c[0]; rng = random.Random(len(A.n) * 7 + 1); T = A.tone(); ground(k, 12, 4, 47, 37); ground(k, 12, 38, 47, 39)
    y, b = A.house(k, (14, 6, 37, 15), 2, 25, 'x', T[0]); A.chimney(k, 33, 7, 0, y + 7); A.col = A.c[1]
    A.open(k, (42, 7, 46, 25), 4, 'z', T[1]); backed(k, A, (42, 7, 46, 25), 'en', 4, 0)
    A.cot(k, (13, 29, 24, 36), 18, 'x', T[1]); A.col = A.c[2]; A.cot(k, (33, 29, 46, 36), 40, 'x', T[0]); A.open(k, (26, 30, 31, 36), 5, 'x', T[0], 5)
    close(k, A, [(12, z) for z in range(4, 38)]); close(k, A, [(47, z) for z in range(4, 38)]); close(k, A, [(x, 4) for x in range(13, 47)]); close(k, A, [(x, 36) for x in range(13, 47) if not 26 <= x <= 31])
    dig(k, P, 13, 18, 12, 10, rng) or None; k.well(33, 20) if k.g.empty(33, 1, 20) and k.g.empty(35, 1, 22) else None; k.start = (28, 1, 38); return k


def manor_2(P):
    """A great farm or a brewer's: the house with its gable to the street, a long barn across the back, workshops at the side, the yard between."""
    A = style(P); k = A.H('manor_2', 602); A.col = A.c[1]; rng = random.Random(len(A.n) * 5 + 2); T = A.tone(); ground(k, 12, 4, 47, 37); ground(k, 12, 38, 47, 39)
    y, b = A.house(k, (14, 17, 24, 33), 2, 19, 'z', T[1]); A.chimney(k, 23, 20, 0, y + 7)
    A.open(k, (14, 6, 38, 12), 5, 'x', T[0]); backed(k, A, (14, 6, 38, 12), 'nw', 5, 1); A.col = A.c[3]
    A.cot(k, (33, 28, 46, 35), 39, 'x', T[0]); A.open(k, (42, 8, 46, 23), 4, 'z', T[1]); backed(k, A, (42, 8, 46, 23), 'en', 4, 0)
    close(k, A, [(12, z) for z in range(4, 38)]); close(k, A, [(47, z) for z in range(4, 38)]); close(k, A, [(x, 4) for x in range(13, 47)]); close(k, A, [(x, 37) for x in range(12, 48) if not 27 <= x <= 30])
    dig(k, P, 27, 15, 13, 12, rng); k.start = (28, 1, 38); return k


def long_1(P):
    """A covered market, as long as the block: a roof on two rows of posts, stalls either side of the way through."""
    A = style(P); k = A.H('long_1', 603); A.col = A.c[0]; T = A.tone(); ground(k, 12, 16, 47, 28); A.open(k, (13, 18, 46, 26), 5, 'x', T[0], 5)
    for i, x in enumerate(range(15, 43, 6)):
        for z, back in ((19, 0), (24, 1)):
            if (i + back) % 5 == 4: k.barrels(x + 1, z + back, n=3); continue
            for a in range(4): k.g.put(x + a, 1, z + back, k.wsb('top') if a % 3 else 'barrel[facing=up,open=false]'); (k.g.put(x + a, 2, z + back, __import__('canopy').sell(k)[1][(i + a) % len(__import__('canopy').sell(k)[1])]) if a % 3 else None)
            for a in range(4): k.g.put(x + a, 1, z + 1 - back, 'air')
    for x in range(17, 45, 7): k.g.put(x, 5, 22, k.log('x')); k.g.put(x, 4, 22, lantern(k.P['lamp'], True))
    if A.n not in ('folk_sand', 'folk_terra'):                          # the way in through its middle, under a gable of its own; at each end a smaller
        if A.n in ('folk', 'dark'): [k.gablet(x, 24, 'south', 1, 2, 4) for x in (18, 41)]
        A.roof(k, (26, 17, 33, 27), 6, 'z', T[1])
    elif A.n == 'folk_sand':
        for x in (28, 33): [k.g.set(x, y, 27, '#wall') for y in range(1, 9)]
        for x in range(28, 34): [k.g.set(x, y, 27, '#' + quarter.of(k, 'tile', 'trim')) for y in (7, 8)]
    else: [k.g.put(x, y, z, '#wall') for x in (13, 24, 35, 46) for z in (18, 26) for y in (7, 8, 9)]
    for i, x in enumerate((14, 19, 36, 41)): k.awning(x, x + 4, 27, 3, 2, tuple('%s_wool' % c for c in ((A.c[0], 'white') if i % 2 else (A.c[2], 'white'))), posts=False)
    k.start = (30, 1, 28); return k


def long_2(P):
    """A long house: an inn's, a weavers', a school's wing; two floors, twenty-eight wide."""
    A = style(P); k = A.H('long_2', 604); A.col = A.c[2]; T = A.tone(); y, b = A.house(k, (16, 17, 44, 25), 2, 30, 'x', T[1]); A.chimney(k, 19, 18, 0, y + 6); A.chimney(k, 41, 18, 0, y + 6); k.pavement(16, b + 1, 44, b + 3); k.barrels(18, b + 1, n=2); k.bench(38, b + 1, 'south', 3); return k


def lean(P, nm, w, d, seed): k = H(nm, P, seed); ground(k, 0, 0, w - 1, d); quarter.shed(k, 0, 0, 0, w, d, 0, seed, random.Random(seed)); k.start = (w // 2, 1, d); k.gate = None; return k


ROWS = {'row_1': ('home_1', 'cot_1', 'shop_3', 'cot_3', 'cot_2'), 'row_2': ('cot_2', 'shop_1', 'cot_3', 'cot_1', 'shop_3'), 'row_3': ('shop_4', 'cot_3', 'cot_1', 'cot_2')}
BIG = (manor_1, manor_2, long_1, long_2)
ITEMS = {'manor_1': [('bed', 'high', 3), ('chest', 'high', 2), ('shelf', 'high', 3), ('chest', 'low', 2), ('barrel', 'low', 3), ('smoker', 'low', 1), ('craft', 'low', 1), ('pot', 'low', 3), ('bed', 'low', 2)],
         'manor_2': [('bed', 'high', 3), ('chest', 'high', 2), ('shelf', 'high', 1), ('chest', 'low', 2), ('barrel', 'low', 4), ('brew', 'low', 2), ('smoker', 'low', 1), ('cauldron', 'low', 1), ('bed', 'low', 1)],
         'long_1': [('chest', 'low', 1)], 'long_2': [('loom', 'low', 2), ('bed', 'high', 3), ('chest', 'high', 2), ('shelf', 'low', 3), ('chest', 'low', 1), ('lectern', 'low', 1), ('pot', 'low', 2), ('carto', 'low', 1)]}
SHEDS = {'shed_1': (13, 5), 'shed_2': (9, 4), 'shed_3': (7, 5), 'shed_4': (11, 4), 'shed_5': (15, 5), 'shed_6': (5, 4)}


def great(P, f):
    k = f(P); k.left_ = k.furnish(ITEMS[f.__name__], lights=f is not long_1); s = k.start
    for a in range(12, 48):                                             # (the street before it is not its own)
        for z in (38, 39): (k.g.c.pop((a, 0, z), None) if k.nm.startswith('manor') else None)
    return k


def rows(P, which=''):
    return [row(P, n, v, i + 1) for i, (n, v) in enumerate(ROWS.items()) if n.startswith(which)] + [great(P, f) for f in BIG if f.__name__.startswith(which)] + [lean(P, n, *v, i) for i, (n, v) in enumerate(SHEDS.items()) if n.startswith(which)]


def look(k):
    """Walked from the street: what is not reached."""
    import grandmarks
    st = k.start; ground(k, 0, st[2] - 1, max(q[0] for q in k.g.c), st[2]) if k.n.startswith('row') else None; R = grandmarks.walker(k).reach(); bad = []
    for (x, y, z), s in k.g.c.items():
        if s.startswith(('minecraft:chest[', 'minecraft:barrel')) or '_bed[' in s:
            if not any((x + a, y + b, z + c) in R for a in (-1, 0, 1) for b in (-1, 0, 1, 2) for c in (-1, 0, 1)): bad.append((x, y, z, s.split('[')[0][10:]))
    for a in range(max(q[0] for q in k.g.c) + 1):
        if k.n.startswith('row'): [k.g.c.pop((a, 0, b), None) for b in (st[2] - 1, st[2])]
    for x, y, z, _s in bad: k.g.set(x, y, z, AIR)                       # (a barrel at a side wall that is no longer open: it goes)
    return len(R), [q for q in bad if q[3].endswith('_bed')]
