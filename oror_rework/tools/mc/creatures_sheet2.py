"""(r113, the user: "人間じゃないタイプはもうちょい見た目をイラストに近づけて") a second pass at those furthest from the sheets: how the sheets draw them,
not only what: fur and feathers in square bars, light in clean cut blades, horns and mountains in stepped blocks. Laid over creatures_sheet's."""
import math
import numpy as np
import creatures_ia as CI
import creatures_sheet as CS
from paint import M
from voxkit import V, C, vox, crys, link, round_link, shard, plume, ball, carve, el, cap, path, bx, su, mirror, field, tile, blend, grad3, cracks, vnoise
from creatures_sheet import rig, unit, lantern, R3, toes, pine, _hash

RECIPES = {}


def recipe(fn): RECIPES[fn.__name__] = fn; return fn


def bar(bone, a, d, L, w, th, mat, face=(0, 0, -1), tip=True):
    """A tuft or a feather as the sheets have it: a flat bar with square ends, its last quarter stepped back to one side."""
    a, d = V(*a), unit(V(*d)); f = V(*face); s = unit(np.cross(d, f)) if tip else None
    CI.seg(bone, tuple(a), tuple(a + d * L * (0.82 if tip else 1.0)), w, th, dict(mat, t0=0, t1=0.82 if tip else 1.0), up=tuple(f), ext=0)
    if tip: k = 1 if int(abs(a[0] * 7 + a[1] * 3 + a[2])) % 2 else -1; CI.seg(bone, tuple(a + d * L * 0.8 + s * w * 0.17 * k), tuple(a + d * L + s * w * 0.17 * k), w * 0.62, th * 0.94, dict(mat, t0=0.8, t1=1.0), up=tuple(f), ext=0)


def blade(bone, a, d, L, w, th, mat, face, side=1):
    """A blade of light cut on the slant: full to two thirds, then three steps to a point on one side."""
    a, d = V(*a), unit(V(*d)); f = V(*face); s = unit(np.cross(d, f)) * side
    for t0, t1, k in ((0, 0.64, 1.0), (0.63, 0.78, 0.74), (0.77, 0.9, 0.48), (0.89, 1.0, 0.22)):
        o = s * w * (1 - k) * 0.5; CI.seg(bone, tuple(a + d * L * t0 + o), tuple(a + d * L * t1 + o), w * k, th, dict(mat, t0=t0, t1=t1), up=tuple(f), ext=0)


def beads(bone, A, B, sag, n, s, mat):
    """A chain of small gold cubes hung between two points."""
    A, B = V(*A), V(*B)
    for i in range(n + 1): t = i / n; CI.cbox(bone, tuple(A + (B - A) * t + V(0, sag * 4 * t * (1 - t), 0)), (s, s, s), mat, rot=(0.785 * (i % 2), 0, 0))


# ============================================================================================================= Eomaia
@recipe
def eomaia():
    r = rig('eomaia', td=1); rng = np.random.default_rng(21)
    cream = vox('#ece4d4', amp=0.09, sc=3, mix=[('#fbf7ee', 0.4, 2.6), ('#d8ccb6', 0.25, 2.2)]); gold = vox('#cda252', amp=0.14, mix=[('#edd08a', 0.35, 1.8), ('#a07a34', 0.25, 1.8)]); glass = vox('#5fc4d8', amp=0.16, mix=[('#d0f8fc', 0.4, 1.4)], lit=0.32, edge=0); cloth = vox('#3d5f8c', amp=0.12, mix=[('#54789f', 0.35, 2.4)], rim='#d8b05a')
    tufts = [vox('#efe6d2', grad=[(0, a), (0.5, b), (1, c)], amp=0.09, gj=0.1) for a, b, c in (('#cbb894', '#efe5d0', '#fbf6ea'), ('#c2ac86', '#e4d6ba', '#f2e8d4'), ('#b89e74', '#d8c49e', '#eadab8'), ('#c8b48c', '#e6d2a4', '#e0b468'), ('#c0b08e', '#dcdcc0', '#a4c8a0'))]      # cream and sand; now and then amber and jade at the ends (the text)
    ivory = vox('#f4ecd8', grad=[(0, '#dccfae'), (0.4, '#f4ecd8'), (1, '#fffdf4')], amp=0.06); antler = vox('#b4843f', amp=0.14, sc=3, mix=[('#cfa05a', 0.4, 2.6), ('#8c6430', 0.3, 2.2)])
    prim = vox('#eee8dc', grad=[(0, '#5d8fa8'), (0.22, '#8db9c6'), (0.46, '#e2e4de'), (1, '#fbf8f0')], amp=0.08, gj=0.08); sec = vox('#dfe3de', grad=[(0, '#4f7f9c'), (0.4, '#84b2c0'), (0.75, '#dfe3de'), (1, '#f8f5ec')], amp=0.08, gj=0.08); cov = vox('#5a8aa6', grad=[(0, '#40688a'), (0.6, '#5f94ac'), (1, '#9cc6cf')], amp=0.1, gj=0.1)
    finm = vox('#7fb6c4', grad=[(0, '#46708c'), (0.45, '#76b2c2'), (0.8, '#bfe2e4'), (1, '#f2fbf8')], amp=0.09, gj=0.08); dark = vox('#4a3c36', edge=0.3)
    def scales(P): q = P[..., 1] * 0.9 + 0.35 * P[..., 2]; s = blend(tile(P, '#56809c'), '#86b2c2', (vnoise(P, 3.4, 74) - 0.42) * 5); s = blend(s, '#3c5f82', (vnoise(P, 2.6, 75) - 0.6) * 6); return s * np.where((np.mod(q, 3.0) < 1.0) | (np.mod(P[..., 0] + P[..., 2] + np.floor(q / 3) * 1.5, 3.0) < 0.8), 0.82, 1.05)[..., None]
    def hide(P, w): s = blend(tile(P, '#ece4d4'), '#fbf7ee', (vnoise(P, 4, 71) - 0.45) * 5); s = blend(s, '#d6c8ae', (vnoise(P, 3, 72) - 0.6) * 5); return s * (1 - w[..., None]) + scales(P) * w[..., None]
    n5 = lambda P: 6 * (vnoise(P, 4, 73) - 0.5)
    coat = field(lambda P, f, wn: hide(P, np.clip((-P[..., 1] - 15 + 0.36 * (P[..., 2] + 4) + n5(P)) / 3, 0, 1) * (P[..., 2] > -9)), '#ece4d4', amp=0.09)
    shank = field(lambda P, f, wn: hide(P, np.clip((-P[..., 1] + 0.5 + n5(P)) / 3, 0, 1) * (np.abs(P[..., 0]) > 11.5)), '#ece4d4', amp=0.09)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -10, 0), anim='breath')
    trunk = lambda P: su(su(el(P, (0, -17, -14), (13, 14, 13)), el(P, (0, -15, 8), (10, 10.5, 17)), 6), el(P, (0, -15, 25), (11, 12, 11)), 5)
    carve(body, trunk, (-17, -34, -30), (17, 0, 38), 1.8, coat, hide=lambda P: (P[..., 2] < -8) & (P[..., 1] < -14))
    # the mane: bar over bar, from behind the ears down over the breast to the knees, the upper rows over the lower
    lk = [r.bone('mane_lock%d' % i, body, (0, -26, -16), anim='hair', amp=0.016, speed=0.05, phase=i * 0.7, drag=0.1) for i in range(9)]
    rows = [(-50, 7.0, 6.4, -27, 11, 0.95), (-46.5, 9.6, 8.6, -26, 12, 0.72), (-42.5, 11.6, 10.4, -25, 13, 0.52), (-38, 13.2, 12.0, -24, 14, 0.36), (-33.5, 14.4, 13.2, -23, 15, 0.26), (-29, 15.2, 14.0, -22, 15, 0.2), (-24.5, 15.6, 14.4, -21.5, 15, 0.15), (-20, 15.2, 14.2, -21, 14, 0.12), (-15.5, 14.0, 13.4, -21, 13, 0.08), (-11, 11.6, 12.0, -21, 12, 0.05)]
    for i, (y, rx, rz, zc, L, out) in enumerate(rows):
        n = int(round(2 * math.pi * (rx + rz) / 2 / 3.5))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) / n * 2 * math.pi; s, c = math.sin(a), -math.cos(a)                       # c < 0: the front
            if i < 5 and c < -0.52 + 0.08 * i: continue                                                       # the face looks out
            if i > 5 and c > 0.1: continue                                                                     # the back carries the saddle
            if i > 3 and c > 0.62: continue
            o = V(s * rx, y + rng.uniform(-1, 1), zc + c * rz); d = unit(V(s * out * 1.2, 1.0 - 0.55 * (i < 2), c * out + (0.25 if i < 3 else 0.0))); LL = L * rng.uniform(0.7, 1.35); d = unit(d + V(*rng.uniform(-0.13, 0.13, 3)))
            m = tufts[3 if (k * 5 + i * 3) % 11 == 0 else 4 if (k * 3 + i * 5) % 13 == 0 else (k + i * 2) % 3]; bar(lk[(k + i) % 9], o + V(s, 0, c) * rng.uniform(-0.5, 0.9), d, LL, 3.9, 2.2, m, face=(s, 0.12, c))
    # harness: a collar of chain on the breast and its jewel; saddle cloths with tassels
    for sx in (-1, 1): beads(body, (sx * 15, -23, -27), (sx * 3, -9.5, -38.4), 3.0, 9, 2.1, gold)
    CI.rbox(body, (-5.4, -14.0, -40.4), (5.4, -2.6, -37.6), gold, bevel=1.6); CI.cbox(body, (0, -8.4, -40.4), (5.6, 7.6, 1.6), cloth); CI.cbox(body, (0, -8.4, -41.0), (3.4, 5.6, 1.6), crys('#3fb4c8', '#a8eef4', lit=0.3)); CI.cbox(body, (0, -1.6, -39), (3.0, 2.6, 2.4), gold); CI.cbox(body, (0, 2.0, -39), (2.6, 5.0, 2.0), cream)
    for z, w, y in ((0, 9.6, -26.4), (9.4, 9.8, -26.2)): CI.box(body, (-w, y - 0.6, z - 4.4), (w, y + 1.0, z + 4.4), cloth); [CI.box(body, (sx * w - 0.7, y, z - 4.4), (sx * w + 0.7, y + 13, z + 4.4), cloth, rot=(0, 0, -sx * 0.13), pivot=(sx * w, y, z)) for sx in (-1, 1)]; CI.cbox(body, (0, y - 0.9, z), (4.6, 1.4, 4.6), gold, rot=(0, 0.785, 0)); CI.cbox(body, (0, y - 1.3, z), (2.4, 1.4, 2.4), glass, rot=(0, 0.785, 0))
    for sx in (-1, 1):
        for z in (-3, 6, 14): CI.cbox(body, (sx * 12.4, -12.6, z), (2.2, 2.4, 2.4), gold); CI.cbox(body, (sx * 12.6, -8.6, z), (2.0, 6.0, 2.0), cream)
    for k in range(5): z = 18 + k * 4.4; bar(body, (0, -26 + k * 0.7, z), (0, -0.7, 1), 9.5 - k * 0.6, 4.2, 1.2, finm, face=(1, 0, 0)); CI.cbox(body, (0, -26.6 + k * 0.7, z), (2.4, 1.8, 3.0), gold)
    neck = r.bone('neck', body, (0, -27, -20), anim='sway', ax=1, amp=0.03, speed=0.04); carve(neck, lambda P: cap(P, (0, -26, -18), (0, -38, -27), 10, 8.4), (-12, -48, -38), (12, -14, -8), 2.0, cream); head = r.bone('head', neck, (0, -38, -27), anim='head')
    # the head: a lion's breadth, a wolf's length of nose and stern brow; closed mouth
    def skull(P):
        Q = mirror(P); d = su(el(P, (0, -42.5, -31), (8.2, 7.6, 8.0)), bx(P, (-3.7, -42.0, -48), (3.7, -34.6, -36), 1.6), 2.6); d = su(d, cap(P, (0, -44.4, -38), (0, -41.0, -47.4), 2.7, 2.2), 1.6)            # the bridge of the nose
        d = su(d, el(Q, (6.6, -38, -33), (3.6, 4.6, 5.4)), 2.0); d = su(d, cap(Q, (1.8, -44.8, -39.4), (7.0, -47.0, -35.0), 1.3, 1.9), 0.9); return np.maximum(d, -el(Q, (4.7, -43.4, -40.6), (2.2, 1.3, 2.2)))
    fur = vox('#f0e9dc', amp=0.08, sc=3, mix=[('#fdfaf2', 0.42, 2.4), ('#d6cbb8', 0.24, 2.0)]); carve(head, skull, (-13, -54, -51), (13, -31, -21), 1.0, fur)
    CI.rbox(head, (-2.5, -43.0, -49.8), (2.5, -39.8, -47.2), vox('#40342f', amp=0.12), bevel=0.6); CI.box(head, (-0.4, -39.8, -48.7), (0.4, -36.8, -48.0), dark); [CI.box(head, (min(sx * 0.2, sx * 3.4), -36.9, -48.3), (max(sx * 0.2, sx * 3.4), -36.3, -47.6), dark) for sx in (-1, 1)]; [CI.box(head, (sx * 3.8 - 0.25, -36.9, -47.6), (sx * 3.8 + 0.25, -36.3, -38), dark) for sx in (-1, 1)]
    for sx in (-1, 1):
        CI.cbox(head, (sx * 4.8, -43.1, -39.9), (3.0, 1.9, 1.0), vox('#f0b83a', grad=[(0, '#b87a1c'), (0.55, '#f0b83a'), (1, '#ffe28a')], edge=0, lit=0.1), rot=(0, sx * 0.42, 0)); CI.cbox(head, (sx * 4.4, -43.1, -40.4), (0.95, 1.9, 0.6), vox('#1e140c', edge=0)); CI.cbox(head, (sx * 4.9, -44.3, -40.1), (3.8, 0.7, 1.2), vox('#7a6a58', edge=0), rot=(0, sx * 0.42, -sx * 0.3))
        CI.cbox(head, (sx * 8.4, -49.6, -28), (4.8, 6.4, 2.2), fur, rot=(0.1, sx * 0.3, sx * 0.55)); CI.cbox(head, (sx * 8.5, -49.4, -29.1), (2.4, 4.2, 1.0), vox('#b89a80', edge=0), rot=(0.1, sx * 0.3, sx * 0.55))
        round_link(head, [(sx * 7.2, -39.6, -36.4), (sx * 9.4, -32.6, -39.6), (sx * 10.6, -26.6, -44.6), (sx * 10.6, -24.2, -51.0), (sx * 9.4, -26.4, -57.0), (sx * 8.8, -30.0, -60.4)], (4.8, 2.0), ivory, step=1.6)
        CI.cbox(head, (sx * 7.5, -38.6, -36.8), (6.2, 3.6, 6.2), gold, rot=(-0.4, 0, -sx * 0.3)); CI.cbox(head, (sx * 10.5, -26.4, -45.0), (5.4, 2.6, 5.4), gold, rot=(-0.9, 0, 0)); lantern(head, (sx * 10.6, -23.4, -46), 3.0, gold, glass, 1.3)
        for k in range(5): bar(head, (sx * (8.4 + 0.3 * k), -45.4 + k * 3.0, -30.5 - k * 0.7), (sx * 0.5, 1, 0.5), 9.0, 3.4, 1.8, tufts[k % 3], face=(sx, 0, -0.5))
        # antlers of square timber: a beam swept out and back, one forward, tines standing up from both
        T = [[(4.4, -49, -29), (8, -55, -25), (15, -59, -22), (24, -61, -23), (31, -64.5, -28)], [(7, -54, -27), (12, -56, -36), (18, -58.5, -45), (22, -63, -50)], [(10, -57, -24), (10.6, -66, -22), (10, -75, -23)], [(17, -60, -22), (18.4, -70, -20), (17.6, -80, -21)], [(25, -61.5, -24), (26.4, -70, -23), (26, -77, -24)], [(14, -57, -40), (14.6, -65, -40), (14.2, -71, -41)], [(18.4, -70, -20), (22, -72, -17), (22.6, -76.6, -17)], [(30, -64, -27), (33, -69.6, -29)], [(10.4, -66, -22), (7.4, -69, -19), (7.0, -73, -19)]]
        W = [(3.0, 2.6, 2.2, 1.9, 1.3), (2.3, 1.9, 1.6, 1.2), (2.1, 1.7, 1.2), (2.1, 1.7, 1.2), (1.8, 1.5, 1.1), (1.7, 1.4, 1.1), (1.4, 1.2, 1.0), (1.4, 1.1), (1.3, 1.1, 1.0)]
        def horn(P):
            d = None
            for p, w in zip(T, W): e = path(P, [V(sx * x, y, z) for x, y, z in p], w, k=0.8); d = e if d is None else np.minimum(d, e)
            return d
        carve(head, horn, (min(sx * 2, sx * 36), -83, -54), (max(sx * 2, sx * 36), -46, -12), 2.0, antler)
        for j, (x, y, z, L) in enumerate(((22, -61, -49, 5.5), (15, -56.6, -40, 3.6), (31, -63, -28, 6.5))): cb = r.bone('charm%d' % (j if sx < 0 else j + 3), head, (sx * x, y, z), anim='hair', amp=0.08, speed=0.06, phase=j + sx, drag=0.1); lantern(cb, (sx * x, y, z), L, gold, glass, 1.5)
        for x, y, z, L in ((20, -59.6, -22.6, 5.0), (26, -61, -24, 3.4)): lantern(head, (sx * x, y, z), L, gold, glass, 1.3)
    CI.cbox(head, (0, -48.0, -36.0), (13.6, 2.8, 5.4), gold, rot=(-0.35, 0, 0)); [CI.cbox(head, (x, -51.2 - 1.6 * (abs(x) < 4), -36.6), (2.0, 5.4 + 2.2 * (abs(x) < 4), 2.0), gold) for x in (-6, -3, 3, 6)]; CI.cbox(head, (0, -49.6, -39.2), (4.6, 5.8, 1.8), gold, rot=(-0.2, 0, 0)); CI.cbox(head, (0, -49.6, -40.0), (2.6, 3.8, 1.4), crys('#4fc0d8', '#d8fbff', lit=0.32), rot=(-0.2, 0, 0))
    jaw = r.bone('jaw', head, (0, -35, -34), rot=(0.02, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-3.2, -36.2, -46), (3.2, -33.2, -34), 1.2), el(P, (0, -34, -33), (6, 3, 4)), 1.4), (-8, -37, -48), (8, -29, -28), 1.0, fur)
    for k in range(5): x = (k - 2) * 1.5; bar(jaw, (x, -33.4, -44.6 + abs(x) * 0.5), (0, 1, 0.05), 7.6 - abs(x) * 0.9, 1.7, 1.2, vox('#c8c6c0', grad=[(0, '#e4e0d6'), (1, '#a8b0b4')], amp=0.1))
    # legs: scaled outside above, white below, two broad rings of gold; paws with square dark claws
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, J, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', [V(sx * 10.6, -14, -15), V(sx * 12.0, 3, -15), V(sx * 12.0, 19, -17)], (7.4, 5.8, 5.0)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', [V(sx * 9.4, -12, 25), V(sx * 11.4, 2.5, 19), V(sx * 11.4, 19, 26)], (9.0, 5.6, 4.4))):
            up = r.bone(nm, body, tuple(J[0]), anim=an); carve(up, lambda P: cap(P, J[0], J[1], w[0], w[1]), tuple(np.minimum(J[0], J[1]) - 10), tuple(np.maximum(J[0], J[1]) + 10), 1.8, shank, hide=lambda P: trunk(P) < -2); low = r.bone(nm + '_low', up, tuple(J[1]), anim='knee'); F = V(J[2][0], 21.4, J[2][2] - 2.6)
            carve(low, lambda P: np.maximum(su(cap(P, J[1], J[2], w[1] * 0.96, w[2] * 0.92), el(P, tuple(F), (6.8, 4.2, 7.4)), 2), P[..., 1] - 24), tuple(np.minimum(J[1], F) - 10), (max(J[1][0], F[0]) + 10, 24, max(J[1][2], J[2][2]) + 9), 1.5, cream)
            for k in range(4): x = F[0] + (k - 1.5) * 3.2; CI.rbox(low, (x - 1.55, 19.6, F[2] - 9.4), (x + 1.55, 24, F[2] - 4), cream, bevel=0.6); CI.box(low, (x - 0.95, 21.0, F[2] - 11.4), (x + 0.95, 24, F[2] - 9.2), dark)
            for y, g, h in ((14.4, 1.0, 1.7), (5.6, 0.9, 1.5)): t = (y - J[1][1]) / (J[2][1] - J[1][1]); q = J[1] + (J[2] - J[1]) * t; CI.rbox(low, tuple(q + V(-w[1] - g, -h, -w[1] - g)), tuple(q + V(w[1] + g, h, w[1] + g)), gold, bevel=1.8); CI.cbox(low, tuple(q + V(0, h + 1.0, -w[1] - g + 0.4)), (2.6, 2.6, 1.4), gold)
            lantern(low, (J[2][0] + sx * (w[1] + 1.4), 7.0, J[2][2] + (0 if 'f' in nm[4] else -3)), 2.6, gold, glass, 1.4); [bar(low, J[1] + V(sx * 1.5, 1 + k * 3.4, w[1] * 0.7), V(sx * 0.35, 0.35, 1), 8.6 - k * 1.6, 3.2, 1.2, finm, face=(sx, 0, 0)) for k in range(3)]
    # wings: a white arm, gold at its crest; bars of feather, sea-blue at the root and white at the end
    for sx in (-1, 1):
        o, f, up_ = V(sx * 10, -27, -6), unit(V(sx * 0.84, 0, 0.54)), V(0, -1, 0); P = lambda a, b: o + f * a + up_ * b; nrm = unit(np.cross(f, up_)); w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, tuple(o), anim='sway', ax=2, amp=0.18, speed=0.06); A = [o, P(6, 12), P(8, 27), P(16, 38)]
        carve(w, lambda Q: path(Q, A, (5.6, 4.6, 3.8, 3.2), k=1.5), tuple(np.min(A, 0) - 7), tuple(np.max(A, 0) + 7), 1.8, cream); at = lambda t: A[min(2, int(t * 3))] + (A[min(2, int(t * 3)) + 1] - A[min(2, int(t * 3))]) * (t * 3 - min(2, int(t * 3)))
        link(w, [A[2] + up_ * 3, A[3] + up_ * 3.4, P(27, 45)], (4.4, 3.2), gold, step=2.6); CI.seg(w, tuple(P(9, 22)), tuple(P(9, 33)), 2.8, 6.2, gold, up=tuple(nrm))
        for k in range(9): t = k / 8; a = math.radians(22 - 92 * t); d = unit(f * math.cos(a) + up_ * math.sin(a)); bar(w, A[3] + d * 1.5 - f * 2.0 * t, d, 48 - 17 * t + (3 if k % 2 else 0), 6.0, 1.3, prim, face=tuple(nrm))
        for k in range(9): t = k / 8; q = A[3] + (A[1] - A[3]) * t; a = math.radians(-46 - 34 * t); d = unit(f * math.cos(a) + up_ * math.sin(a)); bar(w, q, d, 33 - 11 * t + (2.4 if k % 2 else 0), 5.4, 1.5, sec, face=tuple(nrm))
        for e in (1, -1):
            for row, (n, L0, a0, a1, off) in enumerate(((9, 19, 14, -78, 1.3), (8, 12, 6, -80, 2.2))):
                for k in range(n): t = (k + 0.5) / n; q = A[3] + (A[1] - A[3]) * max(0, t * 1.5 - 0.5); a = math.radians(a0 + (a1 - a0) * t); d = unit(f * math.cos(a) + up_ * math.sin(a)); bar(w, q + nrm * e * off, d, L0 * (1.05 - 0.25 * t), 4.8, 1.1, cov, face=tuple(nrm))
            S0, S1, S2 = P(20, 41) + nrm * e * 3.0, P(30, 24) + nrm * e * 3.0, P(17, 14) + nrm * e * 3.0; beads(w, S0, S1, 1.6, 9, 1.8, gold); beads(w, S1, S2, 3.0, 8, 1.8, gold); beads(w, A[2] + nrm * e * 4.4, S1, 4.0, 10, 1.4, gold)
            for q, L in ((S1, 4.0), (S2, 3.0), (P(25, 32) + nrm * e * 3.2, 3.0), (P(12, 30) + nrm * e * 4.6, 4.0)): lantern(w, tuple(q), L, gold, glass, 1.5)
    # the tail: scaled, sinking to the ground and curling out, a fan of fin at its end
    pts = [V(0, -16, 33), V(0, -10, 43), V(0.6, -1.5, 51.5), V(2.0, 7, 59.5), V(4.8, 12.6, 68.5)]; W = (7.4, 6.0, 4.7, 3.6, 2.6); b = body; tl = field(lambda P, f, wn: scales(P), '#56809c', amp=0.09)
    for i in range(4):
        p, q = pts[i], pts[i + 1]; b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.08, speed=0.05); carve(b, lambda P: cap(P, p, q, W[i], W[i + 1]), tuple(np.minimum(p, q) - W[i] - 1), tuple(np.maximum(p, q) + W[i] + 1), 1.5, tl)
        for k in range(3): z = p + (q - p) * (k + 0.3) / 3; bar(b, z + V(0, -W[i] * 0.8, 0), V(0, -0.35, 1), 8.6 - i * 0.8, 3.8, 1.2, finm, face=(1, 0, 0)); CI.cbox(b, tuple(z + V(0, -W[i] * 0.92, 0)), (2.0, 1.6, 2.4), gold)
    p = pts[-1]
    for sx in (-1, 1):
        for k in range(6): a = -0.1 + k * 0.23; bar(b, p + V(sx * k * 0.5, 0.0, 1.0), V(sx * math.sin(a) * 1.05, 0.10 + 0.05 * k, math.cos(a)), 26 - k * 2.4, 5.2, 1.2, finm, face=(0, -1, 0.1))
        link(b, [p + V(sx * 1.2, -1.4, -1), p + V(sx * 6, -1.0, 7), p + V(sx * 13, 0.6, 14)], (2.4, 1.6), gold, step=2.4); lantern(b, tuple(p + V(sx * 13, 0.6, 14)), 2.2, gold, glass, 1.4)
    r.height = 24.0 + 50.0
    return r


