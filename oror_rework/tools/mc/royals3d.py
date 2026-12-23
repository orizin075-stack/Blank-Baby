"""royals3d.py: the kingdom's mobs in relief (r113, the user: "モブのテクスチャも見直して ちょいダサい"): seven roles sculpted on
RoyalModel's own parts (head, body, arms, legs, cape: the same pivots), so that every motion they have stays as it is.
python3 royals3d.py <outdir> [name ...]: meshes/royal_<role>.bin, textures/royal_<role>.png, preview/."""
import math, os, sys
import bb
from colors import hexc
import sculpt as SC
import trinkets as TK
from paint import M
from rig import Rig

BONES = [('head', None, (0, 0, 0)), ('body', None, (0, 0, 0)), ('cape', 'body', (0, 0.5, 3.6)), ('right_arm', None, (-5, 2, 0)), ('left_arm', None, (5, 2, 0)),
         ('right_leg', None, (-2, 12, 0)), ('left_leg', None, (2, 12, 0)), ('crest', 'head', (0, 0, 0))]


def C(c, **k): return M('cloth', c, **k)
def Me(c, **k): return M('metal', c, **k)


import numpy as np


def _rot(rx, ry):
    cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


class K:
    def __init__(self, key):
        bb.enable()
        self.r = Rig('royal_' + key, height=34.0); self.r.palette = True; self.r.soft = True
        self.b = {n: self.r.bone(n, p, at) for n, p, at in BONES}

    def box(self, bone, c, s, mat, rad=0.25, name='x', **kw):
        return SC.crbox(self.b[bone], c, s, mat, radius=rad, name=name, **kw)

    # ---------------------------------------------------------------- the villager
    def face(self, skin='#e0b090', eye='#2f8a4a', brow='#5a4030', beard=None, old=False, top=10.0):
        sk, sd = M('skin', skin), M('skin', '#%02x%02x%02x' % tuple(int(int(skin[i:i + 2], 16) * 0.86) for i in (1, 3, 5)))
        b = self.box
        b('head', (0, -top / 2, 0), (8, top, 8), sk, 0.5, 'skull')
        b('head', (0, -0.9, -4.9), (2.0, 4.2, 2.0), sd, 0.45, 'nose')
        br = '#%02x%02x%02x' % tuple(int(a_ * .55 + b_ * .45) for a_, b_ in zip(hexc(brow), hexc(skin)))      # (r113, "顔が怖い") thin, soft brows, apart: one dark bar over both eyes looked fierce
        [b('head', (e * 2.05, -5.55, -4.12), (2.3, 0.55, 0.42), C(br, plain=True), 0.06, 'brow') for e in (-1, 1)]
        for s in (-1, 1):
            # (r113, the user: "目は縦で", "炬珀とかのデータ確認して") Kokuhaku's: two by two, the white outside, the iris dark over its colour, unlit
            ec = '#%02x%02x%02x' % tuple(int(int(eye[i:i + 2], 16) * 0.42) for i in (1, 3, 5))
            b('head', (s * 2.5, -3.9, -4.02), (1.0, 2.0, 0.2), C('#f6f6f8', plain=True, stiff=True, flat=True), 0.02, 'white')
            b('head', (s * 1.5, -4.4, -4.02), (1.0, 1.0, 0.2), C(ec, plain=True, stiff=True, flat=True), 0.02, 'pupil')
            b('head', (s * 1.5, -3.4, -4.02), (1.0, 1.0, 0.2), C(eye, plain=True, stiff=True, flat=True), 0.02, 'iris')
            b('head', (s * 4.05, -3.6, 0.2), (0.7, 2.2, 1.6), sk, 0.2, 'ear')
        if beard:
            m = M('fur', beard)
            b('head', (0, -0.2, -4.0), (7.2, 2.6, 1.5), m, 0.3, 'beard')
            b('head', (0, 2.4 if old else 1.5, -4.2), (5.0, 4.4 if old else 1.8, 1.4), m, 0.4, 'beard_low')
            if old: b('head', (0, 5.4, -4.2), (2.8, 3.4, 1.1), m, 0.4, 'beard_tip')
            for s in (-1, 1): b('head', (s * 3.8, -2.4, -2.6), (0.9, 3.6, 3.0), m, 0.2, 'whisker')

    def emblem(self, bone, c, r, metal, gem='#4a86ff', back=False):
        q = -1 if not back else 1
        for a in (0.0, math.pi / 4):
            bb.cube(self.b[bone], (c[0] - r * 0.62, c[1] - r * 0.62, c[2] - 0.2 + q * a * 0.12), (r * 1.24, r * 1.24, 0.4), metal, rot=(0, 0, a), pivot=tuple(c), name='sun')
        bb.cube(self.b[bone], (c[0] - r * 0.32, c[1] - r * 0.32, c[2] - 0.2 + q * 0.3), (r * 0.64, r * 0.64, 0.4), M('gem', gem), rot=(0, 0, math.pi / 4), pivot=tuple(c), name='sun_gem')

    def limbs(self, sleeve, cuff, glove, trousers, boot, wide=0.0):
        for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
            x = s * 6
            self.box(a, (x, 3.4, 0), (4.0, 6.8, 4.0), sleeve, 0.45, 'upper')
            self.box(a, (x, 8.2, 0), (3.7 + wide, 5.2, 3.8 + wide), sleeve, 0.4, 'fore')
            self.box(a, (x, 10.4, 0), (4.1 + wide, 1.0, 4.2 + wide), cuff, 0.2, 'cuff')
            self.box(a, (x, 12.4, 0), (3.4, 3.0, 3.5), glove, 0.5, 'hand')
            self.box(a, (x - s * 1.5, 12.1, -1.6), (0.9, 1.8, 1.0), glove, 0.3, 'thumb')
            x = s * 2
            self.box(l, (x, 16.4, 0), (3.7, 8.4, 3.7), trousers, 0.4, 'leg')
            self.box(l, (x, 21.6, 0), (3.85, 4.8, 4.0), boot, 0.4, 'boot')
            self.box(l, (x, 23.2, -1.2), (3.75, 1.6, 5.0), boot, 0.5, 'toe')
            self.box(l, (x, 19.5, 0), (4.0, 0.9, 4.4), cuff, 0.2, 'boot_top')

    def torso(self, mat, belt, buckle):
        self.box('body', (0, 6, 0), (8.4, 12, 5.6), mat, 0.7, 'chest')
        self.box('body', (0, 11.2, 0), (8.9, 1.5, 6.2), belt, 0.2, 'belt')
        self.box('body', (0, 11.2, -3.2), (1.9, 2.0, 0.6), buckle, 0.15, 'buckle')

    def plate(self, bone, c, w, h, mat, yaw=0.0, tilt=0.0, t=0.45, name='cloth', **info):
        """A hanging cloth: one plate from its upper edge's middle c, turned by yaw, its foot swung out by tilt."""
        info = dict(dict(hem=True, folds=True), **info)
        Rm = bb.rot_matrix(tilt, yaw, 0.0) if hasattr(bb, 'rot_matrix') else _rot(tilt, yaw)
        ctr = np.asarray(c, float) + Rm @ np.array([0, h / 2, 0])
        return bb.obox(self.b[bone], ctr, (w, h, t), Rm, mat, name=name, info=info)

    def skirt(self, mat, trim, y1=20.0, flare=1.6, open_=0.0):
        """The robe's skirt: ten broad plates hung round the hips, folds and a gold border painted on each."""
        n = 10
        y0 = 11.2
        h = y1 - y0 + 0.4
        m = dict(mat, accent=(trim or {}).get('color', mat.get('accent')), trim=2)
        tilt = math.atan2(flare + 0.2, h)
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            sx, sz = math.sin(a), -math.cos(a)
            if open_ and sz < -0.9: continue
            rx, rz = 4.1, 2.9
            nx, nz = sx / rx, sz / rz; q = math.hypot(nx, nz); nx, nz = nx / q, nz / q
            w = math.tau / n * (rx + rz) / 2 * 1.28 + flare * 0.62
            self.plate('body', (sx * rx, y0, sz * rz), w, h, m, yaw=math.atan2(-nx, -nz), tilt=-tilt, name='skirt%d' % i)

    def tabard(self, mat, trim, y1=19.0, w=4.6, back=True):
        for z, on in ((-3.35, True), (3.35, back)):
            if not on: continue
            f = 1 if z > 0 else -1
            self.box('body', (0, 6.4, z * 0.98), (w, 9.4, 0.45), mat, 0.1, 'tabard')
            self.box('body', (0, (12.0 + y1) / 2, z * 1.06 + f * 1.15), (w + 0.4, y1 - 12.0, 0.4), mat, 0.1, 'tabard_low')
            for s in (-1, 1):
                self.box('body', (s * (w / 2 + 0.05), 6.4, z * 1.0), (0.45, 9.4, 0.5), trim, 0.08, 'tab_trim')
                self.box('body', (s * (w / 2 + 0.25), (12.0 + y1) / 2, z * 1.06 + f * 1.2), (0.45, y1 - 12.0, 0.45), trim, 0.08, 'tab_trim')
            self.box('body', (0, y1, z * 1.06 + f * 1.2), (w + 0.9, 0.7, 0.5), trim, 0.08, 'tab_hem')

    def cape(self, mat, trim, w=10.0, y1=20.0, crest=None):
        m = dict(mat, accent=(trim or {}).get('color', mat.get('accent')))
        h1 = (y1 - 0.8) * 0.5
        self.plate('cape', (0, 0.8, 3.7), w * 0.94, h1 + 0.3, dict(m, trim=0), tilt=0.10, name='cape', hem=False)
        self.plate('cape', (0, 0.8 + h1 * 0.995, 3.75 + h1 * 0.1), w * 1.08, h1, dict(m, trim=3, edges=1), tilt=0.13, name='cape_low')
        self.box('body', (0, 0.55, 2.9), (w * 1.0, 1.7, 2.6), trim, 0.4, 'cape_yoke')
        if crest: crest()

    def pauldrons(self, plate, plate2, rim, tiers=3, big=1.0, boss=None):
        for s, a in ((-1, 'right_arm'), (1, 'left_arm')):
            x = s * 6.2
            self.box(a, (x, 0.3, 0), (5.4 * big, 2.6, 5.4 * big), plate, 0.9, 'pauldron')
            self.box(a, (x - s * 0.2, -1.0, 0), (3.8 * big, 1.0, 3.8 * big), plate2, 0.4, 'pauldron_cap')
            self.box(a, (x + s * 0.1, 1.5, 0), (5.7 * big, 0.6, 5.7 * big), rim, 0.15, 'rim')
            for k in range(1, tiers):
                self.box(a, (x + s * k * 0.12, 1.4 + k * 1.35, 0), ((5.2 - k * 0.35) * big, 1.5, (5.2 - k * 0.35) * big), plate2 if k % 2 else plate, 0.35, 'lame')
            if boss: TK.sphere(self.b[a], (x + s * 2.7 * big, 0.4, 0), 0.85, boss, 'boss')

    def gauntlets(self, plate, rim, knee=True):
        for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
            x = s * 6
            self.box(a, (x, 8.4, 0), (4.4, 4.0, 4.5), plate, 0.4, 'vambrace')
            self.box(a, (x, 6.2, 0), (4.7, 0.9, 4.8), rim, 0.2, 'couter')
            self.box(a, (x, 12.2, -0.1), (3.9, 2.4, 4.0), plate, 0.4, 'gauntlet')
            if knee:
                x = s * 2
                self.box(l, (x, 21.0, -0.2), (3.95, 4.6, 4.5), plate, 0.4, 'greave')
                self.box(l, (x, 18.4, -1.9), (3.6, 1.9, 1.4), rim, 0.4, 'poleyn')
                self.box(l, (x, 23.3, -1.5), (3.9, 1.5, 5.4), plate, 0.5, 'sabaton')

    def cuirass(self, plate, plate2, rim, tassets=True):
        self.box('body', (0, 4.4, 0), (9.2, 8.0, 6.4), plate, 1.0, 'cuirass')
        self.box('body', (0, 4.0, -3.05), (6.8, 5.6, 1.3), plate2, 0.6, 'breast')
        self.box('body', (0, 4.4, -3.7), (0.7, 7.2, 0.5), rim, 0.15, 'keel')
        self.box('body', (0, 0.4, 0), (6.6, 1.5, 6.2), rim, 0.4, 'gorget')
        for k in range(2): self.box('body', (0, 8.8 + k * 1.3, 0), (9.5 - k * 0.2, 1.5, 6.8 - k * 0.2), plate2 if k else plate, 0.3, 'fauld')
        if tassets:
            for s in (-1, 1):
                for k in range(3):
                    self.box('body', (s * 3.2, 12.6 + k * 1.7, -2.9 - k * 0.32), (4.0, 1.9, 0.9), plate if k % 2 == 0 else plate2, 0.25, 'tasset')
                    self.box('body', (s * (4.5 + k * 0.25), 12.6 + k * 1.7, 0.2), (0.9, 1.9, 4.6), plate if k % 2 == 0 else plate2, 0.25, 'tasset_side')

    def plume(self, mat, l=9.0, back=6.0):
        SC.sweep(self.b['crest'], [(0, -10.8, -3.2), (0, -14.6, -1.8), (0, -14.8, 2.4), (0, -11.6, 5.4), (0, -11.6 + l, back)], lambda t: 0.9 * (1 - 0.35 * t) + 0.3, lambda t: 1.7 * (1 - 0.5 * t) + 0.2, mat,
                 k=8, up=(1, 0, 0), caps=('round', 'point'), name='plume', info={'hem': False})


