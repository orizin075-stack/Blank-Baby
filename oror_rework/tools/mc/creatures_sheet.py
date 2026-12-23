"""(r113, the user: "人以外のモブも工夫して作り直して") the ten gods who are no people and the four familiars, built again after the user's own
sheets (04 06 07 15 16 17 18 21 22 29) and the texts: where the two differ the text holds, as the user has said (Mels a clear slime,
Hephaistos white silver and dull gold lit blue). Bones keep their names: the techniques and the walk play on them.
Model space: pixels, y down (the ground y = 24), the front is -z.
"""
import math
import numpy as np
import creatures_ia as CI
from paint import M
from rig import rot_zyx
from voxkit import V, C, vox, crys, link, round_link, shard, plume, loft, ball, carve, el, cap, path, bx, su, mirror, field, tile, blend, grad3, cracks, vnoise, _hash

RECIPES = {}
R3 = lambda a, b=0.0, c=0.0: rot_zyx(a, b, c)


def recipe(fn):
    RECIPES[fn.__name__] = fn
    return fn


def unit(v): return v / np.linalg.norm(v)


def rig(key, td=2):
    r = CI.rig(key, td=td); r.palette = True
    return r


def lantern(bone, at, drop, gold, light, s=1.0):
    """A charm on a chain."""
    x, y, z = at
    for k in range(max(1, int(drop / (1.1 * s)))): CI.cbox(bone, (x, y + (k + 0.5) * 1.1 * s, z), (0.45 * s, 0.7 * s, 0.45 * s), gold, rot=(0, 0.785 * (k % 2), 0))
    y += drop
    CI.cbox(bone, (x, y + 0.2 * s, z), (1.5 * s, 0.5 * s, 1.5 * s), gold); CI.cbox(bone, (x, y + 1.5 * s, z), (1.0 * s, 2.2 * s, 1.0 * s), light); CI.cbox(bone, (x, y + 2.8 * s, z), (1.3 * s, 0.4 * s, 1.3 * s), gold)


# ================================================================================================================ Mels
@recipe
def mels():
    """(the user: "メルスはスライムだから普段は球体で一瞬だけそれらの触手や武器をはやして攻撃してくる感じに") a clear ball with a crystal core
    and nothing else. The pod_* bones are what it draws out of itself for the instant of a blow, each after its technique's text:
    the game keeps them at nothing until then (client/MelsShape.java). They reach forward (-z) from the ball's skin."""
    r = rig('mels'); r.translucent = True
    gel = dict(vox('#e6f0ff', ys=[(7, '#ffffff'), (13, '#e2ecff'), (19, '#c0d2fb'), (24, '#a9b8f4')], yj=1.0, amp=0.04, sc=5.0, edge=0.15, seed=3), alpha=104)
    inner = dict(vox('#bcd0ff', ys=[(9, '#d8ecff'), (22, '#9ab4f4')], yj=1.0, amp=0.05, sc=2.5, edge=0.1, seed=5), alpha=56)
    limb = lambda *g: dict(vox('#c4ccff', grad=list(g) if g else [(0, '#c3d2ff'), (0.5, '#cfc9fa'), (1, '#f4f7ff')], amp=0.12, seed=9), alpha=178)
    hard = lambda *g: dict(vox('#e6ebff', grad=list(g) if g else [(0, '#c6cffa'), (1, '#ffffff')], amp=0.12, seed=10), alpha=236)
    shine = dict(vox('#ffffff', lit=0.6), alpha=235); ring = dict(vox('#e9d9a6', amp=0.2, rim='#fff2c8'), alpha=235); edge = crys('#c6ccff', '#dfe6ff', '#ffffff', lit=0.3, clear=0.92)
    root = r.bone('root', None, (0, 24, 0), anim='root'); C = V(0, 15.4, 0); body = r.bone('body', root, tuple(C), anim='liquid', amp=0.05)
    ripple = lambda P: 0.12 * np.sin(P[..., 1] * 0.9 + np.arctan2(P[..., 2], P[..., 0]) * 2)
    carve(body, lambda P: el(P, tuple(C), (8.6, 8.5, 8.6)) + ripple(P), (-10, 6, -10), (10, 24, 10), 1.0, gel); carve(body, lambda P: el(P, tuple(C + V(0, 0.4, 0)), (5.4, 5.2, 5.4)) + 0.6 * np.sin(P[..., 0] * 1.1) * np.sin(P[..., 1] * 0.9), (-8, 8, -8), (8, 23, 8), 1.0, inner)
    for x, y, z, w, h in ((-3.0, 9.6, -7.1, 2.6, 0.9), (-5.0, 11.2, -6.9, 1.0, 1.8), (4.2, 19.6, -7.2, 1.6, 0.6)): CI.cbox(body, (x, y, z), (w, h, 0.25), shine)
    core = r.bone('core', body, tuple(C), anim='pulse', amp=0.06, speed=0.06); CI.cbox(core, tuple(C), (3.4, 3.4, 3.4), crys('#5ac8ff', '#a8ecff', lit=0.4), rot=(0.6, 0.785, 0))
    for q in ((5.0, 1.5, 1.5), (1.5, 5.0, 1.5), (1.5, 1.5, 5.0)): CI.cbox(core, tuple(C), q, crys('#ffe9a8', '#fff8dc', lit=0.4))
    def pod(name, at): return r.bone('pod_' + name, body, tuple(V(*at)), anim='none')
    def arm(b, pts, w0, w1, step=3.0, m=None): round_link(b, pts, (w0, w1), m or limb(), step=step, bevel=0.22)
    def band(b, p, d, w): p, d = V(*p), unit(V(*d)); CI.seg(b, tuple(p - d * 0.5), tuple(p + d * 0.5), w, w, ring, up=(0, 1, 0.01))
    def fist(b, f, s=1.0, sx=1):
        f = V(*f); CI.rbox(b, tuple(f - 3.0 * s), tuple(f + 3.0 * s), hard(), bevel=0.8 * s)
        for j in range(4): CI.rbox(b, tuple(f + V(-3.0 + j * 1.52, -2.3, -4.2) * s), tuple(f + V(-1.62 + j * 1.52, 1.0, -2.6) * s), hard((0, '#eef1ff'), (1, '#ffffff')), bevel=0.3 * s)
        CI.rbox(b, tuple(f + V(-sx * 3.8 - 0.9, -0.9, -2.8) * s), tuple(f + V(-sx * 3.8 + 0.9, 0.9, 0.8) * s), hard(), bevel=0.3 * s)
    def palm(b, f, s=1.0, sx=1):
        f = V(*f); CI.rbox(b, tuple(f + V(-2.8, -3.0, -0.9) * s), tuple(f + V(2.8, 2.8, 0.9) * s), hard(), bevel=0.5 * s)
        for j in range(4): link(b, [f + V(-2.1 + j * 1.4, -2.6, 0) * s, f + V((-2.1 + j * 1.4) * 1.25, -5.0, -0.5) * s, f + V((-2.1 + j * 1.4) * 1.3, -6.8, -1.5) * s], (1.25 * s, 0.8 * s), hard((0, '#dfe5ff'), (1, '#ffffff')))
        link(b, [f + V(-sx * 2.4, 0.8, 0) * s, f + V(-sx * 4.4, -1.0, -0.8) * s], (1.4 * s, 0.9 * s), hard())
    for nm, sx in (('fist_r', -1), ('fist_l', 1)): b = pod(nm, (sx * 4, 15, -5)); arm(b, [(sx * 4, 15, -4), (sx * 6.5, 14.6, -14), (sx * 4.0, 14.4, -29)], 3.6, 3.0); band(b, (sx * 4.2, 14.4, -27), (-sx * 0.2, 0, -1), 4.6); fist(b, (sx * 3.6, 14.4, -32), 1.15, sx)
    for i, (sx, y) in enumerate(((-1, 9.6), (1, 9.6), (-1, 19.4), (1, 19.4))): b = pod('palm%d' % (i + 1), (sx * 5, y, -4)); dy = -4 if y < 15 else 2; arm(b, [(sx * 5, y, -3), (sx * 11, y + dy, -12), (sx * 7.5, y + dy * 0.7, -24)], 3.0, 2.2); band(b, (sx * 7.7, y + dy * 0.7, -23), (-sx * 0.25, 0, -1), 3.6); palm(b, (sx * 7.4, y + dy * 0.7, -26), 1.0, sx)
    b = pod('spear', (0, 13, -5)); arm(b, [(0, 13, -4), (-2.0, 12.6, -14), (0, 13, -24)], 3.2, 2.0); link(b, [(0, 13, -20), (0, 13, -56)], 1.5, limb((0, '#b7c2f8'), (1, '#e6eaff')), step=6); [band(b, (0, 13, z), (0, 0, -1), 2.4) for z in (-24, -40, -56)]; shard(b, (0, 13, -56), (0, 13, -72), 3.6, edge, d=1.2, up=(0, 1, 0)); shard(b, (0, 13, -56.4), (0, 13, -63), 2.4, edge, d=2.4, up=(0, 1, 0))
    b = pod('staff', (0, 14, -5)); arm(b, [(0, 14, -4), (2.4, 14.6, -12), (0, 14, -22)], 3.4, 2.4); link(b, [(0, 14, -18), (0, 14, -64)], 2.0, limb((0, '#b7c2f8'), (1, '#e6eaff')), step=6); [band(b, (0, 14, z), (0, 0, -1), 3.0) for z in (-22, -36, -50)]; CI.rbox(b, (-1.9, 12.1, -68), (1.9, 15.9, -60), hard(), bevel=0.5)
    b = pod('sword', (0, 14, -5)); arm(b, [(0, 14, -4), (3.0, 13.4, -12), (0, 14, -21)], 3.4, 2.4); CI.box(b, (-5.0, 13.3, -24.4), (5.0, 14.7, -22.6), ring); link(b, [(0, 14, -24), (0, 14, -50)], 4.2, edge, d=1.0, up=(0, 1, 0), step=9, ext=0); shard(b, (0, 14, -50), (0, 14, -62), 4.2, edge, d=1.0, up=(0, 1, 0))
    b = pod('glaive', tuple(C)); link(b, [(-40, 15.4, 0), (40, 15.4, 0)], 1.8, limb((0, '#e6eaff'), (0.5, '#b7c2f8'), (1, '#e6eaff')), step=8); [band(b, (x, 15.4, 0), (1, 0, 0), 2.8) for x in (-40, -20, 20, 40)]
    for sx in (-1, 1):
        for t0, t1, w, o in ((0, 6, 4.4, 0.0), (6, 11, 5.2, -1.2), (11, 15.5, 3.8, -2.8), (15.5, 19, 2.0, -4.6)): CI.seg(b, (sx * (40 + t0), 15.4, sx * o), (sx * (40 + t1), 15.4, sx * (o - 1.0)), w, 1.0, dict(edge, t0=t0 / 19, t1=t1 / 19), up=(0, 1, 0))
    for i, (x, y, bend) in enumerate(((-5, 18.5, -9), (5, 18.5, 9), (0, 10, 6), (-6, 12, -13), (6, 12, 13))):
        b = pod('lash%d' % (i + 1), (x, y, -4)); P = [V(x, y, -3), V(x + bend * 0.7, y - 1.5, -14), V(x + bend, y + 1.0, -27), V(x + bend * 0.5, y - 0.8, -40), V(x * 0.4 - bend * 0.15, y * 0.6 + 6.0, -53)]; arm(b, P, 3.2, 1.0, step=3.2)
        for j in (1, 2, 3): band(b, P[j], P[j + 1] - P[j - 1], 3.5 - j * 0.5)
        shard(b, P[-1], P[-1] + unit(P[-1] - P[-2]) * 5, 1.8, edge)
    b = pod('shield', (0, 15, -8)); arm(b, [(0, 15, -6), (0, 15, -15)], 4.4, 3.0)
    for hw, y0, y1 in ((9.0, 6.0, 20.0), (7.0, 3.6, 24.0), (4.6, 24.0, 28.0), (2.0, 28.0, 31.0)): CI.box(b, (-hw, y0, -17.2), (hw, y1, -15.6), limb((0, '#c4cffb'), (0.5, '#dad6fc'), (1, '#f2f5ff')))
    CI.cbox(b, (0, 14, -17.6), (6, 6, 1.6), ring, rot=(0, 0, 0.785)); CI.cbox(b, (0, 14, -18.4), (3, 3, 1.4), crys('#6ad0ff', '#dff6ff', lit=0.4), rot=(0, 0, 0.785))
    rng = np.random.default_rng(14)
    for g in range(4):                                                                       # a hundred small fists, in four bursts
        b = pod('burst%d' % (g + 1), tuple(C))
        for k in range(9):
            a = 2 * math.pi * (k + g * 0.25) / 9 + rng.uniform(-0.2, 0.2); h = rng.uniform(-0.75, 0.75) + (0.1 if g % 2 else -0.1); d = unit(V(math.sin(a) * 1.0, h, -abs(math.cos(a)) * 1.5 if k % 3 else math.cos(a))); L = rng.uniform(19, 27)
            link(b, [C + d * 6, C + d * L], (1.9, 1.4), limb(), step=5); f = C + d * (L + 1.6); CI.rbox(b, tuple(f - 1.9), tuple(f + 1.9), hard(), bevel=0.5)
    b = pod('drop', (0, 15, -6)); link(b, [(0, 15, -5), (0.6, 14.4, -18), (-0.4, 15.4, -32), (0, 15, -46)], (2.2, 0.5), limb(), step=3); ball(b, (0, 15, -48), 1.7, hard(), step=1.1)
    # ---------------------------------------------------------------- the surprises (waza_extra.json; MelsShape.surprise plays them)
    for nm, off, tilt in (('blades_a', 0.0, 0.0), ('blades_b', 0.785, 0.0), ('blades_c', 0.4, 0.0)):                # twelve swords in three wheels
        b = pod(nm, tuple(C))
        for k in range(4):
            a = off + k * math.pi / 2; d = V(math.sin(a), 0, -math.cos(a)); q = unit(np.cross(d, V(0, 1, 0)))
            link(b, [C + d * 6, C + d * 15], (2.4, 1.8), limb(), step=4); CI.seg(b, tuple(C + d * 15.4 - q * 0), tuple(C + d * 16.8), 6.4, 1.6, ring, up=(0, 1, 0)); link(b, [C + d * 16.6, C + d * 38], 4.0, edge, d=1.0, up=(0, 1, 0), step=7, ext=0); shard(b, C + d * 38, C + d * 48, 4.0, edge, d=1.0, up=(0, 1, 0))
    for i, (x, y) in enumerate(((-5.5, 10), (5.5, 10), (-7.5, 16), (7.5, 16), (-5, 21), (5, 21), (0, 7))):         # seven spears, loosed one by one
        b = pod('spear%d' % (i + 1), (x, y, -4)); link(b, [(x, y, -3), (x, y, -54)], (1.9, 1.3), limb((0, '#b7c2f8'), (1, '#e6eaff')), step=7); [band(b, (x, y, z), (0, 0, -1), 2.2) for z in (-18, -36, -54)]; shard(b, (x, y, -54), (x, y, -68), 3.0, edge, d=1.1, up=(0, 1, 0)); shard(b, (x, y, -54), (x, y, -60), 2.0, edge, d=2.0)
    b = pod('urchin', tuple(C)); g = math.pi * (3 - math.sqrt(5))
    for k in range(64): y = 1 - (k + 0.5) / 32; q = math.sqrt(1 - y * y); d = V(math.cos(g * k) * q, y, math.sin(g * k) * q); shard(b, C + d * 7.4, C + d * (20 + (k * 7) % 5), 1.7, edge)
    b = pod('roots', (0, 20, 0))
    for k in range(5): a = k * 1.257; d = V(math.cos(a), 0, math.sin(a)); link(b, [V(0, 18, 0) + d * 5, V(0, 13, 0) + d * 13, V(0, 17, 0) + d * 19, V(0, 28, 0) + d * 20], (3.0, 1.8), limb(), step=3); CI.cbox(b, tuple(V(0, 23.6, 0) + d * 20), (5, 0.8, 5), hard(), rot=(0, a, 0))
    b = pod('saw', tuple(C))                                                                                     # a saw on its edge
    for k in range(18):
        a = k * math.pi / 9; d = V(0, math.cos(a), math.sin(a)); q = V(0, -math.sin(a), math.cos(a)); CI.seg(b, tuple(C + d * 6), tuple(C + d * 12.4), 4.6, 1.6, limb((0, '#c3ccfb'), (1, '#e9edff')), up=(1, 0, 0)); shard(b, C + d * 11.8 - q * 0.6, C + d * 16.4 + q * 2.4, 3.0, edge, d=1.2, up=(1, 0, 0))
    for rr, w in ((9.6, 2.2), (5.0, 2.8)):
        for k in range(18): a = k * math.pi / 9; CI.cbox(b, tuple(C + V(0, math.cos(a), math.sin(a)) * rr), (w, 1.0, rr * 0.36), ring, rot=(a, 0, 0))
    b = pod('jack', (0, 14, -5)); red = dict(vox('#ff9aa8', grad=[(0, '#ff7f92'), (1, '#ffd0d6')], amp=0.12), alpha=232)      # the glove on its spring
    for k in range(40): a = k * 0.72; CI.cbox(b, (math.cos(a) * 2.6, 14 + math.sin(a) * 2.6, -6 - k * 0.86), (1.5, 1.5, 1.5), hard(), rot=(0, 0, a))
    ball(b, (0, 14, -45), 6.0, red, step=2.0); CI.rbox(b, (-4.2, 10.0, -53), (4.2, 18.0, -44), red, bevel=1.6); CI.rbox(b, (3.4, 9.6, -48), (7.0, 13.4, -41.6), red, bevel=0.8); CI.rbox(b, (-4.4, 9.8, -40.4), (4.4, 18.2, -37.6), dict(vox('#ffffff'), alpha=240), bevel=0.8)
    gd = dict(vox('#ffe27a', grad=[(0, '#fff3b8'), (1, '#ffcf4a')], lit=0.35), alpha=245); b = pod('mark_q', (0, 2, 0)); QX = ((-2, -10, 4, 2), (-4, -8, 2, 2), (2, -8, 2, 4), (0, -4, 2, 2), (-1, -2, 2, 2), (-1, 2, 2, 2))
    for x, y, w, h in QX: CI.box(b, (x, y - 2, -1), (x + w, y - 2 + h, 1), gd)
    b = pod('mark_e', (0, 2, 0)); CI.box(b, (-1.4, -13, -1.2), (1.4, -3.4, 1.2), gd); CI.box(b, (-1.2, -1.6, -1.2), (1.2, 0.8, 1.2), gd)
    for nm, sy in (('jaw_up', -1), ('jaw_lo', 1)):                                                               # it opens, and is all mouth
        b = pod(nm, (0, 15.4, 8)); y = 15.4
        for z0, z1, hw, h in ((8, 0, 9, 6.5), (0, -10, 12, 8.0), (-10, -18, 11, 7.0), (-18, -24, 8, 5.0)): CI.box(b, (-hw, y, z1), (hw, y + sy * h, z0), limb((0, '#cdd6ff'), (1, '#dfe4ff'))); CI.box(b, (-hw + 1.4, y - sy * 0.3, z1), (hw - 1.4, y + sy * 0.4, z0), dict(vox('#ff9fb4', amp=0.12), alpha=225))
        for z, hw in ((-2, 10.6), (-7, 10.8), (-12, 9.8), (-17, 9.2)):
            for sx in (-1, 1): shard(b, (sx * hw, y + sy * 0.4, z), (sx * (hw - 0.6), y - sy * 5.2, z), 2.6, edge)
        for x in (-6, -2, 2, 6): shard(b, (x, y + sy * 0.4, -22.6), (x, y - sy * 6.4, -23.4), 2.8, edge)
    b = pod('hammer', tuple(C)); link(b, [C + V(0, 0, -5), C + V(0, 0, -34)], (3.4, 2.8), limb((0, '#b7c2f8'), (1, '#e6eaff')), step=6); [band(b, tuple(C + V(0, 0, z)), (0, 0, -1), 4.4) for z in (-10, -20, -29)]
    CI.rbox(b, tuple(C + V(-7.5, -13, -46)), tuple(C + V(7.5, 13, -31)), hard((0, '#cdd5ff'), (1, '#ffffff')), bevel=1.6)
    for y in (-10.4, 10.4): CI.rbox(b, tuple(C + V(-8.3, y - 1.4, -46.8)), tuple(C + V(8.3, y + 1.4, -30.2)), ring, bevel=0.6)
    for nm, sx in (('shear_r', -1), ('shear_l', 1)):                                                             # great scissors
        b = pod(nm, (sx * 2.0, 15.4, -6)); y = 15.4 + sx * 0.8; link(b, [(sx * 2, y, -5), (sx * 3.6, y, -18)], (3.6, 3.2), limb(), step=4); CI.cbox(b, (sx * 1.6, y, -19), (5.4, 2.2, 5.4), ring, rot=(0, 0.785, 0))
        for z0, z1, w, x in ((-19, -30, 6.0, 1.8), (-30, -42, 6.6, 1.6), (-42, -52, 5.0, 1.0), (-52, -60, 2.8, 0.4)): CI.box(b, (sx * x - w / 2, y - 0.6, z1), (sx * x + w / 2, y + 0.6, z0), dict(edge, t0=(-19 - z0) / 41, t1=(-19 - z1) / 41))
    for i in range(4):                                                                                           # false balls: no core in them
        b = pod('decoy%d' % (i + 1), tuple(C)); carve(b, lambda P: el(P, tuple(C), (8.0, 8.0, 8.0)), (-9, 6, -9), (9, 24, 9), 1.5, gel)
        for x, y, z, w, h in ((-3.0, 9.8, -6.8, 2.6, 0.9), (-5.0, 11.4, -6.6, 1.0, 1.8)): CI.cbox(b, (x, y, z), (w, h, 0.25), shine)
    b = pod('parasol', (0, 15.4, -7)); link(b, [(0, 15.4, -6), (0, 15.4, -26)], (2.4, 1.6), limb(), step=5)       # an umbrella of water
    for k in range(12):
        a = k * math.pi / 6; d = V(math.cos(a), math.sin(a), 0)
        for r0, r1, z0, z1 in ((0, 8, -26, -24.6), (8, 15, -24.6, -20.6), (15, 20, -20.6, -14.6)): CI.seg(b, tuple(V(0, 15.4, z0) + d * r0), tuple(V(0, 15.4, z1) + d * r1), (r1 + 1) * 0.54, 0.7, limb((0, '#e2e8ff'), (1, '#b9c4fa')) if k % 2 else hard((0, '#ffffff'), (1, '#cdd8ff')), up=(0, 0, -1))
        CI.cbox(b, tuple(V(0, 15.4, -14) + d * 20.4), (1.6, 1.6, 1.6), ring, rot=(0, 0, a))
    shard(b, (0, 15.4, -26), (0, 15.4, -33), 2.0, edge)
    for nm, sx in (('twin1', -1), ('twin2', 1)):                                              # its body in three
        b = pod(nm, tuple(C)); c = C + V(sx * 25, 1.6, -11); carve(b, lambda P: el(P, tuple(c), (6.6, 6.6, 6.6)), tuple(c - 8), tuple(c + 8), 1.0, gel); CI.cbox(b, tuple(c), (2.6, 2.6, 2.6), crys('#5ac8ff', '#a8ecff', lit=0.4), rot=(0.6, 0.785, 0)); link(b, [C + V(sx * 6, 0.6, -2), c - V(sx * 5, 0, -2)], (1.6, 1.0), limb(), step=3)
    r.height = 17.0
    return r


