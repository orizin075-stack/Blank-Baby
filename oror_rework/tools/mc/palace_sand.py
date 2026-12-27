"""palace_sand.py (r114, the user: "城全部していいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the fort of Agra with what its builders put a mile down the river set within it. A moat; walls sixteen high with round bastions, a kiosk on each; the Delhi gate between towers banded with tiles; a court with the open hall of public audience to one side and the
bazaar to the other; a garden in four parts, its channels meeting at a pavilion in the water, the pearl mosque and the palace of courts on either hand; then two terraces, and on them the great dome between four minarets, a hundred over the garden. Sandstone, white, blue tiles, domes of sea green, gold at the points: nothing else."""
import math, random
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_sand as GS
import fillyard as FY
import citywall as CW
import grandshift as SH
import quarter as QT

C = 104
F, L1, L2 = 2, 8, 14


def baghdad(P):
    """(the user: "サイズが統一されすぎてるかな もっと多様でいいよ") The round city of al-Mansur, as it stood by the Tigris: a moat, a wall in a circle with four gates that look to the four roads, a ring of streets and houses, a second wall with an arcade, and in the very middle, seen from every gate, the palace of the green dome - here with the four
    towers and the portals the masters of Agra gave theirs. A garden with its water lies before it, the pearl mosque and the palace of courts to its sides."""
    k = Castle('castle', P, 41, work='lintel frieze blind', niche=(None, '#tile'), frieze=('cyan_glazed_terracotta prismarine_bricks', dict(lay='two')), wall=('smooth_sandstone cut_sandstone', dict(course=6)), base=('cut_sandstone sandstone', dict()), trim=('smooth_quartz', dict()),
               roof=('prismarine_bricks', dict()), rib=('oxidized_cut_copper', dict()), tile=('light_blue_glazed_terracotta prismarine_bricks', dict()), lapis=('lapis_block', dict()), floor=('smooth_quartz', dict(foot=0)), beam=('stripped_jungle_log[axis=x]', dict()), glass=('orange_stained_glass_pane', dict()),
               pave=('smooth_sandstone cut_sandstone', dict(lay='tile')))
    k.stains = ('blue', 'orange', 'yellow', 'cyan'); k.hangs = (6, 'red_wool', 'yellow_wool', 'gold_block'); CZ, RO, RI = 98, 89, 62; k.mid = (C, CZ)
    g = k.g; W_, T, BS = Mat('wall'), Mat('trim'), Mat('base'); H = 15; ZF = CZ + RO; R = random.Random(4)
    D = CW.field(CW.oval(C, CZ, RO, RO), C - RO - 13, CZ - RO - 13, C + RO + 13, CZ + RO + 13)
    for (x, z), (d, u) in D.items():
        if d >= 0: g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base'); g.set(x, F, z, '#pave'); k.floors[(x, z)] = F
    CW.moat(k, D, 2.6, 10.6, 'water[level=0]', '#base', lambda x, z: T.b if (x + z) % 5 == 0 else 'sandstone_wall', skip=lambda x, z: abs(x - C) < 7 and z > CZ)
    for z in range(ZF - 1, ZF + 15):
        y = F if z < ZF + 5 else max(0, F - (z - ZF - 4))
        for q in range(-6, 7):
            [g.set(C + q, v, z, '#base') for v in range(0, y)]; g.set(C + q, y, z, '#pave'); k.floors[(C + q, z)] = 0
            if z in (ZF + 5, ZF + 6) and abs(q) < 6: g.set(C + q, y + 1, z, T.st('north'))
            if abs(q) == 6 and z > ZF + 1: g.set(C + q, y + 1, z, T.b); g.set(C + q, y + 2, z, T.b if z % 5 == 0 else T.sb()); g.set(C + q, y + 3, z, lantern()) if z % 5 == 0 else None
    # ------------------------------------------------------------------------------------ the outer wall: eight and twenty towers in the count of the chronicle; here each fourth is a great one
    CW.ring(k, D, F, H, 5, bay=8)
    n = 22
    for i in range(n):
        t = (i + .5) / n * 2 * math.pi; u, v = math.cos(t), math.sin(t); x, z = round(C + u * (RO - 1)), round(CZ + v * (RO - 1))
        if min(abs(x - C), abs(z - CZ)) < 14 or math.hypot(x - C + (19 if x < C else -19), z - 183) < 15: continue        # (r115: nor in the flank of the gate's own two)
        big = i % 4 == 1; r = 6 if big else (4, 5, 4)[i % 3]; h = F + H + ((13, 9, 17)[i % 3] if big else (2, 5, 3)[i % 3]); f = 'south' if v < -.7 else 'north' if v > .7 else 'east' if u < 0 else 'west'
        t_ = k.tower(x, z, r, F, h, belts=(9,), headh=5, foot=2, footh=7, n=4, a0=0, win=7, crown=True, floors=(9, 16, 23) if big else (9, 16), door=f); band(k, x, z, r, F + 12); (k.cupola(x, z, r - 2, t_ - 1, 5) if big else k.chattri(x, z, t_ - 1, 2, 4) if i % 2 else None)
    with SH.at(k, 0, 0, ZF - 185): gate(k, F + H)
    for t in (1, 2, 3):                                                 # the three other gates: of Kufa, of Syria, of Khurasan; shut, their portals to the roads
        with SH.at(k, C, 0, CZ, t): lesser(k, RO, H)
    CW.climb(k, C - 22, ZF - 9, F, H, 'west')
    # ------------------------------------------------------------------------------------ the inner wall with its arcade, open at the four roads
    for (x, z), (d, _u) in D.items():
        e = RO - d; road = min(abs(x - C), abs(z - CZ)) < 5
        if not RI <= e < RI + 3.2: continue
        an = math.degrees(math.atan2(z - CZ, x - C)) % 7.5 - 3.75; m = abs(an) / 57.3 * e; c = GS.ogive(m, 2.6, 7) if m <= 2.6 else 0
        for v in range(1, 12): g.set(x, F + v, z, AIR if road and v < 9 or e < RI + 1.1 and v <= c else '#lapis' if v == 10 and e < RI + 1.2 else T.b if v == 11 or v == 1 else '#tile' if v > c and m < 2.6 and e < RI + 1.1 and v < 10 else W_.b)
        if e >= RI + 2.2 or e < RI + 1: g.set(x, F + 12, z, T.b if int(_u) % 3 else T.sb())
    # ------------------------------------------------------------------------------------ the middle: a terrace, the dome between its towers
    k.podium(C - 41, CZ - 46, C + 41, CZ + 4, F, L1, lean=9, rib=8, top='#pave'); k.podium(C - 37, CZ - 44, C + 37, CZ, L1, L2, role='trim', lean=9, rib=0, top='#floor'); blind(k, C - 41, CZ + 4, C + 41, F, L1); blind(k, C - 37, CZ, C + 37, L1, L2, '#lapis')
    for y0, y1, z, w in ((F, L1, CZ + 4, 7), (L1, L2, CZ, 6)):
        n = y1 - y0
        for i in range(n):
            for q in range(-w - 1, w + 2):
                zz = z + n - i; v = y0 + i + 1
                if abs(q) <= w: g.set(C + q, v, zz, T.st('north')); [g.set(C + q, h, zz, T.b) for h in range(y0, v)]; [g.set(C + q, h, zz, AIR) for h in range(v + 1, v + 6)]
                else: [g.set(C + q, h, zz, T.b) for h in range(y0, v + 1)]; g.set(C + q, v + 1, zz, T.sb() if i % 2 else T.b)
        for zz in (z, z - 1): [g.set(C + q, y1 + h, zz, AIR) for q in range(-w, w + 1) for h in range(1, 5)]
    for x in range(C - 41, C + 42): g.set(x, L1 + 1, CZ + 4, T.b if x % 5 == 0 else 'sandstone_wall') if abs(x - C) > 7 else None
    for x in range(C - 37, C + 38): g.set(x, L2 + 1, CZ, T.b if x % 5 == 0 else T.sb()) if abs(x - C) > 6 else None
    dome(k, C, CZ - 23, L2, P)
    for s in (-1, 1): GS.minaret(k, C + s * 34, CZ - 4, 3.6, L2, L2 + 56); GS.minaret(k, C + s * 34, CZ - 40, 3.6, L2, L2 + 64)
    garden(k, C - 26, CZ + 11, C + 26, CZ + 47)
    # ------------------------------------------------------------------------------------ the ring of streets: a mosque, a palace of courts, the hall of audience; then houses of every size
    with SH.at(k, -76 + C - 25, 0, CZ - 98): mosque(k, 16, 82, 32, 114, F)
    with SH.at(k, 0, 0, CZ - 97): mahal(k, C + 66, 80, C + 82, 114, F, P)
    k.gate = dict(z=ZF - 3, half=2, y=(F + 1, F + 7), under=(ZF + 3, ZF + 11), x=C); k.start = (C, 1, ZF + 14)
    for x, z in ((C - 8, CZ + 54), (C + 8, CZ + 54), (C - 8, CZ + 70), (C + 8, CZ + 70)): k.lamp(x, z, F)
    QT.pack(k, [(C - RO, CZ - RO, C + RO, ZF - 8)], keep=[(C - 5, CZ + 46, C + 5, ZF), (C - RO, CZ - 3, C - RI + 4, CZ + 3), (C + RI - 4, CZ - 3, C + RO, CZ + 3)], seed=6, most=46, high=26)
    fl = lambda f, **o: (lambda k, x, z, y, r: f(k, x, z, y, r, **o))
    KD = [(2, fl(FY.stores)), (1, fl(FY.crate)), (2, fl(FY.booth)), (2, fl(FY.wagon)), (2, fl(FY.basin)), (2, fl(FY.bed, tree='palm', h=8, soil='sand', flowers=('orange_tulip', 'dead_bush', 'red_tulip'), hedge=None)), (1, fl(FY.crate))]
    FY.fill(k, C, [(C - RO, CZ - RO, C + RO, ZF - 8)], KD, gap=1, pairs=False, ground=QT.GROUND)
    k.gunstand(C - 32, F + H, round(CZ + math.sqrt(RO * RO - 32 * 32)) - 3); k.gunstand(C + 36, F + H, round(CZ + math.sqrt(RO * RO - 36 * 36)) - 3)
    return k


