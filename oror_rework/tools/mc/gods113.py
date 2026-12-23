"""gods113.py: (r113, the user: "読み直して姿かたち能力分析し直し" and the settings of all, written anew: docs/character_settings_r113.txt) the gods whose
look no longer agreed with their text, made again from it: age and height, the length and colour of the hair, the clothes, what they carry.
Faces and hair: faces113.py."""
import math
import numpy as np
from rig import Rig
from paint import M
from figure import Humanoid, wing, orbiters
import props3d as P
import sculpt as SC
import trinkets as TK
import chars3d as C3
from chars3d import cross_crown
from creatures_ia import chain_boxes


def recipe(fn): return C3.recipe(fn)
def C(c, **k): return M('cloth', c, **k)
def Me(c, **k): return M('metal', c, **k)
def cb(b, c, s, m, name='x', **k): return SC.crbox(b, c, s, m, radius=0.05, name=name, **k)


def bell(b, c, col='#f0c850', k=1.0):
    x, y, z = c; cb(b, (x, y, z), (0.9 * k, 0.85 * k, 0.9 * k), Me(col), 'bell'); cb(b, (x, y + 0.4 * k, z), (0.3 * k, 0.25 * k, 0.95 * k), C('#5a3e14', plain=True), 'bell')


def bloom(b, c, col, k=1.0, heart='#ffe08a'):
    x, y, z = c
    for i in range(4): a = i * math.pi / 2 + 0.4; cb(b, (x + 0.7 * k * math.cos(a), y + 0.7 * k * math.sin(a), z), (0.9 * k, 0.9 * k, 0.35), C(col, plain=True), 'petal', rot=(0, 0, a), pivot=(x + 0.7 * k * math.cos(a), y + 0.7 * k * math.sin(a), z)) if False else cb(b, (x + 0.7 * k * math.cos(a), y + 0.7 * k * math.sin(a), z), (0.9 * k, 0.9 * k, 0.35), C(col, plain=True), 'petal')
    cb(b, (x, y, z - 0.15), (0.6 * k, 0.6 * k, 0.35), C(heart, plain=True), 'heart')


def scabbard(r, h, x, col, throat, length=11):
    s = r.bone('saya', h.hips, (x, h.pelvis_y, -0.6), rot=(1.0, 0.1, -0.25))
    SC.sweep(s, [(x, h.pelvis_y - 0.6, -0.6), (x, h.pelvis_y + length, -0.6)], [0.42, 0.36], 0.32, Me(col), k=8, caps=('flat', 'round'), name='scabbard', info={'hem': False})
    SC.torus(s, (x, h.pelvis_y - 0.3, -0.6), 0.45, 0.16, Me(throat), axis='y', k=6, n=12, name='koiguchi')


@recipe
def kokuhaku():
    # 剣神 炬珀: about fifteen, small and slight; pure white hair past the waist, skin like moonlight, one eye blue and one gold; two dragon horns of
    # white porcelain, a long tail in silver scales; plain ink-and-white swordsman's clothes worn by practice, no ornament; one old sword
    r = Rig('kokuhaku'); ink, ink2, white, ash = '#25262e', '#17181e', '#f3f4f8', '#8c92a2'
    h = Humanoid(r, 'player_f', skin='#f2eef0', accent=ash)
    h.body(top_mat=C(white, accent=ink, pattern='kimono'), bottom_mat=C(ink), legs_mat=C('#e6e8ee', stiff=True), boots_mat=C(ink2, stiff=True), arms_mat=C(white, accent=ink, trim=2), neck='v', boots_h=3)
    h.skirt(C(ink, accent=ash, trim=1), length=12, flare=-0.4, tiers=1, name='hakama')
    h.robe(C(white, accent=ink, trim=2), length=9.0, flare=1.8, split=True)
    h.cuffs(C(white, accent=ink, trim=2), at=9); h.obi(C(ink2), knot=C(ink2))
    cord = r.bone('cord', h.hips, (1.8, h.pelvis_top + 0.4, -h.ring_at(h.pelvis_top)[1] - 0.7), anim='hair', amp=0.05, speed=0.08); x, y, z = cord.pivot
    for dx, L in ((-0.35, 3.6), (0.35, 4.6)): cb(cord, (x + dx, y + L / 2, z), (0.4, L, 0.35), C('#e8e9ee', plain=True), 'cord')
    # the repairs of long practice: darker squares sewn on the hem and the sleeve
    cb(h.fore_r, (h.fore_r.pivot[0], h.wrist_y - 2.6, -h.T['arm'][1] / 2 - 0.55), (1.4, 1.2, 0.2), C('#d4d6de', plain=True), 'patch')
    for sx in (-1, 1): b = h.shin_r if sx < 0 else h.shin_l; cb(b, (b.pivot[0], 23.3, -2.0), (h.T['shin'][0] + 0.55, 1.3, 1.9), C('#f2f2f6', stiff=True), 'toe')
    h.head_cube({'iris': '#2b55c8', 'heterochromia': '#e8b83a'}); h.hair('#f6f7fc', style='very_long', length=21)
    for sx in (-1, 1):
        hb = r.bone('horn_' + ('r' if sx < 0 else 'l'), h.head, (sx * 4.2, h.head_top + 2.0, 0.5)); x0, y0 = sx * 4.2, h.head_top + 2.2
        chain_boxes(hb, [(x0, y0, -0.6), (x0 + sx * 0.8, y0 - 1.2, 0.9)], 1.9, 1.7, M('horn', '#d8dce6', plain=True))
        chain_boxes(hb, [(x0 + sx * 0.8, y0 - 1.2, 0.9), (x0 + sx * 1.3, y0 - 2.4, 2.9), (x0 + sx * 1.5, y0 - 2.9, 5.2), (x0 + sx * 1.3, y0 - 4.0, 7.2), (x0 + sx * 1.0, y0 - 5.6, 8.2)], 1.6, 0.5, M('horn', '#eef0f6', tip='#ffffff', plain=True))
    tb = r.bone('tail0', h.hips, (0, h.hip_y - 1.0, 1.8), anim='tail', i=0, amp=0.1, speed=0.07); y0 = h.hip_y
    pts = [(0, y0 - 1.0, 1.6), (0.3, y0 + 0.8, 4.4), (1.4, y0 + 3.6, 7.2), (3.0, y0 + 6.6, 8.8), (4.8, y0 + 9.4, 9.0), (6.4, y0 + 11.6, 7.6), (7.4, y0 + 12.8, 5.6)]
    chain_boxes(tb, pts, 4.0, 1.0, M('scale', '#d4dae6', accent='#a8b2c4', plain=True))
    for k in range(1, len(pts) - 1):
        m = (np.array(pts[k]) + np.array(pts[k + 1])) / 2; w = 4.0 - 3.0 * k / (len(pts) - 1)
        chain_boxes(tb, [tuple(m + (0, -w * 0.45, 0)), tuple(m + (0, -w * 0.45 - 1.3, 0.8))], 0.9, 0.35, M('horn', '#f2f4f8', plain=True))
    b, at = P.hand(h, 'r', P.POINT_FORWARD); P.katana(b, at, Me('#b8c0cc', edge_glow='#7fd6ff'), Me('#6a6458'), C(ink, accent='#c8ccd8', pattern='stripes'), length=20)
    scabbard(r, h, 3.4, '#2c2622', '#7a7060'); return r


