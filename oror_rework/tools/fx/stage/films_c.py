"""films_c.py: each by his own text. 辿迦, ノルティア, デミウルゴス, 御世姫命, クールマ, イグドラシル."""
from kit import *
from films_a import world
from films_b import h_, named, strides, calm
import bodykit as K


def taika():
    """超克覇王: before dawn, alone, among pillars of rock over a sea of cloud, he goes through his forms. One blow; the clouds part to the edge of sight, and it is morning."""
    f = Film('taika', 206); world(f); b = K.Body('taika'); g = np.random.default_rng(12)
    st = P(leg_r=[.30, 0, .22], shin_r=[.45, 0, 0], leg_l=[-.55, 0, -.22], shin_l=[.65, 0, 0], hips=[0, 0, 0, 0, 2.2, 0]); HP = P(hips=[0, 0, 0, 0, 2.2, 0])
    f.pose(breath=join(P(torso=[-.04, 0, 0], head=[-.05, 0, 0], leg_r=[0, 0, .12], leg_l=[0, 0, -.12]), b.hand('l', b.hand('r', {}, (-3.0, 17, 6.5), bend=(-1, -.5, 0)), (3.0, 17, 6.5), bend=(1, -.5, 0))),
        form_a=join(st, P(torso=[.05, .45, 0], head=[0, -.40, 0]), b.hand('l', b.hand('r', join(HP, P(torso=[.05, .45, 0])), (-6.5, 17, -2.0), bend=(-1, -.2, -1)), (2.0, 22, 10.5), bend=(1, -.6, 0))),
        form_b=join(st, P(torso=[.05, -.35, 0], head=[0, .30, 0]), b.hand('l', b.hand('r', join(HP, P(torso=[.05, -.35, 0])), (-7.5, 27, 7), bend=(-1, -.4, 0)), (4.5, 16, 8), bend=(1, -.8, 0))),
        coil=join(st, P(torso=[.14, .78, 0], head=[-.02, -.68, 0]), b.hand('l', b.hand('r', join(HP, P(torso=[.14, .78, 0])), (-5.5, 16, -4.0), bend=(-1, -.1, -1)), (3.4, 21, 8.5), bend=(1, -.6, 0))),
        strike=join(P(leg_r=[.75, 0, .14], shin_r=[.20, 0, 0], leg_l=[-.85, 0, -.14], shin_l=[.80, 0, 0], hips=[0, 0, 0, 0, 2.8, 0]), P(torso=[.12, -.72, 0], head=[-.06, .66, 0]), b.hand('l', b.hand('r', P(torso=[.12, -.72, 0], hips=[0, 0, 0, 0, 2.8, 0]), (.2, 21.5, 15.0), bend=(-1, 0, 0)), (5.5, 16.5, -3.0), bend=(1, 0, -1))),
        salute=join(P(torso=[.16, 0, 0], head=[.14, 0, 0], leg_r=[0, 0, .05], leg_l=[0, 0, -.05]), b.hand('l', b.hand('r', P(torso=[.16, 0, 0]), (-.9, 20.5, 8.5), bend=(-1, -.1, 0)), (1.1, 20.5, 8.2), bend=(1, -.1, 0))), ready=join(P(torso=[.02, .10, 0], head=[-.04, -.08, 0], arm_r=[.05, 0, .16], fore_r=[-.35, 0, 0], arm_l=[.05, 0, -.16], fore_l=[-.35, 0, 0], leg_r=[-.04, 0, .08], leg_l=[.06, 0, -.08])))
    # the sea of cloud, in squares; and the rocks that stand out of it
    W = 126; o = B.Set(W, 9, W); n = noise(W, W, 15, 3) * .6 + noise(W, W, 6, 4) * .4; y, z, x = o.grid(); H = (n * 7.5).astype(int)[z, x]; o.where(y <= H, 'white_wool'); o.where(y == H, 'snow_block'); o.where((y == H) & (n[z, x] < .42), 'white_concrete_powder'); cl = made('taika_cloud', o)
    f.room(1, sky=dict(top=[[0, .05, .07, .17, 's'], [58, .09, .11, .24, 'o'], [84, .30, .42, .74]], low=[[0, .24, .22, .36, 's'], [58, .40, .32, .42, 'o'], [84, 1.0, .72, .46]], under=[[0, .10, .10, .18, 's'], [84, .66, .52, .50]], stars=[[0, .55, 's'], [66, .3, 's'], [84, 0]], lights=[dict(what='sun', at=[180, 5], size=[[0, 0, 'h'], [60, 0, 'o'], [82, 40]], tint=[1, .82, .58])]), fog=[60, 150])
    T0 = [[0, .34, .36, .52, 's'], [58, .42, .42, .58, 'o'], [84, 1.05, .86, .74]]
    f.set(cl, at=(0, -13, -26), mid=(W / 2, 0, W / 2 + 26), room=1, on=[0, 140], tint=T0, move=dict(by='c6', how='part', amp=17, v=[[0, 0, 'h'], [60, 0, 'o'], [96, 1]]))
    def rock(name, r, h, seed, tree=True):
        q = B.Set(2 * r + 9, h + 16, 2 * r + 9); c = r + 4; m = noise(2 * r + 9, h + 16, 5, seed); yy, zz, xx = q.grid(); a = np.arctan2(zz - c, xx - c); d = np.hypot(xx - c, zz - c); R = r * (.72 + .34 * (yy / h)) + 1.4 * np.sin(a * 3 + seed) + 1.6 * m[np.minimum(yy, h + 15), xx]; s = (d < R) & (yy <= h); q.where(s, 'stone'); q.where(s & (noise(2 * r + 9, 2 * r + 9, 4, seed + 1)[zz, xx] > .55), 'andesite'); q.where(s & (((yy + (m[np.minimum(yy, h + 15), xx] * 4).astype(int)) % 7) == 0), 'tuff'); q.where(s & (d > R - 1.6) & (yy % 5 == seed % 5) & (m[np.minimum(yy, h + 15), xx] > .5), 'moss_block'); q.where((d < R - .2) & (yy == h), 'grass_block'); q.where((d < R - .2) & (yy == h) & (d < 3.5), 'smooth_stone')
        gg = np.random.default_rng(seed)
        if tree:
            for _ in range(max(1, r // 4)):
                tx, tz = c + int(gg.integers(-r // 2, r // 2 + 1)), c + int(gg.integers(-r // 2, r // 2 + 1)); hh = int(gg.integers(5, 9)); lean = int(gg.integers(-1, 2))
                for k in range(hh): q.put(tx + lean * (k // 3), h + 1 + k, tz, 'spruce_log')
                for lv, rr in ((hh - 1, 3), (hh - 3, 2), (hh + 1, 2)):
                    for zz_ in range(-rr, rr + 1):
                        for xx_ in range(-rr, rr + 1): abs(xx_) + abs(zz_) <= rr + 1 and q.put(tx + lean * (hh // 3) + xx_, h + 1 + lv, tz + zz_, 'spruce_leaves')
        return made(name, q)
    mine = rock('taika_rock_0', 8, 26, 5, False); q = got(mine); f.set(mine, at=(0, 0, 0), mid=(q.w / 2, 27, q.d / 2), room=1, on=[0, 140], tint=T0)
    for i, (x, z, top, r, h) in enumerate(((-24, -20, 6, 6, 30), (26, -30, 12, 7, 36), (-40, -52, 18, 9, 44), (15, -62, 4, 6, 30), (44, -70, 20, 10, 46), (-18, -84, 14, 8, 40), (-30, 10, -2, 6, 24), (30, 4, 0, 6, 24))): m = rock(f'taika_rock_{1 + i % 4}', [6, 7, 9, 10][i % 4], [30, 36, 44, 46][i % 4], 7 + i % 4); q = got(m); f.set(m, at=(x, top, z), mid=(q.w / 2, [31, 37, 45, 47][i % 4], q.d / 2), rot=[i * 70, 0, 0], room=1, on=[0, 140], tint=T0)
    # he strikes away from us, at the dawn
    seq = [(0, 'breath', 's'), (14, 'form_a', 'e'), (26, 'form_b', 'e'), (38, 'form_a', 's'), (48, 'coil', 'h'), (57, 'coil', 'e'), (60, 'strike', 'h'), (92, 'strike', 's'), (106, 'ready', 's'), (124, 'salute', 'h'), (152, 'salute', 's'), (164, 'ready', 'l'), (206, 'ready')]
    f.actor(seq, room=1, on=[0, 140], rot=[[0, 180, 0, 0, 'h'], [96, 180, 0, 0, 's'], [112, 0, 0, 0]], wind=[[0, .2, 'h'], [60, 2.0, 'o'], [92, .3]], light=[[0, .55, .55, .72, 's'], [60, .6, .6, .75, 'o'], [84, 1, .95, .9]])
    f.pix('ring', (60, 78), room=1, at=(0, 1.35, -1.2), size=[26], tint=[1, .62, .32], dots=110); f.pix('ring', (62, 84), room=1, at=(0, 1.35, -14), size=[50], tint=[1, .70, .42], dots=120); f.pix('ring', (66, 92), room=1, at=(0, 2, -40), size=[90], tint=[1, .78, .52], dots=120); f.pix('rays', (60, 72), room=1, at=(0, 1.35, -1.4), size=22, tint=[1, .7, .4], dots=90); f.lump(['white_wool', 'snow_block'], 'burst', (60, 104), room=1, at=(0, -7, -14), box=[8, 2, 34], n=150, dir=[0, 1, -.3], spread=.5, speed=.62, big=.9, delay=14, fall=.02)
    f.shake([60, 2.6, 8]); f.post('mono', (59, 61), v=1, tint=[1, .94, .86]); f.post('blur', (60, 68), v=[[60, .22, 'o'], [68, 0]])
    f.base((0, 1), (140, 0)); f.post('flash', (134, 148), v=[[134, 0, 'i'], [140, 1, 'o'], [148, 0]], tint=[1, .93, .80]); f.actor(seq, room=0, on=[140, 206], at=(0, 0, 0), wind=[[140, .6, 'o'], [160, .08]])
    f.pix('ring', (152, 176), at=[0, .1, 0], rot=[0, -90, 0], size=[26], tint=[1, .62, .3], dots=120); f.lump('ground', 'wave', (152, 184), at=(0, 0, 0), r=8, r0=1.4, speed=.8, high=.45, dur=11)
    f.cam((0, 7.5, 4.0, 10, 0, 1.2, -4, 58, 0, 's'), (40, 4.6, 2.2, 7.5, 0, 1.4, -4, 54, 0, 's'), (56, 2.2, 1.7, 4.6, -.2, 1.5, -4, 46, 2, 'h'), (60, 2.2, 1.7, 4.8, -.2, 1.5, -6, 76, -3, 'o'), (92, 1.7, 2.7, 7.2, 0, 1.2, -12, 66, 0, 's'), (122, -1.2, 1.7, 5.2, 0, 1.35, 0, 48, 0, 's'), (140, -.9, 1.6, 4.4, 0, 1.4, 0, 46, 0, 's'), (164, -1.9, 1.5, 4.2, 0, 1.4, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 164, y=1.5, z=3.3, look=1.55))])
    f.j['say'] = [66, 118]; f.sound(8, 'minecraft:entity.player.attack.weak', .8, .6).sound(20, 'minecraft:entity.player.attack.weak', .8, .7).sound(60, 'minecraft:entity.generic.explode', 1.5, .7).sound(60, 'minecraft:entity.warden.sonic_boom', .7, 1.4).sound(66, 'minecraft:entity.wither.shoot', .5, .5).sound(126, 'minecraft:block.bell.use', .8, .6)
    return f


def nortia():
    """無法遊戯: the place is a board, and somebody has thrown the die."""
    f = Film('nortia', 200); world(f); b = K.Body('nortia'); g = np.random.default_rng(2)
    f.pose(up=join(P(torso=[-.10, 0, 0], head=[-.16, 0, 0], arm_r=[-2.7, 0, .45], arm_l=[-2.7, 0, -.45], leg_r=[.35, 0, .35], shin_r=[.5, 0, 0], leg_l=[-.45, 0, -.35], shin_l=[.9, 0, 0])), tuck=join(P(torso=[.5, 0, 0], head=[.4, 0, 0], arm_r=[-1.0, 0, .1], fore_r=[-1.3, 0, 0], arm_l=[-1.0, 0, -.1], fore_l=[-1.3, 0, 0], leg_r=[-1.7, 0, .1], shin_r=[1.9, 0, 0], leg_l=[-1.7, 0, -.1], shin_l=[1.9, 0, 0])),
        tada=join(P(torso=[-.06, .12, .10], head=[-.05, -.12, .18], arm_l=[-.3, 0, -1.35], fore_l=[-.3, 0, 0], leg_r=[-.02, 0, .06], leg_l=[.05, .3, -.20], shin_l=[.1, 0, 0]), b.hand('r', {}, (-9, 29, 3), bend=(-1, -.3, 0))), bow=join(P(torso=[.70, .15, 0], head=[-.35, 0, 0], arm_l=[.55, 0, -.75], leg_r=[-.35, 0, .06], leg_l=[.30, 0, -.06]), b.hand('r', P(torso=[.70, .15, 0]), (0, 15, 9), bend=(-1, 0, 0))))
    # the die: nine blocks to a side
    N = 9; o = B.Set(N, N, N); y, z, x = o.grid(); sh = (y == 0) | (y == 8) | (z == 0) | (z == 8) | (x == 0) | (x == 8); o.where(sh, 'white_concrete'); ed_ = ((y % 8 == 0).astype(int) + (z % 8 == 0) + (x % 8 == 0)) >= 2; o.where(sh & ed_, 'smooth_quartz')
    PIP = {1: [(4, 4)], 2: [(2, 2), (6, 6)], 3: [(2, 2), (4, 4), (6, 6)], 4: [(2, 2), (2, 6), (6, 2), (6, 6)], 5: [(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)], 6: [(2, 2), (2, 4), (2, 6), (6, 2), (6, 4), (6, 6)]}
    for face, n in (('z8', 6), ('z0', 1), ('y8', 2), ('y0', 5), ('x8', 3), ('x0', 4)):
        for a, c in PIP[n]:
            for da in (0,) if n != 1 else (-1, 0, 1):
                for dc in (0,) if n != 1 else (-1, 0, 1): i, j = a + da, c + dc; q = dict(z8=(i, j, 8), z0=(i, j, 0), y8=(i, 8, j), y0=(i, 0, j), x8=(8, i, j), x0=(0, i, j))[face]; o.put(*q, 'red_concrete' if n == 1 else 'black_concrete')
    die = made('nortia_die', o)
    # the board
    W = 88; o = B.Set(W, 12, W); C_ = ['pink_concrete', 'yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete', 'magenta_concrete']; y, z, x = o.grid(); o.fill(0, 0, 0, W - 1, 0, W - 1, 'white_concrete')
    for i in range(W // 8):
        for j in range(W // 8): o.fill(i * 8, 1, j * 8, i * 8 + 7, 1, j * 8 + 7, C_[(i * 2 + j * 3) % 6]) if (i + j) % 2 else o.fill(i * 8, 1, j * 8, i * 8 + 7, 1, j * 8 + 7, 'white_concrete'); k = (i * 7 + j * 5) % 9; k < 2 and [o.put(i * 8 + 3 + a, 1, j * 8 + 3 + c, 'gold_block') for a in (-1, 0, 1, 2) for c in (0, 1)] + [o.put(i * 8 + 3 + c, 1, j * 8 + 3 + a, 'gold_block') for a in (-1, 0, 1, 2) for c in (0, 1)]
    for i, (cx, cz, c1, c2) in enumerate(((12, 20, 'red_concrete', 'red_wool'), (74, 26, 'blue_concrete', 'blue_wool'), (20, 52, 'lime_concrete', 'lime_wool'), (68, 60, 'yellow_concrete', 'yellow_wool'), (30, 12, 'magenta_concrete', 'magenta_wool'), (58, 8, 'orange_concrete', 'orange_wool'))):
        for yy in range(2, 12):                                       # men of the game: a foot, a neck, a round head
            r = {2: 3.2, 3: 2.6, 4: 1.9, 5: 1.5, 6: 1.5, 7: 2.4, 8: 2.0, 9: 2.5, 10: 2.5, 11: 1.6}[yy]
            for a in range(-4, 5):
                for c in range(-4, 5): a * a + c * c <= r * r and o.put(cx + a, yy, cz + c, c1 if yy != 7 else c2)
    bd = made('nortia_board', o); f.base((0, 1), (150, 0)); f.room(1, sky=dict(top=[[0, .36, .56, .95, 'h'], [42, .36, .56, .95, 'o'], [58, .98, .62, .82]], low=[[0, .68, .80, .98, 'h'], [42, .68, .80, .98, 'o'], [58, 1, .94, .66]], stars=[[42, 0, 's'], [58, .9]], lights=[dict(what='sun', at=[205, 38], size=[[0, 16, 'h'], [42, 16, 'b'], [54, 34]])]), fog=[70, 130])
    f.set('land', room=1, on=[0, 62], move=dict(by='r', n=18, how='fall', amp=-40, span=.35, v=[[0, 1, 'h'], [42, 1, 's'], [60, 0]])); f.set(bd, at=[[42, 0, -2, -6]], mid=(W / 2, 0, W / 2), room=1, on=[42, 150], move=dict(by='c8', how='fall', amp=-30, span=.45, v=[[42, 0, 'l'], [66, 1]]))
    # it falls, leaps, rolls four times and lies: a six
    R90 = lambda t0, t1, z0, p0: [[t0, 0, 4.5, z0, 'l'], [(t0 + t1) / 2, 0, 6.3, z0 + 4.5, 'l'], [t1, 0, 4.5, z0 + 9]]
    at_ = [[14, 0, 70, -58, 'i'], [42, 0, 4.5, -46, 'o'], [50, 0, 17, -40, 'i'], [58, 0, 4.5, -36]]; ro = [[14, 0, -500, 60, 'l'], [42, 0, -200, 20, 'l'], [58, 0, 0, 0]]
    for i, (t0, t1) in enumerate(((60, 66), (66, 73), (73, 81), (81, 92))): at_ += [k if j else k for j, k in enumerate(R90(t0, t1, -36 + 9 * i, i))][(1 if i else 0):]; ro += [[t0, 0, 90 * i, 0, 'l']]
    ro += [[92, 0, 360, 0]]; at_ += [[92.1, 0, 4.5, 0]]; at_ = sorted(at_, key=lambda k: k[0]); f.set(die, at=at_, mid=(4.5, 4.5, 4.5), room=1, on=[14, 106], rot=ro, amb=(1.0, .98, 1.0), out=False)
    [f.sound(t, 'minecraft:block.netherite_block.fall', 1.4, .5) or f.shake([t, 1.8 if t == 42 else 1.0, 4]) or f.pix('ring', (t, t + 14), room=1, at=[0, .3, z], rot=[0, -90, 0], size=[44 if t == 42 else 26], tint=[1, .55, .8], other=[1, 1, .7], dots=110) for t, z in ((42, -46), (58, -36), (66, -27), (73, -18), (81, -9), (92, 0))]
    CON = ['pink_concrete', 'yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete', 'magenta_concrete', 'white_concrete', 'gold_block']
    # it opens as a box does, and he is in it
    opened = [[106, 0, 0, 0]]; f.set(made('nortia_box', got(die).cut and (lambda q: q)(got(die))), at=(0, 4.5, 0), mid=(4.5, 4.5, 4.5), room=1, on=[106, 150], move=dict(by='c3', how='out', amp=16, v=[[106, 0, 'o'], [124, 1]]), rot=[[106, 0, 0, 0]], out=False)
    f.lump(CON, 'burst', (106, 150), room=1, at=(0, 4, 0), n=190, dir=[0, 1, 0], spread=.42, speed=.95, big=.42, fall=.040, spin=.5); f.pix('rays', (106, 126), room=1, at=(0, 4, 0), face=True, size=34, tint=[1, .85, .35], dots=130); f.post('flash', (105, 110), v=[[105, .8, 'o'], [110, 0]], tint=[1, .96, .85]); f.sound(106, 'minecraft:entity.firework_rocket.large_blast', 1.4, 1).sound(108, 'minecraft:entity.firework_rocket.twinkle', 1.2, 1).sound(106, 'minecraft:ui.toast.challenge_complete', .7, 1.2)
    seq = [(106, 'tuck', 'o'), (114, 'up', 's'), (124, 'tuck', 'i'), (131, 'tada', 'h'), (150, 'tada', 's'), (158, 'bow', 'h'), (166, 'bow', 'b'), (174, 'tada', 'l'), (200, 'tada')]
    f.actor(seq, room=1, on=[106, 150], at=[[106, 0, 3, 0, 'o'], [118, 0, 9.5, 0, 'i'], [131, 0, 0.1, 0]], rot=[[106, 0, 0, 0, 'l'], [114, 0, 0, 0, 's'], [130, 720, 0, 0]], size=[[106, .3, 'o'], [112, 1]]); f.actor(seq, on=[150, 200], at=(0, 0, 0))
    [f.pix('star', (112 + i * 5, 124 + i * 5), room=1 if i < 7 else 0, at=[math.cos(i * 2.4) * (4 + i % 3), 3 + (i * 1.7) % 5, math.sin(i * 2.4) * 3 - 2], face=True, size=3.2, tint=[[1, .5, .8], [1, .9, .35], [.5, .85, 1], [.6, 1, .5]][i % 4], dots=22) for i in range(12)]
    f.post('mosaic', (144, 156), v=[[144, 0, 'i'], [150, .85, 'o'], [156, 0]]); f.lump(CON, 'rain', (150, 196), at=(0, 9, -2), box=[26, 8, 20], n=90, rise=-.22, big=.26, spin=.5)
    f.cam((0, 3.2, 1.6, 14, 0, 2.5, -4, 64, 0, 's'), (14, 2.6, 1.4, 13, 0, 8, -20, 68, 0, 's'), (38, 1.8, 1.3, 13, 0, 9, -46, 74, 3, 's'), (56, 1.0, 5.0, 15, 0, 5, -36, 72, -4, 's'), (80, -4.5, 3.4, 16, 0, 5, -10, 72, 5, 's'), (96, -2.0, 1.6, 15.5, 0, 5, 0, 66, 0, 's'), (112, -1.2, 1.4, 14, 0, 7.5, 0, 70, -4, 's'), (132, -1.4, 1.2, 6.5, 0, 1.4, 0, 52, 3, 's'), (150, -1.6, 1.2, 4.6, 0, 1.1, 0, 48, 0, 's'), (168, -1.2, 1.2, 4.2, -.2, 1.0, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 168, y=1.0, z=2.7, look=1.08))])
    f.j['say'] = [118, 158]; return f


def demiurgos():
    """空創龍王: nothing. The earth is laid, layer upon layer; upon it what grows and what is built; last of all the sky, tile by tile. Then he who made it looks in, and has no more use for the sky."""
    f = Film('demiurgos', 210); world(f); f.base((0, 1), (150, 0)); g = np.random.default_rng(6)
    f.room(1, sky=dict(top=[.010, .008, .022], low=[[0, .025, .02, .06, 's'], [110, .10, .06, .20]], under=[.004, .003, .012], stars=[[0, 0, 's'], [30, .25]]), fog=[90, 170])
    [f.pix('line', (0 + i, 46 + i), room=1, at=[(i - 6) * 8, -.1, -8], rot=[90, -90, 0], size=[80, .7], tint=[.55, .42, 1], dots=300, go=[[i, 0, 'l'], [i + 4, .25, 'l'], [46 + i, .6]]) for i in range(13)]; [f.pix('line', (4 + i, 50 + i), room=1, at=[0, -.1, 24 - i * 8], rot=[0, -90, 0], size=[96, .7], tint=[.55, .42, 1], dots=340, go=[[4 + i, 0, 'l'], [8 + i, .25, 'l'], [50 + i, .6]]) for i in range(9)]
    f.set('land', room=1, on=[10, 150], move=dict(by='y', n=30, how='fall', amp=34, span=.30, v=[[10, 0, 'l'], [84, 1]]))
    # the sky: a wall of tiles with clouds and a sun painted on it, that stands behind it all
    W, H = 132, 62; o = B.Set(W, 2, H); nz = noise(W, H, 16, 9) * .6 + noise(W, H, 7, 10) * .4
    for zz in range(H):
        for xx in range(W): v = zz / H; o.put(xx, 0, zz, 'white_concrete' if nz[zz, xx] > .62 and .28 < v < .85 else 'light_gray_concrete' if nz[zz, xx] > .58 and .28 < v < .85 else 'light_blue_concrete' if v < .55 or (xx // 4 + zz // 4) % 2 and v < .7 else 'blue_concrete' if v > .9 else 'light_blue_wool')
    for a in range(-5, 6):
        for c in range(-5, 6): o.put(92 + a, 0, 44 + c, 'shroomlight' if max(abs(a), abs(c)) < 4 else 'yellow_concrete')
    sk = made('demiurgos_sky', o); f.set(sk, at=(0, -9, -37), mid=(W / 2, 1, 0), rot=[0, -90, 0], room=1, on=[80, 162], amb=(1.75, 1.75, 1.8), out=False, move=dict(by='c4', how='fall', amp=-46, span=.5, v=[[80, 0, 'l'], [112, 1]])) if False else None
    f.set(sk, at=(0, -9, -37), mid=(W / 2, 1, 0), rot=[0, -90, 0], room=1, on=[80, 126], amb=(1.75, 1.75, 1.8), out=False, move=dict(by='c4', how='fall', amp=-46, span=.5, v=[[80, 0, 'l'], [110, 1]])); f.set(sk, at=(0, -9, -37), mid=(W / 2 + .01, 1, 28), rot=[0, -90, 0], room=1, on=[126, 150], amb=(1.75, 1.75, 1.8), out=False, move=dict(by='c4', how='out', amp=60, v=[[126, 0, 'o'], [150, 1]])) if False else None
    q = got(sk); f.set(sk, at=(0, 19, -37), mid=(W / 2, 1, 28), rot=[0, -90, 0], room=1, on=[126, 150], amb=(1.75, 1.75, 1.8), out=False, move=dict(by='c4', how='out', amp=70, v=[[126, 0, 'o'], [150, 1]]))
    # behind it
    f.actor([(0, 'rest', 'l'), (210, 'rest')], room=1, on=[118, 150], at=[[118, 0, 4, -66, 's'], [126, 0, 6, -52, 'i'], [150, 0, 7, -16]], size=[[118, 4.2, 's'], [150, 2.6]], rot=[[118, 0, 0, 0, 's'], [150, 0, 0, 0]], light=[.85, .78, 1.05])
    for s in (-1, 1): f.pix('glow', (112, 128), room=1, at=[s * 3.4, 24, -36.2], face=True, size=[[112, 2, 's'], [124, 9]], tint=[.60, .35, 1], other=[1, .85, 1], dots=26)
    [f.pix('crack', (116, 127), room=1, at=(0, 20, -36), rot=[0, 0, a], size=[40, 8], tint=[.62, .40, 1], dots=100, seed=int(a)) for a in (20, 95, 160, 215, 300)]
    f.lump(['light_blue_concrete', 'white_concrete', 'light_blue_wool'], 'burst', (126, 168), room=1, at=(0, 18, -36), box=[30, 20, 2], n=90, dir=[0, .1, 1], spread=.5, speed=1.1, big=1.2, fall=.03, spin=.3); f.shake([84, 1.0, 5], [110, .8, 4], [126, 3, 9], [156, 2.6, 8]); f.post('flash', (126, 132), v=[[126, .8, 'o'], [132, 0]], tint=[.86, .78, 1])
    f.post('flash', (147, 158), v=[[147, 0, 'i'], [150, 1, 'o'], [158, 0]], tint=[.90, .84, 1])
    f.actor([(0, 'rest', 'l'), (210, 'rest')], on=[150, 210], at=[[150, 0, 16, -8, 'i'], [158, 0, 0, 0]], rot=[[150, 0, 16, 0, 'o'], [164, 0, 0, 0]]); f.pix('ring', (158, 186), at=[0, .1, 0], rot=[0, -90, 0], size=[60], tint=[.62, .42, 1], dots=160); f.pix('dust', (158, 184), at=[0, 1, 0], rot=[0, -90, 0], size=[44], tint=[.55, .50, .62], other=[.85, .80, .95], dots=100, solid=True); f.lump('ground', 'wave', (158, 200), at=(0, 0, 0), r=15, r0=4, speed=.9, high=1.7, dur=15); f.lump('ground', 'burst', (158, 198), at=(0, .5, 0), box=[10, 0, 10], n=90, dir=[0, 1, 0], spread=.5, speed=.6, big=.7)
    f.cam((0, 9, 6, 24, 0, 2, -8, 60, 0, 's'), (46, 5, 3.4, 20, 0, 1, -8, 62, 0, 's'), (84, 2.0, 1.8, 16, 0, 6, -14, 66, 0, 's'), (112, 1.0, 1.4, 14, 0, 9, -30, 66, 0, 's'), (124, .6, 1.4, 14, 0, 15, -36, 58, 2, 'h'), (126, .6, 1.4, 14, 0, 14, -30, 76, -4, 'o'), (149.9, .4, 1.6, 16, 0, 9, -14, 74, 0, 'h'), (150, 1.6, 1.0, 17, 0, 12, -4, 74, 3, 's'), (160, 1.2, .9, 17, 0, 5, 0, 70, 0, 's'), (180, -4.5, 1.6, 15.5, -2.0, 4.6, 0, 58, 0, 's'), (210, -6.0, 1.9, 15.0, -3.0, 4.6, 0, 56, 0)); f.j['name'] = 170; f.j['say'] = [92, 124]
    [f.sound(t, 'minecraft:block.stone.place', 1.4, .5 + i * .06) for i, t in enumerate(range(14, 84, 7))]; f.sound(126, 'minecraft:block.glass.break', 1.6, .5).sound(126, 'minecraft:entity.ender_dragon.growl', 1, .6).sound(158, 'minecraft:entity.generic.explode', 1.3, .5); return f


def miyohime():
    """万律自在神: up is up, and that is dull. She says so, and it is so no longer."""
    f = Film('miyohime', 204); world(f); f.base((0, 1), (150, 0)); b = K.Body('miyohime')
    sit = P(leg_r=[-1.35, .10, .06], shin_r=[1.15, 0, 0], leg_l=[-1.30, -.10, -.06], shin_l=[.95, 0, 0], torso=[.02, 0, 0])
    f.pose(sit=join(sit, P(head=[-.05, 0, .06], arm_r=[-.35, 0, .10], fore_r=[-.5, 0, 0], arm_l=[-.35, 0, -.10], fore_l=[-.5, 0, 0])), point=join(sit, P(head=[-.22, .05, -.05], arm_l=[-.35, 0, -.10], fore_l=[-.5, 0, 0]), b.hand('r', sit, (-4.2, 28, 5.5), bend=(-1, -.4, 0))), turn_=join(sit, P(head=[.10, -.1, .10], arm_l=[-.35, 0, -.10], fore_l=[-.5, 0, 0]), b.hand('r', sit, (-6.5, 13, 8), bend=(-1, -.2, 0))),
        stand_=P(head=[-.06, 0, .05], arm_r=[.10, 0, .12], arm_l=[.10, 0, -.12], leg_r=[0, 0, .03], leg_l=[0, 0, -.03]), hop=P(torso=[.05, 0, 0], arm_r=[-.5, 0, .9], arm_l=[-.5, 0, -.9], leg_r=[-.6, 0, .05], shin_r=[.9, 0, 0], leg_l=[-.4, 0, -.05], shin_l=[.7, 0, 0]))
    SK = dict(top=[[0, .36, .56, .95, 's'], [60, .50, .42, .86]], low=[[0, .68, .80, .98, 's'], [60, 1.0, .82, .92]], stars=[[36, 0, 's'], [66, .9]], lights=[dict(what='sun', at=[[0, 205, 38, 0, 'h'], [62, 205, 38, 0, 's'], [92, 205, -38, 180]], size=20, tint=[1, .92, .95])]); f.room(1, sky=SK, fog=[60, 130])
    # the land turns about a line at the height of her eyes: what was the ground is what hangs over us
    f.set('land', room=1, on=[0, 150], at=(0, 11, 0), mid=(36.5, 28, 36.5), rot=[[0, 0, 0, 0, 'h'], [62, 0, 0, 0, 's'], [96, 0, 0, 180, 'h'], [150, 0, 0, 180]], move=dict(by='c6', how='lift', amp=1.7, v=[[0, 0, 'h'], [36, 0, 's'], [62, 1, 's'], [96, .5, 'h'], [150, .5]]))
    f.lump(['water', 'stone', 'grass_block', 'oak_leaves', 'poppy', 'cobblestone'][1:4] + ['light_blue_stained_glass'] * 3, 'rain', (30, 150), room=1, at=(0, 2, -4), box=[34, 10, 30], n=150, rise=.14, big=.5, spin=.12)
    for i in range(5): W = 5 + i % 3; o = B.Set(W * 2 + 1, 9, W * 2 + 1); yy, zz, xx = o.grid(); o.where((xx - W) ** 2 + (zz - W) ** 2 + 2.2 * (yy - 4) ** 2 < W * W * .9, 'light_blue_stained_glass'); o.where((xx - W) ** 2 + (zz - W) ** 2 + 2.2 * (yy - 4) ** 2 < W * W * .5, 'blue_stained_glass'); f.set(made(f'miyohime_water_{i}', o), at=[[40, -16 + 8 * i, 0, -10 - 5 * (i % 2), 's'], [110, -14 + 7 * i, 9 + 3 * (i % 3), -9 - 5 * (i % 2), 's'], [150, -14 + 7 * i, 11 + 3 * (i % 3), -9 - 5 * (i % 2)]], mid=(W, 4, W), room=1, on=[40, 150], size=[[40, .05, 's'], [70, .7]], rot=[[40, 0, 0, 0, 'l'], [150, 120 + 40 * i, 60, 20]], out=False)
    seq = [(0, 'sit', 's'), (28, 'sit', 's'), (36, 'point', 'h'), (60, 'point', 's'), (68, 'turn_', 'h'), (98, 'turn_', 's'), (110, 'sit', 'h'), (128, 'sit', 's'), (142, 'hop', 'h'), (152, 'hop', 'i'), (158, 'stand_', 'l'), (204, 'stand_')]
    f.actor(seq, room=1, on=[14, 150], at=[[14, 0, 12, -4, 'o'], [34, 0, 2.2, 0, 's'], [96, 0, 2.6, 0, 's'], [150, 0, 2.2, 0]], rot=[[14, 40, 0, 0, 'o'], [34, 0, 0, 0]], size=[[14, .1, 'o'], [22, 1]]); hal = dict(shape='sigil', dots=80, tint=[1, .62, .82], other=[1, .95, .8])
    f.pix('sigil', (30, 150), room=1, at=[[30, 0, 2.0, 0, 's'], [96, 0, 2.4, 0, 's'], [150, 0, 2.0, 0]], rot=[0, -90, 0], size=[3.0], tint=[1, .66, .84], other=[1, .96, .82], dots=80, go=[[30, 0, 'l'], [44, .4, 'l'], [150, .5]]); [f.pix('ring', (t, t + 22), room=1, at=(0, 2.4, 0), rot=[0, -90, 0], size=[60], tint=[1, .6, .82], dots=150) for t in (36, 66)]; f.pix('sigil', (36, 96), room=1, at=(0, .15, 0), rot=[0, -90, 0], size=[26], tint=[1, .66, .84], other=[1, .96, .82], dots=170)
    f.shake([36, .8, 6], [66, 1.4, 14], [96, 1.2, 6], [158, 1.0, 4]); f.post('flash', (146, 156), v=[[146, 0, 'i'], [150, 1, 'o'], [156, 0]], tint=[1, .92, .96])
    f.actor(seq, on=[150, 204], at=[[150, 0, 2.2, 0, 'i'], [158, 0, 0, 0]]); f.pix('ring', (158, 180), at=[0, .1, 0], rot=[0, -90, 0], size=[24], tint=[1, .62, .82], dots=110); f.lump(['cherry_leaves', 'pink_petals', 'pink_wool'][0:1] + ['pink_wool', 'white_wool'], 'wave', (158, 190), at=(0, 0, 0), r=8, r0=1.3, speed=.8, high=.4, dur=11)
    # and her shadow has somewhere to go
    f.actor(strides(160, 9, 5, 'st1', 'st2'), on=[158, 204], at=[[158, .1, .03, .1, 'h'], [160, .1, .03, .1, 'l'], [204, 3.4, .03, -1.2]], rot=[[158, 0, -90, 0, 's'], [164, 0, -90, 0]], size=[1, 1, .03], light=[.06, .04, .09]); f.pose(st1=step(1, .5), st2=step(-1, .5))
    f.cam((0, 2.8, 1.6, 13, 0, 3.0, -4, 62, 0, 's'), (24, 1.6, 1.5, 9, 0, 3.6, 0, 58, 0, 's'), (40, 1.0, 1.9, 5.2, 0, 2.9, 0, 52, 0, 's'), (62, 1.8, 2.4, 9, 0, 3.4, -4, 68, 0, 's'), (96, -1.6, 1.2, 10, 0, 6.0, -6, 80, 0, 's'), (122, -1.0, 2.6, 4.8, 0, 3.0, 0, 54, 0, 's'), (149.9, -.8, 2.7, 4.2, 0, 2.9, 0, 54, 0, 'h'), (150, -1.6, 1.2, 5.6, 0, 1.6, 0, 58, 0, 's'), (166, -1.4, 1.1, 4.0, -.1, .95, 0, 50, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 166, y=1.05, z=2.9, look=1.0, fov=48))])
    f.j['say'] = [18, 62]; f.sound(36, 'minecraft:block.beacon.power_select', 1, 1.4).sound(66, 'minecraft:block.amethyst_block.chime', 1.5, .5).sound(66, 'minecraft:entity.warden.sonic_charge', .5, 1.6).sound(158, 'minecraft:entity.player.levelup', .5, 1.6); return f


ALL = dict(taika=taika, nortia=nortia, demiurgos=demiurgos, miyohime=miyohime)
if __name__ == '__main__':
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', len(f.j['things']), 'things')
