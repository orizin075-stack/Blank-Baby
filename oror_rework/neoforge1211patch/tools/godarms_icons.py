"""godarms_icons.py <dir with the jar's relic3d obj and textures> <textures/item out dir> <preview.png>: the 82 arms of the gods
(weapon and awakened) drawn anew from their own models (r113): the old icons were the models' small photographs, grey and
without an edge. Here each is drawn large, its blade or haft laid along the diagonal and set to fill the square, lit in four
steps from the upper left, its colours brought to a dozen, and edged with a dark line; the awakened ones shine."""
import glob, math, os, sys
import numpy as np
from PIL import Image, ImageDraw


def load(p):
    V, N, UV, F = [], [], [], []; mat = 'base'
    for l in open(p):
        t = l.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'vt': UV.append([float(x) for x in t[1:3]])
        elif t[0] == 'vn': N.append([float(x) for x in t[1:4]])
        elif t[0] == 'usemtl': mat = t[1]
        elif t[0] == 'f':
            q = [[int(k) - 1 if k else 0 for k in x.split('/')] for x in t[1:]]
            for i in range(1, len(q) - 1): F.append((q[0], q[i], q[i + 1], mat == 'glow'))
    return np.array(V), np.array(UV), np.array(N), F


def turn(ax, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


UPRIGHT = {'innocence', 'mary_sue', 'ouroboros', 'savior'}      # stand as they are


def draw(obj, tex, size=32, ss=6):
    V, UV, N, F = load(obj); T = np.asarray(Image.open(tex).convert('RGBA')).astype(float); th, tw = T.shape[:2]
    P = V - (V.max(0) + V.min(0)) / 2; ext = V.max(0) - V.min(0); who = os.path.basename(obj).rsplit('_', 1)[0]
    if who not in UPRIGHT and ext[0] > 1.5 * ext[1]: P = P @ turn('z', math.pi / 2).T; ext = ext[[1, 0, 2]]
    # what is long and thin lies on the diagonal; what is broad is only turned a little
    if who not in UPRIGHT: M = turn('z', -math.pi / 4) @ turn('y', 0.5) @ (turn('y', math.pi / 2) if ext[2] > 1.25 * ext[0] else np.eye(3))
    else: M = turn('x', 0.18) @ turn('y', -0.42 + (math.pi / 2 if ext[2] > 1.25 * ext[0] else 0))
    P = P @ M.T; Nn = N @ M.T; n = size * ss; lo, hi = P[:, :2].min(0), P[:, :2].max(0); sc = (size - 3.0) * ss / max(hi - lo)
    X = (P[:, 0] - (lo[0] + hi[0]) / 2) * sc + n / 2; Y = n / 2 - (P[:, 1] - (lo[1] + hi[1]) / 2) * sc; Z = P[:, 2]
    zb = np.full((n, n), -1e9); col = np.zeros((n, n, 3)); a = np.zeros((n, n), bool); L = np.array([-0.5, 0.72, 0.5]); L = L / np.linalg.norm(L)
    for q in F:
        i = [k[0] for k in q[:3]]; x, y, z = X[i], Y[i], Z[i]
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-6: continue
        x0, x1, y0, y1 = max(0, int(x.min())), min(n - 1, int(x.max()) + 1), max(0, int(y.min())), min(n - 1, int(y.max()) + 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        u = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den; v = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den; w = 1 - u - v
        inn = (u >= -1e-3) & (v >= -1e-3) & (w >= -1e-3); d = u * z[0] + v * z[1] + w * z[2]; inn &= d > zb[y0:y1 + 1, x0:x1 + 1]
        if not inn.any(): continue
        t = [UV[k[1]] for k in q[:3]]; tu = u * t[0][0] + v * t[1][0] + w * t[2][0]; tv = u * t[0][1] + v * t[1][1] + w * t[2][1]
        c = T[np.clip((tv * th).astype(int), 0, th - 1), np.clip((tu * tw).astype(int), 0, tw - 1)]; inn &= c[..., 3] > 90
        nn = Nn[q[0][2]] if len(q[0]) > 2 else np.array([0, 0, 1.]); nn = nn if nn[2] >= 0 else -nn; lam = float(nn @ L)
        k = 1.12 if q[3] else (0.55, 0.78, 1.0, 1.24)[min(3, max(0, int((lam + 0.45) * 2.9)))]
        zb[y0:y1 + 1, x0:x1 + 1][inn] = d[inn]; col[y0:y1 + 1, x0:x1 + 1][inn] = np.clip(c[..., :3][inn] * k, 0, 255); a[y0:y1 + 1, x0:x1 + 1][inn] = True
    # a cell takes the colour most of it has, not the mean of it (the mean is what made mud)
    A = a.reshape(size, ss, size, ss).swapaxes(1, 2).reshape(size, size, -1); Cc = col.reshape(size, ss, size, ss, 3).swapaxes(1, 2).reshape(size, size, -1, 3); cov = A.mean(2); on = cov > 0.3
    out = np.zeros((size, size, 3)); al = np.zeros((size, size), bool)
    for y in range(size):
        for x in range(size):
            if on[y, x]:
                c = Cc[y, x][A[y, x]]; key = (c // 40).astype(int); kk = key[:, 0] * 64 + key[:, 1] * 8 + key[:, 2]; v, ct = np.unique(kk, return_counts=True); s = c[kk == v[ct.argmax()]]; out[y, x] = s.mean(0); al[y, x] = True
    return out, al


def finish(rgb, al, legend):
    size = len(al); px = rgb[al]
    # stronger: contrast about the middle, and colour
    l = px @ [0.3, 0.59, 0.11]; lo, hi = np.percentile(l, 4), np.percentile(l, 97); g = np.clip((l - lo) / max(18, hi - lo), 0, 1) ** 0.92 * 205 + 34
    px = l[:, None] + (px - l[:, None]) * 1.5; px = np.clip(px * (g / np.maximum(l, 12))[:, None], 0, 255)
    # a dozen colours
    im = Image.fromarray(px.reshape(1, -1, 3).astype('uint8')).quantize(13, method=Image.Quantize.MEDIANCUT, kmeans=3).convert('RGB'); px = np.asarray(im).reshape(-1, 3)
    o = np.zeros((size, size, 4), 'uint8'); o[al, :3] = px; o[al, 3] = 255
    e = np.zeros_like(al)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): e |= np.roll(np.roll(al, dy, 0), dx, 1)
    e &= ~al; o[e] = (16, 10, 18, 255)
    # light on the upper left edge, shade on the lower right
    for y in range(size):
        for x in range(size):
            if not al[y, x]: continue
            ul = not (y > 0 and al[y - 1, x]) or not (x > 0 and al[y, x - 1]); lr = not (y < size - 1 and al[y + 1, x]) or not (x < size - 1 and al[y, x + 1])
            k = 1.22 if ul and not lr else 0.72 if lr and not ul else 1; o[y, x, :3] = np.clip(o[y, x, :3] * k + (10 if k > 1 else 0), 0, 255)
    if legend:      # what is awake shines: three glints in its brightest colour
        c = px[np.argmax(px.astype(int).max(1) * 2 + (px.astype(int).max(1) - px.astype(int).min(1)))]; c = np.clip(c.astype(int) + 60, 0, 255); free = ~(al | e)
        spots = [(y, x) for y in range(2, size - 2) for x in range(2, size - 2) if free[y - 1:y + 2, x - 1:x + 2].all() and (al[max(0, y - 5):y + 6, max(0, x - 5):x + 6]).any()]
        rnd = np.random.default_rng(int(al.sum())); used = []
        for y, x in [spots[i] for i in rnd.permutation(len(spots))]:
            if len(used) >= 3: break
            if any(abs(y - a) + abs(x - b) < 11 for a, b in used): continue
            used.append((y, x)); o[y, x] = (255, 255, 255, 255)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): o[y + dy, x + dx] = (*c, 255)
    return Image.fromarray(o)


def one(a):
    r, n = a; b = os.path.join(r, 'assets/oror_supreme_bosses'); return n, finish(*draw(f'{b}/models/item/relic3d/{n}.obj', f'{b}/textures/item/relic3d/{n}.png'), n.endswith('_legend'))


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    r, out, prev = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    N = sorted(os.path.basename(p)[:-4] for p in glob.glob(r + '/assets/oror_supreme_bosses/models/item/relic3d/*.obj') if p.endswith(('_weapon.obj', '_legend.obj')))
    with ProcessPoolExecutor(4) as p: ims = list(p.map(one, [(r, n) for n in N]))
    for n, im in ims: im.save(f'{out}/{n}.png')
    W = 14; o = Image.new('RGB', (W * 104, (len(ims) + W - 1) // W * 112), (110, 118, 128)); d = ImageDraw.Draw(o)
    for k, (n, i) in enumerate(ims): i = i.resize((96, 96), Image.NEAREST); x, y = k % W * 104 + 4, k // W * 112 + 2; o.paste(i, (x, y), i); d.text((x, y + 97), n[:17], fill=(255, 255, 255))
    o.save(prev); print(len(ims))
