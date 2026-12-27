"""films_f.py: each by his own text. 獄華, メルリヌス, 淵煌, バハムート."""
from kit import *
from films_a import world
from films_b import h_, named, strides, calm
import bodykit as K


def dyed(o, f):
    """The same blocks, each become another (f: short name -> short name)."""
    q = B.Set(o.w, o.h, o.d); q.at = o.at.copy(); q.pal = [None]; m = [0]
    for n in o.pal[1:]: i = q.s(f(n.split(':', 1)[1] if ':' in n else n)); m.append(i)
    q.at = np.array(m, np.int32)[o.at]; return q


def gokuka():
    """世界を蝕む呪い: a house of glass at night, where he keeps the flowers that no hand of his may touch. He has touched one. It goes out from there, in rings, through the glass and over the land; and all it goes over blooms red, and falls."""
    f = Film('gokuka', 204); world(f); f.base((0, 1), (146, 0)); b = K.Body('gokuka'); g = np.random.default_rng(3)
    f.pose(gaze=join(P(torso=[.10, .06, 0], head=[.22, -.06, 0], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), b.hand('l', b.hand('r', {}, (-3.4, 15, 5.5), bend=(-1, -.4, 0)), (2.6, 15.5, 5.5), bend=(1, -.4, 0))), reach=join(P(torso=[.16, .16, 0], head=[.24, -.12, 0], leg_r=[-.10, 0, .04], leg_l=[.12, 0, -.04], arm_l=[.10, 0, -.12]), b.hand('r', P(torso=[.16, .16, 0]), (-2.6, 18.0, 9.5), bend=(-1, -.5, 0))),
        regret2=join(P(torso=[-.04, 0, 0], head=[.04, .06, .04], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), b.hand('l', b.hand('r', {}, (-1.8, 19.5, 5.5), bend=(-1, -.7, 0)), (1.8, 18.2, 5.2), bend=(1, -.7, 0))), regret=join(P(torso=[-.06, 0, 0], head=[.28, .10, .05], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), b.hand('l', b.hand('r', {}, (-1.8, 20.5, 5.5), bend=(-1, -.7, 0)), (1.8, 19.2, 5.2), bend=(1, -.7, 0))), open_=join(P(torso=[-.05, 0, 0], head=[-.08, 0, 0], arm_r=[-.25, 0, .75], fore_r=[-.45, 0, 0], arm_l=[-.25, 0, -.75], fore_l=[-.45, 0, 0], leg_r=[-.03, 0, .05], leg_l=[.06, 0, -.05])))
    # the house of glass, and what grows in it
    W, H, D = 27, 17, 33; o = B.Set(W, H, D); y, z, x = o.grid(); roof = 9 + (6.5 - np.abs(x - 13) * .55); shell = ((x == 0) | (x == W - 1) | (z == 0)) & (y <= 9) | (np.abs(y - roof) < .56) & (y > 8); rib = (z % 8 == 0) | ((y == 9) & ((x == 0) | (x == W - 1))) | ((x == 13) & (y > 14)); o.where(shell & (y < roof + .6), 'glass'); o.where(shell & rib & (y < roof + .6), 'waxed_oxidized_cut_copper'); o.where((y == 0), 'moss_block'); o.where((y == 0) & (np.abs(x - 13) < 3), 'polished_diorite'); o.where((y == 0) & ((np.abs(x - 13) == 3)), 'smooth_quartz')
    for i, (cx, cz) in enumerate(((5, 5), (21, 7), (4, 15), (22, 17), (6, 25), (21, 27))): tree(o, cx, 1, cz, ['cherry_log', 'birch_log', 'oak_log'][i % 3], ['azalea_leaves', 'cherry_leaves', 'flowering_azalea_leaves'][i % 3], g)
    FL = ['blue_orchid', 'white_tulip', 'pink_tulip', 'allium', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley']
    for _ in range(260):
        a, c = int(g.integers(1, W - 1)), int(g.integers(1, D)); abs(a - 13) > 3 and o.at[1, c, a] == 0 and o.put(a, 1, c, FL[int(g.integers(0, 7))])
    [o.put(13 + s * 3, 1, c, 'smooth_quartz') or o.put(13 + s * 3, 2, c, 'lantern') for s in (-1, 1) for c in range(2, 33, 6)]
    # the same again, in red
    q = dyed(o, lambda n: 'red_stained_glass' if n == 'glass' else 'crimson_nylium' if n == 'moss_block' else 'nether_wart_block' if '_leaves' in n else 'crimson_stem' if '_log' in n else 'shroomlight' if 'lantern' in n else 'red_nether_bricks' if n == 'polished_diorite' else 'polished_blackstone' if n in ('smooth_quartz', 'waxed_oxidized_cut_copper') else 'crimson_roots' if n in FL else n)
    A, R_ = made('gokuka_house', o), made('gokuka_red', q); M_ = (13.5, 1, 17); G0, G1 = (.40, .48, .70), (.95, .72, .72); v = [[0, 0, 'h'], [54, 0, 'i'], [82, 1]]
    f.set(A, at=(0, 0, 0), mid=M_, room=1, on=[0, 84], amb=G0, lamp=(1.0, .80, .50), out=False, move=dict(by='r', n=24, how='gone', span=.04, v=v)); f.set(R_, at=(0, 0, 0), mid=M_, room=1, on=[54, 146], amb=G1, lamp=(1.3, .55, .35), out=False, move=dict(by='r', n=24, how='fall', amp=.7, span=.12, v=[[54, 0, 'i'], [84, 1]]))
    # and the land outside, green under the moon; then all of it flowers of red
    L, hy = land(150, 150, 40, 21, 'grass_block', 'dirt', rise=9, base=8, flat=17)
    for _ in range(90):
        a, c = int(g.integers(4, 146)), int(g.integers(4, 146)); (abs(a - 75) > 19 or c < 48) and tree(L, a, hy[c, a] + 1, c, 'oak_log', 'oak_leaves', g, 1)
    Lr = dyed(L, lambda n: 'crimson_nylium' if n == 'grass_block' else 'netherrack' if n == 'dirt' else 'crimson_stem' if '_log' in n else 'nether_wart_block' if '_leaves' in n else n)
    for _ in range(1500): a, c = int(g.integers(2, 148)), int(g.integers(2, 148)); hh = hy[c, a] + 1; Lr.at[hh, c, a] == 0 and Lr.put(a, hh, c, ['poppy', 'red_tulip', 'crimson_roots', 'crimson_fungus'][int(g.integers(0, 4))])
    for m, S_, how, t0, t1, vv, amb in (('gokuka_land', L, 'gone', 0, 130, [[0, 0, 'h'], [82, 0, 'i'], [124, 1]], (.22, .30, .46)), ('gokuka_wild', Lr, 'fall', 82, 146, [[82, .10, 'i'], [126, 1]], (.92, .66, .70))): f.set(made(m, S_), at=(0, -9.02, -2), mid=(75, 0, 90), room=1, on=[t0, t1], amb=amb, out=False, move=dict(by='r', n=48, how=how, span=.04 if how == 'gone' else .1, amp=1.6, v=vv))
    f.room(1, sky=dict(top=[[0, .02, .03, .10, 's'], [84, .06, .015, .05, 's'], [126, .30, .02, .06]], low=[[0, .08, .11, .26, 's'], [84, .22, .05, .10, 's'], [126, .85, .22, .20]], stars=[[0, .8, 's'], [120, .2]], lights=[dict(what='moon', at=[176, 24], size=17, tint=[[0, 1, 1, 1, 's'], [84, 1, .55, .5]])]), fog=[60, 150])
    # the one flower, in its glass, at his hand
    fl = B.Set(1, 1, 1); fl.put(0, 0, 0, 'white_tulip'); f.set(made('gokuka_flower', fl), at=(-.30, 1.0, 1.05), mid=(.5, 0, .5), size=.62, room=1, on=[0, 54], out=False, amb=(1, 1, 1.05)); fr = B.Set(1, 1, 1); fr.put(0, 0, 0, 'poppy'); f.set(made('gokuka_flower2', fr), at=(-.30, 1.0, 1.05), mid=(.5, 0, .5), room=1, on=[54, 92], size=[[54, .62, 'b'], [62, .95, 'l'], [86, .9, 'i'], [92, .1]], out=False); st = B.Set(3, 2, 3); st.fill(0, 1, 0, 2, 1, 2, 'smooth_quartz_slab[type=top]'); st.put(1, 0, 1, 'quartz_pillar'); f.set(made('gokuka_stand', st), at=(-.30, 0, 1.05), mid=(1.5, 0, 1.5), size=.5, room=1, on=[0, 146], out=False, amb=(.6, .66, .85))
    f.pix('ring', (54, 74), room=1, at=(-.30, 1.25, 1.05), rot=[0, -90, 0], size=[24], tint=[1, .22, .20], dots=110); f.pix('star', (52, 66), room=1, at=(-.30, 1.3, 1.05), face=True, size=1.8, tint=[1, .35, .30], dots=30)
    for i in range(26): t = 54 + i * 4; a = h_(i, 1) * 6.28; r = 3 + i * 1.5; f.lump(['red_concrete', 'crimson_nylium', 'pink_concrete', 'red_wool'], 'burst', (t, t + 34), room=1, at=(math.cos(a) * r, .6 + 3 * h_(i, 2), math.sin(a) * r * .8 - 4), n=9, spread=.9, speed=.16, big=.20, fall=.002, spin=.3)
    f.lump(['red_concrete', 'pink_concrete', 'red_wool'], 'rain', (84, 146), room=1, at=(0, 13, -8), box=[34, 6, 30], n=170, speed=.09, big=.22, spin=.25, life=60)
    sq = [(0, 'gaze', 's'), (30, 'gaze', 's'), (50, 'reach', 'h'), (62, 'reach', 's'), (78, 'regret', 's'), (112, 'regret', 's'), (130, 'open_', 'h'), (156, 'open_', 's'), (172, 'regret2', 'l'), (204, 'regret2')]; f.actor(sq, room=1, on=[0, 146], at=(0, 0, 0), light=[[0, 1.0, 1.0, 1.15, 's'], [54, 1.05, 1.0, 1.1, 's'], [80, 1.35, 1.1, 1.1]], wind=[[54, .05, 's'], [86, .5, 's'], [146, .4]]); f.actor(sq, on=[146, 204], at=(0, 0, 0), wind=[[146, .5, 's'], [180, .05]])
    f.base((0, 1), (146, 0)); f.post('flash', (140, 154), v=[[140, 0, 'i'], [146, 1, 'o'], [154, 0]], tint=[.86, .10, .12]); f.lump(['red_concrete', 'pink_concrete', 'red_wool'], 'burst', (146, 204), at=(0, 1.4, -.5), n=80, dir=[0, .5, .3], spread=1, speed=.24, big=.20, fall=.0035, spin=.3); f.lump(['red_concrete', 'pink_concrete'], 'rain', (146, 204), at=(0, 6, -1), box=[12, 3, 8], n=46, speed=.05, big=.15, spin=.25, life=70)
    f.cam((0, -2.4, 1.9, 5.6, 0, 1.35, 0, 50, 0, 's'), (34, -1.5, 1.75, 3.4, -.15, 1.35, .4, 44, 0, 's'), (54, -1.2, 1.7, 3.0, -.2, 1.35, .5, 42, 0, 's'), (74, 0, 1.7, 6.4, 0, 2.0, -3, 66, 0, 's'), (92, 0, 3.4, 12.5, 0, 3.6, -8, 72, 0, 's'), (124, 0, 15.5, 31, 0, 3.5, -16, 66, 0, 'i'), (146, 0, 9, 13, 0, 2, 0, 60, 0, 'h'), (146.01, .6, 1.5, 6.2, 0, 1.4, 0, 56, 0, 's'), (168, -1.0, 1.5, 4.3, 0, 1.5, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 168))])
    f.j['say'] = [92, 136]; f.sound(4, 'minecraft:block.amethyst_block.chime', .7, .7).sound(54, 'minecraft:block.glass.break', .7, .6).sound(56, 'minecraft:entity.warden.heartbeat', 1.4, .6).sound(82, 'minecraft:block.nether_wart.break', 1.2, .5).sound(84, 'minecraft:entity.wither.ambient', .5, .5).sound(146, 'minecraft:block.bell.resonate', 1, .6); return f


