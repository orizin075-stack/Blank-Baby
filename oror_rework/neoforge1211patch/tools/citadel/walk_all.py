"""python3 walk_all.py <citadel template dir> [mend]: (r114) the finished template itself walked on foot, from the field before the south gate through the
town's wall, the streets, the ward's wall and the court: which posts, beds and chests nobody comes to, and which leaves of the street's trees have grown into the houses.
With mend: those leaves go, and the two window boxes between which a house's door in the south-west was shut in."""
import collections, json, os, sys, time
import numpy as np
import template_io

R, Y0, Y1 = int(os.environ.get('R', 344)), int(os.environ.get('Y0', 62)), 160
BOXES = [(-240, -179), (-237, -179)]
FREE = ('torch', 'button', 'lever', 'plate', 'carpet', 'banner', 'sign', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'azure', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'fern', 'sapling', 'vine', 'rail', 'tripwire',
        'mushroom', 'wheat', 'carrots', 'potatoes', 'beetroots', 'sugar_cane', 'sweet_berry', 'cobweb', 'petals', 'roots', 'candle', 'light', 'structure_void', 'snow', 'bush', 'coral_fan', 'item_frame', 'pointed_dripstone', 'glow_lichen', 'redstone_wire')


def tall(state):
    """How much of its cell what stands there fills (1.5: a fence; 9: nothing one goes into)."""
    n, q = state.split(':', 1)[1], {}
    if '[' in n:
        n, p = n[:-1].split('[', 1)
        q = dict(v.split('=') for v in p.split(','))
    if n in ('air', 'cave_air', 'water', 'bubble_column', 'ladder', 'short_grass', 'tall_grass', 'scaffolding') or 'door' in n and 'iron_door' not in n:
        return 0
    if n == 'lava' or n == 'fire':
        return 9
    if n.endswith('_stairs'):
        return .5 if q.get('half') == 'bottom' else 1
    if n.endswith('_slab'):
        return .5 if q.get('type') == 'bottom' else 1
    if 'lantern' in n and 'sea' not in n and 'jack' not in n or n in ('chain', 'end_rod', 'bell'):
        return .6 if q.get('hanging') != 'true' else 0
    if n.endswith('campfire') or n.endswith('_bed') or n.endswith('skull') or n.endswith('head') and 'piston' not in n:
        return .5
    if n.endswith('_wall') or n.endswith('fence'):
        return 1.5
    if n.endswith('fence_gate') or n in ('grass_block', 'dirt_path', 'farmland', 'snow_block', 'mushroom_stem', 'rose_quartz') or n.endswith('mushroom_block'):
        return 0 if n.endswith('gate') else 1
    return 0 if any(a in n for a in FREE) else 1


def load(t):
    """[x + R, y - Y0, z + R] -> number of the state; and the states."""
    ids, names = {'minecraft:air': 0}, ['minecraft:air']
    g = np.zeros((2 * R, Y1 - Y0, 2 * R), np.uint16)
    for cx in range(-R >> 4, R >> 4):
        for cz in range(-R >> 4, R >> 4):
            for sy in range(Y0 >> 4, (Y1 + 15) >> 4):
                s = t._section(cx, cz, sy, False) if t.has_chunk(cx, cz) else None
                if s is None:
                    continue
                m = np.array([ids.setdefault(k, len(ids)) for k in s[0]], np.uint16)
                a = m[s[1]].reshape(16, 16, 16).transpose(2, 0, 1)          # y z x -> x y z
                lo, hi = max(sy * 16, Y0), min(sy * 16 + 16, Y1)
                if lo < hi and 0 <= cx * 16 + R and cx * 16 + R + 16 <= 2 * R and 0 <= cz * 16 + R and cz * 16 + R + 16 <= 2 * R:
                    g[cx * 16 + R:cx * 16 + R + 16, lo - Y0:hi - Y0, cz * 16 + R:cz * 16 + R + 16] = a[:, lo - sy * 16:hi - sy * 16]
    return g, sorted(ids, key=ids.get)