# =============================================================================================================== Teia
@recipe
def teia():
    r = rig('teia', td=1)
    plate = vox('#eceef3', amp=0.06, sc=5, mix=[('#fdfdff', 0.42, 4.0), ('#d3d8e3', 0.26, 3.4)], edge=0.6); shell = vox('#e8ebf1', amp=0.07, sc=4, mix=[('#fcfdff', 0.42, 3.2), ('#cbd1de', 0.28, 2.8)], edge=0.5); gold = vox('#c9a45c', amp=0.16, mix=[('#efd690', 0.35, 1.8)])
    def frame_c(P, face, wn): s = blend(tile(P, '#4c5164'), '#6d7389', (vnoise(P, 3, 61) - 0.5) * 6); s = blend(s, '#2f3342', (vnoise(P, 2.2, 62) - 0.58) * 7); on = cracks(P, 6.0, 0.02, 63, 0.5); return blend(s, '#6ff2ff', on * 1.0), on * 0.6
    frame = field(frame_c, '#4c5164', amp=0.16); light = vox('#7ff4ff', amp=0.16, mix=[('#e8feff', 0.4, 1.4)], lit=0.45, edge=0)
    light_ = lambda k=0: crys(*[('#f6eaa4', '#f2d4cc', '#c4a4f6', '#9cb4ff', '#6fdcff', '#a4f4ff'), ('#f2e2a8', '#d4b0fa', '#a4b0ff', '#74d4ff', '#84ecff'), ('#e8d0c4', '#b8a4fc', '#86c8ff', '#66e0ff', '#b4f8ff')][k % 3], lit=0.2)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -10, 2), anim='breath')
    core = lambda P: su(su(el(P, (0, -15, -15), (7.6, 10.5, 11)), el(P, (0, -15.5, 4), (5.6, 6.8, 14)), 5), el(P, (0, -14, 20), (7.4, 9, 9.5)), 4)
    carve(body, core, (-10, -28, -28), (10, -2, 32), 1.5, frame)
    # plates laid over the frame, gold at their edges, light in the gaps
    def pl(b, c, s, rot, m=plate): CI.cbox(b, c, s, m, rot=rot)
    for sx in (-1, 1):
        for c, s, ro in (((7.4, -18, -18), (1.6, 13, 9), (0.3, 0.12, -0.12)), ((7.6, -12, -9), (1.5, 10, 7), (0.2, -0.1, -0.1)), ((6.2, -17, -1), (1.4, 8.6, 6.4), (0.3, 0, -0.14)), ((6.0, -16.4, 6), (1.4, 8.4, 6.4), (0.3, 0, -0.14)), ((7.2, -17, 15), (1.6, 12, 9), (-0.2, 0.06, -0.1)), ((7.4, -12.5, 23), (1.6, 11, 8), (-0.4, 0.2, -0.08))): pl(body, (sx * c[0], c[1], c[2]), s, (ro[0], sx * ro[1], sx * ro[2]))
        for c, s, ro in (((8.6, -21.5, -19.5), (1.8, 15, 5.4), (0.42, 0.2, -0.16)), ((9.4, -17.5, -14.5), (1.8, 15, 5.4), (0.42, 0.1, -0.12)), ((9.0, -13, -10), (1.6, 12, 4.6), (0.42, 0, -0.1)), ((8.8, -19.5, 17.5), (1.8, 14, 5.4), (0.5, 0, -0.14)), ((9.0, -15, 22.5), (1.8, 13, 5.2), (0.5, 0, -0.1))): pl(body, (sx * c[0], c[1], c[2]), s, (ro[0], sx * ro[1], sx * ro[2])); CI.cbox(body, (sx * (c[0] + 0.5), c[1] - s[1] * 0.4, c[2] - 1.5), (1.6, 2.4, 4.0), gold, rot=(ro[0], 0, sx * ro[2]))
        for z in (-21, -5, 10, 19): CI.cbox(body, (sx * 8.4 if abs(z) > 12 else sx * 7.0, -14, z), (0.8, 3.0, 3.0), light, rot=(0.785, 0, 0))
        pl(body, (sx * 5.4, -20.5, -25.5), (6.6, 12, 1.6), (-0.3, -sx * 0.42, sx * 0.14)); pl(body, (sx * 4.6, -9.4, -24.0), (6.0, 9, 1.6), (0.5, -sx * 0.4, 0)); link(body, [(sx * 8.6, -26, -22), (sx * 5.0, -17, -28.4), (0, -9, -28.6)], (1.8, 1.5), gold)
        for k, (y, z, L) in enumerate(((-24, -24, 9), (-21, -21, 7.5), (-17.6, -19, 6))): shard(body, (sx * 6.8, y, z), (sx * 10.8, y - L * 0.72, z + L * 0.72), 2.6, light_(k))
    shard(body, (0, -20.5, -27.4), (0, -5.4, -28.6), 5.6, crys('#c8faff', '#6fe6ff', '#3fb8ff', lit=0.4), d=3.4); CI.cbox(body, (0, -21.4, -27.4), (6.4, 1.8, 3.4), gold)
    for k in range(9): z = -20 + k * 5.4; y = -25.6 + abs(z - 2) * 0.03 + (2.4 if -8 < z < 12 else 0); pl(body, (0, y, z), (6.4, 1.6, 5.4), (0.26, 0, 0)); shard(body, (0, y, z), (0, y - 8.4 + k * 0.4, z + 6.4), 2.0, light_(k), d=3.4)
    P0 = [V(0, -23, -21), V(0, -31.5, -25.5), V(0, -40, -26.5), V(0, -48, -25.0), V(0, -54, -27.5)]; W = (6.0, 5.2, 4.7, 4.4, 4.2); bone = body
    for i in range(4):
        bone = r.bone('neck%d' % (i + 1), bone, tuple(P0[i]), anim='sway', ax=1, amp=0.03, speed=0.05, phase=0.6 * i); a, b = P0[i], P0[i + 1]; d = unit(b - a); fw = unit(V(0, d[2], -d[1])) * -1; ang = math.atan2(b[2] - a[2], -(b[1] - a[1]))
        round_link(bone, [a, b], (W[i] * 1.5, W[i + 1] * 1.5), frame, up=(0, 0, -1), step=4); fr = V(0, 0, -1)
        for t in (0.22, 0.72):
            q = a + (b - a) * t; pl(bone, tuple(q + V(0, 0, -W[i] * 0.84)), (W[i] * 1.5, 5.0, 1.4), (ang - 0.24, 0, 0)); [pl(bone, tuple(q + V(sx * W[i] * 0.86, 0, 0.4)), (1.4, 5.0, W[i] * 1.5), (ang - 0.1, 0, sx * 0.14)) for sx in (-1, 1)]; pl(bone, tuple(q + V(0, 0, W[i] * 0.84)), (W[i] * 1.1, 4.4, 1.4), (ang + 0.26, 0, 0)); shard(bone, q + V(0, 0, W[i] * 0.8), q + V(0, -4.4, W[i] * 0.8 + 6.4), 1.8, light_(i), d=3.0)
    head = r.bone('head', bone, (0, -55, -27), anim='head')
    # a horse's long face in armour; a visor over the eye; a mane of light
    def skull(P): Q = mirror(P); d = su(el(P, (0, -57.5, -31), (5.2, 5.4, 6.8)), path(P, [(0, -57, -34), (0, -54.6, -44), (0, -53.0, -51)], (4.2, 2.9, 2.4)), 2.5); return su(d, cap(Q, (2.0, -60.4, -41), (4.8, -60.4, -31), 1.0, 1.8), 1.0)
    carve(head, skull, (-9, -66, -56), (9, -46, -21), 1.0, shell, hide=lambda P: P[..., 2] > -25)
    for sx in (-1, 1):
        CI.cbox(head, (sx * 4.7, -58.2, -36), (0.9, 1.9, 5.0), vox('#24303c', edge=0)); CI.cbox(head, (sx * 5.0, -58.2, -36.4), (0.8, 1.3, 3.6), light); link(head, [(sx * 4.6, -60.2, -41), (sx * 5.6, -60.2, -34), (sx * 5.2, -58.4, -28)], (1.2, 1.0), gold); pl(head, (sx * 5.0, -54.6, -31), (1.4, 5.4, 6.6), (0.1, 0, 0)); CI.cbox(head, (sx * 1.5, -54.4, -52.6), (0.9, 0.8, 1.0), vox('#2a303c', edge=0)); link(head, [(sx * 2.8, -53.0, -50), (sx * 3.6, -53.6, -41)], (0.7, 0.7), gold)
        for k, (x, y, z, L, up_, ot, wd) in enumerate(((2.2, -62.5, -31, 26, 1.0, 0.16, 5.4), (3.6, -61.5, -29.4, 22, 0.66, 0.42, 5.0), (4.6, -59, -28, 25, 0.36, 0.6, 5.4), (5.0, -56, -27.4, 17, 0.02, 0.7, 4.6), (4.6, -53, -28, 14, -0.36, 0.62, 4.0))):
            a = V(sx * x, y, z); d = unit(V(sx * ot, -up_, 0.95)); fc = unit(np.cross(d, V(0, 1, 0.2))); CI.seg(head, tuple(a - d), tuple(a + d * 5.4), 3.2, 2.4, frame, up=tuple(fc)); CI.seg(head, tuple(a + d * 3.4), tuple(a + d * 6.4), wd * 1.05, 2.6, gold, up=tuple(fc)); blade(head, a + d * 5.6, d, L - 5.6, wd, 1.4, light_(k), fc, -sx if k < 3 else sx)
        link(head, [(sx * 3.0, -61.4, -33), (sx * 5.0, -67.5, -29.6), (sx * 5.6, -74.5, -27.8)], (2.6, 1.6), gold, step=3); pl(head, (sx * 2.9, -61.6, -34), (3.2, 2.2, 10.5), (0.3, 0, -sx * 0.12)); pl(head, (sx * 5.2, -57.4, -27.6), (1.6, 6.6, 6.0), (-0.3, sx * 0.2, 0))
    shard(head, (0, -62.4, -33), (0, -76, -24), 2.8, light_(1), d=2.0); shard(head, (0, -61.4, -40), (0, -67, -35.6), 2.2, light_(0), d=2.0); CI.cbox(head, (0, -61.6, -39.4), (3.0, 1.6, 4.6), gold, rot=(0.24, 0, 0))
    jaw = r.bone('jaw', head, (0, -53, -33), rot=(0.06, 0, 0), anim='jaw'); carve(jaw, lambda P: path(P, [(0, -52.6, -33), (0, -51.0, -42), (0, -50.4, -48.6)], (2.8, 1.9, 1.5)), (-5, -56, -52), (5, -47, -29), 1.0, shell)
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, J, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', [V(sx * 6.4, -14, -17), V(sx * 8.4, -1.5, -13), V(sx * 8.2, 13, -18), V(sx * 8.2, 21.4, -17.5)], (4.4, 3.4, 2.5, 2.2)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', [V(sx * 6.4, -13, 20), V(sx * 8.6, -1.5, 13), V(sx * 8.2, 11.5, 23), V(sx * 8.2, 21.4, 19.5)], (5.4, 3.8, 2.5, 2.2))):
            up = r.bone(nm, body, tuple(J[0]), anim=an); round_link(up, J[:2], (w[0] * 1.5, w[1] * 1.6), frame, up=(0, 0, -1), step=4); low = r.bone(nm + '_low', up, tuple(J[1]), anim='knee'); round_link(low, J[1:3], (w[1] * 1.5, w[2] * 1.5), frame, up=(0, 0, -1), step=4); round_link(low, J[2:4], (w[2] * 1.5, w[3] * 1.7), frame, up=(0, 0, -1), step=4)
            for b_, A, B, ww in ((up, J[0], J[1], w[0]), (low, J[1], J[2], w[1]), (low, J[2], J[3], w[2])):
                d = unit(B - A); L = float(np.linalg.norm(B - A)); rx = math.atan2(d[2], d[1]); m = A + (B - A) * 0.5
                for off, sz in ((V(sx * ww * 0.86, 0, 0), (1.5, L * 0.74, ww * 1.7)), (V(0, 0, -ww * 0.86), (ww * 1.5, L * 0.7, 1.5)), (V(0, 0, ww * 0.86), (ww * 1.3, L * 0.6, 1.5))): pl(b_, tuple(m + off), sz, (rx, 0, 0))
                CI.cbox(b_, tuple(m + V(sx * (ww * 0.86 + 0.8), 0, 0)), (0.7, L * 0.4, 1.6), light if ww > 3 else gold, rot=(rx, 0, 0))
            for q, ww in ((J[1], w[1]), (J[2], w[2])): CI.cbox(low, tuple(q), (ww * 2.0, ww * 1.5, ww * 2.0), gold, rot=(0.5, 0, 0)); CI.cbox(low, tuple(q + V(sx * ww * 0.95, 0, 0)), (0.8, 2.0, 2.0), light, rot=(0.785, 0, 0)); shard(low, q + V(0, 0, ww), q + V(0, -4.4, ww + 5.0), 1.8, light_(1), d=2.4)
            F = J[3]; CI.rbox(low, tuple(F + V(-3.2, -2.4, -4.6)), tuple(F + V(3.2, 2.0, 2.4)), plate, bevel=0.8)
            for k in range(3): x = F[0] + (k - 1) * 2.4; link(low, [(x, 22.0, F[2] - 4.0), (x, 21.6, F[2] - 6.4), (x, 23.8, F[2] - 9.6)], (2.0, 0.8), crys('#c8faff', '#5fe0ff', '#38b0f4', lit=0.3))
    # wings: an armoured arm, a hand of gold, long blades of light fanned from it
    for sx in (-1, 1):
        o, f, up_ = V(sx * 6.6, -23, -12), unit(V(sx * 0.62, 0, 0.78)), V(0, -1, 0); P = lambda a, b: o + f * a + up_ * b; nrm = unit(np.cross(f, up_)); w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, tuple(o), anim='sway', ax=2, amp=0.2, speed=0.07)
        E_, H = P(7, 16), P(18, 34); round_link(w, [o, E_, H], (4.6, 3.4), frame, step=4)
        for A, B, ww in ((o, E_, 5.4), (E_, H, 4.8)): m = (A + B) / 2; d = unit(B - A); CI.seg(w, tuple(m - d * 8.4 + up_ * 2.6), tuple(m + d * 7.4 + up_ * 2.6), ww * 0.9, 5.6, plate, up=tuple(nrm)); CI.seg(w, tuple(m - d * 5 - nrm * 2.4), tuple(m + d * 5 - nrm * 2.4), ww * 0.8, 1.4, shell, up=tuple(nrm)); CI.seg(w, tuple(m - d * 5 + nrm * 2.4), tuple(m + d * 5 + nrm * 2.4), ww * 0.8, 1.4, shell, up=tuple(nrm)); CI.seg(w, tuple(m - d * 3 - nrm * 3.2), tuple(m + d * 3 - nrm * 3.2), 1.6, 0.6, light, up=tuple(nrm)); CI.seg(w, tuple(m - d * 3 + nrm * 3.2), tuple(m + d * 3 + nrm * 3.2), 1.6, 0.6, light, up=tuple(nrm))
        for q, z in ((E_, 6.0), (H, 7.6)): CI.seg(w, tuple(q - up_ * z / 2), tuple(q + up_ * z / 2), z, 5.0, gold, up=tuple(nrm)); CI.seg(w, tuple(q - up_ * z * 0.3), tuple(q + up_ * z * 0.3), z * 0.6, 5.8, plate, up=tuple(nrm)); CI.seg(w, tuple(q - up_ * 1.3), tuple(q + up_ * 1.3), 2.6, 6.6, light, up=tuple(nrm))
        for k, (deg, L, wd, r0) in enumerate(((80, 42, 6.6, 6), (56, 62, 9.6, 15), (33, 42, 6.8, 8), (10, 66, 10.6, 17), (-17, 44, 7.4, 9), (-41, 54, 9.6, 15), (-67, 34, 7.0, 7))):
            a = math.radians(deg); d = unit(f * math.cos(a) + up_ * math.sin(a)); q0 = H + d * 2.5; side = 1 if sx > 0 else -1
            CI.seg(w, tuple(q0), tuple(q0 + d * r0), wd * 0.56, 2.8, frame, up=tuple(nrm)); CI.seg(w, tuple(q0 + d * (r0 - 2.6)), tuple(q0 + d * (r0 + 1.6)), wd * 0.96, 3.4, gold, up=tuple(nrm)); r0 > 10 and CI.seg(w, tuple(q0 + d * (r0 - 8)), tuple(q0 + d * (r0 - 4.6)), wd * 0.26, 3.3, light, up=tuple(nrm)); r0 > 10 and [CI.seg(w, tuple(q0 + d * (r0 - 9) + unit(np.cross(d, nrm)) * e * wd * 0.42), tuple(q0 + d * (r0 + 5) + unit(np.cross(d, nrm)) * e * wd * 0.46), 1.4, 2.6, gold, up=tuple(nrm)) for e in (-1, 1)]
            blade(w, q0 + d * (r0 + 1), d, L - r0, wd, 1.5, light_(k), nrm, side); a2 = a - 0.09; d2 = unit(f * math.cos(a2) + up_ * math.sin(a2)); r0 > 10 and blade(w, q0 + d2 * r0 + nrm * 0.5, d2, (L - r0) * 0.62, wd * 0.72, 1.3, light_(k + 1), nrm, side)
        for k, (t, deg, L) in enumerate(((0.7, -70, 27), (0.36, -78, 22), (0.05, -86, 16))):
            a = math.radians(deg); d = unit(f * math.cos(a) + up_ * math.sin(a)); q0 = E_ + (H - E_) * t; CI.seg(w, tuple(q0 + d * 1), tuple(q0 + d * 7), 4.4, 2.8, frame, up=tuple(nrm)); CI.seg(w, tuple(q0 + d * 5.6), tuple(q0 + d * 8.4), 6.4, 3.2, gold, up=tuple(nrm)); blade(w, q0 + d * 7.8, d, L - 7.8, 5.8, 1.4, light_(k + 1), nrm, 1 if sx > 0 else -1)
        for k in range(4): q = H + f * (16 + k * 9) + up_ * (30 - k * 15); CI.cbox(w, tuple(q), (2.0, 2.0, 2.0), light_(k), rot=(0.6, 0.4 * k, 0.6))
    p, b, n = V(0, -14, 27), body, 14
    for i in range(n):
        t = i / n; ww = 5.0 * (1 - t) + 1.9; q = p + V(0, 2.4 - i * 0.46 if i < 9 else -1.2 - (i - 9) * 0.4, 5.8); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.08, speed=0.05); round_link(b, [p, q], (ww * 1.3, ww * 1.2), frame, step=6); m = (p + q) / 2
        pl(b, tuple(m + V(0, -ww * 0.66, 0)), (ww * 1.3, 1.3, 5.4), (-math.atan2(q[1] - p[1], 5.8) + 0.16, 0, 0)); [pl(b, tuple(m + V(sx * ww * 0.68, 0, 0)), (1.2, ww * 1.1, 5.2), (0, sx * 0.14, 0), plate if ww > 3 else shell) for sx in (-1, 1)]
        if i % 2 == 0: shard(b, m + V(0, -ww * 0.7, 0), m + V(0, -ww * 0.7 - 5.4, 5.6), 1.6, light_(i), d=2.8)
        p = q
    for k, (dx, dy, L, wd) in enumerate(((0, -10, 27, 5.4), (8, -3, 24, 5.0), (-8, -3, 24, 5.0), (4.6, 5, 19, 4.4), (-4.6, 5, 19, 4.4))): d = unit(V(dx, dy, 20)); fc = unit(np.cross(d, V(1, 0, 0) if dx == 0 else V(0, 1, 0))); CI.seg(b, tuple(p - d), tuple(p + d * 5), 3.0, 2.6, frame, up=tuple(fc)); CI.seg(b, tuple(p + d * 3.6), tuple(p + d * 6.2), wd * 1.05, 2.8, gold, up=tuple(fc)); blade(b, p + d * 5.4, d, L - 5.4, wd, 1.4, light_(k), fc)
    r.height = 24.0 + 63.0
    return r


