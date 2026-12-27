"""(r113, the user: "都のデザインや建物の場所も見直して") The town of the capital, anew: it was four hundred cottages of one size on
a checkerboard, lawns with nothing on them along the walls, no square, no church, nothing to find one's way by.

    python3 -I tools/mc/towngen.py <out dir> <cathedral.json>      writes town.npz (blocks) and town.json (who lives where, stock, lamps)
    then tools/citadel/town.py puts it in the capital's template.

The plan is a residence city's: four avenues to the four gates, a promenade round the castle's moat, a boulevard half way out,
diagonals to a round place in each corner; and each quarter its own work and look.
  south, before the palace: the Place Royale, arcades and slate roofs of one height round a square; town houses with gardens
  west: the cathedral and its close, the hospital's cloister
  north: the academy with its library and observatory; the arena
  east: the covered market; the guilds' hall with its belfry
  corners: old town (north west), the barracks and their parade ground (north east), the canals (south east), the park with
  its lake and the glass house (south west)
Round them blocks of houses, fronts on the street, gardens within. The capital's own coordinates; the ground is 64.
"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fortgen as F  # noqa: E402
import kingdomgen as K  # noqa: E402
import capitalgen as P  # noqa: E402
import royalty as Y  # noqa: E402
from fortgen import VEC, RIGHT, frame, hanging  # noqa: E402
from structgen import OPP, Int  # noqa: E402

G, S = 64, 65
F.G, F.S = G, S
K.G, K.S, K.TR = G, S, G
LIM, IN = 281, 138                      # the town: out to LIM, in to the moat's edge
GOLD = 'gold_block'
Y0, Y1 = 58, 191


class Grid:
    """The canvas' blocks in an array (a dictionary of three million took the memory of the machine)."""
    def __init__(self):
        n = 2 * LIM + 1
        self.a = np.zeros((n, Y1 - Y0 + 1, n), np.uint16)
        self.names, self.ids, self.n = [None], {}, {}

    def at(self, p):
        return p[0] + LIM, p[1] - Y0, p[2] + LIM

    def ok(self, p):
        return -LIM <= p[0] <= LIM and Y0 <= p[1] <= Y1 and -LIM <= p[2] <= LIM

    def __contains__(self, p):
        return self.ok(p) and self.a[self.at(p)] != 0

    def __getitem__(self, p):
        v = self.a[self.at(p)] if self.ok(p) else 0
        if not v:
            raise KeyError(p)
        return self.names[v], self.n.get(p)

    def get(self, p, d=None):
        if not self.ok(p):
            return d
        v = self.a[self.at(p)]
        return (self.names[v], self.n.get(p)) if v else d

    def __setitem__(self, p, v):
        if not self.ok(p):
            return
        s, nbt = v
        i = self.ids.get(s)
        if i is None:
            i = self.ids[s] = len(self.names); self.names.append(s)
        self.a[self.at(p)] = i
        if nbt:
            self.n[p] = nbt
        else:
            self.n.pop(p, None)

    def back(self, q):
        return int(q[0]) - LIM, int(q[1]) + Y0, int(q[2]) - LIM

    def pop(self, p, d=None):
        if self.ok(p):
            self.a[self.at(p)] = 0; self.n.pop(p, None)


# places that stay as they are: the helicopters' pads and the guns against what flies, with their stations and stores
KEEP = [(-281, -255, -252, -211), (212, -281, 252, -253), (212, 263, 252, 281), (-281, 212, -253, 252), (-21, -254, -10, -236), (10, 236, 22, 254), (-251, -8, -232, 12), (232, -8, 251, 12)]


class Hung:
    """What capitalgen's helpers want hung on a building by the kit: here at once."""
    def __init__(self, c):
        self.c = c

    def append(self, f):
        Y.hang(self.c, f)


class Town(K.City):
    def __init__(self):
        super().__init__('town', 9, 192, 9, 1789, ('stone_bricks', 'andesite', 'stone_bricks', 'cracked_stone_bricks'), ('stone_bricks', 'cobblestone', 'andesite'), 'polished_andesite', 'spruce_planks', 'dark_oak_log', 'dark_oak',
                         'stone_brick_stairs', 'stone_brick_slab', 'stone_brick_wall', 'lantern', 'blue')
        self.b = Grid()
        self.gild, self.pane, self.fence, self.rail = GOLD, 'glass_pane', 'dark_oak_fence', 'stone_brick_wall[up=true]'
        self.roof = self.roof2 = 'deepslate_tiles'
        self.roofs = 'deepslate_tile'
        self.stock, self.posts, self.beds = [], [], 0
        self.jobs = Hung(self)
        self.taken = np.zeros((2 * LIM + 1, 2 * LIM + 1), bool); self.plots = self.taken.copy()
        for x0, z0, x1, z1 in KEEP:
            self.take(x0, z0, x1, z1)

    def ok(self, x, y, z):
        return -LIM <= x <= LIM and -LIM <= z <= LIM and Y0 <= y <= Y1 and max(abs(x), abs(z)) >= IN and not self.held(x, z)

    def held(self, x, z):
        return any(a <= x <= c and b <= z <= d for a, b, c, d in KEEP) or max(abs(x), abs(z)) < 142 and min(abs(x), abs(z)) <= 17

    def take(self, x0, z0, x1, z1):
        self.taken[x0 + LIM:x1 + LIM + 1, z0 + LIM:z1 + LIM + 1] = True

    def clear(self, x0, z0, x1, z1):
        return -LIM <= x0 and x1 <= LIM and -LIM <= z0 and z1 <= LIM and not self.taken[x0 + LIM:x1 + LIM + 1, z0 + LIM:z1 + LIM + 1].any()

    def pale(self, x, y, z):
        return 'quartz_bricks' if y < G + 3 or (y - G) % 6 == 0 else 'smooth_quartz'      # (r114) one stone, a course of another

    def chest(self, x, y, z, facing, table=None, trapped=False):
        self.keep('home', x, y, z, facing)

    def keep(self, theme, x, y, z, facing='south', kind='chest'):
        if self.ok(x, y, z) and self.get(x, y, z) is None:
            self.set(x, y, z, f'chest[facing={facing},type=single]' if kind == 'chest' else 'barrel[facing=up,open=false]')
            self.stock.append((theme, x, y, z))

    def who(self, x, y, z, kind, extra=None):
        self.posts.append((x, y, z))

    def ground(self, x, z, s):
        if self.ok(x, G, z):
            self.b[(x, G, z)] = (s, None)


TRADES = ('farmer', 'librarian', 'toolsmith', 'mason', 'cartographer', 'shepherd', 'fisherman', 'fletcher', 'cleric', 'leatherworker', 'weaponsmith', 'butcher', 'armorer')
K.WORK.update({'mason': 'stonecutter[facing=south]', 'fisherman': 'barrel[facing=up,open=false]', 'leatherworker': 'cauldron', 'weaponsmith': 'grindstone[face=floor,facing=south]', 'butcher': 'smoker[facing=south,lit=false]'})
OLD = [  # walls, lower stones, roof, frame, planks, wood
    ('white_terracotta', ('cobblestone', 'stone_bricks', 'mossy_cobblestone', 'andesite'), 'dark_oak', 'dark_oak_log', 'spruce_planks', 'spruce'),
    ('mud_bricks', ('packed_mud', 'cobblestone', 'mud_bricks', 'cobblestone'), 'spruce', 'spruce_log', 'spruce_planks', 'spruce'),
    ('calcite', ('andesite', 'cobblestone', 'stone_bricks', 'cobblestone'), 'brick', 'stripped_dark_oak_log', 'dark_oak_planks', 'dark_oak')]
GUILD = [
    ('bricks', ('stone_bricks', 'polished_andesite', 'bricks', 'stone_bricks'), 'deepslate_tile', 'dark_oak_log', 'dark_oak_planks', 'dark_oak'),
    ('smooth_sandstone', ('cut_sandstone', 'smooth_sandstone', 'sandstone', 'cut_sandstone'), 'dark_prismarine', 'stripped_dark_oak_log', 'oak_planks', 'oak'),
    ('white_terracotta', ('stone_bricks', 'polished_andesite', 'stone_bricks', 'andesite'), 'brick', 'spruce_log', 'spruce_planks', 'spruce')]
CANAL = [
    ('orange_terracotta', ('bricks', 'stone_bricks', 'bricks', 'granite'), 'brick', 'stripped_spruce_log', 'birch_planks', 'birch'),
    ('pink_terracotta', ('stone_bricks', 'bricks', 'andesite', 'stone_bricks'), 'brick', 'stripped_oak_log', 'oak_planks', 'oak'),
    ('yellow_terracotta', ('stone_bricks', 'cobblestone', 'stone_bricks', 'andesite'), 'brick', 'stripped_spruce_log', 'spruce_planks', 'spruce'),
    ('light_blue_terracotta', ('stone_bricks', 'andesite', 'stone_bricks', 'polished_andesite'), 'deepslate_tile', 'stripped_oak_log', 'birch_planks', 'birch')]
FINE = [
    ('calcite', ('smooth_quartz', 'polished_diorite', 'smooth_quartz', 'polished_diorite'), 'deepslate_tile', 'polished_andesite', 'spruce_planks', 'dark_oak'),
    ('bricks', ('smooth_quartz', 'polished_diorite', 'bricks', 'smooth_quartz'), 'dark_prismarine', 'smooth_quartz', 'dark_oak_planks', 'dark_oak'),
    ('smooth_sandstone', ('polished_diorite', 'smooth_quartz', 'cut_sandstone', 'smooth_quartz'), 'deepslate_tile', 'cut_sandstone', 'oak_planks', 'oak')]
CRAFT = [
    ('packed_mud', ('cobblestone', 'cobbled_deepslate', 'stone_bricks', 'cobblestone'), 'spruce', 'dark_oak_log', 'spruce_planks', 'spruce'),
    ('terracotta', ('stone_bricks', 'cobblestone', 'bricks', 'andesite'), 'dark_oak', 'spruce_log', 'dark_oak_planks', 'dark_oak'),
    ('bricks', ('cobblestone', 'stone_bricks', 'cobbled_deepslate', 'bricks'), 'deepslate_tile', 'dark_oak_log', 'spruce_planks', 'spruce')]


PLASTER = {  # (the user: "色彩豊かにすべきところは豊かに") what else a house of that wall may be plastered in; the roofs stay one to a quarter
    'calcite': ('calcite', 'calcite', 'smooth_sandstone', 'white_terracotta', 'cherry_planks', 'light_blue_terracotta'),
    'white_terracotta': ('white_terracotta', 'yellow_terracotta', 'smooth_sandstone', 'pink_terracotta', 'calcite', 'light_blue_terracotta'),
    'smooth_sandstone': ('smooth_sandstone', 'yellow_terracotta', 'white_terracotta', 'cherry_planks', 'calcite'),
    'bricks': ('bricks', 'bricks', 'pink_terracotta', 'orange_terracotta', 'white_terracotta'),
    'packed_mud': ('packed_mud', 'terracotta', 'orange_terracotta', 'yellow_terracotta', 'white_terracotta'),
    'terracotta': ('terracotta', 'yellow_terracotta', 'pink_terracotta', 'smooth_sandstone'),
    'mud_bricks': ('mud_bricks', 'white_terracotta', 'yellow_terracotta')}
