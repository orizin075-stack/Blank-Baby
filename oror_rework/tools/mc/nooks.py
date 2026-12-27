"""nooks.py (r114, the user: "なんか余白多すぎん"): what stands in the gaps of a town. Seen from straight above two fifths of it lay bare. Between the houses, seven across: a kitchen garden, a shed, a stall, a well, a little square, a great tree with a seat about it;
five across: a tree in its frame, a bed of flowers with a lamp, the winter's wood, a trough and hay. Each in its own country's wood, stone, cloth and flowers; all paved to the edge, so that they and the alleys between them (realm/Works, yard) make one ground."""
import importlib
from townkit import *  # noqa: F401,F403
from squares import MOD
import canopy
from culture import hut
from gardens import GRASS

Z = 24
OF = {  # tree, its height, flowers, crops, bed of earth, cloths
    'folk': ('oak', 5, ('red_tulip', 'allium', 'oxeye_daisy', 'cornflower', 'pink_tulip'), ('wheat[age=7]', 'carrots[age=7]', 'beetroots[age=3]'), GRASS, ('red_wool', 'white_wool')),
    'folk_wa': ('pine', 6, ('azalea', 'fern', 'lily_of_the_valley', 'fern'), ('potatoes[age=7]', 'wheat[age=7]', 'carrots[age=7]'), 'moss_block', ('blue_wool', 'white_wool')),
    'folk_heian': ('cherry', 5, ('lily_of_the_valley', 'fern', 'cornflower', 'allium'), ('wheat[age=7]', 'potatoes[age=7]', 'wheat[age=7]'), 'moss_block', ('white_wool', 'purple_wool')),
    'folk_kara': ('cherry', 5, ('red_tulip', 'orange_tulip', 'pink_tulip', 'allium'), ('wheat[age=7]', 'potatoes[age=7]', 'beetroots[age=3]'), GRASS, ('red_wool', 'yellow_wool')),
    'folk_sand': ('palm', 7, ('orange_tulip', 'dandelion', 'poppy'), ('wheat[age=7]', 'beetroots[age=3]', 'carrots[age=7]'), GRASS, ('orange_wool', 'white_wool')),
    'folk_terra': ('acacia', 5, ('orange_tulip', 'dandelion', 'poppy'), ('potatoes[age=7]', 'wheat[age=7]', 'beetroots[age=3]'), 'coarse_dirt', ('red_wool', 'yellow_wool')),
    'folk_snow': ('spruce', 7, ('blue_orchid', 'white_tulip', 'cornflower'), ('potatoes[age=7]', 'beetroots[age=3]', 'carrots[age=7]'), 'podzol', ('red_wool', 'white_wool')),
    'folk_jungle': ('palm', 7, ('blue_orchid', 'orange_tulip', 'allium', 'dandelion'), ('wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]'), GRASS, ('green_wool', 'yellow_wool')),
    'dark': ('dark_oak', 5, ('allium', 'crimson_roots', 'dead_bush'), ('beetroots[age=3]', 'potatoes[age=7]', 'beetroots[age=3]'), 'podzol', ('purple_wool', 'black_wool')),
    'dark_ash': ('crimson', 5, ('crimson_fungus', 'crimson_roots'), ('beetroots[age=3]', 'potatoes[age=7]', 'beetroots[age=3]'), 'crimson_nylium', ('red_wool', 'orange_wool')),
    'dark_ice': ('spruce', 7, ('blue_orchid', 'white_tulip'), ('potatoes[age=7]', 'beetroots[age=3]', 'potatoes[age=7]'), 'snow_block', ('cyan_wool', 'white_wool'))}

EAST = ('folk_wa', 'folk_heian')


def lantern_of_stone(n, a, b):
    for y, s in ((1, 'polished_andesite'), (2, 'andesite_wall'), (3, lantern()), (4, 'smooth_stone_slab[type=bottom,waterlogged=false]')): n.at(a, y, b, s)