R = {}


def recipe(f):
    R[f.__name__] = f
    return f


@recipe
def kingdom_guard():
    """The realm's foot: a kettle hat over a mail coif, a quilted coat under a blue tabard with the sun of the realm."""
    k = K('kingdom_guard'); b = k.box
    steel, iron, blue, gold = Me('#aeb6c2'), Me('#7f8896'), C('#2f55a8', accent='#e0b850', trim=1), Me('#d8aa48')
    mail, coat, leather = Me('#8d95a2', pattern='scales'), C('#cfc6b2'), M('cloth', '#5a3c26')
    k.face(brow='#4a3426', top=8.6)
    b('head', (0, -5.6, 0.7), (8.9, 9.6, 8.2), mail, 0.6, 'coif', skip=())
    b('head', (0, 0.6, 0.4), (9.4, 1.8, 8.4), mail, 0.5, 'coif_low')
    b('head', (0, -8.0, 0), (13.4, 0.8, 13.4), steel, 0.35, 'brim')
    b('head', (0, -9.2, 0), (9.4, 2.2, 9.4), steel, 0.6, 'bowl'); b('head', (0, -10.8, 0), (7.4, 1.8, 7.4), steel, 0.7, 'bowl2'); b('head', (0, -11.8, 0), (1.2, 1.0, 7.0), gold, 0.3, 'comb')
    b('head', (0, -8.5, 0), (9.8, 0.7, 9.8), gold, 0.15, 'band')
    k.torso(coat, leather, gold); k.skirt(coat, leather, y1=18.6, flare=1.2)
    k.tabard(blue, gold, y1=18.6)
    k.emblem('body', (0, 5.0, -3.75), 1.5, gold); b('body', (0, 0.5, 0), (6.8, 1.4, 6.2), mail, 0.4, 'collar')
    k.limbs(mail, leather, leather, coat, leather)
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')):
        b(a, (s * 6.1, 0.6, 0), (4.9, 2.6, 4.9), steel, 0.9, 'spaulder'); b(a, (s * 6.1, 1.9, 0), (5.1, 0.6, 5.1), gold, 0.15, 'rim'); b(a, (s * 6, 8.0, 0), (4.3, 3.4, 4.4), leather, 0.4, 'bracer')
    b('body', (4.4, 13.2, -1.6), (1.6, 2.6, 2.2), leather, 0.4, 'pouch'); b('body', (-4.5, 13.6, 0.6), (1.2, 3.4, 1.6), leather, 0.3, 'flask')
    return k.r


