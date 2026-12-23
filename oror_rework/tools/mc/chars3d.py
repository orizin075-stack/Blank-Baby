"""Character recipes for the sculpted figures (figure.Humanoid): Minecraft pixel face on a rounded-cube head, human
proportions, clothing and accessories sculpted over the body. Appearance follows the setting texts and
characters.json; the bosses hold their 3D relic items, so weapon props are not modelled here."""
import math
import numpy as np
from rig import Rig
from paint import M
from figure import Humanoid, tail, wing, orbiters, ring_shape
import props3d as P
import sculpt as SC
import trinkets as TK

RECIPES = {}
# (r94, the user: "装飾の作りこみ" after Kokuhaku) her clasp, cords and brooch on every robed god, in their own metal, gem and
# cloth; Kokuhaku has hers, the brute and the bare-armed fighter wear none
NO_REGALIA = {'kokuhaku', 'brutality', 'taika', 'yggdrasil_avatar', 'riha', 'gokuka', 'shinra', 'miyohime', 'hakyoku', 'mary_sue'}   # (r113, the texts) plain, or with their own


def _regalia(r):
    h = getattr(r, 'h', None)
    if h is None or r.key in NO_REGALIA or any(b.name in ('obi_clasp', 'regalia_clasp') for b in r.bones):
        return r
    spec = getattr(h, 'face_spec', {}) or {}
    gem = spec.get('iris2') or spec.get('iris') or '#8fd0ff'
    from colors import lum
    if lum(gem) < 0.25:
        gem = '#c8a0ff'
    metal = h.accent if lum(h.accent) > 0.35 else '#d8b054'
    cord = (getattr(h, 'bottom_mat', None) or {}).get('color', '#2a2440')
    h.regalia(metal, gem, cord)
    # (r94, the user: "キャラの原文確認して だいぶ異なってきてます") no shoulder plates or ring of light the sheets do not draw
    # (r94, the user: "装飾と威圧感が足りない") the ornaments of a god's dress, in its own colours: chains across the breast to a
    # jewelled pendant, charms hung round the waist, two long drapes falling from the shoulders behind, a gem at each cuff
    if r.key not in NO_ORNAMENT:
        ornaments(r, h, metal, gem, (getattr(h, 'top_mat', None) or {}).get('color', cord))
    # (r94, the user: "じゃあ全員作り直していって") each god's own signs, from its text and its sheet
    fn = SIGNS.get(r.key)
    if fn:
        fn(r, h)
    return r


def _chain(r, parent, top, n, metal, name, step=0.7, phase=0.0):
    x, y, z = top
    b = r.bone(name, parent, top, anim='hair', amp=0.05, speed=0.07, phase=phase)
    for k in range(n):
        SC.crbox(b, (x, y + 0.35 + k * step, z), (0.35, 0.55, 0.35), M('metal', metal), radius=0.08, name='link')
    return b, (x, y + n * step + 0.2, z)


def _sun_crown(r, h, gold, rays=16, radius=6.0):
    c = (0.0, h.head_top + h.hs * 0.45, 3.2)
    b = r.bone('sun_crown', h.head, c, anim='float', amp=0.15, speed=0.04)
    SC.torus(b, c, radius, 0.3, M('gem', gold, glow=True), axis='z', k=6, n=40, name='sun_ring')
    for i in range(rays):
        a = 2 * math.pi * i / rays
        ln = 2.2 if i % 2 == 0 else 1.2
        p0 = (math.sin(a) * (radius + 0.3), c[1] - math.cos(a) * (radius + 0.3), c[2])
        p1 = (math.sin(a) * (radius + 0.3 + ln), c[1] - math.cos(a) * (radius + 0.3 + ln), c[2])
        SC.sweep(b, [p0, p1], 0.25, 0.25, M('gem', gold, glow=True), k=4, caps=('flat', 'point'), name='sun_ray', info={'hem': False})


def _sign_tenki(r, h):
    # 光冠: a crown of light like the sun behind his head; a gold mark on the brow
    _sun_crown(r, h, '#ffd76a')
    SC.crbox(h.head, (0, h.head_top + 1.8, -h.hs / 2 - 0.9), (1.2, 0.8, 0.2), M('gem', '#ffd76a', glow=True), radius=0.05, name='brow_mark')


def _sign_elseria(r, h):
    # a great cloak over the white robe, silver stars on it; star earrings; stars drifting about her
    h.cape(M('cloth', '#f2f6ff', accent='#b8c8e8', trim=2, pattern='stars', pattern_glow=True), length=20, width=10)
    for sx in (-1, 1):
        b, end = _chain(r, h.head, (sx * (h.hs / 2 + 0.4), h.head_top + h.hs * 0.55, 0.3), 2, '#c8d8f0', 'earring_' + ('r' if sx < 0 else 'l'))
        TK.crystal(b, end, 0.45, M('gem', '#bfe8ff', glow=True), long=1.0)
    orbiters(r, h.torso, (0, h.top + 2, 0), M('plane', '#e8f4ff', shape='star', glow=True), count=7, radius=9, speed=0.025,
             name='stars', shapes=[(1.2, 1.2, 0)])


def _sign_huang(r, h):
    # gold armour on the shoulders worked with dragons and clouds; red cords in her hair; jade at the waist
    h.shoulder_pads(M('metal', '#d8b040', accent='#2a6a5a', trim=1, pattern='embroidery'), size=3.0)
    for sx in (-1, 1):
        b, end = _chain(r, h.head, (sx * 2.2, h.head_top + 3.0, h.hs / 2 + 0.6), 6, '#c02a2a', 'hair_cord_' + ('r' if sx < 0 else 'l'))
        SC.crbox(b, end, (0.8, 1.2, 0.8), M('gem', '#4ac890', glow=True), radius=0.1, name='jade')


def _sign_ferdinand(r, h):
    # the monocle; small cogs turning about him
    SC.torus(h.head, (-1.9, h.head_top + h.hs * 0.75, -h.hs / 2 - 0.35), 1.05, 0.14, M('metal', '#d8b050'), axis='z', k=6, n=20, name='monocle')
    _chain(r, h.head, (-2.9, h.head_top + h.hs * 0.75, -h.hs / 2 - 0.35), 5, '#d8b050', 'monocle_chain')
    orbiters(r, h.torso, (0, h.top + 1, 0), M('metal', '#b89a60', rivets=True), count=4, radius=8, size=1.4, speed=0.03, name='cogs')


def _sign_nortia(r, h):
    # little bells at the collar
    zf = -h.T['chest'][2] / 2 - 0.6
    for x in (-1.6, 0.0, 1.6):
        SC.crbox(h.torso, (x, h.top + 0.6, zf), (0.9, 0.9, 0.9), M('metal', '#ffd45a'), radius=0.4, name='bell')


def _sign_lucifara(r, h):
    # gold crosses hung from her black wings
    for bn in ('wing_r', 'wing_l'):
        wb = r.by_name.get(bn)
        if wb is None:
            continue
        sx = -1 if bn.endswith('r') else 1
        for k, dx in enumerate((5.0, 9.0, 13.0)):
            hang_cross(r, wb, (wb.pivot[0] + sx * dx, wb.pivot[1] + 3.0 + k * 0.8, wb.pivot[2] + 0.8), '#d8b054',
                       'wing_cross_%s%d' % (bn[-1], k), size=1.1, gem='#d0203a', phase=k)


def _sign_savior(r, h):
    # the blue banners hung from his halo, a white cross on each; wings of light
    for sx in (-1, 1):
        b = r.bone('banner_' + ('r' if sx < 0 else 'l'), h.head, (sx * 5.0, h.head_top + 7.5, 6.2), anim='cape', amp=0.04, speed=0.06, phase=sx)
        SC.crbox(b, (sx * 5.0, h.head_top + 11.5, 6.2), (1.6, 8.0, 0.25), M('cloth', '#2a4a9a', accent='#ffffff', trim=1, pattern='cross'),
                 radius=0.03, name='banner')
    for sx in (-1, 1):
        wing(r, h.torso, sx, (sx * 1.5, h.top + 3, 2.5), 'feather', M('feather', '#ffffff', tip='#fff4c0', glow=True), span=15, height=14, rest=0.5)


def _sign_gokuka(r, h):
    # chains hung from the horns; a small violet flower in the hand
    for sx in (-1, 1):
        _chain(r, h.head, (sx * 4.3, h.head_top + 1.5, 0.5), 6, '#6a5a7a', 'horn_chain_' + ('r' if sx < 0 else 'l'), phase=sx)
    b, at = P.hand(h, 'l', (0, 0, 0))
    SC.crbox(b, (at[0], at[1] + 0.6, at[2] - 1.0), (1.2, 1.2, 0.4), M('gem', '#c8a0f0', glow=True), radius=0.4, name='flower')


def _sign_merlinus(r, h):
    # teal lanterns hung from the brim of the hat
    for k, (x, z) in enumerate(((-5.6, -1.5), (5.6, -1.5), (0.0, 5.6))):
        b, end = _chain(r, h.head, (x, h.head_top + 0.2, z), 3, '#d8b054', 'lantern%d' % k, phase=k)
        SC.crbox(b, end, (1.0, 1.4, 1.0), M('gem', '#40f0e0', glow=True), radius=0.1, name='lantern')
        SC.crbox(b, (end[0], end[1] - 0.8, end[2]), (1.2, 0.3, 1.2), M('metal', '#d8b054'), radius=0.05, name='lantern_cap')


def _sign_arcana(r, h):
    # gold chains of stars hung from her hands; scissors and a spool at her waist
    for fore, sx in ((h.fore_r, -1), (h.fore_l, 1)):
        b, end = _chain(r, fore, (fore.pivot[0], h.wrist_y + 0.6, -0.6), 6, '#dabd72', 'star_chain_' + ('r' if sx < 0 else 'l'), phase=sx)
        SC.crbox(b, end, (1.2, 1.2, 0.3), M('gem', '#ffe08a', glow=True), radius=0.1, name='star')
    y = h.pelvis_top + 0.6
    SC.crbox(h.hips, (2.6, y + 1.2, -h.ring_at(y)[1] - 1.0), (0.4, 2.2, 0.3), M('metal', '#e0e4ec'), radius=0.05, name='scissors')
    SC.torus(h.hips, (-2.6, y + 1.2, -h.ring_at(y)[1] - 1.0), 0.6, 0.25, M('cloth', '#f4e8c4'), axis='z', k=6, n=12, name='spool')


def _sign_shinra(r, h):
    # the silver flower hairpin; the knitted shawl over her shoulders
    SC.crbox(h.head, (h.hs / 2 + 0.4, h.head_top + 2.2, -1.0), (1.2, 1.2, 0.5), M('metal', '#dfe4ec'), radius=0.4, name='hairpin')
    h.stole(M('cloth', '#d8cbb8', accent='#a89a88', pattern='stripes'))


def _sign_ain(r, h):
    # clear spheres holding worlds, drifting about him
    orbiters(r, h.torso, (0, h.top + 1, 0), M('gem', '#b8d8ff', glow=True), count=6, radius=10, size=1.8, speed=0.02, name='worlds')


def _sign_cursed_love(r, h):
    # red cords hung with crosses about her hair and waist
    for k, (parent, at) in enumerate(((h.head, (-4.6, h.head_top + 3.0, 1.0)), (h.head, (4.6, h.head_top + 3.0, 1.0)),
                                      (h.hips, (-3.6, h.pelvis_top + 0.5, -2.6)), (h.hips, (3.6, h.pelvis_top + 0.5, -2.6)))):
        hang_cross(r, parent, at, '#c8a050', 'rosary%d' % k, size=0.9, gem='#c0203a', phase=k)


def _sign_miyohime(r, h):
    # bells at the breast; red tassels from the sleeves
    zf = -h.T['chest'][2] / 2 - 0.6
    for x in (-1.2, 0.0, 1.2):
        SC.crbox(h.torso, (x, h.top + 2.4, zf), (0.8, 0.8, 0.8), M('metal', '#e8c050'), radius=0.35, name='bell')
    for fore, sx in ((h.fore_r, -1), (h.fore_l, 1)):
        b, end = _chain(r, fore, (fore.pivot[0] + sx * 1.0, h.wrist_y + 0.4, 1.2), 3, '#c02a3a', 'tassel_' + ('r' if sx < 0 else 'l'))
        SC.crbox(b, end, (0.8, 1.8, 0.8), M('cloth', '#c02a3a', accent='#e8c050', plain=True), radius=0.1, name='tassel')


SIGNS = {'tenki': _sign_tenki, 'elseria': _sign_elseria, 'huang_linghua': _sign_huang, 'ferdinand': _sign_ferdinand, 'nortia': _sign_nortia,
         'lucifara': _sign_lucifara, 'savior': _sign_savior, 'gokuka': _sign_gokuka, 'merlinus': _sign_merlinus, 'arcana': _sign_arcana,
         'shinra': _sign_shinra, 'ain_sof_aur': _sign_ain, 'cursed_love': _sign_cursed_love, 'miyohime': _sign_miyohime}


NO_ORNAMENT = {'kokuhaku', 'brutality', 'taika', 'yggdrasil_avatar', 'fallen_savior'}


