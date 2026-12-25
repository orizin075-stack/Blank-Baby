"""grandart.py (r114, after the builders of KUN's 50人クラフト, whose films the user sent: the dragon round the cherry mountain, the throne and the crown for "a palace"): what makes a castle known at one glance. A dragon laid through the air along a
curve, its bones, a bird with spread wings, a crown about a spire, a cherry as broad as a house, clouds."""
from grandkit import *  # noqa: F401,F403
import granddark  # noqa: F401  (horn)


def V(*a): return np.array(a, dtype=float)


def unit(v): n = np.linalg.norm(v); return v / n if n else v


def curve(pts, step=.4):
    """A smooth way through the points: places about step apart."""
    P = [V(*q) for q in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; n = max(2, int(np.linalg.norm(c - b) / step * 1.15))
        for j in range(n): t = j / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2]); return out


def frames(C_):
    """At each place of a curve: along it, up from it, to its side."""
    F = []; u = V(0, 1, 0)
    for i in range(len(C_)):
        t = unit(C_[min(i + 1, len(C_) - 1)] - C_[max(i - 1, 0)]); w = V(0, 1, 0) * .35 + u * .65; w = w - t * float(w @ t); u = unit(w) if np.linalg.norm(w) > .08 else u; F.append((t, u, np.cross(t, u)))
    return F


def serpent(k, pts, rad, back='jade', mark='jade2', belly='belly', fin='fin', fins=2.2):
    """A long body along a curve: scales on its back, a pale belly, a comb down its spine. rad(t): how thick, t from tail to neck. Returns the end and its frame."""
    g = k.g; P = curve(pts); F = frames(P); n = len(P); best = {}
    for i, p in enumerate(P):
        r = rad(i / (n - 1)); m = int(r + 1.5); c = [int(round(q)) for q in p]
        for dx in range(-m, m + 1):
            for dy in range(-m, m + 1):
                for dz in range(-m, m + 1):
                    q = (c[0] + dx, c[1] + dy, c[2] + dz); d = math.dist(q, p)
                    if d <= r + .25 and (q not in best or d < best[q][0]): best[q] = (d, i, r)
    for q, (d, i, r) in best.items():
        o = V(*q) - P[i]; b, a = float(o @ F[i][1]), float(o @ F[i][2]); arc = i * .4
        g.set(*q, '#' + (belly if b < -.45 * r and r > 1.2 else mark if (int(arc / 1.7) + int((math.atan2(a, b) + math.pi) * 1.6)) % 3 == 0 else back))
    if fin:
        for i in range(4, n - 3, 2):
            r = rad(i / (n - 1)); h = fins * (.55 + .45 * abs(math.sin(i * .28))) * min(1, r / 1.8)
            for v in np.arange(0, h, .5): q = P[i] + F[i][1] * (r + .2 + v) - F[i][0] * v * .5; g.put(*[int(round(e)) for e in q], '#' + fin)
    return P[-1], F[-1]


