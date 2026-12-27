"""fleetships.py (r116): the ten other sky battleships (the first, the west's, is in fleetgen.py). What holds each up in the air is its country's own: fans of paper, a cloud, paddle wheels and battened sails, a
balloon like a dome, three woven balloons over a boat of reeds, steam and gas cylinders, outriggers with lifting screws, crystals under a cathedral, furnaces, sails of ice. No beasts, no bones, no clocks."""
import math
from fleetgen import *  # noqa: F401,F403
from fleetgen import Hull, ball, marks, pod, strut
from grandkit import Mat, OPP

GOLD = 'gold_block'; WL = 'polished_blackstone_wall[east=%s,north=%s,south=%s,up=%s,waterlogged=false,west=%s]'; FACE = {1: 'east', -1: 'west'}


def lan(kind='lantern', hang=False): return '%s[hanging=%s,waterlogged=false]' % (kind, 'true' if hang else 'false')
def trap(n, f, half='bottom', op=False): return '%s_trapdoor[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]' % (n, f, half, 'true' if op else 'false')
def log(n, a='y'): return '%s[axis=%s]' % (n, a)
def slab(n, t='bottom'): return '%s_slab[type=%s,waterlogged=false]' % (n, t)


def port(k, M, x, y, z, s, lid=None, frame='black_concrete'):
    """One gun in a side: x is the wall's own column."""
    k.g.set(x, y, z, frame); k.g.set(x + s, y, z, WL % ('low', 'none', 'none', 'false', 'low')); M['side'].append([x + s * 1.2, y + .5, z + .5, s])
    if lid: k.g.set(x + s, y + 1, z, trap(lid, FACE[s], 'top'))


def turret(k, M, z, y, base, drum, cap, r=3, l=6, x=0, way=1, n=(-1, 1), hi=0):
    """A turret of great guns; way: 1 to the bow, -1 to the stern."""
    g = k.g
    for q in range(hi + 1):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if math.hypot(a, b) <= r + .3: g.set(x + a, y + q, z + b, base)
    for a in range(-r + 1, r):
        for b in range(-r, r):
            if math.hypot(a, b) <= r - .5: g.set(x + a, y + hi + 1, z + b, drum); g.set(x + a, y + hi + 2, z + b, cap) if math.hypot(a, b) <= r - 1.2 else None
    for q in n:
        for v in range(1, l + 1): g.set(x + q, y + hi + 1, z + way * (v + 1), 'polished_blackstone' if v < 3 else WL % ('none', 'low', 'low', 'false', 'none'))
        M['up'].append([x + q + .5, y + hi + 1.7, z + way * (l + 2) + .5])


