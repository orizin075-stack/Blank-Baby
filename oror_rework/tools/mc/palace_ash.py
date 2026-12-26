"""palace_ash.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the city of Carcassonne, its two rings of wall with fifty towers under pointed hats, shut round a mountain that burns. A ditch of fire and a bridge; the outer wall, low, its towers open to the back; the lists between, where who has taken the first wall stands under the second; the
gate between two great towers; a ward of smithies and barracks with steep roofs; then the mountain in three steps, fire running down beside the stair, four towers under crowns of ribs chained to the keep; and the keep of eight sides, on it a bowl of fire under the greatest crown, a hundred and ten over the ditch. Black stone, dark red, fire."""
import math
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_ash as GA
import fillyard as FY
import palace_dark as PD

C, W, D = 75, 151, 201


def cite(P):
    k = Castle('castle', P, 91, work='lintel bracket frieze blind', frieze=('red_glazed_terracotta gilded_blackstone', dict(lay='two')), wall=('polished_blackstone_bricks', dict()), base=('polished_blackstone polished_blackstone_bricks', dict()),
               rock=('smooth_basalt basalt[axis=y] blackstone blackstone polished_blackstone', dict(wild=True, base=.35, cloud=1., foot=5, scale=4)), trim=('red_nether_bricks', dict()), roof=('nether_bricks red_nether_bricks', dict(course=4)), fire=('shroomlight magma_block magma_block', dict(wild=True, base=.45, cloud=1.2, foot=0, scale=1.7, eave=0)),
               floor=('polished_blackstone', dict(foot=0)), beam=('mangrove_planks', dict()), glass=('orange_stained_glass_pane', dict()), pave=('polished_deepslate polished_blackstone_bricks', dict(lay='tile')))
    k.ball = 'shroomlight'; k.stains = ('red', 'orange', 'yellow', 'magenta'); k.hangs = (8, 'red_wool', 'orange_wool', 'gold_block'); k.mid = (C, 100)
    g = k.g; T, W_, BS = Mat('trim'), Mat('wall'), Mat('base'); H1, H2 = 9, 18
    k.pave(6, 6, W - 7, 187, 0, '#pave')
    # ------------------------------------------------------------------------------------ the ditch of fire, the bridge
    for x in range(4, W - 4):
        for z in range(188, 197): e = x in (4, W - 5) or z in (188, 196); g.set(x, 0, z, '#rock' if e else '#fire'); k.floors[(x, z)] = 0; g.set(x, 1, z, T.b if x % 6 == 0 else T.wl) if z == 196 and abs(x - C) > 5 else None
    for z in range(185, D):
        for q in range(-5, 6):
            g.set(C + q, 0, z, '#pave' if abs(q) < 5 else T.b); k.floors[(C + q, z)] = 0
            if abs(q) == 5: g.set(C + q, 1, z, T.b); g.set(C + q, 2, z, T.b if z % 6 == 0 else T.wl); (g.set(C + q, 3, z, T.b), g.set(C + q, 4, z, 'shroomlight')) if z % 6 == 0 else None
    # ------------------------------------------------------------------------------------ the outer wall and its low towers
    k.curtain(8, 185, C - 9, 185, 0, H1, 'south', bay=9, stairs=((24, 1),)); k.curtain(C + 9, 185, W - 9, 185, 0, H1, 'south', bay=9, stairs=((14, 1),)); k.curtain(8, 8, 8, 185, 0, H1, 'west', bay=9); k.curtain(W - 9, 185, W - 9, 8, 0, H1, 'east', bay=9); k.curtain(W - 9, 8, 8, 8, 0, H1, 'north', bay=9)
    for x, z in [(a, b) for a in (9, W - 10) for b in (10, 44, 78, 112, 146, 184)] + [(a, b) for b in (184, 9) for a in (38, W - 39)] + [(C, 9)]:
        f = 'north' if z > 180 else 'south' if z < 12 else 'east' if x < C else 'west'; k.tower(x, z, 4, 0, 17, belts=(H1,), headh=4, foot=1.6, footh=6, n=4, a0=0, win=6, roof=15, floors=(6, 12), door=f)
    for s in (-1, 1): k.tower(C + s * 9, 185, 4, 0, 21, belts=(9,), headh=5, foot=1.6, footh=6, n=4, a0=90, win=6, roof=17, floors=(7, 14), door='north')
    g.box(C - 5, 1, 181, C + 5, 13, 186, W_.b); k.crested(C - 5, 181, C + 5, 186, 14, 'ns', 5, 4)
    for q in range(-3, 4):
        for z in range(179, 190): [g.set(C + q, y, z, AIR) for y in range(1, 9 - (abs(q) == 3) * 2 - (abs(q) == 2))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, 187, 'south', 3, 8, 2, orders=1, pointed=True); k.arch(C, 0, 181, 'north', 3, 8, 2, orders=1, pointed=True); g.set(C, 7, 184, lantern(P['lamp'], True)); g.put(C, 8, 184, 'chain[axis=y,waterlogged=false]')
    # ------------------------------------------------------------------------------------ the inner wall, twice as high, its great towers under pointed hats
    a0, a1, b0, b1 = 24, W - 25, 22, 166
    k.curtain(a0, b1, C - 11, b1, 0, H2, 'south', bay=9); k.curtain(C + 11, b1, a1, b1, 0, H2, 'south', bay=9); k.curtain(a0, b0, a0, b1, 0, H2, 'west', bay=9); k.curtain(a1, b1, a1, b0, 0, H2, 'east', bay=9); k.curtain(a1, b0, a0, b0, 0, H2, 'north', bay=9)
    for x, z, r, h, rf in [(a, b, 6, 34, 24) for a in (a0 + 1, a1 - 1) for b in (b0 + 1, b1 - 1)] + [(a, b, 5, 28, 20) for a in (a0, a1) for b in (58, 94, 130)] + [(47, b1, 5, 28, 20), (W - 48, b1, 5, 28, 20), (52, b0, 5, 27, 19), (W - 53, b0, 5, 27, 19)]:
        f = 'north' if z > 160 else 'south' if z < 26 else 'east' if x < C else 'west'; t = k.tower(x, z, r, 0, h, belts=(9, 18), headh=6, foot=2.2, footh=9, n=4, a0=0, win=8, wh=4, roof=None if r > 5 else rf, crown=False, floors=(7, 13, 19, 25), door=f); k.lanterned(x, z, r + 1, t, rf, light='shroomlight') if r > 5 else None
    for s in (-1, 1): k.tower(C + s * 13, b1 + 1, 6, 0, 38, belts=(10, 20), headh=7, foot=2.2, footh=9, n=4, a0=90, win=8, wh=4, roof=None, crown=False, floors=(7, 13, 19, 25, 31), door='north'); k.lanterned(C + s * 13, b1 + 1, 7, 39, 28, light='shroomlight')
    old = GA.C
    try:
        GA.C = C; gate(k, H2)
        # -------------------------------------------------------------------------------- the ward
        for s in (-1, 1): PD.house(k, 31 if s < 0 else W - 49, 128, 17, 26, s)
        for s in (-1, 1): smithy(k, C + s * 31, 108, s)
        k.masu(C - 11, 134, C + 11, 152, 0, 9, 'w', 141, half=2)
        # -------------------------------------------------------------------------------- the mountain in three steps, fire down it
        lv = ((40, 34, 104, 0, 9), (32, 32, 92, 9, 18), (24, 30, 80, 18, 27))
        for i, (hw, z0, z1, y0, y1) in enumerate(lv): GA.zig(k, C - hw, z0 - (2 - i) * 2, C + hw, z1, y0, y1)
        for (hw, z0, z1, y0, y1) in lv:
            n = y1 - y0; k.flight(C, y0, z1 + n, n, 'north', 4, role='trim', under='wall'); [g.set(C + q, y1 + h, z, AIR) for q in range(-4, 5) for z in (z1, z1 + 1, z1 - 1) for h in (1, 2, 3, 4)]
            for s in (-1, 1):
                for i in range(n + 1):
                    z = z1 + 1 + (n - i) // 3
                    for q in (8, 9, 10): g.set(C + s * q, y0 + i, z, '#fire'); g.set(C + s * q, y0 + i, z1, '#fire') if i == n else None
                    for q in (7, 11): g.set(C + s * q, y0 + i, z, T.b); g.set(C + s * q, y0 + i, z + 1, T.b)
                for z in range(z1 - 6, z1 + 1): [g.set(C + s * q, y1, z, '#fire' if q in (8, 9, 10) else T.b) for q in (7, 8, 9, 10, 11)]
        for x, z, h in ((C - 42, 92, 38), (C + 42, 92, 38), (C - 40, 38, 48), (C + 40, 38, 48)): pylon(k, x, z, h)
        GA.tower(k, C, 53, 27, P)
    finally: GA.C = old
    # ------------------------------------------------------------------------------------ what stands about: vents of fire in the lists, crimson trees, anvils
    for x, z in ((14, 60), (W - 15, 60), (14, 96), (W - 15, 96), (14, 128), (W - 15, 128), (30, 176), (W - 31, 176), (56, 176), (W - 57, 176), (40, 15), (W - 41, 15)): brazier(k, x, z)
    for x, z in ((C - 14, 126), (C + 14, 126), (C - 14, 158), (C + 14, 158)): k.lamp(x, z, 0)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(3, fl(FY.bed, tree=None, soil='crimson_nylium', flowers=('crimson_fungus', 'crimson_roots', 'warped_fungus'), hedge=None, dens=.6)), (2, fl(FY.stores)), (2, fl(FY.wagon, load='raw_iron_block')), (3, fl(FY.butts)), (2, fl(FY.booth))]
    FY.fill(k, C, [(12, 12, 21, 182), (W - 22, 12, W - 13, 182), (12, 170, W - 13, 182), (28, 106, W - 29, 162), (36, 28, W - 37, 104)], KD)
    k.gate = dict(z=183, half=2, y=(1, 7), under=(188, 195), x=C); k.start = (C, 1, D - 1)
    k.gunstand(24, H1, 184, 1); k.gunstand(W - 25, H1, 184, 1); k.gunstand(36, H2, b1 - 1, 1); k.gunstand(W - 37, H2, b1 - 1, 1); k.gunstand(25, H2, 112, 1); k.gunstand(W - 26, H2, 112, 1)
    return k


