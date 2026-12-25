"""grand_terra.py (r114): the red land's citadel after Aït Benhaddou, the mosque of Djenné and Taos: a hill of mud houses stepped one over another behind a wall of tapering towers, rows of beams standing out of them, points along every top;
above them all the three towers of the great hall; alleys, awnings, a well under acacias, granaries like beehives."""
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401

C = 50


def terra(P):
    k = Castle('keep', P, 51, work='lintel bracket frieze blind', frieze=('orange_glazed_terracotta white_terracotta', dict(lay='two')),
               wall=('packed_mud mud_bricks', dict(foot=2)),
               red=('orange_terracotta mud_bricks', dict(foot=2)),
               lime=('yellow_terracotta smooth_sandstone', dict()), teal=('oxidized_cut_copper', dict()),
               base=('mud_bricks', dict()),
               trim=('smooth_sandstone sandstone', dict()),
               pale=('smooth_sandstone sandstone', dict()),
               roof=('packed_mud mud_bricks', dict()), floor=('packed_mud', dict(foot=0)), beam=('stripped_acacia_log[axis=x]', dict()), glass=('yellow_stained_glass_pane', dict()),
               pave=('terracotta mud_bricks', dict(lay='tile')))
    k.stains = ('red', 'yellow', 'orange', 'light_blue'); k.hangs = (8, 'yellow_wool', 'red_wool', 'black_wool')
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base')
    k.pave(9, 9, 91, 92, 0, '#pave')
    # ------------------------------------------------------------------------------------ the wall with its tapering towers
    H = 11
    for a, b, f in (((9, 88), (C - 9, 88), 'south'), ((C + 9, 88), (91, 88), 'south'), ((9, 9), (9, 88), 'west'), ((91, 9), (91, 88), 'east'), ((9, 9), (91, 9), 'north')): wallrun(k, a, b, f, 0, H)
    for x, z, h, r in ((11, 86, 21, 5), (89, 86, 24, 5), (11, 11, 19, 5), (89, 11, 20, 5), (28, 88, 16, 4), (72, 88, 16, 4), (9, 62, 17, 4), (91, 60, 15, 4), (9, 36, 15, 4), (91, 34, 17, 4), (34, 9, 15, 4), (66, 9, 15, 4)): kasbah(k, x, z, r, r, 0, h)
    # the gate: two great towers, a carved front between
    for s in (-1, 1): kasbah(k, C + s * 9, 89, 5, 5, 0, 27, carve=True, role='red')
    k.g.box(C - 5, 1, 84, C + 5, 18, 90, W.b)
    for q in range(-2, 3):
        for z in range(83, 93):
            for y in range(1, 8 - (abs(q) == 2)): g.set(C + q, y, z, AIR)
    for q in range(-3, 4):
        for v in range(1, 10):
            if abs(q) == 3 and v < 8 or v in (8, 9) and abs(q) < 4 or v == 7 and abs(q) == 2: g.set(C + q, v, 91, '#pale' if (q + v) % 2 or v < 8 else T.b); g.set(C + q, v, 90, W.b)
    toron(k, C - 4, C + 4, 91, 12, 'south', 2); carve(k, C - 4, C + 4, 14, 17, 90, 'south')
    for q in range(-5, 6): g.set(C + q, 19, 90, W.b); point(k, C + q, 19, 90) if q % 2 == 0 else None; g.set(C + q, 19, 84, W.b)
    for q in range(-1, 2): g.set(C + q, 7, 86, lantern('lantern', True)) if q == 0 else None
    # ------------------------------------------------------------------------------------ the hill: houses stepped up on both sides of a stair
    lv = [(14, 76, 18, 62, 5), (18, 74, 14, 54, 10), (22, 70, 12, 46, 15)]
    k.podium(16, 12, 84, 58, 0, 6, lean=3, rib=0, top='#pave', role='wall'); k.podium(22, 12, 78, 48, 6, 12, lean=3, rib=0, top='#pave', role='wall'); k.podium(28, 12, 72, 39, 12, 18, lean=3, rib=0, top='#pave', role='wall')
    for (z0, y, n) in ((64, 0, 6), (54, 6, 6), (45, 12, 6)): k.flight(C, y, z0, n, 'north', 3, role='trim', under='wall')
    for y, zs in ((6, range(54, 60)), (12, range(45, 50)), (18, range(36, 41))): [g.set(C + q, y + h, z, AIR) for q in range(-3, 4) for z in zs for h in range(1, 6) if not (g.get(C + q, y + h, z) or '').startswith('#trim|st')]
    R = g.rng
    for x, z, a, b, y, h, f in ((22, 52, 4, 4, 6, 9, 'south'), (32, 53, 4, 3, 6, 7, 'south'), (41, 53, 3, 3, 6, 9, 'south'), (60, 53, 3, 3, 6, 7, 'south'), (69, 52, 4, 4, 6, 10, 'south'), (79, 52, 3, 4, 6, 7, 'south'),
                                (20, 40, 3, 5, 6, 8, 'west'), (80, 40, 3, 5, 6, 9, 'east'), (20, 27, 3, 5, 6, 10, 'west'), (80, 27, 3, 5, 6, 8, 'east'), (27, 43, 3, 3, 12, 8, 'south'), (36, 44, 4, 2, 12, 6, 'south'), (64, 44, 4, 2, 12, 8, 'south'), (74, 43, 3, 3, 12, 9, 'south'),
                                (25, 32, 2, 4, 12, 7, 'south'), (75, 32, 2, 4, 12, 7, 'south'), (25, 20, 2, 5, 12, 9, 'south'), (75, 20, 2, 5, 12, 8, 'south')): mud(k, x, z, a, b, y, h, f, box=x not in (25, 75))
    for x in (25, 75): [g.set(x, 12 + v, z, AIR) for v in (1, 2) for z in (28, 27, 26)]; g.set(x, 15, 28, '#pale')
    # ------------------------------------------------------------------------------------ on top the great hall: three towers before it, ribs with points
    L = Mat('lime'); Y = 18; x0, x1, z0, z1 = C - 18, C + 18, 14, 32
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            for v in range(0, 15): g.set(x, Y + v, z, L.b if d < 2 or v == 14 else '#floor' if v == 0 else AIR)
            if d == 0: g.set(x, Y + 15, z, L.b)
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(0, n + 1):
            if q % 3 == 0:                                              # ribs, each with its point
                x, z = at(q, 1)
                for v in range(0, 16): g.set(x, Y + v, z, L.b)
                x, z = at(q, 0); point(k, x, Y + 16, z, 2); x, z = at(q, 1); g.set(x, Y + 16, z, T.st(OPP[f]))
            elif q % 3 == 1 and 3 < q < n - 3:
                x, z = at(q, 0); x2, z2 = at(q, -1)
                for v in (7, 8, 9, 10): g.set(x, Y + v, z, AIR); g.set(x2, Y + v, z2, '#glass')
                g.set(x, Y + 6, z, T.b)
        for v in (5, 12):
            for q in range(1, n):
                if q % 3 == 2: x, z = at(q, 1); g.put(x, Y + v, z, 'stripped_acacia_log[axis=%s]' % ('z' if f in ('north', 'south') else 'x')); x, z = at(q, 2); g.put(x, Y + v, z, 'stripped_acacia_log[axis=%s]' % ('z' if f in ('north', 'south') else 'x'))
    for x, h, r in ((C, 34, 5), (C - 12, 27, 4), (C + 12, 27, 4)): minar(k, x, 33, r, Y, h)
    for q in range(-1, 2):
        for z in range(28, 40): [g.set(C + q, Y + v, z, AIR) for v in range(1, 6 - (abs(q) == 1))]
    for q in (-2, 2): [g.set(C + q, Y + v, 39, '#teal') for v in range(1, 6)]
    for q in (-1, 0, 1): g.set(C + q, Y + 6, 39, '#teal')
    # ------------------------------------------------------------------------------------ the lower town: awnings, a well under acacias, granaries, pots
    for x, z, h, r in ((22, 74, 7, 5), (77, 72, 8, 5), (36, 68, 6, 4), (64, 80, 6, 4)): k.tree(x, z, 0, 'acacia', h, r)
    for x, z in ((18, 66), (24, 66), (30, 62), (83, 73)): granary(k, x, z, 0)
    for x, z, c in ((32, 80, 'orange'), (40, 76, 'yellow'), (62, 68, 'red'), (70, 66, 'cyan')): stall(k, x, z, 0, c)
    k.fountain(C + 14, 74, 0, 3, role='trim')
    for x, z in ((44, 70), (56, 70), (44, 80), (56, 80)): k.lamp(x, z, 0)
    for _ in range(26):
        x, z = R.randint(14, 86), R.randint(62, 84)
        if g.empty(x, 1, z) and abs(x - C) > 5 and (g.get(x, 0, z) or '').startswith('#pave') and g.empty(x, 2, z): g.set(x, 1, z, R.choice(('decorated_pot[cracked=false,facing=north,waterlogged=false]', 'dead_bush', 'cactus[age=0]' if False else 'dead_bush', 'hay_block[axis=y]')))
    within(k, P, Y)
    k.gate = dict(z=90, half=2, y=(1, 7), under=(91, 97), x=C); k.start = (C, 1, 92)
    k.gunstand(28, 16, 88, 1); k.gunstand(72, 16, 88, 1)
    return k