@recipe
def imperial_guard():
    """The palace guard: white plate edged with gold, a closed helm with a barred visor, a blue plume and cape."""
    k = K('imperial_guard'); b = k.box
    white, white2, gold = Me('#e6eaf2'), Me('#cdd4e0'), Me('#e2b344')
    blue, dark = C('#2447a6', accent='#e2b344', trim=1), Me('#5b6474')
    k.face(brow='#7a5a3c', top=8.0)
    b('head', (0, -5.8, 0.6), (9.6, 10.2, 8.8), white, 1.0, 'helm'); b('head', (0, -10.9, 0.2), (6.8, 1.2, 7.6), white2, 0.5, 'helm_top')
    b('head', (0, -7.9, -4.2), (9.0, 3.2, 1.6), white2, 0.4, 'brow_plate'); b('head', (0, -6.3, -4.9), (9.4, 0.7, 0.9), gold, 0.15, 'brow_rim')
    for s in (-1, 1):
        b('head', (s * 3.7, -2.4, -4.0), (2.2, 6.4, 1.6), white, 0.4, 'cheek'); b('head', (s * 2.7, -2.4, -4.6), (0.5, 6.4, 0.8), gold, 0.1, 'cheek_rim')
        for j in range(3): SC.sweep(k.b['head'], [(s * 5.0, -5.6 - j, 0.6 + j * 0.3), (s * 6.4, -7.6 - j * 1.4, 1.8 + j), (s * 6.7, -10.4 - j * 1.4, 3.8 + j)], lambda t: 0.8 * (1 - 0.7 * t) + 0.1, 0.35, gold, k=6, caps=('flat', 'point'), name='wing', info={'hem': False})
    b('head', (0, 0.4, 0.4), (8.6, 1.2, 8.0), gold, 0.3, 'helm_low')
    b('crest', (0, -11.6, -0.4), (1.3, 1.6, 8.2), gold, 0.3, 'comb'); k.plume(C('#2b57c4', plain=True), l=8.5)
    k.torso(dark, gold, M('gem', '#4a86ff', glow=True)); k.cuirass(white, white2, gold)
    k.emblem('body', (0, 3.6, -4.05), 1.7, gold)
    b('body', (0, 15.4, -3.9), (3.4, 7.6, 0.45), blue, 0.1, 'loin'); b('body', (0, 19.0, -3.95), (3.9, 0.7, 0.55), gold, 0.1, 'loin_hem')
    k.skirt(blue, gold, y1=18.4, flare=0.9)
    k.limbs(dark, gold, dark, dark, dark); k.gauntlets(white, gold); k.pauldrons(white, white2, gold, 3, 1.08, M('gem', '#4a86ff', glow=True))
    k.cape(blue, gold)
    return k.r