def gate(k, H):
    """Between the two great towers of the inner wall: a house three floors high, a pediment with a round window of fire, the way under it in three orders."""
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); z0, z1 = 156, 168; t = k.hall(C - 9, z0, C + 9, z1, 0, (11, 7, 7), bay=7, wide=1, plinth=2, pier=False); k.roof(C - 9, z0, C + 9, z1, t + 1, 'z', 1.9, 1)
    for q in range(-3, 4):
        for z in range(z0 - 2, z1 + 4): [g.set(C + q, y, z, AIR) for y in range(1, 10 - abs(q))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, z1 + 1, 'south', 3, 8, 3, orders=2, pointed=True); k.arch(C, 0, z0, 'north', 3, 8, 2, orders=1, pointed=True)
    for a in range(-3, 4):
        for b in range(-3, 4):
            d = math.hypot(a, b)
            if d <= 3.3: g.set(C + a, 16 + b, z1, T.b if d > 2.4 or a == 0 or b == 0 else 'orange_stained_glass'); g.set(C + a, 16 + b, z1 - 1, '#fire' if d <= 2.4 else W_.b)
    for s in (-1, 1): [g.set(C + s * v, y, 165, AIR) for v in (7, 8, 9, 10) for y in (12, 13, 14, 15)]; [g.set(C + s * v, 11, 165, '#floor') for v in (8, 9, 10)]; [g.set(C + s * v, 12, 165, T.st('west' if s > 0 else 'east')) for v in (10,)] if False else None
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
    k.arch(cx, 0, cz + 7, 'south', 0, 3, 5) if cz > 60 else k.arch(cx, 0, cz + 7, 'south', 0, 3, 5); k.chains((cx - s * 5, h - 2, cz), (C + s * 13, 62 + (h - 38) // 2, 53 + (5 if cz > 60 else -5)), 10)


def smithy(k, cx, cz, s):
    """A smithy against the mountain: open to the ward under a steep roof, a hearth as broad as the room, three stacks that smoke."""
    g = k.g; T = Mat('trim'); x0, x1, z0, z1 = cx - 8, cx + 8, cz - 1, cz + 11
    t = k.hall(x0, z0, x1, z1, 0, (9,), bay=6, wide=1, plinth=2, pier=False); k.roof(x0, z0, x1, z1, t + 1, 'x', 1.7, 1); [k.arch(cx + q, 0, z1, 'south', 1, 5, 3, orders=1, pointed=True) for q in (-5, 5)]
    for x in range(cx - 4, cx + 5): [g.set(x, v, z, '#fire' if v in (2, 3) and abs(x - cx) < 4 and z == z0 + 2 else T.b) for v in range(1, 6) for z in (z0 + 2,)]
    for q in (-5, 0, 5):
        k.tower(cx + q, z0, 2, 0, 24 + (q == 0) * 5, belts=(14,), head=1, headh=3, foot=0, win=0, roof=None, crown=False, floors=()); y = 24 + (q == 0) * 5; g.set(cx + q, y, z0, 'hay_block[axis=y]'); g.set(cx + q, y + 1, z0, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'); [g.set(cx + q + a, y + 1, z0 + b, T.st(OPP[outward(a, b)])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for x, st in ((cx - 2, 'anvil[facing=north]'), (cx + 2, 'smithing_table'), (cx, 'grindstone[face=floor,facing=south]'), (cx + 5, 'blast_furnace[facing=south,lit=false]')): g.set(x, 1, z0 + 5, st, {'id': 'minecraft:blast_furnace'} if 'furnace' in st else None)
    k.chest(x0 + 2, 1, z0 + 4, 'east'); k.chest(x1 - 2, 1, z0 + 4, 'west'); g.set(cx, 7, z0 + 7, lantern(k.P['lamp'], True)); g.put(cx, 8, z0 + 7, 'chain[axis=y,waterlogged=false]')


def brazier(k, x, z):
    """A bowl of fire on a foot of stone."""
    g = k.g; T = Mat('trim')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): g.set(x + a, 1, z + b, T.b if a == 0 or b == 0 else T.sb()); g.set(x + a, 3, z + b, T.up(OPP[outward(a, b)]) if a or b else T.b)
    g.set(x, 2, z, T.wl); g.set(x, 4, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


CASTLES = {'dark_ash': cite}
