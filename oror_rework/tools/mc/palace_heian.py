"""palace_heian.py (r114, the user: "できれば江戸と平安両方", "もっと大きくしていいよ", "もっとファンタジとかも参考にね　荘厳に美しく"): the Greater Palace of Heian. An avenue of willows by a canal; the gate that answers heaven (応天門) between its two towers that come forward; the court where the officials
gather; the second gate, a walk of vermilion round the court of the eight halls (朝堂院) with their thrones of rank on white sand; the terrace one goes up to; the hall of audience under two roofs of green tiles, a tower on either hand; to the east the emperor's own palace under bark,
to the west the hall of feasts on its water; and behind it all, on an island in the pond of the god's spring, what stood by the river at Shirakawa for three hundred years: the pagoda of eight sides and nine roofs (法勝寺八角九重塔), eighty-one metres of it."""
from heiankit import *  # noqa: F401,F403
import grandparts  # noqa: F401
import grand_heian as GH

C, W, D, H, T_ = 75, 151, 201, 9, 4


def greater(P):
    k = Castle('castle', P, 41, work='bracket frieze blind', bracket='beam', frame='beam', niche=('warped_fence', 'dark_prismarine'), frieze=('chiseled_quartz_block smooth_quartz', dict(lay='two')), rims={},
               wall=('white_concrete', dict(near='smooth_quartz')), base=('polished_andesite', dict()), trim=('smooth_stone', dict()), quoin=('smooth_stone', dict()),
               **RED, roof=('spruce_planks', dict()), ridge=('dark_oak_planks', dict()), wood=('dark_oak_planks', dict()), floor=('birch_planks', dict(foot=0)), glass=('green_stained_glass_pane', dict()),
               pave=('smooth_stone polished_andesite', dict(lay='tile')), sand=('calcite', dict()))
    k.stains = ('purple', 'white', 'red', 'green'); k.mid = (C, 100); g = k.g; Q = Mat('quoin')
    k.pave(6, 6, 144, 200, 0, '#sand')
    for z in range(9, D): [g.set(C + q, 0, z, '#pave') for q in (-3, -2, -1, 0, 1, 2, 3)]
    # ------------------------------------------------------------------------------------ the canal and the willows before the wall
    for x in range(6, 145):
        for z in range(190, 196):
            if abs(x - C) > 4: g.set(x, 0, z, 'water[level=0]' if 190 < z < 195 and 6 < x < 144 else '#base'); 
    for q in (-4, 4): [g.set(C + q, 1, z, RF if z % 3 else red()) for z in range(189, 197)]
    for x in range(12, 144, 11):
        if abs(x - C) > 8: willow(k, x, 198, 0, 6, 3)
    # ------------------------------------------------------------------------------------ the rampart, its towers, the gate
    for a in ((8, 172, 56, 179), (94, 172, 142, 179), (8, 8, 14, 179), (136, 8, 142, 179), (8, 8, 142, 14)): GH.rampart(k, *a, 0, H)
    for x in (47, 103): GH.rampart(k, x - 6, 176, x + 6, 188, 0, H)
    GH.rampart(k, 53, 170, 97, 181, 0, H)
    for x, z in ((11, 176), (139, 176), (11, 11), (139, 11)): turret(k, x, z, H, 3, 6, four=False, edge=0)
    for x in (47, 103): turret(k, x, 182, H, 4, 7)
    for x, z in ((11, 94), (139, 94)): turret(k, x, z, H, 3, 5, four=False, edge=0)
    gatehouse(k, 53, 97, 170, 181, (2, 7), 9)
    for s in (-1, 1): up_wall(k, C + s * 24, 168, s)
    # ------------------------------------------------------------------------------------ the first court: where one waits (朝集堂)
    for s in (-1, 1):
        x0, x1 = (40, 48) if s < 0 else (102, 110); house(k, x0, 148, x1, 164, 1, 5, 'roof', 'ridge', 'z', 2, 0, bay=4, open_='e' if s < 0 else 'w', ends=False, rise=.6, reach=4)
        for x in range(x0 - 1, x1 + 2): [g.set(x, 1, z, '#quoin') for z in (147, 165)]; [g.set(x, 0, z, '#base') for z in range(147, 166)]
        for z in range(148, 165): g.set(x1 + 1 if s < 0 else x0 - 1, 1, z, Q.st('west' if s < 0 else 'east'))
        k.tree(C + s * 16, 156, 0, 'cherry', 7, 4); [lantern_(k, C + s * 7, z) for z in (146, 154, 162)]
        tsuiji(k, 34 if s < 0 else 116, 144, 34 if s < 0 else 116, 170, 0, 4)
    # ------------------------------------------------------------------------------------ the second gate and the walk about the court of the eight halls
    for a in ((36, 137, 63, 141, 'n'), (87, 137, 114, 141, 'n'), (36, 86, 40, 136, 'w'), (110, 86, 114, 136, 'e')): walk(k, *a[:4], 1, a[4], 5); [g.set(x, 0, z, '#base') for x in range(a[0], a[2] + 1) for z in range(a[1], a[3] + 1)]
    second_gate(k)
    for z in range(86, 137): g.set(41, 1, z, Q.st('west')); g.set(109, 1, z, Q.st('east'))
    for x in list(range(41, 64)) + list(range(87, 110)): g.set(x, 1, 136, Q.st('south')) if 41 < x < 109 else None
    for s in (-1, 1):
        for i, z0 in enumerate((90, 106, 122)):                         # the halls of the ministers
            x0, x1 = (47, 56) if s < 0 else (94, 103)
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z0 + 13): e = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z0 + 12); g.set(x, 1, z, '#quoin' if e else '#floor'); g.set(x, 0, z, '#base')
            house(k, x0, z0, x1, z0 + 11, 1, 5, 'tile', 'tridge', 'z', 3, 0, bay=4, solid='w' if s < 0 else 'e', ends=False, rise=.55, reach=5)
            xx = x1 if s < 0 else x0; m = z0 + 5
            for q in (0, 1): [g.set(xx, 1 + v, m + q, AIR) for v in (1, 2, 3, 4)]; g.set(xx + (1 if s < 0 else -1), 1, m + q, '#quoin'); g.set(xx + (2 if s < 0 else -2), 1, m + q, Q.st('west' if s < 0 else 'east'))
        for i, c in enumerate(('blue', 'yellow', 'red')): pole(k, C + s * (9 + i * 3), 88, 0, c, 10)
        [lantern_(k, C + s * 14, z) for z in (96, 112, 128)]
    GH.stage(k, C, 112); k.tree(62, 92, 0, 'cherry', 6, 4); GH.citron(k, 88, 92, 0)
    # ------------------------------------------------------------------------------------ the terrace, the hall of audience
    for x in range(34, 117):
        for z in range(40, 85):
            e = z == 84 or x in (34, 116) or z == 40
            for y in range(0, T_ + 1): g.set(x, y, z, '#quoin' if e and (y in (0, T_) or (x + z) % 7 == 1) else '#base' if e or y < T_ else '#sand')
            k.floors[(x, z)] = T_
    way = {C + q for q in range(-5, 6)} | {C + s * 28 + q for s in (-1, 1) for q in (-1, 0, 1)}
    for x in range(34, 117): g.set(x, T_ + 1, 84, RF if x % 7 != 1 else red()) if x not in way else None
    for z in range(41, 84): [g.set(x, T_ + 1, z, RF if z % 7 != 1 else red()) for x in (34, 116)]
    for c, w in ((C, 5), (C - 28, 1), (C + 28, 1)): GK_steps(k, c, 85, T_, w)
    Y = T_ + 2; X0, X1, Z0, Z1 = 50, 100, 47, 69
    for x in range(X0 - 4, X1 + 5):
        for z in range(Z0 - 4, Z1 + 5): e = x in (X0 - 4, X1 + 4) or z in (Z0 - 4, Z1 + 4); g.set(x, T_ + 1, z, '#quoin' if e else '#base'); g.set(x, Y, z, '#quoin' if e else '#pave'); k.floors[(x, z)] = Y
    gap = {(C + q, Z1 + 4) for q in range(-5, 6)} | {(C + s * 18 + q, Z1 + 4) for s in (-1, 1) for q in (-1, 0, 1)} | {(C + q, Z0 - 4) for q in range(-2, 3)} | {(x, z) for x in (X0 - 4, X1 + 4) for z in range(55, 60)}
    rail(k, X0 - 4, Z0 - 4, X1 + 4, Z1 + 4, Y, gap)
    for c, w, zz, f, d in ((C, 5, Z1 + 5, 'north', 1), (C - 18, 1, Z1 + 5, 'north', 1), (C + 18, 1, Z1 + 5, 'north', 1), (C, 2, Z0 - 5, 'south', -1)):
        for j in range(2): [g.set(c + q, Y - j, zz + d * j, Q.st(f)) or g.set(c + q, Y - j - 1, zz + d * j, '#base') for q in range(-w, w + 1)]
    audience(k, X0, Z0, X1, Z1, Y)
    for s in (-1, 1):                                                   # the walks to the towers of the dragon of the east and the tiger of the west - by name only
        a, b = (36, 40) if s < 0 else (110, 114); walk(k, *((36, 55, 45, 59) if s < 0 else (105, 55, 114, 59)), T_ + 1, 'n', 5); walk(k, a, 60, b, 74, T_ + 1, 'w' if s < 0 else 'e', 5)
        for z in range(60, 75): g.set(b + 1 if s < 0 else a - 1, T_ + 1, z, Q.st('west' if s < 0 else 'east'))
        for x in range(41, 46) if s < 0 else range(105, 110): g.set(x, T_ + 1, 60, Q.st('north'))
        cx = 39 if s < 0 else 111
        for x in range(cx - 4, cx + 5):
            for z in range(75, 84): [g.set(x, y, z, AIR) for y in range(T_ + 1, T_ + 10)]; e = max(abs(x - cx), abs(z - 79)) == 4; g.set(x, T_ + 1, z, '#quoin' if e else '#floor')
        turret(k, cx, 79, T_ + 1, 3, 7)
        for q in (-1, 0, 1): g.set(cx - s * 4, T_ + 1, 79 + q, Q.st('west' if s < 0 else 'east'))
        for z in (72, 78): lantern_(k, C + s * 10, z, T_); lantern_(k, C + s * 22, z, T_)
    # ------------------------------------------------------------------------------------ to the east the emperor's palace, to the west the hall of feasts
    inner(k); feasts(k)
    # ------------------------------------------------------------------------------------ the pond of the god's spring, the pagoda on its island
    pond(k); pagoda(k, C, 25)
    inside(k, P, X0, Z0, X1, Z1, Y)
    k.gate = dict(z=180, half=2, y=(1, 6), under=(182, 189), x=C); k.start = (C, 1, 200)
    k.gunstand(28, H, 176); k.gunstand(122, H, 176); k.gunstand(28, H, 11); k.gunstand(122, H, 11)
    return k