def ornaments(r, h, metal, gem, cloth):
    cw, ch, cd = h.T['chest']
    zf = -cd / 2 - h.T['bust'] - 0.5
    # chains from each shoulder to the breast, a pendant where they meet
    for sx in (-1, 1):
        for k in range(7):
            t = k / 6.0
            x = sx * (cw / 2 - 0.7) * (1 - t)
            y = h.top + 0.6 + 3.6 * math.sin(t * math.pi / 2)
            SC.crbox(h.torso, (x, y, zf - 0.1 * math.sin(t * math.pi)), (0.55, 0.55, 0.4), M('metal', metal), radius=0.1, name='chain_link')
    pb = r.bone('pendant', h.torso, (0, h.top + 4.4, zf), anim='hair', amp=0.03, speed=0.06)
    SC.crbox(pb, (0, h.top + 5.2, zf - 0.1), (1.6, 2.0, 0.45), M('metal', metal, stiff=True), radius=0.12, name='pendant')
    SC.crbox(pb, (0, h.top + 5.2, zf - 0.4), (0.9, 1.2, 0.3), M('gem', gem, glow=True), radius=0.05, name='pendant_gem')
    # charms about the waist
    y = h.pelvis_top + 0.4
    a, b = h.ring_at(y)
    for k, ang in enumerate((-1.1, -0.55, 0.0, 0.55, 1.1)):
        x, z = math.sin(ang) * (a + 0.7), -math.cos(ang) * (b + 0.9)
        if getattr(h, 'robe_len', None):
            z -= 0.8
        cb = r.bone('charm%d' % k, h.hips, (x, y, z), anim='hair', amp=0.05, speed=0.08, phase=k)
        SC.crbox(cb, (x, y + 1.0, z), (0.3, 2.0, 0.3), M('metal', metal), radius=0.05, name='charm_chain')
        SC.crbox(cb, (x, y + 2.5, z), (0.9, 0.9, 0.5), M('gem', gem if k % 2 == 0 else metal, glow=k % 2 == 0), radius=0.1, name='charm')
    # long drapes from the shoulders' backs, edged in metal
    L = max(10.0, 24.0 - h.top - 3.0)
    for sx in (-1, 1):
        x = sx * (cw / 2 + 0.3)
        db = r.bone('drape_' + ('r' if sx < 0 else 'l'), h.torso, (x, h.top - 0.2, cd / 2 + 0.6), rot=(0.08, 0, sx * 0.05),
                    anim='cape', amp=0.05, speed=0.06, phase=sx)
        SC.crbox(db, (x, h.top - 0.2 + L / 2, cd / 2 + 0.58), (1.8, L, 0.35), M('cloth', cloth, accent=metal, trim=2, motif=gem),
                 radius=0.05, name='drape', info={'hem': True})
        SC.crbox(db, (x, h.top + 0.4, cd / 2 + 0.2), (1.4, 1.2, 0.6), M('metal', metal, stiff=True), radius=0.1, name='drape_clasp')
    # a gem at each cuff
    aw, ad = h.T['arm']
    for fore in (h.fore_r, h.fore_l):
        x = fore.pivot[0]
        SC.crbox(fore, (x, h.wrist_y - 1.0, -ad / 2 - 0.75), (0.8, 0.8, 0.3), M('gem', gem, glow=True), radius=0.05, name='cuff_gem')


def recipe(fn):
    def made():
        import fine113
        return fine113.apply(_regalia(fn()))                  # (r113) the small things last of all
    made.__name__ = fn.__name__
    RECIPES[fn.__name__] = made
    return fn

# =============================================================================================== humanoids

def hang_cross(r, parent, at, gold, name, size=1.0, gem=None, phase=0.0):
    """(r94, sheets 02 and 03) a gold cross hung on a short chain, swaying: the robes' and sleeves' pendants."""
    x, y, z = at
    cb = r.bone(name, parent, (x, y - 0.6 * size, z), anim='hair', amp=0.04, speed=0.07, phase=phase)
    SC.crbox(cb, (x, y - 0.1 * size, z), (0.3, 1.0 * size, 0.3), M('metal', gold), radius=0.05, name='chain')
    SC.crbox(cb, (x, y + 1.2 * size, z), (0.55 * size, 2.0 * size, 0.45), M('metal', gold), radius=0.05, name='cross_v')
    SC.crbox(cb, (x, y + 0.8 * size, z), (1.6 * size, 0.5 * size, 0.45), M('metal', gold), radius=0.05, name='cross_h')
    if gem:
        SC.crbox(cb, (x, y + 0.8 * size, z - 0.3), (0.45, 0.45, 0.2), M('gem', gem, glow=True), radius=0.03, name='cross_gem')
    return cb


def cross_crown(r, h, gold, gem=None, radius=5.6, lift=2.2, n=10, tall=(2.6, 1.7), tilt=0.1, name='crown', vertical=False):
    """(r94) The sheets' crowns: a gold ring floating over (or, vertical, behind) the head, wider than it, upright spikes
    with a cross bar each, crystals on the tall ones."""
    cy = h.head_top - lift
    cz = 0.4 if not vertical else 6.0
    if vertical:
        cy = h.head_top + h.hs * 0.5
    ring = r.bone(name, h.head, (0, cy, cz), rot=((1.5 if vertical else tilt), 0, 0), anim='float', amp=0.25, speed=0.05)
    SC.torus(ring, (0, cy, cz), radius, 0.42, gold, axis='y', k=8, n=40, name=name + '_band')
    for i in range(n):
        a = 2 * math.pi * i / n
        x, z = radius * math.sin(a), cz - radius * math.cos(a)
        t = tall[i % 2]
        SC.sweep(ring, [(x, cy, z), (x, cy - t, z)], 0.27, 0.27, gold, k=4, caps=('flat', 'point'), name=name + '_spike', info={'hem': False})
        SC.sweep(ring, [(x - 0.65, cy - t * 0.62, z), (x + 0.65, cy - t * 0.62, z)], 0.19, 0.19, gold, k=4, caps=('flat', 'flat'),
                 name=name + '_cross', info={'hem': False})
        if gem and i % 2 == 0:
            TK.crystal(ring, (x, cy - t - 0.8, z), 0.45, gem, long=1.8)
    return ring

@recipe
def kokuhaku():
    # 剣神 炬珀 — 純白の長髪、龍神の角二本、長い尾、月光のような白銀の肌、深い蒼に金色の光の瞳、
    # 古びた剣を一振り（抜刀・迎撃）、蒼白い炎の残光。神龍の力は封じ、剣の道だけを究める寡黙な剣士。
    # (r94, sheet 01, made the way the pack's equipment is made: the Ronin set's layered waist plates and cuffs, a white
    # haori with navy edges and a hem of gold-studded navy, an obi with a gold clasp and hanging cords, navy boots
    # strapped in gold; dark slate horns hung with navy-and-gold tassels; a long, thick white tail)
    r = Rig('kokuhaku')
    h = Humanoid(r, 'player_f', skin='#f7ebe6', accent='#80d8ff')
    navy, navy2, gold, white = '#232c52', '#161c38', '#d9b45a', '#f4f5fa'
    # (r94, the user: "バランス") the reference mobs' balance: the clothes close to the body, the haori to the knee, the
    # hakama to mid-shin, white leg wraps and navy boots showing, modest sleeves
    h.body(top_mat=M('cloth', white, accent=navy, pattern='kimono'), bottom_mat=M('cloth', navy),
           legs_mat=M('cloth', '#eceef4', accent='#c8ccd8', stiff=True), boots_mat=M('cloth', navy, accent=gold, trim=2, stiff=True),
           arms_mat=M('cloth', white, accent=navy, trim=2), neck='v', boots_h=3)
    h.skirt(M('cloth', navy, accent=gold, trim=2, motif=gold), length=12, flare=-0.4, tiers=1, name='hakama')
    h.robe(M('cloth', white, accent=navy, trim=2, motif=gold), length=9.0, flare=1.8, split=True)
    h.cuffs(M('cloth', white, accent=navy, trim=2, motif=gold), at=9)
    h.obi(M('cloth', navy, accent=gold, pattern='band'), knot=M('cloth', navy, accent=gold))
    # the obi's gold clasp and two navy cords with gold beads hanging from it
    ob = r.bone('obi_clasp', h.hips, (0, h.pelvis_top - 0.4, 0))
    zf = -h.ring_at(h.pelvis_top - 0.4)[1] - 0.6
    SC.crbox(ob, (0.0, h.pelvis_top - 0.5, zf), (2.2, 1.6, 0.5), M('metal', gold, stiff=True), radius=0.1, name='clasp')
    SC.crbox(ob, (0.0, h.pelvis_top - 0.5, zf - 0.3), (0.8, 0.8, 0.3), M('gem', '#5fb8f0', glow=True), radius=0.05, name='clasp_gem')
    for dx in (-0.7, 0.7):
        cb = r.bone('cord' + ('_r' if dx < 0 else '_l'), ob, (dx, h.pelvis_top + 0.3, zf), anim='hair', amp=0.05, speed=0.08, phase=dx)
        SC.crbox(cb, (dx, h.pelvis_top + 2.6, zf - 0.1), (0.4, 4.2, 0.4), M('cloth', navy, plain=True), radius=0.05, name='cord')
        SC.crbox(cb, (dx, h.pelvis_top + 5.1, zf - 0.1), (0.8, 0.9, 0.8), M('metal', gold), radius=0.1, name='bead')
        SC.crbox(cb, (dx, h.pelvis_top + 6.2, zf - 0.1), (0.7, 1.4, 0.7), M('cloth', navy, accent=gold, plain=True), radius=0.05, name='tassel')
    # gold straps over the navy boots, white toes
    for sx in (-1, 1):
        sb = h.shin_r if sx < 0 else h.shin_l
        x = sb.pivot[0]
        SC.crbox(sb, (x, 21.0, 0), (h.T['shin'][0] + 0.7, 0.7, h.T['shin'][1] + 0.7), M('metal', gold, stiff=True), radius=0.05, name='strap')
        SC.crbox(sb, (x, 23.3, -2.0), (h.T['shin'][0] + 0.55, 1.3, 1.9), M('cloth', '#f2f2f6', stiff=True), radius=0.1, name='toe')
    # (r94, the user: "目も角も指示したのと違う") the eyes as the reference mobs draw them, two by two and quiet: deep navy
    # with a gold light low in the iris (深い蒼に金色の光の瞳), not glowing
    h.head_cube({'iris': '#2b55c8', 'iris2': '#ffd45a', 'glow_eyes': True})     # (r94, the user) the white-and-blue eyes as they were
    h.hair('#eceef5', style='very_long', length=20, tip='#d6dcea')
    r.no_side_locks = True                    # (the user: "顔の横の髪はいらない") no locks beside the face
    # the horns as the reference mobs build them (the Ender Dragon Girl's): square rods, not a turned tube; up from the
    # crown, then swept back, pale grey over a dark root
    from creatures_ia import chain_boxes
    for sx in (-1, 1):
        # (r94) dragon horns of square links, thick at the root above the ears, arcing back past the head, the tip turned up
        hb = r.bone('horn_' + ('r' if sx < 0 else 'l'), h.head, (sx * 4.2, h.head_top + 2.0, 0.5))
        x0, y0 = sx * 4.3, h.head_top + 2.4
        chain_boxes(hb, [(x0, y0, -0.6), (x0 + sx * 0.9, y0 - 1.1, 0.9)], 2.2, 2.0, M('horn', '#4e5462', plain=True))
        chain_boxes(hb, [(x0 + sx * 0.9, y0 - 1.1, 0.9), (x0 + sx * 1.5, y0 - 2.2, 3.0), (x0 + sx * 1.7, y0 - 2.6, 5.4),
                         (x0 + sx * 1.5, y0 - 3.6, 7.4), (x0 + sx * 1.2, y0 - 5.2, 8.4)], 1.9, 0.6,
                    M('horn', '#b9bfcc', tip='#eef1f6', plain=True))
        for k, (dy, dz) in enumerate(((-2.0, 2.6), (-2.4, 4.8))):                       # small ridges along its back
            chain_boxes(hb, [(x0 + sx * 1.6, y0 + dy, dz), (x0 + sx * 1.6, y0 + dy - 0.9, dz + 0.6)], 0.6, 0.3, M('horn', '#8e94a2', plain=True))
    # navy-and-gold tassels hung from the horns' roots
    for sx in (-1, 1):
        hx = sx * 5.2
        tb = r.bone('horn_tassel' + ('_r' if sx < 0 else '_l'), h.head, (hx, h.head_top + 1.0, 0.6), anim='hair', amp=0.06, speed=0.08, phase=sx)
        SC.crbox(tb, (hx, h.head_top + 1.0, 0.6), (0.9, 0.9, 0.9), M('metal', gold), radius=0.1, name='knot')
        SC.crbox(tb, (hx, h.head_top + 3.2, 0.6), (0.5, 3.4, 0.5), M('cloth', navy, plain=True), radius=0.05, name='tassel_cord')
        SC.crbox(tb, (hx, h.head_top + 5.4, 0.6), (0.9, 1.6, 0.9), M('cloth', navy, accent=gold, plain=True), radius=0.05, name='tassel')
    # (r94) the tail as square links like the horns: thick at the root, curving down behind her and out to her left,
    # grey spines along its top
    tb = r.bone('tail0', h.hips, (0, h.hip_y - 1.0, 1.8), anim='tail', i=0, amp=0.1, speed=0.07)
    y0 = h.hip_y
    pts = [(0, y0 - 1.0, 1.6), (0.3, y0 + 0.8, 4.4), (1.4, y0 + 3.6, 7.2), (3.0, y0 + 6.6, 8.8), (4.8, y0 + 9.4, 9.0),
           (6.4, y0 + 11.6, 7.6), (7.4, y0 + 12.8, 5.6)]
    chain_boxes(tb, pts, 4.4, 1.0, M('scale', '#e8ecf4', accent=navy, plain=True))
    for k in range(1, len(pts) - 1):
        p, q = np.array(pts[k]), np.array(pts[k + 1])
        m = (p + q) / 2
        w = 4.4 + (1.0 - 4.4) * k / (len(pts) - 1)
        chain_boxes(tb, [tuple(m + (0, -w * 0.45, 0)), tuple(m + (0, -w * 0.45 - 1.4, 0.8))], 1.0, 0.4, M('horn', '#8e94a2', plain=True))
    # the hair a silvered white, so the head is not a block of plain white
    # 古びた剣: worn straight-backed blade with a pale blue afterglow, drawn in the right hand
    b, at = P.hand(h, 'r', P.POINT_FORWARD)
    P.katana(b, at, M('metal', '#b8c0cc', edge_glow='#7fd6ff'), M('metal', '#8a7a52'), M('cloth', '#1c2440', accent='#c8d8ff', pattern='stripes'), length=20)
    # 無音の鞘 at the left hip
    saya = r.bone('saya', h.hips, (3.4, h.pelvis_y, -0.6), rot=(1.0, 0.1, -0.25))
    SC.sweep(saya, [(3.4, h.pelvis_y - 0.6, -0.6), (3.4, h.pelvis_y + 11, -0.6)], [0.42, 0.36], 0.32, M('metal', '#1b2238'),
             k=8, caps=('flat', 'round'), name='scabbard', info={'hem': False})
    SC.torus(saya, (3.4, h.pelvis_y - 0.3, -0.6), 0.45, 0.16, M('metal', '#d9c27a'), axis='y', k=6, n=12, name='koiguchi')
    return r

