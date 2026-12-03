"""closegaps.py <template dir> [report.json]: the capital's roofs closed, and what hung on nothing given something to hang
on (r88, the user: "城の構造もおかしい 少し改良").

Looked at whole (grid.py, render.py), the capital as the original map built it had:
  * roofs of single diagonal lines of blocks, each row touching the next only at an edge: from below and from the side the
    sky shows through every roof in stripes, and the rain falls in. Some 42,000 such steps, in the town's halls, the
    fortresses, the gatehouses and the towers' caps. Each is closed with a block of the roof's own kind under the upper
    row (inside the roof), where the cell under it is empty and the cell over the lower row is open sky or room: a step.
    Only full blocks of building stone, brick, tile, copper and plank are taken for roofs (no stairs or slabs, which close
    their own steps, nor fences, glass, leaves, wool or logs), and nothing under the ground.
  * ladders in the middle of rooms, against nothing (874 rungs in 51 shafts): turned to a wall beside them where there is
    one, else given a pillar of the building's own stone behind them;
  * the royal banners over the throne hanging in the air under the canopy: a block of the canopy behind each;
  * the ballroom's chandeliers (and a few lanterns of the undercroft) hanging from nothing, nine blocks under the ceiling:
    hung from it on chains.
Nothing is put where a soldier or a townsman stands (garrison.json) or where the guns fire through (the posts' cells).
"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid, template_io

EMPTY = ('air', 'cave_air')
YES = ('bricks', 'tiles', 'prismarine', 'copper', 'deepslate', 'blackstone', 'planks', 'quartz', 'andesite', 'diorite',
       'granite', 'cobblestone', 'calcite', 'terracotta', 'concrete', 'sandstone', 'purpur', 'obsidian', 'tuff', 'basalt')
NOT = ('stairs', 'slab', 'fence', 'wall', 'pane', 'glass', 'leaves', 'torch', 'lantern', 'chain', 'door', 'trapdoor', 'button',
       'plate', 'carpet', 'sign', 'banner', 'bars', 'rod', 'candle', 'pot', 'head', 'skull', 'bed', 'log', 'wood', 'wool',
       'chest', 'barrel', 'furnace', 'table', 'anvil', 'bell', 'ore')
D = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


def base(n):
    return n.split('[')[0].split(':')[-1]


def props(n):
    return dict(p.split('=') for p in n[n.index('[') + 1:-1].split(',')) if '[' in n else {}


def full(n):
    b = base(n)
    return any(k in b for k in YES) and not any(k in b for k in NOT)


def main():
    folder = sys.argv[1]
    g = grid.load(folder)
    t = template_io.Template(folder)
    keep = set()
    for e in json.load(open(os.path.join(folder, 'garrison.json')))['entries']:
        for dy in (0, 1, 2):
            keep.add((int(e['x']), int(e['y']) + dy, int(e['z'])))
    F = g.mask(full)
    F[:, :template_io.GROUND - grid.Y0 + 1, :] = False
    A = g.mask(lambda n: base(n) in EMPTY)
    report = collections.Counter()
    kinds = collections.Counter()
    edits = {}

    def put(x, y, z, state, why):
        if (x, y, z) in keep or (x, y, z) in edits:
            return False
        edits[(x, y, z)] = state
        report[why] += 1
        return True

    # 1. the roofs' steps
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        up, lo = F[:, 1:, :], F[:, :-1, :]
        lo_s = np.roll(np.roll(lo, -dx, 0), -dz, 2)
        beside = np.roll(np.roll(A[:, 1:, :], -dx, 0), -dz, 2)
        m = up & lo_s & A[:, :-1, :] & beside
        m[0, :, :] = m[-1, :, :] = False
        m[:, :, 0] = m[:, :, -1] = False
        for x, y, z in zip(*np.nonzero(m)):
            state = g.names[g.ids[x, y + 1, z]]
            if put(int(x) + grid.X0, int(y) + grid.Y0, int(z) + grid.Z0, state, 'roofSteps'):
                kinds[base(state)] += 1

    def solid_at(x, y, z):
        n = g.at(x, y, z)
        return n is not None and base(n) not in EMPTY + ('light', 'water', 'ladder') and not any(
            k in base(n) for k in ('torch', 'lantern', 'banner', 'sign', 'carpet', 'button', 'chain'))

    def material(x, y, z):
        c = collections.Counter()
        for a in range(-3, 4):
            for b in range(-3, 4):
                for h in range(-2, 3):
                    n = g.at(x + a, y + h, z + b)
                    if n and full(n):
                        c[n.split('[')[0]] += 1
        return c.most_common(1)[0][0] if c else 'minecraft:stone_bricks'

    # 2. ladders, 3. wall banners
    for i, n in enumerate(g.names):
        b = base(n)
        if not (b == 'ladder' or b.endswith('wall_banner')):
            continue
        for x, y, z in zip(*np.nonzero(g.ids == i)):
            x, y, z = int(x) + grid.X0, int(y) + grid.Y0, int(z) + grid.Z0
            p = props(n)
            fx, fz = D[p['facing']]
            if solid_at(x - fx, y, z - fz):
                continue
            if b == 'ladder':
                turned = None
                for f, (ax, az) in D.items():
                    if solid_at(x - ax, y, z - az):
                        turned = f
                        break
                if turned:
                    p['facing'] = turned
                    put(x, y, z, n.split('[')[0] + '[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']', 'laddersTurned')
                    continue
            bx, bz = x - fx, z - fz
            if base(g.at(bx, y, bz)) in EMPTY:
                put(bx, y, bz, material(bx, y, bz), 'laddersBacked' if b == 'ladder' else 'bannersBacked')
    # 4. hanging lanterns
    for i, n in enumerate(g.names):
        if base(n) not in ('lantern', 'soul_lantern') or props(n).get('hanging') != 'true':
            continue
        for x, y, z in zip(*np.nonzero(g.ids == i)):
            x, y, z = int(x) + grid.X0, int(y) + grid.Y0, int(z) + grid.Z0
            if not base(g.at(x, y + 1, z)) in EMPTY:
                continue
            top = None
            for h in range(1, 13):
                if solid_at(x, y + h, z):
                    top = y + h
                    break
            if top is not None:
                for yy in range(y + 1, top):
                    put(x, yy, z, 'minecraft:chain[axis=y,waterlogged=false]', 'chainLinks')
                report['lanternsHung'] += 1
            elif solid_at(x, y - 1, z):
                put(x, y, z, n.replace('hanging=true', 'hanging=false'), 'lanternsStood')
    # 5. the quartz landings hanging off the outer wall's face by the north and south gates (four, eighteen blocks over
    # the grass, touching the wall only at an edge): taken down
    from scipy import ndimage
    solid = ~g.mask(lambda n: base(n) in EMPTY + ('light', 'water', 'lava', 'void_air'))
    lab, _ = ndimage.label(solid)
    grounded = set(np.unique(lab[:, :template_io.GROUND - grid.Y0 + 1, :]).tolist())
    for c, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None or c in grounded:
            continue
        x0, z0 = sl[0].start + grid.X0, sl[2].start + grid.Z0
        x1, z1 = sl[0].stop - 1 + grid.X0, sl[2].stop - 1 + grid.Z0
        if min(abs(z0), abs(z1)) <= 470 and min(abs(x0), abs(x1)) <= 470:
            continue
        cells = np.argwhere(lab[sl] == c)
        names = [g.names[g.ids[sl][tuple(p)]] for p in cells]
        if sum('quartz' in base(n) for n in names) * 2 < len(names):
            continue
        for p in cells:
            put(int(p[0] + sl[0].start + grid.X0), int(p[1] + sl[1].start + grid.Y0), int(p[2] + sl[2].start + grid.Z0), 'minecraft:air', 'hangingLandingBlocks')
    for (x, y, z), s in edits.items():
        t.set(x, y, z, s)
    t.save()
    out = {'edits': len(edits), **report, 'roofKinds': dict(kinds.most_common(12))}
    print(json.dumps(out))
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
