"""kit.py: a film's page is written here (films_*.py) and read by movie/client/stage/Film.java in the game and by player.js before it. The film's own room: the one it is about stands at (0, 0, 0) and looks along +z, where the eye mostly is; +y up; a tick is a twentieth."""
import json, math, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks as B

def P(**kw): return {a: list(v) for a, v in kw.items()}
def join(*d):
    o = {}
    for x in d: o.update({a: list(v) for a, v in x.items()})
    return o
# plain ones, that need no measure
HUMAN = {
    'rest': {},
    'stand': P(arm_r=[.05, 0, .08], arm_l=[.05, 0, -.08]),
    'look_up': P(arm_r=[-.05, 0, .16], arm_l=[-.10, 0, -.10], fore_l=[-.4, 0, 0], torso=[-.03, .10, 0], head=[-.18, -.06, 0], leg_r=[-.05, 0, .05], leg_l=[.06, 0, -.05]),
    'cross': P(arm_r=[-.12, 0, 1.32], fore_r=[-.20, 0, 0], arm_l=[-.12, 0, -1.32], fore_l=[-.20, 0, 0], torso=[-.10, 0, 0], head=[.30, 0, 0], leg_r=[.10, 0, .05], shin_r=[.30, 0, 0], leg_l=[.22, 0, -.05], shin_l=[.45, 0, 0]),
    'fold': P(arm_r=[-.95, -.35, .20], fore_r=[-1.35, 0, 0], arm_l=[-.95, .35, -.20], fore_l=[-1.35, 0, 0], torso=[.42, 0, 0], head=[.55, 0, 0], leg_r=[-1.25, 0, .08], shin_r=[1.75, 0, 0], leg_l=[-1.05, 0, -.08], shin_l=[1.65, 0, 0]),
    'offer': P(arm_r=[-.70, 0, .55], fore_r=[-.55, 0, 0], arm_l=[.12, 0, -.14], torso=[-.02, .12, 0], head=[-.04, -.10, 0], leg_r=[-.08, 0, .06], leg_l=[.10, 0, -.06]),
}
def step(l, a=.55):
    """The legs of a stride: l=1 the left before, -1 the right."""
    return P(leg_l=[-a * l, 0, -.02], leg_r=[a * l, 0, .02], shin_l=[.12 if l > 0 else .42, 0, 0], shin_r=[.42 if l > 0 else .12, 0, 0])


def ease(m, u):
    u = max(0, min(1, u)); return dict(l=lambda: u, i=lambda: u ** 3, o=lambda: 1 - (1 - u) ** 3, e=lambda: 1 if u >= 1 else 1 - 2 ** (-10 * u), b=lambda: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2, h=lambda: 0).get(m, lambda: u * u * (3 - 2 * u))()
def track(tr, t, d=None):
    """As player.js and Track.java read it."""
    if tr is None: return d
    if not isinstance(tr, (list, tuple)): return [tr]
    if not isinstance(tr[0], (list, tuple)): return list(tr)
    v = lambda i: [x for x in tr[i][1:] if not isinstance(x, str)]; n = len(tr)
    if t <= tr[0][0]: return v(0)
    if t >= tr[-1][0]: return v(n - 1)
    i = 0
    while i < n - 2 and t >= tr[i + 1][0]: i += 1
    a, b, m, h = v(i), v(i + 1), tr[i][-1] if isinstance(tr[i][-1], str) else 's', tr[i + 1][0] - tr[i][0]; u = (t - tr[i][0]) / h
    if m == 'c':
        p = v(i - 1) if i and tr[i - 1][0] < tr[i][0] else None; q = v(i + 2) if i + 2 < n and tr[i + 2][0] > tr[i + 1][0] else None; h0 = tr[i][0] - tr[i - 1][0] if p else h; h1 = tr[i + 2][0] - tr[i + 1][0] if q else h; o = []
        for j in range(min(len(a), len(b))): s = b[j] - a[j]; m0 = ((a[j] - p[j]) / h0 * h + s / h * h0) / (h0 + h) * h if p else s; m1 = ((q[j] - b[j]) / h1 * h + s / h * h1) / (h1 + h) * h if q else s; o.append((2 * u ** 3 - 3 * u * u + 1) * a[j] + (u ** 3 - 2 * u * u + u) * m0 + (3 * u * u - 2 * u ** 3) * b[j] + (u ** 3 - u * u) * m1)
        return o
    e = ease(m, u); return [x + (y - x) * e for x, y in zip(a, b)]
moves = lambda tr: isinstance(tr, (list, tuple)) and len(tr) > 1 and isinstance(tr[0], (list, tuple))