@recipe
def royal_bodyguard():
    """The king's shadow: blackened plate with red enamel, a deep hood under a half mask, two daggers at the back."""
    k = K('royal_bodyguard'); b = k.box
    blk, blk2, red = Me('#3a3c46'), Me('#2a2b33'), Me('#b8202c')
    cl, cr = C('#24242c', accent='#b8202c', trim=1), C('#a01c28')
    k.face(eye='#d8402c', brow='#241c1a', top=9.2)
    b('head', (0, -1.0, -4.3), (7.4, 3.8, 1.7), blk2, 0.5, 'mask'); b('head', (0, -1.4, -5.6), (2.4, 3.4, 1.5), blk, 0.5, 'mask_nose')
    for j in (-1, 0, 1): b('head', (j * 1.9, 0.2, -5.15), (0.5, 1.4, 0.3), red, 0.05, 'vent')
    b('head', (0, -6.4, 1.0), (9.6, 9.8, 8.4), cl, 1.1, 'hood'); b('head', (0, -10.9, -0.6), (8.2, 1.8, 9.2), cl, 0.7, 'hood_top')
    for s in (-1, 1): b('head', (s * 4.4, -4.8, -3.5), (1.2, 8.6, 2.6), cl, 0.4, 'hood_side'); b('head', (s * 3.9, -5.0, -4.7), (0.5, 8.0, 0.6), red, 0.1, 'hood_trim')
    b('head', (0, -8.6, -4.6), (8.8, 3.4, 1.2), cl, 0.3, 'hood_brow'); b('head', (0, -6.9, -5.0), (8.2, 0.6, 0.7), red, 0.15, 'hood_trim'); b('head', (0, 0.9, 1.2), (10.2, 2.0, 8.6), cl, 0.7, 'hood_cowl')
    SC.sweep(k.b['head'], [(0, -10.2, 3.4), (0, -9.4, 6.0), (0, -6.0, 7.0), (0, -2.8, 6.4)], lambda t: 2.4 * (1 - t) + 0.3, lambda t: 1.6 * (1 - t) + 0.3, cl, k=8, caps=('flat', 'point'), name='tail', info={'hem': False})
    k.torso(cl, blk2, red); k.cuirass(blk, blk2, red, tassets=True)
    k.skirt(cl, cr, y1=19.4, flare=1.4, open_=1)
    k.limbs(cl, blk2, blk2, cl, blk2); k.gauntlets(blk, red); k.pauldrons(blk, blk2, red, 3, 1.04)
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')):
        for j in range(2): SC.sweep(k.b[a], [(s * (6.8 + j * 0.9), -0.6 + j, 1.4 - j * 2.6), (s * (8.4 + j * 0.9), -2.4 + j, 1.4 - j * 2.6), (s * (9.6 + j * 0.6), -5.0 + j, 1.4 - j * 2.6)], lambda t: 0.75 * (1 - t) + 0.05, None, red, k=6, caps=('flat', 'point'), name='spike', info={'hem': False})
        # the daggers, crossed at the small of the back
        SC.sweep(k.b['body'], [(s * 4.2, 6.0, 3.9), (s * -3.6, 12.6, 4.3)], 0.55, 0.3, blk2, k=6, caps=('flat', 'point'), name='sheath', info={'hem': False}); b('body', (s * 4.8, 5.4, 3.9), (1.2, 1.4, 0.9), red, 0.2, 'hilt')
    k.b['cape']; SC.sweep(k.b['cape'], [(2.6, 1.0, 3.8), (3.4, 6, 4.9), (4.4, 12, 5.6), (4.0, 18, 6.4)], lambda t: 1.6 * (1 - 0.4 * t), 0.3, cr, k=8, caps=('flat', 'point'), name='scarf', info={'hem': False})
    SC.sweep(k.b['cape'], [(1.2, 1.0, 3.9), (1.0, 7, 5.2), (0.6, 13, 5.2), (1.2, 17, 6.4)], lambda t: 1.4 * (1 - 0.4 * t), 0.3, cr, k=8, caps=('flat', 'point'), name='scarf', info={'hem': False})
    b('body', (0, 0.6, 0.2), (8.0, 1.8, 7.0), cr, 0.7, 'scarf_neck')
    return k.r