def head(k, at, fwd, up=(0, 1, 0), s=1.0, back='jade', belly='belly', fin='fin', gold='gold', eye='shroomlight', jaw=.32):
    """A dragon's head: skull, long snout, the jaw open, teeth, antlers that sweep back, whiskers, a mane."""
    g = k.g; f = unit(V(*fwd)); u = unit(V(*up) - f * float(V(*up) @ f)); w = np.cross(f, u); at = V(*at); W = lambda a, b, c: at + (f * a + u * b + w * c) * s
    def put(a, b, c, role): q = W(a, b, c); g.set(*[int(round(e)) for e in q], role if ':' in role or role in ('shroomlight', 'quartz_block', 'emerald_block', 'glowstone', 'sea_lantern') else '#' + role)
    R = lambda lo, hi, st=.45: np.arange(lo, hi + 1e-6, st / s)
    for a in R(-3, 3.4):
        for b in R(-2.4, 2.6):
            for c in R(-2.5, 2.5):
                if (a / 3.3) ** 2 + (b / 2.5) ** 2 + (c / 2.5) ** 2 <= 1: put(a, b, c, back if b > -1.2 else belly)
    for a in R(2, 9):                                                   # the snout, a little turned up at its end; the jaw under it hangs open
        wd = 2.1 - .13 * (a - 2) + (.35 if a > 7.6 else 0); hi = 1.5 - .1 * (a - 2) + (.7 if a > 7.4 else 0)
        for c in R(-wd, wd):
            for b in R(-.4, hi): put(a, b, c, back if b > .1 else belly)
        if a < 8.2:
            y0 = -1.5 - jaw * (a - 1.5) * 1.1; jw = 1.7 - .12 * (a - 2)
            for c in R(-jw, jw): put(a, y0, c, belly); put(a, y0 - .8, c, back) if abs(c) < jw - .4 else None
            for c in (-.4, .4): put(a, y0 + .9, c, fin) if a < 7 else None
    for a in (3.2, 4.8, 6.4, 8.0):
        for c in (-1, 1): e = 2.0 - .13 * (a - 2); put(a, -1.1, c * e, 'quartz_block'); put(a, -1.5 - jaw * (a - 1.5) * 1.1 + .9, c * (e - .35), 'quartz_block') if a < 8 else None
    for c in (-1, 1):
        put(8.6, 1.9, c * 1.2, gold); put(1.9, 1.5, c * 2.35, eye); [put(a, 2.35, c * 2.3, gold) for a in (.9, 1.8, 2.7, 3.4)]
        k.horn([tuple(W(-.5, 2.2, c * 1.3)), tuple(W(-4, 6.4, c * 2.4)), tuple(W(-9, 7, c * 3.6))], gold, .85 * s, .3); k.horn([tuple(W(-4, 5, c * 2.3)), tuple(W(-4.5, 8, c * 3.4))], gold, .5 * s, .25)
        k.horn([tuple(W(8, .6, c * 1.8)), tuple(W(11, 0, c * 5)), tuple(W(8.5, -5, c * 6)), tuple(W(5, -6, c * 5))], gold, .35, .3)
        for i in range(7): b0 = 2.6 - i * .85; k.horn([tuple(W(-1.8 - i * .1, b0, c * (1.9 + .3 * min(i, 6 - i)))), tuple(W(-5.4 + i * .2, b0 * 1.5, c * (4.2 + .3 * min(i, 6 - i))))], fin, .8 * s, .25)
    k.horn([tuple(W(5, -3.4, 0)), tuple(W(3, -6.5, 0))], fin, .7 * s, .25)


def leg(k, a, b, c, back='jade', gold='gold', r=1.4):
    """A limb: shoulder, elbow, foot; four claws."""
    k.horn([a, b, c], back, r, r * .7); d = unit(V(*c) - V(*b)); w = unit(np.cross(d, V(0, 1, 0)) + V(1e-3, 0, 1e-3))
    for i in (-1.5, -.5, .5, 1.5): p = V(*c) + w * i * 1.1; k.horn([tuple(p), tuple(p + d * 2 + V(0, .8, 0)), tuple(p + d * 3.2 - V(0, 1.4, 0))], gold, .5, .25)


def cloudlet(k, x, y, z, w=5, role='cloud'):
    """A cloud as painters draw it: flat below, in bolls above, a curl at its end."""
    g, R = k.g, k.g.rng
    for i in range(4):
        cx = x + (i - 1.5) * w * .42; r = w * (.36 + .12 * (i in (1, 2))) + R.random() * .4
        for dx in range(-int(r + 1), int(r + 2)):
            for dy in range(0, int(r * 1.1 + 2)):
                for dz in range(-int(r * .8 + 1), int(r * .8 + 2)):
                    if (dx / r) ** 2 + (dy / (r * 1.02)) ** 2 + (dz / (r * .75)) ** 2 <= 1: g.put(cx + dx, y + dy, z + dz, '#' + role)
    for t in np.arange(0, 7.5, .3): q = w * .34 * (1 - t / 9); g.put(x + w * .95 + math.cos(t) * q, y + 1 + math.sin(t) * q * .9, z, '#' + role)


def bones(k, pts, r=1.4, every=5, ribs=(8, 12), role='bone', spikes=True, skip=()):
    """What is left of a dragon: its spine, joint after joint, thorns on it, ribs hanging to either hand."""
    g = k.g; P = curve(pts); F = frames(P); n = len(P)
    for i, p in enumerate(P):
        j = (i * .4) % 3; q = r * (1 if j < 2 else .62) * min(1, .35 + 1.6 * i / n); m = int(q + 1.5); c = [int(round(e)) for e in p]
        for dx in range(-m, m + 1):
            for dy in range(-m, m + 1):
                for dz in range(-m, m + 1):
                    v = (c[0] + dx, c[1] + dy, c[2] + dz)
                    if math.dist(v, p) <= q + .2: g.set(*v, '#' + role)
        if spikes and i % 8 == 4: k.horn([tuple(p + F[i][1] * q), tuple(p + F[i][1] * (q + 3.4 * min(1, i / n * 2)) - F[i][0] * 1.6)], role, .7, .25)
    st = int(every / .4)
    for a, i in enumerate(range(st, n - st, st)):
        t = i / n
        if any(lo <= t <= hi for lo, hi in skip): continue
        L = ribs[0] + (ribs[1] - ribs[0]) * math.sin(math.pi * min(1, t * 1.1)); p, (f, u, w) = P[i], F[i]
        for s in (-1, 1): k.horn([tuple(p), tuple(p + w * s * L * .62 + u * 1.5), tuple(p + w * s * L * .72 - u * L * .55), tuple(p + w * s * L * .3 - u * L)], role, .85, .3)


