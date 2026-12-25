"""town_kara.py (r114, written anew; the user: "なんというかエセ日本とか似非中華を見てる気分　しっかり調べてみ　画像とか資料とか"). The town about a palace like Peking's is Peking's: grey brick and grey tiles, low, red only on posts and doors.
After photographs of 1890-1925 in the Library of Congress: shops all lattice over a sill of brick, before them posts that rise high over the eaves with panels between, black boards with gilded letters hung on irons over the street; the gate towers with
their three eaves on a mass of brick; houses that turn blind walls to the lane and look into their own court (四合院). (Before this the houses were Huizhou's, white with stepped gables, beside a palace of the north: two Chinas in one.)"""
from townkit import *  # noqa: F401,F403
from grandeast import *  # noqa: F401,F403

RD = 'stripped_mangrove_log'
SIGN = 'gilded_blackstone'
red = lambda a='y': RD + '[axis=%s]' % a


def H(nm, P, seed, **k):
    P = dict(P); P.update(st='mangrove_stairs', slab='mangrove_slab', plank='mangrove_planks', flowers=('bamboo', 'red_tulip', 'fern', 'azalea_bush'), bush=None, weed='fern', bloom=('fern', 'azalea', 'fern'), yard=('polished_andesite', 'andesite', 'polished_andesite'), pile='mangrove_log', log=RD); P.update(k)
    return House(nm, P, seed, fine='red', work='', bracket='beam', frame='beam', rims={'green': 'green'}, wall=('tuff_bricks', dict()), red=('red_concrete red_nether_bricks', dict(eave=1)), base=('polished_andesite', dict()), trim=('polished_deepslate', dict()),
                 quartz=('smooth_quartz', dict()), roof=('deepslate_tiles', dict()), gold=('dark_prismarine', dict()), green=('dark_prismarine', dict()), ridge=('polished_deepslate', dict()), gridge=('dark_prismarine', dict()), beam=('dark_prismarine', dict()),
                 wood=('mangrove_planks', dict()), floor=('smooth_stone', dict(foot=0)), glass=('white_stained_glass_pane', dict()), flue=('tuff_bricks', dict()), pave=('polished_andesite', dict()))


def bays(n, b=4):
    """Pillars along a side n long: an odd number of bays, the middle one no narrower than the rest."""
    m = max(1, round(n / b)); m += m % 2 == 0; return sorted({round(i * n / m) for i in range(m + 1)})


def lift(k, x0, z0, x1, z1, y, axis='x', over=1, ends=True):
    """The roof of a house of brick (硬山): flush with its gables, along either of them a low ridge of tiles, the main ridge turned up a little at its ends."""
    g, T = k.g, Mat('ridge'); t = k.kiri(x0, z0, x1, z1, y, axis, over, 0, fill='#wall'); u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); at = (lambda u, v, q: (u, q, v)) if axis == 'x' else (lambda u, v, q: (v, q, u)); m = (v0 + v1) / 2
    for u in (u0, u1):
        for v in range(v0 - over, v1 + over + 1):
            q = max((q for q in range(y - 1, t + 2) if not g.empty(*at(u, v, q))), default=None)
            if q is None: continue
            s = g.get(*at(u, v, q)); g.set(*at(u, v, q), T.b); g.set(*at(u, v, q + 1), T.sb()) if '|sb|bottom' not in s else None
        if ends: g.set(*at(u, math.floor(m), t + 1 if g.empty(*at(u, math.floor(m), t + 1)) else t + 2), T.sb())
    return t


