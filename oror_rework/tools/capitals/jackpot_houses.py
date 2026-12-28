"""The houses of the City that Never Sleeps.

Three ways of building, as such a town grows: the palaces of play and the hotels in pale stone (an arcade at the foot, tall windows with balconies over it, a slate mansard with round dormers, a corner that carries the sign); the
towers of money (piers without a break, setbacks, a crown); the dwellings, narrow and gay, every one of another colour, white about the windows. What makes it one city: pale trim, black iron, lamps at every door, names in light."""
import math

from kit3 import *  # noqa: F401,F403
from rooms3 import Rooms

BASE = dict(wood='dark_oak_planks', post='dark_oak_fence', top='heavy_weighted_pressure_plate[power=0]', seat='dark_oak_planks', carpet=('red', 'yellow'), glow='ochre_froglight[axis=y]', metal='polished_blackstone', pot='potted_azalea_bush', bed='red', stone='polished_andesite', trim='quartz_pillar[axis=y]', glasses=['orange', 'red', 'lime', 'light_blue'],
            goods=['gold_block', 'emerald_block', 'lapis_block', 'barrel[facing=up,open=false]', 'quartz_block'], loot='chests/woodland_mansion', candle='yellow')
# foot, wall, trim, second trim, glass, roof, ridge, floor, awning, two colours of the sign's light
STYLE = dict(
    casino=dict(foot='polished_blackstone', wall='quartz_bricks', trim='smooth_quartz', gilt='gold_block', glass='yellow_stained_glass_pane', roof='deepslate_tiles', ridge='gold_block', floor='dark_oak_planks', awn=('red_wool', 'white_wool'), neon=('magenta', 'yellow'), T=dict(BASE)),
    noir=dict(foot='black_concrete', wall='polished_blackstone_bricks', trim='smooth_quartz', gilt='gold_block', glass='orange_stained_glass_pane', roof='black_concrete', ridge='gold_block', floor='birch_planks', awn=('black_wool', 'yellow_wool'), neon=('cyan', 'magenta'), T=dict(BASE, carpet=('black', 'yellow'), wood='birch_planks', seat='birch_planks', post='birch_fence', bed='black')),
    platinum=dict(foot='polished_diorite', wall='smooth_quartz', trim='quartz_pillar[axis=y]', gilt='iron_block', glass='light_blue_stained_glass_pane', roof='waxed_oxidized_cut_copper', ridge='smooth_quartz', floor='birch_planks', awn=('white_wool', 'light_blue_wool'), neon=('white', 'light_blue'), T=dict(BASE, carpet=('white', 'light_blue'), wood='birch_planks', seat='birch_planks', post='birch_fence', bed='white', goods=['diamond_block', 'iron_block', 'quartz_block', 'lapis_block'])),
    market=dict(foot='polished_granite', wall='bricks', trim='smooth_sandstone', gilt='waxed_oxidized_cut_copper', glass='white_stained_glass_pane', roof='waxed_oxidized_cut_copper', ridge='smooth_sandstone', floor='spruce_planks', awn=('green_wool', 'white_wool'), neon=('lime', 'orange'), T=dict(BASE, carpet=('green', 'orange'), wood='spruce_planks', seat='spruce_planks', post='spruce_fence', goods=['melon', 'pumpkin', 'hay_block[axis=y]', 'barrel[facing=up,open=false]', 'bookshelf', 'emerald_block'], loot='chests/village/village_plains_house')))
for n, w, a in (('rose', 'pink_terracotta', 'pink'), ('sky', 'light_blue_concrete', 'light_blue'), ('lemon', 'yellow_terracotta', 'yellow'), ('mint', 'lime_terracotta', 'lime'), ('lilac', 'magenta_terracotta', 'magenta'), ('peach', 'orange_terracotta', 'orange')):
    STYLE[n] = dict(foot='stone_bricks', wall=w, trim='smooth_quartz', gilt='smooth_quartz', glass='white_stained_glass_pane', roof={'rose': 'deepslate_tiles', 'sky': 'dark_prismarine', 'lemon': 'bricks', 'mint': 'deepslate_tiles', 'lilac': 'polished_blackstone_bricks', 'peach': 'mud_bricks'}[n], ridge='smooth_quartz', floor='oak_planks', awn=(a + '_wool', 'white_wool'), neon=(a, 'white'), T=dict(BASE, carpet=(a, 'white'), wood='oak_planks', seat='oak_planks', post='oak_fence', bed=a, loot='chests/village/village_plains_house', candle=a))
