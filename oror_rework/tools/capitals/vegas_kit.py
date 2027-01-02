"""Tools for the city of play as Las Vegas builds (r118, the user: "不夜賭都だけどそんなんじゃなくてラスベガス参考にして作り直して"): towers over any plan with bays and lit windows, floors of rooms behind them, gaming floors, writing in lights, screens, domes, tracks.
Of the real place only the manner: long hotels thirty floors high over a low hall, washed in light from below, a line of light under the cornice; signs taller than houses; water, palms, cars; the desert at the end of every street."""
import math
import random

import numpy as np
from scipy import ndimage as nd

from kit3 import D, lamp, nm, sb, st
from vol3 import Vol, stand

WARM, COOL, PINK, GREEN, AMBER, ROSY = 'ochre_froglight[axis=y]', 'sea_lantern', 'pearlescent_froglight[axis=y]', 'verdant_froglight[axis=y]', 'shroomlight', 'redstone_lamp[lit=true]'
G = lambda c: c + '_stained_glass'
C = lambda c: c + '_concrete'
leaf = lambda k: '%s_leaves[distance=7,persistent=true,waterlogged=false]' % k


# ------------------------------------------------------------------------------------------------ plans
def box(V, x0, z0, x1, z1): return (V.x >= x0) & (V.x <= x1) & (V.z >= z0) & (V.z <= z1)
def disc(V, x, z, r, rz=None): return np.hypot(V.x - x, (V.z - z) * (r / rz if rz else 1)) <= r + .3
def arc(V, x, z, r, thick, a0, a1):
    """A slab bent about x, z: its middle at r, from a0 to a1 (degrees, 0 = +x, 90 = +z)."""
    q = np.hypot(V.x - x, V.z - z); t = (np.degrees(np.arctan2(V.z - z, V.x - x)) - a0) % 360; return (np.abs(q - r) <= thick / 2) & (t <= (a1 - a0) % 360)
def bar(V, x0, z0, x1, z1, w):
    """A slab from one point to another, w thick."""
    dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz); u = ((V.x - x0) * dx + (V.z - z0) * dz) / L; return (np.abs(-(V.x - x0) * dz + (V.z - z0) * dx) / L <= w / 2) & (u >= 0) & (u <= L)


def shell(M):
    """Of a plan: how deep each place lies in it, and what runs along the wall nearest to it (z where that wall looks along x)."""
    P = np.pad(M, 1); d, (iz, ix) = nd.distance_transform_cdt(P, 'chessboard', return_indices=True) if False else (nd.distance_transform_cdt(P, 'taxicab'), nd.distance_transform_edt(P, return_distances=False, return_indices=True)); f = nd.gaussian_filter(P.astype(np.float32), 2.2)
    gz, gx = np.gradient(f); ax = np.abs(gx) > np.abs(gz); az, axx = np.clip(iz, 0, P.shape[0] - 1), np.clip(ix, 0, P.shape[1] - 1); return d[1:-1, 1:-1], ax[az, axx][1:-1, 1:-1]


def bays(*rows):
    """A wall's pattern: for each floor's look a list of rows from below, each row a list of blocks along the wall."""
    return rows


def put(V, y, m, tab, u):
    """At that height along the mask: tab[u mod its length]."""
    if not V.y0 <= y < V.y0 + V.h: return
    t = np.array([V.id(s) if s else 0 for s in tab], np.uint16); L = V.a[y - V.y0]; v = t[(u % len(tab))]; k = m & (v > 0); L[k] = v[k]


