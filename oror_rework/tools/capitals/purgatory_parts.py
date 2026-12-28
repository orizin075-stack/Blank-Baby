"""Gates and towers of the Great Purgatory Kingdom's seven walls.

What they are after: a gate between two pylons whose faces lean back (as at Medinet Habu and the Ishtar Gate), each face laid out in tall ribs with a net of gilt bands between them; the heat of the city shows through every slit.
From the first wall to the seventh they grow richer, not only larger: basalt and green copper, nether brick, gold. No beasts, no skulls (the user's rule)."""
import math

from kit3 import *  # noqa: F401,F403


def lean(h, y, by): return int(by * y / h)


def net(k, y, w, W):
    """What the face of a pylon shows at the k-th place of w, y up: ribs, and between them a net of slanting bands with a light in each mesh."""
    e = min(k, w - k)
    if e < 2 or k % 9 in (0, 1) and w > 20: return W['rib']
    a, b = (k + y) % 12, (k - y) % 12
    if (a == 0 or b == 0) and y > 9: return W['band']
    if a == 6 and b == 6 and y > 9: return W['light']
    return W['body']


def pier(d, way, s, x0, x1, deep, high, W):
    """One of the two masses beside a gate's passage; each wall has its own kind. Returns how its top lies: (x0, x1, z0, z1)."""
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2; by = [5, 3, 0, 9, 4, 6, 7][way]
    for y in range(-4, high + 1):
        q = lean(high, max(0, y), by) if way in (0, 1, 4) else 0 if way == 2 else (max(0, y) * 3 // high) * (3 if way == 3 else 2 if way == 5 else 3)
        for x in range(x0 - 2, x1 + 3):
            for z in range(-deep - 2, deep + 3):
                if way in (2, 6): e = min(r + .4, deep + .4) - math.hypot((x - cx) * min(1, deep / r), (z) * min(1, r / deep)) if way == 2 else min(x - x0 - q, x1 - q - x, z + deep - q, deep - q - z, (x1 - x0 + 2 * deep - 2 * q * 2 - 2 * abs(x - cx) - 2 * abs(z)) / 2 - 5 + 0)
                else: e = min(x - x0 - (0 if x0 < 0 else 0) - (q if way not in (0, 1, 4) else 0), x1 - q - x, z + deep - q, deep - q - z)
                if e < 0: continue
                k, w = (x - x0, x1 - q - x0) if min(z + deep - q, deep - q - z) <= min(x - x0, x1 - q - x) else (z + deep - q, 2 * (deep - q))
                if y <= 0: v = W['base']
                elif e < 1: v = face(way, k, y, w, high, W)
                elif e < 2: v = W['back'] if y > 9 else W['base']
                elif e < 4 or y > high - 3: v = W['body'] if y >= 7 else W['base']
                else: v = W['walk'] if y % 12 == 0 else 'air'
                d.set(s * x, y, z, v)
    q = lean(high, high, by) if way in (0, 1, 4) else 0 if way == 2 else 2 * (3 if way == 3 else 2 if way == 5 else 3); return x0 + (0 if way in (0, 1, 4) else q), x1 - q, -deep + q, deep - q


def face(way, k, y, w, high, W):
    e = min(k, w - k)
    if y < 7: return W['base']
    if y in (7, high - 6): return W['trim']
    if y in (high - 9, high - 10): return W['band']
    if way == 0: return net(k, y, w, W)
    if way == 1:                                                        # tall blind arcades, one over another
        a, b = (k - w // 2) % 8, y % 16; c = abs(a - 4)
        return W['rib'] if a == 0 or e == 0 else W['trim'] if b == 1 else W['light'] if c <= 0 and 4 <= b <= 9 else W['back'] if 2 <= b <= 13 - c * c // 2 else W['body']
    if way == 2: return W['rib'] if k % 6 == 0 else W['band'] if y % 14 == 0 else W['light'] if k % 6 == 3 and y % 14 in (5, 6, 7, 8) else W['body']
    if way == 3:                                                        # steps, each with a frieze of lozenges at its head
        t = high // 3; b = y % t
        return W['trim'] if b in (0, t - 1) else (W['light'] if abs(k % 8 - 4) + abs(b - t + 6) <= 1 else W['band'] if abs(k % 8 - 4) + abs(b - t + 6) == 3 else W['back']) if b > t - 11 else W['rib'] if k % 8 == 0 else W['body']
    if way == 4: return W['trim'] if y % 13 == 0 else W['rib'] if e == 0 or (k - w // 2) % 5 == 0 else W['light'] if (k - w // 2) % 10 in (2, 3) and y % 13 in (4, 5, 6, 7, 8) else W['back'] if y % 13 in range(2, 11) else W['body']
    if way == 5:
        a, b = (k - w // 2) % 10, y % 20; c = abs(a - 5)
        return W['rib'] if a == 0 else W['band'] if b == 0 else W['light'] if c == 0 and 5 <= b <= 12 else W['trim'] if b == 17 - c and b > 11 else W['back'] if 1 < b < 17 - c else W['body']
    a, b = (k - w // 2) % 12, y % 18; c = abs(a - 6)                     # the seventh: gold, in rays from each foot
    return W['rib'] if a == 0 or (b - 2 * (6 - c)) in (0, 1) and b < 13 else W['trim'] if b == 0 else W['light'] if c <= 1 and 3 <= b <= 8 else W['back'] if b > 2 * (6 - c) and b < 14 else W['body']


def gate(W, wide=86, high=65, deep=17, arch=11, rise=26, step=6, way=0):
    """Looks south; x 0 is the road's middle, z 0 the wall's; y 0 lies in the road before it. Behind it the ground is six higher: the road climbs inside the passage."""
    d = D(wide); X = wide // 2; inner = arch + 3
    for s in (-1, 1):
        x0, x1, z0, z1 = pier(d, way, s, inner, X, deep, high, W); mx, r = (x0 + x1) // 2, min(x1 - x0, z1 - z0) // 2 - 4
        for y in range(1, high - 3):                                    # a stair turns up through its rooms
            a = y * .5; px, pz = round(r * math.cos(a)), round(r * math.sin(a))
            for u, w in ((0, 0), (1, 0), (0, 1)):
                if nm(d.get(s * (mx + px + u), y, pz + w)) != 'air' and y % 12: continue
                d.set(s * (mx + px + u), y, pz + w, W['walk'])
                for h in (1, 2, 3):
                    if y + h < high - 3 and (y + h) % 12 == 0: d.set(s * (mx + px + u), y + h, pz + w, 'air')
            if y % 12 == 11: d.set(s * mx, y, 0, W['light'])
        y = high; round_ = way == 2                                     # its crown: a gallery out on corbels, merlons in steps, a basin of fire
        for x in range(x0 - 2, x1 + 3):
            for z in range(z0 - 2, z1 + 3):
                e = min(x - x0 + 2, x1 + 2 - x, z - z0 + 2, z1 + 2 - z); k = x if z in (z0 - 2, z1 + 2) else z
                if round_: e = min((x1 - x0) / 2, (z1 - z0) / 2) + 2.4 - math.hypot((x - (x0 + x1) / 2) * min(1, (z1 - z0) / (x1 - x0)), (z - (z0 + z1) / 2) * min(1, (x1 - x0) / (z1 - z0))); k = int(math.atan2(z, x - (x0 + x1) / 2) * 12)
                if e < 0: continue
                if e < 1: d.set(s * x, y - 1, z, W['trim']) if k % 3 else None; d.set(s * x, y, z, W['trim']); d.set(s * x, y + 1, z, W['band']); d.set(s * x, y + 2, z, W['body']); m = [4, 3, 3, 2, 2, 3][k % 6] if way != 4 else [4, 4, 2][k % 3]; d.box(s * x, y + 3, z, s * x, y + m, z, W['trim'])
                else: d.set(s * x, y, z, W['walk']); d.set(s * x, y - 1, z, W['trim']) if e < 3 else None
        if way in (2, 5, 6): canopy(d, s * ((x0 + x1) // 2), high + 1, 0, min(x1 - x0, z1 - z0) // 2 - 2, [0, 0, 18, 0, 0, 14, 26][way], W, way)
        else:
            for x in (x0 + 1, x1 - 1):
                for z in (z0 + 1, z1 - 1): brazier(d, s * x, y + 1, z, W)
        if way in (0, 3, 5):                                            # a long banner of cloth down each face
            for sg in (1, -1):
                m = (inner + X - 4) // 2; col, rim = [('red_wool', 'yellow_wool'), 0, 0, ('orange_wool', 'black_wool'), 0, ('black_wool', 'yellow_wool')][way]
                for y in range(high // 4, high * 3 // 5):
                    qz = next((z * sg for z in range(deep + 3, 0, -1) if d.get(s * m, y, z * sg)), deep) + sg
                    for x in range(-3, 4):
                        if y < high // 4 + 2 - abs(x) + (3 if abs(x) == 3 else 0): continue
                        d.set(s * (m + x), y, qz, rim if abs(x) == 3 or y == high * 3 // 5 - 1 or abs(x) + abs(y - high * 2 // 5) == 3 else col)
    # between them: the passage under a pointed vault, rooms over it, a gallery from tower to tower
    top = high - 12; D0 = deep - 4; vault = lambda a: rise - int((a / arch) ** (2.2 if way % 2 == 0 else 3.4) * (rise * (.46 if way % 2 == 0 else .3)))
    for z in range(-D0, D0 + 1):
        fl = 0 if z > D0 - 4 else step if z < -D0 + 2 else min(step, max(0, (D0 - 4 - z) * step // (2 * D0 - 6)))
        for x in range(-inner, inner + 1):
            a = abs(x); v = vault(a) if a <= arch else 0
            for y in range(-4, top + 1):
                fc = z in (-D0, D0)
                if a <= arch and fl < y < v: b = 'air'
                elif y <= fl: b = W['walk'] if y == fl and a > 1 else W['band'] if y == fl else W['base']
                elif a <= arch and y == v: b = W['trim'] if fc or z % 6 == 0 else W['back']
                elif fc and way == 1: b = W['trim'] if y in (top, v + 1) else W['light'] if a % 4 == 2 and top - 10 <= y <= top - 5 else W['rib'] if a % 4 == 0 and y > rise + 2 else W['body']
                elif fc and way in (4, 6): b = W['trim'] if y in (top, top - 1) else W['light'] if a * a + (y - rise - 9) ** 2 <= 5 else W['band'] if 14 <= a * a + (y - rise - 9) ** 2 <= 22 else W['rib'] if a % 5 == 0 and y > v + 1 else W['body']
                elif fc: b = W['trim'] if y in (top, top - 1) else W['band'] if y in (v + 1, top - 4) and a <= arch or (a + y) % 10 == 0 and y > v + 3 else W['light'] if a % 6 == 3 and top - 12 <= y <= top - 8 else W['body']
                elif rise + 4 < y < top and a < inner: b = W['walk'] if y == rise + 5 else 'air'
                else: b = W['body']
                d.set(x, y, z, b)
        if z % 6 == 0:
            for s in (-1, 1): d.set(s * arch, 9, z, W['light']); d.box(s * arch, fl + 1, z, s * arch, 8, z, W['rib']); d.set(s * arch, 10, z, W['trim'])
    for x in range(-arch, arch + 1):                                    # the grille, drawn up
        for y in range(vault(abs(x)) - 4, vault(abs(x))): d.set(x, y, D0 - 6, 'iron_bars')
    for x in range(-inner, inner + 1):
        for z in range(-D0, D0 + 1):
            if abs(z) == D0: m = [3, 2, 1, 1, 2][x % 5]; d.box(x, top + 1, z, x, top + m, z, W['trim']); d.set(x, top + 1, z, W['band'])
    return d.done()


def canopy(d, cx, y0, cz, r, h, W, way):
    """A roof over a tower's head: a round cone with an eave (2), a pavilion of two roofs (5), a needle on eight ribs (6)."""
    for y in range(h + 1):
        t = y / h; q = {2: (r + 1) * (1 - t) ** .8, 5: (r + 1) * (1 - t) if t < .5 or t > .62 else (r + 1) * .62, 6: (r + 1) * (1 - t) ** 1.6}[way]
        for x in range(-int(q) - 1, int(q) + 2):
            for z in range(-int(q) - 1, int(q) + 2):
                e = q + .4 - (math.hypot(x, z) if way == 2 else max(abs(x), abs(z)) if way == 5 else max(abs(x), abs(z), (abs(x) + abs(z)) / 1.4))
                if e < 0: continue
                if e < 1.3: d.set(cx + x, y0 + 5 + y, cz + z, W['band'] if (x == 0 or z == 0 or abs(x) == abs(z)) and way != 5 or y in (0,) else 'nether_bricks' if way == 2 else 'red_nether_bricks' if way == 5 else W['back'])
    for a in range(8):
        x, z = round(r * math.cos(a * math.pi / 4)), round(r * math.sin(a * math.pi / 4)); d.box(cx + x, y0, cz + z, cx + x, y0 + 5, cz + z, W['rib'])
    d.box(cx, y0 + 5 + h, cz, cx, y0 + 8 + h, cz, W['band']); d.set(cx, y0 + 9 + h, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); d.box(cx - 1, y0, cz - 1, cx + 1, y0, cz + 1, W['trim']); d.set(cx, y0 + 1, cz, W['light'])


def brazier(d, x, y, z, W):
    d.box(x, y, z, x, y + 1, z, wl(W['walk'].partition('[')[0] if stem(W['walk'].partition('[')[0]) + '_wall' in WALLS else 'polished_blackstone'))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): d.set(x + a, y + 2, z + b, W['band'] if (a or b) else 'netherrack')
    for a, b, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south'), (0, 1, 'north')): d.set(x + a, y + 3, z + b, trap('crimson', f, 'bottom', True))
    d.set(x, y + 3, z, 'fire[age=0,east=false,north=false,south=false,up=false,west=false]')


WALLS = {'polished_blackstone_wall', 'polished_blackstone_brick_wall', 'nether_brick_wall', 'red_nether_brick_wall', 'deepslate_tile_wall', 'blackstone_wall'}


def tower(W, kind, r, high, reach=0):
    """A tower on a corner of the wall: round, eight-sided or square, standing out before it on either hand; y 0 in the ground before the wall."""
    d = D(high); d.R = r + 6; T = dict(disc=disc, oct=octagon, square=square)[kind]
    for y in range(-6, high + 1):
        q = r + (3 if y < 3 else 2 if y < 6 else 1 if y < 9 else 0); t = T(q); ring = y in (9, high // 2, high - 5); lit = 14 < y < high - 9 and (y - 15) % 11 < 4
        for x in range(-q - 1, q + 2):
            for z in range(-q - 1, q + 2):
                e = t(x, z)
                if e < 0: continue
                a = math.atan2(z, x) / math.pi * 8; near = abs(a - round(a)); rib = round(a) % 2 == 0 and near < .28; slit = round(a) % 2 == 1 and near < .16
                if e < 1: v = W['base'] if y < 9 else W['trim'] if ring else W['band'] if y in (high - 7, high // 2 + 1) else W['rib'] if rib else W['light'] if slit and lit else W['body']
                elif e < 3 or y < 1: v = W['back'] if e < 2 and y >= 9 else W['base']
                else: v = W['walk'] if y % 11 == 0 else 'air'
                d.set(x, y, z, v)
    for y in range(1, high):                                            # the stair up its inside
        a = y * .42; x, z = round((r - 4.2) * math.cos(a)), round((r - 4.2) * math.sin(a))
        for u, w in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            if T(r)(x + u, z + w) >= 3:
                d.set(x + u, y, z + w, W['walk'])
                for h in (1, 2, 3): d.set(x + u, y + h, z + w, 'air') if y + h < high else None
    q = r + 3; t = T(q)                                                 # the head, wider than the shaft
    for y in range(high - 4, high + 6):
        for x in range(-q - 1, q + 2):
            for z in range(-q - 1, q + 2):
                e = t(x, z); m = abs(math.atan2(z, x) / math.pi * 14)
                if e < 0: continue
                if y < high: v = W['trim'] if (3 - (y - high + 4)) <= e < 4 - (y - high + 4) + .9 and int(m) % 2 == 0 else W['trim'] if y == high - 1 and e < 4 else None
                elif y == high: v = W['trim'] if e < 1.2 else W['walk']
                elif y == high + 1: v = W['band'] if e < 1 else 'air'
                elif y <= high + 3: v = W['body'] if e < 1 else 'air'
                else: v = W['trim'] if e < 1 and int(m) % 2 == 0 and (y == high + 4 or int(m) % 4 == 0) else None
                if v: d.set(x, y, z, v)
    # over it a lantern of eight ribs that lean together, fire in their midst
    h = max(12, int(r * 1.5))
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        for y in range(h + 1): q = (r - 2) * (1 - (y / h) ** 1.7) + .6; x, z = round(q * math.cos(a)), round(q * math.sin(a)); d.set(x, high + 1 + y, z, W['rib'] if y % 5 else W['band'])
    for y in range(3): d.box(-1, high + 1 + y, -1, 1, high + 1 + y, 1, W['trim'] if y < 2 else W['band'])
    d.box(0, high + 3, 0, 0, high + 3, 0, 'netherrack'); d.set(0, high + 4, 0, 'fire[age=0,east=false,north=false,south=false,up=false,west=false]'); d.box(0, high + h + 1, 0, 0, high + h + 2, 0, W['band']); d.set(0, high + h + 3, 0, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    return d.done()


if __name__ == '__main__':
    import os
    import sys
    from metro import City, look, table
    from purgatory import WALL
    c = City('x', 160, 0, 160, 'blackstone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, 'polished_blackstone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    def at(d, n, x, z, t=0): q = c.template(n, d.c, d.be); a, b, e = q['at']; c.place(n, x + a, 20 + b, z + e, t)
    if sys.argv[1] == 'gate': 
        for i, k in enumerate(map(int, sys.argv[2].split(','))):
            from purgatory import GATES
            at(gate(WALL[k], *GATES[k], step=0, way=k), 'g%d' % k, -100 + i * 100, 0)
        shots = [(S + 'pt_a.png', (60, 60, 158), (0, 50, 0), 84, (1500, 760), 4)]
    else:
        for i, (k, t, r, h) in enumerate([(0, 'oct', 13, 62), (1, 'disc', 10, 42), (4, 'square', 10, 50), (6, 'oct', 12, 70)]): at(tower(WALL[k], t, r, h), 't%d' % i, -75 + i * 48, 0)
        shots = [(S + 'pt_a.png', (30, 60, 150), (0, 58, 0), 60, (900, 760), 4), (S + 'pt_b.png', (-95, 30, 62), (-60, 62, 0), 62, (900, 760), 4)]
    raw = '/tmp/pt.raw'; c.raw(raw, table()); look(raw, shots, 'hell')
