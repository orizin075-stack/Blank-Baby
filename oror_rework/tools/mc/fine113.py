"""fine113.py: (r113, the user: "もうちょいこまごました装飾とかをね") the small things: buttons and their loops, seams, laces, cords, little pouches, beads along a hem, a badge
on the sleeve, links and charms no bigger than a pixel. Each has a sign of its own (a gear, a leaf, a key...) that comes again on breast, sleeve, hem and back.
Laid over a finished figure: where the cloth ends is read off the figure itself, so nothing sinks in and nothing floats."""
import math
import numpy as np
import bb
from paint import M
from colors import shade, hexc


def sh(c, k): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in shade(c, k))
def C(c): return M('cloth', c, plain=True, stiff=True)


class Hand:
    """What sews: a figure, its outer faces, and cubes of any size."""

    def __init__(self, r):
        self.r, self.h = r, r.h; self.box = {}
        for s in r.sculpt.surfs:
            V = np.asarray(s.V, float); self.box.setdefault(s.bone.name, []).append((V.min(0), V.max(0), s.name))
        self.n = 0

    def z(self, x, y, bones=('torso', 'hips'), back=False, lim=3.2, pad=0.02):
        T = self.h.T; d = T['chest'][2] / 2; best = d if back else -d
        for b in bones:
            for lo, hi, nm in self.box.get(b, ()):
                if lo[0] - 0.05 <= x <= hi[0] + 0.05 and lo[1] - 0.05 <= y <= hi[1] + 0.05 and (hi[2] - lo[2] > 0.05 or True):
                    v = hi[2] if back else lo[2]
                    if abs(v) < d + lim: best = max(best, v) if back else min(best, v)
        return best + (pad if back else -pad)

    def side(self, bone, y, sx, lim=2.2):
        """How far out the sleeve or the boot goes at that height."""
        b = self.r.by_name[bone]; x0 = b.pivot[0]; best = x0 + sx * 1.0
        for lo, hi, nm in self.box.get(bone, ()):
            if lo[1] - 0.05 <= y <= hi[1] + 0.05: v = hi[0] if sx > 0 else lo[0]; best = (max if sx > 0 else min)(best, v) if abs(v - x0) < self.h.T['arm'][0] / 2 + lim else best
        return best

    def fz(self, bone, x, y, lim=2.0):
        best = -0.5
        for lo, hi, nm in self.box.get(bone, ()):
            if lo[0] - 0.05 <= x <= hi[0] + 0.05 and lo[1] - 0.05 <= y <= hi[1] + 0.05 and lo[2] > -self.h.T['arm'][1] / 2 - lim: best = min(best, lo[2])
        return best - 0.02

    def c(self, bone, at, sz, col, rot=(0, 0, 0), pivot=None, skip=None):
        """A bit, centred at `at`; bone: a bone or its name."""
        b = self.r.by_name[bone] if isinstance(bone, str) else bone; b = self.r.by_name.get(b.name + '~') or self.r.bone(b.name + '~', b, tuple(b.pivot))      # on a bone of their own: from afar the game leaves them out (client/Stance.near)
        at = np.asarray(at, float); sz = np.asarray(sz, float); m = col if isinstance(col, dict) else C(col); self.n += 1
        bb.cube(b, tuple(at - sz / 2), tuple(sz), m, rot=rot, pivot=tuple(at if pivot is None else pivot), name='fine', info={'ao': False}, **({'skip': skip} if skip else {}))


