"""(r113, the user: "村人王国の宮殿は…ダンジョンとしてひどいし建物としてもセンスが無い", "装飾と威圧感が足りない") The villagers' kingdom
anew: a walled city on a canal, its palace on a terrace, and under it a dungeon of three storeys.

    python3 -I tools/mc/kingdomgen.py <overlay dir>

Writes structure/royal036/kingdom_{0,1}_{0,1}.nbt (GrandRealmStructure's four pieces of 128; the ground 52, no turning).
The forbidden vault under the town keeps its place and its watchers block for block (kingdom_vault.json).

The dungeon: three ways in (the chapel's crypt stair, a hidden door behind the throne, a grate on the canal's quay); a
great well through all storeys, the sealed door at its foot in sight from the top; three wings, each with a seal (the
kings' tombs, the cistern, the prison), more than one way between any two of them; closed fights (DungeonGates), traps,
hidden rooms, treasure seen through bars before it can be reached; the great cavern behind the sealed door, and a way
straight up from it into the town.
"""
import json
import math
import os
import re
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fortgen as F  # noqa: E402
import royalty as Y  # noqa: E402
from fortgen import VEC, RIGHT, NS, frame, hanging, gun, secret, brazier, trap, flamer  # noqa: E402
from structgen import Byte, Double, Float, Int, IntArray, L, OPP, item  # noqa: E402

F.G, F.S = 52, 53
G, S = 52, 53
TR = G + 14                      # the palace's court, on its rock
SLATE = 'deepslate_tiles'
HERE = os.path.dirname(os.path.abspath(__file__))
OPEN = 'cave_air'


class City(F.Fort):
    """The whole city on one canvas; below the ground a room is written out as cave air (StructureFooting keeps the rock)."""
    low_stones = ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate')
    white = ('quartz_bricks', 'smooth_quartz', 'calcite', 'quartz_bricks')

    def set(self, x, y, z, s, nbt=None):
        x, y, z = int(x), int(y), int(z)
        if self.ok(x, y, z):
            self.b[(x, y, z)] = (s, nbt)

    def get(self, x, y, z):
        s = self.b.get((x, y, z), (None, None))[0]
        return None if s == OPEN else s

    def cut(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    if y <= G:
                        self.set(x, y, z, OPEN)
                    else:
                        self.b.pop((x, y, z), None)

    def put(self, x, y, z, s, nbt=None):
        if self.get(x, y, z) is None:
            self.set(x, y, z, s, nbt)

    def pale(self, x, y, z):
        """Limestone, one colour to a face (r114; it was stained in streaks of six stones), rough at the foot; painted by royalty.py."""
        if self.kit:
            if y < TR + 3:
                return 'stone_bricks'
            self.walls.add((int(x), int(y), int(z)))
            return 'calcite'
        streak = math.sin(x * 1.9 + z * 2.3) * .5 + math.sin(x * .31 - z * .27) * .5
        t = (y - TR) / 26 + streak * .16 + (self.r.random() - .5) * .34
        if t < .10:
            return 'stone_bricks' if self.r.random() < .7 else 'andesite'
        if t < .24:
            return self.r.choice(('stone_bricks', 'andesite', 'diorite', 'polished_diorite'))
        if t < .42:
            return self.r.choice(('diorite', 'polished_diorite', 'polished_diorite', 'calcite'))
        if t < .80:
            return self.r.choice(('calcite', 'calcite', 'polished_diorite', 'quartz_bricks'))
        return self.r.choice(('calcite', 'quartz_bricks', 'quartz_bricks', 'smooth_quartz'))

    def deep(self, x, y, z):
        n = math.sin(x * .4 + y * .3) + math.sin(z * .37 - y * .2)
        k = self.r.random() + n * .07
        return self.low_stones[0 if k < .68 else 1 if k < .82 else 2 if k < .93 else 3]

    def room(self, x0, y0, z0, x1, y1, z1, wall=None, floor=None):
        """A room underground, its inside given: a shell of one round it (never through another room), its floor under it."""
        w = wall or self.deep
        for x in range(x0 - 1, x1 + 2):
            for y in range(y0 - 1, y1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                        self.set(x, y, z, OPEN)
                    elif (x, y, z) not in self.b:
                        m = floor if y == y0 - 1 and floor else w
                        self.set(x, y, z, m(x, y, z) if callable(m) else m)

    def round_room(self, cx, cz, r, y0, y1, wall=None, floor=None, dome=0):
        w = wall or self.deep
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            for z in range(int(cz - r) - 2, int(cz + r) + 3):
                q = math.hypot(x - cx, z - cz)
                for y in range(y0 - 1, y1 + dome + 2):
                    rr = r if y <= y1 else math.sqrt(max(0, 1 - ((y - y1) / (dome + .01)) ** 2)) * r if dome else -9
                    if y >= y0 and q <= rr:
                        self.set(x, y, z, OPEN)
                    elif q <= rr + 1.45 or (y == y0 - 1 and q <= r + 1.45) or (dome and y > y1 and q <= r + 1.45 and (math.hypot(q / (r + 1.4), (y - y1) / (dome + 1.4)) <= 1)):
                        if (x, y, z) not in self.b:
                            m = floor if y == y0 - 1 and floor else w
                            self.set(x, y, z, m(x, y, z) if callable(m) else m)

    def mark(self, x, y, z, gate):
        """A gate's mark (DungeonGates): places given in the canvas' own coordinates, kept as offsets."""
        def off(a):
            return IntArray([v - (x, y, z)[i % 3] for i, v in enumerate(a)])
        g = {k: (off(v) if k in ('Levers', 'Door', 'Doors', 'Room', 'Spots') else v) for k, v in gate.items()}
        self.set(x, y, z, 'command_block[conditional=false,facing=north]', {'id': 'minecraft:command_block', 'Command': '', 'auto': Byte(0), 'powered': Byte(0), 'NeoForgeData': {'OrorGate': g}})
        self.gates = getattr(self, 'gates', 0) + 1

    def finish(self):
        """What of the land goes over the city: every column from its lowest open cell over the ground."""
        n = 0
        for x in range(self.w):
            for z in range(self.d):
                if (x, G, z) not in self.b and (x, S, z) not in self.b and (x, G - 1, z) not in self.b:
                    continue
                y = S
                while (x, y, z) in self.b:
                    y += 1
                if y < self.h:
                    self.b[(x, y, z)] = ('structure_void', {'RoyalClearHeight': Int(self.h - y)})
                    n += 1
        return n


def foe(i, n=1, name=None, nbt=None):
    f = {'Id': 'minecraft:' + i if ':' not in i else i, 'Count': Int(n)}
    if name:
        f['Name'] = name
    if nbt:
        f['Nbt'] = nbt
    return f


def arms(main=None, off=None, feet=None, legs=None, chest=None, head=None, hp=None, **more):
    """Worn and held, never dropped; a foe of its own health if given."""
    g = {'HandItems': L(10, [main or {}, off or {}]), 'ArmorItems': L(10, [a or {} for a in (feet, legs, chest, head)]),
         'HandDropChances': L(5, [Float(0), Float(0)]), 'ArmorDropChances': L(5, [Float(0)] * 4)}
    if hp:
        g['attributes'] = L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(hp)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(.8)}])
        g['Health'] = Float(hp)
    g.update(more)
    return g


def suit(m, ench=2):
    e = {'protection': ench} if ench else None
    return dict(feet=item(m + '_boots', 1, e), legs=item(m + '_leggings', 1, e), chest=item(m + '_chestplate', 1, e), head=item(m + '_helmet', 1, e))


# ------------------------------------------------------------------------------------------------ the palace's parts
def slate(c, x, y, z):
    c.r.random()
    return 'deepslate_tiles'


def gable(c, x0, z0, x1, z1, y, ridge, steep=1.5, over=1, wall=None, crest=True):
    """A steep slate roof, the eaves at y over the walls' box; its ends walled, a crest of iron along the ridge."""
    lo, hi = (z0, z1) if ridge == 'x' else (x0, x1)
    a0, a1 = (x0, x1) if ridge == 'x' else (z0, z1)
    prev, k = -1, 0
    while True:
        l, r = lo - over + k, hi + over - k
        if l > r:
            break
        top = int(k * steep)
        for a in range(a0 - over, a1 + over + 1):
            for q in {l, r}:
                x, z = (a, q) if ridge == 'x' else (q, a)
                for yy in range(max(0, prev + 1), top + 1):
                    c.set(x, y + yy, z, slate(c, x, yy, z) if a0 - over < a < a1 + over else 'polished_deepslate')
                f = ('south' if q == l else 'north') if ridge == 'x' else ('east' if q == l else 'west')
                if l != r:
                    c.set(x, y + top + 1, z, f'deepslate_tile_stairs[facing={f},half=bottom]')
                elif crest:
                    c.set(x, y + top + 1, z, 'polished_deepslate_wall[up=true]' if (a - a0) % 6 == 0 else 'deepslate_tile_slab[type=bottom]')
                    if (a - a0) % 6 == 0:
                        c.set(x, y + top + 2, z, 'lightning_rod[facing=up]' if False else 'iron_bars')
            if a in (a0, a1) and wall:
                for q in range(l + 1, r):
                    x, z = (a, q) if ridge == 'x' else (q, a)
                    for yy in range(max(0, prev + 1), top + 1):
                        c.set(x, y + yy, z, wall(x, y + yy, z) if callable(wall) else wall)
        prev = top
        k += 1
    return y + prev + 1


def cone(c, cx, cz, r, y, h, tip=2):
    """A slender spire of slate: r at the foot, h high, flared at its eaves."""
    if getattr(c, 'kit', False):                                  # (r114) the kit's: a needle, or from five up one of two stages with an open lantern
        q = max(1, int(round(r)) - 1) if r < 4.5 else int(round(r)) - 1
        most = c.h - 5 - y
        c.jobs.append(lambda k: k.lanterned(int(cx), int(cz), q + 1, y, min(most, h + 6), 'spire', 'trim', needles=0) if r >= 5 else k.spire(int(cx), int(cz), q, y, h, 'spire', p=1.55, flare=1.2, lucarne=False, tip=('gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]')))
        return y + h + tip
    for k in range(h + 1):
        t = k / h
        q = r * (1 - t) ** .92 + (.9 if k == 0 else .4 if k == 1 else 0)
        for x in range(int(cx - q) - 1, int(cx + q) + 2):
            for z in range(int(cz - q) - 1, int(cz + q) + 2):
                e = math.hypot(x - cx, z - cz)
                if e <= max(q, .3) and (e > q - 1.7 or q < 2 or k == 0):
                    c.set(x, y + k, z, slate(c, x, k, z))
    for k in range(tip):
        c.set(cx, y + h + 1 + k, cz, 'polished_deepslate_wall[up=true]')
    c.set(cx, y + h + 1 + tip, cz, 'lightning_rod[facing=up]' if False else 'end_rod[facing=up]')
    return y + h + tip