KINDS = dict(casino=['casino', 'cards', 'sleep', 'sleep', 'tavern'], noir=['cards', 'tavern', 'casino', 'sleep'], platinum=['hall', 'bank', 'sleep', 'study'], market=['shop', 'store', 'home', 'home'])
NEON = {'magenta': 'pearlescent_froglight[axis=y]', 'yellow': 'ochre_froglight[axis=y]', 'cyan': 'sea_lantern', 'white': 'sea_lantern', 'light_blue': 'sea_lantern', 'lime': 'verdant_froglight[axis=y]', 'orange': 'shroomlight', 'pink': 'pearlescent_froglight[axis=y]', 'red': 'redstone_lamp[lit=true]'}


def cols(n, want=4):
    m = max(1, round((n - 1) / want)); m += m % 2 == 0; return [round((n - 1) * i / m) for i in range(m + 1)]


def block(kind, w, l, floors, roof='mansard', seed=0, arcade=True, sign=True, balcony=True, high=5, door='dark_oak', rooms=None, dome=False):
    """w along the street (odd), l deep; front south, its middle x 0, its line z 0."""
    P = STYLE[kind]; d = D(seed); r = d.r; x0, x1, z0, z1 = -(w // 2), w // 2, -l + 1, 0; Y = [0]
    for i in range(floors): Y.append(Y[-1] + (high + 1 if i == 0 else high))
    top = Y[-1]; T = Rooms(d, P['T'], seed); foot, wall, trim, gilt, glass = P['foot'], P['wall'], P['trim'], P['gilt'], P['glass']
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, x1 - x, z - z0, z1 - z)
            for y in range(-3, top + 1): i = y in Y; d.set(x, y, z, foot if y < 0 or e == 0 and y < 2 else (P['floor'] if i else 'air') if e else gilt if i and y == Y[1] else trim if i else wall)
    for f, n, at in d.side(x0, z0, x1, z1):
        C = cols(n + 1, 4)
        for i in range(floors):
            a, b = Y[i], Y[i + 1]
            for k in range(-1, n + 2):
                x, z = at(k, 1); d.set(x, b, z, (gilt if i == 0 else trim)) if i in (0, floors - 1) else None
                if i == floors - 1: d.set(x, b - 1, z, st(solid(trim), OPP[f], 'top')) if k % 2 == 0 else None
                if (k in C and (i == 0 or k in (0, n))) or k in (-1, n + 1): X, Z = at(k, 0); d.box(X, a + 1, Z, X, b - 1, Z, trim) if 0 <= k <= n else None; d.box(x, a + 1, z, x, b - 1, z, trim) if k in (-1, n + 1) and i == 0 else None
            for lo, hi in zip(C, C[1:]):
                m = (lo + hi) // 2; W = [k for k in range(lo + 1, hi) if abs(k - (lo + hi) / 2) <= (1 if i == 0 or (hi - lo) % 2 else .5)]
                for k in W:
                    X, Z = at(k, 0); x, z = at(k, 1)
                    for y in range(a + (2 if i == 0 else 1), b - 1): d.set(X, y, Z, glass)
                    d.set(X, b - 1, Z, trim)
                    if i and balcony and (m // 4 + i) % 2 == 0 and f in ('south', 'north') and i < floors: d.set(x, a, z, trim); d.set(x, a + 1, z, 'iron_bars')
                    elif i: d.set(x, a, z, sb(solid(trim), 'top')) if i != 1 else None
                if i and W:                                             # a hood over each window, shutters or iron at its sides
                    for k in (min(W) - 1, max(W) + 1): X, Z = at(k, 0); d.set(X, a + 2, Z, trim) if lo < k < hi else None; d.set(X, a + 1, Z, trim) if lo < k < hi else None; d.set(X, b - 2, Z, trim) if lo < k < hi else None
    C = cols(w, 4); j = min(range(len(C) - 1), key=lambda i: abs((C[i] + C[i + 1]) / 2 - (w - 1) / 2)); m = x0 + (C[j] + C[j + 1]) // 2
    for x in range(m - 2, m + 3):
        for y in range(1, Y[1]): d.set(x, y, 0, trim if abs(x - m) == 2 else foot if y > 3 else trim)
    d.door(m, 1, 0, 'south', door); d.set(m, 3, 0, P['T']['glow']); d.set(m, 0, 1, gilt); d.set(m - 1, 0, 1, foot); d.set(m + 1, 0, 1, foot); T.keep |= {(m, y, -k) for y in (1, 2) for k in (1, 2, 3)}
    for s in (-2, 2): d.set(m + s, 3, 1, lamp(True)) if not arcade else None; d.set(m + s, 4, 1, sb(solid(trim), 'top')) if not arcade else None
    if arcade:                                                          # a marquee over the door, lamps under its edge; awnings to either hand
        for x in range(m - 3, m + 4):
            for z in (1, 2, 3): d.set(x, 5, z, P['neon'] and NEON[P['neon'][1]] if z == 3 and x % 2 == 0 else gilt if z == 3 or abs(x - m) == 3 else 'black_concrete'); d.set(x, 6, z, sb(solid(trim))) if z == 3 or abs(x - m) == 3 else None
        for lo, hi in zip(C, C[1:]):
            for k in range(lo + 1, hi):
                x = x0 + k
                if abs(x - m) > 3: d.set(x, 4, 1, P['awn'][k % 2]); d.set(x, 3, 2, P['awn'][k % 2])
    if sign and floors > 2:                                             # its name in light, up a corner
        x = x1 - 1 if seed % 2 else x0 + 1; a, b = P['neon']
        for y in range(Y[1] + 1, top + 1): e = y in (Y[1] + 1, top); d.set(x, y, 1, 'black_concrete'); d.set(x, y, 2, gilt if e else NEON[a] if y % 3 else NEON[b]); d.set(x, y, 3, gilt if e else NEON[a] if y % 3 else NEON[b])
    for i in range(floors - 1 + (roof == 'flat')):
        n = Y[i + 1] - Y[i]; right = i % 2 == 0; s = x0 + 1 if right else x1 - 1; u = 1 if right else -1; f = 'east' if right else 'west'; z = z0 + 1
        if w - 2 < n + 2: break
        for q in range(n):
            X = s + u * q; d.set(X, Y[i] + 1 + q, z, st(P['T']['wood'], f)); d.set(X, Y[i] + q, z, st(P['T']['wood'], OPP[f], 'top')) if q else None
            for h in range(1, 4): d.set(X, Y[i] + 1 + q + h, z, 'air') if Y[i] + 1 + q + h <= (top + (1 if roof == 'flat' else -1)) else None
            T.keep |= {(X, y, zz) for y in range(Y[i] + 1, Y[i + 1] + 3) for zz in (z, z + 1)}
        T.keep |= {(s + u * n, Y[i + 1] + 1, z), (s + u * n, Y[i + 1] + 1, z + 1)}
    kinds = rooms or KINDS.get(kind, ['home', 'sleep', 'study', 'home'])
    for i in range(floors): T.fill(kinds[min(i, len(kinds) - 1)] if i < len(kinds) else r.choice(kinds), x0 + 1, z0 + 1, x1 - 1, z1 - 1, Y[i] + 1, Y[i + 1] - Y[i] - 1)
    dict(mansard=mansard, gable=gable, flat=flat)[roof](d, P, T, x0, z0, x1, z1, top, seed)
    if dome: cupola(d, P, x0 + 2, z1 - 2, top)
    return d.done()


def solid(s): return {'quartz_pillar[axis=y]': 'quartz_block', 'smooth_quartz': 'smooth_quartz'}.get(s, s if '[' not in s else 'smooth_quartz')


def mansard(d, P, T, x0, z0, x1, z1, top, seed):
    """Steep slate, a round light in every bay, iron along the ridge."""
    h = 5
    for y in range(1, h + 1):
        q = 0 if y < 3 else 1 if y < 5 else 2
        for x in range(x0 + q, x1 + 1 - q):
            for z in range(z0 + q, z1 + 1 - q):
                e = min(x - x0 - q, x1 - q - x, z - z0 - q, z1 - q - z); d.set(x, top + y, z, P['roof'] if e == 0 or y == h else 'air')
    for f, n, at in d.side(x0, z0, x1, z1):
        C = cols(n + 1, 4)
        for lo, hi in zip(C, C[1:]):
            m = (lo + hi) // 2
            if hi - lo < 3: continue
            for k in (m - 1, m, m + 1):
                for y in (1, 2, 3, 4): X, Z = at(k, 0); d.set(X, top + y, Z, P['trim'] if (k != m or y in (1, 4)) and y < 4 or y == 4 and k == m else P['T']['glow'] if y == 2 else P['glass'] if y == 3 else d.get(X, top + y, Z))
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1):
            if min(x - x0 - 2, x1 - 2 - x, z - z0 - 2, z1 - 2 - z) == 0: d.set(x, top + h + 1, z, 'iron_bars' if (x + z) % 4 else P['ridge'])
    for x in (x0 + 2, x1 - 2): d.box(x, top + 3, z0 + 1, x, top + h + 4, z0 + 1, 'bricks'); d.set(x, top + h + 5, z0 + 1, 'flower_pot')


