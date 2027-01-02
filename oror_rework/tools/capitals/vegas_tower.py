"""The Tower of Heaven's Luck as this city would have it (r118): the same fifty storeys inside (jackpot_tower), but round and plain, of amber glass ruled with white at every floor; four lines of coloured light wind up it from the street to the
top; pools and palms where it steps in; over all the round house of the king with its edge of light, and a cut stone as large as a church."""
import math

import numpy as np

import jackpot_tower as JT
from vegas_kit import *  # noqa: F401,F403
from vol3 import Vol, stand

JT.prow = lambda *a, **k: None
GOLD, QZ, BLK = 'gold_block', 'smooth_quartz', 'polished_blackstone'
RUN = ['magenta', 'pink', 'orange', 'yellow', 'lime', 'light_blue', 'blue', 'purple']


def storey(n, y, h, R, below):
    V = JT.storey(n, y, h, R, below); r = V.r; q = V.t / (math.pi / 2); V.a[:, r > R + .4] = 0; S = (r <= R + .4) & (r > R - 1.3); m = np.abs((q * round(R * .52)) % 1 - .5) * 2 < .30
    for k in range(h):
        Y = y + k; V.lay(Y, S, G('orange') if k % 6 != 3 else G('yellow')); V.lay(Y, S & m, 'brown_terracotta'); (k in (0, h - 1)) and V.lay(Y, S, 'white_concrete'); k == 1 and V.lay(Y, S & ~m, WARM)
        p = (q - Y / 96.) % 1; w = 5.2 / (R * math.pi / 2); V.lay(Y, S & (p < w), G(RUN[int(Y / 30) % 8])); V.lay(Y, (r <= R - .9) & (r > R - 2) & (p < w), COOL); V.lay(Y, S & ((p > w) & (p < w * 1.35)), 'white_concrete')
    if n % 10 == 0 or n in (49,): V.lay(y + h - 1, S, WARM); V.lay(y + h - 2, S, GOLD)
    return V


def terrace(y, R, R2, n):
    """A deck of pools round the narrower part."""
    V = Vol(0, y - 1, 0, R + 4, y + 13, R + 4); r = V.r; q = V.t / (math.pi / 2); o = (r <= R + 2.4) & (r > R2 + .6); V.lay(y - 1, (r <= R + 2.4) & (r > R + .4), WARM); V.lay(y, o, 'white_concrete'); e = (r <= R + 2.4) & (r > R + 1.2); V.lay(y + 1, e, G('light_blue')); V.lay(y + 2, e, 'white_concrete')
    p = (np.abs(r - (R + R2) / 2 - .5) < 1.7) & (np.abs(q * 3 % 1 - .5) < .30); V.lay(y, p, 'water[level=0]'); V.lay(y - 1, p, COOL)
    for i in range(3):
        for b in (i / 3, (i + 1) / 3 - .02): X, Z = round((R - .5) * math.cos(b * math.pi / 2)), round((R - .5) * math.sin(b * math.pi / 2)); X, Z = max(0, X), max(0, Z); V.rise((V.xi == X) & (V.zi == Z), y + 1, y + 7, 'jungle_log[axis=y]'); m = np.abs(V.xi - X) + np.abs(V.zi - Z); V.lay(y + 8, (m <= 3) & ((V.xi == X) | (V.zi == Z) | (m <= 1)), leaf('jungle')); V.lay(y + 7, (m == 3) & ((V.xi == X) | (V.zi == Z)), leaf('jungle'))
    return V


def podium():
    """The hall below as it was; its outer wall is one long picture in light."""
    V = JT.podium(); r = V.r; q = V.t / (math.pi / 2); u = np.minimum(np.abs(V.x), np.abs(V.z)); wing = 110 - 16 * (u < 20)
    for y in range(1, 24):
        s = (r <= wing + 1.2) & (r > wing - 2.6) & (u > 14)
        if y > 17: V.lay(y, s & (r > wing - 1.2) & (y < 19), 'white_concrete'); continue
        out, inn = s & (r > wing - .6), s & (r <= wing - .6)
        if 3 <= y <= 14: V.lay(y, inn, COOL); f = (np.sin(q * 9 + y * .32) + np.sin(q * 23 - y * .5) + 2) / 4; [V.lay(y, out & (np.floor(f * 7.99) == i), G(RUN[i])) for i in range(8)]
        else: V.lay(y, s, BLK if y < 3 else GOLD if y in (15, 17) else WARM)
    return V


