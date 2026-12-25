"""grand_west.py (r114): the West's castle: white towers under blue slate on a hill of its own, after Neuschwanstein and Carcassonne. Below, a ward with a garden within a wall of round towers and a double-towered gate over a moat; up a
broad stair the inner court, the palace across the back of it, five floors under steep roofs, the great stair tower at its side, the square keep, the chapel with its flying buttresses."""
import math
from grandkit import *  # noqa: F401,F403
import grandparts  # noqa: F401

C = 50


def west(P):
    k = Castle('keep', P, 11, frieze=('blue_glazed_terracotta chiseled_quartz_block', dict(lay='two')),
               wall=('smooth_quartz quartz_bricks', dict(course=6)),
               base=('tuff_bricks', dict()),
               trim=('polished_tuff', dict()),
               brick=('bricks', dict()), roof=('dark_prismarine warped_planks', dict(course=4)), tile=('bricks mangrove_planks', dict(course=4)),
               floor=('spruce_planks', dict()), beam=('dark_oak_planks', dict()), glass=('light_blue_stained_glass_pane', dict()),
               pave=('polished_andesite stone_bricks', dict(lay='tile')))
    k.stains = ('blue', 'light_blue', 'yellow', 'red'); k.hangs = (8, 'blue_wool', 'white_wool', 'gold_block')
    k.slim = (1.3, 1.0); k.post = 'diorite_wall'
    g = k.g; W, T, BS, R = Mat('wall'), Mat('trim'), Mat('base'), Mat('roof'); IN = 9                        # the inner ward lies so high
    # ------------------------------------------------------------------------------------ the ground: the ward, the moat, the bridge
    k.pave(10, 52, 90, 88, 0, '#pave')
    for x in range(8, 93):
        for z in range(91, 98):
            e = x in (8, 92) or z in (91, 97); g.set(x, 0, z, '#base' if e or abs(x - C) <= 3 else 'water[level=0]'); k.floors[(x, z)] = 0
            if e and z == 97 and abs(x - C) > 3: g.set(x, 1, z, T.sb())
    for z in range(91, 99):
        for q in range(-3, 4): g.set(C + q, 0, z, 'spruce_planks' if 92 <= z <= 96 and abs(q) < 3 else T.b); k.floors[(C + q, z)] = 0
        for q in (-3, 3): g.set(C + q, 1, z, T.b if z in (91, 98) else T.wl); g.set(C + q, 2, z, lantern()) if z in (91, 98) else None
    # ------------------------------------------------------------------------------------ the inner ward's hill
    k.podium(12, 8, 88, 50, 0, IN, top='#pave', lean=4, rib=9)
    # ------------------------------------------------------------------------------------ the outer wall and its towers
    H = 13
    k.curtain(8, 89, 92, 89, 0, H, 'south', bay=9, stairs=((14, 1), (70, -1)))
    k.curtain(8, 52, 8, 89, 0, H, 'west', bay=9); k.curtain(92, 89, 92, 52, 0, H, 'east', bay=9)
    for x, h, rf in ((9, 27, 21), (91, 31, 23)): t = k.tower(x, 88, 4, 0, h, shape='round', belts=(13,), roof=None, crown=False, n=6, ribs=0, floors=(7, 13, 19, 25), a0=30, foot=1.8, wh=4, door='east' if x < C else 'west'); k.lanterned(x, 88, 5, t, rf)
    for x, h, rf in ((26, 16, 0), (74, 16, 0)): k.tower(x, 90, 3, 0, h, belts=(9,), headh=4, roof=rf or None, n=3, a0=40, floors=(7, 13), head=1, door='north')
    for x, h, rf in ((8, 20, 15), (92, 19, 15)): k.tower(x, 66, 4, 0, h, belts=(12,), headh=5, roof=rf, n=4, a0=0, floors=(7, 13), door='east' if x < C else 'west')
    # the gatehouse: two towers, a house between them, the way through under three arches one within another
    # (as it is at Neuschwanstein: the gatehouse of red brick with corners of pale stone, all behind it white)
    k.hall(C - 7, 80, C + 7, 90, 0, (9, 6, 5), bay=7, wide=2, plinth=2, pier=False, open_=(), role='brick')
    k.roof(C - 7, 80, C + 7, 90, 20, 'x', 1.6, 1, ends=(False, False)); k.stonegable(C, 20, 90, 'south', 2, 5, 'brick', needles=False); k.stonegable(C, 20, 80, 'north', 2, 5, 'brick', needles=False)
    for s in (-1, 1): k.tower(C + s * 8, 89, 4, 0, 27, role='brick', belts=(9, 16), headh=6, roof=17, n=4, a0=90, floors=(9, 15, 21), door='north')
    for q in range(-2, 3):
        for y in range(1, 9):
            for z in range(79, 95): g.set(C + q, y, z, AIR)
    k.arch(C, 0, 91, 'south', 2, 6, 3, orders=1, pointed=True); k.arch(C, 0, 80, 'north', 2, 6, 2, orders=1, pointed=True)
    for z in range(79, 95):
        for q in range(-2, 3): g.set(C + q, 0, z, '#pave')
        for q in (-3, 3):
            if 81 <= z <= 89 and z % 3 == 0:
                for y in range(1, 7): g.set(C + q, y, z, T.b)
            elif 81 <= z <= 89: [g.set(C + q, y, z, W.b) for y in range(1, 9)]
    k.vault(C - 2, 81, C + 2, 89, 8, 2, 'z', bay=3, lamp=False); g.set(C, 6, 85, lantern(P['lamp'], True))
    for s in (-1, 1): k.banner(C + s * 5, 18, 90, 'south', long=7, w=0)
    k.banner(C, 18, 90, 'south', long=6, w=1)
    # ------------------------------------------------------------------------------------ the lower ward
    for x0 in (14, 62):                                                 # two gardens in a pattern
        k.parterre(x0, 58, x0 + 24, 78, 0)
        for dx, dz in ((4, 4), (20, 4), (4, 16), (20, 16)): k.tree(x0 + dx, 58 + dz, 0, 'cypress', 8, 2)
    k.fountain(26, 68, 0, 4)
    for x in range(71, 78):                                             # opposite it an arbour
        for z in range(65, 72): g.set(x, 0, z, '#pave'); g.set(x, 1, z, AIR)
    k.pillars([(71, 65), (77, 65), (71, 71), (77, 71)], 1, 5); k.spire(74, 68, 4, 6, 7, shape='sq', flare=1, lucarne=False); g.set(74, 1, 68, T.b); g.set(74, 2, 68, 'bell[attachment=floor,facing=north,powered=false]')
    for z in (56,): k.lamp(44, z, 0); k.lamp(56, z, 0)
    k.masu(41, 63, 59, 79, 0, 7, 'w', 68)                               # (r114: the way led straight from the gate to the stair)
    for x, z in ((46, 70), (54, 70)): k.lamp(x, z, 0)
    k.tree(18, 84, 0, 'oak', 7, 4); k.tree(82, 84, 0, 'oak', 8, 4); k.tree(30, 83, 0, 'birch', 8, 3)
    # ------------------------------------------------------------------------------------ up to the inner court
    k.flight(C, 0, 51 + IN - 0, IN, 'north', 4, rail=True)
    for z in range(40, 52):
        for q in range(-4, 5):
            for y in range(IN + 1, IN + 6): g.set(C + q, y, z, AIR)
    for a, b in ((12, C - 6), (C + 6, 88)):                             # its balustrade
        for x in range(a, b + 1): g.set(x, IN + 1, 50, T.b if (x - a) % 5 == 0 else T.wl); g.set(x, IN + 2, 50, T.sb()) if (x - a) % 5 == 0 else None
    for s in (-1, 1): k.tower(C + s * 8, 49, 3, 0, 22, belts=(9, 15), headh=4, foot=1.6, roof=13, n=4, floors=(9, 15), win=6)
    for q in range(-7, 8):                                              # an arch from one to the other
        c = 17 + int(round(2.5 * (1 - (q / 6) ** 2)))
        for z in (49, 50): [g.set(C + q, y, z, T.b if y == c else W.b) for y in range(c, 22)] if abs(q) <= 5 else None
        if abs(q) <= 5: g.set(C + q, 22, 50, T.b if q % 2 else T.sb()); g.set(C + q, 22, 49, T.b if q % 2 else T.sb())
    # ------------------------------------------------------------------------------------ the palace
    Y = IN
    top = k.hall(26, 11, 74, 29, Y, (8, 9, 8), bay=8, wide=2, plinth=2)
    k.roof(26, 11, 74, 29, top + 1, 'x', 1.75, 1, chim=((33, 1), (44, -1), (58, -1), (67, 1)))
    for x in (38, 62):                                                  # one bay to either hand one axis from the walk to the gable: a bay window of two floors, over it a gable of stone before the roof
        k.oriel(x, Y + 11, 29, 'south', 1, 4, floors=2); k.stonegable(x, top + 1, 29, 'south', 2, 6)
    for x in (30, 46, 54, 70): k.stonegable(x, top + 1, 11, 'north', 2, 6)
    k.crested(26, 11, 74, 29, top + 1, 'ns', 7, 4)
    t2 = k.hall(C - 7, 27, C + 7, 34, Y, (8, 9, 8, 6), bay=8, wide=3, sides='sew', plinth=2)        # its front, that comes out
    k.roof(C - 7, 22, C + 7, 34, t2 + 1, 'z', 2.0, 2, ends=(False, True))
    k.arch(C, Y, 34, 'south', 2, 6, 4, orders=1)
    for q in range(-1, 2):
        for z in range(26, 32):
            for y in range(Y + 1, Y + 6): g.set(C + q, y, z, AIR)
    for q in range(-5, 6):                                              # a balcony over the door
        for o in (1, 2, 3): g.set(C + q, Y + 8, 34 + o, T.b if o < 3 else T.sb('top')); g.set(C + q, Y + 9, 37, T.wl) if o == 3 else None
        if q in (-5, 5): [g.set(C + q, Y + 9, 34 + o, T.wl) for o in (1, 2)]
        g.put(C + q, Y + 7, 35, T.up('north'))
    for s in (-1, 1):                                                   # corner turrets of the front, hung out from it
        k.turret(C + s * 8, 35, 2, Y + 16, t2 + 5, 12)
    for x, z, h, rf in ((26, 11, 38, 18), (74, 11, 34, 17), (26, 29, 35, 17)): k.tower(x, z, 3, Y, Y + h - 6, belts=(8, 14, 20), headh=5, roof=rf, n=4, foot=1.4, footh=6, floors=())
    for a, b in ((29, 42), (58, 71)): k.cloister(a, 33, b, 33, Y, 'south', 4, 4, wide=3)                     # a walk on columns along the front
    # the great stair tower
    top3 = k.tower(75, 30, 5, 0, 62, belts=(9, 17, 29, 41), headh=7, roof=None, crown=False, n=4, foot=2.4, spiral=True, ribs=0, a0=45, wh=3, win=7, door=None); k.lanterned(75, 30, 6, top3, 32, needles=6)
    k.arch(75 - 8, Y, 30, 'west', 0, 3, 7); k.ring(75, 30, 6, 41, 5); [k.turret(75 + dx * 6, 30 + dz * 6, 2, 46, 53, 8) for dx, dz in ((1, 0), (0, -1), (0, 1))]
    # the square keep
    k.tower(20, 34, 6, 0, 46, shape='sq', belts=(9, 19, 31), headh=6, head=1, roof=None, crown=True, n=4, foot=1.8, floors=(9, 16, 23, 31, 40), wh=4, win=8)
    for x in (16, 24): k.stepped(x, 40, 'south', IN + 1, 34)
    for z in (30, 38): k.stepped(14, z, 'west', IN + 1, 34)
    for a in (-1, 1):
        for b in (-1, 1): k.turret(20 + a * 7, 34 + b * 7, 2, 38, 49, 9)
    k.spire(20, 34, 4, 47, 15, shape='sq', flare=1.2); k.arch(26, Y, 34, 'east', 0, 3, 4); k.flag(20, 66, 34, 5, 6)
    # ------------------------------------------------------------------------------------ the chapel
    k.chapel(78, 40, Y)
    # ------------------------------------------------------------------------------------ the knights' house, on the court's west
    t4 = k.hall(28, 40, 36, 49, Y, (6, 5), bay=5, wide=1); k.roof(28, 40, 36, 49, t4 + 1, 'z', 1.6, 1, dormers=1, chim=()); k.arch(36, Y, 44, 'east', 0, 3, 3)
    # the court: a well, trees, lamps
    k.fountain(C, 42, Y, 3); k.tree(41, 45, Y, 'azalea', 5, 3); k.tree(60, 46, Y, 'azalea', 5, 3)
    for x, z in ((43, 38), (57, 38), (43, 48), (57, 48)): k.lamp(x, z, Y)
    # ------------------------------------------------------------------------------------ within
    inside(k, P, Y)
    for x in (17, 34, 66, 83): k.turret(x, 91, 2, H + 2, H + 7, 8)              # sentry boxes hung out over the moat
    for s_ in (-1, 1): k.oriel(C + s_ * 8, 11, 93, 'south', 0, 3, 'brick', tip=False)
    k.urns([(C + s_ * 6, z) for s_ in (-1, 1) for z in (53, 61)], 1)
    for p, s in list(g.c.items()):                                       # the outer ward and its gatehouse under red tiles, as at the great house of brick at the foot of the hill; the palace over it under sea-green ones
        if s.startswith('#roof') and p[2] >= 58: g.c[p] = '#tile' + s[5:]
    k.gate = dict(z=89, half=2, y=(1, 6), under=(91, 97), x=C); k.start = (C, 1, 98)
    k.gunstand(26, 16, 90); k.gunstand(74, 16, 90); k.gunstand(9, H, 77); k.gunstand(91, H, 77)
    return k