def skull(k, at, fwd, s=1.0, role='bone', eye='amethyst_block'):
    """A dragon's skull, the jaw fallen open."""
    g = k.g; f = unit(V(*fwd)); u = unit(V(0, 1, 0) - f * float(V(0, 1, 0) @ f)); w = np.cross(f, u); at = V(*at); W = lambda a, b, c: at + (f * a + u * b + w * c) * s; R = lambda lo, hi: np.arange(lo, hi + 1e-6, .45 / s)
    def put(a, b, c, r): g.set(*[int(round(e)) for e in W(a, b, c)], r)
    for a in R(-3, 9):
        wd = 2.6 - max(0, a - 1) * .17 if a > -2 else 1.8; hi = 2.6 - max(0, a) * .2
        for c in R(-wd, wd):
            for b in R(-.8, hi):
                hole = (.4 < a < 3 and abs(c) > wd - 1.5 and .3 < b < 1.9) or (a > 7 and abs(c) < .5 and b > .4) or (b < 0 and abs(c) < wd - .9 and a > 0)
                if not hole: put(a, b, c, '#' + role)
        if a < 8: y0 = -2.2 - .34 * (a + 1); [put(a, y0, c, '#' + role) for c in R(-wd * .8, wd * .8) if abs(c) > wd * .8 - 1.1 or a > 6.4]
    for a in (2.5, 4, 5.5, 7, 8.5):
        for c in (-1, 1): e = 2.3 - .17 * (a - 1); k.horn([tuple(W(a, -.8, c * e)), tuple(W(a, -2.4, c * e))], role, .4, .25)
    for c in (-1, 1): put(1.7, 1.1, c * 1.2, eye); k.horn([tuple(W(-2, 2, c * 1.8)), tuple(W(-6, 5, c * 4)), tuple(W(-11, 4, c * 4.6)), tuple(W(-13, 7, c * 4))], role, 1.2 * s, .3)


def bird(k, x, y, z, span=14, body='gold', wing='gold', tip='tile', deep='blue'):
    """A great bird that looks south, its wings spread, on whatever stands at x, y, z."""
    g = k.g
    for dx in range(-3, 4):
        for dy in range(0, 9):
            for dz in range(-3, 4):
                if (dx / 2.5) ** 2 + ((dy - 4) / 4.2) ** 2 + (dz / 2.3) ** 2 <= 1: g.set(x + dx, y + dy, z + dz, '#' + (deep if dz > 0 and 1 < dy < 6 and (dx + dy) % 2 == 0 else body))
    for dx in range(-2, 3):
        for dy in range(0, 4):
            for dz in range(-1, 3):
                if (dx / 1.7) ** 2 + ((dy - 1.5) / 1.9) ** 2 + ((dz - .5) / 1.8) ** 2 <= 1: g.set(x + dx, y + 8 + dy, z + dz, '#' + body)
    for q, dy in ((3, 9), (4, 9), (4, 8)): g.set(x, y + dy, z + q, 'orange_terracotta' if False else '#beak')
    for s in (-1, 1): g.set(x + s, y + 10, z + 2, 'black_concrete'); [g.set(x + s * i, y + 12 + i, z - i, '#' + body) for i in (0, 1, 2)]
    for s in (-1, 1):
        for i in range(2, span + 1):
            t = i / span; top = 6 + 6.5 * math.sin(math.pi * min(1, t ** .75) * .62); L = (5.5 + 3.5 * math.sin(math.pi * t)) * (1 - .25 * t); q = int(round(top)); n = int(round(L)) + (i % 2)
            for v in range(n):
                f = v / max(1, n - 1); role = body if f < .34 else tip if f < .72 else deep if i % 3 else body
                for o in ((0, -1) if f < .34 else (0,)): g.set(x + s * i, y + q - v, z - int(i * .18) + o, '#' + role)
    for i in range(-3, 4):
        for v in range(0, 7 - abs(i)): g.set(x + i, y + 1 - v if False else y + 2, z - 3 - v, '#' + (deep if v > 3 else tip if v > 1 else body))


