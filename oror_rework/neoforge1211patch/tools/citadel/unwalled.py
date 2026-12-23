"""python3 unwalled.py [--mend] <structure_packed dir> <ground y> name ...: rooms under the ground that have no wall of their own (the world stays beside
their air: a cave that comes by opens them). --mend walls them, in the stone that stands nearest."""
import re, sys, numpy as np
from collections import Counter
from osb_edit import Osb


def one(o, G):
    air = np.array([False] + [p.split('[')[0] in ('minecraft:air', 'minecraft:cave_air') or 'water' in p.split('[')[0] or 'lava' == p.split('[')[0].split(':')[1] for p in o.pal])[o.a]
    none = o.a == 0; n = np.zeros_like(none)
    n[1:] |= none[:-1]; n[:-1] |= none[1:]; n[:, 1:] |= none[:, :-1]; n[:, :-1] |= none[:, 1:]; n[:, :, 1:] |= none[:, :, :-1]; n[:, :, :-1] |= none[:, :, 1:]
    b = air & n; b[max(0, G - 1):] = False; return b


CUBE = re.compile(r'(stone|bricks|tiles|deepslate|andesite|diorite|granite|tuff|calcite|blackstone|prismarine|concrete|quartz_block|smooth_quartz|terracotta|cobblestone|planks|dirt|cobbled_deepslate)$')


def mend(o, G):
    b = one(o, G); n = 0; full = np.array([False] + [bool(CUBE.search(p.split('[')[0])) for p in o.pal])
    want = {}
    for y, z, x in np.argwhere(b):
        for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (y + dy, z + dz, x + dx)
            if 0 <= q[0] < o.h and 0 <= q[1] < o.d and 0 <= q[2] < o.w and o.a[q] == 0 and q[0] < G - 1: want[tuple(int(v) for v in q)] = 1
    src = o.a.copy()
    for y, z, x in want:
        for r in (1, 2, 3, 5, 9, 15):
            v = src[max(0, y - r):y + r + 1, max(0, z - r):z + r + 1, max(0, x - r):x + r + 1].ravel(); v = v[full[v]]
            if len(v): o.a[y, z, x] = Counter(v.tolist()).most_common(1)[0][0]; n += 1; break
    return n


if __name__ == '__main__':
    if sys.argv[1] == '--mend':
        for n in sys.argv[4:]:
            o = Osb('%s/%s.osb' % (sys.argv[2], n)); k = mend(o, int(sys.argv[3])); o.save() if k else None; print(n, k, 'walled; left', int(one(o, int(sys.argv[3])).sum()))
        sys.exit()
    for n in sys.argv[3:]:
        b = one(Osb('%s/%s.osb' % (sys.argv[1], n)), int(sys.argv[2])); q = np.argwhere(b)
        if len(q): print(n, len(q), 'y', dict(sorted(Counter(q[:, 0].tolist()).items())), 'e.g.', [(int(a[2]), int(a[0]), int(a[1])) for a in q[:: max(1, len(q) // 4)][:4]])
