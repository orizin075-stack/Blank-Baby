"""tidy.py <template dir> <belt.json>: what the rebuilding left behind or left out in the capital (r113). Run after belt.py,
before lights.py, and once more with --torches after floorlights.py.

The user's rules, looked at over the whole template rather than building by building: nothing of an old building stays over a
road or in the air ("城の残骸とかも残ってる"), and where a building, a tower or a gun stands there is no field up to its
wall ("置くんだったらその場所から畑をなくして").
"""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import patch, template_io

R, Y0, Y1 = 640, 60, 192
AIR, LIGHT = 'minecraft:air', 'minecraft:light[level=14,waterlogged=false]'
# the old castle's south gate beyond the new one's square; trees cut in half by the avenues; the old moat's stray stones
REMAINS = [(18, 65, 94, 36, 130, 98), (-36, 65, 94, -18, 130, 98), (16, 65, -141, 17, 72, -138), (-141, 66, -17, -138, 70, -17), (-141, 66, 14, -141, 70, 17), (-17, 66, 139, -17, 69, 141),
           (62, 65, -134, 62, 65, -134), (68, 65, -134, 68, 65, -134), (-62, 65, -135, -62, 65, -135), (-68, 65, -135, -68, 65, -135)]
# what the town and the castle left a block short
JOINED = [((-64, 102, -186), 'chain[axis=y]'), ((-178, 113, 82), 'chain[axis=y]'), ((178, 167, -75), 'gold_block'), ((-166, 65, 39), 'calcite'), ((-190, 65, 39), 'calcite'), ((52, 81, -74), 'gold_block'), ((52, 81, -75), 'gold_block')] \
    + [((-30, y, -193), 'smooth_quartz') for y in range(104, 108)] + [((-64, y, -186), 'chain[axis=y]') for y in range(105, 109)] \
    + [((231, 65, -175), 'oak_log[axis=y]'), *(((-178 + a * u, y, 82 + 6 * b), 'quartz_pillar[axis=y]') for a in (1, -1) for b in (1, -1) for u, y in ((6, 92), (2, 96)))]
CANOPIES = [(-153, -376, -130, -359), (359, -181, 379, -159)]
BACK = {'north': (0, 1), 'south': (0, -1), 'east': (-1, 0), 'west': (1, 0)}


