"""films_d.py: each by his own text. 理覇, ルシファーラ, セイヴァー, メアリー・スー, アルカナ, ベーリット, フェルディナント, 獄華."""
from kit import *
from films_a import world
from films_b import h_, named, strides, calm
import bodykit as K
DAY = dict(top=[.36, .56, .95], low=[.68, .80, .98], lights=[dict(what='sun', at=[205, 38], size=16)])

def letter(ch, block, edge, deep=3, size=22):
    """A sign as large as a house, of blocks."""
    from PIL import Image, ImageDraw, ImageFont
    n = f'sign_{ord(ch):x}'
    if 'films/' + n in GOT: return 'films/' + n
    ft = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', size); im = Image.new('L', (size + 4, size + 4)); ImageDraw.Draw(im).text((2, 1), ch, font=ft, fill=255); a = np.asarray(im)[::-1] > 110; ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; o = B.Set(a.shape[1], a.shape[0], deep); o.at[:, deep - 1][a] = o.s(edge)
    for z in range(deep - 1): o.at[:, z][a] = o.s(block)
    return made(n, o)


def riha():
    """天冠詠者: what she says is, and has always been. A dark field; she says a word, and the word is there, as large as a house, and then it is what it means."""
    f = Film('riha', 214); world(f); f.base((0, 1), (166, 0)); b = K.Body('riha'); g = np.random.default_rng(8)
    f.pose(sing=join(P(torso=[-.08, 0, 0], head=[-.24, 0, .04], leg_r=[0, 0, .03], leg_l=[0, 0, -.03]), b.hand('l', b.hand('r', {}, (-2.0, 18.5, 5.5), bend=(-1, -.8, 0)), (2.0, 18.5, 5.5), bend=(1, -.8, 0))), open_=P(torso=[-.12, 0, 0], head=[-.28, 0, -.04], arm_r=[-.55, 0, 1.25], fore_r=[-.2, 0, 0], arm_l=[-.55, 0, -1.25], fore_l=[-.2, 0, 0], leg_r=[0, 0, .03], leg_l=[0, 0, -.03]),
        up_=join(P(torso=[-.10, .10, 0], head=[-.30, -.08, .05], arm_l=[.12, 0, -.35], leg_r=[0, 0, .03], leg_l=[-.05, .1, -.05]), b.hand('r', {}, (-5, 29, 5), bend=(-1, -.3, 0))), wave=join(P(torso=[0, .06, .05], head=[-.04, -.06, .12], arm_l=[.12, 0, -.22], leg_r=[0, 0, .03], leg_l=[-.05, .15, -.06]), b.hand('r', {}, (-8, 26, 4), bend=(-1, -.6, 0))))
    f.room(1, sky=dict(top=[.012, .016, .05], low=[[0, .05, .07, .16, 's'], [130, .22, .13, .20]], stars=.9, lights=[dict(what='moon', at=[200, 36], size=12)]), fog=[60, 130])
    f.set('land', room=1, on=[0, 166], tint=[[0, .16, .20, .36, 's'], [92, .20, .22, .36, 's'], [130, .44, .36, .36]]) if False else f.set('land@moss_block', room=1, on=[0, 166], at=(0, -.02, 0), tint=[[0, .20, .25, .42, 's'], [130, .46, .38, .38]])
    seq = [(0, 'sing', 's'), (18, 'open_', 'h'), (34, 'open_', 's'), (44, 'sing', 's'), (56, 'up_', 'h'), (72, 'up_', 's'), (82, 'sing', 's'), (96, 'open_', 'h'), (120, 'open_', 's'), (146, 'sing', 's'), (166, 'wave', 'h'), (214, 'wave')]
    lt = [[0, .42, .46, .66, 's'], [60, .62, .58, .62, 's'], [110, 1, .86, .72]]; f.actor(seq, room=1, on=[0, 166], at=(0, 0, 0), light=lt); f.actor(seq, on=[166, 214], at=(0, 0, 0))
    # 町: and it stands. 灯: and it is lit. 祭: and all are there
    for ch, t, col in (('町', 18, [1, .86, .5]), ('灯', 54, [1, .66, .32]), ('祭', 92, [1, .5, .62])):
        s = letter(ch, 'gold_block', 'shroomlight'); q = got(s); f.set(s, at=[[t, 0, 5.5, -15, 'b'], [t + 6, 0, 5.5, -15, 'h'], [t + 20, 0, 5.5, -15]], mid=(q.w / 2, 0, q.d / 2), room=1, on=[t, t + 22], size=[[t, .1, 'b'], [t + 6, .78, 'l'], [t + 18, .84, 'i'], [t + 22, 1.5]], lamp=(1.1, .8, .5), out=False, tint=[[t, 1.2, 1.1, .9, 'h'], [t + 22, 1.2, 1.1, .9]])
        f.pix('ring', (t, t + 20), room=1, at=(0, 13, -16.5), size=[60], tint=col, dots=130); f.pix('rays', (t, t + 16), room=1, at=(0, 13, -17), size=46, tint=col, dots=120); f.pix('ring', (t + 19, t + 44), room=1, at=(0, .3, 0), rot=[0, -90, 0], size=[84], tint=col, dots=190); f.shake([t, .9, 5], [t + 20, 1.3, 6]); f.sound(t, 'minecraft:block.bell.use', 1.2, .8).sound(t + 20, 'minecraft:block.beacon.activate', .8, 1.4)
        f.lump(['gold_block', 'shroomlight', 'glowstone'], 'burst', (t + 20, t + 50), room=1, at=(0, 13, -15), n=70, spread=1, speed=.6, big=.6, fall=.02)
    H = ['home_1', 'home_2', 'home_3', 'long_1', 'home_2', 'home_1', 'long_2', 'home_3', 'home_1', 'home_2']; P_ = [(-19, -12, 90), (19, -12, -90), (-19, 6, 90), (19, 7, -90), (-20, -32, 90), (20, -32, -90), (-4, -40, 0), (-32, -20, 90), (32, -22, -90), (12, -46, 0)]
    for i, (h, (x, z, ya)) in enumerate(zip(H, P_)): s = 'growth/folk_wa/' + h; q = got(s); f.set(s, at=(x, -1, z), mid=(q.w / 2, 0, q.d / 2), rot=[ya, 0, 0], room=1, on=[38, 166], amb=(.26, .30, .48), lamp=(1.5, .86, .40), tint=[[38, .30, .32, .42, 'h'], [74, .30, .32, .42, 'o'], [82, 1.15, 1.05, .95]], move=dict(by='y', n=12, how='fall', amp=14, span=.4, v=[[38 + i, 0, 'o'], [56 + i, 1]]))
    for i in range(16):                                               # strings of lanterns, both sides of the street
        s = -1 if i % 2 else 1; z = 8 - (i // 2) * 7; o = B.Set(1, 6, 1); [o.put(0, k, 0, 'spruce_fence') for k in range(5)]; o.put(0, 5, 0, 'lantern'); m = 'films/riha_lamp'; m in GOT or made('riha_lamp', o); f.set(m, at=[[74, s * 5.5, -4, z, 'o'], [80 + i, s * 5.5, 0, z]], mid=(.5, 0, .5), room=1, on=[74, 166], amb=(.4, .36, .4), lamp=(1.7, 1.1, .55), out=False); f.pix('glow', (78 + i, 166), room=1, at=[s * 5.5, 5.5, z], face=True, size=4.5, tint=[1, .60, .22], other=[1, .86, .55], dots=26, alpha=.8)
    WOOL = ['red', 'yellow', 'light_blue', 'pink', 'lime', 'orange']
    for i in range(8):                                                # stalls
        o = B.Set(5, 5, 4); c, c2 = WOOL[i % 6], 'white'; [o.put(x, y, z, 'spruce_fence') for x in (0, 4) for z in (0, 3) for y in range(3)]; [o.put(x, 3, z, f'{c if x % 2 else c2}_wool') for x in range(5) for z in range(4)]; [o.put(x, 4, z, f'{c if x % 2 else c2}_carpet') for x in range(5) for z in (1, 2)]; [o.put(x, 0, 3, 'barrel') for x in range(1, 4)]; o.put(2, 1, 3, 'lantern'); o.put(1, 1, 3, 'cake') ; m = made(f'riha_stall_{i % 6}', o); s = -1 if i % 2 else 1
        f.set(m, at=[[110, s * 9.6, 9, 2 - (i // 2) * 8, 'b'], [118 + i, s * 9.6, 0, 2 - (i // 2) * 8]], mid=(2.5, 0, 2), rot=[90 * s * -1, 0, 0], room=1, on=[110 + i, 166], amb=(.42, .38, .46), lamp=(1.5, .95, .5), size=[[110 + i, .1, 'b'], [118 + i, 1]], out=False)
    [f.actor([(0, 'x', 'l')], who='minecraft:villager', room=1, on=[116, 166], at=[[116, s * (3.4 + h_(i, 3)), 0, -2 - i * 3.2, 'l'], [166, s * (3.0 + h_(i, 4)), 0, -1.5 - i * 3.0]], rot=[[116, h_(i, 5) * 360, 0, 0, 's'], [166, h_(i, 5) * 360 + 80, 0, 0]], light=[.95, .72, .58], walk=.4, cloth=[[.45, .30, .22], [.35, .25, .4], [.5, .42, .25]][i % 3]) for i in range(9) for s in [(-1) ** i]]
    for i in range(9):                                                # and the sky has its part of it
        t = 114 + i * 6; x, y, z = (h_(i, 1) - .5) * 44, 19 + 12 * h_(i, 2), -34 - 12 * h_(i, 3); c = [[1, .45, .4], [1, .86, .35], [.45, .75, 1], [1, .55, .85], [.55, 1, .55]][i % 5]; f.pix('rays', (t, t + 22), room=1, at=(x, y, z), face=True, size=[[t, 4, 'o'], [t + 10, 20, 'l'], [t + 22, 22]], tint=c, dots=64, seed=i + 2); f.pix('star', (t, t + 12), room=1, at=(x, y, z), face=True, size=9, tint=c, dots=30); f.sound(t, 'minecraft:entity.firework_rocket.blast', .8, .8 + .1 * (i % 4))
    f.post('mosaic', (158, 174), v=[[158, 0, 'i'], [166, .9, 'o'], [174, 0]]); f.post('flash', (162, 172), v=[[162, 0, 'i'], [166, .8, 'o'], [172, 0]], tint=[1, .90, .74])
    f.cam((0, 2.4, 1.0, 6.0, 0, 1.3, 0, 52, 0, 's'), (20, 1.2, 1.1, 8.0, 0, 5.5, -14, 66, 0, 's'), (40, .8, 1.4, 10.5, 0, 5, -14, 70, 0, 's'), (60, -1.6, 1.5, 9.0, 0, 6.5, -14, 68, 0, 's'), (84, -1.0, 1.7, 9.6, 0, 3.5, -10, 66, 0, 's'), (98, .8, 1.4, 9.8, 0, 7, -14, 70, 0, 's'), (122, 2.4, 3.6, 12.5, 0, 6, -14, 72, 0, 's'), (150, .8, 1.5, 6.2, 0, 2.6, -4, 60, 0, 's'), (166, -.2, 1.2, 3.8, 0, 1.25, 0, 50, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 166, y=1.1, z=2.9, look=1.1, fov=48))])
    f.j['say'] = [128, 164]; return f


def savior():
    """救世天主: a town that is breaking, stopped in the middle of its fall. He is there, and all of it goes back to where it belongs."""
    f = Film('savior', 200); world(f); f.base((0, 1), (152, 0))
    f.pose(arms=P(torso=[-.08, 0, 0], head=[.16, 0, 0], arm_r=[-.30, 0, .95], fore_r=[-.25, 0, 0], arm_l=[-.30, 0, -.95], fore_l=[-.25, 0, 0], leg_r=[.06, 0, .04], shin_r=[.22, 0, 0], leg_l=[.16, 0, -.04], shin_l=[.36, 0, 0]), bless=join(P(torso=[-.02, 0, 0], head=[.06, 0, 0], arm_l=[-.20, 0, -.35], fore_l=[-.45, 0, 0], leg_r=[-.03, 0, .04], leg_l=[.05, 0, -.04]), K.Body('savior').hand('r', {}, (-4.5, 24, 7.5), bend=(-1, -.6, 0))))
    f.room(1, sky=dict(top=[[0, .05, .03, .06, 's'], [70, .06, .05, .09, 's'], [120, .42, .60, .96]], low=[[0, .42, .16, .08, 's'], [70, .30, .18, .16, 's'], [120, 1.0, .92, .74]], lights=[dict(what='sun', at=[180, 26], size=[[0, 0, 'h'], [60, 0, 's'], [120, 34]], tint=[1, .96, .82])]), fog=[[0, 26, 80, 's'], [120, 60, 130]])
    TN = [[0, .62, .40, .34, 's'], [60, .55, .44, .42, 's'], [122, 1.0, .98, .92]]; f.set('land', room=1, on=[0, 152], tint=TN, move=dict(by='c4', how='lift', amp=11, v=[[0, .22, 'o'], [22, .60, 'o'], [30, .64, 'l'], [66, .67, 's'], [122, 0]]))
    for i, (s, x, z, ya) in enumerate((('home_2', -17, -16, 90), ('hall_2', 20, -20, -90), ('home_3', -20, 4, 90), ('hall_4', 4, -44, 0), ('hall_1', -24, -40, 45))): q = got('growth/folk/' + s); f.set('growth/folk/' + s, at=(x, 0, z), mid=(q.w / 2, 0, q.d / 2), rot=[ya, 0, 0], room=1, on=[0, 152], tint=TN, move=dict(by='c4', how='lift', amp=26, v=[[0, .2, 'o'], [22, .8, 'o'], [30, .86, 'l'], [66, .9, 's'], [118 + i * 2, 0]]))
    ST = ['stone_bricks', 'oak_planks', 'cobblestone', 'terracotta', 'oak_log', 'bricks']; f.lump(ST, 'burst', (0, 28), room=1, at=(0, 1, -14), box=[46, 4, 36], n=120, dir=[0, 1, 0], spread=.5, speed=.62, big=.8, fall=.02); f.lump(ST, 'gather', (72, 122), room=1, at=(0, 6, -14), n=130, speed=.62, big=.7, delay=16)
    [f.shake([t, 1.5, 6]) or f.sound(t, 'minecraft:entity.generic.explode', .9, .6) for t in (2, 9, 17)]; f.post('tone', (24, 74), v=[[24, 0, 'o'], [30, .85, 'h'], [62, .85, 's'], [74, 0]], tint=[.82, .84, .92]); f.sound(26, 'minecraft:block.beacon.power_select', 1, .5)
    # he comes down in the stillness
    at_ = [[30, 0, 30, -18, 'o'], [84, 0, 6.5, -8, 's'], [150, 0, 1.4, -1.0]]; f.actor([(0, 'arms', 'l'), (152, 'arms')], room=1, on=[30, 152], at=at_, wind=[[30, -.8, 's'], [110, -.4, 's'], [150, -.1]], light=[1.05, 1.02, .96])
    up = lambda t: [t, *track([[k[0], k[1], k[2] + 1.3, k[3] - .5, *k[4:]] for k in at_], t)]
    for s in (-1, 1):                                                 # wings that are light: feathers of it, three rows
        for i in range(7): t0 = 62 + i * 2; f.pix('petal', (t0, 152), room=1, at=[[t, track(at_, t)[0] + s * (1.1 + i * .62), track(at_, t)[1] + 1.9 + .55 * math.sin(i * .5) - .05 * i * i, track(at_, t)[2] - .35, 'l'] for t in range(t0, 153, 9)] + [[152, s * (1.1 + i * .62), 1.4 + 1.9 + .55 * math.sin(i * .5) - .05 * i * i, -1.35]], face=True, rot=[0, 0, s * (62 - i * 13)], size=[[t0, .2, 'b'], [t0 + 10, 1.9 + .18 * i]], tint=[1, .93, .66], other=[1, 1, .95], dots=26)
    f.pix('beam', (30, 150), room=1, at=[[30, 0, 40, -18.5, 'o'], [84, 0, 34, -8.5, 's'], [150, 0, 30, -1.5]], face=True, size=[9, 78], tint=[1, .90, .60], dots=22, go=[[30, 0, 'l'], [40, .3, 'l'], [130, .6, 'l'], [150, 1]]); f.pix('rays', (74, 150), room=1, at=[[74, 0, 9.4, -9.5, 's'], [150, 0, 2.6, -2]], face=True, size=[[74, 4, 'o'], [100, 17]], alpha=.75, tint=[1, .90, .58], dots=90, go=[[74, .1, 'l'], [96, .4, 'l'], [150, .56]]); [f.pix('ring', (t, t + 30), room=1, at=(0, .2, -6), rot=[0, -90, 0], size=[100], tint=[1, .92, .62], dots=200) for t in (72, 88, 104)]
    f.post('flash', (144, 162), v=[[144, 0, 'i'], [152, 1, 'o'], [162, 0]], tint=[1, .98, .90]); f.sound(72, 'minecraft:block.bell.resonate', 1.3, 1).sound(120, 'minecraft:block.bell.use', 1.2, .7)
    f.actor([(152, 'arms', 's'), (164, 'bless', 'l'), (200, 'bless')], on=[152, 200], at=[[152, 0, 1.4, 0, 's'], [162, 0, 0, 0]], wind=[[152, -.3, 's'], [170, .05]]); [f.pix('petal', (152 + i * 3, 186 + i * 3), at=[[152 + i * 3, (h_(i, 1) - .5) * 7, 4.5, (h_(i, 2) - .5) * 4, 'l'], [186 + i * 3, (h_(i, 3) - .5) * 8, .3, (h_(i, 2) - .5) * 4]], face=True, rot=[[152, 0, 0, i * 50, 'l'], [200, 0, 0, i * 50 + 200]], size=.3, tint=[1, .94, .72], other=[1, 1, 1], dots=12) for i in range(12)]
    f.cam((0, 3.4, 1.8, 14, 0, 4, -10, 68, 3, 's'), (22, 2.4, 1.4, 12.5, 0, 8, -14, 72, -5, 's'), (36, 1.8, 1.4, 11.5, 0, 17, -18, 74, 0, 's'), (74, -3.4, 2.2, 10.5, 0, 8.5, -10, 66, 0, 's'), (112, -5.5, 3.0, 10.0, 0, 5, -7, 68, 2, 's'), (140, -1.2, 1.6, 7.6, 0, 3.0, -2, 58, 0, 's'), (152, -.6, 1.5, 6.4, 0, 2.6, 0, 54, 0, 's'), (164, -1.0, 1.5, 4.6, -.1, 1.6, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 164))])
    f.j['say'] = [38, 86]; return f


def lucifara():
    """失楽堕天: from a hall of white and gold, through the floor of it, and down, and down; and what was gold is black before she is at the bottom."""
    f = Film('lucifara', 196); world(f); f.base((0, 1), (144, 0)); b = K.Body('lucifara'); g = np.random.default_rng(3)
    f.pose(high=join(P(torso=[-.06, 0, 0], head=[-.12, 0, 0], leg_r=[0, 0, .03], leg_l=[.04, 0, -.03]), b.hand('l', b.hand('r', {}, (-3.2, 17, 6), bend=(-1, -.6, 0)), (3.2, 17, 6), bend=(1, -.6, 0))), falling=P(torso=[-.25, 0, 0], head=[-.45, 0, .10], arm_r=[-1.9, 0, .75], fore_r=[-.2, 0, 0], arm_l=[-1.7, 0, -.95], fore_l=[-.3, 0, 0], leg_r=[.35, 0, .12], shin_r=[.5, 0, 0], leg_l=[-.15, 0, -.10], shin_l=[.75, 0, 0]), kneel=join(P(torso=[.42, .10, 0], head=[.10, -.10, 0], leg_r=[-1.45, 0, .12], shin_r=[1.45, 0, 0], leg_l=[.20, 0, -.10], shin_l=[1.55, 0, 0], hips=[0, 0, 0, 0, 5.4, 0]), b.hand('r', P(torso=[.42, .10, 0], hips=[0, 0, 0, 0, 5.4, 0]), (-5.5, 8.5, 9), bend=(-1, .3, 0))), beckon=join(P(torso=[-.05, .14, 0], head=[-.10, -.12, .08], arm_l=[.12, 0, -.22], leg_r=[-.04, 0, .04], leg_l=[.08, 0, -.04]), b.hand('r', {}, (-4.6, 20.5, 8.5), bend=(-1, -.7, 0))))
    # a well, as deep as a tower is high: storey upon storey, white and gold above, then red, then black
    W, H, S_ = 34, 200, 20; o = B.Set(W, H, W); c = W / 2; y, z, x = o.grid(); r = np.maximum(np.abs(x + .5 - c), np.abs(z + .5 - c)); r8 = np.maximum(r, (np.abs(x + .5 - c) + np.abs(z + .5 - c)) * .74); st = y // S_; yy = y % S_
    PAL = [('blackstone', 'polished_blackstone_bricks', 'crying_obsidian', 'soul_lantern'), ('polished_blackstone_bricks', 'red_nether_bricks', 'gilded_blackstone', 'soul_lantern'), ('red_nether_bricks', 'nether_bricks', 'magma_block', 'lantern'), ('nether_bricks', 'red_nether_bricks', 'gold_block', 'lantern'), ('red_terracotta', 'cut_copper', 'gold_block', 'lantern'), ('yellow_terracotta', 'quartz_bricks', 'gold_block', 'lantern'), ('quartz_bricks', 'smooth_quartz', 'gold_block', 'sea_lantern')] + [('quartz_bricks', 'white_concrete', 'gold_block', 'sea_lantern')] * 4
    wall = (r8 >= 13.6) & (r8 < 15); ang = (np.arctan2(z + .5 - c, x + .5 - c) / (2 * math.pi) * 16) % 1
    for s in range(H // S_ + 1):
        a, b_, e, l = PAL[min(s, len(PAL) - 1)]; m = st == s; win = (np.abs(ang - .5) < .20) & (yy > 5) & (yy < 14 + 2 * np.cos((ang - .5) * 9)); o.where(m & wall, a); o.where(m & wall & win, 'yellow_stained_glass' if s > 5 else 'red_stained_glass' if s > 1 else 'black_stained_glass'); o.where(m & (r8 >= 12.4) & (r8 < 14) & (np.abs(ang - .5) > .40), b_); o.where(m & (r8 >= 11.4) & (r8 < 15) & (yy < 1), b_); o.where(m & (r8 >= 11.2) & (r8 < 11.9) & (yy == 0), e); o.where(m & (r8 >= 11.8) & (r8 < 12.6) & (yy == 17) & (np.abs(ang - .5) > .30), e); o.where(m & (r8 >= 11.7) & (r8 < 12.4) & (yy == 2) & (np.abs(ang - .5) > .47), l)
    well = made('lucifara_well', o); f.set(well, at=(0, -4, 0), mid=(c, 0, c), room=1, on=[0, 144], amb=(.74, .70, .72), lamp=(1.05, .8, .5), out=False)
    fl = B.Set(28, 1, 28); [fl.put(i, 0, j, 'gold_block' if (i - 13.5) ** 2 + (j - 13.5) ** 2 < 6 or abs((i - 13.5) ** 2 + (j - 13.5) ** 2 - 70) < 9 else 'smooth_quartz' if (i // 2 + j // 2) % 2 else 'white_concrete') for i in range(28) for j in range(28) if max(abs(i - 13.5), abs(j - 13.5), (abs(i - 13.5) + abs(j - 13.5)) * .74) < 13.2]; T0 = 163
    f.set(made('lucifara_floor', fl), at=(0, T0, 0), mid=(14, 1, 14), room=1, on=[0, 96], amb=(1.0, .97, .92), out=False, move=dict(by='c2', how='lift', amp=-150, v=[[0, 0, 'h'], [42, 0, 'i'], [92, 1]]))
    f.room(1, sky=dict(top=[1, .95, .80], low=[1, .96, .86], under=[.02, 0, .01]), fog=[[0, 60, 190, 'h'], [44, 60, 190, 's'], [100, 26, 90, 's'], [140, 12, 46]])
    Y = lambda t: track([[0, T0, 'h'], [44, T0, 'i'], [70, T0 - 24, 'l'], [138, 2, 'l'], [144, 0]], t)[0]; ys = [[t, 0, Y(t), 0, 'l'] for t in range(0, 145, 4)]
    f.actor([(0, 'high', 's'), (42, 'high', 'o'), (52, 'falling', 'l'), (144, 'falling')], room=1, on=[0, 144], at=ys, rot=[[0, 0, 0, 0, 'h'], [44, 0, 0, 0, 's'], [66, 20, 100, 8, 's'], [104, 200, 130, -10, 's'], [144, 330, 160, 6]], wind=[[0, .1, 'h'], [44, .1, 'o'], [56, -1.7]], light=[[0, 1.08, 1.04, .96, 's'], [80, 1, .62, .50, 's'], [124, .52, .36, .46]])
    [f.pix('crack', (22 + 3 * i, 46), room=1, at=(0, T0 + .06, 0), rot=[a, -90, 0], size=[20, 4], tint=[.75, .08, .16], other=[1, .6, .4], dots=110, seed=i + 1) for i, a in enumerate((10, 75, 140, 200, 265, 325))]; f.shake([24, .5, 4], [34, .8, 5], [44, 2, 8], [144, 3, 9]); f.pix('sigil', (0, 40), room=1, at=(0, T0 + 3.1, -.6), size=2.6, tint=[1, .86, .5], dots=64)
    for i in range(34):                                               # feathers: white, then red at the edge, then black
        t = 50 + i * 2.6; q = 0 if t < 72 else 1 if t < 100 else 2; x, z = (h_(i, 1) - .5) * 9, (h_(i, 2) - .5) * 9; f.pix('petal', (t, min(144, t + 26)), room=1, at=[[t, x * .3, Y(min(144, t)) + 1, z * .3, 'l'], [t + 26, x, Y(min(144, t)) - 14, z]], face=True, rot=[[t, 0, 0, i * 77, 'l'], [t + 26, 0, 0, i * 77 + 260]], size=.75 + .5 * h_(i, 3), tint=[[.95, .92, .84], [.62, .10, .12], [.05, .03, .07]][q], other=[[1, 1, 1], [1, .5, .4], [.45, .12, .20]][q], dots=18, solid=True)
    cam = [(0, 3.4, T0 + 1.0, 8.5, 0, T0 + 1.9, 0, 56, 0, 's'), (30, 1.2, T0 + 1.2, 5.4, 0, T0 + 1.6, 0, 48, 0, 's'), (43, .9, T0 + 1.3, 5.0, 0, T0 + 1.5, 0, 48, 2, 's')]
    cam += [(t, 3.4 * math.sin((t - 52) * .055), Y(t) + 6.8 - 2.6 * min(1, (t - 50) / 60), 3.4 * math.cos((t - 52) * .055) + 1.2, 0, Y(t) - 1.2, 0, 74 + (t - 52) * .08, (t - 52) * .5, 'l') for t in range(52, 144, 5)] + [(143.99, .2, Y(144) + 5, 4.4, 0, 0, 0, 80, 44, 'h')]
    f.cam(*cam, (144, 2.2, 3.4, 7.4, 0, .9, 0, 70, 5, 'o'), (164, 1.0, 1.5, 4.8, 0, 1.0, 0, 52, 0, 's'), (172, -.8, 1.4, 3.9, 0, 1.4, 0, 48, 0, 'h'), *[(k[0] + .01, *k[1:]) if i == 0 else k for i, k in enumerate(named(f, 172))])
    f.post('dark', (134, 156), v=[[134, 0, 'i'], [143, .9, 'h'], [144, .9, 'o'], [156, 0]]); f.post('mono', (144, 147), v=2, tint=[1, .86, .84])
    f.actor([(144, 'kneel', 'h'), (160, 'kneel', 's'), (174, 'beckon', 'l'), (196, 'beckon')], on=[144, 196], at=(0, 0, 0), wind=[[144, 1.6, 'o'], [168, .1]]); f.lump('ground', 'burst', (144, 188), at=(0, .3, 0), n=110, dir=[0, 1, 0], spread=.42, speed=.66, big=.6); f.lump(['blackstone', 'polished_blackstone_bricks', 'crying_obsidian'], 'wave', (144, 188), at=(0, 0, 0), r=13, r0=2.6, speed=1.1, high=1.0, dur=20); f.pix('ring', (144, 170), at=[0, .1, 0], rot=[0, -90, 0], size=[46], tint=[.8, .10, .20], other=[1, .75, .6], dots=140)
    [f.pix('petal', (146 + i, 196), at=[[146 + i, (h_(i, 1) - .5) * 9, 7 + 3 * h_(i, 2), (h_(i, 3) - .5) * 6, 'l'], [196, (h_(i, 4) - .5) * 9, .2, (h_(i, 3) - .5) * 6]], face=True, rot=[[146, 0, 0, i * 60, 'l'], [196, 0, 0, i * 60 + 300]], size=.55, tint=[.05, .03, .07], other=[.5, .12, .22], dots=16, solid=True) for i in range(20)]
    f.j['say'] = [84, 138]; f.sound(24, 'minecraft:block.glass.break', .8, .5).sound(44, 'minecraft:block.glass.break', 1.5, .4).sound(50, 'minecraft:item.elytra.flying', .5, .7).sound(144, 'minecraft:entity.generic.explode', 1.4, .5).sound(144, 'minecraft:block.bell.resonate', 1, .5); return f


ALL = dict(riha=riha, savior=savior, lucifara=lucifara)
if __name__ == '__main__':
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', len(f.j['things']), 'things')
