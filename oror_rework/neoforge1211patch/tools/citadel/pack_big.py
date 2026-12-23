"""pack_big.py <overlay data/oror_supreme_bosses dir> [min bytes] [dir for the old files]: every template over so many bytes under
structure/ becomes structure_packed/<same>.osb (osb.py), is read back and compared, and its .nbt is moved out."""
import gzip, os, struct, sys, zlib
import numpy as np
import anvil

D = sys.argv[1]; least = int(sys.argv[2]) if len(sys.argv) > 2 else 60000; out = sys.argv[3]; a = b = 0


def pack(path, t, size, cells, pal, be):
    """As osb.write, with the template's own NBT kept to the letter (types, arrays, the entities)."""
    w, h, d = size; a = np.zeros((h, d, w), '<u2'); ids = {s: i + 1 for i, s in reversed(list(enumerate(pal)))}
    for (x, y, z), s in cells.items(): a[y, z, x] = ids[s]
    root = {'DataVersion': t.get('DataVersion', anvil.Typed(3, 3955)), 'size': t['size'], 'palette': t['palette'], 'be': [{'at': ('I', list(p)), 'nbt': n} for p, n in be.items()], 'entities': t.get('entities', [])}
    head = anvil.write_nbt(root); q = a.tobytes(); z = zlib.compressobj(9, zlib.DEFLATED, 15, 9); body = z.compress(struct.pack('>i', len(head)) + head + q[0::2] + q[1::2]) + z.flush()
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(b'OSB1' + body); return len(body)


def val(v): return v.v if isinstance(v, anvil.Typed) else v


def seq(v): return [val(q) for q in (v.v if isinstance(v, anvil.Typed) else getattr(v, 'items', v) if not isinstance(v, list) else v)]


for r, _, F in os.walk(os.path.join(D, 'structure')):
    for f in sorted(F):
        p = os.path.join(r, f); n = os.path.getsize(p); rel = os.path.relpath(p, os.path.join(D, 'structure'))[:-4]
        if n < least or rel.startswith('growth') or not f.endswith('.nbt'): continue
        raw = open(p, 'rb').read(); raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw; t = anvil.read_nbt_typed(raw); t = t[1] if isinstance(t, tuple) else t
        size = [int(q) for q in seq(t['size'])]; pal = []
        for e in seq(t['palette']):
            q = e.get('Properties'); pal.append(val(e['Name']) + ('[' + ','.join(f'{k}={val(v)}' for k, v in q.items()) + ']' if q else ''))
        cells, be = {}, {}
        for q in seq(t['blocks']):
            at = tuple(int(i) for i in seq(q['pos'])); cells[at] = pal[int(val(q['state']))]
            if 'nbt' in q: be[at] = q['nbt']
        ents = t.get('entities', [])
        o = os.path.join(D, 'structure_packed', rel + '.osb'); m = pack(o, t, size, cells, pal, be)
        body = zlib.decompress(open(o, 'rb').read()[4:]); hl = struct.unpack('>i', body[:4])[0]; k = np.frombuffer(body[4 + hl:], '<u1').reshape(2, -1); full = int(((k[0].astype(int) | k[1].astype(int) << 8) > 0).sum())
        assert full == len(cells), (rel, full, len(cells))
        q = os.path.join(out, rel + '.nbt'); os.makedirs(os.path.dirname(q), exist_ok=True); os.replace(p, q); a += n; b += m
        print(f'{rel:44} {n:>8} -> {m:>7}  {len(cells)} cells {len(be)} be {len(ents)} entities')
print(a, '->', b)
