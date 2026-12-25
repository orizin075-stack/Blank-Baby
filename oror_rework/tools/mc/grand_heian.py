"""grand_heian.py (r114, the user: "できれば江戸と平安両方作ってほしい"): the palace of the court's country after the Greater Palace of Heian: before it the gate of two storeys between two towers that come forward; behind it the court of white
sand with its dancing stage, a cherry to the left and a citron to the right, the seven treasure poles; the terrace one goes up to between vermilion rails; on it the hall of audience under green tiles, two roofs, gilt at the
ridge's ends, a roofed walk from either side of it round to a tower; behind it the emperor's own rooms under cypress bark, on a pond with an island and a bow of a bridge. The wall is a rampart: guns stand on it."""
from heiankit import *  # noqa: F401,F403
import grandparts  # noqa: F401

C, H, T_ = 50, 9, 3


def heian(P):
    k = Castle('keep', P, 41, work='bracket frieze blind', bracket='beam', frame='beam', niche=('warped_fence', 'dark_prismarine'), frieze=('chiseled_quartz_block smooth_quartz', dict(lay='two')), rims={},
               wall=('white_concrete', dict(near='smooth_quartz')), base=('polished_andesite', dict()), trim=('smooth_stone', dict()), quoin=('smooth_stone', dict()),
               **RED, roof=('spruce_planks', dict()), ridge=('dark_oak_planks', dict()), wood=('dark_oak_planks', dict()), floor=('birch_planks', dict(foot=0)), glass=('green_stained_glass_pane', dict()),
               pave=('smooth_stone polished_andesite', dict(lay='tile')), sand=('calcite', dict()))
    k.stains = ('purple', 'white', 'red', 'green'); g = k.g; W, BS, Q = Mat('wall'), Mat('base'), Mat('quoin')
    k.pave(8, 8, 92, 97, 0, '#sand')
    for z in range(9, 98): [g.set(C + q, 0, z, '#pave') for q in (-2, -1, 0, 1, 2)]                                                    # the way in
    # ------------------------------------------------------------------------------------ the rampart
    for a in ((8, 78, 36, 85), (64, 78, 92, 85), (8, 8, 14, 85), (86, 8, 92, 85), (8, 8, 92, 13)): rampart(k, *a, 0, H)
    for x in (31, 69): rampart(k, x - 5, 84, x + 5, 95, 0, H)           # the two towers that come forward
    rampart(k, 36, 77, 64, 87, 0, H)
    for x, z in ((11, 82), (89, 82), (11, 11), (89, 11)): turret(k, x, z, H, 3, 5, four=False, edge=0)
    for x in (31, 69): turret(k, x, 90, H, 3, 6)
    gatehouse(k)
    for s in (-1, 1):                                                   # up to the walk: a stair along the wall on either side of the gate
        for i in range(H):
            x = C + s * (15 + i)
            for z in (75, 76): g.set(x, i + 1, z, Q.st('west' if s < 0 else 'east')); [g.set(x, y, z, '#base') for y in range(0, i + 1)]; [g.set(x, y, z, AIR) for y in range(i + 2, i + 6)]
            g.set(x, i + 1, 74, '#base'); g.set(x, i + 2, 74, '#tile|sb|bottom'); [g.set(x, y, 74, '#wall') for y in range(0, i + 1)]
        for x in range(C + s * 24, C + s * 27, s):
            for z in range(74, 79): [g.set(x, y, z, '#pave' if y == H else '#base' if z == 74 or z < 77 else '#wall') for y in range(0, H + 1)] if z < 78 else None; [g.set(x, y, z, AIR) for y in range(H + 1, H + 4)]
            g.set(x, H + 1, 74, '#wall'); g.set(x, H + 2, 74, '#tile|sb|bottom')
        for z in (74, 75, 76, 77): g.set(C + s * 27, H + 1, z, '#wall'); g.set(C + s * 27, H + 2, z, '#tile|sb|bottom'); [g.set(C + s * 27, y, z, '#base' if y < 3 else '#wall') for y in range(0, H + 1)]
    # ------------------------------------------------------------------------------------ the court
    stage(k, C, 68)
    k.tree(30, 64, 0, 'cherry', 7, 5); citron(k, 70, 64, 0)
    for s in (-1, 1):
        for i, c in enumerate(('blue', 'yellow', 'red')): pole(k, C + s * (9 + i * 4), 60, 0, c)
        for z in (62, 68, 74): lantern_(k, C + s * 8, z)
        for z in (62, 74): lantern_(k, C + s * 24, z)
        x0, x1 = (15, 19) if s < 0 else (81, 85)
        walk(k, x0, 60, x1, 76, 1, 'w' if s < 0 else 'e', 5)                                                                           # where the officials wait: a walk along the court's wall
        for z in range(60, 77): g.set(x1 + 1 if s < 0 else x0 - 1, 1, z, Q.st('west' if s < 0 else 'east')); [g.set(x, 0, z, '#base') for x in range(x0, x1 + 1)]
        well = C + s * 28
        for a in range(-3, 4):                                          # a bed of moss with an iris pool, on either side
            for b in range(-4, 5):
                d = (a / 3.2) ** 2 + (b / 4.2) ** 2
                if d <= 1: g.set(well + a, 0, 70 + b, 'water[level=0]' if d < .35 else 'moss_block'); (g.put(well + a, 1, 70 + b, ('blue_orchid', 'fern', 'azalea')[(a * 2 + b) % 3]) if d > .5 and (a + b) % 2 else g.put(well + a, 1, 70 + b, 'lily_pad') if d < .35 and (a + b) % 3 == 0 else None)
    # ------------------------------------------------------------------------------------ the terrace (龍尾壇)
    k.podium(15, 15, 85, 56, 0, T_, lean=0, rib=6, trim='quoin') if False else None
    for x in range(15, 86):
        for z in range(14, 57):
            e = z == 56
            for y in range(0, T_ + 1): g.set(x, y, z, '#quoin' if e and (y in (0, T_) or x % 7 == 1) else '#base' if e else '#sand' if y == T_ else '#base' if y < T_ else AIR)
            k.floors[(x, z)] = T_
    way = {C + s + q for s in (0,) for q in range(-4, 5)} | {C + s * 26 + q for s in (-1, 1) for q in (-1, 0, 1)}
    for x in range(15, 86):
        if x in way: continue
        g.set(x, T_ + 1, 56, RF if x % 7 != 1 else red()); g.set(x, T_ + 2, 56, GOLD) if x % 7 == 1 and False else None
    for c, w in ((C, 4), (C - 26, 1), (C + 26, 1)):                     # the stairs up it
        for j in range(3):
            for q in range(-w, w + 1): g.set(c + q, T_ - j, 57 + j, Q.st('north')); [g.set(c + q, v, 57 + j, '#base') for v in range(0, T_ - j)]
        for s in (-1, 1): [(g.set(c + s * (w + 1), v, 57 + j, '#quoin'), g.set(c + s * (w + 1), T_ - j + 1, 57 + j, RF if j < 2 else red())) for j in range(3) for v in range(0, T_ - j + 1)]
    # ------------------------------------------------------------------------------------ the hall of audience
    Y = T_ + 2; X0, X1, Z0, Z1 = 31, 69, 25, 41
    for x in range(X0 - 4, X1 + 5):                                     # its own foot of dressed stone, a rail round it
        for z in range(Z0 - 4, Z1 + 5):
            e = x in (X0 - 4, X1 + 4) or z in (Z0 - 4, Z1 + 4); g.set(x, T_ + 1, z, '#quoin' if e else '#base'); g.set(x, Y, z, '#quoin' if e else '#pave'); k.floors[(x, z)] = Y
    gap = {(C + q, Z1 + 4) for q in range(-4, 5)} | {(C + s * 14 + q, Z1 + 4) for s in (-1, 1) for q in (-1, 0, 1)} | {(C + q, Z0 - 4) for q in range(-2, 3)} | {(x, z) for x in (X0 - 4, X1 + 4) for z in range(31, 36)}
    rail(k, X0 - 4, Z0 - 4, X1 + 4, Z1 + 4, Y, gap)
    for c, w, zz, f, d in ((C, 4, Z1 + 5, 'north', 1), (C - 14, 1, Z1 + 5, 'north', 1), (C + 14, 1, Z1 + 5, 'north', 1), (C, 2, Z0 - 5, 'south', -1)):
        for j in range(2): [g.set(c + q, Y - j, zz + d * j, Q.st(f)) or g.set(c + q, Y - j - 1, zz + d * j, '#base') for q in range(-w, w + 1)]
    hall(k, X0, Z0, X1, Z1, Y)
    # ------------------------------------------------------------------------------------ the walks to either side, and the two towers at their ends
    for s in (-1, 1):
        a, b = (22, 26) if s < 0 else (74, 78)
        walk(k, *((22, 31, 29, 35) if s < 0 else (71, 31, 78, 35)), T_ + 1, 'n', 5)
        for z in range(31, 36): x = 27 if s < 0 else 73; [g.set(x + s * q, T_ + 1, z, '#floor') for q in (0, 1)]; g.set(x - s * 0 + s * 1, T_ + 1, z, '#quoin|st|%s|bottom' % ('east' if s < 0 else 'west')) if False else None
        walk(k, a, 36, b, 47, T_ + 1, 'w' if s < 0 else 'e', 5); 
        for x in range(a, b + 1): [g.set(x, y, 48, Q.st('north') if y == T_ + 1 else '#base') for y in (T_, T_ + 1)] if False else None
        for z in range(36, 48): g.set(b + 1 if s < 0 else a - 1, T_ + 1, z, Q.st('west' if s < 0 else 'east'))
        cx = 24 if s < 0 else 76
        for x in range(cx - 4, cx + 5):                                 # the tower stands on a foot of its own
            for z in range(47, 56): [g.set(x, y, z, AIR) for y in range(T_ + 1, T_ + 9)]; e = max(abs(x - cx), abs(z - 51)) == 4; g.set(x, T_ + 1, z, '#quoin' if e else '#floor')
        turret(k, cx, 51, T_ + 1, 3, 6)
        for q in (-1, 0, 1): g.set(cx + q, T_ + 1, 55, Q.st('north')); [g.set(cx - s * 4, T_ + 1, 51 + q, Q.st('west' if s < 0 else 'east'))]
        # rooms by the way: the archive, the stores under bark
        x0, x1 = (15, 20) if s < 0 else (80, 85)
        house(k, x0 + 1, 39, x1 - 1, 53, T_ + 1, 4, 'roof', 'ridge', 'z', 2, 0, bay=4, col=lambda a='y': 'stripped_oak_log[axis=%s]' % a, bars='oak_fence', solid='ns' + ('w' if s < 0 else 'e'), ends=False)
        xx = x1 - 1 if s < 0 else x0 + 1
        for q in (-1, 0, 1): [g.set(xx, T_ + 1 + v, 46 + q, AIR) for v in (1, 2, 3)]; g.set(xx - s, T_ + 1, 46 + q, Q.st('west' if s < 0 else 'east'))
        k.chest(x0 + 2 if s < 0 else x1 - 2, T_ + 2, 41, 'south'); k.chest(x0 + 2 if s < 0 else x1 - 2, T_ + 2, 51, 'north'); [g.set((x0 + 2 if s < 0 else x1 - 2), T_ + 1 + v, z, 'bookshelf') for z in (43, 44, 48, 49) for v in (1, 2, 3)]
        lantern_(k, 40 if s < 0 else 60, 50, T_); lantern_(k, 33 if s < 0 else 67, 50, T_); lantern_(k, 30 if s < 0 else 70, 53, T_)
    palace(k, P)
    inside(k, P, X0, Z0, X1, Z1, Y)
    k.gate = dict(z=86, half=2, y=(1, 6), under=(88, 95), x=C); k.start = (C, 1, 97)
    k.gunstand(19, H, 82); k.gunstand(81, H, 82)
    return k