# ========================================================================================================== Hephaistos
@recipe
def hephaistos():
    r = rig('hephaistos')
    silver = vox('#c9ced8', amp=0.14, sc=5, mix=[('#e6eaf0', 0.3, 4.0), ('#a8aebc', 0.3, 3.0)], inset=True, circuit='#7fd8ff', seed=2)
    panel = vox('#d6dae2', amp=0.12, sc=5, mix=[('#eef1f5', 0.35, 4.0)], rim='#a98f4e', inset=True, seed=4)
    gold = vox('#b99a52', amp=0.18, sc=3, mix=[('#dcc27c', 0.35, 2.4), ('#8a6f38', 0.3, 2.0)], seed=6)
    dark = vox('#3a3e4a', amp=0.2, sc=3, mix=[('#565c6c', 0.35, 2.0), ('#23262f', 0.3, 2.6)], seed=8)
    pipe = vox('#6d7282', amp=0.16, mix=[('#8f96a8', 0.4, 2.0)], seed=9)
    blue = vox('#8fe0ff', amp=0.22, sc=2, mix=[('#e8fbff', 0.4, 1.6)], lit=0.45, edge=0)
    fire = vox('#ff9a3c', amp=0.25, sc=1.6, mix=[('#ffe08a', 0.4, 1.4), ('#e4602a', 0.3, 1.6)], lit=0.45, edge=0)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=1.5, speed=0.05)
    body = r.bone('body', root, (0, 10, 0), anim='breath')
    C = V(0, 10, 0); R = 12.0
    ball(body, tuple(C + V(0, 0, 1.5)), R - 2.2, dark, step=3.2)
    # the workings between the plates: lit bars and pipes standing round it
    for k in range(12):
        a = (k + 0.5) * math.pi / 6; x, z = math.sin(a), -math.cos(a)
        if z < -0.72: continue
        for y, h, m, w in ((10, 13, pipe, 1.5), (10, 9, blue, 0.8)):
            q = C + V(x * (R - (1.2 if m is pipe else 0.6)), 0, z * (R - (1.2 if m is pipe else 0.6))); CI.cbox(body, (q[0] + (0.9 * math.cos(a) if m is blue else 0), y, q[2] + (0.9 * math.sin(a) if m is blue else 0)), (w, h, w), m, rot=(0, -a, 0))
    # the armour: petals of three plates from pole to pole, folded back round the open front
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; ox = math.sin(a); oz = -math.cos(a); front = oz < -0.6
        for lat, h, w, m in ((-0.98, 6.0, 5.4, panel), (-0.42, 6.8, 7.8, silver), (0.18, 6.8, 8.4, panel), (0.76, 6.4, 6.6, silver)):
            rr = R + (0.9 if m is silver else 0.4) + (1.6 if front else 0); aa = a + (0.24 * np.sign(ox) if front else 0)
            q = C + V(math.sin(aa) * rr * math.cos(lat), rr * math.sin(lat), -math.cos(aa) * rr * math.cos(lat))
            CI.cbox(body, tuple(q), (w, h, 1.9), m, rot=(lat, -aa, 0)); n = unit(q - C)
            if m is silver: CI.cbox(body, tuple(q + n * 1.0), (w * 0.46, h * 0.4, 0.9), gold, rot=(lat, -aa, 0)); CI.cbox(body, tuple(q + n * 1.4), (w * 0.24, h * 0.2, 0.7), blue, rot=(lat, -aa, 0))
    # the crystal cube at its heart, in a frame of gold and steel
    core = r.bone('core', body, tuple(C), anim='pulse', amp=0.04, speed=0.08); q = C + V(0, 0, -6.6)
    CI.cbox(core, tuple(q), (7.2, 7.2, 7.2), crys('#7fd8ff', '#c8f2ff', '#f2fdff', lit=0.45), rot=(0.0, 0.785, 0)); CI.cbox(core, tuple(q), (4.0, 9.6, 4.0), crys('#bfeaff', '#ffffff', '#bfeaff', lit=0.5), rot=(0, 0.3, 0))
    for sx in (-1, 1):
        CI.box(body, (sx * 5.4 - 0.9, 3.0, -12.6), (sx * 5.4 + 0.9, 17.0, -9.0), dark); CI.box(body, (sx * 5.4 - 0.35, 4.2, -13.1), (sx * 5.4 + 0.35, 15.8, -12.5), blue)
        for y in (3.0, 10.0, 17.0): CI.cbox(body, (sx * 5.4, y, -11.2), (3.0, 2.0, 4.6), gold)
        for y in (4.8, 15.2): link(body, [(sx * 5.0, y, -11.4), (sx * 2.6, y + (1.2 if y < 10 else -1.2), -12.6)], (1.4, 0.8), pipe)      # the claws that hold it
    for y in (2.4, 17.6): CI.box(body, (-5.6, y - 1.1, -12.4), (5.6, y + 1.1, -8.6), dark); CI.box(body, (-3.4, y - 0.4, -12.8), (3.4, y + 0.4, -12.3), blue)
    # the tower above, the spire and the furnaces' chimneys below
    for y0, y1, w, m in ((-4.4, -2.0, 9.0, gold), (-7.4, -4.4, 6.4, silver), (-8.4, -7.4, 7.4, gold), (-12.0, -8.4, 4.0, dark), (-13.0, -12.0, 5.0, gold)): CI.rbox(body, (-w / 2, y0, -w / 2), (w / 2, y1, w / 2), m, bevel=0.6)
    for a in range(4): CI.cbox(body, (math.sin(a * math.pi / 2) * 2.0, -10.2, math.cos(a * math.pi / 2) * 2.0), (1.4, 2.0, 1.4), blue)
    shard(body, (0, -13, 0), (0, -18, 0), 1.6, crys('#8fe0ff', '#ffffff', lit=0.4))
    for y0, y1, w, m in ((21.4, 23.6, 9.6, gold), (23.6, 27.0, 6.8, silver), (27.0, 28.2, 7.6, gold), (28.2, 32.0, 4.6, dark), (32.0, 33.0, 5.2, gold), (33.0, 36.4, 2.8, silver)): CI.rbox(body, (-w / 2, y0, -w / 2), (w / 2, y1, w / 2), m, bevel=0.6)
    for a in range(4): CI.cbox(body, (math.sin(a * math.pi / 2) * 2.3, 30.0, math.cos(a * math.pi / 2) * 2.3), (1.6, 2.4, 1.6), fire)
    shard(body, (0, 36, 0), (0, 41, 0), 1.6, crys('#8fe0ff', '#ffffff', lit=0.4))
    for k in range(6):
        a = k * math.pi / 3 + 0.5; x, z = math.sin(a) * 7.0, math.cos(a) * 7.0; L = 5.0 + (k * 7 % 4)
        CI.rbox(body, (x - 1.3, 19.6, z - 1.3), (x + 1.3, 20.6 + L, z + 1.3), pipe, bevel=0.4); CI.cbox(body, (x, 20.6 + L, z), (3.2, 1.0, 3.2), gold); CI.cbox(body, (x, 21.6 + L, z), (1.5, 1.4, 1.5), fire if k % 2 else blue)
    # two great rings turning about it
    for i, (rr, tilt, sp) in enumerate(((17.2, 0.34, 0.012), (19.6, -0.42, -0.009))):
        rb = r.bone('ring%d' % (i + 1), root, tuple(C), anim='spin', speed=sp, cast=0.0, rot=(tilt, 0, tilt * 0.6)); n = 28
        for k in range(n):
            a = 2 * math.pi * k / n; q = C + V(math.cos(a) * rr, 0, math.sin(a) * rr); L = 2 * math.pi * rr / n * 0.98
            CI.cbox(rb, tuple(q), (0.9, 1.7 if k % 7 else 3.0, L), gold if k % 7 else silver, rot=(0, -a, 0))
            if k % 7 == 0: CI.cbox(rb, tuple(C + V(math.cos(a) * (rr + 0.6), 0, math.sin(a) * (rr + 0.6))), (0.8, 1.4, 1.4), blue, rot=(0, -a, 0))
    # the workshops: round machines with a hearth, an eye, a chimney, a crane's hook
    for k in range(6):
        a = k * math.pi / 3 + 0.3; x, y, z = math.cos(a) * 25.0, 3.0 + (k % 3) * 7.0, math.sin(a) * 25.0
        b = r.bone('orb%d' % (k + 1), root, tuple(C), anim='spin', speed=0.015 + 0.004 * (k % 3), cast=0.0)
        ball(b, (x, y, z), 2.9, silver if k % 2 else panel, step=1.5); CI.cbox(b, (x, y, z), (6.6, 1.0, 6.6), gold, rot=(0, 0.785, 0))
        CI.cbox(b, (x, y + 0.2, z - 2.9), (2.8, 2.6, 0.9), dark); CI.cbox(b, (x, y + 0.2, z - 3.3), (1.8, 1.6, 0.5), fire if k % 2 else blue); CI.cbox(b, (x, y + 0.2, z + 3.1), (1.8, 1.6, 0.5), fire if k % 2 else blue)
        CI.box(b, (x + 0.9, y - 5.4, z + 0.4), (x + 2.1, y - 2.0, z + 1.6), dark); CI.cbox(b, (x + 1.5, y - 5.6, z + 1.0), (1.8, 0.6, 1.8), gold)
        for j in range(3): CI.cbox(b, (x + 1.5 + j * 0.5, y - 6.8 - j * 1.3, z + 1.0 + j * 0.3), (1.0 - j * 0.2,) * 3, dict(vox('#d8d4d0', edge=0), alpha=150), rot=(0.3 * j, 0.5 * j, 0))
        link(b, [(x, y + 2.8, z), (x, y + 5.6, z)], 0.6, pipe); CI.cbox(b, (x, y + 6.4, z), (1.8, 1.8, 1.8), gold, rot=(0, 0.4, 0))
    r.height = 24.0 + 9.0
    return r


# =============================================================================================================== Chaos
@recipe
def chaos():
    r = rig('chaos'); rng = np.random.default_rng(41)
    mass = vox('#2a1f3c', amp=0.26, sc=3.5, mix=[('#4a2a78', 0.42, 3.4), ('#15101e', 0.4, 2.8), ('#6b3fae', 0.16, 2.0)], vein='#b26bff', vw=0.014, vt=0.6, vs=5, seed=1)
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
    for k in range(64):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-1, 1); q = V(math.cos(a) * math.sqrt(1 - b * b), b * 0.82, math.sin(a) * math.sqrt(1 - b * b) * 0.8); s = rng.uniform(2.6, 6.4)
        p = V(0, 6, 1) + q * rng.uniform(9, 13.5) * V(1.25, 1, 1)
        if p[2] < -6 and abs(p[0]) < 7 and p[1] < 11: continue
        CI.cbox(body, tuple(p), (s, s * rng.uniform(0.7, 1.2), s), mass if k % 3 else mass2, rot=tuple(rng.uniform(-0.35, 0.35, 3)) if k % 2 else None)
    for k in range(16):                                                                       # what hangs from it, drawn out
        x, z = rng.uniform(-9, 9), rng.uniform(-5, 7); L = rng.uniform(5, 14); link(body, [(x, 13, z), (x + rng.uniform(-1, 1), 13 + L, z)], (3.4, 0.9), mass if k % 2 else mass2, step=2.6)
    # the crystal at its heart in a jaw of broken arches
    for x, y, z, L, w, lean in ((0, 9, -10.5, 17, 4.4, 0.0), (-3.6, 9, -11, 11, 3.2, -0.3), (3.6, 9.5, -11, 11.5, 3.2, 0.28), (-1.6, 10, -13, 8, 2.4, -0.12), (2.0, 10.4, -13, 6.6, 2.2, 0.2), (6.0, 10, -9.6, 8, 2.4, 0.5), (-6.0, 10, -9.6, 7.6, 2.4, -0.5)):
        k = int(abs(x * 3)); d = unit(V(math.sin(lean), -math.cos(lean), -0.12)); shard(body, V(x, y, z), V(x, y, z) + d * L, w, rainbow(k), up=(0.7, 0, 0.7))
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
    for k in range(5): a = k * 2 * math.pi / 5 + 0.4; tower(orbit, (math.cos(a) * 25, 2 + 6 * math.sin(k * 2.2), math.sin(a) * 25), 1.05, ivory if k % 2 else black)
    for k in range(30): a = rng.uniform(0, 2 * math.pi); d = rng.uniform(17, 28); s = rng.uniform(1.0, 3.2); CI.cbox(orbit, (math.cos(a) * d, rng.uniform(-14, 26), math.sin(a) * d), (s,) * 3, mass if k % 2 else mass2, rot=tuple(rng.uniform(-1, 1, 3)))
    r.height = 24.0 + 15.0
    return r


# =============================================================================================================== Kurma
def toes(bone, at, n, w, L, h, mat, spread=1.0, curl=0.0):
    """Square claws at a foot's front."""
    x, y, z = at
    for k in range(n):
        q = x + (k - (n - 1) / 2) * w * 1.12 * spread; CI.box(bone, (q - w / 2, y - h, z - L * 0.62), (q + w / 2, y, z + 1.0), dict(mat, t0=0, t1=0.6)); CI.box(bone, (q - w * 0.4, y - h * 0.66, z - L), (q + w * 0.4, y, z - L * 0.6), dict(mat, t0=0.6, t1=1.0))


