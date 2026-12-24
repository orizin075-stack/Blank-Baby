"""grand_snow.py (r114): the North's kremlin after Moscow, St Basil's and Kizhi: a wall of brick with swallow-tailed merlons and towers under green tents, and in it on a white foot the cathedral of nine domes, no two alike, galleries and a porch about
it; the prince's timber palace, a bell tower, snow on everything that faces up."""
from grandkit import *  # noqa: F401,F403

C = 50


def snow(P):
    k = Castle('keep', P, 61,
               wall=('bricks bricks terracotta granite', dict(base=.3, cloud=.6, foot=0, eave=.25, scale=5)),
               white=('snow_block calcite smooth_quartz polished_diorite light_gray_concrete_powder smooth_stone', dict(base=.12, cloud=.5, foot=5, eave=.35)),
               base=('smooth_stone polished_andesite stone stone_bricks cobblestone tuff', dict(base=.25, cloud=.8, foot=8, scale=4)),
               trim=('smooth_quartz quartz_block polished_diorite', dict(base=.2, cloud=.6, foot=0, eave=.3)),
               roof=('oxidized_cut_copper prismarine_bricks dark_prismarine dark_prismarine', dict(base=.45, cloud=.8, foot=0, scale=5, eave=.1)),
               timber=('stripped_spruce_log[axis=x] spruce_planks spruce_planks dark_oak_planks', dict(base=.35, cloud=.6, foot=4, scale=4)), wood=('spruce_planks dark_oak_planks', dict(base=.6, foot=0)),
               red=('red_concrete red_nether_bricks', dict(base=.2, cloud=.4, foot=0)), white2=('smooth_quartz', dict(foot=0)), blue=('blue_concrete lapis_block', dict(base=.3, cloud=.5, foot=0)), sky=('light_blue_concrete', dict(foot=0)), green=('green_concrete dark_prismarine', dict(base=.3, foot=0)),
               gold=('gold_block raw_gold_block', dict(base=.1, cloud=.5, foot=0)), yellow=('yellow_concrete', dict(foot=0)), orange=('orange_concrete', dict(foot=0)), teal=('oxidized_cut_copper', dict(foot=0)), purple=('purple_concrete', dict(foot=0)),
               floor=('spruce_planks', dict(foot=0)), beam=('dark_oak_planks', dict()), glass=('light_blue_stained_glass_pane', dict()),
               pave=('snow_block snow_block light_gray_concrete_powder smooth_stone polished_andesite andesite', dict(base=.35, cloud=1.05, foot=0, scale=5)))
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof')
    k.pave(8, 8, 92, 92, 0, '#pave')
    H = 12
    for a, b, f in (((9, 89), (C - 7, 89), 'south'), ((C + 7, 89), (91, 89), 'south'), ((9, 9), (9, 89), 'west'), ((91, 9), (91, 89), 'east'), ((9, 9), (91, 9), 'north')): kwall(k, a, b, f, 0, H)
    # towers: round and square, tents of green tile
    tent(k, C, 88, 7, 0, 26, 26, gate=True)
    for x, z, r, h, rf, kd in ((10, 88, 5, 21, 19, 'round'), (90, 88, 5, 23, 21, 'round'), (10, 10, 5, 20, 18, 'round'), (90, 10, 5, 21, 19, 'round')):
        k.tower(x, z, r, 0, h, belts=(10,), headh=5, win=6, n=4, a0=20, foot=2, floors=(6, 12, 17), rolef='base'); k.spire(x, z, r - .6, h + 3, rf, shape='oct', flare=.8); [g.set(x + dx, y, z + dz, W.b) for y in (h + 1, h + 2) for dx in range(-r, r + 1) for dz in range(-r, r + 1) if r - 2.2 < math.hypot(dx, dz) <= r - .6]; star(k, x, h + rf + 4, z)
    for x, z in ((29, 88), (71, 88), (10, 46), (90, 46), (50, 10)): tent(k, x, z, 4, 0, 17, 15)
    # ------------------------------------------------------------------------------------ the cathedral on its white foot
    F = 7; cx, cz = C, 38; k.podium(cx - 21, cz - 19, cx + 21, cz + 19, 0, F, role='white', lean=9, rib=7, top='#pave')
    arcade(k, cx - 21, cz - 19, cx + 21, cz + 19, 0, F)
    for x in range(cx - 21, cx + 22):
        for z in range(cz - 19, cz + 20):
            if x in (cx - 21, cx + 21) or z in (cz - 19, cz + 19): g.set(x, F + 1, z, T.b if (x + z) % 4 == 0 else 'polished_diorite_slab[type=bottom,waterlogged=false]' if False else 'diorite_wall'); g.set(x, F + 2, z, T.sb()) if (x + z) % 4 == 0 else None
    k.flight(cx, 0, cz + 19 + F, F, 'north', 3, role='trim', under='white'); [g.set(cx + q, F + h, cz + 19, AIR) for q in range(-3, 4) for h in (1, 2, 3, 4)]
    porch(k, cx, cz + 19 + F + 2, 0); porch(k, cx, cz + 18, F)
    # the great tent in the middle, round it eight chapels each under a dome of its own
    main(k, cx, cz, F, P)
    dn = [('red', 'white2', 30, 8, False), ('blue', 'white2', 0, 10, True), ('green', 'yellow', 24, 8, False), ('teal', 'red', -26, 8, False), ('white2', 'blue', 20, 10, False), ('gold', None, 0, 8, False), ('orange', 'green', -30, 10, False), ('sky', 'gold', 26, 8, False)]
    for i in range(8):
        an = i * math.pi / 4 + math.pi / 4; big = i % 2 == 1; d = 13.6 if big else 15.6; x, z = round(cx + math.cos(an) * d), round(cz + math.sin(an) * d * .92); col, rib, tw, n, lat = dn[i]
        chapel(k, x, z, 5 if big else 4, F, 21 if big else 15, col, rib, tw, n, lat)
    for z in range(cz + 7, cz + 20):                                     # through the south chapel to the great church
        for q in (-1, 0, 1): [g.set(cx + q, F + v, z, AIR) for v in range(1, 5)]; g.set(cx + q, F, z, 'red_nether_bricks' if (q + z) % 2 else 'smooth_quartz') if z < cz + 18 else None
    for q in (-2, 2): [g.set(cx + q, F + v, cz + 18, T.b) for v in range(1, 5)]
    for q in (-1, 0, 1): g.set(cx + q, F + 5, cz + 18, T.b); g.set(cx + q, F + 1, cz + 16, AIR)
    k.carpet(cx, cz - 1, cx, cz + 16, F + 1, 'red_wool')
    # ------------------------------------------------------------------------------------ the prince's palace of timber
    palace(k, 18, 56, 0, P)
    # the bell tower
    x, z = 78, 62
    k.tower(x, z, 5, 0, 30, shape='oct', role='white', belts=(9, 18), headh=8, foot=1.6, win=7, n=4, a0=0, floors=(), spiral=True, wh=3); [g.set(x + dx, 24 + h, z + dz, AIR) for dx in range(-6, 7) for dz in range(-6, 7) for h in range(1, 5) if (abs(dx) < 2 or abs(dz) < 2) and 3 < max(abs(dx), abs(dz))]
    k.tower(x, z, 3.4, 31, 38, shape='oct', role='white', belts=(), headh=0, head=0, foot=0, win=0, crown=False, floors=()); k.onion(x, z, 3.6, 39, 10, 'gold', full=.4); cross(k, x, 50, z)
    g.set(x, 27, z, 'bell[attachment=ceiling,facing=north,powered=false]') if g.empty(x, 27, z) else None; k.arch(x - 5, 0, z, 'west', 0, 3, 3)
    # ------------------------------------------------------------------------------------ the yard
    for x, z, h, r in ((16, 80, 12, 3), (24, 82, 9, 3), (84, 78, 13, 3), (76, 82, 9, 3), (18, 26, 11, 3), (82, 26, 12, 3), (24, 18, 10, 3), (76, 18, 10, 3), (36, 80, 8, 2), (64, 80, 9, 3)): k.tree(x, z, 0, 'spruce', h, r)
    for x, z in ((44, 78), (56, 78), (44, 70), (56, 70)): k.lamp(x, z, 0)
    k.fountain(36, 72, 0, 3, water='packed_ice'); cannon(k, 64, 72, 0)
    drifts(k); snowcap(k)
    k.gate = dict(z=94, half=2, y=(1, 7), under=(95, 100), x=C); k.start = (C, 1, 97)
    k.gunstand(20, H, 88, 1); k.gunstand(80, H, 88, 1)
    return k


