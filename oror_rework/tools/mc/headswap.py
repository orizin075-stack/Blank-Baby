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
import math
import os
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
TIP = None
EYE_BROWS = False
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
    bare = spec.get('_bare')
    for side, ic in (() if bare else ((0, iris), (1, iris_r))):
        o, i = (1, 2) if side == 0 else (6, 5)
        dark = C(mix(shade(ic, 0.62), '#140a1a', 0.2))
        mid = C(ic)
        if SOFT and lum(ic) > 0.42:
            q = 0.86 - max(0.0, lum(ic) - 0.55) * 0.9          # a very pale iris deeper still
            mid, dark = C(shade(ic, q)), C(mix(shade(ic, q * 0.56), '#1a0f1e', 0.25))
        lash = C(mix(shade(hair, 0.35), '#120a14', 0.6))
        if shape == 'closed':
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
        if EYE_STYLE and shape not in ('closed', 'void', 'calm'):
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
    if man and not bare and EYE_BROWS:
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
    if bare:
        return f, g
    if spec.get('glasses'):
        gl = C(spec['glasses'])
        f[3, 0:4] = f[3, 4:8] = gl
        f[6, 1:3] = f[6, 5:7] = gl
    # (r113) a monocle is a thing worn (Ferdinand's own, Kinsei's): not painted over the eye as well
    if spec.get('scar'):
        f[3, 2] = f[4, 1] = f[5, 1] = C(mix(skin, '#8a2a2a', 0.45))
    return f, g


TALL = False        # (r113, the user, of the tall lashed eyes: "目が怖いっす 炬珀とかのデータ確認して") off: Kokuhaku's own, two by two


def face16(spec, skin, hair, build):
    """(r113, the user: "目は縦で") the face on the head's sixteen texels. The eye stands: three wide and six tall, a dark lash over it,
    the white a narrow outer column, the iris dark above and lit below, as Kokuhaku's was, drawn upright; Touhou Little Maid's
    own faces are built so. No nose, no mouth, no blush (the user). A veil and the closed eyes are drawn as before."""
    f8, g8 = face8(dict(spec, _bare=True), skin, hair, build)
    f, g = up2(f8), up2(g8)
    if spec.get('veil'):
        return f, g
    man = build in ('man', 'large', 'player_m')
    shape = EYE_SHAPE.get(spec.get('style', 'normal'), 'round')
    dragon = EYE_STYLE == 'ender'
    iris, iris_r = spec.get('iris', '#5a3a2a'), spec.get('heterochromia') or spec.get('iris', '#5a3a2a')
    white = C('#f4f4f8')
    lash = C(mix(shade(hair, 0.3), '#120a14', 0.65))
    lid = C(mix(skin, shade(skin, 0.72), 0.7))
    top = 9 if man else 8
    for side, ic in ((0, iris), (1, iris_r)):
        X = (lambda x: x) if side == 0 else (lambda x: 15 - x)
        q = 1.0 if lum(ic) < 0.5 else 1.0 - (lum(ic) - 0.5) * 0.7
        deep, mid, lit = C(mix(shade(ic, q * 0.42), '#140a1a', 0.3)), C(shade(ic, q * 0.8)), C(mix(shade(ic, q * 0.98), '#ffffff', 0.12))
        if shape == 'closed':
            for x in (2, 3, 4): f[12, X(x)] = lash
            f[11, X(1)] = lash
            continue
        y0 = top + (2 if shape == 'calm' else 0)
        rows = range(y0, 13 if man else 14)
        n = len(rows)
        for k, y in enumerate(rows):
            t = k / (n - 1)
            c = deep if t < 0.3 else mid if t < 0.72 else lit
            for x in (3, 4):
                f[y, X(x)] = c
                if shape != 'void' and not np.allclose(c, deep) and lum(ic) > 0.3:      # a dark eye is not a lamp
                    g[y, X(x), :3], g[y, X(x), 3] = c, 255
            if dragon:                                         # the dragon gods': lit through, a slit down the middle
                f[y, X(2)] = lit if t > 0.3 else mid
                g[y, X(2), :3], g[y, X(2), 3] = f[y, X(2)], 255
                if 0 < k < n - 1: f[y, X(3)] = deep; g[y, X(3), 3] = 0
            elif 0 < k < n - 1:
                f[y, X(2)] = white if t > 0.25 else white * 0.82
        f[y0 + 1, X(3)] = C(mix(ic, '#ffffff', 0.8))           # the light in it
        g[y0 + 1, X(3), :3], g[y0 + 1, X(3), 3] = f[y0 + 1, X(3)], 255
        for x in ((2, 3, 4) if man else (1, 2, 3, 4)): f[y0 - 1, X(x)] = lash
        if not man: f[y0, X(1)] = lash
        if man:                                                # a brow
            br = C(mix(shade(hair, 0.55), '#1a1010', 0.3))
            for x in (1, 2, 3, 4): f[y0 - 3 + (1 if shape == 'sharp' and x == 4 else 0), X(x)] = br
        f[rows[-1] + 1, X(3)] = lid
    if spec.get('glasses'):
        gl = C(spec['glasses'])
        for a in (1, 9):
            f[7, a:a + 6] = f[14, a:a + 6] = gl; f[7:15, a] = f[7:15, a + 5] = gl
        f[9, 7:9] = gl
    if spec.get('monocle'):
        mc = C(spec['monocle'])
        f[7, 10:15] = f[14, 10:15] = mc; f[7:15, 9] = f[7:15, 15] = mc
    if spec.get('scar'):
        for k in range(6): f[6 + k, 1 + (k % 2)] = C(mix(skin, '#8a2a2a', 0.45))
    return f, g


MEN = ('man', 'large', 'player_m', 'player_l', 'lord', 'youth2')


def face_maid(spec, skin, hair, build):
    """(r113, the user's two pictures, "こういうのとか参考にしてください": Touhou Little Maid's maids and Waifucraft's Rem) copied texel for
    texel: the eyes in the face's lower half; each two high, the white outside and the iris inside, the iris two
    squares one over the other, dark over bright; two pixels of skin between them; plain skin, no lash, no line, no light."""
    f = np.tile(C(skin), (8, 8, 1)); g = np.zeros((8, 8, 4), np.float32); y = 4
    iris, iris_r = spec.get('iris', '#5a3a2a'), spec.get('heterochromia') or spec.get('iris', '#5a3a2a'); white = C('#eceaf0' if lum(skin) > 0.45 else '#e2dcd8')
    for x, w, ic in ((2, 1, iris), (5, 6, iris_r)):
        q = 1.0 - max(0.0, lum(ic) - 0.5) * 0.5
        f[y, x], f[y + 1, x] = C(shade(ic, q * 0.55)), C(shade(ic, q)); f[y, w] = f[y + 1, w] = white
        if EYE_STYLE == 'ender':                                  # the dragon gods' are lit
            f[y, x] = C(shade(ic, q * 0.8)); g[y:y + 2, x, :3], g[y:y + 2, x, 3] = f[y:y + 2, x], 200
    if spec.get('scar'): f[y - 1, 2] = f[y + 2 if y < 5 else 7, 1] = C(mix(skin, '#8a2a2a', 0.45))
    if isinstance(spec.get('marks'), (list, tuple)): f[2, 3:5] = C(spec.get('iris2') or iris)
    return f, g


