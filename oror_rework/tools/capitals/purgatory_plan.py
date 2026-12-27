"""The Great Purgatory Kingdom's map (docs/three_capitals_v2_4_761.md, A2): where its seven walls, its terraces, its avenues, its river of fire and its twelve quarters lie.

The document gives the walls' distances from the middle on the south axis (1035, 915, 795, 675, 555, 435, 315) and quarters three and four hundred blocks wide that lie across them, and says that no wall may cut a quarter in two:
the lines bend round the quarters. So the walls are drawn as contour lines: a field that is the plain distance from the middle far out, is level inside every quarter, and is as smooth as a stretched skin between (Laplace's
equation, solved on a coarse grid). A contour of that field cannot enter a quarter, two contours never touch, and they crowd and spread by themselves as the ground lets them. The city rises seven steps to the palace: one at each wall.

purgatory_plan.py <out.png> [scale]: draws the map. plan(): everything, for the drawing and for the builder.
"""
import math
import sys

import numpy as np

HALF = 1200                                  # the map reaches so far from the middle
CELL = 4                                     # the field's grid
WALLS = [1035, 915, 795, 675, 555, 435, 315]
GROUND, STEP = 160, 6                        # the first terrace's floor, and how much higher each next one lies
PALACE = 150                                 # half of the palace's site

# name: middle x, z, half width, half depth, field value inside (which band it belongs to), what it is
QUARTERS = {
    'market': (0, 590, 200, 150, 735, '鍛金市場・黄金礼拝広場'),
    'forge': (-450, 180, 155, 160, 615, '大鍛造区'),
    'alchemy': (420, -330, 155, 135, 615, '錬金・炎術区'),
    'farms': (530, 420, 180, 140, 735, '菌農・牧畜区'),
    'camp': (-470, -320, 175, 165, 495, '王国軍営'),
    'harbour': (690, 0, 170, 120, 735, '燼河港'),
    'stores': (-80, -580, 130, 110, 495, '地下貯蔵・軍医域'),
    'embassy': (232, 262, 84, 62, 375, '外交門・異界交易館'),
}


def field():
    """rho on the coarse grid: rho[z, x]."""
    n = 2 * HALF // CELL + 1; ax = np.arange(n) * CELL - HALF; X, Z = np.meshgrid(ax, ax)
    r = np.hypot(X, Z); rho = r.copy(); fixed = (r > 1080) | (np.maximum(abs(X), abs(Z)) <= PALACE + 16)
    rho[np.maximum(abs(X), abs(Z)) <= PALACE + 16] = 250
    for x, z, w, d, v, _ in QUARTERS.values():
        m = (abs(X - x) <= w + 10) & (abs(Z - z) <= d + 10); rho[m] = v; fixed |= m
    # the plain distance pulls a little too, so that the walls stay near where the document has them
    pull = .0016
    for level in (8, 4, 2, 1):                                          # coarse first: the skin settles quickly
        a, f, t = rho[::level, ::level].copy(), fixed[::level, ::level], r[::level, ::level]; k = pull * level * level
        for _ in range(900 if level > 1 else 500):
            p = np.pad(a, 1, mode='edge'); m = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + k * 4 * t) / (4 + 4 * k); a = np.where(f, a, m)
        if level > 1:
            zi = np.arange(n) / level; i0 = np.minimum(zi.astype(int), a.shape[0] - 2); fr = zi - i0
            b = a[i0] * (1 - fr)[:, None] + a[i0 + 1] * fr[:, None]; b = b[:, i0] * (1 - fr)[None] + b[:, i0 + 1] * fr[None]; rho = np.where(fixed, rho, b)
        else:
            rho = a
    return rho


def contour(rho, v):
    """The closed line round the middle where the field is v, as points in blocks, walked round by angle and distance (marching out from the middle along rays, then along the line)."""
    import contourpy
    n = rho.shape[0]; ax = np.arange(n) * CELL - HALF; L = contourpy.contour_generator(ax, ax, rho).lines(v)
    best = max(L, key=lambda q: abs(area(q))); return best[:-1] if np.allclose(best[0], best[-1]) else best


def area(q):
    x, z = q[:, 0], q[:, 1]; return .5 * float(np.sum(x * np.roll(z, -1) - z * np.roll(x, -1)))


DIRS = [(1, 0), (2, 1), (1, 1), (1, 2), (0, 1), (-1, 2), (-1, 1), (-2, 1), (-1, 0), (-2, -1), (-1, -1), (-1, -2), (0, -1), (1, -2), (1, -1), (2, -1)]


