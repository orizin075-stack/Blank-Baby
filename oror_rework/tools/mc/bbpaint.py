"""Clean pixel-art painters for Blockbench-style cuboids (bb.py).

Every face is painted like a hand-made Blockbench texture: a flat base colour, a hue-shifted ramp (cool
shadows, warm lights) applied in whole steps, a one-texel light top edge and darker bottom / side edges so each
box reads as a crisp panel, and deliberate one-texel details (trims, seams, rivets, strand lines, patterns).
No per-texel noise. painter(s, ctx) -> (rgb, alpha, glow) as sculpt.bake expects."""
import math, zlib
import numpy as np
from colors import hexc, mix, shade, lum
import bbface as BF
import mcface as MF
import gaiaface as GF
import mobface as MOB
FACES = MOB         # 059g: the monster-girl / maid mods' 8x8 faces (gaiaface, 0.17.27, drew them at half a pixel)

SIDE = ('front', 'back', 'left', 'right')


def C(c):
    return np.array(hexc(c), np.float32)


ramp = BF.ramp


def _h(*a):
    return zlib.crc32('/'.join(str(x) for x in a).encode())


def hashmap(H, W, seed):
    rng = np.random.default_rng(seed)
    return rng.random((H, W))


# ------------------------------------------------------------------------------------------- geometry of a face
class F:
    """Texel coordinates of one face: u (0..W-1, left->right as seen), v (0..H-1, top->bottom), the face name,
    its size in model pixels and the texel density."""
    def __init__(self, s, ctx):
        self.s = s
        self.W, self.H = s.size
        self.face = s.info.get('face', 'front')
        self.td = ctx['td']
        self.u = np.arange(self.W)[None, :] * np.ones((self.H, 1), int)
        self.v = np.arange(self.H)[:, None] * np.ones((1, self.W), int)
        self.side = self.face in SIDE
        self.seed = _h(s.bone.name, s.name, self.face, s.info.get('seg', 0), s.info.get('col', 0))
        # distance from the hem: bottom of the face for side faces
        self.vb = self.H - 1 - self.v
        self.P = ctx['P']


def edge_k(f, mat, strength=1.0):
    """Painted panel shading: light top edge, dark bottom edge, slightly dark sides. Boxes that are links of a
    chain (hair locks, horns, tails: t_lo in info) keep their length continuous: no top / bottom edge."""
    k = np.ones((f.H, f.W), np.float32)
    chain = f.s.info.get('t_lo') is not None
    if f.face == 'bottom':
        return k * 0.8
    if chain and f.side:
        if f.W >= 3:
            k[:, 0] *= 1.0 - 0.07 * strength
            k[:, -1] *= 1.0 - 0.07 * strength
        return k
    if f.face == 'top':
        if f.W >= 3 and f.H >= 3:
            k[0, :] *= 0.94
            k[-1, :] *= 1.0
            k[:, 0] *= 0.95
            k[:, -1] *= 0.95
        return k * 1.04
    if f.H >= 3:
        k[0, :] *= 1.0 + 0.08 * strength
        k[-1, :] *= 1.0 - 0.14 * strength
        if f.H >= 6:
            k[-2, :] *= 1.0 - 0.05 * strength
    if f.W >= 3:
        k[:, 0] *= 1.0 - 0.06 * strength
        k[:, -1] *= 1.0 - 0.06 * strength
    return k


def quant(k, step=0.04):
    return np.round(k / step) * step


