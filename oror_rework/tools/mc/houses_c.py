"""houses_c.py (r113): the camps and towns of the dark, of the ash and of the ice."""
from housekit import *  # noqa: F401,F403
from houses_a import bastion, butts


# =========================================================================================== the dark: crooked and pointed
def dark(P):
    out = []; P = dict(P, base=('cobbled_deepslate', 'deepslate_bricks', 'cobbled_deepslate', 'cracked_deepslate_bricks'), roof='deepslate_tiles', roofst='deepslate_tile_stairs', roofslab='deepslate_tile_slab', glass='purple_stained_glass_pane', wall='spruce_planks')
    O = 'dark_oak_log[axis=y]'
    def frame(b, win=(), stone=0, fill=None):
        g = b.g
        def w(k, n, v, H, f, cor):
            m = k - n // 2
            if v <= stone:
                return b.P['trim'] if cor else b.base()
            if cor:
                return O
            if v == H:
                return 'dark_oak_log[axis=%s]' % ('x' if f in ('north', 'south') else 'z')
            if ((f, m) in win or (None, m) in win) and v - stone in (1, 2, 3) and v < H and (H - stone > 3 or v - stone < 3):
                return 'orange_stained_glass_pane'
            return O if m % 3 == 2 else (fill or g.rng.choice(('tuff', 'tuff', 'tuff', 'polished_tuff')))
        return w
    def witch(b, x0, z0, x1, z1, y, axis, bend=1, st=3):
        """A roof like a hat: steep, hollow in its sides, its tip bent over."""
        g = b.g; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); at = (lambda u, yy, v: (u, yy, v)) if axis == 'x' else (lambda u, yy, v: (v, yy, u)); m = (v0 + v1) // 2; w = m - v0 + 1
        F = {('x', -1): 'south', ('x', 1): 'north', ('z', -1): 'east', ('z', 1): 'west'}; hs = [0]
        for d in range(1, w + 1):
            hs.append(hs[-1] + (1 if d == 1 else 2 if d < w - 1 else st))
        for u in range(u0 - 1, u1 + 2):
            for s in (-1, 1):
                for d in range(0, w):
                    v = m + s * (w - d); lo, hi = hs[d], hs[d + 1]
                    for q in range(lo, hi):
                        g.set(*at(u, y + q, v), stair(b.P['roofst'], F[(axis, s)]) if q == hi - 1 else b.P['roof'])
                    if u in (u0, u1) and d:
                        for q in range(0, lo):
                            g.set(*at(u, y + q, v), 'orange_stained_glass_pane' if False else 'tuff')
                    elif u0 < u < u1 and d:
                        for q in range(0, lo):
                            g.set(*at(u, y + q, v), AIR)
            top = hs[-1]
            for q in range(0, top + 1):
                g.set(*at(u, y + q, m), b.P['roof'] if q >= top - 1 else 'orange_stained_glass_pane' if u in (u0, u1) and 2 <= q <= 4 else 'tuff' if u in (u0, u1) else AIR) if u0 <= u <= u1 or q >= top - 1 else None
            g.set(*at(u, y + top + 1, m), SL(b.P['roofslab']))
        e = u1 + 1 if bend > 0 else u0 - 1; p = at(e, y + hs[-1] + 1, m); g.set(*p, b.P['roof']); q = at(e + bend, y + hs[-1] + 1, m); g.set(*q, stair(b.P['roofst'], ('west' if bend > 0 else 'east') if axis == 'x' else ('north' if bend > 0 else 'south'), 'top')); g.set(*at(e, y + hs[-1] + 2, m), SL(b.P['roofslab']))
        return y + hs[-1]
    # a tent of black cloth on crossed poles
    b = Home('home_1', P); g = b.g
    for x in range(10, 19):
        for z in range(10, 18):
            g.set(x, 0, z, g.rng.choice(('coarse_dirt', 'dark_oak_planks', 'spruce_planks')))
    for i, h2 in enumerate((1, 3, 4, 5)):
        for z in range(10, 18):
            for x in (10 + i, 18 - i):
                for y in range(1 if i == 0 else (1, 1, 3, 4)[i] + 1 - (i == 1), h2 + 1):
                    g.set(x, y, z, 'black_wool' if (z % 4 or i) and g.rng.random() < .8 else 'gray_wool')
    for z in range(9, 19):
        g.set(14, 6, z, 'dark_oak_log[axis=z]')
    for z in (9, 18):
        for q in (-1, 1):
            g.set(14 + q, 7, z, 'dark_oak_fence'); g.set(14 + q * 2, 8, z, 'dark_oak_fence') if False else None
    for x in range(11, 18):
        for y in range(1, 6):
            if is_open(g.get(x, y, 10)):
                g.set(x, y, 10, 'purple_wool' if x == 14 and y in (2, 3) else 'gray_wool')
    for x, z in ((8, 12), (20, 12), (8, 16), (20, 16)):
        g.set(x, 0, z, 'coarse_dirt'); g.set(x, 1, z, 'dark_oak_fence')
    b.start = (14, 1, 17); b.keepoff |= {(14, 1, z) for z in range(14, 18)}; out.append((b, b.fit([('bed', 'low', 2), ('chest', 'low', 1), ('barrel', 'low', 1)])))
    # a crooked house: each floor set a step aside
    b = Home('home_2', P); g = b.g; b.walls(11, 11, 17, 17, 0, 4, frame(b, {('west', 0), ('east', 0)}, 4)); b.walls(11, 10, 18, 18, 4, 9, frame(b, {('south', -2), ('south', 1), ('north', 0), ('east', 0), ('west', 0)}), foot=0); b.walls(10, 10, 17, 18, 9, 13, frame(b, {('south', -2), ('south', 2), ('west', 0), ('east', 0)}), foot=0)
    for x in range(10, 19):
        for z in (10, 18):
            for y in (4, 9):
                if is_open(g.get(x, y, z)) or 'planks' in g.get(x, y, z):
                    g.set(x, y, z, 'dark_oak_log[axis=x]')
            if is_open(g.get(x, 3, z)) and x > 10:
                g.set(x, 3, z, stair('dark_oak_stairs', 'south' if z == 10 else 'north', 'top'))
    for z in range(10, 19):
        g.set(18, 4, z, 'dark_oak_log[axis=z]'); g.set(10, 9, z, 'dark_oak_log[axis=z]'); g.set(18, 9, z, 'dark_oak_log[axis=z]'); g.set(11, 4, z, 'dark_oak_log[axis=z]')
    witch(b, 10, 10, 17, 18, 14, 'z', 1); b.door(14, 1, 17); b.up(16, 12, 0, 4, 'south'); b.up(12, 11, 4, 9, 'south'); b.smoke(19, 14, 9, 21, ('cobbled_deepslate',)); g.set(19, 8, 14, stair('cobbled_deepslate_stairs', 'west', 'top')); b.sign(10, 7, 18, 'south', 'purple_wool') if False else None; out.append((b, b.fit(SETS['home_2'])))
    # two hats, a dead garden behind iron
    b = Home('home_3', P); g = b.g; b.walls(10, 10, 16, 18, 0, 4, frame(b, {('west', -2), ('west', 2)}, 2)); b.walls(9, 10, 17, 18, 4, 8, frame(b, {('south', -2), ('south', 2), ('west', 0), ('north', 0)}), foot=0)
    for z in range(10, 19):
        g.set(9, 4, z, 'dark_oak_log[axis=z]'); g.set(17, 4, z, 'dark_oak_log[axis=z]')
    b.walls(16, 11, 23, 16, 0, 5, frame(b, {('south', 2), ('north', 0), ('east', 0)}, 1), keep=True); b.clear(16, 1, 12, 16, 3, 14); witch(b, 16, 11, 23, 16, 6, 'x', 1, 2) if False else b.h.gable(18, 11, 23, 16, 6, 'x', 'tuff', 2, 1, True); witch(b, 9, 10, 17, 18, 9, 'z', -1); b.door(13, 1, 18); b.up(11, 11, 0, 4, 'south')
    for x in range(18, 26):
        for z in range(17, 23):
            g.set(x, 0, z, g.rng.choice(('coarse_dirt', 'podzol[snowy=false]', 'soul_soil')))
            if x == 25 or z == 22:
                g.set(x, 1, z, 'iron_bars'); g.set(x, 2, z, 'iron_bars') if (x + z) % 3 == 0 else None
    for x, z in ((20, 19), (22, 20), (20, 21)):
        g.set(x, 1, z, 'cobbled_deepslate_wall'); g.set(x, 1, z + 0, 'mossy_cobblestone_slab[type=bottom,waterlogged=false]') if x == 22 else None
    for y in range(1, 5):
        g.set(24, y, 18, O)
    for dx, dy, dz in ((-1, 4, 0), (-2, 5, 0), (0, 5, 1), (1, 3, 0), (0, 5, 0), (0, 6, 1)):
        g.set(24 + dx, dy, 18 + dz, 'dark_oak_wood[axis=y]')
    out.append((b, b.fit(SETS['home_3'])))
    # the store: a cellar's mouth under a black gable, barred
    b = Home('store', P); g = b.g; b.walls(10, 10, 20, 18, 0, 5, lambda k, n, v, H, f, cor: b.P['trim'] if cor or v in (1, H) else 'iron_bars' if v in (3, 4) and (k - n // 2) % 4 == 2 and f != 'south' else b.base()); witch(b, 10, 10, 20, 18, 6, 'x', 1)
    b.hole(15, 1, 18, w=2, h=3)
    for x in range(12, 19):
        w = abs(x - 15)
        for y in range(1, 9 - w):
            g.set(x, y, 19, AIR if w < 2 and y < 4 or w == 0 and y == 4 else 'polished_blackstone_bricks' if w == 2 or y > 4 + 0 else b.base()) if w < 3 or y < 5 else None
        g.set(x, 9 - w, 19, stair('deepslate_tile_stairs', 'east' if x < 15 else 'west') if w else 'deepslate_tiles'); g.set(x, 0, 19, b.base())
    out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; b.walls(10, 10, 21, 16, 0, 5, frame(b, {('west', 0), ('north', 3), ('north', -3), ('south', -3)}, 3)); witch(b, 10, 10, 21, 16, 6, 'x', -1); b.hole(16, 1, 16, w=2, h=3)
    for x in range(10, 22):
        for z in range(17, 21):
            g.set(x, 0, z, b.base())
        for i, z in enumerate((20, 19, 18)):
            g.set(x, 3 + (i + 1) // 2, z, SL('deepslate_tile_slab', 'top' if i % 2 == 0 else 'bottom')) if 13 <= x <= 19 else None
    for x in (13, 19):
        for y in (1, 2):
            g.set(x, y, 20, 'dark_oak_fence')
    for y in range(0, 18):
        q = 1 if y < 12 else 0
        for x in range(23 - q, 23 + q + 1):
            for z in range(13 - q, 13 + q + 1):
                g.set(x, y, z, b.base())
    for dx, dz in DIRS.values():
        g.set(23 + dx, 12, 13 + dz, 'polished_blackstone_brick_wall')
    g.set(23, 18, 13, 'soul_campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); g.set(21, 1, 13, 'blast_furnace[facing=west,lit=true]'); g.set(14, 1, 18, 'anvil[facing=north]') if False else None; out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 15))))
    # the inn of the wicked: three crooked gables, windows like eyes
    b = Home('tavern', P); g = b.g; b.walls(10, 10, 26, 18, 0, 5, frame(b, {(None, -5), (None, 5), ('north', 0)}, 3)); b.walls(10, 9, 26, 19, 5, 10, frame(b, {(None, -6), (None, -4), (None, 4), (None, 6), (None, 0)}), foot=0)
    for x in range(10, 27):
        for z in (9, 19):
            g.set(x, 5, z, 'dark_oak_log[axis=x]'); g.set(x, 4, z, stair('dark_oak_stairs', 'south' if z == 9 else 'north', 'top')) if x % 4 == 2 else None
    b.h.gable(10, 9, 26, 19, 11, 'x', 'tuff', 1, 1, False)
    for cx, top in ((13, 2), (23, 3)):
        for z in range(15, 21):
            for q in range(-3, 4):
                y = 11 + (3 - abs(q)) * top
                for v in range(top):
                    if q:
                        g.set(cx + q, y + v - (top - 1), z, stair('deepslate_tile_stairs', 'east' if q < 0 else 'west') if v == top - 1 else 'deepslate_tiles')
                if q == 0:
                    for v in range(1, top):
                        g.set(cx, y - v, z, 'deepslate_tiles')
                if q == 0:
                    g.set(cx, y, z, 'deepslate_tiles'); g.set(cx, y + 1, z, SL('deepslate_tile_slab'))
                if z == 19 and abs(q) < 3:
                    for v in range(11, y - (top - 1 if q else 0)):
                        g.set(cx + q, v, z, 'orange_stained_glass_pane' if q == 0 and 12 <= v <= 14 else 'tuff')
                elif z < 19 and abs(q) < 3 and z > 15:
                    pass
    b.door(17, 1, 18, two=True); b.up(25, 11, 0, 5, 'south'); b.smoke(9, 13, 0, 21, ('cobbled_deepslate', 'deepslate_bricks')); b.sign(16, 4, 19, 'south', 'purple_wool')
    b.tables(((13, 16), (23, 15), (13, 13)), 1); out.append((b, b.fit(SETS['tavern'])))
    # the barrack: spikes along its back
    b = Home('barracks', P); g = b.g; b.walls(10, 10, 28, 17, 0, 6, lambda k, n, v, H, f, cor: b.P['trim'] if cor or v in (1, H) else 'orange_stained_glass_pane' if v in (3, 4, 5) and (k - n // 2) % 4 == 3 and 1 < k < n - 1 else b.base()); top = b.h.gable(10, 10, 28, 17, 7, 'x', lambda y: b.base(), 1, 1, False)
    for x in range(10, 29, 3):
        g.set(x, top + 1, 13, 'polished_blackstone_brick_wall'); g.set(x, top + 2, 13, 'polished_blackstone_brick_wall') if x % 2 == 0 else None
    for x in (10, 14, 24, 28):
        for z, f in ((18, 'north'),):
            for y in range(0, 6):
                g.set(x, y, z, b.base())
            g.set(x, 6, z, 'polished_blackstone_brick_wall'); g.set(x, 7, z, 'polished_blackstone_brick_wall')
    b.door(19, 1, 17); butts(b, (12, 16, 22, 26), 22); g.set(17, 4, 18, 'black_wool'); g.set(17, 5, 18, 'purple_wool'); g.set(21, 4, 18, 'black_wool'); g.set(21, 5, 18, 'purple_wool'); out.append((b, b.fit(SETS['barracks'])))
    # the watch: a spire with an eye of light
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 17):
        q = 3 if y < 9 else 2 if y < 15 else 3
        for x in range(C - q, C + q + 1):
            for z in range(C - q, C + q + 1):
                a, c = abs(x - C), abs(z - C)
                if max(a, c) < q:
                    g.set(x, y, z, b.base() if y == 0 else 'dark_oak_planks' if y in (8, 16) else AIR); continue
                k = x - C if c == q else z - C
                g.set(x, y, z, 'polished_blackstone_bricks' if a == c or y in (1, 8, 15, 16) else 'purple_stained_glass_pane' if k == 0 and (3 <= y <= 6 or 11 <= y <= 13) else b.base())
        if y == 9:
            for a in (-3, 3):
                for c in (-3, 3):
                    for v in range(3):
                        g.set(C + a, 9 + v, C + c, 'polished_blackstone_brick_wall')
    for x in range(C - 3, C + 4):
        for z in range(C - 3, C + 4):
            m = max(abs(x - C), abs(z - C)); cor = abs(x - C) == abs(z - C)
            for y in (17, 18, 19, 20):
                g.set(x, y, z, 'polished_blackstone_bricks' if m == 3 and (cor or y == 20) else 'polished_blackstone_brick_wall' if m == 3 and y == 17 else AIR)
    for i in range(15):
        q = 3.6 * (1 - i / 14.5) ** 1.1
        for x in range(C - 4, C + 5):
            for z in range(C - 4, C + 5):
                a, c = abs(x - C), abs(z - C)
                if a <= q + .3 and c <= q + .3 and a + c <= q * 1.7 + .4:
                    g.set(x, 21 + i, z, 'deepslate_tiles' if i % 5 else 'polished_blackstone_bricks')
    g.set(C, 36, C, 'polished_blackstone_brick_wall'); g.set(C, 37, C, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for a in (-3, 3):
        for c in (-3, 3):
            g.set(C + a, 21, C + c, 'polished_blackstone_brick_wall'); g.set(C + a, 22, C + c, 'polished_blackstone_brick_wall')
    b.door(C, 1, C + 3); b.up(C, C - 1, 0, 16, 'south')
    for y in range(1, 17):
        g.set(C, y, C - 2, b.base())
    g.set(C + 1, 20, C, 'soul_lantern[hanging=true,waterlogged=false]'); out.append((b, b.fit(SETS['tower'], False)))
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 7, C + 8):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, b.base()); tall = 9 if w < 4 else 13
            for y in range(1, tall):
                arch = y < 8 - w * 1.6 + (1.4 if w < 2 else 0) and w <= 2 or w <= 2 and y < 4
                edge = z in (18, 22) or w in (4, 7)
                if arch:
                    g.set(x, y, z, 'iron_bars' if z == 20 and y > 4 else AIR)
                elif w == 3 or w < 4 or edge or True:
                    g.set(x, y, z, 'polished_blackstone_bricks' if y in (1, tall - 1) or w in (4, 7) and z in (18, 22) else 'purple_stained_glass_pane' if w in (5, 6) and edge and z in (18, 22) and 5 <= y <= 8 and w == 5 else b.base())
            if w > 3:
                q = 12 - 0
                for i in range(6):
                    a, c = abs(w - 5.5), abs(z - 20)
                    if a <= 2 - i * .4 and c <= 2.4 - i * .45:
                        g.set(x, 13 + i, z, 'deepslate_tiles')
            elif z in (18, 22):
                g.set(x, 9, z, 'polished_blackstone_brick_wall' if x % 2 else 'deepslate_brick_slab[type=bottom,waterlogged=false]')
    for s in (-1, 1):
        [g.set(C + s * q, v, 20, 'polished_blackstone_brick_wall') for q in (5, 6) for v in range(15, 18 - (q == 6)) if is_open(g.get(C + s * q, v, 20))]; g.set(C + s * 3, 6, 23, 'purple_wool'); g.set(C + s * 3, 5, 23, 'black_wool'); g.set(C + s * 3, 4, 23, 'black_wool')
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'eight'))); g = b.g
    for a in (-4, 4):
        for c in (-1, 1):
            for v in range(3):
                g.set(20 + a, 10 + v, 20 + c * 1 - 2, 'polished_blackstone_brick_wall')
    return out


# =========================================================================================== the ash: blocks, ribs, fire
def ash(P):
    out = []; P = dict(P, base=('blackstone', 'polished_blackstone_bricks', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks'), trim='polished_blackstone', glass='orange_stained_glass', floor='polished_blackstone_bricks')
    Bz = 'basalt[axis=y]'
    def block(b, x0, z0, x1, z1, y, H, win=(), keep=False, rib=4, roof=True, batter=True):
        """Black stone between ribs of basalt, a skirt at its foot, slits with fire behind them, a heavy lip."""
        g = b.g
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if v in (1, HH):
                return 'polished_blackstone'
            if cor or m % rib == rib // 2:
                return Bz
            if ((f, m) in win or (None, m) in win) and v in (2, 3):
                return 'orange_stained_glass'
            return b.base()
        b.walls(x0, z0, x1, z1, y, y + H, w, foot=None if y == 0 else 0, keep=keep)
        if batter and y == 0:
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    if (x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)) and is_open(g.get(x, 1, z)):
                        g.set(x, 0, z, 'blackstone'); g.set(x, 1, z, stair('polished_blackstone_brick_stairs', OPP['west' if x == x0 - 1 else 'east' if x == x1 + 1 else 'north' if z == z0 - 1 else 'south'])) if not (x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)) else g.set(x, 1, z, 'polished_blackstone_brick_slab[type=bottom,waterlogged=false]')
        if roof:
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    ed = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                    if ed:
                        g.set(x, y + H, z, stair('polished_blackstone_brick_stairs', OPP['west' if x == x0 - 1 else 'east' if x == x1 + 1 else 'north' if z == z0 - 1 else 'south'], 'top')) if is_open(g.get(x, y + H, z)) else None
                    else:
                        g.set(x, y + H, z, 'polished_blackstone_bricks'); g.set(x, y + H + 1, z, AIR)
    def vault(b, x0, z0, x1, z1, y, axis, mat='nether_bricks', rib='red_nether_bricks'):
        """Half a barrel of dark brick with ribs."""
        g = b.g; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); at = (lambda u, yy, v: (u, yy, v)) if axis == 'x' else (lambda u, yy, v: (v, yy, u)); m = (v0 + v1) / 2; r = (v1 - v0) / 2 + .4
        for u in range(u0, u1 + 1):
            for v in range(v0, v1 + 1):
                hh = round((max(0, r * r - (v - m) ** 2)) ** .5); n2 = max((round((max(0, r * r - (q - m) ** 2)) ** .5) if v0 <= q <= v1 else -1) for q in ()) if () else 0
                lo = min(round((max(0, r * r - (q - m) ** 2)) ** .5) if v0 <= q <= v1 else 0 for q in (v - 1, v + 1))
                for q in range(0, hh + 1):
                    shell = q >= min(lo, hh - 1) or u in (u0, u1)
                    g.set(*at(u, y + q, v), ((rib if (u - u0) % 4 == 0 else mat) if q >= min(lo, hh - 1) else ('orange_stained_glass' if abs(v - m) < 1.1 and 1 <= q <= 2 else b.base())) if shell else AIR)
        return y + round(r)
    def stack(b, cx, cz, n, r=1.6):
        """A chimney as thick as a tower, bound, burning."""
        for y in range(0, n):
            rr = r + (.6 if y < 3 else 0) + (.5 if y >= n - 2 else 0)
            for x, z, d, a in cells(rr, cx, cz):
                b.g.set(x, y, z, 'red_nether_bricks' if y % 4 == 3 else 'nether_bricks' if b.g.rng.random() < .7 else 'cracked_nether_bricks')
        b.g.set(cx, n - 1, cz, 'magma_block'); b.g.set(cx, n, cz, FIRE.replace('signal_fire=false', 'signal_fire=true'))
    def horns(b, x, y, z, s, n=4, ax='x'):
        for k in range(n):
            for o in ((0,), (0, 1), (1,), (1,), (1,))[k]:
                b.g.set(x + (s * o if ax == 'x' else 0), y + k, z + (s * o if ax == 'z' else 0), Bz if k < n - 1 else 'polished_blackstone_brick_wall')
    # a hide over ribs of basalt
    b = Home('home_1', P); g = b.g
    for x in range(10, 18):
        for z in range(10, 18):
            g.set(x, 0, z, g.rng.choice(('blackstone', 'gravel', 'smooth_basalt')))
    for z in range(10, 18):
        for i, (dx, y0, y1) in enumerate(((0, 1, 2), (1, 3, 3), (2, 4, 4), (3, 5, 5))):
            for x in {10 + dx, 17 - dx}:
                for y in range(y0, y1 + 1):
                    g.set(x, y, z, Bz if (z - 10) % 3 == 0 and i < 2 else 'smooth_basalt' if (z - 10) % 3 == 0 else 'red_wool' if g.rng.random() < .75 else 'brown_wool')
    for x in range(11, 17):
        for y in range(1, 5):
            if is_open(g.get(x, y, 10)):
                g.set(x, y, 10, 'brown_wool')
    g.set(10, 3, 9, 'polished_blackstone_brick_wall') if False else None; b.start = (14, 1, 17); b.keepoff |= {(13, 1, z) for z in range(14, 18)} | {(14, 1, z) for z in range(14, 18)}; out.append((b, b.fit([('bed', 'low', 2), ('chest', 'low', 1), ('barrel', 'low', 1)])))
    b = Home('home_2', P); g = b.g; block(b, 10, 10, 18, 18, 0, 5, {('west', 0), ('east', 0), ('north', 0)}, rib=4); block(b, 11, 11, 17, 16, 5, 4, {('west', 0), ('east', 0), ('south', 0), ('north', 0)}, rib=4, batter=False)
    for x, z, s in ((11, 11, -1), (17, 11, 1), (11, 16, -1), (17, 16, 1)):
        horns(b, x, 10, z, s, 4)
    b.door(14, 1, 18); b.up(16, 11, 0, 5, 'south') if False else b.up(16, 12, 0, 5, 'south'); stack(b, 20, 13, 13, 1.0); out.append((b, b.fit(SETS['home_2'])))
    b = Home('home_3', P); g = b.g; block(b, 10, 10, 22, 16, 0, 4, {('north', 0), ('north', -4), ('north', 4), ('west', 0), ('east', 0), ('south', 4)}, roof=False); vault(b, 10, 10, 22, 16, 5, 'x'); block(b, 10, 16, 16, 23, 0, 4, {('west', 0), ('east', 0)}, roof=False); b.clear(11, 1, 16, 15, 3, 16); vault(b, 10, 17, 16, 23, 5, 'z'); b.door(13, 1, 23); stack(b, 24, 13, 13, 1.0)
    for x in range(18, 24):
        for z in range(18, 24):
            g.set(x, 0, z, 'magma_block' if 20 <= x <= 21 and 20 <= z <= 21 else 'blackstone')
            if 19 <= x <= 22 and 19 <= z <= 22 and not (20 <= x <= 21 and 20 <= z <= 21):
                g.set(x, 1, z, 'polished_blackstone_brick_slab[type=bottom,waterlogged=false]')
    out.append((b, b.fit(SETS['home_3'])))
    b = Home('store', P); g = b.g; block(b, 10, 10, 18, 20, 0, 3, {}, roof=False); vault(b, 10, 10, 18, 20, 4, 'z'); b.hole(14, 1, 20, w=2, h=3)
    for x in range(11, 18):
        w = abs(x - 14)
        for y in range(1, 7):
            g.set(x, y, 21, AIR if w < 2 and y < 4 else 'polished_blackstone' if w == 2 or y in (4, 6) else b.base()) if w < 3 or y < 5 else None
        g.set(x, 0, 21, 'blackstone')
    horns(b, 12, 7, 21, -1, 3); horns(b, 16, 7, 21, 1, 3); out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; block(b, 10, 10, 22, 17, 0, 5, {('west', 0), ('east', 0), ('south', -4), ('south', 4)}); b.hole(16, 1, 17, w=2, h=3); stack(b, 10, 9, 17, 2.0); stack(b, 22, 9, 14, 2.0)
    for x in range(12, 21):
        for z in range(18, 22):
            g.set(x, 0, z, 'polished_blackstone_bricks' if x in (12, 13, 19, 20) or z == 21 else 'blackstone')
    for x in (13, 19):
        for y in (1, 2):
            g.set(x, y, 20, 'polished_blackstone_brick_wall' if y == 1 else FIRE)
    for z in (19, 20):
        g.set(12, 0, z, 'lava[level=0]') if False else None
    g.set(14, 1, 19, 'anvil[facing=north]') if False else None; b.g.set(16, 1, 11, 'blast_furnace[facing=south,lit=true]'); b.g.set(15, 1, 11, 'blackstone'); b.g.set(17, 1, 11, 'blackstone')
    for q in (15, 16, 17):
        b.g.set(q, 2, 11, 'magma_block' if q == 16 else 'blackstone')
    out.append((b, b.fit(SETS['forge'], box=(11, 11, 21, 16))))
    b = Home('tavern', P); g = b.g; block(b, 10, 10, 26, 20, 0, 5, {(None, -6), (None, -4), (None, 4), (None, 6), ('north', 0)}); block(b, 12, 12, 24, 18, 5, 4, {(None, -4), (None, 4), (None, 0)}, roof=False, batter=False); vault(b, 12, 12, 24, 18, 10, 'x'); b.door(17, 1, 20, two=True); b.up(23, 13, 0, 5, 'south'); stack(b, 9, 13, 18, 1.4)
    for s in (13, 23):
        for y in range(6, 9):
            g.set(s - 0, y, 20, 'polished_blackstone_brick_wall' if y < 8 else FIRE)
    for x in range(14, 22):
        w = abs(x - 17.5)
        for y in range(1, 7):
            g.set(x, y, 21, AIR if w < 1.6 and y < 4 else 'polished_blackstone' if y in (4, 6) or w < 2.6 else b.base()) if w < 3.6 else None
        g.set(x, 0, 21, 'blackstone')
    horns(b, 14, 7, 21, -1, 4); horns(b, 21, 7, 21, 1, 4); b.tables(((13, 16), (22, 16), (13, 13)), 1); out.append((b, b.fit(SETS['tavern'])))
    b = Home('barracks', P); g = b.g; block(b, 10, 10, 28, 16, 0, 4, {(None, q) for q in (-8, -4, 4, 8)}, roof=False); vault(b, 10, 10, 28, 16, 5, 'x'); b.door(19, 1, 16)
    for x in range(11, 29, 4):
        if x != 19:
            for y in range(0, 7):
                g.set(x, y, 17, Bz if y < 6 else 'polished_blackstone_brick_wall'); g.set(x, y, 9, Bz if y < 6 else 'polished_blackstone_brick_wall')
    butts(b, (13, 16, 22, 25), 21); out.append((b, b.fit(SETS['barracks'])))
    # the beacon: a column with fire on its head and horns about it
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 18):
        r = 4.2 if y < 2 else 3.4 if y < 6 else 2.7 if y < 15 else 3.4 + (y - 15) * .4
        for x, z, d, a in cells(r, C, C):
            sh = d > r - 1.05; q = abs((a + 45) % 90 - 45)
            g.set(x, y, z, ('polished_blackstone' if y in (1, 6, 15, 17) else Bz if abs((a % 45) - 22.5) < 8 else 'orange_stained_glass' if q < 12 and y in (3, 4, 9, 10, 11) else b.base()) if sh or y in (0, 17) else AIR)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        for v in range(4):
            g.set(round(C + math.cos(a) * (4.0 + (v > 0) * .6 - (v > 2) * 1.0)), 18 + v, round(C + math.sin(a) * (4.0 + (v > 0) * .6 - (v > 2) * 1.0)), Bz if v < 3 else 'polished_blackstone_brick_wall')
    for x, z in ((C, C), (C + 1, C), (C, C + 1), (C + 1, C + 1)):
        g.set(x, 18, z, 'magma_block') if False else None
    g.set(C + 1, 18, C + 1, 'netherrack') if False else None
    for dx, dz in ((1, 1),):
        g.set(C + dx, 18, C + dz, FIRE)
    b.door(C, 1, C + 3) if g.get(C, 1, C + 4) is None else None
    for y in (1, 2):
        g.set(C, y, C + 4, AIR)
    b.door(C, 1, C + 3); b.up(C, C - 1, 0, 17, 'south')
    for y in range(1, 18):
        g.set(C, y, C - 2, b.base())
    out.append((b, b.fit(SETS['tower'], False)))
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 7, C + 8):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, b.base()); tall = 10 if w < 4 else 12 - (w == 7)
            for y in range(1, tall):
                arch = w <= 2 and y < 6 - (w == 2)
                g.set(x, y, z, AIR if arch else 'polished_blackstone' if y in (1, tall - 1) else Bz if w in (4, 7) else 'orange_stained_glass' if w in (5, 6) and z in (18, 22) and y in (5, 6, 7) else b.base())
            if z in (18, 22):
                g.set(x, tall, z, 'polished_blackstone_bricks' if x % 2 else SL('polished_blackstone_brick_slab'))
    for z in (23, 17):
        s0 = 1 if z == 23 else -1
        for s in (-1, 1):
            g.set(C + s * 2, 8, z - s0, 'shroomlight'); g.set(C + s, 7, z - s0, 'magma_block')
            for k in range(5):                                         # tusks beside the mouth
                g.set(C + s * (3 + (k > 1)), 1 + k, z + s0 * (k > 2) * 0, Bz if k < 4 else 'polished_blackstone_brick_wall'); g.set(C + s * (3 + (k > 1)), 0, z, 'blackstone') if k in (0, 2) else None
        for q in (-1, 1):
            g.set(C + q, 5, z - s0, 'polished_blackstone_brick_wall')
    for s in (-1, 1):
        horns(b, C + s * 5, 12, 20, s, 5)
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'star'))); g = b.g
    return out