def GK_steps(k, c, z, y, w):
    g = k.g; Q = Mat('quoin')
    for j in range(y):
        for q in range(-w, w + 1): g.set(c + q, y - j, z + j, Q.st('north')); [g.set(c + q, v, z + j, '#base') for v in range(0, y - j)]; [g.set(c + q, v, z + j, AIR) for v in range(y - j + 1, y + 4)]
        for s in (-1, 1): [g.set(c + s * (w + 1), v, z + j, '#quoin') for v in range(0, y - j + 1)]; g.set(c + s * (w + 1), y - j + 1, z + j, RF if j < y - 1 else red())


def up_wall(k, x0, z, s):
    """A stair along the rampart up to its walk."""
    g = k.g; Q = Mat('quoin')
    for i in range(H):
        x = x0 + s * i
        for zz in (z + 1, z + 2, z + 3): g.set(x, i + 1, zz, Q.st('west' if s < 0 else 'east')); [g.set(x, y, zz, '#base') for y in range(0, i + 1)]; [g.set(x, y, zz, AIR) for y in range(i + 2, i + 6)]
        [g.set(x, y, z, '#wall' if y > 2 else '#base') for y in range(0, i + 2)]; g.set(x, i + 2, z, '#tile|sb|bottom')
    for x in (x0 + s * H, x0 + s * (H + 1), x0 + s * (H + 2)):
        for zz in range(z, z + 5): [g.set(x, y, zz, '#pave' if y == H else '#base' if y < 3 else '#wall') for y in range(0, H + 1)]; [g.set(x, y, zz, AIR) for y in range(H + 1, H + 4)]
        g.set(x, H + 1, z, '#wall'); g.set(x, H + 2, z, '#tile|sb|bottom')