# ---------------------------------------------------------------------------- the signs, each a few bits in a plane (x, y), facing out; k: its size in pixels
def sign(s, bone, at, kind, k, m, g, dark, plane='z', d=0.16, back=False):
    """at: the middle of the sign on the surface. plane z: on the breast (or the back); x: on a sleeve's outside (sx in `back`)."""
    ax, ay, az = at
    def b(x, y, w, h, col, a=0.0, o=0.0):
        t = d + o
        if plane == 'z': f = -1 if not back else 1; s.c(bone, (ax + x * k, ay + y * k, az + f * t / 2), (w * k, h * k, t), col, (0, 0, a), skip=('back',) if not back else ('front',))
        else: f = back; s.c(bone, (ax + f * t / 2, ay + y * k, az - f * x * k), (t, h * k, w * k), col, (-f * a, 0, 0), skip=('left',) if f > 0 else ('right',))
    q = math.pi / 4
    if kind == 'gear': b(0, 0, .95, .3, m); b(0, 0, .3, .95, m, o=.01); b(0, 0, .95, .28, m, q, .02); b(0, 0, .95, .28, m, -q, .03); b(0, 0, .5, .5, dark, o=.05); b(0, 0, .26, .26, g, q, .1)
    elif kind == 'leaf': b(0, -.05, .5, .8, g, .5); b(.3, .12, .3, .5, sh(g, .85), 1.0, .02); b(-.12, .4, .12, .4, m, .3, .04)
    elif kind == 'star': b(0, 0, .24, 1.0, m); b(0, 0, 1.0, .24, m, o=.01); b(0, 0, .5, .5, m, q, .03); b(0, 0, .26, .26, g, q, .08)
    elif kind == 'cross': b(0, 0, .22, 1.0, m); b(0, -.12, .74, .22, m, o=.01); b(0, -.12, .26, .26, g, q, .06)
    elif kind == 'flower': [b(.27 * math.cos(a), .27 * math.sin(a), .4, .4, g if i % 2 else sh(g, .9), a, .01 * i) for i, a in enumerate((.3, .3 + math.pi / 2, .3 + math.pi, .3 + 1.5 * math.pi))]; b(0, 0, .28, .28, m, q, .08)
    elif kind == 'key': b(0, -.32, .42, .42, m, q); b(0, -.32, .18, .18, dark, q, .04); b(0, .16, .14, .72, m, 0, .01); b(.14, .34, .24, .12, m); b(.12, .14, .18, .12, m)
    elif kind == 'coin': b(0, 0, .78, .78, m); b(0, 0, .78, .78, m, q, .01); b(0, 0, .4, .4, sh(m, 1.18), q, .06); b(0, 0, .14, .46, dark, 0, .09)
    elif kind == 'cap': b(0, -.1, .86, .3, g); b(0, -.32, .54, .24, g, 0, .01); b(0, .24, .26, .46, '#f0e6d4'); b(-.2, -.14, .14, .14, '#f8f4ea', 0, .04); b(.18, -.26, .14, .14, '#f8f4ea', 0, .04)
    elif kind == 'drop': b(0, .12, .6, .6, g, q); b(0, -.26, .26, .4, g, 0, .01); b(-.1, .14, .16, .16, '#ffffff', 0, .05); b(0, -.5, .3, .14, m)
    elif kind == 'note': b(-.18, .3, .34, .26, m, -.3); b(.0, -.08, .12, .8, m); b(.18, -.38, .36, .16, m, .5); b(.22, -.16, .28, .12, m, .5)
    elif kind == 'bee': b(0, .02, .4, .64, '#f0b83a'); b(0, -.08, .42, .12, '#3a2a1c', 0, .03); b(0, .14, .42, .12, '#3a2a1c', 0, .03); b(-.34, -.16, .42, .24, '#eaf4ff', .5, .01); b(.34, -.16, .42, .24, '#eaf4ff', -.5, .01)
    elif kind == 'feather': b(0, 0, .12, 1.0, m, .35, .03); [b(-.1 + i * .1, -.3 + i * .24, .52 - .06 * i, .16, g if i % 2 else sh(g, .88), -.35, .01) for i in range(3)]
    elif kind == 'rune': b(-.2, 0, .14, .9, g); b(.08, -.28, .5, .14, g, .6, .01); b(.08, .06, .5, .14, g, -.6, .01); b(.28, .3, .14, .4, g)
    elif kind == 'moon': b(-.2, 0, .22, .66, m); b(0, -.34, .4, .2, m, .5, .01); b(0, .34, .4, .2, m, -.5, .01); b(.22, 0, .2, .2, g, q, .02)
    elif kind == 'flame': b(0, .14, .56, .56, '#e8582a', q); b(0, -.24, .3, .56, '#f08a30', 0, .01); b(.0, .18, .28, .28, '#ffd860', q, .05)
    elif kind == 'fish': b(-.06, 0, .56, .36, g); b(.34, 0, .28, .28, sh(g, .85), q); b(-.24, -.04, .1, .1, dark, 0, .04)
    elif kind == 'hammer': b(0, .16, .16, .8, '#8a5e36', .4); b(-.16, -.28, .62, .28, m, .4, .02)
    elif kind == 'lamp': b(0, .04, .4, .5, '#ffd878'); b(0, -.28, .52, .14, m); b(0, .34, .52, .14, m); b(0, -.44, .16, .18, m)
    elif kind == 'eye': b(0, 0, .72, .72, m, q); b(0, 0, .52, .52, '#f4f0ec', q, .03); b(0, 0, .3, .3, g, q, .06); b(0, 0, .1, .26, dark, 0, .1)
    elif kind == 'butterfly': b(-.24, -.14, .42, .42, g, .3); b(.24, -.14, .42, .42, g, -.3); b(-.2, .24, .28, .28, sh(g, .85), .3); b(.2, .24, .28, .28, sh(g, .85), -.3); b(0, .02, .1, .74, m, 0, .03)
    elif kind == 'wheat': b(0, .12, .1, .9, '#c8a040'); [b(sx * .16, -.36 + i * .2, .24, .14, '#e8c860', sx * .6, .01) for i in range(3) for sx in (-1, 1)]
    elif kind == 'shard': b(0, 0, .34, .9, g, .15); b(.24, .16, .24, .56, sh(g, .86), .5, .01); b(-.24, .2, .22, .46, sh(g, .92), -.4, .02)
    elif kind == 'ring': [b(.32 * math.cos(a), .32 * math.sin(a), .2, .3, m, a, .005 * i) for i, a in enumerate(np.arange(8) * math.pi / 4)]; b(0, 0, .2, .2, g, q, .02)
    elif kind == 'paw': b(0, .16, .5, .4, m); [b(-.3 + .2 * i, -.2 - (.1 if i in (1, 2) else 0), .16, .22, m) for i in range(4)]
    elif kind == 'bell': b(0, 0, .5, .5, m); b(0, .28, .68, .14, m); b(0, .42, .18, .18, dark); b(0, -.34, .2, .2, m)
    elif kind == 'thorn': b(0, 0, .14, 1.0, m, .3); [b(sx * .16, -.24 + i * .3, .34, .12, m, sx * -.7, .01) for i, sx in enumerate((-1, 1, -1))]; b(.16, -.46, .3, .3, g, q, .03)
    elif kind == 'brush': b(.06, .2, .14, .7, '#a87848', .4); b(-.2, -.26, .26, .34, g, .4, .02); b(.3, -.2, .22, .22, m, 0, .01); b(.36, .12, .18, .18, '#5ab0e8')
    elif kind == 'stitch': b(0, 0, .8, .12, g, q); b(0, 0, .8, .12, g, -q, .01)