def walk(V, ladder, water, start):
    """What one comes to on foot from start: a step of one, a ladder, water, a fall of twelve."""
    nx, ny, nz = V.shape
    W = (V * 10).astype(np.uint8).tobytes()
    up = (ladder | water).tobytes()
    lad = ladder.tobytes()
    X, Y = ny * nz, nz
    seen = bytearray(nx * ny * nz)
    s = start[0] * X + start[1] * Y + start[2]
    seen[s] = 1
    q = collections.deque([s])
    while q:
        i = q.popleft()
        y, z = i // Y % ny, i % nz
        if not (X <= i < (nx - 1) * X and 1 <= z < nz - 1 and 2 <= y < ny - 3):
            continue
        out = []
        for d in (X, -X, 1, -1):
            j = i + d
            if W[j] <= 6 and W[j + Y] == 0:
                out.append(j)
            elif W[j] <= 10 and W[i + 2 * Y] == 0 and W[j + Y] <= 6 and W[j + 2 * Y] == 0:
                out.append(j + Y)
        if up[i]:
            out += [i + d for d in (Y, -Y) if W[i + d] <= 6 and W[i + d + Y] == 0]
        elif lad[i - Y]:
            out.append(i - Y)
        for j in out:
            f = 0
            while f < 13 and j >= 2 * Y and not up[j] and W[j] == 0 and W[j - Y] == 0 and not lad[j - Y] and j // Y % ny > 1:
                j, f = j - Y, f + 1
            if f <= 12 and W[j - Y] != 90 and not seen[j]:
                seen[j] = 1
                q.append(j)
    return np.frombuffer(bytes(seen), np.uint8).reshape(nx, ny, nz).astype(bool)


def leaves_indoors(g, names):
    """Leaves with a floor of a house under them, its ceiling over them and its walls round them; and what stands in a ladder's way."""
    base = [n.split(':', 1)[1].split('[')[0] for n in names]
    leaf = np.array([b.endswith('_leaves') for b in base])[g]
    house = np.array([any(k in b for k in ('planks', 'stairs', 'slab', 'terracotta', 'concrete', 'quartz', 'bricks', 'glass', 'deepslate', 'stripped', 'tuff', 'andesite', 'copper')) and 'dirt' not in b for b in base])[g]
    ladder = np.array([b == 'ladder' for b in base])[g]
    tree = np.array([b.endswith('_leaves') or b.endswith('_log') or b == 'air' or 'torch' in b or 'lantern' in b or 'carpet' in b for b in base])[g]
    out = []
    for x, y, z in zip(*np.nonzero(leaf)):
        if y < 3 or y > g.shape[1] - 9 or not (12 < x < g.shape[0] - 12 and 12 < z < g.shape[2] - 12):
            continue
        if ladder[x, y - 1, z] or ladder[x, y - 2, z]:
            out.append((x, y, z))
            continue

        def hit(dx, dy, dz, far):
            for i in range(1, far + 1):
                p = x + dx * i, y + dy * i, z + dz * i
                if not tree[p]:
                    return bool(house[p])
            return False
        if hit(0, 1, 0, 5) and hit(0, -1, 0, 3) and hit(1, 0, 0, 9) and hit(-1, 0, 0, 9) and hit(0, 0, 1, 9) and hit(0, 0, -1, 9):
            out.append((x, y, z))
    return [(int(x) - R, int(y) + Y0, int(z) - R) for x, y, z in out]


if __name__ == '__main__':
    T = time.time()
    t = template_io.Template(sys.argv[1])
    g, names = load(t)
    if sys.argv[2:] == ['mend']:
        L = leaves_indoors(g, names)
        n = sum(t.set(*p, 'minecraft:air') for p in L)
        for p in BOXES:
            if 'stairs' in t.get(p[0], 65, p[1]):
                n += t.set(p[0], 65, p[1], 'minecraft:air')
        t.save(sys.argv[1])
        print('leaves in the houses', len(L), 'cells mended', n)
        t = template_io.Template(sys.argv[1])
        g, names = load(t)
    V = np.array([tall(n) for n in names], np.float32)[g]
    base = np.array([n.split(':', 1)[1].split('[')[0] for n in names])
    seen = walk(V, (base == 'ladder')[g], (base == 'water')[g], (R, 65 - Y0, R + 335))
    def near(x, y, z, r=1):
        a, b, c = x + R, y - Y0, z + R
        return seen[max(0, a - r):a + r + 1, max(0, b - 1):b + 2, max(0, c - r):c + r + 1].any()

    G = [e for e in json.load(open(os.path.join(sys.argv[1], 'garrison.json')))['entries'] if max(abs(e['x']), abs(e['z'])) < R - 8 and Y0 < e['y'] < Y1 - 4]
    bad = [e for e in G if not near(e['x'], e['y'], e['z'])]
    print('reached', int(seen.sum()), 'posts', len(G), 'out of reach', len(bad), collections.Counter((e['role'], e.get('post')) for e in bad).most_common(8), [(e['x'], e['y'], e['z']) for e in bad][:40])
    for what, m in (('beds', np.array(['_bed[' in n and 'part=foot' in n for n in names])), ('chests', np.isin(base, ('chest', 'barrel', 'trapped_chest')))):
        P = [(int(x) - R, int(y) + Y0, int(z) - R) for x, y, z in zip(*np.nonzero(m[g]))]
        no = [p for p in P if not near(*p)]
        print(what, len(P), 'out of reach', len(no), no[:60])
    print(round(time.time() - T, 1), 's')
