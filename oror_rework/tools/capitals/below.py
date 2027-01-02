"""The eight floors below the back street of the city of play, each another place (SG-C23 C30 C64 C67; the user: "デザインは統一しないでね", "のっぺりしてる", "内装って建築も重要だからね"): an alley under brick vaults, a street of pawnshops,
a theatre that prints money, a maze in four colours, a cloister of dice, a town that hangs from the ceiling, a strong room, a station no train is said to stop at. Each ninety-two across and eight high about the pit; nothing alive among it."""
import math

import numpy as np

from kit3 import ax, lamp, sb, st, trap
from vegas_kit import AMBER, COOL, G, GREEN, PINK, ROSY, WARM, C, write

TAU = 2 * math.pi
GOLD, QZ, BLK = 'gold_block', 'smooth_quartz', 'polished_blackstone'
down = 'end_rod[facing=down]'; up = 'end_rod[facing=up]'; chain = 'chain[axis=y,waterlogged=false]'
bars = lambda a: 'iron_bars[east=%s,north=%s,south=%s,waterlogged=false,west=%s]' % (('true', 'false', 'false', 'true') if a == 'x' else ('false', 'true', 'true', 'false'))
wave = lambda u, p: np.abs((u + p / 2) % p - p / 2)
hsh = lambda a, b, n: ((a * 7919) ^ (b * 104729) ^ (a * b * 31)) % n
chest = lambda f, t: ('chest[facing=%s,type=single,waterlogged=false]' % f, dict(id='minecraft:chest', LootTable='minecraft:chests/' + t))
FACE = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
BACK = dict(south='north', north='south', east='west', west='east')


class Floor:
    """One floor: k 0 is what one stands on, 1 to 8 the air, 9 the ceiling."""
    def __init__(self, V, n, wall, floor, top):
        self.V, self.y = V, -12 - 10 * n; self.x, self.z, self.r, self.a = V.xi, V.zi, V.r, V.t; self.q = np.maximum(abs(self.x), abs(self.z)); self.M = (self.q <= 46) & (self.r > 14.4)
        V.lay(self.y, self.q <= 48, floor); V.rise(self.q <= 46, self.y + 1, self.y + 8, 'air'); V.rise((self.q > 46) & (self.q <= 48), self.y + 1, self.y + 8, wall); V.lay(self.y + 9, self.q <= 48, top); self.way = (self.r < 21)

    def L(self, k, m, s): self.V.lay(self.y + k, m & self.M, s)
    def R(self, m, a, b, s): self.V.rise(m & self.M, self.y + a, self.y + b, s)
    def S(self, x, k, z, s, be=None):
        if max(abs(x), abs(z)) <= 46 and math.hypot(x, z) > 15: self.V.set(x, self.y + k, z, s, be)

    def booth(self, X, Z, w, d, f, wall, trim, glass, awn, goods, glow=WARM, h=5, shut=False):
        """A shop w each way from X and d deep behind Z (or the other way about), its front to f: a sill of trim, panes, a lit strip under a striped awning, shelves of its goods along the back."""
        dx, dz = FACE[f]; u = self.x - X if dz else self.z - Z; v = -((self.x - X) * dx + (self.z - Z) * dz); m = (abs(u) <= w) & (v >= 0) & (v <= d); rim = m & ((abs(u) == w) | (v == 0) | (v == d)); post = m & (abs(u) == w) & ((v == 0) | (v == d)); ins = m & ~rim; S = self.S
        self.L(0, m, trim); self.L(0, ins, 'spruce_planks'); self.R(rim, 1, h, wall); self.R(post, 1, h, trim); self.L(h + 1, m, trim); self.L(h + 2, rim, sb('dark_oak_planks' if '[' in trim else trim)); self.R(ins, 1, h, 'air'); self.L(h, ins & (u == 0) & (v % 3 == 2), glow); dr = w - 2
        fr = m & (v == 0) & (abs(u) < w); self.L(1, fr, trim); self.R(fr, 2, h - 2, glass if not shut else bars('x' if dz else 'z')); self.L(h - 1, fr, trim); self.L(h - 1, fr & (u % 2 == 0), glow); self.L(h, fr, trim); self.R(fr & (abs(u - dr) <= 0), 1, 3, 'air'); self.R(fr & (u == dr - 1), 1, 3, trim)
        sd = m & (abs(u) == w) & (v > 0) & (v < d); self.R(sd & (v % 3 == 2), 2, 3, glass); self.L(4, sd & (v % 3 == 2), trim); self.L(1, sd, trim); bk = m & (v == d) & (abs(u) < w); self.R(bk & (u % 4 == 0), 2, 3, trim); self.R(bk & (u % 4 == 2), 2, 3, ('%s_terracotta' % awn[1])); self.L(4, bk & (u % 4 == 2), glow)
        for o in (-1, -2): self.L(h if o == -1 else h, (abs(u) <= w) & (v == o) & (u % 2 == 0), sb('%s_planks' % awn[0]) if o == -2 else '%s_wool' % awn[1]); self.L(h, (abs(u) <= w) & (v == o) & (u % 2 != 0), sb('%s_planks' % awn[2]) if o == -2 else '%s_wool' % awn[3])
        at = lambda a, b: (X + (a if dz else -b * dx), Z + (a if dx else -b * dz))
        for a in range(-w + 1, w):                                      # the shelves, and a counter before them
            x, z = at(a, d - 1)
            for k in (1, 2, 3): S(x, k, z, goods[(a * 3 + k * 5 + X + Z) % len(goods)].replace('FACE', f))
            if d > 4 and a != dr and a != -w + 1: x, z = at(a, d - 3); S(x, 1, z, st('dark_oak_planks', BACK[f], 'top')); a % 3 == 1 and S(x, 2, z, ('candle[candles=3,lit=true,waterlogged=false]', 'flower_pot', 'decorated_pot[cracked=false,facing=%s,waterlogged=false]' % f)[(a + X) % 3])


