"""gables.py <template dir> [report.json]: the capital's gable ends walled up (r89, the user on r88's pictures: "画像の屋根
ぶっ壊れてない" "空いてるじゃん前から言ってる通り"). Run after closegaps.py.

closegaps.py (r88) closed the roofs' slopes, but the buildings of the original map stop their end walls at the eaves: the
triangle under each pitched roof, between its two slopes and over the end wall, is open, so from either end the roof is a
hollow shell one can see into and through (the north-west fortress's roof showed its lit attic in r88's picture, the
east halls their stepped undersides). Each such triangle is filled, row by row from the wall's top upwards, with the wall's
own stone: in a vertical slice (along x at each z, and along z at each x), a run of empty cells is filled when it lies
between two blocks of the roof, every cell under it is solid (the wall's top, or the row filled before), and the roof
goes on up and inward from both ends (a gable narrows to its ridge; the valley between two roofs widens and is left).
"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid, template_io

EMPTY = ('air', 'cave_air')
SOFT = ('air', 'cave_air', 'light', 'water', 'lava', 'torch', 'wall_torch', 'lantern', 'chain', 'ladder', 'vine', 'glass_pane',
        'cobweb', 'banner', 'sign', 'carpet', 'button', 'candle', 'flower_pot', 'leaves', 'fence', 'grass', 'fern', 'bars')
ROOF = ('bricks', 'tiles', 'prismarine', 'copper', 'deepslate', 'blackstone', 'planks', 'quartz', 'andesite', 'diorite',
        'granite', 'cobblestone', 'calcite', 'terracotta', 'concrete', 'sandstone', 'purpur', 'obsidian', 'tuff', 'basalt',
        'stone', 'mud_brick', 'nether_brick', 'wood', 'log')


def base(n):
    return n.split('[')[0].split(':')[-1]


def main():
    folder = sys.argv[1]
    g = grid.load(folder)
    t = template_io.Template(folder)
    names = g.names
    soft = np.array([any(k == base(n) or k in base(n) for k in SOFT) for n in names])
    # small things on a wall's top or under the roof (torches, lanterns, candles, chains, cobwebs) are walled in with it
    LOOSE = ('torch', 'lantern', 'candle', 'chain', 'cobweb', 'button', 'carpet', 'flower_pot', 'light')
    empty = np.array([base(n) in EMPTY or any(k in base(n) for k in LOOSE) for n in names])
    empty0 = np.array([base(n) in EMPTY for n in names])
    loose = np.array([any(k in base(n) for k in LOOSE) for n in names])
    roof = np.array([any(k in base(n) for k in ROOF) and not soft[i] for i, n in enumerate(names)])
    keep = set()
    for e in json.load(open(os.path.join(folder, 'garrison.json')))['entries']:
        for dy in (0, 1, 2):
            keep.add((int(e['x']), int(e['y']) + dy, int(e['z'])))
    ids = g.ids                       # [x, y, z]
    y0 = template_io.GROUND + 4 - grid.Y0
    report = collections.Counter()
    kinds = collections.Counter()
    filled = {}

    def solid_id(i):
        return not soft[i]

    for axis in (0, 2):               # slices along x (fixed z), then along z (fixed x)
        A = ids if axis == 0 else ids.transpose(2, 1, 0)   # [u, y, w]: u runs along the slice, w picks the slice
        nu, ny, nw = A.shape
        for w in range(nw):
            col = A[:, :, w]
            if not roof[col[:, y0:]].any():
                continue
            S = ~soft[col]                       # solid [u, y]
            T = S | (loose[col] & ~empty0[col])  # the roof's shape, a torch or lantern on it counted in
            E = empty[col]
            R = roof[col]
            for y in range(y0, ny - 1):
                row_e = E[:, y]
                if not row_e.any():
                    continue
                u = 0
                while u < nu:
                    if not row_e[u]:
                        u += 1
                        continue
                    a = u
                    while u < nu and row_e[u]:
                        u += 1
                    b = u - 1                    # run a..b of empty cells
                    L, Rt = a - 1, b + 1
                    n = b - a + 1
                    if L < 0 or Rt >= nu or n > 60 or not (R[L, y] and R[Rt, y]):
                        continue
                    if not S[a:b + 1, y - 1].all():
                        continue
                    # the roof goes on up and inward from both ends (or the run is the ridge's last cells)
                    if n > 2 and not (T[L + 1, y + 1] and T[Rt - 1, y + 1]):
                        continue
                    # the ridge's last cells are roofed over (a crenel between two merlons is open to the sky)
                    if n <= 2 and not T[a:b + 1, y + 1].all():
                        continue
                    # both ends are a roof's slope: open above on the outside (a window's or a door's jambs have the
                    # wall going on up beside them, a terrace's pillars their entablature)
                    if L - 1 < 0 or Rt + 1 >= nu or T[L - 1, y + 1] or T[Rt + 1, y + 1]:
                        continue
                    # under a roof: over the run's middle the ridge closes it within thirty blocks (a terrace's
                    # floor by a wall has the open sky over it)
                    mid = (a + b) // 2
                    if not T[mid, y + 1:min(ny, y + 31)].any():
                        continue
                    # a gable sits on a wall: under the run's first row, the slice is solid down three blocks
                    if not S[a:b + 1, y - 3:y].all():
                        continue
                    for k in range(a, b + 1):
                        x, z = (k, w) if axis == 0 else (w, k)
                        wx, wy, wz = x + grid.X0, y + grid.Y0, z + grid.Z0
                        if (wx, wy, wz) in keep or abs(wx) <= 75 and abs(wz) <= 125:   # the palace (palace.py) is whole
                            continue
                        below = col[k, y - 1]
                        if not roof[below]:
                            below = col[L, y]
                        state = names[below]
                        if '[' in state and ('stairs' in state or 'slab' in state):
                            state = state.split('[')[0]
                            state = state.replace('_stairs', '').replace('_slab', '')
                            state = {'minecraft:brick': 'minecraft:bricks', 'minecraft:stone_brick': 'minecraft:stone_bricks',
                                     'minecraft:deepslate_tile': 'minecraft:deepslate_tiles'}.get(state, state)
                        filled[(wx, wy, wz)] = state
                        col[k, y] = below            # so the next row up sees it as solid
                        S[k, y] = True
                        T[k, y] = True
                        E[k, y] = False
                        R[k, y] = roof[below]
                    report['gableRows'] += 1
    # the slit under a jettied gable (the halls by the outer gates: the gable's wall set two blocks out over the end
    # wall below it and a row of air between them, the sky seen through the hall along it): the row closed, from the end
    # wall's top out under the gable's foot, in the gable's stone
    G = ~soft[ids]
    for (x, y, z) in filled:
        G[x - grid.X0, y - grid.Y0, z - grid.Z0] = True
    nx, ny, nz = ids.shape
    slit = {}
    tile = np.array([any(k in base(n) for k in ('copper', 'deepslate_tile', 'prismarine')) or base(n) in ('bricks', 'brick_stairs', 'brick_slab')
                     for n in names])
    tiled = tile[ids]
    for y in range(y0 + 2, ny - 8):
        # a gable's foot: six solid blocks up, air under it
        foot = G[:, y:y + 6, :].all(1) & ~G[:, y - 1, :]
        for x, z in zip(*np.nonzero(foot)):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for k in (1, 2, 3):
                    X, Z = x + dx * k, z + dz * k
                    if not (0 <= X < nx and 0 <= Z < nz) or G[X, y - 1, Z]:
                        break
                    if (G[X, y - 4:y - 1, Z].all() and not G[X, y, Z] and ids[X, y - 2, Z] == ids[x, y, z] and roof[ids[x, y, z]]
                            and 0 <= X + dx < nx and 0 <= Z + dz < nz and not G[X + dx, y - 1, Z + dz]
                            and 0 <= x - dx < nx and 0 <= z - dz < nz and not G[x - dx, y - 1, z - dz]
                            and tiled[min(x, X):max(x, X) + 1, y:min(ny, y + 25), min(z, Z):max(z, Z) + 1].any()):
                        for j in range(0, k + 1):
                            wx, wy, wz = x + dx * j + grid.X0, y - 1 + grid.Y0, z + dz * j + grid.Z0
                            if (wx, wy, wz) not in keep and not (abs(wx) <= 75 and abs(wz) <= 125):
                                slit[(wx, wy, wz)] = names[ids[x, y, z]]
                        break
    for k, v in slit.items():
        filled.setdefault(k, v)
    report['slitBlocks'] = len(slit)
    print('slits', len(slit), collections.Counter((k[0] // 64 * 64, k[2] // 64 * 64) for k in slit).most_common(12))
    for (x, y, z), s in filled.items():
        t.set(x, y, z, s)
        kinds[base(s)] += 1
    t.save()
    out = {'gableBlocks': len(filled) - report['slitBlocks'], 'slitBlocks': report['slitBlocks'], 'gableRows': report['gableRows'], 'kinds': dict(kinds.most_common(12))}
    print(json.dumps(out))
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
