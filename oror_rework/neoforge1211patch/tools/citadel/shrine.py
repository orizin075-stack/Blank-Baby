"""shrine.py: a god's holy ground with its trials (r113; the user: "絶妙にダサい", "たどり着くまでの試練が欲しい").

79 x 118 x 79, the ground's top layer at y 44, the front to the south (+z):
  a forecourt; a great stair up the front of a terrace sixteen high, and over it the gate, shut from the start for all to see;
  in the terrace, west and east of the stair, a hall each with a trial; behind them a chamber and a way down to the great
  hall under it all, where the third trial, the guardian, waits; when all three are done the gate opens and one walks up the
  stair to the court under the sky: the seal in its middle, over it the god itself in stone, forty blocks high (statue.py).
Walls are built as a relief (how far each spot stands out: plinth, piers, niches, cornice) and coloured from dark to light
with patches of weather, never one flat block. shrines.py says how each god's is made; god_shrines.py builds them."""
import math
import random

import statue
from stage_kit import AIR, B, DIRS, OPP, S, lantern, slab, stair

W, H, D = 79, 118, 79
C, G, PH = 39, 44, 16
P = G + PH                                   # the court's floor
AZ, R = 32, 18                               # the court's middle (z) and radius
X0, X1, Z0, Z1 = 9, 69, 5, 57                # the terrace


class Grid:
    def __init__(self, seed=0):
        self.c, self.be, self.ents, self.marks = {}, {}, [], []
        self.rng = random.Random(seed)
        self.seed = seed

    def set(self, x, y, z, st, be=None):
        x, y, z = int(round(x)), int(round(y)), int(round(z))
        if 0 <= x < W and 0 <= y < H and 0 <= z < D:
            self.c[(x, y, z)] = B(st)
            if be is not None:
                self.be[(x, y, z)] = be
            else:
                self.be.pop((x, y, z), None)

    def get(self, x, y, z):
        return self.c.get((int(round(x)), int(round(y)), int(round(z))))

    def solid(self, x, y, z):
        s = self.get(x, y, z)
        return s is not None and s != AIR

    def cut(self, x0, y0, z0, x1, y1, z1):
        for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1):
            for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
                for z in range(int(min(z0, z1)), int(max(z0, z1)) + 1):
                    self.set(x, y, z, AIR)

    def drop(self, x, y, z):
        self.c.pop((x, y, z), None); self.be.pop((x, y, z), None)


# ------------------------------------------------------------------------------------------------ noise and tones
def _h(ix, iy, iz, s):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise(x, y, z, s=0):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    u, v, w = x - ix, y - iy, z - iz
    u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
    a = 0
    for i, fu in ((0, 1 - u), (1, u)):
        for j, fv in ((0, 1 - v), (1, v)):
            for k, fw in ((0, 1 - w), (1, w)):
                a += fu * fv * fw * _h(ix + i, iy + j, iz + k, s)
    return a


def fbm(x, y, z, s=0):
    return (noise(x, y, z, s) + .5 * noise(x * 2.1, y * 2.1, z * 2.1, s + 1) + .25 * noise(x * 4.3, y * 4.3, z * 4.3, s + 2)) / 1.75


# each: from dark to light; trim, its stairs, slab, wall; what lights it; the accent
STONES = {
    'marble': dict(r=('polished_andesite', 'andesite', 'diorite', 'polished_diorite', 'calcite', 'quartz_bricks', 'smooth_quartz'), t='quartz_bricks', pil='quartz_pillar[axis=y]', st='smooth_quartz_stairs', sl='smooth_quartz_slab', wa='diorite_wall', deep='stone_bricks'),
    'stone': dict(r=('cobbled_deepslate', 'tuff', 'cobblestone', 'stone_bricks', 'stone', 'andesite'), t='stone_bricks', pil='polished_andesite', st='stone_brick_stairs', sl='stone_brick_slab', wa='stone_brick_wall', deep='deepslate_bricks'),
    'moss': dict(r=('cobbled_deepslate', 'mossy_cobblestone', 'mossy_stone_bricks', 'stone_bricks', 'tuff_bricks', 'mossy_stone_bricks'), t='mossy_stone_bricks', pil='chiseled_tuff_bricks', st='mossy_stone_brick_stairs', sl='mossy_stone_brick_slab', wa='mossy_stone_brick_wall', deep='deepslate_bricks'),
    'night': dict(r=('blackstone', 'polished_blackstone_bricks', 'deepslate_tiles', 'deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate'), t='polished_blackstone_bricks', pil='polished_basalt[axis=y]', st='polished_blackstone_brick_stairs', sl='polished_blackstone_brick_slab', wa='polished_blackstone_brick_wall', deep='blackstone'),
    'slate': dict(r=('deepslate_tiles', 'deepslate_bricks', 'cobbled_deepslate', 'polished_deepslate', 'tuff_bricks', 'polished_tuff'), t='deepslate_bricks', pil='chiseled_deepslate', st='deepslate_brick_stairs', sl='deepslate_brick_slab', wa='deepslate_brick_wall', deep='deepslate_tiles'),
    'sand': dict(r=('packed_mud', 'mud_bricks', 'cut_sandstone', 'smooth_sandstone', 'sandstone', 'end_stone_bricks'), t='cut_sandstone', pil='chiseled_sandstone', st='smooth_sandstone_stairs', sl='smooth_sandstone_slab', wa='sandstone_wall', deep='mud_bricks'),
    'red': dict(r=('brown_terracotta', 'red_terracotta', 'red_sandstone', 'cut_red_sandstone', 'smooth_red_sandstone', 'granite'), t='cut_red_sandstone', pil='chiseled_red_sandstone', st='smooth_red_sandstone_stairs', sl='smooth_red_sandstone_slab', wa='red_sandstone_wall', deep='brown_terracotta'),
    'blood': dict(r=('blackstone', 'nether_bricks', 'red_nether_bricks', 'nether_bricks', 'cracked_nether_bricks', 'red_nether_bricks'), t='red_nether_bricks', pil='chiseled_nether_bricks', st='red_nether_brick_stairs', sl='red_nether_brick_slab', wa='red_nether_brick_wall', deep='blackstone'),
    'sea': dict(r=('dark_prismarine', 'prismarine_bricks', 'oxidized_cut_copper', 'prismarine', 'prismarine_bricks', 'light_gray_glazed_terracotta' and 'prismarine'), t='dark_prismarine', pil='dark_prismarine', st='dark_prismarine_stairs', sl='dark_prismarine_slab', wa='prismarine_wall', deep='dark_prismarine'),
    'ice': dict(r=('polished_andesite', 'light_blue_terracotta' and 'diorite', 'polished_diorite', 'calcite', 'snow_block', 'snow_block'), t='polished_diorite', pil='quartz_pillar[axis=y]', st='polished_diorite_stairs', sl='polished_diorite_slab', wa='diorite_wall', deep='blue_ice'),
    'brick': dict(r=('polished_blackstone_bricks', 'brown_terracotta', 'bricks', 'bricks', 'granite', 'polished_granite'), t='polished_granite', pil='waxed_cut_copper', st='brick_stairs', sl='brick_slab', wa='brick_wall', deep='deepslate_bricks'),
    'copper': dict(r=('polished_deepslate', 'tuff_bricks', 'waxed_exposed_cut_copper', 'waxed_cut_copper', 'waxed_exposed_copper', 'polished_tuff'), t='waxed_cut_copper', pil='waxed_chiseled_copper', st='waxed_cut_copper_stairs', sl='waxed_cut_copper_slab', wa='tuff_brick_wall', deep='deepslate_tiles'),
    'patina': dict(r=('polished_deepslate', 'tuff_bricks', 'waxed_weathered_cut_copper', 'waxed_oxidized_cut_copper', 'polished_tuff', 'waxed_oxidized_copper'), t='waxed_oxidized_cut_copper', pil='waxed_oxidized_chiseled_copper', st='waxed_oxidized_cut_copper_stairs', sl='waxed_oxidized_cut_copper_slab', wa='tuff_brick_wall', deep='deepslate_tiles'),
    'purple': dict(r=('blackstone', 'deepslate_tiles', 'purple_terracotta', 'purpur_block', 'purpur_block', 'magenta_terracotta'), t='purpur_pillar[axis=y]', pil='purpur_pillar[axis=y]', st='purpur_stairs', sl='purpur_slab', wa='deepslate_tile_wall', deep='crying_obsidian'),
    'gold': dict(r=('brown_terracotta', 'yellow_terracotta', 'raw_gold_block', 'cut_sandstone', 'gold_block', 'smooth_sandstone'), t='gold_block', pil='gold_block', st='smooth_sandstone_stairs', sl='smooth_sandstone_slab', wa='sandstone_wall', deep='brown_terracotta'),
    'wood': dict(r=('dark_oak_log[axis=y]', 'dark_oak_planks', 'spruce_log[axis=y]', 'spruce_planks', 'stripped_spruce_log[axis=y]', 'oak_planks'), t='stripped_dark_oak_log[axis=y]', pil='stripped_spruce_log[axis=y]', st='spruce_stairs', sl='spruce_slab', wa='cobblestone_wall', deep='dark_oak_planks'),
    'mud': dict(r=('mud', 'packed_mud', 'brown_terracotta', 'mud_bricks', 'packed_mud', 'terracotta'), t='mud_bricks', pil='muddy_mangrove_roots[axis=y]', st='mud_brick_stairs', sl='mud_brick_slab', wa='mud_brick_wall', deep='packed_mud'),
    'plaster': dict(r=('light_gray_terracotta', 'white_terracotta', 'calcite', 'white_concrete', 'smooth_quartz', 'white_concrete'), t='stripped_dark_oak_log[axis=y]', pil='stripped_dark_oak_log[axis=y]', st='dark_oak_stairs', sl='dark_oak_slab', wa='cobbled_deepslate_wall', deep='deepslate_tiles'),
    'coral': dict(r=('tube_coral_block' and 'dark_prismarine', 'prismarine', 'brain_coral_block', 'bubble_coral_block', 'horn_coral_block' and 'prismarine_bricks', 'calcite'), t='prismarine_bricks', pil='sea_lantern', st='prismarine_brick_stairs', sl='prismarine_brick_slab', wa='prismarine_wall', deep='dark_prismarine'),
    'pink': dict(r=('pink_terracotta', 'cherry_planks', 'white_terracotta', 'pink_terracotta', 'calcite', 'cherry_planks'), t='stripped_cherry_log[axis=y]', pil='stripped_cherry_log[axis=y]', st='cherry_stairs', sl='cherry_slab', wa='diorite_wall', deep='polished_andesite'),
    'bone': dict(r=('soul_soil', 'tuff', 'bone_block[axis=y]', 'calcite', 'bone_block[axis=x]', 'smooth_quartz'), t='bone_block[axis=y]', pil='bone_block[axis=y]', st='smooth_quartz_stairs', sl='smooth_quartz_slab', wa='diorite_wall', deep='soul_soil'),
}


