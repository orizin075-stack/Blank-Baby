"""films_b.py: each by his own text. 天輝, 暴虐, 覇極, カオス, 辿迦, デミウルゴス."""
from kit import *
from films_a import world, meadow, ring
import bodykit as K

def h_(i, k): return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1
def named(f, t, x=-1.0, y=1.42, z=3.1, look=1.52, fov=46):
    """The last shot: near, he to the right, his name to the left."""
    f.j['name'] = t + 6; return [(t, x, y, z, x + .05, look, 0, fov, 0, 'o'), (f.j['ticks'], x - .28, y + .08, z + .45, x - .08, look, 0, fov, 0, 'l')]
def strides(t0, n, dt, a='walk_a', b='walk_b'): return [[t0 + i * dt, a if i % 2 else b, 's'] for i in range(n)]
def calm(b, step_=0, arms=.12, lean=0):
    """A walk with the hands behind him, or free."""
    return join(step(step_, .42) if step_ else P(leg_r=[-.05, 0, .06], leg_l=[.07, 0, -.06]), P(torso=[lean, .05 * step_, 0], head=[-.02, -.05 * step_, 0], arm_r=[.30 * step_, 0, arms], fore_r=[-.2, 0, 0], arm_l=[-.30 * step_, 0, -arms], fore_l=[-.2, 0, 0]))