def pine(bone, x, y, z, s, m, trunk):
    CI.box(bone, (x - 0.6 * s, y - 2.4 * s, z - 0.6 * s), (x + 0.6 * s, y + 0.6, z + 0.6 * s), trunk)
    for k, (w, h) in enumerate(((5.2, 1.5), (4.0, 1.5), (2.8, 1.5), (1.4, 1.8))): q = y - (2.0 + k * 1.7) * s; CI.box(bone, (x - w * s / 2, q - h * s, z - w * s / 2), (x + w * s / 2, q + 0.2, z + w * s / 2), m)


@recipe
def kurma():
    r = rig('kurma', td=1); rng = np.random.default_rng(16)
    claw = vox('#cfc4ae', grad=[(0, '#b3a68f'), (0.6, '#d6ccb8'), (1, '#efe9da')], amp=0.14); stone = vox('#9a958a', amp=0.18, sc=4, mix=[('#b9b4a6', 0.35, 3.4), ('#6f6b62', 0.32, 2.6)], moss='#5f8a2e', mossy=0.5, seed=2)
    horn = vox('#d8ccb4', grad=[(0, '#a89a80'), (0.5, '#d3c7ae'), (1, '#f1ead9')], amp=0.14, vein='#59f0d0', vw=0.03, vs=4, vt=0.5, seed=3)
    vine = vox('#5d8f2c', grad=[(0, '#4a7425'), (1, '#86b83c')], amp=0.2, cut='ragged'); water = vox('#5ab0ee', grad=[(0, '#bfe6ff'), (0.3, '#4e9fe6'), (1, '#9ed4fb')], amp=0.24, sc=1.6, cut='ragged', lit=0.12)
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
    hull = lambda P: su(el(P, (0, -3, 8), (25, 15, 40)), cap(P, (0, -4, -20), (0, -8, -36), 15, 11), 6)
    carve(body, hull, (-27, -20, -48), (27, 14, 50), 2.0, [skin, sand], mats=lambda P: ((P[..., 1] > 1 + 0.06 * (P[..., 2] + 20)) & (np.abs(P[..., 0]) < 18) | (P[..., 2] < -30) & (P[..., 1] > -8) & (np.abs(P[..., 0]) < 9)), hide=lambda P: (P[..., 1] < -13) & (P[..., 2] > -26))
    # the rim of the shell: great cut stones, moss over them, vines from them
    n = 30
    for k in range(n):
        a = 2 * math.pi * k / n; x, z = math.sin(a) * 30.5, 8 - math.cos(a) * 45.0; yaw = math.atan2(math.sin(a) * 45.0, math.cos(a) * 30.5); L = 2 * math.pi * 38 / n * 1.02; h = 7.4 + (k % 3) * 0.9
        CI.cbox(body, (x, -10.4 - 1.2 * (k % 2) + 3.0 * math.cos(a), z), (L, h, 7.0), stone, rot=(0.42, -yaw, 0)); CI.cbox(body, (x * 0.93, -14.6 + 3.0 * math.cos(a), 8 + (z - 8) * 0.93), (L * 0.9, 3.6, 6.0), stone, rot=(0.2, -yaw, 0))
        for j in range(2):
            q = a + (j - 0.5) * 0.09; CI.cbox(body, (math.sin(q) * 32.6, -2.6 + 3.0 * math.cos(a) + (k * 5 + j * 3) % 5 * 0.7, 8 - math.cos(q) * 47.4), (2.2, 8.0 + (k * 7 + j) % 6, 0.0), vine, rot=(0, -yaw, 0))
    # the land on its back, as the world itself is made: hills, a snow peak and its shoulders, a tarn that spills over the rim
    peaks = ((-3, 4, 46, 23.0), (-13, -11, 30, 14.0), (10, -10, 26, 12.0), (-14, 21, 29, 14.0), (3, 32, 20, 11.0), (12, 6, 27, 11.0), (-20, 6, 20, 9.0))
    def land(x, z):
        P = np.stack([x, np.zeros_like(x), z], -1).astype(np.float32); h = 2.5 + 6 * vnoise(P, 11, 71) + 2.5 * vnoise(P, 4, 72)
        for px, pz, ph, pr in peaks: d = np.hypot(x - px, z - pz) / pr; h = np.maximum(h, ph * np.clip(1 - d, 0, 1) ** 1.25 * (0.8 + 0.4 * vnoise(P, 3.2, 73)))
        tarn = np.hypot((x - 14) / 9.0, (z - 26) / 7.5); h = np.where(tarn < 1, 7.0, np.where(tarn < 1.35, np.maximum(np.minimum(h, 10), 8.6), h)); e = np.sqrt((x / 28.5) ** 2 + ((z - 8) / 43.0) ** 2)
        return np.where(e < 1, h * np.clip((1.06 - e) * 5, 0.25, 1), -9)
    def ground(P, face, wn):
        h = -13 - P[..., 1]; hi = np.array(land(P[..., 0], P[..., 2])); rock = blend(tile(P, '#8b8a86'), '#b4b2ac', (vnoise(P, 3.0, 21) - 0.45) * 5); rock = blend(rock, '#605e5c', (vnoise(P, 2.4, 22) - 0.62) * 6)
        g = blend(tile(P, '#5f9a35'), '#83b548', (vnoise(P, 4, 23) - 0.5) * 5); g = blend(g, '#447a2c', (vnoise(P, 3, 24) - 0.62) * 6); dirt = blend(tile(P, '#80603c'), '#96734a', (wn - 0.5) * 2)
        steep = np.clip((h - 13 + 4 * (wn - .5) + 5 * (vnoise(P, 4, 26) - .5)) / 3, 0, 1); c = blend(g if face == 'top' else blend(dirt, g, (h > hi - 2.4 + (wn - 0.5)) * 1.0), rock, steep)
        return blend(c, '#f2f5fa', np.clip((h - (24 if face == 'top' else 29) + 6 * (vnoise(P, 3, 25) - 0.5) * 2) / 2.5, 0, 1))
    carve(body, lambda P: np.where((-13 - P[..., 1]) < land(P[..., 0], P[..., 2]), -1.0, 1.0), (-30, -65, -36), (30, -13, 52), 2.0, field(ground, '#6a9a3a', amp=0.18), hide=lambda P: P[..., 1] > -14)
    CI.box(body, (5.4, -20.4, 19), (22.6, -20.0, 33), vox('#4aa3e8', amp=0.2, sc=2, mix=[('#8fd0ff', 0.35, 1.8)], lit=0.12))
    for x, z, w, y0, y1, yaw in ((25.4, 24, 5.0, -21, 9, 1.35), (20.8, 34.6, 4.4, -21, 5, 0.9), (27.8, 16, 2.6, -14, 4, 1.4)): CI.box(body, (x - w / 2, y0, z), (x + w / 2, y1, z), water, rot=(0, -yaw + math.pi, 0), pivot=(x, 0, z))
    for y, x, z in ((-46, -1, -6.5), (-34, 3, -10.0)): CI.box(body, (x - 1.4, y, z - 0.4), (x + 1.4, y + 15, z - 0.4), water)
    for k in range(700):
        x, z = rng.uniform(-26, 26), rng.uniform(-31, 48); h = float(land(np.array([x]), np.array([z]))[0])
        if 2.0 < h < 14 and math.hypot((x - 14) / 11.5, (z - 26) / 10) > 1: pine(body, x, -13 - h + 0.6, z, rng.uniform(0.8, 1.35), leafs[k % 2], bark)
        if k > 150: break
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
        link(head, [(sx * 7, -27, -57), (sx * 11, -34, -52), (sx * 13, -42, -49.5), (sx * 12, -50, -51)], (5.4, 2.0), horn, step=3); link(head, [(sx * 11, -22, -55), (sx * 17, -26, -49), (sx * 22, -32, -46)], (4.4, 1.6), horn, step=3)
        link(head, [(sx * 11, -15, -56), (sx * 15.5, -14.5, -51), (sx * 18, -16.4, -46.6)], (3.4, 1.4), claw, step=3); shard(head, (sx * 5, -25.4, -72), (sx * 6.4, -30.4, -69.4), 2.4, claw)
        for k in range(5): CI.box(head, (sx * (3 + k * 2.0) - 1.3, -10.8 - (k > 2) * 0.8, -75 + k * 4.4), (sx * (3 + k * 2.0) + 1.3, -2.4 - (k % 3) * 1.8, -75 + k * 4.4), vine, rot=(0, sx * 0.5, 0))
    CI.box(head, (-6.0, -14.0, -83.6), (6.0, -13.2, -62), vox('#6a4a34', edge=0))
    jaw = r.bone('jaw', head, (0, -12.5, -60), rot=(0.05, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-7, -13.6, -81), (7, -8.4, -60), 2.0), el(P, (0, -9, -61), (9, 4.4, 8)), 2.0), (-12, -14, -84), (12, -2, -50), 1.5, sand)
    # legs like the feet of hills
    for sx in (-1, 1):
        for fr, nm, an in ((1, 'leg_f', ('leg_r', 'leg_l')), (0, 'leg_b', ('leg_l', 'leg_r'))):
            z = -20 if fr else 34; nm += 'r' if sx < 0 else 'l'; up = r.bone(nm, body, (sx * 21, -4, z), anim=an[sx > 0])
            carve(up, lambda P: cap(P, (sx * 21, -4, z), (sx * 27, 9, z - 2), 11.5, 9.6), (sx * 24 - 17, -18, z - 17), (sx * 24 + 17, 20, z + 15), 2.0, skin)
            low = r.bone(nm + '_low', up, (sx * 27, 8, z - 2), anim='knee'); carve(low, lambda P: np.maximum(su(cap(P, (sx * 27, 8, z - 2), (sx * 28, 20, z - 4), 9.4, 9.2), el(P, (sx * 28, 23, z - 6), (11, 6, 11)), 2), P[..., 1] - 24), (sx * 28 - 14, -4, z - 20), (sx * 28 + 14, 24, z + 12), 2.0, skin)
            toes(low, (sx * 28, 24, z - 15), 4, 4.4, 6.6, 6.4, claw); toes(low, (sx * 39, 24, z - 4), 1, 3.6, 4.0, 4.6, claw)
            for j in range(4): a = (j - 1.5) * 0.7; CI.box(up, (sx * 38 - 1.2, 2 + j % 2, z - 4 + j * 3), (sx * 38 + 1.2, 11 + (j * 5) % 4, z - 4 + j * 3), vine, rot=(0, 1.2, 0))
    p, b = V(0, -6, 44), body
    for i in range(8):
        w = 13.0 - i * 1.45; q = p + V(0, 2.2 if i < 5 else 0.2, 7.6); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.07, speed=0.045)
        carve(b, lambda P: cap(P, p, q, w * 0.86, (w - 1.45) * 0.86, ('y', 0.84)), tuple(np.minimum(p, q) - w), tuple(np.maximum(p, q) + w), 2.0 if i < 5 else 1.5, skin, hide=lambda P: (P[..., 2] > q[2] + 1.0) & (np.hypot(P[..., 0], P[..., 1] - q[1]) < w * 0.5))
        for sx in (-1, 0, 1): m = (p + q) / 2; t = m + V(sx * w * 0.62, -w * (0.62 if sx == 0 else 0.36), 0); shard(b, t, t + V(sx * w * 0.4, -w * 0.46, 3.0), max(1.6, w * 0.3), stone if sx == 0 else claw)
        p = q
    r.height = 69.0
    return r


