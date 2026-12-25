"""python3 strips.py <template dir> <yards dir>: (r114) the user: "なんか余白多すぎん". Behind the town's wall a ring of bare grass lay nineteen broad right round the capital, behind the king's own wall another; and the avenues to the west and
the east gate broke off ten blocks before it, and had a hole of grass in them where a gun was set. Now the avenues go through, the first ring is the garrison's (camps, shell parks, drill grounds, stables, armourers, watch-towers, magazines, bakehouses,
orchards and plots for a siege: tools/mc/yards.py), the second the king's garden, and what is left between them is paved. A way stays open along the walls' foot and to every door. Run after openways.py, before arms.py."""
import collections, glob, json, os, random, re, sys, time
os.environ.setdefault('R', '344')
import numpy as np
import template_io
from anvil import Typed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'worldshot'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'mc'))
import dyes
import nbtshot
from openways import Ways, R, Y0
from arms import HOUSE, SOLDIER, slots, stack

G = 64
TOWN = ('yard_camp', 'cot_1', 'yard_shells', 'yard_allot', 'cot_2', 'yard_stable', 'yard_tower', 'cot_3', 'yard_bake', 'yard_drill', 'cot_1', 'yard_magazine', 'yard_smith', 'cot_2', 'yard_orchard', 'yard_timber', 'cot_3', 'yard_pool')
WARD = ('court_trees', 'court_parterre', 'court_pool', 'court_trees', 'court_guard', 'court_parterre', 'court_pavilion')
WILD = ('grass_block', 'short_grass', 'tall_grass', 'fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'air', 'light', 'dirt')
TURN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def turned(s, k):
    """A state after so many quarter turns, the south going to the west."""
    for _ in range(k):
        if '[' not in s: return s
        n, p = s[:-1].split('[', 1); q = dict(v.split('=') for v in p.split(',')); o = dict(q)
        if q.get('facing') in TURN: o['facing'] = TURN[q['facing']]
        if q.get('axis') in ('x', 'z'): o['axis'] = 'z' if q['axis'] == 'x' else 'x'
        if 'rotation' in q: o['rotation'] = str((int(q['rotation']) + 4) % 16)
        for a, b in TURN.items():
            if a in q: o[b] = q[a]
        s = n + '[' + ','.join('%s=%s' % v for v in sorted(o.items())) + ']'
    return s


def load(folder):
    out = {}
    for f in glob.glob(os.path.join(folder, 'growth', 'folk', '*_*.nbt')):
        n = os.path.basename(f)[:-4]
        if not n.startswith(('yard_', 'court_', 'nook_', 'mini_', 'out_', 'cot_')): continue
        d = nbtshot.rd(f); pal = [p['Name'] + ('[' + ','.join('%s=%s' % v for v in sorted(p['Properties'].items())) + ']' if p.get('Properties') else '') for p in d['palette']]
        out[n] = (d['size'], [(*b['pos'], pal[b['state']], (b.get('nbt') or {}).get('id')) for b in d['blocks']])
    return out


class Strips(Ways):
    def bare(self):
        """Grass with nothing on it, as [x + R, z + R]."""
        n = 2 * R; g = self.g; wild = np.array([b in WILD for b in self.base]); grass = np.array([b == 'grass_block' for b in self.base])
        top = grass[g[:, G - Y0, :]] & wild[g[:, G + 1 - Y0, :]]
        self.open = np.ones((n, n), bool)
        for y in range(G + 1, G + 15): self.open &= wild[g[:, y - Y0, :]]
        return top

    def avenues(self):
        """The avenue's own paving, where grass lies in it."""
        n = 0
        for k in range(4):
            for v in range(118, 297):
                for u in range(-9, 10):
                    x, z = ((u, -v), (v, u), (u, v), (-v, u))[k]
                    if not self.top[x + R, z + R]: continue
                    s = 'smooth_quartz' if abs(u) == 9 else 'polished_andesite' if abs(u) in (0, 1, 6) else ('andesite', 'stone_bricks')[(x + z) % 2]
                    self.put(x, G, z, s); self.top[x + R, z + R] = False; n += 1
                    if self.name(x, G + 1, z) in ('short_grass', 'tall_grass', 'dandelion', 'poppy', 'fern'): self.put(x, G + 1, z, 'air')
        self.done['avenue'] += n

    def ring(self, lo, hi, of, seed, pave, kerb):
        """Between two squares about the middle: yard after yard, then the small ones, then the ways between them."""
        rnd = random.Random(seed); n = 2 * R; ax = np.abs(np.arange(n) - R); band = np.maximum(ax[:, None], ax[None, :]); inside = (band >= lo) & (band <= hi)
        free = self.top & self.open & inside
        # what one walks out of keeps its way: doors, ladders, stairs, and what guns and gear stand there
        keep = np.array([any(q in b for q in ('door', 'ladder', 'stairs', 'gate', 'charging', 'hopper', 'chest', 'concrete')) for b in self.base]); shut = np.zeros((n, n), bool)
        for y in range(G, G + 4): shut |= keep[self.g[:, y - Y0, :]]
        for e in json.load(open(os.path.join(self.t.folder, 'garrison.json')))['entries']:
            if abs(e['x']) <= R and abs(e['z']) <= R and e['y'] < 70:
                r = 7 if 'helipad' in str(e.get('post')) else 4 if e['role'] == 'TANK' else 1
                shut[max(0, int(e['x']) + R - r):int(e['x']) + R + r + 1, max(0, int(e['z']) + R - r):int(e['z']) + R + r + 1] = True
        blocked = shut.copy()
        for a, b in np.argwhere(shut & (band >= lo - 6) & (band <= hi + 6)): blocked[max(0, a - 2):a + 3, max(0, b - 2):b + 3] = True
        free &= ~blocked; last = collections.deque(maxlen=3); self.used = np.zeros((n, n), bool)
        for size, names, gap in ((11, of, 2), (7, ('nook_1', 'nook_3', 'nook_5', 'nook_2', 'nook_4', 'nook_3'), 1), (5, ('mini_2', 'mini_4', 'mini_3'), 1)):
            i = rnd.randrange(len(names))
            for a, b in self.places(free, size, gap, lo, hi):
                x, z = a - R, b - R; k = 2 if abs(z) >= abs(x) and z > 0 else 0 if abs(z) >= abs(x) else 3 if x < 0 else 1   # its front to the town's middle
                self.set(names[i % len(names)], x, z, size, k, rnd); i += 1
                free[a - gap:a + size + gap, b - gap:b + size + gap] = False; self.used[a:a + size, b:b + size] = True; self.done[names[0].split('_')[0] + str(size)] += 1
        if pave is None: return                                             # (in the country the grass between them stays)
        left = self.top & inside & ~self.used & self.open
        for a, b in np.argwhere(left):
            x, z = int(a) - R, int(b) - R; edge = self.used[max(0, a - 1):a + 2, max(0, b - 1):b + 2].any(); s = kerb if edge else pave[0] if (x // 2 + z // 2) % 2 else pave[1]
            self.put(x, G, z, s); self.done['paved'] += 1
            if self.name(x, G + 1, z) not in ('air', 'light'): self.put(x, G + 1, z, 'air')

    def places(self, free, size, gap, lo, hi):
        """Low corners of free squares: row by row along the wall, side after side."""
        f = free.copy(); n = f.shape[0]; s = np.zeros((n + 1, n + 1), int); mid = (lo + hi) / 2
        s[1:, 1:] = np.cumsum(np.cumsum(f, 0), 1); w = s[size:, size:] - s[:-size, size:] - s[size:, :-size] + s[:-size, :-size]
        c = np.argwhere(w == size * size); d = np.maximum(abs(c[:, 0] + size / 2 - R), abs(c[:, 1] + size / 2 - R))
        side = np.where(abs(c[:, 1] + size / 2 - R) >= abs(c[:, 0] + size / 2 - R), np.where(c[:, 1] < R, 0, 2), np.where(c[:, 0] < R, 3, 1)); run = np.where(side % 2 == 0, c[:, 0], c[:, 1])
        for i in np.lexsort((run, abs(d - mid).round() if size == 11 else np.zeros(len(c)), side)):
            a, b = c[i]
            if f[a:a + size, b:b + size].all():
                f[a - gap:a + size + gap, b - gap:b + size + gap] = False; yield int(a), int(b)

    def set(self, name, x, z, size, k, rnd, low=0):
        (w, h, d), blocks = self.plans[name]; ox, oz = max(0, (size - w) // 2), max(0, (size - d) // 2); m = size - 1
        if name.startswith('cot'):                                      # each in colours of its own (tools/mc/dyes.py)
            self.hue = getattr(self, 'hue', 0) + 1; q = dyes.pick('folk', self.hue); blocks = [(a, y, b, dyes.dye(s, q), be) for a, y, b, s, be in blocks]
        for i in range(size):
            for j in range(size):
                for y in range(G + 1, G + 3):
                    if self.name(x + i, y, z + j) not in ('air', 'light'): self.put(x + i, y, z + j, 'air')
        for a, y, b, s, be in sorted(blocks, key=lambda q: q[1]):
            a, b = a + ox, b + oz
            if a > m or b > m: continue
            if s == 'minecraft:air' and y + low > 2: continue
            for _ in range(k): a, b = m - b, a
            p = x + a, G + y + low, z + b; self.put(*p, turned(s, k))
            if be:
                n = {'id': be, 'keepPacked': Typed(1, 0)}
                if 'barrel' in be or 'chest' in be: n['Items'] = slots([stack(i, rnd.randint(lo, hi)) for i, lo, hi in rnd.sample(SOLDIER if name.startswith('yard') else HOUSE, rnd.randint(3, 6))]); self.done['stocked'] += 1
                self.t.set_be(*p, n)


if __name__ == '__main__':
    T = time.time(); w = Strips(sys.argv[1]); w.plans = load(sys.argv[2]); w.look(); w.top = w.bare(); w.avenues()
    w.ring(277, 302, TOWN, 7, ('cobblestone', 'andesite'), 'stone_bricks')
    w.ring(94, 114, WARD, 8, ('smooth_sandstone', 'sandstone'), 'smooth_quartz')
    w.t.save(sys.argv[1]); print(json.dumps(w.done), round(time.time() - T, 1), 's')