@recipe
def riha():
    # 天冠詠者 理覇 — 雪白の髪、頭上の淡い光の天冠、可憐、言霊の神子＋虚飾の悪魔、明るく気ままな旅人
    # (r94, after sheet 02) a long layered robe of white, gold and deep violet, wide white sleeves trimmed violet and gold,
    # a gold spiked crown set with violet gems, glowing lavender cards about her and a book in her hand
    r = Rig('riha')
    h = Humanoid(r, 'woman', skin='#fbe7df', accent='#e8c35a')
    gold, violet, ink = '#e2bb55', '#3b2c63', '#241a33'
    # (r94, sheet 02 again: "キャラの原文確認して") a short dark violet dress over bare legs, black-and-gold boots on white
    # soles, the long white robe open down the front over it, its edges and pointed hem panels worked with gold crosses,
    # violet-lined; wide white sleeves cuffed in violet and gold
    h.body(top_mat=M('cloth', ink, accent=gold, pattern='cross'), bottom_mat=M('cloth', ink),
           legs_mat=M('skin', '#fbe7df'), boots_mat=M('cloth', ink, accent=gold, trim=2, pattern='cross'), boots_h=4,
           arms_mat=M('cloth', '#fbf8f0', accent=violet, trim=2))
    h.skirt(M('cloth', ink, accent='#b49cf0', trim=1), length=7, flare=0.6, tiers=1)
    h.robe(M('cloth', '#fbf8f0', accent=gold, trim=3, pattern='cross', motif=violet), flare=2.0, split=True)
    h.obi(M('cloth', violet, accent=gold, pattern='band'))
    h.kimono_sleeves(M('cloth', '#fbf8f0', accent=gold, trim=2, motif=violet), drop=7)
    # gold crosses hung on chains down the robe's front edges
    for sx in (-1, 1):
        for k, dy in enumerate((3.0, 8.0, 13.0)):
            y = h.pelvis_top + dy
            a, b2 = h.ring_at(min(y, h.pelvis_top + 2))
            x, z = sx * 2.6, -b2 - 0.9 - dy * 0.06
            cb = r.bone('robe_cross_%s%d' % ('r' if sx < 0 else 'l', k), h.hips, (x, y - 1.2, z), anim='hair', amp=0.04, speed=0.07, phase=k)
            SC.crbox(cb, (x, y - 0.6, z), (0.3, 1.2, 0.3), M('metal', gold), radius=0.05, name='chain')
            SC.crbox(cb, (x, y + 0.6, z), (0.5, 1.8, 0.4), M('metal', gold), radius=0.05, name='cross_v')
            SC.crbox(cb, (x, y + 0.2, z), (1.4, 0.45, 0.4), M('metal', gold), radius=0.05, name='cross_h')
    # dark violet ribbons tied in the hair, one each side
    for sx in (-1, 1):
        rb = r.bone('ribbon_' + ('r' if sx < 0 else 'l'), h.head, (sx * 4.3, h.head_top + 3.0, 1.5), anim='hair', amp=0.05, speed=0.07, phase=sx)
        SC.crbox(rb, (sx * 4.5, h.head_top + 3.0, 1.5), (0.8, 1.0, 1.0), M('cloth', violet, plain=True), radius=0.05, name='ribbon_knot')
        for dy in (-1, 1):
            SC.crbox(rb, (sx * 4.7, h.head_top + 3.0 + dy * 1.1, 2.3), (0.5, 1.6, 2.2), M('cloth', violet, accent=gold, plain=True),
                     radius=0.05, name='ribbon_loop')
    h.head_cube({'iris': '#7ab8ec', 'iris2': '#ffd76a', 'style': 'big', 'mouth': 'smile', 'blush': True})
    h.hair('#fdfdff', style='very_long', length=18, tip='#e9e4f6', ahoge=True)
    # 天冠: a gold ring floating above the head, wider than it, with upright cross-tipped spikes and violet crystals
    cy = h.head_top - 2.2
    ring = r.bone('crown', h.head, (0, cy, 0.4), rot=(0.1, 0, 0), anim='float', amp=0.25, speed=0.05)
    SC.torus(ring, (0, cy, 0.4), 5.6, 0.45, M('metal', gold), axis='y', k=8, n=40, name='crown_band')
    for i in range(10):
        a = 2 * math.pi * i / 10
        x, z = 5.6 * math.sin(a), 0.4 - 5.6 * math.cos(a)
        tall = 2.6 if i % 2 == 0 else 1.7
        SC.sweep(ring, [(x, cy, z), (x, cy - tall, z)], 0.28, 0.28, M('metal', gold), k=4, caps=('flat', 'point'), name='crown_spike',
                 info={'hem': False})
        SC.sweep(ring, [(x - 0.7, cy - tall * 0.62, z), (x + 0.7, cy - tall * 0.62, z)], 0.2, 0.2, M('metal', gold), k=4,
                 caps=('flat', 'flat'), name='crown_cross', info={'hem': False})
        if i % 2 == 0:
            TK.crystal(ring, (x, cy - tall - 0.9, z), 0.5, M('gem', '#9a72e6', glow=True), long=1.8)
    orbiters(r, h.torso, (0, h.top + 3, 0), M('cloth', '#9a82e8', accent='#f6f2ff', trim=1, pattern='cross', pattern_glow=True, glow=True),
             count=8, radius=11, speed=0.03, name='words', shapes=[(1.6, 2.4, 0)])
    # 詠唱の書, held open before her at the left side
    b, at = P.hand(h, 'l', P.upright('l'))
    P.book(b, (at[0] + 1.2, at[1] - 1.0, at[2] - 3.2), M('cloth', violet, accent=gold, trim=1), M('cloth', '#f4eedc'))
    return r

@recipe
def tenki():
    # 唯我万象 天輝 — 白金の長髪、淡い蒼と金の瞳、完成された美の青年、白と金の荘厳な装束（王の礼服＋神官の祭服）
    # (r94, after sheet 03) a white-and-gold mantle and robe open over a navy front panel, a floating cross crown with blue
    # stones, near-white platinum hair to the waist
    r = Rig('tenki')
    h = Humanoid(r, 'man', skin='#f6e3d6', accent='#e2b33e')
    gold, navy = '#e2b33e', '#26305c'
    h.body(top_mat=M('cloth', '#fffaee', accent=gold, pattern='kimono'), bottom_mat=M('cloth', navy), legs_mat=M('cloth', '#f6efe0'),
           boots_mat=M('cloth', '#fffaee', accent=gold, trim=2), arms_mat=M('cloth', '#fffaee', accent=gold, trim=2), hands_mat=M('cloth', '#3a3040'))
    h.skirt(M('cloth', '#fffaee', accent=gold, trim=1, pattern='cross'), length=16, flare=0.0, tiers=1)
    # (r94, sheet 03) the navy panel down the front and back, edged in gold, a gold star with a blue stone on it
    for zs in (-1, 1):
        y0 = h.pelvis_top + 0.4
        z = zs * (h.ring_at(y0 + 2)[1] + 2.2)
        pb = r.bone('panel_' + ('f' if zs < 0 else 'b'), h.hips, (0, y0, z), rot=(zs * 0.1, 0, 0), anim='cape', amp=0.02, speed=0.05)
        SC.crbox(pb, (0, y0 + 8.0, z), (3.6, 16.0, 0.35), M('cloth', navy, accent=gold, trim=2, pattern='cross'), radius=0.05, name='panel')
        SC.crbox(pb, (0, y0 + 9.0, z + zs * 0.25), (2.0, 2.0, 0.2), M('metal', gold), radius=0.05, name='panel_star')
        SC.crbox(pb, (0, y0 + 9.0, z + zs * 0.4), (0.8, 0.8, 0.2), M('gem', '#4a78d8', glow=True), radius=0.03, name='panel_gem')
    h.robe(M('cloth', '#fffaee', accent=gold, trim=3, pattern='embroidery'), flare=3.4, split=True)
    h.kimono_sleeves(M('cloth', '#fffaee', accent=gold, trim=2), drop=4)
    h.cape(M('cloth', '#f8f2e4', accent=gold, trim=3, pattern='cross'), length=19, width=11)
    h.belt(M('metal', gold), buckle=M('gem', '#4a78d8'))
    h.head_cube({'iris': '#5a8ad8', 'iris2': '#ffd76a', 'style': 'calm', 'glow_eyes': True})
    h.hair('#f6f0e0', style='very_long', length=17, tip='#e8dcc0', bangs='parted')
    cross_crown(r, h, M('metal', gold), M('gem', '#4a78d8', glow=True), radius=5.0, lift=1.4, n=8, tall=(2.2, 1.5))
    # (r94, sheet 03) gold crosses with blue stones hung from the sleeves' ends and down the mantle's open edges
    aw, ad = h.T['arm']
    for fore, sx in ((h.fore_r, -1), (h.fore_l, 1)):
        x = fore.pivot[0]
        for k, dz in enumerate((-1.0, 1.6)):
            hang_cross(r, fore, (x + sx * 0.6, h.wrist_y + 1.2 + 1.6 * k, dz), gold, 'sleeve_cross_%s%d' % ('r' if sx < 0 else 'l', k),
                       size=1.1, gem='#4a78d8', phase=k)
    for sx in (-1, 1):
        for k, dy in enumerate((4.0, 10.0, 16.0)):
            y = h.pelvis_top + dy
            hang_cross(r, h.hips, (sx * 3.4, y, -h.ring_at(h.pelvis_top + 1)[1] - 1.2 - dy * 0.09), gold,
                       'robe_cross_%s%d' % ('r' if sx < 0 else 'l', k), size=1.0, gem='#4a78d8', phase=k + sx)
    return r

@recipe
def berit():
    # 万界錬成 ベーリット — 無造作に束ねた黒銀の長髪、琥珀色の瞳、白衣とも礼装ともつかない外套、試験管・魔晶石、金と黒の錬成紋
    r = Rig('berit')
    h = Humanoid(r, 'woman', skin='#f4ddd2', accent='#d5a449')
    coat = M('cloth', '#f4f2ec', accent='#d5a449', trim=2, pattern='embroidery')
    h.body(top_mat=M('cloth', '#22305c', accent='#d5a449', pattern='circuit'), bottom_mat=M('cloth', '#22305c'),   # (r113, the text) dark navy
           legs_mat=M('cloth', '#1c2748'), boots_mat=M('cloth', '#1b1a20', accent='#d5a449', trim=2), boots_h=5, arms_mat=coat,
           hands_mat=M('cloth', '#1e1c22', accent='#e2b34c', pattern='runes', pattern_glow=True), neck='round')
    h.jacket(M('cloth', '#eeeee9', accent='#d5a449'))
    h.coat_tails(coat, length=15)
    h.belt(M('cloth', '#5a4630'))
    for i, col in enumerate(['#6fe3a8', '#e36fb2', '#6fb0e3']):
        y = h.pelvis_y + 1.0
        TK.vial(h.hips, (-1.6 + i * 1.6, y, -h.ring_at(y)[1] - 0.75), M('gem', '#d8f0ff', glow=False), M('energy', col), r=0.42, L=1.5)
    h.head_cube({'iris': '#e09a2a', 'iris2': '#fff0a0', 'mouth': 'smirk'})
    h.hair('#1c1c26', style='very_long', length=16, tip='#d8d8e4', ponytail=True, bangs='messy')    # (r94, sheet 05) black, streaked white
    b, at = P.hand(h, 'l', (0.6, 0, 0))
    P.flask(b, at, M('gem', '#d8f0ff', glow=False), M('energy', '#7df0c8'))
    orbiters(r, h.torso, (0, h.top + 4, 0), [M('gem', '#d5a449'), M('gem', '#7df0c8'), M('metal', '#b0b6c4')], count=3,
             radius=9, size=2, speed=0.05, name='reagents')
    return r

