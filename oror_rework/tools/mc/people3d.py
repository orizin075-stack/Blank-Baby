"""people3d.py: the people of the realm who are not gods (r113, the user's 21 with their own texts, and others: "別にただ戦うだけの人じゃ
なくていいんよ"): their models, by the gods' own means (figure_bb, sculpt). build_people.py makes the files."""
import math

import props3d as P
import sculpt as SC
import trinkets as TK
from figure import Humanoid, orbiters, tail, wing
from paint import M
from rig import Rig

R = {}


def recipe(f):
    def dressed():
        r = f()
        if f.__name__ in FINERY: finery(r.h, **FINERY[f.__name__])
        if f.__name__ in TRINKETS: trinkets(r.h, FINERY.get(f.__name__, {}).get('trim', '#d8b050'), **TRINKETS[f.__name__])
        return r
    R[f.__name__] = dressed
    return f


def C(c, **k): return M('cloth', c, **k)
def Me(c, **k): return M('metal', c, **k)


def folk(id_, build, skin, top, bottom, legs, boots, arms=None, accent='#caa050', hands=None, collar=None, boots_h=4):
    r = Rig(id_); r.palette = True; r.soft = True; r.mortal = True
    h = Humanoid(r, build, skin=skin, accent=accent)
    h.body(top_mat=top, bottom_mat=bottom, legs_mat=legs, boots_mat=boots, arms_mat=arms or top, hands_mat=hands, collar_mat=collar, boots_h=max(5, boots_h) if boots_h != 2 else 2)
    return r, h


def apron(r, h, mat, length=9.0, bib=True):
    """An apron: a bib on the chest, a cloth before the thighs."""
    y0 = h.top + 2.2 if bib else h.waist_y
    b = r.bone('apron', h.hips, (0, h.waist_y, -2), anim='hair', amp=0.03, speed=0.05)
    if bib:
        z = h.front_at(h.top + 3)[2] if isinstance(h.front_at(h.top + 3), (tuple, list)) else -2.4
        SC.crbox(h.torso, (0, (y0 + h.waist_y) / 2, z - 0.35), (4.6, h.waist_y - y0, 0.45), mat, radius=0.05, name='bib')
    # hung outside the skirt's fall and following its slope
    import bb
    y0, z0 = h.waist_y + 0.2, -3.0
    bb.cube(b, (-3.1, y0, z0 - 0.4), (6.2, length, 0.4), dict(mat, trim=mat.get('trim') or 1), rot=(-0.2, 0, 0), pivot=(0, y0, z0), name='apron', info={'hem': True})
    for sx in (-1, 1):
        bb.cube(b, (sx * 1.5 - 1.1, y0 + length * 0.36, z0 - 0.62), (2.2, 2.2, 0.3), dict(mat, trim=0, stiff=True), rot=(-0.2, 0, 0), pivot=(0, y0, z0), name='pocket')
    bb.cube(b, (-3.4, y0 - 0.5, z0 - 0.3), (6.8, 1.0, 0.5), dict(mat, trim=0, stiff=True), name='apron_band')


def hat(r, h, brim, crown, mat, band=None, tall=4.0, tip=0.0, name='hat'):
    """A round hat; tip leans its point (a witch's)."""
    b = r.bone(name, h.head, (0, h.head_top, 0))
    y = h.head_top - 0.2
    SC.crbox(b, (0, y, 0), (h.hs + brim * 2, 0.7, h.hs + brim * 2), mat, radius=0.3, name='brim')
    if tip:
        n = 5
        for i in range(n):
            w = (h.hs + 0.6) * (1 - i / n) + 0.6
            SC.crbox(b, (tip * (i / n) ** 2 * 2.4, y - 1.2 - i * tall / n, 0.6 * i / n), (w, tall / n + 0.6, w), mat, radius=0.2, name='cone')
    else:
        SC.crbox(b, (0, y - crown / 2, 0), (h.hs + 0.8, crown, h.hs + 0.8), mat, radius=0.3, name='crown')
    if band:
        SC.crbox(b, (0, y - 0.9, 0), (h.hs + 1.1, 1.0, h.hs + 1.1), band, radius=0.1, name='band')
    return b, y


def held(h, r, side, fn):
    b, at = P.hand(h, side, P.POINT_FORWARD)
    fn(b, at)
    return b


def pole(b, at, length, mat, head=None):
    x, y, z = at
    SC.sweep(b, [(x, y, z + length * 0.4), (x, y, z - length * 0.6)], 0.35, 0.35, mat, k=6, caps=('flat', 'flat'), name='pole', info={'hem': False})
    if head:
        head(b, (x, y, z - length * 0.6))


def box(b, c, s, mat, name='thing'):
    SC.crbox(b, c, s, mat, radius=0.08, name=name)


def finery(h, trim='#d8b050', cuff=None, collar=None, neck='#f4f0e8', mantle=None, pauldron=None, pouch=None, tabard=None, emblem=None, brooch=None,
           sash=None, bracer=None, cord=None, strap=None):
    """(r113) What makes a figure of the good packs rich: parts laid over the clothes, each a thing of its own with its trim."""
    import bb
    T = h.T; aw, ad = T['arm']; cw, ch, cd = T['chest']; zf = -cd / 2 - T['bust']
    gold = Me(trim, stiff=True)
    if cuff:
        for fore in (h.fore_r, h.fore_l):
            x = fore.pivot[0]; y = h.wrist_y - 2.4
            bb.cube(fore, (x - aw / 2 - 0.38, y, -ad / 2 - 0.38), (aw + 0.76, 2.2, ad + 0.76), C(cuff, stiff=True), name='cuff')
            bb.cube(fore, (x - aw / 2 - 0.46, y - 0.2, -ad / 2 - 0.46), (aw + 0.92, 0.5, ad + 0.92), gold, name='cuff_rim')
            for i in range(2): bb.cube(fore, (x + (0.55 + aw / 2) * (1 if x > 0 else -1) - 0.15, y + 0.7 + i * 0.8, -0.3), (0.3, 0.5, 0.6), gold, name='cuff_stud')
    if bracer:
        for fore in (h.fore_r, h.fore_l):
            x = fore.pivot[0]; y = h.elbow_y + 1.0
            bb.cube(fore, (x - aw / 2 - 0.35, y, -ad / 2 - 0.35), (aw + 0.7, 3.4, ad + 0.7), C(bracer, stiff=True), name='bracer')
            for dy in (0.3, 2.5): bb.cube(fore, (x - aw / 2 - 0.45, y + dy, -ad / 2 - 0.45), (aw + 0.9, 0.45, ad + 0.9), gold, name='bracer_band')
    if collar == 'stand':
        for s in (-1, 1):
            bb.cube(h.torso, (s * 2.1 - 1.0, h.top - 1.5, -cd / 2 + 0.1), (2.0, 1.9, 0.5), C(neck, accent=trim, trim=0, stiff=True), rot=(0.25, s * -0.35, s * 0.18), pivot=(s * 2.1, h.top, -cd / 2), name='collar_wing')
        bb.cube(h.torso, (-2.9, h.top - 1.9, cd / 2 - 0.4), (5.8, 2.2, 0.6), C(neck, accent=trim, stiff=True), rot=(-0.18, 0, 0), pivot=(0, h.top, cd / 2), name='collar_back')
    elif collar == 'cravat':
        bb.cube(h.torso, (-1.3, h.top - 0.4, zf - 0.7), (2.6, 1.3, 0.8), C(neck), name='cravat')
        bb.cube(h.torso, (-0.95, h.top + 0.8, zf - 0.6), (1.9, 2.6, 0.5), C(neck), rot=(-0.12, 0, 0), pivot=(0, h.top + 0.8, zf), name='cravat_fall', info={'hem': True})
    elif collar == 'scarf':
        bb.cube(h.torso, (-3.2, h.top - 1.3, -cd / 2 - 0.9), (6.4, 1.9, cd + 1.8), C(neck, accent=trim), name='scarf', info={'folds': True})
        b = h.rig.bone('scarf_end', h.torso, (1.8, h.top + 0.3, zf - 0.6), anim='hair', amp=0.06, speed=0.08)
        bb.cube(b, (0.9, h.top + 0.2, zf - 0.95), (2.0, 6.2, 0.5), C(neck, accent=trim, trim=2), rot=(-0.05, 0, -0.08), pivot=(1.8, h.top, zf), name='scarf_end', info={'hem': True})
    elif collar == 'sailor':
        bb.cube(h.torso, (-cw / 2 - 0.3, h.top - 0.35, -cd / 2 - 0.35), (cw + 0.6, 0.8, cd + 0.7), C(neck, stiff=True), name='sailor')
        bb.cube(h.torso, (-cw / 2 + 0.2, h.top, cd / 2 + 0.05), (cw - 0.4, 4.0, 0.5), C(neck, accent=trim, trim=1), name='sailor_back', info={'hem': True})
        for s in (-1, 1): bb.cube(h.torso, (s * 1.7 - 0.8, h.top - 0.1, zf - 0.45), (1.6, 3.2, 0.4), C(neck, accent=trim, trim=1, stiff=True), rot=(0, 0, s * 0.42), pivot=(s * 1.9, h.top, zf), name='sailor_front', info={'hem': True})
        bb.cube(h.torso, (-0.6, h.top + 2.5, zf - 0.75), (1.2, 1.1, 0.6), C(trim, stiff=True), name='knot')
        for s in (-1, 1): bb.cube(h.torso, (s * 0.7 - 0.55, h.top + 3.2, zf - 0.65), (1.1, 2.4, 0.4), C(trim), rot=(0, 0, s * -0.3), pivot=(0, h.top + 3.2, zf), name='ribbon', info={'hem': True})
    elif collar == 'ruff':
        for i in range(8):
            a = i * math.tau / 8
            bb.cube(h.torso, (math.sin(a) * 2.7 - 1.1, h.top - 0.7, -math.cos(a) * 2.2 - 0.6), (2.2, 0.8, 1.2), C(neck), rot=(0, a, 0), pivot=(math.sin(a) * 2.7, h.top, -math.cos(a) * 2.2), name='ruff')
    if mantle:
        bb.cube(h.torso, (-cw / 2 - 1.0, h.top - 0.35, -cd / 2 - 0.75), (cw + 2.0, 2.0, cd + 1.5), C(mantle, stiff=True), name='mantle', faces={'bottom': None})
        bb.cube(h.torso, (-cw / 2 - 1.1, h.top + 1.3, -cd / 2 - 0.85), (cw + 2.2, 0.5, cd + 1.7), gold, name='mantle_rim', faces={'bottom': None, 'top': None})
        for arm in (h.arm_r, h.arm_l):
            x = arm.pivot[0]; s = 1 if x > 0 else -1
            bb.cube(arm, (x - aw / 2 - 0.45, h.top - 0.55, -ad / 2 - 0.6), (aw + 0.9, 2.9, ad + 1.2), C(mantle, accent=trim, trim=1), rot=(0, 0, s * -0.1), pivot=(x, h.top, 0), name='mantle_arm', info={'hem': True})
    if pauldron:
        for arm in ((h.arm_r,) if pauldron.get('one') else (h.arm_r, h.arm_l)):
            x = arm.pivot[0]; s = 1 if x > 0 else -1
            for i in range(3):
                bb.cube(arm, (x - aw / 2 - 0.9 + i * 0.12, h.top - 0.9 + i * 1.15, -ad / 2 - 0.9 + i * 0.12), (aw + 1.8 - i * 0.24, 1.35, ad + 1.8 - i * 0.24), Me(pauldron['c'], stiff=True), rot=(0, 0, s * (-0.22 + i * 0.07)), pivot=(x, h.top, 0), name='plate')
                bb.cube(arm, (x - aw / 2 - 1.0 + i * 0.12, h.top + 0.2 + i * 1.15, -ad / 2 - 1.0 + i * 0.12), (aw + 2.0 - i * 0.24, 0.35, ad + 2.0 - i * 0.24), gold, rot=(0, 0, s * (-0.22 + i * 0.07)), pivot=(x, h.top, 0), name='plate_rim')
            TK.sphere(arm, (x, h.top - 0.2, -ad / 2 - 1.0), 0.55, M('gem', pauldron.get('gem', '#e05050')), 'plate_gem')
    y = h.pelvis_top; a, bz = h.ring_at(y + 0.5, 0.4)
    if tabard:
        ta = -0.12
        if h.skirt_r: ta = -(math.atan2(h.skirt_r[2] - bz, 24 - y - 1 if h.robe_len else 9.0) + 0.1); bz += 0.35
        b = h.rig.bone('tabard', h.hips, (0, y, -bz), anim='hair', amp=0.035, speed=0.06); L = tabard[1]
        bb.cube(b, (-2.1, y + 0.4, -bz - 0.75), (4.2, L, 0.4), dict(h.rig.wear or {}, glyph_all=True, **C(tabard[0], accent=trim, trim=2)), rot=(ta, 0, 0), pivot=(0, y, -bz), name='tabard', info={'hem': True})
        if emblem:
            ye, ze = y + L * 0.5 * math.cos(ta), -bz - 0.75 + L * 0.5 * math.sin(ta)
            bb.cube(b, (-0.8, ye - 0.8, ze - 0.25), (1.6, 1.6, 0.25), Me(trim, stiff=True), rot=(ta, 0, 0.785), pivot=(0, ye, ze), name='emblem')
            bb.cube(b, (-0.4, ye - 0.4, ze - 0.45), (0.8, 0.8, 0.3), M('gem', emblem), rot=(ta, 0, 0.785), pivot=(0, ye, ze), name='emblem_gem')
    if sash:
        bb.cube(h.hips, (-a - 0.1, y - 0.4, -bz - 0.1), (2 * a + 0.2, 1.7, 2 * bz + 0.2), C(sash), name='sash', info={'hem': False})
        b = h.rig.bone('sash_end', h.hips, (a - 0.6, y + 0.8, -bz), anim='hair', amp=0.06, speed=0.07)
        for i in range(2): bb.cube(b, (a - 1.8 + i * 1.0, y + 0.9, -bz - 0.55 - i * 0.2), (1.3, 6.5 - i * 1.6, 0.35), C(sash, accent=trim, trim=2), rot=(-0.06, 0, -0.1 + i * 0.14), pivot=(a - 0.6, y + 0.9, -bz), name='sash_end', info={'hem': True})
        bb.cube(h.hips, (a - 1.7, y - 0.2, -bz - 0.6), (1.5, 1.4, 0.7), C(sash, stiff=True), name='sash_knot')
    if pouch:
        for s, w in ((-1, 2.4), (1, 1.8)) if not sash else ((-1, 2.4),):
            x = s * (a - 0.5)
            bb.cube(h.hips, (x - w / 2, y + 0.8, -bz - 1.1), (w, 2.6, 1.3), C(pouch, stiff=True), name='pouch')
            bb.cube(h.hips, (x - w / 2 - 0.12, y + 0.65, -bz - 1.25), (w + 0.24, 1.2, 1.5), C('#%02x%02x%02x' % __import__('colors').shade(pouch, 0.72), stiff=True), name='pouch_flap')
            bb.cube(h.hips, (x - 0.3, y + 1.5, -bz - 1.4), (0.6, 0.6, 0.25), gold, name='pouch_clasp')
    if strap:                                                  # a bandolier over the shoulder
        for z, sg in ((zf - 0.42, 1), (cd / 2 + 0.05, -1)):
            bb.cube(h.torso, (-0.7, h.top - 0.6, z), (1.3, h.waist_y1 - h.top + 2.2, 0.4), C(strap, stiff=True), rot=(0, 0, -0.62), pivot=(0, (h.top + h.waist_y1) / 2, z), name='strap')
        bb.cube(h.torso, (-0.75, h.top + 3.4, zf - 0.65), (1.5, 1.5, 0.35), gold, rot=(0, 0, -0.62), pivot=(0, h.top + 4.1, zf), name='strap_buckle')
    if brooch:
        bb.cube(h.torso, (-0.85, h.top + 0.35, zf - 1.05), (1.7, 1.7, 0.4), gold, rot=(0, 0, 0.785), pivot=(0, h.top + 1.2, zf), name='brooch')
        bb.cube(h.torso, (-0.45, h.top + 0.75, zf - 1.3), (0.9, 0.9, 0.35), M('gem', brooch), rot=(0, 0, 0.785), pivot=(0, h.top + 1.2, zf), name='brooch_gem')
    if cord:
        for i in range(2): bb.cube(h.torso, (-cw / 2 + 0.3, h.top + 1.9 + i * 0.9, zf - 0.5 - i * 0.08), (cw * 0.55, 0.32, 0.3), C(cord, plain=True, stiff=True), rot=(0, 0, 0.2 - i * 0.08), pivot=(-cw / 2, h.top + 1.9, zf), name='cord')


