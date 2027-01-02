"""The gaming floors of the city of play (r121, the user: "スロットとかもろもろのシステムも確認して　ジャックポットシティのままで色々改装して"). A hall is laid out in rooms without walls, thirty-two by thirty, with carpeted ways between: banks of machines,
each place with its seat, its glass to the neighbour and a canopy whose stone tells what a turn costs (green copper 10, gold 50, amethyst 250, weeping obsidian 1000); pits of tables behind a brass rail under their lamps; a basin with a tree; a bar.
Every house has a ceiling, woods and carpets of its own. What the game knows a machine by stays: an eye (reels) or a mouth (cards) with a lamp on its head; a table: cloth on planks."""
import math
import random

import numpy as np

from kit3 import D, ax, lamp, sb, st, trap

WARM, COOL, PINK, GREEN, AMBER, ROSY = 'ochre_froglight[axis=y]', 'sea_lantern', 'pearlescent_froglight[axis=y]', 'verdant_froglight[axis=y]', 'shroomlight', 'redstone_lamp[lit=true]'
leaf = lambda k: '%s_leaves[distance=7,persistent=true,waterlogged=false]' % k
# what a turn costs: the canopy, its lip, the back of the bank, the light on the machine's head
RATE = {10: ('waxed_oxidized_cut_copper', 'warped', 'cyan_terracotta', GREEN), 50: ('gold_block', 'birch', 'yellow_terracotta', WARM), 250: ('amethyst_block', 'crimson', 'purple_terracotta', PINK), 1000: ('crying_obsidian', 'dark_oak', 'black_concrete', ROSY)}
TX, TZ, WAY = 32, 30, 4