def robes(key, main, trim, inner, gem, skin='#e0b090', eye='#3a7ad0', brow='#5a4030', beard=None, old=False, hood=True, cape=None, y1=20.6, flare=2.0):
    k = K(key); b = k.box
    m, t, i = C(main, accent=trim, trim=1), Me(trim), C(inner, accent=trim, pattern='embroidery')
    k.face(skin=skin, eye=eye, brow=brow, beard=beard, old=old)
    k.torso(m, t, M('gem', gem, glow=True)); k.skirt(m, t, y1=y1, flare=flare)
    b('body', (0, 5.8, -2.95), (3.4, 10.6, 0.7), i, 0.15, 'stole'); b('body', (0, 16.2, -4.4), (3.6, 8.6, 0.45), i, 0.1, 'stole_low')
    for s in (-1, 1): b('body', (s * 1.9, 5.8, -3.1), (0.45, 10.6, 0.7), t, 0.1, 'stole_trim'); b('body', (s * 2.0, 16.2, -4.5), (0.45, 8.6, 0.5), t, 0.1, 'stole_trim')
    TK.sphere(k.b['body'], (0, 1.6, -3.7), 0.95, M('gem', gem, glow=True)); b('body', (0, 1.6, -3.4), (2.4, 2.4, 0.5), t, 0.3, 'brooch')
    k.limbs(m, t, M('skin', skin), i, C('#4a3426'), wide=0.9)
    mt = dict(m, accent=trim, trim=2)
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')):   # wide sleeves, open below the wrist, their fall behind the hand
        bb.cube(k.b[a], (s * 6 - 2.5, 4.4, -2.5), (5.0, 3.4, 5.0), dict(m, trim=0), name='sleeve_up', faces={'bottom': None})
        bb.cube(k.b[a], (s * 6 - 2.75, 7.4, -2.6), (5.5, 4.4, 6.4), mt, name='sleeve', info={'hem': True, 'folds': True}, faces={'top': None})
        bb.cube(k.b[a], (s * 6 - 2.4, 11.4, 0.6), (4.8, 1.6, 3.0), mt, name='sleeve_fall', info={'hem': True}, faces={'top': None})
    # a shoulder cape
    bb.cube(k.b['body'], (-5.4, -0.5, -3.7), (10.8, 3.6, 7.4), mt, name='mantle', info={'hem': True}, faces={'bottom': None})
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')):
        bb.cube(k.b[a], (s * 6 - 2.7, -0.9, -3.0), (5.4, 4.4, 6.0), mt, name='mantle_arm', info={'hem': True}, faces={'bottom': None})
    if hood:
        b('head', (0, -6.2, 1.0), (9.8, 10.0, 8.6), m, 1.2, 'hood'); b('head', (0, -10.7, -0.4), (8.6, 2.0, 9.2), m, 0.8, 'hood_top')
        for s in (-1, 1): b('head', (s * 4.5, -4.6, -3.4), (1.2, 8.8, 2.8), m, 0.4, 'hood_side'); b('head', (s * 4.1, -4.8, -4.8), (0.6, 8.6, 0.6), t, 0.15, 'hood_trim')
        b('head', (0, -9.8, -4.95), (8.6, 0.8, 0.7), t, 0.2, 'hood_trim')
        SC.sweep(k.b['head'], [(0, -10.4, 3.2), (0, -11.4, 6.6), (0, -8.6, 9.0), (0, -5.4, 9.4)], lambda q: 2.8 * (1 - q) + 0.35, lambda q: 2.2 * (1 - q) + 0.35, m, k=8, caps=('flat', 'round'), name='hood_tail', info={'hem': False})
        TK.sphere(k.b['head'], (0, -4.6, 9.6), 0.8, t)
    if cape: k.cape(C(cape, accent=trim, trim=1), t)
    return k, m, t, i


