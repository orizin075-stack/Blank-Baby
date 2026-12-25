"""python3 fields.py <template dir> <yards dir> <folk's growth structures>: (r114) the user: "なんか余白多すぎん", "色彩豊かにすべきところは豊かに". The country about the capital: every fifth plot of the ring of fields bears flowers in rows instead of
one more of corn, the bare ring between the town's moat and the fields orchards and allotments; and before the fortress, where there was only grass a hundred and thirty broad, eight farmsteads by the roads, trenches and dragon's teeth
in a line before the moat, ponds, and woods farther out where they are in no gun's way. Run after strips.py (R 656)."""
import collections, json, math, os, random, sys, time
os.environ.setdefault('R', '656')
import numpy as np
import strips  # noqa: F401  (it knows where nbtshot lies)
import nbtshot
from openways import R, Y0
from strips import G, Strips, load

FLOWERS = (('red_tulip', 'orange_tulip', 'pink_tulip', 'white_tulip'), ('allium', 'allium', 'pink_tulip'), ('cornflower', 'oxeye_daisy'), ('poppy', 'dandelion', 'oxeye_daisy'), ('orange_tulip', 'dandelion', 'red_tulip'), ('pink_tulip', 'white_tulip', 'azure_bluet'))
MEADOW = ('short_grass',) * 5 + ('fern', 'dandelion', 'oxeye_daisy', 'azure_bluet', 'poppy', 'cornflower')
LEAF = '%s_leaves[distance=7,persistent=true,waterlogged=false]'


