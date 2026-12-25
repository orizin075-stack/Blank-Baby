"""heiankit.py (r114, the user: "和風やるんだったらできれば江戸と平安両方作ってほしい"): how they built in the capital of Heian, for its palace and its town: round pillars of vermilion, white plaster between them, windows of green upright bars, brackets
with yellow ends under eaves that reach far out; roofs of cypress bark, of green tiles where the emperor sits; floors on posts with a rail round them; walks with a roof from house to house. After the shrine that repeats the
court of audience at five eighths, the phoenix hall at Uji, and what the scrolls show of the town."""
from grandeast import *  # noqa: F401,F403

RL, RF, GR, GOLD = 'stripped_acacia_log', 'acacia_fence', 'warped_fence', 'gold_block'
RED = {'red': ('acacia_planks', {}), 'beam': ('acacia_planks', {}), 'tile': ('dark_prismarine warped_planks', dict(course=5)), 'tridge': ('waxed_oxidized_cut_copper', {})}
red = lambda a='y': RL + '[axis=%s]' % a
TR = lambda w, f, half='top', o='true': '%s_trapdoor[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]' % (w, f, half, o)


def spans(n, bay):
    """Where pillars stand along a side n long: a bay of odd width in the middle."""
    m = max(1, round(n / bay)); m += m % 2 == 0; return sorted({round(i * n / m) for i in range(m + 1)})


def pillars(k, x0, z0, x1, z1, y, h, bay=4, col=None, foot=True):
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in spans(n, bay): x, z = at(q, 0); [k.g.set(x, y + v, z, ('#quoin' if 'quoin' in k.roles else '#trim') if v == 1 and foot and col is None else (col or red)('y')) for v in range(1, h + 1)]


def eaves(k, x0, z0, x1, z1, y, col=None):
    """The head beam, white between the brackets, the brackets with their yellow ends."""
    g = k.g; c = col or red; B_ = Mat('beam')
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = spans(n, 4)
        for q in range(n + 1):
            x, z = at(q, 0); g.set(x, y, z, c('x' if f in ('north', 'south') else 'z')); g.set(x, y + 1, z, B_.b if q in P_ else '#wall'); a, b = at(q, 1)
            if q in P_: g.put(a, y + 1, b, B_.up(OPP[f])); g.put(a, y, b, 'birch_trapdoor[facing=%s,half=top,open=true,powered=false,waterlogged=false]' % f if False else AIR)


def rail(k, x0, z0, x1, z1, y, gap=(), f_=RF, cap=GOLD):
    """A rail of vermilion along an edge, its corner posts capped with gilt; gap: cells left open."""
    g = k.g
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(n + 1):
            x, z = at(q, 0)
            if (x, z) in gap or not g.empty(x, y + 1, z): continue
            g.set(x, y + 1, z, f_)
    for x in (x0, x1):
        for z in (z0, z1):
            if (x, z) not in gap and cap: g.set(x, y + 1, z, red() if f_ == RF else f_); g.set(x, y + 2, z, 'birch_button[face=floor,facing=north,powered=false]' if False else 'light_weighted_pressure_plate[power=0]' if False else AIR)


def house(k, x0, z0, x1, z1, y, h, roof='tile', ridge='tridge', gable='x', over=4, door=2, open_='', back=True, bay=4, col=None, bars=GR, floor='#floor', rise=.55, curl=.9, top=None, ends=True, reach=6, solid=''):
    """A hall: pillars at its bays, between them a white foot, green bars, white over them; a door in the middle of the south (and the north). open_: sides without walls. solid: sides all of plaster. Returns its ridge."""
    g = k.g; c = col or red; m = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): g.set(x, y, z, floor); k.floors[(x, z)] = y; [g.set(x, y + v, z, AIR) for v in range(1, h + 2)]
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = spans(n, bay)
        for q in range(n + 1):
            x, z = at(q, 0); post = q in P_; near = min(abs(q - p) for p in P_)
            if post: [g.set(x, y + v, z, c()) for v in range(1, h)]; continue
            if f[0] in open_: continue
            for v in range(1, h): g.set(x, y + v, z, '#wall' if f[0] in solid or v == 1 or v == h - 1 and h > 4 or near == 1 and bay > 4 else bars)
    for f, zz in (('south', z1), ('north', z0)):
        if door and (f == 'south' or back) and f[0] not in open_:
            for q in range(-door, door + 1): [g.set(m + q, y + v, zz, AIR if v < min(h - 1, 5) else '#wall') for v in range(1, h)]
    eaves(k, x0, z0, x1, z1, y + h, c)
    t = k.sweep(x0, z0, x1, z1, y + h + 1, over, rise=rise, curl=curl, bend=.035, top=top, reach=reach, gable=gable, ridge=ridge, role=roof, fill='#wall')
    if ends and gable and top is None: shibi(k, x0 - over, z0 - over, x1 + over, z1 + over, t, gable, over + 3)
    return t