@recipe
def royal_mage():
    """A mage of the court: blue robes over silver, a tall bent hat with a buckle and a star, scrolls and a spell book at the belt."""
    k, m, t, i = robes('royal_mage', '#2c50b4', '#bfe0ff', '#dbe8fa', '#57b8ff', hood=False, brow='#6a4a30'); b = k.box
    silver = Me('#c6d6ea')
    b('head', (0, -8.4, 0.2), (14.4, 0.9, 14.4), m, 0.4, 'brim')
    SC.sweep(k.b['head'], [(0, -8.8, 0.2), (0.1, -12.4, 0.5), (0.5, -16.0, 1.9), (1.4, -18.8, 4.2), (2.4, -19.0, 6.6)], lambda q: 4.7 * (1 - q) ** 0.8 + 0.35, None, m, k=10, up=(0, 0, -1), caps=('flat', 'round'), name='cone', info={'hem': False})
    k.emblem('head', (0, -12.4, -3.9), 1.3, Me('#ffe28a'), '#8ad0ff'); TK.sphere(k.b['head'], (2.5, -18.6, 7.2), 0.8, Me('#ffe28a')); b('head', (0, -9.3, 0.2), (9.9, 1.3, 9.9), silver, 0.2, 'band'); b('head', (0, -9.3, -4.9), (2.6, 2.2, 0.6), Me('#ffe28a'), 0.2, 'buckle')
    b('head', (0, -4.6, 3.6), (8.6, 8.0, 1.8), M('hair', '#6a4a30'), 0.5, 'hair')
    TK.book(k.b['body'], (4.9, 14.0, -0.6), C('#7a2a3a', accent='#ffe28a', trim=1), C('#f2ead2', plain=True), w=1.6, h=3.8, d=3.0)
    for n in range(3): SC.sweep(k.b['body'], [(-4.6, 12.6 + n * 0.2, -2.2 + n * 1.5), (-5.6, 16.0, -2.4 + n * 1.5)], 0.62, 0.62, C('#efe4c4', plain=True), k=8, caps=('flat', 'flat'), name='scroll', info={'hem': False})
    return k.r