def lesser(k, r, h):
    """A gate that is shut: its portal without, two round towers, a kiosk over it; within, a hall for the watch. (Drawn as the south one of a city about 0, 0.)"""
    g = k.g; g.box(-9, F + 1, r - 9, 9, F + 24, r, '#wall')
    for x in range(-6, 7):
        for z in range(r - 7, r - 3): [g.set(x, y, z, AIR) for y in range(F + 1, F + 10)]; g.set(x, F, z, '#floor')
    GS.iwan(k, 0, r + 1, F, 9, 23, 'south', 3, door=None); GS.iwan(k, 0, r - 10, F, 8, 19, 'north', 2, door=(1, 5), small=True)
    for q in range(-1, 2): [g.set(q, F + v, z, AIR) for v in range(1, 6) for z in range(r - 11, r - 6)]
    for s in (-1, 1): t = k.tower(s * 12, r - 1, 5, F, F + 26 + s * 3, belts=(9, 18), headh=5, foot=2, footh=7, n=4, a0=0, win=8, crown=True, floors=(9, 16), door='north'); k.cupola(s * 12, r - 1, 4, t - 1, 5); k.chest(s * 5, F + 1, r - 7, 'south')
    k.cupola(0, r - 4, 4, F + 24, 5); g.set(0, F + 8, r - 5, lantern('lantern', True)); g.put(0, F + 9, r - 5, 'chain[axis=y,waterlogged=false]')


