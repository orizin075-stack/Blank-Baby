#!/usr/bin/env python3
"""nbtshot.py <colors.json> <out.png> <view> <plan.nbt>@x,y,z [...] : pictures of plans before the game has them, with worldshot's own light. (r113)
view: se | sw | ne | front | top, optionally :dist (how far off, 1 = all of it in the picture); --ground <block> what they stand on."""
import gzip
import io
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shot  # noqa: E402


def rd(f):
    raw = open(f, 'rb').read(); b = io.BytesIO(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    r = b.read

    def tag(t):
        if t in (1, 2, 3, 4, 5, 6):
            c, n = {1: ('>b', 1), 2: ('>h', 2), 3: ('>i', 4), 4: ('>q', 8), 5: ('>f', 4), 6: ('>d', 8)}[t]; return struct.unpack(c, r(n))[0]
        if t == 7: return r(struct.unpack('>i', r(4))[0])
        if t == 8: return r(struct.unpack('>H', r(2))[0]).decode('utf8', 'replace')
        if t == 9:
            k = r(1)[0]; n = struct.unpack('>i', r(4))[0]; return [tag(k) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                k = r(1)[0]
                if k == 0: return o
                n = r(struct.unpack('>H', r(2))[0]).decode(); o[n] = tag(k)
        n = struct.unpack('>i', r(4))[0]; return struct.unpack('>%d%s' % (n, 'i' if t == 11 else 'q'), r(n * (4 if t == 11 else 8)))
    r(1); r(struct.unpack('>H', r(2))[0]); o = tag(10)
    if 'cells' in o:                                                    # the castles' own form (structgen, dense)
        w, h, d = o['size']; o['blocks'] = []; i = 0
        for v in o['cells']:
            n, s = v >> 12, v & 4095
            if s: o['blocks'] += [{'pos': (q % w, q // (w * d), q // w % d), 'state': s - 1} for q in range(i, i + n)]
            i += n
    return o


LIGHT = {'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14, 'soul_wall_torch': 10, 'soul_torch': 10, 'campfire': 15, 'soul_campfire': 10, 'glowstone': 15, 'sea_lantern': 15, 'shroomlight': 15, 'lava': 15, 'jack_o_lantern': 15,
         'magma_block': 3, 'end_rod': 14, 'candle': 9, 'redstone_lamp': 15, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'amethyst_cluster': 5, 'crying_obsidian': 10, 'fire': 15, 'soul_fire': 10}
SIDE = {'north': lambda a, y0, y1: (a, y0, 0, 16 - a, y1, 8), 'south': lambda a, y0, y1: (a, y0, 8, 16 - a, y1, 16), 'west': lambda a, y0, y1: (0, y0, a, 8, y1, 16 - a), 'east': lambda a, y0, y1: (8, y0, a, 16, y1, 16 - a)}
CCW = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}; OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


def half(f, y0, y1):
    return {'north': (0, y0, 0, 16, y1, 8), 'south': (0, y0, 8, 16, y1, 16), 'west': (0, y0, 0, 8, y1, 16), 'east': (8, y0, 0, 16, y1, 16)}[f]


def shape(n, p):
    """(kind, boxes) of a state."""
    if n in ('water', 'lava'): return 1, []
    if n.endswith('_stairs'):
        top = p.get('half') == 'top'; a, b = (8, 16) if top else (0, 8); c, d = (0, 8) if top else (8, 16); f = p.get('facing', 'north'); s = p.get('shape', 'straight')
        hb = list(half(f, c, d)); out = [(0, a, 0, 16, b, 16)]
        side = CCW[f] if 'left' in s else OPP[CCW[f]]
        if s.startswith('outer'):
            q = half(side, c, d); hb = [max(hb[0], q[0]), c, max(hb[2], q[2]), min(hb[3], q[3]), d, min(hb[5], q[5])]
        out.append(tuple(hb))
        if s.startswith('inner'):
            q = half(side, c, d); o = half(OPP[f], c, d); out.append((max(o[0], q[0]), c, max(o[2], q[2]), min(o[3], q[3]), d, min(o[5], q[5])))
        return 0, out
    if n.endswith('_slab'):
        t = p.get('type', 'bottom'); return 0, [] if t == 'double' else [(0, 8, 0, 16, 16, 16) if t == 'top' else (0, 0, 0, 16, 8, 16)]
    if n.endswith('_wall') and 'torch' not in n:
        o = [(4, 0, 4, 12, 16, 12)] if p.get('up', 'true') == 'true' else []
        return 0, o + [SIDE[d](5, 0, 16 if p.get(d) == 'tall' else 14) for d in SIDE if p.get(d, 'none') != 'none'] or [(4, 0, 4, 12, 16, 12)]
    if n.endswith('_fence_gate'):
        return 0, [(0, 5, 7, 16, 15, 9) if p.get('facing') in ('north', 'south') else (7, 5, 0, 9, 15, 16)]
    if n.endswith('_fence'):
        return 0, [(6, 0, 6, 10, 16, 10)] + [SIDE[d](7, 6, 9) for d in SIDE if p.get(d) == 'true'] + [SIDE[d](7, 12, 15) for d in SIDE if p.get(d) == 'true']
    if n.endswith('_pane') or n == 'iron_bars':
        return 0, [(7, 0, 7, 9, 16, 9)] + [SIDE[d](7, 0, 16) for d in SIDE if p.get(d) == 'true']
    if n.endswith('_trapdoor'):
        if p.get('open') == 'true':
            return 0, [{'north': (0, 0, 13, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 3), 'west': (13, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 3, 16, 16)}[p.get('facing', 'north')]]
        return 0, [(0, 13, 0, 16, 16, 16) if p.get('half') == 'top' else (0, 0, 0, 16, 3, 16)]
    if n.endswith('_door'):
        return 0, [{'north': (0, 0, 13, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 3), 'west': (13, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 3, 16, 16)}[p.get('facing', 'north')]]
    if n == 'ladder' or n.endswith('vine') and n != 'cave_vines':
        f = p.get('facing') or next((OPP[d] for d in SIDE if p.get(d) == 'true'), 'north')
        return 2, [{'north': (0, 0, 14, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 2), 'west': (14, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 2, 16, 16)}[f]]
    if n.endswith('carpet') or n.endswith('pressure_plate') or n == 'snow' and p.get('layers', '1') == '1' or n == 'lily_pad': return 2, [(0, 0, 0, 16, 1 if n != 'snow' else 2, 16)]
    if n == 'snow': return 0, [(0, 0, 0, 16, 2 * int(p['layers']), 16)]
    if n.endswith('lantern') and n not in ('sea_lantern', 'jack_o_lantern'): return 0, [(5, 1, 5, 11, 10, 11) if p.get('hanging') == 'true' else (5, 0, 5, 11, 9, 11)]
    if n == 'chain' or n == 'lightning_rod' or n == 'end_rod':
        a = p.get('axis') or {'up': 'y', 'down': 'y', 'north': 'z', 'south': 'z', 'east': 'x', 'west': 'x'}.get(p.get('facing', 'up'), 'y')
        return 0, [{'y': (6, 0, 6, 10, 16, 10), 'x': (0, 6, 6, 16, 10, 10), 'z': (6, 6, 0, 10, 10, 16)}[a]]
    if 'torch' in n: return 2, [(7, 2, 7, 9, 12, 9)]
    if n.endswith('campfire'): return 0, [(0, 0, 0, 16, 7, 16)]
    if n.endswith('_bed'): return 0, [(0, 0, 0, 16, 9, 16)]
    if n.endswith('_banner'):
        if 'wall' in n: return 2, [{'north': (0, 0, 14, 16, 14, 16), 'south': (0, 0, 0, 16, 14, 2), 'west': (14, 0, 0, 16, 14, 16), 'east': (0, 0, 0, 2, 14, 16)}[p.get('facing', 'north')]]
        return 2, [(7, 0, 7, 9, 16, 9)]
    if n in ('chest', 'trapped_chest', 'ender_chest', 'decorated_pot'): return 0, [(1, 0, 1, 15, 14, 15)]
    if n == 'dirt_path' or n == 'farmland': return 0, [(0, 0, 0, 16, 15, 16)]
    if n in ('candle',) or n.endswith('_candle'): return 2, [(6, 0, 6, 10, 6, 10)]
    if n.startswith('potted_') or n == 'flower_pot': return 0, [(5, 0, 5, 11, 10, 11)]
    if n in ('wheat', 'carrots', 'potatoes', 'beetroots', 'short_grass', 'fern', 'poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'pink_tulip', 'lily_of_the_valley', 'dead_bush', 'sugar_cane', 'bamboo', 'sweet_berry_bush',
             'pink_petals', 'red_tulip', 'white_tulip', 'orange_tulip', 'blue_orchid') or n.endswith('_sapling') or n.endswith('roots') or n.endswith('fungus') and 'block' not in n: return 2, [(4, 0, 4, 12, 10, 12)]
    if n == 'cauldron' or n.endswith('_cauldron'): return 0, [(0, 3, 0, 16, 16, 16)]
    if n.endswith('_head') or n.endswith('_skull'): return 0, [(4, 0, 4, 12, 8, 12)]
    if n == 'pointed_dripstone': return 0, [(4, 0, 4, 12, 16, 12)]
    if n == 'amethyst_cluster': return 0, [(3, 0, 3, 13, 9, 13)]
    if n == 'anvil': return 0, [(2, 0, 0, 14, 16, 16)]
    if n == 'bell': return 0, [(4, 4, 4, 12, 16, 12)]
    return 0, []


def build(items, ground='grass_block', pad=14, hill=0.0):
    plans = [(rd(f), at) for f, at in items]
    x0 = min(a[0] for _, a in plans) - pad; z0 = min(a[2] for _, a in plans) - pad
    x1 = max(a[0] + t['size'][0] for t, a in plans) + pad; z1 = max(a[2] + t['size'][2] for t, a in plans) + pad; h = max(a[1] + t['size'][1] for t, a in plans) + 6
    w, d = x1 - x0, z1 - z0; c = np.zeros((h, d, w), dtype='<u2'); pal, ids = [], {}

    def idof(n, p):
        k = n + str(sorted(p.items()))
        if k not in ids:
            kind, bx = shape(n, p); ids[k] = len(pal) + 1
            pal.append(['Block{minecraft:%s}' % n, 0 if n == 'grass_block' or n.endswith('_leaves') and n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves') or n in ('vine', 'short_grass', 'fern') else 0x7F7F7F, LIGHT.get(n, 0) if p.get('lit', 'true') != 'false' else 0, kind, [round(v) for b in bx for v in b]])
        return ids[k]
    c[0:3, :, :] = idof('dirt', {}); c[3, :, :] = idof(ground, {})
    for t, (ax, ay, az) in plans:
        P = [(q['Name'].split(':')[1], q.get('Properties', {})) for q in t['palette']]
        for b in t['blocks']:
            n, p = P[b['state']]; x, y, z = b['pos']; c[y + ay + 3, z + az - z0, x + ax - x0] = 0 if n in ('air', 'cave_air', 'structure_void') else idof(n, p)
    return dict(palette=pal, entities=[], size=[w, h, d]), c


def main():
    a = [v for v in sys.argv[1:] if not v.startswith('--')]; opt = {v.split('=')[0]: v.split('=')[1] for v in sys.argv[1:] if v.startswith('--')}
    table = json.load(open(a[0])); view, _, far = a[2].partition(':'); far = float(far or 1)
    items = []
    for v in a[3:]:
        f, _, at = v.partition('@'); items.append((f, tuple(int(q) for q in at.split(',')) if at else (0, 0, 0)))
    head, c = build(items, opt.get('--ground', 'grass_block')); h, d, w = c.shape
    ys = np.nonzero((c[5:] > 0).any(axis=(1, 2)))[0]; top = 5 + int(ys.max()) if len(ys) else 10
    R = max(w, d) * .5; m = (w / 2, top * .38, d / 2); k = 1.55 * far
    way = {'se': (.72, .62, .86), 'sw': (-.72, .62, .86), 'ne': (.72, .62, -.86), 'nw': (-.72, .62, -.86), 'front': (.0, .28, 1.12), 'top': (.02, 1.3, .3), 'low': (.42, .16, 1.0), 'e': (1.1, .4, .1)}[view]
    eye = tuple(q + v * (R * 1.5 + top * .5) * k / 1.55 * 1.15 for q, v in zip(m, way))
    if '--eye' in opt: eye = tuple(float(q) for q in opt['--eye'].split(',')); m = tuple(float(q) for q in opt['--at'].split(','))
    raw = a[1] + '.raw'; shot.scene(head, c, table, int(opt.get('--cut', 0)), raw)
    sz = tuple(int(q) for q in opt.get('--size', '1100x800').split('x')); shot.shoot(raw, a[1], eye, m, float(opt.get('--fov', 42)), 0, sz, int(opt.get('--spp', 4))); os.remove(raw)
    print(a[1], w, h, d, 'top', top)


if __name__ == '__main__':
    main()
