"""The Great Purgatory Kingdom's map (docs/three_capitals_v2_4_761.md, A2): where its seven walls, its terraces, its avenues, its river of fire and its twelve quarters lie.

The document gives the walls' distances from the middle (1035, 915, 795, 675, 555, 435, 315) and quarters three and four hundred blocks wide that lie across them, and says that no wall may cut a quarter in two, and no two
walls may touch. So a wall is the edge of a ground, not a circle: the ground inside wall k is the disc of its radius, and every quarter that belongs inside it with a strip about it, and all the ground inside the next wall
with forty-four blocks about it, less every quarter that belongs outside it. The city rises seven steps to the palace: one at each wall.

purgatory_plan.py <out.png> [scale]: draws the map. plan(): everything, for the drawing and for the builder.
"""
import math
import sys

import contourpy
import numpy as np
from scipy import ndimage as nd

HALF = 1200                                  # the map reaches so far from the middle
CELL = 4                                     # the grid the walls are found on
WALLS = [1035, 915, 795, 675, 555, 435, 315]
APART, STRIP = 46, 26                        # wall from wall, wall from quarter
GROUND, STEP = 160, 6                        # the first terrace's floor, and how much higher each next one lies
PALACE = 150                                 # half of the palace's site

# name: middle x, z, half width, half depth, how many walls lie about it, what it is
QUARTERS = {
    'market': (0, 590, 200, 150, 4, '鍛金市場・黄金礼拝広場'),
    'forge': (-450, 180, 155, 160, 5, '大鍛造区'),
    'alchemy': (420, -330, 155, 135, 5, '錬金・炎術区'),
    'farms': (470, 385, 150, 122, 5, '菌農・牧畜区'),
    'camp': (-470, -320, 175, 165, 5, '王国軍営'),
    'harbour': (690, -16, 170, 120, 4, '燼河港'),
    'stores': (-80, -580, 130, 110, 5, '地下貯蔵・軍医域'),
    'embassy': (-100, -332, 84, 60, 6, '外交門・異界交易館'),              # (the document has it in the south-east, where it leaves no room for a wall between it and the farms: by the north road, the envoys' own way out)
}
# the four avenues: the axis they run along, the line they keep to, which way out
AVENUES = {'s': ('z', 0, 1), 'w': ('x', -70, -1), 'n': ('z', 130, -1), 'e': ('x', 184, 1)}


