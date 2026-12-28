"""(r118) The towns' plans, a country's in one piece (realm/Towns reads it): sixty-five plans of one hand say much the same, and packed together they are two thirds of what they are one by one.
'OTL1', the number of plans, for each its name (modified UTF-8, a short before it) and its length unpacked, then all of them, one after the other, in one LZMA stream (its own thirteen bytes of head first)."""
import gzip, lzma, struct

HERE = 'data/oror_supreme_bosses/structure/growth/'
THERE = 'data/oror_supreme_bosses/structure_packed/growth/'


def takes(name):
    return name.startswith(HERE) and name.endswith('.nbt') and name.count('/') >= HERE.count('/') + 1


def pack(plans):
    """{entry name: bytes} -> {entry name: bytes}, a file for each country."""
    by = {}
    for n in sorted(plans):
        c, rest = n[len(HERE):-4].split('/', 1)
        by.setdefault(c, []).append((rest, gzip.decompress(plans[n]) if plans[n][:2] == b'\x1f\x8b' else plans[n]))
    out = {}
    for c, L in by.items():
        f = [{'id': lzma.FILTER_LZMA1, 'preset': 9 | lzma.PRESET_EXTREME, 'dict_size': 1 << 23, 'lc': 3, 'lp': 0, 'pb': 2}]
        raw = b''.join(b for _, b in L); z = lzma.compress(raw, lzma.FORMAT_ALONE, filters=f); z = z[:5] + struct.pack('<Q', len(raw)) + z[13:]
        assert lzma.decompress(z, lzma.FORMAT_ALONE) == raw
        out[THERE + c + '.otl'] = b'OTL1' + struct.pack('>i', len(L)) + b''.join(struct.pack('>H', len(n.encode())) + n.encode() + struct.pack('>i', len(b)) for n, b in L) + z
    return out
