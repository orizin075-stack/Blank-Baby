"""bosses118.py (r118): the eight great ones of the three great cities, by the same means as the gods and the people (figure_bb, sculpt). Three of the End, tall and black with violet eyes; three of the Nether, broad, snouted,
in gold; two of the city that never sleeps. build: python3 build_bosses118.py <outdir>.

What each carries is what the document names: the general of the End a sword and a short gun, the general of the Nether his great hammer, its king a sceptre, the madman a stick. The rest have empty hands."""
import math

import sculpt as SC
from figure import orbiters, wing
from humanoid import tail as _tail
from paint import M
from people3d import C, Me, box, folk, hat, held, pole

R = {}


def recipe(f): R[f.__name__] = f; return f


G = lambda c: M('gem', c, glow=True)
GOLD = '#e8b63a'


def ender(h, iris='#c85aff', hair=None, **k):
    h.head_cube(dict(dict(iris=iris, iris2='#ffc8ff', glow_eyes=True, line='#120c1a', mouth='flat'), **k))
    if hair: h.hair(hair, **HAIR)


HAIR = dict(style='long', length=12, bangs='messy')


def hog(h, r, skin='#e2a582', iris='#ffd24a', brow=True, scar=False):
    """A piglin's head: a broad snout, two short tusks of gold, long ears that hang."""
    h.head_cube({'iris': iris, 'iris2': '#fff0b0', 'style': 'fierce', 'mouth': 'flat', 'scar': scar, 'line': '#4a2418', 'glow_eyes': False}); hs = h.hs; y = h.head_top + hs * .83; z = -hs / 2
    dark = '#%02x%02x%02x' % tuple(int(int(skin[i:i + 2], 16) * .82) for i in (1, 3, 5)); SC.crbox(h.head, (0, y, z - .75), (hs * .5, hs * .27, 1.9), C(skin, plain=True), radius=.35, name='snout')
    for s in (-1, 1): box(h.head, (s * hs * .13, y, z - 1.76), (.7, .9, .12), C('#7a3c30', plain=True), 'nostril'); box(h.head, (s * hs * .33, y - hs * .02, z - .8), (.5, 1.4, .6), Me('#ffe08a'), 'tusk')
    for s in (-1, 1):
        e = r.bone('ear_' + ('r' if s < 0 else 'l'), h.head, (s * hs / 2, h.head_top + 1.2, 0), rot=(0, 0, -s * .5), anim='sway', amp=.08, speed=.06); SC.crbox(e, (s * (hs / 2 + .5), h.head_top + 3.0, .2), (.9, 4.2, 3.0), C(dark, plain=True), radius=.3, name='ear'); box(e, (s * (hs / 2 + 1.0), h.head_top + 4.4, -.6), (.3, 1.0, .5), Me(GOLD), 'ring')


@recipe
def end_mage():
    v, k = '#b070ff', '#171020'; r, h = folk('end_mage', 'woman', '#241c30', C(k, accent=v, trim=1, pattern='stars'), C(k), C('#1c1428'), C(k, accent=v, trim=1), C('#efe8fa', accent=v, trim=2), v)
    h.skirt(C(k, accent=v, trim=2, pattern='stars'), length=14, flare=1.8); h.robe(C('#efe8fa', accent=v, trim=3, pattern='embroidery'), flare=3.0, split=True); h.kimono_sleeves(C('#efe8fa', accent='#6a3ab8', trim=3), drop=8); h.stole(C('#5a2ea0', accent='#ffd8ff', trim=1)); h.obi(C('#5a2ea0', accent='#ffd8ff', pattern='band'))
    ender(h, style='big'); h.hair('#d8c8f4', style='very_long', length=19, tip='#8a50e0', bangs='messy'); h.crown(Me('#d8d0f0'), gems=G(v), spikes=5, height=1.0, tall=2.8); h.halo(G('#8a4aff'), radius=6.2, speed=.014)
    b = r.bone('gates', h.torso, (0, h.top + 3, 0), anim='spin', speed=.016)                                       # her three kinds of doors turn about her: a lozenge, a ring, a black hexagon
    for i in range(3):
        a = i * math.tau / 3; x, z = math.sin(a) * 10.5, math.cos(a) * 10.5
        if i == 0: box(b, (x, h.top + 3, z), (.4, 4.0, 4.0), G('#a050ff'), 'lozenge', )
        elif i == 1: SC.torus(b, (x, h.top + 3, z), 2.4, .4, G('#ffffff'), axis='x', k=6, n=16, name='ring')
        else: SC.torus(b, (x, h.top + 3, z), 2.3, .6, C('#0c0612', accent=v), axis='x', k=5, n=6, name='hex')
    return r


