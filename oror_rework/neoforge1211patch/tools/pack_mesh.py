"""pack_mesh.py: (r113) a rig's mesh laid out so that zip finds the likeness in it: the same numbers, each column by itself, as steps from the one before,
high bytes apart from low ones ("ORM4"; 6.1 MB of meshes become 2.0 MB in the jar). Read back in the game by client/MeshPack into the very bytes of the "ORM3" file
sculpt.py wrote; pack() checks that itself. Plain Python (patch_jar.py runs it in CI)."""
import struct
from array import array
import sys


def _planes(col):
    """The 16-bit steps between neighbours: all high bytes, then all low bytes."""
    p = 0; hi = bytearray(len(col)); lo = bytearray(len(col))
    for i, v in enumerate(col):
        d = (v - p) & 0xffff; p = v; hi[i] = d >> 8; lo[i] = d & 255
    return bytes(hi) + bytes(lo)


def _u16(b):
    a = array('H'); a.frombytes(b)
    if sys.byteorder == 'little': a.byteswap()
    return a


def pack(b):
    if b[:4] != b'ORM3': return b
    n = struct.unpack('>i', b[4:8])[0]; o = 8; out = [b'ORM4', b[4:8]]
    for _ in range(n):
        vc = struct.unpack('>i', b[o:o + 4])[0]; out.append(b[o:o + 4]); o += 4
        if vc <= 0: continue
        v = b[o:o + vc * 13]; o += vc * 13
        for k in range(5): out.append(_planes([x << 8 | y for x, y in zip(v[2 * k::13], v[2 * k + 1::13])]))
        for k in range(10, 13):
            c = v[k::13]; out.append(bytes((x - y) & 255 for x, y in zip(c, b'\0' + c[:-1])))
        for _q in range(2):
            qc = struct.unpack('>i', b[o:o + 4])[0]; out.append(b[o:o + 4]); o += 4; out.append(_planes(_u16(b[o:o + qc * 8]))); o += qc * 8
    assert o == len(b), (o, len(b))
    r = b''.join(out); assert unpack(r) == b; return r


def unpack(b):
    """As the game does it."""
    n = struct.unpack('>i', b[4:8])[0]; o = 8; out = [b'ORM3', b[4:8]]

    def col(m):
        nonlocal o
        hi, lo = b[o:o + m], b[o + m:o + 2 * m]; o += 2 * m; p = 0; r = bytearray(2 * m)
        for i in range(m): p = (p + (hi[i] << 8 | lo[i])) & 0xffff; r[2 * i] = p >> 8; r[2 * i + 1] = p & 255
        return r
    for _ in range(n):
        vc = struct.unpack('>i', b[o:o + 4])[0]; out.append(b[o:o + 4]); o += 4
        if vc <= 0: continue
        v = bytearray(vc * 13)
        for k in range(5): c = col(vc); v[2 * k::13] = c[0::2]; v[2 * k + 1::13] = c[1::2]
        for k in range(10, 13):
            p = 0
            for i in range(vc): p = (p + b[o + i]) & 255; v[i * 13 + k] = p
            o += vc
        out.append(bytes(v))
        for _q in range(2): qc = struct.unpack('>i', b[o:o + 4])[0]; out.append(b[o:o + 4]); o += 4; out.append(bytes(col(qc * 4)))
    return b''.join(out)
