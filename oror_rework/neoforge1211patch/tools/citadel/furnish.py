"""python3 furnish.py <template dir> [report.json]: (r114, the user: "建築って内装も重要だからね 内容が悪いとがっかりするから", "もうちょい細かく凝った内装にして") the insides of the capital's nine hundred buildings, by the same hand as the countries'
houses and castles (tools/mc/interiors.py): rooms, posts and beams, furniture to each room's use, shelves, curtains, lamps. What is there stays: beds, chests, shops' fittings, and where people are posted nothing is put. Run after tidy.py and before lights.py."""
import collections, json, os, pickle, re, sys, time
os.environ.setdefault('Y1', '200')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools', 'mc'))
import numpy as np
import template_io, walk_all as W
from anvil import Typed
import interiors as I

R, Y0 = W.R, W.Y0
BE = {'campfire': 'campfire', 'soul_campfire': 'campfire', 'barrel': 'barrel', 'smoker': 'smoker', 'furnace': 'furnace', 'blast_furnace': 'blast_furnace', 'decorated_pot': 'decorated_pot', 'lectern': 'lectern', 'chiseled_bookshelf': 'chiseled_bookshelf', 'brewing_stand': 'brewing_stand', 'jukebox': 'jukebox'}
FURN = re.compile('bed$|chest|barrel|table|smoker|furnace|loom|lectern|bookshelf|cauldron|anvil|grindstone|stonecutter|brewing|composter|carpet|pot$|potted|candle|hay|campfire|jukebox|note_block|target')
PALACE = (-64, 64, -90, 72)


class Room(I.In):
    """A building in its window of the capital: come to from all sides at once, its stairs as they are."""
    paint = False
    def ways_up(self): pass
    def open_way(self): pass
    def panel(self, r, use): pass

    def part(self, r, deep=0):
        n = sum(bool(FURN.search(I.name(self.g.get(x + dx, r.y + v, z + dz)) or '')) for x, z in r.S for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) for v in (0, 1)); r.rich = n > .5 * len(r.S)
        return [r] if r.rich or self.kind in ('castle', 'tower', 'gate') else super().part(r, deep)

    def furnish(self, r, use):
        for x, z in r.S:                                                    # no torch stands on the floor of a room
            if I.name(self.g.get(x, r.y, z)) in ('torch', 'soul_torch') and use not in ('store', 'attic', 'granary', 'smithy', 'guard'): self.g.set(x, r.y, z, 'light[level=14,waterlogged=false]'); r.busy.discard((x, z))
        if getattr(r, 'rich', False): return
        super().furnish(r, use)


# a house with the block of one trade in it: its people live by that
TRADE = {'smithing': 'workshop', 'anvil': 'workshop', 'grindstone': 'workshop', 'blast_furnace': 'workshop', 'loom': 'weave', 'brewing': 'herbal', 'stonecutter': 'mason', 'smoker': 'kitchen', 'cartography': 'study', 'lectern': 'study', 'composter': 'tack', 'fletching': 'workshop'}
for _v in set(TRADE.values()): I.HOUSE['cap_' + _v] = ([_v, 'hall', 'kitchen', 'store'], ['living', 'bedroom', 'bedroom', 'study', 'weave'], ['attic', 'store', 'bedroom'])


def kind(c, size, lo, hi):
    n = lambda *q: sum(v for k, v in c.items() if any(t in k for t in q))
    if PALACE[0] <= lo[0] and hi[0] <= PALACE[1] and PALACE[2] <= lo[2] and hi[2] <= PALACE[3]: return 'castle'
    if n('_bed') >= 16: return 'barracks'
    if n('anvil') and n('blast_furnace', 'furnace') and n('smithing', 'grindstone'): return 'forge'
    if n('bookshelf') >= 16: return 'hall_1'
    if n('_bed') >= 12 and n('barrel') >= 3: return 'tavern'
    if size[0] <= 13 and size[2] <= 13 and size[1] >= 18: return 'tower'
    if not n('_bed') and max(size[0], size[2]) <= 18 and size[1] <= 9 and not any(n(q) for q in TRADE): return 'gate' if n('chest') else 'store'
    t = [v for q, v in TRADE.items() if n(q)]
    if t and (lo[0] + lo[2]) % 3: return 'cap_' + t[(lo[0] * 5 + lo[2]) % len(t)]
    return 'home_2' if n('_bed') or size[1] > 5 else ('shop_1', 'store', 'shop_5', 'cot_1')[(lo[0] * 7 + lo[2] * 3) % 4]


