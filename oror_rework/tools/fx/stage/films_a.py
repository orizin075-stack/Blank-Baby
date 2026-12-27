"""films_a.py: the first two (the user: "背景を一振りで両断して降臨したりとか　円環がいきなり出現してそこからあらゆる光景の巡りを見せた後ですべてが収束した場所から降りてきたりとか")."""
from kit import *
import bodykit as K


def meadow():
    """Only for the previewer: a place like those the gods are met in."""
    g = np.random.default_rng(5); o, hy = land(150, 150, 60, 3, 'grass_block', 'dirt', rise=11, base=14, road='dirt_path', flat=16)
    for _ in range(70):
        x, z = int(g.integers(6, 144)), int(g.integers(6, 144))
        if abs(x - 75) > 15: tree(o, x, hy[z, x] + 1, z, 'oak_log', 'oak_leaves', g)
    for _ in range(900):
        x, z = int(g.integers(0, 150)), int(g.integers(0, 150)); abs(x - 75) > 3 and o.at[hy[z, x] + 1, z, x] == 0 and o.put(x, hy[z, x] + 1, z, ['short_grass', 'poppy', 'dandelion', 'short_grass', 'cornflower'][int(g.integers(0, 5))])
    for n, x, z in (('home_1', 34, 40), ('home_2', 98, 34), ('home_3', 30, 84), ('hall_1', 100, 74)): q = got('growth/folk/' + n); o.lay(q, x, int(hy[z + q.d // 2, x + q.w // 2]), z)
    GOT['films/meadow'] = o; return 'films/meadow'
def world(f, room=0, **kw): f.set(meadow(), at=(0, 0, 0), mid=(75, 15, 75), pre=True, room=room, **kw); f.room(room, sky=dict(top=[.36, .56, .95], low=[.68, .80, .98], lights=[dict(what='sun', at=[205, 38], size=16)]), fog=[70, 130])


def swordsman():
    """How he holds it (the user: "なんか刀の持ち方おかしくね"): the hand is put where it belongs and the blade told whither it points and which way its edge is; the elbow follows."""
    b = K.Body('kokuhaku'); mouth, down = b.at('saya'), b.along('saya', (0, 1, 0)); L = lambda q, **k: join(q, P(saya=[.30, 0, 0, 0, 0, 0, .75], **k))
    low = lambda l: L(b.hand('l', b.hand('r', join(step(l), P(torso=[.05, .08 * l, 0], head=[-.02, -.08 * l, 0])), (-6.6, 13.0, 1.6 - 1.2 * l)), (5.2, 13.6, 2.2 * l)), aim_r=[-.22, -.62, .75, -.05, -.75, -.62])          # the point low before him, the edge down
    q = {'walk_a': low(1), 'walk_b': low(-1)}
    s = join(P(torso=[.02, .34, 0], head=[.05, -.30, 0], leg_r=[-.22, 0, .07], leg_l=[.24, 0, -.07], shin_l=[.10, 0, 0])); s['saya'] = [.30, 0, 0]; tw = b.at('saya', pose=s); dn = b.along('saya', (0, 1, 0), s); lh = tw + np.array([.6, -.4, .8]); ed = [.1, .84, -.5]
    aim = [*(-dn * -1), *ed]
    q['blade_low'] = L(b.hand('l', b.hand('r', join(P(torso=[.02, .10, 0], leg_r=[-.10, 0, .06], leg_l=[.14, 0, -.06])), (-6.8, 13.0, 2.2)), (5.0, 14.0, 1.0)), aim_r=[-.20, -.66, .72, -.05, -.70, -.68])
    q['bring'] = L(b.hand('l', b.hand('r', s, tw - dn * 9.5 + np.array([-1.5, 0, 1.0]), bend=(-1, -.3, 0)), lh, bend=(1, -.4, -.4)), aim_r=aim)
    q['into'] = L(b.hand('l', b.hand('r', s, tw - dn * 9.0, bend=(-1, -.3, 0)), lh, bend=(1, -.4, -.4)), aim_r=aim)
    q['sheathed'] = L(b.hand('l', b.hand('r', s, tw - dn * 3.2, bend=(-1, -.3, 0)), lh, bend=(1, -.4, -.4)), aim_r=aim)
    e = P(torso=[.10, .12, 0], head=[-.02, -.10, 0], leg_r=[-.08, 0, .06], leg_l=[.10, 0, -.06]); q['easy'] = L(b.hand('l', b.hand('r', e, (-5.6, 13.6, .6)), b.at('saya', pose=e) + np.array([.6, -.4, .8]), bend=(1, -.4, -.4)))
    d = P(torso=[.26, .70, 0], head=[-.10, -.62, 0], leg_r=[-.95, 0, .10], shin_r=[1.0, 0, 0], leg_l=[.75, 0, -.10], shin_l=[.35, 0, 0], hips=[0, 0, 0, 0, 3.4, 0]); d['saya'] = [.30, 0, 0]; td, dd = b.at('saya', pose=d), b.along('saya', (0, 1, 0), d); q['draw'] = L(b.hand('l', b.hand('r', d, td - dd * 6 , bend=(-1, -.2, .2)), td + np.array([.6, -.4, .8]), bend=(1, -.4, -.4)), aim_r=[*dd, *ed])
    c = P(torso=[.20, -.62, 0], head=[-.10, .52, 0], leg_r=[-.80, 0, .20], shin_r=[.85, 0, 0], leg_l=[.80, 0, -.12], shin_l=[.25, 0, 0], hips=[0, 0, 0, 0, 3.2, 0]); q['cut_end'] = L(b.hand('l', b.hand('r', c, (-10.6, 20.5, 7.0), bend=(-1, -.4, 0)), (6.0, 14.5, -3.0)), aim_r=[-.88, .30, .36, -.30, .50, -.60])      # drawn from the left hip, through, to his right
    return q


def kokuhaku():
    f = Film('kokuhaku', 200); world(f); f.pose(**swordsman())
    # the night behind the world: black water, a way of stones, lanterns of blue fire, reeds, and the moon
    g = np.random.default_rng(11); o = B.Set(120, 40, 120); o.fill(0, 0, 0, 119, 1, 119, 'black_concrete'); o.fill(0, 2, 0, 119, 2, 119, 'water'); n = noise(120, 120, 14, 8) + .5 * noise(120, 120, 6, 9); y, z, x = o.grid()
    bank = (n[z, x] > 1.02) & (np.abs(x - 60) > 7); o.where(bank & (y <= 2), 'gray_concrete_powder'); o.where((n[z, x] > 1.14) & (np.abs(x - 60) > 8) & (y == 3), 'black_concrete_powder')
    for zz in range(2, 118):
        for xx in range(57, 63):
            if (zz % 3 != 2 or xx in (58, 60)) and g.random() < .93: o.put(xx, 2, zz, ['polished_deepslate', 'deepslate_tiles', 'polished_deepslate', 'cracked_deepslate_tiles'][int(g.integers(0, 4))])
    for zz in range(6, 116, 11):
        for s in (-1, 1): X = 60 + s * 6 - (s > 0); o.fill(X, 2, zz, X, 5, zz, 'polished_blackstone_wall'); o.put(X, 6, zz, 'soul_lantern'); o.put(X, 2, zz, 'chiseled_deepslate')
    for _ in range(420):
        X, Z = int(g.integers(1, 119)), int(g.integers(1, 119))
        if abs(X - 60) > 8 and n[Z, X] > 1.02:
            t = 3 if n[Z, X] <= 1.14 else 4
            for k in range(int(g.integers(1, 4))): o.put(X, t + k, Z, 'bamboo')
    for s, zz in ((-1, 34), (1, 58), (-1, 78)):                       # leaning, leafless, black
        X = 60 + s * 17; Z = zz
        for k in range(13): o.fill(X - s * (k // 3), 2 + k, Z, X - s * (k // 3) + (k < 4), 2 + k, Z, 'dark_oak_log')
        for a in range(5):
            for k in range(6): o.put(X - s * 4 + int(k * math.cos(a * 1.3)), 13 + a % 3 + k // 2, Z + int(k * math.sin(a * 1.3)), 'dark_oak_wood')
    m = made('kokuhaku_water', o); f.set(m, at=(0, 0, -30), mid=(60, 3, 60), room=1, amb=(.34, .42, .66), lamp=(.45, 1.05, 1.2))
    f.room(1, sky=dict(top=[.012, .018, .055], low=[.075, .11, .21], under=[.01, .015, .04], stars=.75, lights=[dict(what='moon', at=[180, 15], size=34, tint=[.92, .96, 1.05])]), fog=[28, 92])
    # the eye: still before an empty place; then it only gives way a little to him who comes
    f.cam((0, 2.2, .75, 14.5, 0, 3.2, 0, 62, -2, 'l'), (34, 1.5, .8, 12.6, 0, 3.0, 0, 60, 0, 'h'), (48, 1.5, .8, 12.6, 0, 3.0, 0, 60, 0, 's'), (84, .9, .85, 10.2, 0, 2.1, -4, 52, 3, 's'), (104, .75, 1.35, 4.6, .05, 1.62, 0, 38, 4, 's'), (117, .60, 1.55, 3.3, .05, 1.72, 0, 30, 5, 'h'),
          (118, -4.4, 2.6, 6.4, 0, 1.3, 0, 68, -8, 'e'), (152, -6.2, 3.0, 7.6, 0, 1.3, 0, 54, -2, 'h'), (152.01, -1.0, 1.42, 3.0, -.95, 1.52, 0, 46, 0, 'o'), (200, -1.25, 1.5, 3.4, -1.05, 1.52, 0, 46, 0, 'l'))
    # nobody; dead leaves; then the world is in two
    for i, (x, z, s) in enumerate(((-4, 6, .20), (3, 3, .16), (-2, 9, .24), (5, 7, .18), (1, 5, .14), (-6, 2, .2), (2, 10, .22))):
        f.pix('petal', (0, 37), at=[[0, x - 4, 1.0 + i % 3, z, 'l'], [37, x + 3.5, .3 + (i * .37) % 1.6, z + 1]], face=True, rot=[[0, 0, 0, i * 40, 'l'], [37, 0, 0, i * 40 + 200]], size=s, tint=[.62, .30, .12], other=[.86, .55, .25], dots=10, solid=True)
    A = -21
    f.post('cut', (34, 121), a=A, behind=1, front=5, v=[[34, 0, 0, 0, 0, 0, 'h'], [46, 0, 0, 0, 0, 0, 'o'], [56, .055, .006, 0, 0, .10, 's'], [80, .34, .56, 3.2, .05, .30, 's'], [110, .38, .66, 4, .06, .34, 'i'], [116, 0, 0, 0, 0, 0, 'h']], hot=[[34, 1, 'l'], [38, 1, 'o'], [46, .75], [80, .55], [115, .9], [116, 1, 'o'], [121, 0]], tint=[.80, .92, 1], edge=.006)
    f.post('mono', (33, 37), v=1, tint=[.96, .97, 1]); f.post('mono', (37, 40), v=2, tint=[.96, .97, 1])
    f.actor([(33, 'draw', 'e'), (37, 'cut_end', 'h'), (41, 'cut_end')], room=5, on=[33, 40], at=[[33, 2.6, 0, 6.2, 'o'], [40, -.9, 0, 7.6]], rot=[[33, 62, 0, 0, 'o'], [40, 24, 0, 0]], wind=1.4, bare=1)
    f.pix('arc', (34, 46), room=5, at=[.3, 1.2, 6.8], rot=[0, 0, A - 4], size=[13, 6.5], tint=[.42, .72, 1], other=[1, 1, 1], dots=150)
    for i in range(44):                                               # crumbs of the world's edge fall into the night
        q = (i / 43 - .5) * 2; h = [math.modf(math.sin(i * 7.7 + k * 51.3) * 43758.5)[0] % 1 for k in range(3)]; t = 47 + h[0] * 34
        f.lump(['grass_block', 'dirt', 'stone', 'oak_leaves'], 'burst', (t, t + 34), room=5, at=(q * 8.2, 3.0 + math.tan(math.radians(A)) * q * 8.2 * .92 - 1.0, 1.5), n=3, dir=[0, .6, -1], spread=.5, speed=.10, big=.20 + .22 * h[1], fall=.018)
    walk = [[62 + i * 6.0, 'walk_a' if i % 2 else 'walk_b', 's'] for i in range(6)]
    P_ = [(0, 'cut_end', 'h'), (54, 'cut_end', 's')] + walk + [(98, 'blade_low', 's'), (104, 'bring', 's'), (107, 'into', 'i'), (116, 'sheathed', 'h'), (140, 'sheathed', 's'), (152, 'easy', 'l'), (200, 'easy')]
    SH = dict(sheath=dict(bone='saya', at=[0, 0, 0], edge=[0, 0, -1]), bare=[[0, 1, 'h'], [104, 1, 's'], [107, .55, 'i'], [115.5, 0, 'h'], [116, -1]])
    way = [[0, 0, 0, -17, 0, 'h'], [58, 0, 0, -17, 'i'], [66, 0, 0, -15, 'l'], [92, 0, 0, -2.4, 'o'], [100, 0, 0, 0]]
    f.actor(P_, room=1, on=[34, 84], at=way, wind=[[34, .9, 's'], [70, 1.5, 's'], [100, .3]], light=[.62, .74, 1], **SH)
    f.actor(P_, room=5, on=[84, 121], at=way, wind=[[34, .9, 's'], [70, 1.5, 's'], [100, .3]], **SH)
    f.actor(P_, room=0, on=[121, 200], at=way, wind=[[116, 1.4, 'o'], [150, .15]], **SH)
    # out of the night the wind, and black leaves in it
    for i in range(26):
        h = [math.modf(math.sin(i * 12.9 + k * 78.2) * 43758.5)[0] % 1 for k in range(5)]; t = 52 + h[0] * 40
        f.pix('petal', (t, t + 16), room=5, at=[[t, (h[1] - .5) * 9, .6 + h[2] * 4.5, -13, 'i'], [t + 16, (h[1] - .5) * 13, .4 + h[2] * 5, 14]], face=True, rot=[[t, 0, 0, h[3] * 360, 'l'], [t + 16, 0, 0, h[3] * 360 + 300]], size=.16 + .2 * h[4], tint=[.12, .13, .2], other=[.55, .62, .85], dots=10, solid=True)
    # it is shut: the world is whole again, but for the ground
    c, s = math.cos(math.radians(A)), math.sin(math.radians(A))
    f.shake([46, .5, 3], [116, 2.6, 6]); f.post('flash', (116, 119), v=[[116, .85, 'o'], [119, 0]], tint=[.9, .96, 1])
    f.pix('line', (116, 140), at=[0, .08, 0], rot=[18, -90, 0], size=[46, 2.4], tint=[.35, .62, 1], other=[1, 1, 1], dots=260)
    f.pix('ring', (116, 142), at=[0, .1, 0], rot=[0, -90, 0], size=[34], tint=[.45, .68, 1], dots=128)
    f.lump('ground', 'wave', (116, 160), at=(0, 0, 0), r=11, r0=1.6, speed=.75, high=1.05, dur=14)
    f.lump('ground', 'burst', (116, 158), at=(0, .2, 0), box=[26, 0, 6], n=70, dir=[0, 1, 0], spread=.35, speed=.42, big=.42, fall=.032)
    f.sound(34, 'minecraft:item.trident.return', 1.2, 1.9).sound(46, 'minecraft:block.amethyst_block.break', 1.2, .5).sound(56, 'minecraft:block.portal.trigger', .35, .6).sound(116, 'minecraft:block.anvil.place', .5, 1.9).sound(116, 'minecraft:entity.lightning_bolt.impact', .8, 1.3)
    return f


def ring(name, R, thick, deep, pat):
    """A ring of blocks in the xy plane. pat(angle 0..1, across 0..1, z) -> its block."""
    n = int(R * 2 + 5); o = B.Set(n, n, deep); c = n / 2
    for y in range(n):
        for x in range(n):
            dx, dy = x + .5 - c, y + .5 - c; r = math.hypot(dx, dy)
            if R - thick <= r < R:
                for z in range(deep):
                    b = pat((math.atan2(dy, dx) / (2 * math.pi)) % 1, (r - R + thick) / thick, z, deep)
                    if b: o.put(x, y, z, b)
    return made(name, o)


def ouroboros():
    f = Film('ouroboros', 240); world(f)
    def big(a, k, z, d):
        s = a * 48 % 1; seg = int(a * 48); edge = z in (0, d - 1)
        if k > .80: return 'gold_block' if seg % 4 == 0 and s < .5 else 'quartz_bricks' if not edge else 'smooth_quartz'
        if k < .22: return 'gold_block' if edge else 'waxed_cut_copper' if seg % 2 else 'gold_block'
        if edge: return 'sea_lantern' if seg % 4 == 2 and .3 < k < .72 and .2 < s < .8 else 'lapis_block' if seg % 4 == 2 else 'blue_concrete' if (seg + int(k * 5)) % 3 else 'blue_terracotta'
        return 'polished_deepslate'
    def thin(a, k, z, d): seg = int(a * 36); return 'gold_block' if seg % 3 else 'pearlescent_froglight'
    def mid(a, k, z, d): seg = int(a * 40); return 'smooth_quartz' if seg % 5 else 'sea_lantern' if .3 < k < .8 else 'gold_block'
    r1, r2, r3 = ring('ring_big', 16, 4, 3, big), ring('ring_mid', 19.5, 1.6, 1, mid), ring('ring_thin', 23.5, 1.1, 1, thin); C = (0, 15, -12); HI, D = 15, 74
    lamp = (1, .85, .55)
    def rings(on, at, room, size, tint=None, spin=1, amb=(.95, .95, 1)):
        for s, m, k, w in ((r1, 1.5, 1.4, 0), (r2, .5, -2.3, 14), (r3, .5, 3.1, -16)):
            o = got(s); f.set(s, at=at, mid=(o.w / 2, o.h / 2, m), room=room, on=list(on), size=size, amb=amb, lamp=lamp, out=False, rot=[[on[0], w * 2.2, 0, 0, 'o'], [on[0] + 26, w, 0, 26 * k * 2.2 * spin, 'l'], [on[1], w, 0, (on[1] - on[0]) * k * spin * 1.6 + 26]], tint=tint)
    # ---- the lands: our own countries, one season and one hour to each
    g = np.random.default_rng(7); L = {}
    def country(n, keep, seed, top, under, trees, road, side, sky, fog, amb, lampc, extra=None, deep='stone', sea=None, rise=9):
        o, hy = land(150, D + 40, 96, seed, top, under, deep, rise=rise, base=8, road=road, roadw=4, flat=13, sea=sea); gg = np.random.default_rng(seed)
        if trees:
            for _ in range(46):
                x, z = int(gg.integers(5, 145)), int(gg.integers(5, D + 35)); abs(x - 75) > 12 and trees(o, x, hy[z, x] + 1, z, gg)
        if extra: extra(o, hy, gg)
        f.set(made(f'land_{n}', o), at=(0, HI - 17, C[2] - D * (n - 1) - D / 2 - 6), mid=(75, 9, D / 2 + 20), room=n, amb=amb, lamp=lampc)
        for k, x, z, yaw, sc in keep: q = got(k); f.set(k, at=(x, HI - 17 - 1, C[2] - D * (n - 1) - z), mid=(q.w / 2, 0, q.d / 2), rot=[yaw, 0, 0], size=sc, room=n, amb=amb, lamp=lampc)
        f.room(n, sky=sky, fog=fog)
    def lamps(post, lt, every=9):
        def go(o, hy, gg):
            for z in range(3, o.d - 2, every):
                for s in (-1, 1): x = 75 + s * 6; y = hy[z, x]; o.fill(x, y + 1, z, x, y + 3, z, post); o.put(x, y + 4, z, lt)
        return go
    cherry = lambda o, x, y, z, g: tree(o, x, y, z, 'cherry_log', 'cherry_leaves', g, 1); oak = lambda o, x, y, z, g: tree(o, x, y, z, 'oak_log', 'oak_leaves', g, 1); fir = lambda o, x, y, z, g: pine(o, x, y, z, g)
    def cactus(o, x, y, z, g): [o.put(x, y + k, z, 'cactus') for k in range(int(g.integers(2, 5)))]
    def maple(o, x, y, z, g): tree(o, x, y, z, 'dark_oak_log', ['orange_wool', 'red_wool', 'orange_terracotta', 'yellow_wool'][int(g.integers(0, 4))], g, 1)
    country(1, [('growth/folk_wa/keep', -50, 36, 90, 1), ('growth/folk_wa/hall_1', 24, 22, -90, 1), ('growth/folk_wa/hall_2', 26, 52, -90, 1)], 21, 'grass_block', 'dirt', cherry, 'gravel', 0, dict(top=[.42, .62, .95], low=[.98, .82, .84], lights=[dict(what='sun', at=[150, 20], size=22)]), [60, 170], (1.02, .97, .95), (1, .7, .4), lamps('spruce_fence', 'lantern'))
    country(2, [('growth/folk_sand/keep', 52, 38, -90, 1), ('growth/folk_sand/hall_1', -24, 18, 90, 1), ('growth/folk_sand/hall_3', -26, 50, 90, 1)], 22, 'sand', 'sandstone', cactus, 'smooth_sandstone', 0, dict(top=[.16, .45, .95], low=[.95, .88, .66], lights=[dict(what='sun', at=[180, 58], size=26)]), [70, 190], (1.12, 1.06, .92), (1, .7, .4), lamps('sandstone_wall', 'lantern'), deep='sandstone', rise=12)
    country(4, [('growth/folk_heian/keep', -54, 38, 90, 1), ('growth/folk_heian/hall_1', 26, 30, -90, 1)], 24, 'podzol', 'dirt', maple, 'gravel', 0, dict(top=[.30, .22, .46], low=[1.0, .56, .28], lights=[dict(what='sun', at=[165, 9], size=30, tint=[1, .72, .42])]), [50, 160], (1.02, .72, .52), (1, .62, .3), lamps('dark_oak_fence', 'lantern'))
    country(5, [('growth/folk_snow/keep', 52, 40, -90, 1), ('growth/folk_snow/hall_1', -25, 24, 90, 1), ('growth/folk_snow/hall_2', -25, 54, 90, 1)], 25, 'snow_block', 'dirt', fir, 'packed_ice', 0, dict(top=[.02, .04, .13], low=[.14, .22, .40], stars=.9, lights=[dict(what='moon', at=[190, 30], size=20)]), [40, 150], (.38, .48, .78), (1.1, .72, .36), lamps('spruce_fence', 'lantern', 7))
    def fires(o, hy, gg):
        for _ in range(60): x, z = int(gg.integers(3, 146)), int(gg.integers(3, o.d - 3)); abs(x - 75) > 9 and [o.put(x + a, hy[z, x] , z + b, 'lava') for a in range(3) for b in range(3)]
        lamps('polished_blackstone_wall', 'lantern', 8)(o, hy, gg)
    country(6, [('growth/dark/keep', -54, 40, 90, 1), ('growth/dark/hall_1', 26, 34, -90, 1)], 26, 'blackstone', 'blackstone', None, 'polished_blackstone_bricks', 0, dict(top=[.05, .008, .012], low=[.42, .07, .03], stars=0), [30, 130], (.42, .26, .26), (1.35, .5, .16), fires, deep='basalt', rise=14)
    # the sea, and ships in the air over it
    w = B.Set(150, 4, D + 40); w.fill(0, 0, 0, 149, 1, D + 39, 'dark_prismarine'); w.fill(0, 2, 0, 149, 2, D + 39, 'water'); f.set(made('land_3', w), at=(0, HI - 17, C[2] - D * 2 - D / 2 - 6), mid=(75, 3, D / 2 + 20), room=3, amb=(1.0, .82, .78)); f.room(3, sky=dict(top=[.16, .22, .55], low=[1.0, .66, .50], lights=[dict(what='sun', at=[180, 6], size=34, tint=[1, .8, .55])]), fog=[70, 190])
    for k, x, y, z, yaw, sc in (('fleet/folk', -26, 20, 24, 200, 1), ('fleet/folk_wa', 27, 12, 44, 160, 1), ('fleet/dark', 34, 34, 66, -30, 1), ('fleet/folk_kara', -36, 8, 62, 185, 1)): q = got(k); f.set(k, at=(x, y, C[2] - D * 2 - z), mid=(q.w / 2, q.h / 2, q.d / 2), rot=[yaw, 0, 0], room=3, size=sc, amb=(1.0, .82, .78))
    for i, (x, y, z) in enumerate(((-24, 21, 30), (26, 14, 48), (31, 32, 60), (-10, 24, 40))): f.pix('star', (80 + i * 2, 90 + i * 2), room=3, at=[x, y, C[2] - D * 2 - z], face=True, size=9, tint=[1, .55, .2], dots=24)
    # the last: nothing but stars, and islands of the End
    e = B.Set(150, 60, D + 40); ge = np.random.default_rng(3)
    for _ in range(26):
        x, y, z, r = int(ge.integers(8, 142)), int(ge.integers(6, 50)), int(ge.integers(8, D + 32)), 3 + ge.random() * 6
        if abs(x - 75) < 16 and abs(y - 26) < 16: continue
        yy, zz, xx = e.grid(); e.where(((xx - x) ** 2 + (zz - z) ** 2) / r ** 2 + np.where(yy > y, 9, .55) * (yy - y) ** 2 / r ** 2 < 1, 'end_stone')
        if r > 6: [e.put(x, y + 2 + k, z, 'purpur_pillar') for k in range(9)]; e.put(x, y + 11, z, 'end_rod')
    f.set(made('land_7', e), at=(0, HI - 26, C[2] - D * 6 - D / 2 - 6), mid=(75, 0, D / 2 + 20), room=7, amb=(.60, .52, .85)); f.room(7, sky=dict(top=[.03, .012, .07], low=[.09, .04, .17], under=[.02, .01, .05], stars=1), fog=[60, 200])
    # ---- the rings, one behind the other: in each the next land
    cross = [54, 76, 92, 104, 113, 119, 124, 128]; zs = [C[2] - D * i for i in range(8)]
    rings((16, 158), C, 0, [[16, 0, 'b'], [23, 1, 'h'], [134, 1, 'i'], [150, .03, 'h'], [158, .03]])
    for i in range(1, 8): rings((max(20, cross[i] - 74), cross[i] + 1), (0, HI, zs[i]), i, 1, spin=1.3)
    f.pane(1, (22, 55), at=C, size=[[22, 0, 'b'], [32, 12.2]], room=0, edge=[1, .85, .5])
    for i in range(1, 7): f.pane(i + 1, (20, cross[i] + 1), at=(0, HI, zs[i]), size=12.2, room=i, edge=[1, .85, .5])
    f.pane(0, (60, cross[7] + 1), at=(0, HI, zs[7]), size=12.2, room=7, edge=[1, .85, .5])
    back = zs[7] - 44; f.j['rooms']['0']['shift'] = [[0, 0, 0, 0, 'h'], [58, 0, 0, back]]
    f.base((0, 0), *[(cross[i], i + 1) for i in range(7)], (cross[7], 0))
    k = [(0, 1.4, .8, 15, 0, 6.5, -10, 70, -4, 's'), (16, 1.1, .9, 13.6, 0, 11, -12, 72, -3, 'e'), (30, .7, 1.2, 14.6, 0, 12.6, -12, 76, 2, 's'), (44, .2, 9, 7, 0, 14, -30, 76, 6, 'c'), (54, 0, HI, zs[0], 0, HI - .5, zs[0] - 40, 78, 4, 'c')]
    for i in range(1, 8): sw = 1.6 if i % 2 else -1.6; k.append(((cross[i - 1] + cross[i]) / 2, sw * 1.4, HI + (2.5 if i % 2 else 3.5), (zs[i - 1] + zs[i]) / 2, -sw * 5, HI - 2.5, zs[i] - 6, 82 + i, -sw * 7, 'c')); k.append((cross[i], 0, HI, zs[i], 0, HI, zs[i] - 40, 84 + i, 0, 'c'))
    b = back; k += [(133, .4, 9, b + 24, 0, 13, b - 12, 78, 0, 'c'), (139, 1.1, .9, b + 13.6, 0, 13, b - 12, 72, -3, 's'), (152, .8, 1.0, b + 11.5, 0, 13.6, b - 12, 60, 0, 's'), (176, -4.5, 1.1, b + 7.5, 0, 4.5, b, 60, -6, 's'), (184, -5.2, 3.2, b + 8.4, 0, 1.1, b, 60, -6, 's'), (201, -7.2, 5.6, b + 10.5, 0, .7, b, 60, -2, 'h'), (201.01, -1.0, 1.42, b + 3.2, -.95, 1.52, b, 46, 0, 'o'), (240, -1.3, 1.5, b + 3.7, -1.05, 1.52, b, 46, 0, 'l')]
    f.cam(*k)
    # it is there, all at once
    f.pix('ring', (16, 34), at=C, face=True, size=[[16, 30, 'o'], [34, 74]], tint=[1, .72, .25], dots=128); f.pix('rays', (16, 40), at=[C[0], C[1], C[2] + 2], face=True, size=64, tint=[1, .75, .35], dots=150); f.shake([16, 2.4, 6], [cross[0], 1.2, 5], [152, 2.2, 6], [182, 1.8, 6]); f.post('flash', (16, 20), v=[[16, .8, 'o'], [20, 0]], tint=[1, .95, .8])
    f.lump(['gold_block', 'smooth_quartz', 'lapis_block', 'quartz_bricks'], 'gather', (10, 17), at=C, n=70, speed=3.2, big=.8, dir=[0, 0, 1], spread=1)
    for c in cross[:7]: f.post('blur', (c - 3, c + 4), v=[[c - 3, 0, 'i'], [c, .30, 'o'], [c + 4, 0]])
    f.post('flash', (cross[7] - 3, cross[7] + 6), v=[[cross[7] - 3, 0, 'i'], [cross[7], .9, 'o'], [cross[7] + 6, 0]], tint=[1, .97, .9])
    # all of them, small, go round it and into it
    M = [('growth/folk_wa/keep', (1.05, .95, .95)), ('growth/folk_sand/keep', (1.1, 1.05, .95)), ('fleet/folk', (1, .9, .85)), ('growth/folk_heian/keep', (1, .8, .6)), ('growth/folk_snow/keep', (.7, .8, 1.05)), ('growth/dark/keep', (.8, .55, .5))]
    for i, (k2, am) in enumerate(M):
        k2 = made('ouroboros_toy_' + str(i), B.small(got(k2), 3 if 'keep' in k2 else 2)); big_ = 3 if 'fleet' not in M[i][0] else 2; q = got(k2); a0 = i / 6 * 2 * math.pi; tr = []
        for j in range(13): t = 131 + j * 1.7; u = j / 12; a = a0 + u * 7.5; rr = 17 * (1 - u ** 2.4) + .05; tr.append([t, C[0] + math.cos(a) * rr, C[1] + math.sin(a) * rr, C[2] + 3 + 2 * math.sin(a * 2), 'l'])
        f.set(k2, at=tr, mid=(q.w / 2, q.h / 2, q.d / 2), on=[131, 152], size=[[131, .02 * big_, 'o'], [136, (.085 if big_ == 3 else .13) * big_, 's'], [146, .07 * big_, 'i'], [151.5, .002]], rot=[[131, i * 60, 14, 0, 'l'], [152, i * 60 + 420, 14, 0]], amb=am, room=0)
    f.lump(['cherry_leaves', 'sand', 'orange_wool', 'snow_block', 'blackstone', 'end_stone', 'grass_block', 'gold_block'], 'gather', (132, 152), at=C, n=120, speed=1.5, big=.6, delay=8)
    f.post('tone', (134, 153), v=[[134, 0, 's'], [150, .75, 'h'], [153, .75]], tint=[1, .86, .58]); f.post('pull', (140, 154), at=[C[0], C[1], b + C[2]], v=[[140, 0, 'i'], [152, .62, 'h'], [154, .62]], tint=[1, .8, .4]); f.post('dark', (134, 172), v=[[134, 0, 's'], [150, .35, 'h'], [152, 1, 'o'], [158, .45, 's'], [172, 0]])
    f.post('flash', (152, 160), v=[[152, 1, 'o'], [160, 0]], tint=[1, .96, .86])
    # and out of that place he comes down
    dn = [[152, C[0], C[1] - 1.2, C[2], 's'], [181, 0, 0, 0, 'l'], [236, 0, 0, 0]]
    f.pix('star', (150, 172), at=C, face=True, size=[[150, 26, 'o'], [160, 15, 's'], [172, 1]], tint=[1, .72, .25], dots=40, go=.5); f.pix('beam', (153, 190), at=[[153, C[0], 14, C[2], 's'], [181, 0, 14, 0]], face=True, size=[4.6, 30], tint=[1, .74, .3], dots=20, go=[[153, 0, 'l'], [158, .3, 'l'], [180, .6, 'l'], [190, 1]])
    for m, sz, sp in ((r1, .20, 5), (r3, .16, -8)): q = got(m); f.set(m, on=[153, 200], at=[[153, C[0], C[1], C[2] - .6, 's'], [181, 0, 1.5, -.7, 's'], [200, 0, 1.6, -.7]], mid=(q.w / 2, q.h / 2, 1.5 if m == r1 else .5), size=[[153, .01, 'b'], [160, sz, 's'], [184, sz * .52, 'i'], [199, .004]], rot=[[153, 0, 0, 0, 'l'], [200, 0, 0, sp * 47]], lamp=lamp, out=False)
    f.actor([(152, 'fold', 'h'), (156, 'fold', 's'), (166, 'cross', 's'), (178, 'cross', 's'), (184, 'stand', 's'), (194, 'offer', 's'), (236, 'offer')], on=[152, 236], at=dn, size=[[152, .15, 'o'], [160, 1]], wind=[[152, -1.3, 's'], [176, -.9, 'o'], [190, .1]])
    f.pix('sigil', (178, 214), at=[0, .06, 0], rot=[0, -90, 0], size=[13], tint=[1, .72, .25], dots=120); f.pix('ring', (182, 206), at=[0, .1, 0], rot=[0, -90, 0], size=[34], tint=[1, .75, .3], dots=128)
    for i, bl in enumerate((['cherry_leaves', 'pink_wool'], ['grass_block', 'moss_block'], ['orange_wool', 'yellow_wool', 'red_wool'], ['snow_block', 'powder_snow'])): f.lump(bl, 'wave', (182 + i * 5, 238), at=(0, 0, 0), r=14, r0=1.5, speed=.80, high=.62, dur=11)
    f.sound(16, 'minecraft:block.bell.resonate', 1.4, .5).sound(16, 'minecraft:entity.warden.sonic_boom', .7, .6); [f.sound(c, 'minecraft:entity.ender_eye.launch', .9, .7 + i * .12) for i, c in enumerate(cross[:7])]; f.sound(140, 'minecraft:block.beacon.power_select', 1, .5).sound(152, 'minecraft:entity.generic.explode', .9, .7).sound(182, 'minecraft:block.bell.use', 1.2, .6)
    return f


ALL = dict(kokuhaku=kokuhaku, ouroboros=ouroboros)
if __name__ == '__main__':
    import subprocess
    S = sys.argv[1]
    for w in sys.argv[2].split(','):
        f = ALL[w](); d = f'{S}/film_{w}'; f.pack(d)
        if 'trim' in sys.argv: f.trim(d); f.pack(d); print(os.path.getsize(f.save()), 'bytes', sum(1 for _ in f.j['things']), 'things')
