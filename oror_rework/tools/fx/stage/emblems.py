"""emblems.py: what each god has about him when he fights, and when his name is said: one large sign of his own, out of blocks, that nobody else has (docs/mobs_of_the_world_ja.md: from afar one must know who that is).
Written to overlay/.../emblems/<who>.json for client/Emblem.java; films get theirs from add(). He stands at (0, 0, 0) and looks along +z; one block is one block of the world for somebody of 1.95 (Emblem scales it by his height)."""
from kit import *
from films_f import dyed

def S_(w, h, d, *fills):
    q = B.Set(w, h, d)
    for f in fills: q.fill(*f)
    return q
def put(name, q): return 'films/emb_' + name if 'films/emb_' + name in GOT else made('emb_' + name, q)
def disc(R, d, pat, W=None):
    q = B.Set(2 * R + 1, 2 * R + 1, d)
    for y in range(2 * R + 1):
        for x in range(2 * R + 1):
            r, a = math.hypot(x - R, y - R), (math.atan2(y - R, x - R) + math.pi) / (2 * math.pi)
            for z in range(d): b = pat(r / R, a, z); b and q.put(x, y, z, b)
    return q
P_ = lambda s, at=(0, 1.3, -.7), size=.1, rot=(0, 0, 0), **k: dict(s=s, at=list(at), size=size, rot=list(rot), **k)
def ring(n, s, r, speed, size, y=1.2, z=0, plane='h', **k): return [P_(s[i % len(s)] if isinstance(s, list) else s, (0, y, z), size, ring=[r, speed, 360 / n * i, plane], late=i / n * .6, **k) for i in range(n)]
E = {}
def emblem(fn): E[fn.__name__] = fn; return fn


@emblem
def tenki():                                                            # a throne's back of light: nine blades of gold, the middle one the highest
    o = []
    for i in range(9): a = (i - 4) * 17; h = 23 - abs(i - 4) * 2; q = S_(3, h, 1, (0, 2, 0, 2, h - 5, 0, 'gold_block'), (1, 0, 0, 1, h - 1, 0, 'shroomlight')); o.append(P_(put(f'ray{h}', q), (-math.sin(math.radians(a)) * .75, 1.15 + math.cos(math.radians(a)) * .75, -.62 - .03 * abs(i - 4)), .085, (0, 0, a), late=abs(i - 4) / 5))
    return o
@emblem
def savior():                                                           # a second pair of wings, of nothing but light: six feathers to a side, apart
    o = []
    for i in range(6):
        h = 26 - i * 3; q = S_(4, h, 1, (0, 1, 0, 2, h - 3, 0, 'smooth_quartz'), (1, 0, 0, 1, h - 1, 0, 'sea_lantern'), (3, 2, 0, 3, h - 6, 0, 'light_blue_concrete')); m = B.Set(4, h, 1); m.at = q.at[:, :, ::-1].copy(); m.pal, m.idx = list(q.pal), dict(q.idx)
        for s in (-1, 1): a = -s * (34 + i * 17); o.append(P_(put(f'feather{h}{"l" if s < 0 else "r"}', q if s > 0 else m), (s * (.55 + .16 * i), 1.55 - .13 * i, -.55 - .05 * i), .082, (0, 0, a), late=i / 7, bob=[.05, .10, i]))
    return o
@emblem
def ain_sof_aur():                                                      # worlds, each in its glass
    o = []
    for i in range(5): o += [P_(f'films/ain_world{i}', (0, 1.5, -.2), .030, ring=[2.1, .8, 72 * i, 'h'], spin=[1.5, 0, 0], late=i / 6, mid=[12.5, 5, 12.5]), P_('films/ain_glass', (0, 1.5, -.2), .048, ring=[2.1, .8, 72 * i, 'h'], spin=[-.6, 0, 0], late=i / 6)]
    return o
@emblem
def arcana():                                                           # eight cards of twenty-two, as a fan at her back
    N = ['sun', 'moon', 'star', 'tower', 'wheel', 'death', 'fool', 'lovers']; return [P_('films/arcana_' + n, (0, 1.2, -.9), .056, ring=[2.05, .45, 45 * i, 'v'], late=i / 9, mid=[6.5, 10.5, 1]) for i, n in enumerate(N)]
@emblem
def magna_mater():                                                      # she stands in a flower
    return [P_('films/magna_petal' + str(r), (math.sin(a) * [.5, .42, .30][r], .06 + .05 * r, math.cos(a) * [.5, .42, .30][r]), [.115, .105, .10][r], (math.degrees(a), [80, 64, 40][r], 0), mid=[[6.5, 5.5, 4.5][r], 0, 1], late=.3 * r, frm=[0, .05, 0]) for r, n in enumerate((8, 8)) for i in range(n) for a in [(i + r * .5) / n * 2 * math.pi]]