@recipe
def end_general():
    v, k, w = '#9a78ff', '#15111d', '#e8e4f2'; r, h = folk('end_general', 'man', '#1e1828', C(k, accent=w, trim=1, pattern='kimono'), C(k), C('#1c1826'), Me('#2a2438', rivets=True), C(k, accent=w, trim=2), w, boots_h=7)
    h.jacket(C('#20182e', accent=w)); h.breastplate(Me('#2c2640', rivets=True)); h.shoulder_pads(Me('#3a3252', rivets=True), 3.8); h.coat_tails(C(w, accent=v, trim=2), length=15); h.skirt(C(k, accent=w, trim=1), length=9, flare=.8); h.obi(C('#e8e4f2', accent=v, pattern='band')); h.cuffs(Me('#3a3252'))
    h.cape(C(w, accent='#3a2a78', trim=3, pattern='gold_lines'), length=17, width=8.5); ender(h, '#b48aff', style='fierce'); h.hair('#f2eefa', style='long', length=15, tip='#a890e8', bangs='messy', ponytail=True, side_locks=False)
    b = h.hips                                                          # the long sword at his left hip, the short gun at the right
    SC.sweep(b, [(3.4, h.waist_y + 1.0, -4.5), (4.6, h.waist_y + 3.0, 4), (5.0, h.waist_y + 6.5, 11)], .62, .34, C('#0e0a14', accent=v), k=8, name='sheath', info={'hem': False}); SC.sweep(b, [(3.4, h.waist_y + 1.0, -4.5), (2.9, h.waist_y + .2, -8.2)], .42, .42, C(w, accent='#3a2a78', pattern='band'), k=8, name='hilt', info={'hem': False}); box(b, (3.4, h.waist_y + 1.0, -4.6), (1.9, 1.9, .35), Me('#c8b0ff'), 'guard')
    box(b, (-4.4, h.waist_y + 3.0, .4), (.9, 3.6, 1.5), C('#0e0a14'), 'holster'); box(b, (-4.4, h.waist_y + 1.0, 1.0), (.8, 1.6, .9), Me('#8a80a8'), 'grip'); return r


@recipe
def end_king():
    v, k = '#a040ff', '#120a1c'; r, h = folk('end_king', 'large', '#1a1224', C(k, accent=v, trim=1, pattern='gold_lines'), C(k), C('#171020'), Me('#3a2060', rivets=True), C(k, accent='#e0c0ff', trim=2), '#e0c0ff', boots_h=7)
    h.breastplate(Me('#4a2a7a', rivets=True)); h.shoulder_pads(Me('#5a3490', rivets=True), 4.6); h.skirt(C(k, accent=v, trim=3, pattern='gold_lines'), length=14, flare=1.6); h.robe(C('#2a1240', accent='#e8c8ff', trim=4, pattern='embroidery'), flare=3.6, split=True); h.fur_collar(C('#efe6fa')); h.cape(C('#3a1466', accent='#f0d8ff', trim=4, pattern='gold_lines'), length=21); h.belt(Me('#c8a0ff'), buckle=G('#ff80ff'))
    ender(h, '#d060ff', style='fierce'); h.hair('#e6dcf4', style='very_long', length=17, tip='#7a3ac8', bangs='slick'); h.crown(Me('#d8b8ff'), gems=G('#ff70ff'), spikes=9, height=1.6, tall=4.2); h.halo(G('#7a2aff'), radius=7.4, speed=-.01)
    for s in (-1, 1): wing(r, h.torso, s, (s * 1.6, h.top + 3, 2.4), 'membrane', M('cloth', '#4a1c86', accent='#c060ff'), span=30, height=24, mat2=C('#1a0e26'))
    _tail(r, h.hips, (0, h.pelvis_y, 2.0), C('#1a1024', accent=v), segments=7, length=4.2, width=2.8, tip_mat=G('#c060ff')); orbiters(r, h.torso, (0, h.top + 6, 0), G('#c060ff'), count=6, radius=12, size=1.8, speed=.02, name='anchors'); return r


