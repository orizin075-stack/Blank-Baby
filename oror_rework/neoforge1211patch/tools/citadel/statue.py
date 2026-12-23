"""statue.py: a god's own model (overlay meshes/<key>.bin, rigs.json, its texture) carved out of blocks, so many blocks high.
voxels(key, height) -> {(x, y, z): (r, g, b)} (x and z about the middle, y from the ground, it looks to +z);
carve(g, x, y, z, key, height, ramp) sets it in a Grid in the tones of a stone, light and shade as on the model."""
import json
import math
import os
import struct
from functools import lru_cache

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', '..', 'overlay', 'assets', 'oror_supreme_bosses')


def rot(r):
    x, y, z = r
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


@lru_cache(None)
def mesh(key, pose=()):
    rig = json.load(open(os.path.join(A, 'rigs.json')))[key]
    T = np.asarray(Image.open(os.path.join(A, 'textures', 'entity', rig['texture'] + '.png')).convert('RGBA'), np.float32)
    gl = os.path.join(A, 'textures', 'entity', rig['texture'] + '_glow.png')
    if os.path.exists(gl):                                     # what glows is marked in the alpha: 200
        Q = np.asarray(Image.open(gl).convert('RGBA'), np.float32)
        if Q.shape == T.shape:
            T = T.copy(); T[(Q[..., 3] > 90) & (Q[..., :3].max(-1) > 60) & (T[..., 3] > 100), 3] = 200
    d = open(os.path.join(A, 'meshes', key + '.bin'), 'rb').read()
    magic, n = struct.unpack_from('>ii', d, 0); o = 8
    pose = dict(pose)
    M = {}; quads = []
    for b in rig['bones'][:n]:
        r = np.array(b['rot'], float) + np.array(pose.get(b['name'], (0, 0, 0)), float)
        L = np.eye(4); L[:3, :3] = rot(r); L[:3, 3] = b['at']
        M[b['name']] = (M[b['parent']] if b['parent'] else np.eye(4)) @ L
        nv, = struct.unpack_from('>i', d, o); o += 4
        if nv == 0:
            continue
        rec = np.frombuffer(d, dtype=[('p', '>i2', 3), ('u', '>u2', 2), ('n', 'i1', 3)], count=nv, offset=o); o += rec.nbytes
        nq, = struct.unpack_from('>i', d, o); o += 4
        q = np.frombuffer(d, '>u2', nq * 4, o).reshape(-1, 4).astype(int); o += nq * 8
        ng, = struct.unpack_from('>i', d, o); o += 4 + ng * 8
        V = np.c_[rec['p'].astype(float) / 32, np.ones(nv)] @ M[b['name']].T
        N = rec['n'].astype(float) / 127 @ M[b['name']][:3, :3].T
        U = rec['u'].astype(float) / 65535
        quads.append((V[:, :3][q], U[q], N[q], b['name']))
    return quads, T


def voxels(key, height, pose=(), skip=()):
    quads, T = mesh(key, tuple(pose))
    P = np.concatenate([q[0].reshape(-1, 3) for q in quads if q[3] not in skip])
    top, bot = P[:, 1].min(), P[:, 1].max()
    body = [q[0].reshape(-1, 3) for q in quads if q[3] in ('torso', 'hips', 'head', 'skirt')]
    k = height / (bot - top)
    mid = np.concatenate(body).mean(0) if body else P.mean(0)
    acc = {}
    th, tw = T.shape[:2]
    for V, U, N, name in quads:
        if name in skip:
            continue
        X = np.stack([(V[..., 0] - mid[0]) * k, (bot - V[..., 1]) * k, -(V[..., 2] - mid[2]) * k], -1)
        e = max(np.linalg.norm(X[:, 0] - X[:, 1], axis=-1).max(), np.linalg.norm(X[:, 1] - X[:, 2], axis=-1).max(), .01)
        m = int(min(40, max(2, math.ceil(e * 2.2) + 1)))
        s = (np.arange(m) + .5) / m
        a, b = np.meshgrid(s, s); a, b = a.ravel(), b.ravel()
        w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 0)   # 4 x mm
        pts = np.einsum('qci,cm->qmi', X, w).reshape(-1, 3); uv = np.einsum('qci,cm->qmi', U, w).reshape(-1, 2); nn = np.einsum('qci,cm->qmi', N, w).reshape(-1, 3)
        c = T[np.clip((uv[:, 1] * th).astype(int), 0, th - 1), np.clip((uv[:, 0] * tw).astype(int), 0, tw - 1)]
        ok = c[:, 3] > 100
        cell = np.floor(pts[ok] + np.array([.5, 0, .5])).astype(int)
        for p, col, no in zip(map(tuple, cell), c[ok], nn[ok]):
            r = acc.setdefault(p, [0, np.zeros(3), np.zeros(3), name, 0]); r[0] += 1; r[1] = r[1] + col[:3]; r[2] = r[2] + no; r[4] += col[3] == 200
    return {p: (r[1] / r[0], r[2] / r[0], r[0], r[3], r[4] / r[0]) for p, r in acc.items() if r[0] >= 2}


