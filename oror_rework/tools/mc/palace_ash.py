"""palace_ash.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the city of Carcassonne, its two rings of wall with fifty towers under pointed hats, shut round a mountain that burns. A ditch of fire and a bridge; the outer wall, low, its towers open to the back; the lists between, where who has taken the first wall stands under the second; the
gate between two great towers; a ward of smithies and barracks with steep roofs; then the mountain in three steps, fire running down beside the stair, four towers under crowns of ribs chained to the keep; and the keep of eight sides, on it a bowl of fire under the greatest crown, a hundred and ten over the ditch. Black stone, dark red, fire."""
import math, random
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_ash as GA
import fillyard as FY
import palace_dark as PD

import citywall as CW
import quarter as Q

C, W, D = 96, 193, 168
CZ = 74                                                                 # the middle of the oval


def cite(P):
    k = Castle('castle', P, 91, work='lintel bracket frieze blind', frieze=('red_glazed_terracotta gilded_blackstone', dict(lay='two')), wall=('polished_blackstone_bricks', dict()), base=('polished_blackstone polished_blackstone_bricks', dict()),
               rock=('smooth_basalt basalt[axis=y] blackstone blackstone polished_blackstone', dict(wild=True, base=.35, cloud=1., foot=5, scale=4)), trim=('red_nether_bricks', dict()), roof=('nether_bricks red_nether_bricks', dict(course=4)), fire=('shroomlight magma_block magma_block', dict(wild=True, base=.45, cloud=1.2, foot=0, scale=1.7, eave=0)),
               floor=('polished_blackstone', dict(foot=0)), beam=('mangrove_planks', dict()), glass=('orange_stained_glass_pane', dict()), pave=('polished_deepslate polished_blackstone_bricks', dict(lay='tile')))
    k.ball = 'shroomlight'; k.stains = ('red', 'orange', 'yellow', 'magenta'); k.hangs = (8, 'red_wool', 'orange_wool', 'gold_block'); k.mid = (C, CZ)
    g = k.g; T, W_, BS = Mat('trim'), Mat('wall'), Mat('base'); H1, H2 = 9, 17; R = random.Random(12)
    # ------------------------------------------------------------------------------------ the two ovals, as they lie on their hill over the Aude; the ditch of fire without
    O1, O2 = CW.field(CW.oval(C, CZ, 84, 64, 2.3), 0, 0, W, 152), CW.field(CW.oval(C, CZ, 65, 46, 2.3), 24, 20, W - 24, 130)
    CW.pave(k, O1, from_=0); CW.moat(k, O1, 2.4, 9.5, '#fire', '#rock', lambda x, z: T.b if (x + z) % 6 == 0 else T.wl, skip=lambda x, z: abs(x - C) < 6 and z > CZ)
    zo, zi = CZ + 64, CZ + 46
    for z in range(zo - 2, zo + 14):
        for q in range(-5, 6):
            g.set(C + q, 0, z, '#pave' if abs(q) < 5 else T.b); k.floors[(C + q, z)] = 0
            if abs(q) == 5 and z > zo + 1: g.set(C + q, 1, z, T.b); g.set(C + q, 2, z, T.b if z % 6 == 0 else T.wl); (g.set(C + q, 3, z, T.b), g.set(C + q, 4, z, 'shroomlight')) if z % 6 == 0 else None
    CW.ring(k, O1, 0, H1, 4); CW.ring(k, O2, 0, H2, 5)
    def along(f, a, b, n, off=0., gap=.13):                             # towers at uneven steps round an oval, none where the gate is
        for i in range(n):
            t = (i + off) / n * 2 * math.pi + R.uniform(-.05, .05); u, v = math.cos(t), math.sin(t); r = (abs(u) ** 2.3 + abs(v) ** 2.3) ** (-1 / 2.3); x, z = round(C + u * r * a), round(CZ + v * r * b)
            if abs(x - C) < 16 and z > CZ or any(math.hypot(x - a_, z - b_) < 15 for a_, b_ in ((C - 36, 74), (C + 37, 72), (C - 33, 38), (C + 33, 37))): continue      # (r115: nor in the side of a pylon)
            f(x, z, i, 'south' if v < -.7 else 'north' if v > .7 else 'east' if u < 0 else 'west')
    def low(x, z, i, f): h = R.choice((13, 14, 16, 19, 22)); r = R.choice((3, 4, 4, 5)); k.tower(x, z, r, 0, h, belts=(H1,), headh=4, foot=1.6, footh=6, n=4, a0=0, win=6, roof=R.choice((9, 12, 15)) if i % 3 else None, crown=not i % 3, floors=(6, 12) if r > 3 else (), door=f if r > 3 else None)
    def tall(x, z, i, f):
        big = i % 4 == 1; r = 6 if big else R.choice((4, 5, 5)); h = R.choice((34, 38)) if big else R.choice((24, 27, 30)); rf = 25 if big else R.choice((15, 18, 21)); t = k.tower(x, z, r, 0, h, shape='sq' if i % 5 == 3 else 'round', belts=(9, 18), headh=6, foot=2.2, footh=9, n=4, a0=0, win=8, wh=4, roof=None if big else rf, crown=False, floors=(7, 13, 19, 25), door=f)
        k.lanterned(x, z, r + 1, t, rf, light='shroomlight') if big else None
    along(low, 82, 62, 23, .5); along(tall, 63, 44, 15, .3)
    # the outer gate, the inner between its two great towers
    for s in (-1, 1): k.tower(C + s * 9, zo - 1, 4, 0, 21, belts=(9,), headh=5, foot=1.6, footh=6, n=4, a0=90, win=6, roof=17, floors=(7, 14), door='north')
    g.box(C - 5, 1, zo - 6, C + 5, 13, zo, W_.b); k.crested(C - 5, zo - 6, C + 5, zo, 14, 'ns', 5, 4)
    for q in range(-3, 4):
        for z in range(zo - 8, zo + 4): [g.set(C + q, y, z, AIR) for y in range(1, 9 - (abs(q) == 3) * 2 - (abs(q) == 2))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, zo + 1, 'south', 3, 8, 2, orders=1, pointed=True); k.arch(C, 0, zo - 6, 'north', 3, 8, 2, orders=1, pointed=True); g.set(C, 7, zo - 3, lantern(P['lamp'], True)); g.put(C, 8, zo - 3, 'chain[axis=y,waterlogged=false]')
    for s in (-1, 1): k.tower(C + s * 13, zi, 6, 0, 38 if s > 0 else 34, belts=(10, 20), headh=7, foot=2.2, footh=9, n=4, a0=90, win=8, wh=4, roof=None, crown=False, floors=(7, 13, 19, 25, 31), door='north'); k.lanterned(C + s * 13, zi, 7, 39 if s > 0 else 35, 28, light='shroomlight')
    CW.climb(k, C - 22, zo - 6, 0, H1, 'west'); CW.climb(k, C + 27, zi - 9, 0, H2, 'east')
    old = GA.C
    try:
        GA.C = C; gate(k, H2, zi + 1)
        # -------------------------------------------------------------------------------- the mountain in three steps, fire down it
        lv = ((31, 33, 84, 0, 8), (25, 32, 75, 8, 16), (19, 31, 66, 16, 24))
        for i, (hw, z0, z1, y0, y1) in enumerate(lv): GA.zig(k, C - hw, z0 - (2 - i) * 2, C + hw, z1, y0, y1)
        for (hw, z0, z1, y0, y1) in lv:
            n = y1 - y0; k.flight(C, y0, z1 + n, n, 'north', 4, role='trim', under='wall'); [g.set(C + q, y1 + h, z, AIR) for q in range(-4, 5) for z in (z1, z1 + 1, z1 - 1) for h in (1, 2, 3, 4)]
            for s in (-1, 1):
                for i in range(n + 1):
                    z = z1 + 1 + (n - i) // 3
                    for q in (8, 9, 10): g.set(C + s * q, y0 + i, z, '#fire'); g.set(C + s * q, y0 + i, z1, '#fire') if i == n else None
                    for q in (7, 11): g.set(C + s * q, y0 + i, z, T.b); g.set(C + s * q, y0 + i, z + 1, T.b)
                for z in range(z1 - 6, z1 + 1): [g.set(C + s * q, y1, z, '#fire' if q in (8, 9, 10) else T.b) for q in (7, 8, 9, 10, 11)]
        for x, z, h in ((C - 36, 74, 34), (C + 37, 72, 40), (C - 33, 38, 46), (C + 33, 37, 42)): pylon(k, x, z, h)
        GA.tower(k, C, 49, 24, P)
    finally: GA.C = old
    # ------------------------------------------------------------------------------------ the ward and the lists built up; what stands about between

    for x, z in ((C - 9, 96), (C + 9, 96), (C - 9, 112), (C + 9, 112), (C - 10, 128), (C + 10, 128)): k.lamp(x, z, 0)
    k.gate = dict(z=zo - 2, half=2, y=(1, 7), under=(zo + 2, zo + 10), x=C); k.start = (C, 1, zo + 13)
    Q.pack(k, [(0, 0, W, 150)], keep=[(C - 6, 84, C + 6, zo), (C - 12, 90, C + 12, 100)], seed=5, most=60, high=44)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, lambda k, x, z, y, r: brazier(k, x, z, y)), (2, fl(FY.stores)), (3, fl(FY.bed, tree=None, soil='crimson_nylium', flowers=('crimson_fungus', 'crimson_roots', 'warped_fungus'), hedge=None, dens=.6)), (2, fl(FY.wagon, load='raw_iron_block')), (2, fl(FY.booth)), (1, fl(FY.crate))]
    FY.fill(k, C, [(8, 8, W - 8, 146)], KD, gap=1, pairs=False)
    return k


