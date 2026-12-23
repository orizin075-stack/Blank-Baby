"""kit_c.py: what the stages of stages_c.py and after are put together from (r113): walls with depth, arcades, drum towers
with their cones, gabled halls, crags, great trees, blades and wings. A material is a block's name or a tuple to pick from."""
import math
from stage_kit import AIR, W, H, C, S, stair, slab, lantern, outward, OPP, DIRS

TAU = 2 * math.pi


def M(g, m):
    return m if isinstance(m, str) else g.rng.choice(m)


def pol(a, r, cx=C, cz=C):
    a = math.radians(a)
    return cx + math.cos(a) * r, cz + math.sin(a) * r


def cells(r, cx=C, cz=C):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(x - cx, z - cz)
            if d <= r + .3 and 0 <= x < W and 0 <= z < W:
                yield x, z, d, math.degrees(math.atan2(z - cz, x - cx)) % 360


def ground(g, r, f, h=26, square=False, y=0):
    """The stage's floor and the air over it. f(x, z, d, angle) -> block."""
    if square:
        for x in range(C - r, C + r + 1):
            for z in range(C - r, C + r + 1):
                g.set(x, y, z, f(x, z, math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360))
                for k in range(y + 1, y + h):
                    g.set(x, k, z, AIR)
        return
    for x, z, d, a in cells(r):
        g.set(x, y, z, f(x, z, d, a))
        for k in range(y + 1, y + h):
            g.set(x, k, z, AIR)


def steps(g, r, y, st, full, cx=C, cz=C):
    """A round step: the plate of radius r at y, its edge of stairs."""
    for x, z, d, a in cells(r, cx, cz):
        g.set(x, y, z, stair(st, OPP[outward(x - cx, z - cz)]) if d > r - .7 else M(g, full))


def cone(g, cx, cz, y0, r, h, full, st=None, p=1.0, cap=None, flare=0):
    """A roof: h high, each course a ring of stairs; p over 1 hollows it like a witch's hat; the eaves out by flare."""
    for i in range(h + 1):
        rr = (r + flare * max(0, 1 - i / 3)) * (1 - i / (h + .6)) ** p
        nx = (r + flare * max(0, 1 - (i + 1) / 3)) * max(0, 1 - (i + 1) / (h + .6)) ** p
        for x, z, d, a in cells(rr, cx, cz):
            if d > nx - .3 or i == 0:
                g.set(x, y0 + i, z, stair(st, OPP[outward(x - cx, z - cz)]) if st and d > nx + .3 and rr > .8 else M(g, full))
    if cap:
        g.set(cx, y0 + h + 1, cz, cap)


def drum(g, cx, cz, r, y0, y1, body, trim, belt=7, slit=None, top=True, door=None, foot=True, fill=False):
    """A round tower: a battered foot, belts of trim, slits, a corbelled lip. Hollow from r 3 up."""
    for y in range(y0, y1 + 1):
        rr = r + (1 if foot and y < y0 + 2 else 0) + (.9 if top and y >= y1 - 1 else 0)
        for x, z, d, a in cells(rr, cx, cz):
            if r >= 3 and not fill and d < r - 1.1 and y0 < y < y1:
                g.set(x, y, z, AIR); continue
            t = (y - y0) % belt == belt - 1 or top and y >= y1 - 1 or foot and y < y0 + 2
            s = M(g, trim if t else body)
            if slit and not t and r - 1.1 <= d and (y - y0) % belt in (2, 3, 4) and int(a / (360 / 8) + .5) * 45 % 90 == 0 and abs((a + 22.5) % 45 - 22.5) < 28 / max(2, r):
                s = slit
            g.set(x, y, z, s)
    if door is not None:
        for q in range(-1, 2):
            for y in range(y0 + 1, y0 + (5 if q == 0 else 4)):
                for k in range(0, 3):
                    x, z = pol(door, r + 1 - k, cx, cz)
                    g.set(x + q * abs(math.sin(math.radians(door))), y, z + q * abs(math.cos(math.radians(door))), AIR)


def pier(g, x, z, y0, y1, shaft, trim, cap=None):
    """A pier, a cross in plan, on a square foot under a square cap."""
    x, z = round(x), round(z)
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            g.set(x + dx, y0, z + dz, M(g, trim)); g.set(x + dx, y1, z + dz, M(g, cap or trim))
            if not (dx and dz):
                for y in range(y0 + 1, y1):
                    g.set(x + dx, y, z + dz, M(g, trim) if y in (y0 + 1, y1 - 1) and (dx or dz) else M(g, shaft))


