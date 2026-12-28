"""What stands between the great houses (r118): motels with their signs, chapels, rows of shops, garages, tables of parked cars, houses with pools; the old street under its roof of light; the sign at the edge of town."""
import math
import random

import numpy as np

from kit3 import D, lamp, sb, st
from vegas_kit import *  # noqa: F401,F403
from vegas_sites import stepped
from vol3 import Vol

GOLD, QZ, BLK = 'gold_block', 'smooth_quartz', 'polished_blackstone'


def solid(v):
    """A carved block as a drawing (for what is stood many times)."""
    d = D(1)
    for y, z, x in zip(*np.nonzero(v.a)): d.c[(int(x) + v.x0, int(y) + v.y0, int(z) + v.z0)] = v.pal[v.a[y, z, x]]
    d.be.update(v.be); return d.done()


def dtext(d, text, x, y, z, on, back=None, pad=1):
    """Letters on a board that looks south."""
    a = glyphs(text); h, w = a.shape
    for r in range(-pad, h + pad):
        for c in range(-pad, w + pad):
            k = 0 <= r < h and 0 <= c < w and a[r, c]; X, Y = x + c - w // 2, y + h + pad - 1 - r
            if back: d.set(X, Y, z, back)
            if k and on[0] == '~': d.set(X, Y, z + (1 if back else 0), COOL); d.set(X, Y, z + (2 if back else 1), G(on[1:]))
            elif k: d.set(X, Y, z + (1 if back else 0), on)
            if back and k:                                              # and the same from behind
                X = x - c + w // 2; d.set(X, Y, z - 1, COOL if on[0] == '~' else on); on[0] == '~' and d.set(X, Y, z - 2, G(on[1:]))
    return w + 2 * pad


def home(k):
    """A house of the plain: one floor or two, plastered, a low roof of tiles; a drive with a car, a yard of gravel, a pool lit from below."""
    d = D(k); r = random.Random(k); wall = ['smooth_sandstone', 'white_terracotta', 'light_gray_terracotta', 'orange_terracotta', 'pink_terracotta', 'yellow_terracotta', 'smooth_quartz', 'cut_sandstone'][k % 8]; roof = ['terracotta', 'brown_terracotta', 'red_terracotta', 'gray_terracotta'][k % 4]; W, two = 8, k % 3 == 1
    for x in range(-W - 1, W + 2):
        for z in range(-24, 1): d.set(x, 0, z, 'sand' if (x * 3 + z * 5) % 7 else 'smooth_sandstone')
    for x in range(3, 8):
        for z in range(-5, 1): d.set(x, 0, z, 'smooth_stone')
    h = 9 if two else 5; d.shell(-W, 1, -14, W, h, -5, wall); d.box(-W, 0, -14, W, 0, -5, 'oak_planks'); two and d.box(-W + 1, 5, -13, W - 1, 5, -6, 'oak_planks')
    for i in range(4 if two else 3): d.box(-W - 1 + i, h + 1 + i, -15 + i, W + 1 - i, h + 1 + i, -4 - i, roof); i and d.box(-W + i, h + 1 + i, -14 + i, W - i, h + 1 + i, -5 - i, roof)
    d.box(3, 1, -5, 7, 3, -5, 'white_concrete' if k % 2 else 'dark_oak_planks'); d.box(-1, 1, -5, 0, 2, -5, 'air'); d.set(-1, 1, -5, 'spruce_door[facing=north,half=lower,hinge=left,open=false,powered=false]'); d.set(-1, 2, -5, 'spruce_door[facing=north,half=upper,hinge=left,open=false,powered=false]'); d.set(0, 1, -5, wall); d.set(0, 2, -5, wall); d.set(-1, 3, -4, lamp())
    for f in ((0, 4) if two else (0,)):
        for x in (-6, -5, -4): d.set(x, 2 + f, -5, WARM if (k + f) % 3 else G('light_blue')); d.set(x, 3 + f, -5, WARM if (k + f) % 3 else G('light_blue'))
        for x in range(-6, 7, 3): d.set(x, 2 + f, -14, G('light_blue')); d.set(x + 1, 2 + f, -14, WARM if (x + k) % 2 else G('light_blue'))
        if f: [(d.set(x, 2 + f, -5, WARM), d.set(x, 3 + f, -5, WARM)) for x in (4, 5)]
    # inside: a sitting room, a table, a bed
    d.box(-7, 1, -12, -2, 1, -7, ['red', 'blue', 'green', 'orange'][k % 4] + '_carpet'); [d.set(x, 1, -7, st('spruce_planks', 'north')) for x in (-6, -5, -4)]; d.set(-5, 1, -10, 'jukebox[has_record=false]'); d.set(-3, 1, -13, 'bookshelf'); d.set(-4, 1, -13, 'bookshelf'); d.box(1, 1, -13, 1, h - 1 if not two else 4, -8, wall); d.box(1, 1, -9, 1, 2, -9, 'air'); d.box(4, 1, -13, 5, 1, -12, 'white_wool'); d.set(6, 1, -13, 'dark_oak_planks'); d.set(6, 2, -13, lamp()); d.set(-2, 4, -9, WARM); d.set(4, 4, -10, WARM)
    # the yard
    for x in range(-W - 1, W + 2): d.set(x, 1, -24, 'smooth_sandstone'); d.set(x, 2, -24, sb('smooth_sandstone'))
    for z in range(-24, -14): [(d.set(x, 1, z, 'smooth_sandstone'), d.set(x, 2, z, sb('smooth_sandstone'))) for x in (-W - 1, W + 1)]
    px = -5 if k % 2 else 0
    for x in range(px, px + 7):
        for z in range(-21, -17): e = x in (px, px + 6) and z in (-21, -18); d.set(x, 0, z, 'light_blue_concrete' if e else 'water[level=0]'); 
    for x in range(px + 1, px + 6, 2): d.set(x, -1, -20, COOL)
    q = palm(7 + k % 3); [d.set(a - 6, b, c - 2, s) for (a, b, c), s in q.c.items() if b]; r2 = r.choice([3, -7]); d.set(-3, 0, -2, 'sand'); d.box(-3, 1, -2, -3, 3, -2, 'cactus[age=0]'); d.set(-2, 1, -1, WARM) if False else None
    if k % 2 == 0: c = car(['red', 'white', 'blue', 'black', 'light_gray', 'lime'][k % 6]); [d.set(5 + b, y, -2 + a, s) for (a, y, b), s in _turn(c)]
    return d.done()


