"""factory.py (r117, the user: "クリエイトの施設見学して大体のアイテムを採掘生産できるように"): what a grown country makes everything in, one for each of the eleven. After Create's own works, as people build them (a broad aisle, the machines on
both hands of it, ore coming in at one end and goods going out at the other): crushing wheels, a wind through water, blast furnaces under their chimneys, a mixer over its fire, a press, a saw, a wall of crafting frames, a deployer's
bench, a spout; by the street the desk where one leaves a pattern of what one wants, and the chest where it is found when it is done. And the quarry beside it: a head-frame over a square shaft, in it a rig of drills that goes down as it digs.
Whoever stands at a machine turns its crank; nobody there, nothing moves (realm/Factory.java, realm/Quarry.java). No blocks of our own, no beasts, no clocks. python3 factory.py <out> [countries]"""
import sys
from shops import *  # noqa: F401,F403
import shops as SH
from workshop import C, CHUTE

CASE, BRASS, COPPER = C + 'andesite_casing', C + 'brass_casing', C + 'copper_casing'


def crank(f): return C + 'hand_crank[facing=%s,waterlogged=false]' % f


def top(g, x, z, hi=60):
    for y in range(hi, 0, -1):
        if (g.get(x, y, z) or AIR) != AIR: return y
    return 0