def band(k, cx, cz, r, y):
    """Three courses of tiles round a tower."""
    g = k.g
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            if r - .68 < math.hypot(dx, dz) <= r + .32:
                for v, s in ((0, '#lapis'), (1, '#tile' if (dx + dz) % 2 else 'gold_block'), (2, '#lapis')):
                    if not g.empty(cx + dx, y + v, cz + dz): g.set(cx + dx, y + v, cz + dz, s)


def star(k, x0, z0, x1, z1, y):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u, v = (x - C) % 8, (z - 4) % 8
            if k.g.get(x, y, z) != '#pave': continue
            if (u + v) % 8 == 0 or (u - v) % 8 == 0: k.g.set(x, y, z, 'white_terracotta')
            elif u == 0 and v == 4 or u == 4 and v == 0: k.g.set(x, y, z, 'light_blue_terracotta')


def gate(k, top):
    """The Delhi gate: a great portal of tiles, on either side a tower of eight sides in bands, kiosks over all."""
    g = k.g; g.box(C - 16, F + 1, 172, C + 16, F + 30, 184, '#wall')
    for x in range(C - 13, C + 14):
        for z in range(174, 180): [g.set(x, y, z, AIR) for y in range(F + 1, F + 27)]
    GS.iwan(k, C, 185, F, 14, 32, 'south', 5, door=(2, 8)); GS.iwan(k, C, 171, F, 13, 27, 'north', 3, door=(2, 8), small=True)
    for q in range(-2, 3):
        for z in range(170, 187): [g.set(C + q, y, z, AIR) for y in range(F + 1, F + 8)]; g.set(C + q, F, z, '#pave')
    for x in range(C - 13, C + 14): [g.set(x, F + 14, z, '#floor') for z in range(174, 180)]
    for s in (-1, 1):
        t = k.tower(C + s * 19, 183, 6, F, F + 38, shape='oct', belts=(9, 18, 27), headh=5, foot=2, footh=7, n=4, a0=0, win=8, crown=True, floors=(9, 16, 23, 30), door='north'); [band(k, C + s * 19, 183, 6, F + v) for v in (12, 21)]; k.cupola(C + s * 19, 183, 5, t - 1, 6)
        for a in (4, 11): k.chattri(C + s * a, 178, F + 30, 2, 4)
        [g.set(C + s * v, F + y, z, AIR) for v in (13, 14, 15, 16) for z in (176, 177) for y in (15, 16, 17)]; k.chest(C + s * 11, F + 15, 175, 'south'); k.bed(C + s * 9, F + 15, 175, 'south')
        [g.set(C + s * v, F + y, z, AIR) for v in (16, 17) for z in (177, 178, 179) for y in (15, 16, 17)]


