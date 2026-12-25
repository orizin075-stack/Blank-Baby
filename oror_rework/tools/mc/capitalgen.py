"""(r113, the user: "王都のお城立て直し", "ヴェルサイユとか有名な建築やマイクラのお城参考に", "それ以外にもKUNさんの建築とか調べて")
The royal castle of the capital, anew. It was a white box seventy blocks high with a barn's roof on it.

    python3 -I tools/mc/capitalgen.py <out dir>          writes castle.nbt (a template) and castle.json (the garrison's posts)
    then tools/citadel/castle.py puts it in the capital's template with the stock of the old castle's chests.

In front, Versailles: a gilded gate, a forecourt between the ministers' wings, narrowing to the marble court in black and
white, brick and white stone under slate and gold, red columns bearing the king's balcony; the hall of mirrors with its
seventeen arches on the garden side, the royal chapel opposite, parterres and basins on both terraces. Behind, Chambord: the
keep with four round towers, halls in a cross about a stair of two spirals that never meet, a forest of roofs, and the
lantern over all. From the KUN server: the tall middle tower that takes its time to climb, never twice the same way; and the
underground empire, houses standing over lava, under the oldest vault of the city.

Coordinates are the capital's own (the castle about 0, 0; the terrace's floor at 74, one stands at 75; the town's ground
64). The throne, the court's posts, the vault at 53 and the inner gates stay where they were.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fortgen as F  # noqa: E402
import kingdomgen as K  # noqa: E402
import royalty as Y  # noqa: E402
from fortgen import VEC, RIGHT, NS, frame, hanging, secret, flamer  # noqa: E402
from structgen import Byte, Double, Float, Int, IntArray, L, OPP, item  # noqa: E402

G, S = 74, 75
F.G, F.S = G, S
K.G, K.S, K.TR = G, S, G
OPEN = 'cave_air'
R, YB, YT = 106, 14, 191          # the canvas: x and z within R, y from YB to YT
foe, arms, suit = K.foe, K.arms, K.suit
GOLD = 'gold_block'
D1, D2 = 36, 17                   # the ancestors' halls, the empire on the lava


class Castle(K.City):
    def __init__(self):
        super().__init__('castle', 2 * R + 1, 192, 2 * R + 1, 1168, ('polished_diorite', 'calcite', 'diorite', 'smooth_quartz'), ('stone_bricks', 'polished_andesite', 'andesite'), 'smooth_quartz', 'spruce_planks', 'dark_oak_log', 'dark_oak',
                         'stone_brick_stairs', 'smooth_quartz_slab', 'diorite_wall', 'lantern', 'blue')
        self.gild, self.pane, self.fence, self.rail = GOLD, 'glass_pane', 'dark_oak_fence', 'diorite_wall[up=true]'
        self.roof = self.roof2 = 'deepslate_tiles'
        self.roofs = 'deepslate_tile'
        self.stock, self.posts = [], []
        self.walls, self.jobs = set(), []             # (r114) the cells of its pale stone; what the kit hangs on it once it stands (royalty.py)

    def ok(self, x, y, z):
        return abs(x) <= R and abs(z) <= R and YB <= y <= YT

    def pale(self, x, y, z):
        """Dressed limestone, one colour to a face (r114); painted by royalty.py."""
        if y < G + 3:
            return 'polished_diorite' if y < G + 2 else 'smooth_quartz'
        self.walls.add((int(x), int(y), int(z)))
        return 'calcite'

    def keep(self, theme, x, y, z, facing, kind='chest'):
        """A place for the old castle's stock."""
        if self.get(x, y, z) is None and self.get(x, y - 1, z):
            self.set(x, y, z, f'{kind}[facing={facing},type=single]' if kind == 'chest' else f'{kind}[facing=up,open=false]')
            self.stock.append((theme, x, y, z))

    def post(self, role, x, y, z, yaw, post):
        self.posts.append({'role': role, 'x': x, 'y': y, 'z': z, 'yaw': yaw, 'post': post})


def gold(c, x, y, z, n=1):
    for k in range(n):
        c.set(x, y + k, z, GOLD)


def urn(c, x, y, z, kind=0):
    """What stands on the balustrades: urns, trophies, now and then a figure."""
    if kind % 3 == 0:
        c.set(x, y, z, 'chiseled_quartz_block'); c.set(x, y + 1, z, 'diorite_wall[up=true]'); c.set(x, y + 2, z, 'lightning_rod[facing=up]')
    elif kind % 3 == 1:
        c.set(x, y, z, 'smooth_quartz'); c.set(x, y + 1, z, GOLD); c.set(x, y + 2, z, 'end_rod[facing=up]')
    else:
        c.set(x, y, z, 'chiseled_quartz_block'); c.set(x, y + 1, z, 'smooth_quartz'); c.set(x, y + 2, z, 'flowering_azalea_leaves[persistent=true]')


def sides(x0, z0, x1, z1, which):
    for n, way, cells in (('n', 'north', [(x, z0) for x in range(x0, x1 + 1)]), ('s', 'south', [(x, z1) for x in range(x0, x1 + 1)]),
                          ('w', 'west', [(x0, z) for z in range(z0, z1 + 1)]), ('e', 'east', [(x1, z) for z in range(z0, z1 + 1)])):
        if n in which:
            yield way, cells