def star(k, x, y, z):
    g = k.g; [g.set(x + a, y + b, z, 'gold_block') for a, b in ((0, 0), (0, 1), (0, 2), (-1, 1), (1, 1))]; g.set(x, y + 3, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def cross(k, x, y, z):
    g = k.g; [g.set(x + a, y + b, z, 'gold_block') for a, b in ((0, 0), (0, 1), (-1, 1), (1, 1), (0, 2))]; g.set(x, y + 3, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def kwall(k, a, b, out, y0, h):
    """The brick wall: white strings, arches within, merlons like swallows' tails."""
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); (x0, z0), (x1, z1) = a, b; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); dx, dz = DIRS[out]; at = lambda q, o: (x0 + ux * q + dx * o, z0 + uz * q + dz * o); inn = OPP[out]
    for q in range(n + 1):
        for v in range(0, h + 1):
            for o in range(-4, 1): x, z = at(q, o); g.set(x, y0 + v, z, ('#pave' if -4 < o < 0 else T.b) if v == h else T.b if v == 8 and o in (0, -4) else BS.b if v < 3 else W.b)
        x, z = at(q, 1); g.put(x, y0, z, BS.b); g.put(x, y0 + 1, z, BS.b); g.put(x, y0 + 2, z, BS.st(inn)); g.put(x, y0 + 8, z, T.up(inn)); g.put(x, y0 + h, z, T.up(inn))
        if q % 8 in (3, 4, 5):                                         # shallow arches on both faces
            for v in range(3, 7 if q % 8 == 4 else 6): x, z = at(q, 0); g.set(x, y0 + v, z, AIR); x, z = at(q, -4); g.set(x, y0 + v, z, AIR)
            if q % 8 == 4: x, z = at(q, -1); g.set(x, y0 + 4, z, 'iron_bars'); g.set(x, y0 + 5, z, 'iron_bars')
        j = q % 4; x, z = at(q, 0)
        if j < 3:
            [g.set(x, y0 + h + v, z, W.b) for v in (1, 2)]; g.set(x, y0 + h + 3, z, W.st(k._dir(-ux, -uz)) if j == 0 else W.st(k._dir(ux, uz)) if j == 2 else T.sb())
        else: g.set(x, y0 + h + 1, z, T.sb())
        x, z = at(q, -4); g.set(x, y0 + h + 1, z, 'brick_wall') if q % 1 == 0 else None