def star2(k, x0, z0, x1, z1, y):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): u, v = (x - x0) % 8, (z - z0) % 8; k.g.set(x, y, z, 'white_terracotta' if (u + v) % 8 == 0 or (u - v) % 8 == 0 else 'light_blue_terracotta' if u == 0 and v == 4 or u == 4 and v == 0 else '#pave')


def colonnade(k, x0, z0, x1, z1, y, h, bay, f, back=True, roofed=True):
    """An open hall on rows of columns, between every two a pointed arch cut in leaves; a flat roof with a deep edge, kiosks at its corners."""
    g = k.g; T = Mat('trim'); nx, nz = max(1, round((x1 - x0) / bay)), max(1, round((z1 - z0) / bay)); X = [round(x0 + (x1 - x0) * i / nx) for i in range(nx + 1)]; Z = [round(z0 + (z1 - z0) * i / nz) for i in range(nz + 1)]
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2): g.set(x, y, z, T.b if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1) else '#floor'); g.set(x, y + h + 1, z, T.b); [g.set(x, y + v, z, AIR) for v in range(1, h + 1)]
    def arches(at, P):
        for i in range(len(P) - 1):
            m, w = (P[i] + P[i + 1]) / 2, (P[i + 1] - P[i]) / 2 - .6
            for u in range(P[i], P[i + 1] + 1):
                c = GS.ogive(u - m, w, h - 1) if abs(u - m) <= w else 0; c -= (int(abs(u - m)) % 2) * .8 if c < h - 1.6 else 0
                for v in range(1, h + 1):
                    if v > c: a, b = at(u); g.set(a, y + v, b, '#wall' if u in P and 1 < v < h - 3 else T.b)
    for z in Z: arches(lambda u, z=z: (u, z), X)
    for x in X: arches(lambda u, x=x: (x, u), Z)
    if back:
        bx = x0 if f == 'east' else x1
        for z in range(z0, z1 + 1): [g.set(bx, y + v, z, '#wall' if v not in (1, h - 1) else '#lapis' if v > 1 else T.b) for v in range(1, h + 1)]
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 2, z1 + 3):
            e = min(x - x0 + 2, x1 + 2 - x, z - z0 + 2, z1 + 2 - z)
            if e == 0: g.put(x, y + h, z, T.sb('top'))
            if e == 1: g.set(x, y + h + 2, z, '#wall' if (x + z) % 3 else T.b); g.set(x, y + h + 3, z, T.sb()) if (x + z) % 3 != 1 else None
    for x in (x0 + 2, x1 - 2):
        for z in (z0 + 2, z1 - 2): k.chattri(x, z, y + h + 1, 2, 3)
    m, n = (x0 + x1) // 2, (z0 + z1) // 2                                # the roof: a floor of stars, a raised light over the middle aisle under three small domes
    if roofed:
        star2(k, x0, z0, x1, z1, y + h + 1)
        for x in range(m - 3, m + 4):
            for z in range(z0 + 7, z1 - 6): e = abs(x - m) == 3 or z in (z0 + 7, z1 - 7); g.set(x, y + h + 5, z, T.b); [g.set(x, y + h + 1 + v, z, ('#wall' if (z - z0) % 4 in (0, 1) or z in (z0 + 7, z1 - 7) and abs(x - m) != 0 else 'orange_stained_glass_pane') if e else AIR) for v in (1, 2, 3)]
        for z in range(z0 + 7, z1 - 6): [g.put(m + s * 4, y + h + 5, z, T.up('west' if s > 0 else 'east')) for s in (-1, 1)]
        for z in (n - 9, n, n + 9): k.cupola(m, z, 3, y + h + 5, 2)
    for i in range(nx):
        for j in range(nz): a, b = (X[i] + X[i + 1]) // 2, (Z[j] + Z[j + 1]) // 2; g.set(a, y + h, b, lantern('lantern', True)) if (i + j) % 2 == 0 else None


