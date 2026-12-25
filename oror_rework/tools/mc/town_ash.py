"""town_ash.py (r114): the ash country's town: foundries more than houses: long halls of basalt between buttresses that carry pinnacles, roofs of red iron in steps with a louvred monitor along the ridge that lets the heat out, flues everywhere, gutters of fire along the street; the smith's house is the greatest of them."""
from townkit import *  # noqa: F401,F403
from granddark import *  # noqa: F401,F403

ML, SM = 'mangrove_log', 'stripped_mangrove_log'


def H(nm, P, seed, **k):
    P = dict(P); P.update(log=ML, st='mangrove_stairs', slab='mangrove_slab', plank='mangrove_planks', trap='mangrove_trapdoor', fence='nether_brick_fence', door='mangrove_door', flowers=None, bush=None, weed='crimson_roots', bloom=('crimson_roots', 'crimson_fungus'), yard=('blackstone', 'smooth_basalt', 'gravel'), pile=ML, lamp='lantern'); P.update(k)
    k = House(nm, P, seed, fine='wall', work='lintel bracket frieze', frieze=('chiseled_polished_blackstone gilded_blackstone', dict(lay='two')), wall=('polished_blackstone_bricks', dict()), base=('polished_blackstone polished_blackstone_bricks', dict()),
              trim=('nether_bricks', dict()), roof=('red_nether_bricks nether_bricks', dict(course=4)), ridge=('polished_blackstone_bricks', dict(foot=0)),
              fire=('shroomlight magma_block magma_block', dict(wild=True, base=.45, cloud=1.2, foot=0, scale=1.7, eave=0)), clay=('terracotta red_terracotta', dict()), floor=('polished_blackstone', dict(foot=0)), beam=('mangrove_planks', dict()), glass=('orange_stained_glass_pane', dict()), flue=('nether_bricks', dict()),
              pave=('polished_deepslate polished_blackstone_bricks', dict(lay='tile')))
    k.ball = 'shroomlight'; return k


def frames(k, x0, z0, x1, z1, y0, h, xs, sides='ns', n=2):
    """What holds a long hall up: at each bay a buttress that steps back as it climbs, a pinnacle on it that weighs it down."""
    for f in sides:
        for x in xs: k.stepped(x, z0 if f == 'n' else z1, {'n': 'north', 's': 'south'}[f], y0, h, n=n)


