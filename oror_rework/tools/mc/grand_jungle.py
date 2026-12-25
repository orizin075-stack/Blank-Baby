"""grand_jungle.py (r114): the temple of the jungle after Angkor Wat and the Bayon: a causeway between rails of stone over a broad moat, a gate under a tower, three galleries one above another, steep stairs, and on top five towers like buds of
the lotus; the wood has begun to take it back - roots over the walls, moss in the joints, vines."""
from grandkit import *  # noqa: F401,F403

C = 50


def jungle(P):
    k = Castle('keep', P, 71, work='lintel bracket frieze blind', niche=('sandstone_wall', None), frieze=('orange_glazed_terracotta gold_block', dict(lay='two')),
               wall=('stone_bricks mossy_stone_bricks', dict(foot=3)),
               base=('stone_bricks mossy_stone_bricks', dict(foot=2)),
               trim=('smooth_sandstone sandstone', dict()),
               roof=('tuff_bricks', dict()),
               gold=('gold_block', dict()), rose=('polished_granite granite', dict(foot=2)), tile=('acacia_planks mangrove_planks', dict(course=4)), floor=('polished_andesite', dict(foot=0)), beam=('jungle_planks', dict()), glass=('lime_stained_glass_pane', dict()),
               pave=('polished_andesite mossy_stone_bricks', dict(lay='tile')))
    k.stains = ('orange', 'yellow', 'lime', 'red'); k.hangs = (8, 'orange_wool', 'yellow_wool', 'gold_block')
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof')
    # ------------------------------------------------------------------------------------ the moat round three sides, its banks in steps
    for x in range(6, 95):
        for z in range(6, 98):
            d = min(x - 6, 94 - x, 97 - z)
            if d < 9 and not abs(x - C) <= 4:
                g.set(x, 0, z, '#base' if d in (0, 8) else 'water[level=0]'); k.floors[(x, z)] = 0
                if d == 0 and (x + z) % 4 == 0: g.set(x, 1, z, T.b)
                if 1 < d < 7 and (x * 7 + z * 13) % 23 == 0: g.set(x, 1, z, 'lily_pad')
            elif d >= 9: g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    for z in range(86, 100):                                            # the causeway, a rail of stone to either hand
        for q in range(-4, 5):
            g.set(C + q, 0, z, '#pave'); k.floors[(C + q, z)] = 0
            if abs(q) == 4: g.set(C + q, 1, z, T.b if z % 3 == 0 else T.wl if False else 'mossy_stone_brick_wall'); g.set(C + q, 2, z, T.b)
    for s in (-1, 1):                                                   # at its head two pillars with a lotus bud on each
        for y in range(0, 7):
            w = 1 if y in (0, 1, 5) else 0
            for a in range(-w, w + 1):
                for b in range(-w, w + 1): g.set(C + s * 6 + a, y, 97 + b, (T.b if y < 2 else T.up(OPP[outward(a, b)]) if (a or b) else T.b)) if not (w and y == 5 and abs(a) + abs(b) == 2) else None
        g.set(C + s * 6, 6, 97, T.b); g.set(C + s * 6, 7, 97, 'gold_block'); g.set(C + s * 6, 8, 97, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # ------------------------------------------------------------------------------------ the gate, the outer gallery
    A = 3
    for a, b, c, d in ((17, 80, 83, 86), (17, 12, 23, 86), (77, 12, 83, 86)): gallery(k, a, b, c, d, 0, A, 7)
    gopura(k, C, 83, 0, 6, 26, gate=True)
    for x, z in ((20, 83), (80, 83)): bud(k, x, z, 4, 0, 7, 16)
    for x, z in ((20, 48), (80, 48)): gopura(k, x, z, 0, 4, 18, gate=False)
    # ------------------------------------------------------------------------------------ the first court: two libraries, two pools
    for s in (-1, 1):
        pool(k, C + s * 16, 71, 6, 4); library(k, C + s * 17, 60, s) if False else None
        k.tree(C + s * 9, 76, 0, 'palm', 9, 3); k.tree(C + s * 23, 76, 0, 'palm', 8, 3); k.tree(C + s * 9, 64, 0, 'palm', 8, 3)
    for z in (76, 70, 64): k.lamp(C - 4, z, 0, 2); k.lamp(C + 4, z, 0, 2)
    # ------------------------------------------------------------------------------------ the second terrace and its gallery
    B1, B2 = 7, 17
    step(k, C - 25, 14, C + 25, 58, 0, B1, 3)
    for a, b, c, d in ((C - 25, 52, C + 25, 58), (C - 25, 14, C - 19, 58), (C + 19, 14, C + 25, 58), (C - 25, 14, C + 25, 19)): gallery(k, a, b, c, d, B1, 0, 6)
    stair(k, C, 58 + B1, 0, B1, 'north', 3); porch(k, C, 58, B1, 4, 9)
    for q in range(-2, 3):
        for z in range(50, 60): [g.set(C + q, B1 + h, z, AIR) for h in range(1, 6 - (abs(q) == 2))]
    for x, z in ((C - 22, 55), (C + 22, 55), (C - 22, 17), (C + 22, 17)): bud(k, x, z, 4, B1, 7, 17)
    # ------------------------------------------------------------------------------------ the third: the mountain
    step(k, C - 15, 22, C + 15, 46, B1, B2, 5)
    stair(k, C, 46 + B2 - B1, B1, B2 - B1, 'north', 3)
    for q in range(-3, 4):
        for z in range(42, 48): [g.set(C + q, B2 + h, z, AIR) for h in range(1, 7)]
    for a, b, c, d in ((C - 15, 41, C + 15, 46), (C - 15, 22, C - 10, 46), (C + 10, 22, C + 15, 46), (C - 15, 22, C + 15, 27)): gallery(k, a, b, c, d, B2, 0, 6)
    for x, z in ((C - 12, 43), (C + 12, 43), (C - 12, 25), (C + 12, 25)): bud(k, x, z, 4, B2, 8, 21)
    porch(k, C, 46, B2, 3, 8)
    for q in range(-1, 2):
        for z in range(39, 49): [g.set(C + q, B2 + h, z, AIR) for h in range(1, 5)]
    bud(k, C, 34, 7, B2, 13, 34, great=True)
    for f, (dx, dz) in DIRS.items():                                    # four short halls from the great tower to the gallery
        for o in range(6, 12 if dx else 9):
            for q in range(-2, 3):
                x, z = C + dx * o + abs(dz) * q, 34 + dz * o + abs(dx) * q
                for h in range(1, 8): g.set(x, B2 + h, z, (W.b if abs(q) == 2 and (o % 3 or h < 2) else AIR) if h < 6 else (R.b if abs(q) < 2 or h == 6 else None) if h == 6 or abs(q) < 2 else None)
                g.set(x, B2 + 8, z, R.sb()) if abs(q) < 1 else None
    within(k, P, B2)
    # ------------------------------------------------------------------------------------ the wood
    banyan(k, 28, 70, 0, 14, 8); banyan(k, 74, 24, 0, 12, 7); banyan(k, 26, 30, 0, 11, 6)
    for x, z, h in ((28, 18, 9), (72, 70, 10), (30, 46, 8), (70, 44, 9)): k.tree(x, z, 0, 'palm', h, 3)
    grown(k)
    for p, s in list(g.c.items()):
        x, y, z = p
        if abs(x - C) <= 20 and 18 <= z <= 52 and y > B1 and s.split('|')[0] in ('#wall', '#base', '#roof'): g.c[p] = '#rose' + s[s.index('|'):] if '|' in s else '#rose'
        elif s.startswith('#roof') and y > 3: g.c[p] = '#tile' + s[5:]
        if s == '#trim' and y > B2 + 9 and (x + z) % 2 == 0 or s == '#trim' and y > 9 and (x + z) % 4 == 0 and max(abs(x - C), abs(z - 48)) > 24: g.c[p] = '#gold'
    k.gate = dict(z=88, half=1, y=(1, 6), under=(90, 96), x=C); k.start = (C, 1, 97)
    k.gunstand(30, A + 8, 83, 1) if False else None
    for s in (-1, 1):
        x, z = C + s * 11, 90 - 6
    for s in (-1, 1): stand(k, C + s * 14, 78, 0)
    return k


def stand(k, x, z, y):
    g = k.g; T = Mat('trim')
    for v in range(1, 4):
        for a in range(-2, 3):
            for b in range(-2, 3): g.set(x + a, y + v, z + b, T.b if max(abs(a), abs(b)) < 2 or v < 3 and False else T.st(OPP[outward(a, b)]) if v == 1 else None) if max(abs(a), abs(b)) < 2 or v == 1 else None
    k.gunstand(x, y + 3, z, 1)


def step(k, x0, z0, x1, z1, y0, y1, n):
    """A foot in n drawn-in steps, each with its mouldings: base, waist, lip."""
    g = k.g; W, T, BS = Mat('base'), Mat('trim'), Mat('wall'); h = (y1 - y0) / n
    for i in range(n):
        a, b = y0 + round(i * h), y0 + round((i + 1) * h); o = n - 1 - i
        for y in range(a + (1 if i or y0 else 0), b + 1):
            wst = 1 if b - a > 2 and a + 1 < y < b else 0
            for x in range(x0 - o, x1 + o + 1):
                for z in range(z0 - o, z1 + o + 1):
                    d = min(x - x0 + o, x1 + o - x, z - z0 + o, z1 + o - z)
                    if d < 7 or y == y1:
                        if d < wst: continue
                        g.set(x, y, z, '#pave' if y == y1 and d else T.b if y in (a + 1, b) and d < 2 else BS.b if d < 3 else W.b)
                    elif g.empty(x, y, z): g.set(x, y, z, W.b)
                    if y == y1: k.floors[(x, z)] = y1


def stair(k, x, z, y, n, f, half):
    """Steep, between stepped cheeks with a cap on each step."""
    g = k.g; T, W = Mat('trim'), Mat('wall'); s = 1 if f == 'south' else -1
    for i in range(n):
        for q in range(-half - 1, half + 2):
            zz = z + s * i
            if abs(q) <= half:
                g.set(x + q, y + i + 1, zz, T.st(f)); [g.set(x + q, h, zz, W.b) for h in range(y + 1, y + i + 1)]; [g.set(x + q, y + i + h, zz, AIR) for h in range(2, 8)]
            else:
                t = y + 1 + (i // 3 + 1) * 3; [g.set(x + q, h, zz, W.b if h < min(t, y + n + 1) else T.b) for h in range(y + 1, min(t, y + n + 1) + 1)]
                if i % 3 == 0 and t < y + n: g.set(x + q, min(t, y + n + 1) + 1, zz, T.b); g.set(x + q, min(t, y + n + 1) + 2, zz, T.sb())


def gallery(k, x0, z0, x1, z1, y, foot, h):
    """A long vaulted walk: a wall behind, square columns before, a roof of stone in the curve of a hull with a comb of points."""
    g = k.g; W, T, R = Mat('wall'), Mat('trim'), Mat('roof'); ax = 'x' if x1 - x0 >= z1 - z0 else 'z'; Y = y + foot
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for v in range(1 if y == 0 else 0, foot + 1): g.set(x, y + v, z, Mat('base').b if v < foot else '#pave') if foot else None
            if foot == 0 and y: g.set(x, Y, z, '#pave')
            for v in range(1, h + 1):
                a = x if ax == 'x' else z; s = AIR
                if d == 0: s = T.b if v in (h, 1) else W.b if a % 3 == 0 or min(x - x0, x1 - x) < 1 and min(z - z0, z1 - z) < 1 else ('stone_brick_wall' if v < 3 and a % 3 == 1 else 'stone_brick_wall' if v < 3 else AIR) if v < h - 1 else T.up('north') if False else W.b
                g.set(x, Y + v, z, s)
    u0, u1, v0, v1 = (x0, x1, z0, z1) if ax == 'x' else (z0, z1, x0, x1); m = (v0 + v1) / 2; w = (v1 - v0) / 2 + 1; H = {}
    for u in range(u0 - 0, u1 + 1):
        for v in range(v0 - 1, v1 + 2):
            t = abs(v - m) / w; hh = 1 + 4.6 * max(0, 1 - t ** 2.1) ** .8; H[(u, v) if ax == 'x' else (v, u)] = hh
    k.field(H, 'roof', Y + h)
    for u in range(u0, u1 + 1):
        for v in {math.floor(m), math.ceil(m)}:
            x, z = (u, v) if ax == 'x' else (v, u); t = max((q for q in range(Y + h, Y + h + 8) if not g.empty(x, q, z)), default=Y + h)
            if u % 2 == 0: g.set(x, t + 1, z, 'mossy_stone_brick_wall')
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(-1, n + 2):
            if foot: x, z = at(q, 1); g.put(x, y + 1, z, T.b); g.put(x, y + foot, z, T.st(OPP[f])) if foot > 2 else None; g.put(x, y + 2, z, Mat('base').b) if foot > 2 else None


def bud(k, cx, cz, r, y, h, t, great=False):
    """A tower like a lotus not yet open: a cross-shaped body with false doors under gables, then ring on ring of leaves, swelling and drawing in, a crown of gold."""
    g = k.g; W, T, R = Mat('wall'), Mat('trim'), Mat('roof'); D = metric('oct')
    for v in range(0, h + 1):
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                a, b = abs(dx), abs(dz); inside = max(a, b) <= r and a + b <= r * 2 - 1 or max(a, b) == r + 1 and min(a, b) <= max(1, r - 3)
                if not inside: continue
                core = max(a, b) <= r - 2
                g.set(cx + dx, y + v, cz + dz, ('#floor' if v == 0 else AIR if v < h else W.b) if core else T.b if v in (0, 1, h) else W.b)
    for f, n, at in k.sides(cx - r - 1, cz - r - 1, cx + r + 1, cz + r + 1):
        m = n // 2; w = 1 if r < 6 else 2; dh = min(h - 4, 5 if r < 6 else 8)
        for q in range(-w - 1, w + 2):
            for v in range(1, dh + 2):
                x, z = at(m + q, 0); x2, z2 = at(m + q, -1); x3, z3 = at(m + q, -2)
                if abs(q) <= w and v <= dh - (abs(q) == w and w > 1): [g.set(a, y + v, b, AIR) for a, b in ((x, z), (x2, z2), (x3, z3), at(m + q, -3))]
                elif v <= dh + 1: g.set(x, y + v, z, T.b)
        for i in range(w + 3):                                          # the pediment, flame-shaped
            for q in range(-(w + 2 - i), w + 3 - i): x, z = at(m + q, 1); g.put(x, y + dh + 1 + i, z, T.b if abs(q) == w + 2 - i else W.b if i < w + 1 else '#gold')
        x, z = at(m, 1); g.set(x, y + dh + w + 4, z, T.wl) if False else g.set(x, y + dh + w + 4, z, 'mossy_stone_brick_wall')
    n = max(4, round(t / 4)); st = t / n; prev = r + .6
    for i in range(n):
        u = i / n; q = (r + .9) * (1 - u ** 1.75) ** .78; a = y + h + 1 + round(i * st); b = y + h + round((i + 1) * st)
        for v in range(a, b + 1):
            e = q - (.9 if v == b else 0) + (.35 if v == a else 0)
            for dx in range(-r - 2, r + 3):
                for dz in range(-r - 2, r + 3):
                    d = D(dx, dz)
                    if d <= e + .32: g.set(cx + dx, v, cz + dz, (T.b if v == a else R.b) if d > e - 1.7 or v == b and i == n - 1 else AIR)
        for j in range(8 if q < 5 else 16):                              # the leaves standing round each ring
            an = j * 2 * math.pi / (8 if q < 5 else 16); x, z = round(cx + math.cos(an) * (q + .2)), round(cz + math.sin(an) * (q + .2)); f = outward(math.cos(an), math.sin(an))
            if D(x - cx, z - cz) <= q + 1: g.set(x, a, z, T.b); g.set(x, a + 1, z, T.b if st > 3 else T.st(OPP[f])); g.set(x, a + 2, z, T.st(OPP[f])) if st > 3 else None
    top = y + h + t
    for v in range(1, 3): [g.set(cx + a, top + v, cz + b, '#gold' if great else T.b) for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) <= 2 - v]
    g.set(cx, top + 3, cz, 'gold_block'); g.set(cx, top + 4, cz, 'gold_block' if great else 'lightning_rod[facing=up,powered=false,waterlogged=false]'); g.set(cx, top + 5, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]') if great else None


def gopura(k, cx, cz, y, r, h, gate):
    """A tower over a gate: on each side a balustered window under a pediment, a lotus on its head."""
    g = k.g; W, T = Mat('wall'), Mat('trim')
    for v in range(1 if y == 0 else 0, h + 1):
        q = r + (1 if v < 3 else 0) - (1 if v > h - 3 else 0)
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1):
                if abs(dx) + abs(dz) <= q * 2 - (1 if v < h - 6 else 2): g.set(cx + dx, y + v, cz + dz, W.b if max(abs(dx), abs(dz)) >= q - 1 or v == h or v == 9 else '#floor' if v == 0 else AIR)
    g.box(cx - r, y, cz - r, cx + r, y, cz + r, '#pave') if y == 0 else None
    fy = y + h - 13
    for f, n, at in k.sides(cx - r, cz - r, cx + r, cz + r):
        m = n // 2
        def put(q, v, o, s):
            x, z = at(m + q, o); g.set(x, fy + v, z, s)
        w = 3 if r > 5 else 2; a_, b_ = (('east', 'west') if f in ('north', 'south') else ('south', 'north'))
        for v in range(0, 8):                                           # a window with stone balusters between two pilasters (as in every gallery at Angkor)
            for q in range(-w, w + 1):
                if abs(q) == w: put(q, v, 1, T.b if v in (0, 1, 7) else W.b)
                elif v in (0, 7): put(q, v, 1, T.b)
                elif abs(q) < w: put(q, v, 0, T.b if v in (1, 6) else 'stone_brick_wall'); put(q, v, -1, W.b) if 1 < v < 6 else None
        for q in range(-w - 1, w + 2): put(q, 8, 1, T.b); put(q, 8, 2, T.sb('top')); put(q, 0, 2, T.up(OPP[f]))
        for v, hw in ((9, w), (10, w - 1), (11, max(0, w - 2)), (12, 0)):    # the pediment over it, its sides rising to a point, a gilded boss in the middle
            for q in range(-hw, hw + 1): put(q, v, 1, (T.st(a_ if q < 0 else b_) if hw else T.sb()) if abs(q) == hw and (q or not hw) else W.b)
        put(0, 9, 2, 'gold_block'); put(-w - 1, 9, 1, T.sb()); put(w + 1, 9, 1, T.sb())
    top = y + h
    for i, q in enumerate((r, r - 1, r - 1, r - 2, r - 3, r - 4)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if metric('oct')(dx, dz) <= q + .3 and q >= 0: g.set(cx + dx, top + 1 + i, cz + dz, T.b if i % 2 == 0 else Mat('roof').b)
    g.set(cx, top + 6, cz, 'gold_block'); g.set(cx, top + 7, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    if gate:
        for q in range(-2, 3):
            for z in range(cz - r - 3, cz + r + 4): [g.set(cx + q, y + v, z, AIR) for v in range(1, 8 - abs(q))]; g.set(cx + q, y, z, '#pave')
        for z in (cz + r + 1, cz - r - 1):
            for q in range(-3, 4):
                for v in range(1, 9):
                    if abs(q) == 3 and v < 6 or 8 - abs(q) <= v <= 9 - abs(q): g.set(cx + q, y + v, z, T.b)
        for s in (-1, 1): g.set(cx + s * 2, y + 4, cz, lantern(k.P['lamp'], True)) if not g.empty(cx + s * 2, y + 5, cz) else None


def porch(k, cx, z, y, half, h):
    """Columns and a steep flame-shaped gable before a way in."""
    g = k.g; T, W = Mat('trim'), Mat('wall')
    for s in (-1, 1): k.pillars([(cx + s * half, z + 1), (cx + s * half, z - 3)], y + 1, y + h - 2)
    for i in range(half + 2):
        for q in range(-(half + 1 - i), half + 2 - i): [g.set(cx + q, y + h - 1 + i, zz, T.b if abs(q) == half + 1 - i or i == 0 else W.b) for zz in (z + 1, z)]; [g.put(cx + q, y + h - 1 + i, zz, Mat('roof').b) for zz in (z - 1, z - 2, z - 3)]
    g.set(cx, y + h + half + 1, z + 1, 'gold_block'); g.set(cx, y + h + 1, z + 2, 'gold_block')


def pool(k, cx, cz, a, b):
    g = k.g; T = Mat('trim')
    for x in range(cx - a, cx + a + 1):
        for z in range(cz - b, cz + b + 1):
            d = min(a - abs(x - cx), b - abs(z - cz)); g.set(x, 0, z, T.b if d == 0 else 'water[level=0]'); g.set(x, 1, z, AIR if d else (T.sb() if (x + z) % 2 else AIR))
            if d and (x * 5 + z * 3) % 13 == 0: g.set(x, 1, z, 'lily_pad')


def library(k, cx, cz, s): pass


def banyan(k, x, z, y, h, r):
    """The great fig that holds the stones: many stems, roots creeping out, a broad crown with hanging vines."""
    g, R = k.g, k.g.rng; lv = S('jungle_leaves', distance='1', persistent='true', waterlogged='false'); wd = 'jungle_wood[axis=y]'
    for i in range(7):
        a = i * .9; L = 1.3 + R.random(); [g.set(x + math.cos(a) * L * (1 - v / h * .5), y + v, z + math.sin(a) * L * (1 - v / h * .5), wd) for v in range(1, h)]
    for i in range(11):                                                 # roots, over whatever is there
        a = i * .57 + R.random() * .3; L = r * (.8 + .7 * R.random()); px, pz = x, z
        for t in range(1, int(L) + 2):
            px, pz = round(x + math.cos(a + math.sin(t * .8) * .18) * t), round(z + math.sin(a + math.sin(t * .8) * .18) * t); top = max((q for q in range(y, y + 14) if not g.empty(px, q, pz) and 'leaves' not in g.get(px, q, pz)), default=y)
            if top - y < 9 and not (g.get(px, top, pz) or '').startswith('minecraft:water') and abs(px - C) > 5: g.set(px, top + 1, pz, wd if t < L * .6 else 'hanging_roots[waterlogged=false]' if False else 'jungle_wood[axis=x]' if t < L * .85 else 'moss_carpet')
    for i in range(6):
        a = i * 1.05; ex, ez = x + math.cos(a) * r * .75, z + math.sin(a) * r * .75
        for t in range(6): g.set(x + (ex - x) * t / 5, y + h - 2 + t * .5, z + (ez - z) * t / 5, wd)
        for dx in range(-4, 5):
            for dy in range(-2, 3):
                for dz in range(-4, 5):
                    if (dx / 3.8) ** 2 + (dy / 2.2) ** 2 + (dz / 3.8) ** 2 <= 1 and R.random() < .92: g.put(round(ex) + dx, y + h + 1 + dy, round(ez) + dz, lv)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dy in range(-1, 4):
                if (dx / (r * .8)) ** 2 + (dy / 3.) ** 2 + (dz / (r * .8)) ** 2 <= 1 and R.random() < .92: g.put(x + dx, y + h + 2 + dy, z + dz, lv)


def grown(k):
    """Vines down what faces outward, moss and ferns where one does not walk."""
    g, R = k.g, k.g.rng; K = [q for q, s in g.c.items() if s[0] == '#' and '|' not in s and s[1:] in ('wall', 'roof', 'base')]; L = lattice(77); A = np.array(K); v = cloud(L, A[:, 0], A[:, 1], A[:, 2], 7)
    for (x, y, z), a in zip(K, v):
        if a < .7 or y < 3: continue
        for f, (dx, dz) in DIRS.items():
            if R.random() < .5 and (x + dx, y, z + dz) not in g.c:
                n = R.randint(1, 5)
                for q in range(n):
                    if (x + dx, y - q, z + dz) in g.c or y - q < 1: break
                    b = g.get(x, y - q, z)
                    if q and (b is None or b == AIR): break
                    g.set(x + dx, y - q, z + dz, 'vine[east=%s,north=%s,south=%s,up=false,west=%s]' % tuple(str(OPP[f] == d).lower() for d in ('east', 'north', 'south', 'west')))
    for x in range(17, 84):
        for z in range(12, 86):
            if g.empty(x, 1, z) and (g.get(x, 0, z) or '').startswith('#pave') and abs(x - C) > 5:
                r = R.random()
                if r < .05: g.set(x, 1, z, 'fern')
                elif r < .09: g.set(x, 1, z, 'moss_carpet')
                elif r < .1: g.set(x, 1, z, 'flowering_azalea')


def within(k, P, y):
    """In the great tower the seat before a gilded image, lamps, the chests in the niches."""
    g = k.g; cz = 34; T = Mat('trim')
    for dx in range(-4, 5):
        for dz in range(-4, 5): g.set(C + dx, y, cz + dz, 'gold_block' if (dx, dz) in ((0, 0),) else 'polished_andesite' if (dx + dz) % 2 else 'smooth_sandstone'); [g.set(C + dx, y + v, cz + dz, AIR) for v in range(1, 11)]
    k.throne(C, y, cz - 2, 'south', 1, 2, cloth='lime_wool', back=6); k.carpet(C, cz + 1, C, 48, y + 1, 'green_wool')
    for s in (-1, 1): k.chest(C + s * 4, y + 1, cz - 4, 'south'); g.set(C + s * 4, y + 1, cz + 3, 'gold_block'); g.set(C + s * 4, y + 2, cz + 3, lantern(P['lamp']))
    k.chandelier(C, y + 12, cz + 1, 3)
    for s in (-1, 1): k.chest(C + s * 22, 8, 36, 'east' if s < 0 else 'west'); k.chest(C + s * 13, y + 1, 34, 'west' if s < 0 else 'east')


CASTLES = {'folk_jungle': jungle}
