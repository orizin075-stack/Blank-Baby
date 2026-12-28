"""One great city as data, the same for the picture here (cityrender.c) and for the game (metro/MetroPlan.java).

A city two and a half thousand blocks across is not kept block by block. It is three things:
- two maps, one number for each place on the ground: how high the ground is (H), and which column of blocks stands on it (C). A column is a list of runs (from, to, block) counted from the ground's top block (0). Roads with their
  pattern, walls with their walk and merlons, quays, terraces, the river: all of it is columns. A third map (B), where a city floats, says how deep the rock goes.
- drawings (templates): houses, towers, gates, each once.
- places: which drawing stands where, turned how.
"""
import io
import json
import lzma
import math
import os
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..')); SHOTS = os.path.join(ROOT, 'neoforge1211patch', 'tools', 'worldshot'); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'mc'), SHOTS]
VOID = -32768
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def split(s):
    """'oak_stairs[facing=north,half=top]' -> name, {properties}."""
    s = s.replace('minecraft:', '', 1); n, _, p = s.partition('['); return n, dict(q.split('=') for q in p[:-1].split(',')) if p else {}


def join(n, p): return n + ('[%s]' % ','.join('%s=%s' % q for q in sorted(p.items())) if p else '')


def turned(s, t, mirror=False):
    """A state after t quarter turns clockwise (seen from above), mirrored first (west and east change places)."""
    n, p = split(s)
    if mirror:
        if p.get('facing') in ('east', 'west'): p['facing'] = {'east': 'west', 'west': 'east'}[p['facing']]
        if 'shape' in p: p['shape'] = p['shape'].replace('left', '~').replace('right', 'left').replace('~', 'right')
        if n.endswith('_door') and 'hinge' in p: p['hinge'] = {'left': 'right', 'right': 'left'}[p['hinge']]
        if 'east' in p and 'west' in p: p['east'], p['west'] = p['west'], p['east']
        if 'rotation' in p: p['rotation'] = str(-int(p['rotation']) % 16)
    for _ in range(t % 4):
        if p.get('facing') in CW: p['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): p['axis'] = {'x': 'z', 'z': 'x'}[p['axis']]
        q = {CW[d]: p[d] for d in CW if d in p}; p.update(q)
        if 'rotation' in p: p['rotation'] = str((int(p['rotation']) + 4) % 16)
    return join(n, p)


class City:
    def __init__(self, name, half, low, high, rock):
        self.name, self.half, self.n, self.low, self.high, self.rock = name, half, 2 * half, low, high, rock
        self.H = np.full((self.n, self.n), VOID, np.int16); self.B = np.full((self.n, self.n), low, np.int16); self.C = np.zeros((self.n, self.n), np.uint16)
        self.pal, self.pid = ['air'], {'air': 0}; self.cols, self.cid = [()], {(): 0}; self.tpl, self.places = {}, []
        ax = np.arange(self.n) - half; self.X, self.Z = np.meshgrid(ax, ax); self.kind = np.zeros((self.n, self.n), np.uint8); self.ops = []; self.tabs = {}; self.marks = {}; self.OH = np.full((self.n, self.n), VOID, np.int16); self.OC = np.zeros((self.n, self.n), np.uint16); self.landcols = []

    def st(self, s):
        s = join(*split(s))
        if s not in self.pid: self.pid[s] = len(self.pal); self.pal.append(s)
        return self.pid[s]

    def col(self, runs):
        """A column of blocks: [(from, to, state)], from the lowest up; 0 is the ground's top block."""
        r = tuple((int(a), int(b), self.st(s)) for a, b, s in runs if b >= a)
        if r not in self.cid: self.cid[r] = len(self.cols); self.cols.append(r)
        return self.cid[r]

    def paint(self, mask, runs, h=None):
        self.C[mask] = self.col(runs)
        if h is not None: self.H[mask] = h if np.isscalar(h) else h[mask]

    # ------------------------------------------------------------------------------------------------ what is drawn by a rule (the game follows the same: MetroPlan.Op)
    # each place has a kind: 0 the wild land, 1 the city's ground, 2 water or fire in it, 3 a wall; later rules may ask for it
    def wild(self, fn, cols):
        h, b, k = fn(self.X.astype(float), self.Z.astype(float)); self.landcols = [self.col(q) for q in cols]; self.H[:] = h; self.C[:] = np.array(self.landcols)[k]
        if b is not None: self.B[:] = np.maximum(b, self.low)

    def poly(self, pts, h, every, a, b, kind=1):
        """All the ground inside a closed line: level at h, paved a, and b along every so many blocks both ways (every 0: a alone)."""
        from raster import fill
        m = fill(self, pts); a, b = self.col(a), self.col(b if b else a); self.H[m] = h; self.C[m] = np.where((self.X[m] % every == 0) | (self.Z[m] % every == 0), b, a) if every else a; self.kind[m] = kind
        self.ops.append(dict(t='poly', p=[int(round(v)) for q in pts for v in q], h=int(h), e=every, a=a, b=b, k=kind)); return m

    def stroke(self, pts, tab, v0, h=None, closed=False, signed=False, kind=1, on=None, start=0, deep=None):
        """Along a line: tab[row][u], row by the distance from the line less v0 (signed: outward of the closed line positive; else without its sign), u by the way along it; an entry is a column's runs or None (left as it is)."""
        from raster import fill, stroke as run
        T = np.array([[-1 if q is None else self.col(q) for q in row] for row in tab]); wide = max(abs(v0), v0 + len(tab) - 1) + 1; pts = [(int(round(x)), int(round(z))) for x, z in pts]
        D, S, K = run(self, pts, wide, closed, start); z, x = np.nonzero(np.abs(D) < wide); q = np.abs(D[z, x])
        if signed: q = np.where(fill(self, pts)[z, x], -q, q)
        v = np.floor(q + .5).astype(int) - v0; u = S[z, x].astype(int) % T.shape[1]; ok = (v >= 0) & (v < len(T)); t = np.where(ok, T[np.clip(v, 0, len(T) - 1), u], -1); ok &= t >= 0
        if on is not None: ok &= np.isin(self.kind[z, x], on)
        z, x, t = z[ok], x[ok], t[ok]; self.C[z, x] = t; self.kind[z, x] = kind
        if h is not None: self.H[z, x] = h
        if deep is not None: self.B[z, x] = np.maximum(self.low, self.H[z, x].astype(int) - deep)      # (a bridge: so much of it, and nothing under)
        self.ops.append(dict(t='line', d=deep, p=[v for q in pts for v in q], c=int(closed), s=int(signed), v=int(v0), m=[int(q) for q in T.reshape(-1)], w=T.shape[1], h=None if h is None else int(h), k=kind, on=on, o=int(start))); return z, x

    def band(self, axis, at, half, lo, hi, tabs, heights=None, kind=1, deep=None, rise=None):
        """A straight road along an axis: tabs {kind of the ground there: tab[distance from its middle, from -half][way along it]}; heights {kind: height}; deep {kind: how thick, with nothing under it}; rise: (the height at its low end, how many blocks to a step, 1 up along the
        axis or -1 down): a flight of steps instead."""
        box = (slice(at - half + self.half, at + half + 1 + self.half), slice(lo + self.half, hi + 1 + self.half)) if axis == 'x' else (slice(lo + self.half, hi + 1 + self.half), slice(at - half + self.half, at + half + 1 + self.half))
        d = ((self.Z if axis == 'x' else self.X)[box] - at) + half; s = (self.X if axis == 'x' else self.Z)[box]; was = self.kind[box].copy(); out = {}
        for k, tab in tabs.items():
            T = np.array([[self.col(q) for q in row] for row in tab]); m = was == k; self.C[box] = np.where(m, T[d, s % T.shape[1]], self.C[box]); out[str(k)] = dict(m=[int(v) for v in T.reshape(-1)], w=T.shape[1])
            if rise: self.H[box] = np.where(m, rise[0] + ((s - lo) if rise[2] > 0 else (hi - s)) // rise[1], self.H[box])
            if heights and heights.get(k) is not None: self.H[box] = np.where(m, heights[k], self.H[box]); out[str(k)]['h'] = int(heights[k])
            if deep and deep.get(k) is not None: self.B[box] = np.where(m, np.maximum(self.low, self.H[box].astype(int) - deep[k]), self.B[box]); out[str(k)]['d'] = int(deep[k])
        self.kind[box] = np.where(np.isin(was, list(tabs)), kind, was); key = json.dumps(out); self.tabs.setdefault(key, len(self.tabs)); self.ops.append(dict(t='band', x=int(axis == 'x'), at=int(at), half=int(half), lo=int(lo), hi=int(hi), k=kind, tabs=self.tabs[key], r=list(rise) if rise else None))

    def over(self, mask, runs, h=None):
        """Painted by hand, on top of all rules (kept as a map: only for what no rule can say)."""
        i = self.col(runs); self.C[mask] = i; self.OC[mask] = i
        if h is not None: self.H[mask] = h; self.OH[mask] = h

    def template(self, name, cells, bes=()):
        """cells: {(x, y, z): state}; what is not in it is left as it was."""
        xs, ys, zs = zip(*cells); lo = (min(xs), min(ys), min(zs)); w, h, d = max(xs) - lo[0] + 1, max(ys) - lo[1] + 1, max(zs) - lo[2] + 1
        a = np.zeros((h, d, w), np.uint16)
        for (x, y, z), s in cells.items(): a[y - lo[1], z - lo[2], x - lo[0]] = self.st(s) + 1
        self.tpl[name] = dict(cells=a, at=lo, be=[((x - lo[0], y - lo[1], z - lo[2]), v) for (x, y, z), v in dict(bes).items()], i=len(self.tpl)); return self.tpl[name]

    def place(self, name, x, y, z, turn=0, mirror=False):
        """Its low corner after the turn stands at x, y, z."""
        self.places.append((self.tpl[name]['i'], int(x), int(y), int(z), turn % 4 + (4 if mirror else 0)))

    def draw(self, name, d):
        """A finished drawing of kit3 (D), kept once under that name."""
        return self.tpl.get(name) or self.template(name, d.c, d.be)

    def stand(self, name, x, y, z, turn=0, mirror=False):
        """The drawing's own middle (its 0, 0, 0) at x, y, z; its front, south as it is drawn, after so many quarter turns: 1 west, 2 north, 3 east."""
        t = self.tpl[name]; (h, d, w), (lx, ly, lz) = t['cells'].shape, t['at']; a, b = -lx, -lz; a = w - 1 - a if mirror else a; ox, oz = [(a, b), (d - 1 - b, a), (w - 1 - a, d - 1 - b), (b, w - 1 - a)][turn % 4]; self.place(name, x - ox, y + ly, z - oz, turn, mirror)

    def ground(self, name, x, z, turn=0):
        """What a drawing covers when it stands there: x0, z0, x1, z1."""
        t = self.tpl[name]; (h, d, w), (lx, ly, lz) = t['cells'].shape, t['at']; a, b = -lx, -lz; ox, oz = [(a, b), (d - 1 - b, a), (w - 1 - a, d - 1 - b), (b, w - 1 - a)][turn % 4]; W, L = (w, d) if turn % 2 == 0 else (d, w); return x - ox, z - oz, x - ox + W - 1, z - oz + L - 1

    def size(self, name, turn=0):
        h, d, w = self.tpl[name]['cells'].shape; return (w, h, d) if turn % 2 == 0 else (d, h, w)

    # ------------------------------------------------------------------------------------------------ for the picture here
    def raw(self, path, table):
        self.order()
        import nbtshot
        import shot
        variants = {}; ext = [None] * 8                                 # every state in its eight turnings: the renderer asks for them
        pal = list(self.pal); pid = dict(self.pid)
        for t in range(8):
            m = np.zeros(len(self.pal), np.uint16)
            for i, s in enumerate(self.pal):
                q = join(*split(turned(s, t % 4, t >= 4)))
                if q not in pid: pid[q] = len(pal); pal.append(q)
                m[i] = pid[q]
            ext[t] = m
        head = []
        for s in pal[1:]:
            n, p = split(s); kind, bx = nbtshot.shape(n, p); tint = 0x3f9a3f if n == 'crimson_x' else 0x7F7F7F
            if n == 'grass_block' or n.endswith('_leaves') and n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves') or n in ('vine', 'short_grass', 'fern'): tint = 0
            head.append(['Block{minecraft:%s}' % n, tint, 0 if p.get('lit') == 'false' else nbtshot.LIGHT.get(n, 0) if n != 'redstone_lamp' or p.get('lit') == 'true' else 0, kind, [c for b in bx for c in b]])
        pals, boxes = shot.colours(dict(palette=head), table)
        with open(path, 'wb') as f:
            runs = [r for c in self.cols for r in c]; at = np.cumsum([0] + [len(c) for c in self.cols])
            T = sorted(self.tpl.values(), key=lambda t: t['i'])
            f.write(struct.pack('<10i', self.n, self.low, self.high, len(pals), len(boxes), len(self.cols), len(runs), len(T), len(self.places), len(self.pal)))
            for p in pals: f.write(struct.pack('<8f3i', *map(float, p[:8]), *map(int, p[8:])))
            for b in boxes: f.write(struct.pack('<9f', *b))
            f.write(np.concatenate(ext).astype('<u2').tobytes()); f.write(struct.pack('<i', self.st(self.rock)))
            f.write(self.H.astype('<i2').tobytes()); f.write(self.B.astype('<i2').tobytes()); f.write(self.C.astype('<u2').tobytes())
            f.write(np.array(at, '<i4').tobytes()); f.write(np.array(runs, '<i4').reshape(-1, 3).tobytes())
            for t in T: h, d, w = t['cells'].shape; f.write(struct.pack('<3i', w, h, d)); f.write(t['cells'].astype('<u2').tobytes())
            f.write(np.array(self.places, '<i4').reshape(-1, 5).tobytes())

    # ------------------------------------------------------------------------------------------------ for the game
    def proof(self, tp, T, blobs):
        """What was packed is unpacked again and compared."""
        last, raw = None, None
        for e, (n, t) in zip(tp, T):
            if e['b'] != last: last, raw = e['b'], lzma.decompress(blobs[e['b']], format=lzma.FORMAT_ALONE)
            k = e['s'][0] * e['s'][1] * e['s'][2]; a = np.frombuffer(raw, '<u2' if len(e['u']) > 256 else np.uint8, k, e['a']); assert (np.array(e['u'])[a] == t['cells'].reshape(-1)).all(), n

    def order(self): self.places.sort(key=lambda p: (p[0], p[1]))              # (what was drawn later stands over what was drawn earlier)

    def sums(self):
        """A checksum of every tile's ground (height, depth, column), so that the game can say whether its rules draw the very same."""
        import zlib
        o = []
        for tz in range(0, self.n, 256):
            for tx in range(0, self.n, 256):
                h, b, c = (a[tz:tz + 256, tx:tx + 256].astype(np.int32) for a in (self.H, self.B, self.C)); v = h == VOID; o.append(zlib.crc32(np.stack([h, np.where(v, 0, b), np.where(v, 0, c)]).astype('>u2').tobytes()))
        return o

    def samples(self, n=900):
        r = np.random.default_rng(7); i, k = r.integers(0, self.n, n), r.integers(0, self.n, n); return np.stack([i - self.half, k - self.half, self.H[k, i], self.B[k, i], self.C[k, i]], 1).astype(int).reshape(-1).tolist()

    def pack(self, path):
        """metro/<name>.omt: a head in JSON (palette, columns, drawings, places), then the maps in tiles of 256 and the drawings, each packed by itself."""
        known = {k.split(':')[-1] for k in table()['blocks']} if isinstance(table().get('blocks'), dict) else {k.split(':')[-1] for k in table()}; none = sorted({s.partition('[')[0] for s in self.pal} - known - {'air'}); assert not [n for n in none if n not in ('light', 'bubble_column')], 'blocks that are none: %s' % none
        z = lambda b: lzma.compress(b, format=lzma.FORMAT_ALONE, filters=[dict(id=lzma.FILTER_LZMA1, dict_size=1 << 20, lc=3, lp=0, pb=0, mode=lzma.MODE_NORMAL, nice_len=273, mf=lzma.MF_BT4, depth=512)]); blobs, off = [], [0]

        def add(b): q = z(b); blobs.append(q); off.append(off[-1] + len(q)); return len(blobs) - 1
        tiles = []
        for tz in range(0, self.n, 256):
            for tx in range(0, self.n, 256):
                h, c = (a[tz:tz + 256, tx:tx + 256].astype(np.int32) for a in (self.OH, self.OC))
                if (h == VOID).all() and (c == 0).all(): tiles.append(-1); continue
                q = lambda a: (a & 255).astype(np.uint8).tobytes() + (a >> 8 & 255).astype(np.uint8).tobytes(); tiles.append(add(q(h) + q(c)))
        T = sorted(self.tpl.items(), key=lambda t: t[1]['i']); tp = []; bag, room = [], 0; self.order()
        # drawings that stand together lie together: up to 768 KiB of them in one blob, each knows where it begins (what they have in common is written once)
        def close():
            nonlocal bag, room
            if bag:
                k = add(b''.join(b for _, b in bag)); at = 0
                for e, b in bag: e['b'], e['a'] = k, at; at += len(b)
            bag, room = [], 0
        for n, t in T:
            a = t['cells']; h, d, w = a.shape; u, inv = np.unique(a, return_inverse=True); inv = inv.reshape(-1); wide = len(u) > 256
            raw = inv.astype('<u2').tobytes() if wide else inv.astype(np.uint8).tobytes(); e = dict(n=n, s=[w, h, d], o=[int(v) for v in t['at']], u=[int(v) for v in u], be=[[*at, v] for at, v in t['be']]); tp.append(e)
            assert len(raw) < 1 << 20, n
            if room + len(raw) > 768 << 10: close()
            bag.append((e, raw)); room += len(raw)
        close(); P = np.array(self.places, np.int64).reshape(-1, 5); planes = [np.diff(P[:, 0], prepend=0), np.diff(P[:, 1], prepend=0), P[:, 2], P[:, 3], P[:, 4]]; pl = add(b''.join((p & 255).astype(np.uint8).tobytes() + (p >> 8 & 255).astype(np.uint8).tobytes() for p in planes))
        head = json.dumps(dict(name=self.name, half=self.half, low=self.low, high=self.high, rock=self.rock, palette=self.pal, columns=[[v for r in c for v in r] for c in self.cols], templates=tp, tiles=tiles, land=self.landcols, ops=self.ops, tabs=[json.loads(k) for k in self.tabs], marks=self.marks, check=self.samples(), crc=self.sums(), places=pl, count=len(self.places), blobs=off), separators=(',', ':')).encode(); self.proof(tp, T, blobs)
        hz = z(head); out = b'OMT1' + struct.pack('>i', len(hz)) + hz + b''.join(blobs); open(path, 'wb').write(out); return len(out), len(hz), sum(len(b) for b in blobs)


_TABLE = None


def table():
    global _TABLE
    if _TABLE is None:
        for p in (os.path.join(HERE, 'colors.json'), '/tmp/claude-0/s/744839924422/scratchpad/colors.json'):
            if os.path.exists(p): _TABLE = json.load(open(p)); break
    return _TABLE


def binary():
    b = os.path.join(os.environ.get('SHOT_TMP', '/tmp'), 'cityrender'); src = os.path.join(HERE, 'cityrender.c')
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(src): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-w', src, '-o', b, '-lm'], check=True)
    return b


def look(raw, shots, mood='day', region=None):
    """shots: [(out.png, eye, at, fov, (w, h), spp)], coordinates of the city. region: x0, z0, x1, z1 to be built (all of it, if None)."""
    from PIL import Image
    r = region or (-99999, -99999, 99999, 99999); cmd = [binary(), raw, mood, *map(str, r)]
    for out, eye, at, fov, size, spp in shots: cmd += [out + '.ppm', *map(str, eye), *map(str, at), str(fov), *map(str, size), str(spp)]
    subprocess.run(cmd, check=True)
    for s in shots: Image.open(s[0] + '.ppm').save(s[0]); os.remove(s[0] + '.ppm')
