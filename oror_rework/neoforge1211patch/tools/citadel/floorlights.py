"""floorlights.py <template before lights.py> <template dir after it> <belt.json>: no torch stands in the middle of a floor
and no crowd of lanterns hangs from a ceiling because lights.py found it dark there, nor does any stand on the floors the tanks drive over: an unseen light in its place (r113)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import patch, template_io

old, new, meta = sys.argv[1:4]
J = json.load(open(meta))
t = template_io.Template(new)
a, b, ids, n = patch.chunk_index(old), patch.chunk_index(new), {}, 0
for k in sorted(b):
    if k not in a:
        continue
    x, y = patch.blocks(a[k], ids)[0], patch.blocks(b[k], ids)[0]
    lit = [i for n, i in ids.items() if n == 'minecraft:torch' or n.startswith('minecraft:lantern[hanging=true')]
    for sy, p in zip(*np.nonzero(np.isin(y, lit) & (x != y))):
        t.set(k[0] * 16 + (int(p) & 15), int(sy) * 16 + (int(p) >> 8), k[1] * 16 + (int(p) >> 4 & 15), 'minecraft:light[level=14,waterlogged=false]'); n += 1
for x0, y0, z0, x1, y1, z1 in J['hold']:
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(65, 69):
                if t.get(x, y, z) == 'minecraft:torch':
                    t.set(x, y, z, 'minecraft:light[level=14,waterlogged=false]'); n += 1
t.save(new)
print('torches off the floors', n)
