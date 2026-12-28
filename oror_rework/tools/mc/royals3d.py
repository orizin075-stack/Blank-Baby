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
    def face(self, skin='#e0b090', eye='#2f8a4a', brow='#5a4030', beard=None, old=False, top=10.0, nose=True):
        sk, sd = M('skin', skin), M('skin', '#%02x%02x%02x' % tuple(int(int(skin[i:i + 2], 16) * 0.86) for i in (1, 3, 5)))
        b = self.box
        b('head', (0, -top / 2, 0), (8, top, 8), sk, 0.5, 'skull')
        if nose: b('head', (0, -0.9, -4.9), (2.0, 4.2, 2.0), sd, 0.45, 'nose')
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


# ==================================================================================================== the castles' men of the other countries (r114, the user: "街並みや文化も装備も"): what is worn there, from what is in the museums; the west keeps the kettle hat
# isles: Met / Samurai Museum on kabuto, maedate, sode, kusazuri. middle kingdom: Royal Armouries' coat lacquered red and gold, Ming guards. sands: the Met's turban helmets, bulbous and fluted, with their mail. red earth: the quilted patchwork of Bornu and Hausa horsemen
# (British Museum, MAA). north: the streltsy, "red woollen coats with a white sash across the chest" (1606). jungle: Bayon's soldiers, barefoot, a rope wound about the body, a long shield.
def _lam(k, rows, y0, dy, w, d, plate, lace, bone='body', x=0.0, z=0.0):
    """Rows of small plates, the lacing between them."""
    for i in range(rows):
        k.box(bone, (x, y0 + i * dy, z), (w, dy * .82, d), plate, 0.3, 'lame'); k.box(bone, (x, y0 + (i + .5) * dy, z), (w + .12, dy * .26, d + .12), lace, 0.08, 'lacing')


def _tail(k, bone, pts, a, mat, b=0.3):
    SC.sweep(k.b[bone], pts, a, b, mat, k=8, caps=('flat', 'point'), name='tail', info={'hem': False})