def arcade(g, r, n, y0, h, body, trim, t=1.4, gaps=(), pierw=.24, cx=C, cz=C, rise=None, start=0., key=None, a0=0, a1=360):
    """A ring of round arches: n bays, h high to the top of its cornice. gaps: bays left out."""
    rise = rise or min(h - 3, (TAU * r / n) * (1 - pierw) / 2)
    for x, z, d, a in cells(r + t + 1, cx, cz):
        if abs(d - r) > t + .3 or not a0 <= a <= a1:
            continue
        q = ((a - start) / (360 / n)) % n
        k, f = int(q), abs(q - int(q) - .5) * 2                        # f: 0 in the middle of a bay, 1 at its pier
        if k in gaps:
            continue
        op = 1 - pierw
        for y in range(y0, y0 + h + 1):
            top = y0 + h - 2 - rise + rise * math.sqrt(max(0, 1 - (f / op) ** 2)) if f < op else -1
            if y >= y0 + h - 1:
                g.set(x, y, z, M(g, trim))
            elif f >= op or y > top:
                edge = f < op and y <= top + 1.2 or y == y0
                g.set(x, y, z, M(g, key if key and f < .12 and y <= top + 1.4 else trim if edge else body))


def rail(g, r, y, wall, post, every=12, gaps=(), cx=C, cz=C):
    """A balustrade on the edge. gaps: (from, to) in degrees."""
    for x, z, d, a in cells(r, cx, cz):
        if d > r - .7 and not any(p <= a <= q for p, q in gaps):
            g.set(x, y, z, post if round(a) % every < 60 / r else wall)
            if round(a) % every < 60 / r:
                g.set(x, y + 1, z, wall)


