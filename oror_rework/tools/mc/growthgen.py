"""growthgen.py <structure dir>: the plans the villages and the illagers' camps build after, block by block, as they grow (r113;
the user: "村人や邪悪な村人はきちんと銃を作ったり建物建築したり新しい村の場所を探したりして建築する？ 王国の発展まで行ける？").
structure/growth/<folk|dark>/<name>.nbt. In each the floor is the layer y 0 (it takes the place of the ground's top block);
the door looks south (+z). realm/Realms.java chooses where, turns them and hands them to the builders."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'citadel'))
import structgen as SG  # noqa: E402
from stage_kit import Grid, AIR, S, stair, slab, lantern, OPP, DIRS, connect  # noqa: E402
import kit_c as K  # noqa: E402
from kit_c import M, cells  # noqa: E402

FOLK = dict(base=('cobblestone', 'stone_bricks', 'mossy_cobblestone', 'cobblestone'), wall='white_terracotta', post='oak_log[axis=y]', beam=lambda a: 'stripped_oak_log[axis=%s]' % a, plank='oak_planks', floor='spruce_planks', trim='stone_bricks',
            roof='deepslate_tiles', roofst='deepslate_tile_stairs', roofslab='deepslate_tile_slab', glass='glass_pane', fence='oak_fence', door='oak_door', slab='oak_slab', st='oak_stairs', trap='spruce_trapdoor', wool=('red', 'yellow', 'blue', 'white'), bed='red', lamp='lantern', stone='stone_bricks', stonest='stone_brick_stairs', stoneslab='stone_brick_slab', stonewall='cobblestone_wall', path='gravel', banner='blue_wool')
DARK = dict(base=('cobbled_deepslate', 'deepslate_bricks', 'cobbled_deepslate', 'tuff'), wall='spruce_planks', post='dark_oak_log[axis=y]', beam=lambda a: 'dark_oak_log[axis=%s]' % a, plank='dark_oak_planks', floor='dark_oak_planks', trim='deepslate_bricks',
            roof='dark_oak_planks', roofst='dark_oak_stairs', roofslab='dark_oak_slab', glass='iron_bars', fence='dark_oak_fence', door='dark_oak_door', slab='dark_oak_slab', st='dark_oak_stairs', trap='dark_oak_trapdoor', wool=('gray', 'black', 'gray', 'brown'), bed='black', lamp='soul_lantern', stone='deepslate_bricks', stonest='deepslate_brick_stairs', stoneslab='deepslate_brick_slab', stonewall='cobbled_deepslate_wall', path='coarse_dirt', banner='gray_wool')


class Plan:
    def __init__(self, name, P, seed=0):
        self.n, self.P, self.g = name, P, Grid(seed=sum(map(ord, name)) + seed)
        self.dark = P.get('dark', P is DARK)
        self.dir = P.get('dir', 'dark' if P is DARK else 'folk')

    def door(self, x, y, z, face, hinge='left'):
        for h, k in (('lower', 0), ('upper', 1)):
            self.g.set(x, y + k, z, '%s[facing=%s,half=%s,hinge=%s,open=false,powered=false]' % (self.P['door'], OPP[face], h, hinge))

    def bed(self, x, y, z, face):
        dx, dz = DIRS[face]
        self.g.set(x, y, z, '%s_bed[facing=%s,occupied=false,part=foot]' % (self.P['bed'], face), {'id': 'minecraft:bed'}); self.g.set(x + dx, y, z + dz, '%s_bed[facing=%s,occupied=false,part=head]' % (self.P['bed'], face), {'id': 'minecraft:bed'})

    def chest(self, x, y, z, face, kind='chest'):
        self.g.set(x, y, z, '%s[facing=%s,type=single,waterlogged=false]' % (kind, face) if kind == 'chest' else 'barrel[facing=up,open=false]', {'id': 'minecraft:' + kind})

    def torch(self, x, y, z, face):
        self.g.set(x, y, z, '%s[facing=%s]' % ('soul_wall_torch' if self.dark else 'wall_torch', face))

    def house(self, x0, z0, x1, z1, floors, axis, stone=1, jetty=0, h=4):
        """Stone below, timber and plaster above, a steep roof with its gables filled; hollow, floors in."""
        g, P = self.g, self.P
        for f in range(floors):
            j = jetty if f else 0
            a0, b0, a1, b1 = x0 - j * (axis == 'z'), z0 - j * (axis == 'x'), x1 + j * (axis == 'z'), z1 + j * (axis == 'x')
            y0 = f * h
            for x in range(a0, a1 + 1):
                for z in range(b0, b1 + 1):
                    ed = x in (a0, a1) or z in (b0, b1); cor = x in (a0, a1) and z in (b0, b1)
                    g.set(x, y0, z, (M(g, P['base']) if f == 0 else P['beam']('x' if z in (b0, b1) else 'z')) if ed else P['floor'])
                    for y in range(y0 + 1, y0 + h):
                        if not ed:
                            g.set(x, y, z, AIR)
                        elif f < stone:
                            g.set(x, y, z, P['trim'] if cor else M(g, P['base']))
                        else:
                            post = cor or (x - a0) % 3 == 0 and z in (b0, b1) or (z - b0) % 3 == 0 and x in (a0, a1)
                            g.set(x, y, z, P['post'] if post else P['wall'])
        j = jetty if floors > 1 else 0
        a0, b0, a1, b1 = x0 - j * (axis == 'z'), z0 - j * (axis == 'x'), x1 + j * (axis == 'z'), z1 + j * (axis == 'x')
        y0 = floors * h
        for x in range(a0, a1 + 1):
            for z in range(b0, b1 + 1):
                if x in (a0, a1) or z in (b0, b1):
                    g.set(x, y0, z, P['beam']('x' if z in (b0, b1) else 'z'))
                else:
                    g.set(x, y0, z, P['floor'] if floors > 1 or True else AIR)
        u0, u1, v0, v1 = (a0, a1, b0, b1) if axis == 'x' else (b0, b1, a0, a1)
        if P.get('roofkind'):
            return P['roofkind'](self, a0, b0, a1, b1, y0, axis, floors)
        m = (v0 + v1) / 2
        for v in range(v0 - 1, v1 + 2):
            d = min(v - v0, v1 - v); y = y0 + 1 + d
            f = {('x', True): 'south', ('x', False): 'north', ('z', True): 'east', ('z', False): 'west'}[(axis, v < m)]
            for u in range(u0 - 1, u1 + 2):
                p = (u, y, v) if axis == 'x' else (v, y, u)
                g.set(*p, P['roofslab'] + '[type=bottom,waterlogged=false]' if v == m else stair(P['roofst'], f))
                if u in (u0 - 1, u1 + 1) and v != m and d >= 0:
                    g.set(p[0], p[1] - 1, p[2], stair(P['roofst'], OPP[f], 'top'))
                if v == m:
                    g.set(p[0], p[1] - 1, p[2], P['roof'])
                if u in (u0, u1) and d >= 0:
                    for yy in range(y0 + 1, y):
                        g.set(p[0], yy, p[2], P['post'] if v == m or yy == y0 + 1 and False else P['wall'])
                elif u0 < u < u1 and d > 0:
                    for yy in range(y0 + 1, y):
                        g.set(p[0], yy, p[2], AIR)
        return y0

    def window(self, x, y, z, face, wide=1, tall=2, box=False):
        g, P = self.g, self.P; dx, dz = DIRS[face]; sx, sz = abs(dz), abs(dx)
        for w in range(wide):
            for t in range(tall):
                g.set(x + sx * w, y + t, z + sz * w, P['glass'])
            if box:
                g.set(x + sx * w + dx, y - 1, z + sz * w + dz, '%s[facing=%s,half=top,open=false,powered=false,waterlogged=false]' % (P['trap'], face)) if self.dark else g.set(x + sx * w + dx, y - 1, z + sz * w + dz, 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]')
        for w in (-1, wide):
            g.set(x + sx * w + dx, y, z + sz * w + dz, '%s[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % (P['trap'], face)); g.set(x + sx * w + dx, y + 1, z + sz * w + dz, '%s[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % (P['trap'], face))

    def chimney(self, x, z, y0, y1):
        for y in range(y0, y1):
            self.g.set(x, y, z, M(self.g, self.P['base']))
        self.g.set(x, y1, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')

    def ladder(self, x, z, y0, y1, face):
        for y in range(y0, y1 + 1):
            self.g.set(x, y, z, S('ladder', facing=face, waterlogged='false'))

    def save(self, out):
        g = self.g; connect(g)
        ps = [p for p in g.c]
        lo = [min(p[k] for p in ps) for k in range(3)]; hi = [max(p[k] for p in ps) for k in range(3)]
        c = SG.Canvas(self.n, hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, 1)
        c.b = {(x - lo[0], y - lo[1], z - lo[2]): (s.replace('minecraft:', '', 1), g.be.get((x, y, z))) for (x, y, z), s in g.c.items()}
        d = os.path.join(out, 'growth', self.dir); os.makedirs(d, exist_ok=True)
        c.save(os.path.join(d, self.n + '.nbt'))
        return hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, sum(1 for s, _ in c.b.values() if s != 'air')


# ================================================================================================ the plans
def square(P):
    """The middle of the place: the fire, the well or the cage, benches, lamps, the bell."""
    p = Plan('square', P); g = p.g; C = 20
    for x, z, d, a in cells(6.3, C, C):
        g.set(x, 0, z, M(g, ('gravel', 'cobblestone', 'dirt_path') if not p.dark else ('coarse_dirt', 'cobbled_deepslate', 'gravel')) if d < 5.6 else P['stone'])
    g.box(C - 1, 0, C - 1, C + 1, 0, C + 1, P['stone']); g.set(C, 1, C, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if p.dark else 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for d, (dx, dz) in DIRS.items():
        for q in (-1, 0, 1):
            g.set(C + dx * 3 + dz * q, 1, C + dz * 3 + dx * q, stair(P['st'], d))
    for s in (-1, 1):
        for q in (-1, 1):
            x, z = C + s * 4, C + q * 4
            for y in (1, 2, 3):
                g.set(x, y, z, P['fence'])
            g.set(x, 4, z, lantern(P['lamp']))
    if p.dark:
        for y in range(1, 9):
            g.set(C, y, C - 5, 'dark_oak_log[axis=y]')
        for i in range(5):
            for q in (-1, 0, 1):
                g.set(C + q, 7 - i, C - 4, 'black_wool' if abs(q) + abs(i - 2) > 1 else 'gray_wool')
        g.set(C, 9, C - 5, 'skeleton_skull[rotation=0]')
    else:
        g.set(C - 1, 1, C - 5, P['fence']); g.set(C + 1, 1, C - 5, P['fence']); g.set(C - 1, 2, C - 5, P['fence']); g.set(C + 1, 2, C - 5, P['fence'])
        for q in (-1, 0, 1):
            g.set(C + q, 3, C - 5, P['roofslab'] + '[type=bottom,waterlogged=false]' if q else P['plank'])
        g.set(C, 2, C - 5, 'bell[attachment=ceiling,facing=north,powered=false]')
    return p


def home(P, n):
    p = Plan('home_%d' % n, P); g = p.g
    if n == 1:
        x0, z0, x1, z1 = 10, 10, 16, 16; top = p.house(x0, z0, x1, z1, 1, 'x', 0)
        p.door(13, 1, 16, 'south'); g.set(13, 0, 17, stair(P['stonest'], 'north'))
        p.window(11, 2, 16, 'south', 1, 1, True); p.window(15, 2, 16, 'south', 1, 1, True); p.window(10, 2, 13, 'west', 1, 1); p.window(16, 2, 13, 'east', 1, 1)
        p.bed(11, 1, 12, 'north'); p.bed(12, 1, 12, 'north'); p.chest(15, 1, 11, 'south'); g.set(14, 1, 11, 'crafting_table'); g.set(15, 1, 12, 'furnace[facing=west,lit=false]')
        p.chimney(17, 12, 0, 8); g.set(13, 3, 13, lantern(P['lamp'], True)); p.torch(12, 3, 17, 'south')
    elif n == 2:
        x0, z0, x1, z1 = 10, 10, 18, 16; top = p.house(x0, z0, x1, z1, 2, 'x', 1, 1)
        p.door(13, 1, 16, 'south'); g.set(13, 0, 17, stair(P['stonest'], 'north'))
        for x in (11, 16):
            p.window(x, 2, 16, 'south', 1, 1); p.window(x, 2, 10, 'north', 1, 1)
        for x in (12, 15):
            p.window(x - 1 + (x > 13), 6, 17, 'south', 1, 1, True); p.window(x - 1 + (x > 13), 6, 9, 'north', 1, 1)
        p.ladder(17, 11, 1, 4, 'south'); g.set(17, 5, 11, AIR)
        for x in (11, 13, 15):
            p.bed(x, 5, 11, 'north')
        p.chest(11, 1, 11, 'south'); p.chest(11, 5, 15, 'east'); g.set(12, 1, 11, 'crafting_table'); g.set(13, 1, 11, 'smoker[facing=south,lit=false]'); g.set(15, 1, 13, P['fence']); g.set(15, 2, 13, 'oak_pressure_plate[powered=false]' if not p.dark else 'dark_oak_pressure_plate[powered=false]')
        g.set(14, 1, 13, stair(P['st'], 'west')); g.set(16, 1, 13, stair(P['st'], 'east')); g.set(14, 3, 13, lantern(P['lamp'], True)); g.set(14, 7, 13, lantern(P['lamp'], True)); p.chimney(9, 13, 0, 13); p.torch(12, 3, 17, 'south'); g.set(12, 3, 17, AIR)
        p.torch(14, 3, 17, 'south') if False else None
    else:                                                              # two wings at a right angle, a yard between
        p.house(10, 10, 20, 16, 1, 'x', 1); p.house(10, 14, 16, 22, 1, 'z', 1)
        for x in range(11, 16):
            for z in range(14, 18):
                for y in range(1, 4):
                    g.set(x, y, z, AIR)
                g.set(x, 0, z, P['floor'])
        p.door(16, 1, 19, 'east'); g.set(17, 0, 19, stair(P['stonest'], 'west'))
        p.window(12, 2, 22, 'south', 2, 1, True); p.window(18, 2, 16, 'south', 1, 1, True); p.window(12, 2, 10, 'north', 2, 1); p.window(17, 2, 10, 'north', 2, 1); p.window(10, 2, 19, 'west', 2, 1)
        for x in (15, 17, 19):
            p.bed(x, 1, 12, 'north')
        p.chest(11, 1, 21, 'north'); g.set(12, 1, 21, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(11, 1, 11, 'crafting_table'); g.set(12, 1, 11, 'smoker[facing=south,lit=false]'); g.set(13, 3, 19, lantern(P['lamp'], True)); g.set(17, 3, 13, lantern(P['lamp'], True)); p.chimney(21, 13, 0, 8)
        for x in range(17, 22):
            for z in range(17, 23):
                g.set(x, 0, z, M(g, ('grass_block[snowy=false]', P['path'])))
        for q in range(17, 23):
            g.set(22, 1, q, P['fence']); g.set(22, 0, q, 'dirt')
        g.set(19, 1, 21, 'composter[level=0]'); g.set(20, 1, 21, 'hay_block[axis=y]')
    return p


def field(P):
    p = Plan('field', P); g = p.g
    crops = ('wheat[age=3]', 'carrots[age=2]', 'potatoes[age=2]') if not p.dark else ('potatoes[age=2]', 'beetroots[age=1]', 'wheat[age=2]')
    for x in range(10, 23):
        for z in range(10, 21):
            e = x in (10, 22) or z in (10, 20)
            g.set(x, 0, z, 'dirt' if e else 'water[level=0]' if (x - 10) % 4 == 2 and 11 < z < 19 else 'farmland[moisture=7]')
            if e:
                g.set(x, 1, z, P['fence'] if not (z == 20 and x == 16) else '%s_gate[facing=south,in_wall=false,open=false,powered=false]' % P['fence'])
            elif g.get(x, 0, z) == 'minecraft:farmland[moisture=7]':
                g.set(x, 1, z, crops[(x // 4) % 3])
    for x, z in ((10, 10), (22, 10), (10, 20), (22, 20)):
        g.set(x, 2, z, lantern(P['lamp']))
    g.set(16, 1, 15, 'hay_block[axis=y]') if False else None
    return p


def store(P):
    p = Plan('store', P); g = p.g
    p.house(10, 10, 20, 18, 1, 'x', 1, h=5)
    for x in (14, 15, 16):
        for y in range(1, 4):
            g.set(x, y, 18, AIR)
    g.set(14, 4, 18, P['trim']); g.set(15, 4, 18, P['trim']); g.set(16, 4, 18, P['trim'])
    for x in (13, 17):
        for y in range(1, 4):
            g.set(x, y, 18, P['post'])
    p.window(11, 3, 18, 'south', 1, 1); p.window(19, 3, 18, 'south', 1, 1); p.window(12, 3, 10, 'north', 2, 1); p.window(17, 3, 10, 'north', 2, 1)
    for x in (11, 13, 17, 19):
        p.chest(x, 1, 11, 'south')
    for i, (x, z) in enumerate(((11, 14), (11, 15), (12, 15), (19, 14), (19, 15), (18, 15), (11, 16))):
        g.set(x, 1, z, ('hay_block[axis=y]', 'barrel[facing=up,open=false]', P['beam']('x'))[i % 3], {'id': 'minecraft:barrel'} if i % 3 == 1 else None)
        if i % 2 == 0:
            g.set(x, 2, z, ('barrel[facing=up,open=false]', 'hay_block[axis=x]')[i % 4 // 2], {'id': 'minecraft:barrel'} if i % 4 == 0 else None)
    g.set(15, 4, 14, lantern(P['lamp'], True)); p.torch(13, 4, 19, 'south') if False else None
    return p


def forge(P):
    """The gunsmiths' house: the hearth and its stack, benches, racks of barrels, an open porch to work under."""
    p = Plan('forge', P); g = p.g
    p.house(10, 10, 20, 17, 1, 'x', 1, h=5)
    for x in range(10, 21):                                            # the porch
        for z in range(18, 22):
            g.set(x, 0, z, M(g, P['base']))
            for y in range(1, 5):
                g.set(x, y, z, AIR)
        for z in range(18, 23):
            g.set(x, 5 - (z - 18) // 2, z, P['roofslab'] + '[type=%s,waterlogged=false]' % ('top' if (z - 18) % 2 == 0 else 'bottom'))
    for x in (10, 15, 20):
        for y in range(1, 4):
            g.set(x, y, 21, P['post'])
    for x in (14, 15, 16):
        for y in range(1, 4):
            g.set(x, y, 17, AIR)
    for x in range(17, 20):                                            # the hearth
        g.set(x, 1, 11, 'bricks'); g.set(x, 2, 11, 'blast_furnace[facing=south,lit=true]' if x == 18 else 'bricks'); g.set(x, 3, 11, 'bricks')
    for y in range(4, 14):
        for x in (17, 18, 19):
            if y < 8 or x == 18:
                g.set(x, y, 11 if y < 6 else 10, 'bricks')
        g.set(18, y, 10, 'bricks')
    g.set(18, 14, 10, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    for x, s in ((11, 'smithing_table'), (12, 'crafting_table'), (13, 'anvil[facing=west]'), (14, 'stonecutter[facing=south]'), (15, 'grindstone[face=floor,facing=south]')):
        g.set(x, 1, 11, s)
    g.set(18, 1, 14, 'anvil[facing=north]'); g.set(17, 1, 14, 'water_cauldron[level=3]'); p.chest(11, 1, 13, 'east'); p.chest(11, 1, 14, 'east'); g.set(11, 1, 15, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    for z in (12, 13, 14):                                             # guns in their rack
        g.set(19, 2, z + 2, 'iron_bars') if z < 14 else None; g.set(19, 1, z + 2, P['slab'] + '[type=top,waterlogged=false]') if z < 14 else None
    g.set(12, 1, 20, 'anvil[facing=north]'); g.set(13, 1, 20, 'smithing_table'); g.set(18, 1, 19, 'grindstone[face=floor,facing=north]'); g.set(11, 1, 18, 'blast_furnace[facing=south,lit=true]'); g.set(19, 1, 18, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    g.set(15, 4, 14, lantern(P['lamp'], True)); g.set(13, 3, 20, lantern(P['lamp'], True)); g.set(17, 3, 20, lantern(P['lamp'], True)); p.window(12, 3, 17, 'south', 1, 1); p.window(18, 3, 17, 'south', 1, 1); p.window(12, 3, 10, 'north', 2, 1); p.window(10, 3, 13, 'west', 2, 1)
    return p


def tower(P):
    p = Plan('tower', P); g = p.g; C = 20
    for y in range(0, 15):
        r = 2.6 if y > 1 else 3.2
        for x in range(C - 3, C + 4):
            for z in range(C - 3, C + 4):
                m = max(abs(x - C), abs(z - C))
                if y < 2 and m == 3 or m == 2 or y == 0 and m < 3:
                    g.set(x, y, z, P['trim'] if y in (1, 7) or abs(x - C) == abs(z - C) else M(g, P['base']))
                elif m < 2:
                    g.set(x, y, z, P['floor'] if y in (6, 12) and not (x == C - 1 and z == C - 1) else AIR)
    p.door(C, 1, C + 2, 'south'); g.set(C, 1, C + 3, AIR); g.set(C, 0, C + 3, P['stone']); g.set(C, 2, C + 3, AIR)
    p.ladder(C - 1, C - 1, 1, 14, 'south')
    for y in (4, 9):
        for (x, z) in ((C + 2, C), (C - 2, C), (C, C - 2), (C, C + 2)):
            g.set(x, y, z, P['glass']); g.set(x, y + 1, z, P['glass'])
    for x in range(C - 3, C + 4):
        for z in range(C - 3, C + 4):
            m = max(abs(x - C), abs(z - C))
            g.set(x, 15, z, P['floor'] if not (x == C - 1 and z == C - 1) else S('ladder', facing='south', waterlogged='false'))
            if m == 3:
                g.set(x, 14, z, stair(P['stonest'], OPP['east' if x == C + 3 else 'west' if x == C - 3 else 'south' if z == C + 3 else 'north'], 'top'))
                g.set(x, 16, z, P['post'] if abs(x - C) == abs(z - C) else P['stonewall'] if (x + z) % 2 else P['fence'])
                if abs(x - C) == abs(z - C):
                    for y in (17, 18):
                        g.set(x, y, z, P['post'])
    for i in range(5):
        for x in range(C - 4 + i, C + 5 - i):
            for z in range(C - 4 + i, C + 5 - i):
                if max(abs(x - C), abs(z - C)) == 4 - i:
                    g.set(x, 19 + i, z, P['roof'] if i == 4 else stair(P['roofst'], 'west' if x == C + 4 - i else 'east' if x == C - 4 + i else 'north' if z == C + 4 - i else 'south'))
    g.set(C, 24, C, P['fence'])
    g.set(C + 1, 24, C, P['banner']); g.set(C + 2, 24, C, P['banner']); g.set(C, 25, C, P['fence']); g.set(C + 1, 25, C, P['banner'])
    g.set(C, 18, C, lantern(P['lamp'], True)); p.chest(C + 1, 1, C - 1, 'west'); g.set(C + 1, 13, C + 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(C, 5, C, lantern(P['lamp'], True)); g.set(C, 11, C, lantern(P['lamp'], True))
    return p


def tavern(P):
    p = Plan('tavern', P); g = p.g
    p.house(10, 10, 22, 19, 2, 'x', 1, 1)
    p.door(15, 1, 19, 'south', 'right'); p.door(16, 1, 19, 'south', 'left')
    for x in (15, 16):
        g.set(x, 0, 20, stair(P['stonest'], 'north'))
    for x in (12, 19):
        p.window(x, 2, 19, 'south', 1, 1); p.window(x, 2, 10, 'north', 1, 1)
    for x in (11, 14, 17, 20):
        p.window(x, 6, 20, 'south', 1, 1, True); p.window(x, 6, 9, 'north', 1, 1)
    for x in range(12, 18):                                            # the counter
        g.set(x, 1, 12, P['plank'] if x != 14 else 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'} if x == 14 else None)
    for x in range(12, 18, 1):
        g.set(x, 1, 11, AIR); g.set(x, 2, 11, AIR)
    for x, z in ((12, 16), (18, 16), (20, 13)):
        g.set(x, 1, z, P['fence']); g.set(x, 2, z, ('oak' if not p.dark else 'dark_oak') + '_pressure_plate[powered=false]'); g.set(x - 1, 1, z, stair(P['st'], 'west')); g.set(x + 1, 1, z, stair(P['st'], 'east'))
    g.set(11, 1, 11, 'smoker[facing=south,lit=false]'); p.chest(18, 1, 11, 'south'); p.ladder(21, 11, 1, 4, 'south'); g.set(21, 5, 11, AIR)
    for x in (11, 13, 15, 17):
        p.bed(x, 5, 11, 'north')
    for x in (11, 14):
        p.bed(x, 5, 17, 'south')
    for x in (14, 19):
        g.set(x, 3, 15, lantern(P['lamp'], True)); g.set(x, 7, 14, lantern(P['lamp'], True))
    p.chimney(9, 14, 0, 16); g.set(13, 4, 21, P['fence']) if False else None
    return p


def barracks(P):
    p = Plan('barracks', P); g = p.g
    p.house(10, 10, 26, 17, 1, 'x', 1, h=5)
    p.door(18, 1, 17, 'south'); g.set(18, 0, 18, stair(P['stonest'], 'north'))
    for x in (12, 15, 21, 24):
        p.window(x, 3, 17, 'south', 1, 1); p.window(x, 3, 10, 'north', 1, 1)
    for x in range(11, 26, 2):
        p.bed(x, 1, 12, 'north')
    for x in (12, 14, 22, 24):
        g.set(x, 1, 16, P['slab'] + '[type=top,waterlogged=false]'); g.set(x, 2, 16, 'iron_bars')
    p.chest(11, 1, 16, 'north'); p.chest(25, 1, 16, 'north'); g.set(16, 1, 16, 'fletching_table'); g.set(20, 1, 16, 'smithing_table')
    for x in (14, 18, 22):
        g.set(x, 4, 14, lantern(P['lamp'], True))
    for x in range(12, 25, 4):                                         # the yard: butts to shoot at
        g.set(x, 0, 21, P['path']); g.set(x, 1, 21, 'hay_block[axis=y]'); g.set(x, 2, 21, 'target[power=0]')
    return p


def gate(P):
    """A wall's gate: two square towers and the passage between (it is set on the ring, looking out)."""
    p = Plan('gate', P); g = p.g
    for s in (-1, 1):
        cx = 20 + s * 5
        for x in range(cx - 2, cx + 3):
            for z in range(18, 23):
                m = max(abs(x - cx), abs(z - 20))
                for y in range(0, 12):
                    g.set(x, y, z, P['trim'] if m == 2 and (y in (1, 7) or abs(x - cx) == abs(z - 20)) else M(g, P['base']) if m == 2 or y == 0 else P['floor'] if y in (6, 11) and (x, z) != (cx - s, 19) else AIR)
                if m == 2:
                    g.set(x, 12, z, P['stone']); g.set(x, 13, z, P['stonewall']) if (x + z) % 2 else None
        p.ladder(cx - s, 19, 1, 11, 'south')
        for y in (1, 2):
            g.set(cx - s * 2, y, 20, AIR); g.set(cx, y + 6, 20 + 2, P['glass'])
        g.set(cx, 5, 20, lantern(P['lamp'], True)); g.set(cx, 13, 22, lantern(P['lamp']))
        for y in range(4, 10):
            g.set(cx, y, 23, P['banner'] if y % 5 else P['banner'])
    for x in range(18, 23):
        for z in range(18, 23):
            g.set(x, 0, z, M(g, ('cobblestone', 'gravel') if not p.dark else ('cobbled_deepslate', 'gravel')))
            for y in range(1, 6):
                g.set(x, y, z, AIR if not (y == 5 and x in (18, 22)) else stair(P['stonest'], 'west' if x == 18 else 'east', 'top'))
            g.set(x, 6, z, P['stone']); g.set(x, 7, z, P['floor']); g.set(x, 8, z, P['stonewall'] if z in (18, 22) else AIR)
        g.set(x, 5, 20, 'iron_bars'); g.set(x, 4, 20, 'iron_bars') if x in (18, 22) else None
    return p


def bastion(P):
    """A gun's tower: thick, nine high, open to the south over a low sill; its gunner climbs from the back."""
    p = Plan('bastion', P); g = p.g; C = 20
    for y in range(0, 10):
        out = 5 if y < 2 else 4
        for x in range(C - 5, C + 6):
            for z in range(C - 5, C + 6):
                m = max(abs(x - C), abs(z - C))
                if m > out or m == out and abs(x - C) == abs(z - C) and y > 1:
                    continue
                if m >= 3 or y in (0, 9):
                    g.set(x, y, z, P['trim'] if y in (1, 8) or m == 4 and abs(x - C) in (0, 4) and abs(z - C) in (0, 4) else M(g, P['base']) if y < 9 or m >= 3 else P['stone'])
                else:
                    g.set(x, y, z, AIR)
    p.door(C, 1, C - 4, 'north'); g.set(C, 1, C - 3, AIR); g.set(C, 2, C - 3, AIR); g.set(C, 1, C - 5, AIR); g.set(C, 0, C - 5, P['stone'])
    p.ladder(C - 2, C - 2, 1, 9, 'south')
    for x in range(C - 4, C + 5):                                      # behind and beside: a parapet; before it none
        for z in range(C - 4, C + 1):
            if max(abs(x - C), abs(z - C)) == 4 and not abs(x - C) == abs(z - C):
                g.set(x, 10, z, P['stonewall'])
    for x, z in ((C - 4, C - 3), (C + 4, C - 3)):
        g.set(x, 11, z, lantern(P['lamp']))
    g.set(C + 2, 1, C + 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(C + 2, 1, C + 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(C, 8, C, lantern(P['lamp'], True)); g.set(C, 4, C - 3, AIR) if False else None
    for y in (4, 5):
        for x, z in ((C - 4, C), (C + 4, C), (C, C + 4)):
            g.set(x, y, z, P['glass'] if not p.dark else 'iron_bars'); g.set(x + (1 if x < C else -1 if x > C else 0), y, z - (1 if z > C else 0), AIR)
    return p


def keep(P):
    """The castle: a hall with a throne between four round towers, a square donjon behind it, its yard and stair before."""
    p = Plan('keep', P); g = p.g; C = 27
    body, trim = P['base'], P['trim']
    r = P.get('cones') or {'folk': ('blue_terracotta', 'deepslate_tiles'), 'dark': ('black_concrete', 'polished_blackstone')}['dark' if p.dark else 'folk']
    for x in range(C - 12, C + 13):
        for z in range(14, 41):
            g.set(x, 0, z, P['stone'] if (x + z) % 5 else M(g, body))
    h = 11
    for x in range(C - 9, C + 10):                                     # the hall
        for z in range(16, 35):
            ex, ez = x in (C - 9, C + 9), z in (16, 34)
            for y in range(1, h + 1):
                if not (ex or ez):
                    g.set(x, y, z, AIR); continue
                k = (z - 16) % 4 if ex else (x - C) % 4
                but = k == 0 if ex else k == 2
                g.set(x, y, z, trim if but or y in (1, h) else (P['glass'] if not p.dark else 'iron_bars') if 3 < y < 9 and k == (2 if ex else 0) else M(g, body))
                if but and ex and y < h - 1:
                    g.set(x + (1 if x > C else -1), y, z, trim if y < h - 3 else stair(P['stonest'], 'west' if x > C else 'east'))
    for v in range(-10, 11):                                           # its roof
        y = h + 1 + (10 - abs(v))
        for z in range(15, 36):
            g.set(C + v, y, z, P['roofslab'] + '[type=bottom,waterlogged=false]' if v == 0 else stair(P['roofst'], 'east' if v < 0 else 'west')); 
            if abs(v) < 10:
                g.set(C + v, y - 1, z, P['roof'])
            if z in (16, 34) and abs(v) < 9:
                for yy in range(h + 1, y - 1):
                    g.set(C + v, yy, z, M(g, body) if (yy + v) % 6 else trim)
    for y in range(h + 2, h + 8):                                      # a light in the gable
        for x in range(C - 1, C + 2):
            if y < h + 7 or x == C:
                g.set(x, y, 34, P['glass'])
    for q in range(-2, 3):                                             # the great door
        for y in range(1, 8):
            if y < 7 - abs(q) // 2:
                g.set(C + q, y, 34, AIR)
            else:
                g.set(C + q, y, 34, trim)
    for k in range(3):
        for q in range(-3, 4):
            g.set(C + q, 0, 35 + k, P['stone'])
    for z in range(20, 34):                                            # the carpet, columns, the throne
        for x in (C - 1, C, C + 1):
            g.set(x, 0, z, 'red_concrete' if not p.dark else 'black_concrete')
        if z % 4 == 2:
            for s in (-1, 1):
                for y in range(1, h):
                    g.set(C + s * 5, y, z, P['post'] if y not in (1, h - 1) else trim)
                g.set(C + s * 5, h, z, trim); g.set(C + s * 4, 4, z, '%s[facing=%s]' % ('soul_wall_torch' if p.dark else 'wall_torch', 'west' if s < 0 and False else 'east' if s < 0 else 'west'))
        if z % 5 == 0:
            for x in range(C - 8, C + 9):
                g.set(x, h, z, P['beam']('x'))
            for y in range(h - 3, h):
                g.set(C, y, z, 'chain[axis=y,waterlogged=false]')
            g.set(C, h - 4, z, lantern(P['lamp'], True))
            for s in (-1, 1):
                g.set(C + s, h - 3, z, P['fence']); g.set(C + s, h - 4, z, lantern(P['lamp'], True))
    for k in range(3):
        for x in range(C - 4 + k, C + 5 - k):
            for z in range(17, 21 - k):
                g.set(x, 1 + k, z, P['stone'])
            g.set(x, 1 + k, 21 - k, stair(P['stonest'], 'north'))
    w = 'gold_block' if not p.dark else 'gilded_blackstone'
    g.set(C, 4, 18, stair('quartz_stairs' if not p.dark else 'polished_blackstone_stairs', 'south')); g.set(C - 1, 4, 18, w); g.set(C + 1, 4, 18, w); g.set(C - 1, 5, 18, w); g.set(C + 1, 5, 18, w)
    for y in range(4, 9):
        for q in (-1, 0, 1):
            g.set(C + q, y, 17, w if abs(q) and y > 6 or y == 8 else 'red_wool' if not p.dark else 'gray_wool')
    for s in (-1, 1):
        for y in range(3, 10):
            for q in (0, 1):
                g.set(C + s * (6 + q), y, 17, P['banner'] if y > 3 or q == 0 else P['banner'])
        p.chest(C + s * 8, 1, 17, 'south'); p.chest(C + s * 8, 1, 18, 'east' if s < 0 else 'west')
        g.set(C + s * 8, 1, 32, 'smithing_table'); g.set(C + s * 8, 1, 31, 'fletching_table')
    for s in (-1, 1):                                                  # the round towers
        for z, top in ((17, 25), (34, 20)):
            cx = C + s * 11
            K.drum(g, cx, z, 3, 0, top, body, trim, 7, None, True, None, True)
            for y in (6, 7, 13, 14):
                for a in (0, 90, 180, 270):
                    q = K.pol(a, 3, cx, z)
                    if not g.empty(round(q[0]), y, round(q[1])):
                        g.set(q[0], y, q[1], P['glass'] if not p.dark else 'iron_bars')
            K.cone(g, cx, z, top + 1, 4.2, 9, r[0], None, 1.12, P['fence']); g.set(cx, top + 11, z, P['fence']); g.set(cx + 1, top + 11, z, P['banner']); g.set(cx + 2, top + 11, z, P['banner']); g.set(cx, top + 12, z, P['fence'])
            for y in (7, 14):                                          # floors, ladders, a way in from the hall
                for x, zz, d, a in cells(1.9, cx, z):
                    g.set(x, y, zz, P['floor'])
            p.ladder(cx - s, z - (1 if z < 30 else -1) * 0, 1, top - 1, 'west' if s < 0 and False else ('east' if s > 0 else 'west'))
            for y in (1, 2):
                for k in (2, 3, 4):
                    g.set(cx - s * k, y, z + (1 if z < 30 else -1), AIR)
            g.set(cx, 5, z, lantern(P['lamp'], True)) if False else g.set(cx, 6, z, lantern(P['lamp'], True)); g.set(cx, 13, z, lantern(P['lamp'], True))
    for x in range(C - 6, C + 7):                                      # the donjon
        for z in range(6, 17):
            m = max(abs(x - C) / 6, abs(z - 11) / 5)
            for y in range(0, 31):
                wall = abs(x - C) == 6 or z in (6, 16)
                if wall and not (z == 16 and y < 12 and abs(x - C) < 6 and False):
                    cor = abs(x - C) == 6 and z in (6, 16)
                    g.set(x, y, z, trim if cor or y in (1, 9, 17, 25, 30) else (P['glass'] if not p.dark else 'iron_bars') if y % 8 in (4, 5, 6) and (abs(x - C) == 3 and z in (6, 16) and y > 12 or z == 11) else M(g, body))
                elif y in (0, 8, 16, 24, 30):
                    g.set(x, y, z, P['floor'] if (x, z) != (C + 5, 7) else AIR)
                else:
                    g.set(x, y, z, AIR)
            if abs(x - C) == 6 or z in (6, 16):
                g.set(x, 31, z, trim); g.set(x, 32, z, P['stone']) if (x + z) % 2 else None
    p.ladder(C + 5, 7, 1, 30, 'south')
    for q in (-1, 0, 1):
        for y in (1, 2, 3):
            g.set(C - 5, y, 16, AIR if y < 3 else trim); g.set(C - 5, y, 17, AIR) if y < 3 else None
    for x in (C - 4, C - 3):
        p.bed(x, 9, 8, 'north'); 
    p.bed(C, 17, 8, 'north'); p.bed(C + 1, 17, 8, 'north'); p.chest(C - 5, 1, 7, 'south'); p.chest(C - 4, 1, 7, 'south'); p.chest(C - 5, 17, 7, 'south'); g.set(C + 3, 9, 7, 'bookshelf'); g.set(C + 2, 9, 7, 'bookshelf'); g.set(C + 1, 9, 7, 'lectern[facing=south,has_book=false,powered=false]'); g.set(C, 1, 7, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); g.set(C + 1, 1, 7, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    for y in (7, 15, 23, 29):
        g.set(C, y, 11, lantern(P['lamp'], True)); g.set(C - 4, y, 13, lantern(P['lamp'], True))
    for y in range(33, 41):
        g.set(C, y - 2, 11, P['fence'])
    for i in range(5):
        for k in range(7):
            g.set(C + 1 + k, 38 - i, 11, P['banner'] if not (i == 2 and 1 < k < 5) else 'yellow_wool' if not p.dark else 'red_wool')
    for (x, z) in ((C - 7, 38), (C + 7, 38)):                          # braziers at the stair's foot
        g.set(x, 1, z, trim); g.set(x, 2, z, P['stonewall']); g.set(x, 3, z, ('soul_campfire' if p.dark else 'campfire') + '[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    return p


def tent(P):
    p = Plan('home_1', P); g = p.g; w = ('gray_wool', 'gray_wool', 'black_wool', 'brown_wool')
    for x in range(10, 17):
        for z in range(10, 18):
            g.set(x, 0, z, M(g, ('coarse_dirt', 'dark_oak_planks', 'spruce_planks')))
    for i in range(4):
        for z in range(10, 18):
            for x in (10 + i, 16 - i):
                g.set(x, 1 + i, z, M(g, w) if z not in (10, 17) or i == 3 else 'black_wool')
        for x in range(10 + i + 1, 16 - i):
            g.set(x, 1 + i, 10, 'gray_wool')
    for y in range(1, 6):
        g.set(13, y, 9, 'dark_oak_fence'); g.set(13, y, 18, 'dark_oak_fence') if y > 3 else None
    for x, z in ((9, 12), (17, 12), (9, 16), (17, 16)):
        g.set(x, 1, z, 'dark_oak_fence')
    p.bed(12, 1, 12, 'north'); p.bed(14, 1, 12, 'north'); p.chest(13, 1, 11, 'south'); g.set(13, 3, 14, lantern('soul_lantern', True)); g.set(11, 1, 16, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    return p


def pen(P):
    """The beasts' pen: heavy bars, a trough, a shed at the back."""
    p = Plan('field', P); g = p.g
    for x in range(10, 22):
        for z in range(10, 21):
            e = x in (10, 21) or z in (10, 20)
            g.set(x, 0, z, 'cobbled_deepslate' if e else M(g, ('coarse_dirt', 'mud', 'podzol[snowy=false]')))
            if e:
                post = (x - 10) % 4 == 0 and z in (10, 20) or (z - 10) % 5 == 0 and x in (10, 21) or x == 21 and z in (10, 20)
                for y in (1, 2, 3):
                    g.set(x, y, z, 'dark_oak_log[axis=y]' if post else 'iron_bars' if y < 3 else 'dark_oak_slab[type=bottom,waterlogged=false]')
            elif z < 14:
                g.set(x, 4, z, 'dark_oak_slab[type=top,waterlogged=false]')
    for y in (1, 2):
        for x in (15, 16):
            g.set(x, y, 20, 'dark_oak_fence_gate[facing=south,in_wall=false,open=false,powered=false]')
    for x in (12, 13, 14):
        g.set(x, 1, 11, 'hay_block[axis=x]')
    g.set(18, 1, 11, 'water_cauldron[level=3]'); g.set(19, 1, 11, 'water_cauldron[level=3]'); g.set(15, 1, 12, 'bone_block[axis=x]')
    return p


if __name__ == '__main__':
    out = sys.argv[1]
    for P in (FOLK, DARK):
        plans = [square(P)] + ([tent(P), home(P, 2), home(P, 3), pen(P)] if P is DARK else [home(P, 1), home(P, 2), home(P, 3), field(P)]) + [store(P), forge(P), tower(P), tavern(P), barracks(P), gate(P), bastion(P), keep(P)]
        for p in plans:
            print('dark' if P is DARK else 'folk', p.n, p.save(out))