@recipe
def guard_folk_wa():
    """The isles: a black-lacquered helmet with a gold crescent, broad shoulder boards laced in red, skirts of plates, a sword at the hip and a small banner at the back."""
    k = K('guard_folk_wa'); b = k.box; blk, blk2, gold = Me('#30333f'), Me('#454957'), Me('#e0b040'); red, navy, white, straw = C('#b9322c'), C('#2b4674'), C('#ece6d6'), C('#c8a860')
    k.face(eye='#4a3426', brow='#241c1a', top=8.4)
    b('head', (0, -9.0, 0), (9.6, 2.8, 9.6), blk, 1.0, 'hachi'); b('head', (0, -10.9, 0), (7.6, 1.8, 7.6), blk2, 0.7, 'hachi_top'); b('head', (0, -12.0, 0), (1.8, .8, 1.8), gold, 0.3, 'tehen')
    for s in (-1, 1): b('head', (s * 2.6, -9.6, 0), (.4, 3.4, 9.8), blk2, 0.1, 'rib')
    b('head', (0, -7.6, -5.3), (8.2, .7, 2.4), blk, 0.3, 'mabizashi'); b('head', (0, -7.9, 0), (9.9, .6, 9.9), gold, 0.12, 'rim')
    for i in range(3): b('head', (0, -6.2 + i * 2.0, 1.7 + i * .35), (10.6 + i * 1.3, 1.5, 7.6 + i * .7), blk if i % 2 == 0 else blk2, 0.3, 'shikoro', skip=()); b('head', (0, -5.2 + i * 2.0, 1.8 + i * .35), (10.8 + i * 1.3, .45, 7.8 + i * .7), red, 0.1, 'lacing')
    for s in (-1, 1):
        b('head', (s * 5.7, -6.8, -3.2), (1.0, 2.6, 2.2), red, 0.3, 'fukigaeshi'); b('head', (s * 6.0, -6.8, -3.3), (.6, 1.1, 1.0), gold, 0.15, 'mon')
        SC.sweep(k.b['crest'], [(s * .3, -9.0, -5.4), (s * 2.6, -10.2, -5.5), (s * 4.6, -12.6, -5.3), (s * 4.9, -15.4, -4.9)], lambda t: .85 * (1 - .75 * t) + .08, .32, gold, k=6, caps=('round', 'point'), name='maedate', info={'hem': False})
    b('crest', (0, -9.0, -5.5), (1.6, 1.6, .5), red, 0.3, 'maedate_mid')
    b('head', (0, -.3, -3.6), (7.6, 1.7, 2.6), blk, 0.5, 'chin'); b('head', (0, .5, -3.6), (7.8, .4, 2.7), red, 0.1, 'chin_lace')
    k.torso(navy, white, gold); _lam(k, 4, 2.0, 2.25, 9.3, 6.6, blk, red); b('body', (0, 2.6, -3.6), (4.2, 2.6, .5), blk2, 0.3, 'munaita'); b('body', (0, 2.6, -3.9), (1.5, 1.5, .3), gold, 0.3, 'mon'); b('body', (0, .3, 0), (6.8, 1.2, 6.2), navy, 0.4, 'collar')
    for a in range(6):                                                    # kusazuri: six hanging skirts
        an = a * math.pi / 3 + math.pi / 6; sx, sz = math.sin(an), -math.cos(an); wide = 4.0 if abs(sz) > .5 else 4.6
        for i in range(3):
            r = 1 + i * .06; Rm = _rot(0, math.atan2(-sx, -sz)); bb.obox(k.b['body'], np.array([sx * 4.5 * r, 12.9 + i * 1.75, sz * 3.4 * r]), (wide, 1.45, .8), Rm, blk if i % 2 == 0 else blk2, name='kusazuri', info={}); bb.obox(k.b['body'], np.array([sx * 4.55 * r, 13.75 + i * 1.75, sz * 3.45 * r]), (wide + .05, .4, .82), Rm, red, name='lacing', info={})
    k.limbs(navy, blk2, navy, navy, straw)
    for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
        for i in range(4): b(a, (s * (8.35 + i * .12), .4 + i * 1.75, 0), (.9, 1.5, 6.0), blk if i % 2 == 0 else blk2, 0.2, 'sode'); b(a, (s * (8.4 + i * .12), 1.3 + i * 1.75, 0), (.95, .4, 6.1), red, 0.08, 'lacing')
        b(a, (s * 6.4, -.5, 0), (4.8, 1.2, 5.6), blk, 0.4, 'sode_top'); b(a, (s * 6.2, 8.6, 0), (4.2, 3.4, 4.3), blk, 0.35, 'kote'); b(l, (s * 2, 20.4, -.5), (3.9, 4.2, 3.6), blk, 0.35, 'suneate'); b(l, (s * 2, 18.2, -.4), (4.0, .5, 3.8), red, 0.1, 'suneate_rim')
    SC.sweep(k.b['body'], [(5.0, 10.2, -5.0), (5.4, 11.4, 0), (5.6, 13.6, 6.6)], .55, .42, blk2, k=8, caps=('flat', 'round'), name='saya', info={'hem': False}); b('body', (4.9, 9.7, -6.4), (.9, .9, 2.6), red, 0.2, 'tsuka'); b('body', (4.95, 10.0, -5.0), (1.8, 1.8, .4), gold, 0.3, 'tsuba')
    SC.sweep(k.b['cape'], [(2.2, 6, 4.2), (2.2, -15.5, 4.4)], .3, .3, blk2, k=6, caps=('flat', 'round'), name='pole', info={'hem': False}); b('cape', (4.3, -15.1, 4.4), (4.8, .4, .4), blk2, 0.1, 'arm'); b('cape', (4.4, -9.4, 4.4), (4.0, 11.0, .3), white, 0.08, 'banner'); b('cape', (4.4, -10.6, 4.4), (2.2, 2.2, .5), red, 0.6, 'disc')
    return k.r