def rampart(k, x0, z0, x1, z1, y0, y1):
    """The wall about it all: a foot of dressed stone, white plaster between vermilion posts, a band of vermilion; on it a walk between low white walls under green tiles."""
    g = k.g; W, BS, R, T = Mat('wall'), Mat('base'), Mat('red'), Mat('tile')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z); u = (x - x0) if z in (z0, z1) else (z - z0); c = x in (x0, x1) and z in (z0, z1)
            for y in range(y0, y1 + 1): g.set(x, y, z, ('#quoin' if y == y0 + 2 else BS.b) if y < y0 + 3 else R.b if d == 0 and y in (y1, y1 - 3) else (red() if d == 0 and (u % 5 == 0 or c) else W.b) if y < y1 else '#pave')
            k.floors[(x, z)] = y1
            if d == 0 and (g.empty(x, y1 + 1, z)): g.set(x, y1 + 1, z, W.b); g.set(x, y1 + 2, z, T.sb())
            elif d and not g.empty(x, y1 + 1, z) and g.get(x, y1 + 2, z) == T.sb(): g.set(x, y1 + 1, z, AIR); g.set(x, y1 + 2, z, AIR)
    for f, n, at in k.sides(x0, z0, x1, z1):
        for q in range(-1, n + 2):
            x, z = at(q, 1); g.put(x, y0, z, BS.b); g.put(x, y0 + 1, z, BS.st(OPP[f])); g.put(x, y1, z, T.st(OPP[f])) if g.empty(x, y1 + 1, z) else None                                   # (a line of tiles under the walk)


