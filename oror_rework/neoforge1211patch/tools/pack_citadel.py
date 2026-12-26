"""pack_citadel.py: (r114) the capital's template for the jar: a region's chunks laid end to end as they are and packed as one (LZMA, as large a window as there is), where each of its thousand chunks was deflated for itself: 6.9 MB become 2.9. Read back by citadel/CitadelData.open (Lzma.java).
Layout: "OCL1", a byte (0 a region file, 1 one stream), the unpacked length (int), an .lzma file. Of a region unpacked: how many chunks (int), of each x, z (bytes) and length (int), then the chunks."""
import lzma, struct, sys, zlib


def press(raw):
    return lzma.compress(raw, format=lzma.FORMAT_ALONE, filters=[{'id': lzma.FILTER_LZMA1, 'dict_size': 1 << 24, 'lc': 3, 'lp': 0, 'pb': 0, 'nice_len': 273, 'mode': lzma.MODE_NORMAL, 'mf': lzma.MF_BT4, 'depth': 200}])


def pack(name, data):
    if data[:4] == b'OCL1': return data
    if data[:5] == b'OCV12' and data[5] == 1:
        n, = struct.unpack('>i', data[6:10]); base = 10 + n * 10; head, body = [struct.pack('>i', n)], []
        for i in range(n):
            x, z, off, ln = struct.unpack('>bbii', data[10 + i * 10:20 + i * 10]); raw = zlib.decompress(data[base + off:base + off + ln]); head.append(struct.pack('>bbi', x, z, len(raw))); body.append(raw)
        kind, raw = 0, b''.join(head + body)
    elif name.endswith('update.bin'): kind, raw = 1, zlib.decompress(data)
    else: return data
    out = b'OCL1' + struct.pack('>bi', kind, len(raw)) + press(raw); return out if len(out) < len(data) else data


def unpack(data):
    """The first bytes again: the chunks of a region in their order, each as it was read (for the test)."""
    kind, n = struct.unpack('>bi', data[4:9]); raw = lzma.decompress(data[9:], format=lzma.FORMAT_ALONE); assert len(raw) == n
    if kind: return raw
    c, = struct.unpack('>i', raw[:4]); at = 4 + c * 6; out = []
    for i in range(c): x, z, ln = struct.unpack('>bbi', raw[4 + i * 6:10 + i * 6]); out.append((x, z, raw[at:at + ln])); at += ln
    return out


if __name__ == '__main__':
    a = b = 0
    for f in sys.argv[1:]: d = open(f, 'rb').read(); p = pack(f, d); a += len(d); b += len(p); print(f.rsplit('/', 1)[-1], len(d), len(p))
    print('all', a, b)