def trinkets(h, trim, chain=None, belt2=None, ear=None, pin=None, ribbon=None, sides=None, half=None, band=None, choker=None, bow=None, goggles=None, garter=None, brim=None, epaulet=None):
    """(r113) What hangs, pins and buckles: read off the user's sheets (Berit's vials and chains, Riha's charms, Kokuhaku's tassels,
    Merlinus' brooch and the lamps on her brim, Savior's banners)."""
    import bb
    r = h.rig; T = h.T; aw, ad = T['arm']; cw, ch, cd = T['chest']; g = Me(trim, stiff=True); y = h.pelvis_top; a, bz = h.ring_at(y + 0.5, 0.5); H = h.hs / 2; top = h.head_top
    cube = lambda b, c, s, m, rot=(0, 0, 0), name='x', **k: bb.cube(b, (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2), s, m, rot=rot, name=name, **k)
    gem = lambda c: M('gem', c)

    def charm(b, c, kind, col, k=1.0):
        x, yy, z = c
        if kind == 'cross': cube(b, (x, yy + 1.0 * k, z), (0.5 * k, 2.0 * k, 0.4), g, name='charm'); cube(b, (x, yy + 0.7 * k, z), (1.4 * k, 0.5 * k, 0.42), g, name='charm')
        elif kind == 'vial': cube(b, (x, yy + 0.2, z), (0.7, 0.5, 0.7), g, name='cork'); cube(b, (x, yy + 1.4, z), (1.1, 1.9, 1.1), M('gem', col), name='vial')
        elif kind == 'key': cube(b, (x, yy + 0.4, z), (1.0, 0.9, 0.35), g, name='key'); cube(b, (x, yy + 1.7, z), (0.4, 1.9, 0.35), g, name='key'); cube(b, (x + 0.45, yy + 2.3, z), (0.6, 0.4, 0.35), g, name='key')
        elif kind == 'coin': cube(b, (x, yy + 0.7, z), (1.3, 1.3, 0.3), g, rot=(0, 0, 0.785), name='coin'); cube(b, (x, yy + 0.7, z - 0.1), (0.5, 0.5, 0.35), C(col, plain=True, stiff=True), name='coin')
        elif kind == 'lamp': cube(b, (x, yy + 0.2, z), (1.3, 0.4, 1.3), g, name='lamp'); cube(b, (x, yy + 1.1, z), (1.0, 1.4, 1.0), M('gem', col, glow=True), name='lamp'); cube(b, (x, yy + 1.9, z), (1.3, 0.35, 1.3), g, name='lamp')
        elif kind == 'bell': cube(b, (x, yy + 0.7, z), (1.2, 1.2, 1.2), g, name='bell'); cube(b, (x, yy + 1.4, z), (0.5, 0.4, 0.5), C('#2a2018', stiff=True), name='bell')
        elif kind == 'tassel': cube(b, (x, yy + 0.4, z), (0.8, 0.8, 0.8), g, name='bead'); cube(b, (x, yy + 1.8, z), (0.7, 2.2, 0.7), C(col, plain=True), name='tassel')
        elif kind == 'star': [cube(b, (x, yy + 0.8, z), (1.1, 1.1, 0.35), g, rot=(0, 0, q), name='star') for q in (0, 0.785)]; cube(b, (x, yy + 0.8, z - 0.2), (0.5, 0.5, 0.3), gem(col), rot=(0, 0, 0.785), name='star')
        elif kind == 'feather': cube(b, (x, yy + 1.4, z), (0.9, 2.6, 0.25), C(col, plain=True), rot=(0, 0, 0.12), name='feather')
        else: cube(b, (x, yy + 0.9, z), (1.0, 1.7, 1.0), gem(col), rot=(0, 0.785, 0), name='gem')

    def hang(name, parent, at, n, kind, col, step=0.8, k=1.0):
        b = r.bone(name, parent, at, anim='hair', amp=0.07, speed=0.08, phase=len(name))
        for i in range(n): cube(b, (at[0], at[1] + 0.35 + i * step, at[2]), (0.42 if i % 2 else 0.3, 0.7, 0.3 if i % 2 else 0.42), g, name='link')
        charm(b, (at[0], at[1] + n * step + 0.1, at[2]), kind, col, k)
    for i, (kind, col, n) in enumerate(chain or ()):
        x = (a - 0.6 - i * 1.35) * (1 if i % 2 else -1); hang('chain%d' % i, h.hips, (x, y + 1.1, -bz - 0.55 - 0.15 * i), n, kind, col)
    if belt2:                                                  # a second belt slung across the hips
        for z, s in ((-bz - 0.12, 1), (bz + 0.12, -1)): cube(h.hips, (0, y + 1.5, z), (2 * a + 0.5, 1.0, 0.35), C(belt2, stiff=True), rot=(0, 0, 0.16 * s), name='belt2')
        for s in (-1, 1): cube(h.hips, (s * (a + 0.12), y + 1.5 + s * 0.8, 0), (0.35, 1.0, 2 * bz + 0.3), C(belt2, stiff=True), name='belt2')
        cube(h.hips, (-0.9, y + 1.35, -bz - 0.38), (1.5, 1.4, 0.35), g, rot=(0, 0, 0.16), name='buckle2')
        for x in (0.9, 2.1): cube(h.hips, (x, y + 1.6 + x * 0.1, -bz - 0.36), (0.35, 0.35, 0.3), g, name='stud')
    for s in (-1, 1):
        if ear: hang('earring_%s' % ('r' if s < 0 else 'l'), h.head, (s * (H + 0.95), top + 5.4, -1.2), 1, ear[0], ear[1], 0.7, 0.7)
        if band:                                               # a band on the upper arm, its cord hanging
            arm = h.arm_r if s < 0 else h.arm_l; x = arm.pivot[0]; cube(arm, (x, h.top + 4.2, 0), (aw + 0.7, 1.0, ad + 0.7), C(band, stiff=True), name='armband'); cube(arm, (x, h.top + 4.2, 0), (aw + 0.8, 0.35, ad + 0.8), g, name='armband_rim')
            hang('armcord_%s' % ('r' if s < 0 else 'l'), arm, (x + s * (aw / 2 + 0.5), h.top + 4.6, 0), 2, 'tassel', band, 0.7)
        if sides:                                              # long framed cloths from the belt at each side
            b = r.bone('side_%s' % ('r' if s < 0 else 'l'), h.hips, (s * (a - 0.2), y + 0.6, 0), anim='hair', amp=0.05, speed=0.06, phase=s); ang = -s * (0.18 if h.skirt_r is None else math.atan2(max(0.3, h.skirt_r[1] - a + 0.3), 10))
            bb.cube(b, (s * (a + 0.35) - 0.2, y + 0.6, -1.7), (0.4, sides[1], 3.4), dict(C(sides[0], accent=trim, trim=2)), rot=(0, 0, ang), pivot=(s * (a + 0.2), y + 0.6, 0), name='side', info={'hem': True})
            bb.cube(b, (s * (a + 0.35) - 0.3, y + 0.4, -2.0), (0.6, 0.9, 4.0), g, rot=(0, 0, ang), pivot=(s * (a + 0.2), y + 0.6, 0), name='side_bar')
        if epaulet:
            arm = h.arm_r if s < 0 else h.arm_l; x = arm.pivot[0]; cube(arm, (x + s * 0.3, h.top - 0.5, 0), (aw + 1.2, 0.9, ad + 1.2), g, name='epaulet'); cube(arm, (x + s * 0.3, h.top - 1.1, 0), (1.4, 0.7, 1.4), gem(epaulet), name='epaulet_gem')
            for i in range(4): cube(arm, (x + s * (aw / 2 + 0.75), h.top + 0.8, -ad / 2 + 0.2 + i * (ad - 0.4) / 3), (0.4, 1.9, 0.5), g, name='fringe')
        if garter:
            leg = h.leg_r if s < 0 else h.leg_l; tw, td = T['thigh']
            if s > 0: cube(leg, (leg.pivot[0], h.knee_y - 0.9, 0), (tw + 0.5, 0.9, td + 0.5), C(garter, stiff=True), name='garter'); cube(leg, (leg.pivot[0], h.knee_y - 0.9, -td / 2 - 0.35), (0.9, 1.0, 0.3), g, name='garter_buckle')
    if pin:                                                    # at the temple: a flower, its gold pins and a falling charm
        c = (H + 0.75, top + 1.6, -2.2)
        for i in range(5): t = i * math.tau / 5; cube(h.head, (c[0], c[1] + math.sin(t) * 0.95, c[2] + math.cos(t) * 0.95), (0.5, 1.05, 1.05), C(pin[0], plain=True), rot=(t, 0, 0), name='petal')
        cube(h.head, (c[0] + 0.2, c[1], c[2]), (0.6, 0.8, 0.8), gem(pin[1]), name='heart'); cube(h.head, (c[0] + 0.05, c[1] - 0.9, c[2] + 1.7), (0.3, 0.3, 3.4), g, rot=(0.45, 0, 0), name='hairpin')
        hang('pin_charm', h.head, (c[0] + 0.3, c[1] + 0.8, c[2] + 0.6), 2, 'tassel', pin[0], 0.7)
    if ribbon:
        for s in (-1, 1): cube(h.head, (s * 1.7, top + 0.4, H + 1.0), (3.0, 2.2, 0.8), C(ribbon, accent=trim, trim=1), rot=(0, 0, s * 0.35), name='ribbon'); cube(h.head, (s * 0.8, top + 3.4, H + 1.3), (1.3, 4.4, 0.4), C(ribbon, accent=trim, trim=2), rot=(0.15, 0, s * -0.18), name='ribbon_tail', info={'hem': True})
        cube(h.head, (0, top + 0.6, H + 1.3), (1.2, 1.3, 1.0), g, name='ribbon_knot')
    if half:                                                   # a short cape over one shoulder only
        look = dict(r.wear or {}); b = r.bone('half_cape', h.torso, (h.shoulder_x, h.top, 0), anim='cape', amp=0.03, speed=0.05)
        bb.cube(b, (0.6, h.top - 0.6, -cd / 2 - 0.9), (h.shoulder_x + aw / 2 + 0.3, 1.6, cd + 1.8), C(half, accent=trim, trim=1), name='half_top')
        bb.cube(b, (h.shoulder_x + aw / 2 + 0.55, h.top - 0.2, -cd / 2 - 1.0), (0.4, 8.5, cd + 2.0), C(half, accent=trim, trim=2), rot=(0, 0, -0.07), pivot=(h.shoulder_x + aw / 2, h.top, 0), name='half_side', info={'hem': True})
        bb.cube(b, (0.6, h.top + 0.6, cd / 2 + 0.75), (h.shoulder_x + aw / 2 + 0.2, 8.5, 0.4), dict(look, glyph_all=True, **C(half, accent=trim, trim=2)), rot=(0.06, 0, 0), pivot=(3, h.top, cd / 2), name='half_back', info={'hem': True})
        cube(h.torso, (1.0, h.top + 0.6, -cd / 2 - T['bust'] - 1.0), (1.5, 1.5, 0.4), g, rot=(0, 0, 0.785), name='half_clasp')
    if choker: cube(h.head, (0, h.chin_y + 0.6, 0), (T['neck'][0] + 0.6, 0.8, T['neck'][2] + 0.6), C(choker[0], stiff=True), name='choker'); charm(h.head, (0, h.chin_y + 0.9, -T['neck'][2] / 2 - 0.6), choker[1], choker[2], 0.7)
    if bow:
        for s in (-1, 1): cube(h.torso, (s * 2.4, h.waist_y1 - 0.8, cd / 2 + 1.2), (4.0, 3.0, 1.1), C(bow, accent=trim, trim=1), rot=(0, 0, s * 0.28), name='bow'); cube(h.torso, (s * 1.3, h.waist_y1 + 3.8, cd / 2 + 1.5), (1.8, 7.0, 0.4), dict(C(bow, accent=trim, trim=2), hem_shape='swallow', frame=True, frame_col=trim), rot=(0.12, 0, s * -0.12), name='bow_tail', info={'hem': True})
        cube(h.torso, (0, h.waist_y1 - 0.8, cd / 2 + 1.7), (1.6, 1.8, 1.0), g, name='bow_knot')
    if goggles:
        for s in (-1, 1): cube(h.head, (s * 1.9, top + 1.0, -H - 1.3), (2.6, 2.2, 1.0), g, name='goggle'); cube(h.head, (s * 1.9, top + 1.0, -H - 1.75), (1.7, 1.3, 0.3), gem(goggles), name='lens')
        cube(h.head, (0, top + 1.0, 0), (2 * H + 1.9, 1.0, 2 * H + 1.9), C('#3a2a20', stiff=True), name='goggle_strap', faces={'top': None, 'bottom': None})
    if brim:                                                   # charms from a hat's brim, a brooch on its band
        for i, (x, z) in enumerate(((-H - 2.0, -2.0), (H + 2.0, -1.0), (H + 1.4, 3.0))): hang('brim%d' % i, h.head, (x, top + 0.2, z), 1 + i % 2, brim[0], brim[1], 0.8, 0.8)
        cube(h.head, (1.6, top - 1.0, -H - 0.9), (2.4, 2.4, 0.5), g, rot=(0, 0, 0.785), name='brooch'); cube(h.head, (1.6, top - 1.0, -H - 1.2), (1.1, 1.1, 0.4), gem(brim[1]), rot=(0, 0, 0.785), name='brooch_gem')