def baluster(c, x0, z0, x1, z1, y, which='nsew', every=6, urns=True):
    """A balustrade one out from the walls' line, a pedestal with an urn over each pier."""
    for way, cells in sides(x0, z0, x1, z1, which):
        n = len(cells); m = n // 2
        for i, (x, z) in enumerate(cells):
            d = abs(i - m)
            pier = d % every == every // 2 or i in (0, n - 1)
            c.set(x, y, z, 'smooth_quartz' if pier else 'diorite_wall[up=true]')
            c.set(x, y + 1, z, 'chiseled_quartz_block' if pier else 'smooth_quartz_slab[type=bottom]')
            if pier and urns:
                urn(c, x, y + 2, z, d // every + (i > m) * 0)


def pile(c, x0, z0, x1, z1, floors, fh, which='nsew', wall='brick', bay=6, y=G, floor=None, inside=True, lit=True, cornice=True):
    """A range of the palace: two walls thick, a rusticated ground storey, pilasters between tall arched windows, brick
    panels framed in white stone (the marble court's way) or all white; keystones and capitals of gold; a full cornice."""
    h = floors * fh
    half = bay // 2
    for t in (0, 1):
        for x, z in frame(x0 + t, z0 + t, x1 - t, z1 - t):
            for k in range(1, h + 1):
                c.set(x, y + k, z, ('smooth_quartz' if k <= fh and k % 3 else 'quartz_bricks' if k <= fh else c.pale(x, y + k, z)) if t == 0 else 'white_terracotta' if (k - 1) % fh > 2 else 'spruce_planks')
    if inside:
        c.cut(x0 + 2, y + 1, z0 + 2, x1 - 2, y + h, z1 - 2)
        for f in range(floors + 1):
            for x in range(x0 + 2, x1 - 1):
                for z in range(z0 + 2, z1 - 1):
                    if f == 0:
                        m = floor(x, z) if floor else 'calcite' if (x + z) % 2 else 'polished_andesite'
                    else:
                        m = ('oak_planks', 'spruce_planks')[((x // 2 + z // 2) + (x % 2 == z % 2)) % 2]
                    c.set(x, y + f * fh, z, m)
    for way, cells in sides(x0, z0, x1, z1, which):
        dx, dz = VEC[way]
        n = len(cells); m = n // 2
        for i, (x, z) in enumerate(cells):
            d = abs(i - m)
            e = d % bay
            e = min(e, bay - e)
            edge = min(i, n - 1 - i)
            pier = e == half or edge <= 1
            if not (e <= 1 and edge > 2) and not pier and wall == 'brick':
                for k in range(fh + 2, h - 1):
                    if (k - 1) % fh > 0:
                        c.set(x, y + k, z, 'bricks')
            if e <= 1 and edge > 2:                                # the window of this bay
                for f in range(floors):
                    b, t = y + f * fh + (1 if f else 2), y + f * fh + fh - (2 if fh > 6 else 1)
                    for k in range(b, t + 1):
                        if k == t and e == 1:
                            a = (i - m) % bay == 1
                            fc = ('west' if not a else 'east') if dz else ('north' if not a else 'south')
                            c.set(x, k, z, f'quartz_stairs[facing={fc},half=top]'); continue
                        c.cut(x, k, z, x, k, z)
                        c.set(x - dx, k, z - dz, c.pane if k > b or not f else c.pane)
                    if e == 0:
                        c.set(x, t + 1, z, GOLD if f == 1 or floors == 1 else 'chiseled_quartz_block')
                        c.put(x + dx, t + 1, z + dz, f'quartz_stairs[facing={OPP[way]},half=top]')
                    if f:
                        c.set(x + dx, b - 1, z + dz, 'smooth_quartz_slab[type=top]'); c.set(x + dx, b, z + dz, 'iron_bars' if f == 1 else 'diorite_wall[up=true]')
            if pier:                                               # the order: a tall pilaster on the ground storey's band
                for k in range(1, h):
                    if k <= fh:
                        c.set(x + dx, y + k, z + dz, 'smooth_quartz' if k % 3 else 'quartz_bricks')
                    else:
                        c.set(x + dx, y + k, z + dz, 'chiseled_quartz_block' if k in (fh + 1, h - 2) else 'quartz_pillar[axis=y]')
                if floors > 1 and edge > 1:
                    c.set(x + dx, y + h - 1, z + dz, 'chiseled_quartz_block' if e == half else 'smooth_quartz')
            for f in range(1, floors):
                c.put(x + dx, y + f * fh, z + dz, 'smooth_quartz' if f == 1 else 'smooth_quartz_slab[type=top]')
            if cornice:
                c.set(x + dx, y + h, z + dz, 'smooth_quartz'); c.put(x + dx, y + h - 1, z + dz, f'quartz_stairs[facing={OPP[way]},half=top]')
    if cornice:
        for x, z in frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
            c.put(x, y + h, z, 'smooth_quartz')
        for x, z in frame(x0 - 2, z0 - 2, x1 + 2, z1 + 2):
            c.put(x, y + h, z, 'smooth_quartz_slab[type=top]')
    if lit and inside:
        w, l = x1 - x0, z1 - z0
        for f in range(1, floors + 1):
            for q in range(5, max(w, l) - 3, 8):
                x, z = (x0 + q, (z0 + z1) // 2) if w >= l else ((x0 + x1) // 2, z0 + q)
                if fh > 9:
                    chandelier(c, x, y + f * fh - 1, z, 2, 3)
                else:
                    c.set(x, y + f * fh - 1, z, 'lantern[hanging=true]')


def chandelier(c, x, y, z, r=2, drop=3):
    for k in range(drop):
        c.set(x, y - k, z, 'chain[axis=y]')
    y -= drop
    c.set(x, y, z, GOLD); c.set(x, y - 1, z, 'lantern[hanging=true]')
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            if abs(a) + abs(b) == r:
                c.set(x + a, y, z + b, 'iron_bars'); c.set(x + a, y + 1, z + b, 'candle[candles=3,lit=true]')
            elif 0 < abs(a) + abs(b) < r and (a == 0 or b == 0):
                c.set(x + a, y, z + b, 'iron_bars')


def mansard(c, x0, z0, x1, z1, y, h=8, bay=6, which='nsew', hidden=(), chim=True):
    """The broken roof: steep slate with round windows in white frames, a line of gold where it breaks, low slate above."""
    k = 0
    for k in range(h):
        i = 0 if k < 2 else (k - 1) // 3 + 1 if k < h - 1 else (h - 2) // 3 + 1
        for x, z in frame(x0 + i, z0 + i, x1 - i, z1 - i):
            c.set(x, y + k, z, K.slate(c, x, y + k, z))
        for x, z in frame(x0 + i + 1, z0 + i + 1, x1 - i - 1, z1 - i - 1):
            c.set(x, y + k, z, 'spruce_planks')
    i = (h - 2) // 3 + 1
    for x, z in frame(x0 + i - 1, z0 + i - 1, x1 - i + 1, z1 - i + 1):
        c.set(x, y + h, z, GOLD if x in (x0 + i - 1, x1 - i + 1) and z in (z0 + i - 1, z1 - i + 1) else 'smooth_quartz')
    j = 0
    while x0 + i + j <= x1 - i - j and z0 + i + j <= z1 - i - j:
        for x, z in frame(x0 + i + j, z0 + i + j, x1 - i - j, z1 - i - j) if x0 + i + j < x1 - i - j and z0 + i + j < z1 - i - j else [(x, z) for x in range(x0 + i + j, x1 - i - j + 1) for z in range(z0 + i + j, z1 - i - j + 1)]:
            c.set(x, y + h + j // 2, z, 'deepslate_tiles'); c.set(x, y + h + j // 2 + 1, z, 'deepslate_tile_slab[type=bottom]') if j % 2 else None
        j += 1
    top = y + h + j // 2
    for way, cells in sides(x0, z0, x1, z1, which):
        dx, dz = VEC[way]
        n = len(cells); m = n // 2
        ax, az = (1, 0) if dz else (0, 1)
        for i_, (x, z) in enumerate(cells):
            d = abs(i_ - m)
            if d % bay == 0 and min(i_, n - 1 - i_) > 3:           # a window in the roof, its gable gilded
                for s in (-1, 0, 1):
                    for q in range(0, 4):
                        for b in range(0, 3):
                            p = (x + ax * s - dx * b, y + q, z + az * s - dz * b)
                            c.set(*p, 'smooth_quartz' if s or q in (0, 3) else (c.pane if b == 0 else 'air'))
                c.cut(x - dx, y + 1, z - dz, x - dx * 2, y + 2, z - dz * 2)
                c.set(x, y + 4, z, GOLD)
                for s, f in ((-1, 'east' if dz else 'south'), (1, 'west' if dz else 'north')):
                    c.set(x + ax * s, y + 4, z + az * s, f'quartz_stairs[facing={f},half=bottom]')
                c.set(x - dx, y + 4, z - dz, 'smooth_quartz_slab[type=bottom]'); c.set(x, y + 5, z, 'lightning_rod[facing=up]')
    if chim:
        along = x1 - x0 >= z1 - z0
        L_ = (x1 - x0) if along else (z1 - z0)
        for q in range(12, L_ - 7, 16):
            for s in (-1, 1):
                x, z = (x0 + q, (z0 + z1) // 2 + s * (z1 - z0) // 5) if along else ((x0 + x1) // 2 + s * (x1 - x0) // 5, z0 + q)
                stack(c, x, z, y + h, top + 4)
    return top


def oeil(c, x, y, z, way):
    """A round window standing out of a steep roof, white, its gable gilded."""
    dx, dz = VEC[way]
    ax, az = (1, 0) if dz else (0, 1)
    for s in range(-2, 3):
        for q in range(0, 5):
            for b in range(0, 5):
                if abs(s) == 2 and q in (0, 4):
                    continue
                p = (x + ax * s - dx * b, y + q, z + az * s - dz * b)
                rim = abs(s) == 2 or q in (0, 4)
                c.set(*p, 'smooth_quartz' if rim else 'glass_pane' if b == 0 else 'air')
    c.set(x, y + 5, z, GOLD); c.set(x, y + 6, z, 'lightning_rod[facing=up]')
    for s, f in ((-1, 'east' if dz else 'south'), (1, 'west' if dz else 'north')):
        c.set(x + ax * s, y + 5, z + az * s, f'quartz_stairs[facing={f},half=bottom]')


def stack(c, x, z, y0, y1):
    """A chimney, brick in white stone, a crown on it."""
    for a in (0, 1):
        for b in (0, 1):
            c.fill(x + a, y0, z + b, x + a, y1, z + b, 'bricks'); c.set(x + a, y1, z + b, 'smooth_quartz'); c.set(x + a, y0 + 3, z + b, 'smooth_quartz')
    c.set(x, y1 + 1, z, 'flower_pot'); c.set(x + 1, y1 + 1, z + 1, 'flower_pot')


def cone(c, cx, cz, r, y, h):
    c.jobs.append(lambda k: k.spire(cx, cz, int(r), y, h, 'dome', p=1.55 if r < 5 else 1.0, flare=1.0 if r < 4 else 1.6, lucarne=r > 5, tip=(GOLD, GOLD, Y.ROD)))


def drum(c, cx, cz, r, y0, top, spire, floors=(), stair=None, doors=(), slits=6, start=0.0, head=4):
    """A round tower: white, ribbed, windows up its sides, corbelled crown with a walk, a pointed roof."""
    for yy in range(y0 + 1, top + 1):
        k = yy - y0
        rr = r + (.8 if k < 3 else .3)
        for x in range(cx - r - 2, cx + r + 3):
            for z in range(cz - r - 2, cz + r + 3):
                q = math.hypot(x - cx, z - cz)
                if q <= rr:
                    if q > r - 2:
                        c.set(x, yy, z, 'stone_bricks' if k < 3 else 'smooth_quartz' if yy in floors else c.pale(x, yy, z) if q > r - .9 else 'white_terracotta')
                    else:
                        c.b.pop((x, yy, z), None)
    for f in [y0] + list(floors) + [top]:
        c.disc(cx, cz, r - 1.7, f, f, lambda x, y, z: 'smooth_quartz' if f == top else 'calcite' if f == y0 and (x + z) % 2 else 'polished_andesite' if f == y0 else 'spruce_planks')
    a, b = (1 if cx < 0 else -1), (1 if cz < KC[1] else -1)          # (which way the keep lies: no window there)
    within = lambda an: (math.cos(math.radians(an)) * a > .2 and math.sin(math.radians(an)) * b > -.45) or (math.sin(math.radians(an)) * b > .2 and math.cos(math.radians(an)) * a > -.45)
    c.jobs.append(lambda k: Y.twelve(k, cx, cz, r, y0, floors, top, within))
    for q in (r + 1.3,):
        for i, (x, z) in enumerate(c.ring(cx, cz, q)):
            c.set(x, top, z, 'smooth_quartz'); c.set(x, top - 1, z, 'quartz_bricks' if i % 2 else 'diorite_wall[up=true]'); c.set(x, top - 2, z, 'diorite_wall[up=true]') if i % 2 else None
            c.set(x, top + 1, z, 'smooth_quartz' if i % 4 == 0 else 'diorite_wall[up=true]'); c.set(x, top + 2, z, 'lantern[hanging=false]') if i % 8 == 0 else None
    if stair:
        r0, r1, slope = stair
        K.spiral(c, cx, cz, r0, r1, y0, top, slope, start, 'smooth_quartz', None, head)
        c.fill(cx, y0 + 1, cz, cx, top + 1, cz, 'quartz_pillar[axis=y]')
        for y in range(y0 + 5, top - 2, 7):
            c.set(cx, y, cz, 'pearlescent_froglight[axis=y]')
    if spire:                                                    # on the walk a drum with windows; on that a spire in two stages, an open lantern between them
        w = r - 2
        for yy in range(top + 1, top + 7):
            for x in range(cx - w - 1, cx + w + 2):
                for z in range(cz - w - 1, cz + w + 2):
                    q = math.hypot(x - cx, z - cz)
                    if w - 1 < q <= w + .3:
                        c.set(x, yy, z, c.pale(x, yy, z) if yy < top + 6 else 'smooth_quartz')
                    elif q <= w - 1 and not c.get(x, yy, z):
                        c.b.pop((x, yy, z), None)
        for p, q_ in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            for v in (top + 3, top + 4):
                x, z = cx + round(p * w * .72), cz + round(q_ * w * .72)
                c.set(x, v, z, c.pane)
        for p, q_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for q in (w, w - 1):
                c.cut(cx + p * q, top + 1, cz + q_ * q, cx + p * q, top + 2, cz + q_ * q)
        c.jobs.append(lambda k: k.lanterned(cx, cz, w + 1, top + 7, spire, 'dome', 'trim', needles=0))
    for way, y in doors:
        dx, dz = VEC[way]
        ax, az = abs(dz), abs(dx)
        for q in range(r - 3, r + 3):
            for s in (-1, 0, 1):
                c.cut(cx + dx * q + ax * s, y, cz + dz * q + az * s, cx + dx * q + ax * s, y + 2 + (s == 0), cz + dz * q + az * s)
                if c.get(cx + dx * q + ax * s, y - 1, cz + dz * q + az * s) is None and q <= r:
                    c.set(cx + dx * q + ax * s, y - 1, cz + dz * q + az * s, 'smooth_quartz')


def way(c, x0, z0, x1, z1, y=S, h=4, floor='polished_andesite', arch=True):
    """A way through walls: opened, floored, its head squared with white stone."""
    c.cut(x0, y, z0, x1, y + h - 1, z1)
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            c.set(x, y - 1, z, floor)
            if c.get(x, y + h, z):
                c.set(x, y + h, z, 'smooth_quartz')


# ================================================================================================ the ground
def terrace(c):
    """The platform: solid but for the halls under it; its face an orangery's tall arches; steps up to it through the gates."""
    for x in range(-93, 94):
        for z in range(-93, 94):
            e = max(abs(x), abs(z))
            c.set(x, 64, z, 'stone_bricks' if e < 91 else 'grass_block')
            if e > 90:
                continue
            for y in range(65, G):
                c.set(x, y, z, ('smooth_quartz' if (y - 65) % 3 else 'quartz_bricks') if e == 90 else 'stone_bricks')
            u, v = x % 8, z % 8
            c.set(x, G, z, 'polished_andesite' if u == 0 or v == 0 else 'smooth_stone' if (u + v) % 2 else 'stone')
    for way_, cells in sides(-91, -91, 91, 91, 'nsew'):
        dx, dz = VEC[way_]
        for i, (x, z) in enumerate(cells):
            d = abs(i - 91)
            e = d % 9
            e = min(e, 9 - e)
            if way_ in ('north', 'south') and d < 9:
                continue
            if e == 4 or d > 88:                                 # piers
                for y in range(65, G):
                    c.set(x, y, z, 'smooth_quartz' if (y - 65) % 3 else 'quartz_bricks')
                c.set(x + dx, 65, z + dz, 'stone_bricks'); c.set(x + dx, 66, z + dz, f'stone_brick_stairs[facing={OPP[way_]},half=bottom]')
            else:                                                  # an arch, glazed and lit from within
                t = 71 - (e == 3)
                for y in range(66, t + 1):
                    c.set(x - dx, y, z - dz, 'glass' if (y - 66) % 3 else 'white_stained_glass'); c.set(x - dx * 2, y, z - dz * 2, 'ochre_froglight' if e == 0 and y in (68, 70) else 'smooth_quartz')
                c.set(x, 72, z, 'smooth_quartz' if e else GOLD); c.set(x, 71, z, 'quartz_stairs[facing=%s,half=top]' % (('west' if (i - 91) % 9 in (3, 6) and (i - 91) % 9 > 4 else 'east') if dz else ('north' if (i - 91) % 9 > 4 else 'south'))) if e == 3 else None
            c.set(x, 73, z, 'smooth_quartz'); c.set(x + dx, G, z + dz, 'smooth_quartz_slab[type=top]'); c.set(x, G, z, 'smooth_quartz')
    baluster(c, -91, -91, 91, 91, S, 'nsew', 9)
    # the ground about the foot of it, a hedge under the arches
    for x, z in frame(-93, -93, 93, 93):
        c.put(x, 65, z, 'azalea_leaves[persistent=true]' if (x + z) % 4 else 'flowering_azalea_leaves[persistent=true]')
    # the way in, south, and the king's own, north: ten steps cut into the platform under a gate
    for sz, w in ((1, 8), (-1, 5)):
        f = 'north' if sz > 0 else 'south'
        for q in range(90, 107):                                   # the paving before them, the old ramps gone
            for x in range(-13, 14):
                z = sz * q
                if q > 93 and abs(x) > (12 if sz > 0 else 9):
                    continue
                for y in range(65, 80):
                    c.set(x, y, z, 'air')
                c.set(x, 64, z, 'polished_andesite' if abs(x) <= w else 'stone_bricks') if q > 91 else None
        for k in range(10):
            z = sz * (95 - k)
            for x in range(-w - 2, w + 3):
                if abs(x) <= w:
                    c.cut(x, 65 + k, z, x, G + 6, z)
                    for y in range(65, 65 + k):
                        c.set(x, y, z, 'stone_bricks')
                    c.set(x, 65 + k, z, ('quartz_stairs' if abs(x) in (0, w) or abs(x) == 1 else 'stone_brick_stairs') + f'[facing={f},half=bottom]')
                else:
                    for y in range(65, max(66 + k, G + 1 if q <= 91 else 66 + k) if z * sz <= 91 else 66 + k):
                        c.set(x, y, z, 'smooth_quartz')
                    if abs(x) == w + 1:
                        y = (G if z * sz <= 91 else 65 + k) + 1
                        c.set(x, y, z, 'diorite_wall[up=true]')
        for s in (-1, 1):
            c.fill(s * (w + 2), 65, sz * 96, s * (w + 1), 67, sz * 97, 'smooth_quartz'); urn(c, s * (w + 1), 68, sz * 96, 1); urn(c, s * (w + 2), 68, sz * 97, 0)
            for x in range(-w - 2, w + 3):
                pass


def gate(c):
    """The gilded gate across the top of the steps, two guardhouses under domed roofs by it."""
    for s in (-1, 1):
        x0, x1 = sorted((s * 11, s * 21))
        pile(c, x0, 80, x1, 90, 1, 8, 'nsew', 'white', 6)
        mansard(c, x0, 80, x1, 90, G + 9, 6, 6, 'ns', chim=False)
        cx = (x0 + x1) // 2
        c.set(cx, G + 18, 85, GOLD); c.set(cx, G + 19, 85, GOLD); c.set(cx, G + 20, 85, 'lightning_rod[facing=up]')
        way(c, x0 if s > 0 else x1 - 1, 84, x0 + 1 if s > 0 else x1, 86, S, 3)
        for z in (82, 88):
            c.keep('armoury', cx + s * 3, S, z, 'west' if s > 0 else 'east')
        c.bed(cx, S, 83, 'red', 'north'); c.set(cx, G + 8, 85, 'lantern[hanging=true]')
        hanging(c, cx - 1, G + 7, 91, 3, 5, 'blue', 'yellow')
    for x in range(-10, 11):                                       # the grille
        u = abs(x)
        z = 84
        if u in (4, 10, 9, 5):
            c.fill(x, S, z, x, S + 8, z, 'smooth_quartz' if u in (5, 9) else 'quartz_pillar[axis=y]')
            if u in (4, 10):
                c.set(x, S + 9, z, 'chiseled_quartz_block'); c.set(x, S + 10, z, GOLD)
        elif u < 4:
            for y in range(S + 6, S + 9 - (u == 3)):
                c.set(x, y, z, 'iron_bars')
            c.set(x, S + 9 - (u == 3), z, GOLD)
        else:
            for y in range(S, S + 6):
                c.set(x, y, z, 'iron_bars'); 
            c.set(x, S + 6, z, GOLD); c.set(x, S + 7, z, 'lightning_rod[facing=up]')
    for x, y in ((0, 10), (0, 11), (0, 12), (-1, 11), (1, 11), (-2, 10), (2, 10), (0, 13)):
        c.set(x, S + y, 84, GOLD if (x, y) != (0, 11) else 'lapis_block')
    for s in (-1, 1):                                              # and railings on to the wings of the ministers
        for x in range(22, 44):
            c.set(s * x, S, 85, 'smooth_quartz'); c.set(s * x, S + 1, 85, 'iron_bars'); c.set(s * x, S + 2, 85, 'iron_bars'); c.set(s * x, S + 3, 85, 'lightning_rod[facing=up]' if x % 2 else GOLD)
            if x % 7 == 0:
                c.fill(s * x, S, 85, s * x, S + 4, 85, 'smooth_quartz'); c.set(s * x, S + 5, 85, GOLD)


def courts(c):
    """The forecourt in pale setts with a round basin; then the marble court, black and white, a step of white round it."""
    for x in range(-43, 44):
        for z in range(47, 84):
            if c.get(x, S, z):
                continue
            q = math.hypot(x, z - 72)
            c.set(x, G, z, 'polished_andesite' if abs(x) <= 3 or 9 < q < 11 else 'smooth_stone' if (x // 2 + z // 2) % 3 else 'andesite')
    for x in range(-21, 22):
        for z in range(47, 63):
            m = min(21 - abs(x), z - 47, 62 - z)
            c.set(x, G, z, 'smooth_quartz' if m == 0 else 'polished_blackstone' if (x // 2 + z // 2) % 2 == 0 else 'calcite')
            if (x % 8, z % 8) == (4, 6) and m > 1:
                c.set(x, G, z, 'polished_granite')
    # the basin: three rings and a gilded group
    for x in range(-9, 10):
        for z in range(63, 82):
            q = math.hypot(x, z - 72)
            if q <= 7.4:
                c.set(x, G - 1, z, 'prismarine_bricks'); c.set(x, G, z, 'water' if 3.4 < q <= 6.4 else 'smooth_quartz')
                if q > 6.4:
                    c.set(x, S, z, 'smooth_quartz_slab[type=bottom]')
                elif q <= 3.4:
                    c.set(x, S, z, 'water' if 1.6 < q <= 2.6 else 'smooth_quartz')
                    if q <= 1.6:
                        c.set(x, S + 1, z, 'smooth_quartz' if q > .5 else 'quartz_pillar[axis=y]')
    c.fill(0, S + 1, 72, 0, S + 3, 72, 'quartz_pillar[axis=y]'); c.set(0, S + 4, 72, GOLD); c.set(0, S + 5, 72, 'sea_lantern')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.set(a, S + 2, 72 + b, 'waxed_cut_copper'); c.set(a * 3, S + 1, 72 + b * 3, GOLD); c.set(a * 5, G, 72 + b * 5, 'sea_lantern')
    for s in (-1, 1):
        for z in (66, 78):
            obelisk(c, s * 26, z)
        for x, z in ((16, 65), (16, 79), (34, 65), (34, 79)):
            lampost(c, s * x, z)


def obelisk(c, x, z):
    """A bed of flowers round a needle of white stone."""
    for a in range(-3, 4):
        for b in range(-3, 4):
            q = max(abs(a), abs(b))
            if abs(a) + abs(b) > 5:
                continue
            c.set(x + a, G, z + b, 'grass_block' if q < 3 and abs(a) + abs(b) < 5 else 'smooth_quartz')
            if q == 3 or abs(a) + abs(b) == 5:
                c.set(x + a, S, z + b, 'smooth_quartz_slab[type=bottom]')
            elif q == 2:
                c.set(x + a, S, z + b, ('white_tulip', 'red_tulip', 'cornflower')[(a + b) % 3])
    for a in range(-1, 2):
        for b in range(-1, 2):
            c.set(x + a, S, z + b, 'chiseled_quartz_block' if a and b else 'smooth_quartz'); c.set(x + a, S + 1, z + b, 'smooth_quartz_slab[type=bottom]')
    c.set(x, S + 1, z, GOLD); c.fill(x, S + 2, z, x, S + 8, z, 'quartz_pillar[axis=y]'); c.set(x, S + 9, z, GOLD); c.set(x, S + 10, z, 'lightning_rod[facing=up]')


def lampost(c, x, z, y=S):
    c.set(x, y, z, 'smooth_quartz'); c.set(x, y + 1, z, 'diorite_wall[up=true]'); c.set(x, y + 2, z, 'diorite_wall[up=true]'); c.set(x, y + 3, z, GOLD)
    c.set(x, y + 4, z, 'lantern[hanging=false]')
    for a, b in ((1, 0), (-1, 0)):
        c.set(x + a, y + 3, z + b, 'chain[axis=x]'); c.set(x + a, y + 2, z + b, 'lantern[hanging=true]')


# ================================================================================================ Versailles
def audience(c):
    """The hall of the throne: 29 wide between red marble columns, a vault of gold and night."""
    x1, z0, z1, H = 17, -38, 44, 32
    def pave(x, z):
        u, v = abs(x) % 10, z % 10
        return 'polished_blackstone' if (u + v) % 10 == 0 or (u - v) % 10 == 0 else 'polished_granite' if (u, v) in ((5, 0), (0, 5)) else 'calcite' if (x + z) % 2 else 'smooth_quartz'
    pile(c, -x1, z0, x1, z1, 1, H, '', 'white', 8, floor=pave, lit=False, cornice=False)
    for s in (-1, 1):                                              # windows high over the ranges beside it
        w = 'west' if s < 0 else 'east'
        for z in range(z0 + 5, z1 - 4, 8):
            K.window(c, s * x1, S + 23, z, w, 3, 8, 2, 'glass_pane', True, True)
            c.fill(s * (x1 + 1), S + 23, z - 3, s * (x1 + 1), S + 30, z - 3, 'quartz_pillar[axis=y]') if z > z0 + 6 else None
            urn(c, s * (x1 + 1), S + 31, z - 3, 1) if False else None
        for z in range(z0, z1 + 1):
            c.set(s * (x1 + 1), G + H, z, 'smooth_quartz'); c.put(s * (x1 + 1), G + H - 1, z, f'quartz_stairs[facing={"east" if s < 0 else "west"},half=top]')
    K.hip(c, -x1, z0, x1, z1, G + H + 1, 1.55, 1, flat=12)
    for z in range(z0 + 9, z1 - 6, 8):
        for s in (-1, 1):
            oeil(c, s * (x1 - 2), G + H + 5, z, 'west' if s < 0 else 'east')
    ridge = max(y for y in range(G + H, YT) if c.get(0, y, 0))
    for z in range(z0 + 14, z1 - 13):
        for x in (-6, 6):
            y = next((y for y in range(ridge + 1, G + H, -1) if c.get(x, y, z)), None)
            if y and z % 4 == 0:
                c.set(x, y + 1, z, GOLD); c.set(x, y + 2, z, 'lightning_rod[facing=up]')
    # columns: polished granite, their feet and heads gilded; a gallery's line over them
    for z in list(range(-20, 41, 8)):
        for x in (-11, 11):
            c.set(x, S, z, 'chiseled_quartz_block'); c.fill(x, S + 1, z, x, S + 13, z, 'polished_granite'); c.set(x, S + 1, z, GOLD); c.set(x, S + 14, z, GOLD); c.set(x, S + 15, z, 'chiseled_quartz_block')
            for a, b, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                c.set(x + a, S, z + b, f'quartz_stairs[facing={f},half=bottom]') if not (abs(x + a) == 10 and False) else None
                c.set(x + a, S + 15, z + b, f'quartz_stairs[facing={f},half=top]')
    for z in range(z0 + 2, z1 - 1):
        for s in (-1, 1):
            c.set(s * 11, S + 16, z, 'smooth_quartz'); c.set(s * 11, S + 17, z, GOLD if z % 4 == 0 else 'quartz_bricks')
            for x in range(12, 16):
                c.set(s * x, S + 17, z, 'smooth_quartz' if x < 15 else 'quartz_bricks'); 
                c.set(s * x, S + 16, z, 'polished_diorite') if z % 8 == 4 else None
    for x in range(-15, 16):                                       # the vault: a night sky in a frame of gold
        for z in range(z0 + 2, z1 - 1):
            h = 20 + math.sqrt(max(0, 1 - (x / 16.4) ** 2)) * 10
            rib = z % 8 == 4
            u, v = abs(x) / 4.2, ((z - 4) % 8 - 4) / 3.4
            for y in range(int(h) - rib, int(h) + 2):
                m = 'quartz_bricks' if rib else GOLD if int(h) == y and abs(abs(x) - 5) < .6 else 'smooth_quartz' if abs(x) > 5 else 'glowstone' if (x * 5 + z * 3) % 13 == 0 else 'blue_concrete' if (x + z) % 3 else 'blue_terracotta'
                c.set(x, S + y, z, m)
            for y in range(int(h) + 2, 31):
                c.b.pop((x, S + y, z), None)
    for z in range(-16, 40, 8):
        chandelier(c, 0, S + 28, z, 3, 12)
        for s in (-1, 1):
            c.set(s * 13, S + 16, z, 'lantern[hanging=true]')
    for z in range(z0 + 5, z1 - 4, 8):                             # hangings between, busts under them
        for s, f in ((-1, 'east'), (1, 'west')):
            for q in range(-1, 2):
                c.fill(s * 15, S + 5, z + q, s * 15, S + 12, z + q, 'blue_wool' if q else 'yellow_wool'); c.set(s * 15, S + 13, z + q, GOLD)
            c.set(s * 15, S, z + 4, 'smooth_quartz'); c.set(s * 15, S + 1, z + 4, 'chiseled_quartz_block'); c.set(s * 15, S + 2, z + 4, 'lantern[hanging=false]')
    for x in range(-3, 4):
        for z in range(-20, 44):
            c.put(x, S, z, 'yellow_carpet' if abs(x) == 3 else 'blue_carpet')
    # the dais (the king stands at 0, 79, -28; the court at 78 about him)
    for t in range(3):
        c.fill(-11, S + t, -36, 11, S + t, -22 - t, 'polished_blackstone' if t < 2 else 'smooth_quartz')
        for x in range(-11, 12):
            c.set(x, S + t, -21 - t, 'quartz_stairs[facing=north,half=bottom]')
    for x in range(-3, 4):
        for z in range(-28, -23):
            c.put(x, S + 3, z, 'yellow_carpet' if abs(x) == 3 else 'blue_carpet')
    c.set(0, S + 3, -28, GOLD); c.set(0, S + 4, -28, None) if False else c.b.pop((0, S + 4, -28), None)
    for x in (-1, 1):
        c.set(x, S + 3, -28, 'polished_blackstone_bricks'); c.set(x, S + 4, -28, 'gilded_blackstone')
    c.fill(-1, S + 3, -29, 1, S + 7, -29, 'polished_blackstone'); c.fill(0, S + 4, -29, 0, S + 7, -29, 'red_wool'); c.fill(-1, S + 8, -29, 1, S + 8, -29, GOLD); c.set(0, S + 9, -29, GOLD)
    for x in range(-9, 10):                                       # the screen: a sun with its rays, the canopy on two columns
        for y in range(S + 3, S + 24):
            q, a = math.hypot(x, y - S - 14), math.atan2(y - S - 14, x)
            ray = abs(math.sin(a * 6)) < .28
            c.set(x, y, -33, GOLD if q < 2.6 or (ray and q < 7.6) else 'quartz_pillar[axis=y]' if abs(x) in (9, 8) else 'blue_wool' if y < S + 23 else 'smooth_quartz')
    for x in (-5, 5):
        c.fill(x, S + 3, -30, x, S + 12, -30, 'polished_granite'); c.set(x, S + 3, -30, GOLD); c.set(x, S + 12, -30, GOLD)
    for x in range(-6, 7):
        for z in range(-32, -26):
            if c.get(x, S + 13, z) is None:
                c.set(x, S + 13, z, 'blue_wool' if z > -32 else 'smooth_quartz')
        c.set(x, S + 12, -27, 'yellow_wool' if x % 2 else 'blue_wool') if abs(x) != 5 else None
    for x in (-8, 8):
        c.set(x, S + 3, -24, 'polished_blackstone_bricks'); c.set(x, S + 4, -24, GOLD); c.set(x, S + 5, -24, 'candle[candles=4,lit=true]')
    for s in (-1, 1):
        for z in (-20, -36):
            pass


def front(c):
    """The front on the marble court: red columns bearing the king's balcony, three tall doors over it, statues against the
    roof and the sun in the gable. (No clock.)"""
    z = 44
    c.fill(-17, G + 1, z + 1, 17, G + 32, z + 2, lambda x, y, q: 'smooth_quartz' if (y - G) % 8 == 0 else c.pale(x, y, q))
    for x in range(-17, 18):
        u = abs(x)
        for y in range(S, G + 33):
            k = y - G
            if u in (5, 6, 11, 12, 16, 17):
                c.set(x, y, z + 3, 'quartz_pillar[axis=y]' if k not in (1, 9, 10, 30) else 'chiseled_quartz_block' if k != 30 else GOLD)
            elif 13 <= u <= 15 and 11 < k < 30 and k % 9 not in (0, 1) or 13 <= u <= 15 and 2 < k < 8:
                c.set(x, y, z + 2, 'bricks')
    def arch(cx, w, y0, h, pane='glass_pane', gild=True):
        for x in range(cx - w, cx + w + 1):
            t = y0 + h - (1 if abs(x - cx) == w and w > 0 else 0)
            c.cut(x, y0, z - 1, x, t, z + 2)
            if pane:
                for y in range(y0, t + 1):
                    c.set(x, y, z, pane)
            c.set(x, t + 1, z + 2, GOLD if x == cx and gild else 'smooth_quartz')
    arch(0, 3, S, 6, None); arch(-8, 1, S, 5, None); arch(8, 1, S, 5, None)
    for cx, w in ((0, 3), (-8, 1), (8, 1)):
        for x in range(cx - w, cx + w + 1):
            for q in range(z - 1, z + 3):
                c.set(x, G, q, 'polished_blackstone')
    # the balcony on eight red columns
    for x in range(-13, 14):
        for q in range(z + 3, z + 8):
            c.set(x, G + 9, q, 'smooth_quartz'); c.set(x, G + 8, q, 'smooth_quartz_slab[type=top]') if q == z + 7 else None
            if q == z + 7 or abs(x) == 13:
                c.set(x, G + 10, q, 'iron_bars' if x % 4 else GOLD); c.set(x, G + 11, q, 'lightning_rod[facing=up]') if x % 4 == 0 else None
    for x in (-12, -10, -5, -4 + 0, 4, 5, 10, 12):
        if abs(x) == 4:
            continue
        c.set(x, S, z + 6, 'chiseled_quartz_block'); c.fill(x, S + 1, z + 6, x, S + 6, z + 6, 'polished_granite'); c.set(x, S + 7, z + 6, GOLD)
    for cx, w in ((0, 3), (-8, 2), (8, 2)):
        arch(cx, w, G + 10, 11 if w == 3 else 9)
    way(c, -1, z - 1, 1, z + 2, G + 10, 3, 'smooth_quartz')
    for cx, w in ((0, 2), (-8, 1), (8, 1)):
        arch(cx, w, G + 24, 5)
    # attic and gable
    for x in range(-18, 19):
        for q in range(z - 1, z + 5):
            c.set(x, G + 33, q, 'smooth_quartz')
        c.set(x, G + 34, z + 3, 'smooth_quartz' if abs(x) % 6 == 5 else 'diorite_wall[up=true]')
        c.set(x, G + 35, z + 3, 'smooth_quartz_slab[type=bottom]')
    for k in range(0, 9):
        w = 10 - k
        c.fill(-w, G + 34 + k, z - 1, w, G + 34 + k, z + 2, 'smooth_quartz')
        for s in (-1, 1):
            c.set(s * (w + 1), G + 34 + k, z + 2, GOLD); c.set(s * (w + 1), G + 34 + k, z + 1, 'quartz_stairs[facing=%s,half=bottom]' % ('east' if s < 0 else 'west'))
    c.set(0, G + 43, z + 2, GOLD); c.set(0, G + 44, z + 2, 'lightning_rod[facing=up]')
    for x in range(-6, 7):
        for y in range(G + 34, G + 42):
            q, a = math.hypot(x, y - G - 37), math.atan2(y - G - 37, x)
            if q < 1.8 or abs(math.sin(a * 4)) < .3 and q < 4.2:
                c.set(x, y, z + 2, GOLD)
    for x in (-17, -11, 11, 17):
        urn(c, x, G + 36, z + 3, 1)


def figure(c, x, y, z):
    c.set(x, y, z, 'smooth_quartz'); c.fill(x, y + 1, z, x, y + 3, z, 'polished_diorite'); c.set(x, y + 4, z, 'calcite')
    c.set(x + 1, y + 3, z, 'diorite_wall[up=true]'); c.set(x - 1, y + 3, z, 'diorite_wall[up=true]'); c.set(x + 1, y + 4, z, 'end_rod[facing=up]')


def ranges(c):
    """The palace's body: rooms of state beside the hall, the brick wings on the marble court, the ministers' wings."""
    for s in (-1, 1):
        X = lambda a: s * a
        a0, a1 = sorted((X(17), X(31)))
        b0, b1 = sorted((X(22), X(44)))
        m0, m1 = sorted((X(44), X(58)))
        out, inn = ('w', 'e') if s < 0 else ('e', 'w')
        pile(c, a0, -38, a1, 6, 3, 7, 'n' + out, 'brick')
        for x in range(a0 + 2, a1 - 1):                           # its roof a terrace under the hall's windows
            for z in range(-36, 5):
                c.set(x, G + 21, z, 'smooth_quartz' if (x + z) % 2 else 'polished_andesite')
        baluster(c, a0, -38, a1, 6, G + 22, 'n' + out, 6)
        pile(c, b0, 6, b1, 62, 3, 7, 'ns' + out + inn, 'brick')
        mansard(c, b0, 6, b1, 62, G + 22, 8, 6, 'ns' + out + inn)
        for k in range(3):                                         # the brick side's end on the court: a portico
            None
        pile(c, m0, 40, m1, 86, 2, 7, 'nsew', 'brick')
        mansard(c, m0, 40, m1, 86, G + 15, 7, 6)
        # the pavilion at its end, a temple's front to the forecourt and the town
        p0, p1 = sorted((X(43), X(61)))
        pile(c, p0, 68, p1, 88, 2, 9, 'nsew', 'white', 6)
        baluster(c, p0 - 1, 67, p1 + 1, 89, G + 19, 'nsew', 6)
        cx = (p0 + p1) // 2
        c.jobs.append(lambda k, a=p0, b=p1: Y.squaredome(k, a + 2, 70, b - 2, 86, G + 20, 11))
        for k in range(7):                                         # its pediment, south
            w = 8 - k
            c.fill(cx - w, G + 20 + k, 88, cx + w, G + 20 + k, 89, 'smooth_quartz'); c.set(cx - w - 1, G + 20 + k, 89, GOLD); c.set(cx + w + 1, G + 20 + k, 89, GOLD)
        for a, b in ((0, 22), (-1, 22), (1, 22), (0, 23), (0, 21), (-2, 21), (2, 21)):
            c.set(cx + a, G + b, 89, GOLD if b != 22 or a else 'lapis_block')
    # ---- the ways through
    for s in (-1, 1):
        X = lambda a: s * a
        for z in (-14, 2, 22):                                     # hall and rooms of state (the wing at 22)
            way(c, X(15), z - 1, X(24 if z > 6 else 18), z + 1, S, 4)
        for f in range(3):                                         # rooms of state and wing, storey by storey
            way(c, X(25), 4, X(27), 8, S + 7 * f, 3, 'polished_andesite' if not f else 'spruce_planks')
        for f in range(2):
            way(c, X(42), 51, X(46), 53, S + 7 * f, 3, 'polished_andesite' if not f else 'spruce_planks')
        way(c, X(30), -17, X(31), -15, S, 4)                       # to the inner garden
        way(c, X(22), 53, X(23), 55, S, 4)                         # to the marble court
        way(c, X(57), 49, X(58), 51, S, 4); way(c, X(43), 77, X(44), 79, S, 5); way(c, X(60), 77, X(61), 79, S, 5)
        way(c, X(52) - 1, 66, X(52) + 1, 70, S, 4); way(c, X(52) - 1, 66, X(52) + 1, 70, S + 9 - 2, 3, 'spruce_planks') if False else None
        c.cut(*sorted((X(45), X(57)))[:1], S, 68, sorted((X(45), X(57)))[1], S + 5, 69) if False else None
        # the great stairs, one in each brick wing and each ministers' wing
        K.spiral(c, X(33), 14, 1.4, 5.0, G, G + 21, 3.4, 1.2, 'smooth_quartz'); c.fill(X(33), S, 14, X(33), G + 20, 14, 'quartz_pillar[axis=y]')
        for y in (G + 5, G + 12, G + 19):
            c.set(X(33), y, 14, 'pearlescent_froglight[axis=y]')
        K.spiral(c, X(51), 60, 1.2, 4.4, G, G + 7, 2.6, 2.0, 'smooth_quartz'); c.fill(X(51), S, 60, X(51), G + 11, 60, 'quartz_pillar[axis=y]'); c.set(X(51), G + 5, 60, 'pearlescent_froglight[axis=y]')
        K.spiral(c, X(52), 78, 1.2, 4.4, G, G + 9, 2.6, 2.0, 'smooth_quartz'); c.fill(X(52), S, 78, X(52), G + 14, 78, 'quartz_pillar[axis=y]'); c.set(X(52), G + 6, 78, 'pearlescent_froglight[axis=y]')


def mirrors(c):
    """West: the hall of mirrors, seventeen arches to the garden and seventeen of glass to answer them. East: the gallery of
    battles in the same dress, and the royal chapel."""
    def parquet(x, z):
        return ('spruce_planks', 'oak_planks', 'dark_oak_planks')[0 if (x + z) % 4 == 0 else 1 if (x - z) % 4 else 2]
    pile(c, -60, -76, -44, 14, 1, 16, 'nsew', 'white', 6, floor=parquet, lit=False)
    baluster(c, -61, -77, -43, 15, G + 17, 'nsew', 6)
    K.hip(c, -58, -74, -46, 12, G + 17, 1.0, 0, flat=5)
    m = -31
    for i in range(-8, 9):
        z = m + i * 5
        for q in range(-1, 2):                                     # the arches west are glass doors; east their mirrors
            for y in range(S, S + 11 - (q != 0)):
                c.set(-60, y, z + q, 'air'); c.set(-59, y, z + q, 'glass_pane' if y > S else 'smooth_quartz_slab[type=bottom]' if False else 'glass_pane')
                c.set(-46, y, z + q, 'light_blue_stained_glass'); c.set(-45, y, z + q, 'snow_block' if (y - S) % 4 else 'pearlescent_froglight[axis=y]')
            c.set(-59, S + 11 - (q != 0), z + q, GOLD); c.set(-46, S + 11 - (q != 0), z + q, GOLD)
        for x in (-58, -46):
            for q in (-2, 2):
                c.fill(x, S, z + q, x, S + 10, z + q, 'polished_granite' if abs(q) == 2 else 'smooth_quartz'); c.set(x, S, z + q, GOLD); c.set(x, S + 11, z + q, GOLD); c.set(x, S + 12, z + q, 'chiseled_quartz_block')
    for z in range(-74, 13):
        for x in range(-58, -45):                                  # the vault, painted
            u = abs(x + 52)
            h = 12 + int(math.sqrt(max(0, 1 - (u / 6.6) ** 2)) * 3.4)
            for y in range(h, 16):
                c.set(x, S + y, z, GOLD if z % 10 in (0, 5) and y == h else ('blue_terracotta', 'light_blue_terracotta', 'white_terracotta', 'orange_terracotta', 'yellow_terracotta')[int(2.5 + 2.4 * math.sin(x * .8 + z * .35) * math.cos(z * .23))] if y == h else 'smooth_quartz')
        if z % 10 == 0:
            for x in (-55, -49):
                chandelier(c, x, S + 14, z, 1, 6)
    for z in range(-70, 12, 10):
        for x, f in ((-57, 'east'), (-47, 'west')):
            c.set(x, S, z + 0, 'smooth_quartz'); c.set(x, S + 1, z, GOLD); c.set(x, S + 2, z, 'candle[candles=4,lit=true]')
    for z in (-71, -31, 9):
        way(c, -60, z - 1, -59, z + 1, S, 5, 'smooth_quartz')
    # ---- east
    pile(c, 44, -26, 60, 14, 1, 16, 'nsew', 'white', 6, floor=parquet, lit=False)
    baluster(c, 43, -27, 61, 15, G + 17, 'nsew', 6)
    K.hip(c, 46, -24, 58, 12, G + 17, 1.0, 0, flat=5)
    for z in range(-20, 12, 8):
        chandelier(c, 52, G + 15, z, 2, 4)
        for x, f, o in ((46, 'east', 1), (58, 'west', -1)):
            for y in range(S + 3, S + 9):
                for q in range(-1, 3):
                    c.set(x, y, z + q, GOLD if y in (S + 3, S + 8) or q in (-1, 2) else c.r.choice(('red_terracotta', 'brown_terracotta', 'green_terracotta', 'light_blue_terracotta', 'orange_terracotta', 'gray_terracotta')))
            c.set(x + o, S, z + 5, 'smooth_quartz'); c.set(x + o, S + 1, z + 5, 'waxed_cut_copper'); c.set(x + o, S + 2, z + 5, GOLD)
    way(c, 59, -7, 60, -5, S, 5, 'smooth_quartz')
    # the chapel, tall and narrow, its round end to the north
    x0, x1, z0, z1, H = 42, 62, -66, -27, 24
    white = lambda x, y, z: c.pale(x, y, z)
    for x in range(x0, x1 + 1):
        for z in range(z0 - 11, z1 + 1):
            q = math.hypot(x - 52, z - z0)
            r = 10.4 if z < z0 else 99
            if z < z0 and q > r:
                continue
            shell = (x in (x0, x0 + 1, x1 - 1, x1) or z >= z1 - 1) if z >= z0 else q > 8.6
            c.set(x, G, z, 'polished_blackstone' if (x // 2 + z // 2) % 2 else 'calcite') if not shell else c.set(x, G, z, 'smooth_quartz')
            for y in range(S, G + H + 1):
                if shell:
                    c.set(x, y, z, 'smooth_quartz' if y - G in (9, 10, H) else white(x, y, z))
                else:
                    c.b.pop((x, y, z), None)
    for z in range(z0 + 2, z1 - 3, 6):
        for x, w in ((x0, 'west'), (x1, 'east')):
            K.window(c, x, S + 2, z, w, 3, 6, 2, 'glass_pane'); K.window(c, x, S + 11, z, w, 3, 10, 2, 'glass_pane')
            o = -1 if x == x0 else 1
            for d in (1, 2):
                c.fill(x + o * d, S, z - 2, x + o * d, G + (H - 2 if d == 1 else 12), z - 2, 'smooth_quartz'); c.set(x + o * d, G + (H - 1 if d == 1 else 13), z - 2, 'chiseled_quartz_block')
            urn(c, x + o, G + H + 1, z - 2, 2)
    for a in range(5):
        t = math.pi + (a + .5) * math.pi / 5
        for q in (10, 9.2):
            x, z = round(52 + math.cos(t) * q), round(z0 + math.sin(t) * q)
            for y in list(range(S + 3, S + 8)) + list(range(S + 12, S + 21)):
                if c.get(x, y, z):
                    c.set(x, y, z, 'glass_pane' if q > 9.5 else 'air')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 12, z1 + 1):
            q = math.hypot(x - 52, z - z0)
            if z >= z0 and x in (x0 - 1, x1 + 1) or z < z0 and 10.4 < q <= 11.5:
                c.set(x, G + H, z, 'smooth_quartz'); c.set(x, G + H + 1, z, 'diorite_wall[up=true]')
    for y in range(0, 16):                                          # its roof, steep, the ridge gilded
        for x in range(x0, x1 + 1):
            for z in range(z0 - 11, z1 + 1):
                u = abs(x - 52) if z >= z0 else math.hypot(x - 52, z - z0)
                e = 10.4 - y * .66
                if u <= e and (u > e - 1.7 or y == 15 or z == z1):
                    c.set(x, G + H + 1 + y, z, K.slate(c, x, y, z) if z != z1 or u > e - 1.2 else 'smooth_quartz')
    for z in range(z0, z1 + 1):
        c.set(52, G + H + 17, z, GOLD if z % 2 else 'waxed_cut_copper'); c.set(52, G + H + 18, z, 'lightning_rod[facing=up]') if z % 4 == 0 else None
    drumlet(c, 52, -48, 3, G + H + 14, 8, 12)
    for z in range(z0 + 2, z1 - 2):                                 # within: arcade below, columns above, the vault
        for x, o in ((x0 + 5, -1), (x1 - 5, 1)):
            pier = (z - z0) % 6 == 0
            if pier:
                c.fill(x, S, z, x, S + 7, z, 'smooth_quartz'); c.fill(x, S + 10, z, x, S + 18, z, 'quartz_pillar[axis=y]'); c.set(x, S + 18, z, GOLD)
            c.set(x, S + 8, z, 'smooth_quartz'); c.set(x, S + 7, z, 'quartz_stairs[facing=%s,half=top]' % ('west' if o > 0 else 'east')) if not pier else None
            c.set(x, S + 9, z, 'diorite_wall[up=true]') if not pier else None
            for q in range(1, 4):
                c.set(x + o * q, S + 8, z, 'spruce_planks')
            c.set(x, S + 19, z, 'smooth_quartz')
    for z in range(z0 - 9, z1 - 1):
        for x in range(x0 + 2, x1 - 1):
            u = abs(x - 52)
            if z < z0 and math.hypot(x - 52, z - z0) > 8.6:
                continue
            h = 17 + int(math.sqrt(max(0, 1 - (u / 9.4) ** 2)) * 5)
            c.set(x, S + h, z, GOLD if z % 6 == 0 else ('light_blue_terracotta', 'white_terracotta', 'yellow_terracotta')[int(1.5 + 1.4 * math.sin(x * .7) * math.cos(z * .4))])
    c.fill(50, S, z0 - 5, 54, S, z0 - 2, 'smooth_quartz'); c.fill(51, S + 1, z0 - 4, 53, S + 1, z0 - 4, GOLD); c.set(52, S + 2, z0 - 4, 'candle[candles=4,lit=true]'); c.fill(52, S + 3, z0 - 7, 52, S + 9, z0 - 7, GOLD); c.fill(50, S + 7, z0 - 7, 54, S + 7, z0 - 7, GOLD)
    for z in range(z0 + 6, z1 - 8, 2):
        for x in (48, 49, 50, 54, 55, 56):
            c.set(x, S, z, 'dark_oak_stairs[facing=south,half=bottom]')
    for z in range(z0 - 1, z1 - 1):
        for x in (51, 52, 53):
            c.put(x, S, z, 'red_carpet')
    for z in (z0 + 4, z0 + 16, z0 + 28):
        chandelier(c, 52, S + 21, z, 2, 7)
    way(c, 51, -28, 53, -24, S, 5, 'polished_blackstone')            # from the gallery, and from the inner garden
    way(c, 42, -45, 43, -43, S, 4, 'smooth_quartz')
    for k in range(9):                                              # up to the king's tribune
        c.set(45 + 0, S + k, -31 - k, 'quartz_stairs[facing=north,half=bottom]')
        c.set(44 + 0, S + k, -31 - k, 'quartz_stairs[facing=north,half=bottom]')
        for x in (44, 45):
            c.cut(x, S + k + 1, -31 - k, x, S + k + 3, -31 - k); c.fill(x, S, -31 - k, x, S + k - 1, -31 - k, 'smooth_quartz') if k else None


def drumlet(c, cx, cz, r, y, h, spire):
    """A lantern on a roof."""
    for k in range(h + 1):
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                q = math.hypot(x - cx, z - cz)
                if r - 1 < q <= r + .3 + (.8 if k in (0, h) else 0):
                    c.set(x, y + k, z, 'smooth_quartz' if k in (0, 1, h) or abs(math.sin(2 * math.atan2(z - cz, x - cx))) > .8 else 'glass_pane')
    c.set(cx, y + 1, cz, 'smooth_quartz'); c.set(cx, y + 2, cz, 'pearlescent_froglight[axis=y]')
    cone(c, cx, cz, r + 1.2, y + h + 1, spire)


def rooms(c):
    """What the rooms are for, and where the old castle's stock goes."""
    Z = lambda s, a: s * a
    # west of the hall: the guard room, over it the king's council, then the pages; east: the ministers' table, the maps, the wardrobe
    for s in (-1, 1):
        lo, hi = sorted((s * 19, s * 29))
        for f in range(3):                                         # a wall across the rooms of state, with a door in it
            y = S + 7 * f
            for z in (-24, -8):
                c.fill(lo, y, z, hi, y + 5, z, 'white_terracotta'); c.cut((lo + hi) // 2 - 1, y, z, (lo + hi) // 2 + 1, y + 2, z); c.fill((lo + hi) // 2 - 1, y + 3, z, (lo + hi) // 2 + 1, y + 3, z, GOLD)
                for x in (lo + 4, hi - 4):
                    c.set(x, y + 6 - 1, z, 'smooth_quartz')
    for x in range(-28, -19, 2):
        c.keep('armoury', x, S, -36, 'south')
    for z in range(-34, -26, 2):
        c.keep('armoury', -29, S, z, 'east')
    K.table(c, -26, -20, -22, -12, S); K.table(c, 22, -20, 26, -12, S); c.set(24, S + 1, -16, 'cartography_table') if False else None
    for x in range(20, 29, 2):
        c.keep('armoury', x, S, -36, 'south')
    c.set(24, S, -30, 'smithing_table'); c.set(26, S, -30, 'anvil[facing=north]'); c.set(22, S, -30, 'fletching_table')
    y = S + 7
    for s in (-1, 1):
        for x in range(20, 29, 3):
            K.shelves(c, s * x, -35, s * x, -29, y, 4)
        K.table(c, *sorted((s * 22, s * 26))[:1], -19, sorted((s * 22, s * 26))[1], -13, y)
        c.set(s * 24, y, -4, 'lectern[facing=south]'); c.keep('library', s * 28, y, -26, 'west' if s > 0 else 'east'); c.keep('library', s * 28, y, -10, 'west' if s > 0 else 'east'); c.keep('library', s * 28, y, -22, 'west' if s > 0 else 'east')
        y2 = S + 14
        for z in (-34, -30, -20, -14):
            c.bed(s * 27, y2, z, 'light_blue', 'north'); c.put(s * 25, y2, z, 'barrel[facing=up]')
            c.keep('store', s * 21, y2, z, 'east' if s < 0 else 'west')
    # the brick wings: west the kitchens and the great table, east the guards' and the ball below; bedchambers over them
    for f in range(3):
        y = S + 7 * f
        for s in (-1, 1):
            lo, hi = sorted((s * 24, s * 42))
            for z in (24, 42):
                c.fill(lo, y, z, hi, y + 5, z, 'white_terracotta')
                for q in (lo + 4, hi - 5):
                    c.cut(q, y, z, q + 1, y + 2, z); c.fill(q, y + 3, z, q + 1, y + 3, z, GOLD)
            if f:
                cx = s * 33
                c.fill(cx, y, 25, cx, y + 5, 41, 'white_terracotta'); c.cut(cx, y, 40, cx, y + 2, 41); c.fill(cx, y, 43, cx, y + 5, 60, 'white_terracotta'); c.cut(cx, y, 43, cx, y + 2, 44)
                for z in (28, 34, 47, 53, 57):
                    for k_, x in enumerate((s * 26, s * 40)):
                        if c.get(x, y, z) is None and c.get(x, y, z - 1) is None:
                            c.bed(x, y, z, ('blue', 'red', 'green', 'yellow')[(z + k_) % 4], 'north'); c.put(x + s, y, z - 1, 'bookshelf'); c.put(x + s, y + 1, z - 1, 'lantern[hanging=false]')
                for z in (27, 37, 46, 55):
                    c.keep('store', cx + s, y, z, 'east' if s > 0 else 'west'); c.keep('store', cx - s, y, z, 'west' if s > 0 else 'east')
    for z in range(27, 41):                                        # the kitchens
        if z % 2:
            c.set(-41, S, z, ('smoker[facing=east,lit=true]', 'furnace[facing=east]', 'water_cauldron[level=3]', 'smoker[facing=east]', 'crafting_table')[z // 2 % 5])
    for x in range(-39, -26, 2):
        c.keep('kitchen', x, S, 25, 'south'); c.keep('kitchen', x, S, 41, 'north')
    K.table(c, -36, 31, -30, 35, S, 'spruce'); K.table(c, -38, 49, -28, 53, S)
    for x in range(-40, -26, 4):
        c.set(x, S + 4, 50, 'lantern[hanging=true]') if False else None
    K.table(c, 28, 31, 38, 35, S); K.table(c, 28, 49, 38, 53, S)
    for z in (28, 32, 36):
        c.keep('armoury', 41, S, z, 'west'); c.keep('armoury', 41, S, z + 18, 'west')
    # the ministers' wings: offices, their beds over them
    for s in (-1, 1):
        for z in (44, 47, 55, 63):
            c.set(s * 55, S, z, 'lectern[facing=%s]' % ('east' if s < 0 else 'west')); c.keep('library', s * 47, S, z, 'east' if s < 0 else 'west') if z != 44 or True else None
            c.set(s * 56, S + 7, z, 'bookshelf'); c.bed(s * 55, S + 7, z + 1 if z != 63 else z, 'light_gray', 'north') if c.get(s * 55, S + 7, z) is None else None
            c.keep('store', s * 47, S + 7, z, 'east' if s < 0 else 'west')


# ================================================================================================ Chambord
K0, K1 = -80, -46                 # the keep, north and south
KC = (0, -63)                     # its middle


def keep(c):
    """The keep: halls in a cross about two stairs in one, four round towers, a terrace of roofs, and the lantern."""
    cx, cz = KC
    fh, n = 12, 4
    T = G + fh * n                                                 # the terrace
    def pave(x, z):
        return 'polished_granite' if max(abs(x), abs(z - cz)) in (7, 8) else 'calcite' if (x // 2 + z // 2) % 2 else 'polished_andesite'
    pile(c, -17, K0, 17, K1, n, fh, 'nsew', 'white', 6, floor=pave, lit=False)
    for x in range(-15, 16):
        for z in range(K0 + 2, K1 - 1):
            c.set(x, T, z, 'smooth_quartz' if (x + z) % 2 else 'polished_andesite')
    baluster(c, -18, K0 - 1, 18, K1 + 1, T + 1, 'nsew', 6)
    towers = [(-17, K0), (17, K0), (-17, K1), (17, K1)]
    for i, (x, z) in enumerate(towers):
        s, q = (1 if x < 0 else -1), (1 if z < cz else -1)
        fl = [G + fh * f for f in range(1, n + 1)]
        drum(c, x, z, 8, G, T + 5, 30, fl, None, (), start=0)
        for f in range(n):                                       # out of each hall into the tower's round room
            y = S + fh * f
            for k in range(1, 9):
                c.cut(x + s * k, y, z + q * k, x + s * k + (s if k < 9 else 0), y + 2, z + q * k)
                c.set(x + s * k, y - 1, z + q * k, 'spruce_planks' if f else 'calcite'); c.set(x + s * (k + 1), y - 1, z + q * k, 'spruce_planks' if f else 'calcite')
        y = T + 1
        for k in range(3, 11):                                    # and on the terrace
            c.cut(x + s * k, y, z + q * k, x + s * (k + 1), y + 2, z + q * k)
            c.set(x + s * k, y - 1, z + q * k, 'smooth_quartz'); c.set(x + s * (k + 1), y - 1, z + q * k, 'smooth_quartz')
        c.set(x, T + 4, z, 'lantern[hanging=true]')
        for f in range(1, n + 1):
            chandelier(c, x, G + fh * f - 1, z, 1, 2)
    # the walls of the cross: four halls seven wide each side of the stair, a chamber in each corner
    for f in range(n):
        y = S + fh * f
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            for q in range(6, 16):
                for h in range(fh - 1):
                    p = (cx + a * q, y + h, cz + b * 6)
                    c.set(*p, 'white_terracotta' if h > 1 else 'spruce_planks'); c.set(cx + a * 6, y + h, cz + b * q, 'white_terracotta' if h > 1 else 'spruce_planks')
            for d in (11, 12):
                c.cut(cx + a * d, y, cz + b * 6, cx + a * d, y + 2, cz + b * 6); c.set(cx + a * d, y + 3, cz + b * 6, GOLD)
            for h in range(fh - 1):
                c.set(cx + a * 6, y + h, cz + b * 6, 'quartz_pillar[axis=y]')
            chandelier(c, cx + a * 11, y + fh - 2, cz + b * 11, 1, 3)
        for a, b in ((11, 0), (-11, 0), (0, 11), (0, -11)):
            chandelier(c, cx + a, y + fh - 2, cz + b, 2, 4)
    # two stairs in one well, that never meet; open arches round them
    # one comes out on the terrace, to the east; the other goes on unseen past it, into the lantern
    sb = math.pi / 2 - (T + 11 - G) / 2.5
    K.spiral(c, cx, cz, 1.6, 4.7, G, T, 2.5, sb - math.pi, 'smooth_quartz', None, 5)
    K.spiral(c, cx, cz, 1.6, 4.7, G, T, 2.5, sb, 'smooth_quartz', None, 5)
    c.fill(cx, S, cz, cx, T + 1, cz, 'quartz_pillar[axis=y]')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.fill(cx + a, S, cz + b, cx + a, T, cz + b, 'smooth_quartz')
    for y in range(G + 6, T - 2, 6):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.set(cx + a, y, cz + b, 'pearlescent_froglight[axis=y]')
    for k in range(8):                                              # its cage of columns
        t = k * math.pi / 4 + math.pi / 8
        x, z = round(cx + math.cos(t) * 5.6), round(cz + math.sin(t) * 5.6)
        for y in range(S, T):
            c.set(x, y, z, 'quartz_pillar[axis=y]')
    # ---- the terrace: a village of roofs about the lantern
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, z = cx + a * 10, cz + b * 9
        for q, w in frame(x - 2, z - 2, x + 2, z + 2):
            c.fill(q, T + 1, w, q, T + 5, w, 'smooth_quartz' if (q - x, w - z) in ((2, 2), (-2, 2), (2, -2), (-2, -2)) else 'calcite')
        c.fill(x - 3, T + 6, z - 3, x + 3, T + 6, z + 3, 'smooth_quartz')
        c.cut(x - 1, T + 1, z - 1, x + 1, T + 5, z + 1); c.cut(x, T + 1, z - b * 2, x, T + 2, z - b * 2); c.set(x, T + 5, z, 'lantern[hanging=true]')
        cone(c, x, z, 3.4, T + 7, 9)
        for q, w in ((a * 4, 0), (0, b * 0)):
            pass
        stack(c, cx + a * 14, cz + b * 4, T + 1, T + 12); stack(c, cx + a * 4, cz + b * 14, T + 1, T + 14)
        for q in (3, 7):
            c.set(cx + a * 14, T + q + 1, cz + b * 4, 'polished_deepslate')
    lantern(c, cx, cz, T)
    # ---- what is in it. ground: the hall of ambassadors; first: the king's rooms; second: the queen's and the study; third: arms and treasure
    ch = lambda a, b: (cx + a * 11, cz + b * 11)
    y = S
    for a, b, what in ((-1, -1, 'armoury'), (1, -1, 'kitchen'), (-1, 1, 'store'), (1, 1, 'store')):
        x, z = ch(a, b)
        for k in range(-1, 4, 2) if a > 0 else range(-3, 2, 2):
            c.keep(what, x + (k if b < 0 else a * abs(k) if abs(k) < 2 else k), y, cz + b * 15, 'south' if b < 0 else 'north') if not (b > 0 and abs(x + k) < 9) else None
        c.keep(what, cx + a * 15, y, z + b, 'east' if a < 0 else 'west')
    y = S + fh                                                       # the king's bed, his cabinet
    x, z = ch(-1, -1); c.fill(x - 2, y, z - 3, x + 2, y, z - 3, GOLD) if False else None
    for k in (0, 1):
        c.set(x + k, y, z, 'blue_bed[facing=north,part=foot]', {'id': 'minecraft:bed'}); c.set(x + k, y, z - 1, 'blue_bed[facing=north,part=head]', {'id': 'minecraft:bed'})
    for a, b in ((-1, 1), (2, 1), (-1, -2), (2, -2)):
        c.fill(x + a, y, z + b, x + a, y + 4, z + b, 'dark_oak_fence')
    c.fill(x - 1, y + 5, z - 2, x + 2, y + 5, z + 1, 'blue_wool'); c.fill(x - 1, y + 4, z - 2, x + 2, y + 4, z - 2, 'yellow_wool')
    c.fill(x - 1, y, z + 2, x + 2, y, z + 2, 'yellow_carpet'); c.keep('treasury', x - 4, y, z + 2, 'east'); c.keep('treasury', x - 4, y, z, 'east')
    x, z = ch(1, -1); K.shelves(c, x - 3, cz - 15, x + 3, cz - 15, y, 5); K.table(c, x - 1, z, x + 1, z, y); c.keep('library', x + 4, y, z, 'west'); c.keep('library', x + 4, y, z + 2, 'west'); c.set(x - 3, y, z - 2, 'enchanting_table')
    for a in (-1, 1):
        x, z = ch(a, 1); K.table(c, x - 2, z, x + 2, z + 1, y); c.keep('store', x, y, cz + 15, 'north')
    y = S + fh * 2
    x, z = ch(-1, -1); c.bed(x, y, z, 'pink', 'north'); c.bed(x + 1, y, z, 'pink', 'north'); c.keep('treasury', x - 4, y, z, 'east'); c.set(x - 2, y, z - 2, 'potted_azure_bluet')
    x, z = ch(1, -1); K.shelves(c, x - 3, cz - 15, x + 3, cz - 15, y, 6); K.shelves(c, x + 4, z - 2, x + 4, z + 2, y, 6); c.set(x, y, z, 'lectern[facing=south]'); c.keep('library', x - 4, y, z - 3, 'south')
    x, z = ch(-1, 1); K.shelves(c, x - 3, cz + 15, x + 3, cz + 15, y, 6); c.keep('library', x - 4, y, z, 'east'); c.keep('library', x - 4, y, z + 2, 'east')
    x, z = ch(1, 1); c.set(x, y, z, 'jukebox'); c.set(x + 2, y, z, 'note_block'); c.set(x - 2, y, z, 'note_block'); c.keep('store', x + 4, y, z, 'west')
    y = S + fh * 3                                                   # the treasury: four strongrooms
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, z = ch(a, b)
        for d in (11, 12):
            for h in range(3):
                c.set(cx + a * d, y + h, cz + b * 6, 'iron_bars') if d == 12 else None
        for k in range(-3, 4, 2):
            c.keep('treasury', x + k, y, cz + b * 15, 'south' if b < 0 else 'north')
        c.keep('treasury', cx + a * 15, y, z - 1, 'east' if a < 0 else 'west'); c.keep('treasury', cx + a * 15, y, z + 1, 'east' if a < 0 else 'west')
        c.set(x, y, z, 'gold_block'); c.set(x, y + 1, z, 'dragon_egg' if False else 'diamond_block' if a < 0 else 'emerald_block'); c.set(x + 1, y, z, 'raw_gold_block'); c.set(x - 1, y, z + 1, 'gold_block')
    for x, z, s in ((0, K0 + 4, 1), (0, K1 - 4, -1)):
        for f in range(1, 4):
            K.table(c, -3, z, 3, z, S + fh * f) if f != 3 else c.fill(-2, S + fh * f, z, 2, S + fh * f, z, 'glass')
    # ---- between hall and keep: the king's stair hall
    pile(c, -13, -47, 13, -37, 1, 11, 'ew', 'white', 6, floor=lambda x, z: 'polished_blackstone' if (x + z) % 2 else 'calcite', lit=False)
    for x in range(-13, 14):
        for z in range(-46, -37):
            c.set(x, G + 11, z, 'smooth_quartz')
    for x in range(-14, 15):
        for z in (-46, -39):
            pass
    way(c, -13, -39, -11, -36, S, 4); way(c, 11, -39, 13, -36, S, 4)    # past the throne's screen
    way(c, -8, -48, -6, -44, S, 4); way(c, 6, -48, 8, -44, S, 4); way(c, -1, -48, 1, -46, S, 5) if False else None
    for x in (-10, 10):
        c.set(x, G + 10, -42, 'lantern[hanging=true]'); c.fill(x, G + 11, -42, x, G + 11, -42, 'smooth_quartz')
    way(c, -1, K0, 1, K0 + 1, S, 4)                                    # and to the north terrace
    way(c, -17, -64, -16, -62, S, 4); way(c, 16, -64, 17, -62, S, 4)
    way(c, -1, K0, 1, K0 + 1, S + fh, 1) if False else None


def lantern(c, cx, cz, T):
    """The tower over all, that takes its time: a stair within, a gallery out in the open round the drum, a ladder of flying
    steps between the ribs, a hidden cabinet, then the lamp."""
    y = T
    h1 = 22
    for yy in range(y + 1, y + h1 + 1):                            # the drum
        for x in range(cx - 9, cx + 10):
            for z in range(cz - 9, cz + 10):
                q = math.hypot(x - cx, z - cz)
                if q <= 6.3:
                    k = yy - y
                    rib = abs(math.sin(4 * math.atan2(z - cz, x - cx))) < .35
                    if q > 4.6:
                        c.set(x, yy, z, 'smooth_quartz' if k in (1, 10, 11, h1) else 'quartz_pillar[axis=y]' if rib else 'glass_pane' if k % 11 in (3, 4, 5, 6, 7, 8) and q > 5.3 else c.pale(x, yy, z) if q > 5.3 else 'air' if k % 11 in (3, 4, 5, 6, 7, 8) else 'white_terracotta')
                    else:
                        c.b.pop((x, yy, z), None)
    for a in range(8):                                              # ribs that fly from the terrace to it
        t = a * math.pi / 4
        for k in range(0, 5):
            q = 7 + k * .9
            x, z = round(cx + math.cos(t) * q), round(cz + math.sin(t) * q)
            for yy in range(y + 17 - k * 3 - 3, y + 18 - k * 3):
                c.put(x, yy, z, 'smooth_quartz')
            if k == 4:
                c.fill(x, y + 1, z, x, y + 5, z, 'smooth_quartz'); c.set(x, y + 6, z, GOLD)
    # first: in at the south, a spiral to half way
    sb = math.pi / 2 - (y + 11 - G) / 2.5
    top_ = {}
    for x in range(cx - 5, cx + 6):                                 # the second flight's last turn, from under the terrace
        for z in range(cz - 5, cz + 6):
            q = math.hypot(x - cx, z - cz)
            if .9 <= q <= 4.7:
                h = G + ((math.atan2(z - cz, x - cx) - sb) % (2 * math.pi)) * 2.5
                while h <= y + 11.999:
                    if h > y - 2:
                        c.set(x, min(int(h), y + 11), z, 'smooth_quartz'); c.cut(x, min(int(h), y + 11) + 1, z, x, min(int(h), y + 11) + 4, z)
                    h += 5 * math.pi
    ta = (sb - math.pi + (y - G) / 2.5) % (2 * math.pi)              # the first flight's landing, and its door
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            q, t = math.hypot(x - cx, z - cz), (math.atan2(z - cz, x - cx) - ta + .35) % (2 * math.pi)
            if 1.2 <= q <= 6.9 and (t < .95 if q > 4.4 else t < 1.1):
                c.set(x, y, z, 'smooth_quartz'); c.cut(x, y + 1, z, x, y + 3, z)
    for f in (y + 11,):
        for x, z in c.ring(cx, cz, 4.4):
            pass
    c.fill(cx, y + 1, cz, cx, y + h1, cz, 'quartz_pillar[axis=y]'); c.set(cx, y + 5, cz, 'pearlescent_froglight[axis=y]'); c.set(cx, y + 14, cz, 'pearlescent_froglight[axis=y]'); c.set(cx, y + 20, cz, 'pearlescent_froglight[axis=y]')
    # second: out on a gallery round the drum at y + 11; it climbs half a turn in the open to y + 16
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            q = math.hypot(x - cx, z - cz)
            if 6.3 < q <= 8.6:
                t = (math.atan2(z - cz, x - cx) - math.pi / 2) % (2 * math.pi)      # from the south, round by the west
                k = int(t / math.pi * 6) if t <= math.pi + .2 else 0
                yy = y + 11 + min(k, 6)
                c.set(x, yy, z, 'smooth_quartz')
                c.cut(x, yy + 1, z, x, yy + 3, z)
                c.set(x, yy - 1, z, 'quartz_bricks') if k else c.set(x, yy - 1, z, 'smooth_quartz_slab[type=top]') if c.get(x, yy - 1, z) is None else None
                if q > 7.7:
                    c.set(x, yy + 1, z, 'diorite_wall[up=true]')
    for q in range(4, 8):
        c.cut(cx, y + 12, cz + q, cx, y + 14, cz + q); c.set(cx, y + 11, cz + q, 'smooth_quartz') if q < 7 else None
        c.cut(cx, y + 18, cz - q, cx, y + 20, cz - q); c.set(cx, y + 17, cz - q, 'smooth_quartz')
    c.disc(cx, cz, 4.5, y + 17, y + 17, lambda x, yy, z: 'spruce_planks'); c.fill(cx, y + 17, cz, cx, y + 17, cz, 'quartz_pillar[axis=y]')
    # third: from the upper room a steep stair into the crown
    K.spiral(c, cx, cz, 1.0, 4.4, y + 17, y + h1 + 1, 2.0, -math.pi / 2 + .5, 'smooth_quartz')
    top = y + h1 + 1
    for i, (x, z) in enumerate(c.ring(cx, cz, 7.4)):
        c.set(x, top, z, 'smooth_quartz'); c.set(x, top + 1, z, GOLD if i % 5 == 0 else 'diorite_wall[up=true]'); c.set(x, top - 1, z, 'quartz_bricks')
    for q in (5.3, 6.4):
        for x, z in c.ring(cx, cz, q):
            c.set(x, top, z, 'smooth_quartz')
    for yy in range(top + 1, top + 13):                              # the lamp's room, eight openings
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                q = math.hypot(x - cx, z - cz)
                rib = abs(math.sin(4 * math.atan2(z - cz, x - cx) + math.pi / 2)) < .5
                k = yy - top
                if 3.4 < q <= 4.6:
                    if k > 9 or rib or k in (1,) and False:
                        c.set(x, yy, z, 'smooth_quartz' if k > 9 else 'quartz_pillar[axis=y]')
                elif q <= 3.4:
                    c.b.pop((x, yy, z), None)
    c.set(cx, top + 1, cz, GOLD) if False else None
    c.fill(cx - 1, top + 12, cz - 1, cx + 1, top + 12, cz + 1, 'smooth_quartz')
    for k in range(3):
        c.set(cx, top + 11 - k, cz, 'chain[axis=y]')
    for a in range(-1, 2):
        for b in range(-1, 2):
            c.set(cx + a, top + 8, cz + b, 'pearlescent_froglight[axis=y]' if (a, b) != (0, 0) else GOLD)
    cone(c, cx, cz, 5, top + 13, min(YT - top - 17, 18))
    c.chest(cx + 3, y + 18, cz + 1, 'west', 'fort_hidden')
    c.set(cx - 3, y + 18, cz, 'lectern[facing=east]')


# ================================================================================================ the gardens
def gardens(c):
    def flowers(x, z):
        c.put(x, S, z, c.r.choice(('white_tulip', 'red_tulip', 'pink_tulip', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy', 'lily_of_the_valley')))
    def basin(cx, cz, r, tall):
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                q = math.hypot(x - cx, z - cz)
                if q <= r + .3:
                    c.set(x, G - 1, z, 'prismarine_bricks'); c.set(x, G, z, 'water' if q <= r - .8 else 'smooth_quartz'); c.b.pop((x, S, z), None)
                    if q > r - .8:
                        c.set(x, S, z, 'smooth_quartz_slab[type=bottom]')
        for k in range(tall):                                       # tiers, as Latona's
            w = (tall - k) * .8
            for x in range(cx - 4, cx + 5):
                for z in range(cz - 4, cz + 5):
                    q = math.hypot(x - cx, z - cz)
                    if q <= w:
                        c.set(x, G + k, z, 'smooth_quartz' if q > w - 1 or k == tall - 1 else 'water' if k else 'smooth_quartz'); 
                        if q > w - 1 and k and (x + z) % 2 and c.get(x, G + k + 1, z) is None:
                            c.set(x, G + k + 1, z, GOLD if (x * 3 + z) % 4 == 0 else 'waxed_cut_copper_slab[type=bottom]') if w > 1.4 else None
        c.set(cx, G + tall, cz, GOLD); c.set(cx, G + tall + 1, cz, 'polished_diorite'); c.set(cx, G + tall + 2, cz, 'calcite')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.set(cx + a * (r - 2), G - 1, cz + b * (r - 2), 'sea_lantern')
    for s in (-1, 1):
        cx = s * 76
        for x in range(65, 89):
            for z in range(-78, 79):
                u, v = abs(x - 76), abs(z)
                if c.get(s * x, S, z):
                    continue
                walk = u <= 2 or x in (65, 66, 87, 88) or v % 26 <= 2 or v % 26 >= 24 or v > 75
                c.set(s * x, G, z, 'smooth_stone' if walk else 'grass_block'); 
                if walk and c.r.random() < .3:
                    c.set(s * x, G, z, 'gravel' if False else 'polished_diorite')
        for k in range(-3, 3):                                      # parterres: box hedges in scrolls, flowers between
            z0 = k * 26 + 3
            for side in (-1, 1):
                for a in range(0, 8):
                    for b in range(0, 21):
                        x, z = cx + side * (3 + a), z0 + b
                        if c.get(x, G, z) != 'grass_block' or c.get(x, S, z):
                            continue
                        e = min(a, 7 - a, b, 20 - b)
                        curl = abs(math.sin(a * .9 + math.sin(b * .6) * 1.6)) < .34
                        if e == 0:
                            c.put(x, S, z, 'azalea_leaves[persistent=true]')
                        elif curl and e > 1:
                            c.put(x, S, z, 'dark_oak_leaves[persistent=true]')
                        elif c.r.random() < .5:
                            flowers(x, z)
                for a, b in ((0, 0), (7, 0), (0, 20), (7, 20)):      # yews clipped to points
                    x, z = cx + side * (3 + a), z0 + b
                    if c.get(x, G, z) == 'grass_block':
                        c.b.pop((x, S, z), None); c.set(x, S, z, 'spruce_log[axis=y]'); c.fill(x, S + 1, z, x, S + 3, z, 'spruce_leaves[persistent=true]')
        for z, r, t in ((0, 8, 5), (-52, 5, 3), (52, 5, 3)):
            basin(cx, z, r, t)
        for z in (-26, 26):
            K.statue(c, cx, z, S, 'south', 'polished_diorite')
        for z in range(-70, 71, 14):
            for x in (66, 87):
                if c.get(s * x, S, z) is None:
                    c.set(s * x, S, z, 'orange_terracotta' if False else 'decorated_pot') if z % 28 else lampost(c, s * x, z)
        # the pavilions at the corners: round, open, domed
        for z in (-83, 83):
            x = s * 82
            for a in range(-6, 7):
                for b in range(-6, 7):
                    q = math.hypot(a, b)
                    if q <= 5.4:
                        c.cut(x + a, S, z + b, x + a, S + 12, z + b); c.set(x + a, G, z + b, 'calcite' if (a + b) % 2 else 'polished_granite')
                        if 4.3 < q:
                            c.set(x + a, S + 7, z + b, 'smooth_quartz'); c.set(x + a, S + 6, z + b, 'smooth_quartz_slab[type=top]')
                    for k in range(0, 5):
                        r0, r1 = math.sqrt(max(0, 5.4 ** 2 - (k * 1.15) ** 2)), math.sqrt(max(0, 5.4 ** 2 - ((k + 1) * 1.15) ** 2))
                        if r1 - 1.0 < q <= r0:
                            c.set(x + a, S + 8 + k, z + b, K.slate(c, x, k, z) if k < 4 or math.hypot(a, b) > 1.2 else GOLD)
            for k in range(8):
                t = k * math.pi / 4 + math.pi / 8
                c.fill(round(x + math.cos(t) * 4.8), S, round(z + math.sin(t) * 4.8), round(x + math.cos(t) * 4.8), S + 6, round(z + math.sin(t) * 4.8), 'quartz_pillar[axis=y]')
            c.set(x, S + 13, z, GOLD); c.set(x, S + 14, z, 'lightning_rod[facing=up]'); c.set(x, S + 11, z, 'chain[axis=y]'); c.set(x, S + 10, z, 'lantern[hanging=true]')
        # the inner gardens, between hall and galleries: lawn, cherry trees, an arcade across to the keep's door
        for x in range(32, 43):
            for z in range(-72, 6):
                if c.get(s * x, S, z) is None and c.get(s * x, S + 1, z) is None:
                    w = x in (32, 33, 36, 37, 38, 41, 42) or z % 14 in (0, 1)
                    c.set(s * x, G, z, 'smooth_stone' if w else 'grass_block')
                    if not w and c.r.random() < .3:
                        flowers(s * x, z)
        for z in (-66, -38, -24, -10):
            for x in (34, 40):
                if c.get(s * x, G, z) == 'grass_block':
                    c.b.pop((s * x, S, z), None); K.tree(c, s * x, z, S, 5, 'cherry')
        for x in range(26, 43 if s > 0 else 44):
            for z in (-66, -60):
                if x % 4 == 2:
                    c.fill(s * x, S, z, s * x, S + 4, z, 'quartz_pillar[axis=y]') if c.get(s * x, S + 6, z) is None else None
            for z in range(-67, -58):
                if c.get(s * x, S + 5, z) is None:
                    c.set(s * x, S + 5, z, 'smooth_quartz' if z in (-67, -59, -66, -60) else 'quartz_bricks'); c.put(s * x, S + 6, z, 'smooth_quartz_slab[type=bottom]') if z not in (-67, -59) else c.put(s * x, S + 6, z, 'diorite_wall[up=true]')
                if -65 <= z <= -61:
                    c.set(s * x, G, z, 'polished_andesite')
            if x % 6 == 0:
                c.set(s * x, S + 4, -63, 'lantern[hanging=true]')
    way(c, -46, -64, -44, -62, S, 4); way(c, 42, -65, 43, -63, S, 4)
    way(c, -45, -17, -44, -15, S, 4); way(c, 44, -17, 45, -15, S, 4)
    # the north terrace: orange trees in tubs before the keep
    for s in (-1, 1):
        for x in (12, 20, 44, 52):
            z = -86
            if c.get(s * x, S, z) is None and c.get(s * x, S + 1, z) is None:
                c.set(s * x, S, z, 'stripped_oak_wood[axis=y]'); c.set(s * x, S + 1, z, 'oak_log[axis=y]')
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        for k in (2, 3):
                            if abs(a) + abs(b) + (k == 3) < 3:
                                c.set(s * x + a, S + k, z + b, 'flowering_azalea_leaves[persistent=true]' if (a + b + k) % 3 == 0 else 'oak_leaves[persistent=true]')


# ================================================================================================ to be fought over
def battlefield(c):
    """Five lines to fall back on - the gate, the forecourt, the marble court, the hall, the keep - each with something to
    stand behind, a height over it and a way round it."""
    # the courts: tubs of yew and low walls, staggered so that no line runs from the gate to the door but the middle one
    def tub(x, z, w=1):
        c.fill(x - w, S, z - w, x + w, S, z + w, 'smooth_quartz'); c.fill(x - w + 1, S, z - w + 1, x + w - 1, S, z + w - 1, 'rooted_dirt')
        c.set(x, S + 1, z, 'spruce_log[axis=y]'); c.fill(x, S + 2, z, x, S + 4, z, 'spruce_leaves[persistent=true]')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.put(x + a, S + 1, z + b, 'spruce_leaves[persistent=true]'); c.put(x + a, S + 2, z + b, 'spruce_leaves[persistent=true]')
    def breast(x0, z0, x1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if c.get(x, S, z) is None:
                    end = (x, z) in ((x0, z0), (x1, z1))
                    c.set(x, S, z, 'smooth_quartz'); c.set(x, S + 1, z, 'chiseled_quartz_block' if end else 'smooth_quartz_slab[type=bottom]')
    for s in (-1, 1):
        for x, z in ((14, 51), (14, 58), (38, 71)):
            tub(s * x, z)
        breast(s * 18, 65, s * 22, 65); breast(s * 13, 81, s * 19, 81) if False else None
        breast(s * 30, 72, s * 34, 72); breast(s * 34, 72, s * 34, 75); breast(s * 17, 72, s * 21, 72); breast(s * 17, 72, s * 17, 69)
    # the hall: a gallery round three sides at the height of the first floor, down to it from the rooms of state
    for s in (-1, 1):
        for z in range(-18, 43):
            k = 0 if z < 38 else min(2, z - 37)
            for x in range(12, 16):
                y = G + 7 + k
                have = c.get(s * x, y, z)
                c.set(s * x, y, z, 'spruce_planks' if x > 12 else 'smooth_quartz')
                c.set(s * x, y - 1, z, 'quartz_stairs[facing=%s,half=top]' % ('west' if s > 0 else 'east')) if x == 15 or x == 12 and z % 8 == 4 else None
                for q in range(1, 4):
                    if x < 15 or not (c.get(s * x, y + q, z) or '').endswith('_wool'):
                        c.b.pop((s * x, y + q, z), None)
            c.set(s * 12, G + 8 + k, z, GOLD if z % 8 == 0 and k == 0 else 'diorite_wall[up=true]')
        c.fill(s * 12, G + 8, -18, s * 15, G + 8, -18, 'diorite_wall[up=true]')
        for z in (-14, 2):
            way(c, s * 15, z - 1, s * 18, z + 1, S + 7, 3, 'spruce_planks')
    for x in range(-11, 12):
        for z in range(39, 43):
            c.set(x, G + 9, z, 'spruce_planks' if z > 39 else 'smooth_quartz'); c.b.pop((x, G + 10, z), None)
            if z == 39:
                c.set(x, G + 10, z, GOLD if x % 6 == 0 else 'diorite_wall[up=true]')
    for s in (-1, 1):
        for z in range(39, 43):
            c.b.pop((s * 12, G + 10, z), None) if z > 39 else None
    way(c, -1, 42, 1, 46, G + 10, 3, 'smooth_quartz')
    # the roofs: out of the keep's towers on to the terrace of the rooms of state, and along it over the marble court
    for s in (-1, 1):
        for k, z in enumerate((-41, -40, -39, -38, -37)):
            y = G + 24 - min(max(0, k - 1), 3)
            for x in (20, 21, 22):
                c.cut(s * x, y + 1, z, s * x, G + 28, z); c.set(s * x, y, z, 'smooth_quartz')
                for q in range(G + 22, y):
                    c.put(s * x, q, z, 'smooth_quartz')
        for x in (19, 23):
            for z in (-39, -38):
                c.put(s * x, G + 25, z, 'diorite_wall[up=true]') if False else None
        for z in range(-30, 2, 10):                                # chests of stone to stand behind on it
            breast2(c, s * 23, z, s * 27, G + 22)
    # the far parterres: a bosquet of tall hedges, turn after turn
    for s in (-1, 1):
        cx = s * 76
        for z0 in (-75, 55):
            for x in range(-9, 10):
                for z in range(z0, z0 + 21):
                    p = (cx + x, S, z)
                    if abs(x) > 10 or max(abs(cx + x), abs(z)) > 88 or math.hypot(abs(cx + x) - 82, abs(z) - 83) < 7:
                        continue
                    if c.get(cx + x, G, z) not in ('grass_block', 'smooth_stone', 'polished_diorite') or (abs(z - (-52 if z0 < 0 else 52)) < 7 and abs(x) < 7):
                        continue
                    for q in range(0, 6):
                        c.b.pop((cx + x, S + q, z), None)
                    r = (z - z0) % 4 == 0
                    gap = ((z - z0) // 4 * 7 + 3) % 15 - 7
                    if r and not gap - 1 <= x <= gap + 1 or not r and x in (-9, 9) and (z - z0) % 8 != 6:
                        c.fill(cx + x, S, z, cx + x, S + 2, z, 'dark_oak_leaves[persistent=true]' if (x + z) % 6 else 'azalea_leaves[persistent=true]')


def breast2(c, x0, z, x1, y):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        c.set(x, y, z, 'smooth_quartz'); c.set(x, y + 1, z, 'smooth_quartz_slab[type=bottom]')


# ================================================================================================ below
def below(c):
    """The undercroft, the way to the old vault; under it the halls of the first kings, and the empire over the lava."""
    cx, cz = 0, -42
    wall = lambda x, y, z: c.r.choice(('stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'andesite', 'mossy_stone_bricks'))
    dark = lambda x, y, z: c.r.choice(('deepslate_bricks', 'deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'tuff_bricks'))
    c.low_stones = ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'tuff_bricks')
    flag = lambda x, y, z: 'polished_andesite' if (x + z) % 2 else 'stone_bricks'
    grave = lambda x, y, z: 'polished_deepslate' if (x // 2 + z // 2) % 2 else 'polished_tuff'
    for x in range(-4, 5):
        for z in range(cz - 4, cz + 5):
            if math.hypot(x, z - cz) <= 4:
                for y in range(D1 + 1, G + 1):
                    c.b.pop((x, y, z), None)
    # every storey of the undercroft and lower is dug first
    for x0, y0, z0, x1, y1, z1 in ((-20, 66, -32, 20, 72, 38), (-40, 66, 8, -23, 72, 38), (23, 66, 8, 40, 72, 38)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1 + 1):
                    c.set(x, y, z, OPEN)
                c.set(x, y0 - 1, z, flag(x, 0, z))
    c.b = {k: v for k, v in c.b.items()}
    c.round_room(cx, cz, 4, D1 + 1, G - 1, dark, grave)
    for x in range(-5, 6):
        for z in range(cz - 5, cz + 6):
            q = math.hypot(x, z - cz)
            if q <= 4:
                c.set(x, G, z, OPEN)
            elif q <= 5.4 and not (z > cz + 2 and abs(x) < 3):
                c.set(x, S, z, 'diorite_wall[up=true]' if (x + z) % 3 else GOLD) if c.get(x, S, z) is None else None
    end = math.pi / 2 - .35
    K.spiral(c, cx, cz, 1.0, 4.0, D1, G, 2.6, end - (G - D1) / 2.6, 'smooth_quartz' if False else 'polished_andesite')
    c.fill(cx, D1 + 1, cz, cx, G + 1, cz, 'quartz_pillar[axis=y]')
    for y in range(D1 + 5, G, 6):
        c.set(cx, y, cz, 'pearlescent_froglight[axis=y]')
    def door(y, z0, z1, x=1, h=3):
        for zz in range(min(z0, z1), max(z0, z1) + 1):
            for xx in range(-x - 1, x + 2):
                for yy in range(y - 1, y + h + 1):
                    edge = abs(xx) == x + 1 or yy in (y - 1, y + h)
                    if not edge:
                        c.set(xx, yy, zz, OPEN)
                    elif c.b.get((xx, yy, zz), (None,))[0] in (None, 'stone_bricks'):
                        c.set(xx, yy, zz, flag(xx, 0, zz) if yy == y - 1 else wall(xx, yy, zz))
        # nothing of the stair's own steps is touched beyond its rim
    def landing(y):
        """A level landing across the south of the stair's well, where a door leaves it."""
        for x in range(-2, 3):
            for z in range(cz + 2, cz + 5):
                if math.hypot(x, z - cz) <= 4.9:
                    c.set(x, y - 1, z, 'polished_andesite')
                    for k in range(0, 4):
                        c.set(x, y + k, z, OPEN)
    # the spiral passes the south at one height each turn: doors where it does
    def south_step(y):
        """The stair's own height at the south of the well, nearest to y (a turn is 16.3)."""
        t = 2 * math.pi * 2.6
        h = D1 + ((math.pi / 2 - (end - (G - D1) / 2.6)) % (2 * math.pi)) * 2.6
        return min((h + t * i for i in range(-1, 6)), key=lambda v: abs(v - y))
    for y in (54,):
        s = int(south_step(y))
        # a passage south that steps from the stair's height there to the floor wanted
        z = cz + 4
        yy = s + 1
        run = []
        while True:
            run.append((z, yy))
            if yy == y and z >= cz + 8 or z > -29 and y == 66 or z >= -27:
                break
            z += 1
            yy += (y > yy) - (y < yy)
        for (zz, h) in run:
            for x in range(-2, 3):
                for k in range(-1, 5):
                    edge = abs(x) == 2 or k in (-1, 4)
                    if edge:
                        if c.b.get((x, h + k, zz), (None,))[0] in (None, 'stone_bricks'):
                            c.set(x, h + k, zz, 'polished_andesite' if k == -1 else 'stone_bricks')
                    else:
                        c.set(x, h + k, zz, OPEN)
            for x in (-1, 0, 1):
                c.set(x, h - 1, zz, 'polished_andesite')
            if zz % 4 == 0:
                c.set(0, h + 3, zz, 'lantern[hanging=true]'); c.set(0, h + 4, zz, 'stone_bricks') if c.get(0, h + 4, zz) is None else None
    # on to the vault (its north wall at -29): three wide
    for z in range(-34, -26):
        for x in (-1, 0, 1):
            for y in (54, 55, 56, 57) if z < -28 else (54, 55, 56):
                c.set(x, y, z, OPEN)
            c.set(x, 53, z, 'polished_andesite')
        for x in (-2, 2):
            for y in range(53, 59):
                if z < -28:
                    c.set(x, y, z, 'stone_bricks')
        for x in range(-2, 3):
            c.set(x, 58, z, 'stone_bricks') if z < -28 else None
    # the undercroft: piers and groins, casks and stores
    for x0, x1, z0, z1 in ((-20, 20, -32, 38), (-40, -23, 8, 38), (23, 40, 8, 38)):
        for x in range(x0 + 4, x1 - 2, 8):
            for z in range(z0 + 4, z1 - 2, 8):
                if abs(x0) != 20 and math.hypot(abs(x + .5) - 33, z - 14) < 7:
                    continue
                c.fill(x, 66, z, x + 1, 72, z + 1, 'stone_bricks')
                for a in range(-2, 4):
                    for b in range(-2, 4):
                        if c.get(x + a, 72, z + b) is None:
                            c.set(x + a, 72, z + b, 'stone_bricks' if max(abs(a - .5), abs(b - .5)) < 2 else 'stone_brick_slab[type=top]')
                c.set(x, 69, z - 1, 'wall_torch[facing=north]'); c.set(x + 1, 69, z + 2, 'wall_torch[facing=south]')
    for s in (-1, 1):
        for z in (22, 23, 24):
            for x in (21, 22):
                for y in (66, 67, 68):
                    c.set(s * x, y, z, OPEN)
                c.set(s * x, 65, z, 'polished_andesite')
    for s in (-1, 1):                                              # down from the brick wings' stairs
        K.spiral(c, s * 33, 14, 1.4, 5.0, 65, G, 3.4, 1.2 - 9 / 3.4, 'polished_andesite'); c.fill(s * 33, 66, 14, s * 33, G, 14, 'quartz_pillar[axis=y]')
        for x in range(41, 95):                                    # and out under the garden, by an arch nobody looks at
            for z in range(21, 26):
                for y in range(65, 70):
                    edge = z in (21, 25) or y in (65, 69)
                    if x <= 89:
                        c.set(s * x, y, z, 'stone_bricks' if edge else OPEN)
                    elif not edge or z in (22, 23, 24) and y == 65 and x > 90:
                        c.set(s * x, y, z, 'air')
            if x % 8 == 4 and x < 89:
                c.set(s * x, 68, 23, 'lantern[hanging=true]')
        for z in (22, 23, 24):
            c.set(s * 90, 65, z, 'polished_andesite'); c.set(s * 91, 65, z, 'air'); c.set(s * 90, 69, z, 'smooth_quartz')
        for y in range(66, 69):
            c.set(s * 90, y, 22, 'dark_oak_leaves[persistent=true]')
    for z in range(10, 38, 2):
        c.keep('kitchen', -40, 66, z, 'east'); c.keep('store', 40, 66, z, 'west')
        for y in (66, 67):
            c.put(-23, y, z, 'barrel[facing=west]') if abs(z - 23) > 2 else None
    for z in range(-30, 38, 6):
        for s in (-1, 1):
            c.put(s * 20, 66, z, 'barrel[facing=up]'); c.put(s * 20, 67, z, 'barrel[facing=up]') if z % 4 else None
            c.keep('store', s * 20, 66, z + 2, 'east' if s < 0 else 'west')
    # ---------------------------------------------------------------- the first kings
    K.corridor(c, 0, cz + 5, 0, -27, D1, 4, dark, grave); c.cut(-1, D1 + 1, cz + 3, 1, D1 + 4, cz + 6)
    c.round_room(0, -14, 13, D1 + 1, D1 + 6, dark, grave, 5)
    for a in range(8):                                            # eight kings in stone, each in his bay
        t = a * math.pi / 4 + math.pi / 8
        x, z = round(math.cos(t) * 11), round(-14 + math.sin(t) * 11)
        c.set(x, D1 + 1, z, 'chiseled_polished_blackstone' if False else 'chiseled_deepslate'); c.fill(x, D1 + 2, z, x, D1 + 4, z, 'polished_andesite'); c.set(x, D1 + 5, z, GOLD)
        x, z = round(math.cos(t) * 7), round(-14 + math.sin(t) * 7)
        c.fill(x, D1 + 1, z, x, D1 + 9, z, 'polished_tuff'); c.set(x, D1 + 4, z, 'pearlescent_froglight[axis=y]')
    for x in range(-2, 3):
        for z in range(-16, -11):
            c.set(x, D1, z, GOLD if abs(x) + abs(z + 14) == 2 else 'lapis_block' if abs(x) + abs(z + 14) < 2 else 'polished_deepslate')
    K.trial(c, 0, D1 + 1, -14, 'skeleton', {'HandItems': L(10, [item('bow', 1, {'power': 3}), {}]), 'ArmorItems': L(10, [{}, {}, {}, item('golden_helmet')])}, 7, 3)
    K.vault(c, -9, D1 + 1, -22, 'east', 'fort_hidden')
    # west: the bodyguards who followed them; east: the drowned treasury road
    K.corridor(c, -13, -14, -20, -14, D1, 4, dark, grave)
    c.room(-46, D1 + 1, -26, -21, D1 + 7, -2, dark, grave)
    K.ribs(c, -46, -26, -21, -2, D1, D1 + 7, 'x', 6, 3)
    for z in range(-24, -3, 5):
        K.tomb(c, -44, z, D1 + 1, 'x', 'fort_armory' if z == -14 else None)
    c.fill(-36, D1 + 1, -2, -30, D1 + 5, -2, 'deepslate_bricks'); L1 = (-33, D1 + 2, -3); c.cut(-34, D1 + 1, -4, -32, D1 + 3, -3); c.set(*L1, 'lever[face=wall,facing=north,powered=false]')
    c.mark(-33, D1 - 1, -14, {'Kind': 'fight', 'Begin': '石の扉が落ちた。王に殉じた近衛たちが、墓から立ち上がる', 'Say': '近衛たちは再び眠りについた。奥の封印に触れられる', 'Room': [-42, D1 + 1, -26, -22, D1 + 6, -3], 'Doors': [-20, D1 + 1, -15, -20, D1 + 4, -13],
           'Spots': [-28, D1 + 1, -20, -28, D1 + 1, -8, -38, D1 + 1, -20, -38, D1 + 1, -8],
           'Waves': L(9, [L(10, [foe('skeleton', 4, '殉じた射手', arms(item('bow', 1, {'power': 3}), hp=60, **suit('iron', 2)))]),
                          L(10, [foe('zombie', 3, '殉じた近衛', arms(item('iron_sword', 1, {'sharpness': 3}), item('shield'), hp=90, **suit('iron', 3))), foe('stray', 2, None, arms(item('bow', 1, {'power': 3}), hp=60))]),
                          L(10, [foe('wither_skeleton', 1, '近衛隊長ガレオン', {**arms(item('netherite_sword', 1, {'sharpness': 5, 'fire_aspect': 1}), item('shield'), hp=650, **suit('netherite', 3)), 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(650)}, {'id': 'minecraft:generic.scale', 'base': Double(1.3)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(.8)}])}), foe('skeleton', 2, '殉じた射手', arms(item('bow', 1, {'power': 4}), hp=80))])])})
    K.corridor(c, 13, -14, 22, -14, D1, 4, dark, grave)
    c.room(23, D1 + 1, -26, 46, D1 + 6, -2, dark, grave)
    for x in range(25, 45):                                        # water over the floor, stones to cross by, plates that are not stones
        for z in range(-26, -1):
            if not (abs(z + 14) <= 1 and (x % 4 < 2)) and 26 < x < 43:
                c.set(x, D1, z, 'water'); c.set(x, D1 - 1, z, 'sea_lantern' if c.r.random() < .04 else 'dark_prismarine'); c.set(x, D1 - 2, z, 'deepslate_bricks')
    for z in (-21, -7):
        for x in range(28, 42, 6):
            c.fill(x, D1 - 1, z, x + 1, D1 + 6, z + 1, 'polished_tuff'); c.set(x, D1 + 3, z - 1 if z < -14 else z + 2, 'soul_wall_torch[facing=%s]' % ('north' if z < -14 else 'south'))
    keep_, c.stones = c.stones, ('deepslate_bricks',) + tuple(c.stones[1:])
    secret(c, 47, D1 + 1, -15, 'south', 'east'); c.stones = keep_
    c.room(50, D1 + 1, -18, 56, D1 + 4, -10, dark, 'polished_blackstone'); L2 = (56, D1 + 2, -14); c.set(*L2, 'lever[face=wall,facing=west,powered=false]')
    c.chest(53, D1 + 1, -18, 'south', 'royal_treasury'); c.chest(53, D1 + 1, -10, 'north', 'fort_hidden'); c.set(53, D1 + 4, -14, 'soul_lantern[hanging=true]')
    # south: the sealed door, the long stair
    c.room(-2, D1 + 1, 0, 2, D1 + 5, 8, dark, grave)
    for x in range(-2, 3):
        for y in range(D1 + 1, D1 + 6):
            c.set(x, y, 4, 'polished_blackstone' if abs(x) < 2 and y < D1 + 5 else GOLD); c.set(x, y, 5, 'iron_block' if abs(x) < 2 and y < D1 + 5 else 'deepslate_bricks')
    c.mark(0, D1 - 1, 4, {'Kind': 'seals', 'Levers': [*L1, *L2], 'Door': [-1, D1 + 1, 4, 1, D1 + 4, 5], 'Say': '二つの封印が解けた。地下帝国への道が開く――熱い風が吹き上げてくる'})
    for i in range(D1 - D2):
        c.room(-2, D1 - i, 9 + i, 2, D1 + 5 - i, 9 + i, dark, None)
        for x in range(-2, 3):
            c.set(x, D1 - i, 9 + i, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
        if i % 5 == 2:
            for s, f in ((-2, 'east'), (2, 'west')):
                c.set(s, D1 + 3 - i, 9 + i, f'soul_wall_torch[facing={f}]')
    # ---------------------------------------------------------------- the empire over the lava
    z0, z1, zc = 28, 82, 56
    rock = lambda x, y, z: c.r.choice(('blackstone', 'blackstone', 'basalt[axis=y]', 'smooth_basalt', 'deepslate', 'cobbled_deepslate'))
    for x in range(-40, 41):
        for z in range(z0 - 4, z1 + 5):
            n = math.sin(x * .31) * .6 + math.sin(z * .27 + 1) * .6 + math.sin((x + z) * .5) * .3
            q = math.hypot(x / 36, (z - zc) / 27)
            edge = 1 + n * .05
            if q <= edge + .12:
                hi = D2 + 5 + int(math.sqrt(max(0, 1 - (q / edge) ** 2)) * 11 + n)
                for y in range(D2 - 3, hi + 3):
                    if (x, y, z) in c.b and y > D2 and c.b[(x, y, z)][0] != OPEN and z < z0 + 2:
                        continue
                    if q <= edge and D2 - 1 <= y <= hi:
                        c.set(x, y, z, 'lava' if y <= D2 - 1 else OPEN)
                    elif (x, y, z) not in c.b:
                        c.set(x, y, z, rock(x, y, z))
    def deck(x0_, z0_, x1_, z1_, m='polished_blackstone_bricks'):
        for x in range(x0_, x1_ + 1):
            for z in range(z0_, z1_ + 1):
                c.set(x, D2, z, m if (x * 3 + z) % 7 else 'cracked_polished_blackstone_bricks')
                if (x in (x0_, x1_) or z in (z0_, z1_)) and (x + z) % 5 == 0:
                    c.set(x, D2 - 1, z, 'polished_basalt[axis=y]'); c.set(x, D2 - 2, z, 'polished_basalt[axis=y]')
    for z in range(z0 - 2, z0 + 8):
        for x in range(-2, 3):
            for y in range(D2 + 1, D2 + 6):
                c.set(x, y, z, OPEN)
    deck(-3, z0, 3, zc - 14)                                    # the bridge to the great square
    for x in range(-15, 16):
        for z in range(zc - 15, zc + 16):
            q = math.hypot(x, z - zc)
            if q <= 14.6:
                c.set(x, D2, z, 'gilded_blackstone' if int(q) in (6, 13) else 'crying_obsidian' if q < 2 else 'polished_blackstone' if (x // 2 + z // 2) % 2 else 'polished_blackstone_bricks')
                if q > 13.6 and (x + z) % 3 == 0:
                    c.set(x, D2 - 1, z, 'polished_basalt[axis=y]')
    for s in (-1, 1):                                                # the houses on their piers
        deck(*sorted((s * 14, s * 20))[:1], zc - 1, sorted((s * 14, s * 20))[1], zc + 1)
        for hz, k in ((zc - 10, 0), (zc + 4, 1)):
            x0_, x1_ = sorted((s * 20, s * 30))
            deck(x0_, hz - 2, x1_, hz + 8)
            a0, a1 = sorted((s * 22, s * 29))
            for x, z in frame(a0, hz, a1, hz + 6):
                for y in range(D2 + 1, D2 + 5):
                    post = (x in (a0, a1)) and z in (hz, hz + 6)
                    c.set(x, y, z, 'crimson_stem[axis=y]' if post else 'red_nether_bricks' if y > D2 + 1 else 'polished_blackstone_bricks')
            for t in range(5):
                for z in range(hz - 1, hz + 8):
                    for x in ((a0 - 1 + t), (a1 + 1 - t)):
                        if a0 - 1 + t <= a1 + 1 - t:
                            c.set(x, D2 + 5 + t, z, 'nether_brick_stairs[facing=%s,half=bottom]' % ('east' if x == a0 - 1 + t else 'west'))
                    for x in range(a0 + t, a1 - t + 1):
                        if z in (hz, hz + 6):
                            c.set(x, D2 + 5 + t, z, 'crimson_planks')
            dx = a1 if s < 0 else a0
            c.cut(dx, D2 + 1, hz + 3, dx, D2 + 2, hz + 3); c.set(dx, D2 + 3, hz + 2, 'shroomlight')
            c.chest(a0 + 1 if s < 0 else a1 - 1, D2 + 1, hz + 1, 'south', ('fort_armory', 'royal_treasury')[(k + (s > 0)) % 2]); c.set(a0 + 3, D2 + 1, hz + 5, ('blast_furnace[facing=north]', 'smithing_table', 'crafting_table', 'loom[facing=north]')[k + (s > 0) * 2])
            c.set((a0 + a1) // 2, D2 + 4, hz + 3, 'soul_lantern[hanging=true]'); c.set((a0 + a1) // 2, D2 + 5, hz + 3, 'crimson_planks')
        deck(*sorted((s * 20, s * 22))[:1], zc - 6, sorted((s * 20, s * 22))[1], zc + 6)
    for a in range(6):
        t = a * math.pi / 3 + .5
        x, z = round(math.cos(t) * 11), round(zc + math.sin(t) * 11)
        c.fill(x, D2 + 1, z, x, D2 + 7, z, 'polished_basalt[axis=y]'); c.set(x, D2 + 4, z, 'shroomlight'); c.set(x, D2 + 8, z, 'soul_campfire[lit=true]')
    kingboss = {**arms(item('netherite_sword', 1, {'sharpness': 6, 'fire_aspect': 2}), None, hp=1400, **suit('netherite', 4)), 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(1400)}, {'id': 'minecraft:generic.scale', 'base': Double(1.7)}, {'id': 'minecraft:generic.attack_damage', 'base': Double(16)},
                {'id': 'minecraft:generic.movement_speed', 'base': Double(.28)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(1)}])}
    c.mark(0, D2 - 1, zc, {'Kind': 'fight', 'Begin': '溶岩の底から、王冠をかぶった影が立ち上がる――「まだ、余の国だ」', 'Say': '初代の王は、ようやく玉座を降りた。宝物庫の道が開く', 'Room': [-13, D2 + 1, zc - 13, 13, D2 + 9, zc + 13], 'Doors': [-3, D2 + 1, zc - 15, 3, D2 + 4, zc - 15, -2, D2 + 1, zc + 15, 2, D2 + 4, zc + 15],
           'Spots': [-6, D2 + 1, zc - 5, 6, D2 + 1, zc - 5, -6, D2 + 1, zc + 6, 6, D2 + 1, zc + 6],
           'Waves': L(9, [L(10, [foe('piglin_brute', 3, '地下帝国の番兵', {**arms(item('golden_axe', 1, {'sharpness': 4}), hp=110), 'IsImmuneToZombification': Byte(1)}), foe('blaze', 3)]),
                          L(10, [foe('wither_skeleton', 4, '地下帝国の騎士', arms(item('netherite_axe', 1, {'sharpness': 3}), hp=130, **suit('golden', 3))), foe('blaze', 2)]),
                          L(10, [foe('wither_skeleton', 1, '初代王アルデバラン', kingboss), foe('piglin_brute', 2, '王の盾', {**arms(item('netherite_axe', 1, {'sharpness': 4}), hp=220), 'IsImmuneToZombification': Byte(1)})])])})
    c.room(-2, D2 + 1, zc + 15, 2, D2 + 5, zc + 27, rock, 'polished_blackstone_bricks'); 
    for z in range(zc + 14, zc + 28):
        for x in range(-2, 3):
            c.set(x, D2, z, 'polished_blackstone_bricks')
            for y in range(D2 + 1, D2 + 5):
                c.set(x, y, z, OPEN)
    c.room(-9, D2 + 1, zc + 28, 9, D2 + 6, zc + 38, lambda x, y, z: 'gilded_blackstone' if c.r.random() < .3 else 'polished_blackstone_bricks', 'polished_blackstone')
    c.cut(-2, D2 + 1, zc + 27, 2, D2 + 4, zc + 28)
    for z in range(zc + 13, zc + 29):
        for x in range(-2, 3):
            for y in range(D2 + 1, D2 + 5):
                c.set(x, y, z, OPEN)
    for i, x in enumerate((-8, -4, 0, 4, 8)):
        c.chest(x, D2 + 1, zc + 38, 'north', 'royal_treasury' if i % 2 == 0 else 'fort_hidden')
    for x in range(-9, 10):
        for z in range(zc + 33, zc + 37):
            if x % 4 and c.r.random() < .35:
                c.put(x, D2 + 1, z, c.r.choice((GOLD, 'raw_gold_block', GOLD, 'emerald_block', 'light_weighted_pressure_plate[power=0]')))
    c.set(-6, D2 + 6, zc + 31, 'soul_lantern[hanging=true]'); c.set(6, D2 + 6, zc + 31, 'soul_lantern[hanging=true]')
    return zc


def out(c, zc):
    """The way up from the bottom: a column of rising water into the forecourt's west lawn, in a well house."""
    x, z = 12, zc + 31
    c.room(10, D2 + 1, z, 11, D2 + 3, z, None, 'polished_blackstone')
    for y in range(D2 - 1, S):
        for a in range(-1, 2):
            for b in range(-1, 2):
                if (a, b) != (0, 0) and not (a == -1 and b == 0 and D2 < y <= D2 + 2):
                    c.set(x + a, y, z + b, 'prismarine_bricks')
        c.set(x, y, z, 'prismarine_bricks' if y < D2 else 'soul_sand' if y == D2 else 'bubble_column[drag=false]')


def court(c):
    P = c.post
    P('KING', 0, 79, -28, 0, 'throne')
    for x, z in ((-4, -29), (-4, -26), (4, -29), (4, -26), (-7, -28), (7, -28)):
        P('BODYGUARD', x, 78, z, 0, 'throne')
    P('SAGE', 2, 78, -25, 0, 'throne'); P('ARCHMAGE', -2, 78, -25, 0, 'throne')
    P('GENERAL', -6, 75, -19, -90, 'throne'); P('GENERAL', 6, 75, -19, 90, 'throne')
    for z in range(-14, 27, 8):
        P('IMPERIAL', -5, 75, z, -90, 'throne'); P('IMPERIAL', 5, 75, z, 90, 'throne')
    for z in (34, 38):
        P('GUARD', -4, 75, z, 0, 'throne'); P('GUARD', 4, 75, z, 0, 'throne')
    P('GENERAL', -4, 75, -83, 180, 'keep'); P('IMPERIAL', 4, 75, -83, 180, 'keep'); P('GENERAL', 6, 75, 81, 0, 'keep'); P('IMPERIAL', -6, 75, 81, 0, 'keep')
    for s in (-1, 1):
        for z in (-7, 7):
            P('IMPERIAL', s * 63, 75, z, -90 * s, 'keep')
        for x, y, z, w in ((13, 82, -4, 90 * s), (13, 82, 24, 90 * s), (8, 84, 49, 0), (24, 96, -4, -90 * s), (24, 96, -26, -90 * s), (16, 75, 88, 0), (30, 75, 80, 0), (1, 123, -49, 0), (1, 123, -77, 180)):
            P('GUARD', s * x, y, z, w, 'keep')
        for x, z in ((34, -86), (32, 88)):                         # against what flies: clear sky over them
            c.posts.append({'role': 'TANK', 'x': s * x, 'y': 75, 'z': z, 'yaw': 180 if z < 0 else 0, 'post': 'aa', 'vehicle': 'hpj_11', 'seats': 1, 'still': True})
            for a in range(-2, 3):
                for b in range(-2, 3):
                    c.cut(s * x + a, 75, z + b, s * x + a, 80, z + b); c.set(s * x + a, 74, z + b, 'light_gray_concrete' if max(abs(a), abs(b)) < 2 else 'smooth_quartz')


def finery(c):
    """(r114) What the kit hangs on it: a dome over the hall of the throne, gables of stone before the great roof, two stair turrets in the corners of the marble court, a rose window for the chapel, needles on the keep's parapet."""
    k = Y.adopt(c, roof=lambda x, y, z: None if y < G + 7 else 'dome' if abs(x) > 72 and abs(z) > 70 or abs(x) < 24 and z > 78 else 'roof', floor=lambda x, z: G if max(abs(x), abs(z)) <= 91 else 64)
    for j in c.jobs:
        j(k)
    H = G + 32
    ridge = max(y for y in range(H, YT) if c.get(0, y, 0))
    # the dome over the hall, on its drum
    for x in range(-11, 12):
        for z in range(-9, 14):
            q, e = max(abs(x), abs(z - 2)), abs(x) + abs(z - 2)
            for y in range(ridge - 5, ridge + 1):
                if q <= 11 and e <= 17 and (q == 11 or e in (16, 17) or y == ridge): k.g.set(x, y, z, '#trim' if y in (ridge, ridge - 5) or q == 11 and e in (16, 17) else '#wall')
    Y.drumwall(k, 0, 2, 9, ridge + 1, ridge + 10, 12, a0=math.pi / 12)
    Y.dome(k, 0, 2, 9, ridge + 11, 11, n=12)
    for x, z in ((-11, -3), (11, -3), (-11, 7), (11, 7), (-5, -9), (5, -9), (-5, 13), (5, 13)):
        k.needle(x, z, ridge + 1, 5, 'trim', GOLD)
    # gables of stone before the great roof, between the round windows
    for s, f in ((-1, 'west'), (1, 'east')):
        for z in (-17, 7, 31):
            k.stonegable(s * 18, H + 1, z, f, 3, 8)
    # turrets in the corners of the marble court: they hang from the first floor, one goes in under them
    for s in (-1, 1):
        x, z = s * 19, 49
        for i in range(0, 5):
            q = .4 + i * .42
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if math.hypot(dx, dz) <= q + .32:
                        k.g.put(x + dx, G + 9 + i, z + dz, '#trim|st|%s|top' % Y.OPP[Y.outward(dx, dz)] if math.hypot(dx, dz) > q - .5 and (dx or dz) else '#trim')
        k.tower(x, z, 2, G + 14, G + 40, belts=(0, 12), foot=0, head=0, headh=0, win=6, roof=None, crown=False, n=8, wh=3, floors=(), ribs=0)
        k.lanterned(x, z, 3, G + 41, 16, 'dome', 'trim', needles=0)
    # the keep: needles along its parapet, a gable to each side that looks out
    T = G + 48
    for x, z, f in ((0, K0, 'north'), (-17, KC[1], 'west'), (17, KC[1], 'east')):
        for q in (-6, 6):
            k.stonegable(x + (q if f == 'north' else 0), T + 1, z + (0 if f == 'north' else q), f, 2, 6)
    # the chapel: a rose in its gable, needles at its corners
    Y.rose(k, 52, G + 30, -27, 'south', 3)
    for x in (43, 61):
        k.needle(x, -27, G + 26, 8, 'trim', GOLD)
    k.hangs = (14, 'blue_wool', 'yellow_wool', 'gold_block', 3, 9)
    n = Y.release(k, c)
    print('finery', n, 'leaded', Y.leaded(c))


def castle():
    c = Castle()
    terrace(c)
    audience(c); ranges(c); mirrors(c); keep(c); front(c); rooms(c)
    gate(c); courts(c); gardens(c); battlefield(c)
    zc = below(c); out(c, zc)
    finery(c)
    court(c)
    return c


if __name__ == '__main__':
    to = sys.argv[1]
    os.makedirs(to, exist_ok=True)
    c = castle()
    moved = Castle.__new__(Castle); moved.__dict__ = dict(c.__dict__)
    b = {}
    for (x, y, z), (s, n) in c.b.items():
        if s is None:
            continue
        b[(x + R, y - YB, z + R)] = ('cave_air' if s in ('air', OPEN) else s, n)
    c.b, c.w, c.h, c.d = b, 2 * R + 1, YT - YB + 1, 2 * R + 1
    print('blocks', len(b), 'gates', getattr(c, 'gates', 0), 'stock places', len(c.stock), 'loot', sum('LootTable' in (q or {}) for _, q in b.values()))
    json.dump({'posts': c.posts, 'stock': c.stock, 'origin': [R, YB]}, open(os.path.join(to, 'castle.json'), 'w'))
    print(c.save(os.path.join(to, 'castle.nbt')))
