"""The hands for the three great cities' buildings. A drawing (D) is a dictionary of places; y 0 is the course that lies in the ground's top block, y 1 what one stands in. Every drawing looks south (+z): its front is there."""
import math
import random
import re

N4 = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}; OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}; CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}; CCW = {v: k for k, v in CW.items()}
STEM = {'nether_bricks': 'nether_brick', 'red_nether_bricks': 'red_nether_brick', 'polished_blackstone_bricks': 'polished_blackstone_brick', 'deepslate_bricks': 'deepslate_brick', 'deepslate_tiles': 'deepslate_tile', 'stone_bricks': 'stone_brick', 'end_stone_bricks': 'end_stone_brick', 'purpur_block': 'purpur', 'quartz_block': 'quartz', 'quartz_bricks': 'quartz', 'prismarine_bricks': 'prismarine_brick', 'bricks': 'brick', 'tuff_bricks': 'tuff_brick', 'mud_bricks': 'mud_brick'}
OPEN = re.compile(r'^(air|light|.*(glass_pane|iron_bars|_fence|_fence_gate|_wall|_door|_trapdoor|torch|lantern|chain|carpet|banner|rod|button|candle|_slab|_stairs|ladder|rail|bed|pot|sign|head|campfire|cauldron|chest|vine|roots|fungus|cluster|bud|tulip|daisy|bluet|grass|fern|leaves|hopper|anvil|lectern|grindstone|stonecutter|brewing_stand|bell|scaffolding|cake|plate|lever|water|lava|flower.*|azalea|bush|petals|snow))$')


def nm(s): return (s or 'air').partition('[')[0]
def full(s): return s is not None and (nm(s) in ('sea_lantern', 'jack_o_lantern', 'chiseled_bookshelf') or not OPEN.match(nm(s)))
def stem(b): return STEM.get(b) or (b[:-7] if b.endswith('_planks') else b)
def st(b, f, half='bottom'): return '%s_stairs[facing=%s,half=%s,shape=straight,waterlogged=false]' % (stem(b), f, half)
def sb(b, t='bottom'): return '%s_slab[type=%s,waterlogged=false]' % (stem(b), t)
NOWALL = {'polished_andesite': 'andesite', 'polished_diorite': 'diorite', 'polished_granite': 'granite', 'smooth_quartz': 'diorite', 'quartz': 'diorite', 'purpur': 'end_stone_brick'}
def wl(b): return '%s_wall' % NOWALL.get(stem(b), stem(b))
def lamp(hang=False, soul=False): return '%slantern[hanging=%s,waterlogged=false]' % ('soul_' if soul else '', str(hang).lower())
def trap(w, f, half='bottom', open_=True): return '%s_trapdoor[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]' % (w, f, half, str(open_).lower())
def ax(b, a): return '%s[axis=%s]' % (b, a)
def tone(c, x, z): return c