# who wears what of it
FINERY = {
    'hanaen': dict(trim='#e0b050', cuff='#c8402c', collar='stand', neck='#2a2c38', pouch='#5a3322', brooch='#ffb040'),
    'shirin': dict(trim='#c88a3a', bracer='#4a2a18', collar='scarf', neck='#8a3020', pouch='#4a2a18', strap='#4a2a18'),
    'qualia': dict(trim='#a890e0', collar='stand', neck='#e8e8f4', brooch='#c8a0ff'),
    'byakuto': dict(trim='#c8b070', cuff='#26365e', collar='stand', neck='#fafafc', pouch='#8a5a3a'),
    'rurika': dict(trim='#c8a050', cuff='#2a5a48', collar='cravat', neck='#f4ecd8', brooch='#e05a5a', pouch='#6a4a30'),
    'grete': dict(trim='#c8b8e8', cuff='#5a3478', collar='ruff', neck='#f0e8f8', brooch='#a85ae8'),
    'juno': dict(trim='#c8a850', cuff='#26386a', collar='cravat', neck='#ffffff', brooch='#a8d8ff', pouch='#5a4030', tabard=('#26386a', 7), emblem='#a8d8ff'),
    'leohart': dict(trim='#c8a050', bracer='#5a3a24', pouch='#5a3a24', strap='#4a2e1c', collar='scarf', neck='#8a2f28'),
    'chiho': dict(trim='#c8a050', collar='scarf', neck='#c8503a', pouch='#6a4a2a', bracer='#5a8a4a'),
    'lyselia': dict(trim='#c8a850', cuff='#a8c860', brooch='#b05ac0', pouch='#6a4a30', sash='#a8c860', collar='cravat', neck='#f4f2ec'),
    'fioretta': dict(trim='#a8e0c0', cuff='#34463e', collar='stand', neck='#d8dce4', pouch='#4a4a52', brooch='#5ae0a8'),
    'shiori': dict(trim='#d8c0f0', brooch='#d4c4ec'),
    'sephilia': dict(trim='#c8d850', cuff='#4a8a5a', mantle='#5aa890', brooch='#c8ff70', tabard=('#4a8a5a', 9), emblem='#c8ff70'),
    'sakuma': dict(trim='#a89060', bracer='#4a3424', pouch='#5a4028', collar='scarf', neck='#8a5a3a'),
    'serephia': dict(trim='#a88ad8', cuff='#2a3458', collar='stand', neck='#e8e8f0', brooch='#b8a0f0', pouch='#3a3a48'),
    'orvio': dict(trim='#a0d0b0', bracer='#2a3444', tabard=('#2a4a50', 10), emblem='#a0ffc0', collar='stand', neck='#4a5a6a', sash='#2a6a54'),
    'phronophoros': dict(trim='#e8cc6a', cuff='#3a4a8a', mantle='#2a3a78', brooch='#6a90ff', tabard=('#2a3a78', 10), emblem='#f0d060'),
    'axiom': dict(trim='#a8c8f0', cuff='#3a4460', collar='stand', neck='#e8eef8', brooch='#9a86ff', pouch='#2a2e40'),
    'mangan': dict(trim='#f0d890', brooch='#ffc0f0', mantle='#ffe4f0', tabard=('#e4d8ff', 9), emblem='#ffc0f0'),
    'verinoea': dict(trim='#e0b84a', cuff='#1a2246', brooch='#5ad0ff', tabard=('#1a2246', 11), emblem='#5ad0ff'),
    'metsuen': dict(trim='#d8d8e4', mantle='#1a181e', brooch='#d82a3a', tabard=('#1a181e', 9), emblem='#d82a3a'),
    'mirei': dict(trim='#d8b050', cuff='#2f6a4a', collar='cravat', neck='#c84a3a', pouch='#6a4028', brooch='#5ae0a0'),
    'gozo': dict(trim='#e0b040', bracer='#5a3a24', tabard=('#8a2a24', 9), emblem='#ffd060', strap='#5a3a24'),
    'noel': dict(trim='#f0d070', cuff='#3a5aa0', collar='cravat', neck='#fbf6ea', brooch='#4a90e0', strap='#5a3a24', pouch='#5a3a24'),
    'togo': dict(trim='#d8b050', bracer='#3a4660', pouch='#6a4428'),
    'tomari': dict(trim='#e0b060', cuff='#fbf7ee', collar='stand', neck='#fbf7ee', brooch='#e05a4a'),
    'kinsei': dict(trim='#e8c050', cuff='#2a2230', collar='cravat', neck='#f4f0f8', brooch='#a04ae0', pouch='#6a4a20'),
    'lunaria': dict(trim='#e8d890', cuff='#6a5aa8', brooch='#c8a0ff', tabard=('#4a3c86', 11), emblem='#fff0c0'),
    'iroha': dict(trim='#f0c050', collar='scarf', neck='#5ab0e0', pouch='#8a5a3a', bracer='#e05a8a'),
    'homura': dict(trim='#f0a040', bracer='#3a3430', pouch='#4a3a2a', strap='#3a2e24'),
    'genzo': dict(trim='#c8b080', bracer='#5a5444', pouch='#6a5030', collar='scarf', neck='#c8b48a'),
    'mitsuba': dict(trim='#f0b030', cuff='#f0b030', collar='ruff', neck='#fffaf0', brooch='#ffb020', pouch='#6a4a2a'),
    'sawarabi': dict(trim='#f0c050', bracer='#c85a3a', collar='stand', neck='#f4f0e0', strap='#6a4a2a', tabard=('#f4f0e0', 6)),
    'clemens': dict(trim='#d8b04a', cuff='#7a2a4a', mantle='#f4ecd8', brooch='#d83a5a', tabard=('#7a2a4a', 12), emblem='#ffe090'),
    'kuro': dict(trim='#c8a050', bracer='#2a2630', pouch='#4a3424', strap='#4a3424', collar='scarf', neck='#5a2a4a'),
}


TRINKETS = {
    'hanaen': dict(chain=(('vial', '#e05a3a', 2), ('vial', '#f0c040', 1), ('tassel', '#c8402c', 2)), pin=('#c8402c', '#ffd060'), sides=('#c8402c', 9), garter='#c8402c'),
    'shirin': dict(goggles='#ffb050', belt2='#4a2a18', chain=(('gem', '#ff8a2a', 1), ('key', '', 2)), band='#8a3020'),
    'qualia': dict(ear=('gem', '#c8a0ff'), sides=('#5a4a8a', 10), chain=(('gem', '#a0c8ff', 2), ('star', '#c8a0ff', 1))),
    'byakuto': dict(half='#fafafc', ear=('cross', ''), chain=(('vial', '#8ad0ff', 1), ('cross', '', 2)), garter='#26365e'),
    'rurika': dict(pin=('#ff8ab0', '#ffe08a'), belt2='#6a4a30', chain=(('vial', '#5ae0a0', 2), ('vial', '#e05a8a', 1)), garter='#c83a3a'),
    'grete': dict(brim=('star', '#b8d0ff'), choker=('#1c1426', 'bell', ''), sides=('#5a3478', 9), chain=(('star', '#e8b8ff', 2),), garter='#c8b8e8'),
    'juno': dict(epaulet='#a8d8ff', chain=(('key', '', 2), ('key', '', 1), ('key', '', 3)), band='#26386a'),
    'leohart': dict(belt2='#4a2e1c', ear=('feather', '#e8e0d0'), chain=(('coin', '#4a3020', 1),), garter='#4a2e1c'),
    'chiho': dict(pin=('#f8e8a0', '#f0a030'), belt2='#6a4a2a', chain=(('gem', '#f0c040', 1), ('tassel', '#5a8a4a', 1)), ribbon='#c8503a'),
    'lyselia': dict(ear=('gem', '#b05ac0'), sides=('#5a2a4a', 9), chain=(('gem', '#a8c860', 2), ('vial', '#b05ac0', 1)), garter='#a8c860'),
    'fioretta': dict(half='#3a6a54', ear=('gem', '#5ae0a8'), chain=(('gem', '#5ae0a8', 2), ('vial', '#a8e0c0', 1)), belt2='#3a3a42'),
    'shiori': dict(pin=('#ffffff', '#ffe08a'), bow='#e8dcf4', ear=('tassel', '#b8a0e0'), chain=(('tassel', '#6a5498', 3),)),
    'sephilia': dict(ear=('gem', '#c8ff70'), sides=('#4a8a5a', 12), band='#4a8a5a', chain=(('gem', '#c8ff70', 2),)),
    'sakuma': dict(belt2='#3a2818', chain=(('lamp', '#ffc860', 1), ('key', '', 1)), band='#5a4028'),
    'serephia': dict(ear=('gem', '#b8a0f0'), sides=('#3a4468', 10), chain=(('lamp', '#c8a0ff', 2), ('vial', '#a0c8f0', 1))),
    'orvio': dict(ear=('gem', '#a0ffc0'), band='#2a6a54', chain=(('lamp', '#a0ffc0', 2),)),
    'phronophoros': dict(ear=('star', '#6a90ff'), sides=('#2a3478', 12), epaulet='#6a90ff', chain=(('star', '#f0d060', 3), ('star', '#6a90ff', 2))),
    'axiom': dict(epaulet='#a8c8f0', sides=('#3a4460', 8), chain=(('gem', '#a8c8f0', 1), ('gem', '#9a86ff', 2))),
    'mangan': dict(pin=('#ffffff', '#ffc0f0'), ear=('star', '#a8d0ff'), sides=('#ffd8ec', 12), bow='#c8dcff', chain=(('star', '#ffc0f0', 3), ('star', '#a8d0ff', 2), ('tassel', '#d8b8ff', 2))),
    'verinoea': dict(epaulet='#5ad0ff', ear=('gem', '#5ad0ff'), sides=('#f6f6fc', 13), chain=(('gem', '#5ad0ff', 3), ('star', '#e0b84a', 2))),
    'metsuen': dict(pin=('#ffffff', '#d82a3a'), ear=('tassel', '#8a1a2a'), sides=('#1a181e', 12), bow='#8a1a2a', chain=(('cross', '', 3), ('tassel', '#8a1a2a', 2))),
    'mirei': dict(ribbon='#c84a3a', belt2='#4a3024', ear=('gem', '#5ae0a0'), chain=(('key', '', 2), ('coin', '#2f6a4a', 1)), garter='#d8b050'),
    'gozo': dict(belt2='#3a2418', band='#8a2a24', chain=(('coin', '#8a2a24', 1), ('coin', '#3a2418', 2)), choker=('#5a3a24', 'gem', '#e05040')),
    'noel': dict(half='#8a3a4a', ear=('star', '#4a90e0'), chain=(('bell', '', 2), ('star', '#4a90e0', 1)), garter='#f0d070'),
    'togo': dict(belt2='#6a4428', chain=(('key', '', 1), ('tassel', '#c83a34', 2)), band='#c83a34'),
    'tomari': dict(pin=('#f8f0e0', '#e05a4a'), chain=(('key', '', 2), ('key', '', 1)), choker=('#6a3a2c', 'gem', '#e05a4a'), bow='#fbf7ee'),
    'kinsei': dict(epaulet='#a04ae0', chain=(('coin', '#4a2a5a', 1), ('coin', '#4a2a5a', 2), ('coin', '#4a2a5a', 3)), sides=('#4a2a5a', 8)),
    'lunaria': dict(ear=('star', '#c8a0ff'), sides=('#4a3c86', 12), chain=(('star', '#e8d890', 3), ('gem', '#c8a0ff', 2)), choker=('#4a3c86', 'star', '#fff0c0')),
    'iroha': dict(ribbon='#5ab0e0', belt2='#6a4028', chain=(('vial', '#e05a8a', 1), ('vial', '#5ab0e0', 2), ('vial', '#f0c040', 1)), garter='#e05a8a'),
    'homura': dict(goggles='#ffd080', belt2='#2a201a', chain=(('lamp', '#ffb050', 1), ('lamp', '#ff8a2a', 2)), band='#e06a2a'),
    'genzo': dict(belt2='#5a4428', chain=(('fish', '#c8d8e0', 1), ('bell', '', 2)), band='#4a6a7a'),
    'mitsuba': dict(ear=('gem', '#ffb020'), bow='#fffaf0', chain=(('vial', '#ffb020', 2), ('bell', '', 1)), choker=('#4a3420', 'gem', '#ffb020'), garter='#4a3420'),
    'sawarabi': dict(half='#3a8a7a', ribbon='#c85a3a', chain=(('bell', '', 1), ('feather', '#ffffff', 1)), garter='#f0c050'),
    'clemens': dict(epaulet='#d83a5a', sides=('#7a2a4a', 13), chain=(('cross', '', 3), ('cross', '', 2)), choker=('#fbf8f0', 'cross', '')),
    'kuro': dict(belt2='#3a2a20', ear=('feather', '#4a4658'), chain=(('key', '', 2), ('coin', '#1c1a22', 1), ('gem', '#8ad0ff', 2)), half='#26232e'),
}