def merlinus():
    """魔導の探究者: a round room lined with books to the top, and a small person in the middle of it who has just had an idea. The books come out; what stood in them is written on the air; and a wall is not in the way of an idea."""
    f = Film('merlinus', 200); world(f); f.base((0, 1), (144, 0)); b = K.Body('merlinus'); g = np.random.default_rng(9)
    f.pose(read=join(P(torso=[.10, 0, 0], head=[.34, 0, 0], leg_r=[-.03, 0, .05], leg_l=[.05, 0, -.05]), b.hand('l', b.hand('r', {}, (-2.0, 16.5, 6), bend=(-1, -.7, 0)), (2.0, 16.5, 6), bend=(1, -.7, 0))), idea=join(P(torso=[-.05, -.10, 0], head=[-.18, .08, .06], arm_l=[.10, 0, -.20], fore_l=[-.4, 0, 0], leg_r=[-.03, 0, .05], leg_l=[.05, 0, -.05]), b.hand('r', {}, (-5, 31, 4), bend=(-1, -.2, 0))),
        spin=join(P(torso=[-.05, .30, 0], head=[-.10, -.2, 0], leg_r=[.10, 0, .10], leg_l=[-.15, 0, -.10]), b.hand('l', b.hand('r', {}, (-9, 23, 4), bend=(-1, -.3, 0)), (9, 23, 4), bend=(1, -.3, 0))), push=join(P(torso=[.12, .10, 0], head=[-.02, -.06, 0], leg_r=[.30, 0, .08], leg_l=[-.45, 0, -.08], shin_l=[.35, 0, 0], arm_l=[.2, 0, -.4]), b.hand('r', P(torso=[.12, .10, 0]), (-1.5, 22, 12), bend=(-1, -.2, 0))))
    R, H = 15, 40; o = B.Set(2 * R + 3, H, 2 * R + 3); y, z, x = o.grid(); c = R + 1; r = np.hypot(x - c, z - c); a = np.arctan2(z - c, x - c); wall = (r > R - .6) & (r <= R + .9); sec = ((a + math.pi) / (2 * math.pi) * 16) % 1; o.where(wall, 'bookshelf'); o.where(wall & ((sec < .13) | (y % 9 == 8)), 'dark_oak_planks'); o.where(wall & (sec < .13) & (y % 9 == 4), 'gold_block'); o.where((r <= R) & (y == 0), 'dark_oak_planks'); o.where((r <= R) & (y == 0) & ((x // 2 + z // 2) % 2 == 0), 'spruce_planks'); o.where((np.abs(r - 9.5) < .6) & (y == 0), 'gold_block'); gal = (r > R - 3) & (r < R) & (y % 9 == 8); o.where(gal, 'spruce_planks'); o.where((np.abs(r - R + 3) < .5) & (y % 9 == 0) & (y > 8), 'spruce_fence'); o.where((np.abs(r - R + 3.4) < .5) & (y % 9 == 7) & (sec < .2), 'lantern[hanging=true]'); o.where((r > R - 1.6) & (r < R - .5) & (y % 9 in (1,) if False else (y % 9 == 1)) & (sec > .45) & (sec < .55), 'lantern'); o.where(wall & (y > 30) & (sec > .3) & (sec < .8), 'light_blue_stained_glass')
    lib = made('merlinus_library', o); f.room(1, sky=dict(top=[.05, .06, .14], low=[.16, .12, .20], stars=.6), fog=[60, 140]); V = [[0, 0, 'h'], [112, 0, 'i'], [142, 1]]
    f.set(lib, at=(0, -1, 0), mid=(c + .5, 0, c + .5), room=1, on=[0, 144], amb=(.60, .54, .56), lamp=(1.4, 1.0, .55), out=False, move=dict(by='c4', how='out', amp=13, v=V), rot=[[0, 0, 0, 0, 's'], [144, 22, 0, 0]])
    # books: a hundred and more out of the shelves, round him; what was in them stands on the air as light
    BK = [('blue_concrete', 'a'), ('red_concrete', 'b'), ('green_concrete', 'c'), ('purple_concrete', 'd')]
    for n, k in BK: q = B.Set(4, 5, 2); q.fill(0, 0, 0, 3, 4, 1, n); q.fill(1, 0, 0, 3, 4, 0, 'white_concrete'); q.fill(0, 0, 0, 0, 4, 1, n); made('merlinus_book_' + k, q)
    for i in range(44):
        a0, h0, r1 = h_(i, 1) * 6.283, 1 + 22 * h_(i, 2), 3.4 + 6.5 * h_(i, 3); t0 = 34 + 30 * h_(i, 4); hh = .8 + h0 * .55; tr = [[t0, 14 * math.cos(a0), h0, 14 * math.sin(a0), 'o']]; ro = [[t0, -math.degrees(a0) + 90, 0, 0, 's']]; w = 1 if i % 2 else 1
        for j in range(1, 13): t = t0 + 8 + j * 7; aa = a0 + j * .42; k = 14 + (r1 - 14) * min(1, j / 3); tr.append([t, k * math.cos(aa), hh + .5 * math.sin(j * 1.1 + i), k * math.sin(aa), 'c']); ro.append([t, -math.degrees(aa) + 90 + 12 * math.sin(j), 14 * math.sin(j * .9 + i), 0, 's'])
        f.set('films/merlinus_book_' + BK[i % 4][1], at=tr, mid=(2, 2.5, 1), rot=ro, size=.24, room=1, on=[t0, 144], amb=(.95, .92, .92), out=False)
    for i, (t, s, y_, dt) in enumerate(((58, 7, .1, 120), (68, 11, 5.0, 150), (78, 15, 10.5, 170), (88, 20, 17, 190))): f.pix('sigil', (t, 144), room=1, at=(0, y_ - .9 if i == 0 else y_, 0), rot=[[t, 0, -90, 0, 'l'], [144, 0, -90, 120 * (1 if i % 2 else -1)]], size=[[t, .5, 'o'], [t + 12, s]], tint=[[.55, .78, 1], [1, .84, .5], [.75, .62, 1], [.55, 1, .86]][i], dots=dt, seed=i); f.sound(t, 'minecraft:block.enchantment_table.use', .9, .8 + .15 * i)
    f.pix('beam', (92, 144), room=1, at=(0, 0, 0), size=[[92, .1, 40, 'o'], [100, 1.4, 40]], tint=[.7, .86, 1], dots=60, alpha=.55)
    # the wand's one push: the wall of books goes out in blocks, and there is the world
    f.shake([112, 1.4, 16]); f.pix('ring', (112, 134), room=1, at=(0, 1.3, .6), size=[44], tint=[.7, .88, 1], dots=140); f.post('blur', (132, 150), v=[[132, 0, 'i'], [144, .28, 'o'], [150, 0]]); f.post('flash', (138, 152), v=[[138, 0, 'i'], [144, .9, 'o'], [152, 0]], tint=[.86, .93, 1])
    sq = [(0, 'read', 's'), (28, 'read', 'b'), (38, 'idea', 's'), (60, 'spin', 's'), (96, 'spin', 's'), (106, 'idea', 'i'), (112, 'push', 'h'), (134, 'push', 's'), (150, 'idea', 's'), (170, 'read', 'l'), (200, 'read')]; ro = [[0, 0, 0, 0, 'h'], [58, 0, 0, 0, 's'], [104, 720, 0, 0]]
    f.actor(sq, room=1, on=[0, 144], at=[[0, 0, 0, 0, 's'], [56, 0, 0, 0, 's'], [72, 0, .9, 0, 's'], [100, 0, .9, 0, 's'], [110, 0, 0, 0]], rot=ro, bare=[[0, -1, 'h'], [34, 1, 'h']], wind=[[56, .1, 's'], [80, .8, 's'], [104, .3, 's'], [114, 1.0, 's'], [144, .3]], light=[1, .95, .95]); f.actor(sq, on=[144, 200], at=(0, 0, 0), bare=1)
    f.lump(['bookshelf', 'dark_oak_planks', 'spruce_planks'], 'burst', (144, 190), at=(0, 1.2, -3), n=60, dir=[0, .5, .2], spread=1, speed=.36, big=.42, fall=.016, spin=.4); f.pix('sigil', (146, 196), at=[0, .06, 0], rot=[[146, 0, -90, 0, 'l'], [196, 0, -90, 60]], size=[[146, .5, 'b'], [156, 4.6]], tint=[.6, .82, 1], dots=110)
    for i in range(6): a0 = i / 6 * 6.283; f.set('films/merlinus_book_' + BK[i % 4][1], at=[[144 + j * 7, 1.9 * math.cos(a0 + j * .35), 1.0 + .35 * math.sin(i * 2 + j), 1.9 * math.sin(a0 + j * .35) - 1.6, 'c'] for j in range(9)], mid=(2, 2.5, 1), rot=[[144, i * 60, 0, 0, 'l'], [200, i * 60 + 160, 10, 0]], size=.12, on=[144, 200], out=False)
    f.cam((0, 0, 1.5, 3.4, 0, 1.0, 0, 48, 0, 's'), (30, .3, 1.4, 2.9, 0, 1.05, 0, 46, 0, 's'), (52, 1.6, 1.4, 6.0, 0, 2.6, 0, 62, 0, 's'), (80, 6.8, 3.4, 7.2, 0, 4.4, 0, 74, 3, 's'), (100, 0, 1.2, 8.6, 0, 5.2, 0, 74, 0, 's'), (111, -.6, 1.0, 3.4, 0, 1.2, 0, 52, 0, 'o'), (120, -.9, 1.6, 9.0, 0, 3.0, 0, 72, 0, 's'), (144, 0, 1.8, 7.4, 0, 1.6, 0, 62, 0, 's'), (166, -.7, 1.15, 3.6, 0, 1.05, 0, 46, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 166, y=1.05, look=1.12, z=2.7))])
    f.j['say'] = [36, 80]; f.sound(20, 'minecraft:item.book.page_turn', 1, .9).sound(36, 'minecraft:entity.experience_orb.pickup', .8, 1.6).sound(112, 'minecraft:entity.generic.explode', 1.0, 1.1); return f


SEA = ['light_blue_stained_glass', 'blue_stained_glass', 'ice']
def enkou():
    """深淵の主: the place goes under. Down there where no light is, one light; then many, in a row, and the row does not end. It is looking at us."""
    f = Film('enkou', 214); world(f); f.base((0, 1), (152, 0))
    k = lambda jaw=0, tail=0, up=0, fin=0, bend=0: P(jaw=[jaw, 0, 0], tail1=[up, tail, 0], tail2=[up, tail * 1.3, 0], tail3=[up * .6, tail * 1.4, 0], tail4=[0, tail * 1.5, 0], fin_r=[0, 0, fin], fin_l=[0, 0, -fin], head=[-up, -bend, 0])
    f.pose(sw_a=k(-.36, .22, 0, .25), sw_b=k(-.30, -.22, 0, -.25), curl=k(-.2, .30, .10, .2, .35), gape=k(.55, .12, 0, .5), leap=k(.10, .06, -.16, .6), float_=k(-.34, .14, .05, .2))
    T = [[0, .78, .95, 1.05, 'i'], [40, .16, .30, .46, 's'], [60, .03, .055, .10]]; f.room(1, sky=dict(top=[[0, .16, .46, .66, 'i'], [40, .02, .10, .20, 's'], [60, .002, .008, .02, 's'], [104, .002, .008, .02, 's'], [116, .02, .14, .22]], low=[[0, .12, .38, .56, 'i'], [40, .012, .07, .14, 's'], [60, .001, .006, .016, 's'], [104, .001, .006, .016, 's'], [116, .015, .11, .18]], under=[[0, .06, .20, .34, 'i'], [60, 0, .004, .01, 's'], [104, 0, .004, .01, 's'], [116, .01, .06, .11]]), fog=[4, 92])
    f.set('land', at=[[0, 0, 0, 0, 'i'], [40, 0, 17, 0, 's'], [60, 0, 34, 0]], room=1, on=[0, 60], tint=T)                    # we go down: the land goes up past us
    f.lump(['light_blue_stained_glass', 'white_stained_glass'], 'rain', (0, 152), room=1, at=(0, -7, 0), box=[26, 4, 26], n=170, speed=-.26, big=.26, spin=.05, life=70, tint=[[0, 1, 1, 1, 's'], [58, .3, .5, .6]])
    # the bottom of the sea, seen when it lights itself
    o, hy = land(130, 130, 40, 31, 'dead_bubble_coral_block', 'deepslate', rise=11, base=4, flat=8); g = np.random.default_rng(4); y, z, x = o.grid(); n = noise(130, 130, 7, 5); o.where((y == hy[z, x]) & (n[z, x] > .62), 'prismarine')
    for _ in range(120):
        a, c = int(g.integers(4, 126)), int(g.integers(4, 126)); q = hy[c, a] + 1; kind = int(g.integers(0, 4))
        if kind == 0: [o.put(a, q + i, c, 'dark_prismarine') for i in range(int(g.integers(3, 14)))]
        elif kind == 1: [o.put(a + dx, q + i, c + dz, 'tube_coral_block') for i in range(3) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if abs(dx) + abs(dz) <= 2 - i]
        else: o.put(a, q, c, ['brain_coral_block', 'sea_lantern', 'fire_coral_block', 'prismarine_bricks'][int(g.integers(0, 4))])
    f.set(made('enkou_deep', o), at=(0, -14, 0), mid=(65, 0, 65), room=1, on=[58, 152], amb=(1, 1, 1), lamp=(.5, 1, 1), tint=[[58, .02, .05, .08, 'h'], [104, .02, .05, .08, 'o'], [116, .22, .52, .62, 's'], [152, .20, .46, .58]])
    # it goes by, near, in the dark: only its lights; and it comes round, and there is its eye
    S_ = 3.2; way = [[56, 46, 2, -9, 'l'], [92, -30, 0, -9, 'c'], [101, -34, -2, -44, 'c'], [109, -14, -4, -66, 'c'], [118, 4, -5, -52, 's'], [136, 0, -6, -50, 'i'], [152, 0, -9, 2]]; yaw = [[56, -90, 0, 0, 'l'], [90, -90, 0, 0, 's'], [102, 60, 0, 0, 's'], [114, 52, 0, 0, 's'], [128, 38, 0, 0, 's'], [139, 0, 0, 0]]
    L_ = [[56, .035, .06, .09, 'h'], [104, .035, .06, .09, 'o'], [116, .75, 1.15, 1.25, 's'], [152, .8, 1.1, 1.15]]
    f.actor([(56, 'sw_a', 's'), (66, 'sw_b', 's'), (76, 'sw_a', 's'), (86, 'sw_b', 's'), (98, 'curl', 's'), (114, 'sw_a', 's'), (130, 'sw_b', 's'), (138, 'sw_a', 'i'), (148, 'gape', 'h')], room=1, on=[56, 152], at=way, rot=yaw, size=S_, light=L_)
    at_ = lambda t, d, up, side=0: (lambda p, w: [p[0] + math.sin(math.radians(w)) * d + math.cos(math.radians(w)) * side, p[1] + up, p[2] + math.cos(math.radians(w)) * d - math.sin(math.radians(w)) * side])(track(way, t), track(yaw, t)[0])
    for i in range(22):
        d = 16 - i * 2.3; f.pix('glow', (56, 104), room=1, at=[[t, *at_(t, d, 5.0 + .9 * math.sin(i), 1.8 if i % 2 else -1.8), 'l'] for t in range(56, 105, 4)], face=True, size=1.7 if i else 2.6, tint=[.35, 1, .92] if i % 3 else [.55, .75, 1], other=[1, 1, 1], dots=12)
    eye = lambda t: at_(t, 9.6, 7.2)
    f.pix('glow', (40, 64), room=1, at=[[40, 3, 1, -30, 's'], [64, 16, 2, -14]], face=True, size=[[40, .2, 'o'], [50, 1.4]], tint=[.4, 1, .95], other=[1, 1, 1], dots=12)
    [f.pix('ring', (t, t + 26), room=1, at=(0, 6, -36), size=[96], tint=[.35, .95, 1], dots=150) for t in (104, 110)]; f.shake([104, 1.8, 14], [138, 1.4, 14]); f.sound(104, 'minecraft:entity.elder_guardian.curse', 1.0, .5).sound(60, 'minecraft:ambient.underwater.loop.additions.rare', 1.2, .7).sound(4, 'minecraft:ambient.underwater.enter', 1.2, .6).sound(138, 'minecraft:entity.warden.roar', 1.0, .5)
    f.post('dark', (142, 164), v=[[142, 0, 'i'], [151, 1, 'h'], [153, 1, 'o'], [164, 0]]) ; W_ = SEA
    # and up, out of the ground as if that were water
    f.actor([(152, 'leap', 's'), (172, 'leap', 's'), (190, 'float_', 'l'), (214, 'float_')], on=[152, 214], at=[[152, 0, -11, -3, 'o'], [168, 0, 5.4, -1, 's'], [182, 0, 1.4, 0, 's'], [214, 0, 1.6, 0]], rot=[[152, 0, -62, 0, 's'], [168, 0, -18, 0, 's'], [182, 0, 0, 0]])
    f.lump(W_ + ['white_stained_glass'], 'burst', (152, 206), at=(0, .3, 0), box=[7, 0, 7], n=120, dir=[0, 1, 0], spread=.45, speed=.62, big=.42, fall=.022, spin=.3); f.lump(['light_blue_stained_glass', 'blue_stained_glass'], 'wave', (152, 190), at=(0, 0, 0), r=17, r0=1, speed=.9, high=1.8, dur=16); f.pix('ring', (152, 178), at=[0, .15, 0], rot=[0, -90, 0], size=[52], tint=[.45, .95, 1], dots=150); f.shake([152, 2.2, 14])
    f.lump(['light_blue_stained_glass'], 'rain', (158, 214), at=(0, 13, 0), box=[28, 3, 24], n=130, speed=.5, big=.14, spin=0, life=34)
    f.cam((0, 0, 2, 9, 0, 1.6, 0, 62, 0, 's'), (40, 0, 2.6, 9, 0, 1, -6, 62, 4, 's'), (58, 0, 3, 10, 0, 3, -9, 66, 0, 's'), (92, 2, 4, 9, -3, 4, -12, 66, 0, 's'), (104, 5, 2.4, 6, 0, 6, -40, 66, 0, 's'), (134, 2, 1.4, 5, 0, 5, -36, 62, 0, 'i'), (152, 0, .6, 7, 0, 3, -10, 80, 0, 'h'), (152.01, 5.0, 1.4, 15, 0, 5, 0, 66, 0, 's'), (176, 6, 2.4, 14, 0, 3.8, 0, 62, 0, 's'), (184, 6.4, 2.4, 12.0, -1.6, 3.6, 0, 60, 0, 'h'), (184.01, -5.6, 2.2, 13.2, -3.4, 3.6, 0, 58, 0, 's'), (214, -5.0, 2.2, 12.6, -3.4, 3.6, 0, 57, 0))
    f.j['name'] = 184; f.j['say'] = [104, 144]; return f


def bahamut():
    """蒼海の聖龍鯨: the sun goes out. It is not a cloud. It sings, and rain goes up."""
    f = Film('bahamut', 220); world(f); f.base((0, 1), (158, 0)); g = np.random.default_rng(6)
    k = lambda up=0, fin=0, jaw=0: P(tail1=[up, 0, 0], tail2=[up * 1.3, 0, 0], tail3=[up * 1.5, 0, 0], fin_r=[0, 0, fin], fin_l=[0, 0, -fin], jaw=[jaw, 0, 0], head=[-up * .4, 0, 0]); f.pose(up_=k(.16, -.30), down=k(-.16, .34), sing=k(-.08, .10, .22), rest_=k(.04, -.05))
    V = [[0, 1, 1, 1, 's'], [26, 1, 1, 1, 's'], [46, .34, .42, .60, 's'], [96, .30, .40, .60, 's'], [124, .92, 1.0, 1.05]]
    f.set('land', at=(0, 0, 0), room=1, on=[0, 158], tint=V); f.room(1, sky=dict(top=[[0, .36, .56, .95, 's'], [30, .30, .50, .88, 's'], [50, .08, .18, .40, 's'], [100, .08, .20, .44, 's'], [128, .20, .52, .86]], low=[[0, .68, .80, .98, 's'], [50, .26, .44, .66, 's'], [100, .24, .46, .68, 's'], [128, .70, .92, .98]], lights=[dict(what='sun', at=[180, 48], size=[[0, 17, 's'], [24, 17, 's'], [40, 0, 'h'], [104, 0, 's'], [126, 17]])]), fog=[60, 150])
    beat = [(t, 'up_' if i % 2 else 'down', 's') for i, t in enumerate(range(0, 96, 16))] + [(100, 'sing', 's'), (128, 'sing', 's'), (144, 'rest_', 's'), (158, 'down', 'h')]
    f.actor(beat, room=1, on=[14, 158], at=[[14, 6, 38, -96, 'l'], [72, 2, 25, -30, 'o'], [98, 0, 21, -17, 's'], [130, 0, 21, -13, 's'], [158, 0, 36, 34]], rot=[[14, 0, 4, 0, 's'], [98, 0, 0, 0]], size=2.3, light=[[14, .80, .88, 1.0, 's'], [60, .34, .44, .66, 's'], [98, .36, .48, .72, 's'], [122, .95, 1.05, 1.15]])
    # drops go up from the grass to it, and hang; and when it has sung they come down as light
    f.lump(['light_blue_stained_glass', 'blue_stained_glass'], 'rain', (52, 150), room=1, at=(0, -1, -6), box=[44, 1, 44], n=420, speed=-.30, big=.17, spin=0, life=64)
    [f.pix('ring', (t, t + 40), room=1, at=(0, 23, 8), rot=[0, -90, 0], size=[120], tint=[.45, .95, 1], dots=190, alpha=.8) for t in (98, 106, 114, 122)]; [f.pix('ring', (t + 8, t + 40), room=1, at=(0, .3, 0), rot=[0, -90, 0], size=[90], tint=[.5, 1, .95], dots=170) for t in (100, 116)]
    # where the ring has been, flowers of the sea stand in the grass
    for i in range(34): a, r = h_(i, 1) * 6.283, 3 + 18 * h_(i, 2); t = 108 + r * .9; x, z = math.cos(a) * r, math.sin(a) * r - 3; q = B.Set(1, 3, 1); c = ['tube', 'brain', 'bubble', 'fire', 'horn'][i % 5]; q.put(0, 0, 0, c + '_coral_block'); i % 2 and q.put(0, 1, 0, c + '_coral_block'); m = f'films/bahamut_coral{i % 10}'; m in GOT or made(f'bahamut_coral{i % 10}', q); f.set(m, at=[[t, x, -2, z, 'b'], [t + 10, x, 0, z]], mid=(.5, 0, .5), room=1, on=[t, 158], out=False, amb=(1.05, 1.05, 1.05))
    f.shake([40, .5, 40], [98, 1.2, 44]); f.sound(98, 'minecraft:entity.elder_guardian.ambient', 1.3, .5).sound(100, 'minecraft:block.beacon.ambient', 1.5, .5).sound(112, 'minecraft:entity.dolphin.ambient_water', 1.2, .5).sound(30, 'minecraft:entity.phantom.flap', 1.2, .5)
    f.post('flash', (150, 168), v=[[150, 0, 'i'], [158, 1, 'o'], [168, 0]], tint=[.80, .97, 1])
    f.actor([(158, 'down', 's'), (170, 'up_', 's'), (184, 'down', 's'), (202, 'rest_', 'l'), (220, 'rest_')], on=[158, 220], at=[[158, 0, 22, -26, 'o'], [186, 0, 2.6, 0, 's'], [220, 0, 2.8, 0]], rot=[[158, 0, 34, 0, 's'], [186, 0, 0, 0]])
    f.lump(['light_blue_stained_glass', 'blue_stained_glass', 'white_stained_glass'], 'rain', (158, 220), at=(0, 16, 0), box=[34, 4, 30], n=170, speed=.32, big=.15, spin=0, life=50); f.pix('ring', (184, 208), at=[0, .15, 0], rot=[0, -90, 0], size=[60], tint=[.5, .97, 1], dots=160); f.lump('ground', 'wave', (184, 212), at=(0, 0, 0), r=16, r0=2, speed=.9, high=.7, dur=12); f.shake([184, 1.2, 10])
    f.cam((0, 0, 1.8, 7, 0, 2.6, -8, 62, 0, 's'), (26, 0, 1.5, 6, 0, 14, -26, 66, 0, 's'), (60, 0, 1.2, 4, 0, 19, -14, 80, 0, 's'), (92, 16, 1.4, 26, 0, 17, 2, 74, -4, 's'), (124, 22, 6.0, 33, 0, 15, 2, 72, 0, 's'), (158, 0, 5, 16, 0, 20, 0, 70, 0, 'h'), (158.01, 7, 1.6, 24, 0, 11, -8, 64, 0, 's'), (188, 8, 2.6, 22, 0, 6, 0, 62, 0, 'h'), (188.01, -9, 3.0, 23, -6, 6.4, 0, 60, 0, 's'), (220, -8, 3.0, 22, -6, 6.4, 0, 59, 0))
    f.j['name'] = 188; f.j['say'] = [100, 146]; return f


ALL = dict(gokuka=gokuka, merlinus=merlinus, enkou=enkou, bahamut=bahamut)
if __name__ == '__main__':
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', len(f.j['things']), 'things')