def gate(k, H, z1):
    """Between the two great towers of the inner wall: a house three floors high, a pediment with a round window of fire, the way under it in three orders."""
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); z0 = z1 - 12; t = k.hall(C - 9, z0, C + 9, z1, 0, (11, 7, 7), bay=7, wide=1, plinth=2, pier=False); k.roof(C - 9, z0, C + 9, z1, t + 1, 'z', 1.9, 1)
    for q in range(-3, 4):
        for z in range(z0 - 2, z1 + 4): [g.set(C + q, y, z, AIR) for y in range(1, 10 - abs(q))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, z1 + 1, 'south', 3, 8, 3, orders=2, pointed=True); k.arch(C, 0, z0, 'north', 3, 8, 2, orders=1, pointed=True)
    for a in range(-3, 4):
        for b in range(-3, 4):
            d = math.hypot(a, b)
            if d <= 3.3: g.set(C + a, 16 + b, z1, T.b if d > 2.4 or a == 0 or b == 0 else 'orange_stained_glass'); g.set(C + a, 16 + b, z1 - 1, '#fire' if d <= 2.4 else W_.b)
    for s in (-1, 1): [g.set(C + s * v, y, z1 - 3, AIR) for v in (7, 8, 9, 10) for y in (12, 13, 14, 15)]; [g.set(C + s * v, 11, z1 - 3, '#floor') for v in (8, 9, 10)]; [g.set(C + s * v, 12, 165, T.st('west' if s > 0 else 'east')) for v in (10,)] if False else None
    for z in (z0 + 3, z1 - 3): g.set(C, 7, z, lantern(k.P['lamp'], True)); [g.put(C, y, z, 'chain[axis=y,waterlogged=false]') for y in (8, 9)]
    for s in (-1, 1): k.chest(C + s * 6, 12, z0 + 3, 'south'); k.bed(C + s * 4, 12, z0 + 3, 'south'); k.banner(C + s * 6, 24, z1, 'south', 'red_wool', 8, 0)
    for v in range(12, 19): g.set(C + 5, v, z0 + 2, S('ladder', facing='south', waterlogged='false'))
    [g.set(C + 5, v, z0 + 2, AIR) for v in (19, 20)]
    for v in range(1, 12): g.set(C + 7, v, z0 + 2, S('ladder', facing='south', waterlogged='false'))
    g.set(C + 7, 12, z0 + 2, AIR); g.set(C + 7, 13, z0 + 2, AIR); [g.set(C + 7, y, z0 + 3, AIR) for y in (1, 2)]
    for q in (4, 5, 6): [g.set(C + q, y, z0 + 4, AIR) for y in (1, 2, 3)]


