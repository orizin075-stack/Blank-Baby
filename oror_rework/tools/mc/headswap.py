"""059g: the characters' heads (face and hair) redone the way the user's references draw theirs (Touhou Little Maid,
Grimoire of Gaia, the mob-girl skins); the user: "全部作り直し" (the head), "顔以外の造形は前のままで良かった" (the rest).

prepare(rig) after a recipe has built its figure and before the bake:
  * the old hair goes: the 3D hair shell, its strands hanging in front of the cheeks, the locks, the chains of back
    hair, the tufts, the blinking lids (horns, halos, crowns, ears and everything else on the head stay);
  * the head cube is repainted: the 8 x 8 face of the references (drawn on an 8 x 8 grid, doubled to the head's two
    texels a pixel): flat skin, eyes two pixels wide and two or three tall in strong colour with a white highlight,
    no nose, no mouth; the hair's colour on the top, the sides and the back;
  * a hair layer half a pixel out over the head, fitted to it: clean bangs over the brow (a light band, a few points),
    locks down both sides of the face, the crown, the sides, the back;
  * long hair a sheet down the back to the waist, and for the long-haired a lock down each side to the shoulder.
"""
import numpy as np
import bb
from paint import M
from colors import hexc, mix, shade, lum

HAIR_BONES = ('hair', 'lock', 'blink', 'tuft')
HAIR_SURFS = ('hair', 'hair_back_base', 'tuft', 'back_hair', 'side_hair', 'lock', 'lids', 'fringe', 'bangs_strand')


def C(h):
    return np.asarray(hexc(h) if isinstance(h, str) else h, np.float32)


def up2(a):
    """An 8 x 8 drawing doubled to 16 x 16 (two texels a pixel)."""
    return np.repeat(np.repeat(a, 2, 0), 2, 1)


def fit(a, W, H):
    yi = np.minimum((np.arange(H) * a.shape[0] / H).astype(int), a.shape[0] - 1)
    xi = np.minimum((np.arange(W) * a.shape[1] / W).astype(int), a.shape[1] - 1)
    return a[yi][:, xi]


# bangs: rows of hair down each column of the 8 x 8 face (2 = rows 0-1, 3 = a point to row 2)
BANGS = {
    # (059g, the user: "髪ももっと多く使っていい") deep bangs to row 3 with uneven points, as the skins the user sent
    'bangs': [4, 4, 3, 4, 4, 3, 4, 4], 'blunt': [4, 4, 4, 4, 4, 4, 4, 4], 'parted': [4, 4, 3, 2, 2, 3, 4, 4],
    'swept': [4, 4, 4, 4, 3, 3, 2, 3], 'messy': [4, 3, 4, 2, 4, 3, 4, 3], 'short': [3, 3, 2, 3, 3, 2, 3, 3],
    'slick': [2, 2, 2, 2, 2, 2, 2, 2], 'open': [3, 3, 2, 1, 1, 2, 3, 3], 'none': [2, 1, 1, 1, 1, 1, 1, 2],
}
EYE_SHAPE = {'normal': 'round', 'big': 'big', 'calm': 'calm', 'sharp': 'sharp', 'fierce': 'sharp', 'sad': 'calm', 'slit': 'slit',
             'closed': 'closed', 'lowered': 'calm', 'void': 'void'}


# (r94, the user: "目とか全体のデザインを全部一から作り直して") the eyes as the user's reference mobs draw them, to choose from:
# 'tlm' (Touhou Little Maid: two by two, all iris, a light glint), 'ender' (the Ender Dragon Girl: lit eyes, a dark wing at
# the outer corner), 'tall' (three tall: dark top, glint, light below)
EYE_STYLE = None
DRAGON_GODS = {'hakyoku', 'huang_linghua', 'ouroboros'}