# =========================================================================================== the ice
def ice(P):
    out = []; P = dict(P, base=('packed_ice', 'packed_ice', 'blue_ice', 'snow_block'), trim='prismarine_bricks', stone='prismarine_bricks', stonest='prismarine_brick_stairs', stoneslab='prismarine_brick_slab', stonewall='diorite_wall', glass='light_blue_stained_glass_pane', roof='dark_prismarine', roofst='dark_prismarine_stairs', roofslab='dark_prismarine_slab')
    SM = (('blue_ice', 'packed_ice'), 'packed_ice', ('packed_ice', 'snow_block'), 'snow_block')
    L = 'stripped_spruce_log[axis=y]'
    def aframe(b, x0, z0, x1, z1, axis, y=1, floors=(), snow=True):
        """A roof that begins at the ground, two up for one in; snow lies on its upper half; the ends of boards with tall windows."""
        g = b.g; u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); at = (lambda u, yy, v: (u, yy, v)) if axis == 'x' else (lambda u, yy, v: (v, yy, u)); m = (v0 + v1) // 2
        F = {('x', -1): 'south', ('x', 1): 'north', ('z', -1): 'east', ('z', 1): 'west'}
        for u in range(u0, u1 + 1):
            for v in range(v0, v1 + 1):
                d = m - abs(v - m) - v0; s = -1 if v < m else 1; yy = y + 2 * d; ed = u in (u0 + 1, u1 - 1)
                g.set(*at(u, 0, v), b.base() if d < 2 else 'spruce_planks')
                if v == m:
                    g.set(*at(u, yy, v), 'prismarine_bricks'); g.set(*at(u, yy + 1, v), 'spruce_log[axis=%s]' % axis); g.set(*at(u, yy + 2, v), SL('smooth_quartz_slab'))
                else:
                    white = snow and (yy > y + 5 or yy > y + 3 and (u * 7 + v) % 3 == 0)
                    g.set(*at(u, yy, v), 'smooth_quartz' if white else 'dark_prismarine'); g.set(*at(u, yy + 1, v), stair('smooth_quartz_stairs' if white else 'dark_prismarine_stairs', F[(axis, s)]))
                for q in range(1, yy):
                    if ed:
                        g.set(*at(u, q, v), L if abs(v - m) % 3 == 2 else 'light_blue_stained_glass_pane' if abs(v - m) in (0, 1) and q > 4 and q < yy - 1 else 'spruce_planks')
                    elif u0 + 1 < u < u1 - 1:
                        g.set(*at(u, q, v), 'spruce_planks' if q in floors else AIR)
        for u in (u0, u1):                                             # the boards cross over the ridge
            for s in (-1, 1):
                for q, st_ in ((0, 'spruce_planks'), (1, 'spruce_planks'), (2, 'spruce_fence')):
                    g.set(*at(u, y + 2 * (m - v0) + q, m + s), st_)
        return y + 2 * (m - v0)
    # a dome of snow with its creeping way in
    b = Home('home_1', P); g = b.g
    for y in range(0, 6):
        r = (4.4 ** 2 - max(0, y - 1) ** 2) ** .5 if y else 4.4
        for x, z, d, a in cells(r, 14, 13):
            g.set(x, y, z, 'snow_block' if y == 0 or d > r - 1.2 or y >= 5 else AIR)
            if y in (2,) and d > r - 1.2 and int(a / 60) % 2 == 0 and a % 60 > 24 and a % 60 < 40:
                g.set(x, y, z, 'light_blue_stained_glass')
    for z in range(16, 20):
        for q in (-1, 0, 1):
            for y in range(0, 4):
                g.set(14 + q, y, z, 'snow_block' if y in (0, 3) and not (y == 3 and q) or q and y < 3 else AIR)
    b.start = (14, 1, 18); b.keepoff |= {(14, 1, z) for z in range(13, 20)}; out.append((b, b.fit([('bed', 'low', 2), ('chest', 'low', 1), ('barrel', 'low', 1)])))
    b = Home('home_2', P); g = b.g; aframe(b, 9, 9, 19, 20, 'z', 1, (5,)); b.door(14, 1, 19); b.up(14, 11, 0, 5, 'south') if False else b.up(16, 11, 0, 5, 'south'); out.append((b, b.fit(SETS['home_2'])))
    for x, z, n in ((8, 11, 6), (20, 15, 5)):
        b.h.shard(x, 0, z, 1.2, n, SM, ((x - 14) * .02, 0), 5, .5, x)
    # two roofs that cross
    b = Home('home_3', P); g = b.g; aframe(b, 9, 12, 25, 22, 'x', 1, ()); g2 = dict(g.c)
    b2 = Home('home_3', P); aframe(b2, 12, 9, 22, 25, 'z', 1, ())
    m1, m2 = 17, 17
    for p, s in b2.g.c.items():                                        # where they meet the higher one stands, and it is hollow under both
        o = g2.get(p); x, y, z = p; dA = 5 - abs(z - 17); dB = 5 - abs(x - 17)
        inA = 10 < x < 24 and dA >= 0 and y < 1 + 2 * dA and y > 0; inB = 10 < z < 24 and dB >= 0 and y < 1 + 2 * dB and y > 0
        if inA and is_open(o):
            continue
        g.set(x, y, z, s)
    for p, s in g2.items():
        x, y, z = p; dB = 5 - abs(x - 17)
        if 10 < z < 24 and dB >= 0 and 0 < y < 1 + 2 * dB and y > 0:
            g.set(x, y, z, AIR)
    b.door(17, 1, 24); out.append((b, b.fit([('bed', 'low', 4), ('chest', 'low', 2), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1)])))
    # the ice house: a low vault of ice, its goods in the cold
    b = Home('store', P); g = b.g
    for z in range(10, 22):
        for x in range(9, 22):
            hh = round((6.4 ** 2 - (x - 15) ** 2) ** .5) if abs(x - 15) <= 6 else 0; ed = z in (10, 21); rib = z % 4 == 2
            for y in range(0, hh + 1):
                lo = min(round((max(0, 6.4 ** 2 - (q - 15) ** 2)) ** .5) if abs(q - 15) <= 6 else 0 for q in (x - 1, x + 1)); shell = y >= min(lo, hh - 1)
                g.set(x, y, z, b.base() if y == 0 else ('prismarine_bricks' if rib else 'snow_block' if y > 4 else b.base()) if shell else ('light_blue_stained_glass' if abs(x - 15) + abs(y - 5) < 2 else 'packed_ice') if ed else AIR)
    b.hole(15, 1, 21, w=2, h=3); 
    for x, z, n in ((9, 22, 7), (21, 22, 8), (22, 12, 5)):
        b.h.shard(x, 0, z, 1.4, n, SM, ((x - 15) * .015, .05), 5, .5, z)
    out.append((b, b.fit(SETS['store'])))
    b = Home('forge', P); g = b.g; b.walls(10, 10, 21, 17, 0, 5, lambda k, n, v, H, f, cor: L if cor or (k - n // 2) % 4 == 2 else 'light_blue_stained_glass_pane' if v in (2, 3) and (k - n // 2) % 4 == 0 and f != 'south' else 'cobbled_deepslate' if v < 3 else 'spruce_planks', foot='cobbled_deepslate')
    b.h.gable(10, 10, 21, 17, 6, 'x', 'spruce_planks', 2, 1, True)
    for (x, y, z), s in list(g.c.items()):
        if y > 10 and 'dark_prismarine' in s:
            g.set(x, y, z, s.replace('dark_prismarine_stairs', 'smooth_quartz_stairs').replace('dark_prismarine_slab', 'smooth_quartz_slab').replace('dark_prismarine', 'smooth_quartz'))
    b.hole(16, 1, 17, w=2, h=3)
    for x in range(10, 22):
        for z in range(18, 22):
            g.set(x, 0, z, 'cobbled_deepslate' if (x + z) % 3 else 'gravel')
        for i, z in enumerate((21, 20, 19)):
            g.set(x, 3 + (i + 1) // 2, z, SL('dark_prismarine_slab', 'top' if i % 2 == 0 else 'bottom'))
    for x in (10, 14, 18, 21):
        for y in (1, 2):
            g.set(x, y, 21, L)
    for y in range(0, 17):
        q = 1 if y < 9 else 0
        for x in range(23 - q, 23 + q + 1):
            for z in range(13 - q, 13 + q + 1):
                g.set(x, y, z, g.rng.choice(('cobbled_deepslate', 'deepslate_bricks')))
    g.set(23, 17, 13, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(21, 1, 13, 'blast_furnace[facing=west,lit=true]'); g.set(12, 1, 19, 'anvil[facing=north]'); g.set(19, 1, 19, 'smithing_table'); out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 16))))
    b = Home('tavern', P); g = b.g; aframe(b, 8, 8, 24, 25, 'z', 1, (6,)); b.door(15, 1, 24, two=True)
    for x in range(9, 24):                                             # the loft open over the middle
        for z in range(15, 23):
            if 13 < x < 19 and name(g.get(x, 6, z)) == 'spruce_planks' and z < 23 and z > 9:
                g.set(x, 6, z, AIR)
    for z in range(15, 23):
        for x in (13, 19):
            g.set(x, 7, z, 'spruce_fence') if is_open(g.get(x, 7, z)) else None
    for x in range(14, 19):
        g.set(x, 7, 14, 'spruce_fence') if is_open(g.get(x, 7, 14)) else None
    b.up(16, 10, 0, 6, 'south')
    for z in (17, 19, 21):
        g.set(16, 0, z, FIRE) if z != 21 else None; b.keepoff.add((16, 1, z))
    for s in (-1, 1):
        for y, q in ((12, 1), (13, 2), (14, 2), (13, 3)):
            g.set(16 + s * q, y, 26, 'spruce_fence') if False else None
    b.tables(((13, 20), (19, 20)), 1); out.append((b, b.fit(SETS['tavern'])))
    for x, z, n in ((7, 11, 8), (25, 20, 7), (25, 10, 10)):
        b.h.shard(x, 0, z, 1.6, n, SM, ((x - 16) * .012, 0), 5, .5, z)
    b = Home('barracks', P); g = b.g; aframe(b, 9, 9, 28, 19, 'x', 1, ()); 
    for x in range(16, 21):                                            # a porch through the slope
        for z in range(14, 21):
            w = abs(x - 18)
            for y in range(0, 7):
                top = 6 - w
                if y == 0:
                    g.set(x, y, z, 'spruce_planks')
                elif y < top:
                    g.set(x, y, z, L if w == 2 and z in (19, 20) else 'spruce_planks' if w == 2 and z > 14 else AIR)
                elif y == top:
                    g.set(x, y, z, stair('dark_prismarine_stairs', 'east' if x < 18 else 'west') if w else 'dark_prismarine')
    for x in (17, 18, 19):
        for y in (1, 2, 3):
            g.set(x, y, 20, 'spruce_planks')
    b.door(18, 1, 20); b.keepoff |= {(18, 1, z) for z in range(14, 20)}; butts(b, (11, 14, 22, 25), 23); out.append((b, b.fit(SETS['barracks'])))
    # the watch: a needle of ice with a room of glass in its head
    b = Home('tower', P); g = b.g; C = 20; b.h.shard(C, 0, C, 4.6, 30, (('blue_ice', 'packed_ice'), 'packed_ice', 'packed_ice', ('packed_ice', 'snow_block'), 'snow_block'), (0, 0), 6, .5, .26, hollow=True)
    for y in range(1, 17):
        for x, z, d, a in cells(2.2, C, C):
            g.set(x, y, z, AIR if y != 15 else 'spruce_planks')
    for x, z, d, a in cells(4.2, C, C):
        for y in (15, 16, 17, 18, 19):
            if d > 2.2:
                g.set(x, y, z, 'prismarine_bricks' if y in (15, 19) else AIR if d < 3.3 or y in (17, 18) and int(a / 30) % 2 else 'packed_ice' if y > 16 else 'diorite_wall')
            elif y > 15:
                g.set(x, y, z, AIR if y < 19 else 'sea_lantern' if d < .5 else 'packed_ice')
    for y in range(1, 16):
        g.set(C, y, C - 2, 'packed_ice')
    for x, z, d, a in cells(3.6, C, C):
        g.set(x, 0, z, 'prismarine_bricks')
    b.door(C, 1, C + 3)
    for y in (1, 2):
        for z in (C + 4, C + 5):
            g.set(C, y, z, AIR); g.set(C, 0, z, 'prismarine_bricks')
        g.set(C, y, C + 2, AIR)
    b.up(C, C - 1, 0, 15, 'south'); g.set(C, 16, C - 1, AIR); out.append((b, b.fit(SETS['tower'], False)))
    b = Home('gate', P); g = b.g; C = 20
    for s in (-1, 1):
        b.h.shard(C + s * 5, 0, 20, 2.6, 19, (('blue_ice', 'packed_ice'), 'packed_ice', ('packed_ice', 'snow_block'), 'snow_block'), (-s * .10, 0), 6, .5, .3); b.h.shard(C + s * 7, 0, 21, 1.4, 9, SM, (s * .1, .08), 5, .5, s)
    for x in range(C - 3, C + 4):
        for z in range(18, 23):
            g.set(x, 0, z, 'prismarine_bricks' if (x + z) % 2 else 'packed_ice')
            if abs(x - C) <= 2:
                for y in range(1, 6):
                    g.set(x, y, z, AIR)
    for x in range(C - 4, C + 5):
        for z in (19, 20, 21):
            g.set(x, 6, z, 'prismarine_bricks'); g.set(x, 7, z, 'diorite_wall' if z != 20 else AIR) if abs(x - C) < 4 else None
        for k in range(1, 3):
            g.set(x, 6 - k, 20, 'packed_ice' if k == 1 else 'light_blue_stained_glass') if x % 2 and abs(x - C) > 1 else None
    g.set(C, 5, 20, 'soul_lantern[hanging=true,waterlogged=false]'); out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'eight'))); g = b.g
    for a in range(200, 341, 28):
        x, z = K.pol(a, 5.4, 20, 20); b.h.shard(x, 0, z, 1.1, 13 + a % 3, SM, (0, 0), 5, .4, a)
    return out


TOWNS = {'dark': dark, 'dark_ash': ash, 'dark_ice': ice}
