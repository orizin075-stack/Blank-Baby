"""culture.py (r114, the user: "街並みや文化も"): three places more for each country, eleven across like the gardens, where one sees what they believe, how they feast and what they trade. No beasts, no idols of anyone's faith copied: the forms are
those of the world's own towns (a wayside chapel, a fox-less row of red gates, a drinking-fountain kiosk, a palaver house, a log chapel, a bell-shaped reliquary ...), the use is the villagers'."""
from gardens import *  # noqa: F401,F403
from gardens import bed, plant, rows, pool, round_, post, rock, GRASS, Z, R_
import canopy
import grandparts  # noqa: F401

POT = 'decorated_pot[cracked=false,facing=south,waterlogged=false]'


def string(k, p, q, y, sag=1, every=2, lamp=None, line='chain'):
    """A line hung between two posts, lamps or cloths on it."""
    g = k.g; n = max(abs(q[0] - p[0]), abs(q[1] - p[1])); ax = 'x' if abs(q[0] - p[0]) >= abs(q[1] - p[1]) else 'z'
    for i in range(1, n):
        a, b = round(p[0] + (q[0] - p[0]) * i / n), round(p[1] + (q[1] - p[1]) * i / n); v = y - (1 if sag and n * .25 < i < n * .75 else 0)
        g.put(C + a, v, Z + b, '%s[axis=%s,waterlogged=false]' % (line, ax))
        if i % every == 0: g.put(C + a, v - 1, Z + b, (lamp(i) if callable(lamp) else lamp) or lantern(k.P['lamp'], True))


def hut(k, a0, b0, a1, b1, h, wall, roof='roof', posts=None, open_='s', floor=None, over=1, pitch=1.0, axis='z', up=0):
    """A small house of worship or trade: walls, an open side, a roof with its own slope."""
    g, R = k.g, Mat(roof)
    for a in range(a0, a1 + 1):
        for b in range(b0, b1 + 1):
            e = a in (a0, a1) or b in (b0, b1); cor = a in (a0, a1) and b in (b0, b1)
            if floor: g.set(C + a, up, Z + b, floor)
            for v in range(1, h + 1):
                side = 's' if b == b1 else 'n' if b == b0 else 'w' if a == a0 else 'e'
                g.set(C + a, up + v, Z + b, (posts or wall) if cor else wall if e and side not in open_ else AIR)
    m0, m1 = (a0, a1) if axis == 'z' else (b0, b1); mid = (m0 + m1) / 2; half = (m1 - m0) / 2 + over
    for u in range(int(m0 - over), int(m1 + over) + 1):
        d = half - abs(u - mid); y = up + h + 1 + int(d * pitch); lo, hi = ('east', 'west') if axis == 'z' else ('south', 'north')
        for w in range((b0 if axis == 'z' else a0) - over, (b1 if axis == 'z' else a1) + over + 1):
            x, z = (C + u, Z + w) if axis == 'z' else (C + w, Z + u)
            g.set(x, y, z, R.b if abs(u - mid) < .6 else R.st(lo if u < mid else hi))
            if m0 < u < m1 and w in ((b0, b1) if axis == 'z' else (a0, a1)): [g.put(x, v, z, wall) for v in range(up + h + 1, y)]
    return up + h + 1 + int(half * pitch)


# ==================================================================================================== the west: a wayside chapel, a maypole, the Saturday market
def folk_4(k):
    bed(k, '#pave', None, None, 1); g = k.g; t = hut(k, -2, -4, 2, 0, 5, '#stonew', 'slate', '#trim', 's', '#trim', 1, 1.5)
    for s in (-1, 1): [g.set(C + s * 2, v, Z - 2, 'light_blue_stained_glass_pane' if v != 3 else 'yellow_stained_glass_pane') for v in (2, 3, 4)]
    g.set(C, 1, Z - 3, '#trim'); [g.set(C + q, 2, Z - 3, 'white_candle[candles=3,lit=true,waterlogged=false]') for q in (0,)]; g.set(C, 5, Z - 2, lantern(k.P['lamp'], True)); k.needle(C, Z - 4, t, 5); k.needle(C, Z, t, 4)
    for s in (-1, 1): k.bench(C + s * 4, Z - 1, 'west' if s > 0 else 'east', 1); k.tree(C + s * 4, Z + 3, 0, 'cypress', 6, 1); [plant(k, s * 3, b, 'lily_of_the_valley') for b in ()]
    for s in (-1, 1): [g.set(C + s * 3, 0, Z + b, GRASS) or plant(k, s * 3, b, ('white_tulip', 'cornflower')[b % 2]) for b in (1, 2, 4)]


