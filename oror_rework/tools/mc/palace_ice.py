"""palace_ice.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the castle of Hohenzollern, a crown of towers on a lonely height, built of ice. A frozen lake with a road over it between standing crystals; walls of ice with white edges, towers under sea-green points with lights in them; a ward with gardens of crystal and white firs; a terrace on
rock with the chapel to one side and the hall of the knights to the other; a stair that parts and turns back on itself; and on the height the palace of crystal, drum on drum, each with its ring of blades, four towers tied to it by bows of ice, its last needle a hundred and twenty over the lake."""
import math
from granddark import *  # noqa: F401,F403
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_ice as GI
import fillyard as FY
import palace_west as PW
import grand_west as GW  # noqa: F401  (the chapel)

C, W, D = 75, 151, 201
L1 = 12; Y = 24


def crown(P):
    k = Castle('castle', P, 101, work='lintel frieze blind', niche=(None, 'blue_ice'), frieze=('light_blue_glazed_terracotta chiseled_quartz_block', dict(lay='two')), wall=('packed_ice blue_ice', dict(foot=6)), crys=('packed_ice', dict()), deep=('blue_ice', dict(foot=0)), base=('dark_prismarine', dict()),
               rock=('snow_block cobbled_deepslate deepslate deepslate_tiles', dict(wild=True, base=.4, cloud=.9, foot=5, scale=4)), trim=('smooth_quartz diorite', dict()), roof=('prismarine_bricks', dict()), floor=('packed_ice', dict(foot=0)), beam=('blue_ice', dict()), glass=('light_blue_stained_glass', dict()), pave=('snow_block packed_ice', dict(lay='tile')))
    k.stains = ('blue', 'light_blue', 'magenta', 'cyan'); k.hangs = (6, 'cyan_wool', 'white_wool', 'sea_lantern'); k.ball = 'sea_lantern'; k.mid = (C, 100); k.post = 'diorite_wall'
    g = k.g; T, W_, BS = Mat('trim'), Mat('wall'), Mat('base'); H = 14; L = lattice(33); sl = 'sea_lantern'
    k.pave(6, 6, W - 7, 182, 0, '#pave')
    # ------------------------------------------------------------------------------------ the lake, the road over it between crystals
    for x in range(4, W - 4):
        for z in range(182, D):
            d = max(abs(x - C) / 71, (z - 176) / 24); 
            if d > 1.02: continue
            n = float(L[x & 63, 3, z & 63]); g.set(x, 0, z, 'snow_block' if d > .97 else 'blue_ice' if float(L[(x // 3) & 63, 9, (z // 3) & 63]) < .3 else 'packed_ice'); k.floors[(x, z)] = 0; g.set(x, 1, z, 'snow[layers=%d]' % (1 + int(n * 3))) if n < .22 and abs(x - C) > 5 else None
    for z in range(180, D):
        for q in range(-4, 5): g.set(C + q, 0, z, '#pave' if abs(q) < 4 else T.b); g.set(C + q, 1, z, AIR); k.floors[(C + q, z)] = 0
    for z in (188, 195): [GI.blade(k, C + s * 7, z, 0, 1.8, 11 + (z % 2) * 4, (s * .14, .04)) for s in (-1, 1)]
    for x, z, r, h in ((18, 190, 2.4, 13), (30, 194, 1.6, 8), (44, 189, 2.0, 11), (57, 194, 1.5, 8), (W - 19, 191, 2.4, 14), (W - 33, 194, 1.6, 8), (W - 46, 189, 2.0, 12), (W - 58, 194, 1.5, 7)): GI.blade(k, x, z, 0, r, h, ((x - C) / 700, .06)); GI.blade(k, x + 3, z + 1, 0, r * .6, h // 2, (.12, .02))
    # ------------------------------------------------------------------------------------ the walls of ice
    k.curtain(8, 180, W - 9, 180, 0, H, 'south', bay=9, stairs=((16, 1), (118, -1))); k.curtain(8, 8, 8, 180, 0, H, 'west', bay=9); k.curtain(W - 9, 180, W - 9, 8, 0, H, 'east', bay=9); k.curtain(W - 9, 8, 8, 8, 0, H, 'north', bay=9)
    for x, z, r, h, rf in [(10, 179, 6, 34, 28), (W - 11, 179, 6, 38, 30), (10, 10, 6, 30, 26), (W - 11, 10, 6, 32, 26)] + [(a, b, 5, 24, 19) for a in (9, W - 10) for b in (48, 92, 136)] + [(38, 180, 4, 21, 17), (W - 39, 180, 4, 21, 17), (52, 9, 4, 22, 17), (W - 53, 9, 4, 22, 17)]:
        f = 'north' if z > 170 else 'south' if z < 12 else 'east' if x < C else 'west'; t = k.tower(x, z, r, 0, h, belts=(10, 20), headh=6 if r > 4 else 5, foot=2, footh=8, n=4, a0=0, win=7, wh=3, roof=None if r > 5 else rf, crown=False, floors=(7, 14, 20, 26), door=f, glass='light_blue_stained_glass'); k.lanterned(x, z, r + 1, t, rf, light=sl, needles=6) if r > 5 else None
    gate(k, H)
    # ------------------------------------------------------------------------------------ the ward: houses with steep roofs, gardens of crystal, firs, lights under the ice
    for s in (-1, 1): lodge(k, 17 if s < 0 else W - 35, 142, s)
    for s in (-1, 1):
        for i, (a, b, r) in enumerate(((23, 136, 5), (24, 153, 4), (24, 168, 5), (40, 134, 4))): garden(k, C + s * a, b, r, i)
    k.masu(C - 11, 144, C + 11, 162, 0, 8, 'e', 151, half=2)
    # ------------------------------------------------------------------------------------ the terrace on rock, the chapel, the hall of the knights
    k.crag(lambda x, z: min(60 - abs(x - C), z - 14, 118 - z), L1, reach=6, x0=10, x1=W - 11, z0=8, z1=128, seed=7, rough=1.5)
    for x in range(C - 14, C + 15): [g.set(x, y, z, '#pave' if y == L1 else BS.b) for z in (117, 118) for y in range(0, L1 + 1)]
    k.flight(C, 0, 118 + L1, L1, 'north', 5, role='trim', under='base'); [g.set(C + q, L1 + v, z, AIR) for q in range(-5, 6) for z in range(112, 119) for v in range(1, 7)]
    for x in range(16, W - 16): (g.set(x, L1 + 1, 118, T.b if x % 5 == 0 else 'diorite_wall'), g.set(x, L1 + 2, 118, T.sb()) if x % 5 == 0 else None) if abs(x - C) > 6 and g.get(x, L1, 118) else None
    for s in (-1, 1): GI.blade(k, C + s * 9, 117, L1, 2.6, 26, (-s * .05, 0), core=True); GI.blade(k, C + s * 13, 116, L1, 1.8, 15, (s * .1, .03))
    chapel(k, 30, 88); knights(k, W - 44, 72, P)
    # ------------------------------------------------------------------------------------ the height, the stair that parts
    cz = 46; dz = cz + 4 - 38; k.crag(lambda x, z: 24.5 - math.hypot(x - C, (z - cz - 4) * 1.04), Y, reach=8, top='#pave', seed=8, x0=C - 38, x1=C + 38, z0=10, z1=94, rough=1.6)
    for i in range(80):
        a = i * math.pi / 40; x, z = C + math.cos(a) * 24, cz + 4 + math.sin(a) * 23
        if math.sin(a) > .9: continue
        g.set(x, Y + 1, z, T.b if i % 3 == 0 else 'diorite_wall'); g.set(x, Y + 2, z, T.sb()) if i % 3 == 0 else None
    parted(k, dz, L1)
    old = GI.C
    try: GI.C = C; GI.palace(k, C, cz, Y, P)
    finally: GI.C = old
    # ------------------------------------------------------------------------------------ what stands about
    for x, z, y in ((C - 14, 108, L1), (C + 14, 108, L1), (C - 13, 138, 0), (C + 13, 138, 0), (C - 14, 168, 0), (C + 14, 168, 0)): k.lamp(x, z, y)
    for x, z in ((24, 40), (W - 25, 40), (24, 60), (W - 25, 56), (40, 24), (W - 41, 24)): fir(k, x, z, L1)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(3, lambda k, x, z, y, r: garden(k, x, z, 3, (x + z) % 2, y)), (2, fl(FY.stores)), (2, fl(FY.wagon, load='blue_ice')), (3, fl(FY.butts)), (2, fl(FY.booth)), (2, fl(FY.well))]
    FY.fill(k, C, [(14, 122, W - 15, 174), (17, 18, W - 18, 114)], KD)
    k.gate = dict(z=180, half=3, y=(1, 8), under=(183, 195), x=C); k.start = (C, 1, D - 1)
    k.gunstand(25, H, 179, 1); k.gunstand(W - 26, H, 179, 1); k.gunstand(30, H, 10, 1); k.gunstand(W - 31, H, 10, 1)
    return k


def gate(k, H):
    """Two blades that lean to each other over the way, behind them a house of ice between towers."""
    g = k.g; T, W_ = Mat('trim'), Mat('wall'); t = k.hall(C - 10, 170, C + 10, 181, 0, (11, 7, 6), bay=7, wide=2, plinth=2, pier=False, glass='light_blue_stained_glass'); k.roof(C - 10, 170, C + 10, 181, t + 1, 'z', 2.0, 1)
    for s in (-1, 1):
        a = k.tower(C + s * 14, 180, 6, 0, 36, shape='oct', belts=(11, 23), headh=7, roof=None, crown=False, n=4, a0=0, foot=2.2, floors=(11, 18, 24, 30), door='north', win=8, wh=4, glass='light_blue_stained_glass'); k.lanterned(C + s * 14, 180, 7, a, 30, light='sea_lantern', needles=8)
        GI.blade(k, C + s * 7, 184, 0, 2.6, 30, (-s * .17, 0), core=True); GI.blade(k, C + s * 21, 186, 0, 2.6, 20, (s * .1, .06)); GI.blade(k, C + s * 25, 186, 0, 1.8, 12, (s * .16, .08))
    for q in range(-3, 4):
        for z in range(168, 188): [g.set(C + q, y, z, AIR) for y in range(1, 11 - abs(q))]; g.set(C + q, 0, z, '#pave')
    k.arch(C, 0, 182, 'south', 3, 9, 3, orders=2, pointed=True); k.arch(C, 0, 170, 'north', 3, 9, 2, orders=1, pointed=True)
    for s in (-1, 1): [g.set(C + s * v, y, 178, AIR) for v in (7, 8, 9, 10) for y in (12, 13, 14)]; k.chest(C + s * 7, 12, 173, 'south'); k.bed(C + s * 4, 12, 173, 'south')
    for z in (173, 178): g.set(C, 9, z, 'sea_lantern')


def garden(k, x0, z0, r, i, y=0):
    """A bed within a kerb of snow: small crystals that lean outward, or a white fir; lanterns under the ice."""
    g = k.g; T = Mat('trim')
    for x in range(x0 - r - 1, x0 + r + 2):
        for z in range(z0 - r - 1, z0 + r + 2):
            d = math.hypot(x - x0, z - z0)
            if d <= r + .4: g.set(x, y, z, 'sea_lantern' if (x + z) % 5 == 0 and r - 1.6 < d < r - .4 else 'snow_block'); g.set(x, y + 1, z, T.sb('bottom') if d > r - .6 else 'snow[layers=%d]' % (1 + (x * 3 + z) % 3))
    if i % 2 == 0: [GI.blade(k, x0 + round(math.cos(q * 1.26 + i) * (r - 2.0)), z0 + round(math.sin(q * 1.26 + i) * (r - 2.0)), y + 1, 1.0, 5 + (q * 3 + i) % 5, (math.cos(q * 1.26 + i) * .15, math.sin(q * 1.26 + i) * .15)) for q in range(5)]; GI.blade(k, x0, z0, y + 1, 1.2, 9 + r, (0, 0))
    else: fir(k, x0, z0, y)


def fir(k, x0, z0, y0):
    g = k.g
    for y in range(1, 11):
        w = 0 if y < 3 else max(0, (3.2 if y % 2 else 2.2) - (y - 3) * .3)
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if 0 < math.hypot(dx, dz) <= w: g.set(x0 + dx, y0 + y, z0 + dz, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]'); g.set(x0 + dx, y0 + y + 1, z0 + dz, 'snow[layers=1]') if math.hypot(dx, dz) > w - 1 else None
        g.set(x0, y0 + y, z0, 'spruce_log[axis=y]' if y < 10 else 'spruce_leaves[distance=1,persistent=true,waterlogged=false]')
    g.set(x0, y0 + 11, z0, 'sea_lantern')


def lodge(k, x0, z0, s):
    """A long house of the ward: white ribs, walls of ice, a high sea-green roof with needles along its ridge."""
    g = k.g; x1, z1 = x0 + 17, z0 + 26; t = k.hall(x0, z0, x1, z1, 0, (7, 6), bay=6, wide=1, plinth=2, glass='light_blue_stained_glass'); k.roof(x0, z0, x1, z1, t + 1, 'z', 2.1, 1, dormers=2); X, f = (x1, 'east') if s < 0 else (x0, 'west')
    [k.arch(X, 0, z0 + v, f, 1, 5, 3, orders=1, pointed=True) for v in (8, 19)]
    for v in range(1, 9): g.set(x0 + 9, v, z0 + 2, S('ladder', facing='south', waterlogged='false')) if v < 8 else g.set(x0 + 9, v, z0 + 2, AIR)
    k.table(x0 + 8, z0 + 8, x0 + 9, z0 + 16, 1); k.chest(x0 + 3, 1, z0 + 3, 'south'); k.chest(x1 - 3, 1, z1 - 3, 'north'); k.shelves(x0 + 3, z1 - 2, x0 + 7, z1 - 2, 1, 3); [g.set((x0 + x1) // 2, 6, z, 'sea_lantern') for z in (z0 + 7, z0 + 19)]
    for z in range(z0 + 5, z1 - 3, 5): k.bed(x0 + 3, 8, z, 'east'); k.bed(x1 - 3, 8, z, 'west')
    k.chest(x0 + 4, 8, z1 - 3, 'north'); k.chest(x1 - 4, 8, z1 - 3, 'north'); [g.set((x0 + x1) // 2, 12, z, 'sea_lantern') for z in (z0 + 7, z0 + 19)]


def chapel(k, cx, cz):
    """The chapel on the terrace: a nave with tall coloured lights between buttresses, two slender towers before it."""
    k.chapel(cx, cz + 6, L1)
    for s in (-1, 1): t = k.tower(cx + s * 7, cz + 15, 3, L1, L1 + 32, shape='oct', belts=(9, 20), headh=5, foot=1.4, footh=6, n=4, a0=0, win=7, roof=20, floors=(), glass='light_blue_stained_glass')


def knights(k, x0, z0, P):
    """The hall of the knights: two floors, a row of tall lights, gables, a round tower with its stair at the corner."""
    g = k.g; x1, z1 = x0 + 20, z0 + 34; t = k.hall(x0, z0, x1, z1, L1, (9, 8), bay=7, wide=2, plinth=2, glass='light_blue_stained_glass'); k.roof(x0, z0, x1, z1, t + 1, 'z', 2.0, 1, dormers=2)
    for z in (z0 + 9, z0 + 25): k.stonegable(x0, t + 1, z, 'west', 2, 6, glass='light_blue_stained_glass')
    k.arch(x0, L1, z0 + 17, 'west', 1, 5, 3, orders=2, pointed=True); k.arch(x0 + 10, L1, z1, 'south', 1, 5, 3, orders=1, pointed=True)
    u = k.tower(x0, z1, 4, L1, L1 + 34, belts=(9, 20), headh=6, roof=22, n=4, foot=1.6, footh=6, floors=(), win=7, glass='light_blue_stained_glass'); k.tower(x1, z1, 3, L1, L1 + 26, belts=(9,), headh=5, roof=17, n=4, foot=1.4, footh=6, floors=(), win=7, glass='light_blue_stained_glass')
    PW.stairs(k, x1 - 4, z0 + 3, L1, (9,), 'south'); k.table(x0 + 8, z0 + 10, x0 + 9, z0 + 24, L1 + 1); [g.set(x0 + 9, L1 + 8, z, 'sea_lantern') for z in (z0 + 8, z0 + 18, z0 + 28)]; [g.set(x0 + 9, L1 + 16, z, 'sea_lantern') for z in (z0 + 8, z0 + 18, z0 + 28)]
    a = L1 + 9; k.shelves(x0 + 3, z0 + 3, x0 + 8, z0 + 3, a + 1, 4); [k.bed(x0 + 4, a + 1, z, 'east') for z in (z0 + 12, z0 + 18)]; k.chest(x0 + 3, a + 1, z0 + 22, 'east'); k.chest(x1 - 3, a + 1, z1 - 4, 'west'); k.chest(x1 - 3, L1 + 1, z1 - 4, 'west'); g.set(x0 + 5, a + 1, z0 + 6, 'enchanting_table', {'id': 'minecraft:enchanting_table'})


def parted(k, d, y):
    """One flight to a landing, from it two that turn back to either side (as before the lesser palace, grand_ice)."""
    g = k.g; T, BS = Mat('trim'), Mat('base')
    k.flight(C, y, 73 + d, 6, 'north', 4, role='trim', under='base')
    for x in range(C - 14, C + 15):
        for z in range(62 + d, 68 + d): g.set(x, y + 6, z, '#pave' if min(z - 62 - d, 67 + d - z, x - C + 14, C + 14 - x) > 0 else T.b); [g.set(x, h, z, BS.b) for h in range(y + 1, y + 6)]; [g.set(x, h, z, AIR) for h in range(y + 7, y + 14)]; k.floors[(x, z)] = y + 6
    for s in (-1, 1):
        for i in range(6):
            for q in range(-2, 3):
                x, z = C + s * (10 + q), 61 + d - i; g.set(x, y + 7 + i, z, T.st('north') if abs(q) < 2 else T.b); [g.set(x, h, z, BS.b) for h in range(y + 1, y + 7 + i)]; [g.set(x, h, z, AIR) for h in range(y + 8 + i, y + 15 + i)]; g.set(x, y + 8 + i, z, T.b if i % 2 else T.sb()) if abs(q) == 2 else None
    for x in range(C - 14, C + 15): g.set(x, y + 7, 67 + d, T.b if x % 3 == 0 else 'diorite_wall') if abs(x - C) > 4 else None
    for x in range(C - 13, C + 14):
        for z in range(52 + d, 57 + d): g.set(x, y + 12, z, '#pave'); [g.put(x, h, z, BS.b) for h in range(y + 1, y + 12)] if z < 56 + d else None; [g.set(x, h, z, AIR) for h in range(y + 13, y + 19)]
    for x in range(C - 7, C + 8): [g.set(x, h, 56 + d, T.b if h == y + 12 else BS.b) for h in range(y + 7, y + 13)]; g.set(x, y + 13, 56 + d, T.b if x % 3 == 0 else 'diorite_wall')
    for s in (-1, 1): GI.blade(k, C + s * 17, 66 + d, y, 2.2, 20, (s * .08, .04)); GI.blade(k, C + s * 20, 63 + d, y, 1.6, 13, (s * .14, .02))


CASTLES = {'dark_ice': crown}