def lit(pier, dark, light, n=8, w=2, share=3, floors=6, fh=4, sill=None, seed=0, band=None):
    """Bays of n: piers, and windows w wide each; so many in ten lit, in a pattern that comes again after so many floors. band: the row at the floor's own height."""
    r = random.Random(seed); out = []
    for f in range(floors):
        rows = [[band or pier] * n]
        for dy in range(1, fh): rows.append([pier] * n)
        for b in range(0, n - w + 1, w + (n - (n // (w + 1)) * w) // max(1, n // (w + 1))):
            on = r.random() * 10 < share
            for i in range(w):
                for dy in range(1, fh): rows[dy][(b + 1 + i) % n] = (sill if sill and dy == 1 else light if on else dark)
        out.append(rows)
    return out


def tower(V, M, y0, floors, skin, fh=4, rooms='hotel', slab='smooth_quartz', carpet='red', cornice=None, core=None, seed=0, roof='smooth_quartz', top=True, ribs=None):
    """Floors over a plan. skin: lit(...) or the like. -> the height of its roof."""
    d, ax = shell(M); u = np.where(ax, V.zi, V.xi); S = M & (d <= 1); I = M & (d > 1); n = len(skin); H = y0 + floors * fh
    for f in range(floors):
        y = y0 + f * fh; look = skin[f % n]; V.lay(y, I, slab)
        for dy in range(1, fh): V.lay(y + dy, I, 'air')
        for dy in range(fh): put(V, y + dy, S, look[dy % len(look)], u)
        if rooms == 'hotel':
            deep = int(min(9, max(5, d.max() - 2))); R = I & (d <= deep); V.lay(y + 1, I & (d == deep + 1), carpet + '_carpet'); w = I & (d == deep)
            for dy in range(1, fh): V.lay(y + dy, w & (u % 8 != 4 if dy < 3 else True), 'smooth_quartz'); V.lay(y + dy, R & (d < deep) & (u % 8 == 0), 'white_terracotta')
            V.lay(y + 1, R & (d < deep) & (u % 8 != 0), ['light_gray', 'cyan', 'orange', 'pink'][f % 4] + '_carpet'); V.lay(y + 1, R & (d >= deep - 3) & (d < deep - 1) & np.isin(u % 8, (1, 2)), 'white_wool'); V.lay(y + 1, R & (d == deep - 1) & (u % 8 == 1), 'dark_oak_planks'); V.lay(y + 1, R & (d == 3) & (u % 8 == 6), 'dark_oak_fence'); V.lay(y + 2, R & (d == 3) & (u % 8 == 6), lamp())
            V.lay(y + fh, I & (d == deep + 1) & (u % 8 == 4), COOL) if f < floors - 1 else None
        elif rooms: rooms(V, I, d, u, y, f, fh)
    if ribs:                                                            # what stands out of the wall: a rib every so many, its foot washed with light
        O = nd.binary_dilation(M, iterations=1) & ~M; _, bx = shell(nd.binary_dilation(M, iterations=1)); bu = np.where(bx, V.zi, V.xi); every, wide, what, light = ribs; w = O & (bu % every < wide)
        for y in range(y0, H): V.lay(y, w, what if (y - y0) % (fh * 6) or not light else light)
    if core:                                                            # a stair of ladders up through all of it
        x, z = core
        for y in range(y0 + 1, H): V.set(x, y, z, 'ladder[facing=south,waterlogged=false]'); V.set(x, y, z - 1, 'smooth_quartz'); V.set(x + 1, y, z, 'smooth_quartz') if y % fh > 2 else None
    if top:
        V.lay(H, M, roof); e = M & (d <= 1); V.lay(H + 1, e, slab)
        if cornice: O = nd.binary_dilation(M, iterations=1) & ~M; V.lay(H, O, cornice); V.lay(H + 1, O | e, slab); V.lay(H - 1, O, WARM); V.lay(H + 2, e & (u % 3 == 0), slab)
        k = M & (d >= 5) & (V.xi % 14 < 6) & (V.zi % 18 < 7); V.lay(H + 1, k, 'light_gray_concrete'); V.lay(H + 2, k, 'iron_block'); V.lay(H + 3, k & ((V.xi + V.zi) % 3 == 0), 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]')
    return H


# ------------------------------------------------------------------------------------------------ the halls below
def gaming(V, M, y, h, carpets=('red', 'yellow'), wood='dark_oak', glow=WARM, gold='gold_block', keep=None):
    """A gaming floor over a plan: figured carpet, columns, banks of machines with stools, tables of green cloth, a coffered ceiling full of light. y: the floor's own height."""
    d, ax = shell(M); I = M & (d > 2); x, z = V.xi, V.zi; V.lay(y, I, 'polished_blackstone')
    for q in range(1, h): V.lay(y + q, I, 'air')
    fig = ((x // 3 + z // 3) % 2 == 0) ^ (np.abs(((x + z) % 24) - 12) < 2) ^ (np.abs(((x - z) % 24) - 12) < 2); V.lay(y + 1, I & fig, carpets[0] + '_carpet'); V.lay(y + 1, I & ~fig, carpets[1] + '_carpet'); X, Z = x % 24, z % 20; way = (x % 48 < 5) | (z % 40 < 4); V.lay(y + 1, I & way, 'black_carpet'); V.lay(y, I & way, gold)
    free = I & (d > 4) & ~way
    if keep is not None: free &= ~keep
    # machines, back to back
    s = free & (X >= 7) & (X < 19) & np.isin(Z, (8, 9)); V.lay(y + 1, s, 'polished_blackstone'); V.lay(y + 2, s & (Z == 8) & (X % 2 == 0), 'observer[facing=north,powered=false]'); V.lay(y + 2, s & (Z == 8) & (X % 2 == 1), 'dispenser[facing=north,triggered=false]'); V.lay(y + 2, s & (Z == 9) & (X % 2 == 1), 'observer[facing=south,powered=false]'); V.lay(y + 2, s & (Z == 9) & (X % 2 == 0), 'dispenser[facing=south,triggered=false]')
    for i, b in enumerate((COOL, ROSY, PINK, GREEN)): V.lay(y + 3, s & ((X + Z * 3 + x // 24) % 4 == i), b)
    V.lay(y + 1, free & (X >= 7) & (X < 19) & (Z == 7) & (X % 2 == 0), st(wood + '_planks', 'north')); V.lay(y + 1, free & (X >= 7) & (X < 19) & (Z == 10) & (X % 2 == 1), st(wood + '_planks', 'south'))
    # tables
    t = free & (np.abs(X - 13) <= 2) & (np.abs(Z - 16) <= 1); V.lay(y + 1, t, wood + '_planks'); V.lay(y + 2, t, 'green_carpet'); V.lay(y + 2, t & (X == 12) & (Z == 16) & (x // 24 % 2 == 0), 'heavy_weighted_pressure_plate[power=0]'); w = t & (X > 12) & (x // 24 % 2 == 0); V.lay(y + 2, w & ((X + Z) % 2 == 0), 'red_carpet'); V.lay(y + 2, w & ((X + Z) % 2 == 1), 'black_carpet')   # (the wheel's tables have the red and black; the cards' are plain)
    V.lay(y + 1, free & np.isin(X, (11, 13, 15)) & (Z == 18), st(wood + '_planks', 'south')); V.lay(y + 1, free & np.isin(X, (12, 14)) & (Z == 14), st(wood + '_planks', 'north'))
    # columns; the ceiling
    c = I & (d > 4) & np.isin(X, (22, 23)) & np.isin(Z, (12, 13)); 
    for q in range(1, h): V.lay(y + q, c, 'quartz_pillar[axis=y]' if q not in (1, h - 1) else gold)
    V.lay(y + h, M, 'smooth_quartz'); V.lay(y + h, I & (x % 6 == 0) | I & (z % 6 == 0), wood + '_planks'); V.lay(y + h, I & (x % 6 == 3) & (z % 6 == 3), glow); g = I & (np.hypot(X - 13, Z - 9) < 3.3) & (d > 4)
    V.lay(y + h - 1, g, gold); V.lay(y + h - 1, g & (np.hypot(X - 13, Z - 9) < 2.4), glow); V.lay(y + h - 2, I & (X == 13) & (Z == 9) & (d > 4), 'end_rod[facing=down]')


def hall(V, M, y, h, wall, glass, gold='gold_block', arch=6, light=WARM, **kw):
    """The low hall a hotel stands on: walls with tall lit openings between piers, a cornice of light; a gaming floor within. -> its roof."""
    d, ax = shell(M); u = np.where(ax, V.zi, V.xi); S = M & (d <= 2); O = nd.binary_dilation(M, iterations=1) & ~M; gaming(V, M, y, h, **kw)
    for q in range(1, h + 2): V.lay(y + q, S, wall)
    for q in range(2, h - 2): k = np.abs(u % (arch * 2) - arch); w = arch - 2 - max(0, q - h + 5) * 1.1; V.lay(y + q, S & (k <= w), 'air'); V.lay(y + q, S & (d == 2) & (k <= w), glass if q % 4 else gold)
    V.lay(y + 1, O, 'polished_blackstone'); V.lay(y + h - 1, O, light); V.lay(y + h, O, gold); V.lay(y + h + 1, O, wall); V.lay(y + h + 1, M, 'smooth_quartz'); V.lay(y + h + 2, M & (d <= 1) & (u % 2 == 0), wall); return y + h + 1


def door(V, x, z, w, h, y, along='z', deep=5, frame='gold_block'):
    """A way in through whatever stands there: w wide, along the wall that runs that way."""
    for a in range(-w // 2, w // 2 + 1):
        for b in range(-deep, deep + 1):
            X, Z = (x + b, z + a) if along == 'z' else (x + a, z + b)
            for q in range(1, h + 1): V.set(X, y + q, Z, frame if (abs(a) == w // 2 or q == h) and abs(b) >= deep - 1 else 'air' if not (abs(a) == w // 2 or q == h) else frame)
            V.set(X, y, Z, 'red_concrete' if abs(a) < 2 else 'polished_blackstone')


def porch(V, x0, z0, x1, z1, y, h, roof='smooth_quartz', gold='gold_block', post='quartz_pillar[axis=y]', under=WARM, step=8):
    """The roof one drives under: on posts, its under side all lamps."""
    m = box(V, x0, z0, x1, z1); e = m & ~box(V, x0 + 1, z0 + 1, x1 - 1, z1 - 1); V.lay(y + h, m, roof); V.lay(y + h, m & (V.xi % 3 == 0) & (V.zi % 3 == 0), under); V.lay(y + h + 1, m, roof); V.lay(y + h + 1, e, gold); V.lay(y + h, e, under); V.lay(y + h + 2, e & ((V.xi + V.zi) % 2 == 0), gold)
    for x in range(x0 + 1, x1, step):
        for z in (z0 + 1, z1 - 1): [V.set(x, q, z, post if q > y + 1 else gold) for q in range(y + 1, y + h)]
    for z in range(z0 + 1, z1, step):
        for x in (x0 + 1, x1 - 1): [V.set(x, q, z, post if q > y + 1 else gold) for q in range(y + 1, y + h)]


# ------------------------------------------------------------------------------------------------ writing and pictures in light
_F = dict(zip('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!&.', ('3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E '
    '7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 00005F0000 3649552250 0060600000').split()))
def glyphs(text, bold=1):
    """Letters five by seven -> an array of rows, True where the letter is."""
    cols = []
    for ch in text:
        if ch == ' ': cols += [0, 0, 0]; continue
        h = _F[ch]; k = [int(h[q:q + 2], 16) for q in range(0, 10, 2)]; k = [q for q in k if q] if ch in '1I!.' else k; cols += k + [0]
    a = np.array([[(c >> r) & 1 for c in cols[:-1]] for r in range(7)], bool); return np.repeat(np.repeat(a, bold, 0), bold, 1)


def write(V, text, x, y, z, face, on, back=None, bold=1, pad=1, deep=1):
    """Letters in lights on a board, its middle at x, z, its foot at y; face: which way it looks. on: a block, or a list used letter by letter's height."""
    a = glyphs(text, bold); h, w = a.shape; dx, dz = dict(south=(1, 0), north=(-1, 0), east=(0, -1), west=(0, 1))[face]; ox, oz = dict(south=(0, 1), north=(0, -1), east=(1, 0), west=(-1, 0))[face]
    for r in range(-pad, h + pad):
        for c in range(-pad, w + pad):
            k = 0 <= r < h and 0 <= c < w and a[r, c]; q = c - w // 2; X, Y, Z = x + dx * q, y + h + pad - 1 - r, z + dz * q
            if back: V.set(X, Y, Z, back)
            if k and isinstance(on, str) and on[0] == '~': e = 1 if back else 0; V.set(X + ox * e, Y, Z + oz * e, COOL); V.set(X + ox * (e + 1), Y, Z + oz * (e + 1), G(on[1:]))     # a tube of colour: glass before a lamp
            elif k: V.set(X + ox * (1 if back else 0), Y, Z + oz * (1 if back else 0), on if isinstance(on, str) else on[(r * len(on)) // h])
    return w + 2 * pad, h + 2 * pad


def screen(V, x, y, z, w, h, face, pic, frame='polished_blackstone', back=COOL):
    """A picture in light: coloured glass before lamps. pic(u, v) from 0,0 at the lower left to 1,1 -> a colour."""
    dx, dz = dict(south=(1, 0), north=(-1, 0), east=(0, -1), west=(0, 1))[face]; ox, oz = dict(south=(0, 1), north=(0, -1), east=(1, 0), west=(-1, 0))[face]
    for i in range(-1, w + 1):
        for j in range(-1, h + 1):
            q = i - w // 2; X, Y, Z = x + dx * q, y + j, z + dz * q; e = i in (-1, w) or j in (-1, h); V.set(X - ox, Y, Z - oz, frame)
            if e: V.set(X, Y, Z, frame); V.set(X + ox, Y, Z + oz, frame if (i + j) % 2 else WARM)
            else: V.set(X, Y, Z, back); V.set(X + ox, Y, Z + oz, G(pic((i + .5) / w, (j + .5) / h)))


SUIT = {'S': ('0001000', '0011100', '0111110', '1111111', '1111111', '0101010', '0011100'), 'H': ('0110110', '1111111', '1111111', '1111111', '0111110', '0011100', '0001000'), 'D': ('0001000', '0011100', '0111110', '1111111', '0111110', '0011100', '0001000'), 'C': ('0011100', '0011100', '1101011', '1111111', '1101011', '0001000', '0011100')}
def pix(rows, u, v, x0, y0, x1, y1):
    """Whether a small picture laid from x0,y0 to x1,y1 of a board is there at u, v."""
    if not (x0 <= u < x1 and y0 <= v < y1): return False
    return rows[int((y1 - v) / (y1 - y0) * len(rows) - 1e-6)][int((u - x0) / (x1 - x0) * len(rows[0]))] == '1'
def spot_card(rank, suit, base='white'):
    ink = 'red' if suit in 'HD' else 'black'; a = [''.join('1' if q else '0' for q in r) for r in glyphs(rank)]
    return lambda u, v: ink if pix(a, u, v, .08, .70, .42, .95) or pix(SUIT[suit], u, v, .22, .16, .82, .62) else base
def rays(a='yellow', b='red', c='orange', n=16, cx=.5, cy=.45): return lambda u, v: (c if math.hypot(u - cx, v - cy) < .16 else (a if int((math.atan2(v - cy, u - cx) / math.pi + 1) * n / 2) % 2 else b))
def waves(*cs): return lambda u, v: cs[int((v * 1.3 + .16 * math.sin(u * 9) + u * .3) * len(cs) * 1.2) % len(cs)]


def dome(V, x, z, y, r, a, b=None, rib=None, h=None, hollow=True):
    """A dome from y up."""
    h = h or r; q = np.hypot(V.x - x, V.z - z); t = np.arctan2(V.z - z, V.x - x)
    for k in range(int(h) + 1): R = r * math.sqrt(max(0, 1 - (k / h) ** 2)); R2 = r * math.sqrt(max(0, 1 - ((k + 1.3) / h) ** 2)) if k + 1.3 < h else -1; m = (q <= R + .3) & (q > R2 - .4); V.lay(y + k, (q <= R - 1) & ~m, 'air') if hollow else None; V.lay(y + k, m, a); b and V.lay(y + k, m & (np.floor(t * 8 / math.pi) % 2 == 0), b); rib and V.lay(y + k, m & (np.abs((t * 4 / math.pi) % 1 - .5) < .06), rib)


def cone(V, x, z, y, r, h, a, b=None, tip=WARM):
    q = np.hypot(V.x - x, V.z - z); t = np.arctan2(V.z - z, V.x - x)
    for k in range(h): R = r * (1 - k / h); m = (q <= R + .3) & (q > R - 2); V.lay(y + k, m, a); b and V.lay(y + k, m & (np.floor(t * 8 / math.pi) % 2 == 0), b)
    V.set(round(x), y + h, round(z), tip)


def drum(V, x, z, r, y0, y1, wall, u=12, win=None, inside='air', step=5, band=None):
    """A round tower."""
    q = np.hypot(V.x - x, V.z - z); t = np.arctan2(V.z - z, V.x - x); V.rise(q <= r - 1, y0, y1, inside); S = (q <= r + .3) & (q > r - 1.2); V.rise(S, y0, y1, wall)
    for y in range(y0, y1 + 1):
        if win and (y - y0) % step in (2, 3): V.lay(y, S & (np.abs((t * u / (2 * math.pi)) % 1 - .5) * r * 2 * math.pi / u < .8), win)
        if band and (y - y0) % (step * 4) == 0: V.lay(y, S, band)


def track(V, pts, rail, foot=None, y0=1, every=9):
    """A roller coaster's way: through the points (closed), bent smoothly; posts under it."""
    from scipy.interpolate import splev, splprep
    P = np.array(pts + [pts[0]], float).T; t, _ = splprep(P, s=0, per=True); n = int(np.hypot(*np.diff(P[[0, 2]], axis=1)).sum() * 3 + np.abs(np.diff(P[1])).sum() * 3); X, Y, Z = splev(np.linspace(0, 1, n), t); A, _, B = splev(np.linspace(0, 1, n), t, der=1); last = 0
    for i in range(n):
        L = math.hypot(A[i], B[i]) or 1; nx, nz = -B[i] / L, A[i] / L
        for s, b in ((-1.2, rail), (1.2, rail), (0, 'light_gray_concrete' if i % 4 == 0 else None)):
            if b: V.set(round(X[i] + nx * s), round(Y[i]), round(Z[i] + nz * s), b)
        if foot and i - last > every * 3 and Y[i] > y0 + 2:
            last = i
            for y in range(y0, round(Y[i])):
                if V.get(round(X[i]), y, round(Z[i])) in (None, 'air'): V.set(round(X[i]), y, round(Z[i]), foot)


# ------------------------------------------------------------------------------------------------ small things
def palm(tall=8, seed=0):
    d = D(seed); r = random.Random(seed); x = 0
    d.set(0, 0, 0, 'grass_block[snowy=false]')
    for y in range(1, tall + 1): d.set(0, y, 0, 'stripped_jungle_log[axis=y]' if y % 3 else 'jungle_log[axis=y]')
    y = tall + 1; d.set(0, y, 0, leaf('jungle'))
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): d.set(a, y, b, leaf('jungle')); d.set(2 * a, y, 2 * b, leaf('jungle')); d.set(3 * a, y - 1, 3 * b, leaf('jungle')); d.set(3 * a, y - 2, 3 * b, leaf('jungle')) if r.random() < .6 else None
    for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): d.set(a, y, b, leaf('jungle')); d.set(2 * a, y - 1, 2 * b, leaf('jungle'))
    d.set(1, 1, 0, WARM); return d.done()


def car(colour, kind='sedan'):
    """Five by three: enough to be known for a car from a street's width."""
    d = D(1); b = C(colour) if kind != 'taxi' else 'yellow_concrete'
    L = 4 if kind == 'limo' else 2
    for x in range(-L, L + 1):
        for z in (-1, 0, 1): d.set(x, 1, z, b)
        if abs(x) < L: [d.set(x, 2, z, G('black') if (abs(x) == L - 1 or z) and kind != 'taxi' or z else b) for z in (-1, 0, 1)]
    for x in (-L + (L > 2), L - (L > 2)): [d.set(x, 1, z, 'black_concrete') for z in (-1, 1)] if False else None
    for z in (-1, 1): d.set(L, 1, z, 'sea_lantern'); d.set(-L, 1, z, 'redstone_block')
    if kind == 'taxi': d.set(0, 3, 0, WARM)
    return d.done()
