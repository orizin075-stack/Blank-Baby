#!/usr/bin/env python3
"""(r113) Pictures of a structure as the test server built it (ci/WorldShot's <name>.bin.gz).

    python3 shot.py <name>.bin.gz colors.json out.png --eye x,y,z --at x,y,z [--fov 60] [--ortho half] [--size WxH] [--spp n] [--cut y]
Places are in the shot's own blocks (0,0,0 its north-west foot); --cut takes away everything from that height up.
"""
import argparse
import gzip
import json
import os
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GREEN = (0.47, 0.72, 0.33)
FOLK = {'villager': ((.55, .38, .26), (.80, .60, .47)), 'pillager': ((.30, .30, .34), (.58, .63, .62)), 'vindicator': ((.27, .30, .30), (.58, .63, .62)),
        'evoker': ((.18, .18, .20), (.58, .63, .62)), 'ravager': ((.38, .36, .33), (.42, .40, .37)), 'iron_golem': ((.80, .78, .74), (.82, .76, .70)),
        'witch': ((.33, .20, .42), (.58, .63, .52)), 'guard': ((.62, .62, .66), (.80, .60, .47)), 'warden': ((.05, .22, .27), (.06, .30, .34))}


def load(path):
    with gzip.open(path, 'rb') as f:
        head = json.loads(f.readline())
        w, h, d = head['size']
        cells = np.frombuffer(f.read(), dtype='<u2').reshape(h, d, w).copy()
    return head, cells


def colours(head, table):
    pals, boxes = [(0,) * 11], []
    for state, mc, light, kind, bx in head['palette']:
        m = re.match(r'Block\{([^}]+)\}', state)
        bid = m[1] if m else 'minecraft:stone'
        p = bid.split(':')[1]
        t = table.get(bid)
        base = ((mc >> 16 & 255) / 255, (mc >> 8 & 255) / 255, (mc & 255) / 255)
        top, side = (tuple(c / 255 for c in t[0][:3]), tuple(c / 255 for c in t[1][:3])) if t else (base, base)
        alpha = 1.0
        tint = p in ('grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine', 'sugar_cane') or p.endswith('_leaves') and p.split('_')[0] in ('oak', 'dark', 'jungle', 'acacia', 'mangrove', 'birch', 'spruce')
        if tint:
            g = base if sum(base) > .3 else GREEN
            k = 1.35 if p != 'grass_block' else 1.45
            top = tuple(min(1, c * q * k) for c, q in zip(top, g))
            if p != 'grass_block':
                side = tuple(min(1, c * q * k) for c, q in zip(side, g))
        if p == 'water' or p == 'bubble_column':
            top = side = (.20, .38, .72)
            alpha = .62
        elif p == 'lava':
            top = side = (.95, .42, .10)
        elif 'glass' in p:
            alpha = .45
        elif p in ('ice', 'slime_block', 'honey_block'):
            alpha = .75
        if p in ('barrier', 'light', 'structure_void', 'moving_piston'):
            alpha = 0.0
        pals.append((*top, *side, light / 15, alpha, kind, len(bx) // 6, len(boxes)))
        for i in range(0, len(bx), 6):
            boxes.append([c / 16 for c in bx[i:i + 6]] + [0, 0, 0])
    return pals, boxes


def people(head, cut):
    out = []
    for kind, x, y, z, w, h in head['entities']:
        if y >= cut or kind.endswith('item') or w <= 0:
            continue
        k = kind.split(':')[1]
        c = next((v for q, v in FOLK.items() if q in k), None)
        if c is None:
            c = ((.72, .58, .20), (.80, .60, .47)) if 'royal' in k or 'king' in k or 'imperial' in k or 'general' in k else ((.55, .50, .45), (.60, .55, .50))
        r = w / 2
        out.append([x - r, y, z - r * .8, x + r, y + h * .38, z + r * .8, *(q * .6 for q in c[0])])
        out.append([x - r, y + h * .38, z - r * .8, x + r, y + h * .74, z + r * .8, *c[0]])
        out.append([x - r * .75, y + h * .74, z - r * .75, x + r * .75, y + h, z + r * .75, *c[1]])
    return out


def scene(head, cells, table, cut, raw):
    c = cells[:cut] if cut else cells
    h, d, w = c.shape
    pals, boxes = colours(head, table)
    gone = [i for i, p in enumerate(pals) if i and p[7] == 0]
    if gone:
        c = np.where(np.isin(c, gone), 0, c).astype('<u2')
    folk = people(head, h)
    with open(raw, 'wb') as f:
        f.write(struct.pack('<6i', w, h, d, len(pals), len(boxes), len(folk) // 3))
        for p in pals:
            f.write(struct.pack('<8f3i', *map(float, p[:8]), *map(int, p[8:])))
        for b in boxes + folk:
            f.write(struct.pack('<9f', *b))
        f.write(c.astype('<u2').tobytes())


def binary():
    b = os.path.join(os.environ.get('SHOT_TMP', '/tmp'), 'worldshot_render')
    src = os.path.join(HERE, 'render.c')
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(src):
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-w', src, '-o', b, '-lm'], check=True)
    return b


def shoot(raw, out, eye, at, fov=60, ortho=0, size=(1600, 1000), spp=6):
    ppm = raw + '.ppm'
    subprocess.run([binary(), raw, ppm, *map(str, size), *map(str, eye), *map(str, at), str(fov), str(ortho), str(spp)], check=True)
    Image.open(ppm).save(out)
    os.remove(ppm)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('shot'); a.add_argument('colors'); a.add_argument('out')
    a.add_argument('--eye', required=True); a.add_argument('--at', required=True)
    a.add_argument('--fov', type=float, default=60); a.add_argument('--ortho', type=float, default=0)
    a.add_argument('--size', default='1600x1000'); a.add_argument('--spp', type=int, default=6); a.add_argument('--cut', type=int, default=0)
    o = a.parse_args()
    head, cells = load(o.shot)
    raw = o.out + '.raw'
    scene(head, cells, json.load(open(o.colors)) if os.path.exists(o.colors) else {}, o.cut, raw)
    shoot(raw, o.out, o.eye.split(','), o.at.split(','), o.fov, o.ortho, tuple(map(int, o.size.split('x'))), o.spp)
    os.remove(raw)