def folk_5(k):
    bed(k, GRASS, None, None, 1, 'dirt_path'); g = k.g
    for q in round_(3, 0, -1): g.set(C + q[0], 0, Z + q[1], 'dirt_path')
    for v in range(1, 11): g.set(C, v, Z - 1, 'stripped_birch_log[axis=y]' if v % 3 else 'red_wool')
    g.set(C, 11, Z - 1, 'gold_block')
    for i, col in enumerate(('red', 'yellow', 'blue', 'white', 'lime', 'pink', 'orange', 'light_blue')):          # ribbons to a ring of dancers
        an = i * math.pi / 4
        for t in range(1, 5): g.put(C + round(math.cos(an) * t), 11 - round(t * 1.9), Z - 1 + round(math.sin(an) * t), col + '_wool' if t < 4 else 'oak_fence')
    for q in round_(1, 0, -1): g.put(C + q[0], 9, Z - 1 + q[1], k.leaf('flowering_azalea_leaves'))
    k.barrels(C - 5, Z - 5); k.table(C + 3, Z - 5, C + 5, Z - 5, 0) if False else None; k.bench(C + 4, Z + 4, 'north', 2); k.bench(C - 5, Z + 4, 'north', 2); g.set(C + 5, 1, Z - 5, 'jukebox[has_record=false]'); g.set(C + 4, 1, Z - 5, 'note_block[instrument=harp,note=0,powered=false]')


def market(k, cols, goods, ground='#pave', post_=None, lamps=True):
    """Two rows of stalls over against each other."""
    bed(k, ground, None, None, 1, ground); g = k.g; R = g.rng; n = 0
    for s in (-1, 1):
        for b0 in (-5, -1, 3):
            c1, c2 = cols[n % len(cols)]; n += 1
            if b0 == 3 and s < 0: k.barrels(C - 5, Z + 3); g.set(C - 4, 1, Z + 4, goods[0]); continue
            for b in range(3):
                g.set(C + s * 3, 1, Z + b0 + b, goods[(n + b) % len(goods)]) if b0 + b <= 5 else None
                for a in (3, 4, 5): g.set(C + s * a, 4 if a > 3 else 3, Z + b0 + b, canopy.cover(k, b, 3, a == 3, (c2, c1))) if b0 + b <= 5 else None
                if canopy.plain(k) and b0 + b <= 5: g.set(C + s * 3, 4, Z + b0 + b, canopy.cover(k, b, 3, False))
            for b in (0, 2): [g.set(C + s * 5, v, Z + b0 + b, k.P['fence']) for v in (1, 2, 3)]; [g.set(C + s * 3, v, Z + b0 + b, k.P['fence']) for v in (2,)]
    if lamps: g.set(C, 5, Z, lantern(k.P['lamp'], True)); string(k, (-3, 0), (3, 0), 6, 0, 9)


def folk_6(k): market(k, (('red_wool', 'white_wool'), ('green_wool', 'white_wool'), ('blue_wool', 'white_wool')), ('hay_block[axis=y]', 'pumpkin', 'melon', 'barrel[facing=up,open=false]', 'cake[bites=0]', 'smooth_stone'))


# ==================================================================================================== the isles: a shrine behind a row of red gates, the tower of the summer dance, a street of stalls at a fair
def gate_(k, b, w=2, h=5, post_='stripped_mangrove_log[axis=y]', beam='mangrove_planks', top='polished_blackstone_slab[type=bottom,waterlogged=false]'):
    g = k.g
    for s in (-1, 1): [g.set(C + s * w, v, Z + b, post_ if v > 1 else 'polished_blackstone') for v in range(1, h)]
    for q in range(-w - 1, w + 2): g.set(C + q, h, Z + b, beam); g.set(C + q, h + 1, Z + b, top)
    for q in range(-w, w + 1): g.put(C + q, h - 2, Z + b, 'stripped_mangrove_log[axis=x]')
    g.put(C, h - 1, Z + b, 'gold_block')