@recipe
def riha():
    # 天冠詠者 理覇: a small child-priestess; snow-white soft hair, eyes of a spring sky with gold in it, round cheeks; a light white-and-pale-gold rite dress she has cut
    # short to play in, bells and flowers at its hem, things bought on the road hung on it; a thin clear crown of light; sweets from a stall
    r = Rig('riha'); w, g, pale = '#fbf9f2', '#e2c878', '#f4e8c4'
    h = Humanoid(r, 'child', skin='#fbe7df', accent=g)
    h.body(top_mat=C(w, accent=g, pattern='kimono'), bottom_mat=C(w), legs_mat=M('skin', '#fbe7df'), boots_mat=C('#c89a6a', accent='#f4e8c4', trim=1), arms_mat=C(w, accent=g, trim=2), boots_h=2)
    h.skirt(C(pale, accent=g, trim=1), length=8, flare=0.9, tiers=1); h.robe(C(w, accent=g, trim=2, pattern='runes'), length=6.5, flare=1.6, split=True, opening=0.24)
    h.kimono_sleeves(C(w, accent=g, trim=2, pattern='runes'), drop=4); h.obi(C('#f4c8d4', accent=g, pattern='band'), knot=C('#f4c8d4', accent=g))
    a, bz = h.ring_at(h.pelvis_top)
    for i, x in enumerate((-2.6, -0.9, 0.9, 2.6)):                # bells and flowers by turns along the hem
        t = r.bone('hem%d' % i, h.hips, (x, h.pelvis_top + 5.0, -bz - 1.9), anim='hair', amp=0.05, speed=0.09, phase=i)
        bell(t, (x, h.pelvis_top + 6.6, -bz - 2.6)) if i % 2 else bloom(t, (x, h.pelvis_top + 6.4, -bz - 2.7), ('#ff9ac0', '#8ac8ff')[i // 2])
    bag = r.bone('bag', h.hips, (3.4, h.pelvis_top + 1.0, 0.4), anim='hair', amp=0.04, speed=0.07); cb(bag, (3.9, h.pelvis_top + 2.6, 0.4), (1.7, 2.8, 3.0), C('#c87a4a', accent=pale, trim=1), 'bag'); cb(bag, (4.85, h.pelvis_top + 2.6, 0.4), (0.3, 0.9, 0.9), C('#ffe08a', plain=True), 'button')
    cb(h.torso, (0, h.top + 3.4, h.front_at(h.top + 3.4, 0) - 0.6), (0.7, 5.6, 0.35), C('#c87a4a', plain=True), 'strap')
    h.head_cube({'iris': '#4a94dc', 'iris2': '#ffd866', 'style': 'big'}); h.hair('#fdfdff', style='very_long', length=14, ahoge=True)
    cy = h.head_top - 2.4; ring = r.bone('crown', h.head, (0, cy, 0.4), rot=(0.12, 0, 0), anim='spin', amp=0.2, speed=0.015)   # 透き通る天冠
    SC.torus(ring, (0, cy, 0.4), 4.7, 0.26, M('gem', '#f6e6b0', glow=True, glow_amount=0.35), axis='y', k=4, n=28, name='crown_band')
    for i in range(8): q = i * math.pi / 4; x, z, t = 4.7 * math.sin(q), 0.4 - 4.7 * math.cos(q), (1.7, 1.0)[i % 2]; SC.sweep(ring, [(x, cy, z), (x, cy - t, z)], 0.24, 0.24, M('gem', '#fff4d0', glow=True, glow_amount=0.35), k=4, caps=('flat', 'point'), name='crown_point', info={'hem': False})
    orbiters(r, h.torso, (0, h.top + 4, 0), C('#fdf6dc', accent='#d8a840', trim=1, pattern='runes'), count=5, radius=9, speed=0.03, name='words', shapes=[(1.6, 2.2, 0)])
    b, at = P.hand(h, 'l', P.upright('l')); x, y, z = at; SC.sweep(b, [(x, y + 1.6, z), (x, y - 3.4, z)], 0.18, 0.18, C('#e8d0a0', plain=True), k=4, caps=('flat', 'flat'), name='stick', info={'hem': False}); TK.sphere(b, (x, y - 4.6, z), 1.45, C('#d8283a', plain=True), 'apple'); cb(b, (x - 0.5, y - 5.2, z - 1.25), (0.5, 0.5, 0.3), C('#ffd8d8', plain=True), 'shine')
    return r


@recipe
def gokuka():
    # 外業呪禍 獄華: about fifteen, neither boy nor girl, slight; shoulder-length black hair whose ends turn a muddy violet, crimson and jade; dark violet eyes; hard scales on
    # shoulders and back, a beast's fur at the neck, black claws, bones like spines and tentacles from the back; clothes of a black-violet liquid
    r = Rig('gokuka'); goo, vio = '#1a1420', '#6a3a9a'
    h = Humanoid(r, 'youth', skin='#f0e6ea', accent=vio)
    m = C(goo, accent=vio, pattern='marks')
    h.body(top_mat=m, bottom_mat=C(goo), legs_mat=C('#120e18'), boots_mat=M('horn', '#1a1420', tip='#3a2450'), arms_mat=C(goo, accent=vio, trim=1), hands_mat=M('horn', '#1c1622', tip='#0c0a10'), neck=None)
    h.robe(C(goo, accent=vio, trim=1, pattern='marks'), flare=2.8); h.kimono_sleeves(C(goo, accent=vio, trim=1), drop=6)
    for i, a in enumerate((-2.4, -1.5, -0.6, 0.5, 1.4, 2.3)):      # it drips
        t = r.bone('drip%d' % i, h.hips, (a, h.pelvis_top + 3, -3.6), anim='hair', amp=0.03, speed=0.05, phase=i); y = 17.0 + (i * 7 % 5); cb(t, (a * 1.5, y, -5.0 - (i % 2) * 0.4), (0.8, 2.6 + i % 3, 0.5), M('gem', '#3a2256'), 'drip')
    h.fur_collar(M('fur', '#4a4452', tip='#2a2430'))
    for sx in (-1, 1):
        arm = h.arm_r if sx < 0 else h.arm_l; x = arm.pivot[0]
        for k in range(3): cb(arm, (x + sx * 0.9, h.top + 1.0 + k * 1.3, 0), (h.T['arm'][0] + 0.3 - k * 0.2, 1.0, h.T['arm'][1] + 0.9 - k * 0.2), M('scale', ('#2e4a44', '#3a2438', '#2a2436')[k], accent='#5a8a7a'), 'scale')
        for k in range(3):                                          # the bones of the back
            t = r.bone('spine_%s%d' % ('r' if sx < 0 else 'l', k), h.torso, (sx * 1.6, h.top + 2 + k * 2.6, 2.2), anim='float', amp=0.15, speed=0.04, phase=k + sx); y = h.top + 2 + k * 2.6
            chain_boxes(t, [(sx * 1.6, y, 2.2), (sx * (4.0 + k * 0.5), y - 2.2 + k * 1.6, 5.0), (sx * (6.2 - k * 0.4), y - 4.4 + k * 2.6, 5.6), (sx * (7.4 - k * 0.8), y - 6.8 + k * 3.4, 4.2)], 1.2, 0.3, M('horn', '#d8d0c8' if k < 2 else '#2a2032', tip='#8a7a9a', plain=True))
    h.head_cube({'iris': '#4a3290', 'iris2': '#9a6ae0'}); h.hair('#16131a', style='bob', length=8)
    for side in ('r', 'l'): P.claws(h, side, M('horn', '#1a141e', tip='#3a3044'), length=4)
    orbiters(r, h.torso, (0, h.top + 8, 0), M('gem', '#4a2a6e'), count=4, radius=8, size=1.2, speed=0.03, name='drops'); return r


@recipe
def shinra():
    # 万物天敵 シンラ: about thirteen, small and slight; glossy black hair to below the shoulder blades, snow-white skin, deep red-violet eyes; a small curved pair of oni horns; a
    # plain cream blouse and a long navy skirt, a knitted shawl; a silver hair clasp shaped as a flower; tends a garden
    r = Rig('shinra'); cream, navy = '#efe6d2', '#27304e'
    h = Humanoid(r, 'youth', skin='#fbeee8', accent='#c8ccd8')
    h.body(top_mat=C(cream, accent='#d4c6a8', trim=1), bottom_mat=C(navy), legs_mat=C('#e8e2d6'), boots_mat=C('#5a4030', accent='#3a2a20', trim=1), arms_mat=C(cream, accent='#d4c6a8', trim=1), collar_mat=C('#fbf6ea'))
    h.puff_sleeves(C(cream, accent='#d4c6a8', trim=1)); h.skirt(C(navy, accent='#3a4670', trim=1), length=16, flare=0.6, tiers=1); h.belt(C('#6a4a34'), buckle=Me('#c8ccd8'))
    k = C('#c8b4a0', accent='#a08a74', trim=1, pattern='weave')     # the knitted shawl
    cw, ch, cd = h.T['chest']; aw, ad = h.T['arm']; cb(h.torso, (0, h.top + 0.7, 0), (cw + 1.4, 1.9, cd + 1.5), k, 'shawl', info={'hem': True})
    for arm in (h.arm_r, h.arm_l): cb(arm, (arm.pivot[0], h.top + 1.4, 0), (aw + 0.9, 3.0, ad + 0.9), k, 'shawl', info={'hem': True})
    for sx in (-1, 1): cb(h.torso, (sx * 1.0, h.top + 3.6, -cd / 2 - h.T['bust'] - 0.6), (1.3, 4.4, 0.4), k, 'shawl_end', info={'hem': True})
    h.head_cube({'iris': '#a02a5a', 'iris2': '#ff9ac0'}); h.hair('#17141c', style='long', length=11)
    for sx in (-1, 1): b = r.bone('horn_' + ('r' if sx < 0 else 'l'), h.head, (sx * 2.1, h.head_top + 0.8, -2.8)); chain_boxes(b, [(sx * 2.1, h.head_top + 1.0, -3.0), (sx * 2.5, h.head_top - 0.8, -3.6), (sx * 2.2, h.head_top - 2.2, -2.9)], 1.0, 0.35, M('horn', '#e8dcd0', tip='#b8a898', plain=True))
    b, at = P.hand(h, 'l', (0.4, 0, 0)); x, y, z = at; cb(b, (x, y + 1.4, z - 0.6), (2.6, 2.2, 2.6), C('#b8643c', plain=True), 'pot'); cb(b, (x, y + 0.2, z - 0.6), (3.0, 0.7, 3.0), C('#c87a4e', plain=True), 'pot_rim')   # a potted flower of hers
    SC.sweep(b, [(x, y, z - 0.6), (x + 0.3, y - 3.0, z - 0.6)], 0.2, 0.2, C('#5a9a4a', plain=True), k=4, caps=('flat', 'flat'), name='stem', info={'hem': False}); bloom(b, (x + 0.3, y - 3.6, z - 0.9), '#f4f0ff', 0.9); cb(b, (x - 0.9, y - 1.4, z - 0.6), (1.5, 0.6, 0.8), C('#6aae52', plain=True), 'leaf'); return r


@recipe
def miyohime():
    # 万律自在神 御世姫命: about eight; soft platinum hair with pink and gold in it to the waist, violet and pale-gold eyes with stars; a white rite dress between a soft nightdress and an
    # old shrine maiden's robe, pink and gold needlework, bells and flowers, barefoot; vast rings of light one in another turning each its own way; small worlds, crystals and signs about her
    r = Rig('miyohime'); w, pink, g = '#fcf8f6', '#f2aebe', '#e0bc62'
    h = Humanoid(r, 'child', skin='#fbf0ee', accent=g)
    h.body(top_mat=C(w, accent=pink, pattern='kimono'), bottom_mat=C(w), legs_mat=M('skin', '#fbf0ee'), boots_mat=M('skin', '#fbf0ee'), arms_mat=C(w, accent=pink, trim=1), boots_h=1)
    h.skirt(C('#fdf0f0', accent=pink, trim=1), length=12, flare=0.7, tiers=1); h.robe(C(w, accent=pink, trim=2, pattern='embroidery'), length=10, flare=2.4, split=True, opening=0.2)
    h.kimono_sleeves(C(w, accent=pink, trim=2, pattern='embroidery'), drop=9); h.obi(C(pink, accent=g, pattern='band'), knot=C(pink, accent=g))
    cw, ch, cd = h.T['chest']
    for sx in (-1, 1): bloom(h.torso, (sx * 1.9, h.top + 1.4, -cd / 2 - h.T['bust'] - 0.6), '#ffb8cc', 0.8); t = r.bone('hang_' + ('r' if sx < 0 else 'l'), h.hips, (sx * 2.4, h.pelvis_top + 0.8, -h.ring_at(h.pelvis_top)[1] - 0.9), anim='hair', amp=0.06, speed=0.08, phase=sx); x, y, z = t.pivot; cb(t, (x, y + 1.5, z), (0.4, 2.8, 0.35), C('#d8485e', plain=True), 'cord'); bell(t, (x, y + 3.3, z), g, 1.1)
    h.head_cube({'iris': '#4a3a9a', 'iris2': '#ffe08a', 'style': 'big'}); h.hair('#fae8dc', style='very_long', length=17, ahoge=True)
    # the rings: gold, white, rose - each at its own slant, its own way round
    for i, (R, tilt, roll, sp, col, y) in enumerate(((5.6, 0.2, 0.0, 0.02, '#f0d080', -2.6), (8.0, -0.35, 0.25, -0.014, '#fff2f6', -3.6), (10.6, 0.4, -0.3, 0.01, '#f0b8cc', -4.8))):
        c = (0, h.head_top + y, 0.8); hub = r.bone('ringtilt%d' % i, h.head, c, rot=(tilt, 0, roll)); b = r.bone('ring%d' % i, hub, c, anim='spin', speed=sp)
        SC.torus(b, c, R, 0.32 + i * 0.05, M('gem', col, glow=True, glow_amount=0.3), axis='y', k=4, n=32, name='ring')
        for k in range(4 + i * 2): q = k * math.tau / (4 + i * 2); cb(b, (c[0] + R * math.cos(q), c[1], c[2] + R * math.sin(q)), (0.9, 0.9, 0.9), Me(g) if k % 2 else M('gem', ('#8ad0ff', '#c8a0ff', '#ffb0c8')[i]), 'bead')
    orbiters(r, h.torso, (0, h.top + 5, 0), [M('slime', '#e8a060'), M('gem', '#b8a0ff'), M('slime', '#6ab0e8'), M('gem', '#ffb8d0'), M('slime', '#a8d890'), C('#fff8e8', accent='#8a5ac0', pattern='runes', trim=1)], count=6, radius=10, size=1.6, speed=0.03, name='worlds', shapes=[(1.7, 1.7, 1.7), (1.4, 2.8, 1.4), (1.3, 1.3, 1.3), (1.2, 2.4, 1.2), (1.5, 1.5, 1.5), (1.6, 2.2, 0)])
    return r


@recipe
def yggdrasil_avatar():
    # 玖天神樹 イグドラシル, as she walks among people: a high elf of about eight; long hair the green of young leaves, platinum where the light takes it, large jade eyes, long pointed
    # ears; white and pale-green clothes sewn with young leaves and small flowers, a crown of branches and flowers, cords of vine
    r = Rig('yggdrasil_avatar'); w, lg, leaf = '#f8faf0', '#cfe4b4', '#6aa84a'
    h = Humanoid(r, 'child', skin='#fbeee6', accent='#c8d890')
    h.body(top_mat=C(w, accent=leaf, trim=1, pattern='leaf'), bottom_mat=C(w), legs_mat=M('skin', '#fbeee6'), boots_mat=C('#a88a5a', accent=leaf, trim=1), arms_mat=C(w, accent=leaf, trim=1), boots_h=2)
    h.skirt(C(lg, accent=leaf, trim=1), length=12, flare=0.9, tiers=1); h.robe(C(w, accent=leaf, trim=2, pattern='leaf'), length=8.5, flare=2.0, split=True, opening=0.26); h.puff_sleeves(C(lg, accent=leaf, trim=1)); h.obi(C(leaf, plain=True))
    for i, (x, L) in enumerate(((-1.6, 5.0), (0.2, 7.0), (1.9, 5.6))):   # vines for cords, a flower at the end
        t = r.bone('vine%d' % i, h.hips, (x, h.pelvis_top + 0.8, -h.ring_at(h.pelvis_top)[1] - 1.0), anim='hair', amp=0.06, speed=0.07, phase=i); y, z = t.pivot[1], t.pivot[2]
        for k in range(int(L)): cb(t, (x + (0.3 if k % 2 else -0.3), y + 0.5 + k, z - k * 0.22), (0.35, 1.2, 0.35), C('#5a8a3a', plain=True), 'vine'); k % 2 and cb(t, (x + 0.9, y + 0.4 + k, z - k * 0.22), (1.0, 0.6, 0.3), C('#8ac85a', plain=True), 'leaf')
        bloom(t, (x, y + L + 0.6, z - L * 0.22 - 0.1), ('#ffd0e0', '#fff6c0', '#ffffff')[i], 0.8)
    h.head_cube({'iris': '#5ab040', 'iris2': '#d8ff9a', 'style': 'big'}); h.hair('#a4cc74', style='very_long', length=16, ahoge=True); h.ears('elf', length=5)
    b = r.bone('branchcrown', h.head, (0, h.head_top + 0.6, 0)); R = 4.7
    for i in range(12):
        a = i * math.tau / 12; x, z, y = R * math.cos(a), R * math.sin(a), h.head_top + 0.9
        cb(b, (x, y, z), (1.5, 0.75, 1.5), M('wood', '#8a6a42'), 'branch'); cb(b, (x * 1.06, y - 0.8, z * 1.06), (1.3, 0.8, 1.3), C(('#7ab84e', '#9ad268', '#5e9a3e')[i % 3], plain=True), 'leaf')
        if i % 4 == 1: SC.sweep(b, [(x, y, z), (x * 1.18, y - 2.4, z * 1.12), (x * 1.3, y - 4.4, z * 1.1)], lambda t: 0.45 * (1 - 0.6 * t), None, M('wood', '#8a6a42'), k=4, caps=('flat', 'point'), name='twig', info={'hem': False}); cb(b, (x * 1.34, y - 4.6, z * 1.1), (1.3, 0.9, 1.3), C('#a8dc78', plain=True), 'leaf')
        if i % 3 == 2: cb(b, (x * 1.12, y - 0.9, z * 1.12), (0.95, 0.95, 0.95), C(('#ffd0e4', '#fff4b8', '#ffffff')[i // 3 % 3], plain=True), 'bloom')
    orbiters(r, h.torso, (0, h.top + 6, 0), C('#b8e080', plain=True), count=5, radius=8, speed=0.03, name='leaves', shapes=[(1.4, 0.8, 0.3)]); return r


@recipe
def magna_mater():
    # 始源母胎 マグナ・マーテル: about thirty, tall, a full and strong figure; pale flaxen hair past the waist, deep jade eyes; a rite dress of milk white and pale gold in layers of thin silk, sprouting plants, flowers and
    # the spiral of life sewn on it; a gold ring of light within which seeds, cells and stars go round
    r = Rig('magna_mater'); milk, g, leaf = '#faf5ea', '#dcc07a', '#8ab06a'
    h = Humanoid(r, 'woman', skin='#f8e8dc', accent=g)
    h.body(top_mat=C(milk, accent=g, pattern='kimono'), bottom_mat=C(milk), legs_mat=C(milk), boots_mat=C(milk, accent=g, trim=1), arms_mat=C(milk, accent=g, trim=2), collar_mat=C('#f4e6c4'))
    h.skirt(C('#f6ead0', accent=g, trim=1), length=15, flare=0.4, tiers=1); h.robe(C(milk, accent=leaf, trim=2, pattern='vine'), flare=5.0, split=True, opening=0.2); h.kimono_sleeves(C(milk, accent=g, trim=2, pattern='vine'), drop=8); h.obi(C(g, plain=True), knot=C('#f4e6c4', accent=g))
    # thin silk floating from arm to arm behind her
    s = r.bone('silk', h.torso, (0, h.top + 2, 3.2), anim='cape', amp=0.05, speed=0.05); pts = SC.bezier((-7.8, h.top + 12, -1.5), (-9.5, h.top + 4, 5.5), (0, h.top + 5.0, 10.5), (9.5, h.top + 4, 5.5), (7.8, h.top + 12, -1.5), n=14)
    for p, q in zip(pts[:-1], pts[1:]): chain_boxes(s, [tuple(p), tuple(q)], 0.9, 0.9, C('#f8eed4', accent=g, plain=True))
    h.head_cube({'iris': '#4a9a5a', 'iris2': '#d0f0a0'}); h.hair('#e2cfa2', style='very_long', length=20)
    c = (0, h.head_top + 3.4, 5.4); b = r.bone('halo', h.head, c, anim='float', amp=0.15, speed=0.04); SC.torus(b, c, 6.4, 0.42, M('gem', '#f4d070', glow=True, glow_amount=0.4), axis='z', k=4, n=32, name='halo')
    b2 = r.bone('halo_seeds', h.head, c, anim='float', amp=0.25, speed=0.05)
    for i in range(14): a = i * 2.4; q = 1.4 + 4.2 * math.sqrt(i / 14); cb(b2, (c[0] + q * math.cos(a), c[1] + q * math.sin(a), c[2] - 0.1), ((0.7, 1.1, 0.5), (0.8, 0.8, 0.5), (0.6, 0.6, 0.5))[i % 3], C(('#a8803c', '#a8d890', '#fff2c0')[i % 3], plain=True), 'seed')
    for x, y, k in ((-2.0, 1.6, 0.8), (2.2, 2.0, 0.9)): bloom(h.torso, (x, h.top + y, h.front_at(h.top + y, x) - 0.6), '#ffffff', k)
    b, at = P.hand(h, 'l', (0.4, 0, 0)); x, y, z = at; cb(b, (x, y - 0.4, z - 1.2), (2.2, 1.2, 2.2), C('#8a6a42', plain=True), 'earth'); cb(b, (x, y - 1.8, z - 1.2), (0.4, 1.8, 0.4), C('#6aae4a', plain=True), 'sprout'); [cb(b, (x + sx * 0.9, y - 2.7, z - 1.2), (1.5, 0.5, 0.9), C('#9ada6a', plain=True), 'leaf') for sx in (-1, 1)]; return r


@recipe
def angra_mainyu():
    # 全害惡徳 アンラマンユ: about twenty, slender, between man and woman; jet-black hair near to the waist, skin like snow, deep crimson eyes shaded violet; a long black dress coat, thorns, chains and withered flowers in dark
    # silver thread; a cracked black halo; at his feet the shadow has eyes and hands
    r = Rig('angra_mainyu'); k, sil = '#16131a', '#7e8290'
    h = Humanoid(r, 'man', skin='#f6f0f0', accent=sil)
    h.body(top_mat=C(k, accent=sil, pattern='kimono'), bottom_mat=C(k), legs_mat=C('#100e14'), boots_mat=C('#0c0a10', accent=sil, trim=1), arms_mat=C(k, accent=sil, trim=2), hands_mat=C('#1e1a24', plain=True), collar_mat=C('#d8d4dc'))
    h.jacket(C(k, accent=sil)); h.robe(C(k, accent=sil, trim=2, pattern='embroidery'), flare=2.6, split=True, opening=0.22); h.stole(C('#241e2a', accent=sil, pattern='cross')); h.belt(C('#0c0a10'), buckle=Me(sil))
    h.head_cube({'iris': '#c01a2a', 'iris2': '#8a5ad8'}); h.hair('#0f0d12', style='very_long', length=17)
    c = (0, h.head_top - 2.2, 0.4); b = r.bone('halo', h.head, c, rot=(0.14, 0, 0), anim='spin', speed=0.01); n = 11
    for i in range(n):                                              # the ring in pieces, one fallen away
        if i == 7: continue
        a0, a1 = (i + 0.1) * math.tau / n, (i + 0.86) * math.tau / n; off = (0, 0.0, 0, 0.25, 0, -0.2, 0, 0, 0.35, 0, -0.15)[i]; R = 5.4
        chain_boxes(b, [(R * math.cos(a0), c[1] + off, c[2] + R * math.sin(a0)), (R * 1.03 * math.cos((a0 + a1) / 2), c[1] + off, c[2] + R * 1.03 * math.sin((a0 + a1) / 2)), (R * math.cos(a1), c[1] + off, c[2] + R * math.sin(a1))], 0.9, 0.7, M('horn', '#1a161e', tip='#6a1a2a', plain=True))
    s = r.bone('shadow', h.root, (0, 23.9, 0))
    for i, (x, z, w, d) in enumerate(((0, 0.5, 12, 9), (-5.5, 3.5, 7, 5), (5, -3.2, 6, 5), (3.6, 5.6, 6, 6), (-4.2, -4.6, 5, 4))): cb(s, (x, 23.72 - i * 0.03, z), (w, 0.12, d), C('#0c0910', plain=True), 'shade')
    for i, (x, z) in enumerate(((-6.4, 3.2), (4.8, -4.0), (4.4, 6.6), (-4.6, -5.2), (6.4, 1.6))): cb(s, (x, 23.52, z), (1.6, 0.12, 0.8), C('#e8e0e4', plain=True), 'eye'); cb(s, (x, 23.45, z), (0.7, 0.12, 0.7), C('#c0182c', plain=True), 'pupil')
    for i, (x, z, a) in enumerate(((-7.2, -1.2, 0.3), (7.4, 4.4, -0.4), (0.8, 8.0, 0.1))):
        t = r.bone('shadehand%d' % i, s, (x, 23.6, z), rot=(0.0, a, 0), anim='float', amp=0.4, speed=0.04, phase=i * 2)
        chain_boxes(t, [(x, 23.8, z), (x + 0.3, 21.2, z), (x, 18.9, z - 0.6)], 1.1, 0.8, C('#120e18', plain=True)); [chain_boxes(t, [(x + q * 0.55, 19.0, z - 0.6), (x + q * 0.95, 17.2, z - 1.3)], 0.45, 0.2, C('#120e18', plain=True)) for q in (-1, 0, 1)]
    return r


@recipe
def taika():
    # 超克覇王 辿迦: early twenties, tall, broad and hard with training; short black hair with crimson in it, eyes like fire; a hard pair of oni horns cut with a crimson pattern; plain practice clothes, a belt and wrapped fists, worn and mended
    r = Rig('taika'); k, red = '#2a2628', '#9a2a2c'
    h = Humanoid(r, 'man', skin='#e2bb9c', accent=red)
    h.body(top_mat=C(k, accent='#4a4244', pattern='kimono'), bottom_mat=C('#3a3436'), legs_mat=C('#3a3436'), boots_mat=C('#e4dccc', plain=True), arms_mat=M('skin', '#e2bb9c'), hands_mat=C('#e8e0d0', accent='#c0b49c', pattern='stripes'), sleeve_len=2, neck='v', boots_h=5)
    h.obi(C(red, plain=True), knot=C(red, plain=True))
    for i, (x, L) in enumerate(((2.0, 7.0), (3.1, 5.4))): t = r.bone('sash%d' % i, h.hips, (x, h.pelvis_top + 0.4, -h.ring_at(h.pelvis_top)[1] - 0.6), anim='hair', amp=0.07, speed=0.08, phase=i); cb(t, (x, h.pelvis_top + 0.4 + L / 2, t.pivot[2]), (1.2, L, 0.35), C(red, accent='#6a1a1c', trim=1, ragged=True), 'sash', info={'hem': True})
    h.skirt(C(k, accent='#4a4244', trim=1, ragged=True), length=6, flare=0.6, tiers=1, name='hem'); h.cuffs(C('#e8e0d0', accent='#c0b49c', pattern='stripes'), at=7)
    for b, c, s in ((h.shin_r, (h.shin_r.pivot[0] - 0.2, 17.2, -h.T['shin'][1] / 2 - 0.35), (1.8, 1.6, 0.2)), (h.torso, (1.7, h.top + 4.6, h.front_at(h.top + 4.6, 1.7) - 0.35), (1.5, 1.4, 0.2))): cb(b, c, s, C('#5a5048', accent='#8a7a68', trim=1), 'patch')   # mended places
    for arm, y, z in ((h.fore_r, h.elbow_y + 1.6, -1), (h.arm_l, h.top + 4.4, -1), (h.fore_l, h.elbow_y + 0.8, -1)): x = arm.pivot[0]; cb(arm, (x, y, -h.T['arm'][1] / 2 - 0.05), (2.0, 0.3, 0.15), C('#b88468', plain=True), 'scar')   # old scars
    h.head_cube({'iris': '#e0303a', 'iris2': '#ff9a6a', 'style': 'fierce'}); h.hair('#241416', style='short', length=7, side_locks=False)
    for sx in (-1, 1):
        b = r.bone('horn_' + ('r' if sx < 0 else 'l'), h.head, (sx * 2.2, h.head_top + 0.6, -2.4)); P0 = [(sx * 2.2, h.head_top + 1.0, -2.6), (sx * 2.7, h.head_top - 1.6, -3.2), (sx * 3.0, h.head_top - 3.8, -2.8), (sx * 2.8, h.head_top - 5.4, -1.8)]
        chain_boxes(b, P0, 1.7, 0.4, M('horn', '#3a2c30', tip='#1c1618', plain=True))
        for y, x, z in ((0.0, 2.45, -3.7), (-1.6, 2.7, -4.0), (-3.0, 2.9, -3.75)): cb(b, (sx * x, h.head_top + y, z), (1.0, 0.35, 0.3), M('gem', '#e0303a', glow=True, glow_amount=0.4), 'mark')
    return r


@recipe
def hakyoku():
    # 無窮覇帝 覇極: a doll-like girl of about ten; silver-white hair with a blue-violet light in it, skin like porcelain, violet eyes with signs moving in them; keen horns like a crown, vast membrane wings run with circuits like a star chart, a long hard-scaled tail;
    # plain battle dress of white silver and black, half armour, half living stuff
    r = Rig('hakyoku'); sil, blk, vio = '#dfe2ee', '#1c1b24', '#8a6ae8'
    h = Humanoid(r, 'child', skin='#f6f0f2', accent=vio); arm = Me(sil, accent=vio, trim=1); suit = C(blk, accent=vio, pattern='circuit')
    h.body(top_mat=suit, bottom_mat=C(blk), legs_mat=C('#24232e', accent=vio, pattern='circuit'), boots_mat=Me(sil, accent=blk, trim=2), arms_mat=C(blk, accent=sil, trim=2), hands_mat=C(blk, plain=True), neck=None, boots_h=5)
    h.breastplate(arm); h.shoulder_pads(arm, size=2.6); h.cuffs(arm, at=8); h.skirt(Me(sil, accent=vio, trim=1), length=5, flare=0.8, tiers=1); h.coat_tails(C(blk, accent=vio, trim=2, pattern='circuit'), length=10)
    cb(h.torso, (0, h.top + 3.2, h.front_at(h.top + 3.2, 0) - 1.2), (1.3, 1.3, 0.5), M('gem', '#a890ff', glow=True, glow_amount=0.4), 'core')
    h.head_cube({'iris': '#5a3aa8', 'iris2': '#a47cff'}); h.hair('#dcdaec', style='very_long', length=15)
    for i, (x, L, z) in enumerate(((-3.6, 3.4, -2.2), (-1.8, 4.6, -3.2), (0, 5.6, -3.6), (1.8, 4.6, -3.2), (3.6, 3.4, -2.2))):          # horns set as a crown
        b = r.bone('crownhorn%d' % i, h.head, (x, h.head_top + 0.6, z)); y = h.head_top + 0.7; chain_boxes(b, [(x, y, z), (x * 1.18, y - L * 0.55, z - 0.4), (x * 1.24, y - L, z + 0.5)], 1.25, 0.25, M('horn', '#c8cad8', tip='#8a6ae8', plain=True))
    tb = r.bone('tail0', h.hips, (0, h.hip_y - 1.0, 1.8), anim='tail', i=0, amp=0.1, speed=0.07); y0 = h.hip_y
    pts = [(0, y0 - 1.0, 1.6), (-0.4, y0 + 0.6, 4.6), (-1.8, y0 + 2.6, 7.6), (-3.8, y0 + 4.4, 9.6), (-6.2, y0 + 5.4, 10.2), (-8.6, y0 + 5.6, 9.0), (-10.4, y0 + 5.2, 6.8)]
    chain_boxes(tb, pts, 3.6, 1.1, M('scale', '#c4c8d8', accent='#8a8ea4', plain=True))
    for k in range(1, len(pts) - 1): m = (np.array(pts[k]) + np.array(pts[k + 1])) / 2; w = 3.6 - 2.5 * k / (len(pts) - 1); chain_boxes(tb, [tuple(m + (0, -w * 0.45, 0)), tuple(m + (0, -w * 0.45 - 1.3, 0.6))], 0.9, 0.35, M('gem', vio, glow=True, glow_amount=0.35, plain=True))
    tip = np.array(pts[-1]); chain_boxes(tb, [tuple(tip), tuple(tip + (-2.6, 0.4, -2.2))], 1.8, 0.3, Me('#eef0f8', accent=vio, plain=True))
    for sx in (-1, 1): wing(r, h.torso, sx, (sx * 1, h.top + 2, 1.5), 'membrane', M('membrane', '#252244', accent='#9ab8ff'), span=20, height=18, mat2=M('horn', '#c4c8d8', tip=vio), rest=0.35)
    return r


@recipe
def mary_sue():
    # 覚醒進化 メアリー・スー: about twenty; long golden-brown hair the colour of honey, clear violet-blue eyes; a white tunic, light armour in blue, boots of soft leather, a short cloak from the shoulders sewn with stars and flowers; a slender sword; keepsakes of the road
    r = Rig('mary_sue'); w, blue, g = '#fbf7ee', '#3a64b8', '#d8b054'
    h = Humanoid(r, 'woman', skin='#fbe8dc', accent=g)
    h.body(top_mat=C(w, accent=blue, trim=1), bottom_mat=C(w), legs_mat=C('#f0ece2'), boots_mat=C('#8a5a34', accent='#c89a5a', trim=2), arms_mat=C(w, accent=blue, trim=2), hands_mat=C('#8a5a34', plain=True), boots_h=7, collar_mat=C(blue))
    h.breastplate(Me(blue, accent=g, trim=1)); h.shoulder_pads(Me(blue, accent=g, trim=1), size=2.4); h.cuffs(Me(blue, accent=g, trim=1), at=8)
    h.skirt(C(w, accent=blue, trim=2), length=8, flare=0.7, tiers=1); h.robe(C(blue, accent=g, trim=2), length=7, flare=1.6, split=True, opening=0.34); h.belt(C('#8a5a34'), buckle=Me(g)); h.cape(C(blue, accent=g, trim=2, pattern='stars'), length=10, width=10)
    h.head_cube({'iris': '#4a40c0', 'iris2': '#8a86ff'}); h.hair('#b8823c', style='very_long', length=17)
    rib = r.bone('ribbon', h.head, (0, h.head_top + 2.2, h.hs / 2 + 0.6))
    for sx in (-1, 1): cb(rib, (sx * 1.7, h.head_top + 2.2, h.hs / 2 + 1.0), (2.6, 1.8, 0.8), C(blue, accent=g, trim=1), 'bow'); cb(rib, (sx * 0.8, h.head_top + 4.6, h.hs / 2 + 1.1), (1.0, 3.4, 0.4), C(blue, accent=g, trim=1), 'bow_tail', info={'hem': True})
    bloom(h.torso, (-2.6, h.top + 1.4, h.front_at(h.top + 1.4, -2.6) - 1.3), '#ffd8e8', 0.8)
    b, at = P.hand(h, 'r', P.POINT_FORWARD); x, y, z = at
    cb(b, (x, y, z - 7.4), (0.5, 1.1, 13.0), Me('#dfe6f4'), 'blade'); cb(b, (x, y, z - 0.8), (0.7, 3.2, 0.7), Me(g), 'guard'); cb(b, (x, y, z + 0.7), (0.6, 0.6, 2.4), C(blue, plain=True), 'grip'); cb(b, (x, y, z + 2.1), (0.9, 0.9, 0.7), M('gem', '#8a86ff'), 'pommel')
    scabbard(r, h, 3.4, '#f0ece2', g, 10); return r