def gatehouse(k, x0, x1, z0, z1, ways, h):
    """The gate that answers heaven: seven bays, three of them open, two storeys under green tiles, a rail about the upper."""
    g = k.g; Q = Mat('quoin')
    for x, w, hh in ((C, 2, 7), (C - 9, 1, 6), (C + 9, 1, 6)):
        for z in range(z0 - 1, z1 + 2):
            for q in range(-w, w + 1): [g.set(x + q, y, z, AIR) for y in range(1, hh + 1)]; g.set(x + q, 0, z, '#pave')
        for z in range(z0, z1 + 1):
            if (z - z0) % 5 == 0 or z == z1: [g.set(x + s * (w + 1), y, z, red() if y > 1 else '#quoin') for s in (-1, 1) for y in range(1, hh + 1)]; [g.set(x + q, hh + 1, z, red('x')) for q in range(-w - 1, w + 2)]
    for x in range(x0, x1 + 1):
        for zz, s in ((z1, 1), (z0, -1)):
            for i in range(4): v = H - 1 - i * .5; g.set(x, math.ceil(v), zz + s * (i + 1), '#tile|sb|top' if v == int(v) else '#tile|sb|bottom')
        for z in range(z0 + 1, z1): g.set(x, H, z, '#floor') if x0 < x < x1 else None
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1): [g.set(x, H + v, z, AIR) for v in (1, 2)]
    for z in range(z0 + 2, z1 - 1):
        for x in (x0, x1): [g.set(x, H + v, z, AIR) for v in (1, 2, 3)]
    house(k, x0 + 3, z0 + 2, x1 - 3, z1 - 2, H, 6, 'tile', 'tridge', 'x', 5, 2, bay=6, rise=.62, curl=1.2, reach=7)
    for z in range(z0 + 5, z0 + 8): [g.set(x, H + v, z, AIR) for x in (x0 + 3, x1 - 3) for v in (1, 2, 3)]
    for x in (C - 10, C + 10): k.chest(x, H + 1, z0 + 3, 'south'); g.set(x, H + 5, z0 + 6, lantern(k.P['lamp'], True))
    for x in range(C - 14, C + 15, 7): k.chandelier(x, H + 6, z0 + 6, 1) if False else None