def alley(V):
    """B1. Two lanes each way under brick vaults on iron beams: shops with striped awnings, washing over the street, crates, pipes, a gutter in the paving."""
    F = Floor(V, 0, 'bricks', 'cobbled_deepslate', 'bricks'); L, R, S, x, z = F.L, F.R, F.S, F.x, F.z; al = F.M
    L(0, al & (hsh(x // 2, z, 5) < 2), 'deepslate_tiles'); L(0, al & (hsh(x, z // 2, 11) == 0), 'mud_bricks'); g = (abs(abs(x) - 24) <= 0) | (abs(abs(z) - 24) <= 0); L(0, g, 'polished_deepslate'); L(0, g & ((x + z) % 7 == 0), 'waxed_oxidized_copper_grate[waterlogged=false]')
    w = wave(z, 8); L(8, al & (w > 2), 'bricks'); L(7, al & (w > 3), 'brick_wall' if False else 'bricks'); L(8, al & (w > 1) & (w <= 2), sb('bricks', 'top')); L(7, al & (w == 4), 'polished_deepslate'); L(8, al & (w == 0) & (x % 8 == 4), 'copper_bulb[lit=true,powered=false]'); L(8, al & (w == 0) & (x % 8 == 0), AMBER)
    L(6, al & (w == 4) & (x % 12 == 6), ax('stripped_spruce_log', 'x')); R(al & (w == 4) & (x % 24 == 12) & (F.r > 22), 1, 7, 'polished_deepslate')
    goods = ['barrel[facing=FACE,open=false]', 'bookshelf', 'chiseled_bookshelf[facing=FACE,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]', 'decorated_pot[cracked=false,facing=FACE,waterlogged=false]', 'loom[facing=FACE]', 'pumpkin', 'honeycomb_block']
    sites = [(-34, -28, 7, 7, 'south'), (-12, -28, 6, 7, 'south'), (12, -28, 7, 7, 'south'), (34, -28, 6, 7, 'south'), (-34, 28, 6, 7, 'north'), (-12, 28, 7, 7, 'north'), (12, 28, 6, 7, 'north'), (34, 28, 7, 7, 'north'), (-28, -7, 6, 7, 'east'), (28, -7, 6, 7, 'west'), (-28, 9, 6, 7, 'east'), (28, 9, 6, 7, 'west'),
             (-34, -46 + 7, 8, 7, 'north'), (-8, -39, 9, 7, 'north'), (20, -39, 9, 7, 'north')][:12]
    col = [('crimson', 'red', 'birch', 'white'), ('warped', 'cyan', 'birch', 'white'), ('bamboo', 'yellow', 'dark_oak', 'brown'), ('mangrove', 'orange', 'oak', 'black'), ('jungle', 'green', 'birch', 'white'), ('cherry', 'pink', 'dark_oak', 'purple')]
    for i, (X, Z, a, d, f) in enumerate(sites): F.booth(X, Z, a, d, f, ('mud_bricks', 'bricks', 'dark_oak_planks', 'cobbled_deepslate', 'stripped_spruce_wood[axis=y]')[i % 5], ('polished_deepslate', 'stripped_dark_oak_wood[axis=y]', 'polished_granite')[i % 3], ('orange', 'yellow', 'lime', 'light_blue')[i % 4] + '_stained_glass', col[i % 6], goods[i % 4:] + goods[:i % 4], (AMBER, WARM, ROSY)[i % 3], 4 + i % 2)
    for i in range(14):                                                 # the washing, from wall to wall
        Z = (-22, 22, -42, 42)[i % 4]; X = -42 + i * 6
        for a in range(5): S(X + a, 6, Z, 'chain[axis=x,waterlogged=false]'); a % 4 and S(X + a, 5, Z, ('white', 'light_gray', 'red', 'light_blue', 'yellow')[(i + a) % 5] + '_wool')
    for i in range(40):                                                 # crates and barrels in the corners, against the walls
        b = i * 2.399; X, Z = round((40 + i % 6) * math.cos(b) * 1.15), round((40 + i % 6) * math.sin(b) * 1.15)
        if F.V.get(X, F.y + 1, Z) == 'air': S(X, 1, Z, ('barrel[facing=up,open=false]', 'composter[level=0]', 'hay_block[axis=y]', 'stripped_spruce_wood[axis=y]')[i % 4]); i % 3 == 0 and S(X, 2, Z, (lamp(), 'barrel[facing=east,open=false]', 'cauldron')[i // 3 % 3])
    for o in (-45, 45): L(6, z == o, 'waxed_cut_copper'); L(6, x == o, 'waxed_cut_copper'); L(4, (z == o) & (x % 9 < 7), 'waxed_oxidized_copper')
    write(V, 'SHADOW', 47 - 1, F.y + 2, 0, 'west', 'redstone_lamp[lit=true]', 'black_concrete', 1, 1); return F


def pawn(V):
    """B2. A ring of pawnshops behind bars, three gilded balls before each; old boards, timbers and braces; islands of things nobody came back for."""
    F = Floor(V, 1, 'deepslate_bricks', 'spruce_planks', 'dark_oak_planks'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r
    L(0, (x % 6 == 0) | (z % 6 == 0), 'stripped_dark_oak_wood[axis=y]'); ring = (q >= 26) & (q <= 32); L(0, ring, 'polished_andesite'); L(0, ring & ((q == 26) | (q == 32)), 'polished_deepslate'); L(0, ring & (q == 29) & ((x + z) % 4 == 0), 'gilded_blackstone')
    b = x % 10 == 5; R(b & F.M, 8, 8, 'stripped_spruce_log[axis=z]'); L(8, (z % 10 == 5) & ~b, 'stripped_spruce_log[axis=x]'); po = b & (z % 10 == 5) & ((q == 25) | (q == 35)) & (r > 22); R(po, 1, 7, 'stripped_spruce_wood[axis=y]')
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)): L(7, np.roll(po, (dz, dx), (0, 1)) & ~po, st('spruce_planks', {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(dx, dz)], 'top'))
    l = (x % 10 == 0) & (z % 10 == 0); L(8, l, chain); L(7, l, lamp(True)); L(8, (x % 10 == 0) & (z % 10 == 5) & (q > 33), chain)
    goods = ['decorated_pot[cracked=false,facing=FACE,waterlogged=false]', 'raw_gold_block', 'chiseled_bookshelf[facing=FACE,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]', 'barrel[facing=FACE,open=false]', 'waxed_weathered_copper', 'jukebox[has_record=false]', 'amethyst_block', 'lodestone', 'note_block']
    i = 0
    for f in ('south', 'north', 'east', 'west'):
        dx, dz = FACE[f]
        for a in (-26, -9, 9, 26):
            X, Z = (a, -38 * dz) if dz else (-38 * dx, a); F.booth(X, Z, 7, 7, f, ('deepslate_tiles', 'dark_oak_planks', 'brown_terracotta')[i % 3], ('polished_blackstone_bricks', 'stripped_dark_oak_wood[axis=y]')[i % 2], G('brown'), (('dark_oak', 'brown', 'spruce', 'black'), ('crimson', 'red', 'dark_oak', 'black'), ('warped', 'green', 'spruce', 'brown'))[i % 3], goods[i % 7:] + goods[:i % 7], (WARM, AMBER)[i % 2], 5, True)
            for (u, k) in ((-1, 4), (1, 4), (0, 3)): X2, Z2 = X + (u + 5 if dz else 3 * dx), Z + (u + 5 if dx else 3 * dz); S(X2, k, Z2, GOLD); k == 4 and [S(X2, j, Z2, chain) for j in range(5, 9)]
            i += 1
    for i in range(16):                                                 # what was left in pledge: heaps with a lamp on top
        b = i * TAU / 16 + .2; X, Z = round(21.5 * math.cos(b)), round(21.5 * math.sin(b)); t = i % 4
        if abs(math.sin(2 * b)) > .93: continue
        for (a, c) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): S(X + a, 1, Z + c, [['anvil[facing=east]', 'barrel[facing=up,open=false]', 'smithing_table', 'chiseled_copper', 'lectern[facing=south,has_book=false,powered=false]'], ['bookshelf', 'loom[facing=south]', 'note_block', 'cartography_table', 'barrel[facing=south,open=false]'], ['copper_block', 'raw_copper_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]', 'waxed_exposed_cut_copper', 'cauldron'], ['brown_wool', 'white_wool', 'red_wool', 'hay_block[axis=x]', 'decorated_pot[cracked=false,facing=south,waterlogged=false]']][t][abs(a * 2 + c) % 5 if a >= 0 else 3])
        S(X, 2, Z, lamp()) if i % 2 else S(X, 2, Z, 'decorated_pot[cracked=false,facing=west,waterlogged=false]')
    return F


def theatre(V):
    """B3. The stage takes the whole north side, red and gold; benches in bows before it, boxes along the walls; behind them stand the presses, and the notes hang up to dry."""
    F = Floor(V, 2, 'red_concrete', 'dark_oak_planks', 'dark_oak_planks'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r
    L(0, (x // 3 + z // 3) % 2 == 0, 'red_concrete'); u, v = wave(x, 8), wave(z, 8); L(8, (u == 4) | (v == 4), GOLD); L(9, np.maximum(u, v) <= 2, 'red_concrete'); L(9, (u + v) == 2, GOLD); L(9, (u + v) == 0, WARM); L(8, ((x + 4) % 8 == 0) & ((z + 4) % 8 == 0) & False, down); L(8, (np.maximum(u, v) == 3), sb('dark_oak_planks', 'top'))
    s = z <= -30; hw = 34; R(s & (abs(x) <= hw), 1, 1, 'dark_oak_planks'); L(1, (z == -30) & (abs(x) <= hw), GOLD); L(1, (z == -31) & (abs(x) <= hw) & (x % 3 == 0), WARM); R(s & (abs(x) > hw) & (z < -31), 1, 8, 'red_concrete'); R((z == -31) & (abs(x) > hw) & (abs(x) < hw + 4), 1, 8, GOLD)
    for k in range(2, 9):                                               # the cloth drawn to both sides, a valance over all, and the painted back: a sun over hills of coins
        e = hw - 3 - max(0, 6 - k) * 1.2; c = s & (abs(x) <= hw) & (z >= -34) & (z <= -32) & (abs(x) > e); L(k, c & ((abs(x) + (z + 34)) % 3 != 0), 'red_wool'); L(k, c & ((abs(x) + z + 34) % 3 == 0), 'red_concrete'); k == 4 and L(k, c & (abs(x) < e + 3), GOLD)
        b = (z == -45) & (abs(x) <= hw); d = np.hypot(x * .8, k - 2); hill = k - 2 < 2.2 + 1.6 * np.sin(x * .28) + np.sin(x * .11 + 1); L(k, b, G('orange')); L(k, b & (d > 8), G('red')); L(k, b & (d > 16), G('purple')); L(k, b & (d < 4.5), G('yellow')); L(k, b & hill, 'raw_gold_block'); L(k, b & hill & ((x + k) % 3 == 0), GOLD); L(k, (z == -46) & (abs(x) <= hw), COOL)
    L(8, (abs(x) <= hw) & (z == -32) & (x % 4 != 0), 'red_wool'); L(7, (abs(x) <= hw) & (z == -32) & (wave(x, 8) < 3), 'red_wool'); L(6, (abs(x) <= hw) & (z == -32) & (wave(x, 8) < 1), GOLD); L(8, (abs(x) <= hw) & (z == -37) & (x % 3 == 0), COOL)
    for (X, c) in ((-16, 'S'), (0, 'H'), (16, 'D')):                    # three great notes on easels
        for a in range(-4, 5):
            for k in range(2, 7): S(X + a, k, -40, GOLD if abs(a) == 4 or k in (2, 6) else 'lime_terracotta' if abs(a) > 1 else 'green_terracotta' if k != 4 else GOLD)
    d = np.hypot(x, z + 30); seat = (d > 12) & (d < 62) & (z > -24) & (z < 27) & (abs(x) < 38) & (np.floor(d) % 3 == 0) & (abs(x) > 2) & (r > 18) & (abs(abs(x) - 20) > 1); L(1, seat, st('crimson_planks', 'south')); L(1, seat & (np.floor(x) % 6 == 0), 'dark_oak_planks')
    bx = (abs(x) >= 40) & (z > -28) & (z < 28); R(bx & (z % 8 == 4), 1, 8, 'dark_oak_planks'); L(4, bx, 'dark_oak_planks'); R(bx & (abs(x) == 40) & (z % 8 != 4), 5, 5, 'red_wool'); L(4, bx & (abs(x) == 40), GOLD); L(8, bx & (abs(x) == 40) & (z % 8 != 4), 'red_wool'); L(3, bx & (abs(x) == 43) & (z % 8 == 0), WARM); L(1, bx & (abs(x) == 44) & (z % 8 != 4), st('crimson_planks', 'west')); L(8, bx & (abs(x) == 43) & (z % 8 == 0), WARM)
    R((z == 29) & (abs(x) > 4) & (abs(x) % 7 != 0), 1, 7, G('red')); R((z == 29) & (abs(x) > 4) & (abs(x) % 7 == 0), 1, 8, GOLD); L(8, z == 29, GOLD)
    for X in (-36, -24, -12, 12, 24, 36):                               # the presses: a bed, rollers of paper, a screw, lamps; the notes on lines over them
        for a in range(-3, 4):
            for c in range(3): S(X + a, 1, 35 + c, 'iron_block' if abs(a) == 3 else 'polished_deepslate'); S(X + a, 2, 35 + c, 'piston[extended=false,facing=down]' if a == 0 else 'white_wool' if a in (-2, 2) else 'green_carpet' if abs(a) == 1 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        for c in range(3): S(X, 3, 35 + c, 'iron_block'); S(X, 4, 35 + c, 'chiseled_copper' if c != 1 else 'copper_bulb[lit=true,powered=false]')
        for a in range(-4, 5): S(X + a, 7, 41, 'chain[axis=x,waterlogged=false]'); a % 2 == 0 and S(X + a, 6, 41, 'lime_wool'); S(X + a, 7, 44, 'chain[axis=x,waterlogged=false]'); a % 2 and S(X + a, 6, 44, 'green_wool')
        S(X + 5, 1, 44, *chest('north', 'woodland_mansion')) if X % 24 == 0 else S(X + 5, 1, 44, 'barrel[facing=up,open=false]')
    return F


def maze(V):
    """B4. A true maze (every place can be reached, a quarter of its dead ends opened): four quarters, four suits, four colours; lamps on the crossings, four small rooms."""
    import random
    F = Floor(V, 3, 'polished_blackstone_bricks', BLK, 'black_concrete'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r; rnd = random.Random(7); N, P = 18, 5; c0 = -45
    mid = lambda i: c0 + i * P + 2; free = {(i, j) for i in range(N) for j in range(N) if math.hypot(mid(i), mid(j)) > 19.5}; rooms = [(4, 4), (13, 4), (4, 13), (13, 13)]; op = set(); seen = {(0, 0)}; path = [(0, 0)]
    nb = lambda c: [(c[0] + a, c[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + a, c[1] + b) in free]
    while path:
        w = [n for n in nb(path[-1]) if n not in seen]
        if w: n = rnd.choice(w); op.add(frozenset((path[-1], n))); seen.add(n); path.append(n)
        else: path.pop()
    for c in sorted(free):
        if sum(frozenset((c, n)) in op for n in nb(c)) == 1 and rnd.random() < .6: op.add(frozenset((c, rnd.choice([n for n in nb(c) if frozenset((c, n)) not in op]))))
        for (i, j) in rooms:
            if abs(c[0] - i) <= 1 and abs(c[1] - j) <= 1: [op.add(frozenset((c, n))) for n in nb(c) if abs(n[0] - i) <= 1 and abs(n[1] - j) <= 1]
    assert len(seen) == len(free), (len(seen), len(free))
    Wl = np.zeros_like(F.M)
    for (i, j) in free:
        X, Z = c0 + i * P, c0 + j * P
        for (a, b) in ((1, 0), (0, 1)):
            if (i + a, j + b) in free and frozenset(((i, j), (i + a, j + b))) not in op: Wl |= (x == X + P - 1 if a else (x >= X - 1) & (x <= X + P - 1)) & (z == Z + P - 1 if b else (z >= Z - 1) & (z <= Z + P - 1))
    Wl &= (r > 20); quarter = (x > 0).astype(int) + 2 * (z > 0).astype(int); joint = Wl & (wave(x + 46, P) == 0) & (wave(z + 46, P) == 0)
    for i, (a, b, g, l, f) in enumerate((('red_concrete', 'red_nether_bricks', 'red', ROSY, 'red_terracotta'), ('green_concrete', 'dark_prismarine', 'lime', GREEN, 'green_terracotta'), ('purple_concrete', 'purpur_block', 'magenta', PINK, 'purple_terracotta'), ('blue_concrete', 'warped_planks', 'light_blue', COOL, 'blue_terracotta'))):
        k = Wl & (quarter == i); L(0, (quarter == i) & ((x + z) % 2 == 0), f); R(k, 1, 6, a); L(1, k, BLK); L(6, k, GOLD); R(k & (wave(x, 5) + wave(z, 5) <= 2), 3, 4, G(g)); L(5, k & ((x + z) % 4 == 0), b); L(2, k & ((x + z) % 4 == 2), b); t = (quarter == i) & joint; R(t, 1, 6, BLK); L(7, t, l); L(8, (quarter == i) & (wave(x + 43, 10) == 0) & (wave(z + 43, 10) == 0), chain); L(7, (quarter == i) & (wave(x + 43, 10) == 0) & (wave(z + 43, 10) == 0) & ~Wl, l)
        L(9, (quarter == i) & (hsh(x, z, 23) == 0), l); L(9, (quarter == i) & (wave(x + 43, P) == 0) & (wave(z + 43, P) == 0), l)   # (a lamp over every place of it)
    for n, (i, j) in enumerate(rooms):                                  # in each room a dais with the suit's stone and something to find
        X, Z = mid(i), mid(j); m = np.maximum(abs(x - X), abs(z - Z)); L(0, m <= 4, GOLD); L(0, m <= 3, 'black_concrete' if n % 2 else 'white_concrete'); L(1, m <= 1, BLK); S(X, 1, Z, (ROSY, GREEN, PINK, COOL)[n]); S(X, 2, Z, *chest('south', 'simple_dungeon')); [S(X + a, 1, Z + b, 'barrel[facing=up,open=false]') for a, b in ((-4, -4), (4, 4))]
    return F


def dice(V):
    """B5. A cloister all of white stone: columns in rows, groined vaults between them, a chequered floor, still pools; six dice taller than a man, one to six."""
    F = Floor(V, 4, QZ, QZ, QZ); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r; L(0, (x + z) % 2 == 0, 'black_concrete'); L(0, (wave(x, 12) == 6) | (wave(z, 12) == 6), GOLD); u, v = 6 - wave(x, 12), 6 - wave(z, 12); cl = (u <= 0) & (v <= 0) & (r > 21)   # the columns at 6 + 12 n
    near = r > 20
    for k in (6, 7, 8): w = {6: 1, 7: 2, 8: 3}[k]; L(k, near & (np.minimum(u, v) <= (0 if k < 8 else 1)) & (np.maximum(u, v) <= w + (k == 8) * 1), QZ); L(k, near & (np.minimum(u, v) == 0) & (np.maximum(u, v) == w), 'quartz_bricks')
    L(8, near & (u == v), 'quartz_bricks'); L(8, near & (np.minimum(u, v) == 0), 'quartz_bricks'); R(cl, 1, 7, 'quartz_pillar[axis=y]'); L(1, (np.maximum(u, v) <= 1) & near, sb(QZ)); L(1, cl, 'chiseled_quartz_block'); L(6, cl, GOLD); ro = near & (u == 6) & (v == 6); L(9, near & (np.minimum(u, v) >= 5), COOL); L(9, ro, GOLD); L(8, ro, chain); L(7, ro, lamp(True))
    for i in range(6):
        b = i * TAU / 6; X, Z = round(round(33 * math.cos(b) / 12) * 12), round(round(33 * math.sin(b) / 12) * 12); m = np.maximum(abs(x - X), abs(z - Z)); red = i % 2; a_, b_ = ('red_concrete', 'white_concrete') if red else ('white_concrete', 'black_concrete'); L(0, m <= 4, 'blue_concrete' if False else BLK); L(0, m == 4, GOLD); R(m <= 2, 1, 5, a_); [L(k, m <= 2 if k in (1, 5) else m < 0, a_) for k in (1, 5)]
        P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, -1), (1, -1), (-1, 0), (1, 0)]}
        for (e, n) in (((1, 0), i + 1), ((-1, 0), 6 - i), ((0, 1), (i + 2) % 6 + 1), ((0, -1), 6 - (i + 2) % 6)):
            for (p, k) in P[n]: S(X + e[0] * 2 + (p if e[1] else 0), 3 + k, Z + e[1] * 2 + (p if e[0] else 0), b_)
        for (p, k) in P[(i + 4) % 6 + 1]: S(X + p, 5, Z + k, b_)
    pool = near & (q > 24) & (wave(x + 6, 24) <= 3) & (wave(z + 6, 24) <= 3) & (np.minimum(u, v) > 1); L(0, pool, 'light_blue_stained_glass'); w = (q > 44); L(4, w & (np.minimum(wave(x, 12), wave(z, 12)) == 0), COOL); R((q == 46) & (np.minimum(np.where(abs(x) == 46, wave(z, 12), wave(x, 12)), 9) <= 2), 1, 5, G('light_blue')); R((q == 46) & (np.where(abs(x) == 46, wave(z, 12), wave(x, 12)) == 3), 1, 6, GOLD)
    return F


def inverted(V):
    """B6. The ceiling is a town: its street, its lit houses, its palms and its great wheel hang head down; what one walks on is the night sky, with the same town mirrored in it as glass."""
    F = Floor(V, 5, 'black_concrete', 'black_concrete', 'gray_concrete'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r; s = hsh(x, z, 31); L(0, s == 0, COOL); L(0, s == 9, PINK); L(0, s == 17, 'purple_concrete'); road = (wave(x, 16) <= 2) | (wave(z, 16) <= 2)
    L(9, road, 'black_concrete'); L(9, (wave(x, 16) == 0) & (z % 4 < 2) | (wave(z, 16) == 0) & (x % 4 < 2), 'white_concrete'); L(9, ~road & ((wave(x, 16) == 3) | (wave(z, 16) == 3)), 'smooth_stone'); L(0, road, 'deepslate_tiles'); L(0, (wave(x, 16) == 0) & (z % 4 < 2) | (wave(z, 16) == 0) & (x % 4 < 2), G('white'))
    W = ['magenta_concrete', 'cyan_concrete', 'orange_concrete', 'yellow_concrete', 'pink_concrete', 'light_blue_concrete', 'purple_concrete', 'lime_concrete']; n = 0
    for X in range(-40, 41, 16):
        for Z in range(-40, 41, 16):
            if math.hypot(X, Z) < 24: continue
            m = np.maximum(abs(x - X), abs(z - Z)); h = 2 + (X * 5 + Z * 3) // 8 % 3; w = W[n % 8]; g = w[:-9]; n += 1; e = abs(x - X) + abs(z - Z)
            if n % 7 == 3:                                              # a palm, head down
                for k in range(3): S(X, 8 - k, Z, 'jungle_log[axis=y]')
                for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)): [S(X + a * i, 6 if i < 3 else 7, Z + b * i, 'jungle_leaves[distance=1,persistent=true,waterlogged=false]') for i in range(1, 4)]
                continue
            R(m <= 4, 9 - h, 8, w); R((m == 4) & (np.minimum(abs(x - X), abs(z - Z)) % 2 == 1), 9 - h, 8, WARM if n % 2 else COOL); L(8 - h + 1, m <= 4, QZ); L(8 - h, m <= 1, w); S(X, 8 - h, Z, GOLD); S(X, 7 - h, Z, down)
            L(0, (m == 4), G(g)); L(0, (m < 4) & (e % 3 == 0), G(g)); L(0, (m == 4) & ((x + z) % 4 == 0), WARM if n % 2 else COOL)   # the house in the mirror
    for i in range(24):                                                 # lamps that stand where they ought to hang, tables that hang where they ought to stand
        b = i * TAU / 24 + .13; X, Z = round(21 * math.cos(b)), round(21 * math.sin(b))
        if abs(math.sin(2 * b)) > .9: continue
        if i % 2: [S(X, k, Z, chain) for k in (1, 2)]; S(X, 3, Z, GOLD); [S(X + a, 3, Z + c, up) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        else: S(X, 8, Z, 'dark_oak_planks'); S(X, 7, Z, sb('dark_oak_planks', 'top')); [S(X + a, 8, Z + c, st('crimson_planks', 'south', 'top')) for a, c in ((2, 0), (-2, 0))]
    a = np.degrees(F.a) % 360; k = np.floor(a / (360 / 37)).astype(int); w = (r > 15) & (r < 20); L(9, w, 'red_concrete'); L(9, w & (k % 2 == 0), 'black_concrete'); L(9, w & (k == 0), 'green_concrete'); L(9, (r >= 19) & (r < 20.5), GOLD)
    for o in (1, -1): R((q == 46) & (wave(x + z * o, 16) == 0), 1, 8, 'purple_stained_glass')
    R((q == 46) & (np.where(abs(x) == 46, z, x) % 8 == 0), 1, 8, 'crying_obsidian'); L(1, q == 46, PINK); return F


def vault(V):
    """B7. Steel ribs, rivets, a door of steel as round as the room is high in the middle of each wall; cages with what was won, rails about them, a counting table."""
    F = Floor(V, 6, 'iron_block', 'polished_deepslate', 'polished_deepslate'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r; L(0, (x % 4 == 0) | (z % 4 == 0), 'deepslate_tiles'); L(0, (q == 23) | (q == 40), 'yellow_concrete'); L(0, ((q == 23) | (q == 40)) & ((x + z) % 4 < 2), 'black_concrete'); b = (x % 8 == 4) | (z % 8 == 4); L(8, b, 'iron_block'); L(7, (x % 8 == 4) & (z % 8 == 4), 'waxed_copper_block'); L(9, (x % 8 == 0) & (z % 8 == 0), COOL); L(9, (x % 8 == 0) & (abs(z % 8 - 4) == 3), COOL)
    e = np.where(abs(x) >= 45, z, x); w = q >= 45; R((q == 46) & (e % 8 == 4), 1, 8, 'polished_deepslate'); R((q == 45) & (e % 8 == 4), 1, 8, 'waxed_cut_copper'); L(4, (q == 46) & (e % 2 == 0), 'chiseled_copper')
    for f, (dx, dz) in FACE.items():                                    # the four round doors
        u = x if dz else z; v = (x * dx + z * dz)
        for k in range(1, 9): d = np.hypot(u, k - 4.5); D = (v >= 44) & (v <= 46) & (d < 4.4); L(k, D, 'iron_block'); L(k, D & (d > 3.4), 'waxed_copper_block'); L(k, D & (v == 44) & (d < 1.2), GOLD); L(k, D & (v == 44) & (d >= 1.2) & (d <= 3.4) & ((abs(u) < .6) | (abs(k - 4.5) < .6)), 'polished_blackstone'); L(k, (v == 43) & (d > 1) & (d < 2.2), 'chain[axis=y,waterlogged=false]')
    things = [(GOLD, 'raw_gold_block'), ('emerald_block', GOLD), ('diamond_block', 'iron_block'), ('raw_gold_block', 'gilded_blackstone'), ('amethyst_block', 'purpur_block'), ('copper_block', 'raw_copper_block'), (GOLD, 'emerald_block'), ('lapis_block', GOLD)]
    for i, (X, Z) in enumerate([(-32, -32), (0, -32), (32, -32), (32, 0), (32, 32), (0, 32), (-32, 32), (-32, 0)]):
        u, v = abs(x - X), abs(z - Z); m = np.maximum(u, v); L(0, m <= 6, 'iron_block'); L(0, m <= 5, 'black_concrete'); R((m == 6) & (v == 6), 1, 7, bars('x')); R((m == 6) & (u == 6), 1, 7, bars('z')); R((u == 6) & (v == 6), 1, 8, 'iron_block'); L(8, m <= 6, sb('polished_deepslate', 'top')); L(8, m <= 1, WARM); L(4, m == 6, 'iron_block')
        for k in range(1, 5): h = (x * 3 + z * 7 + i) % 4; L(k, (u + v <= 7 - k * 1.5) & ((h != 0) | (k == 1)), things[i][0]); L(k, (u + v <= 7 - k * 1.5) & (h == 1), things[i][1])
        dx, dz = -np.sign(X), -np.sign(Z)
        if X and Z: dz = 0
        gate = (m == 6) & ((x - X == 6 * dx) & (v <= 1) if dx and not dz else (z - Z == 6 * dz) & (u <= 1)); R(gate, 1, 3, 'air'); [S(X + a, 1, Z + b, *chest('south', ('woodland_mansion', 'bastion_treasure', 'abandoned_mineshaft')[i % 3])) for a, b in ((4, 4),)]; [S(X + a, 1, Z + b, 'barrel[facing=up,open=false]') for a, b in ((-4, 4), (4, -4), (-4, -4))]
    rl = lambda s: 'rail[shape=%s,waterlogged=false]' % s; L(1, (abs(z) == 23) & (abs(x) < 23), rl('east_west')); L(1, (abs(x) == 23) & (abs(z) < 23), rl('north_south')); [S(a * 23, 1, b * 23, rl({(1, 1): 'north_west', (-1, 1): 'north_east', (1, -1): 'south_west', (-1, -1): 'south_east'}[(a, b)])) for a in (-1, 1) for b in (-1, 1)]
    for (X, Z) in ((-16, -41), (16, -41), (-16, 41), (16, 41), (-41, -16), (-41, 16), (41, -16), (41, 16)):   # the counting tables, and racks of notes
        al = abs(Z) > abs(X)
        for a in range(-3, 4): px, pz = (X + a, Z) if al else (X, Z + a); S(px, 1, pz, 'polished_blackstone'); S(px, 2, pz, ('lime_carpet', 'heavy_weighted_pressure_plate[power=0]', 'light_weighted_pressure_plate[power=0]', 'green_carpet')[a % 4]); abs(a) == 3 and S(px, 3, pz, 'air'); abs(a) == 2 and S(px, 2, pz, lamp())
    return F


def halt(V):
    """B8. A station that stands on no plan: two platforms under a tiled vault, tiers of seats behind them, a train that never left, black cards on the signs. The rails end in the dark on both sides."""
    F = Floor(V, 7, 'quartz_bricks', 'polished_andesite', 'quartz_bricks'); L, R, S, x, z, q, r = F.L, F.R, F.S, F.x, F.z, F.q, F.r; az = abs(z); L(0, (x // 2 + z // 2) % 2 == 0, 'smooth_stone'); tr = (az >= 23) & (az <= 28); L(0, (az == 22) | (az == 29), 'yellow_concrete'); L(0, (az == 21) | (az == 30), QZ)
    for k in (0, -1): L(k, tr, 'air')
    L(-2, (az >= 22) & (az <= 29), 'gravel'); L(-2, tr & (x % 3 == 0), 'spruce_planks'); R((az == 22) | (az == 29), -1, -1, 'polished_blackstone_bricks'); L(-3, (az >= 22) & (az <= 29), 'stone'); L(-1, tr & ((az == 24) | (az == 27)), 'rail[shape=east_west,waterlogged=false]')
    c = az - 25.5                                                       # a tiled vault over each pair of rails, a flat bay over the middle
    for k in (6, 7, 8): w = {6: 11.5, 7: 10.5, 8: 8.5}[k]; m = (abs(c) > w) & (abs(c) < 13) & (az > 11); L(k, m & (r > 20), 'quartz_bricks'); L(k, m & (r > 20) & (x % 12 == 0), 'purple_concrete')
    L(9, x % 12 == 0, 'purple_concrete'); L(9, (az == 21) & (x % 4 < 3) | (az == 30) & (x % 4 < 3), COOL); L(9, (az < 10) & (x % 8 == 4) & (z % 4 == 0), PINK); p = (x % 12 == 6) & (az == 19) & (r > 21); R(p, 1, 8, BLK); R(p, 2, 6, 'purple_terracotta'); L(7, p, GOLD); L(1, p, GOLD)
    for t in range(3): m = (az >= 36 + 3 * t) & (x % 23 != 0); R(m, 1, t + 1, BLK); L(t + 1, m & (az == 36 + 3 * t), 'purpur_block'); L(t + 2, m & (az == 37 + 3 * t), 'air'); [L(t + 2, m & (z == s * (37 + 3 * t)), st('crimson_planks', 'south' if s > 0 else 'north')) for s in (-1, 1)]   # the seats, looking on the rails
    for t in range(3): m = (az >= 36 + 3 * t) & (x % 23 == 0); R(m, 1, t + 1, BLK); L(t + 1, m, GOLD)
    for s in (-1, 1): R((x == s * 46) & tr, -1, 5, 'black_concrete'); R((x == s * 46) & ((az == 22) | (az == 29)), 1, 6, GOLD); L(6, (x == s * 46) & (az >= 22) & (az <= 29), GOLD); [S(s * 45, 3, b * d, ROSY) for b in (-1, 1) for d in (23, 28)]
    for (s, X0, X1, col, tr2) in ((1, -38, 2, 'waxed_oxidized_cut_copper', 'waxed_oxidized_copper'), (-1, 8, 38, 'waxed_cut_copper', 'waxed_exposed_copper')):   # the train, doors open to both platforms
        zz = z * s; m = (x >= X0) & (x <= X1) & (zz >= 23) & (zz <= 28); e = m & ((zz == 23) | (zz == 28) | (x == X0) | (x == X1)); lx = (x - X0) % 10; L(-1, m, 'polished_blackstone'); L(0, m, tr2); L(0, m & ~e, 'spruce_planks'); R(e, 1, 4, col); L(5, m, tr2); L(6, m & (zz > 23) & (zz < 28), sb('waxed_oxidized_cut_copper')); R(m & ~e, 1, 4, 'air'); R(e & (lx > 1) & (lx < 9) & (lx != 5), 2, 3, G('yellow')); R(e & (lx == 5) & (zz > 22) & ((zz == 23) | (zz == 28)), 1, 3, 'air')
        R(e & ((x == X0) | (x == X1)) & (zz > 24) & (zz < 27), 2, 3, G('black')); L(1, e & ((x == X0) | (x == X1)) & ((zz == 24) | (zz == 27)), WARM); L(4, e & (lx % 2 == 0), GOLD); L(4, m & ~e & (zz == 25) & (lx == 5), chain); L(3, m & ~e & (zz == 25) & (lx == 5), lamp(True)); [L(1, m & ~e & (z == s * d) & (lx > 1) & (lx < 9) & (lx != 5), st('crimson_planks', f)) for d, f in ((24, 'north' if s > 0 else 'south'), (27, 'south' if s > 0 else 'north'))]
        for X in range(X0 + 10, X1, 10): R(m & (x == X) & ((zz == 24) | (zz == 27)), 1, 4, col)
    for X in (-30, -10, 10, 30):                                        # signs, benches, a kiosk shut long ago
        for s in (-1, 1):
            for a in range(-3, 4): S(X + a, 6, s * 17, BLK if abs(a) < 3 else GOLD); S(X + a, 5, s * 17, BLK if abs(a) < 3 else GOLD)
            S(X, 6, s * 17, COOL); S(X - 3, 7, s * 17, chain); S(X + 3, 7, s * 17, chain); S(X - 3, 8, s * 17, chain); S(X + 3, 8, s * 17, chain)
            for a in (-1, 0, 1): S(X + a + 5, 1, s * 32, st('dark_oak_planks', 'south' if s > 0 else 'north'))
            S(X + 8, 1, s * 32, 'cauldron'); S(X - 6, 1, s * 33, 'barrel[facing=up,open=false]'); S(X - 6, 2, s * 33, lamp(False, True))
    for s in (-1, 1): F.booth(s * 38, s * -4, 5, 7, 'west' if s > 0 else 'east', 'purple_terracotta', BLK, G('magenta'), ('crimson', 'purple', 'dark_oak', 'black'), ['bookshelf', 'barrel[facing=FACE,open=false]', 'decorated_pot[cracked=false,facing=FACE,waterlogged=false]'], PINK, 5, True); S(s * 42, 1, s * -2, *chest('west' if s > 0 else 'east', 'end_city_treasure')); write(V, 'B8', s * 46, F.y + 2, s * 12, 'west' if s > 0 else 'east', PINK, 'black_concrete', 1, 1)
    return F


ALL = (alley, pawn, theatre, maze, dice, inverted, vault, halt)


def floors(V):
    return [f(V) for f in ALL]