# ================================================================================================================ Kurma
@recipe
def kurma():
    r = rig('kurma', td=1); rng = np.random.default_rng(16)
    claw = vox('#cfc4ae', grad=[(0, '#b3a68f'), (0.6, '#d6ccb8'), (1, '#efe9da')], amp=0.14); stone = vox('#9a958a', amp=0.18, sc=4, mix=[('#b9b4a6', 0.35, 3.4), ('#6f6b62', 0.32, 2.6)], moss='#5f8a2e', mossy=0.5, seed=2)
    horn = vox('#c9c0ac', amp=0.14, sc=3, mix=[('#e4dcc8', 0.42, 2.8), ('#9a927f', 0.3, 2.4)], vein='#4fe8c8', vw=0.016, vs=6, vt=0.52, seed=3)
    vine = vox('#5d8f2c', grad=[(0, '#4a7425'), (1, '#86b83c')], amp=0.2, cut='ragged'); water = vox('#5ab0ee', grad=[(0, '#bfe6ff'), (0.3, '#4e9fe6'), (1, '#9ed4fb')], amp=0.24, sc=1.6, cut='ragged', lit=0.12)
    thread = [vox('#6f9f2e', amp=0.2, mix=[('#8dbb42', 0.4, 1.6), ('#4d7a24', 0.3, 1.6)], seed=q) for q in range(2)]
    leafs = [vox('#2f5a34', amp=0.22, mix=[('#417545', 0.35, 2.0), ('#1f4028', 0.3, 2.0)], seed=k) for k in range(2)]; bark = vox('#6a4a30', amp=0.18)
    def hide(P, face, wn):                                       # mossy scales over stone, sand below and in front, the ley lines' light in it
        up = -P[..., 1]; m = vnoise(P, 6, 3); s = blend(tile(P, '#5a6248'), '#7f7a5c', (vnoise(P, 4, 9) - 0.42) * 5); s = blend(s, '#3e4a34', (vnoise(P, 3, 12) - 0.6) * 6)
        s = blend(s, '#6b9434', (m * 0.7 + wn * 0.3 - (0.5 if face == 'top' else 0.62)) * 8); lay = np.floor(P[..., 1] / 3.0); br = np.mod(P[..., 0] + P[..., 2] + 1.5 * np.mod(lay, 2) * 2, 5.0)
        s = s * np.where((np.mod(P[..., 1], 3.0) >= 2.0) | (br < 1.0), 0.8, 1.04)[..., None]; on = cracks(P, 7.0, 0.024, 5, 0.5)
        return blend(s, '#4ff0cc', on * 1.0), on * 0.75
    skin = field(hide, '#5f6a4a', amp=0.2)
    def under(P, face, wn): return blend(tile(P, '#c9b48e'), '#a8906a', np.where(np.mod(P[..., 2] + 0.35 * P[..., 1], 5.0) < 1.0, 0.8, 0) + (vnoise(P, 3, 4) - 0.6) * 2)
    sand = field(under, '#c9b48e', amp=0.14)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -4, 8), anim='breath')
    hull = lambda P: su(el(P, (0, -1.5, 8), (27, 17.5, 41)), cap(P, (0, -3, -20), (0, -8, -38), 17, 12.5), 7)
    carve(body, hull, (-29, -22, -52), (29, 18, 51), 2.25, [skin, sand], mats=lambda P: ((P[..., 1] > 0 + 0.05 * (P[..., 2] + 20)) & (np.abs(P[..., 0]) < 23) | (P[..., 2] < -30) & (P[..., 1] > -8) & (np.abs(P[..., 0]) < 9)), hide=lambda P: (P[..., 1] < -13) & (P[..., 2] > -26))
    # the rim of the shell: great cut stones, moss over them, vines from them
    n = 24
    for k in range(n):
        a = 2 * math.pi * k / n; x, z = math.sin(a) * 30.5, 8 - math.cos(a) * 45.0; yaw = math.atan2(math.sin(a) * 45.0, math.cos(a) * 30.5); L = 2 * math.pi * 38 / n * 1.02; h = 9.6 + (k % 3) * 1.4
        CI.cbox(body, (x, -10.4 - 1.2 * (k % 2) + 3.0 * math.cos(a), z), (L * 0.97, h, 9.0), stone, rot=(0.46, -yaw, 0.05 * (k % 3 - 1))); CI.cbox(body, (x * 0.93, -14.6 + 3.0 * math.cos(a), 8 + (z - 8) * 0.93), (L * 0.9, 3.6, 6.0), stone, rot=(0.2, -yaw, 0))
        for j in range(5):                                        # moss hanging in threads
            q = a + (j - 2) * 0.046; LL = 5.0 + (k * 7 + j * 5) % 11; CI.cbox(body, (math.sin(q) * (31.4 + j % 2), -6.4 + LL / 2 + 3.0 * math.cos(a), 8 - math.cos(q) * (46.2 + j % 2)), (1.3, LL, 1.1), thread[(k + j) % 2], rot=(0, -yaw, 0))
    # the land on its back, as the world itself is made: hills, a snow peak and its shoulders, a tarn that spills over the rim
    peaks = ((0, -2, 50, 31.0), (-12, -17, 33, 16.0), (11, -18, 30, 15.0), (-6, 14, 32, 17.0), (9, 9, 34, 15.0), (3, 33, 17, 11.0))
    def land(x, z):
        P = np.stack([x, np.zeros_like(x), z], -1).astype(np.float32); h = 3 + 13 * np.clip(1.05 - np.sqrt((x / 27) ** 2 + ((z - 4) / 38) ** 2), 0, 1) + 5 * vnoise(P, 9, 71); h = np.floor(h / 4) * 4 + 1.5 * (vnoise(P, 3, 72) > 0.55)        # terraces
        for px, pz, ph, pr in peaks: d = np.hypot(x - px, z - pz) / pr; h = np.maximum(h, ph * np.clip(1 - d, 0, 1) ** 1.12 * (0.78 + 0.44 * vnoise(P, 3.2, 73)))
        tarn = np.hypot((np.abs(x) - 14.5) / 8.4, (z - 24) / 9.0); h = np.where(tarn < 1, 7.0, np.where(tarn < 1.35, np.maximum(np.minimum(h, 10), 8.6), h)); e = np.sqrt((x / 28.5) ** 2 + ((z - 8) / 43.0) ** 2)
        return np.where(e < 1, h * np.clip((1.06 - e) * 5, 0.25, 1), -9)
    def ground(P, face, wn):
        h = -13 - P[..., 1]; hi = np.array(land(P[..., 0], P[..., 2])); rock = blend(tile(P, '#8b8a86'), '#b4b2ac', (vnoise(P, 3.0, 21) - 0.45) * 5); rock = blend(rock, '#605e5c', (vnoise(P, 2.4, 22) - 0.62) * 6)
        g = blend(tile(P, '#5f9a35'), '#83b548', (vnoise(P, 4, 23) - 0.5) * 5); g = blend(g, '#447a2c', (vnoise(P, 3, 24) - 0.62) * 6); dirt = blend(tile(P, '#80603c'), '#96734a', (wn - 0.5) * 2)
        steep = np.clip((h - 13 + 4 * (wn - .5) + 5 * (vnoise(P, 4, 26) - .5)) / 3, 0, 1); c = blend(g if face == 'top' else blend(dirt, g, (h > hi - 2.4 + (wn - 0.5)) * 1.0), rock, steep)
        return blend(c, '#f2f5fa', np.clip((h - (25 if face == 'top' else 31) + 6 * (vnoise(P, 3, 25) - 0.5) * 2) / 2.5, 0, 1))
    carve(body, lambda P: np.where((-13 - P[..., 1]) < land(P[..., 0], P[..., 2]), -1.0, 1.0), (-30, -65, -36), (30, -13, 52), 2.0, field(ground, '#6a9a3a', amp=0.18), hide=lambda P: P[..., 1] > -14)
    [CI.box(body, (sx * 14.5 - 8.2, -20.4, 15.4), (sx * 14.5 + 8.2, -20.0, 32.6), vox('#4aa3e8', amp=0.2, sc=2, mix=[('#8fd0ff', 0.35, 1.8)], lit=0.12)) for sx in (-1, 1)]
    for sx in (-1, 1):                                              # the tarns spill over the rim on both sides, and the snow feeds them
        for z, w, y1 in ((24, 6.0, 15), (15.0, 3.4, 8), (33.4, 3.0, 5)): CI.box(body, (sx * 22, -20.6, z - w / 2), (sx * 33.6, -19.4, z + w / 2), water); CI.box(body, (sx * 33.0, -20, z - w / 2), (sx * 34.6, y1, z + w / 2), water)
        pts = [(sx * (4 + 10 * t), 6 + 12.5 * t) for t in np.linspace(0, 1, 9)]; hs = [float(land(np.array([x]), np.array([z]))[0]) for x, z in pts]     # a stream from the snow down the steps to the tarn
        for i in range(8): (x0, z0), (x1, z1) = pts[i], pts[i + 1]; h0 = max(hs[i], hs[i + 1]); CI.box(body, (min(x0, x1) - 1.9, -13.6 - h0, z0 - 1.0), (max(x0, x1) + 1.9, -13.0 - h0, z1 + 0.4), water); CI.box(body, (min(x0, x1) - 1.9, -13.6 - h0, z1 - 0.2), (max(x0, x1) + 1.9, -13.0 - min(hs[i], hs[i + 1]), z1 + 0.8), water)
    for k in range(700):
        x, z = rng.uniform(-26, 26), rng.uniform(-31, 48); h = float(land(np.array([x]), np.array([z]))[0])
        if 2.0 < h < 19 and math.hypot((abs(x) - 14.5) / 11, (z - 24) / 12) > 1 and (abs(x) > 13 or z < -20 or z > 34): pine(body, x, -13 - h + 0.6, z, rng.uniform(0.95, 1.5), leafs[k % 2], bark)
        if k > 88: break
    # the neck and the head: a tortoise's bill, a dragon's brow, four horns, a beard of moss
    neck = r.bone('neck', body, (0, -8, -34), anim='sway', ax=1, amp=0.03, speed=0.04)
    carve(neck, lambda P: path(P, [(0, -6, -30), (0, -10, -44), (0, -15, -54)], (13, 10.5, 10)), (-16, -28, -58), (16, 10, -28), 2.0, [skin, sand], mats=lambda P: (P[..., 1] > -7 + 0.42 * (P[..., 2] + 40) * -1 * -0.6) & (np.abs(P[..., 0]) < 8))
    for k in range(3): shard(neck, (0, -19 - k * 3.2, -38 - k * 5), (0, -26 - k * 3.0, -33 - k * 4.4), 3.0, claw)
    head = r.bone('head', neck, (0, -16, -54), anim='head')
    def skull(P):
        Q = mirror(P); d = su(el(P, (0, -19, -60), (12, 9.5, 11)), bx(P, (-8, -21, -80), (8, -13.4, -62), 3.0), 4); d = su(d, bx(P, (-6, -21.4, -84), (6, -14, -76), 2.0), 2.0)
        d = su(d, cap(Q, (5, -25.4, -70), (11.5, -26, -60), 2.6, 3.4), 1.5); d = su(d, el(Q, (10.4, -15, -58), (4.0, 5.0, 6.5)), 2.0); d = su(d, el(P, (0, -21.8, -80), (3.4, 1.8, 3)), 1.5)
        return np.maximum(d, -el(Q, (11.0, -21.4, -66.4), (2.4, 2.2, 3.0)))
    carve(head, skull, (-18, -34, -88), (18, -6, -46), 1.5, [skin, sand], mats=lambda P: (P[..., 1] > -18.4 + 0.1 * (P[..., 2] + 80)) & (P[..., 2] < -60))
    for sx in (-1, 1):
        CI.cbox(head, (sx * 10.2, -21.2, -66.4), (1.0, 3.4, 4.2), vox('#ffb02e', grad=[(0, '#d97a12'), (1, '#ffd35a')], lit=0.3, edge=0)); CI.cbox(head, (sx * 10.6, -21.2, -66.8), (0.8, 3.4, 1.2), vox('#1c1208', edge=0)); CI.box(head, (sx * 3.0 - 0.9, -20.6, -84.6), (sx * 3.0 + 0.9, -19.4, -84.0), vox('#2a241c', edge=0))
        HT = ([V(sx * 7, -26, -58), V(sx * 10, -34, -53), V(sx * 13, -43, -50), V(sx * 13.6, -51, -52)], [V(sx * 11, -22, -56), V(sx * 18, -26.6, -50), V(sx * 25, -32, -46), V(sx * 30, -39, -47)], [V(sx * 9.6, -25, -62), V(sx * 14.6, -30, -60), V(sx * 18.6, -36.4, -60)])
        carve(head, lambda P: np.minimum(np.minimum(path(P, HT[0], (4.4, 3.7, 2.9, 1.7), k=1), path(P, HT[1], (3.8, 3.3, 2.6, 1.5), k=1)), path(P, HT[2], (2.8, 2.3, 1.3), k=1)), (min(sx * 2, sx * 33), -55, -68), (max(sx * 2, sx * 33), -16, -40), 2.0, horn)
        link(head, [(sx * 11, -15, -56), (sx * 15.5, -14.5, -51), (sx * 18, -16.4, -46.6)], (3.4, 1.4), claw, step=3); shard(head, (sx * 5, -25.4, -72), (sx * 6.4, -30.4, -69.4), 2.4, claw)
        for k in range(5): CI.box(head, (sx * (3 + k * 2.0) - 1.3, -10.8 - (k > 2) * 0.8, -75 + k * 4.4), (sx * (3 + k * 2.0) + 1.3, -2.4 - (k % 3) * 1.8, -75 + k * 4.4), vine, rot=(0, sx * 0.5, 0))
    CI.box(head, (-6.0, -14.0, -83.6), (6.0, -13.2, -62), vox('#6a4a34', edge=0))
    jaw = r.bone('jaw', head, (0, -12.5, -60), rot=(0.05, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-7, -13.6, -81), (7, -8.4, -60), 2.0), el(P, (0, -9, -61), (9, 4.4, 8)), 2.0), (-12, -14, -84), (12, -2, -50), 1.5, sand)
    # legs like the feet of hills
    for sx in (-1, 1):
        for fr, nm, an in ((1, 'leg_f', ('leg_r', 'leg_l')), (0, 'leg_b', ('leg_l', 'leg_r'))):
            z = -20 if fr else 34; nm += 'r' if sx < 0 else 'l'; up = r.bone(nm, body, (sx * 21, -4, z), anim=an[sx > 0])
            carve(up, lambda P: cap(P, (sx * 21, -4, z), (sx * 27, 9, z - 2), 12.6, 10.8), (sx * 24 - 17, -18, z - 17), (sx * 24 + 17, 20, z + 15), 2.0, skin)
            low = r.bone(nm + '_low', up, (sx * 27, 8, z - 2), anim='knee'); carve(low, lambda P: np.maximum(su(cap(P, (sx * 27, 8, z - 2), (sx * 28, 20, z - 4), 10.6, 10.4), el(P, (sx * 28, 23, z - 6), (11, 6, 11)), 2), P[..., 1] - 24), (sx * 28 - 14, -4, z - 20), (sx * 28 + 14, 24, z + 12), 2.0, skin)
            [link(low, [(sx * 28 + e * 7.2, 14.6, z - 12.0), (sx * 28 + e * 7.6, 17.0, z - 17.0), (sx * 28 + e * 7.8, 23.4, z - 20.4)], (5.8, 4.0), claw, step=2.6) for e in (-1, 0, 1)]; link(low, [(sx * 37.5, 15.6, z - 2), (sx * 41.0, 18.0, z - 3), (sx * 43.0, 23.4, z - 4)], (4.8, 3.2), claw, step=2.6)
            for j in range(4): a = (j - 1.5) * 0.7; CI.box(up, (sx * 38 - 1.2, 2 + j % 2, z - 4 + j * 3), (sx * 38 + 1.2, 11 + (j * 5) % 4, z - 4 + j * 3), vine, rot=(0, 1.2, 0))
    p, b = V(0, -6, 44), body
    for i in range(8):
        w = 14.4 - i * 1.5; q = p + V(0, 2.2 if i < 5 else 0.2, 7.6); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.07, speed=0.045)
        carve(b, lambda P: cap(P, p, q, w * 0.86, (w - 1.45) * 0.86, ('y', 0.84)), tuple(np.minimum(p, q) - w), tuple(np.maximum(p, q) + w), 2.0 if i < 5 else 1.5, skin, hide=lambda P: (P[..., 2] > q[2] + 1.0) & (np.hypot(P[..., 0], P[..., 1] - q[1]) < w * 0.5))
        for sx in (-1, 0, 1): m = (p + q) / 2; t = m + V(sx * w * 0.62, -w * (0.62 if sx == 0 else 0.36), 0); shard(b, t, t + V(sx * w * 0.4, -w * 0.46, 3.0), max(1.6, w * 0.3), stone if sx == 0 else claw)
        p = q
    r.height = 69.0
    return r