def second_gate(k):
    g = k.g; Q = Mat('quoin')
    for x in range(64, 87):
        for z in range(134, 145): e = x in (64, 86) or z in (134, 144); g.set(x, 0, z, '#base'); g.set(x, 1, z, '#quoin' if e else '#floor'); k.floors[(x, z)] = 1
    house(k, 65, 135, 85, 143, 1, 7, 'tile', 'tridge', 'x', 4, 2, bay=5, rise=.6, curl=1.1, reach=6)
    for x in (C - 7, C + 7): [g.set(x + q, 1 + v, z, AIR) for q in (-1, 0, 1) for z in (135, 143) for v in range(1, 6)]
    for z in (138, 139, 140): [g.set(x, 1 + v, z, AIR) for x in (65, 85) for v in (1, 2, 3)]
    for q in range(-10, 11): g.set(C + q, 1, 145, Q.st('north')); g.set(C + q, 1, 133, Q.st('south')); g.set(C + q, 0, 145, '#base'); g.set(C + q, 0, 133, '#base')


def audience(k, X0, Z0, X1, Z1, Y):
    """The hall of audience (大極殿): eleven bays, two roofs, the upper with its gilt ends."""
    g = k.g; h = 9
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1): g.set(x, Y, z, '#floor'); [g.set(x, Y + v, z, AIR) for v in range(1, 26)]
    for f, n, at in k.sides(X0, Z0, X1, Z1):
        P_ = spans(n, 5)
        for q in range(n + 1): x, z = at(q, 0); [g.set(x, Y + v, z, red() if q in P_ else red('x' if f in ('north', 'south') else 'z') if v in (h - 1, h - 3) else '#wall' if f == 'north' or v == 1 and f != 'south' or v == h - 2 else GR if f != 'south' or v > 1 else '#red') for v in range(1, h)]
    for q in range(-2, 3): [g.set(C + q, Y + v, Z1, AIR) for v in range(1, h - 2)]; [g.set(C + q, Y + v, Z0, AIR) for v in range(1, 6)] if abs(q) < 2 else None
    for s in (-1, 1):
        for q in (-1, 0, 1): [g.set(C + s * 18 + q, Y + v, Z1, AIR) for v in range(1, h - 3)]
        for z in (56, 57, 58): [g.set(X0 if s < 0 else X1, Y + v, z, AIR) for v in (1, 2, 3, 4)]
    eaves(k, X0, Z0, X1, Z1, Y + h); k.sweep(X0, Z0, X1, Z1, Y + h + 1, 6, rise=.45, bend=.025, curl=1.3, top=10, reach=8, ridge='tridge', role='tile')
    u0, u1, w0, w1, y = X0 + 5, X1 - 5, Z0 + 5, Z1 - 5, Y + h + 6
    for f, n, at in k.sides(u0, w0, u1, w1):
        P_ = spans(n, 5)
        for q in range(n + 1): x, z = at(q, 0); [g.set(x, y + v, z, red() if q in P_ else GR if v in (2, 3, 4) else '#wall') for v in range(-1, 6)]
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y + 1, z, RF); g.put(x, y, z, '#red|sb|top')
    eaves(k, u0, w0, u1, w1, y + 6); t = k.sweep(u0, w0, u1, w1, y + 7, 6, rise=.62, bend=.035, curl=1.5, gable='x', reach=8, ridge='tridge', role='tile', fill='#wall'); shibi(k, u0 - 6, w0 - 6, u1 + 6, w1 + 6, t, 'x', 7)