# ============================================================================================================= Bahamut
@recipe
def bahamut():
    r = rig('bahamut', td=1); rng = np.random.default_rng(18)
    gold = vox('#c9a35a', amp=0.18, mix=[('#ecd08c', 0.35, 2.0), ('#94713a', 0.28, 2.0)]); glass = vox('#4fd2ff', amp=0.2, mix=[('#c8f6ff', 0.4, 1.4)], lit=0.4, edge=0); ruin = vox('#8d95a0', amp=0.18, mix=[('#b2bac4', 0.35, 2.6), ('#626a78', 0.32, 2.2)], moss='#4f8a5a', mossy=0.3)
    fin = vox('#2a5fc4', grad=[(0, '#16296a'), (0.34, '#2452b4'), (0.62, '#4d92e6'), (0.84, '#b4dcfa'), (1, '#f4faff')], amp=0.16, gj=0.24, cut='feather', mix=[('#6fc2ff', 0.1, 1.8)])
    spine = vox('#3a7ad8', grad=[(0, '#1b357e'), (0.55, '#3f8be0'), (1, '#a8ecff')], amp=0.16, lit=0.08); ghorn = vox('#caa45c', grad=[(0, '#8f6c36'), (1, '#f4dfa6')], amp=0.14)
    fall = vox('#59c6f2', grad=[(0, '#c8f4ff'), (0.4, '#4ab6ea'), (1, '#8fe0fa')], amp=0.22, sc=1.4, cut='ragged', lit=0.15)
    def whale(P, face, wn):
        a = P[..., 1] - (-3.0 + 0.05 * np.abs(P[..., 2] - 0)); top = blend(tile(P, '#1c3578'), '#2b58b0', (vnoise(P, 5, 31) - 0.45) * 5); top = blend(top, '#14234f', (vnoise(P, 4, 32) - 0.58) * 7); top = blend(top, '#5aa4ea', (wn > 0.965) * 0.8)
        lo = grad3([(0, '#8fc0f2'), (4, '#dcebfa'), (9, '#ffffff')], a); lo = blend(lo, '#8fb4da', (np.mod(np.abs(P[..., 0]), 4.0) < 1.0) * np.clip((a - 2) / 3, 0, 1) * 0.75); w = np.clip((a + 2.2 * (vnoise(P, 4, 33) - 0.5) * 2) / 2.4, 0, 1)
        return blend(top, lo, w)
    skin = field(whale, '#234a9a', amp=0.13); root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.03); body = r.bone('body', root, (0, -4, 4), anim='sway', ax=1, amp=0.02, speed=0.03)
    prof = [(-34, 19.5, -20.5, 13.5), (-20, 22.5, -24, 16.5), (0, 23, -25, 16.5), (20, 19.5, -23, 11.5), (38, 13.5, -19.5, 5), (50, 9.5, -16.5, 0)]; S = np.array(prof, float)
    def tube(P, S):
        z = P[..., 2]; hw, y0, y1 = [np.interp(z, S[:, 0], S[:, i]) for i in (1, 2, 3)]; q = np.sqrt((P[..., 0] / hw) ** 2 + ((P[..., 1] - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2) - 1; return np.where((z < S[0, 0]) | (z > S[-1, 0]), 9.0, q * 8)
    carve(body, lambda P: tube(P, S), (-24, -26, -34), (24, 18, 50), 2.0, skin, hide=lambda P: (np.abs(P[..., 0]) < 11) & (P[..., 1] < -20) & (P[..., 2] > -10) & (P[..., 2] < 30))
    # the head: long and blunt, the mouth's line sweeping to the eye; a crown of horns; the jaw its own
    head = r.bone('head', body, (0, -4, -32), anim='head', amp=0.4)
    H = np.array([(-84, 7.0, -10.5, -3.6), (-80, 11.5, -13, -1.6), (-70, 15.5, -16.5, 0.6), (-56, 18.0, -19.5, 3.0), (-42, 19.2, -20.5, 6.4), (-32, 19.6, -20.6, 13.0)], float); J = np.array([(-82, 7.0, -4.0, 1.6), (-76, 12.0, -3.4, 5.4), (-64, 16.4, -2.0, 9.4), (-50, 18.4, 0.6, 12.2), (-36, 18.8, 3.0, 13.4)], float)
    carve(head, lambda P: tube(P, H), (-22, -24, -86), (22, 16, -30), 2.0, skin); jaw = r.bone('jaw', head, (0, 4, -36), rot=(0.05, 0, 0), anim='jaw')
    def chin(P, face, wn): c = grad3([(-4, '#dbe9f8'), (4, '#f6fafd'), (14, '#ffffff')], P[..., 1]); c = blend(c, '#a9c4e2', (np.mod(np.abs(P[..., 0]) + 1, 4.0) < 1.0) * (P[..., 1] > 0) * 0.8); return blend(c, '#7fa8d8', (vnoise(P, 4, 36) - 0.68) * 4)
    carve(jaw, lambda P: tube(P, J), (-20, -6, -84), (20, 16, -34), 2.0, field(chin, '#dfeaf6', amp=0.1))
    for sx in (-1, 1):
        CI.cbox(head, (sx * 18.6, -5.0, -47), (1.6, 4.4, 5.6), vox('#101c40', edge=0)); CI.cbox(head, (sx * 19.2, -5.0, -47), (1.0, 2.8, 2.8), glass); CI.cbox(head, (sx * 19.5, -5.0, -47), (0.8, 2.8, 1.0), vox('#0a1430', edge=0)); CI.cbox(head, (sx * 18.8, -8.4, -47), (2.4, 1.4, 8.6), gold, rot=(0.12, 0, 0))
        for z, y in ((-38, -9.0), (-30, -4.0)): CI.cbox(head if z < -33 else body, (sx * 19.8, y, z), (1.2, 5.6, 5.6), gold, rot=(0.785, 0, 0)); CI.cbox(head if z < -33 else body, (sx * 20.4, y, z), (1.0, 2.8, 2.8), glass, rot=(0.785, 0, 0))
        link(head, [(sx * 19.4, -6, -56), (sx * 20.4, -9.5, -46), (sx * 20.6, -9.0, -38)], (1.4, 1.0), gold, step=4); link(body, [(sx * 21, -4, -30), (sx * 23.4, -9, -16), (sx * 23.6, -7, 0), (sx * 21.4, -10, 14), (sx * 17, -9, 28)], (1.5, 1.0), gold, step=4)
        for z in (-16, 0, 14): CI.cbox(body, (sx * (23.6 - max(0, z) * 0.15), -8.4, z), (1.2, 4.6, 4.6), gold, rot=(0.785, 0, 0)); CI.cbox(body, (sx * (24.2 - max(0, z) * 0.15), -8.4, z), (1.0, 2.2, 2.2), glass, rot=(0.785, 0, 0))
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
            for k in range(cnt): t = (k + 0.4) / cnt; d = unit(V(sx * (0.15 + 0.85 * t ** 1.5), 0.1 + 0.32 * t, 1.0 - 0.45 * t)); L = L0 * (0.62 + 0.5 * math.sin(math.pi * min(1, t * 0.8 + 0.22))); plume(f, P(t) - nrm * off * np.sign(nrm[1] or 1), d, L, w, fin, face=tuple(nrm))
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
            for k in range(n): t = (k + 0.4) / n; plume(b, A0 + (A1 - A0) * t, V(sx * (0.35 + 0.7 * t), up * (0.3 + 0.9 * t), 1.0), L * (0.42 + 0.34 * t), 5.4, fin, face=tuple(unit(np.cross(A1 - A0, V(0, 0, 1)))))
            if up < 0: lantern(b, tuple(A1 + V(0, 1, 0)), 4.0, gold, glass, 1.4)
    CI.cbox(b, tuple(p + V(0, 0, -1)), (5, 5, 3), gold, rot=(0, 0, 0.785)); CI.cbox(b, tuple(p + V(0, -1.2, -1)), (2.8, 4.4, 2.8), glass, rot=(0, 0, 0.785))
    r.height = 59.0
    return r


# =============================================================================================================== Enkou
@recipe
def enkou():
    r = rig('enkou', td=1)
    blade = vox('#2a3a66', grad=[(0, '#0f1526'), (0.42, '#1c2c56'), (0.74, '#4a86d8'), (1, '#d6f2ff')], amp=0.2, gj=0.3, lit=0.0); fang = vox('#dfe4ee', grad=[(0, '#9aa6bc'), (1, '#f6f9ff')], amp=0.1)
    finp = vox('#24376a', grad=[(0, '#0f1526'), (0.4, '#1a2850'), (0.7, '#3f78cc'), (0.9, '#a8dcff'), (1, '#eefaff')], amp=0.2, gj=0.34, cut='feather', mix=[('#6ac0ff', 0.08, 1.6)])
    def hide(P, face, wn):
        s = blend(tile(P, '#1e2742'), '#38497a', (vnoise(P, 4, 41) - 0.46) * 5); s = blend(s, '#0c101e', (vnoise(P, 3, 42) - 0.56) * 7); s = blend(s, '#465a8c', (wn > 0.95) * 0.7); lay = np.mod(P[..., 1] + 0.3 * P[..., 2], 3.0); s = s * np.where(lay < 1.0, 0.82, 1.04)[..., None]
        a = P[..., 1] - 3.5 + 0.06 * np.abs(P[..., 2] + 10); b = blend(tile(P, '#c8cedc'), '#98a2b8', (np.mod(P[..., 2], 5.0) < 1.2) * 0.8); w = np.clip((a + 3 * (vnoise(P, 4, 43) - 0.5)) / 1.6, 0, 1); on = cracks(P, 9.0, 0.02, 44, 0.47) & (w < 0.4)
        return blend(blend(s, b, w), '#8fdcff', on * 1.0), on * 0.6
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
                for k in range(m): t = (k + 0.3) / m; p = a + (e - a) * t / 0.6 if t < 0.6 else e + (t2 - e) * (t - 0.6) / 0.4; plume(f, p - V(0, row * 0.8, 0), V(sx * (0.2 + 0.9 * t), 0.1 + 0.4 * t, 1.0), LL * (0.7 + 0.5 * math.sin(math.pi * (0.2 + 0.7 * t))), w, finp, face=tuple(nrm))
    fan('fin', (12, 4, -18), 34, 20, 19, 9, 20, 5.0, 0.18, 0.05); fan('finb', (9, 3, 22), 15, 10, 8, 5, 10, 3.8, 0.14, 0.06, two=False)
    p, b, W = V(0, -3, 30), body, (8.6, 6.8, 5.2, 3.8, 2.6)
    for i in range(4):
        q = p + V(0, -1.6 - i * 0.7, 12.5); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.12, speed=0.055)
        def tl(P, face, wn, y=(p[1] + q[1]) / 2): return hide(np.stack([P[..., 0], P[..., 1] - y + 0.5, P[..., 2] * 1.0], -1), face, wn)
        carve(b, lambda P: cap(P, p, q, W[i], W[i + 1], ('x', 0.86)), (-10, -30, p[2] - 4), (10, 10, q[2] + 5), 2.0 if i < 2 else 1.5, field(tl, '#1f2740', amp=0.2)); fins(b, p[2] + 2, p[2] + 9, 2, lambda z: p[1] - W[i], lambda t: 7.5 - i * 0.8, 2.6, 0.9)
        if i == 1:
            for sx in (-1, 1): plume(b, p + V(sx * 5, 3, 4), V(sx * 1, 0.8, 1), 11, 4.4, finp, face=(0, -1, 0.4)); plume(b, p + V(sx * 5, 3, 7), V(sx * 0.8, 0.6, 1.2), 9, 4.0, finp, face=(0, -1, 0.4))
        p = q
    for up, L in ((-1, 34), (1, 25)):
        d = unit(V(0, up * 0.95, 0.85)); link(b, [p - V(0, 0, 4), p + d * L * 0.6, p + d * L * 0.88 + V(0, 0, 2.0), p + d * L + V(0, 0, 4)], (3.4, 0.9), blade, d=(6.0, 1.6), up=(0, 0, 1), step=4)
        for k in range(6): t = 0.08 + k * 0.14; plume(b, p + d * L * t, V(0, up * (0.28 + 0.7 * t), 1.2), L * (0.4 + 0.12 * math.sin(k * 2.0)) * (1 - 0.4 * t), 5.0, finp, face=(1, 0, 0), thick=0.8)
    r.height = 57.7
    return r


# ========================================================================================================== Demiurgos
def sail(bone, root, tips, mat, n=5, face=None, ragged=0.3, seed=0, thick=0.0):
    """A bat's wing between fingers: strips fanning from the wrist, each its own length, the lower edge torn between the fingers."""
    root = V(*root); rng = np.random.default_rng(seed); k = 0
    for a, b in zip(tips, tips[1:]):
        a, b = V(*a), V(*b); da, db = a - root, b - root; nrm = face if face is not None else unit(np.cross(da, db))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; t = (t0 + t1) / 2; d = da * (1 - t) + db * t; dip = 1 - 0.36 * math.sin(math.pi * t) - ragged * 0.4 * rng.random() * (0.2 + math.sin(math.pi * t)); L = float(np.linalg.norm(da) * (1 - t) + np.linalg.norm(db) * t) * dip
            w = float(np.linalg.norm((da * (1 - t1) + db * t1) - (da * (1 - t0) + db * t0))) * 1.0 + 1.4
            for r0, r1, kk in ((0.0, 0.4, 0.5), (0.38, 0.72, 0.8), (0.7, 1.0, 1.0)):
                e = unit(d); CI.seg(bone, tuple(root + e * L * r0 + nrm * 0.03 * (k % 3)), tuple(root + e * L * r1 + nrm * 0.03 * (k % 3)), max(1.5, w * kk * (r1 if kk < 1 else dip)), thick, dict(mat, t0=r0, t1=r1, **({'cut': 'ragged'} if r1 == 1.0 else {})), up=tuple(nrm))
            k += 1


@recipe
def demiurgos():
    r = rig('demiurgos', td=1); r2 = np.random.default_rng(22)
    gold = vox('#d0a85c', grad=[(0, '#7a5a34'), (0.45, '#c89c50'), (1, '#f6e0a4')], amp=0.14); bar = vox('#c9a058', amp=0.18, mix=[('#ecd08c', 0.35, 2.0), ('#8f6c36', 0.28, 2.0)])
    gems = [crys('#8a5cff', '#c07cff', '#ff9ee6', lit=0.3), crys('#4fb8ff', '#7de8ff', '#e6fbff', lit=0.3), crys('#ff6fc0', '#ffa07a', '#ffe08a', lit=0.3), crys('#5ce0c0', '#8af0ff', '#c8a0ff', lit=0.3)]
    def hide(P, face, wn):
        s = blend(tile(P, '#282235'), '#3c3452', (vnoise(P, 4, 51) - 0.45) * 5); s = blend(s, '#17131f', (vnoise(P, 3, 52) - 0.58) * 7); s = blend(s, '#5a4a86', (wn > 0.93) * 0.75); q = P[..., 1] + 0.45 * P[..., 2]; u = np.mod(P[..., 0] * 1.0 + np.floor(q / 3) * 1.5, 3.0)
        s = s * np.where((np.mod(q, 3.0) < 1.0) | (u < 0.8), 0.78, 1.07)[..., None]; on = wn > 0.996; return blend(s, '#c48cff', on * 1.0), on * 0.5
    skin = field(hide, '#282235', amp=0.2)
    def under(P, face, wn): return blend(tile(P, '#8d8898'), '#5f5a70', np.where(np.mod(P[..., 1] - 0.6 * P[..., 2], 5.0) < 1.2, 0.85, 0) + (vnoise(P, 3, 53) - 0.6) * 2)
    pale = field(under, '#8d8898', amp=0.14)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -10, -2), anim='breath')
    trunk = lambda P: su(su(el(P, (0, -21, -16), (13.5, 15.5, 14.5)), el(P, (0, -14, 5), (10.5, 11.5, 16)), 7), el(P, (0, -10, 22), (12.5, 13, 13)), 6)
    front = lambda P: (np.abs(P[..., 0]) < 6.5) & (((P[..., 2] < -22) & (P[..., 1] > -30)) | (P[..., 1] > -13 + 0.35 * (P[..., 2] + 20)) & (P[..., 1] > -9))
    carve(body, lambda P: su(trunk(P), el(mirror(P), (10.5, -24, -13), (7, 9, 8.5)), 3), (-19, -38, -33), (19, 5, 37), 2.0, [skin, pale], mats=front)
    # the jewel in its breast, framed in gold
    j = V(0, -18, -31.4); CI.cbox(body, tuple(j), (9.4, 9.4, 2.0), bar, rot=(0.35, 0, 0.785)); CI.cbox(body, tuple(j + V(0, 0, -0.9)), (6.4, 6.4, 2.0), skin, rot=(0.35, 0, 0.785)); shard(body, j + V(0, 5.4, 1.4), j + V(0, -7.6, -3.2), 5.0, crys('#ff8adc', '#8f8cff', '#7ff0ff', lit=0.45), d=3.0)
    for sx in (-1, 1): link(body, [j + V(sx * 6, -4, 1.4), j + V(sx * 11, -11, 6), j + V(sx * 12.6, -14, 13)], (2.0, 1.4), bar)
    # crystals grown through the hide, gold thorns down the spine
    for sx in (-1, 1):
        for x, y, z, L in ((13.6, -25, -18, 6), (15.5, -19, -10, 5), (11, -13, 2, 4.5), (10.4, -18, 9, 4), (12.6, -10, 22, 6), (11.6, -16, 26, 4.5), (12, -4, 16, 4), (12.8, -30, -12, 5)): a = V(sx * x, y, z) * V(0.94, 1, 1); shard(body, a, a + unit(V(sx * 1.0, -0.8, 0.7)) * L, 2.6, gems[int(abs(x * 7 + z)) % 4])
    for k in range(12):
        z = -24 + k * 5.0; y = -36 + max(0, z + 20) * 0.27; h = 8.4 - abs(k - 3) * 0.55; m = gems[k % 4] if k % 2 else gold; shard(body, (0, y + 2.4, z), (0, y - h, z + h * 0.62), 3.0, m, d=3.6)
        if k % 2 == 0: [shard(body, (sx * 4.6, y + 3.4, z + 2), (sx * 7.6, y - h * 0.5, z + h * 0.6), 2.0, gold) for sx in (-1, 1)]
    P0 = [V(0, -28, -22), V(0, -38, -29), V(0, -47, -33), V(0, -54, -40)]; W = (11, 9.2, 7.8, 7.0); bone = body
    for i in range(3):
        bone = r.bone('neck%d' % (i + 1), bone, tuple(P0[i]), anim='sway', ax=1, amp=0.03, speed=0.05, phase=0.6 * i); a, b = P0[i], P0[i + 1]; mid = (a + b) / 2
        carve(bone, lambda P: cap(P, a, b, W[i] * 0.94, W[i + 1] * 0.94), tuple(np.minimum(a, b) - 13), tuple(np.maximum(a, b) + 13), 1.8, [skin, pale], mats=lambda P: (P[..., 2] - np.interp(P[..., 1], [b[1], a[1]], [b[2], a[2]]) < -W[i] * 0.3) & (np.abs(P[..., 0]) < 4.6), hide=lambda P: el(P, tuple(a), (W[i] * 0.7,) * 3) < 0)
        for t in (0.25, 0.75): q = a + (b - a) * t; shard(bone, q + V(0, -W[i] * 0.3, W[i] * 0.62), q + V(0, -W[i] * 0.3 - 5.4, W[i] * 0.62 + 5.0), 2.6, gold if t < 0.5 else gems[(i + 1) % 4]); [shard(bone, q + V(sx * W[i] * 0.6, 0, W[i] * 0.4), q + V(sx * (W[i] * 0.6 + 3.6), -3.0, W[i] * 0.4 + 4.6), 1.9, gold) for sx in (-1, 1)]
    head = r.bone('head', bone, (0, -54, -39), anim='head'); T = R3(0.16)
    def skull(P):
        Q = mirror(P); d = su(el(P, (0, -56.5, -44), (7.6, 6.6, 8.4)), bx(P, (-4.4, -58.5, -63), (4.4, -53.4, -46), 1.8), 3); d = su(d, bx(P, (-3.2, -57.6, -67), (3.2, -53.4, -60), 1.2), 1.4); d = su(d, cap(Q, (2.4, -60.0, -58), (7.2, -61.4, -46), 1.3, 2.3), 1.2); d = su(d, el(Q, (6.6, -53, -43), (3, 4.4, 5)), 1.6); return np.maximum(d, -el(Q, (7.4, -58.0, -50.0), (2.4, 1.4, 3.2)))
    carve(head, skull, (-12, -66, -69), (12, -46, -33), 1.0, skin)
    for sx in (-1, 1):
        CI.cbox(head, (sx * 6.3, -58.0, -50.2), (1.0, 2.0, 4.4), vox('#c04dff', grad=[(0, '#a030ff'), (1, '#ff9cff')], lit=0.55, edge=0)); CI.cbox(head, (sx * 6.7, -58.0, -50.2), (0.8, 2.2, 1.0), vox('#1a0826', edge=0)); CI.cbox(head, (sx * 1.9, -57.8, -66.4), (1.2, 1.0, 1.2), vox('#0e0b14', edge=0))
        link(head, [(sx * 4.6, -61, -44), (sx * 7.4, -67, -39), (sx * 8.4, -74, -36.5), (sx * 6.8, -81, -37.5)], (4.0, 1.1), gold, step=2.4); link(head, [(sx * 6.6, -59, -41), (sx * 11, -62.5, -35), (sx * 13.6, -67.5, -31)], (3.2, 0.9), gold, step=2.4); link(head, [(sx * 6.8, -54, -40), (sx * 11, -54, -34.6), (sx * 13.4, -56, -30.6)], (2.8, 0.8), gold, step=2.4); link(head, [(sx * 5.6, -51, -41), (sx * 8.4, -49.6, -36.6), (sx * 9.6, -50, -33)], (2.2, 0.7), gold, step=2.4)
        for k in range(4): shard(head, (sx * (4.8 - k * 0.6), -60.2 + k * 0.5, -52 - k * 3.0), (sx * (5.8 - k * 0.6), -63.0 + k * 0.6, -50 - k * 3.0), 1.4, gold)
        for k in range(6): shard(head, (sx * (3.9 - (k > 3) * 0.7), -53.8, -50 - k * 2.8), (sx * (3.8 - (k > 3) * 0.7), -51.2 - (k % 2) * 0.8, -50.4 - k * 2.8), 1.2, vox('#efe8da', edge=0.3))
    shard(head, (0, -58.6, -62), (0, -63.4, -60.4), 1.8, gold); shard(head, (0, -61.6, -52), (0, -67.6, -47), 2.4, gems[0])
    jaw = r.bone('jaw', head, (0, -52.4, -44), rot=(0.13, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-3.4, -53.0, -65), (3.4, -49.8, -46), 1.2), el(P, (0, -51, -45), (6, 3.2, 5)), 1.6), (-8, -54, -67), (8, -46, -38), 1.0, [skin, pale], mats=lambda P: P[..., 1] > -50.6); shard(jaw, (0, -50, -63), (0, -46.4, -61), 1.8, gold)
    # limbs: thick at the shoulder, gold at the claws
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, A, B, D, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', V(sx * 12, -20, -15), V(sx * 15.5, -3, -9), V(sx * 15, 17, -17), (8.0, 6.2, 5.2)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', V(sx * 11, -9, 23), V(sx * 16, 2, 13), V(sx * 15, 17, 25), (10.0, 6.6, 5.2))):
            up = r.bone(nm, body, tuple(A), anim=an); carve(up, lambda P: cap(P, A, B, w[0], w[1]), tuple(np.minimum(A, B) - 12), tuple(np.maximum(A, B) + 12), 2.0, skin, hide=lambda P: trunk(P) < -2.0); low = r.bone(nm + '_low', up, tuple(B), anim='knee'); F = V(D[0], 21.4, D[2] - 3)
            carve(low, lambda P: np.maximum(su(cap(P, B, D, w[1] * 0.92, w[2] * 0.86), el(P, tuple(F), (6.6, 4.0, 7.4)), 2.5), P[..., 1] - 24), (min(B[0], D[0]) - 10, B[1] - 8, min(B[2], F[2]) - 11), (max(B[0], D[0]) + 10, 24, max(B[2], D[2]) + 9), 2.0, skin)
            for k in range(4): x = F[0] + (k - 1.5) * 3.2; link(low, [(x, 21.2, F[2] - 5.4), (x, 20.4, F[2] - 8.6), (x, 23.8, F[2] - 12.2)], (3.0, 1.0), gold, step=2.4)
            link(low, [(F[0], 20.6, F[2] + 5), (F[0], 23.6, F[2] + 9.4)], (2.4, 0.9), gold); e = B + V(sx * 0, 0, 4.6 if 'f' in nm[4] else -4.6); shard(low, B + V(0, 0, w[1] * 0.6), B + V(0, -3.6, w[1] * 0.6 + 6.0), 2.6, gold); shard(up, A + (B - A) * 0.45 + V(sx * w[0] * 0.75, 0, 0), A + (B - A) * 0.45 + V(sx * (w[0] * 0.75 + 4.6), -3.2, 1.6), 2.8, gems[(sx + 2) % 4]); shard(low, B + (D - B) * 0.4 + V(sx * w[1] * 0.7, 0, 0), B + (D - B) * 0.4 + V(sx * (w[1] * 0.7 + 3.6), -3.0, 1.0), 2.2, gems[(sx + 3) % 4])
    # wings of night sky: indigo at the bones, violet, rose and amber at the torn edge, crystals in the web
    web = vox('#2b1f5e', grad=[(0, '#1c1638'), (0.35, '#2c2164'), (0.62, '#5a34a8'), (0.8, '#a050d8'), (0.92, '#e88ad0'), (1, '#ffcf8a')], amp=0.22, gj=0.2, sc=5, mix=[('#4a3a9a', 0.24, 4.0)], spark=(('#7fe8ff', '#c79bff', '#fff0c8'), 0.018), edge=0)
    for sx in (-1, 1):
        o, f, up_ = V(sx * 10, -33, -10), unit(V(sx * 0.86, 0, 0.52)), V(0, -1, 0); P = lambda a, b: o + f * a + up_ * b; w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, tuple(o), anim='sway', ax=2, amp=0.2, speed=0.06)
        E_, Wr = P(13, 16), P(23, 41); tips = [P(62, 20), P(60, -4), P(48, -22), P(31, -31), P(14, -29)]; nrm = unit(np.cross(f, up_))
        round_link(w, [o, E_, Wr], (7.0, 4.4), vox('#2e2740', amp=0.2, mix=[('#463c60', 0.35, 2.4), ('#1a1524', 0.3, 2.4)]), step=5)
        sail(w, Wr, tips, web, n=4, face=nrm, seed=3); sail(w, E_, [tips[-1], P(6, -20), P(2, -8)], web, n=3, face=nrm, seed=5)
        for i, t in enumerate(tips): m = Wr + (t - Wr) * 0.55 + nrm * 0.8 + up_ * (2.4 if i < 3 else 0); link(w, [Wr, m, t], (3.4, 1.3), vox('#2e2740', grad=[(0, '#2e2740'), (0.8, '#241d33'), (0.9, '#c89c50'), (1, '#f6e0a4')], amp=0.18), step=5); CI.seg(w, tuple(Wr + (m - Wr) * 0.62), tuple(Wr + (m - Wr) * 0.72), 4.0, 4.0, bar); shard(w, t, t + unit(t - m) * 5, 1.5, gold)
        for at, L in ((Wr, 9), (E_, 7)): shard(w, at, at + unit(up_ * 1.0 - f * 0.5) * L, 3.4, gold)
        CI.seg(w, tuple(E_ - f * 0.4 - up_ * 2.4), tuple(E_ + f * 0.4 + up_ * 1.8), 7.0, 7.0, bar)
        for k, (a, b) in enumerate(((34, 18), (42, 2), (36, -8), (28, -14), (20, -10), (50, 8))): shard(w, P(a, b) - nrm * 0.6, P(a, b) - nrm * 0.6 + V(0, 7, 0), 2.0, gems[k % 4]); shard(w, P(a, b) + nrm * 0.6, P(a, b) + nrm * 0.6 + V(0, 7, 0), 2.0, gems[k % 4])
    p, b, n = V(0, -9, 32), body, 13
    for i in range(n):
        t = i / n; w0, w1 = 9.4 * (1 - t) ** 0.9 + 1.4, 9.4 * (1 - (i + 1) / n) ** 0.9 + 1.4; q = p + V(math.sin(i * 0.42) * 1.0, 4.4 - i * 0.9 if i < 5 else (0.3 if i < 10 else -0.8), 7.2); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.08, speed=0.05)
        carve(b, lambda P: cap(P, p, q, w0, w1), tuple(np.minimum(p, q) - w0 - 1), tuple(np.maximum(p, q) + w0 + 1), 2.0 if i < 8 else 1.5, [skin, pale], mats=lambda P: (P[..., 1] > np.interp(P[..., 2], [p[2], q[2]], [p[1], q[1]]) + w0 * 0.42), hide=lambda P: np.linalg.norm(P - q.astype(np.float32), axis=-1) < w1 * 0.72)
        m = (p + q) / 2; h = max(3.0, w0 * 0.62); shard(b, m + V(0, -w0 * 0.8, 0), m + V(0, -w0 * 0.8 - h, h * 0.8), max(1.5, w0 * 0.3), gems[i % 4] if i % 2 else gold)
        if i % 2 == 0: [shard(b, m + V(sx * w0 * 0.8, -w0 * 0.2, 0), m + V(sx * (w0 * 0.8 + h * 0.8), -w0 * 0.4, h * 0.8), max(1.3, w0 * 0.24), gold) for sx in (-1, 1)]
        p = q
    for dx, dy, L, m in ((0, -1.6, 13, gold), (4.0, -0.4, 10, gems[0]), (-4.0, -0.4, 10, gems[2]), (2.0, 1.8, 8, gems[1]), (-2.0, 1.8, 8, gems[3])): shard(b, p, p + V(dx, dy, L), 3.0, m)
    # what it is imagining: a jewel being made out of nothing beside it, small ones turning round it
    c = V(-25, -30, -34); o = r.bone('orb1', body, tuple(c), anim='float', amp=1.4, speed=0.05)
    for a in range(4): t = a * math.pi / 2; q0, q1 = c + V(math.cos(t) * 10, math.sin(t) * 10, 0), c + V(math.cos(t + math.pi / 2) * 10, math.sin(t + math.pi / 2) * 10, 0); link(o, [q0, q0 + (q1 - q0) * 0.36], (1.5, 1.2), bar); link(o, [q0 + (q1 - q0) * 0.64, q1], (1.2, 1.5), bar); CI.cbox(o, tuple(q0), (3.0, 3.0, 2.0), bar, rot=(0, 0, 0.785))
    shard(o, c + V(0, 0.5, 0), c + V(0, -8, 0), 6.0, crys('#ff9a6a', '#ff7ad8', '#7fd8ff', lit=0.4), d=4.0); shard(o, c + V(0, -0.5, 0), c + V(0, 8, 0), 6.0, crys('#ff9a6a', '#a07cff', '#7ff0ff', lit=0.4), d=4.0)
    s_ = r.bone('orb2', o, tuple(c), anim='spin', speed=0.03, ax=2, cast=0.0)
    for k in range(6): a = k * math.pi / 3 + 0.5; q = c + V(math.cos(a) * 14, math.sin(a) * 14, 0); shard(s_, q + V(0, 2, 0), q + V(0, -2.4, 0), 1.9, gems[k % 4])
    r.height = 24.0 + 63.5
    return r


