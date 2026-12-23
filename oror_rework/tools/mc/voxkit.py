"""(r113, the user: "人以外のモブも工夫して作り直して") the kit the creatures of the user's sheets are built with.

The sheets draw them as thousands of small blocks: every block its own shade, the shades drifting over the body in patches, colours
running from root to tip along feathers, horns and crystals, light in the cracks. `vox` paints a surface like that (noise taken in the
model's space, so it runs on over neighbouring boxes); `crys` paints a cut crystal; `plume` lays a feather, `loft` a body of rounded
slabs, `land` a landscape of blocks.
"""
import math
import zlib
import numpy as np
import bb
import bbpaint as BP
import creatures_ia as CI
from paint import M
from bbpaint import C

V = lambda *a: np.asarray(a, float)


def _hash(i, j, k, seed):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 1274126177 + int(seed) * 974634777) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def vnoise(P, sc, seed=0):
    q = P / sc; i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); i = i.astype(np.int64)
    o = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                o = o + w * _hash(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, seed)
    return o


def _grad(stops, t):
    ts = np.array([s[0] for s in stops], np.float32); cs = np.stack([C(s[1]) for s in stops])
    return np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def _light(rgb, k):
    """Lighter toward warm white, darker toward the shade's own deep blue: no grey mud."""
    k = np.asarray(k, np.float32)[..., None]
    lo = rgb * np.concatenate([np.power(np.minimum(k, 1), e) for e in (1.12, 1.08, 0.88)], -1)
    hi = rgb + (np.array([255, 251, 240], np.float32) - rgb) * np.clip(k - 1, 0, 1) * 0.9
    return np.where(k <= 1, lo, hi)


def _cut(shape, H, W, seed):
    """Which texels of a plate running root (top) to tip (bottom) are there."""
    m = np.ones((H, W), bool); u = (np.arange(W) + 0.5) / W; v = (np.arange(H) + 0.5) / H
    if shape == 'point':                                                  # a blade: long bevel to a point off the middle
        for x in range(W):
            e = 1 - (0.34 * (0.62 - u[x]) / 0.62 if u[x] < 0.62 else 0.16 * (u[x] - 0.62) / 0.38)
            m[v > e + 0.5 / H, x] = False
        for x in range(W):
            e = 0.12 * abs(u[x] - 0.5) * 2; m[v < e - 0.5 / H, x] = False
    elif shape == 'feather':
        for x in range(W):
            e = 1 - 0.2 * abs(u[x] - 0.56) * 1.8; m[v > e, x] = False
    elif shape == 'leaf':
        for x in range(W):
            m[(v < 0.5 * (abs(u[x] - .5) * 2) ** 2) | (v > 1 - 0.55 * (abs(u[x] - .5) * 2) ** 1.4), x] = False
    elif shape == 'ragged':
        rng = np.random.default_rng(seed)
        for x in range(W): m[int(H * (1 - 0.35 * rng.random() ** 1.6)):, x] = False
    return m