def flower(b, c, r, col, heart='#ffe08a'):
    for i in range(5):
        a = i * math.tau / 5
        TK.sphere(b, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, c[2]), r * 0.62, C(col, plain=True), 'petal')
    TK.sphere(b, (c[0], c[1], c[2] - r * 0.4), r * 0.5, C(heart, plain=True), 'heart')


def spectacles(h, col):
    b = h.head
    z = -h.hs / 2 - 0.55; y = h.head_top + h.hs * 0.625
    for s in (-1, 1):
        for dx, dy, w, t in ((0, -1.05, 2.4, 0.25), (0, 1.05, 2.4, 0.25), (-1.1, 0, 0.25, 2.2), (1.1, 0, 0.25, 2.2)):
            box(b, (s * 1.9 + dx, y + dy, z), (w, t, 0.25), Me(col), 'rim')
    box(b, (0, y - 0.3, z), (1.3, 0.25, 0.25), Me(col), 'bridge')


# ================================================================================================ the user's own
@recipe
def hanaen():
    # 華宴: wine-red long hair in braids, wheat skin, amber eyes, a burn on the left cheek, ink-black cook's clothes, vermilion apron, knives
    ink, verm = '#23242e', '#c8402c'
    r, h = folk('hanaen', 'woman', '#e6b48a', C(ink, accent=verm, trim=2), C(ink), C(ink), C('#3a2420'), C(ink, accent=verm, trim=2), verm)
    h.robe(C(ink, accent=verm, trim=2), length=9, flare=1.2, split=True); apron(r, h, C(verm, accent='#f0c060', trim=1), 8); h.obi(C('#f0c060', accent=verm, pattern='band'))
    h.head_cube({'iris': '#f0a030', 'iris2': '#ffd070', 'mouth': 'smile'}); h.hair('#7a1f34', style='very_long', length=16, twin=True, tip='#a83248')
    box(h.head, (2.6, h.head_top + 5.6, -h.hs / 2 - 0.42), (1.2, 0.9, 0.12), C('#c97a62', plain=True), 'burn')
    box(h.hips, (3.4, h.waist_y + 1.5, 0.4), (0.8, 5.0, 2.2), C('#5a3322'), 'knife_roll')
    for i in range(3): box(h.hips, (3.5, h.waist_y - 1.0, -0.4 + i * 0.8), (0.4, 1.8, 0.4), C('#1c1412'), 'grip')
    def ladle(b, at): pole(b, at, 11, Me('#c8ccd4'), lambda q, e: TK.sphere(q, (e[0], e[1] + 0.8, e[2]), 1.3, Me('#d8dce4'), 'bowl'))
    held(h, r, 'r', ladle)
    return r


@recipe
def shirin():
    # 熾燐: 150 cm; short black-iron hair with gold strands, right eye silver-blue left red-gold, three broken crown horns, black-gold right arm, leather apron, six forge arms
    r, h = folk('shirin', 'child', '#f0cdb4', C('#2b2a30', accent='#c88a3a', trim=1), C('#3a2c24'), C('#3a2c24'), C('#26201c', accent='#c88a3a', trim=1), C('#2b2a30'), '#c88a3a', boots_h=5)
    apron(r, h, C('#7a4a2a', accent='#4a2a18', seam=True), 7); h.belt(C('#4a2a18'), buckle=Me('#c88a3a'))
    h.head_cube({'iris': '#ff8a3a', 'style': 'big', 'mouth': 'smirk', 'heterochromia': '#8fc0f0'}); h.hair('#33343c', style='short', length=5, tip='#e0a848', ahoge=True)
    for i, (x, t) in enumerate(((-2.4, 3.0), (0, 2.2), (2.4, 3.4))): SC.sweep(h.head, [(x, h.head_top, -1.5), (x * 1.15, h.head_top - t, -1.2)], 0.8, 0.8, Me('#4a4650', accent='#e0a030', pattern='band'), k=5, caps=('flat', 'flat'), name='horn', info={'hem': False})
    for s in (-1, 1):                                                  # the six arms of the forge on her back
        for k in range(3):
            b = r.bone('arm_%s%d' % ('r' if s < 0 else 'l', k + 1) + '_forge', h.torso, (s * 2, h.top + 2 + k, 2.4), anim='float', amp=0.35, speed=0.05 + k * 0.01, phase=k + s)
            e = (s * (7.5 + k * 1.2), h.top - 4 + k * 5.2, 3.4); f = (s * (10.5 + k * 0.6), h.top - 1 + k * 5.2, -2.4)
            SC.sweep(b, SC.bezier((s * 2, h.top + 2 + k, 2.4), (s * 5, h.top - 3 + k * 4, 5), e, e, n=6), 0.6, 0.6, Me('#4a4650', accent='#c88a3a', pattern='band'), k=6, caps=('flat', 'flat'), name='upper', info={'hem': False})
            SC.sweep(b, [e, f], 0.5, 0.5, Me('#6a5a44'), k=6, caps=('flat', 'flat'), name='fore', info={'hem': False}); TK.sphere(b, e, 0.95, Me('#c88a3a'), 'elbow')
            box(b, (f[0], f[1], f[2] - 0.8), ((2.4, 1.6, 1.4), (0.8, 0.8, 3.0), (1.8, 0.7, 2.4))[k], Me(('#8a8e98', '#c8ccd4', '#5a5e68')[k]), 'tool')
    def ham(b, at): pole(b, at, 9, C('#5a3a20'), lambda q, e: box(q, e, (4.4, 2.6, 2.6), Me('#5a5a66', accent='#ff8a2a', pattern='band'), 'head'))
    held(h, r, 'r', ham)
    return r


@recipe
def qualia():
    # オルフェリア・クォリア: uneven shoulder silver-blue hair, sleepy, violet geometric eyes, an oversized white coat, six floating crystal plates
    r, h = folk('qualia', 'youth', '#f6e4dc', C('#4a4a6a', accent='#a890e0'), C('#33334a'), C('#33334a'), C('#5a5a78'), C('#f4f4fa', accent='#a890e0', trim=1), '#a890e0')
    h.robe(C('#f4f4fa', accent='#c8c8e0', trim=2), length=13, flare=1.5, split=True); h.kimono_sleeves(C('#f4f4fa', accent='#a890e0', trim=1), drop=3)
    h.head_cube({'iris': '#9a6aff', 'iris2': '#e0c8ff', 'style': 'sleepy', 'mouth': 'flat', 'glow_eyes': True}); h.hair('#aebce0', style='bob', length=7, tip='#d8e4ff', ahoge=True)
    orbiters(r, h.torso, (0, h.top + 3, 0), M('crystal', '#b49cff', accent='#e8dcff') if False else C('#c8b4ff', accent='#ffffff', pattern='cross'), count=6, radius=8.5, speed=0.03, name='plates', shapes=[(2.4, 3.4, 0.4)])
    def note(b, at): TK.book(b, (at[0], at[1], at[2] - 1.6), C('#3a3458', accent='#a890e0', trim=1), C('#f4ecd8', plain=True), 3.4, 0.9, 4.4)
    held(h, r, 'l', note)
    return r


@recipe
def byakuto():
    # 白燈: deep indigo hair with milky tips, pale gold eyes, a second closed pair, navy clothes, white coat, a stethoscope
    navy = '#26365e'
    r, h = folk('byakuto', 'woman', '#f4ddd0', C(navy, accent='#e8dcb0'), C(navy), C('#e8e6ee'), C('#3a3a52'), C('#fafafc', accent=navy, trim=1), '#e8dcb0')
    h.skirt(C(navy, accent='#e8dcb0', trim=1), length=7, flare=-0.6); h.jacket(C('#fafafc', accent='#d8dce8')); h.coat_tails(C('#fafafc', accent='#26365e', trim=2), length=12)
    h.head_cube({'iris': '#f0d890', 'iris2': '#fff6d0', 'mouth': 'smile'}); h.hair('#2a3264', style='long', length=13, tip='#f0ecf4')
    for s in (-1, 1): box(h.head, (s * 1.9, h.head_top + 2.6, -h.hs / 2 - 0.45), (1.6, 0.28, 0.12), C('#6a5a72', plain=True), 'closed_eye')
    for s in (-1, 1): SC.sweep(h.torso, [(s * 1.3, h.top + 0.5, -1.7), (s * 1.5, h.top + 3, -2.6), (0.4, h.top + 5.2, -2.9)], 0.22, 0.22, C('#3a3a4a', plain=True), k=5, name='tube', info={'hem': False})
    TK.sphere(h.torso, (0.4, h.top + 5.6, -3.0), 0.7, Me('#d0d6e0'), 'bell')
    def bag(b, at): box(b, (at[0], at[1] + 2.6, at[2]), (4.6, 3.4, 2.2), C('#8a5a3a', accent='#e8dcb0', trim=1), 'bag'); box(b, (at[0], at[1] + 2.6, at[2] - 1.2), (0.6, 1.8, 0.2), C('#e05050', plain=True), 'cross'); box(b, (at[0], at[1] + 2.6, at[2] - 1.2), (1.8, 0.6, 0.2), C('#e05050', plain=True), 'cross')
    held(h, r, 'l', bag)
    return r