def face_gaia(spec, skin, hair, build):
    """(r113, the user: "目が怖い", "目は縦二個にして", "位置やデザインも工夫して ちょい違う", "もうちょい細かくてもいい") the face measured off the
    user's own sheets, three texels a pixel: a thin lash a little wider than the eye, under it the white outside and the iris inside,
    the iris in two blocks one over the other, dark over bright; the eyes well apart (a third of the face between them), their lower
    edge a little over two pixels above the chin. A sharp one's lash lifts at the end, a calm one's lies lower. No nose, mouth, blush
    or light in the eye."""
    shape = EYE_SHAPE.get(spec.get('style', 'normal'))
    if spec.get('veil') or shape == 'void':
        return face8(spec, skin, hair, build)
    n = 24; dark_skin = lum(skin) < 0.45
    under = C(mix(shade(skin, 0.86), '#f09a6a' if not dark_skin else '#6a3018', 0.2)); warm = C(mix(shade(skin, 0.94), '#ffb27a' if not dark_skin else '#7a3c20', 0.12))
    f = np.tile(C(skin), (n, n, 1)); g = np.zeros((n, n, 4), np.float32)
    f[:9] = under; f[9:12] = warm; f[17:21, 9:15] = C(mix(skin, '#ffffff', 0.16 if not dark_skin else 0.06)); f[22:] = warm; f[18:, :2] = f[18:, -2:] = warm
    iris, iris_r = spec.get('iris', '#5a3a2a'), spec.get('heterochromia') or spec.get('iris', '#5a3a2a')
    lash = C(mix(shade(hair, 0.4 if lum(hair) > 0.25 else 0.6), '#1a1016', 0.72))
    white = C('#f4f1f2' if not dark_skin else '#e8e0da'); white_s = C(mix('#f4f1f2', '#8a86a8', 0.38))
    low = shape == 'calm'
    for side, ic in ((0, iris), (1, iris_r)):
        X = (lambda x: x) if side == 0 else (lambda x: n - 1 - x)
        q = 1.0 - max(0.0, lum(ic) - 0.55) * 0.7
        top, bot = C(mix(shade(ic, q * 0.68), '#1c1630', 0.22)), C(mix(shade(ic, q), '#ffffff', 0.08))
        y0, y1 = 11 + low, 17
        for y in range(y0, y1):
            for x in (2, 3): f[y, X(x)] = white if y > y0 else white_s
            for x in (4, 5, 6, 7): f[y, X(x)] = top if y < 14 else bot
        if shape == 'slit' or EYE_STYLE == 'ender':               # the dragons': a slit of the other colour down the iris, as Kokuhaku's sheet has it
            sl = C(spec.get('iris2') or mix(shade(ic, 0.3), '#0c0814', 0.5))
            for y in range(y0 + 1, y1): f[y, X(5)] = f[y, X(6)] = sl
        for x in range(1, 8): f[y0 - 2, X(x)] = f[y0 - 1, X(x)] = lash
        if shape != 'sharp': f[y0 - 2, X(1)] = f[y0 - 3, X(1)]    # rounded down at the outer end: a line lower at the nose looks angry
        for y in range(y0, y0 + 3): f[y, X(1)] = lash             # and down the outer corner, so that the white stands off the skin
        if shape == 'sharp': f[y0 - 3, X(1)] = f[y0 - 3, X(2)] = lash
        if EYE_STYLE == 'ender':
            for y in range(y0, y1):
                for x in (4, 5, 6, 7): g[y, X(x), :3], g[y, X(x), 3] = f[y, X(x)], 255
    if spec.get('scar'):
        for k in range(9): f[7 + k + (k > 1) * 0, 1 + k // 3] = C(mix(skin, '#8a2a2a', 0.45))
    marks = spec.get('marks')
    if marks and isinstance(marks, (list, tuple)):
        f[5:8, 11:13] = C(spec.get('iris2') or iris)
    return f, g


def face_void(spec, skin):
    """Nobody in the clothes: darkness, and two soft lights where eyes would be."""
    f = np.tile(C('#07060c'), (8, 8, 1)); g = np.zeros((8, 8, 4), np.float32); c = C(spec.get('lights', '#b99cf4'))
    for x in (2, 5): f[4, x], f[5, x] = c * 0.62, c; g[4:6, x, :3], g[4:6, x, 3] = f[4:6, x], 150
    return f, g


def head_fn(spec, skin, hair, build):
    face, fglow = face_own(spec['own'], skin) if spec.get('own') else face_void(spec, skin) if SOFT and not spec.get('veil') and EYE_SHAPE.get(spec.get('style', 'normal')) == 'void' else (face8 if not SOFT else face_gaia if spec.get('veil') or EYE_SHAPE.get(spec.get('style', 'normal')) == 'void' else face_maid)(spec, skin, hair, build)

    def fn(face_name, W, H, s):
        if face_name == 'front':
            c = np.zeros(face.shape[:2] + (4,), np.float32)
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


SOFT = False          # (r113) set for a rig with `soft`: see prepare


def soft_hair(hair, W, H, seed, tip=None, ring=0.24):
    """Hair as clumps: each a few texels broad, lit down its middle, a dark line where two meet; a broken gleam round the crown."""
    from colors import lum
    b = np.asarray(C(hair), np.float32) / 255.0
    t = np.asarray(C(tip), np.float32) / 255.0 if tip else b
    rng = np.random.default_rng(seed * 7919 + 13)
    u, v = np.meshgrid(np.arange(W), np.arange(H))
    k = np.ones((H, W), np.float32)
    x = 0
    while x < W:
        w = int(rng.integers(3, 6)); d = (u - x - (w - 1) / 2) / (w / 2); m = (u >= x) & (u < x + w)
        k = np.where(m, 1.05 - 0.16 * d * d + 0.03 * rng.standard_normal(), k)
        k = np.where((u == x) & (v > H * rng.uniform(0.1, 0.45)), 0.76, k)
        y = H * ring + rng.uniform(-0.8, 0.8)
        k = np.where(m & (np.abs(v - y - d * d * 1.2) < 1.0), k * (1.11 if lum(hair) > 0.25 else 1.07), k)      # the gleam
        x += w
    k *= 1.05 - 0.2 * (v / max(1, H - 1)) ** 1.5
    q = np.clip((v / max(1, H - 1) - 0.45) / 0.55, 0, 1)[..., None]
    c = b * (1 - q) + t * q
    kk = (np.round(k / 0.06) * 0.06)[..., None]
    lo = c * np.concatenate([np.power(np.minimum(kk, 1), e) for e in (1.2, 1.12, 0.9)], -1)
    hi = c + (np.array([1.0, 0.97, 0.93]) - c) * np.clip(kk - 1, 0, 1)
    return np.clip(np.where(kk <= 1, lo, hi) * 255, 0, 255)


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

    def soft(face_name, W, H, s):
        c = np.zeros((H, W, 4), np.float32)
        c[..., :3] = soft_hair(hair, W, H, seeds.get(face_name, 0) + len(hair))
        if face_name == 'top': c[..., :3] = np.clip(c[..., :3] * 1.08, 0, 255)
        q = H / 8.0
        if face_name == 'front':
            # the fringe ends over the eyes in points; nothing beside the face (the user: "顔の横の髪はいらない")
            for u in range(W):
                x = min(7, int(u * 8 / W)); c[:int(min(3, rows[x]) * q - (1 if (u * 5 + 2) % 7 == 0 and rows[x] > 1 else 0)), u, 3] = 255
        elif face_name != 'bottom':
            c[..., 3] = 255
            if not long_hair:
                c[int(7 * q):, :, 3] = 0
            for u in range(W):
                if (u * 7 + 3) % 5 == 0: c[int((7 if not long_hair else 8) * q) - 1:, u, 3] = 0
            if ears and face_name in ('left', 'right'):
                c[int(3 * q):int(6 * q), int(3 * W / 8):int(5 * W / 8), 3] = 0
            # what is seen beside the face from in front: cut back a pixel
            if face_name in ('left', 'right'):
                f = slice(int(W * 0.86), W) if face_name == 'right' else slice(0, max(1, int(W * 0.14)))
                c[int(4 * q):, f, 3] = 0
        return c

    def fn(face_name, W, H, s):
        if SOFT:
            return soft(face_name, W, H, s)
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
        if SOFT:
            c[..., :3], c[..., 3] = soft_hair(hair, W, H, W * 31 + H + len(face_name), tip=TIP if H > 8 else None, ring=-9), 255
            if face_name in ('front', 'back', 'left', 'right') and H > 8:
                mid = (W - 1) / 2                                 # each strand to a point
                for x in range(W):
                    cut = int(abs(x - mid) / max(1, mid) * 3.4 + (x % 2) * 0.9)
                    if cut: c[H - cut:, x, 3] = 0
            return c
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


def lock_fn(hair, tone, tip=None, point=True):
    """One lock: a tone of its own, lit above, darker toward its end, a light and a dark edge, the end cut to a point."""
    b = np.asarray(C(hair), np.float32) / 255.0
    t = np.asarray(C(tip), np.float32) / 255.0 if tip else None

    def fn(face_name, W, H, s):
        c = np.zeros((H, W, 4), np.float32); c[..., 3] = 255
        u, v = np.meshgrid(np.arange(W), np.arange(H))
        q = v / max(1, H - 1)
        k = np.full((H, W), tone, np.float32) * {'top': 1.12, 'bottom': 0.72, 'left': 0.93, 'right': 0.9, 'back': 0.97}.get(face_name, 1.0)
        if face_name not in ('top', 'bottom') and H >= 4:
            k *= np.where(q < 0.2, 1.05, np.where(q < 0.62, 1.0, 0.88))
            if W >= 3:
                k[:, 0] *= 1.07
                k[:, -1] *= 0.87
        k = np.round(k / 0.05) * 0.05
        base = np.broadcast_to(b, (H, W, 3))
        if t is not None and face_name != 'top':
            z = np.clip((q - 0.5) / 0.5, 0, 1); z = (np.round(z * 4) / 4)[..., None]
            base = base * (1 - z) + t * z
        k = k[..., None]
        lo = base * np.concatenate([np.power(np.minimum(k, 1), e) for e in (1.15, 1.18, 0.88)], -1)
        hi = base + (np.array([1.0, 0.97, 0.92]) - base) * np.clip(k - 1, 0, 1) * 1.3
        c[..., :3] = np.clip(np.where(k <= 1, lo, hi) * 255, 0, 255)
        if point and face_name in ('front', 'back') and W >= 3 and H >= 4:
            for x in range(W):
                cut = int(abs(x - (W - 1) / 2 + 0.3) * 1.1 + 0.2)
                if cut: c[H - cut:, x, 3] = 0
        return c
    return fn


# (the user: "頭髪の部分が割合として多すぎます サイズはそのままでいいです") the hair three pixels of the face's eight, a gap over each iris, a
# strand between the eyes, nothing beside the cheeks: the face is the larger part of the head
FRINGE = {     # a character a pixel: '#' hair, '.' open
    'bangs':  ('########', '########', '########', '##.##.##', '#..#...#', '........', '........', '........'),
    'side':   ('########', '########', '########', '##.##.##', '#...#..#', '........', '........', '........'),
    'parted': ('########', '########', '###..###', '##....##', '#......#', '........', '........', '........'),
    'open':   ('########', '##....##', '#......#', '#......#', '#......#', '........', '........', '........'),
    'swept':  ('########', '########', '########', '#####.##', '#..#...#', '........', '........', '........'),
    'blunt':  ('########', '########', '########', '########', '#......#', '........', '........', '........'),
    'messy':  ('########', '########', '########', '#.##.#.#', '#..#...#', '........', '........', '........'),
    'short':  ('########', '########', '#.####.#', '#......#', '........', '........', '........', '........'),
    'mshort': ('########', '########', '########', '#.##.#.#', '#......#', '........', '........', '........'),
    'slick':  ('########', '##....##', '#......#', '#......#', '........', '........', '........', '........'),
    'none':   ('########', '#......#', '#......#', '........', '........', '........', '........', '........')}


def flat_hair(hair, tip, seed):
    """Hair painted flat, a pixel at a time (Rem's, the maids'): every column its own slight shade, a soft light round the crown, darker
    (or toward the tip's colour) as it falls."""
    hair_c, tip_c = C(hair), C(tip) if tip else None; rng = np.random.default_rng(seed); tone = rng.choice([0.94, 0.98, 1.0, 1.04, 1.08], 64)
    def paint(face, W, H, s, y0=0.0, total=None, cut=0, wpx=None):
        td = max(1.0, H / max(1e-3, s.info['px'][1])) if 'px' in s.info else 3.0; u = (np.arange(W) / td).astype(int); v = (np.arange(H) / td).astype(int); off = {'front': 0, 'left': 9, 'right': 17, 'back': 25, 'top': 33, 'bottom': 41}[face]
        k = np.tile(tone[(u + off) % 64], (H, 1)); y = y0 + v[:, None]; k = k * (1.05 - 0.013 * np.minimum(y, 14)) if face != 'top' else k * 1.05
        if face != 'top': k = np.where((y == 1) | (y == 2) & (np.tile(u, (H, 1)) % 3 == 1), k * 1.06, k)
        c = np.zeros((H, W, 4), np.float32); base = np.tile(hair_c, (H, W, 1))
        if tip_c is not None and total: z = np.clip((y / total - 0.42) / 0.5, 0, 1); z = np.round(z * 5) / 5; base = base * (1 - z[..., None]) + tip_c * z[..., None]
        if lum(hair) > 0.72: k = 1 - (1.06 - k) * 1.15; lo = base * np.power(np.clip(k, 0.6, 1), 1.25)[..., None] * np.array([0.965, 0.975, 1.02])
        else: lo = base * np.minimum(k, 1)[..., None]
        c[..., :3] = np.clip(np.where((k <= 1)[..., None], lo, base + (255 - base) * (np.maximum(k - 1, 0) * (1.5 if lum(hair) > 0.25 else 0.7))[..., None]), 0, 255); c[..., 3] = 255
        if cut and face not in ('top', 'bottom'):                  # the ends in steps of a pixel
            for x in range(W): n = (u[x] * 5 + seed) % 3; c[H - int(round(n * td * cut)) if n else H:, x, 3] = 0
        return c
    return paint


def maid_hair(head, lo, hi, hair, tip, bangs, man, long_hair, length, ears, hatted, seed, hooded=False):
    """(r113, the user's pictures) the hair as a fitted layer half a pixel out, painted flat, the face showing through its cut fringe; long
    hair a few flat falls behind the shoulders. Nothing stands off it in tufts."""
    key = 'mshort' if man and bangs in ('bangs', 'short', 'messy') else bangs if bangs in FRINGE else 'side' if seed % 2 and bangs == 'bangs' else 'bangs'
    if man and key in ('parted', 'swept', 'blunt', 'open', 'side'): key = {'parted': 'short', 'swept': 'short'}.get(key, 'mshort')
    if bangs == 'bangs' and not man and seed % 2: key = 'side'
    fr = FRINGE[key]; paint = flat_hair(hair, tip if long_hair or length > 10 else None, seed); total = 8 + (length if long_hair else 0)
    side = 8 if not man else 6
    def shell(face, W, H, s):
        c = paint(face, W, H, s, 0, total)
        for y in range(8):
            for x in range(8):
                r = slice(int(round(y * H / 8)), int(round((y + 1) * H / 8))), slice(int(round(x * W / 8)), int(round((x + 1) * W / 8)))
                if face == 'front' and fr[y][x] == '.': c[r[0], r[1], 3] = 0
                elif face == 'bottom': c[r[0], r[1], 3] = 0
                elif face in ('left', 'right'):
                    near = (7 - x) if face == 'right' else x          # pixels from the face
                    if y >= side or (man and near < 3 and y >= 5) or (ears and 3 <= x <= 4 and 3 <= y <= 5) or (key in ('none', 'slick', 'short') and near == 0 and y >= 5) or (near == 0 and y >= 5) or (near == 1 and y >= 6): c[r[0], r[1], 3] = 0
                elif face == 'back' and man and y == 7: c[r[0], r[1], 3] = 0
        return c
    bb.cube(head, tuple(lo), tuple(hi - lo), P(shell), name='hair_layer', inflate=0.18, info={'ao': False})   # (the user: "頭デカすぎです 頭髪の部分が") close to the skull, no crown on top
    if hooded: return
    cx, y0, zb = (lo[0] + hi[0]) / 2, lo[1], hi[2]
    if not long_hair: return
    def fall(x, y, z, w, ln, d, rot):
        bb.cube(head, (x - w / 2, y, z), (w, ln, d), P(lambda f, W, H, s: paint(f, W, H, s, y - y0, total, cut=1.0)), rot=rot, pivot=(x, y, z + d / 2), name='hair_fall', info={'ao': False})
    L = length
    fall(cx, y0 + 5.0, zb - 0.7, 7.2, L, 1.1, (0.06, 0, 0)); fall(cx, y0 + 4.0, zb + 0.1, 4.6, L * 0.86, 0.7, (0.08, 0, 0))
    for sx in (-1, 1): fall(cx + sx * 3.3, y0 + 5.6, zb - 1.5, 1.7, L * 0.92, 1.5, (0.05, 0, -sx * 0.08)); fall(cx + sx * 3.7, y0 + 6.2, zb - 2.9, 1.1, L * 0.66, 1.3, (0.03, 0, -sx * 0.12))


def locks(head, lo, hi, hair, tip, bangs, man, long_hair, length, ears, hatted, seed, hooded=False):
    """(r113) The hair as Touhou Little Maid builds it: a dark ground close to the skull, a rounded crown, and over it locks of three
    tones, each a little turned, of uneven length. Nothing in front of the ears (the user: "顔の横の髪はいらない")."""
    rng = np.random.default_rng(seed)
    T = (1.0, 0.86, 1.1, 0.93, 1.05)
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    y0 = lo[1]
    n = [0]

    def lk(x, y, z, w, ln, d, tone, rot=(0, 0, 0), tp=None, point=True, at=None):
        n[0] += 1
        bb.cube(head, (x - w / 2, y, z - d / 2), (w, ln, d), P(lock_fn(hair, tone, tp, point)), rot=rot, pivot=at or (x, y, z), name='lock%d' % n[0], info={'ao': False})
    slick = bangs in ('slick', 'none')

    def ground(face_name, W, H, s):
        c = np.zeros((H, W, 4), np.float32); c[..., :3] = np.asarray(C(hair)) * (np.array([0.7, 0.68, 0.76]) if face_name != 'top' else np.array([0.9, 0.88, 0.93])); q = H / 8.0
        if face_name == 'front': c[:int(q * (1 if slick else 1.5)), :, 3] = 255
        elif face_name != 'bottom':
            c[..., 3] = 255
            if man or not long_hair: c[int(6.5 * q):, :, 3] = 0
            if face_name in ('left', 'right'):
                e = slice(int(W * 0.8), W) if face_name == 'right' else slice(0, int(W * 0.2) + 1)
                c[int(3 * q):, e, 3] = 0
                if ears: c[int(3 * q):int(6 * q), int(3 * W / 8):int(5 * W / 8), 3] = 0
        return c
    bb.cube(head, tuple(lo), tuple(hi - lo), P(ground), name='hair_ground', inflate=0.3, info={'ao': False})
    # the crown: strands from the brow to the nape over a low dome
    if not hatted:
        for k, x in enumerate((-3.3, -1.7, 0.0, 1.7, 3.3)):
            h = 0.75 if abs(x) > 3 else 1.15 if abs(x) > 1 else 1.4
            lk(cx + x, y0 - h, cz + 0.1, 2.35, h + 0.5, 8.6 - 0.35 * abs(x), (1.0, 0.94, 1.05, 0.97, 1.02)[(k + seed) % 5], rot=(rng.uniform(-0.03, 0.03), 0, 0.09 * x / 1.7), point=False)
        lk(cx + 0.9, y0 - 1.7, cz + 0.6, 1.5, 0.9, 5.2, T[2], rot=(0.05, 0.12, 0.12), point=False)
        lk(cx - 1.2, y0 - 1.55, cz + 1.0, 1.4, 0.9, 4.6, T[1], rot=(0.04, -0.14, -0.1), point=False)
    # the fringe: to the lash, not over the eye
    if not slick:
        # seven locks over eight columns: 0 and 6 to the lash's level, 1 and 5 (over the irises) short, the middle down between the eyes
        full = {'short': (3.3, 2.0, 2.7, 3.2, 2.7, 2.0, 3.3), 'parted': (4.0, 2.7, 2.0, 1.5, 2.2, 2.8, 4.0), 'open': (3.5, 2.0, 1.3, 1.1, 1.3, 2.0, 3.5),
                'swept': (4.0, 2.4, 3.0, 3.6, 2.9, 2.1, 3.3), 'blunt': (3.6, 2.7, 3.2, 3.5, 3.2, 2.7, 3.6), 'messy': (4.0, 2.1, 3.5, 2.8, 3.8, 2.2, 4.0)}.get(bangs, (4.1, 2.2, 3.3, 4.3, 3.2, 2.2, 4.1))
        for k in range(7):
            x = (k - 3) * 1.27; ln = full[k] * (0.88 if man else 1.0)
            lean = -0.035 * (k - 3) + rng.uniform(-0.03, 0.03)
            lk(cx + x, y0 - (0.35 if not hatted else -0.3), lo[2] - (0.45 if not hooded else 0.3) - (0.28 if not hooded else 0.12) * (k % 2), 1.55, ln + (0.35 if not hatted else -0.3), 0.65, T[(k * 2 + seed) % 5], rot=(-0.05, 0, lean))
        for k, x in enumerate(() if hooded else (-2.6, 0.15, 2.6)):  # a second row, shorter, on top
            lk(cx + x, y0 - 0.75, lo[2] - 0.8, 1.7, 2.1 + 0.25 * k, 0.6, T[(k + 2) % 5], rot=(-0.12, 0, -0.12 * x / 2))
    if hooded:                                                 # under a hood only the fringe shows
        return
    if hatted:
        y0 = y0 + 1.5
    # the sides, from behind the face
    side = 9.2 if long_hair else 4.6 if man else 8.4
    for sx in (-1, 1):
        for k in range(3):
            z = cz - 1.9 + k * 2.15
            ln = side * (0.8 + 0.12 * k) + rng.uniform(-0.4, 0.4)
            if ears and k == 1: ln = 2.6
            x = (hi[0] if sx > 0 else lo[0]) + sx * (0.45 + 0.15 * (k % 2))
            n[0] += 1
            bb.cube(head, (x - 0.4, y0 + 0.1, z - 1.2), (0.8, ln, 2.4), P(_side(lock_fn(hair, T[(k + (sx > 0) + seed) % 5], tip if long_hair else None))), rot=(0.05 * (k - 1), 0, -sx * (0.035 + 0.02 * k)), pivot=(x, y0, z), name='lock%d' % n[0], info={'ao': False})
    # the back, two rows: the upper short and light, the lower long and darker
    rows = ((0.0, 5.4 if man else 7.0, 5, 0.55, (1.05, 0.95, 1.1, 0.9, 1.0), None), (3.6, (3.4 if man else 5.2), 5, 0.35, (0.84, 0.92, 0.8, 0.9, 0.84), None))
    if long_hair:
        rows = ((0.0, 8.2, 5, 0.75, (1.05, 0.95, 1.1, 0.92, 1.02), None), (4.4, max(5.0, length * 0.72), 6, 0.6, (0.98, 0.88, 1.03, 0.9, 1.0, 0.86), tip), (5.0, max(6.0, length), 5, 0.1, (0.84, 0.92, 0.8, 0.9, 0.84), tip))
    for ri, (dy, ln, m, dz, tn, tp) in enumerate(rows):
        for k in range(m):
            x = ((k + 0.5) / m - 0.5) * (8.6 + 1.2 * (ri == 2)); l2 = ln * (1 - 0.13 * abs(x) / 4.3) + rng.uniform(-0.5, 0.5); fan = -x * 0.012 * (1 + (ri == 2) * 2.4)
            y, z, lean = y0 + 0.2 + dy, hi[2] + 0.35 + dz, 0.05 + 0.03 * (ri == 0)
            if ri == 0 or l2 < 7:
                lk(cx + x, y, z, 8.6 / m + 0.35, l2, 0.85, tn[k], rot=(lean, 0, fan), tp=tp); continue
            # two links: the first falls, the second swings out and back, a little wave from lock to lock
            l1 = l2 * 0.55; lk(cx + x, y, z, 8.6 / m + 0.4, l1 + 0.3, 0.95, tn[k], rot=(lean, 0, fan), point=False)
            ex, ey, ez = cx + x - math.sin(fan) * l1, y + math.cos(lean) * l1, z + math.sin(lean) * l1
            f2 = fan * 2.2 + rng.uniform(-0.05, 0.05); lk(ex, ey - 0.2, ez, 8.6 / m + 0.15, l2 - l1 + 0.6, 0.8, tn[k] * 0.98, rot=(lean + 0.12 + 0.05 * (k % 2), 0, f2), tp=tp)
            if tp is not None and k % 2 == 0: lk(ex + 0.5 * np.sign(x), ey + (l2 - l1) * 0.45, ez + 0.35, 1.0, (l2 - l1) * 0.8, 0.6, tn[k] * 1.04, rot=(lean + 0.2, 0, f2 * 1.5), tp=tp)

# ---------------------------------------------------------------------------- one face each (faces113.LOOK)
def _vivid(c, sat=1.18, k=1.0):
    """The colour, a little purer and lighter: the game's light on a front face takes a quarter away."""
    c = np.asarray(c, np.float32); m = c.mean(-1, keepdims=True); return np.clip((m + (c - m) * sat) * k, 0, 255)


VARIANT = os.environ.get('FACE', 'B')          # B: the eyes low, the fringe where it was; C: the fringe low as well (the user's picture)


def face_own(k, skin):
    """(r113, the user, twice: "顔怖いです") the user's first picture measured again: the eyes in the sixth and seventh of the face's eight rows, the white clean
    white, the iris full of colour (dark over bright), a breath of red on the cheek. What frightened: eyes a row too high, whites dulled with skin, dull irises."""
    sk = _vivid(C(skin), 1.06, 1.05 if lum(skin) > 0.5 else 1.08); f = np.tile(sk, (8, 8, 1)); g = np.zeros((8, 8, 4), np.float32); y = 5
    white = C('#fbfaff') if lum(skin) > 0.5 else C('#ece2da')
    for x, w, ic, side in ((2, 1, k['er'], 'r'), (5, 6, k['el'], 'l')):
        f[y, x], f[y + 1, x] = _vivid(C(ic[0]), 1.15), _vivid(C(ic[1]), 1.25, 1.06); f[y, w] = f[y + 1, w] = white
        if k.get('shut') == side: f[y, x] = f[y, w] = f[y + 1, x] = f[y + 1, w] = sk
        elif k.get('lid') == 'droop': f[y, w] = white * 0.5 + sk * 0.5
    if k.get('blush', 1):
        for x, a in ((0, 0.10), (1, 0.30), (6, 0.30), (7, 0.10)): f[7, x] = f[7, x] * (1 - a * k.get('blush', 1)) + C('#ff7f86') * a * k.get('blush', 1)
    if k.get('brow'):
        c = C(k['brow']) * 0.5 + sk * 0.5
        for x in (1, 2, 5, 6): f[y - 1, x] = c
    for x, yy, col, a in k.get('marks', ()): f[yy, x] = f[yy, x] * (1 - a) + C(col) * a
    return f, g


def own_hair(head, lo, hi, k, man, ears, seed, hooded=False):
    """The hair of the user's two pictures (maid_hair: a fitted layer cut to a fringe, painted flat), each in its own cut: the
    fringe row by row, streaks, and what falls behind."""
    hair, tip, back, L = k['hair'], k.get('tip'), k.get('back', 'long'), float(k.get('len', 0)); fr = [k.get('r1' if y == 1 else 'r0', '########') if y < 2 else k.get('r%d' % y, '########' if y == 2 else '........') for y in range(8)]
    if VARIANT == 'C': fr = ['########'] + fr[:7]                    # the fringe comes down with the eyes
    base = flat_hair(hair, tip if back != 'short' else None, seed); total = 8 + (L if back in ('long', 'tail', 'braid', 'twin') else 6 if back != 'short' or tip else 0)
    tips = flat_hair(hair, tip, seed) if tip else base; streak = {x: flat_hair(c, None, seed) for x, c in k.get('streak', {}).items()}
    def px(y, x, H, W): return slice(int(round(y * H / 8)), int(round((y + 1) * H / 8))), slice(int(round(x * W / 8)), int(round((x + 1) * W / 8)))
    def shell(face, W, H, s):
        c = (tips if back == 'short' else base)(face, W, H, s, 0, 7.0 if back == 'short' else total)
        if face == 'front':
            for x, p in streak.items(): r = px(k.get('streak_from', 0), x, H, W); r = (slice(r[0].start, None), r[1]); c[r] = p(face, W, H, s, 0, total)[r]
        elif face == 'top':
            for x, p in streak.items() if not k.get('streak_from') else (): r = px(0, x, H, W)[1]; c[H // 2:, r] = p(face, W, H, s, 0, total)[H // 2:, r]
        for y in range(8):
            for x in range(8):
                r = px(y, x, H, W); near = (7 - x) if face == 'right' else x
                if face == 'bottom' or (face == 'front' and fr[y][x] == '.'): c[r[0], r[1], 3] = 0
                elif face in ('left', 'right'):
                    open_top = fr[y][7 if face == 'left' else 0] == '.' and y < 5
                    if y >= (8 if back in ('long', 'bob', 'uneven') else 7 if not man else 6) or (man and near < 3 and y >= 5) or (ears and 3 <= x <= 4 and 3 <= y <= 5) or (near == 0 and (y >= 5 or open_top)) or (near == 1 and y >= 6): c[r[0], r[1], 3] = 0
                elif face == 'back' and man and back == 'short' and y == 7: c[r[0], r[1], 3] = 0
        return c
    bb.cube(head, tuple(lo), tuple(hi - lo), P(shell), name='hair_layer', inflate=0.18, info={'ao': False})
    if hooded: return
    cx, y0, zb = (lo[0] + hi[0]) / 2, lo[1], hi[2]; info = {'ao': False}
    def fall(x, y, z, w, ln, d, rot, cut=1.0, from_y=None, tot=None):
        bb.cube(head, (x - w / 2, y, z), (w, ln, d), P(lambda f, W, H, s: base(f, W, H, s, (y if from_y is None else from_y) - y0, tot or total, cut=cut)), rot=rot, pivot=(x, y, z + d / 2), name='hair_fall', info=info)
    def flat(col): return P(lambda f, W, H, s: np.dstack([np.tile(C(col) * {'top': 1.05, 'front': 1, 'back': .94}.get(f, .9), (H, W, 1)), np.full((H, W, 1), 255.)]).astype(np.float32).clip(0, 255))
    tie = next((o[1] for o in k.get('orn', ()) if o[0] == 'tie'), '#d8b050')
    if back == 'long':
        w = 7.2 if seed % 3 else 7.6
        fall(cx, y0 + 5.0, zb - 0.7, w, L, 1.1, (0.06, 0, 0)); fall(cx + (0.5 if seed % 2 else -0.5), y0 + 4.0, zb + 0.1, 4.4, L * 0.86, 0.7, (0.08, 0, 0))
        for sx in (-1, 1): q = 0.92 - 0.1 * ((seed + sx) % 3 == 0); fall(cx + sx * 3.3, y0 + 5.6, zb - 1.5, 1.7, L * q, 1.5, (0.05, 0, -sx * 0.08)); fall(cx + sx * 3.7, y0 + 6.2, zb - 2.9, 1.1, L * (q - 0.28), 1.3, (0.03, 0, -sx * 0.12))
    elif back in ('bob', 'uneven'):
        d = 0.9 if k.get('short_bob') else 2.4
        fall(cx, y0 + 5.0, zb - 0.6, 7.8, 3.0 + d, 1.0, (0.09, 0, 0))
        for sx in (-1, 1): fall(cx + sx * 3.3, y0 + 5.8, zb - 3.6, 1.5, 2.2 + d * 0.8, 3.7, (0, 0, 0))
        if back == 'uneven': fall(cx + 3.35, y0 + 6.4, zb - 3.4, 1.5, 3 + L, 1.8, (0.02, 0, -0.04)); fall(cx + 3.0, y0 + 6.2, zb - 1.6, 1.7, 2 + L * 0.8, 1.5, (0.05, 0, -0.03))
    elif back == 'braid':
        n = max(4, int(round(L / 2.1))); y, z = y0 + 5.6, zb + 0.4
        fall(cx, y0 + 5.0, zb - 0.5, 6.6, 3.2, 1.0, (0.1, 0, 0))
        for i in range(n):
            w = 3.0 - 1.3 * i / n; sx = 1 if i % 2 else -1
            for q in (-1, 1): bb.cube(head, (cx + q * w * 0.24 - w * 0.29, y + i * 2.1 - 0.2 * (q == sx), z - 0.6 + i * 0.08), (w * 0.58, 2.4, 1.7 - 0.05 * i), P(lambda f, W, H, s, i=i: base(f, W, H, s, 5.6 + i * 2.1, total)), rot=(0.05, 0, q * 0.32), pivot=(cx, y + i * 2.1 + 1.1, z + 0.3), name='hair_fall', info=info)
        ty = y + n * 2.1; bb.cube(head, (cx - 0.9, ty - 0.1, z - 0.4 + n * 0.08), (1.8, 0.9, 1.5), flat(tie), name='hair_tie', info=info); fall(cx, ty + 0.7, z - 0.3 + n * 0.08, 1.7, 2.6, 1.2, (0.05, 0, 0))
    elif back in ('tail', 'twin'):
        high = k.get('high') or back == 'twin'; ty = y0 + (1.8 if high else 6.0)
        if not high: fall(cx, y0 + 4.6, zb - 0.5, 6.8, 2.6, 1.0, (0.1, 0, 0))
        for x, a in ((cx, 0.0),) if back == 'tail' else ((cx - 3.0, 0.16), (cx + 3.0, -0.16)):
            w = 3.0 if back == 'tail' else 2.4; z = zb + (0.2 if back == 'tail' else -0.4)
            bb.cube(head, (x - 1.0, ty - 0.9, z - 0.3), (2.0, 1.8, 1.7), flat(tie), name='hair_tie', info=info)
            fall(x, ty - 0.5, z + 1.0, w, L * 0.62, 1.8, (0.16, 0, a), cut=0); fall(x + a * -4, ty - 0.5 + L * 0.5, z + 1.0 + L * 0.06, w * 0.82, L * 0.55, 1.4, (0.02, 0, a * 0.6))
    elif back == 'bun': bb.cube(head, (cx - 3.4, y0 + 5.0, zb - 0.4), (6.8, 2.2, 0.9), P(lambda f, W, H, s: base(f, W, H, s, 5, 12)), name='hair_fall', info=info)
    # (r113, "もっと個性") the hair's own shape beyond the cube: spikes, waves, curls, a braid brought forward, a knot
    def lump(c, sz, rot=(0, 0, 0), y=None, pv=None): bb.cube(head, tuple(np.array(c, float) - np.array(sz, float) / 2), sz, P(lambda f, W, H, s: base(f, W, H, s, max(0, (c[1] if y is None else y) - y0), total)), rot=rot, pivot=pv or tuple(c), name='hair_lump', info=info)
    for sh in k.get('shape', '').split():
        if sh == 'spiky':
            for x, z, ln, rx, rz in ((-2.6, 1.0, 2.4, -0.5, -0.45), (0.2, 2.4, 2.9, -0.75, 0.05), (2.7, 1.2, 2.5, -0.5, 0.5), (-1.2, 3.6, 2.3, -1.15, -0.25), (1.6, 3.7, 2.4, -1.15, 0.3), (-0.8, -1.6, 1.7, -0.2, -0.2), (1.4, -1.0, 1.9, -0.25, 0.25)):
                for t, w in ((0.3, 1.9), (0.72, 1.25), (1.05, 0.65)): d = np.array([math.sin(rz), -math.cos(rx) * math.cos(rz), -math.sin(rx)]); q = np.array([cx + x, y0 + 0.4, (lo[2] + hi[2]) / 2 + z]) + d * ln * t; lump(tuple(q), (w, ln * 0.5, w), (rx, 0, rz))
            for sx in (-1, 1): lump((cx + sx * 3.6, y0 + 6.2, zb + 0.5), (1.6, 2.6, 1.6), (0.5, 0, -sx * 0.4)); lump((cx + sx * 1.5, y0 + 7.0, zb + 0.7), (1.6, 2.4, 1.5), (0.5, 0, -sx * 0.15))
        elif sh == 'fluffy':
            for i in range(5): a = (i - 2) * 0.62; lump((cx + math.sin(a) * 4.4, y0 + 6.8 + (i % 2) * 0.5, (lo[2] + hi[2]) / 2 + 0.6 + math.cos(a) * 3.8), (3.0, 3.2, 3.0), (0.1, a + 0.4, (i - 2) * -0.08))
        elif sh == 'wavy':
            yy = y0 + 8.4; n = max(3, int(L / 3.4))
            for i in range(n):
                for x in (-3.2, 0.0, 3.2): o = (0.7 if (i + (x == 0)) % 2 else -0.7) * (1 if x >= 0 else -1); lump((cx + x + o + x * 0.05 * i, yy + i * 3.2, zb + 0.5 + i * 0.2), (2.9 - 0.12 * i, 3.7, 1.6), (0.06, 0, -o * 0.24))
        elif sh in ('frontbraid', 'fronttail'):
            sx = 1; pts = [(cx + sx * 3.9, y0 + 7.4, zb - 2.4), (cx + sx * 4.1, y0 + 9.2, zb - 5.0), (cx + sx * 3.2, y0 + 11.2, lo[2] - 0.4), (cx + sx * 2.7, y0 + 13.6, lo[2] - 0.9), (cx + sx * 2.5, y0 + 16.0, lo[2] - 0.9), (cx + sx * 2.4, y0 + 18.2, lo[2] - 0.8)]
            for i, q in enumerate(pts): w = 2.3 - 0.16 * i; lump(q, (w, 2.7, w * 0.95), (0.5 if i < 2 else 0.05, 0, (0.3 if i % 2 else -0.3) if sh == 'frontbraid' else -0.1 * (i < 2)))
            q = pts[-1] if sh == 'frontbraid' else pts[2]; bb.cube(head, (q[0] - 1.1, q[1] + (1.0 if sh == 'frontbraid' else 0.6), q[2] - 1.1), (2.2, 0.9, 2.2), flat(tie), name='hair_tie', info=info)
        elif sh == 'sidetail':
            bb.cube(head, (cx + 3.6, y0 + 1.6, zb - 3.4), (1.5, 2.0, 2.0), flat(tie), name='hair_tie', info=info)
            for i in range(5): lump((cx + 5.6 + 0.5 * i - 0.14 * i * i, y0 + 2.2 + i * 2.3, zb - 2.4), (2.6 - 0.26 * i, 2.8, 2.4 - 0.2 * i), (0, 0, -0.5 + 0.2 * i))
        elif sh == 'drill':
            for sx in (-1, 1):
                for i in range(6): w = 3.0 - 0.36 * i; lump((cx + sx * (3.7 + 0.18 * i), y0 + 8.6 + i * 1.75, zb - 0.6), (w, 1.9, w), (0.12, 0.6 * i * sx, sx * 0.1))
        elif sh == 'halfup': lump((cx, y0 + 2.2, zb + 0.9), (3.0, 2.6, 2.4), (0.2, 0, 0.785 * 0)); bb.cube(head, (cx - 2.0, y0 + 3.2, zb + 0.2), (4.0, 0.8, 1.4), flat(tie), name='hair_tie', info=info); lump((cx, y0 + 5.2, zb + 1.0), (2.6, 4.0, 1.4), (0.14, 0, 0))
        elif sh == 'twinbun':
            for sx in (-1, 1): lump((cx + sx * 2.9, y0 - 0.6, zb - 3.0), (2.6, 2.4, 2.6), (0.2, 0.4 * sx, 0.3 * sx)); bb.cube(head, (cx + sx * 2.9 - 1.0, y0 + 0.2, zb - 4.0), (2.0, 0.7, 2.0), flat(tie), name='hair_tie', info=info)
        elif sh == 'cowlick': lump((cx + 0.8, y0 - 0.9, lo[2] + 2.6), (0.9, 2.2, 0.9), (-0.3, 0, 0.5)); lump((cx + 1.9, y0 - 1.7, lo[2] + 2.3), (0.7, 1.5, 0.7), (-0.3, 0, 1.2)); lump((cx - 1.6, y0 - 0.5, lo[2] + 4.6), (0.9, 1.5, 0.9), (-0.4, 0, -0.5))
        elif sh == 'floaty':
            for i, (x, a) in enumerate(((-4.2, 0.6), (4.2, -0.6), (-2.4, 0.35), (2.6, -0.4))):
                for j in range(4): lump((cx + x + math.copysign(0.5 * j * j * 0.5, x), y0 + 9.0 + (L * 0.45 + j * 2.0) * (0.8 + 0.1 * i), zb + 1.0 + j * 0.8), (1.3 - 0.2 * j, 2.3, 0.9), (0.3, 0, a * (1 - 0.7 * j)))
    # what is worn in it
    fz = lo[2] - 0.35; bx = lambda c, sz, col, rot=(0, 0, 0), pv=None: bb.cube(head, tuple(np.array(c, float) - np.array(sz, float) / 2), sz, flat(col), rot=rot, pivot=pv or tuple(c), name='ornament', info=info)
    if k.get('glint'):
        for x in (2.5, 5.5): bx((lo[0] + x, y0 + 6.3, lo[2] - 0.02), (0.42, 0.42, 0.08), k['glint'])
    for o in k.get('orn', ()):
        kind, col = o[0], o[1]
        if kind == 'pin': bx((cx + 3.1, y0 + 2.4, fz), (1.9, 0.5, 0.35), col, (0, 0, 0.35)); bx((cx + 3.1, y0 + 3.3, fz), (1.5, 0.45, 0.35), shade_hex(col, 0.85), (0, 0, 0.35))
        elif kind == 'starpin':
            for sz in ((2.0, 0.6, 0.35), (0.6, 2.0, 0.36)): bx((cx + 3.0, y0 + 2.2, fz), sz, col, (0, 0, 0.2))
            bx((cx + 3.0, y0 + 2.2, fz - 0.1), (0.9, 0.9, 0.4), '#fffbe0', (0, 0, 0.98))
        elif kind == 'flower':
            c = (cx + 3.7, y0 + 1.9, lo[2] + 0.2)
            for a in range(4): t = a * math.pi / 2 + 0.4; bx((c[0] + 0.75 * math.cos(t), c[1] + 0.75 * math.sin(t), c[2] - 0.6), (1.05, 1.05, 0.5), col if a % 2 else shade_hex(col, 0.93), (0, 0, t))
            bx((c[0], c[1], c[2] - 0.8), (0.7, 0.7, 0.5), '#ffe08a')
        elif kind == 'bell': bx((cx - 4.5, y0 + 2.6, fz + 1.6), (0.35, 1.8, 0.35), '#d83a4a'); bx((cx - 4.5, y0 + 1.7, fz + 1.6), (0.7, 0.7, 0.9), '#d83a4a'); bx((cx - 4.5, y0 + 3.9, fz + 1.6), (1.0, 0.95, 1.0), col); bx((cx - 4.5, y0 + 4.35, fz + 1.6), (0.3, 0.3, 1.04), '#6a4a14')
        elif kind == 'leaf': bx((cx - 3.3, y0 + 1.7, fz), (1.8, 0.8, 0.35), col, (0, 0, 0.5)); bx((cx - 2.5, y0 + 1.0, fz), (1.5, 0.7, 0.36), shade_hex(col, 0.85), (0, 0, -0.5))
        elif kind == 'twig': bx((cx - 3.0, y0 + 0.4, lo[2] + 1.0), (3.4, 0.4, 0.4), col, (0.1, 0.4, -0.5)); bx((cx - 1.9, y0 - 0.6, lo[2] + 1.3), (0.35, 1.2, 0.35), col, (0.2, 0, 0.3))
        elif kind == 'sprout':
            for sx in (-1, 1): bx((cx + sx * 4.5, y0 + 3.2, zb - 3.0), (0.35, 1.8, 0.35), '#5a9a3a', (0, 0, sx * 0.3)); bx((cx + sx * 5.2, y0 + 2.2, zb - 3.0), (1.6, 0.5, 0.9), col, (0, 0, sx * -0.4)); bx((cx + sx * 4.6, y0 + 1.8, zb - 2.7), (0.5, 1.3, 0.9), shade_hex(col, 0.88), (0, 0, sx * 0.5))
        elif kind == 'shroom': x = cx + o[2]; bx((x, y0 - 0.6, lo[2] + 3.0), (0.6, 1.3, 0.6), '#f0e6d0'); bx((x, y0 - 1.3, lo[2] + 3.0), (1.7, 0.8, 1.7), col); bx((x, y0 - 1.75, lo[2] + 3.0), (1.0, 0.4, 1.0), shade_hex(col, 1.12))
        elif kind == 'pencil': bx((cx + 4.45, y0 + 2.9, lo[2] + 4.6), (0.5, 0.5, 6.0), col, (0.22, 0, 0)); bx((cx + 4.45, y0 + 2.2, lo[2] + 7.8), (0.56, 0.56, 0.7), '#e07a8a', (0.22, 0, 0)); bx((cx + 4.45, y0 + 3.6, lo[2] + 1.4), (0.34, 0.34, 0.6), '#2a2a30', (0.22, 0, 0))
        elif kind == 'line': x, y, w, h, t = o[2:7]; bx((lo[0] + x, y0 + y, lo[2] - 0.02), (w, h, 0.1), col, (0, 0, t))       # a fine line on the skin: an old scar, a closed lid
        elif kind == 'mole': bx((lo[0] + o[2], y0 + o[3], lo[2] - 0.02), (0.36, 0.36, 0.12), col)
        elif kind == 'closed':                                     # a second pair, shut
            for sx in (-1, 1): bx((cx + sx * 2.0, y0 + 7.55, lo[2] - 0.02), (1.3, 0.2, 0.1), col); bx((cx + sx * 1.3, y0 + 7.42, lo[2] - 0.02), (0.24, 0.2, 0.1), col); bx((cx + sx * 2.7, y0 + 7.42, lo[2] - 0.02), (0.24, 0.2, 0.1), col)
        elif kind == 'star':
            for sx in (-1, 1):
                for sz in ((1.3, 0.4, 0.3), (0.4, 1.3, 0.31)): bx((cx + sx * 4.6, y0 + 6.9, lo[2] + 3.4), sz, col, (0, 0, 0.0))
                bx((cx + sx * 4.6, y0 + 5.9, lo[2] + 3.4), (0.2, 0.9, 0.2), '#c8ccd8')


def shade_hex(c, k): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in C(c))


def _side(fn):
    """The same lock seen from the side: its broad faces are left and right."""
    def g(face_name, W, H, s):
        swap = {'left': 'front', 'right': 'back', 'front': 'left', 'back': 'right'}
        return fn(swap.get(face_name, face_name), W, H, s)
    return g


def prepare(r):
    """Swap the head (see the module's notes). A rig without an 8 x 8 x 8 head cube painted 'head' is left alone."""
    import bbpaint as BP
    if 'pix' not in BP.PAINTERS:
        BP.PAINTERS['pix'] = _m_pix
    head = r.by_name.get('head')
    if head is None or getattr(r, 'sculpt', None) is None:
        return False
    global SOFT, TIP
    SOFT = bool(getattr(r, 'soft', False))
    TIP = getattr(r, 'hair_tip', None)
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
        spec['glow_eyes'] = not getattr(r, 'mortal', False)       # (r113) the people of the realm have eyes, not lamps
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
    import faces113
    own = faces113.LOOK.get(r.key) if SOFT and not spec.get('veil') and spec.get('style') != 'void' else None
    gone = set(); worn = HAIR_BONES + (('twin', 'ponytail') if own else ())
    for b in r.bones:
        x = b
        while x is not None and x is not head:
            if x.name.startswith(worn):
                gone.add(b.name)
                break
            x = x.parent
    r.sculpt.surfs = [s for s in r.sculpt.surfs if s.bone.name not in gone and not (s.bone is head and s.name in HAIR_SURFS + (('bob_side', 'bob_back') if own else ()))]
    r.bones = [b for b in r.bones if b.name not in gone]
    r.by_name = {b.name: b for b in r.bones}
    # the head repainted, the fitted hair layer, long hair and side locks
    for s in hs:
        s.mat = P(head_fn(dict(spec, own=own) if own else spec, skin, own['hair'] if own else hair, build), head_glow)
        s.info['ao'] = False
    if SOFT:
        import zlib
        hatted = any(('hat' in b.name or 'hood' in b.name or 'beret' in b.name) for b in r.bones) or any(x.name.startswith('hood') for x in r.sculpt.surfs)
        hooded = any(x.name in ('hood', 'hood_rim') for x in r.sculpt.surfs) or any(b.name.startswith('hood') for b in r.bones)
        L = max(size[1] * 1.3, (back_end - lo[1]) - 5.0) if back_end is not None else size[1] * 1.3
        if own: own_hair(head, lo, hi, own, build in ('man', 'large', 'player_m'), ears, zlib.crc32(r.key.encode()) % 997, hooded)
        elif getattr(getattr(r, 'h', None), 'has_hair', True): maid_hair(head, lo, hi, hair, TIP, bangs, build in ('man', 'large', 'player_m'), long_hair, L, ears, hatted, zlib.crc32(r.key.encode()) % 997, hooded)
        long_hair, side_locks, soft_done = False, False, True
        _finish(r, head, build)
        return True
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
    for x, ln, w in (((-0.5, 2.5, 2.2), (-2.6, 2.1, 1.8), (2.0, 2.2, 2.2)) if SOFT else ((-0.35, 4.6, 1.3), (-2.4, 3.3, 1.2), (2.2, 3.5, 1.3))):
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
            if SOFT:
                x, side = c * (size[0] + 1.6), False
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
    _finish(r, head, build)
    return True


def _finish(r, head, build):
    # (r94) the head a little smaller than the player's, a child's less so
    hk = getattr(r, 'head_scale', None)
    if hk is None:
        # (r94, the user: 0.85 for the gods; a child's a little larger)
        hk = (0.92 if not SOFT else 0.8) if build in ('child', 'kid') else (0.85 if not SOFT else 0.76) if build in ('woman', 'man', 'youth', 'large', 'maiden', 'goddess', 'lord', 'youth2') else 1.0 if not SOFT else 0.78
    scale_head(r, float(hk))
    # (r94, "サイズとかもふさわしいのに") the body, to the top of the hair, is what fills the character's height: a crown,
    # horns or a hat stand above it instead of shrinking the body to make room
    if getattr(r, 'height', None) is None:
        hv = np.concatenate([np.asarray(s.V, float) for s in r.sculpt.surfs if s.bone is head and s.name == 'head'])
        r.height = round(24.0 - (float(hv[:, 1].min()) - 0.5 * float(hk)), 3)


def _m_pix(mat, f, s, ctx):
    out = np.asarray(mat['fn'](f.face, f.W, f.H, s), np.float32)
    if out.shape[-1] == 3:
        return out, None, None
    g = mat.get('glow')
    return out[..., :3], out[..., 3] / 255.0, (np.asarray(g(f.face, f.W, f.H, s), np.float32) if g else None)