def m_vox(mat, f, s, ctx):
    H, W = f.H, f.W
    P = np.asarray(f.P, np.float32) if f.P is not None else np.zeros((H, W, 3), np.float32)
    seed = mat.get('seed', 0); td = max(1, f.td); sc = mat.get('sc', 4.0)
    cell = np.floor(P * min(td, 2) + 1e-3).astype(np.int64); wn = _hash(cell[..., 0], cell[..., 1], cell[..., 2], seed + 7)
    big = vnoise(P, sc, seed + 1); mid = vnoise(P, sc * 0.4, seed + 2)
    base = np.tile(C(mat['color']), (H, W, 1))
    if mat.get('grad') is not None:
        t = BP.along_t(f, s) + (wn - 0.5) * mat.get('gj', 0.16) + (big - 0.5) * 0.1
        base = _grad(mat['grad'], t)
    if mat.get('ys') is not None:                                         # by height over the whole model (y down)
        base = _grad(mat['ys'], P[..., 1] + (wn - 0.5) * mat.get('yj', 3.0) + (big - 0.5) * mat.get('yj', 3.0) * 1.4)
    for n, (col, amt, scale) in enumerate(mat.get('mix') or ()):
        x = vnoise(P, scale, seed + 11 + n) * 0.75 + wn * 0.25; w = np.clip((x - (1 - amt * 0.72 - 0.14)) / 0.07, 0, 1)[..., None]
        base = base * (1 - w) + C(col) * w
    a = mat.get('amp', 0.16)
    k = 1 + a * ((wn - 0.5) * 1.1 + (mid - 0.5) * 1.1 + (big - 0.5) * 0.8)
    if mat.get('edge', 0.7): k = k * BP.edge_k(f, mat, mat.get('edge', 0.7))
    if mat.get('scale'):                                                  # lapping scales: a dark line under every one
        q = mat['scale'] * td; r = (f.v // max(2, int(q))); uu = (f.u + (r % 2) * int(q) // 2) % max(2, int(q)); vv = f.v % max(2, int(q))
        k = np.where((vv == max(2, int(q)) - 1) | ((uu == 0) & (vv > q * 0.4)), k * 0.78, np.where(vv == 0, k * 1.07, k))
    k = np.round(k / 0.045) * 0.045
    rgb = _light(base, k); glow = None
    G = lambda: np.zeros((H, W, 4), np.float32)
    if mat.get('moss'):
        col = C(mat['moss']); amt = mat.get('mossy', 0.5)
        if f.face == 'top': on = big * 0.6 + wn * 0.4 > 1 - amt - 0.1
        else:
            deep = (vnoise(P * np.array([1, 0.05, 1]), 1.6, seed + 31) * 1.5 - 0.35) * H * amt; on = f.v < np.minimum(deep, 9 * td)
        rgb = np.where(on[..., None], _light(np.tile(col, (H, W, 1)), 1 + 0.5 * (wn - 0.5) + 0.2 * (mid - .5)), rgb)
    if mat.get('rim') and W >= 4 and H >= 4:
        b = np.zeros((H, W), bool); b[0] = b[-1] = True; b[:, 0] = b[:, -1] = True
        rc = _light(np.tile(C(mat['rim']), (H, W, 1)), 1 + 0.3 * (wn - 0.5)); rgb = np.where(b[..., None], rc, rgb)
    if mat.get('inset') and W >= 6 and H >= 6:                            # a panel's sunk border and rivets
        b = np.zeros((H, W), bool); b[1:-1, 1] = b[1, 1:-1] = True; c2 = np.zeros((H, W), bool); c2[1:-1, -2] = c2[-2, 1:-1] = True
        rgb = np.where(b[..., None], _light(rgb, np.full((H, W), 0.68)), np.where(c2[..., None], _light(rgb, np.full((H, W), 1.16)), rgb))
    if mat.get('circuit') and W >= 5 and H >= 5:
        rng = np.random.default_rng(f.seed + seed); on = np.zeros((H, W), bool)
        for _ in range(1 + W * H // 90):
            x, y = int(rng.integers(1, W - 1)), int(rng.integers(1, H - 1))
            for _ in range(int(rng.integers(2, 4))):
                L = int(rng.integers(2, 5)); d = rng.integers(0, 4)
                for _ in range(L):
                    on[y, x] = True; x = int(np.clip(x + (d == 0) - (d == 1), 1, W - 2)); y = int(np.clip(y + (d == 2) - (d == 3), 1, H - 2))
        glow = G(); rgb[on] = C(mat['circuit']); glow[on, :3] = C(mat['circuit']); glow[on, 3] = 235
    if mat.get('vein'):
        x = np.abs(vnoise(P, mat.get('vs', 7.0), seed + 21) - 0.5); y = vnoise(P, mat.get('vs', 7.0) * 1.7, seed + 22)
        on = (x < mat.get('vw', 0.022)) & (y > mat.get('vt', 0.45))
        halo = (x < mat.get('vw', 0.022) * 2.4) & (y > mat.get('vt', 0.45)) & ~on
        glow = glow if glow is not None else G(); vc = C(mat['vein'])
        rgb[halo] = rgb[halo] * 0.6 + vc * 0.4 * 0.7; rgb[on] = vc; glow[on, :3] = vc; glow[on, 3] = 235; glow[halo, :3] = vc; glow[halo, 3] = 45
    if mat.get('spark'):
        cols, dens = mat['spark']; on = wn > 1 - dens; pick = (_hash(cell[..., 0], cell[..., 1], cell[..., 2], seed + 99) * len(cols)).astype(int) % len(cols)
        glow = glow if glow is not None else G(); sc_ = np.stack([C(c) for c in cols])[pick]
        rgb[on] = sc_[on]; glow[on, :3] = sc_[on]; glow[on, 3] = 220
    if mat.get('lit'):                                                    # shines all over, this strongly (0..1)
        glow = glow if glow is not None else G(); m = glow[..., 3] < 255 * mat['lit']; glow[m, :3] = rgb[m]; glow[m, 3] = 255 * mat['lit']
    alpha = None
    if mat.get('poly') is not None:                                       # a sail cut to an outline in two of the model's axes
        ax = ['xyz'.index(c) for c in mat['axes']]; x, y = P[..., ax[0]], P[..., ax[1]]; ins = np.zeros((H, W), bool); p = mat['poly']
        for i in range(len(p)):
            (x0, y0), (x1, y1) = p[i], p[i - 1]
            with np.errstate(divide='ignore', invalid='ignore'): ins ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-9) + x0)
        alpha = ins.astype(np.float32)
    if mat.get('cut') and f.face not in ('top', 'bottom'):
        alpha = _cut(mat['cut'], H, W, f.seed).astype(np.float32)
        if mat.get('quill') and W >= 4: rgb[:, W // 2] = _light(rgb[:, W // 2], np.full(H, 0.84)) if W % 2 else rgb[:, W // 2]
    return np.clip(rgb, 0, 255), alpha, glow


def m_crys(mat, f, s, ctx):
    """A cut crystal: colours along its length, a lit side and a shaded one, bright edges, and light of its own."""
    H, W = f.H, f.W; P = np.asarray(f.P, np.float32); wn = _hash(*[np.floor(P[..., i] * 2).astype(np.int64) for i in range(3)], mat.get('seed', 0) + 5)
    t = BP.along_t(f, s) + (wn - 0.5) * 0.12
    base = _grad(mat['grad'], t)
    side = {'front': 1.06, 'back': 0.98, 'left': 0.9, 'right': 1.14, 'top': 1.2, 'bottom': 0.86}[f.face]
    k = np.full((H, W), side, np.float32) + (wn - 0.5) * 0.14
    if W >= 4: k = np.where(f.u < W * 0.42, k + 0.13, k - 0.05)
    if W >= 3 and f.side: k[:, 0] += 0.24
    rgb = np.clip(_light(base, np.round(k / 0.05) * 0.05), 0, 255)
    alpha = _cut(mat['cut'], H, W, f.seed).astype(np.float32) if mat.get('cut') and f.face not in ('top', 'bottom') else None
    glow = np.zeros((H, W, 4), np.float32); glow[..., :3] = rgb; glow[..., 3] = 255 * mat.get('lit', 0.5)
    if mat.get('clear'): alpha = (np.ones((H, W), np.float32) if alpha is None else alpha) * mat['clear']
    return rgb, alpha, glow


BP.PAINTERS['vox'] = m_vox
BP.PAINTERS['crys'] = m_crys
BP.NO_SNAP = tuple(BP.NO_SNAP) + ('vox', 'crys')


def vox(color, **kw): return M('vox', color, **kw)
def crys(*stops, **kw):
    n = len(stops); return M('crys', stops[0], grad=[(i / max(1, n - 1), c) for i, c in enumerate(stops)], **kw)


# ------------------------------------------------------------------------------------------------------------- shapes
def link(bone, pts, w, mat, d=None, up=(0, -1, 0), ext=0.45, step=None):
    """A tapering chain through pts (w, d: numbers at the ends or a list per point); colours run on along it."""
    pts = [V(*p) for p in pts]; n = len(pts) - 1
    W = list(w) if isinstance(w, (list, tuple)) and len(w) == n + 1 else [w[0] + (w[1] - w[0]) * i / n for i in range(n + 1)] if isinstance(w, (list, tuple)) else [w] * (n + 1)
    D = W if d is None else (list(d) if isinstance(d, (list, tuple)) and len(d) == n + 1 else [d[0] + (d[1] - d[0]) * i / n for i in range(n + 1)] if isinstance(d, (list, tuple)) else [d] * (n + 1))
    L = [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]; T = sum(L); c = 0.0
    for i in range(n):
        k = max(1, int(round(L[i] / step))) if step else 1
        for j in range(k):
            a, b = pts[i] + (pts[i + 1] - pts[i]) * j / k, pts[i] + (pts[i + 1] - pts[i]) * (j + 1) / k
            m = (j + 0.5) / k; ww, dd = W[i] + (W[i + 1] - W[i]) * m, D[i] + (D[i + 1] - D[i]) * m
            CI.seg(bone, tuple(a), tuple(b), ww, dd, dict(mat, t0=(c + L[i] * j / k) / T, t1=(c + L[i] * (j + 1) / k) / T), up=up, ext=min(ww, dd) * ext)
        c += L[i]


def round_link(bone, pts, w, mat, d=None, up=(0, -1, 0), bevel=0.24, ext=0.4, step=None):
    """The same, its long edges cut off: two crossing boxes a link."""
    W = w if isinstance(w, (list, tuple)) else (w, w); D = W if d is None else d if isinstance(d, (list, tuple)) else (d, d)
    link(bone, pts, [x for x in W], mat, d=[y * (1 - 2 * bevel) for y in D], up=up, ext=ext, step=step)
    link(bone, pts, [x * (1 - 2 * bevel) for x in W], mat, d=[y for y in D], up=up, ext=ext, step=step)


def shard(bone, a, b, w, mat, d=None, up=(0, 0, 1), twist=None):
    """A crystal or spike: thick for two thirds, then two steps to its point."""
    a, b = V(*a), V(*b); d = w if d is None else d; p = lambda t: tuple(a + (b - a) * t)
    for t0, t1, k in ((0, 0.62, 1.0), (0.62, 0.84, 0.66), (0.84, 1.0, 0.32)):
        CI.seg(bone, p(t0), p(t1), w * k, d * k, dict(mat, t0=t0, t1=t1), up=up)


def plume(bone, a, d, L, w, mat, face=(0, 0, -1), thick=0.0):
    """One feather or leaf: a plate from a along d, its broad side toward `face`."""
    a, d = V(*a), V(*d); d = d / np.linalg.norm(d)
    CI.seg(bone, tuple(a), tuple(a + d * L), w, thick, mat, up=face, **({'skip': ('left', 'right', 'top', 'bottom')} if thick and mat.get('cut') else {}))      # the cut shows on its broad sides: no rim about it


def loft(bone, secs, top, belly, step=3.0, cut=0.0, split=0.5, axis='z'):
    """A body along z of rounded slabs. secs: (z, x half width, y top, y bottom); split: where the belly's colour begins (0 top .. 1)."""
    z0, z1 = secs[0][0], secs[-1][0]; n = max(1, int(round(abs(z1 - z0) / step))); zs = np.linspace(z0, z1, n + 1)
    S = np.array(secs, float); o = np.argsort(S[:, 0]); S = S[o]
    at = lambda z: [float(np.interp(z, S[:, 0], S[:, i])) for i in (1, 2, 3)]
    prof = ((0.0, 0.10, 0.46), (0.10, 0.24, 0.74), (0.24, 0.44, 0.93), (0.44, 0.64, 1.0), (0.64, 0.82, 0.88), (0.82, 0.93, 0.66), (0.93, 1.0, 0.4))
    for i in range(n):
        a, b = zs[i], zs[i + 1]; hw, y0, y1 = at((a + b) / 2); h = y1 - y0
        for p0, p1, k in prof:
            CI.box(bone, (-hw * k, y0 + h * p0, a), (hw * k, y0 + h * p1 + 0.02, b), top if (p0 + p1) / 2 < split else belly)
    return at


def ball(bone, c, R, mat, step=1.5, squash=1.0, n=3):
    """A stepped ball: slabs, each three boxes crossing into a rounded ring."""
    cx, cy, cz = c; k = max(3, int(round(2 * R * squash / step)))
    for i in range(k):
        y = -1 + (i + 0.5) * 2 / k; rr = R * math.sqrt(max(0, 1 - y * y)); h = 2 * R * squash / k + 0.02
        if rr < 0.5: rr = 0.5
        for a, b in ((1.0, 0.42), (0.78, 0.78), (0.42, 1.0)) if rr > 2 else ((1.0, 0.7), (0.7, 1.0)):
            CI.cbox(bone, (cx, cy + y * R * squash, cz), (2 * rr * a, h, 2 * rr * b), mat)


# ------------------------------------------------------------------------------------- carving a body out of small blocks
def el(P, c, r):
    """Ellipsoid: signed distance, near enough."""
    q = (P - np.asarray(c, np.float32)) / np.asarray(r, np.float32); k = np.linalg.norm(q, axis=-1); return (k - 1) * float(np.min(r))


def cap(P, a, b, r0, r1=None, flat=None):
    """A tapering limb from a to b; flat: (axis, factor) squeezes it along one of the model's axes."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); r1 = r0 if r1 is None else r1; d = b - a
    t = np.clip(((P - a) @ d) / float(d @ d + 1e-9), 0, 1); q = P - (a + t[..., None] * d)
    if flat: q = q * np.array([1 / flat[1] if i == 'xyz'.index(flat[0]) else 1 for i in range(3)], np.float32)
    return np.linalg.norm(q, axis=-1) - (r0 + (r1 - r0) * t)


def path(P, pts, rs, flat=None, k=1.5):
    d = None
    for i in range(len(pts) - 1):
        e = cap(P, pts[i], pts[i + 1], rs[i], rs[i + 1], flat); d = e if d is None else su(d, e, k)
    return d


def bx(P, lo, hi, r=0.0):
    lo, hi = np.asarray(lo, np.float32), np.asarray(hi, np.float32); q = np.abs(P - (lo + hi) / 2) - (hi - lo) / 2 + r
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def su(a, b, k=2.0):
    """Union, the joint filled as flesh fills it."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def mirror(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); return Q


_DIRS = (('left', 0, 1), ('right', 0, -1), ('bottom', 1, 1), ('top', 1, -1), ('back', 2, 1), ('front', 2, -1))


def carve(bone, sdf, lo, hi, cell, mat, name='carve', hide=None, mats=None, tint_sides=True, snap_to=0.0):
    """The blocks of `cell` inside sdf(P) < 0, only their outer faces, joined into the largest rectangles there are. mats(P) may give
    each block a number, mat then being the list of materials; hide(P): faces that another part covers are left out."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.maximum(1, np.round((hi - lo) / cell).astype(int)); cell = float(cell)
    lo = lo + (zlib.crc32(bone.name.encode()) % 9 - 4) * 0.031             # no two bones' faces in one plane: where they overlap they would flicker
    ax = [lo[i] + (np.arange(n[i]) + 0.5) * cell for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
    occ = sdf(P) < 0
    if occ.any():                                                           # no lone blocks in the air
        pad = np.pad(occ, 1); nb = sum(np.roll(pad, s, a)[1:-1, 1:-1, 1:-1].astype(int) for a in range(3) for s in (1, -1)); occ &= nb > 0
    ids = mats(P).astype(int) if mats is not None else np.zeros(occ.shape, int); lst = mat if isinstance(mat, (list, tuple)) else [mat]
    gone = hide(P) if hide is not None else np.zeros(occ.shape, bool); pad = np.pad(occ, 1); count = 0
    for face, a, s in _DIRS:
        out = occ & ~np.roll(pad, -s, a)[1:-1, 1:-1, 1:-1] & ~gone; b, c = [i for i in range(3) if i != a]
        for i in range(n[a]):
            m = np.take(out, i, a).copy(); t = np.take(ids, i, a)
            if not m.any(): continue
            for x, y in np.argwhere(m):
                if not m[x, y]: continue
                k = t[x, y]; h = 1; row = lambda X, y1, y2: m[X, y1:y2].all() and (t[X, y1:y2] == k).all()
                while y + h < m.shape[1] and h < 24 and m[x, y + h] and t[x, y + h] == k: h += 1
                w = 1
                while x + w < m.shape[0] and w < 24 and row(x + w, y, y + h): w += 1
                m[x:x + w, y:y + h] = False
                o = np.zeros(3); z = np.zeros(3); o[a] = lo[a] + (i + (s > 0)) * cell; o[b] = lo[b] + x * cell; o[c] = lo[c] + y * cell; z[b] = w * cell; z[c] = h * cell
                bb.cube(bone, o - (np.eye(3)[a] * s * 0.012), z, lst[k], name=name, skip=tuple(f for f, *_ in _DIRS if f != face), info={'ao': True}); count += 1
    return count


def m_field(mat, f, s, ctx):
    """vox whose colour is a function of the place: mat['fn'](P, face, wn) -> colours, or (colours, light 0..1)."""
    P = np.asarray(f.P, np.float32); td = min(max(1, f.td), 2); g = mat.get('g', td); cell = np.floor(P * g + 1e-3).astype(np.int64); wn = _hash(cell[..., 0], cell[..., 1], cell[..., 2], mat.get('seed', 0) + 7)
    r = mat['fn'](P, f.face, wn); rgb, lit = r if isinstance(r, tuple) else (r, None); rgb = np.asarray(rgb, np.float32)
    a = mat.get('amp', 0.16); k = 1 + a * ((wn - 0.5) * 1.2 + (vnoise(P, mat.get('sc', 3.0), 5) - 0.5) * 1.4)
    rgb = np.clip(_light(rgb, np.round(k / 0.045) * 0.045), 0, 255); glow = None
    if lit is not None and (np.asarray(lit) > 0).any(): glow = np.zeros((f.H, f.W, 4), np.float32); glow[..., :3] = rgb; glow[..., 3] = 255 * np.clip(lit, 0, 1)
    return rgb, None, glow


BP.PAINTERS['field'] = m_field
BP.NO_SNAP = tuple(BP.NO_SNAP) + ('field',)
def field(fn, color='#888888', **kw): return M('field', color, fn=fn, **kw)
def tile(P, col): return np.tile(C(col), P.shape[:-1] + (1,)).astype(np.float32)
def blend(a, b, w): w = np.clip(w, 0, 1)[..., None]; return a * (1 - w) + (C(b) if isinstance(b, str) else b) * w
def grad3(stops, x): return _grad(stops, x)
def cracks(P, sc, w, seed, thin=0.45):
    """Lines of light: where two drifts of noise cross their middle."""
    return (np.abs(vnoise(P, sc, seed) - 0.5) < w) & (vnoise(P, sc * 1.7, seed + 1) > thin)
