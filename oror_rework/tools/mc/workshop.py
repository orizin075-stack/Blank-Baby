"""workshop.py (r116, the user: "CreateModとかも村人が使ったりできるようにしたいけど重いよね"): the place where the villagers work the machines of the pack's Create, one for each of the eleven countries.
A house of the country's own kind for the store and the accounts, and beside it a hall on posts, open to the street, so that one sees the wheels go round and who turns them:
- a water wheel, five blocks across, on a race that comes over a trestle behind and runs off to the street beneath it (its spring is under a lid: open water would freeze in the north);
- its shaft through the hall, under the beams, with two presses and a flywheel at the end; under each press a depot;
- four cranks that only turn while somebody stands at them: the mill's, the mixer's over its basin, the saw's, and that of the fan which blows through a fire upon a tray.
Nothing here moves by itself but the wheel and its shaft; what is ground, pressed or mixed is what a villager has brought (realm/Workshop.java). No blocks of our own, no beasts, no clocks."""
import math
from shops import *  # noqa: F401,F403
import shops as SH

C = 'create:'
CHUTE = dict(folk='spruce', folk_wa='dark_oak', folk_heian='spruce', folk_kara='dark_oak', folk_sand='acacia', folk_terra='oak', folk_snow='spruce', folk_jungle='jungle', dark='dark_oak', dark_ash='crimson', dark_ice='birch')
WHEEL = dict(folk='spruce', folk_wa='dark_oak', folk_heian='spruce', folk_kara='mangrove', folk_sand='acacia', folk_terra='oak', folk_snow='birch', folk_jungle='jungle', dark='dark_oak', dark_ash='crimson', dark_ice='birch')