def inside(k, P, Y):
    """The hall of the throne along the ground floor, a stair to the floors over it, a ballroom, bedrooms, the library, the treasure under the roof."""
    g = k.g; T, W = Mat('trim'), Mat('wall')
    for x in range(29, 72):                                             # the hall's floor
        for z in range(13, 28): g.set(x, Y, z, 'polished_andesite' if (x // 2 + z // 2) % 2 else 'smooth_quartz')
    k.pillars([(x, z) for x in range(33, 70, 6) for z in (16, 24)], Y + 1, Y + 7)
    k.throne(32, Y, 20, 'east', 3, 3); k.carpet(38, 19, 69, 21, Y + 1); k.carpet(C - 1, 22, C + 1, 33, Y + 1)
    for x in (39, 51, 63): k.chandelier(x, Y + 7, 20, 2)
    for x in (36, 48, 60): k.banner(x, Y + 6, 28, 'north', long=4, w=0); k.banner(x, Y + 6, 12, 'south', long=4, w=0)
    # a stair at the east end, up through the floors
    for s, (y0, n) in enumerate(((Y, 8), (Y + 8, 9), (Y + 17, 8))):
        z0 = 14 if s % 2 == 0 else 25; f = 'west'
        for i in range(n):
            for q in (0, 1):
                g.set(70 - i, y0 + i + 1, z0 + q, T.st(f)); [g.set(70 - i, y0 + h, z0 + q, W.b) for h in range(1, i + 1) if i < 3 or h == i]
                for h in range(i + 2, i + 6): g.set(70 - i, y0 + h, z0 + q, AIR)
    a = Y + 8                                                           # the ballroom over it
    for x in range(29, 62):
        for z in range(13, 28): g.set(x, a, z, '#floor' if (x + z) % 6 else 'dark_oak_planks')
    for x in (34, 44, 54): k.chandelier(x, a + 8, 20, 2, 3)
    k.table(34, 16, 46, 17, a + 1); k.table(34, 23, 46, 24, a + 1); k.chest(30, a + 1, 13, 'south')
    a = Y + 17                                                          # bedrooms, the library
    for x in (38, 48, 58):
        for z in range(13, 28):
            for h in range(1, 8): g.set(x, a + h, z, '#wall' if z not in (19, 20, 21) or h > 3 else AIR)
    for x in (31, 41): k.bed(x + 1, a + 1, 14, 'north'); k.chest(x + 3, a + 1, 13, 'south'); g.set(x, a + 1, 13, 'bookshelf'); g.set(x, a + 2, 13, lantern(P['lamp'])); k.carpet(x, 16, x + 4, 24, a + 1)
    k.shelves(49, 13, 56, 13, a + 1, 4); k.shelves(49, 27, 56, 27, a + 1, 4); k.table(51, 19, 54, 20, a + 1); g.set(53, a + 1, 16, 'enchanting_table', {'id': 'minecraft:enchanting_table'})
    for x in (34, 44, 53, 64): k.chandelier(x, a + 7, 20, 1, 3)
    a = Y + 25
    for x, z in ((30, 14), (31, 26), (70, 14)): k.chest(x, a + 1, z, 'south')
    for x in (32, 44, 50, 56, 68): g.set(x, a + 1, 27, '%s' % BARREL[0], BARREL[1])
    for x in (36, 48, 60): g.set(x, a + 4, 20, lantern(P['lamp'], True)) if not g.empty(x, a + 5, 20) else None


BARREL = ('barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})


def turret(self, cx, cz, r, y0, y1, roof, n=4):
    """A little tower hung out from a corner: it grows out of the wall in rings."""
    g, W, T = self.g, Mat('wall'), Mat('trim'); D = metric('round')
    for i in range(0, 5):
        q = r - 1.6 + i * .4
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if D(dx, dz) <= q + .32: g.put(cx + dx, y0 - 5 + i, cz + dz, T.up(OPP[outward(dx, dz)]) if D(dx, dz) > q - .5 and (dx or dz) else T.b)
    self.tower(cx, cz, r, y0, y1, belts=(0, (y1 - y0) // 2), foot=0, head=0, headh=0, win=5, roof=roof, n=n, wh=2, floors=())


def ring(self, cx, cz, r, y, h):
    """An open gallery round a tower, on corbels."""
    g, T = self.g, Mat('trim')
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            d = math.hypot(dx, dz)
            if r - .68 < d <= r + .32: g.set(cx + dx, y, cz + dz, T.b); g.put(cx + dx, y - 1, cz + dz, T.up(OPP[outward(dx, dz)]))
            elif r + .32 < d <= r + 1.32: g.set(cx + dx, y, cz + dz, T.up(OPP[outward(dx, dz)])); g.set(cx + dx, y + 1, cz + dz, T.wl)


def chapel(self, cx, cz, y):
    """A nave with aisles, tall lights of coloured glass between buttresses that fly, an apse, a flèche."""
    g, W, T, BS = self.g, Mat('wall'), Mat('trim'), Mat('base'); x0, x1, z0, z1 = cx - 4, cx + 4, cz - 2, cz + 8; cols = ('light_blue', 'yellow', 'blue', 'magenta')
    t = self.hall(x0, z0 - 6, x1, z1, y, (16,), bay=4, wide=1, plinth=2, pier=False, sides='', attic=False)
    for f, n, at in self.sides(x0, z0 - 6, x1, z1, 'we'):
        b = self.bays(n, 5)
        for i in range(len(b)):
            for o, h in ((1, 15), (2, 12), (3, 9)):
                x, z = at(b[i], o)
                for q in range(0, h): g.set(x, y + q, z, BS.b if q < 2 else T.b if q % 5 == 4 else W.b)
                g.set(x, y + h, z, T.st(OPP[f]))
            x, z = at(b[i], 1); g.set(x, y + 17, z, T.b); g.set(x, y + 18, z, T.wl); g.set(x, y + 19, z, T.wl)
            if i + 1 < len(b):
                lo, hi = b[i] + 2, b[i + 1] - 2
                for q in range(lo, hi + 1):
                    for h in range(3, 14 - abs(q - (lo + hi) // 2)):
                        x, z = at(q, 0); g.set(x, y + h, z, AIR); x, z = at(q, -1); g.set(x, y + h, z, '%s_stained_glass_pane' % cols[(h // 3 + q) % 4] if h % 5 else T.b)
                    x, z = at(q, 0); g.set(x, y + 3, z, T.st(OPP[f]))
        for q in range(-1, n + 2): x, z = at(q, 1); g.put(x, y + 16, z, T.b); g.put(x, y + 15, z, T.up(OPP[f])) if q % 2 == 0 else None; g.put(x, y, z, BS.b); g.put(x, y + 1, z, BS.st(OPP[f]))
    self.roof(x0, z0 - 6, x1, z1, y + 17, 'z', 2.0, 1)
    for a in range(-3, 4):                                             # the front's rose and door
        for b in range(-3, 4):
            if math.hypot(a, b) <= 3.3: g.set(cx + a, y + 11 + b, z1, AIR if math.hypot(a, b) <= 2.6 else T.b); g.set(cx + a, y + 11 + b, z1 - 1, '%s_stained_glass_pane' % cols[int(math.degrees(math.atan2(b, a)) % 360 // 45) % 4] if a and b else T.b)
    self.arch(cx, y, z1, 'south', 1, 5, 3, orders=1, pointed=True)
    self.spire(cx, cz - 1, 1, y + 27, 13, lucarne=False, flare=1.0)
    for z in range(z0 - 3, z1 - 2, 2):
        for s in (-1, 1): [g.set(cx + s * q, y + 1, z, 'spruce_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]') for q in (1, 2)] if z > z0 else None
    g.set(cx, y + 1, z0 - 3, T.b); g.set(cx, y + 2, z0 - 3, 'gold_block'); [g.set(cx + s, y + 1, z0 - 3, T.b) or g.set(cx + s, y + 2, z0 - 3, 'white_candle[candles=4,lit=true,waterlogged=false]') for s in (-1, 1)]; self.chest(cx, y + 1, z0 - 4, 'south'); self.chandelier(cx, y + 15, cz + 2, 4)


Castle.turret, Castle.ring, Castle.chapel = turret, ring, chapel
CASTLES = {'folk': west}
