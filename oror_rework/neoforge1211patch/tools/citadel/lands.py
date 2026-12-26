"""python3 lands.py <template dir> <folk's growth structures>: (r114) the user: "余白が多いし サイズが統一されすぎてるかな もっと多様でいいよ 横に広くてもいいんよ 全部見直して". The ring of fields about the capital was a chessboard of two hundred plots, every one
twenty-three square with the same nine of grass between them. Now neighbours are thrown together, as land comes together in a real country: hamlets (rows of houses, manors, long barns and market halls: tools/mc/rows.py) on lanes of their own, great fields three
and four plots broad, ribbons that bend with the plough, pastures with their sheds, orchards, vines on their poles, fish ponds. What stood in the ring stays (towers, guns, runways, farmsteads, the roads); no house comes near a runway or stands higher than its
neighbours before the walls' guns. Run after fields.py, before arms.py."""
import collections, json, math, os, random, sys, time
os.environ.setdefault('R', '500')
import numpy as np
from scipy import ndimage
import strips  # noqa: F401
import dyes, nbtshot
from openways import R, Y0
from strips import G, HOUSE, Strips, Typed, slots, stack, turned
from fields import FLOWERS, Fields

STEP = 32
CROPS = ('wheat[age=7]', 'wheat[age=7]', 'carrots[age=7]', 'beetroots[age=3]', 'potatoes[age=7]', 'wheat[age=7]')
PLAN = ('row_1', 'row_2', 'row_3', 'manor_1', 'manor_2', 'long_1', 'long_2', 'cot_1', 'cot_2', 'cot_3', 'shed_1', 'shed_5', 'shed_2', 'home_1', 'hall_5')
QUOTA = (('hamlet', (2, 2), 8), ('street', (2, 1), 12), ('great', (3, 2), 3), ('ribbons', (2, 2), 5), ('great', (3, 1), 6), ('great', (2, 2), 4), ('pasture', (2, 1), 8), ('orchard', (2, 1), 6), ('ribbons', (2, 1), 7), ('vines', (2, 1), 5), ('ponds', (2, 1), 3), ('great', (2, 1), 9), ('ribbons', (2, 1), 5), ('ponds', (1, 2), 2))