# =============================================================================================================== Teia
@recipe
def teia():
    r = rig('teia', td=1)
    plate = vox('#e6e9f0', amp=0.1, sc=4, mix=[('#fbfcff', 0.4, 3.0), ('#c4cad8', 0.3, 2.6)], rim='#c9a864', edge=0.4); shell = vox('#e2e6ee', amp=0.12, sc=3, mix=[('#fbfcff', 0.4, 2.4), ('#bcc3d2', 0.32, 2.2)]); gold = vox('#c9a45c', amp=0.16, mix=[('#efd690', 0.35, 1.8)])
    def frame_c(P, face, wn): s = blend(tile(P, '#4c5164'), '#6d7389', (vnoise(P, 3, 61) - 0.5) * 6); s = blend(s, '#2f3342', (vnoise(P, 2.2, 62) - 0.58) * 7); on = cracks(P, 6.0, 0.02, 63, 0.5); return blend(s, '#6ff2ff', on * 1.0), on * 0.6
    frame = field(frame_c, '#4c5164', amp=0.16); light = vox('#7ff4ff', amp=0.16, mix=[('#e8feff', 0.4, 1.4)], lit=0.45, edge=0)
    blade = lambda k=0, **kw: crys(*[('#e8c878', '#f8f0a8', '#c8a8ff', '#a8b8ff', '#6fe6ff', '#c8faff'), ('#f0d890', '#d8b0ff', '#9fd0ff', '#5fe8ff', '#b8f8ff'), ('#d8b8ff', '#f8f0b0', '#8fe8ff', '#5fd8ff', '#d8fcff')][k % 3], lit=0.24, **kw)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -10, 2), anim='breath')
    core = lambda P: su(su(el(P, (0, -15, -15), (7.6, 10.5, 11)), el(P, (0, -15.5, 4), (5.6, 6.8, 14)), 5), el(P, (0, -14, 20), (7.4, 9, 9.5)), 4)
    carve(body, core, (-10, -28, -28), (10, -2, 32), 1.5, frame)
    # plates laid over the frame, gold at their edges, light in the gaps
    def pl(b, c, s, rot, m=plate): CI.cbox(b, c, s, m, rot=rot)
    for sx in (-1, 1):
        for c, s, ro in (((7.4, -18, -18), (1.6, 13, 9), (0.3, 0.12, -0.12)), ((7.6, -12, -9), (1.5, 10, 7), (0.2, -0.1, -0.1)), ((6.2, -17, -1), (1.4, 8.6, 6.4), (0.3, 0, -0.14)), ((6.0, -16.4, 6), (1.4, 8.4, 6.4), (0.3, 0, -0.14)), ((7.2, -17, 15), (1.6, 12, 9), (-0.2, 0.06, -0.1)), ((7.4, -12.5, 23), (1.6, 11, 8), (-0.4, 0.2, -0.08))): pl(body, (sx * c[0], c[1], c[2]), s, (ro[0], sx * ro[1], sx * ro[2]))
        for z in (-21, -5, 10, 19): CI.cbox(body, (sx * 8.4 if abs(z) > 12 else sx * 7.0, -14, z), (0.8, 3.0, 3.0), light, rot=(0.785, 0, 0))
        pl(body, (sx * 5.4, -20.5, -25.5), (6.6, 12, 1.6), (-0.3, -sx * 0.42, sx * 0.14)); pl(body, (sx * 4.6, -9.4, -24.0), (6.0, 9, 1.6), (0.5, -sx * 0.4, 0)); link(body, [(sx * 8.6, -26, -22), (sx * 5.0, -17, -28.4), (0, -9, -28.6)], (1.8, 1.5), gold)
        for k, (y, z, L) in enumerate(((-24, -24, 9), (-21, -21, 7.5), (-17.6, -19, 6))): shard(body, (sx * 6.8, y, z), (sx * 10.8, y - L * 0.72, z + L * 0.72), 2.6, blade(k))
    shard(body, (0, -20.5, -27.4), (0, -5.4, -28.6), 5.6, crys('#c8faff', '#6fe6ff', '#3fb8ff', lit=0.4), d=3.4); CI.cbox(body, (0, -21.4, -27.4), (6.4, 1.8, 3.4), gold)
    for k in range(9): z = -20 + k * 5.4; y = -25.6 + abs(z - 2) * 0.03 + (2.4 if -8 < z < 12 else 0); pl(body, (0, y, z), (6.4, 1.6, 5.4), (0.26, 0, 0)); shard(body, (0, y, z), (0, y - 8.4 + k * 0.4, z + 6.4), 2.0, blade(k), d=3.4)
    P0 = [V(0, -23, -21), V(0, -31.5, -25.5), V(0, -40, -26.5), V(0, -48, -25.0), V(0, -54, -27.5)]; W = (6.0, 5.2, 4.7, 4.4, 4.2); bone = body
    for i in range(4):
        bone = r.bone('neck%d' % (i + 1), bone, tuple(P0[i]), anim='sway', ax=1, amp=0.03, speed=0.05, phase=0.6 * i); a, b = P0[i], P0[i + 1]; d = unit(b - a); fw = unit(V(0, d[2], -d[1])) * -1; ang = math.atan2(b[2] - a[2], -(b[1] - a[1]))
        round_link(bone, [a, b], (W[i] * 1.5, W[i + 1] * 1.5), frame, up=(0, 0, -1), step=4); fr = V(0, 0, -1)
        for t in (0.22, 0.72):
            q = a + (b - a) * t; pl(bone, tuple(q + V(0, 0, -W[i] * 0.84)), (W[i] * 1.5, 5.0, 1.4), (ang - 0.24, 0, 0)); [pl(bone, tuple(q + V(sx * W[i] * 0.86, 0, 0.4)), (1.4, 5.0, W[i] * 1.5), (ang - 0.1, 0, sx * 0.14)) for sx in (-1, 1)]; pl(bone, tuple(q + V(0, 0, W[i] * 0.84)), (W[i] * 1.1, 4.4, 1.4), (ang + 0.26, 0, 0)); shard(bone, q + V(0, 0, W[i] * 0.8), q + V(0, -4.4, W[i] * 0.8 + 6.4), 1.8, blade(i), d=3.0)
    head = r.bone('head', bone, (0, -55, -27), anim='head')
    # a horse's long face in armour; a visor over the eye; a mane of light
    def skull(P): Q = mirror(P); d = su(el(P, (0, -57.5, -31), (5.2, 5.4, 6.8)), path(P, [(0, -57, -34), (0, -54.6, -44), (0, -53.0, -51)], (4.2, 2.9, 2.4)), 2.5); return su(d, cap(Q, (2.0, -60.4, -41), (4.8, -60.4, -31), 1.0, 1.8), 1.0)
    carve(head, skull, (-9, -66, -56), (9, -46, -21), 1.0, shell, hide=lambda P: P[..., 2] > -25)
    for sx in (-1, 1):
        CI.cbox(head, (sx * 4.7, -58.2, -36), (0.9, 1.9, 5.0), vox('#24303c', edge=0)); CI.cbox(head, (sx * 5.0, -58.2, -36.4), (0.8, 1.3, 3.6), light); link(head, [(sx * 4.6, -60.2, -41), (sx * 5.6, -60.2, -34), (sx * 5.2, -58.4, -28)], (1.2, 1.0), gold); pl(head, (sx * 5.0, -54.6, -31), (1.4, 5.4, 6.6), (0.1, 0, 0)); CI.cbox(head, (sx * 1.5, -54.4, -52.6), (0.9, 0.8, 1.0), vox('#2a303c', edge=0)); link(head, [(sx * 2.8, -53.0, -50), (sx * 3.6, -53.6, -41)], (0.7, 0.7), gold)
        for k, (x, y, z, L, up_, ot) in enumerate(((2.0, -62, -31, 21, 1.0, 0.18), (3.6, -61, -29, 19, 0.72, 0.4), (4.6, -59, -28, 16.5, 0.44, 0.55), (5.0, -56, -27.4, 14, 0.12, 0.66), (4.6, -53, -28, 11, -0.24, 0.6))): a = V(sx * x, y, z); shard(head, a, a + unit(V(sx * ot, -up_, 0.95)) * L, 3.2, blade(k), d=1.3, up=(1, 0, 0)); CI.cbox(head, tuple(a), (2.8, 2.6, 2.8), gold, rot=(0.4, 0, 0))
    shard(head, (0, -62.4, -33), (0, -76, -24), 2.8, blade(1), d=2.0); shard(head, (0, -61.4, -40), (0, -67, -35.6), 2.2, blade(0), d=2.0); CI.cbox(head, (0, -61.6, -39.4), (3.0, 1.6, 4.6), gold, rot=(0.24, 0, 0))
    jaw = r.bone('jaw', head, (0, -53, -33), rot=(0.06, 0, 0), anim='jaw'); carve(jaw, lambda P: path(P, [(0, -52.6, -33), (0, -51.0, -42), (0, -50.4, -48.6)], (2.8, 1.9, 1.5)), (-5, -56, -52), (5, -47, -29), 1.0, shell)
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, J, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', [V(sx * 6.4, -14, -17), V(sx * 8.4, -1.5, -13), V(sx * 8.2, 13, -18), V(sx * 8.2, 21.4, -17.5)], (4.4, 3.4, 2.5, 2.2)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', [V(sx * 6.4, -13, 20), V(sx * 8.6, -1.5, 13), V(sx * 8.2, 11.5, 23), V(sx * 8.2, 21.4, 19.5)], (5.4, 3.8, 2.5, 2.2))):
            up = r.bone(nm, body, tuple(J[0]), anim=an); round_link(up, J[:2], (w[0] * 1.5, w[1] * 1.6), frame, up=(0, 0, -1), step=4); low = r.bone(nm + '_low', up, tuple(J[1]), anim='knee'); round_link(low, J[1:3], (w[1] * 1.5, w[2] * 1.5), frame, up=(0, 0, -1), step=4); round_link(low, J[2:4], (w[2] * 1.5, w[3] * 1.7), frame, up=(0, 0, -1), step=4)
            for b_, A, B, ww in ((up, J[0], J[1], w[0]), (low, J[1], J[2], w[1]), (low, J[2], J[3], w[2])):
                d = unit(B - A); L = float(np.linalg.norm(B - A)); rx = math.atan2(d[2], d[1]); m = A + (B - A) * 0.5
                for off, sz in ((V(sx * ww * 0.86, 0, 0), (1.5, L * 0.74, ww * 1.7)), (V(0, 0, -ww * 0.86), (ww * 1.5, L * 0.7, 1.5)), (V(0, 0, ww * 0.86), (ww * 1.3, L * 0.6, 1.5))): pl(b_, tuple(m + off), sz, (rx, 0, 0))
                CI.cbox(b_, tuple(m + V(sx * (ww * 0.86 + 0.8), 0, 0)), (0.7, L * 0.4, 1.6), light if ww > 3 else gold, rot=(rx, 0, 0))
            for q, ww in ((J[1], w[1]), (J[2], w[2])): CI.cbox(low, tuple(q), (ww * 2.0, ww * 1.5, ww * 2.0), gold, rot=(0.5, 0, 0)); CI.cbox(low, tuple(q + V(sx * ww * 0.95, 0, 0)), (0.8, 2.0, 2.0), light, rot=(0.785, 0, 0)); shard(low, q + V(0, 0, ww), q + V(0, -4.4, ww + 5.0), 1.8, blade(1), d=2.4)
            F = J[3]; CI.rbox(low, tuple(F + V(-3.2, -2.4, -4.6)), tuple(F + V(3.2, 2.0, 2.4)), plate, bevel=0.8)
            for k in range(3): x = F[0] + (k - 1) * 2.4; link(low, [(x, 22.0, F[2] - 4.0), (x, 21.6, F[2] - 6.4), (x, 23.8, F[2] - 9.6)], (2.0, 0.8), crys('#c8faff', '#5fe0ff', '#38b0f4', lit=0.3))
    # wings: an armoured arm, a hand of gold, long blades of light fanned from it
    for sx in (-1, 1):
        o, f, up_ = V(sx * 6.6, -23, -12), unit(V(sx * 0.62, 0, 0.78)), V(0, -1, 0); P = lambda a, b: o + f * a + up_ * b; nrm = unit(np.cross(f, up_)); w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, tuple(o), anim='sway', ax=2, amp=0.2, speed=0.07)
        E_, H = P(7, 16), P(18, 34); round_link(w, [o, E_, H], (4.6, 3.4), frame, step=4)
        for A, B, ww in ((o, E_, 5.4), (E_, H, 4.8)): m = (A + B) / 2; d = unit(B - A); CI.seg(w, tuple(m - d * 6.4 + up_ * 1.8), tuple(m + d * 6.4 + up_ * 1.8), ww, 3.2, plate, up=tuple(nrm)); CI.seg(w, tuple(m - d * 5 - nrm * 2.4), tuple(m + d * 5 - nrm * 2.4), ww * 0.8, 1.4, shell, up=tuple(nrm)); CI.seg(w, tuple(m - d * 5 + nrm * 2.4), tuple(m + d * 5 + nrm * 2.4), ww * 0.8, 1.4, shell, up=tuple(nrm)); CI.seg(w, tuple(m - d * 3 - nrm * 3.2), tuple(m + d * 3 - nrm * 3.2), 1.6, 0.6, light, up=tuple(nrm)); CI.seg(w, tuple(m - d * 3 + nrm * 3.2), tuple(m + d * 3 + nrm * 3.2), 1.6, 0.6, light, up=tuple(nrm))
        for q, z in ((E_, 6.0), (H, 7.6)): CI.seg(w, tuple(q - up_ * z / 2), tuple(q + up_ * z / 2), z, 5.0, gold, up=tuple(nrm)); CI.seg(w, tuple(q - up_ * z * 0.3), tuple(q + up_ * z * 0.3), z * 0.6, 5.8, plate, up=tuple(nrm)); CI.seg(w, tuple(q - up_ * 1.3), tuple(q + up_ * 1.3), 2.6, 6.6, light, up=tuple(nrm))
        for k, (deg, L, wd) in enumerate(((74, 40, 6.0), (54, 50, 7.4), (34, 54, 7.8), (13, 52, 7.6), (-9, 47, 7.2), (-31, 40, 6.6), (-54, 32, 6.0))):
            a = math.radians(deg); d = unit(f * math.cos(a) + up_ * math.sin(a)); q0 = H + d * 4; m = blade(k % 2, cut='point'); CI.seg(w, tuple(q0 - d * 1), tuple(q0 + d * 5), wd * 0.7, 3.0, gold, up=tuple(nrm)); CI.seg(w, tuple(q0 + d * 3), tuple(q0 + d * L), wd, 0.0, m, up=tuple(nrm)); CI.seg(w, tuple(q0 + d * 3), tuple(q0 + d * L * 0.8), wd * 0.36, 1.6, blade(k % 2), up=tuple(nrm))
        for k, (t, deg, L) in enumerate(((0.75, -66, 24), (0.5, -74, 21), (0.25, -82, 18), (0.0, -88, 14))): a = math.radians(deg); d = unit(f * math.cos(a) + up_ * math.sin(a)); q0 = E_ + (H - E_) * t; CI.seg(w, tuple(q0 + d * 2), tuple(q0 + d * L), 5.4, 0.0, blade(k + 1, cut='point'), up=tuple(nrm)); CI.seg(w, tuple(q0 + d * 1), tuple(q0 + d * 4.4), 3.6, 2.6, gold, up=tuple(nrm))
        for k in range(4): q = H + f * (16 + k * 9) + up_ * (30 - k * 15); CI.cbox(w, tuple(q), (2.0, 2.0, 2.0), blade(k), rot=(0.6, 0.4 * k, 0.6))
    p, b, n = V(0, -14, 27), body, 14
    for i in range(n):
        t = i / n; ww = 5.0 * (1 - t) + 1.9; q = p + V(0, 2.4 - i * 0.46 if i < 9 else -1.2 - (i - 9) * 0.4, 5.8); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.08, speed=0.05); round_link(b, [p, q], (ww * 1.3, ww * 1.2), frame, step=6); m = (p + q) / 2
        pl(b, tuple(m + V(0, -ww * 0.66, 0)), (ww * 1.3, 1.3, 5.4), (-math.atan2(q[1] - p[1], 5.8) + 0.16, 0, 0)); [pl(b, tuple(m + V(sx * ww * 0.68, 0, 0)), (1.2, ww * 1.1, 5.2), (0, sx * 0.14, 0), plate if ww > 3 else shell) for sx in (-1, 1)]
        if i % 2 == 0: shard(b, m + V(0, -ww * 0.7, 0), m + V(0, -ww * 0.7 - 5.4, 5.6), 1.6, blade(i), d=2.8)
        p = q
    for k, (dx, dy, L) in enumerate(((0, -9, 22), (0, 5, 19), (7, -4, 20), (-7, -4, 20), (5, 3, 16), (-5, 3, 16))): d = unit(V(dx, dy, 20)); CI.seg(b, tuple(p - d), tuple(p + d * 4), 3.0, 3.0, gold); shard(b, p + d * 2, p + d * L, 3.4, blade(k), d=1.4)
    r.height = 24.0 + 63.0
    return r


