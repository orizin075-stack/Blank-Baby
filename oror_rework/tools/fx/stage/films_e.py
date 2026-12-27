"""films_e.py: each by his own text. メアリー・スー, アルカナ, ベーリット, フェルディナント, 獄華, メルリヌス."""
from kit import *
from films_a import world, ring
from films_b import h_, named, strides, calm
from films_d import letter
import bodykit as K


def mary_sue():
    """覚醒進化: her past is a book, and it is written while one reads. A page turns, and what stood on it has always been something else."""
    f = Film('mary_sue', 206); world(f); f.base((0, 1), (152, 0)); b = K.Body('mary_sue'); g = np.random.default_rng(5)
    f.pose(run=join(step(1, .9), P(torso=[.18, 0, 0], head=[-.10, 0, 0], arm_r=[.9, 0, .15], fore_r=[-1.1, 0, 0], arm_l=[-.9, 0, -.15], fore_l=[-1.1, 0, 0])), run2=join(step(-1, .9), P(torso=[.18, 0, 0], head=[-.10, 0, 0], arm_r=[-.9, 0, .15], fore_r=[-1.1, 0, 0], arm_l=[.9, 0, -.15], fore_l=[-1.1, 0, 0])), leap=P(torso=[.10, 0, 0], head=[-.12, 0, 0], arm_r=[-2.4, 0, .5], arm_l=[-.6, 0, -1.0], leg_r=[-1.1, 0, .1], shin_r=[1.2, 0, 0], leg_l=[.7, 0, -.1], shin_l=[.6, 0, 0]), hello=join(P(torso=[0, .08, .06], head=[-.04, -.08, .10], arm_l=[.12, 0, -.25], leg_r=[0, 0, .05], leg_l=[-.05, .12, -.08]), b.hand('r', {}, (-9, 31, 3), bend=(-1, -.3, 0))))
    # the book: a cover of blue and gold, leaves of white with lines of writing
    W, D = 76, 50; bk = B.Set(W, 5, D); bk.fill(0, 0, 0, W - 1, 1, D - 1, 'blue_wool'); [bk.fill(x0, 1, z0, x1, 1, z1, 'gold_block') for x0, z0, x1, z1 in ((0, 0, W - 1, 0), (0, D - 1, W - 1, D - 1), (0, 0, 0, D - 1), (W - 1, 0, W - 1, D - 1))]; bk.fill(2, 2, 2, W - 3, 3, D - 3, 'white_wool')
    def page(o, y, x0, seed):
        gg = np.random.default_rng(seed); o.fill(x0, y, 2, x0 + 34, y, D - 3, 'white_concrete')
        for z in range(6, D - 6, 3):
            x = x0 + 3
            while x < x0 + 31: k = int(gg.integers(2, 7)); o.fill(x, y, z, min(x + k, x0 + 31), y, z, 'light_gray_concrete' if gg.random() < .75 else 'gray_concrete'); x += k + 2
    page(bk, 4, 2, 1); page(bk, 4, W - 37, 2); bk.fill(37, 4, 2, 38, 4, D - 3, None); m = made('mary_book', bk); Y = -1
    f.room(1, sky=dict(top=[[0, .98, .92, .80, 's'], [120, .62, .80, 1]], low=[1, .95, .86], under=[.93, .84, .70]), fog=[70, 150]); f.set(m, at=(0, Y - 4, -8), mid=(W / 2, 1, D / 2), room=1, on=[0, 152], amb=(1, .98, .95))
    lf = B.Set(37, 1, D - 4); page(lf, 0, 0, 7); lf.fill(35, 0, 2, 36, 0, D - 5, 'white_concrete'); leaf = made('mary_leaf', lf)
    # what stands up out of it: at first a cottage and a wood; then a tower of learning; then a castle, and a dragon that was beaten by her (it is said)
    def up(src, x, z, t0, t1, ya=0, sc=1, yy=0): q = got(src); f.set(src, at=(x, Y + yy, z), mid=(q.w / 2, 0, q.d / 2), room=1, on=[t0, t1 + 12], rot=[[t0, ya, -88, 0, 'b'], [t0 + 13, ya, 0, 0, 'h'], [t1, ya, 0, 0, 'i'], [t1 + 10, ya, 88, 0]], size=sc)
    def trees(name, log, leafs, n, seed):
        o = B.Set(26, 13, 9); gg = np.random.default_rng(seed)
        for i in range(n): tree(o, 3 + int(i * 20 / max(1, n - 1)), 0, 4 + int(gg.integers(-1, 2)), log, leafs, gg)
        return made(name, o)
    w1, w2 = trees('mary_wood1', 'oak_log', 'oak_leaves', 4, 1), trees('mary_wood2', 'cherry_log', 'cherry_leaves', 4, 2)
    up('growth/folk/home_1', -18, -14, 10, 48); up(w1, -14, 2, 14, 50); up(w1, 18, -18, 12, 49); up('growth/folk/home_3', 18, 0, 16, 50, -20, .9)
    up('growth/folk/hall_2', -18, -12, 62, 92, 0, .9); up(w2, 17, -16, 64, 94); up(w2, -16, 6, 66, 95); up('growth/folk/hall_5', 17, 2, 66, 94, 0, .8)
    up('growth/folk/keep', 0, -24, 106, 141, 0, .42); up(w2, -22, -8, 110, 143); up(w1, 22, -8, 112, 143); up('growth/folk/hall_4', -20, 6, 114, 144, 20, .7); up('growth/folk/hall_1', 21, 7, 115, 144, -20, .7)
    for t in (52, 96): f.set(leaf, at=(1.5, Y + .2, -8), mid=(-1, 0, 23), room=1, on=[t, t + 14], rot=[[t, 0, 0, 0, 's'], [t + 14, 0, 0, 180]]); f.sound(t, 'minecraft:item.book.page_turn', 1.6, .5); f.shake([t + 13, .7, 4]); f.pix('dust', (t + 12, t + 30), room=1, at=(-18, .4, -8), rot=[0, -90, 0], size=[52], tint=[.95, .86, .70], other=[1, 1, 1], dots=80, solid=True)
    f.set(leaf, at=(1.5, Y + .2, -8), mid=(-1, 0, 23), room=1, on=[142, 152], rot=[[142, 0, 0, 0, 's'], [152, 0, 0, 160]])
    # she runs through all three of them
    way = [[18, 26, Y, -24, 'l'], [48, 4, Y, -4, 'l'], [56, -4, Y + 3.5, 2, 's'], [64, -8, Y, 4, 'l'], [84, 10, Y, -10, 'l'], [96, 6, Y, -2, 'l'], [103, 0, Y + 4.2, 2, 's'], [110, -2, Y, 3, 'l'], [128, 6, Y, -6, 's'], [140, 0, Y, 3, 's'], [152, 0, Y + 1, 5]]
    sq = [(t, 'run' if (t // 5) % 2 else 'run2', 's') for t in range(18, 48, 5)] + [(50, 'leap', 's')] + [(t, 'run' if (t // 5) % 2 else 'run2', 's') for t in range(65, 95, 5)] + [(97, 'leap', 's')] + [(t, 'run' if (t // 5) % 2 else 'run2', 's') for t in range(110, 136, 5)] + [(140, 'hello', 's'), (150, 'leap', 's'), (160, 'hello', 'l'), (206, 'hello')]
    f.actor(sq, room=1, on=[18, 152], at=way, rot=[[18, -48, 0, 0, 's'], [60, -40, 0, 0, 's'], [68, 128, 0, 0, 's'], [92, 128, 0, 0, 's'], [98, -40, 0, 0, 's'], [112, 130, 0, 0, 's'], [130, 0, 0, 0]]); f.actor(sq, on=[152, 206], at=[[152, 0, 2.2, -1, 'i'], [159, 0, 0, 0]])
    f.lump(['white_concrete', 'light_gray_concrete'], 'burst', (152, 186), at=(0, 1.5, -2), n=70, dir=[0, .6, 1], spread=.6, speed=.5, big=.34, fall=.018, spin=.4); f.post('flash', (147, 158), v=[[147, 0, 'i'], [152, 1, 'o'], [158, 0]], tint=[1, .97, .90]); f.pix('ring', (159, 178), at=[0, .1, 0], rot=[0, -90, 0], size=[20], tint=[1, .86, .5], dots=100)
    [f.pix('star', (158 + i * 4, 172 + i * 4), at=[math.cos(i * 2.1) * 2.4, 1 + (i * 1.3) % 2.4, math.sin(i * 2.1) * 1.6], face=True, size=.9, tint=[[1, .92, .5], [.6, .85, 1]][i % 2], dots=18) for i in range(9)]
    f.cam((0, 8, 22, 30, 0, 0, -8, 58, 0, 's'), (18, 5, 13, 24, 0, 1, -8, 58, 0, 's'), (46, 1, 6.5, 19, 0, 2, -8, 62, -2, 's'), (64, -3, 6.0, 19, 0, 3, -8, 62, 2, 's'), (96, 2, 6.0, 20, 0, 4, -10, 62, 0, 's'), (112, 0, 4.0, 21, 0, 7, -14, 66, 0, 's'), (138, .6, 2.0, 12, 0, 2.5, -4, 60, 0, 's'), (152, .4, 1.6, 7.4, 0, 1.6, 0, 58, 0, 's'), (168, -.6, 1.5, 4.8, 0, 1.4, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 168))])
    f.j['say'] = [112, 150]; return f


def arcana():
    """運命流転: twenty-two cards as high as gates turn about us. One is drawn. What is painted on it is this place, and she is in it."""
    f = Film('arcana', 200); world(f); f.base((0, 1), (138, 0)); b = K.Body('arcana')
    f.pose(draw_=join(P(torso=[-.02, .14, 0], head=[-.05, -.12, 0], arm_l=[.12, 0, -.20], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), b.hand('r', {}, (-4.4, 25, 8), bend=(-1, -.6, 0))), hold=join(P(torso=[-.02, .04, 0], head=[-.02, -.02, 0], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), b.hand('l', b.hand('r', {}, (-2.6, 19, 6.5), bend=(-1, -.7, 0)), (2.6, 19, 6.5), bend=(1, -.7, 0))))
    W, H = 13, 21
    def card(name, bg, draw):
        o = B.Set(W, H, 2); o.fill(0, 0, 0, W - 1, H - 1, 0, 'purple_concrete'); [o.put(x, y, 0, 'gold_block') for x in range(W) for y in range(H) if (x in (1, W - 2) and 1 <= y <= H - 2) or (y in (1, H - 2) and 1 <= x <= W - 2) or abs(abs(x - 6) + abs(y - 10) - 4) < 1]; o.fill(0, 0, 1, W - 1, H - 1, 1, 'gold_block'); o.fill(1, 1, 1, W - 2, H - 2, 1, bg); draw(o); return made(name, o)
    P1 = lambda o, L, blk: [o.put(x, y, 1, blk) for x, y in L]
    dsk = lambda cx, cy, r: [(x, y) for x in range(W) for y in range(H) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + .5]
    def sun(o): P1(o, dsk(6, 13, 3), 'yellow_concrete'); P1(o, [(6 + a, 13 + c) for a, c in ((0, 5), (0, -5), (4, 0), (-4, 0), (3, 3), (-3, 3), (3, -3), (-3, -3))], 'orange_concrete'); [o.fill(x, 2, 1, x, 2 + x % 3, 1, 'lime_concrete') for x in range(2, 11)]
    def moon(o): P1(o, dsk(6, 14, 3), 'white_concrete'); P1(o, dsk(8, 15, 2), 'blue_concrete'); o.fill(2, 2, 1, 10, 4, 1, 'cyan_concrete'); o.fill(2, 5, 1, 3, 10, 1, 'gray_concrete'); o.fill(9, 5, 1, 10, 10, 1, 'gray_concrete')
    def star(o): P1(o, [(6, y) for y in range(10, 18)] + [(x, 14) for x in range(3, 10)] + [(5, 13), (7, 13), (5, 15), (7, 15)], 'yellow_concrete'); P1(o, [(3, 9), (9, 10), (3, 17), (9, 18), (2, 12)], 'white_concrete'); o.fill(2, 2, 1, 10, 5, 1, 'light_blue_concrete')
    def tower(o): o.fill(5, 2, 1, 8, 13, 1, 'light_gray_concrete'); o.fill(4, 13, 1, 9, 14, 1, 'gray_concrete'); P1(o, [(3, 18), (4, 17), (4, 16), (5, 15), (6, 14)], 'yellow_concrete'); P1(o, [(9, 11), (10, 9), (3, 10), (2, 7)], 'orange_concrete')
    def wheel(o): P1(o, [q for q in dsk(6, 11, 4) if q not in dsk(6, 11, 3)], 'orange_concrete'); P1(o, [(6, y) for y in range(7, 16)] + [(x, 11) for x in range(2, 11)], 'yellow_concrete'); P1(o, dsk(6, 11, 1), 'red_concrete')
    def death(o): P1(o, dsk(6, 15, 2), 'white_concrete'); o.fill(4, 6, 1, 8, 12, 1, 'black_concrete'); o.fill(10, 4, 1, 10, 17, 1, 'brown_concrete'); P1(o, [(9, 17), (8, 18), (7, 18)], 'light_gray_concrete'); o.fill(2, 2, 1, 10, 3, 1, 'green_concrete')
    def fool(o): P1(o, dsk(6, 14, 1), 'orange_concrete'); o.fill(5, 7, 1, 7, 12, 1, 'lime_concrete'); P1(o, [(5, 6), (5, 5), (7, 6), (8, 5), (4, 11), (3, 12), (8, 11), (9, 13), (10, 14)], 'yellow_concrete'); o.fill(2, 2, 1, 7, 3, 1, 'gray_concrete')
    def lovers(o): o.fill(3, 4, 1, 5, 10, 1, 'red_concrete'); o.fill(8, 4, 1, 10, 10, 1, 'blue_concrete'); P1(o, dsk(4, 12, 1) + dsk(9, 12, 1), 'orange_concrete'); P1(o, [(5, 17), (7, 17), (4, 18), (5, 18), (6, 18), (7, 18), (8, 18), (5, 16), (6, 16), (7, 16), (6, 15), (4, 17), (6, 17), (8, 17)], 'pink_concrete')
    C = [card('arcana_' + n, bg, d) for n, bg, d in (('sun', 'light_blue_concrete', sun), ('moon', 'blue_concrete', moon), ('star', 'black_concrete', star), ('tower', 'gray_concrete', tower), ('wheel', 'light_blue_concrete', wheel), ('death', 'orange_concrete', death), ('fool', 'light_blue_concrete', fool), ('lovers', 'yellow_concrete', lovers))]
    f.room(1, sky=dict(top=[.05, .025, .12], low=[.13, .07, .24], under=[.03, .015, .07], stars=1), fog=[60, 160]); fl = B.Set(64, 1, 64); y, z, x = fl.grid(); r = np.hypot(x - 31.5, z - 31.5); fl.where(r < 31, 'polished_blackstone'); fl.where((r < 31) & ((x // 4 + z // 4) % 2 == 0), 'purple_concrete'); fl.where(np.abs(r - 24) < .8, 'gold_block'); fl.where(np.abs(r - 9) < .7, 'gold_block'); f.set(made('arcana_floor', fl), at=(0, -1, 0), mid=(32, 0, 32), room=1, on=[0, 138], amb=(.55, .48, .78))
    N = 22; AT = lambda i: i / N * 2 * math.pi; spin = [[0, 0, 'i'], [30, 2.2, 'l'], [58, 8.4, 'o'], [84, 9.9395, 'h'], [138, 9.9395]]        # all turn as one, and stop with the seventh before us
    for i in range(N):
        tr, ro = [], []
        for t in list(range(0, 60, 3)) + list(range(60, 85, 4)) + [84]: a = AT(i) + track(spin, t)[0]; tr.append([t, 21 * math.sin(a), .3 + .7 * math.sin(a * 3 + t * .05), 21 * math.cos(a), 'l']); ro.append([t, math.degrees(a) + 180, 0, 0, 'l'])
        q = C[i % 8]; back = (AT(i) + 9.9395) % (2 * math.pi); me = abs(back - math.pi) < math.pi / N
        if me: tr += [[90, tr[-1][1], .5, tr[-1][3], 'b'], [104, 0, .8, -10, 's'], [138, 0, .2, -7.4]]; ro[-1][-1] = 's'; ro += [[104, round(ro[-1][1] / 360) * 360, 0, 0]]
        else: tr[-1][-1] = 'h'; tr += [[100, *tr[-1][1:4], 's'], [138, tr[-1][1] * 1.5, tr[-1][2] - 16, tr[-1][3] * 1.5]]
        f.set(q, at=tr, mid=(W / 2, 0, 1), room=1, on=[0, 118 if me else 138], rot=ro, size=[[0, .1, 'b'], [6 + i % 7, .72]], amb=(.92, .86, 1.0), lamp=(1, .8, .5), out=False)
        if me: M_ = (tr, ro)
    # the drawn one turns about: and there is a window in it, and through it the world, and her
    f.set(C[4], at=M_[0], mid=(W / 2, 0, 1), room=1, on=[118, 138], rot=[[118, M_[1][-1][1], 0, 0]], size=.72, out=False, amb=(.92, .86, 1.0)); f.pane(0, (112, 139), at=[[104, 0, 8.3, -9.2, 's'], [138, 0, 7.7, -6.6]], size=[[112, .3, 'o'], [124, 5.6, 9.2]] if False else [[112, .2, .3, 1, 'o'], [124, 5.4, 9.4, 1]], sides=4, room=1, edge=[1, .82, .45])
    f.pix('star', (84, 104), room=1, at=(0, 8, -19), face=True, size=30, tint=[1, .84, .42], dots=44); f.pix('ring', (86, 110), room=1, at=(0, 8, -19), size=[44], tint=[1, .82, .4], dots=120); f.shake([84, 1.0, 5], [112, .8, 5]); [f.pix('line', (70 + i * 2, 130), room=1, at=[(h_(i, 1) - .5) * 26, 9 + 6 * h_(i, 2), -12 + 10 * h_(i, 3)], rot=[h_(i, 4) * 180, 0, h_(i, 5) * 60 - 30], size=[60, .16], tint=[1, .84, .4], dots=220, go=[[70 + i * 2, 0, 'l'], [80 + i * 2, .3, 'l'], [116, .5, 'l'], [130, 1]]) for i in range(14)]
    [f.sound(t, 'minecraft:item.book.page_turn', .7, 1.1) for t in range(6, 60, 6)]; f.sound(84, 'minecraft:block.bell.use', 1.2, .7).sound(112, 'minecraft:block.enchantment_table.use', 1.2, .7)
    sq = [(0, 'draw_', 's'), (150, 'draw_', 's'), (166, 'hold', 'l'), (200, 'hold')]; f.actor(sq, on=[104, 200], at=(0, 0, 0), wind=[[104, .3, 's'], [160, .05]]); f.post('blur', (130, 144), v=[[130, 0, 'i'], [138, .22, 'o'], [144, 0]])
    f.lump(['purple_concrete', 'gold_block', 'light_blue_concrete', 'white_concrete'], 'burst', (138, 176), at=(0, 2.0, 3.5), n=60, dir=[0, .5, .4], spread=1, speed=.35, big=.22, fall=.012, spin=.6); f.pix('sigil', (140, 196), at=[0, 1.9, -.7], size=2.8, tint=[1, .84, .45], dots=64)
    f.cam((0, 0, 3.0, 0, 0, 7, -20, 78, 0, 'l'), (58, 0, 3.0, 0, 0, 7, -20, 76, 0, 's'), (84, 0, 3.0, 2, 0, 7, -20, 62, 0, 's'), (112, 0, 4.0, 5, 0, 7.6, -10, 62, 0, 'i'), (138, 0, 3.0, -6.2, 0, 2.2, -14, 60, 0, 'h'), (138.01, 0, 2.2, 7.6, 0, 1.5, 0, 60, 0, 's'), (160, -.8, 1.6, 4.4, 0, 1.5, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 160))])
    f.j['rooms']['0']['shift'] = [[0, 0, 0, -13.8, 'h'], [138, 0, 0, 0]]; f.j['say'] = [86, 128]; return f


def berit():
    """万界錬成: a pebble at her feet. She asks it why it is stone; and it has no answer. From there on all is what she likes."""
    f = Film('berit', 196); world(f); f.base((0, 1), (150, 0)); b = K.Body('berit')
    f.pose(crouch=join(P(torso=[.55, 0, 0], head=[.15, 0, 0], leg_r=[-1.35, 0, .16], shin_r=[1.75, 0, 0], leg_l=[-1.05, 0, -.16], shin_l=[1.75, 0, 0], hips=[0, 0, 0, 0, 6.5, 0], arm_l=[-.6, 0, -.15], fore_l=[-.7, 0, 0]), b.hand('r', P(torso=[.55, 0, 0], hips=[0, 0, 0, 0, 6.5, 0]), (-3.2, 6, 10), bend=(-1, .2, 0))), think=join(P(torso=[-.02, .14, 0], head=[.02, -.12, .06], leg_r=[-.03, 0, .06], leg_l=[.06, 0, -.06]), b.hand('l', b.hand('r', {}, (-1.0, 23.5, 5.2), bend=(-1, -.8, .2)), (-1.6, 17, 5.5), bend=(1, -.7, 0))), snap=join(P(torso=[-.04, .12, 0], head=[-.05, -.10, 0], arm_l=[.25, 0, -.30], fore_l=[-.8, 0, .6], leg_r=[-.03, 0, .06], leg_l=[.06, 0, -.06]), b.hand('r', {}, (-6.0, 26, 7), bend=(-1, -.5, 0))))
    f.room(1, sky=dict(top=[[0, .36, .56, .95, 'h'], [60, .36, .56, .95, 's'], [110, .20, .34, .50]], low=[[0, .68, .80, .98, 'h'], [60, .68, .80, .98, 's'], [84, 1.0, .84, .50, 's'], [116, .70, .96, .95]], lights=[dict(what='sun', at=[205, 38], size=16)]), fog=[70, 140])
    STEP = [('land', 0, 58), ('land@iron_block', 44, 82), ('land@gold_block', 68, 108), ('land@diamond_block', 94, 150)]
    for i, (s, t0, t1) in enumerate(STEP):
        nx = STEP[i + 1][1] if i < 3 else None
        if i == 0: f.set(s, room=1, on=[0, nx + 26], move=dict(by='r', n=34, how='gone', span=.03, v=[[0, 0, 'h'], [nx, 0, 'i'], [nx + 24, 1]]))
        else:
            f.set(s, room=1, on=[t0, t0 + 24], at=(0, .01 * i, 0), move=dict(by='r', n=34, how='fall', amp=1.6, span=.10, v=[[t0, 0, 'i'], [t0 + 24, 1]]), tint=[1, 1, 1]); f.set(s, room=1, on=[t0 + 24, (nx + 26) if nx else 150], at=(0, .01 * i, 0), move=dict(by='r', n=34, how='gone', span=.03, v=[[t0, 0, 'h'], [nx or 149, 0, 'i'], [(nx or 126) + 24, 1 if nx else 0]]))
            c = [[.85, .9, 1], [1, .78, .25], [.4, 1, .95]][i - 1]; f.pix('ring', (t0, t0 + 26), room=1, at=(0, .3, 0), rot=[0, -90, 0], size=[104], tint=c, dots=220); f.pix('sigil', (t0 - 4, t0 + 30), room=1, at=(0, .25 + .01 * i, 0), rot=[0, -90, 0], size=[15 + 5 * i], tint=c, dots=130, seed=i); f.shake([t0, .9 + .3 * i, 7]); f.sound(t0, 'minecraft:block.beacon.power_select', 1, .7 + .25 * i).sound(t0 + 2, ['minecraft:block.anvil.use', 'minecraft:block.bell.use', 'minecraft:block.amethyst_block.chime'][i - 1], 1.1, .8)
    pb = B.Set(1, 1, 1); pb.put(0, 0, 0, 'cobblestone'); stone = made('berit_pebble', pb); hd = [[0, -.45, .16, .85, 'h'], [30, -.45, .16, .85, 's'], [42, -.42, 1.45, .75, 's'], [150, -.42, 1.5, .75]]
    for s, t0, t1 in (('cobblestone', 0, 44), ('iron_block', 44, 68), ('gold_block', 68, 94), ('diamond_block', 94, 150)): q = B.Set(1, 1, 1); q.put(0, 0, 0, s); f.set(made('berit_' + s, q), at=hd, mid=(.5, .5, .5), size=[[0, .28, 's'], [94, .34]], room=1, on=[t0, t1], rot=[[0, 20, 0, 0, 'h'], [30, 20, 0, 0, 'l'], [150, 620, 80, 0]], out=False)
    PIL = ['iron_block', 'gold_block', 'diamond_block']                # out of the ground, what she needs: arms of the earth
    for i in range(10): a = math.pi * (1 + (i + .5) / 10) ; t = 70 + i * 4; o = B.Set(3, 15, 3); [o.fill(0 if y < 10 else 1, y, 0 if y < 10 else 1, 2 if y < 10 else 1, y, 2 if y < 10 else 1, 'gold_block' if i < 5 else 'diamond_block') for y in range(15)]; m = 'films/berit_arm' + str(i // 5); m in GOT or made('berit_arm' + str(i // 5), o); f.set(m, at=[[t, math.cos(a) * 13, -16, math.sin(a) * 13 - 3, 'b'], [t + 9, math.cos(a) * 13, -1, math.sin(a) * 13 - 3]], mid=(1.5, 0, 1.5), rot=[a * 57, 0, 12 * math.sin(i)], room=1, on=[t, 150], out=False); f.lump(['iron_block', 'gold_block', 'diamond_block'], 'burst', (t, t + 24), room=1, at=(math.cos(a) * 13, .4, math.sin(a) * 13 - 3), n=10, speed=.35, big=.45, spread=.4)
    sq = [(0, 'crouch', 's'), (30, 'crouch', 's'), (44, 'think', 's'), (92, 'think', 's'), (104, 'think', 's'), (142, 'snap', 'h'), (158, 'snap', 's'), (168, 'think', 'l'), (196, 'think')]; f.actor(sq, room=1, on=[0, 150], at=(0, 0, 0)); f.actor(sq, on=[150, 196], at=(0, 0, 0))
    f.post('flash', (149, 158), v=[[149, 0, 'l'], [150, .9, 'o'], [158, 0]], tint=[.85, 1, .98]); f.lump(['diamond_block', 'gold_block', 'iron_block', 'grass_block'], 'wave', (150, 190), at=(0, 0, 0), r=12, r0=1.5, speed=.9, high=.8, dur=12); f.pix('ring', (150, 172), at=[0, .1, 0], rot=[0, -90, 0], size=[40], tint=[.5, 1, .92], dots=150)
    f.cam((0, 1.2, .55, 3.6, -.1, .75, .3, 46, 0, 's'), (28, .7, .6, 3.0, -.15, .72, .4, 44, 0, 's'), (42, -.9, 1.5, 3.2, -.2, 1.5, .3, 46, 0, 's'), (60, -4.0, 3.0, 9.0, 0, 2.5, -4, 66, -3, 's'), (92, 3.5, 5.0, 12.0, 0, 3.5, -6, 70, 3, 's'), (122, 5.0, 3.2, 11.0, 0, 3.5, -5, 68, 0, 's'), (144, -1.0, 1.5, 5.4, 0, 1.6, 0, 54, 0, 's'), (164, -1.0, 1.5, 4.2, 0, 1.5, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 164))])
    f.j['say'] = [44, 88]; return f


def ferdinand():
    """文明遊匠: a dark hillside. A light in it; a whistle; and the road that comes with him lights the whole land."""
    f = Film('ferdinand', 204); world(f); f.base((0, 1), (152, 0)); b = K.Body('ferdinand'); g = np.random.default_rng(14)
    f.pose(ride=join(P(torso=[.10, 0, 0], head=[-.10, 0, 0], arm_l=[-.4, 0, -.45], fore_l=[-.6, 0, 0], leg_r=[-.35, 0, .14], shin_r=[.2, 0, 0], leg_l=[.30, 0, -.12], shin_l=[.15, 0, 0]), b.hand('r', {}, (-6, 33, 5), bend=(-1, 0, 0))), bowing=join(P(torso=[.42, .10, 0], head=[-.20, -.06, 0], arm_l=[.35, 0, -.5], leg_r=[-.2, 0, .05], leg_l=[.2, 0, -.05]), b.hand('r', P(torso=[.42, .10, 0]), (-2, 19, 8), bend=(-1, -.4, 0))), proud=join(P(torso=[-.08, .08, 0], head=[-.10, -.06, .05], arm_l=[.25, 0, -.42], fore_l=[-1.3, 0, 1.1], leg_r=[-.02, 0, .10], leg_l=[.06, 0, -.10]), b.hand('r', {}, (-8, 27, 4), bend=(-1, -.4, 0))))
    W, D = 150, 150; o, hy = land(W, D, 60, 41, 'grass_block', 'dirt', rise=15, base=12, flat=10); x0 = 75
    y, z, x = o.grid(); hill = (z < 34) & (y < 40 - np.abs(x - 75) * .35 - np.maximum(0, z - 18) * 1.0) & (y > 11); o.where(hill, 'stone'); o.where(hill & ~np.roll(hill, -1, 0), 'grass_block'); hole = (np.hypot(x + .5 - 75, (y - 17) * 1.05) < 6.4) & (y > 12) & (z < 60); o.where(hole, None); o.where((np.abs(np.hypot(x + .5 - 75, (y - 17) * 1.05) - 7.2) < .9) & (y > 11) & (z > 24) & (z < 30) & hill, 'stone_bricks')
    for _ in range(120):
        a, c = int(g.integers(5, 145)), int(g.integers(36, 145)); abs(a - 75) > 13 and pine(o, a, hy[c, a] + 1, c, g, False)
    f.set(made('ferdinand_land', o), at=(0, -13, -30), mid=(75, 0, 60), room=1, on=[0, 152], amb=(.17, .22, .38), tint=[[0, 1, 1, 1, 's'], [100, 1.5, 1.4, 1.25]]); f.room(1, sky=dict(top=[.010, .015, .045], low=[[0, .045, .065, .15, 's'], [130, .22, .16, .18]], stars=.9, lights=[dict(what='moon', at=[160, 30], size=11)]), fog=[60, 150])
    # the road lays itself before the engine
    rl = B.Set(7, 2, 110); [rl.fill(0, 0, k, 6, 0, k, 'dark_oak_planks') for k in range(0, 110, 2)]; rl.fill(1, 1, 0, 1, 1, 109, 'iron_block'); rl.fill(5, 1, 0, 5, 1, 109, 'iron_block'); f.set(made('ferdinand_rails', rl), at=(0, -1, -92), mid=(3.5, 0, 0), room=1, on=[20, 152], amb=(.55, .55, .70), move=dict(by='z', n=55, how='fall', amp=9, span=.12, v=[[20, .10, 'l'], [96, 1]]), out=False)
    # the engine, and three carriages
    e = B.Set(7, 11, 20); BK, CU = 'polished_blackstone', 'waxed_cut_copper'; yy, zz, xx = e.grid(); boil = np.hypot(xx - 3, yy - 5) < 2.7; e.where(boil & (zz > 6), BK); e.where(boil & (zz > 6) & (zz % 4 == 2), 'gold_block'); e.where((np.hypot(xx - 3, yy - 5) < 2.7) & (zz == 19), 'netherite_block'); e.put(3, 5, 19, 'sea_lantern'); e.put(3, 6, 19, 'sea_lantern'); e.put(2, 5, 19, 'gold_block'); e.put(4, 5, 19, 'gold_block'); e.fill(0, 2, 0, 6, 2, 19, CU); e.fill(1, 1, 1, 5, 1, 18, 'netherite_block'); e.fill(3, 8, 16, 3, 10, 16, BK); e.fill(2, 10, 15, 4, 10, 17, 'gold_block'); e.fill(3, 8, 11, 3, 8, 12, 'gold_block')
    e.fill(0, 3, 0, 6, 8, 5, 'red_terracotta'); e.fill(1, 3, 1, 5, 8, 5, None); e.fill(0, 9, 0, 6, 9, 6, BK); [e.fill(q, 5, 1, q, 7, 4, None) for q in (0, 6)]; e.put(3, 4, 2, 'lantern'); e.fill(0, 0, 19, 6, 1, 19, 'iron_bars'); e.fill(1, 0, 19, 5, 1, 19, 'red_concrete')
    for s in (0, 6):
        for c in (8, 12, 16): [e.put(s, 1 + a, c + d, 'red_concrete' if a or d else 'gold_block') for a in (-1, 0, 1) for d in (-1, 0, 1)]
        e.fill(s, 1, 8, s, 1, 16, 'iron_block')
    eng = made('ferdinand_engine', e); c = B.Set(7, 9, 15); c.fill(0, 1, 0, 6, 1, 14, CU); c.fill(0, 2, 0, 6, 6, 14, 'blue_terracotta'); c.fill(1, 2, 1, 5, 6, 13, None); c.fill(0, 7, 0, 6, 7, 14, BK); c.fill(1, 8, 1, 5, 8, 13, CU); [c.fill(s, 4, k, s, 5, k + 1, 'yellow_stained_glass') for s in (0, 6) for k in (1, 4, 7, 10, 12)]; [c.put(3, 5, k, 'lantern[hanging=true]') for k in (2, 7, 12)]; [c.fill(s, 0, k, s, 1, k + 1, 'netherite_block') for s in (0, 6) for k in (2, 11)]; car = made('ferdinand_car', c)
    run = [[26, 0, 0, -96, 'i'], [52, 0, 0, -70, 'l'], [92, 0, 0, -19, 'o'], [118, 0, 0, -5.5]]
    f.set(eng, at=run, mid=(3.5, 0, 20), room=1, on=[26, 152], amb=(1.0, .92, .92), lamp=(1.3, 1.0, .6), out=False); [f.set(car, at=[[k[0], k[1], k[2], k[3] - 21 - 16 * i, *k[4:]] for k in run], mid=(3.5, 0, 15), room=1, on=[26, 152], amb=(.85, .85, 1.0), lamp=(1.5, 1.15, .6), out=False) for i in range(4)]
    hd = lambda dz, dy: [[k[0], k[1], k[2] + dy, k[3] + dz, *k[4:]] for k in run]; f.pix('glow', (22, 152), room=1, at=hd(1.8, 5.4), face=True, size=[[22, 1, 's'], [40, 9, 'l'], [84, 6, 's'], [110, 3.2]], tint=[1, .86, .55], other=[1, 1, .9], dots=34, alpha=[[22, 1, 'l'], [80, .9, 's'], [110, .6]]); f.pix('rays', (30, 92), room=1, at=hd(1.7, 5.4), face=True, size=18, tint=[1, .84, .5], dots=80, go=[[30, .1, 'l'], [44, .3, 'l'], [70, .5, 'l'], [92, 1]], alpha=.5)
    for i in range(22): t = 40 + i * 3.6; p = track(run, t); f.lump(['white_wool', 'light_gray_wool', 'white_concrete_powder'], 'burst', (t, t + 26), room=1, at=(0, p[1] + 11, p[2] - 4), n=5, dir=[0, 1, -.4], spread=.25, speed=.22, big=1.5, fall=-.004, spin=.05, tint=[.7, .72, .82])
    # where it has gone by, there is light
    for i in range(20): s = -1 if i % 2 else 1; zz_ = -84 + (i // 2) * 9; t = 36 + (i // 2) * 7; q = B.Set(3, 8, 1); q.fill(1, 0, 0, 1, 6, 0, 'dark_oak_fence'); q.fill(0, 7, 0, 2, 7, 0, 'dark_oak_slab[type=bottom]'); q.put(1, 6, 0, 'lantern[hanging=true]'); q.put(1, 5, 0, 'dark_oak_fence') if False else None; m = 'films/ferdinand_lamp'; m in GOT or made('ferdinand_lamp', q); f.set(m, at=[[t, s * 8, -9, zz_, 'b'], [t + 8, s * 8, -1, zz_]], mid=(1.5, 0, .5), room=1, on=[t, 152], amb=(.32, .34, .46), lamp=(1.4, 1.1, .7), out=False); f.pix('glow', (t + 6, 152), room=1, at=[s * 8, 5.6, zz_], face=True, size=[[t + 6, .5, 'b'], [t + 12, 4.6]], tint=[1, .84, .5], dots=20, alpha=.5)
    for i in range(46): a, c_ = (h_(i, 1) - .5) * 120, -20 - 70 * h_(i, 2); a += 16 * (1 if a > 0 else -1); t = 52 + 60 * h_(i, 3); f.pix('glow', (t, 152), room=1, at=[a, 3 + abs(a) * .10 + 3 * h_(i, 4), c_], face=True, size=[[t, .2, 'b'], [t + 6, 2.4 + 2 * h_(i, 5)]], tint=[1, .78, .40], dots=14)
    sq = [(26, 'ride', 's'), (112, 'ride', 's'), (124, 'proud', 's'), (136, 'proud', 's'), (152, 'bowing', 'h'), (162, 'bowing', 's'), (174, 'proud', 'l'), (204, 'proud')]; f.actor(sq, room=1, on=[40, 152], at=hd(-.9, 2.95) if False else [[k[0], 0, 10.0, k[3] - 14.0, *k[4:]] for k in run], wind=[[40, 1.2, 'l'], [92, 1.0, 's'], [120, .1]], light=[.95, .86, .80]); f.actor(sq, on=[152, 204], at=(0, 0, 0))
    f.shake([40, .5, 30], [70, .8, 30], [96, .9, 14]); f.post('mosaic', (145, 160), v=[[145, 0, 'i'], [152, .85, 'o'], [160, 0]]); f.lump(['white_wool', 'light_gray_wool'], 'burst', (152, 190), at=(0, .4, 0), box=[7, 0, 3], n=44, dir=[0, .6, 0], spread=1, speed=.26, big=.8, fall=-.004, spin=.06)
    f.cam((0, 3.0, 2.0, 12, 0, 3.0, -40, 50, 0, 's'), (28, 2.4, 1.8, 11, 0, 4.0, -60, 44, 0, 's'), (54, 6.0, 1.6, 6, 0, 5.0, -50, 58, -3, 's'), (80, 12.5, 2.2, -4, -1, 5.0, -30, 72, -5, 's'), (100, 13.5, 4.6, 2, -1, 5.0, -16, 68, 0, 's'), (124, 8.6, 10.4, -6, 0, 10.6, -19.5, 52, 0, 's'), (152, 2.6, 11.6, -13.8, 0, 11.5, -19.5, 48, 0, 'h'), (152.01, 1.0, 1.4, 5.6, 0, 1.4, 0, 54, 0, 's'), (170, -.9, 1.5, 4.2, 0, 1.5, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 170))])
    f.j['say'] = [104, 148]; f.sound(24, 'minecraft:entity.ravager.ambient', .5, 1.8).sound(40, 'minecraft:block.piston.extend', 1, .6).sound(56, 'minecraft:entity.wither.ambient', .4, 1.9); [f.sound(t, 'minecraft:block.piston.contract', .8, .7 + .3 * (i % 2)) for i, t in enumerate(range(44, 112, 5))]; f.sound(116, 'minecraft:block.fire.extinguish', 1.2, .5); return f


ALL = dict(mary_sue=mary_sue, arcana=arcana, berit=berit, ferdinand=ferdinand)
if __name__ == '__main__':
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', len(f.j['things']), 'things')
