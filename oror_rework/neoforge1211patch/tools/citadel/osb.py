"""osb.py: a structure packed small (structure_packed/<path>.osb; read by worldgen/PackedStructures.java): the NBT of a template
without its blocks (size, palette, the block entities, the entities), then one number a cell, y by z by x, 0 where the
world stays: a tenth of what a template's own list of blocks takes."""
import io
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools', 'mc'))
import anvil  # noqa: E402
import structgen as SG  # noqa: E402

KIND = {1: SG.Byte, 2: SG.Short, 3: SG.Int, 4: SG.Long, 5: SG.Float, 6: SG.Double}


def plain(v):
    """anvil's typed values as structgen's."""
    if isinstance(v, anvil.Typed):
        return KIND[v.t](v.v) if v.t in KIND else plain(v.v)
    if isinstance(v, dict):
        return {k: plain(q) for k, q in v.items()}
    if isinstance(v, SG.L):
        return SG.L(v.tag, [plain(q) for q in v.items])
    if isinstance(v, SG.IntArray):
        return v
    if isinstance(v, list):
        q = [plain(i) for i in v]
        return SG.L(SG._tag(q[0]), q) if q else SG.L(0, [])
    return v


def write(path, size, cells, be, ents=(), version=3955):
    """cells: (x, y, z) -> state; be: (x, y, z) -> its NBT; ents: [(pos, blockPos, nbt)]."""
    w, h, d = size
    a = np.zeros((h, d, w), '<u2'); ids, pal = {}, []
    for (x, y, z), s in cells.items():
        i = ids.get(s)
        if i is None:
            i = ids[s] = len(ids) + 1
            n, p = SG.state(s); e = {'Name': n}
            if p: e['Properties'] = p
            pal.append(e)
        a[y, z, x] = i
    root = {'DataVersion': SG.Int(version), 'size': SG.L(3, [SG.Int(w), SG.Int(h), SG.Int(d)]), 'palette': SG.L(10, pal),
            'be': SG.L(10, [{'at': SG.IntArray(p), 'nbt': plain(n)} for p, n in be.items() if p in cells]),
            'entities': SG.L(10, [{'pos': SG.L(6, [SG.Double(q) for q in p]), 'blockPos': SG.L(3, [SG.Int(q) for q in b]), 'nbt': plain(n)} for p, b, n in ents])}
    out = io.BytesIO(); out.write(b'\x0a'); SG._w(out, '', 8); SG._w(out, root, 10)
    head = out.getvalue(); raw = a.tobytes(); lo, hi = raw[0::2], raw[1::2]
    z = zlib.compressobj(9, zlib.DEFLATED, 15, 9)
    body = z.compress(struct.pack('>i', len(head)) + head + lo + hi) + z.flush()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'OSB1' + body)
    return len(body)