@recipe
def hell_mage():
    g, o = '#3f8f74', '#ff8a30'; r, h = folk('hell_mage', 'man', '#dca07e', C('#2c2420', accent=g, trim=1), C('#2c2420'), C('#4a3a30'), C('#2a201c', accent=GOLD, trim=1), C('#c8743a', accent=GOLD, trim=2), GOLD, boots_h=6)
    h.robe(C('#c8743a', accent=GOLD, trim=3, pattern='embroidery'), flare=2.8, split=True); h.skirt(C('#2c2420', accent=o, trim=2), length=12, flare=1.2); h.kimono_sleeves(C('#c8743a', accent=g, trim=3), drop=6); h.stole(C(g, accent=GOLD, trim=1)); h.belt(C('#5a3420'), buckle=Me(GOLD)); hog(h, r, '#dca07e', '#ffb040')
    hat(r, h, 5.6, 3.3, C('#2c2420', accent=g), C(g, accent=GOLD), tall=6.0, tip=2.4); x = h.hs / 2                                                          # goggles pushed up on the brow
    for s in (-1, 1): SC.torus(h.head, (s * 1.7, h.head_top + 1.4, -x - .5), 1.2, .35, Me(GOLD), axis='z', k=6, n=14, name='goggle'); box(h.head, (s * 1.7, h.head_top + 1.4, -x - .4), (1.6, 1.6, .2), G('#7affb0'), 'lens')
    for i in range(5): a = -.9 + i * .45; box(h.hips, (math.sin(a) * 4.4, h.waist_y + 2.4, -math.cos(a) * 3.3), (1.1, 2.0, 1.1), G(('#ff6a30', '#7affb0', '#ffd060', '#c070ff', '#ff6a30')[i]), 'flask'); box(h.hips, (math.sin(a) * 4.4, h.waist_y + 1.1, -math.cos(a) * 3.3), (.6, .7, .6), C('#c8a070', plain=True), 'cork')
    orbiters(r, h.torso, (0, h.top + 4, 0), [G('#ff7a20'), G('#60ffa0'), G('#ffd040')], count=3, radius=10, size=2.4, speed=.03, name='cores'); return r


@recipe
def hell_general():
    k, red = '#2a2428', '#a02818'; r, h = folk('hell_general', 'large', '#c9876a', Me('#3a3238', rivets=True), C('#3a1c18'), Me('#3a3238', rivets=True), Me('#4a4048', rivets=True), Me('#3a3238', rivets=True), GOLD, boots_h=8)
    h.breastplate(Me('#5a4a48', rivets=True)); h.shoulder_pads(Me(GOLD, rivets=True), 5.6); h.cuffs(Me(GOLD)); h.belt(C('#5a2a1c'), buckle=Me(GOLD)); h.skirt(C(red, accent=GOLD, trim=2, ragged=True), length=10, flare=1.0); h.fur_collar(C('#6a3a28')); h.cape(C(red, accent=GOLD, trim=3, pattern='marks', ragged=True), length=17); hog(h, r, '#c9876a', '#ff9a30', scar=True)
    b = r.bone('helm', h.head, (0, h.head_top, 0)); hs = h.hs; box(b, (0, h.head_top + .1, .3), (hs + 1.4, 2.0, hs + 1.2), Me('#4a4048', rivets=True), 'helm'); box(b, (0, h.head_top - 1.0, 0), (1.4, 1.4, hs + 2.0), Me(GOLD), 'ridge'); box(b, (0, h.head_top + 1.4, -hs / 2 - .7), (hs + 1.6, .7, .6), Me(GOLD), 'brow')
    for i in range(6): box(b, (0, h.head_top - 2.0 - (i % 2) * .5, -hs / 2 + 1 + i * 1.5), (.7, 2.4, 1.3), C('#d8301c', plain=True), 'crest')
    def hammer(b, at): pole(b, at, 21, C('#4a3428', accent=GOLD, pattern='band'), lambda q, e: (SC.crbox(q, (e[0], e[1], e[2] - 1.0), (6.0, 5.4, 9.2), Me('#4a4048', rivets=True), radius=.5, name='hammer'), box(q, (e[0], e[1], e[2] - 5.4), (6.6, 6.0, 1.0), Me(GOLD), 'rim'), box(q, (e[0], e[1], e[2] + 3.4), (6.6, 6.0, 1.0), Me(GOLD), 'rim'), box(q, (e[0], e[1], e[2] - 6.1), (4.4, 4.0, .5), G('#ff6a20'), 'heat')))
    held(h, r, 'r', hammer); return r


@recipe
def hell_king():
    red = '#8a1a20'; r, h = folk('hell_king', 'large', '#e8b090', C('#f4ead4', accent=GOLD, trim=1, pattern='gold_lines'), C(red), C('#f4ead4'), Me(GOLD, rivets=True), C(red, accent=GOLD, trim=3), GOLD, boots_h=6)
    h.breastplate(Me(GOLD, rivets=True)); h.skirt(C(red, accent=GOLD, trim=3, pattern='embroidery'), length=13, flare=1.8); h.robe(C(red, accent=GOLD, trim=4, pattern='embroidery'), flare=3.4, split=True); h.fur_collar(C('#fbf4e6')); h.cape(C('#a8202a', accent='#fbf4e6', trim=5, pattern='gold_lines'), length=21); h.stole(C('#f4ead4', accent=GOLD, trim=1)); h.belt(Me(GOLD), buckle=G('#ff4a30')); h.shoulder_pads(Me(GOLD, rivets=True), 3.8); hog(h, r, '#e8b090', '#ffcc30')
    h.crown(Me('#ffd04a'), gems=G('#ff3a30'), spikes=8, height=2.0, tall=3.6);
    def sceptre(b, at): pole(b, at, 17, Me(GOLD), lambda q, e: (SC.torus(q, (e[0], e[1], e[2] - 1.6), 2.0, .5, Me('#ffd04a'), axis='y', k=6, n=16, name='ring'), box(q, (e[0], e[1], e[2] - 1.6), (1.8, 1.8, 1.8), G('#ff5a20'), 'coal')))
    held(h, r, 'r', sceptre); return r