def turret(c, cx, cz, r, y, h, spire, corbel=5, wall=None, slits=True):
    """A bartizan: a round turret held out from a corner on corbels, a tall slate cap on it."""
    w = wall or c.pale
    for k in range(-corbel, h + 1):
        q = r * ((k + corbel + 1.2) / (corbel + 1.2)) ** .8 if k < 0 else r + (.7 if k == h else 0)
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            for z in range(int(cz - r) - 2, int(cz + r) + 3):
                e = math.hypot(x - cx, z - cz)
                if e <= q + .3:
                    if k < 0 or e > r - 1 or k == h:
                        c.set(x, y + k, z, 'tuff_bricks' if k in (0, h) or k < 0 and k % 2 else w(x, y + k, z))
                    else:
                        c.b.pop((x, y + k, z), None)
    if slits:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k in (h // 2, h // 2 + 1):
                x, z = round(cx + a * r), round(cz + b * r)
                if c.get(x + a, y + k, z + b) is None:
                    c.set(x, y + k, z, 'gray_stained_glass_pane')
    return cone(c, cx, cz, r + .8, y + h + 1, spire)


def lancets(c, x, y, z, way, h, w=4, glass=None):
    """A tall pointed window, two lights in a deep splayed arch: x, z the left foot of the arch in the outer face."""
    dx, dz = VEC[way]
    ax, az = (1, 0) if dz else (0, 1)
    g = glass or c.pane
    for s in range(-1, w + 1):
        for k in range(-1, h + 3):
            head = h - 1 + (1 if 0 < s < w - 1 else 0) + (1 if w > 4 and 1 < s < w - 2 else 0)
            p0, p1 = (x + ax * s, y + k, z + az * s), (x + ax * s - dx, y + k, z + az * s - dz)
            if 0 <= s < w and 0 <= k <= head:
                c.cut(*p0, *p0)
                if k == head:                                 # the arch closes on stairs
                    f = ('west' if s < w / 2 else 'east') if dz else ('north' if s < w / 2 else 'south')
                    c.set(*p0, f'tuff_brick_stairs[facing={f},half=top]')
                    c.set(*p1, 'tuff_bricks')
                elif s in (0, w - 1):
                    c.set(*p1, 'tuff_bricks')
                elif w > 4 and s == w // 2 and w % 2:
                    c.set(*p1, 'tuff_brick_wall[up=true]')
                elif k == h // 2 and h > 6:
                    c.set(*p1, 'tuff_brick_wall[up=true]')
                else:
                    c.set(*p1, g)
            elif 0 <= s < w and k == -1:
                c.set(*p0, f'tuff_brick_stairs[facing={OPP[way]},half=top]') if False else c.set(*p0, 'chiseled_tuff_bricks')
                q = (p0[0] + dx, p0[1], p0[2] + dz)
                c.put(*q, f'tuff_brick_stairs[facing={OPP[way]},half=top]')
    for s in range(-1, w + 1):                                    # the hood over it
        k = h + (1 if 0 < s < w - 1 else 0) + (1 if w > 4 and 1 < s < w - 2 else 0)
        c.put(x + ax * s + dx, y + k, z + az * s + dz, 'tuff_brick_slab[type=%s]' % ('top' if s in (-1, w) else 'bottom'))


def corbelled(c, cells, y, way=None, up=2, every=3, low=2):
    """A parapet borne out on corbels: cells one out from the wall's face, in order."""
    for i, (x, z) in enumerate(cells):
        for k in range(1, low + 1):
            if i % 2 == 0:
                c.set(x, y - k, z, 'tuff_brick_wall[up=true]' if k == low else 'tuff_bricks')
        c.set(x, y, z, 'tuff_bricks')
        c.set(x, y + 1, z, c.pale(x, y + 1, z))
        if i % every:
            c.set(x, y + 2, z, c.pale(x, y + 2, z))
            if every > 2 and i % every == 1:
                c.set(x, y + 3, z, 'tuff_brick_slab[type=bottom]')


def hip(c, x0, z0, x1, z1, y, steep=2.0, over=1, flat=0):
    """A steep hipped slate roof (a pavilion's), flat at the top behind a railing if asked."""
    k, prev = 0, -1
    while True:
        a, b, d, e = x0 - over + k, z0 - over + k, x1 + over - k, z1 + over - k
        if a > d or b > e:
            break
        top = int(k * steep)
        if min(d - a, e - b) <= flat:
            c.fill(a, y + prev + 1, b, d, y + prev + 1, e, 'polished_deepslate')
            for i, (x, z) in enumerate(frame(a, b, d, e)):
                c.set(x, y + prev + 2, z, 'polished_deepslate_wall[up=true]' if i % 3 == 0 else 'iron_bars')
            for x, z in ((a, b), (d, b), (a, e), (d, e)):
                c.set(x, y + prev + 2, z, 'polished_deepslate'); c.set(x, y + prev + 3, z, 'polished_deepslate_wall[up=true]'); c.set(x, y + prev + 4, z, 'end_rod[facing=up]')
            return y + prev + 1
        for x, z in frame(a, b, d, e) if d > a and e > b else [(x, z) for x in range(a, d + 1) for z in range(b, e + 1)]:
            for yy in range(max(0, prev + 1), top + 1):
                c.set(x, y + yy, z, 'polished_deepslate' if (x in (a, d)) and (z in (b, e)) else slate(c, x, yy, z))
        prev = top
        k += 1
    return y + prev + 1


def chimney(c, x, z, y0, y1):
    for a in (0, 1):
        for b in (0, 1):
            for y in range(y0, y1 + 1):
                c.set(x + a, y, z + b, 'bricks' if c.r.random() < .8 else 'tuff_bricks')
    for a in range(-1, 3):
        for b in range(-1, 3):
            c.set(x + a, y1 - 1, z + b, 'tuff_brick_slab[type=top]') if (a in (-1, 2) or b in (-1, 2)) else None
    for a in (0, 1):
        for b in (0, 1):
            c.set(x + a, y1 + 1, z + b, 'decorated_pot' if False else 'tuff_brick_wall[up=true]')


def spike(c, x, y, z, n=3):
    for k in range(n):
        c.set(x, y + k, z, 'tuff_brick_wall[up=true]' if k else 'tuff_bricks')
    c.set(x, y + n, z, 'end_rod[facing=up]')


def dormer(c, x, y, z, way, w=3):
    """A window standing out of a roof: (x, y, z) the middle of its sill, looking way."""
    dx, dz = VEC[way]
    rx, rz = VEC[RIGHT[way]]
    for s in range(-w // 2, w // 2 + 2):
        for b in range(0, 5):
            for k in range(0, 4):
                p = (x + rx * s - dx * b, y + k, z + rz * s - dz * b)
                edge = s in (-(w // 2) - 1 + (0), w // 2 + 1) or b == 0
                if edge:
                    c.set(*p, c.pale(*p) if not (b == 0 and abs(s) <= w // 2 - 0 and k in (1, 2) and s != 0 - 9) or abs(s) == w // 2 + 1 else c.pane)
        for b in range(0, 6):
            h = 4 + (w // 2 + 1 - abs(s)) * 2
            for hh in (h - 1, h):
                p = (x + rx * s + dx * (1 - b), y + hh, z + rz * s + dz * (1 - b))
                c.set(*p, slate(c, *p))


def window(c, x, y, z, way, w, h, thick=2, glass=None, arch=True, sill=True):
    """An arched window in a wall that looks way: x, z its left foot in the outer face."""
    dx, dz = VEC[way]
    ax, az = (1, 0) if dz else (0, 1)
    for s in range(w):
        for k in range(h):
            for t in range(thick):
                p = (x + ax * s - dx * t, y + k, z + az * s - dz * t)
                corner = arch and k == h - 1 and s in (0, w - 1) and w > 2
                if corner:
                    if t == 0:
                        f = ('west' if s == 0 else 'east') if dz else ('north' if s == 0 else 'south')
                        c.set(*p, f'quartz_stairs[facing={f},half=top]')
                    continue
                if t == thick - 1:
                    c.set(*p, glass or c.pane)
                else:
                    c.cut(*p, *p)
    if sill:
        for s in range(-1, w + 1):
            p = (x + ax * s + dx, y - 1, z + az * s + dz)
            c.put(*p, f'quartz_stairs[facing={OPP[way]},half=top]')
        for s in range(w):
            p = (x + ax * s + dx, y + h, z + az * s + dz)
            c.put(*p, f'smooth_quartz_slab[type=bottom]')


def wing(c, x0, z0, x1, z1, y, floors, fh, bay=7, open_sides='nsew', pier=True, win=None):
    """The walls of a wing: two thick, stepped piers between its bays, deep pointed windows, string courses of darker
    stone, a cornice on corbels."""
    h = floors * fh
    for x, z in frame(x0, z0, x1, z1):
        for k in range(1, h + 1):
            c.set(x, y + k, z, c.pale(x, y + k, z) if k > 2 else 'tuff_bricks' if k == 2 else c.stone(x, y, z))
    for x, z in frame(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
        for k in range(1, h + 1):
            c.set(x, y + k, z, 'dark_oak_planks' if k % fh in (1, 2) else 'chiseled_tuff' if k % fh == 3 and False else 'calcite')
    c.cut(x0 + 2, y + 1, z0 + 2, x1 - 2, y + h, z1 - 2)
    for f in range(floors + 1):
        yy = y + f * fh
        c.fill(x0 + 2, yy, z0 + 2, x1 - 2, yy, z1 - 2, 'dark_oak_planks' if f else lambda x, yy, z: 'polished_andesite' if (x + z) % 2 else 'polished_tuff')
        if f:
            for x in range(x0 + 2, x1 - 1):
                for z in range(z0 + 2, z1 - 1):
                    if (x - x0) % 5 == 0 and x1 - x0 > z1 - z0 or (z - z0) % 5 == 0 and x1 - x0 <= z1 - z0:
                        c.set(x, yy - 1, z, 'stripped_dark_oak_log[axis=%s]' % ('z' if x1 - x0 > z1 - z0 else 'x'))
    sides = [('n', 'north', [(x, z0) for x in range(x0, x1 + 1)]), ('s', 'south', [(x, z1) for x in range(x0, x1 + 1)]),
             ('w', 'west', [(x0, z) for z in range(z0, z1 + 1)]), ('e', 'east', [(x1, z) for z in range(z0, z1 + 1)])]
    for name, way, cells in sides:
        if name not in open_sides:
            continue
        dx, dz = VEC[way]
        n = len(cells)
        first = (n - 1) % bay // 2
        for i, (x, z) in enumerate(cells):
            for f in range(1, floors):
                c.put(x + dx, y + f * fh, z + dz, 'tuff_brick_slab[type=top]')
            c.put(x + dx, y + h, z + dz, 'tuff_bricks')
            c.put(x + dx, y + h - 1, z + dz, f'tuff_brick_stairs[facing={OPP[way]},half=top]') if i % 2 else None
            c.put(x + dx, y + 1, z + dz, 'tuff_bricks'); c.put(x + dx, y + 2, z + dz, f'tuff_brick_stairs[facing={OPP[way]},half=bottom]')
            if pier and (i - first) % bay == 0:
                for k in range(1, h + 1):
                    c.set(x + dx, y + k, z + dz, c.pale(x, y + k, z) if k % fh else 'chiseled_tuff_bricks')
                    if k <= fh + 1:
                        c.set(x + dx * 2, y + k, z + dz * 2, c.stone(x, y + k, z) if k <= fh else f'tuff_brick_stairs[facing={OPP[way]},half=bottom]')
                c.set(x + dx, y + h + 1, z + dz, 'tuff_brick_wall[up=true]'); c.set(x + dx, y + h + 2, z + dz, 'tuff_brick_wall[up=true]'); c.set(x + dx, y + h + 3, z + dz, 'end_rod[facing=up]')
        for i in range(first, n - bay + 1, bay):
            x, z = cells[i + (bay - 4) // 2 + 1]
            for f in range(floors):
                lancets(c, x, y + f * fh + 3 - (1 if fh > 7 else 0), z, way, fh - 4 - (1 if f == floors - 1 else 0) + (1 if fh > 7 else 0), 4)


def spiral(c, cx, cz, r0, r1, y0, y1, slope=5.0, start=0.0, mat='smooth_quartz', rail=None, head=4, sign=1):
    """A round stair from y0 to y1 between the radii: slope blocks up for each radian."""
    for x in range(int(cx - r1) - 1, int(cx + r1) + 2):
        for z in range(int(cz - r1) - 1, int(cz + r1) + 2):
            q = math.hypot(x - cx, z - cz)
            if not r0 <= q <= r1:
                continue
            a = (sign * (math.atan2(z - cz, x - cx) - start)) % (2 * math.pi)
            h = y0 + a * slope
            while h <= y1 + .999:
                y = min(int(h), y1)
                if y >= y0:
                    c.set(x, y, z, mat(x, y, z) if callable(mat) else mat)
                    c.cut(x, y + 1, z, x, y + head, z)
                h += 2 * math.pi * slope


def carpet(c, x0, z0, x1, z1, y, a='blue', b='white'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, y, z, f'{b if x in (x0, x1) or z in (z0, z1) else a}_carpet')


def tree(c, x, z, y=S, h=5, kind='oak'):
    c.fill(x, y, z, x, y + h - 1, z, f'{kind}_log[axis=y]')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(h - 3, h + 2):
                q = abs(dx) + abs(dz) + (2 if dy == h + 1 else 0) + (c.r.random() < .3)
                if q <= (3 if dy < h else 2):
                    c.put(x + dx, y + dy, z + dz, f'{kind}_leaves[persistent=true]')


def fir(c, x, z, y=S, h=10):
    c.fill(x, y, z, x, y + h - 1, z, 'spruce_log[axis=y]')
    for k in range(2, h + 2):
        r = max(0, (h + 1 - k) * .34) + (.5 if k % 2 else 0)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if math.hypot(dx, dz) <= r:
                    c.put(x + dx, y + k, z + dz, 'spruce_leaves[persistent=true]')


def hedge(c, x0, z0, x1, z1, y, h=1):
    for x, z in frame(x0, z0, x1, z1):
        for k in range(h):
            c.put(x, y + k, z, 'azalea_leaves[persistent=true]' if (x + z) % 5 else 'flowering_azalea_leaves[persistent=true]')


def fountain(c, cx, cz, r, y, tall=6):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            q = math.hypot(x - cx, z - cz)
            if q <= r + .3:
                c.set(x, y - 1, z, 'prismarine_bricks')
                c.set(x, y, z, 'water' if q <= r - .8 else 'smooth_quartz')
            if r - .8 < q <= r + .3:
                c.set(x, y + 1, z, 'smooth_quartz_slab[type=bottom]')
    for k in range(tall):
        c.set(cx, y + k, cz, 'quartz_pillar[axis=y]')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.set(cx + a, y + tall - 2, cz + b, 'prismarine_brick_slab[type=top]')
        c.set(cx + a, y + tall - 1, cz + b, 'water')
        for k in range(1, tall - 2):
            c.set(cx + a, y + k, cz + b, 'water[level=8]') if False else None
    c.set(cx, y + tall, cz, c.gild); c.set(cx, y + tall + 1, cz, 'sea_lantern')


def statue(c, x, z, y, way='south', m='polished_andesite'):
    dx, dz = VEC[way]
    rx, rz = VEC[RIGHT[way]]
    c.fill(x - 1, y, z - 1, x + 1, y, z + 1, 'chiseled_stone_bricks'); c.fill(x - 1, y + 1, z - 1, x + 1, y + 1, z + 1, 'smooth_quartz_slab[type=bottom]')
    c.set(x, y + 1, z, 'smooth_quartz')
    for k in range(2, 6):
        c.set(x, y + k, z, m)
    for s in (-1, 1):
        c.set(x + rx * s, y + 4, z + rz * s, m); c.set(x + rx * s, y + 3, z + rz * s, 'andesite_wall[up=true]')
    c.set(x, y + 6, z, 'chiseled_stone_bricks')
    c.set(x + rx, y + 5, z + rz, 'iron_bars'); c.set(x + rx, y + 6, z + rz, 'iron_bars'); c.set(x + rx, y + 7, z + rz, 'end_rod[facing=up]')


def lamp(c, x, z, y=S):
    c.set(x, y, z, 'polished_andesite'); c.set(x, y + 1, z, 'andesite_wall[up=true]'); c.set(x, y + 2, z, 'andesite_wall[up=true]')
    c.set(x, y + 3, z, 'dark_oak_fence'); c.set(x, y + 4, z, 'lantern[hanging=false]')


def table(c, x0, z0, x1, z1, y, wood='dark_oak'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.set(x, y, z, f'{wood}_slab[type=top]')
            if (x + z) % 5 == 0:
                c.set(x, y + 1, z, 'candle[candles=3,lit=true]')
    along = x1 - x0 >= z1 - z0
    for q in range(x0, x1 + 1, 2) if along else range(z0, z1 + 1, 2):
        for s, f in ((-1, 'north'), (1, 'south')) if along else ((-1, 'west'), (1, 'east')):
            p = (q, (z0 if s < 0 else z1) + s) if along else ((x0 if s < 0 else x1) + s, q)
            c.put(p[0], y, p[1], f'{wood}_stairs[facing={f},half=bottom]')


def shelves(c, x0, z0, x1, z1, y, h=3):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for k in range(h):
                c.set(x, y + k, z, 'bookshelf' if c.r.random() < .9 else 'chiseled_bookshelf[facing=south]')


def chandelier(c, x, y, z, r=2, drop=3):
    for k in range(drop):
        c.set(x, y - k, z, 'chain[axis=y]')
    y -= drop
    c.set(x, y, z, c.gild)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(1, r + 1):
            c.set(x + a * k, y, z + b * k, 'dark_oak_fence')
        c.set(x + a * r, y - 1, z + b * r, 'lantern[hanging=true]')


# ================================================================================================ the palace
KING, GUARD, IMP, BODY, GEN, SAGE, ARCH, MAGE = (f'{NS}:{k}' for k in ('villager_king', 'kingdom_guard', 'imperial_guard', 'royal_bodyguard', 'villager_general', 'royal_sage', 'royal_archmage', 'royal_mage'))
CX = 128


def terrace(c):
    """The rock the palace stands on: sheer walls of masonry fourteen high, crags at their feet, turrets on the corners; the
    way up is a stair cut into the rock behind a gate."""
    x0, z0, x1, z1 = 58, 18, 198, 118
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, z - z0, x1 - x, z1 - z)
            for y in range(G - 1, TR):
                c.set(x, y, z, c.stone(x, y, z) if e < 2 else 'stone')
            u, v = (x - 128) % 9, (z - 80) % 9
            c.set(x, TR, z, 'tuff_bricks' if e < 3 or u == 0 or v == 0 else 'polished_andesite' if (u + v) % 4 else 'smooth_stone')
    for i, (x, z) in enumerate(frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1)):
        way = 'north' if z == z0 - 1 else 'south' if z == z1 + 1 else 'west' if x == x0 - 1 else 'east'
        dx, dz = VEC[way]
        if way == 'south' and 114 <= x <= 142:
            continue
        k = i % 10
        if k in (0, 1):                                         # buttresses, stepped
            c.box(x, S, z, x, TR - 3, z); c.set(x, TR - 2, z, f'stone_brick_stairs[facing={OPP[way]},half=bottom]')
            c.box(x + dx, S, z + dz, x + dx, TR - 7, z + dz); c.set(x + dx, TR - 6, z + dz, f'stone_brick_stairs[facing={OPP[way]},half=bottom]')
        else:                                                    # blind arches between them
            t = TR - 5 - (2 if k in (2, 9) else 1 if k in (3, 8) else 0)
            c.box(x, S, z, x, S + 1, z); c.set(x, S + 2, z, f'stone_brick_stairs[facing={OPP[way]},half=bottom]')
            c.box(x, t + 1, z, x, TR - 3, z); c.set(x, t, z, f'stone_brick_stairs[facing={"west" if (k < 6) == (way in ("north", "south")) else "east"},half=top]' if dz else f'stone_brick_stairs[facing={"north" if k < 6 else "south"},half=top]') if k in (2, 3, 8, 9) else None
    ring = [p for p in frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1) if not (p[1] == z1 + 1 and 113 <= p[0] <= 143)]
    corbelled(c, ring, TR, None, 2, 4, 2)
    for i in range(420):                                         # crags about its foot, firs on them
        side = c.r.randrange(4)
        a = c.r.randint(x0, x1) if side < 2 else c.r.randint(z0, z1)
        x, z = ((a, z0 - 2) if side == 0 else (a, z1 + 2) if side == 1 else (x0 - 2, a) if side == 2 else (x1 + 2, a))
        if side == 1:
            continue
        h, r = c.r.choice((2, 3, 3, 4, 5, 7, 9)), c.r.choice((1, 1.5, 2))
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                q = math.hypot(dx, dz)
                if q <= r:
                    for y in range(S, S + int(h - q * 1.8) + 1):
                        c.put(x + dx, y, z + dz, c.r.choice(('stone', 'andesite', 'cobblestone', 'tuff', 'mossy_cobblestone', 'stone')))
    for x, z in ((x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x0 - 1, z1 + 1), (x1 + 1, z1 + 1), (x0 - 1, 68), (x1 + 1, 68)):
        turret(c, x, z, 4, TR - 1, 8, 13, 7, c.stone)
        c.cut(x - 3 if x > 128 else x, TR, z - 1 if z > 100 or z == 68 else z, x if x > 128 else x + 3, TR + 2, z + 1 if z < 100 else z) if False else None
    # the gate and the stair behind it
    for k in range(0, 15):
        z = 123 - k
        for x in range(114, 143):
            if x < 119 or x > 137:
                if z >= 118:
                    c.box(x, S, z, x, S + 9 + (3 if 119 > x > 115 or 141 > x > 137 else 0), z)
                continue
            c.cut(x, S + k, z, x, TR + 3, z)
            c.box(x, S, z, x, S + k - 1, z, 'stone')
            if k < 14:
                c.set(x, S + k, z, 'tuff_brick_stairs[facing=north,half=bottom]' if 122 < x < 134 or x in (119, 137) else 'stone_brick_stairs[facing=north,half=bottom]')
        for x in (118, 138):
            if z < 118:
                c.box(x, S, z, x, TR, z); c.set(x, TR + 1, z, 'tuff_brick_wall[up=true]' if z % 4 else 'chiseled_tuff_bricks')
                c.set(x, TR + 2, z, 'lantern[hanging=false]') if z % 4 == 0 else None
                if z % 4 == 2:
                    c.torch(119 if x == 118 else 137, S + k + 4, z, 'east' if x == 118 else 'west')
    c.box(113, S, 118, 143, TR + 5, 122); c.box(112, S, 119, 144, S + 2, 123)
    for x in range(120, 137):                                    # its arch, pointed, the portcullis up in it
        u = abs(x - 128)
        top = 11 - max(0, u - 3) * 1.1
        for z in range(117, 125):
            k0 = max(0, 123 - z)
            c.cut(x, S + k0 if z < 124 else S, z, x, S + int(top) + (5 if z < 119 else 0), z)
            if z < 124:
                c.box(x, S, z, x, S + k0 - 1, z, 'stone') if k0 else None
                c.set(x, S + k0, z, 'stone_brick_stairs[facing=north,half=bottom]')
        c.set(x, S + int(top), 121, 'iron_bars'); c.set(x, S + int(top) - 1, 121, 'iron_bars') if u % 2 == 0 else None
    for x in (113, 143):
        turret(c, x, 121, 4, S + 13, 12, 15, 9, c.stone)
    corbelled(c, [(x, 123) for x in range(114, 143)], TR + 5, None, 2, 3, 3)
    for x in (121, 135):
        hanging(c, x - 1, TR + 1, 124, 3, 9, 'blue', 'light_gray') if False else None
    for x in range(118, 139):
        c.set(x, TR + 5, 118, 'tuff_brick_wall[up=true]')
    # bastions at its back for the close-in guns, clear of roofs all round
    for x in (62, 194):
        c.round_tower(x, 22, 5, TR + 9, None, None, base=TR)
        c.cut(x - 1, TR + 1, 25, x + 1, TR + 3, 29)
        gun(c, x, TR + 10, 22, 'hpj_11', 'north', GUARD, 1)


def great_hall(c):
    x0, x1, z0, z1, H = 110, 146, 46, 100, 25
    y = TR
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u, v = abs((x - CX) % 12 - 6), abs((z - 46) % 12 - 6); c.set(x, y, z, 'tuff_bricks' if u + v == 6 else 'polished_deepslate' if u + v < 3 else 'polished_andesite' if u + v < 6 else 'smooth_stone')
    for t in range(2):
        for x, z in frame(x0 + t, z0 + t, x1 - t, z1 - t):
            for k in range(1, H + 1):
                c.set(x, y + k, z, (c.pale(x, y + k, z) if k > 3 else c.stone(x, y + k, z)) if not t else 'calcite' if k > 5 else 'dark_oak_planks' if k in (1, 5) else 'stripped_dark_oak_wood[axis=y]')
    c.cut(x0 + 2, y + 1, z0 + 2, x1 - 2, y + H + 12, z1 - 2)
    for z in range(z0 + 4, z1 - 3, 7):                          # bays: buttresses out, tall lancets between them
        for x, s in ((x0, -1), (x1, 1)):
            inside_wing = 60 <= z <= 86
            for d in range(1, 4):
                top = y + H - (d - 1) * 5
                c.box(x + s * d, y + 1, z, x + s * d, top, z, c.stone)
                c.set(x + s * d, top + 1, z, f'tuff_brick_stairs[facing={"east" if s < 0 else "west"},half=bottom]')
            spike(c, x + s, y + H + 2, z)
            if z + 4 < z1 - 2 and not inside_wing:
                lancets(c, x, y + 6, z + 1, 'west' if s < 0 else 'east', 14, 5, 'blue_stained_glass_pane')
            elif z + 4 < z1 - 2:
                None
    top = gable(c, x0, z0, x1, z1, y + H + 1, 'z', 1.45, 1, wall=c.pale)
    # the vault within
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1):
            h = 17 + math.sqrt(max(0, 1 - ((x - CX) / 16.6) ** 2)) * 13
            rib = (z - z0 - 4) % 7 == 0
            for yy in range(int(h) - (1 if rib else 0), int(h) + 2):
                c.set(x, y + yy, z, ('quartz_bricks' if rib else 'blue_concrete' if yy == int(h) and (x * 7 + z * 3) % 11 else 'glowstone' if yy == int(h) else 'smooth_quartz'))
    for z in range(z0 + 4, z1 - 3, 7):
        for x in (117, 139):
            c.set(x, y + 1, z, 'polished_blackstone'); c.fill(x, y + 2, z, x, y + 22, z, 'polished_diorite')
            for k, m in ((1, 'polished_deepslate'), (20, 'tuff_brick')):
                for a, b, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                    c.set(x + a, y + k, z + b, f'{m}_stairs[facing={f},half={"bottom" if k == 1 else "top"}]')
            c.set(x, y + 21, z, 'chiseled_tuff_bricks'); c.set(x, y + 11, z, 'polished_tuff')
            c.flag(x + (1 if x < CX else -1), y + 14, z, 'east' if x < CX else 'west', 'blue' if z % 2 else 'white')
            c.torch(x, y + 6, z + 1, 'south'); c.torch(x, y + 6, z - 1, 'north')
    for z in range(z0 + 4, z1 - 3, 7):                          # wall shafts, an arch between each two, a hanging in it
        for x, s_ in ((x0 + 2, 1), (x1 - 2, -1)):
            for k in range(1, 19):
                c.set(x, y + k, z, 'polished_tuff' if k not in (1, 9, 18) else 'chiseled_tuff_bricks')
            if z + 7 < z1 - 2:
                for q in range(1, 7):
                    k = 17 if q in (1, 6) else 18 if q in (2, 5) else 19
                    c.put(x, y + k, z + q, 'tuff_bricks'); c.put(x, y + k - 1, z + q, f'tuff_brick_stairs[facing={"north" if q < 4 else "south"},half=top]') if q in (1, 6, 2, 5) else None
                    c.put(x, y + 5, z + q, 'tuff_brick_slab[type=top]')
                if 60 <= z <= 86:
                    for q in (3, 4):
                        for k in range(8, 16):
                            c.put(x, y + k, z + q, 'blue_wool' if k > 8 or q == 3 else 'light_gray_wool')
    for z in range(58, 98, 12):
        chandelier(c, CX, y + 28, z, 3, 9)
    carpet(c, 125, 60, 131, 99, y + 1, 'blue', 'light_gray')
    # the eye in the floor: down through the well to the sealed door
    c.round_room(CX, 80, 5, G - 3, TR - 1, 'deepslate_tiles')
    for x in range(CX - 6, CX + 7):
        for z in range(74, 87):
            q = math.hypot(x - CX, z - 80)
            if q <= 6.3:
                c.b.pop((x, y + 1, z), None)
                c.set(x, y, z, 'light_blue_stained_glass' if q <= 4.6 and int(q * 10) % 23 > 3 else 'waxed_weathered_copper' if q > 5.4 else 'light_blue_stained_glass')
    # the dais and the throne
    for k in range(3):
        c.fill(119 + k, y + 1 + k, 48, 137 - k, y + 1 + k, 58 - k * 2, 'polished_blackstone_bricks' if k < 2 else 'quartz_bricks')
        for x in range(119 + k, 138 - k):
            c.set(x, y + 1 + k, 59 - k * 2, 'quartz_stairs[facing=north,half=bottom]')
    Y = y + 4
    carpet(c, 125, 50, 131, 53, Y, 'blue', 'light_gray')
    for x in range(122, 135):                                     # a screen of stone lancets behind the throne, the arms on it
        u = abs(x - CX)
        for k in range(0, int(19 - u * 1.3)):
            c.set(x, Y + k, 48, 'tuff_bricks' if u in (3, 6) or k >= int(19 - u * 1.3) - 1 else 'polished_deepslate' if u > 3 else 'blue_wool' if k < 12 else 'blue_stained_glass')
        if u in (3, 6):
            for k in range(0, int(19 - u * 1.3) + 2):
                c.set(x, Y + k, 49, 'polished_tuff')
            c.set(x, Y + int(19 - u * 1.3) + 2, 49, 'tuff_brick_wall[up=true]'); c.set(x, Y + int(19 - u * 1.3) + 3, 49, 'end_rod[facing=up]')
    for a_, k in ((0, 9), (0, 8), (-1, 8), (1, 8), (0, 7), (-1, 7), (1, 7), (0, 6)):
        c.set(CX + a_, Y + k, 48, 'raw_gold_block' if k == 6 else 'gold_block')
    for x in range(126, 131):                                     # its canopy
        c.set(x, Y + 11, 49, 'tuff_brick_slab[type=top]'); c.set(x, Y + 11, 50, 'tuff_brick_stairs[facing=north,half=top]')
    c.set(CX, Y, 49, 'polished_blackstone_brick_stairs[facing=north,half=bottom]'); c.set(127, Y, 49, 'polished_blackstone_bricks'); c.set(129, Y, 49, 'polished_blackstone_bricks')
    for x in (127, 129):
        c.set(x, Y + 1, 49, 'polished_blackstone_wall[up=true]'); c.set(x, Y + 2, 49, 'gold_block')
    c.set(CX, Y + 1, 48, 'polished_blackstone_bricks'); c.set(CX, Y + 2, 48, 'gilded_blackstone')
    for x in (121, 135):
        statue(c, x, 51, y + 3 if False else y + 3, 'south'); brazier(c, x, 56, y + 2, 1)
    # the west front: the portal, the rose
    for x in range(120, 137):
        u = abs(x - CX)
        for d in range(1, 4):
            top = 15 - u * .75 - d
            if u >= 4 + (3 - d) * 0 and top > 0 and u <= 8:
                c.box(x, y + 1, z1 + d, x, y + int(top), z1 + d, c.pale)
                c.set(x, y + int(top) + 1, z1 + d, c.gild if u == 0 else f'quartz_stairs[facing={"east" if x < CX else "west"},half=bottom]')
            elif u < 4:
                for k in range(9 - (u > 2), int(top) + 1):
                    c.set(x, y + k, z1 + d, c.pale(x, k, d))
                c.set(x, y + int(top) + 1, z1 + d, c.gild if u == 0 else f'quartz_stairs[facing={"east" if x < CX else "west"},half=bottom]')
    c.cut(125, y + 1, z1 - 1, 131, y + 7, z1 + 3); c.cut(126, y + 8, z1 - 1, 130, y + 8, z1 + 3)
    for x in range(125, 132):
        c.set(x, y + 8 if 125 < x < 131 else y + 7, z1 + 1, 'iron_bars')
        for d in range(0, 4):
            c.set(x, y, z1 + d, 'polished_blackstone')
    for x in (124, 132):
        c.fill(x, y + 2, z1 + 4, x, y + 6, z1 + 4, 'quartz_pillar[axis=y]') if False else None
        c.torch(x, y + 4, z1 + 4, 'south')
    for x in range(121, 136):
        for k in range(12, 27):
            q = math.hypot(x - CX, k - 19.5)
            a = math.atan2(k - 19.5, x - CX)
            if q < 6.6:
                c.set(x, y + k, z1, 'quartz_bricks' if q > 5.7 or (q > 1.8 and abs(math.sin(a * 4)) < .16) else 'light_blue_stained_glass' if q < 1.2 else ('blue_stained_glass', 'light_blue_stained_glass', 'purple_stained_glass')[int(q) % 3])
                c.cut(x, y + k, z1 - 1, x, y + k, z1 - 1)
                if q > 5.7:
                    c.set(x, y + k, z1 + 1, 'chiseled_tuff_bricks' if int(a * 6) % 3 == 0 else 'tuff_bricks')
    spike(c, CX, top + 1, z1, 4)
    for x in (120, 136):
        hanging(c, x - 1, y + 23, z1 + 1, 3, 13, 'blue', 'light_gray')
    for x in range(113, 144, 5):                                 # shafts and blind lancets up the gable
        hi = int(27 + (18 - abs(x - CX)) * 1.45)
        if hi > 32 and abs(x - CX) > 1:
            c.box(x, y + 28, z1 + 1, x, y + hi - 2, z1 + 1, c.pale); c.set(x, y + hi - 1, z1 + 1, 'tuff_brick_wall[up=true]')
    lancets(c, CX - 2, y + 32, z1, 'south', 11, 5, 'blue_stained_glass_pane')
    for x in (CX - 8, CX + 4):
        lancets(c, x, y + 30, z1, 'south', 6, 5, 'blue_stained_glass_pane')
    for x in range(111, 146):
        c.set(x, y + 27, z1 + 1, 'tuff_bricks'); c.put(x, y + 26, z1 + 1, 'tuff_brick_stairs[facing=north,half=top]') if x % 2 else None
    for k in range(1, 19, 3):                                     # crockets on its slopes
        for s_ in (-1, 1):
            c.set(CX + s_ * (19 - k), y + 27 + int(k * 1.45) + 2, z1 + 1, 'tuff_brick_wall[up=true]')
    # the way on to the king's tower
    c.cut(133, y + 4, 44, 134, y + 6, 47) if False else None
    c.cut(112 + 2, y + 1, 44, 116, y + 3, 48); c.cut(140, y + 1, 44, 142, y + 3, 48)


def front_towers(c):
    y, H = TR, 42
    for x0 in (98, 146):
        x1, z0, z1 = x0 + 12, 92, 104
        mx, mz = x0 + 6, z0 + 6
        inner = 'east' if x0 < CX else 'west'
        for t in range(2):
            for x, z in frame(x0 + t, z0 + t, x1 - t, z1 - t):
                for k in range(1, H + 1):
                    c.set(x, y + k, z, c.pale(x, y + k, z))
        c.cut(x0 + 2, y + 1, z0 + 2, x1 - 2, y + H, z1 - 2)
        c.fill(x0 + 2, y, z0 + 2, x1 - 2, y, z1 - 2, 'polished_andesite')
        for x, sx in ((x0, -1), (x1, 1)):                        # paired buttresses at each corner, stepping in as they rise
            for z, sz in ((z0, -1), (z1, 1)):
                for d, top in ((1, 34), (2, 22), (3, 10)):
                    for w in (0, 1):
                        c.box(x + sx * d, y + 1, z - sz * w, x + sx * d, y + top, z - sz * w, c.pale); c.set(x + sx * d, y + top + 1, z - sz * w, f'tuff_brick_stairs[facing={"east" if sx < 0 else "west"},half=bottom]')
                        c.box(x - sx * w, y + 1, z + sz * d, x - sx * w, y + top, z + sz * d, c.pale); c.set(x - sx * w, y + top + 1, z + sz * d, f'tuff_brick_stairs[facing={"south" if sz < 0 else "north"},half=bottom]')
        for f in (12, 25):
            c.fill(x0 + 2, y + f, z0 + 2, x1 - 2, y + f, z1 - 2, 'dark_oak_planks')
        for f in (13, 26):
            for x, z in frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
                c.put(x, y + f, z, 'tuff_brick_slab[type=top]')
        for way, (wx, wz) in {'south': (mx - 2, z1), 'west': (x0, mz - 2), 'east': (x1, mz - 2), 'north': (mx - 2, z0)}.items():
            if way != inner:
                lancets(c, wx, y + 4, wz, way, 6, 5)
                lancets(c, wx, y + 16, wz, way, 7, 5)
            lancets(c, wx, y + 28, wz, way, 10, 5, 'iron_bars')   # the bells
        cells = frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
        c.fill(x0, y + H, z0, x1, y + H, z1, 'polished_andesite'); c.cut(mx - 1, y + H, mz - 1, mx + 1, y + H, mz + 1) if False else None
        corbelled(c, cells, y + H, None, 2, 3, 3)
        for x in (x0, x1):
            for z in (z0, z1):
                turret(c, x, z, 2, y + H - 1, 5, 9, 4)
        for k in range(1, 8):                                    # the octagon and its spire
            for x in range(mx - 5, mx + 6):
                for z in range(mz - 5, mz + 6):
                    q = max(abs(x - mx), abs(z - mz), (abs(x - mx) + abs(z - mz)) * .72)
                    if 3.2 < q <= 4.4:
                        c.set(x, y + H + k, z, c.pale(x, y + H + k, z) if not (2 <= k <= 5 and (x == mx or z == mz)) else 'gray_stained_glass_pane')
        cone(c, mx, mz, 5.2, y + H + 8, 21, 2)
        spiral(c, mx, mz, 1.3, 4.3, y, y + 25, 4.0, .3, 'polished_andesite')
        c.fill(mx, y + 1, mz, mx, y + 26, mz, 'polished_tuff')
        for k in range(8, 25, 9):
            c.torch(mx + 1, y + k, mz, 'east'); c.torch(mx - 1, y + k + 4, mz, 'west')
        c.fill(x0 + 2, y + 39, mz, x1 - 2, y + 39, mz, 'dark_oak_log[axis=x]')
        for x in (mx - 2, mx, mx + 2):
            c.set(x, y + 38, mz, 'bell[attachment=ceiling,facing=south]')
        s = 1 if x0 < CX else -1
        ex = x1 if s > 0 else x0
        c.cut(ex - s, y + 1, 95, ex + s * 2, y + 4, 97)


def kings_tower(c):
    cx, cz, r, y, H = CX, 32, 13, TR, 46
    for yy in range(y + 1, y + H + 1):
        k = yy - y
        rr = r + max(0, 3 - k * .5) * .55 + .3
        for x in range(cx - 16, cx + 17):
            for z in range(cz - 16, cz + 17):
                q = math.hypot(x - cx, z - cz)
                if q <= rr:
                    if q > r - 2:
                        rib = abs(math.sin(4 * math.atan2(z - cz, x - cx))) < .22 and q > r - .9
                        c.set(x, yy, z, 'tuff_bricks' if k in (9, 18, 27, 36) else 'polished_tuff' if rib else c.pale(x, yy, z) if k > 4 else c.stone(x, yy, z))
                    else:
                        c.b.pop((x, yy, z), None)
    floors = [0, 9, 18, 27, 36, H]
    for f in floors:
        c.disc(cx, cz, r - 1.7, y + f, y + f, lambda x, yy, z: 'smooth_quartz' if f in (0,) and (x + z) % 2 else 'dark_oak_planks' if f else 'polished_andesite')
    for a in range(16):                                         # windows, the tall ones by day and night seen from the town
        t = a * math.pi / 8 + math.pi / 16
        for f, h in ((3, 4), (12, 5), (21, 5), (30, 5), (39, 5)):
            if f == 3 and .6 < t < 2.6:
                continue
            for q in (r + .3, r - .6, r - 1.5):
                x, z = round(cx + math.cos(t) * q), round(cz + math.sin(t) * q)
                for k in range(h):
                    if q < r - 1:
                        c.set(x, y + f + k, z, 'light_blue_stained_glass_pane')
                    elif c.get(x, y + f + k, z):
                        c.b.pop((x, y + f + k, z), None)
    ring = [(x, z) for x, z in c.ring(cx, cz, 14.6)]
    for q in (13.6, 14.6, 15.4):
        for x, z in c.ring(cx, cz, q):
            c.set(x, y + H, z, 'tuff_bricks') if q > 14 else c.put(x, y + H, z, 'tuff_bricks')
    corbelled(c, c.ring(cx, cz, 15.6), y + H, None, 2, 4, 3)
    for f in (18,):                                              # a balcony half way, on brackets
        for i, (x, z) in enumerate(c.ring(cx, cz, 14.8)):
            c.set(x, y + f, z, 'tuff_bricks'); c.set(x, y + f - 1, z, 'tuff_brick_wall[up=true]') if i % 3 == 0 else None
            c.set(x, y + f + 1, z, 'tuff_brick_wall[up=true]'); c.set(x, y + f + 2, z, 'lantern[hanging=false]') if i % 12 == 0 else None
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for q in range(11, 14):
                xx, zz = cx + dx * q, cz + dz * q
                c.cut(xx, y + f + 1, zz, xx, y + f + 3, zz)
    for a in range(4):                                           # four turrets out from its shoulders
        x, z = round(cx + math.cos(a * math.pi / 2 + math.pi / 4) * 13.4), round(cz + math.sin(a * math.pi / 2 + math.pi / 4) * 13.4)
        turret(c, x, z, 3, y + 32, 19, 13, 8)
    dr = 8                                                       # the lantern: a drum of tall lights, and the needle
    for k in range(1, 12):
        for x in range(cx - 10, cx + 11):
            for z in range(cz - 10, cz + 11):
                q = math.hypot(x - cx, z - cz)
                rib = abs(math.sin(4 * math.atan2(z - cz, x - cx) + .8)) < .55
                if dr - 1.2 < q <= dr + .3 + (.8 if k in (1, 11) else 0):
                    c.set(x, y + H + k, z, 'tuff_bricks' if k in (1, 11) else c.pale(x, y + H + k, z) if rib or k > 9 or k < 3 else 'light_blue_stained_glass_pane')
    c.cut(cx - 1, y + H + 1, cz + 7, cx + 1, y + H + 3, cz + 9)
    for a in range(8):
        x, z = round(cx + math.cos(a * math.pi / 4) * 10.6), round(cz + math.sin(a * math.pi / 4) * 10.6)
        c.box(x, y + H + 1, z, x, y + H + 6, z, 'polished_tuff'); c.set(x, y + H + 7, z, 'tuff_brick_wall[up=true]'); c.set(x, y + H + 8, z, 'end_rod[facing=up]')
        for q in (9.6, 8.8):
            c.put(round(cx + math.cos(a * math.pi / 4) * q), y + H + 6, round(cz + math.sin(a * math.pi / 4) * q), 'tuff_brick_slab[type=top]')
    c.set(cx, y + H + 1, cz, 'waxed_copper_block'); c.set(cx, y + H + 2, cz, 'soul_campfire[lit=true]')
    cone(c, cx, cz, dr + 1.4, y + H + 12, 27, 3)
    # one stair round the inside from the ground to the crown
    spiral(c, cx, cz, r - 5.2, r - 2.1, y, y + H, 5.2, 2.2, 'polished_andesite')
    for f in floors[1:-1]:
        chandelier(c, cx, y + f - 1, cz, 2, 1)
    # its rooms: the council, the generals' maps, the study, the king's chamber, the observatory
    table(c, cx - 2, cz - 3, cx + 2, cz + 3, y + 1)
    f = y + 10
    table(c, cx - 3, cz - 1, cx + 3, cz + 1, f); c.set(cx - 4, f, cz - 4, 'cartography_table'); c.set(cx + 4, f, cz - 4, 'lectern[facing=south]')
    f = y + 19
    for a in range(-3, 4):
        c.set(cx + a, f, cz + 4, 'bookshelf'); c.set(cx + a, f + 1, cz + 4, 'bookshelf'); c.set(cx + a, f + 2, cz + 4, 'bookshelf')
    c.set(cx, f, cz, 'enchanting_table'); c.set(cx - 2, f, cz - 2, 'lectern[facing=south]'); c.chest(cx + 3, f, cz - 3, 'south', 'fort_hidden')
    f = y + 28
    carpet(c, cx - 4, cz - 3, cx + 4, cz + 3, f, 'blue', 'yellow')
    for a in (-1, 0):
        c.set(cx + a, f, cz + 1, 'blue_bed[facing=south,part=foot]', {'id': 'minecraft:bed'}); c.set(cx + a, f, cz + 2, 'blue_bed[facing=south,part=head]', {'id': 'minecraft:bed'})
    c.set(cx - 2, f, cz + 2, 'bookshelf'); c.set(cx + 1, f, cz + 2, 'bookshelf'); c.chest(cx - 4, f, cz - 2, 'east', 'royal_treasury'); c.chest(cx + 4, f, cz - 2, 'west', 'royal_treasury')
    f = y + 37
    for a, b in ((0, 0), (1, 1), (2, 2)):
        c.set(cx + a, f + a, cz - b, 'waxed_copper_block' if a < 2 else 'lightning_rod[facing=up]')
    c.chest(cx - 3, f, cz - 3, 'south', 'fort_hidden')
    # doors: from the hall's two aisles
    c.cut(114, y + 1, 41, 116, y + 3, 47); c.cut(140, y + 1, 41, 142, y + 3, 47)
    for x0, x1 in ((112, 119), (137, 144)):
        c.box(x0, y + 1, 43, x1, y + 5, 45, c.pale); c.fill(x0, y + 6, 43, x1, y + 6, 45, SLATE)
    c.cut(114, y + 1, 41, 117, y + 3, 47); c.cut(139, y + 1, 41, 142, y + 3, 47)
    c.cut(117, y + 1, 39, 119, y + 3, 43); c.cut(137, y + 1, 39, 139, y + 3, 43)
    c.fill(114, y, 39, 142, y, 47, 'polished_andesite') if False else None


def wings(c):
    y = TR
    for m in (0, 1):
        X = (lambda x: x) if not m else (lambda x: 256 - x)
        a, b = sorted((X(80), X(110)))
        wing(c, a, 60, b, 86, y, 3, 7, 7, 'ns')
        t = gable(c, a, 60, b, 86, y + 22, 'x', 1.6, 1, wall=c.pale)
        for x in range(a + 6, b - 3, 8):
            dormer(c, x, y + 24, 86, 'south'); dormer(c, x, y + 24, 60, 'north')
        for x in (a + 10, b - 11):
            chimney(c, x, 77, y + 26, t + 3); chimney(c, x, 68, y + 26, t + 3)
        p, q = sorted((X(60), X(82)))
        wing(c, p, 54, q, 92, y, 4, 7, 7, 'nsew')
        t = hip(c, p, 54, q, 92, y + 29, 2.3, 1, flat=8)
        for x in ((p + q) // 2 - 6, (p + q) // 2 + 6):
            dormer(c, x, y + 31, 92, 'south'); dormer(c, x, y + 31, 54, 'north')
        for z in (62, 73, 84):
            dormer(c, p, y + 31, z, 'west'); dormer(c, q, y + 31, z, 'east')
        for x in (p, q):
            for z in (54, 92):
                turret(c, x, z, 3, y + 19, 13, 15, 7)
        for z in (62, 82):
            chimney(c, (p + q) // 2 - 6, z, y + 32, t + 5); chimney(c, (p + q) // 2 + 5, z, y + 32, t + 5)
        # doors: hall and wing, wing and pavilion, pavilion and garden; every storey joined
        hx = X(110)
        c.cut(X(108), y + 1, 72, X(112), y + 4, 74)
        for f in (0, 7, 14):
            c.cut(X(79), y + f + 1, 72, X(83), y + f + 3, 74)
        mx = (p + q) // 2
        c.cut(mx - 1, y + 1, 91, mx + 1, y + 4, 94)
        c.set(mx - 2, y + 5, 93, 'lantern[hanging=true]') if False else c.torch(mx - 2, y + 3, 94, 'south')
        # a wide stair in the pavilion through all its floors
        spiral(c, mx, 73, 2.2, 6.4, y, y + 21, 4.6, 0.6, 'smooth_quartz')
        c.fill(mx, y + 1, 73, mx, y + 27, 73, 'quartz_pillar[axis=y]')
        for f in (6, 13, 20, 27):
            for z in (59, 87):
                chandelier(c, mx, y + f, z, 1, 1)
            for x in range(min(X(86), X(104)), max(X(86), X(104)) + 1, 9):
                if f < 21:
                    chandelier(c, x, y + f, 73, 1, 1)
        west = not m
        # ground floor: the guards' hall and armoury (west), the kitchen and the banquet (east)
        r0, r1 = sorted((X(84), X(107)))
        if west:
            table(c, r0 + 3, 66, r0 + 14, 67, y + 1); table(c, r0 + 3, 80, r0 + 14, 81, y + 1)
            for i in range(7):
                c.ents.append(((r0 + 2.5 + i * 3, float(y + 1), 63.5), (r0 + 2 + i * 3, y + 1, 63), {'id': 'minecraft:armor_stand', 'PersistenceRequired': Byte(1), 'Rotation': L(5, [Float(0), Float(0)]), 'ArmorItems': L(10, [item('netherite_boots'), item('netherite_leggings'), item('netherite_chestplate'), item('netherite_helmet')])}))
            for i, x in enumerate(range(r0 + 1, r0 + 8, 2)):
                c.chest(x, y + 1, 83, 'north', 'royal_armory')
        else:
            table(c, r0 + 2, 71, r0 + 18, 75, y + 1)
            for x in range(r0 + 1, r0 + 12, 2):
                c.set(x, y + 1, 63, ('smoker[facing=south,lit=true]', 'furnace[facing=south]', 'water_cauldron[level=3]', 'crafting_table', 'barrel[facing=up]', 'smoker[facing=south]')[(x - r0) // 2 % 6])
            for x in range(r0 + 12, r0 + 20):
                c.set(x, y + 1, 63, 'barrel[facing=up]'); c.put(x, y + 2, 63, 'cake' if x % 3 == 0 else 'candle[candles=2,lit=true]')
        # first floor: the bodyguards' beds (west), the great library (east); second: guests, the wardrobe
        f = y + 8
        if west:
            for x in range(r0 + 1, r1, 3):
                c.bed(x, f, 65, 'blue', 'north'); c.bed(x, f, 82, 'blue', 'south')
                c.put(x + 1, f, 63, 'barrel[facing=up]')
        else:
            for x in range(r0 + 2, r1, 4):
                shelves(c, x, 63, x + 1, 68, f, 4); shelves(c, x, 78, x + 1, 83, f, 4)
            table(c, r0 + 4, 73, r0 + 12, 73, f)
        f = y + 15
        for x in range(r0 + 5, r1, 6):                             # rooms along a corridor
            c.fill(x, f, 62, x, f + 4, 68, 'dark_oak_planks'); c.fill(x, f, 78, x, f + 4, 84, 'dark_oak_planks')
        for z in (69, 77):
            c.fill(r0, f, z, r1, f + 4, z, 'dark_oak_planks')
            for x in range(r0 + 2, r1, 6):
                c.cut(x, f, z, x, f + 1, z)
                c.set(x, f, z, f'dark_oak_door[facing={"south" if z == 69 else "north"},half=lower,hinge=left,open=false]'); c.set(x, f + 1, z, f'dark_oak_door[facing={"south" if z == 69 else "north"},half=upper,hinge=left,open=false]')
        for x in range(r0 + 1, r1 - 2, 6):
            c.bed(x, f, 65, 'light_blue', 'north'); c.bed(x, f, 81, 'light_blue', 'south')
            c.put(x + 2, f, 63, 'bookshelf'); c.put(x + 2, f, 83, 'barrel[facing=up]'); c.put(x + 2, f + 1, 63, 'lantern[hanging=false]'); c.put(x + 2, f + 1, 83, 'lantern[hanging=false]')
        c.chest(r0 + 1, f, 67, 'east', 'royal_house'); c.chest(r1 - 1, f, 80, 'west', 'royal_house')


def chapel(c):
    x0, x1, z0, z1, y, H = 68, 88, 24, 48, TR, 14
    wing(c, x0, z0, x1, z1, y, 1, H, 7, 'nswe')
    c.fill(x0 + 2, y + H, z0 + 2, x1 - 2, y + H, z1 - 2, 'stone')
    c.cut(x0 + 2, y + H, z0 + 2, x1 - 2, y + H, z1 - 2)
    t = gable(c, x0, z0, x1, z1, y + H + 1, 'z', 1.9, 1, wall=c.pale)
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1):
            h = 10 + math.sqrt(max(0, 1 - ((x - 78) / 9.) ** 2)) * 7
            c.set(x, y + int(h), z, 'quartz_bricks' if z % 6 == 0 else 'smooth_quartz'); c.set(x, y + int(h) + 1, z, 'smooth_quartz')
    spike(c, 78, t, z1, 3); spike(c, 78, t, z0, 3)
    turret(c, 78, 36, 2, t - 3, 5, 12, 0)                          # a slender fleche
    for x in (x0, x1):
        turret(c, x, z1, 2, y + 9, 9, 10, 5)
    c.cut(77, y + 1, z1 - 1, 79, y + 4, z1 + 1); c.torch(76, y + 3, z1 + 2, 'south'); c.torch(80, y + 3, z1 + 2, 'south')
    for z in range(38, 46, 2):
        for x in (72, 73, 74, 82, 83, 84):
            c.set(x, y + 1, z, 'dark_oak_stairs[facing=south,half=bottom]')
    carpet(c, 77, 32, 79, 46, y + 1, 'red', 'yellow') if False else c.fill(77, y + 1, 34, 79, y + 1, 46, 'blue_carpet')
    c.fill(75, y + 1, 27, 81, y + 1, 29, 'quartz_bricks'); c.set(78, y + 2, 28, 'bell[attachment=floor,facing=south]')
    for x in (75, 81):
        c.set(x, y + 2, 28, 'candle[candles=4,lit=true]')
    chandelier(c, 78, y + 16, 40, 2, 5)


def library(c):
    cx, cz, r, y, H = 178, 36, 12, TR, 15
    for yy in range(y + 1, y + H + 1):
        k = yy - y
        for x in range(cx - 14, cx + 15):
            for z in range(cz - 14, cz + 15):
                q = math.hypot(x - cx, z - cz)
                if r - 2 < q <= r + .3 + (.8 if k in (1, 2, H) else 0):
                    c.set(x, yy, z, 'quartz_pillar[axis=y]' if abs(math.sin(6 * math.atan2(z - cz, x - cx))) < .25 and q > r - .9 else c.pale(x, yy, z))
                elif q <= r - 2:
                    c.b.pop((x, yy, z), None)
    c.disc(cx, cz, r - 1.7, y, y, lambda x, yy, z: 'dark_oak_planks')
    for a in range(12):
        t = a * math.pi / 6 + math.pi / 12
        if 1.2 < t < 2.0:
            continue
        for q in (r + .3, r - .6, r - 1.5):
            x, z = round(cx + math.cos(t) * q), round(cz + math.sin(t) * q)
            for k in range(4, 11):
                if q < r - 1:
                    c.set(x, y + k, z, 'blue_stained_glass_pane')
                else:
                    c.b.pop((x, y + k, z), None)
    for k in range(0, r + 1):                                     # the dome of green copper, a lantern on it
        q0, q1 = math.sqrt(max(0, (r + .6) ** 2 - k * k)), math.sqrt(max(0, (r + .6) ** 2 - (k + 1) ** 2))
        for x in range(cx - 14, cx + 15):
            for z in range(cz - 14, cz + 15):
                q = math.hypot(x - cx, z - cz)
                if q1 - 1.2 < q <= q0:
                    c.set(x, y + H + 1 + k, z, 'waxed_weathered_cut_copper' if abs(math.sin(4 * math.atan2(z - cz, x - cx))) > .2 else 'waxed_oxidized_copper')
    for x, z in frame(cx - 1, cz - 1, cx + 1, cz + 1):
        c.fill(x, y + H + r + 1, z, x, y + H + r + 3, z, 'quartz_pillar[axis=y]')
    c.set(cx, y + H + r + 2, cz, 'sea_lantern'); c.fill(cx - 1, y + H + r + 4, cz - 1, cx + 1, y + H + r + 4, cz + 1, 'waxed_oxidized_cut_copper'); spike(c, cx, y + H + r + 5, cz, 2)
    c.cut(cx - 1, y + 1, cz + r - 2, cx + 1, y + 4, cz + r + 2)
    for a in range(0, 360, 6):
        t = math.radians(a)
        if 70 < a < 110:
            continue
        x, z = round(cx + math.cos(t) * (r - 2.6)), round(cz + math.sin(t) * (r - 2.6))
        for k in range(1, 4):
            c.put(x, y + k, z, 'bookshelf')
    table(c, cx - 1, cz - 4, cx + 1, cz + 3, y + 1); c.set(cx + 5, y + 1, cz, 'enchanting_table'); c.chest(cx - 5, y + 1, cz, 'east', 'fort_hidden')
    chandelier(c, cx, y + H + r, cz, 4, 9)


def gardens(c):
    y = TR
    for m in (0, 1):
        X = (lambda x: x) if not m else (lambda x: 256 - x)
        # before the front: a parterre each side, a fountain in it, yews along the terrace
        for a, b, z0, z1 in ((62, 84, 97, 113), (86, 96, 97, 113)):
            p, q = sorted((X(a), X(b)))
            for x in range(p, q + 1):
                for z in range(z0, z1 + 1):
                    cross = abs(x - (p + q) // 2) <= 1 or abs(z - 105) <= 1
                    c.set(x, y, z, 'dirt_path' if False else 'smooth_stone' if cross else 'grass_block')
                    if not cross and c.r.random() < .16:
                        c.put(x, y + 1, z, c.r.choice(('blue_orchid', 'cornflower', 'white_tulip', 'lily_of_the_valley', 'allium', 'azure_bluet')))
            mx = (p + q) // 2
            for u, v, w, t in ((p, z0, mx - 2, 103), (mx + 2, z0, q, 103), (p, 107, mx - 2, z1), (mx + 2, 107, q, z1)):
                if w - u > 1:
                    hedge(c, u, v, w, t, y + 1)
        fountain(c, X(73), 105, 4, y, 5)
        for x in range(64, 108, 11):
            fir(c, X(x), 116, y + 1, 7) if False else None
        # the inner courts, north of the wings: lawns, trees, a covered way from the tower to chapel or library
        for x in range(min(X(90), X(111)), max(X(90), X(111)) + 1):
            for z in range(22, 58):
                if c.get(x, y + 1, z) is None and not (40 <= z <= 45):
                    c.set(x, y, z, 'grass_block' if (x + z * 3) % 7 else 'moss_block')
        for x, z in ((X(96), 28), (X(106), 24), (X(97), 52), (X(106), 54)):
            tree(c, x, z, y + 1, 6, 'birch' if x % 2 else 'cherry')
        statue(c, X(100), 34, y + 1, 'south')
        for x in range(min(X(80), X(113)), max(X(80), X(113)) + 1):
            for z in (41, 44):
                if c.get(x, y + 1, z) is None:
                    if (x - X(80)) % 4 == 0:
                        c.fill(x, y + 1, z, x, y + 4, z, 'quartz_pillar[axis=y]')
                    c.put(x, y + 5, z, 'quartz_stairs[facing=%s,half=top]' % ('south' if z == 41 else 'north'))
            for z in range(40, 46):
                if c.get(x, y + 5, z) is None or z in (40, 45):
                    c.put(x, y + 6, z, 'deepslate_tile_slab[type=bottom]')
            c.set(x, y, 42, 'polished_andesite'); c.set(x, y, 43, 'polished_andesite')
            if (x - X(80)) % 8 == 4:
                c.put(x, y + 5, 42, 'lantern[hanging=true]')
    for z in range(105, 118, 5):
        for x in (118, 138):
            fir(c, x, z, y + 1, 7) if z != 110 else statue(c, x, z, y + 1, 'south')
    for x in (112, 144):
        fountain(c, x, 111, 3, y, 4)


# ================================================================================================ under the palace
D1, D2, D3 = 41, 26, 8           # the floors of the three storeys
HX, HZ = 128, 80                 # the great well


def spawner(c, x, y, z, kinds, count=2, near=4, reach=14):
    c.set(x, y, z, 'spawner', {'id': 'minecraft:mob_spawner', 'SpawnData': {'entity': kinds[0]}, 'SpawnPotentials': L(10, [{'weight': Int(1), 'data': {'entity': k}} for k in kinds]),
          'Delay': F.structgen_short(60), 'MinSpawnDelay': F.structgen_short(240), 'MaxSpawnDelay': F.structgen_short(500), 'SpawnCount': F.structgen_short(count),
          'MaxNearbyEntities': F.structgen_short(near), 'RequiredPlayerRange': F.structgen_short(reach), 'SpawnRange': F.structgen_short(4)})


def trial(c, x, y, z, mob, nbt=None, total=6, together=3):
    """A trial spawner: as many foes as those who came, a key for each when they are down."""
    e = {'id': 'minecraft:' + mob, **(nbt or {})}
    conf = {'spawn_range': Int(4), 'total_mobs': Float(total), 'simultaneous_mobs': Float(together), 'total_mobs_added_per_player': Float(2), 'simultaneous_mobs_added_per_player': Float(1),
            'ticks_between_spawn': Int(30), 'spawn_potentials': L(10, [{'weight': Int(1), 'data': {'entity': e}}]),
            'loot_tables_to_eject': L(10, [{'weight': Int(3), 'data': 'minecraft:spawners/trial_chamber/key'}, {'weight': Int(1), 'data': 'minecraft:spawners/trial_chamber/consumables'}])}
    c.set(x, y, z, 'trial_spawner[ominous=false,trial_spawner_state=inactive]', {'id': 'minecraft:trial_spawner', 'normal_config': conf, 'ominous_config': conf, 'required_player_range': Int(14), 'target_cooldown_length': Int(36000)})


def vault(c, x, y, z, facing, table):
    """A vault: opened with a trial key, once by each who comes."""
    c.set(x, y, z, f'vault[facing={facing},ominous=false,vault_state=inactive]', {'id': 'minecraft:vault', 'config': {'loot_table': f'{NS}:chests/{table}', 'key_item': {'id': 'minecraft:trial_key', 'count': Int(1)}, 'activation_range': Double(4), 'deactivation_range': Double(4.5)}})


def lit(c, x, y, z, soul=True):
    c.put(x, y, z, 'soul_lantern[hanging=true]' if soul else 'lantern[hanging=true]')


def corridor(c, x0, z0, x1, z1, floor, high=4, wall=None, paving=None, light=6):
    """A passage between two points along one axis, five wide outside, three inside, ribs and lights along it."""
    if x0 == x1:
        a, b = sorted((z0, z1)); c.room(x0 - 1, floor + 1, a, x0 + 1, floor + high, b, wall, paving)
        for i, z in enumerate(range(a, b + 1)):
            if i % light == light // 2:
                lit(c, x0, floor + high, z)
                for s in (-1, 1):
                    c.set(x0 + s, floor + high, z, f'polished_deepslate_stairs[facing={"west" if s < 0 else "east"},half=top]')
    else:
        a, b = sorted((x0, x1)); c.room(a, floor + 1, z0 - 1, b, floor + high, z0 + 1, wall, paving)
        for i, x in enumerate(range(a, b + 1)):
            if i % light == light // 2:
                lit(c, x, floor + high, z0)
                for s in (-1, 1):
                    c.set(x, floor + high, z0 + s, f'polished_deepslate_stairs[facing={"north" if s < 0 else "south"},half=top]')


def tomb(c, x, z, y, way='z', chest=None):
    m = 'polished_blackstone_brick'
    for k in range(3):
        p = (x, z + k) if way == 'z' else (x + k, z)
        c.set(p[0], y, p[1], 'polished_blackstone_bricks'); c.set(p[0], y + 1, p[1], f'{m}_slab[type=bottom]')
        c.set(p[0] + (1 if way == 'z' else 0), y, p[1] + (0 if way == 'z' else 1), 'polished_blackstone_bricks'); c.set(p[0] + (1 if way == 'z' else 0), y + 1, p[1] + (0 if way == 'z' else 1), f'{m}_slab[type=bottom]')
    if chest:
        c.chest(x, y, z + (1 if way == 'z' else 0), 'west', chest)


def bones(c, x0, y0, z0, x1, y1, z1):
    """The ossuary's walls: long bones laid in rows, a row of skulls at the height of the eye."""
    for (x, y, z), (s, n) in list(c.b.items()):
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1 and s != OPEN and any(c.b.get((x + a, y, z + b), (0,))[0] == OPEN for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            if y == y0 + 1 and c.r.random() < .5:
                for w, (a, b) in VEC.items():
                    if c.b.get((x + a, y, z + b), (0,))[0] == OPEN:
                        c.set(x + a, y, z + b, f'skeleton_wall_skull[facing={w}]', {'id': 'minecraft:skull'}); break
            c.set(x, y, z, 'bone_block[axis=%s]' % ('y' if (y - y0) % 4 == 3 else 'x' if c.r.random() < .5 else 'z') if c.r.random() < .8 else 'chiseled_deepslate')


def ribs(c, x0, z0, x1, z1, floor, top, axis, bay=5, drop=3, stone='tuff_bricks', pilaster=True):
    """A pointed vault under a room's flat ceiling (its inside x0..x1, z0..z1, the topmost open cell top), ribs over pilasters
    every bay along the axis."""
    half = ((z1 - z0) if axis == 'x' else (x1 - x0)) / 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u, a = ((z - z0), (x - x0)) if axis == 'x' else ((x - x0), (z - z0))
            d = min(u, 2 * half - u)
            rib = a % bay == bay // 2
            n = drop * max(0, 1 - d / max(half, 1)) ** 1.5
            k = int(round(n)) + (1 if rib else 0)
            side = u <= half
            f = ('north' if side else 'south') if axis == 'x' else ('west' if side else 'east')
            for i in range(k):
                y = top - i
                if c.b.get((x, y, z), (0,))[0] == OPEN:
                    c.set(x, y, z, stone if rib else c.deep(x, y, z))
            y = top - k
            if c.b.get((x, y, z), (0,))[0] == OPEN and (n % 1 > .3 or rib) and d < half - .6:
                c.set(x, y, z, f'{"tuff_brick" if rib else "deepslate_brick"}_stairs[facing={f},half=top]')
            if rib and pilaster and d == 0:
                for y in range(floor + 1, top - k + 1):
                    if c.b.get((x, y, z), (0,))[0] == OPEN:
                        c.set(x, y, z, 'chiseled_tuff_bricks' if y in (floor + 1, top - k) else 'polished_tuff')


def weather(c):
    """Time on the walls underground: darker and coarser at the foot, cracked in patches, moss by the water, ash and glow in
    the deep; rubble where wall and floor meet; roots and webs above."""
    side = ((1, 0), (-1, 0), (0, 1), (0, -1))
    stones = {'deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate', 'deepslate_tiles'}
    b = c.b
    keep = set()
    for (x, y, z), (s, n) in b.items():
        if s.startswith(('lever', 'command', 'iron_door', 'oak_door', 'chest', 'trapped', 'vault', 'trial', 'stone_pressure', 'dispenser', 'tripwire', 'ladder', 'redstone', 'spawner')) and y < G:
            for a in range(-2, 3):
                for d in range(-2, 3):
                    keep.add((x + a, z + d, y // 9))
    for (x, y, z), (s, n) in list(b.items()):
        if y >= 50 or n is not None:
            continue
        name = s.split('[')[0]
        floor = D1 if y >= D1 else D2 if y >= D2 else D3
        wet = (150 < x < 202 and y < 50 and x > 137 and z > 60)
        noise = math.sin(x * .7 + y * .5) + math.sin(z * .63 - y * .4) + math.sin((x + z) * .23)
        if name in stones:
            wall = any(b.get((x + a, y, z + d), (0,))[0] == OPEN for a, d in side)
            up = b.get((x, y + 1, z), (0,))[0] == OPEN
            k = c.r.random()
            if up and y in (D1, D2, D3):                        # flags, worn along the middle, broken in patches
                v = noise + (k - .5) * 1.6
                b[(x, y, z)] = ('mossy_cobblestone' if wet and v > 1.3 else 'cobbled_deepslate' if v > 1.5 else 'cracked_deepslate_tiles' if v > .9 else 'deepslate_tiles' if v > -.3 else 'polished_deepslate' if v > -1.4 else 'tuff_bricks', None)
            elif wall:
                h = y - floor + (k - .5) * 2
                if wet:
                    m = 'mossy_cobblestone' if h < 1.6 else 'mossy_stone_bricks' if noise > .9 else 'tuff_bricks' if h > 4 else 'stone_bricks' if noise < -.9 else 'deepslate_bricks'
                elif floor == D3:
                    m = 'blackstone' if h < 2 else 'polished_blackstone_bricks' if noise > .2 else 'cracked_polished_blackstone_bricks' if noise > -.4 else 'deepslate_bricks'
                else:
                    m = 'cobbled_deepslate' if h < 1.2 else 'cracked_deepslate_bricks' if noise > 1.1 else 'deepslate_bricks' if h < 4.2 else 'tuff_bricks' if noise < .5 else 'polished_tuff'
                b[(x, y, z)] = (m, None)
        elif s == OPEN and y in (D1 + 1, D2 + 1, D3 + 1) and (x, z, y // 9) not in keep:
            under = b.get((x, y - 1, z), (OPEN,))[0]
            if under == OPEN or any(q in under for q in ('water', 'lava', 'stairs', 'slab', 'carpet', 'dripstone', 'void')):
                continue
            near = [(a, d) for a, d in side if (b.get((x + a, y, z + d), (OPEN,))[0].split('[')[0]) in stones | {'mossy_cobblestone', 'stone_bricks', 'tuff_bricks', 'blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'polished_tuff', 'mossy_stone_bricks'}]
            if len(near) == 1 and c.r.random() < .13:
                a, d = near[0]
                f = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(a, d)]
                m = 'cobbled_deepslate' if floor != D3 else 'blackstone'
                b[(x, y, z)] = (c.r.choice((f'{m}_stairs[facing={f},half=bottom]', f'{m}_slab[type=bottom]', f'{m}_slab[type=bottom]', f'{m}_wall[up=true]')), None)
            elif len(near) >= 2 and c.r.random() < .35:
                b[(x, y, z)] = (c.r.choice(('cobweb', 'gravel', 'cobbled_deepslate', 'cobbled_deepslate_slab[type=bottom]')), None)
        elif s == OPEN and y < 49 and b.get((x, y + 1, z), (OPEN,))[0].split('[')[0] in stones and (x, z, y // 9) not in keep and c.r.random() < (.10 if wet else .035):
            b[(x, y, z)] = ('hanging_roots' if c.r.random() < .7 else 'cobweb', None)


def breach(c, x, y, z, r=3.4):
    """Where the wall has come down and the rock looks in: a hollow, a slope of rubble, a root or two."""
    for a in range(-6, 7):
        for h in range(-1, 6):
            for d in range(-6, 7):
                q = math.sqrt(a * a + (h - 1) ** 2 * 1.3 + d * d) + math.sin(a * 1.7 + d * 2.1 + h) * .5
                p = (x + a, y + h, z + d)
                have = c.b.get(p)
                if q <= r:
                    if h < 0 or (h == 0 and c.r.random() < .55) or (h == 1 and q > r - 1 and c.r.random() < .5):
                        if have is None or have[0].split('[')[0] in ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate'):
                            c.set(*p, c.r.choice(('gravel', 'cobbled_deepslate', 'tuff', 'cobbled_deepslate_slab[type=bottom]' if h >= 0 else 'tuff')))
                    elif have is None or have[0].split('[')[0] in ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate'):
                        c.set(*p, OPEN)
                elif q <= r + 1.5 and have is None:
                    c.set(*p, c.r.choice(('tuff', 'deepslate', 'stone', 'cobbled_deepslate')))


def dungeon(c):
    A, B, Z = D1 + 1, D2 + 1, D3 + 1              # where one stands
    tiles = lambda x, y, z: 'polished_deepslate' if (x + z) % 2 else 'deepslate_tiles'
    # ------------------------------------------------------------------ the great well
    c.round_room(HX, HZ, 10, Z, 49, None, 'polished_blackstone_bricks')
    for x in range(HX - 11, HX + 12):
        for z in range(HZ - 11, HZ + 12):
            q = math.hypot(x - HX, z - HZ)
            if q <= 10:
                for f in (D1, D2):
                    if q > 5.6:
                        c.set(x, f, z, 'deepslate_tiles' if q > 6.6 else c.gild if int(math.atan2(z - HZ, x - HX) * 8) % 6 == 0 else 'polished_blackstone')
                        c.set(x, f - 1, z, 'polished_deepslate')
                    if 5.4 < q <= 6.4:
                        c.set(x, f + 1, z, 'polished_blackstone_brick_wall[up=true]')
                if q > 9.0 and abs(math.sin(4 * math.atan2(z - HZ, x - HX))) < .2:
                    for y in range(Z, 50):
                        c.set(x, y, z, 'polished_basalt[axis=y]') if y not in range(D1 + 1, D1 + 5) and y not in range(D2 + 1, D2 + 5) else None
                if q < 4.6:
                    c.set(x, D3, z, 'crying_obsidian' if q < 1.5 else 'polished_blackstone' if int(q) % 2 else 'obsidian')
    spiral(c, HX, HZ, 5.6, 9.2, D2, D1, 4.6, 2.55 - 15 / 4.6, 'polished_deepslate')
    spiral(c, HX, HZ, 5.6, 9.2, D3, D2, 4.6, 2.55 - 18 / 4.6, 'polished_deepslate')
    # a stone king hangs in the shaft from four chains, soul fire in the bowl under him
    for y in range(24, 50):
        for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
            c.put(HX + a, y, HZ + b, 'chain[axis=y]') if y > 34 else None
    c.fill(HX - 3, 34, HZ, HX + 3, 34, HZ, 'polished_blackstone'); c.fill(HX, 34, HZ - 3, HX, 34, HZ + 3, 'polished_blackstone')
    c.fill(HX - 1, 28, HZ, HX + 1, 33, HZ, 'chiseled_polished_blackstone'); c.fill(HX, 22, HZ, HX, 36, HZ, 'gilded_blackstone'); c.fill(HX - 1, 35, HZ - 1, HX + 1, 37, HZ + 1, 'polished_blackstone_bricks')
    c.set(HX, 38, HZ, c.gild); c.fill(HX, 16, HZ, HX, 21, HZ, 'chain[axis=y]'); c.set(HX, 15, HZ, 'soul_campfire[lit=true]'); c.set(HX, 14, HZ, 'polished_blackstone')
    for a in range(6):
        x, z = round(HX + math.cos(a * math.pi / 3) * 8.6), round(HZ + math.sin(a * math.pi / 3) * 8.6)
        for f in (D1, D2, D3):
            x2, z2 = round(HX + math.cos(a * math.pi / 3 + .5) * 6), round(HZ + math.sin(a * math.pi / 3 + .5) * 6)
            if 'wall[' in (c.get(x2, f + 1, z2) or '') and f != D3:
                c.put(x2, f + 2, z2, 'soul_lantern[hanging=false]')
    # ------------------------------------------------------------------ first storey, west: the hall of the kings (a closed fight), the seal behind it
    corridor(c, 109, HZ, 119, HZ, D1, 5, None, tiles)
    c.room(78, A, 69, 108, 49, 91, None, tiles); ribs(c, 78, 69, 108, 91, D1, 49, 'x', 6, 4)
    for x in range(82, 107, 6):                                   # its kings on both sides, their tombs before them
        for z, w in ((70, 'south'), (90, 'north')):
            c.fill(x - 1, A, z, x + 1, A, z, 'polished_blackstone_bricks'); c.fill(x, A + 1, z, x, A + 4, z, 'chiseled_polished_blackstone'); c.set(x, A + 5, z, f'wither_skeleton_skull[rotation={8 if w == "north" else 0}]', {'id': 'minecraft:skull'}); c.set(x - 1, A + 3, z, 'iron_bars'); c.set(x + 1, A + 3, z, 'polished_blackstone_wall[up=true]')
            tomb(c, x, 73 if w == 'south' else 85, A)
        for z in (76, 84):
            c.fill(x + 3, A, z, x + 3, 49, z, 'polished_tuff'); c.set(x + 3, A, z, 'chiseled_tuff_bricks'); c.set(x + 3, 46, z, 'chiseled_tuff_bricks'); c.torch(x + 3, A + 3, z + (1 if z < 80 else -1), 'south' if z < 80 else 'north')
    for x in (86, 100):
        chandelier(c, x, 49, 80, 2, 2)
    c.fill(80, A, 80, 107, A, 80, 'red_carpet')
    c.room(66, A, 75, 76, 48, 85, None, lambda x, y, z: 'gilded_blackstone' if (x + z) % 6 == 0 else 'polished_blackstone'); ribs(c, 66, 75, 76, 85, D1, 48, 'x', 5, 3)      # the first king's shrine: the seal, his hoard
    c.cut(77, A, 79, 77, A + 3, 81)
    c.set(66, A + 2, 80, 'polished_blackstone'); c.fill(66, A, 78, 66, A + 4, 82, 'crying_obsidian'); LEV1 = (67, A + 1, 80); c.set(*LEV1, 'lever[face=wall,facing=east,powered=false]')
    tomb(c, 70, 77, A, 'z', 'fort_hidden'); tomb(c, 70, 82, A, 'z', 'royal_treasury')
    vault(c, 75, A, 76, 'south', 'fort_hidden') if False else c.chest(75, A, 76, 'south', 'fort_armory')
    for z in (77, 83):
        c.set(68, A, z, 'soul_campfire[lit=true]')
    old = suit('chainmail', 3)
    c.mark(92, D1 - 1, 80, {'Kind': 'fight', 'Begin': '歴代の王の墓守が目を覚ました！ 扉が閉ざされた', 'Say': '墓守は眠りについた。奥の霊廟への道が開いた', 'Room': [78, A, 69, 108, 48, 91],
           'Doors': [109, A, 79, 109, A + 4, 81, 77, A, 79, 77, A + 3, 81, 89, A, 67, 91, A + 3, 68], 'Spots': [86, A, 78, 98, A, 78, 86, A, 82, 98, A, 82, 104, A, 80],
           'Waves': L(9, [L(10, [foe('skeleton', 4, '王の墓守', arms(item('bow', 1, {'power': 2}), hp=60, **old)), foe('zombie', 3, '王の墓守', arms(item('iron_sword', 1, {'sharpness': 3}), item('shield'), hp=80, IsBaby=Byte(0), **old))]),
                          L(10, [foe('stray', 3, '凍れる弓衛', arms(item('bow', 1, {'power': 3}), hp=90, **old)), foe('husk', 4, '黄金の近衛', arms(item('golden_axe', 1, {'sharpness': 5}), hp=120, IsBaby=Byte(0), **suit('golden', 4)))]),
                          L(10, [foe('wither_skeleton', 1, '初代王アルドレク', arms(item('netherite_sword', 1, {'sharpness': 5}), hp=700, **suit('netherite', 4))), foe('skeleton', 2, '王の墓守', arms(item('bow', 1, {'power': 3}), hp=80, **old))])])})
    c.cut(77, A, 79, 77, A + 3, 81)
    for z in range(79, 82):
        for k in range(4):
            c.set(77, A + k, z, 'iron_bars')
    # ------------------------------------------------------------------ first storey, north-west: the ossuary, winding from the chapel's stair to the hall
    mz = lambda x0, z0, x1, z1: c.room(min(x0, x1) - 1, A, min(z0, z1) - 1, max(x0, x1) + 1, A + 3, max(z0, z1) + 1, None, 'cobbled_deepslate')
    path = [(74, 34), (74, 46), (82, 46), (82, 38), (92, 38), (92, 52), (84, 52), (84, 60), (74, 60), (74, 52)]
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        mz(x0, z0, x1, z1)
    mz(84, 60, 90, 60); mz(90, 60, 90, 68); mz(92, 38, 104, 38); mz(104, 38, 104, 56); mz(104, 56, 92, 56) if False else mz(104, 56, 90, 56) if False else None
    mz(98, 56, 104, 56); mz(98, 56, 98, 62); mz(98, 62, 90, 62)
    bones(c, 70, A, 30, 107, A + 3, 67)
    for x, z in ((74, 40), (82, 42), (87, 38), (92, 45), (84, 56), (79, 60), (74, 56), (98, 38), (104, 47), (98, 59), (90, 65)):
        c.set(x, A + 3, z, 'soul_lantern[hanging=true]')
    for x, z in ((82, 45), (92, 51), (75, 60), (104, 55)):
        c.put(x, A, z, 'cobweb'); c.put(x, A + 1, z, 'cobweb') if x % 2 else None
    spawner(c, 92, A, 42, [{'id': 'minecraft:skeleton'}, {'id': 'minecraft:stray'}]); spawner(c, 104, A, 50, [{'id': 'minecraft:cave_spider'}, {'id': 'minecraft:skeleton'}])
    c.chest(73, A, 52, 'east', 'royal_house'); c.chest(105, A, 39, 'west', 'fort_armory')
    flamer(c, 84, D1, 57); trap(c, 'wire', 81, 38, A - 19) if False else None
    # down from the chapel's altar
    c.round_room(78, 28, 4, A, 50)
    c.round_room(78, 28, 4, 51, TR - 1, 'stone_bricks')
    for x in range(72, 85):
        for z in range(22, 35):
            if math.hypot(x - 78, z - 28) <= 4 and (x, TR, z) in c.b:
                c.b.pop((x, TR, z), None)
    c.cut(74, TR, 24, 82, TR + 2, 31)
    for x in range(72, 85):
        for z in range(23, 34):
            q = math.hypot(x - 78, z - 28)
            if q > 4.0 and q < 7 and TR == TR:
                c.set(x, TR, z, 'smooth_quartz')
            if 4.0 < q <= 5.0 and not (z > 31 and abs(x - 78) <= 1):
                c.set(x, TR + 1, z, 'quartz_bricks' if (x + z) % 2 else 'iron_bars')
    spiral(c, 78, 28, 1.0, 4.0, D1, TR, 2.6, math.pi / 2 - (TR - D1) / 2.6 + .35, 'polished_deepslate')
    c.fill(78, A, 28, 78, TR + 1, 28, 'polished_basalt[axis=y]'); c.set(78, TR + 2, 28, 'soul_lantern[hanging=false]')
    for k in range(3, 17, 5):
        c.put(79, A + k, 28, 'soul_wall_torch[facing=east]'); c.put(77, A + k + 2, 28, 'soul_wall_torch[facing=west]')
    mz(74, 28, 74, 34)
    # ------------------------------------------------------------------ first storey, north: the royal treasury, seen through its bars before it can be reached
    c.room(114, A, 46, 142, 49, 61, 'polished_blackstone_bricks', lambda x, y, z: 'gilded_blackstone' if (x + z) % 7 == 0 and x % 2 else 'polished_blackstone'); ribs(c, 114, 46, 142, 61, D1, 49, 'x', 6, 3)
    for x in (118, 124, 132, 138):
        for z in (50, 57):
            c.fill(x, A, z, x, 49, z, 'quartz_pillar[axis=y]'); c.set(x, A, z, c.gild); c.set(x, 49, z, c.gild)
    for x in (121, 135):
        chandelier(c, x, 49, 53, 1, 1)
    for i in range(46):                                           # gold in heaps
        x, z = c.r.choice(((116, 48), (140, 48), (116, 59), (140, 59), (128, 48)))
        x += round(c.r.gauss(0, 1.5)); z += round(c.r.gauss(0, 1.1))
        if 114 <= x <= 142 and 46 <= z <= 61:
            y = A
            while c.get(x, y, z) and y < A + 3:
                y += 1
            c.put(x, y, z, c.r.choice(('raw_gold_block', 'gold_block', 'gold_block', 'emerald_block', 'yellow_carpet')))
    for i, (x, z, f) in enumerate(((120, 46, 'south'), (122, 46, 'south'), (134, 46, 'south'), (136, 46, 'south'), (114, 52, 'east'), (114, 54, 'east'), (142, 52, 'west'), (142, 54, 'west'), (126, 46, 'south'), (130, 46, 'south'))):
        c.cut(x, A, z, x, A + 2, z)
        c.chest(x, A, z, f, 'royal_treasury')
        c.b[(x, A, z)][1]['NeoForgeData'] = {'RoyalTreasury': Byte(1), 'RoyalGateOffset': L(3, [Int(126 - x), Int(0), Int(63 - z)]), 'RoyalGateWidth': Int(5)}
    c.room(126, A, 62, 130, A + 4, 70, 'polished_blackstone_bricks', tiles)
    for x in range(126, 131):
        for k in range(5):
            c.set(x, A + k, 66, 'iron_bars' if k < 4 and x not in (128, 129, 127) else 'polished_blackstone_bricks' if k == 4 or x != 128 else 'iron_bars')
    for k in (0, 1):
        c.set(128, A + k, 66, f'iron_door[facing=north,half={"lower" if k == 0 else "upper"},hinge=left,open=false,powered=false]')
    c.set(128, A + 2, 66, 'polished_blackstone_bricks'); c.set(129, A + 1, 65, 'lever[face=wall,facing=north,powered=false]')
    c.set(126, A + 3, 64, 'lantern[hanging=false]') if False else lit(c, 128, A + 4, 64, False); lit(c, 128, A + 4, 69)
    # the hidden stair from behind the throne
    c.box(99, TR + 1, 46, 109, TR + 9, 58, c.pale); c.cut(101, TR + 1, 48, 107, TR + 6, 56); c.fill(101, TR, 48, 107, TR, 56, 'dark_oak_planks')
    hip(c, 99, 46, 109, 58, TR + 10, 1.5, 0)
    secret(c, 111, TR + 1, 53, 'south', 'west')
    c.cut(108, TR + 1, 53, 108, TR + 2, 53)
    shelves(c, 101, 48, 101, 50, TR + 1); c.chest(107, TR + 1, 48, 'south', 'fort_armory')
    c.round_room(104, 52, 3, A, 50); c.round_room(104, 52, 3, 51, TR - 1, 'stone_bricks')
    for x in range(100, 109):
        for z in range(48, 57):
            if math.hypot(x - 104, z - 52) <= 3:
                c.b.pop((x, TR, z), None)
    spiral(c, 104, 52, 1.0, 3.1, D1, TR, 2.4, -(TR - D1) / 2.4 + .4, 'polished_deepslate')
    c.fill(104, A, 52, 104, TR, 52, 'polished_basalt[axis=y]'); c.set(104, TR + 1, 52, 'lantern[hanging=false]')
    for k in range(4, 17, 5):
        c.put(105, A + k, 52, 'wall_torch[facing=east]'); c.put(103, A + k + 2, 52, 'wall_torch[facing=west]')
    corridor(c, 107, 52, 113, 52, D1, 4, 'polished_blackstone_bricks', tiles)
    # ------------------------------------------------------------------ first storey, east: the cistern
    corridor(c, 137, HZ, 151, HZ, D1, 5, None, tiles)
    c.room(152, 34, 62, 190, 49, 98, 'deepslate_bricks', 'polished_deepslate')
    for x in range(152, 191):
        for z in range(62, 99):
            for y in range(34, 41):
                c.set(x, y, z, 'water')
    for x in range(155, 190, 5):
        for z in range(65, 98, 5):
            c.fill(x, 34, z, x, 49, z, 'polished_diorite' if False else 'quartz_pillar[axis=y]')
            broken = c.r.random() < .2
            for a, b, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                c.set(x + a, 49, z + b, 'chiseled_quartz_block'); c.set(x + a, 48, z + b, f'quartz_stairs[facing={f},half=top]')
            if broken and not (x < 160 and 74 < z < 86):
                c.cut(x, 42, z, x, 46, z); c.set(x, 41, z, 'smooth_quartz')
            elif (x + z) % 3 == 0:
                c.torch(x + 1, 44, z, 'east')
    c.fill(152, D1, 77, 158, D1, 83, 'deepslate_tiles')           # a landing, stones across, the islet with the seal
    way = [(160, 81), (162, 83), (164, 81), (166, 79), (168, 77), (170, 75), (172, 73), (174, 75)]
    for i, (x, z) in enumerate(way):
        c.fill(x, 38, z, x, D1, z, 'polished_deepslate')
        c.set(x, D1, z, 'deepslate_tile_slab[type=top]' if i % 2 else 'polished_deepslate')
        if i % 3 == 0:
            c.set(x + 1, D1, z, 'cracked_deepslate_tiles')
    for x in range(174, 184):
        for z in range(74, 86):
            if math.hypot(x - 178.5, z - 79.5) <= 5.2:
                c.fill(x, 34, z, x, D1, z, 'prismarine_bricks')
                c.cut(x, A, z, x, 47, z)
    for y in range(37, A):                                        # ladders out of the water, at the landing and on the islet
        c.set(159, y, 80, 'ladder[facing=east]'); c.set(158, y, 80, 'polished_deepslate')
        c.set(172, y, 79, 'ladder[facing=west]'); c.set(173, y, 79, 'prismarine_bricks')
    c.set(173, D1, 79, 'prismarine_bricks'); c.set(174, D1, 79, 'prismarine_bricks')
    c.fill(178, A, 79, 180, A, 81, 'dark_prismarine'); c.set(179, A + 1, 80, 'prismarine_wall[up=true]') if False else c.set(179, A + 1, 80, 'dark_prismarine'); LEV2 = (178, A + 1, 80)
    c.set(*LEV2, 'lever[face=wall,facing=west,powered=false]'); c.set(179, A + 2, 80, 'sea_lantern')
    trial(c, 176, A, 77, 'drowned', {'HandItems': L(10, [item('trident'), {}]), 'HandDropChances': L(5, [Float(0), Float(0)])}, 6, 3); vault(c, 181, A, 83, 'west', 'fort_hidden'); c.chest(181, A, 76, 'west', 'royal_house')
    spawner(c, 170, 35, 92, [{'id': 'minecraft:drowned'}, {'id': 'minecraft:guardian'}]); c.chest(188, 35, 64, 'west', 'fort_hidden'); c.set(188, 35, 66, 'sea_lantern'); c.set(154, 35, 96, 'sea_lantern')
    for x, z in ((165, 90), (185, 90), (185, 68), (160, 68)):
        c.set(x, 34, z, 'sea_lantern')
    # its overflow: down a pipe into the drains
    c.room(186, B, 92, 189, 33, 95, 'polished_deepslate')
    for x in range(186, 190):
        for z in range(92, 96):
            c.set(x, 33, z, 'deepslate_tiles' if not (187 <= x <= 188 and 93 <= z <= 94) else 'water')
            for y in range(34, 41):
                c.set(x, y, z, 'water')
            for y in range(B, 33):
                if 187 <= x <= 188 and 93 <= z <= 94:
                    c.set(x, y, z, 'water[level=8]' if y > B + 1 else 'water')
    # ------------------------------------------------------------------ second storey, east: the drains, in from the canal's quay
    c.room(138, B, 77, 200, B + 6, 83, None, 'cobbled_deepslate')
    c.room(194, B, 77, 200, B + 6, 122, None, 'cobbled_deepslate')
    ribs(c, 138, 77, 193, 83, D2, B + 6, 'x', 8, 3); ribs(c, 194, 84, 200, 119, D2, B + 6, 'z', 8, 3)
    c.room(185, B, 84, 193, B + 6, 96, None, 'cobbled_deepslate') if False else c.room(186, B, 84, 189, B + 5, 91, None, 'cobbled_deepslate')
    for x in range(138, 199):
        for z in (79, 80, 81):
            c.set(x, D2, z, 'water'); c.set(x, D2 - 1, z, 'mossy_cobblestone')
    for z in range(79, 121):
        for x in (196, 197, 198):
            c.set(x, D2, z, 'water'); c.set(x, D2 - 1, z, 'mossy_cobblestone')
    for x in range(142, 194, 8):                                  # ribs, lights, planks across, things that float
        for z in (77, 83):
            c.fill(x, B, z, x, B + 6, z, 'polished_basalt[axis=y]')
        for z in range(78, 83):
            c.set(x, B + 6, z, 'polished_deepslate')
        lit(c, x, B + 5, 80)
        if x % 16 == 14:
            for z in (79, 80, 81):
                c.set(x + 3, D2, z, 'spruce_slab[type=top]')
    for z in range(88, 120, 8):
        for x in (194, 200):
            c.fill(x, B, z, x, B + 6, z, 'polished_basalt[axis=y]')
        lit(c, 197, B + 6, z); c.set(196, D2, z + 3, 'spruce_slab[type=top]'); c.set(197, D2, z + 3, 'spruce_slab[type=top]'); c.set(198, D2, z + 3, 'spruce_slab[type=top]')
    for x in range(146, 192, 9):
        c.put(x, B, 83, 'cobweb') if x % 2 else c.put(x, B, 77, 'brown_mushroom')
        c.put(x + 2, B + 5, 78, 'vine[up=true]') if False else None
    spawner(c, 170, B, 77, [{'id': 'minecraft:slime', 'Size': Int(1)}, {'id': 'minecraft:drowned'}]); spawner(c, 200, B, 104, [{'id': 'minecraft:silverfish'}, {'id': 'minecraft:drowned'}])
    c.chest(139, B, 77, 'south', 'royal_house')
    # the stair from the drains to the boatman's hut on the quay
    for k in range(0, 26):
        x = 193 - k
        c.room(x, D2 + k + 1, 120, x, D2 + k + 5, 122, 'mossy_stone_bricks')
        for z in (120, 121, 122):
            c.set(x, D2 + k + 1, z, 'stone_brick_stairs[facing=west,half=bottom]')
        if k % 6 == 3:
            c.put(x, D2 + k + 4, 120, 'wall_torch[facing=south]')
    for z in (120, 121, 122):                                     # its grate, a door in it
        for k in range(1, 7):
            c.set(194, D2 + k, z, 'iron_bars')
    c.set(194, B, 121, 'oak_door[facing=west,half=lower,hinge=left,open=false]'); c.set(194, B + 1, 121, 'oak_door[facing=west,half=upper,hinge=left,open=false]')
    # ------------------------------------------------------------------ second storey, west: the prison
    corridor(c, 109, HZ, 119, HZ, D2, 4, None, tiles)
    c.room(68, B, 78, 108, B + 6, 82, None, tiles); ribs(c, 68, 78, 108, 82, D2, B + 6, 'x', 7, 2, pilaster=False)
    held = {72: ('pillager', '捕虜の襲撃者'), 79: ('witch', '魔法犯罪者'), 86: ('piglin_brute', 'ネザー危険種')}
    for x in range(69, 105, 7):
        for z0, z1, bar in ((72, 76, 77), (84, 88, 83)):
            c.room(x, B, z0, x + 5, B + 3, z1, None, 'cobbled_deepslate')
            for a in range(x, x + 6):
                for k in range(4):
                    c.set(a, B + k, bar, 'iron_bars')
            for k in (0, 1):
                c.set(x + 2, B + k, bar, f'iron_door[facing={"north" if bar == 77 else "south"},half={"lower" if k == 0 else "upper"},hinge=left,open=false,powered=false]')
            out = 78 if bar == 77 else 82
            c.set(x + 3, B, bar, 'polished_deepslate'); c.set(x + 3, B + 1, bar, 'polished_deepslate')
            c.set(x + 3, B + 1, out, f'lever[face=wall,facing={"south" if bar == 77 else "north"},powered=false]')
            c.put(x, B, z0 if bar == 77 else z1, 'hay_block[axis=x]'); c.put(x + 5, B, z1 if bar == 77 else z0, 'cauldron')
            if c.r.random() < .4:
                c.put(x + 4, B, (z0 + z1) // 2, f'skeleton_skull[rotation={c.r.randint(0, 15)}]', {'id': 'minecraft:skull'})
            for h, (kind, name) in held.items():
                if abs(h - x - 3) <= 1:
                    c.who(x + 2, B, (z0 + z1) // 2, kind, {'CustomName': json.dumps({'text': name}, ensure_ascii=False), 'NoAI': Byte(1), 'Invulnerable': Byte(0)})
        c.set(x + 3, B + 6, 80, 'chain[axis=y]'); lit(c, x + 3, B + 5, 80)
    # one cell's back wall is broken: a tunnel up into the ossuary
    c.room(69, B, 66, 71, B + 2, 71, 'cobbled_deepslate', 'gravel'); c.cut(70, B, 71, 71, B + 1, 72)
    c.room(70, B, 62, 70, A + 1, 65, 'cobbled_deepslate', 'gravel') if False else c.room(70, B, 63, 71, A + 2, 65, 'cobbled_deepslate', 'gravel')
    for y in range(B, A + 1):
        c.set(70, y, 63, 'ladder[facing=south]')
    c.fill(71, D1, 63, 71, D1, 65, 'cobbled_deepslate'); c.fill(70, D1, 64, 70, D1, 65, 'cobbled_deepslate')
    c.room(71, A, 60, 72, A + 2, 64, 'cobbled_deepslate', 'gravel'); c.set(72, A, 61, 'cobweb'); c.set(71, A + 2, 62, 'soul_lantern[hanging=true]')
    # the gaoler's hall (a closed fight) and the rack room, where the third seal is
    c.room(82, B, 50, 106, B + 8, 68, None, tiles); ribs(c, 82, 50, 106, 68, D2, B + 8, 'x', 6, 4)
    c.room(93, B, 69, 95, B + 3, 71, None, tiles)
    for z in (72, 73, 74, 75, 76, 77):
        pass
    for x in range(86, 106, 6):
        for z in (53, 65):
            c.fill(x, B, z, x, B + 7, z, 'polished_basalt[axis=y]')
            for k in range(2):
                c.set(x + 1, B + 6 - k, z, 'chain[axis=y]')
    for x, z in ((88, 59), (100, 59)):
        chandelier(c, x, B + 8, z, 2, 1)
    table(c, 92, 58, 96, 60, B)
    for x, z in ((84, 51), (84, 67), (104, 51), (104, 67)):
        c.put(x, B, z, 'barrel[facing=up]'); c.put(x, B + 1, z, 'lantern[hanging=false]')
    c.room(68, B, 52, 80, B + 5, 64, 'polished_blackstone_bricks', 'cobbled_deepslate')
    for z in (57, 58, 59):
        for k in range(4):
            c.set(81, B + k, z, 'iron_bars')
    c.fill(72, B, 57, 74, B, 57, 'spruce_slab[type=bottom]'); c.fill(72, B, 60, 74, B, 60, 'spruce_slab[type=bottom]'); c.set(71, B, 57, 'grindstone[face=floor,facing=east]')
    for x, z in ((70, 53), (78, 53), (70, 63), (78, 63)):
        for k in range(1, 4):
            c.set(x, B + 5 - k + 1 if k < 1 else B + 6 - k, z, 'chain[axis=y]')
        c.set(x, B + 1, z, 'iron_bars')
    c.set(76, B, 62, 'lava_cauldron'); c.set(69, B, 61, 'magma_block'); c.chest(79, B, 53, 'west', 'fort_hidden'); c.chest(69, B, 53, 'east', 'raider_vault')
    c.fill(68, B, 56, 68, B + 4, 60, 'crying_obsidian'); LEV3 = (69, B + 1, 58); c.set(*LEV3, 'lever[face=wall,facing=east,powered=false]')
    lit(c, 74, B + 5, 58)
    c.mark(94, D2 - 1, 59, {'Kind': 'fight', 'Begin': '看守長ガロンが笛を吹いた！ 逃げ道はない', 'Say': '看守長は倒れた。拷問部屋の格子が上がった', 'Room': [82, B, 50, 106, B + 7, 68],
           'Doors': [93, B, 69, 95, B + 3, 69, 81, B, 57, 81, B + 3, 59], 'Spots': [86, B, 56, 102, B, 56, 86, B, 62, 102, B, 62, 94, B, 53],
           'Waves': L(9, [L(10, [foe('vindicator', 3, '堕ちた看守', arms(item('iron_axe', 1, {'sharpness': 3}), hp=90)), foe('pillager', 3, '堕ちた看守', arms(item('crossbow', 1, {'quick_charge': 3}), hp=70))]),
                          L(10, [foe('witch', 2, '獄医', {}), foe('vindicator', 4, '堕ちた看守', arms(item('diamond_axe', 1, {'sharpness': 3}), hp=110))]),
                          L(10, [foe('ravager', 1, '看守長の獣', {}), foe('vindicator', 1, '看守長ガロン', arms(item('netherite_axe', 1, {'sharpness': 5, 'fire_aspect': 2}), hp=800, **suit('netherite', 4)))])])})
    # from the prison's row up to the gaoler's hall
    c.cut(93, B, 69, 95, B + 3, 77)
    for x in (92, 96):
        for z in range(71, 78):
            for y in range(B, B + 5):
                c.set(x, y, z, c.deep(x, y, z))
    for x in (93, 94, 95):
        for z in range(70, 78):
            c.set(x, D2, z, tiles(x, 0, z)); c.set(x, B + 4, z, 'polished_deepslate')
    lit(c, 94, B + 3, 74)
    # ------------------------------------------------------------------ second storey, north: the gallery of trials, the trial at its end, a way back up
    c.room(124, B, 40, 131, B + 6, 70, None, tiles); ribs(c, 124, 40, 131, 70, D2, B + 6, 'z', 6, 3, pilaster=False)
    c.cut(127, B, 70, 129, B + 3, 72)
    for z in (66, 61):
        trap(c, 'wire', 124, z, B - 19)
        c.fill(124, B + 2, z, 131, B + 5, z, 'polished_deepslate') if False else None
    for z in (57, 49):
        flamer(c, 126, D2, z); flamer(c, 129, D2, z)
    for x in range(124, 132):                                     # a pit of spikes, stones over it
        for z in range(51, 56):
            c.cut(x, D2 - 6, z, x, D2, z); c.set(x, D2 - 7, z, 'dripstone_block')
            c.set(x, D2 - 6, z, 'pointed_dripstone[thickness=tip,vertical_direction=up]')
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                for y in range(D2 - 7, D2):
                    if (x + a, y, z + b) not in c.b:
                        c.set(x + a, y, z + b, 'polished_deepslate')
    for x, z in ((126, 55), (128, 53), (126, 51), (129, 51)):
        c.set(x, D2, z, 'polished_deepslate')
    for z in range(44, 70, 6):
        None
    c.round_room(128, 27, 12, B, B + 7, None, tiles, 0)
    c.cut(126, B, 38, 130, B + 3, 40)
    for a in range(8):
        x, z = round(128 + math.cos(a * math.pi / 4 + .39) * 9), round(27 + math.sin(a * math.pi / 4 + .39) * 9)
        c.fill(x, B, z, x, B + 7, z, 'waxed_copper_block' if a % 2 else 'polished_basalt[axis=y]'); lit(c, x, B + 3, z + 1, False) if False else c.torch(x, B + 3, z + 1, 'south')
    trial(c, 124, B, 27, 'vindicator', {'HandItems': L(10, [item('iron_axe'), {}])}, 6, 3); trial(c, 132, B, 27, 'bogged', None, 6, 3); trial(c, 128, B, 22, 'breeze', None, 2, 1)
    vault(c, 125, B, 17, 'south', 'fort_hidden'); vault(c, 131, B, 17, 'south', 'royal_treasury'); c.chest(128, B, 16, 'south', 'fort_armory')
    chandelier(c, 128, B + 7, 27, 3, 1)
    # the short way back: a ladder to a door in the ossuary, opened from this side
    c.room(108, B, 26, 115, B + 3, 28, None, tiles); c.room(107, B, 26, 108, A + 2, 28, None, tiles)
    for y in range(B, A + 1):
        c.set(107, y, 27, 'ladder[facing=east]')
    c.fill(108, D1, 26, 108, D1, 28, 'polished_deepslate'); c.fill(107, D1, 26, 107, D1, 26, 'polished_deepslate'); c.fill(107, D1, 28, 107, D1, 28, 'polished_deepslate')
    c.room(107, A, 29, 108, A + 2, 36, None, tiles)
    c.set(107, A, 36, 'polished_deepslate') if False else None
    c.room(106, A, 37, 107, A + 2, 38, None, 'cobbled_deepslate')
    for k in range(3):
        c.set(107, A + k, 33, 'polished_deepslate')
        c.set(108, A + k, 33, 'polished_deepslate' if k == 2 else f'iron_door[facing=south,half={"lower" if k == 0 else "upper"},hinge=left,open=false,powered=false]')
    c.set(107, A + 1, 32, 'lever[face=wall,facing=north,powered=false]'); c.set(107, A + 2, 30, 'soul_lantern[hanging=true]')
    # ------------------------------------------------------------------ the foot of the well: the sealed door
    c.room(124, Z, 90, 132, Z + 9, 108, None, tiles); ribs(c, 124, 90, 132, 108, D3, Z + 9, 'z', 4, 4, 'polished_blackstone_bricks')
    for x in range(123, 134):
        for k in range(-1, 11):
            for z in (89, 90, 91):
                u = abs(x - 128)
                if k >= 0 and u <= 3 and k <= 7 - (u == 3):
                    c.set(x, Z + k, z, 'crying_obsidian' if (x + k) % 3 == 0 or u == 0 else 'chiseled_polished_blackstone' if z == 89 else 'obsidian')
                elif z == 89 and u <= 5:
                    c.set(x, Z + k, z, c.gild if u == 4 and k % 2 else 'polished_blackstone_bricks')
                elif c.get(x, Z + k, z) is None or z > 89:
                    c.set(x, Z + k, z, 'polished_blackstone_bricks')
    c.mark(128, D3 - 1, 90, {'Kind': 'seals', 'Levers': [*LEV1, *LEV2, *LEV3], 'Door': [125, Z, 89, 131, Z + 7, 91], 'Say': '三つの封印が砕け、竪穴の底で大扉が開いた……'})
    for z in range(94, 107, 4):
        for x, f in ((124, 'east'), (132, 'west')):
            c.fill(x, Z, z, x, Z + 8, z, 'polished_basalt[axis=y]'); c.put(x + (1 if x < 128 else -1), Z + 4, z, f'soul_wall_torch[facing={f}]')
            c.set(x, Z, z + 2, 'polished_blackstone_bricks'); c.set(x, Z + 1, z + 2, 'soul_campfire[lit=true]')
    # ------------------------------------------------------------------ the great cavern
    cx, cz, R = 128, 136, 27
    c.round_room(cx, cz, R, Z, 21, lambda x, y, z: c.r.choice(('blackstone', 'deepslate', 'cobbled_deepslate', 'blackstone', 'basalt[axis=y]')), 'blackstone', 11)
    c.cut(125, Z, 107, 131, Z + 6, 112)
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            q = math.hypot(x - cx, z - cz)
            bridge = abs(x - cx) <= 2
            if 17.5 < q <= 24.5 and not bridge:
                c.set(x, D3, z, 'lava'); c.set(x, D3 - 1, z, 'lava'); c.set(x, D3 - 2, z, 'blackstone')
            elif 17.5 < q <= 24.5:
                c.set(x, D3, z, 'polished_blackstone_bricks'); c.set(x, D3 - 1, z, 'polished_blackstone')
                if abs(x - cx) == 2:
                    c.set(x, Z, z, 'polished_blackstone_brick_wall[up=true]')
            elif q <= 17.5:
                ring = abs(q - 9) < .6 or abs(q - 15) < .6 or (q < 15 and abs(math.sin(4 * math.atan2(z - cz, x - cx))) < .07 * 9 / max(q, 2))
                c.set(x, D3, z, 'crying_obsidian' if ring else 'polished_blackstone_bricks' if c.r.random() < .8 else 'cracked_polished_blackstone_bricks')
            if q < R - 1 and c.r.random() < .06:
                y = 32
                while y > 20 and (c.b.get((x, y, z)) or (0,))[0] != OPEN:
                    y -= 1
                if y > 22:
                    c.set(x, y, z, 'pointed_dripstone[thickness=tip,vertical_direction=down]') if c.r.random() < .8 else c.set(x, y, z, 'shroomlight')
    for a in range(4):                                             # the four pylons the chains run to
        x, z = round(cx + math.cos(a * math.pi / 2 + math.pi / 4) * 13), round(cz + math.sin(a * math.pi / 2 + math.pi / 4) * 13)
        c.fill(x - 1, Z, z - 1, x + 1, Z + 1, z + 1, 'polished_blackstone_bricks'); c.fill(x, Z + 2, z, x, Z + 9, z, 'obsidian'); c.set(x, Z + 10, z, 'crying_obsidian'); c.set(x, Z + 11, z, 'soul_campfire[lit=true]')
        for y in range(Z + 12, 34):
            c.put(x, y, z, 'chain[axis=y]')
    for s, name in ((-1, '封印された危険種'), (1, '封印された危険種')):    # the two that were sealed here before him, in their cages
        x = cx + s * 24
        c.room(min(x, x + s * 6), Z, 133, max(x, x + s * 6), Z + 5, 139, 'obsidian', 'sculk') if False else None
        c.room(cx + s * 27 if s > 0 else cx - 33, Z, 133, cx + 33 if s > 0 else cx - 27, Z + 4, 139, 'obsidian', 'sculk')
        bx = cx + s * 27
        for z in range(133, 140):
            for k in range(5):
                c.set(bx, Z + k, z, 'iron_bars')
        c.who(cx + s * 30, Z, 136, 'warden', {'CustomName': json.dumps({'text': name}, ensure_ascii=False), 'NoAI': Byte(1), 'Invulnerable': Byte(0)})
    c.mark(128, D3 - 3, 136, {'Kind': 'fight', 'Begin': '封じられた王ヴァルゼルグが鎖を断ち切った……！', 'Say': '封じられた王は塵に還った。奥の間への道が開いた', 'Room': [111, Z, 119, 145, 30, 153],
           'Doors': [126, Z, 111, 130, Z + 5, 112, 126, Z, 163, 130, Z + 4, 164], 'Spots': [128, Z, 136, 122, Z, 130, 134, Z, 130, 122, Z, 142, 134, Z, 142],
           'Waves': L(9, [L(10, [foe('wither_skeleton', 5, '王の影', arms(item('stone_sword', 1, {'sharpness': 5}), hp=140, **suit('iron', 3)))]),
                          L(10, [foe('blaze', 4), foe('wither_skeleton', 3, '王の影騎士', arms(item('diamond_sword', 1, {'sharpness': 5}), item('shield'), hp=220, **suit('diamond', 3)))]),
                          L(10, [foe('wither_skeleton', 1, '封じられた王ヴァルゼルグ', {**arms(item('netherite_axe', 1, {'sharpness': 5, 'fire_aspect': 2, 'knockback': 2}), **suit('netherite', 4)),
                                 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(1024)}, {'id': 'minecraft:generic.scale', 'base': Double(1.9)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(1)},
                                                      {'id': 'minecraft:generic.attack_damage', 'base': Double(16)}, {'id': 'minecraft:generic.armor_toughness', 'base': Double(12)}])}), foe('blaze', 2)])])})
    # his hoard, and the way straight up into the town
    c.room(121, Z, 165, 135, Z + 6, 174, 'polished_blackstone_bricks', lambda x, y, z: 'gilded_blackstone' if (x + z) % 4 == 0 else 'polished_blackstone')
    c.room(126, Z, 162, 130, Z + 4, 164, 'polished_blackstone_bricks', tiles)
    for z in (163, 164):
        for x in range(126, 131):
            for k in range(5):
                c.set(x, Z + k, z, 'iron_bars')
    for x, z, f, t in ((121, 168, 'east', 'fort_hidden'), (121, 170, 'east', 'royal_treasury'), (135, 168, 'west', 'fort_hidden'), (135, 170, 'west', 'royal_treasury'), (123, 174, 'north', 'fort_hidden'), (133, 174, 'north', 'forbidden_vault')):
        c.chest(x, Z, z, f, t)
    vault(c, 125, Z, 174, 'north', 'royal_treasury'); vault(c, 131, Z, 174, 'north', 'fort_hidden')
    for x, z in ((122, 166), (134, 166), (122, 173), (134, 173)):
        c.put(x, Z, z, 'gold_block'); c.put(x, Z + 1, z, 'lantern[hanging=false]')
    for y in range(Z - 1, G + 2):
        for a in range(-1, 2):
            for b in range(-1, 2):
                if y > Z + 2 or (a, b) == (0, 0) or y < Z:
                    c.set(128 + a, y, 172 + b, 'polished_deepslate' if y < G else 'smooth_quartz')
        c.set(128, y, 172, 'soul_sand' if y == Z - 1 else 'bubble_column[drag=false]' if y < G + 1 else 'water')
    c.set(127, Z + 1, 172, 'polished_deepslate'); c.set(129, Z + 1, 172, 'polished_deepslate')
    for y in (Z, Z + 1):
        for a, b, w in ((-1, 0, 'x'), (1, 0, 'x'), (0, -1, 'z'), (0, 1, 'z')):
            c.set(128 + a, y, 172 + b, 'polished_deepslate' if b != -1 else 'spruce_door[facing=north,half=%s,hinge=left,open=false]' % ('lower' if y == Z else 'upper'))
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            c.set(128 + a, y, 172 + b, 'polished_deepslate')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if (a, b) != (0, 0):
                c.set(128 + a, Z + 2, 172 + b, 'polished_deepslate')
    for x, y, z in ((106, A, 93), (72, A, 88), (100, A, 47), (150, B, 85), (106, B, 48), (80, B, 90), (122, B, 58), (134, Z, 100), (203, B, 96), (154, A, 78)):
        breach(c, x, y, z)
    weather(c)
    return LEV1, LEV2, LEV3


# ================================================================================================ the city
WALL = G + 20                    # the floor of the walk on the walls: twenty over the street
STYLES = [                       # walls, lower stones, roof, frame, planks, wood
    ('white_terracotta', ('stone_bricks', 'cobblestone', 'andesite', 'mossy_cobblestone'), 'dark_oak', 'dark_oak_log', 'spruce_planks', 'spruce'),
    ('calcite', ('andesite', 'stone_bricks', 'polished_andesite', 'cobblestone'), 'deepslate_tile', 'spruce_log', 'oak_planks', 'oak'),
    ('bricks', ('stone_bricks', 'cracked_stone_bricks', 'bricks', 'stone_bricks'), 'spruce', 'stripped_dark_oak_log', 'dark_oak_planks', 'dark_oak'),
    ('smooth_sandstone', ('cobblestone', 'stone', 'mossy_cobblestone', 'cobblestone'), 'brick', 'oak_log', 'oak_planks', 'oak'),
    ('mud_bricks', ('packed_mud', 'mud_bricks', 'cobblestone', 'mud_bricks'), 'dark_oak', 'spruce_log', 'spruce_planks', 'spruce'),
    ('birch_planks', ('stone_bricks', 'andesite', 'cobblestone', 'stone_bricks'), 'deepslate_tile', 'dark_oak_log', 'birch_planks', 'birch'),
]
JOBS = ['farmer'] * 34 + ['librarian'] * 30 + ['cleric'] * 26 + ['cartographer'] * 26 + ['armorer'] * 26 + ['toolsmith'] * 26 + ['fletcher'] * 26 + ['shepherd'] * 26
WORK = {'farmer': 'composter', 'librarian': 'lectern[facing=south]', 'cleric': 'brewing_stand', 'cartographer': 'cartography_table', 'armorer': 'blast_furnace[facing=south]',
        'toolsmith': 'smithing_table', 'fletcher': 'fletching_table', 'shepherd': 'loom[facing=south]'}


class Town:
    def __init__(self, c):
        self.c = c
        self.jobs = list(JOBS)
        c.r.shuffle(self.jobs)
        self.homes = 0

    def folk(self, x, y, z, job):
        self.c.who(x, y, z, 'villager', {'Xp': Int(1), 'VillagerData': {'type': 'minecraft:plains', 'profession': 'minecraft:none', 'level': Int(1)},
                   'NeoForgeData': {'OrorSettlement': 'kingdom', 'RoyalDeferredProfession': 'minecraft:' + job, 'RoyalDeferredLevel': Int(1 if job == 'cartographer' else 3)}})

    def house(self, x0, z0, w, d, side, storeys, style=None, sign=None):
        """A town house on its lot, its door on the street's side; beds, a trade, those who live there."""
        c = self.c
        st = STYLES[c.r.randrange(len(STYLES)) if style is None else style]
        keep = c.stones, c.base, c.roofs, c.log, c.plank, c.wood, c.pane, c.fence, c.stair, c.trim
        c.stones, c.base, c.roofs, c.log, c.plank, c.wood = st[1], (st[1][1], st[1][0], st[1][3]), st[2], st[3], st[4], st[5]
        c.pane, c.fence = 'glass_pane', st[5] + '_fence'
        c.trim = 'polished_andesite'
        x1, z1 = x0 + w - 1, z0 + d - 1
        ridge = ('x' if w >= d else 'z') if c.r.random() < .75 else ('z' if side in ('north', 'south') else 'x')
        if (z1 - z0 if ridge == 'x' else x1 - x0) > 11:
            ridge = 'x' if ridge == 'z' else 'z'
        door = {'south': ((x0 + x1) // 2 - 1, z1), 'north': ((x0 + x1) // 2 - 1, z0), 'east': (x1, (z0 + z1) // 2 - 1), 'west': (x0, (z0 + z1) // 2 - 1)}[side]
        ch = (x0 + 1, z1 - 2) if side in ('north', 'east') else (x1 - 2, z1 - 2)
        F.hall(c, x0, z0, x1, z1, storeys, ridge, [(*door, side)], st[0], light=4, bay=4, chimney=ch if c.r.random() < .55 else None)
        dx, dz = VEC[side]
        for x, z in ([(x, z1 if side == 'south' else z0) for x in range(x0 + 1, x1)] if dz else [(x1 if side == 'east' else x0, z) for z in range(z0 + 1, z1)]):   # boxes of flowers under the windows
            if (c.get(x, S + 2, z) or '').startswith('iron_bars'):
                c.set(x, S + 2, z, c.pane)
                c.put(x + dx, S + 1, z + dz, 'flowering_azalea_leaves[persistent=true]'); c.put(x + dx, S, z + dz, 'spruce_trapdoor[facing=%s,half=top,open=false]' % side) if False else None
        if sign:
            c.set(door[0] + dx + (-1 if dz else 0), S + 3, door[1] + dz + (-1 if dx else 0), f'{sign}_wall_banner[facing={side}]', {'id': 'minecraft:banner'})
        # within: a trade below, beds above (or beside)
        n = 0
        job = self.jobs[-1] if self.jobs else 'farmer'
        for x in range(x1 - 1, x0, -1):
            for z in range(z0 + 1, z1):
                if n == 0 and c.get(x, S, z) is None and c.get(x, S - 1, z) and abs(x - door[0]) + abs(z - door[1]) > 3 and abs(x - x0 - 1) + abs(z - z0 - 1) > 2:
                    c.set(x, S, z, WORK[job]); n = 1
        spots = []
        for f in range(storeys):
            y = S + f * 5
            for z in range(z0 + 2, z1):
                for x in range(x0 + 1, x1, 2):
                    if (f or storeys == 1) and c.get(x, y, z) is None and c.get(x, y, z - 1) is None and c.get(x, y - 1, z) and c.get(x, y - 1, z - 1) and abs(x - door[0]) + abs(z - door[1]) > 2 \
                            and not (storeys > 1 and x <= x0 + 2) and len(spots) < 4 and (z - z0) % 3 == 2:
                        c.bed(x, y, z, c.r.choice(('red', 'blue', 'green', 'yellow', 'white', 'light_gray')), 'north'); spots.append((x, y, z))
        c.stones, c.base, c.roofs, c.log, c.plank, c.wood, c.pane, c.fence, c.stair, c.trim = keep
        here = 0
        for x in range(x0 + 2, x1 - 1):
            for z in range(z0 + 2, z1 - 1):
                if here < 4 and self.jobs and c.get(x, S, z) is None and c.get(x, S + 1, z) is None and (x + z * 2) % 3 == 0:
                    self.folk(x, S, z, self.jobs.pop()); here += 1
        self.homes += 1
        if self.homes % 1 == 0 and self.homes <= 56:
            for x, z in ((x1 - 1, z0 + 1), (x0 + 1, z1 - 1), (x1 - 1, z1 - 1), (x0 + 2, z0 + 1)):
                if c.get(x, S, z) is None:
                    c.chest(x, S, z, 'south', 'royal_house'); break

    def beside(self, x, z0, z1, way):
        """What stands in the columns next to a plot: (r115, the user: "なんか一部の建物重なってない？") a house's eaves end at its own wall where the next one stands against it."""
        return {(x + way * i, y, z): self.c.b.get((x + way * i, y, z)) for i in (0, 1) for z in range(z0 - 2, z1 + 3) for y in range(S, S + 32)}

    def row(self, x0, x1, z, side, depth=10, tall=(1, 2, 2, 3)):
        """Houses along a street that runs east and west, their fronts on it at z: wall to wall, or with an alley between that shows the sky between the eaves."""
        x, last = x0, None
        while x1 - x >= 7:
            w = min(self.c.r.choice((8, 9, 9, 10, 11, 12)), x1 - x)
            if x1 - (x + w) < 7 and x1 - (x + w) > 0:
                w = min(13, x1 - x) if x1 - x <= 13 else w
            d = depth - self.c.r.choice((0, 0, 1, 2))
            z0 = z if side == 'north' else z - d + 1; b = self.c.b
            if last == x:
                for i in (0, 1):                                      # the neighbour's eaves over this plot
                    for q in [(x + i, y, k) for k in range(z0, z0 + d) for y in range(S + 1, S + 32)]: b.pop(q, None)
                kept = self.beside(x - 1, z0, z0 + d, -1)
            self.house(x, z0, w, d, side, self.c.r.choice(tall))
            if last == x:
                for q, v in kept.items(): b.pop(q, None) if v is None else b.__setitem__(q, v)
            x += w; last = x; x += self.c.r.choice((0, 0, 3))


def ground_of(c):
    """The city's ground: grass inside the walls, its streets, the canal through it."""
    stoneway = ['stone_bricks'] * 3 + ['andesite'] * 2 + ['cobblestone'] * 2 + ['polished_andesite']
    lane = ['cobblestone'] * 3 + ['gravel'] * 2 + ['andesite'] + ['mossy_cobblestone']
    streets = [(119, 135, 137, 246, stoneway), (15, 174, 241, 181, stoneway), (62, 135, 67, 236, lane), (189, 135, 194, 236, lane), (17, 213, 239, 217, lane), (15, 119, 241, 125, stoneway), (15, 135, 241, 137, stoneway)]
    for x in range(8, 248):
        for z in range(8, 248):
            if (x, G, z) in c.b:
                continue
            c.set(x, G - 1, z, 'dirt'); s = 'grass_block' if c.r.random() < .96 else 'moss_block'
            for a, b, d, e, mix in streets:
                if a <= x <= d and b <= z <= e:
                    s = c.r.choice(mix)
            if math.hypot(x - 128, z - 160) <= 21:
                q = math.hypot(x - 128, z - 160)
                s = 'polished_andesite' if int(q) % 7 == 0 else 'smooth_stone' if abs(math.sin(4 * math.atan2(z - 160, x - 128))) < .12 else c.r.choice(stoneway)
            c.set(x, G, z, s)
    for x in range(15, 241):                                      # the canal
        for z in range(125, 136):
            if z in (125, 135):
                for y in range(47, G):
                    c.set(x, y, z, c.stone(x, y, z))
                c.set(x, G, z, 'polished_andesite')
                if x % 6 == 0 and not (112 <= x <= 144 or 60 <= x <= 69 or 187 <= x <= 196):
                    c.set(x, S, z, 'stone_brick_wall[up=true]'); c.set(x, S + 1, z, 'lantern[hanging=false]') if x % 12 == 0 else None
            else:
                c.set(x, 47, z, 'stone_bricks')
                for y in range(48, 51):
                    c.set(x, y, z, 'water')
                c.cut(x, 51, z, x, G, z)
        for z in range(124, 137):
            if (x, 46, z) in c.b and False:
                pass
    for x in (15, 240):
        for z in range(126, 135):
            c.box(x, 47, z, x, G, z)
    for x0, x1 in ((116, 140), (62, 67), (189, 194)):             # three bridges on low arches
        for x in range(x0, x1 + 1):
            for z in range(125, 136):
                c.set(x, G, z, 'smooth_stone' if x not in (x0, x1) else 'polished_andesite')
                if z in (126, 130, 134) or z in (127, 133):
                    c.set(x, 51, z, f'stone_brick_stairs[facing={"north" if z in (127,) else "south"},half=top]' if z in (127, 133) else c.stone(x, 51, z))
                    if z not in (127, 133):
                        for y in range(47, 51):
                            c.set(x, y, z, c.stone(x, y, z))
            for y in (51,):
                pass
        for x in (x0, x1):
            for z in range(125, 136):
                c.set(x, S, z, 'stone_brick_wall[up=true]' if z % 5 else 'chiseled_stone_bricks')
                if z % 5 == 0:
                    c.set(x, S + 1, z, 'lantern[hanging=false]')


def walls_of(c):
    """The city's wall, its towers, three gates; the guns are on the towers' open tops, over the parapets, no roof near them."""
    T = WALL
    c.curtain(14, 10, 241, 14, 5, T, 'north'); c.curtain(14, 241, 241, 245, 5, T, 'south')
    c.curtain(10, 14, 14, 241, 5, T, 'west'); c.curtain(241, 14, 245, 241, 5, T, 'east')
    for x, z, a, b in ((14, 14, 'east', 'south'), (241, 14, 'west', 'south'), (14, 241, 'east', 'north'), (241, 241, 'west', 'north')):
        c.round_tower(x, z, 9, G + 34, 2.0, None, doors2=[(a, T + 1), (b, T + 1)])
    for x in (72, 184):
        c.round_tower(x, 11, 8, G + 27, None, None, doors2=[('west', T + 1), ('east', T + 1)]); gun(c, x, G + 28, 11, 'bl_132', 'north', GUARD)
        c.round_tower(x, 244, 8, G + 27, None, None, doors2=[('west', T + 1), ('east', T + 1)]); gun(c, x, G + 28, 244, 'mk_42', 'south', GUARD)
    for x, w in ((11, 'west'), (244, 'east')):
        for z in (72, 224):
            c.round_tower(x, z, 8, G + 27, None, None, doors2=[('north', T + 1), ('south', T + 1)]); gun(c, x, G + 28, z, 'mle_1934', w, GUARD)
        # the gate at the end of the cross street
        for z in (169, 186):
            c.round_tower(x, z, 6, G + 29, 2.0, None, doors2=[('north', T + 1), ('south', T + 1)])
        c.box(x - 3, S, 174, x + 3, T + 3, 181); c.fill(x - 4 if x < 128 else x + 4, S + 12, 175, x - 4 if x < 128 else x + 4, S + 12, 180, 'tuff_bricks'); c.cut(x - 9, S, 175, x + 9, S + 5, 180); c.cut(x - 4, S + 6, 176, x + 4, S + 6, 179)
        for q in range(175, 181):
            c.set(x, S + 5, q, 'iron_bars'); c.set(x, S + 6, q, 'iron_bars') if 175 < q < 180 else None
        for q in range(173, 183):
            c.set(x + (3 if x > 128 else -3), T + 4, q, c.stone(x, 0, q)) if q % 3 else None; c.set(x + (-3 if x > 128 else 3), T + 4, q, c.stone(x, 0, q)) if q % 3 else None
        o = x + (4 if x > 128 else -4)
        c.flag(o, S + 9, 176, w); c.flag(o, S + 9, 179, w); c.torch(o, S + 3, 174, w); c.torch(o, S + 3, 181, w)
        c.fill(x - 6, G, 175, x + 6, G, 180, 'stone_bricks')
    # the great south gate
    for x in (113, 143):
        c.round_tower(x, 243, 9, G + 35, 2.2, None, doors2=[('north', S), ('west', T + 1), ('east', T + 1)])
    c.box(120, G - 1, 238, 136, G + 28, 248)
    c.cut(124, S, 236, 132, S + 8, 249); c.cut(126, S + 9, 236, 130, S + 9, 249)
    c.cut(121, T + 1, 240, 135, T + 4, 246); c.fill(121, T, 240, 135, T, 246, 'dark_oak_planks')
    c.cut(116, T + 1, 243, 122, T + 3, 244); c.cut(134, T + 1, 243, 140, T + 3, 244)
    c.fill(117, T, 243, 122, T, 244, 'dark_oak_planks'); c.fill(134, T, 243, 139, T, 244, 'dark_oak_planks')
    for x in range(124, 133):
        c.set(x, G, 249, 'stone_bricks') if (x, G, 249) in c.b else None
        for z in (240, 246):
            c.set(x, S + 8, z, 'iron_bars')
            if 126 <= x <= 130:
                c.set(x, S + 9, z, 'iron_bars')
        for z in range(236, 249):
            c.set(x, G, z, 'polished_andesite' if x in (124, 132) else 'stone_bricks')
    for x in range(119, 138):
        c.set(x, G + 29, 238, 'stone_brick_wall[up=true]')
    for x in (122, 134):
        hanging(c, x - 1, G + 25, 249, 3, 16, 'blue', 'light_gray'); c.torch(x, S + 2, 249, 'south')
    for x in range(125, 132, 2):
        F.murder(c, x, T - 1, 243, 'arrow'); c.cut(x, S + 8, 243, x, T - 2, 243)
    corbelled(c, [(x, 249) for x in range(119, 138)], G + 28, None, 2, 3, 3)
    gun(c, 124, G + 29, 243, 'tow', 'south', GUARD, 1); gun(c, 132, G + 29, 243, 'tow', 'south', GUARD, 1)
    statue(c, 128, 249, G + 13, 'south', 'polished_diorite')
    for x, w in ((103, 'west'), (153, 'east')):
        c.steps(x, 240, w, 'north', T)
    for z, w in ((100, 'north'), (150, 'south')):
        c.steps(15, z, w, 'east', T); c.steps(240, z, w, 'west', T)


def quarters(c):
    t = Town(c)
    y = S
    # ---- the square: a fountain, statues, stalls about its edge
    fountain(c, 128, 156, 6, y, 8)
    for a in range(8):
        x, z = round(128 + math.cos(a * math.pi / 4 + .39) * 15), round(158 + math.sin(a * math.pi / 4 + .39) * 15)
        if z < 172:
            lamp(c, x, z)
    for x, z, col in ((112, 150, 'red'), (111, 157, 'yellow'), (141, 150, 'blue'), (142, 157, 'green'), (113, 164, 'orange'), (140, 164, 'purple')):
        for a, b in ((0, 0), (3, 0), (0, 3), (3, 3)):
            c.fill(x + a, y, z + b, x + a, y + 2, z + b, 'oak_fence')
        for a in range(-1, 5):
            for b in range(-1, 5):
                c.set(x + a, y + 3 + (0 if a in (-1, 4) or b in (-1, 4) else 1), z + b, f'{col}_wool' if (a + b) % 2 else 'white_wool')
        for a in range(1, 3):
            c.set(x + a, y, z, 'barrel[facing=up]'); c.set(x + a, y, z + 3, c.r.choice(('hay_block[axis=y]', 'melon', 'pumpkin', 'barrel[facing=up]')))
    for x in range(126, 131):                                     # the well house over the way up out of the deep
        for z in range(170, 175):
            if max(abs(x - 128), abs(z - 172)) == 2:
                c.set(x, y, z, 'smooth_quartz' if (x + z) % 2 else 'quartz_bricks')
                c.set(x, y + 1, z, 'smooth_quartz_slab[type=bottom]') if (x, z) != (128, 174) else c.cut(x, y, z, x, y + 1, z)
    c.set(128, y, 172, 'water') if False else None
    for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        c.fill(128 + a, y + 1, 172 + b, 128 + a, y + 5, 172 + b, 'quartz_pillar[axis=y]')
    hip(c, 126, 170, 130, 174, y + 6, 1.4, 1)
    # ---- the avenue: trees and lamps
    for z in range(184, 236, 9):
        for x in (121, 135):
            tree(c, x, z, y, 5, 'oak') if (z // 9) % 2 else lamp(c, x, z)
    for x in range(24, 112, 14):
        lamp(c, x, 121); lamp(c, 255 - x, 121); lamp(c, x, 182); lamp(c, 255 - x, 182)
    # ---- houses
    t.row(70, 104, 139, 'north'); t.row(96, 106, 172, 'south', 9)
    t.row(151, 187, 139, 'north'); t.row(150, 187, 172, 'south')
    for x0, x1 in ((69, 117), (139, 187), (22, 60), (196, 234)):    # (r115: the towers of the wall stood in the last houses)
        t.row(x0, x1, 184, 'north'); t.row(x0, x1, 211, 'south')
    for x0, x1 in ((24, 60), (70, 106), (150, 187), (196, 232)):
        t.row(x0, x1, 219, 'north', 11)
    # behind the houses: yards, trees, wells
    for x0, x1 in ((72, 114), (142, 184), (22, 58), (200, 236)):
        for x in range(x0, x1, 9):
            k = c.r.random()
            z = 197 + c.r.randint(-1, 1)
            if c.get(x, y, z) is None and c.get(x, G, z) == 'grass_block':
                if k < .45:
                    tree(c, x, z, y, 4, c.r.choice(('oak', 'cherry', 'birch')))
                elif k < .7:
                    hedge(c, x - 2, z - 2, x + 2, z + 2, y); c.put(x, y, z, 'composter')
                else:
                    F.balls(c, x, z, 'hay_block[axis=y]')
    # ---- the watch over the forbidden vault: a strong little house on its ladder
    f = c.base
    F.hall(c, 80, 158, 92, 170, 1, 'z', [(87, 170, 'south')], None, light=4)
    c.cut(83, G, 164, 86, G, 166) if False else None
    for x, z in frame(83, 163, 87, 167):
        for k in range(3):
            c.set(x, y + k, z, 'iron_bars' if (x, z) not in ((83, 163), (87, 163), (83, 167), (87, 167)) else 'polished_blackstone_bricks')
    c.set(87, y, 165, 'iron_door[facing=west,half=lower,hinge=left,open=false,powered=false]'); c.set(87, y + 1, 165, 'iron_door[facing=west,half=upper,hinge=left,open=false,powered=false]')
    c.set(87, y, 166, 'polished_blackstone_bricks'); c.set(87, y + 1, 166, 'polished_blackstone_bricks'); c.set(88, y + 1, 166, 'lever[face=wall,facing=east,powered=false]')
    # ---- the barracks (west, by the canal): two halls, the armoury, the drill yard, engines; no gun among the houses or fields
    for x in range(18, 60):
        for z in range(139, 172):
            c.set(x, G, z, c.r.choice(('coarse_dirt', 'gravel', 'packed_mud', 'cobblestone')))
    F.hall(c, 19, 140, 30, 170, 2, 'z', [(30, 146, 'east'), (30, 162, 'east')], 'white_terracotta', chimney=(20, 155))
    for yy in (y, y + 5):
        for z in range(143, 169, 4):
            for x in (21, 27):
                if c.get(x, yy, z) is None and c.get(x, yy, z - 1) is None and c.get(x, yy - 1, z):
                    c.bed(x, yy, z, 'blue', 'north')
    F.hall(c, 48, 140, 59, 152, 1, 'z', [(48, 145, 'west')], None, light=4, chimney=(57, 149))
    c.chest(57, y, 142, 'west', 'fort_armory'); c.chest(57, y, 144, 'west', 'royal_armory'); c.chest(57, y, 146, 'west', 'royal_armory'); c.set(50, y, 142, 'smithing_table'); c.set(52, y, 142, 'anvil[facing=east]'); c.set(54, y, 142, 'grindstone[face=floor,facing=south]')
    for x, z in frame(34, 142, 45, 156):
        if not 38 <= x <= 41:
            c.put(x, y, z, 'spruce_fence')
    for z in (145, 149, 153):
        F.dummy(c, 36, z, 'east'); c.set(44, y, z, 'hay_block[axis=x]'); c.set(44, y + 1, z, 'target')
    F.trebuchet(c, 38, 164, 'south'); F.trebuchet(c, 46, 164, 'south'); F.balls(c, 51, 160, 'polished_andesite'); brazier(c, 33, 158); brazier(c, 58, 157)
    # ---- the academy of the mages (east, by the canal)
    c.roof = 'purpur_block'; c.roof2 = 'purpur_pillar[axis=y]'
    c.round_tower(228, 154, 9, G + 30, 2.1, 'west', floors=7)
    c.roof, c.roof2 = 'deepslate_tiles', 'cracked_deepslate_tiles'
    F.hall(c, 198, 141, 214, 152, 2, 'x', [(205, 152, 'south')], 'purple_terracotta', chimney=None)
    F.hall(c, 198, 160, 214, 171, 2, 'x', [(205, 160, 'north')], 'purple_terracotta', chimney=None)
    for z0 in (142, 161):
        for x in range(200, 213, 3):
            shelves(c, x, z0 + 5, x, z0 + 8, S + 5, 2)
        c.set(212, y, z0 + 2, 'enchanting_table'); c.set(200, y, z0 + 2, 'brewing_stand')
    for x in range(199, 214):
        for z in range(154, 159):
            c.set(x, G, z, 'purpur_block' if (x + z) % 4 == 0 else 'polished_andesite')
    fountain(c, 206, 156, 2, y, 4)
    for x, z in ((200, 156), (212, 156), (218, 142), (218, 168), (236, 142), (236, 168)):
        c.set(x, y, z, 'amethyst_block'); c.set(x, y + 1, z, 'purpur_pillar[axis=y]'); c.set(x, y + 2, z, 'soul_lantern[hanging=false]') if x < 215 else tree(c, x, z + 1, y, 6, 'cherry')
    # ---- the fields and the mill (east of the palace), whole: nothing stands in them
    for x in range(204, 238):
        for z in range(24, 114):
            if (z - 24) % 24 in (22, 23) or x in (204, 205, 220, 221, 237):
                c.set(x, G, z, 'dirt_path'); continue
            if (x - 204) % 8 == 5:
                c.set(x, G, z, 'water'); c.set(x, G - 1, z, 'clay')
            elif z < 90 or x < 220:
                c.set(x, G, z, 'farmland[moisture=7]')
                crop = ('wheat', 'carrots', 'potatoes', 'beetroots')[((x - 204) // 17 + (z - 24) // 24) % 4]
                c.set(x, y, z, f'{crop}[age={c.r.randint(1, 3) if crop == "beetroots" else c.r.randint(3, 7)}]')
    for x in range(222, 237):
        for z in range(92, 112):
            c.set(x, G, z, 'grass_block'); c.cut(x, y, z, x, y + 1, z)
    c.round_tower(229, 101, 6, G + 14, None, 'west', floors=7)
    c.spire(229, 101, 5, G + 17, 1.2)
    for k in range(-8, 9):                                        # its sails, on the side of the wind
        for a in (1, -1):
            c.set(229 + k, G + 13 + a * k, 109, 'spruce_fence'); c.set(229 + k + (1 if k * a > 0 else -1), G + 13 + a * k, 109, 'white_wool') if abs(k) > 1 else None
    c.fill(229, G + 13, 106, 229, G + 13, 109, 'spruce_log[axis=z]')
    # ---- the king's park (west of the palace): a pond, firs, the stables
    for x in range(20, 50):
        for z in range(52, 84):
            q = math.hypot((x - 34) / 1.2, z - 68) + math.sin(x * .6) * .8
            if q < 10:
                c.set(x, G, z, 'water'); c.set(x, G - 1, z, 'water' if q < 7 else 'sand'); c.set(x, G - 2, z, 'clay')
                if q < 9 and c.r.random() < .08:
                    c.set(x, y, z, 'lily_pad')
            elif q < 12:
                c.set(x, G, z, 'sand' if c.r.random() < .4 else 'grass_block')
    for i in range(34):
        x, z = c.r.randint(20, 52), c.r.randint(20, 114)
        if c.get(x, G, z) in ('grass_block', 'moss_block') and c.get(x, y, z) is None and not (84 < z < 106 and x > 24):
            fir(c, x, z, y, c.r.randint(7, 11)) if c.r.random() < .6 else tree(c, x, z, y, 5, 'birch')
    F.hall(c, 28, 90, 48, 101, 1, 'x', [(37, 101, 'south')], None, light=5)
    for x in range(30, 47, 4):
        c.fill(x, y, 91, x, y + 1, 94, 'oak_fence'); c.put(x + 2, y, 92, 'hay_block[axis=y]')
    for x, z in frame(26, 103, 50, 113):
        c.put(x, y, z, 'oak_fence') if not 36 <= x <= 39 or z != 103 else None
    for i in range(700):                                          # grass and flowers where nothing is
        x, z = c.r.randint(16, 240), c.r.randint(16, 240)
        if c.get(x, G, z) == 'grass_block' and c.get(x, y, z) is None:
            c.set(x, y, z, c.r.choice(('short_grass',) * 6 + ('dandelion', 'poppy', 'cornflower', 'oxeye_daisy')))
    # the boatman's hut over the stair to the drains
    F.hall(c, 163, 117, 172, 124, 1, 'x', [(163, 120, 'west')], None, light=3)
    for a in range(166, 173):
        for z in (120, 121, 122):
            if (a, G - 1, z) in c.b or a >= 168:
                pass
    print('  houses', t.homes, 'without a home', len(t.jobs))
    while t.jobs:                                                  # those at work or in the street
        x, z = c.r.choice(((c.r.randint(112, 144), c.r.randint(146, 172)), (c.r.randint(20, 236), c.r.randint(175, 180)), (c.r.randint(206, 236), c.r.randint(46, 47)), (c.r.randint(20, 236), c.r.randint(214, 216))))
        if c.get(x, S, z) is None and c.get(x, S + 1, z) is None and c.solid(x, G, z):
            t.folk(x, S, z, t.jobs.pop())


def backyards(c):
    """(r114, the user: "余白が多いし サイズが統一されすぎてるかな") Between the city's rows and along its wall lay grass. Now cottages and workshops stand there with their fronts to the nearest way, long lean-tos where it is narrow, a garden, a well, a stall,
    beds: the plans of the country's own towns (shops.py, rows.py, gardens.py, nooks.py), each cottage in colours of its own. A way stays open about every house and to every door."""
    import numpy as np
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot'))
    import dyes
    import nbtshot
    import quarter
    from scipy import ndimage
    D, r = os.path.join(HERE, '..', '..', 'neoforge1211patch', 'overlay', 'data', NS, 'structure', 'growth', 'folk'), random.Random(44)
    P = {}
    for nm in ('cot_1', 'cot_2', 'cot_3', 'shed_1', 'shed_2', 'shed_3', 'shed_4', 'shed_5', 'shed_6', 'nook_1', 'nook_2', 'nook_3', 'nook_4', 'nook_5', 'mini_2', 'mini_3', 'mini_4', 'home_1', 'shop_2', 'shop_3', 'shop_5') + tuple(f[:-4] for f in sorted(os.listdir(D)) if f.startswith('garden_')):
        t = nbtshot.rd(os.path.join(D, nm + '.nbt')); pal = [p['Name'].replace('minecraft:', '') + ('[' + ','.join('%s=%s' % v for v in sorted(p['Properties'].items())) + ']' if p.get('Properties') else '') for p in t['palette']]
        P[nm] = tuple(t['size']), [(*b['pos'], pal[b['state']], (b.get('nbt') or {}).get('id')) for b in t['blocks']]
    n = 256; free = np.zeros((n, n), bool); way = np.zeros((n, n), bool)
    for x in range(14, 242):
        for z in range(112, 243):
            g = c.get(x, G, z) or ''; low = [c.get(x, y, z) for y in range(S, S + 13)]
            soft = [s is None or s in ('short_grass', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', OPEN, 'air') for s in low]
            free[x, z] = g in ('grass_block', 'moss_block') and all(soft); way[x, z] = g not in ('grass_block', 'moss_block', 'water', '') and all(soft[:2])
    keep = np.zeros((n, n), bool)                                       # before a door, by a ladder or a stair: two paces
    for (x, y, z), (s, _n) in list(c.b.items()):
        if S <= y <= S + 1 and 112 < z < 244 and any(q in s for q in ('_door', 'ladder', 'lever', '_gate')): keep[max(0, x - 2):x + 3, max(0, z - 2):z + 3] = True
    for _p, b, _n in c.ents: keep[max(0, int(b[0]) - 1):int(b[0]) + 2, max(0, int(b[2]) - 1):int(b[2]) + 2] |= b[1] >= G and b[1] < S + 2
    free &= ~keep; near = ndimage.distance_transform_edt(~way); out = {}; hue = [0]

    def fit(w, d, gap):
        """Every place for so much ground with a pace round it, the snuggest first: against what stands, front to the nearest way."""
        s = np.zeros((n + 1, n + 1), int); s[1:, 1:] = np.cumsum(np.cumsum(free, 0), 1); W, Q = w + 2 * gap, d + 2 * gap; a = s[W:, Q:] - s[:-W, Q:] - s[W:, :-Q] + s[:-W, :-Q]; return [(x + gap, z + gap) for x, z in np.argwhere(a == W * Q)]

    def lay(nm, x, z, t):
        (w, _h, d), blocks = P[nm]; hue[0] += 1; m = dyes.pick('folk', hue[0]) if nm.startswith(('cot', 'home', 'shop', 'shed')) else None
        for a, y, b, s, be in blocks:
            if s == 'air' and y > 2 or y == 0 and s == 'air': continue
            if m: s = dyes.dye(s, m)
            p, q = ((a, b), (d - 1 - b, a), (w - 1 - a, d - 1 - b), (b, w - 1 - a))[t]; at = x + p, G + y, z + q; s = quarter.turned(s, t).replace('minecraft:', '')
            if s == 'air': c.b.pop(at, None); continue
            if be and 'chest' in be: c.set(*at, s, {'id': be, 'LootTable': f'{NS}:chests/royal_house', 'NeoForgeData': {'RoyalTreasury': Byte(0)}})
            elif be: c.set(*at, s, {'id': be})
            else: c.set(*at, s)
        W, Q = (w, d) if t % 2 == 0 else (d, w); free[x - 1:x + W + 1, z - 1:z + Q + 1] = False; k = nm.split('_')[0]; out[k] = out.get(k, 0) + 1

    G9 = [g for g in P if g.startswith('garden_')]; r.shuffle(G9)
    for names, gap, most in ((('home_1', 'shop_5', 'shop_3', 'shop_2'), 1, 8), (('cot_2', 'cot_1', 'cot_3'), 1, 34), (tuple(G9), 0, 6), (('shed_5', 'shed_1', 'shed_4'), 1, 12), (('shed_2', 'shed_3', 'shed_6'), 1, 14), (('nook_1', 'nook_4', 'nook_2', 'nook_3', 'nook_5'), 0, 26), (('mini_2', 'mini_4', 'mini_3'), 0, 40)):
        i = miss = 0
        while i < most and miss < len(names):
            nm = names[(i + miss) % len(names)]; (w, _h, d), _b = P[nm]; best = None
            for t in range(4):
                W, Q = (w, d) if t % 2 == 0 else (d, w)
                for x, z in fit(W, Q, gap):
                    f = ((x + W // 2, z + Q), (x - 1, z + Q // 2), (x + W // 2, z - 1), (x + W, z + Q // 2))[t]; v = near[f] * 1.5 + r.random() * 2 - 3 * sum(not free[e] for e in ((x - 2, z + Q // 2), (x + W + 1, z + Q // 2), (x + W // 2, z - 2), (x + W // 2, z + Q + 1)))
                    if best is None or v < best[0]: best = v, x, z, t
            if best is None: miss += 1; continue
            lay(nm, *best[1:]); i += 1; miss = 0
    for x, z in np.argwhere(free):                                      # what is left: a trodden path beside the houses, flowers on the rest
        x, z = int(x), int(z)
        if near[x, z] <= 1.5 and r.random() < .5: c.set(x, G, z, 'dirt_path'); c.b.pop((x, S, z), None)
        elif r.random() < .22: c.set(x, S, z, r.choice(('short_grass', 'fern', 'cornflower', 'oxeye_daisy', 'allium', 'red_tulip')) if c.get(x, S, z) is None else c.get(x, S, z))
    print('  backyards', out)


def garrison(c):
    """The same numbers as before: 28 bodyguards, 24 imperial guards, 68 guards, 6 generals, 6 sages, 10 archmages, 16 mages, 10 golems, the king."""
    A, y = D1 + 1, TR + 1
    want = {
        KING: [(128, TR + 4, 51)],
        BODY: [(124, TR + 4, 52), (132, TR + 4, 52), (122, y, 62), (134, y, 62), (122, y, 70), (134, y, 70), (124, TR + 10, 30), (132, TR + 10, 34), (125, TR + 28, 34), (131, TR + 28, 34), (125, TR + 19, 35), (131, TR + 19, 28),
               (117, A, 54), (120, A, 54), (136, A, 54), (139, A, 54), (128, A, 56), (127, A, 51), (90, y + 7, 73), (98, y + 7, 73), (158, y + 7, 73), (166, y + 7, 73), (105, y, 55), (128, y, 28), (71, 29, 192), (77, 29, 196), (87, 29, 212), (99, 29, 212)],
        IMP: [(122, y, 78), (134, y, 78), (122, y, 86), (134, y, 86), (122, y, 94), (134, y, 94), (123, y, 106), (133, y, 106), (71, y, 88), (185, y, 88), (71, y, 58), (185, y, 58), (90, y, 74), (98, y, 74), (78, y, 44), (178, y, 30), (118, A, 60), (135, A, 60),
              (71, 29, 186), (105, 29, 186), (71, 29, 206), (105, 29, 206), (88, 29, 180), (88, 29, 188)],
        GEN: [(121, y, 60), (135, y, 60), (128, TR + 10, 36), (40, S, 160), (88, S, 160), (128, WALL + 1, 243)],
        SAGE: [(126, TR + 4, 55), (130, TR + 4, 55), (178, y, 41), (150, y + 7, 73), (128, TR + 37, 34), (174, y, 32)],
        ARCH: [(118, y, 66), (138, y, 66), (182, y, 40), (128, TR + 19, 28), (207, S, 153), (228, S, 154), (204, S, 146), (208, S, 146), (88, 29, 200), (92, 29, 200)],
        MAGE: [(200, S, 154), (212, S, 154), (203, S, 158), (209, S, 158), (202, S, 146), (210, S, 146), (202, S, 166), (210, S, 166), (230, G + 9, 156), (226, G + 16, 156), (230, G + 23, 156), (217, S, 162), (217, S, 146), (76, y, 40), (80, y, 40), (170, y + 7, 72)],
        'iron_golem': [(118, S, 146), (138, S, 146), (128, S, 190), (128, S, 220), (40, S, 178), (216, S, 178), (60, S, 122), (196, S, 122), (64, S, 200), (192, S, 200)],
        GUARD: [(124, S, 232), (132, S, 232), (124, S, 184), (132, S, 184), (114, S, 136), (142, S, 136), (111, S, 122), (145, S, 122), (20, S, 176), (20, S, 179), (235, S, 176), (235, S, 179), (64, S, 122), (191, S, 122), (64, S, 138), (191, S, 138),
                (84, S, 157), (90, S, 157), (32, S, 148), (32, S, 160), (47, S, 148), (40, S, 150), (24, S, 150), (24, S, 164), (70, S, 121), (100, S, 121), (156, S, 121), (180, S, 121), (120, y, 110), (136, y, 110), (90, y, 116), (166, y, 116), (62, y, 60), (194, y, 60)]
               + [(x, WALL + 1, 12) for x in (36, 54, 100, 128, 156, 202, 220)] + [(x, WALL + 1, 243) for x in (36, 54, 92, 164, 202, 220)] + [(12, WALL + 1, z) for z in (40, 100, 130, 205)] + [(243, WALL + 1, z) for z in (40, 100, 130, 205)] + [(88, 29, 172), (96, 29, 172)],
    }
    guns = c.guns
    n = {}
    for kind, spots in want.items():
        b = len(c.ents)
        for p in spots:
            c.who(*p, kind)
        n[kind.split(':')[-1]] = len(c.ents) - b
    print('  guns', guns, n)


def finery(c):
    """(r114, the user: "既存の王国も含めて作り直していってね") The palace in the kit's hands: walls of one white stone with dressed courses, blue-green spires with open lanterns, gables of stone before the great roofs, needles, bays hung out over the garden."""
    k = Y.adopt(c, 'kingdom', roof=lambda x, y, z: 'roof' if z < 125 and y > TR + 8 else 'roof' if y > G + 12 else None, floor=lambda x, z: TR if 56 <= x <= 200 and 20 <= z <= 122 else G,
                wall=('quartz_bricks smooth_quartz', dict(vary=.08, course=6)), trim=('polished_diorite', dict()), spire=('dark_prismarine warped_planks', dict(course=4)), purpur=('purpur_block', dict()), tuff=('tuff_bricks', dict()))
    for j in c.jobs:
        j(k)
    H = TR + 26
    for x, f in ((110, 'west'), (146, 'east')):                     # the great hall: gables of stone over every other bay
        for z in (53, 67, 81):
            k.stonegable(x, H, z + 4, f, 2, 7)
    for m in (0, 1):
        X = (lambda x: x) if not m else (lambda x: 256 - x)
        for x in (90, 100):                                          # the wings: a bay on the garden's side, a gable over it
            k.stonegable(X(x), TR + 23, 86, 'south', 2, 6)
        for x in (71,):
            k.oriel(X(x), TR + 9, 92, 'south', 2, 4, floors=2)
        o = 'west' if not m else 'east'
        for z in (68, 78):
            k.oriel(X(60), TR + 9, z, o, 1, 4, floors=2)
    n = Y.release(k, c)
    print('  finery', n)


def kingdom():
    c = City('kingdom', 256, 158, 256, 1132, ('stone_bricks', 'cracked_stone_bricks', 'andesite', 'mossy_stone_bricks'), ('cobblestone', 'stone_bricks', 'mossy_cobblestone'),
             'polished_andesite', 'dark_oak_planks', 'dark_oak_log', 'dark_oak', 'stone_brick_stairs', 'stone_brick_slab', 'stone_brick_wall', 'lantern', 'blue')
    c.roof, c.roof2, c.roofs = 'deepslate_tiles', 'cracked_deepslate_tiles', 'deepslate_tile'; c.kit = True
    c.pane, c.fence, c.stripped, c.weight, c.fire, c.gild, c.rail = 'light_blue_stained_glass_pane', 'dark_oak_fence', 'stripped_dark_oak_log', 'cobblestone', 'campfire', 'gold_block', 'stone_brick_wall[up=true]'
    kept = json.load(open(os.path.join(HERE, 'kingdom_vault.json')))
    for f in (terrace, great_hall, front_towers, kings_tower, wings, chapel, library, gardens, dungeon):
        f(c)
    ground_of(c)
    walls_of(c)
    c.roofs = 'dark_oak'
    quarters(c)
    finery(c)
    # the forbidden vault as it was, block for block, in its own rock
    for x in range(65, 112):
        for z in range(169, 216):
            for y in range(29, 46):
                c.set(x, y, z, OPEN)
    c.room(85, 29, 164, 91, 32, 167, 'reinforced_deepslate', 'polished_blackstone_bricks'); c.cut(85, 29, 168, 91, 32, 168)
    c.set(88, 32, 165, 'soul_lantern[hanging=true]')
    for b in kept['blocks']:
        x, y, z, s = b[:4]
        if y >= 47 and not s.startswith('ladder') and s != 'reinforced_deepslate' or y > G and not s.startswith('ladder'):
            continue
        if y == 28 and False:
            continue
        nbt = None
        if len(b) > 4:
            nbt = dict(b[4]); d = dict(nbt.get('NeoForgeData', {}))
            if 'ForbiddenCenterOffset' in d:
                d['ForbiddenCenterOffset'] = IntArray(d['ForbiddenCenterOffset'])
            for k in ('ForbiddenVaultMarker', 'ForbiddenLayout', 'RoyalTreasury', 'ForbiddenVault'):
                if k in d:
                    d[k] = Byte(d[k])
            nbt['NeoForgeData'] = d
            for k in ('auto', 'powered'):
                if k in nbt:
                    nbt[k] = Byte(nbt[k])
        c.set(x, y, z, s, nbt)
    # its hall furnished: rows of cases, a dais, the watchers' lamps; the watchers and the nine chests untouched
    held = {(b[0], b[2]) for b in kept['blocks'] if b[1] in (27, 28, 29) and (len(b) > 4 or 'observer' in b[3] or 'gold' in b[3])}
    for i, x in enumerate(range(70, 108, 9)):
        for z in range(173, 214, 10):
            if all(abs(x - a) + abs(z - b) > 3 for a, b in held):
                c.fill(x, 29, z, x + 1, 29, z, 'polished_blackstone_bricks'); c.set(x, 30, z, c.r.choice(('decorated_pot', 'dragon_head[rotation=0]', 'gilded_blackstone', 'crying_obsidian', 'amethyst_block')))
                c.set(x + 1, 30, z, 'red_candle[candles=3,lit=true]')
    for x in (66, 110):
        for z in range(172, 214, 6):
            c.fill(x, 29, z, x, 44, z, 'polished_blackstone_bricks') if (x, z) not in held else None
    garrison(c)
    backyards(c)
    n = c.finish()
    print(c.name, 'blocks', len(c.b), 'open columns', n, 'gates', c.gates, 'guns', c.guns, 'people', len(c.ents), 'chests', sum('LootTable' in (q or {}) for _, q in c.b.values()),
          'beds', sum('part=foot' in s for s, _ in c.b.values()))
    return c


def nobones(c):
    """(r114, the user: "いや龍とかはいらんから") No skulls, no bones, no heads of dragons: candles in the niches, courses of dripstone where the bones lay."""
    for p, (s, nbt) in list(c.b.items()):
        n = (s or '').split('[')[0]
        if n in ('skeleton_wall_skull', 'wither_skeleton_wall_skull'): m = re.search(r'facing=(\w+)', s); c.b[p] = ('polished_blackstone_button[face=wall,facing=%s,powered=false]' % (m[1] if m else 'south'), None)       # (a stud in the wall: nothing one runs against)
        elif n in ('skeleton_skull', 'wither_skeleton_skull', 'dragon_head'):
            u = (c.b.get((p[0], p[1] - 1, p[2])) or ('',))[0] or ''; c.b[p] = ('candle[candles=%d,lit=true,waterlogged=false]' % (1 + (p[0] + p[2]) % 3), None) if u and not any(q in u for q in ('fence', 'wall', 'stairs', 'slab', 'air')) else ('lantern[hanging=false]', None)
        elif n == 'bone_block': c.b[p] = ('dripstone_block' if (p[0] + p[1] * 3 + p[2]) % 4 else 'packed_mud', None)


def save(c, out):
    """The four pieces."""
    nobones(c)
    for i in (0, 1):
        for j in (0, 1):
            p = F.Fort(f'kingdom_{i}_{j}', 128, 158, 128, 1, c.stones, c.base, c.trim, c.plank, c.log, c.wood, c.stair, c.slab, c.wallb, c.lamp, c.ban)
            p.b = {(x - 128 * i, y, z - 128 * j): v for (x, y, z), v in c.b.items() if x // 128 == i and z // 128 == j}
            p.ents = [((a - 128 * i, b, d - 128 * j), (int(a) - 128 * i, int(b), int(d) - 128 * j), n) for (a, b, d), _, n in c.ents if int(a) // 128 == i and int(d) // 128 == j]
            print(p.name, p.save(os.path.join(out, 'data', NS, 'structure', 'royal036', p.name + '.nbt')))


if __name__ == '__main__':
    save(kingdom(), sys.argv[1])
