"""The houses of the Great Purgatory Kingdom.

One grammar for the whole kingdom, so that it is one country: a foot of blackstone with the hearth's grate showing its fire to the street, piers that go up through all storeys, windows lying back between them under a pointed head,
a gilt or copper string at each floor, and over it a vault of nether brick on ribs (they build in masonry: wood is dear). The quarters differ in what they add and in their colours: rich gold in the market, naked chimneys in the
forges, glass and copper in the alchemists' quarter, crimson timber among the farms, plain dark stone in the camp, green copper by the harbour."""
import math

from kit3 import *  # noqa: F401,F403
from rooms3 import Rooms

BASE = dict(wood='crimson_planks', post='crimson_fence', top='polished_blackstone_pressure_plate[powered=false]', seat='crimson_planks', carpet=('black', 'red'), glow='shroomlight', metal='polished_blackstone', pot='decorated_pot[cracked=false,facing=north,waterlogged=false]', bed='red', stone='polished_blackstone_bricks',
            trim='chiseled_polished_blackstone', glasses=['orange', 'red', 'yellow'], goods=['raw_gold_block', 'gold_block', 'crimson_stem[axis=y]', 'nether_wart_block', 'quartz_block'], loot='chests/bastion_other', candle='orange')
# foot, body, pier, back (of the bays), trim, string, roof, ridge, glass, floor
STYLE = dict(
    market=dict(foot='polished_blackstone_bricks', body='red_nether_bricks', pier='polished_blackstone', back='nether_bricks', trim='polished_blackstone', string='gold_block', roof='nether_bricks', ridge='gold_block', glass='orange_stained_glass_pane', floor='crimson_planks', door='crimson', awn=('red_wool', 'yellow_wool'), T=dict(BASE)),
    forge=dict(foot='blackstone', body='polished_blackstone_bricks', pier='polished_basalt[axis=y]', back='cracked_polished_blackstone_bricks', trim='polished_blackstone', string='waxed_exposed_cut_copper', roof='deepslate_tiles', ridge='waxed_cut_copper', glass='iron_bars', floor='polished_deepslate', door='crimson', awn=('gray_wool', 'orange_wool'), T=dict(BASE, goods=['raw_iron_block', 'iron_block', 'raw_copper_block', 'coal_block', 'polished_basalt[axis=y]'], loot='chests/village/village_weaponsmith', bed='gray', carpet=('gray', 'orange'))),
    alchemy=dict(foot='deepslate_tiles', body='polished_deepslate', pier='waxed_oxidized_cut_copper', back='warped_planks', trim='polished_blackstone', string='waxed_oxidized_copper', roof='waxed_oxidized_cut_copper', ridge='gold_block', glass='lime_stained_glass_pane', floor='warped_planks', door='warped', awn=('cyan_wool', 'lime_wool'), T=dict(BASE, wood='warped_planks', post='warped_fence', seat='warped_planks', carpet=('cyan', 'lime'), glow='verdant_froglight[axis=y]', bed='cyan', glasses=['lime', 'cyan', 'purple', 'yellow'], goods=['warped_wart_block', 'sculk', 'quartz_block', 'amethyst_block'], loot='chests/village/village_temple', candle='lime')),
    farms=dict(foot='blackstone', body='crimson_planks', pier='stripped_crimson_stem[axis=y]', back='nether_wart_block', trim='polished_blackstone_bricks', string='stripped_crimson_hyphae[axis=x]', roof='red_nether_bricks', ridge='polished_blackstone', glass='red_stained_glass_pane', floor='crimson_planks', door='crimson', awn=('orange_wool', 'red_wool'), T=dict(BASE, goods=['nether_wart_block', 'crimson_nylium', 'hay_block[axis=y]', 'shroomlight', 'warped_wart_block'], loot='chests/village/village_butcher')),
    camp=dict(foot='deepslate_bricks', body='deepslate_tiles', pier='polished_deepslate', back='polished_blackstone_bricks', trim='polished_deepslate', string='red_nether_bricks', roof='blackstone', ridge='red_nether_bricks', glass='iron_bars', floor='polished_blackstone', door='crimson', awn=('black_wool', 'red_wool'), T=dict(BASE, goods=['iron_block', 'tnt[unstable=false]', 'target', 'coal_block'], loot='chests/bastion_bridge', bed='black', carpet=('black', 'gray'))),
    harbour=dict(foot='polished_blackstone_bricks', body='smooth_basalt', pier='waxed_oxidized_copper', back='nether_bricks', trim='polished_basalt[axis=y]', string='waxed_oxidized_cut_copper', roof='waxed_weathered_cut_copper', ridge='waxed_cut_copper', glass='light_blue_stained_glass_pane', floor='crimson_planks', door='crimson', awn=('light_blue_wool', 'white_wool'), T=dict(BASE, goods=['crimson_stem[axis=y]', 'dried_kelp_block', 'raw_copper_block', 'packed_mud'], loot='chests/shipwreck_supply', bed='light_blue', carpet=('light_blue', 'gray'))),
    homes=dict(foot='blackstone', body='nether_bricks', pier='polished_blackstone_bricks', back='crimson_planks', trim='polished_blackstone', string='waxed_cut_copper', roof='red_nether_bricks', ridge='waxed_cut_copper', glass='orange_stained_glass_pane', floor='crimson_planks', door='crimson', awn=('orange_wool', 'brown_wool'), T=dict(BASE)),
    embassy=dict(foot='polished_deepslate', body='quartz_bricks', pier='polished_blackstone', back='smooth_quartz', trim='chiseled_quartz_block', string='gold_block', roof='waxed_oxidized_cut_copper', ridge='gold_block', glass='white_stained_glass_pane', floor='dark_oak_planks', door='dark_oak', awn=('white_wool', 'yellow_wool'), T=dict(BASE, wood='dark_oak_planks', post='dark_oak_fence', seat='dark_oak_planks', carpet=('white', 'yellow'), loot='chests/stronghold_library', bed='white')),
)
KINDS = dict(market=['shop', 'home', 'bank', 'tavern'], forge=['forge', 'home', 'store', 'arms'], alchemy=['alchemy', 'study', 'home', 'store'], farms=['store', 'home', 'home', 'tavern'], camp=['arms', 'arms', 'hall', 'store'], harbour=['store', 'shop', 'home', 'tavern'], homes=['home', 'home', 'sleep', 'shop'], embassy=['hall', 'study', 'bank', 'sleep'])