@recipe
def luck_king():
    w, k = '#f6f2ea', '#16141a'; r, h = folk('luck_king', 'man', '#f4ddd0', C(k, accent=GOLD, trim=1, seam=True), C(k), C(k), C('#0e0c10', accent=GOLD, trim=1), C(w, accent=GOLD, trim=2), GOLD, hands=C('#fbfbfb', plain=True), collar=C('#ffffff'), boots_h=4)
    h.jacket(C(w, accent=GOLD, trim=1)); h.coat_tails(C(w, accent=GOLD, trim=3), length=16); h.stole(C('#b01828', accent=GOLD, trim=1)); h.belt(C('#0e0c10'), buckle=Me(GOLD)); h.cape(C('#b01828', accent=GOLD, trim=3, pattern='embroidery'), length=18, width=10); h.shoulder_pads(C(w, accent=GOLD, trim=2), 2.4)
    h.head_cube({'iris': '#d8a020', 'iris2': '#fff0a0', 'mouth': 'smile', 'monocle': True}); h.hair('#2a2430', style='short', length=5, bangs='slick', side_locks=False); h.crown(Me(GOLD), gems=G('#e02a3a'), spikes=5, height=1.1, tall=2.2, lift=1.0)
    b = r.bone('deck', h.torso, (0, h.top + 3, 0), anim='spin', speed=.02)                                         # a deck that turns about him
    for i in range(8): a = i * math.tau / 8; box(b, (math.sin(a) * 9.5, h.top + 3 + math.sin(i * 2.4) * 2.5, math.cos(a) * 9.5), (2.2, 3.2, .16) if abs(math.cos(a)) > .7 else (.16, 3.2, 2.2), C('#fdfaf2', accent=('#c01a2a', '#1a1a22')[i % 2], trim=1), 'card')
    return r


@recipe
def luck_mad():
    m, t, y = '#e0308a', '#28c8b8', '#ffd84a'; r, h = folk('luck_mad', 'man', '#fbf4ee', C(m, accent=t, trim=1, pattern='kimono'), C(t), C('#2a1838', accent=y, trim=1), C(m, accent=y, trim=1), C(t, accent=y, trim=2), y, hands=C('#ffffff', plain=True), boots_h=3)
    h.skirt(C(m, accent=y, trim=2, ragged=True), length=6, flare=1.8); h.puff_sleeves(C(t, accent=y, trim=1)); h.belt(C(y), buckle=G('#ff5ac0')); h.coat_tails(C('#2a1838', accent=m, trim=2), length=13); h.fur_collar(C('#ffffff')); h.head_cube({'iris': '#28e0d0', 'iris2': '#ffffff', 'mouth': 'grin', 'marks': [], 'glow_eyes': True}); h.hair('#7a3ac8', style='short', length=6, bangs='messy')
    for i, (s, c) in enumerate(((-1, m), (1, t), (0, y))):                                                           # a cap of three horns of cloth, a bell on each
        b = r.bone('cap%d' % i, h.head, (0, h.head_top + .4, .4), anim='sway', amp=.12, speed=.09 + i * .01); pts = [(0, h.head_top + .6, .2), (s * 4.0, h.head_top - 3.4, 1.0 + (2.6 if s == 0 else 0)), (s * 7.4, h.head_top - 1.6, 1.4 + (6.0 if s == 0 else 0)), (s * 8.4, h.head_top + 1.6, 1.4 + (7.4 if s == 0 else 0))]
        SC.sweep(b, SC.bezier(*pts, n=9), lambda q: 2.6 * (1 - .78 * q), lambda q: 2.6 * (1 - .78 * q), C(c, accent=y), k=8, name='horn', info={'hem': False}); SC.torus(b, (pts[-1][0], pts[-1][1] + .8, pts[-1][2]), .5, .5, Me(y), axis='y', k=6, n=8, name='bell')
    def stick(b, at): pole(b, at, 18, C('#ffffff', accent=m, pattern='band'), lambda q, e: SC.crbox(q, (e[0], e[1], e[2] - 1.2), (3.0, 3.0, 3.0), C('#ffffff', accent='#1a1a22', plain=True), radius=.4, name='die'))
    held(h, r, 'r', stick); orbiters(r, h.torso, (0, h.top + 5, 0), [C('#ffffff', plain=True), C('#e8283a', plain=True)], count=5, radius=10, size=2.2, speed=.045, name='dice'); return r