def folk_wa_4(k):
    bed(k, 'moss_block', None, None, 1); g = k.g
    for b in (5, 3, 1): gate_(k, b, 2, 4)
    hut(k, -2, -5, 2, -2, 3, 'spruce_planks', 'roof', 'stripped_mangrove_log[axis=y]', 's', 'spruce_planks', 1, .8, up=1); g = k.g
    for q in range(-1, 2): g.set(C + q, 1, Z - 1, Mat('quoin').st('north'))
    for a in range(-2, 3): [g.set(C + a, 1, Z + b, '#quoin') for b in range(-5, -1)]
    g.set(C, 2, Z - 4, 'gold_block'); g.set(C, 3, Z - 4, 'white_candle[candles=2,lit=true,waterlogged=false]'); [g.set(C + s, 4, Z - 2, 'bell[attachment=ceiling,facing=north,powered=false]') for s in (0,)]
    for s in (-1, 1): [g.set(C + s * 4, y, Z - 1, t) for y, t in ((1, 'polished_andesite'), (2, 'andesite_wall'), (3, lantern()))]; k.tree(C + s * 4, Z - 4, 0, 'cherry' if s > 0 else 'pine', 4, 2)
    for v in (1, 2): [g.set(C - 5 + a, v, Z + 3, 'spruce_fence' if v == 1 else 'spruce_wall_hanging_sign[facing=south,waterlogged=false]' if False else 'spruce_fence') for a in range(2)]


def folk_wa_5(k):
    bed(k, 'dirt_path', None, None, 1, 'dirt_path'); g = k.g
    for a in range(-2, 3):
        for b in range(-3, 2):
            c = abs(a) == 2 and abs(b + 1) == 2; [g.set(C + a, v, Z + b, 'stripped_spruce_log[axis=y]') for v in (1, 2, 3, 5, 6)] if c else None
            g.set(C + a, 4, Z + b, 'spruce_planks'); g.set(C + a, 3, Z + b, ('red_wool' if (a + b) % 2 else 'white_wool')) if (abs(a) == 2 or abs(b + 1) == 2) and not c else None
            if (abs(a) == 2 or abs(b + 1) == 2) and not c: g.set(C + a, 5, Z + b, 'mangrove_fence')
    R = Mat('roof')
    for i in range(4):
        for a in range(-3 + i, 4 - i):
            for b in range(-3 + i, 4 - i):
                if max(abs(a), abs(b)) == 3 - i: g.set(C + a, 7 + i, Z - 1 + b, R.st(OPP[outward(a, b)]) if i < 3 else R.b)
    g.set(C, 5, Z - 1, 'barrel[facing=south,open=false]', {'id': 'minecraft:barrel'}) if False else g.set(C, 5, Z - 1, 'note_block[instrument=basedrum,note=0,powered=false]')
    for s in (-1, 1):
        for t in (-5, 5): post(k, s * 5, t, 5, k.P['fence'])
        string(k, (s * 2, -1 - 2), (s * 5, -5), 6, 0, 1); string(k, (s * 2, 1), (s * 5, 5), 6, 0, 1); string(k, (s * 5, -5), (s * 5, 5), 5, 1, 2)
    for v in range(1, 4): g.set(C, v, Z - 4, 'ladder[facing=north,waterlogged=false]')


def folk_wa_6(k):                                                      # the market street on its day: boards over the counters, indigo at their edges
    market(k, (('blue_wool', 'white_wool'),), ('barrel[facing=up,open=false]', 'bamboo_mosaic', 'dried_kelp_block', 'white_wool', 'smooth_quartz', POT))


# ==================================================================================================== the court: a shrine of vermilion with its gate, the shed of the ox-carts, the market of the east
def folk_heian_4(k):
    import heiankit as HK
    bed(k, 'gravel', None, None, 1, '#pave'); g = k.g
    for a in range(-3, 4):
        for b in range(-5, 0): g.set(C + a, 1, Z + b, '#floor' if abs(a) < 3 and b < -1 else '#red')
    for a in (-2, 2):
        for b in (-5, -2): [g.set(C + a, v, Z + b, HK.red()) for v in (2, 3, 4)]
    for a in (-1, 0, 1): [g.set(C + a, v, Z - 5, '#wall') for v in (2, 3, 4)]
    for b in (-4, -3): [g.set(C + s, v, Z + b, '#wall' if v != 3 else HK.GR) for s in (-2, 2) for v in (2, 3, 4)]
    g.set(C, 2, Z - 4, 'gold_block'); g.set(C, 3, Z - 4, 'white_candle[candles=2,lit=true,waterlogged=false]'); g.set(C, 1, Z, k.wst('north')); g.set(C - 1, 1, Z, k.wst('north')); g.set(C + 1, 1, Z, k.wst('north'))
    k.kiri(C - 2, Z - 5, C + 2, Z - 2, 5, 'x', 1, 1)
    for s in (-1, 1): [g.set(C + s * 2, v, Z + 3, HK.red()) for v in (1, 2, 3, 4)]; HK.lantern_(k, C + s * 4, Z + 1)
    for a in range(-3, 4): g.set(C + a, 5, Z + 3, HK.red('x')); g.set(C + a, 6, Z + 3, 'spruce_slab[type=bottom,waterlogged=false]')
    for a in (-1, 0, 1): g.set(C + a, 3, Z + 3, HK.red('x'))


