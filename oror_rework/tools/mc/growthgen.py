"""growthgen.py: a plan the villages and the illagers' camps build after, block by block, as they grow (r113; the user: "村人や邪悪な村人はきちんと銃を作ったり建物建築したり新しい村の場所を探したりして建築する？ 王国の発展まで行ける？"): the Plan, the first two countries' palettes, the field and the pen. In each plan the floor is the layer y 0 (it takes the place of the ground's top block); the door looks south (+z). realm/Realms.java chooses where, turns them and hands them to the builders. All of them are written by growthall.py."""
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
        g = self.g
        import dress
        dress.dress(self)
        connect(g); ps = [p for p in g.c]
        lo = [min(p[k] for p in ps) for k in range(3)]; hi = [max(p[k] for p in ps) for k in range(3)]
        c = SG.Canvas(self.n, hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, 1)
        c.b = {(x - lo[0], y - lo[1], z - lo[2]): (s.replace('minecraft:', '', 1), g.be.get((x, y, z))) for (x, y, z), s in g.c.items()}
        d = os.path.join(out, 'growth', self.dir); os.makedirs(d, exist_ok=True)
        c.save(os.path.join(d, self.n + '.nbt'))
        return hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1, sum(1 for s, _ in c.b.values() if s != 'air')


# ================================================================================================ the plans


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