def tenki():
    """唯我万象: the world shines because he is. The sun goes out; it comes down, as large as a hill, and he walks out of it through things that have stopped in the air."""
    f = Film('tenki', 214); world(f); f.base((0, 1), (67, 0)); b = K.Body('tenki')
    f.room(1, sky=dict(top=[[0, .36, .56, .95, 'h'], [14, .36, .56, .95, 'i'], [22, .012, .014, .035, 's'], [50, .02, .02, .05, 's'], [67, .55, .34, .12]], low=[[0, .68, .80, .98, 'h'], [14, .68, .80, .98, 'i'], [22, .02, .025, .06, 's'], [50, .10, .07, .06, 's'], [67, 1, .78, .42]], stars=[[20, 0, 's'], [30, .8, 's'], [60, 0]], lights=[dict(what='sun', at=[200, 32], size=[[0, 18, 'h'], [14, 18, 'i'], [21, 0]])]), fog=[70, 140])
    f.set('land', room=1, on=[0, 67], tint=[[0, 1, 1, 1, 'h'], [14, 1, 1, 1, 'i'], [22, .10, .11, .18, 's'], [48, .22, .19, .20, 'i'], [67, 1.1, .92, .66]]); f.pose(hands_behind=join(P(torso=[-.05, 0, 0], head=[-.08, 0, 0], arm_r=[.42, 0, .22], fore_r=[-.75, 0, -.85], arm_l=[.42, 0, -.22], fore_l=[-.75, 0, .85]), P(leg_r=[-.04, 0, .06], leg_l=[.05, 0, -.06])),
        pace_a=join(step(1, .40), P(torso=[-.05, .05, 0], head=[-.08, -.05, 0], arm_r=[.42, 0, .22], fore_r=[-.75, 0, -.85], arm_l=[.42, 0, -.22], fore_l=[-.75, 0, .85])), pace_b=join(step(-1, .40), P(torso=[-.05, -.05, 0], head=[-.08, .05, 0], arm_r=[.42, 0, .22], fore_r=[-.75, 0, -.85], arm_l=[.42, 0, -.22], fore_l=[-.75, 0, .85])),
        snap=join(P(torso=[-.02, .20, 0], head=[-.06, -.20, 0], arm_l=[.30, 0, -.20], fore_l=[-.6, 0, .7], leg_r=[-.06, 0, .06], leg_l=[.08, 0, -.06]), b.hand('r', {}, (-5.5, 25, 8), bend=(-1, -.6, 0))))
    # the sun: a square of blocks as the world's own is, its rays in steps about it; behind its face, a door as high as a tower
    N = 45; o = B.Set(N, N, 5); c = N // 2; yy, zz, xx = o.grid(); r = np.maximum(np.abs(xx - c), np.abs(yy - c)); d = np.abs(xx - c) + np.abs(yy - c); g = np.random.default_rng(4)
    o.where((r <= 15) & (zz >= 1) & (zz <= 3), 'gold_block'); o.where((r <= 14) & (zz == 4), 'shroomlight'); o.where((r <= 11) & (zz == 4), 'glowstone'); o.where((r <= 14) & (zz == 4) & ((xx + yy) % 5 == 0) & (r > 6), 'ochre_froglight'); o.where((r == 15) & (zz == 4), 'gold_block'); o.where((r == 15) & (zz == 4) & ((xx + yy) % 4 == 0), 'raw_gold_block')
    ray = (r > 16) & (r <= 22) & ((np.minimum(np.abs(xx - c), np.abs(yy - c)) <= 3 - (r - 17) // 2) | (np.abs(np.abs(xx - c) - np.abs(yy - c)) <= 1)); o.where(ray & (zz >= 2) & (zz <= 3), 'gold_block'); o.where(ray & (zz == 3) & ((xx + yy) % 3 == 0), 'honeycomb_block')
    o.fill(c - 3, 0, 0, c + 3, 14, 4, None); o.at[:c - 15] = 0; o.fill(c - 4, c - 15, 2, c - 4, c - 1, 4, 'quartz_pillar'); o.fill(c + 4, c - 15, 2, c + 4, c - 1, 4, 'quartz_pillar'); o.fill(c - 4, c, 2, c + 4, c, 4, 'chiseled_quartz_block'); o.fill(c - 3, c - 15, 0, c + 3, c - 1, 4, None)
    sun = made('tenki_sun', o); Z = -13
    # first the sky's own sun goes out
    f.post('mono', (68, 71), v=1, tint=[1, .95, .8])
    fall = [[24, 0, 84, -120, 'i'], [68, 0, 0, Z, 'h'], [196, 0, 0, Z]]
    for rm, on_ in ((1, [24, 67]), (0, [67, 166])): f.set(sun, at=fall, mid=(N / 2, c - 15, 2.5), room=rm, on=on_, size=[[24, .02, 'o'], [30, 1, 'h'], [148, 1, 'i'], [165, .03]], rot=[[24, 0, 12, 90, 's'], [64, 0, 0, 0]], lamp=(1.2, .95, .55), out=False, nofog=True)
    f.pix('glow', (24, 67), room=1, at=[[24, 0, 99, -122, 'i'], [68, 0, 15, Z - 1.4]], face=True, size=[[24, 14, 's'], [30, 74, 's'], [68, 96]], tint=[1, .72, .25], other=[1, .96, .75], dots=64)
    f.pix('glow', (67, 166), at=[[30, 0, 133, -97, 'i'], [68, 0, 15, Z - 1.4, 's'], [150, 0, 15, Z - 1.4, 'i'], [165, 0, 3, -2]], face=True, size=[[24, 14, 's'], [34, 70, 's'], [68, 92, 's'], [148, 80, 'i'], [165, 5]], tint=[1, .72, .25], other=[1, .96, .75], dots=64)
    # it comes down: all is thrown up, and then nothing falls
    f.shake([22, .5, 3], [68, 3.2, 8], [148, 1.6, 6]); f.post('flash', (68, 74), v=[[68, 1, 'o'], [74, 0]], tint=[1, .94, .72])
    f.pix('ring', (68, 96), at=[0, .1, Z + 2], rot=[0, -90, 0], size=[74], tint=[1, .72, .28], dots=160); f.pix('dust', (68, 100), at=[0, 1.2, Z + 3], rot=[0, -90, 0], size=[60], tint=[.86, .68, .42], other=[1, .92, .70], dots=120, solid=True)
    for i in range(26):                                               # (stopped in the air as he passes, and all at once let go)
        a, d_ = h_(i, 1) * 6.28, 3.2 + 9 * h_(i, 2); x, z, y = math.cos(a) * d_, math.sin(a) * d_ * .8 - 1.5, 1 + 5.5 * h_(i, 3)
        f.lump('ground', 'burst', (68, 190), at=[[68, x, y, z]], n=1, speed=0, fall=0, spin=0, big=.7 + .5 * h_(i, 4)) if False else None
        blk = ['grass_block', 'dirt', 'stone', 'oak_log', 'cobblestone'][i % 5]; bx = 'films/one_' + blk
        if bx not in GOT: q = B.Set(1, 1, 1); q.put(0, 0, 0, blk); made('one_' + blk, q)
        s = .5 + .8 * h_(i, 5); f.set(bx, at=[[68, x * .5, 0, Z + 4, 'o'], [84, x, y, z, 'h'], [148, x, y, z, 'i'], [158, x, -.4 * s, z]], mid=(.5, .5, .5), size=s, on=[68, 172], rot=[[68, 0, 0, 0, 'o'], [84, h_(i, 6) * 360, h_(i, 7) * 360, 0, 'h'], [148, h_(i, 6) * 360, h_(i, 7) * 360, 0, 'l'], [158, h_(i, 6) * 360 + 90, h_(i, 7) * 360 + 60, 0]], out=False)
    # he
    way = [[74, 0, 0, Z + .5, 'h'], [84, 0, 0, Z + .5, 'l'], [134, 0, 0, -.8, 'o'], [140, 0, 0, 0]]
    f.actor([(74, 'hands_behind', 's')] + strides(84, 9, 6, 'pace_a', 'pace_b') + [(140, 'hands_behind', 's'), (145, 'snap', 'h'), (156, 'snap', 's'), (166, 'hands_behind', 'l'), (214, 'hands_behind')], on=[74, 214], at=way, wind=[[74, .3, 's'], [146, .1, 'o'], [150, 1.1, 'o'], [170, .1]])
    f.pix('ring', (147, 168), at=[0, .1, 0], rot=[0, -90, 0], size=[30], tint=[1, .75, .3], dots=128); f.lump('ground', 'wave', (147, 178), at=(0, 0, 0), r=9, r0=1.6, speed=.8, high=.7, dur=12)
    f.pix('rays', (150, 214), at=[[150, 0, 1.8, -.7, 'l'], [214, 0, 1.8, -.7]], face=True, size=[[150, 1, 'o'], [166, 5.4, 'l'], [214, 5.8]], tint=[1, .74, .28], dots=70, go=[[150, .1, 'o'], [166, .45, 'l'], [214, .5]])
    f.cam((0, 2.5, .8, 13, 0, 7, -10, 70, -3, 's'), (22, 2.1, .8, 12, 0, 10, -14, 70, -2, 's'), (30, 1.6, .9, 12, 0, 40, -60, 74, 0, 's'), (54, 1.2, .9, 12.5, 0, 36, -50, 74, 0, 'i'), (68, 1.0, 1.0, 13.5, 0, 9, Z, 78, 0, 'o'), (84, .9, 1.1, 12.0, 0, 5, Z, 66, 2, 's'), (112, -3.2, 1.0, 6.5, 0, 2.0, -5, 58, 3, 's'), (138, -2.6, 1.25, 4.2, 0, 1.7, 0, 44, 2, 'h'), (147, -2.6, 1.3, 4.2, 0, 1.7, 0, 52, 2, 's'), (168, -3.6, 2.0, 6.8, 0, 1.4, 0, 52, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 168))])
    f.sound(20, 'minecraft:block.beacon.deactivate', 1.2, .5).sound(30, 'minecraft:entity.warden.sonic_charge', 1, .5).sound(68, 'minecraft:entity.generic.explode', 1.4, .5).sound(68, 'minecraft:block.bell.resonate', 1.2, .5).sound(146, 'minecraft:block.note_block.snare', 1.4, 1.2).sound(149, 'minecraft:block.stone.break', 1.4, .6)
    return f