@recipe
def elseria():
    # 星脈魔祖 エルセリア — 腰より長い白銀の髪、宝石の瞳、尖った耳、星と翼の装飾の純白の長衣と巨大な外套、寡黙な少女の姿、原初星辰杖
    r = Rig('elseria')
    h = Humanoid(r, 'woman', skin='#f8e8e2', accent='#89cbea')
    robe = M('cloth', '#f6f9ff', accent='#7fbde6', trim=2, pattern='stars', pattern_glow=True)
    h.body(top_mat=M('cloth', '#f6f9ff', accent='#7fbde6', seam=True), bottom_mat=robe, legs_mat=M('cloth', '#e8eef8'),
           boots_mat=M('cloth', '#c9d8ee'), arms_mat=M('cloth', '#f6f9ff', accent='#7fbde6', trim=2))
    h.robe(robe, flare=2.2)
    h.cape(M('cloth', '#2f4a7a', accent='#bfe4ff', pattern='stars', pattern_glow=True, trim=2), length=21, width=12)
    h.head_cube({'iris': '#3fb0d8', 'iris2': '#d8f8ff', 'style': 'calm', 'glow_eyes': True})
    h.hair('#ecf3ff', style='very_long', length=22, tip='#cfe2ff', bangs='blunt')
    h.ears('elf', length=4)
    b, at = P.hand(h, 'l', P.upright('l'))
    top = P.staff(b, at, M('wood', '#ece4d4'), length=27, below=9)
    P.star_head(b, top, M('gem', '#9fe6ff'), M('ring', '#c8e8ff', width=0.2, spikes=4))
    return r

@recipe
def valeria():
    # 万機創匠 ヴァレリア — 無造作に束ねた艶やかな黒髪、長身の美女、油染みの作業着、指輪・耳飾り・手袋に機構、工作手甲
    r = Rig('valeria')
    h = Humanoid(r, 'woman', skin='#f2d8c6', accent='#e7a444', lh=13, th=12)
    work = M('cloth', '#4b3f34', accent='#e7a444', pattern='marks')
    h.body(top_mat=M('cloth', '#2a2c33', accent='#e7a444', pattern='band'), bottom_mat=work, legs_mat=work,
           boots_mat=M('metal', '#5a4a3a', rivets=True), arms_mat=M('skin', '#f2d8c6'),
           hands_mat=M('metal', '#7a6a58', accent='#ffbf5a', pattern='circuit', pattern_glow=True), sleeve_len=2)
    h.belt(M('cloth', '#6a4a2a'), buckle=M('metal', '#e7a444'))
    h.cuffs(M('metal', '#8a7a64', rivets=True), at=7)
    for i in range(3):
        y = h.pelvis_y + 1.3
        SC.crbox(h.hips, (-2.0 + i * 2.0, y, -h.ring_at(y)[1] - 0.6), (0.6, 2.2, 0.6), M('metal', '#9aa2ae'), radius=0.2, name='tool')
    h.head_cube({'iris': '#c87a2a', 'mouth': 'smile'})
    h.hair('#1a2030', style='long', length=12, tip='#2a3448', ponytail=True, bangs='swept')
    h.jacket(M('cloth', '#8a7656', accent='#4a3a2a', pattern='marks'), rows=12)
    h.coat_tails(M('cloth', '#8a7656', accent='#4a3a2a', trim=1), length=12)
    for sx in (-1, 1):
        TK.crystal(h.head, (sx * (h.hs / 2 + 0.25), h.head_top + h.hs * 0.85, 0.0), 0.3, M('gem', '#ffbf5a'))
    b, at = P.hand(h, 'r', P.POINT_FORWARD)
    P.hammer(b, at, M('metal', '#9aa2ae', rivets=True, accent='#e7a444', pattern='band'), M('wood', '#6a4a2a'))
    orbiters(r, h.torso, (0, h.top, 0), M('metal', '#c8b080', rivets=True), count=2, radius=10, size=2, speed=0.04, name='drones')
    return r

@recipe
def huang_linghua():
    # 黄天龍仙 皇玲華 — 雪白の長髪、淡い赤紫の瞳、黒金の冠のような龍角、赤い飾り紐、黒の武官服と青緑の長衣、
    # 黄金の龍文の装甲、細身の杖（三界龍術杖）
    r = Rig('huang_linghua')
    h = Humanoid(r, 'woman', skin='#f8e8e0', accent='#d8b754')
    teal = M('cloth', '#17494c', accent='#d8b754', trim=2, pattern='embroidery')
    h.body(top_mat=M('cloth', '#1c1a22', accent='#d8b754', pattern='gold_lines'), bottom_mat=M('cloth', '#17494c'),
           legs_mat=M('cloth', '#1c1a22'), boots_mat=M('metal', '#2a2420', accent='#d8b754', pattern='trim'),
           arms_mat=M('cloth', '#17494c', accent='#d8b754', trim=2))
    h.robe(teal, flare=2.0, split=True)
    h.shoulder_pads(M('metal', '#d8b754', rivets=True))
    h.breastplate(M('metal', '#d8b754', rivets=True, accent='#8a6a20', pattern='dragon'))
    h.head_cube({'iris': '#c870a8', 'iris2': '#ffd0f0', 'style': 'calm'})
    h.hair('#fbfbff', style='very_long', length=19, tip='#f0e8f8', bangs='blunt')
    for sx in (-1, 1):
        cx = sx * (h.hs / 2 + 0.6)
        cord = r.bone('cord_' + ('r' if sx < 0 else 'l'), h.head, (cx, h.head_top + 2.5, 1), anim='hair', amp=0.05, speed=0.08, phase=sx)
        SC.sweep(cord, SC.bezier((cx, h.head_top + 2.3, 1), (cx + sx * 0.4, h.head_top + 5.5, 1.3), (cx + sx * 0.2, h.head_top + 9, 1.1), n=8),
                 0.3, None, M('cloth', '#d8303a', accent='#ffd36b'), k=6, caps=('round', 'round'), name='cord', info={'hem': False})
        TK.sphere(cord, (cx + sx * 0.2, h.head_top + 9.4, 1.1), 0.45, M('cloth', '#ffd36b'))
    h.horns(M('horn', '#23202a', tip='#e8c460', glow=True), kind='dragon', length=9, spread=0.45, base=2)
    tail(r, h.hips, (0, h.hip_y - 1, 2), M('scale', '#efedf4'), segments=6, length=3, width=3, taper=0.84, droop=0.18,
         tip_mat=M('scale', '#d8b754'))
    b, at = P.hand(h, 'r', P.upright('r'))
    top = P.staff(b, at, M('metal', '#2a2420', accent='#d8b754', pattern='rings'), length=25, below=8)
    P.dragon_head(b, top, M('metal', '#d8b754'), M('gem', '#ffe27a'))
    return r

@recipe
def ferdinand():
    # 文明遊匠 フェルディナント — 撫でつけた灰色の髪、片眼鏡の奥の青い瞳、上質な外套に工具・魔石・歯車、油の染みた手袋、万能工具
    r = Rig('ferdinand')
    h = Humanoid(r, 'man', skin='#f2dccd', accent='#8bcfe2')
    coat = M('cloth', '#3c3a52', accent='#c8a050', trim=2)
    h.body(top_mat=M('cloth', '#6a3030', accent='#d8b060', seam=True), bottom_mat=M('cloth', '#2e2c3a'), legs_mat=M('cloth', '#2e2c3a'),
           boots_mat=M('cloth', '#3a2a20'), arms_mat=coat, hands_mat=M('cloth', '#5a4a3a', pattern='marks', accent='#2a2420'),
           collar_mat=M('cloth', '#e8e0d0'))
    h.jacket(M('cloth', '#3c3a52', accent='#c8a050'))
    h.coat_tails(coat, length=12)
    h.belt(M('cloth', '#5a3a20'), buckle=M('metal', '#c8a050'))
    h.head_cube({'iris': '#3a8ad0', 'mouth': 'smile', 'monocle': '#d8b050'})
    h.hair('#949eaa', style='short', length=6, side_locks=False, bangs='slick')
    pack = r.bone('backpack', h.torso, (0, h.top + 3, 2.5))
    pack.box((-3, h.top + 2, 2.5), (6, 7, 3), M('metal', '#8a6a3a', rivets=True), name='pack')
    pack.box((-4, h.top - 1, 3), (1, 5, 1), M('metal', '#b0b6c4'), name='pipe')
    pack.box((3, h.top, 3), (1, 4, 1), M('metal', '#b0b6c4'), name='pipe2')
    orbiters(r, pack, (0, h.top + 1, 6.5), M('metal', '#d8b060', accent='#8a6a3a', pattern='rings'), count=3, radius=5, speed=0.08,
             name='gears', shapes=[(3, 3, 1)])
    b, at = P.hand(h, 'r', P.POINT_FORWARD)
    P.wrench(b, at, M('metal', '#b0b6c4', accent='#8bcfe2', pattern='band'), M('cloth', '#5a3a20'))
    return r

@recipe
def nortia():
    # 無法遊戯 ノルティア — 七歳ほどの中性的な子供、虹色の万華鏡の瞳、無垢な笑顔、遊びとゲームの化身
    # (r94, after sheet 08) a white coat patched in red and navy, navy shorts, red-and-white socks, chunky red shoes, a red and
    # navy jester's cap with a bell, white hair streaked with colours; dice, cards and toy blocks about the child
    r = Rig('nortia')
    h = Humanoid(r, 'child', skin='#fde9e2', accent='#e8c050')
    red, navy, gold = '#d6303c', '#26305a', '#e8c050'
    h.body(top_mat=M('cloth', '#f6f2ee', accent=red, pattern='dots'), bottom_mat=M('cloth', navy, accent=gold, pattern='stars'),
           legs_mat=M('cloth', '#f6f2ee', accent=red, pattern='stripes'), boots_mat=M('cloth', red, accent=navy, trim=2),
           arms_mat=M('cloth', '#f6f2ee', accent=red, trim=2), boots_h=3)
    h.kimono_sleeves(M('cloth', '#f6f2ee', accent=red, trim=2, pattern='dots'), drop=3)
    h.coat_tails(M('cloth', '#f6f2ee', accent=navy, trim=2, pattern='chevron'), length=8)
    h.head_cube({'iris': '#ff5aa8', 'iris2': '#5ae0ff', 'style': 'big', 'mouth': 'grin', 'blush': True, 'glow_eyes': True})
    h.hair('#f8f4f6', style='bob', length=7, tip='#ff9ad0', ahoge=True, side_locks=True)
    # the jester's cap: two floppy lobes, red and navy, a gold bell at each tip
    cap = r.bone('cap', h.head, (0, h.head_top, 0))
    SC.crbox(cap, (0, h.head_top - 0.6, 0), (h.hs + 0.8, 1.6, h.hs + 0.8), M('cloth', gold, accent=navy, pattern='band'), radius=0.3, name='cap_band')
    for sx, col in ((-1, red), (1, navy)):
        lobe = r.bone('cap_' + ('r' if sx < 0 else 'l'), cap, (sx * 1.5, h.head_top - 1.2, 0), anim='hair', amp=0.08, speed=0.07, phase=sx)
        pts = SC.bezier((sx * 1.5, h.head_top - 1.2, 0), (sx * 3.0, h.head_top - 6.0, 0.5), (sx * 6.5, h.head_top - 6.5, 1.0), (sx * 7.5, h.head_top - 3.0, 1.5), n=10)
        SC.sweep(lobe, pts, lambda t: 2.4 * (1 - 0.8 * t), None, M('cloth', col, accent=gold), k=8, caps=('round', 'round'), name='cap_lobe', info={'hem': False})
        TK.sphere(lobe, tuple(pts[-1] + (0, 0.9, 0)), 0.7, M('metal', gold))
    orbiters(r, h.torso, (0, h.top + 3, 0), [M('cloth', '#ffffff', accent='#222222', pattern='dots'), M('cloth', '#f4f0ff', accent=red, pattern='cross'),
             M('cloth', '#5ab0e8', accent='#f4f0ff', pattern='stars'), M('cloth', '#f0c040', accent=red, pattern='cross'), M('cloth', '#ffffff', accent='#222222', pattern='dots')],
             count=5, radius=9, speed=0.05, name='toys', shapes=[(2, 2, 2), (2, 3, 0), (2.2, 2.2, 2.2), (2.2, 2.2, 2.2), (1.6, 1.6, 1.6)])
    r.height = round(24 - h.head_top + 2.0, 3)          # (r94) the tall hat stands above the hitbox, the figure keeps its size
    return r