# ============================================================================================================ Yggdrasil
@recipe
def yggdrasil():
    r = rig('yggdrasil', td=1); rng = np.random.default_rng(29)
    def bark_c(P, face, wn):
        s = blend(tile(P, '#8d7658'), '#b39a74', (vnoise(P * np.array([1, 0.25, 1], np.float32), 2.6, 91) - 0.44) * 6); s = blend(s, '#5f4a34', (vnoise(P * np.array([1, 0.2, 1], np.float32), 2.0, 92) - 0.58) * 7); s = blend(s, '#cfc2a8', (wn > 0.95) * 0.7); s = blend(s, '#6f9a3c', (face == 'top') * 0.8 + (vnoise(P, 5, 93) - 0.66) * 5)
        on = cracks(P * np.array([1, 0.6, 1], np.float32), 7.0, 0.018, 94, 0.52); g = np.where((vnoise(P, 14, 95) > 0.5)[..., None], C('#ffd870'), C('#7af0b0')); return s * (1 - on[..., None]) + g * on[..., None], on * 0.55
    bark = field(bark_c, '#8d7658', amp=0.18)
    def leaf_c(P, face, wn):
        s = blend(tile(P, '#4f8f3c'), '#7ab552', (vnoise(P, 5, 96) - 0.44) * 5); s = blend(s, '#2f6a32', (vnoise(P, 3.4, 97) - 0.56) * 7); s = blend(s, '#a8d46a', (face == 'top') * 0.35 + (wn > 0.94) * 0.7); s = blend(s, '#fffaf0', (wn > 0.982) * 1.0); return blend(s, '#ffe48a', (wn < 0.008) * 1.0)
    leaf = field(leaf_c, '#4f8f3c', amp=0.2)
    def isle_c(P, face, wn): rock = blend(tile(P, '#857c70'), '#aba294', (vnoise(P, 3, 98) - 0.45) * 5); rock = blend(rock, '#5c544c', (vnoise(P, 2.4, 99) - 0.6) * 6); g = blend(tile(P, '#5fa044'), '#86c25a', (vnoise(P, 3, 100) - 0.5) * 5); return g if face == 'top' else blend(rock, '#6a9a42', (np.mod(P[..., 1] * 0 + wn, 1) > 0.84) * 0.7)
    isle = field(isle_c, '#857c70', amp=0.18); water = vox('#7cc4f2', grad=[(0, '#d8f2ff'), (0.3, '#74bff0'), (1, '#b8e4fb')], amp=0.22, sc=1.5, cut='ragged', lit=0.12); vine = vox('#5f9a3c', grad=[(0, '#3f7430'), (0.7, '#74b04a'), (1, '#c8e89a')], amp=0.22, cut='ragged'); thread = [vox('#5f9a3c', amp=0.24, mix=[('#8cc255', 0.4, 1.5), ('#3a7030', 0.35, 1.5), ('#fff6dc', 0.08, 1.2)], seed=q) for q in range(2)]; gold = vox('#d0a850', amp=0.18, mix=[('#f0d88c', 0.35, 1.8)]); cloud = vox('#f2f6fa', amp=0.06, sc=3, edge=0.3)
    root = r.bone('root', None, (0, 24, 0), anim='root'); trunk = r.bone('body', root, (0, 10, 0), anim='sway', ax=2, amp=0.008, speed=0.02)
    # the isle it stands on, falls over its edge; the trunk and the roots that hold it
    carve(trunk, lambda P: np.where(P[..., 1] < 20, 9.0, np.hypot(P[..., 0], P[..., 2]) - (27 + 3 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 5) - np.clip(P[..., 1] - 23, 0, 99) * 1.5) - 3 * (vnoise(P, 5, 101) - 0.5) * 2), (-33, 20, -33), (33, 43, 33), 3.0, isle)
    RT = [(k * 2 * math.pi / 10 + 0.31, 21 + (k * 5) % 8) for k in range(10)]
    def tree(P):
        d = path(P, [(0, 22, 0), (0, 10, 0), (0.8, -8, 0), (0, -26, 0), (0, -44, 0)], (17.0, 11.4, 9.0, 9.6, 6.0), k=5)
        for a, L in RT: d = su(d, path(P, [(math.cos(a) * 5, 9, math.sin(a) * 5), (math.cos(a) * L * 0.62, 17, math.sin(a) * L * 0.62), (math.cos(a) * L, 20.6, math.sin(a) * L), (math.cos(a) * L * 1.22, 25, math.sin(a) * L * 1.22)], (5.4, 4.0, 2.8, 1.6)), 3.5)
        return d + 1.3 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 7 + P[..., 1] * 0.22)
    carve(trunk, lambda P: np.maximum(tree(P), -np.maximum(np.abs(P[..., 0]) - 2.4, np.maximum(-P[..., 2] * -1 + 0, 11.5 - P[..., 1]) if False else np.maximum(P[..., 2] + 9, 12.5 - P[..., 1]))), (-36, -48, -36), (36, 27, 36), 2.0, bark)
    CI.box(trunk, (-2.6, 12.4, -10.6), (2.6, 21, -9.6), vox('#ffe9a0', amp=0.2, lit=0.5, edge=0)); [CI.box(trunk, (-3.0 - k * 0.7, 17.0 + k * 1.1, -19.0 - k * 1.9), (3.0 + k * 0.7, 23, -16.8 - k * 1.9), vox('#b8ac98', amp=0.16)) for k in range(5)]
    for a, w, L in ((0.5, 5.4, 26), (2.0, 4.6, 22), (3.3, 5.4, 25), (4.35, 4.0, 24), (5.05, 6.0, 28), (5.8, 3.4, 20)): x, z = math.cos(a) * 30.4, math.sin(a) * 30.4; CI.box(trunk, (x - w / 2, 21.6, z - 0.7), (x + w / 2, 21.6 + L, z + 0.7), water, rot=(0, math.pi / 2 - a, 0), pivot=(x, 0, z))
    crown = r.bone('crown', trunk, (0, -18, 0), anim='sway', ax=2, amp=0.012, speed=0.025)
    # boughs, each to its own cloud of leaves; nine worlds hang between them
    BG = [(k * 2 * math.pi / 9 + 0.18, 36 + (k * 2) % 5, -20 - (k * 5 % 3) * 5.0) for k in range(9)] + [(k * 2 * math.pi / 6 + 0.52, 27, -46 - (k % 2) * 4) for k in range(6)] + [(k * 2 * math.pi / 3 + 0.52, 12, -64) for k in range(3)]
    def boughs(P):
        d = None
        for a, R_, y in BG: e = path(P, [(0, min(-8, y + 16), 0), (math.cos(a) * R_ * 0.45, y + 8, math.sin(a) * R_ * 0.45), (math.cos(a) * R_ * 0.94, y + 1.6, math.sin(a) * R_ * 0.94)], (5.4, 3.6, 2.0)); d = e if d is None else su(d, e, 2)
        return d
    carve(crown, boughs, (-42, -68, -42), (42, -2, 42), 2.5, bark)
    for k, (a, R_, y) in enumerate(BG + [(0, 0, -77)]):
        c = V(math.cos(a) * R_, y, math.sin(a) * R_); q = (14.6, 6.8, 14.6) if k < 9 else (14.0, 7.2, 14.0) if k < 15 else (12.4, 7.0, 12.4) if k < 18 else (13.6, 8.0, 13.6)
        carve(crown, lambda P: np.minimum(el(P, tuple(c), q), el(P, tuple(c + V(2.0, -4.0, 1.0)), (q[0] * 0.66, q[1] * 0.8, q[2] * 0.66))) + 3.4 * (vnoise(P, 4.0, 110 + k) - 0.5) + 2.0 * np.maximum(0, P[..., 1] - c[1] - 1) * 0.3, tuple(c - V(20, 17, 20)), tuple(c + V(20, 11, 20)), 3.0, leaf)
        for j in range(10 if k < 9 else 5):                         # threads of leaf hanging from every cloud
            b = rng.uniform(0, 2 * math.pi); e = rng.uniform(0.5, 0.92); x, z = c[0] + math.cos(b) * q[0] * e, c[2] + math.sin(b) * q[2] * e; L = rng.uniform(6, 19 if k < 9 else 11); CI.cbox(crown, (x, c[1] + 2 + L / 2, z), (1.4, L, 1.2), thread[j % 2], rot=(0, b, 0))
    WC = [('#ffd75e', '#fff3b8', '#c98a1e'), ('#4fb4f2', '#c8f0ff', '#2a6ac0'), ('#e07ad8', '#ffd0f4', '#9a3aa8'), ('#58c878', '#d8ffc8', '#2a8a4a'), ('#a9d8f8', '#ffffff', '#6a9ad0'), ('#8a7af0', '#d8d0ff', '#4a3ab0'), ('#ff9a5a', '#ffe0b0', '#c8502a'), ('#f0ece0', '#ffffff', '#b8b09a'), ('#ff7a8a', '#ffd0d0', '#b83a50')]
    spots = [(0, -67, -17), (-20, -56, -24), (20, -56, -24), (0, -36, -33), (-37, -36, -28), (37, -36, -28), (-19, -17, -37), (19, -17, -37), (0, -50, 31)]
    for k, ((x, y, z), (c0, c1, c2)) in enumerate(zip(spots, WC)):
        b = r.bone('world%d' % (k + 1), crown, (x, y, z), anim='pulse', amp=0.05, speed=0.05, phase=k); R_ = 7.6 if k == 0 else 6.2
        def world(P, face, wn, c0=c0, c1=c1, c2=c2, k=k): s = blend(tile(P, c0), c1, (vnoise(P, 2.6, 130 + k) - 0.5) * 8); s = blend(s, c2, (vnoise(P, 2.2, 150 + k) - 0.6) * 9); return s, np.full(P.shape[:-1], 0.3)
        carve(b, lambda P: el(P, (x, y, z), (R_, R_, R_)), (x - R_ - 1, y - R_ - 1, z - R_ - 1), (x + R_ + 1, y + R_ + 1, z + R_ + 1), 1.4, field(world, c0, amp=0.12))
        for h in range(3):
            for j in range(12): t = j * math.pi / 6; d = V(math.cos(t), math.sin(t), 0); A = R3(0, h * math.pi / 3, 0) if h < 3 else np.eye(3); d1 = V(math.cos(t + math.pi / 6), math.sin(t + math.pi / 6), 0); q0, q1 = V(x, y, z) + A @ d * (R_ + 0.7), V(x, y, z) + A @ d1 * (R_ + 0.7); CI.seg(b, tuple(q0), tuple(q1), 0.9, 0.9, gold, ext=0.2, skip=('top', 'bottom'))
        CI.cbox(b, (x, y - R_ - 1.4, z), (2.0, 1.6, 2.0), gold, rot=(0, 0.785, 0)); link(b, [(x, y - R_ - 1.6, z), (x * 0.96, y - R_ - 6, z * 0.96)], 0.6, gold)
    # little isles and clouds about the trunk, turning slowly
    o = r.bone('orbit', root, (0, 10, 0), anim='spin', speed=0.004, cast=0.0)
    for k in range(8):
        a = k * math.pi / 4 + 0.2; R_ = 43 + (k % 2) * 4; c = V(math.cos(a) * R_, 12 + (k * 7) % 17, math.sin(a) * R_); w = 5.4 - (k % 3) * 0.8
        carve(o, lambda P: np.where(P[..., 1] < c[1], 9.0, np.hypot(P[..., 0] - c[0], P[..., 2] - c[2]) - (w - (P[..., 1] - c[1] - 1) * 0.62) - 1.4 * (vnoise(P, 3, 120 + k) - 0.5) * 2), tuple(c - V(8, 0, 8)), tuple(c + V(8, 11, 8)), 1.5, isle); carve(o, lambda P: el(P, tuple(c + V(0, -4.6, 0)), (4.4, 3.0, 4.4)) + 2.0 * (vnoise(P, 2.4, 140 + k) - 0.5), tuple(c - V(6, 9, 6)), tuple(c + V(6, 0, 6)), 1.5, leaf); link(o, [c + V(0, 1, 0), c + V(0, -4, 0)], 1.5, bark); CI.box(o, (c[0] - 1.4, c[1] + 1, c[2] - w), (c[0] + 1.4, c[1] + 12, c[2] - w), water)
    for k in range(7):
        a = k * 0.9 + 0.8; R_ = 22 + (k * 5) % 13; y = -4 + (k * 5) % 11
        for j in range(4): CI.cbox(o, (math.cos(a) * R_ + (j - 1.5) * 3.0, y + (j % 2) * 1.2, math.sin(a) * R_ + (j % 2) * 1.6), (5.6 - abs(j - 1.5), 1.6, 4.2 - (j % 2)), cloud)
    r.height = 24.0 + 84.0
    return r