def brutality():
    """凄惨たる暴虐: a wall; one blow. A fortress; one blow. The earth itself; one blow, and the last thing that breaks is the picture."""
    f = Film('brutality', 176); world(f); b = K.Body('brutality'); g = np.random.default_rng(9)
    f.pose(guard=join(P(torso=[.12, .55, 0], head=[-.05, -.45, 0], leg_r=[.55, 0, .14], shin_r=[.4, 0, 0], leg_l=[-.6, 0, -.12], shin_l=[.55, 0, 0], hips=[0, 0, 0, 0, 1.6, 0]), b.hand('l', b.hand('r', P(torso=[.12, .55, 0]), (-6.5, 21, -1.5), bend=(-1, -.2, -1)), (3.2, 22, 8), bend=(1, -1, 0))),
        blow=join(P(torso=[.24, -.62, 0], head=[-.14, .55, 0], leg_r=[.80, 0, .10], shin_r=[.25, 0, 0], leg_l=[-.85, 0, -.10], shin_l=[.75, 0, 0], hips=[0, 0, 0, 0, 2.4, 0]), b.hand('l', b.hand('r', P(torso=[.24, -.62, 0], hips=[0, 0, 0, 0, 2.4, 0]), (-1.0, 21.5, 14.5), bend=(-1, .2, 0)), (6.5, 17, -4), bend=(1, 0, -1))),
        loose=join(P(torso=[.10, .06, 0], head=[.06, -.05, .06], arm_r=[-.10, 0, .30], fore_r=[-.35, 0, 0], arm_l=[-.05, 0, -.30], fore_l=[-.35, 0, 0], leg_r=[-.05, 0, .16], leg_l=[.10, 0, -.16])),
        crack=join(P(torso=[.10, 0, 0], head=[.10, .35, .38], leg_r=[-.05, 0, .16], leg_l=[.10, 0, -.16]), b.hand('l', b.hand('r', P(torso=[.10, 0, 0]), (-1.6, 19, 8), bend=(-1, -.4, 0)), (1.6, 19, 8), bend=(1, -.4, 0))))
    W, H = 56, 34
    def wall(name, pick, deep=4):
        o = B.Set(W, H, deep)
        for y in range(H):
            for x in range(W):
                for z in range(deep): o.put(x, y, z, pick(x, y, z))
        return made(name, o)
    def brick(x, y, z): return ['stone_bricks', 'stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'stone'][int(g.integers(0, 6))] if not (x % 14 == 7 and 12 <= y <= 15) else ('polished_blackstone_wall' if z < 3 else 'lantern')
    def fort(x, y, z): e = y % 9 == 0 or x % 11 == 0; return 'polished_deepslate' if e else 'netherite_block' if (x % 11 == 5 and y % 9 in (4, 5)) else ['deepslate_bricks', 'deepslate_tiles', 'cracked_deepslate_bricks', 'deepslate_bricks'][int(g.integers(0, 4))]
    ore = noise(W, H, 5, 31)
    def earth(x, y, z): k = y + 5 * noise_(x) ; return 'bedrock' if k < 5 else 'magma_block' if ore[y, x] > .80 and k < 20 else 'deepslate_diamond_ore' if ore[y, x] < .09 and k < 16 else 'gold_ore' if ore[y, x] < .13 else 'deepslate' if k < 15 else 'tuff' if k < 18 else 'stone' if k < 28 else 'coarse_dirt'
    nz = noise(W, 1, 9, 77)[0]; noise_ = lambda x: nz[x]
    T = (34, 62, 90); Zs = (0, -9, -18); S_ = [(wall('brutality_1', brick), ['stone_bricks', 'cracked_stone_bricks', 'cobblestone']), (wall('brutality_2', fort), ['deepslate_bricks', 'polished_deepslate', 'netherite_block']), (wall('brutality_3', earth), ['deepslate', 'tuff', 'magma_block', 'stone'])]
    f.base((0, 1), (100, 0)); f.room(1, sky=dict(top=[.02, .005, .005], low=[.10, .02, .015], under=[.02, 0, 0]), fog=[20, 60])
    for i, ((s, bl), t, z) in enumerate(zip(S_, T, Zs)):
        f.set(s, at=(0, -8, z), mid=(W / 2, 0, 4), room=1, on=[0 if i == 0 else T[i - 1] - 1, t + 26], amb=[(.62, .55, .50), (.50, .46, .50), (.58, .46, .40)][i], lamp=(1.3, .62, .25), out=False, move=dict(by='c4', how='none')) if False else None
        # whole until it is struck; then in squares, each thrown its own way
        o = got(s); q = B.Set(W, 4, H); q.pal, q.idx = o.pal, o.idx; q.at = np.stack([o.at[:, 3 - zz, :] for zz in range(4)], 0); lay = made(s[6:] + '_l', q)
        f.set(lay, at=(0, -8, z), mid=(W / 2, 4, 0), rot=[0, -90, 0], room=1, on=[0 if i == 0 else T[i - 1] - 1, t + 30], amb=[(1.5, 1.32, 1.2), (1.5, 1.4, 1.5), (1.6, 1.3, 1.15)][i], lamp=(1.3, .62, .25), out=False, move=dict(by='c3', how='out', amp=26, v=[[t, 0, 'o'], [t + 30, 1.0]])) 
        f.lump(bl, 'burst', (t, t + 34), room=1, at=(0, 2, z - 1), n=110, dir=[0, .16, 1], spread=.42, speed=1.05, big=.62, fall=.034, spin=.3)
        f.pix('rays', (t, t + 14), room=1, at=(0, 2, z + .6), face=True, size=[[t, 10, 'o'], [t + 14, 46]], tint=[1, .30, .16], other=[1, .92, .82], dots=140)
        f.pix('ring', (t, t + 12), room=1, at=(0, 2, z + .8), size=[44], tint=[1, .35, .2], dots=128); f.pix('dust', (t + 1, t + 24), room=1, at=(0, 2, z + 1), size=[40], tint=[.42, .33, .30], other=[.74, .62, .55], dots=90, solid=True)
        f.shake([t, 2.2 + .8 * i, 6]); f.post('mono', (t - 1, t + 1), v=1, tint=[1, .88, .84]); f.post('blur', (t, t + 6), v=[[t, .28, 'o'], [t + 6, 0]])
        f.sound(t, 'minecraft:entity.generic.explode', 1.5, .6 - .08 * i).sound(t, 'minecraft:entity.iron_golem.attack', 1.5, .5).sound(t + 1, 'minecraft:block.anvil.land', .7, .5)
        # what is heard before it: something walks behind the wall
        if i == 0: [f.sound(k, 'minecraft:entity.ravager.step', 1.4, .5) or f.shake([k, .35, 3]) for k in (6, 14, 22, 30)]
    crk = [f.pix('crack', (t - 9, t), room=1, at=(0, 2, z + .1), rot=[0, 0, a], size=[16, 4], tint=[1, .30, .12], dots=90, seed=int(a) + 3) for t, z in zip(T, Zs) for a in (12, 74, 131, 205, 262, 318)]
    hits = [[0, 'guard', 'h'], [30, 'guard', 'e'], [34, 'blow', 'h'], [44, 'blow', 's'], [54, 'guard', 'h'], [58, 'guard', 'e'], [62, 'blow', 'h'], [72, 'blow', 's'], [82, 'guard', 'h'], [86, 'guard', 'e'], [90, 'blow', 'h'], [118, 'blow', 's'], [130, 'loose', 's'], [138, 'crack', 'h'], [148, 'crack', 's'], [156, 'loose', 'l'], [176, 'loose']]
    P0 = [[0, 0, .2, -3, 'h'], [30, 0, .2, -2.6, 'e'], [34, 0, .2, -.6, 'l'], [41, 0, .2, .4, 'h'], [42, 0, .2, -12, 'h'], [58, 0, .2, -11.6, 'e'], [62, 0, .2, -9.6, 'l'], [68.9, 0, .2, -8.6, 'h'], [69, 0, .2, -21, 'h'], [86, 0, .2, -20.6, 'e'], [90, 0, .2, -18.6, 'l'], [100, 0, .2, -17.4]]
    f.actor(hits, room=1, on=[34, 41], at=P0, light=[1, .82, .76]); f.actor(hits, room=1, on=[62, 69], at=P0, light=[1, .82, .76]); f.actor(hits, room=1, on=[90, 100], at=P0, light=[1, .82, .76]); f.actor(hits, room=0, on=[96, 176], at=(0, 0, 0), wind=[[96, 1.4, 'o'], [130, .1]])
    # the fourth thing that breaks is what we look through
    f.post('cubes', (92, 122), nx=26, behind=0, v=[[92, 0, 'l'], [96, .02, 'i'], [122, 1]], span=64, lag=16) if False else None
    f.post('flash', (99, 106), v=[[99, .9, 'o'], [106, 0]], tint=[1, .8, .74]); f.shake([99, 3, 8]); f.pix('ring', (100, 126), at=[0, .1, 0], rot=[0, -90, 0], size=[40], tint=[1, .32, .18], dots=140); f.lump('ground', 'wave', (100, 142), at=(0, 0, 0), r=12, r0=1.4, speed=.9, high=1.5, dur=14); f.lump('ground', 'burst', (100, 140), at=(0, .4, 0), n=90, dir=[0, .9, .4], spread=.45, speed=.55, big=.55)
    [f.pix('crack', (100, 170), at=[math.cos(a) * 5, .06, math.sin(a) * 5], rot=[-math.degrees(a), -90, 0], size=[9, 3], tint=[.75, .16, .08], other=[1, .55, .3], dots=60, seed=i + 2) for i, a in enumerate((.3, 1.2, 2.3, 3.3, 4.2, 5.4))]
    k = lambda z: z
    f.cam((0, .6, 1.8, 13, 0, 2.2, 0, 60, 0, 's'), (33, .3, 1.9, 9.5, 0, 2.1, 0, 54, 0, 'h'), (34, .3, 1.9, 9.5, 0, 2.0, 0, 70, -3, 'o'), (46, .5, 1.9, 8.2, 0, 2.0, -2, 62, -2, 's'), (56, .2, 1.8, 2.2, 0, 2.0, -9, 58, 1, 's'), (61, .2, 1.8, 1.4, 0, 2.0, -9, 52, 1, 'h'), (62, .2, 1.8, 1.4, 0, 2.0, -9, 72, 4, 'o'), (74, -.4, 1.9, -.4, 0, 2.0, -11, 62, 2, 's'), (84, -.2, 1.8, -6.6, 0, 2.0, -18, 58, 0, 's'), (89, -.2, 1.8, -7.6, 0, 2.0, -18, 50, 0, 'h'), (90, -.2, 1.8, -7.6, 0, 2.0, -18, 74, -4, 'o'), (99.99, -.2, 1.8, -8.6, 0, 1.9, -18, 60, -2, 'h'),
          (100, 1.2, .55, 4.2, 0, 1.6, 0, 74, 6, 'e'), (128, 2.4, 1.0, 5.8, 0, 1.3, 0, 54, 2, 's'), (142, -1.4, 1.5, 3.4, -.2, 1.7, 0, 44, 0, 'h'), *[(k_[0] + .01, *k_[1:]) if i == 0 else k_ for i, k_ in enumerate(named(f, 142, x=-1.25, y=1.5, z=3.5, look=1.62))])
    return f


def hakyoku():
    """無窮覇帝: 「道を空けよとは言わぬ。空くのだ」 He walks straight on, and the land with its trees and houses goes out of his way."""
    f = Film('hakyoku', 196); world(f); f.base((0, 1), (170, 0)); b = K.Body('hakyoku')
    f.pose(st_a=calm(b, 1, .20), st_b=calm(b, -1, .20), sway=join(P(torso=[-.04, 0, 0], head=[-.06, 0, 0], arm_r=[.10, 0, .30], fore_r=[-.25, 0, 0], arm_l=[.10, 0, -.30], fore_l=[-.25, 0, 0], leg_r=[-.04, 0, .08], leg_l=[.06, 0, -.08])), lift=join(b.hand('r', P(torso=[-.04, .08, 0], head=[-.10, -.05, 0], arm_l=[.10, 0, -.30], fore_l=[-.25, 0, 0], leg_r=[-.04, 0, .08], leg_l=[.06, 0, -.08]), (-6, 22, 8), bend=(-1, -.5, 0))))
    f.room(1, sky=dict(top=[[0, .36, .56, .95, 'h'], [30, .36, .56, .95, 's'], [70, .10, .06, .20]], low=[[0, .68, .80, .98, 'h'], [30, .68, .80, .98, 's'], [70, .62, .40, .62]], lights=[dict(what='sun', at=[[0, 205, 38, 0, 's'], [80, 180, 12]], size=[[0, 16, 's'], [80, 30]], tint=[1, .85, .75])]), fog=[60, 120])
    # the gulf under the land: what is seen where it opened
    g = np.random.default_rng(3); o = B.Set(40, 22, 90); y, z, x = o.grid(); n = noise(40, 90, 7, 5); d = np.abs(x - 20) - 5 - 4 * n[z, x] - (y * .35); o.where((d > 0), 'deepslate'); o.where((d > 0) & (d < 1.6) & (n[z, x] > .5), 'amethyst_block'); o.where((d <= 0) & (y <= 1), 'crying_obsidian'); o.where((d <= 0) & (y == 2) & (n[z, x] > .45), 'purple_stained_glass')
    for zz in range(90):                                              # and the way itself: black stone set with gold, that comes up to meet his feet
        for xx in range(17, 23): o.put(xx, 21, zz, 'polished_blackstone' if (xx + zz) % 2 else 'polished_deepslate')
        for xx in (16, 23): o.put(xx, 21, zz, 'gold_block' if zz % 3 else 'gilded_blackstone')
    rd = made('hakyoku_way', o); f.set(rd, at=[[0, 0, -30, 0, 'h'], [40, 0, -14, 0, 'o'], [62, 0, 0, 0]], mid=(20, 22, 60), room=1, on=[36, 170], amb=(.62, .52, .82), lamp=(.8, .45, 1.1))
    f.set('land', room=1, on=[0, 170], move=dict(by='c4', how='part', amp=11, v=[[0, 0, 'h'], [38, 0, 's'], [92, 1, 'h'], [150, 1, 'i'], [168, 0]]))
    f.shake([38, 1.4, 14], [64, 1.0, 16], [90, .8, 14], [168, 2.4, 6]); f.lump('ground', 'burst', (38, 86), room=1, at=(0, 0, -8), box=[3, 0, 40], n=110, dir=[0, 1, 0], spread=.3, speed=.40, big=.55, delay=20)
    [f.pix('crack', (30 + i * 2, 46 + i * 2), room=1, at=[0, .1, -30 + i * 8], rot=[90, -90, 0], size=[10, 3], tint=[.75, .45, 1], dots=70, seed=i) for i in range(6)]
    [f.pix('beam', (62 + i * 5, 150), room=1, at=[s * 5.2, 5, -34 + i * 8], face=True, size=[1.6, 12], tint=[.70, .42, 1], dots=10, go=[[62 + i * 5, 0, 'l'], [70 + i * 5, .3, 'l'], [140, .7, 'l'], [150, 1]]) for i in range(6) for s in (-1, 1)]
    way = [[56, 0, 0, -40, 'l'], [144, 0, 0, -1.0, 'o'], [150, 0, 0, 0]]; tr = strides(56, 15, 6, 'st_a', 'st_b') + [(150, 'sway', 's'), (162, 'lift', 'h'), (170, 'lift', 's'), (180, 'sway', 'l'), (196, 'sway')]
    f.actor(tr, room=1, on=[56, 170], at=way, wind=[[56, .4, 's'], [150, .5]]); f.actor(tr, room=0, on=[170, 196], at=(0, 0, 0), wind=[[168, 1.2, 'o'], [184, .1]])
    f.post('flash', (168, 174), v=[[168, .7, 'o'], [174, 0]], tint=[.86, .76, 1]); f.pix('ring', (168, 192), at=[0, .1, 0], rot=[0, -90, 0], size=[36], tint=[.7, .45, 1], dots=128); f.lump('ground', 'wave', (169, 194), at=(0, 0, 0), r=10, r0=1.6, speed=.9, high=.8, dur=12)
    f.cam((0, 2.8, 2.2, 14, 0, 2.4, -6, 62, 0, 's'), (34, 1.8, 2.0, 13, 0, 2.0, -10, 60, 0, 's'), (56, .8, 7.5, 16, 0, -2, -14, 66, -3, 's'), (88, .3, 9.5, 17, 0, -1, -20, 64, 0, 's'), (116, -.6, 2.0, 12, 0, 1.6, -14, 50, 2, 's'), (148, -1.6, 1.1, 5.2, 0, 1.6, 0, 46, 3, 's'), (170, -1.9, 1.2, 4.6, 0, 1.55, 0, 46, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 170, look=1.45, y=1.35))])
    f.sound(36, 'minecraft:entity.warden.emerge', 1.2, .5).sound(40, 'minecraft:block.deepslate.break', 1.5, .5).sound(62, 'minecraft:block.beacon.activate', 1, .6).sound(168, 'minecraft:entity.generic.explode', 1, .7)
    return f