def gatehouse(k):
    """The gate of two storeys (応天門): five bays, the middle three open; a rail round the upper one."""
    g = k.g; x0, x1, z0, z1 = 36, 64, 77, 87
    for x, w, h in ((C, 2, 6), (C - 8, 1, 5), (C + 8, 1, 5)):
        for z in range(z0 - 1, z1 + 2):
            for q in range(-w, w + 1): [g.set(x + q, y, z, AIR) for y in range(1, h + 1)]; g.set(x + q, 0, z, '#pave')
        for z in range(z0, z1 + 1):
            for s in (-1, 1):
                if (z - z0) % 5 == 0: [g.set(x + s * (w + 1), y, z, red() if y > 1 else '#quoin') for y in range(1, h + 1)]
            if (z - z0) % 5 == 0: [g.set(x + q, h + 1, z, red('x')) for q in range(-w - 1, w + 2)]
    for x in range(x0, x1 + 1):                                         # a roof of its own over the ways through, before and behind
        for zz, s in ((z1, 1), (z0, -1)):
            for i in range(3): v = H - 1 - i * .5; g.set(x, math.ceil(v), zz + s * (i + 1), '#tile' if v != int(v) else '#tile|sb|top') if True else None
            if x in (36, 42, 45, 55, 58, 64): g.put(x, H - 2, zz + s, Mat('beam').up('north' if s > 0 else 'south'))
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1): g.set(x, H, z, '#floor'); [g.set(x, H + v, z, AIR) for v in (1, 2)]
    for z in range(z0 + 2, z1 - 1):                                     # from the walk one goes in
        for x in (x0, x1): [g.set(x, H + v, z, AIR) for v in (1, 2, 3)]
    t = house(k, x0 + 3, z0 + 2, x1 - 3, z1 - 2, H, 5, 'tile', 'tridge', 'x', 4, 2, bay=5, rise=.6, curl=1.2, reach=7)
    for z in (z0 + 5,):
        for x in (x0 + 3, x1 - 3): [g.set(x, H + v, z + q, AIR) for v in (1, 2, 3) for q in (-1, 0, 1)]
    for x in (C - 7, C + 7): k.chest(x, H + 1, z0 + 3, 'south'); g.set(x, H + 4, z0 + 5, lantern(k.P['lamp'], True))
    return t