def pylon(k, cx, cz, h):
    """A tower of eight sides under a crown of ribs, a chain from it to the keep."""
    s = 1 if cx > C else -1; k.tower(cx, cz, 5, 0, h, shape='oct', belts=(9, 18, 27, 38), headh=6, foot=2.4, footh=10, win=8, wh=4, n=4, a0=0, roof=None, crown=False, floors=(9, 18, 27, 36), glass='#glass'); GA.crownspire(k, cx, cz, 5, h + 1, 19, 8)
    k.arch(cx, 0, cz + 7, 'south', 0, 3, 5) if cz > 60 else k.arch(cx, 0, cz + 7, 'south', 0, 3, 5); k.chains((cx - s * 5, h - 2, cz), (C + s * 13, 58 + (h - 38) // 2, 49 + (5 if cz > 60 else -5)), 10)


def smithy(k, cx, cz, s):
    """A smithy against the mountain: open to the ward under a steep roof, a hearth as broad as the room, three stacks that smoke."""
    g = k.g; T = Mat('trim'); x0, x1, z0, z1 = cx - 8, cx + 8, cz - 1, cz + 11
    t = k.hall(x0, z0, x1, z1, 0, (9,), bay=6, wide=1, plinth=2, pier=False); k.roof(x0, z0, x1, z1, t + 1, 'x', 1.7, 1); [k.arch(cx + q, 0, z1, 'south', 1, 5, 3, orders=1, pointed=True) for q in (-5, 5)]
    for x in range(cx - 4, cx + 5): [g.set(x, v, z, '#fire' if v in (2, 3) and abs(x - cx) < 4 and z == z0 + 2 else T.b) for v in range(1, 6) for z in (z0 + 2,)]
    for q in (-5, 0, 5):
        k.tower(cx + q, z0, 2, 0, 24 + (q == 0) * 5, belts=(14,), head=1, headh=3, foot=0, win=0, roof=None, crown=False, floors=()); y = 24 + (q == 0) * 5; g.set(cx + q, y, z0, 'hay_block[axis=y]'); g.set(cx + q, y + 1, z0, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); [g.set(cx + q + a, y + 1, z0 + b, T.st(OPP[outward(a, b)])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for x, st in ((cx - 2, 'anvil[facing=north]'), (cx + 2, 'smithing_table'), (cx, 'grindstone[face=floor,facing=south]'), (cx + 5, 'blast_furnace[facing=south,lit=false]')): g.set(x, 1, z0 + 5, st, {'id': 'minecraft:blast_furnace'} if 'furnace' in st else None)
    k.chest(x0 + 2, 1, z0 + 4, 'east'); k.chest(x1 - 2, 1, z0 + 4, 'west'); g.set(cx, 7, z0 + 7, lantern(k.P['lamp'], True)); g.put(cx, 8, z0 + 7, 'chain[axis=y,waterlogged=false]')


def brazier(k, x, z, y=0):
    """A bowl of fire on a foot of stone."""
    g = k.g; T = Mat('trim')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): g.set(x + a, y + 1, z + b, T.b if a == 0 or b == 0 else T.sb()); g.set(x + a, y + 3, z + b, T.up(OPP[outward(a, b)]) if a or b else T.b)
    g.set(x, y + 2, z, T.wl); g.set(x, y + 4, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


CASTLES = {'dark_ash': cite}