def _turn(q):
    """A drawing's places turned a quarter (x to z)."""
    from metro import turned
    memo = {}
    for (x, y, z), s in q.c.items():
        if s not in memo: memo[s] = turned(s, 1)
        yield (x, y, z), memo[s]


def motel(k):
    """Two floors of rooms about a court with a pool, and by the road a sign that can be read a mile off."""
    d = D(k); c = ['pink_terracotta', 'light_blue_terracotta', 'yellow_terracotta', 'lime_terracotta'][k % 4]; n = ['STARLITE', 'PALMS INN', 'DESERT 9', 'MOONRISE'][k % 4]; W = 25
    for x in range(-W, W + 1):
        for z in range(-30, 1): d.set(x, 0, z, 'gray_concrete' if z > -8 else 'smooth_stone')
    def wing(x0, z0, x1, z1, f):
        d.shell(x0, 1, z0, x1, 9, z1, c); d.box(x0, 5, z0, x1, 5, z1, QZ); d.box(x0 - 1, 9, z0 - 1, x1 + 1, 9, z1 + 1, QZ)
        for a in range((x0 if f == 's' else z0) + 1, (x1 if f == 's' else z1), 5):
            for y in (1, 6): X, Z = (a, z1) if f == 's' else ((x1 if f == 'e' else x0), a); i, j = (1, 0) if f == 's' else (0, 1); [d.set(X, y + q, Z, 'red_concrete' if k % 2 else 'cyan_concrete') for q in (0, 1)]; [d.set(X + i * w, y + 1, Z + j * w, WARM if (a + y) % 3 else G('gray')) for w in (2, 3)]
        X, Z = (1, 0) if f == 'e' else (-1, 0) if f == 'w' else (0, 1)
        for a in range(x0 if f == 's' else z0, (x1 if f == 's' else z1) + 1): x, z = (a, z1) if f == 's' else ((x1 if f == 'e' else x0), a); d.set(x + X, 5, z + Z, QZ); d.set(x + X * 2, 5, z + Z * 2, QZ); d.set(x + X * 2, 6, z + Z * 2, 'iron_bars'); d.set(x + X * 2, 4, z + Z * 2, PINK if a % 2 else QZ) if True else None
    wing(-W, -30, W, -24, 's'); wing(-W, -23, -W + 6, -9, 'e'); wing(W - 6, -23, W, -9, 'w')
    for x in range(-7, 8):
        for z in range(-20, -13): e = abs(x) == 7 or z in (-20, -14); d.set(x, 0, z, 'light_blue_concrete' if e else 'water[level=0]'); 
        if x % 3 == 0 and abs(x) < 7: d.set(x, -1, -17, COOL)
    for x in (-12, 12): q = palm(8); [d.set(a + x, b, z - 17, s) for (a, b, z), s in q.c.items() if b]
    for i, x in enumerate(range(-18, 19, 6)): p = car(['red', 'white', 'blue', 'black', 'yellow', 'lime', 'light_gray'][(i + k) % 7]); (i * 7 + k) % 4 and [d.set(x + b, y, -5 + a, s) for (a, y, b), s in _turn(p)]
    # the sign
    d.box(-20, 1, -1, -19, 26, -1, 'light_gray_concrete'); w = dtext(d, n.split()[0] if len(n) > 8 else n, -2 if False else -4, 18, -1, ['~magenta', '~light_blue', '~yellow', '~lime'][k % 4], 'purple_concrete', 2); d.box(-29 + 8, 14, -1, 12, 14, -1, 'purple_concrete'); [d.set(x, 13, -1, WARM if x % 2 else GOLD) for x in range(-21, 13)]; dtext(d, 'MOTEL', -4, 30, -1, WARM, 'red_concrete', 1)
    for a in range(8): x, y = -20 + round(5 * math.cos(a * .785)), 34 + round(5 * math.sin(a * .785)); d.set(x, y, -1, WARM)
    d.box(-21, 33, -1, -18, 35, -1, WARM); return d.done()