def storey(k, x0, z0, x1, z1, y, h, post, wall, win=None, every=4, floor='#floor', sill=None, doors='', head=None, seldom=False):
    """A room: posts at its bays, a sill, windows, a head beam; doors: 'n', 's'."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, y, z, floor); e = x in (x0, x1) or z in (z0, z1)
            for v in range(1, h + 1): g.set(x, y + v, z, AIR) if not e else None
    for side in 'nsew':
        n = x1 - x0 if side in 'ns' else z1 - z0; bays = max(1, round(n / every)); P_ = {round(q * n / bays) for q in range(bays + 1)}
        for q in range(n + 1):
            x, z = (x0 + q, z0 if side == 'n' else z1) if side in 'ns' else (x0 if side == 'w' else x1, z0 + q)
            for v in range(1, h + 1): g.set(x, y + v, z, post if q in P_ else head if head and v == h else sill if sill and v == 1 else win if win and 1 < v < h and (not seldom or (q % 2 and v == 2)) else wall)
        if side in doors:
            m = (x0 + x1) // 2; z = z0 if side == 'n' else z1
            for v in (1, 2, 3)[:max(2, h - 2)]: [g.set(m + q, y + v, z, AIR) for q in (0,)]


def bay(k, M, zs, y, lamp='lantern', z0=6, z1=48, step=8, h=None):
    """Beneath: where the bombs fall from, and the lamps along the keel."""
    g = k.g
    for z in zs: M['under'].append([.5, y(z) - 1., z + .5]); [g.set(x, math.floor(y(z)), z, trap('iron', 'north', 'top')) for x in (-1, 1)]
    for z in range(z0, z1, step): g.set(0, math.floor(y(z)) - 2, z, lan(lamp, True))


def crewed(M, h, zs, x=4):
    for z in zs: M['crew'] += [[-x + .5, h.top(z) + 1, z + .5], [x + .5, h.top(z) + 1, z + .5]]


def gored(cx, cz, n, cols, rib=None):
    """The cloth of a round balloon in strips from pole to pole."""
    def f(x, y, z):
        a = (math.atan2(z - cz, x - cx) / math.tau * n) % n; i = int(a)
        return rib if rib and min(a - i, 1 - a + i) * math.tau / n * math.hypot(x - cx, z - cz) < .5 else cols[i % len(cols)]
    return f


# ---------------------------------------------------------------------------------------------------------------------- 和
def folk_wa(A):
    """安宅船: a hull like a box with a gallery of shields over its whole length and beyond its sides, loopholes all round; a keep of three roofs on it, a turret at the bow; the great square sail; and what bears it up
    are fans, opened to both sides, paper on ribs with the red disc."""
    k = A.H('skyship', 621); g = k.g; M = marks(); L = 50; dk, sp = 'dark_oak_planks', 'spruce_planks'; k.roles['copper'] = (['waxed_exposed_cut_copper'], {}); BL = 'dark_oak_log'
    h = Hull(k, L, 8, 7, 10, 3.0, .24, .92, (.62, .3), (1, 1), 0., planks=sp, wale=dk, under='#copper', rail=dk, rib=5).shell(); t = 11
    X = 9
    for z in range(3, 45):                                                      # the gallery (総矢倉)
        w = X if z < 42 else X - (z - 41)
        for x in range(-w, w + 1):
            e = abs(x) == w or z in (3, 44); post = (abs(x) == w and (z - 3) % 4 == 0) or (z in (3, 44) and x % 4 == 0)
            for v in range(0, 5):
                if e: g.set(x, t + v, z, log(BL) if post else dk if v in (0, 1) else '#wall' if v in (2, 3) else dk)
                elif v == 0: g.set(x, t, z, sp)
                else: g.set(x, t + v, z, AIR)
            g.set(x, t + 5, z, dk if e else '#floor')
        for s in (-1, 1):
            g.set(s * w, t + 6, z, 'dark_oak_fence') if (z - 3) % 4 else (g.set(s * w, t + 6, z, log(BL)), g.set(s * w, t + 7, z, lan()) if (z - 3) % 8 == 0 else None)
            if abs(w) == X and h.edge(z) < X: g.set(s * X, t - 1, z, slab('dark_oak', 'top'))
    for x in range(-X, X + 1): g.set(x, t + 6, 3, 'dark_oak_fence')
    for z in range(5, 40, 4):
        for s in (-1, 1): port(k, M, s * X, t + 2, z, s, 'dark_oak')
    h.ports(range(10, 41, 5), 4, M, lid='spruce')
    d = t + 5
    # the keep: three storeys, each drawn in, white over dark boards
    storey(k, -5, 14, 5, 26, d, 4, '#wall', '#wall', '#glass', 5, sill=dk, doors='ns', head='#wall', seldom=True); k.sweep(-5, 14, 5, 26, d + 5, 2, rise=.55, curl=1., top=3, reach=4, role='roof', ridge='ridge')
    storey(k, -4, 16, 4, 24, d + 7, 3, '#wall', '#wall', '#glass', 4, sill='#wall', head='#wall', seldom=True); k.sweep(-4, 16, 4, 24, d + 11, 2, rise=.6, curl=1., top=3, reach=4, role='roof', ridge='ridge')
    storey(k, -2, 17, 2, 23, d + 13, 3, '#wall', '#wall', '#glass', 3, sill='#wall', head='#wall', seldom=True); k.sweep(-2, 17, 2, 23, d + 17, 2, rise=.7, curl=1.1, bend=.06, gable='z', reach=4, role='roof', ridge='ridge')
    for x in (-3, 3): [g.put(x, d + 13, z, dk) for z in range(16, 25)]; [g.put(x, d + 14, z, 'dark_oak_fence') for z in range(16, 25)]
    # the turret at the bow, the captain's house at the stern
    storey(k, -3, 36, 3, 41, d, 3, log(BL), '#wall', '#glass', 3, sill=dk, doors='n', head=dk); k.sweep(-3, 36, 3, 41, d + 4, 2, rise=.6, curl=1., gable='x', reach=4, role='roof', ridge='ridge')
    storey(k, -4, 4, 4, 9, d, 3, log(BL), '#wall', '#glass', 4, sill=dk, doors='s', head=dk); k.sweep(-4, 4, 4, 9, d + 4, 2, rise=.6, curl=1., gable='x', reach=4, role='roof', ridge='ridge')
    # the mast, its sail of white cloth with three dark stripes
    for v in range(1, 23): g.set(0, d + v, 31, log('stripped_spruce_log'))
    for x in range(-9, 10): g.set(x, d + 21, 32, log(BL, 'x')); g.set(x, d + 7, 32, log(BL, 'x'))
    for x in range(-8, 9):
        for v in range(8, 21): g.set(x, d + v, 33 + (1 if 9 < v < 19 and abs(x) < 7 else 0), 'blue_wool' if abs(x) in (0, 4, 8) else 'white_wool')
    for s in (-1, 1): strut(g, (s * 8, d + 1, 34), (s * 9, d + 20, 32), 'chain[axis=y,waterlogged=false]')
    # the fans: ribs from one pivot, paper between them, a red disc, a gilt rim; two to a side, held out over the gallery like wings
    for s in (-1, 1):
        for zc in (13, 35):
            for a in range(0, 15):
                for u in range(-14, 15):
                    rr = math.hypot(a, u); an = math.degrees(math.atan2(u, a))
                    if not 1.8 < rr <= 13.4 or abs(an) > 64: continue
                    rib = min((an + 64) % 16, 16 - (an + 64) % 16) * math.pi / 180 * rr < .5 and rr < 12.4
                    x = s * (X + 1 + a); y = t + 3 + a // 3
                    g.set(x, y, zc + u, GOLD if rr > 12.4 else 'red_concrete' if math.hypot(a - 8, u) < 3.2 else dk if rib or rr < 4 else 'white_concrete')
            for q in range(3): g.set(s * (X + 1), t + 2 + q, zc, GOLD if q == 1 else dk)
    turret(k, M, 45, h.top(45), 'polished_andesite', '#copper', dk, 2, 4)
    M['helm'] = [.5, d + 1, 11.5]; bay(k, M, (18, 24, 30), lambda z: h.keel(z) - 1, z0=8, z1=44)
    for z in (12, 28, 34): M['crew'] += [[-7.5, d + 1, z + .5], [8.5, d + 1, z + .5]]
    M['crew'] += [[-2.5, d + 1, 34.5], [3.5, d + 1, 34.5]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 雅
def folk_heian(A):
    """A hall such as stands at Uji, red and white under green tiles, with its galleries to both sides and their turrets, borne on a bank of cloud as in the old paintings of the descent from heaven; its guns stand
    between the pillars of the terrace."""
    import heiankit as HK
    k = A.H('skyship', 631); g = k.g; M = marks(); k.roles['c0'] = (['white_concrete'], {}); k.roles['c1'] = (['snow_block'], {}); k.roles['c2'] = (['pink_concrete_powder'], {}); k.roles['c3'] = (['magenta_concrete_powder'], {})
    y0 = 10
    blobs = [(0, 5, 24, 11, 5.5, 22), (0, 6, 42, 8, 4.6, 9), (0, 5.5, 6, 8, 4.5, 8), (-9, 6, 34, 6, 4, 8), (9, 6, 34, 6, 4, 8), (-10, 6, 18, 6.5, 4.2, 9), (10, 6, 18, 6.5, 4.2, 9), (-5, 3, 30, 6, 4, 8), (5, 3, 16, 6, 4, 8), (0, 7, 52, 4.5, 3.4, 5), (4, 8.5, 55, 2.6, 2.4, 2.8), (-5, 7, 48, 3.5, 3, 4), (6, 6.5, 47, 3.6, 3, 4), (-4, 7, 0, 3.6, 3, 4), (4, 6.5, -3, 3, 2.6, 4)]
    inn = lambda x, y, z: any(((x - a) / r) ** 2 + ((y - b) / s) ** 2 + ((z - c) / t) ** 2 <= 1 for a, b, c, r, s, t in blobs)
    for x in range(-17, 18):
        for z in range(-8, 60):
            for y in range(-2, 11):
                if inn(x, y, z) and not all(inn(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    n = min((((x - a) / r) ** 2 + ((y - b) / s) ** 2 + ((z - c) / t) ** 2, (y - b) / s) for a, b, c, r, s, t in blobs)[1]
                    g.set(x, y, z, '#c0' if n > .25 else '#c1' if n > -.35 else '#c2' if n > -.8 else '#c3')
    # the terrace: a skirt of lacquer and plaster with its guns, a rail round it
    def deck(x0, z0, x1, z1, guns=()):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1)
                for v in (0, 1, 2): g.set(x, y0 + v, z, ('#red' if (x in (x0, x1) and (z - z0) % 4 == 0) or (z in (z0, z1) and (x - x0) % 4 == 0) or v == 2 else '#wall') if e else '#floor' if v == 2 else AIR)
        for z in guns:
            for s, x in ((-1, x0), (1, x1)): port(k, M, x, y0 + 1, z, s)
    deck(-7, 4, 7, 44, range(6, 43, 4)); deck(-15, 20, 15, 28, (22, 26))
    for x0, z0, x1, z1 in ((-7, 4, 7, 44), (-15, 20, 15, 28)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1); inside = (-7 < x < 7 and 4 < z < 44) or (-15 < x < 15 and 20 < z < 28)
                if e and not inside: g.set(x, y0 + 3, z, 'acacia_fence')
    # the hall: its lower roof all round, the great one over it; galleries, their turrets; the walk astern
    y = y0 + 2
    storey(k, -6, 17, 6, 31, y, 5, '#red', '#wall', 'white_stained_glass_pane', 4, sill='#wall', doors='ns', head='#red'); k.sweep(-6, 17, 6, 31, y + 6, 3, rise=.5, curl=1., top=4, reach=4, role='tile', ridge='tridge')
    storey(k, -4, 19, 4, 29, y + 8, 5, '#red', '#wall', 'white_stained_glass_pane', 4, sill='#wall', head='#red'); t = k.sweep(-4, 19, 4, 29, y + 14, 5, rise=.6, curl=1., gable='z', reach=5, role='tile', ridge='tridge')
    for s in (-1, 1):
        x0, x1 = sorted((s * 8, s * 13)); HK.walk(k, x0, 22, x1, 26, y, h=4, rail_='ns', bay=3); HK.turret(k, s * 13, 24, y, 2, 4, four=False)
    HK.walk(k, -2, 6, 2, 15, y, h=4, rail_='ew', bay=3)
    HK.turret(k, 0, 8, y, 2, 4, four=False)
    for z, r, n in ((37, 1, 0),):                                                # the lantern before the hall, the poles of cloth
        g.set(0, y + 1, z, 'polished_andesite'); g.set(0, y + 2, z, 'andesite_wall'); g.set(0, y + 3, z, lan()); g.set(0, y + 4, z, slab('smooth_stone'))
    for i, c in enumerate(('green', 'yellow', 'red', 'white', 'purple')):
        for s in (-1, 1): HK.pole(k, s * 5, 33 + i * 2, y, c, 8) if i % 2 == 0 else None
    turret(k, M, 41, y, '#red', '#wall', GOLD, 2, 3)
    M['helm'] = [.5, y + 1, 34.5]; keel = lambda z: -1 if 8 < z < 44 else 3
    for z in (20, 25, 30): M['under'].append([.5, -1.5, z + .5]); [g.set(x, -1, z, GOLD) for x in (-1, 1)]
    for z in (16, 33, 36, 39): M['crew'] += [[-5.5, y + 1, z + .5], [6.5, y + 1, z + .5]]
    M['crew'] += [[-9.5, y + 1, 21.5], [10.5, y + 1, 21.5]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 華
def junk(g, x, z, y, wide, high, cloth, bat, lean=.18):
    """A battened sail on its mast, fore and aft, a little askew; its upper edge peaks aft."""
    for v in range(0, high):
        u0 = -round(wide * .30 + v * .05); u1 = round(wide * (.70 + .10 * math.sin(v / high * math.pi)) - max(0, v - high * .72) * 1.5)
        for u in range(u0, u1 + 1):
            if v > high * .82 and u < u0 + (v - high * .82) * 1.2: continue
            g.set(x + round(u * lean), y + v, z - u, bat if v % 4 == 0 or v == high - 1 else cloth[(v // 4) % len(cloth)])


def folk_kara(A):
    """楼船: a broad hull with a flat bow painted red over green, three storeys of galleries on it one above the other; two masts with battened sails; and wheels in their boxes at its sides, as the wheel ships of the
    Song had them."""
    k = A.H('skyship', 641); g = k.g; M = marks(); L = 50; k.roles['hullr'] = (['red_concrete', 'red_nether_bricks'], {}); k.roles['yel'] = (['bamboo_mosaic'], {}); GR_ = 'dark_prismarine'; RP = log('stripped_mangrove_log')
    h = Hull(k, L, 8, 9, 11, 3.0, .15, .92, (.42, .5), (4, 3), .06, planks='#hullr', wale=GR_, under='mangrove_planks', rail=GR_, rib=6).shell(); h.rails(0, L, 'mangrove_fence'); h.ports(range(9, 42, 4), 3, M, lid='mangrove')
    for z in range(4, 46):                                                       # a gilt line under the wale
        for s in (-1, 1):
            y = h.top(z) - 2; e = h.edge(z, y)
            if e > 0: g.set(s * e, y, z, 'yellow_glazed_terracotta' if False else 'bamboo_mosaic')
    d = h.top(24)
    T = [(-6, 12, 6, 32, 5), (-5, 14, 5, 30, 4), (-3, 17, 3, 27, 4)]; y = d
    for i, (x0, z0, x1, z1, q) in enumerate(T):
        storey(k, x0, z0, x1, z1, y, q, RP, '#red' if i else '#hullr', 'yellow_stained_glass_pane', 4, sill=GR_, doors='ns' if i == 0 else '', head=GR_)
        if i < 2:
            k.sweep(x0, z0, x1, z1, y + q + 1, 2, rise=.55, curl=1.4, top=2, reach=4, role='yel', ridge='yel'); y += q + 3
            x2, z2, x3, z3 = T[i + 1][:4]
            for x in range(x2 - 1, x3 + 2):
                for z in range(z2 - 1, z3 + 2):
                    if x in (x2 - 1, x3 + 1) or z in (z2 - 1, z3 + 1): g.set(x, y, z, GR_); g.set(x, y + 1, z, 'mangrove_fence')
        else: top = k.sweep(x0, z0, x1, z1, y + q + 1, 3, rise=.62, curl=1.5, gable='z', reach=5, role='yel', ridge='yel')
    for z in range(14, 31, 4):
        for s in (-1, 1): port(k, M, s * 6, d + 2, z, s)
    # masts and sails, the stern house, the drum on the foredeck
    for z, H_, w, n in ((40, 30, 15, 27), (6, 26, 13, 22)):
        b = h.top(z) + 1; [g.set(0, b + v, z, log('stripped_mangrove_log')) for v in range(0, H_)]; junk(g, 1, z, b + 5, w, n - 3, ('orange_wool', 'red_wool'), GR_); g.set(0, b + H_, z, GOLD); [g.set(0, b + H_ - 1 - q % 2, z - 1 - q, 'yellow_wool') for q in range(4)]
    b = h.top(2)
    storey(k, -5, 0, 5, 4, b, 3, RP, '#hullr', 'yellow_stained_glass_pane', 4, sill=GR_, doors='s', head=GR_); k.sweep(-5, 0, 5, 4, b + 4, 1, rise=.55, curl=1.3, reach=3, role='yel', ridge='yel')
    turret(k, M, 44, h.top(44) + 1, 'polished_andesite', GR_, GOLD, 2, 4)
    # the wheels: boxes of green over a wheel that turns, two to a side
    for s in (-1, 1):
        for zc in (12, 34):
            e = 9
            for a in range(-6, 7):
                for v in range(-1, 7):
                    r = math.hypot(a, v)
                    if 5.2 < r <= 6.4 and v >= -1: [g.set(s * (e + q), d - 5 + v, zc + a, GR_ if q in (0, 3) else '#hullr') for q in range(0, 4)]
                    elif r <= 5.2 and v >= 3: g.set(s * (e + 3), d - 5 + v, zc + a, 'mangrove_planks' if (a + v) % 2 else '#hullr') if r > 4 else None
            for q in range(-1, 4): g.set(s * (e + q), d - 5, zc, log('stripped_mangrove_log', 'x'))
            M['wheels'].append(dict(at=[s * (e + 1.5) + .5, d - 4.5, zc + .5], r=5., blades=8, axis='x', s=1))
    M['helm'] = [.5, b + 1, 7.5]; M['helm'][1] = h.top(7) + 1; bay(k, M, (18, 24, 30), lambda z: h.keel(z) - 1, z0=8, z1=44)
    crewed(M, h, (9, 11, 34, 36, 38), 6)
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 砂
def lateen(g, x, z, y, long, high, cloth, yard):
    """A three-cornered sail under its long yard: its tack low at the bow, its peak high astern; z: where the tack is."""
    for u in range(0, long + 1):
        t = u / long; hi = 1 + round(high * t ** .9); lo = 1 + round(2.5 * math.sin(t * math.pi) * .6 + 2 * t); full = 1 if .2 < t < .92 else 0
        for v in range(hi, 1 + round(high * min(1, (u + 1) / long) ** .9) + 1): g.set(x, y + v + 1, z - u, yard)
        for v in range(lo, hi + 1): g.set(x + (full if lo + 1 < v < hi - 1 else 0), y + v, z - u, cloth[((v + u) // 4) % len(cloth)])


def folk_sand(A):
    """A dhow: a long raked stem, a high stern with its windows, two three-cornered sails; over it a balloon in the shape of the dome of a mosque, cream and turquoise in strips, gilt at its point."""
    k = A.H('skyship', 651); g = k.g; k.roles['gold'] = ([GOLD], {}); M = marks(); L = 50; JP, JL = 'jungle_planks', 'stripped_jungle_log'; k.roles['teal'] = (['prismarine_bricks'], {}); k.roles['cream'] = (['smooth_sandstone'], {}); k.roles['quart'] = (['smooth_quartz'], {})
    h = Hull(k, L, 7, 9, 11, 1.9, .5, .84, (.9, .3), (5, 4), .05, planks=JP, wale='#quart', under='dark_oak_planks', rail='#teal', rib=5).shell(); h.rails(0, L, 'jungle_fence'); h.ports(range(9, 38, 4), 3, M, lid='jungle'); h.ports(range(13, 34, 5), 6, M)
    for z in range(3, 44):
        for s in (-1, 1):
            y = h.top(z) - 2; e = h.edge(z, y); g.set(s * e, y, z, 'lapis_block' if z % 4 else GOLD) if e > 0 else None
    # the stern: a room with arches, a dome of turquoise on it
    b = h.top(3); storey(k, -5, 0, 5, 9, b, 5, '#wall', '#wall', '#glass', 5, sill='#wall', doors='s', head='#teal')
    for x in range(-6, 7):
        for z in range(-1, 11): g.set(x, b + 6, z, '#teal' if abs(x) == 6 or z in (-1, 10) else '#wall')
    for x in range(-6, 7):
        for z in (-1, 10): g.set(x, b + 7, z, '#wall|wl') if x % 2 == 0 else None
    for z in range(-1, 11):
        for s in (-6, 6): g.set(s, b + 7, z, '#wall|wl') if z % 2 else None
    k.onion(0, 4, 3, b + 6, 7, 'teal', rib='gold', tip=GOLD)
    for s in (-1, 1):
        for z in (0, 9): [g.set(s * 5, b + 7 + v, z, '#wall') for v in range(3)]; g.set(s * 5, b + 10, z, GOLD)
    # the balloon like a dome: a drum, the swelling, the point
    cy, cz = 38, 21; prof = [(0, 5.0), (3, 7.2), (6, 9.6), (9, 11.2), (12, 12.), (15, 11.8), (18, 10.6), (21, 8.4), (24, 5.6), (27, 3.0), (30, 1.4), (33, .4)]
    def rad(v):
        for (a, p), (c, q) in zip(prof, prof[1:]):
            if a <= v <= c: return p + (q - p) * (v - a) / (c - a)
        return 0
    y0 = 25; f = gored(0, cz, 16, ('#cream', '#teal'), None)
    for v in range(0, 34):
        r = rad(v)
        for x in range(-13, 14):
            for z in range(cz - 13, cz + 14):
                q = math.hypot(x, z - cz)
                if q <= r + .3 and (q > r - .8 or q > rad(v + 1) + .3 or (v and q > rad(v - 1) + .3)): g.set(x, y0 + v, z, 'lapis_block' if v in (11, 12, 13) and v != 12 else GOLD if v == 12 or v < 1 else f(x, 0, z))
    for v in range(33, 37): g.set(0, y0 + v, cz, GOLD if v < 36 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    g.set(0, y0 - 1, cz, 'shroomlight')
    for a in range(-1, 2):
        for c in range(-1, 2): g.set(a, y0 - 3, cz + c, '#teal'); g.set(a, y0 - 2, cz + c, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]') if (a, c) == (0, 0) else None
    for s in (-1, 1):
        for z in (cz - 9, cz - 3, cz + 3, cz + 9): strut(g, (s * h.edge(z), h.top(z) + 2, z), (s * 4, y0, cz + (z - cz) // 3), 'chain[axis=y,waterlogged=false]')
    # the sails before and behind
    z = 42; t = h.top(z) + 1; [g.set(0, t + v, z, log(JL)) for v in range(0, 21)]; g.set(0, t + 21, z, GOLD); lateen(g, 1, L + 2, t + 1, 17, 19, ('white_wool', 'orange_wool'), log(JL, 'z'))
    for i in range(1, 10): g.set(0, h.top(L) + 1 + i // 2, L + i - 1, log(JL, 'z'))
    turret(k, M, 34, h.top(34) + 1, 'cut_sandstone', '#teal', GOLD, 2, 4)
    for s in (-1, 1): pod(k, M, s, 11, 12, 10, 4., body='#teal', cone=GOLD, arm=JP); pod(k, M, s, 33, 12, 9, 4., body='#teal', cone=GOLD, arm=JP)
    M['helm'] = [.5, h.top(12) + 1, 12.5]; bay(k, M, (18, 23, 28), lambda z: h.keel(z) - 1, z0=8, z1=40)
    crewed(M, h, (13, 16, 20, 28, 31), 5)
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 赤土
def folk_terra(A):
    """A boat of reeds, two great bundles bound with rope and turned up at both ends; on it a house of clay with its beams standing out of the walls, and a tower; three balloons of woven cloth in zigzags bear it."""
    k = A.H('skyship', 661); g = k.g; M = marks(); HAY = 'hay_block[axis=z]'; BIND = 'acacia_planks'; L = 50; top = 9
    rise = lambda z: round(9 * max(0, (11 - z) / 11) ** 1.7 + 10 * max(0, (z - L + 12) / 12) ** 1.7); fat = lambda z: 4.2 * min(1, .42 + .58 * math.sin(min(1, z / 12, (L - z) / 12) * math.pi / 2))
    for z in range(0, L + 1):
        r, y = fat(z), 5 + rise(z); off = 4.6 * min(1, .1 + .9 * min(z, L - z) / 11)
        for s in (-1, 1):
            for x in range(-11, 12):
                for v in range(-5, 6):
                    if math.hypot(x - s * off, v) <= r + .2 and (math.hypot(x - s * off, v) > r - 1.1 or z in (0, L)): g.set(x, y + v, z, BIND if z % 6 in (0,) else HAY)
    for z in range(6, L - 6):                                                    # the deck over the two
        for x in range(-7, 8):
            for v in range(1, 5): g.set(x, top + v, z, AIR) if v > 0 and rise(z) == 0 else None
            g.set(x, top, z, '#floor' if abs(x) < 7 else 'acacia_log[axis=z]') if rise(z) <= 1 else None
        for s in (-1, 1): g.set(s * 7, top + 1, z, 'acacia_fence') if rise(z) <= 1 else None
    # the house of clay: two storeys and a tower, beams out of the walls, pinnacles on the parapet
    def clay(x0, z0, x1, z1, y, h, role='#wall', win=True, parapet=True):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1); cor = x in (x0, x1) and z in (z0, z1)
                for v in range(1, h + 1): g.set(x, y + v, z, (role if not (win and v == h - 2 and not cor and (x + z) % 3 == 0) else '#glass') if e else AIR)
                g.set(x, y + h + 1, z, role); (g.set(x, y + h + 2, z, role if (x + z) % 2 == 0 or cor else '#trim') if parapet and e else None); (g.set(x, y + h + 3, z, '#trim') if parapet and (cor or (e and (x + z) % 4 == 0)) else None)
        for v in range(2, h, 3):
            for x in range(x0 + 1, x1, 2): g.put(x, y + v, z0 - 1, log('stripped_acacia_log', 'z')); g.put(x, y + v, z1 + 1, log('stripped_acacia_log', 'z'))
            for z in range(z0 + 1, z1, 2): g.put(x0 - 1, y + v, z, log('stripped_acacia_log', 'x')); g.put(x1 + 1, y + v, z, log('stripped_acacia_log', 'x'))
    clay(-5, 14, 5, 34, top, 6); clay(-3, 19, 3, 27, top + 7, 5, '#pale')
    for z in (14, 34):
        for v in (1, 2, 3): g.set(0, top + v, z, AIR)
        [g.set(x, top + 5, z, 'orange_glazed_terracotta[facing=north]') for x in (-2, 0, 2)]
    for z in range(16, 34, 4):
        for s in (-1, 1): port(k, M, s * 5, top + 2, z, s, 'acacia')
    for z in range(10, 42, 4):                                                   # and through the bundles' tops, under the deck
        for s in (-1, 1): port(k, M, s * 9, 6, z, s, 'acacia', 'polished_blackstone')
    # the balloons, each its own pattern
    zig = lambda cz, cs: (lambda x, y, z: cs[int((y + abs(((math.atan2(z - cz, x) / math.tau * 48) % 6) - 3))) // 3 % len(cs)])
    for cz, cy, r, cs in ((24, 40, 9.6, ('orange_concrete', 'white_concrete', 'red_terracotta', 'yellow_terracotta')), (6, 37, 7.2, ('yellow_terracotta', 'red_terracotta', 'white_concrete')), (43, 37, 7.2, ('red_terracotta', 'orange_concrete', 'white_concrete'))):
        ball(g, 0, cy, cz, r, r * 1.08, r, zig(cz, cs)); b = math.floor(cy - r * 1.08)
        for q in range(1, 4):
            for a in range(-2, 3):
                for c in range(-2, 3):
                    if max(abs(a), abs(c)) == 2 - (q == 3) and abs(a) + abs(c) < 4: g.set(a, b - q + 1, cz + c, 'brown_terracotta')
        g.set(0, b - 4, cz, 'shroomlight'); base = top + 1 if cz != 24 else top + 16
        for s in (-1, 1):
            for c in (-3, 3): strut(g, (s * (6 if cz != 24 else 3), base, max(8, min(L - 8, cz + (0 if cz != 24 else c)))), (s * 3, b + 1, cz + c), 'chain[axis=y,waterlogged=false]')
    for s in (-1, 1): pod(k, M, s, 12, 12, 11, 4., body='#wall', cone='#trim', arm='acacia_planks'); pod(k, M, s, 36, 12, 11, 4., body='#wall', cone='#trim', arm='acacia_planks')
    turret(k, M, 38, top, '#base', '#wall', '#trim', 2, 4)
    M['helm'] = [.5, top + 1, 36.5]; M['helm'] = [.5, top + 1, 12.5]
    for z in (18, 24, 30): M['under'].append([.5, .5, z + .5]); [g.set(x, 2, z, 'acacia_planks') for x in (-1, 0, 1)]
    for z in range(10, 44, 8): g.set(0, 1, z, lan('lantern', True)); g.set(0, 2, z, 'acacia_planks')
    for z in (10, 12, 36, 39, 41): M['crew'] += [[-5.5, top + 1, z + .5], [6.5, top + 1, z + .5]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 北
def tube(g, x, y, z0, z1, r, f, nose=5):
    """A long tank with drawn in ends."""
    for z in range(z0, z1 + 1):
        e = min(z - z0, z1 - z); q = r * (1 if e >= nose else math.sqrt(max(.02, 1 - ((nose - e) / (nose + .4)) ** 2)))
        for a in range(-math.ceil(r), math.ceil(r) + 1):
            for b in range(-math.ceil(r), math.ceil(r) + 1):
                d = math.hypot(a, b)
                if d <= q + .25 and (d > q - .85 or e < nose): g.set(x + a, y + b, z, f(a, b, z))


def folk_snow(A):
    """An ironclad under steam: a ram bow, a belt of plates, two turrets, two red funnels; amidships a white house with green and gilded onions; at its sides two long tanks of gas on arms of steel."""
    k = A.H('skyship', 671); g = k.g; k.roles['gold'] = ([GOLD], {}); M = marks(); L = 54; k.roles['iron'] = (['light_gray_concrete'], {}); k.roles['belt'] = (['polished_andesite'], {}); k.roles['green'] = (['waxed_oxidized_cut_copper'], {})
    h = Hull(k, L, 8, 8, 10, 3.0, .32, .8, (.1, .3), (1, 2), .05, planks='#iron', wale='#blue', under='#red', rail='#blue', rib=0).shell(); h.rails(0, L, 'iron_bars'); h.ports(range(10, 45, 4), 3, M)
    for z in range(5, 49, 1):
        for s in (-1, 1):
            y = h.top(z) - 5; e = h.edge(z, y); g.set(s * e, y, z, '#belt') if e > 0 else None
    for i in range(0, 7):                                                       # the ram
        for x in range(-1, 2): g.set(x, 5 - (i > 3), L - 3 + i, 'iron_block') if abs(x) < 2 - i // 4 else None
    d = h.top(24)
    storey(k, -5, 15, 5, 34, d, 5, '#white', '#sky', '#glass', 4, sill='#blue', doors='ns', head='#white')
    for x in range(-6, 7):
        for z in range(14, 36): g.set(x, d + 6, z, '#white' if abs(x) == 6 or z in (14, 35) else '#floor'); (g.set(x, d + 7, z, 'iron_bars') if abs(x) == 6 or z in (14, 35) else None)
    storey(k, -3, 18, 3, 26, d + 6, 4, '#white', '#sky', '#glass', 3, sill='#blue', doors='s', head='#white')
    for x in range(-4, 5):
        for z in range(17, 28): g.set(x, d + 11, z, '#white')
    k.tower(0, 22, 2, d + 11, d + 15, role='white', trim='blue', shape='oct', foot=2, footh=1, head=0, win=0, roof=None, crown=False) if False else [g.set(a, d + 12 + v, 22 + b, '#white' if v != 1 else '#glass') for a in range(-2, 3) for b in range(-2, 3) for v in range(4) if max(abs(a), abs(b)) == 2 and abs(a) + abs(b) < 4]
    k.onion(0, 22, 3, d + 15, 8, 'green', rib='gold', tip=GOLD)
    for s in (-1, 1):
        for z in (15, 34): [g.set(s * 4 + a, d + 7 + v, z + b + (1 if z == 15 else -1), '#white') for v in range(3) for a in (-1, 0, 1) for b in (-1, 0, 1)]; k.onion(s * 4, z + (1 if z == 15 else -1), 2, d + 10, 5, 'gold' if z == 34 else 'blue', tip=GOLD)
    for z in (29, 31):                                                           # the funnels
        pass
    for x, z in ((0, 30), (0, 11)):
        for v in range(1, 15):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    r = math.hypot(a, b)
                    if 1.2 < r <= 2.3: g.set(x + a, (d + 6 if z == 30 else d) + v, z + b, 'black_concrete' if v > 12 else '#white' if v in (9, 10) else '#red')
        M.setdefault('smoke', []).append([x + .5, (d + 6 if z == 30 else d) + 16., z + .5])
    turret(k, M, 41, d + 1, '#belt', '#iron', '#blue', 3, 6); turret(k, M, 5, d + 1, '#belt', '#iron', '#blue', 3, 5, way=-1)
    # the tanks
    for s in (-1, 1):
        X = s * 13; Y = d + 7; tube(g, X, Y, 6, 48, 3.4, lambda a, b, z: '#blue' if z % 14 in (6, 7) else GOLD if z in (6, 48) else '#red' if z < 11 or z > 43 else '#white', 7)
        for z in (14, 26, 38):
            strut(g, (s * 8, d, z), (s * 11, Y - 2, z), 'iron_block'); strut(g, (s * 6, d + 6, z), (s * 10, Y, z), '#belt')
        M['wheels'].append(dict(at=[X + .5, Y + .5, 4.2], r=5.2, blades=4, axis='z', s=s)); g.set(X, Y, 5, 'iron_block')
        for q in range(0, 6): g.set(X, Y + 3 + q, 7 + (5 - q) // 2, '#blue') if q < 5 else None
    M['helm'] = [.5, d + 7, 28.5]; bay(k, M, (18, 24, 30), lambda z: h.keel(z) - 1, z0=8, z1=46)
    crewed(M, h, (13, 36, 38, 9), 6); M['crew'] += [[-4.5, d + 7, 31.5], [5.5, d + 7, 31.5]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 密林
def parasol(g, x, y, z, n=3, col=('white_concrete', 'yellow_concrete'), r=2):
    """A tiered parasol of state."""
    for v in range(0, 3 + 2 * n): g.set(x, y + v, z, 'bamboo_fence')
    for i in range(n):
        q = r - i * .5; yy = y + 3 + i * 2
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if math.hypot(a, b) <= q + .3: g.set(x + a, yy, z + b, GOLD if math.hypot(a, b) > q - .6 and q >= 1.5 else col[i % len(col)])
    g.set(x, y + 3 + 2 * n - 1, z, GOLD); g.set(x, y + 3 + 2 * n, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def folk_jungle(A):
    """The royal barge: long and narrow, both ends drawn up high, gilt on red; a hall under three steep roofs and a spire; oars in rows; floats at arm's length to each side with screws that lift."""
    k = A.H('skyship', 681); g = k.g; M = marks(); L = 60; k.roles['lac'] = (['mangrove_planks'], {}); k.roles['teal'] = (['dark_prismarine'], {}); k.roles['leafr'] = (['acacia_planks'], {})
    h = Hull(k, L, 6, 6, 9, 2.2, .36, .5, (.9, .9), (11, 13), .0, planks='#lac', wale=GOLD, under='#teal', rail=GOLD, rib=0)
    h.top = lambda z, H_=h: H_.deck + round(11 * max(0, (.16 - z / L) / .16) ** 1.5) + round(13 * max(0, (z / L - .82) / .18) ** 1.5); h.keel = lambda z, H_=h: H_.deck - 6 + 13 * max(0, (z / L - .74) / .26) ** 1.7 + 11 * max(0, (.24 - z / L) / .24) ** 1.7; h.shell()
    for z in range(12, 49):
        for s in (-1, 1): e = h.edge(z); g.set(s * e, h.top(z) + 1, z, '#teal' if z % 4 else GOLD)
    for a, b in ((L - 3, 1), (2, -1)):                                          # the ends run out in a slender curve
        z = a; y = max(q for (x, q, w) in g.c if w == z and x == 0)
        for i in range(0, 10): g.set(0, y + i, z + b * round(3.4 * math.sin(i / 9 * math.pi * .55)), GOLD if i % 3 else '#lac'); (g.set(0, y + i + 1, z + b * round(3.4 * math.sin(i / 9 * math.pi * .55)), GOLD) if i < 9 else None)
    d = h.top(30)
    # the hall: pillars, three roofs one out of the other, the spire over the middle
    storey(k, -4, 20, 4, 40, d, 5, GOLD, '#lac', '#glass', 4, sill='#teal', doors='ns', head=GOLD)
    for i, (x, z0, z1, y) in enumerate(((6, 18, 42, d + 6), (5, 21, 39, d + 8), (4, 24, 36, d + 10))):
        for z in range(z0, z1 + 1):
            for a in range(-x, x + 1):
                v = round((x - abs(a)) * 1.35); edge = z in (z0, z1)
                for q in range(max(0, v - 1), v + 1): g.set(a, y + q, z, GOLD if edge or a == 0 or abs(a) == x else '#teal' if abs(a) == x - 1 else '#leafr')
                if edge and v > 1: [g.put(a, y + q, z + (1 if z == z0 else -1), '#lac' if q % 3 else GOLD) for q in range(0, v)]
        g.set(0, y + round(x * 1.35) + 1, z0, GOLD); g.set(0, y + round(x * 1.35) + 1, z1, GOLD); g.set(0, y + round(x * 1.35) + 2, z0 - 1, GOLD); g.set(0, y + round(x * 1.35) + 2, z1 + 1, GOLD)
    y = d + 14
    for i, r in enumerate((3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0)):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if abs(a) + abs(b) <= r * 1.5 + .1: g.set(a, y + i, 30 + b, GOLD if i % 2 == 0 else '#lac' if i < 8 else GOLD)
    g.set(0, y + 11, 30, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for z in (15, 45): parasol(g, 0, h.top(z) + 1, z, 4, r=3)
    # oars, guns
    for z in range(13, 49, 2):
        for s in (-1, 1):
            e = h.edge(z)
            for q in range(1, 6): g.set(s * (e + q), d - 1 - q * 2 // 3, z, 'bamboo_block[axis=x]' if q < 5 else GOLD)
    h.ports(range(14, 48, 4), 1, M)
    # floats with their arms, the lifting screws
    for s in (-1, 1):
        X = s * 14; tube(g, X, d - 3, 10, 50, 2.2, lambda a, b, z: GOLD if z % 10 == 0 or z in (10, 50) else '#teal' if b > 0 else '#lac', 5)
        for z in (16, 30, 44):
            for q in range(0, 10): g.set(s * (5 + q), d + round(2.6 * math.sin(q / 9 * math.pi)), z, '#lac' if q % 3 else GOLD)
        for z in (13, 47): [g.set(X, d - 1 + v, z, GOLD if v == 3 else '#lac') for v in range(4)]; M['wheels'].append(dict(at=[X + .5, d + 3.2, z + .5], r=5., blades=4, axis='y', s=s if z < 30 else -s))
        for z in range(18, 44, 5): port(k, M, X + s * 2, d - 3, z, s)
    turret(k, M, 46, d + 1, '#teal', '#lac', GOLD, 2, 3) if False else None
    for s in (-1, 1): [g.set(s * 2, d + 1 + v, 43, '#teal' if v < 1 else GOLD) for v in range(2)]; [g.set(s * 2, d + 2 + q // 2, 43 + q, WL % ('none', 'low', 'low', 'false', 'none')) for q in range(1, 4)]; M['up'].append([s * 2 + .5, d + 4., 47.5])
    M['helm'] = [.5, d + 1, 17.5]; bay(k, M, (24, 30, 36), lambda z: h.keel(z) - 1, z0=14, z1=50)
    crewed(M, h, (14, 16, 18, 42, 46), 3)
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 闇
def shard(g, x, y, z, r, n, lean, f):
    """A crystal hanging down (n < 0) or standing up, drawn to a point."""
    for i in range(abs(n) + 1):
        q = r * (1 if i < abs(n) * .3 else 1 - (i - abs(n) * .3) / (abs(n) * .7)); cx, cz = x + lean[0] * i, z + lean[1] * i; c = math.ceil(r)
        for a in range(-c, c + 1):
            for b in range(-c, c + 1):
                if abs(a) + abs(b) <= q * 1.3 + .2 and max(abs(a), abs(b)) <= q + .2: g.set(round(cx) + a, y + (i if n > 0 else -i), round(cz) + b, f(i, a, b))


def needle(g, x, y, z, r, n, tile, rib=None, tip='amethyst_block'):
    """A steep spire drawn to one block."""
    for i in range(n + 1):
        q = r * (1 - i / n) ** .92; c = math.ceil(r)
        for a in range(-c, c + 1):
            for b in range(-c, c + 1):
                if max(abs(a), abs(b)) <= q + .3 and abs(a) + abs(b) <= q * 1.42 + .45: g.set(x + a, y + i, z + b, rib if rib and (a == 0 or b == 0) and i % 4 == 1 and q > 1 else tile)
    g.set(x, y + n + 1, z, tip); g.set(x, y + n + 2, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def dark(A):
    """A cathedral that flies: nave and aisles of dark stone on a sharp hull, buttresses thrown out to the gun galleries, two spires over a rose at the bow, a needle over the crossing, an apse astern; violet crystals
    under the keel hold it."""
    k = A.H('skyship', 691); g = k.g; M = marks(); L = 54; DB, PB = 'deepslate_bricks', 'polished_blackstone_bricks'; k.roles['tile'] = (['deepslate_tiles'], {})
    h = Hull(k, L, 8, 9, 12, 2.0, .42, .7, (.75, .55), (1, 1), .0, planks='#stonew', wale=PB, under='deepslate_tiles', rail=PB, rib=6).shell(); h.ports(range(10, 43, 4), 3, M)
    for z in range(4, 48):
        e = h.edge(z)
        for s in (-1, 1): g.set(s * e, h.top(z) + 1, z, '#wall' if z % 3 else '#trim'); (g.set(s * e, h.top(z) + 2, z, '#trim') if z % 3 == 0 else None)
    d = 12; H_ = 10
    def lancet(x, z, y0, y1, ax):                                               # a pointed window, its tracery
        for v in range(y0, y1 + 1):
            for q in (-1, 0, 1):
                if v == y1 and q: continue
                X, Z = (x, z + q) if ax == 'z' else (x + q, z); g.set(X, v, Z, 'purple_stained_glass' if q else 'purple_stained_glass' if v < y1 else 'magenta_stained_glass')
    for z in range(9, 42):                                                       # the nave
        for s in (-1, 1):
            for v in range(1, H_ + 1): g.set(s * 4, d + v, z, '#trim' if (z - 9) % 6 == 0 or v in (1, H_) else '#wall')
        for x in range(-3, 4): g.set(x, d, z, '#floor'); [g.set(x, d + v, z, AIR) for v in range(1, H_)]
        for x in range(-5, 6):                                                   # its steep roof
            v = H_ + 1 + round((5 - abs(x)) * 1.7)
            for q in range(max(H_ + 1, v - 2), v + 1): g.set(x, d + q, z, 'amethyst_block' if x == 0 and z % 3 == 0 else PB if x == 0 or (z - 9) % 6 == 0 else '#tile')
        if z % 2 == 0: g.set(0, d + H_ + 11, z, 'iron_bars')
    for z in range(12, 42, 6):
        for s in (-1, 1): lancet(s * 4, z, d + 4, d + 8, 'z')
    for z in range(9, 42, 6):                                                    # buttresses: a pier on the rail, a half arch to the wall, a pinnacle
        for s in (-1, 1):
            for v in range(1, 9): g.set(s * 8, d + v, z, PB)
            g.set(s * 8, d + 9, z, '#trim'); g.set(s * 8, d + 10, z, '#wall|wl'); g.set(s * 8, d + 11, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
            for q, v in ((7, 8), (6, 9), (5, 9)): g.set(s * q, d + v, z, PB)
            if z < 41: port(k, M, s * 8, d + 2, z + 3, s) if False else None
    for z in range(9, 42):                                                       # the aisle wall between the piers, with its guns
        for s in (-1, 1):
            if (z - 9) % 6: [g.set(s * 8, d + v, z, '#wall' if v < 4 else '#trim') for v in range(1, 5)]
            for x in (5, 6, 7): g.set(s * x, d, z, '#floor'); g.set(s * x, d + 5, z, '#tile')
    for z in range(12, 42, 6):
        for s in (-1, 1): port(k, M, s * 8, d + 2, z, s, 'dark_oak')
    # the front at the bow: two towers, the rose, the door
    for s in (-1, 1):
        for a in range(-2, 3):
            for b in range(-2, 3):
                for v in range(1, 19):
                    e = max(abs(a), abs(b)) == 2
                    g.set(s * 5 + a, d + v, 43 + b, ('#trim' if abs(a) == abs(b) == 2 or v in (6, 12, 18) else 'purple_stained_glass' if (a == 0 or b == 0) and v % 6 in (2, 3, 4) and v > 6 else '#wall') if e else AIR)
        needle(g, s * 5, d + 19, 43, 3, 16, '#tile', 'purple_stained_glass')
        for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)): g.set(s * 5 + a, d + 19, 43 + b, '#trim'); g.set(s * 5 + a, d + 20, 43 + b, '#wall|wl')
    for x in range(-2, 3):
        for v in range(1, 16):
            r = math.hypot(x, v - 10); g.set(x, d + v, 44, AIR if abs(x) < 2 and v < 4 else '#trim' if v in (5, 15) else ('amethyst_block' if r < .5 else 'magenta_stained_glass' if r < 1.6 else 'purple_stained_glass') if r <= 2.4 else '#wall')
    # the apse, the needle over the crossing
    for z in range(4, 10):
        r = round(4 * math.sqrt(max(0, 1 - ((9 - z) / 5.5) ** 2)))
        for x in range(-r, r + 1):
            for v in range(1, H_ + 1):
                e = abs(x) == r or z == 4; g.set(x, d + v, z, ('purple_stained_glass' if 3 < v < 8 and x % 2 == 0 else '#wall') if e else AIR)
            for q in range(0, 6 - abs(x)): g.set(x, d + H_ + 1 + q - (9 - z), z, '#tile') if q - (9 - z) >= 0 else None
    needle(g, 0, d + H_ + 7, 24, 2.6, 18, '#tile', 'purple_stained_glass')
    # crystals under the keel, and in the hull's shoulders
    CR = lambda i, a, b: 'amethyst_block' if (a + b + i) % 4 else 'purple_stained_glass' if a or b else 'shroomlight'
    for z, r, n in ((14, 2, -8), (20, 2.4, -10), (27, 3, -14), (34, 2.4, -10), (40, 2, -7)): shard(g, 0, math.floor(h.keel(z)) - 0, z, r, n, (0, .05 * (27 - z) / 6), CR)
    for s in (-1, 1):
        for z in (18, 32): shard(g, s * 5, 5, z, 1.6, -7, (s * .5, 0), CR)
        pod(k, M, s, 10, 13, 9, 4.2, body='#stonew', cone='amethyst_block', arm=PB); pod(k, M, s, 36, 13, 9, 4.2, body='#stonew', cone='amethyst_block', arm=PB)
    turret(k, M, 49, d + 1, PB, '#stonew', 'amethyst_block', 2, 3); M['up'] = M['up'][-2:]
    for s in (-1, 1): [g.set(s * 6, d + 6 + v, 27, '#trim') for v in range(1)]; [g.set(s * 6, d + 7 + q // 2, 27 + q, WL % ('none', 'low', 'low', 'false', 'none')) for q in range(0, 4)]; M['up'].append([s * 6 + .5, d + 9., 31.5])
    M['helm'] = [.5, d + 1, 46.5]; M['under'] += [[s * 3 + .5, 3., z + .5] for s, z in ((-1, 24), (1, 24), (-1, 30), (1, 30))]
    for z in (12, 20, 28, 36): M['crew'] += [[-5.5, d + 6, z + .5], [6.5, d + 6, z + .5]]
    M['crew'] += [[-1.5, d + 1, 47.5], [2.5, d + 1, 47.5]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 灰
def dark_ash(A):
    """A dreadnought of black plates: a long wedge of a bow, turrets that fire over one another, an armoured tower in steps set well aft, four funnels behind it; under the bow two guns longer than the bow itself; lights
    in the deck show which way it points; furnaces glow in its seams, under its belly and in the four nozzles astern."""
    k = A.H('skyship', 701); g = k.g; M = marks(); L = 58; PB, BL = 'polished_blackstone_bricks', 'polished_blackstone'; k.roles['glow'] = (['shroomlight'], {}); k.roles['rust'] = (['red_nether_bricks'], {}); k.roles['steel'] = (['polished_deepslate'], {})
    h = Hull(k, L, 9, 9, 11, 3.6, .55, .95, (.5, .15), (1, 1), .0, planks='#steel', wale='#rust', under=PB, rail='#rust', rib=0); h.half = lambda z: 9 * (.95 if z < 32 else max(0., 1 - ((z - 32) / 26.) ** 1.35) * .95 + .04 * (z < 57)); h.shell()
    for z in range(0, L):
        e = h.edge(z); y = h.top(z)
        for s in (-1, 1):
            if e > 0 and z % 2 == 0: g.set(s * e, y + 1, z, PB)
            for dn, gap in ((6, 5),):
                q = h.edge(z, y - dn)
                if q > 1 and z % gap in (1, 2, 3) and 5 < z < 48: g.set(s * q, y - dn, z, '#glow' if z % gap == 2 else 'magma_block')
            for v in range(1, 4):                                                 # plates laid over the side, in steps
                q = h.edge(z, y - v); (g.set(s * (q + 1), y - v, z, PB if z % 8 else '#rust') if 12 <= z <= 40 and q > 5 else None)
    for z in range(14, 40, 4):
        for s in (-1, 1): e = h.edge(z, h.top(z) - 2) + 1; port(k, M, s * e, h.top(z) - 2, z, s)
    for z in range(16, 38, 5):
        for s in (-1, 1): e = h.edge(z, h.top(z) - 4); port(k, M, s * e, h.top(z) - 4, z, s)
    d = h.top(24)
    # the tower: steps of armour, slits that glow, a mast with its yards
    for i, (x, z0, z1, v0, v1) in enumerate(((6, 14, 30, 1, 4), (5, 16, 28, 5, 8), (4, 18, 26, 9, 12), (3, 19, 25, 13, 16), (4, 18, 26, 17, 18))):
        for a in range(-x, x + 1):
            for z in range(z0, z1 + 1):
                cut = abs(a) == x and z in (z0, z1)
                if cut: continue
                for v in range(v0, v1 + 1):
                    e = abs(a) == x or z in (z0, z1) or (abs(a) == x - 1 and z in (z0 + 1, z1 - 1) and False); g.set(a, d + v, z, ('orange_stained_glass' if v == v0 + 2 and (a if z in (z0, z1) else z) % 3 and i in (0, 1, 2, 3) else '#rust' if v == v1 else PB) if e else AIR if v < v1 else BL)
                g.set(a, d + v1, z, '#rust' if abs(a) == x or z in (z0, z1) else BL)
    for v in range(19, 30): g.set(0, d + v, 21, 'polished_blackstone_wall') if v < 28 else g.set(0, d + v, 21, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for v, w in ((22, 4), (25, 2)): [g.set(a, d + v, 21, 'polished_blackstone_wall') for a in range(-w, w + 1)]
    for s in (-1, 1): g.set(s * 4, d + 21, 21, lan('lantern', True))
    # the funnels, two and two
    for x in (-3, 3):
        for z in (6, 10):
            for v in range(1, 15):
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        if a or b: g.set(x + a, d + v, z + b, 'black_concrete' if v > 12 else '#rust' if v in (5, 10) else '#steel')
            g.set(x, d + 13, z, 'magma_block'); M.setdefault('smoke', []).append([x + .5, d + 15.5, z + .5])
    turret(k, M, 45, d + 1, BL, '#steel', '#rust', 3, 6, hi=0); turret(k, M, 38, d + 1, BL, '#steel', '#rust', 3, 6, hi=3)
    # the two great guns under the bow: a housing beneath the keel, barrels that reach out before the ship
    for x in (-3, 3):
        for z in range(26, 44):
            for a in (-1, 0, 1):
                for b in (-1, 0, 1): g.set(x + a, b - 1, z, '#rust' if z in (26, 34, 43) else PB if a or b else '#steel')
        for z in range(44, 76):
            g.set(x, -1, z, '#rust' if z % 8 == 4 else 'polished_deepslate')
            if z % 8 == 4 or z < 48 or z > 72: [g.set(x + a, -1 + b, z, '#steel') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        g.set(x, -1, 75, 'magma_block'); M.setdefault('main', []).append([x + .5, -.5, 77.])
        for z in (30, 40): [g.set(x, y, z, PB) for y in range(1, 6)]
    for z in range(33, 56, 3):                                                   # lights in the deck
        e = max(0, h.edge(z) - 2)
        for s in (-1, 1): g.set(s * e, h.top(z), z, 'pearlescent_froglight[axis=y]') if e > 1 else None
    # stub wings with their engines; the nozzles astern and below
    for s in (-1, 1):
        for z in range(14, 34):
            w = 5 - abs(z - 24) // 4
            for q in range(0, w + 1): g.set(s * (10 + q), d - 5, z, PB if q < w else '#rust'); (g.set(s * (10 + q), d - 6, z, '#steel') if q < w - 1 else None)
        pod(k, M, s, 20, 15, d - 5, 4., body='#steel', cone='#rust', arm=PB) if False else None
        for z in (18, 28):
            for a in range(-1, 2):
                for b in range(-1, 2): g.set(s * 13 + a, d - 7, z + b, '#steel' if a or b else '#glow'); g.set(s * 13 + a, d - 8, z + b, PB if a or b else 'magma_block')
    for x in (-4, 4):
        for y in (d - 3, d - 7):
            for a in range(-2, 3):
                for b in range(-1 if y < d - 5 else -2, 3 if y < d - 5 else 2):
                    if math.hypot(a, b) <= 2.3:
                        for z in range(-3, 1): g.set(x + a, y + b, z, ('#rust' if z == -3 else '#steel') if math.hypot(a, b) > 1.3 else ('#glow' if z > -2 else AIR))
            M['wheels'] += []
    M['jets'] = [[x + .5, y + .5, -3.5] for x in (-4, 4) for y in (d - 3, d - 7)]
    for z in (18, 24, 30): M['under'].append([.5, h.keel(z) - 2., z + .5])
    for z in range(10, 44, 6): [g.set(x, math.floor(h.keel(z)), z + q, '#glow' if q == 1 else 'magma_block') for x in (-2, 2) for q in range(3)]
    M['helm'] = [.5, d + 19, 25.5]
    crewed(M, h, (12, 32, 34, 41, 47), 5)
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 氷
def dark_ice(A):
    """A schooner cut out of ice: a narrow hull, a long bow, three masts of white with sails of glass; ice has grown under it and at its bow, and stands out from its sides like the vanes of a frost flower."""
    k = A.H('skyship', 711); g = k.g; M = marks(); L = 58; k.roles['ice'] = (['packed_ice'], {}); k.roles['deep'] = (['blue_ice'], {}); k.roles['whit'] = (['smooth_quartz'], {}); LB, WH = 'light_blue_stained_glass', 'white_stained_glass'
    h = Hull(k, L, 6, 9, 11, 1.8, .52, .72, (.85, .5), (3, 4), .0, planks='#wall', wale='#whit', under='#deep', rail='#whit', rib=6).shell(); h.rails(0, L, LB + '_pane'); h.ports(range(9, 40, 3), 3, M)
    b = h.top(4)                                                                 # the stern: a house of ice with tall windows, spires at its corners
    storey(k, -5, 1, 5, 11, b, 5, '#whit', '#ice', LB, 5, sill='#whit', doors='s', head='#whit')
    for i in range(0, 6):
        for x in range(-6 + i, 7 - i):
            for z in range(0 + i, 13 - i):
                if x in (-6 + i, 6 - i) or z in (i, 12 - i) or i == 5: g.set(x, b + 6 + i, z, '#deep' if i else '#whit')
    needle(g, 0, b + 11, 6, 2.2, 13, '#deep', None, 'packed_ice')
    CI = lambda i, a, c: LB if a or c else '#deep' if i % 3 else 'sea_lantern'
    for s in (-1, 1):
        for z in (1, 11): shard(g, s * 5, b + 6, z, 1., 7, (s * .1, 0), lambda i, a, c: '#ice')
    # masts, sails of glass: each a three-cornered sheet with white seams, before the mast a smaller
    for z, H_, w in ((18, 27, 12), (30, 31, 13), (42, 27, 13)):
        t = h.top(z) + 1
        for v in range(0, H_): g.set(0, t + v, z, '#whit')
        g.set(0, t + H_, z, '#deep'); g.set(0, t + H_ + 1, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        for v in range(3, H_ - 1):
            u = (v - 3) / (H_ - 4); n = round(w * .92 * (1 - u) ** .8)
            for q in range(1, n + 1):
                x = 1 if 1 < q < n and 5 < v < H_ - 6 else 0; seam = q == n or v == 3 or (v - 3 + q) % 6 == 0
                if z - q > 12 - 2 or z != 18: g.set(x, t + v, z - q, WH if seam else LB)
            if z == 42 and v < H_ - 8:
                for q in range(1, round((1 - (v - 3) / (H_ - 12)) * 11) + 1): g.set(0, t + v + 2, z + q, WH if (v + q) % 6 == 0 or v == 3 else LB) if z + q < L + 8 else None
    # the ice under the keel and at the bow; the vanes
    for z, r, n in ((12, 1.6, -7), (20, 2.2, -10), (28, 2.6, -13), (36, 2.2, -10), (43, 1.6, -7)): shard(g, 0, math.floor(h.keel(z)), z, r, n, (0, -.12), CI)
    for i in range(0, 12):
        r = 1.8 * (1 - i / 12)
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                if abs(a) + abs(c) <= r: g.set(a, h.top(L) - 1 + i // 3 + c, L - 1 + i, '#ice' if a or c else '#deep')
    for s in (-1, 1):
        for i, (z, l) in enumerate(((14, 8), (21, 11), (28, 13), (35, 10))):
            for q in range(0, l + 1):
                w = max(0, round(2.6 * (1 - q / (l + .5)))); e = h.edge(z, 8)
                for c in range(-w, w + 1): g.set(s * (e + q), 8 + round(q * .35), z + c - round(q * .5), '#ice' if abs(c) == w and w else LB if w else WH)
        for z in range(12, 36, 5): shard(g, s * h.edge(z, 5), 5, z, 1, -4, (s * .6, 0), lambda i, a, c: '#ice')
    turret(k, M, 47, h.top(47) + 1, '#whit', '#ice', '#deep', 2, 4)
    for s in (-1, 1): [g.set(s * 4, b + 6 + q // 3, 12 + q, WL % ('none', 'low', 'low', 'false', 'none')) for q in range(1, 4)]; M['up'].append([s * 4 + .5, b + 8., 16.5])
    M['helm'] = [.5, h.top(14) + 1, 14.5]; M['under'] += [[s * 2 + .5, 1., z + .5] for s, z in ((-1, 24), (1, 24), (-1, 32), (1, 32))]
    crewed(M, h, (13, 21, 24, 33, 37), 4)
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 王都の旗艦
def royal(A):
    """The villager king's own, after the flying fortress in the video the user gave: a ball that floats, a great eight-sided deck round its shoulders, four wheels at the ends of four bridges; on the deck a small castle of
    the capital's white stone and blue slate, places for helicopters marked with a white cross, a glazed bridge at the prow; under the ball the furnaces glow, and two long guns look out forward."""
    k = A.H('skyship', 721); g = k.g; M = marks(); W = '#white'; k.roles['white'] = (['smooth_quartz'], {}); k.roles['trimw'] = (['chiseled_quartz_block', 'quartz_bricks'], {}); k.roles['green'] = (['waxed_oxidized_cut_copper'], {}); k.roles['deckr'] = (['polished_andesite'], {}); k.roles['bag'] = (['white_concrete'], {}); k.roles['band'] = (['blue_concrete'], {})
    cy, R, Y = 13, 13.4, 24                                                      # the ball's middle, its radius, the deck
    ball(g, 0, cy, 0, R, R, R, lambda x, y, z: '#green' if abs(((math.atan2(z, x) / math.tau * 12) % 1) - .5) > .455 or abs(y - cy - 9) < 1 or abs(y - cy + 9) < 1 else GOLD if y == cy else '#band' if abs(y - cy) == 1 else '#bag')
    oct_ = lambda x, z, r: max(abs(x), abs(z)) <= r and abs(x) + abs(z) <= r * 1.414
    RD = 27
    for x in range(-RD - 1, RD + 2):                                             # the deck, its edge, the ribs under it
        for z in range(-RD - 1, RD + 2):
            if not oct_(x, z, RD): continue
            e = not all(oct_(x + a, z + b, RD) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); q = math.hypot(x, z)
            g.set(x, Y, z, W if e else '#deckr' if (abs(x) in (0, 1) or abs(z) in (0, 1)) else '#floor'); g.set(x, Y - 1, z, '#green' if e else 'dark_oak_planks')
            if e: g.set(x, Y + 1, z, W); g.set(x, Y + 2, z, W if (x + z) % 2 == 0 else AIR); g.set(x, Y - 2, z, '#green')
            elif (x == 0 or z == 0 or abs(x) == abs(z)) and q > 9:
                for v in range(2, 2 + max(1, round((RD - q) * .55))): g.set(x, Y - v, z, '#green')
    # the gallery under the deck: guns all round
    for z in range(-10, 11, 4):
        for s in (-1, 1): port(k, M, s * RD, Y - 2, z, s, 'dark_oak'); port(k, M, s * RD, Y + 1, z + 2, s) if z < 10 else None
    for s in (-1, 1):
        for q in (13, 16, 19, 22):
            for t in (-1, 1):
                x, z = s * q, t * round(RD * 1.414 - q)
                if oct_(x, z, RD): port(k, M, x, Y - 2, z, s) if abs(z) <= RD else None
    # four bridges, and at their ends the wheels in their rings
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in range(17, 33):
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        if abs(a - b) < 3: g.set(sx * (i + a), Y, sz * (i + b), '#floor' if a == b == 0 else '#green'); g.set(sx * i, Y - 1 - (i % 3 == 0), sz * i, '#green')
                if i > 19: g.put(sx * (i + 1), Y + 1, sz * (i - 1), 'dark_oak_fence'); g.put(sx * (i - 1), Y + 1, sz * (i + 1), 'dark_oak_fence')
            c = 34
            for a in range(-12, 13):
                for b in range(-12, 13):
                    q = math.hypot(a, b)
                    if 10.2 <= q <= 11.6: [g.set(sx * c + a, Y + v, sz * c + b, GOLD if v == 1 else '#green' if v else W) for v in (-1, 0, 1)]
                    elif q <= 1.5: [g.set(sx * c + a, Y + v, sz * c + b, W if v < 2 else '#green') for v in range(-3, 3)]
            for a in range(-10, 11): g.put(sx * c + a, Y - 1, sz * c, '#green'); g.put(sx * c, Y - 1, sz * c + a, '#green')
            M['wheels'].append(dict(at=[sx * c + .5, Y + 3.4, sz * c + .5], r=9.6, blades=4, axis='y', s=sx * sz)); g.set(sx * c, Y + 5, sz * c, lan())
    # the castle on it: a hall, a keep, four towers with slate, a wall with its gate to the prow
    d = Y
    storey(k, -7, -13, 7, 5, d, 7, '#trimw', W, 'light_blue_stained_glass', 4, sill=W, doors='s', head='#trimw')
    for x in range(-8, 9):
        for z in range(-14, 7):
            e = abs(x) == 8 or z in (-14, 6); g.set(x, d + 8, z, '#trimw' if e else '#floor'); (g.set(x, d + 9, z, W if (x + z) % 2 == 0 else AIR) if e else None)
    storey(k, -4, -9, 4, 1, d + 8, 7, '#trimw', W, 'light_blue_stained_glass', 4, sill=W, doors='s', head='#trimw')
    for x in range(-5, 6):
        for z in range(-10, 3): g.set(x, d + 16, z, '#trimw')
    needle(g, 0, d + 17, -4, 5.4, 18, '#slate', GOLD, GOLD)
    for sx in (-1, 1):
        for zz in (-13, 5):
            for v in range(1, 15):
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        q = math.hypot(a, b)
                        if q <= 2.4: g.set(sx * 8 + a, d + v, zz + b, ('light_blue_stained_glass' if v in (6, 7, 11, 12) and (a == 0 or b == 0) else '#trimw' if v in (1, 9, 14) else W) if q > 1.5 else AIR)
            needle(g, sx * 8, d + 15, zz, 3.2, 11, '#slate', None, GOLD)
    # the helicopters' places, the lights that lead to them
    for sx in (-1, 1):
        for a in range(-6, 7):
            for b in range(-6, 7):
                q = math.hypot(a, b); x, z = sx * 17, -6 + b
                if q <= 6.2: g.set(x + a, d, z, 'white_concrete' if q > 5.2 or abs(a) == abs(b) and q < 4.6 else 'smooth_stone')
        for q in range(8, 25, 4): g.set(sx * q, d, 9, 'pearlescent_froglight[axis=y]')
    for z in range(9, 25, 3): [g.set(sx * 3, d, z, 'pearlescent_froglight[axis=y]') for sx in (-1, 1)]
    # the bridge at the prow
    for x in range(-6, 7):
        for z in range(17, 25):
            w = 6 - max(0, z - 21)
            if abs(x) > w: continue
            e = abs(x) == w or z in (17, 24)
            for v in range(1, 6): g.set(x, d + v, z, (W if v in (1, 5) or z == 17 else '#trimw' if abs(x) == w and z % 3 == 0 else 'light_blue_stained_glass') if e else AIR)
            g.set(x, d + 6, z, '#slate'); (g.set(x, d + 7, z, '#slate') if abs(x) < w - 1 and 18 < z < 23 else None)
    for v in (1, 2, 3): g.set(0, d + v, 17, AIR)
    M['helm'] = [.5, d + 1, 21.5]
    # great guns on the deck, before and behind and to both sides
    for x, z, w in ((-13, 14, 1), (13, 14, 1), (-13, -20, -1), (13, -20, -1)): turret(k, M, z, d + 1, '#deckr', '#green', GOLD, 3, 6, x=x, way=w)
    # beneath: the furnaces' ring, the bay, the two long guns
    for a in range(-6, 7):
        for b in range(-6, 7):
            q = math.hypot(a, b)
            for v in range(-5, 1):
                rr = 6.2 + v * .5
                if q <= rr: g.set(a, v, b, ('#green' if v in (0, -5) else 'iron_bars' if (a + b) % 2 else '#green') if q > rr - 1.1 else ('shroomlight' if v == -3 and q > 1.5 else '#green' if v == -5 else AIR))
    for x in (-1, 1): [g.set(x, -5, z, trap('iron', 'north', 'top')) for z in (-2, 0, 2)]
    for z in (-2, 0, 2): M['under'].append([.5, -6., z + .5])
    for sx in (-1, 1):
        for z in range(10, 27):
            for a in (-1, 0, 1):
                for b in (-1, 0, 1): g.set(sx * 8 + a, 15 + b, z, GOLD if z in (10, 18, 26) else '#green')
        for z in range(27, 50): g.set(sx * 8, 15, z, GOLD if z % 8 == 1 else 'polished_deepslate'); ([g.set(sx * 8 + a, 15 + b, z, '#green') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] if z % 8 == 1 or z > 47 else None)
        for z in (13, 23): [g.set(sx * 8, y, z, '#green') for y in range(17, Y - 1)]
        M.setdefault('main', []).append([sx * 8 + .5, 15.5, 51.])
    for z in (-24, -12, 12, 24):
        for x in (-24, -12, 12, 24): g.set(x, Y - 2, z, lan('lantern', True)) if oct_(x, z, RD - 1) and g.empty(x, Y - 2, z) else None
    for x, z in ((-22, 4), (22, 4), (-10, 12), (10, 12), (-22, -14), (22, -14), (-4, -20), (4, -20), (-6, 13), (6, 13)): M['crew'].append([x + .5, d + 1, z + .5])
    M['lengths'] = [[.5, 0, .5, 24, 22]] + [[sx * 13.5 + .5, Y - 2, sz * 13.5 + .5, 25, 7] for sx in (-1, 1) for sz in (-1, 1)] + [[.5, Y + 5, -3.5, 17, 14], [.5, Y + 19, -3.5, 7, 16], [.5, -6, .5, 11, 6]] + [[sx * 34 + .5, Y - 3, sz * 34 + .5, 17, 8] for sx in (-1, 1) for sz in (-1, 1)]
    return k, M


TEN = dict(royal=royal, folk_wa=folk_wa, folk_heian=folk_heian, folk_kara=folk_kara, folk_sand=folk_sand, folk_terra=folk_terra, folk_snow=folk_snow, folk_jungle=folk_jungle, dark=dark, dark_ash=dark_ash, dark_ice=dark_ice)
