"""royalty.py (r114, the user: "既存の王国も含めて作り直していってね"): the older castles and towns through the hands of the new ones. A canvas of fortgen's is taken over by grandkit (adopt): its pale walls, its slate become stand-ins, pieces of grandparts are hung on it,
the mason goes over it (dress), and it is painted: one colour to a face. What is within, the posts, the guns, the chests stay as they are (release)."""
import math

import grandparts  # noqa: F401
from grandkit import AIR, DIRS, OPP, Castle, Mat, lantern, metric, outward

ROD = 'lightning_rod[facing=up,powered=false,waterlogged=false]'
P = dict(dir='royal', lamp='lantern', wool='blue', dark=False)
ROLES = dict(wall=('smooth_quartz quartz_bricks', dict(vary=.05, course=6)), base=('stone_bricks polished_andesite', dict(foot=1)), trim=('quartz_bricks', dict()), gild=('gold_block', dict()),
             roof=('deepslate_tiles deepslate_bricks', dict(course=6)), dome=('waxed_oxidized_cut_copper', dict()), brick=('bricks', dict()), glass=('light_blue_stained_glass_pane', dict()), floor=('spruce_planks', dict()), pave=('polished_andesite', dict()),
             frieze=('chiseled_quartz_block quartz_pillar', dict(lay='two')))
SLATE = ('deepslate_tiles', 'cracked_deepslate_tiles', 'cobbled_deepslate', 'polished_deepslate')


def adopt(c, name='royal', roof=lambda x, y, z: 'roof', slate=lambda x, y, z: True, floor=lambda x, z: None, work='lintel bracket blind', pale=('calcite', 'smooth_quartz', 'polished_diorite'), trims=(), **roles):
    """The canvas in the kit's hands. c.walls: the cells of its pale stone; roof: which role the slate at a place takes (None: it stays)."""
    k = Castle(name, P, 21, **{**ROLES, **roles, 'work': work, 'fine': 'wall', 'niche': ('', '')}); g = k.g; keep = {}
    for (x, y, z), (s, n) in c.b.items():
        if s is None: continue
        q = (x, y, z); t = None
        if q in c.walls and s in pale: t = '#wall'
        elif s in trims: t = '#trim'
        elif slate(x, y, z):
            b = s.split('[')[0]; r = roof(x, y, z)
            if r and s in SLATE: t = '#' + r
            elif r and b == 'deepslate_tile_stairs': f = s.split('facing=')[1].split(',')[0].rstrip(']'); t = '#%s|st|%s|%s' % (r, f, 'top' if 'half=top' in s else 'bottom')
            elif r and b == 'deepslate_tile_slab': t = '#%s|sb|%s' % (r, 'top' if 'type=top' in s else 'bottom')
        g.c[q] = t or (AIR if s in ('air', 'cave_air') else 'minecraft:' + s if ':' not in s else s)
        if t is None: keep[q] = (s, n)
    k.old, k.kept = dict(g.c), keep
    for (x, y, z) in g.c:
        f = floor(x, z)
        if f is not None: k.floors[(x, z)] = f
    return k


def release(k, c):
    """Painted, and back on the old canvas; what the kit did not touch keeps its state and its load to the letter."""
    k.dress_done = True; k.paint(); k.turn_corners(); n = 0
    for q, s in k.g.c.items():
        if k.old.get(q) == s and q in k.kept: continue
        if not c.ok(*q): continue
        s = s[10:] if s.startswith('minecraft:') else s
        if s == 'air':
            if q in c.b: c.b.pop(q); n += 1
            continue
        old = c.b.get(q)
        if old and old[1]: raise ValueError('something with a load stands at %s: %s under %s' % (q, old[0], s))
        c.b[q] = (s, k.g.be.get(q)); n += 1
    return n


def hang(c, fn, work='', **roles):
    """Pieces of the kit's alone, painted, on a canvas of fortgen's: fn(k) puts them up."""
    k = Castle('piece', P, 5, **{**ROLES, **roles, 'work': work, 'fine': 'wall'}); fn(k); k.paint(); k.turn_corners()
    for q, s in k.g.c.items():
        c.b.pop(q, None) if s == AIR else c.set(*q, s[10:] if s.startswith('minecraft:') else s, k.g.be.get(q))