def hall(k, X0, Z0, X1, Z1, Y):
    """The hall of audience: nine bays and a walk of pillars round them, two roofs."""
    g = k.g; h = 7
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1): g.set(x, Y, z, '#floor'); [g.set(x, Y + v, z, AIR) for v in range(1, 22)]
    for f, n, at in k.sides(X0, Z0, X1, Z1):                            # the wall: doors of green bars all along the front, plaster behind
        P_ = spans(n, 4)
        for q in range(n + 1):
            x, z = at(q, 0); [g.set(x, Y + v, z, red() if q in P_ else red('x' if f in ('north', 'south') else 'z') if v == h - 1 else '#wall' if f == 'north' or v == 1 and f != 'south' else GR if f != 'south' or v > 1 else '#red') for v in range(1, h)]
    for q in range(-2, 3): [g.set(C + q, Y + v, Z1, AIR) for v in range(1, h - 1)]; [g.set(C + q, Y + v, Z0, AIR) for v in range(1, 5)] if abs(q) < 2 else None
    for s in (-1, 1):
        for q in (-1, 0, 1): [g.set(C + s * 14 + q, Y + v, Z1, AIR) for v in range(1, h - 1)]
        for z in (32, 33, 34): [g.set(X0 if s < 0 else X1, Y + v, z, AIR) for v in (1, 2, 3, 4)]
    eaves(k, X0, Z0, X1, Z1, Y + h); k.sweep(X0, Z0, X1, Z1, Y + h + 1, 5, rise=.45, bend=.03, curl=1.3, top=8, reach=8, ridge='tridge', role='tile')
    u0, u1, w0, w1, y = X0 + 4, X1 - 4, Z0 + 4, Z1 - 4, Y + h + 5
    for f, n, at in k.sides(u0, w0, u1, w1):                            # the upper storey: a band of windows
        P_ = spans(n, 4)
        for q in range(n + 1): x, z = at(q, 0); [g.set(x, y + v, z, red() if q in P_ else GR if v in (2, 3) else '#wall') for v in range(-1, 5)]
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y + 1, z, RF)
    eaves(k, u0, w0, u1, w1, y + 5); t = k.sweep(u0, w0, u1, w1, y + 6, 5, rise=.6, bend=.04, curl=1.5, gable='x', reach=8, ridge='tridge', role='tile', fill='#wall'); shibi(k, u0 - 5, w0 - 5, u1 + 5, w1 + 5, t, 'x', 8)
    return t