def corners(line, reach):
    """The wall's corners: the line in straight stretches of so many blocks at most, each in one of the sixteen directions that lie well in blocks (1:0, 2:1, 1:1)."""
    seg = np.hypot(*(np.roll(line, -1, 0) - line).T); s = np.concatenate([[0], np.cumsum(seg)]); total = s[-1]; k = max(8, round(total / reach)); at = np.linspace(0, total, k, endpoint=False)
    # corners where the line bends most: each of the even places slides along it to the sharpest bend near by
    fine = np.linspace(0, total, int(total / 4), endpoint=False); f = np.stack([np.interp(fine, s, np.append(line[:, i], line[0, i])) for i in (0, 1)], 1); m = len(f); w = 7
    t0, t1 = f - np.roll(f, w, 0), np.roll(f, -w, 0) - f; bend = abs((np.arctan2(t1[:, 1], t1[:, 0]) - np.arctan2(t0[:, 1], t0[:, 0]) + math.pi) % (2 * math.pi) - math.pi); step = m / k; pick = []
    for i in range(k):
        c = int(i * step); near = np.arange(c - int(step * .34), c + int(step * .34) + 1); j = near[int(np.argmax(bend[near % m] - .002 * abs(near - c)))]; pick.append(j % m)
    p = f[sorted(set(pick))]; k = len(p); q = [np.round(p[0] / 2) * 2]
    for i in range(1, k):
        d = p[i] - q[-1]; a = math.atan2(d[1], d[0]); u = min(DIRS, key=lambda e: abs((math.atan2(e[1], e[0]) - a + math.pi) % (2 * math.pi) - math.pi)); m = (d @ np.array(u)) / (u[0] ** 2 + u[1] ** 2)
        q.append(q[-1] + np.array(u) * round(m))
    return np.array(q, int)


def plan():
    rho = field(); walls = [corners(contour(rho, v), 92 if v > 500 else 70) for v in WALLS]
    return dict(rho=rho, walls=walls, quarters=QUARTERS)


def draw(out, scale=.5):
    from PIL import Image, ImageDraw
    P = plan(); rho = P['rho']; n = int(2 * HALF * scale); T = lambda x, z: ((x + HALF) * scale, (z + HALF) * scale)
    band = np.digitize(-rho, [-v for v in WALLS]); col = np.array([(58, 22, 18), (74, 58, 54), (86, 62, 56), (98, 66, 58), (110, 72, 60), (124, 80, 62), (140, 92, 64), (164, 112, 66)], np.uint8)
    im = Image.fromarray(col[band]).resize((n, n), Image.NEAREST); d = ImageDraw.Draw(im)
    for x, z, w, dd, v, name in QUARTERS.values(): d.rectangle([*T(x - w, z - dd), *T(x + w, z + dd)], fill=(176, 126, 74), outline=(250, 210, 120), width=2)
    d.rectangle([*T(-PALACE, -PALACE), *T(PALACE, PALACE)], fill=(236, 190, 70))
    for i, w in enumerate(P['walls']):
        q = [T(*p) for p in w]; d.line(q + [q[0]], fill=(20, 16, 18), width=max(2, int(12 * scale))); [d.ellipse([a - 4, b - 4, a + 4, b + 4], fill=(240, 170, 60)) for a, b in q]
    im.save(out); return P


if __name__ == '__main__':
    P = draw(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .4)
    for v, w in zip(WALLS, P['walls']):
        e = np.roll(w, -1, 0) - w; print(v, len(w), 'corners', int(np.hypot(*e.T).sum()), 'blocks', 'last joint', (int(e[-1][0]), int(e[-1][1])))
    # how near two neighbours come, and whether any wall enters a quarter
    dense = [np.concatenate([a + (b - a) * np.linspace(0, 1, 24, endpoint=False)[:, None] for a, b in zip(w, np.roll(w, -1, 0))]) for w in P['walls']]
    for a, b, v in zip(dense, dense[1:], WALLS): print('between', v, 'and the next at least', int(np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1).min())))
    for v, w in zip(WALLS, dense):
        for k, (x, z, hw, hd, *_r) in QUARTERS.items():
            m = (abs(w[:, 0] - x) < hw) & (abs(w[:, 1] - z) < hd)
            if m.any(): print('wall', v, 'inside', k, int(m.sum()))