@recipe
def lucifara():
    # 失楽堕天 ルシファーラ — 漆黒の翼、天使の神々しさと悪魔の妖艶さ、白金の髪、深紅の瞳
    # (r94, after sheet 09) a long black gown open over an ivory front panel with gold crosses, wide black sleeves trimmed in
    # gold, a black-and-gold thorned crown, platinum hair to the floor, great black wings hung with gold crosses
    r = Rig('lucifara')
    h = Humanoid(r, 'woman', skin='#f8e4de', accent='#d8b054')
    gold, black = '#d8b054', '#17131c'
    h.body(top_mat=M('cloth', black, accent=gold, pattern='kimono'), bottom_mat=M('cloth', '#f2ead8'), legs_mat=M('cloth', '#2a1e30'),
           boots_mat=M('cloth', '#120c18', accent=gold), arms_mat=M('cloth', black, accent=gold, trim=2), hands_mat=M('cloth', black))
    h.skirt(M('cloth', '#f2ead8', accent=gold, trim=2, pattern='cross'), length=15, flare=0.0, tiers=1)
    h.robe(M('cloth', black, accent=gold, trim=2, pattern='cross'), flare=9.0, split=True, opening=0.2)   # (r94, sheet 09) a gown spread wide to the floor
    h.kimono_sleeves(M('cloth', black, accent=gold, trim=2), drop=7)
    h.stole(M('cloth', gold, accent='#f2ead8', pattern='cross'))
    h.head_cube({'iris': '#d0203a', 'iris2': '#ff9ab0', 'style': 'calm', 'glow_eyes': True})
    h.hair('#f4ead6', style='very_long', length=21, tip='#e8dcc4')
    h.halo(M('gem', '#eef0f8', accent='#1a1418', glow=True), radius=5.4)   # (r94, the text) the white-silver halo, part blackened
    cross_crown(r, h, M('metal', '#2a2230', accent=gold), M('metal', gold), radius=5.2, lift=1.6, n=10, tall=(2.4, 1.4))
    for sx in (-1, 1):
        wing(r, h.torso, sx, (sx * 1.5, h.top + 3, 2.5), 'feather', M('feather', '#16121c', tip='#2a2430'), span=18, height=17, rest=0.4)
    return r

@recipe
def taika():
    # 超克覇王 辿迦 — 引き締まった肉体、鬼の角と紅の瞳の青年、仙境で武を修めた礼儀正しい武人（拳）
    # (r94, after sheet 10) a sleeveless black gi with red trim, a red sash with long tails, wide black trousers bound at the
    # shin, black hand wraps, black hair tipped red, red oni horns
    r = Rig('taika')
    h = Humanoid(r, 'man', skin='#e8c6aa', accent='#c8302e')
    red, black = '#c8302e', '#221e1e'
    h.body(top_mat=M('cloth', black, accent=red, pattern='kimono'), bottom_mat=M('cloth', black, accent='#3a3030', pattern='asanoha'),
           legs_mat=M('cloth', '#2a2424', accent='#3a3030', pattern='asanoha'), boots_mat=M('cloth', black, accent=red, trim=2),
           arms_mat=M('skin', '#e8c6aa'), hands_mat=M('cloth', black, accent=red, pattern='stripes'), sleeve_len=2, neck='v')
    h.obi(M('cloth', red, accent='#e8c050', pattern='band'), knot=M('cloth', red))
    # (r94, sheet 10) wide black hakama over the legs, a gold lozenge pattern; the red sash's two long tails hanging at his left
    h.skirt(M('cloth', black, accent='#c8a050', trim=1, pattern='asanoha'), length=15, flare=0.6, tiers=1, name='hakama')
    for k, dx in enumerate((2.2, 3.4)):
        y = h.pelvis_top - 0.2
        tb = r.bone('sash_tail%d' % k, h.hips, (dx, y, -h.ring_at(y)[1] - 1.6), rot=(0.12, 0, 0), anim='hair', amp=0.06, speed=0.08, phase=k)
        SC.crbox(tb, (dx, y + 5.0 + k, -h.ring_at(y)[1] - 1.7), (1.4, 10.0 + 2 * k, 0.35), M('cloth', red, accent='#1a1010', trim=1),
                 radius=0.05, name='sash_tail')
    # the sash's long tails hanging at the left hip
    sash = r.bone('sash', h.hips, (3.0, h.pelvis_top, -1.0), anim='cape', amp=0.05, speed=0.07)
    for k, (dx, L) in enumerate(((0.0, 13.0), (1.3, 10.5))):
        SC.crbox(sash, (3.0 + dx, h.pelvis_top + L / 2, -h.ring_at(h.pelvis_top)[1] + 0.6 + k * 0.4), (1.6, L, 0.4),
                 M('cloth', red, accent=black, trim=1, pattern='asanoha'), radius=0.1, name='sash_tail')
    h.cuffs(M('cloth', black, accent=red, trim=2), at=8)
    h.head_cube({'iris': '#e0303a', 'iris2': '#ff9a6a', 'style': 'fierce', 'glow_eyes': True})
    h.hair('#1e1a1a', style='short', length=7, tip='#b82828', side_locks=False, bangs='messy')
    h.horns(M('horn', '#b82828', tip='#f0d0b0'), kind='oni', length=6, base=2.2)
    return r

@recipe
def mary_sue():
    # 覚醒進化 メアリー・スー — 完璧な美女、主人公、無限の覚醒と進化
    # (r94, after sheet 11) navy and white battle dress with gold trim, a long navy overskirt open at the front, armoured
    # gauntlets and greaves set with blue crystals, golden hair with a navy ribbon, crystals of every colour about her hand
    r = Rig('mary_sue')
    h = Humanoid(r, 'woman', skin='#fae6da', accent='#d8b054')
    navy, gold = '#253a7a', '#d8b054'
    h.body(top_mat=M('cloth', navy, accent=gold, pattern='gold_lines'), bottom_mat=M('cloth', '#1c2030'),
           legs_mat=M('cloth', '#1c2030'), boots_mat=M('metal', '#6a4a30', accent=gold, trim=2), arms_mat=M('cloth', '#f6f2ea', accent=navy, trim=2),
           hands_mat=M('metal', '#3a4a7a', accent=gold, pattern='trim'), neck=None)
    h.skirt(M('cloth', '#f6f2ea', accent=gold, trim=1), length=7, flare=0.4, tiers=1)
    h.robe(M('cloth', navy, accent=gold, trim=2, pattern='embroidery'), flare=3.6, split=True, opening=0.4)   # (r94, sheet 11) open wide in front
    h.belt(M('cloth', '#6a4a30'), buckle=M('metal', gold))
    h.shoulder_pads(M('metal', '#f0ece4', accent=gold, rivets=True), size=2.8)
    for sx in (-1, 1):
        for k in range(3):
            TK.crystal(h.torso, (sx * (h.T['sx'] + 2.4), h.top + 0.6 - k * 0.9, -0.6 + k * 0.9), 0.5 - k * 0.08, M('gem', '#6fd8ff', glow=True), long=1.8)
    h.head_cube({'iris': '#3a6ad8', 'iris2': '#b8e0ff', 'mouth': 'smile'})
    h.hair('#f0d68a', style='very_long', length=19, tip='#f8e8b0')
    rib = r.bone('ribbon', h.head, (h.hs / 2 - 0.5, h.head_top + 1.5, 1.0))
    for sx in (-1, 1):
        SC.crbox(rib, (h.hs / 2 - 0.2, h.head_top + 1.5 + sx * 1.2, 1.4), (0.8, 2.2, 1.8), M('cloth', navy, accent=gold, trim=1), radius=0.3, name='bow')
    orbiters(r, h.torso, (0, h.top + 1, 0), [M('gem', '#6fd8ff', glow=True), M('gem', '#b070ff', glow=True), M('gem', '#5ae08a', glow=True),
             M('gem', '#ff8a3a', glow=True)], count=4, radius=8, size=1.8, speed=0.04, name='sparkles', shapes=[(1.6, 2.6, 1.6)])
    return r

@recipe
def savior():
    # 救世天主 セイヴァー — 白銀の神官服、穏やかな微笑みの青年、結界と救済、天然、慈愛の祈祷杖
    # (r94, after sheet 12) a white vestment with blue panels and crosses, wide white sleeves banded in blue, a hood at the
    # back, a gold cross ring standing behind the head with hanging blue banners
    r = Rig('savior')
    h = Humanoid(r, 'man', skin='#f6e4d8', accent='#d8c070')
    blue, gold = '#5470b0', '#d8c070'
    h.body(top_mat=M('cloth', '#f8f9fc', accent=blue, pattern='kimono'), bottom_mat=M('cloth', blue, accent=gold, pattern='cross'),
           legs_mat=M('cloth', '#e8e8ef'), boots_mat=M('cloth', '#f0f2f8', accent=blue, trim=2), arms_mat=M('cloth', '#f8f9fc', accent=blue, trim=2),
           hands_mat=M('cloth', '#ffffff'), neck=None)
    h.skirt(M('cloth', blue, accent=gold, trim=1, pattern='cross'), length=13, flare=0.0, tiers=1)
    h.robe(M('cloth', '#f8f9fc', accent=blue, trim=3, pattern='cross'), flare=3.8, split=True)
    h.kimono_sleeves(M('cloth', '#f8f9fc', accent=blue, trim=2, pattern='cross'), drop=6)
    h.stole(M('cloth', blue, accent='#ffffff', pattern='cross', trim=2))
    h.head_cube({'iris': '#5a98d8', 'style': 'calm', 'mouth': 'smile'})
    h.hair('#e9eaf2', style='short', length=7, bangs='parted')
    cross_crown(r, h, M('metal', gold), None, radius=6.4, n=8, tall=(2.8, 1.8), vertical=True, name='halo')
    return r

@recipe
def gokuka():
    # 外業呪禍 獄華 — 少女のようで獣・竜・病の怪異、肩口の獣毛、牙、鱗、竜の鉤爪、色彩の変わる不定形の液体の衣
    # (r94, after sheet 13) silver-lavender hair to the ground, a black robe dripping to the floor with glowing violet crosses,
    # a great pale fur collar, black horns, bone-white dragon claws
    r = Rig('gokuka')
    h = Humanoid(r, 'woman', skin='#eadce8', accent='#9a6ae0')
    goo = M('cloth', '#18141f', accent='#9a6ae0', pattern='cross', pattern_glow=True)
    h.body(top_mat=goo, bottom_mat=goo, legs_mat=M('scale', '#2a2234'), boots_mat=M('horn', '#2a1a2a', tip='#9a6ae0'),
           arms_mat=M('cloth', '#18141f', accent='#9a6ae0', trim=1), hands_mat=M('horn', '#e8e4ec', tip='#b8a8d8'), neck=None)
    h.robe(M('cloth', '#18141f', accent='#9a6ae0', trim=1, pattern='cross', pattern_glow=True), flare=4.6)
    h.kimono_sleeves(M('cloth', '#18141f', accent='#9a6ae0', trim=1, pattern='cross', pattern_glow=True), drop=8)
    h.fur_collar(M('fur', '#d8d4dc', tip='#a8a0b4'))
    h.head_cube({'iris': '#4a3290', 'iris2': '#c8a0ff', 'style': 'calm', 'glow_eyes': True})
    h.hair('#17131c', style='very_long', length=22, tip='#6a3a8a', bangs='messy')   # (r94, the text) black, its ends murky violet
    h.horns(M('horn', '#1e1826', tip='#9a6ae0', glow=True), kind='dragon', length=8, spread=0.4, base=2)
    for side in ('r', 'l'):
        P.claws(h, side, M('horn', '#e8e4ec', tip='#b8a8d8'), length=5)
    orbiters(r, h.torso, (0, h.top + 6, 0), M('gem', '#9a6ae0', glow=True), count=4, radius=8, size=1.4, speed=0.03, name='drops')
    return r