class Film:
    def __init__(self, who, ticks, kind='intro'): self.j = dict(who=who, kind=kind, ticks=ticks, rooms={'0': {}}, things=[], post=[], shake=[], poses={}, bodies=[who], sounds=[], base=[[0, 0]]); self.sets = {}; self.pre = []; self.lumps = {}
    def cam(self, *k): self.j['cam'] = [list(q) for q in k]; return self
    def base(self, *k): self.j['base'] = [list(q) for q in k]; return self
    def room(self, n, sky=None, fog=(40, 120), **kw): self.j['rooms'][str(n)] = dict(sky=sky, fog=fog, **kw); return self
    def pose(self, **kw): self.j['poses'].update(kw); return self
    def _mesh(self, src, amb, lamp, piece=None, out=True, eyes=None, cut=None): k = f'{src}|{amb}|{lamp}|{piece}|{out}|{hash(eyes)}|{cut}'; self.sets.setdefault(k, (src, amb, lamp, piece, out, eyes, cut)); return k
    def set(self, src, at=(0, 0, 0), mid=None, amb=(1, 1, 1), lamp=(1, .72, .38), out=True, piece=None, pre=False, move=None, **kw):
        """move: dict(by, n, how, v, amp, span): it is laid in slices (by 'y': layers from below; 'r': rings from the middle; 'z', 'x': rows; 'c<size>': squares of the ground), and each goes its own way: how 'fall' (each comes down into its place), 'lift', 'part' (to both sides), 'out', 'glitch'."""
        o = got(src); mid = mid if mid is not None else LAND_MID if src.split('@')[0] == 'land' else [o.w / 2, 0, o.d / 2]; cut = None
        if move: move = dict(dict(by='y', n=16, how='fall', amp=6, span=.25), **move); cut = (move['by'], move['n'], tuple(mid)); kw['move'] = move
        t = dict(k='set', src=src, at=at, mid=list(mid), amb=list(amb), lamp=list(lamp), out=out, mesh=self._mesh(src, tuple(amb), tuple(lamp), piece, out, None, cut), **kw)
        if piece: t['piece'] = piece
        (self.pre if pre else self.j['things']).append(t); return t
    def add(self, k, **kw): t = dict(k=k, **kw); self.j['things'].append(t); return t
    def actor(self, pose, who=None, **kw):
        for p in pose:
            if p[1] in HUMAN: self.j['poses'].setdefault(p[1], HUMAN[p[1]])
        return self.add('actor', who=who or self.j['who'], pose=[list(p) for p in pose], **kw)
    def lump(self, blocks, how, on, **kw):
        n = blocks if isinstance(blocks, str) else 'l:' + ','.join(blocks); self.lumps[n] = ['grass_block', 'grass_block', 'dirt', 'stone', 'grass_block', 'dirt'] if blocks == 'ground' else list(blocks); return self.add('lumps', src=n, blocks=blocks if blocks != 'ground' else None, how=how, on=list(on), **kw)
    def pix(self, shape, on, **kw): return self.add('pix', shape=shape, on=list(on), **kw)
    def pane(self, into, on, **kw): return self.add('pane', into=into, on=list(on), **kw)
    def post(self, op, on, **kw): self.j['post'].append(dict(op=op, on=list(on), **kw)); return self
    def shake(self, *k): self.j['shake'] += [list(q) for q in k]; return self
    def sound(self, t, name, vol=1, pitch=1): self.j['sounds'].append([t, name, vol, pitch]); return self

    def eyes(self):
        """From where each set that stands still is ever seen, in its own blocks: a face that looks away from all of these is not laid at all."""
        base = lambda t: [b for b in self.j['base'] if t >= b[0]][-1][1]
        def wanted(t):
            out, todo = set(), [base(t)] + [o['behind'] for o in self.j['post'] if 'behind' in o and o['on'][0] <= t < o['on'][1]]
            while todo:
                n = todo.pop()
                if n in out: continue
                out.add(n); todo += [o['into'] for o in self.j['things'] if o['k'] == 'pane' and (o.get('room') or 0) == n and o['on'][0] <= t < o['on'][1]]
            return out
        T = np.arange(0, self.j['ticks'], 2); W = [wanted(t) for t in T]; C = [track(self.j['cam'], t) for t in T]
        for o in self.j['things']:
            if o['k'] != 'set' or not o.get('room') or o.get('move') or o['src'].split('@')[0] == 'land' or any(moves(o.get(q)) for q in ('at', 'rot', 'size')): continue
            a, ro, sz = track(o.get('at'), 0, [0, 0, 0]), track(o.get('rot'), 0, [0, 0, 0]), track(o.get('size'), 0, [1])[0]; y = math.radians(ro[0])
            if any(ro[1:]): continue
            P = [np.array(c[:3]) - a for c, w in zip(C, W) if o['room'] in w]
            if not P: continue
            c, s = math.cos(y), math.sin(y); L = np.array([[(p[0] * c - p[2] * s) / sz + o['mid'][0], p[1] / sz + o['mid'][1], (p[0] * s + p[2] * c) / sz + o['mid'][2]] for p in P]); L = L[np.unique(np.linspace(0, len(L) - 1, 24).astype(int))]; o['eyes'] = [round(float(x), 1) for x in L.ravel()]
            o['mesh'] = self._mesh(o['src'], tuple(o['amb']), tuple(o['lamp']), None, o['out'], tuple(o['eyes']))

    # ---- for the game
    def save(self):
        for n in {t['src'] for t in self.j['things'] if t['k'] == 'set' and t['src'].startswith('films/')}: got(n).save(n[6:])
        j = {k: v for k, v in self.j.items() if k != 'bodies'}; j['things'] = [{a: b for a, b in t.items() if a != 'mesh'} for t in j['things']]
        def tidy(x): return {a: tidy(b) for a, b in x.items() if b is not None} if isinstance(x, dict) else [tidy(b) for b in x] if isinstance(x, (list, tuple)) else (round(x, 4) if isinstance(x, float) else x)
        os.makedirs(B.FILMS, exist_ok=True); p = os.path.join(B.FILMS, f"{j['kind']}_{j['who']}.json"); open(p, 'w', encoding='utf8').write(json.dumps(tidy(j), ensure_ascii=False, separators=(',', ':'))); return p

    # ---- for the previewer
    def pack(self, d):
        import re, time
        if self.j['kind'] == 'intro' and self.j.get('name') and not getattr(self, 'signed', False):         # when his name is said, his own sign opens about him (emblems.py)
            import emblems; self.signed = True; self.j['who'] in emblems.E and emblems.add(self, self.j['name'] - 6)
        os.makedirs(d, exist_ok=True); P = B.Pictures(); sets = {}; t0 = time.time(); used = {t.get('mesh') for t in self.pre + self.j['things']}; allk = {k: v for k, v in self.sets.items() if k in used}; self.own = {}
        for i, (k, (src, amb, lamp, piece, out, eyes, cut)) in enumerate(allk.items()):
            o = got(src); m = None
            if piece: x = np.meshgrid(np.arange(o.h) + .5, np.arange(o.d) + .5, np.arange(o.w) + .5, indexing='ij'); nx, ny, nz, dd, sd = piece; m = ((nx * x[2] + ny * x[0] + nz * x[1] - dd) * sd) > 0
            p, u, c = B.bake(o, P, amb, lamp, m, out, eyes); self.own[k] = B.bake.own; sl = None
            if cut: ix, n, mids = slices(o, self.own[k], *cut); od = np.argsort(ix, kind='stable'); q4 = (od[:, None] * 4 + np.arange(4)).ravel(); p, u, c = p[q4], u[q4], c[q4]; ct = np.bincount(ix, minlength=n); st = np.r_[0, np.cumsum(ct)[:-1]]; sl = [[int(a), int(b), *[round(float(x), 2) for x in m_]] for a, b, m_ in zip(st, ct, mids)]
            open(f'{d}/s{i}.bin', 'wb').write(p.astype('<f4').tobytes() + u.astype('<f4').tobytes() + c.tobytes()); sets[k] = dict(file=f's{i}.bin', faces=len(p) // 4, src=src, slices=sl)
        for n, bl in self.lumps.items(): sets[n] = dict(pics=[[[P.of(B.Set(1, 1, 1).pal and ('minecraft:' + b if ':' not in b else b), s) % B.ATLAS, P.of('minecraft:' + b if ':' not in b else b, s) // B.ATLAS] for s in (0, 1)] for b in bl], atlas=B.ATLAS)
        from PIL import Image
        Image.fromarray(P.im).save(f'{d}/atlas.png'); json.dump(sets, open(f'{d}/sets.json', 'w')); j = dict(self.j); j['things'] = self.pre + j['things']; json.dump(j, open(f'{d}/film.json', 'w'))
        R = json.load(open(os.path.join(B.OVER, 'assets/oror_supreme_bosses/rigs.json')))
        for w in j['bodies']:
            r = dict(R[w]); r['tall'] = HIGH.get(w, 1.95) * 16 / r['height']; json.dump(r, open(f'{d}/rig_{w}.json', 'w')); shutil.copy(os.path.join(B.OVER, f"assets/oror_supreme_bosses/meshes/{r['mesh']}.bin"), f'{d}/rig_{w}.bin')
            W = os.path.join(os.environ.get('W3', '/tmp/claude-0/s/744839924422/scratchpad/w3'), 'assets/oror_supreme_bosses')
            if os.path.exists(f'{W}/models/item/relic3d/{w}_weapon.obj'):
                q = json.load(open(f'{W}/models/item/{w}_weapon.json')); q = q.get('base', q); json.dump(q['display']['thirdperson_righthand'], open(f'{d}/arm_{w}.json', 'w')); shutil.copy(f'{W}/models/item/relic3d/{w}_weapon.obj', f'{d}/arm_{w}.obj'); shutil.copy(f'{W}/textures/item/relic3d/{w}_weapon.png', f'{d}/arm_{w}.png')
            for s in ('', '_glow'):
                q = os.path.join(B.OVER, f"assets/oror_supreme_bosses/textures/entity/{r['texture']}{s}.png")
                if os.path.exists(q): shutil.copy(q, f'{d}/rig_{w}{s}.png')
        here = os.path.dirname(os.path.abspath(__file__)); S = {}
        for n in ('pix', 'pane', 'post'):
            s = open(f'{here}/{n}.fsh').read().replace('#version 150', '#version 300 es\nprecision highp float;\nprecision highp int;'); s = s.replace('Sampler0', 'T').replace('Sampler1', 'T2').replace('uniform vec4 ColorModulator;', '').replace(' * ColorModulator', ''); S[n] = s
        json.dump(S, open(f'{d}/shaders.json', 'w')); print(self.j['who'], len(sets), 'sets', sum(v.get('faces', 0) for v in sets.values()), 'faces', round(time.time() - t0, 1), 's')


    def trim(self, d, over=6000, step=1, spread=0):
        """The sets as light as they can be: of each only what the eye ever sees (kept as films/<who>_<n>)."""
        import subprocess, time
        t0 = time.time(); names = [k for k in self.own if len(self.own[k]) > over and self.sets[k][6] is None and self.sets[k][0].split('@')[0] != 'land' and any(t.get('mesh') == k and t.get('room') for t in self.j['things']) and not any(t.get('mesh') == k and not t.get('room') for t in self.pre + self.j['things'])]; json.dump(names, open(f'{d}/trim.json', 'w')); print('to trim', len(names))
        if not names: return self.eyes()
        subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stage.js'), d, f'{d}/seen.json', 'seen', str(step)], check=True, timeout=110, stdout=subprocess.DEVNULL); R = json.load(open(f'{d}/seen.json')); size = 0
        for i, (k, s) in enumerate(zip(names, R)):
            b = np.frombuffer(s.encode('latin1'), np.uint8) - 48; m = ((b[:, None] >> np.arange(6)) & 1).astype(bool).ravel()[:len(self.own[k])]; src, amb, lamp, piece, out, _, _ = self.sets[k]; o, at = B.trimmed(got(src), self.own[k], m, spread); n = made(f"{self.j['who']}_{i}", o); size += len(o.pal)
            for t in self.j['things']:
                if t.get('mesh') == k: t['src'] = n; t['mid'] = [a - b for a, b in zip(t['mid'], at)]; t['mesh'] = self._mesh(n, tuple(t['amb']), tuple(t['lamp']), None, out)
            print('  ', src, len(self.own[k]), 'faces, seen', int(m.sum()))
        self.eyes()
        print(self.j['who'], 'trimmed', round(time.time() - t0, 1), 's')


GREAT = dict(kurma=4, yggdrasil=2, bahamut=10 / 3, chaos=7 / 3, enkou=2.5)          # (client/GodScale)
HIGH = {c['id']: c['height'] * GREAT.get(c['id'], 1) for c in json.load(open(os.path.join(B.OVER, 'assets/oror_supreme_bosses/characters.json')))}
HIGH.update(end_mage=2.9, end_general=3.1, end_king=4.6, hell_mage=2.5, hell_general=3.7, hell_king=3.2, luck_king=2.2, luck_mad=2.5)                         # (r118: metro/MetroBoss)
def slices(o, own, by, n, mid):
    """Which slice each face's block is of, how many there are, and the middle of each (Place.Cut does the same)."""
    x, y, z = own[:, 0] + .5, own[:, 1] + .5, own[:, 2] + .5
    if by[0] == 'c':
        s = int(by[1:]); nx, nz = -(-o.w // s), -(-o.d // s); return (own[:, 2] // s) * nx + own[:, 0] // s, nx * nz, [((i % nx + .5) * s, 0, (i // nx + .5) * s) for i in range(nx * nz)]
    v = y / o.h if by == 'y' else z / o.d if by == 'z' else x / o.w if by == 'x' else np.hypot(x - mid[0], z - mid[2]) / (math.hypot(max(mid[0], o.w - mid[0]), max(mid[2], o.d - mid[2])) + .01); return np.minimum((v * n).astype(int), n - 1), n, [(mid[0], (i + .5) / n * o.h if by == 'y' else 0, mid[2]) for i in range(n)]
LAND, LAND_MID = 72, (36.5, 17, 36.5)                                                             # the place itself, as it is copied out of the world (Place.land): so many blocks wide, he stands in its middle upon y = 17
GOT = {}
def got(src):
    if src.startswith('land@') and src not in GOT:                                               # the same place, all of one stuff (what is no whole block is not there)
        m = got('land'); o = B.Set(m.w, m.h, m.d); s = o.s(src[5:]); k = np.array([0] + [s if B.shape(n) is None or 'leaves' in n else 0 for n in m.pal[1:]], np.int32); o.at = k[m.at]; GOT[src] = o
    if src == 'land' and src not in GOT: import films_a; m = got(films_a.meadow()); o = B.Set(LAND, 60, LAND); q = m.at[0:60, 75 - 36:75 + 36, 75 - 36:75 + 36]; o.pal, o.idx = list(m.pal), dict(m.idx); o.at[2:2 + min(58, q.shape[0])] = q[:58]; GOT[src] = o
    if src not in GOT: GOT[src] = B.load(src)
    return GOT[src]
def made(name, o): GOT['films/' + name] = o; return 'films/' + name

# ------------------------------------------------------------------------------------------------ land
def noise(w, d, cell, seed):
    g = np.random.default_rng(seed); a = g.random((d // cell + 3, w // cell + 3)); z, x = np.mgrid[0:d, 0:w] / cell; iz, ix = z.astype(int), x.astype(int); fz, fx = z - iz, x - ix; fz, fx = fz * fz * (3 - 2 * fz), fx * fx * (3 - 2 * fx)
    return (a[iz, ix] * (1 - fx) + a[iz, ix + 1] * fx) * (1 - fz) + (a[iz + 1, ix] * (1 - fx) + a[iz + 1, ix + 1] * fx) * fz
def tree(o, x, y, z, log, leaf, g, big=0):
    h = 5 + big + int(g.integers(0, 3)); r = 2.6 + big * .5 + g.random()
    for k in range(h): o.put(x, y + k, z, log)
    for yy in range(-3, 4):
        for zz in range(-5, 6):
            for xx in range(-5, 6):
                if (xx * xx + zz * zz) / (r * r) + (yy / (r * .8)) ** 2 + g.random() * .25 < 1.05 and not (xx == zz == 0 and yy < 1): o.put(x + xx, y + h - 1 + yy, z + zz, leaf)
def pine(o, x, y, z, g, snow=True):
    h = 9 + int(g.integers(0, 5))
    for k in range(h): o.put(x, y + k, z, 'spruce_log')
    for k in range(3, h + 2):
        r = (h + 2 - k) * .36 + (.9 if k % 2 else 0)
        for zz in range(-4, 5):
            for xx in range(-4, 5):
                if xx * xx + zz * zz <= r * r and (xx or zz or k >= h): o.put(x + xx, y + k, z + zz, 'spruce_leaves'); snow and k % 2 and o.put(x + xx, y + k + 1, z + zz, 'snow') if o.at[min(o.h - 1, y + k + 1), z + zz, x + xx] == 0 and 0 <= z + zz < o.d and 0 <= x + xx < o.w else None
def land(w, d, h, seed, top, under, deep='stone', rise=8, base=6, road=None, roadw=3, flat=9, sea=None):
    """Ground with hills to both sides of a way along z in the middle. -> the set, its heights."""
    o = Set_ = B.Set(w, h, d); n = noise(w, d, 24, seed) * .65 + noise(w, d, 11, seed + 1) * .35; x = np.abs(np.arange(w) - w / 2 + .5)[None]; k = np.clip((x - flat) / 22, 0, 1); hy = (base + n * rise * k * 2).astype(int); y, z, xx = o.grid(); H = hy[z, xx]
    o.where(y <= H, deep); o.where((y <= H) & (y > H - 4), under); o.where(y == H, top)
    if sea is not None: o.where((y > H) & (y <= sea), 'water')
    if road:
        m = (y == H) & (np.abs(xx - w / 2 + .5) < roadw); o.where(m, road)
    return o, hy