def shops(k):
    """A row of five, a sign over each."""
    d = D(k); cs = ['red', 'blue', 'green', 'orange', 'purple', 'cyan', 'magenta', 'lime']; N = [['PIZ', 'GOLD', 'BAR'], ['PAWN', 'TACO', 'WED'], ['24H', 'CAFE', 'WINE'], ['CARD', 'TOYS', 'DISCO'[:4]]][k % 4]; W = 34
    for x in range(-W, W + 1):
        for z in range(-26, 1): d.set(x, 0, z, 'gray_concrete' if z > -12 else 'smooth_stone')
    for i, n in enumerate(N):
        x0 = -W + i * 23; c = cs[(i * 3 + k) % 8]; h = 7 + (i * 3 + k) % 3; d.shell(x0, 1, -26, x0 + 22, h, -13, 'white_concrete' if i % 2 else 'smooth_sandstone'); d.box(x0 + 1, h - 2, -13, x0 + 21, h, -13, c + '_concrete'); d.box(x0 + 1, 1, -13, x0 + 21, 4, -13, G('light_blue' if i % 2 else 'yellow')); d.box(x0 + 10, 1, -13, x0 + 11, 3, -13, 'air'); d.box(x0, 5, -12, x0 + 22, 5, -10, c + '_wool'); [d.set(x, 5, -9, WARM if x % 2 else c + '_wool') for x in range(x0, x0 + 23)]
        dtext(d, n, x0 + 11, h + 1, -12, ['~yellow', '~magenta', '~lime', '~light_blue', '~orange'][(i * 2 + k) % 5], 'black_concrete', 1); d.box(x0 + 1, 1, -25, x0 + 21, 1, -14, c + '_carpet'); [d.set(x, 1, -20, 'barrel[facing=up,open=false]') for x in range(x0 + 2, x0 + 21, 3)]; d.box(x0 + 2, 1, -24, x0 + 20, 3, -24, 'bookshelf' if i % 2 else 'barrel[facing=south,open=false]'); d.set(x0 + 8, h - 1, -19, WARM); d.set(x0 + 4, h - 1, -17, WARM)
    for i, x in enumerate(range(-30, 31, 5)): (i * 5 + k * 3) % 7 > 1 and [d.set(x + b, y, -4 + a, s) for (a, y, b), s in _turn(car(['white', 'black', 'red', 'light_gray', 'blue', 'orange'][(i * 3 + k) % 6]))]
    return d.done()