def quarter(x, z):
    """(the user: "デザインは統一しないでね 場所と国に合わせたデザインに") Each ward of ninety-six by ninety-six has houses of its own kind, never that of the ward beside it: 0 tiled stoves and corner benches, 1 open hearths, 2 black and white tiles; here and there one of another kind among them."""
    return (x // 96 + 2 * (z // 96) + (x * 7 + z * 13) % 11 // 10) % 3


def one(a):
    i, cells, lo, hi, seeds, posts, guns, kings, style, kd = a; at = (lo[0], lo[1], lo[2]); g = I.Grid(hi[0] - lo[0] + 1, hi[2] - lo[2] + 1); g.c = {p: s for p, s in cells.items()}
    size = (g.w, hi[1] - lo[1] + 1, g.d); h = Room(g, size, None, style, kd, seed=i, start=frozenset(seeds)); h.marks = posts; h.clear = guns; h.throne = kings; h.skip = i * 5 % 19 if kd == 'castle' else 0; h.hand = quarter(lo[0], lo[2]); h.lining = kd not in ('castle', 'tower', 'gate'); h.left = {'banner': 6, 'pot': 8} if kd == 'castle' else {'banner': int(i % 3 == 0), 'pot': int(i % 4 == 0)}; h.fires = 1 if kd in ('castle', 'tavern', 'barracks') else int(i % 4 == 0)
    old = dict(g.c)
    try: h.run()
    except StopIteration as ex: raise RuntimeError(str(a[0])) from ex
    new = {p for p, s in g.c.items() if (old.get(p) or I.AIR).split('[')[0] != s.split('[')[0]}; out = {}
    for p, s in g.c.items():
        o = old.get(p) or I.AIR
        if s == o or not (0 <= p[0] < size[0] and 0 <= p[2] < size[2]): continue
        if s.split('[')[0] == o.split('[')[0] and not any((p[0] + dx, p[1], p[2] + dz) in new for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue          # (a fence at the window's edge knows nothing of its neighbour)
        out[(p[0] + at[0], p[1] + at[1], p[2] + at[2])] = s
    return i, kd, h.put_n, h.log, out


def work(g, names, seen, posts, guns, kings, style, off, kind_of, T):
    """g [x, y, z] -> the number of the state; seen: where one can walk to. {(x, y, z): the state that comes there}"""
    import multiprocessing
    base = np.array([n.split(':', 1)[1].split('[')[0] for n in names]); solid = np.array([W.tall(n) for n in names], np.float32)[g] >= .9; roof = np.zeros_like(solid)
    for k in range(2, 25): roof[:, :-k, :] |= solid[:, k:, :]
    def side(ax, s):
        o = np.zeros_like(solid)
        for k in range(1, 23): o |= np.roll(solid, -s * k, axis=ax)
        return o
    w4 = side(0, 1) & side(0, -1) & side(2, 1) & side(2, -1); ok = seen & roof & w4 & np.roll(w4, -1, axis=1); idx = set(map(tuple, np.argwhere(ok).tolist())); rooms = []
    while idx:
        s = idx.pop(); C, Q = [s], [s]
        while Q:
            x, y, z = Q.pop()
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1)):
                if q in idx: idx.discard(q); C.append(q); Q.append(q)
        if len(C) >= 9: rooms.append(sorted(C))
    rooms.sort(); own, par = {}, list(range(len(rooms)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, C in enumerate(rooms):
        for x, y, z in C:
            j = own.setdefault((x, z), i)
            if find(j) != find(i): par[find(i)] = find(j)
    B = collections.defaultdict(list)
    for i in range(len(rooms)): B[find(i)].append(i)
    jobs = []
    for i, L in sorted(B.items()):
        A = np.concatenate([np.array(rooms[k]) for k in L])
        if len(A) < 12: continue
        lo, hi = np.maximum(0, A.min(0) - [3, 1, 3]), np.minimum(np.array(g.shape) - 1, A.max(0) + [3, 9, 3]); sub = g[lo[0]:hi[0] + 1, lo[1]:hi[1] + 1, lo[2]:hi[2] + 1]; c = collections.Counter(base[v] for v in sub.ravel() if FURN.search(base[v]))
        cells = {(int(x), int(y), int(z)): names[sub[x, y, z]] for x, y, z in np.argwhere(sub >= 0)}; w = np.argwhere(seen[lo[0]:hi[0] + 1, lo[1]:hi[1] + 1, lo[2]:hi[2] + 1]); m = np.array(sub.shape) - 1; rf = roof[lo[0]:hi[0] + 1, lo[1]:hi[1] + 1, lo[2]:hi[2] + 1]
        seeds = {(int(x), int(y), int(z)) for x, y, z in w if x in (0, 1, m[0], m[0] - 1) or z in (0, 1, m[2], m[2] - 1) or not rf[x, y, z]}
        if not seeds: continue
        pl = {(int(p[0] - lo[0]) + dx, int(p[1] - lo[1]) + dy, int(p[2] - lo[2]) + dz) for p in posts if all(lo[k] <= p[k] <= hi[k] for k in range(3)) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1)}
        kg = {(int(p[0] - lo[0]), int(p[1] - lo[1]), int(p[2] - lo[2])) for p in kings if all(lo[k] <= p[k] <= hi[k] for k in range(3))}
        gn = {(int(p[0] - lo[0]) + dx, int(p[1] - lo[1]) + dy, int(p[2] - lo[2]) + dz) for p in guns if all(lo[k] - 7 <= p[k] <= hi[k] + 7 for k in range(3)) for dx in range(-6, 7) for dz in range(-6, 7) for dy in range(-2, 5)}          # (about a gun nothing stands)
        sl, sh = tuple(int(v) for v in A.min(0) + off), tuple(int(v) for v in A.max(0) + off); jobs.append((i, cells, tuple(int(v) for v in lo), tuple(int(v) for v in hi), seeds, pl, gn, kg, style, kind_of(c, tuple(sh[k] - sl[k] + 1 for k in range(3)), sl, sh)))
    print('buildings', len(jobs), 'of', len(B), 'kinds', dict(collections.Counter(j[9] for j in jobs)), round(time.time() - T, 1), flush=True); things = undone = 0; made = {}; uses = collections.Counter(); todo = {j[0] for j in jobs}
    with multiprocessing.Pool(4) as pool:
        for i, kd, k, log, out in pool.imap(one, list(jobs), chunksize=4):
            todo.discard(i); things += k; uses.update(u.split()[0] for _y, _s, u in log); undone += sum('UNDONE' in u for _y, _s, u in log)
            for p, s in out.items(): made.setdefault(p, s)
    if todo: sys.exit('NOT DONE: %s' % sorted(todo)[:9])
    print('things', things, 'rooms', sum(uses.values()), 'undone', undone, dict(uses.most_common(30)), round(time.time() - T, 1)); return made


def be_of(s):
    b = s.split('[')[0].split(':')[-1]; return 'banner' if b.endswith('banner') else BE.get(b)


def main():
    T = time.time(); folder = sys.argv[1]; t = template_io.Template(folder); g, names = W.load(t); base = np.array([n.split(':', 1)[1].split('[')[0] for n in names])
    seen = W.walk(np.array([W.tall(n) for n in names], np.float32)[g], (base == 'ladder')[g], (base == 'water')[g], (R, 65 - Y0, R + 335)); J = json.load(open(os.path.join(folder, 'garrison.json')))
    at = lambda e: (round(e['x']) + R, round(e['y']) - Y0, round(e['z']) + R); E = J['entries']
    made = work(g, names, seen, {at(e) for e in E if not e.get('vehicle')}, {at(e) for e in E if e.get('vehicle')}, {at(e) for e in E if e['role'] == 'KING'}, 'folk', np.array([-R, Y0, -R]), kind, T); n = 0
    for p, s in made.items():
        q = (p[0] - R, p[1] + Y0, p[2] - R)
        if t.set(*q, s):
            n += 1; e = be_of(s)
            if e: t.set_be(*q, {'id': 'minecraft:' + e, 'keepPacked': Typed(1, 0)})
    t.save(folder); print('cells', n, round(time.time() - T, 1))


if __name__ == '__main__': main()