@recipe
def rurika():
    # 瑠璃香: chin-length dark green hair with red strands, wheat skin, amber eyes, pointed ears with bottle earrings, petal wings, a navy short cloak
    r, h = folk('rurika', 'youth', '#e8bc96', C('#e8e0cc', accent='#2a5a48', trim=1), C('#2a5a48'), C('#e8bc96'), C('#6a4a30'), C('#e8e0cc', accent='#2a5a48', trim=2), '#c83a3a')
    h.skirt(C('#2a5a48', accent='#c83a3a', trim=2, pattern='leaf'), length=8, flare=1.2); h.cape(C('#24305a', accent='#c8a050', trim=2), length=8); h.belt(C('#6a4a30'), buckle=Me('#c8a050'))
    h.head_cube({'iris': '#f0a030', 'iris2': '#ffd27a', 'mouth': 'smile'}); h.hair('#1f4a38', style='bob', length=6, tip='#a8322e', ears_open=True); h.ears('elf', length=4.5)
    for s in (-1, 1): TK.vial(h.head, (s * (h.hs / 2 + 1.2), h.head_top + 7.2, 0), C('#bfe8f0', plain=True), C(('#e05a8a', '#5ae0a0')[s > 0], plain=True), 0.6, 1.8)
    for s in (-1, 1):
        for k in range(2):
            b = r.bone('wing_%s%d' % ('r' if s < 0 else 'l', k), h.torso, (s * 1, h.top + 3, 2.2), anim='wing_r' if s < 0 else 'wing_l', amp=0.3, speed=0.12)
            SC.sweep(b, [(s * 1, h.top + 3, 2.4), (s * 6, h.top - 3 + k * 8, 3.6), (s * 9.5, h.top - 5 + k * 12, 4.0)], lambda t: 0.4 + 2.6 * math.sin(math.pi * min(1, t * 0.9 + 0.08)), 0.18, C(('#ffb8d0', '#ff8ab0')[k], accent='#fff0f6', trim=1), k=6, caps=('point', 'round'), name='petal', info={'hem': False})
    for i in range(4): TK.vial(h.hips, (-2.6 + i * 1.7, h.waist_y + 1.6, -2.9), C('#d0f0f4', plain=True), C(('#e05a5a', '#5aa0f0', '#f0c84a', '#7ad070')[i], plain=True), 0.5, 1.6)
    return r


@recipe
def grete():
    # グレーテ・ヴァルガ: 14–15, knee-long pale cherry-silver hair, violet eyes, black-purple witch's dress, a great hat with a silver bell and flowers, moonlit wings; strong arms
    v = '#3a2150'
    r, h = folk('grete', 'youth', '#f8dfd6', C(v, accent='#c8b8e8', trim=1), C(v), C('#241832'), C('#1c1426', accent='#c8b8e8', trim=1), C('#f8dfd6') if False else C(v, accent='#c8b8e8', trim=2), '#c8b8e8')
    h.skirt(C(v, accent='#c8b8e8', trim=2, pattern='stars'), length=10, flare=2.0, layers=2); h.puff_sleeves(C('#5a3478')); h.belt(C('#1c1426'), buckle=Me('#e0e4f0'))
    h.head_cube({'iris': '#a85ae8', 'iris2': '#e8b8ff', 'style': 'big', 'mouth': 'grin', 'blush': True}); h.hair('#ecd4dc', style='very_long', length=20, tip='#ffb8cc', ahoge=False)
    b, y = hat(r, h, 3.0, 0, C('#2a1840', accent='#c8b8e8', trim=1), C('#c8b8e8'), 9, 1.2); flower(b, (4.0, y - 1.2, -4.2), 0.9, '#ffb8d0'); flower(b, (2.2, y - 1.0, -4.8), 0.7, '#ffffff'); TK.sphere(b, (3.6, y - 8.4, 0.8), 0.9, Me('#e8ecf4'), 'bell')
    for s in (-1, 1): wing(r, h.torso, s, h.top + 3, 11, C('#e4ecff', accent='#b8c8ff', trim=1)) if False else None
    for s in (-1, 1):
        w = r.bone('wing_%s' % ('r' if s < 0 else 'l'), h.torso, (s, h.top + 2, 2.2), anim='wing_r' if s < 0 else 'wing_l', amp=0.25, speed=0.08)
        for k in range(3):
            for q in range(5):
                a = math.radians(-58 + k * 40 + q * 9); L = 13 - k * 2.2 - q * 1.3
                SC.sweep(w, [(s * 1.3, h.top + 2 + k, 2.5), (s * (2 + L * math.cos(a)), h.top + 2 + k + L * math.sin(a), 3.8 + k * 0.5)], lambda t: 1.0 * (1 - 0.6 * t), 0.16, C(('#eef2ff', '#d4deff', '#b4c2f4')[k], plain=True), k=4, caps=('flat', 'point'), name='feather', info={'hem': False})
    def dumb(b, at): pole(b, at, 7, Me('#9aa0b0'), lambda q, e: (box(q, (e[0], e[1], e[2] + 0.4), (3.6, 3.6, 1.6), Me('#3a3a48'), 'weight'), box(q, (e[0], e[1], e[2] + 6.6), (3.6, 3.6, 1.6), Me('#3a3a48'), 'weight')))
    held(h, r, 'r', dumb)
    return r


@recipe
def juno():
    # ユーノ・エルケル: a boy of 13–14, ash-gold bob, pale blue eyes with a keyhole in them, white-navy short cloak, keys
    r, h = folk('juno', 'child', '#f6e0d2', C('#f2f2f6', accent='#26386a', trim=1), C('#26386a'), C('#f2f2f6'), C('#3a2e2a'), C('#f2f2f6', accent='#26386a', trim=2), '#c8a850')
    h.cape(C('#26386a', accent='#e8e8f4', trim=2, pattern='cross'), length=9); h.belt(C('#5a4030'), buckle=Me('#c8a850'))
    h.head_cube({'iris': '#a8d8ff', 'iris2': '#3a5a9a', 'style': 'big', 'mouth': 'flat'}); h.hair('#cfc09a', style='bob', length=6)
    def key(b, at): pole(b, at, 14, Me('#d8b850'), lambda q, e: (box(q, (e[0] + 1.4, e[1], e[2] + 1), (2.4, 0.6, 0.9), Me('#d8b850'), 'bit'), box(q, (e[0] + 1.0, e[1], e[2] + 3), (1.8, 0.6, 0.9), Me('#d8b850'), 'bit'), SC.torus(q, (e[0], e[1], e[2] + 15), 1.8, 0.45, Me('#d8b850'), axis='y', k=6, n=16, name='bow')))
    held(h, r, 'r', key)
    for i in range(4): box(h.hips, (3.0, h.waist_y + 2 + i * 0.3, -1.5 + i * 0.7), (0.3, 2.4, 0.4), Me(('#d8b850', '#b0b6c4')[i % 2]), 'key')
    return r


@recipe
def leohart():
    # レオハルト・アークヴェイン: a wolf-eared adventurer; short copper hair, green-gold eyes, deep green clothes, a sand coat, sword, spear and bow, a brass compass
    r, h = folk('leohart', 'man', '#e2b894', C('#2f5a40', accent='#c8a050', seam=True), C('#4a3a2c'), C('#4a3a2c'), C('#5a3a24', accent='#c8a050', trim=1), C('#c8b088', accent='#7a5a3a', trim=2), '#c8a050', boots_h=6)
    h.jacket(C('#c8b088', accent='#7a5a3a')); h.coat_tails(C('#c8b088', accent='#7a5a3a', trim=2), length=12); h.belt(C('#5a3a24'), buckle=Me('#c8a050')); h.fur_collar(C('#8a5a34', pattern='fur') if False else C('#8a6a4a'))
    h.head_cube({'iris': '#8ac050', 'iris2': '#ffd050', 'mouth': 'grin'}); h.hair('#b86a34', style='short', length=5, side_locks=False)
    h.ears('wolf', C('#b86a34'), 4.5)
    SC.sweep(r.bone('tail', h.hips, (0, h.pelvis_y, 2), anim='tail', amp=0.15, speed=0.09), [(0, h.pelvis_y, 2), (0, h.pelvis_y + 3, 5.5), (0, h.pelvis_y + 7, 7), (0, h.pelvis_y + 9.5, 6)], lambda t: 0.8 + 1.5 * math.sin(math.pi * min(1, t + 0.05)), None, C('#b86a34', accent='#f0d8b0'), k=8, name='tail', info={'hem': False})
    k = r.bone('gear_back', h.torso, (0, h.top + 4, 2.6)); SC.sweep(k, [(-5, h.top - 6, 3.4), (4, h.top + 12, 3.4)], 0.3, 0.3, C('#6a4a2a'), k=6, name='spear', info={'hem': False}); box(k, (-5.6, h.top - 7.4, 3.4), (1.2, 3.0, 0.5), Me('#d0d6e0'), 'spearhead')
    SC.sweep(k, SC.bezier((5, h.top - 4, 3.6), (8.5, h.top, 3.6), (8.5, h.top + 6, 3.6), (4, h.top + 10, 3.6), n=8), 0.35, 0.35, C('#8a5a30'), k=5, name='bow', info={'hem': False})
    def comp(b, at): SC.torus(b, (at[0], at[1] - 0.4, at[2] - 1), 1.3, 0.35, Me('#d8b050'), axis='y', k=6, n=14, name='case'); box(b, (at[0], at[1] - 0.4, at[2] - 1), (0.4, 0.3, 2.0), C('#e04040', plain=True), 'needle')
    held(h, r, 'l', comp)
    return r


@recipe
def chiho():
    # 千穂: a farmer of thirty; a thick chestnut braid, green eyes, wheat skin, cream work clothes, green apron, a straw hat
    r, h = folk('chiho', 'woman', '#ddab80', C('#f0e6cc', accent='#5a8a4a', trim=1), C('#6a5238'), C('#6a5238'), C('#4a3a2a'), C('#f0e6cc', accent='#5a8a4a', trim=2), '#5a8a4a', boots_h=6)
    h.skirt(C('#8a6a48', accent='#6a5238', trim=1), length=8, flare=1.0); apron(r, h, C('#4f8a48', accent='#dce8b0', trim=1), 7)
    h.head_cube({'iris': '#5aa84a', 'iris2': '#b8e08a', 'mouth': 'smile', 'blush': True}); h.hair('#7a4a2a', style='long', length=13, ponytail=True)
    hat(r, h, 3.2, 3.0, C('#e2c47a', accent='#c8a050', pattern='weave') if False else C('#e2c47a'), C('#4f8a48'))
    def basket(b, at): box(b, (at[0], at[1] + 1.6, at[2] - 1.4), (5, 2.8, 4), C('#b08a50', accent='#8a6a38', pattern='band'), 'basket'); [TK.sphere(b, (at[0] - 1.5 + i * 1.5, at[1] - 0.1, at[2] - 1.4 + (i % 2)), 1.0, C(('#e0583a', '#f0a83a', '#8ac04a')[i], plain=True), 'crop') for i in range(3)]
    held(h, r, 'l', basket)
    return r


@recipe
def lyselia():
    # リゼリア・アルヴェイン: copper-red hair with green tips, wood-grain on her skin, violet-brown ringed eyes, a grape-dark top, a white short cloak
    r, h = folk('lyselia', 'woman', '#e8c4a0', C('#5a2a4a', accent='#d8b8e0', trim=1), C('#4a3a30'), C('#4a3a30'), C('#5a4030'), C('#5a2a4a', accent='#d8b8e0', trim=2), '#a8c860')
    h.skirt(C('#6a7a3a', accent='#d8e0a0', trim=2, pattern='leaf'), length=10, flare=1.4); h.cape(C('#f4f2ec', accent='#a8c860', trim=2), length=8); h.belt(C('#6a4a30'), buckle=Me('#c8a850'))
    h.head_cube({'iris': '#8a5a8a', 'iris2': '#e0b090', 'mouth': 'smile'}); h.hair('#b8502e', style='long', length=14, tip='#6a9a3a')
    h.wreath(C('#5a8a3a'), blossoms=('#b05ac0', '#f0c85a'))
    def seed(b, at): box(b, (at[0], at[1] + 0.6, at[2] - 1.2), (3, 2, 3), C('#8a6a40'), 'pot'); [SC.sweep(b, [(at[0], at[1] - 0.4, at[2] - 1.2), (at[0] + x, at[1] - 4, at[2] - 1.2 + z)], lambda t: 0.5 * (1 - t * 0.6), 0.2, C('#6ab04a', plain=True), k=4, name='leaf', info={'hem': False}) for x, z in ((-1.4, 0), (1.4, 0.6), (0, -1.2))]
    held(h, r, 'l', seed)
    return r


@recipe
def fioretta():
    # フィオレッタ・エリュシオン: an uneven black-blue bob, teal eyes, jade crystal leaves at the shoulder, green lab clothes, a grey robe, a magnifier
    r, h = folk('fioretta', 'youth', '#f2dcd0', C('#3a6a54', accent='#a8e0c0', trim=1), C('#34463e'), C('#34463e'), C('#4a4a52'), C('#3a6a54', accent='#a8e0c0', trim=2), '#6ae0b0')
    h.robe(C('#b8bcc4', accent='#6ae0b0', trim=1), length=12, flare=1.4, split=True); h.belt(C('#4a4a52'), buckle=Me('#a8e0c0'))
    h.head_cube({'iris': '#2ac0b0', 'iris2': '#b0fff0', 'mouth': 'flat'}); h.hair('#1e2a4a', style='bob', length=7, tip='#3a5a7a')
    for i in range(5): a = -0.9 + i * 0.42; TK.crystal(h.torso, (4.6 + math.cos(a) * 1.4, h.top + 0.6 - i * 0.9, math.sin(a) * 1.6), 0.7, C('#5ae0a8', accent='#d8fff0'), 2.4)
    def lens(b, at): pole(b, at, 5, C('#6a4a30'), lambda q, e: (SC.torus(q, (e[0], e[1], e[2] - 1.8), 2.0, 0.35, Me('#d8b850'), axis='y', k=6, n=18, name='ring'), box(q, (e[0], e[1], e[2] - 1.8), (3.0, 0.12, 3.0), C('#d8f4ff', plain=True), 'glass')))
    held(h, r, 'r', lens)
    return r