def point(k, x, y, z, n=1):
    g = k.g; T = Mat('trim')
    for q in range(n): g.set(x, y + q, z, '#wall')
    g.set(x, y + n, z, 'mud_brick_wall'); g.set(x, y + n + 1, z, 'white_terracotta' if False else 'mud_brick_wall') if n > 1 else None


def toron(k, a, b, z, y, f, step=2, axis='x'):
    """Beams standing out of a wall in a row."""
    dx, dz = DIRS[f]
    for q in range(a, b + 1, step): x, zz = (q, z) if axis == 'x' else (z, q); k.g.put(x, y, zz, 'stripped_acacia_log[axis=%s]' % ('z' if dz else 'x')); k.g.put(x + dx, y, zz + dz, 'stripped_acacia_log[axis=%s]' % ('z' if dz else 'x'))


def carve(k, a, b, y0, y1, z, f, axis='x'):
    """A row of tall narrow niches cut into the mud, pale at the back, a string over them and one under."""
    dx, dz = DIRS[f]; T = Mat('trim')
    for q in range(a, b + 1):
        x, zz = (q, z) if axis == 'x' else (z, q); k.g.put(x + dx, y1 + 1, zz + dz, T.sb()); k.g.put(x + dx, y0 - 1, zz + dz, T.sb('top'))
        if (q - a) % 2 == 1:
            for y in range(y0, y1 + 1): k.g.set(x, y, zz, AIR); k.g.set(x - dx, y, zz - dz, '#pale')