QUAY = ('orange_terracotta', 'pink_terracotta', 'yellow_terracotta', 'light_blue_terracotta', 'cherry_planks', 'smooth_sandstone', 'lime_terracotta', 'white_terracotta', 'magenta_terracotta')      # by the canals every house its own, as at Burano
SHUTTERS = ('warped', 'crimson', 'mangrove', 'birch', 'cherry', 'acacia', 'dark_oak', 'spruce')


class Homes(K.Town):
    """The kingdom's house builder set to this town: its lots, its trades, its people."""
    def __init__(self, c, seed):
        super().__init__(c)
        r = random.Random(seed)
        self.r, self.jobs, self.homes, self.count, self.spots = r, [], 0, 0, 0
        self.bag = list(TRADES)

    def folk(self, x, y, z, job):
        self.c.posts.append((x, y, z)); self.spots += 1

    main = 0

    def put(self, x0, z0, w, d, side, storeys, styles, row=None):
        """row: 'x' or 'z', the way the houses of its row stand wall to wall; to every other house an alley stays open between the eaves (r115)."""
        c = self.c; mx, mz = 0 if row == 'x' else 3, 0 if row == 'z' else 3
        if w < 7 or d < 7 or not c.clear(x0, z0, x0 + w - 1, z0 + d - 1) or c.plots[max(0, x0 - mx + LIM):x0 + w + mx + LIM, max(0, z0 - mz + LIM):z0 + d + mz + LIM].any():
            return False
        c.plots[x0 + LIM:x0 + w + LIM, z0 + LIM:z0 + d + LIM] = True
        mine = (slice(x0 + LIM, x0 + w + LIM), slice(z0 + LIM, z0 + d + LIM)); theirs = c.taken.copy(); self.over(c.b, mine)
        c.take(x0, z0, x0 + w - 1, z0 + d - 1); box = slice(max(0, x0 - 3 + LIM), x0 + w + 3 + LIM), slice(None), slice(max(0, z0 - 3 + LIM), z0 + d + 3 + LIM); was = c.b.a[box].copy()
        self.r.shuffle(self.bag)
        self.jobs = [self.bag[0]] * 4; self.homes = 0
        keep = K.STYLES[:]; K.STYLES[:] = styles
        i = self.main % len(styles) if self.r.random() < .7 else self.r.randrange(len(styles)); self.house(x0, z0, w, d, side, storeys, i)        # (r114) a quarter has a face of its own: seven houses in ten alike
        K.STYLES[:] = keep; self.within(c.b, box, was, theirs); self.dye(c.b, box, was, styles[i], styles is CANAL)
        self.count += 1
        n = 0                                                           # what a household keeps: a barrel or two more
        for y in ([S + 5, S] if storeys > 1 else [S]):
            for x, z in ((x0 + w - 2, z0 + d - 2), (x0 + 1, z0 + d - 2), (x0 + w - 2, z0 + 1), (x0 + 1, z0 + 1)):
                if n < 4 and c.get(x, y, z) is None and c.get(x, y + 1, z) is None and c.get(x, y - 1, z) and sum(1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if c.get(x + a, y, z + b) is None) >= 1 \
                        and not any('door' in (c.get(x + a, y, z + b) or '') or 'ladder' in (c.get(x + a, y, z + b) or '') + (c.get(x + a, y - 1, z + b) or '') for a in (-1, 0, 1) for b in (-1, 0, 1)):       # (nor on the ladder's head)
                    c.keep('home', x, y, z, 'south', 'barrel'); n += 1
        return True

    def over(self, b, mine):
        """(r115, the user: "なんか一部の建物重なってない？") Wall to wall they stand, and each had its eaves in the next one's roof. What a neighbour's eaves have put over this plot goes..."""
        a = b.a[mine[0], S - Y0 + 1:, mine[1]]; k = int((a > 0).sum()); a[:] = 0; self.cut = getattr(self, 'cut', 0) + k

    def within(self, b, box, was, theirs):
        """... and this one's eaves end where the next house's plot begins: a gable wall shows over the lower roof, as in any old street."""
        a = b.a[box]; t = theirs[box[0], box[2]][:, None, :] & (a != was); self.cut += int(t.sum()); a[t] = was[t]

    def dye(self, b, box, was, style, quay):
        """This house's own plaster and shutters: not those of the one before it."""
        r = random.Random(box[0].start * 7919 + box[2].start * 104729); a = b.a[box]; new = a != was; wall, wood = style[0], style[5]
        of = [q for q in (QUAY if quay or wall not in PLASTER else PLASTER[wall]) if q != getattr(self, 'last', None)]; to = self.last = r.choice(of); sh = r.choice([q for q in SHUTTERS if q != getattr(self, 'lastly', None)]); self.lastly = sh
        for i in np.unique(a[new]):
            n = b.names[i]
            if not n: continue
            t = to if n == wall else sh + n[len(wood):] if n.startswith(wood + '_trapdoor') else None
            if t and t != n:
                if t not in b.ids: b.ids[t] = len(b.names); b.names.append(t)
                a[new & (a == i)] = b.ids[t]

    def edge(self, a0, a1, at, side, depth, tall, styles, gap=.25):
        """Houses along a street from a0 to a1, their fronts at the line, side the way they look."""
        a = a0
        while a1 - a >= 6:
            w = min(self.r.choice((8, 9, 9, 10, 11, 12)), a1 - a + 1)
            if 0 < a1 - (a + w) + 1 < 7:
                w = min(13, a1 - a + 1)
            d = depth - self.r.choice((0, 0, 1))
            t = self.r.choice(tall)
            if side in ('north', 'south'):
                ok = self.put(a, at if side == 'north' else at - d + 1, w, d, side, t, styles, 'x')
            else:
                ok = self.put(at if side == 'west' else at - d + 1, a, d, w, side, t, styles, 'z')
            a += w + (3 if self.r.random() < gap else 0) if ok else 1


# ================================================================================================ the ground
def is_street(x, z):
    """What kind of way this is: 'avenue', 'boulevard', 'promenade', 'diagonal', 'lane', 'wall' or None."""
    a, b = max(abs(x), abs(z)), min(abs(x), abs(z))
    if b <= 9:
        return 'avenue'
    if a <= 147:
        return 'promenade'
    water = x > 148 and z > 148                        # among the canals the ways are water
    if abs(a - 212) <= 4 and b <= 212 and not (water and b > 200):
        return 'boulevard'
    if abs(abs(x) - abs(z)) <= 6 and a > 147 and not water:
        return 'diagonal'
    if a >= 271:
        return 'wall'
    return None


def paving(c):
    r = c.r
    for x in range(-LIM, LIM + 1):
        for z in range(-LIM, LIM + 1):
            a, b = max(abs(x), abs(z)), min(abs(x), abs(z))
            if a < IN or c.held(x, z):
                continue
            k = is_street(x, z)
            n = math.sin(x * .23 + math.sin(z * .19) * 1.5) + math.sin(z * .21 - x * .11 + 1)
            if k == 'avenue':
                s = 'smooth_quartz' if b == 9 else 'polished_andesite' if b in (0, 1) or b == 6 else 'stone_bricks' if (x + z) % 2 else 'andesite'
            elif k == 'promenade':
                s = 'smooth_quartz' if a in (138, 147) else 'polished_andesite' if (x + z) % 4 == 0 else 'smooth_stone'
            elif k == 'boulevard':
                q = abs(a - 212)
                s = 'polished_andesite' if q == 4 else 'grass_block' if q <= 1 and b % 12 not in (0, 1, 11) else 'stone_bricks' if n > 0 else 'andesite'
            elif k == 'diagonal':
                s = 'polished_andesite' if abs(abs(x) - abs(z)) == 6 else 'stone_bricks' if n > -.3 else 'andesite'
            elif k == 'wall':
                s = 'cobblestone' if a <= 276 and n > -.6 else 'andesite' if a <= 276 else 'grass_block'
            else:
                s = 'cobblestone' if n > .5 else 'stone_bricks' if n > -.8 else 'andesite'
            c.ground(x, z, s)
            c.b[(x, G - 1, z)] = ('dirt', None)