def audience(k, P):
    """In the hall of public audience: a balcony of white stone at the back, from which one is heard."""
    g = k.g; T = Mat('trim')
    for x in range(18, 24):
        for z in range(149, 156): [g.set(x, F + v, z, T.b if v == 3 or x == 23 or z in (149, 155) else '#lapis') for v in range(1, 4)]
    for i in range(3): [g.set(24 + 2 - i, F + 1 + i, z, T.st('west')) or [g.set(24 + 2 - i, F + v, z, T.b) for v in range(1, i + 1)] for z in (151, 152, 153)]
    k.chest(19, F + 4, 150, 'east'); k.chest(19, F + 4, 154, 'east'); g.set(19, F + 4, 152, 'waxed_cut_copper_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]')
    for z in (139, 145, 158, 164): k.chest(18, F + 1, z, 'east')


def arcade(k, xa, xb, z, y, h):
    """A garden wall of pointed arches with tiles over them."""
    g = k.g; T = Mat('trim'); a, b = min(xa, xb), max(xa, xb)
    for x in range(a, b + 1):
        u = (x - a) % 7 - 3; c = GS.ogive(u, 2.4, h - 3) if abs(u) <= 2 else 0
        for v in range(1, h + 1):
            for o in (0, 1): g.set(x, y + v, z + o, T.b if v == h or abs(u) == 3 and v == 1 else '#lapis' if v == h - 1 else AIR if v <= c else '#tile' if v > c and abs(u) < 3 else '#wall')
        for v in (1, 2): g.set(x, y + v, z, 'sandstone_wall' if v == 1 and abs(u) < 3 else g.get(x, y + v, z)) if (x - a) // 7 % 3 != 1 else None
        g.set(x, y + h + 1, z, T.b if x % 3 else T.sb())


def portalet(k, cx, z, y):
    GS.iwan(k, cx, z + 3, y, 9, 17, 'south', 2, door=(2, 7)); GS.iwan(k, cx, z - 3, y, 9, 17, 'north', 1, door=None) if False else None; g = k.g
    for q in range(-9, 10):
        for zz in range(z - 3, z + 1): [g.set(cx + q, y + v, zz, '#wall' if abs(q) > 2 or v > 7 else AIR) for v in range(1, 18)]
        g.set(cx + q, y + 18, z - 1, Mat('trim').b if q % 2 else Mat('trim').sb())
    for q in range(-2, 3): [g.set(cx + q, y + v, zz, AIR) for zz in range(z - 4, z + 4) for v in range(1, 7)]
    GS.niche(k, cx - 6, y + 1, z - 3, 2, 8, 'north'); GS.niche(k, cx + 6, y + 1, z - 3, 2, 8, 'north'); [k.chattri(cx + s * 6, z, y + 18, 2, 4) for s in (-1, 1)]; k.cupola(cx, z, 3, y + 18, 4)