def chapel(k=0):
    """Where one marries between two games."""
    d = D(k)
    for x in range(-12, 13):
        for z in range(-28, 1): d.set(x, 0, z, 'grass_block[snowy=false]' if abs(x) > 2 else 'smooth_quartz')
    d.shell(-6, 1, -26, 6, 8, -8, 'white_concrete'); d.box(-6, 0, -26, 6, 0, -8, 'birch_planks'); d.box(-1, 1, -25, 1, 1, -9, 'red_carpet')
    for i in range(7): d.box(-7 + i, 9 + i, -27, 7 - i, 9 + i, -7, 'pink_terracotta' if k % 2 else 'light_gray_concrete'); i < 6 and d.box(-6 + i, 9 + i, -26, 6 - i, 9 + i, -8, 'white_concrete')
    d.box(-2, 1, -8, 2, 20, -4, 'white_concrete'); d.box(-1, 1, -8, 1, 4, -4, 'air'); [d.set(x, 5, -3, WARM) for x in (-1, 0, 1)]
    for i in range(9): w = 3 - i // 3; d.box(-w, 21 + i, -6 - w, w, 21 + i, -6 + w, 'pink_terracotta' if k % 2 else 'light_gray_concrete')
    for y, row in enumerate(SUIT['H']):
        for x, q in enumerate(row): q == '1' and d.set(x - 3, 18 - y, -3, PINK)
    for z in range(-24, -9, 3): [d.set(x, y, z, G(['pink', 'red', 'magenta'][y % 3])) for x in (-6, 6) for y in range(3, 7)]; [d.set(x, 1, z, st('spruce_planks', 'south')) for x in (-4, -3, 3, 4)]
    d.box(-3, 1, -25, 3, 1, -24, QZ); [d.set(x, 2, -25, 'candle[candles=3,lit=true,waterlogged=false]') for x in (-3, 0, 3)]; d.set(0, 7, -16, WARM); d.set(0, 7, -22, WARM); [d.box(x, 1, z, x, 2, z, leaf('azalea') if False else 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]') for x in (-4, 4) for z in range(-7, 0, 2)]
    dtext(d, 'CHAPEL', 0, 7, -1, '~magenta', 'white_concrete', 1); d.box(-15 + 3, 1, -1, -12, 7, -1, 'white_concrete'); d.box(12, 1, -1, 12, 7, -1, 'white_concrete'); d.box(-1, 7, -1, 1, 7, -1, 'white_concrete'); return d.done()


def garage(k=0):
    """Four decks for cars."""
    d = D(k); W, L = 17, 30
    for f in range(5):
        y = f * 5; d.box(-W, y, -L, W, y, -1, 'light_gray_concrete' if f else 'gray_concrete')
        for x in range(-W, W + 1):
            for z in (-L, -1): f and d.set(x, y + 1, z, 'white_concrete' if x % 6 else 'gray_concrete'); f and d.set(x, y, z + (1 if z == -1 else -1), 'white_concrete')
        for z in range(-L, 0):
            for x in (-W, W): f and d.set(x, y + 1, z, 'white_concrete')
        if f < 4: [d.box(x, y + 1, z, x, y + 4, z, 'light_gray_concrete') for x in (-W, -6, 6, W) for z in (-L, -20, -10, -1)]; [d.set(x, y + 4, z, COOL) for x in (-11, 11) for z in range(-26, 0, 8)]
        for i, z in enumerate(range(-27, -3, 4)): [(i * 5 + f * 3 + (x > 0)) % 4 and [d.set(x + a, y + b, z + c, s) for (a, b, c), s in car(['white', 'black', 'red', 'blue', 'light_gray', 'green'][(i + f * 2 + (x > 0)) % 6]).c.items()] for x in (-12, 12)]
    d.box(-W, 1, -14, -W, 21, -13, 'cyan_concrete'); dtext(d, 'P', 0, 22, -1, WARM, 'blue_concrete', 2); d.box(-4, 0, -1, 4, 4, -1, 'air'); d.box(-4, 0, -1, 4, 0, -1, 'gray_concrete'); return d.done()


def lot(k=0):
    """Parked cars, lamps, two palms."""
    d = D(k); r = random.Random(k)
    for x in range(-16, 17):
        for z in range(-23, 1): d.set(x, 0, z, 'white_concrete' if (x + 16) % 4 == 0 and (z % 12 in (0, 1, 2, 3, 4, 5)) else 'gray_concrete')
    for row in (-20, -8):
        for x in range(-14, 15, 4): r.random() < .72 and [d.set(x + b, y, row + a, s) for (a, y, b), s in _turn(car(r.choice(['white', 'black', 'red', 'blue', 'light_gray', 'gray', 'orange', 'lime'])))]
    for x in (-16, 16): d.box(x, 1, -14, x, 7, -14, 'light_gray_concrete'); [d.set(x + (1 if x < 0 else -1) * i, 8, -14, 'light_gray_concrete' if i < 2 else COOL) for i in range(3)]
    return d.done()


def block_hotel(k):
    """The plain houses of rooms in the second row, each with its name in lights."""
    n = ['ACE', 'NOVA', 'RIO 8', 'PLAZA', 'TOPAZ', 'SAHAR', 'ORION', 'FLUSH'][k % 8]; c = [('white_terracotta', 'gray', WARM), ('light_blue_terracotta', 'light_blue', COOL), ('pink_terracotta', 'magenta', PINK), ('light_gray_concrete', 'black', WARM), ('smooth_sandstone', 'gray', WARM), ('cyan_terracotta', 'blue', COOL), ('brown_terracotta', 'orange', AMBER), ('red_terracotta', 'black', WARM)][k % 8]; f = [16, 22, 13, 25, 18, 28, 15, 20][k % 8]; w = [24, 18, 30, 20, 26, 18, 32, 22][k % 8]
    V = Vol(-w - 1, 0, -26, w + 1, f * 4 + 26, 2); M = box(V, -w, -22, w, -5); hall(V, box(V, -w, -24, w, -1), 0, 8, c[0], G(c[1]), light=c[2], carpets=(['red', 'blue', 'purple', 'green'][k % 4], 'black')); h = tower(V, M, 8, f, lit(c[0], G(c[1]), c[2], 6, 2 + k % 2, 4, 6, 4, None, 30 + k, 'white_concrete'), 4, cornice='white_concrete' if k % 2 else GOLD, carpet=['red', 'blue', 'purple', 'green'][k % 4], ribs=(12, 1, c[2], None) if k % 3 == 0 else (18, 3, 'white_concrete', c[2]))
    a = glyphs(n, 2); write(V, n, 0, h + 4, -5, 'south', {WARM: '~yellow', COOL: '~light_blue', PINK: '~magenta', AMBER: '~orange'}[c[2]], 'black_concrete', 2 if a.shape[1] + 2 <= 2 * w else 1, 1); write(V, n, 0, h + 4, -6, 'north', {WARM: '~yellow', COOL: '~light_blue', PINK: '~magenta', AMBER: '~orange'}[c[2]], 'black_concrete', 2 if a.shape[1] + 2 <= 2 * w else 1, 1); door(V, 0, -1, 9, 6, 0, 'x', 4); return solid(V)


def office(k):
    """Glass towers of those who keep the money."""
    g = ['blue', 'cyan', 'gray', 'light_blue', 'green', 'black'][k % 6]; f = [26, 34, 20, 40, 30, 24][k % 6]; V = Vol(-13, 0, -26, 13, f * 4 + 30, 0); M = box(V, -11, -23, 11, -2) if k % 3 != 1 else disc(V, 0, -12.5, 11.5); sk = [[['light_gray_concrete' if k % 2 else 'white_concrete'] * 8] + [[G(g) if (b + k) % 4 else 'light_gray_concrete' for b in range(8)] for _ in range(2)] + [[COOL if (b * 3 + q * 5) % 13 == 0 else G(g) if (b + k) % 4 else 'light_gray_concrete' for b in range(8)]] for q in range(6)]
    h = tower(V, M, 0, f, sk, 4, None, cornice='white_concrete', core=(0, -12))
    if k % 3 == 0: [V.lay(h + 1 + q, box(V, -9 + q // 2, -21 + q // 2, 9 - q // 2, -4 - q // 2), G(g) if q % 4 else COOL) for q in range(18)]
    if k % 3 == 1: V.rise(disc(V, 0, -12.5, 1), h, h + 22, 'iron_block'); V.set(0, h + 22, -12, ROSY)
    if k % 3 == 2: V.lay(h + 2, box(V, -7, -19, 7, -6), 'white_concrete'); V.lay(h + 3, box(V, -7, -19, 7, -6), 'gray_concrete'); V.lay(h + 3, box(V, -3, -16, -2, -9) | box(V, 2, -16, 3, -9) | box(V, -2, -13, 2, -12), WARM)
    door(V, 0, -2, 7, 5, 0, 'x', 3); return solid(V)


def flats(k):
    """Three floors of flats with stairs outside, about a green."""
    V = Vol(-21, 0, -24, 21, 26, 0); c = ['white_terracotta', 'orange_terracotta', 'light_gray_terracotta', 'yellow_terracotta'][k % 4]; M = box(V, -20, -22, 20, -8); h = tower(V, M, 0, 4 + k % 2, lit(c, G('light_blue'), WARM, 6, 2, 5, 5, 4, None, 50 + k, QZ), 4, cornice='terracotta'); V.lay(h + 1, M, 'terracotta'); V.lay(0, box(V, -20, -7, 20, 0), 'grass_block[snowy=false]')
    for y in range(4, h, 4): V.lay(y, box(V, -20, -7, 20, -6), QZ); V.lay(y + 1, (V.zi == -6) & (np.abs(V.x) <= 20), 'iron_bars'); 
    for x in range(-20, 21, 10): V.rise((V.xi == x) & (V.zi == -6), 1, h, QZ)
    for x in (-14, 13): V.rise((V.xi == x) & (V.zi == -2), 1, 6, 'jungle_log[axis=y]'); V.lay(7, (np.abs(V.xi - x) + np.abs(V.zi + 2) <= 2), leaf('jungle'))
    return solid(V)


def canopy():
    """The old street: a vault of light over it from end to end, and to both sides the houses that were here first, all bulbs and tubes."""
    L = 118; V = Vol(-66, 0, -L, 66, 74, L); names = [('GOLDEN', 'yellow', WARM), ('LUCKY 7', 'red', ROSY), ('STAR', 'blue', COOL), ('ROYAL', 'purple', PINK), ('FORTUNE', 'orange', AMBER), ('DIAMOND', 'light_blue', COOL), ('4 ACES', 'green', GREEN), ('CORONA', 'magenta', PINK)]
    V.lay(0, np.abs(V.x) <= 17, 'polished_andesite'); V.lay(0, (np.abs(V.x) <= 17) & ((V.zi % 24 < 2) | (np.abs(V.x) > 15)), 'black_concrete'); q = np.hypot(V.x, (V.zi % 24) - 13); V.lay(0, (np.abs(V.x) <= 17) & (np.abs(q - 7) < 1), GOLD); V.lay(0, (np.abs(V.x) <= 17) & (q < 4), 'red_concrete')
    for i in range(8):
        s = -1 if i % 2 else 1; z0 = -L + (i // 2) * 60 + 2; z1 = z0 + 55; n, c, light = names[i]; h = 26 + (i * 7) % 15; b = box(V, 19 if s > 0 else -62, z0, 62 if s > 0 else -19, z1); wall = c + '_terracotta' if i % 3 else c + '_concrete'; hall(V, b, 0, 11, wall, G(c), carpets=(c, 'black'), wood=['dark_oak', 'mangrove', 'cherry', 'warped'][i % 4], light=light, arch=5); face = 'west' if s > 0 else 'east'; X = 18 * s
        m = box(V, 21 if s > 0 else -60, z0 + 2, 60 if s > 0 else -21, z1 - 2); t = tower(V, m, 12, (h - 12) // 4 + 2, lit(wall, G('black'), light, 6, 2, 5, 5, 4, None, 70 + i, 'white_concrete'), 4, cornice=GOLD if i % 2 else 'white_concrete')
        # the marquee: rows of bulbs that run, and the name over them
        for y in range(6, 11): V.lay(y, box(V, min(X, X - 3 * s), z0 + 4, max(X, X - 3 * s), z1 - 4), 'white_concrete' if y in (6, 10) else c + '_concrete'); V.lay(y, box(V, X - 3 * s, z0 + 4, X - 3 * s, z1 - 4) & ((V.zi + y) % 2 == 0), light)
        V.lay(6, box(V, min(X, X - 3 * s), z0 + 4, max(X, X - 3 * s), z1 - 4) & ((V.xi + V.zi) % 2 == 0), WARM); write(V, n, X, 13, (z0 + z1) // 2 + 5, face, '~' + (c if c != 'green' else 'lime'), 'black_concrete', 1, 2)
        zz = z0 + 8                                                      # a blade that stands out over the street
        for y in range(13, 24): w = 5 if y < 21 else 5 - (y - 20); V.rise(box(V, min(X - s, X - w * s), zz - 1, max(X - s, X - w * s), zz + 1), y, y, c + '_concrete'); V.lay(y, box(V, X - w * s, zz - 1, X - w * s, zz + 1), light)
        door(V, 19 * s, (z0 + z1) // 2, 11, 5, 0, 'z', 3)
    # the vault, from thirty over the street down to its springing
    for y in range(24, 40):
        for x in range(-18, 19):
            v = 24 + 14 * math.sqrt(max(0, 1 - (x / 18.6) ** 2))
            if round(v) != y: continue
            m = (V.xi == x) & (np.abs(V.z) <= L - 4); p = np.sin(V.z * .11 + x * .16) + np.sin(V.z * .047 - x * .31 + 1.7) + .6 * np.sin(x * .5 + V.z * .21); V.lay(y + 1, m, 'white_concrete'); V.lay(y, m, COOL)
            for i, c in enumerate(('blue', 'purple', 'magenta', 'pink', 'orange', 'yellow', 'lime', 'light_blue')): V.lay(y - 1, m & (np.floor((p + 2.6) / 5.2 * 7.99) == i), G(c))
    for z in range(-L + 6, L, 28):
        for s in (-1, 1): V.rise(box(V, s * 17, z, s * 17, z + 1), 1, 26, 'white_concrete'); [V.set(s * (17 - k), 26 + k // 2 + 1, z, 'white_concrete') for k in range(0, 9)] if False else None
    return V


def welcome():
    """The sign at the edge of town: a stretched lozenge on two posts, a star of eight points over it, bulbs all round."""
    V = Vol(-36, 0, -3, 36, 46, 3)
    for y in range(8, 34):
        w = 34 - abs(y - 21) * 1.35; m = (np.abs(V.x) <= w) & (V.zi == 0); V.lay(y, m, 'white_concrete'); e = m & (np.abs(V.x) > w - 1.6)
        for z in (-1, 1): V.lay(y, (np.abs(V.x) <= w) & (np.abs(V.x) > w - 1.4) & (V.zi == z), WARM if y % 2 else 'red_concrete')
    for x in (-17, 17): V.rise(box(V, x - 1, -1, x + 1, 0), 1, 34, 'blue_concrete' if False else 'light_gray_concrete')
    for f in ('south', 'north'): s = 1 if f == 'south' else -1; write(V, 'WELCOME', 0, 23, 0, f, 'red_concrete', 'white_concrete', 1, 0); write(V, 'JACKPOT', 0, 13, 0, f, 'blue_concrete', 'white_concrete', 1, 0)
    for a in range(16):
        r_ = 7 if a % 2 == 0 else 4
        for k in range(r_ + 1): V.set(round(k * math.cos(a * math.pi / 8)), 36 + round(k * math.sin(a * math.pi / 8)), 0, WARM if k > 2 else 'red_concrete')
    V.lay(0, (np.abs(V.x) < 34) & (np.abs(V.z) < 3.2), 'grass_block[snowy=false]'); [V.set(x, 1, 2, COOL) for x in range(-30, 31, 6)]; return V


def station():
    """Where the line ends and one arrives: a roof like a thrown cloth over a hall of glass, a fan of light."""
    V = Vol(-140, 0, -56, 140, 62, 56)
    for x0 in range(-105, 106, 70):
        for k in range(-34, 35):
            for z in range(-46, 47): y = 13 + 24 * (1 - (abs(k) / 35.) ** 1.6) * (.62 + .38 * (z / 46.) ** 2) - 3 * (abs(z) / 46.); Y = round(y); X = x0 + k; V.set(X, Y, z, 'white_concrete'); V.set(X, Y - 1, z, WARM if (X + z) % 5 == 0 else 'white_concrete')
    m = box(V, -132, -40, 132, 40); d, ax = shell(m); u = np.where(ax, V.zi, V.xi); T = (V.a > 0); top = np.where(T.any(0), T.argmax(0), 0); V.lay(0, box(V, -139, -54, 139, 54), 'polished_andesite'); V.lay(0, m, 'black_concrete'); V.lay(0, m & ((V.xi // 6 + V.zi // 6) % 2 == 0), 'white_concrete')
    for y in range(1, 40): s = m & (d <= 1) & (top > y); V.lay(y, s, G('light_blue') if y % 6 else 'white_concrete'); V.lay(y, s & (u % 8 == 0), 'white_concrete')
    for x in (-105, -35, 35, 105): V.rise(box(V, x - 6, 39, x + 6, 41), 1, 9, 'air'); V.rise(box(V, x - 6, -41, x + 6, -39), 1, 9, 'air'); V.lay(10, box(V, x - 8, 40, x + 8, 44), PINK); V.lay(11, box(V, x - 8, 40, x + 8, 44), 'white_concrete')
    for x in range(-120, 121, 16): [V.set(x + a, 1, z, st('birch_planks', 'south')) for a in range(-4, 5) for z in (-18, 18)]; V.rise(box(V, x + 8, 0, x + 8, 0), 1, 3, 'white_concrete'); V.set(x + 8, 4, 0, COOL)
    V.rise(box(V, -130, -36, 130, -26), 1, 1, 'smooth_stone'); V.lay(1, box(V, -130, -32, 130, -30), 'iron_block'); V.rise(box(V, -96, -34, -20, -28), 2, 6, 'white_concrete'); V.rise(box(V, -95, -33, -21, -29), 3, 5, 'air'); V.rise(box(V, -96, -34, -20, -28) & (V.xi % 8 > 2), 4, 5, G('light_blue')); V.lay(3, box(V, -96, -28, -20, -28), 'magenta_concrete')
    write(V, 'JACKPOT CITY', 0, 40, 46, 'south', '~magenta', None, 2, 0); [V.rise(box(V, x, 45, x, 45), 12, 40, 'white_concrete') for x in (-60, 60)]; return V


def drawings(c):
    """All that is stood along streets -> {quarter: [(name, weight)]}."""
    N = {}
    def add(q, n, d, w=1): c.draw(n, d); N.setdefault(q, []).append((n, w))
    for k in range(12): add('homes', 'home%d' % k, home(k), 2)
    for k in range(4): add('road', 'motel%d' % k, motel(k)); add('road', 'shops%d' % k, shops(k), 2)
    for k in range(2): add('road', 'chapel%d' % k, chapel(k))
    add('road', 'garage', garage()); [add('road', 'lot%d' % k, lot(k), 2) for k in range(3)]
    for k in range(8): add('second', 'block%d' % k, block_hotel(k), 2)
    for k in range(6): add('money', 'office%d' % k, office(k), 2)
    for k in range(4): add('flats', 'flats%d' % k, flats(k), 2)
    N['mid'] = [('lot0', 2), ('lot1', 2), ('lot2', 2), ('garage', 2), ('shops0', 1), ('shops3', 1), ('motel0', 1), ('motel2', 1), ('block2', 2), ('block5', 1), ('block7', 1), ('flats0', 1), ('chapel0', 1)]
    N['second'] += [('garage', 2), ('lot0', 1), ('shops1', 1)]; N['money'] += [('garage', 1), ('lot1', 1)]; N['road'] += [('flats1', 1), ('home3', 1), ('chapel1', 1)]; N['flats'] += [('lot2', 1), ('shops0', 1)]; N['homes'] += [('flats0', 0)] if False else []
    return N


def bits(c):
    """What fills the ground left over: palms, beds, lamps, cars, signs."""
    L = []
    def add(n, w, d): c.draw(n, d); L.append((n, w))
    for k, t in enumerate((7, 9, 11)): add('v_palm%d' % k, 4, palm(t, k))
    def bed(k):
        d = D(k)
        for x in range(-2, 3):
            for z in range(-2, 3): e = max(abs(x), abs(z)) == 2; d.set(x, 1, z, QZ if e else 'grass_block[snowy=false]'); (not e) and d.set(x, 2, z, ['poppy', 'pink_tulip', 'dandelion', 'allium', 'orange_tulip'][(x * 3 + z + k) % 5])
        for y in range(2, 9): d.set(0, y, 0, 'jungle_log[axis=y]')
        [d.set(a, 9 - (abs(a) + abs(b) > 2), b, leaf('jungle')) for a in range(-3, 4) for b in range(-3, 4) if (a == 0 or b == 0 or abs(a) == abs(b) == 1)]; d.set(1, 2, 1, WARM); d.set(-1, 2, -1, WARM); return d.done()
    add('v_bed0', 2, bed(0)); add('v_bed1', 2, bed(1))
    def post():
        d = D(0); d.box(0, 1, 0, 0, 6, 0, 'light_gray_concrete'); [d.set(a, 7, 0, 'light_gray_concrete') for a in (-1, 0, 1)]; [d.set(a, 6, 0, COOL) for a in (-1, 1)]; return d.done()
    add('v_post', 1, post())
    def ad(k):
        d = D(k); p = [rays('yellow', 'red', 'orange'), rays('magenta', 'blue', 'white'), waves('blue', 'light_blue', 'white', 'cyan'), spot_card('7', 'H')][k]; d.box(-4, 0, 0, -3, 9, 0, 'light_gray_concrete'); d.box(3, 0, 0, 4, 9, 0, 'light_gray_concrete')
        for x in range(-8, 9):
            for y in range(9, 19): e = abs(x) == 8 or y in (9, 18); d.set(x, y, 0, (WARM if (x + y) % 2 else BLK) if e else COOL); (not e) and (d.set(x, y, 1, G(p((x + 8) / 17, (y - 8.5) / 10))), d.set(x, y, -1, G(p((8 - x) / 17, (y - 8.5) / 10))))
        return d.done()
    for k in range(4): add('v_ad%d' % k, 1, ad(k)) if k else c.draw('v_ad0', ad(0))
    for k, col in enumerate(('red', 'white', 'black', 'blue')): add('v_car%d' % k, 1, car(col))
    add('v_taxi', 1, car('yellow', 'taxi')); add('v_limo', 1, car('white', 'limo'))
    def fount():
        d = D(0)
        for x in range(-4, 5):
            for z in range(-4, 5):
                q = math.hypot(x, z)
                if q <= 4.4: d.set(x, 0, z, 'light_blue_concrete' if (x + z) % 2 else COOL); d.set(x, 1, z, QZ if q > 3.4 else 'water[level=0]')
        d.box(0, 1, 0, 0, 3, 0, QZ); d.set(0, 4, 0, COOL); return d.done()
    add('v_fount', 1, fount()); return L