def face8(spec, skin, hair, build):
    """The 8 x 8 face (rgb, glow) as the references draw it."""
    man = build in ('man', 'large', 'player_m')
    f = np.tile(C(skin), (8, 8, 1))
    g = np.zeros((8, 8, 4), np.float32)
    if spec.get('veil'):
        vc = C(spec['veil'])
        f[3:] = vc
        ey = C(spec.get('veil_eyes', '#ffcf6a'))
        for x in (2, 5):
            f[4, x] = ey
            g[4, x, :3], g[4, x, 3] = ey, 255
        return f, g
    shape = EYE_SHAPE.get(spec.get('style', 'normal'), 'round')
    iris, iris_r = spec.get('iris', '#5a3a2a'), spec.get('heterochromia') or spec.get('iris', '#5a3a2a')
    # (059g) the eye as the user's references draw it (Touhou Little Maid, the Minecraft skins): two pixels wide and two
    # tall, the outer column all white, the inner column the iris, darker above and lighter below; a pale pink cheek
    # under the white; the eyes right under the bangs (rows 3-4); men one row tall, white and iris, under a brow
    white = C('#f6f6f8')
    y0 = 4
    for side, ic in ((0, iris), (1, iris_r)):
        o, i = (1, 2) if side == 0 else (6, 5)
        dark = C(mix(shade(ic, 0.62), '#140a1a', 0.2))
        mid = C(ic)
        lash = C(mix(shade(hair, 0.35), '#120a14', 0.6))
        if man:
            cells = {(y0, o): white, (y0, i): mid}
            if shape == 'closed':
                cells = {(y0, o): lash, (y0, i): lash}
        elif shape == 'closed':
            cells = {(y0 + 1, o): lash, (y0 + 1, i): lash}
        elif shape == 'calm':                                   # half-lidded: the lid over the top row
            cells = {(y0, o): lash, (y0, i): lash, (y0 + 1, o): white, (y0 + 1, i): mid}
        elif shape == 'void':                                   # dark eyes with a lit pupil
            cells = {(y0, o): dark, (y0, i): dark, (y0 + 1, o): dark, (y0 + 1, i): C(mix(ic, '#ffffff', 0.3))}
        elif shape == 'big':                                    # three tall: white over the whole outer column
            cells = {(y0, o): white, (y0, i): dark, (y0 + 1, o): white, (y0 + 1, i): mid,
                     (y0 + 2, o): white, (y0 + 2, i): C(mix(ic, '#ffffff', 0.25))}
        else:                                                   # round, sharp, slit
            cells = {(y0, o): white, (y0, i): dark, (y0 + 1, o): white, (y0 + 1, i): mid}
            if shape == 'sharp':
                cells[(y0 - 1, 0 if side == 0 else 7)] = lash
        if EYE_STYLE and not man and shape not in ('closed', 'void', 'calm'):
            light = C(mix(ic, '#ffffff', 0.3))
            glint = C(mix(ic, '#ffffff', 0.75))
            if EYE_STYLE == 'tlm':
                cells = {(y0, o): glint, (y0, i): dark, (y0 + 1, o): light, (y0 + 1, i): mid}
            elif EYE_STYLE == 'ender':
                cells = {(y0, o): C(mix(ic, '#ffffff', 0.15)), (y0, i): mid, (y0 + 1, o): light, (y0 + 1, i): C(mix(ic, '#ffffff', 0.15)),
                         (y0, 0 if side == 0 else 7): lash}
            elif EYE_STYLE == 'tall':
                cells = {(y0, o): dark, (y0, i): dark, (y0 + 1, o): glint, (y0 + 1, i): mid, (y0 + 2, o): light, (y0 + 2, i): light}
        for (y, x), col in cells.items():
            f[y, x] = col
            if (spec.get('glow_eyes') or EYE_STYLE == 'ender') and x in (o, i) and not np.allclose(col, lash) and not np.allclose(col, white):
                g[y, x, :3], g[y, x, 3] = col, 255
        # (r94, the user: "ほっぺはいらない") no pink cheek
    if man:
        bc = C(mix(shade(hair, 0.55), '#1a1010', 0.3))
        f[3, 1:3] = f[3, 5:7] = bc                               # men's brows, right over the eyes
        if shape == 'sharp':
            f[2, 1] = f[2, 6] = bc
    marks = spec.get('marks')
    # (a marks colour alone draws nothing on the face: two glowing squares on the cheeks read as heavy blush, which the
    # references do not have; those characters keep their marks on the clothes and arms)
    if marks and isinstance(marks, (list, tuple)):
        mc = C(spec.get('iris2') or iris)
        f[2, 3:5] = mc
        g[2, 3:5, :3], g[2, 3:5, 3] = mc, 255
    if spec.get('glasses'):
        gl = C(spec['glasses'])
        f[3, 0:4] = f[3, 4:8] = gl
        f[6, 1:3] = f[6, 5:7] = gl
    if spec.get('monocle'):
        mc = C(spec['monocle'])
        f[3, 4:8] = mc                                           # a ring round the right eye, its chain down
        f[5, 4:8] = mc
        f[4, 4] = f[4, 7] = mc
    if spec.get('scar'):
        f[3, 2] = f[4, 1] = f[5, 1] = C(mix(skin, '#8a2a2a', 0.45))
    return f, g


