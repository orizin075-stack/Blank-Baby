"""python3 domains_art.py <textures/domains dir>: what stands round one in a domain (r113): 512 x 256 round the whole sphere, the
horizon at half its height, and the floors, 256 square. Few colours each, so that they stay small."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 512, 256
R = np.random.RandomState(7)


def grad(stops):
    a = np.zeros((H, W, 3), np.float32)
    ys = [s[0] * H for s in stops]
    for k in range(3):
        a[..., k] = np.interp(np.arange(H), ys, [s[1][k] for s in stops])[:, None]
    return a


def noise(w, h, n, seed, octaves=4):
    """Runs round without a seam."""
    r = np.random.RandomState(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        gx, gy = n * 2 ** o, max(2, n // 2 * 2 ** o)
        g = r.rand(gy + 1, gx).astype(np.float32)
        x = np.arange(w) / w * gx; y = np.arange(h) / h * gy
        x0 = x.astype(int); y0 = np.minimum(y.astype(int), gy - 1); fx = x - x0; fy = y - y0
        fx = fx * fx * (3 - 2 * fx); fy = (fy * fy * (3 - 2 * fy))[:, None]
        a = g[y0][:, x0 % gx]; b = g[y0][:, (x0 + 1) % gx]; c = g[y0 + 1][:, x0 % gx]; d = g[y0 + 1][:, (x0 + 1) % gx]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= .5
    return out / tot


def mix(a, col, m):
    m = np.clip(m, 0, 1)[..., None]
    return a * (1 - m) + np.array(col, np.float32) * m


def stars(a, n, cols=((255, 255, 255), (200, 220, 255), (255, 240, 200)), top=.62, seed=1):
    r = np.random.RandomState(seed)
    for _ in range(n):
        x, y = r.randint(W), r.randint(int(H * top)); c = np.array(cols[r.randint(len(cols))], np.float32); b = r.rand() ** 2
        a[y, x] = a[y, x] * (1 - b) + c * b
        if b > .8:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (min(H - 1, max(0, y + dy)), (x + dx) % W); a[q] = a[q] * .5 + c * .5
    return a


def draw(a, f):
    """f draws on a picture thrice as wide, so that what crosses the seam goes on."""
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); big = Image.new('RGB', (W * 3, H))
    for k in range(3): big.paste(im, (k * W, 0))
    d = ImageDraw.Draw(big, 'RGBA')
    for k in range(3): f(d, k * W)
    return np.asarray(big.crop((W, 0, 2 * W, H)), np.float32)


HZ = H // 2


def s_swords():
    a = grad([(0, (18, 22, 44)), (.3, (60, 54, 92)), (.45, (214, 128, 110)), (.5, (255, 214, 160)), (.52, (70, 60, 70)), (1, (18, 16, 24))])
    a = stars(a, 160, top=.3)
    a = mix(a, (255, 236, 200), (noise(W, H, 6, 3) - .55) * 2 * np.exp(-((np.arange(H)[:, None] - 104) / 26.) ** 2))
    def f(d, x0):
        r = np.random.RandomState(5)
        for _ in range(90):
            x, z = x0 + r.randint(W), r.rand(); s = 6 + z * 34; y = HZ + 1 + z * 9; l = (r.rand() - .5) * .5; c = tuple(int(v * (1 - z * .8)) for v in (92, 78, 88)) + (255,)
            tx, ty = x + l * s, y - s
            d.line((x, y, tx, ty), fill=c, width=1 + int(z * 2)); d.line((x + l * s * .72 - 2 - z * 4, y - s * .72 + l * 3, x + l * s * .72 + 2 + z * 4, y - s * .72 - l * 3), fill=c, width=1 + int(z * 2))
    return draw(a, f)


def s_castle():
    a = grad([(0, (30, 34, 80)), (.35, (110, 130, 200)), (.5, (250, 236, 210)), (.52, (190, 170, 140)), (1, (70, 58, 60))])
    a = mix(a, (255, 255, 255), (noise(W, H, 7, 4) - .5) * 2.2 * (np.arange(H)[:, None] < HZ))
    def f(d, x0):
        r = np.random.RandomState(8)
        for layer, (c, b) in enumerate((((190, 196, 226), 58), ((150, 156, 200), 40), ((236, 226, 206), 26))):
            x = 0
            while x < W:
                w = r.randint(8, 26); h = b + r.randint(0, 34); X = x0 + x
                d.rectangle((X, HZ - h, X + w, HZ + 2), fill=c + (255,)); d.polygon((X - 2, HZ - h, X + w + 2, HZ - h, X + w / 2, HZ - h - w * 1.4), fill=tuple(int(v * .62) for v in c[:2]) + (190, 255))
                for q in range(HZ - h + 6, HZ - 4, 9): d.rectangle((X + w / 2 - 1, q, X + w / 2 + 1, q + 4), fill=(255, 214, 120, 255))
                x += w + r.randint(1, 12)
    return draw(a, f)


def s_sun():
    a = grad([(0, (120, 60, 10)), (.25, (236, 150, 30)), (.5, (255, 236, 170)), (.52, (230, 170, 70)), (1, (110, 60, 20))])
    yy, xx = np.mgrid[0:H, 0:W]
    for cx in (128, 384):
        dx = np.minimum(abs(xx - cx), W - abs(xx - cx)); d = np.hypot(dx, yy - 74); ang = np.arctan2(yy - 74, xx - cx)
        a = mix(a, (255, 250, 214), (np.sin(ang * 16) * .5 + .5) * np.exp(-d / 70.) * .9); a = mix(a, (255, 255, 246), (30 - d) / 3); a = mix(a, (230, 140, 20), (1 - abs(d - 34) / 1.6))
    return a


def eye(d, x, y, w, c, lid):
    d.ellipse((x - w, y - w * .56, x + w, y + w * .56), fill=lid); d.ellipse((x - w * .9, y - w * .44, x + w * .9, y + w * .44), fill=(236, 226, 214, 255)); d.ellipse((x - w * .4, y - w * .42, x + w * .4, y + w * .42), fill=c); d.ellipse((x - w * .12, y - w * .36, x + w * .12, y + w * .36), fill=(10, 4, 14, 255)); d.ellipse((x - w * .3, y - w * .28, x - w * .16, y - w * .14), fill=(255, 255, 255, 255))


def s_eye():
    a = grad([(0, (16, 4, 24)), (.5, (70, 16, 74)), (.52, (30, 8, 34)), (1, (8, 2, 12))])
    a = mix(a, (150, 30, 110), (noise(W, H, 9, 6) - .5) * 2)
    def f(d, x0):
        r = np.random.RandomState(3)
        for _ in range(34): eye(d, x0 + r.randint(W), r.randint(20, HZ - 4), 4 + r.randint(9), ((190, 60, 220), (230, 120, 40), (90, 200, 190))[r.randint(3)] + (255,), (30, 6, 34, 255))
        for x in (110, 366): eye(d, x0 + x, 78, 50, (176, 60, 230, 255), (20, 4, 26, 255))
    return draw(a, f)


def gear(d, x, y, r, c, a0=0, teeth=None):
    n = teeth or max(8, int(r * .7)); P = []
    for i in range(n * 4):
        q = a0 + i * math.tau / (n * 4); rr = r if i % 4 in (0, 1) else r * .84; P.append((x + math.cos(q) * rr, y + math.sin(q) * rr))
    d.polygon(P, fill=c); dk = tuple(int(v * .45) for v in c[:3]) + (255,)
    for i in range(5):
        q = a0 + i * math.tau / 5; d.ellipse((x + math.cos(q) * r * .48 - r * .17, y + math.sin(q) * r * .48 - r * .17, x + math.cos(q) * r * .48 + r * .17, y + math.sin(q) * r * .48 + r * .17), fill=dk)
    d.ellipse((x - r * .14, y - r * .14, x + r * .14, y + r * .14), fill=dk)


def s_gears():
    a = grad([(0, (22, 14, 12)), (.4, (110, 60, 30)), (.5, (255, 160, 70)), (.52, (60, 36, 26)), (1, (20, 14, 12))])
    a = mix(a, (255, 190, 110), (noise(W, H, 8, 9) - .55) * 1.6 * (np.arange(H)[:, None] < HZ))
    def f(d, x0):
        r = np.random.RandomState(4)
        for k, (c, n, s) in enumerate((((92, 54, 36), 14, 30), ((140, 84, 48), 12, 24), ((60, 38, 32), 12, 20))):
            for _ in range(n): gear(d, x0 + r.randint(W), r.randint(16, HZ + 6), s * (.4 + r.rand()), c + (255,), r.rand() * 6)
        for x in range(0, W, 32):
            d.rectangle((x0 + x + 6, HZ - 26 - (x * 7) % 30, x0 + x + 12, HZ + 2), fill=(44, 28, 24, 255))
    return draw(a, f)


def s_stars():
    a = grad([(0, (4, 6, 24)), (.4, (16, 26, 74)), (.5, (60, 90, 170)), (.52, (12, 18, 50)), (1, (2, 4, 16))])
    n = noise(W, H, 6, 12); yy, xx = np.mgrid[0:H, 0:W]; band = np.exp(-((yy - 70 - 26 * np.sin(xx / W * math.tau)) / 26.) ** 2)
    a = mix(a, (150, 120, 230), band * (n - .25) * 1.5); a = mix(a, (120, 210, 255), band * (noise(W, H, 11, 13) - .5) * 1.6); a = stars(a, 1500, top=1)
    def f(d, x0):
        r = np.random.RandomState(6)
        for _ in range(12):                                            # constellations
            x, y = x0 + r.randint(W), r.randint(16, 110); P = [(x, y)]
            for _ in range(4): x += r.randint(-26, 27); y = min(HZ - 6, max(8, y + r.randint(-16, 17))); P.append((x, y))
            d.line(P, fill=(150, 190, 255, 110)); [d.ellipse((p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1), fill=(255, 255, 255, 255)) for p in P]
    return draw(a, f)


def s_sakura():
    a = grad([(0, (44, 30, 78)), (.35, (166, 96, 150)), (.5, (255, 214, 220)), (.52, (120, 84, 120)), (1, (36, 26, 56))])
    yy, xx = np.mgrid[0:H, 0:W]; a = mix(a, (255, 250, 232), (22 - np.hypot(xx - 256, yy - 62)) / 2)
    def f(d, x0):
        r = np.random.RandomState(2)
        for _ in range(26):
            x, z = x0 + r.randint(W), r.rand(); h = 18 + z * 46; d.line((x, HZ + 2, x + r.randint(-6, 7), HZ - h), fill=(58, 34, 48, 255), width=1 + int(z * 4))
            for _ in range(int(20 + z * 60)): q = r.rand() * math.tau; e = r.rand() ** .5 * (12 + z * 22); X, Y = x + math.cos(q) * e * 1.3, HZ - h + math.sin(q) * e * .7; s = 2 + r.rand() * 4; d.ellipse((X - s, Y - s, X + s, Y + s), fill=((255, 176, 206), (250, 146, 186), (255, 214, 228))[r.randint(3)] + (255,))
        for _ in range(260): x, y = x0 + r.randint(W), r.randint(H); d.rectangle((x, y, x + 1, y + (r.rand() < .4)), fill=(255, 206, 222, 230))
        d.line((x0 + 90, HZ, x0 + 90, HZ - 46), fill=(210, 40, 40, 255), width=4); d.line((x0 + 130, HZ, x0 + 130, HZ - 46), fill=(210, 40, 40, 255), width=4); d.line((x0 + 82, HZ - 46, x0 + 138, HZ - 46), fill=(210, 40, 40, 255), width=5); d.line((x0 + 87, HZ - 36, x0 + 133, HZ - 36), fill=(180, 30, 34, 255), width=2)
    return draw(a, f)


def s_storm():
    a = grad([(0, (14, 16, 24)), (.45, (74, 78, 96)), (.5, (190, 180, 160)), (.52, (40, 38, 42)), (1, (12, 12, 16))])
    a = mix(a, (24, 26, 36), (noise(W, H, 8, 21, 5) - .42) * 3 * (np.arange(H)[:, None] < HZ)); a = mix(a, (150, 156, 180), (noise(W, H, 10, 22, 5) - .6) * 2.4 * (np.arange(H)[:, None] < HZ))
    def f(d, x0):
        r = np.random.RandomState(9)
        for _ in range(9):
            x, y = x0 + r.randint(W), 6
            while y < HZ: nx, ny = x + r.randint(-9, 10), y + r.randint(6, 15); d.line((x, y, nx, ny), fill=(255, 250, 220, 255), width=1 + (r.rand() < .3)); x, y = nx, ny
        for _ in range(24): x, w, h = x0 + r.randint(W), r.randint(10, 40), r.randint(8, 34); d.polygon((x - w, HZ + 2, x + w, HZ + 2, x + r.randint(-6, 7), HZ - h), fill=(30, 30, 38, 255))
    return draw(a, f)


def s_hell():
    a = grad([(0, (20, 4, 4)), (.4, (120, 24, 10)), (.5, (255, 170, 60)), (.52, (90, 20, 8)), (1, (24, 4, 4))])
    n = noise(W, H, 10, 31, 5); a = mix(a, (255, 120, 30), (n - .55) * 3); a = mix(a, (30, 8, 8), (.42 - n) * 4)
    def f(d, x0):
        r = np.random.RandomState(12)
        for _ in range(30): x, w, h = x0 + r.randint(W), r.randint(4, 16), r.randint(14, 62); d.polygon((x - w, HZ + 3, x + w, HZ + 3, x + r.randint(-9, 10), HZ - h), fill=(26, 8, 10, 255))
        for _ in range(200): x, y = x0 + r.randint(W), r.randint(HZ + 20); d.point((x, y), fill=(255, 210, 120, 255))
    return draw(a, f)


def s_carnival():
    a = grad([(0, (30, 16, 74)), (.4, (130, 50, 150)), (.5, (255, 180, 200)), (.52, (90, 40, 110)), (1, (30, 14, 50))]); a = stars(a, 200, ((255, 240, 160), (255, 190, 230)))
    def f(d, x0):
        for x, rr in ((90, 44), (330, 36)):
            X, Y = x0 + x, HZ - rr - 8; d.ellipse((X - rr, Y - rr, X + rr, Y + rr), outline=(255, 224, 120, 255), width=2)
            for i in range(12): q = i * math.tau / 12; ex, ey = X + math.cos(q) * rr, Y + math.sin(q) * rr; d.line((X, Y, ex, ey), fill=(255, 170, 210, 255)); d.ellipse((ex - 4, ey - 3, ex + 4, ey + 5), fill=((255, 90, 130), (90, 200, 255), (255, 220, 90))[i % 3] + (255,))
            d.line((X, Y, X - 16, HZ + 2), fill=(255, 224, 120, 255), width=2); d.line((X, Y, X + 16, HZ + 2), fill=(255, 224, 120, 255), width=2)
        for x in (190, 240, 440, 490):
            for i in range(8): d.polygon((x0 + x, HZ - 48, x0 + x - 24 + i * 6, HZ - 18, x0 + x - 18 + i * 6, HZ - 18), fill=((255, 100, 140) if i % 2 else (255, 244, 230)) + (255,)); d.rectangle((x0 + x - 22 + i * 5.5, HZ - 18, x0 + x - 17 + i * 5.5, HZ + 2), fill=((235, 80, 120) if i % 2 else (240, 226, 214)) + (255,))
        r = np.random.RandomState(1)
        for _ in range(40): x, y = x0 + r.randint(W), r.randint(10, 90); c = ((255, 90, 130), (90, 200, 255), (255, 220, 90), (160, 255, 170))[r.randint(4)]; d.ellipse((x - 3, y - 4, x + 3, y + 4), fill=c + (255,)); d.line((x, y + 4, x + 1, y + 12), fill=(230, 230, 240, 160))
    return draw(a, f)


def s_blood():
    a = grad([(0, (18, 2, 8)), (.4, (90, 8, 20)), (.5, (196, 40, 44)), (.52, (60, 6, 14)), (1, (14, 0, 4))]); a = mix(a, (150, 14, 26), (noise(W, H, 7, 41, 5) - .5) * 2.4)
    yy, xx = np.mgrid[0:H, 0:W]; a = mix(a, (240, 60, 50), (28 - np.hypot(xx - 256, yy - 66)) / 2); a = mix(a, (120, 10, 20), (noise(W, H, 20, 42) - .5) * 2 * ((28 - np.hypot(xx - 256, yy - 66)) > 0))
    def f(d, x0):
        r = np.random.RandomState(11)
        for _ in range(26):
            x, w, h = x0 + r.randint(W), r.randint(4, 10), r.randint(24, 74); d.rectangle((x - w, HZ - h, x + w, HZ + 2), fill=(26, 4, 12, 255)); d.polygon((x - w - 1, HZ - h, x + w + 1, HZ - h, x, HZ - h - 3 * w), fill=(26, 4, 12, 255)); d.rectangle((x - 1, HZ - h + 6, x + 1, HZ - h + 14), fill=(255, 70, 50, 255))
        for _ in range(50): x, l = x0 + r.randint(W), r.randint(10, 60); d.line((x, 0, x, l), fill=(120, 6, 18, 255)); d.ellipse((x - 1, l, x + 1, l + 3), fill=(170, 14, 26, 255))
    return draw(a, f)


def s_library():
    a = grad([(0, (30, 18, 34)), (.5, (110, 74, 60)), (.52, (54, 34, 34)), (1, (20, 12, 18))])
    def f(d, x0):
        r = np.random.RandomState(14)
        for c in range(0, W, 32):
            X = x0 + c; d.rectangle((X, 8, X + 31, HZ + 2), fill=(58, 34, 28, 255))
            for y in range(12, HZ, 13):
                q = X + 3
                while q < X + 28: w = r.randint(2, 5); h = r.randint(7, 11); d.rectangle((q, y + 11 - h, q + w - 1, y + 10), fill=((150, 50, 50), (60, 90, 140), (170, 130, 60), (70, 110, 80), (110, 70, 130), (200, 184, 150))[r.randint(6)] + (255,)); q += w
                d.line((X + 2, y + 11, X + 29, y + 11), fill=(98, 62, 44, 255))
            d.rectangle((X, 6, X + 2, HZ + 2), fill=(96, 62, 42, 255))
        for _ in range(26): x, y = x0 + r.randint(W), r.randint(10, 100); d.polygon((x, y, x + 9, y - 3, x + 10, y + 3, x + 1, y + 6), fill=(250, 240, 214, 255)); d.line((x + 2, y + 1, x + 8, y - 1), fill=(120, 100, 90, 255))
        for x in range(20, W, 64): d.ellipse((x0 + x - 5, 60, x0 + x + 5, 70), fill=(255, 226, 140, 255))
    return draw(a, f)


def s_sea():
    a = grad([(0, (120, 220, 240)), (.2, (30, 130, 190)), (.5, (10, 60, 120)), (.55, (6, 34, 80)), (1, (2, 10, 34))]); yy, xx = np.mgrid[0:H, 0:W]
    a = mix(a, (200, 250, 255), (np.sin(xx / W * math.tau * 9 + np.sin(xx / 37.) * 0 + 1.7 * np.sin(xx / W * math.tau * 3)) * .5 + .5) ** 4 * np.exp(-yy / 60.) * .8)
    def f(d, x0):
        r = np.random.RandomState(15)
        for _ in range(36): x, h = x0 + r.randint(W), r.randint(14, 60); P = [(x + math.sin(q / 6. + x) * 4, HZ + 2 - q) for q in range(0, h, 4)]; d.line(P, fill=((20, 90, 90), (30, 120, 100), (16, 70, 100))[r.randint(3)] + (255,), width=3)
        for _ in range(60): x, y = x0 + r.randint(W), r.randint(20, HZ); d.polygon((x, y, x + 6, y - 2, x + 6, y + 2), fill=(180, 230, 240, 200))
        X, Y = x0 + 256, 66; d.ellipse((X - 62, Y - 15, X + 40, Y + 17), fill=(12, 50, 96, 255)); d.polygon((X + 34, Y, X + 74, Y - 17, X + 66, Y, X + 76, Y + 13), fill=(12, 50, 96, 255)); d.polygon((X - 14, Y + 12, X + 6, Y + 34, X + 8, Y + 11), fill=(10, 44, 88, 255)); d.ellipse((X - 48, Y - 3, X - 45, Y), fill=(200, 250, 255, 255))
        for _ in range(120): x, y, s = x0 + r.randint(W), r.randint(H), r.randint(1, 3); d.ellipse((x - s, y - s, x + s, y + s), outline=(190, 240, 255, 150))
    return draw(a, f)


def s_forest():
    a = grad([(0, (16, 40, 34)), (.35, (60, 120, 80)), (.5, (236, 240, 170)), (.52, (40, 64, 40)), (1, (12, 22, 16))])
    def f(d, x0):
        r = np.random.RandomState(16)
        for c, n, w, top in (((112, 160, 104), 30, 5, 10), ((62, 104, 72), 22, 9, 0), ((26, 50, 38), 14, 15, 0)):
            for _ in range(n):
                x = x0 + r.randint(W); d.polygon((x - w, HZ + 3, x + w, HZ + 3, x + w * .55, top, x - w * .55, top), fill=c + (255,))
                for _ in range(4): y = r.randint(top + 8, 90); s = r.choice((-1, 1)); d.line((x, y + 16, x + s * (16 + w), y), fill=c + (255,), width=max(1, w // 3)); d.ellipse((x + s * (16 + w) - 12, y - 9, x + s * (16 + w) + 12, y + 8), fill=c + (255,))
        d.rectangle((x0, 0, x0 + W, 14), fill=(16, 36, 30, 255))
        for _ in range(110): x, y = x0 + r.randint(W), r.randint(20, HZ + 20); d.ellipse((x, y, x + 1, y + 1), fill=(230, 255, 150, 255))
    return draw(a, f)


def s_crystal():
    a = grad([(0, (30, 24, 90)), (.4, (110, 120, 230)), (.5, (240, 230, 255)), (.52, (90, 80, 170)), (1, (24, 20, 70))]); a = stars(a, 200)
    def f(d, x0):
        r = np.random.RandomState(17)
        for _ in range(46):
            x, z = x0 + r.randint(W), r.rand(); h, w, l = 16 + z * 78, 4 + z * 9, r.randint(-14, 15); c = np.array(((150, 190, 255), (220, 170, 255), (180, 240, 255))[r.randint(3)]) * (1 - z * .35)
            d.polygon((x - w, HZ + 3, x, HZ + 3, x + l, HZ - h, x + l - w * .6, HZ - h * .8), fill=tuple(int(v) for v in c) + (255,)); d.polygon((x, HZ + 3, x + w, HZ + 3, x + l + w * .6, HZ - h * .8, x + l, HZ - h), fill=tuple(int(v * .66) for v in c) + (255,))
    return draw(a, f)


def s_white():
    a = grad([(0, (214, 222, 240)), (.48, (252, 252, 255)), (.5, (232, 236, 246)), (.52, (246, 248, 255)), (1, (206, 214, 232))])
    def f(d, x0):
        for i in range(16):
            for k in range(1, 8): y = HZ - k * k * 2; d.line((x0, y, x0 + W, y), fill=(196, 206, 230, 90))
            d.line((x0 + i * 32, 0, x0 + i * 32, HZ), fill=(196, 206, 230, 90))
        r = np.random.RandomState(18)
        for _ in range(70): x, y, s = x0 + r.randint(W), r.randint(10, 120), r.randint(2, 7); d.rectangle((x, y, x + s, y + s), outline=(170, 184, 220, 200))
    return draw(a, f)


def s_flesh():
    a = grad([(0, (120, 30, 40)), (.5, (240, 150, 130)), (.52, (170, 70, 76)), (1, (80, 20, 34))]); n = noise(W, H, 7, 51, 4)
    a = mix(a, (255, 200, 170), 1 - abs(n - .5) * 22); a = mix(a, (150, 30, 50), (noise(W, H, 12, 52) - .56) * 3)
    def f(d, x0):
        r = np.random.RandomState(19)
        for _ in range(18): x, y, s = x0 + r.randint(W), r.randint(14, 120), r.randint(6, 17); d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 176, 150, 220)); d.ellipse((x - s * .6, y - s * .7, x, y - s * .1), fill=(255, 236, 214, 230))
    return draw(a, f)


def s_rings():
    a = grad([(0, (20, 14, 50)), (.5, (96, 74, 150)), (.52, (40, 28, 76)), (1, (10, 6, 30))]); a = stars(a, 500, top=1)
    def f(d, x0):
        for x, y, r0 in ((128, 64, 52), (384, 70, 44)):
            for k, c in enumerate(((255, 210, 90), (200, 160, 70), (150, 130, 230), (255, 230, 150))):
                q = r0 - k * 11; d.ellipse((x0 + x - q, y - q, x0 + x + q, y + q), outline=c + (255,), width=3 if k % 2 == 0 else 1)
                for i in range(12): b = i * math.tau / 12 + k; d.ellipse((x0 + x + math.cos(b) * q - 2, y + math.sin(b) * q - 2, x0 + x + math.cos(b) * q + 2, y + math.sin(b) * q + 2), fill=c + (255,))
        P = [(x0 + x, HZ - 12 + math.sin(x / W * math.tau * 4) * 9) for x in range(0, W + 4, 4)]; d.line(P, fill=(250, 214, 110, 255), width=5)
    return draw(a, f)


def f_floor(kind):
    n = 256; yy, xx = np.mgrid[0:n, 0:n]; cx = (xx - 127.5) / 127.5; cy = (yy - 127.5) / 127.5; d = np.hypot(cx, cy); im = Image.new('L', (n, n), 0); g = ImageDraw.Draw(im); C = 127.5
    if kind == 'circle':
        for r, w in ((124, 3), (112, 1), (90, 2), (60, 1), (56, 1), (24, 2)): g.ellipse((C - r, C - r, C + r, C + r), outline=255, width=w)
        for k, (r, m, st) in enumerate(((112, 8, 3), (90, 6, 2), (56, 7, 3))):
            P = [(C + math.cos(i * math.tau / m - math.pi / 2) * r, C + math.sin(i * math.tau / m - math.pi / 2) * r) for i in range(m)]
            for i in range(m): g.line((*P[i], *P[(i + st) % m]), fill=200)
        for i in range(48): q = i * math.tau / 48; r = 118; x, y = C + math.cos(q) * r, C + math.sin(q) * r; g.line((x - 2, y - 2, x + 2, y + (i % 3) - 1), fill=255); g.point((x + 1, y + 2), fill=255)
    elif kind == 'water':
        a = sum((np.cos(np.hypot(cx - x, cy - y) * 60) * .5 + .5) ** 10 * np.exp(-np.hypot(cx - x, cy - y) * 2.2) for x, y in ((0, 0), (.5, .3), (-.4, .5), (-.5, -.4), (.35, -.55))); im = Image.fromarray(np.clip(a * 200 + 22, 0, 255).astype(np.uint8))
    elif kind == 'tiles':
        for x in range(0, n, 16):
            for y in range(0, n, 16):
                if (x + y) // 16 % 2: g.rectangle((x, y, x + 15, y + 15), fill=110)
        g.ellipse((4, 4, 251, 251), outline=255, width=3)
    elif kind == 'cracks':
        r = np.random.RandomState(3)
        for _ in range(16):
            q = r.rand() * math.tau; x = y = C; w = 4
            while math.hypot(x - C, y - C) < 126: nx, ny = x + math.cos(q) * 9, y + math.sin(q) * 9; g.line((x, y, nx, ny), fill=255, width=max(1, int(w))); x, y = nx, ny; q += (r.rand() - .5) * 1.1; w *= .9
    elif kind == 'petals':
        r = np.random.RandomState(4)
        for _ in range(420): q, e = r.rand() * math.tau, r.rand() ** .5 * 126; x, y, s = C + math.cos(q) * e, C + math.sin(q) * e, 1 + r.rand() * 2; g.ellipse((x - s, y - s * .6, x + s, y + s * .6), fill=int(120 + r.rand() * 135))
    else:
        for k in range(0, n, 16): g.line((k, 0, k, n), fill=190); g.line((0, k, n, k), fill=190)
        g.ellipse((3, 3, 252, 252), outline=255, width=3); g.ellipse((70, 70, 185, 185), outline=255, width=2)
    m = np.asarray(im, np.float32) * (d <= .99) * np.clip((1 - d) * 9 + .35, 0, 1)
    return Image.merge('RGBA', (Image.new('L', (n, n), 255),) * 3 + (Image.fromarray(m.astype(np.uint8)),))


def main(out):
    os.makedirs(out, exist_ok=True); total = 0
    for k, v in list(globals().items()):
        if k.startswith('s_'):
            a = np.clip(v() + (R.rand(H, W, 1) - .5) * 5, 0, 255).astype(np.uint8); p = os.path.join(out, k[2:] + '.png')
            Image.fromarray(a).quantize(40, dither=Image.Dither.NONE).save(p, optimize=True); total += os.path.getsize(p)
    for k in ('circle', 'water', 'tiles', 'cracks', 'petals', 'grid'):
        p = os.path.join(out, 'floor_' + k + '.png'); im = f_floor(k); a = np.asarray(im).copy(); a[..., 3] = a[..., 3] // 16 * 17; Image.fromarray(a).save(p, optimize=True); total += os.path.getsize(p)
    n = noise(W, H, 12, 77, 5); b = noise(W, H, 5, 78, 3); a = np.zeros((H, W, 3), np.float32) + 6; a = mix(a, (54, 40, 78), (1 - abs(n - .5) * 26) * .8); a = mix(a, (22, 16, 34), (b - .5) * 2)
    p = os.path.join(out, 'shell.png'); Image.fromarray(a.astype(np.uint8)).quantize(16).save(p, optimize=True); total += os.path.getsize(p)
    print('bytes', total)


if __name__ == '__main__':
    main(sys.argv[1])