def palace(k, P):
    """The emperor's own rooms (清涼殿) under bark, in plain cypress, blinds let down in front; to the west the pond with its island, to the east the garden of the dwarf bamboo."""
    g = k.g; oak = lambda a='y': 'stripped_oak_log[axis=%s]' % a; y = T_ + 1; x0, x1, z0, z1 = 41, 59, 15, 19
    house(k, x0, z0, x1, z1, y, 4, 'roof', 'ridge', 'x', 1, 1, bay=4, col=oak, bars='oak_fence', rise=.8, curl=.4, back=False, solid='n', ends=False, reach=4)
    for x in range(x0, x1 + 1):
        if abs(x - C) > 1 and g.get(x, y + 2, z1) == 'minecraft:oak_fence': g.set(x, y + 3, z1, TR('bamboo', 'south'))
    for q in (-1, 0, 1): g.set(C + q, y, z1 + 1, Mat('quoin').st('north'))
    k.bed(x0 + 2, y + 1, z0 + 2, 'north'); k.bed(x1 - 2, y + 1, z0 + 2, 'north'); k.chest(x0 + 4, y + 1, z0 + 1, 'south'); k.chest(x1 - 4, y + 1, z0 + 1, 'south')
    cx, cz = 28, 20                                                     # the pond
    for a in range(-12, 10):
        for b in range(-6, 8):
            d = (a / 10.5) ** 2 + (b / 5.6) ** 2 + .15 * math.sin(a * .9) + .12 * math.cos(b * 1.5); isl = math.hypot(a + 3, b * 1.2) < 2.4
            x, z = cx + a, cz + b
            if not (15 <= x <= 39 and 14 <= z <= 28) or (x > 26 and z > 24): continue
            if d < .86 and not isl: g.set(x, T_, z, 'water[level=0]'); g.set(x, T_ + 1, z, 'lily_pad' if (a * 7 + b * 3) % 13 == 0 else AIR)
            elif isl or d < 1.1: g.set(x, T_, z, 'moss_block' if isl or (a + b) % 3 else 'stone'); (g.set(x, T_ + 1, z, ('andesite', 'fern', 'azalea')[(a + b * 2) % 3]) if not isl and (a * 2 + b) % 4 == 0 else None)
    k.tree(25, 20, T_, 'pine', 6, 3); bow(k, 32, 20, T_, 4, 'x', 1)
    for a in range(-10, 11):                                            # the garden on the other side: gravel, dwarf bamboo, a stream that winds, the platform of wisteria
        for b in range(-5, 7):
            x, z = 72 + a, 20 + b
            if not (61 <= x <= 84 and 14 <= z <= 27) or (x < 74 and z > 24): continue
            c = 20 + round(2.2 * math.sin((x - 60) * .55)); g.set(x, T_, z, 'water[level=0]' if z == c else 'gravel' if abs(z - c) == 1 else 'moss_block')
            if abs(z - c) > 1 and (a * 5 + b * 3) % 7 == 0: g.set(x, T_ + 1, z, ('fern', 'azalea', 'lily_of_the_valley')[(a + b) % 3])
    for x in range(74, 83, 4): [g.set(x, T_ + v, z, oak()) for z in (22, 26) for v in (1, 2, 3)]
    for x in range(73, 84):
        for z in range(21, 28):
            if x in (74, 78, 82) or z in (22, 26): g.set(x, T_ + 4, z, oak('z') if x in (74, 78, 82) else oak('x'))
            elif (x + z) % 2: g.set(x, T_ + 4, z, 'purple_stained_glass' if False else S('flowering_azalea_leaves', distance='1', persistent='true', waterlogged='false')); g.set(x, T_ + 3, z, 'purple_candle[candles=1,lit=false,waterlogged=false]' if False else 'purple_carpet' if False else AIR)
    k.tree(66, 17, T_, 'cherry', 5, 3); lantern_(k, 64, 23, T_); lantern_(k, 38, 23, T_)


