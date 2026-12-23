"""(r113, the user: "人間じゃないタイプはもうちょい見た目をイラストに近づけて") a second pass at those furthest from the sheets: how the sheets draw them,
not only what: fur and feathers in square bars, light in clean cut blades, horns and mountains in stepped blocks. Laid over creatures_sheet's."""
import math
import numpy as np
import creatures_ia as CI
import creatures_sheet as CS
from paint import M
from voxkit import V, C, vox, crys, link, round_link, shard, plume, ball, carve, el, cap, path, bx, su, mirror, field, tile, blend, grad3, cracks, vnoise
from creatures_sheet import rig, unit, lantern, R3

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
    carve(body, trunk, (-17, -34, -30), (17, 0, 38), 1.5, coat)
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
            o = V(s * rx, y + rng.uniform(-1, 1), zc + c * rz); d = unit(V(s * out * 1.2, 1.0 - 0.55 * (i < 2), c * out + (0.25 if i < 3 else 0.0))); LL = L * rng.uniform(0.8, 1.25)
            m = tufts[3 if (k * 5 + i * 3) % 11 == 0 else 4 if (k * 3 + i * 5) % 13 == 0 else (k + i * 2) % 3]; bar(lk[(k + i) % 9], o, d, LL, 3.7, 2.0, m, face=(s, 0.12, c))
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
        carve(head, horn, (min(sx * 2, sx * 36), -83, -54), (max(sx * 2, sx * 36), -46, -12), 1.7, antler)
        for j, (x, y, z, L) in enumerate(((22, -61, -49, 5.5), (15, -56.6, -40, 3.6), (31, -63, -28, 6.5))): cb = r.bone('charm%d' % (j if sx < 0 else j + 3), head, (sx * x, y, z), anim='hair', amp=0.08, speed=0.06, phase=j + sx, drag=0.1); lantern(cb, (sx * x, y, z), L, gold, glass, 1.5)
        for x, y, z, L in ((20, -59.6, -22.6, 5.0), (26, -61, -24, 3.4)): lantern(head, (sx * x, y, z), L, gold, glass, 1.3)
    CI.cbox(head, (0, -48.0, -36.0), (13.6, 2.8, 5.4), gold, rot=(-0.35, 0, 0)); [CI.cbox(head, (x, -51.2 - 1.6 * (abs(x) < 4), -36.6), (2.0, 5.4 + 2.2 * (abs(x) < 4), 2.0), gold) for x in (-6, -3, 3, 6)]; CI.cbox(head, (0, -49.6, -39.2), (4.6, 5.8, 1.8), gold, rot=(-0.2, 0, 0)); CI.cbox(head, (0, -49.6, -40.0), (2.6, 3.8, 1.4), crys('#4fc0d8', '#d8fbff', lit=0.32), rot=(-0.2, 0, 0))
    jaw = r.bone('jaw', head, (0, -35, -34), rot=(0.02, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-3.2, -36.2, -46), (3.2, -33.2, -34), 1.2), el(P, (0, -34, -33), (6, 3, 4)), 1.4), (-8, -37, -48), (8, -29, -28), 1.0, fur)
    for k in range(5): x = (k - 2) * 1.5; bar(jaw, (x, -33.4, -44.6 + abs(x) * 0.5), (0, 1, 0.05), 7.6 - abs(x) * 0.9, 1.7, 1.2, vox('#c8c6c0', grad=[(0, '#e4e0d6'), (1, '#a8b0b4')], amp=0.1))
    # legs: scaled outside above, white below, two broad rings of gold; paws with square dark claws
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, J, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', [V(sx * 10.6, -14, -15), V(sx * 12.0, 3, -15), V(sx * 12.0, 19, -17)], (7.4, 5.8, 5.0)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', [V(sx * 9.4, -12, 25), V(sx * 11.4, 2.5, 19), V(sx * 11.4, 19, 26)], (9.0, 5.6, 4.4))):
            up = r.bone(nm, body, tuple(J[0]), anim=an); carve(up, lambda P: cap(P, J[0], J[1], w[0], w[1]), tuple(np.minimum(J[0], J[1]) - 10), tuple(np.maximum(J[0], J[1]) + 10), 1.5, shank, hide=lambda P: trunk(P) < -2); low = r.bone(nm + '_low', up, tuple(J[1]), anim='knee'); F = V(J[2][0], 21.4, J[2][2] - 2.6)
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