def leaded(c, least=16, border='light_blue', cross='yellow', heart='red', pane='glass_pane', box=None):
    """(r114, "色彩豊かにすべきところは豊かに") The great windows of a palace or a church: the light clear in the field, a border of colour, lozenges that cross in it, a heart where they meet. c: a canvas of fortgen's or the town's grid."""
    b = c.b; grid = hasattr(b, 'a')
    if grid:
        import numpy as np
        i = b.ids.get(pane); lo = [None] * 3
        cells = set() if i is None else {b.back(q) for q in np.argwhere(b.a == i)}
    else: cells = {q for q, (s, _n) in b.items() if s == pane}
    if box: cells = {q for q in cells if box[0] <= q[0] <= box[1] and box[2] <= q[2] <= box[3]}
    name = lambda q: (lambda v: v[0] if v else None)(b.get(q)); hard = lambda q: name(q) not in (None, 'air', pane); left = set(cells); n = 0
    while left:
        a = left.pop(); x, y, z = a; ax = 0 if not (hard((x, y, z - 1)) or hard((x, y, z + 1))) else 2; W = {a}; Q = [a]
        while Q:
            p = Q.pop()
            for d in ((1, 0, 0) if ax == 0 else (0, 0, 1), (0, 1, 0)):
                for s in (-1, 1):
                    q = tuple(p[j] + d[j] * s for j in range(3))
                    if q in left: left.discard(q); W.add(q); Q.append(q)
        if len(W) < least: continue
        P2 = {(p[ax], p[1]) for p in W}; u0, u1, v0, v1 = min(u for u, v in P2), max(u for u, v in P2), min(v for u, v in P2), max(v for u, v in P2); m = (u0 + u1) / 2; wide = u1 - u0
        for p in W:
            u, v = p[ax], p[1]; r = abs(u - m); t = v - v0; k_ = 4 if wide < 6 else 6; e = any(q not in P2 for q in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1)))
            c1, c2 = int(r + t) % k_ == 0, int(r - t) % k_ == 0
            s = heart if c1 and c2 else border if e else cross if c1 or c2 else None
            if s: b[p] = ('%s_stained_%s' % (s, pane), None); n += 1
    return n


# ------------------------------------------------------------------------------------------------ pieces of a palace
def dome(k, cx, cz, r, y, h, role='dome', rib='gild', n=8, lamp=True, foot='trim'):
    """A dome in the round, ribs of gold that run together under a lantern of columns."""
    g, R, T = k.g, Mat(role), Mat(foot); rad = lambda t: r * max(0., 1 - t ** 2.3) ** .56
    for i in range(h + 1):
        a, b = rad(i / h * .985), rad((i + 1) / h * .985) if i < h else -1; q = int(a) + 2
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1):
                d = math.hypot(dx, dz)
                if d > a + .35: continue
                if d > min(a, b) - 1.1 or i == h:
                    an = math.atan2(dz, dx); w = d > 1.6 and min((an * n / math.tau) % 1, 1 - (an * n / math.tau) % 1) * math.tau / n * d < .55; f = outward(dx, dz)
                    g.set(cx + dx, y + i, cz + dz, Mat(rib).b if w and d > b - .3 else R.st(OPP[f]) if d > b + .35 and i > h * .25 else R.b)
                else: g.set(cx + dx, y + i, cz + dz, AIR)
    if not lamp: return y + h
    return cupola(k, cx, cz, 2 if r >= 6 else 1, y + h + 1, role)


def cupola(k, cx, cz, r2, t, role='dome', hh=4):
    """An open lantern on columns, a light in it, a small spire over it."""
    g, T = k.g, Mat('trim')
    for q in k.disc(r2 + 1, 'spire'): g.set(cx + q[0], t - 1, cz + q[1], T.b if q in k.disc(r2, 'spire') else T.up(OPP[outward(*q)]))
    ring = k.disc(r2, 'spire') - k.disc(r2 - 1, 'spire')
    for v in range(0, hh):
        for q in k.disc(r2, 'spire') - ring: g.set(cx + q[0], t + v, cz + q[1], AIR)
        for q in ring: g.set(cx + q[0], t + v, cz + q[1], T.b if v == hh - 1 else 'quartz_pillar[axis=y]' if abs(q[0]) == abs(q[1]) or r2 > 1 and abs(q[0]) + abs(q[1]) == r2 + 1 or r2 == 1 and v == 0 else ('diorite_wall[up=true]' if v == 0 else AIR))
    g.set(cx, t, cz, T.b); g.set(cx, t + 1, cz, 'pearlescent_froglight[axis=y]'); g.set(cx, t + hh - 1, cz, T.b)
    old, k.slim = k.slim, (1.0, 1.0); top = k.spire(cx, cz, r2, t + hh, 5 + r2, role, lucarne=False, flare=1.0, tip=('gold_block', 'gold_block', ROD)); k.slim = old
    return top