def head_fn(spec, skin, hair, build):
    face, fglow = face8(spec, skin, hair, build)

    def fn(face_name, W, H, s):
        if face_name == 'front':
            c = np.zeros((8, 8, 4), np.float32)
            c[..., :3], c[..., 3] = face, 255
            s.info['_glow8'] = fglow
            return fit(c, W, H)
        c = np.zeros((H, W, 4), np.float32)
        c[..., :3] = C(hair) if face_name != 'bottom' else C(skin)
        c[..., 3] = 255
        k = {'top': 1.06, 'left': 0.94, 'right': 0.94, 'back': 0.92, 'bottom': 0.8}.get(face_name, 1.0)
        c[..., :3] *= k
        return c
    return fn


def head_glow(face_name, W, H, s):
    if face_name == 'front' and '_glow8' in s.info:
        return fit(s.info['_glow8'], W, H)
    return np.zeros((H, W, 4), np.float32)


def hair_shades(hair):
    """(r94, the user: the white hair read as a block of snow) base, highlight, shadow and deep shadow; pale hair is
    shaded toward a cool blue-grey, as the reference skins shade white hair, dark hair toward black."""
    from colors import lum
    if lum(hair) > 0.72:
        lo, deep = mix(hair, '#6f7598', 0.3), mix(hair, '#5a6088', 0.5)
    else:
        lo, deep = shade(hair, 0.74), shade(hair, 0.55)
    # dark hair: a soft cool sheen, not grey stripes (the black hair read as a cage from behind)
    hi = mix(hair, '#8890b8', 0.16) if lum(hair) < 0.3 else mix(hair, '#ffffff', 0.3)
    return C(hair), C(hi), C(lo), C(deep)


def tones(hair, n, seed):
    """Hair in strands: each column its own tone in long vertical runs, a deep line between some (deterministic)."""
    base, hi, lo, deep = hair_shades(hair)
    out = np.zeros((n, n, 3), np.float32)
    for x in range(n):
        col = (x * 37 + seed * 11) % 7
        tone = [base, base, lo, base, hi, lo, base][col]
        for y in range(n):
            out[y, x] = tone
            if (x * 5 + seed) % 3 == 0 and y >= n // 2:
                out[y, x] = lo if tone is not lo else deep
    return out


def hair_layer_fn(hair, bangs, long_hair, ears):
    hi = C(mix(hair, '#ffffff', 0.24))
    rows = BANGS.get(bangs, BANGS['bangs'])
    seeds = {'front': 1, 'top': 2, 'left': 3, 'right': 4, 'back': 5, 'bottom': 6}

    def fn(face_name, W, H, s):
        c = np.zeros((8, 8, 4), np.float32)
        c[..., :3] = tones(hair, 8, seeds.get(face_name, 0))
        if face_name == 'front':
            for x in range(8):
                c[:rows[x], x, 3] = 255
            side = 7 if long_hair else 6
            c[:side, 0, 3] = c[:side, 7, 3] = 255                # the hair down both cheeks
            c[:max(rows[1], 5), 1, 3] = 255                      # and over their outer edge
            c[:max(rows[6], 5), 6, 3] = 255
            c[0, :, :3] = hi
        elif face_name == 'top':
            c[..., 3] = 255
            c[2, :, :3] = hi
        elif face_name == 'bottom':
            pass
        else:
            c[..., 3] = 255
            c[1, :, :3] = hi
            if not long_hair:
                c[7:, :, 3] = 0
            if ears and face_name in ('left', 'right'):
                c[3:6, 3:5, 3] = 0
        return fit(c, W, H)
    return fn