def inner(k):
    """The emperor's palace (内裏): behind its own wall the hall for ceremonies (紫宸殿), the rooms he lives in (清涼殿), the empress's houses; all in plain cypress under bark, joined by walks, a court of white sand, a cherry and a bamboo."""
    g = k.g; col = lambda a='y': 'stripped_oak_log[axis=%s]' % a; Q = Mat('quoin'); x0, x1 = 119, 133
    tsuiji(k, 117, 168, 117, 18, 0, 4); [[g.set(117, y, z, AIR) for y in range(1, 5)] for z in (150, 151, 152, 100, 101, 102)]
    def room(a, b, c, d, ax, o=''):
        house(k, a, b, c, d, 1, 5, 'roof', 'ridge', ax, 2, 0, open_=o, bay=3, col=col, bars='oak_fence', ends=False, rise=.65, curl=.4, reach=5)
        for x in range(a - 1, c + 2):
            for z in range(b - 1, d + 2):
                if not (a <= x <= c and b <= z <= d): g.set(x, 1, z, Mat('wood').sb('top')) if g.empty(x, 1, z) else None
                g.set(x, 0, z, '#base')
        w = a if ax == 'z' else None
        for z in ((b + d) // 2, (b + d) // 2 + 1): [g.set(a, 1 + v, z, AIR) for v in (1, 2, 3)]
        for x in ((a + c) // 2, (a + c) // 2 + 1): [g.set(x, 1 + v, z, AIR) for z in (b, d) for v in (1, 2, 3)]
        for x in range(a + 1, c):                                       # blinds, half let down
            for z, f in ((d, 'south'),):
                if g.get(x, 4, z) == 'minecraft:oak_fence': g.set(x, 4, z, TR('bamboo', f))
    room(120, 124, 133, 138, 'x'); room(120, 104, 128, 116, 'z'); room(122, 84, 133, 94, 'x'); room(120, 62, 128, 74, 'z'); room(122, 44, 133, 54, 'x'); room(120, 24, 130, 34, 'x')
    for a in ((124, 117, 127, 123), (125, 95, 128, 103), (124, 75, 127, 83), (125, 55, 128, 61), (124, 35, 127, 43)): walk(k, *a, 1, '', 4, 'roof', 'ridge', 3, col); [g.set(x, 0, z, '#base') for x in range(a[0], a[2] + 1) for z in range(a[1], a[3] + 1)]
    for x in range(118, 135):
        for z in range(140, 168): (g.set(x, 0, z, 'moss_block' if (x * 3 + z) % 7 else 'gravel') if g.get(x, 0, z) == '#sand' and (z > 156 or x > 130) else None)
    k.tree(121, 143, 0, 'cherry', 6, 3); k.tree(131, 146, 0, 'pine', 6, 3); lantern_(k, 125, 150); lantern_(k, 125, 158); GH.citron(k, 131, 160, 0)
    for i, (x, z) in enumerate(((122, 126), (131, 126), (122, 106), (126, 106), (124, 86), (131, 86), (122, 64), (126, 64), (124, 46), (131, 46), (122, 26), (128, 26))): k.chest(x, 2, z, 'south') if i % 3 else k.bed(x, 2, z, 'south')


def feasts(k):
    """The hall of feasts on its water, to the west: a phoenix hall that spreads its wings - a middle under two roofs, walks out and forward to a pavilion at either end - over a long pond; the armoury, the granaries of laid logs behind."""
    import town_heian as TH
    g = k.g; tsuiji(k, 33, 168, 33, 18, 0, 4); [[g.set(33, y, z, AIR) for y in range(1, 5)] for z in (150, 151, 152, 100, 101, 102)]
    for x in range(15, 33):
        for z in range(84, 148):
            d = ((x - 27) / 4.6) ** 2 + ((z - 116) / 29) ** 2
            if d < .9: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, 'lily_pad' if (x * 5 + z * 3) % 13 == 0 else AIR)
            elif d < 1.1: g.set(x, 0, z, 'stone' if (x + z) % 2 else 'moss_block')
    house(k, 15, 109, 21, 123, 1, 6, 'tile', 'tridge', 'z', 3, 0, bay=3, solid='w', ends=True, rise=.65, reach=5)
    for z0, z1 in ((95, 108), (124, 137)): walk(k, 16, z0, 20, z1, 1, 'w', 5, 'tile', 'tridge', 3)
    for z0 in (88, 138): house(k, 16, z0, 23, z0 + 6, 1, 5, 'tile', 'tridge', 'x', 2, 0, bay=3, solid='w', ends=False, rise=.7, reach=4)
    for x in range(15, 24):
        for z in range(88, 145): (g.set(x, 0, z, '#base') if g.get(x, 1, z) not in (None, AIR) else None)
    for z in (115, 116, 117): [g.set(21, 1 + v, z, AIR) for v in range(1, 5)]; g.set(22, 1, z, Mat('quoin').st('west')); g.set(22, 0, z, '#base')
    for x in range(23, 33): [g.set(x, 0, z, '#red') for z in (115, 116, 117)]; [g.set(x, 1, z, RF if x not in (23, 32) else red()) for z in (114, 118)]; [g.set(x, 1, z, AIR) for z in (115, 116, 117)]
    [[g.set(33, y, z, AIR) for y in range(1, 5)] for z in (115, 116, 117)]
    for z in (108, 109, 123, 124): [g.set(x, 1 + v, z, AIR) for x in (17, 18, 19) for v in (1, 2, 3)]
    for z in (94, 95, 137, 138): [g.set(x, 1 + v, z, AIR) for x in (17, 18, 19) for v in (1, 2, 3)]
    k.chest(17, 2, 110, 'south'); k.chest(17, 2, 122, 'north'); k.chest(18, 2, 90, 'south'); k.chest(18, 2, 142, 'north')
    kk = k; W0 = getattr(k, 'W', None)
    for z0 in (24, 42, 60): house(k, 17, z0, 29, z0 + 10, 1, 5, 'roof', 'ridge', 'x', 2, 1, bay=4, col=lambda a='y': 'stripped_spruce_log[axis=%s]' % a, bars='spruce_fence', ends=False, solid='nwe', rise=.6, reach=5); [g.set(x, 0, z, '#base') for x in range(17, 30) for z in range(z0, z0 + 11)]; [g.set(23 + q, 1, z0 + 11, Mat('quoin').st('north')) for q in (-1, 0, 1)]; k.chest(19, 2, z0 + 2, 'south'); k.chest(27, 2, z0 + 2, 'south'); [g.set(x, 2, z0 + 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}) for x in (21, 25)]
    for x, z in ((20, 156), (28, 160)): k.tree(x, z, 0, 'pine', 7, 4)