def bays(n, want=5):
    """Where piers stand along a wall whose places run 0..n: evenly, the same from both ends."""
    m = max(1, round(n / want))
    if m % 2 == 0 and m > 1: m -= 1
    b = [round(n * i / m) for i in range(m + 1)]
    for i in range(len(b) // 2): b[-1 - i] = n - b[i]
    return b


def house(quarter, w, l, floors, roof, seed=0, bay=5, high=5, arcade=False, chimney=1, bow=False, rooms=None):
    """w along the street (odd), l deep; the front looks south, its middle at x 0, its line at z 0, the house behind it (z negative)."""
    P = STYLE[quarter]; d = D(seed); r = d.r; x0, x1, z0, z1 = -(w // 2), w // 2, -l + 1, 0; H = [high + 1] + [high] * (floors - 1); Y = [0]
    for h in H: Y.append(Y[-1] + h)
    top = Y[-1]; T = Rooms(d, P['T'], seed); foot, body, pier, back, trim, string = (P[k] for k in ('foot', 'body', 'pier', 'back', 'trim', 'string'))
    for i, y in enumerate(Y[:-1]):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = min(x - x0, x1 - x, z - z0, z1 - z)
                d.set(x, y, z, foot if e == 0 and i == 0 else body if e == 0 else P['floor'] if i or e else foot)
                for h in range(1, Y[i + 1] - y): d.set(x, y + h, z, 'air' if e else back)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): d.set(x, top, z, trim if min(x - x0, x1 - x, z - z0, z1 - z) == 0 else P['floor'])
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in (-3, -2, -1): d.set(x, y, z, foot)
    for f, n, at in d.side(x0, z0, x1, z1):                             # the outside, one block before the wall: piers, strings, hoods
        B = bays(n, bay)
        for i in range(floors):
            a, b = Y[i], Y[i + 1]
            for k in range(-1, n + 2):
                x, z = at(k, 1); p = k in B or k in (-1, n + 1)
                if i == 0: d.set(x, 0, z, foot); d.set(x, 1, z, foot if p else st(stone(foot), OPP[f])) if f != 'south' or p else None
                if p: d.box(x, a + (2 if i == 0 else 1), z, x, b - 1, z, pier)
                d.set(x, b, z, trim if i == floors - 1 else string if not p else trim)
                if i == floors - 1 and roof != 'step': d.set(x, b + 1, z, string if p or roof != 'flat' else sb(stone(trim))) if roof in ('flat', 'stack') else None
            for lo, hi in zip(B, B[1:]):
                m = (lo + hi) / 2
                for k in range(lo + 1, hi):
                    x, z = at(k, 1); q = abs(k - m); X, Z = at(k, 0)
                    d.set(x, b - 1, z, st(stone(trim), OPP[f] if False else f if False else OPP[f], 'top')) if (hi - lo) > 2 else None
                    if q <= 1 and hi - lo >= 4 or q <= .5:               # the window, back in its bay
                        for y in range(a + 2, b - 1 if q < 1 else b - 2): d.set(X, y, Z, P['glass'])
                        if i: d.set(x, a + 1, z, trap(P['door'], f, 'top', False) if (seed + i) % 2 else st(stone(trim), OPP[f], 'top'))
                if i == 0 and f != 'south' and hi - lo >= 4 and r.random() < .45:   # the hearth's grate on the street
                    k = round(m); X, Z = at(k, 0); x, z = at(k, 1)
                    for u in (-1, 0, 1): X, Z = at(k + u, 0); [d.set(X, y, Z, foot) for y in (1, 2, 3, 4) if y < b]; d.set(X, 1, Z, 'magma_block'); d.set(X, 2, Z, 'iron_bars'); q = at(k + u, 1); d.set(q[0], 1, q[1], 'iron_bars')
    # the way in
    B = bays(w - 1, bay); j = min(range(len(B) - 1), key=lambda i: abs((B[i] + B[i + 1]) / 2 - (w - 1) / 2)); m = x0 + round((B[j] + B[j + 1]) / 2); wide = B[j + 1] - B[j]
    for x in range(x0 + B[j] + 1, x0 + B[j + 1]):
        for y in range(1, H[0]): d.set(x, y, 0, trim if abs(x - m) == wide // 2 - 0 else foot); d.set(x, y, 1, 'air') if y < 4 else None
        d.set(x, 0, 1, string if x == m else foot)
    for y in (1, 2): d.set(m, y, 0, 'air')
    d.door(m, 1, 0, 'south', P['door']); d.set(m, 3, 0, P['T']['glow']); d.box(m - 1, 1, 0, m - 1, 4, 0, pier); d.box(m + 1, 1, 0, m + 1, 4, 0, pier); d.set(m, 4, 0, trim); d.set(m, 4, 1, st(stone(trim), 'north', 'top')); d.set(m - 1, 4, 1, trap(P['door'], 'south', 'top', False)); d.set(m + 1, 4, 1, trap(P['door'], 'south', 'top', False)); d.set(m - 1, 3, 1, lamp(True)); d.set(m + 1, 3, 1, lamp(True))
    T.keep |= {(m, y, -k) for y in (1, 2) for k in (1, 2, 3)} | {(m, 1, 1)}
    if arcade:                                                          # stalls under an awning on either hand of the door
        for lo, hi in zip(B, B[1:]):
            if x0 + lo <= m <= x0 + hi: continue
            for x in range(x0 + lo + 1, x0 + hi):
                d.set(x, 1, 0, foot); [d.set(x, y, 0, 'air') for y in (2, 3)]; d.set(x, 2, 0, r.choice(P['T']['goods'])) if r.random() < .5 else None; d.set(x, 4, 0, trim); d.set(x, 1, 1, sb(P['T']['wood'], 'top')); d.set(x, 4, 1, P['awn'][x % 2]); d.set(x, 3, 2, P['awn'][x % 2])
    # up: a flight along the back wall, on alternate hands
    for i in range(floors - 1 + (roof in ('flat', 'step', 'vault', 'stack'))):
        n = Y[i + 1] - Y[i]; z = z0 + 1; right = i % 2 == 0; s = x0 + 1 if right else x1 - 1; f = 'east' if right else 'west'; u = 1 if right else -1
        if w - 2 < n + 2: break
        for q in range(n):
            X = s + u * q; d.set(X, Y[i] + 1 + q, z, st(P['T']['wood'], f)); d.set(X, Y[i] + q, z, st(P['T']['wood'], OPP[f], 'top')) if q else None
            for h in range(1, 4): d.set(X, Y[i] + 1 + q + h, z, 'air') if Y[i] + 1 + q + h <= Y[i + 1] + 1 + (4 if i + 1 < floors else 0) and not (i + 1 == floors and Y[i] + 1 + q + h > top) else None
            T.keep |= {(X, y, zz) for y in range(Y[i] + 1, Y[i + 1] + 3) for zz in (z, z + 1)}
        T.keep |= {(s + u * n, Y[i + 1] + 1, z), (s + u * n, Y[i + 1] + 1, z + 1), (s - u * 0, Y[i] + 1, z + 1)}
    kinds = rooms or KINDS[quarter]
    for i in range(floors): T.fill(kinds[min(i, len(kinds) - 1)] if i < len(kinds) else r.choice(kinds), x0 + 1, z0 + 1, x1 - 1, z1 - 1, Y[i] + 1, Y[i + 1] - Y[i] - 1)
    ROOF[roof](d, P, T, x0, z0, x1, z1, top, r)
    for q in range(chimney): stackk(d, P, (x0 + 1 if q % 2 == 0 else x1 - 1), z0 - 1, top + (9 if roof in ('vault', 'hip') else 6) + 3 * q, r)
    if bow and floors > 1: bow_window(d, P, 0, Y[1], Y[min(floors, 3)], T)
    return d.done()


def stone(s): return s.partition('[')[0] if s.partition('[')[0] in OKST else 'polished_blackstone'


OKST = {'blackstone', 'polished_blackstone', 'polished_blackstone_bricks', 'nether_bricks', 'red_nether_bricks', 'deepslate_tiles', 'deepslate_bricks', 'polished_deepslate', 'waxed_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_exposed_cut_copper', 'waxed_weathered_cut_copper', 'crimson_planks', 'warped_planks', 'quartz_block', 'smooth_quartz', 'purpur_block', 'end_stone_bricks', 'dark_oak_planks'}


def bow_window(d, P, x, y0, y1, T):
    """A bay hung out over the street on corbels."""
    for a in (-2, -1, 0, 1, 2):
        for z in (1, 2, 3):
            if abs(a) + z > 4: continue
            e = abs(a) + z >= 4 or z == 3 or abs(a) == 2
            for y in range(y0, y1 + 1): d.set(x + a, y, z, P['trim'] if y in (y0, y1) else (P['pier'] if abs(a) == 2 or (abs(a) == 1 and z == 3 and False) else P['glass'] if y > y0 + 1 else P['body']) if e else 'air')
            d.set(x + a, y0 - 1, z, st(stone(P['trim']), 'north', 'top')) if z < 3 else None; d.set(x + a, y1 + 1, z, st(stone(P['roof']), 'north') if e else P['roof'])
    for y in range(y0 + 1, y1): [d.set(x + a, y, 0, 'air') for a in (-1, 0, 1)]
    d.set(x, y0 + 1, 2, 'air'); d.set(x, y1 - 1, 1, lamp(True)); d.set(x, y1 + 2, 1, P['string'])


def stackk(d, P, x, z, top, r):
    """A chimney up the back wall, its smoke over the roofs."""
    d.box(x - 1, 0, z - 1, x + 1, top - 5, z + 0, P['foot']); d.box(x, top - 4, z - 1, x, top, z, P['foot'])
    for y in range(3, top - 5, 6): d.box(x - 1, y, z - 1, x + 1, y, z - 1, P['string'])
    for a, b in ((-1, -1), (1, -1), (-1, 0), (1, 0)): d.set(x + a, top - 4, z + b, st(stone(P['foot']), 'east' if a < 0 else 'west'))
    d.set(x, top + 1, z, P['trim']); d.set(x, top + 1, z - 1, P['trim']); d.set(x, top + 1, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def r_vault(d, P, T, x0, z0, x1, z1, top, r):
    """A round vault over the house, its ends to the sides, on ribs; a round light in each gable."""
    c, q = (z0 + z1) / 2, (z1 - z0) / 2 + 1; h = int(q * .95) + 1
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            a = abs(z - c) / (q + .3); y = h * math.sqrt(max(0, 1 - a ** 2.3)); n = int(y); end = x in (x0, x1); rib = (x - x0) % 5 == 0 or x in (x0 - 1, x1 + 1)
            y2 = int(h * math.sqrt(max(0, 1 - min(1, (abs(z - c) + 1) / (q + .3)) ** 2.3))); lo = min(n, y2 + 1)
            for k in range(0, n + 1):
                if x in (x0 - 1, x1 + 1) and k < lo - 0: continue
                if k >= lo: b = P['ridge'] if abs(z - c) < 1 else P['trim'] if rib else P['roof']
                elif end: g = math.hypot(z - c, k - h * .42); b = P['glass'] if g < 1.7 else P['string'] if g < 2.8 else P['body']
                else: b = 'air' if k else None
                if b: d.set(x, top + k + (0 if k else 0), z, b)
    if x1 - x0 > 8 and h > 5: T.fill('store', x0 + 1, z0 + 3, x1 - 1, z1 - 2, top + 1, max(3, h - 3), busy=.4)


def r_hip(d, P, T, x0, z0, x1, z1, top, r):
    a = min(x1 - x0, z1 - z0) // 2 + 1
    for k in range(0, a + 1):
        for x in range(x0 - 1 + k, x1 + 2 - k):
            for z in range(z0 - 1 + k, z1 + 2 - k):
                e = [x - x0 + 1 - k, x1 + 1 - k - x, z - z0 + 1 - k, z1 + 1 - k - z]; m = min(e)
                if m == 0: d.set(x, top + 1 + k, z, st(stone(P['roof']), ('east', 'west', 'south', 'north')[e.index(0)])); d.set(x, top + k, z, P['trim'] if k == 0 else P['roof'])
                elif m == 1 and k: d.set(x, top + k, z, 'air')
    c = a
    for x in range(x0 - 1 + c, x1 + 2 - c):
        for z in range(z0 - 1 + c, z1 + 2 - c): d.set(x, top + 1 + c, z, P['ridge'])
    d.set((x0 + x1) // 2, top + 2 + c, (z0 + z1) // 2, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def r_flat(d, P, T, x0, z0, x1, z1, top, r):
    """A roof one lives on: a parapet, an awning, pots, a bench."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if min(x - x0, x1 - x, z - z0, z1 - z) == 0: d.set(x, top + 1, z, P['body']); d.set(x, top + 2, z, P['trim'] if (x + z) % 3 == 0 else sb(stone(P['trim'])))
    cx, cz = (x0 + x1) // 2, z1 - 3
    if x1 - x0 >= 8 and z1 - z0 >= 9:
        for a in (-2, 2):
            for b in (-1, 1): d.box(cx + a, top + 1, cz + b, cx + a, top + 3, cz + b, P['T']['post'])
        for a in range(-3, 4):
            for b in range(-2, 3): d.set(cx + a, top + 4, cz + b, P['awn'][a % 2])
        T.y, T.H = top + 1, 4; T.table(cx, cz, 1); T.set(cx, top + 3, cz, lamp(True))
        for x, z in ((x0 + 1, z1 - 1), (x1 - 1, z1 - 1), (x1 - 1, z0 + 2)): d.set(x, top + 1, z, P['T']['pot'])


def r_step(d, P, T, x0, z0, x1, z1, top, r):
    """Set back, another storey, set back again, and a small lantern: a house like a stair."""
    r_flat(d, P, T, x0, z0, x1, z1, top, r); a = 3
    if x1 - x0 < 10 or z1 - z0 < 10: return
    X0, X1, Z0, Z1 = x0 + a, x1 - a, z0 + 2, z1 - a - 1
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            e = min(x - X0, X1 - x, z - Z0, Z1 - z)
            for y in range(1, 6): d.set(x, top + y, z, (P['pier'] if e == 0 and (x in (X0, X1) and z in (Z0, Z1)) else P['glass'] if y in (2, 3) and (x + z) % 3 else P['body']) if e == 0 else 'air')
            d.set(x, top + 6, z, P['string'] if e == 0 else P['floor'])
            if e == 0: d.set(x, top + 7, z, sb(stone(P['trim'])))
    d.set((X0 + X1) // 2, top + 1, Z1, 'air'); d.door((X0 + X1) // 2, top + 1, Z1, 'south', P['door']); cx, cz = (X0 + X1) // 2, (Z0 + Z1) // 2; T.keep |= {(cx, top + 1, Z1 - 1), (cx, top + 1, Z1 - 2)}
    T.fill('study' if r.random() < .5 else 'sleep', X0 + 1, Z0 + 1, X1 - 1, Z1 - 1, top + 1, 5)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): d.box(cx + a, top + 7, cz + b, cx + a, top + 9, cz + b, wl(stone(P['trim'])) if stem(stone(P['trim'])) + '_wall' in ('polished_blackstone_wall', 'polished_blackstone_brick_wall', 'polished_deepslate_wall') else 'polished_blackstone_wall')
    d.set(cx, top + 7, cz, P['T']['glow'])
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): d.set(cx + a, top + 10, cz + b, sb(stone(P['roof'])) if (a or b) else P['ridge'])
    d.set(cx, top + 11, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')


def r_stack(d, P, T, x0, z0, x1, z1, top, r):
    """Louvres and pipes: a workshop's roof."""
    r_flat(d, P, T, x0, z0, x1, z1, top, r); c = (z0 + z1) // 2
    for x in range(x0 + 2, x1 - 1):
        for b in (-1, 0, 1): d.set(x, top + 1, c + b, 'magma_block' if b == 0 else P['pier']); d.set(x, top + 2, c + b, 'iron_bars' if b else 'air'); d.set(x, top + 3, c + b, P['roof'])
        d.set(x, top + 3, c - 2, st(stone(P['roof']), 'south')); d.set(x, top + 3, c + 2, st(stone(P['roof']), 'north')); d.set(x, top + 4, c, P['ridge'])
    for x in (x0 + 2, x1 - 2):
        for y in range(1, 9): d.set(x, top + y, z0 + 2, P['string'] if y % 4 == 0 else P['pier'])
        d.set(x, top + 9, z0 + 2, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


ROOF = dict(vault=r_vault, hip=r_hip, flat=r_flat, step=r_step, stack=r_stack)


if __name__ == '__main__':
    import os
    import sys
    from metro import City, look, table
    c = City('x', 160, 0, 200, 'blackstone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, 'polished_blackstone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    L = [('market', 17, 13, 3, 'vault', dict(arcade=True, bow=True)), ('market', 21, 15, 4, 'step', dict(arcade=True)), ('homes', 13, 11, 3, 'vault', {}), ('homes', 11, 11, 2, 'hip', {}), ('homes', 15, 13, 3, 'flat', dict(bow=True)), ('forge', 19, 15, 2, 'stack', dict(chimney=2)), ('alchemy', 15, 13, 4, 'hip', dict(bow=True)), ('farms', 17, 13, 2, 'vault', {}), ('camp', 23, 11, 2, 'step', {}), ('harbour', 19, 13, 3, 'vault', dict(arcade=True))]
    x = -100
    for i, (q, w, l, f, ro, k) in enumerate(L): c.draw('h%d' % i, house(q, w, l, f, ro, i + 3, **k)); c.stand('h%d' % i, x + w // 2, 20, 0); x += w + 4
    raw = '/tmp/ph.raw'; c.raw(raw, table()); look(raw, [(S + 'ph_a.png', (-95, 34, 58), (-45, 32, 0), 66, (1500, 760), 4), (S + 'ph_b.png', (70, 38, 58), (32, 32, 0), 66, (1500, 760), 4)], 'hell')