# ================================================================================================================ Enkou

def dart(bone, a, d, L, w, mat, face=(0, 0, -1), thick=0.0):
    """A fin's ray: broad, cut to a long point; dark at the root, light along the end."""
    blade(bone, a, d, L, w, max(1.3, thick), mat, tuple(unit(V(*face))), 1 if int(abs(V(*a)[0] * 3 + V(*a)[2])) % 2 else -1)


def quill(bone, a, d, L, w, mat, face=(0, 0, -1), thick=0.0): bar(bone, a, d, L, w, max(1.2, thick), mat, face=tuple(unit(V(*face))))


def gemshard(bone, a, d, L, w, mat):
    """A crystal: a square prism turned on its edge, drawn in to a long point."""
    a, d = V(*a), unit(V(*d))
    for t0, t1, k in ((0, 0.52, 1.0), (0.51, 0.68, 0.8), (0.67, 0.82, 0.56), (0.81, 0.92, 0.32), (0.91, 1.0, 0.14)): CI.seg(bone, tuple(a + d * L * t0), tuple(a + d * L * t1), w * k, w * k, dict(mat, t0=t0, t1=t1), up=(0.7, 0, 0.7), ext=0)


@recipe
def enkou():
    r = rig('enkou', td=1)
    blade = vox('#2a3a66', grad=[(0, '#0c1120'), (0.5, '#16223f'), (0.76, '#2f62a8'), (0.9, '#7cc4f4'), (1, '#e2f7ff')], amp=0.1, gj=0.08); fang = vox('#dfe4ee', grad=[(0, '#9aa6bc'), (1, '#f6f9ff')], amp=0.1)
    finp = vox('#24376a', grad=[(0, '#0b101e'), (0.45, '#141f3a'), (0.7, '#2a5a9e'), (0.88, '#74bcf0'), (1, '#e6f8ff')], amp=0.1, gj=0.08)
    def hide(P, face, wn):
        s = blend(tile(P, '#171d30'), '#27324f', (vnoise(P, 4, 41) - 0.5) * 5); s = blend(s, '#0b0e19', (vnoise(P, 3, 42) - 0.52) * 7); s = blend(s, '#3a4a74', (wn > 0.96) * 0.6); lay = np.mod(P[..., 1] + 0.3 * P[..., 2], 3.0); s = s * np.where(lay < 1.0, 0.82, 1.04)[..., None]
        a = P[..., 1] - 3.5 + 0.06 * np.abs(P[..., 2] + 10); b = blend(tile(P, '#c8cedc'), '#98a2b8', (np.mod(P[..., 2], 5.0) < 1.2) * 0.8); w = np.clip((a + 3 * (vnoise(P, 4, 43) - 0.5)) / 1.6, 0, 1); u = np.abs(np.abs(P[..., 0]) - 7.5 - 3.0 * np.sin(P[..., 2] * 0.13)); on = ((np.abs(vnoise(P * np.array([1, 1, 0.42], np.float32), 8.0, 44) - 0.5) < 0.017) & (vnoise(P, 15, 45) > 0.44)) & (w < 0.4)       # long lines of light, nose to tail
        return blend(blend(s, b, w), '#8fe0ff', on * 1.0), on * 0.7
    skin = field(hide, '#1f2740', amp=0.2); root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.045); body = r.bone('body', root, (0, -2, 0), anim='sway', ax=1, amp=0.03, speed=0.05)
    pts = [(0, -4, -26), (0, -5, -8), (0, -4, 12), (0, -3, 30)]; carve(body, lambda P: path(P, pts, (13.5, 15.5, 13.0, 8.8), ('x', 0.92), 4), (-18, -24, -38), (18, 16, 40), 2.0, skin, hide=lambda P: (P[..., 2] < -34) | (P[..., 2] > 36))
    def fins(bone, z0, z1, n, y, H, w=3.4, lean=0.75):
        for k in range(n):
            t = k / max(1, n - 1); z = z0 + (z1 - z0) * t; h = H(t); b0 = V(0, y(z) + 2.5, z); d = unit(V(0, -1, lean)); link(bone, [b0, b0 + d * h * 0.55, b0 + d * h * 0.82 + V(0, 0, 0.8), b0 + d * h], (w * 0.62, 0.8), blade, d=(w * 1.9, 1.0), up=(0, 0, 1), step=3); q = b0 + d * h * 0.42; link(bone, [q, q + unit(V(0, -0.7, 1.2)) * h * 0.36], (w * 0.5, 0.7), blade, d=(w, 0.8), up=(0, 0, 1), step=3)
    fins(body, -24, 30, 9, lambda z: -18.5 + abs(z + 6) * 0.17, lambda t: 11 + 19 * math.exp(-((t - 0.42) / 0.17) ** 2) + 3 * math.sin(t * 9), 4.2)
    # the head: a long armoured wedge, a jaw that would hold a ship, eyes like lamps in deep water
    head = r.bone('head', body, (0, -4, -34), anim='head', amp=0.4)
    def skull(P):
        Q = mirror(P); d = su(el(P, (0, -7.5, -42), (13, 10.5, 14)), bx(P, (-8.5, -12.5, -76), (8.5, -3.4, -44), 3.0), 5); d = su(d, bx(P, (-5.6, -11.4, -84), (5.6, -4.2, -70), 2.4), 2.5); d = su(d, cap(Q, (5, -14.6, -66), (12, -15.4, -46), 2.0, 3.6), 1.5); return np.maximum(d, -el(Q, (12.4, -10.2, -52), (3.0, 2.0, 4.2)))
    def hd(P, face, wn): c, g = hide(P + np.array([0, 0, 0], np.float32), face, wn); return blend(c, '#3a1020', (face == 'bottom') * (P[..., 2] < -48) * 1.0), g * (face != 'bottom')
    carve(head, skull, (-18, -22, -88), (18, 6, -26), 2.0, field(hd, '#1f2740', amp=0.2), hide=lambda P: P[..., 2] > -29)
    for sx in (-1, 1):
        CI.cbox(head, (sx * 11.4, -10.2, -52), (1.0, 3.0, 6.4), vox('#7fd8ff', grad=[(0, '#4ab0f4'), (1, '#e4fbff')], lit=0.6, edge=0)); CI.cbox(head, (sx * 11.9, -10.2, -52.6), (0.6, 3.0, 1.6), vox('#eefcff', lit=0.7, edge=0))
        for k in range(9): z = -46 - k * 4.0; L = (5.4, 3.6, 6.4, 4.0, 6.8, 4.2, 6.6, 4.4, 7.4)[k]; x = sx * (8.4 - max(0, k - 5) * 0.9); shard(head, (x, -4.0, z), (x * 0.96, -4.0 + L, z - 0.8), 2.0, fang)
        for (x, y, z), L in (((6, -14, -46), 13), ((10, -11, -42), 11), ((12.4, -6, -40), 9)): a = V(sx * x, y, z); link(head, [a, a + V(sx * 2.4, -3, L * 0.55), a + V(sx * 3.0, -5.6, L)], (4.2, 1.0), blade, step=3)
    for x in (-2.6, 2.6): shard(head, (x, -4.4, -83), (x, 2.4, -84.6), 1.8, fang)
    shard(head, (0, -11, -78), (0, -21, -73), 3.4, blade, d=4.4); shard(head, (0, -13, -66), (0, -20, -60), 3.0, blade, d=4.0); shard(head, (0, -16, -52), (0, -25, -45), 3.4, blade, d=4.6)
    jaw = r.bone('jaw', head, (0, 0, -40), rot=(0.3, 0, 0), anim='jaw')
    def low(P, face, wn): c = blend(tile(P, '#b9c2d4'), '#8f9ab2', (np.mod(P[..., 2], 5) < 1.2) * 0.8); return blend(blend(c, '#1b2238', np.clip((2.4 - P[..., 1] + (wn - .5) * 2) / 1.5, 0, 1)), '#5a1830', (face == 'top') * 1.0)
    carve(jaw, lambda P: su(np.maximum(path(P, [(0, 2.4, -42), (0, 2.8, -62), (0, 2.6, -78)], (8.6, 6.8, 4.4), ('y', 0.62)), -0.6 - P[..., 1]), el(P, (0, 2.0, -40), (10.5, 6.0, 9)), 3), (-13, -2, -82), (13, 10, -30), 2.0, field(low, '#b9c2d4', amp=0.14))
    for sx in (-1, 1):
        for k in range(8): z = -46 - k * 4.0; L = (3.4, 5.4, 3.6, 6.0, 3.8, 6.4, 4.0, 7.4)[k]; x = sx * (6.8 - max(0, k - 5) * 0.8); shard(jaw, (x, 0.4, z), (x * 0.98, 0.4 - L, z - 0.6), 1.9, fang)
        for k in range(4): shard(jaw, (sx * (6 - k), 5, -48 - k * 8), (sx * (7.4 - k), 10.4 - k * 0.6, -45 - k * 8), 2.2, blade)
    shard(jaw, (0, 5, -74), (0, 12, -71), 2.8, blade); CI.box(jaw, (-4.4, -1.6, -70), (4.4, 0.4, -44), vox('#8a2c48', amp=0.16))
    # fins like wings, their edges lit; small ones behind them
    def fan(name, at, span, sweep, drop, n, L0, w, amp, sp, parent=body, two=True):
        for sx in (-1, 1):
            a = V(sx * at[0], at[1], at[2]); f = r.bone(name + ('_r' if sx < 0 else '_l'), parent, tuple(a), anim='sway', ax=2, amp=amp, speed=sp, phase=0.0); e = a + V(sx * span * 0.62, drop * 0.62, sweep * 0.42); t2 = a + V(sx * span, drop, sweep); nrm = unit(np.cross(t2 - a, V(0, 0, 1))) * sx
            round_link(f, [a, e, t2], (w * 1.1, 1.6), vox('#141b30', grad=[(0, '#161d34'), (0.7, '#26407c'), (1, '#8fd0ff')], amp=0.2), step=4)
            for row, (m, LL) in enumerate(((n, L0), (n - 2, L0 * 0.58)) if two else ((n, L0),)):
                for k in range(m): t = (k + 0.3) / m; p = a + (e - a) * t / 0.6 if t < 0.6 else e + (t2 - e) * (t - 0.6) / 0.4; dart(f, p - V(0, row * 0.8, 0), V(sx * (0.2 + 0.9 * t), 0.1 + 0.4 * t, 1.0), LL * (0.7 + 0.5 * math.sin(math.pi * (0.2 + 0.7 * t))), w, finp, face=tuple(nrm))
    fan('fin', (12, 4, -18), 38, 22, 20, 9, 25, 5.6, 0.18, 0.05); fan('finb', (9, 3, 22), 15, 10, 8, 5, 10, 3.8, 0.14, 0.06, two=False)
    p, b, W = V(0, -3, 30), body, (8.6, 6.8, 5.2, 3.8, 2.6)
    for i in range(4):
        q = p + V(0, -1.6 - i * 0.7, 12.5); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.12, speed=0.055)
        def tl(P, face, wn, y=(p[1] + q[1]) / 2): return hide(np.stack([P[..., 0], P[..., 1] - y + 0.5, P[..., 2] * 1.0], -1), face, wn)
        carve(b, lambda P: cap(P, p, q, W[i], W[i + 1], ('x', 0.86)), (-10, -30, p[2] - 4), (10, 10, q[2] + 5), 2.0 if i < 2 else 1.5, field(tl, '#1f2740', amp=0.2)); fins(b, p[2] + 2, p[2] + 9, 2, lambda z: p[1] - W[i], lambda t: 7.5 - i * 0.8, 2.6, 0.9)
        if i == 1:
            for sx in (-1, 1): dart(b, p + V(sx * 5, 3, 4), V(sx * 1, 0.8, 1), 11, 4.4, finp, face=(0, -1, 0.4)); dart(b, p + V(sx * 5, 3, 7), V(sx * 0.8, 0.6, 1.2), 9, 4.0, finp, face=(0, -1, 0.4))
        p = q
    for up, L in ((-1, 34), (1, 25)):
        d = unit(V(0, up * 0.95, 0.85)); link(b, [p - V(0, 0, 4), p + d * L * 0.6, p + d * L * 0.88 + V(0, 0, 2.0), p + d * L + V(0, 0, 4)], (3.4, 0.9), blade, d=(6.0, 1.6), up=(0, 0, 1), step=4)
        for k in range(6): t = 0.08 + k * 0.14; dart(b, p + d * L * t, V(0, up * (0.28 + 0.7 * t), 1.2), L * (0.4 + 0.12 * math.sin(k * 2.0)) * (1 - 0.4 * t), 5.0, finp, face=(1, 0, 0), thick=0.8)
    r.height = 57.7
    return r