def stage(k, x, z):
    """The high stage of the court dances (舞楽): vermilion rails, steps before and behind, the two great drums beside it."""
    g = k.g; Q = Mat('quoin')
    for a in range(-4, 5):
        for b in range(-4, 5): g.set(x + a, 1, z + b, '#red' if max(abs(a), abs(b)) == 4 else '#floor'); k.floors[(x + a, z + b)] = 1; g.set(x + a, 1, z + b, 'green_wool') if max(abs(a), abs(b)) < 4 else None
    rail(k, x - 4, z - 4, x + 4, z + 4, 1, {(x + q, z + s * 4) for q in (-2, -1, 0, 1, 2) for s in (-1, 1)})
    for a in (-4, 4):
        for b in (-4, 4): g.set(x + a, 2, z + b, red()); g.set(x + a, 3, z + b, GOLD)
    for s in (-1, 1):
        for q in range(-2, 3): g.set(x + q, 1, z + s * 5, Q.st('north' if s > 0 else 'south'))
        for q in (0,):                                                  # a drum: a disc of cloth in a ring of gilt, on its stand
            X = x + s * 13; Z = z - 2; [g.set(X + a, 1, Z + b, '#red') for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1)]
            for a in range(-2, 3):
                for v in range(-2, 3):
                    d = math.hypot(a, v)
                    if d <= 2.4: g.set(X + a, 4 + v, Z, GOLD if d > 1.9 else 'red_wool' if d > .8 else 'white_wool')