# ------------------------------------------------------------------------------------------- patterns
def pattern_mask(name, f, mat):
    """One-texel accent motifs on a face. Returns (mask, strong) bool arrays."""
    W, H, u, v = f.W, f.H, f.u, f.v
    m = np.zeros((H, W), bool)
    hm = hashmap(H, W, f.seed)
    if name in (None, '', 'kimono', 'seam'):
        return m
    if name == 'band':
        c0, c1 = int(H * 0.38), max(int(H * 0.38) + 2, int(H * 0.62))
        m[c0:c1] = True
    elif name == 'stripes':
        m = (u // 2) % 3 == 0
    elif name == 'embroidery':
        if f.side and H >= 8:
            y0 = H - 5 if mat.get('trim') else H - 3
            band = (f.v >= y0 - 3) & (f.v < y0)
            diamond = (np.abs((u % 6) - 2.5) + np.abs((v - (y0 - 2)) % 4 - 1.5)) <= 1.6
            m = band & diamond
        m |= (u % 8 == 3) & (v % 8 == 3) & (hm < 0.6)
    elif name == 'stars':
        m = hm < 0.025
        star = (hm < 0.008)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            m |= np.roll(np.roll(star, dy, 0), dx, 1)
    elif name == 'runes':
        cell = (u // 4, v // 5)
        bits = hashmap(H, W, f.seed + 7) < 0.45
        inband = (v % 10 >= 3) & (v % 10 <= 6) if H >= 10 else (v >= H // 2 - 1) & (v <= H // 2 + 1)
        m = inband & ((u % 4) != 3) & bits
    elif name == 'circuit':
        m = ((v % 6 == 2) & ((u + v // 6 * 3) % 10 < 7)) | ((u % 7 == 4) & (v % 6 >= 2)) & (hm < 0.85)
        m |= ((v % 6 == 2) & (u % 7 == 4))
    elif name == 'marks':
        # sparse slashes / chevrons (scars, tattoos, oil smears): one per 8x8 cell at most
        rng = np.random.default_rng(f.seed + 3)
        for cy in range(1, max(2, H - 3), 8):
            for cx in range(1, max(2, W - 3), 8):
                if rng.random() < 0.45:
                    continue
                ox, oy = cx + rng.integers(0, 4), cy + rng.integers(0, 4)
                kind = rng.integers(0, 2)
                for i in range(3):
                    y = oy + i
                    for x in ((ox + i,) if kind == 0 else (ox + i, ox + 4 - i)):
                        if 0 <= y < H and 0 <= x < W:
                            m[y, x] = True
    elif name == 'vine':
        y0 = (H * 0.5 + np.sin(u * 0.7 + f.seed % 7) * max(1.0, H * 0.18)).astype(int)
        m = v == y0
        leaf = ((u % 5 == 2) & ((v == y0 - 1) | (v == y0 + 1)))
        m |= leaf
    elif name == 'rings':
        m = (v % 5 == 1)
    elif name in ('gold_lines', 'filigree', 'trim'):
        if W >= 4 and H >= 4:
            m[1, 1:-1] = True
            m[-2, 1:-1] = True
            m[1:-1, 1] = True
            m[1:-1, -2] = True
        if name == 'gold_lines' and f.face == 'front' and W >= 6:
            m[:, W // 2] = True
        if name == 'filigree' and W >= 6 and H >= 6:
            m[2:4, 2:4] = True
            m[2:4, -4:-2] = True
            m[-4:-2, 2:4] = True
            m[-4:-2, -4:-2] = True
            m[H // 2, W // 2 - 1:W // 2 + 1] = True
    elif name == 'cross':
        if f.face in ('front', 'back') and W >= 5 and H >= 6 and abs(float(np.mean(f.P[..., 0]))) < 1.2:
            cx = W // 2
            m[int(H * 0.2):int(H * 0.8), cx - 1:cx + 1] = True
            y = int(H * 0.38)
            m[y:y + 2, max(0, cx - max(2, W // 4)):cx + max(2, W // 4)] = True
    elif name == 'dots':
        m = ((u % 4 == 1) & (v % 4 == 1)) | ((u % 4 == 3) & (v % 4 == 3))
    elif name == 'cracks':
        rng = np.random.default_rng(f.seed)
        for _ in range(max(1, (W * H) // 60)):
            x, y = rng.integers(0, W), rng.integers(0, H)
            for _ in range(rng.integers(3, 9)):
                if 0 <= x < W and 0 <= y < H:
                    m[y, x] = True
                x += rng.integers(-1, 2)
                y += 1 if rng.random() < 0.7 else 0
    elif name == 'chevron':
        m = ((v + np.abs(u - W // 2)) // 2) % 3 == 0
    elif name == 'dragon':
        cell_u, cell_v = u % 4, v % 3
        m = (cell_v == 2) & (cell_u != 0) | ((cell_v == 1) & ((cell_u == 0) | (cell_u == 3)))
        m &= ((v // 3) % 2 == 0)
    elif name == 'flame':
        if f.side:
            hgt = 2 + (2.5 + 2.5 * np.sin(u * 1.1 + f.seed % 5) + 1.5 * np.sin(u * 2.3)).astype(int)
            m = f.vb < hgt
    elif name == 'asanoha':
        m = ((u + v) % 6 == 0) | ((u - v) % 6 == 0)
    else:
        m = (hm < 0.03)
    return m


# ------------------------------------------------------------------------------------------- material painters
# (r113, the user: "テクスチャだいぶダサいし") a rig with `soft` set is painted as the good skins are: no dark ring round each box and no
# even stripes down it (the clothes read as barrel staves), but light from above, two or three folds that wander and fade,
# shadows that turn cool and lights that turn warm.
SOFT = False


def tint(base, k):
    """A colour under more or less light: shade cool, light warm (k per texel)."""
    b = np.clip(np.asarray(base, np.float32), 4, 255) / 255.0
    k = np.asarray(k, np.float32)[..., None]
    lo = b * np.concatenate([np.power(np.minimum(k, 1), e) for e in (1.22, 1.08, 0.86)], -1)
    hi = b + (np.array([1.0, 0.965, 0.89], np.float32) - b) * np.clip(k - 1, 0, 1) * 1.15
    return np.clip(np.where(k <= 1, lo, hi) * 255.0, 0, 255)


def soft_k(f, info, mat, folds=True):
    """Light over one face: from above, falling off to the hem; folds that wander."""
    H, W = f.H, f.W
    k = np.ones((H, W), np.float32)
    if mat.get('flat'): return k
    if f.face == 'top': return k * 1.14
    if f.face == 'bottom': return k * 0.7
    v = f.v / max(1, H - 1)
    chain = info.get('t_lo') is not None
    k *= {'front': 1.03, 'back': 0.95, 'left': 0.93, 'right': 0.93}.get(f.face, 1.0)
    if not chain and H >= 4:
        k *= 1.07 - 0.2 * v ** 1.3
        k[0] *= 1.07; k[-1] *= 0.86
    if W >= 5 and not chain:
        k[:, 0] *= 0.93; k[:, -1] *= 0.9; k[:, 1] *= 1.03
    if folds and H >= 7 and W >= 5 and not mat.get('stiff') and not mat.get('plain'):
        rng = np.random.default_rng(f.seed ^ 0x50f7)
        loose = info.get('folds') or info.get('pleats') or info.get('hem') or H > 14
        pale = float(np.dot(C(mat['color']), (0.299, 0.587, 0.114))) > 175
        n = max(1, int(round(W / (7.0 if loose else 10.0))))
        for i in range(n):
            x0 = (i + 0.5 + rng.uniform(-0.3, 0.3)) * W / n; sl = rng.uniform(-0.22, 0.22); ph = rng.uniform(0, 6.3); a = rng.uniform(0.13, 0.2) * (0.6 if pale else 1.0)
            x = x0 + sl * (f.v - H * 0.5) + np.sin(f.v * 0.33 + ph) * 0.8
            grow = np.clip(v * 1.5 - 0.1, 0.0, 1.0) if loose else np.clip(1 - np.abs(v - 0.62) * 2.6, 0, 1)
            d = f.u - x
            k *= 1 - a * grow * np.exp(-(d / 0.8) ** 2)
            k *= 1 + a * 0.75 * grow * np.exp(-((d - 1.7) / 0.9) ** 2)
        if not loose:                                             # a sleeve's or a leg's creases at the bend
            for i in range(2):
                y = H * (0.72 + 0.13 * i) + (f.u - W / 2) * rng.choice([-0.35, 0.35])
                k *= 1 - 0.13 * np.exp(-((f.v - y) / 0.6) ** 2) * (np.abs(f.u - W * rng.uniform(0.3, 0.7)) < W * 0.36)
    return np.round(k / 0.06) * 0.06                            # (r113, Iron's Spells' robes) broad patches of few tones, no grain


GLYPH = {
    'cross': ('..#..', '..#..', '#####', '..#..', '..#..', '..#..', '..#..'), 'star': ('...#...', '...#...', '..###..', '#######', '..###..', '...#...', '...#...'),
    'bloom': ('...#...', '..#.#..', '.#.#.#.', '#.###.#', '.#.#.#.', '..#.#..', '...#...'), 'moon': ('..###..', '.##....', '##.....', '##.....', '##.....', '.##....', '..###..'),
    'leaf': ('....##.', '..####.', '.#####.', '.###.#.', '##.###.', '.#.....', '#......'), 'flame': ('...#...', '..##...', '..###..', '.#####.', '.##.##.', '.#...#.', '..###..'),
    'gear': ('.#.#.#.', '#######', '.##.##.', '##...##', '.##.##.', '#######', '.#.#.#.'), 'key': ('.###.', '#...#', '.###.', '..#..', '..#..', '..##.', '..#..', '..##.'),
    'cap': ('..###..', '.#####.', '#######', '#.#.#.#', '..###..', '..###..', '..###..'), 'note': ('...##', '...#.#', '...#..', '...#..', '.###..', '####..', '.##...'),
    'sword': ('...#...', '...#...', '...#...', '...#...', '.#####.', '...#...', '...#...'), 'drop': ('...#...', '...#...', '..###..', '.#####.', '.#####.', '.#####.', '..###..'),
    'paw': ('.#...#.', '##.#.##', '...#...', '.#####.', '#######', '.##.##.'), 'wheat': ('...#...', '.#.#.#.', '.#####.', '.#.#.#.', '.#####.', '...#...', '...#...'),
    'hammer': ('.#####.', '.######', '.#####.', '...#...', '...#...', '...#...', '...#...'), 'coin': ('..###..', '.#...#.', '#..#..#', '#.###.#', '#..#..#', '.#...#.', '..###..'),
    'fish': ('.......', '..###.#', '.######', '####.##', '.######', '..###.#'), 'bee': ('.#...#.', '#######', '.#.#.#.', '..###..', '..#.#..', '..###..', '...#...'),
    'wing': ('#......', '##....#', '###..##', '#######', '.#####.', '..###..'), 'eye': ('...#...', '..###..', '.#...#.', '#..#..#', '.#...#.', '..###..', '...#...'),
    'lamp': ('..###..', '.#...#.', '#######', '#..#..#', '#.###.#', '#######', '.#...#.'), 'fan': ('#..#..#', '#.###.#', '#######', '.#####.', '..###..', '...#...'),
    'rune': ('#####', '#...#', '#.###', '#.#..', '###.#', '....#', '#####'), 'crown': ('#..#..#', '##.#.##', '#######', '#######', '.......', '#######'),
    'dream': ('...#...', '..#.#..', '.#...#.', '#..#..#', '.#...#.', '..#.#..', '...#...'), 'feather': ('.....##', '....###', '..####.', '.####..', '.###...', '.#.....', '#......'),
}


def hem_cut(shape, W, panel):
    """How much of the cloth's foot is cut away, column by column."""
    u = np.arange(W); d = np.abs(u - (W - 1) / 2) / max(1.0, (W - 1) / 2)
    if shape == 'point': return np.round(d * min(6, W * 0.5)).astype(int)
    if shape == 'swallow': return np.round((1 - d) * min(6, W * 0.5)).astype(int)
    if shape == 'step': return np.where(u < W / 2, 0, 3) if panel % 2 else np.where(u < W / 2, 3, 0)
    if shape == 'tatter': return np.random.default_rng(panel * 77 + W).integers(0, 6, W)
    return np.zeros(W, int)


def soft_cloth(mat, f, s, ctx):
    rgb, alpha, glow = soft_cloth0(mat, f, s, ctx)
    info = s.info; H, W = f.H, f.W
    shape = mat.get('hem_shape'); face = info.get('face', 'front')
    if not (shape or mat.get('glyph')) or face not in ('front', 'back') or W < 5 or H < 7: return rgb, alpha, glow
    acc = C(mat.get('frame_col') or mat.get('accent', '#caa050')); k = soft_k(f, info, mat)
    cut = hem_cut(shape, W, int(info.get('panel', 0)))[None, :] if info.get('hem') else np.zeros((1, W), int)
    vb = f.vb - cut
    if info.get('hem') and shape:
        alpha = np.where(vb < 0, 0.0, 1.0).astype(np.float32)
        base = tint(C(mat['color']), k); low = (vb >= 0) & (vb <= 6); rgb[low] = base[low]            # the straight border goes: this one follows the cut
        edge = acc if shape != 'tatter' else C(mat['color'])                                             # a torn hem has no gold left: it is dark and worn
        for lo, hi, q in ((0, 1, 0.8 if shape != 'tatter' else 0.5), (1, 2, 1.12 if shape != 'tatter' else 0.66)): m = (vb >= lo) & (vb < hi); rgb[m] = tint(edge, k * q)[m]
        m = vb == 2; rgb[m] = tint(C(mat['color']), k * 0.7)[m]
    if mat.get('frame') and shape != 'tatter':
        side = ((f.u == 0) | (f.u == W - 1)) & (vb >= 0); rgb[side] = tint(acc, k * 0.98)[side]
        side = ((f.u == 1) | (f.u == W - 2)) & (vb > 2); rgb[side] = tint(C(mat['color']), k * 0.8)[side]
    gl = GLYPH.get(mat.get('glyph'))
    if gl and (info.get('panel', 0) % 2 == 0 or mat.get('glyph_all')) and info.get('hem'):
        n = int(mat.get('glyph_scale', 1)); gh, gw = len(gl) * n, max(map(len, gl)) * n
        if W >= gw + 2 and H >= gh + 8:
            y0 = H - 1 - int(cut.min()) - 5 - gh - (int(cut.max() // 2) if shape == 'swallow' else 0); x0 = (W - gw) // 2; col = C(mat.get('glyph_col') or acc)
            for r, row in enumerate(gl):
                for q, ch in enumerate(row):
                    if ch == '#': rgb[y0 + r * n:y0 + r * n + n, x0 + q * n:x0 + q * n + n] = np.clip(col * (1.1 - 0.05 * r), 0, 255)
    return rgb, alpha, glow


def soft_cloth0(mat, f, s, ctx):
    info = s.info
    base = C(mat['color'])
    acc = C(mat.get('accent', '#%02x%02x%02x' % shade(mat['color'], 0.7)))
    k = soft_k(f, info, mat)
    rgb = tint(base, k)
    glow = None
    pat = mat.get('pattern')
    if pat and f.H >= 2 and f.W >= 2:
        pm = pattern_mask(pat, f, mat)
        if pm.any():
            rgb[pm] = tint(acc, k)[pm]
            if mat.get('pattern_glow'):
                glow = np.zeros((f.H, f.W, 4), np.float32); glow[pm, :3] = acc; glow[pm, 3] = 255 * float(mat.get('glow_amount', 0.8))
    tr = int(mat.get('trim', 0) or 0)
    if tr and f.side and (info.get('hem', False) or info.get('trim_here')) and f.H >= tr + 4:
        # the border: a rule, a band, a rule; the cloth in the band's shade above it
        w = min(3, tr)
        band = (f.vb >= 1) & (f.vb <= w)
        rgb[band] = tint(acc, k * 1.06)[band]
        rgb[f.vb == 0] = tint(acc, k * 0.66)[f.vb == 0]
        rgb[f.vb == w + 1] = tint(base, k * 0.72)[f.vb == w + 1]
        if w >= 2:
            m = (f.vb == w) & (f.u % 5 != 2)
            rgb[m] = tint(acc, k * 1.22)[m]
        if w >= 3:
            m = (f.vb == 2) & (f.u % 4 == 1)
            rgb[m] = tint(base, k * 0.85)[m]
    if mat.get('trim_top') and f.side and f.H >= 4:
        rgb[f.v < 2] = tint(acc, k * 1.05)[f.v < 2]
    if mat.get('seam') and f.face == 'front' and f.W >= 5:
        cx = f.W // 2
        rgb[:, cx] = tint(base, k[:, cx:cx + 1] * 0.74)[:, 0]
        for y in range(2, f.H - 1, 5): rgb[y, min(f.W - 1, cx + 1)] = tint(acc, np.full((1, 1), 1.25))[0, 0]
    e = int(mat.get('edges', 0) or 0)
    if e and f.face == 'front' and f.W >= 5 and f.side:
        band = (f.u < e) | (f.u >= f.W - e)
        rgb[band] = tint(acc, k * 1.05)[band]
    return rgb, None, glow


def m_cloth(mat, f, s, ctx):
    if SOFT and mat.get('type') == 'cloth':
        return soft_cloth(mat, f, s, ctx)
    base = C(mat['color'])
    k = edge_k(f, mat)
    info = s.info
    acc = C(mat.get('accent', '#%02x%02x%02x' % shade(mat['color'], 0.7)))
    glow = None
    # folds on skirts, robes and capes: alternating light / dark columns
    if info.get('folds') or info.get('pleats'):
        k = k * np.where(f.u % 4 == 0, 0.88, np.where(f.u % 4 == 2, 1.05, 1.0))
    # slow vertical gradient over tall faces (cloth hangs into shadow)
    if f.side and f.H >= 10 and not info.get('flat'):
        k = k * (1.03 - 0.08 * f.v / max(1, f.H - 1))
    if FINE and not mat.get('plain'):
        k = fine_k(k, f, mat, info)
    rgb = ramp(base, quant(k))
    # pattern
    pat = mat.get('pattern')
    pm = pattern_mask(pat, f, mat) if pat else np.zeros((f.H, f.W), bool)
    if pm.any():
        rgb[pm] = ramp(acc, quant(k[pm]))
        if mat.get('pattern_glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            glow[pm, :3] = acc
            glow[pm, 3] = 255 * float(mat.get('glow_amount', 0.8))
    # trims at the hem / cuffs / top
    tr = int(mat.get('trim', 0) or 0)
    if tr and f.side and (info.get('hem', False) or info.get('trim_here')) and f.H >= tr + 2:
        band = f.vb < tr
        rgb[band] = ramp(acc, quant(k[band]))
        line = f.vb == tr
        rgb[line] = ramp(acc, 1.25)
        if info.get('hem_cut') == 'scallop':
            pass
    if mat.get('trim_top') and f.side and f.H >= 4:
        rgb[f.v < 2] = ramp(acc, 1.0)
    if mat.get('seam') and f.face == 'front' and f.W >= 5:
        cx = f.W // 2
        rgb[:, cx] = ramp(base, 0.82)
        btn = (f.v % 4 == 2)
        rgb[btn[:, cx], cx] = ramp(acc, 1.1)
    alpha = None
    if FINE and not mat.get('plain'):
        rgb, alpha = fine_after(rgb, k, f, mat, info, acc)
    return rgb, alpha, glow


# (r94, the user: the gods after the pack's equipment, "凝ってるから") the pack's armour (Fantasy Armor, Iron's Spells,
# Epic Knights) is painted texel by texel: a three-tone grain, irregular folds with a dark crease and a lit ridge, a dark
# outline round every plate, double trims with a small motif, ragged hems. FINE paints cloth (and metal) that way.
FINE = True


def fine_k(k, f, mat, info):
    H, W = f.H, f.W
    hm = hashmap(H, W, f.seed ^ 0x5eed)
    k = k * np.where(hm < 0.16, 0.93, np.where(hm > 0.88, 1.05, 1.0))          # the grain: three tones
    if f.side and H >= 6 and W >= 3 and (info.get('folds') or info.get('pleats') or H >= 9) and not mat.get('stiff'):
        rng = np.random.default_rng(f.seed ^ 0xf01d)
        col = np.ones(W, np.float32)
        x = int(rng.integers(1, 3))
        while x < W - 1:
            col[x] = 0.84                                                       # a crease
            if x + 1 < W:
                col[x + 1] = 1.07                                               # its lit ridge
            x += int(rng.integers(3, 6))
        # the folds fade toward the top of the face (cloth gathers at its hem)
        t = np.clip(f.v / max(1, H - 1) * 1.4, 0.25, 1.0)
        k = k * (1.0 + (col[None, :] - 1.0) * t)
    if f.side and H >= 4 and W >= 4 and not info.get('t_lo'):
        ring = (f.u == 0) | (f.u == W - 1) | (f.v == 0) | (f.v == H - 1)
        k = np.where(ring, k * 0.8, k)                                         # the plate's dark outline
        inner = ((f.u == 1) | (f.v == 1)) & ~ring
        k = np.where(inner, k * 1.06, k)                                       # and its lit inner edge
    return k


def fine_after(rgb, k, f, mat, info, acc):
    H, W = f.H, f.W
    alpha = None
    tr = int(mat.get('trim', 0) or 0)
    if tr and f.side and (info.get('hem', False) or info.get('trim_here')) and H >= tr + 3:
        # a double trim: a dark rule outside, the accent band, a lit rule inside, a small motif along the band
        rgb[f.vb == 0] = ramp(acc, 0.62)
        rgb[f.vb == tr + 1] = ramp(acc, 0.7)
        mot = mat.get('motif')
        if mot is not None and tr >= 2:
            m = (f.vb == max(1, tr // 2 + 1)) & (f.u % 4 == 1)
            rgb[m] = C(mot)
    if mat.get('edges') and f.face == 'front' and W >= 5 and f.side:
        # the open robe's edges: a stripe of the accent down each side with a lit rule inside it
        e = int(mat.get('edges'))
        band = (f.u < e) | (f.u >= W - e)
        rgb[band] = ramp(acc, quant(k[band]))
        rgb[(f.u == e) | (f.u == W - e - 1)] = ramp(acc, 1.3)
    rag = mat.get('ragged')
    if rag and f.side and info.get('hem', False) and H >= 4:
        rng = np.random.default_rng(f.seed ^ 0x7a9)
        depth = rng.integers(0, int(rag) + 1, size=W)
        alpha = np.where(f.vb < depth[None, :], 0.0, 1.0).astype(np.float32)
    return rgb, alpha


def m_skin(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.6)
    rgb = ramp(base, quant(k))
    if SOFT:
        rgb = tint(base, soft_k(f, s.info, mat, folds=False) ** 0.75)
        if s.info.get('hand') and f.side and f.W >= 5 and f.H >= 4:          # the fingers
            for u in range(1, f.W - 1, 2): rgb[f.H // 2:, u] = tint(base, np.full((f.H - f.H // 2, 1), 0.82))[:, 0]
    glow = None
    pat = mat.get('pattern')
    if pat:
        pm = pattern_mask(pat, f, mat)
        acc = C(mat.get('accent', '#a03040'))
        rgb[pm] = acc
        if mat.get('pattern_glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            glow[pm, :3] = acc
            glow[pm, 3] = 230
    return rgb, None, glow


def along_t(f, s):
    """Position along a strand / horn / tail for each texel (0 root .. 1 tip)."""
    info = s.info
    t0, t1 = info.get('t_lo'), info.get('t_hi')
    mt0, mt1 = s.mat.get('t0'), s.mat.get('t1')
    if t0 is None:
        t0, t1 = 0.0, 1.0
        if not f.side:
            return np.full((f.H, f.W), 1.0 if f.face == 'bottom' else 0.0)
    if not f.side:
        t = t1 if f.face == 'bottom' else t0
        tt = np.full((f.H, f.W), t)
    else:
        tt = t0 + (f.v + 0.5) / f.H * (t1 - t0)
    if mt0 is not None:
        tt = mt0 + tt * ((mt1 if mt1 is not None else 1.0) - mt0)
    return tt


def m_hair(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.7)
    if f.side:
        k = k * np.where(f.u % 3 == 0, 0.88, np.where(f.u % 3 == 2, 1.05, 1.0))
    else:
        k = k * 1.04
    rgb = ramp(base, quant(k))
    tip = mat.get('tip')
    if tip:
        t = along_t(f, s)
        w = np.clip((t - 0.55) / 0.45, 0, 1)
        w = np.round(w * 3) / 3
        rgb = rgb * (1 - w[..., None]) + ramp(C(tip), quant(k))[...] * w[..., None]
    if mat.get('shine', True) and f.side and s.info.get('shine_row') is not None:
        r = int(s.info['shine_row'] * f.H)
        hl = C(mix(mat['color'], '#ffffff', 0.45))
        for x in range(f.W):
            if (x + r) % 4 != 3 and 0 <= r < f.H:
                rgb[r, x] = hl
    return rgb, None, None


def soft_fur(mat, f, s, ctx):
    """Fur and beards in tufts: short locks of three tones, staggered row by row."""
    base = C(mat['color']); H, W = f.H, f.W
    row = f.v // 4; col = (f.u + row * 2) // 3
    k = np.array([1.0, 0.92, 1.07, 0.96], np.float32)[(col * 7 + row * 5 + f.seed) % 4] * np.where(f.v % 4 == 3, 0.88, 1.02)
    k = k * ({'top': 1.1, 'bottom': 0.72}.get(f.face, 1.0)) * (1.05 - 0.16 * f.v / max(1, H - 1))
    return tint(base, np.round(k / 0.05) * 0.05), None, None


def soft_hair(mat, f, s, ctx):
    """A tail or a braid, link by link: a light down its middle, darker edges, the tip's colour coming in."""
    base = C(mat['color']); H, W = f.H, f.W
    t = along_t(f, s) if s.info.get('t_lo') is not None else f.v / max(1, H - 1)
    tip = mat.get('tip')
    if tip is not None:
        z = np.round(np.clip((t - 0.5) / 0.5, 0, 1) * 4) / 4
        base = base * (1 - z[..., None]) + C(tip) * z[..., None]
    x = (f.u - (W - 1) / 2) / max(1, W / 2)
    k = (1.08 - 0.2 * x * x) * {'top': 1.1, 'bottom': 0.74}.get(f.face, 1.0) * np.where((f.u * 5 + f.seed) % 4 == 0, 0.9, 1.0) * (1.03 - 0.12 * t)
    return tint(base, np.round(k / 0.05) * 0.05), None, None


def soft_metal(mat, f, s, ctx):
    """Plate: light from above over a rounded belly, one slanting gleam, a bright upper edge, a dark lower one, a chased line inside."""
    H, W = f.H, f.W
    base = C(mat['color']); acc = C(mat.get('accent', '#%02x%02x%02x' % shade(mat['color'], 0.6)))
    k = np.full((H, W), {'top': 1.16, 'bottom': 0.62, 'front': 1.0, 'back': 0.92}.get(f.face, 0.9), np.float32)
    if s.info.get('t_lo') is not None and f.side:              # a link of a chain: no edges across it
        x = (f.u - (W - 1) / 2) / max(1, W / 2); k *= 1.1 - 0.24 * x * x - 0.08 * (f.u > W * 0.6)
    elif f.side:
        v = f.v / max(1, H - 1); x = (f.u - (W - 1) / 2) / max(1, W / 2)
        k *= 1.12 - 0.34 * v
        if W >= 5: k *= 1.05 - 0.16 * x * x
        if W >= 5 and H >= 4:
            d = f.u + f.v * 0.7 - W * 0.42
            k *= 1 + 0.26 * np.exp(-(d / 1.1) ** 2) + 0.12 * np.exp(-((d - 3) / 0.7) ** 2)
        if H >= 3: k[0] = 1.3; k[-1] = 0.56
        if W >= 6 and H >= 7 and not mat.get('plain'):
            ring = ((f.u == 2) | (f.u == W - 3) | (f.v == 2) | (f.v == H - 3)) & (f.u >= 2) & (f.u <= W - 3) & (f.v >= 2) & (f.v <= H - 3)
            k = np.where(ring, k * 0.8, k)
    k = np.round(k / 0.05) * 0.05
    rgb = tint(base, k)
    glow = None
    pat = mat.get('pattern')
    if pat and H >= 3 and W >= 3:
        if pat == 'scales':                                      # mail
            m = (f.u + (f.v // 2) % 2 * 2) % 4 == 0; rgb[m] = tint(base, k * 0.68)[m]
            m = ((f.u + (f.v // 2) % 2 * 2) % 4 == 2) & (f.v % 2 == 0); rgb[m] = tint(base, k * 1.2)[m]
        else:
            pm = pattern_mask(pat, f, mat); rgb[pm] = tint(acc, k)[pm]
            if mat.get('pattern_glow'):
                glow = np.zeros((H, W, 4), np.float32); glow[pm, :3] = acc; glow[pm, 3] = 255 * float(mat.get('glow_amount', 0.8))
    if mat.get('edge_glow'):
        glow = glow if glow is not None else np.zeros((H, W, 4), np.float32)
        e = np.zeros((H, W), bool); e[0] = e[-1] = True; e[:, 0] = e[:, -1] = True
        rgb[e] = C(mat['edge_glow']); glow[e, :3] = C(mat['edge_glow']); glow[e, 3] = 220
    return rgb, None, glow


def m_metal(mat, f, s, ctx):
    if SOFT:
        return soft_metal(mat, f, s, ctx)
    base = C(mat['color'])
    k = np.ones((f.H, f.W), np.float32)
    if f.face == 'bottom':
        k *= 0.7
    elif f.face == 'top':
        k *= 1.12
    if f.W >= 3 and f.H >= 3:
        k[0, :] *= 1.22
        k[:, 0] *= 1.12
        k[-1, :] *= 0.66
        k[:, -1] *= 0.78
        if f.H >= 6:
            k[-2, 1:-1] *= 0.9
    # a soft diagonal sheen across larger plates
    if f.W >= 6 and f.H >= 6 and f.side:
        d = (f.u + f.v) % (f.W + f.H)
        k = k * np.where((d >= f.W * 0.35) & (d < f.W * 0.35 + 2), 1.12, 1.0)
    rgb = ramp(base, quant(k, 0.05))
    glow = None
    acc = C(mat.get('accent', '#%02x%02x%02x' % shade(mat['color'], 0.6)))
    pat = mat.get('pattern')
    if pat:
        pm = pattern_mask(pat, f, mat)
        rgb[pm] = ramp(acc, quant(k[pm]))
        if mat.get('pattern_glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            glow[pm, :3] = acc
            glow[pm, 3] = 255 * float(mat.get('glow_amount', 0.8))
    if mat.get('rivets') and f.W >= 5 and f.H >= 5:
        for (y, x) in ((1, 1), (1, f.W - 2), (f.H - 2, 1), (f.H - 2, f.W - 2)):
            rgb[y, x] = ramp(base, 1.35)
            if y + 1 < f.H:
                rgb[y + 1, x] = ramp(base, 0.62)
    eg = mat.get('edge_glow')
    if eg:
        glow = glow if glow is not None else np.zeros((f.H, f.W, 4), np.float32)
        e = np.zeros((f.H, f.W), bool)
        e[0, :] = e[-1, :] = True
        e[:, 0] = e[:, -1] = True
        rgb[e] = C(eg)
        glow[e, :3] = C(eg)
        glow[e, 3] = 220
    return rgb, None, glow


def m_gem(mat, f, s, ctx):
    base = C(mat['color'])
    W, H = f.W, f.H
    k = np.where(f.u * H < (W - f.v) * W * 0.9, 1.18, 0.82).astype(np.float32) if W > 1 and H > 1 else np.ones((H, W), np.float32)
    if f.face == 'bottom':
        k *= 0.75
    if W >= 3 and H >= 3:
        k[-1, :] *= 0.8
        k[:, -1] *= 0.85
    rgb = ramp(base, quant(k, 0.06))
    if W >= 2 and H >= 2:
        rgb[min(1, H - 1), min(1, W - 1)] = C(mix(mat['color'], '#ffffff', 0.85))
    glow = None
    if mat.get('glow', True):
        glow = np.zeros((H, W, 4), np.float32)
        glow[..., :3] = rgb
        glow[..., 3] = 255 * float(mat.get('glow_amount', 0.55))
    return rgb, None, glow


def m_horn(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.8)
    t = along_t(f, s)
    if f.side:
        k = k * np.where(f.v % 3 == 2, 0.86, 1.0)
    rgb = ramp(base, quant(k))
    glow = None
    tip = mat.get('tip')
    if tip:
        w = np.clip((t - 0.5) / 0.5, 0, 1)
        w = np.round(w * 3) / 3
        rgb = rgb * (1 - w[..., None]) + ramp(C(tip), quant(k)) * w[..., None]
        if mat.get('glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            gm = w > 0.5
            glow[gm, :3] = C(tip)
            glow[gm, 3] = 255 * np.clip(w[gm], 0, 1)
    return rgb, None, glow


def m_scale(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.7)
    cu = (f.u + (f.v // 3) % 2 * 2) % 4
    cv = f.v % 3
    k = k * np.where(cv == 2, 0.8, np.where((cv == 0) & (cu == 1), 1.15, 1.0))
    k = k * np.where((cu == 0) & (cv == 1), 0.88, 1.0)
    rgb = ramp(base, quant(k))
    glow = None
    pat = mat.get('pattern')
    if pat:
        pm = pattern_mask(pat, f, mat)
        acc = C(mat.get('accent', '#ffffff'))
        rgb[pm] = acc
        if mat.get('pattern_glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            glow[pm, :3] = acc
            glow[pm, 3] = 230
    return rgb, None, glow


def m_fur(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.6)
    hm = hashmap(f.H, f.W, f.seed)
    streak = ((f.u + (f.v // 2)) % 3 == 0) & (hm < 0.7)
    k = k * np.where(streak, 0.86, np.where(hm > 0.9, 1.08, 1.0))
    rgb = ramp(base, quant(k))
    tip = mat.get('tip')
    if tip and f.side:
        tipz = f.vb < max(1, f.H // 4)
        rgb[tipz] = ramp(C(tip), quant(k[tipz]))
    return rgb, None, None


def m_feather(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.7)
    k = k * np.where((f.u + f.v) % 3 == 0, 0.9, 1.0)
    rgb = ramp(base, quant(k))
    tip = mat.get('tip')
    glow = None
    if tip and f.side:
        tz = f.vb < max(1, f.H // 3)
        rgb[tz] = ramp(C(tip), quant(k[tz]))
        if mat.get('glow'):
            glow = np.zeros((f.H, f.W, 4), np.float32)
            glow[tz, :3] = C(tip)
            glow[tz, 3] = 200
    return rgb, None, glow


def m_membrane(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.6) * 0.95
    vein = ((f.u + f.v // 2) % 7 == 0)
    rgb = ramp(base, quant(k))
    glow = None
    acc = mat.get('accent')
    if acc:
        rgb[vein] = C(acc)
        glow = np.zeros((f.H, f.W, 4), np.float32)
        glow[vein, :3] = C(acc)
        glow[vein, 3] = 140
    else:
        rgb[vein] = ramp(base, 0.75)
    return rgb, None, glow


def m_energy(mat, f, s, ctx):
    base = C(mat['color'])
    k = np.ones((f.H, f.W), np.float32) * 1.05
    if f.W >= 3 and f.H >= 3:
        k[0, :] = k[-1, :] = 0.88
        k[:, 0] = k[:, -1] = 0.88
    rgb = ramp(base, k)
    core = ((f.u == f.W // 2) | (f.v == f.H // 2)) & (f.W >= 3) & (f.H >= 3)
    rgb[core] = C(mix(mat['color'], '#ffffff', 0.55))
    glow = np.zeros((f.H, f.W, 4), np.float32)
    glow[..., :3] = rgb
    glow[..., 3] = 255 * float(mat.get('glow_amount', 0.9))
    a = None
    if mat.get('alpha') is not None:
        a0 = mat['alpha'] / 255.0 if mat['alpha'] > 1 else mat['alpha']
        a = np.full((f.H, f.W), a0, np.float32)
    return rgb, a, glow


def m_ring(mat, f, s, ctx):
    base = C(mat['color'])
    rgb = np.tile(base, (f.H, f.W, 1)).astype(np.float32)
    if f.H >= 3 and f.side:
        rgb[f.H // 2] = C(mix(mat['color'], '#ffffff', 0.6))
        rgb[0] = ramp(base, 0.85)
        rgb[-1] = ramp(base, 0.85)
    glow = np.zeros((f.H, f.W, 4), np.float32)
    glow[..., :3] = rgb
    glow[..., 3] = 255
    return rgb, None, glow


def m_void(mat, f, s, ctx):
    base = C(shade(mat['color'], 0.3) if lum(mat['color']) > 0.25 else mat['color'])
    rgb = ramp(base, quant(edge_k(f, mat, 0.5)))
    hm = hashmap(f.H, f.W, f.seed)
    sp = hm < 0.04
    rgb[sp] = C(mix(mat['color'], '#ffffff', 0.6))
    glow = np.zeros((f.H, f.W, 4), np.float32)
    glow[sp, :3] = rgb[sp]
    glow[sp, 3] = 255
    return rgb, None, glow


def m_wood(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.7)
    if f.side:
        g = (f.u + (np.sin(f.v * 0.5 + f.seed % 5) * 1.2).astype(int)) % 4
        k = k * np.where(g == 0, 0.86, np.where(g == 2, 1.06, 1.0))
    else:
        r = np.hypot(f.u - f.W / 2, f.v - f.H / 2).astype(int)
        k = k * np.where(r % 2 == 0, 0.9, 1.04)
    rgb = ramp(base, quant(k))
    return rgb, None, None


def m_leaf(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.7)
    cell = ((f.u // 3) + (f.v // 3)) % 2
    k = k * np.where(cell == 0, 1.0, 0.9)
    k = k * np.where((f.u % 3 == 1) & (f.v % 3 == 1), 1.15, 1.0)
    rgb = ramp(base, quant(k))
    glow = None
    fl = mat.get('flowers')
    if fl:
        hm = hashmap(f.H, f.W, f.seed)
        cols = fl if isinstance(fl, (list, tuple)) else [fl]
        for i, c in enumerate(cols):
            m = (hm >= 0.03 * i) & (hm < 0.03 * (i + 1))
            rgb[m] = C(c)
            if mat.get('flower_glow'):
                glow = glow if glow is not None else np.zeros((f.H, f.W, 4), np.float32)
                glow[m, :3] = C(c)
                glow[m, 3] = 220
    return rgb, None, glow


def m_rock(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.9)
    hm = hashmap(max(1, f.H // 2 + 1), max(1, f.W // 2 + 1), f.seed)
    blk = hm[(f.v // 2), (f.u // 2)]
    k = k * np.where(blk < 0.25, 0.88, np.where(blk > 0.8, 1.08, 1.0))
    rgb = ramp(base, quant(k))
    glow = None
    pm = pattern_mask('cracks', f, mat)
    acc = mat.get('accent')
    if acc and mat.get('pattern_glow'):
        rgb[pm] = C(acc)
        glow = np.zeros((f.H, f.W, 4), np.float32)
        glow[pm, :3] = C(acc)
        glow[pm, 3] = 230
    else:
        rgb[pm] = ramp(base, 0.7)
    top = mat.get('top')
    if top and f.face == 'top':
        rgb[:] = ramp(C(top), quant(edge_k(f, mat, 0.5)))
    elif top and f.side and f.H >= 4:
        rgb[f.v < 2] = ramp(C(top), 1.0)
    return rgb, None, glow


def m_rainbow(mat, f, s, ctx):
    import colorsys
    P = ctx['P']
    hue = ((P[..., 1] * 0.06 + P[..., 0] * 0.03) % 1.0)
    hue = np.round(hue * 8) / 8
    rgb = np.zeros((f.H, f.W, 3), np.float32)
    for hv in np.unique(hue):
        r, g, b = colorsys.hsv_to_rgb(float(hv), 0.55, 1.0)
        rgb[hue == hv] = (r * 255, g * 255, b * 255)
    rgb = ramp(rgb, quant(edge_k(f, mat, 0.5))[..., None][..., 0])
    glow = np.zeros((f.H, f.W, 4), np.float32)
    glow[..., :3] = rgb
    glow[..., 3] = 200
    return rgb, None, glow


def m_slime(mat, f, s, ctx):
    base = C(mat['color'])
    k = edge_k(f, mat, 0.5)
    rgb = ramp(base, quant(k))
    if f.W >= 3 and f.H >= 3:
        rgb[1, 1] = C('#ffffff')
    a0 = mat.get('alpha', 190)
    a0 = a0 / 255.0 if a0 > 1 else a0
    glow = np.zeros((f.H, f.W, 4), np.float32)
    glow[..., :3] = rgb
    glow[..., 3] = 90
    return rgb, np.full((f.H, f.W), a0, np.float32), glow


def m_oilslick(mat, f, s, ctx):
    base = C(mat['color'])
    P = ctx['P']
    k = edge_k(f, mat, 0.6)
    rgb = ramp(base, quant(k))
    band = ((P[..., 1] * 0.7 + P[..., 0] * 0.35 + P[..., 2] * 0.3) % 9.0)
    hues = mat.get('hues') or ['#7a3ad0', '#2ab0c0']
    for i, c in enumerate(hues[:2]):
        m = (band >= i * 4.5) & (band < i * 4.5 + 0.5)
        rgb[m] = rgb[m] * 0.6 + C(c) * 0.4
    return rgb, None, None


def m_fallback(mat, f, s, ctx):
    """Exotic box painters of paint.py at one texel per pixel, scaled up (decals, fins, planes, eyes, teeth...)."""
    import paint as PT
    wpx, hpx = s.info.get('px', (f.W / f.td, f.H / f.td))
    w1, h1 = max(1, int(round(wpx))), max(1, int(round(hpx)))
    fn = PT.PAINTERS.get(mat['type'], PT.PAINTERS.get('simple'))
    rgb, alpha, g = fn(mat, f.face, w1, h1, s.info.get('cube'), np.random.default_rng(f.seed))
    yi = np.minimum((np.arange(f.H) * h1 / f.H).astype(int), h1 - 1)
    xi = np.minimum((np.arange(f.W) * w1 / f.W).astype(int), w1 - 1)
    rgb = np.asarray(rgb, np.float32)[yi][:, xi]
    # strip the vanilla-style jitter: snap to the 4 most common colours of the face
    rgb = posterize(rgb)
    alpha = None if alpha is None else np.asarray(alpha, np.float32)[yi][:, xi]
    if g is not None:
        g = np.asarray(g, np.float32)[yi][:, xi]
    if mat.get('glow') is True and g is None:
        g = np.zeros((f.H, f.W, 4), np.float32)
        g[..., :3] = rgb
        g[..., 3] = 255
    return rgb, alpha, g


def posterize(rgb, n=6):
    q = (np.round(rgb / 12) * 12).reshape(-1, 3)
    cols, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
    if len(cols) <= n:
        return q.reshape(rgb.shape)
    keep = cols[np.argsort(-cnt)[:n]]
    d = ((q[:, None, :] - keep[None, :, :]) ** 2).sum(-1)
    return keep[np.argmin(d, 1)].reshape(rgb.shape)


# ------------------------------------------------------------------------------------------- head / hair shell
def m_head(mat, f, s, ctx):
    spec = mat.get('face', {})
    skin, hair, build = mat['color'], mat.get('hair', '#3a2a24'), mat.get('build', 'woman')
    bangs = mat.get('bangs', 'bangs')
    if f.face == 'front':
        rgb, glow = FACES.face(spec, skin, hair, build, bangs)
    else:
        rgb, glow = FACES.head_side(f.face, skin, hair), None
    return fit(rgb, f), None, (fit(glow, f) if glow is not None else None)


def m_blink(mat, f, s, ctx):
    spec = mat.get('face', {})
    rgba = FACES.lids(spec, mat['color'], mat.get('hair', '#3a2a24'), mat.get('build', 'woman'))
    rgba = fit(rgba, f)
    return rgba[..., :3], rgba[..., 3] / 255.0, None


def m_hair_shell(mat, f, s, ctx):
    rgba = FACES.shell(f.face, mat['color'], mat.get('bangs', 'bangs'), mat.get('long', True), mat.get('back', True),
                    mat.get('ears_open', False), mat.get('man', False), mat.get('shine', True), mat.get('tip_shell'))
    rgba = fit(rgba, f)
    return rgba[..., :3], rgba[..., 3] / 255.0, None


def fit(img, f):
    if img is None:
        return None
    h, w = img.shape[:2]
    if (h, w) == (f.H, f.W):
        return img.astype(np.float32)
    yi = np.minimum((np.arange(f.H) * h / f.H).astype(int), h - 1)
    xi = np.minimum((np.arange(f.W) * w / f.W).astype(int), w - 1)
    return img[yi][:, xi].astype(np.float32)


PAINTERS = {
    'cloth': m_cloth, 'skin': m_skin, 'hair': m_hair, 'metal': m_metal, 'gem': m_gem, 'horn': m_horn, 'scale': m_scale,
    'fur': m_fur, 'feather': m_feather, 'membrane': m_membrane, 'energy': m_energy, 'ring': m_ring, 'void': m_void,
    'wood': m_wood, 'wood2': m_wood, 'leaf': m_leaf, 'leaf2': m_leaf, 'rock': m_rock, 'rainbow': m_rainbow, 'slime': m_slime,
    'oilslick': m_oilslick, 'head': m_head, 'blink': m_blink, 'hair_shell': m_hair_shell, 'simple': m_skin, 'bone': m_skin,
}


def paint_surf(s, ctx):
    mat = s.mat or {'type': 'simple', 'color': '#888888'}
    if s.kind == 'relief' and 'rgba' in s.info:
        rgba = s.info['rgba'].astype(np.float32)
        glow = None
        gsrc = s.info.get('glowsrc')
        if gsrc is not None and s.info.get('emis') is not None and s.info['emis'].any():
            glow = np.zeros(rgba.shape[:2] + (4,), np.float32)
            em = s.info['emis']
            glow[em, :3] = rgba[em, :3]
            glow[em, 3] = 255
        return rgba[..., :3], rgba[..., 3] / 255.0, glow
    f = F(s, ctx)
    fn = PAINTERS.get(mat.get('type'), m_fallback)
    if SOFT:                                                  # (gaiapaint lays its own painters over these for the rest)
        fn = {'cloth': soft_cloth, 'metal': soft_metal, 'skin': m_skin, 'fur': soft_fur, 'hair': soft_hair}.get(mat.get('type'), fn)
    rgb, alpha, glow = fn(mat, f, s, ctx)
    if SOFT and mat.get('type') == 'gem' and max(f.W, f.H) <= 4:          # a stud's stone is a stone: small lit squares read as holes of light
        glow = None; mat = dict(mat, glow=None); rgb = np.asarray(rgb, np.float32) * 0.9
    rgb = np.asarray(rgb, np.float32)
    rgb, alpha = details(rgb, alpha, f, s, ctx)
    # contact shadow from the volumetric occlusion, in two crisp steps
    if s.info.get('ao', True) and mat.get('type') not in ('head', 'blink', 'hair_shell', 'energy', 'ring', 'eye', 'gel') and ctx.get('ao') is not None:
        a = ctx['ao']
        k = np.where(a < 0.62, 0.8, np.where(a < 0.8, 0.9, 1.0)).astype(np.float32)
        rgb = ramp(rgb, k)
    if getattr(s.bone.rig, 'snap', False) and mat.get('type') not in NO_SNAP:
        rgb = snap(rgb, mat)
    if mat.get('glow') is True and glow is None and mat.get('type') not in ('gem', 'horn', 'feather'):
        glow = np.zeros((f.H, f.W, 4), np.float32)
        glow[..., :3] = rgb
        glow[..., 3] = 255 * float(mat.get('glow_amount', 1.0))
    if mat.get('alpha') is not None and mat.get('type') not in ('slime', 'energy', 'gel'):
        a0 = mat['alpha'] / 255.0 if mat['alpha'] > 1 else mat['alpha']
        alpha = (np.ones((f.H, f.W), np.float32) if alpha is None else alpha) * a0
    return rgb, alpha, glow


# ------------------------------------------------------------------------------------------- palette snapping
# The reference boss mods (L_Ender's Cataclysm, Alex's Caves, Legendary Monsters) paint a boss with 17-90 colours in
# all; OROR's painters made 250-960 through gradients, noise and occlusion. A rig with `snap` set has every texel
# put on its material's own ramp: six shades of each base colour, three of each accent, so parts read as flat,
# deliberate pixel art.
NO_SNAP = ('eye', 'energy', 'rainbow', 'gel', 'ring', 'head', 'blink', 'hair_shell')
SNAP_KEYS = ('color', 'belly', 'accent', 'tip', 'mark', 'edge', 'spots', 'star', 'lid', 'tongue', 'flowers', 'top', 'ore', 'sclera',
             'vein', 'trim', 'pattern_colour', 'rim', 'sheen')
SNAP_LISTS = ('glints', 'bands', 'hues', 'stripes')
_palettes = {}


def _palette(mat):
    key = repr(sorted((k, str(v)) for k, v in mat.items() if k in SNAP_KEYS + SNAP_LISTS))
    pal = _palettes.get(key)
    if pal is None:
        cols = []
        base = mat.get('color')
        if isinstance(base, str):
            cols += [ramp(C(base), k) for k in (0.5, 0.62, 0.74, 0.86, 1.0, 1.12, 1.26, 1.42)]
        for k in SNAP_KEYS[1:]:
            v = mat.get(k)
            if isinstance(v, str) and v.startswith('#'):
                cols += [ramp(C(v), q) for q in (0.8, 1.0, 1.2)]
        for k in SNAP_LISTS:
            for v in mat.get(k) or ():
                if isinstance(v, str) and v.startswith('#'):
                    cols += [C(v), ramp(C(v), 1.25)]
        cols.append(C('#ffffff'))
        pal = np.unique(np.clip(np.asarray(cols, np.float32).reshape(-1, 3), 0, 255), axis=0)
        _palettes[key] = pal
    return pal


def snap(rgb, mat):
    pal = _palette(mat)
    flat = rgb.reshape(-1, 3)
    # weighted RGB distance (eyes are most sensitive to green, least to blue)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2 * np.array([0.3, 0.59, 0.11], np.float32)).sum(-1)
    return pal[d.argmin(1)].reshape(rgb.shape)


# ------------------------------------------------------------------------------------------- garment details
def details(rgb, alpha, f, s, ctx):
    info, mat = s.info, s.mat or {}
    P, Nn = ctx['P'], ctx['N']
    frontal = float(np.mean(Nn[..., 2])) < -0.7
    if info.get('torso') and frontal:
        x, y = P[..., 0], P[..., 1]
        top = info['neck_top']
        skin = C(info.get('skin', '#f0d0c0'))
        neck = info.get('neckline')
        if info.get('kimono'):
            acc = C(mat.get('accent', '#%02x%02x%02x' % shade(mat['color'], 0.7)))
            under = C(mix(mat.get('accent', '#ffffff'), '#ffffff', 0.6))
            Hc = max(1.0, info['waist'] - top)
            t = np.clip((y - top) / Hc, 0, 1)
            cw = info.get('chest_w', 7.0)
            xo = cw * 0.24 - t * (cw * 0.24 + 0.6)          # over band (wearer's left panel), runs to the viewer's left
            xu = -cw * 0.24 + t * (cw * 0.24 + 0.6)
            vee = (x > xu) & (x < xo)
            rgb[vee] = ramp(under, 1.0)
            rgb[vee & (y < top + 1.3) & (np.abs(x) < 0.9)] = skin
            bu = np.abs(x - xu) < 0.55
            bo = np.abs(x - xo) < 0.55
            rgb[bu & (x <= (xo + xu) / 2 + 0.6)] = ramp(acc, 0.9)
            rgb[bo] = ramp(acc, 1.05)
            edge = np.abs(x - xo - 0.55) < 0.26
            rgb[edge & (x > xu)] = ramp(acc, 0.7)
        elif neck == 'v':
            d = 2.6
            w = 1.7 * (1 - (y - top) / d)
            m = (np.abs(x) < w) & (y >= top - 1)
            rgb[m] = skin
            rim = (np.abs(np.abs(x) - w) < 0.3) & (y < top + d) & ~m
            rgb[rim] = ramp(C(mat['color']), 0.75)
        elif neck == 'round':
            m = (x / 1.8) ** 2 + ((y - top + 0.2) / 1.1) ** 2 < 1
            rgb[m] = skin
    if info.get('jacket') and f.face == 'front':
        x, y = P[..., 0], P[..., 1]
        a = np.ones((f.H, f.W), np.float32) if alpha is None else alpha
        a = np.where(np.abs(x) < 0.95, 0.0, a)
        alpha = a
    if mat.get('_hood_front'):
        x, y = P[..., 0], P[..., 1]
        a = np.ones((f.H, f.W), np.float32) if alpha is None else alpha
        ymin = y.min()
        a = np.where((np.abs(x) < 3.9) & (y > ymin + 1.0), 0.0, a)
        alpha = a
    if info.get('hem_cut') == 'jag' and f.side and f.H >= 4:
        a = np.ones((f.H, f.W), np.float32) if alpha is None else alpha
        depth = np.array([0, 1, 2, 1, 0, 1, 3, 1, 0, 2, 1, 0])[f.u % 12]
        a = np.where(f.vb < depth, 0.0, a)
        alpha = a
    if info.get('hem_cut') == 'scallop' and f.side and f.H >= 4:
        a = np.ones((f.H, f.W), np.float32) if alpha is None else alpha
        cut = (f.vb == 0) & ((f.u % 4 == 0) | (f.u % 4 == 3)) | ((f.vb == 1) & (f.u % 4 == 0))
        a = np.where(cut, 0.0, a)
        alpha = a
    if info.get('inside'):
        rgb = ramp(rgb, 0.8)
    return rgb, alpha