class Lands(Fields):
    def find(self):
        """The plots, by their place on the board: (column, row) -> their box."""
        g = self.g; crop = np.array([b in ('farmland', 'water') for b in self.base])[g[:, G - Y0, :]] | np.array([b in ('red_tulip', 'orange_tulip', 'pink_tulip', 'white_tulip', 'allium', 'cornflower', 'oxeye_daisy', 'poppy', 'dandelion', 'azure_bluet') for b in self.base])[g[:, G + 1 - Y0, :]]
        ax = np.abs(np.arange(2 * R) - R); self.band = np.maximum(ax[:, None], ax[None, :]); L, _n = ndimage.label(crop & (self.band > 341) & (self.band < 480)); out = {}
        for i, s in enumerate(ndimage.find_objects(L)):
            w, d = s[0].stop - s[0].start, s[1].stop - s[1].start; x, z = s[0].start - R, s[1].start - R
            if w > 23 or d > 23 or w < 20 or d < 20 or (L[s] == i + 1).sum() < 300: continue
            c = tuple((v + 428) // STEP if v < 0 else 14 + (v - 20) // STEP for v in (x, z)); a, b = (tuple(-428 + STEP * q if q < 14 else 20 + STEP * (q - 14) for q in c)); out[c] = (a, b)
        self.plots = out; wild = np.array([b in strips.WILD or b.endswith(('_leaves', 'fence', '_carpet')) or b in ('wheat', 'carrots', 'potatoes', 'beetroots', 'pumpkin', 'melon', 'hay_block', 'allium', 'red_tulip', 'orange_tulip', 'pink_tulip', 'white_tulip', 'lily_of_the_valley', 'fence_gate', 'spruce_fence_gate', 'torch', 'oak_log') for b in self.base])
        ground = np.array([b in ('grass_block', 'coarse_dirt', 'dirt', 'farmland', 'water', 'dirt_path', 'rooted_dirt', 'podzol') for b in self.base]); self.clear = ground[g[:, G - Y0, :]]
        for y in range(G + 1, G + 30): self.clear &= wild[g[:, y - Y0, :]]
        for e in json.load(open(os.path.join(self.t.folder, 'garrison.json')))['entries']:
            if abs(e['x']) < R - 8 and abs(e['z']) < R - 8 and e['y'] < 72:
                r = 7 if e['role'] in ('TANK', 'PARKED') else 1; a, b = int(e['x']) + R, int(e['z']) + R; self.clear[a - r:a + r + 1, b - r:b + r + 1] = False
        self.road = np.array([b == 'coarse_dirt' for b in self.base])[g[:, G - Y0, :]]
        # the runways and what comes in to them
        run = np.array([b in ('black_concrete', 'gray_concrete') for b in self.base])[g[:, G - Y0, :]] & (self.band > 341); L, _n = ndimage.label(run); self.air = np.zeros_like(run)
        for i, s in enumerate(ndimage.find_objects(L)):
            w, d = s[0].stop - s[0].start, s[1].stop - s[1].start
            if max(w, d) < 60: continue
            p, q = (170, 26) if w > d else (26, 170); self.air[max(0, s[0].start - p):s[0].stop + p, max(0, s[1].start - q):s[1].stop + q] = True; self.done['runways'] += 1

    def group(self, c, n):
        """The box of so many plots together, if nothing of anyone's lies in it and no road runs through."""
        cells = [(c[0] + i, c[1] + j) for i in range(n[0]) for j in range(n[1])]
        if any(q not in self.plots or q in self.gone for q in cells) or any(c[k] < 14 <= c[k] + n[k] - 1 for k in (0, 1)): return None
        x, z = self.plots[c]; w, d = STEP * n[0] - 9, STEP * n[1] - 9; s = slice(x + R, x + R + w), slice(z + R, z + R + d)
        for i in range(1, n[0]):                                        # (a road is nine broad and bare, an alley two of earth either side of grass)
            if self.road[x + R + STEP * i - 5, s[1]].mean() > .5: return None
        for j in range(1, n[1]):
            if self.road[s[0], z + R + STEP * j - 5].mean() > .5: return None
        return (x, z, w, d, cells) if self.clear[s].all() else None

    def wipe(self, x, z, w, d):
        for X in range(x, x + w):
            for Z in range(z, z + d):
                if self.name(X, G, Z) != 'grass_block': self.put(X, G, Z, 'grass_block[snowy=false]')
                for y in range(G + 1, G + 7):
                    if self.name(X, y, Z) not in ('air', 'light'): self.put(X, y, Z, 'air')

    def lay(self, nm, x, z, k, rnd):
        """A plan with its low corner there, turned so many quarters; how much ground it takes."""
        (w, h, d), blocks = self.plans[nm]; self.hue = getattr(self, 'hue', 0) + 1; m = dyes.pick('folk', self.hue) if nm.startswith(('cot', 'home', 'shed')) else None; W, D = (w, d) if k % 2 == 0 else (d, w)
        for a, y, b, s, be in blocks:
            if s == 'minecraft:air' and y > 2 or y == 0 and s == 'minecraft:air': continue
            if m: s = dyes.dye(s, m)
            p, q = ((a, b), (d - 1 - b, a), (w - 1 - a, d - 1 - b), (b, w - 1 - a))[k]; at = x + p, G + y, z + q; self.put(*at, turned(s, k))
            if be:
                n = {'id': be, 'keepPacked': Typed(1, 0)}
                if 'barrel' in be or 'chest' in be: n['Items'] = slots([stack(i, rnd.randint(lo, hi)) for i, lo, hi in rnd.sample(HOUSE, rnd.randint(3, 6))]); self.done['stocked'] += 1
                self.t.set_be(*at, n)
        self.done['houses'] += 1; self.taken[x - 1:x + W + 1, z - 1:z + D + 1] = True; return W, D

    def size(self, nm, k): (w, _h, d), _b = self.plans[nm]; return (w, d) if k % 2 == 0 else (d, w)

    def way(self, cells, rnd):
        for X, Z in cells:
            if not self.taken[X, Z]: self.put(X, G, Z, 'dirt_path' if rnd.random() < .9 else 'coarse_dirt'); self.lane[X, Z] = True

    def rest(self, x, z, w, d, rnd, seed):
        """What is left of a hamlet's ground: kitchen gardens in their hedges, small plots, trees, hay; the lane keeps clear."""
        free = ~(self.taken | self.lane); i = seed
        for a, b in ((17, 11), (11, 17), (13, 13), (11, 9), (9, 11), (9, 9), (13, 7), (7, 13), (7, 7), (7, 5), (5, 7)):
            for X in range(x, x + w - a + 1):
                for Z in range(z, z + d - b + 1):
                    if free[X:X + a, Z:Z + b].all(): self.plot(X, Z, a, b, i, rnd); free[X - 1:X + a + 1, Z - 1:Z + b + 1] = False; i += 1; self.done['kitchen gardens'] += 1
        for X in range(x, x + w):
            for Z in range(z, z + d):
                if free[X, Z] and rnd.random() < .05 and all(free[X + p, Z + q] for p in (-1, 0, 1) for q in (-1, 0, 1)): self.tree(X, Z, rnd.choice(('oak', 'birch', 'cherry')), rnd); free[X - 3:X + 4, Z - 3:Z + 4] = False
                elif free[X, Z] and rnd.random() < .12: self.put(X, G + 1, Z, rnd.choice(('short_grass', 'fern', 'oxeye_daisy', 'poppy', 'dandelion')))

    # ------------------------------------------------------------------------------------------------- what the land is
    def hamlet(self, x, z, w, d, i, rnd):
        """Fifty-five square: a great farm or a manor, a long house, a barn or a covered market across the lane."""
        t = rnd.randrange(4) if False else i % 4; self.frame(x, z, w, d); big = ('manor_1', 'manor_2')[i % 2]; far = ('long_1', 'row_2', 'row_3', 'row_1')[i % 4]; put = lambda nm, u, v, k: self.at(nm, u, v, k, t, rnd)
        a, b = self.size(big, 0); put(big, 0, 0, 0); la, lb = self.size('long_2', 1)
        if a + 2 + la <= 55: put('long_2', 55 - la, 1, 1)
        else: put('cot_1', 55 - 12, 2, 1); put('cot_3', 55 - 12, 15, 1)
        fa, fb = self.size(far, 2); put(far, 1, 55 - fb, 2); rest = 55 - fa - 3
        for nm in ('home_1', 'cot_2', 'cot_3', 'cot_1'):
            ca, cb = self.size(nm, 2)
            if ca <= rest and cb <= 55 - b - 3: put(nm, 55 - ca, 55 - cb, 2); break
        self.lanes([(u, v) for u in range(55) for v in range(b + 1, max(b + 4, 55 - fb - 1))], t, rnd); self.lanes([(u, v) for u in range(a, 55 - la) for v in range(0, b + 1)], t, rnd)

    def street(self, x, z, w, d, i, rnd):
        """Fifty-five by twenty-three: one front of houses on a lane."""
        t = (0 if i % 2 else 2) if w > d else (1 if i % 2 else 3); self.frame(x, z, w, d); u = 0; names = (('row_1', 'cot_2', 'cot_3'), ('row_3', 'home_1'), ('long_1', 'cot_1', 'cot_3'), ('row_2', 'cot_1', 'cot_3'), ('long_2', 'home_1'), ('manorless',))[i % 5]
        for nm in names:
            a, b = self.size(nm, 0)
            if u + a > 55 or b > 21: continue
            self.at(nm, u, 21 - b, 0, t, rnd); u += a + (1 if rnd.random() < .6 else 3)
        self.lanes([(u, v) for u in range(55) for v in (21, 22)], t, rnd)

    def frame(self, x, z, w, d): self.box = (x, z, w, d)

    def spot(self, u, v, t):
        """A place in the hamlet as drawn (its lane along the front, south) on the ground, turned."""
        x, z, w, d = self.box; return ((x + u, z + v), (x + w - 1 - v, z + u), (x + w - 1 - u, z + d - 1 - v), (x + v, z + d - 1 - u))[t]

    def at(self, nm, u, v, k, t, rnd):
        a, b = self.size(nm, k); P = [self.spot(u, v, t), self.spot(u + a - 1, v + b - 1, t)]; self.lay(nm, min(p[0] for p in P), min(p[1] for p in P), (k + t) % 4, rnd)

    def lanes(self, cells, t, rnd): self.way([self.spot(u, v, t) for u, v in cells], rnd)

    def hedge(self, x, z, w, d, rnd, gap=2, trees=11):
        """About a field: hawthorn, a gate's gap in each long side, an oak left standing here and there."""
        for X in range(x, x + w):
            for Z in range(z, z + d):
                if X in (x, x + w - 1) or Z in (z, z + d - 1):
                    u = X - x if Z in (z, z + d - 1) else Z - z; n = w if Z in (z, z + d - 1) else d
                    if abs(u - n // 2) < gap: self.put(X, G, Z, 'dirt_path'); continue
                    self.put(X, G + 1, Z, 'oak_leaves[distance=7,persistent=true,waterlogged=false]' if (X * 3 + Z * 5) % 7 else 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]')
        for X, Z in ((x + 1, z + 1), (x + w - 2, z + d - 2)):
            if trees and rnd.random() < .5: self.tree(X, Z, rnd.choice(('oak', 'birch')), rnd)

    def sow(self, X, Z, v, crop):
        if v % 8 == 4: self.put(X, G, Z, 'water[level=0]')
        else: self.put(X, G, Z, 'farmland[moisture=7]'); self.put(X, G + 1, Z, crop)

    def great(self, x, z, w, d, i, rnd):
        """One crop as far as one sees, or half of it corn and half in flower."""
        self.hedge(x, z, w, d, rnd); c = CROPS[i % len(CROPS)]; F = rnd.choice(FLOWERS); half = i % 3 == 2; long = w > d
        for X in range(x + 1, x + w - 1):
            for Z in range(z + 1, z + d - 1):
                if self.name(X, G + 1, Z).endswith('_log'): continue
                u, v = (X - x, Z - z) if long else (Z - z, X - x)
                if half and u > (w if long else d) // 2: self.put(X, G + 1, Z, F[(v // 3) % len(F)])
                elif half and u == (w if long else d) // 2: self.put(X, G, Z, 'dirt_path')
                else: self.sow(X, Z, v, c)

    def ribbons(self, x, z, w, d, i, rnd):
        """The open field of a village: ribbons as long as a plough goes in a day, bent like an S, each of another family's corn, a balk of grass between."""
        long = w >= d if i % 2 == 0 else w > d; L, B = (w, d) if long else (d, w); edge = [0]; kinds = []
        while edge[-1] < B: edge.append(edge[-1] + rnd.randint(4, 8)); kinds.append(rnd.choice(CROPS + ('flowers', 'flowers', 'hay', 'grass')))
        F = [rnd.choice(FLOWERS) for _ in kinds]; bend = rnd.choice((-1, 1)) * (2.5 + B / 22)
        for u in range(L):
            for v in range(B):
                q = v + bend * math.sin((u / (L - 1) - .5) * math.pi * 1.6) ; j = next((j for j in range(len(kinds)) if q < edge[j + 1]), len(kinds) - 1); X, Z = (x + u, z + v) if long else (x + v, z + u); f = q - edge[j]; k = kinds[j]
                if u in (0, 1, L - 1, L - 2) or f < 1 and f >= 0: self.put(X, G + 1, Z, 'short_grass') if rnd.random() < .5 else None; continue
                if k == 'flowers': self.put(X, G + 1, Z, F[j][int(f) // 2 % len(F[j])])
                elif k == 'hay':
                    if u % 6 == 3 and 2 <= f < 3: self.put(X, G + 1, Z, 'hay_block[axis=%s]' % ('x' if long else 'z'))
                elif k == 'grass': self.put(X, G + 1, Z, 'short_grass') if rnd.random() < .6 else None
                elif 2 <= f < 3 and (u % 9) == 4: self.put(X, G, Z, 'water[level=0]')
                else: self.put(X, G, Z, 'farmland[moisture=7]'); self.put(X, G + 1, Z, k)

    def pasture(self, x, z, w, d, i, rnd):
        """Grass within rails, a shed against the weather, a trough, a rick."""
        for X in range(x, x + w):
            for Z in range(z, z + d):
                e = X in (x, x + w - 1) or Z in (z, z + d - 1)
                if e:
                    u = X - x if Z in (z, z + d - 1) else Z - z; n = w if Z in (z, z + d - 1) else d
                    if abs(u - n // 2) < 2 and Z == z + d - 1 or abs(u - n // 2) < 2 and X == x: self.put(X, G, Z, 'dirt_path'); continue
                    self.fence(X, Z, x, z, w, d)
                elif rnd.random() < .3: self.put(X, G + 1, Z, rnd.choice(('short_grass',) * 6 + ('dandelion', 'oxeye_daisy', 'fern')))
        self.taken[:] = False
        for X in range(x + 3, x + 17):
            for Z in range(z + 2, z + 9): self.put(X, G + 1, Z, 'air') if self.name(X, G + 1, Z) != 'air' else None
        self.lay('shed_5', x + 3, z + 2, 0, rnd); m, n = x + w - 9, z + d - 8
        for a in range(4): self.put(m + a, G + 1, n, 'water_cauldron[level=3]')
        for a, b, y in [(a, b, y) for a in range(3) for b in range(3) for y in range(1, 4) if y < 3 or (a, b) == (1, 1)]: self.put(x + w - 8 + a, G + y, z + 4 + b, 'hay_block[axis=y]')
        self.tree(x + w // 2 + 4, z + d // 2, 'oak', rnd); self.tree(x + 8, z + d - 6, 'birch', rnd)

    def fence(self, X, Z, x, z, w, d):
        q = {'east': X < x + w - 1 and Z in (z, z + d - 1), 'west': X > x and Z in (z, z + d - 1), 'south': Z < z + d - 1 and X in (x, x + w - 1), 'north': Z > z and X in (x, x + w - 1)}; self.put(X, G + 1, Z, 'oak_fence[%s,waterlogged=false]' % ','.join('%s=%s' % (k, str(q[k]).lower()) for k in ('east', 'north', 'south', 'west')))

    def orchard(self, x, z, w, d, i, rnd):
        """Fruit trees in rows, the grass under them in flower."""
        self.hedge(x, z, w, d, rnd, trees=0); sp = ('cherry', 'oak', 'birch')[i % 3]
        for X in range(x + 5, x + w - 4, 7):
            for Z in range(z + 5, z + d - 4, 6): self.tree(X, Z, sp, rnd)
        for X in range(x + 1, x + w - 1):
            for Z in range(z + 1, z + d - 1):
                if self.name(X, G + 1, Z) == 'air' and rnd.random() < .3: self.put(X, G + 1, Z, rnd.choice(('short_grass', 'short_grass', 'oxeye_daisy', 'dandelion', 'pink_petals[facing=north,flower_amount=3]' if sp == 'cherry' else 'azure_bluet')))

    def vines(self, x, z, w, d, i, rnd):
        """A vineyard: vines on their poles, two high, a way between each row, the presses' shed at its end."""
        long = w > d; L, B = (w, d) if long else (d, w)
        for u in range(L - 1):
            for v in range(1, B - 1):
                X, Z = (x + u, z + v) if long else (x + v, z + u)
                if v % 3 == 1 and 1 < u < L - 2:
                    self.put(X, G, Z, 'coarse_dirt')
                    if u % 4 == 2: self.put(X, G + 1, Z, 'oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]'); self.put(X, G + 2, Z, 'oak_leaves[distance=7,persistent=true,waterlogged=false]')
                    else: self.put(X, G + 1, Z, ('oak_leaves' if (u * 5 + v) % 6 else 'azalea_leaves') + '[distance=7,persistent=true,waterlogged=false]')
                elif v % 3 == 2 and rnd.random() < .5: self.put(X, G, Z, 'dirt_path')

    def ponds(self, x, z, w, d, i, rnd):
        """Two fish ponds with reeds and willows, a jetty."""
        for cx, r in ((x + w * .27, .92), (x + w * .74, .8)):
            for X in range(x, x + w):
                for Z in range(z, z + d):
                    p, q = (X - cx) / (w * .22 if w > d else w * .4), (Z - (z + d / 2)) / (d * .42); e = p * p + q * q + .18 * math.sin(3 * math.atan2(q, p) + i)
                    if e < r: self.put(X, G, Z, 'water[level=0]'); self.put(X, G - 1, Z, 'clay' if rnd.random() < .5 else 'dirt'); self.put(X, G + 1, Z, 'lily_pad') if rnd.random() < .06 else None
                    elif e < r + .28 and rnd.random() < .45: self.put(X, G + 1, Z, rnd.choice(('short_grass', 'fern', 'blue_orchid', 'azure_bluet')))
        self.tree(x + 2, z + 2, 'oak', rnd); self.tree(x + w - 3, z + d - 3, 'birch', rnd)
        for q in range(6): self.put(x + w // 2 - 6 + q, G + 1, z + d // 2, 'spruce_slab[type=bottom,waterlogged=false]')

    def all(self, seed=5):
        rnd = random.Random(seed); self.gone = set(); homes = []; self.taken = Grid(); self.lane = Grid(); n = 0; order = sorted(self.plots); self.done['plots'] = len(order); rnd.shuffle(order)
        for kind, shape, many in QUOTA:
            got = 0
            for apart in (150, 110, 80, 0) if kind in ('hamlet', 'street') else (0,):
                for c in order:
                    if got >= many: break
                    for s in (shape, shape[::-1]) if (c[0] + c[1]) % 2 else (shape[::-1], shape):
                        q = self.group(c, s)
                        if not q: continue
                        x, z, w, d, cells = q; m = x + w / 2, z + d / 2
                        if kind in ('hamlet', 'street', 'orchard') and self.air[x + R:x + R + w, z + R:z + R + d].any(): continue
                        if kind in ('hamlet', 'street') and any(math.hypot(m[0] - a, m[1] - b) < apart for a, b in homes): continue
                        self.gone |= set(cells); self.wipe(x, z, w, d); self.taken[:] = False; self.lane[:] = False; getattr(self, kind)(x, z, w, d, n, rnd)
                        if kind in ('hamlet', 'street'): homes.append(m); self.rest(x, z, w, d, rnd, n)
                        self.done[kind] += 1; self.done['joined'] += len(cells); n += 1; got += 1; break
        # those that stay by themselves: three in five are something else than one more square of corn
        for c in order:
            q = self.group(c, (1, 1))
            if not q or c in self.gone: continue
            x, z, w, d, _c = q; kind = ('croft', None, 'vines', 'ribbons', None, 'orchard', 'croft', 'ribbons', None, 'vines')[n % 10]; n += 1
            if kind in ('croft', 'orchard') and self.air[x + R:x + R + w, z + R:z + R + d].any(): kind = 'vines'
            if kind: self.gone.add(c); self.wipe(x, z, w, d); self.taken[:] = False; self.lane[:] = False; getattr(self, kind)(x, z, w, d, n, rnd); self.done[kind + ' (one plot)'] += 1
        self.homes = homes

    def croft(self, x, z, w, d, i, rnd):
        """One family's house in its garden."""
        self.frame(x, z, w, d); t = i % 4; nm = ('home_1', 'cot_2', 'cot_1')[i // 7 % 3]; a, b = self.size(nm, 0); u = rnd.choice((0, 23 - a)); self.at(nm, u, 21 - b, 0, t, rnd)
        if nm != 'home_1': self.at('shed_2', 23 - 9 if u == 0 else 0, 0, 0, t, rnd)
        self.lanes([(p, v) for p in range(23) for v in (21, 22)], t, rnd); self.rest(x, z, w, d, rnd, i)


class Grid:
    """A map of the ground by its own coordinates."""
    def __init__(self): self.a = np.zeros((2 * R, 2 * R), bool)

    def k(self, q):
        if q == slice(None): return slice(None)
        f = lambda v: slice(v.start + R, v.stop + R) if isinstance(v, slice) else v + R; return tuple(f(v) for v in q)

    def __getitem__(self, q): return self.a[self.k(q)]
    def __setitem__(self, q, v): self.a[self.k(q)] = v
    def __or__(self, o): g = Grid(); g.a = self.a | o.a; return g
    def __invert__(self): g = Grid(); g.a = ~self.a; return g


if __name__ == '__main__':
    T = time.time(); w = Lands(sys.argv[1]); w.plans = {}
    for nm in PLAN:
        d = nbtshot.rd(os.path.join(sys.argv[2], nm + '.nbt')); pal = [p['Name'] + ('[' + ','.join('%s=%s' % v for v in sorted(p['Properties'].items())) + ']' if p.get('Properties') else '') for p in d['palette']]
        w.plans[nm] = (tuple(d['size']), [(*b['pos'], pal[b['state']], (b.get('nbt') or {}).get('id')) for b in d['blocks']])
    w.look(); w.find(); w.all(); w.t.save(sys.argv[1]); print(json.dumps(w.done), [(round(a), round(b)) for a, b in w.homes], round(time.time() - T, 1), 's')