def pond(k):
    g = k.g
    for x in range(34, 117):
        for z in range(15, 40):
            d = ((x - C) / 38) ** 2 + ((z - 26.5) / 11.8) ** 2 + .05 * math.sin(x * .35) + .04 * math.cos(z * .8 + x * .2); isl = math.hypot(x - C, z - 25) < 11.4 or math.hypot(x - 46, z - 27) < 3.2 or math.hypot(x - 104, z - 27) < 3.2
            if isl: g.set(x, 0, z, 'moss_block'); g.set(x, 1, z, ('azalea', 'fern', 'andesite')[(x + z) % 3]) if math.hypot(x - C, z - 25) > 10.4 and (x * 3 + z) % 4 == 0 else None
            elif d < .95: g.set(x, 0, z, 'water[level=0]'); g.set(x, 1, z, 'lily_pad' if (x * 7 + z * 3) % 19 == 0 else AIR)
            elif d < 1.08: g.set(x, 0, z, 'stone' if (x + z) % 2 else 'moss_block'); g.set(x, 1, z, 'andesite') if (x * 3 + z) % 7 == 0 else None
            else: g.set(x, 0, z, 'moss_block')
    k.tree(46, 27, 0, 'pine', 7, 4); k.tree(104, 27, 0, 'pine', 7, 4)
    for s in (-1, 1): bow(k, C + s * 20, 27, 0, 9, 'x', 1); k.tree(C + s * 33, 18, 0, 'cherry', 6, 4); k.tree(C + s * 39, 36, 0, 'cherry', 5, 3)
    for z in range(35, 41): [g.set(C + q, 0, z, '#red') for q in (-1, 0, 1)]; [g.set(C + q, 1, z, RF) for q in (-2, 2)]; [g.set(C + q, 0, z, '#red') for q in (-2, 2)]; [g.set(C + q, 1, z, AIR) for q in (-1, 0, 1)]
    for j in range(T_):                                                 # down from the terrace to it
        for q in (-1, 0, 1): g.set(C + q, T_ - j, 39 - j, Mat('quoin').st('south')); [g.set(C + q, y, 39 - j, '#base') for y in range(0, T_ - j)]; [g.set(C + q, y, 39 - j, AIR) for y in range(T_ - j + 1, T_ + 4)]
        for s in (-2, 2): [g.set(C + s, y, 39 - j, '#quoin') for y in range(0, T_ - j + 1)]
    [g.set(C + q, T_ + 1, 40, AIR) for q in (-1, 0, 1)]