def bank(n, rate, wood, k=0):
    """n places on each side, back to back; 2n + 3 long, 5 deep."""
    d = D(k); cap, lip, back, light = RATE[rate]; W = 2 * n + 1
    for x in range(W):
        for z, f, s in ((1, 'north', 0), (3, 'south', 4)):
            if x % 2 == 0: d.set(x, 1, z, 'polished_blackstone_bricks'); d.set(x, 2, z, 'glass'); d.set(x, 3, z, 'glass')
            else:
                d.set(x, 1, z, 'chiseled_polished_blackstone'); eye = (x // 2 + (z > 2)) % 3 != 2; d.set(x, 2, z, 'observer[facing=%s,powered=false]' % f if eye else 'dispenser[facing=%s,triggered=false]' % f); d.set(x, 3, z, light)
                d.set(x, 1, s, st(wood, f))
            d.set(x, 4, z, cap); d.set(x, 4, s, trap(lip, {'north': 'south', 'south': 'north'}[f], 'bottom', False))
        d.box(x, 1, 2, x, 3, 2, back); d.set(x, 4, 2, cap); d.set(x, 5, 2, light if x % 4 == 1 else cap if x % 2 else sb('smooth_quartz')); x % 4 == 1 and d.set(x, 6, 2, sb('smooth_quartz'))
    for x in (-1, W):                                                   # the heads of the bank: a pillar, a green thing, a lamp
        d.box(x, 1, 2, x, 4, 2, 'quartz_pillar[axis=y]'); d.set(x, 5, 2, light)
        for z in (1, 3): d.set(x, 1, z, 'polished_blackstone'); d.set(x, 2, z, 'potted_fern' if (x + z) % 4 else 'potted_bamboo')
    return d.done()


def table(wood, kind, k=0):
    """One table with its seats and its lamp on a chain: kind 0 the wheel, 1 cards, 2 dice. 7 by 7."""
    d = D(k)
    for x in range(1, 6):
        for z in range(2, 5):
            d.set(x, 1, z, wood + '_planks'); d.set(x, 2, z, 'green_carpet' if kind != 0 or x < 3 else 'red_carpet' if (x + z) % 2 == 0 else 'black_carpet')
    if kind == 0: d.set(2, 2, 3, 'heavy_weighted_pressure_plate[power=0]')
    for x in (1, 3, 5): d.set(x, 1, 6, st(wood, 'south'))
    for x in (2, 4): d.set(x, 1, 0, st(wood, 'north'))
    d.set(0, 1, 3, st(wood, 'west')); d.set(6, 1, 3, st(wood, 'east')) if kind else None
    return d.done()


def shade(wood, h, glow, top):
    """The lamp over a table: a wide shade on two chains, from the ceiling (top) down to h."""
    d = D()
    for x in range(-2, 3):
        for z in range(-1, 2): d.set(x, h, z, glow if abs(x) < 2 and z == 0 else wood + '_planks')
        d.set(x, h, -2, trap(wood, 'north')); d.set(x, h, 2, trap(wood, 'south'))
    for z in range(-1, 2): d.set(-3, h, z, trap(wood, 'west')); d.set(3, h, z, trap(wood, 'east'))
    for x in (-1, 1): [d.set(x, y, 0, 'chain[axis=y,waterlogged=false]') for y in range(h + 1, top)]
    return d.done()


def rail(w, l, wood):
    """A brass rail round a pit, open in the middle of each side."""
    d = D()
    for x in range(w):
        for z in range(l):
            e = x in (0, w - 1) or z in (0, l - 1)
            if e and not (abs(x - w // 2) < 3 and z in (0, l - 1)) and not (abs(z - l // 2) < 3 and x in (0, w - 1)):
                post = (x in (0, w - 1) and z in (0, l - 1)) or (x + z) % 6 == 0; d.set(x, 1, z, 'gold_block' if post else wood + '_fence'); post and d.set(x, 2, z, lamp())
    return d.done()


def garden(kind, k=0):
    """A round basin, water over stones, a tree out of it, seats about it. 21 across."""
    d = D(k); r = random.Random(k); L, W = [('flowering_azalea', 'oak'), ('cherry', 'cherry'), ('jungle', 'jungle'), ('azalea', 'mangrove')][kind % 4]
    for x in range(-10, 11):
        for z in range(-10, 11):
            q = math.hypot(x, z)
            if q < 6.4: d.set(x, 0, z, COOL if (x * 3 + z * 5) % 7 == 0 else 'prismarine_bricks'); d.set(x, 1, z, 'water[level=0]')
            elif q < 7.5: d.set(x, 1, z, 'smooth_quartz'); (x * 2 + z) % 5 == 0 and d.set(x, 2, z, leaf(L))
            elif 8.6 < q < 9.6 and min(abs(x), abs(z)) > 2: d.set(x, 1, z, st('crimson', 'east' if abs(x) > abs(z) and x > 0 else 'west' if abs(x) > abs(z) else 'south' if z > 0 else 'north'))
    for (x, z, h) in ((0, 0, 4), (1, 0, 3), (0, 1, 3), (-1, 0, 3), (0, -1, 2), (1, 1, 2), (-1, -1, 2), (2, 0, 1), (-2, 1, 1), (0, 2, 1)): d.box(x, 1, z, x, h, z, 'mossy_cobblestone' if (x + z + h) % 2 else 'stone')
    for y in range(4, 8): d.set(0, y, 0, ax(W + '_log', 'y'))
    for (cx, cy, cz, R) in ((0, 8, 0, 3.4), (2, 7, 1, 2.3), (-2, 7, -1, 2.4), (1, 7, -3, 2.0)):
        for x in range(-4, 5):
            for y in range(-2, 3):
                for z in range(-4, 5):
                    if math.sqrt(x * x + (y * 1.7) ** 2 + z * z) <= R and r.random() < .93 and d.get(cx + x, cy + y, cz + z) is None: d.set(cx + x, cy + y, cz + z, leaf(L) if r.random() > .06 else AMBER)
    for (x, z) in ((3, 0), (-2, 2), (0, -3)): d.set(x, 3, z, 'water[level=0]') if False else None
    return d.done()


def bar(wood, glow, k=0):
    """A counter bent round its shelves, stools before it, lanterns over it. 19 by 9."""
    d = D(k); r = random.Random(k); P = wood + '_planks'
    for x in range(19):
        d.set(x, 1, 2, P); d.set(x, 2, 2, sb('polished_blackstone')) if x % 6 != 3 else d.set(x, 2, 2, 'lantern[hanging=false,waterlogged=false]')
        x % 2 == 0 and d.set(x, 1, 0, st(wood, 'north')); d.box(x, 1, 6, x, 5, 6, P); d.set(x, 6, 6, sb(wood))
        for y in (1, 2, 3, 4):
            q = r.random(); d.set(x, y, 5, P if x % 6 == 0 else 'barrel[facing=north,open=false]' if y == 1 else glow if x % 6 == 3 and y == 3 else ('potted_red_tulip', 'candle[candles=3,lit=true,waterlogged=false]', 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]', 'decorated_pot[cracked=false,facing=north,waterlogged=false]')[int(q * 4)] if y % 2 == 0 else sb(wood, 'top'))
        d.set(x, 5, 5, sb(wood, 'top'))
    for x in (0, 18): [d.set(x, 1, z, P) for z in (3, 4)]; d.set(x, 2, 3, sb('polished_blackstone'))
    return d.done()


def sofa(c, wood):
    """Low seats about a low table. 7 by 7."""
    d = D()
    for i in range(1, 6): d.set(i, 1, 0, st(c, 'north')); d.set(i, 1, 6, st(c, 'south')); d.set(0, 1, i, st(c, 'west')) if i != 3 else None; d.set(6, 1, i, st(c, 'east')) if i != 3 else None
    d.set(3, 1, 3, sb(wood, 'top')); d.set(2, 1, 3, sb(wood, 'top')); d.set(4, 1, 3, sb(wood, 'top')); d.set(3, 2, 3, 'candle[candles=3,lit=true,waterlogged=false]'); return d.done()


# ------------------------------------------------------------------------------------------------ ceilings, each another
def ceiling(V, M, I, d, y, h, style, wood, glow, gold):
    x, z = V.xi, V.zi; P = wood + '_planks'; V.lay(y + h, M, 'smooth_quartz' if style not in (3, 6) else 'black_concrete')
    if style == 0:                                                      # ribs of wood close together, light lying between them
        V.lay(y + h, I, P); V.lay(y + h - 1, I & (x % 3 == 0), ax('stripped_%s' % {'crimson': 'crimson_stem', 'warped': 'warped_stem'}.get(wood, wood + '_log'), 'z')); V.lay(y + h, I & (x % 3 == 1) & (z % 7 == 3), glow); V.lay(y + h - 2, I & (z % 14 == 0) & (d > 3), ax('stripped_%s' % {'crimson': 'crimson_stem', 'warped': 'warped_stem'}.get(wood, wood + '_log'), 'x'))
    elif style == 1:                                                    # coffers, a light in each, gold where the beams cross
        V.lay(y + h, I, 'smooth_quartz'); b = (x % 8 == 0) | (z % 8 == 0); V.lay(y + h - 1, I & b, P); V.lay(y + h - 1, I & (x % 8 == 0) & (z % 8 == 0), gold); V.lay(y + h, I & (x % 8 == 4) & (z % 8 == 4), glow); V.lay(y + h - 1, I & (x % 8 == 4) & (z % 8 == 4) & (d > 3), 'end_rod[facing=down]')
    elif style == 2:                                                    # a long swell of boards, a seam of light in every trough
        w = np.sin(x * 2 * math.pi / 24) * 1.5 + np.sin(z * 2 * math.pi / 60) * .8; lv = np.clip(np.rint(w + 1), 0, 3).astype(int)
        for k in range(1, 4): V.lay(y + h - k, I & (lv >= k) & (d > 2), P if k > 1 else 'birch_planks')
        V.lay(y + h, I & (lv == 0) & (x % 24 == 18), glow); V.lay(y + h, I & (lv == 0) & (x % 24 != 18), 'white_concrete')
    elif style in (3, 6):                                               # a night sky, near stars and far ones
        s = (x * 7919 + z * 104729 + x * z * 31) % 97; V.lay(y + h, I & (s < 3), COOL); V.lay(y + h, I & (s == 50), glow); V.lay(y + h - 1, I & (s == 50) & (d > 3), 'end_rod[facing=down]'); V.lay(y + h, I & np.isin(s, (20, 21, 22)), 'blue_concrete')
    elif style == 4:                                                    # vaults side by side, a gilt rib between
        a = np.abs((x % 16) - 8); 
        for k in range(1, 5): V.lay(y + h - k, I & (a >= 8 - (k == 1) * 3 - (k == 2) * 1) & (k < 3) | I & (a == 8), 'chiseled_quartz_block' if k < 4 else gold)
        V.lay(y + h, I & (a == 0) & (z % 6 < 2), glow); V.lay(y + h, I & (z % 12 == 0), gold)
    elif style == 5:                                                    # a trellis with green hanging through it
        V.lay(y + h, I, 'green_concrete'); V.lay(y + h - 1, I & ((x % 5 == 0) | (z % 5 == 0)), P); s = (x * 31 + z * 17 + x * z) % 23; V.lay(y + h - 1, I & (x % 5 != 0) & (z % 5 != 0) & (s < 9), leaf('azalea')); V.lay(y + h - 1, I & (x % 5 == 2) & (z % 5 == 2) & ((x // 5 + z // 5) % 2 == 1), glow); V.lay(y + h - 2, I & (s == 4) & (x % 5 != 0) & (z % 5 != 0) & (d > 3), leaf('flowering_azalea'))


# ------------------------------------------------------------------------------------------------ the floor
def lay(V, M, d, y, h, carpets, wood, glow, gold, keep, style, seed):
    """-> nothing; the floor of a hall, its things and its ceiling. d: how deep each place lies within the hall."""
    r = random.Random(seed); I = M & (d > 2); x, z = V.xi, V.zi; free = I & (d > 4)
    if keep is not None: free = free & ~keep
    for q in range(1, h): V.lay(y + q, I, 'air')
    X, Z = x % TX, z % TZ; wx, wz = X < WAY, Z < WAY; way = wx | wz
    tile = [('polished_andesite', 'smooth_quartz'), ('polished_blackstone', 'polished_deepslate'), ('polished_granite', 'smooth_sandstone'), ('dark_prismarine', 'prismarine_bricks')][seed % 4]; V.lay(y, I, tile[0]); V.lay(y, I & ((x // 2 + z // 2) % 2 == 0), tile[1])
    V.lay(y, I & way, 'polished_blackstone'); V.lay(y + 1, I & way, carpets[0] + '_carpet'); mid = wx & (X == WAY // 2) | wz & (Z == WAY // 2) & ~wx; V.lay(y + 1, I & mid, carpets[1] + '_carpet'); edge = (X == WAY) | (X == TX - 1) | (Z == WAY) | (Z == TZ - 1); V.lay(y, I & edge & ~way, gold)
    ceiling(V, M, I, d, y, h, style, wood, glow, gold)

    def put(u, ox, oz, strict=True, what=None):
        """One thing, if all of its ground is free."""
        S = {(a, c) for (a, b, c) in u.c}; ok = lambda a, c: 0 <= oz + c - V.z0 < V.d and 0 <= ox + a - V.x0 < V.w and (free if what is None else what)[oz + c - V.z0, ox + a - V.x0]
        if strict and not all(ok(a, c) for a, c in S): return False
        for (a, b, c), s in u.c.items():
            if 0 <= y + b - V.y0 < V.h and b < h and (strict or ok(a, c)): V.set(ox + a, y + b, oz + c, s)
        for a, c in S:
            if ok(a, c): used[oz + c - V.z0, ox + a - V.x0] = True
        return True

    used = np.zeros_like(M); tiles = [(i, j) for j in range((V.z0) // TZ - 1, (V.z0 + V.d) // TZ + 1) for i in range(V.x0 // TX - 1, (V.x0 + V.w) // TX + 1)]
    live = [(i, j) for i, j in tiles if (lambda a, b: 0 <= b < V.d and 0 <= a < V.w and free[b, a])(i * TX + 18 - V.x0, j * TZ + 17 - V.z0)]; mid_ = sorted(live, key=lambda t: abs(t[0] * TX + 18 - (V.x0 + V.w / 2)) + abs(t[1] * TZ + 17 - (V.z0 + V.d / 2)))
    kinds = {}
    if len(live) > 3: kinds[mid_[0]] = 'garden'
    if len(live) > 5: kinds[mid_[-1]] = 'vip'; kinds[mid_[len(mid_) // 2]] = 'bar'
    if len(live) > 9: kinds[mid_[len(mid_) // 2 + 3]] = 'bar'
    n = 0
    for (i, j) in tiles:
        ox, oz = i * TX + WAY, j * TZ + WAY; k = kinds.get((i, j)) or ('slots' if (i + j * 2 + seed) % 3 else 'tables'); n += 1; A, B = TX - WAY, TZ - WAY
        if k in ('slots', 'vip'):
            rates = [1000, 1000, 250] if k == 'vip' else r.choice([[10, 10, 50], [10, 50, 10], [50, 10, 10], [10, 50, 250], [50, 50, 10]])
            for q in range(3):                                          # three banks; a shorter one where the hall ends
                for m, dx in ((12, 1), (8, 1), (8, 9), (5, 1), (5, 8), (5, 15), (3, 1), (3, 12), (3, 19)):
                    if put(bank(m, rates[q], 'crimson' if k == 'vip' else wood, n * 3 + q), ox + 1 + dx, oz + 1 + q * 9): break
            V.lay(y + 1, free & ~used & (x >= ox) & (x < ox + A) & (z >= oz) & (z < oz + B) & np.isin((z - oz - 1) % 9, (5, 6, 7, 8)), ('black' if k == 'vip' else carpets[0]) + '_carpet')
            V.lay(y + 1, free & ~used & (x >= ox) & (x < ox + A) & (z >= oz + 1) & (z < oz + B) & ((z - oz - 1) % 9 == 6) & (x % 2 == 0), carpets[1] + '_carpet') if k != 'vip' else None
        elif k == 'tables':
            V.lay(y + 1, free & (x >= ox + 1) & (x < ox + A - 1) & (z >= oz + 1) & (z < oz + B - 1), carpets[1] + '_carpet'); rr = rail(A - 2, B - 2, wood); put(rr, ox + 1, oz + 1, False)
            for a, b in ((3, 3), (11, 3), (19, 3), (3, 15), (11, 15), (19, 15)):
                t = (a // 8 + b // 12 + n) % 3
                if put(table(wood, t, n), ox + a, oz + b): put(shade(wood, 5, glow, h - 1), ox + a + 3, oz + b + 3, False, M)
        elif k == 'garden':
            V.lay(y + 1, free & (x >= ox) & (x < ox + A) & (z >= oz) & (z < oz + B) & ((x - ox - 14) ** 2 + (z - oz - 13) ** 2 < 150), carpets[1] + '_carpet'); put(garden(seed, seed), ox + 14, oz + 13, False)
            for a, b in ((0, 0), (21, 0), (0, 19), (21, 19)): put(sofa('crimson' if seed % 2 else 'warped', wood), ox + a, oz + b)
        else:
            put(bar(wood, glow, n), ox + 4, oz + 2); [put(sofa('crimson', wood), ox + a, oz + 12) for a in (1, 11, 21)]; V.lay(y + 1, free & ~used & (x >= ox) & (x < ox + A) & (z >= oz + 10) & (z < oz + B), carpets[1] + '_carpet')
    # columns where the ways cross, gilt at head and foot
    for (i, j) in tiles:
        for a, b in ((0, 0), (3, 0), (0, 3), (3, 3)) if False else ((-1, -1), (4, -1), (-1, 4), (4, 4)):
            X0, Z0 = i * TX + a, j * TZ + b
            if 0 <= Z0 - V.z0 < V.d and 0 <= X0 - V.x0 < V.w and free[Z0 - V.z0, X0 - V.x0] and not used[Z0 - V.z0, X0 - V.x0]:
                for q in range(1, h): V.set(X0, y + q, Z0, gold if q in (1, h - 1) else 'quartz_pillar[axis=y]')