@recipe
def merlinus():
    # 魔導深淵 メルリヌス — 白銀の髪、深い紫のローブの幼い少女（元は老賢者）、悠久の叡智の瞳、お茶目、杖と無詠唱の魔導書
    # (r94, after sheet 14) a wide-brimmed violet witch's hat with a gold band and cyan stones, a violet robe with gold and cyan
    # runes, a white skirt under it, a dark grimoire glowing cyan held open
    r = Rig('merlinus')
    h = Humanoid(r, 'child', skin='#fbe8e0', accent='#d8b054')
    vio, gold, cyan = '#3a2458', '#d8b054', '#4ee0e0'
    robe = M('cloth', vio, accent=cyan, trim=2, pattern='runes', pattern_glow=True, glow_amount=0.35)
    h.body(top_mat=M('cloth', vio, accent=gold, pattern='gold_lines'), bottom_mat=M('cloth', '#f2eef4'), legs_mat=M('cloth', '#1e1828'),
           boots_mat=M('cloth', '#1e1828', accent=gold, trim=2), arms_mat=M('cloth', vio, accent=gold, trim=2))
    h.skirt(M('cloth', '#f2eef4', accent=vio, trim=1), length=9, flare=0.0, tiers=1)
    h.robe(robe, flare=3.4, split=True)
    h.kimono_sleeves(M('cloth', vio, accent=gold, trim=2), drop=5)
    h.head_cube({'iris': '#9a6af0', 'iris2': '#e0d0ff', 'style': 'big', 'mouth': 'smile', 'blush': True})
    h.hair('#eef1ff', style='very_long', length=15, tip='#d8dcf8')
    # the witch's hat: a wide brim, a tall cone bent back at the tip, a gold band with cyan stones
    hat = r.bone('hat', h.head, (0, h.head_top, 0), anim='sway', ax=2, amp=0.03, speed=0.05)
    hm = M('cloth', vio, accent=gold, pattern='stars')
    SC.torus(hat, (0, h.head_top + 0.6, 0), 6.2, 0.55, hm, axis='y', k=6, n=32, name='brim')
    SC.sweep(hat, [(0, h.head_top + 0.6, 0), (0, h.head_top + 0.3, 0)], [6.2, 6.0], None, hm, k=24, caps=('flat', 'flat'), name='brim_disc', info={'hem': False})
    pts = SC.bezier((0, h.head_top + 0.5, 0), (0, h.head_top - 5, 0.4), (0, h.head_top - 8.5, 2.0), (0, h.head_top - 9.5, 5.0), n=12)
    SC.sweep(hat, pts, lambda t: 4.6 * (1 - 0.92 * t), None, hm, k=12, caps=('flat', 'point'), name='cone', info={'hem': False})
    SC.torus(hat, (0, h.head_top - 0.6, 0), 4.3, 0.42, M('metal', gold), axis='y', k=6, n=28, name='hat_band')
    TK.crystal(hat, (0, h.head_top - 0.7, -4.5), 0.55, M('gem', cyan, glow=True), long=1.4)
    for sx in (-1, 1):
        TK.crystal(hat, (sx * 5.4, h.head_top + 1.6, -1.5), 0.4, M('gem', cyan, glow=True), long=1.8)
    bk = r.bone('grimoire', h.torso, (7, h.top + 2, -3), anim='float', amp=0.8, speed=0.08)
    P.book(bk, (7, h.top + 2, -3), M('cloth', '#1a2230', accent=cyan, pattern='runes', pattern_glow=True), M('cloth', '#f0e6c8'))
    r.height = round(24 - h.head_top + 3.0, 3)          # (r94) the tall hat stands above the hitbox, the figure keeps its size
    return r

@recipe
def arcana():
    # 運命流転 アルカナ — 奇跡のような美貌と神聖な光の天使、星の光を編んだ羽、過去現在未来を映す瞳、運命札
    # (r94, after sheet 20) a cream and violet layered robe with gold stars, wide sleeves, cream hair in long waves, a gold
    # star ring over the head, wings of cream and lavender light with gold stars, gold chains of stars about her
    r = Rig('arcana')
    h = Humanoid(r, 'woman', skin='#faeae2', accent='#dabd72')
    vio, cream, gold = '#5a4486', '#f4ecd8', '#dabd72'
    h.body(top_mat=M('cloth', cream, accent=vio, pattern='kimono'), bottom_mat=M('cloth', vio), legs_mat=M('cloth', '#e6e0f0'),   # (r94, sheet 20) cream above
           boots_mat=M('cloth', cream, accent=gold, trim=2), arms_mat=M('cloth', cream, accent=vio, trim=2))
    h.skirt(M('cloth', vio, accent=gold, trim=2, pattern='stars', pattern_glow=True), length=15, flare=0.0, tiers=1)
    h.robe(M('cloth', cream, accent=gold, trim=2, pattern='embroidery'), flare=4.4, split=True)
    h.kimono_sleeves(M('cloth', cream, accent=vio, trim=2), drop=7)
    h.head_cube({'iris': '#7a6ad8', 'iris2': '#ffe9a0', 'style': 'calm', 'mouth': 'smile', 'glow_eyes': True})
    h.hair('#eeeef6', style='very_long', length=21, tip='#e8d8ff')   # (r94, the text) white-silver, gold and lilac lit
    cross_crown(r, h, M('metal', gold), M('gem', '#ffe9a0', glow=True), radius=5.6, lift=1.8, n=8, tall=(2.6, 1.6))
    for sx in (-1, 1):
        # (r94, the text) six white wings: three pairs, the lower ones smaller
        for k, (dy, sp, hg) in enumerate(((0, 18, 17), (5, 14, 12), (9, 10, 9))):
            wing(r, h.torso, sx, (sx * 1.5, h.top + 3 + dy, 2.5 + k * 0.4), 'feather', M('feather', '#f8f6f2', tip='#d8c8ff', glow=True),
                 span=sp, height=hg, rest=0.45 + 0.15 * k)
    orbiters(r, h.torso, (0, h.top + 1, 0), M('plane', '#ffe08a', shape='star', glow=True), count=6, radius=10, speed=0.03,
             name='cards', shapes=[(1.6, 1.6, 0)])
    return r

@recipe
def hakyoku():
    # 無窮覇帝 覇極 — 龍の尾と翼、獣の四肢、王冠のような角、十歳ほどの美少女と獣と兵器の混合、罅割れ・回路の光る文様、爪
    # (r94, after sheet 23) black armour cracked with violet light, great black-and-violet dragon wings, a long armoured tail
    # with a blade at its end, a crown of black horns with violet gems, silver hair, armoured claws
    r = Rig('hakyoku')
    h = Humanoid(r, 'child', skin='#f1e6ee', accent='#9a5aff')
    vio = '#9a5aff'
    crack = dict(pattern='cracks', pattern_glow=True, glow_amount=0.7)
    h.body(top_mat=M('metal', '#1c1824', accent=vio, **crack), bottom_mat=M('metal', '#1c1824', accent=vio, **crack),
           legs_mat=M('metal', '#24202e', accent=vio, **crack), boots_mat=M('horn', '#1c1824', tip=vio), arms_mat=M('metal', '#24202e', accent=vio, **crack),
           hands_mat=M('horn', '#1c1824', tip=vio, glow=True), neck=None)
    h.shoulder_pads(M('metal', '#1c1824', accent=vio, **crack), size=3.0)
    h.coat_tails(M('membrane', '#2a2040', accent=vio), length=12)
    h.head_cube({'iris': '#9a6af0', 'iris2': '#e0d0ff', 'style': 'calm', 'glow_eyes': True})
    h.hair('#d8d4e4', style='very_long', length=16, tip='#a89cc8', bangs='messy')
    h.horns(M('horn', '#1c1824', tip=vio, glow=True), kind='dragon', length=9, spread=0.5, base=2.2)
    h.crown(M('horn', '#1c1824', tip=vio, glow=True), gems=M('gem', vio, glow=True), spikes=7, tall=3.2)
    # (r94, sheet 23) the tail as Kokuhaku's, of square armoured links: thick at the root, sweeping round behind her to a blade,
    # violet light in the joints and violet spines along its back
    from creatures_ia import chain_boxes
    tb = r.bone('tail0', h.hips, (0, h.hip_y - 1.0, 1.8), anim='tail', i=0, amp=0.1, speed=0.07)
    y0 = h.hip_y
    pts = [(0, y0 - 1.0, 1.6), (-0.4, y0 + 0.6, 4.6), (-1.8, y0 + 2.6, 7.6), (-3.8, y0 + 4.4, 9.6), (-6.2, y0 + 5.4, 10.2),
           (-8.6, y0 + 5.6, 9.0), (-10.4, y0 + 5.2, 6.8)]
    chain_boxes(tb, pts, 4.0, 1.2, M('metal', '#1c1824', accent=vio, pattern='cracks', pattern_glow=True, plain=True))
    for k in range(1, len(pts) - 1):
        m = (np.array(pts[k]) + np.array(pts[k + 1])) / 2
        w = 4.0 + (1.2 - 4.0) * k / (len(pts) - 1)
        chain_boxes(tb, [tuple(m + (0, -w * 0.45, 0)), tuple(m + (0, -w * 0.45 - 1.5, 0.6))], 1.0, 0.4, M('gem', vio, glow=True, plain=True))
    tip = np.array(pts[-1])
    chain_boxes(tb, [tuple(tip), tuple(tip + (-2.6, 0.4, -2.2))], 1.6, 0.3, M('metal', '#2a2236', accent=vio, plain=True))
    for sx in (-1, 1):
        wing(r, h.torso, sx, (sx * 1, h.top + 2, 1.5), 'membrane', M('membrane', '#2a1e44', accent=vio), span=22, height=20,
             mat2=M('horn', '#1c1824', tip=vio), rest=0.35)
    for side in ('r', 'l'):
        P.claws(h, side, M('horn', '#1c1824', tip=vio, glow=True), length=4)
    return r

@recipe
def shinra():
    # 万物天敵 シンラ — 人と獣の混ざった美しき鬼の少女、小さな角、尖った耳、牙、鉤爪、普段は街の片隅で花を育てる
    # (r94, after sheet 24) a white blouse with wide sleeves, a long black skirt with a dark red check at the hem, a red belt,
    # black boots, long black hair with a red flower, small pale horns, pointed ears, black claws
    r = Rig('shinra')
    h = Humanoid(r, 'woman', skin='#f8e4dc', accent='#a02a34')
    red = '#a02a34'
    h.body(top_mat=M('cloth', '#ece4da', accent=red, pattern='kimono'), bottom_mat=M('cloth', '#1e1a20'), legs_mat=M('cloth', '#1e1a20'),
           boots_mat=M('cloth', '#1a1418', accent='#6a5a50', trim=2), arms_mat=M('cloth', '#ece4da', accent='#3a3030', trim=2),
           hands_mat=M('horn', '#2a2024', tip=red))
    h.kimono_sleeves(M('cloth', '#ece4da', accent='#3a3030', trim=2), drop=4)
    h.skirt(M('cloth', '#1c2036', accent='#2a3050', trim=1), length=16, flare=0.6, tiers=1)   # (r94, the text) a plain dark navy long skirt
    h.belt(M('cloth', red), buckle=M('metal', '#b0a090'))
    h.head_cube({'iris': '#a02a5a', 'iris2': '#ff9ac0'})
    h.hair('#1e1a22', style='very_long', length=19, tip='#2a2228')
    h.horns(M('horn', '#e8dcd0', tip='#c8b8a8'), kind='oni', length=4, base=1.4)
    h.ears('elf', length=3)
    for i, (dx, dy) in enumerate(((0, 0), (1.1, 0.8), (-0.6, 1.2))):
        TK.sphere(h.head, (h.hs / 2 - 0.2 + dx * 0.3, h.head_top + 1.4 + dy, -1.0 + dx), 0.8, M('cloth', red), name='flower')
    for side in ('r', 'l'):
        P.claws(h, side, M('horn', '#2a2024', tip=red), length=3)
    return r

@recipe
def ain_sof_aur():
    # 全界支配 アインソフオウル — 透明な雰囲気の少年、衣冠束帯を思わせる神聖な装束、頭上に浮かぶ淡く輝く王冠
    # (r94, after sheet 25) a white over-robe with gold edges, open over a navy robe with gold lines, pale blue sashes, a gold
    # crown ring with blue crystals over the head, blue crystals and starry panels floating about him
    r = Rig('ain_sof_aur')
    h = Humanoid(r, 'youth', skin='#f8ece8', accent='#d8b054')
    navy, gold = '#2a1e44', '#d8b054'   # (r94, the text) white-silver and deep violet
    h.body(top_mat=M('cloth', navy, accent=gold, pattern='gold_lines'), bottom_mat=M('cloth', navy), legs_mat=M('cloth', '#e8e0f4'),
           boots_mat=M('cloth', navy, accent=gold, trim=2), arms_mat=M('cloth', '#f6f8fc', accent=gold, trim=2))
    h.skirt(M('cloth', navy, accent=gold, trim=1, pattern='gold_lines'), length=14, flare=0.0, tiers=1)
    h.robe(M('cloth', '#f6f8fc', accent=gold, trim=2, pattern='embroidery'), flare=4.0, split=True)
    h.kimono_sleeves(M('cloth', '#f6f8fc', accent='#8ab0e8', trim=2), drop=7)
    h.stole(M('cloth', '#a8c8f0', accent='#ffffff', trim=1))
    h.head_cube({'iris': '#3a2a7a', 'iris2': '#ffd76a', 'glow_eyes': True})
    h.hair('#f2ead0', style='very_long', length=16, tip='#d0dcf0', bangs='messy')   # (r94, the text) white-gold, blue-silver lit
    cross_crown(r, h, M('metal', gold), M('gem', '#8ac8ff', glow=True), radius=5.2, lift=1.8, n=10, tall=(2.4, 1.5))
    orbiters(r, h.torso, (0, h.top + 4, 0), [M('gem', '#8ac8ff', glow=True), M('cloth', '#2a3a8a', accent='#cfe0ff', pattern='stars', pattern_glow=True)],
             count=6, radius=11, speed=0.02, name='branches', shapes=[(1.4, 3.2, 1.4), (2.4, 3.2, 0)])
    return r