class Fields(Strips):
    def gardens(self, seed=31):
        """The plots of the belt, each with its water; every fifth in flower."""
        rnd = random.Random(seed); far = np.array([b == 'farmland' for b in self.base])[self.g[:, G - Y0, :]] | np.array([b == 'water' for b in self.base])[self.g[:, G - Y0, :]]
        ax = np.abs(np.arange(2 * R) - R); band = np.maximum(ax[:, None], ax[None, :]); far &= (band > 326) & (band < 480); seen = np.zeros_like(far); plots = []
        for a, b in np.argwhere(far):
            if seen[a, b]: continue
            Q, C = [(a, b)], []; seen[a, b] = True
            while Q:
                q = Q.pop(); C.append(q)
                for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = q[0] + d, q[1] + e
                    if far[n] and not seen[n]: seen[n] = True; Q.append(n)
            if 60 < len(C) < 900: plots.append(C)
        for i, C in enumerate(plots):
            if (i * 7 + i // 11) % 5: continue
            F = rnd.choice(FLOWERS); turn = (max(q[0] for q in C) - min(q[0] for q in C)) > (max(q[1] for q in C) - min(q[1] for q in C)); done = 0
            for a, b in C:
                x, z = int(a) - R, int(b) - R
                if self.name(x, G, z) != 'farmland': continue
                self.put(x, G, z, 'grass_block[snowy=false]'); self.put(x, G + 1, z, F[((b if turn else a) // 2) % len(F)]); done += 1
            self.done['plots in flower'] += 1
        self.done['plots'] = len(plots)

    def country(self, folk, seed=77):
        rnd = random.Random(seed); n = 2 * R; ax = np.abs(np.arange(n) - R); band = np.maximum(ax[:, None], ax[None, :])
        busy = ~(self.top & self.open)
        # what stands there, and the roads, keep their room
        near = busy.copy()
        for _ in range(5): near[1:] |= near[:-1]; near[:-1] |= near[1:]; near[:, 1:] |= near[:, :-1]; near[:, :-1] |= near[:, 1:]
        road = np.minimum(ax[:, None], ax[None, :]) < 20; free = ~near & ~road & (band > 519) & (band < 640)

        def room(a, b, w, d, pad=2):
            return a - pad > 0 and b - pad > 0 and a + w + pad < n and b + d + pad < n and free[a - pad:a + w + pad, b - pad:b + d + pad].all()

        def take(a, b, w, d, pad=2): free[a - pad:a + w + pad, b - pad:b + d + pad] = False

        def spots(lo, hi, w, tries=400):
            for _ in range(tries):
                k = rnd.randrange(4); u, v = rnd.randint(-610, 610), rnd.randint(lo, hi); x, z = ((u, -v), (v, u), (u, v), (-v, u))[k]; yield k, x - w // 2 + R, z - w // 2 + R
        # farmsteads: a house, its yards about a lane
        for i in range(12):
            for k, a, b in spots(585, 615, 27, 900):
                if room(a, b, 27, 27) and not any(math.hypot(a - p, b - q) < 130 for p, q in getattr(self, 'farms', [])):
                    self.farms = getattr(self, 'farms', []) + [(a, b)]; take(a, b, 27, 27); x, z = a - R, b - R; t = {0: 2, 1: 3, 2: 0, 3: 1}[k]         # its front away from the capital's walls: to the field
                    for q in range(27):
                        for w in (12, 13, 14):
                            for X, Z in ((x + q, z + w), (x + w, z + q)): self.put(X, G, Z, 'dirt_path' if rnd.random() < .93 else 'gravel'); self.put(X, G + 1, Z, 'air')
                    four = [(0, 0), (15, 0), (0, 15), (15, 15)]; rnd.shuffle(four); r2 = [folk[('home_1', 'home_2')[i % 2]]]
                    for (p, q), nm in zip(four, ('yard_allot', ('yard_stable', 'yard_timber')[i % 2], 'yard_orchard', None)):
                        if nm: self.set(nm, x + p, z + q, 11, 0 if q == 0 else 2, rnd)
                        else: self.home(folk, ('home_1', 'home_2')[i % 2], x + p - 2, z + q - 2, 0 if q == 0 else 2, rnd)
                    self.done['farmsteads'] += 1; break
        for nm, much, lo, hi, w, low in (('out_trench', 28, 528, 552, 15, -2), ('out_teeth', 28, 526, 546, 15, 0), ('out_pond', 10, 560, 625, 15, -1)):
            for i in range(much):
                for k, a, b in spots(lo, hi, 15):
                    if room(a, b, 15, 15, 1):
                        take(a, b, 15, 15, 1); self.set(nm, a - R, b - R, 15, (2, 3, 0, 1)[k], rnd, low); self.done[nm] += 1; break
        # their corn, hay and flowers, each plot within its hedge
        for i in range(64):
            for k, a, b in spots(568, 625, 21, 80):
                w, d = rnd.choice(((21, 13), (13, 21), (17, 17), (25, 13), (13, 25)))
                if room(a, b, w, d, 1): take(a, b, w, d, 1); self.plot(a - R, b - R, w, d, i, rnd); self.done['plots before the wall'] += 1; break
        # woods, great ones first
        for i in range(210):
            for k, a, b in spots(566, 632, 1, 60):
                r = rnd.randint(15, 21) if i < 50 else rnd.randint(7, 13)
                if not room(a - r, b - r, 2 * r, 2 * r, 0): continue
                sp = ('oak', 'oak', 'birch', 'spruce', 'dark_oak', 'cherry')[rnd.choice((0, 0, 1, 2, 2, 3, 3, 4, 5))]; stems = []
                for _ in range(r * 7):
                    t = rnd.random() * 6.283; q = r * math.sqrt(rnd.random()) * .85; x, z = round(a + math.cos(t) * q), round(b + math.sin(t) * q)
                    if all(math.hypot(x - p, z - s) >= (4.4 if sp != 'dark_oak' else 6) for p, s in stems): stems.append((x, z))
                for x, z in stems: self.tree(x - R, z - R, sp, rnd)
                for _ in range(r * 9):
                    x, z = a + rnd.randint(-r, r), b + rnd.randint(-r, r)
                    if self.name(x - R, G + 1, z - R) in ('air', 'light') and self.name(x - R, G, z - R) == 'grass_block': self.put(x - R, G + 1, z - R, rnd.choice(('fern', 'short_grass', 'fern', 'brown_mushroom' if sp == 'dark_oak' else 'lily_of_the_valley', 'azalea' if rnd.random() < .3 else 'short_grass')))
                take(a - r, b - r, 2 * r, 2 * r, 0); self.done['woods'] += 1; self.done['trees'] += len(stems); break
        # the meadow, in drifts
        W = [(rnd.random() * .09 + .02, (rnd.random() * .09 + .02) * rnd.choice((-1, 1)), rnd.random() * 6.3) for _ in range(6)]
        for a, b in np.argwhere(~busy & (band > 517) & (band < 652)):
            x, z = int(a) - R, int(b) - R; v = sum(math.sin(p * x + q * z + o) for p, q, o in W)
            if rnd.random() < max(0, v - .6) * .16 and self.name(x, G, z) == 'grass_block' and self.name(x, G + 1, z) == 'air': self.put(x, G + 1, z, rnd.choice(MEADOW)); self.done['meadow'] += 1

    def plot(self, x, z, w, d, i, rnd):
        kind = ('wheat[age=7]', 'flowers', 'wheat[age=7]', 'hay', 'beetroots[age=3]', 'flowers', 'carrots[age=7]', 'pumpkins')[i % 8]; F = rnd.choice(FLOWERS); long = w > d; gate = rnd.randrange(3, max(w, d) - 3)
        for p in range(w):
            for q in range(d):
                X, Z = x + p, z + q; e = p in (0, w - 1) or q in (0, d - 1); u, v = (p, q) if long else (q, p)
                if self.name(X, G + 1, Z) not in ('air', 'light'): self.put(X, G + 1, Z, 'air')
                if e:
                    if v == 0 and abs(u - gate) < 2: self.put(X, G, Z, 'dirt_path'); continue
                    self.put(X, G + 1, Z, 'oak_leaves[distance=7,persistent=true,waterlogged=false]' if (p * 3 + q * 5) % 7 else 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]')
                elif kind == 'hay':
                    if u % 5 == 2 and v % 4 == 2: self.put(X, G + 1, Z, 'hay_block[axis=%s]' % ('x' if long else 'z')); self.put(X, G + 2, Z, 'hay_block[axis=y]') if (u + v) % 3 == 0 else None
                    elif rnd.random() < .5: self.put(X, G + 1, Z, 'short_grass')
                elif kind == 'flowers': self.put(X, G + 1, Z, F[(v // 2) % len(F)])
                elif kind == 'pumpkins':
                    self.put(X, G, Z, 'coarse_dirt' if v % 3 else 'dirt_path')
                    if v % 3 == 1 and rnd.random() < .55: self.put(X, G + 1, Z, 'pumpkin' if i % 16 < 8 else 'melon')
                elif v % 6 == 3 and v < (d if long else w) - 2: self.put(X, G, Z, 'water[level=0]')
                else: self.put(X, G, Z, 'farmland[moisture=7]'); self.put(X, G + 1, Z, kind)

    def home(self, folk, nm, x, z, k, rnd):
        w, h, d = folk[nm][0]; self.plans[nm] = folk[nm]; m = max(w, d); self.set(nm, x + (15 - m) // 2, z + (15 - m) // 2, m, k, rnd)

    def tree(self, x, z, sp, rnd):
        h = {'oak': 5, 'birch': 7, 'spruce': 9, 'dark_oak': 7, 'cherry': 5}[sp] + rnd.randint(0, 2); L = LEAF % sp; self.put(x, G, z, 'dirt')
        cells = {}
        if sp == 'spruce':
            for y in range(2, h + 2): r = max(0, min(3, (h + 2 - y) * .45 + (.9 if y % 2 else 0))); cells.update({(i, y, j): 1 for i in range(-3, 4) for j in range(-3, 4) if i * i + j * j <= r * r + .3})
        else:
            for _ in range(3 if sp != 'birch' else 1):
                ox, oz, oy = rnd.randint(-1, 1), rnd.randint(-1, 1), h + rnd.randint(-1, 0) - (1 if sp == 'birch' else 0); r = {'oak': 2.5, 'birch': 1.9, 'dark_oak': 3.0, 'cherry': 2.7}[sp]
                cells.update({(ox + i, oy + y, oz + j): 1 for i in range(-3, 4) for j in range(-3, 4) for y in range(-2, 3) if i * i + j * j + y * y * (1.7 if sp != 'birch' else .7) <= r * r + rnd.random() * .9})
        for y in range(1, h + (1 if sp == 'spruce' else 0)): cells.pop((0, y, 0), None); self.put(x, G + y, z, sp + '_log[axis=y]')
        for (i, y, j) in cells:
            if y > 1 and self.name(x + i, G + y, z + j) in ('air', 'light'): self.put(x + i, G + y, z + j, L)


if __name__ == '__main__':
    T = time.time(); w = Fields(sys.argv[1]); w.plans = load(sys.argv[2]); folk = {}
    for nm in ('home_1', 'home_2'):
        d = nbtshot.rd(os.path.join(sys.argv[3], nm + '.nbt')); pal = [p['Name'] + ('[' + ','.join('%s=%s' % v for v in sorted(p['Properties'].items())) + ']' if p.get('Properties') else '') for p in d['palette']]
        folk[nm] = (d['size'], [(*b['pos'], pal[b['state']], (b.get('nbt') or {}).get('id')) for b in d['blocks']]); print(nm, d['size'])
    w.look(); w.top = w.bare(); w.gardens(); w.country(folk)
    w.ring(328, 341, ('yard_orchard', 'yard_allot', 'yard_orchard', 'yard_pool'), 9, None, None)
    w.t.save(sys.argv[1]); print(json.dumps(w.done), round(time.time() - T, 1), 's')