# ============================================================================================================= Eomaia
@recipe
def eomaia():
    r = rig('eomaia', td=1); rng = np.random.default_rng(21)
    cream = vox('#e9dfca', amp=0.12, sc=3, mix=[('#fbf6ea', 0.4, 2.6), ('#cdbd9f', 0.3, 2.2)]); gold = vox('#c9a04e', amp=0.18, mix=[('#efd48c', 0.35, 1.8), ('#94702e', 0.28, 1.8)]); glass = vox('#6fc8d8', amp=0.2, mix=[('#d0f6fa', 0.4, 1.4)], lit=0.35, edge=0); cloth = vox('#3f6f8c', amp=0.16, mix=[('#5a90ac', 0.35, 2.4)], rim='#d8b05a')
    mane = vox('#e4d4b0', grad=[(0, '#f7f0df'), (0.5, '#ead9b6'), (0.8, '#cfae72'), (1, '#a87c3e')], amp=0.16, gj=0.24, cut='feather'); ivory = vox('#f4ecd8', grad=[(0, '#d8c8a4'), (0.4, '#f4ecd8'), (1, '#fffdf4')], amp=0.08); antler = vox('#a87a3e', grad=[(0, '#7a5628'), (0.6, '#b98a48'), (1, '#e6c480')], amp=0.18)
    quill = lambda k: vox('#f0e8d6', grad=[(0, '#d9c9a0'), (0.25, '#8fb4bc'), (0.52, '#5f98aa'), (0.76, '#dfe6de'), (1, '#fffdf6')] if k else [(0, '#e6d8b8'), (0.4, '#f7f1e2'), (1, '#fffef8')], amp=0.12, gj=0.16, cut='feather')
    finm = vox('#7fb6c4', grad=[(0, '#4f8698'), (0.5, '#7fbac8'), (0.82, '#c4e4e4'), (1, '#f6fffa')], amp=0.16, cut='feather')
    def fur(P, face, wn):
        s = blend(tile(P, '#ece2ce'), '#fcf8ee', (vnoise(P, 4, 71) - 0.45) * 5); s = blend(s, '#cbb994', (vnoise(P, 3, 72) - 0.6) * 5); s = s * np.where(np.mod(P[..., 0] * 0.8 + P[..., 2] + np.floor(P[..., 1] / 4) * 2, 4) < 1, 0.92, 1.02)[..., None]
        w = np.clip((P[..., 2] - 6 - 0.9 * (P[..., 1] + 14) * (P[..., 1] > -14) + 7 * (vnoise(P, 5, 73) - 0.5)) / 6, 0, 1); q = P[..., 1] + 0.3 * P[..., 2]; sc = blend(tile(P, '#5f93a8'), '#8fbecb', (vnoise(P, 3, 74) - 0.42) * 5); sc = blend(sc, '#3f6c84', (vnoise(P, 2.4, 75) - 0.6) * 6) * np.where((np.mod(q, 3.0) < 1.0) | (np.mod(P[..., 0] + P[..., 2] + np.floor(q / 3) * 1.5, 3.0) < 0.8), 0.8, 1.06)[..., None]
        return s * (1 - w[..., None]) + sc * w[..., None]
    coat = field(fur, '#ece2ce', amp=0.12); root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, -10, 0), anim='breath')
    trunk = lambda P: su(su(el(P, (0, -17, -14), (13.5, 14, 14)), el(P, (0, -14, 8), (10.5, 10.5, 18)), 6), el(P, (0, -14, 24), (11.5, 12.5, 11.5)), 5)
    carve(body, trunk, (-17, -34, -30), (17, 0, 38), 1.5, coat)
    # the mane: five falls of long tufts from the neck over the breast, cream at the root and gold at the end
    lk = [r.bone('mane_lock%d' % i, body, (0, -26, -16), anim='hair', amp=0.02, speed=0.05, phase=i * 0.7, drag=0.1) for i in range(9)]
    for ring, (rad, y0, z0, L, n) in enumerate(((8.6, -38, -23, 13, 18), (9.6, -34, -19, 16, 20), (11.0, -29, -15, 18, 20), (12.4, -25, -18, 19, 18), (12.6, -19, -21, 18, 16), (10.4, -12, -23, 15, 12))):
        for k in range(n):
            a = (k + 0.5 * (ring % 2)) / n * 2 * math.pi; s, c = math.sin(a), math.cos(a)
            if ring > 2 and c > 0.35: continue
            o = V(s * rad, y0 - c * rad * (0.8 if ring < 2 else 0.55) if ring < 3 else y0 + 0.8 * abs(s), z0 - (2 if ring < 2 else 6) * max(0, -c) + (6 * c if ring < 3 else -4.0 * (1 - abs(s)))); d = unit(V(s * 0.85, 0.35 - 0.8 * c, 0.6)) if ring < 2 else unit(V(s * (0.62 - 0.1 * ring), 0.9 - (1.1 * c if c > 0 else 0), (-0.2 if c < 0.3 else 0.55) + 0.12 * abs(s))); nn = unit(V(s, -0.3, -0.7 if c < 0.4 else 0.2)); plume(lk[(k + ring) % 9], o, d + V(*rng.uniform(-0.08, 0.08, 3)), L * rng.uniform(0.74, 1.22), 4.6, mane, face=tuple(nn), thick=1.1)
    # harness: collar, pendant, a cloth on the back, tassels
    for sx in (-1, 1): link(body, [(sx * 13, -28, -17), (sx * 13.6, -19, -27), (sx * 7, -11, -36), (0, -7.6, -38.4)], (2.2, 1.8), gold, step=3)
    CI.cbox(body, (0, -7, -39), (8.4, 9.4, 2.0), gold, rot=(-0.1, 0, 0)); CI.cbox(body, (0, -7, -40.0), (4.6, 5.8, 1.8), crys('#4fc0d8', '#c8f6ff', lit=0.35)); shard(body, (0, -2.4, -39), (0, 4.4, -38.4), 2.8, gold)
    for z, w, y in ((-1, 9, -25.4), (7, 9.4, -24.8), (15, 9.4, -25.6)): CI.box(body, (-w, y - 0.6, z - 4.2), (w, y + 1.0, z + 4.2), cloth); [CI.box(body, (sx * w - 0.6, y, z - 4.2), (sx * w + 0.9 * sx + 0.6 * sx, y + 11, z + 4.2), cloth, rot=(0, 0, -sx * 0.14), pivot=(sx * w, y, z)) for sx in (-1, 1)]
    for sx in (-1, 1):
        for z in (-4, 3, 11, 18): CI.cbox(body, (sx * 11.6, -13.4, z), (1.6, 1.8, 1.8), gold); CI.cbox(body, (sx * 11.8, -10.6, z), (1.4, 4.4, 1.4), cream)
    CI.cbox(body, (0, -26.4, 7), (5.4, 1.4, 5.4), gold, rot=(0, 0.785, 0)); CI.cbox(body, (0, -27.0, 7), (2.8, 1.4, 2.8), glass, rot=(0, 0.785, 0))
    neck = r.bone('neck', body, (0, -27, -20), anim='sway', ax=1, amp=0.03, speed=0.04); carve(neck, lambda P: cap(P, (0, -25, -16), (0, -35, -27), 9.5, 8), (-12, -46, -38), (12, -14, -8), 1.5, coat); head = r.bone('head', neck, (0, -36, -27), anim='head')
    def skull(P): Q = mirror(P); d = su(el(P, (0, -39, -30), (8.6, 8.2, 8.4)), bx(P, (-4.4, -39.2, -45), (4.4, -32.4, -34), 2.0), 3); d = su(d, el(P, (0, -39.4, -39), (3.4, 2.6, 7)), 2); d = su(d, el(Q, (6.2, -34.6, -32), (4, 4.6, 5.4)), 2.5); return su(d, cap(Q, (2.4, -43.2, -37), (6.4, -43.6, -32), 1.4, 1.8), 1.0)
    carve(head, skull, (-13, -50, -48), (13, -28, -20), 1.0, vox('#ece2ce', amp=0.12, sc=3, mix=[('#fcf8ee', 0.4, 2.6), ('#cbb994', 0.26, 2.2)]))
    CI.rbox(head, (-2.6, -39.8, -46.4), (2.6, -36.6, -43.6), vox('#4a3a34', amp=0.14), bevel=0.6); CI.box(head, (-0.5, -36.8, -45.8), (0.5, -33.4, -45.0), vox('#6a5448', edge=0)); CI.box(head, (-4.0, -33.8, -45.4), (4.0, -33.1, -36), vox('#6a5448', edge=0))
    for sx in (-1, 1):
        CI.cbox(head, (sx * 4.7, -40.6, -37.9), (2.0, 3.4, 1.0), vox('#f0b430', grad=[(0, '#a86a14'), (0.5, '#f0b430'), (1, '#ffe07a')], edge=0, lit=0.15)); CI.cbox(head, (sx * 3.4, -40.6, -37.9), (0.9, 3.4, 0.8), vox('#fffdf6', edge=0)) if False else None; CI.cbox(head, (sx * 4.7, -40.6, -38.3), (0.8, 2.8, 0.6), vox('#241408', edge=0))
        for k in range(3): plume(head, (sx * (6.6 + k * 0.5), -44.4 + k * 1.0, -29 + k), (sx * (0.7 + k * 0.2), -0.9 + k * 0.34, 0.35), 9.4 - k * 1.4, 4.6, mane, face=(0, 0, -1), thick=1.0)
        link(head, [(sx * 4.4, -33.4, -41), (sx * 8.0, -28.6, -43.6), (sx * 10.6, -24.4, -48), (sx * 11.0, -23.6, -53.6), (sx * 9.4, -26.4, -58.0)], (4.4, 1.7), ivory, step=1.8); CI.cbox(head, (sx * 6.8, -30.4, -42.8), (5.0, 5.0, 2.2), gold, rot=(-0.5, sx * 0.6, 0)); CI.cbox(head, (sx * 11.0, -24.0, -50.4), (4.0, 4.0, 1.8), gold, rot=(0.1, 0, 0)); shard(head, (sx * 3.0, -33.2, -44), (sx * 3.0, -29.8, -44.4), 1.6, ivory)
        # antlers like a tree, lamps in their branches
        B = [V(sx * 4.4, -46, -30), V(sx * 8.4, -53, -27), V(sx * 14.6, -58, -25), V(sx * 21, -63.4, -26), V(sx * 24, -70.4, -28)]; link(head, B, (3.6, 1.5), antler, step=2.6); ends = []
        for i, t, d, L in ((1, 0.2, (0.05, -1, -0.5), 13), (1, 0.8, (-0.1, -1, 0.2), 15), (2, 0.4, (0.15, -1, -0.25), 14), (2, 0.9, (0.4, -0.7, 0.6), 11), (3, 0.3, (0.9, -0.55, -0.2), 10), (0, 0.6, (0.3, -0.35, -1), 9)): q = B[i] + (B[i + 1] - B[i]) * t; e = q + unit(V(sx * d[0], d[1], d[2])) * L; m = (q + e) / 2 + V(sx * 1.0, 0.8, 0); link(head, [q, m, e], (2.4, 1.0), antler, step=2.4); shard(head, m, m + unit(V(sx * -0.5, -0.8, 0.3)) * 4.4, 1.3, antler); ends.append(e)
        for j, q in enumerate((B[2] + V(0, 1, 0), B[3] + V(0, 1, 0), B[2] + (B[3] - B[2]) * 0.5 + V(0, 1, 0))): cb = r.bone('charm%d' % (j if sx < 0 else j + 3), head, tuple(q), anim='hair', amp=0.08, speed=0.06, phase=j + sx, drag=0.1); lantern(cb, tuple(q), 3.4 + j * 1.6, gold, glass, 1.2)
    CI.cbox(head, (0, -45.8, -34.6), (11.0, 2.8, 5.0), gold, rot=(-0.3, 0, 0)); [shard(head, (x, -46.4, -36), (x * 1.2, -52.4 + abs(x) * 0.5, -34.4), 2.2, gold) for x in (-4.6, -2.3, 2.3, 4.6)]; shard(head, (0, -45, -37.4), (0, -55, -34.6), 3.4, gold); CI.cbox(head, (0, -46.0, -38.0), (2.8, 3.6, 1.6), crys('#4fc0d8', '#d8fbff', lit=0.35), rot=(-0.3, 0, 0))
    jaw = r.bone('jaw', head, (0, -33, -33), rot=(0.05, 0, 0), anim='jaw'); carve(jaw, lambda P: su(bx(P, (-3.6, -33.0, -43.4), (3.6, -30.0, -32), 1.2), el(P, (0, -31.4, -32), (6, 3, 4)), 1.4), (-8, -34, -46), (8, -26, -26), 1.0, cream)
    for k in range(7): x = (k - 3) * 1.5; plume(jaw, (x, -30.6, -41.4 + abs(x) * 0.5), (x * 0.04, 1, -0.05), 9.4 - abs(x) * 0.9, 2.4, vox('#b9b8b4', grad=[(0, '#d8d4c8'), (1, '#8f979c')], amp=0.14, cut='feather'), thick=0.8)
    # paws, rings of gold
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, J, w in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', [V(sx * 9.6, -14, -15), V(sx * 11.4, 3, -14), V(sx * 11.4, 19, -16)], (7.6, 5.8, 5.0)), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', [V(sx * 8.8, -11, 24), V(sx * 11, 2.5, 18), V(sx * 11, 19, 25)], (8.6, 5.6, 4.6))):
            up = r.bone(nm, body, tuple(J[0]), anim=an); carve(up, lambda P: cap(P, J[0], J[1], w[0], w[1]), tuple(np.minimum(J[0], J[1]) - 10), tuple(np.maximum(J[0], J[1]) + 10), 1.5, coat, hide=lambda P: trunk(P) < -2); low = r.bone(nm + '_low', up, tuple(J[1]), anim='knee'); F = V(J[2][0], 21.6, J[2][2] - 2.4)
            carve(low, lambda P: np.maximum(su(cap(P, J[1], J[2], w[1] * 0.96, w[2] * 0.9), el(P, tuple(F), (6.2, 3.8, 7.0)), 2), P[..., 1] - 24), tuple(np.minimum(J[1], F) - 10), (max(J[1][0], F[0]) + 10, 24, max(J[1][2], J[2][2]) + 9), 1.5, cream)
            for k in range(4): x = F[0] + (k - 1.5) * 2.9; CI.rbox(low, (x - 1.4, 20.2, F[2] - 8.6), (x + 1.4, 24, F[2] - 4), cream, bevel=0.6); CI.box(low, (x - 0.7, 22.2, F[2] - 10.2), (x + 0.7, 24, F[2] - 8.4), vox('#5a4638', edge=0.3))
            for y, g in ((14.6, 1.1), (6.0, 0.8)): t = (y - J[1][1]) / (J[2][1] - J[1][1]); q = J[1] + (J[2] - J[1]) * t; CI.rbox(low, tuple(q + V(-w[1] - g, -1.1, -w[1] - g)), tuple(q + V(w[1] + g, 1.1, w[1] + g)), gold, bevel=1.8)
            CI.cbox(low, (J[2][0] + sx * (w[2] + 1.6), 12.4, J[2][2]), (1.6, 4.4, 3.4), gold); CI.cbox(low, (J[2][0] + sx * (w[2] + 2.3), 12.4, J[2][2]), (1.0, 2.4, 1.8), glass); [plume(low, J[2] + V(sx * 1.0, -4 - k * 3, 4), V(sx * 0.5, -0.2, 1), 9 - k * 1.6, 3.6, finm, face=(sx, 0, 0)) for k in range(3)]
    # wings: feathers in three rows, cream over sea-green over white, gold along the arm
    for sx in (-1, 1):
        o, f, up_ = V(sx * 10, -27, -8), unit(V(sx * 0.84, 0, 0.54)), V(0, -1, 0); P = lambda a, b: o + f * a + up_ * b; nrm = unit(np.cross(f, up_)); w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, tuple(o), anim='sway', ax=2, amp=0.18, speed=0.06); A = [o, P(10, 14), P(22, 30), P(37, 39)]
        round_link(w, A, (7.0, 3.4), cream, step=4); link(w, [q + up_ * 2.4 for q in A], (2.2, 1.6), gold, step=5); at = lambda t: A[min(2, int(t * 3))] + (A[min(2, int(t * 3)) + 1] - A[min(2, int(t * 3))]) * (t * 3 - min(2, int(t * 3)))
        for row, (n, L0, L1, ww, km, off) in enumerate(((14, 26, 47, 6.6, 1, 0.0), (12, 18, 30, 6.0, 1, 1.0), (11, 9, 15, 5.4, 0, 2.0))):
            for k in range(n):
                t = min(0.999, (k + 0.5) / n); a = math.radians(-84 + 88 * t ** 1.3); d = unit(f * math.cos(a) + up_ * math.sin(a)); [plume(w, at(t) + nrm * e * off, d, L0 + (L1 - L0) * t, ww, quill(km if row else (1 if t < 0.72 else 0)), face=tuple(nrm)) for e in ((1, -1) if off else (0,))]
        for t in (0.34, 0.67, 0.97): q = at(t); CI.seg(w, tuple(q - up_ * 2.6), tuple(q + up_ * 3.4), 5.6, 6.4, gold, up=tuple(nrm)); CI.seg(w, tuple(q - up_ * 1.0), tuple(q + up_ * 1.6), 2.6, 7.4, glass, up=tuple(nrm)); lantern(w, tuple(q - nrm * 3.4 - up_ * 2.6), 5.0, gold, glass, 1.2)
        shard(w, A[-1], A[-1] + unit(f + up_ * 0.6) * 7, 3.0, gold)
    p, b = V(0, -15, 33), body
    for i, (L, w0, w1, dy) in enumerate(((13, 7.6, 6.2, 5.0), (13, 6.2, 4.8, 6.4), (12, 4.8, 3.6, 5.0), (12, 3.6, 2.4, 1.0))):
        q = p + V(0, dy, math.sqrt(L * L - dy * dy)); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.1, speed=0.05); carve(b, lambda P: cap(P, p, q, w0, w1), tuple(np.minimum(p, q) - w0 - 1), tuple(np.maximum(p, q) + w0 + 1), 1.5, field(lambda P, face, wn: fur(np.stack([P[..., 0], np.minimum(P[..., 1], -15), P[..., 2]], -1), face, wn), '#5f93a8', amp=0.12)); m = (p + q) / 2
        for k in range(3): z = p + (q - p) * (k + 0.5) / 3; plume(b, z + V(0, -w0 * 0.7, 0), V(0, -0.9, 1), 8.4 - i, 4.4, finm, face=(1, 0, 0), thick=0.7)
        CI.rbox(b, tuple(q + V(-w1 - 0.6, -w1 - 0.6, -1.4)), tuple(q + V(w1 + 0.6, w1 + 0.6, 0.6)), gold, bevel=1.4); p = q
    for sx in (-1, 1):
        for k in range(7): a = -0.75 + k * 0.27; plume(b, p, V(sx * (0.85 - 0.06 * k), math.sin(a) * -1.0, math.cos(a) * 0.9), 23 - abs(k - 2.4) * 2.4, 6.0, finm, face=(-sx * 0.6, 0, 1))
    lantern(b, tuple(p + V(0, 2, 1)), 4.0, gold, glass, 1.3)
    r.height = 24.0 + 47.0
    return r


