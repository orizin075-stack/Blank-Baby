"""rows.py (r114, the user: "余白が多いし サイズが統一されすぎてるかな もっと多様でいいよ 横に広くてもいいんよ"): what is broader than one house. row_1..3: three to five houses of the country built wall to wall as one front, each of its own height, depth and colour, yards and lean-tos behind;
manor_1, 2: a great house as large as the block itself, its wings about a court with a garden, its gate to the street; shed_1..6: long low lean-tos for the gaps that are not square."""
import importlib, math, random
import dyes, gardens, quarter, shops, townlook
from grandkit import *  # noqa: F401,F403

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


def manor(P, nm, wings, seed):
    """wings: the great house at the back, the one at the left, at the right, those to the street."""
    lib = quarter.library(P); rng = random.Random(seed * 17 + 5); k = H(nm, P, seed); W, D = 36, 34; tints = [quarter.tint(P['dir'], rng) for _ in range(5)]
    of = lambda *a: '#' + quarter.of(k, *a); base, wall, post, cap = of('base', 'stonew', 'trim', 'wall'), of('wall', 'white', 'panel'), of('beam', 'wood', 'timber', 'trim', 'wall'), of('roof', 'tile', 'wall') + '|sb|bottom'
    ground(k, 0, 0, W - 1, D - 1); ground(k, 0, D, W - 1, D + 1); b = lib[wings[0]]; l, h = cropped(b); w = h - l + 1; y = 0
    put(k, b, (W - w) // 2, 0, 0, 0, tints[0], l, h) if w <= W else None
    for side, n in ((-1, wings[1]), (1, wings[2])):                     # the wings look into the court
        p = lib[n]; l, h = cropped(p); L = h - l + 1; z = min(b.d + 1, D - 5 - L)
        if z < b.d - 3 or p.d > 15: continue
        put(k, p, 0 if side < 0 else W - p.d, 0, z, 3 if side < 0 else 1, tints[1 + (side > 0)], l, h)
    for x in range(W):                                                  # the wall to the street, a gate in its middle
        for z in (D - 1,):
            if abs(x - W // 2) > 1 and k.g.empty(x, 1, z): [k.g.set(x, v, z, base if v == 1 else wall) for v in (1, 2, 3)]; k.g.set(x, 4, z, cap)
    for s in (-1, 1): [k.g.set(W // 2 + s * 2, v, D - 1, post) for v in range(1, 6)]
    for q in range(-3, 4): k.g.set(W // 2 + q, 5, D - 1, post); [k.g.put(W // 2 + q, 6, D - 1 + o, cap) for o in (-1, 0)]
    for z in range(0, D):
        for x in (0, W - 1):
            if k.g.empty(x, 1, z): [k.g.set(x, v, z, base if v == 1 else wall) for v in (1, 2, 3)]; k.g.set(x, 4, z, cap)
    G = garden(P, rng); cx, cz = W // 2 - G.w // 2, min(D - 3 - G.d, b.d + 2)
    if all(k.g.empty(cx + a, 1, cz + c) for a in range(G.w) for c in range(G.d)): put(k, G, cx, 0, cz)
    k.start = (W // 2, 1, D + 1); k.gate = None; behind(k, 1, 0, W - 2, D - 3, seed, keep=[(W // 2 - 1, D - 6, W // 2 + 1, D)], sheds=6, bits=12)
    for a in range(W):
        for c in (D, D + 1): k.g.c.pop((a, 0, c), None)
    k.way_in = W // 2; return k


def lean(P, nm, w, d, seed): k = H(nm, P, seed); ground(k, 0, 0, w - 1, d); quarter.shed(k, 0, 0, 0, w, d, 0, seed, random.Random(seed)); k.start = (w // 2, 1, d); k.gate = None; return k


ROWS = {'row_1': ('home_1', 'cot_1', 'shop_3', 'cot_3', 'cot_2'), 'row_2': ('cot_2', 'shop_1', 'cot_3', 'cot_1', 'shop_3'), 'row_3': ('shop_4', 'cot_3', 'cot_1', 'cot_2')}
MANORS = {'manor_1': ('home_3', 'cot_1', 'cot_2'), 'manor_2': ('tavern', 'cot_3', 'cot_1')}
SHEDS = {'shed_1': (13, 5), 'shed_2': (9, 4), 'shed_3': (7, 5), 'shed_4': (11, 4), 'shed_5': (15, 5), 'shed_6': (5, 4)}


def rows(P): return [row(P, n, v, i + 1) for i, (n, v) in enumerate(ROWS.items())] + [manor(P, n, v, i + 3) for i, (n, v) in enumerate(MANORS.items())] + [lean(P, n, *v, i) for i, (n, v) in enumerate(SHEDS.items())]


def look(k):
    """Walked from the street: what is not reached."""
    import grandmarks
    st = k.start; ground(k, 0, st[2] - 1, max(q[0] for q in k.g.c), st[2]) if k.n.startswith(('row', 'manor')) else None; R = grandmarks.walker(k).reach(); bad = []
    for (x, y, z), s in k.g.c.items():
        if s.startswith(('minecraft:chest[', 'minecraft:barrel')) or '_bed[' in s:
            if not any((x + a, y + b, z + c) in R for a in (-1, 0, 1) for b in (-1, 0, 1, 2) for c in (-1, 0, 1)): bad.append((x, y, z, s.split('[')[0][10:]))
    for a in range(max(q[0] for q in k.g.c) + 1):
        if k.n.startswith(('row', 'manor')): [k.g.c.pop((a, 0, b), None) for b in (st[2] - 1, st[2])]
    for x, y, z, _s in bad: k.g.set(x, y, z, AIR)                       # (a barrel at a side wall that is no longer open: it goes)
    return len(R), [q for q in bad if q[3].endswith('_bed')]