def folk_heian_5(k):
    import town_heian as TH
    bed(k, '#pave', None, None, 1, '#pave'); g = k.g
    for a in (-4, 4):
        for b in (-5, 1): [g.set(C + a, v, Z + b, k.log()) for v in range(1, 7)]
    k.kiri(C - 4, Z - 5, C + 4, Z + 1, 7, 'x', 1, 1, fill='#wick'); TH.wagon(k, C, Z - 2)
    g.put(C - 4, 1, Z + 3, 'hay_block[axis=y]'); g.put(C - 3, 1, Z + 4, 'hay_block[axis=x]'); g.put(C + 4, 1, Z + 3, 'water_cauldron[level=3]')


def folk_heian_6(k): market(k, (('white_wool', 'purple_wool'),), ('barrel[facing=up,open=false]', 'hay_block[axis=y]', 'white_wool', POT, 'bamboo_block[axis=y]', 'purple_wool'))


# ==================================================================================================== the middle kingdom: a small temple with its urn, an opera stage under red lamps, tea and silk
def folk_kara_4(k):
    bed(k, '#pave', None, None, 1); g = k.g; hut(k, -3, -5, 3, -2, 4, '#red', 'gold', 'stripped_mangrove_log[axis=y]', 's', '#quartz', 1, .8, 'x'); g.set(C, 1, Z - 4, 'gold_block'); g.set(C, 2, Z - 4, 'red_candle[candles=4,lit=true,waterlogged=false]')
    for s in (-1, 1): g.set(C + s, 1, Z - 4, 'polished_blackstone'); g.set(C + s * 2, 4, Z - 3, lantern('lantern', True)); g.set(C + s * 4, 1, Z, '#quartz'); g.set(C + s * 4, 2, Z, '#quartz|sb|bottom'); k.tree(C + s * 5, Z + 3, 0, 'pine', 4, 2) if s > 0 else None
    for q in ((0, 0),): g.set(C, 1, Z + 1, '#quartz'); g.set(C, 2, Z + 1, 'waxed_cut_copper'); g.set(C, 3, Z + 1, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); [g.set(C + dx, 2, Z + 1 + dz, 'waxed_cut_copper_stairs[facing=%s,half=top,shape=straight,waterlogged=false]' % OPP[f]) for f, (dx, dz) in DIRS.items()]
    k.lamp(C - 4, Z + 3, 0, 2)