class Nook:
    def __init__(self, P, nm, r, seed):
        self.k = k = importlib.import_module(MOD[P['dir']]).H(nm, P, seed); self.g, self.r, self.P = k.g, r, k.P; self.tree_, self.th, self.fl, self.crops, self.soil, self.cl = OF[P['dir']]
        for a in range(-r, r + 1):
            for b in range(-r, r + 1): self.g.set(C + a, 0, Z + b, '#pave'); k.floors[(C + a, Z + b)] = 0

    def at(self, a, y, b, s, be=None): self.g.set(C + a, y, Z + b, s, be) if be else self.g.set(C + a, y, Z + b, s)

    def bed(self, a0, b0, a1, b1, what=None, dens=.85, rim=None):
        """Earth in the paving, what grows on it."""
        R = self.g.rng
        for a in range(a0, a1 + 1):
            for b in range(b0, b1 + 1):
                s = what[(a - a0) % len(what)] if what and what is self.crops else (R.choice(what) if what else None); nyl = self.soil == 'crimson_nylium'
                self.at(a, 0, b, 'farmland[moisture=7]' if what is self.crops else self.soil)
                if s and R.random() < dens and not (nyl and 'crimson' not in s and what is not self.crops): self.at(a, 1, b, s)

    def tree(self, a, b, h=None, r=2):
        x, z = C + a, Z + b; self.at(a, 0, b, 'rooted_dirt')
        if self.tree_ == 'crimson':
            for y in range(1, 5): self.at(a, y, b, 'crimson_stem[axis=y]')
            for da in range(-r, r + 1):
                for db in range(-r, r + 1):
                    for y in (4, 5, 6):
                        if da * da + db * db + (y - 5) ** 2 * 2 <= r * r + .5 and not (da == db == 0 and y < 5): self.g.put(x + da, y, z + db, 'nether_wart_block' if (da + db + y) % 5 else 'shroomlight')
        else: self.k.tree(x, z, 0, self.tree_, h or self.th, r + (self.tree_ == 'palm'))

    def lamp(self, a, b, h=2):
        for y in range(1, h + 1): self.at(a, y, b, self.P['fence'])
        self.at(a, h + 1, b, lantern(self.P['lamp']))

    def done(self):
        k, g, r = self.k, self.g, self.r
        for q in [q for q in g.c if max(abs(q[0] - C), abs(q[2] - Z)) > r]: g.c.pop(q)                       # (what hangs over the edge is a neighbour's)
        for (x, y, z), s in list(g.c.items()):
            if any(q in s for q in ('_leaves', 'nether_wart_block', 'shroomlight')) and y < 3 and self.k.nm not in ('nook_1',): g.c.pop((x, y, z))
        k.work = ''; k.paint(); k.turn_corners(); connect(g); k.done = True
        if not k.dark: k.lit()
        k.start = (C, 1, Z + r); return k