RAMPS = {   # dark to light
    'marble': ('stone_bricks', 'andesite', 'polished_andesite', 'light_gray_concrete_powder', 'polished_diorite', 'calcite', 'smooth_quartz', 'white_concrete'),
    'stone': ('deepslate_tiles', 'cobbled_deepslate', 'tuff', 'stone', 'andesite', 'polished_andesite', 'light_gray_terracotta' and 'smooth_stone', 'polished_diorite'),
    'night': ('black_concrete', 'blackstone', 'polished_blackstone', 'deepslate_tiles', 'deepslate_bricks', 'polished_deepslate', 'cobbled_deepslate', 'tuff'),
    'sand': ('brown_terracotta', 'granite', 'packed_mud', 'smooth_red_sandstone' and 'mud_bricks', 'cut_sandstone', 'smooth_sandstone', 'sandstone', 'bone_block[axis=y]'),
    'bronze': ('brown_concrete', 'exposed_cut_copper', 'waxed_cut_copper', 'waxed_copper_block', 'waxed_exposed_copper', 'raw_copper_block', 'raw_gold_block', 'gold_block'),
    'patina': ('dark_prismarine', 'oxidized_cut_copper', 'weathered_copper', 'oxidized_copper', 'warped_planks' and 'prismarine_bricks', 'prismarine', 'waxed_oxidized_copper', 'light_gray_concrete_powder'),
}


def whole(V):
    """What floats loose about the living god (sparks, blades in the air) falls down in stone; its great parts stay; pinholes
    are filled; it stands on the ground."""
    left, parts = set(V), []
    while left:
        todo = [left.pop()]; part = set(todo)
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for c in (-1, 0, 1):
                        p = (x + a, y + b, z + c)
                        if p in left:
                            left.remove(p); part.add(p); todo.append(p)
        parts.append(part)
    most = max(map(len, parts))
    best = set().union(*[p for p in parts if len(p) >= most * .12])
    low = min(p[1] for p in best)
    V = {(x, y - low, z): V[(x, y, z)] for x, y, z in best}
    best = set(V)
    out = {p: V[p] for p in best}
    for p in list(out):
        for a, b, c in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            q = (p[0] + a, p[1] + b, p[2] + c)
            if q not in out:
                near = [n for n in ((q[0] + 1, q[1], q[2]), (q[0] - 1, q[1], q[2]), (q[0], q[1] + 1, q[2]), (q[0], q[1] - 1, q[2]), (q[0], q[1], q[2] + 1), (q[0], q[1], q[2] - 1)) if n in out]
                if len(near) >= 4:
                    out[q] = out[near[0]]
    return out


def carve(g, x0, y0, z0, key, height, ramp='marble', turn=0, gold=True, pose=(), skip=(), light=(-.45, .75, .5), clip=None, eyes=None):
    R = RAMPS[ramp] if isinstance(ramp, str) else ramp
    L = np.array(light) / np.linalg.norm(light)
    V = whole(voxels(key, height, pose, skip))
    lum = {p: float(v[0] @ (.3, .59, .11)) / 255 for p, v in V.items()}
    s = sorted(lum.values()); lo, hi = s[len(s) // 20], s[-len(s) // 20]
    out = 0
    hy = [p[1] for p, v in V.items() if v[3] in ('head', 'face')] or [height]
    top_y = max(hy); face = max(1, top_y - min(hy))
    for (x, y, z), (c, n, k, name, burn) in V.items():
        # the model's own light and dark, and the shade of its form
        n = np.array([n[0], -n[1], -n[2]]); ln = np.linalg.norm(n) or 1
        t = .55 * (lum[(x, y, z)] - lo) / max(.05, hi - lo) + .45 * (.5 + .5 * float(n @ L) / ln)
        r, gg, b = c
        i = int(min(len(R) - 1, max(0, t * len(R) + (g.rng.random() - .5) * .3)))
        st = R[i]
        if gold and r > 150 and gg > 105 and b < 120 and r - b > 70:
            st = 'gold_block' if t > .5 else 'raw_gold_block'
        u, w = [(x, z), (-z, x), (-x, -z), (z, -x)][turn]
        p = (x0 + u, y0 + y, z0 + w)
        # a god's eyes burn
        if eyes and burn > .45 and name in ('head', 'face') and n[2] / ln > .5 and .2 < (y - top_y + face) / face < .75:
            st = eyes
        if clip and not clip(*p):
            continue
        g.set(*p, st); out += 1
    return out