def whole(folder):
    """The template from Y0 to Y1 as one array of names' numbers."""
    a, ids = np.zeros((2 * R, Y1 - Y0, 2 * R), '<u2'), {}
    for (cx, cz), c in patch.chunk_index(folder).items():
        b = patch.blocks(c, ids)[0]
        if not (-R <= cx * 16 < R and -R <= cz * 16 < R):
            continue
        for sy in range(Y0 // 16, Y1 // 16):
            s = b[sy].reshape(16, 16, 16).transpose(2, 0, 1)           # y z x -> x y z
            lo = max(Y0, sy * 16)
            a[cx * 16 + R:cx * 16 + R + 16, lo - Y0:sy * 16 + 16 - Y0, cz * 16 + R:cz * 16 + R + 16] = s[:, lo - sy * 16:, :]
    names = [None] * (max(ids.values()) + 1)
    for n, i in ids.items():
        names[i] = n if n != 'natural' else 'minecraft:dirt'
    return a, names


def table(names, f):
    return np.array([bool(n) and f(n.split(':')[1].split('[')[0], n) for n in names])


def torches(t, a, names, stats):
    """A torch or a lantern with nothing to hold it gives its light unseen."""
    full = table(names, lambda s, n: not any(k in s for k in ('air', 'light', 'torch', 'lantern', 'water', 'lava', 'pane', 'bars', 'fence', 'door', 'ladder', 'chain', 'carpet', 'banner', 'button', 'lever', 'sign', 'candle', 'rod', 'grass', 'flower', 'fern')) or s in ('grass_block', 'sea_lantern', 'redstone_lamp') or s.endswith('_froglight'))
    for i, n in enumerate(names):
        s = n.split(':')[1] if n else ''
        if s.startswith('wall_torch[') or s.startswith('soul_wall_torch['):
            dx, dz = BACK[s.split('facing=')[1].split(']')[0].split(',')[0]]; dy = 0
        elif s in ('torch', 'soul_torch'):
            dx, dy, dz = 0, -1, 0
        else:
            continue
        for x, y, z in np.argwhere(a == i):
            u, v, w = x + dx, y + dy, z + dz
            if 0 <= u < 2 * R and 0 <= w < 2 * R and 0 <= v < a.shape[1] and not full[a[u, v, w]]:
                below = names[a[u, v, w]].split(':')[1].split('[')[0]
                if dy and any(k in below for k in ('fence', 'wall', 'slab', 'stairs', 'chest', 'barrel', 'rod')):
                    continue
                t.set(int(x) - R, int(y) + Y0, int(z) - R, LIGHT); stats['torches with nothing behind them'] += 1


def dilate(m, n):
    for _ in range(n):
        q = m.copy()
        q[1:] |= m[:-1]; q[:-1] |= m[1:]; m = q.copy(); q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m


def fields(t, a, names, J, garrison, stats):
    crop = table(names, lambda s, n: s in ('wheat', 'carrots', 'potatoes', 'beetroots', 'farmland'))
    wet = table(names, lambda s, n: s == 'water')
    built = table(names, lambda s, n: not any(k in s for k in ('air', 'light', 'leaves', 'log', 'fence', 'water', 'grass', 'torch', 'lantern', 'wheat', 'carrots', 'potatoes', 'beetroots', 'hay', 'dirt', 'flower')))
    g, u = a[:, 64 - Y0, :], a[:, 65 - Y0, :]
    F = crop[g] | crop[u]
    B = np.zeros(F.shape, bool)
    for x0, z0, x1, z1 in J['rects'] + CANOPIES:
        B[x0 + R:x1 + R + 1, z0 + R:z1 + R + 1] = 1
    # a tower or a mill: walls from the ground to a dozen blocks over it, and all that joins it
    H = built[a[:, 65 - Y0:80 - Y0, :]]
    tall, wall = H[:, 11:14].any(1) & H[:, 0:3].all(1), H[:, 0:3].all(1)
    for _ in range(14):
        tall = dilate(tall, 1) & wall
    B |= tall
    for e in garrison:
        if e.get('vehicle') and e['y'] < 70:
            B[e['x'] + R - 1:e['x'] + R + 2, e['z'] + R - 1:e['z'] + R + 2] = 1
    near, far = dilate(B, 2), dilate(B, 4)
    r = random.Random(65)
    W = wet[g] & (dilate(F, 1))
    for x, z in np.argwhere(far & (F | W)):
        p = (int(x) - R, int(z) - R)
        yard = near[x, z]
        t.set(p[0], 64, p[1], 'minecraft:' + (r.choice(('gravel', 'coarse_dirt', 'cobblestone', 'gravel')) if yard else 'grass_block[snowy=false]'))
        if crop[u[x, z]]:
            t.set(p[0], 65, p[1], AIR)
        stats['field turned to yard' if yard else 'field turned to grass'] += 1
    return int(F.sum())


def main():
    folder, meta = sys.argv[1], json.load(open(sys.argv[2]))
    t, stats = template_io.Template(folder), collections.Counter()
    if '--torches' not in sys.argv:
        for x0, y0, z0, x1, y1, z1 in REMAINS:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    for y in range(y0, y1 + 1):
                        if t.get(x, y, z) not in (AIR, None):
                            t.set(x, y, z, AIR); stats['old remains'] += 1
        for p, s in JOINED:
            assert 'air' in t.get(*p) or 'light' in t.get(*p) or 'pane' in t.get(*p), (p, t.get(*p))
            stats['joined'] += t.set(*p, 'minecraft:' + s)
        a, names = whole(folder)
        stats['fields'] = fields(t, a, names, meta, json.load(open(os.path.join(folder, 'garrison.json')))['entries'], stats)
    else:
        a, names = whole(folder)
    torches(t, a, names, stats)
    stats['chunks saved'] = t.save(folder)
    print(json.dumps(stats))


if __name__ == '__main__':
    main()