def fang(k, x0, z0, x1, z1, f='south', h=4, y=0, over=1, d=None, front='lattice', back=False, loft=0, roof=True, bay=4, doors=True):
    """A house of grey brick that is all wood on the side it looks to: red posts, a sill of brick, over it lattice before paper, the painted beam; the other three sides are wall."""
    g = k.g; ax = 'x' if f in ('north', 'south') else 'z'
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = x in (x0, x1) or z in (z0, z1); g.set(x, y, z, '#base' if e else '#floor'); k.floors[(x, z)] = y; [g.set(x, y + v, z, ('#base' if v == 1 else '#wall') if e else AIR) for v in range(1, h + 1)]
    n, at = [(q[1], q[2]) for q in k.sides(x0, z0, x1, z1) if q[0] == f][0]; P_ = bays(n, bay); mid = [i for i in range(len(P_) - 1)][len(P_) // 2 - (len(P_) % 2 == 0) * 0 if len(P_) % 2 else (len(P_) - 1) // 2]; a, b = P_[mid], P_[mid + 1] if mid + 1 < len(P_) else n
    dd = d if d is not None else (a + b) // 2
    for q in range(n + 1):
        x, z = at(q, 0)
        if front == 'wall': continue
        for v in range(1, h + 1): g.set(x, y + v, z, red() if q in P_ and v < h else '#beam' if v == h else '#base' if v == 1 else '#glass' if v < h - (h > 4) else '#wood')
        if q not in P_ and front == 'lattice' and not a < q < b: x, z = at(q, 1); [g.put(x, y + v, z, 'mangrove_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f) for v in (2,)] if (q - P_[0]) % 2 else None
    x, z = at(dd, 0)
    if doors:
        for v in (1, 2): g.set(x, y + v, z, AIR)
        for s in (-1, 1): X, Z = at(dd + s, 0); [g.set(X, y + v, Z, red() if front == 'wall' or dd + s in P_ else '#wood') for v in (1, 2)]
        g.set(x, y + 3, z, '#beam' if front == 'wall' else '#glass'); g.set(x, y, z, '#base'); k.door(x, y + 1, z, f, False, main=False); k.start = (x - DIRS[f][0], y + 1, z - DIRS[f][1])
    if loft: pass
    return lift(k, x0, z0, x1, z1, y + h + 1, ax, over) if roof else y + h


def wall_(k, x0, z0, x1, z1, h=4, y=0):
    """A wall about a court, brick under a coping of tiles."""
    g = k.g; n = max(abs(x1 - x0), abs(z1 - z0)); ux, uz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0); vx, vz = abs(uz), abs(ux); R = Mat('roof'); lo, hi = ('east', 'west') if vx else ('south', 'north')
    for q in range(n + 1):
        x, z = x0 + ux * q, z0 + uz * q; [g.set(x, y + v, z, '#base' if v == 1 else '#wall') for v in range(1, h + 1)]; g.set(x, y, z, '#base'); g.set(x, y + h + 1, z, R.b); g.set(x, y + h + 2, z, Mat('ridge').sb())
        for s, f in ((-1, lo), (1, hi)): g.put(x + vx * s, y + h + 1, z + vz * s, R.st(f))


def portal(k, x, z, y=0, w=0, lamps=True):
    """The gate of a house (门楼): higher than the wall, red leaves between posts, a painted beam, drum stones, its own little roof."""
    g = k.g
    for q in range(-w - 2, w + 3):
        for o in (-1, 0):
            for v in range(1, 6): g.set(x + q, y + v, z + o, ('#base' if v == 1 else '#wall') if abs(q) == w + 2 else red() if abs(q) == w + 1 else '#beam' if v == 5 else '#red' if v == 4 or v == 3 and False else AIR)
            g.set(x + q, y, z + o, '#base')
    g.set(x, y + 4, z, 'gold_block') if False else None; k.door(x, y + 1, z - 1, 'south', False, two=w > 0, main=False); g.set(x, y + 3, z - 1, '#red'); g.set(x, y + 3, z, AIR)
    lift(k, x - w - 2, z - 2, x + w + 2, z + 1, y + 6, 'x', 1)
    for s in (-1, 1): g.set(x + s * (w + 1), y + 1, z + 1, 'chiseled_stone_bricks'); g.set(x + s * (w + 1), y + 4, z + 1, lantern('lantern', True)) if lamps else None
    for q in range(-w, w + 1): g.set(x + q, y, z + 1, '#base')


def posts_(k, x0, x1, z, y, n=4, panel=True, name=True):
    """What stands before a shop in Peking (冲天牌楼): posts that go up over the eaves, a pot on each, between them two beams with carved and gilded panels, a coping of tiles over it."""
    g = k.g; X = [round(x0 + (x1 - x0) * i / (n - 1)) for i in range(n)]; t = y + 7
    for x in X: g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base'); [g.set(x, v, z, red()) for v in range(2, t + 3)]; g.set(x, t + 3, z, '#beam'); g.set(x, t + 4, z, 'gold_block') if False else g.set(x, t + 4, z, '#beam|sb|bottom')
    for x in range(x0, x1 + 1):
        if x in X: continue
        m = abs(x - (x0 + x1) / 2) < (x1 - x0) / (n - 1) / 2; g.set(x, y + 3, z, red('x')); g.set(x, y + 4, z, SIGN if m else '#wood'); g.set(x, y + 5, z, SIGN if m else '#beam'); g.set(x, y + 6, z, red('x')); g.set(x, y + 7, z, '#roof|sb|bottom')
        g.put(x, y + 2, z, 'mangrove_trapdoor[facing=south,half=top,open=true,powered=false,waterlogged=false]')
    return X


def sign(k, x, z, y, n=3, arm=1):
    """A black board with gilded letters, hung on an iron over the street."""
    g = k.g; g.set(x, y + 1, z, 'chain[axis=y,waterlogged=false]'); [g.set(x, y - v, z, SIGN) for v in range(n)]


def shopfront(k, x0, z0, x1, z1, h=4, two=False, posts=False, d=None, cols=('red',)):
    """A shop: lattice from post to post. two: a gallery over it, under the same roof."""
    g = k.g
    if not two: t = fang(k, x0, z0, x1, z1, 'south', h, over=2, d=d)
    else:
        fang(k, x0, z0, x1, z1, 'south', h, over=2, d=d, roof=False); F = h
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): e = x in (x0, x1) or z in (z0, z1); g.set(x, F, z, '#floor') if not e else None; [g.set(x, F + v, z, '#wall' if e else AIR) for v in range(1, 5)]
        P_ = bays(x1 - x0)
        for x in range(x0, x1 + 1):                                     # the gallery stands out over the door, a rail along it
            q = x - x0; [g.set(x, F + v, z1, red() if q in P_ else '#beam' if v == 4 else '#wood' if v == 1 else '#glass') for v in (1, 2, 3, 4)]
            g.set(x, F, z1 + 1, '#wood|sb|top'); g.set(x, F, z1 + 2, '#beam' if q in P_ else '#wood|sb|top'); g.set(x, F + 1, z1 + 2, 'mangrove_fence'); [g.set(x, F + v, z1 + 2, red()) for v in (1, 2, 3)] if q in P_ else None
            g.set(x, F + 4, z1 + 2, '#beam'); [g.set(x, v, z1 + 2, red() if v > 1 else '#base') for v in range(1, F)] if q in P_ else None
        for x in (x0, x1): g.set(x, F + 1, z1 + 1, 'mangrove_fence')
        u = (P_[len(P_) // 2 - 1] + P_[len(P_) // 2]) // 2 + x0; [g.set(u, F + v, z1, AIR) for v in (1, 2)]; t = lift(k, x0, z0, x1, z1 + 2, F + 5, 'x', 1)
    if posts: posts_(k, x0, x1, z1 + 4, h - 1 if not two else h + 3)
    return t


def home_1(P):
    k = H('home_1', P, 31); g = k.g                                     # a small house that looks into its own yard: the hall at the back, a blind wall and a gate to the lane
    for x in range(22, 39):
        for z in range(13, 30): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    fang(k, 22, 14, 38, 20, 'south', 4); wall_(k, 22, 21, 22, 29, 4); wall_(k, 38, 21, 38, 29, 4); wall_(k, 22, 29, 38, 29, 4); portal(k, 30, 29); [g.set(q, y, 29, AIR) for q in (30,) for y in (1, 2)]
    k.tree(26, 25, 0, 'oak', 5, 2); g.set(34, 1, 25, 'water_cauldron[level=3]'); k.barrels(36, 27, n=2); g.set(24, 1, 27, 'potted_bamboo'); g.set(33, 1, 22, k.wst('north')) if False else None; k.bench(33, 27, 'north', 2)
    k.start = (30, 1, 18); k.pavement(27, 31, 33, 33); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 32); g = k.g                                     # two shops under one street front: one with a gallery, one with its posts
    shopfront(k, 19, 14, 29, 24, 4, True); k.stairs(26, 15, 0, 4, 'west'); fang(k, 30, 15, 41, 24, 'south', 4, over=2); sign(k, 33, 26, 3, 2); sign(k, 39, 26, 3, 2)
    k.pavement(17, 25, 43, 33)
    for x, z in ((21, 28), (27, 28)): sign(k, x, z, 3, 2) if False else None
    for x in (20, 28): g.set(x, 3, 26, lantern('lantern', True))
    k.barrels(38, 27, n=3) if False else None; k.barrels(32, 31, n=2); k.bench(38, 31, 'north', 2); g.put(24, 1, 31, 'hay_block[axis=x]'); g.put(22, 1, 31, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    k.start = (24, 1, 22); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 33); g = k.g                                     # a house about a court (四合院): the hall to the north, a wing on either hand, the row by the lane; the gate in its south-east corner, behind it the wall that hides the court
    for x in range(17, 44):
        for z in range(9, 36): g.set(x, 0, z, '#pave' if (x, z) not in () else '#base'); k.floors[(x, z)] = 0
    fang(k, 21, 10, 39, 17, 'south', 4, y=1); [g.set(x, 1, 18, '#base') for x in range(21, 40)]; [g.set(30 + q, 1, 19, Mat('base').st('north')) for q in (-1, 0, 1)]
    fang(k, 17, 19, 22, 29, 'east', 4); fang(k, 38, 19, 43, 28, 'west', 4)
    for x in range(17, 38):                                             # the row by the lane: a blind wall outwards
        for z in range(31, 36): e = x in (17, 37) or z in (31, 35); g.set(x, 0, z, '#base' if e else '#floor'); [g.set(x, y, z, ('#base' if y == 1 else '#wall') if e else AIR) for y in range(1, 5)]
    for x in range(18, 37): q = x - 17; [g.set(x, y, 31, red() if q % 4 == 0 else '#beam' if y == 4 else '#base' if y == 1 else '#glass') for y in (1, 2, 3, 4)]
    [g.set(27, y, 31, AIR) for y in (1, 2)]; k.door(27, 1, 31, 'north', False, main=False); lift(k, 17, 31, 37, 35, 5, 'x', 1)
    portal(k, 40, 35); wall_(k, 43, 29, 43, 35, 4); [g.set(43, y, z, '#wall' if y > 1 else '#base') for y in range(1, 5) for z in (34, 35)]; wall_(k, 17, 10, 17, 18, 4); wall_(k, 43, 10, 43, 18, 4); wall_(k, 17, 10, 20, 10, 4); wall_(k, 40, 10, 43, 10, 4); wall_(k, 17, 30, 17, 30, 4)
    for x in range(38, 43):                                             # the screen wall before the gate
        [g.set(x, y, 30, '#base' if y == 1 else 'smooth_quartz' if 38 < x < 42 and y in (2, 3) else '#wall') for y in (1, 2, 3, 4)]; g.set(x, 5, 30, '#roof|sb|bottom')
    for x, z in ((25, 22), (35, 22)): g.set(x, 0, z, 'grass_block[snowy=false]')
    k.tree(25, 23, 0, 'oak', 6, 3); k.tree(35, 25, 0, 'azalea', 4, 2); g.set(30, 1, 25, 'water_cauldron[level=3]') if False else None
    for x, z in ((28, 21), (32, 21)): g.set(x, 1, z, 'water_cauldron[level=3]')
    for x, z in ((26, 28), (34, 28)): g.set(x, 1, z, 'potted_bamboo')
    k.table(30, 26, 31, 26, 1); k.start = (40, 1, 32)
    for z in (31, 32, 33): [g.set(x, y, z, AIR) for x in (38, 39, 40, 41) for y in (1, 2, 3)]
    for y in (1, 2, 3): g.set(37, y, 32, '#wall'); g.set(38, y, 29, AIR) if y < 4 else None
    [g.set(37, y, 30, AIR) for y in (1, 2, 3)]; k.pavement(36, 37, 43, 38); return k, k.furnish()


def store(P):
    k = H('store', P, 34); g = k.g                                      # the granary (仓): two long barns of brick, small high windows, on each ridge a lantern roof for the air
    for x0, x1 in ((17, 28), (32, 43)):
        fang(k, x0, 13, x1, 24, 'south', 5, front='wall', roof=False); t = lift(k, x0, 13, x1, 24, 6, 'x', 1); m = (x0 + x1) // 2
        for x in range(m - 2, m + 3):
            for z in range(17, 21): e = x in (m - 2, m + 2) or z in (17, 20); [g.set(x, y, z, ('mangrove_fence' if (x + z) % 2 else red()) if e else AIR) for y in range(t - 1, t + 2)]
        k.kiri(m - 2, 17, m + 2, 20, t + 2, 'x', 1, 1)
        for x in (x0 + 2, x1 - 2): g.set(x, 4, 24, 'iron_bars'); g.set(x, 4, 13, 'iron_bars')
        for y in (1, 2): [g.set(m + q, y, 24, '#red') if False else None for q in (-1, 1)]
    k.start = (22, 1, 22); k.pavement(15, 25, 45, 31)
    for x, z, s in ((30, 16, 0), (30, 19, 0)): k.barrels(29, z, n=2)
    k.barrels(18, 28, n=4); k.barrels(38, 28, n=3); [g.put(x, 1, 28, 'hay_block[axis=x]') for x in (29, 30, 31)]; g.put(30, 2, 28, 'hay_block[axis=x]'); return k, k.furnish()


def forge(P):
    k = H('forge', P, 35); g = k.g                                      # the gun founders' yard: a brick shed open to the street, two furnaces of brick with their stacks, the master's house beside it
    for x in range(17, 35):
        for z in range(13, 26): e = x in (17, 34) or z == 13; g.set(x, 0, z, '#base' if e or z == 25 else '#pave'); k.floors[(x, z)] = 0; [g.set(x, y, z, ('#base' if y == 1 else '#wall') if e else AIR) for y in range(1, 6)]
    for x in (17, 21, 26, 30, 34): [g.set(x, y, 25, red() if y > 1 else '#base') for y in range(1, 6)]
    for x in range(17, 35): g.set(x, 5, 25, '#beam')
    for x in (21, 26, 30): [g.set(x, y, 19, red() if y > 1 else '#base') for y in range(1, 9)]
    t = lift(k, 17, 13, 34, 25, 6, 'x', 1)
    for cx in (22, 29):                                                 # the furnaces
        for a in (-1, 0, 1):
            for b in (0, 1, 2): [g.set(cx + a, y, 14 + b, 'bricks' if (a, b) != (0, 1) else 'magma_block' if y == 1 else AIR) for y in (1, 2, 3)]
        [g.set(cx + a, y, 14 + b, 'bricks' if a or b != 1 else AIR) for y in range(4, t + 2) for a, b in ((-1, 1), (1, 1), (0, 0), (0, 2))]; g.set(cx, 1, 16, 'blast_furnace[facing=south,lit=true]'); g.set(cx, 2, 16, 'iron_bars'); g.set(cx, t + 1, 15, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x, z, s in ((24, 21, 'anvil[facing=east]'), (29, 21, 'anvil[facing=north]'), (32, 17, 'smithing_table'), (19, 17, 'grindstone[face=floor,facing=south]'), (19, 21, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    fang(k, 36, 15, 46, 24, 'south', 4, over=2); k.start = (26, 1, 23) if False else (25, 1, 23)
    for z in (18, 19): [g.set(x, y, z, AIR) for x in (34, 35, 36) for y in (1, 2, 3)]; [g.set(x, 0, z, '#base') for x in (34, 35, 36)]
    k.pavement(15, 26, 48, 32); sign(k, 38, 27, 4, 3) if False else None; g.put(32, 1, 29, 'water_cauldron[level=3]'); k.woodpile(18, 28, 4, 'x', 2)
    for x in (24, 25, 26): g.put(x, 1, 30, k.wsb('top')); g.put(x, 2, 30, 'iron_bars')
    return k, k.furnish()


def gallery(k, x0, z0, x1, z1, y, h, roof='green', over=3, top=None, gable=None, rail=True, bay=4, wall='#wood', rise=.5, out=True, floor='#floor', ridge='ridge', solid=()):
    """One storey of a tower in wood: red posts, lattice between them, the painted beam, brackets under the eaves; before it a walk with a rail."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): g.set(x, y, z, floor); [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = bays(n, bay)
        for q in range(n + 1):
            x, z = at(q, 0); [g.set(x, y + v, z, '#wall' if f[0] in solid and v < h - 1 else red() if q in P_ and v < h - 1 else '#beam' if v >= h - 1 else wall if v == 1 else '#glass') for v in range(1, h + 1)]
        for q in range(-1, n + 2):
            x, z = at(q, 1); g.put(x, y + h, z, Mat('beam').up(OPP[f])) if q % 2 == 0 else None
            if rail and out: g.put(x, y, z, '#wood'); g.put(x, y + 1, z, 'mangrove_fence')
    return k.sweep(x0, z0, x1, z1, y + h + 1, over, rise=rise, curl=1.3, gable=gable, top=top, reach=5, ridge=ridge, role=roof, fill='#wall')


def tavern(P):
    k = H('tavern', P, 36); g = k.g; k.rims = {'roof': 'green'}         # the wine house (酒楼): three floors of galleries over the street, posts and panels before it, boards and lamps
    for x in range(17, 44):
        for z in range(10, 29): e = x in (17, 43) or z in (10, 28); g.set(x, 0, z, '#base' if e else '#floor'); g.set(x, 1, z, '#base' if e else '#floor'); k.floors[(x, z)] = 1
    k.start = (30, 2, 24); fl = []
    for i, (a, b, h, y) in enumerate(((12, 7, 5, 1), (11, 6, 5, 7), (7, 4, 5, 14))):
        last = i == 2; fl.append(y); gallery(k, 30 - a, 18 - b, 30 + a, 18 + b, y, h, 'roof', 2 if i < 2 else 3, top=None if last else 2 + (i > 0) * 2 + (i == 0) * 0, gable='x' if last else None, rail=i > 0, bay=4, solid='n' if i == 0 else ())
        [g.set(30 + q, y + v, 18 + b, AIR) for q in (-1, 0, 1) for v in ((1, 2, 3) if i == 0 else (1, 2)) if i == 0 or q == 0]
    for q in (-2, -1, 0, 1, 2): g.set(30 + q, 1, 29, Mat('base').st('north')); g.set(30 + q, 0, 29, '#base')
    k.stairs(21, 13, 1, 7, 'east'); k.stairs(37, 14, 7, 14, 'west')
    for x in (22, 26, 34, 38): g.set(x, 5, 26, lantern('lantern', True)); g.set(x, 11, 25, lantern('lantern', True)) if g.empty(x, 11, 25) else None
    posts_(k, 24, 36, 32, 4); k.pavement(15, 29, 45, 36)
    for x in (22, 38): [g.set(x, y, 32, red() if y > 1 else '#base') for y in range(1, 7)]; g.set(x + (1 if x < 30 else -1), 6, 32, 'mangrove_fence') if False else None; sign(k, x, 33, 5, 3)
    k.barrels(40, 31, n=3); k.barrels(18, 31, n=2); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 37); g = k.g                                   # the banner's barracks: the long hall, a drill yard behind a wall, racks and butts
    for x in range(15, 46):
        for z in range(12, 34): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    fang(k, 15, 13, 45, 21, 'south', 5, over=2)
    for x in (20, 40): [g.set(x, y, 21, AIR) for y in (1, 2)]; [g.set(x + s, y, 21, '#wood') for s in (-1, 1) for y in (1, 2)]
    for a in ((15, 22, 15, 33), (45, 22, 45, 33), (15, 33, 26, 33), (34, 33, 45, 33)): wall_(k, *a, 3)
    for x in (27, 33): [g.set(x, y, 33, red() if y > 1 else '#base') for y in range(1, 8)]; g.set(x, 8, 33, '#gold|sb|bottom')
    for x in range(28, 33): g.set(x, 5, 33, red('x')); g.set(x, 6, 33, SIGN if x == 30 else '#beam'); g.set(x, 7, 33, '#roof|sb|bottom')
    for x in (18, 21, 24): g.put(x, 1, 25, 'hay_block[axis=y]'); g.put(x, 2, 25, 'target')
    for x in (36, 37, 38, 40, 41): g.put(x, 1, 26, k.wsb('top')); g.put(x, 2, 26, 'iron_bars')
    for x in (17, 43): [g.set(x, y, 31, red()) for y in range(1, 9)]; [g.set(x + (1 if x < 30 else -1), y, 31, 'red_wool' if y < 8 else 'yellow_wool') for y in (5, 6, 7, 8)]
    k.start = (30, 1, 19); return k, k.furnish()


def brick(k, x0, z0, x1, z1, h, lean=1, teeth=True, top='#pave'):
    """A mass of brick, leaning in a little as it goes up, on dressed stone; on top a walk behind merlons."""
    g = k.g
    for x in range(x0 - lean, x1 + lean + 1):
        for z in range(z0 - lean, z1 + lean + 1):
            o = max(x0 - x, x - x1, z0 - z, z - z1, 0); d = min(x - x0, x1 - x, z - z0, z1 - z); k.floors.setdefault((x, z), 0)
            for y in range(0, (h if not o else 2 if o else h) + 1):
                g.set(x, y, z, (Mat('base').b if y < 2 or o else top if y == h else '#wall') if not (o and y == 2) else Mat('base').st({(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(1, 0) if x > x1 else (-1, 0) if x < x0 else (0, 1) if z > z1 else (0, -1)]))
            if not o and d == 0 and teeth: g.set(x, h + 1, z, '#wall'); g.set(x, h + 2, z, '#wall') if (x + z) % 3 else None


def tunnel(k, x, z0, z1, w=3, h=6):
    g = k.g
    for z in range(z0, z1 + 1):
        for q in range(-w - 1, w + 2):
            for y in range(1, h + 2):
                ins = abs(q) <= w and (y <= h - 2 or math.hypot(q, y - (h - 2)) <= w - .1 + (h - 2 - (h - 2))) and y <= h
                if ins: g.set(x + q, y, z, AIR)
                elif z in (z0, z1) and not g.empty(x + q, y, z): g.set(x + q, y, z, '#base')
            if abs(q) <= w: g.set(x + q, 0, z, '#base')


def tower(P):
    k = H('tower', P, 38); g = k.g; k.rims = {'roof': 'green'}          # the drum tower: a red mass of brick with a way through, on it the hall of the drum under two eaves
    B = 11; brick(k, 22, 16, 38, 32, B, 1); tunnel(k, 30, 15, 33, 2, 5)
    for x in range(22, 39):
        for z in range(16, 33):
            if min(x - 22, 38 - x, z - 16, 32 - z) == 0: [g.set(x, y, z, '#red') for y in range(3, B) if g.get(x, y, z) == '#wall']; g.set(x, B, z, '#base')
    gallery(k, 25, 19, 35, 29, B, 6, 'roof', 3, top=3, rail=False, bay=4); y = B + 9
    for x in range(26, 35):
        for z in range(20, 29): e = x in (26, 34) or z in (20, 28); [g.set(x, v, z, ('#beam' if v == y + 1 else red() if (x in (26, 30, 34) and z in (20, 28) or z in (20, 24, 28) and x in (26, 34)) else '#wood') if e else AIR) for v in range(B + 7, y + 2)]
    t = k.sweep(26, 20, 34, 28, y + 2, 4, rise=.6, curl=1.3, gable='x', ridge='ridge', role='roof', fill='#wall')
    [g.set(30 + q, v, 29, AIR) for q in (-1, 0, 1) for v in (B + 1, B + 2, B + 3)]; [g.set(30 + q, v, 19, AIR) for q in (-1, 0, 1) for v in (B + 1, B + 2, B + 3)]
    for a in (-1, 0, 1):                                                # the great drum on its stand
        for v in (0, 1, 2): g.set(30 + a, B + 2 + v, 23, 'red_wool' if a or v != 1 else 'white_wool'); g.set(30 + a, B + 2 + v, 24, 'mangrove_planks')
        g.set(30 + a, B + 1, 23, '#wood'); g.set(30 + a, B + 1, 24, '#wood')
    for q in range(1, B + 1): g.set(26, q, 24, AIR) ; g.set(26, q, 24, S('ladder', facing='east', waterlogged='false')); g.set(25, q, 24, '#wall')
    for x in (26, 27): [g.set(x, y_, z, AIR) for y_ in (1, 2, 3) for z in (24, 25) if x > 26 or z == 25]; g.set(x, 0, 24, '#base'); g.set(x, 0, 25, '#base')
    g.set(26, B + 1, 24, AIR); g.set(26, B + 2, 24, AIR); [g.set(x, y_, 25, AIR) for x in (27, 28) for y_ in (1, 2)]; [g.set(x, y_, 24, AIR) for x in (27, 28) for y_ in (1, 2)]
    k.start = (30, 1, 27); k.pavement(26, 34, 34, 36) if False else None; return k, k.furnish()


def gate(P):
    k = H('gate', P, 39); g = k.g; k.rims = {'roof': 'green'}           # the city's gate: on a mass of brick with one arched way the tower of three eaves
    brick(k, 16, 18, 44, 27, 8, 1); tunnel(k, 30, 16, 29, 3, 6)
    for z in range(15, 31): [g.set(30 + q, 0, z, '#pave') for q in range(-3, 4)]
    gallery(k, 21, 20, 39, 25, 8, 5, 'roof', 2, top=2, rail=False, bay=4); gallery(k, 22, 21, 38, 24, 15, 4, 'roof', 3, top=2, rail=True, bay=4)
    for x in range(23, 38):
        for z in range(21, 25): e = x in (23, 37) or z in (21, 24); [g.set(x, v, z, ('#beam' if v == 22 else '#red') if e else AIR) for v in (20, 21, 22)]
    k.sweep(23, 21, 37, 24, 23, 3, rise=.6, curl=1.3, gable='x', ridge='ridge', role='roof', fill='#wall')
    for x in range(28, 33): g.set(x, 7, 28, '#base') if False else None
    g.set(29, 7, 27, '#base'); g.set(30, 7, 27, SIGN); g.set(31, 7, 27, '#base'); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 40); g = k.g; k.rims = {'roof': 'green'}         # the arrow tower on the wall's corner: walls of brick with rows of loopholes, two eaves
    brick(k, 23, 17, 37, 31, 6, 1)
    for z in range(25, 34):
        for q in (-1, 0, 1): [g.set(30 + q, y, z, AIR) for y in range(1, 4)]; g.set(30 + q, 0, z, '#pave')
    for x in range(27, 34):
        for z in range(21, 27): [g.set(x, y, z, AIR if y else '#pave') for y in range(0, 6)]
    for x in range(25, 36):
        for z in range(19, 30):
            e = x in (25, 35) or z in (19, 29); c = x in (25, 35) and z in (19, 29); g.set(x, 6, z, '#floor') if not e else None
            for y in range(7, 17): g.set(x, y, z, AIR if not e else '#red' if y in (15, 16) else 'black_concrete' if y in (9, 12) and not c and ((x + z) % 3 == 0) else '#wall')
            if not e and 26 <= x <= 34: g.set(x, 11, z, '#floor') if False else None
    for f, n, at in k.sides(25, 19, 35, 29):
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, 14, z, '#roof|st|%s|bottom' % OPP[f]); g.put(x, 14, z, '#roof')
    k.sweep(25, 19, 35, 29, 17, 3, rise=.55, curl=1.3, gable='x', ridge='ridge', role='roof', fill='#wall')
    [g.set(30 + q, y, 29, AIR) for q in (0,) for y in (7, 8)]; [g.set(30, y, 19, AIR) for y in (7, 8)]; [g.set(x, y, 24, AIR) for x in (25, 35) for y in (7, 8)]
    k.up(28, 22, 0, 6, 'south'); k.start = (30, 1, 25); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 31), 'sq', 'wall', 'trim', 'base')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'folk_kara': town}