@recipe
def guard_folk_heian():
    """The court: a guard of the imperial escort (随身) as the scrolls show him: a cap of black gauze with its tail rolled up, fans of horsehair at the ears, a robe of deep red over white, wide white trousers tied under the knee, on the back a flat quiver of arrows."""
    k = K('guard_folk_heian'); b = k.box; blk, gauze, gold = Me('#22222c'), C('#2c2a36'), Me('#d8a840'); robe, robe2, white, lace, straw, wood = C('#8e2436', accent='#d8a840', trim=1), C('#6e1a2a'), C('#f0ece0'), C('#d8a840'), C('#c8a860'), Me('#7a4a2a')
    k.face(eye='#4a3426', brow='#241c1a', top=8.4)
    b('head', (0, -8.6, .3), (9.2, 2.2, 9.0), gauze, 0.9, 'cap'); b('head', (0, -10.6, 1.6), (6.0, 2.6, 5.4), gauze, 1.0, 'crown'); b('head', (0, -7.7, .1), (9.5, .6, 9.4), blk, 0.15, 'band'); b('head', (0, -10.8, 4.4), (2.2, 3.8, .8), blk, 0.4, 'koji')
    SC.sweep(k.b['crest'], [(0, -11.6, 4.9), (0, -14.4, 5.8), (0, -15.6, 4.6), (0, -14.2, 3.8)], 1.1, .28, gauze, k=6, caps=('round', 'round'), name='ei', info={'hem': False})
    for s in (-1, 1):                                                     # 緌: a half disc of horsehair at each ear, the cords under the chin
        for i in range(5): an = -.9 + i * .45; SC.sweep(k.b['head'], [(s * 5.0, -5.0, -.2), (s * 5.4, -5.0 - 3.0 * math.cos(an), -.2 - 3.0 * math.sin(an))], lambda t: .35 + .35 * t, .22, blk, k=5, caps=('flat', 'round'), name='oikake', info={'hem': False})
        b('head', (s * 4.6, -2.6, -.6), (.4, 5.2, .5), lace, 0.1, 'cord')
    b('head', (0, .1, -3.6), (3.0, .6, .6), lace, 0.12, 'cord_knot')
    k.torso(robe, white, gold); b('body', (0, .6, 0), (7.4, 1.4, 6.4), white, 0.5, 'collar'); b('body', (0, 1.4, -3.3), (6.4, .8, .8), robe2, 0.3, 'collar_edge'); k.skirt(robe, lace, y1=17.8, flare=1.3)
    for s in (-1, 1): b('body', (s * 2.3, 5.2, -3.55), (2.6, 2.6, .35), lace, 1.1, 'roundel'); b('body', (s * 2.3, 5.2, -3.7), (1.3, 1.3, .3), robe2, 0.5, 'roundel_in')
    k.limbs(robe, lace, white, white, blk, wide=1.6)
    for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
        b(a, (s * 6.0, 9.4, 0), (5.8, 3.8, 5.8), robe, 0.7, 'sleeve_mouth'); b(a, (s * 6.0, 11.1, 0), (6.0, .5, 6.0), lace, 0.1, 'sleeve_cord'); b(a, (s * 6.1, .3, 0), (4.9, 1.4, 4.9), white, 0.5, 'shoulder_slit')
        b(l, (s * 2.0, 16.6, 0), (4.8, 5.4, 5.2), white, 0.8, 'hakama'); b(l, (s * 2.0, 19.2, 0), (4.3, .6, 4.5), lace, 0.15, 'knee_cord')
    b('cape', (.6, 6.4, 4.6), (4.6, 9.6, 1.6), wood, 0.4, 'quiver'); b('cape', (.6, 10.6, 4.7), (5.2, .8, 2.0), gold, 0.15, 'quiver_foot'); b('cape', (.6, 3.0, 4.7), (5.0, .6, 1.8), gold, 0.12, 'quiver_band')
    for i in range(5):                                                    # the arrows stand up like a fan
        x = -1.2 + i * .9; SC.sweep(k.b['cape'], [(x, 2.4, 4.7), (x * 1.9 - .5, -6.2, 5.0)], .2, .2, straw, k=5, caps=('flat', 'flat'), name='shaft', info={'hem': False}); b('cape', (x * 1.8 - .45, -4.9, 5.0), (.3, 2.6, 1.0), white if i % 2 else robe2, 0.1, 'fletch')
    SC.sweep(k.b['body'], [(5.0, 10.6, -5.2), (5.4, 11.6, 0), (5.6, 13.0, 6.2)], .5, .36, blk, k=8, caps=('flat', 'round'), name='saya', info={'hem': False}); b('body', (4.9, 10.2, -6.5), (.8, .9, 2.4), white, 0.2, 'tsuka'); b('body', (4.95, 10.4, -5.2), (1.5, 1.5, .4), gold, 0.3, 'tsuba')
    return k.r