def back_hair_fn(hair, length):
    base, hi, lo, deep = hair_shades(hair)

    def fn(face_name, W, H, s):
        c = np.zeros((H, W, 4), np.float32)
        c[..., :3], c[..., 3] = base, 255
        if face_name in ('front', 'back', 'left', 'right'):
            for x in range(W):
                t = (x * 37 + W) % 6
                c[:, x, :3] = [base, lo, base, hi, base, lo][t]
                if t in (1, 5):
                    c[H // 2:, x, :3] = deep                  # the strands darken toward their ends
                cut = (0, 2, 4, 1, 3, 2)[x % 6] if H > 8 else 0
                if cut:
                    c[H - cut:, x, 3] = 0                     # the ends ragged
            c[1:2, :, :3] = hi
        return c
    return fn


def P(fn, glow=None):
    return M('pix', '#ffffff', fn=fn, glow=glow)


def scale_head(r, k):
    """(r94, the user: "顔が大きすぎ") the head and all it carries (hair, horns, ornaments) made smaller about the neck,
    as a model part's scale would: the 8 x 8 face keeps its pixels, finer."""
    head = r.by_name.get('head')
    if head is None or k == 1.0:
        return
    hp = np.array(head.pivot, float)
    sub = set()
    for b in r.bones:
        x = b
        while x is not None:
            if x is head:
                sub.add(b.name)
                break
            x = x.parent
    for b in r.bones:
        if b.name in sub and b is not head:
            b.pivot = tuple(hp + k * (np.array(b.pivot, float) - hp))
    for sf in r.sculpt.surfs:
        if sf.bone.name in sub:
            sf.V = hp + k * (np.asarray(sf.V, float) - hp)


def prepare(r):
    """Swap the head (see the module's notes). A rig without an 8 x 8 x 8 head cube painted 'head' is left alone."""
    import bbpaint as BP
    if 'pix' not in BP.PAINTERS:
        BP.PAINTERS['pix'] = _m_pix
    head = r.by_name.get('head')
    if head is None or getattr(r, 'sculpt', None) is None:
        return False
    hs = [s for s in r.sculpt.surfs if s.bone is head and s.name == 'head']
    if not hs or (hs[0].mat or {}).get('type') != 'head':
        return False
    mat = hs[0].mat
    spec, skin, hair, build, bangs = mat.get('face', {}), mat['color'], mat.get('hair', '#3a2a24'), mat.get('build', 'woman'), mat.get('bangs', 'bangs')
    # (r94, the user: "目のデザインは今の炬珀で統一 ドラゴン系は別") every god's eyes as Kokuhaku's: two by two, white outer
    # column and the iris, lit; the dragon gods' as the Ender Dragon Girl's
    global EYE_STYLE
    spec = dict(spec)
    if not spec.get('veil') and spec.get('style') != 'void':
        spec['style'] = 'normal'
        spec['glow_eyes'] = True
    EYE_STYLE = 'ender' if r.key in DRAGON_GODS else None
    V = np.concatenate([np.asarray(s.V) for s in hs])
    lo, hi = V.min(0), V.max(0)
    size = hi - lo
    long_hair = any(b.name.startswith('hair_back') for b in r.bones)
    # (r94) how far down the recipe's long hair reached (its old strands), for the sheet that replaces them
    back_end = None
    for s in r.sculpt.surfs:
        if s.name == 'back_hair' and len(s.V):
            y = float(np.asarray(s.V)[:, 1].max())
            back_end = y if back_end is None else max(back_end, y)
    side_locks = any(b.name.startswith(('hair_side', 'lock')) for b in r.bones) and not getattr(r, 'no_side_locks', True)   # (r94, the user: "顔の横の髪はいらない") none, as on Kokuhaku
    ears = any('ear' in s.name for s in r.sculpt.surfs if s.bone is head)
    # the old hair out
    gone = set()
    for b in r.bones:
        x = b
        while x is not None and x is not head:
            if x.name.startswith(HAIR_BONES):
                gone.add(b.name)
                break
            x = x.parent
    r.sculpt.surfs = [s for s in r.sculpt.surfs if s.bone.name not in gone and not (s.bone is head and s.name in HAIR_SURFS)]
    r.bones = [b for b in r.bones if b.name not in gone]
    r.by_name = {b.name: b for b in r.bones}
    # the head repainted, the fitted hair layer, long hair and side locks
    for s in hs:
        s.mat = P(head_fn(spec, skin, hair, build), head_glow)
        s.info['ao'] = False
    # (r94, the user: "顔" and the design sheets: the hair a big soft mass round the head, long hair falling wide and full
    # to the hips or the ankles, locks down the front over the shoulders) the hair layer a pixel out, not half
    bb.cube(head, tuple(lo), tuple(size), P(hair_layer_fn(hair, bangs, long_hair, ears)), name='hair_layer', inflate=0.5,
            info={'ao': False})
    # (r94, the user: "頭・髪の形" - the head read as a box) the hair given a shape of its own: tufts breaking the flat crown,
    # strands of the bangs standing off the forehead, and the long hair in tapering strands with uneven ends, not a slab
    hatted = any(('hat' in b.name or 'hood' in b.name) for b in r.bones)
    if not hatted:
        for k, (x, w, d, rz, rx) in enumerate(((-2.2, 2.4, 3.6, -0.18, 0.1), (0.6, 2.2, 3.0, 0.12, -0.08), (2.6, 1.8, 2.6, 0.26, 0.15))):
            y0 = lo[1] - 0.9 + 0.15 * k
            zc = lo[2] + 1.6 + 1.6 * k
            bb.cube(head, (x - w / 2, y0, zc - d / 2), (w, 1.1, d), P(back_hair_fn(hair, 1.1)), rot=(rx, 0, rz), pivot=(x, y0 + 1.1, zc),
                    name='hair_tuft', info={'ao': False})
    fz = lo[2] - 0.75
    for x, ln, w in ((-0.35, 4.6, 1.3), (-2.4, 3.3, 1.2), (2.2, 3.5, 1.3)):
        bb.cube(head, (x - w / 2, lo[1] + 0.6, fz), (w, ln, 0.55), P(back_hair_fn(hair, ln)), rot=(-0.12, 0, 0),
                pivot=(x, lo[1] + 0.6, fz), name='hair_bang', info={'ao': False})
    if long_hair:
        L = size[1] * 1.6
        if back_end is not None:
            L = max(L, back_end - (hi[1] - 1.0) + 1.0)
        # (r94, the sheets: the hair a full mass falling past the shoulders on both sides and down the back) seven strands,
        # the outer ones from the sides of the head behind the ears, fanned past the shoulders
        n = 7
        W = size[0] + 4.0
        w = W / n + 0.45
        for k in range(n):
            c = (k + 0.5) / n - 0.5                           # -0.43 .. 0.43 across
            x = c * W
            side = abs(c) > 0.3
            ln = L * (0.92 - 0.1 * abs(c) + (0.06 if k % 2 else 0.0))
            th = 1.7 if not side else 1.5
            y0 = hi[1] - (3.0 if not side else 5.5)
            z0 = hi[2] + 0.35 + 0.15 * (k % 2) if not side else (lo[2] + hi[2]) / 2 + 0.6
            bb.cube(head, (x - w / 2, y0, z0), (w, ln, th), P(back_hair_fn(hair, ln)),
                    rot=(0.08 if not side else 0.04, 0, c * 0.3), pivot=(x, y0, z0), name='hair_sheet', info={'ao': False})
    if side_locks:
        for sx in (-1, 1):
            x0 = lo[0] - 1.6 if sx < 0 else hi[0] + 0.1
            ln = size[1] * (1.3 if long_hair else 0.75)
            bb.cube(head, (x0, hi[1] - 3.0, lo[2] + 0.4), (1.5, ln, 2.6), P(back_hair_fn(hair, ln)),
                    name='hair_lock', info={'ao': False})
    # (r94) the head a little smaller than the player's, a child's less so
    hk = getattr(r, 'head_scale', None)
    if hk is None:
        # (r94, the user: 0.85 for the gods; a child's a little larger)
        hk = 0.92 if build in ('child', 'kid') else 0.85 if build in ('woman', 'man', 'youth', 'large', 'maiden', 'goddess', 'lord', 'youth2') else 1.0
    scale_head(r, float(hk))
    # (r94, "サイズとかもふさわしいのに") the body, to the top of the hair, is what fills the character's height: a crown,
    # horns or a hat stand above it instead of shrinking the body to make room
    if getattr(r, 'height', None) is None:
        hv = np.concatenate([np.asarray(s.V, float) for s in r.sculpt.surfs if s.bone is head and s.name == 'head'])
        r.height = round(24.0 - (float(hv[:, 1].min()) - 0.5 * float(hk)), 3)
    return True


def _m_pix(mat, f, s, ctx):
    out = np.asarray(mat['fn'](f.face, f.W, f.H, s), np.float32)
    if out.shape[-1] == 3:
        return out, None, None
    g = mat.get('glow')
    return out[..., :3], out[..., 3] / 255.0, (np.asarray(g(f.face, f.W, f.H, s), np.float32) if g else None)