def gable(d, P, T, x0, z0, x1, z1, top, seed):
    """The gable to the street, in steps or in a curve."""
    c = (x1 - x0) // 2; mx = (x0 + x1) // 2
    for z in range(z0, z1 + 2):
        for x in range(x0 - 1, x1 + 2):
            k = c + 1 - abs(x - mx); front = z in (z0, z1)
            if z <= z1 and k >= 1 and front:
                for y in range(1, k + (1 if seed % 2 else (2 if abs(x - mx) % 2 else 1))): d.set(x, top + y, z, P['trim'] if y >= k else P['glass'] if abs(x - mx) < 1 and 2 <= y <= k - 3 else P['wall'])
            elif z <= z1 and k >= 0:
                for y in range(1, k): d.set(x, top + y, z, 'air')
                f = 'east' if x < mx else 'west'; d.set(x, top + k, z, st(solid(P['roof']) if solid(P['roof']) in OK else 'deepslate_tiles', f) if x != mx else P['roof']) if k > 0 else None
                if k > 1 and x != mx: d.set(x, top + k - 1, z, P['roof'])
    d.box(x1 - 1, top + 1, z0 + 2, x1 - 1, top + c + 3, z0 + 2, 'bricks'); d.set(x1 - 1, top + c + 4, z0 + 2, 'flower_pot')