def kasbah(k, cx, cz, a, b, y0, h, carve=False, role='wall'):
    """A square tower that draws in as it goes up: slits, a carved band, a crown with four corner points."""
    g = k.g; W, T, BS = Mat(role), Mat('trim'), Mat('base'); top = y0 + h; e = []
    for y in range(y0, top + 1):
        i = int((y - y0) * 2 / (h + 1)) if h > 12 else 0; p, q = a - i + (1 if y < y0 + 2 else 0), b - i + (1 if y < y0 + 2 else 0)
        for dx in range(-p, p + 1):
            for dz in range(-q, q + 1):
                s = abs(dx) == p or abs(dz) == q; t = abs(dx) >= p - 1 or abs(dz) >= q - 1
                g.set(cx + dx, y, cz + dz, (BS.b if y < y0 + 3 else W.b) if t else '#floor' if (y - y0) % 6 == 0 or y == top else AIR)
    p, q = a - 1 if h > 12 else a, b - 1 if h > 12 else b
    for f, n, at in k.sides(cx - p, cz - q, cx + p, cz + q):
        for v in range(top - 7, top - 2):                              # the carved head
            for u in range(1, n):
                if u in (1, n - 1): continue                            # (a row of tall narrow niches under a string, as on the ksour of the Dades: holes strewn in lozenges read as damage)
                x, z = at(u, 0); x2, z2 = at(u, -1)
                if v in (top - 7, top - 3): x, z = at(u, 1); g.put(x, v, z, T.sb('top')) if v == top - 3 else g.put(x, v, z, T.sb()); continue
                if (u - n // 2) % 2 == 0: g.set(x, v, z, AIR); g.set(x2, v, z2, '#pale' if role != 'lime' else '#teal')
        for u in range(-1, n + 2): x, z = at(u, 1); g.put(x, top - 1, z, T.up(OPP[f]))
        for u in range(0, n + 1): x, z = at(u, 0); g.set(x, top + 1, z, W.b if u % 2 == 0 else T.sb())
        m = n // 2
        for v in range(y0 + 6, top - 9, 6):
            for w in range(-4, 5):
                pass
        x, z = at(m, 0); dx, dz = DIRS[f]
        for v in range(y0 + 7, top - 8, 5):
            for o in range(3, -1, -1):
                if not g.empty(x + dx * o, v, z + dz * o): [g.set(x + dx * o, v + j, z + dz * o, AIR if j else T.b) for j in (0, 1, 2)]; g.set(x + dx * (o - 1), v + 1, z + dz * (o - 1), 'iron_bars'); g.set(x + dx * (o - 1), v + 2, z + dz * (o - 1), 'iron_bars'); break
        for v in (top - 9, y0 + 5):
            if v > y0 + 4:
                for u in (1, n - 1) if n < 7 else (1, n // 2, n - 1):
                    x, z = at(u, 1)
                    if v < top - 10: x, z = at(u, 3 if h > 12 else 1)
                    g.put(x, v, z, 'stripped_acacia_log[axis=%s]' % ('z' if dz else 'x'))
    for s in (-1, 1):
        for t in (-1, 1): [g.set(cx + s * p, top + v, cz + t * q, W.b) for v in (1, 2)]; g.set(cx + s * p, top + 3, cz + t * q, 'mud_brick_wall'); g.set(cx + s * p, top + 4, cz + t * q, 'mud_brick_wall') if h > 18 else None
    if h > 14: aloft(k, cx, cz, top, 2 if p > 3 else 1, 'dome' if role == 'red' or (cx + cz) % 3 == 0 else 'step')


def aloft(k, cx, cz, y, r, kind):
    """What stands on a tower's roof: a white dome on four arches where one sits in the evening, or a room that steps in to a point."""
    g = k.g; L, W, T = Mat('lime'), Mat('wall'), Mat('trim'); wood = 'stripped_acacia_log[axis=%s]'
    if kind == 'dome':
        for v in range(1, 5):
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    e = max(abs(a), abs(b)) == r; post = abs(a) == r and abs(b) == r
                    if v == 4: g.set(cx + a, y + v, cz + b, L.b)
                    elif post: g.set(cx + a, y + v, cz + b, L.b)
                    elif e and v == 3: g.set(cx + a, y + v, cz + b, T.up(OPP[outward(a, b)]))
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                if max(abs(a), abs(b)) == r + 1 and (a + b) % 2 == 0: g.put(cx + a, y + 4, cz + b, wood % ('x' if abs(a) > abs(b) else 'z'))
        N = [r, r, max(1, r - 1), 0, -1]
        for i in range(4):
            up = k.disc(N[i + 1]) if N[i + 1] >= 0 else set()
            for q in k.disc(N[i]): g.set(cx + q[0], y + 5 + i, cz + q[1], L.b if q in up or not up else T.st(OPP[outward(*q)]))
        g.set(cx, y + 9, cz, 'mud_brick_wall'); g.set(cx, y + 10, cz, 'white_terracotta'); g.set(cx, y + 3, cz, lantern('lantern', True))
    else:
        for i, (q, h) in enumerate(((r, 3), (r - 1, 2))):
            if q < 0: continue
            b0 = y + 1 + i * 3
            for a in range(-q, q + 1):
                for b in range(-q, q + 1):
                    for v in range(h + 1): g.set(cx + a, b0 + v, cz + b, W.b if v < h else T.b if i == 0 else W.b)
                    if abs(a) == q and abs(b) == q: g.set(cx + a, b0 + h + 1, cz + b, 'mud_brick_wall') if i == 0 else None
            for f, (dx, dz) in DIRS.items(): g.put(cx + dx * (q + 1), b0 + 1, cz + dz * (q + 1), wood % ('x' if dx else 'z')); g.set(cx + dx * q, b0 + 1, cz + dz * q, '#pale') if q else None
        t = y + 1 + 3 + 3; g.set(cx, t, cz, 'mud_brick_wall'); g.set(cx, t + 1, cz, 'mud_brick_wall'); g.set(cx, t + 2, cz, 'white_terracotta')


def wallrun(k, a, b, out, y0, h):
    g = k.g; W, T, BS = Mat('wall'), Mat('trim'), Mat('base'); (x0, z0), (x1, z1) = a, b; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); dx, dz = DIRS[out]; at = lambda q, o: (x0 + ux * q + dx * o, z0 + uz * q + dz * o)
    for q in range(n + 1):
        for v in range(0, h + 1):
            for o in range(-3 - (1 if v < 4 else 0), 1 + (1 if v < 3 else 0)): x, z = at(q, o); g.set(x, y0 + v, z, T.b if v == h and o in (0, -3) else '#pave' if v == h else BS.b if v < 3 else W.b)
        x, z = at(q, 0); g.set(x, y0 + h + 1, z, W.b); (g.set(x, y0 + h + 2, z, W.b), g.set(x, y0 + h + 3, z, 'mud_brick_wall')) if q % 3 == 0 else g.set(x, y0 + h + 2, z, T.sb()) if q % 3 == 1 else None
        if q % 4 == 2: x, z = at(q, 1); g.put(x, y0 + h - 2, z, 'stripped_acacia_log[axis=%s]' % ('z' if dz else 'x')); x, z = at(q, 0); g.set(x, y0 + 6, z, AIR); x, z = at(q, -1); g.set(x, y0 + 6, z, '#base')
        x, z = at(q, -3); g.set(x, y0 + h + 1, z, 'mud_brick_wall') if q % 2 == 0 else None


def mud(k, cx, cz, a, b, y, h, f, role=None, box=True):
    """A house of mud: its walls lean in a little, small windows in white frames, a door, beams out of it, points on its corners, a ladder on some."""
    g = k.g; role = role or ('wall', 'lime', 'red', 'wall', 'lime')[(cx * 7 + cz * 3) % 5]; W, T = Mat(role), Mat('trim'); R = g.rng; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); fr = '#pale' if role != 'lime' else '#teal'
    for v in range(0, h + 1):
        for p in range(-a, a + 1):
            for q in range(-b, b + 1):
                e = abs(p) == a or abs(q) == b; g.set(cx + p, y + v, cz + q, W.b if e or v == h else '#floor' if v == 0 else AIR)
    for p in range(-a, a + 1):
        for q in range(-b, b + 1):
            if abs(p) == a or abs(q) == b: g.set(cx + p, y + h + 1, cz + q, T.sb() if (p + q) % 2 else W.b)
            if abs(p) == a and abs(q) == b: g.set(cx + p, y + h + 1, cz + q, W.b); g.set(cx + p, y + h + 2, cz + q, 'mud_brick_wall')
    for ff, n, at in k.sides(cx - a, cz - b, cx + a, cz + b):
        ax = 'z' if DIRS[ff][1] else 'x'
        for u in range(1, n, 2): x, z = at(u, 1); g.put(x, y + h - 1, z, 'stripped_acacia_log[axis=%s]' % ax)
        for u in range(2, n - 1, 3):
            x, z = at(u, 0)
            if ff == f and abs(u - n // 2) < 2: continue
            for v in ((3,) if h < 8 else (3, h - 3)):
                g.set(x, y + v, z, '#glass'); g.set(x, y + v + 1, z, fr); g.set(x, y + v - 1, z, fr)
    ox, oz = cx + dx * a, cz + dz * b
    for v in (1, 2, 3): g.set(ox, y + v, oz, AIR if v < 3 else fr); [g.set(ox + sx * s, y + v, oz + sz * s, fr) for s in (-1, 1)]
    c = R.choice(k.P['wool'])
    for s in range(-2, 3):
        for o in (1, 2): g.put(ox + sx * s + dx * o, y + 4 - (o == 2) * 0, oz + sz * s + dz * o, '%s_wool' % c if (s % 2 == 0) else 'white_wool') if o == 1 else g.put(ox + sx * s + dx * o, y + 4, oz + sz * s + dz * o, '%s_carpet' % c) if False else None
    k.chest(cx - dx * (a - 1) + sx, y + 1, cz - dz * (b - 1) + sz, f) if box and (cx + cz) % 3 == 0 else k.bed(cx - (a - 1), y + 1, cz, 'north') if b > 2 else None
    g.set(cx, y + h - 1, cz, lantern('lantern', True))


def minar(k, cx, cz, r, y, h):
    """A tower of the great hall: ribs that go up into a cone, rows of beams, an ostrich's egg on its point."""
    g = k.g; W, T = Mat('lime'), Mat('trim')
    for v in range(0, h + 1):
        t = v / h; p = r - (1 if t > .45 else 0) - (1 if t > .78 else 0)
        for dx in range(-p, p + 1):
            for dz in range(-p, p + 1):
                e = max(abs(dx), abs(dz)); g.set(cx + dx, y + v, cz + dz, W.b if e >= p - 1 or v % 7 == 0 and v else '#floor' if v == 0 else AIR)
        for f, n, at in k.sides(cx - p, cz - p, cx + p, cz + p):
            for u in range(0, n + 1, 2 if n % 4 else 2):
                x, z = at(u, 1); g.put(x, y + v, z, W.b)
            if v in (int(h * .3), int(h * .55), int(h * .74)):
                for u in range(1, n, 2): [g.put(*(lambda a: (a[0], y + v, a[1]))(at(u, o)), 'stripped_acacia_log[axis=%s]' % ('z' if DIRS[f][1] else 'x')) for o in (1, 2)]
            if v in (int(h * .4), int(h * .64)): x, z = at(n // 2, 0); [g.set(x, y + v + j, z, '#teal') for j in (0, 1, 2)]
    p = r - 2
    for i in range(0, p * 2 + 3):
        q = p - i / 2
        for dx in range(-p, p + 1):
            for dz in range(-p, p + 1):
                if max(abs(dx), abs(dz)) <= q and max(abs(dx), abs(dz)) + min(abs(dx), abs(dz)) * .4 <= q + .3: g.set(cx + dx, y + h + 1 + i, cz + dz, W.b)
    t = y + h + p * 2 + 2; g.set(cx, t, cz, 'mud_brick_wall'); g.set(cx, t + 1, cz, 'white_concrete'); g.set(cx, t + 2, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for s in (-1, 1):
        for q in (-1, 1): [g.set(cx + s * p, y + h + v, cz + q * p, W.b) for v in (1, 2)]; g.set(cx + s * p, y + h + 3, cz + q * p, 'mud_brick_wall')


def granary(k, cx, cz, y):
    g = k.g
    for v in range(0, 9):
        q = 3.2 * (1 - (v / 9.5) ** 2.4)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz)
                if d <= q + .32: g.set(cx + dx, y + v, cz + dz, '#wall' if d > q - .9 or v == 8 else AIR if v else '#floor')
                elif v in (2, 5) and d <= q + 1.2 and (abs(dx) == abs(dz) or dx == 0 and dz < 0 or dz == 0): g.put(cx + dx, y + v, cz + dz, 'stripped_acacia_log[axis=%s]' % ('x' if abs(dx) > abs(dz) else 'z'))
    for v in (1, 2): g.set(cx, y + v, cz + 3, AIR)
    g.set(cx, y + 9, cz, 'mud_brick_wall'); g.set(cx - 1, y + 1, cz - 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(cx + 1, y + 1, cz - 1, 'hay_block[axis=y]')


def stall(k, x, z, y, c):
    g = k.g
    for a in (-2, 2):
        for b in (-1, 1): [g.set(x + a, y + v, z + b, 'acacia_fence') for v in (1, 2, 3)]
    for a in range(-3, 4):
        for b in (-2, -1, 0, 1, 2): g.set(x + a, y + 4, z + b, '%s_wool' % (c if a % 2 else 'white')) if abs(b) < 2 else g.set(x + a, y + 4, z + b, '%s_carpet' % (c if a % 2 else 'white')) if False else None
    for a in (-1, 0, 1): g.set(x + a, y + 1, z + 1, 'barrel[facing=up,open=false]' if a else 'acacia_slab[type=top,waterlogged=false]', {'id': 'minecraft:barrel'} if a else None)


def within(k, P, Y):
    g = k.g
    for x in range(C - 16, C + 17):
        for z in range(16, 31): g.set(x, Y, z, 'smooth_red_sandstone' if (x + z) % 4 else 'orange_terracotta')
    for x in range(C - 12, C + 13, 6):
        for z in (19, 26):
            if abs(x - C) > 1: [g.set(x, Y + v, z, 'acacia_log[axis=y]' if v not in (1, 13) else 'cut_red_sandstone') for v in range(1, 14)]
    for z in (19, 26): [g.put(x, Y + 13, z, 'stripped_acacia_log[axis=x]') for x in range(C - 16, C + 17)]
    k.throne(C, Y, 18, 'south', 3, 3, cloth='orange_wool'); k.carpet(C - 1, 22, C + 1, 33, Y + 1, 'yellow_wool', None)
    for s in (-1, 1):
        k.chest(C + s * 15, Y + 1, 17, 'south'); k.chest(C + s * 13, Y + 1, 17, 'south'); k.table(C + s * 10, 21, C + s * 10, 24, Y + 1); k.banner(C + s * 5, Y + 11, 15, 'south', long=7)
        for z in (18, 27): g.set(C + s * 9, Y + 11, z, lantern('lantern', True)); [g.set(C + s * 9, Y + v, z, 'chain[axis=y,waterlogged=false]') for v in (12, 13)]
    k.chandelier(C, Y + 13, 24, 3)


CASTLES = {'folk_terra': terra}