@recipe
def angra_mainyu():
    # 全害惡徳 アンラマンユ — 褐色の肌に禍々しい文様、漆黒の衣、深淵のように暗い瞳、静けさと品格
    # (r94, after sheet 26) layered black robes with gold borders and violet stones, wide sleeves, a circlet, black horns
    # curling back, black hair to the shoulders, violet eyes, a haze of violet about him
    r = Rig('angra_mainyu')
    h = Humanoid(r, 'man', skin='#f4ece8', accent='#a8acb8')   # (r94, the text) snow-white skin, dark silver
    gold, vio = '#9a9eac', '#8a5ad8'   # (r94, the text) dark silver embroidery
    h.body(top_mat=M('cloth', '#1a161e', accent=gold, pattern='kimono'), bottom_mat=M('cloth', '#1a161e', accent=gold, pattern='gold_lines'),
           legs_mat=M('cloth', '#141018'), boots_mat=M('cloth', '#0e0a12', accent=gold, trim=1), arms_mat=M('cloth', '#1a161e', accent=gold, trim=2),
           hands_mat=M('skin', '#8a6248'))
    h.robe(M('cloth', '#1a161e', accent=gold, trim=2, pattern='gold_lines'), flare=3.6, split=True)
    h.kimono_sleeves(M('cloth', '#1a161e', accent=gold, trim=2, pattern='marks'), drop=7)
    h.stole(M('cloth', '#2a2230', accent=gold, pattern='cross'))
    h.head_cube({'iris': '#c01a2a', 'iris2': '#ff8a8a', 'glow_eyes': True})
    h.hair('#120e12', style='very_long', length=18, tip='#4a1218', bangs='messy')
    h.halo(M('gem', '#2a1a24', glow=True), radius=5.4)   # (r94, the text) a cracked black halo
    h.horns(M('horn', '#1a1420', tip=vio), kind='ram', length=5, base=1.8)
    orbiters(r, h.torso, (0, h.top + 6, 0), M('gem', vio, glow=True), count=4, radius=9, size=1.6, speed=0.03, name='malice')
    return r

@recipe
def magna_mater():
    # 始源母胎 マグナ・マーテル — 羽、鱗、猫のような瞳、蔦のような指、草木の蔓の髪、慈愛の母
    # (r94, after sheet 27) a long cream gown overgrown with green vines and white flowers, wide cream sleeves, long green
    # hair, a crown of branches and gold, great cream wings hung with vines
    r = Rig('magna_mater')
    h = Humanoid(r, 'woman', skin='#f4e0d0', accent='#d8b054')
    cream, green, gold = '#f2ead6', '#5a8a3a', '#d8b054'
    h.body(top_mat=M('cloth', cream, accent=gold, pattern='kimono'), bottom_mat=M('cloth', cream), legs_mat=M('cloth', cream),
           boots_mat=M('cloth', cream, accent=gold, trim=1), arms_mat=M('cloth', cream, accent=green, trim=2, pattern='vine'), hands_mat=M('wood', '#5a7a40'))
    h.skirt(M('cloth', cream, accent=gold, trim=1, pattern='embroidery'), length=15, flare=0.0, tiers=1)
    h.robe(M('cloth', cream, accent=green, trim=2, pattern='vine'), flare=9.0, split=True)   # (r94, sheet 27) a gown spread wide to the ground
    h.kimono_sleeves(M('cloth', cream, accent=green, trim=2, pattern='vine'), drop=8)
    h.head_cube({'iris': '#4a9a5a', 'iris2': '#d0f0a0', 'style': 'calm', 'mouth': 'smile'})
    h.hair('#e4d2a0', style='very_long', length=21, tip='#f4e6bc', bangs='parted')   # (r94, the text) flaxen, gold-lit
    h.halo(M('gem', '#ffd870', glow=True), radius=5.6)
    h.wreath(M('leaf', green), blossoms=('#ffffff', '#fff4c0', '#ffffff'))
    cross_crown(r, h, M('metal', gold), None, radius=4.8, lift=0.6, n=6, tall=(1.8, 1.2))
    for sx in (-1, 1):
        wing(r, h.torso, sx, (sx * 1.5, h.top + 3, 2.5), 'feather', M('feather', '#f0e8d4', tip='#8ab05a'), span=18, height=17, rest=0.4)
    return r

@recipe
def ouroboros():
    # 無限円環 ウロボロス — 背に巨大な車輪を背負う穏やかな青年、時間・生命・宇宙の円環の象徴
    # (r94, after sheet 28) a cream robe with teal panels and gold borders, wide sleeves, black trousers, silver-white hair with a
    # gold ornament, the great gold wheel at his back with a white dragon coiled round it
    r = Rig('ouroboros')
    h = Humanoid(r, 'youth', skin='#f4e0d4', accent='#d8b054')
    cream, teal, gold = '#eef0f6', '#1e2a4a', '#c8a050'   # (r94, the text) white-silver and navy
    h.body(top_mat=M('cloth', teal, accent=gold, pattern='kimono'), bottom_mat=M('cloth', teal, accent=gold, pattern='gold_lines'),
           legs_mat=M('cloth', '#1e1e24'), boots_mat=M('cloth', '#1e1e24', accent=gold, trim=2), arms_mat=M('cloth', cream, accent=teal, trim=2))
    h.skirt(M('cloth', teal, accent=gold, trim=1, pattern='gold_lines'), length=11, flare=0.0, tiers=1)
    h.robe(M('cloth', cream, accent=teal, trim=2, pattern='embroidery'), length=13, flare=3.4, split=True)
    h.kimono_sleeves(M('cloth', cream, accent=teal, trim=2), drop=7)
    h.head_cube({'iris': '#4a2a8a', 'iris2': '#ffd76a'})
    h.hair('#eceef4', style='very_long', length=16, tip='#a8a0e0', bangs='messy')   # (r94, the text) silver-white, violet ends
    wheel = r.bone('wheel', h.torso, (0, h.top + 4, 5), anim='spin', ax=2, speed=0.02, cast=0.0)
    TK.wheel(wheel, (0, h.top + 4, 5), 10.0, M('metal', gold, accent='#6a4a20', pattern='filigree'), runes=M('energy', '#6ad8d0'),
             hub=M('gem', '#6ad8d0'))
    # the white dragon coiled round the wheel's rim, its head over the right shoulder
    pts = [(10.6 * math.sin(a), h.top + 4 - 10.6 * math.cos(a), 5.8) for a in [i * 0.3 for i in range(19)]]
    SC.sweep(wheel, pts, lambda t: 0.45 + 0.35 * t, None, M('scale', '#f0ece4', accent='#6ad8d0'), k=8, caps=('point', 'round'), name='dragon',
             info={'hem': False})
    hx, hy, hz = pts[-1]
    SC.crbox(wheel, (hx - 1.0, hy - 0.6, hz - 1.0), (3.2, 2.0, 2.4), M('scale', '#f0ece4'), radius=0.4, name='dragon_head')
    return r

@recipe
def miyohime():
    # 万律自在神 御世姫命 — ナイトドレスと巫女服が融けた霊布、禍々しい王冠、極彩色の幾何学光輪、星海を封じた結晶群、
    # 黒・銀・虹に移ろう髪、罅割れの神紋
    # (r94, after sheet 30) a white shrine-maiden robe under layered black kimono sleeves and train patterned with stars and
    # gold, a red sash with tassels, black hair streaked silver, a gold crown of crystals and rings, crystal stars about her
    r = Rig('miyohime')
    h = Humanoid(r, 'child', skin='#f8eef2', accent='#d8b054')
    gold, red = '#d8b054', '#b0202e'
    h.body(top_mat=M('cloth', '#f8f4fc', accent=red, pattern='kimono'), bottom_mat=M('cloth', '#f8f4fc'), legs_mat=M('cloth', '#f8f4fc'),
           boots_mat=M('cloth', '#1a1418', accent=red, trim=2), arms_mat=M('cloth', '#1a1626', accent=gold, trim=2),
           hands_mat=M('skin', '#f8eef2', accent='#ba84f0', pattern='cracks', pattern_glow=True))
    h.skirt(M('cloth', '#f8f4fc', accent=red, trim=1), length=13, flare=0.0, tiers=1)
    h.robe(M('cloth', '#1a1626', accent=gold, trim=2, pattern='stars', pattern_glow=True), flare=4.6, split=True)
    h.kimono_sleeves(M('cloth', '#1a1626', accent=gold, trim=2, pattern='stars', pattern_glow=True), drop=8)
    h.obi(M('cloth', red, accent=gold, pattern='band'), knot=M('cloth', red, accent=gold))
    h.head_cube({'iris': '#4a3a9a', 'iris2': '#ffd76a', 'style': 'calm', 'glow_eyes': True})
    h.hair('#f4ead4', style='very_long', length=20, tip='#f8d4e0', bangs='blunt')   # (r94, the text) white-gold, pink-lit
    cross_crown(r, h, M('metal', gold), M('gem', '#c8b0ff', glow=True), radius=5.4, lift=1.4, n=12, tall=(3.0, 1.8))
    cross_crown(r, h, M('metal', gold), None, radius=7.2, n=8, tall=(2.0, 1.4), vertical=True, name='geo_halo')
    orbiters(r, h.torso, (0, h.top + 4, 0), [M('gem', '#c8b0ff', glow=True), M('gem', '#a8e8ff', glow=True)], count=6, radius=10,
             size=1.6, speed=0.03, name='crystals', shapes=[(1.4, 2.8, 1.4)])
    return r

@recipe
def innocence():
    # 無垢なる全能 — 白銀とも月光ともつかない柔らかな髪、青・金・紫に変わる大きな瞳、六、七歳ほどの小さな子供、玩具箱
    # (r94, after sheet 31) a long lavender coat with a hood and gold-trimmed cuffs, a cream shirt, brown trousers and boots, a
    # satchel, silver hair with a violet tint, one eye blue and one gold, three little slime cubes (blue, gold, violet)
    r = Rig('innocence')
    h = Humanoid(r, 'child', skin='#fdeee8', accent='#d8b054')
    lav, gold = '#9a88c8', '#d8b054'
    h.body(top_mat=M('cloth', '#f2ead8', accent='#8a6a48', pattern='kimono'), bottom_mat=M('cloth', '#4a3428'), legs_mat=M('cloth', '#4a3428'),
           boots_mat=M('cloth', '#5a3a22', accent=gold, trim=2), arms_mat=M('cloth', lav, accent=gold, trim=2), boots_h=3)
    h.jacket(M('cloth', lav, accent=gold, pattern='cross'))
    h.coat_tails(M('cloth', lav, accent=gold, trim=2, pattern='cross'), length=9)
    h.belt(M('cloth', '#6a4a30'), buckle=M('metal', gold))
    h.head_cube({'iris': '#4a8aff', 'iris2': '#ffd76a', 'style': 'big', 'mouth': 'smile', 'blush': True, 'heterochromia': '#ffc040'})
    h.hair('#e4e0f0', style='long', length=11, tip='#c8b8e8', ahoge=True)
    SC.crbox(h.hips, (-3.4, h.pelvis_y + 1.0, -0.4), (1.2, 2.6, 2.8), M('cloth', '#6a4a30', accent=gold, trim=1), radius=0.3, name='satchel')
    orbiters(r, h.torso, (0, h.top + 2, 0), [M('slime', '#6ac8ff', alpha=200), M('slime', '#ffcc40', alpha=200), M('slime', '#c08aff', alpha=200)],
             count=3, radius=8, size=2.6, speed=0.035, name='toys')
    return r

@recipe
def brutality():
    # 凄惨たる暴虐 — 二メートルを超える巨体、黒褐色の肌、短く刈った髪、潰れた片目、全身の古傷、破砕拳刃
    r = Rig('brutality')
    h = Humanoid(r, 'large', skin='#6e4a36', accent='#e85130')
    # (r94, sheet 32) a sleeveless black leather vest crossed by straps over the bare scarred arms, a wide belt, a torn
    # dark red cloth hanging at the waist, dark trousers and heavy boots, black bracers
    h.body(top_mat=M('cloth', '#1e1a18', accent='#4a3a30', pattern='marks'), bottom_mat=M('cloth', '#2a201c', accent='#4a3a30', pattern='marks'),
           legs_mat=M('cloth', '#2a201c', pattern='marks', accent='#4a3a30'), boots_mat=M('cloth', '#1a1412', accent='#5a4a3a', trim=1), boots_h=4,
           arms_mat=M('skin', '#6e4a36'), hands_mat=M('cloth', '#1e1a18', accent='#4a3a30'), neck=None, sleeve_len=0)
    h.cuffs(M('cloth', '#1e1a18', accent='#6a5a4a', trim=1))
    h.belt(M('cloth', '#3a2a20'), buckle=M('metal', '#7a6a5a'))
    h.skirt(M('cloth', '#5a1a18', accent='#2a0c0c', trim=1, ragged=True), length=9, flare=0.6, tiers=1, name='rag')
    h.head_cube({'iris': '#c0503a', 'style': 'fierce', 'scar': True, 'mouth': 'grin', 'line': '#1a1010', 'blink': False})
    h.hair('#201b20', style='short', length=4, side_locks=False, bangs='slick', shine=False)
    for side in ('r', 'l'):
        b, (x, y, z) = P.hand(h, side, (0, 0, 0))
        SC.crbox(b, (x, y + 1.6, z - 1.3), (2.6, 1.4, 0.7), M('metal', '#5a5054', rivets=True), radius=0.3, name='knuckle')
        for k in range(3):
            SC.sweep(b, [(x - 0.8 + k * 0.8, y + 1.6, z - 1.6), (x - 0.8 + k * 0.8, y + 1.6, z - 2.6)], lambda t: 0.3 * (1 - 0.85 * t), None,
                     M('metal', '#9a9098'), k=6, caps=('round', 'point'), name='spike', info={'hem': False})
    return r

