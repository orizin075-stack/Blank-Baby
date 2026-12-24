"""houses_a.py (r113): the towns of the West, of Wa, of Hua, of the Sands and of the red earth."""
import math
from housekit import *  # noqa: F401,F403



def yellowroof(h, x0, z0, x1, z1, y, out, up, wall_under='red'):
    """A Hua roof of one storey: it sweeps, its corners fly up, brackets of blue and green under it."""
    g = h.g; o = out; yy = y
    for x in range(x0 - 1, x1 + 2):                                    # the brackets
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                k = x + z
                g.set(x, y - 1, z, ('warped_planks' if k % 2 else 'cyan_terracotta') if g.empty(x, y - 1, z) else g.get(x, y - 1, z))
    n = out + up
    for i in range(n + 1):
        o = out - i; l, r, t, b = x0 - o, x1 + o, z0 - o, z1 + o
        if l > r or t > b:
            break
        yy = y + (0, 1, 1, 2)[min(i, 3)] + max(0, i - 3)
        for x in range(l, r + 1):
            for z in range(t, b + 1):
                if x in (l, r) or z in (t, b):
                    f = 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'; cor = x in (l, r) and z in (t, b)
                    g.set(x, yy, z, SL(h.rb, 'top') if i == 0 else SL(h.rb) if i == 1 else h.roof if cor else stair(h.rs, f))
                    if yy > y and g.empty(x, yy - 1, z) and x0 <= x <= x1 and z0 <= z <= z1:
                        g.set(x, yy - 1, z, h.roof)
                    if i == 0:                                         # the edge climbs to its corners
                        near = min(min(x - l, r - x) if z in (t, b) else 99, min(z - t, b - z) if x in (l, r) else 99)
                        if near == 1:
                            g.set(x, yy + 1, z, SL(h.rb))
                        elif near == 0:
                            g.set(x, yy, z, AIR); g.set(x, yy + 1, z, h.roof if False else SL(h.rb, 'top')); g.set(x, yy + 1, z, stair(h.rs, {(1, 1): 'south', (0, 1): 'south', (1, 0): 'north', (0, 0): 'north'}[(int(x == l), int(z == t))], 'top'))
    return yy

def tileroof(h, x0, z0, x1, z1, y, out=2, up=2, close=False):
    """The eaves of a storey: a shallow roof all round, its edge a slab lower and its corners lifted, white under it."""
    g = h.g
    for o in range(out, -up, -1):
        yy = y + out - o if o < out else y
        l, r, t, b = x0 - o, x1 + o, z0 - o, z1 + o
        if l > r or t > b:
            break
        for x in range(l, r + 1):
            for z in range(t, b + 1):
                if x in (l, r) or z in (t, b):
                    f = 'east' if x == l else 'west' if x == r else 'south' if z == t else 'north'; cor = x in (l, r) and z in (t, b)
                    if o == out:
                        g.set(x, y, z, SL(h.rb, 'top') if not cor else h.roof)
                        if cor:
                            g.set(x, y + 1, z, SL(h.rb))
                    else:
                        g.set(x, yy, z, h.roof if cor else stair(h.rs, f))
                        if o > 0 and g.empty(x, yy - 1, z):
                            g.set(x, yy - 1, z, 'white_concrete' if o == 1 else SL('dark_oak_slab', 'top')) if o == 1 else None