OK = {'deepslate_tiles', 'dark_prismarine', 'bricks', 'mud_bricks', 'polished_blackstone_bricks', 'waxed_oxidized_cut_copper'}


def flat(d, P, T, x0, z0, x1, z1, top, seed):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, x1 - x, z - z0, z1 - z)
            if e == 0: d.set(x, top + 1, z, P['wall']); d.set(x, top + 2, z, P['trim'] if (x + z) % 2 else sb(solid(P['trim'])))
    cx = (x0 + x1) // 2; cz = z1 - (z1 - z0) // 2
    if x1 - x0 > 9 and z1 - z0 > 9:                                     # a pool on the roof, or a garden
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 2, cz + 3): e = abs(x - cx) == 3 or abs(z - cz) == 2; d.set(x, top + 1, z, P['trim'] if e else 'water[level=0]' if seed % 2 else 'grass_block[snowy=false]'); d.set(x, top + 2, z, 'azalea') if not e and seed % 2 == 0 and (x + z) % 2 else None
    for x in (x0 + 2, x1 - 2): d.box(x, top + 1, z1 - 1, x, top + 3, z1 - 1, 'iron_bars'); d.set(x, top + 4, z1 - 1, NEON[P['neon'][0]])


def cupola(d, P, cx, cz, top):
    for y in range(0, 9):
        q = 3 if y < 4 else [3.6, 3.2, 2.4, 1.2, .4][y - 4]
        for x in range(-4, 5):
            for z in range(-4, 5):
                e = q + .3 - math.hypot(x, z)
                if e >= 0: d.set(cx + x, top + y, cz + z, P['trim'] if y == 4 and e < 1 else P['ridge'] if y > 4 and (x == 0 or z == 0) else P['roof'] if y >= 4 else (P['glass'] if y in (2, 3) and x * z == 0 else P['wall']) if e < 1.1 else P['T']['glow'] if y == 2 and abs(x) + abs(z) == 0 else 'air')
    d.box(cx, top + 9, cz, cx, top + 11, cz, P['ridge']); d.set(cx, top + 12, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


SKY = dict(steel=('smooth_quartz', 'gray_stained_glass', 'light_blue_stained_glass', 'iron_block', 'sea_lantern', 'light_gray'), bronze=('polished_granite', 'brown_stained_glass', 'orange_stained_glass', 'waxed_copper_block', 'ochre_froglight[axis=y]', 'orange'), jet=('polished_blackstone', 'black_stained_glass', 'yellow_stained_glass', 'gold_block', 'ochre_froglight[axis=y]', 'yellow'), sea=('prismarine_bricks', 'cyan_stained_glass', 'light_blue_stained_glass', 'dark_prismarine', 'sea_lantern', 'cyan'), white=('white_concrete', 'light_blue_stained_glass', 'white_stained_glass', 'smooth_quartz', 'pearlescent_froglight[axis=y]', 'white'))


def sky(kind, w, l, floors, seed=0, steps=3, high=5, crown='steps', bay=3, turn=False):
    """A tower of money: piers from the ground to the crown, setbacks, offices on every floor, the stair and a lift of water in its core."""
    pier, dark, clear, metal, light, col = SKY[kind]; d = D(seed); T = Rooms(d, dict(BASE, carpet=(col, 'black' if col != 'black' else 'white'), wood='birch_planks', seat='birch_planks', post='birch_fence', bed='white'), seed); a, b = w // 2, l // 2; cuts = [round(floors * (i + 1) / (steps + .4)) for i in range(steps - 1)]; y = 0; inset = 0; pat = {}
    for i in range(floors):
        if i in cuts:                                                   # a setback: a terrace with its parapet
            for x in range(-a, a + 1):
                for z in range(-b, b + 1):
                    if min(a - abs(x), b - abs(z)) in (0, 1): d.set(x, y, z, metal if min(a - abs(x), b - abs(z)) == 0 else 'polished_andesite'); d.set(x, y + 1, z, sb('smooth_quartz') if min(a - abs(x), b - abs(z)) == 0 else 'air')
            a -= 2; b -= 2
        h = high + 2 if i == 0 else high
        for x in range(-a, a + 1):
            for z in range(-b, b + 1):
                e = min(a - abs(x), b - abs(z)); k = x if b - abs(z) == 0 else z; p = abs(k) % bay == 0 or a - abs(x) == b - abs(z) == 0
                for v in range(h):
                    if e == 0: s = pier if p else metal if v == 0 else (light if i == 0 and v == h - 1 else clear if (i * 7 + k * 3 + seed) % 5 < 3 or i == 0 else dark)
                    elif v == 0: s = 'smooth_quartz' if i == 0 and (x + z) % 2 else 'polished_blackstone' if i == 0 else 'polished_andesite'
                    else: s = 'air'
                    d.set(x, y + v, z, s)
        if i == 0:
            for x in range(-2, 3): [d.set(x, v, b, 'air' if abs(x) < 2 and v < 4 else metal) for v in range(1, 6)]; d.set(x, 5, b + 1, metal); d.set(x, 5, b + 2, light if x % 2 == 0 else metal)
            T.keep |= {(x, 1, b - q) for x in (-1, 0, 1) for q in range(0, b - 2)}
        ring = {(x, yy, z) for x in range(-3, 4) for z in range(-3, 4) for yy in range(y, y + h)}; T.keep |= ring
        if a > 5 and b > 5: T.fill(['bank', 'study', 'study', 'hall', 'sleep'][(i * 3 + seed) % 5] if i else 'hall', -a + 1, -b + 1, a - 1, b - 1, y + 1, h - 1, busy=.6)
        for q in ((-a + 3, -b + 3), (a - 3, b - 3)): d.set(q[0], y + h - 1, q[1], light) if d.get(q[0], y + h - 1, q[1]) == 'air' else None
        y += h
    # the core: a stair about a post
    W = [(1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1)]
    for v in range(1, y): [d.set(q[0], v, q[1], 'air') for q in W]; d.set(0, v, 0, metal)
    for i in range(2 * (y - 1)): q = W[i % 8]; d.set(q[0], 1 + i // 2, q[1], sb('smooth_quartz', 'bottom' if i % 2 == 0 else 'top'))
    for x in range(-a, a + 1):
        for z in range(-b, b + 1): d.set(x, y, z, 'polished_andesite' if abs(x) > 1 or abs(z) > 1 else 'air')
    d.set(0, y, 0, metal)
    if crown == 'steps':
        for q in range(0, min(a, b) - 1):
            H = 3 if q else 2
            for x in range(-a + q * 2, a - q * 2 + 1):
                for z in range(-b + q * 2, b - q * 2 + 1):
                    e = min(a - q * 2 - abs(x), b - q * 2 - abs(z))
                    for v in range(H): d.set(x, y + 1 + sum((3 if u else 2) for u in range(q)) + v, z, (pier if (abs(x) + abs(z)) % bay == 0 else light if v == 1 and q else metal) if e == 0 else pier if v == 0 and q else 'air')
            if a - q * 2 <= 2 or b - q * 2 <= 2: break
        Y = y + 1 + sum((3 if u else 2) for u in range(q + 1)); d.box(0, Y, 0, 0, Y + 9 + floors // 3, 0, metal); [d.set(0, Y + 3 + 4 * v, 0, light) for v in range(3)]; d.set(0, Y + 10 + floors // 3, 0, 'end_rod[facing=up]')
    elif crown == 'fin':
        for x in range(-a, a + 1):
            H = round(4 + (x + a) / (2 * a) * 14)
            for v in range(1, H + 1):
                for z in (-b, b): d.set(x, y + v, z, pier if abs(x) % bay == 0 or v == H else clear)
        for v in range(1, 19): [d.set(a, y + v, z, pier if abs(z) % bay == 0 or v == 18 else clear) for z in range(-b, b + 1)]
        for v in range(1, 5): [d.set(-a, y + v, z, pier if abs(z) % bay == 0 or v == 4 else clear) for z in range(-b, b + 1)]
        [d.set(a, y + v, 0, light) for v in range(2, 18)]
    else:                                                               # 'sign': a great board of light
        for x in range(-a, a + 1):
            for v in range(1, 11): e = abs(x) == a or v in (1, 10); d.set(x, y + v, b - 1, metal if e else 'black_concrete'); d.set(x, y + v, b, metal if e else (NEON[col] if col in NEON else light) if abs(abs(v - 5.5) * 1.25 + abs(x) - 5) < .8 or abs(v - 5.5) * 1.25 + abs(x) < 2.2 else 'black_concrete')
        for x in range(-a, a + 1, 4): d.box(x, y + 1, b - 3, x, y + 7, b - 3, 'iron_bars'); d.set(x, y + 7, b - 2, 'iron_bars')
    for x in range(-(w // 2), w // 2 + 1):
        for z in range(-(l // 2), l // 2 + 1): [d.set(x, v, z, 'smooth_stone') for v in (-3, -2, -1)]
    return d.done()


if __name__ == '__main__':
    import os
    from metro import City, look, table
    c = City('x', 180, 0, 260, 'stone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, 'smooth_stone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    L = [block('casino', 25, 17, 5, seed=1, dome=True), block('noir', 21, 15, 4, 'flat', 2), block('platinum', 25, 17, 5, seed=3, dome=True), block('rose', 11, 11, 3, 'gable', 4, arcade=False, sign=False), block('sky', 9, 11, 4, 'mansard', 5, arcade=False, sign=False), block('lemon', 11, 11, 3, 'gable', 7, arcade=False, sign=False), block('mint', 13, 11, 3, 'mansard', 8, arcade=False, sign=False), block('market', 21, 15, 3, 'gable', 10), sky('jet', 21, 21, 16, 1), sky('steel', 19, 25, 12, 2, crown='fin'), sky('sea', 23, 19, 9, 3, crown='sign')]; x = -125
    for i, h in enumerate(L): c.draw('h%d' % i, h); a, b, e, f = c.ground('h%d' % i, 0, 0); c.stand('h%d' % i, x - a, 20, -f if i > 7 else 0); x += e - a + 4
    raw = '/tmp/jh.raw'; c.raw(raw, table()); look(raw, [(S + 'ph_a.png', (-95, 36, 62), (-45, 36, 0), 66, (1500, 760), 4), (S + 'ph_b.png', (78, 44, 105), (62, 56, 0), 72, (1500, 760), 4)], 'night')