def tent(k, cx, cz, r, y0, h, rf, gate=False):
    """A square tower of brick with a second lesser one on it and a tent of green tile, a golden star."""
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base')
    def cube(r, a, b, win):
        for y in range(a, b + 1):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    e = max(abs(dx), abs(dz)); cor = abs(dx) == r and abs(dz) == r; g.set(cx + dx, y, cz + dz, (BS.b if y < 3 else T.b if y in (a, b) and a or cor and y % 3 else W.b) if e >= r - 1 else '#floor' if (y - a) % 7 == 0 else AIR)
        for f, n, at in k.sides(cx - r, cz - r, cx + r, cz + r):
            for q in range(-1, n + 2):
                x, z = at(q, 1); g.put(x, b, z, T.up(OPP[f])); g.put(x, (a + b) // 2, z, T.up(OPP[f])) if b - a > 12 else None
            m = n // 2
            for y in range(a + 9 if a == 0 else a + 2, b - 3, 6):
                for s in ((-2, 2) if r > 5 else (0,)):
                    x, z = at(m + s, 0); x2, z2 = at(m + s, -1); [(g.set(x, y + v, z, AIR), g.set(x2, y + v, z2, '#glass')) for v in (0, 1, 2)]; g.set(x, y - 1, z, T.b); g.set(x, y + 3, z, T.b); [g.set(*(lambda p: (p[0], y + v, p[1]))(at(m + s + o, 0)), T.b) for o in (-1, 1) for v in range(-1, 4)]
    cube(r, y0, y0 + h, True); y = y0 + h
    for f, n, at in k.sides(cx - r, cz - r, cx + r, cz + r):             # a crown of white points
        for q in range(0, n + 1): x, z = at(q, 0); g.set(x, y + 1, z, T.b if q % 2 == 0 else T.sb()); g.set(x, y + 2, z, 'diorite_wall') if q % 2 == 0 else None
    q = r - 2; cube(q, y + 1, y + 7, True); y += 8
    k.spire(cx, cz, q, y, rf, shape='oct', flare=1.0, lucarne=q > 3); star(k, cx, y + rf + 1, cz)
    if gate:
        for f, z in (('south', cz + r), ('north', cz - r)): k.arch(cx, y0, z, f, 2, 7, 3, orders=1)
        for q in range(-2, 3):
            for z in range(cz - r - 1, cz + r + 2): [g.set(cx + q, y0 + v, z, AIR) for v in range(1, 8 - (abs(q) == 2))]; g.set(cx + q, y0, z, '#pave')
        for q in range(-r, r + 1):                                      # a clockless face: the icon over the gate
            pass
        for v in range(0, 5):
            for q in (-1, 0, 1): g.set(cx + q, 11 + v, cz + r + 1, 'gold_block' if v in (0, 4) or q else 'blue_concrete' if v != 2 else 'white_concrete')
        g.set(cx, 7, cz, lantern(k.P['lamp'], True))


def arcade(k, x0, z0, x1, z1, y, h):
    g = k.g; T = Mat('trim')
    for f, n, at in k.sides(x0, z0, x1, z1):
        b = k.bays(n, 7)
        for i in range(len(b) - 1):
            lo, hi = b[i] + 2, b[i + 1] - 2
            for q in range(lo, hi + 1):
                d = min(q - lo, hi - q)
                for v in range(1, h - 2 - (d == 0)):
                    for o in (0, -1):
                        x, z = at(q, o); s = g.get(x, y + v, z)
                        if s and '#white' in s: g.set(x, y + v, z, AIR if o == 0 else '#wall' if v < 3 else '#glass' if d else '#wall')


def porch(k, cx, cz, y):
    """A tent on fat columns at the stair's foot and head."""
    g = k.g; T = Mat('trim')
    for s in (-1, 1):
        for t in (-1, 1):
            for v in range(1, 6): [g.set(cx + s * 4 + a, y + v, cz + t * 2 + b, '#white' if v in (1, 3, 5) else '#wall') for a in (0,) for b in (0,)]
            g.set(cx + s * 4, y + 3, cz + t * 2, T.b); [g.put(cx + s * 4 + a, y + 5, cz + t * 2 + b, T.up(OPP[outward(a, b)])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for q in range(-5, 6):
        for w in range(-3, 4): g.set(cx + q, y + 6, cz + w, T.b if abs(q) == 5 or abs(w) == 3 else '#wood')
    k.roof(cx - 4, cz - 2, cx + 4, cz + 2, y + 7, 'x', 1.6, 1, hip=1.6, crest=False); g.set(cx, y + 14, cz, 'gold_block') if False else None


def main(k, cx, cz, F, P):
    """The great church: a square under an eight-sided tower with rows of round gables, and the highest tent, striped, a small gold onion on it."""
    g = k.g; W, T = Mat('wall'), Mat('trim'); r = 8
    top = k.hall(cx - r, cz - r, cx + r, cz + r, F, (9, 6), bay=5, wide=1, role='wall', plinth=2, attic=True, floor='#floor')
    kok(k, cx, cz, r, top); y = top + 1
    k.tower(cx, cz, 7, y, y + 16, shape='oct', belts=(5,), headh=5, foot=0, footh=0, win=0, n=8, a0=0, roof=None, crown=False, floors=(), wh=3)
    for i in range(8):
        an = math.radians(i * 45); k.slot(cx, cz, 7, y + 6, 5, i * 45, metric('oct'), '#glass', T)
    kok(k, cx, cz, 6, y + 16, oct_=True); y += 17
    n = 27                                                             # the tent, with its stripes
    for i in range(n + 1):
        a, b = 6.6 * (1 - i / (n + 3)), 6.6 * (1 - (i + 1) / (n + 3)); D = metric('oct')
        for dx in range(-8, 9):
            for dz in range(-8, 9):
                d = D(dx, dz)
                if d <= a + .32 and d > b - 1.1:
                    an = (math.degrees(math.atan2(dz, dx)) + 22.5) % 45; M = 'gold' if an < 5 or an > 40 else 'white2' if (i + int(an // 9)) % 6 < 1 else 'red'; g.set(cx + dx, y + i, cz + dz, Mat('wall').b if M == 'red' and i % 9 > 5 else '#' + M)
                elif d <= a: g.set(cx + dx, y + i, cz + dz, AIR)
    k.tower(cx, cz, 2, y + n + 1, y + n + 4, role='white', belts=(), head=0, headh=0, foot=0, win=0, crown=False, floors=()); k.onion(cx, cz, 2.6, y + n + 5, 8, 'gold', full=.35); cross(k, cx, y + n + 14, cz)
    # within: the hall of the throne
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7): g.set(x, F, z, 'red_nether_bricks' if (x + z) % 2 else 'smooth_quartz'); [g.set(x, v, z, AIR) for v in range(F + 1, F + 14) if math.hypot(x - cx, z - cz) < 5.5 or v < F + 9]
    k.throne(cx, F, cz - 4, 'south', 2, 2, cloth='red_wool'); k.carpet(cx, cz - 1, cx, cz + 14, F + 1, 'red_wool')
    for f in ('south',):
        k.arch(cx, F, cz + r, f, 1, 5, 4, orders=1)
        for z in range(cz + 4, cz + r + 3): [g.set(cx + q, F + v, z, AIR) for q in (-1, 0, 1) for v in range(1, 5)]
    k.chandelier(cx, F + 13, cz, 3, 2); [k.chest(cx + s * 6, F + 1, cz - 6, 'south') for s in (-1, 1)]; [g.set(cx + s * 6, F + 1, cz, 'gold_block') or g.set(cx + s * 6, F + 2, cz, lantern(P['lamp'])) for s in (-1, 1)]
    for s in (-1, 1): [g.set(cx + s * 5, F + v, cz + t * 5, '#white') for v in range(1, 9) for t in (-1, 1)]


def kok(k, cx, cz, r, y, oct_=False):
    """Rows of kokoshniki: little round gables, one row standing back over the other."""
    g = k.g; T = Mat('trim')
    for row in range(2):
        q = r - row
        for f, n, at in k.sides(cx - q, cz - q, cx + q, cz + q):
            for u in range(0, n + 1):
                if oct_ and min(u, n - u) < 3: continue
                j = (u + row * 2) % 4; x, z = at(u, 0); hh = 2 if j in (1, 2, 3) else 1; hh += j == 2
                for v in range(1, hh + 1): g.set(x, y + row * 2 + v, z, T.b if v == hh or j == 0 else '#wall')
                [g.put(*(lambda a: (a[0], y + row * 2 + v, a[1]))(at(u, -1)), '#white') for v in (1, 2)]


def chapel(k, cx, cz, r, y, h, col, rib, tw, n, lat):
    """One of the eight: an eight-sided body, white pilasters, round gables, a neck, and its own dome."""
    g = k.g; T = Mat('trim'); D = metric('oct')
    k.tower(cx, cz, r, y, y + h, shape='oct', belts=(6, h - 6), head=0, headh=0, foot=0, footh=0, win=6, n=4, a0=0 if r > 4 else 45, crown=False, floors=(), wh=3, ribs=8)
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d = D(dx, dz)
            if r - .68 < d <= r + .32: g.set(cx + dx, y + h + 1, cz + dz, T.b); g.set(cx + dx, y + h + 2, cz + dz, T.b if (dx + dz) % 3 else '#wall'); g.set(cx + dx, y + h + 3, cz + dz, T.sb()) if (dx + dz) % 3 else None
            elif d <= r - .68: g.set(cx + dx, y + h + 1, cz + dz, '#white')
            elif r + .32 < d <= r + 1.32: g.put(cx + dx, y + h, cz + dz, T.up(OPP[outward(dx, dz)]))
    q = r - 1.3
    for v in range(2, 7):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = math.hypot(dx, dz)
                if d <= q + .32: g.set(cx + dx, y + h + v, cz + dz, '#glass' if v in (3, 4) and (dx == 0 or dz == 0) and d > q - .7 else T.b if v == 6 else '#white' if d > q - .8 else AIR)
    k.onion(cx, cz, r - .6, y + h + 7, r * 2 + 3, col, rib=rib, twist=tw / 10 * 3, n=n, lat=lat, full=.35, neck=.7, belly=1.24); cross(k, cx, y + h + 7 + r * 2 + 4, cz)


def palace(k, x0, z0, y, P):
    """Three houses of logs side by side, each with its own roof - a tent, a barrel, a steep gable - a stair outside."""
    g = k.g; T = Mat('trim'); tb = Mat('timber')
    for (a, b, w, d, h, kind) in ((x0, z0, 9, 11, 12, 'barrel'), (x0 + 1, z0 + 12, 8, 9, 9, 'gable'), (x0 - 1, z0 - 11, 9, 10, 10, 'tent')):
        X1, Z1 = a + w, b + d
        for x in range(a, X1 + 1):
            for z in range(b, Z1 + 1):
                e = x in (a, X1) or z in (b, Z1)
                for v in range(0, h + 1): g.set(x, y + v, z, (Mat('base').b if v < 2 else tb.b) if e else '#floor' if v in (0, 6, h) else AIR)
        for x in (a, X1):
            for z in (b, Z1): [g.set(x, y + v, z, 'spruce_log[axis=y]') for v in range(1, h + 1)]
        for f, n, at in k.sides(a, b, X1, Z1):
            for u in range(2, n - 1, 3):
                for v in ((3, 8) if h > 9 else (3,)):
                    x, z = at(u, 0); g.set(x, y + v, z, '#glass'); g.set(x, y + v + 1, z, '#glass'); [g.set(*(lambda p: (p[0], y + v + j, p[1]))(at(u + o, 1)), 'dark_prismarine' if False else 'warped_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f) for o in (-1, 1) for j in (0, 1)]; x, z = at(u, 1); g.put(x, y + v + 2, z, T.sb('bottom')); g.put(x, y + v - 1, z, T.sb('top'))
            for u in range(-1, n + 2): x, z = at(u, 1); g.put(x, y + 6, z, 'dark_oak_slab[type=top,waterlogged=false]'); g.put(x, y + h, z, 'dark_oak_stairs[facing=%s,half=top,shape=straight,waterlogged=false]' % OPP[f])
        if kind == 'tent': k.roof(a, b, X1, Z1, y + h + 1, 'x', 2.2, 1, hip=2.2, crest=False, role='roof')
        elif kind == 'gable': k.roof(a, b, X1, Z1, y + h + 1, 'x', 2.0, 1, fill='#timber', trim='wood')
        else:                                                          # a roof like a barrel that comes to a point
            H = {}
            for x in range(a - 1, X1 + 2):
                for z in range(b - 1, Z1 + 2): u = abs(x - (a + X1) / 2) / ((X1 - a) / 2 + 1); H[(x, z)] = 1 + 7.5 * max(0, 1 - u ** 2.4) ** .75 + 3.5 * max(0, 1 - u * 2.2) ** 1.5
            k.field(H, 'roof', y + h)
            for z in (b, Z1):
                for x in range(a, X1 + 1): [g.set(x, v, z, '#timber' if (x + v) % 5 else '#red') for v in range(y + h + 1, y + h + int(H[(x, z)]))]
        dx = X1; [g.set(dx, y + v, b + d // 2, AIR) for v in (1, 2, 3)]; k.bed(a + 2, y + 1, b + 2, 'north'); k.chest(a + 1, y + 1, Z1 - 1, 'north'); g.set((a + X1) // 2, y + 5, (b + Z1) // 2, lantern(P['lamp'], True)); k.shelves(X1 - 3, b + 1, X1 - 1, b + 1, y + 1, 2)


def cannon(k, x, z, y):
    g = k.g; T = Mat('base')
    for a in range(-3, 4):
        for b in range(-2, 3): g.set(x + a, y + 1, z + b, T.b if abs(a) < 3 and abs(b) < 2 else T.st(OPP[outward(a * .6, b)]))
    for a in range(-2, 5): g.set(x + a, y + 3 + (a > 1), z, 'polished_blackstone' if a not in (-2, 4, 1) else 'gold_block')
    for s in (-1, 1): g.set(x - 1, y + 2, z + s, 'polished_blackstone_button[face=wall,facing=%s,powered=false]' % ('north' if s < 0 else 'south')) if False else g.set(x - 1, y + 2, z + s, 'grindstone[face=floor,facing=east]')
    g.set(x, y + 2, z, 'dark_oak_planks'); g.set(x - 1, y + 2, z, 'dark_oak_planks')


def drifts(k):
    g = k.g; L = lattice(91); K = [(x, z) for x in range(8, 93) for z in range(8, 93) if g.empty(x, 1, z) and (g.get(x, 0, z) or '').startswith('#pave')]
    v = cloud(L, [q[0] for q in K], [0] * len(K), [q[1] for q in K], 6)
    for (x, z), a in zip(K, v):
        if a > .58 and abs(x - C) > 4 and g.empty(x, 1, z): g.set(x, 1, z, 'snow[layers=%d]' % min(5, 1 + int((a - .58) * 16)))


def snowcap(k):
    """Snow lies on what is flat and open to the sky: ledges, merlons, eaves."""
    g = k.g; top = {}
    for (x, y, z), s in g.c.items():
        if s != AIR and y > top.get((x, z), (-1,))[0]: top[(x, z)] = (y, s)
    for (x, z), (y, s) in top.items():
        if y > 3 and (len(s.split('|')) == 1 and s[0] == '#' and s[1:] in ('wall', 'trim', 'white', 'timber', 'pave') and g.rng.random() < .8): g.set(x, y + 1, z, 'snow[layers=%d]' % g.rng.choice((1, 1, 2)))


CASTLES = {'folk_snow': snow}