def tone(g, T, x, y, z, t):
    r = T['r']
    v = t * (len(r) - 1) + (fbm(x / 6.0, y / 5.0, z / 6.0, g.seed) - .5) * 3.0 + (g.rng.random() - .5) * .55
    return r[int(min(len(r) - 1, max(0, round(v))))]


# ------------------------------------------------------------------------------------------------ the terrace's relief
def relief(style, u, n, y, corner, T):
    """How far the wall stands out at u of n along a side, y over the ground; and what of ('w' wall, 't' trim, 'd' dark, 'l' light, 'p' pier)."""
    m = u - n / 2.0
    top = PH
    if style == 'classic':
        k = abs((m + 3.5) % 7 - 3.5)
        if y < 2: return 3, 't' if y == 1 else 'w'
        if y < 3: return 2, 'w'
        if y >= top - 1: return 3, 't'
        if y >= top - 3: return 2, 'w' if y == top - 3 else 't'
        if k <= .6: return (2 if y in (3, top - 4) else 1), 'p'
        if k <= 1.1: return 1 if y in (3, top - 4) else 0, 'w'
        a = top - 6 - (1 if k < 2.2 else 0)
        return (-1, 'd') if 4 <= y < a + (3.5 - k) * -0 and k > 1.6 else (0, 'w')
    if style == 'batter':
        b = (top - y) * .3
        k = abs((m + 4) % 8 - 4)
        if y >= top - 1: return 2, 't'
        if y == top - 2: return 1, 't'
        if y in (5, 10): return b + 1, 't'
        return (b + (1 if k <= 1.2 else 0), 'p' if k < .6 else 'w')
    if style == 'gothic':
        k = abs((m + 4) % 8 - 4)
        step = 4 if y < 5 else 3 if y < 9 else 2 if y < 13 else 1
        if y < 2: return max(2, step if k <= 1 else 2), 't'
        if k <= 1: return step, 'p' if k < .6 else 'w'
        if y == top - 1: return 2, 't'
        if y in (3, top - 3): return 1, 't'
        lancet = 11 - max(0, (abs(k - 4) - .5)) * 2.0
        if abs(k - 4) <= 1.6 and 4 <= y <= lancet: return -1, 'l' if abs(k - 4) < 1.1 else 'd'
        return 0, 'w'
    if style == 'ishi':
        f = (top - y) / top
        if y > top - 4: return (1 if y == top - 3 else 0), 'W'
        return 6 * f ** 2.0 + (.8 if y == top - 4 else 0), 'w'
    if style == 'crag':
        return None, 'w'
    if style == 'maya':
        tier = y // 4; q = y % 4
        out = (3 - tier) * 2
        k = int(m + 100) % 6
        if q == 3: return out + 1, 't'
        return out + (0 if k in (0, 1, 2) and q in (1,) else (.5 if False else 0)), 'd' if q == 1 and k in (0, 1) else 'w'
    if style == 'fort':
        k = abs((m + 5) % 10 - 5)
        if y < 3: return 3 - y * .6, 'w'
        if y >= top - 2: return 3, 't' if y == top - 2 else 'w'
        if y == top - 3: return (2 if int(m + 100) % 2 else 1), 't'
        if y == 8: return 1, 't'
        if k < .8 and 4 <= y <= 6: return -1, 'd'
        return 0, 'w'
    if style == 'works':
        k = (m + 100) % 9
        if y < 2: return 2, 't'
        if y >= top - 1: return 2, 't'
        if k < 1.4: return 2 if y not in (6, 12) else 3, 'p'
        if y == 9: return 2, 'c'
        if 3 < k < 7 and 4 <= y <= 7: return -1, 'l'
        if 3 < k < 7 and y in (3, 8): return 1, 't'
        return 0, 'w'
    if style == 'roots':
        a = 2.2 + 2.2 * math.sin(m * .55 + 1.7 * math.sin(m * .13) + y * .06) + (top - y) * .16
        return max(0, a), 'p' if a > 3.2 else 'w'
    if style == 'shard':
        k = (m + 100 + y * .25) % 9
        a = min(k, 9 - k)
        return a * .8 + (top - y) * .12, 'w' if a < 3.4 else 't'
    if style == 'ribs':
        k = abs((m + 3) % 6 - 3)
        b = 3.4 * math.sin(math.pi * min(1, (y + 3) / (top + 4))) if k < 1 else .2
        return b, 'p' if k < 1 else 'w'
    if style == 'temple':                    # white terrace, red wall, a balustrade
        k = abs((m + 3) % 6 - 3)
        if y < 5: return (4 if y < 1 else 3 if y < 4 else 4), 't' if y in (0, 4) else 'w'
        if y == top - 1: return 2, 't'
        if y == top - 2: return 1, 't'
        if k < .8: return 1, 'p'
        return 0, 'R'
    return 0, 'w'


def material(g, T, T2, kind, x, y, z, t, glass):
    if kind == 'w': return tone(g, T, x, y, z, t)
    if kind == 't': return T['t']
    if kind == 'p': return T['pil']
    if kind == 'd': return T['deep']
    if kind == 'l': return glass
    if kind == 'W': return tone(g, STONES['plaster'], x, y, z, t)
    if kind == 'R': return tone(g, T2, x, y, z, t)
    if kind == 'c': return 'waxed_copper_grate'
    return T['t']