@recipe
def cursed_love():
    # 邪沌の呪詛 — 腰まで流れる艶やかな黒髪、深い葡萄酒色の瞳、白い肌、穏やかで優しい微笑み、二十歳前後
    # (r94, after sheet 33) a long gown of dark wine red and black, patterned and slit at the front, wide sleeves, black flowers
    # and red cords with gold crosses in the long black hair
    r = Rig('cursed_love')
    h = Humanoid(r, 'woman', skin='#faeceb', accent='#c8a050')
    wine, gold = '#5a1420', '#c8a050'
    h.body(top_mat=M('cloth', wine, accent=gold, pattern='kimono'), bottom_mat=M('cloth', '#1a0c10'), legs_mat=M('skin', '#faeceb'),
           boots_mat=M('cloth', '#120a0c', accent=wine, trim=1), arms_mat=M('cloth', wine, accent='#1a0c10', trim=2), hands_mat=M('skin', '#faeceb'))
    h.robe(M('cloth', wine, accent='#1a0c10', trim=2, pattern='asanoha'), flare=4.4, split=True)
    h.kimono_sleeves(M('cloth', wine, accent='#1a0c10', trim=2, pattern='asanoha'), drop=8)
    h.obi(M('cloth', '#1a0c10', accent=gold, pattern='band'))
    h.head_cube({'iris': '#a01830', 'iris2': '#e06a80', 'style': 'calm', 'mouth': 'smile'})
    h.hair('#1b1418', style='very_long', length=21, tip='#2a1a20', bangs='blunt')
    for i, (dx, dy, dz) in enumerate(((0, 0, -1), (0.3, 2.0, 0.5), (-0.2, 3.8, 1.8))):
        TK.sphere(h.head, (h.hs / 2 + 0.2 + dx, h.head_top + 1 + dy, dz), 0.9, M('cloth', '#2a0e14', accent='#a01830'), name='rose')
    for sx in (-1, 1):
        cord = r.bone('cord_' + ('r' if sx < 0 else 'l'), h.head, (sx * (h.hs / 2 + 0.4), h.head_top + 3, 0.5), anim='hair', amp=0.05, speed=0.07, phase=sx)
        cx = sx * (h.hs / 2 + 0.4)
        SC.sweep(cord, SC.bezier((cx, h.head_top + 3, 0.5), (cx + sx * 0.8, h.head_top + 8, 1.0), (cx + sx * 0.3, h.head_top + 13, 0.6), n=8),
                 0.25, None, M('cloth', '#a01830'), k=6, caps=('round', 'round'), name='cord', info={'hem': False})
        SC.crbox(cord, (cx + sx * 0.3, h.head_top + 13.8, 0.6), (0.9, 1.4, 0.3), M('metal', gold), radius=0.1, name='cross')
    return r

@recipe
def relentless_research():
    # 戒進の研究 — 短く整えた銀髪、褐色の肌、細い金縁眼鏡、清潔な白衣、四十代、穏やかな声、研究器具
    r = Rig('relentless_research')
    h = Humanoid(r, 'woman', skin='#8e6650', accent='#8bdbc7', chibi_body=False)   # (r94) grown-up on sheet 34
    coat = M('cloth', '#f2f5f6', accent='#8bdbc7', trim=2)
    h.body(top_mat=M('cloth', '#2a3a3e', accent='#8bdbc7', pattern='band'), bottom_mat=M('cloth', '#2a3a3e'), legs_mat=M('cloth', '#2a3a3e'),
           boots_mat=M('cloth', '#1a2426'), arms_mat=coat, hands_mat=M('cloth', '#d8f0ea'), neck='round')
    h.jacket(M('cloth', '#f2f5f6', accent='#8bdbc7'))
    h.coat_tails(coat, length=13)
    SC.crbox(h.torso, (-1.6, h.top + 1.8, h.front_at(h.top + 1.8, -1.6) - 0.35), (0.6, 0.9, 0.2), M('gem', '#8bdbc7'), radius=0.1, name='badge')
    h.head_cube({'iris': '#4a8a7a', 'style': 'calm', 'mouth': 'smile', 'glasses': '#d8b050'})
    h.hair('#dadee4', style='bob', length=6, bangs='swept')
    z, y = -h.hs / 2 - 0.42, h.head_top + h.hs * 0.75      # (r113, the text) thin gold-rimmed spectacles, worn
    for s in (-1, 1):
        for dx, dy, w, t in ((0, -1.05, 2.4, 0.2), (0, 1.05, 2.4, 0.2), (-1.1, 0, 0.2, 2.2), (1.1, 0, 0.2, 2.2)): SC.crbox(h.head, (s * 1.95 + dx, y + dy, z), (w, t, 0.2), M('metal', '#d8b050'), radius=0.02, name='rim')
    SC.crbox(h.head, (0, y - 0.3, z), (1.5, 0.2, 0.2), M('metal', '#d8b050'), radius=0.02, name='bridge')
    b, at = P.hand(h, 'r', (0.6, 0, 0))
    P.flask(b, at, M('gem', '#e0fff4', glow=False), M('energy', '#8bdbc7'))
    orbiters(r, h.torso, (0, h.top + 7, 0), [M('gem', '#8bdbc7'), M('gem', '#e07a7a'), M('gem', '#c8e070')], count=3, radius=9,
             speed=0.03, name='samples', shapes=[(1, 3, 1)])
    return r

@recipe
def fallen_savior():
    # 救堕せし勇者 — 首元までのくすんだ金髪、旅路で焼けた肌、かつて空のようだった蒼い瞳、修復を重ねた白銀の軽鎧、
    # 刃毀れ一つない古びた聖剣（右手に携える）
    r = Rig('fallen_savior')
    h = Humanoid(r, 'man', skin='#c09070', accent='#d9d589', chibi_body=False)   # (r94) drawn grown-up on sheet 36
    h.body(top_mat=M('metal', '#bdc7d0', accent='#8a9098', pattern='marks', rivets=True), bottom_mat=M('cloth', '#4a4a50', accent='#d9d589', trim=2),
           legs_mat=M('cloth', '#3a3a40'), boots_mat=M('metal', '#9aa4ae'), arms_mat=M('cloth', '#5a5a62'), hands_mat=M('metal', '#aab4be'), neck=None)
    h.shoulder_pads(M('metal', '#c4ced6', accent='#8a9098', pattern='marks'))
    h.skirt(M('cloth', '#5a5a62', accent='#d9d589', trim=2), length=8, flare=1.2, tiers=1)
    h.cape(M('cloth', '#33384a', accent='#c8a860', pattern='cross', trim=2), length=19)     # (r94, sheet 36) the dark travel cloak
    h.head_cube({'iris': '#5a7a9a', 'style': 'sad'})
    h.hair('#a89b68', style='bob', length=8, tip='#8a7e58', side_locks=False, bangs='messy')
    b, at = P.hand(h, 'r', P.POINT_FORWARD)
    P.sword(b, at, M('metal', '#f4f6ff', edge_glow='#fff6b0'), M('metal', '#d9d589'), M('cloth', '#3a3a6a'), length=15, width=2,
            guard_w=5, pommel=M('gem', '#9fd8ff'))
    sheath = r.bone('sheath', h.hips, (-3.4, h.pelvis_y, -0.6), rot=(0.9, -0.1, 0.25))
    SC.sweep(sheath, [(-3.4, h.pelvis_y - 0.6, -0.6), (-3.4, h.pelvis_y + 11, -0.6)], [0.55, 0.45], 0.32,
             M('cloth', '#4a3a2a', accent='#d9d589', trim=2), k=8, caps=('flat', 'round'), name='sheath', info={'hem': True})
    return r

@recipe
def sweet_pact():
    # 甘契の未怪 — 姿の一致しない旅商人、薄布で顔を隠す、安心する声と懐かしい匂い、甘い蜜の契約（甘蜜の契約書）
    # (r94, after sheet 37) a wide conical hat hung with paper charms and branches bearing gold lanterns, a dark brown robe over
    # cream layers with gold script, a pack of scrolls on the back, long white hair, amber eyes
    r = Rig('sweet_pact')
    h = Humanoid(r, 'child', skin='#f4e2d8', accent='#d8b175')
    brown, cream, gold = '#3a2a22', '#efe4cc', '#d8b175'
    h.body(top_mat=M('cloth', cream, accent=brown, pattern='kimono'), bottom_mat=M('cloth', brown), legs_mat=M('cloth', '#2a1e18'),
           boots_mat=M('cloth', '#3a2a20', accent=gold, trim=2), arms_mat=M('cloth', brown, accent=cream, trim=2), hands_mat=M('skin', '#f4e2d8'), neck=None)
    h.skirt(M('cloth', cream, accent=gold, trim=1, pattern='runes'), length=12, flare=0.0, tiers=1)
    h.robe(M('cloth', brown, accent=gold, trim=2, pattern='runes'), flare=3.8, split=True)
    h.kimono_sleeves(M('cloth', brown, accent=cream, trim=2), drop=7)
    h.head_cube({'iris': '#d8a040', 'iris2': '#ffe0a0', 'style': 'calm'})
    h.hair('#e8e4dc', style='very_long', length=17, tip='#d0c8b8')
    # the wide conical hat, charms hanging from its brim, two branches with lanterns
    hat = r.bone('hat', h.head, (0, h.head_top, 0), anim='sway', ax=2, amp=0.02, speed=0.05)
    hm = M('wood', '#4a3626', accent=gold)
    SC.sweep(hat, [(0, h.head_top + 0.8, 0), (0, h.head_top - 1.2, 0), (0, h.head_top - 3.4, 0)], [7.0, 3.4, 0.2], None, hm, k=24,
             caps=('flat', 'point'), name='hat', info={'hem': False})
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        x, z = 6.4 * math.sin(a), -6.4 * math.cos(a)
        SC.crbox(hat, (x, h.head_top + 2.4, z), (0.9, 2.8, 0.15), M('cloth', '#f4ead0', accent=brown, pattern='runes'), radius=0.05, name='charm')
    for sx in (-1, 1):
        br = r.bone('branch_' + ('r' if sx < 0 else 'l'), hat, (sx * 2.0, h.head_top - 1.5, 0))
        SC.sweep(br, SC.bezier((sx * 2.0, h.head_top - 1.5, 0), (sx * 5.0, h.head_top - 3.5, 0.5), (sx * 8.0, h.head_top - 3.0, 1.0), n=8),
                 lambda t: 0.4 * (1 - 0.6 * t), None, M('wood', '#8a6a3a'), k=6, caps=('round', 'round'), name='branch', info={'hem': False})
        for k in range(2):
            lx = sx * (5.5 + k * 2.2)
            SC.crbox(br, (lx, h.head_top - 1.0 + k * 0.3, 0.6), (1.1, 1.5, 1.1), M('energy', '#ffc860', glow=True), radius=0.2, name='lantern')
    pack = r.bone('merchant_pack', h.torso, (0, h.top + 3, 2.5))
    pack.box((-3.5, h.top + 1, 2.5), (7, 8, 3), M('cloth', '#6a5038', accent=gold, pattern='band'), name='pack')
    for k in range(2):
        SC.sweep(pack, [(-4.0, h.top + 0.6 + k * 1.6, 4.0 + k * 0.3), (4.0, h.top + 0.6 + k * 1.6, 4.0 + k * 0.3)], 0.8, None, M('cloth', '#f4ead0', accent=brown),
                 k=8, caps=('flat', 'flat'), name='scroll', info={'hem': False})
    return r

@recipe
def yggdrasil_avatar():
    # 玖天神樹 イグドラシル（顕現） — 淡い金緑色の髪のハイエルフの少女、若葉の瞳、長く尖った耳、枝葉と花を編み込んだ衣
    r = Rig('yggdrasil_avatar')
    h = Humanoid(r, 'child', skin='#faece4', accent='#cbdd83')
    h.body(top_mat=M('cloth', '#e8f4d0', accent='#6aa04a', pattern='vine'), bottom_mat=M('cloth', '#e8f4d0', accent='#6aa04a', pattern='vine'),
           legs_mat=M('skin', '#faece4'), boots_mat=M('wood', '#7a5a3a'), arms_mat=M('cloth', '#e8f4d0'), boots_h=2)
    h.skirt(M('leaf', '#6aa04a'), length=7, flare=1.6, tiers=1)
    h.head_cube({'iris': '#5ab040', 'iris2': '#d8ff9a', 'style': 'big', 'mouth': 'smile', 'blush': True})
    h.hair('#cadb8a', style='very_long', length=16, tip='#f0f0a0')
    h.ears('elf', length=4)
    h.wreath(M('leaf', '#5a9a3a'), blossoms=['#ffd0e8', '#fff6b0', '#ffd0e8'])
    return r