class D:
    def __init__(self, seed=0): self.c, self.be, self.r = {}, {}, random.Random(seed); self.stand = []

    def set(self, x, y, z, s, be=None):
        if s is None: return
        self.c[(x, y, z)] = s; self.be.pop((x, y, z), None)
        if be: self.be[(x, y, z)] = be

    def get(self, x, y, z): return self.c.get((x, y, z))
    def put(self, x, y, z, s):
        if nm(self.c.get((x, y, z))) == 'air': self.set(x, y, z, s)

    def box(self, x0, y0, z0, x1, y1, z1, s):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1): self.set(x, y, z, s(x, y, z) if callable(s) else s)

    def shell(self, x0, y0, z0, x1, y1, z1, s, inside='air', thick=1):
        """Four walls and what is between them (no floor, no roof)."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = min(x - x0, x1 - x, z - z0, z1 - z) < thick
                for y in range(y0, y1 + 1): self.set(x, y, z, (s(x, y, z) if callable(s) else s) if e else inside)

    def plan(self, test, y0, y1, s, inside=None, thick=1.0):
        """test(x, z) -> how far inside the outline (0 on it, negative outside) over the drawing's reach self.R."""
        R = self.R
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                d = test(x, z)
                if d < 0: continue
                v = s if d < thick else inside
                if v is None: continue
                for y in range(y0, y1 + 1): self.set(x, y, z, v(x, y, z, d) if callable(v) else v)

    def side(self, x0, z0, x1, z1, which='nsew'):
        """Each side: its name, how long it is, and at(k, out) -> where the k-th place stands so far out of it (from the left as one looks at it)."""
        o = []
        if 's' in which: o.append(('south', x1 - x0, lambda k, q=0: (x0 + k, z1 + q)))
        if 'n' in which: o.append(('north', x1 - x0, lambda k, q=0: (x1 - k, z0 - q)))
        if 'e' in which: o.append(('east', z1 - z0, lambda k, q=0: (x1 + q, z1 - k)))
        if 'w' in which: o.append(('west', z1 - z0, lambda k, q=0: (x0 - q, z0 + k)))
        return o

    def door(self, x, y, z, f, wood='crimson', two=False):
        for i in ((0, 1) if two else (0,)):
            dx, dz = N4[CCW[f]]; X, Z = x + dx * i, z + dz * i
            for h in (0, 1): self.set(X, y + h, Z, '%s_door[facing=%s,half=%s,hinge=%s,open=false,powered=false]' % (wood, OPP[f], ('lower', 'upper')[h], 'left' if i else 'right'))

    def flight(self, x, y, z, f, n, b, wide=1, under=None):
        """A flight of n steps going up toward f from the step at x, y, z; room over it is cleared."""
        dx, dz = N4[f]; sx, sz = N4[CW[f]]
        for i in range(n):
            for w in range(wide):
                X, Z = x + dx * i + sx * w, z + dz * i + sz * w; self.set(X, y + i, Z, st(b, f))
                for h in (1, 2, 3): self.set(X, y + i + h, Z, 'air')
                if under and i: self.set(X, y + i - 1, Z, st(b, OPP[f], 'top') if full(under) is None else under)

    def chest(self, x, y, z, f, loot='chests/village/village_weaponsmith', block='chest'):
        s = 'barrel[facing=%s,open=false]' % f if block == 'barrel' else '%s[facing=%s,type=single,waterlogged=false]' % (block, f); self.set(x, y, z, s, dict(id='minecraft:' + block, LootTable='minecraft:' + loot if ':' not in loot else loot))

    # ------------------------------------------------------------------------------------------------ at the end
    def done(self, name=None):
        """Fences, walls and panes learn their neighbours; stairs turn their corners."""
        c = self.c
        for (x, y, z), s in list(c.items()):
            n = nm(s)
            if n.endswith('_fence') or n.endswith('glass_pane') or n == 'iron_bars':
                fam = lambda o: nm(o).endswith('_fence') if n.endswith('_fence') else nm(o).endswith('pane') or nm(o) == 'iron_bars' or nm(o).endswith('_wall'); q = {f: str(bool(full(c.get((x + a, y, z + b))) or fam(c.get((x + a, y, z + b))) or n.endswith('_fence') and nm(c.get((x + a, y, z + b))).endswith('_fence_gate'))).lower() for f, (a, b) in N4.items()}
                c[(x, y, z)] = '%s[east=%s,north=%s,south=%s,waterlogged=false,west=%s]' % (n, q['east'], q['north'], q['south'], q['west'])
            elif n.endswith('_wall') and 'torch' not in n and 'banner' not in n:
                up = c.get((x, y + 1, z)); q = {}
                for f, (a, b) in N4.items(): o = c.get((x + a, y, z + b)); j = full(o) or nm(o).endswith('_wall') or nm(o).endswith('pane') or nm(o) == 'iron_bars'; q[f] = ('tall' if full(up) or nm(up).endswith('_wall') else 'low') if j else 'none'
                line = (q['north'] != 'none' and q['south'] != 'none' and q['east'] == q['west'] == 'none') or (q['east'] != 'none' and q['west'] != 'none' and q['north'] == q['south'] == 'none'); c[(x, y, z)] = '%s[east=%s,north=%s,south=%s,up=%s,waterlogged=false,west=%s]' % (n, q['east'], q['north'], q['south'], str(not line or nm(up) != 'air' and not nm(up).endswith('_wall')).lower(), q['west'])
        P = {p: dict(q.split('=') for q in s.partition('[')[2][:-1].split(',')) for p, s in c.items() if nm(s).endswith('_stairs')}
        for (x, y, z), p in P.items():
            f, h = p['facing'], p['half']; at = lambda g: P.get((x + N4[g][0], y, z + N4[g][1])); fr, bk = at(f), at(OPP[f]); shape = 'straight'
            same = lambda g: (lambda o: o is not None and o['facing'] == f and o['half'] == h)(at(g))
            if fr and fr['half'] == h and fr['facing'] in (CW[f], CCW[f]) and not same(OPP[fr['facing']]): shape = 'outer_left' if fr['facing'] == CCW[f] else 'outer_right'
            elif bk and bk['half'] == h and bk['facing'] in (CW[f], CCW[f]) and not same(bk['facing']): shape = 'inner_left' if bk['facing'] == CCW[f] else 'inner_right'
            if shape != 'straight': c[(x, y, z)] = re.sub('shape=[a-z_]+', 'shape=' + shape, c[(x, y, z)])
        return self


def octagon(r, cut=.41):
    """How far inside an eight-sided plan of that half width."""
    return lambda x, z: min(r - max(abs(x), abs(z)), (r * (2 - cut * 1.41 * 1.0) - abs(x) - abs(z)) / 1.41)


def disc(r): return lambda x, z: r + .45 - math.hypot(x, z)
def square(r): return lambda x, z: r - max(abs(x), abs(z))
def rectangle(a, b): return lambda x, z: min(a - abs(x), b - abs(z))