# ============================================================================================================= Bahamut
@recipe
def bahamut():
    r = rig('bahamut', td=1); rng = np.random.default_rng(18)
    gold = vox('#c9a35a', amp=0.18, mix=[('#ecd08c', 0.35, 2.0), ('#94713a', 0.28, 2.0)]); glass = vox('#4fd2ff', amp=0.2, mix=[('#c8f6ff', 0.4, 1.4)], lit=0.4, edge=0); ruin = vox('#8d95a0', amp=0.18, mix=[('#b2bac4', 0.35, 2.6), ('#626a78', 0.32, 2.2)], moss='#4f8a5a', mossy=0.3)
    fin = vox('#2a5fc4', grad=[(0, '#16296a'), (0.34, '#2452b4'), (0.62, '#4d92e6'), (0.84, '#b4dcfa'), (1, '#f4faff')], amp=0.09, gj=0.08)
    spine = vox('#3a7ad8', grad=[(0, '#1b357e'), (0.55, '#3f8be0'), (1, '#a8ecff')], amp=0.16, lit=0.08); ghorn = vox('#caa45c', grad=[(0, '#8f6c36'), (1, '#f4dfa6')], amp=0.14)
    fall = vox('#59c6f2', grad=[(0, '#c8f4ff'), (0.4, '#4ab6ea'), (1, '#8fe0fa')], amp=0.22, sc=1.4, cut='ragged', lit=0.15)
    def whale(P, face, wn):
        a = P[..., 1] - (-3.0 + 0.05 * np.abs(P[..., 2] - 0)); top = blend(tile(P, '#1c3578'), '#2b58b0', (vnoise(P, 5, 31) - 0.45) * 5); top = blend(top, '#14234f', (vnoise(P, 4, 32) - 0.58) * 7); top = blend(top, '#5aa4ea', (wn > 0.965) * 0.8)
        lo = grad3([(0, '#8fc0f2'), (4, '#dcebfa'), (9, '#ffffff')], a); lo = blend(lo, '#8fb4da', (np.mod(np.abs(P[..., 0]), 4.0) < 1.0) * np.clip((a - 2) / 3, 0, 1) * 0.75); w = np.clip((a + 2.2 * (vnoise(P, 4, 33) - 0.5) * 2) / 2.4, 0, 1)
        return blend(top, lo, w)
    skin = field(whale, '#234a9a', amp=0.13); root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.03); body = r.bone('body', root, (0, -4, 4), anim='sway', ax=1, amp=0.02, speed=0.03)
    prof = [(-34, 21.5, -21.5, 16.5), (-20, 25.0, -25, 20), (0, 25.5, -26, 20), (20, 21.5, -24, 14.5), (38, 14.5, -20, 6), (50, 9.8, -16.5, 0)]; S = np.array(prof, float)
    def tube(P, S):
        z = P[..., 2]; hw, y0, y1 = [np.interp(z, S[:, 0], S[:, i]) for i in (1, 2, 3)]; q = np.sqrt((P[..., 0] / hw) ** 2 + ((P[..., 1] - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2) - 1; return np.where((z < S[0, 0]) | (z > S[-1, 0]), 9.0, q * 8)
    carve(body, lambda P: tube(P, S), (-27, -27, -34), (27, 22, 50), 2.0, skin, hide=lambda P: (np.abs(P[..., 0]) < 11) & (P[..., 1] < -20) & (P[..., 2] > -10) & (P[..., 2] < 30))
    # the head: long and blunt, the mouth's line sweeping to the eye; a crown of horns; the jaw its own
    head = r.bone('head', body, (0, -4, -32), anim='head', amp=0.4)
    H = np.array([(-84, 7.0, -10.5, -3.6), (-80, 11.5, -13, -1.6), (-70, 15.5, -16.5, 0.6), (-56, 18.0, -19.5, 3.0), (-42, 19.2, -20.5, 6.4), (-32, 19.6, -20.6, 13.0)], float); J = np.array([(-82, 7.0, -4.0, 1.6), (-76, 12.0, -3.4, 5.4), (-64, 16.4, -2.0, 9.4), (-50, 18.4, 0.6, 12.2), (-36, 18.8, 3.0, 13.4)], float)
    carve(head, lambda P: tube(P, H), (-22, -24, -86), (22, 16, -30), 2.0, skin); jaw = r.bone('jaw', head, (0, 4, -36), rot=(0.05, 0, 0), anim='jaw')
    def chin(P, face, wn): c = grad3([(-4, '#dbe9f8'), (4, '#f6fafd'), (14, '#ffffff')], P[..., 1]); c = blend(c, '#a9c4e2', (np.mod(np.abs(P[..., 0]) + 1, 4.0) < 1.0) * (P[..., 1] > 0) * 0.8); return blend(c, '#7fa8d8', (vnoise(P, 4, 36) - 0.68) * 4)
    carve(jaw, lambda P: tube(P, J), (-20, -6, -84), (20, 16, -34), 2.0, field(chin, '#dfeaf6', amp=0.1))
    for sx in (-1, 1):
        CI.cbox(head, (sx * 18.6, -5.0, -47), (1.6, 4.4, 5.6), vox('#101c40', edge=0)); CI.cbox(head, (sx * 19.2, -5.0, -47), (1.0, 2.8, 2.8), glass); CI.cbox(head, (sx * 19.5, -5.0, -47), (0.8, 2.8, 1.0), vox('#0a1430', edge=0)); CI.cbox(head, (sx * 18.8, -8.4, -47), (2.4, 1.4, 8.6), gold, rot=(0.12, 0, 0))
        for z, y in ((-38, -9.0), (-30, -4.0)): CI.cbox(head if z < -33 else body, (sx * 19.8, y, z), (1.2, 5.6, 5.6), gold, rot=(0.785, 0, 0)); CI.cbox(head if z < -33 else body, (sx * 20.4, y, z), (1.0, 2.8, 2.8), glass, rot=(0.785, 0, 0))
        link(head, [(sx * 19.4, -6, -56), (sx * 20.4, -9.5, -46), (sx * 20.6, -9.0, -38)], (1.4, 1.0), gold, step=4); link(body, [(sx * 22.6, -4, -30), (sx * 25.6, -9, -16), (sx * 26.2, -7, 0), (sx * 23.8, -10, 14), (sx * 18.6, -9, 28)], (2.0, 1.4), gold, step=4)
        for z in (-16, 0, 14): CI.cbox(body, (sx * (26.0 - max(0, z) * 0.16), -8.4, z), (1.4, 6.0, 6.0), gold, rot=(0.785, 0, 0)); CI.cbox(body, (sx * (26.7 - max(0, z) * 0.16), -8.4, z), (1.0, 3.0, 3.0), glass, rot=(0.785, 0, 0))
    for k, (x, L, lean, m) in enumerate(((0, 23, 0.95, spine), (4.6, 20, 0.85, ghorn), (8.4, 19, 0.7, spine), (12.0, 15.5, 0.55, ghorn), (15.2, 12.5, 0.4, spine), (2.6, 13, 0.4, ghorn), (6.8, 11.5, 0.3, spine), (10.6, 9.5, 0.2, ghorn))):
        for sx in ((-1, 1) if x else (1,)): z = -56 + (0 if k < 5 else -7.0) + x * 0.4; a = V(sx * x, -18.6 + x * 0.36, z); d = unit(V(sx * x * 0.055, -0.9, lean)); link(head, [a, a + d * L * 0.5, a + d * L * 0.8 + V(0, -0.6, 1.0), a + d * L + V(0, -2.6, 1.0)], (3.8, 0.9), m, step=3.5)
    CI.cbox(head, (0, -20.6, -64.6), (7.4, 7.4, 1.8), gold, rot=(-0.85, 0, 0.785)); CI.cbox(head, (0, -21.4, -65.4), (4.2, 4.2, 1.8), crys('#4fd0ff', '#d8f8ff', lit=0.45), rot=(-0.85, 0, 0.785))
    # the reef and the drowned shrine it carries
    def reef(P):
        x, z = P[..., 0], P[..., 2]; h = 2.5 + 5 * vnoise(np.stack([x, x * 0, z], -1), 6, 81); e = np.hypot(x / 13.5, (z - 10) / 24); return np.where((e < 1) & (-22.4 - P[..., 1] < h * np.clip((1.05 - e) * 4, 0, 1)) & (P[..., 1] < -19), -1.0, 1.0)
    def reefc(P, face, wn): c = blend(tile(P, '#5d7f8c'), '#7fb0a8', (vnoise(P, 3, 82) - 0.45) * 5); c = blend(c, '#38586e', (vnoise(P, 2.6, 83) - 0.6) * 6); return blend(c, '#5f9f5a', ((face == 'top') * 0.75) * (vnoise(P, 4, 84) > 0.42))
    carve(body, reef, (-15, -34, -16), (15, -18, 36), 2.0, field(reefc, '#5d7f8c', amp=0.18))
    CI.box(body, (-8.5, -30.6, 2), (8.5, -28.4, 20), ruin); CI.box(body, (-7, -32.2, 3.4), (7, -30.6, 18.6), ruin)
    for i, (x, z) in enumerate(((-5.6, 5), (5.6, 5), (-5.6, 11), (5.6, 11), (-5.6, 17), (5.6, 17))): L = 10.5 if i not in (3, 4) else 5.6; CI.box(body, (x - 1.0, -32.2 - L, z - 1.0), (x + 1.0, -32, z + 1.0), ruin); CI.box(body, (x - 1.6, -33.2, z - 1.6), (x + 1.6, -32, z + 1.6), ruin); CI.box(body, (x - 1.6, -32.2 - L - 0.2, z - 1.6), (x + 1.6, -31.2 - L, z + 1.6), ruin)
    CI.box(body, (-7.6, -45.0, 3.2), (7.6, -42.8, 6.8), ruin); CI.box(body, (-5.4, -46.8, 3.6), (5.4, -45, 6.4), ruin); CI.box(body, (-2.8, -48.4, 4.0), (2.8, -46.8, 6.0), ruin); CI.box(body, (-7.4, -44.6, 6), (-3.8, -42.6, 18), ruin); CI.cbox(body, (0, -36.4, 11.0), (3.0, 5.0, 3.0), crys('#4fd0ff', '#c0f4ff', lit=0.45), rot=(0, 0.785, 0))
    cc = [('#ff7ab8', '#ffc0dc'), ('#a55ae8', '#dca8ff'), ('#ff8a5a', '#ffd0a0'), ('#3fc4e0', '#b8f4ff'), ('#ffd05a', '#fff0b0')]
    for k in range(26):
        x, z = rng.uniform(-12, 12), rng.uniform(-13, 33); m = vox(cc[k % 5][0], grad=[(0, cc[k % 5][0]), (1, cc[k % 5][1])], amp=0.16)
        if abs(x) < 9 and 0 < z < 21: x = math.copysign(rng.uniform(9.5, 13), x)
        y = -26.0 + abs(x) * 0.16; h = rng.uniform(4, 8); link(body, [(x, y + 1, z), (x, y - h, z)], (1.7, 1.2), m)
        for j in range(4): a = j * 1.6 + k; q = V(x, y - h * (0.35 + 0.17 * j), z); e = q + V(math.cos(a) * 2.6, -1.2, math.sin(a) * 2.6); link(body, [q, e, e + V(0, -2.2, 0)], (1.2, 0.9), m)
    for k in range(22):
        a = 2 * math.pi * k / 22; x, z = math.cos(a) * 14.0, 10 + math.sin(a) * 25; L = 9 + (k * 5) % 9; g = vox('#3d8f4a', grad=[(0, '#1f5a34'), (1, '#8fd06a')], amp=0.2)
        for j in range(int(L // 2)): CI.cbox(body, (x + 0.7 * math.sin(j * 0.9 + k), -22.6 + 1.0 - j * 2, z), (1.0, 2.1, 1.0), dict(g, t0=0, t1=1)); CI.cbox(body, (x + 0.7 * math.sin(j * 0.9 + k) + (1.3 if j % 2 else -1.3), -23.0 - j * 2, z), (1.9, 0.8, 0.7), g)
    for sx in (-1, 1):
        for z, w, L in ((-2, 5.0, 17), (9, 4.0, 20), (22, 4.6, 15), (30, 2.6, 13)): CI.box(body, (sx * 19.4, -22, z - w / 2), (sx * 19.4, -22 + L, z + w / 2), fall, rot=(0, 0, -sx * 0.32), pivot=(sx * 17.0, -22, z))
        for z in (3, 15, 26): CI.box(body, (sx * 18.6, -22, z - 1), (sx * 18.6, -8 + z % 5, z + 1), vox('#4f9a52', grad=[(0, '#2a6a3c'), (1, '#9ad07a')], amp=0.2, cut='ragged'), rot=(0, 0, -sx * 0.3), pivot=(sx * 16.6, -22, z))
    # the flippers: rows of long scales like feathers, a gold spar along the front, lanterns under them
    for sx in (-1, 1):
        f = r.bone('fin_r' if sx < 0 else 'fin_l', body, (sx * 20, 4, -20), anim='sway', ax=2, amp=0.16, speed=0.035, phase=0.0, rot=(0, 0, sx * -0.12)); A = [V(sx * 19, 4, -22), V(sx * 34, 9, -20), V(sx * 50, 17, -12), V(sx * 62, 25, 0)]
        P = lambda t: A[min(2, int(t * 3))] + (A[min(2, int(t * 3)) + 1] - A[min(2, int(t * 3))]) * (t * 3 - min(2, int(t * 3))); nrm = unit(np.cross(A[3] - A[0], V(0, 0, 1))) * sx
        round_link(f, A, (7.0, 2.6), vox('#1f3f8c', grad=[(0, '#1b3474'), (1, '#3f7ad0')], amp=0.18), d=(5.0, 2.0), step=5); link(f, [q + V(0, 0, -2.6 + i * 0.5) for i, q in enumerate(A)], (1.8, 1.0), gold, step=5)
        for row, (cnt, L0, w, off) in enumerate(((13, 27, 6.4, 0.0), (11, 17, 6.0, 0.8), (9, 9.5, 5.6, 1.5))):
            for k in range(cnt): t = (k + 0.4) / cnt; d = unit(V(sx * (0.15 + 0.85 * t ** 1.5), 0.1 + 0.32 * t, 1.0 - 0.45 * t)); L = 1.12 * L0 * (0.62 + 0.5 * math.sin(math.pi * min(1, t * 0.8 + 0.22))); quill(f, P(t) - nrm * off * np.sign(nrm[1] or 1), d, L, w, fin, face=tuple(nrm))
        for t in (0.34, 0.66, 0.97): q = P(t); lantern(f, (q[0], q[1] + 1.4, q[2]), 4.5, gold, glass, 1.5); CI.cbox(f, tuple(q + V(0, 0, -2.4)), (3.2, 3.2, 3.2), gold, rot=(0.6, 0.785, 0)); CI.cbox(f, tuple(q + V(0, -0.4, -3.2)), (1.8, 1.8, 1.8), glass, rot=(0.6, 0.785, 0))
    p, b = V(0, -8, 48), body
    for i in range(3):
        w = (8.6, 6.6, 4.8, 3.2)[i]; w2 = (8.6, 6.6, 4.8, 3.2)[i + 1]; q = p + V(0, -1.4, 13); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.09, speed=0.035, ax=0)
        def tl(P, face, wn, y=(p[1] + q[1]) / 2, w=w): return whale(np.stack([P[..., 0], (P[..., 1] - y) * 1.2 - 3.0 + 0.05 * np.abs(P[..., 2]), P[..., 2]], -1), face, wn)
        carve(b, lambda P: cap(P, p, q, w, w2), (-10, -26, p[2] - 4), (10, 6, q[2] + 6), 2.0, field(tl, '#234a9a', amp=0.13)); shard(b, p + V(0, -w + 1, 5), p + V(0, -w - 5, 9), 2.6, spine)
        CI.cbox(b, tuple((p + q) / 2 + V(0, -w2 - 0.6, 0)), (4, 1.6, 4), gold, rot=(0, 0.785, 0)); CI.cbox(b, tuple((p + q) / 2 + V(0, -w2 - 1.2, 0)), (2, 1.6, 2), glass, rot=(0, 0.785, 0)); p = q
    for sx in (-1, 1):
        for up, L, sp, n in ((-0.62, 30, 1.0, 8), (0.42, 21, 0.8, 6)):
            A0, A1 = p + V(sx * 1.5, 0, -3), p + V(sx * L * 0.86 * sp, up * L * 0.8, 9); link(b, [A0, A1], (3.4, 1.2), vox('#1f3f8c', grad=[(0, '#1b3474'), (1, '#3f7ad0')], amp=0.18), step=5); link(b, [A0 + V(0, 0, -1.6), A1 + V(0, 0, -1.0)], (1.3, 0.7), gold, step=6)
            for k in range(n): t = (k + 0.4) / n; quill(b, A0 + (A1 - A0) * t, V(sx * (0.35 + 0.7 * t), up * (0.3 + 0.9 * t), 1.0), L * (0.42 + 0.34 * t), 5.4, fin, face=tuple(unit(np.cross(A1 - A0, V(0, 0, 1)))))
            if up < 0: lantern(b, tuple(A1 + V(0, 1, 0)), 4.0, gold, glass, 1.4)
    CI.cbox(b, tuple(p + V(0, 0, -1)), (5, 5, 3), gold, rot=(0, 0, 0.785)); CI.cbox(b, tuple(p + V(0, -1.2, -1)), (2.8, 4.4, 2.8), glass, rot=(0, 0, 0.785))
    r.height = 59.0
    return r


# =============================================================================================================== Chaos
@recipe
def chaos():
    r = rig('chaos'); rng = np.random.default_rng(41)
    mass = vox('#241a36', amp=0.2, sc=3.5, mix=[('#4c2a80', 0.45, 3.4), ('#120d1a', 0.4, 2.8), ('#7a46c4', 0.2, 2.0)], vein='#b26bff', vw=0.012, vt=0.6, vs=5, seed=1)
    mass2 = vox('#3d2466', amp=0.28, sc=3, mix=[('#5e35a0', 0.4, 2.4), ('#1d1430', 0.4, 2.6)], seed=2)
    ivory = vox('#cfc6b4', amp=0.16, sc=3, mix=[('#ece6d6', 0.35, 2.6), ('#94897a', 0.35, 2.0), ('#b89c60', 0.12, 1.6)], seed=3)
    black = vox('#38333f', amp=0.2, sc=3, mix=[('#544c5e', 0.35, 2.2), ('#1f1b26', 0.35, 2.0)], seed=4)
    lamp = vox('#c79aff', amp=0.2, mix=[('#f4e6ff', 0.4, 1.4)], lit=0.45, edge=0); gold = vox('#a5894e', amp=0.2, mix=[('#d2b878', 0.35, 1.8)])
    petal = vox('#8a7bff', grad=[(0, '#4b2f9e'), (0.5, '#7a6cf4'), (1, '#c9b6ff')], amp=0.14, cut='leaf', lit=0.3, edge=0)
    rainbow = lambda k: crys(*[('#7be8ff', '#b99aff', '#ff9ee0', '#ffe9b8'), ('#b99aff', '#ff9ee0', '#ffd8a0'), ('#8fd8ff', '#9ff0d8', '#e8ffc8'), ('#ffa8dc', '#c8a0ff', '#8ad8ff')][k % 4], lit=0.32)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.05)
    body = r.bone('body', root, (0, 8, 0), anim='liquid', amp=0.04)
    # the mass: a ragged cloud of cubes, wide above, trailing below
    ball(body, (0, 7, 1), 9.5, mass, step=3.6)
    for k in range(120):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-1, 1); q = V(math.cos(a) * math.sqrt(1 - b * b), b * 0.82, math.sin(a) * math.sqrt(1 - b * b) * 0.8); s = rng.uniform(1.8, 4.8)
        p = V(0, 6, 1) + q * rng.uniform(8.5, 15.5) * V(1.3, 1, 1)
        if p[2] < -6 and abs(p[0]) < 7 and p[1] < 11: continue
        CI.cbox(body, tuple(p), (s, s * rng.uniform(0.7, 1.2), s), mass if k % 3 else mass2, rot=tuple(rng.uniform(-0.35, 0.35, 3)) if k % 2 else None)
    for k in range(26):                                                                       # what hangs from it, drawn out
        x, z = rng.uniform(-9, 9), rng.uniform(-5, 7); L = rng.uniform(5, 14); link(body, [(x, 13, z), (x + rng.uniform(-1, 1), 13 + L, z)], (3.4, 0.9), mass if k % 2 else mass2, step=2.6)
    # the crystal at its heart in a jaw of broken arches
    for x, y, z, L, w, lean in ((0, 9, -10.5, 17, 4.4, 0.0), (-3.6, 9, -11, 11, 3.2, -0.3), (3.6, 9.5, -11, 11.5, 3.2, 0.28), (-1.6, 10, -13, 8, 2.4, -0.12), (2.0, 10.4, -13, 6.6, 2.2, 0.2), (6.0, 10, -9.6, 8, 2.4, 0.5), (-6.0, 10, -9.6, 7.6, 2.4, -0.5)):
        k = int(abs(x * 3)); d = unit(V(math.sin(lean), -math.cos(lean), -0.12)); gemshard(body, V(x, y, z), d, L * 1.25, w * 1.1, rainbow(k))
    pts = [V(math.cos(t) * 10.4, 2.0 + math.sin(t) * 9.0, -11.6 - 1.4 * math.sin(t)) for t in np.linspace(math.pi + 0.35, -0.35, 13)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m = (a + b) / 2; ang = math.atan2(b[1] - a[1], b[0] - a[0]); CI.cbox(body, tuple(m), (float(np.linalg.norm(b - a)) * 0.96, 3.0 if i % 2 else 3.7, 3.4), ivory, rot=(0, 0, ang))
        if i % 3 == 1: CI.cbox(body, tuple(m + V(0, 0, -1.9)), (1.6, 1.6, 0.8), gold, rot=(0, 0, ang + 0.785))
    # broken colonnades stuck in it at every tilt; towers hanging upside down
    def column(bone, at, d, L, w=2.6):
        at, d = V(*at), unit(V(*d)); link(bone, [at, at + d * L], w * 0.72, ivory, step=3); CI.seg(bone, tuple(at - d * 0.4), tuple(at + d * 1.0), w * 1.15, w * 1.15, ivory); CI.seg(bone, tuple(at + d * (L - 1.2)), tuple(at + d * (L - 0.3)), w * 1.05, w * 1.05, gold); CI.seg(bone, tuple(at + d * (L - 0.4)), tuple(at + d * (L + 1.1)), w * 1.4, w * 1.4, ivory)
    def tower(bone, at, s=1.0, m=ivory):
        x, y, z = at
        for y0, y1, w, mm in ((-3, -1.6, 4.6, gold), (-1.6, 3.6, 3.8, m), (3.6, 4.6, 4.8, m), (4.6, 7.4, 2.8, m), (7.4, 8.2, 3.4, gold), (8.2, 10.6, 1.8, m), (10.6, 13.4, 0.9, m)): CI.box(bone, (x - w * s / 2, y + y0 * s, z - w * s / 2), (x + w * s / 2, y + y1 * s, z + w * s / 2), mm)
        for a in range(4): CI.cbox(bone, (x + math.sin(a * math.pi / 2) * 1.75 * s, y + 1.0 * s, z + math.cos(a * math.pi / 2) * 1.75 * s), (1.1 * s, 2.6 * s, 1.1 * s), lamp)
        for sx in (-1, 1):
            for sz in (-1, 1): CI.box(bone, (x + sx * 2.0 * s - 0.4 * s, y + 2.4 * s, z + sz * 2.0 * s - 0.4 * s), (x + sx * 2.0 * s + 0.4 * s, y + 6.0 * s, z + sz * 2.0 * s + 0.4 * s), m)
    for x in (-3.4, 0, 3.4): column(body, (x - 3.0, -3, 3), (0.06 * x, -1, 0.05), 9.0 + abs(x) * -0.4)
    CI.cbox(body, (-3.0, -13.6, 3.2), (11.4, 1.8, 4.2), ivory, rot=(0, 0.05, 0.05)); CI.cbox(body, (-3.4, -15.2, 3.2), (7.4, 1.6, 3.4), black, rot=(0, 0.05, 0.05))
    for at, d, L in (((-11, 0, -3), (-0.5, -1, -0.1), 8), ((-13, 3, -2), (-0.7, -1, -0.1), 7), ((11, -2, -2), (0.55, -1, 0), 8), ((8.4, -3, -3), (0.35, -1, 0), 8.4), ((12, 9, -4), (1, 0.4, -0.2), 7), ((-9, 13, -5), (-0.2, 1, -0.1), 6), ((-6, 14, -6), (-0.1, 1, -0.1), 7), ((7, 14, -5), (0.15, 1, 0), 7)): column(body, at, d, L)
    for x, y, z, s, m in ((0, 17, -2, 1.05, black), (6.6, 17.4, -3.4, 0.8, ivory), (-5.0, 18.6, 2, 0.75, black), (3.0, 19.0, 4, 0.8, ivory)): tower(body, (x, y, z), s, m)
    # eyes in cubes, a single upright pupil in each
    spots = [(-14.5, -9.5, -7, 3.0), (-9.2, 5.0, -12.5, 3.0), (11.8, 3.4, -11.4, 2.5), (10.4, -10.0, -7.6, 2.6), (16.4, 7.4, -7.0, 2.2), (-15.6, -1.2, -8.0, 1.8), (3.6, 15.4, -10.0, 2.0)]
    lid = vox('#241a35', amp=0.2, mix=[('#4a2a78', 0.4, 2.0)], rim='#6b3fae', seed=6)
    for k, (x, y, z, h) in enumerate(spots):
        b = r.bone('eye%d' % (k + 1), body, (x, y, z), anim='chaos', phase=k * 1.1); tilt = (0.12 * math.sin(k), 0.3 * np.sign(-x), 0.22 * math.cos(k * 2)); A = R3(*tilt); at = lambda o: tuple(V(x, y, z) + A @ V(*o))
        CI.cbox(b, (x, y, z), (2 * h,) * 3, lid, rot=tilt); CI.cbox(b, at((0, 0, -h)), (1.5 * h, 1.3 * h, 0.4), vox('#e6d2ff', grad=[(0, '#8a4fe0'), (0.5, '#f1e4ff'), (1, '#9a62ec')], lit=0.32, edge=0), rot=tilt); CI.cbox(b, at((0, 0, -h - 0.15)), (0.62 * h, 1.3 * h, 0.4), vox('#7a35d8', lit=0.35, edge=0.3), rot=tilt); CI.cbox(b, at((0, 0, -h - 0.3)), (0.24 * h, 1.05 * h, 0.4), vox('#120818', edge=0), rot=tilt)
    # the hand of bone, and the tail of cubes grown with flowers
    bone_m = vox('#d9d0c0', grad=[(0, '#e6dfd0'), (0.55, '#cdbfb0'), (0.8, '#8a5fb8'), (1, '#4a2580')], amp=0.14, seed=7)
    hand = r.bone('claw_r', body, (-10, 8, -5), anim='sway', ax=0, amp=0.05, speed=0.06, phase=-1.0)
    round_link(hand, [(-9, 7, -4), (-16, 9.6, -7), (-19.4, 15, -10)], (6.4, 6.0), ivory, step=2.4); CI.rbox(hand, (-24.2, 13.6, -14.4), (-15.4, 18.8, -7.4), mass2, bevel=1.4); CI.rbox(hand, (-24.0, 13.0, -14.0), (-15.6, 15.4, -8.0), ivory, bevel=0.8)
    for f, (x, L) in enumerate(((-23.2, 9.6), (-20.8, 11.6), (-18.4, 11.2), (-16.2, 8.6))): link(hand, [(x, 16.0, -13.4), (x * 1.01, 17.4, -17.0), (x * 1.005, 17.0 + L * 0.55, -18.2), (x * 0.99, 17.0 + L, -15.6)], (2.5, 0.7), bone_m, step=2.2)
    link(hand, [(-15.6, 16.4, -9.0), (-13.4, 19.0, -11.6), (-13.8, 23.4, -12.0)], (2.4, 0.7), bone_m, step=2.0)
    t = r.bone('claw_l', body, (11, 10, -2), anim='sway', ax=0, amp=0.06, speed=0.05, phase=1.0); P = [V(10, 11, -3), V(16, 13.5, -5), V(20.5, 18, -6.4), V(20.0, 23.4, -7.4), V(16.2, 26.6, -8.0), V(16.0, 31.0, -8.6), V(20.0, 34.0, -9.0)]
    for i in range(len(P) - 1):
        for j in range(4):
            q = P[i] + (P[i + 1] - P[i]) * j / 4 + rng.uniform(-0.6, 0.6, 3); s = 4.6 - 0.62 * (i + j / 4); CI.cbox(t, tuple(q), (s,) * 3, mass if (i + j) % 2 else mass2, rot=tuple(rng.uniform(-0.4, 0.4, 3)))
    def flower(bone, at, n, w, turn=0.0):
        """Two whorls of petals facing n round a lit heart."""
        at, n = V(*at), unit(V(*n)); u = unit(np.cross(n, V(0.2, 1, 0.1))); v = np.cross(n, u)
        for ring, (m, L, lift) in enumerate(((6, w, 0.25), (5, w * 0.66, 0.7))):
            for k in range(m): a = turn + ring * 0.5 + 2 * math.pi * k / m; d = u * math.cos(a) + v * math.sin(a); plume(bone, at + d * 0.3, d + n * lift, L, w * 0.62, petal, face=tuple(n - d * lift))
        CI.cbox(bone, tuple(at + n * 0.5), (w * 0.3,) * 3, vox('#ffd6f4', lit=0.4, edge=0), rot=(0.6, 0.78, 0))
    for at, n, w in (((-12.4, -5.6, -8.4), (-0.3, -0.2, -1), 5.4), ((-5.4, 9.6, -14.4), (-0.1, 0.1, -1), 3.8), ((8.6, 11.4, -12.4), (0.2, 0.2, -1), 5.2), ((4.0, -9.0, -5.0), (0.2, -0.3, -1), 3.6), ((-13.6, 10.0, -9.8), (-0.4, 0, -1), 3.4), ((9.0, 2.0, 10.4), (0.4, -0.1, 1), 5.0), ((-8.0, -1.0, 11.0), (-0.3, -0.2, 1), 4.6)): flower(body, at, n, w, at[0])
    for at, n, w in (((18.6, 23.4, -10.0), (0.1, 0, -1), 3.6), ((17.4, 28.0, -11.0), (-0.1, 0, -1), 3.4), ((20.6, 33.4, -11.0), (0.2, 0, -1), 2.8)): flower(t, at, n, w)
    # the rainbow core above it, and what turns round it: towers upside down, loose cubes
    core = r.bone('core', root, (0, -19, 0), anim='pulse', amp=0.12, speed=0.09); CI.cbox(core, (0, -19, 0), (4.2, 4.2, 4.2), rainbow(0), rot=(0.6, 0.78, 0)); CI.cbox(core, (0, -19, 0), (3.2, 3.2, 3.2), rainbow(3), rot=(0.1, 0.3, 0.7))
    orbit = r.bone('orbit', root, (0, 6, 0), anim='spin', speed=0.015, cast=0.0)
    for k in range(5): a = k * 2 * math.pi / 5 + 0.4; tower(orbit, (math.cos(a) * 27, 2 + 6 * math.sin(k * 2.2), math.sin(a) * 27), 0.72, ivory if k % 2 else black)
    for k in range(56): a = rng.uniform(0, 2 * math.pi); d = rng.uniform(17, 28); s = rng.uniform(0.8, 2.6); CI.cbox(orbit, (math.cos(a) * d, rng.uniform(-14, 26), math.sin(a) * d), (s,) * 3, mass if k % 2 else mass2, rot=tuple(rng.uniform(-1, 1, 3)))
    r.height = 24.0 + 15.0
    return r


# ================================================================================================================ Nun
@recipe
def nun():
    """天変万化 ヌン, as it is when it is nothing else: a flowing body of black stuff, neither liquid nor smoke, wet as obsidian, small lights drifting in it as stars in deep
    water. It stands as a person because it likes people; out of it rise a bird's wing, a branch in leaf, a fish's tail, and sink again."""
    from rig import Rig
    from figure import Humanoid
    r = Rig('nun'); r.palette = True
    st = (('#dfe8ff', '#b9a8ff', '#fff0c8', '#8ad8ff'), 0.022)
    goo = vox('#100e18', amp=0.22, sc=4, mix=[('#221d36', 0.4, 3.2), ('#06060b', 0.4, 2.6), ('#3a3358', 0.12, 1.5)], spark=st, edge=0.7, seed=3); gloss = vox('#8f8ab8', amp=0.1, edge=0, mix=[('#e8e6ff', 0.4, 1.0)]); thin = vox('#1a1628', grad=[(0, '#0c0a12'), (0.6, '#231c3a'), (1, '#5a4a92')], amp=0.14, spark=st)
    leaf = vox('#241f3c', grad=[(0, '#120f1c'), (0.6, '#322a56'), (1, '#8a7ad0')], amp=0.12)
    h = Humanoid(r, 'man', skin='#16131f', accent='#8a7ad0'); ty, cw, cd = h.top, h.T['chest'][0], h.T['chest'][2]
    # the trunk: shoulders that slope away, a waist, then a fall that spreads on the ground
    n = lambda P, k=0.9: k * (vnoise(P, 3.0, 7) - 0.5)
    carve(h.torso, lambda P: su(su(cap(P, (0, ty + 0.5, 0), (0, ty + 7.5, 0), 3.5, 2.8), cap(P, (-cw * 0.36, ty + 1.4, 0), (cw * 0.36, ty + 1.4, 0), 2.1), 2), cap(P, (0, ty - 1.6, 0), (0, ty + 1, 0), 1.6, 2.4), 1.5) + n(P), (-8, ty - 4, -6), (8, ty + 11, 6), 0.75, goo)
    y0 = h.pelvis_top - 1; carve(h.hips, lambda P: np.maximum(su(path(P, [(0, y0, 0), (0.4, 16, 0.4), (0, 21, 0)], (3.2, 4.6, 7.0), k=3), el(P, (0, 24.2, 0), (12.5, 1.7, 11.0)), 3) + n(P, 1.6) + 0.7 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 7 + P[..., 1] * 0.35), P[..., 1] - 24), (-15, y0 - 4, -14), (15, 24, 14), 1.0, goo)
    # the head: smooth, nothing written on it; the top of it goes up like smoke
    c = (0, h.head_top + 5.0, 0); carve(h.head, lambda P: su(el(P, c, (3.6, 4.4, 3.7)), path(P, [(0, h.head_top + 1.5, 0.6), (0.9, h.head_top - 2.6, 1.6), (0.1, h.head_top - 5.6, 2.8)], (2.0, 1.0, 0.35), k=1), 1.6), (-6, h.head_top - 8, -6), (6, h.head_top + 11, 7), 0.75, goo)
    CI.cbox(h.head, (-1.9, h.head_top + 2.9, -3.2), (1.6, 0.5, 0.3), gloss, rot=(0, 0.4, 0.3)); CI.cbox(h.head, (-2.7, h.head_top + 4.2, -3.0), (0.5, 1.2, 0.3), gloss, rot=(0, 0.6, 0.1))
    for x, y, z in ((1.4, 5.4, -3.8), (-1.2, 6.2, -3.8), (0.4, 3.6, -3.9), (2.2, 7.2, -3.1), (-0.4, 7.8, -3.3)): CI.cbox(h.head, (x, h.head_top + y, z), (0.4, 0.4, 0.2), vox('#dfe8ff', lit=0.6, edge=0))
    CI.cbox(h.torso, (-2.4, ty + 2.6, -cd / 2 - 1.2), (1.2, 0.4, 0.3), gloss, rot=(0, 0, 0.5))
    # arms that thin into drops
    for arm, fore, sx in ((h.arm_r, h.fore_r, -1), (h.arm_l, h.fore_l, 1)):
        x = arm.pivot[0]; round_link(arm, [(x, ty + 1.6, 0), (x + sx * 0.3, h.elbow_y + 0.4, 0)], (4.2, 3.2), goo, step=1.6); round_link(fore, [(x + sx * 0.3, h.elbow_y, 0), (x + sx * 0.2, h.wrist_y, -0.2), (x, h.wrist_y + 1.6, -0.4)], (3.2, 2.2), goo, step=1.6)
        for k in range(4): link(fore, [(x + (k - 1.5) * 0.75, h.wrist_y + 1.2, -0.7), (x + (k - 1.5) * 0.95, h.wrist_y + 3.6 + (k % 2) * 0.6, -1.3)], (0.85, 0.3), thin, step=1.4)
        d = r.bone('drop_%s' % ('r' if sx < 0 else 'l'), fore, (x, h.wrist_y + 4, -0.8), anim='float', amp=0.5, speed=0.05, phase=sx); CI.cbox(d, (x + sx * 1.4, h.wrist_y + 5.4, 0.6), (0.9, 1.3, 0.9), goo); CI.cbox(d, (x + sx * 0.6, h.wrist_y + 7.2, 0.2), (0.6, 0.8, 0.6), goo)
    for sx, z in ((-1, 0), (1, 0)): pass
    # half-made things: a wing from one shoulder, a branch from the other, a tail in the pool
    w = r.bone('half_wing', h.torso, (3.2, ty + 1.5, 1.8), rot=(0, -0.35, 0), anim='wing_l', amp=0.14, speed=0.05); A = [V(3.2, ty + 1.5, 1.8), V(7.4, ty - 4.2, 3.6), V(12.2, ty - 7.0, 4.4)]; round_link(w, A, (2.4, 1.2), goo, step=1.6)
    for k in range(9): t = k / 8; q = A[0] + (A[1] - A[0]) * t * 2 if t < 0.5 else A[1] + (A[2] - A[1]) * (t * 2 - 1); a = 1.5 - 1.25 * t; bar(w, q, (math.cos(a), math.sin(a) * 1.0, 0.18), 7.0 + 6.5 * t, 1.9, 0.6, thin, face=(0, 0, -1))
    b = r.bone('half_branch', h.torso, (-2.8, ty + 1.4, 1.8), anim='sway', ax=2, amp=0.05, speed=0.04); B = [(-2.8, ty + 1.4, 1.8), (-5.6, ty - 2.6, 3.4), (-7.0, ty - 7.6, 3.6), (-9.8, ty - 11.0, 3.0)]; link(b, B, (1.7, 0.7), thin, step=1.8); link(b, [B[1], (-9.4, ty - 4.4, 4.6)], (1.1, 0.5), thin, step=1.6); link(b, [B[2], (-4.8, ty - 10.8, 4.0)], (1.0, 0.5), thin, step=1.6)
    for x, y, z in ((-9.9, -11.6, 3.0), (-8.6, -9.2, 3.2), (-10.6, -9.6, 3.8), (-4.6, -11.4, 4.0), (-5.9, -10.0, 4.4), (-9.8, -4.8, 4.8), (-8.4, -5.8, 4.2), (-7.8, -7.0, 4.6)): CI.cbox(b, (x, ty + y, z), (1.9, 1.1, 0.6), leaf, rot=(0.3, 0.4, x * 0.7))
    f = r.bone('half_tail', h.root, (6.5, 23, 5.0), anim='tail', i=0, amp=0.12, speed=0.05); round_link(f, [(6.0, 23.6, 4.0), (9.0, 20.4, 6.4), (10.4, 16.0, 7.2)], (3.0, 1.4), goo, step=1.6); [bar(f, (10.4, 16.4, 7.2), (dx, -1.0, 0.1), 6.0 - abs(dx), 1.8, 0.6, leaf) for dx in (-1.1, -0.5, 0.5, 1.1)]
    o = r.bone('orbit', h.torso, (0, ty + 6, 0), anim='spin', speed=0.02)
    for k in range(7): a = k * 0.9; q = 7.5 + (k * 3) % 4; s_ = (1.5, 0.9, 1.2, 0.7, 1.7, 0.8, 1.1)[k]; CI.cbox(o, (math.cos(a) * q, ty + 1 + (k * 5) % 12, math.sin(a) * q), (s_, s_, s_), goo if k % 3 else gloss, rot=(k, k * 0.7, 0))
    r.height = round(24 - h.head_top + 1.0, 3)
    return r


# ========================================================================================================= Hephaistos
@recipe
def hephaistos():
    """The sheet's great ball of works, close with plates, columns and lit windows; its colours the text's: white silver, dull gold, circuits of pale blue, a clear cube of crystal and metal at
    the heart; the fires only in its hearths. The bones are the old ones."""
    r = rig('hephaistos'); rng = np.random.default_rng(7)
    silver = vox('#cdd2dc', amp=0.1, sc=5, mix=[('#eaeef4', 0.38, 4.0), ('#aeb5c4', 0.3, 3.0)], inset=True, seed=2); lined = vox('#c4cad6', amp=0.1, sc=5, mix=[('#e2e7ef', 0.36, 4.0)], inset=True, circuit='#7fe0ff', seed=4)
    gold = vox('#b0924e', amp=0.14, sc=3, mix=[('#d6bb74', 0.36, 2.4), ('#846a36', 0.3, 2.0)], seed=6); dark = vox('#3c404c', amp=0.16, sc=3, mix=[('#575d6e', 0.36, 2.0), ('#262932', 0.3, 2.6)], edge=0.8, seed=8); steel = vox('#7a8092', amp=0.12, mix=[('#a2a9ba', 0.4, 2.0)], seed=9)
    blue = vox('#7fdcff', amp=0.16, sc=2, mix=[('#e0faff', 0.4, 1.6)], lit=0.42, edge=0); fire = vox('#ff9434', amp=0.2, sc=1.6, mix=[('#ffd878', 0.42, 1.2), ('#d8541e', 0.32, 1.4)], lit=0.4, edge=0); crate = vox('#8a6c44', amp=0.14, rim='#5a4428', mix=[('#a5855a', 0.35, 1.8)]); smoke = dict(vox('#d8d8de', edge=0, amp=0.06), alpha=150)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=1.5, speed=0.05); body = r.bone('body', root, (0, 10, 0), anim='breath'); C0 = V(0, 10, 0); R = 13.6
    at = lambda a, lat, q: C0 + V(math.sin(a) * q * math.cos(lat), q * math.sin(lat), -math.cos(a) * q * math.cos(lat))
    ball(body, tuple(C0 + V(0, 0, 2.0)), R - 3.4, dark, step=3.4)
    def window(bone, a, lat, q, w, h, lights, bars=True):
        p = at(a, lat, q); n = unit(p - C0) if lat else V(math.sin(a), 0, -math.cos(a)); ro = (lat, -a, 0); CI.cbox(bone, tuple(p), (w, h, 1.8), dark, rot=ro); CI.cbox(bone, tuple(p + n * 0.7), (w - 1.1, h - 1.1, 0.8), lights, rot=ro)
        if bars: CI.cbox(bone, tuple(p + n * 1.05), (0.5, h - 0.8, 0.5), dark, rot=ro); CI.cbox(bone, tuple(p + n * 1.1), (w - 0.8, 0.5, 0.5), dark, rot=ro)
    # eight petals of armour, pole to pole, a hearth-window in each at the middle; the two in front fold back
    for k in range(8):
        a = (k + 0.5) * math.pi / 4; fr = -math.cos(a) < -0.8; a += (0.17 * np.sign(math.sin(a))) if fr else 0; up = 1.3 if fr else 0.0
        for lat, h, w, m, o in ((-1.05, 5.4, 5.2, lined, 0.2), (-0.62, 6.2, 7.0, silver, 0.6), (0.62, 6.2, 7.0, silver, 0.6), (1.05, 5.4, 5.2, lined, 0.2)):
            p = at(a, lat, R + o + up); CI.cbox(body, tuple(p), (w, h, 2.0), m, rot=(lat, -a, 0)); n = unit(p - C0)
            for e in (-1, 1): t = V(math.cos(a), 0, math.sin(a)); CI.cbox(body, tuple(p + t * e * (w / 2 + 0.3) - n * 0.4), (0.9, h * 0.94, 1.7), gold if abs(lat) < 0.8 else steel, rot=(lat, -a, 0))
        p = at(a, 0, R + 0.9 + up); CI.cbox(body, tuple(p), (8.2, 8.4, 1.8), silver if k % 2 else lined, rot=(0, -a, 0)); window(body, a, 0, R + 2.0 + up, 4.6, 4.8, fire if k % 2 else blue)
        for y in (-4.6, 4.6): CI.cbox(body, tuple(at(a, 0, R + 1.6 + up) + V(0, y, 0)), (8.8, 1.1, 2.6), gold, rot=(0, -a, 0))
    # the works between them: ribs of dark iron, every other block lit
    for k in range(1, 8):
        a = k * math.pi / 4
        for j, lat in enumerate(np.linspace(-1.08, 1.08, 9)):
            if (j + k) % 2: window(body, a, lat, R - 0.5, 3.4 - abs(lat) * 0.8, 3.0, fire if (j * 3 + k) % 4 else blue, bars=False)
            else: CI.cbox(body, tuple(at(a, lat, R - 0.5)), (3.8 - abs(lat) * 0.9, 3.4, 2.4), steel if j % 4 == 0 else dark, rot=(lat, -a, 0))
        for e in (-1, 1): q = at(a + e * 0.17, 0, R - 0.9); CI.cbox(body, tuple(q), (1.0, 15.0, 1.6), dark, rot=(0, -a, 0)); CI.cbox(body, tuple(q + V(math.sin(a), 0, -math.cos(a)) * 0.8), (0.45, 9.0, 0.5), blue, rot=(0, -a, 0))
    # the heart: a clear cube in a cage of columns, a lintel and a sill of lit windows
    core = r.bone('core', body, tuple(C0), anim='pulse', amp=0.03, speed=0.08); q = C0 + V(0, 0.2, -7.0); glass_ = dict(crys('#6fd4ff', '#b4ecff', '#eefcff', lit=0.34), alpha=225)
    CI.cbox(core, tuple(q), (10.4, 10.0, 8.0), glass_); CI.cbox(core, tuple(q), (5.0, 5.0, 8.8), crys('#e8f8ff', '#ffffff', '#bfeaff', lit=0.45)); [CI.cbox(core, tuple(q + V(x * 5.2, y * 5.0, -4.0)), (1.3, 1.3, 1.3), gold) for x in (-1, 1) for y in (-1, 1)]; [CI.cbox(core, tuple(q + V(x * 5.2, 0, -4.0)), (0.8, 9.4, 0.8), silver) for x in (-1, 1)]; [CI.cbox(core, tuple(q + V(0, y * 5.0, -4.0)), (9.8, 0.8, 0.8), silver) for y in (-1, 1)]
    for x, w in ((-7.0, 2.0), (7.0, 2.0), (2.4, 1.4)): CI.box(body, (x - w / 2, 2.4, -13.4), (x + w / 2, 17.8, -11.4), dark); CI.cbox(body, (x, 10.0, -13.6), (w + 1.0, 2.2, 2.4), gold); CI.box(body, (x - 0.35, 3.6, -13.8), (x + 0.35, 8.4, -13.2), blue); CI.box(body, (x - 0.35, 11.6, -13.8), (x + 0.35, 16.8, -13.2), blue)
    for y, m in ((2.2, blue), (18.2, fire), (-0.6, fire), (21.0, blue)): d_ = abs(y - 10); z = -math.sqrt(max(9, (R + 0.6) ** 2 - d_ ** 2)); CI.box(body, (-7.4, y - 1.3, z), (7.4, y + 1.3, z + 4), dark); [CI.box(body, (x - 1.7, y - 0.55, z - 0.4), (x + 1.7, y + 0.55, z + 0.4), m) for x in (-4.6, 0, 4.6)]; [CI.box(body, (x - 0.5, y - 1.5, z - 0.5), (x + 0.5, y + 1.5, z + 1), gold) for x in (-7.2, -2.3, 2.3, 7.2)]
    # above: a drum, turrets and beams, the mast; below: the great column and the columns about it, all windows
    CI.rbox(body, (-6.4, -6.4, -6.4), (6.4, -2.4, 6.4), silver, bevel=0.8); CI.rbox(body, (-7.0, -3.4, -7.0), (7.0, -2.2, 7.0), gold, bevel=0.6); CI.rbox(body, (-3.2, -13.0, -3.2), (3.2, -6.2, 3.2), dark, bevel=0.6); CI.rbox(body, (-3.8, -8.0, -3.8), (3.8, -6.8, 3.8), gold, bevel=0.5); CI.rbox(body, (-2.4, -15.4, -2.4), (2.4, -13.0, 2.4), silver, bevel=0.5); shard(body, (0, -15.4, 0), (0, -19.4, 0), 1.6, crys('#8fe0ff', '#ffffff', lit=0.35))
    for a in range(4): x, z = math.sin(a * math.pi / 2), math.cos(a * math.pi / 2); CI.cbox(body, (x * 3.0, -10.6, z * 3.0), (1.8 if z else 0.8, 2.8, 1.8 if x else 0.8), fire)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; x, z = math.sin(a) * 9.4, math.cos(a) * 9.4; CI.rbox(body, (x - 1.7, -7.4, z - 1.7), (x + 1.7, -1.0, z + 1.7), dark, bevel=0.4); CI.cbox(body, (x * 1.12, -5.0, z * 1.12), (1.7, 2.2, 1.7), fire if k % 2 else blue); CI.cbox(body, (x, -7.8, z), (4.2, 1.0, 4.2), gold); link(body, [(x, -6.4, z), (x * 0.4, -9.4, z * 0.4)], (1.8, 1.8), steel, step=2.0); CI.cbox(body, (x * 0.7, -8.6, z * 0.7), (1.2, 1.2, 1.2), fire)
    for y0, y1, w, m in ((21.6, 24.2, 11.4, silver), (24.2, 25.6, 12.4, gold), (25.6, 31.0, 7.6, dark), (31.0, 32.2, 8.6, gold), (32.2, 38.4, 5.8, steel), (38.4, 39.4, 6.6, gold), (39.4, 42.0, 4.0, dark)): CI.rbox(body, (-w / 2, y0, -w / 2), (w / 2, y1, w / 2), m, bevel=0.6)
    for a in range(4):
        x, z = math.sin(a * math.pi / 2), math.cos(a * math.pi / 2)
        for e in (-1, 1): CI.cbox(body, (x * 3.7 + e * 1.8 * abs(z), 28.4, z * 3.7 + e * 1.8 * abs(x)), (1.7, 2.8, 1.7) if True else 0, fire); CI.cbox(body, (x * 2.8 + e * 1.2 * abs(z), 35.4, z * 2.8 + e * 1.2 * abs(x)), (1.1, 2.6, 1.1), blue if a % 2 else fire)
    for k in range(8):
        a = k * math.pi / 4 + 0.39; q_ = 9.6 if k % 2 else 7.6; x, z = math.sin(a) * q_, math.cos(a) * q_; L = (11.5, 6.5, 9.0, 7.5, 12.5, 6.0, 10.0, 8.0)[k]
        CI.rbox(body, (x - 1.7, 18.6, z - 1.7), (x + 1.7, 19.6 + L, z + 1.7), dark if k % 2 else steel, bevel=0.4); CI.cbox(body, (x, 19.8 + L, z), (4.2, 1.1, 4.2), gold); CI.cbox(body, (x, 21.2 + L, z), (1.4, 2.6, 1.4), steel); CI.cbox(body, (x, 23.0 + L, z), (0.8, 1.6, 0.8), dark)
        for j in range(int(L // 2.6)): CI.cbox(body, (x + math.sin(a) * 1.5, 21.4 + j * 2.6, z + math.cos(a) * 1.5), (1.2, 1.5, 1.2), fire if (j + k) % 3 else blue)
    # two thin rings of gold turning about it
    for i, (rr, tilt, sp) in enumerate(((19.8, 0.34, 0.012), (21.8, -0.42, -0.009))):
        rb = r.bone('ring%d' % (i + 1), root, tuple(C0), anim='spin', speed=sp, cast=0.0, rot=(tilt, 0, tilt * 0.6)); n = 28
        for k in range(n):
            a = 2 * math.pi * k / n; q = C0 + V(math.cos(a) * rr, 0, math.sin(a) * rr); L = 2 * math.pi * rr / n * 0.98; CI.cbox(rb, tuple(q), (0.8, 1.3, L) if k % 7 else (2.4, 3.0, L * 0.8), gold if k % 7 else silver, rot=(0, -a, 0)); k % 7 == 0 and CI.cbox(rb, tuple(C0 + V(math.cos(a) * (rr + 1.0), 0, math.sin(a) * (rr + 1.0))), (0.9, 1.4, 1.4), blue, rot=(0, -a, 0))
    # six workshops: a square house of works, hearths in its sides, a burner under it, a crate on a chain, sparks and smoke
    for k in range(6):
        a = k * math.pi / 3 + 0.3; x, y, z = math.cos(a) * 28.5, 0.0 + (k % 3) * 9.0, math.sin(a) * 28.5; b = r.bone('orb%d' % (k + 1), root, tuple(C0), anim='spin', speed=0.012 + 0.003 * (k % 3), cast=0.0)
        CI.rbox(b, (x - 3.0, y - 2.8, z - 3.0), (x + 3.0, y + 2.6, z + 3.0), dark, bevel=0.5); CI.cbox(b, (x, y - 3.0, z), (6.8, 1.2, 6.8), silver); CI.cbox(b, (x, y + 2.8, z), (6.4, 0.9, 6.4), gold)
        for ax in range(4): u, v = math.sin(ax * math.pi / 2), math.cos(ax * math.pi / 2); CI.cbox(b, (x + u * 2.9, y - 0.2, z + v * 2.9), (3.4 if v else 0.7, 3.0, 3.4 if u else 0.7), fire if (ax + k) % 3 else blue); CI.cbox(b, (x + u * 3.1, y - 0.2, z + v * 3.1), (0.5 if v else 0.7, 3.2, 0.5 if u else 0.7), dark)
        CI.cbox(b, (x, y + 4.0, z), (2.8, 2.0, 2.8), dark); CI.cbox(b, (x, y + 5.0, z), (1.8, 1.0, 1.8), fire); CI.cbox(b, (x + 1.8, y - 4.4, z + 1.2), (1.8, 2.4, 1.8), steel); CI.cbox(b, (x + 1.8, y - 6.0, z + 1.2), (1.2, 1.2, 1.2), fire)
        for j in range(3): CI.cbox(b, (x + 2.2 + j * 0.7, y - 7.6 - j * 1.5, z + 1.2 + j * 0.3), (1.1 - j * 0.15,) * 3, smoke, rot=(0.3 * j, 0.5 * j, 0))
        e = 1 if k % 2 else -1; link(b, [(x + e * 3.0, y + 1.6, z), (x + e * 4.6, y + 2.6, z), (x + e * 5.6, y + 4.4, z)], 0.8, steel, step=1.0); CI.cbox(b, (x + e * 5.8, y + 6.4, z), (3.6, 3.6, 3.6), crate)
    r.height = 24.0 + 15.0
    return r