@recipe
def guard_folk_kara():
    """The middle kingdom: a coat of small plates lacquered red and gold, a round mirror on either breast, a helmet with a tall red tassel, a blue scarf."""
    k = K('guard_folk_kara'); b = k.box; gold, steel, red = Me('#d9a83c'), Me('#9aa3b2'), C('#a8261e', accent='#e0b850', trim=1); scale, blue, dark, cream = Me('#c23a2a', pattern='scales'), C('#2f6fb4'), C('#2a2630'), C('#efe6cf'); lam = Me('#cfa24a', pattern='scales')
    k.face(eye='#4a3426', brow='#241c1a', top=8.4)
    b('head', (0, -8.9, 0), (9.6, 2.8, 9.6), steel, 1.0, 'bowl'); b('head', (0, -10.7, 0), (7.4, 1.8, 7.4), steel, 0.8, 'bowl2'); b('head', (0, -7.7, 0), (10.0, 1.0, 10.0), gold, 0.2, 'band'); b('head', (0, -8.6, -4.9), (2.4, 2.2, .7), gold, 0.4, 'plaque'); b('head', (0, -8.6, -5.3), (1.1, 1.1, .4), M('gem', '#38b8a0', glow=False), 0.3, 'jade')
    for s in (-1, 1): b('head', (s * 2.4, -10.0, 0), (.5, 3.0, 8.8), gold, 0.12, 'rib')
    SC.sweep(k.b['crest'], [(0, -11.4, 0), (0, -14.0, 0)], .45, .45, gold, k=6, caps=('flat', 'flat'), name='spike', info={'hem': False}); SC.sweep(k.b['crest'], [(0, -14.2, 0), (0, -16.6, .2), (0, -15.6, 2.4), (0, -12.4, 3.2)], lambda t: 1.0 * (1 - .55 * t) + .2, lambda t: 1.0 * (1 - .5 * t) + .2, C('#d8281e', plain=True), k=8, caps=('round', 'point'), name='tassel', info={'hem': False})
    for s in (-1, 1): b('head', (s * 4.8, -3.0, .4), (1.2, 7.6, 7.4), scale, 0.35, 'dunxiang'); b('head', (s * 5.0, .7, .4), (1.4, .7, 7.6), gold, 0.15, 'flap_rim'); b('head', (s * 4.6, -3.0, -3.6), (.8, 7.4, .6), gold, 0.12, 'flap_edge')
    b('head', (0, -3.0, 4.6), (9.8, 7.6, 1.2), scale, 0.35, 'neck'); b('head', (0, .8, 4.8), (10.0, .7, 1.4), gold, 0.15, 'neck_rim')
    k.torso(red, dark, gold); k.skirt(red, gold, y1=20.4, flare=1.5); b('body', (0, 5.0, 0), (9.2, 9.0, 6.4), lam, 0.6, 'vest')
    for s in (-1, 1): b('body', (s * 2.25, 3.8, -3.5), (3.7, 3.7, .8), gold, 1.0, 'mirror_rim'); b('body', (s * 2.25, 3.8, -3.85), (2.6, 2.6, .5), Me('#e6ecf4'), 0.9, 'mirror'); b('body', (s * 2.4, 15.4, -4.1 - .3), (4.0, 7.6, .7), lam, 0.2, 'apron'); b('body', (s * 2.4, 19.3, -4.5), (4.2, .7, .8), red, 0.12, 'apron_hem'); b('body', (s * 5.2, 15.2, .2), (.8, 7.2, 4.8), lam, 0.2, 'apron_side')
    b('body', (0, 11.2, 0), (9.6, 2.0, 7.0), dark, 0.3, 'belt'); b('body', (0, 11.2, -3.7), (3.0, 2.2, .8), gold, 0.4, 'clasp'); b('body', (0, .5, 0), (8.4, 1.8, 7.2), blue, 0.7, 'scarf'); b('body', (0, 1.9, -3.7), (2.0, 1.8, .9), blue, 0.5, 'scarf_knot')
    k.limbs(red, gold, dark, cream, dark); k.pauldrons(lam, gold, red, 3, 1.02)
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')): b(a, (s * 6.1, 8.7, 0), (4.4, 3.6, 4.5), lam, 0.35, 'bracer')
    return k.r


@recipe
def guard_folk_sand():
    """The sands: a great fluted helmet shaped like a turban, a veil of mail, four plates over the mail, a broad sash, wide trousers, a curved sword."""
    k = K('guard_folk_sand'); b = k.box; steel, gold, mail = Me('#b8c0cc'), Me('#e0b040'), Me('#8d95a2', pattern='scales'); cream, teal, sash, leather = C('#efe4c8', accent='#d8a840', trim=1), C('#1f7f8c'), C('#c8402c'), C('#7a4a2a')
    k.face(skin='#c89468', eye='#3a5a2a', brow='#2a1c14', top=8.2)
    [b('head', (0, y, 0), (w, h, w), steel, 0.6, 'bulb') for y, w, h in ((-8.3, 10.2, 1.2), (-9.4, 11.2, 1.4), (-10.7, 11.0, 1.4), (-11.9, 9.6, 1.2), (-12.9, 7.6, 1.0), (-13.7, 5.4, .9))]; b('head', (0, -14.4, 0), (3.2, .8, 3.2), gold, 0.4, 'cap')
    for i in range(12):                                                    # the flutes, as folds of cloth
        an = i * math.pi / 6; sx, sz = math.sin(an), math.cos(an); SC.sweep(k.b['head'], [(sx * 5.0, -7.8, sz * 5.0), (sx * 5.95, -9.6, sz * 5.95), (sx * 5.7, -11.2, sz * 5.7), (sx * 4.0, -13.2, sz * 4.0), (sx * 1.8, -14.2, sz * 1.8)], .42, .34, gold if i % 3 == 0 else Me('#d4dae4'), k=5, caps=('round', 'round'), name='flute', info={'hem': False})
    b('head', (0, -7.3, 0), (9.8, 1.0, 9.8), gold, 0.2, 'band'); SC.sweep(k.b['crest'], [(0, -14.6, 0), (0, -17.8, 0)], lambda t: .55 * (1 - .8 * t) + .08, None, gold, k=6, caps=('flat', 'point'), name='spike', info={'hem': False}); b('head', (0, -5.7, -5.0), (.8, 3.0, .7), gold, 0.15, 'nasal')
    for s in (-1, 1): b('head', (s * 4.7, -2.8, .3), (1.2, 7.8, 7.8), mail, 0.4, 'aventail')
    b('head', (0, -2.8, 4.5), (9.8, 7.8, 1.2), mail, 0.4, 'aventail'); b('head', (0, 1.0, .4), (10.4, 1.6, 8.8), mail, 0.6, 'aventail_low')
    k.torso(cream, sash, gold); k.skirt(cream, gold, y1=18.6, flare=1.5); b('body', (0, 4.8, 0), (9.0, 8.6, 6.2), mail, 0.6, 'hauberk')
    b('body', (0, 4.6, -3.3), (5.8, 5.8, .8), gold, 0.35, 'plate_rim'); b('body', (0, 4.6, -3.65), (4.9, 4.9, .6), steel, 0.35, 'plate'); b('body', (0, 4.6, -4.0), (1.6, 1.6, .5), M('gem', '#2fb0a8'), 0.5, 'gem')
    for s in (-1, 1): b('body', (s * 4.6, 5.6, 0), (.8, 4.6, 4.0), steel, 0.3, 'side_plate')
    b('body', (0, 10.8, 0), (9.6, 2.8, 6.9), sash, 0.6, 'sash'); b('body', (2.6, 14.4, -3.8), (2.0, 6.0, .7), sash, 0.2, 'sash_end'); b('body', (2.6, 17.4, -3.85), (2.2, .6, .8), gold, 0.1, 'fringe')
    k.limbs(cream, gold, leather, teal, leather)
    for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
        b(l, (s * 2.05, 16.2, 0), (4.5, 7.2, 4.9), teal, 1.0, 'shalwar'); b(l, (s * 2, 22.6, -3.6), (2.0, 1.4, 2.0), leather, 0.4, 'toe_up'); b(a, (s * 6.1, 8.6, 0), (4.4, 3.8, 4.5), steel, 0.35, 'bazuband'); b(a, (s * 6.1, 6.6, 0), (4.6, .6, 4.7), gold, 0.12, 'rim'); b(a, (s * 6.2, .4, 0), (4.8, 3.2, 4.8), mail, 0.8, 'sleeve')
    SC.sweep(k.b['body'], [(-4.9, 10.4, -4.2), (-5.5, 12.6, -1.0), (-6.0, 15.4, 2.6), (-6.0, 17.0, 6.2)], lambda t: .75 + .25 * math.sin(t * 3), .36, leather, k=8, caps=('flat', 'point'), name='scabbard', info={'hem': False}); b('body', (-4.8, 9.7, -5.2), (.9, .9, 2.4), gold, 0.25, 'hilt')
    k.cape(cream, gold, w=9.4, y1=19.0)
    return k.r