def garden(k, x0, z0, x1, z1):
    """Four quarters, a channel between each and the next, where they meet a pavilion on a white stone in the water; in the quarters stars of flowers, cypress along the water, palms and orange trees."""
    g = k.g; T = Mat('trim'); cz = (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            a, b = abs(x - C), abs(z - cz); e = min(a, b)
            if a <= 9 and b <= 9 and max(a, b) >= 0: s = 'water[level=0]' if max(a, b) < 9 else T.b
            elif e <= 1: s = 'water[level=0]'
            elif e == 2: s = T.b
            elif e <= 5: s = '#pave'
            elif e == 6 or min(x - x0, x1 - x, z - z0, z1 - z) == 0: s = T.b
            else: s = 'grass_block[snowy=false]'
            g.set(x, F, z, s); [g.set(x, F + v, z, AIR) for v in range(1, 8)]
            if 'water' in s: g.set(x, F - 1, z, 'cyan_terracotta')
            if s.startswith('grass'):
                u, v = (a - 6) % 9 - 4, (b - 6) % 9 - 4; m = abs(u) + abs(v)
                if m == 4: g.set(x, F + 1, z, S('flowering_azalea_leaves' if (u * v) == 0 else 'azalea_leaves', distance='1', persistent='true', waterlogged='false'))
                elif m < 4 and m: g.set(x, F + 1, z, ('orange_tulip', 'white_tulip', 'red_tulip')[m % 3]) if g.rng.random() < .7 else None
    for sx in (-1, 1):
        for sz in (-1, 1):
            for d in (12, 20, 28): k.tree(C + sx * d, cz + sz * 8, F, 'cypress', 7, 1)
            k.tree(C + sx * 8, cz + sz * 15, F, 'cypress', 7, 1)
            for a, b in ((15, 17), (31, 17)): k.tree(C + sx * a, cz + sz * b, F, 'palm', 9, 3)
    for d in (3, 4, 5):                                                 # the ways over the water, and round to the pavilion
        for s in (-1, 1): pass
    for q in range(-9, 10):
        for w in (-1, 0, 1): g.set(C + w, F, cz + q, '#pave') if abs(q) > 4 else None
    for z in range(z0, z1 + 1):                                         # the axis itself is a walk between two runnels
        if abs(z - cz) > 9: g.set(C, F, z, '#pave'); [g.set(C + s, F, z, 'water[level=0]') for s in (-1, 1)]; [g.set(C + s * 3, F, z, '#pave') for s in (-1, 1)]
    for x in range(C - 5, C + 6):
        for z in range(cz - 5, cz + 6): e = max(abs(x - C), abs(z - cz)) == 5; g.set(x, F, z, T.b); g.set(x, F + 1, z, (T.st('north' if z > cz else 'south') if abs(x - C) < 2 and abs(z - cz) == 5 else T.b)); k.floors[(x, z)] = F + 1
    for a in (-4, 4):
        for b in (-4, 4): k.pillars([(C + a, cz + b)], F + 2, F + 7)
    for x in range(C - 5, C + 6):
        for z in range(cz - 5, cz + 6): g.set(x, F + 8, z, T.b if max(abs(x - C), abs(z - cz)) > 3 else '#lapis'); g.set(x, F + 9, z, T.sb()) if max(abs(x - C), abs(z - cz)) == 5 and (x + z) % 2 else None
    k.cupola(C, cz, 4, F + 9, 3); g.set(C, F + 7, cz, lantern('lantern', True))


def mosque(k, x0, z0, x1, z1, y):
    """The pearl mosque: seven bays wide, three domes, a tall middle arch, all white within."""
    g = k.g; T = Mat('trim'); m = (z0 + z1) // 2; colonnade(k, x0, z0, x1, z1, y, 10, 6, 'east', roofed=False)
    for z, r in ((m - 12, 4), (m, 5), (m + 12, 4)): k.cupola((x0 + x1) // 2, z, r, y + 11, 6 if r > 4 else 4)
    GS.iwan(k, x1 + 1, m, y, 7, 16, 'east', 2, door=(2, 6))
    for z in range(z0 + 4, z1 - 2, 4): [g.set(x, y, z, '#lapis') for x in range(x0 + 2, x1 - 1)]
    for z in (z0 + 3, m, z1 - 3): k.chest(x0 + 1, y + 1, z, 'east')
    GS.niche(k, x0 + 1, y + 1, m + 6, 1, 5, 'east') if False else None; k.carpet(x0 + 3, m - 1, x1 - 2, m + 1, y + 1, 'cyan_wool')


def mahal(k, x0, z0, x1, z1, y, P):
    """The palace of courts: two storeys, bays hung out on brackets over the garden, towers of eight sides at its corners with kiosks."""
    g = k.g; m = (z0 + z1) // 2; t = k.hall(x0, z0, x1, z1, y, (8, 8), bay=7, wide=1, plinth=2); GS.iwan(k, x0 - 1, m, y, 7, 19, 'west', 2, door=(1, 6))
    for z in (z0, z1): u = k.tower(x0, z, 4, y, t + 3, shape='oct', belts=(8,), headh=4, foot=1.4, footh=5, n=4, a0=0, win=7, crown=True, floors=()); k.chattri(x0, z, u - 1, 2, 4)
    for z in (m - 13, m + 13): bay_(k, x0, z, y + 9)
    for z in (z0 + 8, m, z1 - 8): k.cupola((x0 + x1) // 2, z, 4 if z == m else 3, t, 4)
    import palace_west as PW
    PW.stairs(k, x1 - 4, z0 + 3, y, (8,), 'south'); k.table(x0 + 6, m + 5, x0 + 7, m + 10, y + 1); k.shelves(x1 - 2, m + 4, x1 - 2, m + 10, y + 1, 3); [k.chandelier(x0 + 8, y + 7, z, 1) for z in (m - 11, m, m + 11)]; [k.chandelier(x0 + 8, y + 15, z, 1) for z in (m - 11, m, m + 11)]
    for z in (z0 + 14, m - 2, m + 6, z1 - 6): k.bed(x1 - 3, y + 9, z, 'west'); k.chest(x1 - 2, y + 9, z + 2, 'west')
    k.carpet(x0 + 3, m - 1, x1 - 5, m, y + 1, 'orange_wool')


def bay_(k, x, z, y):
    """A bay on brackets with a little dome (a jharokha)."""
    g = k.g; T = Mat('trim')
    for q in (-2, -1, 0, 1, 2):
        for o in (1, 2): g.set(x - o, y, z + q, T.b); g.set(x - o, y + 5, z + q, T.b); [g.set(x - o, y + v, z + q, AIR) for v in (1, 2, 3, 4)]
        g.put(x - 1, y - 1, z + q, T.up('east')) if q % 2 == 0 else None; g.set(x - 2, y + 1, z + q, 'sandstone_wall'); [g.set(x + o, y + v, z + q, AIR) for v in (1, 2, 3) for o in (0, 1)] if abs(q) < 2 else None
    for q in (-2, 2): [g.set(x - o, y + v, z + q, 'sandstone_wall' if o == 2 else T.wl) for v in (1, 2, 3, 4) for o in (1, 2)]
    k.onion(x - 1, z, 2.2, y + 6, 5, 'roof', neck=.95, belly=1.1, full=.7)


def pavilion(k, cx, cz, y):
    """An eight-sided tower room under gilt (Musamman Burj)."""
    k.tower(cx, cz, 6, y, y + 9, shape='oct', belts=(), headh=0, head=0, foot=0, footh=0, win=0, crown=False, floors=()); g = k.g; T = Mat('trim')
    for i in range(8): an = i * math.pi / 4; [k.g.set(cx + round(math.cos(an) * o), y + v, cz + round(math.sin(an) * o), AIR) for o in (5, 5.6, 6, 6.4) for v in range(1, 6)]
    for dx in range(-7, 8):
        for dz in range(-7, 8):
            d = metric('oct')(dx, dz)
            if 6.3 < d <= 7.4: g.put(cx + dx, y + 9, cz + dz, T.up(OPP[outward(dx, dz)]))
            if 5.3 < d <= 6.32: g.set(cx + dx, y + 10, cz + dz, T.b if (dx + dz) % 2 else T.sb())
    k.cupola(cx, cz, 4, y + 9, 4); k.chest(cx - 3, y + 1, cz + 3, 'east') if False else k.chest(cx + 2, y + 1, cz - 4, 'south'); g.set(cx, y + 8, cz, lantern('lantern', True)); k.table(cx, cz, cx, cz + 1, y + 1)


def blind(k, x0, z, x1, y0, y1, back='#tile'):
    """Pointed blind arches along a terrace's front."""
    g = k.g; h = y1 - y0
    for x in range(x0 + 2, x1 - 1):
        u = (x - x0) % 6 - 3; c = GS.ogive(u, 2, h - 2) if abs(u) <= 2 else 0
        if abs(x - C) < 9: continue
        for v in range(1, h):
            if v <= c: g.set(x, y0 + v, z, AIR); g.set(x, y0 + v, z - 1, back if v > 1 else '#wall')


def dome(k, cx, cz, Y, P):
    """The great dome: eight-sided walls twenty-four high, on each side a portal of tiles, niches in two rows; a drum; the dome swelling a little over it; four lesser about it."""
    g = k.g; W_, T = Mat('wall'), Mat('trim'); A, B_ = 31, 21; top = Y + 25
    for x in range(cx - A, cx + A + 1):
        for z in range(cz - B_, cz + B_ + 1):
            a, b = A - abs(x - cx), B_ - abs(z - cz)
            if a + b < 7: continue
            e = a + b < 9 or min(a, b) < 2
            for y in range(Y + 1, top + 1): g.set(x, y, z, W_.b if e or y == top else AIR)
            if a + b in (7, 8) and e or min(a, b) == 0: g.set(x, top + 1, z, T.b if (x + z) % 3 else T.sb()); g.set(x, top, z, T.b); g.set(x, Y + 1, z, T.b)
    GS.iwan(k, cx, cz + B_ + 1, Y, 14, 32, 'south', 5, door=(2, 8)); GS.iwan(k, cx, cz - B_ - 1, Y, 13, 29, 'north', 3, door=None)
    for s in (-1, 1):
        GS.iwan(k, cx + s * (A + 1), cz, Y, 10, 29, 'east' if s > 0 else 'west', 3, door=(1, 6))
        for y0 in (Y + 1, Y + 13): GS.niche(k, cx + s * 20, y0, cz + B_, 4, 10, 'south'); GS.niche(k, cx + s * 20, y0, cz - B_, 4, 10, 'north')
    for f, n, at in k.sides(cx - A, cz - B_, cx + A, cz + B_):
        for q in range(7, n - 6):
            x, z = at(q, 0)
            for y in (Y + 12, top - 1):
                if not g.empty(x, y, z): g.set(x, y, z, '#lapis' if q % 4 else 'gold_block')
    dr = 15
    for y in range(top + 1, top + 12):
        for dx in range(-dr - 2, dr + 3):
            for dz in range(-dr - 2, dr + 3):
                d = math.hypot(dx, dz)
                if dr + .32 < d <= dr + 1.32 and y in (top + 11, top + 1): g.put(cx + dx, y, cz + dz, T.up(OPP[outward(dx, dz)]) if y > top + 1 else T.st(OPP[outward(dx, dz)]))
                if d > dr + .32: continue
                an = (math.degrees(math.atan2(dz, dx)) % 360) / 360 * 32; w = abs(an - round(an)) < .22
                g.set(cx + dx, y, cz + dz, (T.b if y in (top + 1, top + 11) else '#lapis' if y in (top + 10, top + 2) else '#glass' if w and top + 4 <= y <= top + 7 else '#tile' if y in (top + 9, top + 3) else W_.b) if d > dr - 1.7 else AIR)
    for dx in range(-dr + 1, dr):
        for dz in range(-dr + 1, dr):
            if math.hypot(dx, dz) <= dr - 1.7: g.set(cx + dx, top, cz + dz, AIR)
    k.onion(cx, cz, dr, top + 12, 31, 'roof', rib='rib', n=16, neck=.98, belly=1.13, full=.86)
    for s in (-1, 1):
        for t in (-1, 1): k.cupola(cx + s * 23, cz + t * 13, 5, top + 1, 7)
    # ---- within
    for x in range(cx - A + 2, cx + A - 1):
        for z in range(cz - B_ + 2, cz + B_ - 1):
            if g.empty(x, Y + 1, z):
                d = math.hypot(x - cx, z - cz); a = math.atan2(z - cz, x - cx); st = d < 13 and abs(math.cos(a * 4)) * 5 + 7.5 > d
                g.set(x, Y, z, ('light_blue_terracotta' if int(d) % 3 == 0 else 'white_terracotta' if int(d) % 3 == 1 else 'lapis_block') if st else 'smooth_quartz' if (x + z) % 2 else 'cut_sandstone')
    for i in range(16): an = (i + .5) * math.pi / 8; k.pillars([(cx + round(math.cos(an) * 13.8), cz + round(math.sin(an) * 13.2))], Y + 1, Y + 14)
    for i in range(96):
        an = i * math.pi / 48
        for r in (13.4, 14.4): x, z = cx + round(math.cos(an) * r), cz + round(math.sin(an) * (r - .6)); g.set(x, Y + 15, z, T.b); g.set(x, Y + 16, z, '#lapis' if i % 4 else 'gold_block')
    k.throne(cx, Y, cz - 9, 'south', 4, 4, cloth='cyan_wool', back=7); k.carpet(cx - 1, cz - 4, cx + 1, cz + B_ - 3, Y + 1, 'orange_wool')
    for y in range(top + 11, Y + 13, -1): g.set(cx, y, cz, 'chain[axis=y,waterlogged=false]')
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            d = math.hypot(dx, dz)
            if 4.2 < d < 5.3: g.set(cx + dx, Y + 13, cz + dz, 'gold_block' if (dx + dz) % 2 else 'jungle_fence'); g.set(cx + dx, Y + 12, cz + dz, lantern('lantern', True)) if (dx + dz) % 2 else None
            elif d < 4.3 and (dx == 0 or dz == 0): g.set(cx + dx, Y + 13, cz + dz, 'jungle_fence')
    for s in (-1, 1):                                                   # to either hand rooms in two floors
        x = cx + s * 17
        for z in range(cz - B_ + 2, cz + B_ - 1):
            for v in range(1, 25): g.set(x, Y + v, z, W_.b if not (abs(z - cz) <= 2 and v < 8) else AIR) if g.empty(x, Y + v, z) else None
            for xx in range(18, A - 1): g.set(cx + s * xx, Y + 10, z, '#floor') if g.empty(cx + s * xx, Y + 10, z) else None
        lx, lz = cx + s * 18, cz + 6
        for v in range(1, 11): g.set(lx, Y + v, lz, S('ladder', facing='east' if s > 0 else 'west', waterlogged='false'))
        for z in (cz - 9, cz + 9): k.bed(cx + s * 26, Y + 11, z, 'north'); k.chest(cx + s * 24, Y + 11, z, 'south'); k.chandelier(cx + s * 22, Y + 9, z, 1); k.chandelier(cx + s * 22, Y + 24, z, 4)
        k.chest(cx + s * 20, Y + 1, cz - 13, 'south'); k.chest(cx + s * 24, Y + 1, cz - 13, 'south'); k.table(cx + s * 22, cz - 8, cx + s * 22, cz - 5, Y + 1); k.shelves(cx + s * 19, cz + 14, cx + s * 23, cz + 14, Y + 1, 4)


CASTLES = {'folk_sand': baghdad}