def chaos():
    """万象混沌: what is there is there no longer as what it was. The place comes apart by its own squares, blocks turn into others, and out of all that is wrong comes one."""
    f = Film('chaos', 204); world(f); f.base((0, 1), (166, 0))
    f.room(1, sky=dict(top=[[0, .36, .56, .95, 'h'], [24, .36, .56, .95, 's'], [60, .12, .02, .20, 's'], [100, .30, .10, .04, 's'], [150, .05, .16, .14]], low=[[0, .68, .80, .98, 'h'], [24, .68, .80, .98, 's'], [60, .52, .16, .60, 's'], [100, .85, .42, .10, 's'], [150, .10, .42, .36]], stars=[[40, 0, 's'], [80, .9]], lights=[dict(what='sun', at=[[0, 205, 38, 0, 'l'], [166, 420, 60, 400]], size=[[0, 16, 's'], [60, 30, 's'], [100, 10, 's'], [150, 34]])]), fog=[50, 120])
    f.set('land', room=1, on=[0, 166], move=dict(by='c6', how='glitch', amp=7, v=[[0, 0, 'h'], [20, 0, 'i'], [60, .35, 's'], [120, .85, 'i'], [150, 1]]))
    # squares of other places where this one was
    for i in range(12):
        src = ['growth/folk_sand/home_1', 'growth/folk_snow/home_2', 'growth/dark/home_1', 'growth/folk_wa/home_1', 'growth/folk_jungle/home_1', 'growth/folk_heian/home_2'][i % 6]; a = math.pi * (1.05 + .9 * h_(i, 1)); d = 15 + 14 * h_(i, 2); t = 44 + i * 6; o = got(src)
        f.set(src, at=[[t, math.cos(a) * d, 1 + 9 * h_(i, 3), -6 + math.sin(a) * d, 'l'], [166, math.cos(a + .5) * d * .6, 8, -6 + math.sin(a + .5) * d * .6]], mid=(o.w / 2, o.h / 2, o.d / 2), room=1, on=[t, 160], rot=[[t, a * 57, 180 * (i % 2), 90 * (i % 4), 'l'], [166, a * 57 + 160, 180 * (i % 2) + 120, 90 * (i % 4) + 60]], size=[[t, .1, 'b'], [t + 6, .42, 'h'], [140, .42, 'i'], [159, .03]])
    BAD = ['magenta_concrete', 'black_concrete', 'magenta_concrete', 'black_concrete', 'crying_obsidian', 'amethyst_block', 'end_stone', 'slime_block', 'orange_glazed_terracotta', 'purple_glazed_terracotta', 'tnt', 'melon']
    f.lump(BAD, 'orbit', (40, 160), room=1, at=(0, 4, -5), n=150, r=13, tall=15, close=.96, speed=1.1, big=.62, spin=.3); f.lump(BAD, 'gather', (104, 160), room=1, at=(0, 3.2, 0), n=160, speed=.75, big=.7, delay=26)
    [f.post('mosaic', (t, t + 5), v=[[t, .95, 'l'], [t + 5, .55]]) or f.post('invert', (t + 1, t + 3), v=1) or f.shake([t, 1.4, 4]) for t in (22, 43, 66, 88, 112)]; f.post('mosaic', (140, 166), v=[[140, 0, 'i'], [160, .97, 'h'], [166, .97]])
    f.post('pull', (146, 166), at=[0, 3, 0], v=[[146, 0, 'i'], [165, .8]], tint=[.8, .4, 1]); f.post('flash', (164, 172), v=[[164, 0, 'l'], [166, 1, 'o'], [172, 0]], tint=[1, .85, 1]); f.shake([166, 2.8, 7])
    f.actor([(166, 'rest', 'l'), (204, 'rest')], on=[166, 204], at=(0, 0, 0), size=[[166, .2, 'b'], [176, 1]]); f.lump(BAD, 'burst', (166, 198), at=(0, 2, 0), n=120, dir=[0, 1, 0], spread=.8, speed=.62, big=.55); f.pix('ring', (166, 192), at=[0, .1, 0], rot=[0, -90, 0], size=[42], tint=[.75, .35, 1], other=[1, .8, .5], dots=128); f.lump(BAD, 'wave', (167, 200), at=(0, 0, 0), r=12, r0=2, speed=.8, high=1.0, dur=14)
    f.cam((0, 3.0, 2.0, 14, 0, 2.6, -4, 64, 0, 's'), (40, 2.0, 1.6, 12, 0, 3.0, -5, 66, 4, 's'), (80, -4.0, 3.0, 13.5, 0, 4.4, -6, 72, -9, 's'), (124, 3.6, 3.4, 13, 0, 4.2, -4, 68, 11, 's'), (160, .4, 2.4, 10, 0, 3.0, 0, 56, 0, 'h'), (166, .4, 1.4, 8.6, 0, 2.2, 0, 72, -5, 'o'), (184, -1.6, 1.2, 7.6, 0, 1.9, 0, 58, 0, 's'), (204, -2.2, 1.3, 7.2, -1.0, 1.9, 0, 54, 0)); f.j['name'] = 176
    [f.sound(t, 'minecraft:block.portal.trigger', .5, .5 + i * .3) for i, t in enumerate((22, 43, 66, 88, 112))]; f.sound(146, 'minecraft:block.portal.travel', .5, 1.4).sound(166, 'minecraft:entity.generic.explode', 1.2, .8)
    return f


ALL = dict(tenki=tenki, brutality=brutality, hakyoku=hakyoku, chaos=chaos)
if __name__ == '__main__':
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', len(f.j['things']), 'things')