@recipe
def royal_archmage():
    """The archmage: violet and gold, the hood up, a collar of standing leaves, an armillary sphere turning over the shoulders."""
    k, m, t, i = robes('royal_archmage', '#5a2596', '#e8bc4c', '#2a1450', '#c06aff', eye='#b060ff', beard='#b9b2c6', old=False, cape='#3c1470', y1=21.0, flare=2.4); b = k.box
    for s in (-1, 1):
        for n in range(3): SC.sweep(k.b['body'], [(s * (3.4 + n * 0.8), 0.4, 2.6 - n * 1.6), (s * (5.4 + n * 0.8), -2.6 + n * 0.6, 3.6 - n * 1.8), (s * (6.6 + n * 0.6), -6.4 + n * 1.4, 4.0 - n * 2.0)], lambda q: 1.5 * (1 - q) + 0.1, 0.3, t, k=6, caps=('flat', 'point'), name='collar', info={'hem': False})
    b('head', (0, -8.0, -5.3), (6.6, 0.9, 0.6), t, 0.2, 'circlet'); TK.sphere(k.b['head'], (0, -8.0, -5.8), 0.9, M('gem', '#c06aff', glow=True))
    SC.torus(k.b['cape'], (0, -5.0, 8.4), 5.2, 0.35, t, axis='z', k=6, n=26); SC.torus(k.b['cape'], (0, -5.0, 8.4), 3.8, 0.3, t, axis='x', k=6, n=22); SC.torus(k.b['cape'], (0, -5.0, 8.4), 4.4, 0.3, t, axis='y', k=6, n=24)
    TK.sphere(k.b['cape'], (0, -5.0, 8.4), 1.4, M('gem', '#c06aff', glow=True))
    for n in range(5):
        a = n / 5 * math.tau + 0.4; TK.crystal(k.b['cape'], (math.cos(a) * 5.2, -5.0 + math.sin(a) * 5.2, 8.4), 0.6, M('gem', '#e0b0ff', glow=True), long=1.5)
    return k.r


@recipe
def royal_sage():
    """The sage: cream and gold, a long white beard, a tall cap with a disc of light behind the head, prayer beads."""
    k, m, t, i = robes('royal_sage', '#efe6cc', '#dcae48', '#c8492e', '#62d6ff', skin='#e4ba9a', brow='#f2efe6', beard='#f2efe6', old=True, hood=False, y1=21.2, flare=2.0); b = k.box
    b('head', (0, -10.2, 0), (8.8, 2.0, 8.8), t, 0.4, 'cap_band')
    for n in range(4): b('head', (0, -11.9 - n * 1.8, 0), (8.2 - n * 0.7, 2.2, 7.6 - n * 1.3), m, 0.6, 'mitre')
    b('head', (0, -13.8, -3.6), (1.0, 6.4, 0.6), t, 0.15, 'mitre_bar'); b('head', (0, -13.6, -3.5), (4.2, 1.0, 0.6), t, 0.15, 'mitre_bar'); TK.sphere(k.b['head'], (0, -10.2, -4.7), 0.9, M('gem', '#62d6ff', glow=True))
    for s in (-1, 1): b('head', (s * 2.0, -3.2, 4.5), (1.8, 13.0, 0.5), i, 0.15, 'lappet'); b('head', (s * 2.0, 3.4, 4.6), (2.0, 0.8, 0.7), t, 0.15, 'lappet_end')
    b('head', (0, -4.6, 3.4), (8.6, 7.6, 1.8), M('fur', '#f2efe6'), 0.5, 'hair')
    SC.torus(k.b['head'], (0, -7.4, 6.2), 6.8, 0.42, M('energy', '#ffe9a0'), axis='z', k=6, n=30)
    for n in range(8):
        a = n / 8 * math.tau; TK.crystal(k.b['head'], (math.cos(a) * 7.8, -7.4 + math.sin(a) * 7.8, 6.2), 0.5, M('energy', '#fff2c0'), long=1.7)
    for n in range(13):
        a = math.pi * (n / 12); TK.sphere(k.b['body'], (math.cos(a) * 3.4, 4.0 + math.sin(a) * 6.0, -4.9), 0.62, M('wood', '#6a3a22') if n % 4 else t, 'bead')
    return k.r


