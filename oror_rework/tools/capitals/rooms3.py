"""What stands in the rooms of the three great cities. A room is a rectangle with walls about it; things stand along its walls, a middle piece on a carpet, and one can always walk between them: the ring next to what stands at the
walls stays free, and so does the way from the door to the stair."""
import random

from kit3 import *  # noqa: F401,F403


def bs(f): return 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]' % f
def lit(b, f, on=True): return '%s[facing=%s,lit=%s]' % (b, f, str(on).lower())
def bar(f='up'): return 'barrel[facing=%s,open=false]' % f
def candle(c='', n=3): return '%scandle[candles=%d,lit=true,waterlogged=false]' % (c + '_' if c else '', n)


class Rooms:
    """T: the city's own stuff: wood, table (a post), top (what lies on it), seat (stairs of), carpet a / b, lamp (a block), hang (what hangs), glow, metal, shelf, pots, plus loot tables."""
    def __init__(self, d, T, seed=0): self.d, self.T, self.r, self.keep = d, T, random.Random(seed), set()

    def free(self, *q): return all(p not in self.keep and nm(self.d.get(*p)) == 'air' and full(self.d.get(p[0], p[1] - 1, p[2])) or p[1] > self.y and nm(self.d.get(*p)) == 'air' and p not in self.keep for p in q)

    def set(self, x, y, z, s, be=None): self.d.set(x, y, z, s, be)

    # what stands at a wall: (x, z) the place, f the way it looks (into the room), s the way along the wall; each says how much of the wall it took, 0 if it would not fit
    def _run(self, n, x, z, f, tall=1, deep=1):
        a, b = N4[f]; u, v = N4[CW[f]]; q = [(x + u * i + a * j, self.y + h, z + v * i + b * j) for i in range(n) for h in range(tall) for j in range(deep)]
        if not self.free(*q): return None
        return [(x + u * i, z + v * i) for i in range(n)]

    def shelf(self, x, z, f):
        n = self.r.choice((2, 3, 4)); q = self._run(n, x, z, f, 2)
        for i, (a, b) in enumerate(q or ()):
            self.set(a, self.y, b, self.r.choice((bs(f), bs(f), 'bookshelf'))); self.set(a, self.y + 1, b, 'bookshelf' if i % 3 else bs(f))
            if self.H > 3 and self.free((a, self.y + 2, b)): self.set(a, self.y + 2, b, self.r.choice((self.T['pot'], candle(self.T.get('candle', ''), 2), 'air', sb(self.T['wood']))))
        return len(q or ())

    def bed(self, x, z, f):
        q = self._run(2, x, z, f, 1, 2)
        if not q: return 0
        a, b = N4[f]; c = self.T['bed']; X, Z = q[0]; self.set(X, self.y, Z, '%s_bed[facing=%s,occupied=false,part=head]' % (c, OPP[f])); self.set(X + a, self.y, Z + b, '%s_bed[facing=%s,occupied=false,part=foot]' % (c, OPP[f])); X, Z = q[1]
        self.set(X, self.y, Z, bar()); self.set(X, self.y + 1, Z, lamp()); return 2

    def bunk(self, x, z, f):
        q = self._run(1, x, z, f, 3, 2)
        if not q: return 0
        a, b = N4[f]; c = self.T['bed']
        for h in (0, 2) if self.H > 4 else (0,):
            self.set(x, self.y + h, z, '%s_bed[facing=%s,occupied=false,part=head]' % (c, OPP[f])); self.set(x + a, self.y + h, z + b, '%s_bed[facing=%s,occupied=false,part=foot]' % (c, OPP[f]))
            if h: self.set(x, self.y + 1, z, sb(self.T['wood'], 'top')); self.set(x + a, self.y + 1, z + b, sb(self.T['wood'], 'top'))
        return 1

    def chest(self, x, z, f):
        if not self._run(1, x, z, f): return 0
        self.d.chest(x, self.y, z, f, self.T['loot'], self.r.choice(('chest', 'barrel'))); return 1

    def barrels(self, x, z, f):
        n = self.r.choice((2, 3)); q = self._run(n, x, z, f, 2)
        for i, (a, b) in enumerate(q or ()): self.set(a, self.y, b, bar(f)); self.set(a, self.y + 1, b, bar(f if i % 2 else 'up')) if i < n - 1 else self.set(a, self.y + 1, b, self.T['pot'])
        return len(q or ())

    def cook(self, x, z, f):
        q = self._run(3, x, z, f, 2)
        if not q: return 0
        (a, b), (c, e), (g, h) = q; self.set(a, self.y, b, lit('smoker', f)); self.set(a, self.y + 1, b, 'iron_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]' % f); self.set(c, self.y, e, 'water_cauldron[level=3]'); self.set(g, self.y, h, bar()); self.set(g, self.y + 1, h, self.T['pot'])
        for y in range(self.y + 2, self.y + self.H): self.set(a, y, b, wl(self.T['stone']))
        return 3

    def forge(self, x, z, f):
        q = self._run(4, x, z, f, 3)
        if not q: return 0
        for i, (a, b) in enumerate(q):
            self.set(a, self.y, b, lit('blast_furnace', f) if i in (1, 2) else self.T['stone']); self.set(a, self.y + 1, b, 'magma_block' if i in (1, 2) else self.T['stone']); self.set(a, self.y + 2, b, st(self.T['stone'], OPP[f]) if i in (0, 3) else self.T['stone'])
        return 5

    def anvil(self, x, z, f):
        q = self._run(3, x, z, f)
        for (a, b), s in zip(q or (), ('smithing_table', 'grindstone[face=floor,facing=%s]' % f, 'anvil[facing=%s]' % CW[f])): self.set(a, self.y, b, s)
        return len(q or ())

    def brew(self, x, z, f):
        q = self._run(4, x, z, f, 2)
        for i, (a, b) in enumerate(q or ()):
            self.set(a, self.y, b, ['cauldron', self.T['stone'], self.T['stone'], 'lava_cauldron'][i])
            if i in (1, 2): self.set(a, self.y + 1, b, 'brewing_stand[has_bottle_0=true,has_bottle_1=%s,has_bottle_2=true]' % ('true' if i == 1 else 'false'))
        return len(q or ())

    def flask(self, x, z, f):
        q = self._run(1, x, z, f, 3)
        if not q: return 0
        c = self.r.choice(self.T['glasses']); self.set(x, self.y, z, self.T['trim']); self.set(x, self.y + 1, z, c + '_stained_glass'); self.set(x, self.y + 2, z, c + '_stained_glass'); self.set(x, self.y + 3, z, sb(self.T['stone'], 'bottom')) if self.H > 4 else None; return 2

    def rack(self, x, z, f):
        q = self._run(3, x, z, f, 3)
        for i, (a, b) in enumerate(q or ()): self.set(a, self.y, b, bar(f) if i % 2 else 'target'); self.set(a, self.y + 1, b, 'iron_bars'); self.set(a, self.y + 2, b, sb(self.T['wood'], 'top'))
        return len(q or ())

    def goods(self, x, z, f):
        n = self.r.choice((2, 3)); q = self._run(n, x, z, f, 2)
        for i, (a, b) in enumerate(q or ()): self.set(a, self.y, b, self.r.choice(self.T['goods'])); self.set(a, self.y + 1, b, self.r.choice(self.T['goods'] + [self.T['pot'], sb(self.T['wood'])]))
        return len(q or ())

    def loom(self, x, z, f):
        q = self._run(2, x, z, f)
        for (a, b), s in zip(q or (), ('loom[facing=%s]' % f, self.r.choice(('cartography_table', 'fletching_table', 'crafting_table', 'stonecutter[facing=%s]' % f)))): self.set(a, self.y, b, s)
        return len(q or ())

    def desk(self, x, z, f):
        q = self._run(2, x, z, f, 2, 2)
        if not q: return 0
        a, b = N4[f]; (X, Z), (U, V) = q; self.set(X, self.y, Z, sb(self.T['wood'], 'top')); self.set(U, self.y, V, 'lectern[facing=%s,has_book=false,powered=false]' % f); self.set(X, self.y + 1, Z, candle(self.T.get('candle', ''), 2)); self.set(X + a, self.y, Z + b, st(self.T['seat'], f)); return 3

    def slot(self, x, z, f):
        n = self.r.choice((3, 4, 5)); q = self._run(n, x, z, f, 3, 2); a, b = N4[f]
        for i, (X, Z) in enumerate(q or ()):
            self.set(X, self.y, Z, self.T['metal']); self.set(X, self.y + 1, Z, 'dispenser[facing=%s,triggered=false]' % f if i % 2 else 'observer[facing=%s,powered=false]' % f); self.set(X, self.y + 2, Z, self.T['glow'] if i % 2 else 'redstone_lamp[lit=true]'); self.set(X + a, self.y, Z + b, st(self.T['seat'], f) if i % 2 == 0 else 'air')
        return n if q else 0

    def bar_(self, x, z, f):
        n = 6; q = self._run(n, x, z, f, 3, 4)
        if not q: return 0
        a, b = N4[f]
        for i, (X, Z) in enumerate(q):
            self.set(X, self.y, Z, bar(f)); self.set(X, self.y + 1, Z, self.r.choice(self.T['glasses']) + '_stained_glass_pane' if i % 3 else self.T['glow']); self.set(X, self.y + 2, Z, sb(self.T['wood'], 'top')); self.set(X + 2 * a, self.y, Z + 2 * b, self.T['trim'] if i in (0, n - 1) else sb(self.T['wood'], 'top')) if i else None
            if i in (2, 4): self.set(X + 3 * a, self.y, Z + 3 * b, st(self.T['seat'], f))
        self.keep |= {(X + a, self.y, Z + b) for X, Z in q} | {(q[0][0] + 2 * a, self.y, q[0][1] + 2 * b)}; return n + 1

    def safe(self, x, z, f):
        q = self._run(3, x, z, f, 3)
        for i, (a, b) in enumerate(q or ()):
            for h in range(3): self.set(a, self.y + h, b, 'iron_block' if i != 1 else ('gold_block' if h == 0 else 'raw_gold_block' if h == 1 else 'iron_block'))
        return 4 if q else 0

    def plant(self, x, z, f):
        if not self._run(1, x, z, f): return 0
        self.set(x, self.y, z, self.T['pot']); return 1

    def lampost(self, x, z, f):
        if not self._run(1, x, z, f, 2): return 0
        self.set(x, self.y, z, self.T['post']); self.set(x, self.y + 1, z, lamp()); return 1

    # --------------------------------------------------------------------------- what stands in the middle
    def carpet(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if nm(self.d.get(x, self.y, z)) == 'air' and full(self.d.get(x, self.y - 1, z)): e = min(x - x0, x1 - x, z - z0, z1 - z); self.set(x, self.y, z, self.T['carpet'][0 if e == 0 else 1 if (x + z) % 2 or e > 2 else 0] + '_carpet')

    def table(self, x, z, long=1):
        for i in range(-long, long + 1): self.set(x + i, self.y, z, self.T['post']); self.set(x + i, self.y + 1, z, self.T['top'] if i else candle(self.T.get('candle', ''), 3) if self.T['top'].endswith('slab') else self.T['top'])
        for i in range(-long, long + 1): self.set(x + i, self.y, z - 1, st(self.T['seat'], 'north')); self.set(x + i, self.y, z + 1, st(self.T['seat'], 'south'))

    def rounds(self, x, z): self.set(x, self.y, z, self.T['post']); self.set(x, self.y + 1, z, self.T['top']); [self.set(x + a, self.y, z + b, st(self.T['seat'], f)) for f, (a, b) in N4.items() if self.r.random() < .8]

    def roulette(self, x, z):
        for a in range(-2, 3):
            for b in (-1, 0, 1): self.set(x + a, self.y, z + b, self.T['wood'] if a else self.T['trim']); self.set(x + a, self.y + 1, z + b, 'green_carpet' if a > 0 else 'red_carpet' if (a + b) % 2 else 'black_carpet')
        self.set(x - 1, self.y + 1, z, 'heavy_weighted_pressure_plate[power=0]'); [self.set(x + a, self.y, z + b, st(self.T['seat'], 'south' if b > 0 else 'north')) for a in (-1, 0, 1, 2) for b in (-2, 2)]

    def cards(self, x, z):
        for a in (-1, 0, 1): self.set(x + a, self.y, z, self.T['wood']); self.set(x + a, self.y + 1, z, 'green_carpet')
        for a in (-1, 1): self.set(x + a, self.y, z + 1, st(self.T['seat'], 'south')); self.set(x + a, self.y, z - 1, st(self.T['seat'], 'north'))

    def pile(self, x, z):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for h in range(3 - abs(a) - abs(b) + (0 if a or b else 0)): self.set(x + a, self.y + h, z + b, self.r.choice(self.T['goods']))

    def chandelier(self, x, z, n=1):
        y = self.y + self.H - 1
        for k in range(1, max(1, min(3, self.H - 4)) + 1): self.set(x, y - k + 1, z, 'chain[axis=y,waterlogged=false]')
        k = max(1, min(3, self.H - 4)); self.set(x, y - k, z, self.T['glow'] if self.H > 6 else lamp(True))
        if self.H > 6: [(self.set(x + a, y - k, z + b, self.T['post']), self.set(x + a, y - k - 1, z + b, lamp(True))) for a, b in N4.values()]

    # ---------------------------------------------------------------------------
    WALLS = dict(home=['bed', 'cook', 'shelf', 'chest', 'plant', 'loom', 'lampost'], sleep=['bed', 'shelf', 'chest', 'plant', 'desk'], shop=['goods', 'goods', 'barrels', 'shelf', 'chest', 'lampost'], forge=['forge', 'anvil', 'barrels', 'rack', 'goods'], tavern=['bar_', 'barrels', 'plant', 'cook', 'lampost'],
                 alchemy=['brew', 'flask', 'shelf', 'flask', 'desk', 'chest'], arms=['rack', 'bunk', 'bunk', 'chest', 'anvil'], store=['barrels', 'goods', 'barrels', 'chest'], study=['shelf', 'shelf', 'desk', 'flask', 'lampost'], bank=['safe', 'desk', 'shelf', 'lampost', 'chest'], casino=['slot', 'slot', 'bar_', 'plant', 'lampost'], hall=['lampost', 'plant'], cards=['bar_', 'plant', 'lampost', 'shelf'])
    MID = dict(home='table', sleep=None, shop='pile', forge='anvil', tavern='rounds', alchemy='table', arms='table', store='pile', study='table', bank='table', casino='roulette', hall='table', cards='cards')

    def fill(self, kind, x0, z0, x1, z1, y, H, keep=(), busy=.9):
        """x0 .. z1: the room's own floor (inside its walls); y: where one stands; H: how high it is."""
        self.y, self.H = y, H; self.keep |= set(keep); W = self.WALLS[kind]; r = self.r; w, d = x1 - x0 + 1, z1 - z0 + 1; bag = []
        walls = [('south', w, lambda k: (x1 - k, z0)), ('north', w, lambda k: (x0 + k, z1)), ('east', d, lambda k: (x0, z0 + k)), ('west', d, lambda k: (x1, z1 - k))]; first = True
        for f, n, at in walls:
            k = r.randrange(2)
            while k < n:
                a, b = at(k)
                if not bag: bag = list(W); r.shuffle(bag)
                if r.random() > busy: k += 1; continue
                got = 0
                for i, what in enumerate(bag):
                    if f == 'south' or True:
                        got = self._fits(what, a, b, f)
                    if got: bag.pop(i); break
                k += (got + (r.random() < .35)) if got else 1
        m = self.MID[kind]
        if w >= 7 and d >= 7:
            self.y, self.H = y, H; nx, nz = max(1, (w - 2) // 7), max(1, (d - 2) // 7)
            for i in range(nx):
                for j in range(nz):
                    cx, cz = x0 + round((i + .5) * w / nx), z0 + round((j + .5) * d / nz); rx, rz = (3, 2) if m in ('table', 'roulette') else (2, 2)
                    if cx - rx < x0 or cx + rx > x1 or cz - rz < z0 or cz + rz > z1 or not all(self.free((a, y, b), (a, y + 1, b)) for a in range(cx - rx, cx + rx + 1) for b in range(cz - rz, cz + rz + 1)): continue
                    if m == 'anvil': self.set(cx, y, cz, 'anvil[facing=east]'); self.set(cx + 1, y, cz, 'water_cauldron[level=3]'); self.set(cx - 1, y, cz, self.T['stone']); self.set(cx, y, cz - 1, 'smithing_table')
                    elif m: getattr(self, m)(cx, cz)
                    self.carpet(cx - rx, cz - rz, cx + rx, cz + rz) if m not in ('anvil', 'pile') else None; self.chandelier(cx, cz)
        else:
            cx, cz = (x0 + x1) // 2, (z0 + z1) // 2; self.carpet(max(x0 + 1, cx - 2), max(z0 + 1, cz - 2), min(x1 - 1, cx + 2), min(z1 - 1, cz + 2)); self.set(cx, y + H - 1, cz, lamp(True))

    def _fits(self, what, a, b, f):
        """Only against a wall that stands behind it."""
        u, v = N4[OPP[f]]; back = self.d.get(a + u, self.y, b + v); return getattr(self, what)(a, b, f) if full(back) else 0