def pagoda(k, cx, cz):
    """Eight sides, nine roofs, the lowest with a skirt of its own; the walls go in a little at each storey, the roofs less; vermilion, white and green; on top a mast of nine rings. Ladders within from floor to floor."""
    g = k.g; oc = lambda dx, dz: max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * .7071)
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            o = oc(dx, dz)
            if o <= 10.6: g.set(cx + dx, 0, cz + dz, '#base'); g.set(cx + dx, 1, cz + dz, '#quoin' if o > 9.6 else '#pave'); k.floors[(cx + dx, cz + dz)] = 1
    for q in (-1, 0, 1): [g.set(cx + q, 1, cz + s * 11, Mat('quoin').st('north' if s > 0 else 'south')) for s in (-1, 1)]; g.set(cx + q, 0, cz + 11, '#base'); g.set(cx + q, 0, cz - 11, '#base')
    y = 1
    for i in range(9):
        r = 7.4 - i * .42; h = 7 if i == 0 else 5; last = i == 8; R = int(r + 6)
        for dx in range(-R, R + 1):
            for dz in range(-R, R + 1):
                o = oc(dx, dz); x, z = cx + dx, cz + dz
                if o <= r + .5:
                    e = any(oc(dx + a, dz + b) > r + .5 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); g.set(x, y, z, '#beam' if e else '#floor')
                    an = math.degrees(math.atan2(dz, dx)) % 45; post = abs(an - 22.5) < 7.5 and e; door = min(abs(dx), abs(dz)) < 1 and e
                    for v in range(1, h + 1): g.set(x, y + v, z, AIR if not e else red() if post else '#red' if v in (h, h - 1) and v == h else (AIR if i == 0 or v < 3 else '#wall') if door and v < (5 if i == 0 else 4) else '#wall' if v in (1, h - 1) else GR)
                elif o <= r + 1.5 and i: g.set(x, y, z, '#red|sb|top'); g.set(x, y + 1, z, RF)
        over = 4.6; Hh = {}
        for dx in range(-R - 3, R + 4):
            for dz in range(-R - 3, R + 4):
                o = oc(dx, dz); q = r + over + .5 - o
                if q >= 0 and (last or o > r - 1.2): Hh[(cx + dx, cz + dz)] = round((.5 + (.42 if not last else .62) * int(q) + (.02 if not last else .06) * int(q) ** 2) * 2) / 2
        k.field(Hh, 'tile', y + h + 1, thick=.5)
        if not last:
            sd = 1 if i % 2 else -1; lx = cx + sd * 2; f = 'south' if i % 2 else 'north'; bz = cz + (-1 if f == 'south' else 1)
            nxt = y + h + (3 if i else 3)
            for v in range(y + 1, nxt + 1): g.set(lx, v, cz, S('ladder', facing=f, waterlogged='false')); g.set(lx, v, bz, red())
            y0, y = y, nxt
            k.floor_ = y
        else: top = y + h + 1 + math.ceil(max(Hh.values()))
    # every ladder comes up through the floor over it
    for v in range(0, 11): g.set(cx, top + v, cz, 'gold_block' if v in (0, 2, 4, 6, 8, 9) else 'waxed_cut_copper' if v < 9 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for v in (2, 4, 6): [g.set(cx + dx, top + v, cz + dz, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]') for dx, dz in DIRS.values()]
    for y_ in [q for q in range(2, top) if g.get(cx + 2, q, cz) == '#floor' or g.get(cx - 2, q, cz) == '#floor']: pass


def inside(k, P, X0, Z0, X1, Z1, Y):
    """Under the canopy with eight sides the high seat (高御座), rows of pillars, a stair behind down to the vault beneath the terrace."""
    g = k.g; m = 57
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1): g.set(x, Y, z, '#quoin' if (x - C) % 5 == 0 or (z - 58) % 5 == 0 else 'polished_andesite')
    for x in range(C - 20, C + 21, 5):
        for z in (53, 63):
            if abs(x - C) > 5: [g.set(x, Y + v, z, red() if v > 1 else GOLD) for v in range(1, 15)]
    k.throne(C, Y, m, 'south', 3, 5, cloth='purple_wool', back=6); k.carpet(C - 1, m + 7, C + 1, Z1, Y + 1, 'purple_wool')
    for s in (-1, 1): [g.set(C + s * 6, Y + v, m + 4 * q, red() if v < 9 else GOLD) for v in range(1, 10) for q in (-1, 1)]
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            if X0 + 5 < x < X1 - 5 and Z0 + 5 < z < Z1 - 5: g.put(x, Y + 20, z, '#floor' if x % 3 and z % 3 else red('x'))
            elif g.empty(x, Y + 9, z): g.put(x, Y + 9, z, '#floor' if (x + z) % 5 else red('x'))
    for x in (C - 16, C - 9, C + 9, C + 16): k.chandelier(x, Y + 19, 58, 7)
    for s in (-1, 1): [k.chest(C + s * q, Y + 1, Z0 + 1, 'south') for q in (12, 14, 22)]; [g.set(C + s * 22, Y + v, 66, q) for v, q in ((1, GOLD), (2, RF), (3, lantern(P['lamp'])))]
    x0, x1 = C - 12, C + 12                                             # the vault
    for x in range(x0, x1 + 1):
        for z in range(50, 66):
            e = x in (x0, x1) or z in (50, 65)
            for y in range(0, Y): g.set(x, y, z, '#base' if e or y == 0 else '#quoin' if (x - C) % 6 == 0 and z in (54, 61) else AIR if y < Y - 1 else '#base')
    for i in range(6):
        x = C - 17 + i
        for z in (51, 52): g.set(x, Y - i, z, Mat('quoin').st('west')); [g.set(x, y, z, '#base') for y in range(0, Y - i)]; [g.set(x, y, z, AIR) for y in range(Y - i + 1, Y + 4 if i < 4 else 5)]
        for z in (50, 53): [g.set(x, y, z, '#base') for y in range(0, Y)]; g.put(x, Y + 1, z, RF) if i > 0 else None
    for z in (50, 51, 52, 53): g.put(C - 11, Y + 1, z, RF)
    for x, z, f in ((C + 10, 51, 'south'), (C + 8, 51, 'south'), (C + 10, 64, 'north'), (C + 6, 64, 'north'), (C - 8, 64, 'north'), (C, 64, 'north')): k.chest(x, 1, z, f)
    for x, z in ((C + 3, 52), (C + 3, 62), (C - 5, 62)): g.set(x, 1, z, GOLD); g.set(x, 2, z, lantern(P['lamp']))
    for x in (C - 4, C + 5): g.set(x, 4, 57, lantern(P['lamp'], True))


CASTLES = {'folk_heian': greater}