def crown(k, cx, cz, y, r, points=8, high=4, gold='gold', gems=('redstone_block', 'lapis_block', 'emerald_block', 'diamond_block')):
    """A crown about a tower: a band, stones in it, points with pearls."""
    g = k.g
    for dx in range(-int(r + 2), int(r + 3)):
        for dz in range(-int(r + 2), int(r + 3)):
            d = math.hypot(dx, dz)
            if not r - .6 < d <= r + .55: continue
            a = (math.degrees(math.atan2(dz, dx)) % (360 / points)) / (360 / points); e = min(a, 1 - a) * 2; h = 2 + max(0, high * (1 - e * 1.9))
            for v in range(0, int(round(h)) + 1): g.set(cx + dx, y + v, cz + dz, '#' + gold)
            g.set(cx + dx, y - 1, cz + dz, Mat(gold).up(OPP[outward(dx, dz)])) if g.empty(cx + dx, y - 1, cz + dz) else None
    for i in range(points):
        for off, v, rr in ((0, high + 3, 0), (.5, 1, .8)):
            an = 2 * math.pi * (i + off) / points; x, z = cx + round((r + rr) * math.cos(an)), cz + round((r + rr) * math.sin(an)); g.set(x, y + v, z, 'smooth_quartz' if not off else gems[i % len(gems)])


def greatcherry(k, x, y, z, h=22, r=13, lean=(4, -3), leaf='cherry_leaves', wood='cherry_wood', petals=True, seed=3):
    """A cherry as broad as a house: a bent trunk, roots, limbs that spread low, blossom in flat clouds with sky between."""
    g, R = k.g, random.Random(seed); wd = wood + '[axis=y]'
    def limb(P, r0, r1):
        n = int(sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)) * 2) + 2
        for i in range(n + 1):
            t = i / n; q = [np.array(p, float) for p in P]
            while len(q) > 1: q = [a + (b - a) * t for a, b in zip(q, q[1:])]
            rr = r0 + (r1 - r0) * t; m = math.ceil(rr)
            for dx in range(-m, m + 1):
                for dy in range(-m, m + 1):
                    for dz in range(-m, m + 1):
                        if dx * dx + dy * dy + dz * dz <= rr * rr + .3: g.set(q[0][0] + dx, q[0][1] + dy, q[0][2] + dz, wd)
    top = (x + lean[0], y + h * .55, z + lean[1]); limb([(x, y, z), (x - lean[0] * .8, y + h * .25, z), top], 2.3, 1.7)
    for i in range(6): a = i * 1.05; limb([(x, y + 1.5, z), (x + 3 * math.cos(a), y + 1, z + 3 * math.sin(a)), (x + 5 * math.cos(a), y, z + 5 * math.sin(a))], 1.1, .4)
    P = []
    for i in range(9):
        a = i * 2.4 + .4; L = r * (.42 + .5 * R.random()); e = (top[0] + math.cos(a) * L, y + h * (.72 + .3 * R.random()) + (3 if i < 2 else 0), top[2] + math.sin(a) * L); limb([top, (top[0] + math.cos(a) * L * .5, top[1] + 1.5, top[2] + math.sin(a) * L * .5), e], 1.2, .4); P.append(e)
    P.append((top[0], y + h * 1.12, top[2]))
    for e in P:
        a, b = r * (.36 + .12 * R.random()), r * .17
        for dx in range(-int(a + 1), int(a + 2)):
            for dy in range(-int(b + 1), int(b + 2)):
                for dz in range(-int(a + 1), int(a + 2)):
                    d = (dx / a) ** 2 + (dy / (b if dy > 0 else b * .7)) ** 2 + (dz / a) ** 2
                    if d <= 1 and (d > .35 or R.random() < .4) and R.random() < .93: g.put(e[0] + dx, e[1] + dy + 1, e[2] + dz, S(leaf, distance='1', persistent='true', waterlogged='false'))
    if petals:
        for _ in range(170):
            a, b = R.random() * 6.28, r * R.random() ** .6; px, pz = int(x + lean[0] * .6 + math.cos(a) * b), int(z + math.sin(a) * b)
            for q in range(y + 6, y - 6, -1):
                s = g.get(px, q, pz)
                if s and s != AIR:
                    if g.empty(px, q + 1, pz) and s[0] == '#' and '|' not in s: g.set(px, q + 1, pz, 'pink_petals[facing=north,flower_amount=%d]' % R.randint(1, 4))
                    break


for f in (serpent, head, leg, cloudlet, bones, skull, bird, crown, greatcherry): setattr(Castle, f.__name__, f)