def hall(g, x0, z0, x1, z1, y0, h, body, trim, roof, roofst, axis='x', glass='light_gray_stained_glass', bay=4, door=None, floor=None, pitch=1.0, over=1, dormer=False):
    """A gabled hall: pilasters, arched lights between them, a cornice, a roof along axis; open inside."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            ex, ez = x in (x0, x1), z in (z0, z1)
            if floor:
                g.set(x, y0 - 1, z, M(g, floor))
            for y in range(y0, y0 + h):
                g.set(x, y, z, M(g, trim if y == y0 or y == y0 + h - 1 or ex and ez else body) if ex or ez else AIR)
    def lights(n0, n1, put):
        mid = (n0 + n1) / 2
        for n in range(n0 + 1, n1):
            k = abs(n - mid) % bay
            k = min(k, bay - k)
            if k < 1 and n0 + 1 < n < n1 - 1:
                for y in range(y0 + 2, y0 + h - 2):
                    put(n, y, glass if y < y0 + h - 2 else trim, 0)
            elif k >= bay / 2 - .5:
                for y in range(y0, y0 + h - 1):
                    put(n, y, trim, 1)
    for z, o in ((z0, -1), (z1, 1)):
        lights(x0, x1, lambda n, y, s, out: g.set(n, y, z + (o if out else 0), M(g, s)))
    for x, o in ((x0, -1), (x1, 1)):
        lights(z0, z1, lambda n, y, s, out: g.set(x + (o if out else 0), y, n, M(g, s)))
    a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1)
    m = (b0 + b1) / 2
    for b in range(b0 - over, b1 + over + 1):
        d = min(b - b0, b1 - b)
        top = y0 + h + int(round(d * pitch))
        low = y0 + h + int(round((d - 1) * pitch)) + 1
        side = b < m
        f = {('x', True): 'south', ('x', False): 'north', ('z', True): 'east', ('z', False): 'west'}[(axis, side)]
        for a in range(a0 - over, a1 + over + 1):
            for y in range(min(low, top), top + 1):
                s = stair(roofst, f) if y == top and abs(b - m) >= 1 else M(g, roof)
                g.set(*((a, y, b) if axis == 'x' else (b, y, a)), s)
            if a in (a0, a1) and 0 <= d:
                for y in range(y0 + h, min(low, top)):
                    g.set(*((a, y, b) if axis == 'x' else (b, y, a)), M(g, body))
    if door:
        dx, dz = DIRS[door]
        px, pz = ((x0 + x1) // 2, z0 if door == 'north' else z1) if dz else (x0 if door == 'west' else x1, (z0 + z1) // 2)
        for q in range(-2, 3):
            for y in range(y0, y0 + 6):
                for k in (0, 1):
                    p = (px + (q if dz else 0) + dx * k, y, pz + (q if dx else 0) + dz * k)
                    if abs(q) == 2 or y == y0 + 5 or y == y0 + 4 and abs(q) == 1:
                        g.set(*p, M(g, trim)) if k == 0 else (g.set(*p, AIR) if not g.empty(*p) else None)
                    else:
                        g.set(*p, AIR)


def noise(x, z, k=0.):
    return (math.sin(x * .37 + z * .21 + k) + math.sin(x * -.19 + z * .41 + k * 1.7) + math.sin(x * .73 - z * .58 + k * .6) * .6 + math.sin(x * 1.3 + z * 1.1 + k) * .3) / 2.9


def crag(g, cx, cz, r, h, mats, k=0., y0=1, sharp=1.4, topmat=None, keep=0):
    """Rock: highest at its middle, broken by noise; bare of a circle of radius keep round the seal."""
    for x, z, d, a in cells(r, cx, cz):
        if math.hypot(x - C, z - C) < keep:
            continue
        t = h * max(0, 1 - (d / r) ** sharp) * (1 + .55 * noise(x, z, k)) + noise(x * 2, z * 2, k + 3) * 1.2
        t = int(round(t))
        for y in range(y0, y0 + t):
            g.set(x, y, z, M(g, topmat if topmat and y == y0 + t - 1 else mats))


def bigtree(g, x, y0, z, h, log, leaves, spread=8, n=6, r0=2., flat=.55, crown=4., lean=(0, 0), roots=5, k=0.):
    """A tree with limbs: the trunk a curve, limbs out of its upper half, a cloud of leaves on each."""
    tx, tz = x + lean[0], z + lean[1]
    g.curve([(x, y0, z), (x, y0 + h * .4, z), (tx, y0 + h * .6, tz), (tx, y0 + h, tz)], log, r0=r0, r1=max(.6, r0 * .4))
    ends = [(tx, y0 + h, tz, crown)]
    for i in range(n):
        a = i / n * TAU + k
        s = spread * (.8 + .3 * math.sin(i * 2.3 + k))
        ey = y0 + h * (.72 + .22 * ((i * 7) % 5) / 4)
        g.curve([(x + (tx - x) * .6, y0 + h * .5, z + (tz - z) * .6), (tx + math.cos(a) * s * .5, ey - 1, tz + math.sin(a) * s * .5), (tx + math.cos(a) * s, ey, tz + math.sin(a) * s)], log, r0=max(.7, r0 * .5), r1=.3)
        ends.append((tx + math.cos(a) * s, ey + 1, tz + math.sin(a) * s, crown * (.75 + .3 * math.cos(i * 1.7))))
    for i in range(roots):
        a = i / max(1, roots) * TAU + k + .4
        g.curve([(x, y0 + r0 + 1, z), (x + math.cos(a) * r0 * 1.6, y0 + 1, z + math.sin(a) * r0 * 1.6), (x + math.cos(a) * r0 * 3, y0, z + math.sin(a) * r0 * 3)], log, r0=max(.6, r0 * .5), r1=.3)
    if leaves:
        for ex, ey, ez, c in ends:
            ri = int(c + 1)
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    for dz in range(-ri, ri + 1):
                        q = math.sqrt(dx * dx + (dy / flat) ** 2 + dz * dz) + g.rng.random() * 1.1
                        if q <= c + .3:
                            g.put(ex + dx, ey + dy, ez + dz, M(g, leaves))


def blade(g, tip, up, L, w=2., steel='iron_block', edge='white_concrete', guard='gold_block', grip='dark_oak_log[axis=y]', flat=(1, 0), gw=None, core=None):
    """A sword standing on its point: tip, the way it goes up (a vector), L long, w wide, flat: the way its width lies."""
    n = math.sqrt(sum(v * v for v in up)); ux, uy, uz = (v / n for v in up)
    fx, fz = flat
    bl, gw = L * .76, gw or w * 1.7 + 1
    i = 0.
    while i <= L:
        px, py, pz = tip[0] + ux * i, tip[1] + uy * i, tip[2] + uz * i
        if i < bl:
            ww = w * min(1, .25 + i / (w * 2.2))
            s = -ww
            while s <= ww + .01:
                g.set(px + fx * s, py, pz + fz * s, core if core and abs(s) < .4 else edge if abs(s) > ww - .7 and w >= 1 else steel); s += .5
        elif i < bl + 1.4 + w * .2:
            s = -gw
            while s <= gw + .01:
                g.set(px + fx * s, py + abs(s) * .12, pz + fz * s, guard); s += .5
        else:
            g.set(px, py, pz, grip)
            if w >= 2.5:
                g.set(px + fx * .8, py, pz + fz * .8, grip)
        i += .5
    g.ball(tip[0] + ux * L, tip[1] + uy * L, tip[2] + uz * L, max(.5, w * .5), guard)


def wing(g, x, y, z, side, span, mat, tip=None, n=7, back=-1, rise=.75, thick=.8):
    """A wing spread in the plane of the wall: an arm and n feathers fanned under it. side: -1 or 1."""
    ax = [(x, y, z), (x + side * span * .35, y + span * rise, z + back), (x + side * span, y + span * rise * .8, z + back * 2)]
    g.curve(ax, mat, r0=1.4, r1=.6)
    for i in range(n):
        t = (i + 1) / n
        q0 = [(a[0] * (1 - t) ** 2 + 0, a[1], a[2]) for a in ax]
        bx = (1 - t) ** 2 * ax[0][0] + 2 * t * (1 - t) * ax[1][0] + t * t * ax[2][0]
        by = (1 - t) ** 2 * ax[0][1] + 2 * t * (1 - t) * ax[1][1] + t * t * ax[2][1]
        bz = (1 - t) ** 2 * ax[0][2] + 2 * t * (1 - t) * ax[1][2] + t * t * ax[2][2]
        ln = span * (.45 + .45 * t)
        ang = math.radians(100 - 62 * t)
        ex, ey = bx + side * math.cos(ang) * ln, by - math.sin(ang) * ln
        g.line((bx, by, bz), (ex, ey, bz), mat, r=thick)
        if tip:
            g.line((bx + (ex - bx) * .7, by + (ey - by) * .7, bz), (ex, ey, bz), tip, r=thick)


def robed(g, x, y, z, h, robe, skin='smooth_quartz', trim=None, arms='down', face=1):
    """A figure in a robe, h high, looking south (face 1) or north."""
    x, z = round(x), round(z)
    for i in range(int(h * .8)):
        t = i / (h * .8)
        r = h * (.2 - .11 * t + (.05 if .7 < t < .92 else 0))
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if math.hypot(dx, dz * 1.35) <= r:
                    g.set(x + dx, y + i, z + dz, M(g, trim) if trim and (i == 0 or dx == 0 and dz * face > 0) else M(g, robe))
    g.ball(x, y + h * .88, z, max(.6, h * .085), skin)
    for s in (-1, 1):
        a = (x + s * h * .13, y + h * .7, z)
        if arms == 'up':
            g.line(a, (x + s * h * .3, y + h * 1.0, z + face), M(g, robe), r=h * .035)
        elif arms == 'out':
            g.line(a, (x + s * h * .42, y + h * .72, z + face), M(g, robe), r=h * .035)
        elif arms == 'pray':
            g.line(a, (x, y + h * .6, z + face * h * .16), M(g, robe), r=h * .035)
        else:
            g.line(a, (x + s * h * .17, y + h * .42, z + face), M(g, robe), r=h * .035)


def lamp(g, x, z, y0, h, post, lamp='lantern', arm=None):
    x, z = round(x), round(z)
    for y in range(y0, y0 + h):
        g.set(x, y, z, post)
    if arm:
        g.set(x + arm[0], y0 + h - 1, z + arm[1], post); g.set(x + arm[0], y0 + h - 2, z + arm[1], lantern(lamp, True))
    else:
        g.set(x, y0 + h, z, lantern(lamp))


def cloth(g, x, z, y1, n, w, main, edge, axis='x', emblem=None):
    """A hanging, n long, w wide, its foot cut to a point."""
    for i in range(n):
        for q in range(-(w // 2), w // 2 + 1):
            if i > n - 1 - w // 2 + abs(q) - (w // 2 - abs(q)) * 0 and i - (n - 1 - w // 2) > w // 2 - abs(q):
                continue
            s = edge if abs(q) == w // 2 or i == 0 else emblem if emblem and abs(i - n // 3) + abs(q) <= 1 else main
            g.set(x + (q if axis == 'x' else 0), y1 - i, z + (0 if axis == 'x' else q), s)


def ring3(g, c, r, st, tilt=(0., 0.), thick=.6, mark=None):
    """A ring in the air round c, tilted about x and z."""
    n = int(r * 9) + 8
    for i in range(n):
        a = i / n * TAU
        x, y, z = math.cos(a) * r, 0., math.sin(a) * r
        y, z = y * math.cos(tilt[0]) - z * math.sin(tilt[0]), y * math.sin(tilt[0]) + z * math.cos(tilt[0])
        x, y = x * math.cos(tilt[1]) - y * math.sin(tilt[1]), x * math.sin(tilt[1]) + y * math.cos(tilt[1])
        g.ball(c[0] + x, c[1] + y, c[2] + z, thick, mark if mark and i % (n // 12) < 2 else st)