def grounds():
    n = 2 * HALF // CELL + 1; ax = np.arange(n) * CELL - HALF; X, Z = np.meshgrid(ax, ax); r = np.hypot(X, Z)
    box = lambda q, m: (abs(X - q[0]) <= q[2] + m) & (abs(Z - q[1]) <= q[3] + m); near = lambda a, m: nd.distance_transform_edt(~a) * CELL <= m
    gates = [{} for _ in range(7)]; out, inner = [None] * 7, np.maximum(abs(X), abs(Z)) <= PALACE + 34
    for k in range(6, -1, -1):
        g = (r <= WALLS[k]) | near(inner, APART if k < 6 else 0)
        for q in QUARTERS.values():
            if q[4] >= k + 1: g |= box(q, STRIP)
        no = np.zeros_like(g)
        for q in QUARTERS.values():
            if q[4] < k + 1: no |= box(q, STRIP + APART * (k - q[4]))      # (room for the walls between)
        must = near(inner, APART if k < 6 else 0)
        for q in QUARTERS.values():
            if q[4] >= k + 1: must |= box(q, STRIP)
        # no narrow necks and bays: rounded out and in, and what must be in stays in, what must be out stays out
        for _ in range(2):
            g = near(g, 60); g = ~near(~g, 60); g = ~near(~g, 48); g = near(g, 48); g = (g | must) & ~(no & ~must)
        L, m = nd.label(g); g = L == L[n // 2, n // 2]; g = nd.binary_fill_holes(g)
        for a, (axis, at, sg) in AVENUES.items():                       # straight across each avenue, fifty blocks to either side, as far out as the ground comes anywhere on that stretch
            i = np.nonzero(abs(ax - at) <= 50)[0]; q = g if axis == 'z' else g.T; way = ax * sg > 0; v = max(int((ax * sg)[way & q[:, j]].max()) for j in i); q[np.ix_(way & (ax * sg <= v), i)] = True; gates[k][a] = (v + CELL // 2) * sg
        out[k] = g; inner = g
    return ax, out, gates


def area(q): x, z = q[:, 0], q[:, 1]; return .5 * float(np.sum(x * np.roll(z, -1) - z * np.roll(x, -1)))


def simple(line, tol):
    """The same closed line with as few corners as leave it nowhere farther off than tol (Douglas and Peucker)."""
    def cut(p):
        if len(p) < 3: return [p[0]]
        a, b = p[0], p[-1]; l = np.hypot(*(b - a)); d = abs((p[:, 0] - a[0]) * (b[1] - a[1]) - (p[:, 1] - a[1]) * (b[0] - a[0])) / l if l > 0 else np.hypot(*(p - a).T); i = int(np.argmax(d))
        return cut(p[:i + 1]) + cut(p[i:]) if d[i] > tol else [a]
    m = len(line) // 2; return np.array(cut(line[:m + 1]) + cut(np.concatenate([line[m:], line[:1]])))


def split_long(p, reach):
    out = []
    for a, b in zip(p, np.roll(p, -1, 0)): k = max(1, round(np.hypot(*(b - a)) / reach)); out += [a + (b - a) * i / k for i in range(k)]
    return np.array(out)


_P = None


def plan():
    global _P
    if _P is None:
        ax, G, gates = grounds(); walls = []
        for k, g in enumerate(G):
            f = nd.gaussian_filter(g.astype(float), 3.0); L = contourpy.contour_generator(ax, ax, f).lines(.5); q = max(L, key=lambda p: abs(area(p)))[:-1]; q = q if area(q) > 0 else q[::-1]
            walls.append(np.round(split_long(simple(q, 5), 96 if k < 5 else 84)).astype(int))
        _P = dict(walls=walls, gates=gates, quarters=QUARTERS)
    return _P


def draw(out, scale=.5):
    from PIL import Image, ImageDraw
    P = plan(); n = int(2 * HALF * scale); T = lambda x, z: ((x + HALF) * scale, (z + HALF) * scale); im = Image.new('RGB', (n, n), (58, 22, 18)); d = ImageDraw.Draw(im); col = [(74, 58, 54), (86, 62, 56), (98, 66, 58), (110, 72, 60), (124, 80, 62), (140, 92, 64), (164, 112, 66)]
    for w, c in zip(P['walls'], col): d.polygon([T(*p) for p in w], fill=c)
    for x, z, w, dd, v, name in QUARTERS.values(): d.rectangle([*T(x - w, z - dd), *T(x + w, z + dd)], fill=(176, 126, 74), outline=(250, 210, 120), width=2)
    d.rectangle([*T(-PALACE, -PALACE), *T(PALACE, PALACE)], fill=(236, 190, 70))
    for w, g in zip(P['walls'], P['gates']):
        q = [T(*p) for p in w]; d.line(q + [q[0]], fill=(20, 16, 18), width=max(2, int(14 * scale))); [d.ellipse([a - 4, b - 4, a + 4, b + 4], fill=(240, 170, 60)) for a, b in q]
        for a, v in g.items(): x, z = (AVENUES[a][1], v) if AVENUES[a][0] == 'z' else (v, AVENUES[a][1]); x, z = T(x, z); d.rectangle([x - 5, z - 5, x + 5, z + 5], fill=(255, 255, 255))
    im.save(out); return P


if __name__ == '__main__':
    P = draw(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .4); D = [np.concatenate([a + (b - a) * np.linspace(0, 1, 24, endpoint=False)[:, None] for a, b in zip(w, np.roll(w, -1, 0))]) for w in P['walls']]
    print('blocks of wall', [int(np.hypot(*(np.roll(w, -1, 0) - w).T).sum()) for w in P['walls']], 'corners', [len(w) for w in P['walls']])
    print('apart', [int(np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1).min())) for a, b in zip(D, D[1:])])
    for v, w in zip(WALLS, D):
        for k, (x, z, hw, hd, *_r) in QUARTERS.items():
            m = np.hypot(np.maximum(0, abs(w[:, 0] - x) - hw), np.maximum(0, abs(w[:, 1] - z) - hd)).min()
            if m < 16: print('wall', v, 'comes to', k, int(m))
    for g in P['gates']: print(g)