def machines(k, A, x0, z0, n, d, h):
    """All that turns, in a hall x0..x0+n by z0..z0+d whose tie beams lie at h."""
    g = k.g; Q = [q for q in k.posts(d, 4)]; zb, zf = z0 + Q[1], z0 + Q[-2]; X = lambda i: x0 + i; w = CHUTE[A.n]; wx = x0 + n + 3; cy = 4; case = C + 'andesite_casing'
    if zf - zb < 4: zf = z0 + d - 2
    g_ = lambda x, y, z, s, be=None: g.set(x, y, z, s, be)
    # the beams the machines hang from, from post to post (or on posts of their own)
    for z in (zb, zf):
        for x in range(X(0), X(n) + 1): g_(x, cy + 2, z, k.log('x'))
        for x in (X(0), X(n)):
            for y in range(1, cy + 2): g_(x, y, z, A.pillar(k)) if y > 1 else g_(x, y, z, '#base')
    # the shaft of the wheel, through the posts at both ends of it
    ends = {X(2): C + 'flywheel[axis=x]', X(5): C + 'mechanical_press[facing=east]', X(9): C + 'mechanical_press[facing=east]', X(11): C + 'speedometer[axis_along_first=true,facing=south]', X(n): C + 'andesite_encased_shaft[axis=x]'}
    for x in range(X(2), wx): g_(x, cy, zb, ends.get(x, C + 'shaft[axis=x]'))
    for i in (5, 9):
        g_(X(i), cy + 1, zb, case); g_(X(i), 1, zb, case); g_(X(i), 2, zb, C + 'depot[waterlogged=false]')
        for q in (-1, 1): g_(X(i + q), 1, zb, k.wsb('top'))                    # a shelf on either hand, for what waits and what is done
    g_(X(4), 2, zb, 'iron_bars'); g_(X(10), 2, zb, 'iron_bars') if False else None; g_(X(4), 2, zb, AIR)
    # the mill and its crank, the mixer and its own
    # (r116: the hall was seventeen long for them, the whole broader than a block of the town, and no country found ground for it) side by side along the front: the mill, the saw, the mixer, the fire
    a = 2; g_(X(a), 1, zf, Mat('base').b); g_(X(a), 2, zf, C + 'millstone'); g_(X(a + 1), 1, zf, Mat('base').b); g_(X(a + 1), 2, zf, C + 'cogwheel[axis=y,waterlogged=false]'); g_(X(a + 1), 3, zf, C + 'hand_crank[facing=up,waterlogged=false]')
    b = 9; g_(X(b), 1, zf, case); g_(X(b), 2, zf, C + 'basin[facing=down]'); g_(X(b), cy, zf, C + 'mechanical_mixer'); g_(X(b), cy + 1, zf, case); g_(X(b + 1), cy + 1, zf, case); g_(X(b + 1), cy, zf, C + 'cogwheel[axis=y,waterlogged=false]'); g_(X(b + 1), 3, zf, C + 'hand_crank[facing=down,waterlogged=false]')
    # (the user: "ついでにクリエイトの装置各種調べて") the saw on its bench, a tray on either hand for what comes off it; the fan that blows through a fire upon a tray: bread and meat for many at once. A crank for each
    c = 6; g_(X(c), 1, zf, case); g_(X(c), 2, zf, C + 'mechanical_saw[axis_along_first=false,facing=up,flipped=false]'); g_(X(c), 2, zf + 1, C + 'hand_crank[facing=south,waterlogged=false]')
    for q in (-1, 1): g_(X(c + q), 1, zf, case); g_(X(c + q), 2, zf, C + 'depot[waterlogged=false]')
    e = 12; g_(X(e), 1, zf + 1, case); g_(X(e), 2, zf + 1, C + 'encased_fan[facing=north]'); g_(X(e), 2, zf + 2, C + 'hand_crank[facing=south,waterlogged=false]')
    g_(X(e), 1, zf, S0 := Mat('base').b); g_(X(e), 2, zf, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]'); g_(X(e), 1, zf - 1, case); g_(X(e), 2, zf - 1, C + 'depot[waterlogged=false]')
    for z in (zf, zf + 1): g.put(X(e) + 1, 1, z, S0); g.put(X(e) + 1, 2, z, 'iron_bars')
    # the wheel in its race: a trestle, a covered spring, the fall behind the wheel, the bed under it, the run to the street
    be = {'id': C + 'large_water_wheel', 'Material': {'Name': 'minecraft:%s_planks' % WHEEL[A.n]}}; g_(wx, cy, zb, C + 'large_water_wheel[axis=x,extension=false]', be); plank, tr = '%s_planks' % w, '%s_trapdoor' % w; src = zb - 5; S_ = Mat('base')
    for z in range(src - 1, zb - 1):                                            # the chute at the wheel's top: a bed, two sides
        deep = z >= zb - 2
        if not deep: g_(wx, 5, z, plank)
        for s in (-1, 1): g_(wx + s, 6, z, '%s[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % (tr, 'west' if s < 0 else 'east')) if False else g_(wx + s, 6, z, plank if z < src + 2 else '%s_slab[type=bottom,waterlogged=false]' % w)
    for z in (src, src + 1): g_(wx, 6, z, 'water[level=0]'); g_(wx, 7, z, plank); [g_(wx + s, 7, z, '%s_slab[type=bottom,waterlogged=false]' % w) for s in (-1, 1)]
    g_(wx, 6, src - 1, plank); g_(wx, 7, src - 1, '%s_slab[type=bottom,waterlogged=false]' % w)
    for z in (src, zb - 3):                                                     # what carries it
        for s in (-1, 1): [g_(wx + s, y, z, k.log() if y > 1 else S_.b) for y in range(1, 6)]
    for y in range(2, 5): g_(wx, y, zb - 3, plank)                             # the board the water falls down
    end = z0 + d + 1
    for z in range(zb - 3, end + 1):
        g_(wx, 1, z, S_.b)
        for s in (-1, 1): g_(wx + s, 1, z, S_.b); g_(wx + s, 2, z, S_.sb('bottom') if zb - 2 < z < end and z != zb else S_.b)
    g_(wx, 2, end, S_.b)
    for z in range(zb + 1, end): g_(wx, 2, z, AIR)
    for s in (-1, 1): g_(wx + s, 3, zb, S_.b) if s > 0 else None                # the far bearing
    g_(wx + 1, 2, zb, S_.b); g_(wx + 1, 4, zb, C + 'andesite_encased_shaft[axis=x]'); g_(wx + 1, 5, zb, S_.sb('bottom'))
    k.floors.update({(x, z): 0 for x in range(X(0), X(n) + 1) for z in range(z0, z0 + d + 1)}); return zb, zf, wx, end


def workshop(A):
    k = A.H('workshop', 514); A.col = A.c[0]; g = k.g; F = k.P.get('fence', 'oak_fence')
    a = (19, 14, 27, 23) if A.n not in ('folk_kara',) else (18, 14, 26, 23); y, b = A.house(k, a, 1 if A.f0 == 3 else 2, 23, 'x' if A.f0 == 3 else 'z', A.tone()[0]); z = b + 1
    x0 = a[2] + 3 + (1 if A.f0 == 3 or A.n in EAST else 0); n, d, h = 13, 10, 7; z0 = 13
    A.open(k, (x0, z0, x0 + n, z0 + d), h, 'x', A.tone()[1], 4)
    zb, zf, wx, end = machines(k, A, x0, z0, n, d, h)
    # a wall at its back, with the stores before it
    for x in range(x0, x0 + n + 1): [g.set(x, v, z0, '#wall' if (x - x0) % 4 else A.pillar(k)) for v in range(1, 5)]
    for i, x in enumerate(range(x0 + 1, x0 + n)):
        if i in (1, 4, 7, 10): k.chest(x, 1, z0 + 1, 'south')
        elif i in (2, 5, 8): g.put(x, 1, z0 + 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    k.pavement(18, min(z, z0 + d + 1), wx + 1, z + 4); k.start = (x0 + 6, 1, z0 + d + 1); k.home = a; k.hall = (x0 - 1, z0 - 5, wx + 2, z0 + d + 2)
    for x in (x0 + 1, x0 + 7, x0 + n - 1): g.put(x, h - 1, zf - 2, lantern(k.P['lamp'], True))
    g.put(x0 + 12, 1, z0 + 1, 'smithing_table'); g.put(x0 + 6, 1, z0 + d - 1, AIR); return k


def made(A):
    """Furnished: all of it in the house. While that is done the hall and the yard are filled up, and he who fits it stands indoors already."""
    k = workshop(A); g = k.g; front = k.start; x0, z0, x1, z1 = k.home; lo, hi = k.bounds(); fill = []; base = (0, 1, 2, 3)[A.f0]
    for x in range(lo[0] - 1, hi[0] + 2):
        for z in range(lo[2] - 1, hi[2] + 2):
            if x0 < x < x1 and z0 < z < z1: ys = range(1, base + 1)
            else: ys = range(1, base + 4)
            for y in ys:
                if g.empty(x, y, z) and 'door' not in (g.get(x, y, z) or ''): g.set(x, y, z, 'bedrock'); fill.append((x, y, z))
    k.start = next(((x, y, z) for y in range(base + 1, base + 3) for z in range(z1 - 1, z0, -1) for x in range((x0 + x1) // 2, x1) if k._stand((x, y, z))), front)
    left = k.furnish(ITEMS['workshop']); k.start = front
    for c in fill: g.set(*c, AIR) if (g.get(*c) or '').endswith('bedrock') else None
    for c in fill:
        if g.get(*c) == AIR: g.c.pop(c, None)
    if not any('smoker' in v and q[1] < 3 for q, v in g.c.items()): oven(k)
    return k, left


def oven(k):
    """Where the house stands on posts its oven is upstairs, and he who has ground the flour does not find the way: another by the wall of the machine hall."""
    g = k.g; full = lambda q: (g.get(*q) or AIR) != AIR and not any(w in g.get(*q) for w in ('create:', 'fence', 'slab', 'stairs', 'door', 'lantern', 'carpet', 'pane', 'ladder', 'chain', 'torch', 'wall', 'water')); mill = next(q for q, v in g.c.items() if 'millstone' in v); best = None
    made_ = [q for q, v in g.c.items() if 'create:' in v]
    for x in range(mill[0] - 14, mill[0] + 16):
        for z in range(mill[2] - 12, mill[2] + 12):
            for f, (dx, dz) in DIRS.items():
                front = [(x + dx * i, z + dz * i) for i in (1, 2)]
                if full((x, 0, z)) and all(g.empty(x, y, z) for y in (1, 2)) and full((x - dx, 1, z - dz)) and all(full((a, 0, b)) and g.empty(a, 1, b) and g.empty(a, 2, b) for a, b in front) and min(max(abs(q[0] - x), abs(q[2] - z)) for q in made_) >= 2:
                    d = math.hypot(x - mill[0], z - mill[2])
                    if best is None or d < best[0]: best = (d, x, z, f)
    if best: g.set(best[1], 1, best[2], 'smoker[facing=%s,lit=false]' % best[3]); print('   an oven below at', best[1:], 'the mill at', mill)
    else: print('   NO ROOM for an oven below')


ITEMS['workshop'] = [('smoker', 'low', 1), ('bed', 'high', 2), ('chest', 'low', 1), ('barrel', 'low', 2), ('lectern', 'low', 1), ('shelf', 'high', 1)]

if __name__ == '__main__':
    import os, subprocess, sys, traceback
    import grandlook
    out = sys.argv[1]
    for n in sys.argv[2:] or list(OF):
        P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); A = OF[n](P)
        try: k, left = made(A); s = k.save(out); print(n, s, 'door', getattr(k, 'way_in', None), 'NOT IN %s' % left if left else '')
        except Exception: print(n, 'FAILED', traceback.format_exc()[-900:])