def folk_kara_5(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for a in range(-4, 5):
        for b in range(-5, 0): g.set(C + a, 1, Z + b, '#quartz' if max(abs(a) - 4, -(b + 5), b + 1) == 0 else 'mangrove_planks')
    for a in (-4, 4):
        for b in (-5, -1): [g.set(C + a, v, Z + b, 'stripped_mangrove_log[axis=y]') for v in range(2, 6)]
    for a in range(-3, 4): [g.set(C + a, v, Z - 5, ('red_wool' if v < 5 else 'yellow_wool') if abs(a) < 2 else 'blue_glazed_terracotta' if v == 4 else 'red_concrete') for v in range(2, 6)]
    k.sweep(C - 4, Z - 5, C + 4, Z - 1, 5, 1, rise=.7, curl=1.1, gable='x', reach=4, role='gold', ridge='gridge', under=None)
    for a in range(-4, 5, 2): g.put(C + a, 5, Z - 1, lantern('lantern', True)) if abs(a) < 4 else None
    for s in (-1, 1): g.set(C + s * 3, 2, Z - 4, 'note_block[instrument=basedrum,note=0,powered=false]'); post(k, s * 5, 5, 5, k.P['fence']); string(k, (s * 4, -1), (s * 5, 5), 6, 1, 2)
    for b in (2, 4): k.bench(C - 4, Z + b, 'north', 2); k.bench(C + 3, Z + b, 'north', 2)


def folk_kara_6(k): market(k, (('yellow_wool', 'red_wool'), ('red_wool', 'orange_wool'), ('lime_wool', 'white_wool')), ('barrel[facing=up,open=false]', 'red_wool', POT, 'blue_glazed_terracotta', 'bamboo_block[axis=y]', 'yellow_wool'))


# ==================================================================================================== the sands: a kiosk where all may drink, a yard of rugs and music, the bazaar
def folk_sand_4(k):
    bed(k, '#pave', None, None, 1); g = k.g; T = Mat('trim')
    for q in round_(3, 0, -1): g.set(C + q[0], 1, Z + q[1], '#trim')
    for i in range(8): an = i * math.pi / 4; [g.set(C + round(math.cos(an) * 3), v, Z - 1 + round(math.sin(an) * 3), 'sandstone_wall' if 2 < v < 5 else T.b) for v in range(2, 6)]
    for q in round_(1, 0, -1): g.set(C + q[0], 2, Z + q[1], '#blue')
    g.set(C, 2, Z - 1, 'water_cauldron[level=3]'); g.set(C, 5, Z - 1, lantern('lantern', True))
    for q in round_(3, 0, -1): g.set(C + q[0], 6, Z + q[1], T.b if max(abs(q[0]), abs(q[1])) else T.b)
    N = [3, 3, 2, 1, 0]
    for i, n in enumerate(N):
        for q in round_(n, 0, -1):
            if i == 4 or q not in round_(max(0, N[min(4, i + 1)] - 1), 0, -1): g.set(C + q[0], 7 + i, Z + q[1], '#tile')
    g.set(C, 12, Z - 1, 'gold_block'); g.set(C, 1, Z + 3, T.st('north')) if False else None
    for s in (-1, 1): k.tree(C + s * 5, Z + 4, 0, 'palm', 6, 2); g.set(C + s, 1, Z + 3, T.st('north')) if False else None
    g.set(C, 1, Z + 3, T.st('north'))


def folk_sand_5(k):
    bed(k, '#pave', None, None, 1); g = k.g; cols = ('red', 'orange', 'purple', 'cyan')
    for i, (a0, b0) in enumerate(((-5, -5), (1, -5), (-5, 0), (1, 0))):
        for a in range(5):
            for b in range(4): e = a in (0, 4) or b in (0, 3); g.set(C + a0 + a, 1, Z + b0 + b, cols[i] + '_carpet' if e else 'yellow_carpet' if (a + b) % 2 else 'white_carpet')
    for a, b in ((-3, -3), (3, -3)): g.set(C + a, 1, Z + b, 'waxed_cut_copper'); g.set(C + a, 2, Z + b, 'orange_candle[candles=3,lit=true,waterlogged=false]')
    for s in (-1, 1):
        for t in (-5, 5): post(k, s * 5, t, 5, k.P['fence'])
        string(k, (s * 5, -5), (s * 5, 5), 6, 1, 2)
    string(k, (-5, -5), (5, -5), 6, 1, 2); string(k, (-5, 5), (5, 5), 6, 1, 3); g.set(C, 1, Z - 5, 'note_block[instrument=guitar,note=0,powered=false]'); g.set(C, 1, Z + 0, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def folk_sand_6(k): market(k, (('orange_wool', 'white_wool'), ('cyan_wool', 'white_wool'), ('red_wool', 'yellow_wool')), (POT, 'orange_wool', 'red_sand', 'waxed_copper_block', 'melon', 'cyan_wool'))


# ==================================================================================================== the red earth: the low house where the old men settle quarrels, the ground of the masks and drums, pots and cloth
def folk_terra_4(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for a in (-3, 0, 3):
        for b in (-4, -1, 2): [g.set(C + a, v, Z + b, 'stripped_acacia_log[axis=y]' if v > 1 else '#base') for v in (1, 2)] if (a, b) != (0, -1) else None
    for v, r in ((3, 4), (4, 4), (5, 3)):
        for a in range(-r, r + 1):
            for b in range(-r - 1, r): g.set(C + a, v, Z + b, 'hay_block[axis=%s]' % ('x' if (v + a) % 2 else 'z'))
    g.set(C, 1, Z - 1, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); [g.set(C + a, 1, Z + b, 'mud_brick_slab[type=bottom,waterlogged=false]') for a, b in ((-1, -3), (1, -3), (-2, -1), (2, -1), (-1, 1), (1, 1))]
    for a, b in ((-5, 4), (5, 4), (4, 4)): g.set(C + a, 1, Z + b, POT)


def folk_terra_5(k):
    bed(k, 'red_sand', None, None, 1, 'red_sand'); g = k.g
    for q in round_(4, 0, -1): g.set(C + q[0], 0, Z + q[1], 'terracotta' if math.hypot(*(q[0], q[1] + 1)) > 3.4 else 'smooth_red_sandstone' if (q[0] + q[1]) % 2 else 'red_sandstone')
    for i, (a, b) in enumerate(((-4, -4), (4, -4), (-5, 0), (5, 0))):                       # tall boards painted in lozenges, as the masks are
        for v in range(1, 7): g.set(C + a, v, Z + b, ('white_terracotta', 'black_terracotta', 'red_terracotta')[(v + i) % 3] if v > 1 else 'stripped_acacia_log[axis=y]')
        g.set(C + a, 7, Z + b, 'mud_brick_wall')
    for a, b, n in ((-1, -5, 'basedrum'), (0, -5, 'snare'), (1, -5, 'basedrum'), (2, -4, 'hat')): g.set(C + a, 1, Z + b, 'note_block[instrument=%s,note=0,powered=false]' % n); g.set(C + a, 2, Z + b, 'white_carpet')
    for q in ((0, -1),): g.set(C, 1, Z - 1, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    for a in (-3, 3): k.bench(C + a - (1 if a > 0 else 0), Z + 4, 'north', 2)


def folk_terra_6(k): market(k, (('orange_wool', 'yellow_wool'), ('blue_wool', 'white_wool'), ('brown_wool', 'orange_wool')), (POT, 'hay_block[axis=y]', 'terracotta', 'blue_wool', 'melon', POT), '#pave')


# ==================================================================================================== the north: a chapel of logs under a scale-roofed dome, a slide of ice and a samovar, furs and honey
def folk_snow_4(k):
    bed(k, 'snow_block', k.P['fence'], k.log(), 1); g = k.g; t = hut(k, -2, -4, 2, 0, 4, 'spruce_planks', 'roof', 'spruce_log[axis=y]', 's', 'spruce_planks', 1, 1.5)
    for v in (0, 1): [g.set(C + a, t + v, Z - 2 + b, 'smooth_quartz') for a in (-1, 0, 1) for b in (-1, 0, 1)]
    k.onion(C, Z - 2, 1.6, t + 2, 5, 'tile', full=.35); g.set(C, 1, Z - 3, 'smooth_quartz'); g.set(C, 2, Z - 3, 'white_candle[candles=4,lit=true,waterlogged=false]'); g.set(C, 4, Z - 2, lantern(k.P['lamp'], True))
    for s in (-1, 1): k.tree(C + s * 4, Z + 2, 0, 'spruce', 6, 1); g.set(C + s * 2, 2, Z - 2, '#glass')


def folk_snow_5(k):
    bed(k, 'snow_block', None, None, 1); g = k.g
    for i in range(6):                                                    # a slide of ice down to the south
        for a in (1, 2, 3): [g.set(C + a, v, Z - 5 + i, 'snow_block' if v < 5 - i else 'packed_ice') for v in range(1, 6 - i)]
        for a in (0, 4): g.set(C + a, 6 - i, Z - 5 + i, 'spruce_fence'); [g.set(C + a, v, Z - 5 + i, 'snow_block') for v in range(1, 6 - i)]
    for b in range(1, 5): [g.set(C + a, 0, Z + b, 'packed_ice') for a in (2, 3)]
    for v in range(1, 6): g.set(C + 5, v, Z - 5, 'ladder[facing=east,waterlogged=false]'); g.set(C + 4, v, Z - 5, 'spruce_planks')
    g.set(C + 4, 6, Z - 5, AIR)
    k.table(C - 5, Z - 4, C - 3, Z - 4, 0); g.set(C - 4, 2, Z - 4, 'waxed_cut_copper'); g.set(C - 4, 3, Z - 4, 'orange_candle[candles=1,lit=true,waterlogged=false]'); k.bench(C - 5, Z - 2, 'north', 3)
    post(k, -5, 5, 4, k.P['fence']); post(k, -5, -5, 4, k.P['fence']); string(k, (-5, -5), (-5, 5), 5, 1, 2); g.set(C - 3, 1, Z + 3, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def folk_snow_6(k): market(k, (('red_wool', 'white_wool'), ('light_blue_wool', 'white_wool'), ('blue_wool', 'white_wool')), ('barrel[facing=up,open=false]', 'honeycomb_block', 'white_wool', 'spruce_log[axis=x]', 'brown_wool', 'hay_block[axis=y]'))


# ==================================================================================================== the jungle: a bell-shaped tower of white, lights set on the water, fruit from boats
def folk_jungle_4(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for q in round_(4, 0, -1): g.set(C + q[0], 1, Z + q[1], '#trim')
    for i, n in enumerate((3, 3, 2, 2, 2, 1, 1, 0, 0, 0)):
        for q in round_(n, 0, -1): g.set(C + q[0], 2 + i, Z + q[1], ('smooth_quartz' if i not in (0, 5) else 'gold_block') if i < 7 else 'gold_block')
    g.set(C, 12, Z - 1, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for f, (dx, dz) in DIRS.items(): g.set(C + dx * 3, 2, Z - 1 + dz * 3, 'gold_block'); g.set(C + dx * 4, 2, Z - 1 + dz * 4, 'orange_candle[candles=3,lit=true,waterlogged=false]')
    for s in (-1, 1): k.lamp(C + s * 4, Z + 4, 0, 2); k.tree(C + s * 5, Z - 5, 0, 'palm', 5, 2) if s < 0 else None


def folk_jungle_5(k):
    bed(k, 'moss_block', None, None, 1); g = k.g; W = {(a, b) for a in range(-4, 5) for b in range(-4, 3) if not (abs(a) == 4 and b in (-4, 2))}; pool(k, W, '#base', pads=0)
    for i, (a, b) in enumerate(((-3, -3), (-1, -2), (2, -3), (3, -1), (-2, 0), (0, 0), (2, 1), (-3, 1), (0, -4))): g.set(C + a, 1, Z + b, 'lily_pad'); 
    for a, b in ((-2, -3), (1, -1), (3, 0), (-1, 1)): g.set(C + a, 0, Z + b, 'sea_lantern')
    for s in (-1, 1):
        for t in (-5, 4): post(k, s * 5, t, 5, k.P['fence'])
        string(k, (s * 5, -5), (s * 5, 4), 6, 1, 2)
    string(k, (-5, -5), (5, -5), 6, 1, 2); [g.set(C + a, 1, Z + 3, 'jungle_slab[type=bottom,waterlogged=false]') for a in range(-1, 2)]


def folk_jungle_6(k): market(k, (('green_wool', 'yellow_wool'), ('orange_wool', 'white_wool'), ('lime_wool', 'white_wool')), ('melon', 'pumpkin', 'bamboo_block[axis=y]', 'moss_block', POT, 'cocoa[age=2,facing=north]' if False else 'jungle_log[axis=y]'))


# ==================================================================================================== the dark: the altar of the moon, their carnival, what falls off carts
def dark_4(k):
    bed(k, 'podzol[snowy=false]', None, None, 1); g = k.g
    for i in range(7): an = math.pi + i * math.pi / 6; a, b = round(math.cos(an) * 4), round(math.sin(an) * 4 + 0); [g.set(C + a, v, Z + b, '#trim') for v in range(1, 4 + (i % 2) * 2)]
    for q in round_(1, 0, -2): g.set(C + q[0], 1, Z + q[1], '#base')
    g.set(C, 2, Z - 2, 'crying_obsidian'); g.set(C, 3, Z - 2, 'purple_candle[candles=4,lit=true,waterlogged=false]')
    for i in range(9): an = math.pi * (.62 + i * .19); [g.set(C + round(math.cos(an) * r), 9 + round(math.sin(an) * r), Z - 4, 'amethyst_block') for r in (2.2,)]
    for v in range(1, 7): g.set(C, v, Z - 4, '#trim')
    for a, b in ((-4, 3), (4, 3)): post(k, a, b, 2, '#trim|wl', lantern('soul_lantern'))


def dark_5(k):
    bed(k, 'coarse_dirt', None, None, 1, 'coarse_dirt'); g = k.g
    for r, y in ((4, 5), (3, 6), (2, 7), (1, 8), (0, 9)):
        for q in round_(r, 0, -1):
            if r == 0 or q not in round_(r - 1, 0, -1): g.set(C + q[0], y, Z + q[1], ('purple_wool', 'black_wool')[int((math.degrees(math.atan2(q[1] + 1, q[0])) % 360) // 30) % 2])
    for i in range(8):
        an = i * math.pi / 4; a, b = round(math.cos(an) * 4), round(math.sin(an) * 4 - 1)
        if (a, b) != (0, 3): [g.set(C + a, v, Z + b, k.P['fence']) for v in range(1, 5)]
    [g.set(C, v, Z - 1, 'dark_oak_log[axis=y]') for v in range(1, 9)]; g.set(C, 10, Z - 1, 'magenta_wool'); [g.put(C + a, 4, Z - 1 + b, lantern('soul_lantern', True)) for a, b in ((2, 0), (-2, 0), (0, -2), (0, 2))]; [g.put(C + a, 5, Z - 1 + b, 'dark_oak_planks') for a, b in ((2, 0), (-2, 0), (0, -2), (0, 2))]
    for a, b in ((-2, -3), (2, -3)): g.set(C + a, 1, Z + b, 'note_block[instrument=bass,note=0,powered=false]')
    k.barrels(C + 4, Z + 4)


def dark_6(k): market(k, (('purple_wool', 'black_wool'), ('gray_wool', 'black_wool'), ('red_wool', 'black_wool')), ('barrel[facing=up,open=false]', 'amethyst_block', 'red_mushroom_block', 'cobweb' if False else 'crying_obsidian', 'coal_block', 'brown_mushroom_block'))


# ==================================================================================================== the ashes: the first anvil, a ring for wrestlers, iron and embers
def dark_ash_4(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for q in round_(3, 0, -1): g.set(C + q[0], 1, Z + q[1], '#base')
    for q in round_(2, 0, -1): g.set(C + q[0], 2, Z + q[1], '#trim' if q not in round_(1, 0, -1) else '#fire')
    [g.set(C, v, Z - 1, 'polished_blackstone') for v in (3,)]; g.set(C, 4, Z - 1, 'anvil[facing=east]')
    for a, b in ((-4, -4), (4, -4), (-4, 2), (4, 2)): post(k, a, b, 5, 'polished_basalt[axis=y]', 'shroomlight'); g.set(C + a, 7, Z + b, 'polished_blackstone_slab[type=bottom,waterlogged=false]')


def dark_ash_5(k):
    bed(k, '#pave', None, None, 1); g = k.g
    for a in range(-4, 5):
        for b in range(-5, 4):
            e = max(abs(a), abs(b + 1)) == 4; g.set(C + a, 1, Z + b, '#base' if e else 'red_sand')
            if e and not (abs(a) < 1 and b == 3): g.set(C + a, 2, Z + b, '#trim|wl' if (a + b) % 2 else AIR) if False else None
    for a, b in ((-4, -5), (4, -5), (-4, 3), (4, 3)): [g.set(C + a, v, Z + b, 'polished_basalt[axis=y]') for v in (2, 3)]; g.set(C + a, 4, Z + b, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for b in (-5, 3): string(k, (-4, b), (4, b), 3, 0, 99)
    for a in (-4, 4): string(k, (a, -5), (a, 3), 3, 0, 99)
    for s in (-1, 1): k.bench(C + s * 5, Z + 4, 'north', 1)


def dark_ash_6(k): market(k, (('red_wool', 'black_wool'), ('orange_wool', 'black_wool'), ('brown_wool', 'red_wool')), ('raw_iron_block', 'coal_block', 'magma_block', 'iron_block', 'raw_copper_block', 'anvil[facing=north]'))


# ==================================================================================================== the ice: a ring of stones that sing, figures cut in ice, seal-lamps and pelts
def dark_ice_4(k):
    bed(k, 'snow_block', None, None, 1); g = k.g
    for i in range(10):
        an = i * math.pi / 5 + math.pi / 10; a, b = round(math.cos(an) * 4.3), round(math.sin(an) * 4.3 - .6)
        if abs(a) <= 1 and b > 0: continue
        [g.set(C + a, v, Z + b, '#crys') for v in range(1, 4 + i % 3)]
    for q in round_(1, 0, -1): g.set(C + q[0], 1, Z + q[1], '#trim')
    g.set(C, 2, Z - 1, 'sea_lantern'); g.set(C, 3, Z - 1, 'amethyst_cluster[facing=up,waterlogged=false]'); [g.set(C + a, 0, Z + b, 'sea_lantern') for a, b in ((-3, -1), (3, -1), (0, -4))]


def dark_ice_5(k):
    bed(k, 'packed_ice', None, None, 1); g = k.g
    for a, b, t in ((-3, -3, 0), (3, -3, 1), (-3, 2, 2), (3, 2, 3)):                         # a tower, a lantern, a ship's prow, a spiral: carved in ice
        g.set(C + a, 1, Z + b, '#trim')
        for v in range(2, 7):
            if t == 0: [g.set(C + a + x, v, Z + b + z, 'blue_ice') for x, z in (((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if v < 4 else ((0, 0),))]
            elif t == 1: g.set(C + a, v, Z + b, 'sea_lantern' if v == 4 else 'packed_ice')
            elif t == 2: g.set(C + a + v // 3 - 1, v, Z + b, 'blue_ice'); g.put(C + a, 2, Z + b, 'blue_ice')
            else: an = v * 1.4; g.set(C + a, v, Z + b, 'packed_ice'); g.put(C + a + round(math.cos(an)), v, Z + b + round(math.sin(an)), 'blue_ice')
    k.lamp(C + 5, Z + 5, 0, 2); k.bench(C - 1, Z - 5, 'south', 3)


def dark_ice_6(k): market(k, (('light_blue_wool', 'white_wool'), ('blue_wool', 'white_wool'), ('white_wool', 'gray_wool')), ('white_wool', 'barrel[facing=up,open=false]', 'sea_lantern', 'packed_ice', 'dried_kelp_block', 'gray_wool'))


F = {k_: v for k_, v in list(globals().items()) if callable(v)}
import gardens as _G
_G.EXTRA.update({k_: v for k_, v in F.items() if k_[-1:] in '456'})
