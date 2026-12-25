"""python3 openways.py <citadel template dir> [<out dir>]: (r114) ways into the outer fortress. Walked on foot (walk_all.py) its forts, watchtowers, gun rooms and the whole of the
wall's top were closed boxes: a garrison put there by the game, beds, chests, and no door, bridge or ladder. Here they get them: a ramp and a drawbridge's deck to the forts in the
field, doors to the towers and gun rooms, ladders in shafts up to the wall's walk, a great stair up to each of the four corner forts. Walked again after each."""
import collections, os, sys, time
os.environ.setdefault('R', '656')
import numpy as np
import template_io, walk_all as W

R, Y0 = W.R, W.Y0
SIDES = {'out': 'north east south west', 'right': 'east south west north', 'in': 'south west north east', 'left': 'west north east south'}
KEEP = ('chest', 'barrel', 'hopper', 'ladder', 'bed', 'lantern', 'spawner', 'dispenser', 'observer', 'piston', 'redstone', 'command')


def at(k, u, v):
    return ((u, -v), (v, u), (-u, v), (-v, -u))[k]


def face(k, d):
    return SIDES[d].split()[k]


class Ways:
    def __init__(self, folder):
        self.t = template_io.Template(folder)
        self.done = collections.Counter()

    def put(self, x, y, z, s):
        return self.t.set(x, y, z, s if ':' in s else 'minecraft:' + s)

    def name(self, x, y, z):
        return (self.t.get(x, y, z) or 'minecraft:air').split(':', 1)[1].split('[')[0]

    def look(self):
        g, names = W.load(self.t)
        self.V = np.array([W.tall(n) for n in names], np.float32)[g]
        base = np.array([n.split(':', 1)[1].split('[')[0] for n in names])
        self.lad, self.wat = (base == 'ladder')[g], (base == 'water')[g]
        self.seen = W.walk(self.V, self.lad, self.wat, (R, 65 - Y0, R + 335))
        self.g, self.names, self.base = g, names, base
        return self

    def reached(self, x, y, z):
        return bool(self.seen[x + R, y - Y0, z + R])

    def stands(self, x, y, z):
        a, b, c = x + R, y - Y0, z + R
        return self.V[a, b, c] <= .6 and self.V[a, b + 1, c] == 0 and (self.V[a, b, c] > 0 or self.V[a, b - 1, c] in (1, .5))

    def part(self, x, y, z):
        """The cells of the closed part one stands in there."""
        a0, c0 = max(0, x + R - 100), max(0, z + R - 100)
        n = slice(a0, x + R + 101), slice(None), slice(c0, z + R + 101)
        c = W.walk(self.V[n], self.lad[n], self.wat[n], (x + R - a0, y - Y0, z + R - c0))
        return [(int(a) + a0 - R, int(b) + Y0, int(d) + c0 - R) for a, b, d in np.argwhere(c)]

    # ------------------------------------------------------------------------------------------------- the forts in the field
    def fort(self, k):
        """The earth ring's causeway stood three over the field, and the ditch behind it five wide without a bridge."""
        for v0, step, up in ((600, 1, 'in'), (540, -1, 'out')):
            for i in range(3):                                                          # i = 0 next to the deck
                v = v0 + step * (i + 1)
                for u in range(-4, 5):
                    x, z = at(k, u, v)
                    top = 67 - i
                    for y in range(65, top):
                        self.put(x, y, z, 'stone_bricks')
                    self.put(x, top, z, 'polished_andesite' if abs(u) == 4 else 'stone_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % face(k, up))
        for v0, v1 in ((585, 589), (549, 553)):
            for v in range(v0, v1 + 1):
                for u in range(-3, 4):
                    x, z = at(k, u, v)
                    self.put(x, 67, z, 'spruce_planks')
                    if abs(u) == 2:
                        self.put(x, 66, z, 'stripped_spruce_log[axis=%s]' % ('z' if k % 2 == 0 else 'x'))
                    if abs(u) == 3:
                        a, b = ('north', 'south') if k % 2 == 0 else ('east', 'west')
                        rail = {'north': 'false', 'south': 'false', 'east': 'false', 'west': 'false', a: 'true', b: 'true'}
                        self.put(x, 68, z, 'spruce_fence[east=%(east)s,north=%(north)s,south=%(south)s,waterlogged=false,west=%(west)s]' % rail)
        self.done['forts'] += 1

    # ------------------------------------------------------------------------------------------------- the four corner forts
    def corner(self, sx, sz):
        """Their gates stand seven over the lane and four under the court, with no stair on either side."""
        up = 'east' if sx > 0 else 'west'
        stair = 'stone_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % up
        for i in range(7):                                                              # i = 0 next to the sill
            x = sx * (400 - i)
            for d in range(-4, 5):
                z = sz * (440 + d)
                for y in range(65, 71 - i):
                    self.put(x, y, z, 'stone_bricks')
                self.put(x, 71 - i, z, 'polished_andesite' if abs(d) == 4 else stair)
                for y in range(72 - i, 77):
                    self.put(x, y, z, 'air')
            for d in (-4, 4):
                if i % 3 == 0:
                    self.put(x, 72 - i, sz * (440 + d), 'lantern[hanging=false,waterlogged=false]')
        for x in range(390, 397):                                                       # the foot of it: a gravelled apron joined to the lane, not a field
            for d in range(-6, 5):
                z = sz * (440 + d)
                if abs(d) <= 4 and x >= 394:
                    continue
                if self.name(sx * x, 65, z) not in ('oak_leaves',):
                    self.put(sx * x, 65, z, 'air')
                    self.put(sx * x, 64, z, 'gravel')
        for i in range(4):
            x = sx * (409 + i)
            for d in range(-3, 4):
                z = sz * (440 + d)
                self.put(x, 72 + i, z, stair)
                for y in range(73 + i, 76):
                    self.put(x, y, z, 'air')
        self.done['corner forts'] += 1

    # ------------------------------------------------------------------------------------------------- a door through a wall
    def door(self, P, far=7, wood='spruce'):
        """From the closed part P straight through its wall to where one already comes; the way nearest the middle of a side, towards the palace first."""
        S = set(P)
        cx, cz = sum(p[0] for p in P) / len(P), sum(p[2] for p in P) / len(P)
        best = None
        for (a, b, c) in P:
            if not self.stands(a, b, c):
                continue
            for d, (dx, dz) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if (a + dx, b, c + dz) in S:
                    continue
                n, ok = 0, True
                while n < far and ok:
                    n += 1
                    q = a + dx * n, c + dz * n
                    if abs(q[0]) > R - 3 or abs(q[1]) > R - 3:
                        ok = False
                        break
                    hit = next((h for h in (0, -1, 1) if self.reached(q[0], b + h, q[1]) and self.stands(q[0], b + h, q[1])), None)
                    if hit is not None:
                        break
                    if any(m in self.name(q[0], b + h, q[1]) for h in (0, 1) for m in KEEP) or self.name(q[0], b - 1, q[1]) in ('air', 'water', 'lava'):
                        ok = False
                if not ok or n >= far or n < 2:
                    continue
                out = (a + dx * n) * (a + dx * n) + (c + dz * n) * (c + dz * n) > a * a + c * c
                cost = n * 2 + (abs(c - cz) if dx else abs(a - cx)) + (20 if out else 0) + (3 if hit else 0) + (6 if self.V[a + R, b - Y0, c + R] > 0 else 0)
                if best is None or cost < best[0]:
                    best = cost, (a, b, c), (dx, dz), n, hit
        if best is None:
            return False
        _, (a, b, c), (dx, dz), n, hit = best
        way = 'north' if dz < 0 else 'south' if dz > 0 else 'east' if dx > 0 else 'west'
        back = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[way]
        for i in range(1, n):
            for h in (0, 1):
                self.put(a + dx * i, b + h, c + dz * i, 'air')
        if hit == 1:                                                                   # out there it is one higher: room for the head on the last pace
            self.put(a + dx * (n - 1), b + 2, c + dz * (n - 1), 'air')
            if n > 2:
                self.put(a + dx * (n - 1), b, c + dz * (n - 1), 'stone_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % way)
        i = max(1, n // 2)
        for h, half in ((0, 'lower'), (1, 'upper')):
            self.put(a + dx * i, b + h, c + dz * i, '%s_door[facing=%s,half=%s,hinge=left,open=false,powered=false]' % (wood, way, half))
        if hit == -1:                                                                 # a step before it
            q = a + dx * n, c + dz * n
            if self.name(q[0], b - 1, q[1]) in ('air', 'short_grass'):
                self.put(q[0], b - 1, q[1], 'stone_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % back)
        self.done['doors'] += 1
        self.now(P, [(a + dx * i, b + h, c + dz * i) for i in range(1, n) for h in (0, 1)])
        return (a, b, c), way, n

    def now(self, P, air=()):
        for x, y, z in air:
            self.V[x + R, y - Y0, z + R] = 0
        for x, y, z in list(P) + [q for q in air]:
            self.seen[x + R, y - Y0, z + R] = True

    # ------------------------------------------------------------------------------------------------- a ladder from the floor below
    def hatch(self, P, deep=12):
        """The closed floor P from a place under it where one already comes (or, from it, down to a closed one's neighbour): a ladder on a wall, through the floor."""
        cx, cz = sum(p[0] for p in P) / len(P), sum(p[2] for p in P) / len(P)
        best = None
        for (a, b, c) in P:
            if not self.stands(a, b, c) or self.V[a + R, b - Y0, c + R] > 0:
                continue
            b0, thick = b - 1, 0
            while b0 > Y0 + 2 and b - b0 < deep and not self.reached(a, b0, c):
                if self.V[a + R, b0 - Y0, c + R] > 0:
                    thick += 1
                b0 -= 1
            if not self.reached(a, b0, c) or thick > 4 or b - b0 < 2:
                continue
            while self.reached(a, b0 - 1, c):
                b0 -= 1
            ys = range(b0, b)
            if any(m in self.name(a, y, c) for y in ys for m in KEEP):
                continue
            for d, (dx, dz) in (('north', (0, 1)), ('south', (0, -1)), ('west', (1, 0)), ('east', (-1, 0))):
                if all(self.V[a + dx + R, y - Y0, c + dz + R] == 1 and not any(m in self.name(a + dx, y, c + dz) for m in ('glass', 'leaves', 'pane') + KEEP) for y in ys):
                    cost = thick * 4 + (b - b0) + .1 * (abs(a - cx) + abs(c - cz))
                    if best is None or cost < best[0]:
                        best = cost, a, b, c, b0, d
        if best is None:
            return False
        _, a, b, c, b0, d = best
        for yy in range(b0, b):
            self.put(a, yy, c, 'ladder[facing=%s,waterlogged=false]' % d)
            self.lad[a + R, yy - Y0, c + R] = True
        self.now(P, [(a, yy, c) for yy in range(b0, b)])
        self.done['hatches'] += 1
        return (a, b, c), b0, d

    # ------------------------------------------------------------------------------------------------- up to a platform
    def pier(self, x, y, z):
        """A platform one can only fall from: a pier under its edge with a ladder on it. (x, y, z): where one stands on it."""
        top, q = {(x, z)}, [(x, z)]
        while q:                                                                        # the platform's own floor, and nothing under it
            a, c = q.pop()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = a + dx, c + dz
                if p not in top and len(top) < 900 and self.stands(p[0], y, p[1]) and self.V[p[0] + R, y - 1 - Y0, p[1] + R] == 1:
                    top.add(p)
                    q.append(p)
        best = None
        for a, c in top:
            for d, (dx, dz) in (('north', (0, -1)), ('south', (0, 1)), ('west', (-1, 0)), ('east', (1, 0))):
                u, v = a + dx, c + dz
                if (u, v) in top or self.V[u + R, y - Y0, v + R] > 0 or self.V[u + R, y + 1 - Y0, v + R] > 0 or self.V[a + R, y - Y0, c + R] > 0:
                    continue
                g = y - 1
                while g > Y0 + 2 and self.V[u + R, g - Y0, v + R] == 0:
                    g -= 1
                g += 1
                if not self.reached(u, g, v) or y - g < 2 or y - g > 16 or self.wat[u + R, g - Y0, v + R]:
                    continue
                if any(self.name(u, k, v) not in ('air', 'light', 'short_grass') for k in range(g, y)) or any(m in self.name(a, k, c) for k in range(g, y - 1) for m in KEEP):
                    continue
                cost = y - g + .05 * (abs(a - x) + abs(c - z)) + (4 if self.name(u, g - 1, v) in ('farmland',) else 0) + (0 if u * u + v * v < a * a + c * c else 2)
                if best is None or cost < best[0]:
                    best = cost, a, c, u, v, g, d
        if best is None:
            return False
        _, a, c, u, v, g, d = best
        for k in range(g, y):
            if self.V[a + R, k - Y0, c + R] != 1:
                self.put(a, k, c, 'polished_andesite' if k == y - 2 else 'stone_bricks')
                self.V[a + R, k - Y0, c + R] = 1
            self.put(u, k, v, 'ladder[facing=%s,waterlogged=false]' % d)
            self.lad[u + R, k - Y0, v + R] = True
        self.now([(p, y, r) for p, r in top], [(u, k, v) for k in range(g, y)])
        self.done['piers'] += 1
        return (a, y, c), g, d

    # ------------------------------------------------------------------------------------------------- up to the wall's walk
    def shaft(self, k, u0, u1, want):
        """A ladder in the thickness of the wall, from the lane behind it to the walk at 101; [u0, u1]: where along the wall."""
        mid = (u0 + u1) / 2
        for u in sorted(range(u0, u1 + 1), key=lambda u: abs(u - mid)):
            for v in (470, 471, 469):
                x, z = at(k, u, v)
                bx, bz = at(k, u, v - 1)
                if (x, 101, z) not in want:
                    continue
                col = [self.name(x, y, z) for y in range(65, 101)] + [self.name(bx, y, bz) for y in range(65, 101)]
                if any(m in n for n in col for m in KEEP) or any(self.V[bx + R, y - Y0, bz + R] != 1 for y in range(67, 101)):
                    continue
                n = 0
                while n < 9 and not self.reached(*(lambda q: (q[0], 65, q[1]))(at(k, u, v - 1 - n))):
                    n += 1
                if n >= 9 or any(m in self.name(*(lambda q: (q[0], y, q[1]))(at(k, u, v - 1 - j))) for j in range(n) for y in (65, 66) for m in KEEP):
                    continue
                for y in range(65, 101):
                    self.put(x, y, z, 'ladder[facing=%s,waterlogged=false]' % face(k, 'out') if y > 66 else 'air')
                # at its foot the way in: the ladder's own back wall is open there, so the first rungs hang on the side
                for y in (65, 66):
                    self.put(x, y, z, 'ladder[facing=%s,waterlogged=false]' % face(k, 'right'))
                    lx, lz = at(k, u - 1, v)
                    self.put(lx, y, lz, 'stone_bricks')
                for j in range(n):
                    qx, qz = at(k, u, v - 1 - j)
                    for y in (65, 66):
                        self.put(qx, y, qz, 'air')
                qx, qz = at(k, u, v - 1 - n // 2)
                for y, half in ((65, 'lower'), (66, 'upper')):
                    self.put(qx, y, qz, 'spruce_door[facing=%s,half=%s,hinge=left,open=false,powered=false]' % (face(k, 'out'), half))
                self.done['ladders'] += 1
                return u, v
        return None


if __name__ == '__main__':
    T = time.time()
    w = Ways(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    for k in range(4 if 'more' not in sys.argv else 0):
        w.fort(k)
    for sx in (-1, 1) if 'more' not in sys.argv else ():
        for sz in (-1, 1):
            w.corner(sx, sz)
    w.look()
    print('after the forts and corners', int(w.seen.sum()))
    import json
    G = [e for e in json.load(open(os.path.join(sys.argv[1], 'garrison.json')))['entries'] if e['role'] != 'TANK' and max(abs(e['x']), abs(e['z'])) < R - 8 and Y0 < e['y'] < W.Y1 - 4]
    for turn in range(4) if 'more' not in sys.argv else (1,):
        hop = (w.base == 'hopper')
        want = [(e['x'], e['y'], e['z']) for e in G]
        for m in (np.array(['_bed[' in n and 'part=foot' in n for n in w.names]), np.isin(w.base, ('chest', 'barrel', 'trapped_chest'))):
            want += [(int(x) - R, int(y) + Y0, int(z) - R) for x, y, z in np.argwhere(m[w.g]) if not hop[w.g[x, y - 1, z]]]
        shut, made = [], 0
        for x, y, z in want:
            if any(w.reached(x + i, y + h, z + j) for h in (0, 1, -1) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            q = next(((x + i, y + h, z + j) for h in (0, 1, -1) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)) if w.stands(x + i, y + h, z + j)), None)
            if q is None:
                continue
            r, P = None, w.part(*q)
            if any(w.reached(*p) for p in P):
                r = w.pier(*q)
            else:
                if y >= 98 and max(abs(x), abs(z)) in range(466, 482):
                    for k in range(4):
                        inv = (lambda a, b: (a, -b), lambda a, b: (b, a), lambda a, b: (-a, b), lambda a, b: (-b, -a))[k]
                        U = [inv(a, c)[0] for a, b, c in P if b == 101 and inv(a, c)[1] == 470]
                        if U:
                            r = w.shaft(k, min(U), max(U), {p for p in P if p[1] == 101})
                            if r:
                                w.now(P)
                            break
                r = r or w.door(P) or w.hatch(P) or w.door(P, 13)
            if r:
                made += 1
                if turn:
                    print('   again', (x, y, z), q, r)
            else:
                shut.append((x, y, z))
        print('turn', turn, 'made', made, 'still shut', len(shut), dict(w.done), shut[:12])
        w.look()
        if not made:
            break
    w.t.save(out)
    print(dict(w.done), round(time.time() - T, 1), 's')