# what each wears: (sign, metal, gem or thread, second cloth, sets)
# sets: buttons, frogs (braid loops), lace (corset at the back), cords (aiguillette), pouches, beads (hem), stitches, patches, badge, straps, bangles, quills (pens, tools in loops), ribbons, pearls, rivets
W = {
    'hanaen': ('flame', '#e0b050', '#f08a30', '#c8402c', 'frogs badge pouches beads bangles quills stitches'), 'shirin': ('hammer', '#c8963c', '#ff9a3a', '#4a2a18', 'rivets straps badge pouches quills bangles stitches'),
    'qualia': ('rune', '#c0a8f0', '#c8a0ff', '#5a4a8a', 'buttons badge quills beads stitches pearls'), 'byakuto': ('cross', '#d8c078', '#c84a4a', '#26365e', 'buttons badge quills pouches bangles stitches lace'),
    'rurika': ('drop', '#c8a050', '#ff8ab0', '#c83a3a', 'lace badge pouches beads bangles ribbons pearls'), 'grete': ('moon', '#d8c8f4', '#f4e8a0', '#a85ae8', 'lace ribbons badge beads bangles pearls stitches'),
    'juno': ('key', '#d8b850', '#a8d8ff', '#26386a', 'frogs cords badge buttons pouches straps'), 'leohart': ('paw', '#c8a050', '#e8c060', '#5a3a24', 'straps pouches patches badge stitches rivets quills'),
    'chiho': ('wheat', '#c8a050', '#8ac050', '#c84a3a', 'buttons patches pouches badge stitches ribbons'), 'lyselia': ('leaf', '#c8a850', '#8ad050', '#d8b8e0', 'lace badge beads pouches ribbons pearls bangles'),
    'fioretta': ('leaf', '#c0d8c8', '#5ae0a8', '#a8e0c0', 'buttons badge quills pouches beads stitches'), 'shiori': ('flower', '#d8c0f0', '#ffb0d0', '#f0e8f8', 'cords badge beads pearls ribbons stitches'),
    'sephilia': ('leaf', '#c8d850', '#7ad060', '#d8f0c0', 'badge beads bangles cords pouches pearls'), 'sakuma': ('cap', '#a89060', '#d84a3a', '#5a5248', 'patches pouches straps badge stitches buttons quills'),
    'serephia': ('cap', '#b8a8d8', '#a88ae8', '#d8d8e8', 'buttons badge quills beads pouches stitches'), 'orvio': ('cap', '#8ac0a0', '#a0ffc0', '#3a5a50', 'straps badge beads patches cords stitches'),
    'phronophoros': ('ring', '#f0d070', '#8ab0ff', '#d0dcf4', 'frogs cords badge beads pearls bangles'), 'axiom': ('rune', '#b0c8e8', '#a8d8ff', '#a890e0', 'buttons badge quills pouches stitches straps'),
    'mangan': ('butterfly', '#f0d890', '#d090f8', '#a8d8ff', 'pearls ribbons beads badge cords bangles'), 'verinoea': ('eye', '#e8bc50', '#5ad0ff', '#f4f4fa', 'frogs cords badge beads pearls bangles'),
    'metsuen': ('butterfly', '#d8d8e4', '#d83a4a', '#8a1a2a', 'ribbons beads badge pearls cords bangles'), 'mirei': ('feather', '#d8b050', '#5ac08a', '#c84a3a', 'buttons ribbons badge quills pouches stitches'),
    'gozo': ('coin', '#e8bc48', '#d84a3a', '#4a2a18', 'rivets straps bangles badge pouches patches'), 'noel': ('note', '#f0d070', '#5a9af0', '#8a3a4a', 'frogs cords badge beads ribbons pouches'),
    'togo': ('hammer', '#d0d4dc', '#e05040', '#c83a34', 'stitches quills pouches badge patches straps'), 'tomari': ('lamp', '#e8c070', '#ffd070', '#f4e8d0', 'buttons ribbons badge beads pouches stitches'),
    'kinsei': ('coin', '#f0c850', '#a060d8', '#f4f0f8', 'frogs cords badge buttons bangles pouches'), 'lunaria': ('moon', '#f0e0a0', '#a890ff', '#6a5aa8', 'beads pearls badge bangles cords ribbons'),
    'iroha': ('brush', '#f0c050', '#f05a90', '#5ab0e0', 'patches quills pouches badge buttons ribbons stitches'), 'homura': ('lamp', '#f0a848', '#ffc850', '#e06a2a', 'straps rivets pouches badge quills patches stitches'),
    'genzo': ('fish', '#c8b888', '#8ac0d0', '#c84a3a', 'patches pouches quills badge stitches straps'), 'mitsuba': ('bee', '#f0b830', '#ffd860', '#4a3420', 'buttons ribbons badge beads pouches stitches'),
    'sawarabi': ('feather', '#f0c860', '#f4f0e0', '#c85a3a', 'straps pouches badge buttons quills ribbons stitches'), 'clemens': ('cross', '#e0b850', '#a03a5a', '#7a2a4a', 'cords badge beads bangles pearls frogs'),
    'kuro': ('feather', '#c8a050', '#8a6ab0', '#6a5a8a', 'straps pouches quills badge patches buttons bangles'),
    # the gods. Kokuhaku and Shinra dress plainly, the texts say: needlework only
    'kokuhaku': ('stitch', '#8c92a2', '#c8ccd8', '#e8e9ee', 'stitches plaincord'), 'shinra': ('flower', '#d8dce6', '#b8c4e8', '#c8b4a0', 'buttons stitches badge ribbons'), 'taika': ('stitch', '#8a7a68', '#b89a78', '#e8e0d0', 'stitches patches plaincord'),
    'riha': ('bell', '#f0c850', '#ff9ac0', '#8ac8ff', 'ribbons beads badge pouches bangles pearls stitches'), 'tenki': ('star', '#e8bc48', '#4a90f0', '#f4e4b8', 'cords badge beads bangles pearls'), 'berit': ('gear', '#d8a848', '#7df0c8', '#22305c', 'buttons quills pouches badge straps stitches bangles'),
    'elseria': ('star', '#c8d8f0', '#8ad8ff', '#7fbde6', 'cords beads badge pearls bangles'), 'valeria': ('gear', '#d09040', '#ffb050', '#6a4a30', 'rivets quills pouches straps badge patches stitches'), 'huang_linghua': ('flame', '#e8c048', '#4ac890', '#c02a2a', 'cords badge beads bangles pearls frogs'),
    'ferdinand': ('gear', '#d8b050', '#8bcfe2', '#6a3030', 'buttons quills pouches badge cords straps stitches'), 'nortia': ('star', '#ffd45a', '#5ae0ff', '#d6303c', 'patches buttons badge pouches ribbons beads stitches'), 'lucifara': ('thorn', '#d8b054', '#e02a48', '#5a0a18', 'cords beads badge pearls bangles ribbons'),
    'mary_sue': ('flower', '#e0b858', '#ff9ac8', '#f4f0ff', 'straps badge buttons pouches bangles stitches ribbons'), 'savior': ('cross', '#e0c070', '#7ab0f0', '#5470b0', 'cords badge beads patches bangles'), 'gokuka': ('eye', '#8a7a9a', '#a060e0', '#4a2a6e', 'beads badge bangles straps'),
    'merlinus': ('rune', '#d8b054', '#40f0e0', '#8a5ad0', 'patches badge quills pouches beads pearls stitches'), 'arcana': ('ring', '#e0c478', '#b090ff', '#d8c8ff', 'cords beads badge pearls bangles ribbons'), 'hakyoku': ('eye', '#dfe2ee', '#a47cff', '#8a6ae8', 'rivets badge bangles straps'),
    'ain_sof_aur': ('ring', '#e0c060', '#8ac8ff', '#8a70d0', 'cords badge beads pearls bangles frogs'), 'angra_mainyu': ('thorn', '#8e92a2', '#c0304a', '#3a2a40', 'buttons cords badge beads bangles'), 'magna_mater': ('leaf', '#dcc07a', '#8ac070', '#f4e6c4', 'beads badge pearls bangles cords ribbons'),
    'ouroboros': ('ring', '#e0c060', '#a890f0', '#2a3a6a', 'frogs cords badge beads bangles'), 'miyohime': ('flower', '#e8c870', '#ff9ab8', '#d8485e', 'ribbons beads badge pearls bangles stitches'), 'innocence': ('star', '#f0d070', '#8ac8ff', '#ff9ac8', 'patches buttons badge pouches ribbons stitches'),
    'brutality': ('stitch', '#7a6a5a', '#8a7a68', '#3a2a20', 'rivets straps stitches patches'), 'cursed_love': ('flower', '#c8a050', '#d03050', '#5a0a1c', 'lace ribbons beads badge pearls bangles'), 'relentless_research': ('cross', '#d8b050', '#6ae0c8', '#8bdbc7', 'buttons quills badge pouches stitches bangles'),
    'fallen_savior': ('cross', '#c8b888', '#7a9ac0', '#5a4a3a', 'straps rivets patches badge stitches pouches'), 'sweet_pact': ('coin', '#e0b858', '#ffd070', '#efe4cc', 'patches pouches beads badge cords quills stitches'), 'yggdrasil_avatar': ('flower', '#c8d890', '#ffd0e4', '#8ac060', 'ribbons beads badge pearls bangles'),
    'forbidden_arcana': ('rune', '#b8a0e8', '#d0a8ff', '#5a3a9a', 'beads badge cords bangles'),
}