def shibi(k, X0, Z0, X1, Z1, t, ax, gi):
    """The gilded ends of a ridge."""
    g = k.g; m = (Z0 + Z1) // 2 if ax == 'x' else (X0 + X1) // 2
    for u in ((X0 if ax == 'x' else Z0) + gi - 1, (X1 if ax == 'x' else Z1) - gi + 1):
        p = lambda v: (u, v, m) if ax == 'x' else (m, v, u); y = max((v for v in range(t - 3, t + 4) if not g.empty(*p(v))), default=t); g.set(*p(y), GOLD); g.set(*p(y + 1), GOLD)


def walk(k, x0, z0, x1, z1, y, wall='', h=4, roof='tile', ridge='tridge', bay=4, col=None, rail_=''):
    """A roofed walk, its roof along its longer side: pillars on both edges; on the sides in `wall` plaster and green bars between them, on those in `rail_` a rail."""
    g = k.g; ax = 'x' if x1 - x0 >= z1 - z0 else 'z'; c = col or red
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): g.set(x, y, z, '#floor'); k.floors[(x, z)] = y; [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
    for f, n, at in k.sides(x0, z0, x1, z1):
        if (f in ('north', 'south')) != (ax == 'x'): continue
        P_ = spans(n, bay)
        for q in range(n + 1):
            x, z = at(q, 0); [g.set(x, y + v, z, c()) for v in range(1, h)] if q in P_ else None
            if f[0] in wall and q not in P_: [g.set(x, y + v, z, '#wall' if v in (1, h - 1) else GR if c is red else k.P['fence']) for v in range(1, h)]
            elif f[0] in rail_ and q not in P_: g.set(x, y + 1, z, RF if c is red else k.P['fence'])
            g.set(x, y + h, z, c(ax))
    R, T = Mat(roof), Mat(ridge); a0, a1 = (z0, z1) if ax == 'x' else (x0, x1); mid = (a0 + a1) / 2; half = (a1 - a0) / 2 + 1
    for u in range(a0 - 1, a1 + 2):
        d = half - abs(u - mid); v = y + h + 1 + d * .5; lo, hi = ('south', 'north') if ax == 'x' else ('east', 'west')
        for w in range((x0 if ax == 'x' else z0), (x1 if ax == 'x' else z1) + 1):
            x, z = (w, u) if ax == 'x' else (u, w); g.put(x, int(v), z, R.sb() if v == int(v) else R.b)
            if v != int(v): pass
            if abs(u - mid) < .6: g.set(x, int(v) + 1, z, T.sb()) if v == int(v) or True else None
            if a0 <= u <= a1 and g.empty(x, y + h, z): g.set(x, y + h, z, c('x' if ax == 'x' else 'z') if False else '#beam|sb|top') if (w % 2 == 0) else None


def turret(k, x, z, y, r=3, h=5, four=True, roof='tile', ridge='tridge', edge=1):
    """The towers either side of the great court: a room on pillars, a rail, a wide roof with a small one at each of its corners and a higher one in the middle."""
    g = k.g
    for a in range(-r - edge, r + edge + 1):
        for b in range(-r - edge, r + edge + 1): g.set(x + a, y, z + b, '#floor'); [g.set(x + a, y + v, z + b, AIR) for v in range(1, h + 8)]
    pillars(k, x - r, z - r, x + r, z + r, y, h - 1, 3 if r < 4 else 4, foot=False); eaves(k, x - r, z - r, x + r, z + r, y + h)
    t = k.sweep(x - r, z - r, x + r, z + r, y + h + 1, 3, rise=.5, curl=1., top=5, reach=5, ridge=ridge, role=roof); yy = y + h + 4
    for a in range(-2, 3):                                              # the room over it
        for b in range(-2, 3):
            e = max(abs(a), abs(b)); [g.set(x + a, yy + v, z + b, red() if abs(a) == abs(b) == 2 else GR if v == 2 and e == 2 else '#wall' if e == 2 else AIR) for v in range(0, 4)] if e else None
    eaves(k, x - 2, z - 2, x + 2, z + 2, yy + 4); t = k.sweep(x - 2, z - 2, x + 2, z + 2, yy + 5, 3, rise=.72, bend=.07, curl=1.1, reach=5, ridge=ridge, role=roof)
    for v in range(0, 3): g.set(x, t + v, z, GOLD if v < 2 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    if four:
        for sx in (-1, 1):
            for sz in (-1, 1):
                X, Z = x + sx * (r + 1), z + sz * (r + 1); w = max((v for v in range(y + h - 1, y + h + 6) if not g.empty(X, v, Z)), default=y + h + 2)
                for v in (1, 2): g.set(X, w + v, Z, red())
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1): g.set(X + a, w + 3, Z + b, Mat(roof).st(OPP[outward(a, b)]) if a or b else Mat(roof).b)
                g.set(X, w + 4, Z, GOLD)
    return t


def lantern_(k, x, z, y=0):
    """A lantern of stone (灯籠)."""
    g = k.g
    if not g.empty(x, y + 1, z) or not g.empty(x, y + 2, z): return
    for v, s in ((1, 'polished_andesite'), (2, 'andesite_wall'), (3, lantern(k.P['lamp'])), (4, 'smooth_stone_slab[type=bottom,waterlogged=false]')): g.set(x, y + v, z, s)


def pole(k, x, z, y, col, h=9):
    """The treasure poles of the New Year's audience (宝幢): lacquer, a gilt disc on top, a long cloth of one of the five colours."""
    g = k.g; g.set(x, y + 1, z, '#base'); [g.set(x, y + v, z, RF) for v in range(2, h + 1)]; g.set(x, y + h + 1, z, GOLD)
    for v in range(h - 5, h + 1): g.set(x + 1, y + v, z, col + '_wool') if v < h else g.set(x + 1, y + v, z, RF)


def bow(k, x, z, y, n, axis='x', w=1):
    """A bow of a bridge, vermilion rails to both sides (反り橋): 2 * n + 1 long."""
    g = k.g; B_ = Mat('red')
    for u in range(-n, n + 1):
        t = 1.9 * math.sqrt(max(0, 1 - (u / (n + .6)) ** 2)); h = math.floor(t * 2) / 2
        for q in range(-w - 1, w + 2):
            a, b = (x + u, z + q) if axis == 'x' else (x + q, z + u); [g.set(a, y + v, b, AIR) for v in range(1, 6)]; v = y + math.ceil(h) if h else y
            g.set(a, v, b, B_.b if h == 0 or h == int(h) else B_.sb('bottom'))
            if abs(q) == w + 1: g.set(a, v, b, B_.b); g.set(a, v + 1, b, RF if u % 3 else red())


def tsuiji(k, x0, z0, x1, z1, y, h=4, role='wall', roof='roof', ridge='ridge', posts=4):
    """A wall of beaten earth under a little roof, white, five fine lines of rank left out; posts in it."""
    g = k.g; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); vx, vz = abs(uz), abs(ux); R, T = Mat(roof), Mat(ridge); lo, hi = ('east', 'west') if vx else ('south', 'north')
    for q in range(n + 1):
        x, z = x0 + ux * q, z0 + uz * q
        for v in range(1, h + 1): g.set(x, y + v, z, '#base' if v == 1 else k.log() if q % posts == 0 and hasattr(k, 'log') else red() if q % posts == 0 else '#' + role)
        for s, f in ((-1, lo), (1, hi)): g.put(x + vx * s, y + h + 1, z + vz * s, R.st(f))
        g.set(x, y + h + 1, z, R.b); g.set(x, y + h + 2, z, T.sb())


def willow(k, x, z, y, h=6, r=3):
    """A willow by the avenue: its twigs hang."""
    g, R = k.g, k.g.rng; lv = lambda n: S(n, distance='1', persistent='true', waterlogged='false')
    for v in range(1, h): g.set(x, y + v, z, 'oak_log[axis=y]')
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            d = math.hypot(a, b)
            if d > r + .3: continue
            t = h + 1 - int(d * .5); [g.put(x + a, y + v, z + b, lv('azalea_leaves')) for v in range(t - (1 if d < r - 1 else 0), t + 1)]
            if d > r - 1.3 and (a * 3 + b * 5) % 3: [g.put(x + a, y + v, z + b, lv('azalea_leaves')) for v in range(max(3, t - R.randint(2, 4)), t)]