@recipe
def shiori():
    # 紫織: waist-long pale wisteria hair, obsidian eyes, a kimono from ink to wisteria, a white camellia in her obi
    r, h = folk('shiori', 'woman', '#f8e6de', C('#2c2440', accent='#b8a0e0', trim=1, pattern='kimono'), C('#4a3a70'), C('#f4f0f6'), C('#2c2440'), C('#2c2440', accent='#b8a0e0', trim=2), '#b8a0e0', boots_h=2)
    h.robe(C('#6a5498', accent='#e0d0ff', trim=3, pattern='kimono'), flare=1.2, split=False); h.obi(C('#e8dcf4', accent='#6a5498', pattern='band')); h.kimono_sleeves(C('#4a3a70', accent='#d0c0f0', trim=2, pattern='kimono'), drop=9)
    h.head_cube({'iris': '#26222e', 'iris2': '#6a6078', 'mouth': 'flat'}); h.hair('#d4c4ec', style='very_long', length=17)
    flower(h.torso, (1.2, h.waist_y - 0.8, -3.2), 0.95, '#ffffff'); flower(h.head, (4.2, h.head_top + 1.2, -3.4), 0.8, '#c8a8f0')
    def stem(b, at): pole(b, at, 9, C('#5a4a3a'), lambda q, e: (flower(q, (e[0], e[1], e[2]), 1.0, '#ff9ac0'), flower(q, (e[0] + 1.2, e[1] - 1, e[2] + 2.4), 0.8, '#ffd0e0'), flower(q, (e[0] - 1.0, e[1] - 0.6, e[2] + 4), 0.7, '#ffffff')))
    held(h, r, 'r', stem)
    return r


@recipe
def sephilia():
    # セフィリア・アルボルム: ultramarine hair with green tips, yellow-green eyes, brown skin, gold-green leaf veins, a pale teal robe
    r, h = folk('sephilia', 'woman', '#8a5a3c', C('#a8dcd0', accent='#c8d850', trim=1, pattern='leaf'), C('#7abcb0'), C('#8a5a3c'), C('#4a6a4a'), C('#a8dcd0', accent='#c8d850', trim=2, pattern='leaf'), '#c8d850')
    h.robe(C('#a8dcd0', accent='#c8d850', trim=3, pattern='leaf'), flare=2.0, split=True); h.belt(C('#4a6a4a'), buckle=Me('#c8d850'))
    h.head_cube({'iris': '#c8e040', 'iris2': '#f4ffa0', 'mouth': 'smile', 'glow_eyes': True}); h.hair('#2a3aa0', style='very_long', length=16, tip='#5ac060'); h.wreath(C('#6ab04a'), blossoms=('#f0f0a0',))
    def staff(b, at): pole(b, at, 17, C('#7a5a34'), lambda q, e: (TK.sphere(q, e, 1.4, C('#b0ff8a', plain=True), 'bud'), [SC.sweep(q, [e, (e[0] + math.cos(a) * 3.4, e[1] + math.sin(a) * 3.4, e[2] - 2)], lambda t: 0.8 * (1 - t), 0.2, C('#5ac060', plain=True), k=4, name='leaf', info={'hem': False}) for a in (0, 1.26, 2.5, 3.77, 5.0)]))
    held(h, r, 'r', staff)
    return r


@recipe
def sakuma():
    # 朔馬: a mushroom farmer near forty, short and stout; grey-brown short hair, a beard, work clothes, a dark apron, a harvest basket
    r, h = folk('sakuma', 'man', '#d8a884', C('#7a6a54', accent='#4a3e30', seam=True), C('#4a4238'), C('#4a4238'), C('#3a2e24'), C('#7a6a54', accent='#4a3e30', trim=1), '#a88a5a', boots_h=6)
    apron(r, h, C('#3a3630', accent='#5a5248', seam=True), 8); h.belt(C('#4a3424'), buckle=Me('#a89060'))
    h.head_cube({'iris': '#6a5a40', 'mouth': 'smile'}); h.hair('#7a6e60', style='short', length=4, side_locks=False)
    box(h.head, (0, h.head_top + 7.6, -h.hs / 2 - 0.3), (6.4, 2.6, 0.9), C('#7a6e60'), 'beard'); box(h.head, (0, h.head_top + 5.5, -h.hs / 2 - 0.35), (4.2, 0.8, 0.5), C('#6a5e50'), 'moustache')
    b = r.bone('backpack', h.torso, (0, h.top + 4, 2.4)); box(b, (0, h.top + 5, 4.6), (7, 7, 4.2), C('#a8854e', accent='#7a5e34', pattern='band'), 'basket')
    for x, z, c, s in ((-2, 4, '#c84a3a', 1.6), (1.6, 5, '#d8c8a0', 1.8), (0, 3.4, '#8a5a3a', 1.4)): box(b, (x, h.top + 0.8, z), (0.9, 2, 0.9), C('#f0e8d8'), 'stalk'); TK.sphere(b, (x, h.top - 0.4, z), s, C(c, accent='#f8f0e0', pattern='dots'), 'cap')
    return r


def shroom(b, c, s, col, stalk='#f0e8dc'):
    box(b, (c[0], c[1] + s * 0.7, c[2]), (s * 0.55, s * 1.3, s * 0.55), C(stalk, plain=True), 'stalk'); TK.sphere(b, c, s, C(col, accent='#ffffff', pattern='dots'), 'cap')


@recipe
def serephia():
    # セレフィア・ミコリス: grey-blue hair, ivory skin, violet eyes, small mushrooms at the neck and shoulders, grey lab clothes, a navy robe
    r, h = folk('serephia', 'woman', '#f6ead8', C('#8a8e9a', accent='#d8d8e8', trim=1), C('#5a5e6a'), C('#5a5e6a'), C('#3a3a48'), C('#8a8e9a', accent='#d8d8e8', trim=2), '#a88ad8')
    h.robe(C('#2a3458', accent='#a88ad8', trim=2), length=14, flare=1.5, split=True); h.hood(C('#2a3458', accent='#a88ad8', trim=1)) if False else None
    h.head_cube({'iris': '#8a5ad8', 'iris2': '#d8c0ff', 'mouth': 'flat'}); h.hair('#8a9cb8', style='long', length=13, tip='#c0c8dc')
    for x, y, z, s, c in ((-4.4, h.top - 0.4, 0, 1.1, '#b8a0f0'), (-5.2, h.top + 0.6, 1.2, 0.8, '#e0d0ff'), (4.6, h.top - 0.2, 0.4, 1.0, '#a0c8f0'), (1.6, h.top - 0.6, -1.6, 0.6, '#f0c0e0'), (5.2, h.top + 0.8, -0.8, 0.7, '#d0f0e0')): shroom(h.torso, (x, y, z), s, c)
    def dish(b, at): SC.torus(b, (at[0], at[1] - 0.4, at[2] - 1.6), 1.9, 0.3, C('#d8f0f8', plain=True), axis='y', k=5, n=16, name='dish'); shroom(b, (at[0], at[1] - 1.4, at[2] - 1.6), 0.9, '#a88ad8')
    held(h, r, 'l', dish)
    return r


@recipe
def orvio():
    # オルヴィオ・ミコゲネス: a young man, black-indigo hair with a green sheen, pale gold eyes, grey-brown skin, a blue-grey robe, a crystal of spores
    r, h = folk('orvio', 'man', '#b09a88', C('#5a6a80', accent='#a0d0b0', trim=1), C('#3a4454'), C('#3a4454'), C('#2a2e38'), C('#5a6a80', accent='#a0d0b0', trim=2), '#a0e0b0')
    h.robe(C('#5a6a80', accent='#a0d0b0', trim=3), flare=1.8, split=True); h.shoulder_pads(C('#4a5a6a', accent='#a0d0b0', trim=1), 2.6)
    h.head_cube({'iris': '#e8d890', 'iris2': '#fff8d0', 'mouth': 'flat', 'glow_eyes': True}); h.hair('#1a2038', style='long', length=9, tip='#2a6a54', side_locks=True)
    b = r.bone('spore', h.torso, (6, h.top - 3, -3), anim='float', amp=0.5, speed=0.05); TK.crystal(b, (6.5, h.top - 3, -3), 1.7, C('#a0ffc0', accent='#f0fff4', plain=True), 2.2); [TK.sphere(b, (6.5 + math.cos(a) * 3, h.top - 3 + math.sin(a * 2) * 1.6, -3 + math.sin(a) * 3), 0.35, C('#e0ffd0', plain=True), 'spore') for a in (0, 1, 2, 3, 4, 5, 6)]
    shroom(h.torso, (-4.8, h.top - 0.6, 0.4), 1.3, '#4a8a7a')
    return r


@recipe
def phronophoros():
    # フロノホロス: androgynous, 15–16; pale silver-blue long hair, ultramarine eyes with gold rings, navy and silver clothes with star charts, transparent halos
    n = '#1c2650'
    r, h = folk('phronophoros', 'youth', '#f4e8e4', C(n, accent='#d0dcf4', trim=1, pattern='stars'), C(n), C('#d8e0f0'), C('#2a3468', accent='#d0dcf4', trim=1), C(n, accent='#d0dcf4', trim=2, pattern='stars'), '#e8cc6a')
    h.robe(C(n, accent='#d0dcf4', trim=3, pattern='stars'), flare=1.8, split=True); h.cape(C('#8a9ccc', accent='#e8ecf8', trim=1, pattern='stars'), length=14)
    h.head_cube({'iris': '#2a4ae0', 'iris2': '#f0d060', 'mouth': 'flat', 'glow_eyes': True}); h.hair('#c4d4ec', style='very_long', length=18, tip='#f0f4ff')
    h.halo(C('#d8e8ff', plain=True), radius=5.6, tilt=0.3, speed=0.03); h.halo(C('#f0d880', plain=True), radius=7.4, tilt=-0.35, speed=-0.02, name='halo2')
    orbiters(r, h.torso, (0, h.top + 4, 0), Me('#e8cc6a'), count=3, radius=8, speed=0.04, name='hours', shapes=[(1.6, 1.6, 0.3)])
    return r


@recipe
def axiom():
    # アクシオム: a boy; dark silver hair with a violet sheen, silver-blue eyes, navy-black lab clothes written over with formulae
    k = '#1c2030'
    r, h = folk('axiom', 'child', '#f2e2da', C(k, accent='#a8c8f0', pattern='marks'), C(k), C(k), C('#2a2e40'), C(k, accent='#a8c8f0', trim=2, pattern='marks'), '#a8c8f0')
    h.robe(C('#262b40', accent='#a8c8f0', trim=2, pattern='marks'), length=12, flare=1.3, split=True)
    h.head_cube({'iris': '#a8c8f0', 'iris2': '#f0f8ff', 'mouth': 'flat', 'glow_eyes': True}); h.hair('#6a6e84', style='short', length=6, tip='#9a86c0'); spectacles(h, '#c8d0e0')
    orbiters(r, h.torso, (0, h.top + 2, 0), C('#d8ecff', accent='#5a8ae0', pattern='marks'), count=5, radius=8, speed=0.05, name='figures', shapes=[(2.4, 2.4, 0.3), (1.6, 1.6, 1.6), (3.0, 1.2, 0.3)])
    return r


@recipe
def mangan():
    # 万願幻祈姫命: a goddess of dreams, about 15; cherry, sky, violet and platinum in her hair, violet eyes, white iridescent robes, halos and crystals
    r, h = folk('mangan', 'youth', '#fdeae6', C('#fffafc', accent='#e8b8f0', trim=1), C('#fff4fa'), C('#fdeae6'), C('#f0e0ff', accent='#b8d8ff', trim=1), C('#fffafc', accent='#b8d8ff', trim=2), '#e8b8f0', boots_h=2)
    h.robe(C('#fffafc', accent='#e8b8f0', trim=3, pattern='stars'), flare=2.8, split=False); h.kimono_sleeves(C('#fbf4ff', accent='#a8d8ff', trim=2, pattern='stars'), drop=9); h.obi(C('#ffd0e4', accent='#b8d8ff', pattern='band'))
    h.head_cube({'iris': '#b06af0', 'iris2': '#ffc0f0', 'style': 'big', 'mouth': 'smile', 'blush': True, 'glow_eyes': True}); h.hair('#ffc4da', style='very_long', length=20, tip='#a8d0ff', ahoge=True)
    h.halo(C('#ffe8a8', plain=True), radius=5.4, speed=0.02); h.halo(C('#c8b0ff', plain=True), radius=7.6, tilt=-0.3, speed=-0.015, name='halo2')
    orbiters(r, h.torso, (0, h.top + 2, 0), [C('#ffc4da', plain=True), C('#a8d0ff', plain=True), C('#d8b8ff', plain=True), C('#fff0c0', plain=True)], count=8, radius=9, speed=0.03, name='wishes', shapes=[(1.2, 2.4, 1.2)])
    flower(h.head, (4.4, h.head_top + 1.0, -3.2), 1.0, '#ffffff')
    return r