def apply(r):
    w = W.get(r.key); h = getattr(r, 'h', None)
    if w is None or h is None or getattr(r, 'sculpt', None) is None or getattr(r, '_fine', False): return r
    r._fine = True; kind, m, g, c2, sets = w; S = set(sets.split()); s = Hand(r); T = h.T; dark = sh(m, 0.45); hi = sh(m, 1.25)
    top, waist, pel = h.top, h.waist_y, h.pelvis_top; cw, cd = T['chest'][0], T['chest'][2]; aw, ad = T['arm']; bust = T.get('bust') or 0
    torso, hips = h.torso, h.hips; long_hair = r.key in ('kokuhaku',) or any(b.name.startswith('hair_back') for b in r.bones)
    # ------------------------------------------------------------------ the breast
    if 'buttons' in S:
        n = 5
        for i in range(n): y = top + 1.6 + i * (waist - top - 1.8) / (n - 1); z = s.z(0.55, y); s.c(torso, (0.55, y, z - 0.14), (0.5, 0.5, 0.28), m, (0, 0, 0.785)); s.c(torso, (0.55, y, z - 0.3), (0.18, 0.18, 0.1), hi); s.c(torso, (-0.1, y, z - 0.03), (0.7, 0.16, 0.1), c2)
    if 'frogs' in S:
        for i in range(4):
            y = top + 1.8 + i * 1.55; z = s.z(0, y)
            for e in (-1, 1): s.c(torso, (e * 0.95, y, s.z(e * 0.95, y) - 0.06), (1.5, 0.24, 0.14), m); s.c(torso, (e * 1.75, y, s.z(e * 1.75, y) - 0.1), (0.42, 0.42, 0.2), m, (0, 0, 0.785)); s.c(torso, (e * 1.75, y + 0.44, s.z(e * 1.75, y + 0.44) - 0.06), (0.2, 0.5, 0.12), c2)
            s.c(torso, (0, y, z - 0.18), (0.5, 0.5, 0.3), hi, (0, 0, 0.785))
    if 'plaincord' in S:
        for i in range(3): y = top + 2.0 + i * 1.7; s.c(torso, (1.0 - i * 0.35, y, s.z(1.0, y) - 0.05), (0.9, 0.18, 0.12), g, (0, 0, 0.5)); s.c(torso, (1.0 - i * 0.35, y, s.z(1.0, y) - 0.07), (0.9, 0.18, 0.12), g, (0, 0, -0.5))
    bx_ = -(cw / 2 - 1.35)
    if 'badge' in S:                                             # the sign: on the left breast, on both sleeves, small on the back
        y = top + 2.5; sign(s, torso, (cw / 2 - 1.5, y, s.z(cw / 2 - 1.5, y)), kind, 1.7, m, g, dark)
        for arm, sx in ((h.arm_r, -1), (h.arm_l, 1)): yy = top + 3.4; sign(s, arm, (s.side(arm.name, yy, sx), yy, 0.0), kind, 1.7, m, g, dark, plane='x', back=sx)
        y = top + 3.0; sign(s, torso, (0, y, s.z(0, y, back=True)), kind, 2.4, m, g, dark, back=True)
    if 'quills' in S:                                            # a breast pocket with what is carried in it
        y = top + 3.4; x = bx_; z = s.z(x, y); s.c(torso, (x, y, z - 0.12), (1.9, 1.7, 0.26), c2); s.c(torso, (x, y - 0.7, z - 0.2), (2.0, 0.34, 0.3), sh(c2, 0.8)); s.c(torso, (x, y - 0.6, z - 0.38), (0.3, 0.3, 0.12), m)
        for i, (col, hh) in enumerate((('#e8e4d8', 1.2), (m, 0.9), (g, 1.4))): s.c(torso, (x - 0.55 + i * 0.52, y - 0.85 - hh / 2, z - 0.1), (0.26, hh, 0.24), col); s.c(torso, (x - 0.55 + i * 0.52, y - 0.95 - hh, z - 0.1), (0.3, 0.2, 0.28), sh(col, 0.7))
    if 'cords' in S:                                             # plaited cord from the shoulder to the breast, twice, a bead at its end
        for q, (dx, dy) in enumerate(((3.0, 3.0), (2.2, 4.4))):
            A, B_ = np.array([-(cw / 2 - 0.5), top + 0.6]), np.array([-(cw / 2 - 0.5) + dx, top + 0.7])
            for i in range(9): t = i / 8; x, y = A + (B_ - A) * t; y += dy * 4 * t * (1 - t) * 0.62; s.c(torso, (x, y, s.z(x, y) - 0.12 - 0.1 * q), (0.44, 0.3, 0.22), m if i % 2 else hi, (0, 0, 0.7 if i % 2 else -0.7))
        x, y = B_; [s.c(torso, (x, y + 0.5 + i * 0.42, s.z(x, y + 0.6) - 0.16), (0.34 - 0.05 * i, 0.4, 0.3), (m, g, c2)[i]) for i in range(3)]
    if 'pearls' in S:                                            # a string of small beads about the neck, a larger one hanging
        for i in range(11): a = -1.15 + 2.3 * i / 10; x, y = math.sin(a) * cw * 0.33, top + 0.5 + 1.9 * math.cos(a); s.c(torso, (x, y, s.z(x, y) - 0.14), (0.36, 0.36, 0.26), '#f6f2ec' if i % 3 else g, (0, 0, 0.785))
        y = top + 3.0; s.c(torso, (0, y, s.z(0, y) - 0.2), (0.6, 0.8, 0.36), g, (0, 0, 0.785)); s.c(torso, (0, y - 0.55, s.z(0, y) - 0.2), (0.3, 0.3, 0.3), m)
    if 'ribbons' in S:                                           # small bows: at the throat's side, at the hip, on one sleeve
        for bone, x, y, zz, k in ((torso, cw / 2 - 1.0, top + 0.9, None, 0.8), (hips, -(cw / 2 - 0.7), pel + 0.9, None, 1.0)):
            z = s.z(x, y) - 0.2; [s.c(bone, (x + e * 0.62 * k, y, z), (0.95 * k, 0.72 * k, 0.24), c2, (0, 0, e * 0.3)) for e in (-1, 1)]; [s.c(bone, (x + e * 0.3 * k, y + 0.85 * k, z + 0.04), (0.36 * k, 1.1 * k, 0.18), sh(c2, 0.88), (0, 0, e * -0.22)) for e in (-1, 1)]; s.c(bone, (x, y, z - 0.12), (0.4 * k, 0.44 * k, 0.24), m)
    if 'rivets' in S:
        for e in (-1, 1):
            for i in range(4): x, y = e * (cw / 2 - 0.6), top + 1.2 + i * 1.6; s.c(torso, (x, y, s.z(x, y) - 0.08), (0.36, 0.36, 0.2), m, (0, 0, 0.785))
            for i in range(3): x = e * (0.7 + i * 0.9); s.c(torso, (x, top + 0.7, s.z(x, top + 0.7) - 0.08), (0.3, 0.3, 0.2), hi)
    if 'straps' in S:                                            # a narrow strap over the shoulder, buckle and holes
        n = 8
        for i in range(n): t = (i + 0.5) / n; x, y = cw / 2 - 0.9 - (cw - 1.9) * t, top + 0.4 + (waist - top - 0.4) * t; s.c(torso, (x, y, s.z(x, y) - 0.08), (0.62, 1.25, 0.16), c2 if i % 2 else sh(c2, 0.9), (0, 0, math.atan2(cw - 1.9, waist - top - 0.4)))
        x, y = 0.45, top + (waist - top) * 0.42; z = s.z(x, y); [s.c(torso, (x + dx, y + dy, z - 0.24), sz, m) for dx, dy, sz in ((-0.5, 0, (0.2, 1.2, 0.18)), (0.5, 0, (0.2, 1.2, 0.18)), (0, -0.5, (1.2, 0.2, 0.18)), (0, 0.5, (1.2, 0.2, 0.18)))]; s.c(torso, (x, y, z - 0.26), (0.7, 0.14, 0.14), hi, (0, 0, 0.7)); [s.c(torso, (x + 0.9 + k * 0.6, y - 0.9 - k * 0.6, s.z(x + 0.9, y - 0.9) - 0.18), (0.16, 0.16, 0.08), dark) for k in range(2)]
    if 'lace' in S and not long_hair:                            # laced up the back
        for i in range(4): y = top + 5.4 + i * 1.0; z = s.z(0, y, back=True); [s.c(torso, (0, y, z + 0.06 + 0.02 * (e > 0)), (1.5, 0.17, 0.12), c2, (0, 0, e * 0.6)) for e in (-1, 1)]; [s.c(torso, (e * 0.72, y - 0.5, z + 0.08), (0.26, 0.26, 0.14), m) for e in (-1, 1)]
    elif 'lace' in S:
        for i in range(3): y = top + 4.6 + i * 0.95; z = s.z(0, y); [s.c(torso, (0, y, z - 0.06 - 0.02 * (e > 0)), (1.3, 0.15, 0.12), c2, (0, 0, e * 0.6)) for e in (-1, 1)]
    # ------------------------------------------------------------------ the belt
    y = pel + 0.5; a, bz = h.ring_at(y, 0.45)
    if 'pouches' in S:
        for e, k in ((1, 1.0), (-1, 0.78)):
            x = e * (a - 0.9); yy = y + 1.3; z = min(s.z(x, y + 0.4), -bz); s.c(hips, (x, yy, z - 0.5), (1.9 * k, 1.7 * k, 0.95), c2); s.c(hips, (x, yy - 0.45 * k, z - 0.6), (2.05 * k, 0.8 * k, 1.0), sh(c2, 0.82)); s.c(hips, (x, yy - 0.05, z - 1.14), (0.36, 0.42, 0.16), m); [s.c(hips, (x + q * 0.6 * k, yy - 1.05 * k, z - 0.3), (0.26, 0.6, 0.3), sh(c2, 0.7)) for q in (-1, 1)]; [s.c(hips, (x + q * 0.8 * k, yy + 0.55 * k, z - 1.0), (0.12, 0.3, 0.08), hi) for q in (-1, 0, 1)]
    if not S & {'plaincord'}:                                    # a swag of fine links, a charm of the sign at its middle
        for q in range(2):
            for i in range(9): t = i / 8; x = -1.9 + 3.8 * t; yy = y + 0.9 + (1.5 + q * 0.9) * 4 * t * (1 - t) * 0.62; s.c(hips, (x, yy, min(-bz - 0.35, s.z(x, min(yy, y + 0.9))) - 0.1 - q * 0.08), (0.34, 0.24, 0.2), m if i % 2 else hi, (0, 0, (t - 0.5) * -1.6))
        sign(s, hips, (0, y + 2.9, min(-bz - 0.4, s.z(0, y + 0.9)) - 0.2), kind, 1.3, m, g, dark)
    # ------------------------------------------------------------------ sleeves and hands
    for fore, arm, sx in ((h.fore_r, h.arm_r, -1), (h.fore_l, h.arm_l, 1)):
        x0 = fore.pivot[0]; wy = h.wrist_y
        if S & {'buttons', 'frogs', 'straps', 'quills'}:
            for i in range(3): yy = wy - 0.7 - i * 0.75; xx = s.side(fore.name, yy, sx); s.c(fore, (xx + sx * 0.08, yy, -0.2), (0.2, 0.36, 0.36), m, (0.785, 0, 0)); s.c(fore, (xx + sx * 0.04, yy, 0.55), (0.12, 0.14, 0.9), c2)
        if 'bangles' in S:
            for i, col in enumerate((m, g, hi)): yy = wy - 1.7 - i * 0.62; hw, hd = abs(s.side(fore.name, yy, sx) - x0) + 0.1, abs(s.fz(fore.name, x0, yy)) + 0.1; s.c(fore, (x0, yy, 0), (2 * hw, 0.24, 2 * hd), col); i == 1 and s.c(fore, (x0, yy + 0.45, -hd - 0.1), (0.4, 0.6, 0.26), hi)
        if 'stitches' in S:
            for i in range(4): yy = wy - 0.5; xx = x0 - aw / 2 + 0.5 + i * (aw - 1.0) / 3; s.c(fore, (xx, yy, s.fz(fore.name, xx, yy) - 0.03), (0.34, 0.12, 0.08), g if kind != 'stitch' else m)
            for i in range(4): yy = top + 1.2 + i * 1.0; s.c(arm, (arm.pivot[0], yy, s.fz(arm.name, arm.pivot[0], yy) - 0.03), (0.12, 0.42, 0.08), g if kind != 'stitch' else m)
    if 'patches' in S:                                           # mended with other cloth, sewn round
        for bone, x, yy, k, col in ((h.arm_l, h.arm_l.pivot[0] - 0.2, h.elbow_y - 1.4, 1.5, c2), (h.shin_r, h.shin_r.pivot[0] + 0.1, h.knee_y + 1.4, 1.6, sh(c2, 1.12))):
            z = s.fz(bone.name, x, yy, 3.0); s.c(bone, (x, yy, z - 0.05), (k, k * 0.9, 0.12), col, (0, 0, 0.12)); [s.c(bone, (x + dx * k / 2, yy + dy * k / 2, z - 0.1), (0.3, 0.1, 0.08) if dy else (0.1, 0.3, 0.08), hi, (0, 0, 0.12)) for dx, dy in ((-0.5, -0.9), (0.5, -0.9), (-0.5, 0.9), (0.5, 0.9), (-1, 0), (1, 0))]
    # ------------------------------------------------------------------ the hem: on each panel of skirt, robe or coat
    for i, (bone, px, y0, z, w_, L, nm) in enumerate(getattr(h, 'panels', ())):
        yb = y0 + L; fr = z - 0.03
        if 'stitches' in S or kind == 'stitch':
            for q in range(3): s.c(bone, (px + (q - 1) * w_ * 0.27, yb - 1.9, fr - 0.03), (0.44, 0.12, 0.08), g if kind != 'stitch' else m)
        if 'beads' in S and i % 2 == 0:
            for e in (-1, 1): [s.c(bone, (px + e * w_ * 0.36, yb - 0.5 + q * 0.52, fr + 0.1), (0.4 - 0.06 * q, 0.44, 0.34), (m, g, hi)[q], (0, 0, 0.785 if q == 1 else 0)) for q in range(3)]
        if 'badge' in S and i % 2 == 1 and L > 6: sign(s, bone, (px, yb - L * 0.42, fr), kind, 1.15, m, g, dark, d=0.12)
        if 'ribbons' in S and i % 3 == 0 and L > 5: [s.c(bone, (px + e * 0.4, y0 + 1.6, fr - 0.1), (0.62, 0.46, 0.18), c2, (0, 0, e * 0.35)) for e in (-1, 1)]; s.c(bone, (px, y0 + 1.6, fr - 0.18), (0.26, 0.3, 0.18), m)
    # ------------------------------------------------------------------ boots
    if not S & {'plaincord'} and r.key not in ('miyohime', 'forbidden_arcana', 'nun'):
        for shin, sx in ((h.shin_r, -1), (h.shin_l, 1)):
            for i in range(3): yy = h.ankle_y - 0.9 - i * 0.95; xx = s.side(shin.name, yy, sx, 1.4); s.c(shin, (xx + sx * 0.07, yy, -0.1), (0.18, 0.34, 0.34), m, (0.785, 0, 0))
            yy = h.ankle_y - 2.5; xx = shin.pivot[0]; z = s.fz(shin.name, xx, yy, 3.0); s.c(shin, (xx, yy, z - 0.1), (0.5, 0.5, 0.2), g, (0, 0, 0.785)); [s.c(shin, (xx + e * 0.62, yy, z - 0.06), (0.62, 0.18, 0.14), m) for e in (-1, 1)]
    return r