def nook_1(n):                                                         # a kitchen garden: beds in rows, water between, a fence with its gate to the south
    n.bed(-2, -2, 2, 1, n.crops, 1.0); F = 'bamboo_fence' if n.P['dir'] in EAST else n.P['fence']
    for b in range(-2, 2): n.at(0, 0, b, 'water[level=0]'); n.at(0, 1, b, AIR)
    for a in range(-3, 4):
        for b in range(-3, 4):
            if max(abs(a), abs(b)) == 3 and not (b == 3 and a == 0): n.at(a, 1, b, F)
    n.at(0, 1, 3, F.replace('nether_brick', 'crimson') + '_gate[facing=south,in_wall=false,open=false,powered=false]'); n.at(2, 1, 2, 'composter[level=5]'); n.at(-2, 1, 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.at(-3, 2, -3, lantern(n.P['lamp']))


def nook_2(n):                                                         # a shed
    k = n.k; wall = '#wall'; hut(k, -2, -2, 2, 1, 3, wall, posts=k.log(), open_='', floor='#floor', over=1, pitch=1.0, axis='x')
    k.door(C, 1, Z + 1, 'south', False); [n.at(s, 2, -2, '#glass') for s in (-1, 1)]
    n.at(-1, 1, -1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.at(1, 1, -1, 'chest[facing=south,type=single,waterlogged=false]', {'id': 'minecraft:chest'}); n.at(-1, 2, -1, 'barrel[facing=south,open=false]', {'id': 'minecraft:barrel'}); n.at(1, 3, 0, lantern(n.P['lamp'], True))
    k.woodpile(C - 3, Z + 2, 2, 'x', 2) if False else None; n.g.put(C - 2, 1, Z + 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.g.put(C + 2, 1, Z + 2, 'hay_block[axis=x]')


def nook_3(n):                                                         # a stall: a counter under striped cloth, its goods
    k = n.k; P = n.P; W = canopy.ROOF.get(P['dir'])
    roof = lambda a, b: n.cl[(a + 3) % 2] if P['dir'] == 'folk' else canopy.cover(k, a + 3, 7, b in (-3, 2)) if not W else '%s_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % (W, 'south' if b < 0 else 'north')
    for a in (-2, 2):
        for b in (-2, 1): [n.at(a, y, b, P['fence']) for y in (1, 2, 3)]
    for a in range(-3, 4):
        for b in range(-3, 3): n.at(a, 4 if b in (-3, 2) else 5 if b in (-2, 1) else 6, b, roof(a, b))
        if canopy.plain(k): n.at(a, 3, 2, canopy.cover(k, a + 3, 7, True))
    for a in range(-1, 2): n.at(a, 1, 1, k.wsb('top')); n.at(a, 2, 1, canopy.sell(k)[0][a + 1])
    for a, y, b, s in [(-1, 1, -2, canopy.sell(k)[1][0]), (0, 1, -2, canopy.sell(k)[1][1]), (1, 1, -2, canopy.sell(k)[1][2]), (1, 2, -2, canopy.sell(k)[1][3])]: n.at(a, y, b, s)
    n.at(2, 1, -1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.at(-2, 1, -1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.at(0, 5, -1, lantern(P['lamp'], True)); n.at(0, 6, -1, n.cl[1] if not W else roof(0, -1))


def nook_4(n):                                                         # a well: a kerb, a roof on two posts, the bucket
    k = n.k; T, R = Mat('trim'), Mat('roof' if 'roof' in k.roles else 'trim')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): n.at(a, 0, b, 'water[level=0]' if a == b == 0 else '#base'); n.at(a, 1, b, AIR if a == b == 0 else T.b if a and b else T.sb('bottom') if b == 1 and a == 0 else T.b)
    for a in (-1, 1): [n.at(a, y, 0, n.P['fence']) for y in (2, 3)]
    n.at(0, 4, 0, k.log('x')); [n.at(a, 4, 0, k.log('x')) for a in (-1, 1)]; n.at(0, 3, 0, 'chain[axis=y,waterlogged=false]')
    for a in (-2, -1, 0, 1, 2): n.at(a, 5, 0, R.b); n.at(a, 4, 1, R.st('north')); n.at(a, 4, -1, R.st('south')); n.at(a, 6, 0, R.sb())
    for a, b in ((-3, -3), (3, -3), (-3, 3), (3, 3)): n.bed(a, b, a, b, n.fl, 1.0)
    n.at(2, 1, 2, 'water_cauldron[level=3]'); n.at(-2, 1, 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.lamp(-2, -2)


def court(n):                                                          # (a little garden of the east: raked gravel round two mossy rocks, stepping stones to a lantern, a stand of bamboo behind a low fence)
    g = n.g; R = 'stone', 'andesite', 'mossy_cobblestone'
    for a in range(-3, 4):
        for b in range(-3, 4): n.at(a, 0, b, 'gravel' if max(abs(a), abs(b)) < 3 else '#quoin' if n.P['dir'] == 'folk_wa' else '#pave')
    for a, b, h in ((-1, -1, 2), (-2, -1, 1), (-1, 0, 1), (2, 1, 1)):
        for v in range(1, h + 1): n.at(a, v, b, R[(a + b + v) % 3])
    for a, b in ((-2, -2), (-1, -2), (-2, 0), (0, -1), (0, 0), (-1, 1), (2, 2), (1, 1)): n.at(a, 0, b, 'moss_block')
    for a in range(-2, 3): n.at(a, 0, -3, 'moss_block'); n.at(a, 1, -3, 'bamboo_fence' if a % 2 else 'azalea')
    n.at(-2, 1, -2, 'fern'); n.at(0, 1, -1, 'moss_carpet'); lantern_of_stone(n, 2, -1)
    for a, b in ((0, 3), (0, 2), (1, 0), (1, 1)): n.at(a, 0, b, 'smooth_stone')


def nook_5(n):                                                         # a little square: four beds, a lamp in the middle, seats
    k = n.k
    if n.P['dir'] in EAST: return court(n)
    for s in (-1, 1):
        for t in (-1, 1): n.bed(*(sorted((s * 1, s * 3))[0], sorted((t * 1, t * 3))[0], sorted((s * 1, s * 3))[1], sorted((t * 1, t * 3))[1]), n.fl, .9)
    n.at(0, 1, 0, '#trim'); n.at(0, 2, 0, '#trim|wl' if n.k.roles['trim'][0][0] in WALLS else n.P['fence']); n.at(0, 3, 0, lantern(n.P['lamp']))
    for a, b, f in ((-3, 0, 'west'), (3, 0, 'east'), (0, -3, 'north')): n.at(a, 1, b, k.wst(f))


def nook_6(n):                                                         # a great tree, a seat of stone about it
    k = n.k; T = Mat('trim')
    for a in range(-1, 2):
        for b in range(-1, 2): n.at(a, 0, b, n.soil); n.at(a, 1, b, AIR)
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2: n.at(a, 1, b, T.sb('bottom') if (a + b) % 2 == 0 or abs(a) != abs(b) else T.b)
    n.tree(0, 0, n.th + 1, 3)
    for a, b in ((-1, 1), (1, -1), (1, 1)): n.g.put(C + a, 1, Z + b, n.g.rng.choice(n.fl)) if 'crimson' not in n.soil else None
    n.lamp(-3, 3)


def mini_1(n): n.at(-1, 0, 0, n.soil); [n.at(a, 0, b, n.soil) for a in (-1, 0, 1) for b in (-1, 0, 1)]; n.tree(0, 0, None, 2)


def mini_2(n):
    if n.P['dir'] in EAST:
        for a in (-1, 0, 1): [n.at(a, 0, b, 'moss_block') for b in (-1, 0, 1)]
        lantern_of_stone(n, 0, -1); [n.at(a, 1, b, s) for a, b, s in ((-1, 0, 'azalea'), (1, 0, 'fern'), (1, 1, 'fern'), (-1, -1, 'fern'))]; n.at(1, 1, -1, 'andesite'); n.at(0, 0, 1, 'smooth_stone'); return
    T = Mat('trim'); n.bed(-1, -1, 1, 1, n.fl, 1.0); n.at(0, 0, 0, '#trim'); n.lamp(0, 0)
    for a in (-2, 2):
        for b in (-2, 2): n.at(a, 1, b, T.b)


def mini_3(n):
    k = n.k; k.woodpile(C - 2, Z - 1, 4, 'x', 2); k.woodpile(C - 2, Z - 2, 4, 'x', 3); n.at(2, 1, -2, k.log()); n.at(2, 1, 1, 'crafting_table'); n.at(-2, 1, 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); n.at(-1, 1, 1, 'hay_block[axis=x]')


def mini_4(n):
    T = Mat('trim')
    for a in (-1, 0, 1): n.at(a, 1, -1, 'water_cauldron[level=3]')
    n.at(-2, 1, -1, T.b); n.at(2, 1, -1, T.b); n.at(-2, 1, 1, 'hay_block[axis=y]'); n.at(-2, 2, 1, 'hay_block[axis=x]') ; n.at(-1, 1, 1, 'hay_block[axis=x]'); n.bed(1, 1, 2, 2, n.fl, 1.0)


NOOKS, MINIS = (nook_1, nook_2, nook_3, nook_4, nook_5, nook_6), (mini_1, mini_2, mini_3, mini_4)


def nooks(P):
    out = []
    for i, (fs, r, pre) in enumerate(((NOOKS, 3, 'nook'), (MINIS, 2, 'mini'))):
        for j, f in enumerate(fs):
            n = Nook(P, '%s_%d' % (pre, j + 1), r, 60 + i * 10 + j); f(n); out.append(n.done())
    return out


if __name__ == '__main__':
    import os, subprocess, sys
    import grandlook
    col, out = sys.argv[1:3]; a = []
    for i, n in enumerate(sys.argv[3:] or grandlook.LAND):
        P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark'))
        for j, k in enumerate(nooks(P)): s = k.save(out); a.append('%s/growth/%s/%s.nbt@%d,0,%d' % (out, n, k.nm, j * 9, i * 9)); assert s[0] <= 7 and s[2] <= 7, (n, k.nm, s)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/nooks.png', 'se'] + a + ['--fov=50', '--eye=45,60,%d' % (len(sys.argv[3:] or grandlook.LAND) * 9 + 42), '--at=45,0,%d' % (len(sys.argv[3:] or grandlook.LAND) * 9 // 2 + 4), '--size=1500x1300', '--ground=stone_bricks'])