@recipe
def verinoea():
    # ヴェリノエア・アルケシア: the empress of machines' minds; waist-long raven hair, amber eyes, a navy-white gown with a star map in gold
    n = '#1a2246'
    r, h = folk('verinoea', 'woman', '#f6e4da', C(n, accent='#e0b84a', trim=1, pattern='stars'), C(n), C('#f4f4fa'), C(n, accent='#e0b84a', trim=1), C('#f6f6fc', accent='#e0b84a', trim=2), '#e0b84a')
    h.robe(C('#f6f6fc', accent='#e0b84a', trim=3, pattern='stars'), flare=2.4, split=True); h.skirt(C(n, accent='#e0b84a', trim=3, pattern='stars'), length=14, flare=2.0); h.shoulder_pads(C(n, accent='#e0b84a', trim=1), 2.8); h.stole(C(n, accent='#e0b84a', trim=1))
    h.head_cube({'iris': '#f0a830', 'iris2': '#ffe090', 'mouth': 'smile', 'glow_eyes': True}); h.hair('#15141c', style='very_long', length=17); h.crown(Me('#e0b84a'), gems=M('gem', '#5ad0ff'), spikes=7, height=1.4, tall=2.6)
    b = r.bone('screens', h.torso, (0, h.top + 2, 0), anim='spin', speed=0.012)
    for i in range(5): a = i * math.tau / 5; box(b, (math.sin(a) * 9, h.top + 2 + (i % 2) * 3, math.cos(a) * 9), (3.4, 2.4, 0.2) if abs(math.cos(a)) > 0.6 else (0.2, 2.4, 3.4), C('#7ad8ff', accent='#ffffff', pattern='marks'), 'screen')
    return r


@recipe
def metsuen():
    # 滅焉媛命: a goddess of endings, about 13; pale ash-silver hair, crimson eyes ringed black and silver, black and white robes, a small white flower, six wings from white to black, a halo
    r, h = folk('metsuen', 'youth', '#f6e8e6', C('#1a181e', accent='#e8e4ec', trim=1), C('#f4f2f6'), C('#f4f2f6'), C('#1a181e'), C('#1a181e', accent='#e8e4ec', trim=2), '#d8d8e4', boots_h=2)
    h.robe(C('#f4f2f6', accent='#1a181e', trim=3), flare=2.2, split=False); h.kimono_sleeves(C('#1a181e', accent='#e8e4ec', trim=2), drop=8); h.obi(C('#8a1a2a', accent='#e8e4ec', pattern='band'))
    h.head_cube({'iris': '#d82a3a', 'iris2': '#1a181e', 'style': 'big', 'mouth': 'flat', 'glow_eyes': True}); h.hair('#d6d4da', style='very_long', length=18, tip='#a8a4b0'); flower(h.head, (4.2, h.head_top + 1.4, -3.2), 0.85, '#ffffff'); h.halo(C('#e8e4ec', plain=True), radius=5.2, speed=0.01)
    for s in (-1, 1):
        for k in range(3):
            w = r.bone('wing_%s%d' % ('r' if s < 0 else 'l', k), h.torso, (s, h.top + 3, 2.2), anim='wing_r' if s < 0 else 'wing_l', amp=0.2, speed=0.05 + k * 0.01)
            for q in range(5):
                a = math.radians(-52 + k * 42 + q * 8); L = 14 - k * 2 - q * 1.4; c = ('#f4f2f6', '#8a8694', '#1a181e')[k]
                SC.sweep(w, [(s * 1.4, h.top + 3 + k, 2.6), (s * (2 + L * math.cos(a)), h.top + 3 + k + L * math.sin(a), 4 + k * 0.6)], lambda t: 1.0 * (1 - 0.6 * t), 0.16, C(c, accent='#c8c4d0', plain=True), k=4, caps=('flat', 'point'), name='feather', info={'hem': False})
    return r


# ================================================================================================ and others
@recipe
def mirei():
    # ミレイ: the guild's desk; brown bob, round glasses, a green vest and a badge
    r, h = folk('mirei', 'woman', '#f4dccc', C('#f4f0e6', accent='#2f6a4a', trim=1), C('#3a3240'), C('#2a2630'), C('#4a3024'), C('#f4f0e6', accent='#2f6a4a', trim=2), '#d8b050', collar=C('#c84a3a'))
    h.jacket(C('#2f6a4a', accent='#d8b050')); h.skirt(C('#3a3240', accent='#d8b050', trim=1), length=8, flare=0.8); h.head_cube({'iris': '#6a4a30', 'iris2': '#c8a070', 'style': 'big', 'mouth': 'smile', 'blush': True}); h.hair('#7a5236', style='bob', length=7, ahoge=True); spectacles(h, '#c8a050')
    TK.star_plate(h.torso, (1.9, h.top + 3, -2.9), 0.9, Me('#f0c850'))
    held(h, r, 'l', lambda b, at: box(b, (at[0], at[1] - 0.6, at[2] - 1.8), (4.4, 0.4, 5.4), C('#f0e4c4', accent='#5a4a3a', pattern='marks'), 'board'))
    return r


@recipe
def gozo():
    # 豪蔵: the master of the arena; a great scarred man, a shaved head, a red sash, a champion's belt
    r, h = folk('gozo', 'man', '#c08a64', C('#c08a64', plain=True) if False else C('#8a2a24', accent='#e0b040', trim=2), C('#3a2a22'), C('#3a2a22'), C('#5a3a24', accent='#e0b040', trim=1), M('skin', '#c08a64'), '#e0b040', hands=C('#5a3a24'), boots_h=6)
    h.belt(C('#e0b040'), buckle=Me('#ffe08a')); h.shoulder_pads(Me('#8a8e98', accent='#e0b040', pattern='band'), 3.6); h.cape(C('#8a2a24', accent='#e0b040', trim=2), length=16)
    h.head_cube({'iris': '#4a3020', 'mouth': 'grin'}); h.hair('#2a221e', style='short', length=2, side_locks=False, bangs='slick'); box(h.head, (-1.8, h.head_top + 4.4, -h.hs / 2 - 0.4), (0.35, 3.2, 0.15), C('#e0a890', plain=True), 'scar'); box(h.head, (0, h.head_top + 7.6, -h.hs / 2 - 0.3), (3.4, 1.8, 0.8), C('#2a221e'), 'beard')
    return r


@recipe
def noel():
    # ノエル: a bard; a feathered cap, blond hair tied back, a lute
    r, h = folk('noel', 'youth', '#f6dcc8', C('#3a5aa0', accent='#f0d070', trim=1), C('#f0e8d8'), C('#8a3a4a'), C('#5a3a24'), C('#f0e8d8', accent='#3a5aa0', trim=2), '#f0d070')
    h.cape(C('#8a3a4a', accent='#f0d070', trim=2), length=10); h.puff_sleeves(C('#3a5aa0', accent='#f0d070')); h.belt(C('#5a3a24'), buckle=Me('#f0d070')); h.head_cube({'iris': '#4a90e0', 'mouth': 'smile'}); h.hair('#ecd08a', style='long', length=10, ponytail=True)
    b, y = hat(r, h, 0.8, 2.0, C('#8a3a4a'), C('#f0d070')); SC.sweep(b, [(3.6, y - 1, 0), (5.4, y - 5, 2), (5.0, y - 8, 5)], lambda t: 0.9 * math.sin(math.pi * min(1, t * 0.8 + 0.2)), 0.15, C('#ffffff', plain=True), k=5, name='feather', info={'hem': False})
    held(h, r, 'l', lambda b, at: (TK.sphere(b, (at[0], at[1], at[2] - 1), 2.4, C('#b87a3a', accent='#7a4a20', pattern='band'), 'lute'), pole(b, (at[0], at[1], at[2] - 3), 9, C('#6a4020'), lambda q, e: box(q, e, (1.4, 0.8, 1.6), C('#3a2414'), 'pegs')), box(b, (at[0], at[1] - 2.3, at[2] - 1), (1.0, 0.1, 1.0), C('#241408', plain=True), 'hole')))
    return r


@recipe
def togo():
    # 藤吾: the master carpenter; a twisted headband, a happi, a saw and a rule
    r, h = folk('togo', 'man', '#cf9a70', C('#2a4a8a', accent='#f0f0f4', trim=2, pattern='marks'), C('#e8e0d0'), C('#3a4660'), C('#e8e0d0', accent='#3a4660', trim=1), C('#2a4a8a', accent='#f0f0f4', trim=2), '#f0f0f4', boots_h=3)
    h.coat_tails(C('#2a4a8a', accent='#f0f0f4', trim=2), length=7); h.obi(C('#c83a34')); h.head_cube({'iris': '#4a3a2a', 'mouth': 'grin'}); h.hair('#3a3432', style='short', length=4, side_locks=False)
    b = r.bone('band', h.head, (0, h.head_top + 2, 0)); SC.torus(b, (0, h.head_top + 1.6, 0), h.hs / 2 + 1.0, 0.6, C('#f4f4f8', accent='#c83a34', pattern='band'), axis='y', k=6, n=20, name='hachimaki'); box(h.head, (3.2, h.head_top + 3.0, -h.hs / 2 - 0.2), (0.4, 0.4, 3.0), C('#e0b050'), 'pencil')
    held(h, r, 'r', lambda b, at: (box(b, (at[0], at[1], at[2] - 6), (0.3, 3.2, 8), Me('#d0d6e0', accent='#8a8e98', pattern='band'), 'saw'), box(b, (at[0], at[1], at[2]), (0.9, 1.6, 4), C('#8a5a30'), 'grip')))
    return r


@recipe
def tomari():
    # トマリ: the innkeeper; a full matron, hair in a bun, a white apron, a tray
    r, h = folk('tomari', 'woman', '#f0ccb0', C('#a8503a', accent='#f4e8d0', trim=1), C('#6a3a2c'), C('#6a3a2c'), C('#4a3024'), C('#a8503a', accent='#f4e8d0', trim=2), '#f4e8d0')
    h.skirt(C('#8a4030', accent='#f4e8d0', trim=2), length=13, flare=1.8, layers=2); apron(r, h, C('#fbf7ee', accent='#e8c8c0', trim=1), 9); h.head_cube({'iris': '#7a5030', 'mouth': 'smile', 'blush': True}); h.hair('#a86a3a', style='short', length=5); TK.sphere(h.head, (0, h.head_top - 1.2, 3.0), 2.4, C('#a86a3a'), 'bun'); h.puff_sleeves(C('#fbf7ee'))
    held(h, r, 'l', lambda b, at: (box(b, (at[0], at[1] - 0.8, at[2] - 2), (6, 0.5, 5), C('#a87a44'), 'tray'), box(b, (at[0] - 1.4, at[1] - 2.2, at[2] - 2), (1.6, 2.4, 1.6), C('#d8b070', accent='#fff8e8', trim=1), 'mug'), TK.sphere(b, (at[0] + 1.4, at[1] - 1.6, at[2] - 2), 1.1, C('#d89a50'), 'loaf')))
    return r


@recipe
def kinsei():
    # 金成: the money changer; a thin man, slick hair, a purple coat, a monocle, a purse and scales
    r, h = folk('kinsei', 'man', '#ecd0b8', C('#4a2a5a', accent='#e8c050', trim=2), C('#2a2230'), C('#2a2230'), C('#1c1820'), C('#4a2a5a', accent='#e8c050', trim=2), '#e8c050', collar=C('#f4f0f8'))
    h.jacket(C('#4a2a5a', accent='#e8c050')); h.coat_tails(C('#4a2a5a', accent='#e8c050', trim=2), length=11); h.head_cube({'iris': '#c8902a', 'mouth': 'smirk'}); h.hair('#2a2430', style='short', length=4, side_locks=False, bangs='slick')
    for dx, dy, w, t in ((0, -1.1, 2.4, 0.25), (0, 1.1, 2.4, 0.25), (-1.1, 0, 0.25, 2.2), (1.1, 0, 0.25, 2.2), (1.1, 2.6, 0.2, 3.0)): box(h.head, (1.9 + dx, h.head_top + 5.0 + dy, -h.hs / 2 - 0.5), (w, t, 0.25), Me('#e8c050'), 'monocle')
    hat(r, h, 1.0, 4.4, C('#2a2230'), C('#e8c050'))
    held(h, r, 'r', lambda b, at: (pole(b, at, 5, Me('#e8c050')), SC.sweep(b, [(at[0] - 3, at[1], at[2] - 3), (at[0] + 3, at[1], at[2] - 3)], 0.25, 0.25, Me('#e8c050'), k=5, name='beam', info={'hem': False}), [box(b, (at[0] + s * 3, at[1] + 2.4, at[2] - 3), (2.2, 0.5, 2.2), Me('#f0d070'), 'pan') for s in (-1, 1)]))
    return r