def drumwall(k, cx, cz, r, y0, y1, bays=8, role='wall', a0=0.):
    """The drum a dome stands on: columns, between them tall windows, a cornice."""
    g, W, T = k.g, Mat(role), Mat('trim')
    for y in range(y0, y1 + 1):
        for dx in range(-r - 2, r + 3):
            for dz in range(-r - 2, r + 3):
                d = math.hypot(dx, dz)
                if d > r + 1.35: continue
                an = (math.atan2(dz, dx) - a0) * bays / math.tau % 1; col = min(an, 1 - an) * math.tau / bays * r < .8; c = (cx + dx, y, cz + dz); f = outward(dx, dz)
                if d > r + .35:
                    if y == y1: g.set(*c, T.b)
                    elif y == y1 - 1 and not col: g.put(*c, T.up(OPP[f]))
                    elif y == y0: g.set(*c, T.b)
                    elif col: g.set(*c, 'gold_block' if y == y1 - 1 else 'quartz_pillar[axis=y]')
                elif d > r - .8: g.set(*c, T.b if y in (y0, y1) else '#glass' if y0 + 1 < y < y1 - 1 and .28 < an < .72 else W.b)
                else: g.set(*c, AIR)


def squaredome(k, x0, z0, x1, z1, y, h, role='dome', lamp=True):
    """The roof of a corner pavilion: four sides that swell and draw in, gold at the edges, a window in each, a lantern on it."""
    g, R, T = k.g, Mat(role), Mat('trim'); w = min(x1 - x0, z1 - z0) / 2; top = 3; ins = lambda i: int(round((w - top) * (1 - math.sqrt(max(0, 1 - (i / h) ** 2.2)))))
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1): g.set(x, y - 1, z, T.b)
    for i in range(h + 1):
        a, b = ins(i), ins(i + 1) if i < h else int(w) + 9
        for x in range(x0 + a, x1 - a + 1):
            for z in range(z0 + a, z1 - a + 1):
                e = min(x - x0 - a, x1 - a - x, z - z0 - a, z1 - a - z)
                if e > max(1, b - a): g.set(x, y + i, z, AIR if i < h else R.b); continue
                cor = (x in (x0 + a, x1 - a)) and (z in (z0 + a, z1 - a)); ledge = e < b - a and i > 1
                f = 'west' if x - x0 - a == e else 'east' if x1 - a - x == e else 'north' if z - z0 - a == e else 'south'
                g.set(x, y + i, z, Mat('gild').b if cor and i % 2 == 0 else R.st(OPP[f]) if ledge and e == b - a - 1 and not cor else R.b)
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    for f, (dx, dz) in DIRS.items():                                    # a round-headed window in each side
        x, z = (mx + dx * (x1 - x0) // 2, mz) if dx else (mx, mz + dz * (z1 - z0) // 2); k.stonegable(x, y, z, f, 1, 4, needles=False)
    a = ins(h); t = y + h + 1
    for x in range(x0 + a - 1, x1 - a + 2):
        for z in range(z0 + a - 1, z1 - a + 2):
            if x in (x0 + a - 1, x1 - a + 1) or z in (z0 + a - 1, z1 - a + 1): g.set(x, y + h, z, T.b); g.set(x, t, z, T.b if x in (x0 + a - 1, x1 - a + 1) and z in (z0 + a - 1, z1 - a + 1) else 'diorite_wall[up=true]')
    if lamp: cupola(k, mx, mz, 2, t + 1, role, 5); [g.set(mx + dx, t, mz + dz, T.b) for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2) if abs(dx) + abs(dz) < 4]
    return t


def rose(k, x, y, z, f, r=4):
    """A rose window: glass in petals, a hub, a ring of stone that stands out."""
    g, T = k.g, Mat('trim'); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for a in range(-r - 1, r + 2):
        for b in range(-r - 1, r + 2):
            d = math.hypot(a, b); p = (x + sx * a, y + b, z + sz * a); o = (p[0] + dx, p[1], p[2] + dz); i = (p[0] - dx, p[1], p[2] - dz)
            if d <= r + .3:
                an = math.atan2(b, a) * 8 / math.tau % 1; bar = d < .8 or min(an, 1 - an) * math.tau / 8 * d < .42 and d > 1.6
                g.set(*p, T.b if bar else ('blue_stained_glass' if d > r * .55 else 'yellow_stained_glass')); g.set(*i, AIR) if g.get(*i) else None
            elif d <= r + 1.35: g.put(*o, T.b); g.set(*p, T.b)


def twelve(k, cx, cz, r, y0, floors, top, skip, h=6, n=8, a0=22.5):
    """The windows of a round tower: one over the other on each axis that looks out, a belt at each floor."""
    g, T = k.g, Mat('trim'); D = metric('round')
    for f in [y0] + list(floors):
        for i in range(n):
            an = a0 + i * 360 / n
            if not skip(an % 360) and f + 3 + h < top - 3: k.slot(cx, cz, r, f + 3, h, an, D, '#glass', T)
    for f in list(floors) + [top - 4]:
        for dx in range(-r - 2, r + 3):
            for dz in range(-r - 2, r + 3):
                d = D(dx, dz)
                if r + .32 < d <= r + 1.32: g.put(cx + dx, f, cz + dz, T.up(OPP[outward(dx, dz)])); g.put(cx + dx, f + 1, cz + dz, T.sb()) if f < top - 4 and g.empty(cx + dx, f + 2, cz + dz) else None