# ========================================================================================================== Yggdrasil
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
    isle = field(isle_c, '#857c70', amp=0.18); water = vox('#7cc4f2', grad=[(0, '#d8f2ff'), (0.3, '#74bff0'), (1, '#b8e4fb')], amp=0.22, sc=1.5, cut='ragged', lit=0.12); vine = vox('#5f9a3c', grad=[(0, '#3f7430'), (0.7, '#74b04a'), (1, '#c8e89a')], amp=0.22, cut='ragged'); gold = vox('#d0a850', amp=0.18, mix=[('#f0d88c', 0.35, 1.8)]); cloud = vox('#f2f6fa', amp=0.06, sc=3, edge=0.3)
    root = r.bone('root', None, (0, 24, 0), anim='root'); trunk = r.bone('body', root, (0, 10, 0), anim='sway', ax=2, amp=0.008, speed=0.02)
    # the isle it stands on, falls over its edge; the trunk and the roots that hold it
    carve(trunk, lambda P: np.where(P[..., 1] < 20, 9.0, np.hypot(P[..., 0], P[..., 2]) - (21 + 3 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 5) - np.clip(P[..., 1] - 22, 0, 99) * 1.35) - 3 * (vnoise(P, 5, 101) - 0.5) * 2), (-27, 20, -27), (27, 40, 27), 2.0, isle)
    RT = [(k * 2 * math.pi / 9 + 0.25, 15 + (k * 5) % 7) for k in range(9)]
    def tree(P):
        d = path(P, [(0, 21, 0), (0, 8, 0), (0.8, -8, 0), (0, -22, 0)], (10.5, 7.8, 7.0, 8.4), k=4)
        for a, L in RT: d = su(d, path(P, [(math.cos(a) * 5, 9, math.sin(a) * 5), (math.cos(a) * L * 0.62, 17, math.sin(a) * L * 0.62), (math.cos(a) * L, 20.6, math.sin(a) * L), (math.cos(a) * L * 1.22, 25, math.sin(a) * L * 1.22)], (3.4, 2.8, 2.0, 1.2)), 2.5)
        return d + 1.1 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 7 + P[..., 1] * 0.22)
    carve(trunk, lambda P: np.maximum(tree(P), -np.maximum(np.abs(P[..., 0]) - 2.4, np.maximum(-P[..., 2] * -1 + 0, 11.5 - P[..., 1]) if False else np.maximum(P[..., 2] + 4, 12.5 - P[..., 1]))), (-28, -28, -28), (28, 27, 28), 1.75, bark)
    CI.box(trunk, (-2.6, 12.4, -5.4), (2.6, 21, -4.4), vox('#ffe9a0', amp=0.2, lit=0.5, edge=0)); [CI.box(trunk, (-3.4 - k * 0.5, 20.4 - k * 0.0 + k * 0.9 - 0.8, -9.6 - k * 1.8), (3.4 + k * 0.5, 22, -8.0 - k * 1.8), vox('#b8ac98', amp=0.16)) for k in range(4)]
    for a, w, L in ((0.5, 5.0, 17), (2.0, 4.0, 14), (3.3, 5.4, 18), (4.4, 3.6, 13), (5.5, 4.4, 15)): x, z = math.cos(a) * 22.6, math.sin(a) * 22.6; CI.box(trunk, (x - w / 2, 21, z), (x + w / 2, 21 + L, z), water, rot=(0, math.pi / 2 - a, 0), pivot=(x, 0, z))
    crown = r.bone('crown', trunk, (0, -18, 0), anim='sway', ax=2, amp=0.012, speed=0.025)
    # boughs, each to its own cloud of leaves; nine worlds hang between them
    BG = [(k * 2 * math.pi / 7 + 0.1, 25 + (k % 3) * 3, -27 - (k * 7 % 4) * 5.0) for k in range(7)] + [(k * 2 * math.pi / 4 + 0.7, 13, -49 - (k % 2) * 6) for k in range(4)]
    def boughs(P):
        d = None
        for a, R_, y in BG: e = path(P, [(0, -20, 0), (math.cos(a) * R_ * 0.4, (y - 20) / 2 - 1, math.sin(a) * R_ * 0.4), (math.cos(a) * R_ * 0.94, y + 1, math.sin(a) * R_ * 0.94)], (5.0, 3.2, 1.8)); d = e if d is None else su(d, e, 2)
        return d
    carve(crown, boughs, (-32, -56, -32), (32, -16, 32), 2.0, bark)
    for k, (a, R_, y) in enumerate(BG + [(0, 0, -62)]):
        c = V(math.cos(a) * R_, y, math.sin(a) * R_); q = (10.4, 4.8, 10.4) if k < 7 else (9.4, 5.0, 9.4) if k < 11 else (9.6, 6.0, 9.6)
        carve(crown, lambda P: np.minimum(el(P, tuple(c), q), el(P, tuple(c + V(2.0, -4.0, 1.0)), (q[0] * 0.66, q[1] * 0.8, q[2] * 0.66))) + 3.4 * (vnoise(P, 4.0, 110 + k) - 0.5) + 2.0 * np.maximum(0, P[..., 1] - c[1] - 1) * 0.3, tuple(c - V(16, 14, 16)), tuple(c + V(16, 9, 16)), 2.25, leaf)
        for j in range(7 if k < 7 else 4):
            b = rng.uniform(0, 2 * math.pi); x, z = c[0] + math.cos(b) * q[0] * 0.74, c[2] + math.sin(b) * q[2] * 0.74; L = rng.uniform(7, 17); CI.box(crown, (x - 1.3, c[1] + 2, z), (x + 1.3, c[1] + 2 + L, z), vine, rot=(0, b, 0), pivot=(x, 0, z))
    WC = [('#ffd75e', '#fff3b8', '#c98a1e'), ('#4fb4f2', '#c8f0ff', '#2a6ac0'), ('#e07ad8', '#ffd0f4', '#9a3aa8'), ('#58c878', '#d8ffc8', '#2a8a4a'), ('#a9d8f8', '#ffffff', '#6a9ad0'), ('#8a7af0', '#d8d0ff', '#4a3ab0'), ('#ff9a5a', '#ffe0b0', '#c8502a'), ('#f0ece0', '#ffffff', '#b8b09a'), ('#ff7a8a', '#ffd0d0', '#b83a50')]
    spots = [(0, -53, -20), (-17, -46, -18), (17, -45, -19), (-29, -31, -13), (28, -30, -14), (-11, -30, -25), (12, -29, -25), (-17, -37, 24), (19, -39, 22)]
    for k, ((x, y, z), (c0, c1, c2)) in enumerate(zip(spots, WC)):
        b = r.bone('world%d' % (k + 1), crown, (x, y, z), anim='pulse', amp=0.05, speed=0.05, phase=k); R_ = 6.4 if k == 0 else 5.4
        def world(P, face, wn, c0=c0, c1=c1, c2=c2, k=k): s = blend(tile(P, c0), c1, (vnoise(P, 2.6, 130 + k) - 0.5) * 8); s = blend(s, c2, (vnoise(P, 2.2, 150 + k) - 0.6) * 9); return s, np.full(P.shape[:-1], 0.3)
        carve(b, lambda P: el(P, (x, y, z), (R_, R_, R_)), (x - R_ - 1, y - R_ - 1, z - R_ - 1), (x + R_ + 1, y + R_ + 1, z + R_ + 1), 1.0, field(world, c0, amp=0.12))
        for h in range(3):
            for j in range(16): t = j * math.pi / 8; d = V(math.cos(t), math.sin(t), 0); A = R3(0, h * math.pi / 3, 0) if h < 3 else np.eye(3); d1 = V(math.cos(t + math.pi / 8), math.sin(t + math.pi / 8), 0); q0, q1 = V(x, y, z) + A @ d * (R_ + 0.7), V(x, y, z) + A @ d1 * (R_ + 0.7); CI.seg(b, tuple(q0), tuple(q1), 0.7, 0.7, gold, ext=0.2)
        CI.cbox(b, (x, y - R_ - 1.4, z), (2.0, 1.6, 2.0), gold, rot=(0, 0.785, 0)); link(b, [(x, y - R_ - 1.6, z), (x * 0.96, y - R_ - 6, z * 0.96)], 0.6, gold)
    # little isles and clouds about the trunk, turning slowly
    o = r.bone('orbit', root, (0, 10, 0), anim='spin', speed=0.004, cast=0.0)
    for k in range(6):
        a = k * math.pi / 3 + 0.3; R_ = 30 + (k % 2) * 3; c = V(math.cos(a) * R_, 6 + (k * 7) % 13, math.sin(a) * R_); w = 5.4 - (k % 3) * 0.8
        carve(o, lambda P: np.where(P[..., 1] < c[1], 9.0, np.hypot(P[..., 0] - c[0], P[..., 2] - c[2]) - (w - (P[..., 1] - c[1] - 1) * 0.62) - 1.4 * (vnoise(P, 3, 120 + k) - 0.5) * 2), tuple(c - V(8, 0, 8)), tuple(c + V(8, 11, 8)), 1.5, isle); carve(o, lambda P: el(P, tuple(c + V(0, -4.6, 0)), (4.4, 3.0, 4.4)) + 2.0 * (vnoise(P, 2.4, 140 + k) - 0.5), tuple(c - V(6, 9, 6)), tuple(c + V(6, 0, 6)), 1.5, leaf); link(o, [c + V(0, 1, 0), c + V(0, -4, 0)], 1.5, bark); CI.box(o, (c[0] - 1.4, c[1] + 1, c[2] - w), (c[0] + 1.4, c[1] + 12, c[2] - w), water)
    for k in range(7):
        a = k * 0.9 + 0.8; R_ = 17 + (k * 5) % 12; y = -8 + (k * 5) % 13
        for j in range(4): CI.cbox(o, (math.cos(a) * R_ + (j - 1.5) * 3.0, y + (j % 2) * 1.2, math.sin(a) * R_ + (j % 2) * 1.6), (5.6 - abs(j - 1.5), 1.6, 4.2 - (j % 2)), cloud)
    r.height = 77.0 + 10.0
    return r


# ========================================================================================================== familiars
def two_eyes(bone, y, z, dx, iris, w=1.0, white=True, dark=None, h=1.0):
    """The people's eyes (two squares one over the other, dark over bright, the white outside) on a familiar's face."""
    from colors import shade
    for sx in (-1, 1):
        CI.cbox(bone, (sx * dx, y - h / 2, z), (w, h, 0.2), vox(dark or shade(iris, 0.5), edge=0, amp=0.02)); CI.cbox(bone, (sx * dx, y + h / 2, z), (w, h, 0.2), vox(iris, edge=0, amp=0.02))
        if white: CI.cbox(bone, (sx * (dx + w), y, z), (w, 2 * h, 0.2), vox('#f6f4f2', edge=0, amp=0.02))