@recipe
def villager_general():
    """The general: dark blue steel worked with gold, a winged helm with a red mane, a commander's sash and a lion on the breast."""
    k = K('villager_general'); b = k.box
    st, st2, gold = Me('#5f6f92'), Me('#46546f'), Me('#e6b43c')
    red, blue, dark = C('#a51c24', accent='#e6b43c', trim=1), C('#22315f', accent='#e6b43c', trim=1), Me('#3a4252')
    k.face(brow='#6a4424', beard='#7a4e2a', eye='#3a8a4a', top=7.4)
    b('head', (0, -8.6, 0.0), (9.6, 5.0, 9.4), st, 1.1, 'helm'); b('head', (0, -4.6, 2.2), (9.4, 8.2, 5.6), st, 0.6, 'helm_back'); b('head', (0, -11.1, 0.2), (7.2, 1.3, 7.8), st2, 0.5, 'helm_top')
    b('head', (0, -6.4, -4.6), (9.6, 1.1, 1.0), gold, 0.2, 'brow_rim'); b('head', (0, -4.2, -4.9), (1.0, 4.0, 0.6), gold, 0.2, 'nasal')
    for s in (-1, 1):
        b('head', (s * 4.4, -2.6, -1.6), (1.2, 5.4, 4.6), st, 0.4, 'cheek'); b('head', (s * 4.6, -0.2, -1.8), (1.2, 0.8, 4.6), gold, 0.2, 'cheek_rim')
        for j in range(4): SC.sweep(k.b['head'], [(s * 4.9, -6.2 - j * 0.9, -0.6 + j * 0.6), (s * 7.0, -8.0 - j * 1.5, 0.6 + j * 1.1), (s * 7.4, -11.6 - j * 1.6, 2.8 + j * 1.2)], lambda t: 0.95 * (1 - 0.75 * t) + 0.08, 0.35, gold, k=6, caps=('flat', 'point'), name='wing', info={'hem': False})
    b('crest', (0, -11.9, -0.2), (1.4, 1.7, 8.6), gold, 0.3, 'comb'); k.plume(M('fur', '#c0242c'), l=12, back=7.0); SC.sweep(k.b['crest'], [(0, -12.4, -4.6), (0, -14.0, -2.6), (0, -14.2, 1.6), (0, -12.0, 5.2)], 1.5, 1.7, M('fur', '#a81a22'), k=8, up=(1, 0, 0), name='mane', info={'hem': False})
    k.torso(dark, gold, M('gem', '#ff4a3a', glow=True)); k.cuirass(st, st2, gold)
    # the lion's mask on the breast
    b('body', (0, 3.6, -4.2), (3.4, 3.2, 1.2), gold, 0.6, 'lion'); b('body', (0, 4.6, -4.9), (1.6, 1.4, 0.9), gold, 0.3, 'muzzle')
    for s in (-1, 1): TK.sphere(k.b['body'], (s * 0.9, 3.2, -4.85), 0.35, M('gem', '#ff4a3a', glow=True)); b('body', (s * 1.6, 2.0, -4.1), (1.0, 1.0, 0.8), gold, 0.3, 'lion_ear')
    SC.sweep(k.b['body'], [(-4.4, 0.8, -3.4), (-0.4, 5.6, -4.3), (3.6, 10.4, -3.6), (4.9, 13.6, -2.4), (5.4, 18.0, -2.8)], 0.95, 0.3, red, k=8, caps=('flat', 'flat'), name='sash', info={'hem': False})
    k.skirt(blue, gold, y1=19.0, flare=1.2); b('body', (0, 15.4, -4.0), (3.6, 8.0, 0.45), red, 0.1, 'loin'); b('body', (0, 19.2, -4.05), (4.1, 0.7, 0.55), gold, 0.1, 'loin_hem')
    k.limbs(dark, gold, dark, dark, dark); k.gauntlets(st, gold); k.pauldrons(st, st2, gold, 4, 1.18, M('gem', '#ff4a3a', glow=True))
    k.cape(red, gold, w=11.4, y1=21.0, crest=lambda: k.emblem('cape', (0, 9.0, 5.2), 2.6, gold, '#ffb030', back=True))
    return k.r


def one(a):
    import build_bb
    out, n = a
    try: return n, *build_bb.build_one('royal_' + n, R[n], out)[:2]
    except Exception:
        import traceback
        return n, None, traceback.format_exc().splitlines()[-5:]


if __name__ == '__main__':
    import build_bb                                          # (first: it sets the painters)
    from concurrent.futures import ProcessPoolExecutor
    out = sys.argv[1]; os.makedirs(os.path.join(out, 'preview'), exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        for n, j, q in p.map(one, [(out, n) for n in (sys.argv[2:] or R)]):
            print(n, 'FAILED' if j is None else [b['name'] for b in j['bones']] if n == 'kingdom_guard' else 'ok', q)
