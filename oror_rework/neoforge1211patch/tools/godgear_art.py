"""godgear_art.py <textures/item out dir> <preview.png>: the 41 gods' charms and foci, 82 icons drawn one by one as what their
names say (r113, the user: "アイテムのデザインも見直して ちょいダサい"): ten had been the same ring, seven the same stone on a stand.
32 x 32, on items_art's material grid."""
import math, os, sys
from PIL import Image, ImageDraw
import items_art as I
from items_art import sparkle

T = math.tau


def R(name, h, lift=0.0):
    """A five-tone ramp from one colour: dark and cool below, light and warm above."""
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5)); out = []
    for k, w in ((0.24, None), (0.5, None), (0.8, None), (1.0, 0.22), (1.0, 0.68)):
        c = [r * k, g * k, b * k]
        if w is None: c = [c[0] * 0.94, c[1] * 0.96, min(255, c[2] * 1.08 + 6)]
        else: c = [v + (255 - v) * w for v in c]
        out.append('#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in c))
    I.RAMPS[name] = out; return name


for n, h in dict(blk='#34303e', red='#d8283a', rose='#ff6a9a', pink='#ffa8c8', sky='#5ab4ff', sea='#1e6ad0', deep='#143a86', aqua='#3cd8d8', vio='#8a4ce0', lil='#c0a0ff', grn='#4cc060', moss='#5a7a3a',
                 stone='#8a8a86', bone='#e4d8bc', org='#ff8a2a', yel='#ffd23a', sil='#c8d2e0', wht='#f4f4fa', brn='#7a5030', crm='#f4e2b8', nav='#22305e', tl='#28b0a8', cop='#c8743c', gry='#686e7a', ink='#201c28').items(): R(n, h)
I.GLOW |= {'g_red', 'g_vio', 'g_aq', 'g_yel', 'g_wht', 'g_grn', 'g_org', 'g_pnk'}
for n, h in dict(g_red='#ff3a3a', g_vio='#b060ff', g_aq='#50f0ff', g_yel='#ffe05a', g_wht='#eaf6ff', g_grn='#70ff8a', g_org='#ff9a30', g_pnk='#ff80c8').items(): R(n, h)

class Canvas(I.Canvas):
    def rect(self, x0, y0, x1, y1, m, tone=None): super().rect(*(int(math.floor(v + 0.01)) for v in (x0, y0, x1, y1)), m, tone)


A = {}


def art(f):
    A[f.__name__] = f; return f


# ------------------------------------------------------------------------------------------------ parts
def band(c, m, cx=16, cy=19.5, ro=10, ri=6.8, sq=0.94):
    """A ring standing a little turned: its inside seen behind."""
    c.ring(cx, cy, ro, ri, m, ry=sq)
    c.each(lambda x, y, px, py: (m, 1) if ri - 0.2 <= math.hypot(px - cx, (py - cy) / sq) <= ri + 0.9 and py < cy else None)
    for a in range(200, 262, 3): c.px(cx + math.cos(math.radians(a)) * (ro - 1.2), cy + math.sin(math.radians(a)) * (ro - 1.2) * sq, m, 4)


def cut(c, cx, cy, r, m, sides=6, turn=0.0, glow=None):
    """A cut stone: facets round a table."""
    P = [(cx + math.cos(turn + T * i / sides) * r, cy + math.sin(turn + T * i / sides) * r) for i in range(sides)]
    q = [(cx + (x - cx) * 0.5, cy + (y - cy) * 0.5) for x, y in P]
    for i in range(sides):
        a, b = P[i], P[(i + 1) % sides]; mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        c.poly([a, b, q[(i + 1) % sides], q[i]], m, 3 if mx + my < -r * 0.5 else 1 if mx + my > r * 0.5 else 2)
    c.poly(q, glow or m, 4)


def chain(c, m, x=16, y0=1, y1=8, w=9):
    for i in range(9):
        t = i / 8; c.px(x - w * (1 - t) ** 0.8, y0 + (y1 - y0) * t, m, 3 if i % 2 else 1); c.px(x + w * (1 - t) ** 0.8, y0 + (y1 - y0) * t, m, 3 if i % 2 else 1)


def crown(c, m, xs, y0=25, tops=None, band_h=4, cap=None):
    """Points on a band, seen from a little above."""
    x0, x1 = xs[0] - 2, xs[-1] + 2; tops = tops or [10] * len(xs); yb = y0 - band_h
    if cap: c.ellipse(16, yb - 1, (x1 - x0) / 2 - 2, 3.4, cap, 1)
    p = [(x0, y0 - 1)]
    for i, (x, t) in enumerate(zip(xs, tops)):
        p += [(x - 2.2, yb - 1), (x, t), (x + 2.2, yb - 1)] if 0 < i < len(xs) - 1 else [(x + (-2 if i == 0 else 0), t), (x + 2.2 if i == 0 else x - 2.2, yb - 1)] if i == 0 else [(x - 2.2, yb - 1), (x + 2, t)]
    p += [(x1, y0 - 1)]; c.poly(p, m)
    c.each(lambda x, y, px, py: m if abs(px - 16) <= (x1 - x0) / 2 and yb - 0.6 + 2 * (1 - ((px - 16) / ((x1 - x0) / 2)) ** 2) <= py <= y0 - 0.5 + 2.4 * (1 - ((px - 16) / ((x1 - x0) / 2)) ** 2) else None)
    for x in range(int(x0) + 1, int(x1)):
        u = 1 - ((x - 16) / ((x1 - x0) / 2)) ** 2; c.px(x, yb - 0.2 + 2 * max(0, u), m, 4); c.px(x, y0 - 0.9 + 2.4 * max(0, u), m, 1)


def feather(c, m, quill, bend=0.0, tip=(26, 4), root=(6, 28), w=5.0, barbs=True, edge=None):
    dx, dy = tip[0] - root[0], tip[1] - root[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L

    def f(x, y, px, py):
        t = ((px - root[0]) * ux + (py - root[1]) * uy) / L; s = (px - root[0]) * -uy + (py - root[1]) * ux + bend * math.sin(t * math.pi)
        if not 0.18 < t < 1.02: return None
        W = w * math.sin(min(1, (t - 0.16) / 0.86) ** 0.75 * math.pi) ** 0.7 + 0.2
        if abs(s) > W: return None
        k = int((t * L + abs(s) * 0.9) * 1.0)
        if barbs and k % 7 == 0 and abs(s) > W * 0.45: return None
        if edge and abs(s) > W - 1.3: return (edge, 3 if s < 0 else 2)
        return (m, (3 if s < 0 else 1) + (1 if k % 3 == 0 else 0))
    c.each(f)
    P = [(root[0] + ux * L * t + uy * bend * math.sin(t * math.pi), root[1] + uy * L * t - ux * bend * math.sin(t * math.pi)) for t in [i / 10 for i in range(11)]]
    c.path(P, 1.1, quill, 3)


def staff(c, m, x0=6, y0=28, x1=20, y1=12, w=2.4, rings=None):
    c.line(x0, y0, x1, y1, w, m); c.line(x0 - 0.4, y0 - 0.6, x1 - 0.4, y1 - 0.6, 0.8, m, 4)
    for t in (0.06, 0.55, 0.9):
        if rings: c.line(x0 + (x1 - x0) * t - 1.2, y0 + (y1 - y0) * t - 1.2, x0 + (x1 - x0) * t + 1.2, y0 + (y1 - y0) * t + 1.2, 1.4, rings)


def book(c, m, page, trim):
    c.poly([(5, 6), (21, 3), (26, 6), (26, 27), (10, 30), (5, 27)], page, 2)
    for i in range(3): c.line(22.5 + i, 5 + i * 0.5, 22.5 + i, 28, 0.8, page, 1 + i)
    c.poly([(5, 6), (21, 3), (21, 25), (5, 28)], m); c.line(6, 7, 6, 27, 2, m, 1)
    for x, y in ((7, 7), (19, 5), (7, 25), (19, 23)): c.rect(x, y, x + 1, y + 1, trim, 3)
    c.line(5, 28, 10, 30, 1, m, 1); c.line(10, 30, 26, 27, 1.2, m, 1)


def scroll(c, page, rod, y0=5, y1=27, x0=8, x1=24):
    c.rect(x0, y0, x1, y1, page); c.rect(x0 - 2, y0 - 2, x1 + 2, y0 + 1, page, 3); c.rect(x0 - 2, y1 - 1, x1 + 2, y1 + 2, page, 1)
    for y in (y0 - 1, y1 + 0): c.rect(x0 - 4, y, x0 - 3, y + 1, rod, 3); c.rect(x1 + 3, y, x1 + 4, y + 1, rod, 2)


def card(c, x, y, w, h, face, trim, turn=0.0):
    def f(px_, py_, px, py):
        dx, dy = px - x, py - y; u = dx * math.cos(turn) + dy * math.sin(turn); v = -dx * math.sin(turn) + dy * math.cos(turn)
        if abs(u) > w / 2 or abs(v) > h / 2: return None
        return (trim, 3) if abs(u) > w / 2 - 1.1 or abs(v) > h / 2 - 1.1 else (face, 3 if u + v < 0 else 2)
    c.each(f)


def leaf(c, x, y, a, L, m, w=0.36):
    def f(px_, py_, px, py):
        dx, dy = px - x, py - y; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
        if not 0 <= u <= L or abs(v) > math.sin(u / L * math.pi) ** 0.8 * L * w: return None
        return (m, 4 if abs(v) < 0.5 else 3 if v < 0 else 1)
    c.each(f)


def horn(c, pts, r0, m, rings=None, tip=None):
    n = 26
    for i in range(n):
        t = i / (n - 1); k = t * (len(pts) - 1); j = min(len(pts) - 2, int(k)); u = k - j
        x, y = pts[j][0] * (1 - u) + pts[j + 1][0] * u, pts[j][1] * (1 - u) + pts[j + 1][1] * u; r = r0 * (1 - t) ** 0.8 + 0.4
        mm = tip if tip and t > 0.72 else m
        c.each(lambda a, b, px, py: (mm, 3 if (px - x) + (py - y) < -r * 0.3 else 1 if (px - x) + (py - y) > r * 0.6 else 2) if math.hypot(px - x, py - y) <= r else None)
        if rings and i % 5 == 0 and t < 0.7: c.each(lambda a, b, px, py: (mm, 1) if abs(math.hypot(px - x, py - y) - r + 0.5) < 0.6 else None)


def eye(c, x, y, rx, ry, iris, white='wht'):
    c.ellipse(x, y, rx, ry, white, 3); c.ellipse(x, y, ry * 0.86, ry * 0.92, iris, 3); c.ellipse(x, y, ry * 0.36, ry * 0.8, 'ink', 0); c.px(x - ry * 0.5, y - ry * 0.5, 'wht', 4)


def star(c, x, y, r, m, tone=4):
    c.poly([(x + math.cos(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45), y + math.sin(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)], m, tone)


def bow_cloth(c, x, y, m):
    for s in (-1, 1): c.poly([(x, y), (x + s * 5, y - 3), (x + s * 5, y + 3)], m); c.poly([(x, y), (x + s * 3.4, y + 6), (x + s * 0.8, y + 5)], m)
    c.rect(x - 1, y - 1, x + 1, y + 1, m, 3)


# ------------------------------------------------------------------------------------------------ the gods', charm and focus
@art
def ain_sof_aur(c, f):
    if not f:
        crown(c, 'wht', [6, 11, 16, 21, 26], 27, [15, 12, 8, 12, 15], cap='lil')
        c.ring(16, 6, 5.5, 4.4, 'g_yel', 3, ry=0.5); cut(c, 16, 23.6, 2.6, 'vio', 4); [c.px(x, y, 'g_vio', 4) for x, y in ((7, 23), (25, 23), (11, 25), (21, 25), (6, 13), (26, 13))]
    else:
        c.line(8, 28, 13, 21, 3, 'gold'); c.ring(18, 13, 11, 8.6, 'gold'); c.ellipse(18, 13, 8.6, 8.6, 'nav', 2)
        c.poly([(18, 4), (24, 7), (26.6, 13), (24, 19), (18, 22), (20, 13)], 'lil', 3); c.path([(18, 4), (20, 9), (17, 13), (20, 17), (18, 22)], 1, 'g_wht', 4)
        star(c, 13.5, 11, 3, 'g_yel'); star(c, 22.6, 14, 2.4, 'nav', 0); sparkle(c, 14, 17); cut(c, 18, 2.6, 1.8, 'vio', 4)


@art
def angra_mainyu(c, f):
    if not f:
        band(c, 'blk')
        for a in range(20, 170, 25): x, y = 16 + math.cos(math.radians(a)) * 10, 19.5 + math.sin(math.radians(a)) * 9.6; c.line(x, y, x + math.cos(math.radians(a)) * 2.4, y + math.sin(math.radians(a)) * 2.4, 1.2, 'blk')
        c.poly([(16, 1), (24, 8), (16, 14), (8, 8)], 'blk'); eye(c, 16, 7.6, 5.6, 3.4, 'g_red', 'red')
    else:
        c.poly([(6, 8), (26, 8), (23, 17), (18, 21), (14, 21), (9, 17)], 'blk'); c.line(16, 20, 16, 26, 3, 'blk'); c.ellipse(16, 27.6, 7, 2.2, 'blk'); c.ellipse(16, 8.6, 10, 2.4, 'ink', 0)
        for x, y, h in ((12, 9, 6), (16, 9, 8), (20, 9, 5), (9, 9, 3.6), (23, 9, 4)): c.poly([(x - 1.8, y), (x, y - h), (x + 1.8, y)], 'g_red', 3); c.line(x, y - h + 1, x, y, 0.8, 'g_red', 4)
        c.path([(10, 13), (16, 17), (22, 13)], 1, 'g_red', 2); c.px(16, 23, 'g_red', 4); c.line(25, 10, 25.4, 15, 1, 'g_red', 3)


@art
def arcana(c, f):
    if not f:
        card(c, 11, 17, 12, 20, 'nav', 'gold', -0.32); card(c, 21, 17, 12, 20, 'red', 'gold', 0.32); card(c, 16, 15.5, 13, 23, 'crm', 'gold')
        c.orb(16, 12.5, 3.4, 'g_yel', spec=False); [c.line(16 + math.cos(a) * 4, 12.5 + math.sin(a) * 4, 16 + math.cos(a) * 5.2, 12.5 + math.sin(a) * 5.2, 0.9, 'g_org', 3) for a in [i * T / 8 for i in range(8)]]
        c.each(lambda x, y, px, py: ('vio', 3) if math.hypot(px - 16, py - 22) < 2.6 and math.hypot(px - 17.4, py - 21.4) > 2.2 else None)
    else:
        feather(c, 'wht', 'gold', bend=2.4, w=5.8, edge='yel'); c.path([(6, 28), (10, 29), (13, 26), (10, 24), (8, 26)], 0.9, 'g_vio', 3); cut(c, 7, 27, 2, 'vio', 4); sparkle(c, 27, 14, 'g_yel', True); sparkle(c, 12, 6, 'g_yel')


@art
def bahamut(c, f):
    if not f:
        chain(c, 'sil', y1=7)
        for y, xs in ((11, (11, 16, 21)), (16, (8.6, 13.5, 18.5, 23.4)), (21, (11, 16, 21)), (26, (13.6, 18.4))):
            for x in xs[::-1]: c.each(lambda a, b, px, py, x=x, y=y: ('sea' if (x + y) % 2 else 'sky', 4 if py < y - 1.8 else 3 if px < x else 1) if ((px - x) / 3) ** 2 + ((py - y) / 3.6) ** 2 <= 1 else None)
        c.orb(16, 9, 2.8, 'wht')
    else:
        staff(c, 'rose', 5, 29, 17, 15, 2.8)
        for p in (((17, 15), (17, 8), (13, 4)), ((17, 15), (22, 11), (22, 4)), ((22, 11), (27, 9)), ((13, 19), (9, 16), (9, 12)), ((17, 9), (20, 6)), ((20, 13), (27, 15), (28, 19))): c.path(p, 2.2, 'rose'); c.px(p[-1][0], p[-1][1], 'pink', 4)
        c.orb(17.5, 13.5, 3.6, 'wht'); [c.px(x, y, 'aqua', 4) for x, y in ((26, 5), (6, 9), (12, 11), (25, 22))]


@art
def berit(c, f):
    if not f:
        band(c, 'gold'); c.line(7, 5, 25, 5, 1.6, 'gold'); c.line(16, 3, 16, 11, 2, 'gold')
        for s, m in ((-1, 'grn'), (1, 'vio')): x = 16 + s * 8; c.line(x, 5, x - 2, 8, 0.7, 'gold', 1); c.line(x, 5, x + 2, 8, 0.7, 'gold', 1); cut(c, x, 9.6, 3, m, 4)
    else:
        c.poly([(7, 15), (25, 15), (27, 29), (5, 29)], 'stone'); [c.line(6, y, 26, y, 0.8, 'stone', 1) for y in (19, 24)]; [c.line(x, y, x, y + 4, 0.8, 'stone', 1) for x, y in ((11, 15), (21, 15), (9, 24), (23, 24))]
        c.poly([(12, 28.6), (12, 23), (16, 20), (20, 23), (20, 28.6)], 'g_org', 3); c.poly([(14, 28.6), (14, 25), (16, 23), (18, 25), (18, 28.6)], 'g_yel', 4)
        c.orb(16, 10, 5, 'gold'); c.ellipse(16, 11, 3.4, 3, 'g_grn', 3); c.line(16, 1, 16, 6, 2.6, 'gold'); c.path([(19, 7), (25, 5), (26, 13)], 1.2, 'cop')


@art
def brutality(c, f):
    if not f:
        for i in range(8):
            a = T * i / 8 + 0.4; x, y = 16 + math.cos(a) * 10, 17 + math.sin(a) * 10; tx, ty = -math.sin(a) * 3.2, math.cos(a) * 3.2; c.line(x - tx, y - ty, x + tx, y + ty, 2.2, 'bone')
            for s in (-1, 1): c.ellipse(x + s * tx * 1.1, y + s * ty * 1.1, 1.8, 1.8, 'bone')
        c.orb(16, 7.5, 5.4, 'bone', spec=False); c.rect(13, 11, 18, 13, 'bone', 2); [c.ellipse(x, 7.6, 1.5, 1.8, 'g_red', 2) for x in (13.6, 18.4)]; [c.px(x, 13, 'ink', 0) for x in (14, 16, 18)]; c.px(16, 10, 'ink', 0)
    else:
        c.poly([(9, 29), (9, 19), (23, 19), (23, 29)], 'gry'); c.rect(8, 19, 24, 21, 'red'); c.rect(9, 7, 23, 18, 'gry')
        for i in range(4): c.rect(8 + i * 4, 5, 10 + i * 4, 12, 'sil'); c.poly([(8 + i * 4, 5), (9.5 + i * 4, 1), (11 + i * 4, 5)], 'red'); c.line(8 + i * 4, 9, 11 + i * 4, 9, 0.8, 'gry', 0)
        c.rect(5, 12, 8, 18, 'sil'); c.poly([(6, 12), (12, 13), (12, 16), (6, 17)], 'sil'); c.orb(16, 16, 2.2, 'g_red', spec=False); [c.px(x, y, 'red', 3) for x, y in ((14, 24), (18, 26), (20, 23), (12, 27))]


@art
def chaos(c, f):
    if not f:
        def sp(x, y, px, py):
            dx, dy = px - 15, py - 17; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
            if r > 12.5 - 2.6 * math.sin(a * 0.5 + 0.9): return None
            k = (r / 3.4 - a / T) % 1; return ('g_vio', 3) if k < 0.16 else ('vio' if k < 0.5 else 'blk', 3 if k < 0.6 else 1)
        c.each(sp); c.poly([(22, 8), (30, 4), (26, 15)], 'blk'); eye(c, 14.6, 17, 3.6, 2.5, 'g_org', 'yel'); [c.line(x, y, x2, y2, 1.4, 'blk') for x, y, x2, y2 in ((4, 14, 1, 11), (6, 26, 3, 29), (16, 29, 17, 31))]
    else:
        def rb(x, y, px, py):
            d = math.hypot(px - 16, py - 15)
            if d > 9: return None
            m = ('g_red', 'g_org', 'g_yel', 'g_grn', 'g_aq', 'g_vio')[int((math.atan2(py - 15, px - 16) / T * 6 + d * 0.32) % 6)]; return (m, 4 if d < 3 else 3)
        c.each(rb); c.ellipse(16, 15, 2.4, 2.4, 'g_wht', 4)
        for p in (((5, 9), (9, 5), (11, 9), (7, 13)), ((21, 5), (27, 9), (25, 14), (22, 9)), ((4, 18), (8, 17), (11, 24), (7, 25)), ((24, 18), (28, 19), (25, 25), (21, 23))): c.poly(p, 'blk')
        c.poly([(9, 27), (23, 27), (21, 31), (11, 31)], 'blk'); c.line(16, 24, 16, 28, 2.4, 'blk')


@art
def cursed_love(c, f):
    if not f:
        for a in range(5): leaf(c, 16 + math.cos(a * T / 5 - 1.57) * 3, 15 + math.sin(a * T / 5 - 1.57) * 3, a * T / 5 - 1.57, 12, 'blk', 0.42)
        for a in range(5): leaf(c, 16, 15, a * T / 5 - 0.94, 8, 'vio', 0.4)
        c.poly([(16, 20), (11.4, 14.6), (12, 12), (14.4, 11.4), (16, 13), (17.6, 11.4), (20, 12), (20.6, 14.6)], 'g_pnk', 3); c.px(13, 13, 'g_pnk', 4); c.line(16, 27, 16, 31, 1.2, 'gold'); c.px(16, 30, 'g_pnk', 4)
    else:
        def ht(x, y, px, py):
            u, v = (px - 16) / 11, (18 - py) / 10.5; k = (u * u + v * v - 0.62) ** 3 - u * u * v ** 3 * 1.15
            if k > 0: return None
            k2 = ((u * 1.18) ** 2 + (v * 1.18) ** 2 - 0.62) ** 3 - (u * 1.18) ** 2 * (v * 1.18) ** 3 * 1.15
            if k2 > 0: return ('glass', 3 if u + -v < 0 else 1)
            return ('rose' if py > 14 + math.sin(px * 0.9) * 0.8 else 'glass', 3 if u < -0.1 else 2)
        c.each(ht); c.rect(14, 5, 18, 9, 'glass', 3); c.rect(13, 2, 19, 4, 'blk'); c.line(10, 14, 10, 18, 1.3, 'wht', 4); [c.px(x, y, 'g_pnk', 4) for x, y in ((14, 20), (18, 17), (16, 23), (20, 20))]; bow_cloth(c, 16, 7, 'red')


@art
def demiurgos(c, f):
    if not f:
        c.poly([(16, 1), (26, 8), (28, 18), (16, 31), (4, 18), (6, 8)], 'nav'); c.poly([(16, 4), (23.6, 9.6), (25, 17), (16, 27), (7, 17), (8.4, 9.6)], 'vio')
        for k in (0, 1, 2): c.path([(9 + k, 10 + k * 5), (16, 14 + k * 5), (23 - k, 10 + k * 5)], 0.9, 'g_aq', 3)
        c.line(16, 5, 16, 26, 1, 'g_wht', 3); sparkle(c, 11, 7, 'g_wht', True)
    else:
        def rb(x, y, px, py):
            d = math.hypot(px - 16, py - 13)
            if d > 9.4: return None
            k = (px + py) * 0.24 + math.sin(px * 0.5) * 0.7; return (('g_pnk', 'g_yel', 'g_grn', 'g_aq', 'g_vio')[int(k) % 5], 4 if (px - 12) ** 2 + (py - 9) ** 2 < 7 else 1 if d > 8 and px + py > 30 else 3)
        c.each(rb); [horn(c, p, 1.9, 'nav') for p in (((9, 29), (4, 20), (9, 14)), ((23, 29), (28, 20), (23, 14)), ((16, 30), (16, 25), (16, 20)))]; c.rect(9, 28, 23, 30, 'nav')


@art
def elseria(c, f):
    if not f:
        c.path([(10, 4), (12, 1.6), (14, 3), (13, 6)], 1, 'gold', 3); c.path([(21, 7), (23, 4.6), (25, 6), (24, 9)], 1, 'gold', 3)
        for x, y, s in ((12, 10, 1.0), (23, 14, 0.8)):
            c.line(x + 1, y - 4, x, y, 0.9, 'gold', 3); star(c, x, y, 3.2 * s, 'gold', 3)
            c.each(lambda a, b, px, py: ('sky', 4 if px < x - 0.8 and py < y + 8 * s else 3 if px < x + 1 else 1) if y + 3 * s < py < y + 16 * s and abs(px - x) < 4.4 * s * math.sin(min(1, ((py - y - 3 * s) / (13 * s))) ** 0.6 * math.pi) ** 0.8 + 0.4 else None)
    else:
        c.ring(16, 13, 11, 9.4, 'gold', ry=1); c.ring(16, 13, 10, 8.8, 'gold', 3, ry=0.36); c.each(lambda x, y, px, py: ('gold', 2) if 8.8 <= math.hypot((px - 16) / 0.4, py - 13) <= 10.6 else None)
        c.orb(16, 13, 4.6, 'sea'); [c.px(x, y, 'g_wht', 4) for x, y in ((14, 12), (18, 15), (16, 10), (7, 5), (26, 20), (24, 5))]; c.line(16, 24, 16, 28, 2, 'gold'); c.ellipse(16, 29, 6, 1.8, 'gold'); star(c, 16, 1.8, 2.4, 'g_yel')


@art
def enkou(c, f):
    if not f:
        chain(c, 'gry', y1=6); c.poly([(16, 5), (25, 10), (24, 21), (16, 30), (8, 21), (7, 10)], 'ink'); c.poly([(16, 8), (22, 11.6), (21.4, 20), (16, 26.4), (10.6, 20), (10, 11.6)], 'deep')
        for k in range(3): c.path([(10.6, 13 + k * 4), (13, 11.6 + k * 4), (16, 13.4 + k * 4), (19, 11.6 + k * 4), (21.4, 13 + k * 4)], 1, 'aqua', 3 - k // 2)
        c.ellipse(16, 17.6, 2.2, 3, 'g_red', 3); c.line(16, 15.4, 16, 20, 0.8, 'ink', 0)
    else:
        c.orb(16, 14, 9.6, 'deep'); c.orb(16, 15, 6, 'sea', spec=False); c.orb(16, 16, 3, 'g_aq', spec=False); [c.px(x, y, 'aqua', 4) for x, y in ((12, 10), (20, 11), (18, 7), (13, 19), (21, 18))]
        for s in (-1, 1): horn(c, [(16 + s * 5, 30), (16 + s * 12, 26), (16 + s * 11, 18), (16 + s * 8, 13)], 2.4, 'vio'); [c.px(16 + s * x, y, 'pink', 3) for x, y in ((10, 26), (10.6, 22), (9.6, 18))]
        c.poly([(9, 31), (12, 26), (20, 26), (23, 31)], 'vio')


@art
def eomaia(c, f):
    if not f:
        for i in range(17):
            a = math.pi * i / 16; c.px(16 + math.cos(a) * 13, 6 + math.sin(a) * 8, 'brn', 3 if i % 2 else 1); c.px(16 + math.cos(a) * 13, 7 + math.sin(a) * 8, 'brn', 1)
        for x, y, L, b in ((6, 11, 8, -1), (11, 14, 11, -1), (16, 14, 15, 0), (21, 14, 11, 1), (26, 11, 8, 1)): horn(c, [(x, y), (x - b * 1.6, y + L * 0.5), (x + b * 1.0, y + L)], 2.3, 'bone'); c.rect(x - 2, y - 2, x + 1, y, 'cop')
        [c.px(x, y, 'g_grn', 4) for x, y in ((6, 10), (16, 13), (26, 10))]
    else:
        horn(c, [(8, 9), (7, 18), (12, 26), (21, 26), (28, 18)], 5.4, 'bone', rings=True, tip='brn'); c.ellipse(8, 8, 6.2, 3.2, 'gold'); c.ellipse(8, 8, 4.2, 1.9, 'ink', 0)
        c.path([(12, 13), (20, 11), (25, 18)], 1, 'red', 3); c.poly([(18, 11), (16, 18), (18, 17), (19, 20), (21, 12)], 'red'); c.px(11, 21, 'g_grn', 4); c.px(16, 25, 'g_grn', 4)


@art
def fallen_savior(c, f):
    if not f:
        c.poly([(10, 17), (6, 30), (10, 27), (14, 30), (16, 20)], 'nav'); c.poly([(22, 17), (26, 30), (22, 27), (18, 30), (16, 20)], 'red')
        for s in (-1, 1):
            for k in range(3 if s < 0 else 2): leaf(c, 16 + s * 5, 11 + k * 2, math.pi / 2 - s * (math.pi / 2 + 0.55 - k * 0.42), 10 - k * 1.6, 'wht', 0.2)
        c.orb(16, 13, 7, 'sil', spec=False); c.ring(16, 13, 7, 5.6, 'gold'); star(c, 16, 13, 4.8, 'g_yel', 3); c.path([(16, 7), (15, 11), (17, 14), (15, 19)], 0.9, 'ink', 0)
    else:
        c.line(16, 3, 16, 30, 3.4, 'sil'); c.line(6, 12, 26, 12, 3.4, 'sil'); c.ring(16, 12, 7.6, 6, 'gold'); cut(c, 16, 12, 3.4, 'red', 4, glow='g_red')
        for x, y in ((16, 3), (6, 12), (26, 12)): c.poly([(x - 2.4, y), (x, y - 2.4), (x + 2.4, y), (x, y + 2.4)], 'gold')
        c.poly([(14, 27), (18, 27), (16, 32)], 'sil'); c.path([(11, 17), (8, 22), (11, 25)], 0.9, 'gold', 3); c.px(20, 24, 'red', 3); c.px(20, 25, 'red', 2)


@art
def ferdinand(c, f):
    if not f:
        for i in range(12): a = i * T / 12; c.rect(16 + math.cos(a) * 11.4 - 1, 18 + math.sin(a) * 11.4 - 1, 16 + math.cos(a) * 11.4 + 1, 18 + math.sin(a) * 11.4 + 1, 'cop')
        c.orb(16, 18, 11, 'cop', spec=False); c.ellipse(16, 18, 8.6, 8.6, 'crm', 3); [c.px(16 + math.cos(i * T / 12) * 7.2, 18 + math.sin(i * T / 12) * 7.2, 'ink', 0) for i in range(12)]
        c.line(16, 18, 16, 12, 1.3, 'ink', 0); c.line(16, 18, 20.4, 20, 1.3, 'red', 2); c.ring(20, 23, 2.6, 1.3, 'gold', 3); c.ring(16, 4, 3, 1.7, 'gold'); c.rect(14, 5, 17, 7, 'gold')
    else:
        c.line(7, 27, 20, 13, 4.4, 'cop'); c.line(6.6, 26.4, 19.4, 12.6, 1, 'cop', 4); c.ring(23, 9, 6.4, 3, 'sil'); c.poly([(23, 9), (32, 2), (30, 0), (24, 2)], 'sil'); c.each(lambda x, y, px, py: None)
        for y in range(0, 8):
            for x in range(24, 32):
                if x - y > 21 and x + y < 36 and math.hypot(x - 23, y - 9) > 3 and x - 23 > (9 - y) * 0.55 and x - 23 < (9 - y) * 1.6: c.clear(x, y)
        c.line(4, 10, 14, 20, 1.6, 'sil'); c.poly([(2, 7), (6, 9), (5, 12), (1, 10)], 'sil'); c.ring(13.5, 20, 4, 2, 'gold'); c.orb(13.5, 20, 1.8, 'g_aq', spec=False); c.rect(4, 26, 8, 30, 'brn')


@art
def forbidden_arcana(c, f):
    if not f:
        for i in range(11):
            if i in (8, 9): continue
            a = i * T / 11 + 0.3; x, y = 16 + math.cos(a) * 10.4, 17 + math.sin(a) * 10.4; c.each(lambda p, q, px, py: ('vio' if i % 2 else 'blk', 3 if px + py < x + y else 1) if 1.4 <= math.hypot(((px - x) * -math.sin(a) + (py - y) * math.cos(a)) / 1.6, (px - x) * math.cos(a) + (py - y) * math.sin(a)) <= 2.9 else None)
        eye(c, 16, 17, 6, 4, 'g_vio', 'lil'); [c.px(x, y, 'g_vio', 4) for x, y in ((24, 5), (27, 9), (21, 3), (28, 5))]
    else:
        book(c, 'ink', 'crm', 'vio'); eye(c, 13, 15, 5.4, 3.8, 'g_vio', 'lil')
        for p in (((26, 26), (30, 22), (28, 17)), ((22, 28), (25, 31), (30, 30)), ((6, 27), (2, 28), (1, 23)), ((25, 8), (29, 6), (30, 10))): horn(c, p, 1.7, 'vio')


@art
def gokuka(c, f):
    if not f:
        c.poly([(9, 4), (23, 4), (23, 26), (21, 24), (19, 27), (16, 24), (13, 27), (11, 24), (9, 26)], 'crm'); c.rect(9, 4, 22, 5, 'red'); c.ring(16, 11, 3.6, 2.4, 'red', 2); c.line(16, 6, 16, 23, 1.2, 'red', 2)
        for y, w in ((16, 4), (19, 5), (22, 3)): c.line(16 - w, y, 16 + w, y, 1.1, 'red', 2)
        c.path([(5, 2), (16, 1), (27, 2)], 1.6, 'red'); c.orb(26, 6, 2.6, 'gold'); c.orb(6, 6, 2.6, 'gold'); [leaf(c, x, y, a, 4, 'pink', 0.4) for x, y, a in ((25, 22, 0.6), (4, 17, 2.0), (26, 14, 5.4))]
    else:
        c.orb(16, 22, 8.6, 'blk'); c.orb(16, 11, 5.4, 'blk'); c.rect(14, 3, 17, 6, 'brn'); c.path([(10, 15.4), (16, 17), (22, 15.4)], 2, 'red'); bow_cloth(c, 20, 17, 'red')
        for k in range(5): leaf(c, 13.5, 23, k * T / 5 - 1.57, 4.4, 'g_pnk', 0.44)
        c.px(13, 23, 'yel', 4); c.path([(23, 24), (25, 27), (24, 31)], 1.4, 'ink', 1)


@art
def hakyoku(c, f):
    if not f:
        for s in (-1, 1): horn(c, [(16 + s * 7, 24), (16 + s * 13, 17), (16 + s * 11, 8), (16 + s * 5, 3)], 3.6, 'blk', tip='gold')
        horn(c, [(16, 23), (16, 15), (16, 9)], 2.6, 'blk', tip='gold'); c.each(lambda x, y, px, py: 'gold' if abs(px - 16) < 10 and 21.5 + 3 * (1 - ((px - 16) / 10) ** 2) < py < 26 + 3 * (1 - ((px - 16) / 10) ** 2) else None); cut(c, 16, 26, 2.8, 'red', 4, glow='g_red')
    else:
        P = [(16 + math.cos(T * i / 6 + 0.52) * 12.5, 16 + math.sin(T * i / 6 + 0.52) * 12.5) for i in range(6)]; c.poly(P, 'blk'); c.poly([(16 + (x - 16) * 0.72, 16 + (y - 16) * 0.72) for x, y in P], 'nav')
        for x, y in P: c.line(16 + (x - 16) * 0.3, 16 + (y - 16) * 0.3, 16 + (x - 16) * 0.86, 16 + (y - 16) * 0.86, 0.9, 'gold', 3)
        c.orb(16, 16, 4.4, 'g_org', spec=False); c.ring(16, 16, 6.2, 5.2, 'gold', 3); [c.px(x, y, 'g_yel', 4) for x, y in ((16, 7), (24, 11), (24, 20), (16, 25), (8, 20), (8, 11))]


@art
def hephaistos(c, f):
    if not f:
        c.ring(16, 16, 11, 7.6, 'gry'); c.ring(16, 16, 9.7, 8.9, 'g_aq', 3)
        for i in range(6): a = i * T / 6; x, y = 16 + math.cos(a) * 11.4, 16 + math.sin(a) * 11.4; c.rect(x - 2, y - 2, x + 1, y + 1, 'sil'); c.px(x, y, 'g_aq', 4); c.px(x - 1, y, 'g_aq', 3)
        cut(c, 16, 16, 3.6, 'tl', 6, glow='g_aq'); [c.px(16 + d, 16, 'g_aq', 3) for d in (-5, 5)]
    else:
        c.poly([(16, 2), (29, 9), (16, 16), (3, 9)], 'gry', 3); c.poly([(3, 9), (16, 16), (16, 31), (3, 23)], 'gry', 2); c.poly([(29, 9), (16, 16), (16, 31), (29, 23)], 'gry', 1)
        for p in (((16, 5), (22, 9), (16, 12), (10, 9), (16, 5)), ((6, 14), (12, 17.6), (12, 24), (6, 21)), ((26, 14), (20, 17.6), (20, 24), (26, 21))): c.path(p, 1, 'g_aq', 3)
        c.ellipse(16, 9, 2, 1.2, 'g_wht', 4); c.path([(3, 9), (16, 16), (29, 9)], 1, 'sil', 4); c.line(16, 16, 16, 30, 1, 'sil', 3)


@art
def huang_linghua(c, f):
    if not f:
        chain(c, 'gold', y1=7); c.poly([(16, 30), (5, 18), (5, 12), (9, 8), (14, 9), (16, 12), (18, 9), (23, 8), (27, 12), (27, 18)], 'red'); c.poly([(16, 25), (10, 17), (12, 13), (16, 17), (20, 13), (22, 17)], 'g_org', 3); c.poly([(16, 22), (13.6, 18), (16, 14), (18.4, 18)], 'g_yel', 4)
        c.path([(5, 14), (10, 21), (16, 22), (22, 21), (27, 14)], 1.4, 'gold'); [c.poly([(16 + s * 9, 8), (16 + s * 12, 3), (16 + s * 5, 7)], 'gold') for s in (-1, 1)]
    else:
        c.rect(9, 2, 23, 29, 'yel'); c.rect(9, 2, 23, 3, 'red'); c.rect(9, 28, 23, 29, 'red'); c.path([(12, 6), (20, 7), (13, 11), (20, 14), (13, 18), (19, 20), (14, 24)], 1.8, 'red', 2)
        c.px(20, 6, 'g_grn', 4); c.line(19, 5, 22, 4, 0.8, 'red', 2); [c.orb(x, y, 1.8, m, spec=False) for x, y, m in ((5, 9, 'g_grn'), (27, 15, 'g_aq'), (5, 22, 'g_org'))]


@art
def innocence(c, f):
    if not f:
        for s in (-1, 1): c.poly([(16, 14), (16 + s * 12, 6), (16 + s * 14, 14), (16 + s * 11, 21)], 'wht'); c.line(16 + s * 2, 14, 16 + s * 11, 12, 0.9, 'sil', 1); c.poly([(16, 15), (16 + s * 8, 30), (16 + s * 4, 28), (16 + s * 2, 30)], 'wht')
        for k in range(6): leaf(c, 16, 14, k * T / 6, 6, 'pink', 0.36)
        c.orb(16, 14, 2.4, 'yel')
    else:
        c.rect(6, 17, 26, 29, 'sky'); [c.rect(x, 17, x + 2, 29, 'wht', 3) for x in (9, 15, 21)]; c.rect(5, 15, 27, 17, 'pink'); c.poly([(5, 15), (2, 8), (24, 6), (27, 15)], 'pink', 1)
        c.path([(16, 15), (13, 12), (19, 10), (14, 7)], 1.2, 'sil', 3); star(c, 15, 5, 5, 'g_yel', 3); [c.px(x, y, m, 4) for x, y, m in ((8, 5, 'g_aq'), (24, 4, 'g_pnk'), (27, 9, 'g_grn'), (5, 11, 'g_vio'))]; eye(c, 16, 23, 3, 2, 'g_vio')


@art
def kokuhaku(c, f):
    if not f:
        for i in range(34):
            a = -1.2 + i / 33 * 5.6; r = 9.8; w = 3.3 - i / 33 * 2.4; x, y = 16 + math.cos(a) * r, 17 + math.sin(a) * r; c.ellipse(x, y, w, w, 'sil', 3 if i % 3 else 1)
        c.poly([(17, 10), (17, 4), (24, 3), (27, 8), (23, 12)], 'sil'); [c.line(22 + k, 4, 25 + k * 2, 0.6, 1, 'sil', 3) for k in (0, 2)]; c.px(21, 7, 'g_aq', 4); c.orb(13, 7.6, 3, 'sky'); c.poly([(17, 9), (14, 10), (18, 12)], 'sil', 1)
    else:
        c.line(5, 28, 26, 5, 5, 'nav'); c.line(4.4, 27, 25.4, 4, 1.1, 'nav', 4); [c.line(5 + 21 * t - 1.9, 28 - 23 * t - 1.9, 5 + 21 * t + 1.9, 28 - 23 * t + 1.9, 1.8, 'sil') for t in (0.02, 0.36, 0.68, 0.98)]
        c.path([(17, 14), (22, 18), (20, 25), (24, 28)], 1.5, 'wht'); c.path([(16, 15), (18, 21), (15, 26)], 1.5, 'wht'); c.px(12, 20, 'g_aq', 4); c.px(21, 10, 'g_aq', 4)


@art
def kurma(c, f):
    if not f:
        chain(c, 'brn', y1=6); c.orb(16, 18, 11.4, 'moss', ry=11, spec=False); c.poly([(16, 10), (22, 14), (22, 21), (16, 25), (10, 21), (10, 14)], 'grn'); c.poly([(11, 21), (16, 12), (18, 15), (19.4, 13.4), (22, 21)], 'stone'); c.poly([(14.6, 14.6), (16, 12), (17.4, 14.4)], 'wht', 4)
        for a in range(6): c.line(16 + math.cos(a * T / 6 + 0.52) * 7.4, 17.5 + math.sin(a * T / 6 + 0.52) * 7.4, 16 + math.cos(a * T / 6 + 0.52) * 11, 17.5 + math.sin(a * T / 6 + 0.52) * 10.6, 1, 'moss', 0)
    else:
        c.poly([(8, 27), (8, 8), (12, 3), (20, 3), (24, 8), (24, 27)], 'stone'); c.rect(5, 27, 27, 30, 'stone', 1); c.path([(12, 9), (20, 9)], 1, 'g_grn', 3); c.path([(16, 9), (16, 22)], 1, 'g_grn', 3); c.path([(12, 14), (16, 12), (20, 14)], 1, 'g_grn', 3); c.path([(12, 19), (16, 22), (20, 19)], 1, 'g_grn', 3)
        c.poly([(8, 27), (8, 20), (10, 23), (12, 27)], 'moss'); c.poly([(24, 8), (20, 3), (24, 4)], 'moss'); [c.px(x, y, 'grn', 3) for x, y in ((6, 26), (13, 26), (22, 26), (26, 26), (22, 6))]


@art
def lucifara(c, f):
    if not f:
        for s in (-1, 1):
            for k in range(4): leaf(c, 16 + s * 2, 13 + k * 1.6, math.pi / 2 - s * (math.pi / 2 + 0.75 - k * 0.42), 14 - k * 1.8, 'blk' if k % 2 == 0 else 'ink', 0.2)
        cut(c, 16, 15, 4.4, 'red', 6, 0.52, glow='g_red'); c.ring(16, 15, 5.4, 4.4, 'gold'); c.line(16, 20, 16, 24, 1, 'gold'); cut(c, 16, 27, 2.6, 'red', 4)
    else: feather(c, 'red', 'gold', bend=-2.6, tip=(27, 3), root=(6, 29), w=6.2, edge='rose'); [sparkle(c, x, y, 'g_pnk') for x, y in ((8, 9), (25, 21), (12, 5))]; c.orb(6.6, 28, 1.8, 'g_red', spec=False)


@art
def magna_mater(c, f):
    if not f:
        for i in range(14): a = i * T / 14; leaf(c, 16 + math.cos(a) * 8.6, 17 + math.sin(a) * 8.6, a + 1.9, 6.4, 'grn' if i % 2 else 'moss', 0.32)
        [c.ellipse(16 + math.cos(a) * 9, 17 + math.sin(a) * 9, 2, 2, 'pink', 3) for a in (0.6, 2.2, 3.9, 5.5)]; c.each(lambda x, y, px, py: ('crm', 4 if px < 14.6 and py < 16 else 3 if px < 17 else 1) if ((px - 16) / 4.2) ** 2 + ((py - 17.6) / (5.6 if py < 17.6 else 4.4)) ** 2 <= 1 else None); c.px(16, 18, 'g_yel', 4)
    else:
        staff(c, 'brn', 6, 29, 19, 14, 2.6); c.orb(21, 12, 5, 'cop', ry=5.8); c.path([(21, 7), (22, 3), (25, 1)], 1.4, 'grn'); leaf(c, 22, 5, -0.5, 8, 'grn', 0.34); leaf(c, 22, 5, -2.7, 7, 'grn', 0.34); c.path([(21, 9), (19, 12), (21, 16)], 1, 'g_yel', 4); c.path([(12, 22), (8, 20), (9, 17)], 1.2, 'grn')


@art
def mary_sue(c, f):
    if not f:
        c.poly([(11, 1), (22, 1), (22, 25), (16.5, 21), (11, 25)], 'vio'); c.line(12, 2, 12, 23, 1, 'gold', 3); c.line(21, 2, 21, 23, 1, 'gold', 3); star(c, 16.5, 9, 4.2, 'g_yel'); c.path([(14, 15), (16.5, 17), (19, 15)], 1, 'gold', 3)
        c.path([(16.5, 21), (17, 25)], 1, 'gold'); c.rect(15, 25, 18, 26, 'gold'); [c.line(15 + k, 27, 14.6 + k * 1.1, 31, 0.9, 'gold', 3 - k % 2) for k in range(4)]
    else:
        c.poly([(6, 5), (22, 3), (27, 7), (26, 27), (9, 29), (5, 25)], 'crm'); c.poly([(22, 3), (27, 7), (22, 8)], 'crm', 1); [c.line(9, 10 + k * 4, 22 - (k % 2) * 3, 9.4 + k * 4, 1, 'vio', 2) for k in range(5)]; star(c, 21, 20, 4.4, 'g_yel'); sparkle(c, 4, 4, 'g_yel', True); sparkle(c, 29, 14, 'g_pnk'); c.line(5, 25, 9, 29, 1.2, 'crm', 1)


@art
def mels(c, f):
    if not f:
        chain(c, 'gry', y1=6); P = [(16, 5), (26, 11), (26, 22), (16, 30), (6, 22), (6, 11)]; c.poly(P, 'gry'); cut(c, 16, 17, 9.4, 'sil', 6, 0.52, glow='wht'); c.path([(12, 15), (16, 12), (20, 15), (20, 19), (16, 22), (12, 19), (12, 15)], 1, 'org', 3); c.px(16, 17, 'g_org', 4)
    else:
        c.orb(16, 14, 8.6, 'sil')
        for x, y, r in ((26, 7, 2.2), (6, 8, 1.8), (27, 15, 1.4), (22, 3, 1.4)): c.orb(x, y, r, 'sil')
        c.poly([(7, 18), (4, 26), (9, 24), (12, 30), (16, 25), (21, 30), (23, 24), (28, 26), (25, 18)], 'sil'); c.ellipse(16, 14, 3.2, 3.2, 'g_org', 3); c.path([(11, 11), (14, 8), (18, 7)], 1.2, 'wht', 4)


@art
def merlinus(c, f):
    if not f:
        band(c, 'lil', cy=20.5, ro=9.4, ri=6.4); c.orb(16, 9.4, 7.6, 'gold', spec=False); c.ellipse(16, 9.4, 5.8, 5.8, 'nav', 2); [c.px(16 + math.cos(i * T / 8) * 4.6, 9.4 + math.sin(i * T / 8) * 4.6, 'g_wht', 4) for i in range(8)]; c.line(16, 9.4, 16, 5.6, 1, 'g_yel', 4); c.line(16, 9.4, 18.6, 11, 1, 'g_yel', 3); c.path([(4, 6), (2, 14), (6, 20)], 0.9, 'g_vio', 3); c.path([(28, 6), (30, 14), (26, 20)], 0.9, 'g_vio', 3)
    else:
        book(c, 'vio', 'crm', 'gold'); c.ring(13, 15, 6, 5, 'g_yel', 3); c.path([(13, 9.6), (17.6, 17.6), (8.4, 17.6), (13, 9.6)], 0.9, 'g_yel', 3); c.px(13, 15, 'g_wht', 4); c.rect(20, 13, 25, 15, 'gold'); sparkle(c, 27, 3, 'g_vio', True)


@art
def miyohime(c, f):
    if not f:
        c.orb(16, 9, 6, 'g_yel', spec=False); c.ring(16, 9, 7, 5.8, 'gold')
        for i in range(9): a = math.pi + i * math.pi / 8; c.line(16 + math.cos(a) * 8, 9 + math.sin(a) * 8, 16 + math.cos(a) * (10 if i % 2 else 9), 9 + math.sin(a) * (10 if i % 2 else 9), 1.2, 'gold')
        for s in (-1, 1): c.path([(16 + s * 4, 20), (16 + s * 10, 17), (16 + s * 12, 9), (16 + s * 10, 6)], 1.7, 'gold'); [c.line(16 + s * x, 24, 16 + s * x, 30, 1, 'gold', 3) for x in (8, 11)]; [c.px(16 + s * x, 30, 'g_pnk', 4) for x in (8, 11)]
        c.each(lambda x, y, px, py: 'gold' if abs(px - 16) < 12 and 18.4 + 2.4 * (1 - ((px - 16) / 12) ** 2) < py < 22 + 2.4 * (1 - ((px - 16) / 12) ** 2) else None); [cut(c, x, y, 1.8, m, 4) for x, y, m in ((16, 22.6, 'red'), (10, 21.4, 'grn'), (22, 21.4, 'sky'))]
    else:
        staff(c, 'gold', 5, 29, 17, 16, 2.4, 'red')
        for (x, y), a, L, m in (((18, 15), -0.95, 15, 'g_pnk'), ((17, 15), -1.6, 11, 'g_vio'), ((19, 16), -0.25, 11, 'g_aq'), ((16, 16), -2.3, 7, 'g_grn'), ((20, 18), 0.5, 7, 'g_yel')): c.poly([(x + math.sin(a) * 1.9, y - math.cos(a) * 1.9), (x + math.cos(a) * L, y + math.sin(a) * L), (x - math.sin(a) * 1.9, y + math.cos(a) * 1.9)], m, 3); c.line(x, y, x + math.cos(a) * (L - 1), y + math.sin(a) * (L - 1), 0.8, m, 4)
        bow_cloth(c, 14, 19, 'red')


@art
def nortia(c, f):
    if not f:
        card(c, 16, 16, 26, 15, 'yel', 'red', -0.28)
        for s in (-1, 1): c.each(lambda x, y, px, py: ('red', 2) if 1.9 <= math.hypot(px - (16 + s * 3.3 * math.cos(0.28)), py - (16 - s * 3.3 * math.sin(0.28))) <= 3.9 else None)
        [c.px(16 + d * math.cos(0.28) - k * 0.3, 16 - d * math.sin(0.28) + k, 'red', 1) for d in (-9, 9) for k in (-4, -2, 0, 2, 4)]; star(c, 27, 5, 3, 'g_yel'); star(c, 5, 27, 2.4, 'g_pnk')
    else:
        for x, y, m, d in ((11, 19, 'red', 1), (21, 12, 'sky', 0)):
            c.poly([(x, y - 9), (x + 8, y - 4.6), (x, y), (x - 8, y - 4.6)], m, 3); c.poly([(x - 8, y - 4.6), (x, y), (x, y + 9), (x - 8, y + 4.4)], m, 2); c.poly([(x + 8, y - 4.6), (x, y), (x, y + 9), (x + 8, y + 4.4)], m, 1)
            c.ellipse(x, y - 4.6, 1.7, 1, 'wht', 4); [c.px(x + a, y + b, 'wht', 4) for a, b in ((-6, -1), (-3, 5), (-4.5, 2), (2.6, 2), (5.6, 0.6), (2.6, 6), (5.6, 4))]


@art
def nun(c, f):
    if not f:
        for i in range(60):
            a = i / 60 * T; r = 10 + math.sin(a * 5) * 0.9; x, y = 16 + math.cos(a) * r, 17 + math.sin(a) * r; w = 2.3 + 0.8 * math.sin(a * 3 + 1); c.ellipse(x, y, w, w, 'aqua' if i % 20 < 6 else 'sea', 3 if a > 3 else 2)
        c.path([(7, 14), (9, 9), (14, 6)], 1.1, 'g_wht', 4); c.orb(16, 6.6, 3.4, 'g_aq', spec=False); [c.ellipse(x, y, 1, 1.4, 'aqua', 4) for x, y in ((26, 4), (4, 6), (29, 9))]; c.path([(10, 25), (16, 28), (22, 25)], 1, 'g_wht', 4)
    else:
        c.each(lambda x, y, px, py: (('wht' if px < 16 else 'ink'), 3 if px < 12 else 2) if ((px - 16) / 9.4) ** 2 + ((py - 13) / (11 if py < 13 else 16)) ** 2 <= 1 and py < 29 else None)
        for s, m in ((-1, 'ink'), (1, 'wht')): c.poly([(16 + s * 2, 14), (16 + s * 7, 11.6), (16 + s * 6, 15)], m, 0 if s < 0 else 4)
        c.path([(12, 21), (16, 23), (20, 21)], 1.1, 'red', 2); c.line(16, 3, 16, 28, 0.9, 'gold', 3); c.px(11, 17, 'g_aq', 4); c.px(11, 18, 'g_aq', 3); star(c, 21, 6, 2, 'gold', 3)


@art
def ouroboros(c, f):
    if not f:
        for i in range(64):
            a = -1.1 + i / 63 * 5.9; w = 3.2 - 2.3 * (i / 63) ** 2; x, y = 16 + math.cos(a) * 10, 17 + math.sin(a) * 10; c.ellipse(x, y, w, w, 'gold', (4 if i % 4 == 0 else 2) if math.sin(a) < 0.5 else (3 if i % 4 == 0 else 1))
        c.poly([(17, 11), (15, 6), (19, 3), (25, 6), (25, 11)], 'gold'); c.px(20, 6, 'g_grn', 4); c.px(21, 6, 'g_grn', 4); c.path([(15, 9), (12, 9)], 1, 'red', 3); c.poly([(9, 7), (14, 6), (14, 9)], 'gold', 2); c.orb(16, 17, 3.4, 'g_vio', spec=False)
    else:
        for y in (3, 27): c.rect(7, y, 25, y + 2, 'gold')
        [c.rect(x, 6, x + 1, 26, 'gold') for x in (8, 23)]; c.poly([(11, 6), (21, 6), (21, 10), (17, 16), (21, 22), (21, 26), (11, 26), (11, 22), (15, 16), (11, 10)], 'glass'); c.poly([(12, 9), (20, 9), (16, 14.6)], 'g_yel', 3); c.poly([(12, 26), (16, 20.6), (20, 26)], 'g_yel', 3); c.line(16, 14, 16, 22, 0.9, 'g_yel', 4); sparkle(c, 13, 7, 'wht')


@art
def relentless_research(c, f):
    if not f:
        c.poly([(7, 3), (25, 3), (27, 6), (27, 27), (24, 30), (8, 30), (5, 27), (5, 6)], 'sil'); c.rect(8, 7, 23, 22, 'nav', 1); c.path([(8, 15), (11, 15), (13, 10), (15, 20), (17, 12), (19, 15), (23, 15)], 1, 'g_grn', 4); [c.px(x, 26, m, 4) for x, m in ((10, 'g_red'), (13, 'g_yel'), (16, 'g_grn'))]; c.rect(20, 25, 23, 27, 'tl'); c.line(9, 8, 13, 8, 1, 'sky', 2)
    else:
        c.rect(9, 2, 23, 6, 'gry'); c.rect(9, 25, 23, 30, 'gry'); c.rect(11, 7, 21, 24, 'glass'); c.rect(12, 11, 20, 24, 'g_grn', 2); c.path([(14, 23), (16, 19), (14, 16), (17, 13)], 1.4, 'g_grn', 4); [c.ellipse(x, y, 1, 1, 'g_wht', 4) for x, y in ((18, 21), (17, 16), (14, 12))]; c.line(12, 8, 12, 23, 1, 'wht', 4)
        [c.path([(16 + s * 7, 5), (16 + s * 11, 9), (16 + s * 11, 23), (16 + s * 7, 27)], 1.3, 'cop') for s in (-1, 1)]; [c.px(x, 28, 'g_red' if x == 13 else 'g_yel', 4) for x in (13, 16, 19)]


@art
def riha(c, f):
    if not f:
        for s in (-1, 1): c.path([(16, 21), (16 + s * 6, 20), (16 + s * 12, 14)], 1.5, 'sil'); c.path([(16, 6), (16 + s * 4, 12), (16 + s * 3, 18)], 1.2, 'sil'); c.path([(16 + s * 6, 19), (16 + s * 8, 11), (16 + s * 4, 14)], 1.1, 'sil'); c.path([(16 + s * 10, 16), (16 + s * 12, 9), (16 + s * 8, 12)], 1.1, 'sil'); cut(c, 16 + s * 8, 9.6, 1.8, 'pink', 4); c.px(16 + s * 12, 8, 'g_yel', 4); c.path([(16 + s * 12, 14), (16 + s * 13, 20), (16 + s * 12, 25)], 1, 'gold')
        cut(c, 16, 5, 3, 'yel', 4, glow='g_wht'); cut(c, 16, 18, 2.6, 'rose', 6); star(c, 16, 26, 2.6, 'g_yel')
    else:
        scroll(c, 'crm', 'gold'); [c.line(9, y, 23, y, 0.7, 'brn', 2) for y in (9, 11, 13, 19, 21, 23)]
        for x, y in ((12, 13), (16, 11), (20, 12), (13, 22), (18, 20)): c.ellipse(x, y, 1.5, 1.2, 'ink', 0); c.line(x + 1.2, y, x + 1.2, y - 4, 0.8, 'ink', 0)
        c.line(17.2, 7, 21.2, 8, 1, 'ink', 0); sparkle(c, 27, 12, 'g_yel', True); sparkle(c, 4, 17, 'g_pnk')


@art
def savior(c, f):
    if not f:
        chain(c, 'gold', y1=5); c.poly([(16, 4), (26, 8), (25, 20), (16, 30), (7, 20), (6, 8)], 'gold'); c.poly([(16, 7), (23, 10), (22.4, 19), (16, 26.4), (9.6, 19), (9, 10)], 'wht'); c.poly([(16, 10), (21, 15), (19.6, 15), (19.6, 20), (12.4, 20), (12.4, 15), (11, 15)], 'sky'); c.rect(15, 16, 16, 19, 'g_yel', 4); c.ring(16, 9, 4, 3.1, 'g_yel', 4, ry=0.34)
    else:
        staff(c, 'gold', 5, 29, 18, 14, 2.4, 'wht'); c.ring(21, 10, 6.6, 4.8, 'g_yel', 3); c.line(21, 5, 21, 15, 1.5, 'wht', 4); c.line(16, 10, 26, 10, 1.5, 'wht', 4); leaf(c, 14, 18, -2.5, 9, 'wht', 0.26); leaf(c, 14, 18, -3.0, 8, 'wht', 0.24); leaf(c, 16, 19, 0.6, 9, 'wht', 0.26); leaf(c, 16, 19, 1.1, 8, 'wht', 0.24)


@art
def shinra(c, f):
    if not f:
        horn(c, [(14, 27), (19, 19), (18, 10), (12, 2)], 5.6, 'red', rings=True, tip='blk'); c.path([(7, 23), (13, 26), (20, 25)], 3, 'crm'); [c.line(8 + k * 3.4, 22 + k * 0.8, 9.4 + k * 3.4, 25.6 + k * 0.4, 0.9, 'crm', 1) for k in range(4)]; c.poly([(8, 26), (5, 31), (9, 30), (11, 27)], 'crm'); c.poly([(19, 27), (20, 31), (23, 29), (21, 26)], 'crm')
    else:
        c.orb(16, 16, 11, 'wht', spec=False); c.orb(16, 16, 6.4, 'grn', spec=False); c.ellipse(16, 16, 1.7, 5, 'ink', 0); c.ring(16, 16, 8.4, 7.6, 'g_red', 3); [c.line(16 + dx * 7, 16 + dy * 7, 16 + dx * 13.6, 16 + dy * 13.6, 1.1, 'g_red', 3) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [c.path(p, 0.8, 'red', 3) for p in (((7, 11), (9, 13)), ((8, 22), (10, 20)), ((23, 23), (21, 21)))]; c.px(13, 13, 'wht', 4)


@art
def sweet_pact(c, f):
    if not f:
        for i in range(40): a = i / 40 * T; c.ellipse(16 + math.cos(a) * 9.6, 19 + math.sin(a) * 9.2, 2.3, 2.3, 'pink' if i % 8 < 4 else 'wht', 3 if math.sin(a) < 0 else 2)
        c.poly([(16, 14), (9, 7), (9.4, 3.6), (13, 2), (16, 5), (19, 2), (22.6, 3.6), (23, 7)], 'rose'); c.line(11.4, 4.6, 11, 6.4, 1.4, 'wht', 4); c.path([(12, 10), (12, 14)], 1.6, 'honey'); c.path([(20, 10), (20, 13)], 1.6, 'honey')
    else:
        scroll(c, 'crm', 'rose', y1=25); [c.line(10, y, 22 - (y % 3), y, 0.9, 'brn', 2) for y in (9, 12, 15)]; c.path([(8, 4), (8, 9)], 2, 'honey'); c.path([(12, 3), (12, 6)], 2, 'honey'); c.path([(24, 4), (24, 11)], 2, 'honey'); c.orb(20, 22, 4.6, 'honey'); c.poly([(20, 25), (17.4, 21.6), (18.4, 20), (20, 21), (21.6, 20), (22.6, 21.6)], 'rose', 3)


@art
def taika(c, f):
    if not f:
        for s in (-1, 1): horn(c, [(16 + s * 5, 24), (16 + s * 11, 18), (16 + s * 11, 9), (16 + s * 6, 2)], 4.2, 'red', rings=True, tip='org'); c.rect(16 + s * 5 - 3, 23, 16 + s * 5 + 2, 27, 'gold')
        c.line(10, 26, 22, 26, 2.2, 'gold'); cut(c, 16, 26, 3, 'org', 4, glow='g_yel'); c.line(16, 29, 16, 31, 1.4, 'red')
    else:
        for i in range(12): a = i * T / 12; c.orb(16 + math.cos(a) * 10, 17 + math.sin(a) * 9.4, 3, 'gold' if i % 3 == 0 else 'red')
        c.poly([(16, 0), (20, 6), (19, 11), (16, 13), (13, 11), (12, 6)], 'g_org', 3); c.poly([(16, 4), (18, 8), (16, 12), (14, 8)], 'g_yel', 4); c.path([(16, 28), (15, 31)], 1.4, 'red')


@art
def teia(c, f):
    if not f:
        for k, (a, L) in enumerate(((-0.62, 24), (-0.36, 21), (-0.1, 16))): leaf(c, 6, 24 + k * 1.6, a, L, 'sky' if k % 2 == 0 else 'wht', 0.15); c.px(6 + math.cos(a) * (L - 2), 24 + k * 1.6 + math.sin(a) * (L - 2), 'gold', 4)
        cut(c, 7, 25, 3.2, 'aqua', 4, glow='g_wht'); c.path([(3, 14), (12, 9), (18, 3)], 0.9, 'g_aq', 3); c.path([(12, 30), (20, 29), (28, 25)], 0.9, 'g_yel', 3); c.line(5, 28, 4, 31, 1, 'gold')
    else:
        for k, m in enumerate(('g_red', 'g_org', 'g_yel', 'g_grn', 'g_aq', 'g_vio')): c.path([(1, 29 - k * 1.3), (8, 25 - k * 1.4), (17, 14 - k * 0.6)], 1.4, m, 3)
        c.orb(20, 11, 6.4, 'g_wht', spec=False); c.ellipse(20, 11, 3, 3, 'g_yel', 4); [c.line(20 + math.cos(a) * 7, 11 + math.sin(a) * 7, 20 + math.cos(a) * 9.6, 11 + math.sin(a) * 9.6, 1, 'g_wht', 4) for a in (-1.6, -0.8, 0, 0.8, 1.5)]


@art
def tenki(c, f):
    if not f:
        for i in range(7): a = math.pi + i * math.pi / 6; c.poly([(16 + math.cos(a - 0.16) * 7, 19 + math.sin(a - 0.16) * 7), (16 + math.cos(a) * (15.4 if i % 2 == 0 else 12), 19 + math.sin(a) * (15.4 if i % 2 == 0 else 12)), (16 + math.cos(a + 0.16) * 7, 19 + math.sin(a + 0.16) * 7)], 'gold')
        c.each(lambda x, y, px, py: ('red', 1) if math.hypot(px - 16, py - 19) < 7.4 and py < 19 else None); c.each(lambda x, y, px, py: 'gold' if abs(px - 16) < 11 and 18.6 + 2.4 * (1 - ((px - 16) / 11) ** 2) < py < 23.6 + 2.4 * (1 - ((px - 16) / 11) ** 2) else None); c.orb(16, 14, 3.8, 'g_org', spec=False); [cut(c, x, y, 1.9, m, 4) for x, y, m in ((16, 23.6, 'sky'), (10, 22.4, 'wht'), (22, 22.4, 'wht'))]
    else:
        staff(c, 'gold', 5, 29, 18, 14, 2.8, 'red'); c.orb(21, 10.6, 4.6, 'g_org', spec=False)
        for i in range(10): a = i * T / 10; c.poly([(21 + math.cos(a - 0.2) * 5, 10.6 + math.sin(a - 0.2) * 5), (21 + math.cos(a) * (9.6 if i % 2 else 7.6), 10.6 + math.sin(a) * (9.6 if i % 2 else 7.6)), (21 + math.cos(a + 0.2) * 5, 10.6 + math.sin(a + 0.2) * 5)], 'gold')
        c.ring(21, 10.6, 5.2, 4.2, 'gold', 3); c.poly([(3, 27), (8, 27), (6, 32), (2, 31)], 'gold')


@art
def valeria(c, f):
    if not f:
        for k in range(5):
            a = k * T / 5 - 1.57; x, y = 16 + math.cos(a) * 9, 16 + math.sin(a) * 9; t = [(5, -4.4), (5.6, 0), (5, 4.4), (-2, 3), (-3, 0), (-2, -3)]; c.poly([(x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v) for u, v in t], 'gry'); c.line(x + math.cos(a) * 3 + math.sin(a) * 2.6, y + math.sin(a) * 3 - math.cos(a) * 2.6, x + math.cos(a) * 3 - math.sin(a) * 2.6, y + math.sin(a) * 3 + math.cos(a) * 2.6, 0.9, 'g_org', 3)
        c.orb(16, 16, 4.4, 'org', spec=False); c.ring(16, 16, 5, 3.8, 'gold'); c.px(15, 15, 'g_yel', 4)
    else:
        c.poly([(8, 30), (7, 18), (25, 18), (24, 30)], 'cop'); c.rect(6, 17, 26, 20, 'gold'); c.rect(8, 9, 24, 17, 'cop'); [c.rect(7 + i * 5, 3, 9 + i * 5, 9, 'gry') for i in range(4)]; [c.rect(7 + i * 5, 2, 9 + i * 5, 3, 'g_org', 3) for i in range(4)]; c.rect(3, 11, 6, 17, 'gry'); c.ring(16, 13, 3.6, 2, 'sil'); c.orb(16, 13, 2, 'g_org', spec=False); [c.path([(16 + s * 5, 21), (16 + s * 4, 29)], 1, 'g_org', 2) for s in (-1, 1)]; [c.px(x, 24, 'gold', 4) for x in (14, 16, 18)]


@art
def yggdrasil(c, f):
    if not f:
        c.each(lambda x, y, px, py: 'brn' if abs(px - 16) < 12 and 21 + 2.8 * (1 - ((px - 16) / 12) ** 2) < py < 24.6 + 2.8 * (1 - ((px - 16) / 12) ** 2) else None)
        for x, y, a, L in ((5, 22, -1.9, 9), (9, 23, -1.75, 13), (13, 24, -1.65, 15), (17.6, 24, -1.45, 16), (22, 23, -1.35, 13), (26, 22, -1.2, 9)): leaf(c, x, y, a, L, 'grn', 0.3)
        for x, y in ((7, 24), (16, 26), (25, 24)): [leaf(c, x, y, k * T / 5, 3.4, 'pink', 0.44) for k in range(5)]; c.px(x, y, 'yel', 4)
        c.path([(4, 23), (10, 27), (16, 26), (22, 28), (28, 23)], 1.1, 'moss', 2)
    else:
        c.orb(16, 18, 10, 'yel', ry=9.8); c.path([(16, 9), (17, 5), (20, 2)], 1.6, 'brn'); leaf(c, 17, 6, 0.1, 10, 'grn', 0.32); leaf(c, 16, 7, 3.5, 9, 'grn', 0.32)
        [c.px(16 + math.cos(i * T / 8) * 5.4, 19 + math.sin(i * T / 8) * 5.4, 'g_wht', 4) for i in range(8)]; c.px(16, 19, 'g_wht', 4); c.path([(16, 14), (16, 24)], 0.8, 'g_grn', 3); c.path([(11, 19), (21, 19)], 0.8, 'g_grn', 3)


# ------------------------------------------------------------------------------------------------ three plain ones that were still flat
def mels_castle(c):
    c.poly([(3, 30), (6, 22), (26, 22), (29, 30)], 'stone', 1); c.rect(6, 14, 25, 28, 'sil')
    for x, y, w in ((4, 9, 5), (23, 9, 5), (12, 6, 7)): c.rect(x, y + 4, x + w, 28, 'sil'); c.poly([(x - 1, y + 4), (x + w / 2 + 0.5, y - 5), (x + w + 2, y + 4)], 'sky')
    c.path([(16, 1), (16, -1)], 1, 'gold'); c.poly([(13, 28.9), (13, 23), (16, 20), (19, 23), (19, 28.9)], 'ink', 0); [c.rect(x, y, x, y + 2, 'g_yel', 4) for x, y in ((6, 17), (26, 17), (15, 13), (6, 22), (26, 22))]; c.rect(9, 17, 22, 17, 'sil', 4); [c.px(x, 14, 'sil', 4) for x in (10, 12, 19, 21)]; sparkle(c, 2, 5, 'g_aq', True)


def villager_blood_seal(c):
    c.poly([(6, 3), (24, 3), (27, 7), (26, 28), (8, 29), (5, 25)], 'crm'); [c.line(9, y, 22 - y % 3, y, 0.8, 'brn', 2) for y in (8, 11)]; c.path([(16, 14), (14, 30)], 3, 'red'); c.path([(17, 14), (21, 30)], 3, 'red')
    for i in range(10): c.ellipse(16.4 + math.cos(i * T / 10) * 5.4, 17 + math.sin(i * T / 10) * 5.4, 1.9, 1.9, 'blood')
    c.orb(16.4, 17, 5.6, 'red', spec=False); c.ellipse(16.4, 16.4, 2.4, 3, 'red', 0); c.rect(16, 16, 16, 20, 'red', 0); c.px(13, 13, 'rose', 4)


def rebel_certificate(c):
    scroll(c, 'crm', 'blk', y0=4, y1=26, x0=7, x1=25); c.poly([(10, 8), (22, 8), (20, 13), (16, 15), (12, 13)], 'blk'); c.path([(12, 17), (16, 13), (20, 17)], 1.4, 'red'); [c.line(10, y, 22 - y % 3, y, 0.8, 'brn', 2) for y in (19, 22)]
    c.poly([(18, 25), (17, 31), (20, 29), (21, 25)], 'red'); c.poly([(22, 25), (24, 31), (25, 28), (24, 24)], 'red'); c.orb(21.6, 23.4, 4, 'vio', spec=False); star(c, 21.6, 23.4, 2.8, 'g_vio')


def main(out, preview):
    os.makedirs(out, exist_ok=True); ims = []
    for n, fn in A.items():
        for k, s in enumerate(('_charm', '_focus')):
            c = Canvas(); fn(c, k); im = c.render(); im.save(os.path.join(out, n + s + '.png')); ims.append((n + s, im))
    for fn in (mels_castle, villager_blood_seal, rebel_certificate): c = Canvas(); fn(c); im = c.render(); im.save(os.path.join(out, fn.__name__ + '.png')); ims.append((fn.__name__, im))
    W = 12; o = Image.new('RGB', (W * 110, (len(ims) + W - 1) // W * 116), (110, 118, 128)); d = ImageDraw.Draw(o)
    for i, (n, im) in enumerate(ims):
        im = im.resize((96, 96), Image.NEAREST); x, y = i % W * 110 + 7, i // W * 116 + 3; o.paste(im, (x, y), im); d.text((x, y + 98), n[:17], fill=(255, 255, 255))
    o.save(preview); print(len(ims), 'icons')


if __name__ == '__main__': main(*sys.argv[1:3])