@recipe
def familiar_beast():
    # エオマイアの仔: a round cream cub with a ruff of tufts, two soft antlers with a lamp, a blue scaled tail with a fin, small wings
    r = rig('familiar_beast'); cream = vox('#efe6d2', amp=0.1, sc=2, mix=[('#fdf9ef', 0.4, 1.6), ('#d3c3a2', 0.24, 1.6)]); gold = vox('#c9a04e', amp=0.16, mix=[('#efd48c', 0.35, 1.2)]); tuft = vox('#e4d4b0', grad=[(0, '#fbf5e6'), (0.6, '#e4cf9e'), (1, '#b88a48')], amp=0.14, cut='feather'); fin_ = vox('#7fb6c4', grad=[(0, '#4f8698'), (0.6, '#8fc8d4'), (1, '#f0fffa')], amp=0.14, cut='feather'); blue = vox('#5f93a8', amp=0.16, scale=1.0, mix=[('#8fbecb', 0.35, 1.6)]); antler = vox('#a87a3e', grad=[(0, '#7a5628'), (1, '#e6c480')], amp=0.14)
    root = r.bone('root', None, (0, 24, 0), anim='root'); body = r.bone('body', root, (0, 18, 0), anim='breath')
    carve(body, lambda P: el(P, (0, 17.8, 1.2), (3.6, 3.4, 4.8)), (-5, 13, -5), (5, 22, 7), 0.5, field(lambda P, face, wn: blend(blend(tile(P, '#efe6d2'), '#fdf9ef', (vnoise(P, 1.6, 7) - 0.45) * 5), '#6fa3b6', np.clip((P[..., 2] - 2.6 + (17 - P[..., 1]) * 0.4 + (wn - 0.5) * 1.4) / 0.8, 0, 1)), '#efe6d2', amp=0.1))
    head = r.bone('head', body, (0, 14.4, -3), anim='head'); carve(head, lambda P: su(el(P, (0, 11.4, -5.6), (4.0, 3.6, 3.7)), el(P, (0, 13.0, -8.8), (1.7, 1.2, 1.2)), 0.8), (-5, 7, -11), (5, 16, -1), 0.5, cream)
    CI.cbox(head, (0, 12.3, -10.1), (1.1, 0.7, 0.5), vox('#5a4038', edge=0)); two_eyes(head, 11.4, -9.15, 1.7, '#e0a030', w=0.8, h=0.9)
    for sx in (-1, 1):
        for k in range(2): plume(head, (sx * 3.0, 9.4, -5.0 + k * 0.6), (sx * 1.0, -0.75 + k * 0.3, 0.25), 3.6 - k * 0.6, 2.0, tuft, thick=0.4)
        link(head, [(sx * 1.4, 8.6, -5.6), (sx * 2.2, 6.4, -5.2), (sx * 3.6, 4.8, -5.4)], (0.9, 0.5), antler, step=0.9); link(head, [(sx * 2.2, 6.4, -5.2), (sx * 1.8, 4.6, -5.8)], (0.7, 0.4), antler); lantern(head, (sx * 3.4, 5.1, -5.4), 0.9, gold, vox('#8fe8f4', lit=0.4, edge=0), 0.5)
    CI.cbox(head, (0, 8.0, -7.8), (3.4, 0.7, 1.0), gold, rot=(-0.4, 0, 0)); CI.cbox(head, (0, 7.7, -8.3), (0.9, 1.0, 0.5), crys('#4fc0d8', '#d8fbff', lit=0.35), rot=(-0.4, 0, 0.785))
    for ring, (y, L, n) in enumerate(((13.6, 4.0, 14), (15.2, 4.4, 14))):
        for k in range(n): a = (k + ring * 0.5) / n * 2 * math.pi; plume(body, (math.sin(a) * 2.7, y - math.cos(a) * 1.4, -2.8 + 1.0 * math.cos(a)), (math.sin(a) * 0.8, 0.75 - 0.9 * math.cos(a), -0.1 + 0.4 * math.cos(a)), L, 1.8, tuft, face=(math.sin(a), 0, -1), thick=0.3)
    jaw = r.bone('jaw', head, (0, 13.6, -7), rot=(0.06, 0, 0), anim='jaw'); CI.rbox(jaw, (-1.0, 13.6, -9.4), (1.0, 14.4, -7.0), cream, bevel=0.3)
    for sx in (-1, 1):
        s = 'r' if sx < 0 else 'l'
        for nm, an, z in (('leg_f' + s, 'leg_r' if sx < 0 else 'leg_l', -1.8), ('leg_b' + s, 'leg_l' if sx < 0 else 'leg_r', 4.0)): up = r.bone(nm, body, (sx * 2.2, 19, z), anim=an); CI.rbox(up, (sx * 2.2 - 1.2, 18.4, z - 1.2), (sx * 2.2 + 1.2, 21.8, z + 1.2), cream, bevel=0.4); low = r.bone(nm + '_low', up, (sx * 2.2, 21.4, z), anim='knee'); CI.rbox(low, (sx * 2.2 - 1.2, 21.2, z - 1.8), (sx * 2.2 + 1.2, 24, z + 1.0), cream, bevel=0.4); CI.rbox(low, (sx * 2.2 - 1.4, 21.4, z - 1.4), (sx * 2.2 + 1.4, 22.0, z + 1.3), gold, bevel=0.3)
        w = r.bone('wing_' + s, body, (sx * 2.8, 15.6, 0), anim='sway', ax=2, amp=0.4, speed=0.18)
        for k in range(5): a = 0.9 - k * 0.42; plume(w, (sx * (2.8 + k * 0.1), 15.6, 0.2 + k * 0.3), (sx * math.cos(a), -math.sin(a), 0.4), 7.0 - k * 0.8, 2.0, vox('#f4eee0', grad=[(0, '#d9c9a0'), (0.4, '#8fc0ca'), (1, '#fffef8')], amp=0.1, cut='feather'), face=(0, 0, -1), thick=0.2)
    p, b = V(0, 17.0, 5.4), body
    for i in range(3): q = p + V(0, -0.9 + i * -0.4, 2.3); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.2, speed=0.12); link(b, [p, q], (2.4 - i * 0.5, 1.9 - i * 0.5), blue); plume(b, p + V(0, -0.9, 0.6), (0, -1, 0.8), 2.2, 1.4, fin_, face=(1, 0, 0), thick=0.2); p = q
    for k in range(5): a = -0.9 + k * 0.45; plume(b, p, (math.sin(a), -0.35, 1.0), 4.4 - abs(k - 2) * 0.5, 1.9, fin_, face=(0, -1, 0.2), thick=0.2)
    return r


@recipe
def familiar_sprite():
    # 若葉の精: a seedling the height of a hand: a pale little body in a skirt of petals, a cap of leaves with one white flower, wings of leaf
    r = rig('familiar_sprite'); pale = vox('#f2ead2', amp=0.05, mix=[('#fbf6e6', 0.4, 1.6)], edge=0.3); hair = vox('#a8cf6a', grad=[(0, '#c4e288'), (1, '#6fa844')], amp=0.12, cut='feather'); leaf = vox('#6fae4a', grad=[(0, '#3f7a34'), (0.6, '#7ec058'), (1, '#d4f0a0')], amp=0.14, cut='leaf', quill=True); petal = vox('#ffffff', grad=[(0, '#ffe9a8'), (0.3, '#fff8ee'), (1, '#ffffff')], amp=0.05, cut='leaf'); gold = vox('#ffd76a', amp=0.14, lit=0.2)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.08); body = r.bone('body', root, (0, 17, 0), anim='float', amp=0.8, speed=0.07); head = r.bone('head', body, (0, 15, 0), anim='head')
    CI.rbox(head, (-2.6, 9.8, -2.4), (2.6, 14.8, 2.4), pale, bevel=0.5); two_eyes(head, 12.6, -2.5, 1.0, '#4aa84a', w=0.65, h=0.75)
    CI.rbox(head, (-2.9, 9.2, -2.7), (2.9, 11.0, 2.7), vox('#b4d878', amp=0.12, mix=[('#cfe898', 0.35, 1.4)]), bevel=0.5)
    for k in range(18):
        a = 2 * math.pi * k / 18; s, c = math.sin(a), math.cos(a); L = 1.6 if c < -0.72 else 2.6 if c < -0.3 else 6.0; plume(head, (s * 2.8, 9.9, c * 2.7), (s * 0.12, 1, c * 0.12), L, 1.4, hair, face=(s, 0, c), thick=0.3)
    for k in range(7): a = k * 2 * math.pi / 7 + 0.3; plume(head, (math.sin(a) * 0.6, 9.2, math.cos(a) * 0.6), (math.sin(a), -0.28, math.cos(a)), 4.2, 2.2, leaf, face=(0, -1, 0), thick=0.15)
    for k in range(5): a = k * 2 * math.pi / 5; plume(head, (1.6 + math.sin(a) * 0.3, 8.5, -1.8 + math.cos(a) * 0.3), (math.sin(a), -0.35, math.cos(a)), 1.9, 1.5, petal, face=(0, -1, 0), thick=0.15)
    CI.cbox(head, (1.6, 8.2, -1.8), (0.9, 0.8, 0.9), gold); link(head, [(-0.6, 9.0, 0.4), (-0.9, 7.0, 0.6), (-0.2, 5.6, 0.2)], (0.5, 0.35), leaf | {'cut': None}); plume(head, (-0.2, 5.8, 0.2), (0.8, -0.8, -0.2), 2.6, 1.7, leaf, thick=0.15); plume(head, (-0.2, 5.8, 0.2), (-0.9, -0.6, 0.1), 2.4, 1.6, leaf, thick=0.15)
    CI.rbox(body, (-1.4, 14.8, -1.0), (1.4, 18.0, 1.0), vox('#e2f0c0', amp=0.08), bevel=0.3)
    for ring, (n, L, y, o, m) in enumerate(((10, 4.4, 17.2, 0.62, leaf), (9, 3.4, 16.8, 0.72, petal))):
        for k in range(n): a = (k + ring * 0.5) / n * 2 * math.pi; plume(body, (math.sin(a) * 1.1, y, math.cos(a) * 1.0), (math.sin(a) * o, 1, math.cos(a) * o), L, 1.9, m, face=(math.sin(a), -0.4, math.cos(a)), thick=0.15)
    for sx in (-1, 1):
        link(body, [(sx * 1.5, 15.2, 0), (sx * 2.7, 17.0, -0.6), (sx * 2.5, 18.4, -1.4)], (0.8, 0.7), pale); CI.rbox(body, (sx * 0.7 - 0.45, 18.4, -0.5), (sx * 0.7 + 0.45, 22.4, 0.5), pale, bevel=0.15); CI.cbox(body, (sx * 0.7, 22.4, -0.1), (1.1, 0.8, 1.4), vox('#5f9a3c', amp=0.14)); w = r.bone('wing_' + ('r' if sx < 0 else 'l'), body, (sx * 0.8, 15.6, 1.1), anim='sway', ax=2, amp=0.35, speed=0.2)
        for up_, L, ww in ((-0.7, 7.4, 3.6), (0.35, 5.4, 2.8)): plume(w, (sx * 0.8, 15.8, 1.2), (sx, up_, 0.35), L, ww, vox('#b8e88a', grad=[(0, '#7ec058'), (0.6, '#c8f0a0'), (1, '#f6ffe0')], amp=0.1, cut='leaf', lit=0.12), face=(0, 0, -1), thick=0.1)
    return r


@recipe
def familiar_drone():
    # ヘファイストスの小工廠: a small silver machine, one round lens, a ring that turns, two arms with tools, a hearth beneath
    r = rig('familiar_drone'); silver = vox('#c9ced8', amp=0.12, sc=3, mix=[('#e6eaf0', 0.35, 2.4), ('#a8aebc', 0.3, 2.0)], seed=2); panel = vox('#d6dae2', amp=0.1, sc=3, rim='#a98f4e'); gold = vox('#b99a52', amp=0.16, mix=[('#dcc27c', 0.35, 1.6)]); dark = vox('#3a3e4a', amp=0.18, mix=[('#565c6c', 0.35, 1.6)]); blue = vox('#7fdcff', amp=0.16, mix=[('#e8fbff', 0.4, 1.0)], lit=0.45, edge=0); fire = vox('#ff9a3c', amp=0.22, mix=[('#ffe08a', 0.4, 1.0)], lit=0.45, edge=0)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.08); body = r.bone('body', root, (0, 15, 0), anim='float', amp=0.6, speed=0.06)
    ball(body, (0, 15, 0), 4.0, silver, step=1.0); 
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; CI.cbox(body, (math.sin(a) * 3.9, 14.2, -math.cos(a) * 3.9), (3.0, 3.4, 0.8), panel, rot=(0, -a, 0)) if abs(math.sin(a)) > 0.3 or math.cos(a) < 0 else None; CI.cbox(body, (math.sin(a) * 4.2, 17.2, -math.cos(a) * 4.0), (1.0, 0.8, 0.8), blue, rot=(0, -a, 0))
    CI.cbox(body, (0, 14.6, -3.9), (4.4, 4.4, 1.2), dark); CI.cbox(body, (0, 14.6, -4.5), (3.6, 3.6, 0.6), gold); CI.cbox(body, (0, 14.6, -4.8), (2.8, 2.8, 0.6), dark); CI.cbox(body, (0, 14.1, -5.1), (1.2, 1.0, 0.4), vox('#2f8ac8', edge=0, lit=0.3)); CI.cbox(body, (0, 15.1, -5.1), (1.2, 1.0, 0.4), blue)
    for y0, y1, w, m in ((10.2, 11.2, 4.4, gold), (9.0, 10.2, 3.0, silver), (8.4, 9.0, 3.6, gold)): CI.rbox(body, (-w / 2, y0, -w / 2), (w / 2, y1, w / 2), m, bevel=0.3)
    shard(body, (0, 8.6, 0), (0, 5.8, 0), 1.0, crys('#8fe0ff', '#ffffff', lit=0.4)); CI.box(body, (2.0, 7.4, 1.2), (3.2, 12, 2.4), dark); CI.cbox(body, (2.6, 7.2, 1.8), (1.7, 0.6, 1.7), gold)
    for y0, y1, w, m in ((18.6, 19.4, 4.2, gold), (19.4, 20.6, 2.8, dark), (20.6, 21.2, 3.4, gold)): CI.rbox(body, (-w / 2, y0, -w / 2), (w / 2, y1, w / 2), m, bevel=0.3)
    CI.cbox(body, (0, 21.6, 0), (1.8, 0.8, 1.8), fire); shard(body, (0, 21.8, 0), (0, 23.6, 0), 1.2, fire)
    for sx in (-1, 1): link(body, [(sx * 3.8, 15.6, -0.6), (sx * 6.0, 17.0, -1.6), (sx * 6.2, 18.8, -3.8)], (1.0, 0.8), dark); CI.cbox(body, (sx * 6.0, 17.0, -1.6), (1.5, 1.5, 1.5), gold, rot=(0.5, 0.5, 0)); [link(body, [(sx * 6.2 + d, 18.8, -4.0), (sx * 6.2 + d * 1.8, 19.4, -5.4), (sx * 6.2 + d * 0.8, 19.6, -6.6)], (0.7, 0.4), silver) for d in (-0.6, 0.6)]
    ring_ = r.bone('orbit', body, (0, 15, 0), anim='spin', speed=0.12, rot=(0.3, 0, 0.18))
    for k in range(20): a = k * math.pi / 10; CI.cbox(ring_, (math.cos(a) * 6.8, 15, math.sin(a) * 6.8), (0.6, 0.9 if k % 5 else 1.8, 2.16), gold if k % 5 else silver, rot=(0, -a, 0)); CI.cbox(ring_, (math.cos(a) * 7.2, 15, math.sin(a) * 7.2), (0.5, 0.9, 0.9), blue, rot=(0, -a, 0)) if k % 5 == 0 else None
    return r


@recipe
def familiar_curse():
    # 獄華の分御霊: a scrap of black feathers and grave-cloth with a skull's small face, a violet flame in each socket, a flower at its brow
    r = rig('familiar_curse'); black = vox('#2a2234', grad=[(0, '#3a3048'), (0.6, '#241c30'), (0.86, '#5a2f8a'), (1, '#b06aff')], amp=0.2, gj=0.2, cut='ragged'); fth = vox('#3a3346', grad=[(0, '#4a4258'), (0.5, '#2a2436'), (1, '#8a7a9c')], amp=0.18, cut='feather'); bone_ = vox('#e4dccd', amp=0.1, mix=[('#f6f1e6', 0.4, 1.4), ('#b8ab98', 0.26, 1.4)]); flame = vox('#c07cff', grad=[(0, '#7a35d8'), (0.5, '#c07cff'), (1, '#ffd6ff')], amp=0.16, lit=0.45, edge=0); dark = vox('#1a1322', amp=0.16); petal = vox('#c89aff', grad=[(0, '#6a3ac0'), (0.6, '#c090ff'), (1, '#f4e4ff')], amp=0.1, cut='leaf', lit=0.2)
    root = r.bone('root', None, (0, 24, 0), anim='root', hover=2.0, speed=0.09); body = r.bone('body', root, (0, 16, 0), anim='liquid', amp=0.05); head = r.bone('head', body, (0, 14.6, -0.4), anim='head')
    carve(head, lambda P: np.maximum(np.maximum(su(el(P, (0, 11.6, -0.6), (3.4, 3.3, 3.5)), bx(P, (-1.9, 12.4, -4.0), (1.9, 15.0, -0.6), 0.5), 0.8), -el(mirror(P), (1.35, 12.0, -4.0), (0.85, 1.25, 1.6))), -el(P, (0, 13.5, -4.2), (0.45, 0.6, 0.8))), (-4.5, 7.5, -5), (4.5, 16, 4), 0.5, bone_)
    for sx in (-1, 1): CI.cbox(head, (sx * 1.35, 12.0, -2.9), (1.9, 2.6, 0.4), dark); CI.cbox(head, (sx * 1.35, 11.6, -3.2), (0.8, 0.8, 0.3), vox('#8a3fe8', lit=0.4, edge=0)); CI.cbox(head, (sx * 1.35, 12.4, -3.2), (0.8, 0.8, 0.3), vox('#e6b8ff', lit=0.45, edge=0)); link(head, [(sx * 2.6, 9.6, -0.6), (sx * 4.2, 7.8, 0.2), (sx * 4.4, 5.6, 0.8)], (1.3, 0.5), vox('#4a4258', grad=[(0, '#3a3048'), (1, '#c8b8d8')], amp=0.14), step=0.9)
    for k in range(4): CI.box(head, (-1.5 + k * 0.8, 14.5, -4.15), (-1.0 + k * 0.8, 15.3, -3.8), bone_)
    for k in range(5): a = k * 2 * math.pi / 5; plume(head, (2.0, 9.6, -3.2), (math.sin(a), math.cos(a), -0.35), 2.0, 1.4, petal, face=(0, 0, -1), thick=0.15)
    CI.cbox(head, (2.0, 9.6, -3.6), (0.8, 0.8, 0.6), vox('#ffe0a0', lit=0.4, edge=0))
    for ring, (n, y, L, o, w) in enumerate(((16, 14.6, 3.2, 0.95, 1.8), (14, 15.4, 3.6, 0.6, 1.9))):
        for k in range(n): a = (k + ring * 0.5) / n * 2 * math.pi; plume(body, (math.sin(a) * 2.0, y, math.cos(a) * 1.8), (math.sin(a) * o, 0.7, math.cos(a) * o), L, w, fth, face=(math.sin(a), -0.6, math.cos(a)), thick=0.2)
    for k in range(14): a = k / 14 * 2 * math.pi; plume(body, (math.sin(a) * 1.7, 15.8, math.cos(a) * 1.5), (math.sin(a) * 0.24, 1, math.cos(a) * 0.24), 7.4 + (k * 5 % 4) * 0.7, 1.7, black, face=(math.sin(a), 0, math.cos(a)), thick=0.2)
    for sx in (-1, 1):
        link(body, [(sx * 2.6, 16.2, -0.4), (sx * 4.6, 17.4, -1.6), (sx * 4.4, 18.4, -3.6)], (1.1, 0.8), dark)
        for d in (-0.7, 0.0, 0.7): link(body, [(sx * 4.4 + d, 18.4, -3.8), (sx * 4.4 + d * 1.4, 19.0, -5.0), (sx * 4.4 + d * 1.2, 20.2, -5.4)], (0.55, 0.3), bone_)
    for k, (x, z, h) in enumerate(((-3.8, 2.4, 3.4), (4.0, 1.8, 2.8), (0.4, 4.0, 4.0))): shard(body, (x, 13.6, z), (x * 1.05, 13.6 - h, z + 0.4), 1.4, flame)
    p, b = V(0, 20.4, 1.0), body
    for i in range(3): q = p + V(0, 0.8 - i * 0.3, 2.2); b = r.bone('tail%d' % (i + 1), b, tuple(p), anim='tail', i=i, amp=0.25, speed=0.12); link(b, [p, q], (1.7 - i * 0.4, 1.3 - i * 0.4), dark if i < 2 else flame); p = q
    return r