def terrace(g, V):
    T, T2, style, glass = V['T'], V['T2'], V['style'], V['glass']
    s = g.seed
    for side in range(4):
        n = (X1 - X0 + 1) if side in (0, 2) else (Z1 - Z0 + 1)
        for u in range(-7, n + 7):
            for y in range(-3, PH):
                uu = min(max(u, 0), n - 1)
                if style == 'crag':
                    f = (PH - y) / PH
                    d = 1.5 + 5.5 * f ** 1.3 + (fbm(u / 7.0 + side * 40, y / 6.0, side * 9.1, s) - .5) * 9 * (.35 + .65 * f); kind = 'w'
                else:
                    d, kind = relief(style, u, n, max(0, y), False, T)
                over = max(-u, u - (n - 1), 0)
                d = int(round(d))
                if over and d < over:
                    continue
                for i in range(-3, d + 1):
                    if side == 0: x, z = X0 + u, Z0 - i
                    elif side == 2: x, z = X0 + u, Z1 + i
                    elif side == 1: x, z = X1 + i, Z0 + u
                    else: x, z = X0 - i, Z0 + u
                    out = i == d
                    if not out and g.solid(x, G + y, z):
                        continue
                    k = kind if out else 'w'
                    g.set(x, G + y, z, material(g, T, T2, k, x, G + y, z, (y + 3) / (PH + 3), glass))
    # its top
    for x in range(X0 - 3, X1 + 4):
        for z in range(Z0 - 3, Z1 + 4):
            if X0 - 1 <= x <= X1 + 1 and Z0 - 1 <= z <= Z1 + 1 or g.solid(x, P - 1, z):
                g.set(x, P, z, tone(g, T, x, P, z, .72 + .2 * (fbm(x / 9.0, 3, z / 9.0, s) - .5)))
                if X0 <= x <= X1 and Z0 <= z <= Z1:
                    g.set(x, P - 1, z, tone(g, T, x, P - 1, z, .4))
    # crowned: a parapet or a planted, broken edge
    for x in range(X0 - 4, X1 + 5):
        for z in range(Z0 - 4, Z1 + 5):
            if not g.solid(x, P, z):
                continue
            edge = any(not g.solid(x + a, P, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not edge or abs(x - C) <= 8 and z > C:
                continue
            q = (x + z) % 4
            if style in ('crag', 'roots', 'ribs', 'shard'):
                if fbm(x / 4.0, 1, z / 4.0, s + 5) > .55:
                    for y in range(1, 2 + int(fbm(x / 3.0, 7, z / 3.0, s) * 3)):
                        g.set(x, P + y, z, tone(g, T, x, P + y, z, .8))
            elif style in ('fort', 'batter', 'maya'):
                g.set(x, P + 1, z, tone(g, T, x, P + 1, z, .8))
                if q in (0, 1):
                    g.set(x, P + 2, z, T['t'] if q else tone(g, T, x, P + 2, z, .8))
            else:
                g.set(x, P + 1, z, T['wa']);
                if q == 0:
                    g.set(x, P + 1, z, T['pil']); g.set(x, P + 2, z, slab(T['sl']))


# ------------------------------------------------------------------------------------------------ the great stair, the gate
SW = 6                                       # half its width


def grand_stair(g, V):
    T, T2 = V['T'], V['T2']
    for k in range(PH + 1):
        z = Z1 + 1 + PH - k                  # the lowest step farthest out
        y = G + k
        for x in range(C - SW - 2, C + SW + 3):
            q = abs(x - C)
            cheek = q > SW
            for yy in range(G - 2, y + 1):
                g.set(x, yy, z, tone(g, T, x, yy, z, (yy - G + 3) / (PH + 3)))
            if not cheek:
                if k:
                    g.set(x, y, z, stair(T['st'], 'north') if q > 2 else stair(V['T3']['st'], 'north'))
                for yy in range(y + 1, y + 12):
                    g.set(x, yy, z, AIR)
            else:
                h = y + 1 if k % 5 else y + 2
                for yy in range(y, h + 1):
                    g.set(x, yy, z, T['t'] if yy == h else tone(g, T, x, yy, z, .7))
        if k % 5 == 0:                       # lamps on the cheeks
            for sx in (-1, 1):
                x = C + sx * (SW + 1)
                fire(g, x, y + 3, z, V)
    for x in range(C - SW - 2, C + SW + 3):  # the landing before the gate
        for z in range(Z1 - 6, Z1 + 1):
            g.set(x, P, z, V['T3']['t'] if abs(x - C) <= 2 else T['t'])
            for y in range(1, 13):
                g.set(x, P + y, z, AIR)


def fire(g, x, y, z, V):
    f = V.get('fire', 'fire')
    if f == 'lamp':
        g.set(x, y, z, V['T']['wa']); g.set(x, y + 1, z, V['light'])
    elif f == 'end':
        g.set(x, y, z, V['light']); g.set(x, y + 1, z, S('end_rod', facing='up'))
    else:
        g.set(x, y, z, V['T']['wa'])
        g.set(x, y + 1, z, S('soul_campfire' if f == 'soul' else 'campfire', facing='north', lit='true', signal_fire='false', waterlogged='false'))


def portal(g, V):
    """The gate at the stair's head: two piers and what spans them, by the god's way of building; the barrier in it."""
    T, T2, kind, z = V['T'], V['T3'], V['gate'], Z1 - 3
    t = lambda x, y, zz, v=.75: tone(g, T, x, y, zz, v)
    for s in (-1, 1):
        for x in range(4, 9):
            for dz in range(-2, 3):
                edge = x in (4, 8) or abs(dz) == 2
                h = {'pylon': 15 - abs(x - 6) * 0, 'gothic': 14, 'torii': 0, 'arch': 11, 'paifang': 12, 'ring': 9, 'crag': 12, 'works': 13}[kind]
                for y in range(1, h + 1):
                    if kind == 'pylon' and (abs(dz) > 2 - y // 8 or x > 8 - y // 9):
                        continue
                    if kind == 'crag' and fbm(x / 3.0, y / 4.0, dz / 3.0 + s * 5, g.seed + 3) < .28 + y * .02:
                        continue
                    corner = x in (4, 8) and abs(dz) == 2
                    g.set(C + s * x, P + y, z + dz, T['pil'] if corner and kind != 'crag' else T['t'] if y in (1, h, h - 3) and edge else t(C + s * x, P + y, z + dz, .45 + y / 30))
        if kind == 'pylon':
            for x in range(3, 10):
                for dz in range(-3, 4):
                    if x in (3, 9) or abs(dz) == 3:
                        g.set(C + s * x, P + 15, z + dz, stair(T['st'], 'west' if s * (x - 6) > 0 and x == 9 or x == 3 and s < 0 else 'east' if x in (3, 9) else 'north' if dz > 0 else 'south', 'top')) if False else None
                    if abs(dz) <= 2 and 4 <= x <= 8:
                        g.set(C + s * x, P + 16, z + dz, T['t'])
    if kind in ('pylon', 'arch', 'gothic', 'works', 'crag'):
        top = {'pylon': 11, 'arch': 11, 'gothic': 14, 'works': 13, 'crag': 12}[kind]
        for x in range(-4, 5):
            for dz in range(-2, 3):
                low = 8 if kind in ('pylon', 'works') else 5 + round(math.sqrt(max(0, 16 - x * x))) if kind in ('arch', 'crag') else 11 - abs(x) * 1.4
                for y in range(int(low) + 1, top + 1):
                    g.set(C + x, P + y, z + dz, T['t'] if abs(dz) == 2 and y in (int(low) + 1, top) else t(C + x, P + y, z + dz))
        if kind == 'gothic':                 # a gable over it, two spires
            for x in range(-8, 9):
                for y in range(15, 24 - abs(x)):
                    for dz in (-1, 0, 1):
                        g.set(C + x, P + y, z + dz, T['t'] if y == 23 - abs(x) else t(C + x, P + y, z + dz) if dz == 0 or abs(x) > 1 else V['glass'])
            for s in (-1, 1):
                spire(g, C + s * 6, P + 15, z, 3, 14, V['roof'], T)
        if kind == 'arch':
            for x in range(-9, 10):
                for dz in range(-3, 4):
                    g.set(C + x, P + 12, z + dz, T['t'])
                    if abs(x) == 9 or abs(dz) == 3:
                        g.set(C + x, P + 13, z + dz, T['wa'] if (x + dz) % 2 else slab(T['sl']))
            for x in range(-3, 4):
                for y in range(13, 17 - abs(x)):
                    g.set(C + x, P + y, z, T2['t'])
        if kind == 'works':
            for s in (-1, 1):
                pipe(g, C + s * 6, P + 14, z, 10, V)
    if kind in ('torii', 'paifang'):
        roofs = ((13, 9),) if kind == 'torii' else ((12, 9), (17, 6))
        red = V['T2']['t'] if kind == 'paifang' else V.get('torii', 'red_concrete')
        for s in (-1, 1):
            for y in range(1, 13):
                for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)) if kind == 'torii' else ((0, 0),):
                    g.set(C + s * (6 + (dx if s > 0 else dx)), P + y, z + dz, red if y > 1 else 'polished_blackstone')
        if kind == 'torii':
            for x in range(-9, 10):
                g.set(C + x, P + 9, z, red); g.set(C + x, P + 9, z + 1, red)
                yy = 12 + (1 if abs(x) > 6 else 0) + (1 if abs(x) > 8 else 0)
                for dz in (-1, 0, 1, 2):
                    g.set(C + x, P + yy, z + dz, red if dz in (0, 1) else AIR); g.set(C + x, P + yy + 1, z + dz, 'black_concrete' if dz in (0, 1) else slab('polished_blackstone_slab'))
            for y in (10, 11):
                g.set(C, P + y, z, 'gold_block'); g.set(C, P + y, z + 1, 'gold_block')
        else:
            for yy, hw in roofs:
                eaves(g, C, P + yy, z, hw, 3, V['roof'], red)
    if kind == 'ring':
        for a in range(0, 360, 2):
            for r in (9.5, 10.4, 11.3):
                x, y = C + math.cos(math.radians(a)) * r, P + 8 + math.sin(math.radians(a)) * r
                if y > P:
                    for dz in (-1, 0, 1):
                        g.set(x, y, z + dz, T2['t'] if r > 11 or r < 10 else V['light'] if a % 30 < 4 and dz else t(x, y, z + dz))
    # one does not walk round it: a wall on each side of the landing, and from the piers to it
    for s in (-1, 1):
        for zz in range(Z1 - 7, Z1 + 5):
            for x in (SW + 3, SW + 4):
                if g.solid(C + s * x, P, zz) or g.solid(C + s * x, P - 1, zz):
                    for y in range(0, 8):
                        g.set(C + s * x, P + y, zz, T['t'] if y in (1, 7) else t(C + s * x, P + y, zz, .3 + y / 14))
                    if zz % 2 == 0:
                        g.set(C + s * x, P + 8, zz, T['wa'])
        for x in range(4, SW + 4):
            for y in range(1, 8):
                if not g.solid(C + s * x, P + y, z):
                    g.set(C + s * x, P + y, z, T['t'] if y == 7 else t(C + s * x, P + y, z, .4))
    # the barrier
    for x in range(-3, 4):
        for y in range(1, 9):
            if not g.solid(C + x, P + y, z):
                g.set(C + x, P + y, z, V['seal'] if (x + y) % 3 else V['seal2'])


def spire(g, cx, y0, cz, r, h, roof, T):
    for i in range(h + 1):
        q = r * (1 - i / h) ** 1.15 + .3
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                d = max(abs(x), abs(z)) * .6 + math.hypot(x, z) * .4
                if d <= q:
                    g.set(cx + x, y0 + i, cz + z, roof[int(min(len(roof) - 1, i * len(roof) / (h + 1) + g.rng.random() * .8))])
    g.set(cx, y0 + h + 1, cz, S('lightning_rod', facing='up', powered='false', waterlogged='false'))


def pipe(g, x, y, z, h, V):
    for k in range(h):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            if k in (0, h - 1) or abs(dx) + abs(dz) < 2:
                g.set(x + dx, y + k, z + dz, ('waxed_cut_copper' if k % 5 else 'waxed_exposed_cut_copper') if (dx, dz) != (0, 0) or k < h - 1 else S('campfire', facing='north', lit='true', signal_fire='false', waterlogged='false'))


def eaves(g, cx, y, z, hw, hd, roof, post):
    """A tiled roof along x with its corners turned up."""
    for x in range(-hw - 1, hw + 2):
        lift = 1 if abs(x) >= hw else 0
        for dz in range(-hd, hd + 1):
            k = hd - abs(dz)
            g.set(cx + x, y + k + lift * (k == 0), z + dz, stair(roof[1], 'north' if dz > 0 else 'south') if dz else roof[0])
        g.set(cx + x, y + hd + 1, z, slab(roof[2]))
    for x in range(-hw, hw + 1):
        g.set(cx + x, y - 1, z, post)
        if x % 2 == 0:
            for dz in (-1, 1):
                g.set(cx + x, y - 1, z + dz, post)
    for s in (-1, 1):
        g.set(cx + s * (hw + 1), y + hd + 2, z, 'gold_block')


# ------------------------------------------------------------------------------------------------ the court
def court(g, V):
    T, T3 = V['T'], V['T3']
    for x in range(C - R - 2, C + R + 3):
        for z in range(AZ - R - 2, AZ + R + 3):
            dx, dz = x - C, z - AZ
            d, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
            if d > R + 1.5:
                continue
            m = V['floor'](g, V, dx, dz, d, a)
            if m:
                g.set(x, P, z, m)
            for y in range(1, 16):
                if g.solid(x, P + y, z) and z < Z1 - 6:
                    g.set(x, P + y, z, AIR)


def floor_rings(g, V, dx, dz, d, a):
    T, T3 = V['T'], V['T3']
    if d > R + .5: return T['t']
    if abs(d - 16) < .55 or abs(d - 7) < .55: return T3['t']
    if abs(d - 11.5) < .5 and int(a / 6) % 2: return T3['t']
    if 7.6 < d < 15.5 and abs((a + 22.5) % 45 - 22.5) * d < 32: return T['deep'] if d < 11 or d > 12 else T3['t']
    return tone(g, T, dx, 0, dz, .78 - d / 90)


def floor_star(g, V, dx, dz, d, a):
    T, T3 = V['T'], V['T3']
    if d > R + .5: return T['t']
    if abs(d - 15) < .6: return T3['t']
    k = abs((a - 90) % 45 - 22.5) / 22.5
    if d < 14 * (.45 + .55 * k): return T3['r'][-2] if (dx + dz) % 2 else T3['t']
    return tone(g, T, dx, 0, dz, .75 - d / 80)


def floor_grid(g, V, dx, dz, d, a):
    T, T3 = V['T'], V['T3']
    if d > R + .5: return T['t']
    if abs(d - 16.5) < .6: return T3['t']
    if d < 16 and (abs(dx) % 6 == 0 or abs(dz) % 6 == 0): return T['deep']
    if d < 5.5: return T3['t'] if (dx + dz) % 2 == 0 else T['t']
    return tone(g, T, dx, 0, dz, .7)


def floor_spiral(g, V, dx, dz, d, a):
    T, T3 = V['T'], V['T3']
    if d > R + .5: return T['t']
    k = (a + d * 14) % 120
    if k < 16 + d * .4: return T3['t'] if k < 8 else T['deep']
    return tone(g, T, dx, 0, dz, .78 - d / 80)


def floor_wild(g, V, dx, dz, d, a):
    T = V['T']
    n = fbm(dx / 5.0, 0, dz / 5.0, g.seed + 9)
    if n > .56: return V.get('green', 'moss_block')
    if abs(d - 14) < .8 and n > .3: return V['T3']['t']
    return tone(g, T, dx, 0, dz, .7)


def rim(g, V):
    """Columns round the court, some of them broken; fires between; open to the gate."""
    T, T3, kind = V['T'], V['T3'], V.get('rim', 'columns')
    n = 16
    for i in range(n):
        a = math.radians(360 / n * (i + .5) + 90)
        x, z = round(C + math.cos(a) * (R + 2.5)), round(AZ + math.sin(a) * (R + 2.5))
        if z > Z1 - 7 and abs(x - C) < 9 or z < 13 and abs(x - C) < 12:
            continue
        h = 11
        if V.get('ruin', .3) > g.rng.random():
            h = 3 + g.rng.randrange(6)
        if kind == 'columns':
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    g.set(x + dx, P + 1, z + dz, T['t'])
                    if h == 11:
                        g.set(x + dx, P + h, z + dz, T['t'])
            for y in range(2, h):
                g.set(x, P + y, z, T['pil'])
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if y < h - 1 or g.rng.random() < .6:
                        g.set(x + dx, P + y, z + dz, tone(g, T, x + dx, P + y, z + dz, .5 + y / 24))
            if h == 11:
                fire(g, x, P + h + 1, z, V)
        elif kind == 'lamps':
            for y in range(1, 6):
                g.set(x, P + y, z, T['pil'])
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    g.set(x + dx, P + 6, z + dz, T['t'])
                    if dx and dz: g.set(x + dx, P + 7, z + dz, T['wa'])
                    g.set(x + dx, P + 9, z + dz, slab(V['roof'][2]) if dx or dz else V['roof'][0])
            g.set(x, P + 7, z, V['light']); g.set(x, P + 8, z, V['roof'][0])
        elif kind == 'obelisks':
            for y in range(1, h + 4):
                q = 1.5 if y < 3 else 1.1 if y < h else .3
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if abs(dx) + abs(dz) <= q * 1.4:
                            g.set(x + dx, P + y, z + dz, T3['t'] if y > h + 1 or y == 2 else tone(g, T, x + dx, P + y, z + dz, .3 + y / 20))
        elif kind == 'shards':
            lean = (math.cos(a) * .25, math.sin(a) * .25)
            for y in range(1, h + 5):
                q = 1.7 * (1 - y / (h + 5)) + .4
                for dx in range(-2, 3):
                    for dz in range(-2, 3):
                        if abs(dx) + abs(dz) <= q * 1.3:
                            g.set(x + dx + lean[0] * y, P + y, z + dz + lean[1] * y, V['crystal'][int(min(len(V['crystal']) - 1, y * len(V['crystal']) / (h + 5)))])
        elif kind == 'trees':
            tree(g, x, P + 1, z, 6 + g.rng.randrange(4), V)
        elif kind == 'pipes':
            pipe(g, x, P + 1, z, h, V)
        elif kind == 'ribs':
            for k in range(0, 22):
                t = k / 21
                r = R + 3 - 9 * t ** 2.2
                xx, zz, yy = C + math.cos(a) * r, AZ + math.sin(a) * r, P + 1 + 15 * math.sin(t * math.pi * .56)
                for dx in (0, 1):
                    for dz in (0, 1):
                        g.set(xx + dx * (t < .75), yy, zz + dz * (t < .75), tone(g, STONES['bone'], xx, yy, zz, .4 + t * .6))


def tree(g, x, y, z, h, V):
    log, leaf = V.get('tree', ('oak_log[axis=y]', 'oak_leaves'))
    leaf = leaf[0] if isinstance(leaf, tuple) else leaf
    for k in range(h):
        g.set(x, y + k, z, log)
    for dx in range(-3, 4):
        for dy in range(-2, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz + dy * dy * 1.6 < 9.5 + g.rng.random() * 3 and not g.solid(x + dx, y + h + dy, z + dz):
                    g.set(x + dx, y + h + dy, z + dz, leaf + '[distance=1,persistent=true,waterlogged=false]' if leaf.endswith('leaves') else leaf)


def pedestal(g, V, hw=9, hd=7, h=4, z=11):
    T, T3 = V['T'], V['T3']
    for y in range(1, h + 1):
        o = 1 if y in (1, h) else 0
        for x in range(-hw - o, hw + o + 1):
            for dz in range(-hd - o, hd + o + 1):
                if abs(x) + abs(dz) > hw + hd + o - 2:
                    continue
                g.set(C + x, P + y, z + dz, T3['t'] if y == h - 1 and dz == hd + o - 0 else T['t'] if y in (1, h) else tone(g, T, C + x, P + y, z + dz, .55))
    return P + h + 1


# ------------------------------------------------------------------------------------------------ round the terrace
def forecourt(g, V):
    T = V['T']
    top, under = V.get('soil', ('grass_block[snowy=false]', 'dirt'))
    for x in range(0, W):
        for z in range(0, D):
            if X0 - 8 <= x <= X1 + 8 and Z0 - 8 <= z <= Z1 + 1 and g.solid(x, G, z):
                continue
            d = min(x, z, W - 1 - x, D - 1 - z)
            n = fbm(x / 9.0, 2, z / 9.0, g.seed + 4)
            if d < 3 and n < .5 - d * .06:
                continue                       # the land itself comes in here
            path = abs(x - C) <= 5 + (n - .5) * 5 and z > Z1 + PH - 1
            if not g.solid(x, G, z):
                g.set(x, G, z, tone(g, T, x, G, z, .5) if path or n > .66 else top)
                g.set(x, G - 1, z, under)
    for s in (-1, 1):
        fire(g, C + s * 8, G + 1, D - 5, V)


def scatter(g, V):
    """Fallen stones and growth at the terrace's foot, so that it does not stand on the lawn like a model."""
    T = V['T']
    for _ in range(26):
        a = g.rng.random() * math.tau
        x, z = round(C + math.cos(a) * (34 + g.rng.random() * 4)), round(31 + math.sin(a) * (31 + g.rng.random() * 6))
        if abs(x - C) < 11 and z > Z1 or g.solid(x, G + 1, z) or not g.solid(x, G, z):
            continue
        q = 1 + g.rng.random() * 1.6
        for dx in range(-2, 3):
            for dy in range(0, 3):
                for dz in range(-2, 3):
                    if math.sqrt(dx * dx + dy * dy * 1.7 + dz * dz) < q + (g.rng.random() - .5) * .5 and not g.solid(x + dx, G + 1 + dy, z + dz):
                        g.set(x + dx, G + 1 + dy, z + dz, tone(g, T, x + dx, G + dy, z + dz, .3))
    for _ in range(V.get('grow', 60)):
        x, z = g.rng.randrange(1, W - 1), g.rng.randrange(1, D - 1)
        s = g.get(x, G, z)
        if s and ('grass_block' in s or 'moss' in s or 'podzol' in s) and not g.solid(x, G + 1, z) and not (abs(x - C) < 7 and z > Z1):
            g.set(x, G + 1, z, g.rng.choice(V.get('plants', ('short_grass', 'fern', 'short_grass', 'azalea'))))


# ------------------------------------------------------------------------------------------------ behind the god
def ring_at(g, cx, cy, z, r, w, mats, gaps=0, depth=1, y0=None):
    """A standing ring facing south."""
    for x in range(-int(r + w) - 1, int(r + w) + 2):
        for y in range(-int(r + w) - 1, int(r + w) + 2):
            d = math.hypot(x, y)
            if abs(d - r) <= w / 2 and (y0 is None or cy + y >= y0):
                a = math.degrees(math.atan2(y, x)) % 360
                if gaps and int(a / gaps) % 2:
                    continue
                for k in range(depth):
                    g.set(cx + x, cy + y, z + k, mats[int((d - r + w / 2) / w * (len(mats) - .01))])


def back(g, V, y0):
    T, T3, L = V['T'], V['T3'], V['light']
    z = 7
    for kind in V['back']:
        name, *a = kind if isinstance(kind, tuple) else (kind,)
        if name == 'halo':                                             # a wheel of light behind its head
            cy = y0 + V['tall'] - (a[1] if len(a) > 1 else 9); r = a[0] if a else 15
            ring_at(g, C, cy, z, r, 2.2, [T3['t'], T3['r'][-1], T3['t']], 0, 2)
            ring_at(g, C, cy, z, r - 4, 1, [T3['t']], 15)
            for i in range(24):
                t = math.radians(i * 15 + 7)
                for q in range(0, 7 if i % 2 else 4):
                    g.set(C + math.cos(t) * (r + 1.5 + q), cy + math.sin(t) * (r + 1.5 + q), z, T3['t'] if q < 5 else L)
        elif name == 'arch':                                           # the god stands in a great niche
            hw, h = a if a else (14, V['tall'] + 8)
            for x in range(-hw - 3, hw + 4):
                for y in range(0, h + 4):
                    top = h - 3 - (hw - math.sqrt(max(0, hw * hw - x * x))) * 1.0 if abs(x) <= hw else 0
                    q = abs(x)
                    for dz in range(-1, 4):
                        zz = z - 1 + dz
                        if q > hw:
                            if y <= h - 2 - (q - hw):
                                g.set(C + x, P + 1 + y, zz, T['t'] if y in (0, h - 6) or q == hw + 1 and dz == 3 else tone(g, T, C + x, P + y, zz, .25 + y / h * .7))
                        elif y > top and y < h + 2 - abs(x) * .25:
                            g.set(C + x, P + 1 + y, zz, T['t'] if y - top <= 1.2 or dz == 3 and y > h else tone(g, T, C + x, P + y, zz, .25 + y / h * .7))
                        elif dz == -1:
                            g.set(C + x, P + 1 + y, zz, tone(g, V.get('T4', T), C + x, P + y, zz, .1 + .6 * y / h))
        elif name == 'spires':                                         # towers left and right, the outer lower
            for s in (-1, 1):
                for dx, zz, r, h in a[0] if a else ((19, 11, 3, 22), (26, 17, 2, 14)):
                    tower(g, C + s * dx, P + 1, zz, r, h, V)
        elif name == 'pillars':                                        # a broken colonnade in a half circle
            for i in range(-4, 5):
                t = math.radians(i * 19)
                x, zz = round(C + math.sin(t) * 25), round(24 - math.cos(t) * 17)
                h = 20 - abs(i) * 2 - (g.rng.randrange(7) if i % 2 else 0)
                column(g, x, P + 1, zz, h, V)
                if i % 2 == 0 and abs(i) < 4:
                    pass
        elif name == 'swords':                                         # great blades in the ground
            for dx, zz, h, lean in a[0] if a else ((-19, 12, 30, -.12), (19, 12, 30, .12), (-26, 20, 21, -.2), (26, 20, 21, .2), (0, 5, 46, 0)):
                sword(g, C + dx, P + 1, zz, h, lean, V)
        elif name == 'wings':                                          # wings of stone opened on both sides
            wings(g, V, y0 + int(V['tall'] * .55), *(a if a else (26, 5)))
        elif name == 'trees':
            for s in (-1, 1):
                for dx, zz, h in ((20, 13, 11), (26, 22, 8)):
                    bigtree(g, C + s * dx, P + 1, zz, h, V)
        elif name == 'worldtree':
            bigtree(g, C, P + 1, 7, 34, V, 4, 20)
        elif name == 'crags':
            for dx, zz, h, r in a[0] if a else ((-24, 12, 30, 8), (24, 13, 36, 8), (-13, 4, 20, 5), (14, 4, 17, 5), (-29, 26, 14, 6), (29, 27, 12, 6)):
                crag(g, C + dx, P, zz, r, h, V)
        elif name == 'moon':                                           # a crescent
            r, cy = 17, y0 + V['tall'] - 10
            for x in range(-r, r + 1):
                for y in range(-r, r + 1):
                    d, e = math.hypot(x, y), math.hypot(x - 5, y - 4)
                    if d <= r and e > r - 3.4:
                        for k in range(2):
                            g.set(C + x, cy + y, z - k, T3['r'][int(min(len(T3['r']) - 1, (e - r + 3.4) * 1.2))] if d < r - .8 else T3['t'])
        elif name == 'eye':
            cy = y0 + V['tall'] + 10
            for x in range(-13, 14):
                for y in range(-8, 9):
                    lid = 8 * math.cos(x / 13.5 * math.pi / 2) ** .8
                    if abs(y) <= lid:
                        d = math.hypot(x, y)
                        m = T3['t'] if abs(y) > lid - 1.2 else 'black_concrete' if abs(x) < 1.2 and d < 5 else V['light'] if d < 2.6 else V['seal2'] if d < 5 else 'black_concrete' if d < 5.9 else tone(g, STONES['bone'], x, y, 0, .8)
                        for k in range(2):
                            g.set(C + x, cy + y, 9 - k, m)
        elif name == 'gears':
            for dx, cy, r, zz in ((-17, 16, 11, 6), (18, 22, 13, 5), (2, 36, 9, 4), (-25, 30, 6, 8)):
                gear(g, C + dx, P + cy, zz, r, V)
        elif name == 'stacks':
            for s in (-1, 1):
                for dx, zz, h in ((20, 10, 34), (27, 16, 22)):
                    chimney(g, C + s * dx, P + 1, zz, h, V)
        elif name == 'serpent':
            serpent(g, V, y0)
        elif name == 'waves':
            for i, (zz, hh) in enumerate(((6, 30), (10, 21), (14, 13))):
                for x in range(-30, 31):
                    if abs(x) < 9 + i * 4:
                        continue
                    y1 = hh * (.55 + .45 * math.sin(x * .33 + i * 2)) * (1 - ((abs(x) - 12) / 22) ** 2 * .7)
                    for y in range(int(max(0, y1)) + 1):
                        for k in (0, 1):
                            g.set(C + x, P + 1 + y, zz + k, ('white_concrete' if y > y1 - 1.6 else 'light_blue_stained_glass' if y > y1 - 4 else 'cyan_concrete_powder' if False else 'prismarine' if y > y1 * .5 else 'dark_prismarine'))
        elif name == 'pagoda':
            for s in (-1, 1):
                pagoda(g, C + s * 22, P + 1, 13, V, 6, 4)
        elif name == 'facade':                                         # a church's west front with its rose
            facade(g, V)
        elif name == 'castle':
            for s in (-1, 1):
                for dx, zz, r, h in ((11, 5, 3, 34), (19, 9, 4, 24), (27, 15, 3, 15)):
                    tower(g, C + s * dx, P + 1, zz, r, h, V)
            for x in range(-22, 23):
                for y in range(0, 16 - (abs(x) > 14) * 4):
                    for k in (4, 5, 6):
                        g.set(C + x, P + 1 + y, k, tone(g, T, C + x, P + y, k, .3 + y / 26) if y < 15 - (abs(x) > 14) * 4 or x % 2 else AIR)
        elif name == 'sun':
            cy, r = y0 + V['tall'] - 6, 12
            for x in range(-r, r + 1):
                for y in range(-r, r + 1):
                    if math.hypot(x, y) <= r:
                        g.set(C + x, cy + y, z - 1, T3['r'][int(min(len(T3['r']) - 1, (1 - math.hypot(x, y) / r) * len(T3['r'])))])
            for i in range(20):
                t = math.radians(i * 18)
                n = 13 if i % 2 == 0 else 8
                for q in range(n):
                    w = 1.5 * (1 - q / n)
                    for e in (-1, 0, 1):
                        if abs(e) <= w:
                            g.set(C + math.cos(t) * (r + 1 + q) - math.sin(t) * e, cy + math.sin(t) * (r + 1 + q) + math.cos(t) * e, z - 1, T3['t'] if q < n - 2 else L)
        elif name == 'bones':
            for i in range(7):
                zz = 6 + i * 6
                for s in (-1, 1):
                    for k in range(40):
                        t = k / 39 * math.pi * .62
                        x = C + s * (30 - 26 * (1 - math.cos(t)) * .5 - (8 if i in (0, 6) else 0)); y = P + 1 + math.sin(t) * (26 - abs(i - 3) * 2.5)
                        for e in (0, 1):
                            g.set(x, y + e, zz, tone(g, STONES['bone'], x, y, zz, .3 + t / 2)); g.set(x, y + e, zz + 1, tone(g, STONES['bone'], x, y, zz, .3 + t / 2))
        elif name == 'crystals':
            for i in range(16):
                t = math.radians(180 + i * 12)
                x, zz = C + math.cos(t) * (17 + i % 3 * 5), 21 + math.sin(t) * (11 + i % 2 * 4)
                shard(g, x, P, zz, 10 + (i * 7) % 19, 1.6 + i % 3, math.cos(t) * .28, math.sin(t) * .16, V)
        elif name == 'curtain':
            for x in range(-24, 25):
                for y in range(0, 40):
                    f = 2.2 * math.sin(x * .8)
                    if abs(x) > 6 + ((40 - y) / 40) ** 2 * 14:
                        g.set(C + x, P + 1 + y, 7 + round(f * .5), V['cloth'][int(noise(x * .4, y * .1, 0) * 2.99)] if y < 38 else 'gold_block')
        elif name == 'books':
            for x in range(-25, 26):
                for y in range(0, 34):
                    if abs(x) < 10 or y > 34 - max(0, abs(x) - 12) * .8:
                        continue
                    m = T['t'] if y % 5 == 0 or (x + 25) % 6 == 0 else V['shelf'][(x * 7 + y * 3) % len(V['shelf'])]
                    for k in (6, 7, 8) if y % 5 == 0 or (x + 25) % 6 == 0 else (6, 7):
                        g.set(C + x, P + 1 + y, k, m)


def column(g, x, y, z, h, V):
    T = V['T']
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            g.set(x + dx, y, z + dz, T['t'])
            for k in range(1, h):
                if dx * dx + dz * dz <= 4.2 and (k < h - 2 or g.rng.random() < .6):
                    g.set(x + dx, y + k, z + dz, T['pil'] if dx * dx + dz * dz == 4 and (dx == 0 or dz == 0) else tone(g, T, x + dx, y + k, z + dz, .3 + k / h * .6))


def tower(g, x, y, z, r, h, V):
    T = V['T']
    for k in range(h):
        q = r + (1 if k < 2 or k in (h - 2, h - 1) else 0)
        for dx in range(-q, q + 1):
            for dz in range(-q, q + 1):
                d = math.hypot(dx, dz)
                if d <= q + .4 and (d > q - 1.6 or k in (0, h - 1)):
                    win = k % 9 in (5, 6) and (dx == 0 or dz == 0) and k < h - 3
                    g.set(x + dx, y + k, z + dz, V['glass'] if win else T['t'] if k in (1, h - 2) or k % 9 == 0 else tone(g, T, x + dx, y + k, z + dz, .15 + .75 * k / h))
    spire(g, x, y + h, z, r + 1, int(r * 3.4), V['roof3'] if 'roof3' in V else V['roof'], T)


def sword(g, x, y, z, h, lean, V):
    B1 = V.get('blade', ('polished_andesite', 'light_gray_concrete', 'iron_block', 'white_concrete'))
    grip, guard = V.get('hilt', ('black_wool', 'gold_block'))
    n = int(h * .72)
    for k in range(-2, h + 1):
        w = 2.4 if k < n else 0
        cx, cy = x + lean * k, y + k
        if k < n:
            for e in range(-2, 3):
                if k < 1 or abs(e) <= w:
                    g.set(cx + e, cy, z, B1[3] if e in (-2, 2) else B1[0] if e == 0 else B1[1 if e < 0 else 2])
        elif k < n + 2:
            gw = 2 + h // 12
            for e in range(-gw, gw + 1):
                if k == n or abs(e) < gw - 1:
                    g.set(cx + e, cy, z, guard); g.set(cx + e, cy, z + 1, guard)
        elif k < h - 1:
            for dz in (0, -1):
                for e in (0, 1):
                    g.set(cx + e, cy, z + dz, grip if k % 3 else guard)
        else:
            for e in (0, 1):
                for dz in (-1, 0):
                    g.set(cx + e, cy, z + dz, guard)


def wings(g, V, y, span, rows):
    M = V.get('feather', ('white_concrete', 'smooth_quartz', 'calcite', 'diorite'))
    for s in (-1, 1):
        for i in range(rows * 6):
            f = i / (rows * 6 - 1)
            a = math.radians(74 - f * 118)
            n = span * (.62 + .38 * math.sin(f * math.pi * .8 + .5))
            bx, by = 5 + 4 * math.sin(f * 3), 7 - f * 12
            for q in range(int(n * 2)):
                t = q / (n * 2)
                w = 1.7 * math.sin(math.pi * min(1, t * 1.05 + .12))
                for e in (-1, 0, 1):
                    if abs(e) <= w:
                        px = bx + math.cos(a) * q / 2 - math.sin(a) * e; py = by + math.sin(a) * q / 2 + math.cos(a) * e - t * t * 5
                        if y + py > P:
                            g.set(C + s * px, y + py, 6 - (i % 2), M[int(min(len(M) - 1, t * len(M) + (i % 2) * .5))])


def bigtree(g, x, y, z, h, V, r=2, crown=9):
    log, leaf = V.get('tree', ('oak_log[axis=y]', 'oak_leaves')); wood = log.replace('_log[axis=y]', '_wood[axis=y]').replace('_stem[axis=y]', '_hyphae[axis=y]')
    lf = lambda: (leaf if not isinstance(leaf, tuple) else g.rng.choice(leaf))
    st = lambda l: l + '[distance=1,persistent=true,waterlogged=false]' if l.endswith('leaves') else l
    for k in range(-1, h):
        q = r * (1.9 - k / h) * .62 + (1.6 if k < 3 else 0)
        ox, oz = math.sin(k * .18) * 1.3, math.cos(k * .13) * .8
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                if math.hypot(dx, dz) <= q + .25 * math.sin(math.atan2(dz, dx) * 5):
                    g.set(x + ox + dx, y + k, z + oz + dz, wood if abs(dx) + abs(dz) > q else log)
    for i in range(max(5, crown // 2)):
        t = i * 2.4
        rr = crown * (.35 + .3 * (i % 3) / 2); bx, bz, by = x + math.cos(t) * rr, z + math.sin(t) * rr * .7, y + h - 2 + (i % 4) * crown * .16
        for q in range(12):
            f = q / 11
            g.set(x + (bx - x) * f, y + h - 6 + (by - y - h + 6) * f, z + (bz - z) * f, wood)
        s = crown * .42 + 1
        for dx in range(-int(s) - 1, int(s) + 2):
            for dy in range(-int(s * .6) - 1, int(s * .7) + 2):
                for dz in range(-int(s) - 1, int(s) + 2):
                    if dx * dx + dz * dz + dy * dy * 2.4 < s * s * (.75 + .45 * noise((bx + dx) / 2.0, dy / 2.0, (bz + dz) / 2.0, g.seed)) and not g.solid(bx + dx, by + dy, bz + dz):
                        g.set(bx + dx, by + dy, bz + dz, st(lf()))


def crag(g, x, y, z, r, h, V):
    T = V.get('rock', V['T'])
    for k in range(-1, h):
        q = r * (1 - (max(0, k) / h) ** 1.5) + .6
        for dx in range(-r - 3, r + 4):
            for dz in range(-r - 3, r + 4):
                d = math.hypot(dx, dz * 1.15) + (fbm((x + dx) / 4.0, k / 7.0, (z + dz) / 4.0, g.seed) - .5) * r * 1.1
                if d <= q and z + dz >= 0:
                    g.set(x + dx, y + k, z + dz, tone(g, T, x + dx, y + k, z + dz, .15 + .8 * k / h))
    if V.get('cap'):
        for dx in range(-r - 3, r + 4):
            for dz in range(-r - 3, r + 4):
                for k in range(h, 1, -1):
                    if g.solid(x + dx, y + k, z + dz) and not g.solid(x + dx, y + k + 1, z + dz):
                        if k > h * .35:
                            g.set(x + dx, y + k, z + dz, V['cap'])
                        break


def shard(g, x, y, z, h, r, lx, lz, V):
    M = V.get('crystal', ('amethyst_block', 'purple_stained_glass', 'magenta_stained_glass'))
    for k in range(int(h)):
        q = r * min(1, (h - k) / (h * .35))
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if abs(dx) + abs(dz) <= q * 1.25:
                    g.set(x + dx + lx * k, y + k, z + dz + lz * k, M[int(min(len(M) - 1, k / h * len(M) + noise(dx, k / 2.0, dz) * .8))])


def gear(g, cx, cy, z, r, V):
    M = V.get('metal', ('waxed_cut_copper', 'waxed_exposed_cut_copper', 'waxed_copper_block'))
    for x in range(-r - 2, r + 3):
        for y in range(-r - 2, r + 3):
            d, a = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360
            n = max(8, int(r * 1.4))
            tooth = (a * n / 360) % 1 < .5
            rim_ = r - 2.4 < d <= r + (1.6 if tooth else 0)
            spoke = d < r - 2 and (abs((a % 60) - 30) * d * .0175 < 1.1)
            if (rim_ or spoke or d < 2.4) and cy + y > P:
                for k in (0, 1):
                    g.set(cx + x, cy + y, z + k, M[1] if rim_ and d > r - .6 else M[2] if d < 2.4 else M[0])


def chimney(g, x, y, z, h, V):
    T = V['T']
    for k in range(h):
        q = 3.2 - 1.3 * k / h + (.8 if k > h - 3 or k < 3 else 0)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz)
                if d <= q and (d > q - 1.5 or k < 2):
                    g.set(x + dx, y + k, z + dz, V.get('metal', (T['t'],))[0] if k % 8 == 4 or k > h - 3 else tone(g, STONES['brick'], x + dx, y + k, z + dz, .7 - .5 * k / h))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            g.set(x + dx, y + h - 2, z + dz, S('campfire', facing='north', lit='true', signal_fire='true', waterlogged='false') if (dx + dz) % 2 == 0 else T['t'])


def serpent(g, V, y0):
    M = V.get('scale', ('dark_prismarine', 'prismarine_bricks', 'prismarine')); belly = V.get('belly', 'smooth_quartz')
    n = 420
    for i in range(n):
        t = i / (n - 1)
        a = t * math.tau * 2.4 - .6
        rr = 13 + 6 * math.sin(t * math.pi)
        x, z, y = C + math.cos(a) * rr, 13 + math.sin(a) * rr * .42, P + 2 + t * (V['tall'] + 6)
        w = 2.6 * min(1, .35 + t * 2.2) * (1 if t < .93 else 1.25)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for dz in range(-3, 4):
                    if dx * dx + dy * dy + dz * dz <= w * w:
                        g.set(x + dx, y + dy, max(0, z + dz), belly if dy < -w * .4 else M[int(noise((x + dx) / 2.0, (y + dy) / 2.0, i / 9.0) * len(M) * .99)])
    for s in (-1, 1):
        g.set(x + s * 2, y + 1, z + 3, V['light']); g.set(x + s * 1, y + 1, z + 3, 'black_concrete')
        for k in range(5):
            g.set(x + s * (2 + k * .6), y + 3 + k, z - k * .6, 'gold_block')


def pagoda(g, x, y, z, V, w=9, floors=5):
    T, T2 = V['T'], V['T2']
    for lv in range(floors):
        yy = y + lv * 8
        q = w - lv
        for dx in range(-q, q + 1):
            for dz in range(-min(q, 6), min(q, 6) + 1):
                if z + dz < 0: continue
                e = abs(dx) == q or abs(dz) == min(q, 6)
                for k in range(5):
                    if e:
                        g.set(x + dx, yy + k, z + dz, T2['t'] if (dx + q) % 4 == 0 or k in (0, 4) else V['glass'] if k in (2, 3) and (dx + q) % 4 in (2,) else tone(g, V.get('T4', T), x + dx, yy + k, z + dz, .7))
        for k in range(3):
            o = q + 3 - k
            for dx in range(-o, o + 1):
                for dz in range(-min(q, 6) - 3 + k, min(q, 6) + 4 - k):
                    if z + dz < 0: continue
                    if abs(dx) == o or abs(dz) == min(q, 6) + 3 - k or k == 2:
                        up = 1 if k == 0 and abs(dx) == o and abs(dz) == min(q, 6) + 3 else 0
                        f = 'west' if dx == o else 'east' if dx == -o else 'north' if dz > 0 else 'south'
                        g.set(x + dx, yy + 5 + k + up, z + dz, stair(V['roof'][1], f) if k < 2 or lv == floors - 1 else V['roof'][0])
    for k in range(9):
        g.set(x, y + floors * 8 + k, z, 'gold_block' if k % 2 == 0 else S('lightning_rod', facing='up', powered='false', waterlogged='false'))


def facade(g, V):
    T, T3 = V['T'], V['T3']
    h, hw = 40, 13
    for x in range(-hw - 8, hw + 9):
        for y in range(0, h + 16):
            q = abs(x)
            body = q <= hw and y < h - max(0, q - 1) * .95 + 6 if q <= hw else False
            tw = hw < q <= hw + 8 and y < 34
            if not (body or tw):
                continue
            for dz in range(0, 4):
                z = 3 + dz
                rose = math.hypot(x, y - 27)
                m = None
                if body and rose < 8.6:
                    if dz < 2: m = (V['glass'], V['seal'], V['seal2'])[int((math.degrees(math.atan2(y - 27, x)) % 360) / 15 + rose / 3) % 3] if not (rose > 7.4 or int(rose) == 3) else T['t']
                    if m is None: continue
                elif tw and (q - hw) in (3, 4, 5, 6) and 9 < y < 28 - abs(q - hw - 4.5) * 2 and dz > 0:
                    if dz == 1: m = V['glass']
                    else: continue
                elif dz == 3 and not ((q - hw) in (1, 8) or y % 12 == 0 or q in (0, 9) and y > 37):
                    continue
                g.set(C + x, P + 1 + y, z, m or (T['t'] if dz == 3 or y % 12 == 0 else tone(g, T, C + x, P + y, z, .2 + .7 * y / 50)))
    for s in (-1, 1):
        spire(g, C + s * (hw + 4.5), P + 35, 5, 5, 20, V['roof'], T)
        for dx in (-4, 4):
            spire(g, round(C + s * (hw + 4.5) + dx), P + 35, 7, 1, 7, V['roof'], T)


# ------------------------------------------------------------------------------------------------ all of it
def outside(g, V):
    terrace(g, V); court(g, V); rim(g, V)
    y0 = pedestal(g, V, *V.get('ped', (9, 5, 4, 10)))
    V.setdefault('tall', 38)
    back(g, V, y0)
    st = V.get('statue', {})
    statue.carve(g, C, y0 + st.get('up', 0), 10 + st.get('z', 0), V['key'], V['tall'], st.get('ramp', 'marble'), gold=st.get('gold', True), eyes=st.get('eyes', V['light']), skip=st.get('skip', ()), turn=st.get('turn', 0))
    sides(g, V); grand_stair(g, V); portal(g, V); forecourt(g, V); scatter(g, V)


# ------------------------------------------------------------------------------------------------ the terrace's two sides
def sides(g, V):
    T, T3, k = V['T'], V['T3'], V.get('sides', 'garden')
    r = g.rng
    for s in (-1, 1):
        cells_ = [(C + s * dx, z) for dx in range(22, 30) for z in range(28, 52)]
        free = lambda x, z, n=0: all(not g.solid(x + a, P + 1 + y, z + b) for a in range(-n, n + 1) for b in range(-n, n + 1) for y in (0, 1))
        if k in ('garden', 'pond'):
            for x, z in cells_:
                if not free(x, z) or abs(x - C) in (22, 29) or z in (28, 51):
                    continue
                if k == 'pond' and abs(x - C - s * 25.5) < 3 and 33 < z < 47:
                    g.set(x, P, z, 'water[level=0]'); g.set(x, P - 1, z, 'sand')
                    if r.random() < .15: g.set(x, P + 1, z, 'lily_pad')
                    continue
                g.set(x, P, z, V.get('green', 'moss_block'))
                if r.random() < .5: g.set(x, P + 1, z, r.choice(V.get('plants', ('short_grass', 'fern', 'azalea', 'flowering_azalea'))))
            for z in (31, 41, 49):
                if k == 'garden' and free(C + s * 25, z, 1):
                    tree(g, C + s * 25, P + 1, z, 5 + r.randrange(3), V)
        elif k == 'graves':
            for z in range(30, 51, 4):
                for dx in (23, 27):
                    x = C + s * dx
                    if free(x, z, 1):
                        h = 1 + r.randrange(3)
                        for y in range(h):
                            g.set(x, P + 1 + y, z, tone(g, T, x, y, z, .4))
                        g.set(x, P + 1 + h, z, slab(T['sl'])); g.set(x, P, z + 1, 'coarse_dirt'); g.set(x, P, z + 2, 'soul_soil')
                        if r.random() < .5: g.set(x, P + 1, z + 1, r.choice(('wither_rose', 'candle[candles=3,lit=true,waterlogged=false]')))
        elif k == 'stelae':
            for z in range(31, 51, 6):
                x = C + s * 25
                if free(x, z, 1):
                    for y in range(7):
                        for e in (-1, 0, 1):
                            g.set(x, P + 1 + y, z + e, T3['t'] if y in (1, 5) and e == 0 else V['light'] if y == 3 and e == 0 else T['t'] if y == 6 else tone(g, T, x, P + y, z + e, .5))
                    g.set(x, P + 8, z, T['pil'])
        elif k == 'arms':
            for z in range(30, 51, 5):
                x = C + s * (24 + (z // 5) % 2 * 2)
                if free(x, z, 1):
                    sword(g, x, P, z, 9, 0, dict(V, blade=V.get('blade', ('iron_block',) * 4))) if False else None
                    for y in range(5):
                        g.set(x, P + 1 + y, z, 'iron_bars' if y < 4 else T3['t'])
                    g.set(x, P + 5, z - 1, T3['t']); g.set(x, P + 5, z + 1, T3['t']); g.set(x, P + 6, z, V.get('hilt', ('black_wool', 0))[0])
        elif k == 'works':
            for z in (32, 40, 48):
                x = C + s * 25
                if free(x, z, 2):
                    for dx in (-2, -1, 0, 1, 2):
                        for dz in (-2, -1, 0, 1, 2):
                            for y in range(4):
                                if math.hypot(dx, dz) < 2.5:
                                    g.set(x + dx, P + 1 + y, z + dz, V.get('metal', (T['t'],))[y % 2] if len(V.get('metal', ())) > 1 else T['t'])
                    pipe(g, x, P + 5, z, 4 + z % 5, V)
        elif k == 'shards':
            for z in range(30, 51, 4):
                shard(g, C + s * (23 + z % 6), P, z, 4 + (z * 7) % 8, 1.2, s * .2, .1, V)
        elif k == 'candles':
            for _ in range(26):
                x, z = C + s * r.randrange(22, 30), r.randrange(28, 52)
                if free(x, z):
                    q = r.randrange(3)
                    for y in range(q): g.set(x, P + 1 + y, z, T['pil'])
                    g.set(x, P + 1 + q, z, '%scandle[candles=%d,lit=true,waterlogged=false]' % (V.get('wax', ''), 1 + r.randrange(4)))