def monitor(k, x0, x1, z, y, w=1, h=2):
    """A second little roof along the ridge, louvres under it: smoke and heat go out there, a dull glow shows between."""
    g = k.g; T, R = Mat('trim'), Mat('roof')
    for x in range(x0, x1 + 1):
        for q in range(-w, w + 1):
            for v in range(0, h):
                e = abs(q) == w or x in (x0, x1); post = (x - x0) % 3 == 0
                g.set(x, y + v, z + q, T.b if e and post else 'mangrove_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % ('south' if q > 0 else 'north') if e and x not in (x0, x1) else T.b if e else 'shroomlight' if v == 0 and (x - x0) % 6 == 4 and q == 0 else AIR)
            g.set(x, y + h, z + q, R.b)
        for s, f in ((-1, 'south'), (1, 'north')): g.put(x, y + h, z + s * (w + 1), R.st(f)); g.set(x, y + h + 1, z + s * w, R.st(f)); g.put(x, y + h - 1, z + s * (w + 1), T.up(f)) if (x - x0) % 3 == 0 else None
        g.set(x, y + h + 1, z, R.b); g.set(x, y + h + 2, z, T.sb()); 
    for x in (x0, x1): k.needle(x, z, y + h + 2, 4)


def crown(k, cx, cz, r, y, h, n=4):
    """A crown steeple (after St Giles', Edinburgh): a pinnacle over each corner, from each a rib that springs inward; where they meet, a lantern with fire in it."""
    from grand_ash import crownspire
    crownspire(k, cx, cz, r, y, h, n=n, fire=False)


def hall(k, x0, z0, x1, z1, h, y0=0, slits='nsew', floors=(), bay=4, plinth=1, clay=False):
    """Walls that lean in a little between buttresses, slits of light, a band of red iron under the eaves."""
    g = k.g
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z); k.floors[(x, z)] = 0
            for q in range(h + 1): g.set(x, y0 + q, z, ('#base' if q < 1 + plinth and y0 == 0 else '#trim' if q == h else '#clay' if clay and q > 1 + plinth else '#wall') if d == 0 else '#floor' if q in (0, h) or q in floors else AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        P_ = k.posts(n, bay)
        for q in P_:
            for v in range(h + 1): x, z = at(q, 1); g.put(x, y0 + v, z, '#base' if v < h * .6 else '#trim' if v < h else Mat('trim').st(OPP[f]))
        for i in range(len(P_) - 1):
            lo, hi = P_[i] + 1, P_[i + 1] - 1; m = (lo + hi) // 2
            for q in range(lo, hi + 1): x, z = at(q, 1); g.put(x, y0 + h, z, Mat('trim').up(OPP[f]))
            if f[0] not in slits: continue
            for base in [y0] + [y0 + v for v in floors]:
                top = min([y0 + v for v in floors if y0 + v > base] + [y0 + h]) - base
                if top < 4: continue
                for v in range(2, min(top - 1, 5)): x, z = at(m, 0); g.set(x, base + v, z, '#glass')
                x, z = at(m, 1); g.put(x, base + 1, z, Mat('trim').up(OPP[f]))
    return y0 + h


def iron(k, x0, z0, x1, z1, y, axis='x', over=2, end=1, pitch=1.25, crest=True, **q):
    """A roof of iron, its ridge set with teeth."""
    t = k.saddle(x0, z0, x1, z1, y, axis, pitch, over, end, flare=1, edge='nether_brick_stairs', frame=False, fill='#wall', **q)
    if crest:
        m = (z0 + z1) // 2 if axis == 'x' else (x0 + x1) // 2; a, b = (x0, x1) if axis == 'x' else (z0, z1)
        for u in range(a, b + 1, 3): x, z = (u, m) if axis == 'x' else (m, u); v = max(v for v in range(t - 3, t + 3) if not k.g.empty(x, v, z)); k.g.set(x, v, z, 'polished_blackstone_bricks'); k.g.set(x, v + 1, z, 'polished_blackstone_brick_wall')
    return t


def gutter(k, x0, x1, z):
    """Fire in a channel along the street."""
    g = k.g
    for x in range(x0, x1 + 1):
        if g.get(x, 0, z) and '#pave' in g.get(x, 0, z) and (x * 7) % 13 == 0: continue
        g.set(x, 0, z, '#fire'); g.put(x, 1, z, 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]' if (x - x0) % 4 == 2 else AIR)


def flue(k, x, z, y0, y1, r=1):
    g = k.g
    for y in range(y0, y1 + 1):
        rr = r + (1 if y < y0 + (y1 - y0) * .35 and r > 0 else 0) + (.6 if y == y1 else 0)
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if math.hypot(dx, dz) <= rr + .3: g.set(x + dx, y, z + dz, '#flue' if (dx or dz) or y < y1 - 1 else AIR)
        if (y - y0) % 6 == 5:
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    if rr + .3 < math.hypot(dx, dz) <= rr + 1.3: g.put(x + dx, y, z + dz, Mat('trim').up(OPP[outward(dx, dz)]))
    g.set(x, y1 - 1, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')


def dr(k, x, z, two=False):
    g = k.g; k.door(x, 1, z, 'south', False, two); w = 2 if two else 1
    for q in (-1, w): [g.set(x + q, v, z, SM + '[axis=y]') for v in (1, 2, 3)]
    for q in range(-1, w + 1): g.set(x + q, 3, z, SM + '[axis=x]')
    for q in range(w): [g.set(x + q, v, z + 1, AIR) for v in (1, 2)]; g.set(x + q, 0, z + 1, '#base')
    for q in (-1, w): g.set(x + q, 3, z + 1, lantern('lantern', True)); g.set(x + q, 4, z + 1, '#trim')


def home_1(P):
    k = H('home_1', P, 91); g = k.g
    hall(k, 25, 16, 35, 23, 4, slits='swe'); iron(k, 25, 16, 35, 23, 4, 'x', 2, 1, 1.25); frames(k, 25, 16, 35, 23, 0, 5, (25, 35), 's'); k.gablet(27, 22, 'south', 1, 2, 5)
    dr(k, 30, 23); k.start = (30, 1, 21); flue(k, 33, 15, 0, 13, 1); k.pavement(23, 24, 37, 28); g.put(26, 1, 26, 'crimson_fungus') if False else None; k.barrels(34, 26, n=2); k.woodpile(24, 26, 2, 'x', 2); return k, k.furnish()


def home_2(P):
    k = H('home_2', P, 92); g = k.g                                     # two floors, the upper of red clay, juts on brackets of iron
    hall(k, 24, 14, 36, 24, 5, slits='swe'); k.jetty(24, 14, 36, 24, 5, 4, sides='sew'); hall(k, 23, 14, 37, 25, 5, 5, clay=True); iron(k, 23, 14, 37, 25, 10, 'z', 2, 1, 1.75)
    dr(k, 28, 24); k.start = (28, 1, 22); k.stairs(26, 16, 0, 5, 'east'); flue(k, 22, 17, 0, 23, 1); k.gablet(24, 19, 'west', 1, 2, 5); k.gablet(36, 19, 'east', 1, 2, 5); [k.stepped(x, 24, 'south', 0, 5, n=2, point=False) for x in (24, 36)]; k.pavement(20, 25, 40, 31); gutter(k, 20, 26, 29); gutter(k, 31, 40, 29); k.barrels(34, 27, n=3); return k, k.furnish()


def home_3(P):
    k = H('home_3', P, 93); g = k.g                                     # a clan's long house: buttressed bays, a gable of stone over the door, the monitor along the ridge
    hall(k, 18, 13, 42, 24, 6, bay=5); iron(k, 18, 13, 42, 24, 6, 'x', 2, 1, 1.25, ends=(True, True)); [g.set(x, 6, z, '#floor') for x in range(19, 42) for z in range(14, 24)]
    frames(k, 18, 13, 42, 24, 0, 6, (18, 23, 37, 42)); monitor(k, 24, 36, 18, k.last['top'] if hasattr(k, 'last') and k.last else 14)
    k.arch(30, 0, 24, 'south', 1, 4, 2); k.stonegable(30, 7, 25, 'south', 3, 6); [k.stepped(30 + s * 4, 25, 'south', 0, 7, n=2) for s in (-1, 1)]
    k.start = (30, 1, 21); k.stairs(20, 15, 0, 6, 'east'); flue(k, 40, 12, 0, 19, 1); k.pavement(16, 25, 44, 32); gutter(k, 16, 26, 30); gutter(k, 34, 44, 30); k.barrels(38, 27, n=3); g.set(26, 1, 29, '#base') if False else None; return k, k.furnish()


def store(P):
    k = H('store', P, 94); g = k.g                                      # vats and heaps: a hall with doors of iron, three round cisterns bound in red
    hall(k, 18, 13, 34, 23, 6, slits='nw'); iron(k, 18, 13, 34, 23, 6, 'x', 1, 1, 1.); k.arch(26, 0, 23, 'south', 1, 4, 2); k.start = (26, 1, 20)
    for cx, cz, h in ((39, 16, 9), (39, 23, 7), (45, 19, 11)):
        for y in range(0, h + 1):
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(dx, dz)
                    if d <= 2.9: g.set(cx + dx, y, cz + dz, '#trim' if y % 4 == 1 or y == h else '#clay' if d > 1.9 else 'magma_block' if y == h - 1 and h == 7 else '#floor' if y == 0 else AIR); k.floors[(cx + dx, cz + dz)] = 0
        g.set(cx, h + 1, cz, '#ridge|sb|bottom')
    for x in (40, 41, 42): g.set(x, 6, 17, 'nether_brick_fence') if False else None
    k.pavement(16, 24, 48, 31); gutter(k, 17, 22, 29); k.barrels(20, 26, n=4); k.barrels(31, 26, n=3); [g.put(x, 1, 28, 'raw_iron_block' if x % 2 else 'coal_block') for x in (34, 35, 36)]; g.put(35, 2, 28, 'coal_block'); return k, k.furnish()


def forge(P):
    k = H('forge', P, 95); g = k.g                                      # the great smithy: a stepped furnace with a stream of fire down its face, four flues, a crane
    hall(k, 17, 12, 31, 24, 6, slits='swn'); iron(k, 17, 12, 31, 24, 6, 'z', 1, 1, 1.25); dr(k, 24, 24); k.start = (24, 1, 22); k.stairs(19, 14, 0, 6, 'east')
    for x in range(32, 47):
        for z in range(12, 27): g.set(x, 0, z, '#pave'); k.floors[(x, z)] = 0
    for y in range(0, 14):                                              # the furnace
        o = y // 3
        for x in range(33 + o, 46 - o):
            for z in range(10, 17 - o // 2): g.set(x, y, z, '#trim' if y % 3 == 2 else '#wall')
    for y in range(1, 14):
        for x in (39, 40): z = 17 - (y // 3) // 2; g.set(x, y, z - 1, '#fire'); 
    for x in (38, 39, 40, 41): g.set(x, 0, 17, '#fire'); g.set(x, 0, 18, '#fire'); g.set(x, 1, 17, 'iron_bars') if False else None
    for x, h in ((35, 19), (44, 19), (39, 24)): flue(k, x, 11, 6, h, 1)
    for x in (35, 44): g.set(x, 1, 17, 'blast_furnace[facing=south,lit=true]'); g.set(x, 2, 17, 'chiseled_polished_blackstone')
    for x in (33, 46):
        for z in (19, 26): [g.set(x, y, z, SM + '[axis=y]') for y in range(1, 7)]; g.set(x, 1, z, '#base')
    for x in range(33, 47): [g.set(x, 7, z, SM + '[axis=x]') for z in (19, 26)]
    for z in range(18, 28):                                             # an open roof of plates
        for x in range(32, 48): g.set(x, 8, z, '#roof|sb|bottom') if (x + z) % 7 else None
    for x, z, s in ((36, 21, 'anvil[facing=east]'), (41, 22, 'anvil[facing=north]'), (34, 23, 'smithing_table'), (44, 21, 'grindstone[face=floor,facing=south]'), (38, 24, 'stonecutter[facing=south]')): g.set(x, 1, z, s)
    [g.set(39, y, 24, 'chain[axis=y,waterlogged=false]') for y in (6, 5)]; g.set(39, 4, 24, 'iron_block'); g.set(39, 7, 24, SM + '[axis=x]')
    for z in (19, 20, 21): [g.set(x, y, z, AIR) for x in (31, 32) for y in (1, 2, 3)]; g.set(31, 0, z, '#floor')
    k.pavement(16, 25, 48, 32); gutter(k, 34, 46, 30); k.barrels(28, 28, n=3); g.put(31, 1, 28, 'water_cauldron[level=3]'); [g.put(x, 1, 28, 'raw_iron_block' if x != 19 else 'coal_block') for x in (18, 19, 20)]; return k, k.furnish()


def tavern(P):
    k = H('tavern', P, 96); g = k.g                                     # the pit-house: three floors about a fire that is never put out, each smaller than the one below, a pinnacle at every corner
    hall(k, 17, 10, 43, 26, 6, bay=5); hall(k, 19, 11, 41, 25, 5, 6, clay=True, bay=5); hall(k, 23, 13, 37, 23, 5, 11, bay=4); H_ = {}
    for x in range(16, 45):
        for z in range(9, 28):
            d = min(x - 16, 44 - x, z - 9, 27 - z)
            if d < 3: H_[(x, z)] = 1 + d * .5
    k.field(H_, 'roof', 6); H_ = {}
    for x in range(18, 43):
        for z in range(10, 27):
            d = min(x - 18, 42 - x, z - 10, 26 - z)
            if d < 5: H_[(x, z)] = 1 + d * .75
    k.field(H_, 'roof', 11); k.spire(30, 18, 7, 16, 9, flare=1.2, shape='sq')
    for x, z in ((23, 13), (37, 13), (23, 23), (37, 23)): k.needle(x, z, 17, 6)
    for x, z in ((17, 10), (43, 10), (17, 26), (43, 26)): k.needle(x, z, 8, 5)
    [k.gablet(x, 25, 'south', 1, 2, 4) for x in (24, 36)] if False else None
    for x in range(28, 33):                                             # the fire in the middle of it, seen from every floor
        for z in range(16, 21):
            e = x in (28, 32) or z in (16, 20); g.set(x, 0, z, '#trim' if e else '#fire'); g.set(x, 1, z, 'nether_brick_fence' if e else 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if (x, z) == (30, 18) else AIR); g.set(x, 6, z, '#trim' if e else AIR); g.set(x, 7, z, 'nether_brick_fence' if e else AIR); g.set(x, 11, z, '#floor')
    k.arch(30, 0, 26, 'south', 1, 4, 2); k.start = (30, 1, 24); k.stairs(19, 12, 0, 6, 'east'); k.stairs(38, 13, 6, 11, 'west'); 
    k.pavement(15, 27, 45, 34); gutter(k, 15, 26, 32); gutter(k, 34, 45, 32); k.table(18, 29, 21, 29, 1); k.table(39, 29, 42, 29, 1); k.barrels(35, 29, n=4); k.table(21, 22, 25, 22, 1); return k, k.furnish()


def barracks(P):
    k = H('barracks', P, 97); g = k.g                                   # a black keep-hall, two pylons, a railed yard
    hall(k, 18, 12, 42, 22, 10, floors=(5,), bay=5); [g.set(x, 11, z, '#trim' if (x + z) % 2 else '#trim|sb|bottom') for x in range(18, 43) for z in (12, 22)]; [g.set(x, 11, z, '#trim' if (x + z) % 2 else '#trim|sb|bottom') for x in (18, 42) for z in range(12, 23)]
    for s in (-1, 1):
        cx = 30 + s * 6
        for y in range(0, 17):
            r = 3 - y // 7
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1): g.set(cx + dx, y, 24 + dz, '#trim' if y % 5 == 4 else '#wall' if y > 2 else '#base')
        k.spire(cx, 24, 2, 17, 8, flare=1.2, shape='sq')
    k.arch(30, 0, 22, 'south', 1, 5, 3); k.start = (30, 1, 19); k.stairs(20, 14, 0, 5, 'east'); k.up(40, 14, 5, 10, 'south'); k.pavement(14, 23, 46, 34); gutter(k, 15, 24, 27) if False else None
    for x in range(14, 47):                                             # an iron rail between posts of stone round the yard
        if 25 < x < 35: continue
        g.put(x, 0, 34, '#base')
        if x % 4 == 2: [g.set(x, y, 34, '#trim') for y in (1, 2, 3)]; g.set(x, 4, 34, lantern('lantern') if x % 8 == 2 else '#trim|sb|bottom')
        else: g.set(x, 1, 34, '#trim|wl'); g.set(x, 2, 34, 'nether_brick_fence')
    [(g.put(x, 1, 30, 'hay_block[axis=y]'), g.put(x, 2, 30, 'target')) for x in (18, 21)]; [(g.put(x, 1, 30, k.wsb('top')), g.put(x, 2, 30, 'iron_bars')) for x in (38, 39, 41)]; k.banner(30, 10, 22, 'south', 'red_wool', 5, 1); return k, k.furnish()


def tower(P):
    k = H('tower', P, 98); g = k.g                                      # the beacon: a shaft of basalt that narrows, fire in its cracks, a bowl of fire under a crown steeple
    k.podium(23, 17, 37, 31, 0, 2, 'base', lean=9, rib=0, top='#floor'); fl = [2, 9, 16, 23, 29]
    for y in range(2, 30):
        r = 5.4 - (y - 2) * .06
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) / 1.38)
                if d <= r: g.set(30 + dx, y, 24 + dz, '#floor' if y in fl and d < r - 1 else ('#trim' if y in fl else '#fire' if (abs(dx) == abs(dz)) and y % 7 > 2 else '#wall') if d > r - 1.4 else AIR)
        if y in fl:
            for dx in range(-7, 8):
                for dz in range(-7, 8):
                    d = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) / 1.38)
                    if r < d <= r + 1.1: g.put(30 + dx, y, 24 + dz, Mat('trim').up(OPP[outward(dx, dz)]))
    for f, (dx, dz) in DIRS.items(): [g.set(30 + dx * q, y0 + v, 24 + dz * q, '#glass' if q == 5 else AIR) for y0 in (9, 16) for v in (2, 3, 4) for q in (4, 5)]
    for x in (29, 30, 31): [g.set(x, y, z, AIR) for z in range(27, 32) for y in (3, 4, 5)]; g.set(x, 2, 32, '#trim|st|north|bottom'); g.set(x, 1, 32, '#base'); g.set(x, 1, 33, '#trim|st|north|bottom'); g.set(x, 0, 32, '#base'); g.set(x, 0, 33, '#base')
    k.start = (30, 3, 27)
    for i in range(4): k.up(28 if i % 2 else 32, 21, fl[i], fl[i + 1], 'south')
    for i in range(4): [g.set(28 if i % 2 else 32, y, 20, '#wall') for y in range(fl[i] + 1, fl[i + 1] + 1)]
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            d = math.hypot(dx, dz)
            if d < 3.4 and (dx, dz) not in ((2, -3), (-2, -3)): g.set(30 + dx, 33 if d > 2.4 else 32, 24 + dz, '#trim' if d > 2.4 else '#fire') if abs(dx) < 4 else None
    [g.set(30, y, 24, '#trim') for y in (30, 31)]; g.set(30, 33, 24, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    crown(k, 30, 24, 5, 30, 11)
    k.pavement(22, 32, 38, 36); return k, k.furnish()


def gate(P):
    k = H('gate', P, 99); g = k.g                                       # two pylons, fire down their faces, the way between them under a gable
    for s in (-1, 1):
        cx = 30 + s * 8
        for y in range(0, 19):
            r = 5 - y // 6
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1): g.set(cx + dx, y, 22 + dz, '#trim' if y % 6 == 5 else '#base' if y < 3 else '#wall' if not (abs(dx) < 1 and dz == r and y % 6 < 5) else '#fire'); k.floors[(cx + dx, 22 + dz)] = 0
        k.merlons([(cx + a, 22 + b) for a in range(-3, 4) for b in range(-3, 4) if max(abs(a), abs(b)) == 3], 19, cx, 22) if False else None; k.spire(cx, 22, 3, 19, 11, flare=1.2, shape='sq'); [k.needle(cx + a, 22 + b, 19, 5) for a in (-3, 3) for b in (-3, 3)]
    for x in range(26, 35):
        for z in range(19, 26): [g.set(x, y, z, '#wall' if y < 11 else '#trim') for y in range(8, 12)]
        [g.set(x, 12, z, '#trim' if x % 2 else '#trim|sb|bottom') for z in (19, 25)]
    for z in range(15, 31):
        for q in range(-2, 3): g.set(30 + q, 0, z, '#pave'); [g.set(30 + q, y, z, AIR) for y in range(1, 8)]
    for z in (18, 26): [g.set(30 + q, y, z, '#trim') for q in (-3, 3) for y in range(1, 8)]; [g.set(30 + q, 8, z, '#trim') for q in range(-3, 4)]
    k.stonegable(30, 12, 25, 'south', 3, 6)
    for q in (-1, 0, 1): g.set(30 + q, 7, 25, 'iron_bars')
    g.set(30, 7, 22, lantern('lantern', True)); k.banner(30, 11, 25, 'south', 'red_wool', 3, 1); k.start = (30, 1, 26); return k, k.furnish([])


