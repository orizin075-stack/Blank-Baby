"""housekit.py (r113): a house in the making: walls by a rule, a door, floors, ladders; and what stands in it is put where it stands in nobody's way (fit): against a wall, never where a room or a
stair would be cut off by it."""
import functools
from castlekit import *  # noqa: F401,F403

OPEN = ('lantern', 'torch', 'carpet', 'ladder', 'campfire', 'banner', 'rod', 'chain', '_door', 'vine', 'flower', 'pressure', 'bell', 'candle', 'short_grass', 'petals', 'fern', 'tulip', 'poppy', 'allium', 'bluet', 'daisy', 'cornflower', 'dead_bush', 'hanging_roots')


@functools.lru_cache(maxsize=None)
def name(s):
    return None if s is None else s.split('[')[0].replace('minecraft:', '')


@functools.lru_cache(maxsize=None)
def is_open(s):
    n = name(s)
    return n is None or n in ('air', 'cave_air', 'light') or n == 'snow' and any('layers=%d]' % q in s for q in (1, 2, 3, 4)) or any(q in n for q in OPEN) and 'trapdoor' not in n and n not in ('sea_lantern', 'jack_o_lantern')


class Home:
    def __init__(self, nm, P, seed=0, **k):
        P = dict(P); P.update(k); self.p = Plan(nm, P, seed); self.g, self.P, self.nm = self.p.g, P, nm
        w = dict(plank=P['plank'], log=P.get('log') or P['post'].split('[')[0], fence=P['fence'], slab=P['slab'], st=P['st'], trap=P['trap'], door=P['door'])
        g = self.g; self.h = Hand(self.p, lambda y=9, y0=0: g.rng.choice(P['base']), P['trim'], P['stonest'], P['stoneslab'], P['roof'], P['roofst'], P['roofslab'], P['glass'], w, None, P['stonewall'])
        self.start = None; self.keepoff = set()

    def base(self):
        return self.g.rng.choice(self.P['base'])

    def log(self, a='y'):
        return self.h.wood['log'] + '[axis=%s]' % a

    # ------------------------------------------------------------------------------------------- shell
    def walls(self, x0, z0, x1, z1, y0, y1, W, floor=None, foot=None, keep=False):
        """W(k, n, v, H, face, corner) -> the block of a wall's k-th place of n, v over the floor; None leaves what is there."""
        g = self.g; H = y1 - y0
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ex, ez = x in (x0, x1), z in (z0, z1); cor = ex and ez
                if not (ex or ez):
                    for y in range(y0, y1 + 1):
                        if not keep or g.get(x, y, z) is None:
                            g.set(x, y, z, (floor or self.P['floor']) if y == y0 else AIR)
                    continue
                f = ('north' if z == z0 else 'south') if ez else ('west' if x == x0 else 'east'); k, n = (x - x0, x1 - x0) if ez else (z - z0, z1 - z0)
                for y in range(y0, y1 + 1):
                    v = y - y0; s = (foot or self.base()) if v == 0 and foot != 0 else W(k, n, v, H, f, cor)
                    if s is not None:
                        g.set(x, y, z, s)

    def clear(self, x0, y0, z0, x1, y1, z1, s=AIR):
        self.g.box(x0, y0, z0, x1, y1, z1, s)

    def door(self, x, y, z, face='south', step=True, two=False, main=True):
        g = self.g; dx, dz = DIRS[face]; sx, sz = abs(dz), abs(dx)
        for q in ((0, 1) if two else (0,)):
            self.p.door(x + sx * q, y, z + sz * q, face, 'left' if q == 0 else 'right')
            for k in (1, 2):
                for v in (0, 1):
                    if k == 1 or not is_open(g.get(x + sx * q + dx * k, y + v, z + sz * q + dz * k)):
                        g.set(x + sx * q + dx * k, y + v, z + sz * q + dz * k, AIR) if k == 1 else None
            if step:
                g.set(x + sx * q + dx, y - 1, z + sz * q + dz, stair(self.P['stonest'], OPP[face]) if y > 1 or True else self.P['stone'])
            self.keepoff |= {(x + sx * q - dx, y, z + sz * q - dz), (x + sx * q - 2 * dx, y, z + sz * q - 2 * dz)}
        if main:
            self.start = (x - dx, y, z - dz)

    def hole(self, x, y, z, face='south', w=1, h=3, start=True):
        """An opening without a door, w wide to either hand of its middle... (2w - 1)."""
        dx, dz = DIRS[face]; sx, sz = abs(dz), abs(dx)
        for q in range(-w + 1, w):
            for v in range(h):
                self.g.set(x + sx * q, y + v, z + sz * q, AIR)
            self.keepoff |= {(x + sx * q - dx, y, z + sz * q - dz), (x + sx * q, y, z + sz * q)}
        if start:
            self.start = (x - dx, y, z - dz)

    def up(self, x, z, y0, y1, face):
        """A ladder from one floor to the next, on the wall behind it."""
        dx, dz = DIRS[face]
        for y in range(y0 + 1, y1 + 1):
            self.g.set(x, y, z, S('ladder', facing=face, waterlogged='false'))
            if is_open(self.g.get(x - dx, y, z - dz)):
                self.g.set(x - dx, y, z - dz, self.log())
        self.g.set(x, y1 + 1, z, AIR); self.g.set(x, y1 + 2, z, AIR)
        for y in (y0 + 1, y1 + 1):
            self.keepoff |= {(x + dx, y, z + dz), (x, y, z)}

    # ------------------------------------------------------------------------------------------- what stands in it
    def _stand(self, c):
        g = self.g; x, y, z = c
        if not (is_open(g.get(x, y, z)) and is_open(g.get(x, y + 1, z))):
            return self._low(c) and is_open(g.get(x, y + 1, z)) and is_open(g.get(x, y + 2, z))
        b = g.get(x, y - 1, z); n = name(b)
        if name(g.get(x, y, z)) == 'ladder' or n == 'ladder':
            return True
        return not is_open(b) and not (n.endswith('_wall') or n.endswith('_fence') or 'trapdoor' in n) or n and n.endswith('carpet')

    def _low(self, c):
        s = self.g.get(*c) or ''
        return 'stairs' in s and 'half=bottom' in s or 'slab' in s and 'type=bottom' in s

    def reach(self, block=()):
        a = self.start; seen = {a}; Q = [a]; lad = lambda c: not self.feet and name(self.g.get(*c)) == 'ladder'; L = getattr(self, 'lim', (3, 52))
        while Q:
            n = []
            for (x, y, z) in Q:
                for dx, dz in DIRS.values():
                    for dy in (0, 1, -1):
                        c = (x + dx, y + dy, z + dz)
                        if c in seen or c in block or not (L[0] <= c[0] <= L[1] and L[0] <= c[2] <= L[1]) or not self._stand(c):
                            continue
                        if dy == 1 and not is_open(self.g.get(x, y + 2, z)):
                            continue
                        seen.add(c); n.append(c); break
                for dy in (1, -1):
                    c = (x, y + dy, z)
                    if c not in seen and c not in block and (lad((x, y, z)) or lad(c)) and self._stand(c):
                        seen.add(c); n.append(c)
            Q = n
        return seen

    feet = False

    def _walled(self, c):
        return all(any(not is_open(self.g.get(c[0] + dx * q, c[1] + 1, c[2] + dz * q)) for q in range(1, 20)) for dx, dz in DIRS.values())

    def _roofed(self, c):
        return any(not is_open(self.g.get(c[0], y, c[2])) for y in range(c[1] + 2, min(64, c[1] + 16)))

    def fit(self, items, lights=True, box=None):
        """items: (what, where, how many) with where 'low' or 'high' (the ground floor, the top one). Says what did not find room."""
        g, P = self.g, self.P; left = []
        R = self.reach(); room = {c for c in R if self._roofed(c) and not self._low(c) and (box is None or box[0] <= c[0] <= box[2] and box[1] <= c[2] <= box[3])}; used = set()
        free = lambda c: c in room and c not in used and c not in self.keepoff and name(g.get(*c)) in (None, 'air') and not self._low((c[0], c[1] - 1, c[2])) and name(g.get(c[0], c[1] - 1, c[2])) != 'ladder'
        self.feet = True; onfoot = self.reach({q for q, v in g.c.items() if v and '_door[' in v}) & room; onfoot = onfoot if len(onfoot) > 12 else self.reach(); self.feet = False       # (r114) where a villager comes to: he climbs no ladder, and stood under his bed all night; and within doors: two beds had been made on a chimney's shoulder
        ys = sorted({c[1] for c in room}); floors = [y for y in ys if sum(1 for c in room if c[1] == y) >= 5]
        if not floors:
            return ['no room at all from %s' % (self.start,)]
        def whole(cs):
            block = used | set(cs); now = self.reach(block); return all(c in now for c in room - block)
        def sides(c):
            return [f for f, (dx, dz) in DIRS.items() if not is_open(g.get(c[0] + dx, c[1], c[2] + dz)) and not is_open(g.get(c[0] + dx, c[1] + 1, c[2] + dz)) or (c[0] + dx, c[1], c[2] + dz) in used]
        for what, where, many in items:
            for _ in range(many):
                fl = floors[0] if where == 'low' else floors[-1]; order = [y for y in ([fl] + [f for f in (floors if where == 'low' else floors[::-1]) if f != fl])]; done = False
                for y, walk in [(y, w) for w in ((2, 1, 0) if what == 'bed' else (0,)) for y in order]:
                    cs = [c for c in room if c[1] == y and free(c) and (not walk or c in onfoot and (walk == 1 or self._walled(c)))]
                    if what == 'bed':
                        op = []
                        for c in cs:
                            for f, (dx, dz) in DIRS.items():
                                hd = (c[0] + dx, c[1], c[2] + dz)
                                if free(hd) and f in sides(hd):
                                    op.append((-len(sides(hd)) - .5 * len(sides(c)) - (.4 if f == 'north' else 0), c, hd, f))
                        for _s, c, hd, f in sorted(op)[:14]:
                            if whole((c, hd)):
                                self.p.bed(*c, f); used |= {c, hd}; done = True; break
                    else:
                        op = sorted((-min(2, len(sides(c))), (c[0] * 7 + c[2] * 13 + len(used)) % 11, c) for c in cs if sides(c))
                        for _s, _t, c in op[:16]:
                            if whole((c,)):
                                f = OPP[next((q for q in sides(c) if (c[0] + DIRS[q][0], c[1], c[2] + DIRS[q][1]) not in used), sides(c)[0])]; self._put(what, c, f); used.add(c); done = True; break
                    if done:
                        break
                if not done:
                    left.append(what)
        self.used = used
        if lights:
            outs = 0
            for y in floors:
                hung = []
                for c in sorted((c for c in room if c[1] == y), key=lambda c: (len(sides(c)), c)):
                    if not self._walled(c) and (outs >= 2 or abs(c[0] - self.start[0]) + abs(c[2] - self.start[2]) > 6): continue   # (seen in the finished towns: a string of lanterns under every eave) out of doors two by the door; elsewhere a light that is not seen (lit)
                    if all(abs(c[0] - q[0]) + abs(c[2] - q[2]) >= 7 for q in hung):
                        up = next((v for v in range(y + 1, y + 9) if not is_open(g.get(c[0], v, c[2]))), None)
                        if up and up > y + 4 and (not self._walled(c) or not all(any(not is_open(g.get(c[0] + dx * q, y + 1, c[2] + dz * q)) for q in range(1, 14)) for dx, dz in DIRS.values())): continue                             # (under a high eave a lamp hung on a long chain like a pipe)
                        if up and any(name(g.get(c[0], v, c[2])) == 'ladder' for v in range(y, up)):
                            continue                                    # (a lamp on its chain cut the ladder)
                        if up and up - 1 >= y + 2 and name(g.get(c[0], up - 1, c[2])) in (None, 'air') and not ('stairs' in g.get(c[0], up, c[2]) and 'half=bottom' not in g.get(c[0], up, c[2]) and False):
                            v = up - 1
                            while v > y + 3:
                                g.set(c[0], v, c[2], 'chain[axis=y,waterlogged=false]'); v -= 1
                            g.set(c[0], v, c[2], lantern(P['lamp'], True)); hung.append(c); outs += not self._walled(c)
        return left

    def _put(self, what, c, f):
        g, P = self.g, self.P; side = {'north': 'east', 'south': 'east', 'east': 'north', 'west': 'north'}[f]
        if what in ('chest', 'barrel'):
            self.p.chest(*c, f, what); return
        if what == 'shelf':
            g.set(*c, 'bookshelf'); g.set(c[0], c[1] + 1, c[2], 'bookshelf'); return
        if what == 'rack':
            g.set(*c, P['slab'] + '[type=top,waterlogged=false]'); g.set(c[0], c[1] + 1, c[2], 'iron_bars'); return
        if what == 'pot':
            g.set(*c, 'decorated_pot[cracked=false,facing=%s,waterlogged=false]' % f); return
        g.set(*c, {'anvil': 'anvil[facing=%s]' % side, 'grindstone': 'grindstone[face=floor,facing=%s]' % f, 'stonecutter': 'stonecutter[facing=%s]' % f, 'furnace': 'furnace[facing=%s,lit=false]' % f, 'smoker': 'smoker[facing=%s,lit=false]' % f,
                   'blast': 'blast_furnace[facing=%s,lit=true]' % f, 'loom': 'loom[facing=%s]' % f, 'cauldron': 'water_cauldron[level=3]', 'hay': 'hay_block[axis=y]', 'craft': 'crafting_table', 'smith': 'smithing_table', 'fletch': 'fletching_table', 'brew': 'brewing_stand[has_bottle_0=false,has_bottle_1=false,has_bottle_2=false]', 'lectern': 'lectern[facing=%s,has_book=false,powered=false]' % f, 'carto': 'cartography_table', 'compost': 'composter[level=0]',
                   'wool': ('white_wool', 'red_wool', 'yellow_wool', 'blue_wool')[(c[0] + c[2]) % 4]}[what])

    def tables(self, spots, y):
        g, P = self.g, self.P
        for x, z in spots:
            g.set(x, y, z, P['fence']); g.set(x, y + 1, z, '%s_pressure_plate[powered=false]' % P['slab'].replace('_slab', '')); g.set(x - 1, y, z, stair(P['st'], 'west')); g.set(x + 1, y, z, stair(P['st'], 'east'))

    def smoke(self, x, z, y0, y1, mat=None):
        for y in range(y0, y1):
            self.g.set(x, y, z, mat if isinstance(mat, str) else self.g.rng.choice(mat or self.P['base']))
        self.g.set(x, y1, z, FIRE)

    def sign(self, x, y, z, face, wool):
        """A board on an arm of wood, out over the street."""
        dx, dz = DIRS[face]; g = self.g
        g.set(x, y, z, self.P['fence']); g.set(x + dx, y, z + dz, self.P['fence']); g.set(x + dx, y - 1, z + dz, wool)

    def flagpole(self, x, y, z, n, wool, way=1):
        for k in range(n):
            self.g.set(x, y + k, z, self.P['fence'])
        self.h.flag(x, y + n - 1, z, wool, 3, 2, way)


SETS = {'home_1': [('bed', 'high', 2), ('chest', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1)],
        'home_2': [('bed', 'high', 3), ('chest', 'low', 1), ('chest', 'high', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('shelf', 'low', 1)],
        'home_3': [('bed', 'high', 3), ('chest', 'low', 1), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1)],
        'store': [('chest', 'low', 4), ('barrel', 'low', 4), ('hay', 'low', 5)],
        'forge': [('blast', 'low', 2), ('smith', 'low', 2), ('anvil', 'low', 2), ('craft', 'low', 1), ('stonecutter', 'low', 1), ('grindstone', 'low', 1), ('chest', 'low', 2), ('barrel', 'low', 1), ('cauldron', 'low', 1), ('rack', 'low', 2)],
        'tavern': [('bed', 'high', 6), ('smoker', 'low', 1), ('chest', 'low', 1), ('barrel', 'low', 3)],
        'barracks': [('bed', 'high', 8), ('chest', 'low', 2), ('fletch', 'low', 1), ('smith', 'low', 1), ('rack', 'low', 3)],
        'tower': [('chest', 'low', 1), ('barrel', 'low', 1)]}