@emblem
def riha():                                                             # what she says is there: letters of gold go round her
    from films_d import letter
    return [P_(letter(c, 'gold_block', 'yellow_concrete', deep=2, size=20), (0, 1.45, 0), .040, ring=[1.55, -1.1, 72 * i, 'h'], face=True, late=i / 6, bob=[.10, .09, i * 1.3]) for i, c in enumerate('歌光花星道')]
@emblem
def ouroboros():                                                        # three rings, each in another's bend
    Q = lambda a, b: lambda k, t, z: (a if int(t * 48) % 6 else b) if .90 < k <= 1.02 else None; return [P_(put('hoop0', disc(17, 1, Q('gold_block', 'shroomlight'))), (0, 1.25, -.3), .115, (0, 18, 0), spin=[0, 0, 1.2]), P_(put('hoop1', disc(17, 1, Q('smooth_quartz', 'sea_lantern'))), (0, 1.25, -.3), .098, (52, 0, 0), spin=[.9, 0, 0], late=.3), P_(put('hoop2', disc(17, 1, Q('blue_concrete', 'gold_block'))), (0, 1.25, -.3), .134, (0, 72, 0), spin=[0, 0, -.8], late=.6)]
@emblem
def kokuhaku():                                                         # the moon at his back, cut in two
    def half(s): return lambda k, a, z: None
    q = [B.Set(33, 33, 1), B.Set(33, 33, 1)]
    for y in range(33):
        for x in range(33):
            r = math.hypot(x - 16, y - 16)
            if r < 16.2: c = (y - 16) - (x - 16) * .42; q[0 if c > .4 else 1].put(x, y, 0, 'white_concrete' if r < 14.8 and h2(x // 3, y // 3) > .22 else 'light_blue_concrete' if r >= 15.4 else 'white_concrete' if r >= 14.8 else 'light_gray_concrete') if abs(c) > .4 else None
    return [P_(put('moon_up', q[0]), (.24, 1.62, -1.15), .118, (0, 0, 0), mid=[16.5, 16.5, .5], bob=[.05, .05, 0], frm=[0, 1.5, -1.15], amb=[.88, 1.0, 1.14]), P_(put('moon_lo', q[1]), (-.24, 1.38, -1.15), .118, (0, 0, 0), mid=[16.5, 16.5, .5], bob=[-.05, .05, 0], frm=[0, 1.5, -1.15], amb=[.88, 1.0, 1.14])]
def h2(x, y): return (math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1
@emblem
def elseria():                                                          # a constellation overhead, its stars joined with lines
    ST = [(-2.1, 2.0), (-1.35, 2.75), (-.55, 2.45), (.15, 3.15), (.95, 2.65), (1.6, 3.0), (2.15, 2.15)]; o = [P_(put('star', S_(5, 5, 1, (2, 0, 0, 2, 4, 0, 'sea_lantern'), (0, 2, 0, 4, 2, 0, 'sea_lantern'), (1, 1, 0, 3, 3, 0, 'light_blue_concrete'), (2, 2, 0, 2, 2, 0, 'sea_lantern'))), (x, y, -.6), .065 + .02 * (i % 3 == 0), (0, 0, 0), spin=[0, 0, 1.0 if i % 2 else -1.0], late=i / 9, frm=[0, 1.6, -.6]) for i, (x, y) in enumerate(ST)]
    for i in range(6): (x0, y0), (x1, y1) = ST[i], ST[i + 1]; L = math.hypot(x1 - x0, y1 - y0) - .36; o.append(P_(put('line', S_(1, 1, 10, (0, 0, 0, 0, 0, 9, 'light_blue_concrete'))), ((x0 + x1) / 2, (y0 + y1) / 2, -.6), [.022, .022, L / 10], (90, 0, 0) if abs(y1 - y0) < 1e-6 else (90, -math.degrees(math.atan2(y1 - y0, x1 - x0)), 0), late=(i + 1) / 8, frm=[0, 1.6, -.6]))
    return o
@emblem
def valeria():                                                          # two hands of iron, ready for work
    return [P_('films/valeria_hand', (s * 1.75, 1.35, .15), .088, (s * -18, -50, s * 12), mid=[5.5, 1, 4], bob=[.12, .08, 0 if s > 0 else 2], frm=[s * .3, 1.0, -.6], late=.2 * (s > 0)) for s in (-1, 1)] + [P_(put('spanner', S_(5, 16, 1, (2, 0, 0, 2, 12, 0, 'iron_block'), (1, 11, 0, 3, 13, 0, 'iron_block'), (0, 13, 0, 1, 15, 0, 'iron_block'), (3, 13, 0, 4, 15, 0, 'iron_block'), (1, 0, 0, 3, 2, 0, 'waxed_cut_copper'))), (0, 1.5, -.75), .085, (0, 0, 40)), P_(put('hammer', S_(9, 16, 3, (4, 0, 1, 4, 12, 1, 'dark_oak_planks'), (1, 11, 0, 7, 14, 2, 'iron_block'), (0, 12, 0, 0, 13, 2, 'waxed_cut_copper'), (8, 12, 0, 8, 13, 2, 'waxed_cut_copper'))), (0, 1.5, -.72), .085, (0, 0, -40))]
@emblem
def huang_linghua():                                                    # eight signs in a ring, and round her two ropes of water
    T = [7, 3, 5, 1, 6, 2, 4, 0]; o = []
    for i, t in enumerate(T): q = B.Set(9, 7, 1); [q.fill(0, y * 3, 0, 8, y * 3, 0, 'gold_block') if t >> y & 1 else (q.fill(0, y * 3, 0, 3, y * 3, 0, 'gold_block'), q.fill(5, y * 3, 0, 8, y * 3, 0, 'gold_block')) for y in range(3)]; o.append(P_(put(f'sign{t}', q), (0, 1.4, -.9), .058, ring=[1.7, .6, 45 * i, 'v'], roll=True, late=i / 9))
    for i in range(22): o.append(P_(f'films/huang_drop{i % 4}', (0, .25 + i * .105, 0), .11 + .05 * (i % 3) / 2, ring=[1.15 - .018 * i, 3.4, i * 31 + (180 if i % 2 else 0), 'h'], spin=[2, 3, 0], late=i / 24))
    return o
@emblem
def ferdinand():                                                        # a railway of his own, once round him
    q = B.Set(41, 1, 41)
    for z in range(41):
        for x in range(41): r = math.hypot(x - 20, z - 20); a = (math.atan2(z - 20, x - 20) + math.pi) / 6.2832; (abs(r - 19) < .55 or abs(r - 16) < .55) and q.put(x, 0, z, 'iron_block'); 15 < r < 20 and int(a * 72) % 3 == 0 and q.put(x, 0, z, 'dark_oak_planks') if q.at[0, z, x] == 0 else None
    return [P_(put('rails', q), (0, .16, 0), .098, mid=[20.5, 0, 20.5], frm=[0, .1, 0]), P_('films/ferdinand_engine', (0, .26, 0), .046, ring=[1.72, 3.0, 0, 'h'], along=True, mid=[3.5, 0, 10])] + [P_('films/ferdinand_car', (0, .26, 0), .044, ring=[1.72, 3.0, 30 * (i + 1), 'h'], along=True, mid=[3.5, 0, 7.5]) for i in range(3)]
@emblem
def nortia():                                                           # dice in the air, and a ball or two
    b = lambda c, n: put('ball_' + n, S_(5, 5, 5, (1, 0, 1, 3, 4, 3, c), (0, 1, 1, 4, 3, 3, c), (1, 1, 0, 3, 3, 4, c)))
    return [P_('films/nortia_die', (0, 1.0, 0), .062, ring=[1.35, 2.2, 90 * i, 'h'], spin=[3 + i, 2.4, 1.1], bob=[.55, .16, i * 1.6], late=i / 6) for i in range(4)] + [P_(b(c, str(i)), (0, 1.35, 0), .062, ring=[1.0, -3.0, 120 * i + 30, 'h'], bob=[.7, .19, i * 2.1], late=.5 + i / 8) for i, c in enumerate(('red_concrete', 'blue_concrete', 'yellow_concrete'))]
@emblem
def lucifara():                                                         # a rose window, broken, and still in its place
    C = ['red_concrete', 'purple_concrete', 'magenta_concrete', 'crimson_nylium']; R = 15; q = B.Set(2 * R + 1, 2 * R + 1, 1); sh = [B.Set(2 * R + 1, 2 * R + 1, 1) for _ in range(7)]
    for y in range(2 * R + 1):
        for x in range(2 * R + 1):
            r, a = math.hypot(x - R, y - R) / R, (math.atan2(y - R, x - R) + math.pi) / 6.28318
            if r > 1.03: continue
            fr = r > .90 or abs(r - .52) < .045 or r < .12 or abs((a * 12) % 1 - .5) > .5 - .05 / max(r, .14); sh[int(a * 7) % 7].put(x, y, 0, 'polished_blackstone' if fr else C[(int(a * 12) + (r > .52)) % 4])
    return [P_(put(f'pane{i}', s), (math.cos((i + .5) / 7 * 6.2832 + math.pi) * .20, 1.6 + math.sin((i + .5) / 7 * 6.2832 + math.pi) * .20 - (.35 if i == 2 else 0), -.95 + .07 * (i % 3)), .128, ((i % 3 - 1) * 7, (i % 2) * 6, (i % 3 - 1) * 4 + (12 if i == 2 else 0)), mid=[R + .5, R + .5, .5], bob=[.045, .06, i], late=i / 9, frm=[0, 1.6, -.95]) for i, s in enumerate(sh)]
@emblem
def taika():                                                            # the ground does not stay where it was: rocks, lifted by nothing but him
    K = lambda i, w: put(f'rock{i}', (lambda q: (q.where(((np.meshgrid(np.arange(w), np.arange(w), np.arange(w), indexing='ij')[0] - (w - 1) / 2) ** 2 + (np.meshgrid(np.arange(w), np.arange(w), np.arange(w), indexing='ij')[1] - (w - 1) / 2) ** 2 * 1.4 + (np.meshgrid(np.arange(w), np.arange(w), np.arange(w), indexing='ij')[2] - (w - 1) / 2) ** 2 * .9) < (w / 2) ** 2 * (1 - .3 * h2(i, 3)), 'stone' if i % 3 else 'magma_block'), q)[1])(B.Set(w, w, w)))
    return [P_(K(i % 5, 5 + i % 5 // 2 * 2), (0, .35 + 1.5 * h2(i, 1), 0), .062 + .04 * h2(i, 2), ring=[1.75 + .6 * h2(i, 4), 1.1, 30 * i, 'h'], spin=[1.2, .8, 0], bob=[.14, .10, i], late=h2(i, 5) * .8, frm=[0, -.3, 0]) for i in range(12)]
@emblem
def mary_sue():                                                         # her own book, open at her back, a leaf of it always turning
    q = B.Set(34, 22, 3); q.fill(0, 0, 0, 33, 21, 0, 'blue_concrete'); [q.fill(*a, 'gold_block') for a in ((0, 0, 0, 33, 0, 0), (0, 21, 0, 33, 21, 0), (0, 0, 0, 0, 21, 0), (33, 0, 0, 33, 21, 0))]; q.fill(1, 1, 1, 32, 20, 1, 'white_concrete'); q.fill(16, 1, 1, 17, 20, 1, 'light_gray_concrete'); [q.fill(x0, y, 2 - 1, x0 + 11 - int(h2(y, x0) * 5), y, 1, 'gray_concrete') for x0 in (3, 19) for y in range(4, 19, 2)]
    l = B.Set(8, 20, 1); l.fill(0, 0, 0, 7, 19, 0, 'white_concrete'); [l.fill(1, y, 0, 6 - int(h2(y, 7) * 3), y, 0, 'gray_concrete') for y in range(3, 18, 2)]
    return [P_(put('book', q), (0, 1.45, -.85), .088, (0, -8, 0), mid=[17, 11, 0], bob=[.05, .06, 0]), P_(put('leaf', l), (0, 1.45, -.72), .088, (0, -8, 0), mid=[0, 10, .5], flap=[-160, -20, 46], bob=[.05, .06, 0], late=.4)]
@emblem
def gokuka():                                                           # one great flower over him, like an umbrella; it sheds
    q = S_(9, 17, 2, (3, 0, 0, 5, 3, 0, 'crimson_nylium'), (2, 3, 0, 6, 12, 0, 'nether_wart_block'), (1, 5, 0, 7, 11, 0, 'nether_wart_block'), (3, 12, 0, 5, 15, 0, 'red_concrete'), (4, 0, 1, 4, 13, 1, 'red_concrete')); o = [P_(put('camellia', q), (math.sin(a) * .16, 2.62, math.cos(a) * .16 - .25), .115, (math.degrees(a), 74, 0), mid=[4.5, 0, 1], late=i / 14, frm=[0, 2.5, -.25]) for i in range(8) for a in [i / 8 * 6.2832]]; o.append(P_(put('stamen', S_(3, 4, 3, (1, 0, 1, 1, 3, 1, 'gold_block'), (0, 2, 0, 2, 2, 2, 'yellow_concrete'))), (0, 2.38, -.25), .10))
    return o + [P_(put('petal', S_(2, 1, 3, (0, 0, 0, 1, 0, 2, 'red_concrete'))), (0, 1.2 + .8 * h2(i, 2), -.2), .075, ring=[.9 + .7 * h2(i, 1), 1.3, 36 * i, 'h'], spin=[2, 3, 1], bob=[.7, .035, i * .9], late=.5) for i in range(10)]
@emblem
def merlinus():                                                         # books, up and round, in a screw
    return [P_('films/merlinus_book_' + 'abcd'[i % 4], (0, .35 + i * .155, 0), .076, ring=[1.35, 1.6, i * 40, 'h'], face=True, bob=[.05, .12, i], late=i / 16, mid=[2, 2.5, 1]) for i in range(14)] + [P_(put('circle', disc(17, 1, lambda k, a, z: 'light_blue_concrete' if .93 < k < 1.02 or .74 < k < .80 or (.80 <= k <= .93 and int(a * 36) % 3 == 0) else None)), (0, 2.75, -.1), .082, (0, -90, 0), spin=[0, 0, 1.0], late=.5)]
@emblem
def hakyoku():                                                          # what comes up out of the ground wherever she stands: a throne of points
    o = []
    for i in range(11): a = (i - 5) * 19; h = 30 - abs(i - 5) * 4 + (i % 2) * 4; h = max(8, h); q = S_(3, h, 3, (0, 0, 0, 2, h // 2, 2, 'obsidian'), (0, 0, 1, 2, int(h * .75), 1, 'obsidian'), (1, 0, 0, 1, int(h * .75), 2, 'crying_obsidian'), (1, 0, 1, 1, h - 1, 1, 'purple_concrete')); o.append(P_(put(f'spike{h}', q), (math.sin(math.radians(a)) * 1.25, 0, -math.cos(math.radians(a)) * 1.05 - .1), .098, (0, -(7 + abs(i - 5)) * math.cos(math.radians(a)), -a * .34), mid=[1.5, 0, 1.5], late=abs(i - 5) / 7, frm=[math.sin(math.radians(a)) * 1.25, -2.4, -math.cos(math.radians(a)) * 1.05 - .1], whole=True))
    return o
@emblem
def shinra():                                                           # her garden goes where she goes: a bed of flowers round her feet, and butterflies of petals
    R = 17; q = B.Set(2 * R + 1, 3, 2 * R + 1); F = ['poppy', 'cornflower', 'pink_tulip', 'white_tulip', 'allium', 'oxeye_daisy']
    for z in range(2 * R + 1):
        for x in range(2 * R + 1):
            r = math.hypot(x - R, z - R); a = math.atan2(z - R, x - R)
            if 11.4 < r < 16.4: q.put(x, 0, z, 'moss_block'); h2(x, z) > .35 and q.put(x, 1, z, F[int((a + math.pi) / 6.2832 * 12) % 6])
            elif 10.4 < r <= 11.4 or 16.4 <= r < 17.4: q.put(x, 0, z, 'smooth_quartz')
    return [P_(put('garden', q), (0, .02, 0), .098, mid=[R + .5, 0, R + .5], spin=[.35, 0, 0], frm=[0, -.3, 0])] + [P_(put('petal5', S_(3, 1, 3, (0, 0, 0, 2, 0, 0, 'pink_concrete'), (0, 0, 1, 1, 0, 1, 'pink_concrete'))), (0, 1.4 + .8 * h2(i, 4), 0), .075, ring=[1.1 + .5 * h2(i, 1), 2.2, 51 * i, 'h'], spin=[3, 0, 6], bob=[.35, .11, i], late=.4) for i in range(7)]
@emblem
def angra_mainyu():                                                     # the halo, cracked, larger than he; and chains that hold it to the ground
    R = 17; o = [P_(put(f'black{i}', disc(R, 1, lambda k, a, z, i=i: ('black_concrete' if k < .97 else 'red_concrete') if .84 + .05 * h2(int(a * 60), i) < k < 1.01 and int(a * 5) == i and (a * 5) % 1 > .07 else None)), (math.cos((i + .5) / 5 * 6.2832 + math.pi) * .14, 1.75 + math.sin((i + .5) / 5 * 6.2832 + math.pi) * .14, -.85), .108, (0, 0, (h2(i, 1) - .5) * 14), mid=[R + .5, R + .5, .5], bob=[.05, .05, i * 1.4], late=i / 7, frm=[0, 1.75, -.85]) for i in range(5)]
    return o + [P_('films/angra_chain', (s * x, 0, -.85), .125, (0, 0, -s * t), mid=[.5, 0, .5], late=.5, frm=[s * x, -2.5, -.85], whole=True, amb=[.5, .44, .56]) for s in (-1, 1) for x, t in ((2.2, 26), (1.3, 12))] + [P_('films/angra_pool', (0, .03, 0), .10, spin=[.5, 0, 0], mid=[16.5, 1, 16.5], amb=[.10, .06, .12], frm=[0, .02, 0])]
@emblem
def miyohime():                                                         # the measure of things: a frame in a frame in a frame
    def cube(n, m): q = B.Set(n, n, n); [q.put(x, y, z, m) for x in range(n) for y in range(n) for z in range(n) if (x in (0, n - 1)) + (y in (0, n - 1)) + (z in (0, n - 1)) >= 2]; return q
    return [P_(put('cube0', cube(15, 'gold_block')), (0, 1.05, 0), .165, (0, 0, 0), spin=[.7, 0, 0], late=0), P_(put('cube1', cube(13, 'pink_concrete')), (0, 1.05, 0), .235, (45, 35, 0), spin=[-.5, .3, 0], late=.3), P_(put('cube2', cube(11, 'white_concrete')), (0, 1.05, 0), .36, (20, 0, 45), spin=[.3, 0, .4], late=.6)]
@emblem
def innocence():                                                        # toys
    N = ['duck', 'moon', 'cake', 'lolly', 'fish', 'snowman']; return [P_('films/innocence_' + n, (0, .95, 0), .066, ring=[1.45, 1.5, 60 * i, 'h'], spin=[2.5 if i % 2 else -2, 0, 0], bob=[.5, .13, i * 1.05], late=i / 7, mid=[5.5, 6, 5.5]) for i, n in enumerate(N)]
@emblem
def brutality():                                                        # what is left of the place he fought in: arches, broken, in the air behind him
    q = B.Set(15, 21, 4); q.fill(0, 0, 0, 14, 20, 3, 'stone_bricks'); y, z, x = q.grid(); q.where((np.abs(x - 7) < 4) & (y < 12) | ((x - 7) ** 2 + (y - 12) ** 2 < 15), None); q.where((q.at > 0) & (y % 7 == 6), 'polished_andesite'); q.where((q.at > 0) & (np.random.default_rng(3).random(x.shape) > .78), 'cracked_stone_bricks'); c = []
    for i, k in enumerate((-1, 0, 1)): m = B.Set(15, 21, 4); m.at = np.where((y + (x - 7) * (.55 * (1 if i == 0 else -1)) + 2 * np.sin(x * 1.3 + i)) < (15 if i != 1 else 19), q.at, 0); m.pal, m.idx = list(q.pal), dict(q.idx); c.append(P_(put(f'arch{i}', m), (k * 1.65, .25 + .2 * (i == 1), -1.25 - .25 * (i == 1)), .118, (-k * 28, 6 * (i - 1), k * -9), mid=[7.5, 0, 2], bob=[.09, .06, i * 2], late=i / 4, frm=[k * 1.65, -2.6, -1.3], whole=True))
    return c + [P_(put('brick', S_(4, 2, 2, (0, 0, 0, 3, 1, 1, 'stone_bricks'))), (0, .5 + 2.0 * h2(i, 1), -.5), .085, ring=[1.6 + .6 * h2(i, 2), .9, 40 * i, 'h'], spin=[1.5, 2, 0], bob=[.12, .09, i], late=.5) for i in range(9)]
@emblem
def cursed_love():                                                      # threads, from her to nobody; and a lantern on this one and that
    o = []
    for i in range(15): a = i / 15 * 6.2832 + .1; L = 1.7 + .7 * h2(i, 1); o.append(P_(put('thread', S_(1, 1, 20, (0, 0, 0, 0, 0, 19, 'red_concrete'))), (0, 1.35, -.55), [.016, .016, L / 20], (90 - 0, -math.degrees(a), 0), mid=[.5, .5, 0], late=i / 20, frm=[0, 1.35, -.55], amb=[1.3, .5, .5]))
    for k, R in enumerate((9, 14, 19)): o.append(P_(put(f'web{R}', disc(R, 1, lambda t, a, z, R=R: 'red_concrete' if 1 - 1.0 / R < t * (1 + .10 * abs(math.sin(a * 6.2832 * 7.5))) <= 1.02 else None)), (0, 1.35, -.58), .092, mid=[R + .5, R + .5, .5], late=.4 + .15 * k, frm=[0, 1.35, -.58], amb=[1.1, .45, .45]))
    return o + [P_('films/love_lamp', (math.cos(a) * 1.75, 1.35 + math.sin(a) * 1.75, -.5), .42, bob=[.06, .07, i], mid=[.5, 1, .5], late=.7, amb=[1.5, 1.2, .8]) for i, a in enumerate((.5, 1.9, 2.75, 4.0, 5.6))]
@emblem
def relentless_research():                                              # a ladder that turns: what all of them are written in; and three glasses
    o = []
    for s in (-1, 1):
        for i in range(15): o.append(P_(put('rung', S_(11, 1, 1, (0, 0, 0, 1, 0, 0, 'verdant_froglight'), (2, 0, 0, 4, 0, 0, 'white_concrete'), (6, 0, 0, 8, 0, 0, 'white_concrete'), (9, 0, 0, 10, 0, 0, 'pearlescent_froglight'))), (s * 1.45, .1 + i * .175, -.6), .058, (i * 24 * s, 0, 0), spin=[2.2 * s, 0, 0], mid=[5.5, .5, .5], late=i / 18, frm=[s * 1.45, .1, -.6]))
    return o
@emblem
def forbidden_arcana():                                                 # letters cut in stone, wheel within wheel
    return [P_('films/arcane_ring0', (0, 1.1, 0), .094, (0, 0, 0), spin=[0, 0, 1.4], mid=[18.5, 18.5, 1]), P_('films/arcane_ring1', (0, 1.1, 0), .080, (70, 0, 0), spin=[1.2, 0, 0], mid=[18.5, 18.5, 1], late=.3), P_('films/arcane_ring2', (0, 1.1, 0), .066, (0, 80, 0), spin=[0, .9, .9], mid=[18.5, 18.5, 1], late=.6)]
@emblem
def fallen_savior():                                                    # those he came too late for: their swords, stood behind him
    return [P_(f'films/fallen_sword{i % 4}', (math.sin(a) * (1.7 + .5 * (i % 2)), -.05, -math.cos(a) * (1.5 + .5 * (i % 2))), .155 + .02 * (i % 3), (math.degrees(-a) + 12 * (i % 3 - 1), -9, (i % 3 - 1) * 7), mid=[2.5, 1, .5], late=abs(i - 5) / 7, frm=[math.sin(a) * 1.7, -2.4, -math.cos(a) * 1.5], whole=True) for i in range(11) for a in [math.radians((i - 5) * 22)]]
@emblem
def sweet_pact():                                                       # three doors, a little open, and a light in each
    o = []
    for i, k in enumerate((-1, 0, 1)):
        x, z, ya = k * 1.55, -1.15 + .35 * abs(k), -k * 32; c, s = math.cos(math.radians(ya)), math.sin(math.radians(ya)); y0 = .32 if k == 0 else .12; b = [.06, .05, i * 2]; L = put('light', S_(6, 11, 1, (0, 0, 0, 5, 10, 0, 'shroomlight' if True else ''))); o.append(P_('films/pact_frame', (x, y0, z), .165, (ya, 0, 0), mid=[4, 0, 1], bob=b, late=i / 5)); o.append(P_(L, (x - s * .02, y0, z - c * .02), .165, (ya, 0, 0), mid=[3, 0, 1.6], bob=b, late=i / 5))
        for sd, m in ((-1, 'films/pact_leaf'), (1, 'films/pact_leaf2')): px = sd * 3 * .165; o.append(P_(m, (x + px * c, y0, z - px * s + .06), .165, (ya + sd * (58 + 12 * i), 0, 0), mid=[0 if sd < 0 else 3, 0, .5], bob=b, late=i / 5))
    return o
@emblem
def berit():                                                            # stone; and iron; and gold; and diamond: and stone again
    C = ['cobblestone', 'iron_block', 'gold_block', 'diamond_block', 'emerald_block', 'amethyst_block']; o = [P_(put('one_' + c, S_(3, 3, 3, (0, 0, 0, 2, 2, 2, c))), (0, 1.35, -.75), .155, ring=[1.65, .9, 60 * i, 'v'], spin=[1.6, 1.0, 0], late=i / 7) for i, c in enumerate(C)]
    q = B.Set(41, 41, 1)
    for i in range(6):
        for j in (1, 2): a, b = i / 6 * 6.2832, (i + j) / 6 * 6.2832; [q.put(int(round(20 + 19 * (math.cos(a) * (1 - t) + math.cos(b) * t))), int(round(20 + 19 * (math.sin(a) * (1 - t) + math.sin(b) * t))), 0, 'cyan_concrete' if j == 1 else 'light_blue_concrete') for t in np.linspace(0, 1, 60)]
    return o + [P_(put('hexagram', q), (0, 1.35, -.78), .087, spin=[0, 0, .9], mid=[20.5, 20.5, .5])]
@emblem
def nun():                                                              # it has not made up its mind
    return [P_('films/nun_' + n, (0, 1.0, 0), z, ring=[1.7, 1.0, 90 * i, 'h'], face=True, bob=[.25, .08, i * 1.5], late=i / 5, amb=[.62, .70, 1.05]) for i, (n, z) in enumerate((('fish', .050), ('bird', .050), ('tree', .046), ('rock', .052)))]


# ------------------------------------------------------------------------------------------- how a piece stands at T ticks, k of it open (client/Emblem.java does the same)
def smooth(u): return u * u * (3 - 2 * u)
def stand(p, T, k):
    late = p.get('late', 0); u = max(0, min(1, k * (1 + late * .8) - late * .8)); e = ease('b', u); m = smooth(u); at = list(p['at']); r = list(p['rot'])
    if 'ring' in p:
        R, sp, ph, pl = p['ring']; a = math.radians(ph + sp * T)
        if pl == 'h':
            at[0] += R * math.sin(a); at[2] += R * math.cos(a)
            if p.get('face'): r[0] += math.degrees(a)
            if p.get('along'): r[0] += math.degrees(a) + 90
        else:
            at[0] += R * math.sin(a); at[1] += R * math.cos(a)
            if p.get('roll'): r[2] -= math.degrees(a)
    if 'bob' in p: at[1] += p['bob'][0] * math.sin(T * p['bob'][1] + p['bob'][2])
    if 'spin' in p: r = [x + s * T for x, s in zip(r, p['spin'])]
    if 'flap' in p: a, b, n = p['flap']; r[0] += a + (b - a) * smooth((T % n) / n)
    f = p.get('frm', [0, 1.1, -.4]); at = [a + (b - a) * m for a, b in zip(f, at)]; s = p['size'] if isinstance(p['size'], (list, tuple)) else [p['size']] * 3; q = 1 if p.get('whole') else max(.001, e); return at, r, [x * q for x in s]


def pieces(who):
    if who not in E: return []
    o = E[who]()
    for p in o: q = got(p['s']); p.setdefault('mid', [q.w / 2, 0 if p['s'].startswith('films/emb_ray') or p['s'].startswith('films/emb_feather') else q.h / 2, q.d / 2])
    return o
def add(f, t0, room=0, on=None):
    """The film's own things for it, from t0 on."""
    end = on or f.j['ticks']; big = HIGH.get(f.j['who'], 1.95) / 1.95
    for p in pieces(f.j['who']):
        mv = any(a in p for a in ('ring', 'bob', 'spin', 'flap')); ts = list(range(t0, t0 + 20, 4)) + list(range(t0 + 20, end + 1, 8 if 'ring' in p or 'flap' in p else 12 if mv else 60)) + [end]; ts = sorted(set(ts)); at, ro, sz = [], [], []
        flat = 'ring' in p and p['ring'][3] == 'h' and p['ring'][0] > 1.2 and p['at'][1] + p.get('bob', [0])[0] > .6 and not p.get('along')       # (those that go round him go behind him there: the eye is near)
        for t in ts: a, r, s = stand(p, t - t0, (t - t0) / 18); a = [a[0], a[1], a[2] * .5 - .75] if flat else a; at.append([t, *[x * big for x in a], 'l']); ro.append([t, *r, 'l']); (t <= t0 + 20 or t == end) and sz.append([t, *[x * big for x in s], 'l'])
        f.set(p['s'], at=at, rot=ro, size=sz if not p.get('whole') else [x * big for x in p['size']] if isinstance(p['size'], (list, tuple)) else p['size'] * big, mid=p['mid'], room=room, on=[t0, end], out=False, amb=tuple(p.get('amb', (1.08, 1.08, 1.08))), lamp=(.5, .5, .5))
def write():
    d = os.path.join(B.OVER, 'assets/oror_supreme_bosses/emblems'); os.makedirs(d, exist_ok=True); n = 0
    for w in E:
        o = pieces(w)
        for p in o: q = got(p['s']); p['s'].startswith('films/') and q.save(p['s'][6:])
        json.dump([{a: ([round(x, 4) if isinstance(x, float) else x for x in b] if isinstance(b, (list, tuple)) else round(b, 4) if isinstance(b, float) else b) for a, b in p.items()} for p in o], open(f'{d}/{w}.json', 'w'), separators=(',', ':')); n += len(o)
    print(len(E), 'emblems', n, 'pieces')


if __name__ == '__main__':
    if sys.argv[1] == 'write': write(); sys.exit()
    S, name, ids = sys.argv[1], sys.argv[2], sys.argv[3].split(','); f = Film(ids[0], 60); f.j['bodies'] = ids; f.room(1, sky=dict(top=[.10, .11, .14], low=[.22, .24, .29], under=[.12, .13, .16]), fog=[60, 140]); f.base((0, 1)); g = B.Set(48, 1, 14); g.fill(0, 0, 0, 47, 0, 13, 'gray_concrete'); f.set(made('lineup_floor', g), at=(0, -1, 0), mid=(24, 0, 7), room=1, on=[0, 60]); n = len(ids); X = lambda i: (i - (n - 1) / 2) * 5.6
    for i, w in enumerate(ids):
        f.actor([(0, 'stand', 'h')], who=w, room=1, on=[0, 60], at=(X(i), 0, 0)); big = HIGH.get(w, 1.95) / 1.95
        for p in pieces(w): a, r, s = stand(p, 25, 1); f.set(p['s'], at=[a[0] * big + X(i), a[1] * big, a[2] * big], rot=r, size=[x * big for x in s], mid=p['mid'], room=1, on=[0, 60], out=False, amb=tuple(p.get('amb', (1.08, 1.08, 1.08))), lamp=(.5, .5, .5))
    f.cam((0, 0, 1.9, 22, 0, 1.75, 0, 22, 0, 'h'), (60, 0, 1.9, 22, 0, 1.75, 0, 22, 0)); f.pack(f'{S}/film_line_{name}')