def corner(P):
    k = H('corner', P, 100); g = k.g
    for y in range(0, 17):
        r = 6 - y // 6
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1): e = max(abs(dx), abs(dz)); g.set(30 + dx, y, 24 + dz, '#trim' if y % 6 == 5 and e > 2 else '#base' if y < 3 and e > 3 else '#fire' if e == r and abs(dx) == abs(dz) and y > 2 and y % 6 != 5 and False else '#wall' if e > 2 else '#floor' if y in (0, 6, 12, 16) else AIR); k.floors[(30 + dx, 24 + dz)] = 0
    for z in range(26, 32): [g.set(30 + q, y, z, AIR) for q in (-1, 0, 1) for y in (1, 2, 3)]; [g.set(30 + q, 0, z, '#pave') for q in (-1, 0, 1)]
    fl = (0, 6, 12, 16); [k.up(29 if i % 2 else 31, 22, fl[i], fl[i + 1], 'south') for i in range(3)]
    for f, (dx, dz) in DIRS.items():
        for y0 in (0, 6, 12):
            r = 6 - y0 // 6; sx, sz = abs(dz), abs(dx)
            for q in (-r + 1, -1 if r < 5 else -2, 1 if r < 5 else 2, r - 1):
                if y0 == 0 and f == 'south' and abs(q) < 3: continue
                for y in range(y0 + (1 if y0 else 0), min(16, y0 + 5)): g.put(30 + sx * q + dx * (r + 1), y, 24 + sz * q + dz * (r + 1), '#trim')
                g.put(30 + sx * q + dx * (r + 1), min(16, y0 + 5), 24 + sz * q + dz * (r + 1), Mat('trim').up(OPP[f]) if y0 == 12 else Mat('trim').st(OPP[f]))
            if not (y0 == 0 and f == 'south'):
                for y in (y0 + 2, y0 + 3): g.set(30 + dx * r, y, 24 + dz * r, '#glass'); [g.set(30 + dx * o, y, 24 + dz * o, AIR) for o in range(3, r)]
    for a in range(-5, 6):
        for b in range(-5, 6):
            if max(abs(a), abs(b)) == 5: g.set(30 + a, 16, 24 + b, '#trim'); g.set(30 + a, 17, 24 + b, '#wall'); g.set(30 + a, 18, 24 + b, '#wall' if (a + b) % 4 < 2 else '#trim|sb|bottom')
    crown(k, 30, 24, 4, 17, 8)
    g.set(30, 17, 24, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); k.start = (30, 1, 26); return k, k.furnish(FULL['tower'])


def bast(P): return bastion(H('bastion', P, 91), 'oct', 'wall', 'trim')


def town(P): return [f(P) for f in (home_1, home_2, home_3, store, forge, tavern, barracks, tower, gate, corner, bast)]


TOWNS = {'dark_ash': town}