def lantern_roof(k, xa, xb, zc, role, A):
    """What the mills of every land have along the ridge: a little raised roof with windows under it, that lets the smoke out and the light in; and gabled lights in the slope toward the street."""
    g = k.g; y = max(top(g, x, zc) for x in range(xa, xb + 1)) - 1; role = role if role in k.roles else A.tone()[0]; m = Mat(role)
    side = [top(g, x, zc + s * 5) for x in range(xa, xb + 1) for s in (-1, 1)]
    if A.n == 'folk_sand' or sorted(side)[len(side) // 2] >= sorted(top(g, x, zc) for x in range(xa, xb + 1))[(xb - xa) // 2] - 1:      # a flat roof: a low gallery with a flat roof of its own stands on it, slits for the wind, a walk round its top
        y = sorted(side)[len(side) // 2]
        for x in range(xa, xb + 1):
            for z in range(zc - 2, zc + 3):
                e = x in (xa, xb) or abs(z - zc) == 2
                for v in range(1, 4): g.set(x, y + v, z, (A.pillar(k) if (x - xa) % 4 == 0 or x in (xa, xb) and abs(z - zc) == 2 else 'glass' if v == 2 else '#wall') if e else AIR)
                g.set(x, y + 4, z, '#wall'); [g.set(x, v, z, AIR) for v in range(y + 5, y + 14)]
                if e: g.set(x, y + 5, z, m.sb('bottom') if (x + z) % 2 else '#wall')
        return y
    for x in range(xa, xb + 1):
        e = x in (xa, xb)
        for z in range(zc - 3, zc + 4):
            q = abs(z - zc)
            if q == 2:
                for v in range(y - 3, y + 2): g.set(x, v, z, A.pillar(k) if (x - xa) % 4 == 0 else 'light_gray_stained_glass' if v >= y else '#wall')
            elif q < 2 and e: [g.set(x, v, z, '#wall' if v < y or q else 'glass') for v in range(y - 1, y + 2)]
            elif q < 2: [g.set(x, v, z, AIR) for v in range(y - 1, y + 2)]
            s_ = m.st('south' if z < zc else 'north') if q else None
            v = y + 4 - max(1, q) if q < 3 else y + 1
            if q == 3: g.set(x, y + 1, z, m.sb('top'))
            elif q == 2: g.set(x, y + 2, z, s_)
            elif q == 1: g.set(x, y + 3, z, s_); g.set(x, y + 2, z, '#wall' if e else AIR)
            else: g.set(x, y + 4, z, m.sb('bottom')); g.set(x, y + 3, z, m.b)
    return y


def factory(A):
    k = A.H('factory', 733); A.col = A.c[0]; g = k.g; F = k.P.get('fence', 'oak_fence'); lamp = lantern(k.P['lamp'], True); S = Mat('base'); w = CHUTE[A.n]
    x0, z0, n, d, h = 6, 8, 30, 14, 7; X = lambda i: x0 + i; put = lambda x, y, z, s, be=None: g.set(x, y, z, s, be)
    A.open(k, (x0, z0, x0 + n, z0 + d), h, 'x', A.tone()[0], 5)
    lantern_roof(k, x0 + 4, x0 + n - 4, z0 + d // 2, A.tone()[1], A)
    zb, zf = z0 + 4, z0 + d - 3                                                  # the machines' two lines; between them the aisle
    for x in range(X(0) + 1, X(n)):                                              # the floor: the aisle, two dark kerbs, plates under the machines
        for z in range(z0 + 1, z0 + d):
            put(x, 0, z, 'polished_andesite' if zb + 2 <= z <= zf - 2 else 'smooth_stone' if (x + z) % 2 else 'stone'); put(x, 0, z, 'polished_deepslate') if z in (zb + 2, zf - 2) else None
    for i in range(0, n + 1):                                                    # its back wall, with a row of high windows
        for v in range(1, h): put(X(i), v, z0, A.pillar(k) if i % 5 == 0 else 'light_gray_stained_glass' if v in (5, 6) and i % 5 in (1, 2, 3, 4) else '#wall')
    # what the stacks are of: brick in the west, by the river and in the south; the country's own stone elsewhere
    BR, SB, WLL, B2, BAND = ('bricks', 'brick_slab[type=%s,waterlogged=false]', 'brick_wall', 'terracotta', 'polished_granite') if A.n in ('folk', 'folk_terra', 'folk_kara', 'folk_jungle', 'folk_snow') else ('sandstone', 'sandstone_slab[type=%s,waterlogged=false]', 'sandstone_wall', 'smooth_sandstone', 'cut_sandstone') if A.n == 'folk_sand' else ('polished_blackstone_bricks', 'polished_blackstone_brick_slab[type=%s,waterlogged=false]', 'polished_blackstone_brick_wall', 'cracked_polished_blackstone_bricks', 'chiseled_polished_blackstone') if A.n.startswith('dark') else ('stone_bricks', 'stone_brick_slab[type=%s,waterlogged=false]', 'stone_brick_wall', 'andesite', 'polished_andesite')
    # --- the back line: the ore comes in, is crushed, washed, smelted
    a = X(3)
    for q in (0, 2): put(a + q, 3, zb, C + 'crushing_wheel[axis=z]'); put(a + q, 3, zb + 1, crank('south')); put(a + q, 3, zb - 1, C + 'shaft[axis=z]')
    for q in (-1, 0, 1, 2, 3): put(a + q, 1, zb, CASE if q in (-1, 3) else S.b); put(a + q, 1, zb - 1, CASE)
    for q in (-1, 3): put(a + q, 2, zb, CASE); put(a + q, 3, zb, CASE); put(a + q, 4, zb, S.sb('bottom'))
    put(a + 1, 1, zb, C + 'depot[waterlogged=false]'); put(a + 1, 5, zb, C + 'chute[facing=down,shape=normal,waterlogged=false]'); put(a + 1, 6, zb, 'hopper[enabled=true,facing=down]'); [put(a + q, 5, zb, '%s_slab[type=bottom,waterlogged=false]' % w) for q in (0, 2)]
    for q in (0, 2): put(a + q, 2, zb - 1, CASE); put(a + q, 1, zb + 1, AIR)
    b = X(11)                                                                   # the wind through water: fan, a cell of water between panes, a tray
    put(b, 1, zb + 1, CASE); put(b, 2, zb + 1, C + 'encased_fan[facing=north]'); put(b, 2, zb + 2, crank('south')); put(b, 1, zb, S.b); put(b, 2, zb, 'water[level=0]'); put(b, 3, zb, 'glass'); put(b, 1, zb - 1, CASE); put(b, 2, zb - 1, C + 'depot[waterlogged=false]')
    for q in (-1, 1): put(b + q, 1, zb, S.b); put(b + q, 2, zb, 'glass'); put(b + q, 1, zb + 1, S.b); put(b + q, 2, zb + 1, 'iron_bars'); put(b + q, 1, zb - 1, S.b)
    for q in (-1, 0, 1): put(b + q, 1, zb - 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}) if q else None
    for i in (15, 18, 21):                                                       # three furnaces, their chimneys through the roof
        x = X(i); put(x, 1, zb, S.b); put(x, 2, zb, 'blast_furnace[facing=south,lit=true]', {'id': 'minecraft:blast_furnace'}); put(x, 3, zb, BR); put(x, 1, zb - 1, BR); put(x, 2, zb - 1, 'magma_block'); put(x, 1, zb + 1, 'iron_trapdoor[facing=south,half=bottom,open=false,powered=false,waterlogged=false]')
        for q in (-1, 1): [put(x + q, v, zb, BR if v < 3 else SB % 'bottom') for v in (1, 2, 3)]
        put(x, 3, zb - 1, BR); [put(x, 4, q, BR) for q in range(z0 - 1, zb + 1)]; H_ = h + 9 + (i == 18) * 2; Z = z0 - 2      # the flue, out through the wall; the stack on its foot, a band, a crown
        for v in range(0, H_):
            r = 1 if v < 6 else 0
            for p in range(-1, 2):
                for q in range(-1, 2):
                    if abs(p) + abs(q) <= (2 if v < 3 else 1): put(x + p, v, Z + q, BR if (v * 3 + p + q) % 11 else B2) if v < 9 or p == q == 0 or abs(p) + abs(q) == 1 else None
            if v in (3, H_ - 3):
                for p in range(-1, 2):
                    for q in range(-1, 2): put(x + p, v, Z + q, BAND if abs(p) + abs(q) < 2 else SB % ('bottom' if v == 3 else 'top'))
        put(x, H_, Z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); [put(x + p, H_, Z + q, WLL) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    # the store at the end of that line: vaults of barrels to the beam
    for i in range(24, 30):
        for v in range(1, 5):
            if i % 5 == 0: continue
            put(X(i), v, z0 + 1, 'barrel[facing=%s,open=false]' % ('south' if (i + v) % 3 else 'up'), {'id': 'minecraft:barrel'})
        put(X(i), 5, z0 + 1, '%s_slab[type=bottom,waterlogged=false]' % w)
    for v in range(1, 5): put(X(26), v, z0 + 2, 'ladder[facing=south,waterlogged=false]')
    for i in (25, 28): k.chest(X(i), 1, z0 + 3, 'south')
    # --- the front line: mixed, pressed, sawn, put together, filled
    c = X(3); put(c, 1, zf, C + 'blaze_burner[blaze=smouldering,facing=south]'); put(c, 2, zf, C + 'basin[facing=down]'); put(c, 4, zf, C + 'mechanical_mixer'); put(c, 5, zf, CASE); put(c + 1, 5, zf, CASE); put(c + 1, 4, zf, C + 'cogwheel[axis=y,waterlogged=false]'); put(c + 1, 3, zf, crank('down'))
    for q in (-1, 2): [put(c + q, v, zf, F) for v in (1, 2, 3, 4)]; put(c + q, 5, zf, CASE)
    e = X(9); put(e, 1, zf, CASE); put(e, 2, zf, C + 'depot[waterlogged=false]'); put(e, 4, zf, C + 'mechanical_press[facing=east]'); put(e, 5, zf, CASE); put(e + 1, 4, zf, crank('east')); put(e - 1, 4, zf, C + 'flywheel[axis=x]') if False else put(e - 1, 4, zf, C + 'shaft[axis=x]')
    for q in (-2, 2): [put(e + q, v, zf, F) for v in (1, 2, 3)]; put(e + q, 4, zf, CASE); put(e + q, 5, zf, CASE)
    for q in (-1, 1): put(e + q, 5, zf, '%s_slab[type=bottom,waterlogged=false]' % w)
    s = X(14); put(s, 1, zf, CASE); put(s, 2, zf, C + 'mechanical_saw[axis_along_first=false,facing=up,flipped=false]'); put(s, 2, zf + 1, crank('south')); put(s, 1, zf + 1, S.b)
    for q in (-1, 1): put(s + q, 1, zf, CASE); put(s + q, 2, zf, C + 'depot[waterlogged=false]')
    m = X(19)                                                                   # the wall of frames, three by three
    for p in (-1, 0, 1):
        put(m + p, 1, zf, BRASS)
        for v in (2, 3, 4): put(m + p, v, zf, C + 'mechanical_crafter[facing=south,pointing=%s]' % ('down' if v > 2 else 'right' if p < 1 else 'down')); put(m + p, v, zf - 1, BRASS)
        put(m + p, 5, zf, '%s_slab[type=bottom,waterlogged=false]' % w); put(m + p, 1, zf - 1, BRASS)
    for p in (-2, 2): [put(m + p, v, zf, F) for v in range(1, 5)]
    put(m, 1, zf + 1, C + 'depot[waterlogged=false]')
    t = X(24); put(t, 1, zf, COPPER); put(t, 2, zf, C + 'depot[waterlogged=false]'); put(t, 4, zf, C + 'deployer[axis_along_first=true,facing=down]'); put(t, 5, zf, COPPER)
    u = X(27); put(u, 1, zf, COPPER); put(u, 2, zf, C + 'depot[waterlogged=false]'); put(u, 4, zf, C + 'spout'); put(u, 5, zf, C + 'fluid_tank[bottom=true,light_level=0,shape=window,top=true]')
    for q in (t - 1, t + 1, u + 1): [put(q, v, zf, F) for v in (1, 2, 3, 4)]; put(q, 5, zf, COPPER)
    # --- the desk by the street, at the right hand of whoever comes in: a pattern in the left chest, the goods in the right one
    y = z0 + d + 2
    A.open(k, (X(n) - 9, y, X(n), y + 5), 4, 'x', A.tone()[1], 3)
    p = X(n) - 5; put(p, 1, y + 2, 'lectern[facing=south,has_book=false,powered=false]'); [put(p + q, 1, y + 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}) for q in (-1, 1)]; k.chest(p - 2, 1, y + 2, 'south'); k.chest(p + 2, 1, y + 2, 'south'); put(p + 1, 2, y + 2, C + 'stock_ticker[facing=south]')
    for q in (-3, 3): put(p + q, 1, y + 2, F); put(p + q, 2, y + 2, lantern(k.P['lamp'], False))
    # --- before the hall: ore in heaps, crates, a cart's way in
    for i, st in ((2, 'raw_iron_block'), (4, 'coal_block'), (6, 'raw_copper_block')):
        for q, r, v in ((0, 0, 1), (1, 0, 1), (0, 1, 1), (0, 0, 2)): put(X(i) + q, v, z0 + d + 3 + r, st if (q + r + v) % 2 else 'cobblestone')
    for i in (9, 10, 12): put(X(i), 1, z0 + d + 3, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    put(X(9), 2, z0 + d + 3, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    for i in range(2, n - 1, 5): g.put(X(i) + 1, h - 1, z0 + d // 2, lamp)
    for i in range(0, n + 1, 5): g.put(X(i), h - 1, zf + 2, lamp)
    k.pavement(X(-1), z0 + d + 1, X(n) + 1, z0 + d + 9); k.start = (X(15), 1, z0 + d + 7); k.home = None
    return k


def quarry(A):
    """The head-frame over the shaft (nine by nine, the rig itself is set by realm/Quarry.java), a winch, a shed for what comes up, a fence round it all."""
    k = A.H('quarry', 734); A.col = A.c[0]; g = k.g; F = k.P.get('fence', 'oak_fence'); S = Mat('base'); w = CHUTE[A.n]; put = lambda x, y, z, s, be=None: g.set(x, y, z, s, be); lamp = lantern(k.P['lamp'], False)
    c = 13; R = 4                                                               # the shaft's middle, half its width
    for x in range(c - R - 5, c + R + 6):
        for z in range(c - R - 5, c + R + 6):
            m = max(abs(x - c), abs(z - c))
            if m > R: put(x, 0, z, S.b if m == R + 1 else '#pave' if m < R + 4 else 'coarse_dirt' if (x * 7 + z * 3) % 5 else 'gravel')
            if m == R + 1: put(x, 1, z, F)
            if m == R + 5 and not (z == c + R + 5 and abs(x - c) < 2): put(x, 1, z, F); (put(x, 2, z, lamp) if (x + z) % 8 == 0 else None)
    ST_ = w + '_stairs[facing=%s,half=top,shape=straight,waterlogged=false]'; lean = lambda v: R + 2 - (v > 5) - (v > 10)
    for sx in (-1, 1):                                                          # four legs that lean together, a knee where each steps in
        for sz in (-1, 1):
            for v in range(1, 15): q = lean(v); put(c + sx * q, v, c + sz * q, k.log() if v > 1 else S.b); (put(c + sx * lean(v + 1), v, c + sz * lean(v + 1), k.log()) if lean(v + 1) != q else None)
    for v in (5, 10):
        q = lean(v)
        for i in range(-q + 1, q):
            for s in (-1, 1): put(c + i, v, c + s * q, k.log('x')); put(c + s * q, v, c + i, k.log('z'))
    for v in (4, 9, 14):                                                        # a knee under every beam at every leg
        q = lean(v + 1) if v < 14 else 3
        for s in (-1, 1):
            for e in (-1, 1):
                i = e * (q - 1); g.put(c + i, v, c + s * q, ST_ % ('east' if e > 0 else 'west')); g.put(c + s * q, v, c + i, ST_ % ('south' if e > 0 else 'north'))
    for i in range(-3, 4):
        for j in range(-3, 4): put(c + i, 15, c + j, CASE if max(abs(i), abs(j)) == 3 or i == 0 or j == 0 else AIR)
    for i in (-2, 2): put(c + i, 16, c, C + 'large_cogwheel[axis=x,waterlogged=false]'); put(c, 16, c + i, CASE)
    for i in range(-3, 4): put(c + i, 17, c, '%s_slab[type=bottom,waterlogged=false]' % w); put(c + i, 17, c - 1, '%s_slab[type=bottom,waterlogged=false]' % w); put(c + i, 17, c + 1, '%s_slab[type=bottom,waterlogged=false]' % w)
    put(c, 14, c, C + 'rope_pulley[axis=x]') if False else put(c, 14, c, CASE)
    for v in range(1, 15): g.put(c + R + 1 - (v > 7), v, c, 'ladder[facing=%s,waterlogged=false]' % 'east') if False else None
    # the winch before it, with the crank; the shed on the left with the ore's barrels
    z = c + R + 3; put(c, 1, z, CASE); put(c, 2, z, C + 'cogwheel[axis=x,waterlogged=false]'); put(c + 1, 2, z, crank('east')); put(c - 1, 1, z, CASE); put(c + 1, 1, z, S.b); put(c - 1, 2, z, C + 'shaft[axis=x]'); put(c - 2, 1, z, F); put(c - 2, 2, z, CASE)
    A.open(k, (1, c - 5, 6, c + 5), 4, 'z', A.tone()[1], 5)
    for i in range(-4, 5):
        if i % 2 == 0: put(2, 1, c + i, 'barrel[facing=east,open=false]', {'id': 'minecraft:barrel'}); put(2, 2, c + i, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}) if i % 4 == 0 else None
    k.chest(5, 1, c, 'east'); put(5, 1, c - 3, 'raw_iron_block'); put(5, 1, c + 3, 'coal_block'); put(4, 1, c + 3, 'cobblestone')
    k.start = (c, 1, c + R + 7); k.home = None; return k


if __name__ == '__main__':
    import traceback
    import grandlook
    out = sys.argv[1]; what = dict(factory=factory, quarry=quarry); names = [a for a in sys.argv[2:] if a not in what] or list(OF); kinds = [a for a in sys.argv[2:] if a in what] or list(what)
    for n in names:
        for q in kinds:
            P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); A = OF[n](P)
            try: k = what[q](A); s = k.save(out); print(n, q, s, 'door', getattr(k, 'way_in', None))
            except Exception: print(n, q, 'FAILED', traceback.format_exc()[-700:])