def chidori(h, x, y, z, f, w, deep=3, gold=True, white='white_concrete'):
    """A gable that stands on the slope of a roof and looks out: the three-cornered kind."""
    g = h.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx)
    for k in range(0, deep + 1):
        for q in range(-w, w + 1):
            top = y + w - abs(q); a, b = x + sx * q - dx * k, z + sz * q - dz * k
            if k == 0 and abs(q) < w:
                for yy in range(y, top):
                    g.set(a + dx * 0, yy, b, white if (q or yy != y + 1) else 'dark_oak_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f if False else white)
            for kk in ((-1, 0) if k == 0 else (0,)):
                aa, bb = a - dx * kk * 1 + (0), b - dz * kk
                g.set(aa, top, bb, stair(h.rs, ({1: ('west', 'east'), 0: ('north', 'south')}[sx][1 if q < 0 else 0])) if q else h.roof)
                if q == 0:
                    g.set(aa, top + 1, bb, SL(h.rb))
    if gold:
        g.set(x + dx, y + w - 1, z + dz, 'gold_block')


def butts(b, xs, z):
    """The yard's targets."""
    for x in xs:
        b.g.set(x, 0, z, b.P['path']); b.g.set(x, 1, z, 'hay_block[axis=y]'); b.g.set(x, 2, z, 'target[power=0]')


def deck(b, C, y, r, hole=None, rail=True, z=None):
    """A tower's top for a gun or a watch."""
    pass


# =========================================================================================== the West: half timber
def west(P):
    out = []
    def T(b, win=(), stone=0, plaster=None):
        """Timber and plaster: posts at the third places, a sill, a head beam, windows where they are asked for."""
        g = b.g; pl = plaster or b.P['wall']
        def W(k, n, v, H, f, cor):
            if v <= stone:
                return b.P['trim'] if cor else b.base()
            if cor:
                return b.P['post']
            if v in (stone + 1, H) and stone == 0 or v == H:
                return b.P['beam']('x' if f in ('north', 'south') else 'z')
            m = k - n // 2
            if (f, m) in win or (None, m) in win:
                if v - stone in (2, 3) and v < H:
                    return b.P['glass']
            return b.P['post'] if m % 3 == 2 or m % 3 == 1 and False else pl
        return W
    def boxes(b, x, y, z, f):
        dx, dz = DIRS[f]; b.g.set(x + dx, y - 1, z + dz, '%s[facing=%s,half=top,open=false,powered=false,waterlogged=false]' % (b.P['trap'], f)); b.g.set(x + dx, y, z + dz, b.g.rng.choice(('potted_red_tulip', 'potted_azure_bluet', 'potted_dandelion', 'potted_cornflower')))
    # a cottage: low walls, a great steep roof that comes down over a lean-to
    b = Home('home_1', P, roof='spruce_planks', roofst='spruce_stairs', roofslab='spruce_slab'); g = b.g
    b.walls(10, 10, 17, 16, 0, 4, T(b, {('south', -3), ('west', 0), ('east', 0), ('north', 2)}, 1))
    b.h.gable(10, 10, 17, 16, 5, 'x', b.P['wall'], 2, 1, True); b.door(14, 1, 16)
    for z in (10, 11, 12, 13, 14):                                     # the lean-to with its wood
        g.set(9, 0, z, b.base()); g.set(9, 4, z, stair('spruce_stairs', 'east')); g.set(8, 0, z, b.base()); g.set(8, 3, z, stair('spruce_stairs', 'east'))
        g.set(9, 1, z, 'spruce_log[axis=x]') if z < 14 else None; g.set(9, 2, z, 'spruce_log[axis=x]') if z in (11, 12) else None
    for y in (1, 2):
        g.set(8, y, 10, b.P['fence']); g.set(8, y, 14, b.P['fence'])
    b.smoke(18, 12, 0, 13, ('cobblestone', 'stone_bricks', 'cobblestone')); boxes(b, 10, 2, 13, 'west'); boxes(b, 11, 2, 16, 'south'); b.p.torch(15, 3, 17, 'south'); out.append((b, b.fit(SETS['home_1'])))
    # a town house: its gable to the street, each floor out over the last
    b = Home('home_2', P, wall='yellow_terracotta'); g = b.g; b.P['wall'] = 'white_terracotta'
    b.walls(11, 10, 17, 18, 0, 4, T(b, {('north', 0), ('west', 0), ('east', 0), ('south', 2)}, 1)); b.walls(11, 10, 17, 19, 4, 8, T(b, {(None, 0), ('south', -2), ('south', 2)}), foot=0); b.walls(10, 10, 18, 20, 8, 12, T(b, {('south', -2), ('south', 2), ('south', 0), ('west', 0), ('east', 0)}), foot=0)
    for y, z in ((4, 19), (8, 20)):
        for x in range(10 if y == 8 else 11, 19 if y == 8 else 18):
            g.set(x, y, z, b.log('x')); g.set(x, y - 1, z, stair(b.P['st'], 'north', 'top')) if x % 2 else None
    for z in range(10, 21):
        g.set(10, 8, z, b.log('z')); g.set(18, 8, z, b.log('z'))
    b.h.gable(10, 10, 18, 20, 13, 'z', b.P['wall'], 2, 1); b.door(13, 1, 18); b.up(16, 11, 0, 4, 'south'); b.up(12, 11, 4, 8, 'south')
    for x in (12, 14, 16):
        boxes(b, x, 10, 20, 'south')
    b.smoke(19, 15, 0, 22, 'bricks'); b.sign(11, 6, 20, 'south', 'red_wool'); out.append((b, b.fit(SETS['home_2'])))
    # a farmstead: a long house and a cross wing with its own gable, a porch, a garden
    b = Home('home_3', P); g = b.g
    b.walls(10, 10, 22, 16, 0, 4, T(b, {('north', -3), ('north', 3), ('west', 0), ('east', 0), ('south', 3)}, 1)); b.walls(11, 13, 17, 20, 0, 4, T(b, {('west', 1), ('east', 2)}, 1), keep=True)
    b.clear(12, 1, 13, 16, 3, 17); b.walls(11, 10, 17, 21, 4, 8, T(b, {('south', -1), ('south', 1), ('west', -2), ('west', 2), ('north', 0)}), foot=0)
    b.h.gable(10, 10, 22, 16, 5, 'x', b.P['wall'], 1, 1); b.walls(11, 10, 17, 21, 4, 8, T(b, {('south', -1), ('south', 1), ('west', -2), ('west', 2), ('north', 0)}), foot=0); top = b.h.gable(11, 10, 17, 21, 9, 'z', b.P['wall'], 2, 1)
    for x in range(11, 18):
        g.set(x, 3, 21, stair(b.P['st'], 'north', 'top')) if x % 2 else None
    b.door(14, 1, 20); b.up(12, 11, 0, 4, 'south'); b.smoke(23, 13, 0, 13, 'bricks')
    for x in range(18, 24):
        for z in range(17, 22):
            g.set(x, 0, z, g.rng.choice(('grass_block[snowy=false]', 'farmland[moisture=7]')) if z > 17 else b.P['path'])
            if name(g.get(x, 0, z)) == 'farmland':
                g.set(x, 1, z, g.rng.choice(('carrots[age=5]', 'wheat[age=6]', 'potatoes[age=5]')))
    for x in range(18, 25):
        g.set(x, 0, 22, 'dirt'); g.set(x, 1, 22, b.P['fence'])
    for z in range(17, 22):
        g.set(24, 0, z, 'dirt'); g.set(24, 1, z, b.P['fence'])
    out.append((b, b.fit(SETS['home_3'])))
    # a barn with a roof that breaks halfway
    b = Home('store', P, wall='spruce_planks', roof='dark_oak_planks', roofst='dark_oak_stairs', roofslab='dark_oak_slab'); g = b.g
    b.walls(10, 10, 20, 21, 0, 4, T(b, {('west', -3), ('west', 3), ('east', -3), ('east', 3)}, 1))
    prof = (0, 2, 4, 5, 6, 6)                                          # height over the wall at each place from the edge
    for x in range(9, 22):
        d = min(x - 10, 20 - x); y = 5 + (prof[min(5, max(0, d))] if d >= 0 else -1); f = 'east' if x < 15 else 'west'
        for z in range(9, 23):
            if x == 15:
                g.set(x, y, z, 'dark_oak_planks'); g.set(x, y + 1, z, SL('dark_oak_slab'))
            else:
                g.set(x, y, z, stair('dark_oak_stairs', f)); 
                if d >= 0 and prof[min(5, d)] - (prof[d - 1] if d else -1) > 1:
                    g.set(x, y - 1, z, 'dark_oak_planks')
            if 10 <= z <= 21 and d >= 1:
                for v in range(5, y - (1 if x != 15 and prof[min(5, d)] - prof[d - 1] > 1 else 0)):
                    g.set(x, v, z, ('spruce_planks' if x % 3 else b.P['post']) if z in (10, 21) else AIR)
    for x in range(13, 18):
        for y in range(1, 5):
            g.set(x, y, 21, AIR if 13 < x < 17 and y < 4 else b.log('x') if y == 4 else b.log())
    for x in (14, 15, 16):
        g.set(x, 7, 21, 'spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]' if False else 'dark_oak_planks'); g.set(x, 8, 21, 'dark_oak_planks')
    g.set(15, 10, 22, b.P['fence']); g.set(15, 9, 22, 'chain[axis=y,waterlogged=false]'); g.set(15, 8, 22, 'hay_block[axis=y]')
    b.start = (15, 1, 20); b.keepoff |= {(x, 1, z) for x in (14, 15, 16) for z in (20, 19, 21)}; out.append((b, b.fit(SETS['store'])))
    # the smithy: stone, a chimney like a tower, an open hall before it
    b = Home('forge', P); g = b.g
    b.walls(10, 10, 21, 16, 0, 5, lambda k, n, v, H, f, cor: b.P['trim'] if cor or v == H else b.P['glass'] if v in (2, 3) and abs(k - n // 2) == 3 and f != 'south' else b.base()); b.h.gable(10, 10, 21, 16, 6, 'x', lambda y: b.base(), 1, 1)
    for x in range(10, 22):
        for z in range(17, 22):
            g.set(x, 0, z, b.base())
        for i, z in enumerate((21, 20, 19, 18)):
            g.set(x, 3 + (i + 1) // 2, z, SL('deepslate_tile_slab', 'top' if i % 2 == 0 else 'bottom'))
    for x in (10, 14, 17, 21):
        for y in (1, 2):
            g.set(x, y, 21, b.log())
        g.set(x, 3, 20, b.P['fence']) if False else None
    b.hole(16, 1, 16, w=2, h=3)
    for x in range(18, 21):
        for z in range(8, 11):
            for y in range(0, 12 if x == 19 and z == 9 else 9):
                g.set(x, y, z, 'bricks' if y > 3 else b.base())
    for y in range(9, 14):
        g.set(19, y, 9, 'bricks'); 
    g.set(19, 14, 9, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(19, 1, 10, 'blast_furnace[facing=south,lit=true]'); g.set(12, 1, 19, 'anvil[facing=north]'); g.set(19, 1, 20, 'grindstone[face=floor,facing=north]'); g.set(20, 1, 18, *BARREL); g.set(11, 3, 21, lantern(hanging=True)) if False else None
    g.set(16, 3, 20, lantern(hanging=True)) if is_open(g.get(16, 3, 20)) else None; out.append((b, b.fit(SETS['forge'], box=(11, 11, 20, 15))))
    # the inn: three gables to the street, a gallery, a sign
    b = Home('tavern', P); g = b.g
    b.walls(10, 10, 24, 18, 0, 4, T(b, {(None, -4), (None, 4), ('north', 0)}, 1)); b.walls(10, 9, 24, 19, 4, 8, T(b, {(None, -5), (None, 5), (None, 0), ('north', 3), ('north', -3)}), foot=0)
    for x in range(10, 25):
        for z in (9, 19):
            g.set(x, 4, z, b.log('x')); g.set(x, 3, z, stair(b.P['st'], 'south' if z == 9 else 'north', 'top')) if x % 3 == 1 else None
    b.h.gable(10, 9, 24, 19, 9, 'x', b.P['wall'], 1, 1)
    for cx in (12, 22):
        for z in range(15, 21):
            for q in range(-3, 4):
                y = 9 + 2 * (3 - abs(q)); 
                g.set(cx + q, y, z, stair(b.P['roofst'], 'east' if q < 0 else 'west') if q else b.P['roof']) if g.empty(cx + q, y, z) or z > 18 else None
                g.set(cx + q, y - 1, z, b.P['roof']) if q and (g.empty(cx + q, y - 1, z) or z > 18) and y > 9 else None
                if z == 19 and abs(q) < 3:
                    for v in range(9, y - 1 if q else y):
                        g.set(cx + q, v, z, b.P['glass'] if q == 0 and v in (10, 11) else b.P['post'] if abs(q) == 2 and False else b.P['wall'])
                if q == 0:
                    g.set(cx, y + 1, z, SL(b.P['roofslab']))
    b.door(17, 1, 18, two=True); b.up(23, 11, 0, 4, 'south'); b.smoke(9, 14, 0, 18, 'bricks'); b.sign(15, 3, 19, 'south', 'yellow_wool'); b.sign(20, 3, 19, 'south', 'yellow_wool') if False else None
    for x in range(12, 17):
        g.set(x, 1, 12, b.P['plank'] if x % 2 else 'barrel[facing=up,open=false]', None if x % 2 else {'id': 'minecraft:barrel'})
    b.tables(((13, 16), (21, 14), (21, 16)), 1); out.append((b, b.fit(SETS['tavern'])))
    # the soldiers' house: buttressed stone, a stair tower at its corner
    b = Home('barracks', P); g = b.g
    b.walls(10, 10, 26, 17, 0, 6, lambda k, n, v, H, f, cor: b.P['trim'] if cor or v == H else b.P['glass'] if v in (3, 4) and (k - n // 2) % 4 == 2 and 1 < k < n - 1 else b.base()); b.h.gable(10, 10, 26, 17, 7, 'x', lambda y: b.base(), 1, 1)
    for x in range(12, 26, 4):
        for z, f in ((9, 'south'), (18, 'north')):
            if x != 18:
                for y in (0, 1, 2, 3):
                    g.set(x - 0, y, z, b.base())
                g.set(x - 0, 4, z, stair(b.P['stonest'], f))
    b.h.round(27, 18, 2.2, 0, 13, (), False, 6, 2, None); b.h.cone(27, 18, 2.7, 14, 6); b.door(18, 1, 17, two=False); butts(b, (12, 15, 21), 22); g.set(18, 3, 18, 'stone_brick_stairs[facing=north,half=top,shape=straight,waterlogged=false]'); b.p.torch(17, 3, 18, 'south'); b.p.torch(19, 3, 18, 'south')
    for x in (16, 20):
        g.set(x, 5, 18, 'blue_wool'); g.set(x, 4, 18, 'blue_wool')
    out.append((b, b.fit(SETS['barracks'])))
    # the watch tower: round stone, a wooden hoarding, a hat
    b = Home('tower', P); g = b.g; C = 20
    b.h.round(C, C, 3.2, 0, 14, (7,), False, 7, 2, 'south')
    for x, z, d, a in cells(4.3, C, C):
        g.set(x, 14, z, stair('spruce_stairs', OPP[K.outward(x - C, z - C)], 'top') if d > 3.5 else g.get(x, 14, z)); g.set(x, 15, z, 'spruce_planks')
        if d > 3.4:
            for y in (16, 17, 18):
                g.set(x, y, z, b.log() if int(a / 45 + .5) * 45 % 90 == 45 and abs(a % 90 - 45) < 9 or y == 18 else 'spruce_planks' if y == 16 else AIR)
        else:
            for y in (16, 17, 18):
                g.set(x, y, z, AIR)
    b.h.cone(C, C, 4.6, 19, 9, (b.P['fence'], b.P['fence'], b.P['fence'])); b.h.flag(C, 31, C, 'blue_wool', 3, 2); b.door(C, 1, C + 3); b.up(C, C - 2, 0, 15, 'south'); g.set(C, 16, C - 2, AIR); g.set(C + 1, 18, C, lantern(hanging=True)); out.append((b, b.fit(SETS['tower'], False)))
    # the gate: two round towers, a passage with its portcullis
    b = Home('gate', P); g = b.g; C = 20
    for s in (-1, 1):
        b.h.round(C + s * 5, 20, 2.6, 0, 11, (6,), True, 6, 2, None); b.h.cone(C + s * 5, 20, 2.2, 12, 6)
        b.up(C + s * 4, 18, 0, 11, 'south') if False else None
    for x in range(C - 2, C + 3):
        for z in range(18, 23):
            g.set(x, 0, z, b.base())
            for y in range(1, 10):
                g.set(x, y, z, AIR if y < 5 or y == 5 and abs(x - C) < 2 or y > 7 else b.P['trim'] if y in (5, 7) else b.base())
            if z in (18, 22):
                g.set(x, 8, z, b.P['trim'] if x % 2 else SL(b.P['stoneslab'])); g.set(x, 9, z, SL(b.P['stoneslab'])) if x % 2 else None
        g.set(x, 5, 20, 'iron_bars') if abs(x - C) < 2 else None
    for s in (-1, 1):
        g.set(C + s * 2, 7, 23, 'blue_wool'); g.set(C + s * 2, 6, 23, 'blue_wool'); g.set(C + s * 2, 5, 23, 'white_wool'); g.set(C + s * 2, 3, 23, lantern()) if False else None
    out.append((b, []))
    # the gun's tower: a low round drum, its front open
    b = Home('bastion', P); out.append((b, bastion(b, 'round')))
    return out


def bastion(b, kind):
    """A gun's tower: the deck nine up, eleven across, open to the south; one climbs from the back. Its shape is the country's."""
    g, P = b.g, b.P; C = 20; h = b.h
    inside = {'round': lambda x, z, r: math.hypot(x, z) <= r + .3, 'square': lambda x, z, r: max(abs(x), abs(z)) <= r - (.4 if r > 4.4 else 0), 'eight': lambda x, z, r: max(abs(x), abs(z)) <= r and abs(x) + abs(z) <= r * 1.5 + .2,
              'point': lambda x, z, r: abs(x) <= r and -r <= z and z + abs(x) * .7 <= r + 1.2, 'star': lambda x, z, r: max(abs(x), abs(z)) <= r and (abs(x) + abs(z) <= r + 1.2 or min(abs(x), abs(z)) >= r - 1.2)}[kind]
    for y in range(0, 10):
        r = 5.4 - min(4, y) * .28
        for x in range(C - 6, C + 7):
            for z in range(C - 6, C + 7):
                if not inside(x - C, z - C, r):
                    continue
                shell = not inside(x - C, z - C, r - 2.0)
                g.set(x, y, z, P['trim'] if y in (1, 8) and not inside(x - C, z - C, r - 1) or y == 9 and not inside(x - C, z - C, r - 1) else b.base() if shell or y == 0 else P['stone'] if y == 9 else AIR)
    for x in range(C - 6, C + 7):                                      # a parapet behind, none before
        for z in range(C - 6, C + 2):
            if inside(x - C, z - C, 4.28) and not inside(x - C, z - C, 3.28) and (x, z) != (C, C - 4):
                g.set(x, 10, z, P['trim'] if (x + z) % 2 else P['stonewall'])
    z0 = min(z for (x, y, z), s in g.c.items() if x == C and y == 1 and s != 'minecraft:air')
    for z in range(z0, C - 1):
        for y in (1, 2):
            g.set(C, y, z, AIR)
    b.p.door(C, 1, z0 + 1, 'north'); b.start = (C, 1, C - 1); b.keepoff |= {(C, 1, C - 2), (C, 1, C - 1), (C - 2, 1, C - 1), (C - 1, 1, C - 1)}
    b.up(C - 2, C - 1, 0, 9, 'south') if is_open(g.get(C - 2, 1, C - 1)) else None
    left = b.fit([('barrel', 'low', 2)], False); g.set(C + 1, 8, C, lantern(P['lamp'], True))
    return left


# =========================================================================================== Wa
def wa(P):
    out = []; D = 'dark_oak_log[axis=y]'; Wt = 'white_concrete'
    def W(b, win=(), white=True):
        """Posts, boards below, plaster above, lattices."""
        def w(k, n, v, H, f, cor):
            m = k - n // 2
            if cor or m % 4 == 2:
                return D
            if v == H:
                return b.P['beam']('x' if f in ('north', 'south') else 'z')
            if ((f, m) in win or (None, m) in win) and v in (2, 3):
                return 'dark_oak_fence' if white else 'white_stained_glass_pane'
            return 'spruce_planks' if v == 1 or not white and v < 3 else Wt
        return w
    def roof(b, x0, z0, x1, z1, y, axis='x', out_=2, up=2):
        """The hip below, the gable above it."""
        tileroof(b.h, x0, z0, x1, z1, y, out_, up)
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                for v in range(y, y + up):
                    if is_open(b.g.get(x, v, z)):
                        b.g.set(x, v, z, AIR)
        b.h.gable(x0 + up, z0 + up, x1 - up, z1 - up, y + up + (1 if out_ > 1 else 0), axis, Wt, 1, 1 if axis else 0, False, window=False)
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                b.g.set(x, y - 1, z, 'spruce_planks') if is_open(b.g.get(x, y - 1, z)) and False else None
    def veranda(b, x0, x1, z, y=0, posts=()):
        for x in range(x0, x1 + 1):
            b.g.set(x, y, z, 'spruce_planks'); b.g.set(x, y, z + 1, 'spruce_planks')
    def base_(b, x0, z0, x1, z1):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                b.g.set(x, 0, z, b.base())
    # a thatched farmhouse: a roof higher than the house
    b = Home('home_1', P, roof='mud_bricks', roofst='mud_brick_stairs', roofslab='mud_brick_slab'); g = b.g
    base_(b, 10, 10, 18, 16); b.walls(10, 10, 18, 16, 0, 4, W(b, {('west', 0), ('east', 0), ('north', -3), ('north', 3), ('south', 3), ('south', -3)}, False)); b.h.hip(10, 10, 18, 16, 4, 1, 2); b.h.gable(12, 12, 16, 14, 8, 'x', 'spruce_planks', 1, 1, False, window=False)
    for x in range(10, 19, 2):
        g.set(x, 11, 13, b.log('z')) if False else None
    for x in (11, 13, 15, 17):
        g.set(x, 11, 13, 'dark_oak_fence') if False else None
    b.door(14, 1, 16); b.g.set(13, 1, 18, 'andesite_wall') if False else None
    for z in (11, 12):
        g.set(20, 0, z, 'dirt'); g.set(20, 1, z, 'spruce_log[axis=z]'); g.set(20, 2, z, 'spruce_log[axis=z]')
    out.append((b, b.fit(SETS['home_1'])))
    # a town house of two floors: lattice to the street, a low upper floor
    b = Home('home_2', P); g = b.g
    base_(b, 10, 10, 17, 19); b.walls(10, 10, 17, 19, 0, 4, W(b, {('west', 0), ('east', -1), ('east', 3), ('west', 3), ('north', 0)}))
    for x in range(11, 17):
        for y in (1, 2, 3):
            g.set(x, y, 19, 'dark_oak_fence' if x != 13 else AIR)
    tileroof(b.h, 10, 19, 17, 19, 4, 1, 0)
    for x in range(9, 19):
        g.set(x, 4, 20, stair(b.P['roofst'], 'north')); g.set(x, 3, 21, SL(b.P['roofslab'], 'top'))
    b.walls(10, 10, 17, 18, 4, 8, W(b, {('south', -2), ('south', -1), ('south', 0), ('south', 1), ('west', 0), ('east', 0), ('north', 0)}), foot=0); roof(b, 10, 10, 17, 18, 8, 'z', 2, 1); b.door(13, 1, 19); b.up(16, 11, 0, 4, 'south')
    g.set(16, 2, 21, 'blue_wool') if False else None
    for x in (11, 12, 14, 15, 16):                                     # the cloth over the door
        pass
    g.set(12, 3, 20, 'blue_wool'); g.set(14, 3, 20, 'blue_wool'); out.append((b, b.fit(SETS['home_2'])))
    # a house with a garden: two wings, a veranda, a pond, a pine, a wall with a little gate
    b = Home('home_3', P); g = b.g
    for x in range(9, 28):
        for z in range(9, 26):
            g.set(x, 0, z, 'gravel' if g.rng.random() < .55 else 'moss_block')
    base_(b, 10, 10, 24, 16); b.walls(10, 10, 24, 16, 0, 4, W(b, {('north', -5), ('north', 0), ('north', 5), ('west', 0), ('east', 0), ('south', 3), ('south', 4), ('south', 1)}, False)); b.walls(10, 14, 16, 21, 0, 4, W(b, {('west', 1), ('east', 2), ('south', 0)}, False), keep=True); b.clear(11, 1, 14, 15, 3, 17)
    roof(b, 10, 10, 24, 16, 4, 'x', 2, 2); tileroof(b.h, 10, 17, 16, 21, 4, 2, 1); b.h.gable(11, 13, 15, 20, 6, 'z', Wt, 1, 1, False, window=False); b.clear(11, 4, 11, 15, 5, 19) if False else None
    for x in range(17, 26):
        g.set(x, 0, 17, 'spruce_planks'); g.set(x, 0, 18, 'spruce_planks')
    b.door(18, 1, 16, step=False); b.door(12, 1, 21) if False else None
    for x, z, d, a in cells(2.1, 22, 22):
        g.set(x, 0, z, 'water[level=0]' if d < 1.8 else 'andesite')
    g.set(23, 1, 22, 'lily_pad'); g.set(19, 1, 23, 'andesite_wall'); g.set(19, 2, 23, 'polished_andesite'); g.set(19, 3, 23, lantern())
    for y in range(1, 5):
        g.set(25 - (y > 2), y, 20, 'spruce_log[axis=y]')
    for x0, y0, r in ((24, 5, 1.8), (26, 4, 1.2), (23, 3, 1.0)):
        for x, z, d, a in cells(r, x0, 20):
            g.set(x, y0, z, 'spruce_leaves[distance=1,persistent=true,waterlogged=false]') if is_open(g.get(x, y0, z)) and z > 18 else None
    for x in range(9, 28):
        for z in range(9, 26):
            if (x == 27 or z == 25 or x == 9 and z > 21) and not (z == 25 and 17 <= x <= 19):
                g.set(x, 0, z, 'stone'); g.set(x, 1, z, Wt if (x + z) % 4 else D); g.set(x, 2, z, SL(b.P['roofslab']))
    for x in (16, 20):
        for y in (1, 2, 3):
            g.set(x, y, 25, D)
    for x in range(15, 22):
        g.set(x, 4, 25, b.P['roof'] if 15 < x < 21 else SL(b.P['roofslab'], 'top')); g.set(x, 4, 24, stair(b.P['roofst'], 'south')); g.set(x, 4, 26, stair(b.P['roofst'], 'north')); g.set(x, 5, 25, SL(b.P['roofslab']))
    out.append((b, b.fit(SETS['home_3'])))
    # the storehouse: thick and white, a lattice of tiles below, one small window up high
    b = Home('store', P); g = b.g; base_(b, 10, 10, 18, 19)
    b.walls(10, 10, 18, 19, 0, 8, lambda k, n, v, H, f, cor: ('polished_andesite' if (k + v) % 2 else 'deepslate_tiles') if v < 4 else 'deepslate_tiles' if v == 4 else 'iron_bars' if v == 6 and k - n // 2 == 0 and f != 'south' else Wt); b.h.gable(10, 10, 18, 19, 9, 'z', Wt, 1, 1, False, window=False)
    for z in (9, 20):
        for x in (13, 14, 15):
            g.set(x, 10, z, b.P['roof'] if x == 14 else stair(b.P['roofst'], 'east' if x < 14 else 'west')) if False else None
    b.hole(14, 1, 19, w=2, h=3)
    for x in (12, 16):
        for y in range(1, 5):
            g.set(x, y, 20, D if y < 4 else b.P['roof'])
    for x in range(11, 18):
        g.set(x, 5, 20, stair(b.P['roofst'], 'north')); g.set(x, 4, 21, SL(b.P['roofslab'], 'top'))
    g.set(14, 7, 20, 'gold_block') if False else None; out.append((b, b.fit(SETS['store'])))
    # the swordsmith's: open to the front, its roof with a smoke lantern on the ridge
    b = Home('forge', P); g = b.g; base_(b, 10, 10, 22, 20); b.walls(10, 10, 22, 20, 0, 5, lambda k, n, v, H, f, cor: AIR if f == 'south' and not cor and k % 4 and v < H else W(b, {('west', 0), ('east', 0), ('north', 0), ('north', 5), ('north', -5)}, False)(k, n, v, H, f, cor))
    roof(b, 10, 10, 22, 20, 5, 'x', 2, 3)
    for x in range(14, 19):
        for z in range(13, 18):
            ed = x in (14, 18) or z in (13, 17); g.set(x, 11, z, b.P['roof']) if False else None
    tileroof(b.h, 14, 14, 18, 16, 14, 1, 1)
    b.h.gable(15, 14, 17, 16, 15, 'x', Wt, 1, 0, False, window=False)
    for x in range(14, 19):
        for z in (14, 16):
            for y in (12, 13):
                g.set(x, y, z, 'dark_oak_fence' if y == 13 or True else D)
    g.set(16, 15, 15, FIRE.replace('signal_fire=false', 'signal_fire=true')) if False else None
    b.start = (16, 1, 19); b.keepoff |= {(x, 1, 19) for x in range(11, 22)}
    for x in (15, 16, 17):
        for z in (12, 13):
            g.set(x, 1, z, 'bricks' if (x, z) != (16, 13) else 'blast_furnace[facing=south,lit=true]')
    g.set(16, 2, 12, FIRE); g.set(15, 2, 12, 'brick_wall'); g.set(17, 2, 12, 'brick_wall'); out.append((b, b.fit(SETS['forge'])))
    # the inn: two floors, a curved gable at the door, red lanterns
    b = Home('tavern', P); g = b.g; base_(b, 10, 10, 24, 20); b.walls(10, 10, 24, 20, 0, 4, W(b, {(None, -4), (None, 4), (None, -3), (None, 5), ('north', 0)})); tileroof(b.h, 10, 10, 24, 20, 4, 2, 1)
    b.walls(11, 11, 23, 19, 5, 9, W(b, {(None, -4), (None, -3), (None, -1), (None, 0), (None, 1), (None, 3), (None, 4)}), foot=b.log('x')); b.clear(11, 4, 11, 23, 4, 19, 'spruce_planks'); b.clear(12, 5, 12, 22, 5, 18, 'bamboo_planks'); roof(b, 11, 11, 23, 19, 9, 'x', 2, 2)
    for z in (21, 22, 23):
        for q in range(-3, 4):
            y = 5 + (2 if abs(q) < 2 else 1 if abs(q) == 2 else 0); g.set(17 + q, y, z, b.P['roof'] if abs(q) < 2 else stair(b.P['roofst'], 'east' if q < 0 else 'west'))
            g.set(17 + q, 5, z, Wt if z == 22 else AIR) if abs(q) < 2 else None; g.set(17 + q, 6, z, Wt if z == 22 else AIR) if abs(q) < 2 else None
        g.set(17, 8, z, SL(b.P['roofslab']))
    for x in (14, 20):
        g.set(x, 0, 23, b.base())
        for y in range(1, 5):
            g.set(x, y, 23, D)
    for x in range(14, 21):
        g.set(x, 0, 22, 'spruce_planks'); g.set(x, 0, 23, 'spruce_planks')
    g.set(17, 6, 24, 'gold_block') if False else None; b.door(16, 1, 20, two=True, step=False)
    for x in (12, 13, 21, 22):
        g.set(x, 3, 22, 'red_wool') if False else None
    for x in (12, 22):
        g.set(x, 3, 21, 'red_wool'); g.set(x, 2, 21, SL('dark_oak_slab', 'top')) if False else None
    b.up(23, 11, 0, 5, 'south') if False else b.up(22, 12, 0, 5, 'south'); b.tables(((13, 17), (21, 17)), 1)
    for x in range(12, 17):
        g.set(x, 1, 13, 'spruce_planks')
    out.append((b, b.fit(SETS['tavern'])))
    # the long house of the foot soldiers: many doors, a roof as long as the street
    b = Home('barracks', P); g = b.g; base_(b, 10, 10, 30, 16); b.walls(10, 10, 30, 16, 0, 4, W(b, {(None, q) for q in (-8, -4, 0, 4, 8)} - {('south', 0)}, False)); roof(b, 10, 10, 30, 16, 4, 'x', 2, 2); b.door(20, 1, 16)
    for x in (12, 16, 24, 28):
        g.set(x, 2, 16, 'dark_oak_fence'); g.set(x, 3, 16, 'dark_oak_fence')
    butts(b, (13, 17, 23, 27), 21); out.append((b, b.fit(SETS['barracks'])))
    # the fire watch: four posts that lean together, a cabin, a bell
    b = Home('tower', P); g = b.g; C = 20
    for y in range(0, 17):
        r = 3 if y < 6 else 2
        for x in range(C - r, C + r + 1):
            for z in range(C - r, C + r + 1):
                a, c = abs(x - C), abs(z - C)
                if y < 2 and max(a, c) == r and not (x == C and z == C + r and y):
                    g.set(x, y, z, b.base())
                elif y == 0:
                    g.set(x, y, z, b.base())
                elif a == r and c == r:
                    g.set(x, y, z, D)
                elif max(a, c) == r and y in (5, 10, 15):
                    g.set(x, y, z, 'dark_oak_log[axis=%s]' % ('x' if c == r else 'z'))
                elif max(a, c) == r and y in (2, 4, 7, 9, 12, 14) and (a + c + y) % 2 == 0 and not (x == C and z > C):
                    g.set(x, y, z, 'dark_oak_fence')
                else:
                    g.set(x, y, z, AIR)
    for x in range(C - 3, C + 4):
        for z in range(C - 3, C + 4):
            g.set(x, 16, z, 'spruce_planks')
            m = max(abs(x - C), abs(z - C)); cor = abs(x - C) == abs(z - C) == 3
            for y in range(17, 21):
                g.set(x, y, z, D if cor else 'dark_oak_fence' if m == 3 and y == 17 else AIR)
    tileroof(b.h, C - 3, C - 3, C + 3, C + 3, 20, 2, 2); b.h.gable(C - 1, C - 1, C + 1, C + 1, 23, 'x', Wt, 1, 1, False, window=False)
    for x in range(C - 2, C + 3):
        for z in range(C - 2, C + 3):
            g.set(x, 21, z, 'spruce_planks') if is_open(g.get(x, 21, z)) else None
    g.set(C + 1, 20, C, 'bell[attachment=ceiling,facing=north,powered=false]'); g.set(C + 1, 21, C, 'spruce_planks'); g.set(C - 1, 20, C, lantern(hanging=True)); g.set(C - 1, 21, C, 'spruce_planks')
    b.start = (C, 1, C + 2); b.up(C, C - 1, 0, 16, 'south'); g.set(C, 1, C + 3, AIR); g.set(C, 2, C + 3, AIR); g.set(C, 1, C + 1, AIR)
    g.set(C - 2, 1, C - 2, *BARREL) if False else None; b.p.chest(C + 2, 17, C - 2, 'west'); g.set(C - 2, 17, C - 2, *BARREL); out.append((b, []))
    # the gate: a house of white walls over a passage of great posts
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 6, C + 7):
        for z in range(18, 23):
            w = abs(x - C); g.set(x, 0, z, b.base())
            for y in range(1, 6):
                g.set(x, y, z, AIR if w <= 2 else D if w == 3 and z in (18, 20, 22) else b.base() if y < 5 else 'dark_oak_planks')
            for y in range(5, 10):
                ed = w == 6 or z in (18, 22)
                g.set(x, y, z, ('dark_oak_log[axis=x]' if y == 5 else 'dark_oak_planks' if y == 6 else 'dark_oak_fence' if y in (7, 8) and x % 3 == 1 else Wt) if ed else 'spruce_planks' if y == 5 else AIR)
    tileroof(b.h, C - 6, 18, C + 6, 22, 10, 2, 1); b.h.gable(C - 5, 19, C + 5, 21, 11, 'x', Wt, 1, 1, False, window=False)
    for s in (-1, 1):
        g.set(C + s * 2, 4, 20, lantern(hanging=True)); g.set(C + s * 6, 14, 20, 'gold_block') if False else None
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'square'))); g = b.g
    for x in range(14, 27):
        for z in range(14, 27):
            if g.get(x, 10, z) and not is_open(g.get(x, 10, z)):
                g.set(x, 10, z, Wt); g.set(x, 11, z, SL(b.P['roofslab']))
    return out


# =========================================================================================== Hua
def kara(P):
    out = []; R = 'stripped_mangrove_log[axis=y]'
    P = dict(P, roof='tuff_bricks', roofst='tuff_brick_stairs', roofslab='tuff_brick_slab', base=('stone_bricks', 'stone_bricks', 'polished_andesite'), trim='polished_andesite')
    grey = lambda b: b.g.rng.choice(('stone_bricks', 'stone_bricks', 'stone_bricks', 'andesite'))
    def hall(b, x0, z0, x1, z1, y, H=4, face='south', win=True):
        """Grey brick on three sides; on the side it looks to, red posts, lattices of paper, a door."""
        def w(k, n, v, HH, f, cor):
            m = k - n // 2
            if f == face:
                return R if cor or m % 3 == 2 or m % 3 == 1 and False else 'cyan_terracotta' if v == HH else 'mangrove_planks' if v == 1 else 'yellow_stained_glass_pane' if v < HH else 'mangrove_planks'
            return grey(b) if not (win and v == 3 and m == 0 and n > 5) else 'yellow_stained_glass_pane'
        b.walls(x0, z0, x1, z1, y, y + H, w, foot=None if y == 0 else 0)
    def roof(b, x0, z0, x1, z1, y, axis='x', out_=2, m=None):
        old = (b.h.roof, b.h.rs, b.h.rb)
        if m:
            b.h.roof, b.h.rs, b.h.rb = m
        yellowroof(b.h, x0, z0, x1, z1, y, out_, 0); yy = b.h.gable(x0, z0, x1, z1, y + 1, axis, lambda q: grey(b), 1, 0, False, window=False)
        b.h.roof, b.h.rs, b.h.rb = old
        e = [(x0, (z0 + z1) // 2), (x1, (z0 + z1) // 2)] if axis == 'x' else [((x0 + x1) // 2, z0), ((x0 + x1) // 2, z1)]
        for (x, z) in e:
            b.g.set(x, yy, z, (m or old)[0]); b.g.set(x, yy + 1, z, SL((m or old)[2]))
        return yy
    G_ = ('dark_prismarine', 'dark_prismarine_stairs', 'dark_prismarine_slab')
    def yard(b, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                b.g.set(x, 0, z, b.g.rng.choice(('stone_bricks', 'polished_andesite', 'stone_bricks', 'andesite')))
    # one hall of three bays
    b = Home('home_1', P); yard(b, 9, 9, 19, 18); hall(b, 10, 10, 18, 15, 0); roof(b, 10, 10, 18, 15, 5); b.door(14, 1, 15); b.g.set(11, 1, 17, 'potted_bamboo') if False else None; out.append((b, b.fit(SETS['home_1'])))
    # a house of two floors with a red gallery
    b = Home('home_2', P); g = b.g; yard(b, 9, 9, 19, 19); hall(b, 10, 10, 18, 16, 0)
    for x in range(10, 19):
        g.set(x, 5, 17, 'mangrove_planks'); g.set(x, 6, 17, 'mangrove_fence'); g.set(x, 4, 17, 'cyan_terracotta')
    for x in (10, 13, 15, 18):
        for y in range(1, 5):
            g.set(x, y, 17, R)
    hall(b, 10, 10, 18, 16, 5); roof(b, 10, 10, 18, 16, 10); b.door(14, 1, 16, step=False); b.door(14, 6, 16, step=False, main=False); b.up(17, 11, 0, 5, 'south')
    for x in (12, 16):
        g.set(x, 3, 17, 'red_wool')
    out.append((b, b.fit(SETS['home_2'])))
    # the four-sided court: a hall to the north, a wing on either hand, a wall with its gate, a tree
    b = Home('home_3', P); g = b.g; yard(b, 9, 9, 29, 28); hall(b, 13, 10, 25, 15, 0); hall(b, 10, 17, 14, 25, 0, 4, 'east'); hall(b, 24, 17, 28, 25, 0, 4, 'west'); roof(b, 13, 10, 25, 15, 5); roof(b, 10, 17, 14, 25, 5, 'z', 1); roof(b, 24, 17, 28, 25, 5, 'z', 1)
    for x in range(9, 30):
        if not 18 <= x <= 20:
            for y in (1, 2, 3):
                g.set(x, y, 28, grey(b))
            g.set(x, 4, 28, stair(b.P['roofst'], 'north') if False else b.P['roof']); g.set(x, 5, 28, SL(b.P['roofslab']))
    for z in list(range(9, 28)):
        for x in (9, 29):
            for y in (1, 2, 3):
                g.set(x, y, z, grey(b))
            g.set(x, 4, z, SL(b.P['roofslab']))
    for x in range(9, 30):
        for y in (1, 2, 3):
            g.set(x, y, 9, grey(b))
        g.set(x, 4, 9, SL(b.P['roofslab'])) if is_open(g.get(x, 4, 9)) else None
    for x in (17, 21):
        for y in range(1, 5):
            g.set(x, y, 28, R)
    roof(b, 17, 28, 21, 28, 5, 'x', 1, G_)
    b.door(19, 1, 15); b.door(14, 1, 21, 'east', main=False); b.door(24, 1, 21, 'west', main=False)
    for y in range(1, 4):
        g.set(19, y, 21, 'cherry_log[axis=y]')
    for y0, r in ((4, 2.2), (5, 1.7), (6, .8)):
        for x, z, d, a in cells(r, 19, 21):
            g.set(x, y0, z, 'cherry_leaves[distance=1,persistent=true,waterlogged=false]') if is_open(g.get(x, y0, z)) else None
    for x, z in ((17, 24), (21, 24)):
        g.set(x, 1, z, 'potted_bamboo')
    out.append((b, b.fit([('bed', 'high', 4), ('chest', 'low', 2), ('barrel', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1), ('shelf', 'low', 1)])))
    # the granary: round bins of mat under one roof
    b = Home('store', P); g = b.g; yard(b, 9, 9, 23, 19); hall(b, 10, 10, 22, 17, 0, 5, 'none'); roof(b, 10, 10, 22, 17, 6); b.hole(16, 1, 17, w=2, h=3)
    for s in (-1, 1):
        cx = 16 + s * 9
        for x, z, d, a in cells(2.2, cx, 14):
            for y in range(0, 5):
                g.set(x, y, z, b.base() if y == 0 else 'bamboo_block[axis=y]' if d > 1.3 else 'hay_block[axis=y]')
        b.h.cone(cx, 14, 2.9, 5, 3, ('gold_block',), 1.0, 0)
    out.append((b, b.fit(SETS['store'])))
    # the smiths' yard
    b = Home('forge', P); g = b.g; yard(b, 9, 9, 23, 22); hall(b, 10, 10, 22, 16, 0, 5); roof(b, 10, 10, 22, 16, 6)
    for x in range(14, 19):
        for y in range(1, 5):
            g.set(x, y, 16, AIR if 14 < x < 18 and y < 4 else R if y < 4 else 'mangrove_planks')
    b.start = (16, 1, 15); b.keepoff |= {(x, 1, z) for x in (15, 16, 17) for z in (15, 14)}
    for x in (10, 22):
        for y in range(1, 5):
            g.set(x, y, 21, R)
    for x in range(9, 24):
        for i, z in enumerate((22, 21, 20, 19)):
            g.set(x, 5 + (i + 1) // 2 - 1, z, SL('dark_prismarine_slab', 'top' if i % 2 == 0 else 'bottom'))
    for y in range(1, 12):                                             # a kiln like a bottle
        for x, z, d, a in cells(2.2 if y < 4 else 1.6 if y < 7 else 1.0, 25, 13):
            g.set(x, 0, z, b.base()); g.set(x, y, z, 'bricks' if d > .6 or y < 2 else 'magma_block' if y == 2 else AIR)
    g.set(25, 12, 13, FIRE.replace('signal_fire=false', 'signal_fire=true')); g.set(25, 2, 15, 'blast_furnace[facing=south,lit=true]'); g.set(13, 1, 20, 'anvil[facing=north]'); g.set(19, 1, 20, 'smithing_table'); out.append((b, b.fit(SETS['forge'], box=(11, 11, 21, 15))))
    # the tea house: two green roofs, a gallery all round, lanterns
    b = Home('tavern', P); g = b.g; yard(b, 8, 8, 26, 22); hall(b, 11, 11, 23, 19, 0)
    for x in range(9, 26):
        for z in range(9, 22):
            ring = min(x - 9, 25 - x, z - 9, 21 - z)
            if ring in (0, 1):
                g.set(x, 5, z, 'mangrove_planks')
                if ring == 0:
                    g.set(x, 6, z, 'mangrove_fence'); g.set(x, 4, z, 'cyan_terracotta' if (x + z) % 2 else 'warped_planks')
                    if (x - 9) % 4 == 0 and z in (9, 21) or (z - 9) % 4 == 0 and x in (9, 25):
                        for y in range(1, 5):
                            g.set(x, y, z, R)
                        for y in range(6, 10):
                            g.set(x, y, z, R)
    hall(b, 11, 11, 23, 19, 5); roof(b, 9, 9, 25, 21, 10, 'x', 2, G_); b.door(16, 1, 19, two=True, step=False); b.door(17, 6, 19, step=False, main=False); b.up(22, 12, 0, 5, 'south')
    for x in (11, 15, 19, 23):
        g.set(x, 8, 22, 'red_wool') if False else None
        g.set(x, 3, 21, 'red_wool'); 
    for x in range(12, 17):
        g.set(x, 1, 14, 'mangrove_planks')
    b.tables(((13, 17), (21, 17)), 1); out.append((b, b.fit(SETS['tavern'], box=(12, 12, 22, 18))))
    # the soldiers' yard: two long halls that face each other
    b = Home('barracks', P); g = b.g; yard(b, 9, 9, 27, 28); hall(b, 10, 10, 26, 15, 0); roof(b, 10, 10, 26, 15, 5); b.door(18, 1, 15)
    for s, f in ((10, 'east'), (22, 'west')):
        hall(b, s, 18, s + 4, 26, 0, 4, f); roof(b, s, 18, s + 4, 26, 5, 'z', 1); b.door(14 if f == 'east' else 22, 1, 22, f, main=False)
    butts(b, (17, 19), 18); g.set(18, 1, 21, 'target[power=0]') if False else None
    for x in (16, 20):
        for y in range(1, 7):
            g.set(x, y, 28, R if y < 6 else 'gold_block')
        b.h.flag(x, 5, 28, 'red_wool', 2, 3, -1 if x < 18 else 1)
    out.append((b, b.fit(SETS['barracks'])))
    # the pagoda: eight sides, five roofs
    b = Home('tower', P); g = b.g; C = 20; y = 0
    for x, z, d, a in cells(4.6, C, C):
        g.set(x, 0, z, b.base())
    for i in range(5):
        r = 3.4 - i * .28; hh = 4 if i < 3 else 3
        for v in range(1, hh + 1):
            for x, z, d, a in cells(r, C, C):
                ed = d > r - 1; q = abs((a + 22.5) % 45 - 22.5)
                g.set(x, y + v, z, (R if abs((a % 45) - 22.5) < 9 else 'cyan_terracotta' if v == hh else 'yellow_stained_glass_pane' if v == 2 and min(a % 90, 90 - a % 90) < 14 else grey(b) if i == 0 else 'red_terracotta') if ed else AIR)
        y += hh
        for x, z, d, a in cells(r + 1.7, C, C):
            if d > r + .8:
                g.set(x, y, z, SL('dark_prismarine_slab', 'top') if d > r + 1.4 - .3 and False else stair('dark_prismarine_stairs', OPP[K.outward(x - C, z - C)]))
            elif d > r - 1:
                g.set(x, y, z, 'dark_prismarine')
            else:
                g.set(x, y, z, 'mangrove_planks')
        for k in range(8):
            a = math.radians(k * 45 + 22.5); x, z = round(C + math.cos(a) * (r + 1.5)), round(C + math.sin(a) * (r + 1.5)); g.set(x, y + 1, z, SL('dark_prismarine_slab')) if is_open(g.get(x, y + 1, z)) else None
    for v, s in enumerate(('dark_prismarine', 'gold_block', 'gold_block', 'lightning_rod[facing=up,powered=false,waterlogged=false]')):
        g.set(C, y + 1 + v, C, s)
    b.door(C, 1, C + 3); b.up(C, C - 1, 0, 16, 'south'); 
    for yy in range(1, 17):
        g.set(C, yy, C - 2, R)
    out.append((b, b.fit(SETS['tower'], False)))
    # the gate of three bays
    b = Home('gate', P); g = b.g; C = 20
    for x in range(C - 8, C + 9):
        for z in (19, 20, 21):
            g.set(x, 0, z, b.base()); w = abs(x - C)
            for y in range(1, 8 if w < 4 else 6):
                post = w in (3, 8) and z == 20
                g.set(x, y, z, R if post else grey(b) if w > 5 and z == 20 and y < 5 else AIR if z != 20 or y < (6 if w < 4 else 5) else 'cyan_terracotta' if y % 2 else 'warped_planks')
    g.set(C, 7, 21, 'gold_block'); g.set(C - 1, 7, 21, 'blue_wool'); g.set(C + 1, 7, 21, 'blue_wool')
    for s in (-1, 1):
        roof(b, min(C + s * 4, C + s * 8), 20, max(C + s * 4, C + s * 8), 20, 6, 'x', 1, G_)
    for x in range(C - 3, C + 4):
        for y in (7, 8):
            g.set(x, y, 20, R if abs(x - C) == 3 else 'warped_planks' if y == 8 else 'cyan_terracotta')
    roof(b, C - 3, 20, C + 3, 20, 9, 'x', 2, G_)
    for s in (-1, 1):
        g.set(C + s * 3, 0, 22, b.base()); g.set(C + s * 3, 1, 22, 'chiseled_quartz_block'); g.set(C + s * 3, 2, 22, 'cut_copper'); g.set(C + s * 2, 4, 20, 'red_wool')
    out.append((b, []))
    b = Home('bastion', P); out.append((b, bastion(b, 'eight')))
    return out


TOWNS = {'folk': west, 'folk_wa': wa, 'folk_kara': kara}