@recipe
def guard_folk_terra():
    """The red earth: a long veil of indigo wound about head and face, a quilted coat of squares in blue, red and white, leather charms, brass on the arms, a white feather."""
    k = K('guard_folk_terra'); b = k.box; ind, ind2, brass, leather = C('#2b3f86'), C('#3a54a6'), Me('#d29a3a'), C('#8a4526'); q = [C('#2f4f97', plain=True), C('#a9c4e6', plain=True), C('#bb3a2c', plain=True), C('#f1e8d6', plain=True)]; base = C('#e6d8bc')
    k.face(skin='#7a4a30', eye='#3a2418', brow='#1c120c', top=8.0)
    for i, (y, w, m, t) in enumerate(((-7.4, 9.8, ind, .06), (-8.9, 10.6, ind2, -.09), (-10.4, 9.8, ind, .1), (-11.7, 7.4, ind2, -.08))): bb.cube(k.b['head'], (-w / 2, y - 1.0, -w / 2 + .2), (w, 2.0, w), m, rot=(0, 0, t), pivot=(0, y, 0), name='wrap')
    b('head', (0, -.9, -3.2), (8.8, 3.4, 3.6), ind, 0.7, 'veil'); b('head', (0, -3.0, 2.6), (9.8, 8.4, 5.0), ind, 0.8, 'veil_back'); b('head', (0, 1.0, .2), (10.4, 2.0, 8.8), ind2, 0.8, 'veil_low'); b('head', (0, -9.0, -5.4), (2.0, 2.0, .6), brass, 0.4, 'brooch')
    k.plume(C('#f6f2e8', plain=True), l=3.0, back=4.6)
    k.torso(base, leather, brass); k.skirt(base, C('#2f4f97'), y1=19.6, flare=1.9)
    for f in (-1, 1):                                                       # the quilting: squares, no two neighbours alike
        for r in range(5):
            for c in range(4): b('body', (-3.15 + c * 2.1, 1.2 + r * 2.05, f * 2.95), (2.0, 1.95, .7), q[(r * 2 + c + (r // 2)) % 4], 0.3, 'patch')
        for r in range(4):
            for c in range(5): b('body', (-4.6 + c * 2.3, 12.6 + r * 2.0, f * (3.6 + r * .42)), (2.2, 1.9, .6), q[(r + c * 3 + 1) % 4], 0.3, 'patch')
    for s in (-1, 1):
        for r in range(4): b('body', (s * (4.55 + max(0, r - 2) * .3), 2.0 + r * 2.5, 0), (.7, 2.3, 4.6), q[(r + (s > 0)) % 4], 0.3, 'patch'); b('body', (s * (5.2 + r * .42), 12.8 + r * 2.0, 0), (.7, 1.9, 5.0), q[(r * 3 + 2) % 4], 0.3, 'patch')
    b('body', (0, 11.3, 0), (9.6, 1.6, 7.2), leather, 0.3, 'belt'); b('body', (0, 11.3, -3.8), (2.2, 2.2, .7), brass, 0.5, 'buckle')
    for x in (-1.9, 0, 1.9): b('body', (x, 3.6 + abs(x) * -.3, -3.7), (1.4, 1.6, .7), leather, 0.25, 'charm'); b('body', (x, 3.6 + abs(x) * -.3, -4.05), (.5, .6, .3), brass, 0.15, 'charm_stud')
    k.limbs(base, brass, M('skin', '#7a4a30'), q[0], leather)
    for s, a in ((-1, 'right_arm'), (1, 'left_arm')):
        for r in range(3): b(a, (s * 6.15, .2 + r * 2.0, 0), (4.8 - r * .1, 1.9, 4.8 - r * .1), q[(r + (s > 0) * 2) % 4], 0.6, 'patch')
        for r in range(2): b(a, (s * 6.0, 9.0 + r * 1.3, 0), (4.3, .7, 4.4), brass, 0.3, 'ring')
    return k.r


@recipe
def guard_folk_snow():
    """The north: a pointed helmet with a red pennon over a veil of mail, a long red coat with a white sash across the chest, gold bars, fur at neck and cuffs, yellow boots, wooden powder tubes on a strap."""
    k = K('guard_folk_snow'); b = k.box; steel, gold, mail = Me('#c4ccd8'), Me('#e0b040'), Me('#8d95a2', pattern='scales'); red, white, fur, boot, wood = C('#ad2630', accent='#e8c060', trim=1), C('#f4f2ec'), M('fur', '#7a6450'), C('#d99a34'), C('#8a5a34')
    k.face(skin='#ecc4a4', eye='#3a6a9a', brow='#8a6a44', beard='#a07a4c', top=8.2)
    for i, (y, w) in enumerate(((-8.4, 9.8), (-9.9, 8.6), (-11.3, 6.8), (-12.6, 4.8), (-13.8, 3.0))): b('head', (0, y, 0), (w, 1.7, w), steel, 0.6, 'cone')
    b('head', (0, -7.6, 0), (10.2, 1.0, 10.2), gold, 0.2, 'band'); b('head', (0, -8.6, -4.8), (2.2, 2.4, .7), gold, 0.4, 'plaque'); SC.sweep(k.b['crest'], [(0, -14.2, 0), (0, -18.6, 0)], lambda t: .5 * (1 - .6 * t) + .08, None, gold, k=6, caps=('flat', 'point'), name='spike', info={'hem': False}); _tail(k, 'crest', [(0, -17.4, .3), (.2, -17.6, 2.6), (-.2, -16.8, 5.2)], lambda t: 1.0 * (1 - t) + .1, C('#d8282e', plain=True), .16)
    for s in (-1, 1): b('head', (s * 4.7, -3.2, .5), (1.2, 7.2, 7.4), mail, 0.4, 'aventail')
    b('head', (0, -3.2, 4.5), (9.8, 7.2, 1.2), mail, 0.4, 'aventail')
    k.torso(red, C('#2a2a34'), gold); k.skirt(red, gold, y1=21.0, flare=1.9)
    for i in range(4): b('body', (0, 2.6 + i * 2.1, -3.15), (6.4, .6, .5), gold, 0.12, 'frog'); [b('body', (s * 3.2, 2.6 + i * 2.1, -3.3), (.9, .9, .5), gold, 0.3, 'button') for s in (-1, 1)]
    for i in range(9): t = i / 8; b('body', (-3.6 + 7.2 * t, 1.6 + 8.2 * t, -3.55), (1.7, 1.7, .5), white, 0.3, 'sash')       # across the chest
    b('body', (4.4, 11.6, -2.4), (1.6, 2.4, 2.2), white, 0.4, 'sash_knot'); b('body', (4.6, 15.0, -2.8), (1.3, 5.4, .7), white, 0.2, 'sash_end'); b('body', (0, 6.0, 3.05), (8.0, 1.6, .5), white, 0.2, 'sash_back')
    for i in range(5): t = i / 4; b('body', (3.4 - 6.8 * t * .8, 3.2 + 6.6 * t, -4.0), (.9, 1.9, .9), wood, 0.3, 'charge')
    b('body', (0, .5, .1), (9.8, 2.2, 8.4), fur, 0.8, 'collar'); k.limbs(red, gold, C('#4a3424'), C('#3a3a4a'), boot)
    for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')): b(a, (s * 6, 10.2, 0), (4.8, 1.8, 4.9), fur, 0.6, 'cuff_fur'); b(a, (s * 6.1, .8, 0), (4.7, 3.0, 4.7), red, 0.8, 'shoulder'); b(a, (s * 6.1, 2.3, 0), (4.8, .5, 4.8), gold, 0.12, 'braid')
    for i in range(8): an = (i + .5) * math.pi / 4; b('body', (math.sin(an) * 5.3, 20.7, -math.cos(an) * 4.3), (3.4, 1.4, 1.8), fur, 0.5, 'hem_fur') if abs(math.sin(an)) > .3 or math.cos(an) < 0 else None
    return k.r


@recipe
def guard_folk_jungle():
    """The jungle: barefoot, ropes wound about the body over a short green jacket, a broad collar and a tiered helm of gold, a folded cloth about the hips, on the back a long shield of plaited cane."""
    k = K('guard_folk_jungle'); b = k.box; gold, bronze = Me('#e2b23c'), Me('#b4762c'); skin = M('skin', '#b07a50'); green, rope, cloth, cane = C('#2f7d4c', accent='#e2b23c', trim=1), C('#d3b478'), C('#b0522a', accent='#e2b23c', trim=1), C('#c79a52')
    k.face(skin='#b07a50', eye='#3a2a1a', brow='#1c140e', top=8.2)
    for i, (y, w, h) in enumerate(((-8.2, 9.6, 1.8), (-9.8, 8.4, 1.6), (-11.2, 6.6, 1.4), (-12.5, 5.0, 1.3), (-13.7, 3.4, 1.2), (-14.8, 2.0, 1.2))): b('head', (0, y, 0), (w, h, w), gold if i % 2 == 0 else green, 0.4, 'tier')
    SC.sweep(k.b['crest'], [(0, -15.2, 0), (0, -18.4, 0)], lambda t: .6 * (1 - .8 * t) + .08, None, gold, k=6, caps=('flat', 'point'), name='spire', info={'hem': False})
    for s in (-1, 1): b('head', (s * 4.7, -4.6, .2), (.9, 4.8, 3.6), gold, 0.35, 'ear_plate'); SC.sweep(k.b['head'], [(s * 4.9, -7.2, -1.0), (s * 6.2, -9.0, .2), (s * 6.4, -11.4, 1.0)], lambda t: .9 * (1 - t) + .1, .3, gold, k=6, caps=('flat', 'point'), name='flame', info={'hem': False})
    b('head', (0, -4.0, 4.5), (8.8, 6.4, 1.0), green, 0.4, 'neck_cloth'); b('head', (0, -8.4, -5.0), (2.2, 2.2, .6), M('gem', '#c83a3a'), 0.5, 'gem')
    k.torso(green, gold, M('gem', '#38b070')); b('body', (0, .7, 0), (9.6, 1.6, 8.0), gold, 0.6, 'collar'); b('body', (0, 1.9, 0), (8.9, 1.0, 7.0), bronze, 0.3, 'collar2')
    for i in range(6): b('body', (0, 3.3 + i * 1.25, 0), (9.3 + (i % 2) * .15, 1.15, 6.6 + (i % 2) * .15), rope if i % 2 == 0 else C('#c2a064'), 0.55, 'rope')
    k.skirt(cloth, gold, y1=17.6, flare=1.0); b('body', (0, 15.6, -3.9), (2.6, 7.6, .8), cloth, 0.3, 'fold'); b('body', (0, 19.3, -3.95), (3.0, .7, .9), gold, 0.12, 'fold_hem'); [b('body', (s * 1.9, 13.4, -3.9), (1.6, 3.4, .7), gold, 0.3, 'pendant') for s in (-1, 1)]
    for s, a, l in ((-1, 'right_arm', 'right_leg'), (1, 'left_arm', 'left_leg')):
        x = s * 6; b(a, (x, 3.4, 0), (3.9, 6.8, 3.9), skin, 0.5, 'upper'); b(a, (x, 8.4, 0), (3.6, 5.4, 3.7), skin, 0.4, 'fore'); b(a, (x, 12.4, 0), (3.4, 3.0, 3.5), skin, 0.5, 'hand'); b(a, (x - s * 1.5, 12.1, -1.6), (.9, 1.8, 1.0), skin, 0.3, 'thumb')
        b(a, (x, .4, 0), (4.7, 2.6, 4.7), green, 0.8, 'sleeve'); b(a, (x, 1.8, 0), (4.8, .6, 4.8), gold, 0.15, 'rim'); b(a, (x, 5.0, 0), (4.3, .9, 4.4), gold, 0.25, 'armlet'); b(a, (x, 9.8, 0), (4.1, 1.8, 4.2), gold, 0.3, 'bracelet')
        x = s * 2; b(l, (x, 17.6, 0), (3.7, 9.6, 3.7), skin, 0.5, 'leg'); b(l, (x, 22.9, -.8), (3.7, 2.0, 5.0), skin, 0.6, 'foot'); b(l, (x, 21.2, 0), (4.2, 1.2, 4.3), gold, 0.3, 'anklet')
    b('cape', (0, 7.4, 4.9), (8.4, 14.6, .9), cane, 0.5, 'shield'); b('cape', (0, 7.4, 5.3), (9.0, .7, .9), gold, 0.15, 'shield_band'); [b('cape', (0, y, 5.35), (8.6, .5, .7), bronze, 0.12, 'cane') for y in (2.0, 4.7, 10.1, 12.8)]; b('cape', (0, 7.4, 5.7), (2.6, 2.6, .8), gold, 0.8, 'boss')
    return k.r


@recipe
def guard_folk_end():
    """(r118) The Citadel of the End: black of skin, a tall closed helm of ivory with a violet slit, plates of ivory over black mail, a long violet tabard, a half veil over the mouth (SG-E01: one does not meet his eyes)."""
    k = K('guard_folk_end'); b = k.box; ivory, steel, black, vio, gem = Me('#e6e0ee'), Me('#3a3250', rivets=True), C('#1a1522'), C('#5a2ea0', accent='#e8d8ff', trim=1), M('gem', '#c070ff', glow=True); mail = Me('#2a2438', pattern='scales')
    k.face(skin='#1c1626', eye='#c060ff', brow='#0c0812', top=8.4, nose=False)
    b('head', (0, -8.4, .2), (9.6, 3.4, 9.8), ivory, 1.0, 'bowl'); b('head', (0, -11.0, .6), (7.2, 3.0, 7.8), ivory, 1.0, 'bowl2'); b('head', (0, -13.4, 1.2), (4.4, 2.8, 5.0), ivory, 0.9, 'bowl3'); b('head', (0, -7.0, -.1), (10.0, .7, 10.0), steel, 0.15, 'band'); b('head', (0, -9.2, -5.0), (1.4, 4.4, .6), gem, 0.2, 'stone')
    for s in (-1, 1): b('head', (s * 4.9, -3.4, .8), (.9, 7.6, 7.0), ivory, 0.35, 'cheek'); b('head', (s * 5.1, -3.4, -2.6), (.8, 6.0, .7), steel, 0.12, 'cheek_rim')
    b('head', (0, -1.0, -4.5), (7.6, 3.2, .5), vio, 0.12, 'veil'); b('head', (0, -3.2, 4.9), (9.4, 7.6, 1.0), mail, 0.3, 'neck')
    k.torso(black, steel, ivory); k.skirt(black, ivory, y1=20.6, flare=1.2); k.tabard(vio, ivory, y1=20.0, w=4.8); k.cuirass(ivory, steel, steel); b('body', (0, 4.0, -4.3), (1.8, 1.8, .6), gem, 0.4, 'heart'); k.limbs(black, ivory, steel, black, steel); k.pauldrons(ivory, steel, steel, 3, 1.08); k.gauntlets(ivory, steel); k.cape(vio, ivory, w=9.6, y1=20.5)
    return k.r


@recipe
def guard_folk_night():
    """(r118) The City that Never Sleeps: its own guards, in a black tailcoat with gold buttons and white gloves, a flat cap with a gold band, a red sash, dark glass before the eyes."""
    k = K('guard_folk_night'); b = k.box; coat, white, red, gold, blk = C('#1a1a24', accent='#e0b040', trim=1), C('#f4f0e8'), C('#b01a2a'), Me('#e6b53c'), Me('#22222c')
    k.face(skin='#e8c4a8', eye='#3a3a4a', brow='#2a2020', top=8.2); b('head', (0, -8.2, .2), (9.4, 1.8, 9.4), coat, 0.5, 'cap'); b('head', (0, -9.6, .5), (11.0, 1.6, 10.8), coat, 0.7, 'crown'); b('head', (0, -7.4, 0), (9.7, .8, 9.6), gold, 0.15, 'band'); b('head', (0, -7.0, -5.4), (7.0, .5, 2.4), blk, 0.2, 'peak'); b('head', (0, -9.0, -5.1), (1.8, 1.8, .5), gold, 0.4, 'badge')
    for s in (-1, 1): b('head', (s * 2.1, -3.9, -4.4), (3.1, 1.7, .4), M('gem', '#1c1c2a'), 0.25, 'glass')
    b('head', (0, -4.2, -4.4), (1.2, .4, .4), gold, 0.08, 'bridge'); k.torso(coat, red, gold); b('body', (0, 3.6, -3.35), (3.0, 6.6, .6), white, 0.12, 'shirt'); b('body', (0, 1.6, -3.8), (2.4, 1.2, .5), red, 0.2, 'bow'); b('body', (0, .5, 0), (7.8, 1.2, 6.6), white, 0.3, 'collar')
    for s in (-1, 1): [b('body', (s * 2.3, y, -3.5), (.8, .8, .4), gold, 0.25, 'button') for y in (3.2, 5.6, 8.0)]; k.plate('body', (s * 2.6, 17.4, 3.4), 3.6, 11.6, coat, name='tail'); b('body', (s * 4.6, 1.4, 0), (4.6, .9, 4.8), gold, 0.3, 'epaulet')
    b('body', (0, 10.4, 0), (8.8, 2.0, 5.8), red, 0.3, 'sash'); k.limbs(coat, gold, white, coat, blk); return k.r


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
