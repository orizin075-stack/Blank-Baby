"""render.py: quick pictures of the capital's template (r88), to look at what a tool did or what stands oddly.

    python3 render.py <template dir> <out.png> x0 x1 y0 y1 z0 z1 [view]
view: 'n' 's' 'e' 'w' (an elevation looking that way: the first block met along the view, darker further in),
'top' (from above), 'iso' (from the south-east, 45 degrees round and about 35 down).
"""
import sys, numpy as np
from PIL import Image
import grid

COLORS = [('water', (50, 90, 200)), ('lava', (230, 100, 20)), ('grass_block', (95, 150, 60)), ('leaves', (60, 120, 40)),
          ('dirt', (125, 90, 60)), ('farmland', (110, 75, 45)), ('sand', (220, 205, 150)), ('gravel', (130, 125, 120)),
          ('glass', (190, 220, 230)), ('copper', (90, 160, 140)), ('prismarine', (40, 90, 80)), ('deepslate', (70, 70, 75)),
          ('blackstone', (45, 40, 45)), ('obsidian', (25, 15, 35)), ('quartz', (235, 230, 220)), ('bricks', (150, 75, 60)),
          ('wool', (180, 40, 40)), ('planks', (160, 120, 75)), ('log', (100, 75, 45)), ('wood', (100, 75, 45)),
          ('andesite', (140, 140, 140)), ('stone', (125, 125, 125)), ('cobble', (115, 115, 115)), ('gold', (230, 190, 50)),
          ('lantern', (255, 210, 120)), ('torch', (255, 200, 90)), ('terracotta', (160, 90, 70)), ('tuff', (110, 110, 100)),
          ('mud', (110, 90, 80)), ('iron', (210, 210, 210)), ('snow', (245, 245, 250)), ('red_', (170, 40, 40)), ('blue_', (40, 60, 170)),
          ('white_', (230, 230, 230)), ('black_', (30, 30, 30)), ('', (200, 0, 200))]
AIR = ('air', 'cave_air', 'void_air', 'light')


def palette(names):
    out = np.zeros((len(names), 3), np.float32)
    for i, n in enumerate(names):
        b = n.split('[')[0].split(':')[-1]
        if b in AIR:
            continue
        for k, c in COLORS:
            if k in b:
                out[i] = c
                break
    return out


def render(g, x0, x1, y0, y1, z0, z1, view, scale=3):
    ids = g.ids[x0 - grid.X0:x1 - grid.X0 + 1, y0 - grid.Y0:y1 - grid.Y0 + 1, z0 - grid.Z0:z1 - grid.Z0 + 1]
    pal = palette(g.names)
    solid = pal[ids].sum(-1) > 0
    col = pal[ids]
    if view == 'iso':
        # step through depth: cells (x, y, z) shown at screen (x - z, y*1.2 + (x + z)/2) from the south-east (+x +z)
        nx, ny, nz = ids.shape
        W, Hh = nx + nz, int(ny * 1.2 + (nx + nz) / 2) + 2
        img = np.full((Hh, W, 3), 235, np.float32)
        depth = np.full((Hh, W), -1e9)
        xs, ys, zs = np.nonzero(solid)
        sx = (xs - zs + nz - 1).astype(int)
        sy = (ny * 1.2 - ys * 1.2 + (xs + zs) / 2).astype(int)
        d = xs + zs + ys * 0.01
        order = np.argsort(d)
        shade = np.clip(0.55 + 0.45 * (ys / max(1, ny)), 0, 1)
        for dy in (0, 1):
            yy = np.clip(sy[order] - dy, 0, Hh - 1)
            img[yy, sx[order]] = col[xs[order], ys[order], zs[order]] * shade[order, None]
        out = img
    else:
        # axis to look along, and the screen's horizontal axis
        if view == 'top':
            a = np.flip(solid, 1)
            first = np.argmax(a, axis=1)
            has = a.any(axis=1)
            c = np.flip(col, 1)
            ii, kk = np.indices(first.shape)
            out = c[ii, first, kk] * (1 - 0.5 * first[..., None] / a.shape[1])
            out[~has] = 235
            out = out.transpose(1, 0, 2)          # rows z (north at top), columns x
        else:
            if view in ('n', 's'):
                a, c = solid, col                 # [x, y, z], look along z
                if view == 'n':
                    a, c = np.flip(a, 2), np.flip(c, 2)
                    a, c = np.flip(a, 0), np.flip(c, 0)
                first = np.argmax(a, axis=2)
                has = a.any(axis=2)
                ii, jj = np.indices(first.shape)
                out = c[ii, jj, first] * (1 - 0.6 * first[..., None] / a.shape[2])
            else:
                a, c = solid.transpose(2, 1, 0), col.transpose(2, 1, 0, 3)   # [z, y, x], look along x
                if view == 'w':
                    a, c = np.flip(a, 2), np.flip(c, 2)
                else:
                    a, c = np.flip(a, 0), np.flip(c, 0)
                first = np.argmax(a, axis=2)
                has = a.any(axis=2)
                ii, jj = np.indices(first.shape)
                out = c[ii, jj, first] * (1 - 0.6 * first[..., None] / a.shape[2])
            out[~has] = 235
            out = np.flip(out.transpose(1, 0, 2), 0)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


if __name__ == '__main__':
    import pickle, os
    src, dst = sys.argv[1], sys.argv[2]
    x0, x1, y0, y1, z0, z1 = map(int, sys.argv[3:9])
    view = sys.argv[9] if len(sys.argv) > 9 else 'iso'
    if os.path.isdir(src) and os.path.exists(os.path.join(src, 'ids.npy')):
        g = grid.Grid(np.load(os.path.join(src, 'ids.npy')), pickle.load(open(os.path.join(src, 'names.pkl'), 'rb')))
    else:
        g = grid.load(src)
    render(g, x0, x1, y0, y1, z0, z1, view).save(dst)