def citron(k, x, z, y):
    """The citron to the right of the hall (右近の橘): dark leaves, yellow fruit."""
    g = k.g; was = set(g.c); k.tree(x, z, y, 'oak', 6, 4)
    for i, p in enumerate(sorted(set(g.c) - was)):
        if 'oak_leaves' in g.c[p]: g.c[p] = 'minecraft:honeycomb_block' if i % 13 == 0 else 'minecraft:azalea_leaves[distance=1,persistent=true,waterlogged=false]'


def inside(k, P, X0, Z0, X1, Z1, Y):
    """The throne under its eight-sided canopy with curtains of purple (高御座), rows of pillars, a floor of polished stone; behind it a stair down into the vault under the terrace."""
    g = k.g; m = 33
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1): g.set(x, Y, z, '#quoin' if (x - C) % 4 == 0 or (z - 33) % 4 == 0 else 'polished_andesite')
    for x in range(C - 15, C + 16, 6):
        for z in (30, 37):
            if abs(x - C) > 4 or z == 30 and False: [g.set(x, Y + v, z, red() if v > 1 else GOLD) for v in range(1, 12)]
    k.throne(C, Y, m, 'south', 3, 4, cloth='purple_wool', back=5); k.carpet(C - 1, m + 7, C + 1, Z1, Y + 1, 'purple_wool')
    for x in range(X0 + 1, X1):                                         # a ceiling of boards in squares
        for z in range(Z0 + 1, Z1):
            if X0 + 4 < x < X1 - 4 and Z0 + 4 < z < Z1 - 4: g.put(x, Y + 16, z, '#floor' if x % 3 and z % 3 else red('x'))
            elif g.empty(x, Y + 7, z): g.put(x, Y + 7, z, '#floor' if (x + z) % 5 else red('x'))
    for x in (C - 12, C - 6, C + 6, C + 12): k.chandelier(x, Y + 15, 33, 5)
    for s in (-1, 1): k.chest(C + s * 17, Y + 1, Z0 + 1, 'south'); k.chest(C + s * 15, Y + 1, Z0 + 1, 'south'); [g.set(C + s * 17, Y + v, 38, q) for v, q in ((1, GOLD), (2, RF), (3, lantern(P['lamp'])))]
    x0, x1 = C - 9, C + 9                                               # the vault: under the hall, reached from behind the throne
    for x in range(x0, x1 + 1):
        for z in range(27, 38):
            e = x in (x0, x1) or z in (27, 37)
            for y in range(0, Y): g.set(x, y, z, '#base' if e or y == 0 else '#quoin' if (x - C) % 6 == 0 and z in (30, 34) else AIR if y < Y - 1 else '#base')
    for i in range(5):                                                  # the stair: at the hall's west end, behind the pillars
        x = C - 13 + i
        for z in (28, 29): g.set(x, Y - i, z, Mat('quoin').st('west')); [g.set(x, y, z, '#base') for y in range(0, Y - i)]; [g.set(x, y, z, AIR) for y in range(Y - i + 1, Y + 4 if i < 4 else 4)]
        for z in (27, 30): [g.set(x, y, z, '#base') for y in range(0, Y)]; g.put(x, Y + 1, z, RF) if i > 0 else None
    for z in (27, 28, 29, 30): g.put(C - 8, Y + 1, z, RF)
    for x, z, f in ((C + 7, 28, 'south'), (C + 5, 28, 'south'), (C + 7, 36, 'north'), (C + 5, 36, 'north'), (C - 7, 36, 'north'), (C, 36, 'north')): k.chest(x, 1, z, f)
    for x, z in ((C + 2, 29), (C + 2, 35), (C - 4, 35)): g.set(x, 1, z, GOLD); g.set(x, 2, z, lantern(P['lamp']))
    for x in (C - 3, C + 3): g.set(x, 3, 32, lantern(P['lamp'], True))


CASTLES = {'folk_heian': heian}