def lamps(c):
    """Lamps and trees along the ways, benches on the promenade."""
    def tree(x, z, h, kind):
        if c.ok(x, S, z) and all(c.get(x + a, y, z + b) is None for a in (-2, 0, 2) for b in (-2, 0, 2) for y in (S + 2, S + 4)):
            c.ground(x, z, 'rooted_dirt'); K.tree(c, x, z, S, h, kind)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.put(x + a, S, z + b, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(a, b)])
    def planter(x, z):                                           # (r114, the user: "木が多すぎじゃない？") where every second tree stood: flowers in a frame, nothing that hides the houses
        if c.ok(x, S, z) and c.get(x, S, z) is None:
            c.ground(x, z, 'rooted_dirt'); c.put(x, S, z, 'flowering_azalea' if (x + z) % 2 else 'azalea')
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.put(x + a, S, z + b, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(a, b)])
    def lamp(x, z):
        if c.ok(x, S, z) and all(c.get(x + a, y, z) is None for a in (-1, 0, 1) for y in (S, S + 2, S + 3, S + 4)):
            P.lampost(c, x, z, S)
    for s in (-1, 1):
        for t in (-1, 1):
            for q in range(146, 279, 7):                             # avenues
                f = tree if (q // 7) % 2 else None
                for x, z in ((t * 11, s * q), (s * q, t * 11)):
                    if f:
                        tree(x, z, 6, 'oak') if (q // 7) % 6 == 1 else planter(x, z)
                    else:
                        lamp(x, z)
            for q in range(24, 140, 9):                              # promenade by the moat
                for x, z in ((t * q, s * 145), (s * 145, t * q)):
                    ((tree(x, z, 5, 'cherry') if (q // 9) % 4 != 3 else planter(x, z)) if q % 2 else lamp(x, z))
                for x, z, w in ((t * q + 4, s * 145, 'north' if s > 0 else 'south'), (s * 145, t * q + 4, 'west' if s > 0 else 'east')):
                    for e in (0, 1):
                        p = (x + e, z) if w in ('north', 'south') else (x, z + e)
                        c.put(p[0], S, p[1], f'dark_oak_stairs[facing={OPP[w]},half=bottom]')
            for q in range(18, 200, 6):                              # boulevard's middle
                for x, z in ((t * q, s * 212), (s * 212, t * q)):
                    if c.get(x, G, z) == 'grass_block':
                        (tree(x, z, 6, 'birch') if (q // 6) % 8 == 1 else planter(x, z)) if (q // 6) % 2 else lamp(x, z)
            for q in range(24, 270, 12):                             # along the wall
                for x, z in ((t * q, s * 274), (s * 274, t * q)):
                    lamp(x, z)
            for q in range(154, 268, 13):                            # diagonals
                for e in (-7, 7):
                    lamp(t * q, s * (q + e))
    for x, z in ((a * 138, b) for a in (-1, 1) for b in range(-138, 139)):  # the moat's balustrade
        for p in ((x, z), (z, x)):
            if min(abs(p[0]), abs(p[1])) > 17:
                c.put(p[0], S, p[1], 'smooth_quartz' if p[0 if abs(p[1]) == 138 else 1] % 8 == 0 else 'diorite_wall[up=true]')
                if p[0 if abs(p[1]) == 138 else 1] % 24 == 0:
                    c.set(p[0], S + 1, p[1], 'lantern[hanging=false]')


def garden(c, x0, z0, x1, z1, kind=0):
    """The inside of a block: grass, a path, a tree or two, beds of greens, a well; washing on a line."""
    if x1 - x0 < 3 or z1 - z0 < 3:
        return
    r = c.r
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if c.taken[x + LIM, z + LIM] or c.get(x, S, z) or not c.ok(x, G, z):
                continue
            path = abs(x - mx) <= 1 or abs(z - mz) <= 1
            c.ground(x, z, 'gravel' if path and r.random() < .7 else 'coarse_dirt' if path else 'grass_block')
            if not path and r.random() < .13:
                c.put(x, S, z, r.choice(('short_grass', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'fern')))
    free = lambda a, b, d, e: a >= x0 and b >= z0 and d <= x1 and e <= z1 and not c.taken[a + LIM:d + LIM + 1, b + LIM:e + LIM + 1].any()
    if free(mx - 2, mz - 2, mx + 2, mz + 2):
        if kind % 2 == 0:
            for x, z in frame(mx - 1, mz - 1, mx + 1, mz + 1):       # a well
                c.set(x, S, z, 'cobblestone'); 
            c.b.pop((mx, S, mz), None); c.ground(mx, mz, 'water')
            for a in (-1, 1):
                c.set(mx + a, S + 1, mz, 'spruce_fence'); c.set(mx + a, S + 2, mz, 'spruce_fence')
            c.fill(mx - 1, S + 3, mz, mx + 1, S + 3, mz, 'spruce_slab[type=bottom]'); c.set(mx, S + 2, mz, 'lantern[hanging=true]')
        else:
            K.fountain(c, mx, mz, 2, G, 3)
    for a, b in ((x0 + 2, z0 + 2), (x1 - 2, z0 + 2), (x0 + 2, z1 - 2), (x1 - 2, z1 - 2)):
        if free(a - 2, b - 2, a + 2, b + 2):
            if r.random() < .22:
                c.b.pop((a, S, b), None); K.tree(c, a, b, S, r.choice((4, 5, 6)), r.choice(('oak', 'birch', 'cherry', 'oak')))
            else:
                for x in range(a - 1, a + 2):
                    for z in range(b - 1, b + 2):
                        c.ground(x, z, 'farmland[moisture=7]' if x != a else 'water'); c.b.pop((x, S, z), None)
                        if x != a:
                            c.set(x, S, z, r.choice(('wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]')))


def insula(c, h, x0, z0, x1, z1, styles, tall, depth=10, kind=0):
    """A block of the town: houses on its four fronts, a garden in the middle."""
    if x1 - x0 < 17 and z1 - z0 < 17:
        return
    h.main += 1
    if z1 - z0 >= 2 * depth + 2:
        h.edge(x0, x1, z0, 'north', depth, tall, styles); h.edge(x0, x1, z1, 'south', depth, tall, styles)
        if x1 - x0 >= 2 * depth + 4:
            h.edge(z0 + depth + 3, z1 - depth - 3, x0, 'west', depth, tall, styles); h.edge(z0 + depth + 3, z1 - depth - 3, x1, 'east', depth, tall, styles)
        garden(c, x0 + depth + 1, z0 + depth + 1, x1 - depth - 1, z1 - depth - 1, kind)
    else:
        h.edge(z0, z1, x0, 'west', depth, tall, styles); h.edge(z0, z1, x1, 'east', depth, tall, styles)
        garden(c, x0 + depth + 1, z0 + 1, x1 - depth - 1, z1 - 1, kind)


# ================================================================================================ the great places
def people(c, x0, z0, x1, z1, n, y=S):
    """Some who live or work here."""
    k = 0
    for _ in range(n * 30):
        x, z = c.r.randint(x0, x1), c.r.randint(z0, z1)
        if k < n and c.get(x, y, z) is None and c.get(x, y + 1, z) is None and F.Fort.solid(c, x, y - 1, z):
            c.posts.append((x, y, z)); k += 1


def beds(c, x0, z0, x1, z1, y, color, n):
    for z in range(z0 + 1, z1, 3):
        for x in range(x0, x1 + 1, 3):
            if n > 0 and c.get(x, y, z) is None and c.get(x, y, z - 1) is None and c.get(x, y - 1, z):
                c.bed(x, y, z, color, 'north'); n -= 1


def door(c, x, z, way, w=1, y=S, h=4):
    """A way through a two block wall, its lamp-lit frame."""
    dx, dz = VEC[way]
    ax, az = abs(dz), abs(dx)
    x0, z0, x1, z1 = x - ax * w - dx * 1, z - az * w - dz * 1, x + ax * w + dx, z + az * w + dz
    P.way(c, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), y, h, 'polished_andesite')


def range_(c, x0, z0, x1, z1, floors, fh, wall='brick', roof=7, sides='nsew', bay=6):
    c.take(x0 - 2, z0 - 2, x1 + 2, z1 + 2)
    P.pile(c, x0, z0, x1, z1, floors, fh, sides, wall, bay, G)
    if roof:
        P.mansard(c, x0, z0, x1, z1, G + floors * fh + 1, roof, bay, sides, chim=min(x1 - x0, z1 - z0) > 9)
    if floors > 1:                                                    # a stair at one end
        cx, cz = (x0 + 6, (z0 + z1) // 2) if x1 - x0 >= z1 - z0 else ((x0 + x1) // 2, z0 + 6)
        r = min(4.0, (min(x1 - x0, z1 - z0) - 4) / 2)
        K.spiral(c, cx, cz, 1.0, r, G, G + fh * (floors - 1), 2.4, .8, 'smooth_quartz'); c.fill(cx, S, cz, cx, G + fh * (floors - 1), cz, 'quartz_pillar[axis=y]')


def place_royale(c):
    """South: a square of one height, arcades below, brick and white stone, slate above; the founder on his horse in it."""
    x0, x1, z0, z1 = -58, 58, 150, 206
    for x in range(-44, 45):
        for z in range(z0, z1 + 1):
            q = math.hypot(x, z - 178)
            e = min(44 - abs(x), z - z0, z1 - z)
            c.ground(x, z, 'smooth_quartz' if e == 1 or abs(q - 16) < .7 else 'polished_andesite' if abs(x) <= 2 or abs(z - 178) <= 2 or abs(abs(x) - abs(z - 178)) <= 1 else 'smooth_stone' if (x // 3 + z // 3) % 2 else 'stone_bricks')
    c.take(-44, z0, 44, z1)
    for s in (-1, 1):
        a, b = sorted((s * 46, s * 58))
        range_(c, a, z0, b, z1, 3, 6, 'brick', 7, 'nsew')
        for k in range(z0 + 3, z1 - 2):                                 # the arcade cut under the side to the square
            pass
        for z in (160, 178, 196):
            door(c, s * 46, z, 'west' if s > 0 else 'east', 1); 
        door(c, s * 58, 178, 'east' if s > 0 else 'west', 1)
        for z, zz in ((z0, z0 + 12), (z1 - 12, z1)):
            p, q = sorted((s * 14, s * 44))
            range_(c, p, z, q, zz, 3, 6, 'brick', 7, 'nsew')
            door(c, s * 29, zz if z == z0 else z, 'south' if z == z0 else 'north', 1); door(c, s * 29, z if z == z0 else zz, 'north' if z == z0 else 'south', 1)
            people(c, p + 3, z + 3, q - 3, zz - 3, 7); beds(c, p + 14, z + 3, q - 3, zz - 3, S + 6, 'light_blue', 9); beds(c, p + 14, z + 3, q - 3, zz - 3, S + 12, 'white', 9)
            for x in range(p + 14, q - 3, 5):
                c.keep('home', x, S, z + 2, 'south'); c.keep('home', x, S + 6, zz - 2, 'north')
        people(c, a + 3, z0 + 3, b - 3, z1 - 3, 14); beds(c, a + 3, z0 + 14, b - 3, z1 - 3, S + 6, 'light_blue', 18); beds(c, a + 3, z0 + 14, b - 3, z1 - 3, S + 12, 'cyan', 14)
        for z in range(z0 + 14, z1 - 3, 6):
            c.keep('home', a + 2, S, z, 'east'); c.keep('home', b - 2, S + 6, z, 'west')
    # the founder, bronze, on a white plinth, chains about it
    c.fill(-3, S, 173, 3, S + 1, 183, 'smooth_quartz'); c.fill(-2, S + 2, 174, 2, S + 4, 182, 'calcite'); c.fill(-3, S + 5, 173, 3, S + 5, 183, 'smooth_quartz_slab[type=bottom]')
    m = 'waxed_cut_copper'
    for z in (175, 180):
        for x in (-1, 1):
            c.fill(x, S + 6, z, x, S + 8, z, m)
    c.fill(-1, S + 9, 174, 1, S + 11, 181, 'waxed_copper_block'); c.fill(0, S + 11, 182, 0, S + 14, 182, m); c.fill(0, S + 14, 183, 0, S + 14, 184, m); c.fill(0, S + 9, 173, 0, S + 10, 173, m)
    c.fill(0, S + 12, 177, 0, S + 15, 177, GOLD); c.set(0, S + 16, 177, 'waxed_copper_block'); c.set(1, S + 14, 177, m); c.set(1, S + 15, 178, m); c.fill(1, S + 15, 179, 1, S + 15, 181, 'chain[axis=z]')
    for x, z in frame(-7, 169, 7, 187):
        if (x + z) % 4 == 0:
            c.set(x, S, z, 'stone_brick_wall[up=true]')
    for x in (-26, 26):
        K.fountain(c, x, 178, 5, G, 6)
        for a, b in ((-9, -13), (9, -13), (-9, 13), (9, 13)):
            P.lampost(c, x + a, 178 + b, S)


def cathedral(c, blocks):
    """West: the cathedral, its front on a square off the avenue. (Built by citygen for the illagers in black; here in white.)"""
    # there x 64..128, z 19..94, the terrace at 35, the front to the south; here the front looks north to the avenue
    flip = {'north': 'south', 'south': 'north'}
    ox, front = -178, 38
    swap = {'polished_blackstone_bricks': 'smooth_quartz', 'cracked_polished_blackstone_bricks': 'smooth_quartz', 'deepslate_bricks': 'quartz_bricks', 'polished_deepslate': 'quartz_bricks', 'blackstone': 'quartz_bricks', 'polished_blackstone': 'polished_andesite', 'chiseled_polished_blackstone': 'chiseled_stone_bricks',
            'red_nether_bricks': 'polished_granite', 'gilded_blackstone': GOLD, 'red_stained_glass': 'blue_stained_glass', 'red_stained_glass_pane': 'blue_stained_glass_pane', 'purple_stained_glass_pane': 'light_blue_stained_glass_pane', 'purple_stained_glass': 'light_blue_stained_glass', 'orange_stained_glass': 'yellow_stained_glass',
            'soul_lantern': 'lantern', 'soul_campfire': 'sea_lantern', 'crying_obsidian': 'smooth_quartz', 'red_carpet': 'blue_carpet', 'black_carpet': 'yellow_carpet', 'polished_blackstone_brick_wall': 'diorite_wall', 'polished_blackstone_brick_stairs': 'smooth_quartz_stairs', 'polished_blackstone_brick_slab': 'smooth_quartz_slab',
            'red_wall_banner': 'blue_wall_banner', 'black_wall_banner': 'yellow_wall_banner', 'red_wool': 'blue_wool', 'black_wool': 'yellow_wool', 'polished_basalt': 'quartz_pillar', 'deepslate_tiles': 'deepslate_tiles', 'magma_block': 'polished_andesite', 'chiseled_deepslate': 'chiseled_stone_bricks', 'bone_block': 'quartz_pillar',
            'cracked_deepslate_tiles': 'deepslate_tiles', 'cracked_deepslate_bricks': 'quartz_bricks', 'cobbled_deepslate': 'deepslate_tiles'}
    skip = ('wither_skeleton_skull', 'chest', 'jigsaw', 'command_block')
    c.take(ox - 32, front - 6, ox + 32, front + 76)
    for x in range(ox - 32, ox + 33):                               # the square before it
        for z in range(14, front + 77):
            if c.ok(x, G, z) and not c.taken[x + LIM, z + LIM] or z >= front - 6:
                c.ground(x, z, 'smooth_quartz' if (x - ox) % 8 == 0 or z % 8 == 0 else 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    c.take(ox - 32, 14, ox + 32, front - 6)
    for (x, y, z, s) in blocks:
        n = s.split('[')[0]
        if n in skip or z > 94:
            continue
        if y > 35 + 51 and 86 <= x <= 106 and 40 <= z <= 60 or y > 35 + 54 and 73 <= z <= 88:      # (r114) its spires are new
            continue
        # lower by the terrace: two steps of it are left
        yy = y - 35 + G + 2
        if yy < G:
            continue
        roof = y > 35 + 30
        m = swap.get(n, n)
        if n in ('deepslate_tiles', 'polished_deepslate') and y == 35:
            m = 'polished_andesite' if n == 'deepslate_tiles' else 'smooth_quartz'
        if n == 'polished_deepslate' and roof:
            m = 'deepslate_tiles'
        s = m + s[len(n):] if m not in ('sea_lantern', GOLD) else m
        for a, b in flip.items():
            if f'facing={a}' in s:
                s = s.replace(f'facing={a}', f'facing={b}'); break
        c.b.pop((x - 96 + ox, yy, front + 94 - z), None)
        c.set(x - 96 + ox, yy, front + 94 - z, s) if s not in ('cave_air', 'air') else None
    for k in range(3):                                               # three broad steps in place of its long flight
        for x in range(ox - 32 - 0, ox + 33):
            for z in (front + 4 - k,):
                for y in range(S, S + 6):
                    if abs(x - ox) <= 13:
                        c.b.pop((x, y, z), None)
                if abs(x - ox) <= 13 and k < 2:
                    c.fill(x, S, z, x, S + 1 - k - 1, z, 'smooth_quartz') if 1 - k > 0 else None
                    c.set(x, S + 1 - k, z, 'quartz_stairs[facing=south,half=bottom]')
    def spires(k):
        """(r114) Over the crossing a spire in two stages, an open lantern between; one like it on either tower; needles round them, a gallery under them."""
        lift = lambda y: y - 35 + G + 2
        at = lambda x, z: (x - 96 + ox, front + 94 - z)
        for (x, z), r_, h, y in ((at(96, 50), 8, 46, lift(35 + 53)), (at(83, 80), 5, 30, lift(35 + 56)), (at(108, 80), 5, 30, lift(35 + 56))):
            for v in (0, 1):
                for a in range(-r_ - 1, r_ + 2):
                    for b in range(-r_ - 1, r_ + 2):
                        k.g.set(x + a, y - 1 - v, z + b, '#trim')
            for a in (-1, 1):
                for b in (-1, 1):
                    k.needle(x + a * (r_ + 1), z + b * (r_ + 1), y, 9 if r_ > 6 else 7, 'trim', GOLD)
            k.lanterned(x, z, r_, y, h, 'roof' if r_ > 6 else 'roof', 'trim', needles=0)
    Y.hang(c, spires, roof=('waxed_oxidized_cut_copper', dict()))
    people(c, ox - 5, front + 12, ox + 5, front + 60, 14, S + 2)
    for z in (22, 30):
        for x in (ox - 20, ox + 20):
            P.lampost(c, x, z, S)
    K.fountain(c, ox, 22, 4, G, 5)


def cloister(c):
    """The hospital of the cathedral across the avenue: a garth with arches, wards round it, an apothecary's beds."""
    x0, x1, z0, z1 = -206, -150, -104, -22
    c.take(x0, z0, x1, z1)
    for a, b, d, e in ((x0 + 2, z0 + 2, x1 - 2, z0 + 14), (x0 + 2, z1 - 14, x1 - 2, z1 - 2), (x0 + 2, z0 + 14, x0 + 14, z1 - 14), (x1 - 14, z0 + 14, x1 - 2, z1 - 14)):
        range_(c, a, b, d, e, 2, 6, 'white', 6, 'nsew')
    gx0, gx1, gz0, gz1 = x0 + 17, x1 - 17, z0 + 17, z1 - 17
    for i, (x, z) in enumerate(frame(gx0 + 2, gz0 + 2, gx1 - 2, gz1 - 2)):
        c.set(x, S + 4, z, 'smooth_quartz'); c.set(x, S + 5, z, 'deepslate_tile_slab[type=bottom]')
        if i % 3 == 0:
            c.fill(x, S, z, x, S + 3, z, 'quartz_pillar[axis=y]')
        elif c.get(x, S + 3, z) is None:
            c.set(x, S + 3, z, 'quartz_stairs[facing=%s,half=top]' % ('north' if z == gz0 + 2 else 'south' if z == gz1 - 2 else 'west' if x == gx0 + 2 else 'east'))
    for x in range(gx0, gx1 + 1):
        for z in range(gz0, gz1 + 1):
            e = min(x - gx0, gx1 - x, z - gz0, gz1 - z)
            if e <= 2:
                c.ground(x, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
                if e < 2:
                    c.set(x, S + 5, z, 'deepslate_tile_slab[type=top]') if c.get(x, S + 5, z) is None else None
            else:
                p = abs(x - (gx0 + gx1) // 2) <= 1 or abs(z - (gz0 + gz1) // 2) <= 1
                c.ground(x, z, 'gravel' if p else 'grass_block')
                if not p and (x % 4 < 2):
                    c.put(x, S, z, c.r.choice(('allium', 'azure_bluet', 'lily_of_the_valley', 'cornflower', 'blue_orchid', 'fern')))
    K.fountain(c, (gx0 + gx1) // 2, (gz0 + gz1) // 2, 3, G, 4)
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    for z, w in ((z1 - 2, 'south'), (z1 - 14, 'north'), (z0 + 14, 'south')):
        door(c, mx, z, w, 1)
    for x, w in ((x0 + 14, 'east'), (x1 - 14, 'west'), (x1 - 2, 'east')):
        door(c, x, mz, w, 1)
    for x in (x0 + 8, x1 - 8):                                       # the corners joined
        for z in (z0 + 14, z1 - 14):
            P.way(c, x - 1, z - 2, x + 1, z + 2, S, 4); P.way(c, x - 1, z - 2, x + 1, z + 2, S + 6, 3, 'spruce_planks')
    for z in range(z0 + 18, z1 - 18, 4):                              # the wards
        for x in (x0 + 4, x0 + 11, x1 - 5, x1 - 11):
            if c.get(x, S, z) is None and c.get(x, S, z - 1) is None:
                c.bed(x, S, z, 'white', 'north'); c.put(x + 1, S, z - 1, 'barrel[facing=up,open=false]')
    for x in range(x0 + 6, x1 - 5, 5):
        c.put(x, S, z0 + 4, 'brewing_stand' if x % 2 else 'cauldron'); c.keep('library', x + 1, S, z0 + 4, 'south')
        c.put(x, S, z1 - 12, 'lectern[facing=south]') if abs(x - mx) > 3 else None
    beds(c, x0 + 14, z1 - 12, x1 - 6, z1 - 4, S + 6, 'white', 16)
    people(c, x0 + 4, z0 + 5, x1 - 4, z1 - 5, 26)


def halles(c):
    """East: the market under one roof of iron and glass, its stalls in streets, carts outside."""
    x0, x1, z0, z1 = 150, 206, 22, 92
    c.take(x0, z0, x1, z1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.ground(x, z, 'polished_andesite' if (x - x0) % 8 == 0 or (z - z0) % 10 == 0 else 'smooth_stone' if (x + z) % 2 else 'stone_bricks')
    mx = (x0 + x1) // 2
    ax0, ax1, az0, az1 = x0 + 3, x1 - 3, z0 + 5, z1 - 5
    for x, z in frame(ax0, az0, ax1, az1):                            # brick arches all round, open
        i = (x - ax0) if z in (az0, az1) else (z - az0)
        d = i % 6
        c.fill(x, S + 5, z, x, S + 7, z, 'bricks'); c.set(x, S + 8, z, 'smooth_quartz'); c.set(x, S + 4, z, 'bricks' if d in (0, 1, 5) else 'smooth_quartz' if False else 'air')
        if d == 0:
            c.fill(x, S, z, x, S + 7, z, 'bricks'); c.set(x, S, z, 'polished_andesite'); c.set(x, S + 4, z, 'smooth_quartz')
        elif c.get(x, S + 4, z) in ('air',):
            c.b.pop((x, S + 4, z), None)
    for z in range(az0, az1 + 1):                                     # the roof: a high nave of glass between two lower ones
        rib = (z - az0) % 6 == 0
        for x in range(ax0, ax1 + 1):
            u = abs(x - mx)
            y = S + 17 - int(u * .55) if u <= 11 else S + 11 - int((u - 11) * .28)
            c.set(x, y, z, 'waxed_oxidized_cut_copper' if rib or u in (0, 11, 12) else 'light_blue_stained_glass' if (x + z) % 5 == 0 else 'glass')
            if u == 11:
                c.fill(x, S + 11, z, x, y - 1, z, 'glass_pane' if not rib else 'waxed_oxidized_copper')
            if z in (az0, az1):
                for q in range(S + 9, y):
                    c.set(x, q, z, 'glass' if (x - ax0) % 6 else 'waxed_oxidized_copper')
        if rib:
            for u in (11,):
                for s in (-1, 1):
                    c.fill(mx + s * u, S, z, mx + s * u, S + 11, z, 'waxed_oxidized_copper'); c.set(mx + s * u, S, z, 'polished_andesite')
                    c.set(mx + s * u, S + 5, z + 1, 'lantern[hanging=false]') if False else None
            P.chandelier(c, mx, S + 16, z, 1, 5) if (z - az0) % 12 == 0 else None
    cols = ('red', 'yellow', 'lime', 'light_blue', 'orange', 'white', 'cyan', 'magenta')
    goods = ('melon', 'pumpkin', 'hay_block[axis=y]', 'barrel[facing=up,open=false]', 'composter', 'dried_kelp_block', 'honeycomb_block', 'white_wool', 'decorated_pot', 'cake')
    for j, z in enumerate(range(az0 + 5, az1 - 3, 7)):
        for i, x in enumerate((ax0 + 4, ax0 + 10, mx - 8, mx + 5, ax1 - 14, ax1 - 8)):
            k = (i + j) % 8
            for a in range(0, 4):
                c.set(x + a, S, z, c.r.choice(goods) if a % 3 else 'spruce_slab[type=top]')
                for b in range(0, 3):
                    c.set(x + a, S + 3, z + b, f'{cols[k]}_wool' if a % 2 else 'white_wool')
            for a in (0, 3):
                c.set(x + a, S + 1, z, 'spruce_fence'); c.set(x + a, S + 2, z, 'spruce_fence')
                c.fill(x + a, S, z + 2, x + a, S + 2, z + 2, 'spruce_fence')
            c.keep('market', x + 1, S, z + 2, 'north'); c.posts.append((x + 2, S, z + 1))
    for x, z in ((x0 + 4, z0 + 2), (mx, z0 + 2), (x1 - 4, z0 + 2), (x0 + 4, z1 - 2), (x1 - 4, z1 - 2)):
        P.lampost(c, x, z, S)


def guildhall(c):
    """The guilds' hall: a gilded front on a square, and the belfry over the whole town."""
    x0, x1, z0, z1 = 150, 206, -104, -22
    c.take(x0, z0, x1, z1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.ground(x, z, 'smooth_quartz' if (x - x0) % 9 == 0 or (z1 - z) % 9 == 0 else 'stone_bricks' if (x + z) % 2 else 'polished_andesite')
    range_(c, 158, -96, 198, -72, 3, 8, 'white', 9, 'nsew')
    mx, zf = 178, -72
    for x in range(mx - 5, mx + 6):                                   # the belfry, out of the middle of its front
        for z in range(zf - 9, zf + 3):
            edge = x in (mx - 5, mx - 4, mx + 4, mx + 5) or z in (zf - 9, zf - 8, zf + 1, zf + 2)
            for y in range(S, G + 78):
                if edge:
                    corner = abs(x - mx) >= 4 and z in (zf - 9, zf - 8, zf + 1, zf + 2)
                    c.set(x, y, z, 'smooth_quartz' if corner or (y - G) % 13 in (0, 1) else c.pale(x, y, z))
                else:
                    c.b.pop((x, y, z), None)
            if not edge:
                c.ground(x, z, 'polished_andesite')
    for f in range(13, 78, 13):
        c.fill(mx - 3, G + f, zf - 7, mx + 3, G + f, zf, 'spruce_planks')
        for w, (x, z) in {'south': (mx - 2, zf + 2), 'north': (mx - 2, zf - 9), 'west': (mx - 5, zf - 6), 'east': (mx + 5, zf - 6)}.items():
            if f >= 26 or w == 'south':
                K.lancets(c, x, G + f + 3, z, w, 6, 4, 'glass_pane' if f < 65 else 'iron_bars')
    K.spiral(c, mx, zf - 3, 1.0, 3.4, G, G + 65, 2.5, 1.0, 'smooth_quartz'); c.fill(mx, S, zf - 3, mx, G + 65, zf - 3, 'quartz_pillar[axis=y]')
    for y in range(G + 6, G + 62, 8):
        c.set(mx, y, zf - 3, 'pearlescent_froglight[axis=y]')
    c.fill(mx - 6, G + 78, zf - 10, mx + 6, G + 78, zf + 3, 'smooth_quartz')
    for i, (x, z) in enumerate(frame(mx - 6, zf - 10, mx + 6, zf + 3)):
        c.set(x, G + 79, z, 'diorite_wall[up=true]' if i % 3 else 'smooth_quartz')
    for y in range(0, 26):                                            # its spire: an onion, a lantern, a needle
        r = 5.2 if y < 2 else 5.8 - abs(y - 5) * .55 if y < 9 else 2.4 if y < 14 else max(0, 2.9 - (y - 14) * .26)
        for x in range(mx - 7, mx + 8):
            for z in range(zf - 11, zf + 5):
                q = math.hypot(x - mx, z - zf + 3.5)
                if q <= r and (q > r - 1.6 or y >= 20):
                    c.set(x, G + 79 + y, z, 'waxed_oxidized_cut_copper' if not 9 <= y < 14 else 'smooth_quartz' if abs(x - mx) + abs(z - zf + 3.5) > 2.6 else 'glass_pane')
    c.fill(mx, G + 104, zf - 3, mx, G + 107, zf - 3, GOLD); c.set(mx, G + 108, zf - 3, 'lightning_rod[facing=up]')
    c.set(mx, G + 77, zf - 1, 'chain[axis=y]'); c.set(mx, G + 76, zf - 1, 'bell[attachment=ceiling,facing=north,powered=false]', {'id': 'minecraft:bell'})
    door(c, mx, zf + 1, 'south', 1); door(c, mx, zf - 8, 'north', 1); door(c, mx, -96, 'north', 1)
    for x in (166, 190):
        door(c, x, zf, 'south', 1)
    for x in range(162, 196, 6):                                      # tables of the guilds; their chests along the back
        c.put(x, S, -90, 'crafting_table'); c.put(x + 1, S, -90, c.r.choice(('cartography_table', 'loom[facing=south]', 'smithing_table', 'stonecutter[facing=south]', 'fletching_table'))); c.keep('store', x, S, -94, 'south'); c.keep('store', x, S + 8, -94, 'south')
    K.table(c, 184, -88, 194, -84, S + 8); people(c, 161, -93, 195, -75, 16); beds(c, 170, -92, 194, -80, S + 16, 'red', 20)
    K.fountain(c, mx, -48, 6, G, 7)
    for i, (x, z) in enumerate(((158, -60), (198, -60), (158, -34), (198, -34))):
        P.lampost(c, x, z, S)
        for a in range(3):                                            # the guilds' flags
            c.fill(x + (4 if x < mx else -4), S, z + a * 6 - 6, x + (4 if x < mx else -4), S + 8, z + a * 6 - 6, 'dark_oak_fence')
            for y in range(S + 6, S + 9):
                c.set(x + (5 if x < mx else -5), y, z + a * 6 - 6, f'{("red", "yellow", "blue", "green", "purple", "orange")[(i * 3 + a) % 6]}_wool')


def academy(c):
    """North west of the avenue: the library's dome, two halls, an observatory, a court with an old tree."""
    x0, x1, z0, z1 = -106, -22, -206, -150
    c.take(x0, z0, x1, z1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.ground(x, z, 'polished_andesite' if x % 7 == 0 or z % 7 == 0 else 'stone_bricks')
    for a, b, d, e in ((x0 + 2, z0 + 2, x0 + 14, z1 - 2), (x1 - 14, z0 + 2, x1 - 2, z1 - 2)):
        range_(c, a, b, d, e, 3, 6, 'brick', 7, 'nsew')
        w = 'east' if a == x0 + 2 else 'west'
        for z in (z0 + 16, z1 - 14):
            door(c, d if w == 'east' else a, z, w, 1)
        door(c, (a + d) // 2, e, 'south', 1)
        for z in range(b + 16, e - 3, 5):
            for f in (0, 6, 12):
                c.put((a + d) // 2, S + f, z, 'lectern[facing=north]'); c.keep('library', a + 2, S + f, z, 'east')
                for k in range(3):
                    c.put(d - 2, S + f + k, z, 'bookshelf'); c.put(d - 2, S + f + k, z + 1, 'bookshelf')
        people(c, a + 3, b + 14, d - 3, e - 3, 14); beds(c, a + 4, b + 14, d - 3, e - 3, S + 12, 'purple', 16)
    cx, cz, R = (x0 + x1) // 2, z0 + 20, 16                            # the library: round, two galleries of books, a dome
    for x in range(cx - R - 2, cx + R + 3):
        for z in range(cz - R - 2, cz + R + 3):
            q, t = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
            if q <= R + .3:
                c.ground(x, z, 'polished_blackstone' if int(q) % 4 == 0 else 'calcite' if (x + z) % 2 else 'polished_diorite')
                for y in range(S, S + 22):
                    if q > R - 1.6:
                        rib = abs(math.sin(t * 8)) < .3
                        k = y - S
                        c.set(x, y, z, 'smooth_quartz' if k in (0, 1, 9, 10, 20, 21) else 'quartz_pillar[axis=y]' if rib and q > R - .7 else 'glass_pane' if not rib and k % 10 in (4, 5, 6, 7) and abs(math.sin(t * 8)) > .8 and q <= R - .7 else 'air' if not rib and k % 10 in (4, 5, 6, 7) and abs(math.sin(t * 8)) > .8 else c.pale(x, y, z))
                    elif q > R - 3.2 and y - S not in (9, 10, 8) and abs(math.sin(t * 8)) <= .8 and y - S < 18:
                        c.set(x, y, z, 'bookshelf')
                    elif q > R - 6 and y - S == 9:
                        c.set(x, y, z, 'spruce_planks')
                    elif q > R - 6 and q <= R - 5 and y - S == 10:
                        c.set(x, y, z, 'dark_oak_fence')
            for k in range(0, 17):
                r0, r1 = math.sqrt(max(0, (R + .3) ** 2 - k * k * 1.05)), math.sqrt(max(0, (R + .3) ** 2 - (k + 1) ** 2 * 1.05))
                if r1 - 1.2 < q <= r0 and q > 3:
                    c.set(x, S + 22 + k, z, 'waxed_oxidized_cut_copper' if abs(math.sin(t * 8)) > .25 else 'smooth_quartz')
    P.drumlet(c, cx, cz, 3, S + 37, 6, 9)
    P.chandelier(c, cx, S + 36, cz, 3, 16)
    for w in ('south', 'west', 'east'):
        dx, dz = VEC[w]
        door(c, cx + dx * (R - 1), cz + dz * (R - 1), w, 1)
    K.spiral(c, cx - 8, cz + 8, 1.0, 3.2, G, S + 9, 2.4, .5, 'smooth_quartz')
    K.table(c, cx - 6, cz - 2, cx + 6, cz + 2, S); people(c, cx - 9, cz - 9, cx + 9, cz + 9, 12)
    for a in range(12):
        t = a * math.pi / 6 + .13
        c.keep('library', round(cx + math.cos(t) * (R - 4.4)), S + 10, round(cz + math.sin(t) * (R - 4.4)), 'north')
    ox, oz = cx, z1 - 8                                              # the oak in the court, a seat round it
    for x, z in c.ring(ox, oz, 3):
        c.set(x, S, z, 'smooth_quartz_slab[type=bottom]')
    c.ground(ox, oz, 'rooted_dirt'); c.fill(ox, S, oz, ox, S + 8, oz, 'dark_oak_log[axis=y]')
    for a in range(-6, 7):
        for b in range(-6, 7):
            for k in range(5, 12):
                if math.sqrt(a * a + b * b + (k - 8) ** 2 * 2.2) < 5.8 + math.sin(a * 1.3 + b * 2.1) * .5:
                    c.put(ox + a, S + k, oz + b, 'dark_oak_leaves[persistent=true]')
    tx, tz = x1 - 8, z0 + 8                                          # the observatory on the east hall's end
    for y in range(G + 25, G + 40):
        for x, z in c.ring(tx, tz, 5):
            c.set(x, y, z, c.pale(x, y, z) if (y - G) % 7 else 'smooth_quartz')
    for k in range(6):
        for x in range(tx - 6, tx + 7):
            for z in range(tz - 6, tz + 7):
                q = math.hypot(x - tx, z - tz)
                r0, r1 = math.sqrt(max(0, 36 - (k * 1.1) ** 2)), math.sqrt(max(0, 36 - ((k + 1) * 1.1) ** 2))
                if r1 - 1 < q <= r0 and not (abs(x - tx) <= 1 and z > tz):
                    c.set(x, G + 40 + k, z, 'waxed_oxidized_cut_copper')
    for k in range(8):
        c.set(tx, G + 38 + k, tz + k - 1, 'waxed_copper_block')
    c.fill(tx - 3, G + 25, tz - 3, tx + 3, G + 25, tz + 3, 'smooth_quartz')


def arena(c):
    """North east of the avenue: the arena, three tiers of arches, sand, the king's box."""
    x0, x1, z0, z1 = 22, 106, -206, -150
    c.take(x0, z0, x1, z1)
    cx, cz, A, B = 64, -178, 40, 27
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = math.sqrt(((x - cx) / A) ** 2 + ((z - cz) / B) ** 2)
            t = math.atan2((z - cz) / B, (x - cx) / A)
            c.ground(x, z, 'stone_bricks' if (x + z) % 3 else 'polished_andesite')
            if e > 1:
                continue
            axis = abs(z - cz) <= 2 or abs(x - cx) <= 2
            if e <= .5:
                c.ground(x, z, c.r.choice(('sand', 'sand', 'sand', 'smooth_sandstone', 'red_sand')))
            elif e <= .55:
                c.fill(x, S, z, x, S + 2, z, 'smooth_sandstone'); c.set(x, S + 3, z, 'smooth_quartz')
            elif e <= .91:
                h = int((e - .55) / .36 * 13) + 3
                c.fill(x, G, z, x, G + h, z, 'smooth_sandstone' if (int((e - .55) / .36 * 13)) % 2 else 'cut_sandstone')
                if abs(math.sin(t * 6)) < .06:
                    c.set(x, G + h, z, 'stone_brick_stairs[facing=%s,half=bottom]' % ('east' if x > cx else 'west') if abs(x - cx) / A > abs(z - cz) / B else 'stone_brick_stairs[facing=%s,half=bottom]' % ('south' if z > cz else 'north'))
            else:
                pier = abs(math.sin(t * 16)) < .38
                for y in range(S, S + 22):
                    k = (y - S) % 7
                    outer = e > .965
                    if outer:
                        solid = pier or k in (5, 6)
                        c.set(x, y, z, 'smooth_quartz' if k == 6 else 'cut_sandstone' if solid else 'air') if solid or k == 6 else None
                    elif k == 6:
                        c.set(x, y, z, 'smooth_sandstone')
                    elif not pier and y < S + 5 and False:
                        pass
                    elif e < .925 and y < S + 13:
                        c.set(x, y, z, 'sandstone')
                c.set(x, S + 22, z, 'smooth_quartz' if pier else 'cut_sandstone') if e > .95 else None
                if e > .965 and pier and (x + z) % 2:
                    c.set(x, S + 23, z, 'smooth_quartz')
            if axis and e > .5:                                        # four gates through the stands
                for y in range(S, S + 5):
                    c.b.pop((x, y, z), None)
                if e > .52:
                    c.set(x, S + 5, z, 'smooth_quartz')
                c.ground(x, z, 'polished_andesite')
    for s in (-1, 1):                                                  # the king's box and the one across
        z = cz + s * 17
        c.fill(cx - 5, S + 7, z - 1, cx + 5, S + 7, z + 1, 'smooth_quartz')
        for x in (cx - 5, cx + 5):
            c.fill(x, S + 8, z - s, x, S + 12, z - s, 'polished_granite')
        c.fill(cx - 6, S + 13, z - 2, cx + 6, S + 13, z + 2, 'blue_wool' if s < 0 else 'red_wool')
    for a in range(16):
        t = a * math.pi / 8 + .2
        x, z = round(cx + math.cos(t) * A * .955), round(cz + math.sin(t) * B * .955)
        c.fill(x, S + 23, z, x, S + 28, z, 'dark_oak_fence'); c.fill(x, S + 27, z + 1, x, S + 29, z + 1, ('blue_wool', 'yellow_wool')[a % 2])
        x, z = round(cx + math.cos(t) * A * .57), round(cz + math.sin(t) * B * .57)
        c.set(x, c_top(c, x, z) + 1, z, 'lantern[hanging=false]')
    people(c, cx - 15, cz - 8, cx + 15, cz + 8, 8)


def c_top(c, x, z):
    for y in range(Y1, G - 1, -1):
        if c.get(x, y, z):
            return y
    return G


def etoile(c, sx, sz, kind):
    """The round place where a diagonal crosses the boulevard."""
    cx, cz, R = sx * 212, sz * 212, 21
    c.take(cx - R, cz - R, cx + R, cz + R)
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            q, t = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
            if q <= R + .5 and c.ok(x, G, z):
                c.ground(x, z, 'smooth_quartz' if int(q) in (9, 20) else 'polished_andesite' if abs(math.sin(t * 4)) < .14 else 'smooth_stone' if int(q) % 2 else 'stone_bricks')
    for a in range(8):
        t = a * math.pi / 4 + math.pi / 8
        P.lampost(c, round(cx + math.cos(t) * 17), round(cz + math.sin(t) * 17), S)
    if kind == 'arch':                                                 # a triumphal arch
        for x in range(cx - 9, cx + 10):
            for z in range(cz - 4, cz + 5):
                for y in range(S, S + 24):
                    k = y - S
                    arch = abs(x - cx) <= 4 and k < 13 - max(0, abs(x - cx) - 1) * 1.2
                    side = abs(z - cz) <= 2 and k < 8 - max(0, abs(z - cz) - 0) * 1.2 and abs(x - cx) > 4
                    if not arch and not side:
                        c.set(x, y, z, 'smooth_quartz' if k in (15, 16, 23, 0) or abs(x - cx) in (5, 9) and abs(z - cz) == 4 else GOLD if k == 19 and abs(z - cz) == 4 and x % 2 else c.pale(x, y + 5, z))
        for x in range(cx - 10, cx + 11):
            for z in (cz - 5, cz + 5):
                c.set(x, S + 16, z, 'smooth_quartz_slab[type=top]')
        P.horse(c, cx, cz, 1) if False else None
        for a in (-6, 0, 6):
            P.figure(c, cx + a, S + 23, cz)
    elif kind == 'column':
        c.fill(cx - 3, S, cz - 3, cx + 3, S + 3, cz + 3, 'smooth_quartz')
        for y in range(S + 4, S + 34):
            for x, z in c.ring(cx, cz, 2) + [(cx, cz)]:
                t = (math.atan2(z - cz, x - cx) / math.pi * 3 + y) % 6
                c.set(x, y, z, 'waxed_cut_copper' if t < 1 else 'smooth_quartz')
        c.fill(cx - 3, S + 34, cz - 3, cx + 3, S + 34, cz + 3, 'smooth_quartz'); P.figure(c, cx, S + 35, cz); c.set(cx, S + 40, cz, GOLD)
    elif kind == 'basin':
        for x in range(cx - 9, cx + 10):
            for z in range(cz - 9, cz + 10):
                q = math.hypot(x - cx, z - cz)
                if q <= 8.4:
                    c.ground(x, z, 'water' if q <= 7.5 else 'smooth_quartz'); c.b[(x, G - 1, z)] = ('prismarine_bricks' if (x + z) % 7 else 'sea_lantern', None)
                    if q > 7.5:
                        c.set(x, S, z, 'smooth_quartz_slab[type=bottom]')
        for k, r in enumerate((4, 3, 2, 1)):
            for x in range(cx - 4, cx + 5):
                for z in range(cz - 4, cz + 5):
                    q = math.hypot(x - cx, z - cz)
                    if q <= r + .3:
                        c.set(x, G + k * 2, z, 'smooth_quartz'); c.set(x, G + k * 2 + 1, z, 'smooth_quartz' if q > r - .7 and False else 'water' if q > r - 1.2 and k else 'quartz_pillar[axis=y]' if q < 1 else 'smooth_quartz' if k == 0 else 'water')
        P.figure(c, cx, G + 8, cz)
    else:                                                               # the old town's market cross under four trees
        for k in range(4):
            c.fill(cx - 4 + k, S + k, cz - 4 + k, cx + 4 - k, S + k, cz + 4 - k, 'stone_bricks' if k % 2 else 'mossy_stone_bricks')
        c.fill(cx, S + 4, cz, cx, S + 12, cz, 'stone_brick_wall[up=true]'); c.fill(cx - 1, S + 10, cz, cx + 1, S + 10, cz, 'chiseled_stone_bricks'); c.set(cx, S + 13, cz, 'lantern[hanging=false]')
        for a in (-1, 1):
            for b in (-1, 1):
                x, z = cx + a * 11, cz + b * 11
                c.ground(x, z, 'rooted_dirt'); K.tree(c, x, z, S, 7, 'oak')


# ================================================================================================ the corners
def barracks(c, h):
    """North east: the parade ground, barracks of the guard in ranks, stables, butts."""
    c.take(224, -262, 270, -224)
    for x in range(222, 271):
        for z in range(-252, -222):
            c.ground(x, z, 'sand' if False else 'gravel' if (x * 7 + z * 3) % 11 else 'coarse_dirt')
    for x in (228, 266):
        for z in (-248, -228):
            c.fill(x, S, z, x, S + 12, z, 'dark_oak_fence'); c.fill(x + 1, S + 9, z, x + 3, S + 12, z, 'blue_wool')
    for x in range(232, 264, 6):
        F.dummy(c, x, -226, 'north') if hasattr(F, 'dummy') else None
    for x0, z0, x1, z1 in ((222, -206, 234, -152), (240, -206, 252, -152), (258, -206, 270, -152), (152, -252, 200, -240), (152, -234, 200, -222)):
        if not c.clear(x0, z0, x1, z1):
            continue
        range_(c, x0, z0, x1, z1, 2, 6, 'white' if x0 % 2 else 'brick', 6)
        if x1 - x0 > z1 - z0:
            door(c, (x0 + x1) // 2, z1, 'south', 1); door(c, (x0 + x1) // 2, z0, 'north', 1)
        else:
            door(c, x0, (z0 + z1) // 2, 'west', 1); door(c, x1, (z0 + z1) // 2, 'east', 1)
        beds(c, x0 + 4, z0 + 12 if z1 - z0 > 20 else z0 + 3, x1 - 3, z1 - 3, S + 6, 'blue', 24); people(c, x0 + 3, z0 + 3, x1 - 3, z1 - 3, 6)
        for q in range(0, 5):
            c.keep('armoury', x0 + 3 + q * 2 if x1 - x0 > 20 else x0 + 2, S, z1 - 3 if x1 - x0 > 20 else z1 - 4 - q * 3, 'north' if x1 - x0 > 20 else 'east')


def canals(c, h):
    """South east: canals for streets, bridges, houses of many colours with their feet in the water."""
    lines_x, lines_z = (178, 242), (178, 242)
    def wet(x, z):
        return any(abs(x - q) <= 3 for q in lines_x) and 150 <= z <= 268 or any(abs(z - q) <= 3 for q in lines_z) and 150 <= x <= 268
    for x in range(148, 271):
        for z in range(148, 271):
            if not c.ok(x, G, z) or math.hypot(x - 212, z - 212) <= 22:
                continue
            if wet(x, z):
                c.take(x, z, x, z)
                e = not (wet(x + 1, z) and wet(x - 1, z) and wet(x, z + 1) and wet(x, z - 1))
                c.b[(x, G - 4, z)] = ('stone_bricks', None)
                for y in range(G - 3, G):
                    c.b[(x, y, z)] = ('stone_bricks' if e else 'water', None)
                c.b.pop((x, G, z), None); c.b[(x, G, z)] = ('smooth_quartz' if e else 'air', None)
                if e and (x + z) % 5 == 0:
                    c.set(x, S, z, 'stone_brick_wall[up=true]')
            else:
                near = any(wet(x + a, z + b) for a in (-3, 0, 3) for b in (-3, 0, 3))
                if near:
                    c.take(x, z, x, z); c.ground(x, z, 'stone_bricks' if (x + z) % 3 else 'polished_andesite')
    # bridges: where a way crosses a canal, humped, white
    def bridge(x, z, along):
        for k in range(-5, 6):
            hgt = 2 if abs(k) <= 2 else 1 if abs(k) <= 4 else 0
            for w in range(-2, 3):
                p = (x + k, z + w) if along == 'x' else (x + w, z + k)
                if not c.ok(p[0], G, p[1]):
                    continue
                for y in range(S, S + 5):
                    c.b.pop((p[0], y, p[1]), None)
                c.b[(p[0], G + hgt, p[1])] = ('smooth_quartz' if abs(w) == 2 else 'stone_bricks', None)
                if abs(k) in (3, 5):
                    f = {('x', 1): 'west', ('x', -1): 'east', ('z', 1): 'north', ('z', -1): 'south'}[(along, 1 if k > 0 else -1)]
                    c.b[(p[0], G + hgt + (0 if abs(k) == 5 else 0) + (1 if abs(k) == 3 else 0), p[1])] = (f'stone_brick_stairs[facing={f},half=bottom]', None) if abs(w) < 2 else ('smooth_quartz', None)
                    if abs(k) == 5:
                        c.b[(p[0], G + 1, p[1])] = (f'stone_brick_stairs[facing={f},half=bottom]', None) if abs(w) < 2 else ('smooth_quartz', None); c.b[(p[0], G, p[1])] = ('stone_bricks', None)
                if abs(w) == 2:
                    c.set(p[0], G + hgt + 1 + (abs(k) in (3, 5)), p[1], 'diorite_wall[up=true]')
    for q in lines_x:
        for v in (163, 196, 226, 258):
            bridge(q, v, 'x')
    for q in lines_z:
        for v in (163, 196, 226, 258):
            bridge(v, q, 'z')
    for a, b in ((149, 171), (185, 210), (213, 235), (249, 270)):      # the blocks between
        for d, e in ((149, 171), (185, 210), (213, 235), (249, 270)):
            for x0, x1, z0, z1 in ((a, b, d, e),):
                n = max(1, (x1 - x0) // 11)
                h.edge(x0, x1, z0, 'north', 10, (2, 3, 3), CANAL, .1); h.edge(x0, x1, z1, 'south', 10, (2, 3, 4), CANAL, .1)
    for x, z in ((178, 155), (178, 172), (155, 178), (172, 178), (242, 232), (232, 242), (178, 234), (234, 178), (242, 262), (262, 242)):   # boats of cargo
        if c.get(x, G - 1, z) == 'water':
            lx = abs(x - 178) < 2 or abs(x - 242) < 2
            for k in range(-2, 3):
                p = (x, z + k) if lx else (x + k, z)
                c.b[(p[0], G, p[1])] = ('spruce_slab[type=bottom]' if abs(k) < 2 else 'spruce_stairs[facing=%s,half=bottom]' % (('south' if k > 0 else 'north') if lx else ('east' if k > 0 else 'west')), None)
            c.set(x, S, z, 'barrel[facing=up,open=false]') if (x + z) % 2 else c.set(x, S, z, 'hay_block[axis=y]')


def park(c):
    """South west: the lake with its island and temple, groves and meadows, the glass house for palms."""
    x0, x1, z0, z1 = -270, -149, 149, 270
    lake = lambda x, z: math.hypot((x + 180) / 24, (z - 236) / 19) + math.sin(math.atan2(z - 236, x + 180) * 3) * .09
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not c.ok(x, G, z) or math.hypot(x + 212, z - 212) <= 22 or is_street(x, z) or c.taken[x + LIM, z + LIM]:
                continue
            c.taken[x + LIM, z + LIM] = True
            q = lake(x, z)
            walk = abs(q - 1.16) < .05 or abs((x + 150) - (z - 149) * .0 - 0) < 2 or abs(math.hypot(x + 240, z - 178) - 20) < 1.3 or abs(math.sin((x + z) * .045 + math.sin(x * .05) * 1.4)) < .035
            isle = math.hypot(x + 180, z - 236) < 6.5
            if q < 1 and not isle:
                c.ground(x, z, 'water')
                for y in range(G - 2, G):
                    c.b[(x, y, z)] = ('water', None)
                c.b[(x, G - 3, z)] = ('clay' if (x + z) % 5 else 'sand', None)
                if q > .75 and c.r.random() < .06:
                    c.set(x, S, z, 'lily_pad')
            else:
                c.ground(x, z, 'sand' if q < 1.06 and not isle else 'gravel' if walk else 'grass_block'); c.b[(x, G - 1, z)] = ('dirt', None); c.b[(x, G - 2, z)] = ('dirt', None); c.b[(x, G - 3, z)] = ('dirt', None)
                if not walk and q > 1.06 and c.r.random() < .12:
                    c.put(x, S, z, c.r.choice(('short_grass', 'fern', 'dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower')))
    for _ in range(420):                                               # groves
        x, z = c.r.randint(x0 + 3, x1 - 3), c.r.randint(z0 + 3, z1 - 3)
        n = math.sin(x * .07) + math.sin(z * .08 + 1)
        if c.get(x, G, z) == 'grass_block' and n > .1 and not is_street(x, z) and abs(math.hypot(x + 240, z - 178)) > 24 and all(c.get(x + a, y, z + b) in (None, 'short_grass', 'fern') for a in (-3, 0, 3) for b in (-3, 0, 3) for y in (S, S + 3, S + 5)):
            c.b.pop((x, S, z), None)
            (K.tree(c, x, z, S, c.r.choice((5, 6, 7)), c.r.choice(('oak', 'birch', 'cherry', 'oak'))) if c.r.random() < .75 else K.fir(c, x, z, S, c.r.choice((8, 10, 12))))
    for a in range(8):                                                  # the temple of friendship on its island
        t = a * math.pi / 4
        c.fill(round(-180 + math.cos(t) * 4), S, round(236 + math.sin(t) * 4), round(-180 + math.cos(t) * 4), S + 5, round(236 + math.sin(t) * 4), 'quartz_pillar[axis=y]')
    c.disc(-180, 236, 4.6, G, G, lambda x, y, z: 'smooth_quartz' if (x + z) % 2 else 'calcite'); c.disc(-180, 236, 5.2, S + 6, S + 6, lambda x, y, z: 'smooth_quartz')
    for k in range(5):
        for x, z in c.ring(-180, 236, max(1, 5 - k)):
            c.set(x, S + 7 + k, z, 'waxed_oxidized_cut_copper')
    c.set(-180, S + 11, 236, GOLD); P.figure(c, -180, S, 236)
    for x in range(-174, -153):                                         # a bridge to it
        if lake(x, 236) < 1.08:
            for w in (-1, 0, 1):
                c.b[(x, G, 236 + w)] = ('stone_bricks', None); c.b.pop((x, S, 236 + w), None)
            c.set(x, S, 234, 'diorite_wall[up=true]'); c.set(x, S, 238, 'diorite_wall[up=true]'); c.b[(x, G, 234)] = ('smooth_quartz', None); c.b[(x, G, 238)] = ('smooth_quartz', None)
    cx, cz = -240, 178                                                  # the glass house: a cross with a dome
    for x in range(cx - 18, cx + 19):
        for z in range(cz - 18, cz + 19):
            u, v = abs(x - cx), abs(z - cz)
            q = math.hypot(u, v)
            arm = u <= 6 and v <= 16 or v <= 6 and u <= 16
            if not arm and q > 9.5:
                continue
            path = u <= 1 or v <= 1
            c.ground(x, z, 'polished_andesite' if path else 'podzol' if (x + z) % 3 else 'moss_block'); c.b.pop((x, S, z), None)
            edge = arm and (u == 6 and v > 7 or v == 6 and u > 7 or u == 16 or v == 16) or not arm and q > 8.5
            for y in range(S, S + 8):
                if edge and not (path and y < S + 4):
                    c.set(x, y, z, 'waxed_oxidized_cut_copper' if y in (S, S + 7) or (u + v) % 4 == 0 else 'glass')
            if q <= 9.6:
                for k in range(0, 10):
                    r0, r1 = math.sqrt(max(0, 92 - k * k)), math.sqrt(max(0, 92 - (k + 1) ** 2))
                    if r1 - 1 < q <= r0:
                        c.set(x, S + 8 + k, z, 'glass' if (x + z) % 4 else 'waxed_oxidized_cut_copper')
            elif arm:
                w = u if v > 7 else v
                c.set(x, S + 8 + (6 - w) // 2, z, 'glass' if (u + v) % 4 else 'waxed_oxidized_cut_copper')
                if u == 16 or v == 16:
                    c.fill(x, S + 8, z, x, S + 8 + (6 - w) // 2, z, 'glass')
            if not path and not edge and c.r.random() < .3:
                c.put(x, S, z, c.r.choice(('fern', 'azalea', 'flowering_azalea', 'blue_orchid', 'big_dripleaf[facing=south]', 'bamboo[age=1,leaves=small,stage=0]', 'red_tulip')))
    for a, b in ((-4, -4), (4, 4), (-4, 4), (4, -4)):
        c.b.pop((cx + a, S, cz + b), None); c.fill(cx + a, S, cz + b, cx + a, S + 6, cz + b, 'jungle_log[axis=y]')
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if abs(dx) + abs(dz) <= 3 and (dx == 0 or dz == 0 or abs(dx) == abs(dz) == 1):
                    c.put(cx + a + dx, S + 7 - (abs(dx) + abs(dz) > 2), cz + b + dz, 'jungle_leaves[persistent=true]')
    c.set(cx, S + 17, cz, GOLD); c.set(cx, S + 16, cz, 'chain[axis=y]'); c.set(cx, S + 15, cz, 'lantern[hanging=true]')
    people(c, -262, 156, -156, 262, 22)


def oldtown(c, h):
    """North west: the town that was here before the rest, its lanes no straighter than its houses."""
    c.b_old = True
    lanes = [(-265, -196), (-265, -172), (-204, -262), (-176, -262)]
    for i, (a0, a1) in enumerate(((-270, -249), (-243, -229), (-203, -186), (-180, -150))):
        for j, (b0, b1) in enumerate(((-270, -244), (-238, -224), (-203, -184), (-178, -150))):
            x0, x1, z0, z1 = a0 + h.r.choice((0, 1, 2)), a1 - h.r.choice((0, 1)), b0 + h.r.choice((0, 1, 2)), b1 - h.r.choice((0, 1))
            if z1 - z0 >= 19:
                h.edge(x0, x1, z0, 'north', 9, (2, 2, 3), OLD, .4); h.edge(x0, x1, z1, 'south', 9, (1, 2, 3), OLD, .4)
                garden(c, x0 + 1, z0 + 10, x1 - 1, z1 - 10, 0)
            else:
                h.edge(x0, x1, z1, 'south', min(10, z1 - z0 + 1), (2, 2, 3), OLD, .4)


def quarters(c, h):
    """The rest: blocks of houses between the ways, each side of the town in its own dress."""
    for side, styles, tall in (('south', FINE, (2, 3, 3)), ('north', GUILD, (2, 2, 3)), ('east', GUILD + CRAFT[:1], (2, 2, 3)), ('west', CRAFT, (1, 2, 2))):
        for s in (-1, 1):
            inner = {'south': [(62, 100), (106, 146)], 'north': [(110, 146)], 'east': [(96, 146)] if s > 0 else [(108, 146)], 'west': [(118, 146)] if s > 0 else [(108, 146)]}[side]
            for k, (u0, u1) in enumerate(inner):
                for v0, v1 in ((149, 206),):
                    rect(c, h, side, s, u0, u1, v0, v1, styles, tall, k)
            for k, (u0, u1) in enumerate(((24, 64), (70, 110), (116, 156), (162, 188))):
                rect(c, h, side, s, u0, u1, 218, 268, styles, tall, k + 1)


def rect(c, h, side, s, u0, u1, v0, v1, styles, tall, kind):
    a, b = sorted((s * u0, s * u1))
    if side == 'south':
        r = (a, v0, b, v1)
    elif side == 'north':
        r = (a, -v1, b, -v0)
    elif side == 'east':
        r = (v0, a, v1, b)
    else:
        r = (-v1, a, -v0, b)
    insula(c, h, *r, styles, tall, 10, kind)


def corners_inner(c, h):
    """North east, between the promenade and the round place: houses that look on the promenade and on the boulevard."""
    h.edge(152, 192, -150, 'south', 10, (2, 3, 3), GUILD, .1); h.edge(-192, -152, 150, 'west', 10, (2, 3, 3), GUILD, .1)
    h.edge(162, 190, -206, 'north', 10, (2, 2, 3), GUILD, .1); h.edge(-190, -162, 206, 'east', 10, (2, 2, 3), GUILD, .1)


def fill_in(c, h, x0, z0, x1, z1, styles, tall, tries, seed, small=False):
    """Houses wherever there is room left beside a way, as a town grows: each with its door on the open side."""
    r = random.Random(seed)
    for _ in range(tries):
        w, d = (r.choice((7, 7, 8)), r.choice((7, 7, 8))) if small else (r.choice((7, 8, 8, 9, 10)), r.choice((7, 8, 9, 10)))
        x, z = r.randint(x0, x1 - w), r.randint(z0, z1 - d)
        if not c.clear(x - 1, z - 1, x + w, z + d):
            continue
        side = r.choice(('north', 'south', 'east', 'west'))
        dx, dz = VEC[side]
        fx, fz = (x + w // 2 + dx * (w // 2 + 3), z + d // 2 + dz * (d // 2 + 3))
        if not (-LIM <= fx <= LIM and -LIM <= fz <= LIM) or c.get(fx, S, fz) or c.get(fx, S + 1, fz):
            continue
        h.put(x, z, w, d, side, r.choice(tall), styles)
        for a in range(-1, 2):                                       # its door is not built up
            for b in range(1, 4):
                p = (x + w // 2 + (dx * (w // 2 + b) if dx else a), z + d // 2 + (dz * (d // 2 + b) if dz else a))
                if -LIM <= p[0] <= LIM and -LIM <= p[1] <= LIM:
                    c.taken[p[0] + LIM, p[1] + LIM] = True


def greens(c):
    """What is left between is green: grass, shrubs, a tree, a bench; no bare stone but the ways."""
    r = c.r
    for x in range(-270, 271):
        for z in range(-270, 271):
            a = max(abs(x), abs(z))
            if a < 149 or c.taken[x + LIM, z + LIM] or c.get(x, S, z) or not c.ok(x, G, z):
                continue
            near = sum(1 for u, v in ((3, 0), (-3, 0), (0, 3), (0, -3)) if c.get(x + u, S, z + v))
            if near == 0 or (x // 9 + z // 7) % 3 == 0:
                c.ground(x, z, 'grass_block')
                k = r.random()
                if k < .14:
                    c.put(x, S, z, r.choice(('short_grass', 'fern', 'dandelion', 'oxeye_daisy', 'poppy', 'azure_bluet')))
                elif k < .147 and all(c.get(x + u, y, z + v) is None for u in (-3, 0, 3) for v in (-3, 0, 3) for y in (S + 2, S + 5)):
                    c.b.pop((x, S, z), None); K.tree(c, x, z, S, r.choice((5, 6, 7)), r.choice(('oak', 'birch', 'cherry')))


def by_the_wall(c):
    """Along the wall: a row of trees, the wall's stores under roofs, carts."""
    r = c.r
    for s in (-1, 1):
        for q in range(-262, 263, 6):
            for x, z, w in ((q, s * 279, 'z'), (s * 279, q, 'x')):
                if not c.ok(x, S, z) or min(abs(x), abs(z)) < 16:
                    continue
                k = (q // 6) % 7
                if k in (2, 3, 5):                                       # (once a row of trees, that hid what stands behind it) beds of flowers in a frame
                    if c.get(x, S, z) is None:
                        c.ground(x, z, 'rooted_dirt'); c.put(x, S, z, ('flowering_azalea', 'azalea', 'flowering_azalea')[k % 3])
                        for a, b, f in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
                            c.put(x + a, S, z + b, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % f)
                elif k == 0:
                    if all(c.get(x + u, y, z + v) is None for u in (-2, 0, 2) for v in (-2, 0, 2) for y in (S, S + 3)):
                        K.tree(c, x, z, S, r.choice((6, 7)), 'oak' if k % 2 else 'birch')
                elif k == 1:                                             # a shed of stores
                    for a in range(-2, 3):
                        for b in range(-1, 2):
                            p = (x + a, z + b) if w == 'z' else (x + b, z + a)
                            c.ground(p[0], p[1], 'cobblestone'); c.set(p[0], S + 3, p[1], 'spruce_slab[type=bottom]')
                            if abs(a) == 2 and abs(b) == 1:
                                c.fill(p[0], S, p[1], p[0], S + 2, p[1], 'spruce_fence')
                            elif r.random() < .5:
                                c.put(p[0], S, p[1], r.choice(('hay_block[axis=y]', 'barrel[facing=up,open=false]', 'spruce_log[axis=x]', 'barrel[facing=up,open=false]')))


def town(cath):
    c = Town()
    paving(c)
    h = Homes(c, 7)
    for sx, sz, k in ((1, 1, 'basin'), (1, -1, 'arch'), (-1, 1, 'column'), (-1, -1, 'cross')):
        etoile(c, sx, sz, k)
    for x in range(-LIM, LIM + 1):                                     # nothing is built on the ways
        for z in range(-LIM, LIM + 1):
            if is_street(x, z) and max(abs(x), abs(z)) >= IN:
                c.taken[x + LIM, z + LIM] = True
    place_royale(c); cathedral(c, cath); cloister(c); halles(c); guildhall(c); academy(c); arena(c)
    barracks(c, h); canals(c, h); park(c); oldtown(c, h); quarters(c, h); corners_inner(c, h)
    fill_in(c, h, -270, -270, -149, -149, OLD, (1, 2, 2, 3), 3000, 3); fill_in(c, h, 149, 149, 270, 270, CANAL, (2, 3), 3000, 4)
    fill_in(c, h, 149, -270, 270, -149, GUILD, (2, 2), 900, 5); fill_in(c, h, -270, -148, -218, 148, CRAFT, (1, 2), 500, 6); fill_in(c, h, 218, -148, 270, 148, CRAFT, (1, 2), 500, 8)
    for i, (q, st) in enumerate((((-270, -270, -149, -149), OLD), ((149, 149, 270, 270), CANAL), ((149, -270, 270, -149), GUILD), ((-270, -148, -149, 148), CRAFT), ((149, -148, 270, 148), CRAFT), ((-148, 149, 148, 270), FINE), ((-148, -270, 148, -149), GUILD))): fill_in(c, h, *q, st, (1, 2, 2), 2500, 20 + i, True)      # (r115) small houses where the alleys have left room
    lamps(c); by_the_wall(c); greens(c); print('leaded', Y.leaded(c))
    print('eaves cut at the party walls', getattr(h, 'cut', 0)); [c.b.n.pop(p) for p in [p for p in c.b.n if p not in c.b]]
    return c, h


if __name__ == '__main__':
    to, cath = sys.argv[1], json.load(open(sys.argv[2]))
    c, h = town(cath)
    os.makedirs(to, exist_ok=True)
    g = c.b
    print('blocks', int((g.a > 0).sum()), 'kinds', len(g.names), 'houses', h.count, 'people places', len(c.posts), 'stock places', len(c.stock))
    np.savez_compressed(os.path.join(to, 'town.npz'), a=g.a)
    nbt = [[list(p), v.get('id')] for p, v in g.n.items() if v.get('id')]
    json.dump({'names': g.names, 'posts': c.posts, 'stock': [s for s in c.stock], 'lim': LIM, 'y0': Y0, 'in': IN, 'keep': KEEP, 'be': nbt}, open(os.path.join(to, 'town.json'), 'w'))
