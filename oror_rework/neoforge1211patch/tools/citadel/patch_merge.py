"""patch_merge.py <update.bin> <previous template dir> <new template dir> <out update.bin>: update.bin carried forward by
one template edit (r84).

The update.bin of the shipped template already marks every block where any earlier template differs from it; a world
of any version is brought to that template by it. When the template is edited again, the blocks where the previous one
and the edited one differ are added to those marks (patch.py's comparison, the generator's view), and the containers
they replace are added to the ones emptied first. Every earlier template need not be at hand: their differences from
the previous template are already in the old update.bin, and a block that changes again is marked either way.
"""
import os, sys, struct, zlib, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch

SECTIONS = patch.SECTIONS


def read(path):
    raw = zlib.decompress(open(path, 'rb').read())
    assert raw[:4] == b'OCU1'
    rev, n = struct.unpack('>ii', raw[4:12])
    p = 12
    out = {}
    for _ in range(n):
        cx, cz, secs = struct.unpack('>bbb', raw[p:p + 3]); p += 3
        (nc,) = struct.unpack('>h', raw[p:p + 2]); p += 2
        lost = set()
        for _ in range(nc):
            xz, y = struct.unpack('>Bh', raw[p:p + 3]); p += 3
            lost.add((xz & 15, y, xz >> 4))
        changed = np.zeros((SECTIONS, 4096), bool)
        for _ in range(secs):
            sy, kind = struct.unpack('>bb', raw[p:p + 2]); p += 2
            if kind == 0:
                (c,) = struct.unpack('>h', raw[p:p + 2]); p += 2
                pos = struct.unpack('>%dh' % c, raw[p:p + 2 * c]); p += 2 * c
                changed[sy, [q & 0xFFFF for q in pos]] = True
            else:
                changed[sy] = np.unpackbits(np.frombuffer(raw[p:p + 512], np.uint8), bitorder='little').astype(bool); p += 512
        out[(cx, cz)] = (changed, lost)
    assert p == len(raw), (p, len(raw))
    return rev, out


def write(path, rev, marks):
    body = bytearray()
    stats = collections.Counter()
    chunks = 0
    for (cx, cz) in sorted(marks):
        changed, lost = marks[(cx, cz)]
        secs = [sy for sy in range(SECTIONS) if changed[sy].any()]
        if not secs:
            continue
        chunks += 1
        body += struct.pack('>bbb', cx, cz, len(secs))
        body += struct.pack('>h', len(lost)) + b''.join(struct.pack('>Bh', x | z << 4, y) for x, y, z in sorted(lost))
        for sy in secs:
            pos = np.nonzero(changed[sy])[0]
            stats['blocks'] += len(pos)
            if len(pos) * 2 < 512:
                body += struct.pack('>bbh', sy, 0, len(pos)) + struct.pack('>%dh' % len(pos), *[int(v) if v < 32768 else int(v) - 65536 for v in pos])
            else:
                body += struct.pack('>bb', sy, 1) + np.packbits(changed[sy], bitorder='little').tobytes()
    data = zlib.compress(b'OCU1' + struct.pack('>ii', rev, chunks) + bytes(body), 9)
    open(path, 'wb').write(data)
    stats['chunks'] = chunks
    stats['bytes'] = len(data)
    return stats


def main():
    old_bin, prev_dir, new_dir, out = sys.argv[1:5]
    rev, marks = read(old_bin)
    new_idx, prev_idx = patch.chunk_index(new_dir), patch.chunk_index(prev_dir)
    added = collections.Counter()
    for key in sorted(new_idx):
        _, changed, lost = patch.work((key, new_idx[key], [prev_idx.get(key)]))
        if not changed.any():
            continue
        added['chunks'] += 1
        added['blocks'] += int(changed.sum())
        c0, l0 = marks.get(key, (np.zeros((SECTIONS, 4096), bool), set()))
        marks[key] = (c0 | changed, l0 | set(lost))
    new_rev = int(os.environ.get('REVISION', rev + 1))
    stats = write(out, new_rev, marks)
    print(json.dumps({'from': rev, 'to': new_rev, 'added': added, 'out': stats}))


if __name__ == '__main__':
    main()