@recipe
def lunaria():
    # ルナリア: she reads the stars; a violet hood sewn with stars, a veil, a crystal ball
    r, h = folk('lunaria', 'woman', '#ecd2c4', C('#2e2458', accent='#e8d890', trim=1, pattern='stars'), C('#2e2458'), C('#3a2e6a'), C('#241c44'), C('#2e2458', accent='#e8d890', trim=2, pattern='stars'), '#e8d890')
    h.robe(C('#2e2458', accent='#e8d890', trim=3, pattern='stars'), flare=2.0, split=False); h.head_cube({'iris': '#c8a0ff', 'iris2': '#fff0c0', 'style': 'sleepy', 'mouth': 'smile', 'glow_eyes': True}); h.hair('#4a3a7a', style='long', length=13, tip='#a890e0'); h.hood(C('#3a2e6a', accent='#e8d890', trim=1), trim=C('#e8d890')); h.stole(C('#6a5aa8', accent='#e8d890', trim=1))
    b = r.bone('orb', h.torso, (0, h.top + 6, -5), anim='float', amp=0.4, speed=0.04); TK.sphere(b, (0, h.top + 6, -5.4), 1.9, C('#c8e0ff', accent='#ffffff', plain=True), 'ball'); SC.torus(b, (0, h.top + 7.9, -5.4), 1.4, 0.35, Me('#e8d890'), axis='y', k=6, n=14, name='stand')
    return r


@recipe
def iroha():
    # 彩羽: a painter; a beret, paint on everything, a palette and a brush as long as she is
    r, h = folk('iroha', 'youth', '#f8e0d0', C('#f8f4ec', accent='#e05a8a', pattern='dots'), C('#4a6a9a'), C('#4a6a9a'), C('#8a5a3a'), C('#f8f4ec', accent='#5ab0e0', pattern='dots'), '#e05a8a')
    apron(r, h, C('#e8dcc0', accent='#5ac08a', pattern='dots'), 8); h.head_cube({'iris': '#5ac0a0', 'iris2': '#ffb0d0', 'style': 'big', 'mouth': 'grin', 'blush': True}); h.hair('#f0a060', style='bob', length=8, tip='#5ab0e0', twin=True)
    b = r.bone('beret', h.head, (0, h.head_top, 0)); SC.crbox(b, (0.8, h.head_top - 0.8, 0.4), (h.hs + 2.4, 1.8, h.hs + 2.0), C('#c83a4a'), radius=0.7, name='beret'); TK.sphere(b, (0.8, h.head_top - 2.0, 0.4), 0.5, C('#c83a4a'), 'tip')
    held(h, r, 'r', lambda b, at: pole(b, at, 16, C('#c89050'), lambda q, e: (box(q, (e[0], e[1], e[2] - 0.6), (1.4, 1.4, 1.4), Me('#d0d6e0'), 'ferrule'), SC.sweep(q, [(e[0], e[1], e[2] - 1.2), (e[0], e[1], e[2] - 5)], lambda t: 1.0 * (1 - t * 0.8), None, C('#e05a8a', plain=True), k=6, name='bristle', info={'hem': False}))))
    held(h, r, 'l', lambda b, at: (box(b, (at[0], at[1] - 0.8, at[2] - 2), (5.6, 0.5, 4.4), C('#c89a60'), 'palette'), [TK.sphere(b, (at[0] - 2 + i, at[1] - 1.2, at[2] - 3 + (i % 2) * 1.6), 0.5, C(c, plain=True), 'paint') for i, c in enumerate(('#e04a4a', '#f0c040', '#5ac06a', '#4a8ae0', '#a05ad0'))]))
    return r


@recipe
def homura():
    # ホムラ: the lamplighter's child; a cap, a scarf, a pole with a flame, a lantern at the back
    r, h = folk('homura', 'child', '#f0c8aa', C('#5a4a3a', accent='#f0a040', trim=1), C('#3a3430'), C('#3a3430'), C('#2a2420'), C('#5a4a3a', accent='#f0a040', trim=2), '#f0a040', boots_h=5)
    h.coat_tails(C('#5a4a3a', accent='#f0a040', trim=1), length=7); h.stole(C('#e06a2a', accent='#ffd070', trim=1)); h.head_cube({'iris': '#ff9a30', 'iris2': '#ffe08a', 'style': 'big', 'mouth': 'grin', 'blush': True}); h.hair('#c84a2a', style='short', length=5, tip='#ffb050', ahoge=True); hat(r, h, 0.7, 2.2, C('#3a3430'), C('#f0a040'))
    held(h, r, 'r', lambda b, at: pole(b, at, 19, C('#7a5a34'), lambda q, e: (TK.sphere(q, e, 0.9, C('#ff8a2a', plain=True), 'flame'), TK.sphere(q, (e[0], e[1], e[2] - 1), 0.6, C('#ffe890', plain=True), 'heart'))))
    b = r.bone('backpack', h.torso, (0, h.top + 4, 2.4)); box(b, (0, h.top + 5, 4), (4, 5, 3), Me('#6a5a44'), 'lamp'); box(b, (0, h.top + 5, 4), (3.2, 3.4, 3.2), C('#ffd880', plain=True), 'light')
    return r


@recipe
def genzo():
    # 源蔵: an old angler; a straw hat, a white beard, a rod and a creel
    r, h = folk('genzo', 'man', '#c89a74', C('#4a6a7a', accent='#e8e0c8', trim=1), C('#5a5444'), C('#5a5444'), C('#3a3a34'), C('#4a6a7a', accent='#e8e0c8', trim=2), '#e8e0c8', boots_h=7)
    h.coat_tails(C('#4a6a7a', accent='#e8e0c8', trim=1), length=6); h.belt(C('#6a5030')); h.head_cube({'iris': '#5a7a8a', 'mouth': 'smile'}); h.hair('#e8e8e8', style='short', length=5, side_locks=False)
    SC.sweep(h.head, [(0, h.head_top + 6.6, -h.hs / 2 - 0.2), (0, h.head_top + 11, -h.hs / 2 - 0.8), (0, h.head_top + 14, -h.hs / 2 + 0.2)], lambda t: 2.6 * (1 - 0.7 * t), 0.8, C('#f0f0f0'), k=6, name='beard', info={'hem': False}); hat(r, h, 3.4, 2.4, C('#d8ba70'), C('#5a7a8a'))
    held(h, r, 'r', lambda b, at: (pole(b, at, 20, C('#a8803a')), SC.sweep(b, [(at[0], at[1], at[2] - 12), (at[0], at[1] + 9, at[2] - 13)], 0.08, 0.08, C('#f4f4f4', plain=True), k=4, name='line', info={'hem': False}), TK.sphere(b, (at[0], at[1] + 9, at[2] - 13), 0.5, C('#e04040', plain=True), 'float')))
    box(h.hips, (3.8, h.waist_y + 2.4, 0.4), (2.4, 4, 3.4), C('#b08a4a', accent='#7a5e30', pattern='band'), 'creel')
    return r


@recipe
def mitsuba():
    # ミツバ: a beekeeper; a veiled hat, honey-gold hair, a smoker, bees about her
    r, h = folk('mitsuba', 'youth', '#f4d4b4', C('#fbf4e0', accent='#f0b030', trim=1), C('#e8dcc0'), C('#e8dcc0'), C('#6a4a2a'), C('#fbf4e0', accent='#f0b030', trim=2), '#f0b030', hands=C('#8a6a3a'))
    h.skirt(C('#f0b030', accent='#4a3420', trim=2, pattern='stripes'), length=8, flare=1.6); h.head_cube({'iris': '#e09a20', 'iris2': '#ffe070', 'style': 'big', 'mouth': 'smile', 'blush': True}); h.hair('#f0c050', style='long', length=11, twin=True); hat(r, h, 2.8, 2.6, C('#f4e4b0'), C('#f0b030'))
    b = r.bone('bees', h.torso, (0, h.top, 0), anim='spin', speed=0.06)
    for i in range(6): a = i * math.tau / 6; x, y, z = math.sin(a) * 8.5, h.top + math.sin(a * 2) * 3, math.cos(a) * 8.5; box(b, (x, y, z), (1.2, 1.0, 1.7), C('#f8c020', accent='#2a1c0a', pattern='stripes'), 'bee'); box(b, (x, y - 0.7, z), (1.9, 0.1, 0.8), C('#f0f8ff', plain=True), 'wing')
    held(h, r, 'l', lambda b, at: (box(b, (at[0], at[1] + 0.4, at[2] - 1.4), (2.4, 3, 2.4), Me('#b0b6c0'), 'can'), pole(b, (at[0], at[1] - 1.4, at[2] - 1.4), 4, Me('#8a8e98'))))
    return r


@recipe
def sawarabi():
    # 早蕨: a courier; light clothes, a wing-heeled shoe, a great letter bag, a ribbon
    r, h = folk('sawarabi', 'youth', '#f2d2b8', C('#3a8a7a', accent='#f4f0e0', trim=2), C('#f4f0e0'), C('#2a4a48'), C('#c85a3a', accent='#f4f0e0', trim=1), C('#f4f0e0', accent='#3a8a7a', trim=2), '#f0c050', boots_h=4)
    h.belt(C('#6a4a2a'), buckle=Me('#f0c050')); h.stole(C('#c85a3a', accent='#f4f0e0', trim=1)); h.head_cube({'iris': '#3ab0a0', 'mouth': 'grin'}); h.hair('#4a3a34', style='long', length=11, ponytail=True); hat(r, h, 0.7, 1.8, C('#3a8a7a'), C('#f0c050'))
    b = r.bone('bag', h.hips, (4, h.waist_y + 2, 1), anim='hair', amp=0.05, speed=0.08); box(b, (4.6, h.waist_y + 3, 1), (2.6, 5, 6), C('#a8703a', accent='#6a4020', trim=1), 'bag'); [box(b, (4.4, h.waist_y + 0.2, -0.8 + i * 1.4), (1.4, 1.6, 1.0), C('#fbf6e8', plain=True), 'letter') for i in range(3)]
    return r


@recipe
def clemens():
    # クレメンス: the cathedral's priest; white and gold vestments, silver hair, a censer
    r, h = folk('clemens', 'man', '#f0d8c8', C('#fbf8f0', accent='#d8b04a', trim=2, pattern='cross'), C('#fbf8f0'), C('#fbf8f0'), C('#3a3028'), C('#fbf8f0', accent='#d8b04a', trim=3), '#d8b04a')
    h.robe(C('#fbf8f0', accent='#d8b04a', trim=3, pattern='cross'), flare=1.8, split=False); h.stole(C('#7a2a4a', accent='#d8b04a', trim=2)); h.cape(C('#7a2a4a', accent='#d8b04a', trim=3, pattern='cross'), length=15); h.head_cube({'iris': '#8a9ab0', 'mouth': 'smile'}); h.hair('#d8d8e0', style='short', length=6)
    b, y = hat(r, h, 0, 3.0, C('#fbf8f0', accent='#d8b04a', trim=1), C('#d8b04a')); box(b, (0, y - 1.8, -h.hs / 2 - 0.6), (0.6, 2.4, 0.3), Me('#e8c050'), 'cross'); box(b, (0, y - 2.2, -h.hs / 2 - 0.6), (1.8, 0.6, 0.3), Me('#e8c050'), 'cross')
    held(h, r, 'r', lambda b, at: (SC.sweep(b, [at, (at[0], at[1] + 5, at[2])], 0.12, 0.12, Me('#e8c050'), k=4, name='chain', info={'hem': False}), TK.sphere(b, (at[0], at[1] + 6, at[2]), 1.4, Me('#e8c050', accent='#8a5a20', pattern='band'), 'censer')))
    return r


@recipe
def kuro():
    # クロウ: a dealer in old things; a black coat of feathers, a crow mask pushed up, a pack full of oddments
    k = '#1c1a22'
    r, h = folk('kuro', 'man', '#dcc0ac', C(k, accent='#6a5a8a', trim=1), C('#2a2630'), C('#2a2630'), C('#14121a'), C(k, accent='#6a5a8a', trim=2), '#c8a050')
    h.cape(C(k, accent='#3a3648', trim=2, pattern='chevron'), length=16); h.coat_tails(C(k, accent='#6a5a8a', trim=1), length=12); h.fur_collar(C('#26232e')); h.belt(C('#4a3424'), buckle=Me('#c8a050')); h.head_cube({'iris': '#b08a3a', 'mouth': 'smirk'}); h.hair('#24222c', style='short', length=6)
    b = r.bone('mask', h.head, (0, h.head_top, -3)); box(b, (0, h.head_top + 0.6, -h.hs / 2 - 0.8), (5, 2.2, 1.4), C('#e8e0d0'), 'mask'); SC.sweep(b, [(0, h.head_top + 0.8, -h.hs / 2 - 1.2), (0, h.head_top + 1.4, -h.hs / 2 - 5)], lambda t: 0.9 * (1 - 0.8 * t), None, C('#c8b890'), k=6, name='beak', info={'hem': False})
    p = r.bone('backpack', h.torso, (0, h.top + 4, 2.6)); box(p, (0, h.top + 4, 5), (8, 9, 4.6), C('#5a4430', accent='#c8a050', trim=1), 'pack'); TK.gear(p, (3, h.top - 1.4, 5), 1.6, Me('#c8a050')); box(p, (-2.4, h.top - 2, 5), (1.0, 5, 1.0), Me('#a8b0c0'), 'sword'); TK.sphere(p, (0.4, h.top - 1.2, 4.4), 1.2, C('#8ad0ff', plain=True), 'orb')
    return r