def crown(y0):
    V = JT.crown(y0); r = V.r; q = V.t / (math.pi / 2); V.a[y0 + 25 - V.y0:] = 0
    f = (r <= 75) & (r > 45)                                             # light in the floor and in the pillars: the king plays in no dark room
    for R, n, L in ((56, 30, WARM), (68, 36, WARM), (72, 48, PINK)): V.lay(y0, f & (np.abs(r - R) < .8) & (np.floor(q * n) % 2 == 0), L)
    V.lay(y0, f & (np.abs(q * 9 % 1 - .5) * r * .17 > r * .087 - .7) & (np.floor(r) % 4 == 1), WARM); V.lay(y0, (r <= 43) & (np.abs(r - 32) < .7) & (np.floor(q * 18) % 2 == 0), WARM); V.lay(y0, (r <= 43) & (np.abs(r - 21) < 1) & (np.floor(q * 14) % 2 == 0), COOL)
    k = np.abs((q * 6 + .5) % 1 - .5) * r * math.pi / 12; s_ = (r <= 45.5) & (r > 43) & (k < .8); [V.lay(y0 + v, s_, WARM) for v in (4, 5, 10, 11, 18)]
    for y in range(y0 - 14, y0 + 1):                                     # the under side of the round house: a bowl, ribbed with light
        t = (y - y0 + 14) / 14; R = 50 + 26 * t ** .62; V.a[y - V.y0][(r > 50.5) & (r <= 82)] = 0 if y < y0 else V.a[y - V.y0][(r > 50.5) & (r <= 82)]
        if y < y0: S = (r <= R) & (r > R - 2.4) & (r > 49); V.lay(y, S, 'white_concrete'); V.lay(y, S & (np.floor(q * 24) % 3 == 0), COOL if y % 4 else PINK)
    V.lay(y0 - 1, (r <= 76.5) & (r > 74), COOL); V.lay(y0, (r <= 76.5) & (r > 74.6), PINK)
    y1 = y0 + 25; V.lay(y1, r <= 47, 'white_concrete')
    for k in range(9): R = 47 - k * k * .55; V.lay(y1 + k, (r <= R) & (r > R - 5 - k), 'white_concrete' if k % 3 else WARM)
    V.rise(r <= 5, y1, y1 + 26, 'white_concrete'); [V.lay(y1 + k, (r <= 6.4) & (r > 5), COOL if k % 2 else PINK) for k in range(8, 27, 3)]
    # the stone: a crown of facets, a girdle, a long point below; its edges are light
    yb = y1 + 27; H1, H2, B = 40, 22, 30
    for k in range(H1 + H2 + 1):
        R = B * (k / H1) ** .92 + .8 if k <= H1 else B - (k - H1) * .62; a = V.t; n = 8; f = np.cos((a % (2 * math.pi / n)) - math.pi / n) / math.cos(math.pi / n); o = r * f; S = (o <= R) & (o > R - 1.8); y = yb + k; V.lay(y, o <= R - 1.8, 'air'); V.lay(y, S, G('light_blue') if (np.floor(a * n / (2 * math.pi)) % 2).any() is None else G('light_blue')); V.lay(y, S & (np.floor(a * n / math.pi) % 2 == 0), G('cyan')); V.lay(y, S & (np.abs((a * n / (2 * math.pi) + .5) % 1 - .5) * r * 2 * math.pi / n < .8), COOL)
        z = np.abs((a * n / (2 * math.pi)) % 1 - .5) * 2; V.lay(y, S & (np.abs(z - abs((k / 10.) % 2 - 1)) < .10), 'white_concrete' if k % 2 else COOL)
        if k in (H1, H1 - 1, H1 + H2): V.lay(y, S if k < H1 + H2 else o <= R, COOL if k != H1 + H2 else G('white'))
    V.rise(o <= 1.2, yb, yb + H1 + H2 - 2, COOL); V.set(0, yb + H1 + H2, 0, 'iron_block'); V.lay(yb + H1 + H2, (V.xi < 2) & (V.zi < 2), 'iron_block'); V.set(0, yb + H1 + H2 + 1, 0, 'beacon', dict(id='minecraft:beacon')); return V


def build(c, x, y, z):
    S, top = JT.storeys(); stand(c, 'podium', podium(), x, y, z, (0, 1, 2, 3)); prev = 110
    for n, (h0, h, R) in enumerate(S[:-1], 1):
        stand(c, 'f%d' % n, storey(n, h0, h, R, prev), x, y, z, (0, 1, 2, 3))
        if n in (11, 21, 31, 41): stand(c, 'terrace%d' % n, terrace(h0, S[n - 2][2], R, n), x, y, z, (0, 1, 2, 3))
        prev = R
    stand(c, 'crown', crown(S[-1][0]), x, y, z, (0, 1, 2, 3)); c.draw('seat', JT.seat()); c.stand('seat', x, y + S[-1][0], z); return S


if __name__ == '__main__':
    import os
    from metro import City, look, table
    c = City('x', 260, 0, 1000, 'stone'); c.H[:] = 96; c.C[:] = c.col([(0, 0, 'smooth_stone')]); O = '/tmp/claude-0/s/744839924422/scratchpad/'; F = build(c, 0, 96, 0); raw = O + 'vt.raw'; c.raw(raw, table()); y = 96 + F[-1][0]
    look(raw, [(O + 'vt_a.png', (470, 330, 900), (0, 420, 0), 56, (900, 1100), 3), (O + 'vt_b.png', (110, 104, 190), (0, 160, 0), 76, (900, 1100), 4), (O + 'vt_c.png', (130, y + 40, 150), (0, y + 30, 0), 70, (900, 1100), 4)], 'night'); os.remove(raw)
    from PIL import Image; o = Image.new('RGB', (1800, 730)); [o.paste(Image.open(O + 'vt_%s.png' % k).convert('RGB').resize((596, 728)), (i * 600, 0)) for i, k in enumerate('abc')]; o.save(O + 'zz.jpg', quality=88)
